"""Search explicit integer instances of the optimised butterfly blow-up (same shape as the Lean file Erdos1033.lean):
parts a = Fin 6 x Fin m, b = Fin B, c = Fin m, d = e = Fin mp ;
a-c circulant with K of every m, d-e circulant with Kp of every mp.
 d_a = B + K + 2mp, d_b = 7m, d_c = B + 6K, d_d = d_e = 6m + Kp
 S1 = d_a+d_b+d_c , S2 = d_a + 2 d_d , n = 7m + B + 2mp , E = 7mB + 6mK + 12 m mp + mp Kp ; need 4E > n^2.
Pure integer arithmetic; compares ratios max(S1,S2)/n exactly with fractions."""
from fractions import Fraction
import sys

def best_for(m, B, mp):
    n = 7*m + B + 2*mp
    best = None
    base = 7*m*B + 12*m*mp
    for K in range(0, m + 1):
        # minimal Kp with 4E > n^2
        need = n*n // 4 + 1 - base - 6*m*K          # E >= floor(n^2/4)+1  <=>  4E > n^2
        Kp = max(0, -(-need // mp))
        if Kp > mp:
            continue
        E = base + 6*m*K + mp*Kp
        assert 4*E > n*n
        S1 = 2*B + 7*K + 2*mp + 7*m
        S2 = B + K + 2*mp + 12*m + 2*Kp
        S = max(S1, S2)
        if best is None or S < best[0]:
            best = (S, K, Kp, E, S1, S2)
    return n, best

if __name__ == '__main__':
    nmax = int(sys.argv[1])
    xa, xb, xc, xd = 0.42727843, 0.24709063, 0.07094347, 0.12734373
    rec = None
    for m in range(10, nmax // 14 + 1):
        n0 = m / xc
        if n0 > nmax * 1.02:
            break
        for B in range(int(xb*n0) - 6, int(xb*n0) + 8):
            for mp in range(int(xd*n0) - 5, int(xd*n0) + 7):
                if B <= 0 or mp <= 0:
                    continue
                n, b = best_for(m, B, mp)
                if b is None or n > nmax:
                    continue
                r = Fraction(b[0], n)
                if rec is None or r < rec[0]:
                    rec = (r, n, m, B, mp, b)
                    print('n=%d  m=%d B=%d mp=%d K=%d Kp=%d  E=%d  S1=%d S2=%d  ratio=%s=%.9f  4E-n^2=%d' % (
                        n, m, B, mp, b[1], b[2], b[3], b[4], b[5], r, float(r), 4*b[3] - n*n), flush=True)
