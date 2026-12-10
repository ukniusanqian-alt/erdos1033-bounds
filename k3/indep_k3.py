#!/usr/bin/env python3
"""
indep_k3.py -- second, independently organised exact checker for "erdos1033-k3-v1" certificates.

Usage:   python indep_k3.py CERT.json [nproc]

It certifies the same statement as verify_k3.py (see the docstring there and PROOF.md) but computes val(H)
literally from the definition: for every graph H all N! orderings pi of its vertices are enumerated (numpy integer
arrays), the outcomes (type, flags, sign, k, ...) of each ordering are read off, equal outcomes are grouped, and the
group counts are combined with the certificate numbers in exact integer / Fraction arithmetic.
No floating point number enters any decision; numpy is used only for integer indexing and counting.
Nothing is imported from the other programs in this directory.

Completeness of the graph list: canonical codes (minimum code over all N! orderings) are pairwise distinct and the
orbit sizes N!/|Aut| add up to 2^C(N,2).
"""
import itertools
import json
import sys
from fractions import Fraction
from math import comb, factorial

import numpy as np


def pairs(m):
    return [(a, b) for a in range(m) for b in range(a + 1, m)]


def flag_tables(s, u):
    """over all raw codes of graphs on s+u ordered vertices (first s labelled): sig = type code,
    idx = index of the flag among the flags of its type (by increasing canonical code), size = dict type -> #flags."""
    m = s + u
    pl = pairs(m)
    pos = {p: n for n, p in enumerate(pl)}
    codes = np.arange(1 << len(pl), dtype=np.int64)
    canon = None
    for pm in itertools.permutations(range(s, m)):
        order = list(range(s)) + list(pm)
        new = np.zeros(len(codes), dtype=np.int64)
        for n, (a, b) in enumerate(pl):
            x, y = order[a], order[b]
            if x > y:
                x, y = y, x
            new |= ((codes >> pos[(x, y)]) & 1) << n
        canon = new if canon is None else np.minimum(canon, new)
    sig = np.zeros(len(codes), dtype=np.int64)
    for t, (a, b) in enumerate(pairs(s)):
        sig |= ((codes >> pos[(a, b)]) & 1) << t
    reps = np.unique(canon)
    rsig = sig[reps]
    rank = np.full(len(codes), -1, dtype=np.int64)
    size = {}
    order = np.lexsort((reps, rsig))
    reps_o, rsig_o = reps[order], rsig[order]
    start = 0
    for k in range(1, len(reps_o) + 1):
        if k == len(reps_o) or rsig_o[k] != rsig_o[start]:
            rank[reps_o[start:k]] = np.arange(k - start)
            size[int(rsig_o[start])] = k - start
            start = k
    return sig, rank[canon], size


def min_code_table(m):
    """canon[raw code] = minimum code over all m! orderings (graphs on m vertices)."""
    pl = pairs(m)
    pos = {p: n for n, p in enumerate(pl)}
    codes = np.arange(1 << len(pl), dtype=np.int64)
    canon = codes.copy()
    for pm in itertools.permutations(range(m)):
        new = np.zeros(len(codes), dtype=np.int64)
        for n, (a, b) in enumerate(pl):
            x, y = pm[a], pm[b]
            if x > y:
                x, y = y, x
            new |= ((codes >> pos[(x, y)]) & 1) << n
        canon = np.minimum(canon, new)
    return canon


def gram_obj(L, rows):
    assert isinstance(L, list) and len(L) == rows and rows > 0
    w = len(L[0])
    for row in L:
        assert isinstance(row, list) and len(row) == w
        for v in row:
            assert isinstance(v, int) and not isinstance(v, bool)
    A = np.array(L, dtype=object).reshape(rows, w)
    return A.dot(A.T)


CTX = {}


def prepare(cert):
    assert cert.get('format') == 'erdos1033-k3-v1'
    N = cert['N']
    c = Fraction(cert['c'][0], cert['c'][1])
    assert c > 0 and isinstance(N, int) and N >= 5
    perms = np.array(list(itertools.permutations(range(N))), dtype=np.int64)
    pl = pairs(N)
    pos = {p: n for n, p in enumerate(pl)}
    PA = perms[:, [a for a, b in pl]]
    PB = perms[:, [b for a, b in pl]]

    def cols_w(positions):
        assert list(positions) == sorted(positions)
        m = len(positions)
        cols = [pos[(positions[a], positions[b])] for a in range(m) for b in range(a + 1, m)]
        return np.array(cols, dtype=np.int64), np.array([1 << n for n in range(len(cols))], dtype=np.int64)

    tables = {}

    def tab(s, u):
        if (s, u) not in tables:
            tables[(s, u)] = flag_tables(s, u)
        return tables[(s, u)]

    def block(blk, s, u):
        sigma, den = blk['sigma'], blk['den']
        assert isinstance(den, int) and not isinstance(den, bool) and den > 0 and isinstance(sigma, int)
        sig, idx, size = tab(s, u)
        assert sigma in size
        return sigma, den, gram_obj(blk['L'], size[sigma])

    def has_table(s, sigmas):
        h = np.zeros(1 << (s * (s - 1) // 2), dtype=bool)
        h[list(sigmas)] = True
        return h

    fams = dict(sos={}, k3sos={}, k2sos={})
    for blk in cert['sos']:
        s, u = blk['s'], blk['u']
        assert s >= 0 and u >= 1 and s + 2 * u == N
        sigma, den, G = block(blk, s, u)
        d = fams['sos'].setdefault((s, u), {})
        assert sigma not in d
        d[sigma] = (den, G)
    for blk in cert['k3sos']:
        s, u, tri = blk['s'], blk['u'], blk['tri']
        assert s >= 3 and u >= 1 and s + 2 * u + 1 == N
        assert len(tri) == 3 and len(set(tri)) == 3 and all(isinstance(t, int) and 0 <= t < s for t in tri)
        sigma, den, G = block(blk, s, u)
        spl = pairs(s)
        for a, b in itertools.combinations(sorted(tri), 2):
            assert (sigma >> spl.index((a, b))) & 1, 'tri is not a triangle of the type'
        fams['k3sos'].setdefault((s, u), {}).setdefault(sigma, []).append((sum(1 << t for t in tri), den, G))
    for blk in cert['k2sos']:
        s, u = blk['s'], blk['u']
        assert s >= 0 and u >= 1 and s + 2 * u == N - 2
        sigma, den, G = block(blk, s, u)
        d = fams['k2sos'].setdefault((s, u), {})
        assert sigma not in d
        d[sigma] = (den, G)
    geo = {}
    for kind in ('sos', 'k3sos', 'k2sos'):
        for (s, u), d in fams[kind].items():
            geo[(kind, s, u)] = (cols_w(list(range(s + u))), cols_w(list(range(s)) + list(range(s + u, s + 2 * u))),
                                 has_table(s, d.keys()))
    lin = cert['k3lin']
    assert isinstance(lin['den'], int) and lin['den'] > 0
    sig, idx, size = tab(3, N - 4)
    assert len(lin['lam']) == size[7]
    for v in lin['lam']:
        assert isinstance(v, int) and not isinstance(v, bool) and v >= 0
    # K2 linear
    m = N - 2
    canon_m = min_code_table(m)
    alpha = {}
    assert len(cert['k2lin']['graphs']) == len(cert['k2lin']['alpha'])
    for adj, (num, den) in zip(cert['k2lin']['graphs'], cert['k2lin']['alpha']):
        assert isinstance(num, int) and isinstance(den, int) and den > 0 and num >= 0 and len(adj) == m
        raw = 0
        for n_, (a, b) in enumerate(pairs(m)):
            assert ((adj[a] >> b) & 1) == ((adj[b] >> a) & 1)
            if (adj[a] >> b) & 1:
                raw |= 1 << n_
        for a in range(m):
            assert isinstance(adj[a], int) and 0 <= adj[a] < (1 << m) and not (adj[a] >> a) & 1
        key = int(canon_m[raw])
        assert key not in alpha, 'two isomorphic graphs in the k2lin list'
        alpha[key] = Fraction(num, den)
    CTX.update(N=N, c=c, PA=PA, PB=PB, pos=pos, tables=tables, fams=fams, geo=geo, lam=lin['lam'], lamden=lin['den'],
               lin_cols=cols_w(list(range(N - 1))), k2cols=cols_w(list(range(N - 2))), canon_m=canon_m, alpha=alpha,
               allw=np.array([1 << n for n in range(len(pl))], dtype=np.int64))


def grouped(key, weight=None):
    """unique keys with exact integer sums of weights (weights are small integers)."""
    uq, inv = np.unique(key, return_inverse=True)
    if weight is None:
        cnt = np.bincount(inv, minlength=len(uq))
    else:
        cnt = np.zeros(len(uq), dtype=np.int64)
        np.add.at(cnt, inv, weight)
    return uq.tolist(), cnt.tolist()


def check_one(adj):
    N, c = CTX['N'], CTX['c']
    pos = CTX['pos']
    assert len(adj) == N
    A = np.zeros((N, N), dtype=np.int64)
    for i in range(N):
        assert isinstance(adj[i], int) and 0 <= adj[i] < (1 << N) and not (adj[i] >> i) & 1
        for j in range(N):
            A[i, j] = (adj[i] >> j) & 1
    assert (A == A.T).all()
    E = A[CTX['PA'], CTX['PB']]                       # E[p, n] = 1 iff the n-th pair of positions is an edge
    full = E @ CTX['allw']
    canon = int(full.min())
    ident = sum(int(A[a, b]) << n for n, (a, b) in enumerate(pairs(N)))
    aut = int((full == ident).sum())
    nfact = factorial(N)
    ntri = int(np.trace(A @ A @ A)) // 6
    sign = 2 * E[:, pos[(N - 2, N - 1)]] - 1
    val = Fraction(0)
    # SOS blocks
    for (s, u), blocks in CTX['fams']['sos'].items():
        sig, idx, size = CTX['tables'][(s, u)]
        (cA, wA), (cB, wB), has = CTX['geo'][('sos', s, u)]
        codeA = E[:, cA] @ wA
        codeB = E[:, cB] @ wB
        sg = sig[codeA]
        sel = has[sg]
        uq, cnt = grouped((sg[sel] << 24) | (idx[codeA[sel]] << 12) | idx[codeB[sel]])
        acc = {}
        for k, n_ in zip(uq, cnt):
            den, G = blocks[k >> 24]
            acc[den] = acc.get(den, 0) + n_ * G[(k >> 12) & 4095, k & 4095]
        for den, v in acc.items():
            val += Fraction(int(v), den * nfact)
    # linear K3 multipliers
    sig, idx, size = CTX['tables'][(3, N - 4)]
    cL, wL = CTX['lin_cols']
    code = E[:, cL] @ wL
    kk = E[:, pos[(0, N - 1)]] + E[:, pos[(1, N - 1)]] + E[:, pos[(2, N - 1)]]
    sel = sig[code] == 7
    uq, cnt = grouped(idx[code][sel] * 4 + kk[sel])
    accA = accB = 0
    lam = CTX['lam']
    for k, n_ in zip(uq, cnt):
        lf = lam[k >> 2]
        accA += n_ * lf
        accB += n_ * lf * (k & 3)
    val += (c * accA - accB) / (CTX['lamden'] * nfact)
    # PSD K3 multipliers
    for (s, u), blocks in CTX['fams']['k3sos'].items():
        sig, idx, size = CTX['tables'][(s, u)]
        (cA, wA), (cB, wB), has = CTX['geo'][('k3sos', s, u)]
        codeA = E[:, cA] @ wA
        codeB = E[:, cB] @ wB
        sg = sig[codeA]
        sel = has[sg]
        mm = np.zeros(len(E), dtype=np.int64)          # which labelled vertices are adjacent to the last vertex
        for t in range(s):
            mm |= E[:, pos[(t, N - 1)]] << t
        uq, cnt = grouped((sg[sel] << 32) | (idx[codeA[sel]] << 20) | (idx[codeB[sel]] << 8) | mm[sel])
        acc = {}
        for k, n_ in zip(uq, cnt):
            a = (k >> 20) & 4095
            b = (k >> 8) & 4095
            m_ = k & 255
            for mask, den, G in blocks[k >> 32]:
                g = n_ * G[a, b]
                e = acc.setdefault(den, [0, 0])
                e[0] += g
                e[1] += g * bin(m_ & mask).count('1')
        for den, (ga, gb) in acc.items():
            val += (c * int(ga) - int(gb)) / (den * nfact)
    # linear K2 multipliers
    cK, wK = CTX['k2cols']
    cls = CTX['canon_m'][E[:, cK] @ wK]
    uq, cnt = grouped(cls, sign)
    acc = Fraction(0)
    for k, n_ in zip(uq, cnt):
        a = CTX['alpha'].get(k)
        if a is not None and n_:
            acc += n_ * a
    val += acc / nfact
    # PSD K2 multipliers
    for (s, u), blocks in CTX['fams']['k2sos'].items():
        sig, idx, size = CTX['tables'][(s, u)]
        (cA, wA), (cB, wB), has = CTX['geo'][('k2sos', s, u)]
        codeA = E[:, cA] @ wA if len(cA) else np.zeros(len(E), dtype=np.int64)
        codeB = E[:, cB] @ wB if len(cB) else np.zeros(len(E), dtype=np.int64)
        sg = sig[codeA]
        sel = has[sg]
        uq, cnt = grouped((sg[sel] << 24) | (idx[codeA[sel]] << 12) | idx[codeB[sel]], sign[sel])
        acc = {}
        for k, n_ in zip(uq, cnt):
            den, G = blocks[k >> 24]
            acc[den] = acc.get(den, 0) + n_ * G[(k >> 12) & 4095, k & 4095]
        for den, v in acc.items():
            val += Fraction(int(v), den * nfact)
    return canon, aut, ntri, val


def main(path, nproc=1):
    cert = json.load(open(path))
    N = cert['N']
    graphs = [tuple(a) for a in cert['graphs']]
    prepare(cert)
    c = CTX['c']
    print('indep_k3: N = %d, c = %s, %d graphs; blocks: %d sos, %d k3sos, %d k2sos' % (
        N, c, len(graphs), len(cert['sos']), len(cert['k3sos']), len(cert['k2sos'])), flush=True)
    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(nproc) as pool:
            res = pool.map(check_one, graphs, chunksize=16)
    else:
        res = [check_one(a) for a in graphs]
    canons = [r[0] for r in res]
    assert len(set(canons)) == len(canons), 'two isomorphic graphs in the list'
    total = 0
    for r in res:
        assert factorial(N) % r[1] == 0
        total += factorial(N) // r[1]
    assert total == 2 ** comb(N, 2), 'graph list is not complete'
    print('graph list: %d pairwise non-isomorphic graphs, orbit sizes add up to 2^%d -> complete' % (len(graphs), comb(N, 2)))
    eps = None
    nzero = 0
    for canon, aut, ntri, val in res:
        if ntri == 0:
            assert val <= 0, 'a triangle-free graph has positive value'
            nzero += (val == 0)
        else:
            e = -val * comb(N, 3) / ntri
            eps = e if eps is None or e < eps else eps
    assert eps is not None and eps > 0, 'eps is not positive'
    print('triangle-free graphs: all values <= 0 (%d exactly 0)' % nzero)
    print('eps = %s' % eps)
    print('    ~ %s' % format(eps.numerator / eps.denominator, '.6e'))
    if 'eps' in cert:
        print('eps stored in the certificate file %s the recomputed value' % (
            'EQUALS' if Fraction(cert['eps'][0], cert['eps'][1]) == eps else 'DIFFERS FROM'))
    print('INDEPENDENT CHECK PASSED: c = %s = %s' % (c, format(c.numerator / c.denominator, '.8f')))
    return eps


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
