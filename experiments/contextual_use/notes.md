# Lane 10 — Operational benchmark for contextual complexity C(R|E)

All claims are exact finite computations unless a row explicitly says
otherwise; status labels are those in `claims.tsv` (`proved`,
`independently reproduced`, `numerically supported`, `conjectural`,
`refuted`).  The lane-local ledger is `experiments/contextual_use/claims.tsv`.
Everything here is finite-size evidence; **no asymptotic scaling claim is
made from these small sizes**.

## 1. Formal model and hygiene

### 1.1 Region R and allowed replacement

Region `R` is a finite open block of width `w` with per-cell elementary local
rules `r_0..r_{w-1}` (`f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`).  State is
`x in {0,1}^w`; boundary input is `b = 2*L + R in A = {0,1,2,3}`; the
synchronous transition is `block_step(rules, w, x, b)` in `core.py`.

**Output timing (important, and the source of a fixed regression).**  At
layer `t = 0..h-1` the region emits its current endpoint pair
`e_t = endpoints_code(x^t) = 2*x^t_0 + x^t_{w-1}` before transitioning, then
updates to `x^{t+1} = F(x^t, b_t)`.  The terminal layer `t = h` has **no**
endpoint output; if `final_interior=True`, the terminal output is the full
state `x^h`, otherwise all terminal states form one class.  This matches the
open-rectangle `LT/RT` trace convention (times `0..h-1`) plus `F = x^h`.
Endpoints are state-determined at each layer (Moore-style interface output
`e(x)`); they are not allowed to depend on the incoming boundary pair `b_t`.
The invariant `e_t = endpoints(x^t)` is checked by
`verify_quotient_structure` only for `t < h`, and by
`verify_coupled_ring` only for `t < h`; the earlier failures for rule 1
(`w=2,h=2,N=3`) are now regression tests
(`tests/test_contextual_use.py::test_terminal_layer_has_no_endpoint_output_when_final_false`
and `::test_coupled_ring_convention_matches_direct_simulation`).

### 1.2 Environment E and coupling

`E` is a deterministic Moore environment `(Q, b_E, eta, Q_0)`:
- `Q = GF(2)^m` are the `m = N-w` exterior cell states around a ring;
- `b_E(q) in A` is the boundary pair presented to `R`;
- `eta(q, e)` advances the exterior cells given `R`'s current endpoint output
  `e in {0,1}^2`;
- `Q_0` is the declared initial exterior set (in these runs it is all `2^m`
  states for `all` and `block_zero_ext_all` initial conditions; fixed-boundary
  environments have a single declared constant pair and no exterior state).

Coupling is synchronous:
`R: x_{t+1} = F(x_t, b_E(q_t))`, output `e_t = e(x_t)`;
`E: q_{t+1} = eta(q_t, e_t)`, output `b_t = b_E(q_t)`.
In particular the exterior update at `t` uses `endpoints(x^t)` (the block's
current endpoints), not endpoints of `x^{t+1}`.  This is checked against
direct full-ring simulation in the coupled regression test.

### 1.3 Contextual quotient C(R|E)

Let `Q_t` be the environment states reachable at layer `t` from `Q_0` under
all interface endpoint pairs allowed for width `w` (all four pairs for
`w >= 2`, `{0,3}` for `w = 1`).  Let
`B_t = {b_E(q) : q in Q_t}` be the **layer-wise environment-reachable
boundary alphabet**.  Let the block layer states be the robust closure
`X_0 = declared initial block states`,
`X_{t+1} = {F(x,b) : x in X_t, b in B_t}`.

The quotient partitions `X_t` backwards:
- terminal `t = h`: singletons on `X_h` if `final_interior`, else one class;
- for `t = h-1..0`, `x ~_t x'` iff `e(x) = e(x')` and for every `b in B_t`,
  `F(x,b) ~_{t+1} F(x',b)`.

This is exactly equality of residual interface/external behavior for all
environment states reachable at that layer (proved by induction on the
remaining horizon).  `verify_robust_consistency` checks the equivalent
property directly: every class at layer `t`, paired with every `q in Q_t`,
produces the same coupled output transcript.

**Allowed replacement `R'`.**  `R'` must be a state quotient of `R` with
layer-specific transitions and a free clock (no single time-homogeneous
partition required, and no environment state hidden inside `R'`).  The
same-interface arbitrary-transducer optimum is **not** claimed solved.

**Equivalence criterion.**  Exact pointwise equality of the endpoint output
sequence `e_0..e_{h-1}` and, if `final_interior`, final state `x^h`, for every
allowed layer input word.  `verify_quotient_minimality` exhaustively checks
that every distinct pair of classes at every layer is separated by an allowed
suffix; `verify_allowed_rollouts` compares quotient and direct simulation on
every initial state in `X_0` and every allowed input word.

**Sanity limits.**  `h=0` yields one class and 0 persistent bits.  The free
environment `B_t = A` for all `t` gives the uncontextual minimization
baseline.  Empty/no-output task has 0 bits.  Nested layer alphabets satisfy
`fixed0 <= ring_ext0 <= ring <= free` where the inclusion holds layer-wise;
across all 36 task-1 sweeps and all 11,618 rule-wise subset comparisons
there were **0** persistent-bit or class-count monotonicity violations.

**Cost units (kept separate).**
- `persistent_bits = ceil(log2(max_t |P_t|))`.
- `transition_entries = sum_t |P_t| * |B_t|`;
  `transition_bits = sum_t [2*|P_t| + |P_t|*|B_t|*ceil(log2(|P_{t+1}|))]`
  (2-bit endpoint output per class plus next-class index per entry).
- `initialization_table_bits = |X_0| * ceil(log2(|P_0|))`.
- `region_bits = persistent_bits + transition_bits + initialization_table_bits`.
- Environment interface/design table for a ring context:
  `interface_table_bits = 2^m*|e_codes|*m` (environment transition table)
  `+ 2^m*2` (environment `b_E` output table) `+ 4h` (bitmask schedule for
  `B_t`).  Fixed-boundary environments charge 2 bits for the constant pair;
  the free baseline charges 0.
- Preprocessing is counted in state-input transitions and cell rule
  evaluations, separately from runtime.  Runtime is reported as table
  lookups/step (quotients) or cell evaluations/step (full-state on-the-fly),
  separately; these are different units and are never added together.

## 2. Files, seeds, reproduction, manifest

Files in this lane:
- `experiments/contextual_use/core.py` — exact ring/environment model,
  quotient builder and verifiers, affine linear observability, static cut/g
  and MPO baselines, sensor search, exact paired-state diagnostic.
- `experiments/contextual_use/run_benchmark.py` — deterministic benchmark
  generator for tasks 1–3.
- `experiments/contextual_use/results.json` — generated machine-readable
  results (1,162,058 bytes).
- `experiments/contextual_use/manifest.json` — SHA-256 manifest.
- `experiments/contextual_use/claims.tsv`, `notes.md` — ledger and notes.

Commands from repository root:
```bash
python3 -m experiments.contextual_use.run_benchmark   # ~13 s, writes results + manifest
python3 -m pytest -q tests/test_contextual_use.py
```
Current `results.json` SHA-256:
`ea985bda12495b4244fc22ac09d48b85ed1d25b7cd899c20e6170f4778fa224b`
(manifest records bytes and hash; the test verifies it).  `run_benchmark`
contains no result-affecting wall-clock field, so reruns are intended to
reproduce the same hash on the same exact-integer Python environment.

Deterministic seeds: `SEED = 20250310` selects the held-out rule sample
`[42,48,100,107,121,125,126,128,141,190,230,249]`, MPO sample seed
`SEED+1` (64 rules for `w=2,h=3`), homogeneous partition sample seed
`SEED+2` (64 rules), and heterogeneous ring panels `SEED+10` (uniform
all-rule mixture) and `SEED+11` (40% constants `{0,255}` + 60% uniform).
No external data files are generated; `results.json` is the data artifact
with a committed manifest hash.  All headline aggregates are exhaustive
scans over all 256 elementary rules at the stated small sizes, not
cherry-picked rule selections.

Exact verification totals recorded in `results.json`:
- 9,834 distinct quotients built; 9,834 structure checks, 0 errors;
- 136,607 class pairs checked for minimality, 136,607 distinguished, 0 errors;
- 500,012 allowed-word rollout checks, 0 errors;
- 131,072 coupled full-ring checks in task 1 plus 48,000 in task-3
  placement panels, 0 errors;
- 11,818 robust-consistency class/environment checks, 0 errors.

## 3. Task 1 — streaming memory under an environment

Task definition: exact streaming of endpoint outputs `e_0..e_{h-1}` (and
final interior when selected) for all declared initial block states; pick the
layer-specific block quotient/representation.  All 256 rules were scanned at
`(w,h,N) in {(2,2,3),(3,2,4),(3,3,5)}`, initial modes `block_zero_ext_all`
(block `0`, exterior all `2^m` states) and `all` (all block and exterior
states), both `final_interior` values, and environments `fixed0`, `ring`
(homogeneous exterior), `ring_ext0` (exterior cells rule 0, so the exterior
collapses to constant zero after one step), and `free`.  Full per-rule rows
are in `results.json` (`task1_streaming_memory.sweeps[*].per_rule_rows` with
explicit columns).

### 3.1 Persistent bits and transition tables vs uncontextual/full state

Representative exact counts over all 256 rules (`C<F / = / >F` means
contextual vs free-uncontextual):

| w,h,N | init | final | env | bits C<F/=/ >F | trans bits C<F/=/ >F | C<full bits | ctx vs full
|---:|---|---:|---|---:|---:|---:|---:|
|2,2,3|block_zero_ext_all|0|fixed0|192/64/0|192/64/0|256/0/0|C<full 256|
|2,2,3|block_zero_ext_all|0|ring|64/192/0|192/64/0|256/0/0|C<full 256|
|2,2,3|block_zero_ext_all|1|ring|46/210/0|216/40/0|256/0/0|C<full 116, =140|
|3,2,4|block_zero_ext_all|0|ring|64/192/0|192/64/0|256/0/0|C<full 256|
|3,2,4|block_zero_ext_all|1|ring|86/170/0|216/40/0|256/0/0|C<full 256|
|3,3,5|block_zero_ext_all|0|fixed0|216/40/0|216/40/0|256/0/0|C<full 256|
|3,3,5|block_zero_ext_all|0|ring|0/256/0|14/242/0|256/0/0|C<full 256|
|3,3,5|block_zero_ext_all|1|ring_ext0|203/53/0|212/44/0|256/0/0|C<full 256|
|2,2,3|all|0|ring|0/256/0|254/2/0|0/256/0|C=full 256|
|3,2,4|all|0|ring|0/256/0|254/2/0|4/252/0|C<full 4|
|3,3,5|all|0|ring|0/256/0|24/232/0|4/252/0|C<full 4|

No sweep has a contextual persistent-bit or transition-bit loss
(`ctx_gt_free = 0` everywhere).  Key pattern: when the block initial state is
fixed (`block_zero_ext_all`), context can reduce persistent bits by 1 in
roughly 18–84% of rules depending on size/environment (e.g. 86/256 for
`w=3,h=2,N=4` with final interior, 203/256 with `ring_ext0`), and reduces
table bits in up to 216/256.  With `all` initial states, the endpoint output
already exposes the initial degree of freedom in these small widths, so
persistent-bit gains vanish (0/256) while table-size reductions remain for
254/256; this is reported as a negative result for persistent memory.

A concrete held-out example is rule 18, `w=3,h=2,N=4, init=0, final=1,
ring` (exterior one cell -> `B_t={0,3}`): contextual class counts
`[1,2,2]`, 1 persistent bit, 12 transition bits, 18 block preprocessing cell
evals; uncontextual class counts `[1,4,7]`, 3 persistent bits, 66 transition
bits, 60 preprocessing cell evals; full state has 3 persistent bits.
`ring` interface design table is 20 bits (`2*4*1 + 2*2 + 4*2`), and
environment preprocessing is 16 reachable edges / 16 cell evals
(`Q_counts=[2,2,2]`, reachable states 6).  All rollout, minimality, coupled
and robust checks pass.  Rule 42 (seeded sample) shows full environment
dependence at `w=3,h=2,N=4, init=0, final=1`: class counts `[1,1,1]`/0 bits
for `fixed0`/`fixed3` (transition bits 4, interface 2), `[1,2,4]`/2 bits for
`ring` (transition bits 16, interface 20) and `free` (transition bits 26,
interface 0), and `[1,2,2]`/1 bit for `ring_ext0` (transition bits 10,
interface 20); rule 107 gives 0 / 2 / 1 / 3 persistent bits across fixed0,
ring, ring_ext0, free.  All held-out family examples are in
`environment_family_examples_w3_h2_N4_zero_final1`.

### 3.2 Effect of counting interface/preprocessing tables

Adding the ring environment interface table to `region_bits` is a strict
test of overhead.  For `w=2,h=2,N=3, init=0, final=0, ring`, the ring table
cost is 20 bits and `ctx_gt_free = 256` (contextual region-plus-interface
exceeds free region); for `fixed0` (2-bit schedule) it is `C<F = 192`,
`C=64`; for `w=3,h=3,N=5, init=0, final=1, ring_ext0` it is
`C<F = 132`, `C=24`, `C>F = 100`.  Thus whether context pays depends on the
declared environment table representation; the benchmark reports both
region-only and region-plus-interface bits side by side and never hides the
overhead.  Full-state on-the-fly has zero tables and `w` cell evals/step;
quotient tables need 1 lookup/step and zero cell evals/step.

### 3.3 Baselines: linear observability, cut/g, MPO

- **Linear observability collapse (proved).**  The 16 affine elementary
  rules are `[0,15,51,60,85,90,102,105,150,153,165,170,195,204,240,255]`.
  In every one of the 36 sweeps, all 16 had
  `linear_free_matches_free_classes = 16/16`,
  `linear_ctx_matches_ctx_classes = 16/16`, and
  `ctx_bits_equals_linear_ctx = 16/16` (576 rule-sweep configurations).
  For affine rules C(R|E) is therefore algebraically determined by the
  contextual linear observability rank; e.g. in the `ring` `w=2,h=2,N=3,
  init=0, final=0` sweep the contextual linear rank improves over the
  uncontextual linear rank for 4/16 affine rules (and 12/16 for `fixed0`).
  No independent advantage over a context-aware linear baseline is claimed on
  affine rules; the nonlinear 240 rules are where C has no linear rank
  baseline.
- **Static cut profiles / g / MPO.**  Static graph-tensor cut profiles
  (3-cell one-step ring) and `g` (only defined for the 8 pure-linear rules)
  and exact contiguous time-cut MPO ranks depend only on the rule and
  geometry, never on E.  They therefore cannot determine C(R|E): e.g. in the
  `w=3,h=2,N=4, init=0, final=1, ring` sweep, rules 1, 2, 8, 18 share the
  same static signature `(cut ranks (3,3,3), flat flags all False, g=None,
  MPO max rank 7, MPO proxy 3)` but have contextual bits 1, 2, 0, 1 and free
  bits 2, 2, 0, 3.  Summary ambiguity counts (`groups_with_multiple_ctx_bits`)
  range from 0 to 7 across task-1 sweeps; task 2 has 1–2 ambiguous groups
  containing up to 182/256 rules.  MPO bond dimensions are reported as exact
  rational ranks for all 256 rules at `(2,2),(3,2),(3,3)` plus the 64-rule
  seeded sample at `(2,3)`, and are cross-checked against lane 6's rectangle
  time-cut rank for rule 30 `(2,2)` (`[4,4,4]` with final; `[4,4,1]` task-only;
  bit proxy 2).  No claim is made to beat the MPO optimum for its own
  ordering; it is a strong static baseline, not a causal-memory predictor.

### 3.4 Conservatism of the chosen C(R|E)

An exact brute-force partition minimisation over **paired** reachable
`(x,q)` trajectories (still a quotient of R with state-determined endpoint
output; `exact_pair_quotient_bits`, valid for small `w<=3`) gives a
correlation-aware comparison.  For `w=2,h=2,N=3, block_zero_ext_all`:
- `final_interior=False`: exact paired bits are equal to robust C bits for
  all 256 rules (0 strictly smaller, 256 equal, 0 greater);
- `final_interior=True`: exact paired bits are strictly smaller for
  **152/256** rules (104 equal, 0 greater), e.g. rule 2 robust bits 2
  (`class_counts [1,2,3]`) vs exact paired bits 1.

Thus the declared robust layer-alphabet C(R|E) is sound and exact for its
declared equivalence, but conservative when environment/block correlations
could be exploited.  This is preserved as an open limitation.

## 4. Task 2 — sensor placement under a declared environment

Task: place passive sensors on block cell locations, each location charged
once over observation times `0..h` inclusive, so that the trace identifies
the block initial state `x^0` for every discrete trajectory.  Contextual
correctness is over all `2^N` ring initial states with the exterior coupled;
uncontextual correctness is over all open-block boundary words `4^h`.
Exact minimum grouped sensor count is found by exhaustive mask enumeration;
greedy baselines maximize distinct signatures or reduce unresolved state
pairs; individual cell-time observation cost is shown to be exactly `w`
(counting bound: `2^w` disjoint nonempty signature sets need at least `w`
bits, attained by observing all `w` cells at time 0).

Exhaustive all-256-rule scans (results in `task2_sensor_placement.sweeps`):

| w,h,N | ctx min dist | free min dist | ctx<free/=/ >free | greedy suboptimal | ctx/free preprocessing cell evals |
|---:|---|---|---:|---|---:|
|2,2,3| {1:26, 2:230} | {1:8, 2:248} | 18/238/0 | 0 / 0 / 0 / 0 | 12,288 / 65,536 |
|2,3,4| {1:8, 2:248} | {1:8, 2:248} | 0/256/0 | 0 / 0 / 0 / 0 | 49,152 / 393,216 |
|3,2,5| {1:8, 2:32, 3:216} | {1:8, 2:28, 3:220} | 4/252/0 | ctx-overlap 2, ctx-sig 2, free-overlap 2, free-sig 0 | 81,920 / 196,608 |

(Columns in the greedy column are `ctx_overlap`, `ctx_signatures`,
`free_overlap`, `free_signatures`.)  Exact gains are real but modest and
size-dependent: e.g. rule 27 at `(2,2,3)` needs 1 contextual sensor (mask 2)
vs 2 free sensors (mask 3); rule 41 at `(3,2,5)` needs 2 (mask 6) vs 3 (mask
7); the `(2,3,4)` sweep is a tie for all rules.  No case has contextual cost
above free cost.  Greedy matched exact except two rules (62 and 131) at
`(3,2,5)`: exact minimum 2 (mask 5), greedy overlap gives 3 (mask 7), while
greedy-signature still gives 2; all masks verified with 0 errors over
18,544 / 69,760 / 42,112 trajectory checks.  Contextual trajectory
preprocessing is cheaper than free-boundary enumeration in 256/256 cases in
all three sweeps (because `2^N < 2^w*4^h` at these sizes; no extrapolation).

Static/MPO baseline ambiguity is again present: distinct static/MPO
signatures number 7, 7, 14 (MPO included for `(2,2,3)` and `(3,2,5)`, omitted
for `(2,3,4)` where full MPO catalog was only sampled), with 2, 1, 2 groups
containing multiple contextual minimum sensor counts (up to 182/174 rules in
ambiguous groups).  **No actuator-placement experiment was implemented**;
only sensors are benchmarked (`sensor/actuator placement` task partially
covered; recorded in open risks).

## 5. Task 3 — simulator partition and retained-state choice

### 5.1 Retained-state mode choice (all 256 rules)

Modes compared at fixed exact correctness: `full_on_the_fly` (`w` bits, 0
tables, `w` cell evals/step), `full_with_env_table` (full-state env-alphabet
table, `w` bits + table bits), `uncontextual_quotient`, and
`contextual_quotient`.  Costs are reported separately as
`persistent_memory_bits = env_state_bits + block persistent bits`,
`region_memory_bits = persistent_memory_bits + block transition + init bits`,
`total_stored_bits_with_interface = region_memory_bits + interface table
bits`, plus preprocessing and runtime.

| config (w,h,N,init,final,env) | persistent C<free/=/> | persistent C<full | region C<free | total stored C<free/=/> | total stored winner |
|---|---:|---:|---:|---:|---|
|3,2,4,block_zero,1,ring|86/170/0|C<full 256/0/0|216/40/0|63/0/193|full_on_the_fly 256|
|3,2,4,block_zero,0,ring|64/192/0|C<full 256/0/0|192/64/0|0/0/256|full_on_the_fly 256|
|3,3,5,block_zero,1,ring|0/256/0|C<full 100/156/0|14/242/0|0/0/256|full_on_the_fly 256|
|2,2,3,all,0,ring|0/256/0|C=full 256|254/2/0|14/0/242|full_on_the_fly 256|

(For `total stored C<free/=/>` the columns are contextual total vs free total
stored bits; regional table totals differ because the contextual quotient
usually has a much smaller transition table, but full-state on-the-fly is
still smaller once any table or interface-table storage is counted.)  Mode
comparisons are exact; `results.json` stores per-rule rows and per-rule mode
winners.  Preprocessing cell-evaluation totals for the first config:
contextual 8,306, uncontextual 9,984, full table 4,218, full on-the-fly 0.
Runtime is reported in distinct units: full on-the-fly uses `w` cell
evaluations/step; quotients use 1 table lookup/step and 0 cell evals/step.

**Operational conclusion for retained state:** context reduces **persistent
memory** against both uncontextual minimization and full state in the
fixed-initial-state panels (e.g. 86/256 and 256/256 respectively in the first
row) and reduces region memory against uncontextual in 216/256, but it does
**not** win total stored memory once transition/interface/preprocessing
tables are counted: full-state on-the-fly wins 256/256 in all four panels.
This is a negative result for C at small horizons and one-shot table
accounting; it is an advantage only under a persistent-memory-only or
repeated-stream amortization metric.

### 5.2 Heterogeneous ring placement / partition-boundary choice

Fixed `N=5` heterogeneous rings, `w=2,h=2`, candidate focus block at all 5
positions; rest retained exactly.  Each candidate contextual quotient was
coupled-verified (24,000 checks per panel, 0 errors).  Panels:
- `uniform_seed`: 20 seeded all-rule rings, 80 cases (2 init modes × 2
  finals).  Region memory: contextual minimum < free minimum in **2/80**
  cases, both cases where free ties all positions and context breaks the tie;
  worst-case free tie-break regret positive in 2 cases totaling 16 bits (two
  examples at ring 5 pos 1 and ring 9 pos 4: region memory 85 vs free 93,
  persistent memory same 5 bits).  Persistent-memory criterion has 0
  differences; total stored with interface has 0 improvements (120-bit
  interface table swamps region savings).
- `constant_mixed_seed` (40% constants `{0,255}` + 60% uniform): 80 cases;
  region memory contextual minimum < free minimum in **3/80**; worst-case
  free tie regret positive in 2 cases totaling 6 bits; persistent memory 0
  differences; total stored with interface 0 improvements.

Thus C can distinguish environment placements that uncontextual cost treats
as tied (a genuine fixed-correctness decision benefit), but the advantage is
rare in these panels and is erased when full interface tables are charged.

### 5.3 Homogeneous ring partition choice (negative-control panel)

`N=6,h=2`, 64 seeded rules ×2 final values =128 cases, candidate partitions
`(5,1),(4,2),(3,3),(4,1,1),(3,2,1),(2,2,2)`; each block priced by its own
quotient against the remaining ring, with shared exterior state not double
counted in `block_region_bits`.
- `persistent_sum`: argmin sets disjoint 0/128; free tie regret 0 bits.
- `block_region_bits`: contextual minimum < free minimum in 106/128, but
  argmin sets are disjoint in only **2/128** cases; best free-choice regret
  positive in 2 cases totaling 4 bits (worst-case tie regret positive in
  44/128, 114 bits).  Example rule 95 final interior true: C chooses `(5,1)`
  with block region 26 bits vs free picks `(4,2)`/`(3,3)` at 28 bits (strict
  2-bit saving).
- `total_stored_with_interface`: contextual minimum < free minimum in
  0/128; free-choice regret positive in 62/128 totaling 8,147 bits, because
  summing per-block environment tables (240–888 bits) is far larger than any
  region saving.

Again, partition choice gains exist only in a small minority and vanish
under interface-table accounting; uncontextual minimization already picks an
optimal partition in all persistent-sum cases.

## 6. Negative results and open risks

1. **Conservatism of C(R|E).**  The declared quotient is robust across all
   reachable environment states and layer-wise input alphabets; it does not
   exploit input correlations or paired `(x,q)` correlations.  The exact
   paired-state quotient is smaller in 152/256 `final_interior=True` cases
   (w=2,h=2,N=3) and never larger.  Arbitrary replacement transducers with
   the same interface (not restricted to quotients of R) are not solved.
2. **Affine collapse.**  On all 16 affine rules C(R|E) equals contextual
   linear observability rank exactly (576 rule-sweep checks).  It is not an
   independent predictor where linear methods apply; the measured gains are
   in the 240 nonlinear rules where linear observability rank is undefined.
3. **Runtime/preprocessing/interface overhead.**  Tables and preprocessing
   dominate small-horizon total storage; full-state on-the-fly always wins
   total stored bits including tables in the four mode panels.  Persistent
   bits, transition storage, interface tables, preprocessing work and runtime
   are counted separately; no exchange rate among them is claimed.  The
   environment interface table is a conservative full automaton charge; a
   local-rule exterior simulator or shared multi-block table could be cheaper.
4. **No asymptotic claims.**  Sizes are `w<=3`, `h<=3`, `N<=6` with exact
   enumeration; sensor sweeps up to `N=5`.  Small-size exponent extrapolation
   is not attempted.  Held-out panels are deterministic seeded finite rings
   and rule samples plus exhaustive 256-rule scans at the listed sizes.
5. **Sensor placement only.**  No actuator placement/control benchmark was
   implemented in this lane; the sensor/actuator task is only partially
   covered.  Greedy suboptimality occurred only for rules 62 and 131 in the
   `(3,2,5)` sweep; no general greedy claim.
6. **Interface table definition.**  `interface_table_bits` includes full
   environment transition/output tables and a `4h`-bit layer alphabet
   schedule.  It is a design/preprocessing charge; it is not added to
   persistent bits in the per-metric comparisons (except in explicitly named
   `total_stored_bits_with_interface` fields), avoiding unit mixing.
7. **Exact paired quotient diagnostic scope.**  Brute-force partition search
   is limited to small reachable state sets (`w<=3`); it is a diagnostic, not
   a scalable construction.
8. **Static baseline scope.**  Static cut profiles/g are evaluated on the
   one-step 3-cell ring graph tensor; `g` is undefined for nonlinear/affine-
   with-constant rules; MPO ranks use the declared contiguous time-slice leg
   ordering.  They are E-independent by construction, so their inability to
   determine C(R|E) is expected, not a refutation of their own static use.

## 7. Reproduce and verify

```bash
python3 -m experiments.contextual_use.run_benchmark
python3 -m pytest -q tests/test_contextual_use.py
```
Tests include the two minimal regression tests for the terminal no-output
layer and the coupled-ring endpoint convention, affine collapse checks over
all 16 affine rules, held-out gain/tie/greedy cases, placement/partition
examples, MPO cross-check against lane 6's rectangle ranks, and the
`results.json` SHA-256 manifest plus aggregate assertions.
