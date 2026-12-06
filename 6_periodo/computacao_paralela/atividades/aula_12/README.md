# Aula 4 - Spark: armazenamento e desempenho em lote (DCE540)

Abra a pasta no VS Code e siga a seção **0. Configurar o ambiente** do caderno `aula4_spark_lago.ipynb`.
O ambiente é o mesmo das aulas anteriores (Kafka no Docker, PySpark 4.0, Java 17 ou 21).

```bash
python -m venv .venv
# ative o ambiente (Windows: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
docker compose up -d      # pule se o Kafka de uma aula anterior ainda estiver rodando
```

- Já fez as aulas anteriores? Copie as pastas `jdk/` e `hadoop/` para esta pasta (evita novo download). O `.venv` precisa ser criado de novo.
- Use um caminho curto, sem acentos e fora do OneDrive (ex.: `C:\spark-aula4`).
- A aula publica 500 mil mensagens no Kafka (cerca de 100 MB) e grava arquivos na pasta `lago/` (algumas centenas de MB no total). Se o computador for lento, reduza `N_PEDIDOS` na seção 1.
- Os exercícios usam a pasta `lago/` criada na seção 4 e são entregues depois da aula.
