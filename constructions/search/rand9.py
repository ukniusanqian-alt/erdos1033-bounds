"""Heuristic search beyond 8 parts: (A) random patterns on k vertices, (B) butterfly + (k-5) random new vertex types,
started near the optimised butterfly.  Time-boxed.  Reports the best value found."""
import sys, time, json
import numpy as np
from multiprocessing import Pool
from core import Pattern, solve
BF = [(0, 1), (1, 2), (0, 2), (0, 3), (0, 4), (3, 4)]
BX = [0.42727843, 0.24709063, 0.07094347, 0.12734373, 0.12734373]
BFD = {(0, 1): 1.0, (1, 2): 1.0, (0, 2): 0.43512057, (0, 3): 1.0, (0, 4): 1.0, (3, 4): 0.30104858}
def work(seed):
    rng = np.random.default_rng(seed)
    k = int(rng.integers(9, 11))
    mode = seed % 2
    best = (9.0, None)
    if mode == 0:
        p = rng.uniform(0.15, 0.6)
        pairs = [(i, j) for i in range(k) for j in range(i + 1, k) if rng.random() < p]
        pat = Pattern(k, pairs)
        if not pat.tri: return (9.0, seed, mode, k, pairs)
        for s in range(6):
            try:
                T, x, f, ok = solve(pat, rng=rng, target=0.25 + 1e-6, maxiter=250)
            except Exception: continue
            if ok and T < best[0]: best = (T, None)
    else:
        pairs = list(BF)
        p = rng.uniform(0.2, 0.7)
        for v in range(5, k):
            for u in range(v):
                if rng.random() < p: pairs.append((u, v))
        pat = Pattern(k, pairs)
        for s in range(6):
            eps = rng.choice([1e-3, 1e-2, 5e-2])
            x0 = np.array([b * (1 - eps) for b in BX] + [eps / (k - 5)] * (k - 5)) * rng.uniform(0.97, 1.03, k)
            x0 = x0 / x0.sum()
            f0 = np.array([BFD.get(pr, rng.uniform(0, 1)) for pr in pat.pairs])
            try:
                T, x, f, ok = solve(pat, x0=x0, f0=f0, rng=rng, target=0.25 + 1e-6, maxiter=300)
            except Exception: continue
            if ok and T < best[0]: best = (T, None)
    return (float(best[0]), seed, mode, k, pairs)
if __name__ == '__main__':
    tlimit = float(sys.argv[1]); nproc = int(sys.argv[2])
    t0 = time.time(); best = (9.0,); n = 0; cnt = {0: 0, 1: 0}; below = 0
    with Pool(nproc) as pool:
        for r in pool.imap_unordered(work, range(10 ** 7), chunksize=4):
            n += 1; cnt[r[2]] += 1
            if r[0] < best[0]: best = r
            if r[0] < 1.46388: below += 1
            if time.time() - t0 > tlimit: 
                pool.terminate(); break
    print('patterns tried: %d (random %d, butterfly-extensions %d); best T = %.9f (mode %d, k=%d); #below 1.46388: %d' % (n, cnt[0], cnt[1], best[0], best[2], best[3], below))
    json.dump(dict(best=best[0], seed=best[1], mode=best[2], k=best[3], pairs=best[4]), open('res_rand9.json', 'w'))
