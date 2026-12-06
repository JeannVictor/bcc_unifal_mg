"""Gráficos matplotlib a partir de DataFrames pandas pequenos."""
import matplotlib.pyplot as plt
import pandas as pd

BRL = lambda v, _=None: f"R$ {v / 1e6:,.1f} mi".replace(",", "X").replace(".", ",").replace("X", ".")


def barras_h(pdf: pd.DataFrame, rotulo: str, valor: str, titulo: str, moeda: bool = False, ax=None):
    ax = ax or plt.subplots(figsize=(8, 0.4 * len(pdf) + 1))[1]
    d = pdf.iloc[::-1]
    ax.barh(d[rotulo].astype(str), d[valor], color="#3b6fb6")
    ax.set_title(titulo)
    if moeda:
        ax.xaxis.set_major_formatter(BRL)
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    return ax


def linhas_categoria(pdf: pd.DataFrame, x: str, serie: str, valor: str, titulo: str, empilhado: bool = False):
    piv = pdf.pivot_table(index=x, columns=serie, values=valor, aggfunc="sum").fillna(0)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    if empilhado:
        piv.plot(kind="bar", stacked=True, ax=ax, width=0.8)
    else:
        piv.plot(ax=ax)
    ax.yaxis.set_major_formatter(BRL)
    ax.set_title(titulo)
    ax.legend(fontsize=8, ncol=2)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    return ax


def benchmark(pdf: pd.DataFrame):
    exps = list(dict.fromkeys(pdf["experimento"]))
    fig, axs = plt.subplots(1, len(exps), figsize=(4.2 * len(exps), 3.8))
    axs = axs if len(exps) > 1 else [axs]
    for ax, e in zip(axs, exps):
        d = pdf[pdf["experimento"] == e]
        cores = ["#9aa5b1" if p else "#3b6fb6" for p in d["padrao"]]
        ax.bar(range(len(d)), d["mediana_s"], color=cores)
        ax.set_xticks(range(len(d)))
        ax.set_xticklabels(d["config"], rotation=30, ha="right", fontsize=8)
        for i, v in enumerate(d["mediana_s"]):
            ax.text(i, v, f"{v:.2f}s", ha="center", va="bottom", fontsize=8)
        ax.set_title(e)
        ax.set_ylabel("mediana (s)")
    fig.suptitle("Desempenho: cinza = padrão, azul = ajustado")
    plt.tight_layout()
    return axs
