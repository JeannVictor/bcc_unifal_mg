"""Painel em tempo real: Structured Streaming lendo o tópico `vendas`.

Janela fixa por categoria, watermark, deduplicação dentro do watermark e saída em
modo update via foreachBatch para uma tabela Parquet versionada por batch_id.
A escrita de cada batch sobrescreve só a pasta daquele batch_id: se o Spark
reprocessar um batch após uma falha, o resultado é o mesmo (idempotente).
"""
import ast
import json
import shutil
import time

from pyspark.sql import Column, DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.streaming import StreamingQuery

from . import config
from .limpeza import parsear_e_validar


def _soma_se(cond: Column, valor: Column) -> Column:
    return F.coalesce(F.sum(F.when(cond, valor)), F.lit(0))


def agregar_por_janela(df: DataFrame, janela: str = config.JANELA) -> DataFrame:
    """Métricas por janela x categoria. Usada pelo streaming e pela conferência em lote,
    para que os dois calculem exatamente a mesma coisa."""
    pago, canc, dev = (F.col("status") == s for s in ("pago", "cancelado", "devolvido"))
    return (df.groupBy(F.window("ts", janela).alias("janela"), "categoria")
            .agg(F.round(_soma_se(pago, F.col("valor")), 2).alias("faturamento_pago"),
                 _soma_se(pago, F.col("quantidade")).alias("itens_pagos"),
                 _soma_se(pago, F.lit(1)).alias("vendas_pagas"),
                 _soma_se(canc, F.lit(1)).alias("qtd_cancelados"),
                 F.round(_soma_se(canc, F.col("valor")), 2).alias("valor_cancelados"),
                 _soma_se(dev, F.lit(1)).alias("qtd_devolvidos"),
                 F.round(_soma_se(dev, F.col("valor")), 2).alias("valor_devolvidos"),
                 F.count(F.lit(1)).alias("eventos"))
            .select(F.col("janela.start").alias("janela_inicio"), F.col("janela.end").alias("janela_fim"),
                    "categoria", "faturamento_pago", "itens_pagos", "vendas_pagas", "qtd_cancelados",
                    "valor_cancelados", "qtd_devolvidos", "valor_devolvidos", "eventos"))


def construir_stream(spark: SparkSession, catalogo: DataFrame, watermark: str = config.WATERMARK,
                     janela: str = config.JANELA, max_offsets: int = config.MAX_OFFSETS_POR_TRIGGER) -> DataFrame:
    bruto = (spark.readStream.format("kafka")
             .option("kafka.bootstrap.servers", config.BOOTSTRAP)
             .option("subscribe", config.TOPICO)
             .option("startingOffsets", "earliest")
             .option("maxOffsetsPerTrigger", max_offsets)
             .load())
    validos = parsear_e_validar(bruto, catalogo).filter("motivo IS NULL")
    sem_dup = validos.withWatermark("ts", watermark).dropDuplicatesWithinWatermark(["id_evento"])
    return agregar_por_janela(sem_dup, janela)


def _gravar_batch(df: DataFrame, batch_id: int):
    if df.isEmpty():
        return
    df.coalesce(1).write.mode("overwrite").parquet(str(config.DIR_PAINEL / f"batch_id={batch_id}"))


def iniciar(stream_df: DataFrame, trigger: str = config.TRIGGER) -> StreamingQuery:
    return (stream_df.writeStream.queryName("painel_vendas")
            .outputMode("update")
            .foreachBatch(_gravar_batch)
            .option("checkpointLocation", str(config.DIR_CHECKPOINT_PAINEL))
            .trigger(processingTime=trigger)
            .start())


def limpar_saidas():
    for d in (config.DIR_PAINEL, config.DIR_CHECKPOINT_PAINEL):
        shutil.rmtree(d, ignore_errors=True)


def visao_atual(spark: SparkSession) -> DataFrame:
    """Última versão de cada (janela, categoria): é o que o painel mostra."""
    hist = spark.read.parquet(str(config.DIR_PAINEL))
    w = Window.partitionBy("janela_inicio", "categoria").orderBy(F.desc("batch_id"))
    return hist.withColumn("_n", F.row_number().over(w)).filter("_n = 1").drop("_n")


def _offsets_processados(query: StreamingQuery) -> dict:
    prog = query.lastProgress
    if not prog or not prog["sources"]:
        return {}
    fim = prog["sources"][0]["endOffset"]
    if isinstance(fim, str):  # o PySpark 4 devolve o repr de um dict Python
        try:
            fim = json.loads(fim)
        except ValueError:
            fim = ast.literal_eval(fim)
    return {int(p): o for p, o in fim.get(config.TOPICO, {}).items()}


def resumo_progresso(query: StreamingQuery) -> list[dict]:
    linhas = []
    for p in query.recentProgress:
        linhas.append({"batch_id": p["batchId"], "linhas_entrada": p["numInputRows"],
                       "duracao_ms": p["durationMs"].get("triggerExecution"),
                       "watermark": p.get("eventTime", {}).get("watermark"),
                       "linhas_estado": sum(o.get("numRowsTotal", 0) for o in p.get("stateOperators", [])),
                       "linhas_tardias_descartadas": sum(o.get("numRowsDroppedByWatermark", 0)
                                                         for o in p.get("stateOperators", []))})
    return linhas


def _tique(callback, ultimo: list, intervalo: float):
    if callback and time.time() - ultimo[0] >= intervalo:
        callback()
        ultimo[0] = time.time()


def esperar_batches(query: StreamingQuery, n_batches: int, timeout: float = 600,
                    callback=None, intervalo: float = 5):
    """Espera até a query concluir `n_batches` batches com dados (contados desde o início desta
    execução). `callback` é chamado a cada `intervalo` segundos (ex.: atualizar o painel)."""
    inicio, ultimo = time.time(), [0.0]
    while time.time() - inicio < timeout:
        _tique(callback, ultimo, intervalo)
        if query.exception():
            raise query.exception()
        com_dados = [p for p in query.recentProgress if p["numInputRows"] > 0]
        if len(com_dados) >= n_batches:
            return
        time.sleep(1)
    raise TimeoutError("Batches não concluídos a tempo.")


def esperar_fim_do_topico(query: StreamingQuery, offsets_alvo: dict, timeout: float = 900,
                          callback=None, intervalo: float = 5):
    """Espera a query processar o tópico até `offsets_alvo` e terminar o batch seguinte
    (que já roda com o watermark final)."""
    inicio, ultimo = time.time(), [0.0]
    while time.time() - inicio < timeout:
        _tique(callback, ultimo, intervalo)
        if query.exception():
            raise query.exception()
        feitos = _offsets_processados(query)
        if feitos and all(feitos.get(p, -1) >= o for p, o in offsets_alvo.items()):
            break
        time.sleep(1)
    else:
        raise TimeoutError("O streaming não alcançou o fim do tópico a tempo.")
    query.processAllAvailable()


def resumo_por_categoria(spark: SparkSession) -> DataFrame:
    """Totais acumulados por categoria na visão atual do painel."""
    v = visao_atual(spark)
    return (v.groupBy("categoria")
            .agg(F.round(F.sum("faturamento_pago"), 2).alias("faturamento_pago"),
                 F.sum("itens_pagos").alias("itens_pagos"), F.sum("vendas_pagas").alias("vendas_pagas"),
                 F.sum("qtd_cancelados").alias("cancelados"), F.sum("qtd_devolvidos").alias("devolvidos"),
                 F.max("janela_fim").alias("ultima_janela"), F.max("batch_id").alias("ultimo_batch"))
            .orderBy(F.desc("faturamento_pago")))
