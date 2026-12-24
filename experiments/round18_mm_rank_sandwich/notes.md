# Round-18 Wave-6 lane `round18_mm_rank_sandwich` — exact finite/asymptotic subrank, rank and border-rank sandwiches for matrix multiplication and related tensors

Owner `round18-mm-rank-sandwich` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MMR-` · base commit `3aad83f` · lane directory
`experiments/round18_mm_rank_sandwich/` · test file
`tests/test_round18_mm_rank_sandwich.py`.

Commands:

```bash
python3 -m experiments.round18_mm_rank_sandwich.run_all
python3 -m pytest -q tests/test_round18_mm_rank_sandwich.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, exact
GF(2) bit labels and exact rational ranks. There is **no floating point, no
randomness, no wall-clock value and no sibling-lane import** in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded exact computations have declared caps and certify
finite facts only; no finite scan is promoted to an unbounded or asymptotic
theorem. Committed sibling lanes were read as text/JSON/TSV only and never
imported or edited.

**Startup web-search / fetch verification (executed before any lane file was
created or edited).** `web_search` response id: **`my0ydngz2w0r0n`**
(Vengrovski Hexagon note, KMZ20, exact subrank queries). `fetch_content`
response ids: `my0ye6wa7x8hqw` (Hexagon page via `r.jina.ai`),
`my0yefn5mnz3je` (Hexagon 7-page PDF text via `r.jina.ai`),
`my0yku4vqcl394` (Wigderson–Zuiddam 2025 final PDF),
`my0ykx4w14y497` (KMZ20 ar5iv HTML), `my0ykz3foznb80` (CVZ ar5iv HTML),
`my0yl1exv0hxxx` (VZ26 ar5iv HTML), `my0yl1p6xirmn9` (CLVW20 abstract),
`my0ylksrmfq3ei` (VVWXZ24 abstract), `my0yllrgu15nc2` (Landsberg ar5iv HTML),
`my0ylkpjg5k8uv` (Alman–Li abstract). Direct fetch of
`https://hexagonmath.org/pdf/2612.04515v1` failed with DNS `EAI_AGAIN`; the
page and PDF text were obtained via `https://r.jina.ai/...` and this failure
is recorded in `results.json sources.failed_fetches`. Exact versions, URLs and
theorem numbers are listed in Section 10.

Status labels: **proved** (self-contained symbolic proof/audit here plus exact
finite certificates), **independently reproduced** (named external theorem
with exact version/theorem number plus exact finite certificate),
**conjectural/open**, **refuted**. No priority over the cited literature or
committed sibling lanes is claimed.

---

## 0. Short verdict

1. **Structural slice theorem (Section 2).** `M_r ⊗ M_s = M_{rs}` under the
   exact block matrix-unit relabeling (`(2,2)->4`, `(2,3)->6`, `(3,3)->9`
   checked exactly). The leg-0 slice space of `M_r` is `blockdiag(C^T,...,C^T)`
   with `r` identical `r×r` blocks, so
   `rank S(c) = r · rank(C) ∈ {0,r,2r,...,r²}`; no nonzero slice has rank
   `<r`. Elementary consequence `R(M_r) ≥ r²+1` for `r≥2` (weaker than the
   cited Landsberg bound `2r²−1`).

2. **Quadratic subrank bound, exact small square values and sharpened windows
   (Sections 3–5).** Over every field,
   `Q(b,a,c) ≤ (a+1)bc/(b+c)` (with cyclic rotations), square
   `Q_r ≤ r(r+1)/2`, strict `−1` for positive even `r`, integer refinement
   `s n ≤ b j(j+1)+c(s−j)(s−j−1)` (`s=a+1`). The bound is audited and
   re-derived here from the recovery-time argument; `Q(b,a,c)` is shown
   `S3`-symmetric (cyclic leg rotation plus transpose duality). Exact values:
   `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9`; **sharpening**
   `Q(M_5) ∈ [12,14]` (previous committed `≤15`), `Q(M_7) ∈ [18,27]`,
   `Q(M_8) ∈ [21,35]`, `Q(M_16) ∈ [45,135]`, `Q(M_32) ∈ [93,527]`.

3. **Odd-side equality exclusion audited; `k=3` finite graph certificate
   (Section 4).** Equality `Q_r = r(r+1)/2` forces rank-one generators,
   simultaneous matrix-unit bases and a `k`-regular tripartite graph in which
   every edge belongs to exactly one triangle. For odd `r=2k−1`, `k≥3`, the
   block-form repeated-neighbourhood argument gives a contradiction; hence
   `Q_r < r(r+1)/2` for `r≥5` odd. For `k=3` (`r=5`) the graph step is
   independently verified exhaustively: `2040` 3-regular bipartite graphs on
   `5+5` vertices, `600` with the forced block form, `0` with two distinct
   block forms, all `600` having a unique repeated class `A\A0` of size `2`.
   The written equality-case lemmas are audited by hand; no proof-assistant
   formalization is supplied.

4. **Rectangular subrank table (Section 3).** For all `64` formats
   `1≤b,a,c≤4`, `Q(M_{b,a,c})` is determined exactly for `61` formats; the
   only open windows are the three cyclic permutations of `(3,4,4)`, each
   `[7,8]`. Exact examples: `Q(2,2,3)=3`, `Q(2,2,4)=4`, `Q(2,3,4)=4`,
   `Q(3,3,4)=6`, `Q(4,4,4)=9`. For `min(a,b,c)=1` the family is completely
   exact: `Q=Qbar=min(two non-unit dims)`, `R=Rbar=R~=abc`,
   `Q~=min(two non-unit dims)`, `Δ=[min,abc]`.

5. **Coordinate-box negative findings (Section 5).** Exhaustive clean
   coordinate-box maxima for square `M_r` are `2,6,9,12` for `r=2,3,4,5`
   (row-pattern clique search, up to `1545` patterns); in particular no
   coordinate box of size `13` exists for `M_5` (so coordinate boxes cannot
   beat the `12` lower bound). For `T(G_3)` clean boxes max out at `2`
   whereas a rational non-coordinate `<4>_4` restriction exists.

6. **Rank / border-rank / border-subrank / geometric-rank sandwiches
   (Sections 6–7).** Own exact Strassen 7-term decomposition of `M_2` and its
   exact 49-term tensor-square decomposition of `M_4`; naive `r³` upper;
   `R(M_2)=Rbar(M_2)=7` (own upper plus cited Landsberg title theorem and
   Theorem 4.1 `rank M_A ≥ 2 dim A−1`), `17≤R(M_3)≤27`,
   `31≤R(M_4)≤49`, `R(T(G_3))=Rbar(T(G_3))=64`. Over `C`, KMZ20 gives
   `Qbar(M_{b,a,c})=GR(M_{b,a,c})` formula and `ceil(3r²/4)` for squares;
   strict gaps `2<3, 6<7, 9<12, Q(M_5)≤14<19`, rectangular strict examples
   and equality `Q(2,2,4)=4=Qbar(2,2,4)`. Over `Q` only
   `Q≤Qbar_Q≤KMZ value` is recorded.

7. **Asymptotic endpoints and conditional strictness (Section 8).**
   `Q~(M_r)=r²` (WZ25 Theorem 4.22 / Strassen 1987),
   `R~(M_2)=2^ω`, `Δ(M_2)=[4,2^ω]`, and by tensor-power homogeneity
   `Q~(M_{2^k})=4^k`, `R~(M_{2^k})=2^{kω}`. With
   `ω ≤ 2371552/1000000 = 74111/31250 < 12/5`, exact integer comparisons
   certify `4≤2^ω<7`, `9≤3^ω<14<27`, `16≤4^ω<32<49`. Strictness
   `r²=Q~(M_r)<R~(M_r)=r^ω` is **equivalent to `ω>2`**; no proof of
   `ω>2` is given or claimed.

8. **Twisted group algebra and `T(G_3)` (Section 9).** On `F_2²` the Pauli
   cocycle gives `C^ω[F_2²]≅M_2(C)`; structure tensor `S_pauli` has support 8
   and after a leg-3 bit swap equals `4·M_2` exactly, so its finite invariants
   match `M_2` (`Q=2`, `Qbar_C=3`, `R=7`, `R~=2^ω`). The trivial cocycle is
   Fourier-equivalent to `<4>_3` (`H_4²=4I`, `H_4^{⊗3}S_trivial=16<4>_3`),
   `Q=Qbar=Q~=R=R~=4`. Both have `Q~=4`: noncommutativity changes finite
   subrank/border/rank but not asymptotic subrank. For `T(G_3)` (four-party,
   local dim 8): exact profile `[8,8,64,8,64,8,8]`, support 64, balanced
   marginals `8I_8`, `R=Rbar=64`; exact rational `<4>_4≤T(G_3)` certificate
   reproduced; unconditional `Q(T(G_3)) ∈ [4,7]` (improves sibling upper 8 by
   the crossing-cut rank argument). The conditional sibling `Q=4` under its
   unproved Theorem 2 is left open.

9. **Honest negatives.** No `ω>2`; no non-coordinate size-13 `M_5`
   restriction; exact `Q(M_5)`, `Q(M_7)`, `Q(M_8)`, the three `[7,8]`
   rectangular windows, `Qbar` over `Q`, exact `R(M_3)` and exact
   `Q(T(G_3))` remain open; no new universal spectral point separator; the
   odd-side equality argument relies on an unrefereed AI-generated note and an
   unformalized Zariski-density generic-basis lemma; border subrank/GR equality
   is a complex-field statement.

---

## 1. Definitions, fields, conventions and caps

- **Tensors.** A `k`-tensor `T ∈ V_1⊗...⊗V_k`. Restriction `S ≤ T` iff
  `S=(A_1⊗...⊗A_k)T` with linear maps `A_i:V_i→W_i`. Unit tensor
  `〈r〉_k = Σ_{j=1}^r e_j^{⊗k}`. Single-copy rank `R`, subrank `Q`, border
  rank `R̄` (written `Rbar` in code), border subrank `Q̄` (`Qbar`).
  Asymptotic `R~(T)=lim_n R(T^{⊗n})^{1/n}`, `Q~(T)=lim_n Q(T^{⊗n})^{1/n}`.
- **Matrix multiplication tensor.**
  `M_{b,a,c} = Σ_{i∈[b],j∈[a],k∈[c]} E_{ij}^{b×a}⊗E_{jk}^{a×c}⊗E_{ki}^{c×b}`,
  leg dimensions `(ba, ac, cb)`. `M_r = M_{r,r,r} = 〈r,r,r〉` with leg
  dimensions `r²`. `M_r⊗M_s = M_{rs}` via
  `E_{ij}^{r×r}⊗E_{i'j'}^{s×s} ↦ E_{ri+i',rj+j'}?` — precisely
  block indices `(r*i1+i2? no)`: in code the label map uses
  `row=i1*s+i2`, `col=j1*s+j2`; exact equality is verified for
  `(r,s)=(2,2),(2,3),(3,3)`.
- **Subrank map convention (rectangular).** `Q(b,a,c)` is the largest `n`
  with linear maps `X:F^n→F^{b×a}`, `Y:F^n→F^{a×c}`, `L:F^{b×c}→F^n`
  satisfying `L(X(x)Y(y))=(x_i y_i)_{i=1}^n`. Equivalently, via trace pairing,
  bases `X_i∈Hom(B,A)`, `Y_j∈Hom(C,B)`, `Z_l∈Hom(A,C)` with
  `tr(X_i Y_j Z_l)=δ_{ijl}` (`dim A=b`, `dim B=a`, `dim C=c`).
- **Geometric rank / border subrank.** Over an algebraically closed field
  (C), `GR(T)=codim{(x,y): T(x,y,z)=0 ∀z}`; `Q̄(T)≤GR(T)≤SR(T)` and
  `Q(T)≤Q̄(T)`. For `M_{b,a,c}`, KMZ20 Theorem 3/6.1 gives the formula in
  Section 7.
- **Asymptotic spectrum.** Universal spectral points `φ` are restriction
  monotone, multiplicative under tensor product, additive under direct sum and
  normalized `φ(〈r〉_k)=r` (CVZ23 Theorem 1.1, Example 1.4, Proposition 1.6):
  `Q~(T)=min_φ φ(T)`, `R~(T)=max_φ φ(T)`. `Δ(T)=[Q~(T),R~(T)]` is a closed
  interval (VZ26 Theorem 1.1, unrefereed 2026 preprint; for `M_2` also
  Strassen [Str88 Cor 6.7/6.8]). `ω` is the matrix multiplication exponent,
  `2^ω=R~(M_2)` (VZ26 intro citing Strassen [Str88,(1.3)]).
- **Twisted group algebra.** For finite group `G` and normalized 2-cocycle
  `α`, `C^α[G]` has basis `e_g`, product `e_g e_h=α(g,h)e_{gh}`; the
  3-party structure tensor is `S=Σ_{g,h} α(g,h) e_g⊗e_h⊗e_{gh}`. On
  `G=F_2²`, `ω(a,b)=(-1)^{a_1 b_2}` with `a_1=(a>>1)&1`, `a_2=a&1`.
- **Fields.** All finite certificates are exact over `Q` (int/Fraction and
  GF(2) labels); field-independent symbolic proofs are stated as such;
  asymptotic spectral statements are over `C`; the border-subrank/GR formula
  is over `C`.
- **Caps** (`results.json.parameters.caps`): square bounds `r` in
  `{2,3,4,5,6,7,8,9,16,32,64}`; rectangular formats `1≤b,a,c≤4` (`64`);
  coordinate matching patterns up to `1545` (`r=5` square); finite graph
  enumeration `2040` 3-regular bipartite `5×5` graphs; group clean-box
  `m=2,3`; `T(G_3)` local dim `8`; max exact rank matrix dimension `64`.
  Bounded computations certify finite facts only.

---

## 2. Structural identities and the slice-space block theorem

**Theorem 1 (Kronecker identity).** Under the block matrix-unit relabeling
`E_{ij}^{r×r}⊗E_{i'j'}^{s×s} ↦ E_{ri+i',?}` (in code exactly
`row = i*s + i'`, `col = j*s + j'`), `M_r⊗M_s = M_{rs}`. Exact checks pass
for `(r,s)=(2,2),(2,3),(3,3)`; in particular `M_2⊗M_2=M_4`, support `64`,
dims `(16,16,16)`. This is the standard block-matrix multiplication
relabeling.

**Theorem 2 (slice-space block theorem).** Let `S_{(i_0,j_0)}` be the leg-0
slices of `M_{b,a,c}` (matrices indexed by leg-1 labels `(j,k)` and leg-2
labels `(k,i)`). For `C=(c_{i_0,j_0}) ∈ M_{b×a}`, the slice
`S(C)=Σ c_{i_0,j_0}S_{(i_0,j_0)}` satisfies, after reordering leg-1 rows
`(j,k)↦(k,j)` and keeping leg-2 columns `(k,i)` in `k`-major order,
`S(C) = blockdiag(C^T,...,C^T)` with `c` identical `b×a` blocks. Hence

```
rank S(C) = c · rank(C).
```

For square `M_r`, `rank S(C)=r·rank(C) ∈ {0,r,2r,...,r²}`; in particular
every nonzero leg-0 slice has rank at least `r`, and for `r≥2` the slice
space contains no nonzero rank-one matrix.

*Proof.* Fix `(i_0,j_0)`. A nonzero tensor term has leg-1 label `(j,k)` and
leg-2 label `(k',i)`. The matrix entry `( (j,k), (k',i) )` is `c_{i_0,j_0}`
when `j=j_0`, `i=i_0`, `k'=k`, and zero otherwise. Thus in `k`-major order
the only surviving entries are the diagonal blocks indexed by `k`, each the
matrix with rows `j`, columns `i`, entry `c_{i_0,j_0}=C^T_{j,i}`. Linearity
gives the formula. Exact basis and sample checks pass for `r=2,3,4`
(`core.slice_block_identity_check`; basis slice ranks equal `r`).

*Elementary rank lower bound.* Suppose `M_r=Σ_{t=1}^k a_t⊗b_t⊗c_t` with
`k=r²` nonzero rank-one terms. The leg-0 slice space of `M_r` has dimension
`r²` and is contained in `span{b_t c_t^T}` (dimension `≤k=r²`), hence equals
`span{b_t c_t^T}`. That span contains the nonzero rank-one matrix
`b_1c_1^T`, contradicting Theorem 2 (no rank-one element in the slice space
for `r≥2`). Thus `R(M_r) ≥ r²+1` for `r≥2` (values `5,10,17` for
`r=2,3,4`; compare cited Landsberg/Alder–Strassen `2r²−1 = 7,17,31`).

---

## 3. Quadratic subrank bound, symmetry and rectangular exact table

### 3.1 The recovery-time bound (audited and re-derived)

The following argument was found in the unrefereed AI-generated note
`hexagon:2612.04515v1` (Vengrovski, 20 Dec 2026). We audit every step and
re-derive it here; the note is used as provenance and no priority is claimed.

**Theorem 3 (quadratic bound).** For every field `F` and positive integers
`a,b,c`, `Q(b,a,c) ≤ (a+1)bc/(b+c)`; the same bound holds after either
cyclic permutation of `(b,a,c)`. In particular `Q_r ≤ r(r+1)/2`.

*Proof sketch (full self-contained argument).* Extend to `K=F(T)`; let
`X:F^n→F^{b×a}`, `Y:F^n→F^{a×c}`, `L:F^{b×c}→F^n` witness `Q(b,a,c)≥n`.
Write `X_i∈Hom(B,A)`, `Y_j∈Hom(C,B)` and output functionals
`M↦tr(M Z_l)` with `Z_l∈Hom(A,C)`, giving
`tr(X_iY_jZ_l)=δ_{ijl}` and linear independence of each family. Choose a
basis `v_1,...,v_a` of `B` and dual basis `w_1,...,w_a` of `B^*`
simultaneously generic so that, for each `k`, `dim U_I` depends only on
`k=|I|` and membership `ε_i∈U_I` depends only on `i,k`, where `U_j` is the
span in `(K^n)^*` of the `b` entries of `X(x)v_j` and `U_I=Σ_{j∈I}U_j`
(and analogously `V_j` from the `c` entries of `w_jY(y)`). This is the
standard Zariski-density/finite-minor argument over the infinite field `K`.

Let `t_i` (resp. `u_i`) be the least `k` with `ε_i∈U_I` for a `k`-set `I`
(resp. `V`). Put `d_k=dim U_I` for `|I|=k`, `m_k=#{i:t_i≤k}`. Quotienting
by the `m_k` common coordinate forms and counting incidences of a basis chosen
from the union of the `k+1` subspaces gives
`(k+1)(d_k−m_k) ≥ k(d_{k+1}−m_k)`, hence
`m_k/(k(k+1)) ≤ d_k/k − d_{k+1}/(k+1)`. Summing with
`1/t = 1/a + Σ_{k=t}^{a−1}1/(k(k+1))` and `m_a=n` gives
`Σ_i 1/t_i ≤ d_1 ≤ b`; identically `Σ_i 1/u_i ≤ c`.

For each `i`, take `|I|=t_i−1` with `ε_i∉U_I`; choose `x` with `x_i≠0`
and `X(x)v_j=0` for `j∈I`. If `ε_i∉V_{I^c}`, choose `y` with `y_i≠0`
and `w_jY(y)=0` for `j∉I`; then
`X(x)Y(y)=Σ_j (X(x)v_j)(w_jY(y))=0`, contradicting the `i`-th readout
`x_i y_i≠0`. Hence `u_i≤a+1−t_i`, i.e. `t_i+u_i≤a+1`.

Cauchy–Schwarz gives `Σ_i t_i ≥ n²/b` and `Σ_i u_i ≥ n²/c`, so
`n²(1/b+1/c) ≤ Σ_i(t_i+u_i) ≤ n(a+1)`, hence
`n ≤ (a+1)bc/(b+c)`. ∎

**Integer refinement.** For `s=a+1` and every integer `0≤j≤a`, the elementary
inequality `j(j+1)/t + (s−j)(s−j−1)/u ≥ s` holds for integers `t,u≥1` with
`t+u≤s` (minimum at `u=s−t` equals `s(t−j)(t−j−1)/(t(s−t))≥0`). Summing
with Lemma 3 gives

```
s n ≤ b j(j+1) + c (s−j)(s−j−1).                    (Eq 2)
```

Taking `min_j floor(...)` and the minimum over cyclic rotations gives the
integer-refinement upper bound used in the tables (`core.integer_refinement_upper`).

**Even strictness.** Since `1/t+1/u ≥ 4/(t+u) ≥ 4/(r+1)` for `r` even and
equality `n=r(r+1)/2` would force `t_i=u_i=(r+1)/2`, impossible for even `r`;
hence `Q_r ≤ r(r+1)/2 −1` for positive even `r`.

**S3 symmetry.** Cyclic rotation of the legs gives `Q(b,a,c)=Q(a,c,b)`;
transposing all matrices gives an involution `Q(b,a,c)=Q(c,a,b)`: if
`X,Y,L` witness `Q(b,a,c)`, set `X'(x)=Y(x)^T` (`c×a`), `Y'(y)=X(y)^T`
(`a×b`), `L'(N)=L(N^T)` (`N∈F^{c×b}`), then
`L'(X'(x)Y'(y))=L(X(y)Y(x))=(y_i x_i)_i=(x_i y_i)_i`. Together these generate
all six permutations; the table check confirms permutation invariance across
all `64` formats (all bounds and exact values are `S3`-invariant). The
classical bound formula is not symmetric in its written variables but taking
the minimum over the three choices of middle dimension already symmetrizes it.

### 3.2 Rectangular exact table and `min`-dimension-one family

`core.max_coordinate_matching(b,a,c)` enumerates all partial-injection row
patterns and finds an exact maximum-weight clique of at most `b` pairwise
compatible rows. Compatibility prevents shared pair projections and precisely
excludes extra surviving support terms, so every optimal clique yields an
explicit coordinate restriction `〈m〉_3 ≤ M_{b,a,c}`, re-verified by exact
contraction (`core.verify_coordinate_triples`).

Results (`results.json subrank_sandwiches.rectangular`):

| dims `(b,a,c)` | lower (coordinate) | upper (min refine/flatten) | exact / open | `Qbar_C` (KMZ) |
|---|---:|---:|---|---:|
| `(1,b,c)` any | `min(b,c)` | `min(b,c)` | exact (all 37 rows) | `min` |
| `(2,2,2)` | 2 | 2 | exact `2` | 3 |
| `(2,2,3)` | 3 | 3 | exact `3` | 4 |
| `(2,2,4)` | 4 | 4 | exact `4` | 4 |
| `(2,3,3)` | 4 | 4 | exact `4` | 5 |
| `(2,3,4)` | 4 | 4 | exact `4` | 6 |
| `(2,4,4)` | 5 | 5 | exact `5` | 6 |
| `(3,3,3)` | 6 | 6 | exact `6` | 7 |
| `(3,3,4)` | 6 | 6 | exact `6` | 8 |
| `(3,4,4)` cyclic perms | 7 | 8 | **open `[7,8]`** | 10 |
| `(4,4,4)` | 9 | 9 | exact `9` | 12 |

Across `64` formats: `61` exact, `3` open (the cyclic permutations of
`(3,4,4)`).

**Theorem 4 (min-dim-1 family).** If `min(a,b,c)=1`, then
`Q(M_{b,a,c}) = Qbar(M_{b,a,c}) = min` of the two non-unit dimensions,
`R(M_{b,a,c}) = Rbar(M_{b,a,c}) = R~(M_{b,a,c}) = a b c`,
`Q~(M_{b,a,c}) = min` of the two non-unit dimensions, and
`Δ(M_{b,a,c})=[min,abc]`.

*Proof.* For `a=1` the tensor is `Σ_{i,k} e_i⊗f_k⊗g_{k,i}` with leg dims
`(b,c,bc)`; flattening ranks are `(b,c,bc)`, so `Q≤min(b,c)` and `Rbar≥bc`;
the diagonal coordinate matching `{(i,i)}` of size `min(b,c)` (using
distinct `i,k`) gives `Q≥min(b,c)` and `Qbar≥min(b,c)`; support size `bc`
gives `R≤bc`; the tensor powers are `M_{b^n,1,c^n}`, giving the asymptotic
values. The other positions of the unit dimension are cyclic/transpose
equivalent. ∎

### 3.3 Coordinate-box negative findings

- Square maxima: `core.square_coordinate_maxima()` returns exact maxima
  `2,6,9,12` for `r=2,3,4,5` (`r=5` searches `1545` nonempty row patterns
  and a maximum-weight clique of size `12`; the certified restriction
  contractions are exact). Hence **no clean coordinate box of size 13 exists
  for `M_5`**; coordinate boxes cannot improve the `12` lower bound.
- For `T(G_3)` (`N=8`, support 64): exact clean coordinate-box maximum is
  `2` for `m=2` and `m=3` (`core.clean_box_group_max`). A rational
  non-coordinate restriction of size 4 exists (Section 9), demonstrating
  the basis dependence of coordinate boxes.

---

## 4. Equality-case audit and the odd-side exclusion

The equality analysis below re-derives and audits Sections 4–6 of
`hexagon:2612.04515v1` (unrefereed AI note). The source's provenance states
that the odd-side exclusion relies on the written argument, not on its Lean
archive. All finite certificates below are computed in this lane.

Assume square `a=b=c=r`, `n=Q_r=r(r+1)/2`. From the equality case of
Theorem 3 we have `t_i=u_i=k:=(r+1)/2` for all `i` (so `r=2k−1` is odd),
`d_j=jr` for `j≤k` and `d_j=n` for `j≥k`. We record the consequence
lemma chain and the final graph contradiction.

**Lemma A (rank-one generators).** Every basis matrix `X_i,Y_i,Z_i` has rank
one.

*Audit.* Fix the common generic basis of `B` giving: any `k` columns of
`X∈X` determine `X`, and any `k` dual rows of `Y∈Y` determine `Y`. Both
evaluation maps `X→A^k`, `Y→C^{*k}` are isomorphisms since dimensions are
`n=rk`. In `X`, set the first `k−1` columns to zero to obtain a subspace `H`
of dimension `n−(k−1)r=r`; evaluation on column `k` maps `H` isomorphically
onto `A`. Fix `i`. For `X=X(x)∈H` with `x_i=0`, we have
`tr(Z_i X Y)=0` for all `Y∈Y`; only the last `r−k+1=k` rows of `Y` enter and
they are arbitrary, so the last `k` columns of `Z_iX` vanish. In particular
`Z_i` kills column `k` of every such `X`; those columns span a subspace of
dimension at least `r−1` (the condition `x_i=0` costs at most one dimension
in `H`), so `rank Z_i≤1`, and the diagonal identity makes it nonzero. Cycling
gives `rank X_i=rank Y_i=1`. Write
`X_i=a_iβ_i`, `Y_j=b_jγ_j`, `Z_l=c_lα_l`, giving
`β_i(b_j)γ_j(c_l)α_l(a_i)=δ_{ijl}`.

**Lemma B (row/column dimensions).** For every nonzero `α∈A^*`,
`dim(αX)≥k`; for every nonzero `b∈B`, `dim(Xb)≥k`; cyclically for all
three spaces. Also `dim(α_iX)=dim(Yc_i)=k` and
`T_i^⊥:= (Yc_i)^⊥ ⊂ K_i:=α_iX` has codimension one inside `K_i`.

*Audit.* Prescribing `k` columns determines `X`, so for nonzero `α` the
map `X→K^k`, `X↦(α(Xv_j))_{j≤k}` is surjective; hence `dim(αX)≥k`.
Dually for `Xb` using the row-determining property of a cyclic rotation. The
pairing `K_i×T_i→K`, `(α_iX,Yc_i)↦α_i(XYc_i)`, pulls back to `x_i y_i`
of rank one; its left kernel `K_i∩T_i^⊥` has dimension `dim K_i−1` and at
most `r−dim T_i`. Both dimensions are at least `k`, and `r+1=2k`, so
equality holds throughout: both are `k` and `T_i^⊥⊂K_i` is codimension one.
∎

**Lemma C / Proposition (simultaneous matrix-unit bases).** Choose bases
`P⊂{α_i}`, `Q⊂{β_i}`, `R⊂{γ_i}` of `A^*,B^*,C^*` (each list spans: a
nonzero vector annihilated by all `β_i` would give `Xb=0`, contradicting
`dim(Xb)≥k`; cyclic). In the dual bases on `A,B,C`, each of `X,Y,Z` is a
coordinate subspace (spanned by selected matrix units).

*Audit.* The map `X→⊕_{p∈P}K_p`, `X↦(α_pX)`, is injective (if all
`α_pX=0`, then `αX=0` for all `α`, so `X=0`) between spaces of dimension
`rk`, hence an isomorphism. Expanding `α_i=Σ_{p∈P}c_pα_p` gives
`K_i=Σ_{p:c_p≠0}K_p`; each `K_p` is contained in `K_i` and has the same
dimension `k`, so `K_i=K_p` for every nonzero coefficient: `α_i` is supported
on a single equivalence class of `p` (same `K_p`). The coordinate of
`X=X(x)` is `x_ℓ=tr(X Y_ℓ Z_ℓ)=γ_ℓ(c_ℓ)α_ℓ(Xb_ℓ)`, depending only on the
class of `α_ℓ`. Projecting `X_j` onto the rows in the class of `α_j`
preserves membership in `X` and leaves every coordinate `x_ℓ` unchanged
(discarded classes already had zero coordinates), so it fixes `X_j`; hence
`a_j` is supported on the class of `α_j`. If `α_i(a_j)≠0`, the classes
coincide (`K_i=K_j`). Finally, `T_i=Yc_i` is coordinate: the map
`Y→∏_{q∈Q}(β_qY)` is an isomorphism and evaluating at `c_i` gives either zero
or arbitrary scalars independently per coordinate, so `T_i` is a coordinate
subspace of dimension `k`. `T_i^⊥` is a coordinate hyperplane (dimension
`k−1`) inside `K_i` (dimension `k`). For `j≠i` with `α_i(a_j)≠0`, Lemma 6
gives `K_i=K_j`, and `β_j` kills `T_i` (because `α_iX_j∈K_i∩T_i^⊥`) while
`β_j(Y_jc_j)≠0`; hence `T_i^⊥≠T_j^⊥`. Two distinct coordinate hyperplanes
of the same `k`-space span it, so `K_i` is coordinate. Row independence then
shows `X` (and cyclically `Y,Z`) is spanned by the selected matrix units in
these same bases. ∎

**Graph obstruction.** With simultaneous matrix-unit bases, draw a tripartite
graph on parts `A,B,C` (size `r=2k−1`) with an edge for every allowed matrix
unit of `X,Y,Z` (`rk` edges in each bipartite pair graph). Every row has
degree `k` by Lemma B; every column has degree at least `k` by the cyclic
single-column estimate and exactly `k` by the edge total `rk`; each pair graph
is `k`-regular bipartite. By the diagonal identity, every edge belongs to
precisely one triangle.

*Lemma 8 audit.* Two `k`-sets of neighbours in a part of size `2k−1` must
intersect. For an allowed matrix unit `(p,q)` of `X`, restrict the rank-one
bilinear form `tr(XYZ)` to row `q` of `Y` and column `p` of `Z`; by the
coordinate-subspace structure the surviving form is
`(X)_{pq}Σ_{s∈common}Y_{qs}Z_{sp}`, whose rank equals the number of common
neighbours, so it has rank at most one; hence every edge lies in at most one
triangle, and the diagonal terms give at least one. ∎

*Block-form contradiction for `k≥3`.* Fix a vertex `c∈C` with
neighbourhoods `A_0⊂A`, `B_0⊂B` (`|A_0|=|B_0|=k`). Triangle uniqueness makes
the `A_0`–`B_0` graph a perfect matching (an extra edge would put two
triangles on an edge from `c`). Each `a∈A_0` has `k−1` remaining edges, none
to `B_0`, so all go to `B\B_0` (size `k−1`). Vertices in `B\B_0` already
have `k` neighbours in `A_0`, so no edges to `A\A_0`. Thus the `A`–`B`
adjacency matrix in block form is

```
[ I_k   J_{k,k-1} ]
[ J_{k-1,k}   0   ].
```

The `k−1` vertices `A\A_0` all have the same neighbourhood `B_0`; vertices in
`A_0` have mutually distinct neighbourhoods different from `B_0`. For `k≥3`,
`|A\A_0|=k−1≥2`, so this is the unique repeated-neighbourhood class.
Repeating the argument for any other `c'∈C` forces the same set `A_0` and
hence all vertices of `A\A_0` have no edges to `C`, contradicting their
degree `k` into `C`. For `k=2` (`r=3`) the class `A\A_0` has size one and no
contradiction arises, consistent with equality `Q(M_3)=6`.

*Finite `k=3` (`r=5`) certificate (`core.graph_obstruction_k3`).* Enumerate
all `0-1` `5×5` matrices with every row and column sum `3`: `2040` graphs.
Exactly `600` admit the block form (matching
`C(5,3)·C(5,3)·3! = 10·10·6 = 600`); every one of those has a unique
repeated `A`-neighbourhood class equal to `A\A_0` of size `2`; no graph admits
two distinct block forms. The symbolic argument then yields the
contradiction for any tripartite extension; this finite enumeration is
corroboration for `k=3` only, not a proof for general `k`.

**Consequence.** `Q_r < r(r+1)/2` for every odd `r≥5`; in particular
`Q(M_5)≤14`, `Q(M_7)≤27`, `Q(M_9)≤44` over every field. With the explicit
`3(r−1)` coordinate matchings (`12` at `r=5`), `Q(M_5)∈[12,14]`,
`Q(M_7)∈[18,27]`. The proof of Theorems 3 and this equality analysis depends
on the generic-basis Zariski-density lemma over `F(T)`, which is standard but
not machine-formalized; the source note is unrefereed.

---

## 5. Exact square values, matchings and windows

Explicit coordinate matchings `T_r` (sorted triples `(i,j,k)` selected in
`M_r`):

- `r=1`: `(0,0,0)`.
- `r=2`: `(0,0,0),(1,1,1)` — size `2`.
- `r≥3`: with `m=r−1` and cyclic derangement `π(i)=1+(i mod m)` on
  `{1,...,m}`, take `(0,i,i)`, `(i,0,i)`, `(i,π(i),0)` for `1≤i<r` — size
  `3(r−1)` (`6,9,12,15,18` at `r=3,...,7`). Exact contraction to
  `〈3(r−1)〉_3` is certified for `r=1,...,6` and at `r=5` by exhaustive
  matching; no extra surviving support term occurs.

Combining with the audited upper bounds (integer refinement; even strictness;
odd exclusion for `r≥5`) gives (`core.square_bounds_table`):

| `r` | lower | upper | status | `Qbar_C` | rank lower/upper |
|---:|---:|---:|---|---:|---|
| 2 | 2 | 2 | exact `2` | 3 | `7 / 7` |
| 3 | 6 | 6 | exact `6` | 7 | `17 / 27` |
| 4 | 9 | 9 | exact `9` | 12 | `31 / 49` |
| 5 | 12 | 14 | open `[12,14]` | 19 | `49 / 125` |
| 6 | 15 | 20 | open `[15,20]` | 27 | `71 / 216` |
| 7 | 18 | 27 | open `[18,27]` | 37 | `97 / 343` |
| 8 | 21 | 35 | open `[21,35]` | 48 | `127 / 512` |
| 9 | 24 | 44 | open `[24,44]` | 61 | `161 / 729` |
| 16 | 45 | 135 | open `[45,135]` | 192 | `511 / 4096` |
| 32 | 93 | 527 | open `[93,527]` | 768 | `2047 / 32768` |
| 64 | 189 | 2079 | open `[189,2079]` | 3072 | `8191 / 262144` |

Here rank lower is `2r²−1` (Landsberg Theorem 4.1 applied to the simple
`C`-algebra `M_r(C)`, valid for every `r`; exact equality with the upper
bound is proved in this lane only at `r=2`), and rank upper is `7,27,49` for
`r=2,3,4` and naive `r³` otherwise. `Qbar_C=ceil(3r²/4)`
(KMZ20, over C; see Section 7).

---

## 6. Rank / border-rank sandwiches and exact certificates

**Strassen 7-term certificate.** `core.strassen_terms()` rebuilds the seven
integer rank-one terms of the `2×2` algorithm:
`M_1=(a11+a22)(b11+b22)`, `M_2=(a21+a22)b11`, `M_3=a11(b12−b22)`,
`M_4=a22(b21−b11)`, `M_5=(a11+a12)b22`,
`M_6=(a21−a11)(b11+b12)`, `M_7=(a12−a22)(b21+b22)` with output
`c11=M1+M4−M5+M7`, `c12=M3+M5`, `c21=M2+M4`, `c22=M1−M2+M3+M6`.
Expanding in the tensor basis `E_{ij}⊗E_{jk}⊗E_{ki}` gives exact equality
`Σ_{p=1}^7 u_p⊗v_p⊗w_p = M_2` coefficientwise over the integers
(`core.strassen_m2_certificate`: terms `7`, `equal_to_M2=true`).

**49-term `M_4` upper.** `M_4=M_2⊗M_2`; taking the Kronecker square of the
seven terms gives `49` rank-one terms whose exact sum is `M_4`
(`core.rank_m4_upper_49_certificate`: `term_count=49`, `equal_to_M4=true`,
support 64). Naive decompositions give `R(M_r)≤r³` (support `r³` terms).

**Lower bounds.** `Rbar(T)≥max` flattening rank; for `M_{b,a,c}` the three
single-party flattening ranks are `ba, ac, cb` (rows are disjoint-support
orthonormal entries in each case), so `Rbar≥max(ab,ac,bc)`. Own elementary
slice bound gives `R(M_r)≥r²+1` for `r≥2`. Cited Landsberg Theorem 4.1
(`rank M_A≥2 dim A−1` for a simple algebra `A`, fetched) gives
`R(M_r)≥2r²−1` for `A=M_r(C)`: `7,17,31` for `r=2,3,4`. Landsberg's title
theorem gives `Rbar(M_2)=7`; with the exact 7-term upper, `R(M_2)=Rbar(M_2)=7`.
Thus `17≤R(M_3)≤27`, `31≤R(M_4)≤49`.

**`min`-dim-1 family rank.** If `min(a,b,c)=1`, support size is `abc` and
the maximum flattening rank is `abc`, so `R=Rbar=abc=R~` (tensor powers are
again of the same family), matching Section 3.

**`T(G_3)` rank.** Support 64 gives `R≤64`; the crossing cut
`{0,2}|{1,3}` flattening is a `64×64` permutation matrix (given `(a,c)`,
`b=a^c` is determined), so `Rbar≥64`; hence `R=Rbar=64`.

---

## 7. Border subrank and geometric-rank sandwiches

KMZ20 (fetched v3; Theorems 1,2,3 = body Theorems 4.1,5.1,6.1; LIPIcs CCC
2020 Theorem 17) proves over an algebraically closed field:

```
Qbar(T) ≤ GR(T),   Q(T) ≤ Qbar(T),
Qbar(<e,h,l>) = GR(<e,h,l>) = e h − floor((e+h−l)^2/4)  if e+h ≥ l, else e h
```

for positive `e≤h≤l`, where `<e,h,l>` is the trace tensor of an `e×h`,
`h×l`, `l×e` product (our `M_{e,h,l}`). For `e=h=l=r` this is
`r²−floor(r²/4)=ceil(3r²/4)`. `core.kmz_border_value` checks that the
formula is invariant under all six permutations of `(b,a,c)` on `[1..4]^3`.

Consequences (over C):

- Square: `Qbar(M_2)=3, Qbar(M_3)=7, Qbar(M_4)=12, Qbar(M_5)=19,
  Qbar(M_8)=48`, hence unconditional strict exact/border gaps
  `2<3, 6<7, 9<12, Q(M_5)≤14<19`.
- Rectangular exact table samples: `Qbar(2,2,3)=4` (`Q=3<4`),
  `Qbar(2,2,4)=4` (`Q=4=Qbar`, equality), `Qbar(2,3,4)=6` (`Q=4<6`),
  `Qbar(3,3,4)=8` (`Q=6<8`), `Qbar(3,4,4)=10` (`Q≤8<10`),
  `Qbar(4,4,4)=12` (`Q=9<12`).
- **Field caveat.** KMZ's theorem is over `C`/algebraically closed fields;
  over `Q` we only record `Q(M)≤Qbar_Q(M)≤Qbar_C(M)=KMZ value`. Exact
  `Qbar_Q(M_r)` is open.

---

## 8. Asymptotic spectrum endpoints, omega arithmetic and conditional gaps

**Cited endpoints.** `Q~(M_r)=r²` for every `r≥1` (WZ25 Theorem 4.22,
quoting Strassen 1987; for `r=2` also CVZ/VC17 graph-tensor route
`Q~(T_2(C_3))=2^{g(C_3)}=4`). `R~(M_2)=2^ω` (VZ26 introduction citing
Strassen [Str88,(1.3)]); `Δ(M_2)=[4,2^ω]` (Strassen [Str88 Cor 6.7/6.8];
general interval theorem VZ26 Theorem 1.1, unrefereed 2026 preprint).
For `M_{2^k}=M_2^{⊗k}`, tensor-power homogeneity of the defining limits
gives `Q~(M_{2^k})=Q~(M_2)^k=4^k=(2^k)^2` and
`R~(M_{2^k})=R~(M_2)^k=2^{kω}`. For general `r`, `R~(M_r)=r^ω` is the
standard consequence of the definition of `ω` as the asymptotic exponent; the
range `r=2` is primary-fetched and powers of two follow by homogeneity.

**Exact rational omega arithmetic.** VVWXZ24 abstract states
`ω≤2.371552=2371552/1000000=74111/31250<12/5`. Exact integer checks:

- `2^12=4096 < 7^5=16807` ⇒ `2^{12/5}<7` ⇒ `2^ω<7`; with `Q~(M_2)=4`:
  `4≤2^ω<7` (strict lower `4<2^ω` iff `ω>2`).
- `3^12=531441 < 14^5=537824` ⇒ `3^{12/5}<14` ⇒ `9≤3^ω<14<27`.
- `2^24=16777216 < 32^5=33554432` ⇒ `4^{12/5}<32`; also
  `2^24<49^5=282475249`, so `16≤4^ω<32<49`.

Later reported bounds (VZ26 mentions 2026 `ω≤9/4` [Ope26]; Alman–Li
arXiv:2605.21738v2 states current `ω<2.371339`) are recorded as context
only; `2^ω<7, 3^ω<14, 4^ω<32` remain valid and the exact arithmetic uses the
fetched `2.371552` bound. **No proof of `ω>2` is given or claimed.**

**Conditional strictness.** Since `Q~(M_r)=r²` and `R~(M_r)=r^ω` with
`r≥2`, `Q~(M_r)<R~(M_r) ⇔ r^ω>r² ⇔ ω>2`. Thus every asymptotic strict
gap claimed here is conditional on the open statement `ω>2`; all
single-copy/border strict gaps are unconditional exact inequalities.

---

## 9. Twisted group algebra and `T(G_3)`

**Pauli cocycle on `F_2²`.** `P_0=I`, `P_1=Z`, `P_2=X`, `P_3=ZX` satisfy
all `16` products `P_aP_b=ω(a,b)P_{a^b}`, the cocycle identity on all `64`
triples, and `rank{P_a}=4` (`core.twisted_algebra_data`). Expanding the
structure tensor `S_pauli=Σ ω(a,b)e_a⊗e_b⊗e_{a^b}` in matrix units gives
support `8`; after the leg-3 bit swap `(k,i)↦(i,k)` it equals `4·M_2`
exactly. Hence `S_pauli` is `GL^3`-equivalent to `M_2` (scalar absorbed),
with invariants `Q=2`, `Qbar_C=3`, `Q~=4`, `R=7`, `R~=2^ω`.

**Trivial cocycle.** `H_4=((−1)^{u·a})` satisfies `H_4²=4I`, and direct
summation gives `H_4^{⊗3}S_trivial=16〈4〉_3` exactly (`S_trivial` support
16). Hence `S_trivial` is `GL^3`-equivalent to `〈4〉_3`, with
`Q=Qbar=Q~=R=R~=4`. Thus noncommutativity changes finite subrank, border
subrank and rank but not asymptotic subrank `4`.

**`T(G_3)`.** `T(G_m)=Σ_{a,b∈F_2^m}|a,b,a+b,a+b>`. At `m=3`, `N=8`,
support `64`, exact profile across masks `[1,3,5,7,9,11,13]` is
`[8,8,64,8,64,8,8]` (singleton rank `8`, crossing cut `{0,2}|{1,3}` rank
`64`, so `R=Rbar=64`). Singleton marginals are `8I_8` (balanced).
`core.t_g3_lower_certificate` independently reproduces the committed exact
rational `<4>_4≤T(G_3)` certificate (characters `p=(3,5,6,7)`, pairs
`{0,4},{1,3},{6,7},{2,5}`, weights `±1/16`) and verifies exact image
`〈4〉_4`. Clean coordinate boxes max out at `2` (exhaustive for `m=2,3`),
showing basis dependence. Unconditional upper: if `〈8〉_4≤T(G_3)`, each local
map `8→8` must have rank `8` because singleton flattening ranks are `8`;
then `T(G_3)` would be locally `GL`-equivalent to `〈8〉_4`, whose every cut
rank is `8`, contradicting crossing-cut rank `64`. Hence
`Q(T(G_3))∈[4,7]` (improving the sibling unconditional upper `8`); the
conditional sibling `Q=4` under its unproved Theorem 2 is not promoted.

---

## 10. Honest negatives, open ledger and residual risks

**Honest negatives.**

1. No proof of `ω>2`; no unconditional asymptotic strict gap
   `Q~(M_r)<R~(M_r)`; no new spectral point separating a matched
   complete-bipartite-spectrum pair.
2. No non-coordinate restriction of size 13 for `M_5`; exact `Q(M_5)` only in
   `[12,14]`, exact `Q(M_7)` in `[18,27]`, exact `Q(M_8)` in `[21,35]`.
3. The three rectangular windows `[7,8]` for cyclic permutations of
   `(3,4,4)` remain open.
4. Exact `Qbar(M_r)` over `Q` is open (KMZ formula is over C); exact
   `R(M_3)` remains in `[17,27]`; exact `Q(T(G_3))` remains in `[4,7]`.
5. The odd-side equality exclusion audits an unrefereed AI-generated note; the
   Zariski-density generic-basis lemma is not formalized; the finite graph
   enumeration covers `k=3` only.
6. Coordinate-box maxima (including `T(G_3)` max box 2 vs rational
   restriction 4) are basis-dependent and not `GL` invariants.
7. No priority over Hexagon `2612.04515v1`, KMZ20, CLVW20, WZ25, VZ26,
   Strassen, Landsberg or committed sibling lanes is claimed.

**Open ledger (`results.json open_ledger`).** Exact `Q(M_5)`, `Q(M_7)`, `Q(M_8)`;
three `[7,8]` rectangular windows; exact `Q(M_r)` for all `r≥5`; equality
classification (lane proves strictness for even `r` and odd `r≥5`, equality at
`r=1,3`); asymptotic strictness `r²<r^ω` iff `ω>2`; exact `Q(T(G_3))` in
`[4,7]`; exact `Qbar` over `Q`; exact `R(M_3)` and `R(M_r)` for `r≥3`; exact
spectral points separating matched pairs.

**Residual risks.** (i) The odd-side upper bounds (`Q(M_5)≤14`, `Q(M_7)≤27`,
`Q(M_9)≤44`) rest on the hand-audited equality-case argument from an
unrefereed source (generic-basis lemma plus Lemmas 4–8 and the block-form
argument); a hidden gap in the written audit cannot be excluded without
independent formal/human review. (ii) `Q~(M_{2^k})`, `R~(M_{2^k})` and
`Δ(M_{2^k})` depend on cited WZ25/VZ26/Strassen theorems; VZ26 is unrefereed
2026. (iii) The KMZ border subrank/geometric-rank value is over C. (iv) The
finite coordinate-box/graph enumerations certify finite facts only. (v) The
omega upper bound `2.371552` is fetched from VVWXZ24 but later reported bounds
exist as context; exact comparisons remain valid.

---

## 11. Sources with exact versions, URLs and theorem numbers

1. **George Vengrovski (AI-generated work)**, *A quadratic bound for the exact
   subrank of matrix multiplication*, `hexagon:2612.04515v1`, Version 1,
   20 Dec 2026, 7 pages, <https://hexagonmath.org/2612.04515v1>, PDF
   <https://hexagonmath.org/pdf/2612.04515v1>. Direct fetch DNS failed; text
   via `r.jina.ai` response ids `my0ye6wa7x8hqw` (page) and `my0yefn5mnz3je`
   (PDF). Provenance statement: AI systems developed arguments, wrote Lean
   formalization and checks; no separate human verification reported. Used:
   Theorem 1 (rectangular and square bound, cyclic rotations); Theorem 2
   (equality iff `r∈{1,3}`); Section 2 Lemma 3 and Eq (2); Sections 4–6
   Lemmas 4–8, Proposition 7 and graph obstruction. Independently audited and
   re-derived here; no reliance on its Lean archive or odd-side
   classification as black box.
2. **Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam**, *Geometric Rank of
   Tensors and Subrank of Matrix Multiplication*, arXiv:2002.09472v3
   (26 Apr 2023), *Discrete Analysis* 2023:1, DOI `10.19086/da.73322`; CCC
   2020 LIPIcs 169 Article 35, DOI `10.4230/LIPIcs.CCC.2020.35`,
   <https://arxiv.org/abs/2002.09472>, fetched ar5iv response id
   `my0ykx4w14y497`. Used: Theorem 1 / body Theorem 4.1
   (`Q≤GR≤SR`), Theorem 2 / body Theorem 5.1 (`Qbar≤GR`), Theorem 3 / body
   Theorem 6.1 (exact `Qbar(<e,h,l>)=GR(<e,h,l>)` formula; square value
   `ceil(3m²/4)`), Remark 6.4; introduction records CLVW prior bound
   `Q(<m,m,m>)≤m²−m`.
3. **Avi Wigderson, Jeroen Zuiddam**, *Asymptotic Spectra: Theory,
   Applications and Extensions*, author final PDF 2025, *Bull. Amer. Math.
   Soc.*, DOI `10.1090/bull/1880`,
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>,
   fetched response id `my0yku4vqcl394`. Used: Definition 2.9 asymptotic
   subrank; Definition 3.20 asymptotic spectrum; Theorem 4.22 (Strassen
   [Str87]) `Q~(MM_m)=m²` for every `m`.
4. **Peter Vrana, Jeroen Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (2 Nov 2026), <https://arxiv.org/abs/2611.34664>,
   fetched ar5iv response id `my0yl1exv0hxxx`. Used: Theorem 1.1 (=Theorem
   3.1) path-connected/contractible spectrum, interval
   `[Q~(s),R~(s)]`; Corollary 1.2; introduction citing Strassen
   [Str88,(1.3)] `2^ω=R~(〈2,2,2〉)` and [Str88 Cor 6.7/6.8] interval
   `[4,2^ω]`. Unrefereed 2026 preprint; interval context only.
5. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points in
   the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   *J. Amer. Math. Soc.* 36(1) (2023) 31–79, DOI `10.1090/jams/996`,
   <https://arxiv.org/abs/1709.07851>, fetched ar5iv response id
   `my0ykz3foznb80`. Used: Section 1.1 definitions; Theorem 1.1 spectral
   theorem; Example 1.4 gauge points; Proposition 1.6
   `Q~=min_φ φ`, `R~=max_φ φ`.
6. **Joseph M. Landsberg**, *The border rank of the multiplication of 2×2
   matrices is seven*, arXiv:math/0407224v3 (5 Apr 2006), *J. Amer. Math.
   Soc.* 19(2) (2006) 447–459, <https://arxiv.org/abs/math/0407224v3>,
   fetched ar5iv response id `my0yllrgu15nc2`. Used: title theorem
   (`M_Mult∉σ_6(Seg(P³×P³×P³))`, border rank 7); Theorem 4.1 (simple
   `k`-algebra `A`: `rank M_A≥2 dim A−1`).
7. **Volker Strassen**, *Gaussian elimination is not optimal*, Numer. Math. 13
   (1969) 354–356, DOI `10.1007/BF02165411`; *Relative bilinear complexity and
   matrix multiplication*, J. Reine Angew. Math. 375–376 (1987) 406–443, DOI
   `10.1515/crll.1987.375-376.406`. Used: 7-term decomposition (rebuilt and
   exactly verified here); 1987 results `Q~(MM_m)=m²` and `2^ω=R~(M_2)`
   quoted through fetched WZ25 and VZ26; original 1987 text not fetched.
8. **Virginia Vassilevska Williams, Yinzhan Xu, Zixuan Xu, Renfei Zhou**,
   *New Bounds for Matrix Multiplication: from Alpha to Omega*,
   arXiv:2307.07970v2 (4 Nov 2023), SODA 2024, DOI
   `10.1137/1.9781611977912.134`, <https://arxiv.org/abs/2307.07970>, fetched
   abstract response id `my0ylksrmfq3ei`. Used: abstract `ω≤2.371552`,
   `α≥0.321334`. Context caveat: VZ26 reports 2026 `ω≤9/4` [Ope26] and
   Alman–Li arXiv:2605.21738v2 states current `ω<2.371339`.
9. **Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H. Werner**,
   *Tensor network representations from the geometry of entangled states*,
   arXiv:1809.08185v3, *SciPost Phys.* 9, 042 (2020), DOI
   `10.21468/SciPostPhys.9.3.042`, <https://arxiv.org/abs/1809.08185>, fetched
   abstract response id `my0yl1p6xirmn9`. Used through KMZ20: Proposition 15
   and Eq (29) bound `Q(<m,m,m>)≤m²−m`; full Proposition text not separately
   fetched here.
10. **Baitian Li (arXiv listing; committed sibling text cites Alman–Li)**,
    *Asymptotic Rank Speedup Theorems, Revisited*, arXiv:2605.21738v2
    (23 Sep 2026), CCC 2026, <https://arxiv.org/abs/2605.21738>, fetched
    abstract response id `my0ylkpjg5k8uv`. Context only (`R~(cw_2)<3.931`);
    unrefereed 2026 preprint, not used for bounds.
11. **Committed sibling lanes read as text only (never imported/edited):**
    `round18_mm_connection/notes.md`, `round18_mm_audit/notes.md`,
    `round18_coherent_algebra/notes.md`,
    `round18_coherent_obstruction/notes.md`, `round18_q2_audit/notes.md`,
    `round18_coherent_construction/notes.md`, `round18_heterodox3/notes.md`.

**Bounded novelty comparison (no priority).** The quadratic subrank bound,
exact values `Q(M_2)=2,Q(M_3)=6,Q(M_4)=9`, `Q(M_5)∈[12,14]`, the geometric
rank/border subrank formula, `Q~=m²`, `2^ω=R~(M_2)`, the twisted Pauli
algebra equivalence and the `T(G_3)` N=8 lower certificate are prior
literature or committed sibling results. This lane contributes: independent
self-contained exact audit and derivation of the quadratic/equality-case
argument; the `Q(M_5)≤14` (and general odd `r≥5` strictness) sharpening with
the finite `k=3` graph certificate; the complete finite rectangular table
(61/64 exact, three `[7,8]` windows); the exact min-dim-1 family and
`S3`/transpose duality; the exhaustive clean coordinate-box maxima and
basis-dependence negative; exact Strassen/M_4 rank certificates; exact
`T(G_3)` profile/rank and unconditional `[4,7]` bound; and the exact
twisted-group-algebra/Fourier certificates.

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round18_mm_rank_sandwich.run_all` computes everything
from exact `core.py`/`sections.py`, writes canonical sorted
`data/results.json` (integers/bools/strings/lists/dicts only; no floats, no
`Fraction(` text) and `manifest.json` with SHA-256 of `results.json`, all six
owned source files and `tests/test_round18_mm_rank_sandwich.py`.

`tests/test_round18_mm_rank_sandwich.py` checks: results schema/prefix/owner/
round, manifest hashes against committed files, deterministic rebuild
equality, claims ledger schema (9 columns, 14 claims, allowed statuses, owner
and round), hygiene (no floats/RNG/clock/sibling imports; no
`Fraction(` in results), all declared checks passing, and independent
recomputation of Kronecker/slice identities, explicit coordinate restrictions
and contractions (`M_2,M_3,M_4,M_5` and rectangular samples), the integer
refinement/quadratic bounds, exhaustive coordinate-box maxima (`r=2..5`) and
`T(G_3)` clean boxes, Strassen 7-term and 49-term `M_4` certificates, KMZ
border formula, exact omega integer comparisons, twisted group-algebra
products/Fourier identities, `T(G_3)` profile/lower certificate/upper
arithmetic, `k=3` graph enumeration counts, and source/provenance strings.
Bounded exact computations certify finite facts only.

*Runtime note.* Runner runtime is a few seconds on the development host
(dominated by the exhaustive coordinate-pattern clique searches and the
`k=3` graph enumeration); all commands are well below the 120 s timebox.
