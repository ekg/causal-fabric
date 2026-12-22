# Lane 3 — tensor geometry and bounds

Owner: lane 3. Scope: exact-algebra verification of the Euclidean negative
control and reported tripod prices, tensor rank/decomposition certificates for
the calibration pair, restriction/lower-bound logic, and a bounded search over
local projections for small nonlinear tensors. All arithmetic in tensor,
normal-form and price checks is exact over `Q` unless explicitly marked
numerically supported. `seed.py` was not modified.

## 0. Status labels used here

- **proved**: exact identity or implication checked by `Fraction` arithmetic,
  exhaustive finite computation, and/or Lean (`proofs/lean/Geometry.lean`).
- **proved (conditional on reported inputs)**: exact algebra given the reported
  tripod values `2` and `8/3`; does not independently establish that such a
  spectral point exists or matches the paper.
- **numerically supported**: midpoint quadrature support-function check with
  tolerance sweep; not a certificate.
- **conjectural / pending source audit**: direct paper comparison of the
  reported tripod construction, value `8/3`, and the report's `omega=9/4`
  wording. No primary report file is present in this worktree; lane 4 owns that
  audit. The code parameterises the triple price and `omega` so an audited
  value can be substituted.

## 1. Negative control: Euclidean price on EPR/GHZ normal forms

Normal form for a tripartite stabilizer state (parties `A,B,C`):

```
s_A = e_AB + e_CA + g
s_B = e_AB + e_BC + g
s_C = e_BC + e_CA + g
```

where `e_ij` counts shared EPR/equality pairs on edge `(i,j)` and `g` counts
shared GHZ triples. Then

```
s_A + s_B - s_C = 2 e_AB + g,   (and cyclic permutations)
```

In a Euclidean chart with party distances `d_AB,d_BC,d_CA`, a shared pair bit
costs `d_ij` and a shared GHZ bit costs the normalized mean width of the convex
hull of the three party points, which in the plane is half its perimeter:

```
(d_AB + d_BC + d_CA) / 2 = (sum of pairwise distances) / 2.
```

### Exact identity (`proved`)

```
sum_{i<j} e_ij d_ij + g (d_AB + d_BC + d_CA)/2
  = sum_{i<j} d_ij (s_i + s_j - s_k)/2.
```

Checked exactly for all `e,g in {0,1,2,3}` and rational distance triples
`(2,2,2)`, `(3,4,5)`, `(2,3,5)`, `(1/2,3/5,7/10)` in
`normal_forms.check_euclidean_identity`, and symbolically over `Rat` in
`proofs/lean/Geometry.lean::euclidean_price_rat` (with an integer-scaled
`Int` version `euclidean_price_scaled`).

### Why it cannot distinguish the calibration pair (`proved`)

The identity shows the Euclidean price is a function only of
`(s_A,s_B,s_C)` and the distances: it has no independent dependence on the
split between `e` and `g`. The null direction preserving all `s_i` is

```
(e_AB,e_BC,e_CA; g) -> (e_AB+u, e_BC+u, e_CA+u; g-2u).
```

For `u=1`, `(0,0,0;2)` (Rule 90: two GHZ bits) maps to `(1,1,1;0)` (Rules
102/170: triangle of three EPR pairs). Both have `s_A=s_B=s_C=2` and Euclidean
price `d_AB+d_BC+d_CA` for every distance triple; at `t` copies both have
`s=(2t,2t,2t)` and Euclidean price `t(d_AB+d_BC+d_CA)`. This holds for any
Euclidean coordinates, including non-equilateral and collinear examples, and is
checked in `test_calibration_pair_euclidean_prices_equal_any_geometry` and
Lean's `calibration_euclidean_equal_rat/int`. More generally any two normal
forms differing by this null direction have identical Euclidean price for all
distance triples, even though the reported tripod price changes by `2u/3`.

### Products of arbitrary shared labels and the cut integral

The same algebra holds for a product of arbitrary pair/triple shared labels of
local dimensions `d_l`: put rational weights `w_l = log2 d_l` in place of
integer `e,g`. Since both the price and the `s_i` are linear in the weights,
the identity extends by linearity from rational weights to real `log2 d_l`.
`normal_forms.generalized_shared_label_weights` and
`test_generalized_shared_labels_rational_weights` check this exactly for
rational weights; Lean's `euclidean_price_rat` also quantifies over rational
`e,g`.

The geometric input is the normalized-mean-width formula. For a finite point set
in the plane,

```
w(P) = (1/2) \int_0^\pi (max_i p_i.u(theta) - min_i p_i.u(theta)) dtheta
     = half the perimeter of conv(P)   (Cauchy mean-width formula).
```

For two points this is the distance; for three points it is
`(d_AB+d_BC+d_CA)/2`. `geometry_measure.py` checks this by midpoint quadrature
for a segment, a 3-4-5 triangle, a collinear triple, and an equilateral triangle
of side 2; errors decrease by ~4x on doubling `n` and are `<1e-4` at `n=4000`
(**numerically supported**, tolerance-swept; not a certificate). The exact
algebraic consequences above do not depend on the quadrature.

### Where this proof stops for general tensors

- It uses the EPR/GHZ normal-form decomposition and the two facts that pair
  labels cost distances and triple labels cost the normalized mean width of
  the three-point hull; a general tripartite tensor is not a product of such
  diagonal labels.
- Local entropies `s_i` (flattening ranks) do not determine a general tensor's
  Euclidean price. For example the GHZ state and the W state both have local
  flattening ranks `(2,2,2)`, hence the same `s=(1,1,1)`, yet W is not locally
  equivalent to GHZ (tensor rank 3 vs 2) and is not a product of pair/triple
  diagonal labels. The formula for normal forms cannot be applied to W from
  local ranks alone.
- For four or more parties, the normalized mean width of a convex hull in
  dimension >=2 is not determined by pairwise distances or local entropies
  alone; the three-party half-perimeter simplification is special.
- A price functional is additive under tensor products and monotone under
  restriction, not additive under sums/superpositions. A wire picture or support
  graph of a nonlinear tensor does not specify its value; see §5.

## 2. Reported unit-arm tripod functional

Reported inputs from the brief/report (direct source audit pending in lane 4):

- pair shared bit price on the unit-arm tripod: `2` (distance through two unit
  arms);
- triple/GHZ shared bit price: `8/3`;
- comparison Euclidean leaf triangle of side 2 has half perimeter `3` (not
  `8/3`). Thus the tripod functional cannot be the Euclidean normalized mean
  width of the three leaves alone; it needs extra structure (the branch point
  of the unit-arm tripod/tree, or a different norm/measure on it). Pairwise
  leaf distances alone do not select it.

### Exact relation (`proved` conditional on reported prices 2 and 8/3)

```
P_tripod(T) = 2 (e_AB+e_BC+e_CA) + (8/3) g
            = s_A + s_B + s_C - g/3
```

Because `s_A+s_B+s_C = 2(sum e) + 3g`, the relation is exact rational algebra.
More generally for any pair price `p` and triple price `c`,

```
p (sum e) + c g = (p/2)(s_A+s_B+s_C) + (c - 3p/2) g.
```

Checked exhaustively in `tripod.check_tripod_s_relation` and Lean
`tripod_relation_rat`, `tripod_relation_scaled` (integer-scaled by 3),
`price_s_relation_rat`. For `p=2,c=3` (Euclidean half-perimeter on equilateral
unit-arm leaves) the `g` coefficient cancels and `P=s_A+s_B+s_C`; for `c=8/3`
it becomes `P=s_sum-g/3`, which is why the tripod price distinguishes counts
with the same local entropies.

### 6t vs 16t/3 and normalized shared-bit bounds (`proved` conditional)

At scale `t` (Rule 90: `e=(0,0,0),g=2t`; Rule 102/170: `e=(t,t,t),g=0`):

| quantity | Rule 90 | Rule 102/170 |
|---|---:|---:|
| tripod price | `16t/3` | `6t` |
| Euclidean unit-arm price | `6t` | `6t` |
| Euclidean normalized by 3 | `2t` | `2t` |
| tripod normalized by `8/3` (`log2` shared-bit lower bound) | `2t` | `9t/4` |

Raw gap `6t - 16t/3 = 2t/3`; normalized gap `9t/4 - 2t = t/4`.
`predictions(t)` checks all of these for `t=1..8`; Lean proves
`rule90_tripod_price_rat`, `rule102_tripod_price_rat`,
`rule90_normalized_bound_rat`, `rule102_normalized_bound_rat`,
`normalized_tripod_gap_rat`.

### Normalization / rounding (`proved`)

If a tensor `U` is a restriction of a shared diagonal tensor with `d` values
(`diag_d = sum_{j<d}|j,j,j>`), monotonicity gives `P(U) <= P(diag_d)`. Under the
reported normalization `P(diag_2)=8/3` and additivity,
`P(diag_{2^k})=(8/3)k` exactly and for general `d` monotonicity between powers
gives `(8/3) floor(log2 d) <= P(diag_d) <= (8/3) ceil(log2 d)`. Hence
`log2 d >= (3/8) P(U)` in the many-copy limit; at finite `t`:

- `min_shared_bits_power_of_two(9t/4)=ceil(9t/4)` global GHZ bits;
- `min_diagonal_values(9t/4) = ceil(2^{9t/4})` computed exactly via integer
  comparison `d^4 >= 2^{9t}`;
- for `t=1`: `9/4` bits, power-of-two bits `k=3` (`d=8`), general diagonal
  values `d=5`; exact rank is `7` (so the tripod bound is weaker than exact
  rank at `t=1` but compatible: `5 <= 7 <= 8`);
- Rule 90 is exactly `diag_{4^t}` (up to local invertible maps and nonzero
  scalar), so its exact shared-bit cost is `2t`, achieving its own normalized
  tripod bound.

### `omega` parameterization and lower-bound vs protocol (`proved conditional`)

Rule 102 at `t` copies is `<2^t,2^t,2^t>` (locally), whose exact diagonal
generation cost is `log2 R(<2^t,2^t,2^t>)`; its asymptotic rate per triple is
`omega = log2 R_asy(<2,2,2>)`. The comparison is **`2` (Rule 90) versus
`omega` (Rule 102) per triple**. Conditional on the tripod functional being a
valid monotone additive price with the reported values, the normalized
lower bound for Rule 102 is `9/4` per triple, i.e. gives the lower bound
`omega >= 9/4`. This is **not** an upper bound, **not** an algorithm, and **not**
a matching protocol; it is an obstruction/lower-bound certificate only. In
particular a claim that the exponent *equals* nine fourths needs a matching
algorithm with rank growth `2^{(9/4+o(1))t}`, which the price functional does
not supply. Keep `omega` symbolic:
`omega = log2 R_asy(<2,2,2>)`, trivial lower bound `>=2`, conditional tripod
lower bound `>=9/4`; establish/audit the report's exact statement in lane 4.
At `t=1` exact rank is `7` (`log2 7 ~ 2.807`), which gives an upper bound on
`omega` via `R_asy <= R`, not a lower bound; asymptotic rank can be strictly
smaller than exact/border rank.

### What new operational conclusion does the tripod price add beyond `g`?

On tripartite stabilizer states, the price is exactly
`s_A+s_B+s_C - g/3`, a function of existing counts. Once `g` is computed from
the stabilizer normal form, the tripod price value adds no new independent
predictor and should not be benchmarked as one. Its operational content is:
(1) a quantitative monotone lower bound on global shared-bit resources (9t/4
vs exact 2t for Rule 90); (2) an obstruction to conversion from lower-priced to
higher-priced tensors (at t=1 tripod price blocks Rule 90 -> Rule 102 because
`16/3 < 6`, whereas Euclidean ties at `6`); (3) if valid for general tensors,
a candidate mechanism for an asymptotic lower bound `omega >= 9/4`. It gives
no protocol and no price for arbitrary nonlinear tensors from a wire picture.

## 3. Exact tensors, cuts and rank hierarchy

### Exact local normal forms (`proved`; t=1,2 checked by array equality)

- Rule 102 -> Rule 170 by local permutation `(x,y)->(x,z=y XOR x)` at every
  cell (`det=-1`); Rule 170 is `<2,2,2>` with party bases `(x_i,x_{i+1})`.
- Rule 90 at `t=1`: local permutation plus unnormalized Hadamard on each `x`
  and diagonal sign `(-1)^{b z}` at party A maps the unnormalized tensor to
  `4 * diag_4 = 4 * GHZ^{\otimes 2}` exactly. At `t=2`, the lift maps it to
  `16 * diag_{16}`; per-cell map determinant `4` (invertible). General formula:
  each residue class mod `t` contributes one independent copy, giving
  `4^t diag_{4^t}` (`2t` GHZ bits).
- Rule 102 at `t=2` maps to `<2,2,2> \otimes <2,2,2>` exactly; general `t`
  gives `t` copies per residue class, i.e. `<2^t,2^t,2^t>`.
- Party cuts: for `t=1,2,3` both rules have all three cuts of rank `4^t`
  (`log2 rank = 2t`) and a scalar Gram matrix `2^t I`; normalized squared
  spectra are flat with value `4^{-t}` each, summing to 1. Checked exactly in
  `test_party_cut_spectra_flat_and_ranks_equal_4t` and
  `test_party_cut_ranks_t3_fast`. General `t` follows from tensor-product
  multiplicativity; direct exact checks were done through `t=3`.

### Exact/border/asymptotic rank at t=1 (`independently reproduced`; external lower bounds pending lane 4 citation check)

- Rule 90 at `t=1` is locally equivalent (up to scalar) to `diag_4`: explicit
  4-term product decomposition verified; flattening rank is 4, so exact rank
  = border rank = asymptotic rank = 4.
- Rule 102 at `t=1` is `<2,2,2>`: explicit 7-term Strassen decomposition
  verified exactly (reconstructs the 64-entry tensor in `ranks.strassen_rank7_terms`).
  Flattening rank is 4 (lower bound 4). Established 2x2 results give exact
  rank 7 and border rank 7 (Strassen/Winograd and the border-rank-7 result;
  lane 4 should pin exact citations/assumptions). Asymptotic rank is
  `2^omega` by definition of the matrix multiplication exponent
  `omega = log2 R_asy(<2,2,2>)`; `R_asy <= R` and `R_asy` can be strictly
  smaller than border/exact rank (known algorithms give `omega < log2 7`, so
  `2^omega < 7`; at t=1 exact=border=7 but asymptotic <7). Exact, border and
  asymptotic rank are therefore not interchangeable.
- At `t>=2`, `<2^t,2^t,2^t>` exact rank is open in general. Bounds recorded
  (corrected in round 2; the round-1 draft mistakenly used `2*4^t - 2^t`):
  upper `7^t`; cited Alder-Strassen lower `2*4^t - 1` (`t=2: 31<=R<=49`;
  `t=4: 511<=R<=2401`); asymptotic rank `2^{omega t}`. Rule 90 remains
  exact=border=asymptotic=`4^t`. Alder-Strassen for the multiplication tensor
  of `M_n(C)` is `2 n^2 - 1` (dim `n^2`, one maximal two-sided ideal), not
  `2 n^2 - n`; `2 n^2 - n` is the border-rank bound of Landsberg-Ottaviani.
  Alder-Strassen is a cited standard bound, not locally re-proved; central
  claims only need exact ranks 4 and 7 at `t=1`.

## 4. Restrictions, protocols, obstacles (audit of logic)

Convention: `U = (A x B x C) T` is a tensor restriction (local linear maps,
possibly non-invertible); calibration free operations are invertible local
linear maps, a subset. A monotone price satisfies `T -> U => P(T) >= P(U)`.
A price inequality is a **necessary-condition/obstruction**, never a protocol;
a protocol/upper bound requires an explicit local construction.

Exact restrictions verified by array equality (`restrictions.py`):

| restriction | local construction | prices (Euclidean / tripod) | role |
|---|---|---|---|
| `EPR_AB x EPR_AC -> GHZ` | projection `(x,y)->x` if `x=y` at A | resource `4` / `4`; target `3` / `8/3` | protocol from two pair bits to GHZ; consistent |
| three unit star edges `A-O,B-O,C-O -> GHZ` | project center `|a,b,c> -> |a>` if `a=b=c` | resource `3` / `3`; target `3` / `8/3` | branch-point construction; Euclidean tie, tripod strict |
| `GHZ -> EPR_AB` | map C to fixed state | resource `3` / `8/3`; target `2` / `2` | protocol dropping a party; consistent |
| `diag_7 -> <2,2,2>` | local maps from Strassen rank-7 terms | rank protocol `log2 7` | explicit shared-label upper bound at t=1 |
| `Rule90 -> 4^t diag_{4^t}` | per-cell perm+H+sign (invertible) | scalar nonzero; local equivalence | exact normal form, not a resource protocol |
| `Rule102 -> <2,2,2>^{\otimes t}` | per-cell permutation (invertible) | local equivalence | exact normal form |

Price monotonicity on all listed protocols is checked in
`price_monotonicity_checks()` (all `True`).

Obstructions / no-go:

- At `t=1` both calibration tensors have full local flattening rank 4 in
  local dimension 4. Any local map to a target of full local rank must be
  invertible at each party, hence preserves exact tensor rank. Exact ranks
  4 vs 7 rule out restrictions in both directions (and local invertible
  equivalence), independently of prices. This uses the established rank-7
  lower bound; exact local ranks/decompositions are verified locally.
- Tripod price direction: `P_tripod(Rule90)=16t/3 < 6t=P_tripod(Rule102)`, so a
  monotone tripod price would obstruct `Rule90 -> Rule102`. Euclidean price is
  equal (`6t = 6t`), so Euclidean geometry gives no obstruction. Conversely
  `P_tripod(102) >= P_tripod(90)` does not obstruct `Rule102 -> Rule90`; rank
  still obstructs it at `t=1` (and full-local-rank/dimension for scaled
  tensors plus rank lower bounds). Note price inequality is not sufficient for
  a restriction; e.g., `P_tripod` also satisfies `P(102) >= P(GHZ^2)` even
  though rank/dimension obstructs a triangle -> two-GHZ restriction at t=1.
- Allowed-operation separation: these are static tensor conversions under
  local linear maps (invertible for calibration equivalence), not
  nearest-neighbor causal realizations, not observer access, and not classical
  probability profiles. Prices here are obstructions, not physical energy or
  protocols.

## 5. Nonlinear tensors: bounded local-projection search

`projections.py` builds exact unnormalized N=3 ring graph tensors for named
nonlinear rules 30, 45, 105, 110 and controls 90, 102, 150, 170, 204, 0. For
each single copy it exhaustively checks all `15^3 = 3375` coordinate
projections (nonempty subsets of the 4 local basis states per party) for exact
matches to known resources: GHZ (2-term diagonal), EPR pairs, W (3-term
locally-W pattern), and `diag_4` (4 diagonal terms / two GHZ bits). It also
tests block restrictions across two copies: if a single-copy GHZ witness has
local maps `P`, then `P x P` maps `T x T` to `GHZ x GHZ = diag_4` exactly.

Results (exact arrays; `run_checks.py` prints full JSON):

| rule | support | flattening ranks | single-copy resources found | two-copy block |
|---:|---:|---|---|---|
| 30 | 8 | [4,4,4] | GHZ, EPRs, W | `diag_4`, verified |
| 45 | 8 | [4,4,4] | GHZ, EPRs, W | `diag_4`, verified |
| 105 | 8 | [4,4,4] | GHZ, EPRs (no W) | `diag_4`, verified |
| 110 | 8 | [4,4,4] | GHZ, EPRs, W, raw 2-axis sum | `diag_4`, verified |
| 90,102,150,170 | 8 | [4,4,4] | GHZ, EPRs | `diag_4`, verified |
| 0, 204 | 8 | [1,1,1] | only raw 2-axis product sums | none; rank-1 product tensor |

For every found GHZ witness, `test_nonlinear_projection_search_table` applies
the coordinate projection maps and checks equality with the canonical GHZ
array. For the found rules, the two-copy block witness certifies a conditional
lower bound `P_tripod(T x T) >= 16/3` (Euclidean `>=6`), i.e. per-copy rate
`8/3` (same as the single-copy GHZ witness); no single-copy `diag_4` witness
was found. Rules 0 and 204 have all flattening ranks 1, hence are product
tensors of rank 1; tensor powers stay rank 1 and cannot restrict to
GHZ/EPR/W/diag_4 (all rank >= 2), so that no-go is not just a failed search.

Scope warning (`proved` only for the finite search; nothing more):
- Only coordinate projections onto basis subsets were examined; linear
  combinations, arbitrary local maps, block restrictions other than the
  product `P x P`, and copies >2 were not exhaustively searched for nonlinear
  rules. A failed search does **not** prove that no local restriction exists,
  does not bound `P(T)` from above, and does not give a protocol.
- A successful restriction gives a lower bound `P(T) >= P(U)` only if a valid
  monotone price `P` is defined on the nonlinear tensor `T`; our exact witness
  checks do not establish existence/validity of the tripod functional on
  general tensors. No price is assigned to an arbitrary nonlinear tensor from
  its wire picture.
- The single-copy searches for rule 105 finding no W is a finite-search
  statement (`test_nonlinear_search_failed_witness_scope`), not a theorem of
  non-restriction.

## 6. Reproduction

From repository root:

```bash
python3 -m pytest -q tests/test_geometry.py
cd proofs/lean && lake build
python3 -m experiments.geometry.run_checks >/tmp/geometry_checks.json
```

Observed locally:
- `python3 -m pytest -q tests/test_geometry.py`: 25 passed.
- `cd proofs/lean && lake build`: build completed successfully (Lean 4.37.1,
  no Mathlib; `Geometry.lean` type-checks with `lean Geometry.lean` too).
- `run_checks.py`: deterministic exact JSON summary (no failures).

## 7. Open risks/questions

1. **Source audit of reported values**: pair price `2`, triple price `8/3`, the
   exact definition/normalization of the unit-arm tripod functional, and the
   report's `omega = 9/4` statement are taken from the brief; no primary paper
   is in this worktree. Lane 4 must confirm whether the report claims a lower
   bound `omega >= 9/4` or equality; our exact checks only justify conditional
   algebra and the conditional lower bound.
2. **Validity of the tripod functional on general tensors**: not verified
   here; if it only exists for normal forms, the nonlinear lower-bound
   interpretation is unavailable.
3. **External rank citations**: exact rank 7 and border rank 7 for `<2,2,2>`
   and Alder-Strassen bounds for powers are cited established results, not
   reproved in Lean. Local exact checks cover explicit decompositions and
   flattening ranks; source lane should pin theorem numbers/hypotheses.
4. **Lean scope**: `proofs/lean/Geometry.lean` formalizes only the exact
   algebraic identities and calibration price predictions; it does not
   formalize spectral-point existence, tensor rank lower bounds, or search
   completeness.
5. **Numerical support check**: mean-width quadrature is tolerance-swept but
   not a certificate; the main identities are independently exact.
6. **No independent predictor**: on stabilizer triples the tripod price is a
   function of `s_sum` and `g`; benchmarking it as an independent predictor
   would violate the brief's stop rule. Non-stabilizer extension remains open.
