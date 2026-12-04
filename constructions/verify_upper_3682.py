#!/usr/bin/env python3
"""
verify_upper_3682.py -- exact (integer-only) check of an explicit butterfly blow-up for Erdos problem 1033.

Family (t >= 1):  n = 3682 t vertices,  E = 3389282 t^2 edges  (4E - n^2 = 4 t^2 > 0),
every triangle has degree sum exactly 5390 t.    5390/3682 = 385/263 = 1.4638783...
(Compare: 2(sqrt3-1) = 1.4641016..., previous explicit instance 978/668 = 1.4640719...,
 optimum of this butterfly shape (W. CvB, 2026-07-27) = 1.4638772...)

Same shape as the Lean file Erdos1033.lean, only the constants change:
  parts   a = Fin 6 x Fin (262 t),  b = Fin (910 t),  c = Fin (262 t),  d = e = Fin (469 t)
  edges   a-b, b-c, a-d, a-e complete;
          (r,i) in a ~ j in c   iff (i + j) mod 262t < 114 t ;
          i in d ~ j in e       iff (i + j) mod 469t < 142 t .
  degrees a: 1962 t, b: 1834 t, c: 1594 t, d = e: 1714 t.
  triangles: only types {a,b,c} and {a,d,e}:  1962+1834+1594 = 1962+1714+1714 = 5390.

The script (i) checks the closed-form identities for general t with integer arithmetic, and
(ii) builds the graph explicitly for the given t (default 1) and checks by brute force: vertex count,
edge count, every degree, and for EVERY edge uv and every common neighbour w the degree sum of uvw.
"""
import sys

M, K, B, MP, KP, ALPHA = 262, 114, 910, 469, 142, 6
NCOEF, ECOEF, SCOEF = 3682, 3389282, 5390
DEG = {'a': 1962, 'b': 1834, 'c': 1594, 'd': 1714, 'e': 1714}


def closed_form():
    assert ALPHA * M + B + M + 2 * MP == NCOEF
    assert DEG['a'] == B + K + 2 * MP            # all of b, K of c, all of d and e
    assert DEG['b'] == ALPHA * M + M              # all of a and c
    assert DEG['c'] == B + ALPHA * K              # all of b, 6*K of a
    assert DEG['d'] == ALPHA * M + KP and DEG['e'] == DEG['d']
    e = ALPHA * M * B + B * M + ALPHA * M * K + 2 * ALPHA * M * MP + MP * KP
    assert e == ECOEF
    # handshake
    assert 2 * e == ALPHA * M * DEG['a'] + B * DEG['b'] + M * DEG['c'] + 2 * MP * DEG['d']
    assert 4 * ECOEF - NCOEF ** 2 == 4 and 4 * ECOEF > NCOEF ** 2
    assert DEG['a'] + DEG['b'] + DEG['c'] == SCOEF and DEG['a'] + DEG['d'] + DEG['e'] == SCOEF
    # 5390/3682 < 2(sqrt3-1)  <=>  (5390/3682 + 2)^2 < 12
    assert (SCOEF + 2 * NCOEF) ** 2 < 12 * NCOEF ** 2
    # and below the previous explicit instance 978/668
    assert SCOEF * 668 < 978 * NCOEF
    print('closed-form identities OK:  n = %d t, E = %d t^2, 4E - n^2 = %d t^2, triangle sum = %d t'
          % (NCOEF, ECOEF, 4 * ECOEF - NCOEF ** 2, SCOEF))


def brute(t):
    m, k, b, mp, kp = M * t, K * t, B * t, MP * t, KP * t
    part = []
    idx = {}

    def add(p, key):
        idx[(p,) + key] = len(part)
        part.append(p)

    for r in range(ALPHA):
        for i in range(m):
            add('a', (r, i))
    for i in range(b):
        add('b', (i,))
    for i in range(m):
        add('c', (i,))
    for i in range(mp):
        add('d', (i,))
    for i in range(mp):
        add('e', (i,))
    n = len(part)
    adj = [0] * n

    def edge(u, v):
        adj[u] |= 1 << v
        adj[v] |= 1 << u

    A = [idx[('a', r, i)] for r in range(ALPHA) for i in range(m)]
    Bv = [idx[('b', i)] for i in range(b)]
    C = [idx[('c', i)] for i in range(m)]
    D = [idx[('d', i)] for i in range(mp)]
    Ev = [idx[('e', i)] for i in range(mp)]
    for u in A:
        for v in Bv + D + Ev:
            edge(u, v)
    for u in Bv:
        for v in C:
            edge(u, v)
    for r in range(ALPHA):
        for i in range(m):
            u = idx[('a', r, i)]
            for j in range(m):
                if (i + j) % m < k:
                    edge(u, idx[('c', j)])
    for i in range(mp):
        for j in range(mp):
            if (i + j) % mp < kp:
                edge(idx[('d', i)], idx[('e', j)])
    assert n == NCOEF * t
    deg = [bin(x).count('1') for x in adj]
    for v in range(n):
        assert deg[v] == DEG[part[v]] * t, (v, part[v], deg[v])
    E = sum(deg) // 2
    assert E == ECOEF * t * t and 4 * E > n * n
    # every triangle: for each edge u<v, all common neighbours w
    mask = {}
    for p in 'abcde':
        mm = 0
        for v in range(n):
            if part[v] == p:
                mm |= 1 << v
        mask[p] = mm
    worst = 0
    types = set()
    ntri3 = 0
    for u in range(n):
        au = adj[u]
        x = au >> (u + 1)
        v = u + 1
        while x:
            if x & 1:
                common = au & adj[v]
                if common:
                    for p in 'abcde':
                        cp = common & mask[p]
                        if cp:
                            s = deg[u] + deg[v] + DEG[p] * t
                            types.add(''.join(sorted(part[u] + part[v] + p)))
                            if s > worst:
                                worst = s
                            ntri3 += bin(cp).count('1')
            x >>= 1
            v += 1
    print('t = %d: n = %d, E = %d, 4E - n^2 = %d, all degrees as claimed' % (t, n, E, 4 * E - n * n))
    print('        triangles: %d, types %s, max degree sum = %d = %d t' % (ntri3 // 3, sorted(types), worst, worst // t))
    assert worst == SCOEF * t
    assert types == {'abc', 'ade'}


if __name__ == '__main__':
    closed_form()
    t = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    brute(t)
    print('VERIFIED: ratio = %d/%d = 385/263 ~ %.10f' % (SCOEF, NCOEF, SCOEF / NCOEF))
