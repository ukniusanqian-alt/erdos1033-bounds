#!/usr/bin/env python3
"""
fill_missing.py -- supplementary run for the patterns that have no record in results/res_k7.json.gz
and results/res_k8.json.gz.

Background.  enum_small.py (k = 7) and enum8.py (k = 8) start the local solver of core.py from random
points only and keep a pattern only if some start ends at a point satisfying the density constraint.
For 11 of the 937 seven-vertex patterns containing a triangle, and for 180 of the 11936 eight-vertex
ones, no start did, so those patterns are absent from the stored result files.  (A typical reason: the
solver converges to a complete bipartite configuration, whose density is exactly 1/4, below the required
1/4 + 1e-6.)  This script was written while the repository was prepared, to close that gap.  For every
missing pattern it runs the same solver (core.solve, same density margin 1e-6) from
  * starts concentrated on each triangle of the pattern (these are feasible: density about 1/3), and
  * additional random starts,
and records the best value found.  Like the original search, this is numerical evidence only.

Needs numpy, scipy, networkx and the file graphs8.pkl (run gen8.py first; about 15 s).

    python3 gen8.py
    python3 fill_missing.py [nproc]        # writes results/res_missing_k7_k8.json, prints a summary
"""
import gzip
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool

import numpy as np
import networkx as nx
from networkx.generators.atlas import graph_atlas_g

from core import Pattern, solve

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = 1e-6
N_RANDOM = 40
MIXES = (0.02, 0.1, 0.3)
REPEATS = 4


def load(name):
    with gzip.open(os.path.join(HERE, 'results', name), 'rt') as fh:
        return json.load(fh)


def key(edges):
    return tuple(sorted((min(a, b), max(a, b)) for a, b in edges))


def missing_patterns():
    out = []
    have = set(key(r['edges']) for r in load('res_k7.json.gz'))
    tasks = []
    for G in graph_atlas_g():                                  # exactly the task list of enum_small.py 7 0 ...
        if G.number_of_nodes() == 7 and sum(nx.triangles(G).values()) > 0:
            tasks.append(key(G.edges()))
    miss = [t for t in tasks if t not in have]
    print('k = 7: %d patterns with a triangle, %d stored records, %d missing' % (len(tasks), len(have), len(miss)))
    out += [(7, t) for t in miss]
    have = set(key(r['edges']) for r in load('res_k8.json.gz'))
    graphs = pickle.load(open(os.path.join(HERE, 'graphs8.pkl'), 'rb'))
    tasks = []
    for adj in graphs:                                         # exactly the task list of enum8.py
        edges = [(a, b) for a in range(8) for b in range(a + 1, 8) if (adj[a] >> b) & 1]
        if Pattern(8, edges).tri:
            tasks.append(key(edges))
    miss = [t for t in tasks if t not in have]
    print('k = 8: %d graphs, %d patterns with a triangle, %d stored records, %d missing'
          % (len(graphs), len(tasks), len(have), len(miss)))
    out += [(8, t) for t in miss]
    return out


def work(args):
    idx, k, edges = args
    pat = Pattern(k, list(edges))
    rng = np.random.default_rng(10 ** 6 + idx)
    best = (np.inf, None, None)
    nsolve = 0
    starts = []
    for tri in pat.tri:
        for mix in MIXES:
            for _ in range(REPEATS):
                x0 = np.zeros(k)
                x0[list(tri)] = 1.0 / 3
                x0 = (1 - mix) * x0 + mix * rng.dirichlet(np.ones(k))
                f0 = rng.uniform(0.2, 1.0, pat.m)
                for pr in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[0], tri[2])):
                    f0[pat.idx[pr]] = 1.0
                starts.append((x0, f0))
    starts += [(None, None)] * N_RANDOM
    for x0, f0 in starts:
        try:
            T, x, f, ok = solve(pat, x0=x0, f0=f0, rng=rng, target=0.25 + EPS, maxiter=400)
        except Exception:
            continue
        nsolve += 1
        if ok and T < best[0]:
            best = (T, x, f)
    T, x, f = best
    if x is None:
        return dict(k=k, edges=[list(e) for e in edges], T=None, starts=nsolve)
    return dict(k=k, edges=[list(e) for e in edges], T=float(T), x=[float(v) for v in x],
                pairs=[list(p) for p in pat.pairs], f=[float(v) for v in f], starts=nsolve)


if __name__ == '__main__':
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    t0 = time.time()
    miss = missing_patterns()
    with Pool(nproc) as pool:
        res = pool.map(work, [(i, k, e) for i, (k, e) in enumerate(miss)], chunksize=2)
    json.dump(res, open(os.path.join(HERE, 'results', 'res_missing_k7_k8.json'), 'w'))
    for k in (7, 8):
        vals = sorted(r['T'] for r in res if r['k'] == k and r['T'] is not None)
        nofeas = sum(1 for r in res if r['k'] == k and r['T'] is None)
        print('k = %d: %d missing patterns re-run, %d still without a feasible point; min value %.10f; '
              'number below 1.463885: %d; below 1.46390: %d; below 1.46420: %d'
              % (k, sum(1 for r in res if r['k'] == k), nofeas, vals[0], sum(v < 1.463885 for v in vals),
                 sum(v < 1.4639 for v in vals), sum(v < 1.4642 for v in vals)))
    print('elapsed %.0f s' % (time.time() - t0))
