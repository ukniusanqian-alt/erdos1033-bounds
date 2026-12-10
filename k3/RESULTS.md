# k3 — results (computations of 4 December 2026; numerical values and certified values are kept apart)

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
| 8 | 1.46387 (numerical), 1.46385 (certified here) | see below | — |

## 3. N = 8, numerical

All families: SOS (types on 0, 2, 4, 6 labels), K3-flag multipliers (13192 flags), K3-SOS on 5 labels with one
unlabelled vertex (57 blocks of size 32) and on the triangle with two unlabelled vertices (one block of size 72),
K2 multipliers (156 graphs), K2-SOS (14 small blocks). 12346 graphs; one solve takes 16–23 minutes (8 threads).

| c | c* − c | ε_8(c) | dε/dc | ε·t(W*) / ((c*−c)·A_W) | solver |
|---|---|---|---|---|---|
| 1.46370 | 1.77e-4 | 8.402e-8 | −5.49e-4 | 0.915 | reduced accuracy (rel. 1e-3) |
| 1.46385 | 2.72e-5 | 1.053e-8 | −4.20e-4 | 0.929 | reduced accuracy (rel. 3e-3) |
| 1.46387 | 7.23e-6 | 2.494e-9 | −3.75e-4 | 0.920 | reduced accuracy (rel. 1.6e-2) |

The last column is explained in section 5. Solves at `c = 1.463875` and at `c = 1.46388 > c*` (where the margin
must be 0) were started but were interrupted before completion; they are not reported.

## 4. N = 8, certified

`c = 7319/5000 = 1.4638`: solved with `kappa = 1/56`, `zeta = 1e-7` (33 minutes with 6 threads, slowed by other
jobs), rounded with 60 bits; exact `ε = 105142294571916361524960350457027113 / 3369592969314761737811150897810673500160000`
`≈ 3.120326e-08` (numerical value of the solver: 3.1220e-08). All three checkers print this fraction.
SHA-256 of the file: `876a06674933944ff6c5295864bc5cdcf4999a19f37e5166f53bf61fca0ffb7b`.

`c = 29277/20000 = 1.46385` (`c* − c = 2.72e-5`): `kappa = 1/56`, `zeta = 2e-8`; exact
`ε = 602872903062454423265931503541509101 / 60652673447665711280600716160592123002880000 ≈ 9.939758e-09`
(solver: 9.9928e-09). All three checkers print this fraction.
SHA-256: `c81e5ea44725d6f508256a7b47318d79c92f0aac880061f4aeea2390e5dee18a`.

Exact certificates closer to `c*` have not been produced yet.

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
  `c → c*` over the range computed.

(The identity itself is satisfied by the numerical solutions to 4 digits, which is an independent consistency check
of the whole set-up against the known extremal construction.)
