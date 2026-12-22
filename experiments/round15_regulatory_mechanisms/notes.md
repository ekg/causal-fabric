# Round-15 lane B1 `regulatory-mechanisms` — local sensor/actuator/memory mechanisms and causal intervention certificates

Owner: `round15-regulatory-mechanisms`. Round: `15`.
Owned paths: `experiments/round15_regulatory_mechanisms/`,
`tests/test_round15_regulatory_mechanisms.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_regulatory_mechanisms.run_all   # ~2 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_regulatory_mechanisms.py
```

**Evidence type.** Exact integer / Boolean / finite-set arithmetic, exhaustive
finite enumeration inside declared caps, and SHA-256 over deterministic ASCII.
No floating point, no RNG, no wall clock, no sibling-lane code imports. Prior
Stage-A committed JSON files are parsed only as read-only provenance data with
recorded SHA-256. Every scan is bounded by `core.CAPS`; bounded scans never
establish asymptotic, unbounded or absolute claims.

**Status labels:** `proved` = exact finite enumeration / algebraic identity under
the declared scope; `independently reproduced` = fresh comparison to a committed
prior value; `refuted` = exact finite witness against a declared claim.

**Scope note / no overclaim.** This lane derives and certifies exact local
mechanisms for witnesses already found by Stage-A lanes: the Rule-54 general
temporal-cycle `A_n` family and the declared non-ECA 4-state radius-3 construct,
plus panel witnesses Rules 232, 184, 170/204. The full endogenous thermostat
witness is the **declared non-ECA construct**, not an Elementary Cellular
Automaton and not Rule 54. No biological-agency, actual-life,
physical-thermostat/hardware, physical-constant, completed-theory-of-regulation,
or absolute "first thermostat in the universe" claim is made. "Organization",
"thermostat", "homeostasis", "repair", "uptake", "refusal" and "regulation" are
operational terms under the declared finite definitions and caps.

---

## 1. Conventions and declared caps

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `i-1, i+1 mod N`.
- **Rule-54 general temporal-cycle background** (declared extension to the
  mandatory pure-shift convention): `B_0=1000 -> B_1=1101 -> B_2=0010 ->
  B_3=0111`, spatial period `p=4`, temporal period `L=4`,
  `B_t[i]=B_{t mod 4}[i mod 4]`. `F_54(1000)=1101` is not a spatial rotation of
  `1000`, so raw/signed `s` are `null`.
- **Defect readout:** `D_t = X_t XOR B_t`; components are maximal cyclic
  contiguous defect runs. Declared frame is background phase `(0,0)` at the
  absolute time origin; gauge is spatial translation + temporal origin/cycle
  phase; reflection is **not** quotiented for Rule-54 M/P.
- **Rule-54 resources:** free two-cell defects `M_t(m)=((1-t+4m),(2-t+4m)) mod N`
  (velocity `-1`) and `P_t(m)=((2+t+4m),(3+t+4m)) mod N` (velocity `+1`);
  anchor `m in Z_{N/4}`; safe iff both resource cells have cyclic distance `>= 8`
  from every defect cell of the current row.
- **Declared non-ECA construct:** 4 states `{0=BG, S=1, M=2, P=3}`, radius 3
  (7-cell window), total local rule `construct_decide` over all `4^7 = 16384`
  windows; trivial all-zero background (`p=1, s=0, L=1`). Target set-point class
  = exactly one cyclic `S`-run of length 3 and zero resource cells;
  organization-intact readout = one `S`-run of length 3 ignoring environmental
  resources.
- **Exactness:** all arithmetic exact; hashes SHA-256 over ASCII; explicit finite
  caps are copied into `data/results.json["caps"]` and `manifest.json`
  (`rule54`: N=80, orders 2..12, cycle cap 6000, safe margin 8, repair horizon
  300; `construct`: N=24, block start 8, radius 3, alternating T=200, combined
  T=240, prediction T=400/2000; `panel`: Rule-232 ring 16, Rule-184 ring 12,
  ring-state check widths 1..8).

---

## 2. Provenance and independent reproduction

Prior committed data parsed read-only with SHA-256 (no code import):
Round-15 `rule54_thermostat`, `competitive_thermostat`, `panel_homeostasis`,
`homeo_formalism`, `minimal_conditions`, `bench`; Round-14
`competitive_hunt`. Paths, SHA-256 and byte sizes are recorded in
`data/results.json["prior_provenance"]["files"]`.

Independently reproduced exact comparisons (`reproduction_comparisons`, 13/13
pass):

| comparison | committed value | this lane | verdict |
|---|---|---|---|
| Rule-54 A4 witness rows / key SHA-256 | `ae0636d7...389d47` / `c9f37e71...7ac6b9` | identical | independently reproduced |
| `A_2..A_12` raw cycle-key SHA-256 | 11/11 orders | 11/11 orders | independently reproduced |
| even-order cycle-row SHA-256 | 6/6 orders | 6/6 orders | independently reproduced |
| A5 phase-0 interior deletion row SHA-256 / hit | `291d0352...`, 4 steps | identical | independently reproduced |
| orders 5..7 component-deletion counts | 18 restored | 18, per-phase exact | independently reproduced |
| A4 component + safe resource repair | 352/466; phases 0/2 118/118, 1/3 58/115 | identical | independently reproduced |
| construct rule table SHA-256 | `3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c` | identical | independently reproduced |
| construct key witness trajectories | `07d331e99c84...`, `3b81ff9e3837...` | identical | independently reproduced |
| construct T=200 / T=240 / periodic repair hashes | `3ae11a94...`, `e2717498...`, `56ff978d...` | identical | independently reproduced |
| construct ablation passed counts | `full 5, no_refusal 3, no_repair 4, no_hole_fill 4, no_shedding 4, radius2 2` | identical | independently reproduced |
| panel Rule-232 uniform criteria | repair true, overgrowth false, state-conditioned false | identical | independently reproduced |
| bench Rule-0 scripted alias flips | `[59,20,59,20]` | prefix `[59,20,59]` on 3 transitions | independently reproduced |

---

## 3. Rule-54 local-rule derivation (mechanism from the microscopic rule)

- Local rule table (8 rows, hash
  `e8d297067cc4018f7f561dd4b4ddc8325c2670ff033523044ddfa0a40f02860e`),
  ANF coefficients `[0,1,1,1,1,0,0,0]`, formula
  `f(l,c,h) = h XOR c XOR l XOR l*h`.
- ANF stepper vs naive local rule: 7 rules `[54,232,184,170,204,0,255]` ×
  ring widths `1..5` = **434 checks, 0 failures**.
- Background: `F(B_t)=B_(t+1)` 4/4, `B_(t+4)=B_t` 4/4, minimal spatial period 4,
  `pure_shift_applicable=false`.
- **Free M/P motion derived from the table:** for all 4 absolute phases, all 20
  anchors and both species, stepping `B_t XOR M_t/P_t` equals
  `B_(t+1) XOR M_(t+1)/P_(t+1)`: **160/160 exact checks**. The local 3-cell
  window census at defect cells records 6 distinct patterns
  (`000:80, 001:40, 011:40, 100:40, 110:40, 111:80`), i.e. the ballistic
  two-cell defect is a consequence of the microscopic rule, not an added
  mechanism.
- Organization local-window census over aligned `A4`, `A5`, `A6` cycle rows is
  recorded (`organization_local_window_census`), separating defect-cell and
  quiescent-cell local patterns. This is the microscopic basis for the sensor
  readout: the rule only sees the 3-cell neighbourhood, while the declared
  organizational readout aggregates it into `(phase, component index)`.

### 3.1 Rule-54 witness mechanism `r54_An_general_cycle_family`

| coordinate | exact content |
|---|---|
| **kind** | ECA Rule 54 on declared general temporal 4-cycle background, ring N=80 |
| **sensor** | local 3-cell Rule-54 neighbourhood (3 bits); declared organizational readout `(phase, component index, defect count, component count)`; readout sufficiency/aliasing measured exactly (§4.3) |
| **actuator** | externally supplied two-cell M/P defect (species M velocity -1, P velocity +1); absorption into the `A_n` domain increases order by +1; safe-anchor convention margin 8; no internal actuator other than the Rule-54 update |
| **memory / internal state** | oscillator phase (4 values, 2 bits) and component order `n` (2..12, 4 bits); readout of phase+order+component index can determine the repair outcome |
| **control table** | safe-anchor uptake table; A4 all-anchor table; component-deletion autonomous table; A4 component+resource repair table; growth chain (§4) |
| **feedback polarity** | recruitment loop is **positive** (safe resource -> defect absorbed -> order+1); interior repair loop is **negative** for damage (deleted interior component refills), but scope is interior-only and phase-dependent; **no negative set-point loop** (`overgrowth_brake = null`, 0 safe-anchor refusals) |
| **classification** | `partial_dynamics_implemented_repair_plus_positive_recruitment_no_setpoint` |

---

## 4. Rule-54 control tables (exact, bounded)

### 4.1 Safe-anchor uptake (`safe_uptake`, orders 2..8)

Orders `2..8`, all 4 phases, both species, every safe anchor (margin 8):

| order | trials | grew to A_(n+1) | same-order refusal | other |
|---:|---:|---:|---:|---:|
| 2 | 122 | 122 | 0 | 0 |
| 3 | 118 | 118 | 0 | 0 |
| 4 | 114 | 114 | 0 | 0 |
| 5 | 110 | 110 | 0 | 0 |
| 6 | 106 | 106 | 0 | 0 |
| 7 | 102 | 102 | 0 | 0 |
| 8 | 98 | 98 | 0 | 0 |
| **total** | **770** | **770** | **0** | **0** |

### 4.2 A4 all-anchor table (`all_anchor_uptake`, 4 phases × 20 anchors × M/P = 160)

Label histogram: `A5:136, A3:4, OTHER:20`; 4 anchors change outcome across the
4 phases (M anchors 1, 2, 19; P anchor 19). Examples:
- M anchor 1: `['A3', 'OTHER(p=80,cc=3-3,dc=6-6)', 'OTHER(p=4,cc=11-29,dc=40-57)', 'OTHER(p=4,cc=11-29,dc=40-57)']`.
- M anchor 2: `['A5', 'A5', 'OTHER', 'A3']`.
- P anchor 19: `['OTHER', 'A3', 'A3', 'OTHER']`.

So unsafe-anchor outcomes are state-dependent, but that dependence is not a
refusal preserving a declared set-point class; all safe anchors grow
unconditionally.

### 4.3 Component deletion (orders 4..7, 4 phases, horizon 300)

**88 deletions**: 18 autonomous framed-aligned restorations, **all interior**
(18 interior, 0 boundary). Orders 5..7 per-phase counts match the committed A2
table exactly (A5: 1,1,1,0; A6: 2,1,2,1; A7: 3,2,3,1). A5 phase-0 interior
witness (component `[4]`, index 2): damaged row SHA-256
`291d0352604567dc0e5cacdc1caa9676fb54a78d493ba5fea119b9dca644a793`, hit in
**4 steps**, framed A5.

### 4.4 A4 component deletion + one externally supplied safe M/P resource

**352/466 framed restorations**: phase 0 `118/118`, phase 1 `58/115`,
phase 2 `118/118`, phase 3 `58/115` (exact match to committed bench totals).
The same external channel therefore gives phase-dependent success; the
resource is an environment injection, not an internal actuator.

### 4.5 Readout sufficiency and aliasing (`sensor.sufficiency`)

States = `(order, phase, component index)` for orders 5 and 6; outcome =
autonomous framed-aligned restoration.

| readout | distinct values | alias pairs (different outcome) | sufficient |
|---|---:|---:|---|
| `phase` | 4 | 76 | no |
| `defect_count` | 3 | 104 | no |
| `component_count` | 2 | 159 | no |
| `phase + defect_count` | 9 | 40 | no |
| `phase + component_index` | 24 | 3 | no (aliases order 5 vs 6; e.g. phase 0, index 3) |
| `order + phase + component_index` | 44 | 0 | **yes** |

Fixed order 5: `phase+component_index` is sufficient (0 alias pairs); fixed
order 6: sufficient (0 alias pairs), while `phase+interior` has 2 alias pairs
(index 2 vs 3 are both interior). Defect count (104) and component count (159)
are therefore not sufficient internal readouts.

### 4.6 Growth chain (`growth_chain`, 8 rounds, declared zero-cost frame realignment)

`A4 -> A5 -> A6 -> A7 -> A8 -> A9 -> A10 -> A11 -> A12`: 8/8 transitions match
the extracted safe-uptake control-table entry; the realignment is declared
external frame bookkeeping, not an endogenous action.

---

## 5. Construct `construct4_r3_thermostat` mechanism extraction

**Kind:** declared non-ECA 4-state `{.,S,M,P}` radius-3 construct on ring N=24,
block start 8; trivial background. Not claimed for ECA or Rule 54.

### 5.1 Local rule table and reduced control table

- Full table: 16384 entries, output counts `{0:8015, 1:4785, 2:1792, 3:1792}`,
  SHA-256 `3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c`.
- Reduced exact category table: **18 categories** partitioning all 16384
  windows with a deterministic hash (`reduced_table_sha256`):
  `shed_left_overgrowth 16; s_survive 2784; s_die_isolated 1296;
  p_annihilate_opposite 1024; p_queue 1024; p_refuse_at_setpoint 64;
  p_repair_below_setpoint 960; p_free_right_motion 1024;
  m_annihilate_opposite 1024; m_queue 1024; m_refuse_at_setpoint 64;
  m_repair_below_setpoint 960; m_free_left_motion 1024; bg_hole_fill 81;
  bg_annihilate_opposite_arrivals 256; bg_receive_p_motion 768;
  bg_receive_m_motion 768; bg_idle 2223`.
- Clause statements are listed in
  `witness_mechanisms.construct4_r3_thermostat.control_table.local.clauses`.

### 5.2 Sensor, actuator, memory, feedback

| coordinate | exact content |
|---|---|
| **sensor** | radius-3 local window; functionally the contiguous `S`-run length ahead of an approaching M/P resource (`>=3` vs `1..2`), plus the two-sided hole condition and left-boundary overgrowth condition. Raw window 14 bits; reduced alphabet 18 categories (5 bits) |
| **actuator** | output state `{BG,S,M,P}` (2 bits): refuse/annihilate resource at run `>=3`; convert resource to `S` at run `1..2`; shed left-boundary `S` at run `>=4`; fill a `BG` hole between two `S` when the window has `<=2` `S`; ballistic free motion otherwise |
| **memory / internal state** | `S`-run length and run count (organization topology); `s_count` aliases 2 state pairs and `max_s_run` aliases 1 state pair over the 7 states, while `(run_count, max_s_run)` and the runs tuple are sufficient (0 alias pairs) |
| **control table** | reduced local table above plus 7 internal states × 3 declared external actions = **21 rows**: outcome counts `REFUSAL_OR_STABLE_AT_SETPOINT 3, RESTORED_TO_SETPOINT 7, SHED_TO_SETPOINT 6, NOT_RESTORED 5` |
| **feedback polarity** | **negative** above/at set-point (run `>=4` sheds to 3 in `run-3` steps; run `>=3` annihilates the resource with run unchanged); **positive** below set-point (resource adjacent to run `1..2` converts to `S`, `+1`; interior hole fills, `+1`). Set-point length = 3; closed local loop `S-run state -> radius-3 window -> resource response -> S-run state` |

### 5.3 Clause ablations and sensor-radius obstruction

Probes: refusal on intact + P, boundary repair + P, autonomous interior hole
fill, overgrowth shedding, excess P batch `k=4`.

| variant | passed | targeted failures |
|---|---:|---|
| `full` | 5/5 | none |
| `no_refusal` | 3/5 | `refusal_intact_P`, `excess_supply_resistance` |
| `no_repair` | 4/5 | `repair_boundary_P` |
| `no_hole_fill` | 4/5 | `autonomous_interior_hole_fill` |
| `no_shedding` | 4/5 | `shedding_overgrowth` |
| `radius2` | 2/5 | `refusal_intact_P`, `shedding_overgrowth`, `excess_supply_resistance` |

**Radius-2 collision:** at the approaching P (position 7, block start 8) the
radius-2 window is `[0,0,0,3,1,1,0]` for **both** intact length-3 and
boundary-right-deleted length-2 blocks; the radius-3 windows are
`[0,0,0,3,1,1,1]` vs `[0,0,0,3,1,1,0]`. No radius-2 sensor can distinguish
refusal from repair in this declared family. The P-only subautomaton never
produces M (0 occurrences over 120 steps).

### 5.4 Construct long schedules (independently reproduced)

- Alternating supply T=200: 10/10 intact checkpoints, 117 injections, max
  `S`-run 3, trajectory SHA-256 `3ae11a94befe17c5bc3fcac0d800ee407fc01445d402003e8598a2b25f5dc0ed`.
- Combined supply+damage T=240: 12/12 intact checkpoints, 83 injections,
  6/6 damage recoveries, max `S`-run 4 with the exact one-step transient
  witness at step 116 (`...P...SSSS.............` -> `....P...SSS.............`),
  trajectory SHA-256 `e27174981f87f1a1e77c457e54567913fdf0d9020e8799e674f7f1fe564a5a18`.
- Periodic boundary damage + ambient P repair, 12 rounds: recovery steps
  `[7,6,6,5,5,4,4,3,3,2,2,1]`, 48 steps / 1152 cell-steps, trajectory SHA-256
  `56ff978d7a908b3dc98b38cee620c37f80137e93ee01b1b80484a54ca8deed9f`.

---

## 6. Causal intervention certificates (endogenous vs imposed)

All rows are in `data/results.json["causal_intervention_certificates"]`.
Interventions are kept strictly distinct: internal `do()` on cells/components,
external resource injection, readout/window change, background/phase change,
external forcing/actuator write. Every endogenous row has
`external_writes_after_initial = 0`; every forcing/actuator row pays explicit
writes and is labelled `endogenous_dynamics=false`.

### 6.1 Rule-54 rows (11)

- `do_internal_component_delete_interior_A5`: component `[4]` deleted from A5
  phase 0; autonomous hit in 4 steps, framed aligned A5; trajectory SHA-256
  `c004e9bdfd62c78a4c6410dac196f1ab0ba2e2741db890725d5bec73fb778c99`.
- `do_internal_component_delete_boundary_A5_no_supply`: boundary component
  deleted; not restored (final label A4); zero external writes.
- `external_resource_on_boundary_damaged_A5`: same damaged state + one safe M
  restores framed A5 in 7 steps.
- `do_internal_component_delete_boundary_A4_no_supply`: not restored (A3).
- `external_resource_safe_on_boundary_damaged_A4`: safe M restores framed A4 in
  9 steps.
- `external_resource_safe_on_intact_A4`: safe M grows to A5 (unconditional).
- `external_resource_unsafe_anchor_phase_dependence`: M anchor 1 outcomes
  `['A3', 'OTHER(p=80,...)', 'OTHER(p=4,...)', 'OTHER(p=4,...)']`.
- `do_readout_fixed_B0_A4_cycle`: defect counts change from `[4,5,4,5]` to
  `[4,43,36,75]`.
- `do_background_phase_shift_2_A4_cycle`: component counts change from
  `[4,4,4,4]` to `[36,36,36,36]`.
- `do_readout_window_restriction_A4`: the same A4 cycle rows read on the
  full ring vs window cells `[0,8)` change the defect counts (`readout_changes`).
- `do_temporal_origin_delay_0_7_A4`: 8/8 delays preserve raw cycle key and
  aligned `[4,4,4,4]` readout.

### 6.2 Construct rows (11)

Internal `do()`: boundary delete persists (no repair without resource);
interior delete fills in 1 step; overgrowth add sheds in 1 step; isolated `S`
dies in 1 step. External supply: P on intact is annihilated/refused (trajectory
SHA-256 `07d331e99c84...`, target preserved, max run 3); the identical P
injection on boundary-damaged state repairs it in 7 steps (trajectory SHA-256
`3b81ff9e3837...`, `S` count 2 -> 3). External forcing writes the missing `S`
(`external_writes=1`, endogenous false); external actuator clears resource
cells (endogenous false). Readout change: same state with an environmental P is
organization-intact (`true`) but not full-target (`false`); a window readout
around the structure block (`[b0-1,b0+5)`) sees only the set-point run and no
resource.
 Translation gauge:
25/25 covariance checks (5 states × 5 shifts).

### 6.3 Matched external-controller toy models (identical trajectories)

Base rule `construct_alias_base_step` is non-regulating: static `S`, ballistic
resources into empty cells, queueing when blocked, **no** sensing/refusal/repair/
hole-fill/shedding. Adding a declared clock and minimal external cell writes
reproduces the **identical** endogenous trajectories:

| witness | endogenous external writes | external events | external cell writes | clock bits | interface bits | rows identical |
|---|---:|---:|---:|---:|---:|---|
| intact + P refusal (T=30) | 0 | 1 (step 5, cell 7 -> BG) | 1 | 5 | 7 | yes |
| boundary + P repair (T=30) | 0 | 1 (step 6, cell 8 -> S) | 1 | 5 | 7 | yes |
| interior hole fill (T=30) | 0 | 1 (step 0, cell 9 -> S) | 1 | 5 | 7 | yes |
| overgrown shedding (T=30) | 0 | 1 (step 0, cell 7 -> BG) | 1 | 5 | 7 | yes |
| isolated fragment death (T=30) | 0 | 1 (step 0, cell 8 -> BG) | 1 | 5 | 7 | yes |
| alternating schedule (T=200) | 0 | 166 | 232 | 8 | 7 | yes |

Rule-54 aliases: a Rule-0 base plus external cell writes reproduces the exact A4
cycle rows (3 events, 138 cell writes, identical row hash `ae0636d7...`); an
identity base plus clocked writes reproduces the exact autonomous A5 interior
repair trajectory (4 events, 231 cell writes, identical hash `c004e9bd...`);
direct external component/row writes reach the same final class with different
intermediate trajectories (`final_class_alias=true`,
`trajectory_identical=false`). Thus **observed rows alone are aliased**; the
endogenous/external separation is the write/clock trace: endogenous trajectories
have zero post-initial external writes and zero clock bits, external replays pay
clock, interface and cell-write costs.

---

## 7. Event-driven prediction and cost coordinates

### 7.1 Prediction with direct verification

- **Rule-54 closed-form M/P position formula** (no lattice stepping in the
  prediction path): 1280/1280 checks against direct stepping (4 phases × 20
  anchors × 2 species × 8 offsets); 102400 direct cell evaluations vs 1280
  formula evaluations.
- **Rule-54 control-table growth prediction**: composing the safe-uptake table
  entry predicts `A4 -> ... -> A12` for 8/8 rounds, matching direct
  classification.
- **Construct closed-form ballistic M/P** on the empty ring: 1008/1008 checks
  (24 sites × 2 species × 21 times).
- **Compact event-sparse predictor** (evaluates only windows within radius 3 of
  non-background events; no full-lattice stepper in the prediction path):
  reproduces all 5 witness trajectories (T=30) row-for-row; alternating schedule
  at T=400 (6201 sparse affected-window evaluations vs 9600 direct cell
  evaluations) and T=2000 (31001 vs 48000), identical trajectory hashes,
  100/100 intact checkpoints at T=2000, 1167 injections, max `S`-run 3.

### 7.2 Cost coordinates (reported separately; no combined score)

`bits_for(k) = 0 if k<=1 else ceil(log2(k))`; no combined scalar is computed.

| witness | sensor bits | actuator bits | memory bits | clock bits | interface bits | table entries | cell-steps vs event ops |
|---|---|---|---|---|---:|---:|---|
| `r54_An` | local 3; org readout 4 | cell 1; species 1; anchor 5; event 6 | phase 2 + order 4 = 6 | endogenous 0 (frame phase 2) | 6/event | raw local 8; repair 88; safe trials 770 | 1280 closed-form vs 102400 direct cell evals |
| `construct4_r3` | raw 14; reduced 5 (18 cats) | output 2 | run length 2 + run count 1 = 3 | endogenous 0 | endogenous 0; external event 7 | raw 16384 (32768 bits); reduced 18; state-action 21 | T=2000: 31001 sparse windows vs 48000 direct cell evals |
| `rule232` | 3 | 1 | 0 | 0 | 0 | 8 | bounded block tests |
| `rule184` | 3 | 1 | 0 | - | 0 | 8 | conservation obstruction |
| `rule170_204` | 3 | 1 | 0 | - | 0 | 8 | rigid obstruction |

External alias costs are charged in `cost_coordinates.construct4_r3.external_alias_cost`
(clock 8 bits, interface 7 bits, 166 events / 232 cell writes at T=200, versus
0 endogenous writes).

---

## 8. Panel witnesses (mechanisms and obstructions)

- **Rule 232 majority** (`partial_dynamics_implemented_single_cell_repair_no_setpoint`):
  exact majority identity 8/8; single-cell defect healing 16/16 per uniform
  background (0 and 1); block lengths 1..8 on uniform 0: length 1 -> 0 in 1 step,
  lengths 2,3,4,8 are fixed points (no set-point, no overgrowth refusal). Single
  cell injections into a length-3 block: gap 0 -> grows to length 4 fixed; gap 1
  -> grows to length 4; gaps 2,3,4 -> isolated cell dies and block stays 3.
  Feedback is negative only for isolated single-cell defects; every block length
  >= 2 is stable.
- **Rule 184 conservation obstruction** (`obstruction_conservation_no_mechanism`):
  local identity `f_184(l,c,h)=l*(1-c)+c*h` 8/8; ring popcount conserved on all
  510 states widths 1..8, 0 failures; on ring N=12 background `01` (`F(B0)=shift_1(B0)`),
  all 12 single-cell flips change popcount (6 -> 5 or 7), and a 2-cell excess
  changes popcount; no rule-only restoration/removal of popcount-changing damage.
- **Rules 170/204 rigidity** (`persistent_only_rigid_no_mechanism`):
  `f_170 = h` and `f_204 = c` (8/8 each), ring stepper 510/510 each; output
  copies a fixed input cell, so there is no internal-extent sensor, no repair,
  no refusal, no overgrowth response.

---

## 9. Classification ledger and explicit obstructions

`data/results.json["classification_ledger"]` lists the five witnesses with
declared fields (persistence, sensor, actuator, memory, closed loop,
state-conditioned uptake, autonomous repair, overgrowth resistance, external
control required). `data/results.json["obstructions"]` records 9 entries:

1. `r54_no_overgrowth_resistance`: 770/770 safe uptake grows, 0 refusals.
2. `r54_boundary_component_not_restored`: 18 interior, 0 boundary of 88 deletions.
3. `r54_unsafe_anchor_phase_dependence`: 4 phase-dependent A4 anchors.
4. `construct_double_delete_isolated_dies`: adjacent double delete leaves one
   `S` which dies to 0 under no supply, ambient P, and ambient M.
5. `construct_radius2_sensor_insufficient`: identical radius-2 windows.
6. `construct_boundary_repair_requires_resource`: length-2 block persists
   without supply.
7. `rule232_block_ge2_stable`: blocks 2,3,4,8 fixed.
8. `rule184_conservation`: popcount invariant; all 12 flips change it.
9. `rule170_204_rigidity`: 510+510 exact checks.

The only witness classified as a full endogenous thermostat is
`construct4_r3_thermostat`, **within the declared non-ECA 4-state radius-3
construct**. The Rule-54 family is explicitly partial; no ECA/Rule-54 thermostat
claim is made.

---

## 10. Checks, bounded counts, limitations and next step

`data/results.json["checks_summary"]`: **53 exact checks, 0 failed**, including
434 stepper checks, 160 resource-derivation checks, 770 safe-uptake trials,
160 all-anchor trials, 88 deletion trials, 466 A4 repair trials, 8 growth rounds,
construct 16384-entry table and 18-category reduced table, 21-row state-action
table, 6 ablations, 12+6+12 schedule rounds, 5 event-prediction witnesses,
T=400/T=2000 long-horizon predictions (48000 direct cell evaluations vs 31001
sparse windows at T=2000), 510+510+510+510 panel checks, and 13 prior-reproduction
comparisons. Deterministic re-run matches the canonical payload hash
(`determinism.rerun_equal=true`).

**Limitations / strongest objections**

- Everything is a bounded finite certificate under declared caps; bounded scans
  never prove unbounded/asymptotic impossibility.
- The full thermostat witness is a declared non-ECA multi-state construct; the
  radius-3 window, set-point length 3 and clause family are engineered design
  choices, not emergent ECA behavior.
- The Rule-54 `A_n` family has no set-point: safe uptake is unconditional and
  unsafe-anchor behavior is not a refusal; autonomous repair is interior-only
  and phase-dependent; growth continues until geometry/cap.
- Readout/target class, window, background phase and cost encodings are declared
  representation choices; fixed-B0, background-shift-2 and radius-2 witnesses
  show readout sensitivity.
- The event-sparse predictor still evaluates local windows at event-affected
  cells; it is an exact finite predictor, not an asymptotic complexity claim.
- Rule 232/184/170/204 results are panel-level bounded witnesses; no general ECA
  impossibility theorem is claimed.

**Next step (open):** use these extracted control tables and intervention
certificates in sustained-homeostasis long-horizon certificates (B2) and
cybernetic requisite-variety checks (B3), and test whether an Elementary
Cellular Automaton (not a declared multi-state construct) can separate refusal
from repair within a bounded radius.
