#!/usr/bin/env python3
"""
error_constants.py -- the explicit constants C_0 and n_0 of Theorem A (see note/erdos1033.tex, Section 3).

Standard library only.  Written for this repository; it is not needed to check the certificates.

    python3 verify/error_constants.py certificates/cert_N7_T14535.json

For a certificate with sum-of-squares blocks (sigma_i, u_i, Q_i), multipliers lambda_F and multiplier
blocks (sigma'_j, t_j, R_j), Theorem A states that a graph G on n >= n_0 vertices in which every triangle
has degree sum at most T n satisfies  e(G)/C(n,2) <= 1/2 + delta + C_0/n,  where

    n_0 = max( 2N, max_i (s_i + 2 u_i^2) ),
    C_0 = 4 sum_i u_i^2 |Q_i|  +  2 lambda_max max(0, T(N-1) - 6)
          + 4 sum_j |R_j| ( max(0, T(N-3) - 6) + 9 - 3T ),

|X| denoting the largest absolute value of an entry of X.  The matrices are rebuilt from the integer
factors as Q = L L^T / 4^bits and lambda = lin / 2^bits, exactly as in the checkers.  All arithmetic is
exact; the result is printed as a decimal rounded up.
"""
import json
import sys
from fractions import Fraction
from math import ceil


def max_entry(L, scale):
    n = len(L)
    return Fraction(max(abs(sum(x * y for x, y in zip(L[a], L[b]))) for a in range(n) for b in range(a, n)), scale)


def main(path):
    cert = json.load(open(path))
    N, bits = cert['N'], cert['bits']
    T = Fraction(cert['T'][0], cert['T'][1])
    sos = sum(b['u'] ** 2 * max_entry(b['L'], 4 ** bits) for b in cert['std'])
    lam = Fraction(max(cert['lin']), 2 ** bits)
    rsum = sum(max_entry(b['L'], 4 ** bits) for b in cert['psd'])
    pos = lambda x: max(Fraction(0), x)
    c0 = 4 * sos + 2 * lam * pos(T * (N - 1) - 6) + 4 * rsum * (pos(T * (N - 3) - 6) + 9 - 3 * T)
    n0 = max(2 * N, max(b['s'] + 2 * b['u'] ** 2 for b in cert['std']))
    print('%s:  N = %d, T = %s' % (path, N, T))
    print('  sum_i u_i^2 |Q_i| = %.4f   lambda_max = %.4f   sum_j |R_j| = %.4f' % (float(sos), float(lam), float(rsum)))
    print('  T(N-1) - 6 = %s   T(N-3) - 6 = %s' % (T * (N - 1) - 6, T * (N - 3) - 6))
    print('  n_0 = %d   C_0 <= %d' % (n0, ceil(c0)))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        main(p)
