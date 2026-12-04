"""All 12346 graphs on 8 vertices as patterns (no loops), fractional densities, multi-start NLP."""
import sys, pickle, json, time
import numpy as np
from multiprocessing import Pool
from core import Pattern, solve

EPS = 1e-6

def work(args):
    idx, adj, nstarts = args
    k = len(adj)
    edges = [(a, b) for a in range(k) for b in range(a + 1, k) if (adj[a] >> b) & 1]
    pat = Pattern(k, edges)
    if not pat.tri:
        return None
    rng = np.random.default_rng(idx)
    best = (np.inf, None, None)
    for s in range(nstarts):
        try:
            T, x, f, ok = solve(pat, rng=rng, target=0.25 + EPS, maxiter=300)
        except Exception:
            continue
        if ok and T < best[0]:
            best = (T, x, f)
    T, x, f = best
    if x is None:
        return None
    return dict(k=k, edges=edges, T=float(T), x=[float(v) for v in x], pairs=pat.pairs, f=[float(v) for v in f])

if __name__ == '__main__':
    nstarts = int(sys.argv[1]); nproc = int(sys.argv[2]); out = sys.argv[3]
    graphs = pickle.load(open('graphs8.pkl', 'rb'))
    tasks = [(i, adj, nstarts) for i, adj in enumerate(graphs)]
    t0 = time.time()
    res = []
    with Pool(nproc) as p:
        for n, r in enumerate(p.imap_unordered(work, tasks, chunksize=8)):
            if r is not None:
                res.append(r)
            if n % 1000 == 0:
                b = min((r['T'] for r in res), default=None)
                print(n, 'elapsed %.0f' % (time.time() - t0), 'best', b, flush=True)
    res.sort(key=lambda r: r['T'])
    json.dump(res, open(out, 'w'))
    print('done', len(res), 'best', res[0]['T'], 'elapsed %.0f' % (time.time() - t0))
    for r in res[:10]:
        print('%.9f' % r['T'], r['edges'], np.round(r['x'], 4).tolist())
