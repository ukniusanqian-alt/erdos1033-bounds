#!/usr/bin/env python3
"""
verify_flag_cert_v2.py -- exact, self-contained checker for "version 2" flag certificates (Erdos problem 1033).

Usage:  python3 verify_flag_cert_v2.py CERT.json [nproc]
Standard library only (integers / fractions).  Same mathematics as verify_flag_cert.py (read the long
docstring there for Theorem A, Lemma R and their proofs); the differences are only:
  * sum-of-squares blocks may live on `level` = N or N-1 vertices (s + 2u = level).  For level < N the
    matrix P_sigma(H) is the probability over theta and an ORDERED PAIR OF DISJOINT u-sets (A,B) of the
    remaining vertices of H (some vertices of H stay unused).  The proof of Theorem A(b) is unchanged.
  * the work is organised per graph (one pass over all theta), so that N = 8 (12346 graphs) is feasible;
  * the completeness check of the graph list uses colour refinement before brute force.

It prints  delta = max_H (*)  exactly and the certified constant  T (1 - delta/(1 - 2T/3)).
"""
import itertools
import json
import sys
from fractions import Fraction
from math import comb, factorial, perm


def pair_list(m):
    return [(a, b) for a in range(m) for b in range(a + 1, m)]


def code_of(adj, vs):
    c = 0
    bit = 1
    m = len(vs)
    for a in range(m):
        ra = adj[vs[a]]
        for b in range(a + 1, m):
            if (ra >> vs[b]) & 1:
                c |= bit
            bit <<= 1
    return c


class Canon:
    """canonical code of a flag with s labelled and u unlabelled vertices (min over orders of the unlabelled)."""

    def __init__(self, s, u):
        self.s, self.u = s, u
        m = s + u
        pl = pair_list(m)
        pidx = {p: n for n, p in enumerate(pl)}
        self.maps = []
        for pm in itertools.permutations(range(s, m)):
            full = list(range(s)) + list(pm)
            mp = []
            for (a, b) in pl:
                x, y = full[a], full[b]
                if x > y:
                    x, y = y, x
                mp.append(pidx[(x, y)])
            self.maps.append(mp)
        self.npairs = len(pl)
        self.cache = {}
        self.sig_bits = [n for n, (a, b) in enumerate(pl) if b < s]
        self.free_bits = [n for n, (a, b) in enumerate(pl) if b >= s]

    def __call__(self, code):
        r = self.cache.get(code)
        if r is None:
            if self.u == 1:
                r = code
            else:
                r = min(sum(1 << n for n in range(self.npairs) if (code >> mp[n]) & 1) for mp in self.maps)
            self.cache[code] = r
        return r

    def family(self, sigma):
        base = 0
        for t, n in enumerate(self.sig_bits):
            if (sigma >> t) & 1:
                base |= 1 << n
        codes = set()
        for bits in range(1 << len(self.free_bits)):
            c = base
            for t, n in enumerate(self.free_bits):
                if (bits >> t) & 1:
                    c |= 1 << n
            codes.add(self(c))
        fl = sorted(codes)
        return {c: i for i, c in enumerate(fl)}


def refine(adj, N):
    """colour refinement; returns list of colours (isomorphism-invariant integers 0..k-1)."""
    col = [bin(adj[v]).count('1') for v in range(N)]
    while True:
        sig = [(col[v], tuple(sorted(col[w] for w in range(N) if (adj[v] >> w) & 1))) for v in range(N)]
        order = sorted(set(sig))
        new = [order.index(s) for s in sig]
        if len(set(new)) == len(set(col)):
            return new
        col = new


def canon_and_aut(adj, N):
    col = refine(adj, N)
    classes = {}
    for v in range(N):
        classes.setdefault(col[v], []).append(v)
    keys = sorted(classes)
    best = None
    count = {}
    for combo in itertools.product(*[itertools.permutations(classes[k]) for k in keys]):
        order = tuple(v for part in combo for v in part)
        c = code_of(adj, order)
        count[c] = count.get(c, 0) + 1
        if best is None or c < best:
            best = c
    # all class-respecting orders with the same code differ by automorphisms; the number of orders giving
    # the minimal code equals |Aut|
    return (tuple(sorted((k, len(classes[k])) for k in keys)), best), count[best]


def check_graph_list(graphs, N):
    total = 0
    seen = set()
    for adj in graphs:
        assert len(adj) == N
        for i in range(N):
            assert (adj[i] >> i) & 1 == 0 and adj[i] < (1 << N)
            for j in range(N):
                assert ((adj[i] >> j) & 1) == ((adj[j] >> i) & 1)
        key, aut = canon_and_aut(adj, N)
        assert key not in seen, 'two isomorphic graphs in the list'
        seen.add(key)
        assert factorial(N) % aut == 0
        total += factorial(N) // aut
    assert total == 2 ** (N * (N - 1) // 2), 'graph list is not complete'


def gram(L):
    dim = len(L)
    G = [[0] * dim for _ in range(dim)]
    for a in range(dim):
        for b in range(a, dim):
            v = sum(x * y for x, y in zip(L[a], L[b]))
            G[a][b] = v
            G[b][a] = v
    return G


CTX = {}


def prepare(cert):
    N = cert['N']
    T = Fraction(cert['T'][0], cert['T'][1])
    bits = cert['bits']
    std = {}       # (level, s) -> {sigma: (fam, Gram)}
    canons = {}
    for blk in cert['std']:
        level, s, u, sigma, L = blk['level'], blk['s'], blk['u'], blk['sigma'], blk['L']
        assert level in (N, N - 1) and s + 2 * u == level and u >= 1
        assert 0 <= sigma < (1 << (s * (s - 1) // 2))
        if (s, u) not in canons:
            canons[(s, u)] = Canon(s, u)
        fam = canons[(s, u)].family(sigma)
        assert len(L) == len(fam)
        d = std.setdefault((level, s, u), {})
        assert sigma not in d
        d[sigma] = (fam, gram(L))
    lam = cert['lin']
    assert all(isinstance(v, int) and v >= 0 for v in lam)
    if (3, N - 4) not in canons:
        canons[(3, N - 4)] = Canon(3, N - 4)
    linfam = canons[(3, N - 4)].family(7)
    assert len(lam) == len(linfam)
    psd = {}       # sigma -> (fam, [(tri, Gram)])
    sp = N - 3
    if (sp, 1) not in canons:
        canons[(sp, 1)] = Canon(sp, 1)
    for blk in cert['psd']:
        s, sigma, tri, L = blk['s'], blk['sigma'], tuple(blk['tri']), blk['L']
        assert s == sp and len(set(tri)) == 3 and all(0 <= t < s for t in tri)
        pl = pair_list(s)
        for a, b in itertools.combinations(sorted(tri), 2):
            assert (sigma >> pl.index((a, b))) & 1, 'tri is not a triangle of sigma'
        fam = canons[(sp, 1)].family(sigma)
        assert len(L) == len(fam)
        ent = psd.setdefault(sigma, (fam, []))
        ent[1].append((tri, gram(L)))
    CTX.update(N=N, T=T, bits=bits, std=std, canons=canons, lam=lam, linfam=linfam, psd=psd)


def value(adj):
    N, T, bits = CTX['N'], CTX['T'], CTX['bits']
    D1 = 1 << bits
    D2 = 1 << (2 * bits)
    canons = CTX['canons']
    verts = tuple(range(N))
    e = sum(bin(a).count('1') for a in adj) // 2
    val = Fraction(e, comb(N, 2)) - Fraction(1, 2)
    # sum-of-squares blocks
    for (level, s, u), blocks in CTX['std'].items():
        cn = canons[(s, u)]
        acc = 0
        for theta in itertools.permutations(verts, s):
            ent = blocks.get(code_of(adj, theta))
            if ent is None:
                continue
            fam, Gm = ent
            rest = [v for v in verts if v not in theta]
            fc = {}
            for A in itertools.combinations(rest, u):
                fc[A] = fam[cn(code_of(adj, theta + A))]
            for A in itertools.combinations(rest, u):
                rowA = Gm[fc[A]]
                rest2 = [v for v in rest if v not in A]
                for B in itertools.combinations(rest2, u):
                    acc += rowA[fc[B]]
        den = perm(N, s) * comb(N - s, u) * comb(N - s - u, u) * D2
        val += Fraction(acc, den)
    # linear multipliers
    lam, linfam = CTX['lam'], CTX['linfam']
    r = N - 4
    cn = canons[(3, r)]
    accA = 0
    accB = 0
    for theta in itertools.permutations(verts, 3):
        if code_of(adj, theta) != 7:
            continue
        rest = [v for v in verts if v not in theta]
        for R in itertools.combinations(rest, r):
            lf = lam[linfam[cn(code_of(adj, theta + R))]]
            if lf:
                w = [v for v in rest if v not in R][0]
                k = sum((adj[w] >> t) & 1 for t in theta)
                accA += lf
                accB += lf * k
    val += (T * accA - accB) / (perm(N, 3) * comb(N - 3, r) * D1)
    # PSD multipliers
    sp = N - 3
    accA = 0
    accB = 0
    for theta in itertools.permutations(verts, sp):
        ent = CTX['psd'].get(code_of(adj, theta))
        if ent is None:
            continue
        fam, lst = ent
        rest = [v for v in verts if v not in theta]
        fl = {v: fam[code_of(adj, theta + (v,))] for v in rest}
        for tri, Gm in lst:
            kk = {w: sum((adj[w] >> theta[t]) & 1 for t in tri) for w in rest}
            for w1, w2, w in itertools.permutations(rest, 3):
                g = Gm[fl[w1]][fl[w2]]
                accA += g
                accB += g * kk[w]
    val += (T * accA - accB) / (perm(N, sp) * 6 * D2)
    return val


def main(path, nproc=1):
    cert = json.load(open(path))
    assert cert.get('version') == 2
    N = cert['N']
    graphs = [tuple(a) for a in cert['graphs']]
    prepare(cert)
    T = CTX['T']
    print('N = %d, T = %s = %.8f, %d graphs, %d SOS blocks, %d PSD multiplier blocks' % (
        N, T, float(T), len(graphs), len(cert['std']), len(cert['psd'])), flush=True)
    check_graph_list(graphs, N)
    print('graph list: complete and irredundant (orbit count = 2^%d)' % (N * (N - 1) // 2), flush=True)
    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(nproc) as pool:
            vals = pool.map(value, graphs, chunksize=32)
    else:
        vals = [value(adj) for adj in graphs]
    delta = max(vals)
    print('delta = max_H (*) = %s' % delta)
    print('      ~ %.6e' % float(delta))
    assert T < Fraction(3, 2)
    room = 1 - 2 * T / 3
    assert delta < room
    bound = T if delta <= 0 else T * (1 - delta / room)
    b8 = Fraction(int(bound * 10 ** 8), 10 ** 8)
    print('CERTIFIED:  liminf h(n)/n >= T(1 - delta/(1-2T/3)) >= %s  (= %.8f)' % (b8, float(b8)))
    return delta


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
