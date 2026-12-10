#!/usr/bin/env python3
"""
referee_check.py -- referee's own exact checker for "erdos1033-k3-v1" certificates.

Written from the definitions of PROOF.md sections 1-2 only.  Exact integer / Fraction arithmetic,
Python standard library only, no floating point number in any decision.

Organisation (deliberately different from "enumerate all N! orderings"):
  * the list of all N-vertex graphs up to isomorphism is GENERATED here (vertex augmentation from 1 vertex,
    canonical form = minimum lexicographic code over all orderings compatible with the colour-refinement cells),
    and proved complete by the orbit count  sum N!/|Aut| = 2^C(N,2);  the list in the certificate is only compared.
  * val_c(H) is computed by summing over injective root tuples theta (depth first, pruned to the types that occur)
    and over SUBSETS A, B of the remaining vertices, with the multiplicities u!*u! (orderings of A and of B),
    (N-4)! (K3 linear), (N-2)! (K2 linear).  It is returned as an affine function  c*P(H) + R(H)  of c.
  * mode "literal" recomputes val_c(H) for a few graphs by brute force over all N! orderings with separately
    written slow routines (flag index by direct minimisation, graph class by minimum over all orderings).

Usage:
  python3 referee_check.py check   CERT.json [nproc]     full check, writes results_N<N>.json next to this file
  python3 referee_check.py literal CERT.json k [seed]    brute-force cross-check on k graphs (+ special ones)
"""
import sys, os, json, itertools, time, random
from fractions import Fraction
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------------------------------------------
# codes
# ----------------------------------------------------------------------------------------------------------------
def lexidx(m):
    """index of the pair (a,b), a<b, in lexicographic order: (0,1),(0,2),...,(0,m-1),(1,2),..."""
    d = {}
    n = 0
    for a in range(m):
        for b in range(a + 1, m):
            d[(a, b)] = n
            n += 1
    return d


_LI = {}


def LI(m):
    if m not in _LI:
        _LI[m] = lexidx(m)
    return _LI[m]


def code_of_adj(adj, m):
    li = LI(m)
    c = 0
    for (a, b), n in li.items():
        if adj[a] >> b & 1:
            c |= 1 << n
    return c


def adj_of_code(code, m):
    li = LI(m)
    adj = [0] * m
    for (a, b), n in li.items():
        if code >> n & 1:
            adj[a] |= 1 << b
            adj[b] |= 1 << a
    return adj


# ----------------------------------------------------------------------------------------------------------------
# canonical form of a graph (own method): colour refinement + minimum code over cell-compatible orderings.
# returns (canonical code, |Aut|).
# ----------------------------------------------------------------------------------------------------------------
def refine(adj, n):
    col = [bin(adj[v]).count('1') for v in range(n)]
    ncls = len(set(col))
    while True:
        keys = [(col[v], tuple(sorted(col[w] for w in range(n) if adj[v] >> w & 1))) for v in range(n)]
        uniq = sorted(set(keys))
        rank = {k: i for i, k in enumerate(uniq)}
        col = [rank[k] for k in keys]
        if len(uniq) == ncls:
            return col
        ncls = len(uniq)


def canon(adj, n):
    li = LI(n)
    col = refine(adj, n)
    need = sorted(col)
    best = [None, 0]
    p = [0] * n
    used = [False] * n

    def rec(b, code):
        if b == n:
            if best[0] is None or code < best[0]:
                best[0] = code
                best[1] = 1
            elif code == best[0]:
                best[1] += 1
            return
        nb = need[b]
        for v in range(n):
            if not used[v] and col[v] == nb:
                c2 = code
                av = adj[v]
                for a in range(b):
                    if av >> p[a] & 1:
                        c2 |= 1 << li[(a, b)]
                used[v] = True
                p[b] = v
                rec(b + 1, c2)
                used[v] = False

    rec(0, 0)
    return best[0], best[1]


def _augment(args):
    code, n = args
    adj = adj_of_code(code, n - 1)
    out = {}
    for S in range(1 << (n - 1)):
        adj2 = [adj[v] | ((S >> v & 1) << (n - 1)) for v in range(n - 1)] + [S]
        cc, aut = canon(adj2, n)
        out[cc] = aut
    return out


def all_graphs(nmax, nproc=1):
    """dict n -> {canonical code: |Aut|} for n = 1..nmax, each level proved complete by the orbit count."""
    cache = os.path.join(HERE, 'own_graphs_upto%d.json' % nmax)
    classes = None
    if os.path.exists(cache):
        raw = json.load(open(cache))
        classes = {int(n): {int(k): v for k, v in d.items()} for n, d in raw.items()}
    else:
        classes = {1: {0: 1}}
        pool = None
        if nproc > 1:
            import multiprocessing as mp
            pool = mp.get_context('fork').Pool(nproc)
        for n in range(2, nmax + 1):
            cur = {}
            jobs = [(code, n) for code in sorted(classes[n - 1])]
            res = pool.imap_unordered(_augment, jobs, chunksize=8) if pool else map(_augment, jobs)
            for out in res:
                for cc, aut in out.items():
                    assert cur.get(cc, aut) == aut
                    cur[cc] = aut
            classes[n] = cur
        if pool:
            pool.close()
        json.dump({n: {str(k): v for k, v in d.items()} for n, d in classes.items()}, open(cache, 'w'))
    for n in range(1, nmax + 1):
        tot = 0
        for a in classes[n].values():
            assert factorial(n) % a == 0
            tot += factorial(n) // a
        assert tot == 2 ** comb(n, 2), 'own graph list incomplete at n=%d' % n
    return classes


# ----------------------------------------------------------------------------------------------------------------
# flags: index of the sigma-flag with u unlabelled vertices given by a key
#   key = rows[0] | rows[1]<<s | ... | rows[u-1]<<(s(u-1)) | g << (s*u)
#   rows[i] = adjacency of the i-th unlabelled vertex to the labels (bit a = adjacent to label a)
#   g = adjacency among the unlabelled vertices, bit t for the t-th pair (i<j) in lexicographic order
# canonical flag = minimum lexicographic code over the u! orders of the unlabelled vertices; flags of sigma are
# numbered by increasing canonical code.
# ----------------------------------------------------------------------------------------------------------------
_FK = {}


def flag_index(s, u, sigma):
    key = (s, u, sigma)
    if key in _FK:
        return _FK[key]
    m = s + u
    lim, lis = LI(m), LI(s)
    base = 0
    for (a, b), n in lis.items():
        if sigma >> n & 1:
            base |= 1 << lim[(a, b)]
    R = [[sum(1 << lim[(a, s + k)] for a in range(s) if r >> a & 1) for r in range(1 << s)] for k in range(u)]
    upairs = [(i, j) for i in range(u) for j in range(i + 1, u)]
    upos = {pr: t for t, pr in enumerate(upairs)}
    perms = list(itertools.permutations(range(u)))
    I = []
    for p in perms:
        tab = []
        for g in range(1 << len(upairs)):
            cde = 0
            for i in range(u):
                for j in range(i + 1, u):
                    x, y = p[i], p[j]
                    if x > y:
                        x, y = y, x
                    if g >> upos[(x, y)] & 1:
                        cde |= 1 << lim[(s + i, s + j)]
            tab.append(cde)
        I.append(tab)
    nrow = 1 << s
    key2canon = {}
    for g in range(1 << len(upairs)):
        Ig = [I[q][g] for q in range(len(perms))]
        for rows in itertools.product(range(nrow), repeat=u):
            best = None
            for q, p in enumerate(perms):
                cde = Ig[q]
                for i in range(u):
                    cde += R[i][rows[p[i]]]
                if best is None or cde < best:
                    best = cde
            k = g << (s * u)
            for i in range(u):
                k |= rows[i] << (s * i)
            key2canon[k] = base + best
    canons = sorted(set(key2canon.values()))
    rank = {cde: i for i, cde in enumerate(canons)}
    res = ({k: rank[cde] for k, cde in key2canon.items()}, len(canons))
    _FK[key] = res
    return res


def lex_to_colex(sigma, s):
    out = 0
    for (a, b), n in LI(s).items():
        if sigma >> n & 1:
            out |= 1 << (b * (b - 1) // 2 + a)
    return out


def is_int(x):
    return type(x) is int


def gram(L):
    rows = len(L)
    G = [[0] * rows for _ in range(rows)]
    for i in range(rows):
        Li = L[i]
        Gi = G[i]
        for j in range(i + 1):
            Lj = L[j]
            v = 0
            for x, y in zip(Li, Lj):
                v += x * y
            Gi[j] = v
            G[j][i] = v
    return G


CT = {}


def prepare(cert, verbose=True):
    assert cert.get('format') == 'erdos1033-k3-v1'
    N = cert['N']
    assert is_int(N) and N >= 5
    cn, cd = cert['c']
    assert is_int(cn) and is_int(cd) and cd > 0 and cn > 0
    c = Fraction(cn, cd)
    t0 = time.time()

    def load_block(blk, need):
        s, u, sigma, den, L = blk['s'], blk['u'], blk['sigma'], blk['den'], blk['L']
        assert is_int(s) and is_int(u) and s >= 0 and u >= 1 and s + 2 * u == need, 'size relation'
        assert is_int(sigma) and 0 <= sigma < (1 << comb(s, 2))
        assert is_int(den) and den > 0
        fk, nfl = flag_index(s, u, sigma)
        assert isinstance(L, list) and len(L) == nfl, 'L must have one row per flag (%d vs %d)' % (len(L), nfl)
        w = len(L[0])
        assert w >= 1
        for row in L:
            assert isinstance(row, list) and len(row) == w
            for x in row:
                assert is_int(x)
        return s, u, sigma, den, gram(L), fk

    SOS, K3S, K2S = {}, {}, {}
    sos_den, k3_den, k2_den = [], [], []
    prefixes = {}                                   # depth -> set of allowed colex prefix codes
    maxs = 0

    def add_prefix(s, sigma):
        cx = lex_to_colex(sigma, s)
        for j in range(s + 1):
            prefixes.setdefault(j, set()).add(cx & ((1 << (j * (j - 1) // 2)) - 1))
        return cx

    for blk in cert['sos']:
        s, u, sigma, den, G, fk = load_block(blk, N)
        cx = add_prefix(s, sigma)
        SOS.setdefault(s, {}).setdefault(cx, []).append((len(sos_den), G))
        sos_den.append((den, u))
        maxs = max(maxs, s)
    for blk in cert['k3sos']:
        s, u, sigma, den, G, fk = load_block(blk, N - 1)
        tri = blk['tri']
        assert isinstance(tri, list) and len(tri) == 3 and all(is_int(t) and 0 <= t < s for t in tri)
        assert len(set(tri)) == 3
        lis = LI(s)
        for a, b in itertools.combinations(sorted(tri), 2):
            assert sigma >> lis[(a, b)] & 1, 'tri is not a triangle of sigma'
        cx = add_prefix(s, sigma)
        K3S.setdefault(s, {}).setdefault(cx, []).append((len(k3_den), G, sum(1 << t for t in tri)))
        k3_den.append((den, u))
        maxs = max(maxs, s)
    for blk in cert['k2sos']:
        s, u, sigma, den, G, fk = load_block(blk, N - 2)
        cx = add_prefix(s, sigma)
        K2S.setdefault(s, {}).setdefault(cx, []).append((len(k2_den), G))
        k2_den.append((den, u))
        maxs = max(maxs, s)
    # the flag-index dictionaries per (s, colex sigma)
    FKS = {}
    for fam, need in (('sos', N), ('k3sos', N - 1), ('k2sos', N - 2)):
        for blk in cert[fam]:
            s, u, sigma = blk['s'], blk['u'], blk['sigma']
            FKS[(s, u, lex_to_colex(sigma, s))] = flag_index(s, u, sigma)[0]
            # one u per s inside a family and across families?  (s+2u = N, N-1, N-2 have different parities of s,
            # so a given s belongs to at most ... check explicitly)
    us = {}
    for fam, need in (('sos', N), ('k3sos', N - 1), ('k2sos', N - 2)):
        for blk in cert[fam]:
            us.setdefault(blk['s'], set()).add((fam, blk['u']))
    # K3 linear
    lin = cert['k3lin']
    assert is_int(lin['den']) and lin['den'] > 0
    assert N - 4 >= 1
    fk3, nfl3 = flag_index(3, N - 4, 7)
    assert isinstance(lin['lam'], list) and len(lin['lam']) == nfl3, 'lam must have one entry per K3-flag'
    for x in lin['lam']:
        assert is_int(x) and x >= 0
    # K2 linear
    m = N - 2
    alpha = {}
    k2g = cert['k2lin']['graphs']
    k2a = cert['k2lin']['alpha']
    assert len(k2g) == len(k2a)
    seen = set()
    for adj, al in zip(k2g, k2a):
        assert isinstance(adj, list) and len(adj) == m
        for a in range(m):
            assert is_int(adj[a]) and 0 <= adj[a] < (1 << m) and not adj[a] >> a & 1
            for b in range(m):
                assert (adj[a] >> b & 1) == (adj[b] >> a & 1)
        num, den = al
        assert is_int(num) and is_int(den) and den > 0 and num >= 0
        cc, _ = canon(adj, m)
        assert cc not in seen, 'two isomorphic graphs in the K2-linear list'
        seen.add(cc)
        alpha[cc] = alpha.get(cc, Fraction(0)) + Fraction(num, den)
    CT.clear()
    CT.update(N=N, c=c, SOS=SOS, K3S=K3S, K2S=K2S, sos_den=sos_den, k3_den=k3_den, k2_den=k2_den, prefixes=prefixes,
              maxs=maxs, FKS=FKS, fk3=fk3, lam=lin['lam'], lamden=lin['den'], alpha=alpha, canon_memo={})
    if verbose:
        print('prepared: N=%d c=%s; %d sos, %d k3sos, %d k2sos blocks; %d K3-flags; %d K2-linear graphs  (%.1fs)' % (
            N, c, len(sos_den), len(k3_den), len(k2_den), nfl3, len(alpha), time.time() - t0), flush=True)


_SUBS = {}


def subsets(n, u):
    """all (A, B): A a u-subset of range(n) (index tuples), B its complement; requires n == 2u."""
    if (n, u) not in _SUBS:
        assert n == 2 * u
        out = []
        for A in itertools.combinations(range(n), u):
            B = tuple(i for i in range(n) if i not in A)
            out.append((A, B))
        _SUBS[(n, u)] = out
    return _SUBS[(n, u)]


def evaluate(adj):
    """val_c(H) = c*P + R for the graph with adjacency bitmasks adj; returns (P, R, #triangles)."""
    N = CT['N']
    SOS, K3S, K2S = CT['SOS'], CT['K3S'], CT['K2S']
    FKS = CT['FKS']
    prefixes = CT['prefixes']
    maxs = CT['maxs']
    nfact = factorial(N)
    sos_acc = [0] * len(CT['sos_den'])
    k3_acc0 = [0] * len(CT['k3_den'])
    k3_acc1 = [0] * len(CT['k3_den'])
    k2_acc = [0] * len(CT['k2_den'])
    A = [[adj[i] >> j & 1 for j in range(N)] for i in range(N)]
    for i in range(N):
        assert A[i][i] == 0
        for j in range(N):
            assert A[i][j] == A[j][i]

    def fkey(vs, rows, s):
        k = 0
        sh = 0
        for v in vs:
            k |= rows[v] << sh
            sh += s
        for i in range(len(vs)):
            Ai = A[vs[i]]
            for j in range(i + 1, len(vs)):
                if Ai[vs[j]]:
                    k |= 1 << sh
                sh += 1
        return k

    def pairsum_list(pool, rows, s, u, fk):
        """list of (flag(theta,A), flag(theta,B)) over all u-subsets A of pool, B = pool minus A"""
        out = []
        for IA, IB in subsets(len(pool), u):
            fa = fk[fkey([pool[i] for i in IA], rows, s)]
            fb = fk[fkey([pool[i] for i in IB], rows, s)]
            out.append((fa, fb))
        return out

    def process(theta, cx):
        s = len(theta)
        b1, b2, b3 = SOS.get(s, {}).get(cx), K3S.get(s, {}).get(cx), K2S.get(s, {}).get(cx)
        if b1 is None and b2 is None and b3 is None:
            return
        rest = [v for v in range(N) if v not in theta]
        rows = [0] * N
        for v in rest:
            Av = A[v]
            r = 0
            for a in range(s):
                if Av[theta[a]]:
                    r |= 1 << a
            rows[v] = r
        if b1 is not None:
            u = (N - s) // 2
            fk = FKS[(s, u, cx)]
            prs = pairsum_list(rest, rows, s, u, fk)
            for bid, G in b1:
                t = 0
                for fa, fb in prs:
                    t += G[fa][fb]
                sos_acc[bid] += t
        if b2 is not None:
            u = (N - 1 - s) // 2
            fk = FKS[(s, u, cx)]
            for w in rest:
                pool = [v for v in rest if v != w]
                prs = pairsum_list(pool, rows, s, u, fk)
                rw = rows[w]
                for bid, G, trimask in b2:
                    t = 0
                    for fa, fb in prs:
                        t += G[fa][fb]
                    k = bin(rw & trimask).count('1')
                    k3_acc0[bid] += t
                    k3_acc1[bid] += t * k
        if b3 is not None:
            u = (N - 2 - s) // 2
            fk = FKS[(s, u, cx)]
            for x in rest:
                for y in rest:
                    if x == y:
                        continue
                    sign = 1 if A[x][y] else -1
                    pool = [v for v in rest if v != x and v != y]
                    prs = pairsum_list(pool, rows, s, u, fk)
                    for bid, G in b3:
                        t = 0
                        for fa, fb in prs:
                            t += G[fa][fb]
                        k2_acc[bid] += sign * t

    def rec(theta, cx):
        d = len(theta)
        process(theta, cx)
        if d == maxs:
            return
        allowed = prefixes.get(d + 1)
        if not allowed:
            return
        sh = d * (d - 1) // 2
        for v in range(N):
            if v in theta:
                continue
            Av = A[v]
            r = 0
            for a in range(d):
                if Av[theta[a]]:
                    r |= 1 << a
            c2 = cx | (r << sh)
            if c2 in allowed:
                theta.append(v)
                rec(theta, c2)
                theta.pop()

    rec([], 0)

    P = Fraction(0)
    R = Fraction(0)
    acc = {}
    for bid, (den, u) in enumerate(CT['sos_den']):
        if sos_acc[bid]:
            acc[den] = acc.get(den, 0) + sos_acc[bid] * factorial(u) ** 2
    for bid, (den, u) in enumerate(CT['k2_den']):
        if k2_acc[bid]:
            acc[den] = acc.get(den, 0) + k2_acc[bid] * factorial(u) ** 2
    for den, v in acc.items():
        R += Fraction(v, den * nfact)
    acc0, acc1 = {}, {}
    for bid, (den, u) in enumerate(CT['k3_den']):
        if k3_acc0[bid] or k3_acc1[bid]:
            acc0[den] = acc0.get(den, 0) + k3_acc0[bid] * factorial(u) ** 2
            acc1[den] = acc1.get(den, 0) + k3_acc1[bid] * factorial(u) ** 2
    for den in acc0:
        P += Fraction(acc0[den], den * nfact)
        R -= Fraction(acc1[den], den * nfact)
    # K3 linear: ordered triangles (a,b,cc), last vertex w, the other N-4 vertices unlabelled
    fk3, lam = CT['fk3'], CT['lam']
    la = lb = 0
    ntri_ordered = 0
    rows = [0] * N
    for a in range(N):
        for b in range(N):
            if not A[a][b]:
                continue
            for cc in range(N):
                if not (A[a][cc] and A[b][cc]):
                    continue
                ntri_ordered += 1
                rest = [v for v in range(N) if v != a and v != b and v != cc]
                for v in rest:
                    rows[v] = A[v][a] | A[v][b] << 1 | A[v][cc] << 2
                for w in rest:
                    U = [v for v in rest if v != w]
                    f = fk3[fkey(U, rows, 3)]
                    k = bin(rows[w]).count('1')
                    la += lam[f]
                    lb += lam[f] * k
    mult = factorial(N - 4)
    P += Fraction(la * mult, CT['lamden'] * nfact)
    R -= Fraction(lb * mult, CT['lamden'] * nfact)
    assert ntri_ordered % 6 == 0
    T = ntri_ordered // 6
    # K2 linear: ordered pairs (x,y) in the last two positions, class of H - x - y
    alpha = CT['alpha']
    memo = CT['canon_memo']
    m = N - 2
    k2 = Fraction(0)
    for x in range(N):
        for y in range(N):
            if x == y:
                continue
            keep = [v for v in range(N) if v != x and v != y]
            sub = [0] * m
            for i in range(m):
                Ai = A[keep[i]]
                r = 0
                for j in range(m):
                    if Ai[keep[j]]:
                        r |= 1 << j
                sub[i] = r
            raw = code_of_adj(sub, m)
            if raw not in memo:
                memo[raw] = canon(sub, m)[0]
            al = alpha.get(memo[raw])
            if al is not None:
                k2 += al if A[x][y] else -al
    R += k2 * factorial(N - 2) / nfact
    return P, R, T


def _work(code):
    N = CT['N']
    P, R, T = evaluate(adj_of_code(code, N))
    return code, (P.numerator, P.denominator), (R.numerator, R.denominator), T


def run_check(path, nproc):
    t0 = time.time()
    cert = json.load(open(path))
    N = cert['N']
    classes = all_graphs(N, nproc)
    own = classes[N]
    print('own enumeration: %d graphs on %d vertices up to isomorphism; orbit sizes add up to 2^%d  (%.1fs)' % (
        len(own), N, comb(N, 2), time.time() - t0), flush=True)
    # compare with the list in the file (not used for the check)
    file_codes = set()
    dup = 0
    for adj in cert['graphs']:
        assert len(adj) == N
        cc, _ = canon(list(adj), N)
        if cc in file_codes:
            dup += 1
        file_codes.add(cc)
    print('graph list of the file: %d entries, %d duplicates up to isomorphism, %s my own list' % (
        len(cert['graphs']), dup, 'EQUALS' if file_codes == set(own) else 'DIFFERS FROM'), flush=True)
    prepare(cert)
    c = CT['c']
    codes = sorted(own)
    t1 = time.time()
    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(nproc) as pool:
            res = []
            for i, r in enumerate(pool.imap(_work, codes, chunksize=16)):
                res.append(r)
                if (i + 1) % 2000 == 0:
                    print('  %d / %d graphs  (%.0fs)' % (i + 1, len(codes), time.time() - t1), flush=True)
    else:
        res = [_work(cd) for cd in codes]
    print('evaluated val_c on %d graphs in %.1fs' % (len(res), time.time() - t1), flush=True)
    out = {'N': N, 'c': [c.numerator, c.denominator], 'graphs': []}
    eps = None
    arg = None
    nfree = nzero = 0
    worst_free = None
    bad = []
    for code, Pn, Rn, T in res:
        P, R = Fraction(*Pn), Fraction(*Rn)
        val = c * P + R
        out['graphs'].append({'code': code, 'P': list(Pn), 'R': list(Rn), 'T': T})
        if T == 0:
            nfree += 1
            assert P == 0
            if val > 0:
                bad.append((code, val))
            if val == 0:
                nzero += 1
            if worst_free is None or val > worst_free:
                worst_free = val
        else:
            e = -val * comb(N, 3) / T
            if eps is None or e < eps:
                eps, arg = e, code
    json.dump(out, open(os.path.join(HERE, 'results_N%d.json' % N), 'w'))
    print('triangle-free graphs: %d, max val = %s, exactly zero: %d, violations: %d' % (nfree, worst_free, nzero, len(bad)))
    print('eps = min over graphs with a triangle of -val*C(N,3)/T = %s' % eps)
    print('    ~ %.6e   attained at code %d  adj %s' % (eps.numerator / eps.denominator, arg, adj_of_code(arg, N)))
    if 'eps' in cert:
        print('eps stored in the file: %s -> %s' % (Fraction(*cert['eps']), 'EQUAL' if Fraction(*cert['eps']) == eps else 'DIFFERENT'))
    ok = (not bad) and eps > 0
    print('RESULT: (*) %s for c = %s  (total %.1fs)' % ('HOLDS' if ok else 'FAILS', c, time.time() - t0))
    return ok


# ----------------------------------------------------------------------------------------------------------------
# literal mode: brute force over all N! orderings, separately written slow routines
# ----------------------------------------------------------------------------------------------------------------
def permute_code(code, order, m):
    """code of the tuple (v_order[0], ..., v_order[m-1]) given the code of (v_0..v_{m-1})"""
    li = LI(m)
    out = 0
    for (a, b), n in li.items():
        x, y = order[a], order[b]
        if x > y:
            x, y = y, x
        if code >> li[(x, y)] & 1:
            out |= 1 << n
    return out


_SLOWFLAGS = {}


def slow_flags(s, u, sigma):
    """sorted list of canonical codes of all sigma-flags with u unlabelled vertices (direct enumeration)"""
    key = (s, u, sigma)
    if key not in _SLOWFLAGS:
        m = s + u
        lim, lis = LI(m), LI(s)
        base = 0
        for (a, b), n in lis.items():
            if sigma >> n & 1:
                base |= 1 << lim[(a, b)]
        free = [n for (a, b), n in lim.items() if b >= s]
        orders = [list(range(s)) + list(p) for p in itertools.permutations(range(s, m))]
        can = set()
        for bits in range(1 << len(free)):
            code = base
            for t, n in enumerate(free):
                if bits >> t & 1:
                    code |= 1 << n
            if code in can:
                continue
            can.add(min(permute_code(code, o, m) for o in orders))
        lst = sorted(can)
        _SLOWFLAGS[key] = ({cde: i for i, cde in enumerate(lst)}, [list(range(s)) + list(p) for p in itertools.permutations(range(s, m))], {})
    return _SLOWFLAGS[key]


def slow_flag_index(K, s, sigma, labels, unl):
    u = len(unl)
    m = s + u
    tup = list(labels) + list(unl)
    li = LI(m)
    code = 0
    for (a, b), n in li.items():
        if K[tup[a]][tup[b]]:
            code |= 1 << n
    rank, orders, memo = slow_flags(s, u, sigma)
    if code not in memo:
        memo[code] = rank[min(permute_code(code, o, m) for o in orders)]
    return memo[code]


_SLOWCANON = {}


def slow_class(K, verts):
    m = len(verts)
    li = LI(m)
    code = 0
    for (a, b), n in li.items():
        if K[verts[a]][verts[b]]:
            code |= 1 << n
    if (m, code) not in _SLOWCANON:
        _SLOWCANON[(m, code)] = min(permute_code(code, o, m) for o in itertools.permutations(range(m)))
    return _SLOWCANON[(m, code)]


def literal_val(adj, cert, c, grams):
    N = cert['N']
    tot = Fraction(0)
    lam, lamden = cert['k3lin']['lam'], cert['k3lin']['den']
    # alpha by slow class
    alpha = {}
    m = N - 2
    for g, (num, den) in zip(cert['k2lin']['graphs'], cert['k2lin']['alpha']):
        Kg = [[g[i] >> j & 1 for j in range(m)] for i in range(m)]
        cl = slow_class(Kg, list(range(m)))
        alpha[cl] = alpha.get(cl, Fraction(0)) + Fraction(num, den)
    by = {}
    for fam in ('sos', 'k3sos', 'k2sos'):
        for bi, blk in enumerate(cert[fam]):
            by.setdefault((fam, blk['s'], blk['sigma']), []).append((bi, blk))
    svals = {fam: sorted(set(blk['s'] for blk in cert[fam])) for fam in ('sos', 'k3sos', 'k2sos')}
    ntri = 0
    for pi in itertools.permutations(range(N)):
        K = [[adj[pi[a]] >> pi[b] & 1 for b in range(N)] for a in range(N)]
        last = N - 1
        for fam in ('sos', 'k3sos', 'k2sos'):
            for s in svals[fam]:
                lis = LI(s)
                sig = 0
                for (a, b), n in lis.items():
                    if K[a][b]:
                        sig |= 1 << n
                blks = by.get((fam, s, sig))
                if not blks:
                    continue
                u = blks[0][1]['u']
                fa = slow_flag_index(K, s, sig, range(s), range(s, s + u))
                fb = slow_flag_index(K, s, sig, range(s), range(s + u, s + 2 * u))
                for bi, blk in blks:
                    assert blk['u'] == u
                    q = Fraction(grams[fam][bi][fa][fb], blk['den'])
                    if fam == 'sos':
                        assert s + 2 * u == N
                        tot += q
                    elif fam == 'k3sos':
                        assert s + 2 * u == N - 1
                        kj = sum(K[last][t] for t in blk['tri'])
                        tot += q * (c - kj)
                    else:
                        assert s + 2 * u == N - 2
                        tot += q * (1 if K[N - 2][N - 1] else -1)
        if K[0][1] and K[0][2] and K[1][2]:
            ntri += 1
            f = slow_flag_index(K, 3, 7, range(3), range(3, N - 1))
            k = K[last][0] + K[last][1] + K[last][2]
            tot += Fraction(lam[f], lamden) * (c - k)
        cl = slow_class(K, list(range(N - 2)))
        if cl in alpha:
            tot += alpha[cl] * (1 if K[N - 2][N - 1] else -1)
    return tot / factorial(N), Fraction(ntri, factorial(N))


def run_literal(path, k, seed):
    cert = json.load(open(path))
    N = cert['N']
    c = Fraction(*cert['c'])
    prepare(cert)
    grams = {fam: [gram(blk['L']) for blk in cert[fam]] for fam in ('sos', 'k3sos', 'k2sos')}
    rng = random.Random(seed)
    tests = []
    # special graphs: complete bipartite, complete, empty, and random ones of mixed density
    for a in range(0, N // 2 + 1):
        adj = [0] * N
        for i in range(a):
            for j in range(a, N):
                adj[i] |= 1 << j
                adj[j] |= 1 << i
        tests.append(('K_%d,%d' % (a, N - a), adj))
    tests.append(('K_%d' % N, [((1 << N) - 1) ^ (1 << i) for i in range(N)]))
    for t in range(k):
        p = rng.choice([0.3, 0.5, 0.6, 0.7])
        adj = [0] * N
        for i in range(N):
            for j in range(i + 1, N):
                if rng.random() < p:
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
        tests.append(('random%d(p=%.1f)' % (t, p), adj))
    allok = True
    for name, adj in tests:
        t0 = time.time()
        P, R, T = evaluate(adj)
        fast = c * P + R
        slow, tdens = literal_val(adj, cert, c, grams)
        ok = (fast == slow) and tdens == Fraction(T, comb(N, 3))
        allok &= ok
        print('%-18s T=%-3d fast=%.6e literal=%.6e  %s  (%.1fs)' % (name, T, float(fast), float(slow),
              'EXACTLY EQUAL' if ok else 'MISMATCH', time.time() - t0), flush=True)
    print('LITERAL CROSS-CHECK:', 'all equal' if allok else 'MISMATCH FOUND')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'check':
        ok = run_check(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
        sys.exit(0 if ok else 1)
    elif mode == 'literal':
        run_literal(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
