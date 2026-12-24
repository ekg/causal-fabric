# Round-18 lane `round18_mm_windows6` — exact matrix-multiplication windows and a bounded rectangular subrank/border catalogue

Owner `round18-mm-windows6` · round 18 · goal `my0rmxio-n1hkoc` · claim prefix
`R18MW6-` · lane directory `experiments/round18_mm_windows6/` · test file
`tests/test_round18_mm_windows6.py`.

Commands:

```bash
python3 -m experiments.round18_mm_windows6.run_all
python3 -m pytest -q tests/test_round18_mm_windows6.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`
over `Q`.  There is **no floating point, no randomness, no wall-clock value,
no third-party library and no sibling-lane import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Committed sibling lanes were read only as committed
text/JSON/TSV (never imported or edited), and no root, tools, claims.tsv or
sibling file was modified.  Bounded exact computations carry declared caps
and certify finite facts only; the min-dimension-one family formula is proved
symbolically below.  No asymptotic closure, no `omega > 2` proof, and no
priority/novelty claim is made.

**Startup primary-literature verification.**  `web_search` response ids:
**`my1432si4k8lrx`** (exact subrank `M_{3,3,5}`, `Q(M_5)` window search) and
**`my14316bbcfohc`** (rank-47 `4x4x4` over `F_2` versus ordinary matrices).
`fetch_content` response id: **`my14apdcdc4uri`** (CHL19 arXiv:1911.07981v1
abstract, fetched verbatim).  Search summaries were used only to locate
sources and never as evidence.  No direct hexagonmath.org fetch was attempted
in this time-boxed lane; the unrefereed HEXAGON26 note is cited only through
committed sibling text, with the unrefereed/preprint caveat preserved.

Status labels: **proved** (self-contained symbolic/audited argument plus
exact lane certificates), **independently reproduced** (named external exact
theorem/committed value checked here), **conjectural** (open ledger),
**refuted** (explicit counterexample/correction).

---

## 0. Short verdict

1. **Rectangular catalogue for all 216 formats in `[1..6]^3` (Sections 1–2).**
   Every format has exact arithmetic for: quadratic upper bound (minimum over
   the three cyclic rotations of `(a+1)bc/(b+c)`), integer-refinement upper
   bound (`s n <= b j(j+1) + c (s-j)(s-j-1)`, `s=a+1`), flattening upper
   `min` leg dimension, min-cut gauge value `min(ab,ac,bc)`, and KMZ complex
   border-subrank/geometric-rank value `eh - floor((e+h-l)^2/4)` (for sorted
   `e<=h<=l`, `e+h>=l`, else `eh`).  All bounds are invariant under all six
   permutations of `(b,a,c)` (216 × 6 exact checks).  Exact values are
   certified for all 91 min-dimension-one formats, ten explicit clean
   coordinate witnesses verified by exact contraction (Section 2), and
   cited committed sibling lower bounds (M_4 = 9, M_5 = 12, (3,4,4)-type = 8,
   (2,3,6) = 6).  All remaining formats keep exact brackets `[0, Q_upper]`
   or cited lower-only brackets.

2. **`Q(M_{3,3,5})` remains in `[6,7]` (Section 3).**  Explicit size-6 clean
   coordinate witness verified exactly; size-7 upper from the integer
   refinement at the binding rotation `(3,3,5)`, `s=4`, `n=7`, `j=2`
   (`28 = 3·2·3 + 5·2·1`).  Equality-case analysis: any size-7 restriction
   must have `t_i+u_i=4`, exactly three indices with `(t,u)=(3,1)` and four
   with `(2,2)` (since `sum 1/t = b = 3`, `sum 1/u = c = 5`), forcing row
   class sizes `[3,2,2]` and column class sizes `[1,1,1,2,2]`.  For the
   single-row/column rank-one ansatz `A_i = e_{p_i} a_i^T`,
   `B_j = b_j e_{q_j}^T`, an exact exhaustive enumeration of all `C(15,7) =
   6435` cell subsets of the `3×5` grid shows: every underlying constraint
   graph has clique number `>= 4` (`6435/6435`), `1710` have no complete
   directed `K_4`, `930` match the equality row/column count profile, and
   `210` of those contain a complete directed `K_4`, which is infeasible in
   dimension 3 over every field (rank-case lemma in Section 3).  This is a
   **scoped finite no-go for that ansatz only**, not a proof that general
   size-7 restrictions do not exist; the general window stays open.

3. **`Q(M_5)` remains in `[12,14]` (Section 4).**  Own unconditional upper is
   `15` (integer refinement at `r=5`); upper `14` is the committed
   `round18_mm_rank_sandwich` odd-side equality exclusion auditing the
   unrefereed HEXAGON26 note.  No proof of `Q(M_5) <= 13` was obtained; no
   size-13 witness was constructed.  The committed size-12 coordinate maximum
   is cited as text, not re-searched here.

4. **Rank brackets unchanged (Section 5).**  Own exact Strassen 7-term
   certificate recomposes `M_2` coefficientwise over `Q` (`R(M_2) <= 7`,
   combined with cited Landsberg/CHL19 gives `R(M_2)=Rbar(M_2)=7`).
   `R(M_3) in [17,23]`, `R(M_4) in [31,48]`, `Rbar(M_3) in [17,23]`,
   `Rbar(M_4) in [29,48]` are preserved with cited sources.  No smaller
   decomposition was found or claimed.  Caveat recorded: rank-47 schemes for
   `4×4×4` are characteristic-2 constructions and do **not** yield an
   ordinary-matrix decomposition over `Q/C`; `48` remains the cited ordinary
   upper bound.

5. **Honest negatives and provenance (Sections 6–7).**  No closure of any
   requested window; no new rank decomposition; no `omega > 2` proof; KMZ
   values are complex-field only; rank-47 source is search-index only and
   unverified; HEXAGON26 is unrefereed.  All open items remain explicitly
   listed in `results.json.open_ledger`.

---

## 1. Definitions, fields and caps

- **Tensor.** `M_{b,a,c} = Σ_{i<b,j<a,k<c} E^{b×a}_{ij} ⊗ E^{a×c}_{jk} ⊗
  E^{c×b}_{ki}`, leg dimensions `(ba, ac, cb)`; `X` is `b×a`, `Y` is `a×c`,
  `Z` is `c×b`, trilinear form `tr(Z X Y)`.
- **Restriction.** `<r>_3 <= M_{b,a,c}` iff there are linear maps
  `X_0..X_{r-1}`, `Y_0..Y_{r-1}`, `Z_0..Z_{r-1}` with
  `tr(Z_l X_i Y_j) = δ_{ijl}`.
- **Clean coordinate witness.** A set `T` of triples `(i,j,k)` with all three
  pair projections of size `|T|` and no extra surviving support triples;
  certifies `<|T|>_3 <= M_{b,a,c}` by exact canonical contraction.
- **Bounds.** Quadratic `Q(b,a,c) <= min_cyclic (a+1)bc/(b+c)`; integer
  refinement `s n <= b j(j+1) + c (s-j)(s-j-1)` with `s=a+1`,
  `0<=j<=a`; flattening `Q <= min(ba,ac,cb)`; KMZ complex border value
  `Qbar_C = GR_C`.  Quadratic/integer-refinement upper bounds are cited from
  committed `round18_mm_rank_sandwich` (auditing HEXAGON26 Lemma 3) and hold
  over every field; the arithmetic specialization is re-verified here.
- **Caps** (`results.json.parameters.caps`): catalogue dimensions `1..6`
  (`216` formats), exhaustive `C(15,7)=6435` cell-subset enumeration, 10
  explicit verified coordinate witnesses.  All finite computations are
  bounded exact arithmetic and certify finite facts only.

---

## 2. Rectangular catalogue and explicit witnesses

`core.rectangular_catalogue()` emits one row per format `(b,a,c)` in
`[1..6]^3` with exact `quadratic_upper` (Fraction string), `quadratic_ceil`,
`integer_refinement_upper`, `flattening_upper`, `Q_upper =
min(integer_refinement_upper, flattening_upper)`, `min_cut`, `Qbar_C_KMZ`,
lower bound with provenance, and exact/status flags.  The exact finite-fact
counts are:

- `216` formats total; all bounds `S3`-invariant on all `216 × 6` checks.
- `91` min-dimension-one formats certified exact by the symbolic theorem
  `Q(M_{b,a,c}) = min(two non-unit dims)` (Section 2.1).
- `10` formats certified exact by own clean coordinate witnesses (all
  contraction/closure checks true): `(2,2,2)=2`, `(2,2,3)=3`, `(2,2,4)=4`,
  `(2,2,5)=4`, `(2,2,6)=4`, `(2,3,5)=5`, `(2,4,5)=6`, `(3,3,3)=6`,
  `(3,3,4)=6`, `(3,3,5)` lower `6` (upper `7`, open).
- `6` further exact rows rely on cited committed sibling lower bounds:
  `(2,3,6)=6`, `(4,4,4)=9`, `(5,5,5)=12`, and the three permutations of
  `(3,4,4)=8` (R18MB3-02).
- All other formats are recorded as open with exact `Q_upper` and zero
  certified lower bound (no lower bound is invented).

### 2.1 Min-dimension-one theorem (own symbolic proof)

If `min(a,b,c)=1`, the tensor has two non-unit dimensions `u <= v`.
Flattening ranks are `(u, v, uv)`, so `Q <= u` and `Rbar >= uv`; the diagonal
coordinate matching of size `u` (distinct labels on the two non-unit legs)
gives `Q >= u`, support `uv` gives `R <= uv`, and tensor powers are
`M_{u^k,1,v^k}`, giving `Q~ = u` and `R~ = uv`.  The other placements of the
unit dimension are cyclic/transpose equivalent.  The catalogue additionally
verifies arithmetic equality `integer_refinement_upper = min(other two)` for
all `91` such formats in `[1..6]^3`.

---

## 3. Target `Q(M_{3,3,5}) in [6,7]`

### 3.1 Exact arithmetic and equality structure

Quadratic rotations at `(3,3,5)` are `15/2` (middle 3, binding at the two
orientations `(3,3,5)` and `(5,3,3)`) and `9` (middle 5).  Integer refinement
at `(b,a,c)=(3,3,5)`, `s=4`, `j=2` gives `4·7 <= 3·6 + 5·2 = 28`, so
`Q <= 7`.  Explicit clean coordinate witness of size 6 is
`{(0,0,0),(0,1,1),(0,2,2),(1,0,3),(1,1,4),(2,2,3)}` (verified by exact
closure and canonical contraction).

Equality at `n=7` forces equality in every step of the recovery-time
argument: `t_i + u_i = 4` for all `i`, `6/t_i + 2/u_i = 4` (so
`(t_i,u_i) in {(2,2),(3,1)}`), `sum 1/t_i = b = 3`, and `sum 1/u_i = c = 5`.
Solving the integer counts gives exactly three indices with `(3,1)` and four
with `(2,2)` (`3·1/3 + 4·1/2 = 3`; `3·1 + 4·1/2 = 5`).  In the generic
middle-basis subspace picture this (degeneracy of the `d_1=3,\ d_2=6,\ d_3=7`
flavours) corresponds to row class sizes `[3,2,2]` and column class sizes
`[1,1,1,2,2]` for a single-row/column ansatz; the exact finite obstruction
below is scoped to that ansatz.

### 3.2 Scoped finite no-go for the single-row/column rank-one ansatz

Consider restriction indices `i=0..6` with
`A_i = e_{p_i} a_i^T` (`3×3`, `p_i in {0,1,2}`, `a_i in K^3`) and
`B_j = b_j e_{q_j}^T` (`3×5`, `q_j in {0..4}`, `b_j in K^3`).  Then
`A_i B_j = (a_i·b_j) E_{p_i,q_j}` and the diagonal condition reduces to
choosing seven distinct cells `(q_i,p_i)` in the `3×5` grid and vectors
`a_i,b_j in K^3` with `a_i·b_j = 0` for every directed edge `i->j`
(`i != j`) where `(q_j,p_i)` is one of the seven cells, and `a_i·b_i != 0`.
Equivalently, `a_j` must not lie in `span{a_i : i->j, i != j}`.

If four indices form a **complete directed `K_4`** (every ordered pair is an
edge), no such vectors exist over any field: among four vectors in `K^3`,
if their rank is 3 some three form a basis and the fourth lies in its span;
if their rank is `<= 2`, all lie in a plane (or line), and for every `j` the
other three span a subspace that either equals the plane containing `a_j`
or is a line containing `a_j` (when all four are collinear), so the
non-membership condition fails for at least one `j`.

Exact bounded enumeration over all `C(15,7) = 6435` seven-cell subsets:
every underlying undirected constraint graph has clique number `>= 4`
(`6435/6435`); `1710` subsets contain no complete directed `K_4`; `930`
subsets have equality row/column class counts `[3,2,2]` and
`[1,1,1,2,2]`; `210` of those contain a complete directed `K_4` and are
therefore infeasible.  The remaining configurations are **not** resolved by
this finite certificate; general linear restrictions (arbitrary rank `A_i`,
`B_j`) are not covered.  Hence the general window remains open `[6,7]`.

---

## 4. Target `Q(M_5) in [12,14]`

At `r=5`: quadratic bound `r(r+1)/2 = 15`; integer refinement minimum over
`j=0..5` is `15` (e.g. `j=2`: `5·6+5·12 = 90 = 6·15`).  Own unconditional
window is `[12,15]`.  The committed sibling `round18_mm_rank_sandwich`
odd-side equality exclusion (auditing the unrefereed HEXAGON26 note) gives
`Q(M_5) <= 14`, and the committed exhaustive coordinate-box maximum gives
lower `12`.  This lane obtains **no** proof of `Q(M_5) <= 13` and constructs
no size-13 witness; the bracket `[12,14]` is unchanged and honestly recorded
as open.

---

## 5. Rank and border-rank brackets

Own exact certificate: `core.strassen_m2_check()` recomposes the Strassen
7-term scheme coefficientwise to `M_2` over `Q` (`equal_to_M2 = true`,
support 8, 7 terms), certifying `R(M_2) <= 7`.  Combining with cited
Landsberg title theorem / CHL19 gives `R(M_2) = Rbar(M_2) = 7` as reference.

Preserved cited brackets (no improvement claimed):

- `R(M_3) in [17,23]`: lower `Rbar(M_3) >= 17` from CHL19
  arXiv:1911.07981v1 abstract item (iii) (fetched, response id
  `my14apdcdc4uri`); upper 23 from Laderman 1976 / Courtois–Bard–Hulme
  arXiv:1108.2830v3 (cited through committed `round18_mm_frontier2`).
- `R(M_4) in [31,48]`: lower `2r^2 - 1 = 31` from Landsberg
  arXiv:math/0407224v3 Theorem 4.1 (cited); upper 48 from the rational
  48-term scheme of Dumas–Pernet–Sedoglavic arXiv:2506.13242 (cited through
  committed sibling).
- `Rbar(M_3) in [17,23]`, `Rbar(M_4) in [29,48]` (Landsberg–Michałek 29
  cited via sibling).
- Own Kronecker-square `49`-term `M_4` upper bound is cited from committed
  `round18_mm_higher` (not recomputed here).

**Rank-47 caveat.**  Search-index sources (`my14316bbcfohc`) report
`R(M_4) <= 47` over `F_2` (AlphaTensor and local-optimality literature; see
also Kauers–Moosbauer survey).  This is a characteristic-2 scheme and does
not yield a 47-term ordinary (rational/complex) decomposition; `48` remains
the cited ordinary upper bound.  The rank-47 sources were not fetched as
primary PDFs in this time-boxed lane and are recorded only as a caveat.

---

## 6. KMZ border/geometric values and asymptotic caveats

`core.kmz_border_value` implements the cited KMZ20 Theorem 3 formula over an
algebraically closed field: for sorted `e<=h<=l`, `Qbar = GR = eh -
floor((e+h-l)^2/4)` if `e+h>=l`, else `eh`.  Values for square formats
`r=2..6`: `3, 7, 12, 19, 27` (strictly above the corresponding exact
`Q` values where known: `2<3`, `6<7`, `9<12`, `Q(M_5)<=14<19`).  These are
complex-field border subrank/geometric rank values; over `Q` only
`Q <= Qbar_Q <= KMZ value` is recorded and exact `Qbar` over `Q` stays open.

`Q~(M_n) = n^2` is cited from WZ25 Theorem 4.22 and min-cut gauge values
`min(ab,ac,bc)` are recorded in the catalogue; no non-square `Q~` exact value
is claimed, no asymptotic rank closure is given, and **no proof of
`omega > 2` is given or claimed**.

---

## 7. Provenance, honest negatives and open ledger

- Fetched primary source this lane: CHL19 arXiv:1911.07981v1 abstract
  (`https://arxiv.org/abs/1911.07981`, response id `my14apdcdc4uri`);
  confirmed abstract items (i) `Rbar(M_2)=7` and (iii) `Rbar(M_3)>=17`.
- Search ids: `my1432si4k8lrx`, `my14316bbcfohc` (locator only; no automated
  summary used as evidence).
- Cited through committed sibling text only: KMZ20 (`arXiv:2002.09472v3`
  Theorem 3), WZ25 (Theorem 4.22), Landsberg (`arXiv:math/0407224v3`
  Theorem 4.1), CHL19, DPS25 (`arXiv:2506.13242`), HEXAGON26
  (`hexagon:2612.04515v1`, **unrefereed AI-generated preprint**), rank-47
  `F_2` search-index records (not primary-verified).
- Honest negatives: no closure of `Q(M_{3,3,5})`, no `Q(M_5) <= 13`, no
  smaller rank decomposition, no `omega > 2`, no general impossibility proof
  from the finite `3×5` obstruction, no priority/novelty claim.
- Open ledger: `Q(M_{3,3,5}) in [6,7]`; `Q(M_5) in [12,14]`; `Q(M_6)` and
  general `Q(M_r)`; `Qbar` over `Q`; exact `R(M_3) in [17,23]`,
  `R(M_4) in [31,48]`, border ranks; non-square `Q~`; `omega > 2`.
