"""Ingestão em lote: tópico `vendas` -> Parquet limpo + quarentena."""
from collections import OrderedDict

from pyspark import StorageLevel
from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F

from . import config
from .limpeza import COLUNAS_LIMPAS, COLUNAS_REJEITADOS, parsear_e_validar


def ler_topico_lote(spark: SparkSession) -> DataFrame:
    return (spark.read.format("kafka")
            .option("kafka.bootstrap.servers", config.BOOTSTRAP)
            .option("subscribe", config.TOPICO)
            .option("startingOffsets", "earliest")
            .option("endingOffsets", "latest")
            .load())


def deduplicar(validos: DataFrame) -> DataFrame:
    """Mantém a primeira cópia de cada id_evento (menor partição/offset).

    O produtor usa id_evento como chave da mensagem, então todas as cópias caem na
    mesma partição e o menor offset é a primeira que chegou."""
    w = Window.partitionBy("id_evento").orderBy("kafka_partition", "kafka_offset")
    return validos.withColumn("_n", F.row_number().over(w)).filter("_n = 1").drop("_n")


def executar_ingestao(spark: SparkSession, catalogo: DataFrame) -> dict:
    bruto = ler_topico_lote(spark)
    eventos = parsear_e_validar(bruto, catalogo).persist(StorageLevel.MEMORY_AND_DISK)

    lidos = eventos.count()
    por_motivo = OrderedDict((r["motivo"], r["count"]) for r in
                             eventos.filter("motivo IS NOT NULL").groupBy("motivo").count()
                             .orderBy(F.desc("count")).collect())

    (eventos.filter("motivo IS NOT NULL").select(*COLUNAS_REJEITADOS)
     .coalesce(1).write.mode("overwrite").parquet(str(config.DIR_REJEITADOS)))

    validos = eventos.filter("motivo IS NULL")
    n_validos = validos.count()
    limpos = deduplicar(validos).select(*COLUNAS_LIMPAS)
    # repartition("dia"): um arquivo por dia em vez de (nº de tasks x nº de dias) arquivos pequenos
    (limpos.repartition("dia").write.mode("overwrite").partitionBy("dia")
     .parquet(str(config.DIR_LIMPO)))
    eventos.unpersist()

    n_limpos = spark.read.parquet(str(config.DIR_LIMPO)).count()
    rejeitados = sum(por_motivo.values())
    resumo = {
        "mensagens_lidas": lidos,
        "rejeitadas": rejeitados,
        "rejeitadas_por_motivo": dict(por_motivo),
        "validas_com_duplicatas": n_validos,
        "duplicatas_removidas": n_validos - n_limpos,
        "eventos_limpos": n_limpos,
    }
    assert lidos == rejeitados + resumo["duplicatas_removidas"] + n_limpos, "contagens não fecham"
    return resumo


def arquivos_por_particao(caminho) -> list[dict]:
    """Nº de arquivos Parquet e tamanho por partição (para avaliar arquivos pequenos)."""
    linhas = []
    for d in sorted(p for p in caminho.iterdir() if p.is_dir()):
        arqs = list(d.glob("*.parquet"))
        linhas.append({"particao": d.name, "arquivos": len(arqs),
                       "tamanho_kb": round(sum(a.stat().st_size for a in arqs) / 1024, 1)})
    return linhas
