# Lane 7 — Observing and controlling a region (Experiment C)

All claims below carry one of the repository status labels:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  The lane-local ledger is `claims.tsv` in this
directory.  Everything is exact GF(2) / integer / finite enumeration except
Shannon entropies of exact finite class-size counts (clearly marked).

## Conventions used

- State is a column `x in GF(2)^n`; matrix `A` is listed by rows, row `i` is
  `e_i^T A`, so `(A x)_i = parity(row_i & x)`.  Row vectors multiply on the
  right by `A`: `c A` XORs rows selected by `c`.  Vectors are Python ints,
  bit `i` = coordinate `i`.
- Linear dynamics: `x_{t+1} = A x_t + B u_t` over GF(2).  Sensor library `C`
  has rows `c_i`.  Observability rows are `C A^j`, `j = 0..T` inclusive.
  Reachability columns are `A^j B`, `j = 0..T` inclusive.  All reported linear
  tables use `T = n - 1` unless stated otherwise.
- **Individual observation** cost: one `(location, time)` row, cost 1 each.
  **Grouped location** cost: one sensor/actuator location trace over the whole
  window, charged once (cost 1 per location).
- Elementary CA rule: `f_r(l,c,h) = (r >> (4l + 2c + h)) & 1`, ring indexing,
  synchronous update.  The GF(2)-linear elementary rules are exactly
  `{0, 60, 90, 102, 150, 170, 204, 240}`.
- Nonlinear control/intervention model: `x_{t+1} = F(x_t) XOR u_t`, matching
  `x' = A x + B u` over GF(2) with `B = I` and `u_t` an additive mask.  At each
  time `t` sensors observe `x_t` (times `0..T` inclusive); after observing
  `x_t` the controller may choose `u_t` (causal order observe-then-act).
  Cost of an intervention sequence is `sum_t popcount(u_t)` = number of
  single-cell additive interventions.  An intervention is never applied after
  the deadline update.  Passive = all `u_t = 0`.  Open-loop = `u_t` fixed in
  advance.  Adaptive = `u_t` depends on observations `y_0..y_t`.
- Tensor cut profiles: support subspace `C_F = {(x, F x)} subset GF(2)^{2n}`
  with qubit ordering `x_i = i`, `y_i = n+i`; party blocks group `(x_i, y_i)`.
  Flattenings are certified exactly by the integer Gram matrix
  `G = M M^T`: rank over Q, and flatness by `G^2 = c G`,
  `c = trace(G)/rank`, `trace(G) = 2^n`.  Normalized squared singular values
  are `c / 2^n = 1/rank` repeated `rank` times when flat.  No numerical SVD or
  tolerance is used.  For linear graph tensors the same data are computed by
  the subspace projection formula and agree with the general Gram certificate.
- Tripartite `g` and `e` are a local reimplementation of the brief's binary
  stabilizer-space formula (`g = dim L - dim(L_hatA + L_hatB + L_hatC)`,
  `e_AB = (s_A + s_B - s_C - g)/2`) for comparison only; lane 2 owns the
  normal-form audit.  `g` is defined for stabilizer/linear graph tensors only;
  nonlinear graph tensors are not stabilizer states, so no `g` is assigned.

## Files, reproduction, resource log

Files in this lane:

- `gf2.py` — packed GF(2) linear algebra, exact rational rank helper imported
  from `cut_profiles.py`, transpose.
- `linear.py` — CA matrices, observability rows, reachability columns, trace
  subspaces, individual/grouped cover, exact exhaustive cover, greedy baselines,
  explicit witnesses, open-loop forcing criterion.
- `invariants.py` — linear graph-tensor party cut profiles (exact Gram
  certificate) and tripartite `g,e`.
- `cut_profiles.py` — general (nonlinear) graph-tensor exact cut profiles by
  integer Gram matrix / rational rank; flatness certificate.
- `nonlinear.py` — finite-state passive classes, exact grouped sensor search,
  greedy entropy/class/pair baselines, open-loop and adaptive probing,
  open-loop and adaptive forcing with policy reconstruction/verification.
- `subspace_minimality.py` — exhaustive small subspace-triple scans for greedy
  minimality.
- `run_experiments.py` — reproducible full run (writes JSON summary).
- `results.json` — generated machine-readable summary (80 KB).
- `notes.md`, `claims.tsv` — this note and lane claim ledger.

Commands run from repository root:

```bash
python3 -m pytest -q tests/test_observability.py                 # ~1.1 s
python3 -m experiments.observability.run_experiments \
    --json experiments/observability/results.json                # ~3 s
python3 -m experiments.observability.run_experiments --strict-n5 # adds ~16 s
```

Resource log: CPU-only, Python 3.12 standard library, no external
dependencies; full run ~3 s wall / ~80 KB JSON; test suite ~1.0 s wall.
Random scan seed is deterministic: `20241218`.  `results.json` SHA-256:
`2197f44ed069d9cefe9107410669221be590ab688d2e663a950d6adeddd77ef9` (generated
with the command above).

## 1. Linear observability, reachability, grouped placement, and control

### 1.1 Individual observations are a matroid; grouped traces are not

**Proved.** Individual observations are vectors `c_i A^j in GF(2)^n`; their
rank function is a vector-matroid rank, so the greedy basis algorithm is exact
and the minimum number of individual observations spanning the observable
subspace is its GF(2) rank.  For uniform independent input bits this rank is
also the joint output entropy in bits (`test_linear_output_entropy_equals_observability_rank`
checks class count `2^rank` and entropy `= rank` for all linear rules and
sensor subsets at `n=3,T=2`).

Grouped traces assign each location a subspace `V_i = span{c_i A^j}`; the
grouped rank function `r(S) = dim(sum_{i in S} V_i)` is monotone submodular
(verified by `check_grouped_submodularity`), but a single location can carry
rank greater than 1 and minimum grouped cover is a set/subspace cover, not a
matroid basis.  Explicit non-matroid witness (`exchange_failure_witness`):
`A = [0, 2]`, `C = [3, 1, 2]`, `T = 1`, traces `span(e0+e1)`, `span(e0)`,
`span(e1)`, singleton ranks `[2,1,1]`; all-sets augmentation fails while
submodularity holds.

### 1.2 Exact grouped instances and greedy failures

**Proved by explicit witnesses; exhaustive small minimality computed.**

- `greedy_witness_dim4` (tie-sensitive, `n=4`, 3 locations, `T=1`):
  `A` rows `[0, 1, 4, 4]`, `C` rows `[5, 2, 8]` (`e0+e2`, `e1`, `e3`).
  Trace subspaces have dims `[2,2,2]`, `observable_dim=4`.
  Exact exhaustive cover cost **2**, unique optimum `{1,2}`; greedy
  (max marginal rank, smallest index tie-break) picks `[0,1,2]`, cost **3**.
  Individual observations cost **4**.
- `greedy_witness_dim6_strict` (`n=6`, 3 locations, `T=3`):
  `A` rows `[3, 2, 1, 16, 24, 8]`, `C` rows `[9, 4, 32]` (`e0+e3`, `e2`, `e5`).
  Trace subspaces have dims `[4,3,3]` and are `span(e0,e1,e3,e4)`,
  `span(e0,e1,e2)`, `span(e3,e4,e5)`.  Exact cost **2** (`{1,2}`);
  greedy cost **3** (`[0,1,2]`).  Because trace 0 has unique strictly largest
  rank and adding either other trace to trace 0 leaves rank 5 < 6, greedy
  fails under **every** tie-breaking rule.  Individual observations cost **6**.
- Exhaustive ordered triples of abstract subspaces of GF(2)^n:
  - `n=3`: 16 subspaces, 4096 triples, **0** greedy failures.
  - `n=4`: 67 subspaces, 300763 triples, **5040** greedy failures, **0**
    strict-first-pick failures (all tie-sensitive).
  - `n=5` strict-first-pick scan (`--strict-n5`): 374 subspaces, 9,343,959
    strict-pattern triples, **0** failures.  Thus dimension 6 is the smallest
    dimension of the strict witness above within arbitrary trace subspaces
    (trace-subspace cyclic realizability was explicitly constructed too).
- Random linear systems (`seed=20241218`; `n in {4,5,6,7}`,
  `m in {3,4,5,6}`, 100 trials each, random `A,C`, `T in {1,2,3}`):
  75 / 1600 instances had greedy grouped cost strictly above exact grouped
  cost; exact grouped cost was strictly below individual observation cost in
  1600 / 1600 instances.  **Numerically supported** for this random model.

### 1.3 Linear CA table with `C=I`, `T=n-1`

All 8 linear rules are fully observable from `C=I`; individual observations
always cost `n`; exact grouped cost and trace dimensions differ:

`n=3` (`T=2`; `cut` = tripartite party flattening log2 ranks, all flat;
`rankA` = rank of output map):

| rule | trace dims | indiv | exact grouped | greedy | rankA | g (N=3,t=1) | cut |
|---:|---|---:|---:|---:|---:|---:|---|
| 0 | [1,1,1] | 3 | 3 | 3 | 0 | 0 | [0,0,0] |
| 60 | [3,3,3] | 3 | 1 | 1 | 2 | 0 | [2,2,2] |
| 90 | [2,2,2] | 3 | 2 | 2 | 2 | 2 | [2,2,2] |
| 102 | [3,3,3] | 3 | 1 | 1 | 2 | 0 | [2,2,2] |
| 150 | [2,2,2] | 3 | 2 | 2 | 1 | 2 | [2,2,2] |
| 170 | [3,3,3] | 3 | 1 | 1 | 3 | 0 | [2,2,2] |
| 204 | [1,1,1] | 3 | 3 | 3 | 3 | 0 | [0,0,0] |
| 240 | [3,3,3] | 3 | 1 | 1 | 3 | 0 | [2,2,2] |

For `n=4,5,6` with `T=n-1`: exact grouped costs are 1 for
`{60,102,170,240}`, 2 for `{90,150}`, and `n` for `{0,204}`; individual cost
is always `n`.  Trace dimensions: rules 60/102/170/240 have `[n,...,n]`;
rules 90/150 have dims `[2,2,2,2]` (n=4), `[3,...,3]` (n=5,6); rules 0/204
have `[1,...,1]`.  Output-map rank varies independently (e.g. `n=3` rule 150
rankA=1 yet grouped cost 2; rule 240 rankA=3 grouped cost 1).

### 1.4 Reachability columns, actuator grouping, and forcing criterion

**Proved.** Reachability columns `A^j B` transpose to observability rows
`(A^T)^j B` (since `(A^j b)^T = b^T (A^T)^j`), so grouped actuator cover is
the same problem with `A` transposed.  Verified for all linear rules `n=3,4`:
reachability trace subspaces and exact/greedy grouped cover costs equal
observability of the transposed rule.  On the elementary CA ring the transpose
pairing is `60 <-> 102`, `170 <-> 240`, while `0,90,150,204` are self-dual.
With `B=I`, the reachability grouped-cover cost pattern matches the
observability table above (e.g. `n=4`: 1 for `{60,102,170,240}`, 2 for
`{90,150}`, 4 for `{0,204}`).

Open-loop forcing criterion for hidden `x_0` in `base + span(U)`:
`x_T = A^T x_0 + sum_{t=0}^{T-1} A^{T-1-t} B u_t`.  Output
`c^T x_T = desired` for all uncertainty is possible open-loop iff
`c^T A^T` vanishes on every uncertainty direction and either the base output
already matches (`0` interventions), or some control column has nonzero
`c^T A^j b_i` (`1` intervention), or `desired` is the fixed output value.
For `B=I` this was checked against brute-force enumeration of all control
sequences for all 8 linear rules, target cells `{0,1}`, desired `{0,1}`,
`n=3,T=2`: possible/cost match exactly.  Examples: Rule 0 (`A=0`) can force
cell 0 to 0 with cost 0 and to 1 with cost 1; Rules 60,90,102,150,170,204,240
cannot force cell 0 open-loop from all 8 hidden states because `c A^2 != 0`.

## 2. Nonlinear passive observation, active probing, and control

### 2.1 Passive indistinguishability classes and exact sensor counts

Exact passive classes are fibers of sensor traces on cells at times `0..T`.
For all 256 elementary rules at `n=3,T=2`: exact minimum passive grouped sensor
count distribution is `{1: 14, 2: 100, 3: 142}`; at `n=4,T=2` it is
`{2: 52, 3: 42, 4: 162}`.  (Zero sensors is never identifying; observing all
`n` cells at time 0 always identifies.)

**Refuted / negative result on greedy failures in this family:** greedy sensor
selection by largest entropy, by class-count increase, and by unresolved-pair
reduction all matched the exact minimum sensor count for every one of the
256 rules at `n=3,T=2` and `n=4,T=2` (0 suboptimal instances out of 512
rule/case scans).  This does not contradict the linear arbitrary-library
witnesses above: for CA cell-location traces the small scans showed no greedy
failure; arbitrary sensor libraries do exhibit greedy failures.

**Proved counting bound for individual observations:** with `k` individual
cell-time bits there are at most `2^k` signatures, so identifying `2^n` states
needs `k >= n`.  Observing all `n` cells at time 0 attains `n` for every
deterministic rule.  Verified on representative rules for `n=3,4`; individual
minimum is therefore always exactly `n`, independent of dynamics.

### 2.2 Active probing identifies hidden state with fewer sensors (Rule 29 / 71)

**Proved by exact finite witness + explicit open-loop policy.**

Rule 29 is nonlinear and bijective on the 3-cell ring (transition table
`[7,3,6,1,5,4,2,0]`).  Passive observation with `T=2`:

- Exact minimum grouped sensors = **3** (only all cells `[0,1,2]` work); any
  2-cell sensor set leaves 7 classes (one unresolved pair).
- Single sensor at cell 0 (mask 1) gives 4 classes, entropy 2 bits:
  `[[0,4],[1,3],[2,6],[5,7]]`.
- With **1 sensor (cell 0) plus 1 open-loop intervention** `u = [1, 0]`
  (flip cell 0 at `t=0`, then no action), all 8 initial states have distinct
  sensor traces (8 classes; 3-bit injective trace).  Thus sensor+intervention
  total = 2, strictly below the 3 passive sensors.  Explicit signatures
  (`x: passive -> active`):
  `0: (0,1,0)->(0,0,0)`, `1: (1,1,1)->(1,0,0)`, `2: (0,0,0)->(0,1,0)`,
  `3: (1,1,1)->(1,0,1)`, `4: (0,1,0)->(0,0,1)`, `5: (1,0,1)->(1,1,0)`,
  `6: (0,0,0)->(0,1,1)`, `7: (1,0,1)->(1,1,1)`.
  States 1 and 3 collide passively at `(1,1,1)` but separate actively.
- No sensors => probing cannot identify (empty signature); individual
  observations still cost 3.

Across all 256 rules at `n=3,T=2`, active total
`sensors + interventions < passive min sensors` occurred only for Rules 29
and 71, with single sensor at any cell (masks 1,2,4), 1 intervention, total 2
vs 3 passive (6 configurations).  Adaptive identification never strictly
improved on open-loop identification in these scans (0 cases).  **Proved for
linear rules:** additive control `u_t` only adds a known offset to linear
observations, so active probing cannot change identifiability; verified for
all 8 linear rules and all sensor masks `n=3,T=2` (0 interventions iff passive
identifies, impossible otherwise).

### 2.3 Forcing one output at a deadline: feedback vs open-loop

Task: from all 8 hidden initial states, force cell 0 at deadline `T=2` to 1
(model `x_{t+1}=F(x_t) XOR u_t`).

**Proved by exhaustive control enumeration / exact minimax policy DP and
verified policies:**

- Across all 256 rules at `n=3,T=2`, open-loop possible costs:
  `{0: 10, 1: 30, 2: 26, 3: 6}` rules; **184** rules cannot be forced
  open-loop at all.  With full sensors, adaptive forcing is possible for all
  256 rules with costs `{0: 10, 1: 246}` (at the last step a known state can
  always be repaired with at most one target-cell flip).  Adaptive cost is
  strictly below open-loop cost in 32 rules where both are possible.
- **Rule 9**: open-loop minimum **3** interventions, explicit sequence
  `u = [5, 1]` (verified to force cell 0 = 1 from every state).  With full
  sensors, adaptive minimum **1** intervention: use `u0=0`; at `t=1` observe
  the full state `x_1`, compute `F(x_1)`; flip cell 0 (`u1=1`) iff
  `F(x_1)_0 = 0`.  Policy tree verified by simulation over all 8 states,
  max interventions on any path = 1.  Adaptive cost by sensor mask:
  `{0:3, 1:2, 2:2, 3:2, 4:2, 5:2, 6:2, 7:1}`.
- **Rule 30** (nonlinear): **no open-loop sequence** of any cost forces
  cell 0 = 1 from all 8 hidden states.  With sensor mask 3 (cells 0,1),
  feedback forces it with **1** intervention; policy verified by simulation.
  Root observations `y0` split beliefs as `0:[0,4]`, `1:[1,5]`, `2:[2,6]`,
  `3:[3,7]`; use `u0=0` on every branch, then at `t=1` choose `u1=1` exactly
  on branches where the current belief implies `F(x)_0 = 0` (specifically
  root branches ending in beliefs at `t=1` that require a flip), else `u1=0`.
  Adaptive cost by sensor mask:
  `{0:None, 1:None, 2:None, 3:1, 4:2, 5:1, 6:1, 7:1}`.  This is a measured
  feedback gain where no open-loop control exists even with arbitrary
  precomputed interventions.
- Rule 0: open-loop desired 0 costs 0, desired 1 costs 1; Rule 204 (identity):
  open-loop desired 1 impossible, adaptive full sensors cost 1.  No
  contradictions with the linear reachability criterion.

## 3. Comparison against entropy, cut profiles, g, and strong baselines

1. **Calibration cut profiles and g (independently reproduced from
   definitions; validates conventions):**
   - `N=3,t=1`, rules 60,90,102,150,170,240 all have three party cuts with
     `log2(rank)=2`, flat normalized squared singular values `1/4` repeated 4
     (exact integer Gram certificate).  Rules 0 and 204 have party rank 1
     (`log2=0`), flat normalized squared `1.0`, multiplicity 1.
   - `g`: Rule 90 and 150 have `g=2`, `e_AB=e_BC=e_CA=0`; Rules 60,102,170,
     240 have `g=0`, `e_AB=e_BC=e_CA=1`; Rules 0,204 have `g=0`, `s=[0,0,0]`.
   - Scaled `t=2, N=6`, blocks `[[0,1],[2,3],[4,5]]`: rules 90,102,150,170
     all have three party cuts `log2(rank)=4`, flat `1/16` repeated 16.
     Rule 90/150 have `g=4, e=0`; rule 102/170 have `g=0, e=t=2` per edge.
     Matches the brief's `2t` vs `t` normalization.
2. **Entropy / individual rank fails to determine grouped cost:** For all
   linear rules with `C=I, T=n-1`, full observation entropy is `n` bits and
   individual minimum is `n`, yet exact grouped cost ranges over `1,2,n`.
   In the nonlinear passive task, full-sensor entropy is `n` bits for every
   rule, yet exact grouped cost varies.  Linear output entropy equals
   observability rank (`H = rank` bits) and does not see grouping structure.
3. **Cut profiles and g fail to determine operational sensor cost:**
   - Affine `Rule 15` vs genuinely nonlinear `Rule 30` (`n=3,T=2`): both have
     identical exact three-party cut profiles of the one-step graph tensor
     (`log2(rank)=[2,2,2]`, flat normalized squared `1/4` repeated 4 on every
     cut), identical full-trace entropy 3 bits, identical individual cost 3.
     Yet exact passive grouped minimum sensors is **1** for Rule 15 (optimal
     singleton sensor masks `[1,2,4]`) and **2** for Rule 30 (optimal pairs
     `[3,5,6]`).  Across all 256 rules, cut-profile signatures collapse to 4
     classes while each class spans multiple sensor costs:
     `(rank [[2,2,2]], flat)` has 28 rules with costs `{1,2}`;
     `(rank [[2,2,2]], nonflat)` has 160 rules with costs `{1,2,3}`;
     non-power-of-two rank (64 rules) has costs `{2,3}`; rank-0 (4 rules) has
     cost `3`.
     **Round-2 correction (adversarial replay):** Rule 15 is affine linear
     (`1 xor l`), bijective, and an affine-coset graph/stabilizer state with
     `g=0, e=(1,1,1), s=(2,2,2)`; Rule 30 is nonlinear, non-bijective (image 5)
     and non-stabilizer.  Thus `g` is defined for Rule 15, and conventional
     affineness/bijectivity/image size already separate the pair.  The finite
     scan still shows that the static cut profile alone does not determine
     sensor cost, but this cited pair is not matched on conventional dynamics.
   - Linear `g` is not a general operational predictor either: degenerate
     linear rules 0 and 204 have `g=0` yet exact grouped sensor cost 3 (same
     `g=0` as rules 60/102/170/240 which cost 1).  `g` also ignores the
     sensor library `C`.
4. **Same dynamics, same entropy/rank, different grouped sensor cost (linear
   explicit demo):** `A` rows `[2,14,12,12]`, `n=4,T=2`.
   - `C1=[11,14,13]`: trace dims `[1,1,3]`, observable dim 4, individual
     cost 4, exact grouped cost **2** (`{0,2}`).
   - `C2=[15,8,2]`: trace dims `[2,2,2]`, observable dim 4, individual
     cost 4, exact grouped cost **3** (`{0,1,2}`).
   Static graph-tensor cut profiles and `g` of `A` are identical for both
   libraries; full observation entropy is 4 bits for both.  The grouped trace
   subspaces are what decide the answer.
5. **Strong non-geometric baselines and measured gains:**
   - Exact exhaustive subset search is the baseline for small grouped
     instances; greedy max-marginal-rank is the cheap baseline.  Measured
     greedy suboptimality: explicit witnesses (dim 4 tie-sensitive, dim 6
     strict) and 75/1600 random linear instances; exact grouped beats
     individual-observation count in 1600/1600 random linear instances.
   - Passive nonlinear greedy baselines matched exact in all 512 scanned CA
     rule/case settings; exact enumeration is used for claims (no heuristic
     improvement claimed).
   - Active probing measured improvement (Rule 29/71): 1 sensor + 1
     intervention (total 2) vs 3 passive sensors.  Feedback forcing measured
     improvement (Rule 9): 1 vs 3 interventions; (Rule 30): possible with 2
     sensors + 1 feedback intervention where open-loop is impossible; across
     256 rules, 184 open-loop impossible vs 0 impossible with full sensors,
     and 32 rules with adaptive < open-loop cost.
   - No evidence was found that cut profiles or `g` supply causal/operational
     gain beyond the grouped trace/control model; the gains above come from
     grouping traces once and from feedback/active intervention, not from
     entanglement or geometry.

## 4. Negative results and open risks

- No greedy suboptimality found for CA cell-location passive sensor placement
  (`n<=4,T=2` full scans); greedy failures require arbitrary sensor libraries
  or trace subspaces (explicit linear witnesses).
- No adaptive-over-open-loop advantage for initial-state identification in the
  scanned `n=3,T=2` nonlinear rules (0 cases); adaptivity did improve forcing.
- `g`/cut profiles are insufficient for operational grouped sensor cost.
  `g` is defined only for affine/stabilizer states, not for genuinely
  nonlinear rules; Rule 15 is affine (corrected in Round 2), while Rule 30 is
  non-stabilizer.  Statements from the calibration pair are not generalized.
- Scope limits: linear CA table `n<=6`, `T=n-1`; nonlinear scans `n<=4,T=2`
  (detailed causal witnesses at `n=3,T=2`); random linear scan 1600 instances;
  no asymptotic claims.  Cost model charges one per location trace and one per
  single-cell additive intervention; banked actuators, readout costs, expected
  (not worst-case) intervention cost, or a different time window would change
  resource comparisons.  Linear `B=I` forcing was cross-checked exhaustively
  against the linear formula; general arbitrary `B` is implemented by the same
  criterion but not separately scanned.  The local `g` implementation is
  validated on the seed calibration fixtures only; lane 2 owns full stabilizer
  normal-form validation.  Cut-profile scan for nonlinear rules is only
  one-step `n=3`; other spacetime cuts/groupings remain open.
