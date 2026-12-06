#!/usr/bin/env python3
"""
servicos/metricas.py - Serviço de Agregação de Métricas por Janela de Tempo.

Consome:
- logs-eventos (Avro)

Persiste:
- Estado local em SQLite (metricas.db) para deduplicação por (servico, pedido_id, evento)
  e agregação por (janela_minuto, servico, nivel).

Suporta CLI --exportar para gravar saida/metricas.csv.
"""

import csv
import json
import os
import signal
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from confluent_kafka import Consumer, KafkaError, KafkaException
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroDeserializer
from confluent_kafka.serialization import MessageField, SerializationContext

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9094")
REGISTRY_URL = os.environ.get("SCHEMA_REGISTRY_URL", "http://localhost:8081")

GROUP_ID = "grp-metricas"
TOPICO_LOGS = "logs-eventos"

RAIZ = Path(__file__).resolve().parent.parent
DB_PATH = RAIZ / "metricas.db"

rodando = True

def signal_handler(sig, frame):
    global rodando
    print("\n[metricas] Solicitando encerramento gracioso...")
    rodando = False

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

def inicializar_banco(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs_vistos (
            servico TEXT,
            pedido_id TEXT,
            evento TEXT,
            PRIMARY KEY (servico, pedido_id, evento)
        );
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metricas_agregadas (
            janela_minuto TEXT,
            servico TEXT,
            nivel TEXT,
            quantidade INTEGER DEFAULT 0,
            PRIMARY KEY (janela_minuto, servico, nivel)
        );
    """)
    
    conn.commit()
    return conn

def truncar_janela_minuto(ts_val):
    if ts_val is None:
        return "sem_janela"
    if isinstance(ts_val, datetime):
        if ts_val.tzinfo is None:
            ts_val = ts_val.replace(tzinfo=timezone.utc)
        else:
            ts_val = ts_val.astimezone(timezone.utc)
        return ts_val.strftime("%Y-%m-%dT%H:%M")
    if isinstance(ts_val, (int, float)):
        ts_sec = ts_val / 1000.0 if ts_val > 1e11 else float(ts_val)
        dt = datetime.fromtimestamp(ts_sec, tz=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M")
    if isinstance(ts_val, str):
        ts_str = ts_val.strip()
        if not ts_str:
            return "sem_janela"
        try:
            dt = datetime.fromisoformat(ts_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                dt = dt.astimezone(timezone.utc)
            return dt.strftime("%Y-%m-%dT%H:%M")
        except ValueError:
            return "sem_janela"
    return "sem_janela"

def exportar_metricas_csv(db_path):
    saida_dir = RAIZ / "saida"
    saida_dir.mkdir(parents=True, exist_ok=True)
    arquivo_csv = saida_dir / "metricas.csv"

    conn = inicializar_banco(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT janela_minuto, servico, nivel, quantidade 
        FROM metricas_agregadas 
        ORDER BY janela_minuto ASC, servico ASC, nivel ASC;
    """)
    rows = cursor.fetchall()

    with open(arquivo_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["janela_minuto", "servico", "nivel", "quantidade"])
        for janela, servico, nivel, quantidade in rows:
            writer.writerow([janela, servico, nivel, quantidade])

    conn.close()
    print(f"[metricas] Exportação concluída. Arquivo gravado em: {arquivo_csv} ({len(rows)} linhas).")

def main():
    if "--exportar" in sys.argv:
        exportar_metricas_csv(DB_PATH)
        sys.exit(0)

    db_conn = inicializar_banco(DB_PATH)
    cursor = db_conn.cursor()

    registry_client = SchemaRegistryClient({"url": REGISTRY_URL})
    deserializer = AvroDeserializer(registry_client)

    consumidor = Consumer({
        "bootstrap.servers": BOOTSTRAP,
        "group.id": GROUP_ID,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        # os logs do pagamento são escritos em transações: os de transações abortadas
        # não são fatos e não podem ser contados
        "isolation.level": "read_committed"
    })

    consumidor.subscribe([TOPICO_LOGS])
    print(f"[metricas] Inscrito no tópico '{TOPICO_LOGS}'. Aguardando logs...")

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
                log_data = deserializer(msg.value(), SerializationContext(msg.topic(), MessageField.VALUE))
            except Exception as e:
                print(f"[metricas] Erro na desserialização do log: {e}")
                consumidor.commit(msg, asynchronous=False)
                continue

            servico = str(log_data.get("servico", ""))
            pedido_id = str(log_data.get("pedido_id", ""))
            evento = str(log_data.get("evento", ""))
            nivel = str(log_data.get("nivel", ""))
            ts_evento = log_data.get("ts_evento")

            cursor.execute("""
                SELECT 1 FROM logs_vistos WHERE servico = ? AND pedido_id = ? AND evento = ?;
            """, (servico, pedido_id, evento))

            if cursor.fetchone() is None:
                janela = truncar_janela_minuto(ts_evento)
                
                cursor.execute("""
                    INSERT INTO logs_vistos (servico, pedido_id, evento) VALUES (?, ?, ?);
                """, (servico, pedido_id, evento))
                
                cursor.execute("""
                    INSERT INTO metricas_agregadas (janela_minuto, servico, nivel, quantidade)
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(janela_minuto, servico, nivel) DO UPDATE SET
                    quantidade = quantidade + 1;
                """, (janela, servico, nivel))

                db_conn.commit()

            consumidor.commit(msg, asynchronous=False)

    finally:
        print("[metricas] Encerrando serviço...")
        consumidor.close()
        db_conn.close()
        print("[metricas] Serviço finalizado.")

if __name__ == "__main__":
    main()