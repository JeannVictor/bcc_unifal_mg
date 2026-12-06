"""Conferência entre o painel (streaming) e os relatórios (lote)."""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from . import config
from .painel import agregar_por_janela

METRICAS = ["faturamento_pago", "itens_pagos", "vendas_pagas", "qtd_cancelados",
            "valor_cancelados", "qtd_devolvidos", "valor_devolvidos", "eventos"]
CHAVE = ["janela_inicio", "categoria"]


def comparar(painel: DataFrame, limpo: DataFrame, janela: str = config.JANELA) -> DataFrame:
    """Full outer join por (janela, categoria) com a diferença painel - lote de cada métrica."""
    lote = agregar_por_janela(limpo, janela)
    p = painel.select(*CHAVE, *[F.col(m).alias(f"{m}_painel") for m in METRICAS])
    l = lote.select(*CHAVE, *[F.col(m).alias(f"{m}_lote") for m in METRICAS])
    j = p.join(l, CHAVE, "full_outer")
    for m in METRICAS:
        j = j.withColumn(f"dif_{m}", F.round(F.coalesce(F.col(f"{m}_painel"), F.lit(0))
                                             - F.coalesce(F.col(f"{m}_lote"), F.lit(0)), 2))
    divergente = F.lit(False)
    for m in METRICAS:
        divergente = divergente | (F.abs(F.col(f"dif_{m}")) > 0.005)
    return (j.withColumn("so_no_painel", F.col("eventos_lote").isNull())
            .withColumn("so_no_lote", F.col("eventos_painel").isNull())
            .withColumn("divergente", divergente)
            .orderBy(*CHAVE))


def resumo(comp: DataFrame) -> dict:
    aggs = [F.count(F.lit(1)).alias("janelas_categoria"),
            F.sum(F.col("divergente").cast("int")).alias("janelas_divergentes"),
            F.sum(F.col("so_no_painel").cast("int")).alias("so_no_painel"),
            F.sum(F.col("so_no_lote").cast("int")).alias("so_no_lote")]
    for m in ("faturamento_pago", "itens_pagos", "eventos"):
        aggs += [F.round(F.sum(f"{m}_painel"), 2).alias(f"{m}_painel"),
                 F.round(F.sum(f"{m}_lote"), 2).alias(f"{m}_lote")]
    r = comp.agg(*aggs).first().asDict()
    for m in ("faturamento_pago", "itens_pagos", "eventos"):
        r[f"dif_{m}"] = round((r[f"{m}_painel"] or 0) - (r[f"{m}_lote"] or 0), 2)
    return r


def totais_por_categoria(comp: DataFrame) -> DataFrame:
    return (comp.groupBy("categoria")
            .agg(F.round(F.sum("faturamento_pago_painel"), 2).alias("faturamento_painel"),
                 F.round(F.sum("faturamento_pago_lote"), 2).alias("faturamento_lote"),
                 F.sum("eventos_painel").alias("eventos_painel"), F.sum("eventos_lote").alias("eventos_lote"))
            .withColumn("dif_faturamento", F.round(F.col("faturamento_painel") - F.col("faturamento_lote"), 2))
            .orderBy("categoria"))


def perfil_de_atraso(limpo: DataFrame) -> dict:
    """Atraso dos eventos em relação ao maior ts já visto antes deles no tópico (por partição).
    Mostra quanto do watermark é realmente necessário."""
    w = (Window.partitionBy("kafka_partition").orderBy("kafka_offset")
         .rowsBetween(Window.unboundedPreceding, -1))
    atraso = (limpo.withColumn("max_anterior", F.max("ts").over(w))
              .withColumn("atraso_min", (F.col("max_anterior").cast("long") - F.col("ts").cast("long")) / 60)
              .filter("atraso_min > 0"))
    r = atraso.agg(F.count(F.lit(1)).alias("eventos_atrasados"),
                   F.round(F.max("atraso_min"), 1).alias("atraso_max_min"),
                   F.round(F.expr("percentile(atraso_min, 0.99)"), 1).alias("atraso_p99_min"),
                   F.sum((F.col("atraso_min") > 60).cast("int")).alias("acima_de_60_min"),
                   F.sum((F.col("atraso_min") > 30).cast("int")).alias("acima_de_30_min"),
                   F.sum((F.col("atraso_min") > 10).cast("int")).alias("acima_de_10_min")).first().asDict()
    return r
