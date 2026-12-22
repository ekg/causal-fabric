# Round-11 lane A3 — constructive Rule-110 ether glider catalogue and interface characterization

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything reported here is exact integer / rational /
boolean arithmetic over bounded, explicitly declared search spaces.  There is no
floating point, no random sampling inference and no wall-clock dependence.
Bounded results never imply asymptotic claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_rule110_catalog.run_all
python3 -m pytest -q tests/test_round11_rule110_catalog.py
python3 tools/verify_manifests.py
```

`run_all` writes `data/results.json` and `manifest.json` (SHA-256 of results,
owned source/notes/claims/test files, declared caps, command, lane) and runs in
about 9 s on the development machine; it modifies no file outside this lane.

Owned artifacts:

- `experiments/round11_rule110_catalog/rules.py` — exact ECA rule/ring/open-row
  primitives, `step_bits`, shifts, supports, hashes, rationals.
- `experiments/round11_rule110_catalog/ether.py` — exact pure-shift background
  census, own-ring basins, bounded observation selection, direct verification.
- `experiments/round11_rule110_catalog/species.py` — bounded seed/defect scan,
  canonical species catalogue, window-width conventions and exact theorem,
  hashes, valid block pairs, narrow-window leakage, alternative-frame widths,
  reflection keys, exact ether-phase robustness.
- `experiments/round11_rule110_catalog/interfaces.py` — per-step moving-window
  causal interface, reachable-state graph, exact Moore partition refinement,
  sensor/actuator/memory/environment summaries, block-step reference
  transducer for the minimal species.
- `experiments/round11_rule110_catalog/controls.py` — Rule-30 control,
  non-selected-background scans, random-row control, reflection table control,
  wider-window growth scan, fixed-point window sample.
- `experiments/round11_rule110_catalog/run_all.py` — deterministic driver.
- `experiments/round11_rule110_catalog/notes.md`, `claims.tsv`,
  `data/results.json`, `manifest.json`, `tests/test_round11_rule110_catalog.py`.

## 1. Conventions and model

- **Rule convention** (Round-11 brief):
  `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`, `R = 110`.
- **Ring convention:** cell `i` is bit `i` of an integer, cell `0` leftmost;
  synchronous radius-one update with neighbours `i-1, i+1 mod n`;
  `shift_s(x)[i] = x[(i - s) mod n]` (pattern moves right by `s > 0`).
  Open rows are zero-padded outside; `shrink_row(row, rule, q)` is the exact
  causal cone of the surviving interior cells and never wraps.
- **Ether convention:** a minimal-period word `w` with `F_R(w) = shift_s(w)`.
  Then `F_R^t(w)[i] = w[(i - s*t) mod p]` and temporal period
  `L = p / gcd(p, s)` (`L = 1` for `s = 0`).  Both raw `s in 0..p-1` and the
  signed representative in `(-p/2, p/2]` are reported.
- **Defect and rigidity:** on a ring of width `N` tiled by the ether,
  `D_t = X_t XOR B_t` with `B_t = F_R^t(ether ring)`.  A rigid species has
  `D_{t+q} = shift_d(D_t)` for all declared checked times, and — when
  phase-locked — the full ring satisfies `X_{t+q} = shift_d(X_t)`.
- **Velocities:** lab-frame velocity is the exact rational `d/q` (cells per lab
  step, right positive).  Ether-frame displacement over `q` steps is
  `d - s*q`; we report the raw integer, the residue `mod p`, and the signed
  residue in `(-p/2, p/2]`.  `residue = 0` is the phase-lock condition.
- **Moving-window schedule (periodic convention):** period-`q` integer window
  offsets `c_r` (`c_0 = 0`, `c_{r+q} = c_r + d`); increments satisfy
  `e_r = c_{r+1} - c_r` for `r < q-1` and `e_{q-1} = d - c_{q-1}`.
- **Balanced linear convention:** increments restricted to
  `{floor(d/q), ceil(d/q)}` (the integer rounding of a linear window
  `a + v t`, `v = d/q`); the lexicographically smallest minimal-width balanced
  schedule is used as the declared frame for the boundary transducer.
- **Exact causal interface:** external input at lab step `t` is the row at time
  `t` restricted to `(backward cone of W_{t+1}) \ W_t`.  With increment
  `Delta = a_{t+1} - a_t` the interface has `n_L = max(0, 1 - Delta)` left
  cells and `n_R = max(0, 1 + Delta)` right cells (`n_L + n_R = 2` for
  `Delta in {-1, 0, 1}`).  State is `(phase r, window word)`; transition is one
  exact local CA step on `u_L + x + u_R`; declared readouts are the full window
  word (`w` bits) or the edge ports `(x[0], x[w-1])` (`2` bits).

All declared caps are in `ETHER_CAPS`, `SCAN_CAPS`, `CATALOGUE_CAPS`,
`INTERFACE_CAPS` and recorded in `data/results.json["caps"]` and
`manifest.json["parameters"]`.

## 2. Rule-derived ether discovery and exact verification

`pure_shift_census(rule=110, p_max=16)` enumerates every `p`-ring functional
graph (`p = 1..16`, at most `2^16` states), keeps minimal-period cycles with
`F_R(w) = shift_s(w)`, `s != 0`, deduplicates spatial shift orbits by the
lexicographically smallest rotation, and verifies minimal period, the
canonical-word shift relation and cycle length `p / gcd(p, s)`.

Exact census (209 checks, 0 failures):

| word | p | s raw | s signed | orbit / cycle length | temporal cycles in shift orbit | own-ring basin |
|---|---:|---:|---:|---:|---:|---:|
| `0111` | 4 | 2 | 2 | 2 | 2 | `3/4` |
| `00101111` | 8 | 5 | -3 | 8 | 1 | `1/32` |
| `001111011` | 9 | 3 | 3 | 3 | 3 | `9/256` |
| `00010011011111` | 14 | 10 | -4 | 7 | 2 | `4221/8192` |

(`temporal_cycles_in_shift_orbit` counts distinct functional-graph cycles per
canonical shift orbit; it equals `gcd(p, s)` for these candidates.  The shared
word-based filter keeps one candidate per canonical spatial orbit.)

Selection is rule-derived and uses no hardcoded word: 20 deterministic LCG
initial rows on observation ring `N_obs = 504` (the lcm of the four candidate
periods, so every candidate is scoreable), horizon `300`, late window
`t = 200..299`, exact cell-agreement scoring with the ether phase optimised
per trial (`lcg seed 20240917`, trial stride `7919`):

| candidate | agree cells / total | exact fraction |
|---|---:|---:|
| `00010011011111` (p=14) | 585,036 / 1,008,000 | `16251/28000` (0.5804) |
| `0111` (p=4) | 555,282 / 1,008,000 | `4407/8000` (0.5509) |
| `001111011` (p=9) | 529,378 / 1,008,000 | `264689/504000` (0.5252) |
| `00101111` (p=8) | 523,732 / 1,008,000 | `130933/252000` (0.5196) |

Selected background: **`00010011011111`, `p=14`, `s=10` (signed `-4`),
temporal period `L=7`**.  Direct verification on its own 14-ring: minimal
spatial period 14, `F(w) = shift_10(w)`, `F^7(w) = w`, phase formula
`F^t(w)[i] = w[(i - 10t) mod 14]` checked at all `14*7 = 98` `(i,t)` cells with
0 failures.  `word_sha256` and `phase_cycle_sha256` are recorded in
`results.json["ether"]["verification"]`.  This independently reproduces the
Round-9 selected ether word and period under a different observation ring
(`504` vs `56`), now also scoring the p=9 candidate.

## 3. Bounded rigid-species scan

`discover_species(rule=110, background, SCAN_CAPS)` on ring
`N = 14*80 = 1120` (centre 560) scans every contiguous seed block of length
`L = 1..8` at every one of the 14 ether phases and every bit pattern differing
from the background block.  Caps: horizon `T = 50`, defect span `<= 16`,
`q <= 24`, at least 12 rigidity checks, all `t0`.

Acceptance requires, for some `(t0, q, d)` and every checked time, a non-empty
strictly interior defect with span `<= 16` and exact
`D_{t+q} = shift_d(D_t)`, plus exact full-ring translation
`X_{t+q} = shift_d(X_t)` for all checked times.

Exact counts: **7,028 seeds tested, 194 accepted, 6,834 rejected** (sum of
rejections per length), 7,958 full-shift checks, 0 failures; 1,039 seeds have an
empty defect at `T` (464 of them at `L = 8`).  Per seed length `L` (accepted/tested):
`1: 0/14`, `2: 0/42`, `3: 0/98`, `4: 2/210`, `5: 11/434`, `6: 24/882`,
`7: 51/1,778`, `8: 106/3,570`.  Single-cell seeds are all rejected.

This extends/refines the Round-9 1,680-seed scan (`L <= 6`, `span <= 40`,
6 species) by increasing `L` to 8 while tightening the span cap to 16 (chosen
so every catalogued species admits a complete exact reachable-state analysis
within the declared state cap).  Within these caps the scan yields **12**
species deduplicated by `(q, d)` and the cyclic phase rotation of the per-phase
normalised defect supports; the accepted-seed occurrences sum to 194.

## 4. Species catalogue

Canonical representative: shape offsets are normalised by subtracting the
smallest occupied cell (shift dedup); the `q`-phase cycle is rotated to the
lexicographically smallest rotation (phase dedup; `canonical_phase_shift_rotations`
records the rotation relative to the discovery `t0`).  Reflection is **not**
used for dedup: exact tables show left/right reflection sends Rule 110 to
Rule 124 (`f_110(h,c,l) = f_124(l,c,h)`), and the catalogue contains no
reflected partner (`reflection.partner_id = null`, 0 matches).  Species ids are
assigned by `(min_window_width_periodic, min_window_width_balanced, q, d,
sum defect size, shape cycle)`.

### 4.1 Exact periodic-schedule width theorem

Over all integer periodic schedules of period `q` with drift `d`, the phase
offsets `c_r` are independent integers with `c_0 = 0` (the increments are then
fixed by `c` and `d`).  A window of width `w` can contain every phase support
iff each single-phase support span is `<= w`; aligning each phase's support
inside a common interval attains `w = max_r span_r`.  Hence:

> **Theorem (exact minimal periodic moving-window width).**
> `min_width_periodic = max_{r=0..q-1} (max D_{t+r} - min D_{t+r} + 1)`.
> Proof: lower bound from any single phase; achievability by choosing
> `c_r = min D_r - a_0` (or any value in the non-empty per-phase interval) with
> `a_0` in the phase-0 feasible interval.  Bounded exact finite check recorded
> in `species.periodic_width_theorem` and the leakage table.

The **balanced linear** convention (increments in `{floor(d/q), ceil(d/q)}`)
is more restrictive and is the frame used for the boundary interface.  The two
widths agree for all `q=3` species (7, 12, 16) and differ for the `q=7, d=0`
stationary species (periodic exact 14, balanced static 15).  This refines the
Round-9 q=7 balanced-schedule width 15 (there an upper bound) to an exact
periodic minimum of 14.

### 4.2 Catalogue table (12 species)

`w_p` = exact periodic-schedule width, `w_b` = balanced linear width; sizes and
spans are in canonical phase order.  `rot` is the canonical phase rotation
relative to the discovery `t0`.

| id | q | d | lab v | w_p | w_b | sizes by phase | spans by phase | discovery seed (L, offset, word, t0) | rot | occurrences |
|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| S01 | 3 | 2 | `2/3` | 7 | 7 | `[5,3,3]` | `[7,4,5]` | `(4,12,0111,0)` | 2 | 42 |
| S02 | 3 | 2 | `2/3` | 12 | 12 | `[9,3,5]` | `[12,8,10]` | `(8,12,01110101,1)` | 1 | 2 |
| S03 | 3 | 2 | `2/3` | 12 | 12 | `[7,5,5]` | `[12,8,10]` | `(5,6,01110,2)` | 2 | 19 |
| S04 | 3 | 2 | `2/3` | 12 | 12 | `[7,5,7]` | `[12,10,10]` | `(8,12,01011101,1)` | 1 | 1 |
| S05 | 3 | 2 | `2/3` | 12 | 12 | `[9,5,5]` | `[12,8,10]` | `(5,6,01000,2)` | 2 | 18 |
| S06 | 3 | 2 | `2/3` | 12 | 12 | `[7,5,7]` | `[12,8,10]` | `(7,6,0100000,2)` | 2 | 6 |
| S07 | 3 | 2 | `2/3` | 12 | 12 | `[7,5,7]` | `[12,8,10]` | `(7,6,0001000,2)` | 2 | 5 |
| S08 | 7 | 0 | `0` | 14 | 15 | `[7,5,6,10,6,8,8]` | `[8,9,11,12,11,13,14]` | `(6,8,101000,2)` | 0 | 20 |
| S09 | 7 | 0 | `0` | 14 | 15 | `[12,4,6,9,6,8,7]` | `[12,11,13,14,12,11,13]` | `(4,11,0101,12)` | 6 | 72 |
| S10 | 3 | 2 | `2/3` | 16 | 16 | `[9,5,9]` | `[16,13,15]` | `(6,0,100101,11)` | 1 | 7 |
| S11 | 3 | 2 | `2/3` | 16 | 16 | `[9,9,7]` | `[16,13,15]` | `(8,3,01100110,3)` | 2 | 1 |
| S12 | 3 | 2 | `2/3` | 16 | 16 | `[9,9,9]` | `[16,13,15]` | `(8,3,01101110,5)` | 0 | 1 |

All 12 species satisfy the phase-lock congruence `d - 10q = 0 (mod 14)`
(raw `d - 10q = -28` for q=3 species, `0` for q=7 species); ether-frame
residue is 0 and lifted ether-frame velocity is 0 for every species.  The
minimal species S01 is a canonical phase rotation (rot = 2) of the discovery
record at `t0 = 0`: its canonical shape cycle is
`([0,1,2,4,6],[0,2,3],[0,1,4])`, the same cyclic shape family as the Round-9
`([0,2,3],[0,1,4],[0,1,2,4,6])`.  Its witness ring row hash
`0dc4fee9133e74548e8a2123325bb72891d52618f8e7140257e562d4f14d83d6` and
61-row spacetime hash
`710dd9d8aaef8d9584b371e025de521208669ab41a94cb6c1ecae1bd8b21d3b8`
**exactly match** the Round-9 values, independently reproducing the witness.

Hashes are SHA-256 over these exact ASCII serialisations (implemented in
`species.py::species_hash_serialisations`, recomputable from `results.json`):
- `canonical_shape_cycle_sha256`: `"|".join(",".join(str(o) for o in shape) for shape in canonical_shape_cycle)` (phases joined by `|`, offsets by `,`);
- `window_word_cycle_sha256`: `"|".join(cell-order w-bit window word per phase)`;
- `defect_support_in_window_cycle_sha256`: `"|".join(",".join(str(relative offset in window)) per phase)`;
- `natural_boundary_cycle_sha256`: `"|".join(str(u) for u in natural input ints in phase order)`;
- `spacetime_sha256`: `"\n".join(rows t=0..60 as cell-order bitstrings of length 1120)`;
- `initial_ring_row_sha256`: cell-order bitstring of row `t=0`.

### 4.3 Exact alternative-frame and block-pair data

- **Valid `(q, d)` grid** per species (`q = 1..9`, `|d| <= 12`, horizon 60,
  ring 1120, exact per-species whole-ring translation checks): all ten `q=3`
  species have exactly `(3,2), (6,4), (9,6)` and no others; S08/S09 have
  exactly `(7,0)`.  (S01 grid checks = 387, matching Round-9.)
- **Frame widths (S01, canonical phase start, supports `t = 0..T` inclusive,
  balanced schedules per velocity; exact integers):**

  | v | T=3 | T=6 | T=9 | T=12 |
  |---|---:|---:|---:|---:|
  | -1 | 12 | 17 | 22 | 27 |
  | -2/3 | 11 | 15 | 19 | 23 |
  | -1/2 | 10 | 14 | 17 | 21 |
  | -1/3 | 10 | 13 | 16 | 19 |
  | 0 (lab) | 9 | 11 | 13 | 15 |
  | 1/3 | 8 | 9 | 10 | 11 |
  | 1/2 | 7 | 8 | 8 | 9 |
  | **2/3 (own)** | **7** | **7** | **7** | **7** |
  | 1 | 8 | 9 | 10 | 11 |

  Only the own rest frame keeps a constant width; the lab frame grows.  (The
  absolute lab row differs by one cell from Round-9's 8,10,12,14 because our
  table starts at the canonical phase rotation `t_can=2` and includes both
  endpoints `t=0..T`; the qualitative constant/growing separation is the same.)
  The ether phase velocities `10` and signed `-4` satisfy `|v| > 1` and are
  **not admissible causal moving boundaries** (`|d| <= q` fails) — refuted as
  causal block frames, though they remain valid coordinate/shift descriptions.
- **Narrow-window leakage (S01, optimistic per-phase aligned periodic tube,
  minimum exterior defect cells):** width `1..8` gives
  `[8,5,4,3,1,1,0,0]`; positive for every width `< 7` and zero at `w_p = 7`.
  The block-time-only minimum width is 4 (min phase span), which leaks defect
  cells at intermediate phases.  This holds for all 12 species
  (`positive_below_periodic_min`, `zero_at_periodic_min` both true).
- **Wider-window growth scan (S01, same frame, exact reachable/quotient):**
  width `7,8,9,10` gives reachable states `336, 639, 1215, 2304`;
  window-readout quotient `336,639,1215,2304`;
  edge-readout quotient `295,542,994,1824`.  Wider windows strictly increase
  both state counts and residual memory; `w = 7` is the economical closed tube.

## 5. Exact causal interfaces, Moore quotients and cybernetic summaries

For every species we build the exact per-step phase-augmented moving-window
transducer on the balanced linear schedule:
`state = (phase r, window word x in {0,1}^w)`, total state space `q * 2^w`;
input alphabet size `2^(n_L+n_R) = 4` (2 bits per lab step for all catalogued
species); transitions by exact one-step interior update; exact reachability
from the `q` object phase states under all 4 input symbols; exact Moore
partition refinement over all reachable states for two declared readouts.
All reachable sets are complete (below the declared cap 250,000; maximum total
state space is S08/S09 `7 * 2^15 = 229,376`).  The natural-transition closure
`delta(x_r, u_r) = x_{r+1}` holds for all 44 phase checks (0 failures).

| id | q | d | w | total states | reachable | Q window | bits (res) | Q edges | bits (res) | sensor channel counts (bit0,bit1) | natural block fixed / cycles | object basin | first-step recover u |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| S01 | 3 | 2 | 7 | 384 | 336 | 336 | 9 (2) | 295 | 9 (7) | 11, 10 | 9 / 9 | 2 | `{1,3}` (2) |
| S02 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 2, 9 | 29 / 29 | 5 | 2 |
| S03 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 2, 10 | 29 / 29 | 4 | 2 |
| S04 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 1, 10 | 29 / 29 | 8 | 2 |
| S05 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 2, 9 | 29 / 29 | 6 | 2 |
| S06 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 2, 9 | 29 / 29 | 2 | 2 |
| S07 | 3 | 2 | 12 | 12,288 | 8,196 | 8,196 | 14 (2) | 6,056 | 13 (11) | 2, 9 | 29 / 29 | 16 | 2 |
| S08 | 7 | 0 | 15 | 229,376 | 123,851 | 17,693 | 15 (0) | 13,284 | 14 (12) | 0, 21 | 19 / 27 | 33 | 2 |
| S09 | 7 | 0 | 15 | 229,376 | 123,851 | 17,693 | 15 (0) | 13,284 | 14 (12) | 12, 13 | 19 / 27 | 152 | 1 |
| S10 | 3 | 2 | 16 | 196,608 | 99,917 | 99,917 | 17 (1) | 63,688 | 16 (14) | 9, 9 | 85 / 85 | 37 | 2 |
| S11 | 3 | 2 | 16 | 196,608 | 99,917 | 99,917 | 17 (1) | 63,688 | 16 (14) | 9, 9 | 85 / 85 | 9 | 2 |
| S12 | 3 | 2 | 16 | 196,608 | 99,917 | 99,917 | 17 (1) | 63,688 | 16 (14) | 9, 9 | 85 / 85 | 327 | 2 |

Notes on the table:

- Reachable sets and quotients depend only on the declared frame/window and
  readout: S02–S07 share one reachable graph (8,196 states), S08/S09 share
  one (123,851), and S10–S12 share one (99,917).  Residual bits are
  `ceil(log2 Q) - output_bits`; the full window readout leaves residual clock
  bits for the moving `q=3` frames (2 or 1) and 0 for the static `q=7` frame
  where the phase clock is not observable, while the 2-bit edge readout leaves
  large hidden-state residuals (7–14 bits).
- **Sensors** (declared procedure): from the phase-0 object state, replace the
  first-step input word by every one of the 4 words and count distinct future
  `(lag, output_bit)` edge channels changed over `3q` lab steps.  S08 has left
  input bit 0 with zero influence over 21 steps (right bit 21 channels); all
  other species have both input bits influencing future edge outputs.  No
  lag-0 output depends on input (outputs are state readouts).
- **Actuators** (declared procedure): over all reachable states, both edge
  output bits are state-controlled (all four edge words realized) for every
  species.  Single window-bit flips of the object state change
  `0,6,5,3,4,1,10` `(lag, bit)` channels for S01 bits `0..6`.
- **Memory:** reported as quotient state counts and residual bits above; the
  object's natural orbit is 1 block state (0 residual bits at block times).
- **Environment** (declared procedure): under the natural input cycle, the
  phase-0 reachable-window natural block map has `9,29,85` fixed points for
  the moving/wide frames and `19` fixed points with `27` cycles for S08/S09;
  the object window is a natural fixed point for all 12 species with basin
  sizes recorded above.  No constant 2-bit input word preserves the object
  orbit (`constant_inputs_preserving_object_orbit = []` for all species), and
  first-step boundary perturbations recover the object in only `1` or `2` of
  the 4 input words within 3 blocks.  The object relies on its natural ether
  boundary stream; it is not self-correcting against arbitrary boundary
  streams.  These are exact finite-interface facts, not agency claims.

### 5.1 Block-step reference for the minimal species (independent Round-9 check)

Using S01's own `q=3, d=2, w=7` frame and layers output (`input 6 bits,
output 6 bits, 128 states, 64 input symbols, 8192 entries`):

- all-state Moore quotient `Q = 128`, 2 refinement iterations, 128 singletons,
  fingerprint `b8c60e20e3cd72bad66473744770663990436e97ab48073f10b55f834bed1186`
  — **exactly matches** the Round-9 full-state quotient fingerprint;
- reachable from `x*` under all inputs: `112` states, quotient `112`;
- functional input bit influence `[False, True, True, True, True, True]`
  (leftmost/trailing block input bit inert; functional interface 5 bits) —
  matches Round-9;
- natural orbit quotient `1` state; 9 fixed points under the natural block
  input; object block state is fixed under it.

Because our canonical phase rotation for S01 is `rot = 2`, our frame
representative has `x* = 59` (`1101110`) and natural block input `15` rather
than Round-9's phase-0 `x* = 119` (`1110111`) and `u* = 36`; consequently the
fixed-point list and basin (`2` here vs `1` there) depend on the phase/frame
representative and are not claimed equal.  The quotient counts, refinement
iterations, fingerprint and functional-input result are frame-representative
invariants and match independently.

## 6. Adversarial alternatives and negative controls

- **Rule-30 control** (`all-zero` fixed background `p=1,s=0`, same scan caps
  `L<=8, T=50, span<=16, q<=24, ring 80`): 502 seeds tested, **0 accepted**,
  0 species, 0 full-shift failures.
- **Non-selected pure-shift backgrounds** (same scan caps; ring `p*80`):
  - `0111` (p=4): 2,008 tested, **738 accepted**, **6 species** — not an
    empty control.  The period-4 background also supports rigid moving defects
    within the caps (its own q=3,d=2 family, different shapes/widths).  Glider
    richness is background-dependent; we preserve this positive result rather
    than treating the control as null.
  - `00101111` (p=8): 4,016 tested, 0 accepted, 0 species.
  - `001111011` (p=9): 4,518 tested, 0 accepted, 0 species.
- **Random ring rows:** 32 deterministic LCG rows on the 1120 ether ring
  (horizon 60): all 32 have a non-empty defect at `t=0`, **0/32** have defect
  span `<= 16` at `t=0`, and **0/32** admit any valid block pair
  `q<=9, |d|<=12` (7,200 exact pair checks).
- **Fixed-point window control:** among 32 deterministic LCG 7-bit windows,
  3/32 are fixed points under the S01 natural block input (`trial indices
  [3,12,25]`) — fixedness alone does not identify the glider (9 window states
  are fixed).
- **Reflection control:** exact table check confirms left/right reflection
  sends Rule 110 to Rule 124 (not symmetric); reflecting any catalogued
  species' canonical shape cycle yields no matching species (0 partners, no
  self-reflections).  Reflection is therefore not a Rule-110 symmetry and is
  not used for dedup.
- **Ether-phase robustness:** rotating the witness ring row by every one of
  the 14 shifts preserves the canonical shape cycle and the `(q,d)` rigidity
  relation for all 12 species: 336 checks, 0 failures.
- **Negative/adversarial conclusions preserved:** ether frame velocities 10
  and -4 are inadmissible causal boundaries (refuted); the 6-bit block input
  of S01 is not fully functionally used (refuted: bit 0 inert); the balanced
  static width 15 for q=7 species is not the minimal moving-window width
  (refuted: exact periodic minimum 14).

## 7. Claims ledger summary

Full 9-column rows are in `claims.tsv` (`owner = round11-rule110-catalog`,
`round = 11`).  Status summary:

| id | claim | status |
|---|---|---|
| 01 | Rule-derived census + bounded observation ensemble selects `00010011011111` (p=14, s=10, L=7); exact verification | independently reproduced |
| 02 | Seed scan L<=8/span<=16/T=50/q<=24: 7028 tested, 194 accepted, 12 rigid species, 0 full-translation failures; extends Round-9 | proved |
| 03 | Exact minimal periodic moving-window width = max phase defect span; periodic widths are 7 (S01), 12 (S02–S07), 14 (S08–S09), 16 (S10–S12); balanced widths are 7,12,15,16; refines Round-9 q=7 balanced width 15 to exact periodic 14 | proved |
| 04 | Balanced linear widths and schedules; own-frame width constant vs lab growth; balanced vs periodic distinction | proved |
| 05 | Canonical shift/phase dedup, lab/ether-frame velocities, exact hashes; S01 witness hashes match Round-9 | proved |
| 06 | Exact per-step causal interface: 2 input bits/step for increments in {-1,0,1}; natural transition closure; complete reachable sets within cap | proved |
| 07 | Exact Moore quotients for all 12 species (window/edge readouts); block-step S01 reference matches Round-9 quotient structure | proved |
| 08 | Exact sensors/actuators/memory/environment finite summaries for all 12 species | proved |
| 09 | Valid block-pair grids, S01 frame table, narrow-window leakage, wider-window growth; ether frame velocities inadmissible | proved |
| 10 | Negative controls: Rule 30 0/502; random rows 0/32; p=8,p=9 controls 0; p=4 control positive (738/2008, 6 species); fixed windows 3/32; reflection 124 | proved |
| 11 | Ether-phase robustness: 336 checks, 0 failures | proved |
| 12 | Reflection is a symmetry of Rule 110 / catalogue has reflection partners | refuted |
| 13 | Ether phase velocities 10 or -4 are admissible causal moving boundaries | refuted |
| 14 | The declared 6-bit block input interface of S01 is fully functionally used | refuted |
| 15 | Bounded catalogue is a complete Cook A–H classification / asymptotic glider classification | conjectural |

## 8. Limitations and open risks

- **Bounded caps only.**  Ether census `p <= 16`; seed scan `L <= 8`, `T = 50`,
  `span <= 16`, `q <= 24`, ring 1120; interfaces for species with exact
  periodic width `<= 16` and complete reachable sets under cap 250,000;
  frame horizons `<= 12`; block-pair grid `q <= 9`, `|d| <= 12`.  No asymptotic
  classification, no claim that all Rule-110 gliders are enumerated.
- **Species are rigid localized defects, not necessarily elementary.**  A
  rigid bound composite moving with the same `(q,d)` would be accepted as one
  species; decomposition into elementary gliders requires collision tests
  outside this lane.  Species names are internal ids S01–S12; no Cook A–H
  labels are asserted (any name mapping would need a source-audited mapping).
- **Window-width freedom.**  Our exact "periodic schedule" minimum allows
  per-phase integer offsets with arbitrary increments (a wiggling tube with
  average drift `d/q`), matching the established Round-9 convention; the
  balanced linear convention (increments `{floor(d/q), ceil(d/q)}`) is
  separately reported and is what the per-step boundary interface uses.  The
  q=7 difference (14 vs 15) is a genuine convention distinction, not an error.
- **Readout dependence.**  Quotient state counts and residuals depend on the
  declared readout (`window_word` vs `edge_ports`) and on the declared frame
  schedule; cost coordinates are reported separately and no single scalar is
  called complexity.
- **Block-step q=7 alphabet cap.**  For the two q=7 species the block-step
  input alphabet has `2^14 = 16,384` symbols; the block-step full quotient is
  not computed under the declared caps.  The exact per-step (2 input bits)
  quotient is computed for every species, and the block-step reference is
  computed for the minimal S01 species.
- **Phase/frame representative.**  Canonical phase rotation changes the
  representative window state and natural input word (S01 `x*=59, u*=15` vs
  Round-9 `x*=119, u*=36`), so fixed-point landscapes are representative-
  dependent; only structural quotient values are cross-lane compared.
- **Background selection is bounded.**  The observation ensemble (ring 504,
  horizon 300, 20 LCG trials) is a declared deterministic sample, not a
  uniform-basin theorem.  The non-selected `0111` background also supports
  rigid defects within caps, so background identifiability is not claimed from
  glider presence alone.

## 9. Next step

Feed the species ids, canonical shape/window cycles, natural input cycles,
valid `(q,d)` grids and per-step boundary transition descriptions into the
collision-catalogue lane (A4); use the S01 frame table and leakage/window
results to choose a shared collision window width (at least `7` for S01, and
separate declared widths for the wider species), and add explicit tests that
the per-step interface and species table are reproduced under the collision
lane's own conventions.  For longer-horizon work, the next bounded check is to
extend `span_max` beyond 16 only with a corresponding interface cap/strategy;
this lane claims no species outside the declared `span <= 16` scan cap.
