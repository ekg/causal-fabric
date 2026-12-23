# Round-17 Wave-5 lane `interval_subrank` — asymptotic subrank/rank intervals for the declared balanced matched-`B` pairs

Owner: `round17-interval-subrank` · round 17 · claim prefix `R17INTV-` ·
lane directory `experiments/round17_interval_subrank/` · test file
`tests/test_round17_interval_subrank.py`.

Commands:

```bash
python3 -m experiments.round17_interval_subrank.run_all
python3 -m pytest -q tests/test_round17_interval_subrank.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, the
Gaussian rationals `Q(i)` (pairs of Fractions), the exact field
`Q(sqrt(2), i)` (4-tuples of Fractions, used only for the D4/Q8 Fourier
unitary), and `GF(4)` (for the AME(4,4) orthogonal-array support). There is
no floating point, no randomness, no wall clock, and no sibling-lane import
in `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded finite computations certify finite identities and
orderings only and never prove an unbounded or asymptotic statement.

**Startup web-search verification.** `web_search` was executed before any
lane file edit. Recorded startup response ids: **`my0dsm8qy95l20`** and
**`my0dslvytcyq0z`** (provider `openai`; queries on Vrana–Zuiddam
“The asymptotic spectrum of tensors is connected” arXiv:2611.34664 and on
Christandl–Vrana–Zuiddam arXiv:1709.07851). Follow-up searches recorded:
`my0dw9v03zohjx`, `my0dwbi224kvw1`, `my0dwmikm2qc05`,
`my0dwrss2l4djp`, `my0dypecdlvsmh`, `my0dyopfe1cimr`, `my0e22tom5bpdq`.
`fetch_content` response ids: `my0dsnxhf48eva` (VZ abstract),
`my0dso19epsdap` (CVZ abstract), `my0dsrkcwqn935` (VZ HTML),
`my0dxu790c88ae` (CVZ HTML), `my0dzykqaf6p1o` (BCFLN HTML). Exact versions,
URLs and theorem numbers are in Section 11.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact
version/theorem number and finite certificate), **conjectural/open**,
**refuted** (unused here). No broad priority claim over CVZ/VZ/BCFLN/
ALP/SDW/Strassen is made.

---

## 0. Short verdict

The lane attacks the remaining balanced-geometric-separation task via exact
and bounded asymptotic subrank/rank intervals. It delivers **no unconditional
`Q~` or `R~` endpoint difference (and hence no unconditional
universal-spectral-point or geometric-price separator) for any declared
balanced matched-`B` pair**, but proves exact endpoint values and sharp
scoped reductions:

1. **General endpoint bounds (Theorem 1).** For every `k`-tensor `T`:
   `Q~(T) <= min_S R_S(T)` and `R~(T) >= max_S R_S(T)` (cut ranks are
   universal spectral points); `R~(T) <= R(T) <= |supp T|`; when
   `max_S R_S(T) = |supp T|` one gets `R~(T) = R(T) = max_S R_S(T)`; a
   verified exact restriction `<r>_k <= T` certifies `Q~(T) >= r`, and when
   `r = min_S R_S(T)` one gets `Q~(T) = Q(T) = r`. For a balanced tensor
   every singleton quantum functional has the value
   `F^theta(T) = prod_i d_i^{theta_i}` (CVZ Thm 3.30/Cor 3.31), giving
   `Q~(T) <= min_i d_i` and `R~(T) >= max_i d_i`. Complex conjugation and
   local invertible equivalence leave the entire spectral-value interval
   unchanged.
2. **Exact box restriction certificates (Theorem 2).** Eleven exact local-map
   certificates verify: `<2>_3 <= M_2`; `<2>_4 <= OA_plus, OA_minus,
   T_trivial, T_pauli, D4, Q8`; `<2>_{m+3} <= T1_m, T2_m` for `m=1,2`
   (plus a general symbolic box argument for all `m>=1`).
3. **Exact `R~` squeezes (Theorem 3).** `R~` is proved exact for
   `Delta_3` (3), `Delta_4` (4), `OA_plus/OA_minus` (16), `T_trivial/T_pauli`
   (16), `T_rect/T_rect_conj` (4), `T2_m` (`4*2^m` for every `m>=1`),
   `A_trivial` (4); `R~(M_2)=2^omega` and `R~(A_pauli)=2^omega` (external
   Strassen), `R~(U_3) in [3, 3931/1000)` (external Alman–Li),
   `R~(T1_m) in [4*2^m, 2^{omega+m}]`, `R~(D4)=R~(Q8) in [20,512]`.
4. **Exact `Q~` and sharp `Q~` intervals (Theorem 3).**
   `Q~` is exact for `Delta_3` (3), `Delta_4` (4), `M_2` (4, external
   Strassen), `U_3` (3, external CVZ/Strassen), `T1_m` (2), `T2_m` (2),
   `A_trivial` (4), `A_pauli` (4). For the 4-party all-cuts-flat tensors
   `OA_plus, OA_minus, T_trivial, T_pauli` we prove the sharp interval
   `Q~ in [2,4]` (lower from explicit `<2>_4 <= T`, upper from min cut rank
   and from the value `4` of every singleton quantum functional); for the
   non-flat conjugate pair we prove `Q~ in [1,2]` and single-copy `Q=1`
   exactly. The exact values inside `[2,4]` and `[1,2]` are not known in the
   audited literature and remain open.
5. **Algebra-type comparison (Theorem 4).** The 3-party algebra
   multiplication tensors satisfy `A_trivial ~ <4>_3` over `Q` (explicit
   Hadamard character table, tensor rank 4, interval `[4,4]`) and
   `A_pauli ~ M_2` over `Q` (explicit Pauli-basis change, tensor rank 7,
   interval `[4,2^omega]`). Both have `Q~=4`; algebra type is therefore
   detected by exact rank and `R~` endpoints of the 3-party tensors but
   **not** by `Q~` there, and **not** by the 4-party copied-output tensors
   `T_trivial/T_pauli` (exact rank 16 for both, `R~=16` for both,
   `Q~ in [2,4]` for both). Exact leg-4 contraction maps `T_omega` to the
   embedded algebra tensor.
6. **Exact tensor powers (Theorem 5).** Flattening ranks multiply under
   tensor powers; exact square computations for `T_rect` (`R=16`),
   `T1_m1` (ranks squared, `Q(T1_m1^{otimes 2})=4`), `T2_m1` (`R=64`,
   `Q=4`) are certified.
7. **Endpoint-separator criterion and GP scope (Theorem 7).** Differing
   `Q~` or `R~` implies an explicit universal-spectral-point separator (the
   minimiser or maximiser, attained by compactness of the spectrum). Equal
   intervals do **not** imply blindness. For 3-party pairs the separator
   point yields a GP1–GP7 finite-metric price (round17_realize Theorem 2;
   GP8 iff the perimeter identity holds); for `k>=4` no GP1–GP8 realization
   theorem is available in this round.
8. **Scoped no-go and open reductions (Theorems 8, 9).** `Delta_4/M_2`:
   endpoint difference iff `omega>2`. `Delta_3/U_3`: endpoint difference iff
   `R~(U_3)>3` (with `omega>2 => R~(U_3)>3`). `T1_m/T2_m`: `Q~=2` both;
   endpoint difference requires `R~(T1_m)>4*2^m` and implies `omega>2`; if
   `omega=2` the intervals coincide and every spectral point is blind.
   `OA/twisted` pairs: `R~=16` both exact; only a `Q~` difference inside
   `[2,4]` could give an endpoint separator (open). Rectangle conjugate pair:
   identical intervals by conjugation invariance. `D4/Q8`: exact
   local-unitary equivalence, no separator of any kind.

---

## 1. Definitions, conventions, fields, caps

- A `k`-tensor `T` is in `V_1 (x) ... (x) V_k`; restriction `S <= T` iff
  `S = (A_1 (x) ... (x) A_k) T` with linear maps `A_i`.
- Unit tensor `<r>_k = sum_{j=1}^r e_j^{otimes k}`. Tensor rank
  `R(T) = min{r : T <= <r>_k}`, subrank
  `Q(T) = max{r : <r>_k <= T}`; asymptotic rank
  `R~(T) = lim_n R(T^{otimes n})^{1/n}` and asymptotic subrank
  `Q~(T) = lim_n Q(T^{otimes n})^{1/n}`.
- Universal spectral points `phi` (CVZ Section 1.1; STR88): restriction
  monotone, multiplicative under tensor product, additive under direct sum,
  normalised `phi(<r>_k)=r`. Strassen/CVZ duality:
  `Q~(T) = min_phi phi(T)` and `R~(T) = max_phi phi(T)`
  (CVZ Proposition 1.6; STR88 Theorem 3.8). VZ26 Theorem 1.1: the value set
  `Delta(T) = {phi(T) : phi universal spectral point}` is the closed interval
  `[Q~(T), R~(T)]`.
- Bipartitions are canonical masks with bit 0 set and `m != (1<<k)-1`:
  `k=3` masks `1,3,5`; `k=4` masks `1,3,5,7,9,11,13`; `k=5` 15 masks.
  Flattening rank `R_S` (across a bipartition `S|S^c`) is the matrix rank of
  the flattening; by CVZ Example 1.4 (quoting STR88 Eq. 3.10) and BCFLN intro
  it is a universal spectral point.
- A cut is **flat** when every nonzero eigenvalue of the normalised cut Gram
  matrix equals `1/rank`. A tensor is **balanced** when every singleton
  marginal is `I_{d_i}/d_i` (equivalently every singleton cut is flat of rank
  `d_i`). **Matched `B`** means identical rank, flatness, normalised nonzero
  eigenvalues, zero multiplicities and local dimensions on every labelled
  bipartition cut.
- Fields: exact certificates over `Q` (with `Q(i)` for the rectangle and
  twisted tensors and `Q(sqrt(2),i)` for the D4/Q8 Fourier unitaries);
  spectral-point/support/quantum statements over `C`; `GF(4)` for the AME
  orthogonal array. Positive characteristic is outside our pair family.
- **Caps** (`results.json.parameters.caps`): 8 declared pair rows;
  16 catalog tensors; 2 algebra tensors; 3 exact tensor-square checks;
  11 box-restriction certificates; 512 D4/Q8 unitary entries. All bounded
  computations certify finite identities/orderings only.

---

## 2. Theorem 1 — general endpoint bounds

**Theorem 1.** Let `T` be a nonzero complex `k`-tensor.

1. **Cut-rank bounds.** `Q~(T) <= min_S R_S(T)` and
   `R~(T) >= max_S R_S(T)` for all nontrivial bipartitions `S`.
   *Proof.* `R_S` is a universal spectral point, and `Q~`/`R~` are the
   minimum/maximum over all universal spectral points (CVZ Prop. 1.6). ∎
2. **Rank/support squeeze.** `R~(T) <= R(T) <= |supp(T)|`. Indeed tensor
   rank is submultiplicative, `R(T^{otimes n}) <= R(T)^n`, so
   `R~(T) <= R(T)`; and the support terms form a rank-one decomposition, so
   `R(T) <= |supp T|`. Hence if `max_S R_S(T) = |supp(T)|`, then
   `R~(T) = R(T) = max_S R_S(T)`. ∎
3. **Subrank lower bounds.** Subrank is supermultiplicative: from
   `<r>_k <= T` one gets `<r^n>_k <= T^{otimes n}`, hence `Q~(T) >= r`.
   Therefore a verified restriction `<r>_k <= T` certifies `Q~(T) >= r`; if
   `r = min_S R_S(T)`, then `Q~(T) = Q(T) = r`. ∎
4. **Balanced singleton quantum values.** For a balanced tensor with local
   dimensions `d_1,...,d_k` and any singleton weighting
   `theta in P([k])`, CVZ Theorem 3.30 gives `E^theta(T) = E_theta(T)` and
   CVZ Corollary 3.31 makes `F^theta = F_theta` a universal spectral point.
   Here `E_theta(T) = sup_{g_i} sum_i theta_i H(rho_i(gT))`. Every marginal
   entropy on `C^{d_i}` is at most `log_2 d_i`, with equality at
   `rho_i = I_{d_i}/d_i`, which is already attained at `g = identity` for a
   balanced `T`. Hence `F^theta(T) = prod_i d_i^{theta_i}` for every
   singleton `theta`; in particular `min_theta F^theta(T) = min_i d_i` and
   `max_theta F^theta(T) = max_i d_i`. Because these are universal spectral
   points, `Q~(T) <= min_i d_i` and `R~(T) >= max_i d_i`. ∎
5. **Complex conjugation invariance.** Let `C(T)=conj(T)` coefficientwise.
   Then `C` preserves direct sums, tensor products, unit tensors and both
   directions of restriction: if `S=(otimes A_i)T` then
   `C(S)=(otimes conj(A_i))C(T)`, and `C^2 = id`. Hence
   `phi -> phi o C` is an involution of the set of universal spectral points,
   so `Delta(C(T)) = Delta(T)`, and in particular
   `Q~(C(T)) = Q~(T)`, `R~(C(T)) = R~(T)`. ∎
6. **Local invertible equivariance.** If `S <= T` and `T <= S` by invertible
   local maps, then `phi(S) <= phi(T) <= phi(S)` for every universal
   spectral point `phi`, so `Delta(S)=Delta(T)`, `Q~(S)=Q~(T)`,
   `R~(S)=R~(T)`. ∎
7. **Submultiplicativity and 1-dimensional embedding.** Tensor rank is
   submultiplicative, so
   `R~(T (x) S) <= R~(T) R~(S)`. For a tensor `Z` with an extra
   1-dimensional leg `iota_Z`, `(iota_Z)^{otimes n} = iota_{Z^{otimes n}}`
   and `R(iota_Z) = R(Z)` for every power: a rank-one decomposition of `Z`
   embeds with the fixed extra basis vectors, and projecting the extra legs
   onto the dual basis vector recovers a decomposition of `Z` with the same
   number of terms. Hence `R~(iota_Z) = R~(Z)`. ∎

*Finite consistency (`results.json: endpoint_bounds_general`).* For all 16
catalog tensors the checks `min_cut_rank <= max_cut_rank` and
`support_size <= prod dims` pass; `max_cut_rank == support_size` holds exactly
for `Delta_3, Delta_4, OA_plus, OA_minus, T_trivial, T_pauli, T_rect,
T_rect_conj, T2_m1, T2_m2` (the exact `R~` squeeze set).

---

## 3. Theorem 2 — box-diagonal restriction certificates

**Box lemma.** Let `T` be a `k`-tensor and let `S_i` be `r`-element subsets of
the `i`-th basis with a common label ordering. Let `A_i: V_i -> C^r` be the
coordinate map sending the `r` basis vectors indexed by `S_i` to
`e_1,...,e_r` and killing all other basis vectors. If the only nonzero entries
of `T` with all coordinates in `prod_i S_i` are the `r` diagonal entries
(matching label `j` on every leg) with nonzero coefficients `c_j`, then
`(otimes A_i) T = sum_j c_j e_j^{otimes k}`; scaling the `j`-th row of `A_1`
by `c_j^{-1}` yields `<r>_k <= T`. ∎

All certificates below are verified exactly in `core.box_restriction_certificate`
and `results.json: box_restrictions.certificates`:

| tensor | `r` | subsets | diagonal coefficients | `<r>_k <= T` |
|---|---|---|---|---|
| `M_2` | 2 | `[0,1],[0,3],[0,2]` | `1,1` | yes (`<2>_3`) |
| `OA_plus` | 2 | `[0,1],[0,2],[0,3],[0,2]` | `1,1` | yes |
| `OA_minus` | 2 | same | `-1,1` | yes |
| `T_trivial` | 2 | `[0,1],[0,2],[0,3],[0,3]` | `1,1` | yes |
| `T_pauli` | 2 | same | `1,1` | yes |
| `D4`, `Q8` | 2 | `[0,1],[0,1],[0,1],[0,1]` | `1,1` | yes |
| `T1_m1` (`m=1`) | 2 | `[0,7],[0,3],[0,3],[0,1]` | `1,1` | yes |
| `T2_m1` (`m=1`) | 2 | `[0,3],[0,1],[0,1],[0,1]` | `1,1` | yes |
| `T1_m2` (`m=2`) | 2 | `[0,15],[0,3],[0,3],[0,1],[0,1]` | `1,1` | yes |
| `T2_m2` (`m=2`) | 2 | `[0,7],[0,1],[0,1],[0,1],[0,1]` | `1,1` | yes |

**General families.** For every `m >= 1`,
`T1_m` has box
`party_A: {0, 4*2^m - 1}`, `party_B: {0,3}`, `party_C: {0,3}`,
`party_D_r: {0,1}`; the only support terms in the box are
`(i,j,k,q) = (0,0,0,0^m)` (all labels 0) and `(1,1,1,1^m)` (all labels 1),
because `B=2j+k in {0,3}` forces `(j,k) in {(0,0),(1,1)}` and
`C=2k+i in {0,3}` forces `(k,i) in {(0,0),(1,1)}`, hence `i=j=k in {0,1}` and
`q=0^m` or `1^m` respectively. For `T2_m`:
`party_A: {0, 2^{m+1}-1}`, `party_B: {0,1}`, `party_C: {0,1}`,
`party_D_r: {0,1}`; the box support is the two diagonal terms `(0,0^m)` and
`(1,1^m)`. Hence `<2>_{m+3} <= T1_m` and `<2>_{m+3} <= T2_m` for all
`m >= 1`.

**No `<2>_4` restriction for the rectangle pair.** For `T_rect` and
`conj(T_rect)` the local dimensions are `(2,2,2,2)`. If `<2>_4 = (otimes A_i)T`
then for every singleton cut `i`,
`2 = rank_i(<2>_4) = rank(A_i M_i(T) (otimes_{j != i} A_j^T)) <= rank(A_i) <= 2`,
so every `A_i` is invertible. Then `T` is a local invertible image of `<2>_4`
and all its bipartition cut ranks must equal `2`; but `T_rect` has cut rank
`4` on the `2|2` cuts `{0,2}|{1,3}` and `{0,3}|{1,2}`. Contradiction. Hence
`Q(T_rect) = Q(conj T_rect) = 1` (nonvanishing gives `Q >= 1`). ∎

---

## 4. Theorem 3 — exact and bounded intervals `[Q~(T), R~(T)]`

Profiles are recomputed independently for all 16 catalog tensors (`core.py`,
`results.json: tensor_catalog`). They match the committed Wave-3/4 data:
`Delta_3` ranks `[3,3,3]`; `Delta_4` and `M_2` ranks `[4,4,4]`; `U_3` ranks
`[3,3,3]`; `OA_plus/minus` ranks `[4,16,16,4,16,4,4]` all flat; twisted pair
ranks `[4,4,16,4,16,4,4]` all flat; rectangle pair ranks
`[2,2,4,2,4,2,2]` with the three `2|2` cuts non-flat; `T1_m1/T2_m1` ranks
`[8,8,8,2,4,4,4]`; `T1_m2/T2_m2` ranks
`[16,16,16,4,8,8,8,2,8,8,8,2,4,4,4]`; `D4/Q8` ranks
`[8,8,20,8,8,8,8]` with mask `5` non-flat. Every declared pair is balanced
and profile-matched (`tensor_catalog.pair_matching`).

**Theorem 3 (exact `R~` evaluations).**

- `R~(Delta_3)=3`, `R~(Delta_4)=4`: unit tensors are normalised, so every
  universal spectral point takes the value `r` on `<r>_k`.
- `R~(OA_plus)=R~(OA_minus)=16`: max cut rank 16 equals support size 16
  (Theorem 1(2)).
- `R~(T_trivial)=R~(T_pauli)=16`: max cut rank 16 equals support 16.
- `R~(T_rect)=R~(T_rect_conj)=4`: max cut rank 4 equals support 4.
- `R~(T2_m)=4*2^m` for every `m >= 1`: max cut rank `A|rest` equals
  `4*2^m` = support size (`supp T2_m = 4*2^m`).
- `R~(M_2)=2^omega` and `R~(A_pauli)=2^omega` (Strassen 1988, VZ26 Sec. 1;
  `A_pauli ~ M_2` by Theorem 4).
- `R~(U_3) in [3, 3931/1000)`: lower from flattening rank 3; upper
  Alman–Li CCC 2026 Theorem 1.3 (`R~(cw_2) < 3.931`); also `R~(U_3) <=
  R(U_3) = 4` (committed `round17_cw`).
- `R~(iota M_2) = 2^omega` and `R~(w_r)=2` (1-dimensional embeddings
  preserve tensor rank of all powers, Theorem 1(7)); hence by Theorem 1(7)
  and the exact tensor decomposition
  `T1_m = (iota M_2) (x) w_1 (x) ... (x) w_m` in the `(m+3)`-party semiring,
  `R~(T1_m) <= 2^{omega+m}`. The lower bound is the max cut rank
  `4*2^m` (which is `>= 2^omega` because `2^omega <= R(M_2) <= 7 < 8 <=
  4*2^m` for `m >= 1`, using Strassen 1969 `omega <= log_2 7`). Hence
  `R~(T1_m) in [4*2^m, 2^{omega+m}]`.
- `R~(D4)=R~(Q8) in [20,512]`: lower is max cut rank 20; upper is support
  size 512; exact tensor rank of the order-8 group tensors is open, and the
  interval is identical for both by exact local-unitary equivalence.

**Theorem 3 (exact `Q~` and `Q~` intervals).**

- `Q~(Delta_3)=3`, `Q~(Delta_4)=4`: unit tensors.
- `Q~(M_2)=4` (Strassen 1987/1988; VZ26 Sec. 1); the lower endpoint is also
  the cut-rank value 4, and `Q(M_2) in [2,3]` (`<2>_3 <= M_2` box; `<4>_3 <=
  M_2` would force local invertible equivalence to `<4>_3` by the same
  argument as in Section 3, contradicting the GL-invariant tensor rank
  `R(M_2)=7 != 4 = R(<4>_3)`).
- `Q~(U_3)=3`: `U_3 ~ D_{(1,1,1)}` over `Q(i)` and CVZ Theorem 4.4 /
  Corollary 4.5 give the tight-tensor value 3 (committed `round17_cw`);
  single-copy `Q(U_3)=2` (committed `round17_cw`). Thus `Q~ > Q`.
- `Q~(T1_m)=Q~(T2_m)=2` for every `m>=1`: upper bound min cut rank 2 (a
  singleton `D_r` cut); lower bound `<2>_{m+3} <= T` from Theorem 2, hence
  `Q~ >= 2`. Also `Q(T1_m)=Q(T2_m)=2` exactly.
- `Q~(A_trivial)=4`, `Q~(A_pauli)=4`: `A_trivial ~ <4>_3` and
  `A_pauli ~ M_2` with `Q~(M_2)=4`.
- `Q~(OA_plus), Q~(OA_minus), Q~(T_trivial), Q~(T_pauli) in [2,4]`:
  lower from Theorem 2 boxes (hence `Q~(T) >= Q(T) >= 2`); upper from
  `min_S R_S(T) = 4` and from every singleton quantum functional value
  `F^theta(T) = 4` (Theorem 1(4), CVZ Thm 3.30/Cor 3.31; here `d_i=4`).
  Exact `Q~` inside `[2,4]` is not determined by the audited literature or
  by the certificates of this lane; single-copy `Q in {2,3}` (the `<2>`
  restriction and the `<4>` GL/rank obstruction cut-rank argument).
- `Q~(T_rect)=Q~(T_rect_conj) in [1,2]`, single-copy `Q=1`: upper from min
  cut rank 2; lower `1`; equality of the `Q~` values follows from
  conjugation invariance (Theorem 1(5)). Since `<2>_4 <= T_rect` is
  impossible (Section 3), `Q(T_rect)=1`; whether `Q~(T_rect)=2` (an
  asymptotic distillation beyond single-copy subrank) is open.
- `Q~(D4)=Q~(Q8) in [2,8]`, single-copy `Q in [2,7]`: lower box 2; upper
  min cut rank 8; `<8>_4 <= T` would force local invertible equivalence to
  `<8>_4` and all cut ranks 8, contradicting cut rank 20. Equality of
  `D4/Q8` values is exact by Theorem 1(6).

**Remark (single-copy versus asymptotic).** `M_2` has `Q=3 < Q~=4` and
`U_3` has `Q=2 < Q~=3`; the 3-party algebra tensors and the declared 3-party
pairs thus already separate single-copy subrank from asymptotic subrank
strictly, while the 4-party flat pairs have not yet produced a proved strict
inequality. This is recorded as an open item, not as a separation.

---

## 5. Theorem 4 — algebra multiplication tensors and the twisted Pauli pair

Let `G = Z_2 x Z_2` with `a = 2*a1 + a2`, and let
`A_omega = sum_{a,b in G} omega(a,b) |a,b,a+b>` (3-party, dims `4^3`) be the
multiplication tensor of the twisted group algebra.

1. **Trivial cocycle `C^4`.** For the 4x4 character table
   `F = ( (-1)^{w . a} )_{w,a}`, exact application on all three legs gives
   `(F (x) F (x) F) A_trivial = 16 <4>_3`; `F` is invertible (rank 4 over
   `Q`). Hence `A_trivial` is locally invertible equivalent over `Q` to
   `<4>_3`; tensor rank 4, `Q~=R~=4`, interval `[4,4]`.
2. **Pauli cocycle `M_2(C)`.** Let `P` be the Pauli-basis change matrix
   (rows `I = E_00+E_11`, `X = E_01+E_10`, `Z = E_00-E_11`,
   `XZ = -E_01+E_10`) and `S` the coordinate swap `(k,i) <-> (i,k)` on the
   third leg. Exact application gives
   `(P (x) P (x) (P S)) M_2 = 2 A_pauli`; `P` and `S` are invertible over
   `Q`. Hence `A_pauli` is locally invertible equivalent over `Q` to `M_2`;
   tensor rank 7 (explicit 7-term Strassen decomposition verified exactly;
   lower bound cited from Shitov 2019 / Winograd 1971), and interval
   `[4,2^omega]`.
3. **Relation to the 4-party tensors.** Applying on the fourth leg the
   all-ones covector `(1,1,1,1)` sends `T_omega` exactly to the embedded
   3-party tensor `iota(A_omega)` (verified for both cocycles). The 4-party
   tensors `T_trivial, T_pauli` have exact tensor rank 16 (support 16 and
   max cut rank 16), `R~=16` for both, and `Q~ in [2,4]` for both.
4. **Conclusion.** Algebra type `C^4` versus `M_2(C)` is detected by the
   3-party multiplication tensor's exact rank (4 vs 7) and by the 3-party
   `R~` endpoint (`4` vs `2^omega`), but not by the 3-party `Q~` (4 vs 4)
   and not by the 4-party copied-output tensors' exact rank (16 vs 16),
   `R~` (16 vs 16), or any proved `Q~` distinction (`[2,4]` on both sides).

---

## 6. Theorem 5 — exact tensor powers

**Theorem 5.** For any `k`-tensor `T`, any bipartition cut `S`, and any
`n >= 1`: `rank_S(T^{otimes n}) = rank_S(T)^n` and
`|supp(T^{otimes n})| = |supp(T)|^n`. *Proof.* The `S`-flattening of
`T^{otimes n}` is a Kronecker product of `n` copies of the `S`-flattening of
`T` (with a permutation of rows and columns induced by the grouping of the
legs), and `rank(A (x) B) = rank(A) rank(B)`. Support multiplies because
all coefficients are products of nonzero coefficients. ∎ Consequently:
(i) `max_S rank_S(T) = |supp T|` implies `R(T^{otimes n}) = |supp T|^n =
R(T)^n` and `R~(T) = R(T) = max_S rank_S(T)`; (ii) `Q(T^{otimes n}) >=
Q(T)^n`; (iii) `Q(T^{otimes n}) <= min_S rank_S(T)^n`.

Exact square certificates (`results.json: tensor_powers`):

- `T_rect^{otimes 2}`: dims `(4,4,4,4)`, support 16, cut ranks
  `[4,4,16,4,16,4,4]` = squares of the `T_rect` ranks; max cut rank 16 =
  support 16, so `R(T_rect^{otimes 2})=16=4^2`.
- `T1_m1^{otimes 2}`: dims `(64,16,16,4)`, support 256, cut ranks
  `[64,64,64,4,16,16,16]` = squares of the `T1_m1` ranks; min cut rank 4 so
  `Q(T1_m1^{otimes 2}) = 4 = 2^2 = Q(T1_m1)^2` exactly.
- `T2_m1^{otimes 2}`: same dims and squared ranks; min cut rank 4 and max
  cut rank 64 = support 64, so `Q=4` and `R=64` exactly.

For the all-cuts-flat dims-4 tensors `OA_plus, OA_minus, T_trivial,
T_pauli`, cut ranks and support multiply, so `R(T^{otimes n})=16^n` for
every `n`, while `Q(T^{otimes n}) < 4^n` for every finite `n`: a
`<4^n>_4 <= T^{otimes n}` restriction would force invertible local maps
and every cut rank `4^n`, contradicting the `2|2` cut rank `16^n`.
Consequently `Q~ = sup_n Q(T^{otimes n})^{1/n}` remains in `[2,4]`; no
endpoint enhancement follows (audit D6 corrected the earlier false `4^n`
equality).
For `T_rect`, `supp = 4^n`, min cut rank `2^n`, max cut rank `4^n`, so
`R(T_rect^{otimes n})=4^n` and `Q(T_rect^{otimes n}) in [1,2^n]`.

---

## 7. Theorem 6 — quantum functional and support-functional bookkeeping

For every balanced catalog tensor and every singleton weighting `theta`,
CVZ Theorem 3.30/Corollary 3.31 gives the universal spectral point
`F^theta(T) = prod_i d_i^{theta_i}`. `results.json: quantum_functionals`
records the exact vertex values `d_i` and the uniform geometric-mean prime
exponents; for every pair the matched dims and singleton spectra give equal
singleton quantum values.

- `Delta_3, Delta_4, M_2, U_3`: all singleton values equal the 3 or 4
  (respectively 3), matching the exact `Q~`.
- `OA_plus/OA_minus`, `T_trivial/T_pauli`: dims `4^4`, so every singleton
  quantum functional has value 4; hence `Q~ <= 4` and `R~ >= 4`. The
  uniform value is `4` as an exact exponent vector (`2^2`).
- `T_rect/T_rect_conj`: dims `2^4`, singleton values all 2; hence
  `Q~ <= 2`.
- `T1_m/T2_m`: vertex values `4*2^m, 4, 4, 2,...,2`; minimum 2 (at any
  `D_r` cut), maximum `4*2^m` (at `A|rest`), matching the proved `Q~=2` and
  the `R~` lower endpoint.
- `D4/Q8`: singleton values all 8; `Q~ <= 8`, while `R~ >= 20` comes from
  the non-singleton `2|2` cut gauge point (rank 20), not from singleton
  quantum functionals.

*Scope warning.* For 4-party tensors non-singleton laminar upper quantum
functionals are not universal spectral points (BCFLN Theorem 3.1, Theorem
3.14, Claim D.3 for non-laminar orderings), and on all-cuts-flat tensors
their value equals `prod_b r_b^{theta_b} >= min_b r_b = 4` (for the OA and
twisted pairs), so they cannot improve the `Q~` upper bound below 4. This is
the structural reason why all constructive spectral points in the audited
class are blind on the all-cuts-flat pairs.

---

## 8. Theorem 7 — endpoint-separator criterion and GP1–GP8 scope

**Theorem 7(a) (endpoint criterion).** If `Q~(T) != Q~(S)` or
`R~(T) != R~(S)`, then there exists a universal spectral point `phi` with
`phi(T) != phi(S)`. *Proof.* The asymptotic spectrum `Delta` is compact in
the topology of pointwise convergence and `phi -> phi(T)` is continuous
(CVZ Theorem 1.1 / STR88; CVZ Proposition 1.6), so the minimum `Q~(T)` and
maximum `R~(T)` are attained by some universal spectral points. If
`Q~(T) < Q~(S)`, let `phi` attain `Q~(T)`. Every universal spectral point
satisfies `phi(S) >= Q~(S)`, so
`phi(T) = Q~(T) < Q~(S) <= phi(S)`. The case `R~(T) > R~(S)` is identical
with a maximiser; the remaining two cases swap `T` and `S`. ∎

**Theorem 7(b) (equal endpoints are not blindness).** If
`Delta(T)=Delta(S)=[Q~,R~]`, then the image of the continuous map
`phi -> (phi(T), phi(S))` from the connected spectrum `Delta` to `R^2` has
identical coordinate projections but need not be diagonal. Therefore equal
intervals block only the endpoint-difference certificate and do **not**
prove spectral blindness. Conversely, VZ26 Theorem 1.1 (and Figure 1)
identifies `Delta(T)` with the whole closed interval `[Q~(T),R~(T)]` for
every complex tensor `T`.

*Audit D7 note.* Contracting `T_alpha` with the all-ones functional on the
fourth leg produces the embedded 3-party `iota(A_alpha)`. Its 4-party
asymptotic subrank is 1 (trivial leg cut rank1), so restriction monotonicity
only gives `Q~(T_alpha)>=1`; it does not refine the `[2,4]` interval.

**Theorem 7(c) (GP realization scope).** For 3-party complex tensors,
round17_realize Theorem 2 turns every universal spectral point into an
admissible GP1–GP7 finite-metric geometric price on the induced pseudometric
with pair distances `delta(ab) in [0,1]`; GP8 (Euclidean mean-width
ordinary-sum equality) holds iff the pair-delta perimeter identity
`delta_01+delta_02+delta_12=2` holds. Hence a 3-party endpoint difference
yields a GP1–GP7 finite-metric price separator. For `k >= 4` parties no
such realization theorem is established in this round: the CVZ singleton
quantum-functional computation uses that every bipartition of 3 parties is a
singleton cut, and BCFLN Theorem 3.14 shows lower quantum functionals are
not universal spectral points outside the singleton regime. Therefore a
4-party endpoint difference would yield a universal-spectral-point separator
only, not a GP1–GP8 geometric-price implication, unless an independent
`n`-party realization is supplied. The source Euclidean spectral-flat price
`P_E` remains open (Round-16/17 source audit).

---

## 9. Theorem 8 — pair-by-pair interval ledger and scoped no-go

| pair | arity | `Q~` bounds | `R~` bounds | endpoint difference |
|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `4` / `4` | `4` / `2^omega` | iff `omega > 2` (open) |
| `Delta_3 / U_3` | 3 | `3` / `3` | `3` / `[3,3931/1000)` | iff `R~(U_3) > 3` (open) |
| `OA_plus / OA_minus` | 4 | `[2,4]` / `[2,4]` | `16` / `16` | only possible via `Q~` inside `[2,4]` (open) |
| `T_trivial / T_pauli` | 4 | `[2,4]` / `[2,4]` | `16` / `16` | only possible via `Q~` inside `[2,4]` (open) |
| `T_rect / T_rect_conj` | 4 | `[1,2]` / `[1,2]` (equal by conj.) | `4` / `4` | impossible (equal `Delta`) |
| `T1_m / T2_m` | `m+3` | `2` / `2` | `[4*2^m,2^{omega+m}]` / `4*2^m` | requires `R~(T1_m)>4*2^m`, implies `omega>2`; if `omega=2` impossible |
| `D4 / Q8` | 4 | `[2,8]` / `[2,8]` (equal by LU) | `[20,512]` / `[20,512]` (equal by LU) | impossible (all spectral points equal) |

**Theorem 8 (scoped no-go).** For all eight declared balanced matched-`B`
pair rows no pair has provably disjoint `Q~` or `R~` intervals; hence the
asymptotic subrank/rank interval method yields no unconditional universal
spectral point separator and no unconditional geometric price separator on
any declared pair. In particular:

- `Delta_4/M_2`: `Q~` equal (`4=4`); `R~` differs iff `2^omega > 4` iff
  `omega > 2`. Separator exists iff `omega > 2`; a GP1–GP7 finite-metric
  price separator exists iff `omega > 2` (round17_realize Theorems 2 and 4).
- `Delta_3/U_3`: `Q~` equal (`3=3`); `R~` differs iff `R~(U_3) > 3`.
  Since `R~(Delta_3)=3`, a universal spectral point separates `Delta_3` and
  `U_3` iff `R~(U_3) > 3`; and then a GP1–GP7 price separator exists by
  round17_realize Theorem 2. `omega > 2` implies `R~(U_3) > 3`
  (Alman–Li CCC 2026 Theorem 1.2); the converse is open.
- `T1_m/T2_m`: `Q~=2` on both sides for every `m >= 1`. Since
  `R~(T1_m) <= 2^{omega+m}` and `R~(T2_m) = 2^{m+2}`, if
  `R~(T1_m) > 4*2^m = 2^{m+2}` then `2^{omega+m} > 2^{m+2}`, hence
  `omega > 2`. So an endpoint difference implies `omega > 2`. If `omega=2`,
  `R~(T1_m) <= 2^{m+2}` meets the lower bound and `R~(T1_m)=R~(T2_m)`;
  more strongly, committed R17BALADV Theorem 3c shows every universal
  spectral point is equal on `T1_m,T2_m`. Whether `omega > 2` implies
  `R~(T1_m) > 4*2^m` (or even a separator) is open.
- `OA_plus/OA_minus` and `T_trivial/T_pauli`: `R~=16` on both sides exact;
  an endpoint difference is possible only via a `Q~` difference inside
  `[2,4]`; equality of `Q~` within each pair is not proved. No 4-party
  GP1–GP7 realization theorem is available.
- `T_rect/T_rect_conj`: conjugation invariance gives
  `Delta(T_rect_conj)=Delta(T_rect)`, so all endpoints agree (`R~=4`,
  `Q~ in [1,2]`); no endpoint separation is possible. A spectral separator
  would have to be a spectral point `phi` with `phi(T_rect) !=
  phi(conj T_rect)`, necessarily outside the conjugation-invariant
  constructive class `K` of Wave-4; existence is open.
- `D4/Q8`: exact local-unitary equivalence over `Q(sqrt(2),i)` (512
  entries, re-verified independently in `d4_q8_lu`) makes `phi(T_D4) =
  phi(T_Q8)` for every universal spectral point; no separator of any kind.

---

## 10. Open ledger and honest negatives

**Open problems.**

1. `omega > 2` (equivalently a `GP1–GP7` separator of `Delta_4` and `M_2`).
2. `R~(U_3) > 3` (equivalently a separator of `Delta_3` and `U_3`);
   `R~(cw_2)=3` would imply `omega=2`.
3. Exact `Q~(OA_plus), Q~(OA_minus), Q~(T_trivial), Q~(T_pauli)` in
   `[2,4]`, and whether `Q~` differs within either pair.
4. Exact `Q~(T_rect)` in `[1,2]` (`Q(T_rect)=1` exact; `Q~=2` open).
5. Whether `R~(T1_m) > 4*2^m`; exact rank `R(T1_m)` in
   `[4*2^m+1, 7*2^m]`.
6. Exact `R~(D4)=R~(Q8)` in `[20,512]` and exact tensor rank of order-8
   group tensors.
7. `GP1–GP8` finite-metric realization for `k >= 4` party spectral points.
8. Source Euclidean spectral-flat price `P_E` and the causal bridge.
9. Exotic universal spectral points inside equal intervals (ALP
   arXiv:2604.01386v2 Proposition 1.9/Theorem 3.22 gives nonconstructive
   points with no values on the declared pairs).
10. Complete classification of universal spectral points on `k >= 4`
    tensors.

**Honest negatives.** No unconditional `Q~` or `R~` endpoint difference; no
unconditional universal-spectral-point or geometric-price separator from the
interval method; exact `Q~` of the four flat 4-party tensors not determined
(sharply `[2,4]`); algebra type does not separate `Q~` of the multiplication
tensors or the 4-party copied-output tensors; equal intervals do not imply
blindness (except for the identical tensor, exact LU equivalence, and the
conjugation-invariance of the whole `Delta` set).

---

## 11. Sources with exact versions, URLs and theorem numbers (novelty audit)

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996.
   <https://arxiv.org/abs/1709.07851>. Used: Theorem 1.1 (spectral theorem);
   Proposition 1.6 (`Q~=min phi`, `R~=max phi`); Example 1.4 (gauge points,
   quoting Strassen 1988 Eq. 3.10); Definition 3.16 (lower quantum
   functional); Theorem 3.24 (`E^theta >= E_theta`); Theorem 3.30
   (`E^theta = E_theta` for singleton `theta`); Corollary 3.31 (singleton
   `F^theta=F_theta` universal spectral point); Theorem 5.3 / Corollary 5.7
   (asymptotic slice rank = min over singleton quantum functionals);
   Section 2.4 (oblique/support functionals).
2. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026).
   <https://arxiv.org/abs/2611.34664>. Used: Theorem 1.1 (path-connectedness
   and contractibility to every flattening rank); Figure 1 caption and
   Section 1 (`Delta(s)={h(s):h in Delta}=[Q~(s),R~(s)]` closed interval);
   Section 1 facts `Q~(<2,2,2>)=4`, `R~(<2,2,2>)=2^omega`, asymptotic
   rank/subrank not multiplicative, W asymptotic subrank `3*2^{-2/3}`
   (Strassen 1991 Theorem 6.7).
3. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used: Theorem
   3.8 (`Q~=min`, `R~=max`); Proposition 3.3 (extension); Eq. 3.10 (gauge
   points); Corollaries 6.7–6.8 (spectral-value interval `[4,2^omega]` at
   `<2,2,2>`).
4. **J. Alman, B. Li**, *Asymptotic Rank Speedup Theorems, Revisited*,
   arXiv:2605.21738v2 (23 Sep 2026), CCC 2026. Used: Theorem 1.2
   (`R~(cw_2)=3 => omega=2`); Theorem 1.3 (`R~(cw_2)<3.931`).
5. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026). <https://arxiv.org/abs/2604.18283>. Used: Theorem 3.1
   (upper/lower disagree for laminar non-singleton `theta`); Theorem 3.14
   (lower quantum functionals not universal spectral points outside the
   singleton regime); Claim D.3 (non-laminar upper quantum functionals not
   normalized); Definition 4.1 / Proposition 4.2 / Theorem 4.6 (`T_lq`);
   intro (single-bipartition upper quantum functional = flattening rank).
6. **K. Sakabe, M. L. Dogan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026),
   FOCS 2026. Used: Theorem 1.1 (`F_theta(t)=zeta^theta(t)`), Corollary I.2,
   Theorem I.3.
7. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026. Used: Theorem
   1.1 / Corollary 8.7; Proposition 1.9 / Theorem 3.22 (nonconstructive
   higher-mode spectral points); Corollary 1.8 / Theorem 3.9 (ACR
   minimisation).
8. **A. Wigderson, J. Zuiddam**, *Asymptotic spectra: theory, applications
   and extensions* (2025/2026), Theorem 4.16 (extension) and graph-tensor
   log-star-convexity (graph tensors lie in `T_lq`).
9. **V. Strassen** (1969) Numer. Math. 13, 354–356; **S. Winograd** (1971)
   Linear Algebra Appl. 4, 381–388; **Y. Shitov** (2019) Acta Math. 223,
   1–12: `R(M_2) <= 7`, `omega <= log_2 7`, and `R(M_2)=7`.
10. **V. Strassen**, *Degeneration and complexity of bilinear maps*,
    J. Reine Angew. Math. 443 (1993) 127–152, Theorem 6.7 (W asymptotic
    subrank, cited via VZ26).
11. **Committed Round-17 lane data used as data only (no imports):**
    `round17_cw` (`U_3 ~ D_{(1,1,1)}`, `R_C(U_3)=4`, `Q~_C(U_3)=3`,
    `Q_C(U_3)=2`, `R~(U_3) in [3,3.931)` range),
    `round17_fourparty` (`T1_m/T2_m`, ranks in `[4*2^m+1,7*2^m]`/`4*2^m`,
    `T_lq`), `round17_fourparty_nonflat` (twisted cocycle classification,
    rectangle conjugate pair, non-LU/non-GL invariants),
    `round17_spectral_exotic` (pair catalog, exact W/M2 intervals),
    `round17_balanced_adv` (flat matched-pair evaluation, Theorem 3c ratio
    `xi(T1_m)/xi(T2_m)=eta_xi(M_2)/4^{a_xi}` and `omega=2` blindness),
    `round17_spectral_adv2` (D4/Q8 exact unitary, class `K`),
    `round17_realize` (Theorem 2 GP1–GP7 realization for 3-party spectral
    points; Theorem 4/5 conditional separators),
    `round17_regular` (diagonal-pair criterion `Q~(T)<d or R~(T)>d`).

**Novelty comparison (no priority overclaim).** The audited sources supply
the asymptotic-spectrum duality, the interval theorem, the gauge points and
the quantum/support functionals. Web searches specifically for asymptotic
subrank/rank of AME tensors and of twisted group-cocycle tensors returned no
exact values (only the general bounds and the equivalence
`C[G]_cocycle ~ M_2(C)` for the Pauli twist). This lane contributes: exact
finite box-restriction and rank certificates for all declared pairs; exact
`R~` evaluations by rank/support squeezes; the sharp `Q~` intervals
`[2,4]` (OA/twisted), `[1,2]` (rectangle conjugate), `[2,8]` (D4/Q8);
the algebra-type comparison (`Q~=4` both, ranks 4 vs 7, `R~` endpoints 4 vs
`2^omega`); exact tensor squares; the endpoint-separator criterion and
scoped no-go/reduction ledger. No broad priority claim is made.

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round17_interval_subrank.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 hashes of the results
and of all owned source files (`__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`) plus
`tests/test_round17_interval_subrank.py`.
`tests/test_round17_interval_subrank.py` checks: schema/prefix/owner/round;
the claim ledger (9 columns, allowed statuses, owner/round, numeric ids);
no float / RNG / clock / sibling import in the lane modules and no float or
`Fraction(` leakage in the results JSON; manifest hashes against committed
files; deterministic rebuild equality with the committed JSON; and
independent recomputation of the catalog profiles, box-restriction
certificates, exact algebra identities (Fourier, Pauli, Strassen 7-term),
contraction identities, tensor squares, D4/Q8 unitaries, interval table
reductions, and open-ledger entries. Bounded exact computations are finite
certificates only and never promote a finite check to an asymptotic theorem.
