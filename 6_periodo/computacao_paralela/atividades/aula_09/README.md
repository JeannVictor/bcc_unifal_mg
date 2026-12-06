# Aula 1 - Apache Spark com Kafka (DCE540)

Abra a pasta no VS Code e siga a seção **0. Configurar o ambiente** do caderno `aula1_spark_kafka.ipynb`.

Resumo:

```bash
python -m venv .venv
# ative o ambiente (Windows: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
docker compose up -d
```

Depois, no VS Code, abra o caderno, escolha o kernel `.venv` e execute as células em ordem.
Requisitos: Docker, Python 3.10+, Java 17 ou 21 (Java 24 ou 25 não funciona com o Spark 4.0; se for o seu caso, o caderno baixa um JDK 21 portátil para a pasta `jdk/`, sem instalar nada no sistema). Use um caminho curto, sem acentos e fora do OneDrive (ex.: `C:\spark-aula1`).
Os exercícios ficam no final do caderno e são entregues depois da aula.
