# k3 — results (computations of 4 and 10 December 2026; numerical values and certified values are kept apart)

`c* = 1.4638772269613…` is the upper-bound constant (butterfly blow-up, Wouter CvB after rickyc).
`ε_N(c)` = margin of the best certificate with `N`-vertex graphs, normalised so that all multipliers (traces of
the PSD blocks plus the nonnegative multipliers) add up to at most 1. All `ε` values below are **numerical**
(CSDP, double precision); "certified" always means: accepted by `verify_k3.py`, `indep_k3.py` and
`referee_check.py` with the same exact fraction for `ε` (logs of the runs of 10 December 2026 in `logs/`).

## 1. Certified (exact) results

| N | c | exact ε (≈) | file | statement (Theorem 1 of PROOF.md) |
|---|---|---|---|---|
| 7 | 4574/3125 = 1.46368 | 5.669661e-10 | `certs/cert_k3_N7_c146368.json` | `h(n) > 1.46368·n` for all `n ≥ 3` |
| 8 | 7319/5000 = 1.4638 | 3.120326e-08 | `certs/cert_k3_N8_c146380.json` | `h(n) > 1.4638·n` for all `n ≥ 3` |
| 8 | 29277/20000 = 1.46385 | 9.939758e-09 | `certs/cert_k3_N8_c146385.json` | `h(n) > 1.46385·n` for all `n ≥ 3` |
| 8 | 11711/8000 = 1.463875 | 4.343551e-10 | `certs/cert_k3_N8_c1463875.json` | `h(n) > 1.463875·n` for all `n ≥ 3` |

For comparison: Eriksson's exact 7-vertex certificate has `c = 117/80 = 1.4625` (and needs `n ≥ 1.3·10¹³`);
our old scheme gave `1.46185483` asymptotically at `N = 8` (`../certificates/cert_N8_T146186.json`).

## 2. N = 7, numerical (validation of the implementation)

Families as in Eriksson's 7-vertex certificate (SOS, K3-flag multipliers, K3-SOS on 4 labels, K2 multipliers):

| c | ε_7(c) | solver |
|---|---|---|
| 1.4600 | 3.14e-6 | ok |
| 1.4625 | 2.90e-7 | ok |
| 1.4633 | 3.26e-8 | ok (Eriksson reports feasibility at 1.4633) |
| 1.4636 | 3.22e-9 | ok |
| 1.46366 | 5.1e-10 | ok |
| 1.46367 | 1.6e-10 | ok |
| 1.46368 and above | — | no positive margin found (solver breaks down) |

So the 7-vertex threshold of Eriksson's formulation is `≈ 1.46368`. With the additional K2-SOS family the margins
are a little larger (`ε_7(1.4636) = 4.6e-9`, `ε_7(1.46368) = 5.8e-10`), threshold `≈ 1.4637`; in both cases
`√ε` is roughly linear in `c` near the threshold. The 7-vertex relaxation is **not** tight: threshold
`≈ c* − 2·10⁻⁴`.

### Smaller N (same program, for context)

| N | feasible (ε > 0) at | no margin at | published exact values of the same scheme |
|---|---|---|---|
| 5 | 1.430 (ε = 1.2e-4) | 1.435 | Arun's 5-vertex certificate table (checked by `decide` in his Lean file): 143/100 |
| 6 | 1.4555 (ε = 1.0e-6) | 1.4570 | Eriksson 2911/2000 = 1.4555; Arun 1.447 |
| 7 | 1.46368 (certified here) | 1.4637 | Eriksson 117/80 = 1.4625 (numerical 1.4633) |
| 8 | 1.463875 (certified here) | see sections 4 and 6 | — |

## 3. N = 8, numerical

All families: SOS (types on 0, 2, 4, 6 labels), K3-flag multipliers (13192 flags), K3-SOS on 5 labels with one
unlabelled vertex (57 blocks of size 32) and on the triangle with two unlabelled vertices (one block of size 72),
K2 multipliers (156 graphs), K2-SOS (14 small blocks). 12346 graphs; one solve takes 16–23 minutes (8 threads).

| c | c* − c | ε_8(c) | dε/dc | ε·t(W*) / ((c*−c)·A_W) | solver |
|---|---|---|---|---|---|
| 1.46370 | 1.77e-4 | 8.402e-8 | −5.49e-4 | 0.915 | reduced accuracy (rel. 1e-3) |
| 1.46385 | 2.72e-5 | 1.053e-8 | −4.20e-4 | 0.929 | reduced accuracy (rel. 3e-3) |
| 1.46387 | 7.23e-6 | 2.494e-9 | −3.75e-4 | 0.920 | reduced accuracy (rel. 1.6e-2) |

The last column is explained in section 5. The solves at `c = 1.463875` and `c = 1.463876` (10 December) were
made only in the regularised form used for rounding and are described in section 4. Over the three rows the
margin is fitted to within 1 % by `ε_8(c) ≈ 4.08·10⁻³·δ/ln(1/δ)` with `δ = c* − c`; this is an empirical fit.

## 4. N = 8, certified

`c = 7319/5000 = 1.4638`: solved with `kappa = 1/56`, `zeta = 1e-7` (33 minutes with 6 threads, slowed by other
jobs), rounded with 60 bits; exact `ε = 105142294571916361524960350457027113 / 3369592969314761737811150897810673500160000`
`≈ 3.120326e-08` (numerical value of the solver: 3.1220e-08). All three checkers print this fraction.
SHA-256 of the file: `876a06674933944ff6c5295864bc5cdcf4999a19f37e5166f53bf61fca0ffb7b`.

`c = 29277/20000 = 1.46385` (`c* − c = 2.72e-5`): `kappa = 1/56`, `zeta = 2e-8`; exact
`ε = 602872903062454423265931503541509101 / 60652673447665711280600716160592123002880000 ≈ 9.939758e-09`
(solver: 9.9928e-09). All three checkers print this fraction.
SHA-256: `c81e5ea44725d6f508256a7b47318d79c92f0aac880061f4aeea2390e5dee18a`.

`c = 11711/8000 = 1.463875` (`c* − c = 2.23e-6`; computed on 10 December 2026): exact
`ε = 780586532849570447908727099638833 / 1797116250301206260165947145499025866752000 ≈ 4.343551e-10`.
All three checkers print this fraction.
SHA-256: `ea96ded5b28fbdd66f28fcf1cbadbf34dae9179819c2d412ed29c5adae13c90a`.

An attempt at `c = 1.463876` failed: the solver stopped with "lack of progress" and the rounded matrices were not
valid. An exact certificate at `c = 1.46387` was also produced and accepted by the three checkers; it is superseded
by the one above and is not included. With this pipeline (double precision solver, then rounding) `1.463875` is
the last value reached. Section 6 discusses what happens at `c*` itself.

## 5. How close is the 8-vertex relaxation to c*?

For the butterfly graphon `W*` (edge density exactly 1/2, every triangle has degree sum exactly `c*`) the proof
of Theorem 1, applied to `W*`, gives the exact balance

    ε·t(W*) + SOS(W*) + slack(W*) = (c* − c)·A_W ,      A_W = Σ_H p_W(H)·∂val_c(H)/∂c ≥ 0,

for any certificate at `c < c*` (`p_W` = distribution of the `N`-vertex patterns of `W*`; the four terms were evaluated for the numerical
solutions by programs of the producing pipeline, which are not part of this repository). Hence
`ε ≤ (c* − c)·A_W/t(W*)`, and the ratio `ε·t(W*)/((c* − c)·A_W) ≤ 1` measures how much of the room left by the
butterfly the certificate uses.

* `N = 7`: ratio 0.45 at `c = 1.4630`, 0.27 at `c = 1.4636`, going to 0 at the threshold `≈ 1.4637 < c*`.
* `N = 8`: ratio 0.915 at `c = 1.46370`, 0.929 at `c = 1.46385` and 0.920 at `c = 1.46387` — it does not decay as
  `c → c*` over the range computed. By section 6 this is **not** evidence that the 8-vertex relaxation is exactly
  tight at `c*`.

(The identity itself is satisfied by the numerical solutions to 4 digits, which is an independent consistency check
of the whole set-up against the known extremal construction.)

## 6. What a certificate at c* would have to be, and numerical evidence that on 8 vertices there is none (10 December 2026)

This section was written after the referee instance had finished; it has not seen it. Parts (a) and (b) are
elementary and proved below. Part (c) is a double precision computation by a single implementation whose programs
are not in this repository; it is **not** a proof and has not been reproduced independently.

**(a) The butterfly graphon is not the only extremal one.** The optimised butterfly `W*` has parts `a, b, c, d, e`
of measures `x_a, x_b, x_c, x_d = x_e`; the pairs `a–b`, `b–c`, `a–d`, `a–e` are complete, `a–c` has density
`f_ac`, `d–e` has density `f_de`, and there are no other edges (`../constructions/butterfly_optimum.py`). Replace
the graph on `d ∪ e` by **any** graphon on a set of measure `2x_d` in which every point has degree `f_de·x_d`, for
instance the constant graphon `p = f_de/2 ≈ 0.1505`. No degree changes, so the edge density is still `1/2`, and
there are three kinds of triangles: `abc` and `a d d'`, with degree sum exactly `c*` as before, and triangles
inside `d ∪ e`, with degree sum `3(x_a + f_de·x_d) ≈ 1.3968 < c*`. The new graphon `W₁` is therefore extremal as
well (edge density `1/2`, positive triangle density, no triangle of degree sum above `c*`). Unlike `W*`, with the
constant graphon on `d ∪ e` it contains every finite graph as an induced pattern with positive density, and every
triangle-rooted flag occurs with positive density around triangles that have the slack `c* − 1.3968 > 0`.

**(b) Consequence.** Let a certificate of the kind of Section 1 of `PROOF.md` (any `N`) satisfy `val_{c*}(H) ≤ 0`
for all `H`. Carry out the averaging of the proof of Theorem 1 with `N` independent random points of `W₁` in place
of a uniformly random map into a finite graph (the computation is the same). The average of `val_{c*}` is then a
sum of three kinds of terms: the sums of squares, which are `≥ 0`; the terms carrying the factor `c* − D(θ)` for a
triangle `θ`, which are `≥ 0` because no triangle of `W₁` has degree sum above `c*`; and the multiples of
`ρ − 1/2`, which vanish. So `0 ≥ E[val_{c*}] ≥ 0`, and since every `H` has positive probability:

* `val_{c*}(H) = 0` for **every** graph `H` on `N` vertices: the certificate is an identity, with `ε = 0`;
* every multiplier `λ_F` of a triangle-rooted flag is `0` (each `F` occurs around a triangle with positive slack),
  and the positive semidefinite blocks that multiply the degree-sum hypothesis vanish on the flag vectors of such
  triangles; the other blocks vanish on all flag vectors of `W₁`, and likewise for every other graphon of the
  family in (a).

In particular a certificate at `c*` cannot contain a positive multiple of the basic term
`E[1{π₀π₁π₂ triangle}(c − k)]`. An earlier version of `PROOF.md` (Section 5, "numerical evidence on tightness")
proposed to look for exactly such a certificate over `ℚ(c*)`; that proposal was mistaken and the paragraph has
been rewritten. By compactness of the normalised multipliers: if `c_N = c*` for some `N` (notation of Appendix B of
`PROOF.md`), then a nonzero certificate with `val_{c*}(H) = 0` for all `H` exists, supported on the faces just
described.

**(c) Numerical test on 8 vertices (not a proof).** We wrote the system "`val_{c*}(H) = 0` for all 12346 graphs"
in coordinates of the faces forced by (b) (total dimension 1770; the faces were computed from sampled members of
the family and are supersets of the true faces, which can only make a solution easier) and solved its Farkas
alternative with CSDP. The solver returned a vector `y` on graphs for which `Σ_H y_H·val_{c*}(H; Z)` is a strictly
positive definite form on these faces: recomputed from `y`, the smallest eigenvalue over the 224 blocks is
`3.63·10⁻⁷` and the largest is `3.6`, while the errors we could measure (face bases, the linear map against
`verify_k3.py`, the parameters of `W*`) are below `10⁻¹⁰`. If this is right, no nonzero identity exists and
therefore `c_8 < c*`: the 8-vertex relaxation of this shape is tight to six significant digits
(`c_8 ≥ 1.463875 = c* − 2.23·10⁻⁶`, section 4) but not exactly. Adding products of the two hypotheses to the
shape, `(2ρ − 1)·(c − D(θ))` times a nonnegative flag combination or an 8×8 sum of squares, lowers the smallest
eigenvalue to `6.8·10⁻⁸` but does not remove the obstruction.

**(d) Where this leaves the problem.** By the evidence of (c), the 8-vertex scheme of this shape ends at some
`c_8` with `1.463875 ≤ c_8 < c*`. We have no estimate of `c* − c_8` other than `c* − c_8 ≤ 2.23·10⁻⁶`; a
multiprecision solver could certify constants closer to `c_8` than the double precision pipeline used here.
Determining `lim h(n)/n` exactly needs a different certificate shape, more vertices, or an argument of another
kind. We do not have one.
