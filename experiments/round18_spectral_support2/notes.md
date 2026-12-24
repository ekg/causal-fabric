# Round-18 Wave-12 lane `round18_spectral_support2` — universal spectral points and exact support/orbit functionals on matched tensors

Owner: `round18-spectral-support2` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18SSP2-` · directory `experiments/round18_spectral_support2/` ·
test file `tests/test_round18_spectral_support2.py` · base commit `83ad14b`.

Commands:

```bash
python3 -m experiments.round18_spectral_support2.run_all
python3 -m pytest -q tests/test_round18_spectral_support2.py
```

This lane owns only `experiments/round18_spectral_support2/**` and
`tests/test_round18_spectral_support2.py`.  Committed sibling lanes and root
documents are read at most as committed text; they are never imported,
executed or edited.  All central arithmetic is exact: Python `int`,
`fractions.Fraction` over Q, exact pairs over `Q(zeta_3)` (`zeta^2 = -1 - zeta`)
and a prime-factorised rational `Q[log_2 p]` lattice with exact integer-power
comparison.  There is **no floating point, no randomness, no wall clock, no
third-party library and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.  Bounded
computations carry declared caps and certify finite facts only.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response id: `my10o9hvtzyv24` (five queries: CVZ17
spectral points/quantum functionals; VBCLNWZ25 Theorem 1.4/`p_4`; SDW26
support functionals; ALP26 edge support functionals; WDGC13 three-qubit W
pyramid).  `fetch_content` response ids: `my10oceea28a13` (abstracts of
arXiv:1709.07851, 2503.22633, 1208.0365, 2601.21553, 2604.01386),
`my10oeuxtn0r0y` (arXiv:2503.22633v1 HTML full text and arXiv:1709.07851 ar5iv
HTML), `my10si9txtqnmr` (abstracts of arXiv:2604.18283, 2611.34664,
1606.06701).  Exact versions, URLs, DOIs, theorem labels and declared ASCII
snippet SHA-256 are in `data/results.json["primary_sources"]` and Section 7.
No priority or novelty over the cited authors or committed sibling lanes is
claimed.  **No unproved `omega > 2` claim is made anywhere.**

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate matching a
committed sibling value), **conditional** (explicit cited external theorem is a
premiss), **open**, **negative/refuted**.

---

## 0. Short answer

The lane attacks the target "universal spectral points and exact support/orbit
functionals on matched tensors" with exact finite certificates on a 33-tensor
catalogue (`T_trivial/T_pauli/T_alternating`, `OA_plus/OA_minus`, `m0/m1`,
`T_sk/S_prime`, `Y_3/U_3_cw2`, `Delta_4/M_2`, `W_3`, `GHZ_3`, `K_4`, the
`A_{G,alpha}` 3-party and `T_{G,alpha}` 4-party twisted group-algebra
families including `C_4`, `F_2^r`, `D_4`, `Q_8`, `Z_3^2`).  New exact results:

1. **Catalogue/profile ledger (SSP2-1, proved).**  Exact ranks, flatness,
   balance, concision, connectedness and complete labelled profile signatures
   for all 33 tensors; exact matched profiles for 12 pairs; exact normalized
   `2|2` characteristic polynomial factorization
   `(x-1/8)^4 (x-1/16)^8 x^4` for `m0/m1`; exact `Q(zeta_3)` Gram `9 I_9` for
   `A_{Z_3^2,nondeg}`.  Profiles agree with committed sibling values.
2. **Lower flat-evaluation theorem (SSP2-2, proved elementarily).**  For every
   all-cuts-flat `T` and every `theta`,
   `E_theta(T) = R_theta(T) = M^theta(T) = sum_b theta_b log_2 R_b(T)`.
   The proof is elementary: flattening ranks are `GL`-invariant, `H(rho) <=
   log_2 rank(rho)`, and the identity filter attains the rank bound when every
   cut is flat; rank multiplicativity gives `R_theta = M^theta`.  For laminar
   `theta` additionally `E^theta = R^theta = M^theta`, recorded **conditionally**
   on cited BCFLN26 Prop 3.2, CVZ17 Thm 3.24 and CVZ17 Thm 3.30/Cor 3.31 (and
   VZ26).  Exact values include `T_trivial/T_pauli` uniform `18/7`, singletons
   `2`, pairs `10/3`; `OA_plus/OA_minus` uniform `20/7`, pairs `4`;
   `Delta_4/M_2` `2`; `Y_3/U_3/T_sk/S_prime` `log2(3)`; group `A` tensors
   `log2 d`; group `T` tensors uniform `9/7 log2 d` (`27/7` for `d=8`).  For the
   non-flat pair `m0/m1`: singleton-supported `theta` gives exact `E_theta =
   R_theta = 2`; pair-cut `theta` has exact bracket `7/2 <= E <= R <=
   log2(12) = 2 + log2(3)` and uniform-over-all-cuts `37/14 <= E <= R <=
   2 + (3/7) log2(3)`.
3. **Exact support/orbit separation of `D_2/W_3` (SSP2-3, conditional on cited
   WDGC13).**  Using exact rational vertices of the two three-qubit
   entanglement polytopes (8 cube vertices, 7 W-pyramid vertices):
   - support functional `Lambda_w` with `w = ((-1,0),(-1,0),(-1,0))`:
     `Lambda_w(D_2) = -3/2`, `Lambda_w(W_3) = -2` (strict `-3/2 > -2`);
   - uniform CVZ quantum functional: `E_theta(D_2) = 1` bit,
     `E_theta(W_3) = log2(3) - 2/3` bits, separated since `27 < 32`; for `n=3`
     all `theta` are singleton-supported so `E^theta = E_theta = R^theta =
     R_theta` and `F_theta` is a universal spectral point (CVZ Thm 3.30/Cor
     3.31);
   - purity-sum orbit-supremum `G(T) = sup_M (-sum_b p_2)`: `-3/2` (`D_2`) versus
     `-5/3` (`W_3`), separated since `10 > 9`, exact convexity certificate;
     rational grid minima `3/2` and `5/3` confirm.
   `D_2` and `W_3` share the complete profile `{(2/3,1/3)^3}`.
4. **Torus (diagonal-filter) regions (SSP2-4, proved + finite witness).**  The
   structural rank-one-block phase-isolation sufficient condition holds for
   `T_trivial`, `T_pauli`, `T_alternating`, `OA_plus`, `OA_minus` and the
   `F_2^2` cocycle family; a 16-filter `n=4` diagonal grid gives 0 profile
   differences and 0 unresolved for `T_trivial/T_pauli` and `OA_plus/OA_minus`.
   By contrast `m0` and `m1` have different supports (16 each), are not
   phase-equivalent, and the explicit rational diagonal filter
   `diag(1,2,4,8)` on party 3 gives exact party-0 spectra
   `{29/68, 97/340, 73/340, 5/68}` (`m0`) versus
   `{133/340, 133/340, 37/340, 37/340}` (`m1`).  A single filter is a finite
   witness only and does not by itself prove the orbit-closure sets differ.
5. **Majorization / pure-corner no-go (SSP2-5, proved).**  Every declared cut
   spectrum majorizes the flat vector (flat is the unique majorization
   minimum), and the pure product corner belongs to the closure of every
   nonzero `M(T)` via diagonal filters with exact bound
   `lambda_max >= N^2/(N^2 + S - 1)` (verified at `N=16` for 12 representative
   tensors including `m0/m1`, value `256/259 >= 256/271`).  Hence every
   coordinatewise Schur-concave orbit-supremum is maximised at the flat point
   (rank-vector determined) and every coordinatewise Schur-convex one at the
   pure corner (format determined); matched rank-vector pairs are blind to both
   classes.
6. **Candidate invariant audit (SSP2-6, proved).**  Reproduces the 3-party
   rank-vector classification no-go: the achievable rank vectors
   `(2,2,1),(2,1,2),(1,2,2)` have exact determinant `-5`, and the only
   normalized additive multiplicative functions are the three single-cut gauge
   points (one-hot solutions verified on all basis pairs).  Exact axiom
   failures: arithmetic mean multiplicativity `8/3 != 25/9`; sum-of-squares
   normalization `4 != 2` and additivity `34/3 != 6`; geometric mean additivity
   `36 > 32` in cubes; `max_b R_b` multiplicativity `6 != 9` and additivity
   `5 != 6`; `min_b R_b` multiplicativity `2 != 1` and additivity `3 != 2`;
   `M^theta` mixed additivity `12 > 6 + 4 sqrt(2)` (`36 > 32`) with equality
   iff rank vectors proportional (Hölder); support size fails `GL`-invariance
   (`2 -> 8` under `[[1,1],[0,1]]^{x3}`) and monotonicity (`1 -> 2`).
7. **Exact GL-invariant separations (SSP2-7, proved).**  Slice-space
   `maxrank(W)` separates the matched all-cuts-flat pair `T_sk/S_prime`
   (exact `2` vs `3`: skew structural upper `2` meets rank-2 witness, `S_prime`
   rank-3 witness); dual slice-space `maxrank(W^perp)` on cut
   `(row=0,col=3,fixed=(1,2))` separates the matched non-flat pair `m0/m1`
   (exact `3` vs `2`: common-kernel upper bounds `3`, `2` meet explicit rank
   witnesses; `dim W = 12`, `dim W^perp = 4`).  The full-rank singleton rigidity
   lemma (proved) makes both pairs non-`GL` and single-copy
   restriction-incomparable.  Neither is an asymptotic or universal
   spectral-point separation.
8. **Group-algebra relations and conditional moment separation (SSP2-8).**
   Exact integer matrices: Walsh-Hadamard `F` (`F^2 = 4I`, `det F = 16`) with
   `(F^3) A_F2^2_triv = 16 Delta_4`; Wedderburn `Phi` (`det = 4`) followed by
   the party-2 transpose `P` (`det = -1`) maps `A_F2^2_pauli` to `4 M_2`;
   diagonal sign gauge maps `A_alt` to `A_triv`.  Exact `p_4` certificate (6
   terms, weights sum `1`, unique rest fibres, marginals `(1/2,1/2,0,0)`,
   `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`); conditional on cited VBCLNWZ25
   Theorem 1.4 (`p_4 notin Delta(M_2)`), `Delta(Delta_4) != Delta(M_2)` and
   `M(A_F2^2_triv) != M(A_F2^2_pauli)`; rational-polytope separation (Theorem
   1.2) yields a non-constructive rational support functional separating them.
9. **Honest negatives (SSP2-9).**  No new universal spectral point is
   constructed; no universal spectral point separator is obtained for
   `T_trivial/T_pauli`, `OA_plus/OA_minus`, `Y_3/U_3`, `T_sk/S_prime`,
   `m0/m1`, `A_D4/A_Q8`, `A_F2^4 k1/k2`; `omega > 2` remains open and is not
   claimed.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and `sections.DEFINITIONS`.

| item | declaration |
|---|---|
| parties / masks | `[n]={0,...,n-1}`; canonical masks odd, containing party 0, excluding the full mask; `n=3: [1,3,5]`, `n=4: [1,3,5,7,9,11,13]`; singleton mask party 0 = `1`, party `i>0` = `full ^ (1<<i)` |
| reduced state / profile `B(T)` | `rho_A(T)=Tr_{A^c}|T><T|/<T,T>`; Gram on smaller side; `B(T)` = sorted normalized spectra at every canonical cut |
| `M(T)` | `closure{ B((A_1 (x) ... (x) A_n)T) : A_i in GL(V_i) }`, compact, contains `B(T)`, local-`GL`-invariant |
| `Delta_T` | `pi(M(T))`, moment/entanglement polytope of one-party spectra `spec(rho_i)`; `pi` bijective for `n=3` |
| universal spectral point | axioms `(S1) xi(<r>_k)=r`, `(S2) S<=T => xi(S)<=xi(T)`, `(S3) xi(S (x) T)=xi(S) xi(T)`, `(S4) xi(S (+) T)=xi(S)+xi(T)` (CVZ17 Sec. 1.1) |
| quantum functionals | lower `E_theta(T)=sup_{A_i} H_theta((x A_i)T)` (CVZ Def 3.16); upper `E^theta` (isotypic projections); `F_theta=2^{E_theta}`, `F^theta=2^{E^theta}`; regularized `R_theta=sup_n (1/n)E_theta(T^{x n})`, `R^theta=inf_n (1/n)E^theta(T^{x n})`; rank product `M^theta=prod_b R_b^{theta_b}` |
| support functional | `Lambda_w(T)=sup_{sigma in Delta_T} <w,sigma>` for rational `w`; equal to the orbit-supremum `sup_M <w,pi(mu)>` since `Delta_T=pi(M(T))` |
| orbit-supremum | `F_psi(T)=sup_{mu in M(T)} psi(mu)` for continuous `psi`; `M`-determined and restriction-monotone; closed under max but not under sums/products of objectives |
| purity orbit-supremum | `G(T)=sup_{mu in M(T)} (-sum_b p_2(mu_b))`, `p_2(rho)=sum_i lambda_i^2` |
| flat / all-cuts-flat / balanced / concise / connected | as declared in `sections.DEFINITIONS` |
| slice space / dual | `W(T)` span of `(row,col)` slice matrices; `W^perp = {Y : tr(Y^T M)=0 for all M in W}`; `maxrank(W)=max{rank M : M in W}` |
| full-rank singleton rigidity | `S=(x_i A_i)T` with both tensors concise same-format implies every `A_i` invertible |
| fields | exact `int`, `Fraction`, `Q(zeta_3)` pairs, rational `Q[log_2 p]` lattice; real/complex only in cited statements |
| caps | support `<=512`; Gram side `<=64`; charpoly side `<=16`; log exponent sum cap `4096`; slice `dim<=16`; dual `dim<=8`; maxrank witness grid cap `81`; torus filter grid `<=64`; theta denominator `<=12`; support polytope vertices `<=8`; `p_4` terms `6`; `m0/m1` filter count `<=48`; polytope rational grid `<=64` |

---

## 2. Theorem SSP2-1 — exact matched catalogue and profile ledger

`core.build_catalogue()` defines 33 tensors; `core.profile_report` computes
exact Gram matrices over Q on the smaller side of each canonical cut, exact
`Fraction` ranks, `G^2 = (tr/r) G` flatness, balance, concision and
connectedness.  `verify C03` asserts exact ranks for all 33 tensors:

- 3-party units/algebra: `Delta_4, M_2` `[4,4,4]`; `Y_3, U_3_cw2, T_sk,
  S_prime` `[3,3,3]`; `W_3, GHZ_3` `[2,2,2]`.
- 4-party: `T_trivial, T_pauli, T_alternating` `[4,4,16,4,16,4,4]`;
  `OA_plus, OA_minus` `[4,16,16,4,16,4,4]`; `m0, m1`
  `[4,12,12,4,12,4,4]`; `K_4` `[4,4,16,4,4,4,4]`.
- `A_{G,alpha}` 3-party: `[d,d,d]` for `A_C4`, `A_F2^2` (triv/pauli/alt),
  `A_F2^3` (triv/k1), `A_D4`, `A_Q8`, `A_F2^4` (triv/k1/k2), `A_Z3^2_triv`.
- `T_{G,alpha}` 4-party: `[d,d,d^2,d,d^2,d,d]` for `T_C4`,
  `T_F2^3` (triv/k1), `T_D4`, `T_Q8`.

Only `W_3`, `m0`, `m1` are not all-cuts-flat; only `W_3` is not balanced; all
33 are concise and connected.  `m0/m1` masks `3` and `5` have non-diagonal
Gram matrices but share the exact normalized characteristic polynomial
`(x - 1/8)^4 (x - 1/16)^8 x^4` (mask `9` is diagonal with the same spectrum).
`core.cyclotomic_z3sq_certificate` verifies over exact `Q(zeta_3)` pairs that
`A_{Z_3^2,nondeg}` has reduced Gram `9 I_9` at each party (flat rank 9).
`core.pair_profile_equality` confirms exact matched profiles for the 12 pairs
listed in the ledger (C03).

---

## 3. Theorem SSP2-2 — lower flat-evaluation theorem and non-flat brackets

**Statement (proved elementarily).**  Let `T` be all-cuts-flat with canonical
cut ranks `r_b`.  For every `theta in P(B)`:

```
E_theta(T) = R_theta(T) = M^theta(T) = sum_b theta_b log_2 r_b(T),
F_theta(T) = prod_b r_b(T)^{theta_b}.
```

*Proof.*  For every invertible local filter `g`, flattening ranks are
invariant (`R_b(gT) = r_b`), and `rho_b(gT)` has rank at most `r_b`, so
`H(rho_b(gT)) <= log_2 r_b`; hence `H_theta(gT) <= M^theta(T)` and
`E_theta(T) <= M^theta(T)`.  Since every cut is flat, the identity filter
attains `H(rho_b(T)) = log_2 r_b` simultaneously, giving
`E_theta(T) >= M^theta(T)`.  Thus `E_theta = M^theta`.  Every grouped tensor
power `T^{x n}` is again all-cuts-flat (rank products and uniform spectra),
so `E_theta(T^{x n}) = n M^theta(T)` and `R_theta(T) = sup_n (1/n) E_theta(T^{x n})
= M^theta(T)`.  ∎

**Upper side (conditional, cited).**  For laminar `theta`, `E^theta <= M^theta`
(cited BCFLN26 Prop 3.2), `E_theta <= E^theta` (CVZ17 Thm 3.24), and
`F^theta` is multiplicative for laminar `theta` (VZ26/CVZ Thm 3.30/Cor 3.31;
for `n=3` every `theta` is singleton-supported so `F^theta = F_theta`
unconditionally), giving `E^theta(T) = R^theta(T) = M^theta(T)`.

**Non-flat `m0/m1` brackets (proved).**  Singleton cuts are flat rank 4, so
for every singleton-supported `theta`, `E_theta = R_theta =
sum_{singleton} theta_b log_2 4 = 2` exactly.  For pair cuts (rank 12) the
identity spectrum gives `H = 7/2` (`(1/8)^4,(1/16)^8`), so
`7/2 <= E_theta <= R_theta <= log_2 12 = 2 + log_2 3` (strict `7/2 < 2 +
log_2 3` since `8 < 9`).  Uniform over all seven canonical cuts gives
`37/14 <= E_theta <= R_theta <= 2 + (3/7) log_2 3` (strict since `log_2 3 >
3/2`).  Exact `theta` values are in `data/results.json` C04.

---

## 4. Theorem SSP2-3 — support functionals and orbit-suprema separating `D_2/W_3`

`D_2` (squared weights `(1,2)`) and `W_3` share the exact complete profile
`{(2/3,1/3)^3}`.  Using the cited WDGC13 three-qubit classification (GHZ class
polytope = full cube `[1/2,1]^3`, 8 exact rational vertices; W class = upper
pyramid `lambda_1+lambda_2+lambda_3 >= 2` in `[1/2,1]^3`, 7 exact vertices):

- **Support functional.**  With `sigma_i = (lambda_i, 1-lambda_i)` and
  `w = ((-1,0),(-1,0),(-1,0))`,
  `Lambda_w(D_2) = -3/2` (attained at `(1/2,1/2,1/2)` in the cube) and
  `Lambda_w(W_3) = -2` (attained on the sum-`2` face); strict `-3/2 > -2`.
  Weights `(-1,-1,-1)` in 6-vector form; the `constant` and `first_coord`
  weights are blind.
- **Uniform CVZ quantum functional.**  For `n=3` all `theta` are
  singleton-supported (CVZ17 Thm 3.30/Cor 3.31), so
  `E^theta = E_theta = R^theta = R_theta` and `F_theta = 2^{E_theta}` is a
  universal spectral point.  Uniform `theta`: `E_theta(D_2) = 1` bit attained
  at `(1/2,1/2,1/2)`; `E_theta(W_3) = h(2/3) = log_2 3 - 2/3` bits attained at
  `(2/3,2/3,2/3)` by concavity of `h` on `[1/2,1]` and `sum lambda_i >= 2`;
  separated since `3^3 = 27 < 32 = 2^5`.  Singleton `theta = delta_b` is blind
  (`1` bit for both).
- **Purity-sum orbit-supremum.**  `G(T) = sup_{mu in M(T)} (-sum_b p_2(mu_b))`,
  `p_2(lambda) = lambda^2 + (1-lambda)^2 = (1 + (2 lambda - 1)^2)/2`.
  `G(D_2) = -3/2` (attained at flat `lambda=1/2`); `G(W_3) = -5/3` by
  convexity `sum (2 lambda_i - 1)^2 >= 3 (2 (sum lambda_i)/3 - 1)^2 >= 1/3`,
  attained at `(2/3,2/3,2/3)`; `-3/2 > -5/3` iff `10 > 9`.  Exact rational
  grid (denominator 6, 64 points) minima confirm `3/2` and `5/3`.

*Conditionality.*  The polytope shapes are cited from WDGC13 and not
re-proved; the vertex enumeration, rational support-function maxima, entropy
comparisons and convexity/grid arithmetic are exact in-lane.

---

## 5. Torus phase-blindness and the `m0/m1` diagonal-filter witness

**Phase-blindness sufficient condition (SSP2-4).**  For each canonical cut
(chosen smaller side), build the co-occurrence graph on side basis states:
`u ~ v` iff some rest-fibre contains both.  If every connected component is a
singleton, or is contained in exactly one rest-fibre that contains at least two
of its elements, then for every diagonal filter `D` the reduced Gram is a sum
of disjoint rank-one blocks plus diagonal singleton contributions, so its
spectrum depends only on support and absolute amplitudes.  Hence
phase-equivalent tensors (`T_trivial/T_pauli`, `T_trivial/T_alternating`,
`T_pauli/T_alternating`, `OA_plus/OA_minus`) have identical torus moment
regions and zero profile differences under any diagonal filter.

Exact in-lane checks: the structural condition holds for `T_trivial`,
`T_pauli`, `T_alternating`, `OA_plus`, `OA_minus` and the three `F_2^2`
cocycle tensors; a 16-filter diagonal grid (`identity` and `alternating 1,2`
per party, `2^4 = 16`) gives `0` profile differences and `0` unresolved for
`T_trivial/T_pauli` and `OA_plus/OA_minus`.

**New `m0/m1` separation.**  `m0` and `m1` have different 16-element supports
(`phi_{m0} != phi_{m1}`), so they are not phase-equivalent.  The exact
rational diagonal filter `diag(1,2,4,8)` on party 3 (identity elsewhere) gives
exact party-0 normalized spectra (mask 1):

- `m0`: `{29/68, 97/340, 73/340, 5/68}`;
- `m1`: `{133/340, 133/340, 37/340, 37/340}`.

Several further filters in the declared family also differ (e.g.
`party3 diag(1,1,1,2)` and `party3 alt(1,2,1,2)`).  This is an exact finite
witness that the two orbit-supremum regions are not identical *at that
point*; a single filter does not prove the closure sets differ, and the
`M`-equality `M(m0)=M(m1)` remains open.  The witness is distinct from the
`GL^4`-invariant dual-slice separation of SSP2-7.

---

## 6. SSP2-5 / SSP2-6 — orbit-closure no-go and candidate invariant audit

**Majorization / pure corner (SSP2-5, proved).**  Every cut spectrum on at most
`r_b` outcomes majorizes the flat vector `(1/r_b,...,1/r_b)` (flat is the
unique majorization minimum); this is verified exactly on 151 declared
diagonal-or-charpoly-certified cut spectra.  For every nonzero tensor and any
support element `s*`, scaling `s*`'s party-0 coordinate by `N=16` gives exact
`lambda_max >= N^2/(N^2 + S - 1)` (`256/259 >= 256/271` for the 16-support
pairs and `m0/m1`; `W_3` bound `128/129`).  Hence the pure product corner lies
in the closure of `M(T)`.  Coordinatewise Schur-concave orbit-suprema are
maximized at the flat point (rank-vector determined) and coordinatewise
Schur-convex ones at the pure corner (format determined); matched rank-vector
pairs are blind to both.

**Candidate invariant audit (SSP2-6, proved).**  Witness tensors:
`u=|000>+|101>` ranks `(2,2,1)`, `v=|000>+|110>` `(2,1,2)`,
`w=|000>+|011>` `(1,2,2)`, `x=|000>+|101>+|210>` `(3,2,2)`,
`y=|000>+|101>+|012>` `(2,3,2)`.  The basis matrix `[[2,2,1],[2,1,2],[1,2,2]]`
has exact determinant `-5`.  The rank-vector classification no-go (independently
reproduced from committed R18SM2/R18MF4): the only normalized, direct-sum
additive, tensor-product multiplicative functions of the 3-party canonical
rank vector are the three single-cut gauge points; the three one-hot
coefficient vectors satisfy normalization `c·(1,1,1)=1` and multiplicativity
on all 9 ordered basis pairs, while the general idempotent equations
`c_i(1-c_i)=0`, `c_i c_j=0` force one-hot over a field.

| candidate | exact failure witness |
|---|---|
| single-cut gauge `R_b` | passes all four axioms (class-K gauge point) |
| arithmetic mean | multiplicative fails: `8/3 != 25/9` on `u x v` |
| mean sum of squares | normalization `4 != 2` on `<2>_3`; multiplicativity `8 != 9`; additivity `34/3 != 6` |
| geometric mean | additivity fails in cubes: `36 > 32` on `u + v` |
| `max_b R_b` | mult `6 != 9` on `x x y`; add `5 != 6` on `x + y` |
| `min_b R_b` | mult `2 != 1` on `u x w`; add `3 != 2` on `u + w` |
| `M^theta` | multiplicative (exact product ranks `[16,16,16]`), additive iff single-cut `theta`; mixed `1/2 delta_1 + 1/2 delta_3` gives `12 > 6 + 4 sqrt(2)` (`36 > 32`) |
| support size | normalized/additive/multiplicative; `GL` fails `2 -> 8` under `[[1,1],[0,1]]^{x3}`; monotone fails `1 -> 2` under `[[1,0],[1,0]]` on party 0 |

All rank-vector functions are blind on every matched rank-vector pair in the
catalogue.

---

## 7. Theorem SSP2-7 — exact GL-invariant separations

**Full-rank singleton rigidity (proved, reproduced from committed R18AR Lemma
AR-2).**  If `S=(x_i A_i)T` with both tensors same-format concise (singleton
flattening ranks equal local dims `d_i`), view the party-`i` flattening of `T`
as a full-row-rank `d_i x d_i^{k-1}` matrix; then `d_i = rank(M_S) <=
rank(A_i M_T) <= rank(A_i) <= d_i`, so every `A_i` is invertible.  Hence any
`GL`-invariant difference certifies non-`GL` and single-copy restriction
incomparability in both directions.

**`T_sk` vs `S_prime`.**  Primary 3-party slicing `(row=1, col=2, fixed=(0,))`:
both slice spaces have dimension 3; `T_sk` slices are skew-symmetric 3x3
matrices (basis strongly skew-symmetric), so every element has determinant 0
and rank `<= 2` (odd skew structural upper `2`); `maxrank(T_sk)=2` (rank-2
witness).  `S_prime` has an explicit rank-3 element (coeffs `(1,1,0)`,
determinant nonzero), so `maxrank(S_prime)=3`.  Both are concise and matched
flat `[3,3,3]`.  Exact separation `2 != 3`; not a spectral-point separation
because `maxrank` fails multiplicativity.

**`m0` vs `m1`.**  Labelled 2|2 cut `(row=0, col=3, fixed=(1,2))`: both slice
spaces have `dim W = 12` in `Mat_4`, dual `dim W^perp = 4`.  `W(m0)^perp` has
common-kernel dimension `1` (upper bound `3`) and an explicit rank-3 witness
(coeffs `(1,1,1,1)`), so `maxrank(W^perp)=3`; `W(m1)^perp` has common-kernel
dimension `2` (upper bound `2`) and a rank-2 witness (coeffs `(1,0,1,0)`), so
`maxrank(W^perp)=2`.  Both `m0/m1` are concise and matched
`[4,12,12,4,12,4,4]`.  Exact separation `3 != 2`.  Combined with the diagonal
filter witness (SSP2-4), this is an exact finite non-`GL`, single-copy
incomparable separation; the profile-orbit `M(m0)=M(m1)` equality remains
open.

---

## 8. Theorem SSP2-8 — group-algebra relations, `p_4`, conditional separation

**Exact matrices (`core.group_algebra_certificate`, check C10).**

- Walsh-Hadamard `F[x][a] = (-1)^{popcount(x&a)}`: `F^2 = 4I`, `det F = 16`;
  `(F (x) F (x) F) A_F2^2_triv = 16 Delta_4` (exact integer tensor identity).
- Wedderburn `Phi` (columns `vec(I), vec(Z), vec(X), vec(ZX)`, row-major):
  `det Phi = 4`; with party-2 transpose `P` (`E_{ij}->E_{ji}`, `det P = -1`),
  `(Phi^3) A_F2^2_pauli` followed by `P` equals `4 M_2` exactly (cocycle
  `alpha_pauli(a,b) = (-1)^{bit(a,1) bit(b,0)}`).
- Diagonal sign gauge `beta(a) = (-1)^{bit(a,1) bit(a,0)}` maps
  `A_F2^2_alt` to `A_F2^2_triv`.
- `Q(zeta_3)` certificate: `A_{Z_3^2,nondeg}` (`alpha(a,b) = zeta_3^{a_1 b_0}`)
  has exact reduced Gram `9 I_9` at each party, flat profile `[9,9,9]`.

Consequently `M(A_F2^2_triv)=M(Delta_4)` and
`M(A_F2^2_pauli)=M(M_2)`; the pair is conditionally separated exactly when
`Delta_4/M_2` is.

**Conditional moment-polytope separation (`p_4`, C11).**  Squared weights
`(1/4,1/6,1/12,1/12,1/6,1/4)` on keys `(0,0,0),(0,1,1),(1,0,1),(0,2,2),
(1,1,2),(1,2,3)` sum to `1`, every rest-fibre is unique at each party, and
exact diagonal marginals are `(1/2,1/2,0,0)`, `(1/3,1/3,1/3,0)`,
`(1/4,1/4,1/4,1/4)`.  Hence `p_4 = (u_2|u_3|u_4)` lies in the full moment
polytope and (by cited `Delta(U_4) = Delta(C^4 x C^4 x C^4)`) in
`Delta(Delta_4)`.  Conditional on cited VBCLNWZ25 Theorem 1.4
(`p_4 notin Delta(M_2)`), `Delta(Delta_4) != Delta(M_2)`; since `Delta_T` is a
rational polytope (Theorem 1.2), a rational separating hyperplane
`Lambda_w` exists (non-constructive in-lane).  No unconditional spectral
separator and no `omega > 2` claim.

---

## 9. Primary sources (exact versions, URLs, labels, response ids)

Full metadata and declared ASCII snippet SHA-256 are in
`data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851`; fetch `my10oceea28a13` (abstract) and
   `my10oeuxtn0r0y` (ar5iv HTML).  Used: Sec. 1.1 spectral-point axioms;
   Theorem 1.1; Example 1.4 gauge points; Proposition 1.6; Definition 3.16;
   Theorem 3.24; Theorem 3.30; Corollary 3.31.
2. **VBCLNWZ25** — M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter,
   J. Zuiddam, *The moment polytope of matrix multiplication is not maximal*,
   `arXiv:2503.22633v1` (28 Mar 2025), unrefereed preprint; DOI
   `10.48550/arXiv.2503.22633`; `https://arxiv.org/abs/2503.22633`; fetch
   `my10oceea28a13`, `my10oeuxtn0r0y`.  Used: Definition 1.1; Theorem 1.2;
   Theorem 1.4 (explicit `p_c=(u_2|u_{c-1}|u_c)`); Theorem 1.9; Proposition
   2.7; Sec. 1 `Delta(U_4)` equality.
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013) 1205-1208; DOI
   `10.1126/science.1232957`; `https://arxiv.org/abs/1208.0365`; fetch
   `my10oceea28a13`.  Used: three-qubit W upper pyramid and GHZ full polytope.
4. **BCFLN26** — M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, *On
   quantum functionals for higher-order tensors*, `arXiv:2604.18283v2`
   (18 Sep 2026); DOI `10.48550/arXiv.2604.18283`; fetch `my10si9txtqnmr`
   (abstract).  Used: abstract statement that upper and lower quantum
   functionals coincide on embedded three-tensors and laminar weightings;
   upper rank-bound citation (`Prop 3.2` label carried from committed sibling
   text; abstract only fetched).
5. **VZ26** — J. Zuiddam, *The asymptotic spectrum of tensors is connected*,
   `arXiv:2611.34664v1` (25 Nov 2026); DOI `10.48550/arXiv.2611.34664`; fetch
   `my10si9txtqnmr` (abstract).  Used: abstract interval statement; laminar
   quantum functionals context.
6. **SDW26** — K. Sakabe, M. L. Dogan, M. Walter, *Strassen's support
   functionals coincide with the quantum functionals*, `arXiv:2601.21553v2`
   (2 Oct 2026), FOCS 2026; DOI `10.48550/arXiv.2601.21553`; fetch
   `my10oceea28a13`.  Context only.
7. **ALP26** — J. Alman, B. Li, K. Pratt, *The edge of the asymptotic spectrum
   of tensors*, `arXiv:2604.01386v2` (27 Sep 2026), FOCS 2026; DOI
   `10.48550/arXiv.2604.01386`; fetch `my10oceea28a13`.  Context only.
8. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor rank*,
   `arXiv:1606.06701v1`; DOI `10.1080/03081087.2017.1337058`; fetch
   `my10si9txtqnmr` (abstract).  Context only for `maxrank`.
9. **Carried / not re-fetched:** Strassen `Q~(M_2)=4`, `R~(M_2)=2^omega`,
   `omega>2` openness; recorded as carried metadata, no omega claim.

Quote hashes are SHA-256 over the declared ASCII snippets listed in
`primary_sources[*].verified_ascii_snippet_sha256`, provenance checks for the
recorded snippets only (not full-document hashes).

---

## 10. Open ledger, honest negatives, residual risks

**Open problems** (`data/results.json["open_problems"]`):

- `OPEN-SSP2-1` `M(T_trivial) = M(T_pauli)`?
- `OPEN-SSP2-2` `M(OA_plus) = M(OA_minus)`?
- `OPEN-SSP2-3` `M(m0) = M(m1)` (profile-orbit equality despite non-`GL`
  dual-slice separation and a diagonal-filter point witness)?
- `OPEN-SSP2-4` `M(Y_3) = M(U_3)`?
- `OPEN-SSP2-5` universal spectral separator of `T_sk/S_prime`?
- `OPEN-SSP2-6` universal spectral/asymptotic separation of `m0/m1`?
- `OPEN-SSP2-7` unconditional `p_4 notin Delta(M_2)` / unconditional
  `M(A_F2^2_triv) != M(A_F2^2_pauli)`?
- `OPEN-SSP2-8` exact pair-cut `E_theta(m0)` inside `[7/2, log_2 12]`?
- `OPEN-SSP2-9` `omega > 2`; separation on `Delta_4/M_2` iff `omega > 2`
  (no claim here)?
- `OPEN-SSP2-10` classify non-Schur-monotone multi-cut orbit-suprema separating
  balanced matched flat pairs.

**Honest negatives.**

1. No new universal spectral point is constructed.
2. No universal spectral point separator is obtained on `T_trivial/T_pauli`,
   `OA_plus/OA_minus`, `Y_3/U_3`, `T_sk/S_prime`, `m0/m1`, `A_D4/A_Q8`,
   `A_F2^4 k1/k2`.
3. The `m0/m1` diagonal-filter witness and the `T_sk/S_prime` / `m0/m1` slice
   `maxrank` separations are finite, single-copy, non-spectral results.
4. The `Delta_4/M_2` (hence `A_F2^2_triv/A_pauli`) moment separation is
   conditional on unrefereed `arXiv:2503.22633v1` Theorem 1.4; the in-lane
   `p_4` membership certificate does not prove non-membership.
5. The `D_2/W_3` support/orbit separation relies on cited WDGC13 polytope
   inequalities; vertex and support arithmetic are exact in-lane.
6. No `omega > 2` claim or primary `omega` bound is asserted.

**Residual risks** (`data/results.json["residual_risks"]`): unrefereed
`arXiv:2503.22633v1`; cited WDGC13 polytopes; cited BCFLN/VZ26/CVZ upper
statements; carried Strassen/`omega` metadata; finite diagonal-filter/slice
witnesses not asymptotic; bounded caps; 3-party-only in-lane rank-vector no-go
basis; committed siblings text-only; no priority or novelty claim; `m0/m1`
charpoly-factorization certificate; non-constructive rational support
functional in the conditional `Delta_4/M_2` separation.

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_spectral_support2.run_all
python3 -m pytest -q tests/test_round18_spectral_support2.py
```

The runner is deterministic (sorted keys, 2-space indent, trailing newline,
exact objects serialized to strings/ints/bools/lists/dicts only, no floats) and
writes `data/results.json` plus `manifest.json` with `results_sha256`,
`results_bytes`, `check_count = 14`, `claim_count`, `theorem_count`,
`open_problem_count`, `failed_checks` and `owned_source_sha256` for all owned
files and the test file.  Runtime is about 8 seconds.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; tests
`tests/test_round18_spectral_support2.py`.
