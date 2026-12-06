"""Interpretação e validação dos eventos.

A mesma função é usada na ingestão em lote e no painel em streaming, o que
garante que os dois lados apliquem exatamente as mesmas regras.
"""
from pyspark.sql import Column, DataFrame
from pyspark.sql import functions as F

from .esquema import CANAIS, FORMAS_PAGAMENTO, SCHEMA_EVENTO, STATUS, UFS

# Ordem de avaliação: o primeiro motivo verdadeiro é o registrado.
MOTIVOS = [
    "json_invalido",
    "id_evento_nulo",
    "sku_nulo",
    "quantidade_nula",
    "cliente_nulo",
    "status_nulo",
    "campo_obrigatorio_nulo",
    "quantidade_invalida",
    "desconto_invalido",
    "frete_invalido",
    "sku_fora_catalogo",
    "preco_divergente",
    "canal_invalido",
    "pagamento_invalido",
    "status_invalido",
    "uf_invalida",
    "ts_invalido",
]


def _motivo() -> Column:
    c = F.col
    regras = [
        (c("_corrupt_record").isNotNull() | c("id_evento").isNull() & c("ts_evento").isNull(), "json_invalido"),
        (c("id_evento").isNull(), "id_evento_nulo"),
        (c("sku").isNull(), "sku_nulo"),
        (c("quantidade").isNull(), "quantidade_nula"),
        (c("cliente_id").isNull(), "cliente_nulo"),
        (c("status").isNull(), "status_nulo"),
        (c("id_pedido").isNull() | c("preco_unitario").isNull() | c("canal").isNull()
         | c("forma_pagamento").isNull() | c("desconto").isNull() | c("frete").isNull()
         | c("uf").isNull() | c("ts_evento").isNull(), "campo_obrigatorio_nulo"),
        (c("quantidade") < 1, "quantidade_invalida"),
        ((c("desconto") < 0) | (c("desconto") >= 1), "desconto_invalido"),
        (c("frete") < 0, "frete_invalido"),
        (c("categoria").isNull(), "sku_fora_catalogo"),
        (F.abs(c("preco_unitario") - c("preco_catalogo")) > 0.005, "preco_divergente"),
        (~c("canal").isin(CANAIS), "canal_invalido"),
        (~c("forma_pagamento").isin(FORMAS_PAGAMENTO), "pagamento_invalido"),
        (~c("status").isin(STATUS), "status_invalido"),
        (~c("uf").isin(UFS), "uf_invalida"),
        (c("ts").isNull(), "ts_invalido"),
    ]
    expr = F.lit(None).cast("string")
    for cond, nome in reversed(regras):
        expr = F.when(cond, F.lit(nome)).otherwise(expr)
    return expr


def parsear_e_validar(kafka_df: DataFrame, catalogo: DataFrame) -> DataFrame:
    """Recebe as colunas do Kafka (value, partition, offset, timestamp) e devolve
    um evento por linha, enriquecido com o catálogo e com a coluna `motivo`
    (nula quando o evento é válido)."""
    cat = F.broadcast(catalogo.select("sku", "nome", "categoria", F.col("preco").alias("preco_catalogo")))
    eventos = (kafka_df
               .select(F.col("value").cast("string").alias("json_original"),
                       F.col("partition").alias("kafka_partition"),
                       F.col("offset").alias("kafka_offset"),
                       F.col("timestamp").alias("kafka_ts"))
               .withColumn("e", F.from_json("json_original", SCHEMA_EVENTO,
                                            {"mode": "PERMISSIVE",
                                             "columnNameOfCorruptRecord": "_corrupt_record"}))
               .select("json_original", "kafka_partition", "kafka_offset", "kafka_ts", "e.*")
               .withColumn("ts", F.try_to_timestamp("ts_evento", F.lit("yyyy-MM-dd'T'HH:mm:ss"))))
    return (eventos.join(cat, "sku", "left")
            .withColumn("motivo", _motivo())
            .withColumn("dia", F.to_date("ts"))
            .withColumn("valor", F.round(F.col("quantidade") * F.col("preco_unitario")
                                         * (1 - F.col("desconto")) + F.col("frete"), 2))
            .withColumn("eh_pago", F.col("status") == "pago"))


COLUNAS_LIMPAS = ["id_evento", "id_pedido", "sku", "nome", "categoria", "quantidade", "preco_unitario",
                  "cliente_id", "canal", "forma_pagamento", "status", "eh_pago", "desconto", "frete",
                  "valor", "uf", "ts", "dia", "kafka_partition", "kafka_offset"]

COLUNAS_REJEITADOS = ["motivo", "json_original", "id_evento", "kafka_partition", "kafka_offset", "kafka_ts"]
