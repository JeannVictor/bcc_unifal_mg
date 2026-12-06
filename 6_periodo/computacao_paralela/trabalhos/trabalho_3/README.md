# Trabalho 3 de Computação Paralela: Plataforma de vendas com Kafka e Spark

Autores: Jeann Victor Batista e Thallysson Luis Teixeira Carvalho
Disciplina: DCE540 Computação Paralela, UNIFAL-MG (2026/2)
Professor: Paulo Alexandre Bressan

Uma loja virtual publica cada venda como um evento no tópico `vendas` do Kafka. O Spark (modo local) monta um
**painel em tempo real** (Structured Streaming, janelas e watermark, checkpoint) e **relatórios históricos** em
lote sobre Parquet. Depois confere se os dois batem e mede o desempenho. O fluxo tem defeitos de propósito:
reenvios, campos nulos, JSON quebrado, eventos atrasados e um produto com 40% das vendas (skew).
O enunciado completo está em [`enunciado.md`](./enunciado.md).

Resultado: das 306.073 mensagens lidas, 6.159 foram para a quarentena com o motivo, 5.971 repetições foram
descartadas por `id_evento` e sobraram 293.943 eventos limpos. Painel e lote fecharam com diferença zero em
cada categoria (as 712 combinações de janela de 1 hora e categoria coincidiram).

## Arquivos

| Arquivo | Descrição |
|:---|:---|
| [`relatorio/relatorio.pdf`](./relatorio/relatorio.pdf) | Relatório entregue (6 páginas) |
| [`relatorio/relatorio.tex`](./relatorio/relatorio.tex) | Fonte do relatório; figuras em `relatorio/figuras/` |
| [`projeto_vendas.ipynb`](./projeto_vendas.ipynb) | Notebook que executa tudo, já com as saídas da última execução |
| [`src/`](./src/) | Código usado pelo notebook (tabela abaixo) |
| [`produtor_vendas.py`](./produtor_vendas.py) | Fornecido pelo professor: publica os eventos no tópico ou grava um CSV (`--csv`) |
| `dados/catalogo_produtos.csv` | Fornecido: SKU, nome, categoria e preço dos 16 produtos |
| `docker-compose.yml` | Kafka e Kafka UI (porta 9094 para o Spark, 8080 para a interface) |
| `requirements.txt` | pyspark 4.0.4, confluent-kafka, pandas, matplotlib |

| Módulo | O que faz |
|:---|:---|
| `ambiente.py` | Verifica Java/pyspark/Docker, recria o Kafka, cria o tópico (4 partições) e dispara o produtor |
| `sessao.py`, `config.py` | SparkSession local e caminhos/constantes |
| `esquema.py`, `limpeza.py` | Schema dos eventos, domínios válidos e regras de validação |
| `painel.py` | Painel em streaming lendo o tópico `vendas` |
| `ingestao.py` | Lote: tópico → Parquet limpo (por dia) + quarentena com o motivo |
| `relatorios.py`, `graficos.py` | Relatórios históricos (faturamento conta só status `pago`) e gráficos |
| `conferencia.py` | Compara painel × relatórios |
| `desempenho.py` | Medições: aquecimento + mediana de 5 execuções, com `explain()` |

## Como executar

Precisa de Java 17 ou 21, Python 3.12 e Docker rodando.

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace projeto_vendas.ipynb
```

Ou abra o notebook com o kernel do venv e rode todas as células. Leva de 3 a 4 minutos. A 1ª execução baixa o
conector `spark-sql-kafka`, então precisa de internet.

O notebook recria o Kafka do zero (`docker compose down -v` + `up -d`) e roda o produtor (300 mil eventos)
em paralelo com o painel, incluindo uma falha simulada com retomada pelo checkpoint. Depois ingere e limpa
em lote, gera os relatórios, confere painel × lote e mede o desempenho. As saídas vão para `saida/`, que é
apagada a cada execução.

Para testar sem Kafka, o produtor também gera um CSV com os mesmos eventos:
`python produtor_vendas.py --csv dados/vendas.csv --n 20000`.
