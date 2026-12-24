# Round-18 Wave-12 lane `round18_mm_border3` — exact rank/border rank/subrank/geometric rank of small matrix multiplication: exact `Q(M_{3,4,4}) = 8`, the infinite equality family `Q(M_{m,3,m}) = 2m`, and an asymptotic Koszul obstruction

Owner `round18-mm-border3` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MB3-` · lane directory
`experiments/round18_mm_border3/` · test file
`tests/test_round18_mm_border3.py`.

Commands:

```bash
python3 -m experiments.round18_mm_border3.run_all
python3 -m pytest -q tests/test_round18_mm_border3.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`
over `Q`, with integer-cleared certificates.  There is **no floating point, no
randomness, no wall clock, no third-party library and no sibling-lane import**
in `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`.  Committed sibling lanes were read
only as committed text/JSON/TSV, never imported or edited.  Bounded exact
computations carry declared caps and certify finite facts only; the
infinite-family construction theorem is proved symbolically in Section 3.

**Startup primary-literature verification (executed before lane files were
finalized).**  `web_search` response ids: **`my10qdcngpu23d`** (provider
rate-limit failure: Exa 429 / OpenAI blocked), **`my10y3jnstl2mw`** (search
locating KMZ/HEXAGON sources and distinguishing border from exact subrank),
**`my10zcp0teeeuo`** (novelty check on rectangular exact subrank and
`<m,3,m>`).  `fetch_content` response ids: **`my10ypen49vy52`** (CHL19
arXiv:1911.07981v1 abstract, verbatim), **`my10z0nbpm8mqi`** (KMZ20 Discrete
Analysis 2023:1 PDF), **`my10z19fddesqa`** (Wigderson–Zuiddam author PDF 2025,
Theorems 4.13/4.14/4.22 located via `get_search_content`), **`my10yzf1ur0tnb`**
(HEXAGON26 via `https://r.jina.ai/` proxy), **`my10yzydcpz6k6`** (Landsberg
arXiv:math/0407224v3 abstract).  Direct fetch of
`https://hexagonmath.org/2612.04515v1` failed with `getaddrinfo EAI_AGAIN`
(same DNS failure as committed siblings); two answer-mode PDF fetches returned
empty model responses and were replaced by readable-mode PDF fetches.
Automated search summaries were never used as evidence; one of them
miscomputed the quadratic upper bound at `(3,4,4)` as `10` (the correct
minimum over cyclic rotations is `8`, reached at middle dimension `3`).

Status labels: **proved** (self-contained symbolic/audited argument plus
exact lane certificates), **independently reproduced** (recomputed exact
certificate/citation check), **conjectural/open**, **refuted/negative** (exact
counterexample or scoped correction).

---

## 0. Short verdict

1. **NEW EXACT VALUE: `Q(M_{3,4,4}) = 8`, closing the open window `[7,8]`
   (Theorem 1, Section 2).**  Upper bound: the quadratic / integer-refinement
   bound at `(b,a,c)=(4,3,4)` gives `Q <= 8`.  Lower bound: an explicit
   rational restriction `<8>_3 <= M_{3,4,4}` given by eight `3x4`, eight
   `4x4` and eight `4x3` dual leg maps (canonical contraction equals
   `diag(8,1,2,2,4,20,35,56)`, all constants nonzero; integer-cleared
   certificate with max entry `42`).  By S3 leg symmetry all three distinct
   permutations `(3,4,4),(4,3,4),(4,4,3)` have exact subrank `8`.  The
   witness is genuinely non-coordinate (the committed exhaustive
   clean-coordinate-box maximum at `(3,4,4)` is `7`).

2. **NEW INFINITE FAMILY: `Q(M_{m,3,m}) = 2m` for every integer `m >= 3`
   (Theorem 2, Section 3).**  Upper bound: the binding cyclic rotation of the
   quadratic bound is `(m,3,m)` with value `(3+1)m^2/(2m) = 2m` (for `m >= 3`,
   `2m <= 3m(m+1)/(m+3)`).  Lower bound: a diagonal equality-case ansatz with
   `lambda_1(q) = 2^q`, `lambda_2(q) = 2q+1` and cycle pairs
   `(p,q) in {(p,p),(p,p+1 mod m)}` produces a rational restriction
   `<2m>_3 <= M_{m,3,m}`; every needed determinant and eigenvalue
   coincidence is proved nonzero for all `m >= 3` and verified exactly for
   `m = 3..8`.

3. **SHARPNESS AT `m = 2` (Section 3.4).**  `Q(M_{2,3,2}) = Q(M_{2,2,3}) = 3
   < 4 = 2m`; the binding quadratic rotation is `(2,2,3)`/`(3,2,2)` with value
   `18/5` (integer refinement `3`), an exhaustive search over all `C(12,3)`
   support triples finds a clean coordinate matching of size `3`, and the
   `m = 2` diagonal ansatz is singular.  Thus the family condition `m >= 3`
   is sharp.

4. **EQUALITY-CASE STRUCTURE (Theorem 3, Section 4).**  In the binding
   orientation `(4,3,4)` any size-8 restriction attains equality throughout:
   `t_i = u_i = n/b = n/c = 2` for all eight inputs; the three column
   subspaces of the X-leg are pairwise complementary 4-planes in an
   8-dimensional dual space (so the X-space is `{[P,Q,F_1P+F_2Q]}` with
   `F_1,F_2` invertible), likewise for the Y-leg; every `Z_l` is rank one
   `Z_l = c_l alpha_l`; and common eigenvalues satisfy
   `s_1 lambda_1 + s_2 lambda_2 = -1`.  The lane's witness realises this
   structure (`U_dims = [4,4,4]`, `U_pair_sum_dims = [8,8,8]`).

5. **ASYMPTOTIC SINGLE-KOSZUL OBSTRUCTION AND FINITE CAP CATALOGUE
   (Theorems 4–5, Section 5).**  For any 3-tensor with source leg `D_0` and
   target legs `D_1,D_2`, at every tensor power `k`, every subspace dimension
   `d <= D_0^k` and every `p`,
   `min(C(d,p)D_1^k, C(d,p+1)D_2^k)/C(d-1,p) <= d(D_1^k+D_2^k)/(d+1) < D_1^k+D_2^k`;
   its `k`-th root is at most `max(D_1,D_2)`.  Maximizing over source legs gives
   at most the largest leg dimension `L_max`.  For square `M_n` all legs are
   `n^2`, so **no sequence of single-Koszul bounds at any tensor power
   certifies `R~(M_n) > n^2`, and none can prove `omega > 2`**.  Finite caps
   reproduce `M_2: 6`, `M_3: 81/5 (ceil 17)`, `M_4: 30 < 31`,
   `M_5: 625/13 (ceil 49)`, `M_{3,4,4}: 176/7 (ceil 26)`,
   `M_{3,3,4}: 108/5 (ceil 22)`, `M_{5,3,5}: 75/2 (ceil 38)`.

6. **REFERENCE VALUES AND WINDOWS (Theorem 6, Section 6).**
   `Qbar_C(M_{m,3,m}) = GR_C(M_{m,3,m}) = 3m - 2` for `m >= 3`
   (`Qbar_C(M_{3,4,4}) = 10`), strictly between `Q = 2m` and the min-cut
   upper `3m`; `Q~(M_{3,4,4}) in [8,12]` (lower improved from `7` to `8`);
   `Q~(M_{m,3,m}) in [2m, 3m]`.  Over `Q` only `Q <= Qbar_Q <= GR_C` is
   recorded.

7. **HONEST NEGATIVES.**  No improvement for `Q(M_5)` (still `[12,14]`, own
   unconditional `[12,15]`), `R(M_3)` (still `[17,23]`), `R(M_4)` (still
   `[31,48]`), or border ranks.  No proof of `omega > 2` is given or claimed.
   No priority claim is made; the unrefereed HEXAGON26 note states the general
   exact subrank remains open and gives no rectangular equality example.

---

## 1. Definitions, fields, hypotheses and caps

- **Tensor convention.**  For positive integers `(b,a,c)` the matrix
  multiplication tensor
  `M_{b,a,c} = sum_{i<b, j<a, k<c} E^{b x a}_{ij} (x) E^{a x c}_{jk} (x) E^{c x b}_{ki}`
  has leg dimensions `(b a, a c, c b)`.  A trilinear evaluation uses
  `X in Hom(B,A)` (`b x a`), `Y in Hom(C,B)` (`a x c`), `Z in Hom(A,C)`
  (`c x b`) with `theta(X,Y,Z) = tr(Z X Y)`.  `M_n = M_{n,n,n}`.
- **Restriction witness.**  `<r>_3 <= M_{b,a,c}` iff there exist
  `X_0..X_{r-1}` in `Hom(B,A)`, `Y_0..Y_{r-1}` in `Hom(C,B)`,
  `Z_0..Z_{r-1}` in `Hom(A,C)` with `tr(Z_l X_i Y_j) = delta_{i j l}`.
  Equivalently the dual functionals `phi_l(F) = sum_{ij} (X_l)_{ij} F_{ij}`
  and cyclic analogues satisfy `(phi (x) psi (x) chi)(M_{b,a,c}) = <r>_3`.
  The lane checks this canonical contraction directly.
- **Subrank / rank / border quantities.**  `Q(T) = max{r : <r>_3 <= T}`,
  `R(T)` minimal number of rank-one summands, `Rbar`, `Qbar`, geometric rank
  `GR` per KMZ20 Section 1.1, `R~`, `Q~` asymptotic limits.
- **Quadratic / integer-refinement upper bound.**  Over every field,
  `Q(b,a,c) <= (a+1) b c / (b + c)`, minimized over the three cyclic
  rotations of `(b,a,c)`; for `s = a+1` and every integer `0 <= j <= a`,
  `s n <= b j(j+1) + c (s-j)(s-j-1)` (committed `round18_mm_rank_sandwich`
  Theorem 3 and Eq (2), auditing homeomorphic Lemma 3 of the unrefereed
  HEXAGON26 note).  The lane re-derives the arithmetic specialisation and
  does not re-prove the analytic recovery-time argument from scratch.
- **KMZ border subrank / geometric rank.**  Over an algebraically closed
  field, for `e <= h <= l`,
  `Qbar(<e,h,l>) = GR(<e,h,l>) = e h - floor((e+h-l)^2/4)` if `e+h >= l`,
  else `e h` (KMZ20 Theorem 3, fetched PDF `my10z0nbpm8mqi`).
- **Universal spectral points.**  `phi` restriction-monotone, additive under
  direct sum, multiplicative under tensor product, normalized
  `phi(<r>_3)=r`; `Q~ = min_phi phi`, `R~ = max_phi phi` (CVZ17/23,
  cited through committed siblings); gauge/flattening points are spectral
  points, so `Q~ <= Q` is NOT implied; the standard inequality is
  `Q(T) <= Q~(T) <= R~(T)` and `Q~(T) <= min(ab,ac,bc)` for `M_{b,a,c}`
  from the gauge upper bound on `Q~`.
- **Fields.**  Explicit witnesses and scalar upper bounds: over `Q` (hence
  `C` and every characteristic-0 field after clearing denominators); the
  quadratic/integer-refinement upper bound holds over every field per the
  committed theorem; KMZ border/GR values are over an algebraically closed
  field (`C`).  Exact `Qbar_Q` is open.
- **Declared caps** (`results.json.definitions.caps`, `core.CAPS`):
  family witnesses `m in {3,...,8}`; canonical rational contraction for all
  three leg permutations `m in {3,4,5,6}`; integer-cleared canonical
  certificate `m = 4`; Koszul caps for the 8 listed formats (`d` up to the
  leg dimension, at most `25`); exact algebraic inequality over
  `1 <= x,y <= 24` for six leg pairs and `k = 1..6`; square asymptotic cap
  rows `n in {2,...,6}`, `k in {1,...,6}`; exhaustive 3-subset enumeration
  for the `m = 2` exception (`C(12,3) = 220`).  The runner takes about
  1.4 s on the development host, far below the 120 s timebox.

---

## 2. Theorem 1 — exact `Q(M_{3,4,4}) = 8`

**Statement (proved).**  Over `Q` (hence over `C` and all characteristic-0
fields),
`Q(M_{3,4,4}) = Q(M_{4,3,4}) = Q(M_{4,4,3}) = 8`.
Previously the committed sibling windows were `[7,8]` for all three distinct
permutations of `(3,4,4)`.

**Upper bound `Q(M_{3,4,4}) <= 8`.**  For `(b,a,c) = (4,3,4)` the binding
cyclic rotation is the one with middle dimension `3`:
`(a+1)bc/(b+c) = 4*4*4/(4+4) = 8`.  Exact integer refinement (`s=4`,
`j=0..3`) gives `4n <= 4 j(j+1) + 4(4-j)(3-j)`, whose right side takes values
`48,32,32,48` at `j = 0,1,2,3`; hence `n <= 8`.  Exact arithmetic is
re-verified in `core.quadratic_upper(4,3,4) = 8` and
`core.integer_refinement_upper(4,3,4) = 8`.

**Lower bound `Q(M_{3,4,4}) >= 8` (self-contained explicit witness).**  Take
`m = 4` in the diagonal ansatz of Section 3: `lambda_1 = (1,2,4,8)`,
`lambda_2 = (1,3,5,7)`, pairs
`(0,0),(0,1),(1,1),(1,2),(2,2),(2,3),(3,3),(3,0)`, and solve
`s_1 lambda_1[q] + s_2 lambda_2[q] = -1` for the two `q`'s of each `p`.
Exact values:
`s_1 = (-2, 1, 1/6, 6)`, `s_2 = (1, -1, -1/3, -7)`,
`mu = (1/2, 1, 2, 7/6)`.
The construction builds
`X`-space basis matrices `X^{(p,1)} = E_{p,0} + s_1[p] E_{p,2}`,
`X^{(p,2)} = E_{p,1} + s_2[p] E_{p,2}` (`4 x 3`),
`Y`-space basis matrices `Y^{(q,1)} = E_{0,q} + lambda_1[q] E_{2,q}`,
`Y^{(q,2)} = E_{1,q} + lambda_2[q] E_{2,q}` (`3 x 4`) and rank-one
`Z^{(p,q)} = E_{q,p}` (`4 x 4`).  Writing the exact bilinear forms
`theta_{p,q}(X,Y) = tr(Z^{(p,q)} X Y)` in the parametrisation
`X = [P,Q,F_1P+F_2Q]`, `Y = (s,t,U_1s+U_2t)` gives the exact factorisation
`theta_{p,q} = beta_{p,q} (x) gamma_{p,q}` with
`beta_{p,q}(X) = P_p - (lambda_1[q]/lambda_2[q]) Q_p` and
`gamma_{p,q}(Y) = lambda_2[q] (s_1[p] t_q - s_2[p] s_q)`.
Because the `2 x 2` blocks of `beta` (indexed by the two `q` per `p`) have
nonzero determinant (distinct ratios `lambda_1/lambda_2`) and the `2 x 2`
blocks of `gamma` (indexed by the two `p` per `q`) have nonzero determinant
(distinct `mu`), the dual bases `X'_i`, `Y'_j` exist and satisfy
`tr(Z_l X'_i Y'_j) = delta_{i j l}`.

*Integer-cleared certificate for canonical `M_{3,4,4}`.*  Rotating the
`(4,3,4)` witness by `(X,Y,Z) -> (Y,Z,X)` gives the canonical `(3,4,4)`
orientation (`X'` is `3 x 4`, `Y'` is `4 x 4`, `Z'` is `4 x 3`).  Clearing
denominators per index gives exact integer maps with scales
`X: (1,1,2,2,4,4,7,7)`, `Y: (8,1,1,1,1,5,5,8)`, `Z: (1,...,1)` and
canonical contraction
`(phi (x) psi (x) chi)(M_{3,4,4}) = diag(8,1,2,2,4,20,35,56) (x) delta`
(`max |entry| = 42`).  All eight diagonal constants are nonzero, so
rescaling restores exact `<8>_3` over `Q`.  `core.family_exact_m4_integer_`
`certificate()` checks the canonical contraction exactly;
`core.family_restriction_certificate(4)` additionally verifies all three leg
permutations `(4,3,4),(3,4,4),(4,4,3)`.

**S3 orbit.**  Cyclic leg rotation `M_{b,a,c} ~ M_{a,c,b}` and the transpose
involution `M_{b,a,c} ~ M_{c,a,b}` (committed `round18_mm_rank_sandwich`
Section 3.1) generate all six permutations; the three distinct permutations
of `(3,4,4)` all have symbol 8.

**Relation to committed sibling claims.**  This result sharpens the committed
window `[7,8]` of `round18_mm_higher`/`round18_mm_frontier2`, which also
proved that exhaustive clean coordinate boxes max out at size `7` at
`(3,4,4)`.  There is no contradiction: our witness uses non-coordinate linear
combinations.  It also agrees with the (unrefereed) HEXAGON26 abstract, whose
stated square equality cases (`r = 1,3`) and "general exact subrank remains
open" do not contain a rectangular equality example.

---

## 3. Theorem 2 — the exact infinite family `Q(M_{m,3,m}) = 2m` (`m >= 3`)

### 3.1 Statement

**Theorem 2 (proved).**  For every integer `m >= 3`,
`Q(M_{m,3,m}) = 2m` over `Q` (hence over `C` and all characteristic-0
fields).  By S3 leg symmetry every permutation of `(m,3,m)` has subrank `2m`.

### 3.2 Upper bound

For `(b,a,c) = (m,3,m)` the three cyclic rotations give
`(3+1)m^2/(2m) = 2m`,
`(m+1)*m*3/(m+3) = 3m(m+1)/(m+3)` (twice, rotations `(m,m,3)` and
`(3,m,m)`).  The minimum is `2m` iff `2m <= 3m(m+1)/(m+3)`, i.e.
`2(m+3) <= 3(m+1)`, i.e. `m >= 3`.  Hence `Q(M_{m,3,m}) <= 2m` for all
`m >= 3`.  (Equivalently, integer refinement at `s = a+1 = 4` gives
`4n <= m j(j+1) + m (4-j)(3-j)`, whose values are `12m, 8m, 8m, 12m` at
`j = 0,1,2,3`, hence `n <= 2m`.)

### 3.3 Symbolic lower-bound construction

Fix `m >= 3` and work over `Q`.  Put
`lambda_1(q) = 2^q`, `lambda_2(q) = 2q + 1` for `q = 0,...,m-1`, and use the
`2m` index pairs `(p,q)` with `p = 0,...,m-1` and `q in {p, p+1 mod m}`.
For each `p`, `s_1[p], s_2[p]` are defined by the two compatibility equations
`s_1[p] lambda_1[q] + s_2[p] lambda_2[q] = -1` (`q = p, p+1 mod m`).

**Explicit solution and non-degeneracy.**  For `0 <= p <= m-2` (no wrap),

```
det_p = 2^p (1 - 2p) != 0,
s_1[p] = 2^{1-p} / (2p - 1),   s_2[p] = -1 / (2p - 1),
mu[p]  = -s_2[p]/s_1[p] = 2^{p-1}.
```

For `p = m-1` (wrap `q2 = 0`),

```
det_{m-1} = 2^{m-1} - 2m + 1 != 0      (m=3: -1; m=4: 1; m >= 4 positive),
s_1[m-1] = 2(m-1)/det_{m-1},   s_2[m-1] = (1 - 2^{m-1})/det_{m-1},
mu[m-1]  = (2^{m-1} - 1) / (2(m-1)).
```

All `s_1, s_2` are nonzero.  The ratios
`r_q = lambda_1[q]/lambda_2[q] = 2^q/(2q+1)` satisfy:
`r_p != r_{p+1}` for `0 <= p <= m-2` (equality would force `p = 1/2`), and
`r_{m-1} != r_0 = 1` (equality `2^{m-1} = 2m-1` fails at `m=3,4` and for
`m >= 4` by `2^{m-1} > 2m-1`).  The `mu` values satisfy: for
`q = 1..m-2` the two `p`'s `q, q-1` are both interior and
`mu[q] = 2^{q-1} != 2^{q-2} = mu[q-1]`; for `q = 0` the `p`'s are `0` and
`m-1`, and `mu[0] = 1/2 != (2^{m-1}-1)/(2(m-1))` (equality would give
`2^{m-1} = m`, false for `m >= 3`); for `q = m-1` the `p`'s are `m-2` and
`m-1`, and `mu[m-2] = 2^{m-3} != (2^{m-1}-1)/(2(m-1))` (equality would give
`2^{m-2}(3-m) = 1`, whose left side is `0, -4, <0` at `m = 3,4,m >= 5`).
Therefore every `2 x 2` block below is invertible for all `m >= 3`.

**Witness.**  Define the basis families (matrices over `Q`):
`X^{(p,1)} = E_{p,0} + s_1[p] E_{p,2}`, `X^{(p,2)} = E_{p,1} + s_2[p] E_{p,2}`
(`m x 3`), `Y^{(q,1)} = E_{0,q} + lambda_1[q] E_{2,q}`,
`Y^{(q,2)} = E_{1,q} + lambda_2[q] E_{2,q}` (`3 x m`), and
`Z^{(p,q)} = E_{q,p}` (`m x m`).  Write `X = [P,Q,F_1P+F_2Q]` with
`F_1 = diag(s_1)`, `F_2 = diag(s_2)`, and
`Y = (s, t, lambda_1 * s + lambda_2 * t)` row-wise.  Then
`theta_{p,q}(X,Y) = tr(Z^{(p,q)} X Y)` expands as

```
P_p s_q (1 + s_1 lambda_1) + P_p t_q (s_1 lambda_2)
+ Q_p s_q (s_2 lambda_1) + Q_p t_q (1 + s_2 lambda_2).
```

Since compatibility is exactly `1 + s_1 lambda_1 + s_2 lambda_2 = 0`, this
equals the rank-one product
`beta_{p,q}(X) gamma_{p,q}(Y)` with
`beta_{p,q}(X) = P_p - (lambda_1[q]/lambda_2[q]) Q_p` and
`gamma_{p,q}(Y) = lambda_2[q] (s_1[p] t_q - s_2[p] s_q)`.
On the `X`-basis the two `q`'s attached to `p` give rows
`(1, -r_q)` with determinant `r_{q1} - r_{q2} != 0`; on the `Y`-basis the two
`p`'s attached to `q` give rows whose determinant is proportional to
`s_1[p_1] s_1[p_2] (mu[p_1] - mu[p_2]) != 0`.  Hence the change-of-basis
blocks are invertible; let `X'_i`, `Y'_j` be the dual bases.  Then
`tr(Z_l X'_i Y'_j) = beta_l(X'_i) gamma_l(Y'_j) = delta_{i l} delta_{j l}
= delta_{i j l}`, and the `2m` matrices `Z_l = E_{q,p}` are distinct matrix
units, hence linearly independent.  Therefore `<2m>_3 <= M_{m,3,m}`.  ∎

**Remark (why `k = 2`, i.e. `a = 3`).**  The construction uses the
three-column relation `R = F_1 P + F_2 Q` (two free columns, one dependent
column: `a = 2t - 1` with `t = 2`).  It does not generalise verbatim to
`a = 2t - 1` with `t >= 3`; square odd `r >= 5` is blocked by the committed
odd-side graph obstruction (`round18_mm_rank_sandwich` Section 4).  General
`b != c` equality cases of the quadratic bound remain open.

### 3.4 Exact table and the `m = 2` exception

Exact finite verification (`core.family_witness` for `m = 3..8`,
`core.family_restriction_certificate` for all three leg orientations and
`m = 3..6`):

| `m` | format | `2m` | quadratic `(m,3,m)` | int. refinement | witness | `Q` | `Qbar_C = 3m-2` | `Q~` window | min cut |
|---:|---|---:|---:|---:|---|---:|---:|---|---:|
| 3 | `(3,3,3)` | 6 | `6` | 6 | verified | **6** | 7 | `[6,9]` | 9 |
| 4 | `(4,3,4)` | 8 | `8` | 8 | verified | **8** | 10 | `[8,12]` | 12 |
| 5 | `(5,3,5)` | 10 | `10` | 10 | verified | **10** | 13 | `[10,15]` | 15 |
| 6 | `(6,3,6)` | 12 | `12` | 12 | verified | **12** | 16 | `[12,18]` | 18 |
| 7 | `(7,3,7)` | 14 | `14` | 14 | verified | **14** | 19 | `[14,21]` | 21 |
| 8 | `(8,3,8)` | 16 | `16` | 16 | verified | **16** | 22 | `[16,24]` | 24 |

(`m = 3` recovers the known `Q(M_3) = 6`; `m = 4` is the target
`Q(M_{4,3,4}) = Q(M_{3,4,4}) = 8`.)

**`m = 2` exception (`core.m2_exception_data`).**  For `(b,a,c) = (2,3,2)`
the quadratic rotations are `4` at `(2,3,2)`, and `18/5` at `(3,2,2)` and
`(2,2,3)`; the minimum `18/5` gives integer bound `3`.  An exhaustive search
over all `C(12,3) = 220` triples of the support of `M_{2,2,3}` finds the
clean coordinate witness `{(0,0,0),(0,1,1),(1,0,2)}` of size `3` (verified by
`_clean_coordinate`), so `Q(M_{2,3,2}) = Q(M_{2,2,3}) = 3 < 4 = 2m`.  The
diagonal ansatz at `m = 2` returns `BX or BY singular`, consistent with the
strict inequality; the family condition `m >= 3` is sharp.

---

## 4. Theorem 3 — equality-case necessary structure at `(4,3,4)`

**Statement (proved, necessary conditions).**  Suppose
`<8>_3 <= M_{4,3,4}` with basis families `X_i, Y_j, Z_l` witnessing
`tr(Z_l X_i Y_j) = delta_{i j l}`.  Then, in the binding orientation
`(b,a,c) = (4,3,4)` (so `n = 8`, `a = 3`, `b = c = 4`):

1. **Recovery times.**  In the generic-basis argument behind the quadratic
   bound (committed `round18_mm_rank_sandwich` Theorem 3), equality in
   `n <= (a+1)bc/(b+c) = 8` forces equality in Cauchy-Schwarz for
   `Sigma_i t_i` and `Sigma_i u_i`, hence all `t_i` are equal and all `u_i`
   are equal, and `t_i + u_i = a+1 = 4`; therefore
   `t_i = u_i = n/b = n/c = 2` for all `i`.
2. **Three-subspace configuration.**  The column subspaces
   `U_j = span_p (X(x) v_j)_p` (`j = 1,2,3`) are `4`-dimensional and pairwise
   complementary in the `8`-dimensional dual space (`dim U_j = 4`,
   `dim(U_j + U_k) = 8`), so in the generic basis the X-space is
   `{[P,Q,F_1P+F_2Q] : P,Q in Q^4}` with `F_1,F_2` invertible; likewise the
   Y-space has the symmetric form.
3. **Rank-one `Z_l`.**  Every `Z_l` has rank `1`, `Z_l = c_l alpha_l`; the
   pairing `alpha_l X` and `Y c_l` has the induced rank-one structure with
   `dim(alpha_l X) = dim(Y c_l) = 2`.
4. **Eigenvalue compatibility.**  For each `l`, `alpha_l` and `c_l` are
   common eigenvectors of the dual endomorphisms with eigenvalues
   `(s_1,s_2)` and `(lambda_1,lambda_2)`, and the compatibility relation
   `s_1 lambda_1 + s_2 lambda_2 = -1` holds; conversely compatible pairs
   produce rank-one bilinear forms.

**Lane certificate.**  `core.family_witness(4)` verifies for the constructed
witness: `U_dims = [4,4,4]`, `U_pair_sum_dims = [8,8,8]`,
`Z_rank_one = true`, `span_ranks = [8,8,8]`,
`three_subspace_complementary = true`, and records
`lam1 = (1,2,4,8)`, `lam2 = (1,3,5,7)`, `s_1 = (-2,1,1/6,6)`,
`s_2 = (1,-1,-1/3,-7)`, `mu = (1/2,1,2,7/6)` (`results.json equality_case`).
The derivation of items 1–4 is the same as the equality analysis of the
committed `round18_mm_rank_sandwich` (which audits the unrefereed HEXAGON26
note); the rectangular `(b,a,c) = (4,3,4)` parametrisation and the explicit
eigenvalue solution are new to this lane.  The generic-basis Zariski-density
lemma is standard but not machine-formalised; the lane does not claim a full
classification of all size-8 witnesses.

---

## 5. Theorems 4–5 — single-Koszul caps and the asymptotic obstruction

### 5.1 Finite caps (`Theorem 4`, independently reproduced)

For `K_p(T): Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C` the rank-one rank
is `C(dim A - 1, p)` and rank semicontinuity gives
`Rbar(T) >= rank K_p(T)/C(dim A - 1, p)`; restricting the source leg to a
`d`-dimensional subspace replaces `dim A` by `d`.  Since rank is at most the
smaller matrix dimension, the single-Koszul cap for a format with source leg
`D_0` and target legs `D_1,D_2` is

```
cap(D_0; D_1, D_2) = max_{1 <= d <= D_0, 0 <= p < d}
    min( C(d,p) D_1, C(d,p+1) D_2 ) / C(d-1,p).
```

The certified bound for a chosen source leg is at most that orientation's
cap; the strongest single-orientation certificate uses the **largest** cap
over the three source legs.  Exact Fraction maximization
(`core.koszul_cap_single`, `core.koszul_cap_format`):

| format | leg dims | source-leg caps | best cap | ceil | consequence |
|---|---|---|---:|---:|---|
| `M_2` | `(4,4,4)` | `6, 6, 6` | `6` | 6 | `< 7 = Rbar(M_2)` |
| `M_3` | `(9,9,9)` | `81/5, 81/5, 81/5` | `81/5` | 17 | cannot strictly improve `Rbar >= 17` |
| `M_4` | `(16,16,16)` | `30, 30, 30` | `30` | 30 | **strictly `< 31 = 2n^2-1`** |
| `M_5` | `(25,25,25)` | `625/13, ...` | `625/13` | 49 | cannot improve `49` |
| `M_{3,4,4}` | `(12,16,12)` | `176/7, 45/2, 176/7` | `176/7` | 26 | own certificate 21, cap 26 |
| `M_{3,3,4}` | `(9,12,12)` | `108/5, 132/7, 132/7` | `108/5` | 22 | — |
| `M_{5,3,5}` | `(15,15,25)` | `75/2, 75/2, 375/13` | `75/2` | 38 | — |

These reproduce the committed values `6, 81/5, 30, 625/13` and
`176/7, 108/5` of `round18_mm_frontier2`/`round18_mm_higher`.  The cap is an
upper bound on what a single Koszul flattening can certify; it is not an
attainment theorem.

### 5.2 Asymptotic obstruction (`Theorem 5`, proved)

**Statement.**  Let `T` be a 3-tensor with source leg dimension `D_0` and
target leg dimensions `D_1, D_2`.  For every tensor power `k >= 1`, every
subspace dimension `d <= D_0^k`, every `p in {0,...,d-1}`, and with
`x = d - p >= 1`, `y = p + 1 >= 1`, we have

```
min( C(d,p) D_1^k, C(d,p+1) D_2^k ) / C(d-1,p)
  = d * min( D_1^k / x, D_2^k / y )
  <= d * (D_1^k + D_2^k) / (d + 1)
  <  D_1^k + D_2^k.
```

Consequently the `k`-th root of any single-Koszul lower bound on
`R(T^{tensor k})` is at most `(D_1^k + D_2^k)^{1/k} -> max(D_1, D_2)`.
Since `R~(T) = lim_k R(T^{tensor k})^{1/k}` and `R(T^{tensor k})^{1/k} >=
kappa_k^{1/k}`, any sequence of single-Koszul lower bounds certifies at most
`max(D_1,D_2)` for that orientation.  Maximizing over the three source-leg
orientations gives at most the largest leg dimension `L_max(T)`.  For square
`M_n` all legs are `n^2`, so the cap is `n^2`:

> **No sequence of single-Koszul-flattening lower bounds applied to any
> tensor powers of `M_n` can certify `R~(M_n) > n^2`; in particular no such
> argument can prove `omega > 2`.**

*Proof.*  `C(d,p)/C(d-1,p) = d/(d-p)` and
`C(d,p+1)/C(d-1,p) = d/(p+1)`.  Put `u = D_1^k/x`, `v = D_2^k/y`.  If
`u <= v` then `D_1^k y <= D_2^k x`; multiplying the desired inequality
`u <= (D_1^k+D_2^k)/(x+y)` by `x(x+y)` gives
`D_1^k(x+y) <= x(D_1^k+D_2^k)`, which is exactly `D_1^k y <= D_2^k x`.
The case `v <= u` is symmetric.  Hence
`min(u,v) <= (D_1^k+D_2^k)/(x+y)`, and multiplying by `d` with
`x+y = d+1` gives the middle inequality; `d/(d+1) < 1` gives the last.  ∎

*Exact checks.*  `core.koszul_asymptotic_checks` verifies the algebraic
inequality `min(b^k/x, c^k/y) <= (b^k+c^k)/(x+y)` by exact integer
cross-multiplication for six leg pairs, `k = 1..6`, and `1 <= x,y <= 24`;
and verifies `cap_k <= 2 n^{2k}` from the square closed form
(`2n^{2k}-2` for `n^k` even, `2n^{4k}/(n^{2k}+1)` for `n^k` odd) for
`n = 2..6`, `k = 1..6`.  Note this does not affect the finite bound
`Rbar(M_n) >= 2n^2 - n`: its `k`-th power root `(2n^{2k}-n^k)^{1/k}` also
tends to `n^2`.

*Scope (honest).*  The obstruction covers single Koszul flattenings (any
`p`, any linear source subspace, any tensor power, any leg orientation).
It does **not** rule out border-apolarity methods, the substitution method,
other Young/representation-theoretic flattenings, or combinations of several
distinct flattenings, and it does not address `omega = 2` versus `omega > 2`
beyond excluding this particular method family.

---

## 6. Theorem 6 — border subrank, geometric rank and `Q~` windows

For `m >= 3`, sorting `(m,3,m)` gives `(e,h,l) = (3,m,m)` with
`e+h = m+3 >= m = l`; KMZ20 Theorem 3 gives

```
Qbar_C(M_{m,3,m}) = GR_C(M_{m,3,m}) = 3m - floor((3+m-m)^2/4) = 3m - 2.
```

Hence `Qbar_C(M_{3,4,4}) = 10` and the exact single-copy chain over `C` is

```
Q(M_{m,3,m}) = 2m  <  Qbar_C = GR_C = 3m - 2  <  min cut = 3m  (m >= 3),
```

e.g. `6 < 7 < 9` at `m = 3` and `8 < 10 < 12` at `m = 4`.  The upper bound
`Q~(M_{m,3,m}) <= 3m` is the min-cut/gauge flattening value
`min(ab,ac,bc)`; combined with `Q <= Q~` this yields
`Q~(M_{m,3,m}) in [2m, 3m]`, in particular
`Q~(M_{3,4,4}) in [8,12]` (lower bound improved from `7` to `8`).  Exact
`Q~(M_{b,a,c})` for non-square formats remains open.  Over `Q` only
`Q <= Qbar_Q <= GR_C` is available; exact `Qbar_Q(M_2)` remains open in
`[2,3]` (KMZ formula is over algebraically closed fields).

---

## 7. Honest negatives, open ledger and residual risks

**Honest negatives.**

1. No proof of `omega > 2`; no improvement to asymptotic rank exponents.
2. No improvement for `Q(M_5) in [12,14]` (own unconditional `[12,15]`), no
   new `M_5` witness or odometer; no improvement for `R(M_3) in [17,23]`,
   `R(M_4) in [31,48]`, or border ranks `Rbar(M_3) in [17,23]`,
   `Rbar(M_4) in [29,48]`.
3. The upper bound `Q(M_{3,4,4}) <= 8` (and the family upper bound `2m`)
   uses the quadratic / integer-refinement theorem from committed
   `round18_mm_rank_sandwich`, which audits the unrefereed AI-generated
   HEXAGON26 note.  The lower-bound witness `<8>_3 <= M_{3,4,4}` is
   unconditional and self-contained, so the exact value is only as strong
   as the upper-bound theorem.
4. The family theorem covers only `k = 2` (`a = 3`); general `a = 2k-1`
   (`k >= 3`) and general `b != c` equality cases are open.  The `m = 2`
   ansatz is singular and `Q(M_{2,3,2}) = 3 < 4` is a genuine exception.
5. The equality-case conditions of Theorem 3 are necessary conditions for
   the binding orientation only; they are not a full classification and do
   not by themselves prove non-existence of other witnesses.  The
   generic-basis Zariski-density lemma is cited, not formalised.
6. The clean-coordinate-box maximum `7` at `(3,4,4)` is cited from
   committed `round18_mm_higher`/`round18_mm_rank_sandwich` (not re-run
   here); our size-8 witness is non-coordinate, illustrating basis
   dependence.
7. KMZ border/geometric rank values are over `C`; exact `Qbar_Q` is open.
8. The asymptotic Koszul obstruction excludes only single Koszul
   flattenings; other border-rank methods remain open.
9. No priority or novelty claim beyond the bounded provenance audit; the
   direct hexagonmath.org fetch failed (DNS) and the proxy text was used.

**Open ledger** (`results.json honest_negatives.open_ledger.open_items`):
`omega > 2`; exact `Q(M_5)`; `Q(M_7)`, `Q(M_8)` and `Q(M_r)` for `r >= 5`;
`Q(M_{3,3,5}) in [6,7]`; general rectangular equality cases with `b != c`;
exact `Q~` for non-square formats (`Q~(M_{3,4,4}) in [8,12]`); exact
`R(M_3)`, `R(M_4)`, border ranks; `Qbar` over `Q`; whether equality at
`b = c`, `a = 2k-1`, `k >= 3` is attainable.

**Residual risks.**  (i) The quadratic upper bound relies on the audited
recovery-time argument from an unrefereed source; a hidden gap there would
affect the exactness of `Q(M_{3,4,4})` and the family (the lower-bound
witnesses and the asymptotic Koszul obstruction are independent).
(ii) Novelty search is bounded (rate limits, DNS failure); absence of a
found prior statement of `Q(M_{3,4,4}) = 8` or `Q(M_{m,3,m}) = 2m` is not a
proof of novelty.  (iii) Finite exact checks certify only finite cases;
the infinite family relies on the symbolic proof of Section 3.3.  (iv) The
integer certificate uses per-index scalings with diagonal constants
`(8,1,2,2,4,20,35,56)`; over positive characteristic dividing one of these
constants this particular certificate degenerates (all statements are over
`Q`/characteristic 0).  (v) KMZ values are over `C`.

---

## 8. Bounded novelty comparison (no priority)

Prior literature or committed siblings contain: the quadratic/recovery-time
subrank bound and its integer refinement (HEXAGON26, audited in committed
`round18_mm_rank_sandwich`); the exact values `Q(M_2)=2`, `Q(M_3)=6`,
`Q(M_4)=9`; the committed clean-coordinate-box maxima `2,6,9,12` for
`n=2..5` and `7` at `(3,4,4)`; the open windows `[7,8]` for `(3,4,4)` and
`[12,14]` for `M_5`; the KMZ border-subrank/geometric-rank formula; `Q~(M_n)
= n^2`; the finite Koszul caps `6, 81/5, 30, 625/13`; and the rank/border
rank brackets `R(M_2)=7`, `R(M_3) in [17,23]`, `R(M_4) in [31,48]`.  The
unrefereed HEXAGON26 note states square equality precisely at `r = 1,3` and
says the general exact subrank remains open; its abstract contains no
rectangular equality example.  This lane contributes: (i) the exact value
`Q(M_{3,4,4}) = 8` with an explicit rational/integer restriction witness and
the closure of the `[7,8]` windows; (ii) the infinite family
`Q(M_{m,3,m}) = 2m` for all `m >= 3` with a symbolic proof and exact finite
certificates; (iii) the sharp `m = 2` exception; (iv) the equality-case
necessary structure for `(4,3,4)`; (v) the asymptotic single-Koszul
obstruction for all 3-tensors and all tensor powers (in particular no
single-Koszul proof of `omega > 2`); (vi) the related `Q~` window
improvement `[8,12]` and reference `Qbar_C` chain for the family.

---

## 9. Sources with exact versions, URLs, theorem numbers, response ids

1. **KMZ20** — Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam,
   *Geometric Rank of Tensors and Subrank of Matrix Multiplication*,
   Discrete Analysis 2023:1, 25 pp. (received 23 July 2020, revised 6 Jan
   2022, published 27 Apr 2023), DOI `10.19086/da.73322`,
   arXiv:2002.09472v3 (26 Apr 2023),
   <https://arxiv.org/abs/2002.09472>.  Readable PDF fetched
   **`my10z0nbpm8mqi`**.  Used: **Theorem 1** `Q(T) <= GR(T) <= SR(T)`;
   **Theorem 2** `Qbar(T) <= GR(T)`; **Theorem 3** (body Theorem 6.1)
   `Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h >= l`,
   else `eh`; Section 1.4 monotonicity/additivity/`I_1` value.  Only the
   formula for `Qbar_C/GR_C` reference values is used.
2. **WZ25** — Avi Wigderson, Jeroen Zuiddam, *Asymptotic spectra: theory,
   applications and extensions*, author final PDF dated August 5, 2025,
   Bull. Amer. Math. Soc., DOI `10.1090/bull/1880`,
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>.
   Readable PDF fetched **`my10z19fddesqa`**; Theorem locations confirmed via
   `get_search_content`: **Theorem 4.13** (direct sum theorem, Strassen
   [Str88]) `eR(sum_i MM_{n_i}) = sum_i eR(MM_{n_i})`; **Lemma 4.14**
   `phi(MM_m) = phi(MM_2)^{log_2 m}`; **Theorem 4.22** (Strassen [Str87])
   verbatim: "For every m in N, eQ(MM_m) = m^2. In particular, eQ(MM_2)=4."
3. **CHL19** — Austin Conner, Alicia Harper, Joseph M. Landsberg, *New lower
   bounds for matrix multiplication and the 3x3 determinant*, Forum of
   Mathematics, Pi 11 (2023) e17, DOI `10.1017/fmp.2023.14`,
   arXiv:1911.07981v1 (18 Nov 2019), <https://arxiv.org/abs/1911.07981>.
   Abstract fetched **`my10ypen49vy52`**: "(ii) prove
   Rbar(M_{<223>}) = 10 and Rbar(M_{<233>}) = 14 ... (iii) prove
   Rbar(M_3) >= 17 ... (iv) prove Rbar(det_3) = 17".  Used only for the
   cited lower bound `Rbar(M_3) >= 17`; the target `R(M_3)` bracket
   `[17,23]` is unchanged.
4. **LANDSBERG06** — J. M. Landsberg, *The border rank of the multiplication
   of two by two matrices is seven*, J. Amer. Math. Soc. 19(2) (2006)
   447–459, arXiv:math/0407224v3 (5 Apr 2006),
   <https://arxiv.org/abs/math/0407224>.  Abstract fetched
   **`my10yzydcpz6k6`**: "I show that 2x2 matrices cannot be approximately
   multiplied using less than seven multiplications."  Used as context for
   `Rbar(M_2)=7` and cited `R >= 2 dim A - 1` lower bounds; not re-proved.
5. **HEXAGON26** — George Vengrovski (submitting contributor; AI-generated,
   OpenAI Codex; no separate human verification reported), *A quadratic bound
   for the exact subrank of matrix multiplication*, `hexagon:2612.04515v1`
   (v1, 20 Dec 2026, 7 pages), <https://hexagonmath.org/2612.04515v1>.
   Direct fetch failed (`getaddrinfo EAI_AGAIN`); proxy fetch via
   `https://r.jina.ai/` response id **`my10yzf1ur0tnb`**.  Abstract/version
   text: "Over every field, a product of shape b x a by a x c yields at most
   (a+1)bc/(b+c) such products.  At square side r this gives r(r+1)/2, with
   equality precisely at r = 1,3. ... This gives Q_4 = 9 over every field ...
   The general exact subrank remains open."  Used as provenance for the
   quadratic upper bound (audited/re-derived in committed
   `round18_mm_rank_sandwich`); flagged unrefereed.
6. **STRASSEN69** — Volker Strassen, *Gaussian elimination is not optimal*,
   Numer. Math. 13 (1969) 354–356, DOI `10.1007/BF02165411`.  Context for
   `R(M_2) <= 7`; certificate verified in committed siblings, not here.
7. **VVWXZ24** — V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, *New Bounds
   for Matrix Multiplication: from Alpha to Omega*, SODA 2024,
   arXiv:2307.07970v2, DOI `10.1137/1.9781611977912.134`.  Context only for
   `omega <= 2.371552`; no rank/omega improvement is claimed here.
8. **CVZ17/23** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in
   the asymptotic spectrum of tensors*, STOC 2018 / J. Amer. Math. Soc. 36
   (2023), arXiv:1709.07851v3.  Gauge/flattening spectral points and
   `Q~=min_phi phi`, `R~=max_phi phi`; cited through committed siblings.
9. **Committed sibling lanes read only as text/JSON/TSV (never imported or
   edited):** `round18_mm_frontier2`, `round18_mm_higher`,
   `round18_mm_asymptotic2`, `round18_mm_rank_sandwich`,
   `round18_mm_connection`, `round18_mm_audit`, `round18_mm_decouple`.

**Search caveats.**  `my10qdcngpu23d` failed (Exa 429 / OpenAI blocked);
`my10y3jnstl2mw` and `my10zcp0teeeuo` were used only for locating sources
and for a bounded novelty check.  A search summary miscomputed the
`(3,4,4)` quadratic upper bound as `10` (it is `8` at middle dimension `3`);
only verified arithmetic in `core.py` is used as evidence.

---

## 10. Deterministic reproduction and test coverage

`python3 -m experiments.round18_mm_border3.run_all` writes canonical sorted
`data/results.json` (integers/bools/strings/lists/dicts only; no floats and
no `Fraction(` text) and `manifest.json` with SHA-256 of `results.json`, all
six owned source files (`__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`) and
`tests/test_round18_mm_border3.py`.  Runner runtime is about 1.4 s.

`tests/test_round18_mm_border3.py` checks: results schema/prefix/owner/
round/command, manifest hashes against committed files, deterministic
rebuild equality, claims ledger schema (9 columns, 12 claims, numeric ids,
allowed statuses, owner/round), hygiene (no float/RNG/clock/third-party/
sibling imports, no `Fraction(` in results), all 9 declared checks passing,
and independent recomputation of: the family witness delta identity and
3-subspace configuration for `m = 3..8`; canonical contractions for all
three leg permutations and `m = 3..6`; the canonical `M_{3,4,4}` integer
certificate `diag(8,1,2,2,4,20,35,56)`; exact `Q(M_{m,3,m}) = 2m` rows and
`Qbar_C = 3m-2`; the `m = 2` exception and clean coordinate witness; the
Koszul caps and target-to-committed values; the asymptotic Koszul inequality
and square caps; the target ledger (`Q(M_{3,4,4}) = 8`, unchanged `M_5`,
`R(M_3)`, `R(M_4)`, no `omega > 2`); and provenance/prefix records.
Bounded exact computations certify finite facts only and are never promoted
to unbounded theorems.
