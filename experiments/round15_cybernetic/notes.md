# Round-15 lane B3 `cybernetic-requisite` — exact cybernetic criteria and obstruction theorems

Owner: `round15-cybernetic`. Round: `15`. Lane directory:
`experiments/round15_cybernetic/`. Owned test file:
`tests/test_round15_cybernetic.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_cybernetic.run_all   # ~1.2 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_cybernetic.py
```

**Evidence type.** Exact Boolean / integer / finite-set arithmetic, finite-state
enumeration, exact ECA ring stepping and SHA-256 over deterministic ASCII JSON.
No floating point, no RNG, no wall clock, no unordered-iteration dependence and
no sibling-lane imports. Stage-A committed JSON is parsed read-only as data with
SHA-256 recorded in `results.json["prior_provenance"]`.

**Status vocabulary.** Theorem records carry `label` in `proved`,
`finite-checked`, `conjectural`. `proved` means an exact finite argument /
identity under the named hypotheses plus a finite certificate; `finite-checked`
means exact exhaustive evaluation inside declared caps (never extrapolated
beyond the caps); `conjectural` marks an explicitly open question. Claim rows
use the canonical statuses `proved`, `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`; a bounded exact enumeration
is labelled `proved` with its finite scope stated. Every scan has declared caps.

**Scope.** All results are bounded finite certificates relative to declared
models, readouts, target classes, backgrounds, gauges and caps. Bounded scans
never prove asymptotic, unbounded or absolute claims. No biological-agency,
actual-life, physical-thermostat/hardware, physical-constant,
completed-theory-of-regulation or absolute priority claim is made.
“Organization”, “homeostasis”, “thermostat”, “repair”, “uptake”, “regulation”,
“sensor”, “actuator” and “memory” are operational terms under the declared
finite definitions and caps.

---

## 0. Canonical conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `i-1, i+1 mod N`.
- **Shift:** `shift_s(w)[i] = w[(i-s) mod p]`; pattern moves right for `s>0`.
- **Pure-shift background:** word `w` of minimal period `p` with
  `F_R(w) = shift_s(w)`, temporal period `L = p/gcd(p,s)`,
  `B_t[i] = w[(i - s*t) mod p]`; raw `s` and signed representative reported
  separately.
- **Rule-54 general temporal-cycle background:** `B_0=1000 -> B_1=1101 ->
  B_2=0010 -> B_3=0111`, spatial period `p=4`, temporal period `L=4`,
  `B_t[i] = B_(t mod 4)[i mod 4]`. It is **not** pure-shift:
  `F_54(1000)=1101` is not a spatial rotation of `1000`, so raw/signed `s` are
  `null`.
- **Defect / components:** `D_t = X_t XOR B_t`; components are maximal cyclic
  contiguous defect runs.
- **Gauge:** spatial translation and temporal origin / cycle phase; reflection
  is not quotiented by default.
- **Rule-54 resources:** free one-component two-cell defects
  `M_t(m)=((1-t+4m),(2-t+4m)) mod N`,
  `P_t(m)=((2+t+4m),(3+t+4m)) mod N`; safe anchor iff both cells have cyclic
  distance `>= 8` from every defect cell of the current row in frame `(0,0)`.
- **Exactness:** exact integer/Boolean/finite-set arithmetic, deterministic
  ASCII SHA-256, explicit finite caps. Prior Stage-A files are read as data only.

---

## 1. Finite cybernetic model and predicate formulas

A declared finite model is a plant `(X, D, U, delta, A, kappa, nominal, excess,
supply, load)` with finite nonempty alphabets, exact deterministic transition
`delta(x,d,u)`, nonempty target/set-point class `A`, total external damage map
`kappa` (`do()`, not a controller channel), and a finite deterministic Mealy
controller `(C,c0,mu,lambda)` coupled through a readout/sensor partition
`sigma: X -> Y`. The closed loop is

```
((x,c), d) -> (delta(x,d,lambda(c,sigma(x))), mu(c,sigma(x)))
```

so the controller has no access to `d`, time, an external schedule, direct
disturbance readout or external damage notification. Exogenous control is
action depending on an external clock/schedule/readout/actuator write; the
declared `do()` kinds are kept separate (`do_internal`, `do_structure`,
`do_env`, `do_damage`, `do_actuator`, `do_readout`, `do_background`).

Primary base atoms (12): `INTERNAL, SENSOR, ACTUATOR, MEMORY, SETPOINT,
PERSIST, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST, REQUISITE,
EXT_CONTROL_PRESENT, EXT_CONTROL_REQUIRED`.

Derived formulas:

```
FEEDBACK               = INTERNAL and SENSOR and ACTUATOR
ENDOGENOUS             = FEEDBACK and not EXT_CONTROL_PRESENT
EXOGENOUS              = EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED
PERSIST_ONLY           = PERSIST and not FEEDBACK and not RESTORE and
                         not OVERGROWTH_RESIST and not EXT_CONTROL_PRESENT
MAINTAIN               = PERSIST and SETPOINT and RESTORE and
                         OVERGROWTH_RESIST and FLUCT_PERSIST
HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS and REQUISITE
```

Operational meanings in concrete models:

- `INTERNAL`: at least two distinct internal readout/controller contexts.
- `SENSOR`: readout distinguishes a target state from a non-target state.
- `ACTUATOR`: admissible action requirements are non-constant across declared
  operating conditions (both nonempty and different).
- `MEMORY`: the declared controller class requires `>= 2` memory states
  (memoryless valid count 0 and a memory controller valid count > 0).
- `PERSIST`: nominal closed-loop trajectory from target stays in `A`.
- `RESTORE`: declared damage states are outside `A`; autonomous closed-loop
  episodes enter and stay in `A` within the declared recovery steps.
- `OVERGROWTH_RESIST`: declared excess episodes keep the bounded target class
  with a refusal/decay/saturation signature (load delta `<= 0`), all trials.
- `FLUCT_PERSIST`: each declared disturbance episode returns to and stays in
  `A` within its recovery window, all episodes.
- `REQUISITE`: every declared admissible action set is nonempty and the
  controller/internal-context variety meets the exact hitting number `tau`.
- `EXT_CONTROL_PRESENT`: nonempty declared external-control schedule.
- `EXT_CONTROL_REQUIRED`: ablation (a property holds with external control
  enabled and fails autonomously).

Semantic admissibility axioms over base atoms: `MEMORY -> INTERNAL`,
`SENSOR -> INTERNAL`, `EXT_CONTROL_REQUIRED -> EXT_CONTROL_PRESENT`,
`PERSIST/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST -> SETPOINT`.

Exact truth table over all `2^12 = 4096` base assignments: **1020 admissible,
3076 inadmissible**; over all `18 * 17 = 306` ordered predicate pairs:
**36 valid implications and 270 non-implications** with explicit countermodels.
The 44-entry headline ledger has **23 valid entries** (0 concrete violations)
and **21 invalid entries**, all **21/21 covered** by an explicit concrete model
(`criteria.concrete_models`, 10 models, 0 axiom violations).

Concrete model vectors (order: `INTERNAL SENSOR ACTUATOR MEMORY SETPOINT
PERSIST RESTORE OVERGROWTH FLUCT REQUISITE EXT_PRESENT EXT_REQUIRED FEEDBACK
ENDOGENOUS EXOGENOUS PERSIST_ONLY MAINTAIN HOMEOSTATIC`):

| model | vector |
|---|---|
| `m_thermostat` | `111011111100110011` |
| `m_memory_required` | `111111100100110000` |
| `m_structure_only` | `000011111100000010` |
| `m_wrong_polarity` | `111011000100110000` |
| `m_one_action` | `000011100000000000` |
| `m_restore_no_overgrowth` | `110011100000000000` |
| `m_excess_ok_shock_fail` | `111011110100110000` |
| `m_fluct_no_overgrowth` | `110011101000000000` |
| `m_exogenous_scripted` | `001011000011001000` |
| `m_ca_rule54_uptake` | `111000000000110000` |

`m_memory_required` is a coarse-sensor plant requiring 2 memory states
(memoryless valid 0; 2-state Mealy valid 8/256). `m_exogenous_scripted` has a
constant internal readout; 0 endogenous controllers with `|C|<=3` repair it, a
1-bit external damage notice does, and it is classified `EXOGENOUS`.
`m_ca_rule54_uptake` reproduces exactly the Rule-54 `N=7` zero-background probe
(supply flip cell 2, test cell 1): raw deltas off `{none:0, supply:1}`, on
`{none:1, supply:1}`, adjusted responses off `+1` vs on `0`.

Key separations (invalid implications with concrete countermodels):
`PERSIST ↛ HOMEOSTATIC_REGULATION`, `RESTORE ↛ ENDOGENOUS`,
`PERSIST ∧ RESTORE ∧ OVERGROWTH_RESIST ∧ FLUCT_PERSIST ↛ ENDOGENOUS`
(`m_structure_only`), `ENDOGENOUS ↛ RESTORE/OVERGROWTH_RESIST/REQUISITE`
(`m_wrong_polarity`, `m_ca_rule54_uptake`), `REQUISITE ↛ RESTORE/ENDOGENOUS`,
`OVERGROWTH_RESIST ↛ FLUCT_PERSIST` (`m_excess_ok_shock_fail`),
`FLUCT_PERSIST ↛ OVERGROWTH_RESIST` (`m_fluct_no_overgrowth`),
`ACTUATOR ↛ SENSOR` (`m_exogenous_scripted`), `SENSOR ↛ ACTUATOR`
(`m_fluct_no_overgrowth`), `EXOGENOUS ↛ ENDOGENOUS/HOMEOSTATIC`
(`m_exogenous_scripted`), `MAINTAIN ↛ ENDOGENOUS/HOMEOSTATIC`
(`m_structure_only`), `MEMORY ↛ HOMEOSTATIC` (`m_memory_required`).

---

## 2. T2/T3 — finite-state Ashby requisite-variety bound

**T2 (proved + exhaustive finite confirmation).** For a finite Boolean
disturbance-response table `T: D x U -> {accept, reject}` with
`U_adm(d)={u:T(d,u)=accept}` and `tau` the minimum hitting-set size of the
nonempty family `{U_adm(d)}`:

1. a full-sensing policy exists iff every `U_adm(d)` is nonempty;
2. every valid policy uses at least `tau` distinct actions and some valid
   policy uses exactly `tau`;
3. a deterministic regulator with at most `q` internal contexts exists iff
   `tau <= min(q, |U|)`;
4. a regulator using at most `k` distinct actions exists iff `tau <= k`.

*Proof sketch.* A valid policy selects for each `d` an action in `U_adm(d)`;
its image is a hitting set, hence has size `>= tau`. Conversely a minimum
hitting set `H` of size `tau` lets us choose for each `d` one
`u in H ∩ U_adm(d)`, producing a valid policy whose image lies in `H`; a
context map into a set of size `q` factors through the `tau`-cell admissible
partition iff `q >= tau`, and the action map needs at least `tau` distinct
values. ∎

Exhaustive scan over all Boolean tables with `|D| in 1..4`, `|U| in 1..3`:

| quantity | exact value |
|---|---:|
| tables | 5050 |
| empty admissible set (no regulator) | 2126 |
| regulator tables | 2924 |
| valid policies scanned | 22964 |
| policy formula verified (on regulator tables) | 2924 |
| min used actions = tau | 2924/2924 |
| min sensor/context cells = tau | 2924/2924 |
| `(tau=|D|) iff pairwise disjoint` | 2924/2924 |
| pairwise compatible but joint intersection empty (Helly) | 66 |
| tau histogram | `{1:994, 2:1792, 3:138}` |
| mismatches | 0 |

**T3 (proved; naive-variety countermodel).** `tau = |D|` iff the nonempty
admissible sets are pairwise disjoint; under disjointness `|U| >= |D|` is
necessary. The naive reading “`|action modes| >= |disturbance classes|` is
necessary” is **false** when admissible sets overlap: the recorded countermodel
has `|D|=4`, `|U|=2`, admissible sets all `{0,1}`, `tau=1`, and the constant
action `0` regulates for all four disturbances. So the exact condition is the
hitting number `tau`, not `|U| >= |D|`.

---

## 3. T4/T5 — Conant–Ashby good-regulator analog and separations

**T4 (proved + exhaustive finite confirmation).** A memoryless regulator
factoring through a partition `P` of `D` is a good regulator iff every cell `B`
has nonempty joint intersection `∩_{d∈B} U_adm(d)`. The number of valid
cell-constant policies equals `∏_{B∈P} |∩_{d∈B} U_adm(d)|`. Every faithful
model partition (each cell contained in a response-equivalence class
`{d' : U_adm(d') = U_adm(d)}`) is good, while many good partitions are coarser
action-sufficient quotients that are not faithful models.

Exact scan on the 2924 regulator tables and all partitions (`|D|<=4`):
`25,185` good partitions total, `5,773` faithful partitions, **`19,412`
good-but-not-faithful partitions**, `0` faithful-good violations, `0`
mismatches. The first good-but-not-faithful witness is `D=2, U=2`, admissible
sets `[[0,1],[0]]`, partition `[[0,1]]`, `tau=1`. Tables admitting a constant
regulator: `994`, exactly the `tau=1` count (a single action hits all admissible
sets iff the global intersection is nonempty).

**T5 (proved; countermodels).** The notions are pairwise non-equivalent:

- *trivial thermostat / constant good regulator*: a single constant action
  admissible for all disturbances is a good regulator with zero internal
  variety (witness admissible sets `[[0],[0]]`, `n_d=2`);
- *action-sufficient coarsening*: good partition `[[0,1]]` for
  `[[0,1],[0]]` is not a faithful model of the response classes `[[0],[1]]`;
- *endogenous feedback without good regulation*: `m_wrong_polarity` has
  `FEEDBACK=ENDOGENOUS=REQUISITE=true` but `RESTORE=OVERGROWTH_RESIST=false`
  (inverted polarity);
- *exogenous good regulator*: `m_exogenous_scripted` has `EXOGENOUS=true`,
  `FEEDBACK=false`, autonomous `RESTORE=false`, and an external repair action
  restores the target.

---

## 4. T6 — feedback and polarity necessity

Exhaustive sensor-partition / memoryless policy scan of the declared 3-state
thermostat plant (states below/target/over, `D={nominal,supply,excess}`,
`U={refuse,uptake}`):
**5 partitions scanned, 4 valid policies, minimum 2 sensor cells, minimum 2
actions, all 4 valid policies have the required polarity** (refuse at target
under excess, uptake at below under supply; 0 valid with wrong polarity).
Single-action restrictions have 0 valid policies, action-independent dynamics
have 0 valid policies, and the controlled reachable set from the damage image
under supply includes the target. Exact required action sets: target under
excess `{refuse}`, below under supply `{uptake}`, `tau=2`, min sensor cells 2.

---

## 5. T7 — conservation / monotonicity / ejection / actuator-authority obstructions

All certificates are exact and `proved=true`.

- **Rule 184 conservation:** exact local identity
  `f_184(l,c,h) = l*(1-c) + c*h` on 8/8 triples; ring popcount conserved on
  all 510 states for ring widths `1..8` (0 failures). Combined with a declared
  target popcount class, any damage that changes popcount is unrestorable.
- **Abstract conservation obstruction:** 4-state plant with quantity
  `Q=(0,1,1,2)`, 8/8 transition checks conserved, controlled reachable set from
  the damage image `{1,2}` excludes target `0`; 94 memoryless policies scanned,
  0 valid.
- **Monotonicity obstruction:** 16/16 monotone transition checks, 6/6 forced
  growth checks below cap, 188 excess-invariance checks over 94 policies, 0
  valid.
- **Universal ejection (`Z_3` additive plant):** from target state `0`, every
  action `u in {0,1}` has an ejecting disturbance; 22 memoryless policies across
  5 partitions, 16 two-state Mealy controllers with constant sensor and 4096
  with identity sensor: 0 valid.
- **Actuator authority:** 2-state action-independent plant; controlled
  reachable set from damage is `{1}` (target `0` unreachable); 6 policies
  scanned, 0 valid.
- **ECA negative controls:** Rules 0/255 collapse and Rule 204 identity each
  pass 126/126 exhaustive checks on ring widths `1..6` (0 failures).

---

## 6. T8 — exogenous vs endogenous separation, minimal external information

On the declared plant `target/damaged/broken` with actions `keep/repair` and a
constant internal readout:

- endogenous constant-sensor controllers up to `|C|<=3`: **2 / 16 / 216
  controllers scanned, 0 valid** for `|C|=1,2,3`;
- open-loop clocked action sequences of length 4: **16 sequences, 0 valid**;
- a **1-bit external damage notification** gives a valid policy for damage
  times `0,1,2` (all restore target) — minimal external information reported as
  1 bit per step for this declared protocol;
- refining the internal sensor to 2 cells yields memoryless endogenous
  regulators: working partitions `[[0],[1,2]]` and `[[0,2],[1]]` (1 valid
  policy each);
- **scripted alias:** the same observed trajectory hash is produced by an
  endogenous sensor loop and by an external script replaying the same actions.
  On a held-out damage scenario the endogenous controller repairs the target
  while the script fails (`scripted_alias` records both trajectories).

Hence any externally scripted schedule, clock, external readout or external
actuator write is not endogenous; minimal controller/external-information
requirements are exact for the declared controller class and horizon.

---

## 7. T9 — sufficiency and composition

- **Product composition:** the direct product of the validated thermostat plant
  with itself (`9` states, `9` disturbances, `4` actions, 4-cell product sensor
  partition and product memoryless controller) satisfies exact invariance,
  restoration, excess resistance and fluctuation persistence
  (`product.all_hold=true`, `product_requisite_action_pairs_used=2`).
- **Cycle criterion for repeated recovery:** for a finite deterministic map
  `f` and target `A`, every `f`-cycle is contained in `A` iff every state
  eventually enters `A` and stays. Exhaustively checked on all maps for
  `|S|<=3` and all nonempty targets: **202 checks, 0 mismatches**. Applied to
  the thermostat operating subset `{below,target}` with repeated supply
  recovery, the trajectory enters target and stays.

---

## 8. T10 — gauge / representation flip witnesses

Five exact witnesses (all internal checks true):

1. **CA Rule 170, `N=8`, pure-shift background `01`** (`p=2, s=1, L=2`, 6/6
   background checks): seed `01100101`, trajectory rows 7, defect count 2 all
   times. Translation shifts `1,2,3` commute with evolution (3/3), raw
   trajectory hashes differ (3/3), canonical rotation-normalized hash equal
   (3/3), target invariant (3/3). Temporal origin at `t=2` reproduces the exact
   tail. Narrow window `[0,2)` flips the target verdict; background phase 1
   changes defect counts; an exact-row target flips `PERSIST` on the same
   trajectory.
2. **FSM action/memory relabeling:** action permutation `(1,0)` preserves all
   spec flags while changing the plant hash; memory relabeling changes the
   controller hash while preserving all probed trajectories (9 behavior checks).
3. **Sensor coarsening:** fine 2-cell partition yields `INTERNAL/SENSOR/
   ACTUATOR/FEEDBACK/ENDOGENOUS/REQUISITE` true and all properties hold;
   coarse 1-cell partition flips them false and properties fail.
4. **Readout/target-class flip:** identical closed-loop trajectory gives
   `PERSIST=false` under target `{1}` and `PERSIST=true` under target `{0,1}`.
5. **Endogenous/exogenous scripted alias:** identical observed trajectory hash,
   divergent held-out behaviour, classifications flip.

Intrinsic statements are exactly those invariant under the declared gauge
actions; background, caps, readout, window, target, orientation and
decomposition are declared choices that can flip verdicts.

---

## 9. T11 — ECA panel bounded cybernetic classification

Declared panel (15 rules): required `110,54,184,30,45,22,90,0,255` plus
controls `170,204,232,8,60,102`. Backgrounds are the Stage-A A3 primary
pure-shift backgrounds, independently verified: **15/15 exact matches** on
`p, shift_s_raw, L`. Ring width: least multiple of `p >= 12` (Rule 110
`N=14`, Rule 54 `N=16`, others `N=12`). Caps: horizon 24, cycle cap 4000,
observation steps 6, recovery/excess horizons 16, target defect count 1.
Readout = defect count relative to the declared background phase at the
current time; response rows are declared internal-state representatives
`0=damaged/background`, `1=intact single defect`, `2=two-defect overgrowth`;
resource events `supply` (flip at center+2) and `excess` (3-cell block at
center+4..6); `damage` (flip center) recorded separately and excluded from
actuator/requisite variety.

Exact category counts: **`conditional_response_not_homeostatic: 10`**,
**`persistence_only: 2`** (Rules 170, 204), **`non_regulating: 3`** (Rules
0, 255, 8). **Zero `endogenous_homeostatic_candidate`**. 0 axiom violations.
Negative controls (Rules 0/255 collapse, 204 identity, 184 conservation) pass
126/126 checks each.

Per-rule summary (base flags: `I=INTERNAL, S=SENSOR, A=ACTUATOR, M=MEMORY,
P=PERSIST, R=RESTORE, O=OVERGROWTH, F=FLUCT, Q=REQUISITE`):

| rule | bg (p,L) | N | I | S | A | M | P | R | O | F | Q | category |
|---:|---|---:|-|-|-|-|-|-|-|-|-|---|
| 110 | (14,7) | 14 | T | T | T | T | F | F | F | F | F | conditional_response_not_homeostatic |
| 54 | (8,8) | 16 | T | T | T | T | F | F | F | F | T | conditional_response_not_homeostatic |
| 184 | (2,2) | 12 | T | T | T | F | T | F | F | F | T | conditional_response_not_homeostatic |
| 30 | (1,1) | 12 | T | T | T | T | F | F | F | F | F | conditional_response_not_homeostatic |
| 45 | (3,1) | 12 | T | T | T | T | F | F | F | F | T | conditional_response_not_homeostatic |
| 22 | (1,1) | 12 | T | T | T | T | F | F | F | F | T | conditional_response_not_homeostatic |
| 90 | (1,1) | 12 | T | T | T | T | F | F | F | F | F | conditional_response_not_homeostatic |
| 0 | (1,1) | 12 | T | T | F | F | F | F | F | F | F | non_regulating |
| 255 | (1,1) | 12 | T | T | F | F | F | F | F | F | F | non_regulating |
| 170 | (1,1) | 12 | T | T | F | F | T | F | F | F | F | persistence_only |
| 204 | (1,1) | 12 | T | T | F | F | T | F | F | F | F | persistence_only |
| 232 | (6,1) | 12 | T | T | T | T | T | F | F | F | F | conditional_response_not_homeostatic |
| 8 | (1,1) | 12 | T | T | F | F | F | F | F | F | F | non_regulating |
| 60 | (1,1) | 12 | T | T | T | T | F | F | F | F | T | conditional_response_not_homeostatic |
| 102 | (1,1) | 12 | T | T | T | T | F | F | F | F | T | conditional_response_not_homeostatic |

**Honest bounded negative:** no declared panel rule satisfies
`HOMEOSTATIC_REGULATION`; ten rules exhibit a non-constant response to the
declared supply events under the declared internal-state representatives, but
none satisfies persistence+set-point+restoration+overgrowth-resistance+
fluctuation-persistence+requisite variety together. These verdicts are relative
to the declared probe rows, fixed event anchors, readout, backgrounds and caps;
`ENDOGENOUS` here is the operational predicate
`FEEDBACK ∧ ¬EXT_CONTROL_PRESENT`, not a claim of maintenance.

---

## 10. T12 — Rule-54 general temporal-cycle family

Background verified: `p=4, L=4`, `F_54(1000)=1101` not a rotation,
`pure_shift_applicable=false`, raw/signed `s=null`, 8/8 background checks 0
failures. Own catalog construction (even orders from aligned domain seed, odd
orders by one safe M uptake) independently reproduces Stage-A A2 baseline
catalog **11/11 orders** exactly on period, cycle-row SHA-256, cycle-key
SHA-256, component counts and defect counts. `A4`: period 4, start 0,
components `[4,4,4,4]`, defects `[4,5,4,5]`, rows SHA
`ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`, key SHA
`c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`
(matches Stage-A).

Own bounded evaluations (caps: orders 2..6, phases 0/2, safe margin 8, cycle
cap 4000 for uptake; deletion cycle cap 600):

- **Safe uptake:** `286/286` trials grow the order by one (`A_n -> A_{n+1}`);
  0 same-order refusals, 0 other, 0 capped. Uptake is unconditional on
  phase/order/species within the declared safe channel.
- **Component deletion:** `30` deletions; `6` interior component deletions,
  `5` restored, `0` boundary components restored (`0/24`). All declared damage
  restoration is false; `defect_count` readout has **2 alias pairs** with
  opposite repair outcomes (witness defect count 7).
- **Excess resources:** injecting 2 safe anchors into A4 phase 0 yields
  `A6` for both M (anchors `[4,5]`) and P (anchors `[3,4]`); overgrowth is
  **not resisted**.
- **Autonomous fluctuations:** component deletion followed by nominal steps
  without resource does not restore A4 (`all_pass=false`). Stage-A external
  schedules that restore are externally imposed (data only) and are not
  endogenous.
- **Cybernetic vector:** `INTERNAL=T, SENSOR=T, ACTUATOR=F, MEMORY=T (readout
  alias), SETPOINT=T, PERSIST=T, RESTORE=F, OVERGROWTH=F, FLUCT=F,
  REQUISITE=F, EXT_CONTROL_PRESENT=F`, derived `FEEDBACK=F, ENDOGENOUS=F,
  EXOGENOUS=F, PERSIST_ONLY=T, MAINTAIN=F, HOMEOSTATIC=F`. Category
  `persistence_only`.
- **Requisite variety detail:** required modes are `{below: uptake; above:
  refuse or decay}` with `tau=2`; observed safe-resource modes are only
  `{uptake}`, so `REQUISITE=false` (actuator-authority/variety obstruction).

This is a bounded negative for the declared safe-anchor resource channel and
caps. Stage-A nonlocal two-site conditional tokens are outside this declared
channel and are not imported as endogenous actuators; whether a localized ECA
organization under another declared channel/convention realizes a closed
set-point loop remains open (OQ1).

---

## 11. Checks, provenance, determinism

- `results.json["checks"]`: **90 exact check items, 0 failures**.
- Prior Stage-A JSON parsed read-only with recorded SHA-256, bytes and selected
  extracted fields: A1 `homeo_formalism`, A2 `rule54_thermostat`, A3
  `panel_homeostasis`, A5 `bench`, A6 `competitive_thermostat` and A4
  `minimal_conditions`. No sibling-lane code is imported.
- `manifest.json` records `results_sha256`, `results_bytes`, repo-relative
  `source_sha256` for all owned files, `command`, `test_command`, caps and
  theorem/check/claim counts. Re-running `run_all` reproduces byte-identical
  `data/results.json`; the test suite asserts exact equality between
  `run_all.build_results()` and the committed JSON and verifies every manifest
  source hash.

---

## 12. Limitations and strongest objections

1. All statements are exact finite certificates under declared caps; the
   requisite-variety scan covers `|D|<=4, |U|<=3` only; the thermostat scans
   cover 3-state plants and declared policy classes; bounded scans never prove
   asymptotic/unbounded claims.
2. The predicate truth table is truth-functional over the declared formulas;
   operational dependencies beyond the formulas are tested separately on the
   concrete finite suite.
3. Panel and Rule-54 verdicts are relative to declared backgrounds, readout
   rows, fixed event anchors, target classes and caps; the gauge witnesses
   explicitly show verdict flips under changed declarations.
4. `ENDOGENOUS` is operational `FEEDBACK ∧ ¬EXT_CONTROL_PRESENT`; it does not
   assert maintenance. `HOMEOSTATIC_REGULATION` requires the full conjunction.
5. The good-regulator theorem is a finite partition/cardinality analog of
   Conant–Ashby, not the full stochastic/control-theoretic theorem; the
   endogenous/exogenous controller class is deterministic finite Mealy.
6. Rule-54 deletion/uptake counts are own bounded subsets under different
   catalog conventions from some Stage-A tables (baseline vs extended catalog);
   only the exact baseline catalog reproduction is claimed as matching Stage-A.
7. No biological-agency, actual-life, physical-thermostat/hardware,
   physical-constant, completed-theory-of-regulation or absolute priority claim
   is made.

---

## 13. Next step

Stage-C adversarial lanes should independently re-derive the requisite-variety
cardinality/context characterization, the good-regulator partition theorem,
the feedback/polarity/obstruction certificates and the gauge flip witnesses;
audit the panel readout-row and event-anchor conventions and the bounded
Rule-54 negative; and test whether any localized ECA organization under an
explicitly declared alternative channel/background meets
`HOMEOSTATIC_REGULATION` (open question OQ1).
