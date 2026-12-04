"""Enumerate all pattern graphs on k vertices (networkx atlas, k<=7), optionally with all loop subsets,
solve the fractional blow-up NLP with many random starts, and record the best T per pattern."""
import sys, itertools, json, time
import numpy as np
import networkx as nx
from networkx.generators.atlas import graph_atlas_g
from multiprocessing import Pool
from core import Pattern, solve

EPS = 1e-6

def work(args):
    k, edges, loops, nstarts, seed = args
    pat = Pattern(k, list(edges) + [(i, i) for i in loops])
    if not pat.tri:
        return None
    rng = np.random.default_rng(seed)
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
    return dict(k=k, edges=list(edges), loops=list(loops), T=float(T), x=[float(v) for v in x],
                pairs=pat.pairs, f=[float(v) for v in f])

if __name__ == '__main__':
    k = int(sys.argv[1]); with_loops = int(sys.argv[2]); nstarts = int(sys.argv[3]); out = sys.argv[4]
    nproc = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    tasks = []
    for G in graph_atlas_g():
        if G.number_of_nodes() != k:
            continue
        edges = [tuple(sorted(e)) for e in G.edges()]
        if sum(nx.triangles(G).values()) == 0 and not with_loops:
            continue
        if with_loops:
            for r in range(k + 1):
                for loops in itertools.combinations(range(k), r):
                    tasks.append((k, edges, loops, nstarts, len(tasks)))
        else:
            tasks.append((k, edges, (), nstarts, len(tasks)))
    print('tasks', len(tasks), flush=True)
    t0 = time.time()
    res = []
    with Pool(nproc) as p:
        for n, r in enumerate(p.imap_unordered(work, tasks, chunksize=4)):
            if r is not None:
                res.append(r)
            if n % 500 == 0:
                b = min((r['T'] for r in res), default=None)
                print(n, 'elapsed %.0f' % (time.time() - t0), 'best', b, flush=True)
    res.sort(key=lambda r: r['T'])
    json.dump(res, open(out, 'w'))
    for r in res[:25]:
        print('%.8f' % r['T'], r['edges'], 'loops', r['loops'], 'x', np.round(r['x'], 4).tolist())
