# Round 7B lane 2 — Clock-free observation and control interfaces

Scope owner: `experiments/round7b_observe/`, `tests/test_round7b_observe.py`.
All evidence is exact finite enumeration, exact reachability/partition
refinement, bitmask arithmetic, or exhaustive rollout verification on the
declared small instances.  No floating point, randomness, SVD, wall-clock
timestamp, or asymptotic extrapolation is used.  Status labels follow
`claims.tsv`: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.

Files owned by this lane:

- `experiments/round7b_observe/core.py` — block/ring conventions, event
  interface (`READ/VALUE`, `WRITE`, `READY/TICK`, `END`, optional `PHASE`),
  observation restrictions, event-run records, wall-clock duration separation,
  trajectory pools, ring event feedback environment and its global-ring
  equivalence verifier.
- `experiments/round7b_observe/observation.py` — fixed sensor-channel search,
  timed per-epoch sensor schedule search, nonadaptive individual observation
  baseline, exact adaptive event-query minimax solver and policy-tree verifier.
- `experiments/round7b_observe/control.py` — observation maps (END events vs
  sensor READ events), layered free-clock policies, time-invariant `K`-state
  controllers, clairvoyant open-loop plan baseline, non-causality conflict
  detector, exact mask searches and exhaustive policy replay.
- `experiments/round7b_observe/quotients.py` — layered residual quotients,
  minimal time-invariant Moore quotient with shortest distinguishing words,
  explicit-clock recovery (external phase port and internal phase state).
- `experiments/round7b_observe/run_experiments.py` — deterministic driver
  writing `results.json` and `manifest.json`.
- `experiments/round7b_observe/claims.tsv`, `notes.md` — ledger and notes.
- `tests/test_round7b_observe.py` — 10 exact tests including manifest hashes,
  re-derived witnesses, inequalities, and all-configuration verification.

Reproduction from repository root:

```bash
python3 -m experiments.round7b_observe.run_experiments   # ~32 s, writes results + manifest
python3 -m pytest -q tests/test_round7b_observe.py        # 10 tests, ~0.3 s
sha256sum experiments/round7b_observe/results.json
```

Committed hashes at this round:

- `results.json` SHA-256:
  `0e8948470a1803f3ff33a4a25a1c4e7783785ecb0c37ef3d970dc385017f6467`
  (1,369,647 bytes);
- source SHA-256 recorded in `manifest.json`:
  `core.py` `325ba51749b66bbf6654acf41b3e4072f8bb7d06ea8180edc8de334e70fe7054`,
  `observation.py` `7302408d1e79d8b4dd9d2e4e7d823b46d84d4ee5fc1226d033712107d193ebe8`,
  `control.py` `84483ed8578fa9af2f57e410393e2f59d2aa34c7a896485c5d926a81cdf0218c`,
  `quotients.py` `0f58358fecc22950d218eaaadc9da307c5acff179eca983001d72af784497e07`,
  `run_experiments.py` `3aca3995b463cde47ddcfc2b8c4a6f24e7c0cf7fc2ca827a410a255787e5d3fe`.

No result-affecting wall-clock field or random seed is used; all enumeration
orders are deterministic.

---

## 1. Declared model and cost units

### 1.1 Event interface (no free time index)

A region is a finite event transducer with block state `x in {0,1}^w` and
interface state consisting only of pending next-state overrides.  The input
event alphabet is:

- `READ(i)` — sensor request; immediate output `VALUE(i, x_i)` (state
  unchanged; only channels allowed by the observation restriction are legal);
- `WRITE(i,v)` — actuator event; records an override of cell `i` for the next
  `TICK` (only declared actuator pins are legal);
- `READY` followed by `TICK(b)` — handshake and explicit CA step event with
  boundary pair `b = 2*L + R in 0..3`; the block performs
  `F(x,b)` and applies pending overrides on the written pins; pending writes
  are cleared;
- `PHASE(t)` — optional explicit clock-port event; counted separately and
  never silently assumed.

Output events are `VALUE(i,v)` and `END(e)` where `e = 2*x_0 + x_{w-1}` is
emitted at reset (epoch 0) and after every `TICK`.  A run with horizon `h`
contains exactly `h` `TICK` events; `horizon_ticks = h` is an event count, not
a duration.  The transition function is time-invariant: no global layer index
enters `event_step`.  Policies and quotients either use the ordered event
history or must store phase in charged state/events.

**Event count vs wall-clock time.**  An `EventRunRecord` records physical input
and output events, observed output events after the restriction filter,
`reads`, `writes`, `ready_events`, `clock_events`, `tick` horizon and
`wallclock_modeled = False`.  `assign_wallclock_durations` attaches positive
per-event durations with no effect on behavior: in the committed demo the same
rule-1 `end_left` run has physical event count 9, horizon 2, and two duration
assignments with totals 9 and 45 but identical observed output events and
identical horizon.  Conversely, `end_left` and `sensor0` policies on the same
run/horizon have identical horizon 2 but different physical event counts
(9 vs 13), observed counts (3 vs 2), and READ counts (0 vs 2).  Horizon,
interaction event count and wall-clock duration are therefore three separate
quantities.

### 1.2 Observation restriction

`ObservationRestriction(visible_end, end_map, allowed_channels,
read_quota_per_epoch)` is a time-invariant filter on interface events:

- `visible_end` hides or exposes `END(e)` events;
- `end_map: {0,1,2,3}->labels` coarsens endpoint event labels (e.g.
  `(0,0,1,1)` exposes only the left endpoint bit);
- `allowed_channels` restricts which `READ(i)` events are legal;
- `read_quota_per_epoch` bounds READ events between two TICK events counted in
  events (not a wall-clock rate).

The timed/free-clock baselines instead allow per-epoch masks `m_0..m_h`,
per-epoch spacetime observation subsets, or per-epoch policy tables; their
free phase index is uncharged exactly in the baseline and must be paid by
phase state or `PHASE` events in the clock-free model.

### 1.3 Resources kept separate (never scalarized)

- **sensor channels**: distinct READ channel locations (a channel is charged
  once, regardless of read count);
- **query events**: worst-case number of READ events used by an adaptive
  policy;
- **actuator channels**: distinct WRITE pin locations;
- **policy persistent state bits**: `ceil(log2 K)` for a time-invariant
  controller;
- **policy table bits**: `entries * ceil(log2(action options))` for layered
  and `entries * (ceil(log2 K)+ceil(log2(action options)))` for transducers;
- **clock cost**: phase events/payload bits for an external `PHASE` port, or
  phase-state bits/states for an internal counter;
- **event counts**: physical input+output events, observed output events,
  reads, writes, READY/TICK events;
- **environment state bits**: ring exterior bits are environment state, not
  region memory.

No memory/preprocessing/runtime exchange rate, energy, or physical time cost
is asserted.

---

## 2. Exact certificates and baselines

### 2.1 Cross-checks against Round-4 `context4_use`

- Fixed hidden-END sensor channels on all 256 rules, `w=2,h=2` free boundary:
  equals `context4_use.core.sensor_search` exact grouped minimum in
  256/256 rules (0 mismatches).
- Ring coupled trajectories `w=2,N=3,h=2`, all 256 homogeneous rules: equals
  `context4_use.core.sensor_search` on `ring_trajectories` in 256/256 rules
  (0 mismatches).
- Clairvoyant open-loop actuator masks on all 256 rules, `w=2,h=2` free
  boundary: equals `context4_use.core.actuator_search` exact minimum in
  256/256 rules (0 mismatches).
- All 0-mismatch checks are re-run by the tests.

### 2.2 Event ring feedback equals global periodic ring

For `N = w + m` cells with block positions `0..w-1`, exterior state `q` on
positions `w..N-1`, the environment transducer consumes the region's `END(e)`
event (`e = 2*x_0 + x_{w-1}`), emits `TICK(b(q))` with
`b = 2*q_{m-1} + q_0` (for `m=1`, pairs are exactly `{0,3}`), and updates
`q` from `(q,e)` using only endpoint bits.  It has no layer index.

`verify_ring_event_protocol` compares every global initial state for `h`
rounds against the global periodic ring evolution (boundary event, block
state, exterior state):

- all 256 homogeneous rules `w=2,N=3,h=2`: 4,096 checks, 0 mismatches;
- 16 held-out rules `w=3,N=4,h=2`: 512 checks, 0 mismatches;
- three heterogeneous cases (`[30,110,90]`, `[18,45,210,7]`,
  `[51,204,15,102]`): 80 checks, 0 mismatches;
- total 4,688 checks, 0 mismatches.

### 2.3 Layered vs clock-free vs explicit-clock quotients

`layered_quotient` partitions states at each layer `t=0..h` by residual
END-event output sequences for every allowed boundary suffix word (free clock
phase).  `time_invariant_quotient` computes the minimal time-invariant Moore
quotient of the region under boundary events (unbounded behavioral
equivalence), verifies exact output replay on all states and boundary words up
to horizon `h`, and certifies minimality by BFS shortest distinguishing word
for every pair of distinct blocks.  `explicit_clock_recovery` re-verifies
both an external `PHASE` port machine and an internal `(phase,class)` machine
on all states and boundary words.

Totals over four sweeps (`w2h2` all 256, `w3h2` held-out 16, `w3h1` all 256,
`w4h1` all 256): 208,896 output replay checks with 0 mismatches, 0 transition
errors, 0 output-label errors, 34,675 block pairs with 0 distinguishing
failures, and 208,896 explicit-clock recovery replay checks with 0
mismatches.

### 2.4 Policy verification on all configurations

- Free-control sweeps (256 rules × 3 observation maps) verify every optimal
  layered and K=1 policy on all 64 configurations (`2^w` initial states × `4^h`
  boundary words): 98,304 runs, 0 mismatches.
- Ring-control sweep (256 homogeneous rules, `w=2,N=3,h=2`) verifies every
  optimal layered and K=1 policy on all 8 global initial states: 4,096 runs,
  0 mismatches.
- Witness policies: 344 further runs, 0 mismatches; clairvoyant plan entries:
  64 plans verified, 0 mismatches.
- Query witness policies: 128 trajectory replays across the two restriction
  variants (64 configurations each), 0 mismatches; worst-case READ events
  match the minimax value.
- Sensor optimal masks and timed schedules: 393,216 free + 6,144 ring
  trajectory-epoch signature checks, 0 ambiguities.

---

## 3. Results

### 3.1 Minimal sensor channels, timed schedules, observation restriction

Free event words, `w=2,h=2`, hidden endpoint events, all 256 rules:

- fixed channel minimum distribution: `1` sensor in 8 rules, `2` in 248;
- timed per-epoch mask schedule minimum max simultaneous ports: `1` port in
  10 rules, `2` in 246;
- **timed ports strictly beat fixed channels in 2/256 rules (51, 204)**;
  equals in 254, never worse.

**Witness W_TIMED_SENSOR_PORTS (rule 51, free events, hidden END):** fixed
channels minimum 2 (mask `3`), timed free-clock schedule `[0,1,2]` (no read at
epoch 0, cell 0 at epoch 1, cell 1 at epoch 2) achieves max **1 simultaneous
port**, union 2 cells, 4 unique signatures, 0 ambiguous pairs on all 64
trajectories.  The saving requires phase: internal phase state 3 epochs / 2
bits; routing schedule 3 entries / 6 bits encoding cell indices; or external
phase port 2 events after reset (3 including initial), 2 bits per event
(4 bits after reset).  The fixed 2-channel implementation uses no clock.
Therefore the port reduction is an interface-cost tradeoff, not a free
reduction in hardware channels.

**Observation restriction (w=2,h=2 free, all 256 rules):**

| restriction | fixed channel minimum distribution | timed max-port distribution | versus hidden fixed |
|---|---|---|---|
| hidden `END` | `{1:8, 2:248}` | `{1:10, 2:246}` | — |
| `END` left-bit only | `{0:4, 1:252}` | `{0:4, 1:252}` | lower in 252, equal 4, higher 0 |
| `END` right-bit only | `{0:4, 1:252}` | `{0:4, 1:252}` | lower in 252, equal 4, higher 0 |
| visible `END` | `{0:256}` | `{0:256}` | lower in 256 |

At `w=2` a visible endpoint event is the full block state, so zero sensors are
needed.  For held-out `w=3,h=2` free events, hidden fixed minimum is
`{1:1,2:2,3:13}`, visible is `{0:2,1:14}`; **W_VISIBLE_END_EVENTS (rule 20)**
drops from 3 sensors (mask 7) to 1 (mask 2).  Timed ports beat fixed channels
in 2/16 held-out hidden records and 0/16 visible records; individual
observation minima equal timed max ports in 11/16 hidden free, 10/16 hidden
ring, and 16/16 visible.

**Feedback sensor gain:** ring `w=2,N=3,h=2` hidden fixed distribution
`{1:26,2:230}`; versus free hidden fixed: lower in 18/256, equal 238, higher
0.  **W_RING_SENSOR_FEEDBACK (rule 27):** one ring sensor (mask 2) vs two free
sensors, verified on all 8 ring global trajectories vs all 64 free block
trajectories.  Ring vs free timed ports: lower 76, equal 180, higher 0.

### 3.2 Minimal queries (adaptive READ events) and timed baselines

Free `w=2,h=2`, full initial set, all 256 rules:

- hidden `END`: adaptive worst-case READ events = 2 for all 256 rules;
  nonadaptive individual observations = 2 for all 256 (adaptive <
  nonadaptive in 0); adaptive READ events exceed fixed sensor channels in
  8/256 rules (those with 1 fixed channel), equal in 248;
- left/right coarsened `END`: adaptive and individual drop in all 256 rules
  (1 query in 252 rules, 0 in 4);
- visible `END`: adaptive and individual are 0 in all 256 rules.

**Witness W_ADAPTIVE_QUERY (rule 20, `w=3,h=2`, initial states
`{0,1,3,4}`, free event words, 64 configurations):**

| restriction | adaptive READ events | timed nonadaptive individual obs | fixed channels |
|---|---:|---:|---:|
| hidden `END` | **2** | **3** | 2 (mask 6) |
| `END` left-bit only | **1** | **2** | 2 (mask 6) |

The optimal adaptive tree is verified on all 64 configurations with 0
mismatches; hidden has 8 nodes / 4 leaves, worst 2 reads; left-coarsened has
11 nodes / 6 leaves, worst 1 read.  The hidden tree reads cell 0 at epoch 0;
outcome 0 reads cell 2 at epoch 0, outcome 1 proceeds to epoch 1 and reads
cell 1.  Per-epoch READ quota is an event-count restriction: hidden with quota
1/epoch is **infeasible** within `h=2`, quota 2 gives minimum 2; left-coarsened
with quota 1/epoch stays feasible with minimum 1.

Held-out `w=3,h=2` full initial set: adaptive equals nonadaptive in 16/16
rules for hidden, left, and visible restrictions; adaptive READ events exceed
fixed channel count in 3/16 hidden records (rules 75, 102, 118; e.g. rule 102:
3 queries vs 1 fixed channel), confirming that sensor channels and query
events are incomparable resource units.

### 3.3 Minimal actuators: online event policy vs free-clock layered vs clairvoyant plan

Free event words, `w=2,h=2`, target `0`, all 256 rules:

| observation | clairvoyant min distribution | layered min distribution | K=1 min distribution | clair<layered | layered<K1 |
|---|---|---|---:|---:|---:|
| visible `END` (full state for w=2) | `{0:1,1:112,2:143}` | `{0:1,1:52,2:203}` | `{0:1,1:32,2:223}` | 60, eq 196, gt 0 | 20, eq 236, gt 0 |
| `READ` cell 0 | same | `{0:1,1:48,2:207}` | `{0:1,1:27,2:228}` | 64, eq 192, gt 0 | 21, eq 235, gt 0 |
| coarsened `END` left bit | same | `{0:1,1:48,2:207}` | `{0:1,1:27,2:228}` | 64, eq 192, gt 0 | 21, eq 235, gt 0 |

All inequalities have 0 violations: clairvoyant ≤ online layered ≤
time-invariant K=1; full observation layered ≤ sensor-0 layered; and the
coarsened-END-left and sensor-0 observations (identical one-bit observation
tables) give identical actuator counts in 256/256 rules.

**Witness W_CLAIRVOYANT_NONCAUSAL (rule 18, visible `END`, mask `{0}`):**
clairvoyant plan is feasible with **1 actuator** (64/64 pairs covered, plan
table 128 bits), but the same mask is impossible for an online layered policy
(and for K=1); online minimum is **2 actuators** (mask 3, verified on 64
configurations).  The plan uses the future boundary word: at epoch 0, with
identical observation history `[0]` (same `x0=0`), it chooses action 0 for
words `(0,0),(0,2)` and action 1 for `(0,1),(0,3)` (4 conflict groups total).
This certifies that `forall(word) exists(plan)` is strictly weaker than
`exists(causal event policy) forall(word)`.

**Witness W_CLOCK_LAYERED_VS_K1 (rule 1, mask `{0}`, sensor 0 and
coarsened END-left variants):** free-clock layered policy uses **1 actuator**
(masks 1 or 2), time-invariant K=1 needs **2 actuators** (mask 3), and K=2
with **1 actuator** succeeds with 2 controller states, 1 persistent bit;
bounded `K<=2` search checked 245 tables total (4 K=1 tables plus 241 K=2
tables) before the first success (K=2 table space 256).  Both optimal layered
and K=2 policies are verified on all 64 configurations, 0 mismatches.
Accounting for h=2:

- layered free-clock: persistent 0 bits, action layers 2, table 4 bits;
  internal phase counter for action layers 1 bit; explicit phase port = 2
  events × 1 bit = 2 payload bits;
- time-invariant K=2: persistent 1 bit, table 8 bits, no clock port;
- K=1 with 2 actuators: persistent 0 bits, table 4 bits, 2 actuators.

Same one-bit observation, different interface events: for `x0=0`, word `(0,0)`
the coarsened `END` implementation has physical events 9, observed 3, READ 0,
WRITE 2, END events 3; the `READ` sensor implementation has physical 13,
observed 2, READ 2, WRITE 2, hidden END physical 3; both have horizon 2 and
reach target 0.

**Ring feedback control (`w=2,N=3,h=2`, visible full block endpoints, all 256
homogeneous rules):**

- ring K=1 minimum distribution `{0:10,1:38,2:208}`; ring layered
  `{0:10,1:77,2:169}`;
- ring vs free K=1: lower 18, equal 238, higher 0;
- ring layered vs free layered: lower 39, equal 217, higher 0;
- ring layered vs ring K=1: lower 39, equal 217, higher 0;
- ring K=1 vs `context4_use` robust-`B_t` clairvoyant baseline: lower 9,
  equal 181, higher **66**;
- ring layered vs robust-`B_t` clairvoyant: lower 9, equal 220, higher 27.

**Witness W_RING_FEEDBACK_ACTUATION (rule 6):** coupled ring event feedback
reaches target 0 from all 8 global initial states with **0 actuators**
(verified 8/8), while free event boundary requires K=1 2 actuators, layered 1,
and clairvoyant plan 1.  Coupled feedback is strictly more restrictive than
the independent robust layer alphabet.  **Witness W_RING_CLOCK_LAYERED_VS_K1
(rule 1, ring sensor 0, mask 1):** ring layered 1 actuator vs ring K=1 2;
ring K=2 succeeds with 1 actuator (245/256 tables, verified on 8 global
states, 0 mismatches).

### 3.4 Quotients: free-clock layered vs time-invariant vs explicit clock

| sweep | rules | p_inf > max layered classes | p_inf == max | bit gap (p_inf bits > free-clock bits) |
|---|---:|---:|---:|---:|
| free `w=2,h=2` | 256 | 0 | 256 | 0 |
| held-out `w=3,h=2` | 16 | 0 | 16 | 0 |
| free `w=3,h=1` | 256 | 22 | 234 | 0 (state count gap only at 3 bits) |
| free `w=4,h=1` | 256 | 140 | 116 | **16** |

**Witness W_CLOCK_QUOTIENT_GAP (rule 15, `w=4,h=1`, free boundary events):**
layered class counts `[8,4]` (max 8 → free-clock persistent bits **3**),
time-invariant quotient **16 classes → 4 bits**; refinement iterations 2; all
120 block pairs separated by explicit shortest words (0 failures, max word
length 2); time-invariant replay 128 checks, 0 mismatches; layered 0
transition/output errors and 0 replay mismatches.  Explicit-clock recovery is
verified on all 128 state-word replay checks for both implementations:

- external `PHASE` port: persistent 3 bits (same as free-clock layered),
  1 phase event after reset (2 including initial), 1 phase bit per event,
  payload 1 bit after reset / 2 including initial; 0 mismatches;
- internal phase state: exact 12 reachable `(phase,class)` states → 4 bits,
  0 clock events; 0 mismatches.

So the free-clock layered model needs 3 bits where a clock-free time-invariant
realization needs 4; charging an explicit clock recovers the layered behavior
exactly, either with 3 region bits plus 1 phase event-bit or 4 internal
state bits (12 states).

**Observation restriction in the quotient (`w=2,h=2`, all 256 rules):** with
coarsened endpoint events the class distributions shrink: identity
`{4:256}`, left-bit `{2:16,3:36,4:204}`, right-bit `{2:16,3:36,4:204}`,
constant `{1:256}` for both free-clock max and time-invariant classes; no
strict p_inf > max-layered gap appears in this sweep (rule 30 illustration:
identity `[4,4,4]`, left `[4,3,2]`, constant `[1,1,1]`; time-invariant left
remains 4 classes).

---

## 4. Strongest objection, negative results and scope limits

1. **No clock gain when observation/environment are time-invariant.**  For
   `w=2,h=2` free events, time-invariant quotient classes equal max layered
   classes in all 256 rules, and fixed sensor channels are already
   time-invariant; the clock-free model coincides with the layered baseline
   in those slices.  All observed separations require either restricted
   initial sets/observation visibility, time-indexed schedules/policies, or
   feedback dynamics.
2. **Timed schedule port reductions are not hardware-free.**  The 2/256
   one-port witnesses reuse one read port across epochs; implementing them
   clock-free needs 2 fixed channels or a phase state/event port whose cost is
   reported.  We do not claim fewer physical channels without that charge.
3. **Adaptive queries are not uniformly better than nonadaptive observations
   or sensor channels.**  On full initial sets at `w=2,h=2` adaptive equals
   nonadaptive in all 256 rules; adaptive READ-event counts exceed fixed
   channel counts in 8/256 `w=2` rules and 3/16 held-out rules because each
   repeated read is a new event while a fixed channel is charged once.
   Strict adaptivity gains appear only with restricted initial sets and/or
   coarsened `END` events (rule-20 witness).
4. **Clairvoyant plan and robust-`B_t` baselines are different policy
   classes.**  Clairvoyant plans beat causal online policies in 60–64/256 free
   rules; the robust clairvoyant baseline beats causal ring policies in
   66/256 K=1 and 27/256 layered rules while coupled ring policies beat it in
   9/256.  No single baseline dominates; quantifier order (future word,
   initial state, observation restriction) must be stated explicitly.
5. **Finite sizes only.**  Sweeps are `w<=4`, `h<=2`, `N<=4` (plus small
   witnesses); no exponent, scaling law or unbounded storage claim is made.
6. **Policy search caps.**  K=1 sweeps are exhaustive over all masks and
   action tables on the swept sizes; K=2 certificates are exhaustive only
   over the declared `K<=2` cap on the rule-1 one-bit observation witnesses
   (O=2, 245 total tables checked under the K<=2 cap).  We do not claim
   minimal K beyond K=2 for the full-observation O=4 cases (where K2
   enumeration would be 4^8 tables and was not run in the committed sweeps).
7. **Ring event model scope.**  `ring_exterior_update` requires `w>=2` (the
   endpoint event carries cells `0` and `w-1`); `w=1` rings, arbitrary
   non-contiguous block positions and unbounded rings are not covered.
   Blocking/quiescence/fairness of asynchronous protocols are delegated to
   lane 1: our event protocol is finite-horizon deterministic request/response
   with environment nondeterminism, and models no event durations or
   concurrency between pending events.
8. **Quotient minimality scope.**  Time-invariant minimality is verified by
   explicit distinguishing words for every pair of blocks on the swept finite
   state spaces; the layered quotient is a finite-horizon residual partition.
   No claim is made about infinite-horizon external behavior beyond the
   computed fixed point.
9. **Read quota and fixed sensor searches.**  The per-epoch READ quota is
   enforced in the adaptive query solver only; fixed sensor-channel and timed
   schedule searches assume unrestricted reads per epoch (documented in code
   and types).
10. **Interface representation costs.**  Policy table bits and routing
    schedule bits are simple declared serialization formulas, not minimized
    programs; clock-payload counts use explicit conventions (`PHASE(t)` events
    for action layers vs all epochs) and are reported separately from
    persistent state bits.  Raw event counts are not converted into bits.

---

## 5. Open risks / next experiment

- Compose this event interface with lane 1 (blocking/backpressure/partial-order
  event structures) and lane 3 (clock/phase information cost): define a
  protocol with quiescence/fairness where `READ`/`WRITE`/`TICK` can block, and
  prove the exact protocol-level recovery overhead between free-clock layered
  and clock-free interactive realizations.
- Extend exact transducer synthesis beyond `K<=2` using symbolic/belief-state
  minimization instead of table enumeration, and find minimal K for the
  all-observation (`O=4`) sensor witnesses where the K=1/K=2 split is currently
  only lower-bounded by K=1 and upper-bounded by an explicit K=2 table.
- Couple actuator-modified endpoint events back into ring quotient
  minimization (currently ring feedback is used for sensor/actuator policy
  verification, while quotients are computed under free boundary events).
- Adversarial independent replication of the event-feedback equivalence and
  the rule-15/rule-18/rule-20/rule-51 witnesses, especially the exact
  definition of phase-event count including initial/reset and the policy table
  bit formulas.
