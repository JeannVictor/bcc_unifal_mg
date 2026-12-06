#!/usr/bin/env python3
"""
servicos/pedidos.py - Serviço de Validação e Ingestão de Pedidos.

Consome mensagens do tópico 'pedidos' (JSON), valida a integridade e os tipos
dos campos, roteia pedidos válidos para 'pedidos-validados' (Avro) e inválidos
para 'pedidos-dlq' (JSON), além de registrar eventos estruturados em 'logs-eventos' (Avro).

Garantia de entrega: At-least-once com commit manual de offset pós-publicação.
"""

import json
import math
import os
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from confluent_kafka import Consumer, KafkaError, KafkaException, Producer
from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer
from confluent_kafka.serialization import MessageField, SerializationContext

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9094")
REGISTRY_URL = os.environ.get("SCHEMA_REGISTRY_URL", "http://localhost:8081")

GROUP_ID = "grp-pedidos"
TOPICO_ENTRADA = "pedidos"
TOPICO_VALIDADOS = "pedidos-validados"
TOPICO_DLQ = "pedidos-dlq"
TOPICO_LOGS = "logs-eventos"

RAIZ = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = RAIZ / "schemas"

rodando = True


def signal_handler(sig, frame):
    global rodando
    print("\n[pedidos] Solicitando encerramento gracioso...")
    rodando = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def garantir_topicos_existentes(bootstrap_servers, topicos):
    """Garante que os tópicos necessários existam no Kafka antes do consumo/produção."""
    admin = AdminClient({"bootstrap.servers": bootstrap_servers})
    meta = admin.list_topics(timeout=5)
    novos = [NewTopic(t, num_partitions=1, replication_factor=1) for t in topicos if t not in meta.topics]
    if novos:
        fs = admin.create_topics(novos)
        for topic, f in fs.items():
            try:
                f.result()
            except Exception:
                pass


def parse_timestamp(ts_val):
    """Converte ISO 8601 ou epoch millisecond em datetime com timezone UTC."""
    if ts_val is None:
        return None
    if isinstance(ts_val, (int, float)):
        ts_sec = ts_val / 1000.0 if ts_val > 1e11 else float(ts_val)
        return datetime.fromtimestamp(ts_sec, tz=timezone.utc)
    if isinstance(ts_val, str):
        ts_str = ts_val.strip()
        if not ts_str:
            return None
        try:
            dt = datetime.fromisoformat(ts_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            return None
    return None


def obter_schema_str(registry_client, subject, arquivo_fallback):
    try:
        versao = registry_client.get_latest_version(subject)
        return versao.schema.schema_str
    except Exception:
        caminho = SCHEMAS_DIR / arquivo_fallback
        if caminho.exists():
            return caminho.read_text(encoding="utf-8")
        raise RuntimeError(f"Não foi possível carregar schema para {subject}")


def validar_pedido(raw_msg):
    campos_obrigatorios = ["pedido_id", "cliente_id", "sku", "quantidade", "valor", "timestamp"]
    for c in campos_obrigatorios:
        val = raw_msg.get(c)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            return False, "CAMPO_AUSENTE", None, None, None

    qtd_raw = raw_msg.get("quantidade")
    if isinstance(qtd_raw, bool):
        return False, "QUANTIDADE_INVALIDA", None, None, None
    try:
        qtd_float = float(qtd_raw)
        if not qtd_float.is_integer() or qtd_float <= 0:
            return False, "QUANTIDADE_INVALIDA", None, None, None
        qtd_int = int(qtd_float)
    except (ValueError, TypeError):
        return False, "QUANTIDADE_INVALIDA", None, None, None

    val_raw = raw_msg.get("valor")
    if isinstance(val_raw, bool):
        return False, "VALOR_INVALIDO", None, None, None
    try:
        val_float = float(val_raw)
        if not math.isfinite(val_float) or val_float <= 0:
            return False, "VALOR_INVALIDO", None, None, None
    except (ValueError, TypeError):
        return False, "VALOR_INVALIDO", None, None, None

    ts_dt = parse_timestamp(raw_msg.get("timestamp"))
    if ts_dt is None:
        return False, "CAMPO_AUSENTE", None, None, None

    return True, None, qtd_int, val_float, ts_dt


def main():
    print(f"[pedidos] Conectando ao Kafka em {BOOTSTRAP} | Schema Registry: {REGISTRY_URL}")
    garantir_topicos_existentes(BOOTSTRAP, [TOPICO_ENTRADA, TOPICO_VALIDADOS, TOPICO_DLQ, TOPICO_LOGS])

    registry_client = SchemaRegistryClient({"url": REGISTRY_URL})

    pedido_schema_str = obter_schema_str(registry_client, f"{TOPICO_VALIDADOS}-value", "PedidoEvento.v1.avsc")
    log_schema_str = obter_schema_str(registry_client, f"{TOPICO_LOGS}-value", "LogEvento.v1.avsc")

    pedido_schema_json = json.loads(pedido_schema_str)
    campos_pedido_schema = {f["name"] for f in pedido_schema_json.get("fields", [])}

    pedido_serializer = AvroSerializer(registry_client, pedido_schema_str)
    log_serializer = AvroSerializer(registry_client, log_schema_str)

    consumidor = Consumer({
        "bootstrap.servers": BOOTSTRAP,
        "group.id": GROUP_ID,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })

    produtor = Producer({
        "bootstrap.servers": BOOTSTRAP,
        "acks": "all",
        "enable.idempotence": True,   # retentativas internas não duplicam mensagens
        "retries": 5,
    })

    erros_entrega = []

    def ao_entregar(err, _msg):
        if err is not None:
            erros_entrega.append(err)

    consumidor.subscribe([TOPICO_ENTRADA])
    print(f"[pedidos] Inscrito no tópico '{TOPICO_ENTRADA}'. Aguardando mensagens...")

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
                raw_data = json.loads(msg.value().decode("utf-8"))
                if not isinstance(raw_data, dict):
                    raise ValueError("mensagem não é um objeto JSON")
            except Exception:
                raw_data = {"raw": msg.value().decode("utf-8", errors="replace")}
                valido = False
                motivo = "CAMPO_AUSENTE"
                qtd_int, val_float, ts_dt = None, None, None
            else:
                valido, motivo, qtd_int, val_float, ts_dt = validar_pedido(raw_data)

            pedido_id = str(raw_data.get("pedido_id", "")) if raw_data.get("pedido_id") else ""
            sku = str(raw_data.get("sku", "")) if raw_data.get("sku") else ""

            if valido:
                pedido_payload = {
                    "pedido_id": pedido_id,
                    "cliente_id": str(raw_data["cliente_id"]),
                    "sku": sku,
                    "quantidade": qtd_int,
                    "valor": val_float,
                    "ts_evento": ts_dt,
                    "etapa": None,
                    "motivo": None,
                }
                if "canal_venda" in campos_pedido_schema:
                    pedido_payload["canal_venda"] = str(raw_data.get("canal_venda") or "desconhecido")

                avro_bytes = pedido_serializer(
                    pedido_payload,
                    SerializationContext(TOPICO_VALIDADOS, MessageField.VALUE)
                )

                produtor.produce(
                    topic=TOPICO_VALIDADOS,
                    key=sku.encode("utf-8"),
                    value=avro_bytes,
                    on_delivery=ao_entregar
                )

                log_payload = {
                    "servico": "pedidos",
                    "nivel": "INFO",
                    "evento": "PEDIDO_VALIDADO",
                    "pedido_id": pedido_id,
                    "ts_evento": ts_dt
                }
                log_bytes = log_serializer(
                    log_payload,
                    SerializationContext(TOPICO_LOGS, MessageField.VALUE)
                )

                produtor.produce(
                    topic=TOPICO_LOGS,
                    key=pedido_id.encode("utf-8"),
                    value=log_bytes,
                    on_delivery=ao_entregar
                )

            else:
                dlq_payload = {
                    "pedido_id": pedido_id if pedido_id else None,
                    "motivo": motivo,
                    "original": raw_data
                }
                dlq_bytes = json.dumps(dlq_payload, ensure_ascii=False).encode("utf-8")

                produtor.produce(
                    topic=TOPICO_DLQ,
                    key=pedido_id.encode("utf-8") if pedido_id else None,
                    value=dlq_bytes,
                    on_delivery=ao_entregar
                )

                ts_log = ts_dt or parse_timestamp(raw_data.get("timestamp"))
                log_payload = {
                    "servico": "pedidos",
                    "nivel": "ERROR",
                    "evento": "PEDIDO_INVALIDO",
                    "pedido_id": pedido_id,
                    "ts_evento": ts_log
                }
                log_bytes = log_serializer(
                    log_payload,
                    SerializationContext(TOPICO_LOGS, MessageField.VALUE)
                )

                produtor.produce(
                    topic=TOPICO_LOGS,
                    key=pedido_id.encode("utf-8"),
                    value=log_bytes,
                    on_delivery=ao_entregar
                )

            # Só confirma o offset se tudo foi realmente entregue ao broker
            pendentes = produtor.flush(30)
            if pendentes > 0 or erros_entrega:
                raise RuntimeError(
                    f"Falha ao publicar ({pendentes} pendentes, erros: {erros_entrega}); "
                    "offset não confirmado, a mensagem será reprocessada."
                )
            consumidor.commit(msg, asynchronous=False)

    finally:
        print("[pedidos] Encerrando consumidor e produtor...")
        produtor.flush(timeout=5)
        consumidor.close()
        print("[pedidos] Serviço finalizado.")


if __name__ == "__main__":
    main()