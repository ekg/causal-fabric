# Round-18 Wave-7 lane `round18_mm_frontier2` — exact rank, Koszul no-gos, subrank brackets and asymptotic spectral no-gos around matrix multiplication

Owner `round18-mm-frontier2` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MMF2-` · lane directory `experiments/round18_mm_frontier2/`
· test file `tests/test_round18_mm_frontier2.py`.

Commands:

```bash
python3 -m experiments.round18_mm_frontier2.run_all
python3 -m pytest -q tests/test_round18_mm_frontier2.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, and
exact GF(2) bitset ranks. There is **no floating point, no randomness, no
wall-clock value and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`. Bounded
exact computations have declared caps and certify finite facts only; no
finite scan is promoted to an asymptotic theorem. Committed sibling lanes
were read only as committed text/JSON/TSV and never imported or edited.

**Startup primary-literature verification (executed before lane edits).**
`web_search` response ids: `my0z0hhbblp63c`, `my0z0hfayz2p0c`,
`my0z0hg06hzl6a`, `my0z3yazusxipz`, `my0z3yb71rzzxp`, `my0z3ybru8ersa`.
`fetch_content` response ids: `my0z0lm6dugy2t` (fmm 3x3x3 page),
`my0z0klxzbtl0y` (arXiv:1108.2830v3 HTML), `my0z0lic57og61`
(arXiv:2208.00857v1 Landsberg survey), `my0z0kwmq3zabv` (arXiv:1911.07981
abstract), `my0z451vo52jtz` (arXiv:2506.13242 HTML), `my0z452q4r1lqa`
(fmm 4x4x4 page), `my0z438oyl6ag6` (arXiv:2603.18699 abstract),
`my0z498lugh63h` (Zenodo 24979806), `my0z8p4lyaajc7` (arXiv:2506.13242
abstract), `my0z8p7na00d3g` (arXiv:1108.2830 abstract), `my0zgejkut0d7m`
(arXiv:2307.07970v2 abstract), `my0zggnvbmmbs5` (Wigderson–Zuiddam 2025 PDF,
Theorem 4.22 located via `get_search_content`). Exact versions, URLs, DOIs
and theorem numbers are in Section 9. Automated search summaries were never
used as evidence.

Status labels: **proved** (self-contained symbolic/audited argument plus
exact lane certificates), **independently reproduced** (named external exact
certificate/proof recomputed here), **conjectural/open**, **refuted**
(explicit exact counterexample). No priority over the cited authors or
committed sibling lanes is claimed.

---

## 0. Short verdict

1. **Exact structural / tensor-power / rectangular identities (Theorem F2-1,
   Section 2).** Exact block relabeling
   `M_{b,a,c} ⊗ M_{d,e,f} = M_{bd,ae,cf}` verified for `(2,2,2)⊗(2,2,2)=M_4`,
   `(2,2,3)⊗(2,2,3)=M_{4,4,9}`, `(2,3,4)⊗(2,2,2)=M_{4,6,8}`,
   `(3,4,4)⊗(2,2,2)=M_{6,8,8}` and `M_3⊗M_3=M_9` (support 729). Exact
   coordinate restrictions `M_{3,4,4} ≤ M_4`, `M_{2,2,3} ≤ M_3`,
   `M_{2,2,4} ≤ M_4`, `M_{1,2,3} ≤ M_3`; and `M_5 ≥ M_3 ⊕ M_2` as an exact
   block-diagonal coordinate subtensor (support 35).

2. **Exact rank upper bounds: `R(M_3) ≤ 23` and `R(M_4) ≤ 48`
   (Theorems F2-2/3, Section 3).**
   - The Laderman 23-term scheme (formulas from arXiv:1108.2830v3 Sec. 2.4;
     originally Laderman 1976) composes exactly to `M_3` over `Q`:
     `23` rank-one terms, support `27`. Its 69 coefficient matrices have rank
     multiset `{1:51, 2:12, 3:6}` with the six rank-3 matrices exactly at
     products `P01,P03,P06,P10,P11,P14`.
   - The Courtois–Bard–Hulme new 23-term scheme (Sec. 2.5) also composes
     exactly to `M_3`; its rank multiset is `{1:47, 2:20, 3:2}` with rank-3 at
     `P18,P20` (both on the left), reproducing the source's exact
     inequivalence invariant (CBH Theorem 4.1.1).
   - The rational 48-triad 4×4×4 decomposition (fmm catalogue rational variant;
     Dumas–Pernet–Sedoglavic arXiv:2506.13242) was parsed and verified exactly
     over `Q`: support 64, rank type `32·XYZ + 16·X²Y²Z²` (exact rank
     distribution `(1,1,1):32, (2,2,2):16`). Therefore `R(M_4) ≤ 48` over `Q`
     and over any ring with `char != 2` for the underlying algorithm.
   - Updated brackets (own exact upper + cited lower):
     `R(M_3) ∈ [17,23]` (`R ≥ Rbar ≥ 17` by CHL19 arXiv:1911.07981 item
     (iii)), `R(M_4) ∈ [31,48]` (Landsberg `2r²−1 = 31`),
     `Rbar(M_3) ∈ [17,23]`, `Rbar(M_4) ∈ [29,48]` (Landsberg–Michałek
     `2n² − ⌈log₂ n⌉ − 1 = 29`; own Koszul certificate gives 28).
     `R(M_2)=Rbar(M_2)=7` reference.

3. **Exact Koszul flattening certificates and a new barrier no-go
   (Theorems F2-4/5, Section 4).** For `K_p(T): Λ^p A ⊗ B* → Λ^{p+1} A ⊗ C`
   the rank-one rank is `binom(dim A − 1, p)` (verified from the definition
   and computed ranks), so a rank-`r` one-term bound gives
   `Rbar(T) ≥ rank(K_p(T))/binom(dim A−1,p)`. Explicit integer projections
   `P` on leg 0 produce exact full-rank GF(2) certificates whose ranks equal
   the matrix min-dimension (hence exact rank over `C`):
   - `n=2`: `p=1, a'=3`, rank 12, divisor 2 ⇒ `Rbar(M_2) ≥ 6 = 2n²−n`;
   - `n=3`: `p=2, a'=5`, rank 90, divisor 6 ⇒ `Rbar(M_3) ≥ 15 = 2n²−n`;
   - `n=4`: `p=3, a'=7`, rank 560, divisor 20 ⇒ `Rbar(M_4) ≥ 28 = 2n²−n`;
     (`p=1, a'=3` gives 24 as a second certificate);
   - `n=5`: `p=4, a'=9`, rank 3150, divisor 70 ⇒ `Rbar(M_5) ≥ 45 = 2n²−n`;
   - rectangular `(3,4,4)`: `p=3, a'=7`, rank 420, divisor 20 ⇒
     `Rbar(M_{3,4,4}) ≥ 21` (dimension cap `176/7`, ceil 26).
   **Dimension-cap no-go.** Over every linear leg-0 subspace of dimension
   `d ≤ dim A` and every `p`, the rank bound is at most
   `min(C(d,p)·dim B, C(d,p+1)·dim C)/C(d−1,p)`. Exact maxima over all
   `d,p` and all three leg orientations:
   `M_2: 6` (so Koszul cannot prove the true border rank `7`);
   `M_3: 81/5 = 16.2` (ceil 17; cannot improve the known 17);
   `M_4: 30 < 31` (strictly cannot reach the elementary `2n²−1=31` bound);
   `M_5: 625/13 = 48.077` (ceil 49; cannot improve 49);
   `(3,4,4): 176/7 = 25.14` (ceil 26); `(2,2,3): 9`; `(3,3,4): 108/5`.
   This is a clean no-go for all determinantal/Koszul flattening lower-bound
   attempts in these formats.

4. **`Q(M_5)` and rectangular `(3,4,4)` frontier (Section 5).** Own exact
   results: explicit coordinate matching of size `12` into `M_5` (verified
   contraction to `<12>_3`) and exact integer-refinement upper `15`, so
   `Q(M_5) ∈ [12,15]`; the committed sibling odd-side equality exclusion
   (audited from the unrefereed Hexagon note, cited as text) sharpens to
   `[12,14]`. Exhaustive clean coordinate-box maxima reproduced:
   `(2,2,3):3`, `(2,2,4):4`, `(2,3,4):4`, `(3,3,4):6`, `(3,4,4):7`,
   `(4,4,4):9`, `(5,5,5):12` (M_5 search 1545 patterns, 44525 DFS nodes).
   `Q(M_{3,4,4}) ∈ [7,8]` remains open; no size-8 non-coordinate witness was
   found. Exact equality arithmetic for `n=8` (`s=4`): `t_i+u_i=4` for all
   `i`, with distributions `p=q`, `r=8−2p` (`p=0..4`). Selected exact table:
   `(2,2,3)=3`, `(2,2,4)=4`, `(2,3,4)=4`, `(3,3,4)=6`, `(4,4,4)=9`,
   `(1,2,3)=2`; open windows `(3,4,4) [7,8]`, `(5,5,5) [12,15]` own
   (cited `14`).

5. **Profiles, class-K blindness and candidate spectral point no-gos
   (Theorem F2-6, Section 6).** For every `n ∈ {2,3,4,5}` the pair
   `(Δ_{n²}, M_n)` has matched complete labelled bipartite profile
   `[n²,n²,n²]` flat and balanced; gauge points and singleton quantum
   functionals both take value `n²` (class K blind). Slice invariants:
   `M_n` has slice-space dimension `n²`, maxrank `n²`, **zero** rank-one
   slices (`rank S(C)=n·rank(C)≥n≥2`) so rank-one span dimension
   `rho_1=0`, whereas `Δ_{n²}` has `dim=n²`, `maxrank=n²`, `rho_1=n²`.
   Thus `rho_1` separates unconditionally, while gauge/maxrank are blind.
   Candidate spectral point no-gos: normalized geometric rank fails
   `GR(M_2)=3 < 4 = Q~(M_2)` and multiplicativity
   `GR(M_2)²=9 ≠ 12=GR(M_4)` (KMZ formula over `C`); border subrank `Qbar`
   fails identically (`3<4`, `9≠12`). The normalized `p=1` Koszul functional
   `rho_1^K` is normalized (`4` on `Δ_4`) but fails multiplicativity
   (`rho_1^K(M_2)=16/3`, `rho_1^K(M_4)=256/15 ≠ 256/9`) and additivity
   (`rho_1^K(M_2⊕M_2)=64/7 ≠ 32/3`). Non-square rectangular formats have no
   matched-profile diagonal partner (`ab=ac=cb ⇔ a=b=c`; 4 square of 64
   formats in `[1..4]^3`), so gauge points already distinguish them from
   every `Δ_r`.

6. **Asymptotic sandwiches and `ω>2` equivalences (Theorem F2-7,
   Section 7).** Exact reduced bound `ω ≤ 2371552/1000000 = 74111/31250`
   (VVWXZ24 arXiv:2307.07970v2 abstract, fetched). Exact integer brackets
   against `2^ω,3^ω,4^ω,5^ω,8^ω` (all verified by big-integer exact
   comparisons): `4 ≤ 2^ω < 6`, `9 ≤ 3^ω < 14`, `16 ≤ 4^ω < 27`,
   `25 ≤ 5^ω < 46`, `64 ≤ 8^ω < 139`. With `Q~(M_n)=n²` (WZ25 Theorem 4.22
   for every `m`, located and quoted) and `R~(M_{2^k})=2^{kω}` (tensor-power
   homogeneity + definition of `ω`), the matched pair `Δ_{n²}/M_n` admits a
   universal spectral separator iff `R~(M_n)>n²`, i.e. iff **`ω>2`** for
   `n=2^k` (primary) and for general `n` conditional on the standard
   `R~(M_n)=n^ω`. Rectangular `Q~` sandwiches: `(2,2,4)` exact `4` and
   min-dim-1 `(1,2,3)` exact `2`; square `M_n` windows collapse to exact
   `Q~(M_n)=n²` by WZ25; non-square rectangular windows recorded, e.g.
   `(2,2,3) [3,4]`, `(2,3,4) [4,6]`, `(3,3,4) [6,9]`, `(3,4,4) [7,12]`.
   **No proof of `ω>2` is given or claimed.**

7. **Honest negatives and residual risks (Sections 8/10).** No `ω>2`; no new
   size-13 `M_5` or size-8 `(3,4,4)` witness; exact `Q(M_5)`, `Q(3,4,4)`,
   exact `R(M_3)`, exact `R(M_4)` and `Qbar` over `Q` remain open; Koszul
   cannot improve 17/31/49 (M_4 cap strictly below 31); lower bounds for
   `R(M_3)`, `R(M_4)`, border-rank bounds and the `Q(M_5)≤14` sharpening are
   cited external/committed results (the last via an unrefereed AI note);
   2026 all-field and `F_2` lower bounds are unrefereed context only.

---

## 1. Definitions, fields, hypotheses and caps

- **Tensor convention.** A 3-tensor `T ∈ V_0⊗V_1⊗V_2`. Restriction
  `S ≤ T` iff `S = (A_0⊗A_1⊗A_2)T` with linear maps `A_i`; rank `R`,
  subrank `Q`, border rank `Rbar`, border subrank `Qbar`; asymptotic
  `R~(T)=lim_n R(T^{⊗n})^{1/n}`, `Q~(T)=lim_n Q(T^{⊗n})^{1/n}`.
  Matrix multiplication tensor
  `M_{b,a,c} = Σ_{i∈[b],j∈[a],k∈[c]} E^{b×a}_{ij} ⊗ E^{a×c}_{jk} ⊗ E^{c×b}_{ki}`
  with leg labels `(i,j)→i·a+j` (dim `ba`), `(j,k)→j·c+k` (dim `ac`),
  `(k,i)→k·b+i` (dim `cb`); `M_n = M_{n,n,n}` (leg dim `n²`).
  `Δ_r = <r>_3 = Σ_{j=0}^{r-1} e_j⊗e_j⊗e_j`.
- **Universal spectral points.** `φ` restriction-monotone, additive under
  direct sum, multiplicative under tensor product, normalized
  `φ(<r>_3)=r` (CVZ arXiv:1709.07851v3; `Q~=min_φ φ`, `R~=max_φ φ`,
  Proposition 1.6); class K = gauge (cut) points plus singleton quantum
  functionals (`F^θ` on a balanced tensor of local dimension `d` equals
  `d`).
- **Koszul flattening.** For `T ∈ A⊗B⊗C`, `p ≥ 0`:
  `K_p(T): Λ^p A ⊗ B^* → Λ^{p+1} A ⊗ C`,
  `ω⊗β ↦ Σ_{i,j,k} T^{ijk} β(b_j) (ω∧a_i)⊗c_k`. For a rank-one tensor
  `rank K_p(T)=binom(dim A−1,p)`. Hence if `Rbar(T) ≤ r` then
  `rank K_p(T) ≤ r·binom(dim A−1,p)` (upper semicontinuity/rank
  semicontinuity along a border-rank degeneration), so
  `Rbar(T) ≥ rank K_p(T)/binom(dim A−1,p)` over `C`. If
  `T'=(P⊗id⊗id)T` for a projection `P: A→A'` of rank `d`, then
  `Rbar(T) ≥ Rbar(T')` and the divisor is `binom(d−1,p)`.
  (Landsberg–Ottaviani 2015; survey arXiv:2208.00857v1 Sec. 2.2.1,
  Theorem 2.2.)
- **GF(2) rank certificate.** All Koszul matrices here are integer matrices
  built from support coefficients `±1`. `rank_{F_2}(K) ≤ rank_Q(K) = rank_C(K)`.
  For every subspace certificate below the GF(2) rank equals the smaller
  matrix dimension, which forces exact equality over `C` (the rank cannot
  exceed the smaller dimension). For full-leg tables where GF(2) rank is
  below the min dimension, only the inequality is used and it yields a
  certified (possibly non-sharp) lower bound.
- **Fields.** Finite certificates over `Q` and `GF(2)`; asymptotic/spectral
  statements over `C` via cited theorems; the KMZ border/GR formula is over
  an algebraically closed field `C`.
- **Caps** (`results.json.parameters.caps`): 5 Kronecker checks; 23-term
  algorithms; 48 rational triads with denominators dividing 8; Koszul full
  tables `p=0..3` (M_2), `0..8` (M_3), `0..2` (M_4), `0..1` (M_5); 6
  explicit subspace certificates, max matrix 3150×3150 (GF(2) bitsets);
  coordinate-box formats 7, max 1545 patterns / 50000 DFS nodes (actual
  44525 for `(5,5,5)`); `n ∈ {2,3,4,5,8}` omega brackets. Bounded exact
  computations certify finite facts only.

---

## 2. Theorem F2-1 — exact structural, tensor-power and rectangular identities

**Theorem F2-1 (proved, exact over `Z`).**

(a) For positive integers,
`M_{b,a,c} ⊗ M_{d,e,f} = M_{bd,ae,cf}` under the block matrix-unit
relabeling
`((i_1,j_1)⊗(i_2,j_2)) ↦ (i_1 d+i_2, j_1 e+j_2)` on leg 0,
`((j_1,k_1)⊗(j_2,k_2)) ↦ (j_1 e+j_2, k_1 f+k_2)` on leg 1,
`((k_1,i_1)⊗(k_2,i_2)) ↦ (k_1 f+k_2, i_1 d+i_2)` on leg 2.
Exact checks pass for `(2,2,2)⊗(2,2,2)=M_4` (support 64),
`(2,2,3)⊗(2,2,3)=M_{4,4,9}` (support 144),
`(2,3,4)⊗(2,2,2)=M_{4,6,8}` (support 192),
`(3,4,4)⊗(2,2,2)=M_{6,8,8}` (support 384), and
`M_3⊗M_3=M_9` (support 729).

(b) Coordinate restriction: whenever `b,a,c ≤ N`, the terms of `M_N` with
`i<b,j<a,k<c` map bijectively onto `M_{b,a,c}`. Exact checks:
`M_{3,4,4} ≤ M_4`, `M_{2,2,3} ≤ M_3`, `M_{2,2,4} ≤ M_4`,
`M_{1,2,3} ≤ M_3`.

(c) Block direct sum: the coordinate subset `[5]=[3]∪[2]` of `M_5` gives
`M_5 ≥ M_3 ⊕ M_2` exactly (selected support `27+8=35` matches the ambient
union of block terms). Using cited `Q(M_3)=6`, `Q(M_2)=2` this yields only
`Q(M_5) ≥ 8`, weaker than the coordinate matching lower bound `12`.

*Proof.* For (a), decode the source support labels and substitute the
block label maps; both sides are sets of triples of the same size
`(bac)(def) = (bd)(ae)(cf)` and the map is a bijection; exact checks in
`core.kronecker_mm_check`. For (b), the coordinate maps select leg
coordinates with `i<b`, `j<a`, `k<c`; decoding `M_N`'s support leaves
exactly the support of `M_{b,a,c}` (`core.restriction_M_to_N`). For (c),
terms with `(i,j,k)` all in `[3]^3` or all in `{3,4}^3` are precisely the
direct sum of the two block multiplication tensors (`core.direct_sum_M5_check`).
∎

*Certificates.* `data/results.json: identities` (all `equal` true;
supports/dims recorded).

---

## 3. Theorems F2-2/F2-3 — exact rank upper bounds `R(M_3) ≤ 23`, `R(M_4) ≤ 48`

### 3.1 Laderman and CBH 23-term `M_3` certificates

The explicit products `P01..P23` and 9 output formulas of the Laderman
scheme were taken from Courtois–Bard–Hulme arXiv:1108.2830v3 Sec. 2.4
(originally Laderman, Bull. AMS 82(1) 1976, 126–128). Each product is a
pair of length-9 integer covectors `(A_p,B_p)` in the entries `a_{ij}` and
`b_{ij}`; the nine output formulas assemble a length-9 integer vector `C_p`
of coefficients of `c_{ij}`. Mapping the output leg by the transpose
(`c_{ij} ↦` leg-2 label `(j,i)`) to the convention of
`matrix_mult_tensor(3,3,3)` gives the exact identity
`Σ_{p=1}^{23} A_p⊗B_p⊗C_p = M_3` over `Z` (`core.laderman_m3_check`,
`equal_to_M3=true`, support 27).

The Courtois–Bard–Hulme new 23-term scheme (Sec. 2.5) was verified the same
way (`core.cbh_m3_check`, `equal_to_M3=true`). For both schemes we also
computed the exact rank over `Q` of each of the `3·23 = 69` 3×3 coefficient
matrices `A_p,B_p,C_p`:

| scheme | rank 1 | rank 2 | rank 3 | rank-3 product indices |
|---|---:|---:|---:|---|
| Laderman Sec. 2.4 | 51 | 12 | 6 | `P01,P03,P06,P10,P11,P14` |
| CBH Sec. 2.5 | 47 | 20 | 2 | `P18,P20` (both `A` matrices) |

This reproduces exactly the source's inequivalence diagnostic (CBH
Theorem 4.1.1: the rank multiset of the `3r` coefficient matrices is an
invariant of the isotropy action; the source reports 6 rank-3 matrices in
Laderman and 2 in the new solution). Therefore `R(M_3) ≤ 23` over `Q` and
over every ring.

### 3.2 Rational 48-term `M_4` certificate

We parsed the explicit TriadSet file `4x4x4_tensor.mpl.bz2` linked from the
fmm catalogue page for `⟨4×4×4:48⟩` (the page attributes the rational
variant to Dumas–Pernet–Sedoglavic; the companion paper is
arXiv:2506.13242v7, whose abstract states 48 multiplications with rational
coefficients valid over rings with `char != 2`). The 48 triples of 4×4
rational matrices `(A_p,B_p,C_p)` were scaled to integer triples with a
rational weight `1/L^3`, where `L ∈ {1,2,4,8}` clears denominators of the
triad. Direct exact summation gives
`Σ_p w_p A_p⊗B_p⊗C_p = M_4` over `Q` (`core.m4_48_check`,
`equal_to_M4=true`, support 64). Exact ranks of the three 4×4 matrices in
each triad give the rank type distribution
`(1,1,1): 32`, `(2,2,2): 16`, i.e. the polynomial
`32·XYZ + 16·X²Y²Z²`, matching the catalogue's stated type exactly.
Therefore `R(M_4) ≤ 48` over `Q` and over any ring with `char != 2`.

### 3.3 Resulting brackets and cited lower bounds

| tensor | rank bracket | border-rank bracket | lower-bound source | upper source |
|---|---|---|---|---|
| `M_2` | `7` exact | `7` exact | Landsberg 2006 title/Thm 4.1; Strassen 1969 | committed 7-term / border≤rank |
| `M_3` | `[17,23]` | `[17,23]` | CHL19 arXiv:1911.07981 item (iii): `Rbar(M_3)≥17` | own exact 23-term certificates |
| `M_4` | `[31,48]` | `[29,48]` | Landsberg Thm 4.1 `2r²−1=31`; Landsberg–Michałek `2n²−⌈log₂n⌉−1=29` | own exact rational 48-triad certificate |
| `M_5` | not bracketed here | `[46,125]` | Landsberg–Michałek formula at `n=5` gives 46; own Koszul certificate gives 45 | trivial support decomposition 125 |

The lower bounds are **external cited theorems** and are not re-proved in
this lane; the CHL19 abstract was fetched (`my0z0kwmq3zabv`), the
Landsberg/Landsberg–Michałek bounds via the fetched survey
(`my0z0lic57og61`). Unrefereed 2026 context (not used as lane evidence):
Zenodo 24979806 claims all-field `R_K(<4,4,4>) ≥ 37`,
`R_K(<3,4,4>) ≥ 32`, `R_K(<3,3,4>) ≥ 26`; Tomar (alphaXiv 2026) claims
`R_{F_2}(M_4) ≥ 35` and `R_{F_2}(<3,4,4>) ≥ 31`; the fmm catalogue lists
Sedoglavic–Smirnov (arXiv:2101.12568) rank `≤98` and border rank `≤89` for
`M_5` (not verified in lane).

---

## 4. Theorems F2-4/F2-5 — exact Koszul flattening certificates and the determinantal barrier no-go

### 4.1 Theorem statement (verified rank formula)

Let `T ∈ A⊗B⊗C`, `A` dimension `a`, `p ∈ {0,...,a−1}`. For a rank-one
tensor `u⊗v⊗w`, the Koszul flattening
`K_p(T): Λ^p A⊗B^* → Λ^{p+1}A⊗C` has rank `binom(a−1,p)`:
indeed `K_p(ω⊗β) = (ω∧u)·β(v)⊗w` and `ω↦ω∧u` has rank
`binom(a,p) − binom(a−1,p−1) = binom(a−1,p)`. By linearity and rank
semicontinuity, `rank K_p(T) ≤ Rbar(T)·binom(a−1,p)`, so over `C`
`Rbar(T) ≥ rank K_p(T)/binom(a−1,p)`. Restricting leg 0 to a
`d`-dimensional subspace replaces `a` by `d`.

**Exact subspace certificates** (all P matrices are integer 0/1 matrices
acting on leg 0; GF(2) rank = min matrix dimension, hence exact rank over
`C`):

| certificate | format | `p` | `d` | matrix | rank | divisor | certified `Rbar ≥` |
|---|---|---:|---:|---|---:|---:|---:|
| `M2_p1_a3` | `M_2` | 1 | 3 | 12×12 | 12 | `C(2,1)=2` | **6** (`2n²−n`) |
| `M3_p2_a5` | `M_3` | 2 | 5 | 90×90 | 90 | `C(4,2)=6` | **15** (`2n²−n`) |
| `M4_p1_a3` | `M_4` | 1 | 3 | 48×48 | 48 | `C(2,1)=2` | 24 |
| `M4_p3_a7` | `M_4` | 3 | 7 | 560×560 | 560 | `C(6,3)=20` | **28** (`2n²−n`) |
| `M5_p4_a9` | `M_5` | 4 | 9 | 3150×3150 | 3150 | `C(8,4)=70` | **45** (`2n²−n`) |
| `M344_p3_a7` | `M_{3,4,4}` | 3 | 7 | 560×420 | 420 | `C(6,3)=20` | **21** |

These reproduce the Landsberg–Ottaviani bound `2n²−n` (the `p=n−1`,
`d=2n−1` choice) exactly for `n=2,3,4,5` by finite explicit subspace
certificates, and give a self-contained exact `Rbar(M_{3,4,4}) ≥ 21`.

*Full-leg tables (GF(2) ranks, valid lower bounds).* `M_2`: `p=0..3`
ranks `4,16,16,4`, bounds `4,6,6,4`. `M_3`: `p=0..8` ranks
`9,81,324,711,918,711,324,81,9`, GF(2) bounds
`9,11,12,13,14,13,12,11,9` (note the full-leg `p=4` rank 918 gives 14,
weak compared with the subspace certificate 15). `M_4`: `p=0,1,2` ranks
`16,256,1920`, bounds `16,18,19`. `M_5`: `p=0,1` ranks `25,625`, bounds
`25,27`.

### 4.2 Dimension-cap no-go

For any leg-0 subspace of dimension `d ≤ a` and any `p`, the maximum
possible value of the Koszul lower bound is
`cap(d,p) = min(C(d,p)·dim B, C(d,p+1)·dim C) / C(d−1,p)`.
Exact maxima over all `1≤d≤dim A`, `0≤p<d`, and all three leg orientations:

| format | leg dims | max cap (exact) | ceil | consequence |
|---|---|---:|---:|---|
| `M_2` | `(4,4,4)` | `6` | 6 | `< 7`: Koszul cannot prove `Rbar(M_2)=7` |
| `M_3` | `(9,9,9)` | `81/5 = 16.2` | 17 | cannot exceed known `Rbar≥17` |
| `M_4` | `(16,16,16)` | `30` | 30 | **strictly `< 31 = 2n²−1`** |
| `M_5` | `(25,25,25)` | `625/13 ≈ 48.077` | 49 | cannot improve `49` |
| `(2,2,3)` | `(4,6,6)` | `9` | 9 | — |
| `(3,3,4)` | `(9,12,12)` | `108/5 = 21.6` | 22 | — |
| `(3,4,4)` | `(12,16,12)` | `176/7 ≈ 25.143` | 26 | own certificate 21, cap 26 |

Thus: no Koszul (or single Koszul-flattening) lower-bound argument can
prove `Rbar(M_2) ≥ 7`, can strictly improve `Rbar(M_3) ≥ 17`, can reach
the elementary `2n²−1=31` for `M_4`, or can improve `49` for `M_5`. This is
the precise determinantal barrier for these small formats (cf. Landsberg
survey §2.2.1: limit `2n²−1`; here the dimension cap is sharper in some
cases, notably `M_4` cap 30).

*Theorem status.* The rank formula and bound are cited from
Landsberg–Ottaviani (survey Theorem 2.2 / §2.2.1); the subspace certificates,
full tables and dimension caps are exact lane computations (GF(2) bitsets).
Finite GF(2) rank certificates prove exact ranks over `C` only when they
saturate the matrix min dimension, which they do for all six subspace
certificates.

### 4.3 Candidate spectral point no-go: normalized Koszul functional

Define `rho_1^K(T) = rank K_1(T)/binom(dim A−1,1)` on leg 0. Exact values
(the three full-domain ranks equal the domain dimension, so they are exact
over `C`; `K_1(Δ_4)` rank over `Q` was computed by exact rational
elimination):
`rho_1^K(M_2)=16/3`, `rho_1^K(M_4)=256/15`,
`rho_1^K(M_2⊕M_2)=64/7`, `rho_1^K(Δ_4)=4`.
It is normalized on `Δ_4` but fails multiplicativity
(`256/15 ≠ (16/3)^2 = 256/9`) and additivity
(`64/7 ≠ 32/3`), so it is not a universal spectral point. (It is also
not the only candidate killed: see §6 for geometric rank and border
subrank.)

---

## 5. `Q(M_5)` and rectangular `(3,4,4)` frontier

### 5.1 Bounds and explicit witnesses

- `Q(M_5) ≥ 12`: explicit coordinate matching of size 12 (triples from the
  exhaustive clean-box search; `core.coordinate_restriction_ok(5,5,5,·)`
  certifies exact contraction to `<12>_3`). The matching uses the standard
  pattern `{(0,i,i),(i,0,i),(i,π(i),0)}` for `i=1..4` with `π` the 4-cycle.
- `Q(M_5) ≤ 15`: exact integer-refinement quadratic bound (audited and
  re-derived in committed `round18_mm_rank_sandwich` from the unrefereed
  Hexagon note; the arithmetic is rechecked here by
  `core.integer_refinement_upper(5,5,5)=15`).
- `Q(M_5) ≤ 14`: committed sibling odd-side equality exclusion for
  `r=5` (`k=3`, exhaustive graph certificate in that lane; not re-proved
  here) gives strict `<15`. Hence the honest current window is `[12,14]`,
  with own self-contained exact evidence `[12,15]`.
- `Q(M_{3,4,4}) ≥ 7`: explicit coordinate matching
  `[(0,1,0),(0,2,1),(0,3,2),(1,0,0),(1,3,3),(2,0,1),(2,1,3)]`,
  contraction certified to `<7>_3`.
- `Q(M_{3,4,4}) ≤ 8`: exact integer refinement at `(b,a,c)=(3,4,4)` gives
  8 (`core.integer_refinement_upper(3,4,4)=8`); flattening upper is 12.
  Therefore `Q(M_{3,4,4}) ∈ [7,8]` remains **open**.

### 5.2 Selected exact rectangular table

| dims `(b,a,c)` | leg dims | coordinate lower | int-refine upper | flatten upper | final window | `Qbar_C` (KMZ) | `Q~` window |
|---|---|---:|---:|---:|---|---:|---|
| `(1,2,3)` | `(2,3,6)` | 2 | 2 | 2 | **2 exact** | 2 | `[2,2]` |
| `(2,2,3)` | `(4,6,6)` | 3 | 3 | 4 | **3 exact** | 4 | `[3,4]` |
| `(2,2,4)` | `(4,8,8)` | 4 | 4 | 4 | **4 exact** | 4 | `[4,4]` |
| `(2,3,4)` | `(6,12,8)` | 4 | 4 | 6 | **4 exact** | 6 | `[4,6]` |
| `(3,3,4)` | `(9,12,12)` | 6 | 6 | 9 | **6 exact** | 8 | `[6,9]` |
| `(3,4,4)` | `(12,16,12)` | 7 | 8 | 12 | `[7,8]` open | 10 | `[7,12]` |
| `(4,4,4)` | `(16,16,16)` | 9 | 9 | 16 | **9 exact** | 12 | `[9,16]` (square exact `16`) |
| `(5,5,5)` | `(25,25,25)` | 12 | 15 | 25 | `[12,15]` own | 19 | `[12,25]` (square exact `25`) |

For square `M_n`, WZ25 Theorem 4.22 gives `Q~(M_n)=n²` exactly, so the
asymptotic square windows collapse to `n²` even though finite `Q(M_n)` is
open. For non-square formats the `Q~` windows `[lower, flatten]` are exact
sandwiches (the lower from the coordinate matching, the upper from the
gauge/flattening spectral point). `Qbar_C` is over `C` by KMZ Theorem 6.1
(sorted matrix dimensions `(e,h,l)`: `eh − floor((e+h−l)²/4)` if `e+h≥l`).

### 5.3 Exhaustive clean coordinate-box maxima (reproduced)

Exhaustive partial-injection row-pattern clique search (declared cap 2000
patterns; actual max 1545 at `(5,5,5)`):

`(2,2,3): 3` (12 patterns), `(2,2,4): 4` (20),
`(2,3,4): 4` (72), `(3,3,4): 6` (72), `(3,4,4): 7` (208),
`(4,4,4): 9` (208), `(5,5,5): 12` (1545 patterns, 44525 DFS nodes,
certified contraction). Thus clean coordinate boxes cannot produce a
size-13 `M_5` witness or a size-8 `(3,4,4)` witness.

### 5.4 Equality arithmetic for `(3,4,4)`

At `(b,a,c)=(3,4,4)`, the binding integer-refinement rotation is `a=3`
(`s=4`, `b=c=4`, `n=8`). Equality in the recovery-time/Cauchy–Schwarz proof
requires `t_i+u_i=4` for all `i=1..8`, `Σt_i=Σu_i=16`. Writing
`p=#{t=1}`, `q=#{t=3}`, `r=#{t=2}`, the equations give `p=q`,
`r=8−2p`, `p=0..4` (all five distributions valid:
`(p,q,r)=(0,0,8),(1,1,6),(2,2,4),(3,3,2),(4,4,0)`). This does not rule out
`n=8` and remains the precise constraint for a hypothetical size-8 witness.

---

## 6. Theorem F2-6 — profiles, class-K blindness and candidate spectral point no-gos

**Profiles.** For `n=2,3,4,5`, `M_n` and `Δ_{n²}` both have complete
labelled bipartite profile `[n²,n²,n²]`, all cuts flat (for `M_n` the Gram
row norms are `(n,n,n)` on the three cuts; for `Δ_{n²}` they are `(1,1,1)`),
both balanced (all singleton marginals proportional to the identity). Thus
`(Δ_{n²}, M_n)` is a matched complete-bipartite-spectrum pair for every
`n≥2`. For rectangular `M_{b,a,c}` and `Δ_r`, profiles are
`(ba, ac, cb)` flat vs `(r,r,r)`; equality requires `ab=ac=cb`, i.e.
`a=b=c` (positive integers). All 64 formats in `[1..4]^3` check: exactly 4
square formats have equal profile, 60 non-square profiles are separated by
gauge points.

**Class K blindness.** Gauge points take `n²` on both tensors. Singleton
quantum functionals on a balanced tensor of local dimension `d=n²` take
`d=n²` (`F^θ = ∏ d_i^{θ_i}` by CVZ Theorem 3.30/Corollary 3.31). Hence no
point in class K separates `Δ_{n²}` from `M_n`.

**Slice invariants and unconditional `rho_1` separation.** For `M_n` the
leg-0 slice space is `{C^T ⊗ I_n}`-like: every slice `S(C)` satisfies
`rank S(C)=n·rank(C) ∈ {0,n,2n,...,n²}`. Therefore
`dim W(M_n)=n²`, `maxrank(W)=n²`, and there is no nonzero rank-one slice
for `n≥2`, so `rho_1(W(M_n))=0`. For `Δ_{n²}`, `W` is the `n²`-dimensional
diagonal space containing `n²` rank-one slices, so `dim W=n²`,
`maxrank=n²`, `rho_1=n²`. Hence `rho_1` separates `Δ_{n²}` and `M_n`
unconditionally for all `n≥2`, while `dim W` and `maxrank` are blind.
For `M_{3,4,4}`: `dim W=12`, `maxrank=4·min(3,4)=12`, `rho_1=0` (no
rank-one slices since `c=4≥2`).

**Candidate spectral point no-gos** (all exact values):
1. Geometric rank `GR`: `GR(M_2)=3`, `GR(M_4)=12`, `GR(Δ_r)=r`.
   `GR(M_2)=3 < 4 = Q~(M_2)` (WZ25 Theorem 4.22) contradicts the necessary
   inequality `φ ≥ Q~` of a universal spectral point; also
   `GR(M_2)²=9 ≠ 12=GR(M_4)` fails multiplicativity. So normalized
   geometric rank is **not** a universal spectral point.
2. Border subrank `Qbar`: `Qbar(M_2)=3`, `Qbar(M_4)=12`,
   `Qbar(Δ_r)=r`; same two failures (`3<4`, `9≠12`). So `Qbar` is **not** a
   universal spectral point.
3. `p=1` normalized Koszul functional: normalized on `Δ_4` but fails
   multiplicativity (`256/15 ≠ 256/9`) and additivity (`64/7 ≠ 32/3`).
4. Class K is blind on `Δ_{n²}/M_n` for all `n=2..5`.

The geometric rank and border subrank values over `C` are from KMZ
arXiv:2002.09472v3 Theorem 3/6.1 (fetched in committed siblings; formula
rechecked exactly for `(2,2,2)`, `(4,4,4)`, squares and rectangles).
`GR(Δ_r)=r` is immediate from the definition: `Δ_r(x,y,·)=0` iff
`x_i y_i=0` for all `i`, a codimension-`r` coordinate condition.

---

## 7. Theorem F2-7 — asymptotic sandwiches and `ω>2` equivalences

### 7.1 Exact rational `ω` arithmetic

VVWXZ24 arXiv:2307.07970v2 abstract (fetched `my0zgejkut0d7m`) states
`ω ≤ 2.371552 = 2371552/1000000 = 74111/31250` (reduced by gcd 32).
Exact integer comparisons (verified by Python big integers, stored in
`results.json`):
`2^ω < 6` (`2^74111 < 6^31250`, and `2^ω ≥ 4`), `3^ω < 14`,
`4^ω < 27`, `5^ω < 46`, `8^ω < 139`; also simple rational witnesses
`2^12<7^5`, `3^12<14^5`, `4^12<28^5`, `5^12<48^5` all hold. Strict
endpoint statement: for `n≥2`, `n^ω > n²` iff `ω > 2`; **no proof of
`ω>2` is given or claimed**.

### 7.2 Endpoints and matched-pair equivalences

- `Q~(M_m)=m²` for every `m` (WZ25 Theorem 4.22, located in the fetched
  PDF and quoted: *"For every m ∈ N, Q~(MM_m) = m². In particular,
  Q~(MM_2)=4."*). Hence `Q~(M_n)=n²` exactly for all `n`, and
  `Q~(Δ_{n²})=n²`.
- `R~(M_{2^k})=2^{kω}` by tensor-power homogeneity
  (`M_{2^k}=M_2^{⊗k}`; `2^ω=R~(M_2)` by definition of `ω`, CVZ_GRAPH
  Def. 1.1.22 / Prop. 1.1.16). For general `n`, `R~(M_n)=n^ω` is the
  standard consequence of the definition of `ω` (WZ25 introduction:
  `ω` is the smallest real with `R~(MM_n) ≤ n^ω`; primary evidence here is
  `n=2` and powers of two; general-`n` rows are marked conditional).
- For the matched pair `Δ_{n²}/M_n` (`n≥2`): every universal spectral point
  has `φ(Δ_{n²})=n²` and `φ(M_n) ≥ Q~(M_n)=n²`; a strict spectral separator
  exists iff `max_φ φ(M_n)=R~(M_n) > n²`, iff `ω>2` (for `n=2^k` primary;
  general `n` conditional on `R~(M_n)=n^ω`). Exact bracket rows:
  `n=2: R~(M_2)∈[4,6)`, `n=3:[9,14)`, `n=4:[16,27)`, `n=5:[25,46)`.
  Combined with own finite rank upper bounds, `R~(M_3)≤23`, `R~(M_4)≤48`.
- Powers of two: `k=1,2,3` give `Q~=4,16,64` and
  `R~=2^{kω} ∈ [4,6), [16,27), [64,139)` respectively.
- Decoupling ledger: class K is blind; single-copy `rho_1` separates
  `Δ_{n²}/M_n` unconditionally (0 vs n²); no unconditional universal
  spectral separator is constructed or claimed; spectral separation stays
  equivalent to `ω>2` (the open threshold).

### 7.3 Asymptotic rectangular sandwiches

For any format, `Q~(M_{b,a,c})` lies between the coordinate lower bound `Q`
and the minimum cut flattening rank `min(ab,ac,cb)` (a gauge spectral point
upper bound). Exact rows: `(2,2,4)` → `4`; min-dim-1 `(1,2,3)` → `2`;
square `M_n` → `n²` by WZ25. Non-square windows: `(2,2,3) [3,4]`,
`(2,3,4) [4,6]`, `(3,3,4) [6,9]`, `(3,4,4) [7,12]`. No exact asymptotic
value is claimed for these non-square formats.

---

## 8. Honest negatives, open ledger and residual risks

**Honest negatives.**

1. No proof of `ω>2`; no unconditional universal spectral separator for
   any matched complete-bipartite-spectrum pair is constructed.
2. No new size-13 restriction into `M_5` and no new size-8 restriction into
   `M_{3,4,4}` was found. Exact `Q(M_5)` remains unknown in `[12,14]`
   (own exact interval `[12,15]`) and exact `Q(M_{3,4,4})` in `[7,8]`.
3. Koszul flattening cannot improve the known lower bounds by exact
   dimension caps: `M_2` cap `6<7`; `M_3` cap `81/5` (ceil 17, no
   improvement); `M_4` cap `30<31`; `M_5` cap `625/13` (ceil 49, no
   improvement). The `2n²−n` bound is reached by explicit subspace
   certificates for `n=2..5`; `2n²−1` is not reached for `n=2,4`.
4. Exact `R(M_3)`, exact `R(M_4)`, exact `Qbar` over `Q` and exact
   asymptotic `R~(M_5)` are not determined here; rank lower bounds
   `17` (CHL19) and `31` (Landsberg) and border bounds `29`/`46` are cited
   external theorems, not re-proved.
5. The `Q(M_5)≤14` sharpening relies on the committed sibling audit of the
   unrefereed Hexagon note's odd-side equality exclusion; we did not
   re-prove that equality-case argument. The `Q(M_5)≤15` integer refinement
   is self-contained arithmetic here.
6. `GR` and `Qbar` no-go statements use the KMZ formula over `C`; over `Q`
   only the interval `Q ≤ Qbar_Q ≤ KMZ value` is available.
7. Unrefereed 2026 claims (Zenodo all-field lower bounds `R(M_4)≥37`,
   `R(<3,4,4>)≥32`, `R(<3,3,4>)≥26`; Tomar `F_2` bounds `35/31/27`; fmm
   `M_5` rank 98/border 89; Hexagon `Q_2=2`) are recorded as context only
   and are not used as lane evidence.
8. The M_4 rational 48-term decomposition is an exact parsed certificate
   from the fmm catalogue; the source paper arXiv:2506.13242v7 was fetched
   for provenance but the 48-term numerical data itself was not re-derived
   from the paper's isotropy construction.

**Open ledger.** Exact `Q(M_5)`, `Q(M_{3,4,4})` (and the cyclic `(3,4,4)`
formats); exact `R(M_3)`, `R(M_4)`; exact border rank `M_3,M_4`; `Qbar`
over `Q`; exact `Q~(M_{b,a,c})` for non-square rectangular formats; exact
spectral separator / `ω>2`; whether any Koszul flattening on a subspace can
reach `2n²−1` at `n=3` (cap `81/5` allows ceiling 17 only if rank exceeds
`16·70`; our full-leg rank 918 gives 14, and the `p=2,d=5` certificate
gives 15; exact maximum over all subspaces is not determined).

**Residual risks.** (i) External lower bounds are cited from fetched
abstracts/survey, not independently re-proved; CHL19 and Landsberg papers
were not fully read. (ii) `Q(M_5)≤14` depends on an unrefereed AI-generated
note audited in a sibling lane. (iii) GF(2) ranks below the min dimension
give only one-sided certified lower bounds; our exact-rank claims are
restricted to certificates saturating the min dimension. (iv) The
`R~(M_n)=n^ω` general-`n` rows are conditional on the standard definition
argument; primary evidence is `n=2` and powers of two. (v) The rational
M_4 catalogue file's automated download/parse was exact for the checked
triads, but source-version drift on the fmm server is a provenance risk;
the fetched 48-term content is dated to fmm page/arXiv:2506.13242v7
records in Section 9. (vi) Bounded computations certify finite facts only.

---

## 9. Sources with exact versions, URLs, theorem numbers and response ids

1. **J. D. Laderman**, *A noncommutative algorithm for multiplying 3×3
   matrices using 23 multiplications*, Bull. Amer. Math. Soc. 82(1) (1976)
   126–128, DOI `10.1090/S0002-9904-1976-13988-2`,
   <https://doi.org/10.1090/S0002-9904-1976-13988-2>. Used: 23-term
   decomposition of `M_3`.
2. **N. T. Courtois, G. V. Bard, D. Hulme**, *A New General-Purpose Method
   to Multiply 3×3 Matrices Using Only 23 Multiplications*,
   arXiv:1108.2830v3 (19 Aug 2011), <https://arxiv.org/abs/1108.2830>,
   fetched HTML `my0z0klxzbtl0y`, abstract `my0z8p7na00d3g`. Used:
   Sections 2.4–2.5 (Laderman and new 23-term formulas), Theorem 4.1.1
   (rank-multiset invariant; 6 vs 2 rank-3 matrices).
3. **A. Novikov et al. (AlphaEvolve)**, *AlphaEvolve: A coding agent for
   scientific and algorithmic discovery*, Google DeepMind technical report,
   May 2025, arXiv:2506.13131; **fmm catalogue**, *4×4×4:48* page
   <https://fmm.univ-lille.fr/4x4x4.html>, tensor file
   <https://fmm.univ-lille.fr/4x4x4_tensor.mpl.bz2>, fetched response
   `my0z452q4r1lqa`. Rational variant attributed on the page to
   Dumas–Pernet–Sedoglavic. Used: exact parsed 48-triad decomposition and
   type `16X²Y²Z²+32XYZ`.
4. **J.-G. Dumas, C. Pernet, A. Sedoglavic**, *A non-commutative algorithm
   for multiplying 4×4 matrices using 48 non-complex multiplications*,
   arXiv:2506.13242v7 (27 Jul 2026; v1 16 Jun 2025),
   <https://arxiv.org/abs/2506.13242>, fetched HTML `my0z451vo52jtz`,
   abstract `my0z8p4lyaajc7`. Used: rational-coefficient 48-term algorithm
   provenance (abstract; char ≠ 2, Section 4 rational decomposition).
   Also **arXiv:2603.18699v3** (Dumas–Pernet–Sedoglavic, *A more accurate
   rational non-commutative algorithm...*, fetched abstract
   `my0z438oyl6ag6`) recorded as context only.
5. **J. M. Landsberg, G. Ottaviani**, *New Lower Bounds for the Border Rank
   of Matrix Multiplication*, Theory of Computing 11 (2015) 285–298;
   Theorem 2.2 as restated in **J. M. Landsberg**, *Secant varieties and
   the complexity of matrix multiplication*, arXiv:2208.00857v1, §2.2.1
   and Theorem 2.2, fetched HTML `my0z0lic57og61`:
   `Rbar(M_<n>) ≥ 2n²−n` via `(n−1)`-Koszul flattenings; rank-one Koszul
   rank formula/definition.
6. **J. M. Landsberg, M. Michałek**, *A 2n²−log₂(n)−1 lower bound for the
   border rank of matrix multiplication*, IMRN 2018(15) 4722–4733,
   arXiv:1608.07486; Theorem 3.1 restated in `my0z0lic57og61`. Used:
   border-rank lower 29 at `n=4` and 46 at `n=5`.
7. **A. Conner, A. Harper, J. M. Landsberg**, *New lower bounds for matrix
   multiplication and the 3×3 determinant*, Forum of Mathematics, Pi 11
   (2023) e17, DOI `10.1017/fmp.2023.14`, arXiv:1911.07981v1,
   <https://arxiv.org/abs/1911.07981>, fetched abstract
   `my0z0kwmq3zabv`. Used: item (iii) `Rbar(M_3) ≥ 17`; context
   `Rbar(M_<223>)=10`, `Rbar(M_<233>)=14`.
8. **J. M. Landsberg**, *The border rank of the multiplication of 2×2
   matrices is seven*, J. Amer. Math. Soc. 19(2) (2006) 447–459,
   arXiv:math/0407224v3, <https://arxiv.org/abs/math/0407224v3>. Used
   via committed sibling notes: title theorem `Rbar(M_2)=7`; Theorem 4.1
   `rank M_A ≥ 2 dim A−1` (so `R(M_r) ≥ 2r²−1`: 7,17,31 for r=2,3,4).
9. **S. Kopparty, G. Moshkovitz, J. Zuiddam**, *Geometric Rank of Tensors
   and Subrank of Matrix Multiplication*, Discrete Analysis 2023:1,
   DOI `10.19086/da.73322`, CCC 2020 LIPIcs 169 Article 35,
   arXiv:2002.09472v3. Used: Theorem 1/2/3 (body 4.1/5.1/6.1):
   `Q ≤ Qbar ≤ GR`, `Qbar(<e,h,l>) = GR(<e,h,l>) =
   eh − floor((e+h−l)²/4)` (`e+h≥l`, `e≤h≤l`), square `⌈3m²/4⌉`.
   Formula rechecked exactly in lane.
10. **A. Wigderson, J. Zuiddam**, *Asymptotic spectra: theory, applications
    and extensions*, author final 2025, Bull. AMS,
    <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>,
    fetched PDF `my0zggnvbmmbs5`; **Theorem 4.22** located and quoted:
    for every `m ∈ N`, `Q~(MM_m)=m²`, in particular `Q~(MM_2)=4`;
    Example 2.21 tensor products; introduction `ω` via `R~(MM_n)≤n^ω`.
11. **V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou**, *New Bounds for
    Matrix Multiplication: from Alpha to Omega*, SODA 2024,
    arXiv:2307.07970v2, <https://arxiv.org/abs/2307.07970>, fetched
    abstract `my0zgejkut0d7m`: `ω ≤ 2.371552`, `α ≥ 0.321334`.
12. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
    asymptotic spectrum of tensors*, J. Amer. Math. Soc. 36(1) (2023)
    31–79, DOI `10.1090/jams/996`, arXiv:1709.07851v3. Used (via
    committed sibling text): Theorem 1.1, Example 1.4, Proposition 1.6,
    Remark 1.7, Theorem 3.30/Corollary 3.31.
13. **M. Christandl, P. Vrana, J. Zuiddam**, *Asymptotic tensor rank of
    graph tensors: beyond matrix multiplication*, J. comput. complex. 28
    (2019) 57–111, arXiv:1609.07476v2. Used (via siblings): `M_n =
    T_n(C_3)`, `R~(M_2)=2^ω`, graph-tensor min-cut facts.
14. **P. Vrana, J. Zuiddam** (or J. Zuiddam), *The asymptotic spectrum of
    tensors is connected*, arXiv:2611.34664v1 (2026). Used via committed
    siblings for interval `Δ(T)=[Q~(T),R~(T)]` context only; unrefereed.
15. **Q. Peng, P. Wu**, *All-field lower bounds for three small matrix
    multiplication tensors*, Zenodo v1.0.0, 9 Dec 2026,
    DOI `10.5281/zenodo.24979806`, fetched `my0z498lugh63h`. **Unrefereed
    context only**: claims `R_K(<3,3,4>)≥26`, `R_K(<3,4,4>)≥32`,
    `R_K(<4,4,4>)≥37` for every field; not used as lane evidence.
16. **T. S. Tomar**, *The rank of 4×4 matrix multiplication over F_2 is at
    least 35*, alphaXiv preprint (2026),
    <https://www.alphaxiv.org/abs/2612.matrix-multiplication-tensor-rank-lower-bound.pdf>,
    fetched via search `my0z3yb71rzzxp`. **Unrefereed context only**;
    claims `R_{F_2}(M_4)≥35`, `R_{F_2}(<3,4,4>)≥31`,
    `R_{F_2}(<3,3,4>)≥27`.
17. **A. Sedoglavic, A. Smirnov**, *The Tensor Rank of 5×5 Matrices
    Multiplication is Bounded by 98 and Its Border Rank by 89*,
    ISSAC 2021, DOI `10.1145/3452143.3465537`, arXiv:2101.12568. Context
    only (rank 98/border 89 for `M_5`); not verified in lane.
18. **Committed Round-17/18 sibling lane texts read only as text (never
    imported/edited):** `round18_mm_connection/notes.md`,
    `round18_mm_audit/notes.md`, `round18_mm_rank_sandwich/notes.md`
    (quadratic/integer refinement, `Q(M_5)≤14` equality exclusion,
    rectangular table, class K), `round18_mm_decouple/notes.md`,
    `round18_coherent_n6/notes.md`,
    `round18_coherent_group_algebra/notes.md`.

**Bounded novelty comparison (no priority).** The quadratic subrank bound
and equality-case analysis, the `Q(M_5)` and `(3,4,4)` brackets, the
Border/GR formula, `Q~(M_n)=n²`, `R~(M_2)=2^ω`, the Landsberg/CHL border-rank
bounds, the 23-term and 48-term algorithms, and the KMZ/Landsberg–Ottaviani
Koszul framework are prior literature or committed sibling results. This
lane contributes: (i) exact verified re-certification of two 23-term `M_3`
schemes and the rational 48-term `M_4` decomposition (with exact type and
rank-multiset invariants), tightening the lane rank brackets to
`R(M_3)∈[17,23]`, `R(M_4)∈[31,48]`; (ii) exact subspace Koszul
certificates realizing `Rbar ≥ 2n²−n` (`6,15,28,45`) for `n=2..5` and
`Rbar(M_{3,4,4}) ≥ 21`, plus exact all-subspace dimension-cap no-gos
(`M_4` cap 30 < 31, etc.); (iii) exact candidate-spectral-point no-gos for
`GR`, `Qbar` and the normalized Koszul functional, and class-K blindness
for all `n=2..5`; (iv) exact asymptotic `ω` integer brackets
`2^ω<6, 3^ω<14, 4^ω<27, 5^ω<46, 8^ω<139` and the matched-pair
equivalence ledger; (v) reproducible exhaustive coordinate-box maxima and
the exact `(3,4,4)` equality-constraint arithmetic.

---

## 10. Deterministic reproduction and tests

`python3 -m experiments.round18_mm_frontier2.run_all` writes canonical sorted
`data/results.json` (integers/bools/strings/lists/dicts only; no floats, no
`Fraction(` text) and `manifest.json` with SHA-256 of `results.json`, all six
owned source files (`__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`) and `tests/test_round18_mm_frontier2.py`. Runner
runtime is about 1.5 s on the development host (dominated by the `M_5`
coordinate-box clique search, ~1.1 s); all commands stay well below the
120 s timebox.

`tests/test_round18_mm_frontier2.py` checks schema/prefix/owner/round,
manifest hashes against committed files, deterministic rebuild equality,
claims ledger schema/statuses, hygiene (no floats/RNG/clock/sibling imports,
no `Fraction(` in results), all declared checks passing, and independent
recomputation of the Kronecker/restriction/direct-sum identities, the two
23-term schemes and rank multisets, the 48-triad `M_4` sum and type, the
Koszul subspace certificates and dimension caps, the Koszul functional
counterexample, coordinate-box maxima and witness contractions, profiles /
class-K / `rho_1` / spectral no-gos, the omega big-integer brackets and the
matched-pair/powers asymptotic rows. Bounded exact computations certify
finite facts only and are never promoted to asymptotic theorems.
