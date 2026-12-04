#!/usr/bin/env python3
"""
verify_flag_cert.py  --  exact, self-contained checker for a flag-algebra certificate for Erdos problem 1033.

Usage:   python3 verify_flag_cert.py CERT.json
Needs only the Python standard library (integers / fractions).  Nothing is taken on trust from the
certificate except the multipliers themselves: the list of graphs is checked for completeness, and all
flag densities are recomputed here.

------------------------------------------------------------------------------------------------------
WHAT IS PROVED
------------------------------------------------------------------------------------------------------
h(n) := largest h such that every graph on n vertices with more than n^2/4 edges has a triangle whose
three degrees sum to at least h.

The certificate contains: N, a rational T, PSD matrices Q_sigma (given as L L^T, so PSD by construction),
integers lam_F >= 0 and PSD matrices R_j (again as L L^T).  The script computes exactly

   delta := max over all graphs H on N vertices of
        rho(H) - 1/2 + sum_sigma <Q_sigma, P_sigma(H)> + sum_F lam_F c_H(F) + sum_j <R_j, C_j(H)>      (*)

where rho(H) = e(H)/C(N,2) and (all probabilities are over uniformly random choices inside H)
  P_sigma(H)[a,b] = Pr[ theta: [s] -> V(H) injective induces the labelled graph sigma, and for a random
                        ordered partition (A,B) of the other N-s vertices into two u-sets,
                        the sigma-flags (theta,A), (theta,B) are a, b ]                (N = s + 2u)
  c_H(F)          = E[ 1{theta: [3]->V(H) is a triangle, flag(theta,R) = F} * (T - k) ],
                        R a random (N-4)-set outside theta, w the last vertex, k = #{i : w ~ theta(i)}
  C_j(H)[a,b]     = E[ 1{theta: [N-3]->V(H) induces sigma'_j, flag(theta,w1)=a, flag(theta,w2)=b} * (T - k) ],
                        (w1,w2,w) the remaining three vertices in random order,
                        k = #{i in tri_j : w ~ theta(i)},  tri_j a fixed triangle of sigma'_j.

THEOREM A (density statement).  Let G be a graph on n >= N vertices in which every triangle uvw has
d(u)+d(v)+d(w) <= T n.  Then  e(G)/C(n,2) <= 1/2 + delta + C0/n,  C0 depending only on the certificate.

Proof.  Let p(H) be the probability that a uniformly random N-subset of V(G) induces H.  Then
 (a) rho(G) = sum_H p(H) rho(H)   (double counting).
 (b) sum_H p(H) P_sigma(H)[a,b] is the same probability computed in G (theta, A, B uniform in G).
     For fixed theta inducing sigma let x_theta[a] = Pr_A[flag(theta,A)=a].  If A, B were independent the
     matrix would be E_theta[1_sigma x x^T], and <Q, x x^T> >= 0.  Independent A,B intersect with
     probability <= u^2/(n-s), so  sum_H p(H) <Q_sigma,P_sigma(H)> >= -2 max|Q_sigma| u^2/(n-s).
 (c) sum_H p(H) c_H(F) = E_{theta,R}[1{..} E_w(T - k)], and for a triangle theta
     E_w k <= (d(theta_1)+d(theta_2)+d(theta_3) - 6)/(n-3-(N-4)) <= (T n - 6)/(n-N+1), hence
     E_w(T-k) >= -T(N-1)/(n-N+1).
 (d) the same for C_j: with w1,w2,w independent the expectation is
     E_theta[1{..} (y^T R_j y)(T - E_w k)] with y a probability vector, 0 <= y^T R y <= max|R_j| and
     T - E_w k >= -T(N-3)/(n-N+3); forcing w1,w2,w distinct changes it by O(1/n).
 Multiply (*) by p(H) and sum over H:  rho(G) - 1/2 <= delta + O(1/n).                               QED

LEMMA R (from densities to h(n)).  Assume Theorem A for (T, delta), T < 3/2, and let 0 < eta < 1/2 - T/3
and delta/(2 eta) < s0 < 1.  Then for all large n every graph G on n vertices with e(G) > n^2/4 has a
triangle with degree sum > T(1-s0) n.   Hence   liminf h(n)/n >= T (1 - delta/(1 - 2T/3)).

Proof.  Suppose every triangle of G has degree sum <= T(1-s0)n.  Put s = floor(s0 n).  Starting from
G_0 = G, as long as i < s and G_i (on m_i = n-i vertices) has a vertex of degree <= (1/2-eta) m_i, delete
it.  Since m_i^2/4 - (m_i-1)^2/4 = m_i/2 - 1/4, each deletion increases e(G_i) - m_i^2/4 by at least
eta m_i - 1/4 > 0.  Let G_t be the final graph, m = n - t >= (1-s0) n.  Degrees only decrease, so every
triangle of G_t has G_t-degree sum <= T(1-s0)n <= T m.
 * If t < s: G_t has minimum degree > (1/2-eta)m and more than m^2/4 edges, so it has a triangle
   (Mantel), whose degree sum is > 3(1/2-eta) m > T m.  Contradiction.
 * If t = s: e(G_t) > m^2/4 + s(eta m - 1/4) >= m^2/4 + (s0 m - 1)(eta m - 1/4), while Theorem A gives
   e(G_t) <= (1/4 + delta/2) m^2 + C0 m.  As s0 * eta > delta/2 this fails for large m.  Contradiction. QED

The script prints delta (exactly) and the resulting certified constant  T (1 - delta/(1 - 2T/3)).
------------------------------------------------------------------------------------------------------
"""
import itertools
import json
import sys
from fractions import Fraction
from math import comb, factorial, perm


def pair_list(m):
    return [(a, b) for a in range(m) for b in range(a + 1, m)]


def code_of(adj, vs):
    """Bits (over pairs a<b of positions, lexicographic) of the graph induced on the ordered tuple vs."""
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


class FlagFamily:
    """sigma-flags with s labelled + u unlabelled vertices; canonical code = min over orders of the unlabelled."""

    def __init__(self, s, u, sigma):
        self.s, self.u, self.sigma = s, u, sigma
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
        sig_bits = [n for n, (a, b) in enumerate(pl) if b < s]
        free_bits = [n for n, (a, b) in enumerate(pl) if b >= s]
        base = 0
        for t, n in enumerate(sig_bits):
            if (sigma >> t) & 1:
                base |= 1 << n
        codes = set()
        for bits in range(1 << len(free_bits)):
            c = base
            for t, n in enumerate(free_bits):
                if (bits >> t) & 1:
                    c |= 1 << n
            codes.add(self.canon(c))
        self.flags = sorted(codes)
        self.index = {c: i for i, c in enumerate(self.flags)}

    def canon(self, code):
        r = self.cache.get(code)
        if r is None:
            r = min(sum(1 << n for n in range(self.npairs) if (code >> mp[n]) & 1) for mp in self.maps)
            self.cache[code] = r
        return r

    def flag(self, adj, theta, extra):
        return self.index[self.canon(code_of(adj, theta + extra))]


def check_graph_list(graphs, N):
    """The list must contain every graph on N vertices exactly once up to isomorphism."""
    perms = list(itertools.permutations(range(N)))
    total = 0
    seen = set()
    for adj in graphs:
        assert len(adj) == N
        for i in range(N):
            assert (adj[i] >> i) & 1 == 0
            for j in range(N):
                assert ((adj[i] >> j) & 1) == ((adj[j] >> i) & 1)
        ident = code_of(adj, tuple(range(N)))
        best = ident
        aut = 0
        for p in perms:
            c = code_of(adj, p)
            if c == ident:
                aut += 1
            if c < best:
                best = c
        assert best not in seen, 'two isomorphic graphs in the list'
        seen.add(best)
        assert factorial(N) % aut == 0
        total += factorial(N) // aut
    assert total == 2 ** (N * (N - 1) // 2), 'graph list is not complete'
    return True


def gram(L):
    dim = len(L)
    G = [[0] * dim for _ in range(dim)]
    for a in range(dim):
        for b in range(a, dim):
            v = sum(x * y for x, y in zip(L[a], L[b]))
            G[a][b] = v
            G[b][a] = v
    return G


def type_code_ok(s, sigma):
    return 0 <= sigma < (1 << (s * (s - 1) // 2))


def main(path):
    cert = json.load(open(path))
    N = cert['N']
    T = Fraction(cert['T'][0], cert['T'][1])
    bits = cert['bits']
    D1 = 1 << bits
    D2 = 1 << (2 * bits)
    graphs = [tuple(a) for a in cert['graphs']]
    print('N = %d, T = %s = %.8f, %d graphs' % (N, T, float(T), len(graphs)))
    check_graph_list(graphs, N)
    print('graph list: complete and irredundant (orbit count = 2^%d)' % (N * (N - 1) // 2))
    verts = tuple(range(N))
    vals = []
    for adj in graphs:
        e = sum(bin(a).count('1') for a in adj) // 2
        vals.append(Fraction(e, comb(N, 2)) - Fraction(1, 2))

    # ---- standard sum-of-squares blocks
    for blk in cert['std']:
        s, sigma, L = blk['s'], blk['sigma'], blk['L']
        if not L or not L[0]:
            continue
        assert (N - s) % 2 == 0 and type_code_ok(s, sigma)
        u = (N - s) // 2
        fam = FlagFamily(s, u, sigma)
        assert len(L) == len(fam.flags)
        Gm = gram(L)
        den = perm(N, s) * comb(N - s, u) * D2
        for g, adj in enumerate(graphs):
            acc = 0
            for theta in itertools.permutations(verts, s):
                if code_of(adj, theta) != sigma:
                    continue
                rest = [v for v in verts if v not in theta]
                for A in itertools.combinations(rest, u):
                    B = tuple(v for v in rest if v not in A)
                    acc += Gm[fam.flag(adj, theta, A)][fam.flag(adj, theta, B)]
            vals[g] += Fraction(acc, den)

    # ---- linear multipliers of the degree-sum hypothesis (type = triangle, flags with N-4 extra vertices)
    lam = cert['lin']
    if any(lam):
        assert all(isinstance(v, int) and v >= 0 for v in lam)
        r = N - 4
        fam = FlagFamily(3, r, 7)
        assert len(lam) == len(fam.flags)
        den = perm(N, 3) * comb(N - 3, r) * D1
        for g, adj in enumerate(graphs):
            acc = Fraction(0)
            for theta in itertools.permutations(verts, 3):
                if code_of(adj, theta) != 7:
                    continue
                rest = [v for v in verts if v not in theta]
                for R in itertools.combinations(rest, r):
                    w = [v for v in rest if v not in R][0]
                    lf = lam[fam.flag(adj, theta, R)]
                    if lf:
                        k = sum((adj[w] >> t) & 1 for t in theta)
                        acc += lf * (T - k)
            vals[g] += acc / den

    # ---- PSD multipliers of the degree-sum hypothesis (type on N-3 labels containing the triangle tri)
    for blk in cert['psd']:
        s, sigma, tri, L = blk['s'], blk['sigma'], blk['tri'], blk['L']
        if not L or not L[0]:
            continue
        assert s == N - 3 and type_code_ok(s, sigma) and len(set(tri)) == 3
        # tri must be a triangle of sigma
        sadj = [0] * s
        for n, (a, b) in enumerate(pair_list(s)):
            if (sigma >> n) & 1:
                sadj[a] |= 1 << b
                sadj[b] |= 1 << a
        for a, b in itertools.combinations(tri, 2):
            assert (sadj[a] >> b) & 1, 'tri is not a triangle of sigma'
        fam = FlagFamily(s, 1, sigma)
        assert len(L) == len(fam.flags)
        Gm = gram(L)
        den = perm(N, s) * 6 * D2
        for g, adj in enumerate(graphs):
            acc = Fraction(0)
            for theta in itertools.permutations(verts, s):
                if code_of(adj, theta) != sigma:
                    continue
                rest = [v for v in verts if v not in theta]
                fl = {v: fam.flag(adj, theta, (v,)) for v in rest}
                for w1, w2, w in itertools.permutations(rest, 3):
                    k = sum((adj[w] >> theta[t]) & 1 for t in tri)
                    acc += Gm[fl[w1]][fl[w2]] * (T - k)
            vals[g] += acc / den

    delta = max(vals)
    print('delta = max_H (*) = %s' % delta)
    print('      ~ %.6e' % float(delta))
    assert T < Fraction(3, 2)
    room = 1 - 2 * T / 3
    assert delta < room
    if delta <= 0:
        bound = T
    else:
        bound = T * (1 - delta / room)
    # round down to 8 decimals
    b8 = Fraction(int(bound * 10 ** 8), 10 ** 8)
    print('CERTIFIED:  liminf h(n)/n >= T(1 - delta/(1-2T/3)) >= %s  (= %.8f)' % (b8, float(b8)))
    print('(Fan 1988: 21/16 = 1.3125)')
    return delta, bound


if __name__ == '__main__':
    main(sys.argv[1])
