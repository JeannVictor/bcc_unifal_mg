"""Medições de desempenho: aquecimento + mediana de N execuções, com explain()."""
import shutil
import statistics
import time
from contextlib import contextmanager

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from . import config


def forcar(df: DataFrame):
    """Executa o plano inteiro sem custo de escrita (sink noop)."""
    df.write.format("noop").mode("overwrite").save()


def medir(acao, repeticoes: int = config.N_REPETICOES, aquecimento: int = 1) -> dict:
    for _ in range(aquecimento):
        acao()
    tempos = []
    for _ in range(repeticoes):
        t = time.perf_counter()
        acao()
        tempos.append(time.perf_counter() - t)
    return {"mediana_s": round(statistics.median(tempos), 4),
            "min_s": round(min(tempos), 4), "max_s": round(max(tempos), 4),
            "tempos_s": [round(x, 4) for x in tempos]}


@contextmanager
def confs(spark: SparkSession, **valores):
    """Altera configurações do Spark temporariamente (chaves com '__' no lugar de '.')."""
    antigos = {}
    for k, v in valores.items():
        chave = k.replace("__", ".")
        antigos[chave] = spark.conf.get(chave, None)
        spark.conf.set(chave, str(v))
    try:
        yield
    finally:
        for chave, v in antigos.items():
            if v is None:
                spark.conf.unset(chave)
            else:
                spark.conf.set(chave, v)


def plano(df: DataFrame, modo: str = "formatted") -> str:
    return df._jdf.queryExecution().explainString(
        df.sparkSession._jvm.org.apache.spark.sql.execution.ExplainMode.fromString(modo))


def _tamanho_dir(caminho) -> tuple[int, float]:
    arqs = [p for p in caminho.rglob("*.parquet")]
    return len(arqs), round(sum(p.stat().st_size for p in arqs) / 1024 / 1024, 2)


# ---------------------------------------------------------------- skew

def distribuicao_por_sku(df: DataFrame) -> DataFrame:
    from .relatorios import _com_pct
    agg = df.groupBy("sku", "nome").agg(F.count(F.lit(1)).alias("vendas"))
    return _com_pct(agg, "vendas", "pct").orderBy(F.desc("vendas"))


def linhas_por_task(df: DataFrame, n_particoes: int = 8) -> DataFrame:
    """Quantas linhas cada task recebe se os dados forem distribuídos por hash do SKU
    (o que acontece num shuffle por SKU sem agregação parcial, ex.: join sort-merge)."""
    return (df.repartition(n_particoes, "sku")
            .groupBy(F.spark_partition_id().alias("task"))
            .agg(F.count(F.lit(1)).alias("linhas"), F.collect_set("sku").alias("skus"))
            .orderBy("task"))


# ---------------------------------------------------------------- experimentos

def exp_shuffle_partitions(spark: SparkSession, df: DataFrame, repeticoes: int = config.N_REPETICOES) -> list[dict]:
    """Ranking de clientes com shuffle.partitions 200 x 8, com AQE ligado e desligado."""
    def consulta():
        return (df.filter("eh_pago").groupBy("cliente_id")
                .agg(F.sum("valor").alias("faturamento")).orderBy(F.desc("faturamento")))
    res = []
    for aqe in ("false", "true"):
        for n in (200, 8):
            with confs(spark, spark__sql__adaptive__enabled=aqe, spark__sql__shuffle__partitions=n):
                m = medir(lambda: forcar(consulta()), repeticoes)
                tasks = consulta().rdd.getNumPartitions()
            res.append({"experimento": "shuffle.partitions", "config": f"{n} part. / AQE {'on' if aqe == 'true' else 'off'}",
                        "padrao": n == 200, "particoes_resultado": tasks, **m})
    return res


def exp_broadcast(spark: SparkSession, df: DataFrame, catalogo: DataFrame,
                  repeticoes: int = config.N_REPETICOES) -> list[dict]:
    """Vendas x catálogo -> faturamento por categoria: SortMergeJoin x BroadcastHashJoin."""
    vendas = df.select("sku", "valor", "eh_pago")  # sem a categoria já enriquecida

    def consulta(bcast: bool):
        cat = F.broadcast(catalogo) if bcast else catalogo
        return (vendas.filter("eh_pago").join(cat, "sku")
                .groupBy("categoria").agg(F.sum("valor").alias("faturamento")))
    res = []
    with confs(spark, spark__sql__autoBroadcastJoinThreshold=-1):
        res.append({"experimento": "broadcast join", "config": "sem broadcast (SortMergeJoin)", "padrao": True,
                    **medir(lambda: forcar(consulta(False)), repeticoes)})
        res.append({"experimento": "broadcast join", "config": "com broadcast (BroadcastHashJoin)", "padrao": False,
                    **medir(lambda: forcar(consulta(True)), repeticoes)})
    return res


def planos_broadcast(spark: SparkSession, df: DataFrame, catalogo: DataFrame) -> tuple[str, str]:
    vendas = df.select("sku", "valor", "eh_pago").filter("eh_pago")
    with confs(spark, spark__sql__autoBroadcastJoinThreshold=-1, spark__sql__adaptive__enabled="false"):
        sem = plano(vendas.join(catalogo, "sku").groupBy("categoria").agg(F.sum("valor")), "simple")
        com = plano(vendas.join(F.broadcast(catalogo), "sku").groupBy("categoria").agg(F.sum("valor")), "simple")
    return sem, com


def exp_arquivos_pequenos(spark: SparkSession, df: DataFrame, repeticoes: int = config.N_REPETICOES) -> list[dict]:
    """Mesmos dados gravados em 2000 arquivos pequenos x 4 arquivos; consulta faturamento por dia."""
    res = []
    for nome, n, padrao in (("pequenos", 2000, True), ("grandes", 4, False)):
        destino = config.DIR_BENCH / f"arquivos_{nome}"
        shutil.rmtree(destino, ignore_errors=True)
        t = time.perf_counter()
        df.repartition(n).write.mode("overwrite").parquet(str(destino))
        t_escrita = time.perf_counter() - t
        arquivos, mb = _tamanho_dir(destino)

        def consulta():
            forcar(spark.read.parquet(str(destino)).filter("eh_pago")
                   .groupBy("dia").agg(F.sum("valor")))
        res.append({"experimento": "arquivos pequenos", "config": f"{arquivos} arquivos ({mb} MB)",
                    "padrao": padrao, "escrita_s": round(t_escrita, 3), "arquivos": arquivos, "tamanho_mb": mb,
                    **medir(consulta, repeticoes)})
    return res


def exp_cache(spark: SparkSession, df: DataFrame, repeticoes: int = config.N_REPETICOES) -> list[dict]:
    """Três consultas seguidas sobre o mesmo subconjunto (vendas pagas do site/app), sem e com cache."""
    def base():
        return (spark.read.parquet(str(config.DIR_LIMPO))
                .filter("eh_pago AND canal <> 'loja'")
                .withColumn("receita_liquida", F.col("valor") - F.col("frete")))

    def tres_consultas(b):
        forcar(b.groupBy("categoria").agg(F.sum("receita_liquida")))
        forcar(b.groupBy("uf").agg(F.sum("receita_liquida")))
        forcar(b.groupBy("cliente_id").agg(F.sum("receita_liquida")))

    spark.catalog.clearCache()
    sem = medir(lambda: tres_consultas(base()), repeticoes)
    b = base().cache()
    t = time.perf_counter()
    b.count()  # materializa o cache
    t_cache = time.perf_counter() - t
    com = medir(lambda: tres_consultas(b), repeticoes)
    b.unpersist()
    return [{"experimento": "cache", "config": "sem cache (3 consultas)", "padrao": True, **sem},
            {"experimento": "cache", "config": "com cache (3 consultas)", "padrao": False,
             "custo_materializar_s": round(t_cache, 3), **com}]
