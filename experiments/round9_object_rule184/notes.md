# Round-9 lane `object-rule184` — constructive Rule-184 particle discovery and moving-region certificate

Status labels used below: **proved** (exact arithmetic plus structural argument or exhaustive finite check inside the stated caps), **refuted** / **conjectural** only where stated. All computations are exact integer/bit operations; no numerical SVD, tolerance, or floating point is used. Bounded scans are supporting evidence inside the declared caps and are never presented as asymptotic theorems.

## Model and conventions

- Elementary CA convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`. For `R = 184` the truth table is
  `000->0, 001->0, 010->0, 011->1, 100->1, 101->1, 110->0, 111->1`, equal on all eight triples to the traffic formula `y_i = (l & ~c) | (c & h) | (l & h)`: a car `1` advances one site right iff the site immediately to its right is `0` (checked in `data/results.json` `model.traffic_semantics_checks` and tests).
- Infinite line with constant background `0`; a finite seed set marks the initial `1` sites. Exact simulation pads the finite simulated range by `steps + 2` sites on each side; because radius-one influence grows by at most one site per step, every site outside the range is exactly background for all simulated times, and `bit_at` returns that exact background outside the range.
- A **moving window** is declared by `(w, v, a)`: at time `t` it covers `W_t = [a + v*t, a + v*t + w - 1]`; its state is the `w`-bit word on `W_t`.
- **Boundary model (exact causal interface).** The new window `W_{t+1}` has backward cone `[min W_{t+1} - 1, max W_{t+1} + 1]` at time `t`. The external input at step `t` is the restriction of the row at time `t` to `(backward cone) \ W_t`; every other bit needed is inside the window state. This is the exact causal interface of the region (no arbitrary port convention is assumed). Resulting input offsets relative to the window start:
  - `v = 1` (comoving characteristic speed): `{w, w+1}` — 2 input bits for every `w >= 1`;
  - `v = 0` (static block): `{-1, w}` — 2 input bits;
  - `v = 2`: `{w, w+1, w+2}` (and `{1,2,3}` when `w=1`) — 3 input bits;
  - `v = -1`: `{-2, -1}` — 2 input bits.
- **Boundary transducer.** Deterministic Moore machine: state = window word; input = external boundary bits; transition = one exact application of `f_184` to each cell of `W_{t+1}`; declared readout (output) = current window word (default), or the declared single-bit readouts `leading_bit` (rightmost, direction-of-motion leading) and `trailing_bit` (leftmost). Minimization is exact Moore partition refinement on the reachable machine.
- **Cost vector kept separate** (never collapsed): `q_minimal_states`, `state_bits = ceil(log2 q)`, `input_bits_per_step`, `output_bits_per_step`, `interface_bits_per_step`, `transition_entries = q * 2^(input_bits)`, `program_bits_table_encoding = transition_entries * (ceil_log2 q + output_bits)` (declared table encoding), `clock_bits_declared = 0` (implicit synchronous unit steps; no explicit clock state), `initial_state_bits`, and `full_window_retained_bits` for comparison.

## Discovery algorithm (microscopic dynamics only)

`discover_rigid_windows(sim, widths, velocities, max_period, horizon, onsets)` performs a bounded deterministic scan:

- input: only the simulated rows of the declared rule and seed on the declared line, plus declared caps;
- for every onset in `onsets`, width `w`, integer velocity `v`, and every anchor `a` whose `t = 0` window lies inside the finite simulated range, it computes the minimal `p in [1, max_period]` such that the comoving window word satisfies
  `X_{t+p}(a + v(t+p)) = X_t(a + v t)` for all `t in [onset, horizon - p]`;
- a record is kept iff the window contains at least one **defect** bit different from the declared background (`require_defect`; for background `0` this is a `1`, for background `1` this is a `0` so the all-ones fixed background is not reported as a moving object);
- records with identical `(onset, w, v, p, pattern)` are grouped with their sorted anchor set; `collapse_minimal_onset` reports each anchored window once at its minimal onset.

The rigidity test alone is **not** sufficient for a localized object: see the Rule-90 control below. The lane therefore also defines an exact support-containment **localization certificate** `trajectory_localization`: every non-background cell at every time in `[onset, horizon]` must lie inside the moving window (`max_outside == 0`). This filter is declared explicitly; it is applied to the canonical object and to controls, and is reported but not imposed on the multi-particle interaction cases.

## Exact single-car certificate (`10` particle)

Seed `{0}` (a single car at site `0`) under Rule 184 on the zero-padded infinite line.

- **Proved trajectory.** By induction on `t`, the row at time `t` is the single car at site `t`: if the row is `{t}`, then at site `t` the triple is `(0,1,0)` with `f(0,1,0)=0` (the car leaves), at site `t+1` the triple is `(1,0,0)` with `f(1,0,0)=1` (the car arrives), at site `t-1` the triple is `(0,0,1)` with `f(0,0,1)=0`, and every other site has triple `(0,0,0)` with `f(0,0,0)=0`. Hence the row at `t+1` is `{t+1}` for every `t >= 0`. Exhaustively verified for `t = 0..16` (`positions_by_t`, `exact_single_one_at_t = true`).
- **Canonical object.** `w=2`, `v=1`, `anchor=0`, pattern `10`: at time `t` the window `[t, t+1]` contains the car at `t` and the empty site it is about to enter at `t+1`. The pattern `10` is constant for every `t`, so velocity is exactly `+1` and the minimal comoving period is `p = 1`. Velocity refutation at one step from the same anchor: `v=1` gives `"10" -> "10"` (match); `v=0 -> "01"`, `v=2 -> "00"`, `v=-1 -> "00"`, `v=-2 -> "00"` (all exact mismatches). The bounded scan over `v in [-2,2]` finds only `v=1`.
- **Selection criterion (declared).** Among all rigidly translating windows, the canonical representative is the minimal-width rigid window with the moving `1` at the trailing (leftmost) edge and `w >= 2`, so the immediate site ahead (the causal precondition) is inside the window. The narrower `w=1` pattern `1` is a valid rigid window and is retained as an explicit alternative (see port-bundling objection).
- **Boundary streams** (horizon 16): external inputs at offsets `{2,3}` relative to the window start, all `"00"` (16 steps); declared output readout = window word, all `"10"` (16 steps; 17 rows `t=0..16`); window word set `{"10"}`, input set `{"00"}`, output set `{"10"}`.
- **Spacetime hash and exact serialization.** Over `(i,t)` for `t=0..16`, `j=0..1` (`spacetime_cell_count = 34`), header `rule=184;w=2;v=1;anchor=0;T=16`, cells sorted by `(t,j)` as `i,t,bit`:
  - `spacetime_sha256 = 6160a7d70b9e5d90655a1b75f3aca00742258941e209b094d84adac89a070fcb`
  - `window_word_sha256 = bc9c687782e01710176f842327db2e1d42e1a90fd535e302cae22757cdbe11aa`
  - `boundary_input_sha256 = d4e2c284281c3c8ab11cc3c0b5742cb70299c15656dd767a27bf7942b83e1a4f`
  - `boundary_output_sha256 = a8b9dd7f292ea1a75d04913152c7dacd5541293b15dca5ca57c61b138fbee69a`
- **Minimal boundary transducer of the region** (`w=2, v=1`, full-word readout): inputs offsets `{2,3}` (2 bits); reachable states from initial `10` are `{01, 10, 11}` (3 of the 4 two-bit words; `00` is unreachable); minimized states `q = 3`, `state_bits = 2` (only 3/4 states used), `output_bits = 2`, `interface_bits_per_step = 4`, `transition_entries = 12`, declared `program_bits_table_encoding = 48`, `clock_bits_declared = 0`. Exact transition table on reachable states (inputs `(u0,u1) = (x_t[t+2], x_t[t+3])`):
  - `10`: `00->10, 01->10, 10->10, 11->11` (from `10` only input `11` changes state);
  - `01`: `00->01, 01->01, 10->10, 11->11`;
  - `11`: `00->01, 01->01, 10->10, 11->11` (identical to `01`).
  Readout-encoding alternative: with `leading_bit` readout, states `{01,11}` merge, giving `q = 2`, `state_bits = 1`, `output_bits = 1`, `interface = 3`, 8 entries; with `trailing_bit` readout no states merge (`q = 3`, `state_bits = 2`, `output_bits = 1`, 12 entries).

## Sensors, actuators, memory, environment

- **Sensors (input channels).** `sensor_analysis` computes per-state distinct successors and per-bit sensitivity with explicit input-pair witnesses. Every input bit is individually sensitive in every reachable state (flipping it with the others fixed can change the next state), and the minimum input alphabet must have at least `max_s |successors(s)| = 3` symbols, hence at least `2` input bits; the declared 2-bit interface is minimal for the 3-state machine. Sensitivity is state-dependent: from state `10` the next state depends only on the 1-bit predicate `u0 & u1` (2 distinct successors, 1 input bit suffices for that state); from states `01` and `11` there are 3 distinct successors, requiring 2 input bits.
- **Actuators (output readout).** The declared readout is controlled by internal state: reachable readout values are `10`, `11`, `01` (3 values for full-word readout; 2 for leading-bit). Inputs that change the readout from each state: from `10` only `11`; from `01` `{10,11}`; from `11` `{00,01,10}`. This is control of the declared boundary output port (window readout); Rule 184 is nonlinear, so a standalone write into an arbitrary exterior left side also depends on exterior bits and is not claimed.
- **Memory.** Immediate input/output does not determine the future: initial states `10` and `01` under the same input stream `00,00,...` produce different output streams (`10` stays `10`; `01` stays `01`), so residual state is required. Minimal residual memory: `state_bits = 2` for full-word readout (`q=3`), equal to retaining all `w=2` window bits; the leading-bit quotient needs `1` bit (`01 ≡ 11`). Linear observability rank is not applicable (Rule 184 is nonlinear); ordinary time-cut memory of the object window is `w = 2` bits; query caching is not applicable (deterministic machine).
- **Environment.** For `v=1` the backward cone of the next window only intersects the window and the two sites ahead at offsets `{w, w+1}`; the left/behind exterior does not enter the transition (one-sided dependence). On the all-zero background the input stream is `00` forever, so the `10` object persists (proved by the trajectory induction). The robustness boundary is explicit: state `10` persists under 3 of 4 input pairs and is knocked to `11` only by `(1,1)` (an adjacent blocked pair ahead); the sensor-trigger case `{0,2,3}` realizes exactly `10 --(input 11)--> 11`.

## Adversarial comparisons (exact, bounded)

1. **Static boundary `v=0`** (`w=2`, same seed): zero-input decay from `10` is `10 -> 01 -> 00 -> 00 -> 00`; the static transducer has inputs `{-1,2}` and reaches all 4 states (16 entries). Placed on the car's path (`anchor=0`), the static window words are `10, 01, 00, 00, 00, 00, 00` — not periodic from `t=0`, so no persistent static object is detected. Placed behind (`anchor=-6`) or far ahead (`anchor=12`, horizon 4) the window sees only `00` for the whole horizon: a static frame yields a zero signal and completely misses the moving particle (observability/frame failure, not a proof of no object).
2. **Wrong speeds in the lab frame.** `v=2` and `v=-1` windows at `anchor=0` have words `10, 00, 00, ...` and no periodic nonzero record in the scan; the 3-input `v=2` transducer has inputs `{2,3,4}` and reaches all 4 states (32 entries), while the `v=-1` transducer has inputs `{-2,-1}` and 3 reachable states `{00,01,10}`. Only `v=1` matches the particle (`velocity_refutation_table`).
3. **Wider / narrower windows.** In a uniform zero background, every width `w = 1..4` with the car at any of the `w` offsets is rigid at `v=1, p=1` (10 records for the single-car seed: `1`; `01,10`; `001,010,100`; `0001,0010,0100,1000`, anchors `-j`, all `anchor_count = 1`). Width is therefore **not** identified by rigidity alone. Exact transducer costs: `w=1` (`1`): inputs `{1,2}`, 2 reachable states, 1 state bit, 8 entries; `w=2` (`10`): 3 reachable states, 2 state bits, 12 entries; `w=3` (`100`): inputs `{3,4}`, 6 reachable states (of 8), 3 state bits, 24 entries; `w=4` (`1000`): inputs `{4,5}`, 10 reachable states (of 16), 4 state bits, 40 entries. Shifting the anchor (`w=2` pattern `01` instead of `10`) gives identical reachable state count and cost (3 states, 12 entries): the choice between `10` and `01` is pure port/window bundling. **Port-bundling objection preserved:** raw state cost selects `w=1` over `w=2`; `10` is retained only by the declared causal-precondition selection rule, not by a cost separation.
4. **Adjacent-particle interaction cases** (extra bounded cases, onsets `0..3`, same caps):
   - `seed {0,1}` (`11`): rows are `{0,1}, {0,2}, {1,3}, {2,4}, ...`. The block shears: the front car (at `1`) is already a persistent `v=1` object at onset 0 (`w=1..4` trailing-edge records at anchor `1`, 4 records); at onset 1 the rear car is released and the `w=2` pattern `10` appears at anchors `[-1, 1]` (two particles). No static or non-`v=1` record; 43 raw records collapse to 15 at minimal onset.
   - `seed {0,2}` (`101`): two independent `10` particles from onset 0, anchors `[0, 2]` (`w=2, v=1, p=1`), 13 collapsed moving records, no static records.
   - `seed {0,2,3}` (`1011`): exact sensor/transition witness at `t=0`: window `[0,1] = 10`, ahead bits at offsets `{2,3} = 11`, and window `[1,2]` at `t=1 = 11` (matches the transducer transition `10 --(11)--> 11`). The isolated object at `0` is absorbed; the front car at `3` remains a moving object from onset 0.
5. **Negative and sign controls** (same caps except hole control `horizon=8`, `widths=[1,2]`, `max_period=2`):
   - `Rule 184`, empty seed: 0 records.
   - `Rule 0`, seed `{0}`: 0 records (car dies to zero; no periodic nonzero window).
   - `Rule 204` (identity), seed `{0}`: 20 raw / 10 collapsed records, all `v=0`; 10 localized static, 0 moving — static objects are detected but never falsely assigned nonzero speed.
   - `Rule 170` (`y_i = x_{i+1}`, pure left shift), seed `{0}`: 20 raw / 10 collapsed moving records, all `v=-1`, all localized — sign/velocity control matches the convention.
   - `Rule 90` (additive fractal), seed `{0}`: raw rigidity scan reports 48 records / 34 collapsed moving windows (the light-cone edge cells `t` and `-t` are constant `1`, so windows riding the light-cone boundary pass rigidity at `v=+1` and `v=-1`), but the support-containment localization filter returns **0**. Rigidity alone produces false positives on nonlocalized spreading patterns; our certificate requires localization.
   - `Rule 184`, all-ones background `1` with a single hole at `0`: hole positions `[[0],[-1],[-2],...]` (velocity `-1`); with defect-relative `require_defect` (defect = bit `0`), discovery returns 3 moving records, all `v=-1` (`w=1` `"0"` anchor 0; `w=2` `"01"` anchor 0, `"10"` anchor -1), and 0 static records. Without the background-relative defect test, every all-ones window would be trivially rigid at every speed.

## Exact finite scope

- Exact arithmetic only: Python integers/bits, SHA-256 over deterministic serializations; no floating point.
- Caps (`data/results.json` `scope.caps`): `steps = 16`, `horizon = 16`, `certificate_horizon = 16`, `widths = [1,2,3,4]`, `velocities = [-2,-1,0,1,2]`, `max_period = 3`; single-car onset `[0]`; interaction onsets `[0,1,2,3]`; control onsets `[0,1]`; anchor scan covers every anchor with the `t=0` window inside the finite simulated range. Hole control caps: `horizon=8`, `widths=[1,2]`, `max_period=2`, `onsets=[0]`.
- Counts: single-car discovery scanned 710 candidates and returned 10 moving / 0 static records; transducers computed for 10 declared (w,v,pattern,readout) alternatives; controls: 6 named controls (empty seed, Rules 0/204/90/170, all-ones-background hole); 3 interaction cases.
- **Not claimed:** a general ECA object taxonomy; asymptotic absence of other moving objects beyond the caps; any physical energy/protocol cost from the transducer cost vector; any agency or functional interpretation beyond the declared interface readout; any claim about nonzero-complexity backgrounds beyond the single-hole control. The single-car trajectory/period statement is proved for all `t >= 0` on the zero-padded infinite line by induction, not merely checked to horizon 16.
- **Strongest objections preserved:** (i) `10` vs `1` (and `10` vs `01`) is partly a window/port-bundling choice; raw state cost favors `1`, and anchor shift leaves cost unchanged; (ii) rigidity alone is insufficient for localization (Rule-90 edge rays); (iii) the output port is a declared state readout, not a standalone write into an arbitrary exterior.

## Reproduction

```
python3 -m experiments.round9_object_rule184.run_all
python3 -m pytest tests/test_round9_object_rule184.py -q
python3 tools/verify_manifests.py
```

`data/results.json` is deterministic; `manifest.json` records `results_sha256` and `source_sha256` for `core.py`, `run_all.py`, `notes.md`, `claims.tsv`, and the test file.
