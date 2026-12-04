# A certified lower bound for Erdős Problem #1033

Let `h(n)` be the largest `h` such that every graph on `n` vertices with more than `n²/4` edges contains
a triangle whose three vertex degrees sum to at least `h` (Bollobás–Erdős;
[Erdős Problem #1033](https://www.erdosproblems.com/1033)).

**Claims.**

1. `liminf h(n)/n ≥ 1.46185483`, from an 8-vertex flag-algebra certificate with integer data that is
   checked in exact arithmetic, together with an elementary vertex-deletion lemma. Smaller
   certificates on 7, 6 and 5 vertices give `1.45310472`, `1.43598431` and `1.40195724`.
2. `h(n) ≥ (7/5) n` for every `n ≥ 2000`. This is proved in Lean 4 / Mathlib in a separate repository,
   [ukniusanqian-alt/erdos1033-lower-lean](https://github.com/ukniusanqian-alt/erdos1033-lower-lean)
   (commit `abba900d9e1e45e0423faaaca823772704543bd2`), from the 5-vertex certificate of this
   repository.

The full argument is in [`note/erdos1033.pdf`](note/erdos1033.pdf) (source: `note/erdos1033.tex`).

**This is not the strongest lower bound that has been claimed.** On 2 December 2026, while this
repository was being prepared, L. Eriksson made public a
[preprint](https://airr.science/papers/ARR-2026-4T0M5SNG8C9DWSBK/) and a
[repository](https://github.com/lluiseriksson/erdos-1033-triangle-degree-sum) claiming
`h(n) ≥ (117/80) n = 1.4625 n` for large `n`, with exact certificates checked outside a proof
assistant, and `h(n) ≥ (663/500) n` for `n ≥ 4.2·10⁷` with a proof in Lean. If the first claim is
correct, it supersedes claim 1 (our constant is smaller by `6.5·10⁻⁴`). We have verified neither.
To our knowledge `7/5` is the largest constant with a complete proof in a proof assistant, and
`117/80` is the largest constant claimed overall. We claim no priority.

**Status.** The certificates, the proofs, the checkers, the Lean formalisation and the note were
produced by an AI system (Claude Fable 5.2, Anthropic, running in Claude Code, operated by the GitHub
user `ukniusanqian-alt`). No human mathematician has checked the arguments. The amount of checking
differs between the certificates: see [which program checked what](#what-the-programs-check) and
[Provenance and limitations](#provenance-and-limitations).

## What is and is not claimed

| | constant | source | status |
|---|---|---|---|
| lower bound, peer-reviewed literature | `21/16 = 1.3125` | Fan, J. Graph Theory 12 (1988) 249–263 | published |
| lower bound, announced | `~1.45016`, then `~1.4525` | forum user RealBelgian, 1 and 7 August 2026 | no proof or certificate found |
| lower bound, claimed elsewhere (7 vertices) | `117/80 = 1.4625` | L. Eriksson, preprint and repository, 2 December 2026 | certificates public; not peer reviewed; **not verified by us** |
| lower bound, claimed elsewhere (6 vertices) | `2911/2000 = 1.4555` | same | same |
| lower bound, claimed elsewhere (Lean) | `663/500 = 1.326` for `n ≥ 4.2·10⁷` | same | reported as proved in Lean; **not verified by us** |
| lower bound, claimed elsewhere (6 vertices) | `1447/1000 = 1.447` | R. Arun, [repository](https://github.com/rohanarun/erdos-1033-triangle-degree), 4 December 2026 | certificate public; not peer reviewed; **not verified by us** |
| **lower bound, this repository (8 vertices)** | **`1.46185483`** | `certificates/cert_N8_T146186.json` | checked by two programs (not by the referee's); no human check |
| lower bound, this repository (7 vertices) | `1.45310472` | `certificates/cert_N7_T14535.json` | checked by four programs, one of them the referee's; no human check |
| lower bound, this repository (6 vertices) | `1.43598431` | `certificates/cert_N6_T14372.json` | same |
| lower bound, this repository (5 vertices) | `1.40195724` | `certificates/cert_N5_T14060.json` | same |
| **lower bound, formal proof** | **`7/5` for `n ≥ 2000`** | [erdos1033-lower-lean](https://github.com/ukniusanqian-alt/erdos1033-lower-lean) | checked by the Lean kernel; registered as [PALOMAR-2026-12-04-000048](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-04-000048); statement submitted to Formal Conjectures ([PR 9250](https://github.com/google-deepmind/formal-conjectures/pull/9250), open) |
| upper bound, explicit instance checked here | `385/263 = 1.4638783…` (for `n = 3682t`) | `constructions/` | integer check and Lean |
| upper bound, prior work | `1.4638772269…` | butterfly blow-up: forum user rickyc with GPT-5.5 Pro (27 June 2026), optimised by Wouter CvB (27 July 2026) | proof sketch |
| older upper bound | `2(√3 − 1) = 1.4641016…` | Erdős–Laskar 1985 | published |

* **We make no claim of priority, and our constant is not the largest claimed.** The constants in
  Eriksson's preprint are larger than ours at the same number of vertices (`1.4555` against `1.4360`
  on 6 vertices, `1.4625` against `1.4531` on 7), and our 8-vertex constant is still below his
  7-vertex one. From reading its README and verifier (we did not run it), its certificates also use
  the hypothesis "more than `n²/4` edges" inside the flag computation and conclude that the triangle
  density tends to zero, after which a stability lemma gives the bound; our density theorem uses only
  the degree-sum hypothesis and bounds the edge density. We express no opinion on the correctness of
  that preprint or of Arun's manuscript. We have not carried out our computation in that stronger
  formulation.
* **Earlier announcement.** On the
  [forum thread of the problem](https://www.erdosproblems.com/forum/thread/1033) the user RealBelgian
  wrote on 1 August 2026: "I have improved Fan's lower bound using flag algebra (to ~1.45016). […] A
  note/paper will follow later." and on 7 August 2026: "I have improved the lower bound a bit more, to
  ~1.4525. This is likely still not sharp. […]". We found no proof, certificate, code or paper for these
  announcements (thread and user page read on 24 November and 4 December 2026; arXiv and GitHub
  searched on 4 December 2026).
* **What this repository offers** is an independent argument written out in full (a density theorem
  for all graphs whose triangles have small degree sum, in a version with explicit error terms and in
  an exact version without error term, plus a deletion lemma), certificates that several programs
  check exactly, and the source of the formally proved bound `7n/5`. The work was done independently
  of the two December repositories.
* **The upper bound is not changed.** The explicit graph family in `constructions/` is an integer
  instance of the known butterfly construction.
* The statement that the true constant is `1.4638772269…` is a **conjecture**; it was suggested on the
  forum by rickyc. The pattern search in `constructions/search/` is numerical evidence, not proof.

## The four certificates

| N | T | δ (exact) | δ | certified `liminf h(n)/n ≥ T(1 − δ/(1 − 2T/3))` | checked by |
|---|---|---|---|---|---|
| 5 | 703/500 | 27882918176210589741207 / 2^87 | 1.801891e-04 | 1.401957245886… | 4 programs |
| 6 | 3593/2500 | 5480006260860675792995 / 2^87 | 3.541371e-05 | 1.435984317245… | 4 programs |
| 7 | 2907/2000 | 2609081574210179922539 / 2^88 | 8.430397e-06 | 1.453104723148… | 4 programs |
| 8 | 73093/50000 | 1899459732928712209 / (2^79·35) | 8.978264e-08 | 1.461854838110… | 2 programs |

For N = 8 the bound is exactly
`73722941889096159013790543873777 / 50431096143861515166102323200000`.

`δ` is defined in Definition 2.3 of the note: it is the maximum, over all graphs `H` on `N` vertices,
of an explicit rational number `val(H)` built from the certificate. Theorem A of the note (Section 3)
says that a graph in which every triangle has degree sum at most `T·n` has edge density at most
`1/2 + δ + O(1/n)`; Proposition 3.3 gives the exact form `e(G) ≤ (1/4 + δ/2) n²`; Lemma R (Section 4)
converts either into the bound in the last column. The 8-vertex search tried only a few values of
`T` and was still running when this was written, so `1.46185483` is not claimed to be the best
constant obtainable from this formulation on 8 vertices.

## The formal proof of `7n/5`

```lean
theorem Erdos1033.erdos_1033.variants.seven_fifths (n : ℕ) (hn : 2000 ≤ n)
    (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (hG : n ^ 2 < 4 * G.edgeFinset.card) :
    ∃ t, G.IsNClique 3 t ∧ 7 * n ≤ 5 * ∑ v ∈ t, G.degree v
```

The Lean development is in
[ukniusanqian-alt/erdos1033-lower-lean](https://github.com/ukniusanqian-alt/erdos1033-lower-lean)
(Lean 4.35.0, Mathlib v4.35.0), not in this repository. It uses `certificates/cert_N5_T14060.json`
(`T = 703/500`), checks the certificate inequality for all 1024 labelled graphs on five vertices by
kernel evaluation (no `native_decide`), proves the density statement by summing over **all** maps
from a 5-element set to the vertex set, injective or not, which makes the inequality exact
(`e ≤ (1/4 + 1/10000) m²`, no error term, no "−6" correction), and concludes with the vertex-deletion
argument (`η = 3/100`, `s₀ = 1/250`) and Mantel's theorem. The main theorem depends only on the axioms
`propext`, `Classical.choice`, `Quot.sound`; we confirmed this list by loading the compiled
development with Lean 4.35.0 (without rebuilding it). The mathematics is Proposition 3.3 and
Corollary 4.4 of the note; by the note's Lemma R the statement already holds for `n ≥ 1557`. Only the
5-vertex bound is formalised; claim 1 is not.

## Verify it yourself

Requirements: Python ≥ 3.8. Everything needs only the standard library, except `verify/indep_check.py`
(one of the two checkers that can handle the 8-vertex certificate), which needs NumPy. No
floating-point number enters any `δ`.

### Quick check of the certificates on 5, 6, 7 vertices (about 7 seconds, one core, standard library)

```
$ python3 verify_all.py --quick --skip-n8
Python 3.15.0
3 runs on 3 certificates
  verify_flag_cert_v2.py     cert_N5_T14060.json    delta = 27882918176210589741207/2^87         [0.0 s]
  verify_flag_cert_v2.py     cert_N6_T14372.json    delta = 5480006260860675792995/2^87          [0.1 s]
  verify_flag_cert_v2.py     cert_N7_T14535.json    delta = 2609081574210179922539/2^88          [6.3 s]

N  T            delta (exact)                          delta         certified bound  programs
5  703/500      27882918176210589741207/2^87           1.801891e-04  1.401957245886   1
6  3593/2500    5480006260860675792995/2^87            3.541371e-05  1.435984317245   1
7  2907/2000    2609081574210179922539/2^88            8.430397e-06  1.453104723148   1

ALL CHECKS PASSED: 3 runs; for every certificate all programs that ran agree exactly on delta,
and delta equals the value stored in the certificate.  "certified bound" is
T(1 - delta/(1 - 2T/3)), truncated.  Total wall-clock time 6.5 s.
```

### Full check (every feasible program on every certificate, including 8 vertices)

```
$ python3 verify_all.py
Python 3.15.0
numpy 2.5.5 found: indep_check.py will be run
14 runs on 4 certificates
  verify_flag_cert_v2.py     cert_N5_T14060.json    delta = 27882918176210589741207/2^87         [0.0 s]
  verify_flag_cert.py        cert_N5_T14060.json    delta = 27882918176210589741207/2^87         [0.0 s]
  verify_independent.py      cert_N5_T14060.json    delta = 27882918176210589741207/2^87         [0.1 s]
  indep_check.py             cert_N5_T14060.json    delta = 27882918176210589741207/2^87         [0.1 s]
  verify_flag_cert_v2.py     cert_N6_T14372.json    delta = 5480006260860675792995/2^87          [0.2 s]
  verify_flag_cert.py        cert_N6_T14372.json    delta = 5480006260860675792995/2^87          [0.6 s]
  verify_independent.py      cert_N6_T14372.json    delta = 5480006260860675792995/2^87          [0.8 s]
  indep_check.py             cert_N6_T14372.json    delta = 5480006260860675792995/2^87          [0.2 s]
  verify_flag_cert_v2.py     cert_N7_T14535.json    delta = 2609081574210179922539/2^88          [6.4 s]
  verify_independent.py      cert_N7_T14535.json    delta = 2609081574210179922539/2^88          [91.0 s]
  indep_check.py             cert_N7_T14535.json    delta = 2609081574210179922539/2^88          [2.3 s]
  verify_flag_cert_v2.py     cert_N8_T146186.json   delta = 1899459732928712209/(2^79*35)        [172.0 s]
  indep_check.py             cert_N8_T146186.json   delta = 1899459732928712209/(2^79*35)        [61.7 s]
  verify_flag_cert.py        cert_N7_T14535.json    delta = 2609081574210179922539/2^88          [335.4 s]

N  T            delta (exact)                          delta         certified bound  programs
5  703/500      27882918176210589741207/2^87           1.801891e-04  1.401957245886   4
6  3593/2500    5480006260860675792995/2^87            3.541371e-05  1.435984317245   4
7  2907/2000    2609081574210179922539/2^88            8.430397e-06  1.453104723148   4
8  73093/50000  1899459732928712209/(2^79*35)          8.978264e-08  1.461854838110   2

ALL CHECKS PASSED: 14 runs; for every certificate all programs that ran agree exactly on delta,
and delta equals the value stored in the certificate.  "certified bound" is
T(1 - delta/(1 - 2T/3)), truncated.  Total wall-clock time 335.5 s.
```

Both transcripts are real output of 4 December 2026 from the machine on which this repository was
prepared (an Apple Silicon Mac that was running another computation at the same time; the full check
uses at most five processes). The full check was run with an interpreter that has NumPy; without
NumPy `indep_check.py` is skipped and the 8-vertex certificate is checked by
`verify_flag_cert_v2.py` alone. The raw output of each of the fourteen runs is in `verify/logs/`.
Other modes: `python3 verify_all.py --skip-n8` (the nine standard-library runs on 5, 6, 7 vertices;
116 s here on the same day) and `python3 verify_all.py --quick` (`verify_flag_cert_v2.py` on all four
certificates; the 8-vertex one takes about three minutes with four processes).

Each program can also be run on its own:

```
python3 verify/verify_flag_cert_v2.py certificates/cert_N7_T14535.json
python3 verify/verify_flag_cert.py    certificates/cert_N7_T14535.json
python3 verify/verify_independent.py  certificates/cert_N7_T14535.json --nproc 4
python3 verify/verify_flag_cert_v2.py certificates/cert_N8_T146186.json 4
python3 verify/indep_check.py         certificates/cert_N8_T146186.json 4     # needs NumPy
```

### What the programs check

A certificate is valid input for Theorem A if (1) every matrix `Q`, `R` is positive semidefinite,
(2) every multiplier `λ_F` is nonnegative, (3) every triple `tri` is a triangle of its type, and
(4) `δ` is the maximum of `val(H)` over **all** graphs on `N` vertices. The programs establish
(1) by rebuilding each matrix as `L·Lᵀ` from the integer matrix `L` in the file, (2) and (3) by
inspection, and (4) by enumerating, for every `H`, all the embeddings and vertex subsets in the
definition of `val(H)` with integer and rational arithmetic.

| program | written by | graph list | run on | notes |
|---|---|---|---|---|
| `verify/verify_flag_cert.py` | the instance that produced the certificates for N ≤ 7 | list in the file, checked complete by orbit counting | N = 5, 6, 7 | standard library; its docstring contains the first version of the proofs; the note supersedes it |
| `verify/verify_flag_cert_v2.py` | same instance | same | N = 5, 6, 7, 8 | standard library; per-graph organisation |
| `verify/verify_independent.py` | a separate referee instance, from the definitions, without reading the other two | regenerated from scratch; the list in the file is only compared | N = 5, 6, 7 | standard library; also tests positive semidefiniteness by exact elimination and rejects unknown fields |
| `verify/indep_check.py` | the instance that ran the 8-vertex computation; per its header, written independently of `verify_flag_cert_v2.py` and of the program that built the SDP | list in the file, checked complete by orbit counting | N = 5, 6, 7, 8 | needs NumPy (used to enumerate and count all `N!` orderings with 64-bit integers); the sums are exact integers and fractions |

**The 8-vertex certificate has been checked by two programs only, `verify_flag_cert_v2.py` and
`indep_check.py`, and not by the referee's program.** The other two programs enumerate all `N!`
orderings in pure Python and are too slow for N = 8; they were not run on it. What links the two
groups is that all four programs return identical fractions on the 5-, 6- and 7-vertex certificates.

`verify_all.py` (written when the repository was assembled) only runs these programs, compares the
fractions they print with each other and with the `delta` field of the certificate, and evaluates
`T(1 − δ/(1 − 2T/3))` exactly. The four checkers are byte-for-byte copies of the original files
(the first three are the files that were refereed); their SHA-256 digests and those of the
certificates are:

```
5763194f888a8bc9445943394d5f65c1dc658c17fa6c8bda268fa2355969f1cb  certificates/cert_N5_T14060.json
41ad7f9d78835b8d36b1c218bee50ad0e4564c0d52422003ac6f0f9a23fa81d0  certificates/cert_N6_T14372.json
9a0c2a3c381f5feaa097ce2254ebe63920000bd1db0930aca0fd80ced9dd54cb  certificates/cert_N7_T14535.json
9612cb92ce01f3fdc56f030c66630a08a12176d7b6e378309fffd23b4d8d2928  certificates/cert_N8_T146186.json
747340cc67c5f6dd33396da7f9d8d2534ba6e661c666e5082f293ad9620cd701  verify/verify_flag_cert.py
eafa6d2a0dd61f413c3c291d1ab514b71e0304ea0d839dd7e74008903c6df27d  verify/verify_flag_cert_v2.py
4584b13ddbf0fcaba0dd3bfaeec7c56e0b297080f555bae5152cfaf49239639d  verify/verify_independent.py
921dd15cf1ee252243e05ec2ba0fc791b57d761dba56025abf1465597009e157  verify/indep_check.py
```

Two remarks on the docstring of `verify/verify_flag_cert.py`, which is kept unchanged: it calls the
multipliers `lam_F` "integers" (they are the integers in the file divided by `2^bits`), and its step
(b) states the error term with a constant that is valid only for `n ≥ s + 2u²`. Both points were
raised by the referee and are corrected in the note.

### Certificate file format

Each file in `certificates/` is one JSON object.

| field | meaning |
|---|---|
| `version` | `2` |
| `N` | number of vertices of the graphs |
| `T` | `[numerator, denominator]` of the degree-sum threshold |
| `bits` | `44` for N ≤ 7, `40` for N = 8; matrices are scaled by `2^(2·bits)`, multipliers by `2^bits` |
| `graphs` | one graph per isomorphism class on `N` vertices, each as `N` adjacency bit masks (bit `j` of entry `i` is set iff `i ~ j`) |
| `std` | sum-of-squares blocks `{level, s, u, sigma, L}`: type `sigma` on `s` labelled vertices, flags with `u` unlabelled vertices, `s + 2u = level = N`, and `Q = L·Lᵀ / 2^(2·bits)` |
| `lin` | nonnegative integers; `λ_F = lin[F] / 2^bits` for the flags `F` with the triangle as type and `N − 4` unlabelled vertices |
| `psd` | multiplier blocks `{s, sigma, tri, L}`: type `sigma` on `s = N − 3` labelled vertices, `tri` a triangle of it, flags with one unlabelled vertex, `R = L·Lᵀ / 2^(2·bits)` |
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
certificates/                       the four certificates (JSON; the 8-vertex one is 18.5 MB)
verify/                             four exact checkers, their logs, error_constants.py
verify_all.py                       runs the checkers on the certificates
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
  y0 - 1.46185483                   = 0.002022   (gap to the lower bound certified in this repository, N = 8)
  117/80 - 1.46185483               = 0.000645   (117/80: lower bound claimed by Eriksson, not verified here)
  1.46185483 - 21/16                = 0.149355   (difference to Fan 1988)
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

* The certificate searches, the proofs of Theorem A and Lemma R, the checkers, the Lean formalisation
  and the note were produced by Claude Fable 5.2 (Anthropic) running in Claude Code, operated by the
  GitHub user `ukniusanqian-alt`. Several instances were involved (Section 7 of the note).
* For the certificates on 5, 6 and 7 vertices the exact value of `δ` was computed by four programs:
  two written by the instance that produced those certificates, one written independently, from the
  mathematical definitions, by a separate referee instance, and one written for the 8-vertex
  computation. All give the same `δ` as exact fractions.
* For the 8-vertex certificate, on which the headline constant rests, `δ` was computed by two
  programs (`verify_flag_cert_v2.py` and `indep_check.py`), which agree. The referee instance has not
  seen this certificate, and its program has not been run on it.
* The proofs of Theorem A and Lemma R were read line by line by the referee instance. Its
  presentational corrections are incorporated in the note (Section 7 lists them). The proof of the
  exact form (Proposition 3.3) was written later and was not read by the referee instance; its case
  `N = 5` is the density theorem of the Lean formalisation.
* **No human mathematician has checked the arguments.**
* The bound `7n/5` for `n ≥ 2000` is formalised in Lean 4 (separate repository, see above) and
  checked by the Lean kernel. The headline bound `1.46185483` is not formalised. (The Lean file in
  `constructions/` concerns only the upper-bound construction.)
* The 8-vertex search tried only a few values of `T` and was still running when this was written. We
  have not carried out the computation in the stronger formulation that uses the edge hypothesis
  inside the certificate.
* A stronger lower bound (`1.4625`) was claimed elsewhere on 2 December 2026; we have not verified
  it (see above).
* The checkers are all Python programs written by instances of the same model.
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
