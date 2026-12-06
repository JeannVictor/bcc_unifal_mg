"""Criação da SparkSession em modo local."""
from pyspark.sql import SparkSession

from . import config


def criar_sessao(master: str = "local[*]", app: str = "dce540-vendas", extras: dict | None = None) -> SparkSession:
    """SparkSession local com o conector Kafka, fuso UTC e memória limitada.

    `spark.sql.shuffle.partitions` = 8 (nº de núcleos) no pipeline principal: com 200,
    cada micro-batch do streaming abriria 200 state stores para ~300 mil eventos.
    Os experimentos de desempenho comparam explicitamente 200 x 8.
    """
    b = (SparkSession.builder.master(master).appName(app)
         .config("spark.jars.packages", config.PACOTE_KAFKA_SPARK)
         .config("spark.sql.session.timeZone", "UTC")
         .config("spark.driver.memory", "2g")
         .config("spark.sql.shuffle.partitions", "8")
         .config("spark.sql.adaptive.enabled", "true")
         .config("spark.ui.showConsoleProgress", "false"))
    for k, v in (extras or {}).items():
        b = b.config(k, v)
    spark = b.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark
