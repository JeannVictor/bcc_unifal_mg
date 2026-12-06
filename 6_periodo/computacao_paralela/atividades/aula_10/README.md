# Aula 2 - Spark: shuffle, particionamento e desempenho (DCE540)

Abra a pasta no VS Code e siga a seção **0. Configurar o ambiente** do caderno `aula2_spark_shuffle.ipynb`.
O ambiente é o mesmo da aula 1 (Kafka no Docker, PySpark 4.0, Java 17 ou 21).

```bash
python -m venv .venv
# ative o ambiente (Windows: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
docker compose up -d      # pule se o Kafka da aula 1 ainda estiver rodando
```

- Já fez a aula 1? Copie as pastas `jdk/` e `hadoop/` dela para esta pasta (evita novo download). O `.venv` precisa ser criado de novo.
- Use um caminho curto, sem acentos e fora do OneDrive (ex.: `C:\spark-aula2`).
- A aula publica 1 milhão de mensagens no Kafka (cerca de 150 MB). Se o computador for lento, reduza `N_PEDIDOS` na seção 1.
- Os exercícios ficam no final do caderno e são entregues depois da aula.
