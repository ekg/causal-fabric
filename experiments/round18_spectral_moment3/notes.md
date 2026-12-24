# Round-18 Wave-7 lane `round18_spectral_moment3` — exact moment/orbit-closure/spectral-point computations for n=3/n=4 catalogues, F_2^2 cocycles and group-algebra tensors

Owner: `round18-spectral-moment3` · round 18 · goal `my0rmxio-n1hkoc` · claim
prefix `R18SM3-` · directory `experiments/round18_spectral_moment3/` ·
test file `tests/test_round18_spectral_moment3.py`.

Commands:

```bash
python3 -m experiments.round18_spectral_moment3.run_all
python3 -m pytest -q tests/test_round18_spectral_moment3.py
```

All central arithmetic is exact: Python `int` and `fractions.Fraction` over Q,
GF(4) tables, exact Gaussian integers (integer pairs) for `mu_4` diagonal
gauges, and a prime-factorised `Q[log_2 p]` lattice for entropy values
(comparisons decided by integer cross-multiplication).  Weighted-support
certificates declare rational *squared* weights whose positive square roots
are the amplitudes.  There is **no floating point, no randomness, no wall
clock, no third-party library and no sibling-lane import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Committed sibling lanes and root documents are read at most
as text; they are never imported or edited.  Bounded finite computations carry
declared caps and certify finite facts only.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response ids: `my0z5b8967hb0b`, `my0z5demvt9fc3`,
`my0z5ndlcgth49`.  `fetch_content` response ids: `my0z5gkuwnvj4r` (abstracts of
arXiv:1709.07851, arXiv:2503.22633, arXiv:1208.0365), `my0z5hi1xyqzxc`
(arXiv:1208.0365v4 HTML), `my0z5ncevi17xu` (arXiv:2503.22633v1 HTML).  Exact
versions, URLs, DOIs, theorem labels and declared ASCII snippet SHA-256 hashes
are in `data/results.json["primary_sources"]` and Section 9.  No priority or
novelty over the cited authors or committed sibling lanes is claimed.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (exact recomputation agreeing with a committed
sibling value), **conditional** (explicit cited external theorem is a premiss),
**open**, **negative/refuted**.

---

## 0. Short answer

The lane attacks the exact moment/orbit-closure/spectral-point questions (a)
determine or obstruct `M(T_trivial)=M(T_pauli)` and `M(OA_plus)=M(OA_minus)`,
(b) new spectral points / stronger no-gos for matched flat pairs, (c) exact
orbit-supremum/polytope computations for small `n=3`/`n=4` catalogues, the
`F_2^2` cocycle family and group-algebra tensors, and (d) relate asymptotic
restriction/averaging to moment closure.

1. **Phase-blind diagonal/torus theorem (SM3-2, proved).**  If every canonical
   cut of `T` is rank-one-block phase-isolated (exact structural condition
   checked for the whole catalogue) and `T'` is phase-equivalent to `T`
   (same support, equal `|amplitudes|`), then for every diagonal local filter
   `D`, `B(DT)=B(DT')`; the torus moment regions coincide.  Verified
   structurally for `T_trivial, T_pauli, T_alternating, OA_plus, OA_minus` and
   all 16 cocycle tensors, and exactly on the declared rational diagonal grids
   (`256` filters for `n=4`, `16` cocycle spot filters for `n=3`): **0 profile
   differences, 0 unresolved**.  Hence no diagonal-filter orbit-supremum
   separates `T_trivial/T_pauli`, `OA_plus/OA_minus` or the 16-member cocycle
   family; any `M`-separator must be genuinely non-diagonal.
2. **Two-corner no-go for orbit-suprema (SM3-3, proved).**  Every reduced
   spectrum majorises the flat vector (the majorisation minimum) and is
   majorised by the pure corner; the pure product corner lies in the closure of
   every nonempty `M(T)` via explicit diagonal filters
   (`lambda_max >= N^2/(N^2+S-1)` verified exactly at `N=16`).  Therefore every
   coordinatewise Schur-concave orbit-supremum is maximised at the flat point
   and determined by the cut-rank vector, and every coordinatewise
   Schur-convex orbit-supremum is maximised at the pure corner and independent
   of `T`.  Matched all-cuts-flat pairs are blind to both corner classes; only
   non-Schur-monotone multi-cut orbit-suprema can separate them.  (This
   also fixes the direction of the majorisation statement: the flat vector is
   the majorisation *minimum*; every spectrum majorises it.)
3. **Exact single-cut orbit-supremum catalogue and flat CVZ values (SM3-4,
   proved / independently reproduced).**  Exact per-cut rank, `sup log_2 r_b`,
   Renyi `alpha in {0,1,2,3,inf}`, power-sum `inf r_b^{1-k}` / `sup 1`, and
   flat CVZ values: `T_trivial/T_pauli/T_alternating` uniform `18/7`, singleton
   `2`, two-two `10/3`; `OA_plus/OA_minus` uniform `20/7`, singleton `2`,
   two-two `4`; `Delta_4/M_2` uniform `2`; `Y_3/U_3` uniform `log_2 3`;
   `A_trivial/A_pauli/A_alternating` uniform `2`.  All values agree within
   matched pairs.
4. **Exact purity-sum orbit-infimum separating the B-matched pair `D_2/W_3`
   (SM3-5, conditional on cited WDGC13 polytopes).**  `G(T) = sup_{mu in M(T)}
   (-sum_b p_2(mu_b))` is a continuous orbit-supremum (hence `M`-determined and
   restriction-monotone).  Exact values: `G(D_2) = -3/2`, `G(W_3) = -5/3`,
   strictly separated (`5/3 > 3/2` iff `10 > 9`); both tensors share
   `B(T) = {(2/3,1/3)^3}`.  Rational grid minima: `3/2` (`D_2`) and `5/3`
   (`W_3`).
5. **Exact torus diagonal entropy orbit-suprema (SM3-7, proved).**  For `W_3`
   every positive rational weight triple `(a,b,c)` is realised by an explicit
   rational diagonal filter (squared party-0 scales `a,b,c`), giving
   `sum_b H_b = h(a)+h(b)+h(c)` and exact supremum `3 log_2 3 - 2` bits
   `< 3` bits because `27 < 32`.  For `D_2` the diagonal supremum is exactly
   `3` bits.  For every declared all-cuts-flat tensor the diagonal supremum of
   `sum_b H_b` is `sum_b log_2 r_b`, attained at identity: `18` bits
   (`T_trivial/T_pauli/T_alternating`), `20` bits (`OA_plus/OA_minus`), `6`
   bits (`A` family, `Delta_4/M_2`), `3 log_2 3` bits (`Y_3/U_3`).
6. **Asymptotic entropy cone and monotonicity (SM3-8, proved).**  With `E(T)`
   the entropy shadow of `M(T)` and `C(T)` the closed convex cone generated by
   `(1/n) E(T^{x n})` (grouped tensor powers): `C(T)` is inside the box
   `prod_b [0, log_2 r_b(T)]`; `E(T)` is contained in `C(T)` (product filters
   + Shannon additivity, verified exactly on grouped `W_3^{x 2}`: rank `4`,
   entropy `2 log_2 3 - 4/3 = 2 h(2/3,1/3)`); single-copy restriction `S <= T`
   and asymptotic restriction `S <~ T` both imply `C(S)` contained in `C(T)`.
   For all-cuts-flat `T` the flat rate point `(log_2 r_b)` is in `E(T)`; for
   `W_3` the single-copy diagonal supremum is strictly below the box corner
   (`3 log_2 3 - 2 < 3`) and whether the flat rate point lies in `C(W_3)` is
   **open**.
7. **Exact `F_2^2` cocycle / `mu_4` gauge orbit and group-algebra audit
   (SM3-9, proved / independently reproduced).**  Exhaustive `2^9 = 512`
   enumeration gives 16 normalised `+-1` cocycles (4-dim `F_2` space), 2
   coboundaries, `dim H^2(F_2^2; F_2) = 3`, alternating bicharacter split
   `8/8`.  The `64` `mu_4` gauges (`32` normalisation-preserving) act with
   exactly two orbits of size `8`; every one of the 16 three-party `A_q` and
   16 four-party `T_q` tensors is diagonal-gauge equivalent to trivial or
   Pauli (8/8).  Exact integer matrices: Walsh-Hadamard `F` (`F^2=4I`,
   `det F=16`) maps `A_trivial` to `16 Delta_4`; `Phi` (`det Phi=4`) with the
   party-2 transpose `P` (`det P=-1`) maps `A_pauli` to `4 M_2`; a sign gauge
   maps `A_alternating` to `A_trivial`.  All 16 `A_q` have flat profile
   `[4,4,4]`, all 16 `T_q` flat `[4,4,16,4,16,4,4]`, all balanced.
8. **Exact `p_4` certificate and conditional three-party cocycle separation
   (SM3-9).**  6-term squared weights `(1/4,1/6,1/12,1/12,1/6,1/4)` on keys
   `(0,0,0),(0,1,1),(1,0,1),(0,2,2),(1,1,2),(1,2,3)` give total weight `1`,
   unique rest-fibres and exact diagonal marginals `(1/2,1/2,0,0)`,
   `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`; `p_4 in Delta(Delta_4)`.  Conditional
   on cited `2503.22633v1` Theorem 1.4 (`p_4 notin Delta(M_2)`),
   `Delta(Delta_4) != Delta(M_2)` and by GL invariance
   `M(A_trivial)=M(Delta_4) != M(A_pauli)=M(M_2)`.
9. **Four-party matched pairs remain open (SM3-6).**  `M(T_trivial)=M(T_pauli)`
   and `M(OA_plus)=M(OA_minus)` are **open**.  Both pairs are balanced
   all-cuts-flat with matched complete labelled bipartite spectra, torus-blind,
   corner-blind and single-cut-blind.  Exact non-diagonal shear `S^{x 4}`
   (`S = I + E_{0,1}`) witnesses give different exact degree-4 party-0 Gram
   characteristic polynomials for both pairs; `H_4` on party 0 gives different
   mask-3 Gram matrices with equal flat spectra.  These finite witnesses show
   non-diagonal filters see the phase difference but do not prove
   `M(T)!=M(S)` (no for-all-GL bound).
10. **No new universal spectral point and no matched-flat spectral separator**
    is constructed.  All artifacts are deterministic, exact and negative or
    structural in their positive content.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and
`sections.DEFINITIONS`.

| item | declaration |
|---|---|
| parties / cuts | `[n] = {0,...,n-1}`; labelled cuts encoded by bit masks; canonical masks contain party `0` and exclude the full mask (`n=3: 1,3,5`; `n=4: 1,3,5,7,9,11,13`) |
| reduced state | `rho_A(T) = Tr_{A^c} |T><T| / <T,T>`; complementary cuts of a pure tensor have equal nonzero spectra; Grams computed on the smaller side |
| profile `B(T)` | for every canonical cut, the sorted eigenvalue multiset of `rho_A(T)` |
| `M(T)` | `closure { B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }`, compact nonempty |
| `Delta_T` | `pi(M(T))`: one-party marginal moment/entanglement polytope |
| universal spectral point | normalised `xi(<n>_k)=n`, restriction-monotone, tensor-multiplicative, direct-sum-additive (CVZ17 Section 1.1) |
| orbit-supremum | `F_psi(T) = sup_{mu in M(T)} psi(mu)` for continuous `psi`; `M`-determined and restriction-monotone; `G(T)=F_{-sum p2}` is the purity-sum orbit-infimum record |
| diagonal filter | `D = (x)_i diag(d_i)` with nonzero rational entries; torus moment region = closure of diagonal-filter profiles |
| phase-equivalent | same support and `|T_s| = |T'_s|` for every support element `s` |
| all-cuts-flat / balanced | every canonical cut flat; every singleton cut flat with rank `dim V_i` |
| matched flat pair | two balanced all-cuts-flat tensors with equal cut-rank vector (hence equal `B(T)`) |
| entropy shadow / asymptotic cone | `E(T) = closure{(H_b(mu_b))_b : mu in M(T)}`; `C(T)` = closed convex cone generated by `union_n (1/n) E(T^{x n})` |
| rank-one-block phase-isolation | for each canonical cut (chosen side `A`), every connected component of the side co-occurrence graph is a singleton or is contained in exactly one rest-fibre that contains at least two of its elements |
| fields | `int`, `Fraction`, GF(4), exact Gaussian integer pairs for `mu_4`; spectra rational; entropy in `Q[log_2 p]` |
| caps | support `<= 512`; Gram side `<= 64`; diagonal grids `256` (n=4), `64` (n=3), `27` (2x2x2); cocycle `2^9=512`; `mu_4` gauges `64`; cocycle spot filters `16`; log exponent cap `4096` |

---

## 2. Theorem SM3-2 — phase-blind diagonal (torus) orbit-suprema

**Statement (proved).**  Let `T` be a tensor all of whose canonical cuts (on
the lane's chosen side) are rank-one-block phase-isolated, and let `T'` be
phase-equivalent to `T` (same support, `|T'_s|=|T_s|`).  Then for every
diagonal local filter `D = (x)_i diag(d_i)` with nonzero rational entries,
`B(DT) = B(DT')`.  Consequently the torus moment regions coincide and no
diagonal-filter orbit-supremum separates `T` from `T'`.

*Proof.*  For a cut with chosen side `A` and rest coordinates `r`, write the
support as pairs `(u,r)`.  The reduced Gram is `G = sum_r v_r v_r^T` where
`v_r` is the side-basis vector with entries `c_{u,r} d_A(u)`.  The
co-occurrence graph connects `u,u'` when some rest-fibre contains both.  If
every connected component `C` is a singleton or is contained in exactly one
rest-fibre `S_r` with `|S_r cap C| >= 2`, then each non-singleton component is
a rank-one block `v_r v_r^T` plus diagonal entries contributed by singleton
intersections; the only nonzero eigenvalue of such a block is
`sum_{u in C} |c_{u,r}|^2 |d_A(u)|^2`, and the diagonal entries are sums of
`|c|^2 |d|^2`.  Phases never enter, so the spectrum depends only on support and
absolute amplitudes/filter magnitudes.  The condition is verified exactly for
every canonical cut of `T_trivial, T_pauli, T_alternating, OA_plus, OA_minus`
and the cocycle tensors `A_trivial, A_pauli, A_alternating`; the declared
rational diagonal grids give 0 profile differences and 0 unresolved profiles.
∎

*Exact check (`torus_blindness`, check C04).*

- Phase-equivalence pairs: `(T_trivial,T_pauli)`, `(T_trivial,T_alternating)`,
  `(T_pauli,T_alternating)`, `(OA_plus,OA_minus)` — same support, equal
  absolute amplitudes.
- Block phase-isolation: `True` on all 8 checked tensors.
- `n=4` grid (256 filters): 0 profile differences, 0 unresolved on all four
  pairs.  `n=3` cocycle spot (16 filters): 0 differences on all three pairs.
- **Consequence:** any separator of `M(T_trivial)` vs `M(T_pauli)` or
  `M(OA_plus)` vs `M(OA_minus)` must be non-diagonal.

---

## 3. Theorem SM3-3 — two-corner no-go for orbit-suprema

**Statement (proved).**  Let `psi` be continuous on the profile space and
coordinatewise Schur-monotone.

1. Every cut spectrum `mu_b` of every `mu in M(T)` is a probability vector on
   at most `r_b` outcomes and therefore majorises the flat vector
   `(1/r_b,...,1/r_b)` (the unique majorisation minimum) and is majorised by
   the pure vector `(1,0,...,0)`.
2. If `psi` is coordinatewise Schur-concave, `F_psi(T) = psi(flat)` depends
   only on the cut-rank vector (flat point is in `M(T)` for all-cuts-flat `T`).
3. For every nonzero `T` with finite support and every support element `s*`,
   the diagonal filter `d_{i,s*_i} = N`, `d_{i,j} = 1` otherwise gives
   `gT / ||gT|| -> |s*>` as `N -> infinity`; in the closure every cut has rank
   one and `lambda_max >= N^2/(N^2 + S - 1)` (`S` support size).  Hence the
   pure product corner lies in `M(T)` closure and, if `psi` is coordinatewise
   Schur-convex, `F_psi(T) = psi(pure corner)` depends only on the format, not
   on `T`.
4. Consequently matched all-cuts-flat pairs are blind to every coordinatewise
   Schur-concave and every coordinatewise Schur-convex orbit-supremum; only
   non-Schur-monotone multi-cut orbit-suprema can separate them.

*Exact check (`two_corner`, check C05).*  All declared cut spectra majorise
flat and are majorised by pure.  Pure-corner approach at `N=16` (exact
Fractions): `T_trivial = T_pauli`: `2147483648/2147582723 >= 256/271`;
`OA_plus = OA_minus`: `4294967296/4294970371 >= 256/271`; `W_3`:
`32768/32769 >= 128/129`.

*Majorisation correction.*  The flat spectrum is the majorisation *minimum*
(`flat` is majorised by every spectrum), so Schur-concave functionals (such as
entropy) are maximised at flat.  (Some committed sibling text phrases this as
"majorised by the flat spectrum"; the direction is recorded here correctly and
does not change any sibling value.)

---

## 4. Theorem SM3-4 — exact single-cut orbit-supremum catalogue and flat CVZ values

**Statement (proved / independently reproduced).**  For every declared tensor
and every canonical cut `b`: rank `r_b` exactly; `sup_{g in GL} R_alpha(rho_b(gT))
= log_2 r_b` for every `alpha in [0, inf]` (majorisation upper bound,
attained at identity for all-cuts-flat tensors); `inf_g p_k = r_b^{1-k}`,
`sup_g p_k = 1` for `k = 2, 3`.

Exact profile/rank ledger (`declared_tensors`, check C03) reproduces:
`T_trivial/T_pauli/T_alternating` `[4,4,16,4,16,4,4]` all flat balanced;
`OA_plus/OA_minus` `[4,16,16,4,16,4,4]` all flat balanced (corrected GF(4)
table); `Delta_4/M_2` `[4,4,4]`; `Y_3/U_3_cw2` `[3,3,3]`; `A_trivial/A_pauli/
A_alternating` `[4,4,4]`; `W_3` `[2,2,2]` non-flat non-balanced; `GHZ_3`,
`unit_2` `[2,2,2]` flat balanced.

Exact flat CVZ values (`cvz_flat`, check C03): `T_trivial/T_pauli/T_alternating`
uniform `18/7`, singletons `2`, two-two `10/3`; `OA_plus/OA_minus` uniform
`20/7`, singleton `2`, two-two `4`; `Delta_4/M_2` `2`; `Y_3/U_3` `log_2 3`;
`A_trivial/A_pauli/A_alternating` `2`.  All values agree within matched pairs.

Renyi values in `Q[log_2 p]` at identity (`single_cut_catalogue`, check C06):
e.g. `W_3` cut 1 rank 2: `H = R_2 = R_3 = R_inf = log_2 3 - 2/3` bits
(`R_0 = 1` bit); flat rank-`r` cuts give `log_2 r` for all `alpha`.  Matched
`T_trivial/T_pauli` single-cut tables are identical.

---

## 5. Theorem SM3-5 — exact purity-sum orbit-infimum separating `D_2` and `W_3`

**Definition.**  For three-party tensors let `p_2(mu_b) = sum_i lambda_i^2` and
`G(T) = sup_{mu in M(T)} psi(mu)` with `psi(mu) = -sum_b p_2(mu_b)`.
`psi` is continuous, so `G` is an orbit-supremum: `M`-determined and
restriction-monotone (`S <= T => M(S) subset M(T) => G(S) <= G(T)`).

**Exact values (conditional on cited WDGC13 three-qubit polytopes).**
Each singleton marginal of a three-qubit state has rank at most 2, so
`p_2 = (1 + (2 lambda_max - 1)^2)/2` and `sum_b p_2 = 3/2 + (1/2) sum_b
(2 lambda_b - 1)^2`.

- `D_2` is in the GHZ class (`D_2 = (diag(1, 2^{1/6}))^{x3} GHZ_3`, squared
  weights `(1,2)`), so `Delta(D_2)` is the full three-qubit box; the minimum
  is attained at `lambda = (1/2,1/2,1/2)` giving `sum_b p_2 = 3/2` and
  `G(D_2) = -3/2`.
- `W_3` has `Delta(W_3) = {lambda in [1/2,1]^3 : lambda_1+lambda_2+lambda_3 >= 2}`
  (WDGC13).  By convexity of `x -> (2x-1)^2`,
  `sum_b (2 lambda_b -1)^2 >= 3 (2 (sum lambda_b)/3 - 1)^2 >= 3 (1/3)^2 = 1/3`,
  so `sum_b p_2 >= 3/2 + 1/6 = 5/3`, attained at `lambda = (2/3,2/3,2/3)`
  (the marginals of `W_3` itself).  Hence `G(W_3) = -5/3`.

Both tensors share `B(T) = {(2/3,1/3)^3}`.  Exact comparison:
`-3/2 > -5/3` iff `5/3 > 3/2` iff `10 > 9`.  Rational grid minima confirm:
`W_3` grid (positive triples denominator 6) min `5/3` at `(1/3,1/3,1/3)`;
`D_2` grid min `3/2` at `w = 1/2`.  Thus `G` is an exact rational
orbit-supremum separator of the B-matched pair `D_2/W_3`, distinct from the
logarithmic CVZ entropy functional.

---

## 6. Theorem SM3-7 — exact torus diagonal entropy orbit-suprema

Let the diagonal (torus) filter act with rational squared scales `x_{i,j} > 0`.
For `W_3 = |011>+|101>+|110>` the support weights are
`w_011 = x_{0,0} x_{1,1} x_{2,1}`, `w_101 = x_{0,1} x_{1,0} x_{2,1}`,
`w_110 = x_{0,1} x_{1,1} x_{2,0}`.  Setting `x_{1,1}=x_{2,1}=x_{0,1}=1` and
`x_{0,0}=a`, `x_{1,0}=b`, `x_{2,0}=c` gives any positive weight triple
`(a,b,c)` with `a+b+c = 1`.  The three party marginals are
`(a,1-a)`, `(b,1-b)`, `(c,1-c)`, so `sum_b H_b = h(a)+h(b)+h(c)` and, by
strict concavity of the binary entropy, the maximum is at `a=b=c=1/3`:
`3 h(1/3) = 3 log_2 3 - 2` bits, strictly less than `3` bits because
`3^3 = 27 < 32 = 2^5`.  For `D_2` (squared weights `(1,2)`) diagonal filters
realise any `w in (0,1)` at all three parties simultaneously, so
`sup = 3 h(1/2) = 3` bits (attained at flat `w=1/2`).

For every declared all-cuts-flat tensor the diagonal supremum of `sum_b H_b`
is `sum_b log_2 r_b`, attained at identity (all cuts flat): exact values
`18` bits (`T_trivial/T_pauli/T_alternating`), `20` bits
(`OA_plus/OA_minus`), `6` bits (`A` family, `Delta_4/M_2`),
`3 log_2 3` bits (`Y_3/U_3`).  Equal within matched pairs, so no diagonal
entropy functional separates any matched pair (consistent with SM3-2).

---

## 7. Theorem SM3-8 — asymptotic entropy cone from moment closure

**Definitions.**  `E(T) = closure{(H_b(mu_b))_b : mu in M(T)}` with Shannon
entropy in bits (and any fixed additive entropy functional); `C(T)` is the
closed convex cone generated by `union_{n>=1} (1/n) E(T^{x n})`, where
`T^{x n}` is the grouped `n`-fold tensor power (party `i` carries the `n`
copies of party `i`).

**Statement (proved).**

1. **Box bound:** `C(T) subset prod_b [0, log_2 r_b(T)]`.  Indeed the cut
   flattening rank of `T^{x n}` is `r_b^n` (rank multiplicative under grouped
   tensor product), and every filtered marginal spectrum is majorised by the
   flat vector, hence has entropy `<= log_2 r_b^n`; divide by `n`.
2. **Product-filter inclusion:** `E(T) subset C(T)`.  If `g` realises `mu` in
   `M(T)`, the product filter `g^{x n}` realises the product profile whose
   cut spectra are convolution powers; Shannon entropy is additive,
   `h(mu^{*n}) = n h(mu)`, so `h(mu) in (1/n) E(T^{x n}) subset C(T)`.
3. **Single-copy restriction:** `S <= T` implies `S^{x n} <= T^{x n}`, hence
   `M(S^{x n}) subset M(T^{x n})`, `E(S^{x n}) subset E(T^{x n})` and
   `C(S) subset C(T)`.
4. **Asymptotic restriction:** `S <~ T` implies `C(S) subset C(T)`.  If
   `S^{x n} <= T^{x (n+o(n))}`, any `x = lim v_j/n_j` with
   `v_j in E(S^{x n_j})` has `v_j in E(T^{x m_j})` with `m_j/n_j -> 1`;
   `v_j/m_j` lies in a fixed compact box, so along a subsequence it converges
   to some `y in C(T)`, and `x = y`.
5. **Flat rate point:** for all-cuts-flat `T` the flat point of `M(T)` gives
   the rate vector `h* = (log_2 r_b)_b in E(T) subset C(T)`, which is the box
   corner.  For `W_3`, `h* = (1,1,1)` while the single-copy diagonal supremum
   of `sum_b H_b` is `3 log_2 3 - 2 < 3`; whether `h* in C(W_3)` is
   **OPEN-SM3-5**.

**Exact checks (C09).**  Grouped `W_3^{x 2}`: dims `(4,4,4)`, cut ranks `4 =
2*2`, cut spectrum the convolution `(4/9,2/9,2/9,1/9)`, entropy
`2 log_2 3 - 4/3 = 2 h(2/3,1/3)` exactly.  Explicit restriction
`S = |000> = (diag(1,0) (x) I (x) I) GHZ_3` has ranks `[1,1,1]` inside
GHZ_3 ranks `[2,2,2]` (box inclusion).  All declared boxes recorded.

---

## 8. Theorem SM3-9 — `F_2^2` cocycle / `mu_4` gauge audit and conditional `n=3` separation

### 8.1 Exhaustive cocycle and gauge enumeration (`cocycle_family`, check C10)

On `G = F_2^2` (labels `0,1,2,3`, law XOR) normalised `+-1` cocycles
`q(0,b)=q(a,0)=0` satisfy the `F_2` cocycle identity.  Exhaustive scan over the
`9` free bits (`512` assignments) yields exactly `16` cocycles, closed under
XOR (4-dimensional `F_2` subspace).  Coboundaries `delta f(a,b)=f(a)+f(b)+f(a+b)`
give `2` elements, so `dim H^2(F_2^2; F_2) = 4 - 1 = 3`.  The alternating
commutator bicharacter `q(a,b)+q(b,a)` takes exactly two values, `8` cocycles
each.  The `64` `mu_4` gauges (Q(i) diagonal, `d_a = i^{e(a)}`, `e(0)=0`)
with `d_a d_b d_{a+b}^{-1} in {+-1}` number `32`; they act on the 16
cocycles with exactly **two orbits of size 8**.  Every one of the 16
three-party `A_q` tensors and 16 four-party `T_q` tensors is diagonal-gauge
equivalent to the trivial or Pauli representative (`8` trivial, `8` Pauli);
all 16 `A_q` have flat profile `[4,4,4]` and all 16 `T_q` flat
`[4,4,16,4,16,4,4]`, all balanced.

### 8.2 Exact `GL` relations (`gl_relations`, check C10)

- Walsh-Hadamard `F4[x][a] = (-1)^{popcount(x&a)}`: `F^2 = 4I`, `det F = 16`,
  and `(F4 (x) F4 (x) F4) A_trivial = 16 Delta_4` exactly.
- Wedderburn `Phi` (columns the row-major vectorisations of `I, Z, X, ZX`),
  `det Phi = 4`; `(Phi^3) A_pauli` followed by the party-2 transpose `P`
  (`det P = -1`, `E_{ij} -> E_{ji}`) equals `4 M_2` exactly.
- Diagonal sign gauge `f(a) = (-1)^{a_1 a_2}` maps `A_alternating` to
  `A_trivial`.

Consequently `M(A_trivial) = M(Delta_4)` and `M(A_pauli) = M(M_2)` (GL
invariance of `M` and scalar invariance `M(cT)=M(T)`).

### 8.3 Exact `p_4` certificate (`p4_certificate`, check C11)

| key `(i,j,k)` | squared weight |
|---|---|
| `(0,0,0)` | `1/4` |
| `(0,1,1)` | `1/6` |
| `(1,0,1)` | `1/12` |
| `(0,2,2)` | `1/12` |
| `(1,1,2)` | `1/6` |
| `(1,2,3)` | `1/4` |

Weights sum to `1`; every rest-fibre is unique at each party, so the reduced
Grams are exactly diagonal with marginals `(1/2,1/2,0,0)`,
`(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`.  Hence `p_4` lies in the full moment
polytope and, by cited `Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)`, in
`Delta(Delta_4)`.  Cited `2503.22633v1` Theorem 1.4 (`n=2,c=4`) states
`p_4 notin Delta(M_2)`.  Conditional on that theorem,
`M(A_trivial) != M(A_pauli)` for the three-party `F_2^2` cocycle family.  The
four-party duplicated pair `T_trivial/T_pauli` does **not** inherit this
separation and remains **open**.

---

## 9. Theorem SM3-6 / SM3-11 — four-party matched pairs: obstructions and non-diagonal witnesses

- **Torus-blind:** SM3-2 (256-filter grid, 0 differences).
- **Corner/Schur-blind:** SM3-3.
- **Single-cut-blind:** SM3-4 (identical ranks, Renyi and flat CVZ tables).
- **Exact non-diagonal shear witness (`non_diagonal_witness`, check C12):**
  `S = I + E_{0,1}` (unitriangular, `det=1`) applied on all four parties.  The
  party-0 reduced Gram is `4 x 4`; exact Faddeev-LeVerrier characteristic
  polynomials:
  - `T_trivial`: `x^4 - 65 x^3 + 898 x^2 - 3408 x + 3168`;
  - `T_pauli`: `x^4 - 65 x^3 + 914 x^2 - 4192 x + 4224`;
  - `OA_plus`: `x^4 - 41 x^3 + 508 x^2 - 2375 x + 3465`;
  - `OA_minus`: `x^4 - 37 x^3 + 448 x^2 - 2155 x + 3465`.
  Both pairs therefore have different filtered party-0 spectra at this fixed
  invertible non-diagonal filter.
- **Basis-level vs profile distinction:** `H_4` (4x4 Hadamard) on party 0
  gives **different** exact Gram matrices at mask 3 for `T_trivial` vs
  `T_pauli`, while both spectra remain flat `(1/4,1/4,1/4,1/4)` (equal
  profile).  Thus a Gram-matrix difference is not a profile difference.
- **Honest limit:** a single filter shows the filtered states differ, but
  `M(T_trivial)=M(T_pauli)` asks whether the whole orbit-supremum regions
  coincide; no for-all-GL bound was found, so both four-party equalities
  remain **OPEN-SM3-1 / OPEN-SM3-2**, and no universal spectral point separator
  is constructed on any matched flat pair.

Moreover the `16` four-party cocycle tensors `T_q` are gauge-equivalent to
`T_trivial` or `T_pauli`, so their `M`-equality reduces to
`M(T_trivial)=M(T_pauli)`.

---

## 10. Primary sources (exact versions, URLs, labels, response ids)

Full metadata and declared ASCII snippet SHA-256 are in
`data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018); J. Amer.
   Math. Soc. 36(1) (2023) 31-79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851`; fetch response `my0z5gkuwnvj4r`.  Used:
   Section 1.1 spectral point axioms, Theorem 1.1, Example 1.4, Proposition 1.6,
   Section 1.3 quantum functionals/entanglement polytope, Theorem 3.30.
2. **VBCLNWZ25** — M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter,
   J. Zuiddam, *The moment polytope of matrix multiplication is not maximal*,
   `arXiv:2503.22633v1` (28 Mar 2025), unrefereed preprint; DOI
   `10.48550/arXiv.2503.22633`; `https://arxiv.org/abs/2503.22633` and
   `https://arxiv.org/html/2503.22633v1`; fetch responses `my0z5gkuwnvj4r`
   (abstract), `my0z5ncevi17xu` (HTML full text).  Used: Definition 1.1,
   Theorem 1.2, Theorem 1.4, Corollary 1.5, Section 1 remark
   `Delta(C^m x C^m x C^m) = Delta(U_m)` for `m in {2,3,4}` and the explicit
   `p_4`.  Author list follows the arXiv HTML; a Copenhagen research-portal
   search snippet additionally named M. Christandl (metadata discrepancy
   recorded; not used for any mathematical claim).
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013) 1205-1208; DOI
   `10.1126/science.1232957`; `https://arxiv.org/abs/1208.0365`; fetch
   responses `my0z5gkuwnvj4r` (abstract), `my0z5hi1xyqzxc` (v4 HTML).  Used:
   three-qubit polytopes (W class upper pyramid, GHZ class whole polytope),
   explicit inequality `lambda_max(1)+lambda_max(2)+lambda_max(3) >= 2` (read
   from the classification/slides snippet `my0z5b8967hb0b`; not re-proved),
   four-qubit W-class pyramid (context).
4. **Carried / not re-fetched:** Strassen `Q~(M_2)=4`, `R~(M_2)=2^omega`,
   `rank(M_2)=7`, and `omega > 2` openness are carried as unverified primary
   metadata from committed text; the Derksen-Makam rank notions are context
   only (no maxrank/ncrank computation is claimed in this lane).

Quote hashes are SHA-256 over the declared ASCII snippets listed in
`primary_sources[*].verified_ascii_snippet_sha256`; they are provenance checks
for the recorded snippets, not full-document hashes.

---

## 11. Open ledger, honest negatives, residual risks

**Open problems (`results.json["open_problems"]`).**

- **OPEN-SM3-1** `M(T_trivial) = M(T_pauli)`?  (four-party duplicated-output
  field; torus/corner/single-cut blind; no for-all-GL bound found).
- **OPEN-SM3-2** `M(OA_plus) = M(OA_minus)`?
- **OPEN-SM3-3** unconditional `p_4 notin Delta(M_2)` (hence unconditional
  `M(A_trivial) != M(A_pauli)` for the three-party cocycle family).
- **OPEN-SM3-4** universal spectral point separator on any matched flat pair
  (equivalently `omega > 2` for `Delta_4/M_2`).
- **OPEN-SM3-5** is the flat rate point `(log_2 r_b)_b` in `C(W_3)` (can
  asymptotic averaging/filtering reach the box corner on a non-flat tensor)?
- **OPEN-SM3-6** classify non-Schur-monotone multi-cut orbit-suprema that can
  separate balanced matched all-cuts-flat pairs.
- **OPEN-SM3-7** `M(Y_3) = M(U_3)` (carried); extend the purity-sum
  orbit-infimum to other non-flat matched pairs.
- **OPEN-SM3-8** does `M(T)=M(S)` on balanced matched flat pairs imply
  asymptotic equivalence or determine `Q~`, `R~`?  No implication is proved.

**Honest negatives.**

1. No new universal spectral point and no spectral separator of any matched
   flat pair.
2. `M(T_trivial)=M(T_pauli)` and `M(OA_plus)=M(OA_minus)` are not settled;
   only obstructions and finite non-diagonal filter witnesses are given.
3. The three-party cocycle-family `M`-separation is conditional on the
   unrefereed `2503.22633v1` Theorem 1.4; `p_4` membership in the full moment
   polytope is exact in-lane, non-membership is not re-proved.
4. The purity-sum separator for `D_2/W_3` uses the cited WDGC13 polytope
   classification; only the exact Jensen/convexity arithmetic and grid minima
   are in-lane.
5. The phase-blind theorem requires the sufficient rank-one-block
   phase-isolation condition; it does not classify all phase-blind tensors.
6. Finite diagonal grids and finite shear/Hadamard filter witnesses certify
   finite facts only.
7. The asymptotic entropy cone statements are structural; `C(W_3)` and
   `h* in C(W_3)` are not computed exactly.
8. `dim H^2(F_2^2; F_2)=3` (F_2 coefficients) is not conflated with the
   `C^*`-coefficient dimension `1` (alternating bicharacters); the gauge-orbit
   statement uses `mu_4` gauges preserving normalisation.

**Residual risks.**  Unrefereed `2503.22633v1` Theorem 1.4; cited WDGC13
polytope inequalities; carried Strassen/`omega` values; sufficient-only
phase-isolation; finite bounded caps; structural asymptotic-cone argument;
metadata discrepancy in one VBCLNWZ25 search snippet; no priority or novelty
over CVZ17, VBCLNWZ25, WDGC13, Derksen-Makam, Strassen, or committed sibling
lanes.

---

## 12. Reproducibility

```bash
python3 -m experiments.round18_spectral_moment3.run_all
python3 -m pytest -q tests/test_round18_spectral_moment3.py
```

The runner writes deterministic `data/results.json` (`sort_keys=True`,
`indent=2`, trailing newline, only ints/strings/lists/dicts/bools; rationals as
strings) and `manifest.json` with SHA-256 hashes of `results.json` and all
owned sources.  13 checks (`C01`–`C13`), 0 failures, runtime about 1.6 s:
declared profiles for 15 tensors, 256-filter n=4 equality grid, 16-filter n=3
cocycle spot, exact purity-sum and torus-entropy tables, grouped `W_3^{x 2}`,
exhaustive `2^9` cocycle enumeration, 64 `mu_4` gauges, exact Fourier /
Wedderburn / sign-gauge tensor identities, `p_4` certificate, and exact
Faddeev-LeVerrier shear characteristic polynomials.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_spectral_moment3.py`.
