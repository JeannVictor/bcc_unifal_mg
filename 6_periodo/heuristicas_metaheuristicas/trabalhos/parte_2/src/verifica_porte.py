"""Verificacao de equivalencia logica entre cboa.py e uma transliteracao literal de CBOA.m.

Como nao ha MATLAB/Octave disponivel, nao e possivel reproduzir o fluxo de numeros
aleatorios do MATLAB (Mersenne Twister). Em vez disso, este script transcreve
CBOA.m linha a linha (indices 1-based convertidos, copias explicitas, max/min em vez
de clip, sortrows estavel, atualizacao de fbest no inicio da iteracao) e alimenta
as DUAS implementacoes com o MESMO fluxo de numeros aleatorios. Se o porte for fiel,
as curvas de convergencia devem coincidir bit a bit.

Uso:
    python src/verifica_porte.py
"""
import argparse
import numpy as np
import benchmarks as B
from cboa import cboa


def cboa_literal(SearchAgents, Max_iterations, lowerbound, upperbound, dimension, fitness, rng):
    """Transliteracao de CBOA.m. Cada bloco cita o trecho MATLAB correspondente."""
    rand = lambda *shape: rng.random(shape) if shape else rng.random()
    randperm1 = lambda n: rng.integers(n) + 1          # randperm(n,1) -> 1..n

    lowerbound = np.ones(dimension) * np.asarray(lowerbound, dtype=float)
    upperbound = np.ones(dimension) * np.asarray(upperbound, dtype=float)

    # X(:,i) = lowerbound(i)+rand(SearchAgents,1).*(upperbound(i)-lowerbound(i))
    # (mesma distribuicao; a ordem dos sorteios segue cboa.py para permitir comparacao)
    X = lowerbound + rand(SearchAgents, dimension) * (upperbound - lowerbound)
    fit = np.zeros(SearchAgents)
    for i in range(1, SearchAgents + 1):
        fit[i - 1] = fitness(X[i - 1, :].copy())

    best_so_far = np.zeros(Max_iterations)
    for t in range(1, Max_iterations + 1):
        # [Fbest, Blocation] = min(fit);
        Blocation = int(np.argmin(fit)); Fbest = fit[Blocation]
        if t == 1:
            Xbest = X[Blocation, :].copy(); fbest = Fbest
        elif Fbest < fbest:
            fbest = Fbest; Xbest = X[Blocation, :].copy()

        # XFsort = sortrows(XF, dimension+1)   (sortrows e estavel)
        XF = np.column_stack([X, fit])
        XFsort = XF[np.argsort(XF[:, dimension], kind="stable")]
        X = XFsort[:, :dimension].copy(); fit = XFsort[:, dimension].copy()
        # N_C = max(1, round(...)); round do MATLAB arredonda .5 para longe do zero
        x = 0.2 * SearchAgents * (1 - t / Max_iterations)
        N_C = max(1, int(np.sign(x) * np.floor(abs(x) + 0.5)))

        for i in range(1, N_C + 1):
            I = 1 + rand()
            BC = X[0, :].copy()
            X_C_S1 = X[i - 1, :] + rand(dimension) * (BC - I * X[i - 1, :])        # Eq(6)
            X_C_S1 = np.maximum(X_C_S1, lowerbound); X_C_S1 = np.minimum(X_C_S1, upperbound)
            fit_C_S1 = fitness(X_C_S1)
            if fit_C_S1 < fit[i - 1]:
                X[i - 1, :] = X_C_S1; fit[i - 1] = fit_C_S1

            lo_local = lowerbound / t                                             # Eq(8)
            hi_local = upperbound / t                                             # Eq(9)
            X_C_S2 = X[i - 1, :] + lo_local + rand() * (hi_local - lo_local)      # Eq(10)
            X_C_S2 = np.maximum(X_C_S2, lowerbound); X_C_S2 = np.minimum(X_C_S2, upperbound)
            fit_C_S2 = fitness(X_C_S2)
            if fit_C_S2 < fit[i - 1]:
                X[i - 1, :] = X_C_S2; fit[i - 1] = fit_C_S2

        for i in range(1 + N_C, SearchAgents + 1):
            k = randperm1(N_C)
            CI = X[k - 1, :].copy()
            I = 1 + rand()
            X_S_S1 = X[i - 1, :] + rand() * (CI - I * X[i - 1, :])                # Eq(12)
            X_S_S1 = np.maximum(X_S_S1, lowerbound); X_S_S1 = np.minimum(X_S_S1, upperbound)
            fit_S_S1 = fitness(X_S_S1)
            if fit_S_S1 < fit[i - 1]:
                X[i - 1, :] = X_S_S1; fit[i - 1] = fit_S_S1

            k = randperm1(dimension)                                              # Eq(14)
            X_S_S2 = X[i - 1, :].copy(); X_S_S2[k - 1] = CI[k - 1]
            X_S_S2 = np.maximum(X_S_S2, lowerbound); X_S_S2 = np.minimum(X_S_S2, upperbound)
            fit_S_S2 = fitness(X_S_S2)
            if fit_S_S2 < fit[i - 1]:
                X[i - 1, :] = X_S_S2; fit[i - 1] = fit_S_S2

            k = randperm1(dimension)                                              # Eq(16)
            X_S_S3 = X[i - 1, :].copy()
            X_S_S3[k - 1] = X_S_S3[k - 1] + lo_local[k - 1] + rand() * (hi_local[k - 1] - lo_local[k - 1])
            X_S_S3 = np.maximum(X_S_S3, lowerbound); X_S_S3 = np.minimum(X_S_S3, upperbound)
            fit_S_S3 = fitness(X_S_S3)
            if fit_S_S3 < fit[i - 1]:
                X[i - 1, :] = X_S_S3; fit[i - 1] = fit_S_S3

        best_so_far[t - 1] = fbest
    return fbest, Xbest, best_so_far


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--funcs", nargs="*", default=list(B.FUNCS))
    ap.add_argument("--iters", type=int, default=1000)
    ap.add_argument("--pop", type=int, default=30)
    ap.add_argument("--seed", type=int, default=2024)
    a = ap.parse_args()
    ok_all = True
    for name in a.funcs:
        fn, lb, ub, dim = B.FUNCS[name]
        r1 = np.random.default_rng(a.seed); B.set_rng(r1)
        f1, x1, c1 = cboa(fn, lb, ub, dim, a.pop, a.iters, r1)
        r2 = np.random.default_rng(a.seed); B.set_rng(r2)
        f2, x2, c2 = cboa_literal(a.pop, a.iters, lb, ub, dim, fn, r2)
        ok = np.array_equal(c1, c2) and np.array_equal(x1, x2) and f1 == f2
        ok_all &= ok
        print(f"{name:<4} cboa.py={f1:<24.16g} literal={f2:<24.16g} identicos={ok}")
    print("\nRESULTADO:", "porte equivalente bit a bit" if ok_all else "DIVERGENCIA encontrada")
