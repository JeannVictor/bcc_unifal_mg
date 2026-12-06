"""Schema dos eventos, domínios válidos e leitura do catálogo."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import types as T

from . import config

# Schema explícito do JSON. `_corrupt_record` recebe o texto original quando o
# JSON não pode ser interpretado (mensagem truncada ou tipo incompatível).
SCHEMA_EVENTO = T.StructType([
    T.StructField("id_evento", T.StringType()),
    T.StructField("id_pedido", T.StringType()),
    T.StructField("sku", T.StringType()),
    T.StructField("quantidade", T.IntegerType()),
    T.StructField("preco_unitario", T.DoubleType()),
    T.StructField("cliente_id", T.StringType()),
    T.StructField("canal", T.StringType()),
    T.StructField("forma_pagamento", T.StringType()),
    T.StructField("status", T.StringType()),
    T.StructField("desconto", T.DoubleType()),
    T.StructField("frete", T.DoubleType()),
    T.StructField("uf", T.StringType()),
    T.StructField("ts_evento", T.StringType()),
    T.StructField("_corrupt_record", T.StringType()),
])

CANAIS = ["site", "app", "loja"]
FORMAS_PAGAMENTO = ["pix", "cartao", "boleto"]
STATUS = ["pago", "cancelado", "devolvido"]
UFS = ["AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
       "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"]

SCHEMA_CATALOGO = T.StructType([
    T.StructField("sku", T.StringType()),
    T.StructField("nome", T.StringType()),
    T.StructField("categoria", T.StringType()),
    T.StructField("preco", T.DoubleType()),
])


def ler_catalogo(spark: SparkSession) -> DataFrame:
    return (spark.read.option("header", True).option("encoding", "UTF-8")
            .schema(SCHEMA_CATALOGO).csv(str(config.CATALOGO_CSV)))
