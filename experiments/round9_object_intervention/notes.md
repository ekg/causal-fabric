# Round-9 lane `object-intervention` — controlled boundary interventions for cybernetic identification

Status labels: **proved** (definitional identity plus an exact finite check or exhaustive finite enumeration inside the stated caps), **refuted** only where stated. All computations are exact integer/Boolean operations (`experiments/round9_object_intervention/core.py`); no floating point or numerical tolerance appears anywhere. Bounded scans are supporting finite evidence inside the declared caps and are never presented as asymptotic claims.

## 1. Model and declared intervention semantics

The lane reuses the exact open-boundary moving-frame transducers of `experiments/round9_object_theory` (`objects.moving_region_transducer`, exact deterministic Mealy machines `tr.Mealy`):

- ECA rule convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- A moving region `(rule, width, speed)` has state = the core row bits, input ports = the external relative positions needed by one radius-1 step, output readout = the state edge pair (`edge` for width 1, `edge_L, edge_R` for width >= 2, state-only), declared initial set = all states.
- Output convention: `y_t = lam(q_t, u'_t)` is emitted on consuming step `t`; `q_{t+1} = delta(q_t, u'_t)`.

Over a declared horizon `H >= 1` a nominal boundary word is `u = (u_0, ..., u_{H-1})` with input symbol `u_t` whose port `i` bit is `(u_t >> i) & 1`. A policy is a per-step pair of port mask and value mask; the executed input is

`u'_t = (u_t & (all_bits ^ mask_t)) | (value_t & mask_t)`.

The intervention forms are all instances of that one definition:

| form | definition |
|---|---|
| `do(p=v)` at step `t` | mask port `p` at step `t` only, force `v` |
| `clamp(p=v)` over `[s,e)` | mask port `p` to `v` for every `t` in `[s,e)` |
| `freeze(p)` over `[s,e)` | `clamp(p=v_ref)` with `v_ref` = port `p` value in the declared nominal word at `s` |
| `drive(p, values)` | mask port `p` at every step to the declared bit word `values[t]` |
| `cut(p, value=0)` | whole-horizon clamp of port `p` to a declared cut default `d` (0 unless declared) |

Definitional reductions (proved from the representation and also exhaustively checked in `data/results.json`):

1. `cut(p,d)` and `clamp(p,d)` over `[0,H)` have identical mask/value arrays and identical boundary behavior for every state and nominal word. A cut is therefore **not behaviorally identifiable** from a whole-horizon clamp to the same default in this transducer model; it differs only by declared causal interpretation (severed exterior channel vs forced value).
2. `do(p=v)` at step `t` equals `clamp(p=v)` over `[t, t+1)`.
3. `drive(p, [v]*H)` equals whole-horizon `clamp(p=v)`.
4. `freeze(p)` over `[0,H)` on a constant-port nominal word equals the nominal run (identity policy).

Exact finite verification across all seven declared regions (caps `H=3`, seven regions, all declared states and all `4^3=64` input words): **6144** cut-vs-clamp runs with **0** mismatches; **84** do-vs-singleton-clamp policy checks with **0** mismatches; **28** constant-drive-vs-clamp policy checks with **0** mismatches; **48** freeze-on-constant-nominal-vs-identity checks with **0** mismatches (`data/results.json` `semantics_identity_totals`, per-region `semantics_identity_checks`).

A policy's causal effect is the exact trace comparison with the identity-policy baseline on the same initial state and nominal word: the first step where output symbols differ (`immediate` at `t=0`, `delayed` for `t>=1`), first differing output ports, and first state difference step. `policy_effect_experiment` also executes a no-op control (same port mask, nominal bits on those ports) and requires it to equal the baseline exactly.

## 2. Predicates distinguishing sensor / actuator / memory / environment

All predicates are exact functions of a declared transducer, declared initial-state set `S`, declared readout and declared horizon.

- **Sensor under `do`-interventions.** Port `p` is a sensor iff there exist `q in S`, fixed values of the other input ports, and a finite common continuation forcing word such that the two runs with one-step `do(p=0)` vs `do(p=1)` have different output traces. `sensor_intervention_channels` decides this exactly by BFS in the finite state-pair product (no horizon cap) and reports the forcing word, symbols, output traces and states. `finite_horizon_sensor_scan` exhaustively enumerates the bounded version: `|S| * 2**(n_in-1) * (2**n_in)**(H-1)` experiments per port at step 0; `sensor_horizon_ladder` repeats for `H in {1,2,3}`.
- **Actuator / state-controlled output.** An output port is classified immediately as `state_controlled` (exists `q,q' in S` and one-step input `u` with different output bit), `feedthrough` (depends on input but never on state) or `constant`. Additionally `actuator_intervention_report` enumerates all `2**(n_in*H)` forcing words, records how many words admit state control of the output bit, and reports `holdable_values_under_background`: constant output-bit sequences `[v]*H` realizable from some `q in S` when every boundary port is clamped to the declared background symbol.
- **Residual memory beyond immediate I/O.** States share a one-step input/output signature iff `lam(q,u) = lam(q',u)` for all `u`; let `q_io` be the number of signature classes. The depth-`h` behavioral partition (`~_h`) yields `q_h`, and the eventual partition yields `q_inf`. Residual memory beyond immediate I/O exists at horizon `h` iff `q_h > q_io`; the witness gives `q,q' in S` with identical immediate signature and a shared forcing word whose output traces first differ within the horizon. `min_required_horizon` is the exact shortest distinguishing-word length over such collision pairs.
- **Environmental dependence of a declared persistent mode set `A`.** `persistent_mode_states` constructs `A` as the raw states in eventual-quotient classes that are periodic under the constant background symbol and have nonzero readout. `environment_intervention_report` reports background invariance (one step and horizon `H`), single-port flip essentiality, and the minimum Hamming-weight boundary intervention from the background (one step and impulse-then-background) that moves some `q in A` outside `A`, with exact witness. `mode_persistent_under_background` separates actual environmental dependence from a mode set that is already not background-invariant. `environmental_dependence_found` is true iff `A` is nonempty and background-invariant and some boundary intervention pushes a mode state out.

## 3. Exact results (caps: `H = 3`, background symbol `0`, all 2-input moving frames)

### 3.1 Canonical Rule-184 width-2 speed-+1 particle (`rule184_w2_v1_particle`)

- Declared profile `(q=4, state_bits=2, clock_bits=0, input_bits=2, output_bits=2, entries=16, program_bits=40)`; ports `ext_2, ext_3`; readout `edge_L, edge_R`.
- **Sensors:** both ports are exact sensors, both delayed (`differing_step = 1`, immediate false). Eventual witness `ext_2`: state 0, `do(ext_2=0)` symbol 2 vs `do(ext_2=1)` symbol 3 with continuation `[0]`; outputs `[0,0]` vs `[0,2]`, states `[0,0,0]` vs `[0,2,2]`. Finite-horizon scan: `H=1` **0/16** effect experiments for both ports (output is state-only, so a last-step intervention has no output effect within horizon 1); `H=2` total 64, effects `ext_2: 24`, `ext_3: 16`; `H=3` total 256, effects `ext_2: 96`, `ext_3: 64`.
- **Actuators:** both `edge_L` and `edge_R` are `state_controlled`; immediate state witness `edge_L` states 0 vs 1 at input 0, `edge_R` states 0 vs 2; both admit state control for **64/64** forcing words of length 3; `holdable_values_under_background = [0,1]` for both (e.g. under background 0 state 1 gives `edge_L=1` constant, state 2 gives `edge_R=1` constant, state 0 gives both 0).
- **Memory:** no residual memory beyond immediate I/O: `q_io = 4`, `q_h = 4` for `h=1,2,3`, `q_inf = 4`, excess 0 bits, 0 collision pairs.
- **Environment:** declared persistent mode set (all persistent nonzero classes) `A = {1,2}` (`10` and `01` patterns in the comoving frame), background-invariant; no single-port flip leaves `A`; minimum disrupting Hamming distance **2**, witness `q=1, u=3` (flip both `ext_2, ext_3`) going to state 3 (`11`). Restricting to the single particle class `A={1}` gives the same distance **2** and same witness (`single_class_mode_environment.rule184_w2_v1`), matching object-theory claim OT-06.
- **Protocols (10 named policies, all no-op controls match baseline exactly):**
  - single-port `do` or whole-horizon `clamp` to 1 on either `ext_2` or `ext_3` alone: no effect (states stay `1`), even though the two ports jointly matter;
  - joint `do(all_flip)` at `t=0`: states `[1,3,2,2]`, outputs `[1,3,2]` vs baseline `[1,1,1]`, first output difference at `t=1`; it leaves class 1, passes through state 3, lands in state 2 (the `01` persistent mode), and does **not** return to initial quotient class 1 — a finite intervention-driven hysteresis witness;
  - joint `clamp(all_flip)` over the horizon: states `[1,3,3,3]`, held outside `A` for the whole horizon; single-port clamps remain no-ops;
  - `cut_all(0)` and `freeze_all` at nominal 0: equal the baseline exactly;
  - time-resolved joint `do(all_flip)` at `tau=0,1,2`: states `[1,3,2,2]`, `[1,1,3,2]`, `[1,1,1,3]`; output differences first at steps 1, 2, and **none within horizon 3** for `tau=2` although state differs at step 3. Same latency for single-port `do` on `w3`/`w1` where effective.

### 3.2 Rule-184 width-1 speed-+1 particle (`rule184_w1_v1_particle`)

- Profile `(q=2, state_bits=1, input_bits=2, output_bits=1, entries=8, program_bits=10)`; ports `ext_1, ext_2`; readout `edge`.
- Sensors: both exact delayed sensors at step 1; horizon ladder `H=1`: 0/8 effects; `H=2`: 32 total, 8/8 per port; `H=3`: 128 total, 32/32 per port.
- Actuator: `edge` state_controlled, holdable `[0,1]`, 64/64 forcing words state-control.
- Memory: none (`q_io = q_h = q_inf = 2`).
- Environment: `A={1}`, background-invariant; single-port essential `ext_1`; minimum disrupting distance **1**, witness `q=1, u=1` (flip `ext_1`) to state 0; protocol `do(ext_1=1)@t=0` kills the particle: states `[1,0,0,0]`, outputs `[1,0,0]` vs `[1,1,1]`. `do(ext_2=1)` alone and joint all-flip (`u=3`) do not kill it (states stay `1`), so joint intervention can cancel a single-port effect.

### 3.3 Rule-184 width-3 speed-+1 extended particle (`rule184_w3_v1_particle`)

- Profile `(q=7, state_bits=3, input_bits=2, output_bits=2, entries=28, program_bits=98)`; ports `ext_3, ext_4`; readout `edge_L, edge_R`.
- Sensors: both delayed step 1; ladder `H=1`: 0/32; `H=2`: 128 total, 32/32 per port; `H=3`: 512 total, 144/256 (`ext_3`) and 128/256 (`ext_4`).
- Actuators: both ports `state_controlled`, holdable `[0,1]`, 64/64 forcing words.
- **Residual memory:** `q_io = 4`, `q_by_horizon = [4, 6, 7]` at `h=1,2,3`, `q_inf = 7`, excess **1 bit** eventually and within horizon 3; 3 collision pairs all distinguished within horizon 3; `min_required_horizon = 2`. Within-horizon witness: `q=1` (`100`) vs `q=3` (`110`) share immediate output symbol `1`; forcing word `[0,0]` gives outputs `[1,1]` vs `[1,0]` (first difference at step 1), states `[1,1,1]` vs `[3,2,2]`. Eventual witness: `q=0` vs `q=2`, word `[3,0,0]`, outputs `[0,2,2]` vs `[0,2,3]`.
- Environment: declared persistent mode union `A = {1,4,5,7}` is background-invariant; minimum disrupting distance **1** via `ext_3` from `q=4` (`u=1` -> state 2). Restricting to the single particle class `A={1}` gives distance **2** via both `ext_3, ext_4` (`q=1, u=3` -> state 5), matching OT-06. The dependence distance is therefore **relative to the declared mode set**.

### 3.4 Controls and cost-identical collisions

- **Rule-0 inert controls** `rule0_w2_v1_inert_control` (profile equal to canonical `w2` particle: `q=4,state_bits=2,input=2,output=2,entries=16,program=40`) and `rule0_w1_v1_inert_control` (profile equal to `w1` particle: `q=2,state_bits=1,input=2,output=1,entries=8,program=10`): **0 sensors** under every horizon (exact BFS false for every port; ladder 0 effects at `H=1,2,3`), no residual memory (`q_io=q_h=q_inf`), no nontrivial persistent mode; actuators are immediately `state_controlled` but `holdable_values_under_background = [0]` only (the state bit emits its value once and dies to 0 under any boundary input; no forcing word rescues it). For declared candidate mode `A={1}` the mode is not even background-invariant (`background_invariant_one_step = false`, minimum disrupting distance 0 with empty changed-port set); hence `environmental_dependence_found = false`. Protocol table: every policy gives states `[1,0,0,0]`, outputs `[1,0,0]`, no policy changes the baseline.
- **Rule-184 width-1 speed-0 transient** `rule184_w1_v0_transient` (same profile as the `w1` particle): has sensors `ext_-1, ext_1` (delayed step 1; ladder 0, 32, 128 effects) but no nontrivial persistent mode under background 00; candidate mode `A={1}` is not background-invariant (dies to 0 at step 1). Contrasts persistence from sensor presence.
- **Rule-204 width-1 speed-0 static bit** `rule204_w1_v0_static_bit` (same profile `q=2,state_bits=1,input=2,output=1,entries=8,program=10`): 0 sensors, no residual memory, nontrivial static persistent mode `A={1}`, actuator `holdable_values_under_background = [0,1]`, but **no** environmental dependence (no boundary intervention changes the state; minimum disrupting distance `null`). Shows persistent output control without sensors or environmental sensitivity.
- **Cost-identical pairs:** `profiles_equal = true` for `(w2 particle, Rule-0 w2 control)`, `(w1 particle, Rule-0 w1 control)`, and `(w1 particle, Rule-184 w1 speed0 transient)` while persistence and sensor verdicts differ. The declared economy profile therefore does not identify cybernetic capability.

### 3.5 Identifiability limits and refuted inferences

1. **Horizon-relative sensor status.** Because the declared readout is state-only (Mealy output precedes the transition), a one-step `do` can change the next state without changing any output within horizon 1: all object ports report 0 sensor effects at `H=1` and sensors at `H>=2`. A sensor claim without a declared horizon (or continuation length) is under-specified.
2. **Readout/interface-relative memory.** Under the declared edge readout, `w2` has no residual memory beyond immediate I/O (`q_io=q_inf=4`), whereas `w3` has excess 1 bit (`q_io=4`, `q_inf=7`) with explicit collision witness. Memory is a property of the declared readout, not of the particle alone.
3. **Declared-mode-set-relative environment.** `w3` union mode `{1,4,5,7}` has disrupting distance 1 (`ext_3` from `q=4`) while single particle class `{1}` has distance 2 (`ext_3, ext_4`); both are exact under their declared mode sets.
4. **Cut not identifiable from clamp.** Every whole-horizon cut equals the corresponding clamp in mask/value array and in all 6144 boundary runs checked; the difference is interpretive, not behavioral.
5. **Agency / internal mechanism not identifiable from boundary interventions.** `toy_identifiability_report` enumerates all `3^3 = 27` identity/`do(0)`/`do(1)` per-step policies on one-input machines:
   - `feedthrough` (1 raw state, minimal `q=1`, `y=a`) vs `hidden_tracker` (2 raw states, minimal `q=1`, `state'=a`, `y=a`): all **27/27** policy trace sets equal; exact sensor (`a`), actuator (`y feedthrough`) and memory (none) verdicts identical; yet raw state count differs 1 vs 2 and the non-behavioral predicate "raw state stores the input" is false vs true.
   - `latch_accumulator` (2 raw states, minimal `q=2`) vs its inert-counter gauge expansion (4 raw states, minimal `q=2`): **27/27** policy trace sets equal, same minimal profile; raw state count differs 2 vs 4.
   - `latch_accumulator` vs a state relabeling: **27/27** policy trace sets equal and indexed behavioral equivalence true.
   Hence boundary `do`/clamp/freeze/drive/cut interventions are invariant under behavioral equivalence and gauge/relabeling and cannot certify internal agency; low description length also fails because Rule-0 controls have identical declared cost profiles to Rule-184 particles but no sensors and no persistent mode. Functional/interface claims are distinguished from metaphor throughout.

## 4. Exact counts, caps and scope

- Caps: `horizon = 3`, background input symbol `0`, seven declared regions (`rule184_w2_v1_particle`, `rule184_w1_v1_particle`, `rule184_w3_v1_particle`, `rule184_w1_v0_transient`, `rule0_w2_v1_inert_control`, `rule0_w1_v1_inert_control`, `rule204_w1_v0_static_bit`), all with `n_in = 2` (`U = 4` symbols) except none; all states declared initial; 10 named policies per region plus 3-step time-resolved joint and single-port flip tables; toy policy horizon 3 (`27` policies per equivalence pair).
- Exact totals: sensor finite scans at `H=3`: `256+128+512+128+256+128+128 = 1536` experiments; horizon ladder `H=1,2,3`: `336+168+672+168+336+168+168 = 2016` experiments; actuator forcing scan `64` words per output port across `10` declared output ports = `640` port-word checks; semantic identity totals as in Section 1; 7 protocol tables x 10 policies = 70 protocol executions each with exact no-op control; 3 toy equivalence pairs x 27 policies = 81 policy-pair comparisons.
- All 2-input region checks use exact integer/Boolean operations; no numerical SVD or tolerance. Bounded scans are not asymptotic claims; no physical/protocol energy is assigned to the cost tuple; no Rule-110 object lane was present in the worktree when this lane ran, so Rule-110 gliders are out of the declared scope.
- Strongest objections preserved: (i) intervention forms `cut`/`clamp` and `do`/singleton-clamp are behaviorally identical in this model; (ii) the readout is a declared state readout, not a physical write into an arbitrary exterior; (iii) mode sets, readouts and horizons change the reported verdicts as quantified above; (iv) no agency is inferred from low description length or raw internal state counts.

## 5. Reproduction

```
python3 -m experiments.round9_object_intervention.run_all
python3 -m pytest tests/test_round9_object_intervention.py -q
python3 tools/verify_manifests.py
```

`data/results.json` is deterministic; `manifest.json` records `results_sha256`, `source_sha256` for the lane's implementation, notes, claims and test file, and `dependency_sha256` for the imported object-theory modules.
