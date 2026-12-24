# Round-18 Wave-9 lane `round18_mm_higher` — exact higher matrix-multiplication bounds: closed-form Koszul caps, asymptotic quadratic = gauge, squared-format subrank and candidate spectral no-gos

Owner `round18-mm-higher` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MMH-` · directory `experiments/round18_mm_higher/` ·
test file `tests/test_round18_mm_higher.py`.

Commands:

```bash
python3 -m experiments.round18_mm_higher.run_all
python3 -m pytest -q tests/test_round18_mm_higher.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` and
exact GF(2) bitset ranks.  There is **no floating point, no randomness, no
wall-clock value and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.  Bounded
exact computations have declared caps and certify finite facts only; no finite
search is promoted to an asymptotic theorem.  Committed sibling lanes were read
only as committed text/JSON/TSV and never imported or edited.

**Startup primary-literature verification (executed before lane files were
finalized).** `web_search` response ids: `my0zt91faeeelo`, `my0zt9nzlyriuz`.
`fetch_content` response ids: `my0ztcqdnolmiy` (KMZ20 arXiv:2002.09472v3
abstract), `my0ztcwn6r4e0f` (Landsberg–Ottaviani arXiv:1112.6007v3 abstract),
`my0ztcmpjm22in` (VVWXZ24 arXiv:2307.07970v2 abstract),
`my0ztd1ji8lzx7` (DPS arXiv:2506.13242v7 abstract), `my0zteuhj31ywe` (CHL19
arXiv:1911.07981v1 abstract), `my0ztepq6xbisk` (CLVW20 arXiv:1809.08185v3
abstract), `my0ztfdukgvja8` (hexagon 2612.04515v1 via `r.jina.ai` proxy),
`my0zth7qghvrbe` (Wigderson–Zuiddam 2025 final PDF; Theorem 4.22 quote located),
`my0ztixprdtgm1` (VZ26 arXiv:2611.34664v1 abstract), `my0ztlcmhuq4bp`
(Landsberg arXiv:math/0407224v3 abstract).  Direct fetch of
`https://hexagonmath.org/2612.04515v1` failed (`getaddrinfo EAI_AGAIN`), the
same DNS failure recorded by the committed audit sibling; the proxy text was
used and the caveat is preserved in `results.json`.

Status labels: **proved** (self-contained symbolic/audited argument plus exact
lane certificates), **independently reproduced** (named external/committed exact
value recomputed here), **conjectural/open**, **refuted** (explicit exact
counterexample).  No priority over cited literature or committed sibling lanes
is claimed.  **No proof of `omega > 2` is given or claimed.**

---

## 0. Short verdict

1. **Closed-form Koszul dimension cap (Theorem H1, Section 3).**  For every
   `n >= 2`, over every leg-0 subspace of dimension `d <= n^2`, every `p` and
   all three leg orientations,

   ```
   max min( C(d,p) dimB, C(d,p+1) dimC ) / C(d-1,p)
       = 2 n^2 - 2            (n even)
       = 2 n^4 / (n^2 + 1)    (n odd).
   ```

   Exact verification for `n = 2..10` reproduces the committed special values
   (`6, 81/5, 30, 625/13`) and extends them.  Consequence: a single Koszul
   flattening can certify at most `2n^2 - 2` (even `n`) or `2n^2 - 1` (odd `n`,
   ceiling), never `2n^2` and never strictly above `2n^2 - 1`.  For even `n` the
   ceiling is strictly below the elementary rank lower bound `2n^2 - 1`.

2. **Exact subspace certificate and cap catalogue (Theorem H2, Section 3).**
   An exhaustive search over all `2^12 = 4096` 0/1 `3 x 4` leg-0 projections
   (`2520` full-rank) finds `P = [[0,0,0,1],[0,1,1,0],[1,0,0,0]]` with
   `rank_gf2 K_1(P M_2) = 12 = min matrix dimension`, certifying
   `Rbar(M_2) >= 12/2 = 6 = 2n^2 - n` over `C`.  Exact Koszul caps are computed
   for 16 formats including `(3,4,4)` `176/7` (ceil 26), `(9,16,16)` `35328/89`
   (ceil 397), `(3,3,5)` `27`, `(4,4,9)` `135/2`, `(6,8,8)` `768/7`,
   `(9,12,16)` `1664/5`.

3. **Asymptotic quadratic bound = gauge point (Theorem H3, Section 4).**  For
   every positive integer format `(b,a,c)`, the quadratic / integer-refinement
   upper bound degenerates under tensor powers to the min-cut gauge point:

   ```
   lim_k [ min_cyclic ( (m^k+1) u^k v^k / (u^k + v^k) ) ]^{1/k}
       = a b c / max(a,b,c) = min(ab, ac, bc).
   ```

   Hence finite quadratic improvements over the gauge upper bound are
   integrality effects only and cannot improve `Q~` upper bounds.  Verified
   exactly (limit = min cut for 10 formats; exact integer sandwich inequalities
   for `k = 1..4`).

4. **New finite rectangular subrank values (Theorem H4, Section 4).**
   `Q(M_{2,2,5}) = 4`, `Q(M_{2,2,6}) = 4`, `Q(M_{2,3,5}) = 5`,
   `Q(M_{2,3,6}) = 6`, `Q(M_{2,4,5}) = 6` over every field (explicit clean
   coordinate matching matching the exact integer-refinement upper bound), and
   the new open window `Q(M_{3,3,5}) in [6,7]` (matching of size 6, upper 7).
   Standard square witnesses `Q(M_r) >= 3(r-1)` verified for `r = 2..8`;
   `Q(M_2)=2, Q(M_3)=6, Q(M_4)=9` re-verified; `Q(M_{3,4,4}) in [7,8]` with an
   explicit 7-witness and no size-8 witness found in the bounded search.

5. **Squared/composite format subrank sharpening (Theorem H5, Section 4).**
   Tensor-power supermultiplicativity `Q(M_{b,a,c} (x) M_{d,e,f}) >= Q(M_{b,a,c})
   Q(M_{d,e,f})` improves lower bounds strictly over the pure `3(n-1)`
   coordinate matching / committed tables: `Q(M_9) in [36,45]` (cited sharpening
   44; was `[24,44]`), `Q(M_16) in [81,135]` (was `[45,135]`),
   `Q(M_25) in [144,325]` (cited 324; was `[72,324]`),
   `Q(M_64) in [729,2079]` (was `[189,2079]`),
   `Q(M_32) in [189,527]` (was `[93,527]`), `Q(M_12) in [54,77]`,
   `Q(M_15) in [72,119]`, `Q(M_18) in [90,170]`, `Q(M_20) in [108,209]`,
   `Q(M_24) in [135,299]`, `Q(M_27) in [216,377]`, `Q(M_36) in [324,665]`,
   `Q(M_48) in [486,1175]`, `Q(M_81) in [1296,3320]`.  Squared/product
   rectangular windows: `(4,4,9) [9,13]`, `(4,9,16) [16,28]`,
   `(9,9,16) [36,57]`, `(9,16,16) [49,80]`, `(6,8,8) [14,27]`,
   `(8,8,12) [27,42]`, `(9,12,16) [42,68]`.

6. **Rank certificates, rank-product catalogue and refuted lower candidate
   (Theorems H6–H7, Section 5).**  Strassen's 7-term decomposition equals `M_2`
   exactly over `Z`; its Kronecker square is an exact 49-term `M_4`
   decomposition.  Cited `R(M_3)<=23` (Laderman/CBH) and `R(M_4)<=48` (DPS
   rational) leave the committed brackets `[17,23]` and `[31,48]` unchanged.
   Rank-product upper bounds improve the naive `n^3`: `R(M_6)<=161`,
   `M_8<=336`, `M_9<=529`, `M_12<=1104`, `M_16<=2304`, `M_24<=7728`,
   `M_32<=16128`, `M_64<=110592`, `M_81<=279841`.  Candidate rank-product
   `omega` bounds are strictly weaker than the literature:
   `omega < 17/6` (from 7), `< 20/7` (from 23), `< 14/5` (from 48).
   **Refuted candidate:** `R~(M_2)=2^omega <= 2^{74111/31250} < 7 = R(M_2)`
   (exact `2^74111 < 7^31250`), so `R~(M_2) < R(M_2)` and
   `R(T^{tensor k}) >= R(T)^k` fails for all sufficiently large `k`; also
   `R(M_4) <= 48 < 49 = R(M_2)^2` (cited 48).  `M_2` chain:
   `Q=2 < Qbar_C=3 < Q~=4 <= R~=2^omega < 7 = R = Rbar`.

7. **Candidate invariant / spectral no-gos (Theorem H8, Section 6).**  Gauge
   `dim W` is a universal spectral point but blind on matched flat pairs.
   Slice `maxrank` is additive/multiplicative/monotone but **not normalized**
   (`maxrank(Delta_r)=1 != r`) though it separates (`n^2` vs `1`).  `rho_1` is
   normalized/additive/multiplicative but **not monotone**
   (`Delta_2 <= M_2` while `rho_1(Delta_2)=2 > 0 = rho_1(M_2)`) though it
   separates (`n^2` vs `0`).  Normalized Koszul ratio functionals `rho_p^K`
   (`p=1,2`) are `4` on `Delta_4` but fail multiplicativity
   (`p=1`: `(16/3)^2 = 256/9 != 256/15`; `p=2`: `256/9 != 128/7`) and
   additivity (`p=1`: `64/7 != 32/3`; `p=2`: `208/21 != 32/3`); `p=0` is the
   gauge point.  `GR` and `Qbar` are not spectral points
   (`GR(M_2)=3 < 4=Q~(M_2)`, `GR(M_2)^2=9 != 12=GR(M_4)`).  Class K (gauge +
   singleton quantum functionals) is blind on `Delta_{n^2}/M_n` for `n=2..6`.

8. **Asymptotic sandwiches and `omega > 2` equivalence (Theorem H9, Section
   7).**  `Q~(M_n)=n^2` exactly (WZ25 Theorem 4.22, fetched);
   `R~(M_{2^k})=2^{k omega}`.  With `omega <= 74111/31250` exact integer
   brackets give `R~(M_n) in [n^2, U_n)` for `U_n = 6, 14, 27, 46, 71, 101,
   139, 184, 236, 718, 2067, 3712, 19207, 33580` at `n = 2,3,4,5,6,7,8,9,10,
   16,25,32,64,81`.  For the matched flat pair `Delta_{n^2}/M_n` a universal
   spectral separator exists iff `R~(M_n) > n^2`, which for `n = 2^k` is
   equivalent to `omega > 2` and for general `n` is conditional on
   `R~(M_n) = n^omega`.  Rectangular `Q~` windows `[lower, min(ab,ac,bc)]`
   recorded.  **No proof of `omega > 2` is given or claimed.**

9. **Honest no-go on the four committed targets (Section 8).**  No improvement
   was found for `Q(M_5) in [12,14]` (own unconditional `[12,15]`),
   `Q(M_{3,4,4}) in [7,8]`, `R(M_3) in [17,23]`, `R(M_4) in [31,48]`.  The
   exact Koszul caps block single-flattening improvements of the rank lower
   bounds (`M_4` cap `30 < 31`; `M_3` ceiling `17`; `M_5` ceiling `49`).

---

## 1. Definitions, fields, hypotheses and caps

- **Tensors.** `T in V_0 (x) V_1 (x) V_2`; restriction `S <= T` iff
  `S = (A_0 (x) A_1 (x) A_2) T`; single-copy rank `R`, subrank `Q`, border
  rank `Rbar`, border subrank `Qbar`; asymptotic
  `R~(T)=lim_n R(T^{tensor n})^{1/n}`, `Q~(T)=lim_n Q(T^{tensor n})^{1/n}`.
  `Delta_r = <r>_3 = sum_{j=0}^{r-1} e_j^{tensor 3}`.
- **Matrix multiplication tensor.**
  `M_{b,a,c} = sum_{i in [b], j in [a], k in [c]} E_{ij}^{b x a} (x)
  E_{jk}^{a x c} (x) E_{ki}^{c x b}` with leg labels `(i,j)->i*a+j`,
  `(j,k)->j*c+k`, `(k,i)->k*b+i` and leg dimensions `(ba, ac, cb)`;
  `M_n = M_{n,n,n}` (leg dimension `n^2`).
- **Clean coordinate matching.**  A subset `T` of support triples `(i,j,k)` of
  `M_{b,a,c}` with pairwise distinct leg labels `(i,j)`, `(j,k)`, `(k,i)` such
  that the leg-coordinate projections `S_1,S_2,S_3` of `T` produce exactly the
  surviving support `T` (no cross-triangle closure).  Then the coordinate
  contraction equals `<|T|>_3` exactly: an explicit restriction witness.
- **Koszul flattening.**  `K_p(T): Lambda^p A (x) B* -> Lambda^{p+1} A (x) C`.
  For a rank-one tensor `rank K_p = C(dimA-1,p)`; by rank semicontinuity
  `Rbar(T) >= rank K_p(T)/C(dimA-1,p)` over `C`.  Restricting leg 0 to a
  `d`-dimensional subspace `A'` gives `T' = (P (x) id (x) id) T` with
  `Rbar(T') <= Rbar(T)` and the bound `rank K_p(T')/C(d-1,p)`.  Because
  `rank <= min(matrix dimensions)`, the dimension cap is
  `min(C(d,p) dimB, C(d,p+1) dimC)/C(d-1,p)`.
- **Quadratic / integer-refinement bounds.**  Over every field,
  `Q(b,a,c) <= (a+1)bc/(b+c)` (minimum over three cyclic orientations), and for
  `s=a+1`, `0 <= j <= a`: `s Q <= b j(j+1) + c (s-j)(s-j-1)`.  Cited from
  committed `round18_mm_rank_sandwich`, which audited the unrefereed Hexagon
  note `hexagon:2612.04515v1`; all arithmetic consequences are re-verified in
  this lane.
- **Universal spectral points.**  `phi` restriction-monotone, additive under
  direct sum, multiplicative under tensor product, normalized `phi(<r>)=r`;
  `Q~=min_phi phi`, `R~=max_phi phi` (CVZ Proposition 1.6).  Class K = gauge
  (cut/flattening rank) points plus singleton quantum functionals (equal to
  local dimension `n^2` on balanced tensors, CVZ Theorem 3.30/Cor. 3.31).
- **Fields.**  Finite certificates over `Q` and exact GF(2) ranks; quadratic,
  border-rank, asymptotics and spectral statements over `C` via cited
  theorems; KMZ border-subrank/geometric-rank formula over algebraically closed
  fields.
- **Caps** (`results.json.definitions.caps`): square cap brute force
  `n=2..10`; square witness `r=2..8`; clean-matching DFS targets ≤ 14 with node
  cap 400000; exhaustive `M_2` projection search `4096` 0/1 matrices; maximum
  Koszul functional matrix dimension `8960`; 16 cap-catalogue formats;
  composite square list 22 values up to `n=81`; profile `n=2..6`; quadratic
  asymptotic `k=1..4`; rational `omega` bound `74111/31250`.

---

## 2. Theorem H1 — closed-form Koszul dimension cap

**Theorem H1 (proved, exact).**  Let `n >= 2`.  For every leg-0 subspace
`A' subset A` of dimension `d <= n^2`, every `p in {0,...,d-1}`, and every leg
orientation (the tensor is square, so all three legs are symmetric),

```
min( C(d,p) dimB, C(d,p+1) dimC ) / C(d-1,p)
    <= 2 n^2 - 2                 if n is even,
    <= 2 n^4 / (n^2 + 1)         if n is odd.
```

Both bounds are attained by exact integer/Fraction maximization over `d,p`.
Hence the largest integer a single Koszul flattening can certify as a lower
bound for `Rbar(M_n)` is `2n^2 - 2` for even `n` and `2n^2 - 1` for odd `n`.
In particular no single Koszul flattening certifies `Rbar(M_n) >= 2n^2` for any
`n`, and for even `n` it cannot reach the elementary rank lower bound
`2n^2 - 1`.

*Proof.*  With `dimB = dimC = n^2` the ratio is
`n^2 * min(C(d,p), C(d,p+1))/C(d-1,p)`.  The two ratios are
`C(d,p)/C(d-1,p) = d/(d-p)` and `C(d,p+1)/C(d-1,p) = d/(p+1)`; the minimum is
maximized when `d-p` and `p+1` are as equal as possible.  For odd `d` take
`p = (d-1)/2`, giving `2d/(d+1)`; for even `d` both neighboring `p` give
`2d/(d+2)`.  The function `d -> 2d/(d+1)` is increasing, and the largest odd
`d <= n^2` is `n^2` when `n` is odd and `n^2 - 1` when `n` is even.  For odd
`n`: `n^2 * 2 n^2/(n^2+1) = 2 n^4/(n^2+1)`.  For even `n`:
`n^2 * 2(n^2-1)/n^2 = 2n^2 - 2`.  Comparing with `2n^2 - 1`: for even `n`,
`2n^2-2 < 2n^2-1`; for odd `n`,
`2n^2 - 1 - 2n^4/(n^2+1) = (n^2-1)/(n^2+1) < 1`, so the ceiling is exactly
`2n^2 - 1`.  (For every `d`, `C(d,p+1)/C(d-1,p) = d/(p+1)` follows from
`C(d,p+1) = C(d-1,p) * d/(p+1)`.)  Exact brute-force verification over all
`d, p` and legs for `n = 2..10` matches the closed form (`core.
koszul_cap_square_verification`, all 9 rows match).  ∎

*Exact values*: `n=2: 6; n=3: 81/5; n=4: 30; n=5: 625/13; n=6: 70;
n=7: 2401/25; n=8: 126; n=9: 6561/41; n=10: 198`.  These reproduce the
committed `round18_mm_frontier2` values `6, 81/5, 30, 625/13` for
`n=2,3,4,5` and extend them.

*Scope.*  The cap is an upper bound on what a **single** Koszul flattening of
this determinantal form can certify (because `rank <= min matrix dimensions`).
It does not bound multi-flattening combinations, border apolarity, substitution
methods, or Koszul flattenings of tensor powers (whose caps are larger).

---

## 3. Theorem H2 — exact `M_2` Koszul certificate and cap catalogue

**Theorem H2 (proved, exact finite certificates).**

(a) **Exhaustive projection search.**  Search all `2^12 = 4096` 0/1 `3 x 4`
matrices `P` (leg-0 projection `A -> A'`, `dim A' = 3`) over GF(2).  `2520`
have row rank 3.  The maximum of `rank_gf2 K_1(P M_2)` over full-rank `P` is
`12 = min(matrix dimensions)`, attained e.g. by
`P = [[0,0,0,1],[0,1,1,0],[1,0,0,0]]`.  Since the GF(2) rank saturates the
smaller matrix dimension, the rank over `C` equals `12`, giving the exact
certificate

```
Rbar(M_2) >= rank K_1(P M_2) / C(3-1,1) = 12 / 2 = 6 = 2n^2 - n.
```

(b) **Cap catalogue** (`core.koszul_cap_catalogue`, exact Fractions over all
`d,p` and three legs):

| format `(b,a,c)` | leg dims | exact cap | ceil |
|---|---|---:|---:|
| `(2,2,2)` | `(4,4,4)` | `6` | 6 |
| `(2,2,3)` | `(4,6,6)` | `9` | 9 |
| `(2,3,3)` | `(6,9,6)` | `12` | 12 |
| `(2,3,4)` | `(6,12,8)` | `16` | 16 |
| `(2,4,4)` | `(8,16,8)` | `64/3` | 22 |
| `(3,3,4)` | `(9,12,12)` | `108/5` | 22 |
| `(3,4,4)` | `(12,16,12)` | `176/7` | 26 |
| `(4,4,4)` | `(16,16,16)` | `30` | 30 |
| `(5,5,5)` | `(25,25,25)` | `625/13` | 49 |
| `(3,3,5)` | `(9,15,15)` | `27` | 27 |
| `(2,4,5)` | `(8,20,10)` | `80/3` | 27 |
| `(3,4,5)` | `(12,20,15)` | `220/7` | 32 |
| `(4,4,9)` | `(16,36,36)` | `135/2` | 68 |
| `(9,16,16)` | `(144,256,144)` | `35328/89` | 397 |
| `(6,8,8)` | `(48,64,48)` | `768/7` | 110 |
| `(9,12,16)` | `(108,192,144)` | `1664/5` | 333 |

The rectangular values `(2,2,3)=9`, `(3,3,4)=108/5`, `(3,4,4)=176/7` reproduce
committed `round18_mm_frontier2` rows; the higher/square rows are new exact
evaluations.  For `(3,4,4)` the ceiling `26` is well above the committed
Koszul certificate `21` (`round18_mm_frontier2`), so the cap is not tight; the
cap is a no-go threshold only.  For the squared rectangular format
`(9,16,16) = M_{3,4,4}^{tensor 2}` the exact cap is `35328/89 ≈ 396.94`
(ceil 397); rectangular formats have no square `2n^2 - 1` benchmark, so the
number is recorded as the exact single-Koszul ceiling.

*Attainment status.*  Attainment of the cap by a subspace certificate is
verified only at small cases: `n=2` (`6`, Theorem H2(a)); committed
`round18_mm_frontier2` certificates reach `15` (`M_3`), `28` (`M_4`) and `45`
(`M_5`) from explicit 0/1 projections (not re-derived here).  In this lane an
explicit attempt to extend the committed `M_4` `d=7,p=3` projection (rank 560,
`560/20 = 28`) to `d=9,p=4` gave at most rank `1792` out of the cap-relevant
`2016` (`ratio 25.6 < 28`), and dense `d=11,p=5` projections gave rank `6272`
(`ratio 24.89`); no subspace certificate improving `28` for `M_4` was found.
These negative facts are recorded in the lane notes and `open_ledger`.

---

## 4. Theorems H3–H5 — quadratic asymptotic identity and subrank windows

### 4.1 Theorem H3 — asymptotic quadratic bound equals the min-cut gauge

**Theorem H3 (proved, exact).**  For all positive integers `b,a,c`,

```
lim_{k -> infinity} [ min_cyclic ( (m^k+1) u^k v^k / (u^k+v^k) ) ]^{1/k}
    = a b c / max(a,b,c) = min(ab, ac, bc),
```

where the minimum runs over the three cyclic orientations (choosing which
variable is the middle `m` and the other two are `u,v`).

*Proof.*  For fixed orientation `(m; u,v)`, `(m^k+1)^{1/k} -> m` (since
`m^k <= m^k+1 <= (m+1)^k`) and
`(u^k v^k/(u^k+v^k))^{1/k} = uv/(u^k+v^k)^{1/k} -> uv/max(u,v)` (since
`M^k <= u^k+v^k <= 2 M^k` with `M=max(u,v)`).  The limit is
`m uv/max(u,v) = abc/max(u,v)`.  Writing the dimensions in increasing order
`x <= y <= z`, the three orientations give `abc/z = xy` (twice, omitting `x`
or `y`) and `abc/y = xz` (omitting `z`); the minimum is `xy = min(ab,ac,bc)`.
∎

*Exact lane verification.*  `core.quadratic_asymptotic_check` verifies the
limit equals `min_cut_rank` for 10 formats and certifies the two elementary
exact integer inequalities `m^k <= m^k+1 <= (m+1)^k` and
`M^k <= u^k+v^k <= 2 M^k` for `k=1..4`.  Finite `k=1` values can be strictly
smaller than the limit: e.g. `(3,4,4)`: quadratic `8`, integer refinement `8`,
limit/gauge `12`; `(3,3,4)`: `48/7` (`6`), limit `9`; `(4,4,9)`: `180/13`
(`13`), limit `16`; `(9,16,16)`: `80`, limit `144`.  So the quadratic method's
advantage over the gauge upper bound is a finite-k integrality phenomenon.

### 4.2 Theorem H4 — new finite rectangular values and windows

Explicit clean coordinate matchings were found by bounded deterministic DFS
(`core.find_clean_matching`, target stop, node counts recorded, `node_cap =
400000`); each witness is re-verified by exact support contraction
(`core.verify_coordinate_matching`, checking the surviving support equals the
matching with all three leg projections bijective).

| dims `(b,a,c)` | leg dims | witness lower | int-refinement upper | window | status |
|---|---|---:|---:|---|---|
| `(2,2,3)` | `(4,6,6)` | 3 | 3 | `3` | exact |
| `(2,2,4)` | `(4,8,8)` | 4 | 4 | `4` | exact |
| `(2,2,5)` | `(4,10,10)` | 4 | 4 | `4` | **new exact** |
| `(2,2,6)` | `(4,12,12)` | 4 | 4 | `4` | **new exact** |
| `(2,3,3)` | `(6,9,6)` | 4 | 4 | `4` | exact |
| `(2,3,4)` | `(6,12,8)` | 4 | 4 | `4` | exact |
| `(2,3,5)` | `(6,15,10)` | 5 | 5 | `5` | **new exact** |
| `(2,3,6)` | `(6,18,12)` | 6 | 6 | `6` | **new exact** |
| `(2,4,4)` | `(8,16,8)` | 5 | 5 | `5` | exact |
| `(2,4,5)` | `(8,20,10)` | 6 | 6 | `6` | **new exact** |
| `(3,3,4)` | `(9,12,12)` | 6 | 6 | `6` | exact |
| `(3,3,5)` | `(9,15,15)` | 6 | 7 | `[6,7]` | **new open** |
| `(3,4,4)` | `(12,16,12)` | 7 | 8 | `[7,8]` | known open |

For the exact rows the lower witness size equals the integer-refinement upper
bound, giving exactness over every field (the upper bound theorem holds over
every field).  For `(3,3,5)` the matching of size 6 and upper bound 7 leave a
new window; `(3,4,4)` remains `[7,8]`.  The standard square matching
`{(0,i,i),(i,0,i),(i,pi(i),0)}` is re-verified for `r=2..8` (sizes
`2,6,9,12,15,18,21`).

### 4.3 Theorem H5 — composite and squared-format subrank sharpening

**Theorem H5 (proved, exact).**  Because `<a>_3 (x) <b>_3 = <ab>_3` and
`M_{b,a,c} (x) M_{d,e,f} = M_{bd,ae,cf}`, restriction gives
`Q(M_{bd,ae,cf}) >= Q(M_{b,a,c}) Q(M_{d,e,f})`.  Using exact base values
`Q(M_2)=2, Q(M_3)=6, Q(M_4)=9` and witness lower bounds `Q(M_5)>=12`,
`Q(M_6)>=15`, `Q(M_7)>=18`, `Q(M_8)>=21` (explicit matchings) gives the
following exact windows (lower = best DP product, own upper = integer
refinement, cited sharpening = own upper −1 for odd `n>=5` from the committed
odd-side equality exclusion):

| `n` | naive `3(n-1)` | DP product lower | own upper | cited sharp upper | own window |
|---:|---:|---:|---:|---:|---|
| 2 | 3 | 2 | 2 | 2 | `2` |
| 3 | 6 | 6 | 6 | 6 | `6` |
| 4 | 9 | 9 | 9 | 9 | `9` |
| 5 | 12 | 12 | 15 | 14 | `[12,15]` (`[12,14]` cited) |
| 6 | 15 | 15 | 20 | 20 | `[15,20]` |
| 7 | 18 | 18 | 28 | 27 | `[18,28]` (`[18,27]` cited) |
| 8 | 21 | 21 | 35 | 35 | `[21,35]` |
| 9 | 24 | **36** | 45 | 44 | `[36,45]` (`[36,44]` cited) |
| 10 | 27 | 27 | 54 | 54 | `[27,54]` |
| 12 | 33 | **54** | 77 | 77 | `[54,77]` |
| 15 | 42 | **72** | 120 | 119 | `[72,119]` |
| 16 | 45 | **81** | 135 | 135 | `[81,135]` |
| 18 | 51 | **90** | 170 | 170 | `[90,170]` |
| 20 | 57 | **108** | 209 | 209 | `[108,209]` |
| 24 | 69 | **135** | 299 | 299 | `[135,299]` |
| 25 | 72 | **144** | 325 | 324 | `[144,324]` |
| 27 | 78 | **216** | 378 | 377 | `[216,377]` |
| 32 | 93 | **189** | 527 | 527 | `[189,527]` |
| 36 | 105 | **324** | 665 | 665 | `[324,665]` |
| 48 | 141 | **486** | 1175 | 1175 | `[486,1175]` |
| 64 | 189 | **729** | 2079 | 2079 | `[729,2079]` |
| 81 | 240 | **1296** | 3321 | 3320 | `[1296,3320]` |

Every bold lower bound strictly improves the naive coordinate matching (and the
committed `round18_mm_rank_sandwich` table values: e.g. `Q(M_16)>=81` vs
committed 45; `Q(M_64)>=729` vs 189; `Q(M_9)>=36` vs 24; `Q(M_25)>=144` vs 72;
`Q(M_32)>=189` vs 93).  The DP expression for each row is recorded in
`results.json`.  The cited sharpened columns and the committed comparison values
are read-only sibling text (not re-proved here).

**Squared/product rectangular formats** (product witness built exactly from
two certified witnesses via the Kronecker block map; every product witness is
re-verified by exact support contraction, `core.rectangular_subrank_table`):

| dims | construction | product lower | int-refine upper | window |
|---|---|---:|---:|---|
| `(4,4,9)` | `(2,2,3)^2` | 9 | 13 | `[9,13]` |
| `(4,9,16)` | `(2,3,4)^2` | 16 | 28 | `[16,28]` |
| `(9,9,16)` | `(3,3,4)^2` | 36 | 57 | `[36,57]` |
| `(9,16,16)` | `(3,4,4)^2` | 49 | 80 | `[49,80]` |
| `(6,8,8)` | `M_2 (x) (3,4,4)` | 14 | 27 | `[14,27]` |
| `(8,8,12)` | `(2,2,3) (x) M_4` | 27 | 42 | `[27,42]` |
| `(9,12,16)` | `(3,3,4) (x) (3,4,4)` | 42 | 68 | `[42,68]` |

---

## 5. Theorems H6–H7 — rank certificates, rank-product catalogue and refutation

### 5.1 Theorem H6 — exact Strassen 7-term and 49-term certificates

The seven Strassen products `M_1,...,M_7` (with the standard coefficient
formulas) compose to `M_2` exactly over `Z` in the lane leg convention
(`core.strassen_m2_check`: `terms=7`, `equal_to_M2=true`, support 8).  The
Kronecker square of the seven terms along the block map
`(i_1,j_1),(i_2,j_2) -> (2 i_1+i_2, 2 j_1+j_2)` gives `49` terms whose exact
sum is `M_4` (`core.kronecker_square_m4_check`: `terms=49`,
`equal_to_M4=true`, support 64).  Thus `R(M_2) <= 7` and `R(M_4) <= 49` are
self-contained integer certificates; the best cited upper bounds are
`R(M_3) <= 23` (Laderman 1976 / CBH arXiv:1108.2830v3) and `R(M_4) <= 48` (DPS
arXiv:2506.13242v7 rational 48-term algorithm).  Cited lower bounds
`R(M_3) >= Rbar(M_3) >= 17` (CHL19) and `R(M_4) >= 2*4^2 - 1 = 31` (Landsberg
Theorem 4.1) leave the committed brackets unchanged:
`R(M_3) in [17,23]`, `Rbar(M_3) in [17,23]`, `R(M_4) in [31,48]`,
`Rbar(M_4) in [29,48]`, `R(M_2)=Rbar(M_2)=7`.  The lane found no improved
rank/23/48 algorithm.

### 5.2 Theorem H7 — rank-product upper catalogue, omega candidates and lower refutation

(a) **Upper catalogue.**  Submultiplicativity
`R(M_{bd,ae,cf}) <= R(M_{b,a,c}) R(M_{d,e,f})` with base bounds
`R(M_2)<=7`, `R(M_3)<=23`, `R(M_4)<=48` gives exact strict improvements over
the naive `n^3` decomposition (`core.rank_product_upper_table`):

| `n` | naive `n^3` | product upper | factorization (base indices) | self-contained upper (7,49 only) |
|---:|---:|---:|---|---:|
| 2 | 8 | 7 | `[2]` | 7 |
| 3 | 27 | 23 | `[3]` | — |
| 4 | 64 | 48 | `[4]` | 49 |
| 6 | 216 | 161 | `[2,3]` | — |
| 8 | 512 | 336 | `[2,4]` | 343 |
| 9 | 729 | 529 | `[3,3]` | — |
| 12 | 1728 | 1104 | `[3,4]` | — |
| 16 | 4096 | 2304 | `[4,4]` | 2401 |
| 18 | 5832 | 3703 | `[2,3,3]` | — |
| 24 | 13824 | 7728 | `[2,3,4]` | — |
| 27 | 19683 | 12167 | `[3,3,3]` | — |
| 32 | 32768 | 16128 | `[2,4,4]` | 16807 |
| 48 | 110592 | 52992 | `[3,4,4]` | — |
| 64 | 262144 | 110592 | `[4,4,4]` | 117649 |
| 81 | 531441 | 279841 | `[3,3,3,3]` | — |

(b) **Candidate `omega` upper bounds.**  From `R~(M_n) <= R(M_n)` and
`R~(M_n)=n^omega` (exact for `n=2^k`), each rank upper yields
`omega <= log_n r`.  Exact integer power brackets
(`core.omega_rank_product_candidates`):

| base | rank upper | bracket | exact checks |
|---|---:|---|---|
| `M_2` | 7 | `14/5 < log_2 7 < 17/6` | `7^5 > 2^14`, `7^6 < 2^17` |
| `M_3` | 23 | `17/6 < log_3 23 < 20/7` | `23^6 > 3^17`, `23^7 < 3^20` |
| `M_4` (cited) | 48 | `11/4 < log_4 48 < 14/5` | `48^4 > 4^11`, `48^5 < 4^14` |
| `M_4` (self 49) | 49 | `14/5 < log_4 49 < 17/6` | as `M_2` |

All candidate bounds are strictly weaker than the cited `omega <= 74111/31250`
(VVWXZ24) and are recorded only as honest rank-product candidates; they are
not improvements.

(c) **Refuted lower candidate.**  The naive rank-product lower inequality
`R(T^{tensor k}) >= R(T)^k` and the identification `R~ = R` are both false in
general.  For `T = M_2`:

```
R~(M_2) = 2^omega <= 2^{74111/31250} < 7 = R(M_2)
```

where `2^{74111} < 7^{31250}` is checked exactly by Python big integers
(`core.m2_invariant_chain`).  Hence `R~(M_2) < R(M_2)`, and if
`R(M_2^{tensor k}) >= 7^k` held for all `k` then taking `k`-th roots would give
`R~(M_2) >= 7`, a contradiction; thus strict inequality holds for all
sufficiently large `k`.  At `k=2` the cited `R(M_4) <= 48 < 49 = 7^2 =
R(M_2)^2` exhibits strict submultiplicativity explicitly (conditional only on
the cited DPS 48-term upper bound).  The invariant ordering for `M_2` is

```
Q(M_2) = 2 < Qbar_C(M_2) = 3 < Q~(M_2) = 4 <= R~(M_2) = 2^omega < 7 = R(M_2) = Rbar(M_2)
```

with `Qbar_C` from KMZ20 (over `C`), `Q~=4` from WZ25 Theorem 4.22,
`R=Rbar=7` from Strassen/Landsberg/CHL19.

---

## 6. Theorem H8 — candidate invariant audit and spectral no-gos

Definitions: for a 3-party tensor `T`, the leg-0 slice space `W(T)` and its
slice invariants: `dim W` (= party-0 flattening rank, a gauge point),
`maxrank(W)=max_{M in W} rank M`, and `rho_1(W)` = dimension of the linear
span of rank-one matrices in `W`.  The normalized Koszul functional is
`rho_p^K(T) = rank K_p(T)/C(dimA-1,p)`.

Exact GF(2) ranks (all saturating a matrix dimension, hence exact over `C`;
`core.koszul_functional_table`):

| tensor | `p` | rank | divisor | ratio |
|---|---:|---:|---:|---:|
| `M_2` | 0,1,2,3 | 4,16,16,4 | 1,3,3,1 | 4, 16/3, 16/3, 4 |
| `Delta_4` | 0,1,2,3 | 4,12,12,4 | 1,3,3,1 | 4, 4, 4, 4 |
| `M_4` | 0,1,2 | 16,256,1920 | 1,15,105 | 16, 256/15, 128/7 |
| `M_2 (+) M_2` | 0,1,2 | 8,64,208 | 1,7,21 | 8, 64/7, 208/21 |

Axiom audit:

1. **Gauge `dim W`**: universal spectral point, value `n^2` on both
   `Delta_{n^2}` and `M_n` (blind).
2. **`maxrank`**: additive, multiplicative, restriction-monotone, but not
   normalized: `maxrank(Delta_r) = 1` for every `r >= 2` while
   `maxrank(M_n) = n^2`.  It separates `Delta_{n^2}` (1) from `M_n` (`n^2`)
   unconditionally, but is not a universal spectral point.
3. **`rho_1`**: normalized (`rho_1(Delta_r)=r`), additive,
   multiplicative, but **not restriction-monotone**: `Delta_2 <= M_2` (exact
   coordinate matching of size 2) while `rho_1(Delta_2)=2 > 0 = rho_1(M_2)`.
   It separates (`rho_1(Delta_r)=r`, `rho_1(M_n)=0` for `n>=2`, exact slice
   rank computations `n=2..5`), but is not a universal spectral point.
4. **`rho_p^K`**: `p=0` equals the gauge point (`M_2`: 4; `M_4`: 16;
   `M_2(+)M_2`: 8; `Delta_4`: 4) and is spectral.  For `p=1,2`, `rho_p^K` is
   normalized on `Delta_4` (`=4`) but fails multiplicativity:
   `(16/3)^2 = 256/9 != 256/15` (p=1), `(16/3)^2 = 256/9 != 128/7` (p=2),
   and fails additivity: `64/7 != 32/3` (p=1), `208/21 != 32/3` (p=2).  Hence
   no tested `p >= 1` Koszul ratio is a universal spectral point.
5. **Geometric rank / border subrank**: `GR(M_2)=Qbar_C(M_2)=3`,
   `GR(M_4)=Qbar_C(M_4)=12`, `GR(Delta_r)=r` (KMZ20 formula over `C`).
   `GR(M_2)=3 < 4=Q~(M_2)` violates the necessary `phi >= Q~` for a universal
   spectral point, and `GR(M_2)^2 = 9 != 12 = GR(M_4)` violates
   multiplicativity; thus neither `GR` nor `Qbar` is a spectral point.

**Profiles and class-K blindness** (exact, `n=2..6`; `core.profile_table`,
`core.class_k_table`): the party-0 flattening Gram is `n I_{n^2}` for `M_n`
and `I_{n^2}` for `Delta_{n^2}` (parties 1 and 2 are identical by the cyclic
leg symmetry of `M_n` and the symmetric diagonal form of `Delta_{n^2}`), so
all cuts are flat with rank `n^2` and identical normalized eigenvalue
`1/n^2`; all singleton marginals are proportional to the identity
(balanced), and gauge points and singleton quantum functionals both equal
`n^2`.  Therefore class K is blind on `Delta_{n^2}/M_n` for `n=2..6`
(formula general).

---

## 7. Theorem H9 — asymptotic `Q~/R~` sandwiches and `omega > 2` equivalence

- `Q~(M_n) = n^2` exactly for every `n >= 1` (WZ25 Theorem 4.22, fetched PDF,
  quoting Strassen 1987; committed sibling text same).
- `R~(M_{2^k}) = 2^{k omega}` exactly by `M_{2^k}=M_2^{tensor k}` and
  `R~(M_2)=2^omega`; `R~(M_n)=n^omega` for other `n` is the standard
  consequence of the definition and is flagged conditional.  Since
  `Q~ <= R~`, every row below has `R~(M_n) >= n^2` unconditionally; hence
  `2^omega >= 4` follows from `Q~(M_2) = 4` without a separate `omega >= 2`
  citation (the classical flattening bound `omega >= 2` is equivalent).
- With `omega <= 2.371552 = 2371552/1000000 = 74111/31250` (VVWXZ24 abstract;
  exact reduction `Fraction(2371552,1000000) == Fraction(74111,31250)`), exact
  big-integer comparisons give the minimal strict integer upper bounds
  (`core.asymptotic_rank_rows`, `core.omega_upper_integer`):

| `n` | `n^2` | `U_n` with `R~(M_n) < U_n` | `n^{74111} < U_n^{31250}` |
|---:|---:|---:|---|
| 2 | 4 | 6 | yes |
| 3 | 9 | 14 | yes |
| 4 | 16 | 27 | yes |
| 5 | 25 | 46 | yes |
| 6 | 36 | 71 | yes |
| 7 | 49 | 101 | yes |
| 8 | 64 | 139 | yes |
| 9 | 81 | 184 | yes |
| 10 | 100 | 236 | yes |
| 16 | 256 | 718 | yes |
| 25 | 625 | 2067 | yes |
| 32 | 1024 | 3712 | yes |
| 64 | 4096 | 19207 | yes |
| 81 | 6561 | 33580 | yes |

Each `U_n` is minimal: `n^{74111} >= (U_n - 1)^{31250}` is checked.  Also
`2^omega < 6 < 7` exactly.

- **Conditional equivalence.**  For `Delta_{n^2}` and `M_n` (matched flat
  profile `[n^2,n^2,n^2]`, balanced), every universal spectral point satisfies
  `phi(Delta_{n^2}) = n^2` and `phi(M_n) >= Q~(M_n) = n^2`.  Therefore a strict
  spectral separator exists iff `R~(M_n) > n^2`.  For `n=2^k` this is
  `2^{k omega} > 2^{2k}` iff `omega > 2`; for general `n` it is
  `n^omega > n^2`, conditional on `R~(M_n)=n^omega`.  If `omega=2`, all such
  pairs collapse (`phi(M_n)=n^2` for every spectral point); if `omega>2`, every
  matched pair has a strict spectral gap.  The interval form of the gap is VZ26
  Theorem 1.1 (unrefereed 2026 preprint).  **No proof of `omega>2` is given or
  claimed.**
- **Rectangular `Q~` windows** `[finite lower, min(ab,ac,bc)]`
  (`core.rectangular_asymptotic_windows`): `(2,2,3) [3,4]`, `(2,2,5) [4,4]`,
  `(2,3,5) [5,6]`, `(2,4,5) [6,8]`, `(2,3,4) [4,6]`, `(3,3,4) [6,9]`,
  `(3,3,5) [6,9]`, `(3,4,4) [7,12]`, `(4,4,9) [9,16]`, `(4,9,16) [16,36]`,
  `(9,9,16) [36,81]`, `(9,16,16) [49,144]`.  Non-square exact `Q~` remains
  open; square `M_n` is exactly `n^2` by WZ25 even though finite `Q(M_n)` is
  open.
- **Single-copy separations** (not spectral points): `Q(M_2)=2<4=Q(Delta_4)`,
  `R(M_2)>=7>4=R(Delta_4)`, slice `maxrank` `4>1`, `rho_1` `0<4`; none of
  these is a universal spectral point (Section 6).

---

## 8. Honest negatives, open ledger and residual risks

**Honest negatives.**

1. No proof of `omega > 2`; every asymptotic strict gap statement is
   conditional on `omega > 2`.
2. No sharpening of the four committed targets: `Q(M_5) in [12,14]` (own
   unconditional `[12,15]`), `Q(M_{3,4,4}) in [7,8]`, `R(M_3) in [17,23]`,
   `R(M_4) in [31,48]`.
3. Exact Koszul caps block single-flattening improvements: `M_4` cap `30 < 31`
   (cannot prove the elementary rank lower bound 31); `M_3` ceiling `17` and
   `M_5` ceiling `49` cannot strictly improve those integers; `n=2` ceiling 6
   cannot reach the true border rank 7.
4. The closed-form cap is an upper bound on what a single Koszul flattening
   can certify, not an attainment theorem.  Attempts to beat the committed
   `M_4` certificate `28` (projection extensions to `d=9,p=4` and dense
   `d=11,p=5`) failed; no new `M_4` Koszul certificate was found.
5. Bounded clean-matching DFS certifies finite witnesses; the absence of a
   size-8 witness for `(3,4,4)` or size-13 witness for `M_5` in our bounded
   searches is not a proof of impossibility (the committed exhaustive
   coordinate-box maxima provide the stronger finite statement).
6. Quadratic/integer-refinement bounds are cited from committed
   `round18_mm_rank_sandwich`, tracing to the unrefereed AI-generated Hexagon
   note; this lane re-verifies arithmetic consequences only.
7. Rank upper bounds `R(M_3)<=23`, `R(M_4)<=48` and lower bounds
   `Rbar(M_3)>=17`, `Rbar(M_4)>=29`, `R(M_4)>=31`, `Rbar(M_2)=7` are cited
   external results over `C`/char-0; KMZ `GR`/`Qbar` formula is over
   algebraically closed fields (`Qbar` over `Q` is open in `[2,3]` for `M_2`).
8. Unrefereed 2026 preprints (`VZ26`, `HEXAGON26`, `DPS25`) and search-index
   summaries are flagged; direct `hexagonmath.org` fetch failed (DNS
   `EAI_AGAIN`) and the proxy text was used; `CLVW20` Proposition 15 and the
   Laderman/CBH formulas are cited through committed sibling text, not
   re-fetched verbatim here.

**Open ledger** (`results.json.open_ledger.open_items`).  `omega>2`; exact
`Q(M_5)`, `Q(M_{3,4,4})`, `Q(M_{3,3,5})`, `R(M_3)`, `R(M_4)`, border ranks,
`Qbar` over `Q`, non-square `Q~`, spectral separators for matched flat pairs;
tightness of the Koszul caps; equality classification of the quadratic bound for
general odd `r>=7`; exact values of squared/composite formats in the listed
windows.

**Residual risks.**  (i) Cited external theorems (VVWXZ24, WZ25, KMZ20,
LO15, CHL19, Landsberg, DPS25) were fetched at the abstract level (WZ25 PDF
with Theorem 4.22 quote); numerical certificates inside those papers were not
re-verified.  (ii) The unrefereed Hexagon note drives the finite upper bounds
and the odd-side strictness; its equality-case argument is hand-audited in a
sibling lane only.  (iii) GF(2) Koszul ranks below a matrix dimension would
give only one-sided bounds; all ranks used for exactness saturate a dimension
and this is checked.  (iv) The `R~(M_n)=n^omega` rows for non-powers of two
are conditional.  (v) Bounded exact computations certify finite facts only.

---

## 9. Sources with exact versions, URLs, theorem numbers and response ids

1. **VVWXZ24** — V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, *New Bounds
   for Matrix Multiplication: from Alpha to Omega*, SODA 2024,
   arXiv:2307.07970v2 (4 Nov 2023), DOI 10.1137/1.9781611977912.134,
   <https://arxiv.org/abs/2307.07970>.  Fetched abstract `my0ztcmpjm22in`:
   `omega <= 2.371552`, `alpha >= 0.321334`.  Used for exact rational `omega`
   upper bound only.
2. **KMZ20** — S. Kopparty, G. Moshkovitz, J. Zuiddam, *Geometric Rank of
   Tensors and Subrank of Matrix Multiplication*, arXiv:2002.09472v3 (26 Apr
   2023), *Discrete Analysis* 2023:1, DOI 10.19086/da.73322; CCC 2020 LIPIcs
   169 Art. 35, DOI 10.4230/LIPIcs.CCC.2020.35.  Fetched abstract
   `my0ztcqdnolmiy`.  Used: Theorems 1/2/3 (body 4.1/5.1/6.1)
   `Qbar(<e,h,l>)=GR(<e,h,l>)=eh-floor((e+h-l)^2/4)` (`e+h>=l`), square
   `ceil(3m^2/4)`, over algebraically closed fields.
3. **WZ25** — A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory,
   applications and extensions*, author final PDF 5 Aug 2025, *Bull. Amer.
   Math. Soc.*, DOI 10.1090/bull/1880,
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>.
   Fetched PDF `my0zth7qghvrbe`; **Theorem 4.22** quote located: "For every
   m in N, Q~(MM_m)=m^2. In particular, Q~(MM_2)=4."  Also direct-sum Theorem
   4.13, Lemma 4.14, omega bounds `2 <= omega < 2.371339` and open `omega=2`
   vs `omega>2` (pp. 59-60).
4. **LO15** — J. M. Landsberg, G. Ottaviani, *New lower bounds for the border
   rank of matrix multiplication*, Theory of Computing 11 (2015) 285-298,
   DOI 10.4086/toc.2015.v011a011, arXiv:1112.6007v3 (2 Jun 2013),
   <https://arxiv.org/abs/1112.6007>.  Fetched abstract `my0ztcwn6r4e0f`:
   border rank `>= 2n^2 - n` via new equations for secant varieties.
5. **CHL19** — A. Conner, A. Harper, J. M. Landsberg, *New lower bounds for
   matrix multiplication and the 3x3 determinant*, Forum of Mathematics, Pi 11
   (2023) e17, DOI 10.1017/fmp.2023.14, arXiv:1911.07981v1 (18 Nov 2019),
   <https://arxiv.org/abs/1911.07981>.  Fetched abstract `my0zteuhj31ywe`:
   (ii) `Rbar(M_<223>)=10`, `Rbar(M_<233>)=14`; (iii) `Rbar(M_3)>=17`;
   (i) hand-checkable `Rbar(M_2)=7`.
6. **DPS25** — J.-G. Dumas, C. Pernet, A. Sedoglavic, *A non-commutative
   algorithm for multiplying 4x4 matrices using 48 non-complex
   multiplications*, arXiv:2506.13242v7 (27 Jul 2026; v1 16 Jun 2025),
   <https://arxiv.org/abs/2506.13242>.  Fetched abstract `my0ztd1ji8lzx7`:
   48 multiplications with rational coefficients, valid over any ring except
   characteristic 2; improves the 49 multiplications from two levels of
   Strassen.
7. **CLVW20** — M. Christandl, A. Lucia, P. Vrana, A. H. Werner, *Tensor
   network representations from the geometry of entangled states*, SciPost
   Phys. 9, 042 (2020), DOI 10.21468/SciPostPhys.9.3.042,
   arXiv:1809.08185v3, <https://arxiv.org/abs/1809.08185>.  Fetched abstract
   `my0ztepq6xbisk`; Proposition 15 content quoted via committed audit sibling
   text (at `n=2`: `Q(M_2)<=2` and strict gap to border subrank 3).
8. **HEXAGON26** — G. Vengrovski (submitting contributor; AI-generated,
   OpenAI Codex, no separate human verification reported), *A quadratic bound
   for the exact subrank of matrix multiplication*, `hexagon:2612.04515v1`
   (20 Dec 2026, 7 pages), <https://hexagonmath.org/2612.04515v1>.  Direct
   fetch failed (`EAI_AGAIN`); proxy fetch `my0ztfdukgvja8`.  Used (through
   committed `round18_mm_rank_sandwich` audit) for the quadratic/integer
   refinement bound; abstract states `(a+1)bc/(b+c)`, square `r(r+1)/2`,
   equality at `r=1,3`, odd-side exclusion, `Q_4=9`.
9. **LANDSBERG06** — J. M. Landsberg, *The border rank of the multiplication
   of two by two matrices is seven*, J. Amer. Math. Soc. 19(2) (2006) 447-459,
   arXiv:math/0407224v3 (5 Apr 2006), <https://arxiv.org/abs/math/0407224>.
   Fetched abstract `my0ztlcmhuq4bp`: title theorem (border rank 7) and
   Theorem 4.1 (`rank M_A >= 2 dim A - 1` for simple algebra `A`).
10. **VZ26** — P. Vrana, J. Zuiddam (authors per committed sibling text;
    arXiv submitter J. Zuiddam), *The asymptotic spectrum of tensors is
    connected*, arXiv:2611.34664v1 (25 Nov 2026),
    <https://arxiv.org/abs/2611.34664>.  Fetched abstract `my0ztixprdtgm1`;
    unrefereed 2026 preprint.  Used for the interval form `[Q~,R~]`.
11. **STRASSEN69** — V. Strassen, *Gaussian elimination is not optimal*,
    Numer. Math. 13 (1969) 354-356, DOI 10.1007/BF02165411.  7-term
    decomposition rebuilt and verified exactly in-lane.
12. **LADERMAN76 / CBH11** — J. D. Laderman, *A noncommutative algorithm for
    multiplying 3x3 matrices using 23 multiplications*, Bull. Amer. Math.
    Soc. 82(1) (1976) 126-128, DOI 10.1090/S0002-9904-1976-13988-2; N. T.
    Courtois, G. V. Bard, D. Hulme, arXiv:1108.2830v3.  Cited through
    committed `round18_mm_frontier2` text; not re-verified here.
13. **STRASSEN87** — V. Strassen, *Relative bilinear complexity and matrix
    multiplication*, J. Reine Angew. Math. 375/376 (1987) 406-443.  Quoted via
    WZ25 Theorem 4.22; original text not fetched.
14. **Committed sibling lanes read only as text (never imported/edited):**
    `round18_mm_frontier2` (`Q(M_5) [12,14]`, `Q(M_{3,4,4}) [7,8]`,
    `R(M_3) [17,23]`, `R(M_4) [31,48]`, Koszul certificates, coordinate-box
    maxima, class K), `round18_mm_rank_sandwich` (quadratic bound,
    integer refinement, odd-side exclusion, rectangular table, square
    windows), `round18_mm_decouple`, `round18_mm_connection`,
    `round18_mm_audit` (`Q(M_2)=2` provenance/CLVW20 Prop 15), and
    `round18_coherent_n6`, `round18_algebraic_asymptotic` (context).

**Bounded novelty comparison (no priority).**  The Koszul flattening
framework, the `2n^2-n` bound, the `2n^2-1` rank lower bound, the KMZ
`GR`/`Qbar` formula, `Q~(M_m)=m^2`, `R~(M_2)=2^omega`, the quadratic subrank
bound and its odd-side equality exclusion, the Strassen/Laderman/CHL/AlphaEvolve
rank certificates and the committed frontier/rank-sandwich windows are prior
literature or committed lane results.  This lane contributes: (i) the
closed-form evaluation of the exact single-Koszul dimension cap for all square
`M_n` (`2n^2-2` / `2n^4/(n^2+1)`), with exact verification `n=2..10`; (ii) the
asymptotic identity that the quadratic/integer-refinement upper bound equals
the min-cut gauge point; (iii) an exhaustively found 0/1 subspace certificate
`Rbar(M_2)>=6` and a 16-format exact cap catalogue; (iv) new exact side-5/6
rectangular subrank values and the new open window `Q(M_{3,3,5}) in [6,7]`;
(v) composite/squared-format subrank windows improved on the lower side via
tensor-power supermultiplicativity; (vi) the rank-product catalogue and exact
refutation of the rank-product lower candidate `R~(M_2)<R(M_2)`; (vii) a
complete candidate-invariant axiom audit showing `maxrank` fails normalization,
`rho_1` fails monotonicity, `rho_p^K` (`p=1,2`) fail multiplicativity and
additivity, and `GR`/`Qbar` are not spectral points; (viii) extended exact
flat-profile/class-K blindness `n=2..6` and exact integer `n^omega` brackets.

---

## 10. Deterministic reproduction and test coverage

`python3 -m experiments.round18_mm_higher.run_all` writes canonical sorted
`data/results.json` (integers/bools/strings/lists/dicts only; no floats, no
`Fraction(` text) and `manifest.json` with SHA-256 of `results.json`, all six
owned source files (`__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`) and `tests/test_round18_mm_higher.py`.  Runner
runtime is about 1.3 s on the development host; all commands are far below the
120 s timebox.

`tests/test_round18_mm_higher.py` checks: results schema/prefix/owner/round,
manifest hashes against committed files, deterministic rebuild equality,
claims ledger schema/statuses (9 columns, 14 claims), hygiene (no
float/RNG/clock/sibling imports, no `Fraction(` in results), all 8 declared
checks passing, and independent recomputation of the Kronecker/Strassen
identities, the 49-term `M_4` square, the closed-form Koszul caps and cap
catalogue, the exhaustive `M_2` projection certificate, the Koszul functional
counterexamples, the quadratic asymptotic = gauge identity, square/rectangular
clean-matching witnesses and new side-5/6 values, composite/squared subrank
windows, profiles/class-K and spectral no-gos, the `omega` big-integer brackets
and the `M_2` invariant chain.  Bounded exact computations certify finite facts
only and are never promoted to asymptotic theorems.
