# Round-9 lane `object-rule54` — constructive Rule-54 glider discovery and exact moving-region certificate

Status labels used below: **proved** (exact arithmetic plus structural argument or exhaustive finite check inside the stated caps), **refuted** / **conjectural** only where stated. All computations are exact integer/rational/bit operations; no numerical SVD, tolerance, or floating point is used. Bounded scans are supporting evidence inside the declared caps and are never presented as asymptotic theorems.

## Model and conventions

- Elementary CA convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`. For `R = 54` the truth table is `000->0, 001->1, 010->1, 011->0, 100->1, 101->1, 110->0, 111->0`, equal on all eight triples to `(l | h) ^ c` (checked in `data/results.json` `model.formula_checks` and tests). Repo conventions for Rules 90/102/170 are reproduced in the tests.
- Declared line model: a periodic ring of length `N = 64` with exact integer wraparound. The canonical seed is the 4-periodic ether word `0001` repeated 16 times, with the two defect seed sites `{1,2}` flipped from `0` to `1`: initial row `011100010001...0001` (sha256 `89b9a3ac91e12a6de22415e523b929839be8b9c36adbf9757ce637554f335580`). At horizon `20` the discovered defect is at `{21,22}`, far from its ring image.
- Background cycles from the rule alone: enumerate every spatial word of period `s <= 4` that lies on a temporal cycle of length `p <= 4`. Exactly five cycles exist: `s1_p1_0` (`['0']`); `s4_p2_0011` (`['0011','1100']`); `s4_p2_0110` (`['0110','1001']`); `s4_p4_0001` (`['0001','1011','0100','1110']`, the Rule-54 ether); `s4_p4_0010` (`['0010','0111','1000','1101']`, a spatial shift of the ether).
- Defect relative to a declared background trajectory `B_t`: exact set `D_t = {i in 0..N-1 : rows[t][i] != B_t[i mod s]}`. This is exact XOR-type support of the deviation from the temporal background, not an assumed shape.
- A moving window is declared by `(w, v, a)`: at time `t` it covers `W_t = [a + v*t, a + v*t + w - 1] mod N`; its state is the `w`-bit word on `W_t`.
- **Boundary model (exact causal interface).** The backward cone of `W_{t+1}` is `union_{q in W_{t+1}} {q-1,q,q+1}` relative to the window start. The external input at step `t` is the restriction of the row to `(backward cone) \ W_t`. Resulting input offsets for declared alternatives:
  - `w=2, v=1`: `{2,3}` (2 bits; only ahead of the window);
  - `w=2, v=0`: `{-1,2}`; `w=2, v=2`: `{2,3,4}`; `w=2, v=-1`: `{-2,-1}`;
  - `w=1, v=1`: `{1,2}`; `w=3, v=1`: `{3,4}`; `w=4, v=1`: `{4,5}`.
- **Boundary transducer.** Deterministic Moore machine: state = window word; input = external boundary bits; transition = one exact application of `f_54` to each cell of the new window; declared readout = current window word (default), or the declared single-bit readouts `leading_bit` (rightmost, direction-of-motion leading) and `trailing_bit` (leftmost). Minimization is exact Moore partition refinement on the reachable machine.
- **Cost vector kept separate** (never collapsed): `q_minimal_states`, `state_bits = ceil(log2 q)`, `input_bits_per_step`, `output_bits_per_step`, `interface_bits_per_step`, `transition_entries = q * 2^(input_bits)`, `program_bits_table_encoding = transition_entries * (ceil_log2 q + output_bits)` (declared table encoding), `clock_bits_declared = 0` (implicit synchronous unit steps; no explicit clock state), `initial_state_bits`, and `full_window_retained_bits` for comparison.

## Constructive discovery algorithm (no hardcoded shape or velocity)

`discover_objects(rule, rows, max_spatial_period, max_temporal_period, max_defect_cells, max_defect_period, max_abs_displacement, max_window_period)` uses only the rule, bounded ring observations `rows[t][i]`, and the declared caps:

1. Enumerate periodic background cycles from the rule alone (`enumerate_periodic_background_cycles`), keeping only cycles at their minimal spatial period with temporal period within the cap.
2. For every cycle and every temporal phase, compute the exact defect trajectory `D_t` and its sizes; accept cycle-phase candidates with a non-empty defect bounded by `max_defect_cells` at every observed time.
3. For each accepted background, search the smallest temporal period `p in [1, max_defect_period]` and then the smallest `|d| <= max_abs_displacement` such that `D_{t+p} == D_t + d (mod N)` for all observed `t`; report the exact rational velocity `d/p`, comoving shape offsets per phase, anchor, period, phase, and whether shapes are consistent.
4. Derive the minimal comoving contiguous window covering every discovered defect cell at every observed time when the velocity is an integer number of cells per step; read its window-word stream, minimal window-word period, and boundary input/output streams directly from the observation.

On the canonical observation the algorithm evaluates 5 rule-derived cycles and 13 cycle-phase candidates. Exactly **one** bounded nonempty defect is accepted: cycle `s4_p4_0001`, phase 0, `t0 = 0001`, `max_defect_cells = 2`, `total_defect_cells = 42 = 2 * 21` (two defect cells at every observed time). The next best candidate has `max_defect_cells = 30`; the remaining candidates have 30–62, so the acceptance margin at cap 4 is exact and wide. The discovered trajectory is `D_t = {1+t, 2+t}` for `t = 0..20`, with minimal period `p = 1`, displacement `d = +1`, exact velocity `+1/1`, shape offsets per phase `[[0,1]]`, anchor 1, and phase 0. The derived window is `(w=2, v=1, anchor=1)`, contains the full defect at all 21 times, has window-word period 2, and boundary input stream `{'10'}`. No glider shape or velocity appears anywhere in the algorithm or caps.

## Exact moving-region certificate

For the discovered region `W_t = [1+t, 2+t]` (`w=2, v=1, anchor=1`) over `t = 0..20` on ring `N = 64`:

- **Window words:** `11, 00, 11, 00, ..., 11` (21 words, period exactly 2; two states `{11,00}`).
- **External input offsets:** `{2,3}`; boundary input stream `10` at every one of the 20 steps (constant).
- **Boundary output stream (readout = window word at t=0..19):** `11, 00, 11, 00, ...` (period 2).
- **Spacetime cell count:** `42` (`(20+1) * 2`); exact serialization header `rule=54;N=64;w=2;v=1;anchor=1;T=20`, cells `i mod N, t, bit`.
- **Exact hashes:**
  - `spacetime_sha256 = 2350cbce7a2668190982e01772c705c90fac00594b0ea2934a136a37a5568eb1`
  - `window_word_sha256 = 61afe0d8025864013457d2c4fdefe832cada65fa882e417bd34d581efcc811bb`
  - `boundary_input_sha256 = 7fbf5e11d80445bba73d504518a3b810b2ea1759a29e6f72bf9e9fe952e8467a`
  - `boundary_output_sha256 = ac7233b4402ccb637d00bb8a8a6c385420800b5713c2814e580e5ea377ea784a`
  - `ring_spacetime_sha256 = 86abc7ec659f80c1652eaaf3b4ad34f003782e46ec8da834ff58811471477ec1`
- **One-step defect velocity refutation:** `D_0 = {1,2}`, `D_1 = {2,3}`. Candidate speeds `[-2,-1,0,1,2]` translate `D_0` to `{0,63}`, `{0,1}`, `{1,2}`, `{2,3}`, `{3,4}`; only `v=1` matches.

## Minimal boundary transducer of the moving region

Canonical `w=2, v=1`, initial word `11`, full-word readout, inputs offsets `{2,3}` (2 bits). Reachable states from `11` are all four words `{00,01,10,11}`; Moore minimization leaves `q = 4`.

- Cost vector: `q=4`, `state_bits=2`, `input_bits_per_step=2`, `output_bits_per_step=2`, `interface_bits_per_step=4`, `transition_entries=16`, `program_bits_table_encoding=64`, `clock_bits_declared=0`, `initial_state_bits=2`, `full_window_retained_bits=2`.
- Exact transition table (rows states, columns inputs `(u0,u1)` = `(x_t[start+2], x_t[start+3])`):
  - `00`: `00->00, 01->01, 10->11, 11->10`
  - `01`: `00->11, 01->11, 10->00, 11->00`
  - `10`: `00->10, 01->11, 10->11, 11->10`
  - `11`: `00->01, 01->01, 10->00, 11->00`
- Readout alternatives: `leading_bit` merges `{00,10} -> 0` and `{01,11} -> 1`, giving `q=2, state_bits=1, output_bits=1, interface_bits=3, entries=8, program_bits=16`; `trailing_bit` keeps `q=4, output_bits=1, entries=16, program_bits=48`.
- Anchor shifts (`w=2,v=1`, initial `01` at anchor 0 or `10` at anchor 3) have identical `q=4, 16`-entry cost: pure port bundling.
- Width/speed costs: `w=1,v=1` -> `q=2, state_bits=1, entries=8`; `w=3,v=1` -> `q=8, state_bits=3, entries=32`; `w=4,v=1` -> `q=16, state_bits=4, entries=64`; `w=2,v=0` -> 2 input bits `{-1,2}`, `q=4, entries=16`; `w=2,v=2` -> 3 input bits `{2,3,4}`, `q=4, entries=32`; `w=2,v=-1` -> 2 input bits `{-2,-1}`, `q=4, entries=16`.

## Sensors, actuators, memory, environment

- **Sensors (input channels).** `sensor_analysis` on the canonical full-word machine: state `00` has 4 distinct successors, so any input alphabet realizing the machine needs at least 4 symbols and at least 2 input bits; the declared 2-bit interface is minimal. Per-state distinct-successor counts are `4, 2, 2, 2` for states `00, 01, 10, 11`. Input bit 0 is individually sensitive in every state (e.g., state `11`: `00->01` vs `10->00`); input bit 1 is sensitive only in states `00` (`00->00` vs `01->01`) and `10` (`00->10` vs `01->11`), and insensitive in states `01` and `11`. Sensitivity is state-dependent: states `01` and `11` need only bit 0 to determine their next state.
- **Actuators (output readout).** Output equals the state readout; all 4 states are reachable readout values. Inputs changing the readout from each state: from `00` `{01,10,11}`; from `01` all four symbols; from `10` `{01,10}`; from `11` all four symbols. This is control of the declared boundary output port only; Rule 54 is nonlinear, so a standalone write into an arbitrary exterior is not claimed.
- **Memory.** Full behavioral quotient needs 2 state bits (`q=4`), equal to retaining all `w=2` window bits; leading-bit readout needs 1 bit (`q=2`). On the observed ether stream `10` only the 2 states `{11,00}` are visited (1 observed state bit) with word period 2, but states `01,10` are reachable under other external inputs, so the behavioral quotient remains 2 bits. State is genuine residual memory: initial states `11` and `00` under the same constant input `10` produce different outputs `11,00,11,...` vs `00,11,00,...`.
- **Environment.** For `w=2,v=1` both external input offsets `{2,3}` are nonnegative (one-sided, ahead); the behind exterior does not enter the transition. The actual constant input stream `10` is supplied by the periodic ether ahead. Constant input orbits from initial state `11`: input `00` and input `01` both give `11,01,11,01,...` (period 2); input `10` gives `11,00,11,00,...` (period 2, the realized glider); input `11` gives `11,00,10,10,10,...` (settles at `10`). Replacing the ether by the all-zero background with the same perturbation sites `{1,2}` spreads (ones counts `2,2,6,2,6,4,12,...,10,30` reaching max 30 at `t=18` and `t=20`), gives best background-defect size `30 > cap 4`, and discovers 0 objects. The glider's persistence therefore depends on the periodic ether environment; boundedness is not intrinsic to the two flipped bits alone.

## Adversarial comparisons, alternatives and controls (exact, bounded)

1. **Frames.** Static far-ahead (`w=2,v=0,anchor=40`, `T=20`) and static behind (`anchor=30`) windows see only defect-free ether, words of period 4 (`00,10,01,11` and `01,11,00,10` respectively) with 0 defect cells inside at every time: a fixed frame far from the moving object sees no object (observability/frame failure). A static window on the path (`anchor=1`, `T=8`) sees non-periodic words `11,00,10,11,00,01,10,11` (period `None`) with defect-inside counts `2,1,0,0,...`: the object is transient, not persistent.
2. **Wrong speeds.** `w=2,v=2,anchor=1` (`T=8`) words `11,01,10,01,00,11,10,01`, defect-inside `2,1,0,...`, period `None`; `w=2,v=-1,anchor=1` words `11,10,00,10,00,10,00,10`, defect-inside `2,0,0,...`, period `None`. One-step defect refutation confirms only `v=1` matches `D_1` from `D_0`.
3. **Windows/anchors.** Anchor shifts `w=2,v=1` at anchor 0 (words `01,00` period 2) and anchor 3 (words `10` period 1) contain only 1 and 0 defect cells and therefore do not capture the full object although their state cost is identical `q=4`; wider windows `w=3` (anchor 0, words `011,000` period 2) and `w=4` (anchor 0, words `0111,0001` period 2) contain the whole defect at all times with costs `q=8` and `q=16`; narrow `w=1` contains 1 defect cell with `q=2`. Raw state cost favors narrower windows that do not contain the defect: width/anchor selection is by declared defect containment, not by a cost minimum.
4. **Alternative objects from the same algorithm.** Left-moving seed (ether with sites `{24,25}` flipped): exactly 1 moving object, period 1, displacement `-1`, velocity `-1/1`, shape `[[0,1]]`, anchor 24; proposed window `w=2,v=-1,anchor=24`, words alternate `11,00`, period 2, input stream set `{'01'}`. Static bound defect (ether with site 1 set to 1 and site 3 set to 0): 1 non-moving object, period 4, displacement 0, velocity `0/1`, shapes `[[0,2],[0,2,3],[0,2],[-1,0,2]]`, proposed window `w=5,v=0,anchor=0`, word period 4. This confirms the detector reports velocity sign and static bound defects rather than always returning a moving glider.
5. **Alternative backgrounds.** The 13 candidate cycle-phase backgrounds on the canonical observation are ranked by exact max defect: the unique accepted `s4_p4_0001` phase 0 has max defect 2; the next best has 30; the period-2 backgrounds `0011`/`0110` have 48 (they disagree with the ether at 3/4 of sites). A perturbed `0011` background seed is rejected (best candidate max defect 18 > 4).
6. **Negative controls (13 total, all rejected as objects).** All-zero ring and ether-only ring each yield 1 background-only candidate and 0 objects; zero-background defect seed best max defect 30; perturbed `0011` background 18; deterministic sha256-counter pseudo-random rows for Rules 54, 90 and 110 with seeds `101,102,103` (9 random controls) have best candidate max defect between 32 and 38, 0 accepted bounded defects and 0 objects. Summary flags: `all_random_controls_rejected = true`, `all_controls_rejected_as_objects = true`.

## Exact finite scope

- Exact arithmetic only: Python integers/bits/rationals (`fractions.Fraction` for velocity), SHA-256 over deterministic serializations; no floating point.
- Caps (`data/results.json` `scope.caps`): `ring_size=64`, `steps=20`, `horizon=20`, `max_spatial_period=4`, `max_temporal_period=4`, `max_defect_cells=4`, `max_defect_period=4`, `max_abs_displacement=6`, `max_window_period=4`, `widths=[1,2,3,4]`, `velocities=[-2,-1,0,1,2]`, `candidate_velocities=[-2,-1,0,1,2]`, `negative_control_random_seeds=[101,102,103]`.
- Counts: 5 rule-derived periodic background cycles; 13 candidate cycle-phase backgrounds on the canonical observation; 1 accepted bounded defect; 0 background-only candidates; 1 moving object; 0 static objects; 11 declared transducers; 13 named controls (9 random).
- **Not claimed:** a general Rule-54 or ECA object taxonomy; asymptotic absence or classification of gliders beyond the bounded horizon/caps; physical energy, protocol, or runtime cost from the transducer cost vector; agency/functional interpretation beyond the declared interface readout; that every bounded defect is a glider (static bound defects are reported); that the finite ring certificate establishes an infinite-line theorem beyond the declared region/horizon.
- **Strongest objections preserved:** (i) the canonical width-2 window vs narrower/bundled windows is partly a port-bundling choice and raw state cost favors `w=1`; (ii) the output is a declared window-word readout, not a standalone exterior actuator; (iii) the background-relative description relies on the periodic ether phase, which the full window transducer absorbs into its state (the on-trajectory cycle visits only 2 of 4 reachable states); (iv) bounded scans and control rejections are finite statements, not asymptotic classifications.

## Reproduction

```
python3 -m experiments.round9_object_rule54.run_all
python3 -m pytest tests/test_round9_object_rule54.py -q
python3 tools/verify_manifests.py
```

`data/results.json` is deterministic; `manifest.json` records `results_sha256` and `source_sha256` for `core.py`, `run_all.py`, `notes.md`, `claims.tsv`, and the test file.
