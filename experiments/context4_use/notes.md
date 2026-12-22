# Lane 10 — Round 4 operational benchmark for C(R|E) at h>=2

All claims are exact finite computations unless a row explicitly says
otherwise; status labels follow the repository protocol (`proved`,
`independently reproduced`, `numerically supported`, `conjectural`,
`refuted`).  Lane-local ledger: `experiments/context4_use/claims.tsv`.
Everything here is finite-size evidence over small exact instances;
**no asymptotic scaling claim is made from these sizes**.

## 1. Formal model and accounting

### 1.1 Region, environment, and contextual quotient

The block/ring model is the Round 3 convention, imported unchanged from
`experiments/contextual_use/core.py`:

- Region `R` is an open block of width `w` with per-cell elementary rules
  `r_0..r_{w-1}` (`f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`), state
  `x in {0,1}^w`, boundary pair `b = 2*L + R in {0,1,2,3}`, transition
  `x^{t+1} = block_step(rules, w, x, b)`.
- Output timing: at layers `t=0..h-1` the block emits the current endpoint
  pair `e(x^t)` before transitioning; terminal layer `h` emits `x^h` iff
  `final_interior=True`, otherwise all terminal states form one class.
- Environment `E` is a deterministic Moore environment `(Q,b_E,eta,Q_0)`
  with layer-wise reachable boundary alphabets `B_t` (ring exterior cells,
  `ring_ext0` exterior-rule-0, fixed boundary, or free all-four).
- `C(R|E)` is the exact layer-wise robust quotient of reachable block
  states by equality of residual endpoint output transcripts (and final
  interior when requested) for every allowed suffix word.  The allowed
  replacement is a state quotient of `R` with layer-specific transitions
  and a free clock; the environment state is not hidden inside `R'`.

The free baseline uses `B_t={0,1,2,3}` for all `t`; `fixed0`/`fixed3` use
one constant pair; ring environments compute `B_t` from the exact exterior
reachability closure (robust over all allowed endpoint words).

### 1.2 Strong full environment-restricted output-behavior baseline

For the declared task and environment, the **full response function** is
the map

```
Resp: X_0 x (B_0 x ... x B_{h-1}) -> output transcripts,
      (x^0, word) |-> (e(x^0),...,e(x^{h-1}), x^h if final_interior).
```

`core.response_function_analysis` enumerates this function directly by
simulating every reachable state and every allowed suffix word from
scratch (it does not call the backward quotient builder).  Grouping states
with equal residual response functions produces the **minimal task
machine**.  Two separate costs are reported:

1. **Minimal task machine**: its class counts, persistent bits, transition
   table, terminal output table, all-layer encoder and interface costs are
   computed by the same accounting formulas as `C(R|E)`.  Under exact
   deterministic complete-input semantics the minimal task machine is the
   behavioral realization of `C(R|E)`; equality is checked exhaustively
   rather than assumed.
2. **Response-function table** (non-causal offline task map): stores one
   complete transcript per `(x^0, boundary word)`; table bits
   `=|X_0| * number_of_words * (2h + w*[final])`, plus a `w`-bit physical
   initial-state register and, for contextual versions, the environment
   interface table.  This is a direct full-behavior description, not a
   causal online machine; the causal machine is the minimal task machine.
   It is included because it is the strongest non-minimized behavior-table
   baseline and can occasionally be cheaper than the quotient tables when
   the allowed alphabet is tiny.

### 1.3 Cost units (kept separate, never combined silently)

For a quotient or minimal task machine:

- `persistent_bits = ceil(log2(max_t |P_t|))`;
- `persistent_memory_bits = environment_state_bits + persistent_bits`;
- `transition_bits` = per-class endpoint-output bits `2*|P_t|` for `t<h`
  plus `|P_t|*|B_t|*ceil(log2(|P_{t+1}|))` next-class bits;
- `terminal_output_table_bits = |P_h|*w` if `final_interior`, else `0`;
- `initialization_encoder_bits = |X_0|*ceil(log2(|P_0|))`;
- `all_layer_encoder_bits = sum_t |X_t|*ceil(log2(|P_t|))`;
- `interface_table_bits` = environment transition table
  `2^m*|e_codes|*m` + output table `2^m*2` + `4h` schedule bits; charged
  to contextual quotient/response baselines only (fixed0 = 2 bits, free =
  0 bits);
- `runtime_stored_bits = persistent_memory_bits + transition_bits +
  terminal_output_table_bits + initialization_encoder_bits +
  interface_table_bits`;
- `full_description_bits = persistent_memory_bits + transition_bits +
  terminal_output_table_bits + all_layer_encoder_bits +
  interface_table_bits` (the strictest total table accounting used for
  headline verdicts);
- preprocessing: state-input transitions, block cell-rule evaluations,
  environment preprocessing cell evaluations and response-enumeration
  work counted separately;
- runtime: table lookups per step vs cell evaluations per step; full
  state on-the-fly uses `w` block cell evaluations/step (plus shared
  exterior state `m` bits in persistent memory), quotient uses 1 lookup
  and 0 cell evaluations/step.  Units are reported separately and never
  converted into each other.

Full-state modes: `full_on_the_fly` (`w` block bits, zero tables, zero
encoder, `w` block cell evals/step), and `full_with_env_table` (full `w`
bits plus reachable-state next-state table over the exercised `B_t`).
All modes in the retained-state panels include the shared physical
environment state bits `m` when the environment has state; the
uncontextual mode still runs in the actual environment, so omitting `m`
from it would be unfair.

### 1.4 Observability-rank baselines

- **Exact affine linear observability** (`base.linear_observability_profile`):
  for the 16 affine rules, contextual and free GF(2) linear observability
  ranks are compared to quotient class counts and persistent bits.
- **Response-function GF(2) span rank**: for every rule (including
  nonlinear), per layer take the difference vectors of the full residual
  behavior bit-vectors over states and compute their GF(2) rank.  This is
  an exact upper bound on `ceil(log2(#distinct behaviors))` and equals the
  contextual linear observability rank for affine rules; strict gaps on
  nonlinear rules are reported as negative results for treating this rank
  as an exact nonlinear predictor.
- **Sensor placement linear baseline**: for affine homogeneous rings,
  exact GF(2) observability condition on the coupled ring
  (`rank(O)-rank(O_ext)=w`) and free block linear system with boundary
  inputs (`rank(O)-rank(O_control)=w`); minimum grouped sensor masks are
  enumerated exactly and compared with nonlinear exact masks.
- **Actuator placement linear baseline**: for affine block rules, the
  linear controllability span criterion for pin actuators (exact when
  each `B_t` is an affine subspace of GF(2)^2, which holds in all swept
  cases) is compared with the exact actuator DP minimum.

### 1.5 Static cut/g/MPO baselines

Static 3-cell one-step party-cut profiles and `g` (only for pure linear
rules) are computed for all 256 rules.  Exact contiguous time-cut MPO
flattening ranks are computed for all 256 rules at `(2,2),(2,3),(3,2),
(3,3),(4,2)` and for the 16 held-out rules at `(4,3)`.  These baselines
are `E`-independent; grouping rules by their static+MPO signature shows
how many groups contain multiple contextual bit values, sensor minima, or
actuator minima.

## 2. Files, determinism, manifest, reproduction

Files in this lane:
- `experiments/context4_use/core.py` — response-function task machine,
  extended cost accounting, GF(2) observability/controllability baselines,
  sensor accounting, exact pin-actuator DP and brute-force verifier.
- `experiments/context4_use/run_benchmark.py` — deterministic benchmark
  driver for tasks 1–3 (streaming memory, sensor/actuator placement,
  retained-state/placement/partition choice).
- `experiments/context4_use/results.json` — generated machine-readable
  results (2,326,639 bytes).
- `experiments/context4_use/manifest.json` — SHA-256 manifest including
  results and source file hashes.
- `experiments/context4_use/claims.tsv`, `notes.md` — ledger and notes.
- `tests/test_context4_use.py` — exact unit/integration tests and manifest
  checks.

Commands from repository root:
```bash
python3 -m experiments.context4_use.run_benchmark   # ~28 s, writes results + manifest
python3 -m pytest -q tests/test_context4_use.py
```

Deterministic parameters:
- `SEED = 20250410`;
- held-out rule sample (16 rules):
  `[20,38,57,58,75,77,78,87,92,102,118,147,178,184,187,235]`;
- heterogeneous ring panel seeds: uniform `20250420`, constant-mixed
  `20250421` (20 rings each, 40% `{0,255}` in the mixed panel);
- no result-affecting wall-clock field is stored in `results.json`, so a
  rerun on the same exact-integer Python environment reproduces the same
  hash.

Current hashes:
- `results.json` SHA-256:
  `37cbd4bb26f308d51d9bcc6fa81dde5cbc6a27a1990c57a2a8c9704e27117fe5`
  (2,326,639 bytes);
- `manifest.json` SHA-256:
  `2daf49e5e1907dd68974ee116c5b35529dd946efa02899dbc01cd6e1a375743f`;
- source hashes recorded in `manifest.json`:
  `core.py` `077c9f1715bded64fc7186340d40e8bc22e84876442cc142eb086f4b57e89b5b`,
  `run_benchmark.py` `c04e270edf85685513d612101bf58c81be94dd6be2e47d2b971b4dadcb90cc10`.

Exact verification totals recorded in `results.json`:
- 7,856 distinct quotients built and structure-checked, 0 errors;
- 101,131 class pairs checked for minimality, all distinguished, 0 errors;
- 673,362 allowed-word rollout checks, 0 errors;
- 179,712 coupled full-ring checks and 9,885 robust-consistency checks, 0 errors;
- 7,856 independent response baselines built; 943,261 state-word residual
  simulations; **0 response-baseline mismatches** (partitions, class counts,
  persistent bits, transition bits all equal to `C(R|E)`);
- sensor sweeps: 343,680 verified optimal-mask trajectory checks, 0 errors;
- actuator sweeps: 3,066 brute-force optimal-mask checks (when enumeration
  ≤64 control words), 0 errors.

## 3. Task 1 — streaming memory at h=2/3

**Definition.** Exact streaming of endpoint outputs `e_0..e_{h-1}` (and
final interior when selected) for every declared initial block state,
choosing a layer-specific quotient representation.  All 256 rules are
exhaustively scanned in 32 sweeps; held-out 16-rule samples at
`(w=4,h=3,N=6)` add 6 sweeps (96 rows); total 8,288 rule-sweep rows.

### 3.1 Measured persistent-bit and table gains/ties

Representative exhaustive 256-rule sweeps (columns `C<F /= / >F` contextual
vs free uncontextual; `C<full` compares contextual block persistent bits
with full `w` state bits):

| w,h,N | init | final | env | bits C<F/=/ >F | trans+out C<F/=/ >F | encoder C<F/=/ >F | ctx bits vs full |
|---:|---|---:|---|---:|---:|---:|---:|
|2,3,4|block_zero|0|fixed0|216/40/0|216/40/0|216/40/0|C<full 256|
|2,3,4|block_zero|0|ring|0/256/0|14/242/0|0/256/0|C<full 70|
|2,3,4|block_zero|0|ring_ext0|138/118/0|214/42/0|198/58/0|C<full 192|
|2,3,4|block_zero|1|ring_ext0|148/108/0|214/42/0|206/50/0|C<full 192|
|3,3,5|block_zero|1|fixed0|216/40/0|216/40/0|216/40/0|C<full 256|
|3,3,5|block_zero|1|ring|0/256/0|14/242/0|0/256/0|C<full 100|
|3,3,5|block_zero|1|ring_ext0|203/53/0|212/44/0|210/46/0|C<full 256|
|4,2,5|block_zero|1|ring|84/172/0|216/40/0|96/160/0|C<full 256|
|4,2,5|block_zero|1|ring_ext0|196/60/0|216/40/0|204/52/0|C<full 256|
|3,3,5|all|1|ring|0/256/0|24/232/0|10/246/0|C<full 2|

Aggregate over all 8,288 rows: persistent bits `C<F` 2,335, `=` 5,953,
`C>F` 0; transition+output bits `C<F` 2,989, `=` 5,299, `C>F` 0; encoder
bits `C<F` 2,656, `=` 5,632, `C>F` 0.  No sweep has a persistent-bit,
transition/output or encoder loss for context.

Pattern (finite-size, not asymptotic): gains appear when the environment
restricts the layer alphabet or couples initial/exterior state.  Ring
environments with `m=1` exterior cell (`w=3,N=4` or `w=4,N=5`) give
`B_t={0,3}` and substantial bit gains; ring environments with `m>=2`
spread to all four boundary pairs for most rules and give persistent-bit
ties (0/256 in several sweeps) while still reducing later-layer
transition/encoder tables.  `ring_ext0` (exterior collapses to zero) is
consistently the strongest restriction.  With all block initial states
(`init=all`), persistent-bit gains vanish in the h=3 ring/free sweeps
(0/256 in both (2,3,4) and (3,3,5)) while transition-table gains remain
(24/256).  Held-out `(4,3,6)` rule 20 at `fixed0`, final interior true:
class counts `[1,1,1,1]` vs free `[1,2,4,6]`, 0 vs 3 persistent bits;
ctx transition+output 10 vs free 106, encoder 0 vs 28, interface 2;
ctx full description 12 vs free 137, full-on-the-fly 4, raw response
table 16.  This is a
held-out h=3 instance of the same phenomenon and also shows full state
wins total storage (4 < 12).

### 3.2 Response-function / minimal task machine baseline

Across all 8,288 rows the independent response-function analysis matches
the contextual quotient exactly: class counts, partitions, persistent
bits and transition bits match 8,288/8,288 (`response_baseline_mismatches
= 0`); the minimal task machine cost equals the contextual quotient cost
8,288/8,288 (including encoders, terminal output table, interface table,
runtime-stored and full-description bits).  Thus there is **no contextual
gain over the minimal task machine** for these deterministic complete-input
tasks: the minimal task machine is `C(R|E)` under the declared semantics.

The non-causal raw response-function table is usually much larger (full
description > C in 7,494/8,288 rows, equal in 2, cheaper than C in 792
rows).  The 792 cheaper rows are concentrated in restricted-alphabet cases
(e.g., `ring_ext0` at `(3,3,5)` final=1: C full description > raw table in
62/256 rows), where the quotient's multi-layer transition/output/encoder
tables exceed a direct transcript table for the few allowed boundary
words.  This is a negative result for claiming universal superiority of
quotient table accounting over a full-behavior task table; conversely the
raw table is not a causal online machine.

### 3.3 Total table accounting and full state

For every one of the 8,288 streaming rows, contextual
`full_description_bits` exceeds the `full_on_the_fly` full-state total
(`env_state_bits + w`): 8,288 `gt`, 0 `lt`, 0 `eq`.  Contextual full
description also exceeds `full_with_env_table` total in 7,614 rows, ties
in 8 and is smaller in 666 (the ties/savings occur when the reachable
full-state table is itself nonzero and interface cost is small).
Compared with the uncontextual quotient including interface tables,
contextual full description is smaller in 2,029 rows, equal in 2,599 and
larger in 3,660: interface and encoder tables erase or reverse the
region-table savings in many regimes.  Example at `(4,2,5), zero, final=1,
ring`: rule 1 has contextual persistent bits 1 vs free 2, transition+output
12 vs 22, encoder 2 vs 8, but interface 20 makes full description 36 vs
free 33; full-on-the-fly is 5.  Example at `(3,3,5), zero, final=1,
ring_ext0`: rule 2 has contextual bits 1 vs free 2, transition+output 24
vs 68, encoder 6 vs 16, interface 52; full description 85 vs free 88,
full-on-the-fly 5, raw response table 93.

### 3.4 Observability and static/MPO baselines

- Exact affine linear observability matches quotient class counts and
  persistent bits in all 16 affine rules × all 38 sweeps × both contextual
  and free tasks (1,216 affine rule-sweep configurations); contextual
  linear rank improves over free linear rank in many sweeps (e.g.,
  `ring_ext0` `(3,3,5)` final=1: 12/16 affine rules strictly smaller, 0
  larger).
- The GF(2) response-function span rank is never below contextual
  persistent bits (0 rows with rank < bits) and equals it exactly for all
  affine rows.  On nonlinear rules it is a strict upper bound in up to
  240/256 rows of a sweep (e.g., `(3,3,5), all, final=1, ring`: 240/256
  nonlinear rows strict gap); so it is not an exact nonlinear predictor
  and is reported as a baseline bound only.
- Static cut profiles, `g` (where defined) and exact contiguous MPO bond
  ranks are `E`-independent and cannot determine `C(R|E)`: across the 38
  streaming sweeps there are 106 static+MPO signature groups containing
  multiple contextual persistent-bit values (covering 4,202 rules); e.g.,
  in `(3,3,5), zero, final=1, ring_ext0` there are 13 distinct
  static+MPO signatures, 6 groups with multiple contextual bit values and
  7 groups with multiple contextual-free bit gains.  This confirms the
  Round 3 finding on larger held-out sizes; it does not impugn the static
  baselines for their own tensor-contraction tasks.

## 4. Task 2 — sensor and actuator placement at h=2/3

### 4.1 Sensor placement

**Definition.** Choose minimum block-cell sensor locations (each location
observed at times `0..h` inclusive and charged once) so that signatures
for distinct initial block states `x^0` are disjoint: contextual over all
`2^N` coupled ring trajectories, uncontextual over all open-block
trajectories with all `4^h` boundary words.  Exact minimum masks are
enumerated over all nonempty masks; two greedy grouped-cover baselines
(overlap-pair reduction, distinct-signature maximization) are compared.
The full-observation baseline uses all `w` cells (always feasible) and a
`w`-bit behavior state for `x^0`.

Exhaustive/held-out sweeps:

| w,h,N | rule set | ctx<free/=/ >free | greedy suboptimal (ctx ov/sig, free ov/sig) | affine linear exact matches | ctx best interface bits vs free (lt/=/ >gt) |
|---:|---|---:|---|---:|---:|
|2,3,4|all256|0/256/0|0/0/0/0|16/16 ctx, 16/16 free|244/12/0|
|3,3,5|all256|14/242/0|12/12, 2/0|16/16 ctx, 16/16 free|244/12/0|
|2,2,5|all256|0/256/0|0/0/0/0|16/16 ctx, 16/16 free|224/32/0|
|4,2,5|all256|6/250/0|6/4, 6/20|16/16 ctx, 16/16 free|244/12/0|
|4,3,6|heldout 16|1/15/0|1/1, 1/1|1/1 ctx, 1/1 free|15/1/0|

Aggregate: 1,040 records; contextual minimum sensor count strictly below
free in 21, tied in 1,019, and **above free in 0**.  It is strictly below
the full `w`-sensor baseline in 124 records.  Held-out/gain examples:
rule 41 at `(3,3,5)` needs 2 contextual sensors (masks 3 or 6) vs 3 free
(mask 7); decoder table bits 96 vs 720, mask bits 3, observation stream
8 vs 12 bits/window; rule 54 exact contextual 2 (mask 5) vs greedy 3;
rule 184 at held-out `(4,3,6)` needs 3 contextual sensors vs 4 free.
**Negative results:** no persistent/trajectory-count loss; gains are
sporadic (14/256, 6/256, 1/16) and absent in (2,3,4), (2,2,5); greedy
overlap-pair selection was suboptimal in 19 contextual / 9 free records
and greedy signature selection in 17 contextual / 21 free records across
sweeps, so greedy is not reliable.  Decoder/mask interface accounting:
contextual best interface bits are ≤ free in 1,040/1,040 records
(strictly lower in 971 because ring trajectories induce fewer distinct
signatures; 69 ties).
The classification unit for sensor placement remains the location count;
decoder/observation table bits are reported separately and are not
converted into sensor counts.  Exact affine GF(2) linear observability
matches exact minimum grouped sensor counts in all 65 affine
rule-sweep records (both contextual and free), including the ring rank
condition; nonlinear rules have no linear rank baseline.

### 4.2 Actuator placement

**Definition.** Choose minimum pinned block-cell actuator locations `S`;
at each step a pinned cell's next value is set to an arbitrary control bit
while unpinned cells follow their local rule.  A mask is feasible iff for
every declared initial block state `x^0 in X_0` and every boundary word in
the declared layer alphabet `B_t`, some control word drives the block to
target state `0` at horizon `h`.  The contextual environment is the
declared layer alphabet schedule `B_t` from the named ring/`ring_ext0`
reachability closure (a robust boundary alphabet; actuator-modified
endpoints are not re-coupled into exterior dynamics, recorded as scope
limit).  The uncontextual baseline uses free `B_t={0,1,2,3}`.  Exact
minimum masks are found by backward good-set DP over all boundary suffixes
and all `2^w` masks; two greedy baselines (uncovered-pair coverage,
failing-word reduction) and the affine linear controllability span
criterion are compared.  Plan accounting uses a clairvoyant open-loop plan
table `|X_0|*#words*h*|S|` bits plus a `w`-bit mask configuration and
contextual interface table.

Sweeps (7 total: 6 exhaustive 256-rule, 1 held-out 16-rule):

| w,h,N | env | rule set | ctx<free/=/ >free | greedy suboptimal ctx cov/fail, free cov/fail | affine linear exact | plan total ctx<free/=/ >free |
|---:|---|---|---:|---|---:|---:|
|2,3,4|ring|all256|0/256/0|0/0, 0/0|16/16 ctx|19/0/237|
|2,3,4|ring_ext0|all256|102/154/0|0/0, 0/0|16/16 ctx|224/0/32|
|3,2,4|ring|all256|21/235/0|36/36, 27/27|16/16 ctx|219/0/37|
|3,2,4|ring_ext0|all256|56/200/0|2/2, 27/27|16/16 ctx|219/0/37|
|3,3,5|ring|all256|0/256/0|27/27, 28/28|16/16 ctx|19/0/237|
|4,2,5|ring|all256|0/256/0|11/11, 16/16|16/16 ctx|218/0/38|
|4,3,6|ring|heldout 16|0/16/0|3/3, 3/3|1/1 ctx|1/0/15|

Aggregate: 1,552 records; contextual minimum actuators strictly below
free in 179, tied in 1,373, **above free in 0**; strictly below full
actuation `w` in 1,416.  Gains require a boundary restriction: when
`m=N-w=1` (`w=3,N=4` ring) the pair alphabet is `{0,3}` and 21/256 rules
save an actuator; `ring_ext0` saves in 102/256 at `(2,3,4)` and 56/256 at
`(3,2,4)`; ring contexts with `m>=2` spread to all four boundary pairs
and give 0 actuator gains in the swept sizes.  Concrete examples: rule 2
at `(2,3,4)` `ring_ext0` (`B=[{0,1,2,3},{0},{0}]`) needs 0 contextual
actuators vs 1 free; rule 18 at `(3,2,4)` ring (`B_t={0,3}`) needs 1
contextual actuator (mask 2) vs 2 free (masks 3,5,6), plan total 31 vs
67, full actuation plan total 47; rule 50 at `(3,2,4)` ring ties exact at
2 actuators (mask 5) but both greedy variants return 3 (suboptimal).
Brute-force verification over all control words confirmed 3,066 optimal
masks with 0 errors; affine linear controllability matches exact minima in
all 97 affine rule-sweep records (both contextual and free) and every
swept alphabet was an affine subspace (exact criterion regime).

Plan/interface accounting: contextual plan-table bits are ≤ free in all
1,552 records (strictly lower in 919, equal in 633 due to same word count
and actuator count); adding the interface table makes contextual plan
total strictly larger than free in 633 records (where actuator counts tie
and `B_t` is full, e.g., ring `m>=2`) and strictly smaller in 919 (where
actuators or boundary words are genuinely reduced).  Across sweeps,
greedy coverage/failing-word selection was suboptimal for 79 contextual
and 101 free records.  Thus actuator-count
gains survive plan-table accounting when they are real, but context pays
interface overhead in all no-gain regimes.  The plan table is a
clairvoyant open-loop table; causal feedback-policy storage is not
modeled, recorded as an open risk.

## 5. Task 3 — retained state and placement/partition choice at h=2/3

### 5.1 Retained-state mode panels (6 panels × 256 rules = 1,536 records)

Modes: `full_on_the_fly`, `full_with_env_table`, `uncontextual_quotient`,
`contextual_quotient`, `minimal_task_machine`, `response_function_table`,
`uncontextual_response_function_table`.  Configuration list:
`(2,3,4 zero final0 ring)`, `(2,3,4 zero final1 ring)`,
`(3,3,5 zero final1 ring)`, `(3,3,4 zero final1 ring)`,
`(3,2,5 all final0 ring)`, `(3,3,5 zero final1 fixed0)`.

| config | persistent-memory winners | full-description winners | ctx full desc vs uncontextual |
|---|---|---:|---:|
|2,3,4,zero,0,ring|all modes tie 186, ctx+free+MM tie 70|full on-the-fly 216, +full table 40|C<F 0, =0, >256|
|2,3,4,zero,1,ring|all modes tie 208, ctx+free+MM tie 48|full on-the-fly 216, +full table 40|0/0/256|
|3,3,5,zero,1,ring|all modes tie 156, ctx+free+MM tie 100|full on-the-fly 216, +full table 40|0/0/256|
|3,3,4,zero,1,ring|all modes tie 108, ctx+free+MM tie 92, ctx+MM only 56|full on-the-fly 216, +full table 40|C<F 163, =0, >93|
|3,2,5,all,0,ring|all modes tie 252, ctx+free+MM tie 4|full on-the-fly 254, +full table 2|0/0/256|
|3,3,5,zero,1,fixed0|ctx+MM only 216, ctx+free+MM tie 40|full on-the-fly+table 256|C<F 216, =0, >40|

Key negatives:
- The **minimal task machine ties the contextual quotient in all 1,536
  records** across every considered accounting field; there is no
  contextual cost advantage over the full behavior minimal machine.
- The **full-state on-the-fly wins `full_description_bits` in all 1,536
  records** (alone in 1,118, tied with `full_with_env_table` in 418 where
  the reachable next-state table has zero bits); no contextual quotient
  ever wins total stored bits.
- Persistent-memory-only: contextual+MM is the unique winner in 272
  records (216 in the fixed0 panel where it saves 1–3 bits, plus 56 in
  the `(3,3,4)` ring panel) and ties uncontextual in 354 records; in the
  remaining 910 all modes tie (e.g., ring configurations where
  free/contextual bits both equal full `w` or contextual bits = free bits
  due to `m>=2`).  Contextual persistent memory is never worse than free
  or full.
- Total-description vs uncontextual: fixed0 panel 216 savings because the
  interface table is only 2 bits; ring panels contextual full description
  is usually larger because the interface table (20–52 bits) dominates
  block savings (e.g., 0/256 smaller for (2,3,4) panels, 163/256 smaller
  in (3,3,4) where ring gains are largest).
- Preprocessing totals (block cell evals) for representative panels:
  `(3,3,5 zero final1 ring)`: contextual 21,822 vs uncontextual 22,116 vs
  full table 21,822 vs raw response table 139,896; fixed0 panel:
  contextual/uncontextual/full table/raw all 2,304 (single-word task).
  Runtime units remain separate: full on-the-fly uses `w` block cell
  evals/step, quotients 1 lookup/step.

Concrete held-out example: rule 77 at `(3,3,4), zero, final1, ring`
(class counts ctx `[1,2,3,3]` vs free `[1,4,7,7]`): persistent memory 3
vs free 4 vs full 4; transition+output 43 vs 185; encoder 14 vs 50;
interface 24; runtime-stored 70 vs 189; full description 84 vs 239;
minimal task machine full description 84; raw response table 100; full
on-the-fly 4.  Fixed0 held-out rule 20 at `(3,3,5)`: persistent memory 0
vs free 3 vs full 3; full description 11 vs 131; raw response table 14;
full on-the-fly 3.  Raw response table can beat the contextual quotient
in full-description bits in some restricted cases: in the `(3,3,4)` ring
panel raw is cheaper in 108/256 rules (e.g., rule 6: contextual full
description 122 vs raw response table 100, with persistent memory tied at
4, transition+output 66 vs 100 contextual/free, encoder 28, interface 24;
full on-the-fly 4).  This is recorded as a non-causal task-map baseline
nuance, not a causal machine advantage.

### 5.2 Heterogeneous placement choice at h=3

Fixed `N=5,h=3,w=2` rings; two seeded panels of 20 rings × 2 init modes ×
2 final values = 80 cases per panel; candidate focus block at all 5 ring
positions; each candidate quotient coupled-verified (32,000 coupled checks
per panel, 0 errors).  Candidates compared on persistent memory,
transition/output table, runtime-stored bits, and full description with
interface; full-state on-the-fly total is always `N=5` bits per candidate.

- `uniform_seed` (all-rule mixture): persistent-memory argmins disjoint
  0/80, contextual min < free min 0/80; transition/output argmin disjoint
  0/80; `full_description_with_interface` min improvements 0/80; cases
  where contextual full-description minimum < full-on-the-fly 0/80.
  Persistent-memory span >0 in 29/80 cases; transition/output span >0 in
  50/80; contextual full-description minimum never beats the uncontextual
  minimum (0/80), although candidates differ in full-description cost in
  50/80 cases because the 124-bit ring interface table dominates.
- `constant_mixed_seed` (40% constants `{0,255}` + 60% uniform):
  persistent-memory `ctx_min_lt_free_min` 1/80; transition/output min
  improvements 9/80 and argmin disjoint 1/80 (best free-choice regret 6
  bits); full-description contextual min improvements 0/80, free-choice
  regret positive in 1/80 with 9 bits; contextual full-description
  minimum never below full-state on-the-fly (0/80).  Concrete case ring
  index 2 (`[125,255,107,255,188]`, zero init, final1): pos 1 has
  persistent memory 3 vs free 4 (ctx argmin unique), transition/output 8
  vs 24; but contextual full description 135 vs free 20 at pos 3 and
  full-state on-the-fly 5, so the placement gain does not survive total
  accounting.

### 5.3 Homogeneous partition choice at h=3 (held-out 16 rules)

Fixed homogeneous `N=5,h=3`, 16 held-out rules × 2 finals = 32 cases;
partitions `(4,1),(3,2),(3,1,1),(2,2,1)`; each block priced against the
remaining ring; shared exterior state not double counted in block sums;
per-block interface tables reported separately.
- `persistent_bits_sum`: ctx<free min 10/32, free-choice regret best
  positive 0/32, worst positive 6/32 (9 bits total); argmin sets disjoint
  0/32.
- `block_full_region_bits_sum` (persistent + transition/output +
  encoder, no interface): ctx min < free min 31/32, argmin disjoint 6/32,
  free-choice regret best positive 6/32 (843 bits total), worst 8/32 (846
  bits).
- `total_stored_with_interface`: ctx min < free min **0/32**; free-choice
  regret positive 8/32 best (2,195 bits) / 10/32 worst (2,232 bits);
  contextual full partition total never below full ring state bits
  (`N=5`) in 0/32 cases.  Example first held-out case (final false):
  partition `(4,1)` block region 50 vs 56 free, but interface 196 makes
  total 246 >> full ring 5.

## 6. Global baseline comparison and negative conclusions

`baseline_comparison_summary` in `results.json` aggregates:

- Streaming memory (8,288 rows): response baseline matches C in
  8,288/8,288 (0 mismatches); minimal task machine cost equals C in
  8,288/8,288; contextual persistent bits save vs free in 2,335, tie in
  5,953, lose in 0; contextual full description never beats full-state
  on-the-fly (0/8,288); raw response table beats C full description in
  792 rows (restricted-alphabet non-causal task map cases).
- Retained-state panels (1,536 rows): minimal task machine ties C
  1,536/1,536; full-on-the-fly wins full description in all 1,536 (ties
  with full table in 418); contextual persistent memory is among the
  minima in all records, uniquely better than free+full in 272 and tied
  with uncontextual in 354, but never wins total storage.
- Sensor placement (1,040 rows): contextual group sensor minimum saves
  vs free in 21, ties 1,019, loses 0; affine linear observability matches
  exact minimum in 65/65 contextual and 65/65 free affine records; greedy
  overlap-pair suboptimal in 19 contextual / 9 free records, signature
  greedy in 17 contextual / 21 free records; decoder/interface bits
  never worse than free (971 strictly smaller, 69 tie).
- Actuator placement (1,552 rows): contextual minimum actuators saves vs
  free in 179, ties 1,373, loses 0; below full actuation in 1,416;
  affine linear controllability matches exact in 97/97 records (both
  contextual and free); greedy suboptimal in 79 contextual and 101 free
  coverage cases across sweeps; plan-table bits never worse than free
  (919 strictly smaller, 633 tie), but adding interface table reverses
  total plan description in the 633 tie cases (ctx total larger 633,
  smaller 919).
- Static cut/g/MPO signatures are ambiguous for contextual bit values,
  sensor minima and actuator minima across all task families; MPO ranks
  independently cross-check lane 6's rectangle time-cut ranks on rule 30
  `(2,3)` (`[4,4,4,4]`).

**Strongest defensible Round-4 lane-10 statement.** On exact finite
deterministic CA tasks at h=2/3 (held-out sizes up to `w=4,h=3,N=6`),
the full environment-restricted output-behavior minimal task machine is
exactly `C(R|E)` (8,288/8,288 streaming rows, plus 1,536 retained-state
ties); uncontextual minimization, linear observability/controllability
rank, static cut/g/MPO and full-state baselines are compared directly.
Contextual quotients yield real but sporadic persistent-memory savings
(2,335/8,288 streaming rows; 272/1,536 retained-state panel rows uniquely
better; 21 sensor and 179 actuator count improvements), but **no
contextual gain survives total table accounting against the minimal task
machine or full-state on-the-fly**: the minimal task machine ties C
everywhere, full-state on-the-fly wins total description in all 1,536
retained-state rows and all 8,288 streaming rows, and interface/encoder
tables erase or reverse many region-level savings.  The only baseline
that sometimes undercuts C in full-description bits is the non-causal raw
response-function table (792/8,288 rows), which is an offline task map and
not a causal online realization.  All results are finite-size exact
enumerations; no asymptotic claim is made.

## 7. Negative results and open risks

1. **No new operational advantage over response behavior / full state.**
   Response-function minimal task machine equals C by exact semantics;
   full-state on-the-fly wins total description everywhere tested.  This
   is the lane-level confirmation of the Round-4 response-equality
   collapse; any claimed contextual advantage must be stated in a
   specific metric (persistent bits only, or repeated-stream amortization
   not modeled here).
2. **Raw response-function table nuance.** The non-causal full response
   table is cheaper than C's full table description in 792/8,288 rows
   (small allowed alphabets, e.g., `ring_ext0`), because the quotient
   pays multi-layer transition/output/encoder bits.  It is not a causal
   realization and would still need a word-indexing mechanism; reported so
   the "total table accounting" verdict is not overstated.
3. **Actuator environment scope.** Actuator placement uses the robust
   declared boundary-alphabet schedule `B_t` rather than re-coupling
   actuator-modified endpoints into exterior dynamics; plan storage is a
   clairvoyant open-loop table, not a causal feedback policy.  A coupled
   actuator-feedback benchmark could change interface/plan accounting.
4. **Full environment table pessimism.** `interface_table_bits` charges a
   full environment transition/output table plus schedule; a local-rule
   exterior simulator or shared multi-block table could be much cheaper,
   as noted in Round 3.  Units remain separate; no memory/preprocessing/
   runtime exchange rate is claimed.
5. **Finite sizes only.** Sizes are `w<=4`, `h<=3`, `N<=6`, exact
   enumeration; no exponent or scaling law is inferred.  Ring contexts
   with `m>=2` often leave `B_t` full at these sizes so persistent-bit
   gains vanish; larger horizons/rings could alter which layer alphabets
   collapse, but no extrapolation is made.
6. **Sensor/actuator naive greedy and table units.** Greedy baselines are
   deterministic and not exact; decoder/observation stream bits and
   actuator plan bits are separate accounting layers, not the primary
   location count.  Nonlinear rules have no exact linear observability/
   controllability rank baseline; the response GF(2) span rank is only an
   upper bound and can be strict (up to 240/256 nonlinear rules).
7. **Static baseline scope.** Cut/g/MPO baselines are `E`-independent by
   construction and evaluated on declared 3-cell one-step ring cuts and
   contiguous time-slice MPO orderings; non-determination of C is
   expected and not a refutation of their static tasks.  `g` is defined
   only for the 8 pure-linear rules.

## 8. Reproduce and verify

```bash
python3 -m experiments.context4_use.run_benchmark
python3 -m pytest -q tests/test_context4_use.py
sha256sum experiments/context4_use/results.json
```

The test file checks the committed `results.json` SHA-256/byte count
against `manifest.json`, verifies source file hashes, re-derives the
response-function baseline against the quotient on held-out and h=3
cases, checks cost-component formulas, exact sensor/actuator gain and
greedy-failure examples, affine rank equalities, the action of the
response-function raw table, the full-state accounting winner, and the
MPO cross-check against lane 6's rectangle convention.
