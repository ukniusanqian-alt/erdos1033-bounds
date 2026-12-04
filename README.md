# A certified lower bound for Erdős Problem #1033

Let `h(n)` be the largest `h` such that every graph on `n` vertices with more than `n²/4` edges contains
a triangle whose three vertex degrees sum to at least `h` (Bollobás–Erdős;
[Erdős Problem #1033](https://www.erdosproblems.com/1033)).

**Claim.** `liminf h(n)/n ≥ 1.45310472`.

The proof is a flag-algebra inequality on 7-vertex graphs, given as a certificate with integer data
that is checked in exact rational arithmetic, together with an elementary vertex-deletion lemma.
The full argument is in [`note/erdos1033.pdf`](note/erdos1033.pdf) (source: `note/erdos1033.tex`).

**This is not the strongest lower bound that has been claimed.** On 2 December 2026, while this
repository was being prepared, L. Eriksson made public a
[preprint](https://airr.science/papers/ARR-2026-4T0M5SNG8C9DWSBK/) and a
[repository](https://github.com/lluiseriksson/erdos-1033-triangle-degree-sum) claiming
`h(n) ≥ (117/80) n = 1.4625 n` for large `n`, with exact certificates. If that claim is correct, it
supersedes the constant proved here. We have not verified it. See the next section.

**Status.** The certificates, the proofs, the checkers and the note were produced by an AI system
(Claude Fable 5.2, Anthropic, running in Claude Code, operated by the GitHub user `ukniusanqian-alt`).
No human mathematician has checked the argument. See [Provenance and limitations](#provenance-and-limitations).

## What is and is not claimed

| | constant | source | status |
|---|---|---|---|
| lower bound, peer-reviewed literature | `21/16 = 1.3125` | Fan, J. Graph Theory 12 (1988) 249–263 | published |
| lower bound, announced | `~1.45016`, then `~1.4525` | forum user RealBelgian, 1 and 7 August 2026 | no proof or certificate found |
| lower bound, claimed elsewhere (7 vertices) | `117/80 = 1.4625` | L. Eriksson, preprint and repository, 2 December 2026 | certificates public; not peer reviewed; **not verified by us** |
| lower bound, claimed elsewhere (6 vertices) | `2911/2000 = 1.4555` | same | same |
| lower bound, claimed elsewhere (6 vertices) | `1447/1000 = 1.447` | R. Arun, [repository](https://github.com/rohanarun/erdos-1033-triangle-degree), 4 December 2026 | certificate public; not peer reviewed; **not verified by us** |
| **lower bound, this repository (7 vertices)** | **`1.45310472`** | `certificates/cert_N7_T14535.json` | checked by three programs; no human check |
| lower bound, this repository (6 vertices) | `1.43598431` | `certificates/cert_N6_T14372.json` | same |
| lower bound, this repository (5 vertices) | `1.40195724` | `certificates/cert_N5_T14060.json` | same |
| upper bound, explicit instance checked here | `385/263 = 1.4638783…` (for `n = 3682t`) | `constructions/` | integer check and Lean |
| upper bound, prior work | `1.4638772269…` | butterfly blow-up: forum user rickyc with GPT-5.5 Pro (27 June 2026), optimised by Wouter CvB (27 July 2026) | proof sketch |
| older upper bound | `2(√3 − 1) = 1.4641016…` | Erdős–Laskar 1985 | published |

* **We make no claim of priority, and our constant is not the largest claimed.** The constants in
  Eriksson's preprint are larger than ours at the same number of vertices (`1.4555` against `1.4360`
  on 6 vertices, `1.4625` against `1.4531` on 7). From reading its README and verifier (we did not run
  it), its certificates also use the hypothesis "more than `n²/4` edges" inside the flag computation
  and conclude that the triangle density tends to zero, after which a stability lemma gives the
  bound; our Theorem A uses only the degree-sum hypothesis and bounds the edge density. We express no
  opinion on the correctness of that preprint or of Arun's manuscript.
* **Earlier announcement.** On the
  [forum thread of the problem](https://www.erdosproblems.com/forum/thread/1033) the user RealBelgian
  wrote on 1 August 2026: "I have improved Fan's lower bound using flag algebra (to ~1.45016). […] A
  note/paper will follow later." and on 7 August 2026: "I have improved the lower bound a bit more, to
  ~1.4525. This is likely still not sharp. […]". We found no proof, certificate, code or paper for these
  announcements (thread and user page read on 24 November and 4 December 2026; arXiv and GitHub
  searched on 4 December 2026).
* **What this repository offers** is an independent argument written out in full (a density theorem
  for all graphs whose triangles have small degree sum, plus a deletion lemma), with explicit error
  terms, and certificates that three programs check exactly. The work was done independently of the
  two December repositories and was not public before them.
* **The upper bound is not changed.** The explicit graph family in `constructions/` is an integer
  instance of the known butterfly construction.
* The statement that the true constant is `1.4638772269…` is a **conjecture**; it was suggested on the
  forum by rickyc. The pattern search in `constructions/search/` is numerical evidence, not proof.

## The three certificates

| N | T | δ (exact) | δ | certified `liminf h(n)/n ≥ T(1 − δ/(1 − 2T/3))` |
|---|---|---|---|---|
| 5 | 703/500 | 27882918176210589741207 / 2^87 | 1.801891e-04 | 1.401957245886… |
| 6 | 3593/2500 | 5480006260860675792995 / 2^87 | 3.541371e-05 | 1.435984317245… |
| 7 | 2907/2000 | 2609081574210179922539 / 2^88 | 8.430397e-06 | 1.453104723148… |

For N = 7 the bound is exactly
`3485284503741740570654534193819 / 2398508826115424282617053184000`.

`δ` is defined in Definition 2.3 of the note: it is the maximum, over all graphs `H` on `N` vertices,
of an explicit rational number `val(H)` built from the certificate. Theorem A of the note (Section 3)
says that a graph in which every triangle has degree sum at most `T·n` has edge density at most
`1/2 + δ + O(1/n)`; Lemma R (Section 4) converts this into the bound in the last column.

## Verify it yourself

Requirements: Python ≥ 3.8, standard library only. No floating point is used in the checks.

### Quick check (about 6 seconds, one core)

```
$ python3 verify_all.py --quick
Python 3.15.0
running verify_flag_cert_v2.py on 3 certificates
  verify_flag_cert_v2.py     cert_N5_T14060.json    delta = 27882918176210589741207/2^87   [0.0 s]
  verify_flag_cert_v2.py     cert_N6_T14372.json    delta = 5480006260860675792995/2^87   [0.2 s]
  verify_flag_cert_v2.py     cert_N7_T14535.json    delta = 2609081574210179922539/2^88   [5.4 s]

N   T          delta (exact)                      delta         T(1 - delta/(1 - 2T/3)), truncated
5   703/500    27882918176210589741207/2^87       1.801891e-04  1.401957245886
6   3593/2500  5480006260860675792995/2^87        3.541371e-05  1.435984317245
7   2907/2000  2609081574210179922539/2^88        8.430397e-06  1.453104723148

ALL CHECKS PASSED: 3 runs, 1 program(s) agree exactly on every delta, and each delta equals the
value stored in its certificate.  Total wall-clock time 5.6 s.
```

### Full check (all three programs on all three certificates; under two minutes here)

```
$ python3 verify_all.py
Python 3.15.0
running verify_flag_cert_v2.py, verify_flag_cert.py, verify_independent.py on 3 certificates
  verify_flag_cert_v2.py     cert_N5_T14060.json    delta = 27882918176210589741207/2^87   [0.1 s]
  verify_flag_cert.py        cert_N5_T14060.json    delta = 27882918176210589741207/2^87   [0.1 s]
  verify_independent.py      cert_N5_T14060.json    delta = 27882918176210589741207/2^87   [0.3 s]
  verify_flag_cert_v2.py     cert_N6_T14372.json    delta = 5480006260860675792995/2^87   [0.3 s]
  verify_flag_cert.py        cert_N6_T14372.json    delta = 5480006260860675792995/2^87   [0.9 s]
  verify_independent.py      cert_N6_T14372.json    delta = 5480006260860675792995/2^87   [1.0 s]
  verify_flag_cert_v2.py     cert_N7_T14535.json    delta = 2609081574210179922539/2^88   [5.2 s]
  verify_independent.py      cert_N7_T14535.json    delta = 2609081574210179922539/2^88   [89.4 s]
  verify_flag_cert.py        cert_N7_T14535.json    delta = 2609081574210179922539/2^88   [97.1 s]

N   T          delta (exact)                      delta         T(1 - delta/(1 - 2T/3)), truncated
5   703/500    27882918176210589741207/2^87       1.801891e-04  1.401957245886
6   3593/2500  5480006260860675792995/2^87        3.541371e-05  1.435984317245
7   2907/2000  2609081574210179922539/2^88        8.430397e-06  1.453104723148

ALL CHECKS PASSED: 9 runs, 3 program(s) agree exactly on every delta, and each delta equals the
value stored in its certificate.  Total wall-clock time 97.1 s.
```

Both transcripts are real output of 4 December 2026 from the machine on which this repository was
prepared (an Apple Silicon Mac that was running another computation at the same time; the full check
uses at most five processes). An earlier full run on the same machine under heavier load, on
24 November 2026, took 215 s. The raw output of each of the nine runs is in `verify/logs/`. The 5-
and 6-vertex certificates can be checked by all three programs in under five seconds in total.

Each program can also be run on its own:

```
python3 verify/verify_flag_cert_v2.py certificates/cert_N7_T14535.json
python3 verify/verify_flag_cert.py    certificates/cert_N7_T14535.json
python3 verify/verify_independent.py  certificates/cert_N7_T14535.json --nproc 4
```

### What the programs check

A certificate is valid input for Theorem A if (1) every matrix `Q`, `R` is positive semidefinite,
(2) every multiplier `λ_F` is nonnegative, (3) every triple `tri` is a triangle of its type, and
(4) `δ` is the maximum of `val(H)` over **all** graphs on `N` vertices. The programs establish
(1) by rebuilding each matrix as `L·Lᵀ` from the integer matrix `L` in the file, (2) and (3) by
inspection, and (4) by enumerating, for every `H`, all the embeddings and vertex subsets in the
definition of `val(H)` with integer and rational arithmetic.

| program | written by | graph list | notes |
|---|---|---|---|
| `verify/verify_flag_cert.py` | the instance that produced the certificates | list in the file, checked complete by orbit counting | its docstring contains the first version of the proofs; the note supersedes it |
| `verify/verify_flag_cert_v2.py` | same instance | same | per-graph organisation, fastest |
| `verify/verify_independent.py` | a separate referee instance, from the definitions, without reading the other two | regenerated from scratch; the list in the file is only compared | also tests positive semidefiniteness by exact elimination and rejects unknown fields |

`verify_all.py` (written when the repository was assembled) only runs these programs, compares the
fractions they print with each other and with the `delta` field of the certificate, and evaluates
`T(1 − δ/(1 − 2T/3))` exactly. The three checkers are byte-for-byte copies of the files that were
refereed; their SHA-256 digests and those of the certificates are:

```
5763194f888a8bc9445943394d5f65c1dc658c17fa6c8bda268fa2355969f1cb  certificates/cert_N5_T14060.json
41ad7f9d78835b8d36b1c218bee50ad0e4564c0d52422003ac6f0f9a23fa81d0  certificates/cert_N6_T14372.json
9a0c2a3c381f5feaa097ce2254ebe63920000bd1db0930aca0fd80ced9dd54cb  certificates/cert_N7_T14535.json
747340cc67c5f6dd33396da7f9d8d2534ba6e661c666e5082f293ad9620cd701  verify/verify_flag_cert.py
eafa6d2a0dd61f413c3c291d1ab514b71e0304ea0d839dd7e74008903c6df27d  verify/verify_flag_cert_v2.py
4584b13ddbf0fcaba0dd3bfaeec7c56e0b297080f555bae5152cfaf49239639d  verify/verify_independent.py
```

Two remarks on the docstring of `verify/verify_flag_cert.py`, which is kept unchanged: it calls the
multipliers `lam_F` "integers" (they are the integers in the file divided by `2^44`), and its step (b)
states the error term with a constant that is valid only for `n ≥ s + 2u²`. Both points were raised by
the referee and are corrected in the note.

### Certificate file format

Each file in `certificates/` is one JSON object.

| field | meaning |
|---|---|
| `version` | `2` |
| `N` | number of vertices of the graphs |
| `T` | `[numerator, denominator]` of the degree-sum threshold |
| `bits` | `44`; matrices are scaled by `2^(2·bits)`, multipliers by `2^bits` |
| `graphs` | one graph per isomorphism class on `N` vertices, each as `N` adjacency bit masks (bit `j` of entry `i` is set iff `i ~ j`) |
| `std` | sum-of-squares blocks `{level, s, u, sigma, L}`: type `sigma` on `s` labelled vertices, flags with `u` unlabelled vertices, `s + 2u = level = N`, and `Q = L·Lᵀ / 2^88` |
| `lin` | nonnegative integers; `λ_F = lin[F] / 2^44` for the flags `F` with the triangle as type and `N − 4` unlabelled vertices |
| `psd` | multiplier blocks `{s, sigma, tri, L}`: type `sigma` on `s = N − 3` labelled vertices, `tri` a triangle of it, flags with one unlabelled vertex, `R = L·Lᵀ / 2^88` |
| `delta` | `[numerator, denominator]` claimed by the producer (recomputed by the checkers) |

Conventions: vertices and labels are numbered from 0. The *code* of a graph on an ordered tuple
`(v_0, …, v_{m−1})` has bit `r` set iff the `r`-th pair `(a, b)`, `a < b`, in lexicographic order
`(0,1), (0,2), …, (0,m−1), (1,2), …` is an edge. `sigma` is the code of the type on its labels. The
canonical code of a flag is the minimum over the orderings of its unlabelled vertices of the code of
(labelled vertices in order, then the unlabelled ones); the flags of a type are indexed in increasing
order of canonical code, and this indexes the rows and columns of `L·Lᵀ` and the list `lin`.

## Repository layout

```
note/erdos1033.tex, erdos1033.pdf   the mathematical note
certificates/                       the three certificates (JSON)
verify/                             three exact checkers, their logs, error_constants.py
verify_all.py                       runs all checkers on all certificates
constructions/
  verify_upper_3682.py              exact check of the explicit graph family n = 3682 t
  Erdos1033Better.lean              Lean 4 / Mathlib proof for the same family
  butterfly_optimum.py              the constant 1.4638772269… to 40 places; checks the formulas of the cited note
  search/                           numerical pattern search (scripts, stored results, logs, summary)
LICENSE                             Apache-2.0
```

## The upper-bound side (`constructions/`)

Nothing here improves the known upper bound.

**Explicit instance.** For every `t ≥ 1` there is a graph on `n = 3682t` vertices with
`3389282 t²` edges (`4E − n² = 4t² > 0`) in which every triangle has degree sum exactly `5390t`;
`5390/3682 = 385/263 = 1.4638783…`. Standard library only, under a minute (14 s in the run below):

```
$ python3 constructions/verify_upper_3682.py
closed-form identities OK:  n = 3682 t, E = 3389282 t^2, 4E - n^2 = 4 t^2, triangle sum = 5390 t
t = 1: n = 3682, E = 3389282, 4E - n^2 = 4, all degrees as claimed
        triangles: 267771336, types ['abc', 'ade'], max degree sum = 5390 = 5390 t
VERIFIED: ratio = 5390/3682 = 385/263 ~ 1.4638783270
```

`constructions/Erdos1033Better.lean` proves the same for all `t ≥ 1` (`butterfly_family`) and derives
the negation of `h(n) ≥ (2(√3−1) − o(1))n` in the form stated in
[Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/1033.lean)
(`erdos_1033`). The file has no `sorry`. While this repository was prepared (24 November and again
4 December 2026) it was compiled, with no errors and three linter warnings, by Lean 4.35.0 against a
prebuilt Mathlib `v4.35.0` (commit `56a005855ea1`); `#print axioms` reports `propext`, `Classical.choice`, `Quot.sound` for
`butterfly_family`, `erdos_1033` and `ratio_lt`. No Lake project is included: to check the file, place
it in a project that depends on Mathlib and run `lake env lean Erdos1033Better.lean`. Its header refers
to an earlier file `Erdos1033.lean` (same shape, `n = 668t`, ratio `978/668`), which is not part of this
repository.

**The optimised constant.** Standard library only:

```
$ python3 constructions/butterfly_optimum.py
P is squarefree; number of distinct real roots: 3
  roots per interval: (-inf, 0]: 0,  (0, 1.463]: 0,  (1.463, 1.464]: 1,  (1.464, 1.465]: 1,  (1.465, 1.469]: 1,  (1.469, inf]: 0
smallest positive real root  y0 = 1.4638772269613257139275579560532124000406...  (truncated; exact bisection)
parameters from the formulas of the cited note (8 places):
  x_a = 0.42727843  x_b = 0.24709063  x_c = 0.07094347  x_d = x_e = 0.12734373   f_ac = 0.43512057  f_de = 0.30104858
  |edge density (edges / n^2) - 1/4|          = 1.7e-68
  |deg_a + deg_b + deg_c - y0|  (triangle abc) = 1.5e-67
  |deg_a + deg_d + deg_e - y0|  (triangle ade) = 1.5e-67
comparison of constants (all comparisons below are exact rational or integer comparisons):
  385/263 - y0                      = 1.100e-06   (explicit instance verify_upper_3682.py / Erdos1033Better.lean)
  7319648303/5000000000 = 1.4639296606  (first butterfly-type construction, forum post of 27 June 2026)
  2(sqrt(3) - 1)        = 1.4641016151  (Erdos-Laskar construction); 7319648303/5000000000 is smaller
  y0 - 1.45310472                   = 0.010773   (gap to the lower bound certified in this repository)
  1.45310472 - 21/16                = 0.140605   (improvement over Fan 1988)
```

This confirms the numerical value of the constant and that the closed formulas of
[Wouter CvB's note](https://woutercvb.github.io/Erdos1033_smalloptimization.pdf) give edge density 1/4
and equal degree sums. It does not prove that the butterfly shape is optimal.

**Pattern search (numerical evidence only).** `constructions/search/` contains the scripts and the
stored results of a multi-start local optimisation over blow-up patterns: all patterns on at most 8
parts (with loops for at most 6 parts), twelve structured families with 7 to 11 parts, and 23,209
random patterns with 9 or 10 parts. Summary from the stored results (standard library only):

```
$ python3 constructions/search/summarize_search.py
k  patterns                     records      min value   < 1.463885    < 1.46390    < 1.46420
3  all graphs, all loop sets         29   1.4641085433            0            0           17
4  all graphs, all loop sets        169   1.4638858886            0            6          129
5  all graphs, all loop sets       1074   1.4638858885            0          156          918
6  all graphs, all loop sets       9946   1.4638858870            0         2703         9131
7  all graphs, no loops             926   1.4638858886            0          392          926
8  all graphs, no loops           11756   1.4638858857            0         6709        11751
7  supplementary run (*)             11   1.4638858886            0            1           11
8  supplementary run (*)            180   1.4638858886            0            6          180
(*) patterns with a triangle for which the original run stored no record; see fill_missing.py

records in total (one per pattern containing a triangle): 24091
smallest value over all records:                         1.4638858857
value stored for the butterfly pattern itself (k = 5):   1.4638858886
difference:                                              2.9e-09
```

(the script then prints the logs of the structured families and of the random search). How to read
this: the searches impose edge density `≥ 1/4 + 10⁻⁶` in the normalisation `edges/n²`, so the
butterfly evaluates to `1.4638858886` rather than `1.4638772270`, and the solver's feasibility
tolerance (`10⁻⁹`) can lower a value by about `9·10⁻⁹`. No pattern gave a value below the butterfly's
beyond that tolerance. Limitations: these are local optimisations from random starts; the original run
left 11 + 180 patterns on 7 and 8 parts without a record, which were re-run when this repository was
prepared (`fill_missing.py`, rows marked `(*)`); and for five 8-part patterns the best value found is
worse than the Erdős–Laskar value that every pattern with a triangle can attain, so the search does not
always find a pattern's optimum.

To re-run the search you need `numpy`, `scipy` and `networkx` (not needed for anything else here):

```
cd constructions/search
python3 enum_small.py 5 1 40 res_k5_loops.json 4   # k = 5 parts, with loops, 40 starts, 4 processes
python3 enum_small.py 7 0 40 res_k7.json 4         # k = 7, no loops
python3 gen8.py && python3 enum8.py 40 4 res_k8.json   # k = 8 (the stored run took 2273 s, see logs/log_k8.txt)
python3 fill_missing.py 4                          # the supplementary run
python3 families.py ; python3 rand9.py 600 4       # structured families; time-boxed random search
```

`int_family.py` is the script that found the integer parameters of the explicit instance. The files
`results/res_k*.json.gz` are gzip-compressed copies of the original result files.

## Provenance and limitations

* The certificate search, the proofs of Theorem A and Lemma R, the checkers and the note were produced
  by Claude Fable 5.2 (Anthropic) running in Claude Code, operated by the GitHub user
  `ukniusanqian-alt`.
* The exact value of `δ` for each certificate was computed by three programs: two written by the
  instance that produced the certificates, and one written independently, from the mathematical
  definitions, by a separate referee instance. All three give the same `δ` as exact fractions.
* The two proofs were read line by line by that referee instance. Its presentational corrections are
  incorporated in the note (Section 7 lists them).
* **No human mathematician has checked the argument.**
* The result is not formalised in a proof assistant. A Lean formalisation of the 5-vertex certificate
  is in progress. (The Lean file in `constructions/` concerns only the upper-bound construction.)
* A computation on 8-vertex graphs is in progress; no result from it is used or claimed here.
* A stronger lower bound (`1.4625`) was claimed elsewhere on 2 December 2026; we have not verified
  it (see above).
* The three checkers are all Python programs written by instances of the same model.
* The upper-bound side is unchanged from prior work; the pattern search is numerical evidence only.
* Attribution and bibliographic data were checked against the sources on 24 November 2026 and again
  on 4 December 2026; what could be read only as an abstract or bibliographic record is listed in
  Section 7 of the note.

## Licence

Code and data files in this repository are released under the Apache License 2.0 (see `LICENSE`).
The text of the note (`note/erdos1033.tex` and `note/erdos1033.pdf`) is released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## References

Full references are in the note. Problem page: T. F. Bloom, Erdős Problem #1033,
<https://www.erdosproblems.com/1033>. Forum thread: <https://www.erdosproblems.com/forum/thread/1033>.
