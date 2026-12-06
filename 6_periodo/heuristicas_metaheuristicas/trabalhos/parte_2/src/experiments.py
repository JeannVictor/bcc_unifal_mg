"""Roda o CBOA nas 23 funcoes (20 execucoes, N=30, T=1000) e compara com o artigo.

Uso:
      python src/experiments.py                        # tudo -> resultados/seed42/
      python src/experiments.py --seed 123             # -> resultados/seed123/
      python src/experiments.py --funcs F1 F9 --runs 5 --iters 200 --outdir teste
Por padrao usa 1 processo, para que o tempo (ET) nao sofra disputa entre processos.
Saidas em <outdir>: resultados.csv e execucoes.csv
"""
import argparse, csv, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import benchmarks as B
from cboa import cboa

RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"


def one_run(args):
    name, seed, n, T = args
    fn, lb, ub, dim = B.FUNCS[name]
    rng = np.random.default_rng(seed)
    B.set_rng(rng)
    t0 = time.perf_counter()
    f, _, _ = cboa(fn, lb, ub, dim, n, T, rng)
    return name, f, time.perf_counter() - t0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--funcs", nargs="*", default=list(B.FUNCS))
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--iters", type=int, default=1000)
    ap.add_argument("--pop", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--workers", type=int, default=1,
                    help="processos em paralelo (padrao 1; mais processos aceleram, mas inflam o ET)")
    ap.add_argument("--outdir", type=Path, default=None,
                    help="pasta de saida (padrao: resultados/seed<SEED>)")
    a = ap.parse_args()
    outdir = a.outdir or RESULTADOS / f"seed{a.seed}"
    outdir.mkdir(parents=True, exist_ok=True)

    seeds = np.random.SeedSequence(a.seed).spawn(len(a.funcs) * a.runs)
    tasks = [(f, seeds[i * a.runs + r], a.pop, a.iters)
             for i, f in enumerate(a.funcs) for r in range(a.runs)]
    with Pool(a.workers) as p:
        res = p.map(one_run, tasks)

    rows = []
    print(f"{'Func':<5}{'Media':>14}{'Melhor':>14}{'Desvio':>12}{'Mediana':>14}{'ET(s)':>8}{'Media artigo':>16}")
    for f in a.funcs:
        vals = np.array([r[1] for r in res if r[0] == f])
        et = np.mean([r[2] for r in res if r[0] == f])
        row = dict(func=f, mean=vals.mean(), best=vals.min(), std=vals.std(ddof=1),
                   median=np.median(vals), et=et, paper_mean=B.PAPER_MEAN[f])
        rows.append(row)
        print(f"{f:<5}{row['mean']:>14.6g}{row['best']:>14.6g}{row['std']:>12.3g}"
              f"{row['median']:>14.6g}{et:>8.2f}{row['paper_mean']:>16.6g}")
    with open(outdir / "resultados.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    runs_csv = outdir / "execucoes.csv"
    with open(runs_csv, "w", newline="") as fh:   # valor final de cada execucao
        w = csv.writer(fh); w.writerow(["func", "run", "fbest", "et"])
        for f in a.funcs:
            for r, (_, fb, et) in enumerate(x for x in res if x[0] == f):
                w.writerow([f, r, repr(float(fb)), et])
    print(f"\nSalvo em {outdir}: resultados.csv e execucoes.csv")