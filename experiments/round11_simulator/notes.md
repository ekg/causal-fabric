# Round-11 lane B2 (`emergent-simulator`) — event-driven simulator and reproduction conditions

**Status labels used:** `proved` (exact arithmetic plus finite check or explicit
inductive argument under declared hypotheses), `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`.  Everything in this lane is
exact integer / boolean / rational arithmetic on finite rings plus SHA-256 over
deterministic serializations.  There is no floating point, no random sampling
and no wall-clock dependence.  Bounded certificates never imply asymptotic
claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_simulator.run_all
python3 -m pytest -q tests/test_round11_simulator.py
```

Owned artifacts:

- `experiments/round11_simulator/core.py` — own exact ECA rule/ring primitives,
  template masks, closed-form ballistic kinematics, period arithmetic, hashes.
- `experiments/round11_simulator/catalog.py` — reads merged Stage-A JSON as
  data (records SHA-256 hashes), compiles backgrounds, species catalogues and
  the reaction automaton from the merged `round11_collisions` tables; includes
  one bounded own alignment certificate for the Rule-54 emergent species whose
  alignment set is absent from the merged file.
- `experiments/round11_simulator/simulator.py` — event-driven simulator: only
  particle records `(species_id, phase, frame_pos)`; ballistic propagation,
  exact onset scheduling, reaction lookup, declarative failure handling.  It
  never steps a lattice row.
- `experiments/round11_simulator/direct_ca.py` — independent direct lattice CA
  used only by the trace checker and validation certificates.
- `experiments/round11_simulator/trace_checker.py` — exact full-row and
  particle-list trace checker plus cost accounting.
- `experiments/round11_simulator/validation.py` — exact reaction-table and
  one-step free-flow certificates.
- `experiments/round11_simulator/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round11_simulator/notes.md`, `claims.tsv`,
  `tests/test_round11_simulator.py`.

`run_all` takes about 2 s on the development machine and writes only files in
this lane.

## 1. Conventions and data read as data

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; `R in 0..255`.
- **Ring convention:** cell `i` is bit `i` of an integer, cell `0` leftmost;
  `x'[i] = f(x[i-1], x[i], x[i+1]) mod N`.
- **Shift convention:** `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right
  by `s > 0`).
- **Background:** `B_t = B_{t mod L}`; a pure-shift background obeys
  `F_R(B_0) = shift_s(B_0)` and `L = p/gcd(p,s)`.
- **Defect:** `D_t = X_t XOR B_t` on a ring `N` with `N` a multiple of `p`.
- **Frame coordinates:** for a pure-shift background (`s != None`) the simulator
  works in the epoch-0 aligned ether frame `E_t = a_lab(t) - s t` with fixed
  background `B_0` and time-independent frame update `G(y) = shift_{-s} F_R(y)`.
  For a general temporal cycle (Rule 54) it works in lab coordinates and tracks
  background phase `t mod L` in the scheduling predicate.  All frame
  conversions are exact integer arithmetic.

Merged Stage-A files read as data (hashes recorded in
`data/results.json["stage_a_sources"]` and the manifest):

- `experiments/round11_collisions/data/results.json` (primary collision tables,
  species signatures, alignment sets, emergent species);
- `experiments/round11_rule110_catalog/data/results.json`;
- `experiments/round11_object_discovery/data/results.json`;
- `experiments/round11_vacuum_discovery/data/results.json`.

No Stage-A code is imported.  Background reconciliation is recorded exactly:
the Rule-110 ether `00010011011111`, `p=14`, `s=10`, `L=7` from the collision
table matches the `round11_rule110_catalog` ether background and the
`round11_vacuum_discovery` recovered Rule-110 ether witness.

## 2. Reaction automaton compiled from the merged collision table

For each declared dataset (`rule110` primary; `rule54` and
`rule184_alternating` secondary) the compiler groups merged collision entries by
ordered approaching species pair `(left, right)` and records:

1. **Onset conditions.**  From each entry's time-0 alignment, anchors, onset
   time and background, the future onset state is computed exactly by frame
   kinematics: `(phase_l, residue_l mod p, phase_r, residue_r mod p, sep)` (and
   `t_onset mod L` for non-pure-shift backgrounds).  For Rule 110 every pair
   has a single unique onset condition; for Rule 54 each pair has two
   conditions correlated with `t mod 4`.
2. **Outgoing state.**  The merged table records for resolved entries the
   detection-time (`T`) defect cell count/span and centroid sum/count.  For an
   emergent outcome, the outgoing species phase at `T` and lab anchor are
   reconstructed exactly from the species shapes and centroid; candidates are
   filtered by membership in the species' valid alignment set.  For Rule 110
   (and Rule 54 after alignment filtering) exactly one candidate remains for
   every emergent entry.  The state is transported backwards to
   `t_react = t_onset + settle_lag` by exact frame kinematics and stored as
   `(species_id, phase_at_t_react, frame_offset)` relative to the incoming left
   anchor at onset.  All entries of a pair must agree on `(phase, offset)`;
   otherwise the pair is marked inconsistent and the simulator raises a
   declarative failure rather than guessing.  Annihilation stores no outgoing
   components.
3. **Unresolved outcomes.**  Pairs whose merged entries are `unresolved`
   (210 Rule-110 entries covering `(S05,S03)`, `(S06,S03)`, `(S07,S03)`,
   `(S08,S03)`, `(S08,S04)`) keep their onset conditions and are marked
   `unresolved`; the simulator raises `unresolved_collision` when such a pair
   reaches onset.

**Declared reaction settling lags** (lab steps): Rule 110 `80`, Rule 54 `1`,
Rule 184 alternating `0`.  They are upper bounds on the measured
`settle_time - onset_time`; Section 4 verifies every resolved entry exactly.

**Rule-54 emergent alignment certificate.**  The merged data omits the
alignment list of `R54-N01`; our own bounded exact check on the Rule-54
background cycle (ring `320`, horizon `32`) yields alignments
`{(1,1),(3,3)}`, which uniquely resolves the detection-time phase of every
Rule-54 emergent entry (`R54-N01` phase at `t_react` is `2`, offset `0`).  This
derived metadata is recorded in `results.json`.

Compiled counts: Rule 110: 14 ordered pairs (4 annihilation, 5 emergent,
5 unresolved; 7 table species + 3 emergent species); Rule 54: 3 ordered pairs
(1 annihilation, 2 emergent; 3 seed species + 1 emergent); Rule 184
alternating: 1 ordered pair (annihilation; 2 species).

## 3. Event-driven simulator

Initial state: declared particles `{"species_id", "phase", "lab_anchor"}` at
lab time `0`, each verified to be a valid `(phase, anchor mod p)` alignment on
`B_0`, with non-overlapping defect supports.

Between events every particle evolves ballistically by its exact integer step
schedule: phase `r -> r+1 mod q`, frame position `+ frame_steps[r]` (closed
form in `core.advance_species`).  For every ordered approaching pair
(`v_left > v_right` exact rational comparison) the simulator computes the exact
earliest time `t >= t_now` at which the pair reaches one of the compiled onset
conditions and the exact onset separation.  The search is over one state period
`P = lcm(period_l, period_r, L_eff)` (`L_eff=1` for pure-shift frames), solving
the integer separation equation `sep_now + m * delta_sep_per_P = sep_onset`
exactly.

At the earliest event `t_e` with reaction lag `lag`:

- no second collision may start before `t_e + lag` (otherwise
  `overlapping_collisions`);
- every third particle's template interval expanded by `lag` must remain
  disjoint from each incoming template interval expanded by `lag` (causal
  isolation over the settling window; otherwise `overlapping_collisions`);
- the incoming pair is removed and the compiled outgoing components are inserted
  at `t_react = t_e + lag` with frame position `left_onset_frame_pos + offset`
  and stored phase; all other particles are advanced ballistically to
  `t_react`;
- the interval `[t_e, t_react)` is recorded as a collision window in which the
  simulator makes **no** exact-row claim; all other times are covered by free
  ballistic segments.

The simulator outputs the event log (incoming/outgoing species, phases, frame
and lab anchors, onset/reaction times, source entry counts) and supports
`state_at(t)` / `particle_list_at(t)` for any time outside a collision window.
It does not step a lattice row; a test monkeypatches `core.step_ring` to raise
and still runs a complete simulation.

### Declarative failure codes

`uncatalogued_species`, `invalid_alignment`, `initial_overlap`,
`uncatalogued_collision`, `unresolved_collision`, `overlapping_collisions`,
`ring_wrap_aliasing`, `boundary_inconsistent`, `cap_exceeded`,
`horizon_inside_collision_window`, `time_inside_collision_window`.

No failure silently falls back to direct lattice simulation.

## 4. Exact validation certificates

### 4.1 Reaction-table certificate (`reaction_table_validation`)

For every merged entry (556 total = 544 Rule-110 + 10 Rule-54 + 2 Rule-184):

- the compiled scheduler reproduces the recorded `collision_onset_t` exactly:
  **556/556 onset matches, 0 failures**;
- pre-onset direct frame evolution equals the XOR of the free incoming
  templates: **23,215 pre-onset checks, 0 failures**;
- for every resolved entry (346 = 334 Rule-110 + 10 Rule-54 + 2 Rule-184),
  direct frame evolution from `t_react` through `T` equals the compiled outgoing
  free trajectory (annihilation: defect zero): **346/346 resolved verified,
  0 failures**;
- measured maximum `required_lag = max(0, match_from - onset)` equals the
  declared lag: Rule 110 `80`, Rule 54 `1`, Rule 184 `0`.

### 4.2 One-step free-flow certificate (`free_flow_validation`)

For every species, phase and valid alignment state, one exact local step maps
the defect template to the next ballistic template; the next state is again in
the valid alignment set at the next background phase.  Counts: Rule 110 **101
checks, 0 failures, 0 closure failures**; Rule 54 **24 checks, 0 failures,
0 closure failures** across all 4 background phases; Rule 184 **2 checks,
0 failures, 0 closure failures**.

Because the background has period `p` and the frame update is translation
equivariant, the one-step check proves by induction that free ballistic
propagation is exact for arbitrary horizons within the ring caps (no horizon
dependence).

## 5. Reproduction theorem (conditional, proved)

**Theorem (event-driven reproduction).**  Fix a compiled dataset and a declared
ring `N` with `N` a multiple of `p` and `N >= min_ring_size`.  Assume:

- **H1 (background and ring).**  The CA uses rule `R` on the declared background
  trajectory `B_t`; initial row is `B_0 XOR` XOR of the declared templates; the
  ring satisfies the declared caps (no template self-aliasing, no boundary
  mismatch).
- **H2 (catalogued species).**  Every initial particle and every particle
  emitted by a reaction belongs to the compiled species catalogue with its
  phase-alignment state certified by the one-step free-flow certificate.
- **H3 (table coverage).**  Every approaching pair is a pair with a resolved
  reaction-table entry (not unresolved, not inconsistent, not absent).
- **H4 (non-overlap).**  Collision windows are serialized (no second onset
  inside `[t_e, t_e + lag)`), no third particle's causal cone intersects the
  collision patch during a settling window, initial supports are disjoint, and
  post-reaction supports are disjoint.
- **H5 (caps and observation semantics).**  Horizon, event count, particle
  count and species widths respect the declared caps; observations occur only
  at integer times outside collision windows.
- **H6 (outgoing state certificate).**  For each resolved pair, the compiled
  outgoing state at `t_react` matches the isolated direct CA evolution through
  the reaction certificate of Section 4.1.

Then the simulator's predicted defect row agrees bit-for-bit with direct CA
evolution at every integer time in `[0, T]` outside collision windows, and at
declared sample times outside windows the predicted particle list has disjoint
templates whose XOR equals the actual defect, the particle window rows at
declared times match the direct row, and the predicted particle list is the
exact list up to declared ordering/phase.

**Proof (induction on event intervals).**

- *Base.*  At `t = 0`, H1 constructs `X_0` as background XOR the XOR of the
  initial templates; every initial support pair is disjoint by H4.
- *Free intervals.*  On a free interval `[t_cur, t_e)`, every particle moves
  ballistically in frame coordinates.  By H2 the one-step free-flow certificate
  holds for every particle phase/alignment state, and the frame update is
  translation-equivariant with background period `p`; induction over single
  steps gives `X_t = B_t XOR` XOR of the predicted templates as long as no
  interaction enters the local light cones.  By H3/H4 and the definition of the
  compiled earliest onset condition, no pair reaches its onset state before
  `t_e`; no third particle's cone overlaps an active patch.  Thus the predicted
  defect equals `X_t XOR B_t` on the whole free interval.
- *Event step.*  At `t_e` the incoming pair reaches its compiled onset
  condition and exact separation (H3, scheduler certificate).  By H4 no third
  particle's causal cone meets the pair's patch on `[t_e, t_react)`, so the
  local CA evolution of the collision patch is identical to the isolated
  two-particle experiment from the same onset state (CA locality).  Translation
  covariance by `p` maps that isolated experiment to the merged collision row;
  by H6 the actual defect at `t_react` equals the XOR of the compiled outgoing
  free templates and all other particles at `t_react`.  This re-establishes the
  invariant for the next interval.
- *Observation semantics.*  Frame-to-lab conversion is exact, and at any time
  outside a window the state is evaluated from the unique free segment; H4
  disjointness gives the particle-list decomposition.  ∎

**Explicitly not claimed / remaining assumptions.**  The theorem is conditional
on H1–H6 and on the finite merged-table certificates; it is not an asymptotic
classification of Rule 110.  Unresolved multi-velocity residuals, uncatalogued
species, overlapping collisions (including triple overlaps), and events beyond
the declared caps are outside the theorem and produce declarative failures.  The
background and species catalogues are read from merged Stage-A data rather than
re-discovered here; their hashes are recorded.  The simulator supports periodic
rings only (open-line boundary models are not implemented).

## 6. Declared simulations and exact results

All declared configurations are built from Stage-A species and exact valid
alignments; direct CA evolves the same ring for the same horizon.  The trace
checker compares **every integer time** outside collision windows.

| configuration | dataset | N | T | events (onset → react) | outcome | checked free times / skipped window times | exact full-row |
|---|---|---:|---:|---|---|---|---|---|
| `r110_free_equal_velocity` | 110 | 1960 | 1000 | 0 | unchanged | 1001 / 0 | yes |
| `r110_annihilation_pair` | 110 | 1960 | 400 | 1 (97→177) | annihilation | 321 / 80 | yes |
| `r110_emergent_pair` | 110 | 1960 | 400 | 1 (175→255) | `R110-N01` | 321 / 80 | yes |
| `r110_two_annihilation_pairs` | 110 | 2800 | 600 | 2 (73→153, 333→413) | annihilation ×2 | 441 / 160 | yes |
| `r110_emergent_plus_spectator` | 110 | 2800 | 500 | 1 (175→255) | `R110-N01` + S06 | 421 / 80 | yes |
| `r110_sequence_s05_s06_s01` | 110 | 2800 | 500 | 1 (69→149) | annihilation, S05 remains | 421 / 80 | yes |
| `r54_annihilation_pair` | 54 | 320 | 60 | 1 (11→12) | annihilation | 60 / 1 | yes |
| `r54_emergent_pair` | 54 | 320 | 80 | 1 (24→25) | `R54-N01` | 80 / 1 | yes |
| `r54_free_stationary_pair` | 54 | 320 | 120 | 0 | unchanged | 121 / 0 | yes |
| `r184_annihilation_pair` | 184 | 80 | 80 | 1 (15→15) | annihilation | 81 / 0 | yes |

Every sample-time particle-list check passes (disjoint templates, XOR equals
the actual defect, exact phases and anchors, and every declared particle window
row matches the direct CA row bit-for-bit).  Rule 184 has an empty window
because the merged table's annihilation settles at onset (`settle_lag = 0`).

## 7. Failure witnesses (hypothesis violations)

All nine witnesses produce the expected declarative failure code; no witness
falls back silently:

- `w_uncatalogued_species`: Stage-A catalog-lane excitation `S10` (present in
  `round11_rule110_catalog`, absent from the compiled collision species
  catalogue) → `uncatalogued_species`.
- `w_uncatalogued_collision`: approaching `(R110-S02, R110-S01)` pair absent
  from the reaction table → `uncatalogued_collision` (initial anchor gap 55 is
  already below the conservative contact clearance 90 for Rule 110).
- `w_unresolved_collision`: approaching `(R110-S05, R110-S03)` pair whose merged
  outcome is `unresolved` → `unresolved_collision` at `t_onset=100`.
- `w_overlapping_collisions`: S05 and S06 both approach S01; onsets `69` and
  `145` differ by `76 < settle_lag=80` → `overlapping_collisions`.
- `w_ring_wrap_aliasing`: `R110-N01` width 38 on `N=28` → `ring_wrap_aliasing`;
  the direct phase-0 template population stays 17, while the direct phase-1
  template population drops from 13 to 12 cells when wrapped on the small ring.
- `w_cap_species_width`: `R110-N01` width 38 with `max_species_width=30` →
  `cap_exceeded`.
- `w_cap_horizon`: horizon 5000 with `max_horizon=2000` → `cap_exceeded`.
- `w_boundary_inconsistent`: ring size `1961` not a multiple of `p=14` →
  `boundary_inconsistent`.
- `w_initial_overlap`: two coincident `R110-S05` templates → `initial_overlap`.

## 8. Cost accounting

Cost coordinates are kept separate.  For direct CA on `N` cells and horizon
`T`: `N*T` cell-rule evaluations (`cell_updates = rule_evaluations = N*T`),
plus `T+1` rows.  For the event-driven simulator we count exact particle-level
operations: `state_advances` (closed-form kinematic advances), `pair_schedules`,
`reaction_lookups`, `events`, `segments`; the event loop never iterates over
`T`.

Cost-scaling sweep (same free configuration at four horizons, all exact
full-row):

| T | direct cell updates | event operation count |
|---:|---:|---:|
| 250 | 490,000 | 1 |
| 500 | 980,000 | 1 |
| 1000 | 1,960,000 | 1 |
| 2000 | 3,920,000 | 1 |

For colliding configurations the event operation count is small and independent
of `T` once all events have completed (for example `r110_annihilation_pair`:
`N*T = 1960*400 = 784,000` direct cell updates vs `57` event operations;
`r110_two_annihilation_pairs`: `1,680,000` direct vs `273` event operations;
`r110_emergent_plus_spectator`: `1,400,000` direct vs `263` event operations).
The per-configuration exact counters are in
`data/results.json["config_simulations"][*]["trace_check"]["cost_accounting"]`.

## 9. Limitations and next step

- Bounded and conditional: no claim beyond the declared species catalogue,
  reaction table entries, ring/horizon/event caps and hypotheses H1–H6.
- 210 Rule-110 collision entries are unresolved growth in the merged table;
  the simulator declines them rather than modeling them.
- Only pairwise non-overlapping collisions with resolved table entries are
  supported; serialized event windows are a sufficient condition and are
  conservative (independent simultaneous collisions are also declined).
- Emergent species `R110-N01..N03` are emitted but have no reaction-table rows
  as incoming species; a subsequent approaching collision involving them is an
  uncatalogued collision.
- Periodic rings only; no open-line zero-padding boundary model.
- Next step: integrate the simulator with the B3 long-horizon lane by declaring
  a longer-horizon particle schedule and certifying its recurrence; and extend
  the reaction table with emergent-as-incoming pairs only when Stage-A tables
  cover them.
