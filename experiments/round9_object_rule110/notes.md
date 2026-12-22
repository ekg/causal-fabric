# Round-9 lane W7 — constructive Rule-110 glider discovery and moving-region certificate

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything reported here is exact integer / rational /
boolean arithmetic over bounded, explicitly declared search spaces.  There is
no floating point, no random sampling inference, and no wall-clock dependence.
Bounded results never imply asymptotic claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round9_object_rule110.run_all
python3 -m pytest -q tests/test_round9_object_rule110.py
```

Artifacts (all owned by this lane):

- `experiments/round9_object_rule110/rules.py` — exact Rule-110 / Rule-30 ring
  and shrinking-window dynamics, shifts, LCG rows, hashing helpers.
- `experiments/round9_object_rule110/discovery.py` — exact pure-shift
  background census, bounded observation background selection, constructive
  rigid moving-defect discovery, moving-region certificate, frame/block/species
  alternatives.
- `experiments/round9_object_rule110/transducer.py` — moving-region block
  transducer, exact Moore behavioral quotient, sensors / actuators / memory /
  environment analyses, negative controls.
- `experiments/round9_object_rule110/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json` (SHA-256 of results, sources, notes,
  claims and test).
- `experiments/round9_object_rule110/notes.md`, `claims.tsv`,
  `tests/test_round9_object_rule110.py`.

`run_all` on the development machine runs in about 3 s and does not modify any
file outside this lane.

## 1. Model and conventions

- **Rule convention** (project `context.md`, Round-8 lanes):
  `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; Rule 110 is `R = 110`.
- **Ring convention:** cell `i` is bit `i` of an integer, cell `0` leftmost,
  synchronous radius-one update with neighbours `i-1`, `i+1` modulo `n`.
  `shift_s[i] = x[i-s]` (pattern moves right by `s > 0`).
  `shrink_row(ext, rule, q)` applies the local rule `q` times on the interior of
  a finite open row (`L -> L - 2q`); it is the exact causal cone of the
  surviving cells and never wraps.
- **Background (ether) convention:** the discovered word
  `w = 00010011011111` has minimal spatial period `p = 14`, satisfies
  `F(w) = shift_s(w)` with `s = 10`, temporal period `L = p/gcd(p,s) = 7`, and
  `F^t(w)[i] = w[(i - s*t) mod p]`.  In the lab frame the ether pattern phase
  moves right by 10 cells per step (equivalently left by 4).
- **Defect:** on a ring of width `N` initialized to the ether with an inserted
  seed, `D_t = X_t XOR B_t` where `B_t = F^t(ether ring)`.
- **Moving frame (block time `q`, displacement `d` per block):**
  `Y_k[j] = X_{k*q}[a_0 + d*k + j]`.  Translation invariance gives the exact
  block map `G(Y)[j] = F_R^q(Y)[j + d]` (radius-`q` CA).  A moving boundary is
  **causal** iff `|d/q| <= 1`; the shrinking-window form of the block
  transducer requires `|d| <= q`.
- **Block transducer (declared external ports):**
  - state `x in {0,1}^w` = window contents at a block time;
  - input `u = (u_L, u_R)` with `n_L = max(0, q-d)`, `n_R = max(0, q+d)`
    exterior light-cone cells (`2q` bits total); transition
    `delta(x,u) = shrink_row(u_L + x + u_R, rule, q)`;
  - output (declared `layers` convention) `y_L = x[0..q+d-1]`,
    `y_R = x[w-(q-d)..w-1]` (`2q` bits total): the outgoing boundary layers a
    neighbouring block reads.  An `edges` convention `y = (x[0], x[w-1])` is
    used only as an output-encoding sensitivity check.
- **Behavioral quotient:** exact Moore/Mealy equivalence (refinement of the
  output partition until stable) over all finite input words, on a declared
  initial-state set `Omega`.  Reported sets: all `2^w` states; states reachable
  from the object state; all states with input restricted to the natural stream;
  the discovered object orbit.
- **Cost vector** fields are kept separate: `frame_block_time_q`,
  `frame_displacement_d`, `frame_velocity_lab`, `window_width_w`,
  `quotient_states`, `state_bits = ceil(log2 Q)`,
  `input/output_alphabet_bits_per_block`, `input/output_bits_per_lab_step`,
  `transition_table_entries`, `program_bits_declared`, `clock_bits`,
  `encoder_bits_declared`.  Declared encodings are labelled as such.

All declared caps are in `discovery.py` (`BACKGROUND_CAPS`, `GLIDER_CAPS`,
`CERT_CAPS`) and recorded in `data/results.json["caps"]` and `manifest.json`.

## 2. Background discovery from bounded spacetime observations

`pure_shift_background_census(rule=110, p_max=16)` enumerates the functional
graph on every `p`-ring (`p = 1..16`, max 65,536 states) and keeps cycles whose
representative has minimal spatial period `p` and satisfies
`F_R(b) = shift_s(b)` with `s != 0`; spatial shift orbits are deduplicated by
the lexicographically smallest rotation.  Exact result (197 checks, 0 failures;
also checks cycle length `= p/gcd(p,s)`):

| word (canonical rotation) | p | s | orbit size | cycle length | basin fraction on its own ring |
|---|---:|---:|---:|---:|---:|
| `0111` | 4 | 2 | 2 | 2 | `3/4` |
| `00101111` | 8 | 5 | 8 | 8 | `1/32` |
| `001111011` | 9 | 3 | 3 | 3 | `9/256` |
| `00010011011111` | 14 | 10 | 7 | 7 | `4221/8192` (`8442/16384`) |

The observation ensemble is exact and deterministic: ring width `N_obs = 56`,
horizon 400, 20 LCG trials (`seed 20240917 + 7919*trial`), late window rows
`t = 300..399`, scoring exact cell agreements of each candidate against
`phase`-shifted `w[(i - s*t + phase) mod p]` with the phase optimised per trial
(each trial ring can settle at an independent ether phase).  Candidates whose
minimal period divides `N_obs` are scoreable; the `p = 9` candidate is recorded
as incompatible with `N_obs = 56` and not scored:

| candidate | agreement (exact cells) | fraction |
|---|---:|---:|
| `00010011011111` (p=14) | 92,960 / 112,000 | `83/100` (0.83) |
| `0111` (p=4) | 65,990 / 112,000 | `6599/11200` (0.5892) |
| `00101111` (p=8) | 58,466 / 112,000 | `29233/56000` (0.522) |

Selected background: **`w = 00010011011111`, p = 14, s = 10** — the standard
Rule-110 ether, discovered by the rule + bounded observations, not hardcoded.
Direct-simulation verification on its own 14-ring: minimal spatial period 14;
`F(w) = shift_10(w)`; `F^7(w) = w`; phase formula checked at all `14*7 = 98`
`(i,t)` cells with 0 failures.

## 3. Constructive glider discovery (no shape hardcoded)

`discover_gliders(rule=110, background)` scans a ring `N = 14*80 = 1120`
(centre 560), every seed block length `L = 1..6`, every one of the 14 ether
phases, and every bit pattern except the unchanged background block (1,680
non-trivial seeds).  Caps: horizon `T = 50`, defect span `<= 40`, `q <= 24`, at
least 12 rigidity checks, `t0` scanned over all times with enough checks.

A seed is accepted only if for some `(t0, q, d)` and every checked
`t in [t0, T-q]`: `D_t` is non-empty, strictly interior (not touching the ring
boundary), has span `<= 40`, and `D_{t+q} = shift_d(D_t)` (exact bitwise).  In
addition the full ring trajectory must satisfy `X_{t+q} = shift_d(X_t)` for all
checked `t` (phase lock with the ether).

Exact counts: **1,680 tested, 37 accepted, 1,643 rejected**; 313 seeds have
empty defect at `T`; 4,750 rigidity checks and 1,481 full-translation checks,
0 failures.  Per length (accepted/tested): `L=1: 0/14, 2: 0/42, 3: 0/98,
4: 2/210, 5: 11/434, 6: 24/882`.

Six species (canonical shape cycle + `(q,d)`):

| species | q | d | defect sizes per phase | object window width | first seed (L, offset, word, t0) |
|---|---:|---:|---|---:|---|
| **selected** | 3 | 2 | `[3, 3, 5]` | **7** | `L=4, offset=12, 0111, t0=0` |
| A2 | 3 | 2 | `[5, 5, 7]` | 12 | `L=5, offset=6, 01110, t0=2` |
| A3 | 3 | 2 | `[5, 5, 9]` | 12 | `L=5, offset=6, 01000, t0=2` |
| A4 | 3 | 2 | `[9, 9, 5]` | 16 | `L=6, offset=0, 100101, t0=11` |
| B1 | 7 | 0 | `[7, 5, 6, 10, 6, 8, 8]` | 15 | `L=6, offset=8, 101000, t0=2` |
| B2 | 7 | 0 | `[4, 6, 9, 6, 8, 7, 12]` | 15 | `L=4, offset=11, 0101, t0=12` |

All species satisfy the ether phase-lock congruence `d == 10*q (mod 14)` and
their seed records pass exact full-translation checks.  The selected minimal
species (period 3, lab displacement 2, canonical shape cycle
`([0,2,3],[0,1,4],[0,1,2,4,6])`, seed `0111`) **independently reproduces** the
minimal species found in Round 8 lane B2 under different caps (there:
seed length cap 8, `T=60`, `q<=20`, 16 species overall).  Names (A/B/Cook
labels) are not asserted.

## 4. Exact moving-region certificate (selected species)

Declared ring: `N = 1120`, ether `w` with phase 0, seed `0111` written at
absolute positions `572..575` (centre 560 + offset 12), `t0 = 0`.
Initial ring-row hash: `initial_ring_row_sha256 =
0dc4fee9133e74548e8a2123325bb72891d52618f8e7140257e562d4f14d83d6`.

- **Moving frame:** block time `q = 3` lab steps, displacement `d = 2` cells
  per block, schedule `a_t = a_0 + floor(d*t/q)` with increments `[0,1,1]`
  (period 3, sum 2), `a_0 = 569`.
- **Lab velocity:** `2/3` (`d=2, q=3`, reduced).  **Period:** `q = 3`.
- **Exact spacetime identity:** `X_{t+3} = shift_2(X_t)` for all checked
  `t = 0..57` on the whole 1120-ring (58 checks, 0 failures).  Equivalently the
  infinite spacetime diagram is invariant under `(i,t) -> (i+2, t+3)`.
- **First valid (q,d) pairs** from the exact grid scan `q=1..9`, `|d|<=12`
  (387 checks): `(3,2)`, `(6,4)`, `(9,6)` — all multiples; `(3,2)` is minimal.
- **Ether-frame velocity:** `d - s*q = -28` per period, velocity `-28/3`;
  phase lock `(d - s*q) mod 14 = 0`.  (Frame conventions: lab velocity `2/3`;
  the ether pattern phase advances by `s = 10` cells/step; the ether frame at
  velocity 10, or `-4 = 10 mod 14`, is not a causal moving boundary since
  `|v| > 1`.)
- **Minimal moving spacetime window:** `w = 7`, window `[569, 575]` at `t=0`
  and `[a_t, a_t+6]` in general; the defect support cycle is
  `{572,574,575}`, `{571,572,575}`, `{570,571,572,574,576}` at `t=0,1,2`,
  contained strictly inside the window at all three phases (0 exterior defect
  cells).  Exhaustive scan over all integer offsets `c_1,c_2` in `[-64,64]`
  (and therefore all 3-step integer schedules with average displacement
  `2/3`; bound sufficient for any width `<= 40`) gives minimum width **7**
  (witness offsets `[0,-3,-2]`, increments `[-3,1,4]`; the canonical schedule
  `[0,1,1]` also achieves 7).
- **Comoving window cycle:** `t mod 3 = 0: 1110111`, `1: 1011101`,
  `2: 1101110` (period checks 58, 0 failures); at block times the frame is
  static (`Y_{kq}` fixed).
- **Block-step boundary streams (constant):**
  - input left/trailing 1 cell `[0]`, input right/leading 5 cells
    `[0,1,0,0,1]` (`u_int = 36` LSB-first);
  - output left 5 cells `[1,1,1,0,1]`, output right 1 cell `[1]`
    (`y_int = 55` LSB-first);
  - constant over 20 block checks, 0 failures; `delta(x*, u*) = x*`.
- **Per-lab-step boundary stream (period 3):** incoming cells
  `[[0,0],[1,1],[1,1]]`, outgoing edge pair `[[1,1],[1,1],[1,0]]`; minimal
  stream period 3 for both; 2 incoming bits and 2 outgoing bits per lab step.
- **Object state:** `x* = 1110111` (`x_int = 119`), ether-window XOR
  `[0,0,0,1,0,1,1]` (offsets 3,5,6); fixed point of the block map with natural
  input `u* = 36`: `delta(x*,u*) = x*` verified exactly.
- **Spacetime / stream hashes (SHA-256 of canonical ASCII serializations):**
  - `comoving_window_cycle_sha256` =
    `002dd2c33e5781f388eb4c380618769fd5bd18920518654b66144bf215dab59a`;
  - `defect_support_cycle_sha256` =
    `1212800ad7206988b453790a9936d7ce48cfe939c7e0cc7de7d3670d76b46643`;
  - `full_lab_spacetime_sha256` (61 rows x 1120 cells) =
    `710dd9d8aaef8d9584b371e025de521208669ab41a94cb6c1ecae1bd8b21d3b8`;
  - `boundary_stream_sha256` =
    `a294191f9d8939f30369d7dde100ac6e323967c6bde980580adcf8090442d912`;
  - initial window `1110111` hash =
    `699df1d35dff2d3e68581f6c67e6c4533c310d1dab6b7e34358abde47b0971db`.

## 5. Minimal boundary transducer and exact behavioral quotients

For the selected object the declared block transducer has `q=3`, `d=2`, `w=7`,
`n_L=1`, `n_R=5` (6 input bits, 64 input words), `n_out_L=5`, `n_out_R=1`
(6 output bits, `layers` convention).

| initial-state set `Omega` | states | quotient states | state bits |
|---|---:|---:|---:|
| `Omega_all` (all `2^7` windows, all 64 inputs) | 128 | **128** | 7 |
| `Omega_reach_from_xstar` (reachable from `x*` under all inputs) | 112 | **112** | 7 |
| `Omega_all` with input restricted to natural stream `u*` | 128 | 128 | 7 |
| `Omega_object_orbit` (`{x*}` under natural stream) | 1 | **1** | 0 |
| per-lab-step boundary stream generator | — | **3** (period 3) | 2 |

The full-state interactive quotient equals the full state space at `w=7`
(partition refinement converges in 2 iterations; fingerprint hash
`b8c60e20e3cd72bad66473744770663990436e97ab48073f10b55f834bed1186`).  Wider
windows (same frame/schedule, output `layers`, all inputs):

| `w` | states | quotient states | state bits | residual memory beyond 6 output bits | class sizes |
|---:|---:|---:|---:|---:|---|
| 7 | 128 | 128 | 7 | 1 | 128 singletons |
| 8 | 256 | 256 | 8 | 2 | 256 singletons |
| 9 | 512 | 504 | 9 | 3 | 496 singletons + 8 pairs |
| 10 | 1024 | 973 | 10 | 4 | 922 singletons + 51 pairs |

Declared cost vector for the selected object (full-state `Omega_all`, `layers`):
`frame_block_time_q=3`, `frame_displacement_d=2`,
`frame_velocity_lab=2/3`, `window_width_w=7`, `quotient_states=128`,
`state_bits=7`, `input/output_alphabet_bits_per_block=6`,
`input/output_bits_per_lab_step=2`, `input_alphabet_size=64`,
`transition_table_entries=8192`, `program_bits_declared=106496`,
`clock_bits=2`, `encoder_bits_declared=16`.
The **economical object description** is the natural-orbit one: 1 state (0
bits) per block, or a 3-state (2-bit) generator for the period-3 per-lab-step
boundary stream, versus 7 bits of window state and 1120 bits of ring row.

**Output-encoding sensitivity:** with `edges` output `(x[0],x[w-1])` the full
quotient shrinks to 88 states at `w=7` and 160 at `w=8` (versus 128 / 256 for
`layers`).  Quotient counts depend on the declared output convention.

**Functional input ports (sensor minimality):** over all 128 states x 64 input
words, input bit 0 (the single left/trailing boundary cell) has **zero Boolean
influence** on the block transition (`[False, True, True, True, True, True]`;
likewise at `w=8,9`).  The functional input interface is therefore **5 bits**
(right/leading cells), alphabet 32; fixing bit 0 = 0 leaves the quotient at 128
states.  This matches a local exact lemma: for Rule 110, `F^q` centre over a
`(2q+1)`-cone does not depend on the leftmost cone cell for `q=3,4` (while
`q=1,2` use all cone cells; 128 and 512 exhaustive cone assignments).  Hence
`input_bits_per_lab_step = 2` declared, functional `5/3` bits per lab step.

**Output ports:** dropping single output bits `0..5` changes the full quotient
to `[64, 111, 127, 128, 128, 128]`; bits 3,4,5 are individually redundant, and
the smallest output subsets preserving `Q=128` have size 4: `{0,1,2,3}` or
`{0,1,2,4}`.

## 6. Sensors, actuators, memory, environmental dependencies

Exact finite-difference Boolean analyses on the block transducer from `x*`:

- **Sensors** (block-0 input channel variations over all 64 words, horizon 8
  blocks): input channels `1..5` (right/leading boundary cells) influence
  future outputs with earliest lag 1; channel `0` (left/trailing cell) has zero
  influence (consistent with the functional-input result).  Output channels
  affected per input channel: 40, 40, 39, 38, 35 distinct `(lag, output_bit)`
  channels for bits 1..5; output bit 2 is affected only at lags 2,3.
  Lag-0 outputs are input-independent.
- **Actuators** (all 128 states under the natural stream, horizon 4): all 6
  declared output channels are state-controllable at lags 0..4; the lag-0
  output map is surjective onto all 64 output words (2-to-1 from the 128
  states, the hidden middle bit being residual memory).  Flipping single state
  bits of `x*` changes `5,5,10,10,13,10,13` `(lag, output_bit)` channels for
  bits `0..6`; boundary state bits (`0`, `1`, `6`) have the most immediate
  effect.
- **Memory:** residual state classes beyond the 6 declared output bits are
  `1,2,3,4` bits for window widths `w=7,8,9,10`; the full-state quotient is
  `128, 256, 504, 973`.  The discovered object orbit is 1 state (block frame),
  and the period-3 per-lab-step boundary stream needs 3 generator states
  (2 bits).
- **Environmental dependencies:** under the natural stream `u* = 36`, the
  block map on the 128 window states has **9 fixed points**
  `[28,29,31,100,101,113,118,119,125]` with basin sizes
  `{28:3, 29:3, 31:58, 100:45, 101:3, 113:4, 118:3, 119:1, 125:8}`, and every
  orbit has cycle period 1.  `x* = 119` is a fixed point with basin size 1.
  Under arbitrary *constant* boundary streams over 8 blocks only 18 of 64 words
  preserve `x*` (the 18 words are exactly the one-block fixed inputs); the
  all-zero stream sends `x* -> 0` and the all-one stream to `50`.  One-block
  boundary perturbations followed by the natural stream: 18/64 stay at `x*`
  immediately; the remaining 46/64 are not recovered within 8 blocks (they
  relax to other fixed points).  The object therefore relies on the ether
  boundary stream; it is not self-correcting against arbitrary boundary
  streams.

## 7. Adversarial alternatives: why this boundary/frame/window is economical

1. **Window width (same frame/schedule):** the narrow-window scan shows
   exterior defect cells over the period `8, 7, 6, 4, 2, 1, 0` for
   `w = 1,2,3,4,5,6,7` (best alignment per width).  `w=7` is the unique
   smallest closed spacetime tube (exhaustive schedule/offset minimum 7).  A
   block-time-only window of width 4 (`block_time_defect_span_width = 4`)
   contains the defect at block times but leaks 4 defect cells at intermediate
   lab phases.  Wider windows `w=8..10` keep the object but increase the
   full-state quotient and residual memory (256/504/973 states).
2. **Block period/displacement:** exact grid `(q,d)` valid pairs are
   `(3,2), (6,4), (9,6)`.  `(3,2)` has the smallest clock (2 vs 3 vs 4 bits),
   input alphabet (64 vs 4096 vs 262144), and table size (8192 vs >=524288 vs
   >=33554432 entries; only `(3,2)` was fully minimized under caps).
3. **Frame velocity (balanced integer schedules, exact widths at horizons
   `T = 3,6,9,12`):**

   | `v` | 3 | 6 | 9 | 12 |
   |---|---:|---:|---:|---:|
   | `-1` | 9 | 14 | 19 | 24 |
   | `-2/3` | 8 | 12 | 16 | 20 |
   | `-1/2` | 8 | 12 | 15 | 19 |
   | `-1/3` | 8 | 11 | 14 | 17 |
   | `0` (lab) | 8 | 10 | 12 | 14 |
   | `1/3` | 7 | 8 | 9 | 10 |
   | `1/2` | 7 | 8 | 8 | 9 |
   | **`2/3` (selected)** | **7** | **7** | **7** | **7** |
   | `1` | 8 | 9 | 10 | 11 |

   Only the glider's rest frame `v = 2/3` keeps the required window width
   constant (`7`) over the declared horizons; the stationary lab frame needs
   width 8, 10, 12, 14 for `T = 3,6,9,12`, i.e. linear growth.  Frames at the
   ether phase velocities `10` and `-4` have `|v| > 1` and are **not causal**
   moving boundaries (`refuted` as admissible block frames).
4. **Species alternatives:** the 6 discovered species have minimum tube widths
   `7, 12, 12, 15, 15, 16`; the selected species has the smallest window,
   smallest defect sizes (`[3,3,5]`), and the only `t0 = 0` minimal seed
   (`0111`).  The stationary species (`q=7,d=0`) need width 15 and a 7-phase
   period; they are valid objects but strictly larger in every declared cost
   entry.
5. **Output convention:** declaring only edge pair outputs gives smaller
   quotients (88 at `w=7`), so reported minimal state counts are relative to
   the declared port map; the `layers` convention is chosen because it exposes
   the full outgoing boundary stream.

## 8. Negative controls

- **Seed rejection:** 1,643/1,680 seeds rejected; single-cell seeds 0/14
  accepted (3 die, the rest grow non-rigidly); 313 seeds have an empty defect at
  `T` (died out); all 6 species come from multi-cell seeds at t0 matching the
  rigidity window.
- **Rule-30 chaos control:** with the all-zero fixed background (`p=1, s=0`) and
  the same caps, Rule 30 yields 0 accepted seeds out of 120 (growing
  triangles exceed the span cap; no rigid moving defect).
- **Random ring control:** 32 deterministic LCG rows on the 1120-ring; 0/32
  have any valid block pair `(q,d)` in `q<=9, |d|<=12` over horizon 60, and
  0/32 have defect span `<= 40` at `t=0` (chaotic rows are not localized).
- **Fixed-point control:** 3/32 random 7-bit window states are fixed under the
  natural input `u*` as well; being a fixed point under `u*` alone does not
  identify the glider (9 fixed points exist).  Identification comes from the
  constructive defect-rigidity discovery plus the minimal closed window.

## 9. Claims ledger (summary; full rows in `claims.tsv`)

| id | claim | status |
|---|---|---|
| 01 | Background discovery selects the 14-cell ether from the rule + bounded observations; exact direct verification | independently reproduced |
| 02 | Constructive seed scan finds 6 rigid species incl. minimal `(q,d)=(3,2)`, sizes `[3,3,5]`, seed `0111`; 0 translation failures | independently reproduced |
| 03 | Exact moving-region certificate: `X_{t+3}=shift_2(X_t)`, `w=7`, `a0=569`, streams, hashes, block fixed point | proved |
| 04 | Minimal moving window width is 7 over all 3-step schedules; narrower windows leak defect cells | proved |
| 05 | Frame comparison: only `v=2/3` keeps width 7; lab `v=0` grows; ether frames `|v|>1` non-causal | proved |
| 06 | Exact valid `(q,d)` grid = `(3,2),(6,4),(9,6)`; `(3,2)` minimal cost | proved |
| 07 | Exact behavioral quotients for declared `Omega` sets and widths 7..10; stream generators 1 and 3 states | proved |
| 08 | Functional input interface is 5 bits (left boundary bit inert); local Rule-110 3-cone lemma | proved |
| 09 | Output-port necessity: minimal subset size 4 preserves `Q=128`; `edges` convention changes `Q` | proved |
| 10 | Sensors/actuators/memory/environment exact finite results (fixed-point landscape, fragile boundaries) | proved |
| 11 | Species and window alternatives: selected species is strictly smallest in declared cost entries | proved |
| 12 | Negative controls: rejected seeds, Rule 30, random rows/windows | proved |
| 13 | Hypothesis that the declared 6-bit input interface is fully functionally used | refuted |
| 14 | Hypothesis that the ether frame (`v=10` or `-4`) is an admissible causal moving boundary | refuted |
| 15 | Asymptotic glider classification / Cook glider labels / universality from these bounded scans | conjectural |

## 10. Limitations and open risks

- All discovery/census claims are bounded by the declared caps (`p<=16`,
  `L<=6`, `T=50`, `span<=40`, `q<=24`, ring 1120; window quotients `w<=10`).
  They are exact for those finite spaces and imply no asymptotic classification.
- The ether was selected among pure-shift backgrounds (`s != 0`) using a
  declared observation ring `N_obs = 56`; a different observation ring or cap
  could weight backgrounds differently (the `p=9` candidate is excluded by
  tiling compatibility and the `p=4` candidate has a larger basin on its tiny
  own ring).  The selected ether matches the standard Rule-110 ether convention.
- Glider names (A/B/Cook labels) are not assigned; this is a discovery and
  object-transducer certificate, not a collision library or universality proof.
- The block transducer's reported state counts depend on the declared external
  output convention and initial-state set; the `layers` convention and each
  `Omega` are stated explicitly.
- The functional inertness of the left input bit is verified for
  `q=3, d=2`, `w=7,8,9` and the local 3/4-step cone; a general statement for all
  `q` would need a separate proof and is not claimed.
- `x*` has basin size 1 under the natural block map and is fragile to boundary
  stream changes; this is an exact finite observation about the declared
  interface, not a claim about all possible perturbations of the infinite CA.
