# Erdős problem 1033 — the triangle-rooted ("K3-homogeneous") flag certificate: statement and complete proof

*Working paper for the files in this directory (`k3/`). Written 4 December 2026; wording revised 10 December 2026
after an independent referee pass (the mathematics is unchanged).*

## 0. Summary and credit

`h(n)` is the largest integer such that every graph on `n` vertices with more than `n²/4` edges contains a
triangle `uvw` with `d(u)+d(v)+d(w) ≥ h(n)` (Bollobás–Erdős; Erdős problem 1033).

**Credit.** The idea of the scheme below is due to **L. Eriksson** (repository
`lluiseriksson/erdos-1033-triangle-degree-sum`, 2 December 2026): put the hypothesis "edge density ≥ 1/2" *inside*
the flag certificate (as nonnegative multiples of `ρ − 1/2`), multiply the degree-sum hypothesis `c − D ≥ 0` by
nonnegative flags and by **sums of squares of triangle-rooted flags**, and make the conclusion a statement about the
**triangle density** ("the triangle density is 0"), the few-triangle case being finished by a stability argument.
**R. Arun** (`rohanarun/erdos-1033-triangle-degree`, 4 December 2026) uses the same split at 6 vertices with the
averaged (linear) form of the degree-sum hypothesis. Our earlier scheme (the note and the certificates in the
parent directory of this repository, verifier `../verify/verify_flag_cert.py`) proved "degree sums ≤ T n ⇒ edge
density ≤ 1/2 + δ" and paid for δ > 0 in a deletion lemma; it is superseded by Eriksson's formulation.

**Background.** The published lower bound is `h(n) ≥ 21n/16` (G. Fan, J. Graph Theory 12 (1988)). On the forum
thread of the problem at erdosproblems.com the user RealBelgian announced flag-algebra lower bounds `≈ 1.45016`
(1 August 2026) and `≈ 1.4525` (7 August 2026), without a proof or certificate that we could find. The upper bound
`c* = 1.4638772269…` is the optimised butterfly blow-up: construction by the forum user rickyc with GPT-5.5 Pro
(27 June 2026), optimised by Wouter CvB (27 July 2026). It is **not** re-proved here; the upper bound that is
checked exactly in this repository is `385/263 = 1.4638783…` (the explicit graph on 3682 vertices in
`../constructions/`).

What is added here:

1. **An exact transfer** (Section 4): averaging the certificate inequality over **all maps** `[N] → V(G)`,
   injective or not, gives the conclusion with **no error term**, and it yields "the number of triangles is 0"
   exactly, so that **no stability lemma and no threshold `n₀` enter the proof**: a valid certificate with constant
   `c` proves `h(n) > c·n` for every `n ≥ 3` (Theorem 1). Two caveats, so that this is not over-read.
   (a) Averaging over all maps is the standard homomorphism-density (blow-up) device, not a new method.
   (b) "For every `n`" is not a stronger kind of statement than an asymptotic bound: by the blow-up remark in
   Section 3 any bound `h(n) ≥ (c − o(1))·n` implies `h(n) ≥ c·n` for all `n ≥ 3`, so the constants of Eriksson
   and of Arun are valid for all `n` as well. What the exact transfer buys is a shorter proof with nothing to
   estimate. The stability lemma of Eriksson's route is recalled in Appendix A (the lemma and its constants are
   his; we only write out a proof in prose), together with the description of how it is used with the customary
   injective densities.
2. Two further multiplier families that are valid for the same reason: sums of squares multiplying `ρ − 1/2`
   ("K2-SOS"), and sums of squares of triangle-rooted flags with more than one unlabelled vertex.
3. The computation with 8-vertex graphs (12346 graphs) and exact certificates with a better constant, checked by
   three exact programs: `verify_k3.py` and `indep_k3.py` (written by the instance that produced the certificates)
   and `referee_check.py` (written from Sections 1–2 of this paper by a separate referee instance, with its own
   enumeration of the graphs).

**Status.** Everything here was produced by an AI system (Claude Fable 5.2, Anthropic, in Claude Code). No human
mathematician has checked it, and Theorems 1 and 2 are not formalised in a proof assistant.

## 1. Conventions

Graphs are finite, simple, undirected. For a graph `G`, `e(G)` is the number of edges, `T(G)` the number of
triangles (unordered), `d(v)` the degree.

* **Codes.** For an ordered tuple `(v₀,…,v_{m−1})` of *distinct* vertices of a graph, its *code* is the integer
  `Σ [v_a ~ v_b]·2^{index(a,b)}` over pairs `a<b`, indexed lexicographically. A *labelled type* on `s` vertices is a
  code on `s` ordered vertices (i.e. a graph on the vertex set `{0,…,s−1}`).
* **Patterns.** More generally, for an arbitrary tuple `(x₀,…,x_{m−1})` of vertices of `G` (repetitions allowed)
  its *pattern* is the graph on `{0,…,m−1}` in which `a ~ b` iff `x_a x_b ∈ E(G)`. (Positions carrying the same
  vertex are non-adjacent because `G` has no loops.) For distinct vertices the pattern is the induced labelled
  graph. The pattern is again identified with its code.
* **Flags.** Fix a type `σ` on `s` labels and `u ≥ 0`. A `σ`-*flag* with `u` unlabelled vertices is a graph on
  `{0,…,s+u−1}` whose restriction to the first `s` vertices is `σ`, up to permutations of the last `u` vertices;
  it is represented by the minimum code over these `u!` permutations, and the flags of `σ` are indexed
  `0,1,…` by increasing canonical code. For a tuple `θ` of `s` vertices with pattern `σ` and a tuple `A` of `u`
  vertices, `flag(θ,A)` is the index of the flag given by the pattern of `(θ,A)`.
* **Random orderings.** For a graph `H` on `N` vertices, `π = (π₀,…,π_{N−1})` denotes a uniformly random ordering
  of `V(H)` (a bijection `{0,…,N−1} → V(H)`).
* `ε(x,y) = +1` if `x ~ y` and `−1` otherwise.

## 2. The certificate and the quantity `val_c(H)`

Fix `N ≥ 5`. A **certificate** consists of a rational number `c > 0` and

| name | data | constraint | lives on |
|---|---|---|---|
| SOS blocks | `Q_σ` (one matrix per chosen pair `(s,u)`, type `σ` on `s` labels; indexed by the `σ`-flags with `u` unlabelled vertices) | `Q_σ ⪰ 0`, `s + 2u = N`, `u ≥ 1` | `N` vertices |
| K3 linear | `λ_F` for the flags `F` of the triangle type (3 labels, pairwise adjacent) with `N−4` unlabelled vertices | `λ_F ≥ 0` | `N−1` vertices + 1 |
| K3-SOS | `R_j`, for pairs `j = (σ_j, tri_j)`: `σ_j` a type on `s` labels, `tri_j` three labels that are pairwise adjacent in `σ_j`; indexed by the `σ_j`-flags with `u` unlabelled vertices | `R_j ⪰ 0`, `s + 2u + 1 = N`, `u ≥ 1` | `N−1` vertices + 1 |
| K2 linear | `α_F` for graphs `F` on `N−2` vertices (pairwise non-isomorphic) | `α_F ≥ 0` | `N−2` vertices + 2 |
| K2-SOS | `S_τ`, `τ` a type on `s` labels; indexed by the `τ`-flags with `u` unlabelled vertices | `S_τ ⪰ 0`, `s + 2u = N − 2`, `u ≥ 1` | `N−2` vertices + 2 |

In the files every positive semidefinite matrix is given as `L·Lᵀ/den` with an integer matrix `L` and a positive
integer `den`, so positive semidefiniteness holds by construction.

For a graph `H` on `N` vertices and a uniformly random ordering `π` of `V(H)` write `θ = (π₀,…,π_{s−1})`,
`A = (π_s,…,π_{s+u−1})`, `B = (π_{s+u},…,π_{s+2u−1})` (with the `s,u` of the block in question) and define

```
val_c(H) =   Σ_σ  E[ 1{θ has pattern σ} · Q_σ[flag(θ,A), flag(θ,B)] ]                                   (SOS)
           + Σ_F  λ_F · E[ 1{π₀π₁π₂ is a triangle, flag((π₀,π₁,π₂),(π₃,…,π_{N−2})) = F} · (c − k) ]       (K3 linear)
                       k = #{ i ∈ {0,1,2} : π_{N−1} ~ π_i }
           + Σ_j  E[ 1{θ has pattern σ_j} · R_j[flag(θ,A), flag(θ,B)] · (c − k_j) ]                       (K3-SOS)
                       k_j = #{ t ∈ tri_j : π_{N−1} ~ π_t }
           + Σ_F  α_F · E[ ε(π_{N−2},π_{N−1}) · 1{ H[π₀,…,π_{N−3}] ≅ F } ]                               (K2 linear)
           + Σ_τ  E[ ε(π_{N−2},π_{N−1}) · 1{θ has pattern τ} · S_τ[flag(θ,A), flag(θ,B)] ]                (K2-SOS)
```

and `t(H) = Pr[π₀π₁π₂ is a triangle] = T(H)/C(N,3)`. `val_c(H)` is a rational number depending only on the
isomorphism class of `H`.

**Certificate inequality.** A certificate is *valid with margin* `ε > 0` if

> **(★)**  `val_c(H) ≤ − ε · t(H)`  for every graph `H` on `N` vertices.

(So `val_c(H) ≤ 0` for triangle-free `H`.) This is a finite statement: `N`-vertex graphs up to isomorphism
(1044 for `N = 7`, 12346 for `N = 8`), exact rational arithmetic.

## 3. Main theorem

> **Theorem 1.** Suppose a certificate with constant `c` satisfies (★) for some `ε > 0`. Let `G` be a graph on
> `n ≥ 1` vertices with `4·e(G) ≥ n²` that contains at least one triangle. Then `G` has a triangle `uvw` with
> `d(u) + d(v) + d(w) > c·n`.
>
> **Corollary.** `h(n) > c·n` for every `n ≥ 3`; in particular `lim inf h(n)/n ≥ c`.

*Proof of the corollary.* A graph with more than `n²/4` edges contains a triangle (Mantel), so Theorem 1 applies
to it; `h(n)` is the minimum over such graphs of the maximum triangle degree sum. ∎

There is no `o(1)`, no threshold `n₀`, and no stability lemma. (That a bound for *all* `n` is not stronger than an
asymptotic one is seen independently by blow-ups: replacing every vertex of `G` by `m` independent copies
multiplies `n`, all degrees and `√e` by `m` and preserves triangles' degree-sum ratios, so
`h(nm)/(nm) ≤ h(n)/n` and `inf_{n≥3} h(n)/n = lim inf h(n)/n` (for `n ≤ 2` no graph has more than `n²/4` edges and
`h(n)` is not defined). The all-maps averaging below is the same phenomenon seen from the side of the
certificate.)

## 4. Proof of Theorem 1 (exact transfer)

Let `G`, `n` be as in the theorem, `V = V(G)`, and assume, for contradiction, that **(H1)** every triangle `uvw` of
`G` has `d(u)+d(v)+d(w) ≤ c·n`. By assumption **(H2)** `4e(G) ≥ n²`.

Let `φ = (φ₀,…,φ_{N−1})` be a uniformly random element of `V^N` — **all maps `{0,…,N−1} → V` are allowed,
injective or not** — and let `H_φ` be the pattern of `φ`, a graph on the vertex set `{0,…,N−1}`. Apply (★) to
`H_φ` and take expectations:

```
E_φ[ val_c(H_φ) ]  ≤  − ε · E_φ[ t(H_φ) ].                                                             (1)
```

**Lemma 1 (re-randomisation).** Let `π` be a uniformly random ordering of `{0,…,N−1}`, independent of `φ`. Then
`ψ := φ∘π = (φ_{π₀},…,φ_{π_{N−1}})` is uniformly distributed on `V^N`, i.e. its coordinates are independent uniform
vertices of `G`; and the pattern of `(ψ_{i₁},…,ψ_{i_m})` equals the pattern, inside the graph `H_φ`, of the
tuple `(π_{i₁},…,π_{i_m})`.

*Proof.* For fixed `π`, `φ ↦ φ∘π` is a bijection of `V^N`. The second statement is the definition of `H_φ`:
`π_a ~ π_b` in `H_φ` iff `φ_{π_a} φ_{π_b} ∈ E(G)`. ∎

Consequently every expectation over `π` in the definition of `val_c(H_φ)`, averaged over `φ`, is the
corresponding expectation over **independent uniform vertices** `ψ₀,…,ψ_{N−1}` of `G`, with "pattern" in place
of "induced labelled graph". We evaluate the five groups of terms. Throughout, `x_θ` denotes, for a tuple
`θ ∈ V^s` with pattern `σ`, the vector indexed by the `σ`-flags with `u` unlabelled vertices,

```
x_θ[a] = Pr_A[ flag(θ, A) = a ],        A uniform in V^u.
```

**Lemma 2 (SOS terms).** `E_φ E_π[ 1{θ has pattern σ}·Q_σ[flag(θ,A),flag(θ,B)] ] = E_θ[ 1{θ has pattern σ}·x_θᵀ Q_σ x_θ ] ≥ 0`.

*Proof.* By Lemma 1, `θ ∈ V^s`, `A ∈ V^u`, `B ∈ V^u` are independent and uniform (`s + 2u = N`). `flag(θ,A)`
depends only on `(θ,A)` and `flag(θ,B)` only on `(θ,B)`; conditionally on `θ` they are independent with law `x_θ`.
Hence the conditional expectation of `Q_σ[flag(θ,A),flag(θ,B)]` is `Σ_{a,b} x_θ[a] Q_σ[a,b] x_θ[b]`, which is
`≥ 0` because `Q_σ ⪰ 0`. ∎

**Lemma 3 (K3 terms).** Under (H1), for every K3-flag `F` and every `j`:

```
E_φ E_π[ 1{π₀π₁π₂ triangle, flag = F}(c − k) ] = E[ 1{ψ₀ψ₁ψ₂ is a triangle of G, flag = F} · (c − (d(ψ₀)+d(ψ₁)+d(ψ₂))/n) ] ≥ 0,
E_φ E_π[ 1{θ has pattern σ_j} R_j[flag(θ,A),flag(θ,B)] (c − k_j) ]
        = E_θ[ 1{θ has pattern σ_j} · (x_θᵀ R_j x_θ) · (c − Σ_{t∈tri_j} d(θ_t)/n) ] ≥ 0.
```

*Proof.* The last vertex `w = ψ_{N−1}` is uniform in `V` and independent of all other coordinates, and the
indicator and the flags do not involve it. `k` counts the `i ∈ {0,1,2}` with `w ψ_i ∈ E(G)`, so
`E_w[k] = (d(ψ₀)+d(ψ₁)+d(ψ₂))/n` **exactly** (`w` ranges over all `n` vertices; no vertex is excluded). The
pattern of `(ψ₀,ψ₁,ψ₂)` is a triangle iff `ψ₀ψ₁ψ₂` is a triangle of `G` (in particular the three vertices are
distinct), and then (H1) gives `c − E_w[k] ≥ 0`; the indicator is `≥ 0`. For the second identity argue as in
Lemma 2 for `A, B` (now `s + 2u + 1 = N`), and note that if `θ` has pattern `σ_j` then the vertices `θ_t`,
`t ∈ tri_j`, are pairwise adjacent in `G`, i.e. form a triangle of `G`, so (H1) applies; `x_θᵀ R_j x_θ ≥ 0`. ∎

**Lemma 4 (K2 terms).** For every graph `F` on `N−2` vertices and every `τ`:

```
E_φ E_π[ ε(π_{N−2},π_{N−1}) 1{H_φ[π₀..π_{N−3}] ≅ F} ] = (4e(G)/n² − 1) · Pr[ pattern(ψ₀,…,ψ_{N−3}) ≅ F ],
E_φ E_π[ ε(π_{N−2},π_{N−1}) 1{θ has pattern τ} S_τ[flag(θ,A),flag(θ,B)] ] = (4e(G)/n² − 1) · E_θ[ 1{θ has pattern τ} x_θᵀ S_τ x_θ ],
```

and both are `≥ 0` under (H2).

*Proof.* `ψ_{N−2}, ψ_{N−1}` are independent uniform vertices, independent of the other coordinates, and they are
adjacent with probability `2e(G)/n²` (ordered pairs; equal vertices are not adjacent). Hence
`E[ε(ψ_{N−2},ψ_{N−1})] = 2·(2e(G)/n²) − 1`. The remaining factor does not involve these two coordinates and is
`≥ 0` (a probability, resp. a nonnegative quadratic form as in Lemma 2 with `s + 2u = N − 2`). ∎

**Lemma 5 (triangles).** `E_φ[t(H_φ)] = Pr[ψ₀ψ₁ψ₂ is a triangle of G] = 6·T(G)/n³`. ∎

*End of the proof of Theorem 1.* By Lemmas 2–4 and the sign conditions `λ_F ≥ 0`, `α_F ≥ 0`, the left-hand side of
(1) is `≥ 0`. By Lemma 5 the right-hand side is `−6ε·T(G)/n³`. Hence `T(G) ≤ 0`, i.e. `G` has no triangle —
contradicting the assumption that it has one. So (H1) fails: some triangle has degree sum `> c·n`. ∎

**Remarks.**

1. *Error terms.* With the customary densities (random **injective** maps, `n ≥ N`) the identities of Lemmas 2–4
   hold only up to `O(1/n)`: `A` and `B` must be disjoint from each other and from `θ`, and
   `E_w[k] = (d(u)+d(v)+d(w) − 6)/(n − N + 1)`-type corrections appear. With all maps every identity is exact, so
   the "explicit error terms" of the transfer are all equal to zero. The only price is that (★) must hold for the
   patterns of non-injective maps as well; but these are again graphs on `N` vertices, and (★) is verified for
   *all* of them.
2. *Why no stability lemma is needed.* The injective version gives only `ε·t(G) ≤ C/n`, i.e. "few triangles",
   and one then needs a separate argument (Appendix A) that a graph with more than `n²/4` edges and few triangles
   has a triangle of degree sum close to `3n/2`. The exact version gives `T(G) = 0`, which already contradicts
   Mantel's theorem.
3. The identities of Lemmas 2–5 were also tested by brute force in exact arithmetic on small host graphs: by the
   producing instance against the integer data used to build the semidefinite programs, and independently by the
   referee instance, which summed `val_c(H_φ)` over all `n^N` maps for 72 host graphs with the 7-vertex
   certificate and 27 host graphs with an 8-vertex certificate and compared with the right-hand sides of
   Lemmas 2–4 (all equal). These test programs are not part of the repository.

## 5. What a certificate must look like (forced equalities)

The complete balanced bipartite graphs satisfy (H1) vacuously and (H2) with equality. Applying the proof above to
`G = K_{m,m}` shows `E_φ[val_c(H_φ)] ≥ 0`, while (★) gives `val_c(H) ≤ 0` for the patterns `H_φ`, which are exactly
the complete bipartite graphs `K_{a,N−a}`, `0 ≤ a ≤ N/2` (all with positive probability). Therefore every valid
certificate satisfies

* `val_c(K_{a,N−a}) = 0` for all `a` (five graphs for `N = 8`), and
* `Q_σ b_σ = 0` for every type `σ` that is complete bipartite as a labelled graph, where `b_σ` is the vector of
  flag densities of the balanced complete bipartite graphon rooted at `σ`: `b_σ[f_j] = C(u,j)`, `f_j` the flag in
  which `j` unlabelled vertices lie on one side and `u−j` on the other (when `σ` has no labelled vertex, `f_j` and
  `f_{u−j}` are the same flag and the two values are added).

This is why rounding a numerical solution needs care (Eriksson's "projection onto the orthogonal complement of the
`K_{n/2,n/2}` flag vectors"): in our rounding program the columns of `L` are projected exactly onto `b_σ^⊥`
(`L ← (b·b)L − b(bᵀL)`), and the multipliers `α_F` of the complete bipartite `(N−2)`-vertex graphs are then obtained
by solving the linear equations `val_c(K_{a,N−a}) = 0` exactly over `ℚ` (they are consistent because the
combination `Σ_a C(N,a)·val_c(K_{a,N−a})` vanishes identically once `Q_σ b_σ = 0`). The checkers do not rely on
any of this: they simply evaluate (★) for all graphs.

## 6. What the checkers verify

`verify_k3.py` (Python standard library only), `indep_k3.py` (independent organisation: all `N!` orderings of
every graph; needs NumPy for integer indexing) and `referee_check.py` (standard library only; written by a separate
referee instance from Sections 1–2, with its own generation of the list of graphs and a different organisation of
the sums) each

1. check the format: integer matrices `L`, positive integer denominators, `λ_F ≥ 0`, `α_F ≥ 0`, `s + 2u = N`,
   `s + 2u + 1 = N` with `tri_j` a triangle of `σ_j`, `s + 2u = N − 2`, the graphs `F` pairwise non-isomorphic;
2. check that the list of `N`-vertex graphs is complete and irredundant (pairwise different canonical forms, and
   the orbit sizes `N!/|Aut|` add up to `2^{C(N,2)}`);
3. compute `val_c(H)` exactly for every graph of the list, check `val_c(H) ≤ 0` for the triangle-free ones, and
   output `ε = min_{H: t(H)>0} (−val_c(H)/t(H))`, which must be positive.

Then (★) holds with this `ε`, and Theorem 1 gives `h(n) > c·n` for all `n ≥ 3`.

**File format `erdos1033-k3-v1` (JSON).** `N`; `c = [num, den]`; `graphs` = all `N`-vertex graphs, each as the list
of neighbourhood bitmasks; `sos` = list of `{s, u, sigma, den, L}` (`Q_σ = L·Lᵀ/den`); `k3lin = {den, lam}`
(`λ_F = lam[F]/den`, `F` running over the K3-flags with `N−4` unlabelled vertices in increasing canonical code);
`k3sos` = list of `{s, u, sigma, tri, den, L}`; `k2lin = {graphs, alpha}` (`α_F = num/den` for the listed
`(N−2)`-vertex graphs); `k2sos` = list of `{s, u, sigma, den, L}`; `eps` = the value found when the certificate was
written (the checkers recompute it and do not use this field). All numbers are integers of arbitrary size.

## 7. Certified constants (exact) and a corollary

Certificates accepted by all three checkers, with the same exact fraction for `ε` (exact values, file hashes and
the logs of the runs are in `RESULTS.md` and `logs/`):

| N | graphs | c | ε (exact value in the checker output) | file |
|---|---|---|---|---|
| 7 | 1044 | 4574/3125 = 1.46368 | ≈ 5.67·10⁻¹⁰ | `certs/cert_k3_N7_c146368.json` |
| 8 | 12346 | 7319/5000 = 1.4638 | ≈ 3.12·10⁻⁸ | `certs/cert_k3_N8_c146380.json` |
| 8 | 12346 | 29277/20000 = 1.46385 | ≈ 9.94·10⁻⁹ | `certs/cert_k3_N8_c146385.json` |
| 8 | 12346 | 11711/8000 = 1.463875 | ≈ 4.34·10⁻¹⁰ | `certs/cert_k3_N8_c1463875.json` |

> **Theorem 2.** For every `n ≥ 3`, every graph on `n` vertices with more than `n²/4` edges (indeed: with at least
> `n²/4` edges and at least one triangle) contains a triangle `uvw` with `d(u)+d(v)+d(w) > (11711/8000)·n`.
> Hence `1.463875 ≤ inf_{n≥3} h(n)/n = lim inf h(n)/n ≤ 385/263 = 1.4638783…`.

*Proof.* Theorem 1 and the last 8-vertex certificate of the table (`c = 11711/8000`, added on 10 December 2026). The upper bound `385/263` is the explicit graph on 3682 vertices
of the corollary below, which is checked exactly in this repository. ∎

The better upper bound `c* = 1.4638772269…` (Wouter CvB's optimisation of rickyc's butterfly blow-up, see
Section 0) is cited, not re-proved here; with it the window for `lim inf h(n)/n` has width `2.23·10⁻⁶`.

**Corollary (an exact value).** The explicit graph of `../constructions/verify_upper_3682.py` /
`../constructions/Erdos1033Better.lean` has
`n = 3682` vertices, `3389282 > n²/4` edges, and all its triangles have degree sum `5390`; so `h(3682) ≤ 5390`.
Theorem 2 gives `h(3682) > 1.463875·3682 = 5389.98…`. Therefore **`h(3682) = 5390`**. (Likewise, the `t`-fold
blow-up family of that file gives `h(3682t) ≤ 5390t`, and `h(3682t) = 5390t` as long as `(5390 − 3682c)·t < 1` for
the certified `c`; for `c = 1.463875` this means `t ≤ 81`. Already the 7-vertex certificate gives `h(3682) = 5390`.)

**How close the scheme gets to `c*` (not a theorem; rewritten on 10 December 2026).** For `N = 7` the best
constant of the scheme is `≈ 1.4637 < c*`. For `N = 8` the last exact certificate has `c = 1.463875 = c* − 2.23·10⁻⁶`.
An earlier version of this paragraph said that the 8-vertex relaxation looked tight and proposed to prove
`lim h(n)/n = c*` by a certificate over `ℚ(c*)` with `val_{c*}(H) ≤ 0` for all `H` and a positive multiple of the
basic term `E[1{π₀π₁π₂ triangle}(c − k)]`. **No such certificate exists, for any `N`**: the butterfly graphon is
not the only extremal one, and averaging over a suitable other extremal graphon forces every certificate at `c*`
to satisfy `val_{c*}(H) = 0` for all `H` with all triangle-flag multipliers equal to `0`. The short argument, and
a double precision computation suggesting that on 8 vertices not even such an identity exists (so that the best
constant of the 8-vertex scheme would be strictly below `c*`), are in `RESULTS.md`, section 6. That section has
not been seen by the referee instance.

## Appendix A. Eriksson's stability lemma, with a proof in prose

This appendix is **not used** for Theorem 1. It records the lemma that finishes the argument when one works with
injective densities, where the certificate only yields "few triangles". **Lemma S, with exactly these constants,
is Eriksson's** (file `Stability.lean` of his repository); nothing in it is ours except the write-up of the proof.

> **Lemma S (degree-sum stability).** Let `G` be a graph on `n` vertices with `4e(G) > n²`, let `η > 0`, and suppose
> the number of triangles satisfies `T(G) ≤ 6η³n³`. Then `G` contains a triangle `uvw` with
> `d(u)+d(v)+d(w) ≥ (3/2 − 9η)·n`.

*Proof.* We may assume `η < 1/6` (otherwise the bound is `≤ 0` and Mantel's theorem provides a triangle).

*Step 1 (Moon–Moser / Goodman).* For an edge `uv`, `|N(u) ∩ N(v)| ≥ d(u) + d(v) − n`. Summing over the
`2e(G)` ordered edges and using `Σ_{(u,v)} (d(u)+d(v)) = 2Σ_v d(v)²`:

```
6·T(G) = Σ_{(u,v) ordered edge} |N(u)∩N(v)| ≥ 2 Σ_v d(v)² − 2n·e(G).
```

Since `Σ_v (2d(v) − n)² = 4Σ_v d(v)² − 8n·e(G) + n³`, this reads

```
12·T(G) ≥ Σ_v (2d(v) − n)² + n·(4e(G) − n²).                                                          (A1)
```

(With `T(G) = 0` this is Mantel's theorem: `4e(G) ≤ n²`.)

*Step 2 (few low-degree vertices).* Let `S = {v : d(v) < (1/2 − 3η)n}`. Each `v ∈ S` has `(2d(v) − n)² > 36η²n²`,
so by (A1) and `4e(G) > n²`: `|S|·36η²n² < 12·T(G) ≤ 72η³n³`, i.e. `|S| < 2ηn`.

*Step 3 (deleting them keeps the Mantel condition).* `G' = G − S` has `n' = n − |S| ≥ 1` vertices and

```
e(G') ≥ e(G) − Σ_{v∈S} d(v) > n²/4 − |S|(1/2 − 3η)n = (n − |S|)²/4 + |S|·(3ηn − |S|/4) ≥ n'²/4,
```

because `|S| < 2ηn ≤ 12ηn`. (If `S = ∅` this is the hypothesis.)

*Step 4.* By Mantel's theorem `G'` contains a triangle `uvw`. Its vertices are not in `S`, so each has degree
`≥ (1/2 − 3η)n` in `G`, and `d(u)+d(v)+d(w) ≥ (3/2 − 9η)n`. ∎

*How it is used in the injective route.* Suppose a certificate gives, for graphs on `n ≥ N` vertices satisfying
(H1) and `4e > n²`, only `ε·T(G)/C(n,3) ≤ C_err/n` with an explicit constant `C_err` (coming from the overlap
corrections mentioned in Remark 1). Choose `η = (3/2 − c)/9 > 0`. For `n > C_err/(36 ε η³)` we get
`T(G) ≤ C_err n²/(6ε) < 6η³n³`, so Lemma S yields a triangle of degree sum `≥ (3/2 − 9η)n = c·n`. This is the
argument of Eriksson (with `n₀ ≈ 1.3·10¹³` for his 7-vertex certificate at `c = 117/80`); Arun uses an analogous
split with a different elementary lemma. Theorem 1 replaces this by an argument valid for all `n`.

## Appendix B. Monotonicity in `c` and the numerical threshold

The conclusion of Theorem 1 for a constant `c` trivially contains the conclusion for every smaller constant. For
each `N` put `c_N = sup{c : a certificate with margin ε > 0 exists}`; then `c_N ≤ c_true := inf_{n≥3} h(n)/n ≤ 1.4638772269…`
(the butterfly blow-up of Wouter CvB after rickyc gives the last inequality). Numerically (double precision
interior point method, see `RESULTS.md`) the margin `ε_N(c)` of the best normalised certificate decreases to `0` as
`c ↑ c_N`.
