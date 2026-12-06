"""Figura do seminario: o feromonio se concentrando ao longo das iteracoes de um Ant System.

Roda um Ant System simples em um TSP aleatorio de 20 cidades e desenha a matriz de feromonio
em tres momentos. A espessura de cada aresta e proporcional a tau_ij / max(tau).

Uso:  python fig_feromonio.py     (precisa de numpy e matplotlib; ex.: ../../../parte_3/venv/bin/python)
Saida: feromonio.pdf (nesta pasta)
"""
import subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

AQUI = Path(__file__).resolve().parent
try:  # mesma fonte dos slides (Computer Modern Sans), se o LaTeX estiver instalado
    _lm = subprocess.run(["kpsewhich", "lmsans10-regular.otf"], capture_output=True, text=True).stdout.strip()
    if _lm:
        font_manager.fontManager.addfont(_lm)
except FileNotFoundError:
    pass
AZUL, ESCURO, CINZA, VERMELHO = "#007AFF", "#3D3D46", "#9E9EA2", "#E0245E"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Latin Modern Sans", "DejaVu Sans"],
                     "mathtext.fontset": "cm", "font.size": 9, "text.color": ESCURO, "pdf.fonttype": 3})

# ---------------------------------------------------------------- parametros
N, M = 20, 20                  # cidades, formigas
ALFA, BETA, RHO = 1.0, 2.0, 0.5
ITERACOES = [1, 10, 100]       # momentos desenhados
SEMENTE = 7


def ant_system(xy, iteracoes, rng):
    """Ant System (Dorigo, Maniezzo e Colorni, 1996). Devolve {iteracao: (tau, melhor_rota, melhor_custo)}."""
    n = len(xy)
    d = np.linalg.norm(xy[:, None] - xy[None, :], axis=2)
    np.fill_diagonal(d, np.inf)
    eta = 1.0 / d
    # tau0 = m / L_nn, com L_nn = custo da rota do vizinho mais proximo (recomendacao de Dorigo e Stutzle, 2004)
    atual, visit, l_nn = 0, {0}, 0.0
    while len(visit) < n:
        prox = min((j for j in range(n) if j not in visit), key=lambda j: d[atual, j])
        l_nn += d[atual, prox]; visit.add(prox); atual = prox
    l_nn += d[atual, 0]
    tau = np.full((n, n), M / l_nn)

    melhor, melhor_custo, fotos = None, np.inf, {}
    for t in range(1, max(iteracoes) + 1):
        rotas, custos = [], []
        for _ in range(M):
            rota = [rng.integers(n)]
            livre = np.ones(n, bool); livre[rota[0]] = False
            while len(rota) < n:
                i = rota[-1]
                peso = (tau[i] ** ALFA) * (eta[i] ** BETA) * livre      # regra de transicao
                j = rng.choice(n, p=peso / peso.sum())
                rota.append(j); livre[j] = False
            custo = sum(d[rota[k], rota[(k + 1) % n]] for k in range(n))
            rotas.append(rota); custos.append(custo)
            if custo < melhor_custo:
                melhor, melhor_custo = rota, custo
        tau *= (1 - RHO)                                                # evaporacao
        for rota, custo in zip(rotas, custos):                          # deposito
            for k in range(n):
                a, b = rota[k], rota[(k + 1) % n]
                tau[a, b] += 1 / custo; tau[b, a] += 1 / custo
        if t in iteracoes:
            fotos[t] = (tau.copy(), list(melhor), melhor_custo)
    return fotos


if __name__ == "__main__":
    rng = np.random.default_rng(SEMENTE)
    xy = rng.random((N, 2))
    fotos = ant_system(xy, ITERACOES, rng)

    fig, eixos = plt.subplots(1, len(ITERACOES), figsize=(7.2, 2.5))
    for ax, t in zip(eixos, ITERACOES):
        tau, rota, custo = fotos[t]
        rel = tau / tau.max()
        for i in range(N):
            for j in range(i + 1, N):
                if rel[i, j] > 0.02:
                    ax.plot(*xy[[i, j]].T, color=AZUL, lw=2.6 * rel[i, j], alpha=0.35 + 0.65 * rel[i, j],
                            solid_capstyle="round", zorder=1)
        ax.scatter(*xy.T, s=14, color=ESCURO, zorder=3)
        ax.set_title(f"iteração {t}", fontsize=9)
        ax.text(0.5, -0.06, f"melhor rota até aqui: {custo:.2f}".replace(".", ","), transform=ax.transAxes,
                ha="center", va="top", fontsize=8, color=CINZA)
        ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(AQUI / "feromonio.pdf", bbox_inches="tight")
    for t in ITERACOES:
        print(f"iteracao {t}: melhor = {fotos[t][2]:.3f}")
