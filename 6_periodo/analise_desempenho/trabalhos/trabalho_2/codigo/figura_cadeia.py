"""
Desenha a cadeia de nascimento e morte do exemplo do artigo (M/M/c com c = 2),
num estilo de "desenho à mão" (modo xkcd do matplotlib).

Uso (dentro da pasta codigo/):
    python3 figura_cadeia.py
"""
import os

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

PASTA_FIGURAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados", "figuras")

C = 2                      # servidores (threads) do exemplo
ESTADOS = [0, 1, 2, 3, 4]  # estados desenhados
LEGENDAS = ["vazio", "1 sendo\natendida", "2 sendo\natendidas",
            "2 atendidas\n+ 1 na fila", "2 atendidas\n+ 2 na fila"]
COR_LIVRE = "#2a78d6"      # ainda tem servidor livre
COR_CHEIO = "#eb6834"      # todos os servidores ocupados

with plt.xkcd(scale=1.6, length=90, randomness=3):
    plt.rcParams["font.family"] = "Comic Neue"
    plt.rcParams["mathtext.fontset"] = "dejavusans"

    fig, ax = plt.subplots(figsize=(7.0, 2.3))
    raio = 0.42
    passo = 1.55

    for i, estado in enumerate(ESTADOS):
        x = i * passo
        cor = COR_LIVRE if estado < C else COR_CHEIO
        ax.add_patch(Circle((x, 0), raio, facecolor=cor, alpha=0.18, edgecolor="none"))
        ax.add_patch(Circle((x, 0), raio, facecolor="none", edgecolor="black", linewidth=1.6))
        ax.text(x, 0, str(estado), ha="center", va="center", fontsize=16, fontweight="bold")
        ax.text(x, -1.18, LEGENDAS[i], ha="center", va="top", fontsize=10)

    # setas entre um estado e o seguinte
    for i in range(len(ESTADOS)):
        x1, x2 = i * passo, (i + 1) * passo
        saida = min(i + 1, C)  # servidores ocupados no estado i+1
        rotulo_morte = r"$\mu$" if saida == 1 else rf"${saida}\mu$"

        # chegada: i -> i+1 (por cima)
        ax.add_patch(FancyArrowPatch((x1 + 0.28, 0.33), (x2 - 0.28, 0.33),
                                     connectionstyle="arc3,rad=-0.45", arrowstyle="-|>",
                                     mutation_scale=14, linewidth=1.3, color="black"))
        ax.text((x1 + x2) / 2, 0.78, r"$\lambda$", ha="center", va="bottom", fontsize=13)

        # saída: i+1 -> i (por baixo)
        ax.add_patch(FancyArrowPatch((x2 - 0.28, -0.33), (x1 + 0.28, -0.33),
                                     connectionstyle="arc3,rad=-0.45", arrowstyle="-|>",
                                     mutation_scale=14, linewidth=1.3, color="black"))
        ax.text((x1 + x2) / 2, -0.78, rotulo_morte, ha="center", va="top", fontsize=13)

    ax.text(len(ESTADOS) * passo + 0.05, 0, "...", ha="center", va="center", fontsize=18)

    ax.set_xlim(-0.6, len(ESTADOS) * passo + 0.4)
    ax.set_ylim(-2.05, 1.25)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout(pad=0.1)
    os.makedirs(PASTA_FIGURAS, exist_ok=True)
    fig.savefig(os.path.join(PASTA_FIGURAS, "cadeia_mmc.pdf"))
    fig.savefig(os.path.join(PASTA_FIGURAS, "cadeia_mmc.png"), dpi=150)
