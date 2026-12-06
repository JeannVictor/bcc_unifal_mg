"""
Roda o simulacao_mmc.c várias vezes (replicações independentes), calcula
a média e o intervalo de confiança de 95% de cada medida, compara com as
fórmulas do M/M/c e gera uma tabela (CSV) e dois gráficos.

Uso (dentro da pasta codigo/):
    python3 experimentos_mmc.py                    # experimento principal (alguns minutos)
    python3 experimentos_mmc.py --rand             # o mesmo, mas com o rand() do v3
    python3 experimentos_mmc.py --sem-aquecimento  # o mesmo, mas sem aquecimento
    python3 experimentos_mmc.py --so-graficos      # refaz só os gráficos
"""
import csv
import math
import os
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import matplotlib.pyplot as plt

# parâmetros do experimento
TEMPO_ATENDIMENTO = 1.0            # tempo médio de atendimento (1/mu), em segundos
RHOS = [0.50, 0.90, 0.95, 0.99]    # ocupação de cada servidor
SERVIDORES = [1, 2, 4, 8, 16, 32, 64]
CLIENTES = 1_000_000               # clientes esperados na janela medida
AQUECIMENTO = 100_000              # clientes esperados no aquecimento (descartados)
REPETICOES = 1000                  # execuções por cenário (sementes 1 a 1000)

# t de Student do IC de 95% com REPETICOES - 1 = 999 graus de liberdade (tabela t)
T_95 = 1.9623

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_DADOS = os.path.join(PASTA, "dados")
PASTA_FIGURAS = os.path.join(PASTA_DADOS, "figuras")
EXECUTAVEL = os.path.join(PASTA, "simulacao_mmc")
OPCOES_GCC = []

# variações do experimento (cada uma salva em uma subpasta de dados/)
if "--rand" in sys.argv:
    PASTA_DADOS = os.path.join(PASTA_DADOS, "rand")
    EXECUTAVEL = os.path.join(PASTA, "simulacao_mmc_rand")
    OPCOES_GCC = ["-DUSA_RAND"]
if "--sem-aquecimento" in sys.argv:
    PASTA_DADOS = os.path.join(PASTA_DADOS, "sem_aquecimento")
    AQUECIMENTO = 0


def teoria_mmc(lam, mu, c):
    """Fórmulas do M/M/c (processo de nascimento e morte). Retorna E[N] e E[W]."""
    a = lam / mu            # carga oferecida
    rho = a / c             # ocupação de cada servidor
    soma = 0.0
    for k in range(c):
        soma += a**k / math.factorial(k)
    p0 = 1.0 / (soma + a**c / (math.factorial(c) * (1 - rho)))
    enq = p0 * a**c * rho / (math.factorial(c) * (1 - rho) ** 2)  # E[Nq]
    en = enq + a                                                   # E[N]
    ew = en / lam                                                  # E[W] (Little)
    return en, ew


def roda_simulador(lam, c, tempo, aquecimento, semente):
    """Executa o simulador uma vez e devolve as medidas impressas por ele."""
    entrada = f"{1/lam}\n{TEMPO_ATENDIMENTO}\n{c}\n{tempo}\n{aquecimento}\n{semente}\n"
    saida = subprocess.run([EXECUTAVEL], input=entrada, capture_output=True,
                           text=True, check=True).stdout
    medidas = {}
    for linha in saida.splitlines():
        if linha.startswith("ocupação:"):
            medidas["ocupacao"] = float(linha.split(":")[1])
        elif linha.startswith("E[N]:"):
            medidas["en"] = float(linha.split(":")[1])
        elif linha.startswith("E[W]:"):
            medidas["ew"] = float(linha.split(":")[1])
        elif linha.startswith("Erro de Little:"):
            medidas["little"] = float(linha.split(":")[1])
    return medidas


def gera_graficos(resumo):
    """Gera os dois gráficos a partir do resumo (lista de dicionários)."""
    os.makedirs(PASTA_FIGURAS, exist_ok=True)
    mu = 1.0 / TEMPO_ATENDIMENTO
    cores = {0.50: "#2a78d6", 0.90: "#eb6834", 0.95: "#1baf7a", 0.99: "#6250d6"}
    marcadores = {0.50: "o", 0.90: "s", 0.95: "^", 0.99: "D"}

    def nome(rho):
        return f"ρ = {rho:.2f}".replace(".", ",")

    # E[W] x c: pontos = simulação, linha cheia = teoria, tracejada = c filas M/M/1 separadas
    plt.figure(figsize=(4.8, 3.8))
    for rho in RHOS:
        pontos = [r for r in resumo if r["rho"] == rho]
        plt.plot(SERVIDORES, [r["ew_teo"] for r in pontos], color=cores[rho], linewidth=1)
        plt.plot(SERVIDORES, [r["ew_media"] for r in pontos], marcadores[rho],
                 color=cores[rho], markersize=5, label=nome(rho))
        plt.axhline(1 / (mu * (1 - rho)), color=cores[rho], linestyle="--", linewidth=0.8)
    plt.plot([], [], color="gray", linewidth=1, label="teoria M/M/c")
    plt.plot([], [], color="gray", linestyle="--", linewidth=0.8, label="filas separadas")
    plt.xscale("log", base=2)
    plt.yscale("log")
    plt.xticks(SERVIDORES, [str(c) for c in SERVIDORES])
    plt.yticks([1, 2, 5, 10, 20, 50, 100], ["1", "2", "5", "10", "20", "50", "100"])
    plt.xlabel("número de servidores (c)")
    plt.ylabel("E[W] (segundos)")
    plt.grid(alpha=0.3)
    plt.legend(fontsize=7, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA_FIGURAS, "ew_por_c.pdf"))
    plt.close()

    # erro de E[N] x c, com o IC de 95% como barra de erro
    # (rho = 0,99 fica em outro painel porque o IC dele é bem maior)
    fig, (cima, baixo) = plt.subplots(2, 1, figsize=(4.8, 4.6), sharex=True)
    for painel, grupo in [(cima, RHOS[:3]), (baixo, RHOS[3:])]:
        for k, rho in enumerate(grupo):
            pontos = [r for r in resumo if r["rho"] == rho]
            # desloca cada rho um pouco no eixo x para as barras não se sobreporem
            x = [c * 2 ** (0.08 * (k - (len(grupo) - 1) / 2)) for c in SERVIDORES]
            erro = [r["en_erro_pct"] for r in pontos]
            barra = [100 * r["en_ic_h"] / r["en_teo"] for r in pontos]
            painel.errorbar(x, erro, yerr=barra, marker=marcadores[rho], color=cores[rho],
                            markersize=4, linewidth=1, capsize=2.5, label=nome(rho))
        painel.axhline(0, color="black", linewidth=0.8)
        painel.set_ylabel("erro de E[N] (%)")
        painel.grid(alpha=0.3)
        painel.legend(fontsize=7, ncol=3)
    baixo.set_xscale("log", base=2)
    baixo.set_xticks(SERVIDORES, [str(c) for c in SERVIDORES])
    baixo.set_xlabel("número de servidores (c)")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA_FIGURAS, "erro_en_por_c.pdf"))
    plt.close(fig)


def le_resumo():
    """Lê o resumo.csv já gerado (para refazer só os gráficos)."""
    resumo = []
    with open(os.path.join(PASTA_DADOS, "resumo.csv")) as f:
        for linha in csv.DictReader(f):
            r = {k: float(v) for k, v in linha.items()}
            r["c"] = int(r["c"])
            resumo.append(r)
    return resumo


def main():
    os.makedirs(PASTA_DADOS, exist_ok=True)

    # compila o simulador
    subprocess.run(["gcc", "-O2", *OPCOES_GCC, os.path.join(PASTA, "simulacao_mmc.c"),
                    "-o", EXECUTAVEL, "-lm"], check=True)

    mu = 1.0 / TEMPO_ATENDIMENTO
    execucoes = []
    resumo = []

    # roda os cenários (as repetições rodam em paralelo)
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as paralelo:
        for rho in RHOS:
            for c in SERVIDORES:
                lam = rho * c * mu
                aquecimento = AQUECIMENTO / lam             # tempo descartado
                tempo = (AQUECIMENTO + CLIENTES) / lam      # tempo total
                en_teo, ew_teo = teoria_mmc(lam, mu, c)
                print(f"rho={rho}  c={c}  lambda={lam:.2f}  T={tempo:.0f}"
                      f"  aquecimento={aquecimento:.0f} ...", flush=True)

                sementes = range(1, REPETICOES + 1)
                resultados = list(paralelo.map(
                    lambda s: roda_simulador(lam, c, tempo, aquecimento, s), sementes))

                for s, m in zip(sementes, resultados):
                    execucoes.append([rho, c, lam, tempo, aquecimento, s, m["ocupacao"],
                                      m["en"], m["ew"], m["little"]])

                linha = {"rho": rho, "c": c, "lambda": lam, "tempo": tempo,
                         "aquecimento": aquecimento, "en_teo": en_teo, "ew_teo": ew_teo}
                for medida, teo in [("ocupacao", rho), ("en", en_teo), ("ew", ew_teo)]:
                    # cada execução é uma replicação: o IC é feito sobre as médias delas
                    valores = [m[medida] for m in resultados]
                    media = statistics.mean(valores)
                    desvio = statistics.stdev(valores)          # divide por m - 1
                    h = T_95 * desvio / math.sqrt(len(valores))  # margem: t * S / raiz(m)
                    linha[medida + "_media"] = media
                    linha[medida + "_desvio"] = desvio
                    linha[medida + "_ic_inf"] = media - h
                    linha[medida + "_ic_sup"] = media + h
                    linha[medida + "_ic_h"] = h
                    linha[medida + "_teoria_no_ic"] = int(media - h <= teo <= media + h)
                    linha[medida + "_erro_pct"] = 100 * (media - teo) / teo
                resumo.append(linha)

    # salva os CSVs
    with open(os.path.join(PASTA_DADOS, "resultados.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rho", "c", "lambda", "tempo", "aquecimento", "semente",
                    "ocupacao", "en", "ew", "erro_little"])
        w.writerows(execucoes)

    with open(os.path.join(PASTA_DADOS, "resumo.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(resumo[0].keys()))
        w.writeheader()
        for linha in resumo:
            w.writerow({k: round(v, 6) if isinstance(v, float) else v
                        for k, v in linha.items()})

    # tabela no terminal (* = teoria fora do IC de 95%)
    def marca(r, medida):
        return " " if r[medida + "_teoria_no_ic"] else "*"

    print()
    print(f"{'rho':>4} {'c':>3} | {'E[N] teo':>8} {'media':>8} {'IC ±':>7} {'erro%':>6}"
          f"  | {'E[W] teo':>8} {'media':>8} {'IC ±':>7} {'erro%':>6}  | {'ocup':>6}")
    for r in resumo:
        print(f"{r['rho']:>4} {r['c']:>3} | {r['en_teo']:8.3f} {r['en_media']:8.3f}"
              f" {r['en_ic_h']:7.3f} {r['en_erro_pct']:6.2f}{marca(r, 'en')}"
              f" | {r['ew_teo']:8.3f} {r['ew_media']:8.3f} {r['ew_ic_h']:7.3f}"
              f" {r['ew_erro_pct']:6.2f}{marca(r, 'ew')}"
              f" | {r['ocupacao_media']:6.4f}{marca(r, 'ocupacao')}")

    dentro = sum(r[m + "_teoria_no_ic"] for r in resumo for m in ["ocupacao", "en", "ew"])
    print(f"\nTeoria dentro do IC de 95%: {dentro} de {3 * len(resumo)} medidas")

    # gráficos só do experimento principal
    print(f"\nCSVs em {PASTA_DADOS}")
    if PASTA_DADOS == os.path.join(PASTA, "dados"):
        gera_graficos(resumo)
        print(f"Figuras em {PASTA_FIGURAS}")


if __name__ == "__main__":
    if "--so-graficos" in sys.argv:
        gera_graficos(le_resumo())
    else:
        main()
