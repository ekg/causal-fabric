# Round-18 Wave-6 lane `round18_spectral_monotones2` — normalized additive restriction-monotone invariants and universal spectral points: exact obstructions and no-go theorems

Owner: `round18-spectral-monotones2` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18SM2-` · directory `experiments/round18_spectral_monotones2/` ·
tests `tests/test_round18_spectral_monotones2.py` · base commit `3aad83f`.

Commands:

```bash
python3 -m experiments.round18_spectral_monotones2.run_all
python3 -m pytest -q tests/test_round18_spectral_monotones2.py
```

This lane owns only `experiments/round18_spectral_monotones2/**` and
`tests/test_round18_spectral_monotones2.py`.  Committed sibling lanes and root
documents are read at most as hashed text/JSON/TSV for provenance; they are
never imported, executed or edited.  All central arithmetic is exact: Python
`int` and `fractions.Fraction` only.  There are **no floats, no RNG, no wall
clock, no third-party library and no sibling import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Bounded scans carry declared caps in
`data/results.json["parameters"]["caps"]` and certify finite facts only; no
bounded scan is promoted to an unbounded or asymptotic theorem.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response id: `my0yiof0y2hktw`.  `fetch_content`
response ids: `my0yioeljvyp7x` (CVZ `arXiv:1709.07851` abstract),
`my0yioarsn5qv6` (Derksen–Makam `arXiv:1606.06701` abstract),
`my0yips4bsmsme` (IQS `arXiv:1512.03531` abstract), `my0yit3wm9sjuw` (CVZ
`arXiv:1709.07851v3` HTML full text).  Exact versions, URLs, theorem/definition
labels and declared ASCII snippet SHA-256 are in
`data/results.json["checks"]["sources_and_status"]` and Section 11.  No
priority or novelty is claimed over CVZ18, DM18, IQS17, Strassen, or any
committed sibling lane.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate matching a
committed sibling value), **conditional** (explicit external theorem premiss),
**refuted**, **open**.

---

## 0. Short answer to the lane question

The lane target is: construct/prove or obstruct normalized additive
restriction-monotone (and multiplicative) invariants / universal spectral
points beyond known flattening/quantum/orbit-supremum ones, testing exact
candidates (slice `maxrank`/`ncrank`, flattening-rank polynomial/moment
functions, minimal-rank/sheaf invariants, noncommutative/ideal invariants,
support/LP functionals) on declared balanced matched-profile pairs.

**No new universal spectral point and no new multiplicative invariant is
constructed.**  What the lane proves exactly is a sharp obstruction package:

1. **SM2-1 (proved, rank-vector classification no-go).**  Any normalized,
   additive, tensor-multiplicative functional of the 3-party cut-rank vector is
   one of the three single-cut flattening ranks (class-K gauge points).  The
   proof uses the achievable vectors `(2,2,1), (2,1,2), (1,2,2)` (exact
   determinant `-5`), direct-sum/tensor-product rank-vector laws, and the
   forced coefficient equations `c_i = c_i^2`, `A A = A`, `A c_j = 0`; over
   `Q` (indeed `R`) the only normalized solutions are the three one-hot gauge
   coefficients.  Monotonicity is not used.  This strengthens the committed
   monomial rank-product additivity rigidity to arbitrary functions of the
   rank vector.
2. **Exact rank/moment candidate audit (proved).**  Six explicit candidates:
   `S1` (uniform mean rank) is normalized/monotone/additive but fails
   multiplicativity (`25/9 != 8/3`); `S2` (mean squared rank) fails
   normalization (`4 != 2`), multiplicativity (`8 != 9`) and additivity
   (`34/3 != 6`); the geometric mean `G` is normalized/monotone/multiplicative
   but fails additivity (`36 > 32` in cubes); `max_b R_b` fails
   multiplicativity (`6 != 9`) and additivity (`5 != 6`); `min_b R_b` fails
   multiplicativity (`2 != 1`) and additivity (`3 != 2`).
3. **SM2-2 scanning no-separation theorem (proved, finite cap).**  Across all
   `25` canonical 4-party partitions and all `6` canonical 3-party partitions,
   `maxrank` and `ncrank` of the slicing spaces are exactly certified and are
   **blind** on every declared balanced matched-profile pair except the
   committed pair `T_sk/S_prime` (`maxrank` `2` vs `3`; `ncrank` `3` on both).
   In particular they do not separate `T_trivial/T_pauli`, `T_trivial/T_alt`,
   `T_pauli/T_alt`, `OA_plus/OA_minus`, `Y3/U3`, or `Delta4/M2`.
4. **Multiplicativity and `dim W` audit (independently reproduced).**  On
   `W_row = span{E00,E01}` and `W_col = span{E00,E10}` (`dim W = 2`, each
   `maxrank = ncrank = 1`), `W_row (x) W_col` has `dim W = 4`,
   `maxrank = ncrank = 2` (structural active-support upper `2` plus explicit
   rank-2 element); `maxrank` and `ncrank` fail multiplicativity `1*1 -> 2`,
   while `dim W` is exact bipartition cut rank (class-K gauge point).
5. **minrank / rank-locus / sheaf refutations (refuted).**  `minrank` fails
   normalization (`minrank(D_r)=1`) and monotonicity (`Td 1 -> Tx 2`); rank-1
   locus is nonmonotone (`W_sk` has no rank-1 element, restricted `W_Ssk` has
   rank-1 elements, exact witness coefficients `(-1,-1)`); sheaf kernel
   incidence `iota` is GL-invariant and nonmonotone (`Td 0 -> Tx 2`).  `minrank`
   does exactly separate `Y3/U3` (`1` vs `2`), `Delta4/M2` (`1` vs `2`) and
   `Td/Tx` (`1` vs `2`), but cannot be a spectral point.
6. **Tensor-rank baseline (proved).**  `rank(Y3)=3` (3 terms, flattening lower
   bound `3`), `rank(U3) >= 4` (slice space dim `3`, structurally no rank-1
   element); tensor rank is restriction-monotone and normalized and separates
   `Y3/U3`, but no additivity/multiplicativity/spectral claim is made.
7. **Noncommutative/ideal candidate audit (proved).**  Exact slice-algebra
   dimensions, centre dimensions and commutator-span dimensions are computed
   for the primary schemes.  They separate several matched pairs (`dimA`
   `T_trivial 4` vs `T_pauli 16`, `Y3 3` vs `U3 9`; `centre_dim` and
   `commutator_span_dim` `Delta4 4,0` vs `M2 1,3`; `commutator` `T_sk 3` vs
   `S_prime 2`) but fail GL-invariance/monotonicity by exact invertible
   filters (`<2>_3`: `dimA 2 -> 4`, centre `2 -> 1`, commutator `0 -> 1`;
   `T_trivial`: `dimA 4 -> 16` under a `det=1` shear on party 0).
   `OA_plus/OA_minus` are blind to every tested slice-algebra invariant.
8. **SM2-4 support-only no-go (proved).**  No normalized GL-invariant function
   can depend only on the support set of a tensor.  Exact witnesses with the
   **same** full support `{0,1}^3`: the rank-one all-ones tensor (GL-equivalent
   to `<1>_3`, normalized value `1`) and `(H (x) H (x) D)<2>_3` with
   `H=[[1,1],[1,-1]]`, `D=diag(1,2)`, determinants `(-2,-2,2)` (GL-equivalent
   to `<2>_3`, normalized value `2`).  Contradiction `1 = 2`.  This rules out
   every support-only spectral point and every normalized GL-invariant
   support-only LP/combinatorial functional.
9. **Support size audit (refuted).**  Support size is normalized, additive and
   multiplicative, but not GL-invariant (`1 -> 8` under `H^{x3}`) and not
   restriction-monotone (`1 -> 2`); it separates only non-invariantly
   (`Y3/U3` `3` vs `6`, `Delta4/M2` `4` vs `8`) and is blind on
   `T_trivial/T_pauli`, `OA_plus/OA_minus`, `T_sk/S_prime`.
10. **Honest negative result.**  No universal spectral point separator and no
    new multiplicative invariant is obtained on any balanced matched-profile
    pair; no SDP/numerical blackbox is used or adopted as evidence.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["checks"]["definitions_and_caps"]`.

- Party set `[k] = {0,...,k-1}`; canonical cuts are odd masks containing party
  0 and not the full mask: `k=3 -> [1,3,5]` (`0|12`, `01|2`, `02|1`),
  `k=4 -> [1,3,5,7,9,11,13]`.  Bit `i` is party `i`.
- A `k`-tensor is `(dims, supp)` with nonzero exact amplitudes over `Q`;
  global nonzero scaling is irrelevant.  Restricted local maps are arbitrary
  linear maps (possibly singular).
- Universal spectral point axioms (CVZ18 Section 1.1, Example 1.4):
  (S1) `phi(<r>_k)=r`; (S2) `S<=T => phi(S)<=phi(T)`;
  (S3) `phi(S (x) T)=phi(S)phi(T)`; (S4) `phi(S (+) T)=phi(S)+phi(T)`.
- Flattening rank `R_A(T)` is the rank of the cut matrix across `A|A^c`;
  cut ranks add under direct sum and multiply under tensor product.  A cut is
  flat iff `r G^2 = tr(G) G` for its Gram matrix; balanced iff every singleton
  cut is flat with rank `dim V_i`.
- A slicing scheme is a partition `(row, col, fixed)` of the legs; the slice
  space `W(T)` is the `Q`-span of slice matrices in `Mat_{dr,dc}(Q)` and
  `dim W` equals the flattening rank of the bipartition `{row} u {col} | fixed`.
  Primary schemes: 3-party `((1,2),(0))` (matrix parties 1,2; slices by party
  0); 4-party `((0,1),(2,3))`.  All canonical partitions are scanned in SM2-2.
- `maxrank(W)=max{rank(M): M in W}` (DM18 Definition 1.3);
  `ncrank(W)=max_d rk(W{d})/d` via tensor blow-ups `W{d}=W (x) Mat_d(Q)`
  (DM18 Definition 1.9; `maxrank <= ncrank <= min(dr,dc)`).
  `minrank(W)=min{rank(M): 0 != M in W}`.
- Slice algebra `A(T)` is the non-unital algebra generated by `W`; `A_+(T)`
  adds `I`.  Centre dimension and commutator span dimension of `W` are exact
  `Q`-nullspace/rank dimensions.
- Support `supp(T)` is the set of nonzero index tuples; support-only means
  factorization through `supp(T)`.  Sheaf kernel incidence
  `iota(T;S subset Tbig)=dim(K_Tbig cap (K_S (x) V_{Tbig\S}^*))` where `K_A`
  is the left kernel of the flattening `V_A -> V_{A^c}`.
- Fields: `Q` for all exact certificates; `C` for cited functional/spectral
  statements.  Caps: grids `{-1,0,1}^dimW` with `dimW <= 4` (`<= 81` tuples);
  `6` canonical 3-party and `25` canonical 4-party partitions; slice algebra
  size `<= 4`, closure iterations `24`; blow-up `d=2` only; minrank grid same
  as witness grid.  Bounded exact computations certify finite facts only.

---

## 2. Theorem SM2-1 — rank-vector classification no-go (`proved`)

**Statement.**  Let `phi` be a function on nonzero 3-party tensors with values
in `R_{>=0}` that

1. depends only on the canonical flattening-rank vector
   `(R_{0|12}, R_{01|2}, R_{02|1})`,
2. is normalized: `phi(<r>_3)=r`,
3. is additive under direct sum, and
4. is multiplicative under tensor product.

Then `phi(T)` is one of the three single-cut flattening ranks (`R_{0|12}`,
`R_{01|2}`, or `R_{02|1}`), i.e. one of the three class-K gauge points.
Monotonicity is not needed.

**Proof (exact steps certified in `checks.rank_vector_classification_no_go`).**

1. Explicit integer tensors realize `u=(2,2,1)` (`|000>+|101>`),
   `v=(2,1,2)` (`|000>+|110>`), `w=(1,2,2)` (`|000>+|011>`); exact profiles
   recomputed.  The coefficient matrix has determinant `-5 != 0`, so
   `u,v,w` have full rank `3`.
2. Direct sum adds cut-rank vectors (flattening matrices become block
   diagonal); tensor product multiplies them (Kronecker rank product).  Exact
   checks: `u+v = (4,3,3)`, `u*v = (4,2,2)`.
3. Additivity extends uniquely to a `Q`-linear functional
   `L(x)=c0 x0 + c1 x1 + c2 x2` on `Q^3` (the monoid generated by achievable
   vectors has finite-index group; `L` is determined on any `Q`-basis of that
   group).
4. The three families `(r,r,1)`, `(r,1,r)`, `(1,r,r)` are achievable for all
   `r>=1` as rank-`r` bipartite matrices tensored with a fixed vector.
   Multiplicativity on `(r,r,1) x (s,s,1)` gives `A=A^2`, `A c2 = 0`,
   `c2 = c2^2` where `A=c0+c1`; the cyclic families give the analogues for
   `c0+c1` and `c1+c2`, plus `c_i=c_i^2` for every `i`.
5. Over `R` (hence `Q`), `c_i=c_i^2` gives `c_i in {0,1}`; normalization
   `c0+c1+c2=1` forces exactly one `c_i=1`; all three one-hot vectors satisfy
   the equations.  Hence `L` is a single coordinate evaluation. ∎

**Scope.**  Proved for 3-party tensors and the canonical cut-rank vector; no
extension to `k >= 4` is claimed here.  The theorem is consistent with and
sharpens committed monomial additivity rigidity (`R18SPF` NG-02) and the
rank-only spectral point classification (`R17SPEC3` Theorem 2).

---

## 3. Rank / moment candidate axiom audit (`proved`, exact witnesses)

`checks.rank_candidate_axiom_audit`.  Exact rank-vector witnesses:
`a2=(2,2,1)`, `b2=(2,1,2)`, `c2=(1,2,2)`, `x321=(3,2,2)` (`|000>+|101>+|210>`
dims `(3,2,2)`), `y232=(2,3,2)` (`|000>+|101>+|012>` dims `(2,2,3)`).

| candidate | S1 | S2 monotone | S3 multiplicative | S4 additive | exact failure witness |
|---|---|---|---|---|---|
| `R_b` single cut | yes | yes | yes | yes | class-K gauge point (`CVZ18` Ex. 1.4) |
| `S1=(1/k) sum R_b` | yes | yes | **no** | yes | `S1(a2 x b2)=8/3 != 25/9=S1(a2)S1(b2)` |
| `S2=(1/k) sum R_b^2` | **no** | yes | **no** | **no** | `S2(<2>_3)=4 != 2`; `S2(a2 x b2)=8 != 9`; `S2(a2+b2)=34/3 != 6` |
| `G=(prod R_b)^{1/k}` | yes | yes | yes | **no** | `cube(G(a2)+G(b2))=32 < 36=cube(G(a2+b2))` |
| `max_b R_b` | yes | yes | **no** | **no** | `max(x321 x y232)=6 != 9`; `max(x321+y232)=5 != 6` |
| `min_b R_b` | yes | yes | **no** | **no** | `min(a2 x c2)=2 != 1`; `min(a2+c2)=3 != 2` |

**Conclusion.**  Every tested rank/moment candidate fails at least one axiom;
only the single-cut gauge points pass all four.  Since all candidates depend
only on the cut-rank vector, SM2-1 gives the conceptual reason and covers
arbitrary functions of that vector.

---

## 4. Theorem SM2-2 — slicing `maxrank`/`ncrank` scan (`proved`, finite cap)

`checks.slicing_maxrank_ncrank_scan`.  For each declared tensor and each
canonical partition `(row,col,fixed)`, the lane computes exact `dim W`,
`maxrank` and `ncrank`, with exact certificate types:
single-matrix rank; full matrix space (`dim W = dr*dc`, exact ambient and
identity coefficients); explicit ambient witness (`maxrank = min(dr,dc)` with
witness coefficients and exact rank/determinant); common-support structural
upper plus witness; and the 3x3 skew structural upper `2` plus rank-2 witness
plus explicit `d=2` blow-up rank `6` for `ncrank=3` (DM18 Example 1.6,
independently recomputed over `Q`).  No scheme in the scan is unresolved.

**Declared profile meta (exact rank/flat profiles, balanced flags):**

| tensor | dims | profile ranks at canonical masks | all flat | balanced |
|---|---|---|---|---|
| `T_trivial, T_pauli, T_alt` | 4,4,4,4 | `[4,4,16,4,16,4,4]` | yes | yes |
| `K4` | 4,4,4,4 | `[4,4,16,4,4,4,4]` | yes | yes |
| `OA_plus, OA_minus` | 4,4,4,4 | `[4,16,16,4,16,4,4]` | yes | yes |
| `<4>_4` | 4,4,4,4 | `[4,4,4,4,4,4,4]` | yes | yes |
| `Y3, U3, T_sk, S_prime` | 3,3,3 | `[3,3,3]` | yes | yes |
| `Delta4, M2` | 4,4,4 | `[4,4,4]` | yes | yes |
| `W3` | 2,2,2 | `[2,2,2]` | **no** | **no** |
| `Td` | 2,2,2 | `[2,2,2]` | yes | yes |
| `Tx` | 2,2,2 | `[1,2,2]` | yes | **no** |
| `<2>_3` | 2,2,2 | `[2,2,2]` | yes | yes |

All `dim W` values equal the bipartition flattening rank across
`{row} u {col} | fixed` in every scanned scheme (exact check), confirming
`dim W` is a cut-rank gauge point.

**Pair separation table (all schemes, exact vectors):**

| pair | rank/flat profiles equal | maxrank vectors equal | ncrank vectors equal | separated by slicing maxrank |
|---|---|---|---|---|
| `T_trivial/T_pauli` | yes | yes | yes | no |
| `T_trivial/T_alt` | yes | yes | yes | no |
| `T_pauli/T_alt` | yes | yes | yes | no |
| `OA_plus/OA_minus` | yes | yes | yes | no |
| `Y3/U3` | yes | yes | yes | no |
| `Delta4/M2` | yes | yes | yes | no |
| `T_sk/S_prime` | yes | **no** | yes (`3` both) | **yes** (`2` vs `3`) |

**Negative result.**  Within the declared caps (25 canonical 4-party and 6
canonical 3-party partitions), no single-slicing `maxrank` or `ncrank`
separates any balanced matched-profile pair other than `T_sk/S_prime`.  In
particular the Pauli/trivial and `OA_plus/OA_minus` pairs remain blind to
these monotone operator/matroid invariants.  This is a finite exact result,
not an asymptotic theorem.

---

## 5. Multiplicativity failure and `dim W` audit (independently reproduced)

`checks.multiplicativity_and_dim_invariant_audit`.

- `W_row = span{E00,E01}` is the slice space of `|000>+|011>` under scheme
  `(0,1|2)`; `W_col = span{E00,E10}` is the slice space of `|000>+|101>`
  under the same scheme.  Both have `dim W=2`, `maxrank=1`, `ncrank=1`
  (single-row / single-column support gives blow-up ratio `<=1`).
- `W_prod = W_row (x) W_col` has `dim W=4`, active rows `{0,1}` and columns
  `{0,2}` (support upper bound `2`), and explicit rank-2 element with
  coefficients `(1,1,1,-1)`; exact `maxrank=ncrank=2` via structural support
  and blow-up upper bound.
- Therefore `maxrank` and `ncrank` both fail multiplicativity
  `1 * 1 -> 2`, while `dim W` is multiplicative (`2*2=4`) and additive
  (`2+2=4`; block diagonal rank adds).  `dim W` passes all four axioms but
  equals the gauge cut rank `R_{row u col | fixed}` (class-K point, CVZ18
  Example 1.4); it is not a new spectral point.

---

## 6. minrank, rank-locus, sheaf `iota`, tensor-rank baseline

### 6.1 minrank table and refutations (`checks.minrank_sheaf_and_rank_locus_audit`)

Primary schemes: 4-party `(0,1|2,3)`; 3-party `(1,2|0)`.  Exact minrank is
claimed only with a structural proof; otherwise bounded grid evidence is
recorded honestly.

| tensor | dim W | exact minrank | proof / grid |
|---|---|---|---|
| `Y3` | 3 | 1 | `D_3` diagonal rank-one units |
| `U3` | 3 | 2 | `M(α,β,γ)=[[0,β,γ],[β,α,0],[γ,0,α]]`; minors `-β²`, `-γ²` force `β=γ=0` for rank ≤1, then rank 2 or zero; witness `diag(0,1,1)` |
| `Delta4` | 4 | 1 | diagonal `D_4` rank-one units |
| `M2` | 4 | 2 | `span(W)={A (x) I_2 : A in Mat_2}`; `rank(A (x) I_2)=2 rank(A)` |
| `T_sk` | 3 | 2 | every nonzero skew 3x3 matrix has even rank ≤2 over `Q`, so rank 2 |
| `S_prime` | 3 | 2 | `M(α,β,γ)=[[α,β,0],[0,α,γ],[γ,0,β]]`, `det=β(α²+γ²)`; nonzero singular cases have rank 2 |
| `Td` | 2 | 1 | `D_2` rank-one diagonal units |
| `Tx` | 1 | 2 | `span{I_2}` |
| `T_trivial` | 4 | 1 | `-(P_0+P_1+P_2+P_3)` is the all-ones rank-1 matrix |
| `OA_plus, OA_minus` | 16 | 1 | slice space `= Mat_4`, contains rank-one units |
| `T_pauli` | 4 | not claimed | bounded grid `{-1,0,1}^4`: ranks `{2:32, 4:48}`, no rank-1 found |
| `K4` | 4 | not claimed | same bounded grid `{2:32, 4:48}`; structural equivalence not asserted |

**Axiom failures (exact).**  `minrank(D_r)=1` for `r=2,3,4` (fails
normalization); `minrank(Td)=1` but `minrank(Tx)=2` under
`Tx=(A0 (x) I_2 (x) I_2)Td`, `A0=[[1,1],[0,0]]` (fails monotonicity).
**Rank-1 locus nonmonotone over `Q` (exact):** the skew space `W_sk` (dim 3)
has no rank-1 element (all nonzero skew 3x3 matrices have rank 2), while
`(I_3 (x) diag(1,0,0) (x) I_3)T_sk` has slice space `W_Ssk` of dim 2 with an
explicit rank-1 element, coefficients `(-1,-1)` in the recomputed basis.

### 6.2 Sheaf kernel incidence `iota`

`iota(T; {0} subset {0,1})` values: `Td 0`, `Tx 2`, single `|000> 2`,
`T_trivial 0`, `T_pauli 0`, `OA_plus 0`, `OA_minus 0`, `K4 0`, `T_sk 0`,
`S_prime 0`.  It is unchanged (`2`) under the invertible local filters
`diag(2,1)` on party 0 and `[[1,1],[0,1]]` on party 1 applied to `Tx`, and
strictly increases `0 -> 2` under the exact restriction
`Tx=(A0 (x) I (x) I)Td`.  Thus `iota` is GL-invariant but not restriction
monotone; it does not separate any declared matched pair.

### 6.3 Tensor-rank baseline (`proved`)

`rank(Y3)=3`: upper bound three support terms; lower bound flattening ranks
`[3,3,3]`.  `rank(U3) >= 4`: its slice space has dimension `3`
(`M(α,β,γ)` above) and contains no rank-1 element; a decomposition into
`r <= 3` rank-one terms would put the 3-dimensional slice space inside a span
of `<=3` rank-one matrices, forcing a rank-1 element when `r=3` or
contradicting `dim=3` when `r<3`.  Tensor rank is restriction-monotone and
normalized on unit tensors, so it separates `Y3/U3` (`3 < 4 <= R(U3)`).
No additivity, multiplicativity or spectral-point claim for tensor rank is
made in this lane.

---

## 7. Noncommutative / ideal invariants (`checks.slice_algebra_and_filter_audit`)

Primary schemes: 4-party `(0,1|2,3)`; 3-party `(1,2|0)`.  Exact values
`(dim L, dimA_unital, dimA_nonunital, centre_dim, commutator_span_dim)`:

| tensor | tuple |
|---|---|
| `T_trivial` | `(4,4,4,4,0)` |
| `T_pauli` | `(4,16,16,1,6)` |
| `T_alt` | `(4,4,4,4,0)` |
| `K4` | `(4,16,16,1,6)` |
| `OA_plus`, `OA_minus` | `(16,16,16,1,15)` |
| `<4>_4` | `(4,4,4,4,0)` |
| `Y3` | `(3,3,3,3,0)` |
| `U3` | `(3,9,9,1,3)` |
| `Delta4` | `(4,4,4,4,0)` |
| `M2` | `(4,4,4,1,3)` |
| `T_sk` | `(3,9,9,1,3)` |
| `S_prime` | `(3,9,9,1,2)` |
| `W3` | `(2,4,4,1,1)` |
| `Td` | `(2,2,2,2,0)` |
| `Tx` | `(1,1,1,1,0)` |

**Pair separation:** `T_trivial/T_pauli` (dimA/centre/commutator),
`Y3/U3` (all three), `Delta4/M2` (centre and commutator; `dimA` equal `4`),
`T_sk/S_prime` (commutator `3` vs `2`) are separated by at least one
noncommutative invariant; `T_trivial/T_alt` and `OA_plus/OA_minus` are blind.

**Refutation as spectral points / monotones (exact invertible filters).**

1. `<2>_3` under `I (x) [[1,1],[1,2]] (x) I` (`det=1`): `dimA` `2 -> 4`,
   `centre_dim` `2 -> 1`, `commutator_span_dim` `0 -> 1`.
2. `T_trivial` under the `det=1` shear `U` on party 0: `dimA` `4 -> 16`,
   `centre_dim` `4 -> 1`, `commutator_span_dim` `0 -> 6`.

Because invertible local maps give restrictions in both directions, any
restriction-monotone invariant would have to be GL-invariant and hence
unchanged; these invariants are neither GL-invariant nor monotone and cannot
be spectral points.  Their value as separators is strictly non-monotone.

---

## 8. Theorem SM2-4 — support-only no-go (`proved`)

**Statement.**  No function `phi` on nonzero 3-party tensors with values in
`R_{>=0}` that is normalized (`phi(<r>_3)=r`) and GL-invariant can factor
through the support set `supp(T)`.  In particular no universal spectral point
and no normalized GL-invariant monotone support/LP functional determined only
by the support incidence structure exists.

**Proof (exact certificate in `checks.support_only_no_go_and_support_audit`).**

- Let `R = sum_{i,j,k in {0,1}} |ijk>` (all eight amplitudes `1`).  It is
  rank-one (`rank_vector = [1,1,1]`) and equals `(L (x) L (x) L)|000>` with
  `L=[[1,0],[1,1]]` (`det L=1`), so `phi(R)=phi(<1>_3)=1`.
- Let `T_image = (H (x) H (x) D)<2>_3` with `H=[[1,1],[1,-1]]` and
  `D=diag(1,2)`; exact determinants are `(-2,-2,2)`, all nonzero, and its
  profile is `[2,2,2]`; thus `phi(T_image)=phi(<2>_3)=2`.
- Both `R` and `T_image` have the same full support `{0,1}^3` (all eight
  entries nonzero; exact amplitude list recorded).  A support-only `phi` would
  give `phi(R)=phi(T_image)`, contradicting `1 != 2`. ∎

**Consequences.**  Support size itself (below) is refuted independently;
moreover *every* support-determined LP/combinatorial invariant is ruled out
as a normalized GL-invariant functional, without using monotonicity,
additivity or multiplicativity.  A spectral-point candidate must use
amplitude/basis-sensitive (or orbit-supremum/rank) data beyond the support
incidence set.

---

## 9. Support size audit (`refuted`)

Exact support sizes: `T_trivial 16`, `T_pauli 16`, `T_alt 16`, `K4 16`,
`OA_plus 16`, `OA_minus 16`, `<4>_4 4`, `Y3 3`, `U3 6`, `Delta4 4`, `M2 8`,
`T_sk 6`, `S_prime 6`, `Td 2`, `Tx 2`.

- **Passes:** normalized (`<r>_3 -> r`), additive under direct sum
  (`1+1=2` witness), multiplicative under tensor product (`W3 (x) Tx`
  `6=3*2`; injective Kronecker indexing and nonzero amplitudes).
- **Fails GL-invariance:** `H^{x3}|000>` has support size `8` (from `1`,
  `det H=-2` nonzero).  **Fails restriction monotonicity:**
  `(A (x) I (x) I)|000> = |000>+|100>` with `A=[[1,0],[1,0]]` has support
  size `2 > 1`.
- It separates `Y3/U3` (`3` vs `6`) and `Delta4/M2` (`4` vs `8`), but not as a
  GL-invariant or monotone quantity; it is blind on `T_trivial/T_pauli`,
  `OA_plus/OA_minus`, `T_sk/S_prime`.

---

## 10. Consolidated no-go / open ledger

`checks.no_go_ledger_and_open_problems`.

**Proved/refuted ledger.**

- `SM2-N1` SM2-1 rank-vector classification no-go (`proved`).
- `SM2-N2` all six tested rank/moment candidates fail an axiom (`proved`).
- `SM2-N3` SM2-2 full-partition `maxrank`/`ncrank` blind on all declared
  balanced matched pairs except `T_sk/S_prime` (`proved`, finite cap).
- `SM2-N4` `maxrank`/`ncrank` fail multiplicativity (`1,1 -> 2`); `dim W`
  passes all four but is class-K gauge (`refuted`/gauge).
- `SM2-N5` `minrank` fails normalization and monotonicity; rank-1 locus
  nonmonotone over `Q` (`refuted`).
- `SM2-N6` `minrank` separates `Y3/U3`, `Delta4/M2`, `Td/Tx`; sheaf `iota`
  GL-invariant and nonmonotone (`Td 0 -> Tx 2`) (`proved`/negative).
- `SM2-N7` slice-algebra dimension/centre/commutator refuted as GL-invariant
  and monotone by exact invertible filters; they separate several pairs
  non-monotonically (`proved`/negative).
- `SM2-N8` SM2-4 support-only no-go (`proved`).
- `SM2-N9` support size normalized/additive/multiplicative but not
  GL-invariant/monotone (`refuted`).
- `SM2-N10` tensor rank separates `Y3/U3` (`3` vs `>=4`) as a known monotone
  baseline; no new spectral point claimed (`proved baseline`).

**Open problems.**

1. Classify all restriction-monotone invariants of slice spaces/general
   tensors beyond `maxrank`, `ncrank`, `dim W` and tensor rank.
2. Construct or obstruct a normalized additive multiplicative invariant
   beyond gauge/quantum/orbit-supremum families separating a balanced
   matched-profile pair (`T_trivial/T_pauli`, `OA_plus/OA_minus`, `Y3/U3`,
   `M_2/Delta_4`); none is constructed here.
3. Exact asymptotic/regularized rates
   `lim_n maxrank(W(T^{x n}))^{1/n}`,
   `lim_n ncrank(W(T^{x n}))^{1/n}`; multiplicativity fails so no equality is
   claimed.
4. Whether `maxrank`/`ncrank` can separate any other 4-party matched-profile
   pair outside the declared catalogue and partition cap (all 25 canonical
   partitions are blind on the declared 4-party pairs).
5. A genuine sheaf cohomology/gluing obstruction across the whole cut lattice
   beyond `iota` (which is GL-invariant but nonmonotone).
6. Whether an LP/optimization functional genuinely dependent on support plus
   rank/amplitude data (not support-only) can be a spectral point; support-only
   functionals are completely ruled out by SM2-4.
7. Exact `Q~`, `R~` intervals and any universal spectral-point separator on
   `T_sk/S_prime`, `Y3/U3`, `M_2/Delta_4`, `T_trivial/T_pauli` (not computed
   here; requires external `omega>2` or interval data).

**Honest limitations.**  No new universal spectral point, no new multiplicative
invariant; theorem SM2-1 is 3-party only; all scans finite under declared caps;
grid rank counts are finite witness counts only (no global rational rank
distribution); exact minrank is claimed only where a structural proof is
given; slicing conventions are self-contained (`(1,2|0)`, `(0,1|2,3)`) and
differ from some committed sibling conventions, which are cited as text only.

---

## 11. Primary provenance (exact versions, URLs, theorem labels)

Full metadata and declared ASCII snippet SHA-256 are in
`data/results.json["checks"]["sources_and_status"]`.

1. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018); J.
   Amer. Math. Soc. **36(1)** (2023) 31–79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851` and
   `https://arxiv.org/html/1709.07851v3`; fetch response ids `my0yioeljvyp7x`,
   `my0yit3wm9sjuw`.  Used: Section 1.1 spectral-point axioms (a)–(d),
   Theorem 1.1 spectral theorem, Example 1.4 gauge points
   `zeta_(i)(f)=dim V_i`, quantum functionals and entanglement polytope
   context, tensor rank `R` and subrank `Q` definitions.
2. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor rank*,
   Linear and Multilinear Algebra **66(6)** (2018) 1069–1084; DOI
   `10.1080/03081087.2017.1337058`; `arXiv:1606.06701v1` (21 Jun 2016);
   `https://arxiv.org/abs/1606.06701` and `https://arxiv.org/pdf/1606.06701`;
   fetch response id `my0yioarsn5qv6`.  Used: Definition 1.3 maximal rank
   `rk(X)`; Definition 1.5/1.9 tensor blow-ups and
   `ncrk(X)=max_d rk(X{d})/d=lim_d rk(X{d})/d`; Example 1.6 skew-symmetric
   3×3 space rank 2 and explicit rank-6 `d=2` blow-up element; Proposition
   1.11 `ncrk(X) < 2 rk(X)`; observation `ncrk(X) >= rk(X)`.
   **Caveat:** quotes are declared ASCII transcriptions from the fetched PDF,
   hashed for provenance checks only, not full-document hashes.
3. **IQS17** — G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, *Constructive
   non-commutative rank computation is in deterministic polynomial time*,
   `arXiv:1512.03531v6` (5 Feb 2018); ITCS 2017 LIPIcs 67; Computational
   Complexity **27** (2018) 561–593; DOI `10.4230/LIPIcs.ITCS.2017.55`;
   `https://arxiv.org/abs/1512.03531`; fetch response id `my0yips4bsmsme`.
   Used only at abstract level for certificate/complexity context; no theorem
   misquoted.
4. **Committed sibling lanes (read as text only, never imported):**
   `round18_operator_matroids` (maxrank/ncrank monotonicity, T_sk/S_prime
   separation, minrank/sheaf/dual witnesses, corrected GF(4) OA values),
   `round18_geometry_monotones` (slice-algebra refutations and slicing
   dependence), `round18_spectral_frontier` (class-K blindness, pinning,
   rank-product additivity rigidity), `round18_moment_spectral` (M/Delta
   hierarchy, single-cut collapse), `round18_gauge_reformulation` (balanced
   rigidity, gauge reformulation).  No sibling value is copied without either
   independent recomputation or explicit context labelling.

---

## 12. Reproducibility

```bash
python3 -m experiments.round18_spectral_monotones2.run_all
python3 -m pytest -q tests/test_round18_spectral_monotones2.py
```

10 checks (`sources_and_status`, `definitions_and_caps`,
`rank_vector_classification_no_go`, `rank_candidate_axiom_audit`,
`slicing_maxrank_ncrank_scan`, `multiplicativity_and_dim_invariant_audit`,
`minrank_sheaf_and_rank_locus_audit`, `slice_algebra_and_filter_audit`,
`support_only_no_go_and_support_audit`, `no_go_ledger_and_open_problems`),
0 failures.  `data/results.json` is deterministic (`json.dumps(...,
sort_keys=True, indent=2)` + trailing newline, only ints/strings/lists/dicts/
bools) and `manifest.json` records `results_sha256`, `results_bytes`, source
SHA-256 hashes, check count and claim count.  Owned files: `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `notes.md`, `claims.tsv`,
`manifest.json`, `data/results.json`; test file
`tests/test_round18_spectral_monotones2.py`.
