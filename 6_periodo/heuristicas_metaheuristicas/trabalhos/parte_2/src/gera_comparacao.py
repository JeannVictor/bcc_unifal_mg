"""Compara os resultados com o artigo e gera as tabelas LaTeX do relatorio.

Valores do artigo: coluna CBOA das Tabelas 5, 6 e 7 de Trojovska & Dehghani (2022).
Criterio de classificacao (descrito na Secao 7.3 do relatorio):
  1. "equivalente" se as medias coincidem na precisao publicada (6 algarismos
     significativos) ou diferem menos de 1e-12 (nivel de erro de ponto flutuante);
  2. senao, estatistica de Welch z = (m - p) / sqrt(s_m^2/20 + s_p^2/20);
     |z| < 2 -> "equivalente"; z <= -2 -> "melhor"; z >= 2 -> "pior" (minimizacao).

Uso:
    python src/gera_comparacao.py [pasta_principal] [pasta_replicacao]
    (padrao: resultados/seed42 e resultados/seed123)
Mostra a classificacao de cada funcao na tela e salva em resultados/tabelas/
os arquivos tabela_resultados.tex e tabela_comparacao.tex.
"""
import csv, sys
from pathlib import Path
import numpy as np

# func: (media, melhor, desvio, mediana, ET)  -- Tabelas 5-7 do artigo, coluna CBOA
PAPER = {
    "F1": (0, 0, 0, 0, 2.172735), "F2": (0, 0, 0, 0, 2.219213),
    "F3": (0, 0, 0, 0, 6.621329), "F4": (0, 0, 0, 0, 2.134919),
    "F5": (0.000306, 7.21e-05, 0.00023, 0.000232, 2.910138),
    "F6": (0, 0, 0, 0, 2.213583),
    "F7": (4.26e-05, 5.39e-06, 2.38e-05, 3.84e-05, 4.444716),
    "F8": (-11416.7, -12332.6, 608.3322, -11572.6, 3.32474),
    "F9": (0, 0, 0, 0, 2.538358),
    "F10": (8.88e-16, 8.88e-16, 0, 8.88e-16, 2.493472),
    "F11": (0, 0, 0, 0, 3.256439),
    "F12": (1.96e-09, 3.96e-10, 1.23e-09, 1.73e-09, 9.718521),
    "F13": (5.05e-08, 6.18e-09, 7.54e-08, 2.26e-08, 9.253492),
    "F14": (0.998004, 0.998004, 6.62e-17, 0.998004, 8.263481),
    "F15": (0.000344, 0.000308, 6.05e-16, 0.00032, 1.021564),
    "F16": (-1.03163, -1.03163, 1.41e-16, -1.03163, 1.341562),
    "F17": (0.397887, 0.397887, 0, 0.397887, 2.015974),
    "F18": (3, 3, 1.19e-17, 3, 2.652104),
    "F19": (-3.86278, -3.86278, 1.86e-16, -3.86278, 3.145293),
    "F20": (-3.322, -3.322, 1.78e-16, -3.32199, 2.546312),
    "F21": (-10.1532, -10.1532, 1.52e-16, -10.1532, 2.146528),
    "F22": (-10.4029, -10.4029, 1.12e-16, -10.4029, 2.165974),
    "F23": (-10.5364, -10.5364, 1.63e-16, -10.5364, 2.314952),
}
# Otimos globais conhecidos (funcoes de dimensao fixa), para a taxa de acerto
FSTAR = {"F14": 0.998004, "F16": -1.031628, "F17": 0.397887, "F18": 3.0, "F19": -3.86278,
         "F20": -3.32237, "F21": -10.1532, "F22": -10.4029, "F23": -10.5364}
N_RUNS = 20
RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"


def load(path):
    with open(path) as fh:
        return {r["func"]: {k: float(v) for k, v in r.items() if k != "func"} for r in csv.DictReader(fh)}


def load_runs(path):
    runs = {}
    try:
        with open(path) as fh:
            for r in csv.DictReader(fh):
                runs.setdefault(r["func"], []).append(float(r["fbest"]))
    except FileNotFoundError:
        pass
    return runs


def classify(m, sm, p, sp):
    if abs(m - p) < 1e-12 or abs(m - p) <= 5e-6 * max(abs(p), abs(m)):
        return "equivalente", 0.0
    se = np.sqrt(sm ** 2 / N_RUNS + sp ** 2 / N_RUNS)
    z = (m - p) / se if se > 0 else np.sign(m - p) * np.inf
    if abs(z) < 2:
        return "equivalente", z
    return ("melhor" if z < 0 else "pior"), z


def success(f, vals):
    if f not in FSTAR or not vals:
        return None
    return sum(abs(v - FSTAR[f]) < 1e-2 for v in vals)


def fmt_md(x):
    if x == 0:
        return "0"
    return f"{x:.6g}" if 1e-3 <= abs(x) < 1e5 else f"{x:.3e}"


def fmt_tex(x, sig=6):
    if x == 0:
        return "0"
    if 1e-3 <= abs(x) < 1e5:
        s = f"{x:.{sig}g}"
    else:
        mant, ex = f"{x:.2e}".split("e")
        s = f"{mant}\\times10^{{{int(ex)}}}"
    return "$" + s.replace(".", "{,}") + "$"


if __name__ == "__main__":
    main = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTADOS / "seed42"
    alt = Path(sys.argv[2]) if len(sys.argv) > 2 else RESULTADOS / "seed123"
    R, R2 = load(main / "resultados.csv"), load(alt / "resultados.csv")
    runs, runs2 = load_runs(main / "execucoes.csv"), load_runs(alt / "execucoes.csv")

    md = ["| Função | Minha média (seed 42) | Desvio | Média artigo | Desvio artigo | z | Classificação | Minha média (seed 123) | Classif. seed 123 | Acertos em 20 (seed 42 / 123) |",
          "| :-- | --: | --: | --: | --: | --: | :-- | --: | :-- | :-: |"]
    tex_res, tex_cmp, count, count2 = [], [], {}, {}
    for f, (pm, pb, ps, pmed, pet) in PAPER.items():
        r, r2 = R[f], R2[f]
        c, z = classify(r["mean"], r["std"], pm, ps)
        c2, _ = classify(r2["mean"], r2["std"], pm, ps)
        count[c] = count.get(c, 0) + 1; count2[c2] = count2.get(c2, 0) + 1
        s1, s2 = success(f, runs.get(f)), success(f, runs2.get(f))
        acc = f"{s1} / {s2}" if s1 is not None else "—"
        md.append(f"| {f} | {fmt_md(r['mean'])} | {fmt_md(r['std'])} | {fmt_md(pm)} | {fmt_md(ps)} | "
                  f"{z:+.2f} | **{c}** | {fmt_md(r2['mean'])} | {c2} | {acc} |")
        tex_res.append(f"{f} & {fmt_tex(r['mean'])} & {fmt_tex(r['best'])} & {fmt_tex(r['std'], 3)} & "
                       f"{fmt_tex(r['median'])} & {fmt_tex(r['et'], 3)} \\\\")
        tex_cmp.append(f"{f} & {fmt_tex(r['mean'])} & {fmt_tex(pm)} & {fmt_tex(pmed)} & "
                       f"{fmt_tex(r['et'], 3)} & {fmt_tex(pet, 3)} & " + f"${z:+.2f}$".replace(".", "{,}") + f" & {c} \\\\")
    md.append("")
    md.append(f"Totais (seed 42): {count}  |  Totais (seed 123): {count2}")
    tabelas = RESULTADOS / "tabelas"
    tabelas.mkdir(parents=True, exist_ok=True)
    (tabelas / "tabela_resultados.tex").write_text("\n".join(tex_res) + "\n")
    (tabelas / "tabela_comparacao.tex").write_text("\n".join(tex_cmp) + "\n")
    print("\n".join(md))
