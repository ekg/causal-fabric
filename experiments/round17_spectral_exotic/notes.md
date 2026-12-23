# Round-17 Wave-4 lane `spectral_exotic` — candidate universal spectral points beyond QG4 and exact no-go statements

Owner: `round17-spectral-exotic` · round 17 · claim prefix `R17SPEC3-` ·
lane directory `experiments/round17_spectral_exotic/` · test file
`tests/test_round17_spectral_exotic.py`.

Commands:

```bash
python3 -m experiments.round17_spectral_exotic.run_all
python3 -m pytest -q tests/test_round17_spectral_exotic.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact (`int`, `fractions.Fraction`, and the exact
quadratic field `Q(sqrt(2), i)` for the D4/Q8 Fourier unitary). No floating
point, randomness, wall clock, or sibling-lane import enters `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`. Bounded
finite computations certify finite identities/orderings only and never prove
an unbounded or asymptotic statement.

**Startup web-search verification.** A `web_search` call was executed before
any lane file edit. Recorded response id: **`my0c8kx3qi6x3p`** (provider
`openai`, query "Christandl Vrana Zuiddam universal points asymptotic spectrum
tensors quantum functionals singleton rank"). It confirmed that at a simplex
vertex `F^theta(T)` is exactly the corresponding one-leg flattening rank, and
that `min_theta F^theta = asymptotic slice rank`. Two follow-up searches on
field extension of the asymptotic spectrum are recorded as
`my0cbvd99ps80d` and `my0cbvp7z06d3d`. Primary sources fetched and read with
exact versions and theorem numbers are listed in Section 11.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact
version/theorem number and exact finite certificate), **conjectural/open**,
**refuted** (explicit counterexample). No broad priority claim over
CVZ/VZ/BCFLN/ALP/SDW/Strassen is made.

---

## 0. Short verdict

The lane attacks the remaining `novel-spectral-point-constructions` task.
It delivers **no unconditional universal spectral point separating any
declared balanced matched-B pair**, and it proves a set of exact structural
no-go/refutation statements plus sharper evaluations:

1. **Rank-only classification (Theorem 2).** Every universal spectral point
   whose value depends only on the vector of flattening ranks is one of the
   cut-rank (gauge) points `r_b`. Proved for `k=3` (three explicit profiles,
   constraint matrix rank `3/3`) and `k=4` (fourteen explicit profiles,
   constraint matrix rank `21/21`). Hence no rank-profile function beyond the
   gauge points exists, and all such points are blind on matched-B pairs.
2. **Gauge/singleton identification (Theorem 1).** Every cut-rank point
   `r_b` is a universal spectral point over any field and equals the CVZ
   singleton/single-bipartition quantum functional `F^{delta_b}=F_{delta_b}`.
   Finite axiom certificates pass for `k=3` (9 normalisation, 300
   multiplicativity, 300 additivity, 378 restriction checks) and `k=4`.
3. **Pointwise operations are not a source of new points (Theorem 3).**
   Geometric means/log-convex combinations of spectral points are normalised,
   monotone and multiplicative but fail additivity (exact integer certificate
   `48 > (4^{1/3}+2)^3`); pointwise max/min fail multiplicativity; sum,
   product, convex combination and inverse fail normalisation, additivity or
   monotonicity; same-arity tensor-product shifts, direct-sum shifts and
   powers are identities.
4. **Algebra-functionals candidates fail (Theorem 4).** The simple-block
   count `t(A)` passes normalisation/additivity/multiplicativity but fails
   monotonicity on the exact restriction `(pi x pi x pi)M_2 = <2>_3`
   (`t=2>1`). The Alder-Strassen bound `AS(A)=2 dim A - t(A)` passes
   normalisation/additivity but fails multiplicativity on `M_2 (x) M_2 = M_4`
   (`31 != 49`). The candidate `S(A)=sum of block degrees` passes the three
   algebraic axioms on the tested algebra semiring but cannot be monotone
   (extension would give a universal point with value `2` at `M_2`, below
   `Q~(M_2)=4`); explicit monotonicity witness open.
5. **Exact finite value intervals and W/unit/M_2 witnesses (Theorem 5).**
   `U_2^4=<2>_4` has spectral value exactly `2` for every point. For the
   W-like tensor the spectral values fill `[3*2^{-2/3}, 2]`; exact endpoint
   certificates (`27/4`, rational cube bounds), exact degeneration proving
   `R~(W)=2`, and rational point `19/10` strictly inside. Every value at `W`
   is already attained by a CVZ quantum functional. For `M_2` the spectral
   values fill `[4,2^omega]`, while all single-bipartition/laminar quantum
   values equal `4`; hence an exotic value (equivalently a separator from
   `Delta_4`) exists iff `omega>2`.
6. **Smaller ALP higher-mode witness (Theorem 6).** For `p=36, q=25`,
   `25 > 22 = 2(sqrt(36)+sqrt(25))` and exact big-integer comparisons give
   `2(36^{23/50}+25^{27/50}) < 22`, so `ACR(T_{36,25}) < 22` while the
   quantum/support-class minimum is `22`. The separating spectral point
   `phi in Z\Q` is nonconstructive and external (ALP26 Theorem 3.22 /
   Proposition 1.9); `T_{36,25}` is not balanced and not all-cuts-flat, and
   this is not a matched-B pair separation.
7. **Declared-pair evaluation (Theorem 7).** Six balanced matched-B pairs
   (including the twisted `Z2 x Z2` cocycle pair from the isospectral lane)
   have identical complete labelled profiles and exact equal values for all
   cut-rank points, all flat single-bipartition/singleton-uniform spectral
   values, and QG4 points. For the twisted pair `R~=16` exactly for both and
   tensor rank `16` exactly for both; for `T1_m/T2_m` we record exact rank and
   asymptotic-rank intervals; for D4/Q8 all spectral points agree by exact LU.
8. **D4/Q8 exact LU re-certification (Theorem 8).** Independent
   `Q(sqrt(2),i)` Fourier unitaries map `T_D4` to `T_Q8` on all 512 entries.
9. **Extension/collapse criteria (Theorem 9).** Sub-semiring criterion for
   separability; tensor-power collapse (`T^{xm} ~ S^{xm} => phi(T)=phi(S)`),
   applied to D4/Q8 and to equal rank `256` of the twisted squares; real-vs-
   complex collapse (every real spectral point extends to a complex one, so
   real and complex values coincide on rational tensors); interval-value
   family `phi(T)=x` for every `x in [Q~(T),R~(T)]` (nonconstructive
   extension step, no claim of lying outside QG4).
10. **Open limits (Theorem 10 + open ledger).** `omega>2`, `R~(U_3)>3`,
    exotic spectral points beyond the classes studied, twisted/OA
    separability, explicit ALP `phi`, source `P_E`, and complete 4-tensor
    classification remain open.

---

## 1. Definitions, conventions, fields, caps

- A `k`-tensor is an element of `V_1 (x) ... (x) V_k`; restriction
  `S <= T` iff `S = (A_1 (x) ... (x) A_k) T` with linear maps `A_i`.
- A **universal spectral point** (CVZ Section 1.1; BCFLN Section 1.1) is a
  map `phi` from `k`-tensors to `R_{>=0}` satisfying:
  (a) monotone under restriction; (b) multiplicative under tensor product;
  (c) additive under direct sum; (d) normalised `phi(<r>_k)=r` on unit
  tensors.
- A bipartition is a canonical mask `m` with bit 0 set and
  `m != (1<<k)-1`; for `k=4` canonical masks are `1,3,5,7,9,11,13`; for `k=3`
  they are `1,3,5`.
- `rho_b(T) = Tr_{b^c}|T><T|/<T,T>`; the cut (flattening) rank `r_b(T)` is
  the matrix rank of the flattening across `b`.
- **Flat cut**: every nonzero eigenvalue of `rho_b` equals `1/r_b`. With
  integer flattening matrix `M`, rank `r` and Gram matrix `G = M M^T`
  (`tr = tr G`), flatness is the exact integer identity `r G^2 = tr G`.
  For a flat cut the nonzero spectrum is `(1/r)^r` with `dim_S - r` zeros on
  the subset side.
- **Balanced / 1-uniform**: `rho_i(T) = I_{d_i}/d_i` for every party; checked
  as `flat` and `rank = d_i` on every singleton cut.
- **Cut-rank/gauge point** `r_b`: flattening rank across bipartition `b`.
- **QG4** (committed Wave-3 context, R17SPEC2-09): universal spectral points
  generated from (i) CVZ quantum functionals (all lower; upper for
  singleton/laminar support), (ii) Strassen/ALP upper support and edge
  functionals (over `C`; over `Q` on flat tensors), (iii) all groupings,
  (iv) all Strassen/WZ universal extensions from `T_lq` of laminar quantum
  functionals.
- **Rank-only point**: a universal spectral point `phi` for which there is a
  function `F` with `phi(T) = F(r_b(T))` depending only on the vector of
  flattening ranks.
- Fields: exact certificates over `Q`; quantum/support statements over `C`;
  `D4/Q8` Fourier unitary over `Q(sqrt(2),i)`. Positive characteristic is
  outside our pair family and only cited (ALP26 Theorem 1.1).
- Caps: 6 declared pairs; 11 catalogue tensors; 14 explicit `k=4` profiles;
  `T_{p,q}` witness `(36,25)` and prior `(3^12,2^12)`; bounded exact maps
  certify finite identities/orderings only.

---

## 2. Theorem 1 — gauge/cut-rank points and singleton quantum functionals

**Theorem 1.** Let `k >= 2` and let `b` be any nontrivial bipartition. Then:

1. The flattening rank `r_b` is a universal spectral point on `k`-tensors
   over any field:
   - normalisation: for the unit tensor `<r>_k`, the `b`-flattening matrix has
     `r` nonzero rows/columns and rank `r`;
   - restriction monotonicity: if `S = (A_1 (x) ... (x) A_k)T`, then the
     `b`-flattening of `S` is `(x_{i in b} A_i) M_b(T) (x_{i in b^c} A_i^T)`,
     so `r_b(S) <= r_b(T)`;
   - multiplicativity: the `b`-flattening of `T (x) S` is the Kronecker
     product of the flattenings, whose rank is the product of the ranks;
   - additivity: for the direct sum `T (+) S` in `(V_i (+) W_i)`, the
     `b`-flattening is block diagonal with blocks `M_b(T)` and `M_b(S)` (all
     cross blocks are zero because `T` lives in the all-`V` block and `S` in
     the all-`W` block), so ranks add.
2. For complex tensors, `r_b = F^{delta_b}(T) = F_{delta_b}(T)`, where
   `F^{theta}` and `F_theta` are the CVZ upper/lower quantum functionals:
   CVZ Theorem 3.30 gives `E^theta = E_theta` for singleton-supported
   distributions, and Corollary 3.31 makes `F^theta=F_theta` a universal
   spectral point. For a single bipartition `b`, the Schur-Weyl rank bound
   forces `ell(lambda) <= r_b` for any nonzero projector on `T^{x n}`, and
   all diagrams with `ell(lambda) <= r_b` occur (write `T = sum_{i<=r_b}
   u_i (x) v_i` with independent `u_i`; the words `u_{i_1} (x) ... (x)
   u_{i_n}` span `(span u)^{x n}`), hence `E^{delta_b}(T)=log_2 r_b`.
   Whitening `rho_b` by a local filter gives `E_{delta_b}(T)=log_2 r_b`.
   This is CVZ Example 1.4 (gauge points, quoting Strassen 1988 Eq. 3.10) and
   the statement in BCFLN26 intro that a single-bipartition upper quantum
   functional equals the flattening rank.

**Exact finite certificates (`results.json: gauge_points`).** For `k=3`,
all three cut-rank points pass 9 normalisation, 300 multiplicativity, 300
additivity and 378 restriction-monotonicity checks on the explicit catalogue
`{<1>_3,<2>_3,<3>_3,T_x,T_y,T_z,(3,2,2),(2,3,3),W,M_2}` and deterministic
restriction maps (swaps, shears, diagonal projections, one-leg projections).
For `k=4` the same checks pass on `<2>_4`, a 4-party Bell-type tensor and
`T_0` of the twisted pair. The general proof is symbolic.

*Scope note.* For `k=4` a distribution `theta` uniform over all seven
bipartitions is **not** laminar; the flat-cut formula
`prod_b r_b^{theta_b}` is the CVZ lower quantum evaluation and is **not** a
universal spectral point there (BCFLN26 Theorem 3.14). Only single-bipartition
and laminar `theta` give universal spectral values; `pair_evaluations` labels
these separately (`single_bipartition_spectral_values`,
`singleton_uniform_spectral_exponent`, `uniform_all_lower_quantum_exponent`).

---

## 3. Theorem 2 — classification of rank-only spectral points

**Theorem 2.** Let `phi` be a universal spectral point on `k`-tensors whose
value depends only on the vector of flattening ranks: `phi(T)=F(r(T))`.
Then `phi` is one of the cut-rank points `r_b`.

*Proof.* Let `M = {r(T): T != 0} subset N^m` be the additive submonoid of
achievable rank profiles (`m = 2^{k-1}-1`). Direct sums give
`r(T (+) S) = r(T)+r(S)` and tensor products give `r(T (x) S)=r(T) box r(S)`
(componentwise product; rank of Kronecker product). Hence `F` is additive and
multiplicative on `M`, with `F(r,...,r)=r` from unit tensors.

**Linearity lemma.** Any additive `F:M -> R` on an additive submonoid
`M subset N^m` is the restriction of a linear functional `c . x` (`c in
R^m`). Indeed `F(0)=0` and `F` extends to the Grothendieck group
`M^gp = M - M <= Z^m` by `F(p-q)=F(p)-F(q)` (well-defined because
`p-q=p'-q'` implies `p+q'=p'+q`). This is a group homomorphism
`M^gp -> R`; tensoring with `R` gives a linear map on the subspace
`span_R(M) <= R^m`, which extends to `c . x` on `R^m`. No cofinality
assumption is needed.

With `F(p)=c . p`, normalisation gives `sum_i c_i = 1`. The
multiplicativity condition `F(p box q)=F(p)F(q)` reads
`(c.p)(c.q) - c.(p box q) = 0`. Expanding and using `sum_i c_i = 1`,
```
(c.p)(c.q) - c.(p box q)
  = - sum_{i<j} c_i c_j (p_i - p_j)(q_i - q_j) =: -E_{p,q}(c).
```
Thus every achievable pair `(p,q)` gives the linear equation
`E_{p,q}(c)=0` on the pairwise products `d_{ij}=c_i c_j`:
`sum_{i<j} (p_i-p_j)(q_i-q_j) d_{ij} = 0`. If these vectors span
`R^{C(m,2)}`, all `d_{ij}=0`, so at most one `c_i` is nonzero; since
`sum c_i=1`, exactly one `c_i=1` and `phi(T)=r_i(T)`. ∎

**Exact certificates (`results.json: rank_only_classification`).**

- `k=3`: the explicit tensors `T_x = |000>+|011>`, `T_y = |000>+|101>`,
  `T_z = |000>+|110>` have profiles `(1,2,2)`, `(2,2,1)`, `(2,1,2)` (mask
  order `1,3,5`). The three pairwise constraint vectors span `R^3` (rank
  `3/3`). Exact polynomial expansion verifies
  `(c.p)(c.q)-c.(p box q) = -E_{p,q}(c)` under `c_3=1-c_1-c_2`, giving
  the three equations `-c_1 c_3=0`, `-c_1 c_2=0`, `-c_2 c_3=0`
  (`constraint_E_before_c3_substitution`).
- `k=4`: fourteen explicit 4-party tensors (diagonal units, twisted
  `Z2 x Z2` tensor, three Bell-pair products, `T1_m1`, `OA_plus`, and party
  permutations of the twisted tensor and `T1_m1`) yield 14 distinct profile
  vectors. The pairwise constraint matrix over the 21 pairs `(c_i c_j)`
  has exact rank `21/21` over `Q` (`constraint_matrix_shape [91, 21]` with
  `66` nonzero constraint rows out of `91` profile pairs,
  `constraint_matrix_rank 21`). Therefore all 21 products vanish and only
  one `c_i=1`: the 7 cut-rank points are the only rank-only spectral points
  on 4-tensors.

**Consequence.** Every rank-only spectral point is blind on every matched-B
pair (by definition of matched-B) and lies in QG4 (it is a singleton
quantum functional by Theorem 1).

---

## 4. Theorem 3 — pointwise operation candidates fail

All checks are exact (`results.json: operation_candidates`).

1. **Geometric mean / log-convex combination.** For spectral points `F_i`,
   `phi_geo(T) = prod_b r_b(T)^{theta_b}` (`sum theta=1`) is normalised,
   restriction-monotone and multiplicative (ranks multiply), but fails
   additivity. With `theta=(1/3,1/3,1/3)`, `T_x` profile `(1,2,2)` and
   `<2>_3` profile `(2,2,2)`: `T_x (+) <2>_3` has profile `(3,4,4)`, so
   `phi_geo(T_x)^3 = 4`, `phi_geo(<2>_3)^3=8`, `phi_geo(T_x (+) <2>_3)^3=48`.
   Exact integer certificate: `(159/100)^3 > 4` (`159^3 = 4,019,679 >
   4,000,000`), hence
   `(4^{1/3}+2)^3 = 12 + 6*4^{2/3} + 12*4^{1/3} <
   12 + 6*(159/100)^2 + 12*(159/100) = 462486/10000 < 48`.
   Thus `phi_geo(T_x (+) <2>_3) > phi_geo(T_x)+phi_geo(<2>_3)`.
2. **Pointwise max.** `phi_max(T)=max_b r_b(T)` is normalised and monotone
   but fails multiplicativity and additivity. Explicit tensors with profiles
   `(3,2,2)` and `(2,2,3)`: `phi_max(T)=phi_max(S)=3`, `T (x) S` has
   profile `(6,4,6)` so `phi_max(T (x) S)=6 != 9`; direct sum has profile
   `(5,4,5)` so `phi_max(T (+) S)=5 != 6`.
3. **Pointwise min.** Profiles `(2,3,3)` and `(3,3,2)`:
   `phi_min(T)=phi_min(S)=2`, product profile `(6,9,6)` has minimum `6 != 4`.
4. **Pointwise sum, product, convex combination and inverse.**
   Let `f=r_{mask1}`, `g=r_{mask5}`.
   - sum `f+g`: fails normalisation (`2r != r`) and multiplicativity
     (on `T_x,T_y`: product value `4` vs `9`);
   - product `f g`: fails normalisation (`r^2 != r`) and additivity
     (on `T_x (+) T_y`: `9` vs `4`);
   - convex combination `(f+g)/2`: normalised and additive, fails
     multiplicativity: `h(T_x)=h(T_y)=3/2`, `h(T_x (x) T_y)=2` vs `9/4`;
   - inverse `1/r_b`: fails normalisation and monotonicity on the exact
     restriction `(pi x pi x pi) M_2 = <2>_3` (`pi` maps `E_00->e_0`,
     `E_11->e_1`, `E_01,E_10->0`): `1/2 > 1/4`.
5. **Tensor-product shift, direct-sum shift, powers.** For a fixed nonzero
   tensor `C` in the same semiring, `phi(T (x) C)/phi(C) = phi(T)` by
   multiplicativity, `phi(T (+) C)-phi(C) = phi(T)` by additivity, and
   `phi(T^{x m})^{1/m} = phi(T)`; these operations produce no new spectral
   points. Sample multiplicative checks pass on the catalogue.

*Scope.* This refutes the natural pointwise algebraic operations and
same-arity shifts; it does not rule out exotic geometric/valuation or
interior-weight constructions outside these operations.

---

## 5. Theorem 4 — algebra functionals

Let `M_A` be the 3-party multiplication tensor of a finite-dimensional
semisimple associative algebra `A` over `C`. All identity checks are exact
over `Q` (`results.json: algebra_functionals`).

1. **Simple-block count `t(A)`.** For `A = (+) M_{d_i}(C)`, `t(A)` is the
   number of summands (`t(C^r)=r`, `t(M_n)=1`). It passes normalisation
   (`t(C^r)=r`), additivity on direct sums (`t(C^2 (+) C^3)=5=t(C^2)+t(C^3)`,
   `t(M_2 (+) M_2)=2`), and multiplicativity on tensor products:
   `C^2 (x) C^3 = C^6` and `M_2 (x) M_2 = M_4` (both tensor identities
   verified exactly, the latter after the explicit local basis permutation
   swapping the bits `j_1` and `i_2`). But `t` fails restriction
   monotonicity: the exact linear map
   `pi = [[1,0,0,0],[0,0,0,1]]` (matrix units indexed `E_00,E_01,E_10,E_11`)
   satisfies `(pi x pi x pi) M_2 = <2>_3 = M_{C^2}` (verified tensor
   equality), while `t(M_2)=1 < 2=t(<2>_3)`.
2. **Alder-Strassen bound `AS(A)=2 dim A - t(A)`.** `AS(C^r)=r`,
   `AS(M_2)=7`, `AS(M_4)=31`. It is additive on the tested direct sums
   (`AS(C^2 (+) C^3)=5=2+3`, `AS(M_2 (+) M_2)=14=7+7`) and normalised, but
   fails multiplicativity on `M_2 (x) M_2 = M_4`: `AS(M_4)=31 != 49 =
   7*7`.
3. **Sum of block degrees `S(A)=sum_i d_i`.** `S(C^r)=r`,
   `S(M_n)=n`; it passes normalisation, additivity and multiplicativity on
   the algebra semiring (`S(M_2 (x) M_2)=4=2*2`). It **cannot** be
   restriction-monotone: if it were, Strassen's extension theorem
   (STR88 Prop. 3.3; WZ Thm 4.16) would produce a universal spectral point
   with `phi(M_2)=S(M_2)=2`, contradicting `phi(M_2) >= Q~(M_2)=4` (VZ26,
   Proposition 1.6 and `Q~(MM_2)=4`). An explicit violating restriction is
   not exhibited; it is recorded as open.

---

## 6. Theorems 5 and 6 — exact finite value intervals and ALP higher-mode witness

1. **Unit tensor `U_2^4=<2>_4`.** Every spectral point satisfies
   `phi(2)=2`; all cuts have rank 2 flat; spectral value interval `[2,2]`.
2. **W-like tensor** `W = e_1 e_1 e_2 + e_1 e_2 e_1 + e_2 e_1 e_1`
   (support `{(0,0,1),(0,1,0),(1,0,0)}`, an antichain; flattening ranks
   `(2,2,2)`; reduced marginals have eigenvalues `1/3,2/3`, not flat).
   - `R~(W)=2` exactly. Exact polynomial identity: for every
     `(i_1,i_2,i_3) in {0,1}^3` the coefficient is `eps^{i_1+i_2+i_3}`;
     subtracting `e_1^{x3}` gives zero constant term and
     `((e_1+eps e_2)^{x3}-e_1^{x3})/eps = W + eps B + eps^2 e_2^{x3}`,
     verified coefficientwise. Hence `border rank(W) <= 2`, so `R~(W)<=2`;
     flattening rank 2 gives `R~(W)>=2`.
   - `Q~(W)=3*2^{-2/3}` (VZ26 Section 1, attributing Strassen 1991 Thm 6.7).
     The uniform CVZ quantum value is `2^{H_2(1/3)} = 3*2^{-2/3}` because
     the three support marginals are binary with probabilities `p_i`,
     `max (1/3) sum_i H_2(p_i) = H_2(1/3)` by concavity/Jensen; its cube is
     `27/4`. Exact cube bounds: `(1889/1000)^3 < 27/4 < (1890/1000)^3`
     (`4*1889^3 < 27*10^9 < 4*1890^3`); vertex `theta=delta_i` gives `2`.
   - Hence the spectral values at `W` fill `[3*2^{-2/3},2]` (VZ26 interval
     theorem), and `theta -> F^theta(W)` is continuous on the connected
     simplex with the same minimum and maximum, so every spectral value at
     `W` is already attained by a CVZ quantum functional. The rational point
     `19/10` is strictly inside: `27/4 < (19/10)^3 < 8` (exact integers).
     No exotic value is possible at `W`.
3. **`M_2` interval and the `omega>2` reduction.** All cuts of `M_2` are
   flat of rank 4, so every single-bipartition/laminar quantum value is 4
   (and `Delta_4=<4>_3` has value 4 for every spectral point). By VZ26 /
   Strassen 1988 Corollaries 6.7-6.8 the spectral values at `M_2` fill
   `[Q~(M_2),R~(M_2)]=[4,2^omega]` (`Q~(MM_2)=4`, `R~(MM_2)=2^omega`).
   Therefore a spectral value different from 4 — equivalently a separator
   from `Delta_4` — exists iff `2^omega>4`, i.e. iff `omega>2`.
4. **Theorem 6 (ALP higher-mode tensor `T_{p,q}`, external, nonconstructive).**
   `T_{p,q} = <p>_{1,3} (+) <q>_{1,4} (+) <p>_{2,4} (+) <q>_{2,3}`.
   ALP26 Corollary 1.8/Theorem 3.9 characterises `ACR_{1,2}` as a
   minimisation of spectral points; Proposition 3.21 gives
   `ACR_{1,2}(T_{p,q}) = min_{rho in [0,1]} 2(p^rho + q^{1-rho})`;
   Lemma 3.19 gives the quantum-class minimum `2(sqrt(p)+sqrt(q))` when
   `min(p,q) > 2(sqrt(p)+sqrt(q))`; Theorem 3.22/Proposition 1.9 concludes
   that a spectral point `phi in Z\Q` outside all grouped quantum
   functionals exists.
   **Smaller exact witness `(p,q)=(36,25)`.** `min(p,q)=25 > 22 =
   2(6+5)`. At `rho=23/50`, `36^{23/50}=6^{23/25}` and
   `25^{27/50}=5^{27/25}`; exact big-integer comparisons give
   `(519/100)^25 < 6^23 < (520/100)^25` and
   `(568/100)^25 < 5^27 < (569/100)^25`, so both roots are bounded above
   by `5.20` and `5.69`; their sum is `< 10.89 < 11`, hence
   `2(36^{23/50}+25^{27/50}) < 22`. Therefore
   `ACR_{1,2}(T_{36,25}) < 22 = min_{quantum class}`. Exact profile:
   dims `(63,63,63,63)`, support 122, ranks on masks
   `[1,3,5,7,9,11,13]` are `[63,122,52,63,74,63,63]`, flat only at mask 3
   (`1/122`), balanced false. The committed `p=3^12,q=2^12` witness gives
   `674<1586` at `rho=1/3`. **Limitations:** the separating `phi` is
   nonconstructive (external unrefereed FOCS 2026 theorem); this is a
   single-tensor comparison of minima, not a matched-B pair separation; no
   explicit value of `phi` on any matched-B pair is obtained.

---

## 7. Theorem 7 — declared-pair evaluation

Six pairs are rebuilt independently (`results.json: tensor_catalog,
pair_evaluations`). All pairs have matched complete labelled profiles
(flatness, rank, zeros, dimension on each canonical cut) and balanced
singleton marginals.

| pair | `k` | dims A/B | canonical ranks | flat cuts | balanced | notes / exact values |
|---|---|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `4^3 / 4^3` | `[4,4,4]` | all | yes | `phi(Delta_4)=4`; `phi(M_2) in [4,2^omega]`; laminar/quantum value 4; separator iff `omega>2` |
| `OA_plus / OA_minus` | 4 | `4^4 / 4^4` | `[4,16,16,4,16,4,4]` | all, maximal | yes | `R~=16` (support 16, max rank 16); `Q~<=4`; singleton-uniform spectral exponent 2; non-laminar uniform lower-quantum exponent `20/7` (not spectral); non-LU (isospectral lane invariant 256 vs 208) |
| `D4 / Q8` | 4 | `8^4 / 8^4` | `[8,8,20,8,8,8,8]` | mask 5 non-flat | yes | all spectral points equal by exact LU (Theorem 8); own rank bounds `[20,512]` |
| `T1_m1 / T2_m1` | 4 | `(8,4,4,2)` | `[8,8,8,2,4,4,4]` | all | yes | `R(T2)=8=R~(T2)` exact; `R(T1)` bounds `[8,16]` (committed refinement `[9,14]`); `R~(T1) in [8,2^{omega+1}]`; singleton-uniform spectral exponent 2; non-laminar uniform lower-quantum exponent `16/7`; `omega=2` implies blindness |
| `T1_m2 / T2_m2` | 5 | `(16,4,4,2,2)` | `[16,16,16,4,8,8,8,2,8,8,8,2,4,4,4]` | all | yes | `R(T2)=16=R~(T2)`; `R(T1)` bounds `[16,32]` (committed `[17,28]`); `R~(T1) in [16,2^{omega+2}]`; lower-quantum uniform exponent `8/3` |
| `Twisted_Z2xZ2` | 4 | `4^4 / 4^4` | `[4,4,16,4,16,4,4]` | all | yes | `T_0` trivial cocycle, `T_1` nondegenerate alternating cocycle; rank 16 exact both (`R~=16` both); `Q~ in [1,4]`; singleton-uniform spectral exponent 2; non-laminar uniform lower-quantum exponent `18/7`; all cut-rank and QG4 values equal; no spectral separator known |

**Important label.** For `k=4`, the uniform-all-cuts exponent (`20/7`,
`16/7`, `8/3`, `18/7`) and the uniform-over-crossing-pairs exponent are
values of the flat lower quantum functional (equal to
`sum_b theta_b log_2 r_b`), and for non-laminar `theta` this functional is
**not** a universal spectral point (BCFLN26 Theorem 3.14). What is certified
as equal spectral-point values on each pair: every cut-rank point `r_b`,
every single-bipartition quantum functional, every laminar distribution value
`prod_b r_b^{theta_b}`, all QG4 points (Wave-3 no-go plus these certificates),
and the LU equality for D4/Q8.

**No separation.** No spectral point constructed in this lane, nor any
point in QG4 or in the rank-only class, separates any of the six pairs.

---

## 8. Theorem 8 — D4/Q8 exact local-unitary re-certification

The D4 and Q8 four-party group tensors (`sum_{abcd=e} |a,b,c,d>`, 512 unit
entries) have verified group axioms and identical complete labelled profiles
(ranks 8 on six bipartitions flat `1/8`; rank 20 and non-flat on `AC|BD`).
Over `Q(sqrt(2),i)` the Fourier unitaries `U_D4`, `U_Q8` and
`U = U_Q8^dagger U_D4` are unitary, and `(U (x) U (x) U (x) U) T_D4 = T_Q8`
on all 512 entries. Since local unitary maps are mutual restrictions, every
universal spectral point satisfies `phi(T_D4)=phi(T_Q8)`. This independently
reproduces a committed Wave-3 result (R17SPEC2-06) and is not a new
separation.

---

## 9. Theorem 9 — extension, collapse and interval criteria

1. **Sub-semiring criterion.** For tensors `T,S` of arity `k`, a universal
   spectral point separates `T` and `S` iff some unital sub-semiring
   `A <= T^k` containing `T,S` carries a spectral point `phi_A` with
   `phi_A(T) != phi_A(S)` (extension: STR88 Proposition 3.3; WZ Theorem
   4.16; BCFLN26 Proposition 4.3; restriction direction trivial). In
   particular, if a specified spectral point on `A` is equal on `T,S`, every
   universal extension is blind on the pair. For a matched all-cuts-flat pair
   `T,S`, every monomial `T^{x a} (x) S^{x b}` has profile `r_b^{a+b}`
   independent of the split, so the generated sub-semiring has profile-swap
   symmetry and every rank-only point on it agrees.
2. **Tensor-power collapse.** If `T^{x m} <= S^{x m}` and
   `S^{x m} <= T^{x m}` for some `m>=1`, then every spectral point satisfies
   `phi(T)^m=phi(S)^m` and hence `phi(T)=phi(S)` (multiplicativity and
   restriction monotonicity). Applies to D4/Q8 at `m=1`. For the twisted
   pair at `m=2`, `rank(T_0^{x2})=rank(T_1^{x2})=256` (support `16^2=256`,
   crossing cut rank `16^2=256` by verified cut-rank multiplicativity), so
   equal rank gives no obstruction to square LU-equivalence.  The alternating
   twisted Z2xZ2 pair is LU-equivalent to trivial by Wave-4 R17FOUR2-02;
   Pauli cocycle is a distinct non-LU class (R17FOUR2-04..06); exotic
   separability of non-LU pairs remains open.
3. **Real-vs-complex collapse.** `R`-tensors form a unital sub-semiring of
   `C`-tensors, so by the extension theorem every real spectral point
   extends to a complex spectral point; restricting a complex point to real
   tensors gives a real point. Hence for real (in particular rational)
   tensors, the set of values of real and complex spectral points coincides.
   All declared tensors are rational, so real-vs-complex cannot separate any
   declared pair.
4. **Interval-value family (existence schema).** For any complex tensor `T`
   and any `x in [Q~(T),R~(T)]` there exists a universal spectral point
   `phi` with `phi(T)=x` (VZ26 main theorem: values at a fixed tensor form
   the closed interval `[Q~,R~]`). This is nonconstructive (extension step)
   and no claim is made that `phi` lies outside QG4. Exact instances:
   `W` with `x=19/10`; `M_2` with any `x in (4,2^omega]` iff `omega>2`;
   `U_2^4` with `x=2`; `Delta_4` with `x=4`.

---

## 10. Theorem 10 — no-go closure, conditional reductions, open limits

**Blind classes.** On all six declared pairs:

- every point of QG4 (Wave-3 R17SPEC2-09 plus this lane's exact evaluations);
- every rank-only spectral point (Theorem 2: only cut-rank points);
- every real spectral point (same values as complex points on rational
  tensors);
- every tensor-power-collapsed point (D4/Q8 by exact LU; twisted squares
  equal rank only, LU open).

**Conditional reductions (all open facts preserved).**

- `(Delta_4, M_2)`: a universal spectral point separates iff `omega>2`
  (two-sided; exact interval `[4,2^omega]` vs `4`).
- `(T1_m, T2_m)`: if `omega=2`, every universal spectral point gives equal
  values for all `m` (committed R17BALADV Theorem 3 and exact intervals);
  a separator exists only if `omega>2` (one-way; `omega>2` does not
  automatically produce an `n`-party separator).
- `(Y_3, U_3)`: separator iff `R~(U_3)>3`; `omega>2` is sufficient
  (Alman-Li Theorem 1.2); converse open.
- Twisted `Z2 x Z2` pair: `R~(T_0)=R~(T_1)=16`, `Q~ in [1,4]`, all QG4
  points equal; spectral separability open.
- `OA/AME(4,4)`: `R~=16`, `Q~<=4`, all QG4 points equal; spectral
  separability open.

**Open ledger.**

1. `omega>2` (equivalently a separator of `Delta_4` and `M_2`).
2. `R~(U_3)>3` (equivalently a separator of `Y_3` and `U_3`).
3. Existence of any explicit universal spectral point outside the classes
   studied here.
4. Whether the twisted `Z2 x Z2` pair (alternating pair is LU-uniform; Pauli
   cocycle non-LU) or the OA/AME phase pair admits any
   spectral separator; whether `T1_m,T2_m` admit one when `omega>2`.
5. Explicit construction of the nonconstructive ALP `phi in Z\Q` and its
   value on any matched-B pair; ALP edge functionals over positive
   characteristic (ALP26 Theorem 1.1/Corollary 8.7) are explicit but
   outside our characteristic-zero pairs.
6. Explicit monotonicity witness for `S(A)=sum of block degrees`.
7. Complete classification of universal spectral points on 4-tensors.
8. Source geometric price `P_E` separation remains open (Round-16/17
   sources).

**Honest negative findings.** No unconditional universal spectral point
separating any declared balanced matched-B pair is constructed. No
real-vs-complex or same-arity shift/power gain exists. Pointwise algebraic
operations and the natural algebra functionals fail at least one axiom. The
ALP higher-mode separation is a single-tensor minimisation-set statement
relying on an unrefereed FOCS 2026 preprint, not a matched-B pair separator.

**Finite caps.** 6 pairs; 11 catalogue tensors; 14 `k=4` rank-only profiles;
constraint ranks 3 and 21; `T_{p,q}` witnesses `(36,25)` and `(3^12,2^12)`;
D4/Q8 unitary entries 512. All bounded computations certify finite
algebra/orderings only.

---

## 11. Sources with exact versions, URLs, theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018); J.
   Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996.
   <https://arxiv.org/abs/1709.07851>. Used: Section 1.1 spectral-point
   axioms; Example 1.4 (gauge points, quoting Strassen 1988 Eq. 3.10);
   Theorem 1.1 spectral theorem; Proposition 1.6 (`Q~=min`, `R~=max`);
   Lemma 3.2; Definition 3.14; Theorem 3.24; Theorem 3.30 (`E^theta=E_theta`
   for singleton `theta`); Corollary 3.31 (singleton universal spectral
   point); Theorem 3.35; Theorem 5.3/Corollary 5.7 (asymptotic slice rank
   as minimum of singleton quantum functionals).
2. **N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026). <https://arxiv.org/abs/2604.18283>. Used: intro
   (single-bipartition upper quantum functional equals flattening rank;
   flattening rank is a universal spectral point for every subset `S`);
   Theorem 3.1; Theorem 3.14 (lower quantum functionals not spectral
   outside singleton regime); Definition 4.1 (`T_lq`); Proposition 4.2;
   Proposition 4.3 (Strassen/WZ extension); Remark 4.5; Theorem 4.6;
   Proposition 4.12; Claim D.3; Remark D.4; footnote 6.
3. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026.
   <https://arxiv.org/abs/2604.01386>. Used: Theorem 1.1/Corollary 8.7
   (edge upper support functionals universal over every field); Theorem
   1.2/Corollary 8.8 (HN formula); Proposition 1.9/Theorem 3.22
   (higher-mode spectral point outside grouped quantum functionals);
   Corollary 1.8/Theorem 3.9 (`ACR` is a minimisation of spectral points);
   Lemmas 3.17-3.21; Proposition 3.21
   (`ACR(T_{p,q})=min_rho 2(p^rho+q^{1-rho})`); Lemma 3.19 (quantum-class
   minimum `2(sqrt p+sqrt q)` under `min(p,q)>2(sqrt p+sqrt q)`); Theorem
   8.11.
4. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026).
   <https://arxiv.org/abs/2611.34664>. Used: main theorem (path-connectedness
   and contractibility; values at a fixed complex tensor form the closed
   interval `[Q~(T),R~(T)]`); Section 1 facts `Q~(MM_2)=4`,
   `R~(MM_2)=2^omega`, asymptotic rank/subrank not multiplicative, W
   asymptotic subrank `3*2^{-2/3}` (attributed to Strassen 1991 Theorem 6.7).
5. **K. Sakabe, M. L. Dogan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026),
   FOCS 2026. <https://arxiv.org/abs/2601.21553>. Used: Theorem 1.1 (also cited as I.1 in earlier notes)
   (`F_theta(t)=zeta^theta(t)` for every complex tensor and every `theta`);
   Corollary I.2; Theorem I.3 minimax formula.
6. **J. Alman, B. Li**, *Asymptotic Rank Speedup Theorems, Revisited*,
   arXiv:2605.21738v2 (23 Sep 2026), CCC 2026.
   <https://arxiv.org/abs/2605.21738>. Used: Theorem 1.2
   (`R~(cw_2)=3 => omega=2`); Theorem 1.3 (`R~(cw_2)<3.931`); context for
   open `omega` bounds.
7. **M. Van Den Berg et al.**, moment-polytope preprint,
   arXiv:2503.22633v1 (28 Mar 2025). <https://arxiv.org/abs/2503.22633>.
   Context only; no lane theorem relies on it.
8. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102-152, <https://doi.org/10.1515/crll.1988.384.102>:
   Proposition 3.3 (extension of spectral points from a sub-semiring, as
   cited in BCFLN Proposition 4.3 and WZ Theorem 4.16); Eq. 3.10 (gauge
   points); Corollaries 6.6-6.8 (intervals, as cited in VZ26).
9. **V. Strassen**, *Degeneration and complexity of bilinear maps*, J.
   Reine Angew. Math. 443 (1993) 127-152, Theorem 6.7 (W subrank), cited via
   VZ26.
10. **V. Strassen** 1969 (Numer. Math. 13, 354-356), **S. Winograd** 1971
    (Linear Algebra Appl. 4, 381-388), **Y. Shitov** 2019 (Acta Math. 223,
    1-12): `R(MM_2)=7` upper/lower and non-additivity of tensor rank. The
    seven-term decomposition itself is re-verified exactly in this lane.
11. **A. Wigderson, J. Zuiddam**, *Asymptotic spectra: theory, applications
    and extensions*, Theorem 4.16 (extension; cited in BCFLN Proposition
    4.3).
12. **Houlberg caution.** Houlberg, Zenodo DOI 10.5281/zenodo.25205987,
    v1.1.0 (14 Dec 2026) is an AI-authored, unrefereed packet; no claim in
    this lane relies on it.

**Novelty comparison (no priority overclaim).** The gauge points, singleton
quantum functionals, support/edge functionals, `T_{p,q}` and its
minimisation-set separation are published or external. This lane adds:
exact rank-only classification for `k=3,4`; exact refutations of pointwise
operations and algebra functionals; a smaller ALP `T_{p,q}` witness
`(36,25)` with exact big-integer interval certificate; the exact W interval
and degeneration certificate; the twisted-pair evaluation and exact
asymptotic rank 16; and the collapse/criterion package.

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round17_spectral_exotic.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 of the results and all
owned source files. `tests/test_round17_spectral_exotic.py` checks:
schema/prefix/owner/round; claim ledger (9 columns, allowed statuses,
owner/round, id set); no float/RNG/clock/sibling import; absence of Fraction
leakage into JSON; manifest hashes match committed files; deterministic
rebuild equals committed JSON; and independent recomputation of the
catalogue profiles, gauge axiom certificates, rank-only constraint ranks,
pointwise-operation certificates, algebra-functional tensor identities,
W degeneration and rational bounds, ALP big-integer interval comparisons,
pair evaluations, D4/Q8 exact unitary, and collapse checks. Bounded exact
computations are certificates only and never promote a finite check to an
asymptotic theorem.
