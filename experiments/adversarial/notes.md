# Lane 9 — adversarial replication (Round 1)

Independent checker derived from the conventions in `context.md`.  Nothing here
imports `seed.py` or another lane; the seed is only hashed in
`results.json` for provenance.

## Files and reproduction

- `experiments/adversarial/adversarial.py` — independent exact checker.
- `experiments/adversarial/run_adversarial.py` — writes `results.json`.
- `experiments/adversarial/results.json` — machine-readable results.
- `tests/test_adversarial.py` — 26 exact tests.

Commands run:

```bash
python3 -m pytest -q tests/test_adversarial.py
python3 experiments/adversarial/run_adversarial.py
```

`adversarial.py` uses exact integers for all tensors and Gram matrices, exact
`Fraction` arithmetic for diagonal-spectrum and protocol checks, and GF(2)
bitmask elimination for the BFM stabilizer counts and rank formulas.  No
floating point is used in any certificate; floats appear only for log2 costs.

## Conventions fixed by this checker

- `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`; this gives Rule 90 `l xor h`,
  Rule 102 `c xor h`, Rule 170 `h`.
- Local cell basis index `2*x + y` for `(x,y)`.
- Periodic ring of `N=3t` cells; scaled parties are the contiguous blocks
  `A=[0,t)`, `B=[t,2t)`, `C=[2t,3t)`, with party labels ordered by residue
  `r = 0..t-1`.
- Ungrouped leg order is `(x0,y0,x1,y1,x2,y2)`.
- Output relabeling convention: `shift_s(y)_i = y_{i+s}`, and
  `reflect_s(y)_i = y_{s-i}` (indices mod `N`).

## Three-site exact results

### Normal forms and scalar

All arrays and local maps are exact integers; the Hadamard used is the
unnormalized integer `[[1,1],[1,-1]]`.

- Rule 102 under local `(x,y) -> (x, y xor x)` equals Rule 170 exactly.
- Rule 90 under local `(x,y) -> (x, y xor x)`, then Hadamard on every `x`
  register, then the diagonal sign gate `(-1)^(b z)` at party A, equals
  `4 * Delta_4` exactly:
  `{(j,j,j): 4 for j in 0..3}`.  The scalar is exactly `4` with unnormalized
  integer Hadamards.  With normalized unitaries the same tensor is
  `(1/2) Delta_4`, i.e. two normalized GHZ copies; the normalization factor is
  the only source of the different scalar convention.
- The forward local map has determinant `±4` (invertible), and its inverse
  gives an exact `Delta_4 -> T_90` protocol with rational local entries.
- Rule 90 is locally equivalent to `Delta_4`; Rule 102 is locally equivalent
  to Rule 170 and to the `2x2` matrix multiplication tensor `M_2` (one local
  bit swap on party C).  The party Gram matrices are all `2 I_4` (unnormalized
  `T T^dag`) and normalized spectra are `1/4` four times; named Schmidt
  entropy is `2` bits.  This holds for every rule and all three party cuts.

### Six ungrouped legs

- The six single-leg cuts (each of `x0,y0,x1,y1,x2,y2` against the other five)
  are **all** rank 2 with flat spectrum `1/2,1/2` (entropy 1) for all three
  rules.  This was tested, not assumed.
- All 31 nontrivial bipartitions were computed exactly:
  - Rules 90 and 102 have the same **unlabeled multiset** of cut spectra:
    6 rank-2 flat, 19 rank-4 flat, 6 rank-8 flat.
  - Rule 170 has a different multiset: 3 rank-1, 12 rank-2, 12 rank-4,
    4 rank-8.
  - **Labeled** cuts separate Rule 90 from Rule 102 on 6 of the 31 cuts, all
    3-vs-3 cuts.  Smallest witness: `{x0,y0,x1}` has rank 8 for Rule 90 and
    rank 4 for Rule 102.  No 1- or 2-leg labeled cut separates 90/102.
  - Rule 170 differs from 90/102 on 10 labeled cuts; smallest witness is the
    2-leg cut `{x0,y2}`: rank 4 for 90/102, rank 1 for 170.

## Scaled checks, t = 1, 2, 4

For `t = 2^k`, `N=3t`, the t-step maps were verified against
`S^{-t}+S^t` (Rule 90), `I+S^t` (Rule 102), and `S^t` (Rule 170) for every
input at t=1,2,4.  The tensor factorizes as `t` independent copies of the
three-site tensor, one per residue mod `t`.

| quantity | t=1 | t=2 | t=4 |
|---|---:|---:|---:|
| output image size Rule 90 / 102 | 4 | 16 | 256 |
| output entropy Rule 90 / 102 | 2 | 4 | 8 |
| uniform preimage multiplicity 90/102 | 2 | 4 | 16 |
| output image size / entropy Rule 170 | 8 / 3 | 64 / 6 | 4096 / 12 |
| unique output shift s with `y90 = shift_s(y102)` | 1 | 2 | 4 |
| party cut rank (each of A,B,C, all rules) | 4 | 16 | 256 |
| log2 party rank / flat entropy | 2 / 2 | 4 / 4 | 8 / 8 |
| BFM `g` Rule 90 | 2 | 4 | 8 |
| BFM `e_AB=e_BC=e_CA` Rule 90 | 0 | 0 | 0 |
| BFM `g` Rule 102 and 170 | 0 | 0 | 0 |
| BFM `e_AB=e_BC=e_CA` Rule 102 and 170 | 1 | 2 | 4 |

All party Gram matrices at scale `t` are exactly `2^t I_{4^t}`; normalized
spectra are flat `2^{-2t}` with multiplicity `2^{2t}`.  Rule 90's local
transformation maps the scaled tensor to exactly `4^t Delta_{4^t}`
(`4^t * G^{tensor 2t}`), i.e. `2t` global GHZ bits.  Rule 102's local XOR
equals Rule 170 at all scales and is `t` independent triangle/EPR copies
(`t` pairs per edge).  Exact array transformations were checked directly at
t=1,2, and at t=4 via the exact residue tensor-power factorization plus the
verified t=1 local map.

Unique output shift: the exact map-level test finds `s = t` only.  Note that
`s=2t` (the opposite block cyclic shift) is the inverse direction: shifting
Rule 90's outputs by `2t` recovers Rule 102.  Both `s=t` and `s=2t` are one
block apart on the 3-block ring.

## Rank 4 vs rank 7, and border/asymptotic separation

- Rule 90 normal form is `4 * Delta_4`.  Flattening rank is 4 (so tensor rank
  >= 4), and the explicit `Delta_4 -> T_90` local protocol proves rank <= 4;
  **exact tensor rank = 4**.
- Rule 102 is locally equivalent to `M_2`, the 2x2 matrix multiplication
  tensor.  A seven-term Strassen decomposition was constructed and verified
  exactly over integers (`U,V,W` 4x7 with entries in `{-1,0,1}`; sum of 7
  rank-one terms equals `T_102` exactly).  Thus rank <= 7.  Flattening gives
  only 4; the Alder-Strassen bound at `n=2` gives `2*4-2=6 < 7`.  The lower
  bound 7 is the known Winograd/Strassen theorem (not re-proved here);
  treating `rank(T_102)=7` as known literature, the exact rank is 7.
- **Border rank:** the established value for `M_2` is 7 (Landsberg, literature;
  not independently re-proved here).  Border rank is not the per-triple
  asymptotic cost exponent.
- **Asymptotic rank:** `M_2^{tensor t}` is `M_{2^t}` up to local basis
  permutation, so `log2 rank(M_2^{tensor t}) / t -> omega` (the matrix
  multiplication exponent).  `omega` is known to satisfy `2 <= omega < 2.373`
  (classical bounds), and `omega > 2` is open.  Therefore:
  - `log2 7 = 2.807...` is the exact t=1 cost, not `omega` or a lower bound on
    `omega`; indeed known upper bounds have `omega < log2 7`.
  - For every finite t, the Alder-Strassen bound gives
    `rank(M_{2^t}) >= 2*4^t - 2^t > 4^t`, so the finite-t gap per triple is
    strict (`log2 lower/t > 2` for t=1,2,4: 2.585, 2.404, 2.238).
  - The many-copy comparison "2 versus omega" is a comparison of exponents;
    it is only an asymptotic *gap* if `omega > 2`, which is open.  The exact
    finite-t witnesses and the t=1 rank-4 vs rank-7 separation are unconditional.
  - Cost brackets used in `results.json`: lower bound = max(flattening 2t,
    log2(2*4^e-2^e)) from restriction to e triangle copies; upper bound =
    `g + e log2 7` from explicit Strassen copies.

## Output translation/reflection models and cheapest protocols

Three explicitly separated models (no physical-energy claim):

1. **Fixed-lab static local model.**  Parties are the *same-coordinate*
   `(x_i,y_i)` blocks; allowed operations are arbitrary local invertible
   linear maps (and restrictions).  Under this model Rule 90 and Rule 102 are
   not locally convertible: tensor ranks are 4 vs 7 and tensor g is 2 vs 0.
   Cheapest diagonal-shared protocols: `Delta_4 -> T_90` cost `log2 4 = 2`
   bits (explicit); `Delta_7 -> T_102` cost `log2 7 = 2.807...` bits
   (explicit Strassen protocol; `Delta_d` with `d<7` impossible for exact
   local generation by rank 7).  At scale t costs are `2t` vs
   `log2 rank(M_{2^t})`, bracketed as above.

2. **Free output translation/reflection model.**  If relabeling output ports
   by a global cyclic shift or reflection is free, the gap **does not
   survive**:
   - Output translation by `s=t` maps `T_102` to `T_90` exactly as arrays
     (verified for t=1,2,4).  So a `Delta_4` protocol (cost `2t`) plus a free
     output shift produces `T_102`, beating the fixed-frame cost.
   - Output reflection of `T_102` at t=1 is mapped by explicit local maps to
     `4 Delta_4` exactly (`T_ref -> 4 Delta_4`), and BFM counts for *every*
     reflected output frame at t=1,2,4 give `g=2t, e=0` (local-Clifford
     GHZ product), with the same party cut spectra and output entropy.
     Hence free reflection also collapses the gap at all tested scales.
   - In fact all frames retain the same party Gram/spectrum (`2^{-2t}` flat)
     and output entropy `2t`; only the frame-dependent normal-form counts and
     tensor rank costs change.

3. **Charged nearest-neighbor wiring model.**  Keep a fixed lab ring of
   `N=3t` cells.  Cost a global output permutation by the total nearest-neighbor
   wire hops `sum_i d_ring(i, source(i))` (and report max distance as latency).
   Values computed exactly:

   | t | translation by s=t hops | reflection (s=0) hops |
   |---:|---:|---:|
   | 1 | 3 | 2 |
   | 2 | 12 | 8 |
   | 4 | 48 | 36 |

   All are `O(t^2)`; reflection is cheaper than block translation here.  For
   t=1, a `Delta_4` + paid translation protocol costs `2 + 3*lambda` if one
   wire hop costs `lambda` in log2-diagonal-bit units, versus direct rank-7
   cost `log2 7 = 2.807`; it wins only for `lambda < (log2 7 - 2)/3 = 0.269...`.
   Using reflection instead gives threshold `(log2 7 - 2)/2 = 0.403...`.
   These thresholds are model-dependent accounting units, not physical energy.
   Also, `s=t` and `s=2t` have the same wire distance `t*N` on the 3-block
   ring, but `s=t` yields `g=2t, e=0` (cost `2t`) while `s=2t` yields
   `g=0, e=t` (fixed-lab triangle, cost ~`omega*t`): wiring distance alone
   does not select a cost-equivalent frame.

### Frame ablation (output shifts/reflections of the t-step Rule 102 map)

All entries below are exact BFM counts; every frame keeps party Schmidt logs
`(2t,2t,2t)` and output entropy `2t`.

| t | shifts s=0..3t-1: g | shifts: e per edge | reflections: g | reflections: e |
|---:|---|---|---|---|
| 1 | `[0,2,0]` | `[1,0,1]` | `[2,2,2]` | `[0,0,0]` |
| 2 | `[0,2,4,2,0,0]` | `[2,1,0,1,2,2]` | all 4 | all 0 |
| 4 | `[0,2,4,6,8,6,4,2,0,0,0,0]` | `[4,3,2,1,0,1,2,3,4,4,4,4]` | all 8 | all 0 |

For shifts `0 <= s <= 2t`, `g = 2*min(s, 2t-s)` and `e = t - g/2`; for
`2t <= s < 3t` (seen at t=4, s=8..11), `g=0, e=t`.  Thus:
- fixed laboratory frame `s=0`: `g=0, e=t` (triangle product; expensive);
- best moving frame `s=t`: `g=2t, e=0` (GHZ product; cost `2t`);
- worst frame `s=0` or `s>2t`: `g=0, e=t` (same expensive class);
- intermediate frames trade GHZ bits for edge pairs while all party cuts and
  output entropy stay identical.
An operational task making a frame choice appropriate: if outputs are tied to
labelled physical ports (fixed frame), the direct local protocol must be used;
if the observer only needs outputs up to an unlabelled ring origin (or is
allowed to relabel output wires for free), choosing the best frame reduces the
diagonal resource to `Delta_{4^t}` (cost `2t`).  A task where output port
labels are physically meaningful (per-site sensors/actuators) requires charging
the wiring; a task with unlabeled ring output up to translation/reflection
legitimately gets the moving frame for free.

## Port-bundling interpretation

Pairing `(x_i, y_i)` at the same cell is itself a particular port bundling.  The
party Gram matrices and all six single-leg cuts look identical across the three
rules; even all 31 unlabeled bipartition spectra are identical for 90 vs 102.
The distinction appears only for labeled 3-leg cuts (fixed frame) or for the
local tensor rank/`g` of the chosen bundling.  If outputs are allowed to be
re-bundled across parties (output translation or reflection), the distinction
becomes a coordinate/frame fact: a global output permutation maps `T_102` to a
tensor locally equivalent to `T_90` (exactly for translation `s=t`; explicitly
at t=1 and via BFM for all tested t for reflection).  Thus "multipartite
dependence beyond every cut" is not invariant under re-bundling ports; it is
invariant only after fixing the party partition and the frame, or after
charging the relabeling as a physical wiring operation.

## Boundary and partition artifacts

- Output-shift identity needs `N=3t` periodic ring (uses `S^{3t}=I`).  Tested
  ring cases with no shift: `N=4,t=1`; `N=6,t=1`; `N=7,t=2`; `N=12,t=2`.
  Open chain also has no shift (`N=3,t=1`; `N=6,t=2`).
- Frobenius t-step linear formulas are for `t=2^k`; do not extrapolate to
  arbitrary t without re-deriving.
- Block partition choice matters: at t=2 (N=6), contiguous aligned blocks
  `[[0,1],[2,3],[4,5]]` give party cut rank 16 flat `1/16`; the non-aligned
  partition `[[0,2],[1,4],[3,5]]` gives rank 4 flat `1/4` for the same tensor.
  The clean `t`-copy product requires each `S^t` orbit to meet each block once.

## Summary-sufficiency counterexample

For t=1 the following summary is **identical** for Rule 90 and Rule 102:

- all three labeled party Gram matrices `2 I_4` and flat spectra `1/4^4`;
- all six single-leg cut spectra (`1/2,1/2`);
- the unlabeled multiset of all 31 ungrouped bipartition spectra;
- uniform-input output entropy (2 bits) and output distribution (uniform on
  the four even-parity outputs).

Yet the two tensors have different local rank costs (`4` vs `7` at t=1) and
different `g` (`2` vs `0`), and they differ on 6 labeled 3-vs-3 cuts.  Thus
neither party cuts, nor single-leg cuts, nor unlabeled cut spectra, nor output
entropy determine local tensor rank or `g`.  A labeled set of ungrouped cuts
does separate them at a fixed frame, but any summary invariant under global
output translations/reflections must declare them equivalent because
`shift_t` or a reflected frame maps one to the other.  The distinction is
therefore genuinely a statement about **port attachment/frame**, not a bare
dependency-graph invariant.

## Smallest witnesses (minimized)

- Party-summary insufficiency: 3 cells, t=1, 8 amplitudes (the calibration
  pair itself); no smaller binary 3-party graph tensor separates.
- Ungrouped labeled-cut mismatch 90 vs 102: 3-vs-3 cut `{x0,y0,x1}`
  (rank 8 vs 4); 1- and 2-leg cuts agree.
- Ungrouped labeled-cut mismatch 170 vs 90/102: 2-leg cut `{x0,y2}`
  (rank 4 vs 1).
- Boundary artifact: 3-site ring N=4,t=1 (or open N=3,t=1) has no output shift.
- Partition artifact: t=2,N=6 non-aligned blocks change party rank 16 -> 4.
- Frame collapse: t=1 output reflection maps T_102 to local `4 Delta_4`
  exactly; output shift s=1 maps T_102 to T_90 exactly.

## Open risks and caveats

- The BFM counts were validated on explicit normal-form support subspaces
  `G^{tensor g} tensor (triangle)^{tensor e}` for several `(g,e)` and reproduce
  the known Rule 90/102/170 values.  The inference "g=2t, e=0 implies
  local-Clifford equivalent to a GHZ product" uses the BFM three-party
  classification theorem; the t=1 reflection case was additionally checked by
  an explicit exact local array map, but t=2,4 reflection/general frame
  statements rely on BFM classification (not re-proved here).
- Rank-7 lower bound and border rank 7 are literature results (Winograd /
  Landsberg); this lane independently checked only the explicit 7-term upper
  bound, local equivalence to `M_2`, and the Alder-Strassen n=2=6 bound.
- The charged wiring numbers use an arbitrary explicit accounting unit
  ("one nearest-neighbor wire hop = one unit"); they demonstrate modeling
  separation, not a physical energy or CA runtime bound.  No price is assigned
  to an arbitrary nonlinear tensor from a picture of wires.
- Asymptotic "2 versus omega" is a comparison of exponents; whether `omega>2`
  is open.  Do not cite log2 7 as omega or as a lower bound on omega.
- This example is extensive only after the tuning `N=3t`, `t=2^k`, three
  contiguous blocks, and periodic ring; it factorizes into bounded-size
  triples.  It is not evidence of generic complexity, a new matrix
  multiplication algorithm, or a CA runtime lower bound.

## Recommended next step

Search for a pair whose gap survives free output translations **and**
reflections and whose tensor does not factor into bounded-size residue triples;
in parallel formalize exactly which summaries are invariant under the allowed
port relabelings.  For the present ring family, the frame ablation above should
be the baseline against which any candidate replacement is tested.
