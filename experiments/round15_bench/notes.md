# Round-15 lane A5 (`bench-homeostasis`) — deterministic exact benchmark

Owner: `round15-bench`. Round: `15`.
Owned paths: `experiments/round15_bench/`, `tests/test_round15_bench.py`.
Lane assignment: **A5 `bench-homeostasis` (Stage A)**.

Every number in `data/results.json` is produced by exact integer / Boolean /
finite-set enumeration and SHA-256 over deterministic ASCII; **no floating
point is used anywhere in this lane**.  All statements are finite, bounded
certificates under the declared caps in `results.json["caps"]` and
`manifest.json["parameters"]`.  No asymptotic, universality, complexity,
biological-agency, actual-life, physical-constant or completed-theory claim is
made.  `organization`, `homeostasis`, `repair`, `uptake`, `regulation` and
`overgrowth` are operational terms under explicit finite definitions/caps.
This lane contains both fresh ECA computations and declared finite-state
machine (non-CA) benchmark controls that validate the classification pipeline.

Reproduce from the repository root (exact, ~4.5 s including the internal
deterministic second collect):

```bash
python3 -m experiments.round15_bench.run_all
python3 -m pytest -q tests/test_round15_bench.py
```

## 1. Conventions and definitions

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring/line:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `i-1, i+1 mod N`.
* **Pure-shift background:** intentional minimal period `p` word `w` with
  `F_R(w) = shift_s(w)`, `shift_s(w)[i] = w[(i-s) mod N]`,
  temporal period `L = p/gcd(p,s)`; phase row
  `w[(i - s*t - phi) mod p]`.  Raw `s in 0..p-1` and signed representative are
  reported separately.
* **Rule-54 general temporal-cycle background:** declared extension
  `B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111` (`p=4`, `L=4`,
  `B_t[i]=B_t[i mod 4]`).  `F_54(1000)=1101` is not a spatial rotation of
  `1000`, so the pure-shift `s` is reported `null` (not applicable).
* **Defect / components:** `D_t = X_t XOR B_t`; components are maximal cyclic
  contiguous defect runs.  Declared gauge: spatial translation + temporal
  origin/cycle phase; reflection is **not** quotiented.
* **Target class:** declared set of rows/configurations.  On the Rule-54
  family it is the exact translation/temporal-origin cycle class of `A_4`
  (canonical-rotation cycle key); membership is exact row equality up to that
  declared gauge.
* **Internal state:** declared readout of the current configuration.  On the
  Rule-54 repair table it is `(cycle phase, damaged component index)`; on the
  FSM controls it is integer level `m`.
* **Endogenous vs exogenous:** a response/uptake action is *endogenous* iff it
  is computed by internal-state-conditioned rule dynamics with no external
  step-by-step actuator override.  Declared environment/resource supply
  schedules are reported separately and charged to environment/interface bits.
  This separation is operational and does not claim any hidden global program.
* **Classification labels:** declared boolean combinations of exact coordinate
  flags in `model.classify_coordinates`, *not* a combined scalar score or vague
  ranking.  Precedence: `unresolved_cap`, `vacuous_background_target`,
  `non_persistent`, `exogenous_scripted`, `persistence_only`,
  `endogenous_homeostatic`,
  `dynamics_implemented_repair_no_overgrowth_resistance`, `partial_response`.
* **Exactness:** exact Boolean/integer/finite-set arithmetic, deterministic
  seeds/schedules, SHA-256 over deterministic ASCII, explicit finite caps.
  Bounded scans never prove asymptotic/unbounded/absolute claims.

### 1.1 Cost coordinates (23 keys, all reported separately)

`cell_steps`, `fsm_state_updates`, `trajectories_checked`,
`configurations_checked`, `uptake_experiments`, `restoration_experiments`,
`overgrowth_experiments`, `fluctuation_experiments`, `internal_state_labels`,
`readout_bits`, `action_alphabet_size`, `actuator_bits`, `memory_bits`,
`controller_table_entries`, `interface_alphabet_size`,
`interface_bits_per_step`, `environment_bits_per_step`,
`interface_schedule_bits`, `clock_bits`, `encoder_bits`, `row_bits`,
`canonical_hash_bits`, `record_json_bytes`.

Fixed-width conventions: `bits_for(k) = 0` if `k<=1` else
`ceil(log2(k))`; `interface_bits_per_step` is the fixed-width bits of the
declared external-event alphabet; `environment_bits_per_step` is the
fixed-width bits of the declared environment input alphabet; `interface_schedule_bits`
is a declared sparse event encoding; `clock_bits` is the bits to encode the
background temporal phase; `encoder_bits` is `8 + bits_for(N+1) + 2 +
bits_for(horizon+1)` for CA constructs; `canonical_hash_bits=256`;
`record_json_bytes` is the canonical JSON byte size of the corresponding
result record.  No combined score is computed.

## 2. Declared panel and constructs

Panel: required `[110, 54, 184, 30, 45, 22, 90, 0, 255]` plus controls
`[8, 170, 204]` (12 rules total).  Panel background selection policy:
maximal minimal period `p` (`p<=14` for Rule 110, `p<=8` otherwise), then
maximal temporal period `L`, then lexicographically smallest word; ring rule
`N = p * max(1, 48 // p)`.  All 48 selected fields match committed Round-14
bench data (0 failures; SHA-256 recorded).

Constructs:
1. `r54_general_cycle_A2..A12_M_P_BG`: Rule-54 general-cycle family on ring
   `N=80`, cycle cap 6000, safe-anchor margin 8.
2. `r54_A4_repair`: all-phase component deletion at `A_4` plus one safe M/P
   resource.
3. `r54_A4_excess_resources`: intact `A_2`/`A_4` plus `k=1..4` safe resources
   (same-species and alternating mixed) and damaged `A_4` plus resources.
4. `r54_A4_fluctuation_protocols`: 4-round declared repeated damage+resource
   schedules (`M`, `P`, alternating `M,P,M,P`, no resource, short horizon 8,
   and no phase wait).
5. `r54_ring_sizes` / cycle-cap / safe-margin sweeps.
6. `fsm_homeostat_and_controls`: declared non-CA finite-state controls
   (`fsm_homeostat`, `fsm_insufficient_variety`, `fsm_overgrowth_accumulator`,
   `fsm_scripted_alias`).
7. `panel_1012_rules`: generic 2-cell-seed pipeline over the 12 panel rules.

Declared caps (all in `results.json["caps"]`): panel trajectory horizon 60,
panel cycle cap 400, component cap 4; R54 ring 80, catalog `n<=12`, cycle cap
6000, safe margin 8, excess `k<=4`, protocol rounds 4 / horizon 80, ring sizes
`[16,20,24,32,40,48,80,120]`, cycle-cap sweep `[3,4,5,8,6000]`, safe-margin
sweep `[0,2,4,8,12,16,20]`; FSM states `{0,1,2}`, disturbance `{0,1}`,
resource `{0,1,2}`, horizon 8.

## 3. Exact Rule-54 family results

### 3.1 Catalog, provenance and growth

* 14 named classes: `A_2..A_12` plus `M`, `P`, `BG`.
* Every `A_n` has period 4, 4 spatial classes, component counts `[n,n,n,n]`;
  defect counts `[n,n+1,n,n+1]` for even `n` and `[n+2,n,n,n]` for odd `n`.
* `A_4`: period 4, components `[4,4,4,4]`, defects `[4,5,4,5]`, row SHA-256
  `ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`, key
  SHA-256 `c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`.
  All 8 comparisons with committed Round-14 competitive-hunt data match
  (SHA-256 of that file recorded).
* Resource growth: for every `n=2..11`, every safe M/P anchor of intact `A_n`
  reaches exactly `A_{n+1}`: **255/255** trials, 0 failures.

### 3.2 Component damage, repair, conditioning and readout aliasing

`A_4` all-phase component deletion plus one safe resource:
* phase 0: 118/118; phase 1: 58/115; phase 2: 118/118; phase 3: 58/115;
  total **352/466** exact target-class repairs.  The result is phase-dependent
  (the 16 `(phase, component-index)` states split 12 repairable / 4
  non-repairable).
* Readout sufficiency (exact finite fibers): `(phase,component-index)` is
  sufficient (16 values, 4 bits, 0 alias pairs), as is the full row hash;
  `defect_count` is insufficient (2 values, **8** alias pairs, witness
  `s1_2` vs `s1_1`), `component_count` is insufficient (1 value, 48 alias
  pairs), `phase` is insufficient (4 values, 8 alias pairs) and
  `phase_and_defect_count` is insufficient (6 values, 4 alias pairs).

Single-cell flip map on `A_4` phase 0 (all 80 cells): outcomes
`A3:4, A4:33, A5:4, A6:30, A7:1, OTHER:8`.  All 33 cycle-class "returns" are
background cells; **0/4** defect-component cells return to the target class.
This is an exact readout aliasing witness: cycle-class membership over all
cells counts transient background flips as restoration, while the component
readout does not.

### 3.3 Overgrowth under excess resources

* Intact `A_4` plus `k=1..4` safe same-species M or P resources yields exactly
  `A_5, A_6, A_7, A_8`; intact `A_2` yields `A_3..A_6`.
* Mixed alternating `M,P` gives `A_4`:k=0, `A_5`:k=1, `A_4`:k=2, `A_5`:k=3,
  `OTHER`:k=4 (interference, not saturation).
* Damaged `A_4` component 0 plus `k=0..4` safe resources gives
  `A_3, A_4, A_5, A_6, A_7`.
* Within these caps the Rule-54 family does **not** resist overgrowth:
  `overgrowth_resistant=false` (35 exact experiments).  This is a bounded
  refutation of resistance for the declared same-species excess protocol; the
  synthetic FSM positive control does satisfy resistance, so the pipeline can
  detect both outcomes.

### 3.4 Repeated disturbance / fluctuation protocols

Declared 4-round protocol (phase-0 wait, safe first sorted anchor, horizon 80):
* all-M: 4/4 rounds, recovery steps `[9,59,11,7]`, 91 total evolution steps,
  7280 cell-steps;
* alternating M,P,M,P: 4/4 rounds, recovery steps `[9,63,9,65]`, 153 steps,
  12240 cell-steps;
* all-P: 4/4 rounds, steps `[65,9,63,11]`;
* no resource: 0/4 (bounded obstruction);
* short horizon 8: 0/4 (horizon cap witness);
* no phase wait: 2/4 (phase-gauge/alignment witness).

The positive rounds use externally scheduled resource events, a phase clock
and damage events; the construct is therefore classified
`dynamics_implemented_repair_no_overgrowth_resistance`, **not**
`endogenous_homeostatic`.  Overgrowth resistance is false and resource supply
is external; no fuller claim is made.

### 3.5 Ring-size, cycle-cap, safe-margin and background witnesses

* Ring sizes `N in [16,20,24,32,40,48,80,120]`: all 8 build `A_4` with period 4
  and identical `[4,4,4,4]` / `[4,5,4,5]` signatures.  At `N=16,20` the declared
  margin 8 leaves 0 safe anchors and 0/0 repairs; at `N>=24` all safe anchors
  succeed (e.g. `N=80`: M 58/58, P 60/60).  Exact classification flip due to
  ring/margin.
* Cycle cap sweep on `A_4` detection: cap 3 and 4 give `CAP`; cap 5, 8 and 6000
  give `A4` period 4 (exact cap flip at 4 vs 5).
* Safe-margin sweep on damaged phase-0 component 0: safe-anchor counts (M) are
  `[20,18,17,15,13,11,9]` for margins `[0,2,4,8,12,16,20]`; margin 0 gives
  18/20 successes (2 unsafe injections fail), margins >=2 give all-safe
  successes.  The small margin therefore changes exact failure counts without
  changing the existence of safe anchors.
* Background/readout flip: the same `A_4` row sequence has 4 components,
  4-5 defects and max gap 73-72 under the general temporal-cycle background
  but 12/28 components, 58/41 defects and max gap 2 under the selected
  pure-shift background `00010111` (p=8, s=5).  Localized classification flips
  exactly.

## 4. Panel pipeline results (12 rules)

Selected backgrounds reproduce all 48 committed Round-14 bench fields (0
failures).  Generic pipeline (2-cell seed `bg_0 XOR 0b11`, horizon 60, cycle
cap 400, component cap 4):
* `vacuous_collapse`: rules `0, 8, 255` (target is background; damage/resource
  trials trivially return to background and are explicitly labelled
  `vacuous_background_target`).
* `unresolved_cap`: rules `22, 30, 45` (cycle not found within cap 400).
* `spreading`: rules `90, 110` (cycle exists but exceeds defect/component
  bounds).
* `localized_cycle`: rules `54, 170, 184, 204`; exact persistence checks pass
  (e.g. 48/48 for Rule 54, 48/48 for Rule 184, 1/1 for fixed Rule 204);
  damage, resource, overgrowth and fluctuation coordinates are recorded in
  `panel_results.pipeline.per_rule`.
* Conservation obstruction: Rules 170/184/204 preserve popcount over all ring
  states widths 1..8 (1530 exact checks, 0 failures).  Rule 184's target cycle
  has popcount 8; all 48 single-cell flips change popcount and 0 preserve it,
  so no single-cell flip can return to the target cycle class.
* Cap/background sensitivity: alternate pure-shift background `0011` flips
  Rule 54 from `localized_cycle` to `spreading` (1 background flip); isolated
  component-cap sweep 4 vs 12 flips Rules 90 and 110 (2 threshold flips).

Panel categories are operational finite-cap labels for the declared generic
seed/readout; `unresolved_cap` rows are bounded obstructions, not existence
claims.

## 5. Finite-state controls and minimal-condition checks

Declared non-CA FSM (`m in {0,1,2}`, target `{1}`, `d in {0,1}`,
`r in {0,1,2}`; `m' = clamp(m + uptake(r,m) - decay(m) - d, 0, 2)` with uptake
only when `r>=1 and m<1`; decay when `m>1`):
* `fsm_homeostat`: classification `endogenous_homeostatic`; persistence 8/8;
  restoration 8/9 over declared starts/resources (the single failure is the
  no-resource damaged start; all 6 resource-present trials and both already-at-
  target starts succeed); disturbance recovery step 2; overgrowth 3/3;
  fluctuation 4/4; uptake values vary with internal state `[1,0,0]`.
* Requisite variety: 3 disturbance classes require 3 distinct net responses
  (`uptake_+1`, `hold_0`, `decay_-1`), response alphabet size 3 (2 bits),
  sufficient; `fsm_insufficient_variety` restricts to 2 responses, lacks
  `decay_-1`, and state 2 is unreachable under the restricted alphabet.
* `fsm_overgrowth_accumulator`: uptake independent of internal state; 0/3
  overgrowth trials succeed; classification not endogenous.
* Feedback polarity: required and actual net responses agree 3/3.

## 6. Endogenous vs exogenous aliasing

* `fsm_scripted_alias`: identical observed FSM trajectory hash under the
  endogenous rule and under an external direct-state script; classifications
  `endogenous_homeostatic` vs `exogenous_scripted`; 0 vs 8 external script
  actions; 0 vs 2 interface bits/step.
* `ca_scripted_alias`: exact `A_4` row hash `ae0636d7...` is produced by the
  endogenous Rule-54 cycle (4/4 rule-only cycle checks pass) and also by a
  Rule-0 base plus external full-row flips `[59,20,59,20]` (sparse cell-index
  bits `[413,140,413,140]`, 80 full-row bits/step).  Classifications differ.
* Readout/phase aliases: `defect_count` aliases 8 state pairs with opposite
  repair outcomes; phases 0 and 2 are gauge-equivalent target configurations
  with 118/118 safe repairs while phases 1 and 3 contain components with 0
  successful safe resources; background readout and single-cell map aliases
  are recorded in Section 3.

## 7. Held-out checks, provenance and determinism

* `checks_summary`: 2,482 exact checks, 0 failures (includes 2,423 held-out
  checks: 600 primitive bitwise-vs-tuple, 8 Rule-54 background, 40 alternate-
  ring replays, 11 panel alternate-width replays, 18 FSM transition-table,
  216 FSM exhaustive two-step, 1530 conservation; plus 48+8 external provenance
  and 3 feedback-polarity checks).
* Provenance files parsed as read-only data with SHA-256 and byte counts:
  `experiments/round14_competitive_hunt/data/results.json` (8 field
  comparisons, 0 failures) and
  `experiments/round14_bench/data/results.json` (48 field comparisons, 0
  failures).
* `run_all.py` runs `core.collect()` twice; canonical JSON digests match
  (`determinism.rerun_equal=true`).
* `manifest.json` records lane/owner/round/commands/results SHA-256 and bytes,
  repo-relative `source_sha256` for all owned files, and empty
  `missing_source_files`; `claims.tsv` has the exact 9-column header and 10
  rows.

## 8. Limitations and strongest objections

* All results are finite-cap exact statements; no asymptotic, unbounded or
  universal claim is made, and panel `unresolved_cap` rows are not existence
  or non-existence theorems.
* The Rule-54 family `A_4` does not resist same-species excess resources
  within caps; the positive repeated-repair protocol uses externally scheduled
  resources, damage events and a phase clock.  It is therefore not a fully
  endogenous thermostat under the lane's declared overgrowth-resistance
  condition; the synthetic FSM positive control is explicitly non-CA.
* The cost coordinates are declared fixed-width encodings, not minimal
  description lengths and not a combined scalar ranking.  Different encodings
  change bit counts but not the exact experiment counts.
* The generic panel pipeline uses a single declared 2-cell seed and readout;
  other seed shapes, larger caps or different readouts may classify rules
  differently (as the background/threshold witnesses show).
* Scripted aliases use declared concrete alternate explanations (FSM direct
  state; Rule-0 base plus cell flips); they show non-identifiability from the
  output trajectory alone under those models, not all possible scripts.

## 9. Next step

Extend the benchmark to (i) include the Stage-A A1 formalism schema and A2/A3
mechanism witnesses as read-only provenance once merged, comparing exact
conditioning tables without importing sibling code; (ii) test candidate
endogenous overgrowth-resistance mechanisms (saturation/decay or internal-state
thresholds) in declared CA constructs under the same separated cost vectors;
and (iii) widen panel caps/backgrounds for the `unresolved_cap` rules while
preserving finite-cap labels and negative results.
