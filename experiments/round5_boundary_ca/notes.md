# Lane 4 — Temporally correlated boundary processes for CA blocks (Round 5)

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted.  Everything in this lane is exact finite integer
computation; no floating point, tolerance, SVD, randomness, or asymptotic fit
is used.  Claims are in `claims.tsv`.

## 0. Files and reproduction

From the repository root:

```bash
python3 -m experiments.round5_boundary_ca.run_all     # ~20 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round5_boundary_ca.py
```

- `experiments/round5_boundary_ca/processes.py` — layered `BoundaryAutomaton`
  processes (constant/all-0/all-1 streams, parity-constrained streams,
  periodic-phase streams, autonomous exterior CA with hidden initial exterior
  configuration, Cartesian robust alphabet abstraction, explicit finite
  languages) and `FeedbackRingProcess` with heterogeneous/homogeneous exterior
  local rules and exact joint rollouts.
- `experiments/round5_boundary_ca/analysis.py` — actual/robust trajectory
  construction, exact contextual quotients, interface-faithful quotient,
  exact h<=2 arbitrary replacement wrapper, open-loop product verifier over
  every automaton path x every initial state, feedback-coupled ring product
  verifier over every initial global configuration, bounded constant-interface
  coupled replacement search.
- `experiments/round5_boundary_ca/finite_state.py` — smallest generic
  finite-state witnesses and exhaustive binary-machine searches.
- `experiments/round5_boundary_ca/tasks.py` — exact minimum sensor masks and
  exact minimum pinned-actuator masks, independent sensor signature checks and
  brute-force actuator schedule verification.
- `experiments/round5_boundary_ca/accounting.py` — separate persistent-bit,
  transition/output-table, encoder, interface, lifting-relation, process
  state/table and runtime accounting; no vague combined scalar.
- `experiments/round5_boundary_ca/run_all.py` — deterministic driver.
- `experiments/round5_boundary_ca/data/results.json` (512,510 bytes; SHA-256
  `0a2defce4b48dcf4b8d9234f04640ea608409541a3bff5e3bbb9661502d4c3cc`),
  `data/manifest.json` — results and package source hashes.
- `tests/test_round5_boundary_ca.py` — exact deterministic tests, including
  independent coupled ring rollouts and recomputation of scan subsets.

## 1. Declared model, units and monotonicity

### 1.1 Two boundary-process types

1. **Open-loop boundary automaton** (`BoundaryAutomaton`).  A layered finite
   automaton over boundary codes `b = 2*L + R in {0,1,2,3}`.  Accepted paths of
   length `h` from an initial generator state to an accepting state are the
   exact allowed boundary streams.  The per-time reachable alphabet is
   `B_t = {b : b occurs at position t of an accepted word}`; two processes have
   the same per-time alphabet but need not have the same accepted language.
   Hidden initial generator states are enumerated explicitly (`paths()`), and
   each initial block state `x0 in {0,1}^w` is crossed with every path.
   - Constant streams: `{b^h : b in alphabet}` (all-0/all-1 streams are `0^h`,
     `3^h` for alphabet `{0,3}`).
   - Parity streams: `xor_t (b_t & 1) == parity` (even/odd right-boundary
     parity; equivalently sum of codes mod 2).
   - Periodic phases: all cyclic shifts of a declared pattern, hidden initial
     phase.
   - Autonomous exterior CA: `m` exterior cells evolve by local rules with
     either cyclic exterior wrap (`periodic_cycle`) or frozen-constant
     block-facing ends (`frozen_block`); the boundary pair is
     `b_t = 2*e_{m-1} + e_0`; all `2^m` initial exterior configurations are
     hidden initial states.  This is an open-loop process (independent of the
     block) with correlated boundary streams.
   - Robust alphabet abstraction: Cartesian product `prod_t B_t`, represented
     by a one-state-per-layer automaton with zero process online state bits.

2. **Feedback-coupled ring process** (`FeedbackRingProcess`).  A width-`w`
   block embedded in a ring of size `N` with homogeneous or declared
   heterogeneous exterior local rules.  Exterior cells react to the block's
   emitted endpoint pair; the boundary input at time `t` is read from the
   exterior cells at `pos-1` and `pos+w`.  Replacement validity is checked by
   driving the exterior with the **replacement's own** emitted endpoint pair
   over all initial global configurations (16 for `N=4`).

### 1.2 Observation and cost classes

- Trace observations at `t<h`: `pair` (2-bit endpoint pair), `left`, `right`,
  `parity` (1 bit), `none`; final observation at `h`: `full` (`w` bits),
  `parity`, `site0`, `siteR`, `none`.
- **Contextual quotient**: exact minimum layer-wise partition quotient on the
  actual product trajectories, deterministic on exercised `(class,input)`
  pairs.  **Interface-faithful quotient**: additionally preserves the emitted
  2-bit endpoint pair at every `t<h`.
- **Arbitrary layered replacement** (exact only for `h<=2` in this lane):
  deterministic clocked machine with occurrence splitting and don't-care
  unexercised entries; solver reuses Round-4 lane-3 exact h=2 partition +
  minimum-colouring algorithm on the actual trajectory set.
- **Open-loop product verification**: iterate every accepted automaton path
  (including hidden initial generator states) crossed with every initial block
  state; boundary stream is independent of region outputs.  Quotient and
  arbitrary replacements for open-loop witnesses are verified this way, not on
  a hand-picked trajectory list.
- **Feedback-coupled product verification**: iterate every initial global
  configuration; exterior reacts to replacement interface outputs; compare the
  exact declared observation tuple with the region's true closed-loop tuple.
- **Monotonicity**: restricting the allowed trajectory language to a subset of
  the per-time alphabet Cartesian product can only decrease or leave unchanged
  minimum contextual quotient class counts/persistent bits and minimum
  arbitrary replacement cost (any partition/replacement valid on the larger
  set restricts to one valid on the subset).  All scans check persistent bits,
  max class count and lexicographic `(max, sum, profile)` objective increases;
  all are **0** over all scanned checks (see §6).

Cost units are kept separate: persistent bits, class-count profile, exercised
and full-alphabet transition-table bits, trace/final output bits, initial and
all-layer encoder bits, generic endpoint-interface table bits, constant-output
compressed interface bits, per-layer lifting-relation bits, process online
state bits / hidden initial bits / raw generator table bits, full-state
baseline bits, and runtime lookups vs cell evaluations.

## 2. Smallest finite-state witnesses

Generic regions have `n` states, binary input symbols `{0,1}`, deterministic
transition `delta[state][symbol]`, state observation labels; trace is `none`.

- **Smallest region (2 states), `h=2`, periodic phases `{01,10}`**:
  `delta = [[0,0],[0,1]]`, final labels `(0,1)`.
  - Same per-time alphabet `{0,1}` at both layers; actual words `01,10`;
    robust Cartesian words `00,01,10,11`.
  - Actual quotient `[1,1,1]` (0 persistent bits); robust `[2,2,2]`
    (1 persistent bit).  Exact arbitrary h=2 replacement: actual `[1,1,1]`
    (0 bits) vs robust `[2,2,2]` (1 bit).  Product-verified 4 and 8 rollouts.
  - Process online state bits `1`; region saves 1 bit; combined
    region+process `1 vs 1` (tie) when process state is charged, `1 vs 2` if
    the same process state is already available.
- **2 states, `h=3`, parity-even streams on `{0,1}`**: actual words
  `000,011,101,110`, robust `{0,1}^3`; actual quotient `[1,1,1,1]` (0 bits)
  vs robust `[2,2,2,2]` (1 bit); quotient replacement product-verified on
  4 paths x 2 states = 8 rollouts.  (Exact arbitrary h=3 not implemented.)
- **3 states, `h=2`, constant/all-0/all-1 streams `{00,11}`**:
  `delta = [[0,0],[0,0],[1,2]]`, final labels `(0,1,0)`.  Actual quotient
  `[1,1,1]` (0 bits) vs robust `[2,2,2]` (1 bit); exact arbitrary same
  `[1,1,1]` vs `[2,2,2]`; product-verified 6 and 12 rollouts.  Combined
  region+process bits tie `1 vs 1`; full 3-state region is 2 bits.
- **3 states occurrence-splitting witness, `h=2`, constant streams**:
  `delta = [[0,0],[0,1],[1,0]]`, final `(0,1,0)`.  Contextual quotient ties
  `[3,2,2]` (2 bits) for both actual and robust, but exact arbitrary layered
  replacement drops from robust `[3,2,2]` (2 bits) to actual `[2,2,2]`
  (1 bit) by occurrence splitting; both replacements product-verified.
  Combined region+process bits `2` actual vs `2` robust-with-zero-process
  (tie), `2 vs 3` with same process state retained.

**Exhaustive binary-machine searches** (deterministic, all transition tables and
binary final-label maps with both labels):

| search | machines with both final labels | strict persistent-bit reduction |
|---|---:|---:|
| `n=2,h=2` constant | 32 | **0** |
| `n=2,h=2` parity-even | 32 | **0** |
| `n=2,h=2` periodic phases | 32 | **8** |
| `n=2,h=3` constant | 32 | **0** |
| `n=2,h=3` parity-even | 32 | **4** |
| `n=2,h=3` periodic phases | 32 | **8** |
| `n=3,h=2` constant | 4,374 | **600** |

Thus 2 is the smallest region state count; constant streams need `n=3` at
`h=2` in the searched domain, while parity/periodic constraints already separate
at `n=2`.  Finite-size enumeration only; no larger-n claim.

## 3. CA witnesses (open-loop processes, product verified)

All witnesses below have the same per-time alphabet as their robust Cartesian
abstraction (shown in the table) and all replacements are verified over every
automaton path (hidden generator states included) x every initial block state.

| witness | rule,w,h | process | per-time alphabet | actual word / robust words | actual quotient (bits) | robust quotient (bits) | exact h=2 arbitrary actual/robust | product rollouts |
|---|---|---|---|---|---:|---:|---|---:|
| smallest CA | 4, 1, 2 | periodic phases `{(0,3),(3,0)}` | `{0,3}` x2 | 2 / 4 | `[1,1,1]` (0) | `[2,2,2]` (1) | `[1,1,1]` / `[2,2,2]` | 4 + 8 |
| nondegenerate CA | 10, 2, 2 | constant `{00,33}` | `{0,3}` x2 | 2 / 4 | `[1,1,2]` (1) | `[4,3,2]` (2) | `[1,1,2]` / `[4,3,2]` | 8 + 16 |
| actuator witness | 4, 2, 2 | periodic phases `{03,30}` | `{0,3}` x2 | 2 / 4 | `[1,1,1]` (0) | `[2,2,2]` (1) | `[1,1,1]` / `[2,2,2]` | 8 + 16 |
| held-out h=3 | 75, 2, 3 | constant `{000,333}` | `{0,3}` x3 | 2 / 8 | `[1,1,1,2]` (1) | `[4,4,3,2]` (2) | h>=3 solver bounded | 8 |
| hidden ext CA | 5, 2, 2 | periodic exterior cycle `m=2`, `rule=5` | `{0,1,2,3}` x2 | 4 / 16 | `[1,1,2]` (1) | `[4,4,2]` (2) | `[1,1,2]` / `[4,4,2]` | 16 + 16 |

- The `w=1,h=2` rule-4 periodic witness is the smallest CA witness in the
  searched domain; `w=1,h=2` constant and parity-even scans over all 256 rules
  have **0** profile differences and **0** bit drops (h=2 parity-even equals
  constant for a 2-symbol alphabet), while `w=1,h=3` parity-even has 160 profile
  differences / 64 bit drops over 1,280 checks.
- The autonomous exterior-CA witness has 4 hidden initial exterior
  configurations (2 session/exterior state bits) and 4 unique boundary streams;
  its per-time alphabets are full `{0,1,2,3}` at both layers, yet actual words
  are only 4 of 16 Cartesian words.  Both quotient and exact h=2 arbitrary
  replacements are product-verified on all 4 paths x 4 initial states = 16
  rollouts.
- `w=2,h=2` constant streams: 94/1,280 checks show persistent-bit drops over
  all 256 rules and 5 modes; `w=2,h=3` constant streams: 104/768; held-out 16
  rules at `w=2,h=3` constant: 7/80.

## 4. Sensor and actuator decision witnesses

Sensor task: choose minimum block-cell mask observed at all layers `0..h` so
that signatures of distinct initial block states are disjoint across all
allowed trajectories (including all hidden exterior initial states).  Actuator
task: choose minimum pinned-cell mask such that for every allowed open-loop
boundary stream and every initial block state, some pin-control schedule drives
the block to state 0 at horizon `h` (backward DP; exact mask enumeration).
Actuator scope is open-loop boundary processes only (actuator-modified endpoint
feedback on rings is not modeled).

- **Held-out sensor witness rule 178, `w=2,h=3`, constant `{000,333}`**:
  actual minimum **1** sensor (optimal masks `1,2`) vs robust **2** (mask `3`);
  all optimal masks feasibility-checked.  Same rule also has actuator gain
  1 (`1,2`) vs 2 (`3`), but the sensor separation is already exact.
- **Held-out actuator witness rule 58, `w=2,h=3`, constant `{000,333}`**:
  actual minimum **1** actuator (mask `1`) vs robust **2** (mask `3`);
  clairvoyant plan-table bits `24` vs `192` (mask configuration bits `2`
  separate); all optimal masks independently brute-force verified over all
  pin-control schedules.
- **Small CA actuator witness rule 4, `w=2,h=2`, periodic `{03,30}`**:
  actual minimum **0** actuators (mask `0`) vs robust **1** (masks `1,2`);
  plan-table bits `0` vs `32`; actual mask-0 and robust masks `1,2`
  brute-force verified.  Memory also drops 0 vs 1 persistent bit; sensor
  minimum ties at 2.
- Scan gains (exact finite enumeration, no losses):
  - Sensors: `w=2,h=2` constant 11/256 gains (all argmin changed), periodic
    27/256; `w=3,h=2` constant 16/256 (argmin changed 30); held-out
    `w=2,h=3` constant 1/16 and parity 1/16; held-out `w=4,h=2` constant 0/16;
    autonomous periodic exterior `m=2` 0/256.
  - Actuators: `w=2,h=2` constant 0/256, periodic 8/256 (argmin changed 20);
    `w=3,h=2` constant 0/256; held-out `w=2,h=3` constant 3/16 (rules 58,
    178, 184; argmin changed 4), parity 0/16; held-out `w=4,h=2` constant
    0/16; autonomous periodic exterior `m=2` 0/256.
  - In all sensor/actuator scans actual minimum count never exceeds robust
    (`loss_count = 0` in every scan).

## 5. Feedback-coupled ring witnesses and Round-4 Rule 6

For homogeneous ring `w=2,h=2,N=4,pos=0,initial_mode='all'` all 16 initial
global configurations are checked; per-time alphabet is full `{0,1,2,3}`.

- **Rule 6 (Round-4 reproduction and temporal-correlation analysis)**:
  actual trajectory quotient `[4,3,2]` (2 bits), robust alphabet quotient
  `[4,4,2]` (2 bits), interface-faithful quotient `[4,4,2]` (2 bits).  The
  coupled replacement `[2,2,2]` (1 bit) with constant interface output 0 is
  verified on all 16 initial globals by our general coupled verifier, by an
  independent rollout simulator in tests, and by Round-4 lane-3's verifier;
  lane-3's replacement is verified by our verifier.  Both have the same initial
  map.  Final parity takes both values, giving exact 1-bit lower bound.  Our
  constant-interface replacement has 9 non-initial lifting pairs vs lane-3's
  11: standalone no-interface `22` bits, generic interface `30` bits,
  constant-interface compressed `22` bits, conservative with generic
  interface + lifting `39` bits (lane-3: `41`), full-state free-alphabet table
  `32` bits.  Thus the 1-bit separation survives persistent bits and
  constant-interface/standalone accounting, but conservative lifting or generic
  interface table accounting can exceed the 32-bit full-state free table.
  Interpretation: the ring's coupled trajectory correlation removes one
  layer-1 quotient class vs the robust alphabet, but does not reduce persistent
  bits; interface-faithfulness restores the robust profile.  The arbitrary
  1-bit witness relies on partial observation (unobserved trace/interface),
  occurrence splitting and hidden exterior initial state.
- **Rule 22 (nontrivial 1-bit coupled witness)**: actual trajectory quotient
  `[2,2,2]` (1 bit), robust alphabet `[3,2,2]` (2 bits), interface-faithful
  actual `[4,4,2]` (2 bits).  A total 2-state-per-layer machine with constant
  endpoint output 0 (`interface_outputs = 0` for both states/layers) and
  initial map `{0:0,1:1,2:1,3:0}` is coupled-valid on all 16 initial globals
  (our verifier + independent test rollout).  Final parity takes both values,
  so exact coupled persistent bits = 1 vs robust 2.  This witness is
  non-nilpotent (final observations include both 0 and 1).  Its open-loop
  trajectory arbitrary h=2 relaxation has profile `[1,2,2]` (also 1 bit) vs
  robust `[3,2,2]` (2 bits), illustrating that prescribed/open-loop machines
  can differ in state profile from coupled-valid machines even at the same
  persistent bit count.  Accounting: standalone no-interface `22`, generic
  interface `30`, constant-interface compressed `22`, lifting pairs `10` ->
  conservative `40`, full-state free table `32`; with exterior state 2 bits
  shared, actual `1+2=3` vs robust `2+2=4` vs full ring state `4`.
- **Rule 8 (nilpotent extreme)**: actual quotient `[1,1,1]` (0 bits), robust
  `[2,2,2]` (1 bit), interface-faithful `[4,3,1]` (2 bits); all 16 global
  configs collapse to constant declared observation 0, so a 1-state-per-layer
  replacement (0 bits, exact lower bound 0) is coupled-valid on all 16
  globals.  Constant-interface standalone `1` bit, generic interface `5`;
  lifting pairs 4 (0 width bits).  Rule 8 is nilpotent on this ring; reported
  as an extreme temporal-correlation collapse, not a generic witness.
- **Rule 2 (negative/open)**: actual trajectory quotient `[2,2,2]` (1 bit) vs
  robust `[3,3,2]` (2 bits), but bounded constant-interface 2-state coupled
  search found **no** coupled-valid 1-bit replacement; only the
  interface-faithful quotient `[4,3,2]` (2 bits) was verified coupled-valid.
  The trajectory-level reduction is not claimed as a coupled memory witness.
- **Feedback scans**: `w=2,h=2,N=4` all 256 rules x 5 modes: 520 profile
  differences, 66 persistent-bit drops; held-out 16 rules `w=2,h=3,N=4`: 48
  profile differences, 8 bit drops; held-out 16 rules `w=3,h=2,N=4`: 41
  differences, 8 bit drops.  **Interface-faithful persistent-bit drops = 0**
  in all three feedback scans (and interface-faithful bits can be higher than
  robust, e.g. rule 8).  These scan drops are trajectory-quotient reductions;
  only the explicit coupled witnesses above have coupled replacement
  certificates.

## 6. Same per-time alphabet, different allowed process (rule 136, `w=2,h=3`)

All four rows share per-time alphabet `{0,3}` at every layer; trace `none`,
final `parity`.  Quotient replacements for every row are product-verified over
all its automaton paths x initial states; actuator masks brute-force verified.

| process | allowed words | quotient profile (bits) | sensor min (masks) | actuator min (masks) | clairvoyant plan bits |
|---|---:|---|---:|---:|---:|
| robust Cartesian | 8 | `[3,3,3,2]` (2) | 2 (`3`) | 1 (`2`) | 96 |
| constant `{000,333}` | 2 | `[2,2,2,2]` (1) | 2 (`3`) | 1 (`2`) | 24 |
| parity-even (4 words) | 4 | `[2,2,2,2]` (1) | 2 (`3`) | 1 (`1,2`) | 48 |
| periodic phases `{030,303}` | 2 | `[1,1,1,1]` (0) | 2 (`3`) | 0 (`0`) | 0 |

This directly exhibits radically different memory (2 -> 1 -> 0 persistent
bits) and actuator decisions (1 -> 0 actuators) for identical per-time
alphabets, purely from temporal correlation.  Sensor minima happen to tie at 2
for this rule; separate sensor witnesses show gains (§4).

## 7. Scan coverage and monotonicity verification

All scans are exact finite enumerations (no wall-clock fields stored).

| scan | checks | profile diff | persistent-bit drops | increases / max-class inc / objective inc | interface-faithful bit drops |
|---|---:|---:|---:|---:|---:|
| open w1 h2 constant03 all256 | 1,280 | 0 | 0 | 0 | — |
| open w1 h2 parity03 all256 | 1,280 | 0 | 0 | 0 | — |
| open w1 h2 periodic03 all256 | 1,280 | 448 | 128 | 0 | — |
| open w1 h3 parity03 all256 | 1,280 | 160 | 64 | 0 | — |
| open w2 h2 constant03 all256 | 1,280 | 509 | 94 | 0 | — |
| open w2 h2 periodic03 all256 | 1,280 | 701 | 136 | 0 | — |
| open w2 h3 constant03 all256 (3 modes) | 768 | 398 | 104 | 0 | — |
| open w2 h3 parity03 all256 (3 modes) | 768 | 195 | 53 | 0 | — |
| open w2 h3 periodic03 all256 (3 modes) | 768 | 564 | 196 | 0 | — |
| open heldout w2 h3 constant03 | 80 | 43 | 7 | 0 | — |
| open heldout w2 h3 parity03 | 80 | 15 | 2 | 0 | — |
| open heldout w3 h2 constant03 (3 modes) | 48 | 37 | 9 | 0 | — |
| open heldout w3 h2 periodic03 (3 modes) | 48 | 39 | 13 | 0 | — |
| autonomous periodic ext m2 h2 all256 (3 modes) | 768 | 166 | 16 | 0 | — |
| autonomous frozen ext m2 h2 all256 (3 modes) | 768 | 212 | 20 | 0 | — |
| feedback ring w2 h2 N4 all256 | 1,280 | 520 | 66 | 0 | 0 |
| feedback ring heldout w2 h3 N4 | 80 | 48 | 8 | 0 | 0 |
| feedback ring heldout w3 h2 N4 (3 modes) | 48 | 41 | 8 | 0 | 0 |

Sensor/actuator scans (all checks, losses 0):
`sensor_w2_h2_constant` 11 gains/245 ties; `sensor_w2_h2_periodic` 27/229;
`sensor_w3_h2_constant` 16/240; held-out `sensor_w2_h3_constant` 1/15;
`sensor_w2_h3_parity` 1/15; held-out `sensor_w4_h2_constant` 0/16;
`sensor_autonomous_periodic_ext_m2` 0/256.
`actuator_w2_h2_constant` 0/256; `actuator_w2_h2_periodic` 8/248;
`actuator_w3_h2_constant` 0/256; held-out `actuator_w2_h3_constant` 3/13;
`actuator_w2_h3_parity` 0/16; held-out `actuator_w4_h2_constant` 0/16;
`actuator_autonomous_periodic_ext_m2` 0/256.

**Total verification summary**: 0 persistent-bit increases, 0 max-class-count
increases, 0 objective increases, 0 monotonicity violations across all scans.
All claimed witnesses have product/coupled verifications `ok=True`; all finite
and CA witnesses' optimal sensor/actuator masks were rechecked exactly.

## 8. Accounting and environmental predictability substitution

Persistent bits are online state width; table/encoder/interface/process bits
are description units; runtime lookups and cell evals are reported separately
and never converted into bits.

Key accounting points (exact numbers in `results.json`):

1. **Region-level persistent-bit savings are real and exact** for the listed
   temporal-correlation witnesses: e.g. finite n=2 periodic 1 -> 0; finite n=3
   constant 1 -> 0 (and occurrence-splitting arbitrary 2 -> 1 with quotient tie
   2 -> 2); CA w=1 rule 4 periodic 1 -> 0; CA w=2 rule 10 constant 2 -> 1;
   held-out rule 75 h=3 2 -> 1; autonomous hidden exterior CA rule 5 2 -> 1;
   feedback rule 22 2 -> 1; feedback rule 6 2 -> 1 for arbitrary replacement;
   feedback rule 8 1 -> 0 (nilpotent).
2. **Substitution convention matters.**  The actual boundary process carries
   predictive/hidden state: constant/parity/periodic phase processes 1 bit
   online (parity initial selector 0 bits), autonomous exterior `m=2` 2 bits,
   feedback ring exterior 2 bits.  If that state is charged *in addition* to
   the region:
   - constant/parity/periodic open-loop witnesses: actual region+process ties
     robust region+zero-process (e.g. rule 10: `1+1=2` vs `2`), while if the
     same process state is pre-existing/retained the actual total wins
     (`2` vs `3`).
   - autonomous hidden exterior `m=2`: actual `1+2=3` vs robust free-input
     abstraction `2` (actual loses if the abstraction needs no process state),
     but wins if the same exterior state is retained in both (`3` vs `4`) and
     beats full ring state `w+m=4` by 1 bit.
   - feedback ring rule 22/6: with the 2 exterior bits present in both,
     actual region+exterior `1+2=3` vs robust `2+2=4` vs full ring `4`.
3. **Description/interface/table accounting is not universally favorable.**
   For rule 22: standalone no-interface `22`, generic interface `30`,
   constant-interface compressed `22`, conservative with lifting `40`,
   full-state free-alphabet table `32`; constant-interface standalone beats
   full-state table, generic interface standalone `30<32`, conservative lifting
   `40>32`.  Rule 6: our replacement `22/30/39` (lane-3's `22/30/41`) vs
   full-state `32`.  Rule 8: `1/5/5`.  Open-loop CA rule 4 periodic: standalone
   with generic interface `5` vs full-state free-alphabet table `32` (but full
   on-the-fly state is only 2 bits); rule 10: `10` vs `32` (full on-the-fly 2).
   Thus table accounting can support or erase persistent-bit gains depending on
   the declared representation and interface charging; no universal storage
   advantage is claimed.
4. **Interface-faithful baseline**: for all three feedback scan domains,
   preserving the emitted endpoint pair drops the persistent-bit separation to
   **0** (interface-faithful bits often equal robust bits; rule 8 even needs 2
   bits vs robust 1).  The genuine coupled feedback memory separations rely on
   unobserved interface outputs/partial observation, consistent with Round-4
   lane 3.

## 9. Negative results, coverage limits and open risks

1. **w=1,h=2 constant/parity streams**: 0 profile differences/bit drops over
   all 256 rules; smallest constant-stream CA witness is w=2,h=2 (or h=3);
   w=1 periodic phases already separates at h=2 (rule 4).
2. **Interface-faithful feedback scans**: 0 persistent-bit drops in all three
   feedback scan domains; trajectory-quotient reductions must not be reported
   as coupled memory reductions without an explicit coupled-valid replacement
   (rule 2 is the explicit open case).
3. **Exact arbitrary solver bound**: arbitrary replacement optima are computed
   only for h<=2; h=3 findings are exact contextual quotient statements plus
   product-verified quotient replacements.  No claim is made that quotient
   optimum equals arbitrary optimum at h>=3.
4. **Finite sizes / held-out rules**: quotient scans cover w<=3 and h<=3;
   sensor/actuator held-out tasks cover up to w=4,h=2/3; feedback scans cover
   N=4 only (plus homogeneous w=3,N=4 m=1).  No asymptotic/exponent claim.
5. **Actuator scope**: actuators use open-loop boundary processes (independent
   boundary stream); actuator-modified endpoints feeding back to exterior cells
   are not modeled.  Plan bits are clairvoyant open-loop tables, not causal
   feedback policies.
6. **Environment state convention**: whether the hidden/predictive boundary
   process state is pre-existing/shared or must be added to region memory
   determines combined persistent-bit winners; both conventions are reported
   explicitly (`memory_substitution` in results).
7. **Full-state/interface design choices**: process generator raw table vs
   local-rule description and generic vs constant-compressed interface tables
   change total description comparisons; units are reported separately and no
   arbitrary memory/preprocessing/runtime exchange rate is assumed.
8. **No stochastic processes, stationary infinite-horizon quotients, or
   multi-block hierarchical composition** in this lane.

## 10. Claim status summary

- **Proved finite certificates:** smallest 2-state finite witnesses (periodic
  h=2 and parity h=3); 3-state constant-stream quotient and occurrence-splitting
  arbitrary witnesses; exhaustive small search counts; smallest CA w=1,h=2
  rule 4 periodic and w=2,h=2 rule 10/rule 4 witnesses; held-out rule 75 h=3
  quotient + product-verified quotient replacement; held-out sensor rule 178
  and actuator rule 58 with brute-verified masks; autonomous exterior CA rule 5
  hidden-state witness; feedback rule 6 reproduction/cross-verification, rule
  22 1-bit coupled exact witness, rule 8 0-bit nilpotent witness; same-alphabet
  rule 136 comparison; accounting identities and no-loss/zero-increase
  monotonicity scan totals.
- **Numerically supported finite scans:** profile/drop/gain counts across
  declared small finite rule/width/horizon domains; feedback trajectory-quotient
  reductions with interface-faithful drops 0.
- **Negative / open:** w=1,h=2 constant/parity no separation; rule 2 no
  coupled certificate in bounded constant-interface 2-state search; no h>=3
  exact arbitrary optimum; no asymptotic or universal total-storage advantage;
  actuator-feedback ring coupling not modeled.
