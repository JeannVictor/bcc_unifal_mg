"""Relatórios históricos sobre o Parquet limpo. Faturamento conta só status 'pago'."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from . import config


def carregar_limpo(spark: SparkSession) -> DataFrame:
    return spark.read.parquet(str(config.DIR_LIMPO))


def _pagos(df: DataFrame) -> DataFrame:
    return df.filter("eh_pago")


def _com_pct(df: DataFrame, col: str, nome: str) -> DataFrame:
    """Participação % de `col` no total (crossJoin com o total, que tem 1 linha)."""
    total = df.agg(F.sum(col).alias("_total"))
    return df.crossJoin(total).withColumn(nome, F.round(100 * F.col(col) / F.col("_total"), 2)).drop("_total")


def top_produtos(df: DataFrame, por: str = "itens", n: int = 10) -> DataFrame:
    """por = 'itens' (quantidade vendida) ou 'faturamento'."""
    ordem = "itens" if por == "itens" else "faturamento"
    return (_pagos(df).groupBy("sku", "nome", "categoria")
            .agg(F.sum("quantidade").alias("itens"), F.round(F.sum("valor"), 2).alias("faturamento"),
                 F.count(F.lit(1)).alias("vendas"))
            .orderBy(F.desc(ordem), "sku").limit(n))


def faturamento_por_dia(df: DataFrame) -> DataFrame:
    return (_pagos(df).groupBy("dia")
            .agg(F.round(F.sum("valor"), 2).alias("faturamento"), F.sum("quantidade").alias("itens"),
                 F.countDistinct("id_pedido").alias("pedidos"))
            .orderBy("dia"))


def faturamento_dia_categoria(df: DataFrame) -> DataFrame:
    return (_pagos(df).groupBy("dia", "categoria")
            .agg(F.round(F.sum("valor"), 2).alias("faturamento"), F.sum("quantidade").alias("itens"))
            .orderBy("dia", "categoria"))


def faturamento_por(df: DataFrame, coluna: str) -> DataFrame:
    """Distribuição do faturamento por canal, UF, forma de pagamento etc."""
    agg = (_pagos(df).groupBy(coluna)
           .agg(F.round(F.sum("valor"), 2).alias("faturamento"), F.count(F.lit(1)).alias("vendas")))
    return _com_pct(agg, "faturamento", "pct_faturamento").orderBy(F.desc("faturamento"))


def top_clientes(df: DataFrame, por: str = "faturamento", n: int = 10) -> DataFrame:
    """por = 'faturamento' ou 'itens' (desempate por pedidos distintos)."""
    agg = (_pagos(df).groupBy("cliente_id")
           .agg(F.round(F.sum("valor"), 2).alias("faturamento"), F.sum("quantidade").alias("itens"),
                F.countDistinct("id_pedido").alias("pedidos")))
    ordem = [F.desc("faturamento")] if por == "faturamento" else [F.desc("itens"), F.desc("pedidos")]
    return agg.orderBy(*ordem, "cliente_id").limit(n)


def taxas_status(df: DataFrame, coluna: str = "categoria") -> DataFrame:
    """Participação de cancelados e devolvidos (em nº de vendas) por categoria ou canal."""
    return (df.groupBy(coluna)
            .agg(F.count(F.lit(1)).alias("vendas"),
                 F.round(100 * F.avg((F.col("status") == "cancelado").cast("int")), 2).alias("pct_cancelado"),
                 F.round(100 * F.avg((F.col("status") == "devolvido").cast("int")), 2).alias("pct_devolvido"),
                 F.round(F.sum(F.when(F.col("status") != "pago", F.col("valor"))), 2).alias("valor_nao_faturado"))
            .orderBy(coluna))


def totais(df: DataFrame) -> dict:
    r = (df.agg(F.count(F.lit(1)).alias("eventos"),
                F.round(F.sum(F.when(F.col("eh_pago"), F.col("valor"))), 2).alias("faturamento_pago"),
                F.sum(F.when(F.col("eh_pago"), F.col("quantidade"))).alias("itens_pagos"),
                F.countDistinct("id_pedido").alias("pedidos"),
                F.countDistinct("cliente_id").alias("clientes"),
                # formatado no Spark (UTC); collect() converteria para o fuso do Python
                F.date_format(F.min("ts"), "yyyy-MM-dd HH:mm:ss").alias("primeiro_evento"),
                F.date_format(F.max("ts"), "yyyy-MM-dd HH:mm:ss").alias("ultimo_evento"))
         .first().asDict())
    return r
