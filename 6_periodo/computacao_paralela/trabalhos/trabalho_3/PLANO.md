# Plano de implementação — Projeto 3 (Kafka + Spark)

Escopo: só a implementação. O relatório fica para depois, mas cada etapa já grava os números que ele vai precisar.

## 1. O que a análise do kit mostrou (300 mil eventos, seed 42)

| Item | Valor observado | Origem no `produtor_vendas.py` |
|---|---|---|
| Mensagens publicadas | ~306 mil (300 mil + ~6 mil reenvios) | `--n` + 2% de reenvios |
| JSON quebrado | ~1.520 (0,5%) | JSON truncado em 8 caracteres |
| Campo nulo | ~800 cada em `sku`, `quantidade`, `cliente_id`, `status` | 1% dos eventos, um campo por evento |
| Quantidade 0 ou -1 | ~770 | 0,25% |
| Desconto 1.2 ou -0.1 | ~830 | 0,25% |
| Reenvios | ~6.070 (mesmo `id_evento`, conteúdo idêntico) | cópia de um dos últimos 500 eventos (~10 min simulados) |
| Atrasados | ~3%, de 5 a 45 min antes do relógio | `ts_evento` recuado |
| Período | 01/11/2026 07:19 → 05/11/2026 12:06 (~4,2 dias) | relógio simulado |
| Skew | SKU-001 ≈ 40% das vendas (122 mil) | pesos 40/14/8/... |
| Catálogo | 16 SKUs, 7 categorias reais | `dados/catalogo_produtos.csv` |
| Status | pago 90%, cancelado 7%, devolvido 3% | |

Observações:
- `id_pedido` se repete legitimamente (um pedido tem vários itens), então **não serve** como chave de deduplicação.
- O produtor usa `id_evento` como chave do Kafka, por isso um reenvio sempre cai na mesma partição da original.
- Ambiente: Java 17, Python 3.12, Docker 29, 8 núcleos e ~7 GB de RAM (~2 GB livres).

## 2. Decisões tomadas

| Tema | Decisão |
|---|---|
| Spark | Local no host (venv + `pyspark==4.0.4`, `local[*]`). O Docker roda só Kafka + Kafka UI |
| Conector Kafka | `spark.jars.packages = org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.4` (baixado na 1ª execução) |
| Ambiente Python | venv já criado pelo README; a 1ª célula verifica Java, pyspark, docker e confluent-kafka e falha com mensagem clara |
| Docker | Reset total a cada execução: `docker compose down -v` + `up -d`, espera o broker e cria o tópico `vendas` com **4 partições** |
| Produtor | Disparado pelo notebook em background (subprocess), **sem pausa**, **300 mil** eventos, **em paralelo** com o streaming |
| Fuso | `spark.sql.session.timeZone = UTC` |
| Inválidos | **Quarentena**: Parquet `saida/rejeitados` com coluna `motivo` |
| Regras de validação | JSON parseável; `sku`, `quantidade`, `cliente_id` e `status` não nulos; `quantidade ≥ 1`; `0 ≤ desconto < 1` (fora disso o evento é **rejeitado**); SKU existe no catálogo; `preco_unitario` = preço do catálogo; domínios de `canal`, `forma_pagamento`, `status` e `uf`; `frete ≥ 0`; `ts_evento` parseável |
| Status | Todos os status vão para o Parquet limpo; **faturamento e itens contam só `pago`**; cancelado e devolvido viram métricas separadas |
| Faturamento | `quantidade * preco_unitario * (1 - desconto) + frete` |
| Duplicatas (lote) | Chave `id_evento`; fica a **1ª cópia** (menor `partition, offset`); as descartadas são contadas |
| Duplicatas (stream) | `dropDuplicatesWithinWatermark("id_evento")` |
| Watermark | **1 hora** (cobre o atraso máximo de 45 min) |
| Janela | **Tumbling de 1 h** por categoria |
| Saída do painel | Output mode **update** + `foreachBatch` gravando uma tabela Parquet idempotente; checkpoint próprio |
| Vazão do stream | `maxOffsetsPerTrigger = 20000`, trigger de 5 s (~15 micro-batches) |
| Restart | Demonstrado de forma automática: a query para no meio e é retomada pelo mesmo checkpoint |
| Ingestão limpa | **Lote** (`spark.read.format("kafka")`, earliest→latest) depois que o produtor termina |
| Particionamento | `partitionBy("dia")` |
| Skew | Medir a distribuição (por SKU e por partição/task), broadcast do catálogo, AQE ligado, com explicação |
| Conferência | Painel × lote **por janela de 1 h + categoria**: total geral, janelas divergentes e diferença em R$ e em eventos |
| Rankings | Produtos por quantidade **e** por faturamento; clientes por faturamento **e** por itens/pedidos distintos (top 10) |
| Desempenho | `shuffle.partitions`, broadcast join, arquivos pequenos × grandes e cache, todos sobre os 300 mil eventos |
| Visualização | Tabelas (`show`/pandas) + gráficos matplotlib (adicionar `pandas` e `matplotlib` ao `requirements.txt`) |
| Código | Notebook orquestrador fino + módulos em `src/` |
| Saídas | `saida/` (apagada no início de cada execução, fora do zip) |
| Empacotamento | Script que gera `grupoN_dce540_vendas.zip` só com os fontes |

## 3. Estrutura de arquivos

```
kit-vendas/
├── projeto_vendas.ipynb        # orquestrador (único ponto de execução)
├── src/
│   ├── __init__.py
│   ├── config.py               # caminhos, constantes (N_EVENTOS, WATERMARK, JANELA, ...)
│   ├── ambiente.py             # checagens, docker compose, criação do tópico, produtor em background
│   ├── sessao.py               # criação da SparkSession (pacote Kafka, UTC, AQE, local[n])
│   ├── esquema.py              # StructType do evento, leitura do catálogo
│   ├── limpeza.py              # parse + validação + motivo (função única usada no lote e no stream)
│   ├── ingestao.py             # Kafka (lote) → dedup → Parquet limpo + quarentena + contagens
│   ├── painel.py               # streaming: janela, watermark, dedup, foreachBatch, restart
│   ├── relatorios.py           # consultas históricas sobre o Parquet
│   ├── conferencia.py          # painel × lote
│   ├── desempenho.py           # utilitário de medição + os 4 experimentos
│   └── graficos.py             # funções matplotlib
├── empacotar.py                # gera grupoN_dce540_vendas.zip
├── saida/                      # gerado (git/zip ignoram)
│   ├── limpo/dia=.../          # Parquet limpo
│   ├── rejeitados/             # quarentena com motivo
│   ├── painel/                 # tabela do painel (foreachBatch)
│   ├── checkpoints/painel/
│   ├── bench/                  # Parquets de teste + resultados.csv
│   └── metricas.json           # contagens para o relatório
└── (arquivos do kit, sem alteração; requirements.txt ganha pandas/matplotlib)
```

## 4. Etapas do notebook

### 0. Parâmetros e verificação do ambiente
- Célula de parâmetros: `N_EVENTOS=300_000`, `SEED=42`, `PARTICOES_TOPICO=4`, `WATERMARK="1 hour"`, `JANELA="1 hour"`, `MAX_OFFSETS=20000`, `TRIGGER="5 seconds"`, `N_REPETICOES=5`.
- Checa Java ≥ 17, `pyspark==4.0.4`, `confluent_kafka`, `docker compose`. Se algo faltar, falha com instruções.
- Apaga `saida/`.

### 1. Ambiente Docker (`ambiente.py`)
- `docker compose down -v` → `docker compose up -d`.
- Espera ativa até o broker responder (AdminClient do `confluent_kafka` listando tópicos, com timeout).
- Cria o tópico `vendas` com 4 partições e RF 1 via `AdminClient.create_topics` e confirma que ele existe e está vazio.
- Informa a Kafka UI em http://localhost:8080.

### 2. SparkSession (`sessao.py`)
- `local[*]`, `spark.jars.packages` do conector, `spark.sql.session.timeZone=UTC`, AQE ligado (padrão) e `spark.driver.memory=2g` (há pouca RAM livre).
- Função `criar_sessao(master, extras)` reutilizada pelos benchmarks.

### 3. Painel em streaming + produtor em paralelo (`painel.py`)
1. `readStream` do Kafka, `startingOffsets=earliest`, `maxOffsetsPerTrigger=20000`.
2. `limpeza.parsear_e_validar(df)` (mesma função do lote) → só os válidos seguem. As rejeições do stream não são gravadas: a quarentena oficial é a do lote.
3. Join com o catálogo (estático, broadcast) para obter `categoria`.
4. `withWatermark("ts", "1 hour")` → `dropDuplicatesWithinWatermark(["id_evento"])`.
5. `groupBy(window("ts","1 hour"), "categoria")` com:
   - `faturamento_pago`, `itens_pagos`, `vendas_pagas`, `pedidos_pagos` (`approx_count_distinct` não é exato; usar contagem de eventos pagos e, se quiser pedidos distintos, calcular só no lote);
   - `qtd_cancelados`, `valor_cancelados`, `qtd_devolvidos`, `valor_devolvidos`.
6. `outputMode("update")` + `foreachBatch(gravar_lote)`:
   - grava as linhas do micro-batch em `saida/painel/batch_id=N/` com overwrite daquela partição (re-executar o mesmo batch após uma falha não duplica nada);
   - a "visão atual" do painel = última versão (`max(batch_id)`) de cada `(janela, categoria)`.
7. Checkpoint em `saida/checkpoints/painel`.
8. Sequência no notebook:
   - inicia a query → dispara o produtor em background;
   - após ~5 micro-batches, `query.stop()` (**simula falha**) e mostra o progresso salvo;
   - reinicia com o **mesmo checkpoint** → processa até alcançar o último offset do tópico (o produtor terminou e não há novos dados após 2 batches vazios) → `stop()`;
   - durante a execução, exibe periodicamente a visão atual (top janelas/categorias) e, no fim, um gráfico do faturamento por hora × categoria;
   - registra o `lastProgress` de cada batch (linhas, duração, watermark) em `metricas.json`.

### 4. Ingestão e limpeza em lote (`ingestao.py` + `limpeza.py`)
1. Confirma que o produtor terminou (processo encerrado + offsets finais estáveis).
2. `spark.read.format("kafka")` earliest→latest, mantendo `partition`, `offset`, `timestamp` e `value`.
3. `parsear_e_validar`:
   - `from_json` com schema explícito e `columnNameOfCorruptRecord` (ou teste `isNull` em todos os campos) → `json_quebrado`;
   - cada regra gera um motivo; o primeiro motivo encontrado vai para `motivo` (ordem fixa e documentada);
   - converte `ts_evento` → `ts` (timestamp) e `dia` (date).
4. Inválidos → `saida/rejeitados` (com `motivo`, `value` original, `partition` e `offset`).
5. Válidos → deduplicação: `row_number()` sobre `id_evento` ordenado por `(partition, offset)`, mantendo 1. As cópias descartadas são contadas.
   - Decidir e documentar a ordem: **validar antes de deduplicar** (uma cópia inválida de um evento válido não existe nesse gerador, porque reenvios são idênticos).
6. Enriquecimento: join broadcast com o catálogo (`nome`, `categoria`) + colunas `valor_bruto = qtd*preço*(1-desc)+frete` e `eh_pago`.
7. Grava `saida/limpo` em Parquet com `partitionBy("dia")`, com `repartition("dia")` antes para evitar arquivos pequenos. Registra a contagem e o tamanho dos arquivos por partição.
8. Tabela-resumo: mensagens lidas, JSON quebrado, rejeitados por motivo, duplicatas removidas e eventos limpos (a soma tem que fechar).

### 5. Relatórios históricos (`relatorios.py`)
Sobre `saida/limpo`, faturamento só de `pago`:
1. Produtos mais vendidos: top 10 por itens e top 10 por faturamento (com nome e categoria).
2. Faturamento por dia e por dia × categoria, com tabela pivô + gráfico de linhas/barras empilhadas.
3. Distribuição por canal e por UF (valor e %), com gráficos de barras.
4. Clientes: top 10 por faturamento e top 10 por itens/pedidos distintos.
5. Extra: taxa de cancelamento e devolução por categoria/canal.

### 6. Skew (`relatorios.py` ou `desempenho.py`)
- Distribuição de vendas por SKU (gráfico) e participação do SKU-001.
- Distribuição de linhas por task: `spark_partition_id()` antes e depois de um `repartition("sku")`, para mostrar a task gigante.
- `explain()` de `groupBy("sku")`: agregação parcial (HashAggregate antes do Exchange) neutraliza o skew.
- Join com o catálogo via broadcast: sem shuffle, então não há skew no join. AQE `skewJoin` fica ligado como rede de proteção.

### 7. Conferência painel × lote (`conferencia.py`)
1. Recalcula no lote as mesmas métricas por `window(ts, "1 hour")` × categoria a partir de `saida/limpo`.
2. Visão atual do painel (última versão de cada chave).
3. Full outer join por `(janela_inicio, categoria)`: diferença de faturamento, itens e eventos.
4. Mostra o total geral do painel × lote, o número de janelas que batem, as janelas divergentes e a diferença em R$ e em eventos.
5. Se houver diferença, investiga o motivo (eventos que chegaram após o watermark, ou duplicata fora do estado do `WithinWatermark`) e quantifica cada um.
   - Expectativa: com watermark de 1 h e atraso máximo de 45 min, **diferença zero**. A conferência prova isso.

### 8. Desempenho (`desempenho.py`)
Utilitário `medir(nome, config, acao)`: 1 aquecimento + 5 execuções, retorna a **mediana**. A ação é forçada com `.write.format("noop")` (executa tudo sem custo de escrita) ou `collect()` para resultados pequenos. `spark.catalog.clearCache()` entre execuções. Resultados em `saida/bench/resultados.csv` + gráfico de barras.

| # | Experimento | Padrão | Ajustado | Consulta | Evidência |
|---|---|---|---|---|---|
| 1 | `spark.sql.shuffle.partitions` | 200 | 8 | Ranking de clientes (groupBy `cliente_id` + orderBy) | `explain()`, nº de tasks; repetir com AQE desligado para ver o efeito puro (o AQE coalesce mascara a diferença) |
| 2 | Broadcast join | `autoBroadcastJoinThreshold=-1` (SortMergeJoin) | `broadcast(catalogo)` | Vendas × catálogo → faturamento por categoria | `explain()`: SortMergeJoin + Exchange × BroadcastHashJoin |
| 3 | Arquivos pequenos | `repartition(2000)` ao gravar | `coalesce(4)` / `repartition("dia")` | Faturamento por dia lendo cada versão | Nº e tamanho de arquivos, tempo de escrita e de leitura |
| 4 | Cache | Sem cache | `.cache()` + materialização | 3 consultas seguidas sobre o mesmo DF filtrado | Tempo por consulta; Storage na Spark UI |

Tudo sobre os 300 mil eventos limpos. Ganho pequeno ou nulo é aceito, desde que medido e explicado.

### 9. Encerramento
- Salva `saida/metricas.json` com todas as contagens, totais e tempos (insumo do relatório).
- `spark.stop()`. O Docker fica no ar para inspeção na Kafka UI; uma célula opcional faz `docker compose down -v`.

## 5. Outros arquivos
- `requirements.txt`: adicionar `pandas` e `matplotlib`.
- `empacotar.py`: gera `grupoN_dce540_vendas.zip` com `projeto_vendas.ipynb`, `src/`, `docker-compose.yml`, `produtor_vendas.py`, `dados/catalogo_produtos.csv`, `requirements.txt`, `README.md` e, quando existir, o PDF do relatório. Exclui `saida/`, `.venv/`, CSVs gerados e `__pycache__`.
- `README.md`: seção curta "Como executar o projeto" (venv → abrir o notebook → Run All).

## 6. Ordem de implementação e validação

1. `config.py`, `sessao.py`, `esquema.py`, `limpeza.py`, testados contra o CSV gerado (`--csv`, 20 mil) para conferir as contagens por motivo com a tabela da seção 1.
2. `ambiente.py`: reset do Docker, tópico com 4 partições, produtor em background.
3. `ingestao.py`: lote do Kafka → Parquet; a soma das contagens tem que fechar.
4. `painel.py` com `foreachBatch` + demonstração de restart.
5. `relatorios.py` + `graficos.py`.
6. `conferencia.py`: tem que dar diferença zero (ou explicada).
7. `desempenho.py`.
8. Montar o notebook, executar **do zero** (Run All, com Docker resetado) e medir o tempo total.
9. `empacotar.py` e conferir o conteúdo do zip.

## 7. Riscos e pontos de atenção
- **Download do conector Kafka** na 1ª execução (precisa de internet; fica em cache no `~/.ivy2`).
- **RAM livre baixa (~2 GB)**: limitar `driver.memory` e evitar `toPandas()` em DataFrames grandes.
- **Corrida produtor × stream**: a query pode alcançar o fim do tópico antes de o produtor terminar. O critério de parada é "processo do produtor encerrado + offsets processados = offsets finais do tópico".
- **Watermark com 4 partições**: o `maxOffsetsPerTrigger` divide a leitura entre as partições de forma proporcional. A conferência confirma que nenhum atraso ultrapassa o watermark.
- **`dropDuplicatesWithinWatermark`** exige Spark ≥ 3.5 (ok com 4.0.4).
- **Imagem `apache/kafka:latest`**: a criação do tópico é feita via AdminClient, não depende do caminho dos scripts dentro do container.
