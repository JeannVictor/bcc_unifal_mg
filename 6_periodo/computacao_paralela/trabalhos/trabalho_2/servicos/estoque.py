#!/usr/bin/env python3
"""
servicos/estoque.py - Serviço de Gerenciamento de Estoque, Reserva e Compensação.

Consome:
- estoque-inicial (JSON) para carregar o saldo inicial (Fase de Bootstrap)
- pedidos-validados (Avro) para realizar reservas de estoque
- pedidos-recusados (Avro) com etapa=PAGAMENTO para compensação (devolução)

Publica:
- estoque-reservado (Avro, chave: cliente_id)
- pedidos-recusados (Avro, etapa=ESTOQUE, chave: pedido_id)
- logs-eventos (Avro, chave: pedido_id)

Garantia de entrega: At-least-once com commit manual de offset pós-envio.
Estado e idempotência: SQLite local em disco (estoque.db). Para cada pedido guarda-se
o offset da primeira ocorrência e o resultado da decisão, na MESMA transação local
que altera o saldo:
  - mesmo pedido_id, mesmo offset  -> reprocessamento: reemite o mesmo resultado e
    o mesmo log, sem tocar no saldo (a não ser que já conste como publicado);
  - mesmo pedido_id, offset outro  -> cópia: descarta e emite PEDIDO_DUPLICADO.

A coluna `publicado` marca as decisões cujo resultado já foi confirmado pelo broker
(flush). Se o serviço cair entre o flush e essa marcação, na partida ele procura o
resultado nos próprios tópicos de saída antes de reemitir, para que uma recusa de
ESTOQUE (que vai direto para a saída) nunca seja publicada duas vezes.
"""

import csv
import json
import os
import signal
import sqlite3
import sys
import time
from pathlib import Path
from confluent_kafka import Consumer, KafkaError, KafkaException, Producer, TopicPartition, OFFSET_BEGINNING
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer, AvroDeserializer
from confluent_kafka.serialization import MessageField, SerializationContext
from confluent_kafka.admin import AdminClient, NewTopic

# Variáveis de ambiente padrão
BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9094")
REGISTRY_URL = os.environ.get("SCHEMA_REGISTRY_URL", "http://localhost:8081")

GROUP_ID = "grp-estoque"
TOPICO_ESTOQUE_INICIAL = "estoque-inicial"
TOPICO_PEDIDOS_VALIDADOS = "pedidos-validados"
TOPICO_PEDIDOS_RECUSADOS = "pedidos-recusados"
TOPICO_ESTOQUE_RESERVADO = "estoque-reservado"
TOPICO_LOGS = "logs-eventos"

RAIZ = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = RAIZ / "schemas"
DB_PATH = RAIZ / "estoque.db"

RESERVADO = "RESERVADO"

rodando = True


def garantir_topicos_existentes(bootstrap_servers, topicos):
    """Garante que os tópicos informados existam no Kafka antes do consumo."""
    admin = AdminClient({"bootstrap.servers": bootstrap_servers})
    metadata = admin.list_topics(timeout=5)

    novos_topicos = []
    for topico in topicos:
        if topico not in metadata.topics:
            novos_topicos.append(NewTopic(topico, num_partitions=1, replication_factor=1))

    if novos_topicos:
        fs = admin.create_topics(novos_topicos)
        for topico, f in fs.items():
            try:
                f.result()
                print(f"[estoque] Tópico criado com sucesso: '{topico}'")
            except Exception:
                # Caso outro processo tenha criado simultaneamente
                pass


def signal_handler(sig, frame):
    global rodando
    print("\n[estoque] Solicitando encerramento gracioso...")
    rodando = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def _garantir_coluna(cursor, tabela, coluna, tipo):
    """Migração leve: acrescenta a coluna se um estoque.db antigo não a tiver."""
    colunas = {r[1] for r in cursor.execute(f"PRAGMA table_info({tabela});").fetchall()}
    if coluna not in colunas:
        cursor.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo};")


def inicializar_banco(db_path):
    """Cria o banco de dados SQLite local e suas tabelas, se não existirem."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS saldo_estoque (
            sku TEXT PRIMARY KEY,
            quantidade INTEGER NOT NULL
        );
    """)

    # Primeira ocorrência de cada pedido: onde foi lida e o que se decidiu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos_processados (
            pedido_id TEXT PRIMARY KEY,
            offset_origem TEXT,
            resultado TEXT,
            processado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS compensacoes_processadas (
            pedido_id TEXT PRIMARY KEY,
            offset_origem TEXT,
            processado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    _garantir_coluna(cursor, "pedidos_processados", "offset_origem", "TEXT")
    _garantir_coluna(cursor, "pedidos_processados", "resultado", "TEXT")
    _garantir_coluna(cursor, "pedidos_processados", "publicado", "INTEGER NOT NULL DEFAULT 0")
    _garantir_coluna(cursor, "compensacoes_processadas", "offset_origem", "TEXT")

    conn.commit()
    return conn


def obter_schema_str(registry_client, subject, arquivo_fallback):
    """Obtém o schema Avro mais recente do Schema Registry ou do arquivo local."""
    try:
        versao = registry_client.get_latest_version(subject)
        return versao.schema.schema_str
    except Exception as e:
        caminho = SCHEMAS_DIR / arquivo_fallback
        if caminho.exists():
            return caminho.read_text(encoding="utf-8")
        raise RuntimeError(f"Não foi possível carregar o schema para {subject}: {e}")


def exportar_estoque_csv(db_path):
    """Exporta o saldo atual de estoque mantido no SQLite para saida/estoque_final.csv."""
    saida_dir = RAIZ / "saida"
    saida_dir.mkdir(parents=True, exist_ok=True)
    arquivo_csv = saida_dir / "estoque_final.csv"

    conn = inicializar_banco(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT sku, quantidade FROM saldo_estoque ORDER BY sku ASC;")
    rows = cursor.fetchall()

    with open(arquivo_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sku", "quantidade"])
        for sku, quantidade in rows:
            writer.writerow([sku, quantidade])

    conn.close()
    print(f"[estoque] Exportação concluída. Arquivo gravado em: {arquivo_csv} ({len(rows)} SKUs).")


def ler_topicos_ate_o_fim(topicos, tempo_maximo=60):
    """
    Lê os tópicos do início até o fim das partições (marca d'água atual), sem grupo de
    consumo nem commit, e devolve as mensagens. Usado na partida do serviço.
    """
    consumidor = Consumer({
        "bootstrap.servers": BOOTSTRAP,
        "group.id": f"{GROUP_ID}-leitura-{int(time.time())}",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.partition.eof": True,
    })
    meta = consumidor.list_topics(timeout=10)
    particoes = []
    for topico in topicos:
        if topico in meta.topics and meta.topics[topico].error is None:
            particoes += [TopicPartition(topico, p, OFFSET_BEGINNING) for p in meta.topics[topico].partitions]

    mensagens = []
    if not particoes:
        consumidor.close()
        return mensagens

    consumidor.assign(particoes)
    pendentes = {(tp.topic, tp.partition) for tp in particoes}
    limite = time.time() + tempo_maximo
    try:
        while pendentes and rodando:
            if time.time() > limite:
                raise TimeoutError(f"Tempo esgotado ao ler {sorted(pendentes)}")
            msg = consumidor.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    pendentes.discard((msg.topic(), msg.partition()))
                    continue
                raise KafkaException(msg.error())
            mensagens.append(msg)
    finally:
        consumidor.close()
    return mensagens


def carregar_estoque_inicial(db_conn):
    """
    Fase de Bootstrap: lê 'estoque-inicial' (JSON) do início até o fim, a cada partida.
    Insere os SKUs com INSERT OR IGNORE: num reinício pós-kill, o saldo já gravado em
    disco prevalece, e a carga é idempotente (não depende de offset confirmado).
    """
    print("[estoque] Iniciando carga de 'estoque-inicial'...")
    cursor = db_conn.cursor()
    skus_carregados = 0

    for msg in ler_topicos_ate_o_fim([TOPICO_ESTOQUE_INICIAL]):
        try:
            data = json.loads(msg.value().decode("utf-8"))
            sku = data.get("sku")
            quantidade = int(data.get("quantidade", 0))
            if sku:
                cursor.execute(
                    "INSERT OR IGNORE INTO saldo_estoque (sku, quantidade) VALUES (?, ?);",
                    (sku, quantidade)
                )
                skus_carregados += 1
        except Exception as e:
            print(f"[estoque] Erro ao ler mensagem de estoque-inicial: {e}")

    db_conn.commit()
    print(f"[estoque] Carga inicial concluída. {skus_carregados} SKUs processados/verificados.")


def reconciliar_publicacoes(db_conn, deserializer, publicar_log):
    """
    Decisões gravadas mas não marcadas como publicadas indicam uma queda entre o
    commit local e a confirmação do broker. Para cada uma, procura o resultado nos
    tópicos de saída: se já está lá, marca como publicada (e só reemite o log, cuja
    repetição é aceita); se não está, a reentrega da mensagem fará a publicação.
    """
    cursor = db_conn.cursor()
    cursor.execute("SELECT pedido_id FROM pedidos_processados WHERE publicado = 0;")
    pendentes = {r[0] for r in cursor.fetchall()}
    if not pendentes:
        return

    print(f"[estoque] {len(pendentes)} decisão(ões) sem confirmação de publicação; conferindo tópicos de saída...")
    encontrados = {}
    for msg in ler_topicos_ate_o_fim([TOPICO_ESTOQUE_RESERVADO, TOPICO_PEDIDOS_RECUSADOS]):
        try:
            dados = deserializer(msg.value(), SerializationContext(msg.topic(), MessageField.VALUE))
        except Exception:
            continue
        pid = str(dados.get("pedido_id", ""))
        if pid not in pendentes:
            continue
        if msg.topic() == TOPICO_ESTOQUE_RESERVADO or dados.get("etapa") == "ESTOQUE":
            encontrados[pid] = dados

    for pid, dados in encontrados.items():
        evento = ("INFO", "ESTOQUE_RESERVADO") if dados.get("etapa") is None else ("ERROR", "ESTOQUE_RECUSADO")
        publicar_log(evento[0], evento[1], pid, dados.get("ts_evento"))
        cursor.execute("UPDATE pedidos_processados SET publicado = 1 WHERE pedido_id = ?;", (pid,))
    db_conn.commit()
    print(f"[estoque] {len(encontrados)} já estavam publicados; {len(pendentes) - len(encontrados)} serão reemitidos.")


# ----------------------------------------------------------------------
# Lógica de decisão (independente do Kafka: recebe funções de publicação)
# ----------------------------------------------------------------------

def _payload_pedido(pedido_data, etapa=None, motivo=None):
    p = {
        "pedido_id": str(pedido_data.get("pedido_id", "")),
        "cliente_id": str(pedido_data.get("cliente_id", "")),
        "sku": str(pedido_data.get("sku", "")),
        "quantidade": int(pedido_data.get("quantidade", 0)),
        "valor": float(pedido_data.get("valor", 0.0)),
        "ts_evento": pedido_data.get("ts_evento"),
        "etapa": etapa,
        "motivo": motivo,
    }
    return p


def _emitir_resultado(resultado, pedido_data, campos_pedido_schema, publicar, publicar_log):
    """Publica o resultado e o log de uma decisão já gravada no SQLite."""
    pedido_id = str(pedido_data.get("pedido_id", ""))
    ts = pedido_data.get("ts_evento")

    if resultado == RESERVADO:
        payload = _payload_pedido(pedido_data)
        topico, chave = TOPICO_ESTOQUE_RESERVADO, payload["cliente_id"]
        nivel, evento = "INFO", "ESTOQUE_RESERVADO"
    else:
        payload = _payload_pedido(pedido_data, etapa="ESTOQUE", motivo=resultado)
        topico, chave = TOPICO_PEDIDOS_RECUSADOS, pedido_id
        nivel, evento = "ERROR", "ESTOQUE_RECUSADO"

    if "canal_venda" in campos_pedido_schema:
        payload["canal_venda"] = str(pedido_data.get("canal_venda") or "desconhecido")

    publicar(topico, chave, payload)
    publicar_log(nivel, evento, pedido_id, ts)


def processar_pedido_validado(conn, pedido_data, origem, campos_pedido_schema, publicar, publicar_log):
    """
    Reserva de estoque idempotente. `origem` identifica a mensagem lida
    ("partição:offset"). O saldo e a linha de controle são gravados no mesmo commit.
    """
    cursor = conn.cursor()
    pedido_id = str(pedido_data.get("pedido_id", ""))
    sku = str(pedido_data.get("sku", ""))
    quantidade = int(pedido_data.get("quantidade", 0))
    ts = pedido_data.get("ts_evento")

    cursor.execute(
        "SELECT offset_origem, resultado, publicado FROM pedidos_processados WHERE pedido_id = ?;",
        (pedido_id,)
    )
    visto = cursor.fetchone()

    if visto is not None:
        offset_origem, resultado, publicado = visto
        if offset_origem == origem and resultado:
            # Mesma mensagem relida após queda: refaz a publicação, sem tocar no saldo,
            # a menos que o broker já a tenha confirmado.
            if not publicado:
                _emitir_resultado(resultado, pedido_data, campos_pedido_schema, publicar, publicar_log)
        else:
            # Cópia do pedido (offset diferente): descarta.
            publicar_log("WARN", "PEDIDO_DUPLICADO", pedido_id, ts)
        return

    cursor.execute("SELECT quantidade FROM saldo_estoque WHERE sku = ?;", (sku,))
    row = cursor.fetchone()

    if row is None:
        resultado = "SKU_INEXISTENTE"
    elif row[0] < quantidade:
        resultado = "SEM_ESTOQUE"
    else:
        resultado = RESERVADO
        cursor.execute(
            "UPDATE saldo_estoque SET quantidade = quantidade - ? WHERE sku = ?;",
            (quantidade, sku)
        )

    cursor.execute(
        "INSERT INTO pedidos_processados (pedido_id, offset_origem, resultado) VALUES (?, ?, ?);",
        (pedido_id, origem, resultado)
    )
    conn.commit()  # estado durável ANTES de publicar; a reentrega reemite a partir dele

    _emitir_resultado(resultado, pedido_data, campos_pedido_schema, publicar, publicar_log)


def processar_recusa_pagamento(conn, pedido_data, origem, publicar_log):
    """Compensação: devolve a reserva uma única vez por pedido."""
    cursor = conn.cursor()
    pedido_id = str(pedido_data.get("pedido_id", ""))
    ts = pedido_data.get("ts_evento")

    # Só devolve o que este serviço de fato reservou.
    cursor.execute(
        "SELECT resultado FROM pedidos_processados WHERE pedido_id = ?;",
        (pedido_id,)
    )
    reserva = cursor.fetchone()
    if reserva is None or reserva[0] != RESERVADO:
        print(f"[estoque] Recusa de pagamento para {pedido_id} sem reserva registrada; ignorada.")
        return
    sku = str(pedido_data.get("sku", ""))
    quantidade = int(pedido_data.get("quantidade", 0))

    cursor.execute(
        "SELECT offset_origem FROM compensacoes_processadas WHERE pedido_id = ?;",
        (pedido_id,)
    )
    visto = cursor.fetchone()

    if visto is None:
        cursor.execute(
            "UPDATE saldo_estoque SET quantidade = quantidade + ? WHERE sku = ?;",
            (quantidade, sku)
        )
        cursor.execute(
            "INSERT INTO compensacoes_processadas (pedido_id, offset_origem) VALUES (?, ?);",
            (pedido_id, origem)
        )
        conn.commit()
        publicar_log("INFO", "ESTOQUE_DEVOLVIDO", pedido_id, ts)
    elif visto[0] == origem:
        # Mesma mensagem relida após queda: só refaz o log (o saldo já foi devolvido).
        publicar_log("INFO", "ESTOQUE_DEVOLVIDO", pedido_id, ts)
    # Outro offset para o mesmo pedido: compensação repetida, ignora.


def main():
    if "--exportar" in sys.argv:
        exportar_estoque_csv(DB_PATH)
        sys.exit(0)

    db_conn = inicializar_banco(DB_PATH)
    carregar_estoque_inicial(db_conn)

    print(f"[estoque] Conectando ao Kafka em {BOOTSTRAP} | Schema Registry: {REGISTRY_URL}")
    registry_client = SchemaRegistryClient({"url": REGISTRY_URL})

    pedido_schema_str = obter_schema_str(registry_client, f"{TOPICO_ESTOQUE_RESERVADO}-value", "PedidoEvento.v1.avsc")
    log_schema_str = obter_schema_str(registry_client, f"{TOPICO_LOGS}-value", "LogEvento.v1.avsc")

    pedido_schema_json = json.loads(pedido_schema_str)
    campos_pedido_schema = {f["name"] for f in pedido_schema_json.get("fields", [])}

    pedido_serializer = AvroSerializer(registry_client, pedido_schema_str)
    log_serializer = AvroSerializer(registry_client, log_schema_str)
    deserializer = AvroDeserializer(registry_client)

    consumidor = Consumer({
        "bootstrap.servers": BOOTSTRAP,
        "group.id": GROUP_ID,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        # pedidos-recusados também é escrito pelo pagamento em transações: recusas de
        # transações abortadas não podem disparar compensação.
        "isolation.level": "read_committed"
    })

    produtor = Producer({
        "bootstrap.servers": BOOTSTRAP,
        "acks": "all",
        "enable.idempotence": True,   # retentativas internas não duplicam mensagens
        "retries": 5
    })

    erros_entrega = []

    def ao_entregar(err, _msg):
        if err is not None:
            erros_entrega.append(err)

    def publicar(topico, chave, payload):
        dados = pedido_serializer(payload, SerializationContext(topico, MessageField.VALUE))
        produtor.produce(topic=topico, key=chave.encode("utf-8"), value=dados, on_delivery=ao_entregar)

    def publicar_log(nivel, evento, pedido_id, ts_evento):
        payload = {
            "servico": "estoque",
            "nivel": nivel,
            "evento": evento,
            "pedido_id": pedido_id,
            "ts_evento": ts_evento
        }
        dados = log_serializer(payload, SerializationContext(TOPICO_LOGS, MessageField.VALUE))
        produtor.produce(topic=TOPICO_LOGS, key=pedido_id.encode("utf-8"), value=dados, on_delivery=ao_entregar)

    garantir_topicos_existentes(BOOTSTRAP, [TOPICO_PEDIDOS_VALIDADOS, TOPICO_PEDIDOS_RECUSADOS, TOPICO_ESTOQUE_RESERVADO, TOPICO_LOGS])

    reconciliar_publicacoes(db_conn, deserializer, publicar_log)
    if produtor.flush(30) > 0 or erros_entrega:
        raise RuntimeError(f"Falha ao reemitir logs na partida: {erros_entrega}")

    consumidor.subscribe([TOPICO_PEDIDOS_VALIDADOS, TOPICO_PEDIDOS_RECUSADOS])
    print(f"[estoque] Inscrito nos tópicos '{TOPICO_PEDIDOS_VALIDADOS}' e '{TOPICO_PEDIDOS_RECUSADOS}'.")

    try:
        while rodando:
            msg = consumidor.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() in (KafkaError._PARTITION_EOF, KafkaError._UNKNOWN_TOPIC, KafkaError.UNKNOWN_TOPIC_OR_PART):
                    continue
                raise KafkaException(msg.error())

            topico_origem = msg.topic()

            try:
                pedido_data = deserializer(
                    msg.value(),
                    SerializationContext(topico_origem, MessageField.VALUE)
                )
            except Exception as e:
                print(f"[estoque] Erro de desserialização Avro: {e}")
                consumidor.commit(msg, asynchronous=False)
                continue

            origem = f"{msg.partition()}:{msg.offset()}"

            if topico_origem == TOPICO_PEDIDOS_VALIDADOS:
                processar_pedido_validado(db_conn, pedido_data, origem, campos_pedido_schema, publicar, publicar_log)
            elif topico_origem == TOPICO_PEDIDOS_RECUSADOS:
                # Só a recusa vinda do PAGAMENTO exige compensação
                if pedido_data.get("etapa") == "PAGAMENTO":
                    processar_recusa_pagamento(db_conn, pedido_data, origem, publicar_log)

            # Só confirma o offset se tudo foi realmente entregue ao broker
            pendentes = produtor.flush(30)
            if pendentes > 0 or erros_entrega:
                raise RuntimeError(
                    f"Falha ao publicar ({pendentes} pendentes, erros: {erros_entrega}); "
                    "offset não confirmado, a mensagem será reprocessada."
                )
            if topico_origem == TOPICO_PEDIDOS_VALIDADOS:
                db_conn.execute(
                    "UPDATE pedidos_processados SET publicado = 1 WHERE pedido_id = ? AND offset_origem = ?;",
                    (str(pedido_data.get("pedido_id", "")), origem)
                )
                db_conn.commit()
            consumidor.commit(msg, asynchronous=False)

    finally:
        print("[estoque] Encerrando serviço...")
        try:
            produtor.flush(5)
        finally:
            consumidor.close()
            db_conn.close()
        print("[estoque] Serviço finalizado.")


if __name__ == "__main__":
    main()
