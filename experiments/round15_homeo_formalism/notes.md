# Round-15 lane A1 — `homeostasis-formalism` (endogenous homeostatic regulation)

Owner: `round15-homeostasis-formalism`. Round: `15`. Lane directory:
`experiments/round15_homeo_formalism/`. Owned test file:
`tests/test_round15_homeo_formalism.py`.

Owned files:

- `experiments/round15_homeo_formalism/__init__.py`
- `experiments/round15_homeo_formalism/core.py` — exact conventions, finite
  control/CA schemas, trajectory engine, observations/readout/target class,
  uptake response table (`REG_INTERNAL`), exact `do()` causal graph,
  persistence/restoration/overgrowth/fluctuation evaluators, external-control
  ablation, predicate formulas/axioms, exhaustive truth table and headline
  coverage, CA gauge/intervention helpers.
- `experiments/round15_homeo_formalism/cases.py` — synthetic reference models,
  CA gauge/uptake witnesses and the declared headline implication ledger.
- `experiments/round15_homeo_formalism/run_all.py` — deterministic driver
  writing `data/results.json` and `manifest.json`.
- `experiments/round15_homeo_formalism/notes.md` (this file)
- `experiments/round15_homeo_formalism/claims.tsv`
- `tests/test_round15_homeo_formalism.py`

Reproduce from the repository root:

```bash
python3 -m experiments.round15_homeo_formalism.run_all
python3 -m pytest -q tests/test_round15_homeo_formalism.py
```

**Evidence type:** exact integer / Boolean / finite-set arithmetic and SHA-256
over deterministic ASCII JSON. No floating point, RNG, wall clock or
unordered-iteration dependence. **Status labels:** `proved`,
`independently reproduced`, `numerically supported`, `conjectural`, `refuted`.
Every scan is bounded by declared finite caps; bounded scans never establish
unbounded, asymptotic or absolute claims. No biological-agency, actual-life,
physical-thermostat/hardware, physical-constant, completed-theory or absolute
“first thermostat in the universe” claim is made. “Organization”, “homeostasis”,
“repair”, “uptake”, “regulation” and “thermostat” are operational terms under
the declared finite definitions and caps.

This is a **Stage-A scoping/model milestone**: it supplies exact operational
definitions, a reference implementation and synthetic witnesses; it does not
claim a CA closure theorem or construct an endogenous CA thermostat. The
Rule-54 / panel candidate search belongs to the Stage-A discovery lanes
(A2/A3/A6) and Stage-B mechanism lanes.

## 0. Canonical conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring: cell `i` is bit `i`, cell `0` leftmost; neighbours `(i-1) mod N` and
  `(i+1) mod N`. Line: cells `0..n-1` with declared boundary/background bits.
- Shift: `shift_s(w)[i] = w[(i-s) mod p]`; pattern moves right for `s > 0`.
- Pure-shift background: word `w` of minimal period `p` with `F_R(w)=shift_s(w)`,
  temporal period `L = p/gcd(p,s)`,
  `B_t[i] = w[(i - s*t - phase) mod p]`; report raw `s` and `s mod p`.
- General temporal-cycle background: declared `words` `B_0..B_{L-1}` with
  `B_t[i] = words[(cycle_phase + t) mod L][(i - phase_shift) mod p]`; raw/signed
  `s = null` (as in the Round-14 Rule-54 baseline).
- Defect: `D_t = X_t XOR B_t` relative to the declared background phase.
- Exactness: exact integer/Boolean/finite-set arithmetic and SHA-256 over
  deterministic ASCII JSON; no floating point, RNG, wall clock or unordered
  iteration.

## 1. Data model and definitions

Machine-readable definitions are in `data/results.json["formalism"]` and the
20-entry `axiom_census` A1–A20.

### 1.1 Finite control schema (`finite_control`)

A declared model has:

- `structure_levels`: finite structural/observable alphabet `w` (here
  `0..4`); `memory_states`: finite internal controller/memory alphabet `m`
  (`H`,`S`); `env_levels`: resource supply names mapped to declared numeric
  amounts (`none=0`, `nominal=1`, `excess=2`), with declared `nominal_env` and
  `overgrowth_bound`;
- `target_class`: a declared set-point/readout predicate on observations;
- `initial_state = [w, m]`, an explicit deterministic transition table
  `w|m|env -> [w', m']` (the declared microscopic rule);
- `has_uptake_channel` and `uptake_probe` (structure, memory states, supply
  levels, declared `baseline_supply`, steps);
- `schedules`: `persist`, `damage_trials`, `excess`, `fluctuation`,
  `external_control`.

### 1.2 ECA ring schema (`eca_ring`)

A declared model has `rule`, `n`, `background` (pure-shift or general cycle),
`initial_word`, `window`, `target_class`, `gauge`, `supply_actions`
(env level -> exact cell mask applied before stepping), `uptake_probe` and
`schedules`. Exact evolution is synchronous radius-one ring stepping; cell-level
interventions are applied at declared times; row/trajectory SHA-256 hashes are
computed deterministically.

### 1.3 Internal state/readout and target/set-point class

Observations are recorded at every `t in 0..H`:

- finite: `{t, state, structure, memory, readout}`;
- CA: `{t, row_word, background_word, defect_positions, defect_count,
  defect_signature, ones_count, window, window_word, window_ones,
  window_defect_positions, window_defect_count, readout}`.

Target-class predicates: `structure_equals`, `structure_in`,
`structure_at_most`, `state_equals`, `defect_count_equals/in/at_most`,
`defect_signature_equals`, `window_defect_count_equals`, `window_ones_equals`,
`ones_count_equals`, `window_word_equals`, `row_word_equals`.

Declared gauge/representation components (A6, A18): spatial translation on the
ring, temporal origin/time-shift of the trajectory, background/ether phase,
declared reflection (only if declared), readout/target-class declaration,
observation window and internal-memory label relabeling. **Intrinsic** means
invariant under the declared gauge action; target class, readout, window,
background, caps and decomposition are declared choices. Predicate truth is
always relative to them.

### 1.4 Disturbance/environment schedule

- `persist`: `{env_sequence, horizon, optional initial_state}` — no damage and
  no external control.
- `damage_trials`: list of `{id, time, event, env_sequence, horizon,
  recovery_T}`; events are applied at the declared time after the step (and
  after any external-control event at that time).
- `excess`: `{env_sequence, horizon}` with supply levels above nominal.
- `fluctuation`: `{episodes: [{id, disturbance, recovery_steps, recovery_T}]}`
  — disturbance sequence followed by nominal recovery steps.
- `external_control`: list of `{t, kind, payload}` external moment-to-moment
  control events writing organization state outside the microscopic rule.

Ordering convention in `run_model_trajectory`: environment supply for step
`t -> t+1` is `env_sequence[t]`; at time `t` external-control events are applied
first, then damage/intervention events, then the state is recorded and observed.
Environment resource supply/damage is an **exogenous disturbance**, not external
control (A8); external control is declared schedule writing of organization
state/internal component outside the microscopic rule.

## 2. Internal-state-conditioned uptake/refusal (`REG_INTERNAL`)

For a declared uptake channel and probe, the exact response table is:

```
raw_delta[r][e]      = observable_after(r, e) - observable_before(r)
response[r][e]       = raw_delta[r][e] - raw_delta[r][baseline_supply]
category[r][e]       = uptake if response > 0; decay if response < 0; refuse if 0
```

`REG_INTERNAL` holds iff `has_uptake_channel` is true and the response table is
non-constant in the internal-readout coordinate:
`exists r1 != r2, e : response[r1][e] != response[r2][e]`.
A missing uptake channel yields `evaluated=false, REG_INTERNAL=false` (never
vacuously true).

Exact positive witness `M_ENDO_POS`: probe structure 1, baseline `none`,
`raw_delta(H,none)=-1`, `(H,nominal)=+1`, `(H,excess)=+1`,
`(S,none)=-1`, `(S,nominal)=0`, `(S,excess)=0`; response table
`H={nominal:2,excess:2}`, `S={nominal:1,excess:1}`; `REG_INTERNAL=true`.
Exact CA witness `CA_RULE54_UPTAKE_W7` (Rule 54, `N=7`, zero background): internal
marker off (`0000000`) vs on (`1000000`), supply `none` vs flip cell 2,
observable test cell 1. Raw deltas off `{none:0, nominal:1}`, on
`{none:1, nominal:1}`; response table off `{none:0, nominal:1}`, on
`{none:0, nominal:0}` → `REG_INTERNAL=true`.

## 3. Causal interventions and causal loop/feedback graph

Intervention semantics are kept strictly separate (A13): `do_internal` (set
internal component `m`), `do_structure` (set structural component `w` / CA
cells), `do_env` (change declared supply level), `do_damage` (structural damage
at declared time), `do_actuator` (external control write outside the rule),
`do_readout` (change readout/window/target class only), `do_background` (change
declared background/gauge only). After any intervention the exact declared
dynamics resume.

The causal graph (A14) is built from exact one-step probes over declared finite
alphabets:

- **sensor edge `STRUCT -> INTERNAL`**: there exist `m, e, w_a != w_b` whose
  next internal state differs;
- **actuator edge `INTERNAL -> UPTAKE`**: the exact declared uptake response
  table is non-constant in the internal-state coordinate (same condition as
  `REG_INTERNAL`);
- **response edge `UPTAKE -> STRUCT`**: a differing response/delta yields a
  differing next structure (`w' = w + delta`);
- `INTERNAL_FEEDBACK = sensor_edge and actuator_edge and response_edge`, i.e. a
  closed `INTERNAL -> UPTAKE -> STRUCT -> INTERNAL` cycle.

Consequently `INTERNAL_FEEDBACK -> REG_INTERNAL` is definitional (axiom AX1).
The CA causal graph is not computed for `eca_ring` models in this lane
(`available=false`); CA models are used for exact evolution, gauge and cell-level
`do()` intervention witnesses.

## 4. Exact predicates

Base atoms (8): `PERSIST`, `REG_INTERNAL`, `RESTORE`, `OVERGROWTH_RESIST`,
`FLUCT_PERSIST`, `INTERNAL_FEEDBACK`, `EXT_CONTROL_PRESENT`,
`EXT_CONTROL_REQUIRED`.

Derived predicate formulas:

```
ENDOGENOUS             = INTERNAL_FEEDBACK and not EXT_CONTROL_PRESENT
EXOGENOUS              = EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED
MAINTAIN               = PERSIST and REG_INTERNAL and RESTORE and
                         OVERGROWTH_RESIST and FLUCT_PERSIST
PERSIST_ONLY           = PERSIST and not REG_INTERNAL and not RESTORE and
                         not OVERGROWTH_RESIST and not EXT_CONTROL_PRESENT
HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS
```

Exact operational definitions:

- `PERSIST`: the exact unperturbed trajectory (declared persist schedule, no
  damage, no external control) is in the target class at every `t in 0..H`,
  with `H >= 1`.
- `REG_INTERNAL`: as in §2.
- `RESTORE`: requires a non-empty declared damage set. For each trial the damaged
  state at `time` is outside the target class, and the exact **autonomous**
  trajectory (external control disabled) re-enters the target class within
  `recovery_T` steps and stays in class through the declared horizon. Empty
  damage sets are false, not vacuously true.
- `OVERGROWTH_RESIST`: requires a declared uptake channel and a non-empty excess
  schedule with supply above nominal. The autonomous trajectory is in the
  bounded target class at every `t` through `H` (size ≤ `overgrowth_bound`) and
  exhibits a refusal/decay/saturation signature (size delta ≤ 0 on an
  excess-supplied step). Missing channel or trivial excess schedule is false.
- `FLUCT_PERSIST`: requires a declared uptake channel and non-empty fluctuation
  episodes. Each episode starts in the target class, has non-trivial
  disturbance (a level differs from nominal), `recovery_T <= recovery_steps`,
  and the autonomous trajectory is in the target class at every
  `t >= disturbance_steps + recovery_T` through the episode horizon.
- `INTERNAL_FEEDBACK`: as in §3.
- `EXT_CONTROL_PRESENT`: the model declares a non-empty `external_control`
  schedule.
- `EXT_CONTROL_REQUIRED`: ablation result; at least one of
  `PERSIST/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST` is true with external
  control enabled and false with external control disabled.
- `ENDOGENOUS`: `INTERNAL_FEEDBACK and not EXT_CONTROL_PRESENT`.
- `EXOGENOUS`: `EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED`.
- `MAINTAIN`, `PERSIST_ONLY`, `HOMEOSTATIC_REGULATION`: formulas above.

Definitional axioms (A17), verified with 0 violations on all 11 concrete models:

```
AX1  INTERNAL_FEEDBACK      -> REG_INTERNAL
AX2  EXT_CONTROL_REQUIRED   -> EXT_CONTROL_PRESENT
AX3  MAINTAIN               -> not EXT_CONTROL_REQUIRED
```

## 5. Truth table and concrete model suite

The truth table is exact over all `2^8 = 256` assignments of the 8 base atoms,
filtered by AX1–AX3: **142 admissible, 114 inadmissible** assignments. Over all
ordered pairs of the 13 predicates there are **21 valid implications and 135
non-implications**. The valid implications are the definitional/axiomatic ones:
`INTERNAL_FEEDBACK -> REG_INTERNAL`, `EXT_CONTROL_REQUIRED -> EXT_CONTROL_PRESENT`
and `-> EXOGENOUS`, `ENDOGENOUS -> REG_INTERNAL/INTERNAL_FEEDBACK`,
`EXOGENOUS -> EXT_CONTROL_PRESENT/EXT_CONTROL_REQUIRED`, `MAINTAIN ->` each of
its five conjuncts, `PERSIST_ONLY -> PERSIST`, and
`HOMEOSTATIC_REGULATION -> MAINTAIN/INTERNAL_FEEDBACK/ENDOGENOUS` and each of
`MAINTAIN`'s conjuncts. All truth-table implications are truth-functional over
the declared formulas; operational dependencies beyond the formulas are
separately tested on the concrete suite.

### 5.1 Reference models and exact vectors (11 models, 0 axiom violations)

| model | PERSIST | REG_INT | RESTORE | OVERGR | FLUCT | LOOP | EXT_P | EXT_R | ENDO | EXOG | MAINTAIN | PERSIST_ONLY | HOMEOST |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M_ENDO_POS` | T | T | T | T | T | T | F | F | T | F | T | F | T |
| `M_PERSIST_FIXED` | T | F | F | F | F | F | F | F | F | F | F | T | F |
| `M_STRUCTURE_ONLY` | T | F | T | T | T | F | F | F | F | F | F | F | F |
| `M_NO_SENSOR` | T | T | T | T | T | F | F | F | F | F | T | F | F |
| `M_OVERGROWTH_SUSCEPTIBLE` | F | T | F | F | F | T | F | F | T | F | F | F | F |
| `M_SLOW_RECOVERY` | T | F | T | T | F | F | F | F | F | F | F | F | F |
| `M_FLUCT_NO_OVERGROWTH` | F | F | F | F | T | F | F | F | F | F | F | F | F |
| `M_EXOGENOUS_FORCED` | F | F | F | F | F | F | T | T | F | T | F | F | F |
| `M_EXTERNAL_RESTORE` | T | T | F | T | T | T | T | T | F | T | F | F | F |
| `M_EXTERNAL_REDUNDANT` | T | T | T | T | T | T | T | F | F | F | T | F | F |
| `M_ENDO_POS_RELABELED` | T | T | T | T | T | T | F | F | T | F | T | F | T |

Exact evidence highlights:

- **Positive endogenous homeostat `M_ENDO_POS`**: persist states
  `['2|S', ...]` (9 states, target all times); damage `drop_to_0_at_t2`
  returns in 3 steps (`2|S,2|S,0|S,0|H,1|H,2|S,...`), `drop_to_1_at_t2` in 2
  steps; excess sizes `[2,2,2,2,2,2,2,2,2]` with refusal steps all `0..7`;
  all three fluctuation episodes pass; causal graph includes all six edges
  (sensor/actuator/response closed loop).
- **Persistence-only `M_PERSIST_FIXED`**: `PERSIST_ONLY=true`, all regulation
  atoms false.
- **Structure-only responder `M_STRUCTURE_ONLY`**: PERSIST/RESTORE/
  OVERGROWTH_RESIST/FLUCT_PERSIST all true but `REG_INTERNAL=false` and
  `INTERNAL_FEEDBACK=false`, so `MAINTAIN=false` (refutes
  `PERSIST∧RESTORE∧OVERGROWTH_RESIST∧FLUCT_PERSIST -> MAINTAIN` and
  `RESTORE -> REG_INTERNAL`).
- **Open-loop internal gating `M_NO_SENSOR`**: `MAINTAIN=true`,
  `INTERNAL_FEEDBACK=false`, `ENDOGENOUS=false` (refutes `MAINTAIN -> ENDOGENOUS`
  and `MAINTAIN -> INTERNAL_FEEDBACK`).
- **Endogenous feedback without set-point `M_OVERGROWTH_SUSCEPTIBLE`**:
  `ENDOGENOUS=true`, `REG_INTERNAL=true`, `INTERNAL_FEEDBACK=true`, `MAINTAIN=false`
  (refutes `ENDOGENOUS -> MAINTAIN`, `ENDOGENOUS -> PERSIST/RESTORE/OVERGROWTH_RESIST`).
- **Slow recovery `M_SLOW_RECOVERY`**: `OVERGROWTH_RESIST=true`,
  `FLUCT_PERSIST=false` (refutes `OVERGROWTH_RESIST -> FLUCT_PERSIST`).
- **Fluctuation-only `M_FLUCT_NO_OVERGROWTH`**: `FLUCT_PERSIST=true`,
  `OVERGROWTH_RESIST=false` (refutes `FLUCT_PERSIST -> OVERGROWTH_RESIST`).
- **Externally forced `M_EXOGENOUS_FORCED`**: autonomous `PERSIST=false`,
  `RESTORE=false`; with external control the ablation gains `PERSIST` and
  `RESTORE`; `EXOGENOUS=true`, `ENDOGENOUS=false`.
- **Exogenous with internal feedback `M_EXTERNAL_RESTORE`**: `REG_INTERNAL=true`,
  `INTERNAL_FEEDBACK=true`, `PERSIST/OVERGROWTH_RESIST/FLUCT_PERSIST=true`,
  autonomous `RESTORE=false` (declared `w==0` dead zone); external control
  gains `RESTORE`; `EXOGENOUS=true`, `MAINTAIN=false`.
- **Redundant external control gap `M_EXTERNAL_REDUNDANT`**: positive model plus
  no-op `t=0` control events; `MAINTAIN=true`, `EXT_CONTROL_PRESENT=true`,
  `EXT_CONTROL_REQUIRED=false` → `ENDOGENOUS=false` and `EXOGENOUS=false`. This
  is an explicit classification gap (declared external control present but not
  required); it is reported, not hidden.
- **Relabeled representation `M_ENDO_POS_RELABELED`**: identical predicate
  vector to `M_ENDO_POS`, state labels `2|H` vs `2|S`, raw trajectory hashes
  differ.

Declared headline ledger: 59 entries, 27 valid (all truth-table-valid, 0
concrete violations), 32 invalid, **32/32 covered by concrete models**.

## 6. Gauge / identifiability witnesses (exact)

- **CA witness `CA_RULE170_BG01_W8`**: Rule 170, ring `N=8`, pure-shift
  background `01` (`shift_raw=-1`, `shift mod p = 1`, `p=2`, `L=2`, exact
  `F_R(B_t)=B_{t+1}` verified 6/6 checks, 0 mismatches), initial row
  `01100101` (two-cell defect at cells 2,3). Exact rows:
  `01100101, 11001010, 10010101, 00101011, 01010110, 10101100, 01011001`;
  base trajectory SHA-256
  `2c4f3ab33251e020810601c298ca1827f4a6395aa43678439897f34af7101325`,
  canonical rotation-normalized trajectory SHA-256
  `777ce4b411d884f1ce3884a69065fdc86d3683ce4add6b62bb52b7d42d656a2f`.
  Target `window_defect_count_equals 2` holds at all 7 times.
- **Translation gauge**: shifts `1,2,3` commute exactly with evolution
  (3/3), raw trajectory hashes differ (3/3: `171cb1...`, `948812...`, `0e477c...`),
  canonical rotation-normalized hash equal (3/3), target invariant (3/3).
- **Temporal-origin gauge**: starting from state/background at `t_shift=2`
  reproduces the exact tail (6 rows), raw trajectory hash differs
  (`87f0f23f...`), target invariant.
- **Window sensitivity**: full window target true at all 7 times; narrow
  interval `[0,2)` target fails at times `[0,1,3,4,5,6]` (narrow defect counts
  `[0,1,2,1,0,0,0]`) → verdict changes with declared window.
- **Background-phase mismatch**: declared phase 0 vs 1 gives defect sets
  `[2,3]` vs `[0,1,4,5,6,7]`; gap signatures `[1,7]` vs `[1,1,1,1,1,3]` differ
  → raw defect readout is phase-declaration sensitive.
- **Readout/target-class sensitivity**: the same exact trajectory of
  `M_OVERGROWTH_SUSCEPTIBLE` (`state_sequence` SHA-256 `1db4bed7...`, states
  `2|H,3|S,3|S,...`) gives `PERSIST=false` under fine target
  `structure_equals 2` and `PERSIST=true` under coarse target
  `structure_in {2,3}`.
- **CA `do()` intervention evidence**: `do_damage` flip cells `[2,3]` at `t=1`
  changes trajectory hash (`792bb3...` vs base `2c4f3a...`); `do_actuator`
  external-control `set_cells [2,3]=1` at `t=1` changes trajectory hash
  (`8b6a2d...`).

## 7. Checks and provenance

- `data/results.json` contains **90 exact checks, 0 failures**.
- Prior artifacts parsed read-only as data (no code import) with SHA-256:
  - `experiments/round14_competitive_hunt/data/results.json`: Rule 54 general
    cycle background `["1000","1101","0010","0111"]`, `p=4`, `L=4`,
    `pure_shift_applicable=false`, raw/signed `s=null`; named classes 14;
    resource growth total success 255 with 255 safe anchors; A4 component damage
    352/466 safe success across 16 phase/component rows; sustained all-M 4/4
    rounds, cell-step cost 12400, 4 damage events, 4 resource uptake events;
    region repair autonomous target 0/80 (length 2), 16/80 (length 3), 0/80
    (length 4); reproduction obstruction `reproduce_with_heritable_variation_found=false`,
    480 trials, 31 separated multi-object, 0 period-4 separated.
  - `experiments/round14_org_formalism/data/results.json`: 128-model truth table,
    implication/non-implication counts parsed read-only.
  - `experiments/round14_cybernetic/data/results.json`: 54 valid implications,
    366 non-implications parsed read-only.
- These baseline values are used only as declared provenance/starting point;
  this lane does not re-run the Rule-54 experiments and makes no claim about
  their correctness beyond recorded SHA-256 and parsed fields.

## 8. Limitations

1. Stage-A scoping/formalism milestone: no CA closure theorem, no CA endogenous
   thermostat existence and no biological-agency/life claim.
2. All predicate values are finite-cap evidence relative to declared models,
   schedules, readouts, target classes and caps; no unbounded/asymptotic claim.
3. The `finite_control` models are synthetic reference schemas; constructing an
   endogenous homeostatic thermostat in Rule-54 (or another declared ECA
   rule/background) is left to A2/A3/A6 and Stage-B.
4. The CA causal loop graph is not evaluated here; `INTERNAL_FEEDBACK` is
   computed only on finite-control models.
5. `RESTORE`, `OVERGROWTH_RESIST`, `FLUCT_PERSIST` are evaluated autonomously
   (external control disabled); the external-control ablation separately records
   what external control would gain. A declared external control present but
   not required is neither `ENDOGENOUS` nor `EXOGENOUS` (explicit witness).
6. Target class, readout, window, background/phase, translation/temporal-origin
   gauge and relabeling are declared representation choices; both invariance and
   sensitivity are witnessed, and no readout-free/representation-free property
   is claimed.
7. The truth table is exact over the declared Boolean formulas; it cannot rule
   out operational dependencies not expressible as those truth functions (the
   concrete suite and evaluator definitions are the separable check).

## 9. Next step

Stage-A/B lanes can reuse `core.py` schemas and evaluators for Rule-54 and panel
candidate witnesses: declare the model schema, schedules, target class/gauge/
readout, exact trajectories/hashes, uptake response table, causal graph,
external-control ablation and finite caps. Any endogenous CA thermostat claim
must supply exact witnesses for `REG_INTERNAL`, `RESTORE`, `OVERGROWTH_RESIST`,
`FLUCT_PERSIST`, `INTERNAL_FEEDBACK` and no external control, or an explicit
bounded obstruction.
