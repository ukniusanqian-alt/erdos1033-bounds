#!/usr/bin/env python3
"""
butterfly_optimum.py -- reproduce the numbers quoted for the upper-bound side of Erdos problem 1033.

Standard library only.  Written for this repository (it is not part of the certificate search).

The optimised blow-up of the butterfly graph is due to Wouter CvB, "Optimized density argument for
Erdos 1033" (27 July 2026), https://woutercvb.github.io/Erdos1033_smalloptimization.pdf .  That note
states that the optimum of this shape is the smallest positive real root y0 of

    P(y) = 384 y^7 + 1744 y^6 - 832 y^5 - 86712 y^4 + 379016 y^3 - 697963 y^2 + 617212 y - 215708

and gives closed formulas (in y0) for the part sizes x_a..x_e and the two partial densities f_ac, f_de.

This script
  1. counts the real roots of P exactly (Sturm sequence over the rationals) and isolates y0 by exact
     bisection, printing 40 decimal places;
  2. evaluates the formulas of that note with 70-digit decimal arithmetic and reports how far the
     edge density is from 1/4 and how far the two triangle degree sums are from y0;
  3. compares y0 with the other constants mentioned in the note of this repository.
Step 2 is a high-precision numerical check of the quoted formulas, not a proof of optimality.
"""
from decimal import Decimal, getcontext
from fractions import Fraction

P = [384, 1744, -832, -86712, 379016, -697963, 617212, -215708]        # highest degree first


def peval(p, x):
    r = 0
    for c in p:
        r = r * x + c
    return r


def pderiv(p):
    n = len(p) - 1
    return [c * (n - i) for i, c in enumerate(p[:-1])]


def prem(a, b):
    """remainder of a modulo b (coefficients are Fractions, highest degree first)"""
    a = list(a)
    while len(a) >= len(b):
        q = a[0] / b[0]
        for i in range(len(b)):
            a[i] -= q * b[i]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a


def sturm(p):
    seq = [[Fraction(c) for c in p], [Fraction(c) for c in pderiv(p)]]
    while True:
        r = prem(seq[-2], seq[-1])
        if not r:
            return seq
        seq.append([-c for c in r])


def changes(seq, x):
    """number of sign changes of the Sturm sequence at x (x a Fraction, or +-'inf')"""
    signs = []
    for p in seq:
        if x == 'inf':
            v = p[0]
        elif x == '-inf':
            v = p[0] * (-1) ** (len(p) - 1)
        else:
            v = peval(p, x)
        if v != 0:
            signs.append(v > 0)
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


def main():
    seq = sturm(P)
    assert len(seq[-1]) == 1, 'P is not squarefree'
    count = lambda a, b: changes(seq, a) - changes(seq, b)       # distinct real roots in (a, b]
    print('P is squarefree; number of distinct real roots: %d' % count('-inf', 'inf'))
    cuts = ['-inf', Fraction(0), Fraction(1463, 1000), Fraction(1464, 1000), Fraction(1465, 1000),
            Fraction(1469, 1000), 'inf']
    name = lambda c: c if isinstance(c, str) else ('%.3f' % float(c)).rstrip('0').rstrip('.')
    print('  roots per interval: ' + ',  '.join('(%s, %s]: %d' % (name(a), name(b), count(a, b))
                                                 for a, b in zip(cuts, cuts[1:])))
    lo, hi = Fraction(1463, 1000), Fraction(1464, 1000)
    assert count(Fraction(0), lo) == 0 and count(lo, hi) == 1, 'unexpected root pattern'
    assert peval(P, lo) * peval(P, hi) < 0
    slo = peval(P, lo) > 0
    while hi - lo > Fraction(1, 10 ** 75):
        mid = (lo + hi) / 2
        if (peval(P, mid) > 0) == slo:
            lo = mid
        else:
            hi = mid
    digits = lo.numerator * 10 ** 40 // lo.denominator
    assert digits == hi.numerator * 10 ** 40 // hi.denominator
    print('smallest positive real root  y0 = %d.%040d...  (truncated; exact bisection)' % (digits // 10 ** 40, digits % 10 ** 40))

    getcontext().prec = 70
    y = Decimal(lo.numerator) / Decimal(lo.denominator)
    nu = (76 * y ** 3 - 388 * y ** 2 + 703 * y - 436) / (4 * y ** 3 - 428 * y ** 2 + 1269 * y - 953)
    al = (-13988 * y ** 3 + 69464 * y ** 2 - 131761 * y + 87992) / (25500 * y ** 3 - 203232 * y ** 2 + 389219 * y - 214046)
    lam = (nu - (nu + 2) * al) / (2 * nu * (nu - 1) ** 2)
    xa = al
    xb = lam / 2 * (4 * nu ** 2 - 5 * nu + 2)
    xc = lam * nu / 2
    xd = xe = (1 - xa - xb - xc) / 2
    fac = 1 - 2 * lam * nu * (nu - 1) / al
    fde = lam / (2 * xd)
    dens = xa * xb + xb * xc + fac * xa * xc + xa * xd + xa * xe + fde * xd * xe
    da = xb + fac * xc + xd + xe
    db = xa + xc
    dc = xb + fac * xa
    dd = xa + fde * xd
    print('parameters from the formulas of the cited note (8 places):')
    print('  x_a = %.8f  x_b = %.8f  x_c = %.8f  x_d = x_e = %.8f   f_ac = %.8f  f_de = %.8f' % (xa, xb, xc, xd, fac, fde))
    for name, v in (('x_a', xa), ('x_b', xb), ('x_c', xc), ('x_d', xd), ('f_ac', fac), ('f_de', fde)):
        assert 0 < v < 1, name
    print('  |edge density (edges / n^2) - 1/4|          = %.1e' % abs(dens - Decimal(1) / 4))
    print('  |deg_a + deg_b + deg_c - y0|  (triangle abc) = %.1e' % abs(da + db + dc - y))
    print('  |deg_a + deg_d + deg_e - y0|  (triangle ade) = %.1e' % abs(da + 2 * dd - y))
    assert abs(dens - Decimal(1) / 4) < Decimal(10) ** -60
    assert abs(da + db + dc - y) < Decimal(10) ** -60 and abs(da + 2 * dd - y) < Decimal(10) ** -60

    print('comparison of constants (all comparisons below are exact rational or integer comparisons):')
    r385 = Fraction(385, 263)
    assert hi < r385
    print('  385/263 - y0                      = %.3e   (explicit instance verify_upper_3682.py / Erdos1033Better.lean)' % float(r385 - lo))
    gpt = Fraction(7319648303, 5000000000)
    assert r385 < gpt
    print('  7319648303/5000000000 = %.10f  (first butterfly-type construction, forum post of 27 June 2026)' % float(gpt))
    # 2(sqrt3 - 1) > q  <=>  (q + 2)^2 < 12   for q > -2
    assert (gpt + 2) ** 2 < 12
    print('  2(sqrt(3) - 1)        = %.10f  (Erdos-Laskar construction); 7319648303/5000000000 is smaller' % (2 * (3 ** 0.5 - 1)))
    lower = Fraction(146185483, 10 ** 8)
    print('  y0 - 1.46185483                   = %.6f   (gap to the lower bound certified in this repository, N = 8)' % float(lo - lower))
    print('  117/80 - 1.46185483               = %.6f   (117/80: lower bound claimed by Eriksson, not verified here)' % float(Fraction(117, 80) - lower))
    print('  1.46185483 - 21/16                = %.6f   (difference to Fan 1988)' % float(lower - Fraction(21, 16)))


if __name__ == '__main__':
    main()
