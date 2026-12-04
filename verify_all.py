#!/usr/bin/env python3
"""
verify_all.py -- run the certificate checkers in verify/ on the certificates in certificates/.

Usage (from the repository root, Python >= 3.8):

    python3 verify_all.py             # every feasible (program, certificate) pair
    python3 verify_all.py --skip-n8   # only the certificates on 5, 6, 7 vertices
    python3 verify_all.py --quick     # only verify/verify_flag_cert_v2.py, on all certificates

Options:
    --nproc K        worker processes for the programs that can use several (default 4, at most 8)
    --save-logs DIR  also write the raw output of every run to DIR/<program>__<certificate>.log

Which program runs on which certificate:

    program                  needs     N = 5, 6, 7   N = 8
    verify_flag_cert_v2.py   stdlib    yes           yes
    verify_flag_cert.py      stdlib    yes           no  (brute force over all N! orderings: too slow)
    verify_independent.py    stdlib    yes           no  (same reason; it also regenerates all graphs)
    indep_check.py           numpy     yes           yes

indep_check.py is skipped, with a message, if numpy cannot be imported; everything else needs only the
standard library.  All arithmetic that enters delta is exact integer / rational arithmetic in every
program (indep_check.py uses numpy only to enumerate and count orderings with 64-bit integers).

This file is only a driver.  It contains no mathematics of its own beyond the last step: it
  1. runs each checker as a separate process and reads the value of delta it prints;
  2. requires that all checkers that ran on a certificate print the same delta, as an exact fraction,
     and that this fraction equals the "delta" field stored in the certificate;
  3. evaluates  T (1 - delta/(1 - 2T/3))  exactly and prints it truncated (not rounded) to 12 places.
It exits with status 0 only if every run succeeded and every comparison is an exact equality.

In the full mode the slowest single-process job (verify_flag_cert.py on the 7-vertex certificate) is
started first and runs concurrently with the others, so at most 1 + K processes are busy at a time.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from fractions import Fraction

ROOT = os.path.dirname(os.path.abspath(__file__))
CERTS = ['cert_N5_T14060.json', 'cert_N6_T14372.json', 'cert_N7_T14535.json', 'cert_N8_T146186.json']
V1, V2, IND, IC = 'verify_flag_cert.py', 'verify_flag_cert_v2.py', 'verify_independent.py', 'indep_check.py'
MAX_N_BRUTE = 7                       # V1 and IND enumerate all N! orderings per graph in pure Python
_FRAC = r'(-?\d+)(?:/(\d+))?\s*$'
DELTA_RE = {
    V1: re.compile(r'^delta = max_H \(\*\) = ' + _FRAC, re.M),
    V2: re.compile(r'^delta = max_H \(\*\) = ' + _FRAC, re.M),
    IC: re.compile(r'^delta = max_H \(\*\) = ' + _FRAC, re.M),
    IND: re.compile(r'^delta \(mine\)\s*= ' + _FRAC, re.M),
}


def command(prog, cert, nproc, nverts):
    cmd = [sys.executable, os.path.join('verify', prog), os.path.join('certificates', cert)]
    if prog == IND:
        cmd += ['--nproc', str(nproc)]
    elif prog in (V2, IC) and nverts > MAX_N_BRUTE:
        cmd += [str(nproc)]
    return cmd


def start(prog, cert, nproc, nverts):
    return (prog, cert, time.time(),
            subprocess.Popen(command(prog, cert, nproc, nverts), cwd=ROOT, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True))


def fmt(delta):
    """numerator/denominator with the power of two in the denominator written as 2^k."""
    den, k = delta.denominator, 0
    while den % 2 == 0:
        den //= 2
        k += 1
    if den == 1:
        return '%d/2^%d' % (delta.numerator, k)
    return '%d/(2^%d*%d)' % (delta.numerator, k, den)


def finish(job, logdir):
    prog, cert, t0, proc = job
    out = proc.communicate()[0]
    dt = time.time() - t0
    if logdir:
        os.makedirs(logdir, exist_ok=True)
        with open(os.path.join(logdir, '%s__%s.log' % (prog[:-3], cert[:-5])), 'w') as fh:
            fh.write(out)
    if proc.returncode != 0:
        sys.stdout.write(out)
        raise SystemExit('FAILED: %s on %s exited with status %d' % (prog, cert, proc.returncode))
    m = DELTA_RE[prog].search(out)
    if not m:
        sys.stdout.write(out)
        raise SystemExit('FAILED: could not read delta from the output of %s on %s' % (prog, cert))
    delta = Fraction(int(m.group(1)), int(m.group(2) or 1))
    if prog == IND and 'EXACT MATCH     = True' not in out:
        raise SystemExit('FAILED: %s reports that delta differs from the certificate field' % prog)
    if prog == IC and 'INDEPENDENT CHECK PASSED' not in out:
        raise SystemExit('FAILED: %s did not report success' % prog)
    print('  %-26s %-22s delta = %-36s [%.1f s]' % (prog, cert, fmt(delta), dt), flush=True)
    return delta


def truncated(x, places):
    s = x.numerator * 10 ** places // x.denominator
    return '%d.%0*d' % (s // 10 ** places, places, s % 10 ** places)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--skip-n8', action='store_true')
    ap.add_argument('--nproc', type=int, default=4)
    ap.add_argument('--save-logs', default=None, metavar='DIR')
    args = ap.parse_args()
    if not 1 <= args.nproc <= 8:
        raise SystemExit('--nproc must be between 1 and 8')
    t_start = time.time()
    print('Python %s' % sys.version.split()[0])
    try:
        import numpy
        have_numpy = True
        print('numpy %s found: indep_check.py will be run' % numpy.__version__)
    except ImportError:
        have_numpy = False
        if not args.quick:
            print('numpy not found: indep_check.py is skipped')

    data = {c: json.load(open(os.path.join(ROOT, 'certificates', c))) for c in CERTS}
    certs = [c for c in CERTS if not (args.skip_n8 and data[c]['N'] > MAX_N_BRUTE)]
    plan = {}                          # cert -> list of programs
    for c in certs:
        if args.quick:
            plan[c] = [V2]
        elif data[c]['N'] <= MAX_N_BRUTE:
            plan[c] = [V2, V1, IND] + ([IC] if have_numpy else [])
        else:
            plan[c] = [V2] + ([IC] if have_numpy else [])
    print('%d runs on %d certificates' % (sum(len(v) for v in plan.values()), len(certs)), flush=True)

    results = {}                       # (prog, cert) -> delta
    slow = None
    slow_cert = 'cert_N7_T14535.json'
    if not args.quick and slow_cert in plan:      # slowest single-process job goes first, in the background
        slow = start(V1, slow_cert, args.nproc, data[slow_cert]['N'])
    for cert in certs:
        for prog in plan[cert]:
            if slow is not None and (prog, cert) == (slow[0], slow[1]):
                continue
            results[(prog, cert)] = finish(start(prog, cert, args.nproc, data[cert]['N']), args.save_logs)
    if slow is not None:
        results[(slow[0], slow[1])] = finish(slow, args.save_logs)

    print()
    print('%-2s %-12s %-38s %-13s %-16s %s' % ('N', 'T', 'delta (exact)', 'delta', 'certified bound', 'programs'))
    for cert in certs:
        d = data[cert]
        T = Fraction(d['T'][0], d['T'][1])
        stored = Fraction(d['delta'][0], d['delta'][1])
        deltas = {results[(prog, cert)] for prog in plan[cert]}
        if len(deltas) != 1:
            raise SystemExit('FAILED: the checkers disagree on delta for %s' % cert)
        delta = deltas.pop()
        if delta != stored:
            raise SystemExit('FAILED: delta differs from the field stored in %s' % cert)
        assert 0 < T < Fraction(3, 2) and 0 <= delta < 1 - 2 * T / 3
        const = T * (1 - delta / (1 - 2 * T / 3))
        print('%-2d %-12s %-38s %-13.6e %-16s %d' % (
            d['N'], '%d/%d' % (T.numerator, T.denominator), fmt(delta), float(delta),
            truncated(const, 12), len(plan[cert])))
    print()
    print('ALL CHECKS PASSED: %d runs; for every certificate all programs that ran agree exactly on delta,'
          % len(results))
    print('and delta equals the value stored in the certificate.  "certified bound" is')
    print('T(1 - delta/(1 - 2T/3)), truncated.  Total wall-clock time %.1f s.' % (time.time() - t_start))


if __name__ == '__main__':
    main()
