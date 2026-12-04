"""Erdos 1033 -- step-graphon ("blow-up with fractional densities") optimiser.

Pattern S: k parts, a set of allowed pairs (i,j), i<=j (i==j is a loop = quasirandom graph inside part i).
Variables: weights x_i>=0 (sum 1), densities F_ij in [0,1] on allowed pairs, T.
  degree      d_i = sum_j F_ij x_j            (loop contributes F_ii x_i)
  edge density E  = sum_{i<j} F_ij x_i x_j + sum_i F_ii x_i^2/2   (target: E >= 1/4)
  triangles: all multisets {i,j,l} whose pairs are all allowed (a loop is needed for a repeated index).
Minimise T subject to E >= 1/4 and d_i+d_j+d_l <= T for every triangle of S.
(This is conservative: every triangle of the pattern is counted even if the optimal F is 0 on one of its pairs.)
"""
import itertools
import numpy as np
from scipy.optimize import minimize


class Pattern:
    def __init__(self, k, pairs):
        self.k = k
        self.pairs = sorted(set((min(i, j), max(i, j)) for i, j in pairs))
        self.idx = {p: n for n, p in enumerate(self.pairs)}
        self.m = len(self.pairs)
        P = set(self.pairs)
        tri = []
        for i in range(k):
            for j in range(i, k):
                if (i, j) not in P:
                    continue
                for l in range(j, k):
                    if (j, l) in P and (i, l) in P:
                        tri.append((i, j, l))
        self.tri = tri
        # triangle incidence matrix (multiplicity of part i in triangle)
        self.A = np.zeros((len(tri), k))
        for t, (i, j, l) in enumerate(tri):
            self.A[t, i] += 1
            self.A[t, j] += 1
            self.A[t, l] += 1

    def Fmat(self, f):
        F = np.zeros((self.k, self.k))
        for n, (i, j) in enumerate(self.pairs):
            F[i, j] = f[n]
            F[j, i] = f[n]
        return F

    def evaluate(self, x, f):
        F = self.Fmat(f)
        d = F @ x
        E = 0.5 * x @ F @ x
        sums = self.A @ d if len(self.tri) else np.array([0.0])
        return d, E, sums


def solve(pat, x0=None, f0=None, rng=None, maxiter=400, target=0.25):
    """One SLSQP run. returns (T, x, f, ok)."""
    k, m = pat.k, pat.m
    if rng is None:
        rng = np.random.default_rng()
    if x0 is None:
        x0 = rng.dirichlet(np.ones(k))
    if f0 is None:
        f0 = rng.uniform(0.2, 1.0, m)
    z0 = np.concatenate([x0, f0, [1.6]])
    nt = len(pat.tri)
    I = np.array([p[0] for p in pat.pairs], dtype=int)
    J = np.array([p[1] for p in pat.pairs], dtype=int)
    offd = (I != J)

    def unpack(z):
        return z[:k], z[k:k + m], z[k + m]

    def degs(x, f):
        d = np.zeros(k)
        np.add.at(d, I, f * x[J])
        np.add.at(d, J[offd], f[offd] * x[I[offd]])
        return d

    def obj(z):
        return z[-1]

    def obj_grad(z):
        g = np.zeros_like(z)
        g[-1] = 1.0
        return g

    def cons_ineq(z):
        x, f, T = unpack(z)
        d = degs(x, f)
        E = np.sum(np.where(offd, f * x[I] * x[J], 0.5 * f * x[I] * x[J]))
        return np.concatenate([[E - target], T - pat.A @ d])

    def cons_ineq_jac(z):
        x, f, T = unpack(z)
        Jm = np.zeros((1 + nt, k + m + 1))
        # dE/dx_i = d_i ; dE/df = x_i x_j (or x_i^2/2)
        d = degs(x, f)
        Jm[0, :k] = d
        Jm[0, k:k + m] = np.where(offd, x[I] * x[J], 0.5 * x[I] * x[J])
        # dd/dx : F matrix ; dd_i/df_ij = x_j, dd_j/df_ij = x_i
        F = pat.Fmat(f)
        Dx = F  # d d_i / d x_j = F_ij
        Df = np.zeros((k, m))
        Df[I, np.arange(m)] += x[J]
        Df[J[offd], np.arange(m)[offd]] += x[I[offd]]
        Jm[1:, :k] = -pat.A @ Dx
        Jm[1:, k:k + m] = -pat.A @ Df
        Jm[1:, -1] = 1.0
        return Jm

    def cons_eq(z):
        return np.array([np.sum(z[:k]) - 1.0])

    def cons_eq_jac(z):
        g = np.zeros((1, k + m + 1))
        g[0, :k] = 1.0
        return g

    bounds = [(0.0, 1.0)] * k + [(0.0, 1.0)] * m + [(0.0, 3.0)]
    res = minimize(obj, z0, jac=obj_grad, method='SLSQP', bounds=bounds,
                   constraints=[{'type': 'ineq', 'fun': cons_ineq, 'jac': cons_ineq_jac},
                                {'type': 'eq', 'fun': cons_eq, 'jac': cons_eq_jac}],
                   options={'maxiter': maxiter, 'ftol': 1e-13})
    x, f, T = unpack(res.x)
    x = np.clip(x, 0, None)
    x = x / x.sum()
    f = np.clip(f, 0, 1)
    d, E, sums = pat.evaluate(x, f)
    Tt = sums.max()
    ok = (E >= target - 1e-9)
    return (Tt if ok else np.inf), x, f, ok


def best_of(pat, nstarts=30, seed=0, target=0.25):
    rng = np.random.default_rng(seed)
    best = (np.inf, None, None)
    for s in range(nstarts):
        try:
            T, x, f, ok = solve(pat, rng=rng, target=target)
        except Exception:
            continue
        if ok and T < best[0] - 1e-12:
            best = (T, x, f)
    return best


if __name__ == '__main__':
    # butterfly: a=0,b=1,c=2,d=3,e=4
    bf = Pattern(5, [(0, 1), (1, 2), (0, 2), (0, 3), (0, 4), (3, 4)])
    T, x, f = best_of(bf, 60)
    print('butterfly', repr(T))
    print(' x', np.round(x, 8))
    print(' pairs', bf.pairs)
    print(' f', np.round(f, 8))
    d, E, sums = bf.evaluate(x, f)
    print(' d', np.round(d, 8), 'E', E, 'sums', sums)
    # Erdos-Laskar triangle
    tr = Pattern(3, [(0, 1), (1, 2), (0, 2)])
    T, x, f = best_of(tr, 60)
    print('triangle', repr(T), 2 * (3 ** .5 - 1), np.round(x, 6), np.round(f, 6))
