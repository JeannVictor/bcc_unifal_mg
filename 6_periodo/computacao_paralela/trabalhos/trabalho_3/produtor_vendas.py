"""Publica eventos de venda no tópico Kafka `vendas`.

Uso:
    python produtor_vendas.py                      # 300 mil eventos, velocidade máxima
    python produtor_vendas.py --n 50000 --pausa 0.001
    python produtor_vendas.py --topico vendas --bootstrap localhost:9094
    python produtor_vendas.py --csv dados/vendas.csv   # grava em arquivo, sem Kafka

Os eventos têm horário (`ts_evento`) simulado, independente do relógio do
computador: o mesmo --seed gera sempre os mesmos eventos. Rodar o script duas
vezes publica os eventos duas vezes (apague e recrie o tópico para recomeçar).
"""
import argparse
import csv
import json
import os
import random
import time
from datetime import datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
UFS = ["SP", "MG", "RJ", "RS", "PR", "BA", "SC", "GO", "PE", "CE"]
PESOS_UF = [35, 20, 12, 8, 8, 6, 4, 3, 2, 2]
INICIO = datetime(2026, 11, 1, 8, 0, 0)


def carregar_catalogo():
    with open(os.path.join(AQUI, "dados", "catalogo_produtos.csv"), encoding="utf-8") as f:
        return [(r["sku"], float(r["preco"])) for r in csv.DictReader(f)]


def gerar(n, seed=42):
    """Gera n mensagens (chave, texto). Alguns eventos são defeituosos de propósito."""
    rng = random.Random(seed)
    catalogo = carregar_catalogo()
    skus = [s for s, _ in catalogo]
    preco = dict(catalogo)
    # poucos produtos concentram as vendas
    pesos = [40, 14, 8, 6, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1][: len(skus)]
    relogio = INICIO
    recentes = []
    for i in range(n):
        relogio += timedelta(seconds=rng.expovariate(1 / 1.2))
        sku = rng.choices(skus, weights=pesos)[0]
        ts = relogio
        if rng.random() < 0.03:                       # chegou atrasado
            ts = relogio - timedelta(minutes=rng.randint(5, 45))
        canal = rng.choices(["site", "app", "loja"], weights=[50, 35, 15])[0]
        ped = rng.randint(1, max(1, n // 2))
        ev = {
            "id_evento": f"E{i:07d}",
            "id_pedido": f"P{ped:07d}",
            "sku": sku,
            "quantidade": rng.choices([1, 2, 3, 4, 5], weights=[60, 20, 10, 6, 4])[0],
            "preco_unitario": preco[sku],
            "cliente_id": f"C{(ped * 7919) % 2000 + 1:04d}",   # cada pedido pertence a um cliente
            "canal": canal,
            "forma_pagamento": rng.choices(["pix", "cartao", "boleto"], weights=[45, 40, 15])[0],
            "status": rng.choices(["pago", "cancelado", "devolvido"], weights=[90, 7, 3])[0],
            "desconto": rng.choice([0.05, 0.10, 0.15, 0.20]) if rng.random() < 0.2 else 0.0,
            "frete": 0.0 if canal == "loja" else rng.choice([0.0, 15.90, 24.90]),
            "uf": rng.choices(UFS, weights=PESOS_UF)[0],
            "ts_evento": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        r = rng.random()
        if r < 0.005:                                 # JSON quebrado
            yield ev["id_evento"], json.dumps(ev)[:-8]
            continue
        if r < 0.015:                                 # campo vazio
            ev[rng.choice(["sku", "quantidade", "cliente_id", "status"])] = None
        elif r < 0.020:                               # quantidade inválida
            if rng.random() < 0.5:
                ev["quantidade"] = rng.choice([0, -1])
            else:
                ev["desconto"] = rng.choice([1.2, -0.1])
        texto = json.dumps(ev)
        yield ev["id_evento"], texto
        recentes.append((ev["id_evento"], texto))
        if len(recentes) > 500:
            recentes.pop(0)
        if rng.random() < 0.02:                       # reenvio da mesma venda
            yield rng.choice(recentes)


CAMPOS = ["id_evento", "id_pedido", "sku", "quantidade", "preco_unitario", "cliente_id",
          "canal", "forma_pagamento", "status", "desconto", "frete", "uf", "ts_evento"]


def gravar_csv(caminho, n, seed):
    """Grava os eventos em CSV (campo vazio = null). Mensagens com JSON quebrado não cabem em CSV e ficam de fora."""
    linhas = quebradas = 0
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(CAMPOS)
        for _, texto in gerar(n, seed):
            try:
                ev = json.loads(texto)
            except ValueError:
                quebradas += 1
                continue
            w.writerow(["" if ev[c] is None else ev[c] for c in CAMPOS])
            linhas += 1
    print(f"{linhas} linhas gravadas em {caminho} ({quebradas} mensagens com JSON quebrado não entram no CSV).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300_000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--pausa", type=float, default=0.0, help="segundos entre mensagens")
    ap.add_argument("--csv", help="em vez de publicar no Kafka, grava os eventos neste arquivo CSV")
    ap.add_argument("--topico", default="vendas")
    ap.add_argument("--bootstrap", default=os.environ.get("KAFKA_BOOTSTRAP", "localhost:9094"))
    a = ap.parse_args()

    if a.csv:
        gravar_csv(a.csv, a.n, a.seed)
        return

    from confluent_kafka import Producer
    p = Producer({"bootstrap.servers": a.bootstrap, "linger.ms": 20})
    enviadas = 0
    for chave, texto in gerar(a.n, a.seed):
        while True:
            try:
                p.produce(a.topico, key=chave, value=texto)
                break
            except BufferError:
                p.poll(0.1)
        enviadas += 1
        p.poll(0)
        if a.pausa:
            time.sleep(a.pausa)
        if enviadas % 50_000 == 0:
            print(f"{enviadas} mensagens enviadas")
    p.flush()
    print(f"Concluído: {enviadas} mensagens no tópico '{a.topico}'.")


if __name__ == "__main__":
    main()
