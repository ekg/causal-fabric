# Round-18 wave-4 lane `round18_moment_asymptotic` — does the gauge-correct orbit-closure `M(T)` / moment polytope `Delta_T` determine all universal spectral points or the asymptotic restriction preorder?

Owner: `round18-moment-asymptotic` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MAS-` · directory `experiments/round18_moment_asymptotic/` ·
test file `tests/test_round18_moment_asymptotic.py` · base `d34c40d`.

Commands:

```bash
python3 -m experiments.round18_moment_asymptotic.run_all
python3 -m pytest -q tests/test_round18_moment_asymptotic.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over Q,
GF(2) bit masks, exact Gaussian integers (integer pairs) for `mu_4` diagonal
gauges, and prime-factorised `Q[log_2 p]` expressions for entropy values
(log comparisons by integer cross-multiplication).  Weighted-support moment
certificates declare rational squared weights whose positive square roots are
the amplitudes.  There is **no floating point, no randomness, no wall clock,
no third-party library and no sibling-lane import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Committed sibling lanes and root documents are read at most as text; they are
never imported or edited.  Bounded finite computations carry declared caps and
certify finite facts only.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response ids: `my0y8qm5shxyk5` (CVZ Proposition 1.6;
VBCLNWZ25 Theorem 1.4/1.9; WDGC13 W pyramid), `my0y92y33hm6r0` (Faddeev
entropy characterisation; 3x3x3 Kronecker polytope context).  `fetch_content`
response ids: `my0y8cvdvp67e1` (arXiv:1709.07851 abstract), `my0y8cn19xd5vk`
(arXiv:2503.22633 abstract), `my0y8crutan7do` (arXiv:1208.0365 abstract),
`my0y8xeycr8smb` (arXiv:2503.22633v1 HTML full text), `my0y8wau6h7mdz`
(arXiv:1709.07851 ar5iv HTML), `my0y92xjgrcjup` (arXiv:1208.0365 ar5iv HTML).
Exact versions, URLs, theorem labels and declared ASCII snippet SHA-256 hashes
are in `data/results.json["primary_sources"]` and Section 11.

Status labels: **proved** (exact argument/certificate in this lane),
**independently reproduced** (exact certificate recomputed here agreeing with a
committed sibling value), **conditional** (explicit cited external theorem is a
premiss), **open**, **negative/refuted**.

---

## 0. Short answer to the lane question

Let (Q) be: `M(T) = M(S)` implies `xi(T) = xi(S)` for every universal spectral
point `xi`; let (O) be: every universal spectral point is an orbit-supremum
`F_psi(T) = sup_{mu in M(T)} psi(mu)`.  This lane sharpens what is provable
unconditionally and what remains open:

1. **Determination hierarchy (MAS-1, proved from cited convexity/rational
   vertices).**  `M` is exactly as informative as the family of all orbit
   suprema (`M(T) = M(S)` iff all continuous `psi` agree).  `Delta_T` is a
   rational convex polytope (cited `2503.22633v1` Theorem 1.2), hence
   `Delta_T = Delta_S` iff all rational linear support functionals `Lambda_w`
   agree.  For `n = 3`, `M` and `Delta` coincide as profile regions, so (Q) for
   `n = 3` is **equivalent** to determination by the countable family
   `{Lambda_w}`, and `M(T) != M(S)` always admits a rational linear separator.
   Exact witness: `D_2` vs `W_3` (matched profile `{2/3,1/3}`) are separated by
   `w = (-1,-1,-1)` with sup `-3/2` (full box) vs `-2` (W pyramid); the point
   `p0 = (1/2,1/2,1/2)` lies in `Delta(D_2)` but not `Delta(W_3)`.
2. **Orbit-suprema are not closed under sums/products (MAS-2, proved).**  On
   `W_3` the three single-cut entropy orbit-suprema are each `1` bit (`F = 2`),
   product `8 = 2^3`; the orbit-supremum of the **sum** of the three entropies
   is `3 h(2/3) = 3 log_2 3 - 2` bits (`F = 27/4`), strictly less than `8`
   because `27 < 32`.  On `D_2` the flat point is in `Delta(D_2)` and the joint
   value is `8`, equal to the product.  So a functional optimised over `M(T)` is
   not automatically multiplicative/additive: the CVZ quantum functionals are
   universal spectral points because of their representation-theory proof, not
   because of the definition of `M`.  This is a structural obstruction to a
   naive proof of (O), **not** a refutation of (O).
3. **Flat-majorisation-minimum / Schur-concave theorem (MAS-3, proved;
   majorisation direction corrected).**  On all-cuts-flat tensors the
   identity profile `mu* = (flat_{r_b})_b` is the unique **minimum** of `M(T)`
   in the product majorisation order (every filtered cut spectrum has rank
   `r_b` and majorises the flat spectrum — flat is the uniform/minimum-concentration point).  Hence every CVZ lower quantum
   functional equals `sum_b theta_b log_2 r_b` for all `theta`, every single-cut
   Renyi orbit-supremum of every order equals `log_2 r_b`, and every
   orbit-supremum with a coordinatewise Schur-monotone objective collapses to
   the cut ranks.  Matched all-cuts-flat pairs are therefore blind to the whole
   coordinatewise Schur-monotone class; only non-Schur-monotone multi-cut
   trade-off functionals (e.g. general `Lambda_w`) can separate them.
4. **Matched pairs remain open (MAS-4).**  Exact profiles, ranks, flatness,
   balance, CVZ values, partial-transpose ranks and slice-space rank lower
   bounds are recomputed exactly (independently reproducing sibling values):
   `Delta_4/M_2` flat `[4,4,4]`; `Y_3/U_3` flat `[3,3,3]`; `OA_plus/OA_minus`
   flat `[4,16,16,4,16,4,4]`; `T_trivial/T_pauli/T_alternating` flat
   `[4,4,16,4,16,4,4]`.  No `M`-equality is proved or refuted for
   `T_trivial/T_pauli`, `OA_plus/OA_minus`, `Y_3/U_3`; `Delta_4/M_2` differs
   conditionally on cited Theorem 1.4.  No universal spectral point separator is
   constructed on any matched pair.
5. **Noncommutative cocycle family collapses to two classes (MAS-5, proved).**
   For `G = F_2^2` there are exactly `16` normalised `±1` cocycles,
   `2` normalised coboundaries and `dim H^2(F_2^2; F_2) = 3`; the alternating
   commutator bicharacter takes two values with `8` cocycles each.  The `64`
   `mu_4` diagonal gauges with `delta-beta in {±1}` (`32` normalised-preserving)
   partition the `16` cocycles into exactly **two orbits of size 8**, precisely
   the alternating-bicharacter classes; every one of the `16` three-party
   tensors `A_q` maps by a diagonal gauge to `A_trivial` or `A_pauli` and every
   one of the `16` four-party duplicated-output tensors `T_q` maps to
   `T_trivial` or `T_pauli`.  Exact integer matrices give `(F^3) A_trivial =
   16 Delta_4` (Walsh-Hadamard, `F^2 = 4I`, `det F = 16`) and `(Phi^3) A_pauli`
   followed by a party-2 transpose `= 4 M_2` (Wedderburn `det Phi = 4`,
   transpose `det P = -1`).  Therefore `M`-equality over the whole `16`-member
   three-party family is `GL^3`-equivalent to the single pair `(Delta_4, M_2)`,
   and over the four-party family reduces to `M(T_trivial) = M(T_pauli)`.
6. **`omega > 2` relation (MAS-6, conditional).**  `xi(Delta_4) = 4` for every
   universal spectral point `xi`; `omega > 2` ⇔ `R~(M_2) = 2^omega > 4` ⇔
   `∃ xi` with `xi(M_2) > 4 = xi(Delta_4)` ⇔ `M_2` is not an asymptotic
   restriction of `Delta_4`.  If `omega = 2` then every universal spectral point
   agrees on `Delta_4` and `M_2` while their moment polytopes still differ
   (conditional on Theorem 1.4), so at this pair `M` is strictly finer than the
   spectral value vector.  Asymptotic restriction does not imply moment polytope
   inclusion (`2503.22633v1` Theorem 1.9 / Example 4.4), so `Delta` cannot
   determine the asymptotic restriction preorder (contrast `n = 2`, MAS-4).
7. **Region-level insufficiency and exact `p_4` (MAS-7).**  Nested rational
   regions `P1 ⊊ P2 ⊊ P3` in `[1/2,1]^3` have the same entropy supremum `1` bit
   for all `28` rational grid weightings while rational linear support
   functionals separate them (region-level, not a tensor pair).  The exact
   6-term `p_4` squared-weight certificate is recomputed in-lane.
8. **`n = 2` completeness (MAS-4/§7).**  Bipartite tensors: the matrix rank is
   the only universal spectral point (`f(r+s)=f(r)+f(s)`, `f(rs)=f(r)f(s)`,
   `f(1)=1` force `f(r)=r`), and `Delta` determines all spectral points and both
   restriction preorders.  The `n ≥ 3` failures are a genuine higher-arity
   phenomenon.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and
`sections.DEFINITIONS`.

| item | declaration |
|---|---|
| party set | `[n] = {0,...,n-1}`; labeled cut `A` = nonempty proper subset encoded by bit mask; canonical masks contain party 0 (n=2: `[1]`; n=3: `[1,3,5]`; n=4: `[1,3,5,7,9,11,13]`) |
| reduced state | `rho_A(T) = Tr_{A^c}|T><T| / <T,T>`; complementary nonzero spectra agree for pure tensors |
| profile `B(T)` | for every canonical cut, the ordered eigenvalue multiset of `rho_A(T)` |
| `M(T)` | `closure{ B((A_1 ⊗ ... ⊗ A_n)T) : A_i ∈ GL(V_i) }`, compact in the product of probability-measure spaces, contains `B(T)`, `G_GL`-invariant |
| `Delta_T` | moment/entanglement polytope `closure{ (spec rho_1(gT),...,spec rho_n(gT)) : g ∈ G_GL }`; `Delta_T = pi(M(T))` |
| cut rank | `r_A(T) = rank(rho_A(T))` = flattening rank; `G_GL`-invariant |
| flat / balanced | cut flat if `rho_A = P_support/r_A`; balanced (1-uniform) if every singleton cut is flat with `r_A = dim V_i`; all-cuts-flat (ACF) if every canonical cut is flat |
| universal spectral point | normalised `xi(<n>_k) = n`, restriction-monotone, tensor-multiplicative, direct-sum-additive (CVZ §1.1–1.2) |
| orbit-supremum | `F_psi(T) = sup_{mu in M(T)} psi(mu)`, `psi` continuous (additive real value; in bits for entropy); when comparing with universal spectral points we also record `2^{F_psi}` in the multiplicative CVZ convention, and the certificates label these exponential values `..._F`. CVZ lower quantum functional `E_theta(T) = sup_{mu in M(T)} sum_b theta_b H(mu_b)` |
| support functional | `Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma>`, `w ∈ Q^{d_1} × ... × Q^{d_n}` |
| (Q) / (O) | (Q): `M(T)=M(S) ⇒ xi(T)=xi(S)` for all `xi`; (O): every `xi` is some orbit-supremum. (O) ⇒ (Q), converse not proved |
| restriction / asymptotic | `S ≤ T` iff `S = (⊗ A_i) T` (local maps, possibly singular); `S <~ T` iff `S^{⊗ n} ≤ T^{⊗ (n+o(n))}` |
| fields | `int`, `Fraction`, GF(2) masks, exact Gaussian integers for `mu_4`, prime-factorised `Q[log_2 p]`; weighted-support tokens carry rational squared weights |
| spectra | diagonal rational Gram → diagonal entries; flat non-diagonal Gram → `tr/rank` via `G^2 r = tr(G) G`; else "spectrum not computed" (never estimated) |
| caps | support ≤ 512; Gram side ≤ 64; charpoly side ≤ 4; cocycle enumeration 9 free bits; `mu_4` gauge enumeration 64; region θ-grid 28; `Y_3/U_3` slice box 729; log-comparison exponent cap 4096 |

---

## 2. Theorem MAS-1 — determination hierarchy and `n = 3` rational linear reduction (`proved`, convexity/rationality cited)

* On the compact profile space, distinct compact subsets are separated by a
  continuous function; therefore
  `M(T) = M(S) ⇔ sup_{M(T)} psi = sup_{M(S)} psi` for all continuous `psi`.
  Every CVZ lower quantum functional `E_theta` (all `theta`) and every gauge
  point is an orbit-supremum, hence `M`-determined.
* `Delta_T` is a bounded convex polytope with rational vertices (cited
  `2503.22633v1` Theorem 1.2; `Delta_T = Delta(GL·T closure)`), so
  `Delta_T = Delta_S ⇔ Lambda_w(T) = Lambda_w(S)` for every rational `w`.
* For `n = 3`, every cut is a singleton, so `pi: M(T) -> Delta_T` is a
  bijection and `M(T) = M(S) ⇔ Delta_T = Delta_S`.  Two distinct rational
  polytopes are separated by a rational hyperplane (exact rational vertex
  coordinates); hence `M(T) != M(S)` implies `Lambda_w(T) != Lambda_w(S)` for
  some rational `w`.  Each `Lambda_w` is an orbit-supremum, so `M` determines
  `Lambda_w`.  Consequently, for `n = 3`, statement (Q) is **equivalent** to:
  every universal spectral point is determined by the countable family
  `{Lambda_w}_{w ∈ Q^d}`.  This isolates the exact analytic content of (Q) at
  `n = 3`; the remaining gap is whether a spectral point may depend on more
  than the moment polytope.

**Exact witness in action (`d2_w3_separation`, check C07).**  `D_2` (squared
weights `(1,2)`) and `W_3 = |011>+|101>+|110>` have matched profile
`{2/3,1/3}` at all three singleton cuts (ranks `[2,2,2]`, non-flat).  Applying
squared filter weights `(1, 1/2)` on party 0 of `D_2` maps the squared weights
`(1,2)` to `(1,1)`, i.e. to the flat profile `(1/2,1/2)^3`; hence
`p0 = (1/2,1/2,1/2) ∈ Delta(D_2)`.  By the cited WDGC13 three-qubit
classification the W-class polytope is `{lambda ∈ [1/2,1]^3 : lambda_1+lambda_2+lambda_3 ≥ 2}`;
`p0` has sum `3/2 < 2`, so `p0 ∉ Delta(W_3)`.  The rational support functional
`w = (-1,-1,-1)` takes sup `-3/2` over the full box and `-2` over the W pyramid
(exact minimisation of a linear functional on these rational polytopes).  The
uniform CVZ values agree/differ as well (`D_2`: `1` bit, `W_3`:
`log_2 3 - 2/3` bits, gap witness `27 < 32`).

---

## 3. Theorem MAS-2 — orbit-supremum non-additivity obstruction (`proved`)

For continuous `psi`, `F_psi(T) = sup_{mu in M(T)} psi(mu)`.  The family is closed
under pointwise maximum (`sup max(psi1,psi2) = max(sup psi1, sup psi2)`),
positive scaling and constants, but **not** under sums/products of objectives:
for any `psi1, psi2`, `2^{F_{psi1+psi2}(T)} ≤ 2^{F_{psi1}(T)} 2^{F_{psi2}(T)}`,
with strict inequality precisely when no single filter maximises both.  In the
state-vector/spectral-point convention the certificates denote these
exponential values by `..._F` (so `F = 2^{sup psi}`).

**Exact W_3 certificate (check C05).**

* For each singleton cut of `W_3`, rank `r = 2` and the identity Gram is
  `diag(1,2)`; the squared diagonal filter `(1,1/2)` gives `diag(1,1)`, flat.
  The single-cut entropy orbit-supremum is `log_2 2 = 1` bit, `F = 2`.
* Over the W-class pyramid the maximum of `sum_i h(lambda_i)` (`h` the binary
  entropy, `lambda_i ∈ [1/2,1]`, `sum >= 2`) is attained at the symmetric base
  point `(2/3,2/3,2/3)` by concavity/Jensen and monotonicity of `h` for
  `lambda ≥ 1/2`: value `3 h(2/3) = 3(log_2 3 - 2/3) = 3 log_2 3 - 2` bits,
  `F = 2^{3 log_2 3 - 2} = 27/4`.
* Strict comparison: `3 log_2 3 - 2 < 3` iff `3^3 = 27 < 32 = 2^5`.  Exact cube
  bracket for `(27/4)^{1/3}`: `9/5 < (27/4)^{1/3} < 19/10` (`729/125 < 27/4 <
  6859/1000` with integer cross-checks); `27/4` is not a rational cube
  (`4 = 2^2`, exponent not divisible by 3).
* On `D_2`, `p0 = (1/2,1/2,1/2)^3 ∈ Delta(D_2)` gives joint sum `3` bits,
  `F = 8`, equal to the product `2·2·2`.

Thus `F_{H_0+H_1+H_2}(W_3) = 27/4 < 8 = F_{H_0}(W_3)F_{H_1}(W_3)F_{H_2}(W_3)`.
The CVZ quantum functionals `F_theta` are nevertheless multiplicative and
additive on all complex tensors; this is a theorem of CVZ (via invariants,
quantum entropy and the entanglement polytope), not a consequence of the
orbit-supremum definition.  No non-orbit-supremum universal spectral point is
constructed; (O) remains open (OPEN-MAS2).

---

## 4. Theorem MAS-3 — flat-majorisation-minimum / Schur-concave theorem (`proved`; corrected direction)

**Statement.**  Let `T` be all-cuts-flat with cut ranks `r_b`.  For every
`g = ⊗ g_i ∈ G_GL` and every cut `b`:
`rank rho_b(gT) = r_b` (flattening rank is `GL`-invariant) and `spec rho_b(gT)`
is a probability vector on at most `r_b` outcomes, hence **majorises** the
flat vector `(1/r_b,...,1/r_b)` (flat is the uniform majorisation minimum).
Therefore `mu* = (flat_{r_b})_b = B(T)` is the **unique minimum** of `M(T)` in
the product majorisation order.  The entropy/Schur-concave supremum is still
attained at this minimum because entropy is Schur-concave; the old "maximum"
wording in the lane snapshot was reversed and is corrected here.

**Consequences.**
1. For every `theta ∈ P(B)`, `E_theta(T) = sup_{M(T)} sum_b theta_b H(mu_b) =
   sum_b theta_b log_2 r_b`; for `n = 3` all `theta` are singleton-supported, so
   the CVZ upper functional equals this too (CVZ Theorem 3.30).
2. Every single-cut Renyi orbit-supremum (all orders `alpha`, including
   `alpha = 0, 1, 2, inf`) and every power-sum orbit-supremum equals its value
   at `mu*`, determined by the cut-rank vector alone.
3. Every orbit-supremum (or orbit-infimum) whose objective is coordinatewise
   Schur-monotone in the cut eigenvalue vectors equals its value at the
   cut-rank vector.  Hence **matched all-cuts-flat pairs are blind to the whole
   coordinatewise Schur-monotone orbit-supremum class**; a separator must be a
   non-Schur-monotone multi-cut trade-off functional (general `Lambda_w` is the
   natural candidate).

**Exact certificate (check C04).**  All declared flat tensors have identity
profile flat; the declared diagonal filter probes preserve all cut ranks
exactly; the entropy bound `H(p) ≤ log_2 r` is checked exactly on rational
distribution grids for `r = 2, 3, 4` (`H(1/3,2/3) = log_2 3 - 2/3 < 1` since
`27 < 32`); flat CVZ values are computed exactly in the `Q[log_2 p]` lattice
(`log_2 2` folded into the rational part).  Recontructed matched values:
`T_trivial/T_pauli/T_alternating` uniform `18/7`, singleton `2`, two-two
`10/3`; `OA_plus/OA_minus` uniform `20/7`, singleton `2`, two-two `4`;
`Delta_4/M_2` uniform `2`; `Y_3/U_3` uniform `log_2 3`.  This theorem is a
generalisation of the sibling flat evaluation and is independent of
`omega > 2`.

---

## 5. Theorem MAS-4 — matched-pair exact ledger (`proved` exact certificates + cited items)

| tensor | arity/dims | support | canonical profile ranks | all flat | balanced | CVZ exact values |
|---|---|---|---|---|---|---|
| `Delta_4 = <4>_3` | 3/(4,4,4) | 4 | `[4,4,4]` | yes | yes | uniform `2` |
| `M_2` (2×2 matmul) | 3/(4,4,4) | 8 | `[4,4,4]` | yes | yes | uniform `2` |
| `Y_3 = <3>_3` | 3/(3,3,3) | 3 | `[3,3,3]` | yes | yes | uniform `log_2 3` |
| `U_3 = cw_2` | 3/(3,3,3) | 6 | `[3,3,3]` | yes | yes | uniform `log_2 3` |
| `OA_plus/OA_minus` | 4/(4,4,4,4) | 16 | `[4,16,16,4,16,4,4]` | yes | yes | uniform `20/7`, singletons `2`, 2+2 `4` |
| `T_trivial/T_pauli/T_alt` | 4/(4,4,4,4) | 16 | `[4,4,16,4,16,4,4]` | yes | yes | uniform `18/7`, singletons `2`, 2+2 `10/3` |
| `D_2` | 3/(2,2,2) | 2 (weights) | `[2,2,2]` | no `{2/3,1/3}` | no | separated from `W_3` |
| `W_3` | 3/(2,2,2) | 3 | `[2,2,2]` | no `{2/3,1/3}` | no | separated from `D_2` |
| `GHZ_3` | 3/(2,2,2) | 2 | `[2,2,2]` | yes | yes | flat |

**OA field-table guard.**  The GF(4) multiplication table used here is the
standard field table with identity `1` and `omega^2 = omega + 1` (encodings
`0,1,2,3` with `2*2=3, 2*3=1, 3*3=2`); this is the corrected table (the
committed `geometry_monotones` GF(4) bug is *not* reproduced).  Both OA tensors
are balanced and flat `[4,16,16,4,16,4,4]`.

**Partial transpose and balanced rigidity (`pt_and_rank`, check C10).**
`rho_{01}` of `T_trivial | T_pauli | T_alternating` has rank `4`; PT rank of
`rho_{01}` (transpose on party 0) is `4 | 16 | 4`.  Applying the **spectator
filter** `diag(1,2,1,1)` on party 2 of `T_trivial` leaves `rank rho_{01} = 4`
and raises the PT rank to `16`; so PT rank is an `LU`-only invariant, not a
`GL` invariant/monotone.  On balanced tensors any invertible local map between
balanced representatives satisfies `A_i A_i^dag ∝ I`, hence by polar
decomposition is a scalar times a unitary (1-uniform rigidity), so non-`LU`
implies non-`GL`.  `T_alternating` maps to `T_trivial` by the diagonal gauge
`beta(a) = (-1)^{a_1 a_2}`.

**`Y_3` vs `U_3` rank separation (`y3_u3_rank`, check C10).**  `rank(Y_3) = 3`
(support and flattening rank 3).  The party-0 slice space of `U_3` consists of
`M(alpha,beta,gamma) = [[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]]`
(dimension 3, exact linear parametrisation).  Exact polynomial arithmetic
gives `det M = -alpha(beta^2 + gamma^2)` and all nine 2x2 minors
(`-beta^2, -beta gamma, -alpha gamma, -beta gamma, -gamma^2, alpha beta,
-alpha gamma, alpha beta, alpha^2`); their common zero locus over C is
`(alpha,beta,gamma) = (0,0,0)` (since `-beta^2`, `-gamma^2`, `alpha^2` are
among the minors), so the slice space contains **no nonzero rank-one element**
and has dimension 3.  If `rank(U_3) ≤ 3`, the slice space would be spanned by
at most 3 rank-one matrices and would contain a rank-one element; hence
`rank(U_3) ≥ 4`.  A bounded integer box (`[-4,4]^3`, 729 tuples) has rank
histogram `{0:1, 2:88, 3:640}` and zero rank-one elements (supporting finite
check).  Support gives `rank(U_3) ≤ 6`; the matching exact value `rank_C(U_3)=4`
is cited from committed Round 17.  Thus `Y_3` and `U_3` are not `GL`-equivalent
while their complete flat profiles and all CVZ values agree.

**Status.**  `M`-equality is **open** for `Y_3/U_3`, `OA_plus/OA_minus`,
`T_trivial/T_pauli`, and `Delta_4/M_2` (the last differs conditionally on cited
`2503.22633v1` Theorem 1.4 via `p_4`).  No universal spectral point separator
is constructed on any matched pair.

---

## 6. Theorem MAS-5 — noncommutative `F_2^2` cocycle reduction (`proved`)

Let `G = F_2^2` (labels `a = 2a_1 + a_2`, group law XOR) and
`A_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,a+b>`,
`T_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,a+b,a+b>`.

* **Exact cohomology (over `F_2` coefficients).**  Normalised cocycles
  `q(0,b) = q(a,0) = 0` with the cocycle identity form a 4-dimensional `F_2`
  space (`16` elements, exhaustively enumerated over all `2^9 = 512` free
  assignments).  Normalised coboundaries `delta f(a,b) = f(a)+f(b)+f(a+b)` with
  `f(0)=0` form a 1-dimensional space (`2` elements).  Hence
  `dim H^2(F_2^2; F_2) = 3`.  (Over `C^*` coefficients the cohomology is the
  alternating bicharacter space, dimension 1: this coefficient distinction is
  stated in the results and is not conflated.)
* **Alternating commutator invariant.**  `beta_q(a,b) = (-1)^{q(a,b)+q(b,a)}`
  is gauge-invariant; on the 16 cocycles it takes exactly two values (the zero
  alternating part and the unique nonzero alternating bicharacter), `8`
  cocycles each.
* **Gauge orbits.**  The `64` diagonal gauges `beta(a) = i^{e(a)}`,
  `e ∈ Z_4^4`, with `delta-beta(a,b) = i^{e(a)+e(b)-e(a+b)} ∈ {±1}` for all
  `a,b` (`32` preserve normalisation, `e(0)=0`), act on the `16` normalised
  cocycles and produce exactly **two orbits of size 8**, precisely the two
  alternating-bicharacter classes.
* **Tensor-level reduction (exact Gaussian integers).**
  - `A_{G,alpha}`: every one of the 16 tensors is mapped by a diagonal gauge
    `(beta(a), beta(b), beta(a+b)^{-1})` to `A_trivial` (trivial class) or
    `A_pauli` (Pauli class).
  - `T_{G,alpha}`: every one of the 16 tensors is mapped by
    `(beta(a), beta(b), beta(a+b)^{-1}, 1)` (party 4 spectator) to
    `T_trivial` or `T_pauli`.
  - All 16 each verified exhaustively; the computation is finite and exact.
* **Exact GL relations (`gl_relations`, check C12).**
  - Walsh-Hadamard `F[x][a] = (-1)^{popcount(x&a)}`: `F^2 = 4I`, `det F = 16`,
    `(F ⊗ F ⊗ F) A_trivial = 16 Delta_4` (exact integer tensor identity).
  - Wedderburn `Phi` (columns the row-major vectorisations of `I, Z, X, ZX`):
    `det Phi = 4`; `(Phi ⊗ Phi ⊗ Phi) A_pauli` followed by the transpose
    permutation on party 2 (`det P = -1`) equals `4 M_2` (2503.22633
    convention).  The Pauli matrices satisfy `P_a P_b = omega(a,b) P_{a+b}`
    with `omega = (-1)^{a_1 b_2}` (all 16 products checked).
  - Diagonal gauge `beta(a) = (-1)^{a_1 a_2}` maps `A_alternating -> A_trivial`
    and `T_alternating -> T_trivial`.

**Consequences.**  (i) `M`-equality over the entire 16-member three-party
cocycle family is `GL^3`-equivalent to the single pair `(Delta_4, M_2)`, which
is `omega > 2`-governed for spectral points and conditionally separated for
moment polytopes (Theorem 1.4).  (ii) `M`-equality over the 16-member
four-party duplicated-output family reduces to the single pair
`M(T_trivial) = M(T_pauli)` (OPEN-MAS4).  (iii) The twisted group algebra
`C_alpha[G]` (centre dimension `4` for the trivial class, `1` for the Pauli
class) supplies no restriction-monotone cost here; the noncommutativity is
visible as orbit inequivalence/rank, not as a spectral-point separator.

---

## 7. Theorem MAS-6 — `omega > 2` equivalence and asymptotic no-go (`conditional`)

Let `xi` range over universal spectral points.

1. `xi(Delta_4) = xi(<4>_3) = 4` for every `xi` (normalisation, CVZ Example 1.4).
2. `xi(Delta_4) ≤ xi(M_2)` for every `xi`, because `Delta_4 <~ M_2` (Strassen
   `Q~(M_2) = 4`, carried).
3. Equivalences (from CVZ Proposition 1.6 `R~(a) = max_xi xi(a)` and CVZ
   Theorem 1.1):
   ```
   omega > 2  <=>  R~(M_2) = 2^omega > 4
              <=>  exists universal spectral point xi with xi(M_2) > 4 = xi(Delta_4)
              <=>  M_2 is not an asymptotic restriction of Delta_4.
   ```
   Exact rational arithmetic: `2^omega > 4` for `omega = 5/2` (`2^5 = 32 > 16 =
   2^4`) and `omega = 3` (`8 > 4`), equality at `omega = 2` (`4 = 4`).
4. If `omega = 2`, every universal spectral point agrees on `Delta_4` and `M_2`,
   while `Delta(Delta_4) != Delta(M_2)` still holds conditionally on cited
   Theorem 1.4: at this pair the moment polytope is strictly finer than the
   full spectral-point value vector.  This does not settle (Q).
5. Asymptotic restriction does not imply moment polytope inclusion (cited
   `2503.22633v1` Theorem 1.9; Example 4.4 is exactly `U_{m^2} <~ M_m` with
   `p_4 in Delta(U_4) \ Delta(M_2)`).  Degeneration does imply inclusion
   (cited Proposition 2.7); inclusion is not sufficient (distinct generic
   `GL`-orbits share the full Kronecker polytope).  Hence `T -> Delta_T` is not
   monotone for `<~` and cannot determine the asymptotic restriction preorder;
   contrast `n = 2`, where `Delta` does determine it exactly.
6. Conditionally on `omega > 2`, `Delta(M_2) ⊊ Delta(Delta_4)` holds while
   `M_2 <~ Delta_4` fails.  `omega > 2` remains open and no spectral separator
   is constructed.

---

## 8. Theorem MAS-7 — region-level entropy insufficiency and exact `p_4` (`proved` region-level; tensor-level conditional)

**(a) Region-level certificate (`region_certificate`, check C08).**  In the
three-qubit box `[1/2,1]^3` take `p0 = (1/2,1/2,1/2)`,
`v1 = (1,1/2,1/2)`, `v2 = (1/2,1,1/2)`, `v3 = (1/2,1/2,1)`,
`v4 = (1,1,1/2)` and nested convex regions
`P1 = {p0} ⊊ P2 = conv{p0,v1,v2} ⊊ P3 = conv{p0,v1,v2,v3,v4}`.  Every
coordinate `lambda_i ∈ [1/2,1]` has binary entropy `h(lambda_i) ≤ 1` with
equality iff `lambda_i = 1/2`; hence for every probability weighting
`theta` on the three parties, `sup_{P_j} sum_i theta_i h(lambda_i) = 1` bit
for all `j` (exactly verified on all 28 rational grid points
`theta_i = a_i/6`, `sum a_i = 6`; `p0` gives exactly 1).  Yet rational linear
support functionals separate the regions: `e_1` maxima `(1/2, 1, 1)` separate
`P1` from `P2`, and `e_3` maxima `(1/2, 1/2, 1)` separate `P2` from `P3`.
*Labelled honestly:* this is a statement about explicit rational convex
spectral regions, **not** a realised tensor pair.

**(b) Exact `p_4` certificate (`p4_certificate`, check C09).**

| key `(i,j,k)` | squared weight |
|---|---|
| `(0,0,0)` | `1/4` |
| `(0,1,1)` | `1/6` |
| `(1,0,1)` | `1/12` |
| `(0,2,2)` | `1/12` |
| `(1,1,2)` | `1/6` |
| `(1,2,3)` | `1/4` |

Weights sum to `1`; every rest-fibre is unique at each cut, so the reduced
Grams are exactly diagonal with marginals `(1/2,1/2,0,0)`, `(1/3,1/3,1/3,0)`,
`(1/4,1/4,1/4,1/4)`.  Hence `p_4 = (u_2|u_3|u_4)` lies in the full moment
polytope and, by the cited equality
`Delta(U_4) = Delta(C^4 ⊗ C^4 ⊗ C^4)`, in `Delta(Delta_4)`; non-membership
`p_4 ∉ Delta(M_2)` is cited `2503.22633v1` Theorem 1.4.  Tensor-level
strictness is conditional on that Theorem 1.4.

---

## 9. `n = 2` completeness and `n = 3` contrast (`proved`)

Bipartite tensors (matrices `M`): `rho_1 = M M^dag` and `rho_2 = M^dag M` have
equal spectra, so `Delta_T = {(p,p) : p majorised by the squared Schmidt
spectrum}`.  The restriction preorder on bipartite tensors is rank order; every
universal spectral point is `f(rank)`, and additivity `f(r+s)=f(r)+f(s)`,
multiplicativity `f(rs)=f(r)f(s)` and `f(1)=1` force `f(r)=r` (additivity gives
`f(n) = n f(1)`).  Hence the matrix rank is the only universal spectral point
and `Delta` determines all spectral points and both restriction preorders.

Exact certificate (`n2_completeness`, check C06):
`T = |00> + 2|11>` in `C^3 ⊗ C^3` has squared Schmidt spectrum
`(4/5, 1/5, 0)` (Gram `diag(1,4,0)`, trace 5); the invertible rational filter
`diag(1, 1/2, 1)` on party 0 sends the Gram to `diag(1,1,0)`, attaining the
flat point `(1/2,1/2,0)` exactly; the forced rank table `f(1..8) = 1..8`
satisfies additivity and multiplicativity on all sums/products `≤ 8`.  The
`n ≥ 3` failures collected in this lane are therefore genuine.

---

## 10. Conflation-risk register

- **C1** `B(T)` (one profile point) vs `M(T)` (whole filtered region) vs
  `Delta_T = pi(M(T))` (one-party shadow).
- **C2** `n = 3` (`M` and `Delta` coincide) vs `n ≥ 4` (`2|2` cuts add data).
- **C3** (Q) "`M` determines every spectral point value" vs (O) "every spectral
  point is an orbit-supremum".  (O) ⇒ (Q); the converse is not proved.
- **C4** orbit-supremum vs universal spectral point: the orbit-supremum class
  is not closed under sums/products (MAS-2), so being optimised over `M` does
  not by itself give multiplicativity/additivity.
- **C5** coordinatewise Schur-monotone orbit-suprema (collapse to cut ranks by
  MAS-3) vs non-Schur-monotone trade-off functionals (general `Lambda_w`).
- **C6** entropy vector (CVZ) vs moment region: CVZ entropy values are
  strictly coarser than linear support functionals at region level (MAS-7a) and
  conditionally at tensor level (`Delta_4/M_2`).
- **C7** `LU` invariant (PT rank) vs `GL` invariant vs monotone: the spectator
  filter witness `4 -> 16` shows PT rank is `LU`-only.
- **C8** `n = 2` completeness vs `n ≥ 3` failures.
- **C9** `F_2` coefficients vs `C^*` coefficients in `H^2`: `dim H^2 = 3` over
  `F_2` but `1` over `C^*` (alternating bicharacters); the gauge-orbit
  statement uses `mu_4` gauges preserving normalised cocycles.
- **C10** naming collision: in the `2503.22633` convention `U_3` is the unit
  tensor `<3>_3 = Y_3` (and `Delta(U_3) = Delta(C^3⊗C^3⊗C^3)` is known for
  `m ∈ {2,3,4}`, cited), while this and the sibling lanes use `U_3 = cw_2`;
  we write `Y_3 = <3>_3` and `U_3 = cw_2` throughout.
- **C11** region-level certificate vs realised tensor pair (MAS-7a vs 7b).
- **C12** finite bounded probes vs asymptotic/all-`n` statements: finite
  checks certify finite facts only.

---

## 11. Primary sources (exact versions, URLs, labels, response ids)

Fetched before any lane edit; full metadata and declared ASCII snippet hashes
are in `data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851`; fetch responses
   `my0y8cvdvp67e1` (abstract), `my0y8wau6h7mdz` (ar5iv HTML).  Used: §1.1
   spectral point axioms (a)–(d); Theorem 1.1 (spectral theorem); Example 1.4
   (gauge points); Proposition 1.6 (`Q~ = min`, `R~ = max`); §1.3 quantum
   functional `E_theta` as supremum over `Delta_t`; Theorem 3.30 singleton upper
   equality `E^theta = E_theta`.
2. **VBCLNWZ25** — M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter,
   J. Zuiddam, *The moment polytope of matrix multiplication is not maximal*,
   `arXiv:2503.22633v1` (28 Mar 2025), unrefereed v1 preprint;
   DOI `10.48550/arXiv.2503.22633`; `https://arxiv.org/abs/2503.22633`;
   `https://arxiv.org/html/2503.22633v1`; fetch responses `my0y8cn19xd5vk`
   (abstract), `my0y8xeycr8smb` (HTML full text).  Used: Definition 1.1;
   Theorem 1.2 (rational polytope); Theorem 1.4 (`p_c ∈ Delta(U_c) \ Delta(M_n)`);
   Corollary 1.5; Theorem 1.6 / Corollary 1.7; Theorem 1.9; Proposition 2.7;
   Example 4.4; §1 remarks (`Delta(U_4) = Delta(C^4⊗3)`, `Delta(C^m⊗3) =
   Delta(U_m)` for `m ∈ {2,3,4}` and open for larger `m`, generic full
   Kronecker polytope, explicit `p_4`, minrank).  Unrefereed v1 preprint.
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013) 1205–1208;
   DOI `10.1126/science.1232957`; `https://arxiv.org/abs/1208.0365`; fetch
   responses `my0y8crutan7do` (abstract), `my0y92xjgrcjup` (ar5iv HTML).  Used:
   three-qubit entanglement polytopes in largest-eigenvalue coordinates; W-class
   upper pyramid vs GHZ-class whole polytope; four-qubit W-class inequality.
4. **FADDEEV** — D. K. Faddeev (1956), *On the concept of entropy of a finite
   probabilistic scheme*; secondary summaries Csiszár (2008) and
   Baez–Fritz–Leinster (2011) retrieved via `web_search` response
   `my0y92y33hm6r0`.  Background context only (Faddeev characterisation of
   Shannon entropy); not a proof premiss.
5. **Carried / not re-fetched:** Strassen 1987 (`Q~(M_2) = 4`), Strassen 1988
   (`R~(M_2) = 2^omega`), Strassen 1969 (`rank(M_2) = 7`, and the 7-term
   decomposition), committed Round-17 `Q(i)` decomposition for `rank_C(U_3)=4`;
   carried as unverified primary metadata and recorded honestly.  The 3x3x3
   Kronecker polytope explicit description (Fra02; Manivel `arXiv:1411.3498`
   snippet via `my0y92y33hm6r0`) is context only and not a proof premiss.

Quote hashes are SHA-256 over the declared ASCII snippets listed in
`primary_sources[*].verified_ascii_snippet_sha256`; they are provenance checks
for the recorded snippets, not full-document hashes.

---

## 12. Open ledger and residual risks

Open problems (also in `data/results.json["open_problems"]`):

- **OPEN-MAS1** (Q): for `n ≥ 3`, does `M(T) = M(S)` imply `xi(T) = xi(S)`
  for every universal spectral point `xi`?  True for `n = 2`; for `n = 3`
  equivalent to determination by the rational linear support functionals
  `{Lambda_w}`.
- **OPEN-MAS2** (O): is every universal spectral point an orbit-supremum?
  `(O) ⇒ (Q)`; orbit-suprema are not closed under sums/products (MAS-2); no
  non-orbit-supremum spectral point is constructed.
- **OPEN-MAS3** `M(Y_3) = M(U_3)`?
- **OPEN-MAS4** `M(T_trivial) = M(T_pauli)`?  (Reduces the 16-member 4-party
  duplicated-output cocycle family.)
- **OPEN-MAS5** `M(OA_plus) = M(OA_minus)`?
- **OPEN-MAS6** explicit universal spectral point separating `Delta_4` and
  `M_2` (equivalently `omega > 2`); and whether `omega > 2` lifts to an
  `n`-party separator.
- **OPEN-MAS7** universal spectral points not representable as orbit-suprema
  (e.g. edge/support points for `n ≥ 4`); no values on the matched pairs known.
- **OPEN-MAS8** for `n ≥ 4`, is `M`-equality strictly finer than
  `Delta`-equality (do `2|2` cut measures add data)?

Residual risks:

1. Reliance on the unrefereed v1 preprint `arXiv:2503.22633` (Theorem 1.4,
   Theorem 1.9, Proposition 2.7, Example 4.4); `p_4` membership in the full
   polytope is exact in-lane, non-membership is not re-proved.
2. Carried Strassen facts (`Q~(M_2)=4`, `R~(M_2)=2^omega`, `rank(M_2)=7`); the
   `omega > 2` equivalence is conditional on them.
3. The WDGC13 three-qubit W-pyramid inequality `lambda_1+lambda_2+lambda_3 ≥ 2`
   is read from the published classification and not re-proved; the flat point
   in `Delta(D_2)` and the exact linear functional values are proved in-lane.
4. MAS-7(a) is a region-level rational certificate, not a realised tensor pair;
   tensor-level strictness is conditional on Theorem 1.4.
5. Faddeev/Renyi entropy uniqueness is background context only (search snippets,
   not a proof premiss); the lane's inequalities are exact finite arithmetic.
6. `rank_C(U_3) = 4` is cited from committed Round-17 text; the lane proves
   `rank(U_3) ≥ 4` and `rank(Y_3) = 3` exactly (sufficient for non-GL).
7. `mu_4` gauge equivalences use complex invertible diagonal matrices (exact
   Gaussian integers); they are valid `GL^3/GL^4` equivalences over C, while the
   cohomology enumeration is over `F_2` coefficients (dim 3, vs dim 1 over C^*).
8. All finite certificates are bounded (support ≤ 512, Gram side ≤ 64, cocycle
   enumeration 9 free bits, `mu_4` gauges 64, region grid 28, slice box 729);
   no finite scan is promoted to an asymptotic theorem.
9. MAS-3 collapses coordinatewise Schur-monotone orbit-suprema only; it does not
   prove `M`-equality of any matched pair and gives no bound on general rational
   linear support functionals.
10. No priority or novelty over CVZ, Strassen, WDGC13, 2503.22633,
    Faddeev/Renyi or committed sibling lanes is claimed.

---

## 13. Reproducibility

```bash
python3 -m experiments.round18_moment_asymptotic.run_all
python3 -m pytest -q tests/test_round18_moment_asymptotic.py
```

The runner writes deterministic `data/results.json` (`sort_keys=True`,
`indent=2`, trailing newline, no floats) and `manifest.json` with SHA-256 hashes
of all owned sources, results bytes and check count.  It runs 14 deterministic
checks (`C01`–`C14`) with 0 failures in about 0.5 s: exact profile computations
for 12 declared tensors (including four 4-party dims `(4,4,4,4)` tensors),
exhaustive enumeration of `2^9 = 512` cocycle bit patterns, enumeration of the
`64` `mu_4` gauges and 16-element gauge orbits, `16x16` rational partial
transpose ranks, a `729`-point slice box scan and 28-point rational entropy
grid.  Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_moment_asymptotic.py`.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma is **refuted** by GHZ_3/GHZ_4 nonunitary stabilizers (R18AR-04). PT rank is LU-only; non-GL of T_trivial/T_pauli follows from R18AR-06/08 determinant GL invariant and full-rank singleton rigidity.
