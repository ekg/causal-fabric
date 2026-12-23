# Round-16 lane B4 `separations` — provable separations and constructive exact algorithms

Owner: `round16-separations` (Stage B, lane B4). Owned paths:
`experiments/round16_separations/`, `tests/test_round16_separations.py`.
Command: `python3 -m experiments.round16_separations.run_all`. Test command:
`python3 -m pytest -q tests/test_round16_separations.py`.

All results below are exact (`int`, `fractions.Fraction`, exact rational planar
geometry). There is **no floating point, no randomness, no wall clock, and no
sibling-lane import**. Source statements (Euclidean Theorem 1.1/5.3, the
ordinary-sum price bound, and the tripod contact value `D(1,1,1)=8/3`) are
cited from the Stage-A reconstructions and are never silently promoted to
independent theorems. In particular every `9/4` or tripod-contact statement is
conditional; `omega_F` is kept symbolic.

Status labels: **proved**, **independently reproduced**, **numerically
supported** (unused here), **conjectural**, **refuted**.

---

## 1. Target baselines: exact definitions, fields, hypotheses, caps

The lane compares a geometric/spectral price against declared baselines. The
machine-readable table is `results.json["baseline_definitions"]`.

| baseline | field / object | definition | role / caveat |
|---|---|---|---|
| exact rank `R(T)` | amplitudes over declared field / algebraic closure | min number of rank-1 product terms | not equal to border/asymptotic rank; expensive/unknown in general |
| border rank `\underline R(T)` | Zariski closure over algebraic closure | min `r` with `T` in closure of rank `<= r` | not exact rank |
| asymptotic rank `R_asy(T)` | declared field | `lim_t R(T^{⊗t})^{1/t}` | `omega_F` parametric; no numerical `9/4` used |
| flattening rank `r_T(U)` | `Q`/`C` linear algebra on amplitudes | rank of matrix across party bipartition `U\|U^c` | exact `Fraction` Gaussian elimination here |
| cut log-rank `lambda_T(U)` | real | `log2 r_T(U)` | for shared-label products `lambda = sum_nu log2(d_nu) 1[I_nu crosses U]` |
| normalized cut spectrum / entropy | real | normalized squared singular values of flattening; von Neumann entropy | local entropy equals `log2` local rank only when spectrum is flat |
| matroid connectivity | GF(2) support code `C` | `lambda_M(U)=dim proj_U C + dim proj_V C - k` | equals `log2` flattening rank of the equal-superposition support tensor; GF(2) support is never conflated with Q/C amplitudes |
| treewidth / branchwidth / cutwidth | integer graph/hypergraph parameter | standard contraction/decomposition widths of the dependency network | runtime/contraction baselines; not automatically comparable to static prices |
| quantum / support functionals | spectral points over `C` (Strassen/CVZ) | monotone, multiplicative, direct-sum additive | no explicit general computation used here |
| Euclidean price `H_E` | any field (source Thm 1.1), finite-dim. Euclidean `R^D` | wire cost distance; shared label `Delta_I(d)` cost `W(I) log2 d`; additive under tensor products, monotone under restriction | conditional on source Theorem 1.1/5.3; static conversion obstruction, not a causal protocol |
| tripod price `H_T` | unit-arm metric tripod, conditional | pair rate `p=2`, triple rate `c=8/3` on EPR/GHZ normal forms | conditional on unverified preprint contact `D(1,1,1)=8/3` |

Exact caps (`results.json["parameters"]["caps"]`): cut-matrix `n <= 6`; rank
scan `d <= 8`; upper-bound-certificate inequality threshold scan `d <= 64`; Gram scan `d <= 6`; normal-form count
grid `e,g <= 3`; power samples `(2,2),(2,3),(3,2),(4,2)`; tripod family
`t <= 16`. Bounded checks support the proofs and never establish an
asymptotic/all-n statement.

---

## 2. Cut-collapse theorem for products of shared labels (`proved`, conditional on Euclidean Thm 1.1)

### 2.1 Statement

Let `S` be a finite set of sites placed in Euclidean space (plane for the exact
certificates) and let `Y = tensor_nu Delta_{I_nu}(d_nu)` be any product of
shared labels (`I_nu` a subset of sites, `d_nu >= 1` an integer dimension).
Define the party-cut flattening rank profile
`lambda_Y(U) = log2 rank(flattening U | S\U)` for every nontrivial unordered
cut `U`. Then there exist nonnegative real numbers `a_U(S) >= 0`, depending
only on the site geometry and **independent of `Y`**, such that

```
H_E(Y) = sum_U a_U(S) * lambda_Y(U).
```

Equivalently, the Euclidean price of every product of shared labels is a
positive linear functional of the full party-cut flattening-rank profile. In
particular, on the shared-label class the Euclidean price is *algebraically
determined by the cut-rank baseline*; it is not an independent predictor.

### 2.2 Proof

1. **One-dimensional projection formula.** For a unit direction `u`, project
   the sites to real numbers `x_i(u) = <u,p_i>` and order them
   `x_{pi_1} <= ... <= x_{pi_n}`. For any subset `I`,
   `width_u(I) = max_{i in I} x_i - min_{i in I} x_i`
   `= sum_{k=1}^{n-1} (x_{pi_{k+1}} - x_{pi_k}) * 1[I crosses U_k(u)]`,
   where `U_k(u)` is the prefix of the `k` smallest projected sites and the
   indicator is exactly the cut indicator of `U_k(u)` on `I`.
2. **Cauchy formula in the plane.** `W(I) = (1/2) int_0^pi width_{theta}(I) d theta`
   equals half the perimeter of `conv(I)` (source Euclidean paper; verified
   exactly on rational polygons in Stage-A lane A3). Integrating step 1 gives
   `W(I) = sum_U a_U(S) 1[I crosses U]` with
   `a_U(S) >= 0` the integrated total gap coefficient of cut `U`. Only
   linearly separable cuts (prefix sets of some projection) can receive
   positive `a_U`; in the plane there are `O(n^2)` such cuts.
   In higher dimension the identical 1D projection formula integrated over
   directions gives the same nonnegative cut decomposition of the normalized
   mean width, so the collapse is dimension-independent.
3. **Price of shared-label products.** By source Euclidean Theorem 1.1 (and
   additivity under grouped tensor products),
   `H_E(Y) = sum_nu W(I_nu) log2 d_nu`. By definition of
   `lambda_Y(U)` and factorization of the flattening matrix across tensor
   factors, a shared label `Delta_{I_nu}(d_nu)` has flattening rank `d_nu`
   across `U` if `I_nu` crosses `U`, and rank `1` otherwise. Hence
   `lambda_Y(U) = sum_nu log2(d_nu) 1[I_nu crosses U]`.
4. Substituting step 2 into step 3 and exchanging finite sums yields the
   identity. `square`

**Prior attribution (honest).** The geometric ingredient — mean-width
diversity is L1-embeddable / is an integral of cut metrics — is prior
diversity theory (Bryant–Tupper 2014 Example 10 and Proposition 7, audited in
`sources/round16_findings.md` F3). The consequence for tensor Euclidean prices
of arbitrary products of shared labels, the explicit cut-coefficient
certificates, and the sharp contrast with general tensors below are the
lane's contribution. Stage-A lane A3 proved the blind-direction criterion for
the three-party normal form (`experiments/round16_euclidean_chart/notes.md`
claims 05/06/13); this theorem extends the collapse to every site count `n`,
every hypergraph (including the full-set shared label) and every multiplicity.
The `Y_d/U_d` cut-rank equality and the upper-bound-certificate inequality threshold `d=25` were first recorded
as a finite scan in Stage-A lane A4 claim C07; this lane adds the all-`d`
flattening-rank proof, the Gram/entropy correction, the monotonicity proof,
the `(d,t)` tensor-power family, the exact-rank scope, and the explicit
no-go interpretation against rank/cut-rank/matroid baselines.

### 2.3 Exact certificates (`results.json["cut_span_collapse"]`)

The hyperedge set includes **all** shared-label supports `2 <= |I| <= n`,
including the full set `I=S` (which crosses every nontrivial cut and costs
`W(S) log2 d`); omitting `I=S` would drop a valid shared-label generator. For
rational-distance configurations we solved `M^T a = W` exactly over `Q` (`M`
is the cut-incidence matrix: `M[u][e]=1` iff hyperedge `e` crosses cut `u`),
obtained nonnegative solutions on all four certified configurations, and
verified the identity on **2209** exact weighted products with **0 mismatches**:

| configuration | `n` | edges `E` | cuts `C` | rank `M` | exact solution | profile-price checks |
|---|---:|---:|---:|---:|---|---:|
| 3-4-5 right triangle | 3 | 4 | 3 | 3 | nonnegative integer `[1,3,2]`, sum `6=W(S)` | 16 |
| 3x4 rectangle (sides 3,4, diagonals 5) | 4 | 11 | 7 | 7 | nonnegative integer `[1,2,0,1,1,1,1]`, sum `7=W(S)` | 2048 |
| 3x4 rectangle + center (`5/2` radii) | 5 | 26 | 15 | 15 | nonnegative rational, 8 nonzeros | 57 |
| collinear `0,1,2,3,4,5` | 6 | 57 | 31 | 31 | unit-gap prefix weights (sum `5=W(S)`) | 88 |

In all four configurations `rank(M)=C`, so `M^T` is injective and the
coefficient vector is **unique**. For the 3x4 rectangle the unique solution is
the **separable-support** decomposition `a_U = [1,2,0,1,1,1,1]` on the seven
unordered cuts (ordered `{0},{01},{02},{012},{03},{013},{023}`): the zero
coefficient is exactly the non-separable alternating pair cut
`{0,2}|{1,3}`. This agrees with the angular-integral construction, whose
support lies only on linearly separable cuts. (For general `n` we do not claim
`rank(M)=C` or uniqueness; existence of a nonnegative separable-supported
solution is always given by the angular integral.)

For collinear `0,...,n-1`, `W(I)=max(I)-min(I)` and the exact decomposition
`W(I) = sum_{k=0}^{n-2} 1[I crosses {0,...,k}]` (all gaps 1) is verified for
`n=6`. It is the unit-gap specialization of step 2.

---

## 3. Family separation 1: `diag_d` versus `W_d` (`proved`, conditional on Euclidean Thm 1.1 and the ordinary-sum bound)

### 3.1 The family and exact cut rank equality for all `d >= 2`

For every integer `d >= 2`, on three parties of local dimension `d`:

```
Y_d = diag_d = sum_{j=0}^{d-1} |j,j,j>,
U_d = sum_{j=1}^{d-1} (|0,j,j> + |j,0,j> + |j,j,0>).
```

`U_d` is a generalized W-type tensor: a sum of three fixed-vector wires of
dimension `d-1` (each wire joins a pair of parties; the third party holds the
fixed vector `e_0`). It is not a product of shared labels.

**Flattening ranks (`proved` for all `d`, exact checked `d=2..8`).** Across any
party bipartition, `Y_d` has `d` rows with pairwise disjoint nonempty supports,
so rank `d`. In `U_d` across cut `A|BC`, row `a=0` is supported on
`{(j,j): 1<=j<d}` and row `a=j` on `{(0,j),(j,0)}`; all `d` supports are
nonempty and pairwise disjoint, so rank `d`; by party symmetry the other two
cuts also have rank `d`. Therefore

```
r_{Y_d}(U) = r_{U_d}(U) = d      for every party bipartition U,
lambda_{Y_d}(U) = lambda_{U_d}(U) = log2 d,
local log2 ranks = (log2 d, log2 d, log2 d).
```

Thus all flattening ranks, cut log-ranks, matroid-connectivity values at the
party level, and local rank/entropy baselines coincide.

**Full spectra/entropy do NOT coincide for `d != 3` (`proved`).** The party-A
Gram matrices are `I_d` for `Y_d` and `diag(d-1, 2, ..., 2)` for `U_d` (rows
orthogonal, norms squared `d-1` and `2`). Normalized squared bipartite
spectra (summing to 1) are `(1/d, ..., 1/d)` for `Y_d` versus
`(1/3, 2/(3(d-1)), ..., 2/(3(d-1)))` for `U_d`; they coincide **only at
`d=3`** (both uniform `(1/3,1/3,1/3)`). Entropy here is the base-2 von
Neumann entropy of the normalized squared spectrum, which equals
`log2` flattening rank **only** when the spectrum is flat (uniform maximizes
entropy at fixed dimension). Thus `H(Y_d) = log2 d` and
`H(U_d) = log2 3 - 2/3 + (2/3) log2(d-1)`, so the exact difference is
`H(Y_d) - H(U_d) = (1/3) log2(4 d^3 / (27(d-1)^2))`, whose sign is the sign
of `4 d^3 - 27(d-1)^2 = (d-3)^2 (4d-3)` (exact identity). Therefore
`H(Y_d) > H(U_d)` for every integer `d >= 2` **except equality at `d=3`**.
In particular at `d=2`, `U_2` has normalized squared spectrum `(1/3, 2/3)`
and `H(U_2) = log2 3 - 2/3 ~ 0.918295834` bits, strictly **less** than
`1 = H(Y_2)` (`27 < 32`, exact); for large `d`, `U_d` still has smaller
entropy by about `(1/3) log2 d - (log2 3 - 2/3)`. (Correction: the original
Round-16 text wrongly said `U_2` has larger entropy; the exact formulas and
the `d=2` direction are now recorded in `results.json` under
`w_family_separation.entropy_spectra_correction`.)
This separation is therefore against **flattening-rank / cut-rank /
matroid-connectivity** methods, **not** against full cut spectra or von
Neumann entropy. We state that limitation explicitly rather than claiming
entropy blindness.

**Exact rank scope.** `R(Y_d)=d` exactly (rank-`d` decomposition and flattening
lower bound). For `U_d`, `d <= R(U_d) <= 3(d-1)` (flattening lower bound and
explicit `3(d-1)` rank-1 terms). Exact tensor rank is a strictly stronger
baseline; we do not claim it coincides. At `d=2`, `U_2` is the three-qubit W
tensor (known rank 3, cited; not reproved here), so exact rank already
separates the smallest member.

### 3.2 Euclidean price separation (`proved` conditional)

Place the three parties at the vertices of the unit equilateral triangle
(side `1`, so `W({A,B,C}) = 3/2`, pair distances `1`). Then:

- `H_E(Y_d) = W({A,B,C}) log2 d = (3/2) log2 d`.
- `U_d` is the sum of the three fixed-vector wires `T_{BC}, T_{AC}, T_{AB}`,
  each of Euclidean price `1 * log2(d-1)`. The source ordinary-sum price bound
  `H(sum_i T_i) <= W log2 sum_i 2^{H(T_i)/W}` gives
  `H_E(U_d) <= (3/2) log2 3 + log2(d-1) = (1/2) log2(27(d-1)^2)`.
- Hence `H_E(Y_d) > H_E(U_d)` is proved whenever

```
(3/2) log2 d > (1/2) log2(27(d-1)^2)   <=>   d^3 > 27(d-1)^2.
```

`g(d) = d^3 - 27(d-1)^2` satisfies `g(25) = 73 > 0` and
`g(d+1) - g(d) = 3d^2 - 51d + 28 > 0` for all `d >= 17` (positive root
`~16.43`), so this comparison between the exact `H_E(Y_d)` and the ordinary-sum
wire upper bound for `H_E(U_d)` is strict for **every `d >= 25`** and fails
for every `2 <= d <= 24`; the exact inequality threshold is **`d=25`**.
Exact scan over `d=2..64` and exact integer ratio `d^3 / (27(d-1)^2)` are
recorded. **Qualification (d=25 correction):** `d^3 > 27(d-1)^2` is only the
sufficient wire-upper-bound certificate inequality, **not** the actual
tensor-price separation threshold. The true `H_E(U_d)` may be strictly below
the wire upper bound, so separation for `d < 25` is not excluded; the actual
price threshold remains **open for `2 <= d <= 24`** (including `d=3`, where
`H_E(Y_3)=(3/2)log2 3` and `1 <= H_E(U_3) <= (1/2)log2 108` are inconclusive).
As `d -> infinity`, `H_E(Y_d)/H_E(U_d) >= H_E(Y_d)/upper_bound -> 3/2` and the
relative gap `(H_E(Y_d)-upper_bound)/H_E(Y_d) -> 1/3`; the additive gap is
`(1/2) log2(d^3/(27(d-1)^2))`, which grows like `(1/2) log2 d`. Thus this is a
genuine infinite family with both an unbounded additive gap and a bounded-away
relative gap asymptotically (towards `1/3`).

**Consequence (`refuted` natural conjecture).** The conjecture "the Euclidean
spectral price of an arbitrary tensor is determined by its flattening ranks
across all party bipartitions" is refuted conditionally: for every certified
`d >= 25`, `Y_d` and `U_d` have identical flattening ranks `d` on every party
bipartition yet the source-theorem price `H_E(Y_d)` strictly exceeds the
ordinary-sum upper bound on `H_E(U_d)`, hence strictly different Euclidean
prices (conditional on the source Euclidean Theorem 1.1 and ordinary-sum
bound). Whether the actual separation threshold is smaller than 25 remains
open. Combined with the collapse theorem, this is sharp:
cut ranks determine Euclidean price on products of shared labels but not on
general tensors.

**Tensor powers `(d, t)` (`proved`).** For `Y_d^{⊗t}` and `U_d^{⊗t}` the
flattening ranks are `d^t` on every cut (Kronecker product rank
multiplicativity; exact checks `(d,t)=(2,2),(2,3),(3,2),(4,2)`). The price is
multiplicative under tensor products (spectral point), so
`H_E(Y_d^{⊗t}) - H_E(U_d^{⊗t}) >= t * (1/2) log2(d^3/(27(d-1)^2)) > 0` is certified
by the same wire upper bound whenever `d >= 25`, verified by exact integer inequalities
`(d^3)^t > (27(d-1)^2)^t` at `d=25`, `t=1,2,3`. The gap is linear in `t`; the
normalized per-copy separation is independent of the party count and of the
local dimension power.

**Where the proof stops.** The price separation compares the exact
`H_E(Y_d)` with a wire upper bound for `H_E(U_d)`; it does not determine
`H_E(U_d)` exactly (the true value could be lower), so the actual separation
threshold is open for `2 <= d <= 24` and it does not separate `d=3` (identical
full spectra and ranks), nor does it give a separator with identical
spectra/entropies for `d >= 25`. At `d=3` both ranks and full normalized
spectra coincide, so spectral/entropy baselines are blind there; whether
Euclidean price also coincides at `d=3` is open because the ordinary-sum bound
is vacuous there.

---

## 4. Family separation 2: EPR/GHZ normal forms, cut-determination, and the conditional tripod escape

### 4.1 Exact normal-form Gram formula (`proved`)

For counts `(e_AB, e_BC, e_CA; g)` of binary pair/triple shared labels
(`s_A = e_AB+e_CA+g`, cyclic; total labels `m = e_AB+e_BC+e_CA+g`), the
unnormalized tensor `T` has party-A Gram matrix
`Gram_A = 2^{e_BC} * I_{2^{s_A}}` (labels not touching A are free bits), and
cyclic permutations. Hence the normalized squared spectrum is flat
`1/2^{s_A}` on rank `2^{s_A}`, so the full party-cut spectrum and entropy
depend only on `s_A`. Verified exactly on 8 tensor samples with local dim up to
`2^5` (including `(1,2,2,1)`), all scalar-identity checks pass
(`results.json["normal_form_tripod"]`).

### 4.2 Linear normal-form price dichotomy (`proved`)

Any monotone additive price on tripartite EPR/GHZ normal forms with pair rate
`p` and triple rate `c` has

```
P = p(e_AB+e_BC+e_CA) + c g = (p/2)(s_A+s_B+s_C) + (c - 3p/2) g.
```

Along the null direction `(e_AB,e_BC,e_CA; g) -> (e+u, e+u, e+u; g-2u)` the
local ranks `s_i` and all party-cut spectra/entropies are invariant, the
Euclidean price changes by `u(3p-2c)`, and `P` is a function of the party-cut
ranks alone **iff `c = 3p/2`**. The Euclidean flat has `(p,c)=(2,3)` (so
`c=3p/2`, blind; `0` change); the tripod has `(p,c)=(2,8/3)` (`c != 3p/2`,
change `2u/3`). Verified algebraically for integer `p in 0..3`, several `c`
including `8/3`, and `u in -2..2` (`mismatches=0`).

### 4.3 Null-direction family (`proved` algebra; tripod existence `conjectural`)

Exact grid (`e,g in 0..3`, `u in 0..2`, 384 nonnegative cases): zero mismatches
for `s_i`, Euclidean price, and tripod delta `2u/3`. Actual tensor pairs
`Rule 90 = GHZ^{2t}` (counts `(0,0,0;2t)`) versus `Rule 102 = EPR triangle^t`
(counts `(t,t,t;0)`) at `t=1,2` have identical ranks `4^t` and identical flat
normalized spectra (`1/4^t` on every party cut), verified exactly. The
`t=1..16` table records exact Euclidean equality `6t`, tripod prices
`16t/3` vs `6t`, normalized `2t` vs `9t/4`, raw gap `2t/3`, normalized gap
`t/4`.

**Conditionality and strongest objection.** The existence of a valid spectral
point with tripod contact `D(1,1,1)=8/3` is an unverified preprint claim
produced inside the `omega_F < 9/4` contradiction (Stage-A/Stage-A4 audit).
The algebraic family separation is proved *conditional* on that price; if the
contact does not exist, only the Euclidean collapse/blindness holds, and the
tripod price adds no new invariant. On stabilizer triples any such price is
algebraically `s_A+s_B+s_C - g/3`, i.e. a function of existing counts, not an
independent predictor once `g` is known. The conditional tripod pair has
identical full party-cut spectra, entropies, ranks and Euclidean price, with a
constant `8/9` ratio on GHZ bits; it is the only family in this lane where
*all* these scalar baselines coincide while a declared geometric price
separates.

---

## 5. Constructive exact algorithms with correctness and cost (`proved`)

### 5.1 Exact Euclidean price and cut-coefficient algorithm

Input: rational-distance site coordinates `p_i` (e.g. 3-4-5 triangle, 3x4
rectangle, rectangle+center, collinear grid), hyperedge list `I_e` and integer
multiplicities `m_e`.

1. Compute `conv(I_e)` by exact monotone-chain hull; `W(I_e)` is the exact
   rational half-perimeter (distance for a segment). Cost `O(n log n)` exact
   rational operations per distinct hyperedge; total `O(E n log n)`.
2. Alternatively solve `M^T a = W` over `Q` (`C = 2^{n-1}-1` unordered cuts) by
   exact Fraction RREF. Cost `O(C^3)` exact operations; used only for small
   certified configurations. For large `n` the angular-integral proof gives
   sparse nonnegative coefficients supported on `O(n^2)` linearly separable
   cuts, avoiding exponential enumeration in principle.
3. Given `a`, evaluate `P(H) = sum_U a_U lambda_H(U)` in `O(C)` additions
   (or `O(n^2)` with sparse support), independent of the number of hyperedges.
4. Separator decision between two products `m1,m2`: exact sign of
   `sum_e (m1_e-m2_e) W(I_e)`; equals sign of
   `sum_U a_U (lambda_1(U)-lambda_2(U))`.

**Correctness.** Theorem §2 gives equality for every product; the identity is
checked on all 2048 binary products of the 3x4 rectangle and on structured
samples for the other configurations (0 mismatches). Exact pair-vs-triple
decision on the rectangle: `W({0,1}) - W({0,1,2}) = 3-6 = -3`, sign `-1`,
direct and profile paths agree.

### 5.2 Normal-form price/spectrum algorithm

Given counts `(e_AB,e_BC,e_CA,g)`, compute `s_i`, the flat normalized spectrum
`1/2^{s_i}` (rank `2^{s_i}`), Euclidean price `2 sum e + 3g` on the unit-arm
tripod leaves, tripod algebraic price `2 sum e + (8/3)g`, and the
cut-determination test `c == 3p/2` in `O(1)` rational arithmetic. Correctness
follows from §4.1–4.2 and exact checks.

### 5.3 Hardness / no-go

No polynomial-time or exact algorithm is claimed to compute the general
tensor Euclidean price `H_E(T;x) = W(S) log2 F_S(T)` because the spectral
point `F_S` for arbitrary tensors is nonconstructive in the source. What is
proved is a **no-go**: on the full shared-label class any method that knows the
full party-cut rank profile can compute the Euclidean price exactly (so no new
separator exists there), and the cut-incidence kernel already has nonzero
extra relations at `n=5` and `n=6` (§6), so cut ranks cannot reconstruct the
hypergraph decomposition there.

---

## 6. Negative results, kernel structure, and non-identifiability

### 6.1 Exact cut-incidence kernel (`proved` for `n <= 6` exact, no general-n claim)

Exact ranks of `M` (rows = unordered cuts, columns = shared-label supports of
size `2..n`, including the full set `S`):

| `n` | edges `E` | cuts `C` | rank `M` | kernel dim | triple-relation span | extra |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 4 | 3 | 3 | 1 | 1 | 0 |
| 4 | 11 | 7 | 7 | 4 | 4 | 0 |
| 5 | 26 | 15 | 15 | 11 | 10 | **1** |
| 6 | 57 | 31 | 31 | 26 | 20 | **6** |

For `n <= 4`, the kernel of the cut-incidence map is generated exactly by the
local triple relations `2*1_{abc} - (1_{ab}+1_{ac}+1_{bc})` (for `n=3` this is
the single relation `2*1_{012} - (1_{01}+1_{02}+1_{12})`). On triples these
relations are exactly the planar half-perimeter identity.

At `n=5`, one extra kernel direction appears: all ten triple indicators with
coefficient `+1`, all five 4-subset indicators with coefficient `-3`, and the
full 5-set indicator with coefficient `+6` (16 nonzeros, sum `1`). On the 5
sites of the 3x4 rectangle plus center, `W dot v = 0` exactly. At `n=6`, six
extra kernel directions appear; an explicit primitive integer vector with 21
nonzero entries (values in `-5..6`, sum `1`) is recorded. For both `n=5` and
`n=6`, positive and negative parts define two distinct weighted hypergraph
products with identical crossing counts on every cut (0 mismatches), identical
all party-cut flattening ranks, normalized flat spectra and entropies (binary
products with flat party-cut spectra), and identical Euclidean price (`W dot v = 0` exactly on the
certified geometry and for every geometry by the collapse theorem). Thus the
cut-rank profile does not determine the shared-label decomposition already at
`n=5` (and at `n=6`; adding an isolated local-dimension-1 site extends a
witness to any larger `n`), even though it determines the Euclidean price. This is a
non-identifiability/strength-of-baseline result, not a price separation.

### 6.2 Refuted / obstructed natural candidates

1. **Refuted:** "Euclidean price is determined by party-cut flattening ranks
   for every tensor" — `Y_d/U_d`, certified for `d >= 25` (§3); actual threshold
   below 25 open.
2. **Proved no-go:** "Euclidean price can separate two products of shared
   labels with identical party-cut rank profile" — impossible by collapse
   (§2); no such family exists in the whole shared-label class.
3. **Refuted:** "A linear monotone price on tripartite normal forms can be
   sensitive to `g` while remaining cut-determined" — cut-determination forces
   `c=3p/2`, cancelling `g` (§4.2).
4. **Proved limitation:** `W_d/diag_d` is *not* an entropy/spectrum-blind
   separation (`d != 3`), and exact rank is a stronger unresolved baseline
   (§3.1).
5. **Conditional obstruction preserved:** the tripod escape is conditional on
   unverified contact `D(1,1,1)=8/3`; outside the normal-form class no price is
   assigned to arbitrary nonlinear tensors from a wire picture.

---

## 7. Limitations, non-claims, and prioritized open questions

**Limitations.**
- Exact code is over `Q` amplitudes and rational-distance planar
  configurations; no floating point/quadrature is used. The general collapse
  theorem relies on the cited source Euclidean Theorem 1.1/5.3 and Cauchy
  projection formula; these remain preprint/Stage-A conditional.
- The cut-collapse theorem holds for products of shared labels; for general
  tensors the Euclidean price is via an unspecified spectral point `F_S`. The
  `W_d/U_d` separation uses only the ordinary-sum upper bound, not an exact
  value of `H_E(U_d)`.
- `W_d/U_d` separation is at the rank/log-rank/matroid-connectivity level; full
  spectra coincide at `d=3` but our certified price separation starts at `d=25`
  (actual tensor-price threshold open for `2 <= d <= 24`).
- No numeric claim about `omega_F`; no claim about arbitrary nonlinear tensors,
  causal/nearest-neighbor realization, quantum physics, or operational
  advantage over MPO/causal-state/observability baselines. The `Y_d/U_d`
  family is a Coppersmith–Winograd-type construction already flagged in
  Stage A; no generic new invariant is claimed, and the collapse theorem is
  consistent with (and essentially an instance of) prior L1 diversity theory.
- The `n=6` extra-kernel calculation is exact finite linear algebra only; no
  general-`n` kernel formula is proved here.

**Prioritized open questions / next step.**
1. **Non-conditional all-spectrum separation.** Find a family with identical
   full party-cut normalized spectra *and* entropies *and* flattening ranks
   (perhaps locally filtered `U_d` or larger tensor products) whose Euclidean
   prices provably differ, or prove that in the tripartite flat-spectrum class
   Euclidean price is also constant (which would sharpen the collapse to a
   full spectral statement).
2. **Threshold `d=3` question.** `Y_3` and `U_3` have identical ranks and flat
   spectra; determine whether `H_E(Y_3) = H_E(U_3)` or separate them by a
   sharper spectral-point bound than the ordinary-sum estimate.
3. **General-`n` cut-kernel structure.** The triple relations span the kernel
   for `n <= 4`, with codimension `1` at `n=5` and `6` at `n=6`. Determine the
   exact quotient dimension/basis for all `n` and whether all extra relations
   are generated by 4-/5-site identities of planar mean width (the collapse
   theorem says `W` is orthogonal to every one of them).
4. **Characterize cut-determined spectral points.** We showed linear
   normal-form prices are cut-determined iff `c=3p/2`, and all Euclidean/L1
   mean-width prices collapse. Which Strassen/CVZ spectral points or tripod
   real-tree prices escape, and under which computable hypotheses?
5. **Exact/border/asymptotic and quantum baselines.** Compare the
   `W_d/U_d` family against exact rank, border rank, asymptotic rank, slice
   rank and quantum functionals; determine whether any of these decides
   `H_E(U_d)` or the `d=3` question.
6. **Higher-dimensional/hypergraph geometry.** Extend exact rational
   certificates beyond planar rational-distance sets and test whether the
   `n=6` non-identifiability witness produces genuinely different intermediate
   marginal spectra at finer leg partitions (port-level gauges).

---

## 8. Reproduction

From repository root:

```bash
python3 -m experiments.round16_separations.run_all
python3 -m pytest -q tests/test_round16_separations.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic `data/results.json` (27 named checks, 0
failures at commit) and `manifest.json` with SHA-256 hashes of all owned
source files. Tests check schema, manifest hashes, deterministic re-run, and
every exact mathematical certificate. No floating point, randomness, wall
clock or sibling-lane imports are used.
