# Round-11 lane A2 — `object-discovery-general` (general constructive object discovery)

Status labels: **proved** = exact finite arithmetic plus an explicit exhaustive check
or structural argument inside the declared caps; **conjectural** only where stated.
All searches and certificates use exact integer/Boolean/rational arithmetic and
SHA-256 over exact serializations; no floating point, SVD or tolerance appears.

## 1. Conventions and declared caps

- Rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; cell `0` is bit `0`
  of an integer (leftmost); synchronous radius-one ring update; `shift_s(w)[i] =
  w[(i-s) mod p]` (pattern moves right by `s > 0`); open shrinking row
  `shrink_row(ext, R, q)` evaluates the exact causal cone without wrapping.
- Witness background cycles are stored as minimal-spatial-period temporal cycles
  `B_t = seq[t mod L]` (`sequence_words` in cell order). A pure-shift background
  (`F(w) = shift_s(w)`) additionally records `s_raw in 0..p-1` and
  `s_signed in (-p/2,p/2]`. For a species with period `q` and displacement `d`
  the lab velocity is `d/q`; the ether-frame residue is `(d - s q) mod p`, with
  raw and signed variants reported (both give the same residue mod `p`).
- Defect support relative to a background trajectory: `D_t = {i : X_t[i] !=
  B_t[i]}` (bit XOR on the ring); a moving window has `W_t = [a_0 +
  floor(d*t/q), a_0 + floor(d*t/q) + w - 1]` on the ring.
- Boundary model: periodic ring of width `N` = smallest multiple of the
  background period `p` at least `target_ring_width = 168`. Every bounded search
  is declared only for `p <= 14`, temporal period `L <= 10`, ring `N <= 504`,
  seed block length `<= 4`, horizon `T = 30`, defect span `<= 24`, defect period
  `q <= 4`, onset `t0 <= 2`, and minimal `>= 12` rigidity checks. No asymptotic
  claim is made.
- Observation ensemble: `N_obs = 168`, horizon `240`, late window `[200, 240]`,
  10 deterministic LCG trials (`seed=20240917`, stride `7919`), exact cell
  agreement optimised over all declared spatial/temporal phases.
- Exact causal boundary transducer: state = current `w`-bit window word; at a
  block of `q` lab steps the external input is the old-row cells in the
  backward cone of `W_{t+q}` outside `W_t`, i.e. offsets `d-q..-1` (`q-d` bits)
  and `w..d+w+q-1` (`q+d` bits), `2q` input bits total; transition = `q` exact
  shrinking steps; output = current window word (`w` readout ports). This is a
  deterministic Mealy machine with state-only (Moore) readout; minimization and
  extraction use the exact Round-9 definitions in
  `experiments/round9_object_theory/transducers.py` (eventual partition,
  quotient, `cost_profile`, `sensor_channels`, `actuator_channels`,
  `memory_report`, `persistent_report`, `environment_dependency_report`).
- Cost coordinates are reported separately (never collapsed): `q`, `state_bits`,
  input/output/interface bits per block, transition entries, program bits under
  the declared dense-table encoding, and clock/interface declarations.

## 2. Background census and observation selection

`enumerate_background_cycles` performs an exact functional-graph cycle census on
every ring `p = 1..14` (32,766 states enumerated per rule; zero cycle failures for
all rules) and canonicalises cycles up to common spatial shift and temporal
rotation. `fit_background_from_observations` scores every candidate whose
minimal period divides `N_obs = 168` over all `phi in 0..L-1` and `sigma in
0..p-1` (exact integer cell counts). Selected backgrounds:

| rule | selected cycle | p | L | pure shift `s_raw` / `s_signed` | exact agreement | dominance margin (cells) |
|---|---|---|---|---|---|---|
| 110 | `00010011011111` ether orbit | 14 | 7 | 10 / -4 | 43606/67200 = 21803/33600 | 5964 |
| 54 | `0001 -> 1011 -> 0100 -> 1110` | 4 | 4 | not pure shift | 38927/67200 = 5561/9600 | 368 |
| 184 | `01 -> 10` | 2 | 2 | 1 / 1 | 49680/67200 = 207/280 | 3220 |
| 106 | `00010101 -> ... -> 10001010` | 8 | 8 | 7 / -1 | 36015/67200 = 343/640 | 32 |
| 30 | `0000001,1000011,0100110,1111101` | 7 | 4 | not pure shift | 34613/67200 | 182 |
| 45 | `001` | 3 | 1 | 0 / 0 | 34493/67200 | 0 |
| 22 | `0` | 1 | 1 | 0 / 0 | 43415/67200 | 5634 |
| 90 | `0000011,1000111,1101100,1101111,0101000,1000100,0101011` | 7 | 7 | not pure shift | 34720/67200 = 31/60 | 248 |

Rule 110 recovers the Round-9 ether `00010011011111` (`s = 10 = -4 mod 14`,
temporal period 7) and Rule 54 recovers the `0001` temporal-cycle ether. The
margins for Rules 54, 106 and 45 are small (weak dominance in random-ring
observations); these are exact finite agreement counts, not a claim that the
declared ensemble uniquely identifies a background asymptotically.

## 3. Localized object discovery and rejection counts

`discover_objects` enumerates every bounded block perturbation `1 <= L <= 4` of
each relative background phase on the declared ring (`N = 168`), records exact
defect supports `D_t = X_t XOR B_t`, and accepts a seed only if:
1. `D_t` is non-empty and has span `<= 24` with no cell at ring boundary for all
   times after the declared onset `t0 <= 2`;
2. for some minimal `q <= 4` and `|d| <= q` (causal light cone),
   `D_{t+q} = shift_d(D_t)` for every `t in [t0, T-q]` (exact bit equality);
3. **localization certificate**: all defect cells lie inside the comoving
   balanced window at every `t in [t0, T]` (exterior cells = 0).
No shape, velocity, period, anchor or background word is hardcoded.

| rule | seeds tested | accepted | rejected | species | rejection reasons (exact seed counts) |
|---|---|---|---|---|---|
| 110 | 364 | 1 | 363 | 1 | empty/annihilated 84; localization span/boundary 110; no rigid translation 169 |
| 54 | 104 | 20 | 84 | 5 | localization 57; empty 25; no rigid translation 2 |
| 184 | 52 | 34 | 18 | 6 | localization 10; empty 8 |
| 106 | 208 | 74 | 134 | 12 | localization 134 |
| 30 | 182 | 0 | 182 | 0 | localization 182 |
| 45 | 78 | 0 | 78 | 0 | no rigid translation 70; localization 8 |
| 22 | 26 | 0 | 26 | 0 | localization 26 |
| 90 | 182 | 0 | 182 | 0 | localization 182 |

Aggregate exact certificate checks: 3846 accepted-translation checks and 3995
localization checks in discovery (0 failures). Raw species lists, occurrences
and first hits are in `data/results.json` (`object_discovery.species`).

## 4. Exact object certificates

All four certificates use `T = 30`, ring `N = 168`, exact initial row hash,
exact spacetime/window/defect/boundary hashes, and exact defect-translation
checks over the full horizon (0 failures).

### Rule 110
- Background: `00010011011111` ether orbit (`p=14, L=7, s_raw=10, s_signed=-4`).
- Seed: block length 4 at offset 12 relative to centre 84 (absolute position 96),
  seed word `0111` (`bits=14`); discovery onset `t0 = 0`.
- Species: `q=3`, `d=2`, lab velocity `2/3`; window width `w=7`, schedule
  `a_t = 93 + floor(2t/3)`, offsets `[0,0,1]`, increments `[0,1,1]`; window cycle
  `1110111, 1011101, 1101110` (minimal period 3); defect supports
  `[0,1,2,4,6]`, `[0,2,3]`, `[0,1,4]` (sizes `[5,3,3]`).
- Exact minimum window width is 7 (exhaustive offset scan `c1,c2 in [-16,16]`,
  witness offsets `[0,-3,-2]`, increments `[-3,1,4]`); widths `1..6` leak
  `103,93,73,52,42,31` defect cells under canonical alignment.
- Ether-frame residue `(d - s q) mod 14 = (2 - 30) mod 14 = 0`, phase locked;
  signed representative gives `2 - (-4)*3 = 14`, residue 0 (raw and signed
  velocities `-28/3` and `14/3` are aliases of the same mod-14 phase lock).
- Full-state and defect-relative translation grids both find valid pairs
  `(3,2), (6,4)` within `q <= 8, |d| <= 8`; `(3,2)` is minimal.
- Boundary transducer: input offsets `[-1, 7,8,9,10,11]` (6 bits: 1 trailing,
  5 leading), output 7 window bits; reachable states `112` of `128`, minimal
  states `112` (state bits 7, 2 refinement rounds, 7168 transition entries,
  50960 program bits), quotient congruence 7168 checks / 0 failures. Natural
  block input is constant `36` (`100100` LSB-first); observed mode class `103`.
  Sensors: `ext_-1` is **not** a sensor (matches Round-9 inert trailing port);
  `ext_7..ext_11` are sensors. All 7 window output ports are state-controlled
  actuators. Memory: 112 immediate-I/O classes = 112 eventual classes (no memory
  beyond immediate I/O under the full-window readout). Environment: background
  input preserves the mode; single essential ports `ext_7..ext_10`; minimum
  disrupting boundary Hamming distance 1.

### Rule 54
- Background: `0001,1011,0100,1110` (`p=4, L=4`); this is a temporal-cycle
  background, not a pure spatial shift.
- Seed: block length 2 at offset 1 (absolute position 85), word `11`, `t0=0`.
- Species: `q=1`, `d=1`, lab velocity `1`; window `w=2`, `a_t = 85 + t`; window
  cycle `11, 00` (minimal period 2); defect supports `[0,1]`; exact minimum width
  2. Ether-frame residue is **not defined** (`applicable: false`, because
  `F(w) != shift_s(w)` for any constant `s`); `defect_displacement_mod_p = 1`.
- Full-state translation grid finds minimal `(2,2)` (background phase repeats up
  to shift every 2 steps), then multiples; defect grid is `(q,q)` for `q<=8`.
- Transducer: input offsets `[2,3]` (2 leading bits), output 2 bits; reachable
  and minimal states `4` (2 bits, 16 entries, 40 program bits); natural block
  input constant `1` (`10`), observed mode classes `[0,3]`; sensors both inputs;
  both output bits state-controlled; environment preserves mode, both ports
  singly essential, min disrupting Hamming distance 1; memory 4 = 4 (no excess).
- Exact hashes: spacetime `0928867f...`, window cycle `be9c1136...`, defect
  `5d9ddad8...`, minimal machine `732deef6...` (full values in results.json).

### Rule 184
- Background: pure-shift `01 -> 10` (`p=2, L=2, s_raw=s_signed=1`).
- Seed: block length 1 at offset 1 (absolute position 85), word `0` (a hole in
  the `01` ether), `t0=0`.
- Selected species: `q=1`, `d=1`, lab velocity `1`; window `w=1`, `a_t=85+t`,
  window cycle `0` (period 1); ether residue `d - s q = 0`, phase locked; ether
  velocity 0 (the hole is stationary in the ether frame). Full-state/defect grid
  finds `(q,q)` for `q<=8`, minimal `(1,1)`.
- Alternatives in the same species list: the `d=-1` hole/car partner has window
  cycle `1`; both are exact localized species, distinguished by their comoving
  window word. Multi-cell supports (`[0,2]`, `[0,1,2]`) also appear.
- Transducer: input offsets `[1,2]`, output 1 bit; states `2` (1 bit, 8 entries,
  10 program bits); natural input constant `2` (`01`), mode class `[0]`; sensors
  both inputs, but only `ext_1` singly essential; min disrupting distance 1;
  memory 2 = 2 (no excess).

### Rule 106 (additional nonlinear rule; algebraic degree 2)
- Background: pure-shift `p=8, L=8, s_raw=7, s_signed=-1` (single `1` every 8
  cells moving left by one cell per step; selected by the same observation fit).
- Seed: block length 1 at offset 3 (absolute position 83), word `0`, `t0=0`.
- Selected species: `q=1`, `d=-1`, lab velocity `-1`; window `w=1`, `a_t=83-t`,
  window cycle `0`; ether residue `d - s q = 0` with signed `s_signed=-1`
  (raw `s_raw=7` gives `-8`, both residue 0 mod 8), phase locked; signed ether
  velocity 0. Full-state/defect grid finds `(q,-q)` for `q<=8`, minimal `(1,-1)`.
- Transducer: input offsets `[-2,-1]` (two trailing bits), output 1 bit; states
  `2` (1 bit, 8 entries, 10 program bits); natural input constant `0`, mode class
  `[0]`; sensors both inputs; minimum disrupting boundary Hamming distance 2
  (no single-port disruption), so no single essential port; memory 2 = 2.
- This certificate demonstrates the pipeline also finds localized persistent
  excitations for a nonlinear rule outside the Round-9 Rule-110/54/184 trio.

Hashes for all four certificates are stored under `certificate.hashes` in
`data/results.json`; each value is SHA-256 over an exact ASCII serialization
(window stream, spacetime rows, defect supports, boundary stream, initial row,
minimal machine). The Rule-110 window cycle matches the Round-9 ether glider
cycle `1110111,1011101,1101110`.

## 5. Adversarial comparisons, frames and port bundling

- **Window widths.** For each rule, all widths `1..w+2` were scored with the
  same schedule and exact transducer minimization. Widths below the exact
  minimum leak defect cells (e.g. Rule 110 widths 1..6 leak 103..31 cells;
  Rule 54 width 1 leaks 31; Rule 184/106 width 1 is already minimal). Wider
  widths contain the defect but increase minimal states and transition entries
  (Rule 110: `w=7/8/9` -> 112/213/405 minimal states, 7168/13632/25920 entries;
  Rule 54: `w=2/3/4` -> 4/8/16 states, 16/32/64 entries; Rule 184 and 106:
  `w=1/2/3` -> 2/4/6 or 2/4/8 states). Thus raw state/table cost never selects
  the widest window; localization and the declared readout determine the choice.
- **Anchors / port bundling.** At fixed width, shifts of the initial window
  anchor by non-zero offsets leak defect cells except the aligned anchor for
  q=1 minimal windows; in the Rule-110 q=3 tube the only anchor with exterior
  defect cells 0 in the declared `{-2..2}` window is the aligned anchor, and
  alternative anchor shifts that keep containment (reported where found) have
  equal minimal states/entries (`port_bundling_class = same_cost`). Anchor and
  window-start shifts alone are pure coordinate/port re-bundling, not new
  physics; input/output port names are declared coordinates.
- **Speeds at the object period.** For every `d' in [-q, q]` with the same `q`,
  all `T-q+1` exact one-period comparisons were checked; only the discovered
  `d` is valid (`d=2` for Rule 110; `d=1` for Rule 54/184; `d=-1` for Rule 106),
  all other displacements have non-zero exact mismatches.
- **Frames.** Required window width to contain the whole defect under the
  canonical balanced frame schedule:

| rule (object velocity) | v=-1 | v=-1/2 | v=0 | v=1/2 | v=1 | object v (T=15,30) |
|---|---|---|---|---|---|---|
| 110 (2/3) | 29,54 | 23,40 | 16,26 | 10,12 | 12,17 | 7,7 |
| 54 (1) | 32,62 | 25,47 | 17,32 | 10,17 | 2,2 | 2,2 |
| 184 (1) | 31,61 | 24,46 | 16,31 | 9,16 | 1,1 | 1,1 |
| 106 (-1) | 1,1 | 8,16 | 16,31 | 23,46 | 31,61 | 1,1 |

  The object's comoving frame keeps the required width constant (7, 2, 1, 1),
  while the static lab frame grows with horizon (e.g. Rule 110 16 -> 26,
  Rule 54 17 -> 32, Rule 184 16 -> 31); wrong causal frames grow linearly.
  The Rule-110 ether phase velocity `10 = -4 mod 14` has `|v|>1` and is not a
  causal moving boundary; this is recorded as an inadmissible frame request.
- **Output convention.** Switching the declared readout from the 7-bit window
  word to the 2-bit edge pair for Rule 110 reduces minimal states `112 -> 84`,
  transition entries `7168 -> 5376`, program bits `50960 -> 37800`. For Rule 54
  (w=2) and Rules 184/106 (w=1) full-word and edge readouts coincide. This is an
  explicit port/output-bundling sensitivity and is not a claim about intrinsic
  object identity.

## 6. Negative controls and the Rule-90 light-cone witness

- Rules 30, 45, 22 and 90 have zero accepted localized species inside the
  declared caps (`seeds_accepted = 0`, `species_count = 0`) with exact rejection
  counts in Section 3. These are **bounded negative** results, not nonexistence
  proofs. Rule 45's selected background fit has margin 0 and Rule 106's margin
  32 cells over 67,200; weak observation dominance is explicitly preserved.
- **Rigidity alone is insufficient.** On Rule 90 with the all-zero fixed
  background and a single-cell seed (`T=20`), `naive_rigid_window_scan` (periodic
  moving window word, no support-containment check) accepts 53 windows
  (`widths 1..4`, `velocities -1,0,1`, anchors around centre), including the
  light-cone edge windows `w=1, v=+1/-1` with window word cycle `1`; every one
  has positive exterior defect cells (`>=72`) and max defect span `41 > 24`.
  The localized pipeline rejects all 26 perturbations (0 accepted, 26
  localization-violation rejections). This reproduces the known Rule-90
  light-cone false-positive witness and shows why the localization/support-
  containment certificate is mandatory.

## 7. Identifiability and bundling limitations

- Object identity here is relative to a declared background trajectory, declared
  ring/horizon and declared window schedule; a different background phase,
  window alignment, output readout or frame changes the state/port coordinates
  (Section 5). The Rule-110 trailing input port is functionally inert, matching
  Round-9; output-convention changes alter minimal state counts. No claim of an
  intrinsic representation-free object identity is made in this lane.
- For Rule 54 the selected background is a temporal cycle, so no constant
  pure-shift `s` exists and the ether-frame velocity residue is recorded as not
  applicable. Pure-shift backgrounds exist in the Rule-54 census and are ranked
  in the fit scores, but the declared observation fit selects the temporal-cycle
  ether.
- The `q <= 4` discovery cap is declared both for exhaustive search and to keep
  the exact block interface at `<= 8` external bits feasible for full-state
  quotient construction. A wider exploratory scan is outside the committed
  caps and not claimed; bounded scans never prove asymptotic absence.

## 8. Exact finite scope, reproduction, next step

Exact arithmetic only (Python integers/booleans/rationals and SHA-256); no
floating point. Caps are machine-readable in `data/results.json` under
`scope.caps` and mirrored in `manifest.json`. Reproduce from repo root:

```
python3 -m experiments.round11_object_discovery.run_all
python3 -m pytest -q tests/test_round11_object_discovery.py
```

`data/results.json` contains the full census candidates, fit scores, all raw
species with occurrence lists and rejection counts, the four complete
certificates (including boundary transducers, sensor/actuator/memory/
environment reports, hashes and adversarial tables), and the Rule-90 naive
control. `manifest.json` records `results_sha256` and `source_sha256` over
`__init__.py`, `ca.py`, `discovery.py`, `boundary.py`, `run_all.py`, this
`notes.md`, `claims.tsv` and the test file.

**Open next step:** feed the discovered species/interface parameters into the
Rule-110 collision-catalogue, conservation-law and emergent-simulator lanes;
there, compare the declared moving-window cost with the exact causal-state
quotient and explicit simulation cost, and test alternative background phases
and window/output conventions across rules.
