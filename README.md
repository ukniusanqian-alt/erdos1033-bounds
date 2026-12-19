# Certified lower bounds for Erdős Problem #1033

Let `h(n)` be the largest `h` such that every graph on `n` vertices with more than `n²/4` edges contains
a triangle whose three vertex degrees sum to at least `h` (Bollobás–Erdős;
[Erdős Problem #1033](https://www.erdosproblems.com/1033)).

**Claims.**

1. **`h(n) > (11711/8000) n = 1.463875 n` for every `n ≥ 3`** (10 December 2026). More precisely:
   every graph on `n` vertices with at least `n²/4` edges and at least one triangle has a triangle of
   degree sum `> 1.463875 n`. This comes from an 8-vertex flag-algebra certificate **in the formulation
   of L. Eriksson** (see below), with integer data checked in exact arithmetic by three programs. A
   7-vertex certificate of the same kind gives `4574/3125 = 1.46368`. Statement, proof and what is and
   is not ours: [`k3/PROOF.md`](k3/PROOF.md); numbers: [`k3/RESULTS.md`](k3/RESULTS.md).
   With the known upper bound `1.4638772269…` this leaves a window of width `2.23·10⁻⁶` for
   `lim inf h(n)/n`. Consequence: `h(3682) = 5390` exactly (and `h(3682t) = 5390t` for `t ≤ 81`);
   the case `h(3682) = 5390` is also proved in Lean, see claim 3.
   What a certificate at the upper-bound constant itself would have to look like, and numerical
   evidence that on 8 vertices there is none, are in [`k3/RESULTS.md`](k3/RESULTS.md), section 6.
2. `liminf h(n)/n ≥ 1.46185483`, from an 8-vertex certificate in our earlier formulation, together with
   an elementary vertex-deletion lemma; certificates on 7, 6 and 5 vertices give `1.45310472`,
   `1.43598431` and `1.40195724`. Superseded by claim 1, kept because the Lean proof of `7n/5` rests on it.
   The full argument is in [`note/erdos1033.pdf`](note/erdos1033.pdf) (source: `note/erdos1033.tex`);
   the note predates claim 1 and does not contain it.
3. **`h(n) > (4574/3125) n = 1.46368 n` for every `n ≥ 3`**, proved in Lean 4 / Mathlib in a separate
   repository, [ukniusanqian-alt/erdos1033-k3-lean](https://github.com/ukniusanqian-alt/erdos1033-k3-lean)
   (commit `89f15b51bb839f45e5e571d3325b32c6339ef93b`, 10 December 2026): the argument of claim 1
   for a 7-vertex certificate, with the certificate inequality checked by the Lean kernel. The Lean
   statement is the implication about graphs and has no hypothesis on `n` (for `n ≤ 2` no graph has
   more than `n²/4` edges, so `h(n)` is not defined there). The same
   repository contains independent Lean proofs with `99/68 = 1.4558…` (6 vertices) and `143/100`
   (5 vertices). Since 12 December 2026 (commit `342e35ca5ffd6d5c2a92985eca8f077caa6f3c1b`) it also
   contains the explicit graph family of `constructions/` (`h(3682k) ≤ 5390k` for every `k ≥ 1`)
   and, from it and the lower bound, the exact value **`h(3682) = 5390`** as a Lean theorem.
   An earlier Lean proof gives `h(n) ≥ (7/5) n` for every `n ≥ 2000`
   ([ukniusanqian-alt/erdos1033-lower-lean](https://github.com/ukniusanqian-alt/erdos1033-lower-lean),
   commit `abba900d9e1e45e0423faaaca823772704543bd2`), from the 5-vertex certificate of claim 2.

**Whose idea claim 1 rests on.** On 2 December 2026 L. Eriksson made public a
[preprint](https://airr.science/papers/ARR-2026-4T0M5SNG8C9DWSBK/) and a
[repository](https://github.com/lluiseriksson/erdos-1033-triangle-degree-sum) claiming
`h(n) ≥ (117/80) n = 1.4625 n` for large `n` from a 7-vertex certificate, and `h(n) ≥ (663/500) n` for
`n ≥ 4.2·10⁷` with a proof in Lean. His certificates put the hypothesis "edge density ≥ 1/2" inside
the flag computation, multiply the degree-sum hypothesis by sums of squares of triangle-rooted flags,
and conclude that the triangle density vanishes. **That formulation is his, and claim 1 uses it.**
R. Arun ([repository](https://github.com/rohanarun/erdos-1033-triangle-degree), 4 December 2026)
uses a related split at 6 vertices (`1.447`). What claim 1 adds is: the computation on 8 vertices (and
a better constant on 7), two further families of multipliers, and a transfer argument that averages
over all maps and therefore has no error term and needs no stability lemma. We have not verified
Eriksson's or Arun's certificates and express no opinion on them.

As far as we could determine on 10 December 2026 (the two repositories above, a GitHub search and the
[forum thread](https://www.erdosproblems.com/forum/thread/1033) of the problem), `1.463875` is the
largest lower-bound constant claimed so far, and `4574/3125 = 1.46368` is the largest constant with an end-to-end
proof of the graph-theoretic statement in a proof assistant (Eriksson: `663/500`; Arun's Lean file
checks arithmetic lemmas and a 5-vertex certificate table, not a statement about graphs).

**Status.** The certificates, the proofs, the checkers, the Lean formalisation and the note were
produced by an AI system (Claude Fable 5.2, Anthropic, running in Claude Code, operated by the GitHub
user `ukniusanqian-alt`). **No human mathematician has checked the arguments. In a proof assistant, the
argument of claim 1 is formalised for certificates on 5, 6 and 7 vertices (claim 3: `1.46368`); the
constants `1.463875` (8 vertices) and `1.46185483` are not formalised.** The amount of checking differs between the certificates: see
[the triangle-rooted certificates](#the-triangle-rooted-certificates-k3),
[which program checked what](#what-the-programs-check) and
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
| **lower bound, this repository (8 vertices, Eriksson's formulation)** | **`11711/8000 = 1.463875`, all `n ≥ 3`** | `k3/certs/cert_k3_N8_c1463875.json`, `k3/PROOF.md` | checked by three programs, one of them written by a separate referee instance; no human check |
| lower bound, this repository (7 vertices, Eriksson's formulation) | `4574/3125 = 1.46368`, all `n ≥ 3` | `k3/certs/cert_k3_N7_c146368.json` | same |
| lower bound, this repository (8 vertices, earlier formulation) | `1.46185483` | `certificates/cert_N8_T146186.json` | checked by two programs (not by the referee's); no human check |
| lower bound, this repository (7 vertices, earlier formulation) | `1.45310472` | `certificates/cert_N7_T14535.json` | checked by four programs, one of them the referee's; no human check |
| lower bound, this repository (6 vertices) | `1.43598431` | `certificates/cert_N6_T14372.json` | same |
| lower bound, this repository (5 vertices) | `1.40195724` | `certificates/cert_N5_T14060.json` | same |
| **lower bound, formal proof (7 vertices, Eriksson's formulation)** | **`4574/3125 = 1.46368`, all `n ≥ 3`** | [erdos1033-k3-lean](https://github.com/ukniusanqian-alt/erdos1033-k3-lean) | checked by the Lean kernel (axioms `propext`, `Classical.choice`, `Quot.sound`); registered as [PALOMAR-2026-12-11-000012](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-11-000012): version 1 holds the `99/68` statements of the same repository (6 vertices), and version 2, registered on 12 December 2026, adds the `4574/3125` statements |
| lower bound, formal proof (earlier formulation) | `7/5` for `n ≥ 2000` | [erdos1033-lower-lean](https://github.com/ukniusanqian-alt/erdos1033-lower-lean) | checked by the Lean kernel; registered as [PALOMAR-2026-12-04-000048](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-04-000048); statement submitted to Formal Conjectures ([PR 9250](https://github.com/google-deepmind/formal-conjectures/pull/9250), merged 9 December 2026) |
| upper bound, explicit instance checked here | `385/263 = 1.4638783…` (for `n = 3682t`) | `constructions/`; also `upper_385_263` in [erdos1033-k3-lean](https://github.com/ukniusanqian-alt/erdos1033-k3-lean) | integer check and Lean |
| exact value, formal proof | `h(3682) = 5390` | `exact_3682` in [erdos1033-k3-lean](https://github.com/ukniusanqian-alt/erdos1033-k3-lean) (commit `342e35c`) | checked by the Lean kernel (same three axioms); registered as version 3 of [PALOMAR-2026-12-11-000012](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-11-000012&version=3) on 14 December 2026 |
| upper bound, prior work | `1.4638772269…` | butterfly blow-up: forum user rickyc with GPT-5.5 Pro (27 June 2026), optimised by Wouter CvB (27 July 2026) | proof sketch |
| older upper bound | `2(√3 − 1) = 1.4641016…` | Erdős–Laskar 1985 | published |

* **Credit for the formulation behind claim 1 belongs to Eriksson.** In our earlier formulation
  (claim 2) the constants are smaller than his at the same number of vertices (`1.4360` against
  `1.4555` on 6 vertices, `1.4531` against `1.4625` on 7), because his certificates also use the
  hypothesis "more than `n²/4` edges" inside the flag computation and conclude about the triangle
  density, whereas our density theorem uses only the degree-sum hypothesis and bounds the edge
  density. On 4 December 2026 we carried out the computation in his formulation on 7 and 8 vertices;
  that is claim 1. We claim the items listed in Section 0 of `k3/PROOF.md` and nothing
  else. We express no opinion on the correctness of Eriksson's preprint or of Arun's manuscript.
* **Earlier announcement.** On the
  [forum thread of the problem](https://www.erdosproblems.com/forum/thread/1033) the user RealBelgian
  wrote on 1 August 2026: "I have improved Fan's lower bound using flag algebra (to ~1.45016). […] A
  note/paper will follow later." and on 7 August 2026: "I have improved the lower bound a bit more, to
  ~1.4525. This is likely still not sharp. […]". We found no proof, certificate, code or paper for these
  announcements (thread and user page read on 24 November and 4 December 2026; arXiv and GitHub
  searched on 4 December 2026; thread read again on 10 December 2026: no newer comment, and posting
  there is suspended).
* **What this repository offers** is (i) for claim 1, exact certificates on 7 and 8 vertices in
  Eriksson's formulation with a short self-contained proof that such a certificate implies the bound
  for every `n ≥ 3`, and a Lean proof of it for certificates on 5, 6 and 7 vertices; (ii) for claim 2 and the bound
  `7n/5`, an independent argument written out in full (a density
  theorem for all graphs whose triangles have small degree sum, plus a deletion lemma), certificates
  that several programs check exactly, and the source of the formally proved bound `7n/5`. The work
  for claim 2 and for `7n/5` was done independently of the two December repositories; the work for
  claims 1 and 3
  was not.
* **The upper bound is not changed.** The explicit graph family in `constructions/` is an integer
  instance of the known butterfly construction.
* The statement that the true constant is `1.4638772269…` is a **conjecture**; it was suggested on the
  forum by rickyc. The pattern search in `constructions/search/` is numerical evidence, not proof.
  Claim 1 is consistent with it: the certified lower bound `1.463875` is `2.23·10⁻⁶` below that
  constant. This is not a proof. `k3/RESULTS.md`, section 6, proves that a certificate of the shape
  used here at that constant would have to be an identity (all values zero, no weight on the basic
  triangle term) and gives numerical evidence that on 8 vertices no such identity exists, i.e. that
  the 8-vertex scheme stops strictly below that constant.

## The triangle-rooted certificates (`k3/`)

| N | graphs | c | ε (exact) | ε | statement | checked by |
|---|---|---|---|---|---|---|
| 7 | 1044 | 4574/3125 | 63587291949937160130224836191529 / 112153612144352276776258720711154073600000 | 5.669661e-10 | `h(n) > 1.46368 n`, all `n ≥ 3` | 3 programs |
| 8 | 12346 | 7319/5000 | 105142294571916361524960350457027113 / 3369592969314761737811150897810673500160000 | 3.120326e-08 | `h(n) > 1.4638 n`, all `n ≥ 3` | 3 programs |
| 8 | 12346 | 29277/20000 | 602872903062454423265931503541509101 / 60652673447665711280600716160592123002880000 | 9.939758e-09 | `h(n) > 1.46385 n`, all `n ≥ 3` | 3 programs |
| 8 | 12346 | 11711/8000 | 780586532849570447908727099638833 / 1797116250301206260165947145499025866752000 | 4.343551e-10 | `h(n) > 1.463875 n`, all `n ≥ 3` | 3 programs |

A certificate consists of positive semidefinite matrices and nonnegative multipliers (all given by
integers) and a rational `c`; from them one computes, for every graph `H` on `N` vertices, a rational
number `val_c(H)`. The certificate is valid if `val_c(H) ≤ −ε·t(H)` for all `H`, where `t(H)` is the
triangle density of `H` and `ε > 0`. Theorem 1 of [`k3/PROOF.md`](k3/PROOF.md) says that a valid
certificate implies: every graph on `n` vertices with at least `n²/4` edges and at least one triangle
has a triangle of degree sum `> c·n`. The proof is one page: apply the inequality to the pattern of a
uniformly random map from an `N`-element set to the vertex set (not necessarily injective) and take
expectations; every term becomes an exact expression in the host graph, with no error term.

```
python3 k3/verify_k3.py     k3/certs/cert_k3_N8_c1463875.json 6     # standard library
python3 k3/indep_k3.py      k3/certs/cert_k3_N8_c1463875.json 6     # needs NumPy
python3 k3/referee_check.py check k3/certs/cert_k3_N8_c1463875.json 6     # standard library
```

The last argument is the number of processes. Each program prints the exact `ε`; the three must agree.
Logs of our runs of 10 December 2026 are in `k3/logs/` (8 vertices: 51 to 81 seconds per program
with six processes on an Apple Silicon Mac; 7 vertices: about one second).

| program | written by | graph list | notes |
|---|---|---|---|
| `k3/verify_k3.py` | the instance that produced the certificates | list in the file, checked complete by orbit counting | standard library |
| `k3/indep_k3.py` | same instance | same | enumerates all `N!` orderings of every graph; NumPy for integer indexing only |
| `k3/referee_check.py` | a separate referee instance, from Sections 1–2 of `PROOF.md`; it read `indep_k3.py` only to learn the file format | generated from scratch; the list in the file is only compared | standard library; sums over root tuples and vertex subsets instead of orderings; writes `results_N<N>.json` and a cache of its graph list next to itself |

The referee instance also read the proof of Theorem 1 line by line, confirmed by brute force that the
statement holds for all graphs on at most 9 vertices, checked that raising `c` above the upper bound
makes its checker reject the certificate (for the multipliers of the `1.4638` certificate the
inequality holds exactly for `c` in an interval ending at `1.46381…`), tested the transfer identities
on about a hundred small host graphs by summing over all maps, and re-checked the 3682-vertex graph
with its own program. Its report asked for changes of wording and attribution (now made in
`PROOF.md`) and found no mathematical error. The referee instance saw the `1.46368` and `1.4638`
certificates; the `1.46385` and `1.463875` certificates were produced afterwards and have been checked
by its program but not otherwise examined by it. It has not seen section 6 of `k3/RESULTS.md`.

SHA-256:

```
4da16c36cde6c7a9410659283c392b177d4394df7ae086f82079a054641b193e  k3/certs/cert_k3_N7_c146368.json
876a06674933944ff6c5295864bc5cdcf4999a19f37e5166f53bf61fca0ffb7b  k3/certs/cert_k3_N8_c146380.json
c81e5ea44725d6f508256a7b47318d79c92f0aac880061f4aeea2390e5dee18a  k3/certs/cert_k3_N8_c146385.json
ea96ded5b28fbdd66f28fcf1cbadbf34dae9179819c2d412ed29c5adae13c90a  k3/certs/cert_k3_N8_c1463875.json
5b72f3bdc81df77ac86ad348417b5cd6703a56816bd619e2990e29c1eb8558bd  k3/verify_k3.py
c08bfe304e6347b086dc6d4eab57533ecec3b8a4896e224864995162d854ea34  k3/indep_k3.py
cbddb7525f15e26465a5bcbbebf148f9d523ce19ecc2188fdb2e8a336972cc9a  k3/referee_check.py
```

The file format is described at the end of Section 6 of `PROOF.md`. The programs that produced the
certificates (construction of the semidefinite programs, a patched CSDP, exact rounding) are not in
this repository; the certificates do not depend on them.

## The four certificates of the earlier formulation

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
converts either into the bound in the last column. The 8-vertex search stepped through a few values of
`T` and stopped at this one; `1.46185483` is not claimed to be the best constant obtainable from this
formulation on 8 vertices.

## The formal proof of `4574n/3125`

```lean
theorem Erdos1033.erdos_1033.variants.lower_4574_3125 (n : ℕ) (G : SimpleGraph (Fin n))
    [DecidableRel G.Adj] (hG : n ^ 2 < 4 * G.edgeFinset.card) :
    ∃ t, G.IsNClique 3 t ∧ 4574 * n < 3125 * ∑ v ∈ t, G.degree v
```

The Lean development is in
[ukniusanqian-alt/erdos1033-k3-lean](https://github.com/ukniusanqian-alt/erdos1033-k3-lean)
(Lean 4.35.0, Mathlib v4.35.0), not in this repository. It formalises Theorem 1 of `k3/PROOF.md` for
a 7-vertex certificate with `c = 4574/3125`, the constant of `k3/certs/cert_k3_N7_c146368.json`. The
certificate file used in Lean is a different one with the same constant, recomputed with smaller
integers; it is in that repository together with its generator. The certificate inequality is
checked by kernel evaluation (no `native_decide`) for one labelled graph in each of the 1044
isomorphism classes and summed over all maps from a 7-element set to the vertex set; Mantel's
theorem supplies the triangle. There is no hypothesis on `n`. A second statement has the hypotheses
"at least `n²/4` edges and at least one triangle". The library also contains independent proofs
with `99/68` from a 6-vertex certificate (`lower_99_68`) and with `143/100` from a 5-vertex
certificate. We rebuilt the project from a clean state (about two minutes for the files of the
repository) and confirmed the axiom list `propext`, `Classical.choice`, `Quot.sound` on
10 December 2026. The 8-vertex certificates of claim 1 are not formalised.

On 12 December 2026 two statements were added to that repository (commit
`342e35ca5ffd6d5c2a92985eca8f077caa6f3c1b`; rebuilt from a clean state, same axiom list):

```lean
theorem Erdos1033.erdos_1033.variants.upper_385_263 (k : ℕ) (hk : 0 < k) :
    ∃ G : SimpleGraph (Fin (3682 * k)), (3682 * k) ^ 2 < 4 * G.edgeFinset.card ∧
      ∀ t, G.IsNClique 3 t → ∑ v ∈ t, G.degree v ≤ 5390 * k

theorem Erdos1033.erdos_1033.variants.exact_3682 :
    IsGreatest {h : ℕ | ∀ (G : SimpleGraph (Fin 3682)) [DecidableRel G.Adj],
      3682 ^ 2 < 4 * G.edgeFinset.card → ∃ t, G.IsNClique 3 t ∧ h ≤ ∑ v ∈ t, G.degree v} 5390
```

The first is `butterfly_family` of `constructions/Erdos1033Better.lean` (stated with classical
decidability). The second is the corollary of Section 7 of `k3/PROOF.md` for `t = 1`, derived in
Lean from the 7-vertex bound: `(4574/3125)·3682 = 5389.26…`, so a triangle of degree sum more than
that has degree sum at least `5390`. It is one exact value; it does not determine the optimal
constant.

## The earlier formal proof of `7n/5`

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
5-vertex bound of claim 2 is formalised here; its other constants are not.

## Verify it yourself

This section is about the certificates of the earlier formulation (claim 2). For claim 1 see
[the triangle-rooted certificates](#the-triangle-rooted-certificates-k3) above.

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
k3/PROOF.md                         claim 1: statement, credit, complete proof
k3/RESULTS.md                       claim 1: exact and numerical values
k3/certs/                           three triangle-rooted certificates (JSON; the 8-vertex ones are 22 MB each)
k3/verify_k3.py, indep_k3.py, referee_check.py, logs/     three exact checkers and their logs
note/erdos1033.tex, erdos1033.pdf   the mathematical note (claim 2 and the bound 7n/5)
certificates/                       the four certificates of the earlier formulation (JSON; the 8-vertex one is 18.5 MB)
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

(This output predates claim 1: the gap between `y0` and the lower bound `1.463875` is `2.23·10⁻⁶`.)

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

* The certificate searches, the proofs (Theorem 1 of `k3/PROOF.md`; Theorem A and Lemma R of the
  note), the checkers, the Lean formalisation and the note were produced by Claude Fable 5.2
  (Anthropic) running in Claude Code, operated by the GitHub user `ukniusanqian-alt`. Several
  instances were involved (Section 7 of the note).
* Claim 1: the four certificates in `k3/certs/` are each accepted by three programs with identical
  exact `ε`; one of the programs and a line-by-line reading of the proof are due to a separate referee
  instance (details in the section on the triangle-rooted certificates). The formulation of the
  certificate is Eriksson's. Claim 1 is formalised only for certificates on up to 7 vertices (claim 3). The `1.46385`
  certificate was made public six days after it was computed (4 December 2026) without further work in
  between; the `1.463875` certificate was computed and made public on 10 December 2026.
* For the certificates on 5, 6 and 7 vertices the exact value of `δ` was computed by four programs:
  two written by the instance that produced those certificates, one written independently, from the
  mathematical definitions, by a separate referee instance, and one written for the 8-vertex
  computation. All give the same `δ` as exact fractions.
* For the 8-vertex certificate of the earlier formulation (claim 2), `δ` was computed by two
  programs (`verify_flag_cert_v2.py` and `indep_check.py`), which agree. The referee instance has not
  seen this certificate, and its program has not been run on it.
* The proofs of Theorem A and Lemma R were read line by line by the referee instance. Its
  presentational corrections are incorporated in the note (Section 7 lists them). The proof of the
  exact form (Proposition 3.3) was written later and was not read by the referee instance; its case
  `N = 5` is the density theorem of the Lean formalisation.
* **No human mathematician has checked the arguments.**
* The bounds `4574n/3125` for every `n ≥ 3` (and, independently, `99n/68` and `143n/100`) and `7n/5` for
  `n ≥ 2000` are formalised in Lean 4 (separate repositories, see above) and checked by the Lean
  kernel. The bounds `1.463875` and `1.46185483` are not formalised. (The Lean file
  in `constructions/` concerns only the upper-bound construction.)
* The 8-vertex search in the earlier formulation tried only a few values of `T`. In Eriksson's
  formulation `1.463875` is the last value our double precision pipeline reached on 8 vertices (the
  attempt at `1.463876` failed); it is not claimed to be the best constant obtainable there.
* Section 6 of `k3/RESULTS.md` (what a certificate at the upper-bound constant would have to look like) was
  written on 10 December 2026 after the referee instance had finished. Its parts (a) and (b) are short
  proofs; its part (c) is a double precision computation by one implementation, not a proof.
* We have not verified the certificates of Eriksson (`1.4625`) or of Arun (`1.447`).
* The checkers are all Python programs written by instances of the same model.
* The upper-bound side is unchanged from prior work; the pattern search is numerical evidence only.
* Attribution and bibliographic data were checked against the sources on 24 November 2026 and again
  on 4 and 10 December 2026; what could be read only as an abstract or bibliographic record is listed in
  Section 7 of the note.

## Licence

Code and data files in this repository are released under the Apache License 2.0 (see `LICENSE`).
The text of the note (`note/erdos1033.tex` and `note/erdos1033.pdf`) is released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## References

Full references are in the note. Problem page: T. F. Bloom, Erdős Problem #1033,
<https://www.erdosproblems.com/1033>. Forum thread: <https://www.erdosproblems.com/forum/thread/1033>.
