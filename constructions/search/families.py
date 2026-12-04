"""Structured families beyond 8 parts (multi-start NLP, fractional densities)."""
import numpy as np, time, itertools, sys
from core import Pattern, solve
def run(name, k, pairs, n=120, seed=0):
    pat = Pattern(k, pairs)
    rng = np.random.default_rng(seed); best = (9, None, None); t0 = time.time()
    vals = []
    for s in range(n):
        try:
            T, x, f, ok = solve(pat, rng=rng, target=0.25 + 1e-6, maxiter=400)
        except Exception:
            continue
        if ok:
            vals.append(round(T, 6))
            if T < best[0]: best = (T, x, f)
    print('%-46s k=%2d tri=%3d best=%.8f  (distinct local values <1.4645: %s)  %.0fs' % (
        name, k, len(pat.tri), best[0], sorted(set(v for v in vals if v < 1.4645))[:4], time.time() - t0), flush=True)
    return best
def hub_components(h, r, hub_adj=False, comp='edge'):
    """h hubs, r components; every hub joined to every component vertex."""
    pairs = []; k = h; comps = []
    for j in range(r):
        if comp == 'edge':
            vs = [k, k + 1]; k += 2; pairs.append((vs[0], vs[1]))
        elif comp == 'path3':       # b - c - b'
            vs = [k, k + 1, k + 2]; k += 3; pairs += [(vs[0], vs[1]), (vs[1], vs[2])]
        elif comp == 'c4':
            vs = [k, k + 1, k + 2, k + 3]; k += 4; pairs += [(vs[0], vs[1]), (vs[1], vs[2]), (vs[2], vs[3]), (vs[3], vs[0])]
        comps.append(vs)
        for a in range(h):
            for v in vs: pairs.append((a, v))
    if hub_adj:
        pairs += list(itertools.combinations(range(h), 2))
    return k, pairs
run('butterfly (reference)', *hub_components(1, 2))
run('1 hub + 3 edge components', *hub_components(1, 3))
run('1 hub + 4 edge components', *hub_components(1, 4))
run('1 hub + 5 edge components', *hub_components(1, 5), n=80)
run('2 hubs (non-adjacent) + 3 edge components', *hub_components(2, 3))
run('2 hubs (non-adjacent) + 4 edge components', *hub_components(2, 4), n=80)
run('3 hubs (non-adjacent) + 3 edge components', *hub_components(3, 3), n=80)
run('2 hubs (adjacent) + 3 edge components', *hub_components(2, 3, hub_adj=True))
run('2 hubs (adjacent) + 4 edge components', *hub_components(2, 4, hub_adj=True), n=80)
run('1 hub + 3 path3 components', *hub_components(1, 3, comp='path3'), n=80)
run('1 hub + 2 C4 components', *hub_components(1, 2, comp='c4'), n=80)
run('2 hubs + 2 C4 components', *hub_components(2, 2, comp='c4'), n=80)
run('1 hub + edge + path3 + C4', 10, [(0, i) for i in range(1, 10)] + [(1, 2), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9), (9, 6)], n=80)
