#!/usr/bin/env python3
"""
verify_all.py -- run every certificate checker in verify/ on every certificate in certificates/.

Usage (from the repository root, Python >= 3.8, standard library only):

    python3 verify_all.py            # all three programs on all three certificates
    python3 verify_all.py --quick    # only verify/verify_flag_cert_v2.py (a few seconds, one core)

Options:
    --nproc K        worker processes for verify_independent.py (default 4, at most 8)
    --save-logs DIR  also write the raw output of every run to DIR/<program>__<certificate>.log

This file is only a driver.  It contains no mathematics of its own beyond the last step: it
  1. runs each checker as a separate process and reads the value of delta it prints;
  2. requires that all checkers print the same delta, as an exact fraction, and that this fraction
     equals the "delta" field stored in the certificate;
  3. evaluates  T (1 - delta/(1 - 2T/3))  exactly and prints it truncated (not rounded) to 12 places.
It exits with status 0 only if every run succeeded and every comparison is an exact equality.

In the full mode the slowest job (verify_flag_cert.py on the 7-vertex certificate, single process) is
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
CERTS = ['cert_N5_T14060.json', 'cert_N6_T14372.json', 'cert_N7_T14535.json']
V1, V2, IND = 'verify_flag_cert.py', 'verify_flag_cert_v2.py', 'verify_independent.py'
DELTA_RE = {
    V1: re.compile(r'^delta = max_H \(\*\) = (-?\d+)(?:/(\d+))?\s*$', re.M),
    V2: re.compile(r'^delta = max_H \(\*\) = (-?\d+)(?:/(\d+))?\s*$', re.M),
    IND: re.compile(r'^delta \(mine\)\s*= (-?\d+)/(\d+)\s*$', re.M),
}


def command(prog, cert, nproc):
    cmd = [sys.executable, os.path.join('verify', prog), os.path.join('certificates', cert)]
    if prog == IND:
        cmd += ['--nproc', str(nproc)]
    return cmd


def start(prog, cert, nproc):
    return (prog, cert, time.time(),
            subprocess.Popen(command(prog, cert, nproc), cwd=ROOT, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True))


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
    print('  %-26s %-22s delta = %d/2^%d   [%.1f s]' % (
        prog, cert, delta.numerator, delta.denominator.bit_length() - 1, dt), flush=True)
    assert delta.denominator == 1 << (delta.denominator.bit_length() - 1)
    return delta


def truncated(x, places):
    s = x.numerator * 10 ** places // x.denominator
    return '%d.%0*d' % (s // 10 ** places, places, s % 10 ** places)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--nproc', type=int, default=4)
    ap.add_argument('--save-logs', default=None, metavar='DIR')
    args = ap.parse_args()
    if not 1 <= args.nproc <= 8:
        raise SystemExit('--nproc must be between 1 and 8')
    progs = [V2] if args.quick else [V2, V1, IND]
    t_start = time.time()
    print('Python %s' % sys.version.split()[0])
    print('running %s on %d certificates' % (', '.join(progs), len(CERTS)), flush=True)

    results = {}                      # (prog, cert) -> delta
    slow = None
    if not args.quick:                # slowest single-process job goes first, in the background
        slow = start(V1, CERTS[-1], args.nproc)
    for cert in CERTS:
        for prog in progs:
            if slow is not None and (prog, cert) == (slow[0], slow[1]):
                continue
            results[(prog, cert)] = finish(start(prog, cert, args.nproc), args.save_logs)
    if slow is not None:
        results[(slow[0], slow[1])] = finish(slow, args.save_logs)

    print()
    print('%-3s %-10s %-34s %-13s %s' % ('N', 'T', 'delta (exact)', 'delta', 'T(1 - delta/(1 - 2T/3)), truncated'))
    for cert in CERTS:
        data = json.load(open(os.path.join(ROOT, 'certificates', cert)))
        T = Fraction(data['T'][0], data['T'][1])
        stored = Fraction(data['delta'][0], data['delta'][1])
        deltas = {results[(prog, cert)] for prog in progs}
        if len(deltas) != 1:
            raise SystemExit('FAILED: the checkers disagree on delta for %s' % cert)
        delta = deltas.pop()
        if delta != stored:
            raise SystemExit('FAILED: delta differs from the field stored in %s' % cert)
        assert 0 < T < Fraction(3, 2) and 0 <= delta < 1 - 2 * T / 3
        const = T * (1 - delta / (1 - 2 * T / 3))
        print('%-3d %-10s %-34s %-13.6e %s' % (
            data['N'], '%d/%d' % (T.numerator, T.denominator),
            '%d/2^%d' % (delta.numerator, delta.denominator.bit_length() - 1),
            float(delta), truncated(const, 12)))
    print()
    print('ALL CHECKS PASSED: %d runs, %d program(s) agree exactly on every delta, and each delta equals the'
          % (len(results), len(progs)))
    print('value stored in its certificate.  Total wall-clock time %.1f s.' % (time.time() - t_start))


if __name__ == '__main__':
    main()
