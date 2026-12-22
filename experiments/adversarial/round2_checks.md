# Round-2 adversarial checks of strongest integrated witnesses

Independent from definitions in this retained lane-9 worktree.  No main-repo or
other-lane module is imported by the checker; main files were read only to
identify the precise integrated witness parameters and conventions.  Exact
Q ranks, Gram characteristic polynomials, GF(2) ranks and stabilizer counts are
computed with `experiments/adversarial/round2.py`; only explicit log2 price
numbers are floats.

Files:

- `experiments/adversarial/round2.py` — fresh independent checker.
- `experiments/adversarial/run_round2.py` — writes `round2_results.json`.
- `experiments/adversarial/round2_results.json` — machine-readable output.
- `tests/test_adversarial_round2.py` — 9 exact test functions (checker run:
  9 passed).

Reproduce:

```bash
python3 -m pytest -q tests/test_adversarial_round2.py
python3 experiments/adversarial/run_round2.py
```

Static tensor and causal/operational claims are explicitly separated below.

## 1. Lane 6 — Rules 1 vs 50 at w=2, h=1 (static tensor cuts)

Verified exactly on the open-rectangle indicator relation with inputs
`(I,L,R)` and outputs `(F,LT,RT)`, four geometric parties
`left_wall=(L,LT)`, `right_wall=(R,RT)`, `bottom=(I)`, `top=(F)`:

| cut | Rule 1 rank | Rule 50 rank |
|---|---:|---:|
| chosen `left_wall` | 3 | 3 |
| chosen `right_wall` | 3 | 3 |
| chosen `time_faces_together` (= `left_wall+right_wall`) | 7 | 7 |
| split `left_wall+bottom` | 4 | **5** |
| split `left_wall+top` | 4 | **5** |
| `bottom` | 4 | 4 |
| `top` | 4 | 4 |

All ranks here are exact rational flattening ranks of the 0/1 indicator
tensor.  This is a **static tensor cut-rank distinction only**; no causal or
operational cost separation is claimed or verified.

Adversarial checks:

- **Port bundling/relabeling does not explain it.**  The multiset of all seven
  four-party cut ranks is `[3,3,4,4,4,4,7]` for Rule 1 and
  `[3,3,4,4,5,5,7]` for Rule 50, so no party permutation combined with
  invertible local maps can identify the two tensors (local invertibles and
  party permutations preserve every party-union flattening rank).
- **Conventional output statistics do not separate them either.**  Both have
  7 distinct one-step output tuples `(F,LT,RT)`, the same preimage
  multiplicity multiset `[1,1,1,1,4,4,4]`, and identical output Shannon
  entropy 2.5 bits.  Only a rule-level detail (truth-table popcount 1 vs 3)
  differs trivially.
- **No cheaper witness / no mismatch found** in the claimed chosen-vs-split
  ranks; the witness is valid as a counterexample to sufficiency of the three
  chosen cuts.  It remains subject to the original static-only caveat.

## 2. Lane 7 — Rule 15 vs Rule 30 passive sensors and dim-6 greedy witness

### 2.1 Passive sensor witness (verified) and a labeling/scope mismatch

Exact passive traces over cells at times 0,1,2 on the 3-cell ring:

| quantity | Rule 15 | Rule 30 |
|---|---:|---:|
| exact minimum grouped sensors | **1** | **2** |
| optimal sensor masks | `[1,2,4]` | `[3,5,6]` |
| classes with one cell sensor | 8 | 7 |
| full-sensor trace entropy | 3 bits | 3 bits |
| minimum individual observations | 3 | 3 |
| static one-step party cut profile | rank 4 (`log2=2`), flat `1/4 x4`, all 3 parties | identical |
| transition image size | **8 (bijection)** | **5** |
| preimage multiplicity multiset | `[1x8]` | `[1,1,1,2,3]` |

The passive sensor numbers and identical flat static cut profiles are
confirmed exactly.  **Mismatch found in the lane-7 narrative/certificate:**
Rule 15 is *affine linear*, not nonlinear:
`f_15(l,c,h) = 1 xor l` (coefficients `(is_affine=True, a=1, b=0, d=0,
const=1)`).  Lane 7's `linear_coefficients(15)` returns `None` only because
that helper tests homogeneous GF(2)-linearity (`f(000)=0`), and its test
asserts that `None`; calling Rule 15 "nonlinear" and saying `g` is undefined
for both states is inaccurate:

- Rule 15's graph support is an affine coset (verified by affine-subspace
  closure); as a uniform affine graph state it is a stabilizer state with
  homogeneous-linear-part BFM counts `g=0, e=(1,1,1), s=(2,2,2)` (the linear
  part is `y_i = x_{i-1}`, locally equivalent to triangle EPRs).
- Rule 30's support is not an affine subspace and it is genuinely nonlinear
  and non-bijective, so it has no stabilizer `g`.

Conventional invariants already separate the pair: Rule 15 is affine and
bijective with one-step output entropy 3, while Rule 30 is nonlinear and
non-injective with one-step output image 5.  Thus the observation "same static
cut profile, different sensor cost" remains a valid insufficiency example,
but these two rules are not otherwise matched, and the supplied labels
"both nonlinear / g undefined for both" should be corrected in synthesis.

### 2.2 Dim-6 greedy strict witness (verified)

For `n=6`, `A` rows `[3,2,1,16,24,8]`, `C` rows `[9,4,32]`, horizon `T=3`:

- row orbits `c A^j` (`j=0..3`) are the supplied vectors, with trace
  dimensions `[4,3,3]`;
- trace spans equal `span(e0,e1,e3,e4)`, `span(e0,e1,e2)`,
  `span(e3,e4,e5)` exactly;
- subset ranks: `{0}:4, {1}:3, {2}:3, {0,1}:5, {0,2}:5, {1,2}:6,
  {0,1,2}:6`; exact grouped cost **2**, unique optimum `{1,2}`;
- greedy max-marginal-rank picks `0,1,2` (cost **3**); trace 0 is the unique
  strictly largest first trace (dim 4 vs 3,3), and after trace 0 adding either
  remaining trace leaves rank 5 < 6, so greedy fails under every tie-break;
- individual observations cost **6** (observability rank 6; each observation
  is one row, so 6 is exact).

No cheaper explanation found; this is an abstract linear grouped-sensor
witness (causal/observability model explicitly stated by lane 7).  The
dimension-minimality claim (no strict witness at `n<=5`) was not independently
re-enumerated here; only the \(n=6\) witness and strict margin were verified
(open risk).

## 3. Lane 8 — T1/T2 equal-summary gluing witness and parity-neighbor cuts

Verified for the ordered amplitudes
`T1 = (0,0,1,1,1,1,0,2)` and `T2 = (0,1,1,0,1,0,2,1)`:

- For every party `A,B,C`: exact rank **2**, `norm2 = 8`, full-basis party
  Gram charpoly `lambda^2 - 8 lambda + 8`.  The normalized squared spectrum
  has discriminant 32 (non-square), so the spectrum is non-dyadic
  (`1/2 +/- sqrt(2)/4`) and neither tensor is a stabilizer state; `g` is not
  defined for either.
- Exact 3-tangle: raw `0` for T1, raw `32` for T2; normalized `0` vs `1/2`.
  Thus T1 is W-class and T2 is GHZ-class; zero vs nonzero tangle is
  SLOCC-invariant, so **no invertible local map or local frame/port
  rebundling maps T1 to T2**.  A conventional invariant (3-tangle, absent
  from the proposed party-cut summary) does explain the difference.

Parity neighbor `N(C,D,E)=delta_{C,D xor E}`, contracting party C of the block
with neighbor C, composite parties `A,B,D,E`; exact full-basis cut Gram
charpolys:

| cut | T1 rank / charpoly | T2 rank / charpoly | same? |
|---|---|---|---|
| A | 2 / `[1,-16,32]` | same | yes |
| B | 2 / `[1,-16,32]` | same | yes |
| D | 2 / `[1,-16,48]` | same | yes |
| E | 2 / `[1,-16,48]` | same | yes |
| AB | 2 / `[1,-16,32,0,0]` | same | yes |
| AD | **3** / `[1,-16,64,-64,0]` | **4** / `[1,-16,56,-64,16]` | **no** |
| AE | **3** / `[1,-16,64,-64,0]` | **4** / `[1,-16,56,-64,16]` | **no** |

`AB` full Gram is 4x4 (a zero basis row is included), giving the degree-4
charpoly `[1,-16,32,0,0]`; a reduced row-basis calculation would incorrectly
drop a zero eigenvalue.  The copy-neighbor control `N(C,D,E)=delta_{E,C}` has
all seven cuts identical between T1 and T2 (including D rank 1 charpoly
`[1,-16,0]`, AB rank 2, AD/AE rank 2), confirming that the AD/AE separation
is **boundary-choice dependent**, not visible with every neighbor.

Smaller support-4 equal-summary collision `F1=(0,1,1,1,1,0,0,0)`,
`F2=(0,1,1,0,1,0,1,0)`: independently verified that the local integer matrices
`A0=[[1,-1],[1,1]]`, `I`, `A2=[[1,1],[-1,1]]` map F1 to `2*F2` exactly, and
that correcting the parity neighbor by `A2^{-T}` on its C port makes the glued
composite match the external-`A0` image of the original composite.  This
smaller collision is a local-frame/interface artifact, unlike T1/T2 (tangle
obstruction).

Static boundary-tensor claim only; no causal/operational cost is claimed.

## 4. Lane 10 — N=9, t=3 Rules 90 vs 102 frame-optimized witness

### 4.1 Exact original maps, connectivity, and conventional invariants

Direct GF(2) row powers of the 3-step maps on ring N=9 (no Frobenius shortcut
for t=3):

- Rule 90 and Rule 102 both have dependency graph **one connected component
  of 18 vertices** (9 inputs + 9 outputs), no repeated triples.
- Both maps have rank `rank_F = 8`, output image size 256, output entropy
  `8` bits, kernel dimension 1 with sole kernel basis vector `0b111111111`
  (all-ones), every row weight 4, 36 total edges.
- Separate past/future register access (6 registers `xA,yA,xB,yB,xC,yC`, each
  3 bits): all six single-register cut entropies are 3 for both rules; the
  31-cut entropy multiset is identical `{3:6, 6:18, 8:1, 9:6}`.
- Labeled 6-register cut entropies differ on 6 of 31 cuts, but the profile of
  Rule 90 is mapped to Rule 102 by a permutation of the six registers:
  `(0,3,2,5,4,1)` and `(0,3,4,1,2,5)`.  Thus even the fine labeled register
  profile difference is erased by observer relabeling at t=3.
- Consequently none of the conventional invariants tested (rank of F, output
  entropy, row weights, edge count, kernel, connectivity, single-register
  entropies, unlabeled/labeled-up-to-permutation register cuts) separates the
  two rules.  Only the chosen party-grouping frame-optimized stabilizer/rank
  counts below do.

### 4.2 All 18 dihedral frames (exact GF(2) BFM counts)

Frame convention independently implemented: `y' = S^s R^r y` with
`(S y)_i=y_{i+1}`, `(R y)_i=y_{-i}`, i.e. row `i` of `F_{r,s}` is
`F[((-1)^r)*(i+s) mod N]`.  All 18 `(r,s) in {0,1}xZ_9` were computed.

- **Rule 90**:
  - Fixed lab `(0,0)`: `g=6, e=(0,0,0), s=(6,6,6)`, exact price interval
    `[6,6]` (`G^{tensor 6}`, rank 64).
  - Minimum lower/upper endpoints over frames: `min_L = 4`,
    `min_U = 2 + log2 7 = 4.807354922057604`.
  - Frames achieving the minimum are exactly `(0,4)` and `(0,5)` (two tied
    frames), each with `g=2, e=(1,1,1), s=(4,4,4)`.
    `s_i=4` is the **log2 party cut rank**; actual flattening rank is
    `2^4 = 16`.  (The lane-10 notes phrase "cut rank 4" is ambiguous; it must
    mean log2 rank = 4, not linear rank 4.  Tests assert both.)
  - Every other Rule 90 frame has lower endpoint `L=6` (frames with
    `s=(6,6,6)` or `max s=6`), so no cheaper dihedral frame exists.
    Price upper values by frame class: `(6,0,0)`->6; `(2,1,1)`->4.807;
    `(4,1,1)`->6.807; `(2,2,2)`->7.615.
- **Rule 102**:
  - **Every one of the 18 frames** has `s=(6,6,6)`, hence `max s = 6 >= 6`
    and flattening lower bound 6 (actual party cut rank 64 on all parties).
  - Minimum price interval over frames is exact `[6,6]` at three tied
    reflections `(1,1)`, `(1,4)`, `(1,7)`, all with `g=6, e=(0,0,0)`.
  - Lab `(0,0)`: `g=0, e=(3,3,3), s=(6,6,6)`, interval
    `[6, 3 log2 7 = 8.422064766172813]`.  Other frames have either
    `g=2,e=(2,2,2)` with upper `2+2 log2 7=7.6147` or `g=6,e=0` upper 6.
- **Certified static gap:**
  `min_U(Rule 90) = 2+log2 7 = 4.8073549 < 6 = min_L(Rule 102)`,
  gap `= 6-(2+log2 7) = 1.192644... > 1.19` bits.  This survives all 18
  dihedral frames and all rotations of the *contiguous* block boundary
  (offsets 0,1,2).

No cheaper dihedral frame was found.  The tied cheapest frames have identical
wiring costs, so tie-breaking does not hide a cheaper frame.

### 4.3 Charged wiring models and one-shot comparison (static vs causal)

Independent implementation of the lane-10 wiring metrics: old output site
`j -> sigma(j)=((-1)^r j - s) mod N`, cyclic distance; `C_hop = sum d`,
`C_cut = #ports changing 3-cell block`, `D_lb = max d`, and
`C_swap = d(N-d)` for translations (`r=0`).

- Rule 90 cheapest `(0,4)` and `(0,5)`: `C_hop=36`, `C_cut=9`, `D_lb=4`,
  `C_swap=20`.
- Rule 102 cheapest `(1,1),(1,4),(1,7)`: `C_hop=20`, `C_cut=6`, `D_lb=4`,
  `C_swap=None` (reflections; SWAP count not claimed).
- Lab frame has zero wiring for both rules.
- Under any 1:1 additive one-shot bookkeeping (`price_U + metric` for
  `metric in {C_hop,C_cut,D_lb,C_swap}`), the **lab frame is best for both
  rules**: Rule 90 lab 6.0 vs cheapest moving >= 4.807+4 = 8.807; Rule 102
  lab 8.422 vs moving >= 6+4 = 10.0.  Thus the static frame-optimized gap is
  not an operational one-shot win under these explicit models; it is a static
  tensor-rank price statement.  Repeated-use amortization is metric- and
  convention-dependent (e.g., Rule 90 guaranteed upper saving `1.193` bits vs
  lab exact 6 requires at most ~31 uses to amortize `C_hop=36`, ~8 uses for
  `C_cut=9`, ~4 uses for `D_lb=4`, ~17 uses for `C_swap=20`; the true saving
  may be larger because Rule 90 moving price is only bounded in `[4,4.807]`).
  For Rule 102 the lab lower bound equals moving exact 6, so no guaranteed
  lab-to-moving saving is certified from these intervals alone.
- Units are distinct resource types; no physical exchange rate or CA runtime
  bound is claimed.

### 4.4 Port-rebundling attack (important scope limitation)

Recomputing the same 18-frame optimization under different partitions of the
9 cells into three 3-cell parties:

| cell bundling (3 cells per party) | Rule 90 `[min_L,min_U]` | Rule 102 `[min_L,min_U]` | outcome |
|---|---|---|---|
| contiguous offset 0 (lane-10) | `[4, 4.8074]` | `[6, 6]` | gap ≥1.1926 |
| contiguous offset 1 | `[4, 4.8074]` | `[6, 6]` | same gap |
| contiguous offset 2 | `[4, 4.8074]` | `[6, 6]` | same gap |
| residue orbits `{0,3,6},{1,4,7},{2,5,8}` | `[6, 6]` | `[6, 6]` | **gap collapses** |
| other rebundling `{0,4,8},{1,5,6},{2,3,7}` | `[6, 6.8074]` | `[4, 4.8074]` | **gap reverses** (Rule 102 cheaper) |

So within the declared contiguous equal-party-block convention the t=3 gap
is real and immune to dihedral output frames and boundary offsets, and no
cheaper frame exists.  But it is **not invariant under arbitrary port
rebundling** of the nine cells: a residue-orbit rebundling equalizes both
rules at price 6, and another non-contiguous 3-party bundling reverses which
rule is cheaper.  This is a concrete instance of the central "port-bundling"
objection for the t=3 witness and should constrain how the result is stated
(static, contiguous-party grouping, frame-optimized only).

## 5. Summary of verdicts and adversarial findings

| witness | integrated numbers verified? | cheaper frame / rebundling / conventional explanation |
|---|---|---|
| lane 6 rules 1 vs 50 `w=2,h=1` | yes, exact | no party-permutation/local-frame explanation (7-cut multiset differs); output entropy/image/multiplicities same; static only |
| lane 7 Rule 15 vs 30 passive | yes, exact numbers | **label mismatch:** Rule 15 is affine linear & bijective, not nonlinear; conventional affine/bijective/image-size invariants and stabilizer g=0 (vs undefined) separate; static-cut insufficiency still valid; no operational bridge claimed |
| lane 7 dim-6 greedy strict | yes, exact | witness/strict margin verified; dimension-minimality n<=5 scan not re-run (open) |
| lane 8 T1/T2 gluing | yes, exact | 3-tangle 0 vs 1/2 separates (SLOCC W vs GHZ; no local frame/rebundling); parity neighbor required for AD/AE separation; copy neighbor hides it; static only |
| lane 10 N=9,t=3 90 vs 102 | yes within contiguous-party scope | no cheaper dihedral frame; all 18 frames checked; two/three tied minima; lab wins one-shot 1:1 wiring; **non-contiguous rebundling collapses at 6 or reverses**; conventional invariant rankF/entropy/edges/kernel/register cuts up to permutation do not separate; label "cut rank 4" means log2 rank 4 (rank 16) |

## 6. Open risks / caveats

- Lane 7's Rule 15 is affine linear, not nonlinear; any synthesis text must
  correct that label and not claim `g` is undefined for Rule 15.  The passive
  sensor result remains valid for the two rules as written.
- Lane 7 dim-6 witness is verified, but the exhaustive dimension-5 minimality
  scan was not independently repeated; the dimension-minimality label remains
  cited-from-lane-7 rather than independently reproduced here.
- Lane 8 T1/T2 are abstract boundary tensors, not CA rectangles; `g` undefined
  (non-stabilizer); gluing separation is boundary-neighbor dependent
  (parity vs copy).  No causal/operational interpretation.
- Lane 10's gap is a **static tensor-rank interval gap under contiguous
  equal-cell parties**; it is not invariant under arbitrary port rebundling
  (residue bundling collapses it; another bundling reverses it).  Price bounds
  are intervals (Rule 90 upper uses 7-term `M_2`; exact rank of `M_2^{tensor
  k}` for k>1 not used/certified); border/asymptotic rank remain separate
  literature facts.  Wiring models use arbitrary accounting units; no CA
  runtime or physical-energy claim.
- All prices in the lane-10 table are log2 tensor-rank bounds (flattening
  lower; explicit stabilizer normal-form rank upper), not probabilities or
  entropies; output entropy 8 bits is identical for both rules.

## 7. Suggested disposition for synthesis

- Keep lane 6 witness as a clean static four-party cut-sufficiency
  counterexample with its static-only caveat.
- Keep lane 7 passive numbers but fix "nonlinear" and `g` statements for Rule
  15; use Rule 29/71 or other true nonlinear examples for nonlinear-only
  claims.
- Keep lane 8 T1/T2 as non-stabilizer equal-summary compositional witness
  with boundary-neighbor and tangle caveats; F1/F2 as frame-artifact control.
- State lane 10 witness only within declared contiguous 3-block port grouping
  and dihedral output-frame optimization; note lab one-shot wiring comparison
  and non-contiguous rebundling collapse/reversal as the sharpest objections.
  Correct "cut rank 4" to log2 cut rank 4 (actual rank 16).
