#!/usr/bin/env python3
"""
indep_check.py -- second exact checker for version-2 flag certificates of Erdos problem 1033, written
independently of flag_build8.py (which produced the SDP data) and of verify_flag_cert_v2.py.

Usage:   python indep_check.py CERT.json [nproc]

It certifies the same quantity as verify_flag_cert.py / verify_flag_cert_v2.py (see the docstring of
verify_flag_cert.py for Theorem A and Lemma R):

   delta = max over all N-vertex graphs H of
       rho(H) - 1/2 + sum_sigma <Q_sigma, P_sigma(H)> + sum_F lam_F c_H(F) + sum_j <R_j, C_j(H)>

but organises the computation differently.  Every probability in the definition of P_sigma(H), c_H(F), C_j(H)
is a probability over a uniformly random ORDERING pi of the N vertices of H:
   * SOS block (s labelled, u unlabelled, s + 2u = N):  theta = pi[0..s-1], A = pi[s..s+u-1], B = pi[s+u..N-1];
   * linear multipliers:  theta = pi[0..2] (must be a triangle), R = pi[3..N-2], w = pi[N-1];
   * PSD multipliers:     theta = pi[0..N-4], w1 = pi[N-3], w2 = pi[N-2], w = pi[N-1].
(Each (theta, A, B) / (theta, R, w) / (theta, w1, w2, w) of the original definition corresponds to the same
number of orderings, so the probabilities agree.)  For every graph all N! orderings are enumerated with numpy;
identical (type, flag, flag, ...) outcomes are grouped and the grouped counts are combined with the certificate
numbers in exact integer / Fraction arithmetic.  No floating point is used anywhere.

Conventions shared with the certificate format (they define what the numbers in the file mean):
   * a graph on ordered vertices v_0..v_{m-1} has code = sum over pairs a<b (lexicographic) of [v_a ~ v_b] << index;
   * a flag with s labelled and u unlabelled vertices is represented by the minimum code over the u! orders of
     the unlabelled vertices; the flags of a type sigma are indexed by increasing canonical code;
   * Q = L L^T / 4^bits (hence PSD), lam_F = integer / 2^bits (checked >= 0), R = L L^T / 4^bits.

The graph list is checked to be complete and irredundant: canonical codes (minimum over all N! orderings) are
pairwise distinct and the orbit sizes N!/|Aut| add up to 2^C(N,2).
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
    """Tables over all raw codes of graphs on s+u ordered vertices (first s labelled):
       sig[c]  = code of the labelled part (type),
       idx[c]  = index of the flag among the flags of its type (increasing canonical code),
       size    = dict type code -> number of flags."""
    m = s + u
    pl = pairs(m)
    pos = {p: n for n, p in enumerate(pl)}
    npair = len(pl)
    codes = np.arange(1 << npair, dtype=np.int64)
    canon = None
    for pm in itertools.permutations(range(s, m)):
        order = list(range(s)) + list(pm)          # position a of the re-ordered flag holds old vertex order[a]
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
    reps = np.unique(canon)                         # canonical codes, increasing
    rsig = sig[reps]
    rank = np.full(len(codes), -1, dtype=np.int64)
    size = {}
    order = np.lexsort((reps, rsig))                # by type, then by canonical code
    reps_o, rsig_o = reps[order], rsig[order]
    start = 0
    for k in range(1, len(reps_o) + 1):
        if k == len(reps_o) or rsig_o[k] != rsig_o[start]:
            rank[reps_o[start:k]] = np.arange(k - start)
            size[int(rsig_o[start])] = k - start
            start = k
    idx = rank[canon]
    assert (idx >= 0).all()
    return sig, idx, size


def gram_obj(L):
    A = np.array(L, dtype=object)
    assert A.ndim == 2
    for row in L:
        for v in row:
            assert isinstance(v, int)
    return A.dot(A.T)


CTX = {}


def prepare(cert):
    N = cert['N']
    assert cert.get('version') == 2
    T = Fraction(cert['T'][0], cert['T'][1])
    bits = cert['bits']
    assert isinstance(bits, int) and bits >= 0 and T < Fraction(3, 2) and T > 0
    perms = np.array(list(itertools.permutations(range(N))), dtype=np.int64)
    pl = pairs(N)
    pos = {p: n for n, p in enumerate(pl)}
    pa = np.array([a for a, b in pl]); pb = np.array([b for a, b in pl])
    PA = perms[:, pa]; PBm = perms[:, pb]

    def cols_w(positions):
        """columns of the pair-bit matrix and weights giving the code of the graph on the given positions."""
        m = len(positions)
        assert list(positions) == sorted(positions)
        cols = [pos[(positions[a], positions[b])] for a in range(m) for b in range(a + 1, m)]
        w = np.array([1 << n for n in range(len(cols))], dtype=np.int64)
        return np.array(cols), w

    tables = {}

    def tab(s, u):
        if (s, u) not in tables:
            tables[(s, u)] = flag_tables(s, u)
        return tables[(s, u)]

    # SOS blocks
    std = {}
    for blk in cert['std']:
        level, s, u, sigma, L = blk['level'], blk['s'], blk['u'], blk['sigma'], blk['L']
        assert level == N and s + 2 * u == N and u >= 1 and s >= 0
        sig, idx, size = tab(s, u)
        assert sigma in size and len(L) == size[sigma], 'wrong number of flags in an SOS block'
        fam = std.setdefault((s, u), {})
        assert sigma not in fam
        fam[sigma] = gram_obj(L)
    std_cols = {}
    std_has = {}       # boolean table: is this labelled type code one of the certificate's types?
    for (s, u) in std:
        std_cols[(s, u)] = (cols_w(list(range(s + u))), cols_w(list(range(s)) + list(range(s + u, s + 2 * u))))
        has = np.zeros(1 << (s * (s - 1) // 2), dtype=bool)
        has[list(std[(s, u)].keys())] = True
        std_has[(s, u)] = has
    # linear multipliers
    lam = cert['lin']
    for v in lam:
        assert isinstance(v, int) and v >= 0
    sig, idx, size = tab(3, N - 4)
    assert len(lam) == size[7]
    lin_cols = cols_w(list(range(N - 1)))
    lin_k = [pos[(t, N - 1)] for t in range(3)]
    # PSD multipliers
    sp = N - 3
    psd = {}
    tab(sp, 1)
    for blk in cert['psd']:
        s, sigma, tri, L = blk['s'], blk['sigma'], blk['tri'], blk['L']
        assert s == sp and len(tri) == 3 and len(set(tri)) == 3 and all(isinstance(t, int) and 0 <= t < sp for t in tri)
        spl = pairs(sp)
        for a, b in itertools.combinations(sorted(tri), 2):
            assert (sigma >> spl.index((a, b))) & 1, 'tri is not a triangle of the type'
        sig, idx, size = tab(sp, 1)
        assert sigma in size and len(L) == size[sigma]
        mask = sum(1 << t for t in tri)
        psd.setdefault(sigma, []).append((mask, gram_obj(L)))
    psd_cols = (cols_w(list(range(sp)) + [sp]), cols_w(list(range(sp)) + [sp + 1]))
    psd_m = [pos[(t, N - 1)] for t in range(sp)]
    psd_has = np.zeros(1 << (sp * (sp - 1) // 2), dtype=bool)
    if psd:
        psd_has[list(psd.keys())] = True
    CTX.update(N=N, T=T, bits=bits, PA=PA, PB=PBm, tables=tables, std=std, std_cols=std_cols, lam=lam,
               lin_cols=lin_cols, lin_k=lin_k, psd=psd, psd_cols=psd_cols, psd_m=psd_m, sp=sp,
               std_has=std_has, psd_has=psd_has,
               allw=np.array([1 << n for n in range(len(pl))], dtype=np.int64))


def check_one(adj):
    """returns (canonical code, |Aut|, exact value of (*)) for one graph given as tuple of neighbour bitmasks."""
    N, T, bits = CTX['N'], CTX['T'], CTX['bits']
    assert len(adj) == N
    A = np.zeros((N, N), dtype=np.int64)
    for i in range(N):
        assert isinstance(adj[i], int) and 0 <= adj[i] < (1 << N) and not (adj[i] >> i) & 1
        for j in range(N):
            A[i, j] = (adj[i] >> j) & 1
    assert (A == A.T).all()
    E = A[CTX['PA'], CTX['PB']]                     # E[p, n] = 1 iff the n-th pair of positions is an edge under ordering p
    full = E @ CTX['allw']
    canon = int(full.min())
    ident = int(sum(int(A[a, b]) << n for n, (a, b) in enumerate(pairs(N))))
    aut = int((full == ident).sum())
    nfact = factorial(N)
    D1 = 1 << bits
    D2 = 1 << (2 * bits)
    e = int(A.sum()) // 2
    val = Fraction(e, comb(N, 2)) - Fraction(1, 2)
    # SOS blocks
    acc = 0
    for (s, u), fam in CTX['std'].items():
        sig, idx, size = CTX['tables'][(s, u)]
        (cA, wA), (cB, wB) = CTX['std_cols'][(s, u)]
        codeA = E[:, cA] @ wA
        codeB = E[:, cB] @ wB
        sg = sig[codeA]
        sel = CTX['std_has'][(s, u)][sg]            # orderings whose theta induces a type without a block contribute 0
        key = (sg[sel] << 24) | (idx[codeA[sel]] << 12) | idx[codeB[sel]]
        uq, cnt = np.unique(key, return_counts=True)
        for k, c in zip(uq.tolist(), cnt.tolist()):
            G = fam.get(k >> 24)
            if G is not None:
                acc += c * G[(k >> 12) & 4095, k & 4095]
    val += Fraction(acc, nfact * D2)
    # linear multipliers
    lam = CTX['lam']
    sig, idx, size = CTX['tables'][(3, N - 4)]
    c, w = CTX['lin_cols']
    code = E[:, c] @ w
    kk = E[:, CTX['lin_k'][0]] + E[:, CTX['lin_k'][1]] + E[:, CTX['lin_k'][2]]
    sel = sig[code] == 7
    key = idx[code][sel] * 4 + kk[sel]
    uq, cnt = np.unique(key, return_counts=True)
    accA = 0
    accB = 0
    for k, c_ in zip(uq.tolist(), cnt.tolist()):
        lf = lam[k >> 2]
        accA += c_ * lf
        accB += c_ * lf * (k & 3)
    val += (T * accA - accB) / (nfact * D1)
    # PSD multipliers
    sp = CTX['sp']
    sig, idx, size = CTX['tables'][(sp, 1)]
    (cA, wA), (cB, wB) = CTX['psd_cols']
    codeA = E[:, cA] @ wA
    codeB = E[:, cB] @ wB
    m = np.zeros(len(E), dtype=np.int64)
    for t, col in enumerate(CTX['psd_m']):
        m |= E[:, col] << t
    sg = sig[codeA]
    sel = CTX['psd_has'][sg]
    key = (sg[sel] << 24) | (idx[codeA[sel]] << 16) | (idx[codeB[sel]] << 8) | m[sel]
    uq, cnt = np.unique(key, return_counts=True)
    accA = 0
    accB = 0
    for k, c_ in zip(uq.tolist(), cnt.tolist()):
        lst = CTX['psd'].get(k >> 24)
        if lst is None:
            continue
        a = (k >> 16) & 255
        b = (k >> 8) & 255
        mm = k & 255
        for mask, G in lst:
            g = c_ * G[a, b]
            accA += g
            accB += g * bin(mm & mask).count('1')
    val += (T * accA - accB) / (nfact * D2)
    return canon, aut, val


def main(path, nproc=1):
    cert = json.load(open(path))
    N = cert['N']
    graphs = [tuple(a) for a in cert['graphs']]
    prepare(cert)
    T = CTX['T']
    print('indep_check: N = %d, T = %s, %d graphs, %d SOS blocks, %d PSD multiplier blocks' % (
        N, T, len(graphs), len(cert['std']), len(cert['psd'])), flush=True)
    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(nproc) as pool:
            res = pool.map(check_one, graphs, chunksize=16)
    else:
        res = [check_one(adj) for adj in graphs]
    canons = [r[0] for r in res]
    assert len(set(canons)) == len(canons), 'two isomorphic graphs in the list'
    total = 0
    for r in res:
        assert factorial(N) % r[1] == 0
        total += factorial(N) // r[1]
    assert total == 2 ** comb(N, 2), 'graph list is not complete'
    print('graph list: %d pairwise non-isomorphic graphs, orbit sizes add up to 2^%d -> complete' % (len(graphs), comb(N, 2)))
    vals = [r[2] for r in res]
    delta = max(vals)
    print('delta = max_H (*) = %s' % delta)
    print('      ~ %.6e   (attained by graph #%d)' % (float(delta), vals.index(delta)))
    room = 1 - 2 * T / 3
    assert delta < room
    bound = T if delta <= 0 else T * (1 - delta / room)
    b8 = Fraction(int(bound * 10 ** 8), 10 ** 8)
    print('INDEPENDENT CHECK PASSED:  liminf h(n)/n >= T(1 - delta/(1-2T/3)) >= %.8f' % float(b8))
    if 'delta' in cert:
        print('delta stored in the certificate file %s the recomputed value' % (
            'EQUALS' if Fraction(cert['delta'][0], cert['delta'][1]) == delta else 'DIFFERS FROM'))
    return delta


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
