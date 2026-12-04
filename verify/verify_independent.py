#!/usr/bin/env python3
"""
verify_independent.py -- referee's independent exact checker for the Erdos-1033 flag certificates.

Written from the mathematical definitions only (the module docstring of the author's verify_flag_cert.py
and the JSON layout); no code of the author's verifiers was read or reused.
Standard library only, exact integer / Fraction arithmetic only.

Usage:  python3 verify_independent.py CERT.json [--nproc 8] [--timelimit 3600] [--dump VALUES.json]

What it does
  1. Regenerates ALL graphs on N vertices up to isomorphism (vertex-by-vertex extension + brute-force
     canonical form = minimum edge code over all N! relabellings) and proves the list complete by the
     orbit count  sum_H N!/|Aut(H)| = 2^C(N,2).  The certificate's own graph list is NOT used for the
     maximum; it is only compared afterwards.
  2. Rebuilds every matrix as Q = L L^T from the integer matrix L in the certificate (so PSD by
     construction), and in addition confirms PSD by an independent exact symmetric elimination.
     Checks lam_F >= 0, that every tri_j really is a triangle of sigma'_j, sizes of all blocks.
  3. For every graph H recomputes by brute-force enumeration, literally from the definitions,
        P_sigma(H)[a,b], c_H(F), C_j(H)[a,b]
     and the value   val(H) = rho(H) - 1/2 + sum <Q,P> + sum lam c + sum <R,C>.
  4. delta = max_H val(H), compared with the fraction claimed in the certificate; prints
     T (1 - delta/(1 - 2T/3)).

Data-format conventions (the only things taken from the JSON layout):
  * a graph code on an ordered tuple (v_0..v_{m-1}):  bit number idx(a,b) is set iff v_a ~ v_b, where the
    pairs a<b are numbered lexicographically (0,1),(0,2),...,(0,m-1),(1,2),...   (lowest bit = first pair)
  * "sigma" = that code for the s labelled vertices;
  * a flag (theta, A) with A an unordered u-set has canonical code = min over the u! orders of A of the
    code of the tuple (theta, A-in-that-order); the flags of a type are listed by increasing canonical code;
  * scaling: Q = L L^T / 2^(2*bits),  lam_F = lin_F / 2^bits,  R_j = L L^T / 2^(2*bits).
  (Any fixed convention gives a mathematically valid instance of Theorem A, because the theorem holds for
   arbitrary PSD Q, R and arbitrary lam >= 0; the convention only matters for reproducing the claimed
   number.)
"""
import sys, json, time, math, signal, argparse, os
from fractions import Fraction
from itertools import permutations, combinations
from multiprocessing import Pool


# ---------------------------------------------------------------------------------------------------
# basic graph encoding
# ---------------------------------------------------------------------------------------------------
def code_of_tuple(adj, vs):
    """edge code of the graph induced by adj on the ordered tuple vs (lexicographic pairs, low bit first)"""
    m = len(vs)
    c = 0
    idx = 0
    for a in range(m):
        ra = adj[vs[a]]
        for b in range(a + 1, m):
            if ra[vs[b]]:
                c |= 1 << idx
            idx += 1
    return c


def adj_from_code(code, m):
    adj = [[False] * m for _ in range(m)]
    idx = 0
    for a in range(m):
        for b in range(a + 1, m):
            if (code >> idx) & 1:
                adj[a][b] = adj[b][a] = True
            idx += 1
    return adj


def canon_graph(adj, m):
    """canonical code = minimum code over ALL m! orderings (brute force, a complete isomorphism invariant)"""
    return min(code_of_tuple(adj, p) for p in permutations(range(m)))


def _canon_job(args):
    code, m = args
    return canon_graph(adj_from_code(code, m), m)


def _aut_job(args):
    code, m = args
    adj = adj_from_code(code, m)
    return sum(1 for p in permutations(range(m)) if code_of_tuple(adj, p) == code)


def all_graphs(N, pool):
    """all graphs on N vertices up to isomorphism, as sorted canonical codes; completeness is proved."""
    cur = [0]  # the one graph on 1 vertex
    for m in range(1, N):
        cands = set()
        for code in cur:
            adj = adj_from_code(code, m)
            for nb in range(1 << m):  # neighbourhood of the new vertex m
                a2 = [row + [False] for row in adj] + [[False] * (m + 1)]
                for v in range(m):
                    if (nb >> v) & 1:
                        a2[v][m] = a2[m][v] = True
                cands.add(code_of_tuple(a2, tuple(range(m + 1))))
        cands = sorted(cands)
        canon = pool.map(_canon_job, [(c, m + 1) for c in cands], chunksize=64)
        cur = sorted(set(canon))
    # completeness proof: orbits of pairwise non-isomorphic graphs must fill all labelled graphs
    auts = pool.map(_aut_job, [(c, N) for c in cur], chunksize=16)
    total = 0
    for a in auts:
        assert math.factorial(N) % a == 0
        total += math.factorial(N) // a
    assert total == 2 ** (N * (N - 1) // 2), "graph list incomplete / redundant"
    return cur


# ---------------------------------------------------------------------------------------------------
# flags
# ---------------------------------------------------------------------------------------------------
def flag_code(adj, theta, A):
    """canonical code of the flag (theta labelled, A unlabelled set)"""
    theta = tuple(theta)
    return min(code_of_tuple(adj, theta + o) for o in permutations(A))


def flag_list(sigma, s, u):
    """sorted list of canonical codes of all flags with type sigma (on s labelled vertices) and u unlabelled"""
    m = s + u
    base = adj_from_code(sigma, s)
    free = [(a, b) for a in range(m) for b in range(a + 1, m) if b >= s]
    out = set()
    for mask in range(1 << len(free)):
        adj = [[False] * m for _ in range(m)]
        for a in range(s):
            for b in range(s):
                adj[a][b] = base[a][b]
        for i, (a, b) in enumerate(free):
            if (mask >> i) & 1:
                adj[a][b] = adj[b][a] = True
        out.add(flag_code(adj, range(s), range(s, m)))
    return sorted(out)


# ---------------------------------------------------------------------------------------------------
# exact linear algebra
# ---------------------------------------------------------------------------------------------------
def gram_rows(L):
    """Q = L L^T  (Q[a][b] = sum_k L[a][k] L[b][k]), exact integers"""
    n = len(L)
    return [[sum(x * y for x, y in zip(L[a], L[b])) for b in range(n)] for a in range(n)]


def is_psd_exact(M):
    """independent exact PSD test of a symmetric integer matrix by symmetric elimination:
       M is PSD  iff  (pivot > 0 and Schur complement PSD)  or  (pivot == 0, its row is 0, rest PSD)."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    for i in range(n):
        for j in range(n):
            if A[i][j] != A[j][i]:
                return False
    for k in range(n):
        d = A[k][k]
        if d < 0:
            return False
        if d == 0:
            if any(A[k][j] != 0 for j in range(k + 1, n)):
                return False
            continue
        for i in range(k + 1, n):
            if A[i][k] != 0:
                f = A[i][k] / d
                for j in range(k + 1, n):
                    A[i][j] -= f * A[k][j]
    return True


# ---------------------------------------------------------------------------------------------------
# certificate loading + structural checks
# ---------------------------------------------------------------------------------------------------
class Cert:
    pass


def load_cert(path, transpose=False, lin_bits_factor=1, verbose=True, psd_test=True):
    raw = json.load(open(path))
    allowed = {"version", "N", "T", "bits", "graphs", "std", "lin", "psd", "delta"}
    assert set(raw.keys()) <= allowed, "unexpected keys in certificate: %s" % (set(raw.keys()) - allowed)
    C = Cert()
    C.N = N = raw["N"]
    C.T = Fraction(raw["T"][0], raw["T"][1])
    C.bits = bits = raw["bits"]
    assert isinstance(N, int) and isinstance(bits, int) and bits >= 0
    assert 0 < C.T < Fraction(3, 2), "Lemma R needs T < 3/2"
    C.scale2 = 2 ** (2 * bits)
    C.claimed = Fraction(raw["delta"][0], raw["delta"][1])
    C.cert_graphs = raw["graphs"]
    log = []

    def intmat(L):
        n = len(L)
        assert n >= 1 and all(isinstance(r, list) and len(r) == n for r in L), "L not square"
        assert all(type(x) is int for r in L for x in r), "non-integer entry in L"
        return [list(r) for r in L]

    # --- sum-of-squares blocks
    C.std = []
    for bi, b in enumerate(raw["std"]):
        assert set(b.keys()) == {"level", "s", "u", "sigma", "L"}, b.keys()
        s, u, sigma, level = b["s"], b["u"], b["sigma"], b["level"]
        assert all(type(x) is int for x in (s, u, sigma, level))
        assert s >= 0 and u >= 1 and s + 2 * u == level and level <= N
        assert 0 <= sigma < 2 ** (s * (s - 1) // 2)
        L = intmat(b["L"])
        if transpose:
            L = [list(r) for r in zip(*L)]
        flags = flag_list(sigma, s, u)
        assert len(flags) == len(L), "block %d: %d flags but L is %d x %d" % (bi, len(flags), len(L), len(L))
        Q = gram_rows(L)
        assert (not psd_test) or is_psd_exact(Q), "std block %d not PSD ?!" % bi
        C.std.append(dict(s=s, u=u, sigma=sigma, Q=Q, fidx={c: i for i, c in enumerate(flags)}))
        log.append("  std[%d]: level=%d s=%d u=%d sigma=%d  flags=%d  Q=L*L^T rebuilt, exact PSD test passed, max|Q|/2^%d = %.4g"
                   % (bi, level, s, u, sigma, len(flags), 2 * bits, max(abs(x) for r in Q for x in r) / C.scale2))
    # --- linear multipliers on triangle-rooted flags
    lin = raw["lin"]
    assert all(type(x) is int and x >= 0 for x in lin), "negative or non-integer lam_F"
    tri_flags = flag_list(7, 3, N - 4)
    assert len(tri_flags) == len(lin), "lin has %d entries but there are %d triangle flags" % (len(lin), len(tri_flags))
    C.lam = [Fraction(x, 2 ** (bits * lin_bits_factor)) for x in lin]
    C.lin_fidx = {c: i for i, c in enumerate(tri_flags)}
    log.append("  lin: %d multipliers, all integers >= 0 (min %d, max %d; as reals %.4g .. %.4g)"
               % (len(lin), min(lin), max(lin), float(min(C.lam)), float(max(C.lam))))
    # --- PSD multipliers of the degree constraint
    C.psd = []
    for bi, b in enumerate(raw["psd"]):
        assert set(b.keys()) == {"s", "sigma", "tri", "L"}, b.keys()
        s, sigma, tri = b["s"], b["sigma"], b["tri"]
        assert s == N - 3, "psd block must have N-3 labelled vertices"
        assert 0 <= sigma < 2 ** (s * (s - 1) // 2)
        assert len(tri) == 3 and len(set(tri)) == 3 and all(type(t) is int and 0 <= t < s for t in tri)
        sadj = adj_from_code(sigma, s)
        assert sadj[tri[0]][tri[1]] and sadj[tri[0]][tri[2]] and sadj[tri[1]][tri[2]], \
            "psd block %d: tri is not a triangle of sigma'" % bi
        L = intmat(b["L"])
        if transpose:
            L = [list(r) for r in zip(*L)]
        flags = flag_list(sigma, s, 1)
        assert len(flags) == len(L) == 2 ** s
        R = gram_rows(L)
        assert (not psd_test) or is_psd_exact(R), "psd block %d not PSD ?!" % bi
        C.psd.append(dict(s=s, sigma=sigma, tri=tuple(tri), R=R, fidx={c: i for i, c in enumerate(flags)}))
        log.append("  psd[%d]: s=%d sigma'=%d tri=%s is a triangle of sigma'; R=L*L^T rebuilt, exact PSD test passed"
                   % (bi, s, sigma, tri))
    if verbose:
        print("\n".join(log))
    return C


# ---------------------------------------------------------------------------------------------------
# the value of one graph, literally from the definitions
# ---------------------------------------------------------------------------------------------------
_C = None


def _init(cert_args):
    global _C
    # workers rebuild Q = L L^T exactly the same way; the (slow) redundant elimination test is done once, in the parent
    _C = load_cert(*cert_args, verbose=False, psd_test=False)


def value_of_graph(hcode):
    C = _C
    N, T = C.N, C.T
    adj = adj_from_code(hcode, N)
    V = list(range(N))
    edges = sum(1 for a in range(N) for b in range(a + 1, N) if adj[a][b])
    rho = Fraction(edges, N * (N - 1) // 2)

    # (b)  sum_sigma <Q_sigma, P_sigma(H)>
    #      P[a,b] = Pr[theta injective [s]->V(H) induces sigma, (A,B) random ordered pair of disjoint
    #                  u-sets of the other vertices, flag(theta,A)=a, flag(theta,B)=b]
    term_std = Fraction(0)
    for blk in C.std:
        s, u, sigma, Q, fidx = blk["s"], blk["u"], blk["sigma"], blk["Q"], blk["fidx"]
        total = 0          # number of all (theta, A, B)
        acc = 0            # sum over (theta,A,B) with theta inducing sigma of Q[a][b]   (integer)
        for theta in permutations(V, s):
            good = (code_of_tuple(adj, theta) == sigma)
            rest = [v for v in V if v not in theta]
            fl = {}
            for A in combinations(rest, u):
                restA = [v for v in rest if v not in A]
                for B in combinations(restA, u):
                    total += 1
                    if good:
                        if A not in fl:
                            fl[A] = fidx[flag_code(adj, theta, A)]
                        if B not in fl:
                            fl[B] = fidx[flag_code(adj, theta, B)]
                        acc += Q[fl[A]][fl[B]]
        term_std += Fraction(acc, total * C.scale2)

    # (c)  sum_F lam_F c_H(F),  c_H(F) = E[ 1{theta:[3]->V(H) triangle, flag(theta,R)=F} (T-k) ]
    total = 0
    acc = Fraction(0)
    for theta in permutations(V, 3):
        tri = adj[theta[0]][theta[1]] and adj[theta[0]][theta[2]] and adj[theta[1]][theta[2]]
        rest = [v for v in V if v not in theta]
        for R in combinations(rest, N - 4):
            total += 1
            if tri:
                (w,) = [v for v in rest if v not in R]
                k = sum(1 for t in theta if adj[w][t])
                F = C.lin_fidx[flag_code(adj, theta, R)]
                acc += C.lam[F] * (T - k)
    term_lin = acc / total

    # (d)  sum_j <R_j, C_j(H)>,
    #      C_j[a,b] = E[ 1{theta:[N-3]->V(H) induces sigma'_j, flag(theta,w1)=a, flag(theta,w2)=b} (T-k) ]
    term_psd = Fraction(0)
    for blk in C.psd:
        s, sigma, tri, R, fidx = blk["s"], blk["sigma"], blk["tri"], blk["R"], blk["fidx"]
        total = 0
        acc = Fraction(0)
        for theta in permutations(V, s):
            good = (code_of_tuple(adj, theta) == sigma)
            rest = [v for v in V if v not in theta]
            for (w1, w2, w) in permutations(rest):
                total += 1
                if good:
                    a = fidx[flag_code(adj, theta, (w1,))]
                    b = fidx[flag_code(adj, theta, (w2,))]
                    k = sum(1 for i in tri if adj[w][theta[i]])
                    acc += R[a][b] * (T - k)
        term_psd += acc / (total * C.scale2)

    val = rho - Fraction(1, 2) + term_std + term_lin + term_psd
    return hcode, rho, term_std, term_lin, term_psd, val


def _on_timeout(signum, frame):
    sys.stderr.write("HARD TIME LIMIT REACHED -- aborting\n")
    os._exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--nproc", type=int, default=8)
    ap.add_argument("--timelimit", type=int, default=3600, help="hard wall-clock limit in seconds")
    ap.add_argument("--dump", default=None, help="write per-graph exact values to this JSON file")
    ap.add_argument("--transpose", action="store_true", help="alternative reading: Q = L^T L")
    ap.add_argument("--lin-bits-factor", type=int, default=1, help="lam_F = lin_F / 2^(factor*bits)")
    args = ap.parse_args()
    assert 1 <= args.nproc <= 8
    signal.signal(signal.SIGALRM, _on_timeout)
    signal.alarm(args.timelimit)
    t0 = time.time()

    print("certificate:", args.cert)
    cert_args = (args.cert, args.transpose, args.lin_bits_factor)
    C = load_cert(*cert_args)
    N, T = C.N, C.T
    print("N = %d, T = %s = %.6f, bits = %d   [structural checks done, %.1fs]" % (N, T, float(T), C.bits, time.time() - t0))

    with Pool(args.nproc, initializer=_init, initargs=(cert_args,)) as pool:
        graphs = all_graphs(N, pool)
        print("regenerated %d graphs on %d vertices; orbit count sum N!/|Aut| = 2^%d confirmed  [%.1fs]"
              % (len(graphs), N, N * (N - 1) // 2, time.time() - t0))
        expected = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346}
        assert len(graphs) == expected[N]
        # compare with the certificate's own list (not used for anything else)
        cg = []
        for rows in C.cert_graphs:
            assert len(rows) == N
            adj = [[bool((rows[a] >> b) & 1) for b in range(N)] for a in range(N)]
            assert all(not adj[a][a] for a in range(N)) and all(adj[a][b] == adj[b][a] for a in range(N) for b in range(N))
            cg.append(code_of_tuple(adj, tuple(range(N))))
        cgc = pool.map(_canon_job, [(c, N) for c in cg], chunksize=16)
        print("certificate's graph list: %d entries, %d distinct classes, equal to my list as a set: %s"
              % (len(cgc), len(set(cgc)), set(cgc) == set(graphs)))

        res = pool.map(value_of_graph, graphs, chunksize=max(1, len(graphs) // (args.nproc * 8)))
    print("evaluated val(H) for all %d graphs  [%.1fs]" % (len(res), time.time() - t0))

    res.sort(key=lambda r: r[5], reverse=True)
    delta = res[0][5]
    print("top values of val(H) (code, edges-density, val as float):")
    for r in res[:8]:
        print("   H=%d  rho=%s  std=%.6e lin=%.6e psd=%.6e   val=%.12e" % (r[0], r[1], float(r[2]), float(r[3]), float(r[4]), float(r[5])))
    print("smallest val(H): %.6e" % float(res[-1][5]))
    print()
    print("delta (mine)    = %d/%d" % (delta.numerator, delta.denominator))
    print("delta (claimed) = %d/%d" % (C.claimed.numerator, C.claimed.denominator))
    print("delta as float  = %.15e" % float(delta))
    print("EXACT MATCH     =", delta == C.claimed)
    if delta < 0:
        print("note: delta < 0")
    denom = 1 - 2 * T / 3
    const = T * (1 - delta / denom)
    print("T (1 - delta/(1-2T/3)) = %s" % const)
    # decimal expansion, truncated (not rounded) to 12 places
    sc = const.numerator * 10 ** 12 // const.denominator
    print("                       = %d.%012d...  (truncated)" % (sc // 10 ** 12, sc % 10 ** 12))
    if args.dump:
        json.dump({"N": N, "T": [T.numerator, T.denominator],
                   "delta": [delta.numerator, delta.denominator],
                   "values": {str(r[0]): [[x.numerator, x.denominator] for x in r[1:]] for r in res}},
                  open(args.dump, "w"))
        print("per-graph values written to", args.dump)
    print("total time %.1fs" % (time.time() - t0))
    signal.alarm(0)


if __name__ == "__main__":
    main()
