# Round-15 lane A4 — `minimal_conditions` (finite minimal structural conditions for endogenous homeostasis)

Owner: `round15-minimal-conditions`. Round: `15`. Lane directory:
`experiments/round15_minimal_conditions/`. Owned test file:
`tests/test_round15_minimal_conditions.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_minimal_conditions.run_all
python3 -m pytest -q tests/test_round15_minimal_conditions.py
```

**Evidence type.** Exact Boolean / integer / finite-set arithmetic, finite-state
enumeration inside declared caps, and SHA-256 over deterministic ASCII JSON.
No floating point, RNG, wall clock, or sibling-lane imports. Every finite
enumeration declares its caps; a bounded check is never presented as an
asymptotic/unbounded theorem. Status labels: `proved`, `independently
reproduced`, `numerically supported`, `conjectural`, `refuted`. No
biological-agency, actual-life, physical-thermostat, physical-constant,
completed-theory-of-regulation, or absolute "first thermostat in the universe"
claim is made. "Organization", "thermostat", "homeostasis", "repair", "uptake"
and "regulation" are operational terms under the declared finite definitions
and caps.

## 0. Conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring/line conventions as
  in `ROUND15_BRIEF.md`. Rule-184 conservation instance uses ring `N=12`,
  pure-shift background `01` (`p=2`, `s=1`, `L=2`).
- Plant tuple `(X, D, U, delta, A, kappa, d0, d_x, d_supply)`:
  - `X` finite nonempty internal structural states;
  - `D` finite nonempty disturbance/environment alphabet;
  - `U` finite nonempty actuator/resource-uptake alphabet;
  - `delta: X x D x U -> X` exact deterministic transition;
  - `A subset X` nonempty target/set-point class;
  - `kappa: X -> X` declared one-step external damage intervention (`do()`,
    not a control channel available to the controller).
- Sensor `sigma`: a canonical partition of `X` into sensor cells; sensor-label
  permutations are gauge.
- Controller is a deterministic finite Mealy machine `(C, c0, mu, lambda)`:
  memory state set `C`, initial `c0`, memory update `mu: C x Y -> C`, output
  `lambda: C x Y -> U`, where `Y` is the sensor cell alphabet.
- **Endogenous closed loop:**
  `((x,c), d) -> (delta(x, d, lambda(c, sigma(x))), mu(c, sigma(x)))`.
  The action depends only on controller memory and the internal readout; the
  controller has **no** access to `d`, the step index, an external clock, an
  external schedule, or an external damage notification.
- **Exogenous control:** action depends on an external clock/time, direct
  disturbance readout, or external damage-event notification; it is not a
  function of `(c, sigma(x))` alone.
- Damage-time semantics: from the initial target state and `c0`, every bounded
  prefix word (no damage) must stay in `A`; at any declared damage step `kappa`
  is applied to the plant state (controller memory untouched) and every bounded
  post-damage word must enter `A` within the horizon and remain in `A` after
  first hit.
- Declared `do()` separation: damage `kappa` and resource presentation `dR` are
  environment interventions; `lambda` is the only internal actuation channel;
  no hidden global program or lattice stepping outside the rule exists.

## 1. Requisite variety, sensor compatibility and good-regulator analog

For a finite Boolean disturbance-response table `T: D x U -> {accept, reject}`,
let `U_adm(d) = {u in U : T(d,u) = accept}`. Let `tau` be the minimum
hitting-set size of the nonempty family `{U_adm(d)}`.

- **T2 (proved).** A full-sensing policy `f: D -> U` with `T(d,f(d)) in A` for
  all `d` exists iff every `U_adm(d)` is nonempty; every valid policy uses at
  least `tau` distinct actions, and some valid policy uses exactly `tau`.
  If some `U_adm(d)` is empty, no regulator of any sensor/memory size exists
  (actuator-authority obstruction, T6).
- **T3 (proved).** `tau = |D|` iff the nonempty `U_adm(d)` are pairwise
  disjoint. Under disjointness, any regulator needs at least `|D|` distinct
  actions (finite Ashby `|U| >= |D|` necessity), and nonempty admissible sets
  plus `|U| >= |D|` are sufficient.
- **T4 (proved).** A sensor partition of `D` factors a valid policy iff every
  cell `B` has nonempty joint intersection `intersection_{d in B} U_adm(d)`.
  Pairwise nonempty intersection is necessary but not sufficient: finite Helly
  counterexamples exist (e.g. `U_adm = {a,b}, {b,c}, {a,c}`; all pairs meet,
  triple intersection empty; `tau=2`).
- **T5 (proved; finite Conant–Ashby analog).** Any finite regulator achieving
  the target for all disturbances induces on `D` an admissible partition (each
  internal-state cell is contained in some admissible-action preimage), so its
  internal state space has at least `tau` elements. The canonical `tau`-cell
  quotient achieves `tau`. A minimal good regulator is a minimal sufficient
  model of the disturbance-response classes.

Exact exhaustive verification (`requisite_variety_scan`): every Boolean table
with `|D| in 1..4`, `|U| in 1..3` (5050 tables; all set partitions of `D` for
`|D| <= 4`):
- 2924 tables admit a regulator, 2126 have at least one empty admissible set;
- in all 2924 regulator tables the minimum number of actions over valid
  policies equals `tau`, and the minimum number of compatible sensor cells
  equals `tau`;
- `tau = |D|` iff pairwise disjoint holds in all 2924 regulator tables;
- 66 tables are pairwise compatible but have empty joint intersection
  (Helly counterexamples; e.g. bits 238 at `|D|=|U|=3` with admissible sets
  `[1,2], [0,2], [0,1]`, `tau=2`);
- the formula `#valid policies = product_d |U_adm(d)|` matches 5050/5050;
- 22964 valid policies scanned, 0 policy scans capped (`max 3^4=81 <= 100000`).

## 2. Minimal thermostat (T3 model)

Exact 3-state toy plant (`minimal_thermostat`), abstracting the Round-14
Rule-54 `A3 -> A4 -> A5` ladder:
states `L` (below target/damaged, e.g. A3), `T` (target, e.g. A4), `H`
(overgrown, e.g. A5); `A = {T}`; `D = {d0, dR}` (`dR` = resource/excess);
`U = {refuse, uptake}`; `kappa(T) = L`; `H` absorbing.

```
L: d0 -> L (both actions);  dR + refuse -> L;  dR + uptake -> T   (restoration)
T: d0 -> T (both actions);  dR + refuse -> T;  dR + uptake -> H   (refusal vs overgrowth)
H: d0/dR -> H (absorbing)
```

Specification evaluated exactly (bounded caps in `results.json["caps"]`):
- invariance under all `D` words length `1..3` from `A` (14 checks per policy);
- nominal invariance (3 checks), excess invariance/overgrowth resistance (3);
- restoration from damage under all length-3 words containing `dR` (7 words;
  final in `A`, absorbing after first hit);
- arbitrary-time damage: prefix words over `D` up to length 2 (no-damage path
  stays in `A`) then damage and length-2 post words containing `dR` (21 damage
  scenarios, 7 no-damage prefix checks).

Exact results (`minimal_thermostat`):
- 5 sensor partitions, 22 memoryless policies scanned; 4 valid policies.
- **Minimal sensor values = 2**: admissible partitions `[[L],[T,H]]` (policy
  `[uptake, refuse]`) and `[[L,H],[T]]` (policy `[uptake, refuse]`); constant
  partition and `[[L,T],[H]]` fail (0 valid).
- **Minimal actions used = 2**: single-action restrictions `{refuse}` and
  `{uptake}` each have 0 valid policies (5 policies scanned each); action-
  independent dynamics ablation has 0 valid policies (22 scanned).
- **Minimal controller memory states = 1**: memoryless suffices (canonical
  witness `[[L],[T,H]]`, policy `[uptake, refuse]`; all spec checks pass with
  0 violations).
- Required-action compatibility over declared operating states `{L,T}`:
  `L -> {uptake}`, `T -> {refuse}`, `H` neutral; min compatible cells = 2,
  matching the exhaustive scan.
- No-refusal (Round-14 growth-like) baseline with only `{uptake}`: 0 valid
  policies (5 scanned). This is the overgrowth-uncontrolled case.
- Feedback loop necessity (sensor readout -> policy -> actuator -> plant):
  constant-sensor policy, constant-action policy, and action-independent
  dynamics all fail. The minimal loop is a 3-edge state-feedback loop
  (`X -> Y -> U -> X`; a memoryless policy has edges `Y -> U` and `U -> X`,
  and sensor partition non-constant gives `X -> Y`).

## 3. Memory necessity and the sensor-partition tradeoff

`memory_necessity` model: states `0=target`, `1=hidden_damaged` (sensor-
equivalent to target), `2=manifest_damage`; `D={d0}`, `U={keep,repair}`;
`delta`: target + keep -> 0, target + repair -> 1 (over-repair);
hidden_damaged + repair -> 0, + keep -> 1; manifest_damage + keep/repair -> 1;
`kappa(0)=2`. Declared coarse sensor partition `sigma = ((0,1),(2))`.
Specification: no-damage prefix stays target; damage at `t_hit in {0,1,2}`;
post-damage 3 nominal steps reach target and stay.

Exact results:
- declared partition memoryless: 0/4 policies valid; 2-state Mealy: 8/256
  controllers valid (canonical witness recorded); constant-sensor exhaustive
  up to `|C|<=3`: 0/2, 0/16, 0/216 valid. General proof: constant sensor makes
  the output an open-loop sequence; no-damage invariance forces `keep` at the
  healthy target, while restoration forces `repair`, a contradiction.
- **Minimal memory states relative to declared sensor = 2** (no memoryless,
  2-state witness exists).
- All sensor partitions: 5 scanned; memoryless works for `[[0],[1],[2]]` (2
  policies), `[[0],[1,2]]` (1), `[[0,2],[1]]` (1); min sensor cells for
  memoryless = 2. Refinement of the declared partition that works memorylessly
  needs 3 cells (`[[0],[1],[2]]`).
- **Sensor cardinality alone is not the invariant**: `((0,1),(2))` and
  `((0),(1,2))` both have 2 cells; the first needs 2 memory states, the second
  works memorylessly. What matters is joint action compatibility of each cell
  (and memory can store a distinction crossing cells).

## 4. Exogenous vs endogenous separation and persistence-only

`exogenous_separation` model: `0=target`, `1=damaged`, `2=misrepaired`
(absorbing); `U={keep,repair}`; repair at target -> misrepaired; repair at
damaged -> target; damage `0->1`. Declared sensor is constant (no internal
readout).
- Endogenous constant-sensor controllers exhaustive `|C|<=3`: 0/2, 0/16,
  0/216 valid; clocked open-loop sequences of length 4: 0/16 valid. General
  proof: any fixed action sequence either repairs at healthy target (destroying
  it when no damage occurs) or never repairs (failing restoration).
- Exogenous damage-notification policy `repair` at the first post-damage step,
  `keep` otherwise: succeeds for damage times `0,1,2` (3/3, final `target`).
  External readout is essential for this declared sensor class.
- Internal sensor refinement: memoryless works with 2 cells
  (`[[0],[1,2]]`, `[[0,2],[1]]`); min endogenous sensor cells = 2; then the
  model is `endogenous_regulated`.
- Classification ledger separates: persistence-only, exogenous-controlled
  (with external notification), endogenous-regulated (with 2-cell sensor).

`persistence_only` model (2 states, one action `keep`): nominal invariance
holds 3/3; excess-resource invariance fails 3/3 violations; damage restoration
fails 7/7 violations; nominal admissible actions from damaged state empty
(actuator authority obstruction).

## 5. Plant-level requisite-variety boundary (`rv_plant_witness`)

3 states `0=target`, `1=ejected_d1`, `2=ejected_d2`; `D={d0,d1,d2}`;
`U={a1,a2}`. Disturbances d1/d2 force states 1/2; under nominal d0 only `a1`
returns state 1 to target and only `a2` returns state 2.
- One-step nominal admissible actions: state0 `{a1,a2}`, state1 `{a1}`,
  state2 `{a2}`; required sets at states 1 and 2 disjoint; `tau=2`.
- 5 partitions, memoryless recovery scan (13 words per policy): valid
  partitions `[[0,1],[2]]` (1 policy), `[[0,2],[1]]` (1), `[[0],[1],[2]]` (2);
  invalid `[[0],[1,2]]` and constant; min sensor cells = 2, min actions = 2,
  memoryless suffices (min memory states 1).
- Single-action restrictions `{a1}` and `{a2}`: 0/5 valid policies each —
  requisite-variety failure at the plant level.

## 6. Obstructions

- **Conservation (T12).** If `Q(delta(x,d,u)) = Q(x)` for every transition and
  `Q(kappa(A))` is disjoint from `Q(A)`, no controller of any sensor/memory
  class restores `A`. Abstract 4-state model: Q=(0,1,1,2), target q0 (Q=0),
  damage q0->q1a (Q=1); 8/8 conservation checks; controlled reachable set from
  damage image = `{q1a,q1b}`; target unreachable; 0/94 memoryless policies
  restore. Rule-184 CA instance (N=12, background `01`, p=2, s=1, L=2):
  popcount conserved on all 4096/4096 ring states; all 12/12 single-cell flips
  of the background change popcount (6 -> 5 or 7), so Rule-184 evolution alone
  cannot return to the original popcount class; an external cell flip is
  required. (Cross-checked against committed Round-14 negative-control record
  via SHA-256 provenance, 126 checks 0 failures.)
- **Monotonicity (T13).** If `Q` is nondecreasing under excess `dR` for all
  actions and strictly increases below cap regardless of action (refusal cannot
  change `Q`), target invariance under repeated excess is impossible for every
  controller. 4-state load model: 8/8 monotone checks, 6/6 forced-growth checks
  below cap, 0/94 memoryless policies invariant under excess.
- **Universal ejection / no invariant accepting set (T14).** If there exists
  `x in A` such that for every action `u` some disturbance `d` has
  `delta(x,d,u) not in A`, no controller of any memory/sensor class keeps `A`
  invariant under arbitrary disturbances. `Z_3` additive plant: 1 target state
  x 3 actions checked; every action has an ejecting disturbance; 0/57
  memoryless policies invariant. Stronger transitive reset model:
  `delta(x, reset_i, u) = i` for all x,u (18/18 checks, 0 violations), 0/22
  memoryless policies invariant.
- **Actuator authority / empty admissible set (T6).** 2-state action-
  independent plant: state transitions independent of action, damaged state has
  empty one-step admissible set, controlled reachable from damage = {damaged},
  0/6 memoryless policies restore; scan counts 2126 empty-admissible tables.
- **Controlled reachability/return criterion (T15).** For fixed controller,
  restoration is reachability in the closed-loop graph; if no path from
  `kappa(A)` to `A` exists even with arbitrary action choice at each step, no
  controller restores. Used in conservation and actuator-authority
  certificates.

## 7. Two-state plant exhaustive scan (finite negative result)

All 256 two-state plants with `|D|=2`, `|U|=2` (states `{0 target,1}`,
`A={0}`, damage `0->1`), both sensor partitions (constant, identity), all
memoryless policies and all 2-state Mealy controllers, with exact reachable-
closure invariance plus universal 2-step recovery:
- valid memoryless const-sensor tables: 31; identity-sensor: 49;
- valid 2-state memory identity-sensor: 49; memory-2 never beats identity-
  sensor memoryless (`memory_needed_identity_sensor = 0`); no table where
  const-sensor memory succeeds but constant-sensor memoryless fails;
- 18 tables where constant sensor fails but identity sensor works (sensor
  necessity finite count);
- 207 tables impossible under all scanned controllers.
This is a finite negative result: memory advantage requires `>= 3` plant states
under this model (witnessed in `memory_necessity`).

## 8. Connection to the Round-14 Rule-54 baseline (data provenance)

Committed `experiments/round14_competitive_hunt/data/results.json`
(SHA-256 `23d1395c...a769afb`, 138990 bytes) is parsed as read-only data:
- background `1000 -> 1101 -> 0010 -> 0111`, p=4, L=4, `F(1000)=1101` not a
  rotation, `pure_shift_s=null`;
- catalog `A_2..A_12`, 14 named classes, each period 4 with `n` defect
  components (A4 witness period 4, component counts `[4,4,4,4]`, defect counts
  `[4,5,4,5]`, cycle rows SHA `ae0636d7...389d47`, key SHA `c9f37e71...7ac6b9`);
- resource growth `A_n + safe M/P -> A_{n+1}` 255/255 trials;
- A4 phase-0 component damage: all 4 components -> A3; safe M/P restores A4 in
  118/118 trials (M 58, P 60);
- A4 -> A5 growth: 29/29 trials (M 14, P 15); repeated maintenance 4/4 rounds
  all-M and alternating M,P,M,P.
Mapping to the toy thermostat: `L=A3` damaged, `T=A4` target, `H=A5` overgrown;
restoration semantics come from A3 + safe resource -> A4 (118/118);
overgrowth-without-refusal comes from A4 + safe resource -> A5 (29/29). The
Round-14 baseline has no refusal clause; the toy thermostat adds internal-state-
conditioned refusal at target. This is a toy-model abstraction, **not** a claim
that Rule 54 itself implements a thermostat.

## 9. Proof sketches and named hypotheses

- **Requisite variety/hitting set.** A valid policy picks for each `d` an action
  in `U_adm(d)`; the set of actions it uses must hit every `U_adm(d)`, so its
  size is `>= tau`; conversely a minimum hitting set `U'` lets us pick for each
  `d` some `u in U' ∩ U_adm(d)`, giving a valid policy using at most `tau`
  distinct actions (hence exactly `tau`).
- **Sensor partitioning.** `f = lambda o sigma` exists iff for each cell `B`
  there is `u` admissible for all `d in B`, i.e. `intersection_{d in B}
  U_adm(d) != empty`. Suppose all pairs in `B` intersect but the joint
  intersection is empty (three sets `{a,b},{b,c},{a,c}`); no single action
  serves all three, so pairwise compatibility cannot replace joint
  compatibility.
- **Good regulator analog.** The map from disturbance history to the
  controller's internal state partitions `D`; successful action on every `d`
  forces each cell to be contained in some admissible-action preimage `C_u`;
  hence at least `tau` cells/states. The canonical quotient by an optimal
  hitting set realizes `tau`.
- **Universal ejection.** At the witnessing target state `x`, any controller
  emits some action `u = lambda(c, sigma(x))` (for any `c`, any sensor); since
  the condition holds for every `u`, there is `d` with `delta(x,d,u) not in A`,
  so a single disturbance step leaves `A`. The argument is independent of
  controller memory and sensor partition.
- **Conservation/monotonicity.** Induction on the finite transition relation:
  `Q` labels are invariant along every trajectory (or nondecreasing), so a
  target/damage `Q`-class mismatch (or forced growth) cannot be repaired by any
  action sequence. This is a budget/authority obstruction on the declared
  variables, not a claim about energies outside the model.
- **Named hypotheses used:** `H_FINITE` (finite alphabets); `H_ENDO` (action is
  a function of `(c, sigma(x))` only, with internal memory update); `H_DO`
  (damage `kappa` and resource presentation `dR` are declared external
  interventions, distinct from `lambda`); `H_BOUNDED` (all horizons, word
  lengths and controller/sensor caps are declared); `H_CONSITENCY_TABLE`
  (outcome depends only on `(d,u)` in requisite-variety tables); `H_FIXEDSENSOR`
  (memory minimality is stated relative to a declared sensor partition);
  `H_RULE184_CONS` (Rule-184 particle-number conservation on the declared ring).

## 10. Minimal structural requirements for a microscopic "first thermostat" (bounded)

Within the declared finite regulator class, the finite certificates support
these necessary/sufficient structural conditions:
1. nonempty target/set-point class `A subset X` (otherwise no target return);
2. sensor partition separating action-incompatible operating states, or
   controller memory storing the distinction: in the minimal 3-state
   thermostat, at least **2 action-compatible sensor classes**; with declared
   coarse sensors, memory `>= 1 bit` (2 controller states) can substitute;
3. at least **2 actuator/uptake modes** with authority on both target (refusal)
   and off-target (repair/uptake); one mode fails (single-action ablations);
4. a closed state-feedback loop `X -> sensor -> policy -> actuator -> X`;
   non-constant action dependence is necessary (constant-action/action-
   independent dynamics fail); open-loop clocked schedules fail when required
   actions conflict;
5. controlled reachability from damaged states to `A` under supplied
   resources (empty admissible sets, conservation, and monotonicity obstruct);
6. invariance of `A` under excess resources under the policy (overgrowth
   resistance); without refusal the baseline grows out of target;
7. no conserved/monotone quantity separating damage from target or forcing
   growth.
Memoryless control suffices in the minimal 3-state model (`|Y|=2, |U|=2,
|C|=1`); memory is required only under a coarse declared sensor that merges
action-incompatible states. These are structural statements about finite
deterministic regulatory models; they do **not** establish any claim about
biological agency, actual life, physical thermostats, or an absolute first
thermostat in the universe.

## 11. Limitations and strongest objections

- All claims are bounded finite certificates under declared alphabets and
  horizons. The 5050-table scan covers `|D|<=4, |U|<=3` only; the plant scan
  covers 2-state plants with `|D|=|U|=2`; curated witnesses are 3-4 states.
- The minimal thermostat is a toy 3-state abstraction of Rule-54 semantics, not
  a microscopic CA construction; no Rule-54 run is performed in this lane.
- Controller memory minimality depends on the declared sensor partition and
  the declared controller class (deterministic Mealy machines). A different
  sensor design (partition) can trade memory for sensor distinctions; we
  report both partitions and cardinalities.
- Conservation/monotonicity obstructions are stated under explicit hypotheses
  (`Q` invariant/monotone on the declared transition table). If an action or
  external channel can change `Q`, the obstruction does not apply (e.g. an
  external single-cell flip can change Rule-184 popcount, which is exogenous
  injection in our terms).
- The Rule-54 provenance data is committed Round-14 output parsed read-only
  with recorded SHA-256; it was not independently re-run in this lane.
- "Regulator state variety >= disturbance variety" is only universally true in
  the disjoint-admissible-action case (`tau=|D|`); in general the exact
  requirement is the hitting number `tau <= |D|`, and empty admissible sets
  already obstruct regulation regardless of variety.

## 12. Next step

Use the exact structural conditions as the evaluation rubric for Stage-B lanes:
check whether a candidate microscopic CA organization implements (i) a
non-constant action-compatible internal readout, (ii) at least two actuator/
uptake modes with target refusal and off-target repair, (iii) a closed
feedback loop with no external clock/schedule/readout, (iv) controlled
reachability from damage to target and excess invariance, and (v) absence of
conserved/monotone obstruction; run the same `do()`-based ablations and report
the minimal `(|Y|, |U|, |C|)` parameters of the witness.
