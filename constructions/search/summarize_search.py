#!/usr/bin/env python3
"""
summarize_search.py -- tabulate the stored results of the numerical pattern search (upper-bound side).

Standard library only.  Written for this repository; it only reads the files in results/ and logs/.

    python3 constructions/search/summarize_search.py

What the stored files are.  A "pattern" is a graph S on k parts, possibly with loops.  core.py minimises,
by multi-start local optimisation (SLSQP), the largest triangle degree sum of a weighted blow-up of S:
part weights x_i >= 0 summing to 1, a density F_ij in [0,1] on every pair ij of S (a loop ii stands for a
quasirandom graph of density F_ii inside part i), subject to the normalised edge density
(1/2) sum_ij x_i F_ij x_j  being at least  1/4 + 1e-6.  Each record of results/res_k*.json.gz holds one
pattern and the best value "T" found for it (with the minimiser x, F).  These numbers are local optima
found by a floating-point solver: they are evidence, not proofs, and "no pattern below the butterfly
value" means "none was found".  results/res_missing_k7_k8.json holds the supplementary run of
fill_missing.py for the 11 + 180 patterns on 7 and 8 parts that have no record in the original files.

Because of the margin 1e-6 in the density constraint, the optimised butterfly blow-up evaluates to about
1.4638858887 in these files rather than to its limit value y0 = 1.4638772270 (see ../butterfly_optimum.py);
the solver accepts a point when the density constraint is violated by at most 1e-9, which can lower a
reported value by about 9e-9.
"""
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = [
    ('res_k3_loops.json.gz', 3, 'all graphs, all loop sets'),
    ('res_k4_loops.json.gz', 4, 'all graphs, all loop sets'),
    ('res_k5_loops.json.gz', 5, 'all graphs, all loop sets'),
    ('res_k6_loops.json.gz', 6, 'all graphs, all loop sets'),
    ('res_k7.json.gz', 7, 'all graphs, no loops'),
    ('res_k8.json.gz', 8, 'all graphs, no loops'),
]
BUTTERFLY_EDGES = 6        # the butterfly pattern: 5 parts, 6 pairs, no loops


def is_butterfly(rec):
    """True iff the record is the 5-part butterfly pattern (two triangles sharing one part, no loops)."""
    if rec['k'] != 5 or rec.get('loops') or len(rec['edges']) != BUTTERFLY_EDGES:
        return False
    deg = [0] * 5
    for a, b in rec['edges']:
        deg[a] += 1
        deg[b] += 1
    return sorted(deg) == [2, 2, 2, 2, 4]


def main():
    print('%-2s %-26s %9s %14s %12s %12s %12s' % (
        'k', 'patterns', 'records', 'min value', '< 1.463885', '< 1.46390', '< 1.46420'))
    total = 0
    overall = None
    ref = None
    for name, k, what in FILES:
        with gzip.open(os.path.join(HERE, 'results', name), 'rt') as fh:
            recs = json.load(fh)
        assert all(r['k'] == k for r in recs)
        vals = sorted(r['T'] for r in recs)
        total += len(recs)
        overall = vals[0] if overall is None else min(overall, vals[0])
        for r in recs:
            if is_butterfly(r):
                ref = r['T']
        print('%-2d %-26s %9d %14.10f %12d %12d %12d' % (
            k, what, len(recs), vals[0], sum(v < 1.463885 for v in vals),
            sum(v < 1.4639 for v in vals), sum(v < 1.4642 for v in vals)))
    with open(os.path.join(HERE, 'results', 'res_missing_k7_k8.json')) as fh:
        sup = json.load(fh)
    for k in (7, 8):
        recs = [r for r in sup if r['k'] == k]
        assert all(r['T'] is not None for r in recs)
        vals = sorted(r['T'] for r in recs)
        total += len(recs)
        overall = min(overall, vals[0])
        print('%-2d %-26s %9d %14.10f %12d %12d %12d' % (
            k, 'supplementary run (*)', len(recs), vals[0], sum(v < 1.463885 for v in vals),
            sum(v < 1.4639 for v in vals), sum(v < 1.4642 for v in vals)))
    print('(*) patterns with a triangle for which the original run stored no record; see fill_missing.py')
    print()
    print('records in total (one per pattern containing a triangle): %d' % total)
    print('smallest value over all records:                         %.10f' % overall)
    print('value stored for the butterfly pattern itself (k = 5):   %.10f' % ref)
    print('difference:                                              %.1e' % (ref - overall))
    print()
    for log in ('log_families.txt', 'log_rand9.txt'):
        print('--- logs/%s' % log)
        with open(os.path.join(HERE, 'logs', log)) as fh:
            for line in fh:
                print('   ' + line.rstrip().replace('np.float64(', '').replace(')])', ']').replace('),', ','))


if __name__ == '__main__':
    main()
