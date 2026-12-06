"""Chef-Based Optimization Algorithm (CBOA) - port em Python de CBOA.m (Trojovska & Dehghani, 2022)."""
import numpy as np


def cboa(fitness, lb, ub, dim, n_agents=30, max_iter=1000, rng=None):
    rng = np.random.default_rng() if rng is None else rng
    lb = np.broadcast_to(np.asarray(lb, dtype=float), (dim,)).copy()
    ub = np.broadcast_to(np.asarray(ub, dtype=float), (dim,)).copy()
    N = n_agents

    # Inicializacao (Eq. 2)
    X = lb + rng.random((N, dim)) * (ub - lb)
    fit = np.array([fitness(x) for x in X])
    fbest, xbest = np.inf, None
    curve = np.empty(max_iter)

    def try_update(i, cand):
        """Regra gulosa (Eqs. 7, 11, 13, 15, 17), com clipping nos limites."""
        cand = np.clip(cand, lb, ub)
        f = fitness(cand)
        if f < fit[i]:
            X[i], fit[i] = cand, f

    for t in range(1, max_iter + 1):
        # Atualiza o melhor no INICIO da iteracao, como em CBOA.m: o valor
        # registrado em curve[t-1] reflete a populacao ao fim da iteracao t-1
        j = int(np.argmin(fit))
        if fit[j] < fbest:
            fbest, xbest = fit[j], X[j].copy()

        # Ordenacao da populacao (Eqs. 4 e 5)
        order = np.argsort(fit, kind="stable")
        X, fit = X[order], fit[order]
        # Numero de chefs: formula do codigo oficial (decresce linearmente); nao consta no artigo
        n_c = max(1, int(np.floor(0.2 * N * (1 - t / max_iter) + 0.5)))
        lo, hi = lb / t, ub / t  # Eqs. 8 e 9

        # Fase 1: chefs instrutores
        for i in range(n_c):
            I = 1 + rng.random()
            bc = X[0]
            try_update(i, X[i] + rng.random(dim) * (bc - I * X[i]))      # Eq. 6
            try_update(i, X[i] + lo + rng.random() * (hi - lo))          # Eq. 10

        # Fase 2: estudantes
        for i in range(n_c, N):
            ci = X[rng.integers(n_c)].copy()
            I = 1 + rng.random()
            try_update(i, X[i] + rng.random() * (ci - I * X[i]))         # Eq. 12
            c = X[i].copy(); k = rng.integers(dim); c[k] = ci[k]         # Eq. 14
            try_update(i, c)
            c = X[i].copy(); k = rng.integers(dim)                       # Eq. 16
            c[k] = c[k] + lo[k] + rng.random() * (hi[k] - lo[k])        # mesma associatividade do .m
            try_update(i, c)

        curve[t - 1] = fbest

    return fbest, xbest, curve