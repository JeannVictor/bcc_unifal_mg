"""Exemplo autoral do seminario: Ant System em um TSP de 5 cidades (A, B, C, D, E).

Parametros: m = 5 formigas (uma comecando em cada cidade), alfa = 1, beta = 1, rho = 0,5,
tau0 = 0,1, Q = 1. Notacao padrao (Dorigo): tau = feromonio, eta = 1/d.
Distancias = distancia euclidiana entre as coordenadas, arredondada para inteiro.

Uso:  python exemplo_5cidades.py
Saida: imprime todas as contas usadas nos slides e gera feromonio_exemplo.tex
(figura TikZ do slide "O feromonio ao longo das iteracoes"), nesta pasta.
"""
from pathlib import Path
import itertools
import numpy as np

AQUI = Path(__file__).resolve().parent
NOMES = "ABCDE"
XY = np.array([[7, 6], [10, 5], [0, 1], [2, 7], [3, 3]], float)
D = np.rint(np.linalg.norm(XY[:, None] - XY[None, :], axis=2))
ALFA, BETA, RHO, TAU0, Q = 1.0, 1.0, 0.5, 0.1, 1.0
SEMENTE = 10
ITERACOES = 6

n = len(D)
eta = np.zeros_like(D)
eta[D > 0] = 1 / D[D > 0]
# desenho: pentagono fora de escala, com a rota otima A-B-E-C-D-A no contorno (igual ao slide 6)
_ang = {0: 90, 1: 18, 4: -54, 2: -126, 3: 162}
POS = {c: (1 + 0.8 * np.cos(np.radians(a)), 0.8 + 0.8 * np.sin(np.radians(a))) for c, a in _ang.items()}
ARESTAS = [(a, b) for a in range(n) for b in range(a + 1, n)]


def fmt(x, casas=3):
    return f"{x:.{casas}f}".replace(".", ",")


def nome(r):
    return "-".join(NOMES[c] for c in list(r) + [r[0]])


def custo(r):
    return sum(D[r[k], r[(k + 1) % n]] for k in range(n))


def probs(tau, i):
    livres = [j for j in range(n) if j != i]
    peso = {j: tau[i, j] ** ALFA * eta[i, j] ** BETA for j in livres}
    soma = sum(peso.values())
    return peso, soma


print("Distancias:")
for a, b in ARESTAS:
    print(f"  {NOMES[a]}{NOMES[b]} = {D[a, b]:.0f}  eta = {fmt(eta[a, b])}")
otima = min(([0] + list(p) for p in itertools.permutations(range(1, n))), key=custo)
print(f"Rota otima: {nome(otima)} = {custo(otima):.0f}")

rng = np.random.default_rng(SEMENTE)
tau = np.full((n, n), TAU0)
np.fill_diagonal(tau, 0)
hist_tau, hist_rotas = {0: tau.copy()}, {}
for t in range(1, ITERACOES + 1):
    peso, soma = probs(tau, 0)
    print(f"\nIteracao {t} -- formiga em A (soma = {fmt(soma, 4)}):")
    for j, w in peso.items():
        print(f"  A{NOMES[j]}: tau={fmt(tau[0, j])} eta={fmt(eta[0, j])} tau*eta={fmt(w, 4)} P={fmt(100 * w / soma, 1)}%")
    rotas = []
    for inicio in range(n):
        rota = [inicio]
        while len(rota) < n:
            i = rota[-1]
            livres = [j for j in range(n) if j not in rota]
            w = np.array([tau[i, j] ** ALFA * eta[i, j] ** BETA for j in livres])
            rota.append(livres[rng.choice(len(livres), p=w / w.sum())])
        rotas.append(rota)
    hist_rotas[t] = rotas
    for k, r in enumerate(rotas):
        print(f"  F{k + 1}: {nome(r)} = {custo(r):.0f}")
    deposito = np.zeros_like(tau)
    usuarios = {e: [] for e in ARESTAS}
    for k, r in enumerate(rotas):
        for p in range(n):
            a, b = sorted((r[p], r[(p + 1) % n]))
            deposito[a, b] += Q / custo(r); deposito[b, a] += Q / custo(r)
            usuarios[(a, b)].append(f"F{k + 1}({custo(r):.0f})")
    novo = (1 - RHO) * tau + deposito
    for a, b in ARESTAS:
        print(f"    tau {NOMES[a]}{NOMES[b]}: {fmt((1 - RHO) * tau[a, b])} + {fmt(deposito[a, b])} = "
              f"{fmt(novo[a, b])}   [{', '.join(usuarios[(a, b)])}]")
    tau = novo
    hist_tau[t] = tau.copy()

# ---------------------------------------------------------------- figura TikZ
FOTOS = list(range(1, ITERACOES + 1))
mx = max(hist_tau[t].max() for t in FOTOS)            # mesma escala em todos os quadros
linhas = ["% Gerado por exemplo_5cidades.py -- nao editar a mao", "\\begin{tikzpicture}"]
for p, t in enumerate(FOTOS):
    linhas.append(f"  \\begin{{scope}}[xshift={p * 2.3:.2f}cm]")
    for a, b in sorted(ARESTAS, key=lambda e: hist_tau[t][e]):     # mais fortes por cima
        rel = hist_tau[t][a, b] / mx
        (x1, y1), (x2, y2) = POS[a], POS[b]
        linhas.append(f"    \\draw[unifalAzul!{8 + 92 * rel:.0f}!unifalClaro, line width={0.3 + 2.0 * rel:.2f}pt] "
                      f"({x1:.2f},{y1:.2f}) -- ({x2:.2f},{y2:.2f});")
    for c in range(n):
        x, y = POS[c]
        linhas.append(f"    \\node[cid, minimum size=9pt, font=\\tiny\\bfseries] at ({x:.2f},{y:.2f}) {{{NOMES[c]}}};")
    melhor = min(custo(r) for r in hist_rotas[t])
    na_otima = sum(custo(r) == custo(otima) for r in hist_rotas[t])
    linhas.append(f"    \\node[font=\\scriptsize, text=unifalEscuro] at (1,-0.45) {{iteração {t}}};")
    linhas.append(f"    \\node[font=\\tiny, text=unifalCinza] at (1,-0.8) {{{na_otima} de {n} na ótima}};")
    linhas.append("  \\end{scope}")
# legenda da escala de cores
linhas.append("  \\shade[left color=unifalAzul!8!unifalClaro, right color=unifalAzul] (5.25,-1.4) rectangle (8.25,-1.25);")
linhas.append("  \\node[font=\\tiny, text=unifalCinza, anchor=east] at (5.15,-1.325) {pouco feromônio};")
linhas.append("  \\node[font=\\tiny, text=unifalCinza, anchor=west] at (8.35,-1.325) {muito};")
linhas.append("\\end{tikzpicture}")
(AQUI / "feromonio_exemplo.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("\nfigura: feromonio_exemplo.tex")
