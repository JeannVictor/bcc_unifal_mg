#!/usr/bin/env python3
"""
servicos/pagamento.py - Serviço de Validação de Crédito e Processamento de Pagamento.

Consome:
- clientes (JSON) para carregar a base de clientes (Fase de Bootstrap)
- estoque-reservado (Avro) com isolation.level=read_committed

Publica:
- pedidos-confirmados (Avro, chave: pedido_id)
- pedidos-recusados (Avro, etapa=PAGAMENTO, chave: pedido_id)
- logs-eventos (Avro, chave: pedido_id)

Garantia de entrega: Exactly-once transacional (consome-transforma-produz).
Resultado, log e offset de entrada entram na mesma transação. Se a transação falhar,
ela é abortada e o consumidor volta ao offset da mensagem (seek) para tentar de novo.

Entrada com repetição: o estoque é at-least-once e, ao reprocessar após uma queda, reemite
o mesmo resultado em 'estoque-reservado'. Para que isso não vire dois pedidos confirmados,
o pagamento guarda o conjunto de pedido_id que já decidiu. Esse conjunto é reconstruído na
partida a partir dos próprios tópicos de saída (lidos com read_committed), que são escritos
na mesma transação do offset; assim ele nunca diverge do que foi realmente confirmado.
Uma repetição só avança o offset (transação vazia) e não produz resultado nem log.
"""

import json
import os
import signal
import sys
import time
from pathlib import Path
from confluent_kafka import Consumer, KafkaError, KafkaException, Producer, TopicPartition, OFFSET_BEGINNING
from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer, AvroDeserializer
from confluent_kafka.serialization import MessageField, SerializationContext

# Variáveis de ambiente padrão
BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9094")
REGISTRY_URL = os.environ.get("SCHEMA_REGISTRY_URL", "http://localhost:8081")

GROUP_ID = "grp-pagamento"
TRANSACTIONAL_ID = "grp-pagamento-tx-id"

TOPICO_CLIENTES = "clientes"
TOPICO_ESTOQUE_RESERVADO = "estoque-reservado"
TOPICO_CONFIRMADOS = "pedidos-confirmados"
TOPICO_RECUSADOS = "pedidos-recusados"
TOPICO_LOGS = "logs-eventos"

# Falhas seguidas na mesma mensagem antes de desistir (o serviço cai com erro visível
# em vez de pular a mensagem em silêncio)
MAX_TENTATIVAS = 5

RAIZ = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = RAIZ / "schemas"

rodando = True


def signal_handler(sig, frame):
    global rodando
    print("\n[pagamento] Solicitando encerramento gracioso...")
    rodando = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def garantir_topicos_existentes(bootstrap_servers, topicos):
    """Garante a existência dos tópicos necessários no Kafka."""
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
            except Exception:
                pass


def carregar_clientes(bootstrap_servers):
    """Carrega o cadastro de clientes a partir do tópico 'clientes' (JSON) via Watermark Offsets."""
    print("[pagamento] Carregando mapa de clientes...")
    consumidor_cli = Consumer({
        "bootstrap.servers": bootstrap_servers,
        "group.id": f"{GROUP_ID}-cli-loader-{int(time.time())}",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False
    })

    tp = TopicPartition(TOPICO_CLIENTES, 0)
    consumidor_cli.assign([tp])
    low, high = consumidor_cli.get_watermark_offsets(tp, timeout=10.0)

    clientes = {}
    if high > 0:
        while rodando:
            msg = consumidor_cli.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() in (KafkaError._PARTITION_EOF, KafkaError._UNKNOWN_TOPIC):
                    break
                continue

            try:
                data = json.loads(msg.value().decode("utf-8"))
                cliente_id = str(data.get("cliente_id", ""))
                if cliente_id:
                    clientes[cliente_id] = {
                        "status": str(data.get("status", "")).strip().lower(),
                        "limite_pedido": float(data.get("limite_pedido", 0.0))
                    }
            except Exception as e:
                print(f"[pagamento] Erro ao processar cliente: {e}")

            if msg.offset() >= high - 1:
                break

    consumidor_cli.close()
    print(f"[pagamento] Carga de clientes concluída. {len(clientes)} clientes carregados.")
    return clientes


def carregar_ja_decididos(bootstrap_servers, deserializer, tempo_maximo=60):
    """
    Reconstrói o conjunto de pedido_id que este serviço já confirmou ou recusou (etapa
    PAGAMENTO), lendo os tópicos de saída com read_committed até o fim. Deve rodar DEPOIS
    de init_transactions(): ele aborta uma transação pendente de uma execução morta, e sem
    isso a leitura read_committed ficaria presa nela.
    """
    print("[pagamento] Reconstruindo pedidos já decididos a partir dos tópicos de saída...")
    consumidor = Consumer({
        "bootstrap.servers": bootstrap_servers,
        "group.id": f"{GROUP_ID}-decididos-{int(time.time())}",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.partition.eof": True,
        "isolation.level": "read_committed"
    })

    meta = consumidor.list_topics(timeout=10)
    particoes = []
    for topico in (TOPICO_CONFIRMADOS, TOPICO_RECUSADOS):
        if topico in meta.topics and meta.topics[topico].error is None:
            particoes += [TopicPartition(topico, p, OFFSET_BEGINNING) for p in meta.topics[topico].partitions]

    decididos = set()
    if not particoes:
        consumidor.close()
        return decididos

    consumidor.assign(particoes)
    pendentes = {(tp.topic, tp.partition) for tp in particoes}
    limite = time.time() + tempo_maximo
    try:
        while pendentes and rodando:
            if time.time() > limite:
                raise TimeoutError(f"Tempo esgotado ao reconstruir pedidos decididos; faltou: {sorted(pendentes)}")
            msg = consumidor.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    pendentes.discard((msg.topic(), msg.partition()))
                    continue
                raise KafkaException(msg.error())
            try:
                dados = deserializer(msg.value(), SerializationContext(msg.topic(), MessageField.VALUE))
            except Exception as e:
                print(f"[pagamento] Erro ao ler saída anterior: {e}")
                continue
            # 'pedidos-recusados' também recebe as recusas do estoque; só as do pagamento contam
            if msg.topic() == TOPICO_CONFIRMADOS or dados.get("etapa") == "PAGAMENTO":
                decididos.add(str(dados.get("pedido_id", "")))
    finally:
        consumidor.close()

    print(f"[pagamento] {len(decididos)} pedidos já decididos em execuções anteriores.")
    return decididos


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


def decidir(clientes_map, cliente_id, valor):
    """Regras de pagamento. Devolve o motivo da recusa, ou None se aprovado."""
    cliente_info = clientes_map.get(cliente_id)
    if cliente_info is None:
        return "CLIENTE_INEXISTENTE"
    if cliente_info["status"] != "ativo":
        return "CLIENTE_BLOQUEADO"
    if valor > cliente_info["limite_pedido"]:
        return "LIMITE_EXCEDIDO"
    return None


def main():
    garantir_topicos_existentes(BOOTSTRAP, [TOPICO_CLIENTES, TOPICO_ESTOQUE_RESERVADO, TOPICO_CONFIRMADOS, TOPICO_RECUSADOS, TOPICO_LOGS])
    clientes_map = carregar_clientes(BOOTSTRAP)

    print(f"[pagamento] Conectando ao Kafka em {BOOTSTRAP} | Schema Registry: {REGISTRY_URL}")
    registry_client = SchemaRegistryClient({"url": REGISTRY_URL})

    pedido_schema_str = obter_schema_str(registry_client, f"{TOPICO_CONFIRMADOS}-value", "PedidoEvento.v1.avsc")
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
        "isolation.level": "read_committed"
    })

    produtor = Producer({
        "bootstrap.servers": BOOTSTRAP,
        "transactional.id": TRANSACTIONAL_ID,
        "acks": "all",
        "retries": 5
    })

    produtor.init_transactions()
    ja_decididos = carregar_ja_decididos(BOOTSTRAP, deserializer)

    consumidor.subscribe([TOPICO_ESTOQUE_RESERVADO])
    print(f"[pagamento] Inscrito no tópico '{TOPICO_ESTOQUE_RESERVADO}'. Aguardando mensagens...")

    falhas_seguidas = 0

    try:
        while rodando:
            msg = consumidor.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() in (KafkaError._PARTITION_EOF, KafkaError._UNKNOWN_TOPIC, KafkaError.UNKNOWN_TOPIC_OR_PART):
                    continue
                raise KafkaException(msg.error())

            try:
                pedido_data = deserializer(
                    msg.value(),
                    SerializationContext(TOPICO_ESTOQUE_RESERVADO, MessageField.VALUE)
                )
            except Exception as e:
                print(f"[pagamento] Erro de desserialização Avro: {e}")
                consumidor.commit(msg, asynchronous=False)
                continue

            pedido_id = str(pedido_data.get("pedido_id", ""))
            cliente_id = str(pedido_data.get("cliente_id", ""))
            sku = str(pedido_data.get("sku", ""))
            quantidade = int(pedido_data.get("quantidade", 0))
            valor = float(pedido_data.get("valor", 0.0))
            ts_evento = pedido_data.get("ts_evento")

            produtor.begin_transaction()

            try:
                repetido = pedido_id in ja_decididos
                if repetido:
                    print(f"[pagamento] Pedido {pedido_id} repetido na entrada; apenas avança o offset.")
                else:
                    motivo = decidir(clientes_map, cliente_id, valor)

                    payload = {
                        "pedido_id": pedido_id,
                        "cliente_id": cliente_id,
                        "sku": sku,
                        "quantidade": quantidade,
                        "valor": valor,
                        "ts_evento": ts_evento,
                        "etapa": None if motivo is None else "PAGAMENTO",
                        "motivo": motivo
                    }
                    if "canal_venda" in campos_pedido_schema:
                        payload["canal_venda"] = str(pedido_data.get("canal_venda") or "desconhecido")

                    if motivo is None:
                        topico_saida, nivel, evento = TOPICO_CONFIRMADOS, "INFO", "PAGAMENTO_CONFIRMADO"
                    else:
                        topico_saida, nivel, evento = TOPICO_RECUSADOS, "ERROR", "PAGAMENTO_RECUSADO"

                    pedido_bytes = pedido_serializer(payload, SerializationContext(topico_saida, MessageField.VALUE))
                    produtor.produce(topic=topico_saida, key=pedido_id.encode("utf-8"), value=pedido_bytes)

                    log_payload = {
                        "servico": "pagamento",
                        "nivel": nivel,
                        "evento": evento,
                        "pedido_id": pedido_id,
                        "ts_evento": ts_evento
                    }
                    log_bytes = log_serializer(log_payload, SerializationContext(TOPICO_LOGS, MessageField.VALUE))
                    produtor.produce(topic=TOPICO_LOGS, key=pedido_id.encode("utf-8"), value=log_bytes)


                offsets = [TopicPartition(msg.topic(), msg.partition(), msg.offset() + 1)]
                produtor.send_offsets_to_transaction(offsets, consumidor.consumer_group_metadata())
                produtor.commit_transaction()
                if not repetido:
                    ja_decididos.add(pedido_id)
                falhas_seguidas = 0

            except Exception as tx_err:
                falhas_seguidas += 1
                print(f"[pagamento] Erro na transação para pedido {pedido_id} "
                      f"(tentativa {falhas_seguidas}/{MAX_TENTATIVAS}): {tx_err}. Abortando...")
                try:
                    produtor.abort_transaction()
                except Exception as abort_err:
                    # Erro fatal do produtor transacional: o serviço cai e o reinício se recupera
                    print(f"[pagamento] Falha ao abortar a transação: {abort_err}")
                    raise

                if falhas_seguidas >= MAX_TENTATIVAS:
                    raise RuntimeError(f"Pedido {pedido_id} falhou {MAX_TENTATIVAS} vezes seguidas.") from tx_err

                # O consumidor já avançou a posição: volta ao offset da mensagem para
                # tentar de novo, em vez de pulá-la até o próximo reinício.
                consumidor.seek(TopicPartition(msg.topic(), msg.partition(), msg.offset()))
                time.sleep(1.0)

    finally:
        print("[pagamento] Encerrando serviço...")
        consumidor.close()
        print("[pagamento] Serviço finalizado.")


if __name__ == "__main__":
    main()
