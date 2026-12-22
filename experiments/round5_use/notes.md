# Lane 10 — Round 5 operational economics benchmark

All claims are exact finite computations unless a row explicitly says
otherwise; status labels follow the repository protocol (`proved`,
`independently reproduced`, `numerically supported`, `conjectural`,
`refuted`).  Lane-local ledger: `experiments/round5_use/claims.tsv`.
Everything here is over finite declared instances (`w <= 4`, `h <= 3`,
`N <= 6`, held-out rules and sizes listed below); **no asymptotic scaling
claim is made from these sizes**.

## 1. What is measured, shared, and charged

### 1.1 Affine shared-program storage model

Every realization `X` is priced by the exact integer affine total

```
M_X(n) = program_bits_X + n * per_instance_bits_X        (n >= 1 copies)
```

where fields are kept separate and never converted into one another:

- `program_bits`: shared once across copies — transition/output tables,
  terminal output table, all-layer or initialization encoder tables,
  environment interface maps, local-rule truth tables, or compiled
  circuit netlist bits;
- `per_instance_bits`: persistent block class state (`ceil(log2 max
  class count)`) plus external environment state bits, plus any
  per-instance tables in expanded baselines;
- `program_gates` / `per_instance_gates`: gate counts under the declared
  canonical circuit synthesis (Section 1.3), reported separately from
  bits;
- `program_compile_ops` / `per_instance_compile_ops`: exact offline
  synthesis/preprocessing operation counts;
- `runtime_ops_per_step` with a declared unit (`table_lookup`,
  `cell_rule_lookup_block_plus_env`, `gate_eval_worst_case`,
  `full_transcript_lookup`); environment update cost is reported
  separately (`runtime_env_cell_evals_per_step`).

For two affine models A and B, `core.affine_crossover` solves the exact
linear inequality and returns the smallest positive integer n where
`A <= B`, `A < B`, `B <= A`, `B < A` (or None), plus relations at n=1
and n=1000.  If state slopes tie, either one representation dominates
for all n or they tie for all n; there is no finite crossover.

An interface table for a contextual quotient is charged in its shared
program (and inside `full_description_bits`).  A full-state physical
ring baseline instead charges the local cell-rule truth tables (8 bits
per distinct rule plus mapping bits when heterogeneous), because a
physical ring simulator needs rules, not an abstract exterior table.
Raw response tables are non-causal offline task maps, not causal online
machines.

### 1.2 Boundary processes

A boundary environment is an explicit Moore generator
`E = (Q, b_E, ->, Q_0)`: state `q` emits boundary pair `b_E(q) in
{0,1,2,3}` and may move to any `q' in ->(q)`.  The environment state is
**visible externally** and charged in persistent memory
(`env_state_bits`).  For each reachable layer/env state `(t,q)`, the
process-aware task machine groups block states by equality of residual
endpoint-output transcript (and final interior if requested) over every
boundary suffix word generated from `q`.  The alphabet abstraction
baseline replaces the generated word set by the Cartesian product of
per-time projection alphabets `B_t`; for the isolation comparison it is
charged the **same** `env_state_bits` and `interface_bits` as the
process.  For every reachable `(t,q)`, process class counts are a
coarsening of the product-alphabet quotient (monotonicity), verified
layerwise.

Named processes in the benchmark:

| process | Q | Q0 | outputs | nexts | env bits | interface bits | words (h=3) |
|---|---:|---|---|---|---:|---:|---|
| `const03` | 2 | {0,1} | (0,3) | [[0],[1]] | 1 | 10 | {000,333} |
| `alt03` | 2 | {0,1} | (0,3) | [[1],[0]] | 1 | 10 | {030,303} |
| `alphabet03` | 2 | {0,1} | (0,3) | [[0,1],[0,1]] | 1 | 14 | all 8 {0,3}^3 |
| `ca_identity` | 4 | {0,3} | (0,2,1,3) | identity | 2 | 24 | {000,333} |
| `ca_complement` | 4 | {0,3} | (0,2,1,3) | bitwise NOT | 2 | 24 | {030,303} |
| `nondec03` | 2 | {0,1} | (0,3) | [[0,1],[1]] | 1 | 13 | {000,003,033,333} |
| `pairsame03` | 4 | {0,1} | (0,3,0,3) | [[2],[3],[0,1],[0,1]] | 2 | 32 | {000,003,330,333} |

`ca_identity` / `ca_complement` are exogenous two-cell exterior CAs
(rule 204 identity vs rule 51 NOT) mapping exterior state to boundary
pair `2*x1 + x2`.  `const03`/`alt03`/`alphabet03` all have the same
per-time alphabet `{(0,3),(0,3),(0,3)}`, the same Q, Q0 and
`env_state_bits=1`; only the allowed trace language differs (and
`alphabet03` has two extra allowed edges, hence 14 vs 10 interface
bits).

### 1.3 Canonical Boolean circuit synthesis

Truth tables are converted to algebraic normal form over GF(2) by the
exact Möbius transform.  Gate basis: free input wires and free
constants 0/1; 2-input AND gates for monomials of degree >= 2 (each
monomial computed once per compiled function; no submonomial sharing);
2-input XOR gates to sum output terms (`t` terms need `max(0,t-1)`
XOR gates).  Netlist description bits use the declared fixed-width
encoding

```
width = ceil(log2(max(2, n_inputs + 2 + gates)))
netlist_bits = gates*(2 + 2*width) + n_outputs*width + 2*width
```

where each gate has a 2-bit opcode and two width-bit input indices.
This is a canonical declared construction, **not** a minimal circuit
size.  Compiled minimized circuits implement all-layer encoders
(full-program convention) or initialization encoder only (runtime
convention), layer transition+output functions, terminal interior
output, and keep interface table bits separately.  Expanded whole-horizon
circuits map physical initial state + boundary word -> full transcript
and are non-causal offline task maps.

### 1.4 Hierarchical partition model

A homogeneous ring of `N = k*w` cells is partitioned into `k` contiguous
blocks.  Each block's local quotient is built with the Round 4 ring
environment (robust over all remaining-ring exterior states) with block
initial state 0 (Round 4 partition convention); local quotients are
checked by structure, minimality and allowed-rollout verification and
composed against the declared global ring trajectory through neighbour
endpoint outputs.  Shared partition program bits charge the local rule
program plus one copy of each unique block program (deduplicated by
canonical program key); per-ring state bits are the sum of block
persistent bits.  Interface tables are reported both excluded (`no
interface`, online composed simulator) and included (conservative
design-time abstraction charge).  Hierarchical DAG vs expanded-tree
program bits compare one shared local-rule node plus one shared block
definition against paying the rule+block program once per block; only
program bits are shared, per-instance state is identical.

## 2. Files, determinism, manifest, reproduction

Files in this lane:

- `experiments/round5_use/core.py` — process generators, exact
  process-aware response task machine, ANF circuit compiler, amortized
  representation builder, exact crossover helper, generalized
  sensor/actuator search, ring partition/composition/DAG analysis.
- `experiments/round5_use/run_benchmark.py` — deterministic driver for
  tasks 1–5.
- `experiments/round5_use/results.json` — generated machine-readable
  results (6,558,219 bytes).
- `experiments/round5_use/manifest.json` — SHA-256 manifest of results,
  source files and test file.
- `experiments/round5_use/claims.tsv`, `notes.md` — ledger and notes.
- `tests/test_round5_use.py` — exact unit/integration tests and manifest
  checks.

Commands from repository root:

```bash
python3 -m experiments.round5_use.run_benchmark   # ~6 s, writes results + manifest
python3 -m pytest -q tests/test_round5_use.py
```

Deterministic parameters: `SEED = 20250510`; held-out rule sample
`[20,38,57,58,75,77,78,87,92,102,118,147,178,184,187,235]` (same
deterministic held-out list used by Round 4); streaming configs: 8
sizes/initial/environment configurations up to `(w=4,h=3,N=6)`;
partition configs: 8 configs with `N in {4,6}`, `k in {2,3}`; process
configs: 6 `(w,h,init,final)` combinations; placement configs: 4
sizes.  No clock/wall-time field is stored in `results.json`; reruns
over the same exact-integer Python environment reproduce the same hash.

Recorded hashes at this commit:

- `results.json` SHA-256:
  `3e46dfe6d21e8d1cf6dbb2b38807ec5a9712eaf5522ccd42aa393373f8b9017f`
  (6,558,219 bytes);
- `core.py`:
  `cc299c18670136462ae4c690d5ca3c6147673260f0e5a57116c54af3770e2a94`;
- `run_benchmark.py`:
  `b0b28beacdf1c418bddbb9f2a4b3679dd0507af0a3d529396d97f6e8ab0d7fff`.

Exact verification totals in `results.json`:

- Task 1: 128 rows; 17,584 allowed rollout checks; 4,275 minimality
  pairs; 1,754 quotient structure checks; **0** response-baseline
  mismatches, 0 structure/minimality errors; 8 affine rule-102 rows with
  exact rank equality; 41 rows with strict GF(2) rank gap.
- Task 2: 128 rows; 768 composition checks; 1,863 quotient structure
  checks; 2,159 minimality pairs; 8,888 allowed rollout checks; **0**
  composition errors and 0 quotient errors.
- Task 3: 672 rows; 108,672 coupled rollout checks; 125,259 pairwise
  minimality checks; **0** rollout/minimality/transition errors; **0**
  alphabet-response mismatches; **0** layerwise monotonicity violations.
- Task 4: 384 rows; 13,440 sensor trajectories checked; 4,224 sensor
  masks evaluated; 460,800 actuator DP checks; 78 brute-force optimal
  actuator mask checks covering 3,360 (initial-state, word) pairs; **0**
  sensor mask errors and **0** brute-force errors.

## 3. Task 1 — amortized streaming memory across many regions

Eight held-out configs × 16 held-out rules = 128 rows.  Persistent block
bits distribution: `{0: 19, 1: 30, 2: 24, 3: 55}`.

Aggregate exact crossovers (n* = first n with strict win of A over B;
`None` = no positive n; counts over 128 rows):

| comparison (A vs B) | finite n* rows | no finite n* | n* min/max | relation at n=1 (lt/eq/gt) | relation at n=1000 |
|---|---:|---:|---:|---|---|
| shared minimized tables vs per-instance minimized tables | 128 | 0 | 2/2 | 0/128/0 | 128/0/0 |
| shared minimized tables vs shared uncontextual tables | 56 | 72 | 1/32 | 53/32/43 | 56/32/40 |
| shared minimized tables vs full-state on-the-fly | 73 | 55 | 1/110 | 16/0/112 | 73/0/55 |
| shared minimized runtime tables vs full-state on-the-fly | 73 | 55 | 1/86 | 16/0/112 | 73/0/55 |
| shared minimized tables vs full-state reachable table | 73 | 55 | 1/86 | 16/0/112 | 73/0/55 |
| shared minimized tables vs full-state circuit | 73 | 55 | 1/32 | 47/2/79 | 73/0/55 |
| shared minimized runtime circuit vs full-state circuit | 73 | 55 | 1/797 | 10/0/118 | 73/0/55 |
| shared minimized circuit vs per-instance minimized circuit | 128 | 0 | 2/2 | 0/128/0 | 128/0/0 |
| shared minimized tables vs shared minimized circuit (storage bits) | 126 | 2 | 1/1 | 126/0/2 | 126/0/2 |
| shared minimized tables vs raw response table (non-causal) | 118 | 10 | 1/43 | 102/0/26 | 118/0/10 |
| shared minimized tables vs expanded horizon circuit (64 compiled rows) | 64 | 0 | 1/1 | 64/0/0 | 64/0/0 |

Concrete held-out rows (all exact):

- `w3h3N4_zero_f0_ring`, rule 20: class counts `[1,2,2,1]`, persistent
  bits 1, transition+output 16, all-layer encoder 6, interface 24,
  `full_description_bits=48`.  Shared minimized tables `(P,s)=(46,2)`;
  per-instance tables `(0,48)`; full on-the-fly `(8,4)`; reachable full
  table `(42,4)`; full circuit `(62,4)`; uncontextual shared `(28,2)`;
  raw response table `(72,4)`; expanded horizon circuit `(16956,4)`.
  Exact crossovers: shared vs per-instance tie n=1 strict n=2; shared vs
  full on-the-fly tie n=19 strict n=20; vs reachable table tie n=2
  strict n=3; vs full circuit/raw table/expanded circuit strict n=1;
  vs uncontextual tables never wins (same state slope, larger program).
- `w3h3N4_zero_f0_ring`, rule 57: counts `[1,2,4,1]`, persistent bits 2,
  full description 61; shared `(58,3)` vs full `(8,4)` tie n=50 strict
  n=51; vs raw `(72,4)` strict n=1.
- `w3h3N5_zero_f1_ring_ext0`, rule 77: counts `[1,4,4,4]`, persistent
  bits 2, full 134; shared `(130,4)` vs uncontextual `(235,5)` already
  wins at n=1; vs full on-the-fly `(21,5)` tie n=109 strict n=110; vs
  raw `(88,5)` tie n=42 strict n=43; vs full circuit `(106,5)` tie
  n=24 strict n=25.  Runtime circuit `(721,4)` vs full circuit
  `(106,5)` tie n=615 strict n=616.
- `w4h2N5_zero_f1_ring`, rule 20: counts `[1,2,4]`, persistent bits 2,
  shared `(62,3)` vs full `(8,5)` tie n=27 strict n=28; vs raw `(52,5)`
  tie n=5 strict n=6; vs full reachable table `(18,5)` tie n=22 strict
  n=23.
- `w4h3N6_zero_f1_fixed0`, rule 20: counts `[1,1,1,1]`, persistent bits
  0, transition+output 10, interface 2, full 12; shared `(12,0)` beats
  full `(10,4)`, raw `(12,4)`, full circuit `(64,4)` and uncontextual
  `(134,3)` strictly at n=1.
- Negative regime `w3h3N5_all_f1_ring`, rule 20: persistent bits 3 = w;
  shared `(468,5)` vs full `(8,5)` never wins; rank baseline is 7 bits
  (strict upper bound).  Affine rule 102 same config has exact rank 3 and
  circuit storage win: shared table program 508 bits vs circuit netlist
  315 bits (11 gates), state 5 bits each.

**Accounting interpretation.** In 55/128 rows persistent bits equal full
width `w`, so shared minimization cannot win at any n; in the remaining
73 rows a finite crossover exists under the declared program/state
split.  Adding interface/encoder tables to the shared program shifts n*
substantially (often to 15–110); shared context vs uncontextual tables
is a genuine tradeoff (contextual shared wins at large n in 56/128 rows
but loses at n=1 in 43/128 and at n=1000 in 40/128 because interface
tables and duplicated layers can exceed the state saving).  This is both
a change of accounting and a real state-vs-program tradeoff: each row's
threshold is exact for its declared (P,s) pair.

## 4. Task 2 — simulator partition, retained state, hierarchical sharing

Eight partition configs × 16 held-out rules = 128 rows; `k in {2,3}`
blocks; all rows have unique block program count 1 (homogeneous ring);
all local quotient verification and composition checks pass.

Aggregate exact crossovers:

| comparison (A vs B) | finite rows | none | n* min/max | relation at n=1 (lt/eq/gt) | relation at n=1000 |
|---|---:|---:|---:|---|---|
| shared partition vs full-ring on-the-fly | 76 | 52 | 1/42 | 6/3/119 | 76/0/52 |
| shared partition vs full-ring table | 76 | 52 | 1/42 | 6/3/119 | 76/0/52 |
| shared partition vs full-ring circuit | 100 | 28 | 1/20 | 89/5/34 | 100/4/24 |
| shared partition with interface vs full-ring on-the-fly | 76 | 52 | 14/104 | 0/0/128 | 76/0/52 |
| shared partition vs expanded per-block tables | 128 | 0 | 1/2 | 119/3/6 | 128/0/0 |
| shared partition with interface vs expanded with interface | 128 | 0 | 1/1 | 128/0/0 | 128/0/0 |
| full-ring circuit vs full-ring table | 0 | 128 | — | 0/0/128 | 0/0/128 |

Hierarchical DAG sharing saves program bits in 128/128 rows (total
7,371 bits; expanded-tree/DAG ratio 2.0 for `k=2` and 3.0 for `k=3`,
program bits only; per-instance state unchanged).

Concrete exact rows:

- `w2h2N4_zero_f0`, rule 20: `k=2`, block states `[1,1]` sum 2, DAG
  program 20 vs expanded tree 40, interface 48 bits/block.  Shared
  `(20,2)` vs full-ring on-the-fly `(8,4)` tie n=6 strict n=7; with
  interface `(68,2)` tie n=30 strict n=31; vs expanded per-block
  `(0,26)` strict n=1.  Rule 87 collapses to 0 block bits: DAG 12,
  shared `(12,0)` vs full `(8,4)` tie n=1 strict n=2, with interface
  `(60,0)` tie n=13 strict n=14; vs expanded per-block `(0,8)` wins
  strict n=2.
- `w2h2N6_zero_f0`, rule 20: `k=3`, sum states 3, DAG 20 vs expanded
  tree 60 (ratio 3); shared `(20,3)` vs full `(8,6)` tie n=4 strict
  n=5; with interface `(316,3)` strict n=103 (308/3 not integral).
- `w3h3N6_zero_f0`, rule 20: `k=2`, sum states 2, DAG 36 vs tree 72,
  interface 124/block; shared `(36,2)` vs full `(8,6)` tie n=7 strict
  n=8; with interface `(160,2)` tie n=38 strict n=39.
- `w3h3N6_zero_f1`, rule 187: block states `[2,2]` sum 4, DAG 53 vs
  tree 106; shared `(53,4)` vs full `(8,6)` strict n=23 (45/2); with
  interface `(177,4)` strict n=85; vs expanded per-block `(0,94)`
  strict n=1.

**Negative result.** In 52/128 partition rows the summed block persistent
bits are not smaller than full ring state (`sum p >= N`), so no n* exists
at any copy count.  Charging interface tables makes every partition lose
at n=1 (`gt` 128/128) and pushes thresholds to 14–104 where state savings
exist.  Full-ring compiled circuit never beats full-ring reachable table
in storage bits.

## 5. Task 3 — temporally correlated boundary processes

Six held-out process configs × 16 rules × 7 processes = 672 rows.  Every
process row was checked against its matched per-time-alphabet product
abstraction (`B_t` projection), with matched environment state and
interface bits.

### 5.1 Memory substitution and accounting

Over the 96 rows per process (6 configs × 16 held-out rules):

| process | matched-alphabet block-bit saving distribution | positive rows (matched env) | max saving | vs zero-env alphabet block bits: lt/eq/gt |
|---|---|---:|---:|---|
| `const03` | 0:63, 1:16, 2:7, 3:10 | 33/96 | 3 | 17/16/63 |
| `alt03` | same | 33/96 | 3 | 17/16/63 |
| `ca_identity` | same | 33/96 | 3 | 10/7/79 |
| `ca_complement` | same | 33/96 | 3 | 10/7/79 |
| `nondec03` | 0:83, 1:13 | 13/96 | 1 | 0/13/83 |
| `pairsame03` | 0:71, 1:15, 2:10 | 25/96 | 2 | 0/10/86 |
| `alphabet03` | 95 zero, 1 positive | 1/96 | 1 | 0/1/95 |

Matched-persistent-memory savings are positive in the same rows as block
bit savings (interface/state matched), with min 0 and max 3 bits.  Against
an alphabet abstraction charged **zero** environment state, the
environment state cost offsets savings in many rows: for 1-state-state
DFAs `const03`/`alt03`, process total persistent memory is lower in only
17/96 rows, equal in 16, higher in 63; for 2-bit CA embeddings lower in
10/96, equal 7, higher 79.  Known-initial-state (`init=0`) at `w=3,h=3,
final=false`: 216/256 rules have block bits 0 under deterministic
processes vs 1 under alphabet product (env state 1 bit then exactly
offsets the block saving against zero-state abstraction).

Held-out exact rows:

- `w3h3_init0_f0`, rule 20, `const03`: block 0 bits, env 1, program 22,
  full 23; alphabet product block 1 bit, program 32, full 34;
  process shared `(22,1)` beats alphabet `(32,2)` strictly at n=1.
- `w4h2_initall_f0`, rule 57, `const03`: block 3 bits (< alphabet product
  4), program `(234,4)` vs alphabet `(210,5)`: exact crossover tie n=24,
  strict n=25 (program larger, state smaller); `full_description_bits`
  is 238 vs alphabet 215 (negative full-description savings), and
  persistent memory saving vs matched alphabet is 1 bit, while process
  total 4 equals zero-env alphabet block bits 4.
- `w4h3_initall_f0`, rule 57: `const03` vs `alt03` have identical block
  bits 4 and identical env/interface bits, but full description 455 vs
  491 (program 450 vs 486) from different transition/encoder tables.

### 5.2 Same per-time alphabets, different trajectory languages

Pairwise held-out comparisons (same Q/Q0/env state/interface for
`const03` vs `alt03` and `ca_identity` vs `ca_complement`): full
description differs in 40/96 rows for each pair.  Exhaustive search over
all 256 rules (verification off for speed) finds:

- `w=3,h=3,init=0,final=false`: 216/256 rules have deterministic/CA
  block bits < alphabet product bits (alphabet03 branching: 0/256),
  and 0 rules differ between const03 and alt03 or between CA identity
  and complement at this width/horizon.
- `w=4,h=2,init=all,final=false`: 24/256 rules have any process block
  bits < matched alphabet product (block 2 vs 3 or 4); 0 differ between
  const/alt or CA pair.
- `w=4,h=3,init=all,final=false`: **12/256** rules differ between
  `const03` and `alt03` block bits, **12/256** differ between CA
  identity and complement, and process block bits < matched alphabet
  product in `const03`/`ca_identity` 16/256, `alt03`/`ca_complement`
  12/256, `alphabet03` branching 4/256 (alphabet product block bits 4).
  Examples: rule 2 gives `const03` block 3 < alphabet product 4; rule 10
  gives `const03` block 4 vs `alt03` block 3; rule 35 reverses; rule 57
  matches held-out witness.

### 5.3 Rank baseline and negative table result

GF(2) response-span rank is never below persistent bits (0 rows with rank
< persistent across 672 process rows and 128 streaming rows).  It matches
class counts in 239/672 process rows and is a strict upper bound in
300/672 process rows (strict streaming gap in 41/128 rows); affine rule
102 matches exactly in all 8 streaming and all 42 process rows.  Thus
GF(2) rank is not an exact nonlinear predictor.

Per-`(t,q)` process tables can duplicate transition/output/encoder rows
across environment states, so process program bits can exceed the
product-alphabet program even when block persistent bits are lower.
Across 96 `const03` rows: process vs matched alphabet shared storage has
finite crossover in 53 rows (n*=1 in 51, n*=4 in 1, n*=25 in 1); relation
at n=1 is lt51/gt43/eq2, and at n=1000 is lt53/gt41/eq2.  The
full-description savings distribution includes many negative values due
to this table duplication.  This is a real accounting limitation of the
per-`(t,q)` table convention, not a failure of monotonicity of block
state counts.

## 6. Task 4 — sensor and actuator placement under correlated processes

Four held-out placement configs (`w in {3,4}`, `h in {2,3}`, all initial
states) × 16 rules × 6 processes = 384 rows.  Exact minima over all
sensor masks and all pin-actuator masks; brute-force verification of 78
optimal actuator masks on witness rows (3,360 pairs) has 0 errors.

### 6.1 Witnesses

- Sensor witness (held-out rule 57): at `w3h3`, sensor minimum is **2**
  under `const03`, `alt03`, `ca_identity`, `ca_complement`, `nondec03`
  vs **3** under `alphabet03`; chosen masks 3 (bits 0,1) vs 7; decoder
  bits 48 vs 192; word counts 2 vs 8.  At `w4h2`, `alt03` and
  `ca_complement` need **3** sensors (mask 11) vs **4** for `const03`
  (mask 15); decoder bits 124 vs 188/124.  At `w4h3`, deterministic/CA
  processes need 2 vs alphabet 3.
- Actuator witnesses (held-out): at `w3h3` rules 57/77/78/92 need **1**
  actuator under `alt03`/`ca_complement` (mask 2, plan bits 48) vs **2**
  under `const03`/`ca_identity` (mask 5, plan bits 96) and
  `alphabet03` (plan bits 384).  Rule 178 reverses: `const03`/`ca_identity`
  need 1 (plan 48) vs `alt03`/`ca_complement`/`alphabet03` need 2
  (plan 96/384).  At `w4h3`, rule 20 reverses similarly (1 for
  const/identity vs 2 for alt/complement/alphabet).

### 6.2 Aggregates and accounting

- Sensor count differs across processes in 3 held-out witness rows;
  actuator count differs in 13.  Correlated processes never require more
  sensors or actuators than `alphabet03` branching (0 `gt` rows for all
  five deterministic/correlated processes): sensor `lt` 2–3, `eq` 61–62;
  actuator `lt` 4–10, `eq` 54–64.
- Full-observation/full-actuation baselines: sensor minimum < `w` in
  121/384 rows (by process 19–21/64); actuator minimum < `w` in
  372/384 rows (62/64 per process).
- Actuator open-loop plan program bits are smaller for true processes
  (e.g. 48 vs 384 for rule 57 `w3h3`); shared plan program beats
  alphabet-per-instance plan at n=1 in all 64 rows per process.  Sharing
  the same plan program across identical copies ties per-instance tables
  at n=1 and wins strictly at n=2 in all rows (sensor and actuator).
- Sensor count and observation-stream bits (`k*(h+1)`) are kept separate
  from stored decoder/mask program bits; actuator plan is a clairvoyant
  open-loop table, not a causal feedback policy.

## 7. Task 5 — compiled programs and hierarchical sharing summary

From 128 streaming rows (canonical ANF synthesis):

- Minimized circuit netlist bits are **smaller** than minimized table
  program bits in only **2/128** rows: both affine rule 102 all-init
  rows (`w3h3N5_all_f1_ring`: table program 508 vs circuit netlist 315,
  11 gates; free counterpart 456 vs 263).  They are larger in 126 rows.
- Expanded whole-horizon circuit netlist bits are larger than minimized
  table program bits in **64/64** compiled rows (e.g. rule 20
  `w3h3N4_zero_f0_ring`: 16,956 vs 46; rule 57: 46,984 vs 58; rule 77
  ring_ext0: 96,540 vs 130).  Expanded circuits are non-causal maps.
- Shared minimized circuit ties per-instance minimized circuit at n=1
  and wins strictly at n=2 in all 128 rows.
- Gate counts range 0..261 (sum 6,660); circuit compile operations
  97,418; online worst-case gate evaluations 0..93.  Running the same
  numeric comparison against full-state cell-rule lookups gives
  gt112/lt13/eq3 rows, but gate evaluations and cell-rule lookups are
  different units, not exchanged.
- Hierarchical partition DAG sharing saves 7,371 program bits over 128
  rows, ratio 2.0 (`k=2`) and 3.0 (`k=3`) on program bits only; this is
  an achieved finite ratio at `k<=3` blocks, not an asymptotic
  compression claim.

## 8. Negative results, scope limits, and open risks

1. **Finite sizes only.** `w<=4, h<=3, N<=6`, held-out 16-rule sample;
   exact threshold n* values are not asymptotic constants.  No exponent
   or scaling law is inferred.
2. **Accounting is convention-dependent.** Shared program bits exclude
   per-instance tables; full-state baselines charge physical cell rules
   while contextual quotients charge abstract environment interface
   tables; raw response tables are non-causal.  Changing sharing or
   interface accounting changes P, s, and n*.  Both interface-included
   and interface-excluded partition thresholds are reported.
3. **Visible environment state.** The process-aware model exposes the
   Moore state `q` externally and charges `env_state_bits`; deterministic
   processes can therefore reveal future boundary inputs, making zero
   block memory for a known initial state a valid extreme.  Hidden-state
   environments or output-driven ring coupling with temporal correlations
   are not modeled in Task 3; Task 3 uses robust alphabet projections for
   ring tasks, and a coupled output-driven temporal quotient is an open
   extension (lane 4/8 may address it).
4. **Per-`(t,q)` table duplication.** Process-aware tables duplicate
   transition/output/encoder rows across environment states; this can
   make process full descriptions/programs larger than product-alphabet
   tables despite fewer block states.  A state-dependent encoder/table
   sharing convention could lower program bits and shift crossovers.
5. **Circuit synthesis is canonical, not minimal.** ANF with no
   submonomial sharing and a fixed-width netlist encoding; gate counts
   and netlist bits are exact for this declaration only.  Expanded
   circuits are offline task maps, not causal online machines.
6. **Partition scope.** Partition configs use block initial state 0 (the
   Round 4 partition convention); composition is verified on the declared
   all-zero global trajectory plus robust local quotient rollouts over all
   allowed exterior words.  All-init local quotients would be larger
   (`p=w` negative regimes observed in streaming all-init configs).
7. **Placement scope.** Sensor count and observation-stream bits are
   separate from stored program bits; actuator plan is an open-loop
   clairvoyant table; no causal feedback policy or larger-size scaling is
   claimed.  Greedy placement was not benchmarked as a baseline here
   (Round 4 already reported greedy suboptimality).
8. **Rank baseline.** GF(2) response-span rank is an upper bound, not an
   exact nonlinear predictor (strict gaps in 41/128 streaming and
   300/672 process rows); affine equality holds only for the pure affine
   rules (rule 102 here).

## 9. Reproduce and verify

```bash
python3 -m experiments.round5_use.run_benchmark
python3 -m pytest -q tests/test_round5_use.py
sha256sum experiments/round5_use/results.json experiments/round5_use/manifest.json
```

The test file checks the committed results hash/byte count and source
hashes against `manifest.json`, re-derives the exact small ANF circuit
counts, verifies the affine crossover formula, recomputes held-out
streaming rows, partition composition/DAG examples, correlated-process
witnesses/monotonicity and rank bounds, placement sensor/actuator
witnesses with brute-force actuator verification, compiled-program
summary values, and the claims ledger format/status labels.
