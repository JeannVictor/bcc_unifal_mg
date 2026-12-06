# Aula 3 - Spark Structured Streaming com Kafka (DCE540)

Abra a pasta no VS Code e siga a seção **0. Configurar o ambiente** do caderno `aula3_spark_streaming.ipynb`.
O ambiente é o mesmo das aulas 1 e 2 (Kafka no Docker, PySpark 4.0, Java 17 ou 21).

```bash
python -m venv .venv
# ative o ambiente (Windows: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
docker compose up -d      # pule se o Kafka de uma aula anterior ainda estiver rodando
```

- Já fez as aulas anteriores? Copie as pastas `jdk/` e `hadoop/` para esta pasta (evita novo download). O `.venv` precisa ser criado de novo.
- Use um caminho curto, sem acentos e fora do OneDrive (ex.: `C:\spark-aula3`).
- Nesta aula **você** publica os pedidos no Kafka (funções da seção 1) e as consultas ficam ligadas durante o caderno. Use `parar_consultas()` se algo ficar travado.
- As pastas `checkpoints/` e `saida/` são criadas pelo caderno e podem ser apagadas.
- Os exercícios ficam no final do caderno e são entregues depois da aula.
