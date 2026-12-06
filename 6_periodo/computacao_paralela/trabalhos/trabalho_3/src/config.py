"""Caminhos e constantes do projeto (valores padrão; o notebook pode sobrescrever)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
CATALOGO_CSV = DADOS / "catalogo_produtos.csv"
PRODUTOR = RAIZ / "produtor_vendas.py"

SAIDA = RAIZ / "saida"
DIR_LIMPO = SAIDA / "limpo"
DIR_REJEITADOS = SAIDA / "rejeitados"
DIR_PAINEL = SAIDA / "painel"
DIR_CHECKPOINT_PAINEL = SAIDA / "checkpoints" / "painel"
DIR_BENCH = SAIDA / "bench"
ARQ_METRICAS = SAIDA / "metricas.json"
LOG_PRODUTOR = SAIDA / "produtor.log"

# Kafka
BOOTSTRAP = "localhost:9094"
TOPICO = "vendas"
PARTICOES_TOPICO = 4
PACOTE_KAFKA_SPARK = "org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.4"

# Dados
N_EVENTOS = 300_000
SEED = 42
PAUSA_PRODUTOR = 0.0

# Streaming
WATERMARK = "1 hour"
JANELA = "1 hour"
MAX_OFFSETS_POR_TRIGGER = 20_000
TRIGGER = "5 seconds"
BATCHES_ANTES_DA_FALHA = 5

# Desempenho
N_REPETICOES = 5
