# Lane 4 — Round 5B: unknown/adaptive environments and robust contextual cost

All claims below are exact finite computations unless stated otherwise.
Status labels follow the repository protocol (`proved`,
`independently reproduced`, `numerically supported`, `conjectural`,
`refuted`).  The lane-local ledger is
`experiments/r5b_unknown_env/claims.tsv`; machine-readable exact results
are in `results.json` with hashes in `manifest.json`.

Scope warning: every number is for the declared finite region, environment
family, interface schedule encoding, selector convention, and protocol
encoding below.  No asymptotic complexity or universal impossibility claim
is made from these finite instances.

## 1. Model, interface, timing, and cost units

### 1.1 Region and environments

A `LayeredRegion` is a finite deterministic Moore transducer
`R = (X, delta_t, out_t, X_0, h)`:

- at layer `t = 0 .. h-1` the active state `x_t` emits `out_t(x_t)`;
- then the boundary symbol `b_t` is observed and the state becomes
  `delta_t(x_t, b_t)`;
- at terminal layer `h` the payload is the full state `x^h` when
  `final_interior=True`, otherwise all terminal states are one class.

An environment `E_e` is a declared layer-wise boundary-alphabet schedule
`B^e = (B^e_0, ..., B^e_{h-1})`, exactly the Round 4 environment
convention (`experiments/contextual_use/core.py`).  For a nonempty subset
`S` of a family, the **layer-wise robust union schedule** is
`B^S_t = union_{e in S} B^e_t`, and the leaf/robust task for `S` is the
Round 4 quotient `C(R | B^S)` requiring correctness on every word in the
Cartesian product of those per-layer unions.  This can include
cross-environment words not in any individual exact environment language;
it is a deliberately conservative robust contract.  Exact-language
minimization over the union of correlated per-environment word languages
(don't-care/closed-cover) is **not** used for leaf costs and is recorded as
an open scope limit.  The online belief-adaptive policy below instead
uses per-environment schedules and prefix beliefs to reproduce all actual
environment words; it is rollout-verified and is not claimed minimal.

**Allowed replacement class.**  For a declared schedule, a realization is
any deterministic layer-specific Moore machine with arbitrary finite state
sets `P_t` at each layer, an initialization encoder from the declared
initial set `X_0`, output emitted before `b_t`, and exact output-transcript
and terminal-payload agreement on every word in the declared schedule.
It is not restricted to be a quotient of `R`.  For a complete layer-wise
alphabet schedule every input is defined at every state, so the coarsest
behavioral equivalence is a partition; pairwise distinguishing suffix words
certify the quotient state count is minimal in this class.  Pre-run
identification adds a deterministic query decision tree or fixed sensor
mask selecting a leaf schedule realization; the selector and protocol are
charged as declared above.  T2 belief-adaptive policy is one explicit
machine of the same layered Moore class with layer-specific states, but
uses belief pruning of per-environment schedules rather than the
layer-wise union schedule.

The region is either:

- a Round 4 elementary CA block: `block_step`, output = endpoint pair code
  (2 bits), payload width `w` when `final_interior=True`, initial state 0
  or all states as stated; or
- an abstract `d`-bit test region (`abs_bits_region(d)`): states
  `0..2^d-1` plus auxiliary states `2^d` (output 0) and `2^d+1` (output 1);
  for symbol `b in 0..d-1`, `delta(x,b) = 2^d + ((x >> b) & 1)` from
  initial states; horizon 2, `final_interior=False`.  A singleton-symbol
  environment has 2 layer-0 classes (1 bit); a union of `k` symbol schedules
  has `2^k` layer-0 classes (`k` persistent bits).

### 1.2 Observation/action timing (three explicit regimes)

- **T0 clairvoyant benchmark**: the environment index `e` is revealed to
  the designer at zero cost before selecting a realization.  This is a
  lower-bound reference, not a deployable design.
- **T1 pre-run identification**: deterministic queries and/or a fixed
  sensor mask execute **before layer 0**.  Query trees may branch
  sequentially and stop at any node; sensor masks are non-adaptive
  simultaneous readings.  After the leaf is selected, the ordinary task
  timing begins.  Selector bits are held during production in the primary
  conservative accounting (`selector_in_persistent=True`).
- **T2 online passive observation**: no pre-run probe.  Boundary symbols
  `b_t` are observed at transition time only; the Moore output `out_t(x_t)`
  is emitted *before* `b_t`.  The constructive belief-adaptive machine
  encodes the belief over environments consistent with the observed prefix
  together with the residual quotient class in its state.

### 1.3 Cost units (kept separate; no scalar exchange rate)

- **Realization**: persistent bits `ceil(log2(max_t |P_t|))`; output class
  bits; next-class bits for each state/`b` entry; initialization encoder;
  terminal payload table; all-layer encoder.
- **Interface**: declared schedule description bits per union schedule:
  full alphabet `0` (the free schedule is known, matching Round 4); one
  constant singleton symbol `ceil(log2 K)` (`2` for the 4-symbol CA
  alphabet, matching Round 4 fixed-boundary); any other schedule `K*h`
  (one `K`-bit subset mask per layer, matching Round 4 `4h` ring/schedule).
  `identifier != q` policy libraries deduplicate identical leaf union
  schedules (one shared table); per-leaf unshared sums are also recorded.
- **Active/per-run totals**: `region_tables_bits = transition + init +
  terminal output`; `active_table_bits = region_tables_bits + interface`;
  `runtime_stored_bits = persistent_bits + active_table_bits` (with selector
  where declared); `full_description_bits` additionally includes the loose
  all-layer encoder.
- **Queries**: `queries_worst` (tree depth), `queries_expected` (prior
  average depth, exact `Fraction`), query branch-table bits
  (`sum_nodes |S_node|*ceil(log2(k_node))`), query tree structure bits
  (internal query ids, edge node ids, leaf ids), protocol bits = branch +
  structure; selector bits for `L>1` leaves.
- **Sensors**: `sensor_count` locations read; `sensor_mask_bits = #sensors`
  for a nonempty mask; observation bits per run; decoder bits
  `L*ceil(log2 L)` (`0` if `L=1`); sensor protocol bits = mask + decoder;
  `sensor_read_rounds=1` records that mask readings are simultaneous, while
  `sensor_count` counts total reads and sequential read ops.
- **Library total**: selector + max leaf persistent + sum of distinct leaf
  active-table bits + query/sensor protocol bits.  For robust one leaf this
  equals `runtime_stored_bits`.
- **Runtime**: task lookups `h` (quotient), active query actions, sensor
  reads, selection lookups, and full-state on-the-fly cell evaluations
  `h*w` (CA) are reported as separate fields; `runtime_total_ops_*` is a
  labelled sum of query/sensor read actions + task lookups + selection
  lookups only, not a conversion of storage units.
- **Preprocessing**: number of enumerated state-symbol transitions to
  build tables, counted separately from runtime.

Calibration: our generalized CA quotient and cost fields match the
independent Round 4 implementation `experiments.context4_use.core` on 8
deterministic cases (free/fixed/ring and mixed rules): class counts,
persistent bits, transition bits, initialization bits and Round 4
`region_table_bits` all match, 0 mismatches (`results.json
calibration_against_round4`).

## 2. Elementary lemmas (proved)

**Lemma 1 (union-schedule refinement).**  For a common region `R` and
nonempty `S`, if `B^S_t subset B^T_t` for all `t`, then the quotient
partition for `T` refines that for `S`; hence class counts and persistent
bits are nondecreasing in the schedule, and the region table components
(transition entries, output class bits, next-class bits, initialization
encoder, terminal payload table) are nondecreasing.  Proof: any word
allowed under `S` is allowed under `T`; equal residual output on all `T`
words implies equality on all `S` words; signature refinement yields the
class-count/table monotonicity termwise.  **Interface bits are not
monotone** under our encoding (`full=0`, constant=`ceil(log2 K)`, other
`K*h`), so `active_table_bits` including interface need not be monotone;
this is visible in the ring and task-equivalent instances.

**Lemma 2 (pre-run observational indistinguishability / no free
identification).**  Fix deterministic T1 queries and sensors.  If two
environments `e,e'` have identical outcomes for every available query and
sensor, then every deterministic query tree/sensor mask places `e,e'` in
the same leaf together.  Therefore every T1 design has a leaf containing
both, and its active realization is valid for at least the layer-wise
union schedule of that leaf; if all outcomes across the whole family are
constant, every T1 policy's only possible leaf is the full family and its
active realization equals the robust union realization.  Any nonempty
query/sensor protocol can only add selector/protocol/action costs on top
of that, so in this case robust weakly dominates every T1 design (strictly
for any nonempty sensor/query protocol on persistent/selector or
library/runtime).  Proof: deterministic tree/mask grouping depends only on
outcome vectors; no split is possible; validity requires the leaf
realization to serve all environments in the leaf.

**Lemma 3 (zero value of information for schedule-equivalent tags).**  If
every environment in the family induces the same schedule `B^e = B`, then
every nonempty leaf subset has union schedule `B` and exact same quotient
cost as robust; hence identification cannot reduce any by-environment
realization metric.  Any identification protocol can only add selector,
protocol, query/sensor and runtime overhead.  In the exact finite family
`ca_rule6_task_equivalent_tags`, robust and clairvoyant tie at persistent
0 / active 11 / library 11, full query split costs persistent 1 / library
20, sensor split costs library 15, and the T2 belief machine ties robust
exactly.  Proof: `union_{e in S} B = B` for every nonempty `S`.

These lemmas are elementary; the finite instances below certify the
strict gaps and the exhaustive policy enumerations.  Other results are
exact finite witnesses (query trees: all information-splitting
deterministic trees, stopping allowed anywhere; sensors: all `2^k` masks;
each leaf quotient verified for coverage, output constancy, transition
well-definedness, pairwise minimality by exhaustive suffix words, and
exact rollout on every initial state and allowed word).

## 3. Exact instance results

Notation: `P` = worst-case persistent bits (`task_persistent_bits_worst`),
`Pexp` = prior-expected persistent bits, `A` = worst active-table bits,
`Aexp` = expected active-table bits, `L` = `library_total_bits`, `q` =
queries worst, `s` = sensors, `ops` = worst runtime ops sum (actions +
task lookups + selection).  Expected values are exact rationals; `53/4` is
shown where non-integer.  Full per-environment and per-policy records are in
`results.json`.

| instance | robust P/A/L | clairvoyant P (worst/exp), A (worst/exp) | best adaptive query/informative | best adaptive sensor |
|---|---:|---|---|---|
| `abs_four_bit_uniform` | 4 / 146 / 150 | 1/1, 24/24 | partial q_ab: P3 A54 L123 q1; full q_full: P3 A24 L129 q1 | full 2-sensor: P3 A24 L110 s2 ops5 |
| `abs_four_bit_skewed_minimax_expected` | 4 / 146 / 150 | 1/1, 24/24 | minimax tree: P3 A24 L139 qw2 qe2; expected tree: P3 A24 L140 qw3 qe4/3 | none |
| `abs_two_bit_cross` | 2 / 22 / 24 | 1/1, 11/11 | full q_ident: P2 A11 L32 q1 ops4 | full s_ident: P2 A11 L27 s1 ops4 |
| `abs_five_bit_sensor_greedy` | 5 / 354 / 359 | 1/1, 41/41 | no queries | exact full ID sB,sC: P4 A41 L230 s2; best library partial sA,sB: P4 A88 L229 s2 |
| `ca_rule1_constant_unknown` | 2 / 40 / 42 | 0/0, 11/11 | partial pair: P2 A30 L74 q1; full q_full: P2 A11 L76 q1 | full L,R: P2 A11 L56 s2 |
| `ca_rule6_constant_unknown` | 3 / 100 / 103 | 0/0, 11/11 | partial pair: P2 A26 L61 q1 Pexp 3/2; full q_full: P2 A11 L76 q1 | R_bit partial: P2 A26 L53 s1; full L,R: P2 A11 L56 s2 |
| `ca_rule6_task_equivalent_tags` | 0 / 11 / 11 | 0/0, 11/11 | full q_tag: P1 A11 L20 q1 | s_tag: P1 A11 L15 s1 |
| `ca_rule6_uninformative_observations` | 3 / 78 / 81 | 0/0, 11/11 | only leaf all envs: P3 A78 L81 q0 | any nonempty mask: P3 A78 L83 |
| `ca_ring_rule1_N5_w2_h2_sensor` | 2 / 58 / 60 | 0/0, 14/53/4 | no queries | cell2_t0: P3 A30 L56 s1; cell2+cell4: P2 A14 L69 s2; full 3 sensors P3 A14 L122 Ls3 |

Full-state on-the-fly baseline (CA `w=3`: persistent 3 bits + 0 tables,
runtime `9` cell evaluations per horizon-3 run) beats all table designs
in total stored bits on the CA instances, consistent with Round 4 lane 10.
On abstract regions its state bits are `ceil(log2(n_states))` (e.g., 5 bits
for the 4-bit region, 6 for the 5-bit region) with 4-6 evaluation ops/run.

### 3.1 Belief-adaptive online T2 policy (constructive; not claimed minimal)

The belief-tagged machine was built and rollout-verified on every
environment word, initial state and horizon (321 rollout/belief checks
across 9 instances, 0 errors):

| instance | belief T2 P/A/L | state counts by layer | vs robust |
|---|---:|---|---|
| `abs_four_bit_uniform` | 4 / 288 / 292 | [16, 8, 1] | worse (robust 4/146/150) |
| `abs_two_bit_cross` | 2 / 34 / 36 | [4, 4, 1] | worse (robust 2/22/24) |
| `abs_five_bit_sensor_greedy` | 5 / 857 / 862 | [32, 10, 1] | worse (robust 5/354/359) |
| `ca_rule1_constant_unknown` | 2 / 62 / 64 | [1, 4, 4, 4] | worse (robust 2/40/42) |
| `ca_rule6_constant_unknown` | 2 / 59 / 61 | [1, 4, 4, 3] | **better on all three** (robust 3/100/103) |
| `ca_rule6_task_equivalent_tags` | 0 / 11 / 11 | [1,1,1,1] | ties robust exactly |
| `ca_rule6_uninformative_observations` | 1 / 26 / 27 | [1, 2, 2, 2] | **better on all three** (robust 3/78/81) |
| `ca_ring_rule1_N5_w2_h2_sensor` | 2 / 81 / 83 | [1, 4, 2] | worse (robust 2/58/60) |

This machine is an explicit construction with beliefs tagged in the state;
it is not minimized across beliefs (compatibility/closed cover not solved),
so losses are upper-bound costs of this construction, not impossibility of
better online machines.  Its wins are on exact environments where
boundary symbol observation at transition time carries identification
information.

## 4. Witnesses and counterexamples

### 4.1 Adaptive identification beats fixed robust design

1. **Abstract 4-bit uniform (`abs_four_bit_uniform`).**  Robust union
   needs 4 persistent bits, 146 active-table bits, library 150.  A full
   identification query `q_full` (one 4-outcome query) uses 2 selector bits
   + 1 leaf bit = 3 persistent bits, 24 active-table bits and library 129
   (4 leaves share 4 distinct 24-bit tables plus 30 query protocol bits).
   Two sensors (`s_bit0,s_bit1`) use 3 persistent bits, 24 active bits and
   library 110.  Robust still wins query/sensor count (0 vs 1 query or 2
   sensor reads) and worst runtime ops (2 vs 4 or 5).  This is a strict
   adaptive storage win with a clean runtime/protocol loss.
2. **CA rule 6 constant boundaries (`ca_rule6_constant_unknown`).**
   Robust: persistent 3, active 100, library 103.  Full query `q_full`:
   persistent 2 (selector 2 + leaf 0), active 11, library 76; sensor `R_bit`
   partial: persistent 2, active 26, library 53; the online belief-adaptive
   T2 machine with zero queries: persistent 2, active 59, library 61.
   Adaptive wins every storage metric on this instance; robust wins query
   count (0 vs 1) and runtime ops (3 vs 5 for query and for sensor R:
   1 read + 1 selection + h=3 = 5).  Belief T2 ties robust runtime ops = 3
   with zero queries/reads and the same h lookups; belief T2 strictly beats
   robust on persistent/active/library storage while tying queries and
   runtime ops, a strict storage dominance with no identification action.
3. **Partial identification beats full identification** (exhaustive):
   - CA rule6 query pair leaves (`{0,2},{1,3}`): library 61 < full 76,
     expected persistent 3/2 < 2 (per-environment expected; worst
     persistent ties 2), active worst 26 > 11.
   - CA rule6 sensor `R_bit`: library 53 < full mask L,R library 56, sensor
     count 1 < 2, active 26 > 11, persistent same 2.
   - Ring N=5 rule1 one sensor `cell2_t0`: library 56 < robust 60 < full
     3-sensor library 122; full identification active 14 but persistent 3
     (selector + leaves), while robust persistent is 2.
   - Abstract 4-bit pair query `q_ab`: library 123 < full-query 129, same
     worst persistent 3, active 54 > 24.
4. **Minimax vs expected decision-tree divergence**
   (`abs_four_bit_skewed_minimax_expected`): under prior
   `(4/5, 1/15, 1/15, 1/15)`, the minimax-active lexicographic objective
   picks balanced `q_bal1` -> `q_bal2` on both branches (worst queries 2,
   expected 2, active 24); the expected-active objective picks unbalanced
   `q_unbal` first, giving worst queries 3 but expected queries 4/3, with
   identical per-environment active tables 24.  Exhaustive enumeration of
   all 18 trees certifies both optima under their declared lexicographic
   tuples.
5. **Greedy sensor placement failure** (`abs_five_bit_sensor_greedy`):
   exact full identification needs 2 sensors (`sB,sC`) with 4 observation
   bits; balanced greedy (max classes, then max class size, then index)
   selects `sA` first and ends with 3 sensors (`sA,sB,sC`) and 6
   observation bits.  Greedy active-table selection also uses 3 sensors
   although 2 sensors reach the same active table 41; greedy library
   returns a 2-sensor partial mask `sA,sB` with library 229 (best overall;
   full identification library 230).  All 64 masks were enumerated.

### 4.2 Fixed robust design beats adaptive identification

1. **CA rule 1 constant boundaries (`ca_rule1_constant_unknown`).**
   Robust library 42 / active 40 / persistent 2; full query identification
   library 76 (active 11, persistent 2); full sensor library 56; partial
   query pair library 74/active 30.  Every identification design has larger
   library and adds queries/reads; robust is the unique library/query
   optimum.  Adaptive still wins per-run active tables (11 vs 40).  Belief
   T2 is worse (active 62, library 64).
2. **Abstract 2-bit crossing (`abs_two_bit_cross`).**  Robust library 24 /
   active 22 / persistent 2; full query library 32, sensor library 27;
   adaptive ties persistent 2, lowers active to 11, but loses library and
   queries/runtime.  Here the per-environment clairvoyant lower bound is
   only 1 persistent bit/11 active, but crossing partitions mean a single
   robust design has 2 bits; identification still does not pay for its
   library/protocol cost.
3. **Zero value of information (`ca_rule6_task_equivalent_tags`).**
   Distinct tags with identical schedule: robust = clairvoyant at 0/11/11;
   splitting query library 20, sensor library 15, selector persistent 1
   bit, one query/read; T2 belief machine ties robust exactly 0/11/11.
4. **Pre-run observational indistinguishability**
   (`ca_rule6_uninformative_observations`).  Clairvoyant T0 is 0
   persistent/11 active per environment; robust is 3/78/81; all declared
   queries/sensors are constant across the pair.  No T1 query splits them
   (only robust leaf, library 81); every nonempty sensor mask has the same
   leaf with library 83 and extra reads; robust strictly dominates all
   nondegenerate T1 designs.
5. **Full-state storage negative.**  On both CA constant families, the
   full-state on-the-fly baseline needs only 3 persistent bits and 0
   tables; it beats adaptive library totals (e.g., rule6 3 < 53/61/76)
   when table storage is counted, at the cost of 9 cell evaluations per
   run vs 3 table lookups.  No exchange rate is asserted; reported for
   honest total-storage comparison as in Round 4.

### 4.3 Timing/channel dependence (T1 vs T2)

The `ca_rule6_uninformative_observations` family is the sharp timing
witness.  Under T1 pre-run probes/sensors the pair is indistinguishable and
robust dominates; under T2 online observation, the boundary symbol `b_0`
reveals which constant boundary is active (B schedules are `{0}` vs `{1}`),
and the rollout-verified belief-adaptive machine achieves persistent 1,
active 26, library 27 with zero queries, strictly beating robust 3/78/81
(but not clairvoyant 0/11).  Conversely, in `ca_rule6_task_equivalent_tags`
the schedules are identical, so T2 observation cannot distinguish tags and
the belief machine ties robust exactly; in `ca_rule1_constant` the naive
belief machine is worse than robust due to conservative state counting.
Observation/action timing and which channel (pre-run probe vs task input)
is available therefore change both the optimal design and whether
adaptation pays.

## 5. Verification, reproduction, and determinism

From the repository root:

```bash
python3 -m experiments.r5b_unknown_env.run_all
python3 -m pytest -q tests/test_r5b_unknown_env.py
sha256sum experiments/r5b_unknown_env/results.json
```

`run_all.py` is deterministic (seed `20250428`; no random draws; all
matrices/priors explicit; no wall-clock field in `results.json`; two
consecutive runs produced identical `results.json` SHA-256
`1aab785ed47f211a70873049a05c50d1c2280e0a6be95440aff21d6f3e2726f7`,
2,417,823 bytes).  It writes `manifest.json` with source SHA-256 hashes.
Exact verification totals in the committed results:

- 87 leaf quotients built; all structure/minimality checks pass;
- 1,162 class pairs checked for minimality and all distinguished by
  exhaustive allowed suffix words; 4,271 rollout checks (initial state ×
  allowed word) with 0 errors;
- 85 deterministic query trees enumerated (0 truncation), 97 sensor masks
  enumerated; all policy leaves verified;
- 321 belief-adaptive rollout/belief checks, 0 errors;
- Round 4 calibration: 8/8 CA cases match independent implementation.

The exact policy optima are finite enumerations under declared
lexicographic objectives (no scalar unit exchange).  Query enumeration
excludes non-splitting queries, which cannot help a deterministic
identification tree and can only add cost; stopping at any node is allowed,
so partial identification is included.  Sensor enumeration covers all
`2^k` masks for `k<=6`.

## 6. Negative results, scope limits, and open risks

1. **Layer-wise robust union over-approximation.**  Leaf and robust
   realizations are required to handle the Cartesian union of layer
   alphabets `B^S`, which includes cross-environment words not allowed by
   any single environment when schedules are correlated.  An exact-language
   minimal realization (minimum deterministic machine with don't-care
   transitions / closed cover) could be cheaper than `C(R|B^S)` for
   multi-environment leaves and is not computed here.  The finite witnesses
   in this lane are exact for the declared layer-wise robust contract; the
   T2 belief-adaptive machine is valid on actual environment words but is
   not claimed minimal.
2. **Belief-tagged online policy is non-minimal.**  The T2 construction
   keeps beliefs tagged and can overcount states relative to a minimized
   partial/closed-cover machine.  It gives exact valid costs and valid
   rollout results, but its losses (e.g., abstract 4-bit active 288 vs
   robust 146, ring active 81 vs 58) are upper bounds for this construction,
   not impossibility of better online designs.
3. **Full-state storage.**  As in Round 4 lane 10, full-state on-the-fly
   storage (3 bits, 0 tables) beats all table designs on the CA instances
   when only stored bits are compared; runtime cell evaluations are
   reported separately.  Contextual/adaptive table savings are not a
   universal total-storage win.
4. **Interface/schedule encoding convention.**  Schedule bits are `0` for
   full alphabet, `ceil(log2 K)` for a constant singleton, and `K*h` for
   other schedules.  This breaks monotonicity of total active-table bits
   and makes some interface comparisons encoding-dependent; component
   fields (region tables vs interface bits) and leaf unshared sums are
   reported separately so the accounting can be recomputed under another
   convention.  For the CA ring instance, Round 4 full ring interface table
   bits (120 for the 8 exterior states) are recorded in metadata separately
   from the declared schedule-only leaf interface bits; the policy numbers
   here do **not** include those ring exterior tables.
5. **Deterministic finite channels.**  T1 queries/sensors have
   deterministic outcomes per environment; noisy/adaptive sensors or
   time-dependent observations inside the horizon are not modeled except
   for the T2 boundary input channel.  The T1 impossibility is limited to
   the declared observation channel; the T2 witness shows a task-input
   channel can bypass it.
6. **Finite sizes.**  Instances have `m<=8`, `h<=3`, alphabet size <=5,
   <=6 sensors/queries, exact enumeration; no scaling law or asymptotic
   claim is drawn.  The query/sensor greedy and expected/minimax results
   are single finite instances or exhaustive finite panels, not general
   hardness/scaling claims.
7. **No unit exchange rate.**  Queries, sensors, interface/protocol bits,
   persistent bits, table bits, library storage, preprocessing and runtime
   are separate metrics.  "Beats" always refers to an explicitly named
   component or declared lexicographic objective; Pareto fronts are stored
   in `results.json` for each instance.
