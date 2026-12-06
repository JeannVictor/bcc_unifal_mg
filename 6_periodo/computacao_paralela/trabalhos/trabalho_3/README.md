# Projeto final – Plataforma de vendas com Kafka e Spark (DCE540)

Leia o enunciado do projeto. Este kit traz o ambiente e a fonte de dados.

## Como executar o projeto do grupo
1. Prepare o venv como abaixo (`pip install -r requirements.txt`; inclui pandas e matplotlib) e deixe o Docker rodando.
2. Abra `projeto_vendas.ipynb` com o kernel do venv, a partir desta pasta, e execute todas as células (Run All).
   Ou, pelo terminal: `jupyter nbconvert --to notebook --execute --inplace projeto_vendas.ipynb`.

O notebook faz tudo sozinho: recria o Kafka (`docker compose down -v` + `up -d`), cria o tópico `vendas`
(4 partições), roda o painel em streaming com o produtor publicando em paralelo (com falha simulada e retomada
pelo checkpoint), ingere e limpa em lote, gera os relatórios, confere painel × lote e mede o desempenho.
Leva ~3–4 min. A 1ª execução baixa o conector `spark-sql-kafka` (precisa de internet).
Containers parados de outros projetos com os nomes `kafka-spark`/`kafka-ui-spark` são removidos automaticamente.

Código em `src/`; saídas em `saida/` (apagada a cada execução): `limpo/` (Parquet por dia), `rejeitados/`
(quarentena com motivo), `painel/`, `checkpoints/`, `bench/` e `metricas.json`.
Para gerar o zip de entrega: `python empacotar.py --grupo N --relatorio relatorio.pdf`.

## Preparação (uma vez)
1. Use uma pasta curta, sem acentos e fora do OneDrive (ex.: `C:\vendas`).
2. Ambiente Python e Java: o mesmo das aulas de Spark (Java 17 ou 21).
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Kafka: `docker compose up -d` (Spark acessa `localhost:9094`; interface em http://localhost:8080).

## Publicar os eventos
```
python produtor_vendas.py                 # 300 mil eventos (+ reenvios), o mais rápido possível
python produtor_vendas.py --n 20000       # versão pequena, boa para testar
python produtor_vendas.py --pausa 0.001   # mais devagar, para testar o streaming
```
- Os horários dos eventos (`ts_evento`) são simulados: cobrem alguns dias a partir de 01/11/2026.
- O mesmo `--seed` gera os mesmos eventos. Rodar duas vezes publica tudo duas vezes:
  para recomeçar, apague o tópico (`docker compose down -v` e suba de novo).
- Se o Kafka estiver em outro endereço: `--bootstrap host:porta` ou variável `KAFKA_BOOTSTRAP`.

## Gerar um arquivo CSV (para testar sem Kafka)
O kit não traz o arquivo pronto: cada grupo gera o seu, do tamanho que quiser.
```
python produtor_vendas.py --csv dados/vendas.csv --n 20000      # pequeno, para testes rápidos
python produtor_vendas.py --csv dados/vendas.csv                # 300 mil eventos (~26 MB)
python produtor_vendas.py --csv dados/vendas.csv --n 3000000    # grande, para o desempenho (~260 MB)
```
- `--n` é o número de eventos; o CSV tem um pouco mais de linhas por causa dos reenvios e um pouco menos
  por causa das mensagens com JSON quebrado, que não cabem em CSV.
- Campo vazio no CSV equivale a `null`. O mesmo `--seed` gera sempre os mesmos eventos (padrão 42).
- Não é preciso Kafka nem Docker para gerar o CSV. Use-o para desenvolver; a entrega deve ler do tópico `vendas`.
- Não entregue o CSV no `.zip`.

## Campos de cada evento
`id_evento`, `id_pedido`, `sku`, `quantidade`, `preco_unitario`, `cliente_id`, `canal`, `forma_pagamento`,
`status`, `desconto` (fração, ex.: 0.10 = 10%), `frete`, `uf`, `ts_evento`.
O significado de cada valor e o que fazer com ele é decisão do grupo.

## Arquivos
| Arquivo | Para quê |
| --- | --- |
| `produtor_vendas.py` | publica os eventos no tópico `vendas` ou grava um CSV (`--csv`) |
| `dados/catalogo_produtos.csv` | SKU, nome, categoria, preço |
| `RELATORIO_MODELO.md` | roteiro do relatório |
