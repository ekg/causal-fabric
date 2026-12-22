# Round-11 lane B3 (`rule110-long-horizon`) — decisive long-horizon Rule-110 prediction

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact integer / boolean
arithmetic plus SHA-256 over deterministic serialisations; there is no floating
point, no random sampling, no wall-clock dependence.  Bounded finite checks are
reported as such and never imply asymptotic claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_rule110_long.run_all
python3 -m pytest -q tests/test_round11_rule110_long.py
```

`run_all` reads the committed Stage-A artifacts below (recording their exact
SHA-256), independently reproduces every collision entry used, runs the
event-driven prediction and the direct microscopic verification, and writes
`data/results.json` plus `manifest.json`.

Owned files:

- `experiments/round11_rule110_long/core.py` — independent exact ECA,
  background, species-kinematics, hashing and committed-artifact primitives.
- `experiments/round11_rule110_long/scattering.py` — committed-entry
  reproduction, certified annihilation table, first-contact uniqueness check,
  and the event-driven scattering automaton with exact hypothesis checks.
- `experiments/round11_rule110_long/simulator.py` — declared initial
  configuration, event prediction, direct verification, tail recurrence,
  query-time observables, cost accounting and negative controls.
- `experiments/round11_rule110_long/run_all.py` — deterministic driver.
- `notes.md`, `claims.tsv`, `data/results.json`, `manifest.json`,
  `tests/test_round11_rule110_long.py`.

Committed Stage-A inputs consumed (hashes recorded in
`results.json["committed_artifacts"]`):

| artifact | SHA-256 |
|---|---|
| `experiments/round11_collisions/data/results.json` | `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf` |
| `experiments/round11_rule110_catalog/data/results.json` | `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891` |

**Missing Stage-B artifacts:** this worktree (base commit `98579d3`, Stage-A
complete) does not contain `experiments/round11_conserved/` or
`experiments/round11_simulator/`.  Lane B3 therefore implements its own
independent exact prediction and certificate code; it consumes only the
committed Stage-A collision and catalogue artifacts above.  This limitation is
recorded rather than hidden.

## 1. Canonical conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R=110`; `(l,c,h)`
  are the left, centre, right neighbourhood bits.
- **Ring convention:** cell `i` is bit `i` of an integer, cell `0` leftmost;
  synchronous radius-one update with neighbours `i-1, i+1 mod n`;
  `shift_s(w)[i] = w[(i - s) mod n]` (pattern moves right by `s > 0`).
- **Boundary model:** periodic ring `N = p * RING_PERIODS = 14 * 160 = 2240`
  cells; the background word of period `p=14` is tiled 160 times.  No open-line
  or zero-padding approximation is used.
- **Background (`ether`):** read from the committed collision result and
  independently verified (not hardcoded in this lane):
  `w = 00010011011111`, `p=14`, `s=10` (signed `-4`), `L=7`,
  `B_t = shift_{10*t}(B_0)`.  Verification: 7 cycle checks (0 failures), 98
  `(i,t)` phase-formula checks (0 failures), minimal spatial period 14, minimal
  temporal period 7, catalogue ether agrees exactly; `word_sha256 =
  3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479`.
- **Defect:** `D_t = X_t XOR B_t`.
- **Species kinematics:** a species has period `q`, net displacement `e` per
  full cycle, canonical shape offsets `shapes[r]` at phase `r`, and step list
  `steps[r]` with `sum(steps) = e`:
  `phase_{t+1} = (phase_t + 1) mod q`, `anchor_{t+1} = anchor_t + steps[phase_t]`.
  A valid alignment `(phase, anchor_residue mod p)` is one of the committed
  alignment pairs.  Lab velocity is `e/q`; ether-frame residue is
  `(e - s*q) mod p` (always 0 for the chosen species; time-independent
  alignment residue is `(anchor - s*t) mod p`).
- **Evidence type:** exact integer/boolean arithmetic and SHA-256.  No
  numerical SVD, no floating point, no statistical inference.

### 1.1 Independent primitive verification

- Fast `rule=110` ring update was exhaustively compared with a direct
  truth-table loop for every state of every ring `n = 1..8`: **510 checks, 0
  failures**.
- Both declared species pass an individual full-cycle verification for every
  valid alignment on a 280-cell ether ring (20 background periods), including
  full-ring translation checks `X_{t+q} = shift_e(X_t)`:
  - `R110-S06`: `q=3, e=2`, 3 alignments, 21 shape-cycle checks + 21
    translation checks, 0 failures, 12,600 cell-steps.
  - `R110-S01`: `q=4, e=-2`, 4 alignments, 36 shape-cycle checks + 36
    translation checks, 0 failures, 22,400 cell-steps.
- Catalogue cross-reference: `R110-S06` matches catalogue species `S05`
  (`q=3, d=2`, periodic width 12, balanced width 12, shape cycle equal up to
  phase rotation).  `R110-S01` (`q=4, e=-2`, width 27) is absent from the
  catalogue because it lies outside the catalogue's declared `L<=8`,
  `span<=16` scan caps; it is an automatically discovered species of the
  committed collision lane's deterministic LCG wider-seed scan.  Both species
  are thus rule-derived discoveries, not hand-entered labels.

## 2. Committed collision table and certified scattering rule

The committed stage-A collision artifact contains 544 Rule-110 pair entries.
Restricting to the ordered species pair `(R110-S06, R110-S01)` yields 24
entries: 12 alignment pairs × separation scales `{0, 1}`.  This lane
independently reconstructs every one of the 24 entries from its declared key
and committed species/background data, evolves it locally with its own exact
ECA primitives, and compares all four committed hashes
(`initial_row_sha256`, `final_row_sha256`, `spacetime_sha256`,
`defect_spacetime_sha256`):

- **24 entries reproduced, 24/24 all-four-hash matches, 0 hash failures.**
- All 24 entries are `annihilation`: the defect becomes identically zero after
  a finite completion time `t_ann` and stays zero through the committed
  horizon 220.  For scale 0 the 12 `(alignment_key, onset, t_ann)` values are
  those listed in `results.json["scattering_table"]["entries"]`; e.g.
  `R110-00235` (alignment key `(1,12,3,9)`, scale 0, separation 39,
  onset 26, `t_ann=57`).
- Patch extents relative to the left anchor are bounded by
  `[-2, 64]` cells for the scale-0 entries (max patch span 67 cells).

### 2.1 Unique first-contact alignment (bounded exact check)

For every one of the 12 alignment phase pairs and eight far separations per
phase pair (96 exact checks total, all congruence-valid, separations
120..218), the free kinematic first-contact search returns the same earliest
certified entry alignment key `(1,12,3,9)` at separation 39, tag `R110-00235`:
**96 checks, 0 failures**.  Intuition: both species are phase-locked to the same
pure-shift ether and their relative motion is periodic up to spatial
translation, so a freely approaching well-separated pair first enters the
interaction region in this unique local alignment.  The other committed
alignment entries remain valid certified collision initial conditions but are
not reachable as first contact from this free branch.  This is a bounded finite
check over the declared separations, not an asymptotic classification.

## 3. Declared initial configuration

On the `N=2240` periodic ether ring, declared species multiset
**5 × `R110-S06` + 3 × `R110-S01`**, with exact phases and anchors:

| id | species | q | e | lab v | phase | anchor | anchor mod 14 | alignment residue |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | R110-S06 | 3 | 2 | 2/3 | 1 | 1650 | 12 | 12 |
| 1 | R110-S06 | 3 | 2 | 2/3 | 1 | 1888 | 12 | 12 |
| 2 | R110-S01 | 4 | -2 | -1/2 | 3 | 23 | 9 | 9 |
| 3 | R110-S06 | 3 | 2 | 2/3 | 1 | 208 | 12 | 12 |
| 4 | R110-S01 | 4 | -2 | -1/2 | 3 | 331 | 9 | 9 |
| 5 | R110-S06 | 3 | 2 | 2/3 | 1 | 432 | 12 | 12 |
| 6 | R110-S06 | 3 | 2 | 2/3 | 0 | 1292 | 4 | 4 |
| 7 | R110-S01 | 4 | -2 | -1/2 | 2 | 1544 | 4 | 4 |

Initial-state exact checks (`check_initial_preconditions`):

- species all in the declared pair; all alignments valid;
- initial particle templates pairwise disjoint; defect cell sum = XOR cell
  count = **64**;
- minimum circular anchor separation = **101** cells ≥ declared precondition
  60 (which exceeds the largest certified entry separation 39);
- exact hashes: `initial_row_sha256 =
  b535899ba5798f8d31dd7396cb9efd6490338153815654dc05511e5ef8ae4fe5`,
  `initial_defect_sha256 =
  9b97b7822bd617c3a21da225dabf7af3453661a9793756a667736493f7812ce5`;
  the exact cell-order 2240-bit initial row is stored in
  `results.json["initial_configuration"]["initial_row_bits"]` (its SHA-256
  matches the recorded hash).

All positions/phases were produced by deterministic search over the
automatically discovered species geometry; the resulting configuration is
declared here as the lane's initial state.

## 4. Event-driven prediction to `T = 100000`

`scattering.simulate_events` evolves only `(species_id, phase, anchor)` state
using exact closed-form species kinematics over the pair period
`lcm(3,4)=12` and certified scale-0 entry lookups.  It **never calls the lattice
update**; `costs.event_driven_prediction_counters.lattice_updates = 0`.

Exact collision schedule (`N=2240`, ring):

| event | t_event | entry | alignment key | separation | onset | t_ann | t_completion | participants | min other anchor distance |
|---:|---:|---|---|---:|---:|---:|---:|---|---:|
| 0 | 72 | R110-00235 | (1,12,3,9) | 39 | 26 | 57 | 129 | ids 3,4 | 183 |
| 1 | 181 | R110-00235 | (1,12,3,9) | 39 | 26 | 57 | 238 | ids 6,7 | 313 |
| 2 | 288 | R110-00235 | (1,12,3,9) | 39 | 26 | 57 | 345 | ids 1,2 | 202 |

Exact separation/hypothesis checks at each event:

- event state matches the certified entry alignment key and exact separation
  39 (both mod-ring and unwrapped);
- no disjoint ordered pair has a candidate event before `t_completion + 50`
  (temporal gap; actual next events are 181, 288, then none);
- throughout every collision block `[t_event, t_completion)`, the certified
  local patch mask is bitwise disjoint from every other live particle defect
  mask (`684` support checks, all zero intersection); the minimum circular
  anchor distance from another live particle to a participant over the block
  is 183 / 313 / 202 cells (> patch extent 67 plus other support width).

After the last completion at `T_pre = 345`, the surviving particle state is:

- id 0: `R110-S06`, phase 1, anchor 1880 (anchor mod 14 = 4, alignment
  residue `(1880 - 10*345) mod 14 = 12`);
- id 5: `R110-S06`, phase 1, anchor 662 (anchor mod 14 = 4, alignment residue
  12).

Predicted query-time observables (particle states + row hashes) are recorded in
`results.json["prediction"]["query_records"]` at `t = 500, 1000, 10000, 50000,
100000`; e.g. at `t = 100000` the predicted row SHA-256 is
`711005a87fe418dfbf40e938caaafa6c1bb4674df843ab3936a00ceebe2cae22` with two
isolated `R110-S06` defects (10 defect cells total).  The prediction is
pure kinematic lookup; no intervening spacetime is simulated.

## 5. Independent direct verification (`T_verify = 500`)

The microscopic CA was evolved directly on the same 2240-cell ring from the
declared initial row for 500 steps (1,120,000 cell-steps).  For every
`t = 0..500` the full ring row was predicted by the event-driven simulator
(free species templates outside event blocks plus certified patch masks during
blocks) and compared exactly:

- **501 rows compared, 0 mismatches, first mismatch = null**;
- predicted/direct row-series SHA-256 equal:
  `results.json["direct_verification"]["sequence_hashes_equal"] = true`;
- declared query times `t <= 500` (here `t = 500`) have exact
  `predicted_row_sha256 == direct_row_sha256` and `match = true`.

## 6. Inductive certificate for the extrapolated tail (`T = 100000`)

The extrapolation beyond `T_verify` is not merely numerically supported; it is
given an explicit induction whose finite premises are exact and recorded.

### 6.1 Exact premises (checked)

1. **Certified prelude:** the 3 events in `[0,345]` each match a committed
   hash-verified annihilation entry (`24/24` entries verified, all 24
   annihilation); each entry's defect is identically zero from `t_ann` onward
   through its committed horizon; support/temporal isolation checks pass.
2. **Species locality/cycle:** for every valid alignment of `R110-S06`
   (`q=3,e=2`) and `R110-S01` (`q=4,e=-2`), a single defect on the periodic
   ether satisfies the exact kinematic shape cycle for two full periods and
   the full-ring relation `X_{t+q} = shift_e(X_t)`; 0 failures (21 + 36
   shape checks, 21 + 36 translation checks).  The rule is radius-one, so these
   finite local checks certify the one-period transition at any background
   phase (shifting by `-s*t` maps `B_t` to `B_0` and preserves valid
   alignments because `e - s*q ≡ 0 (mod 14)`).
3. **Tail separation:** at `T_pre` the two surviving particles are both
   `R110-S06`; over one full period `q=3` their minimum circular anchor
   distance is **1022** cells and their defect supports are disjoint at every
   phase (`tail_support_disjoint = true`).  Relative anchor separation is
   periodic with period `q` because both particles advance by the same `e=2`
   per period; hence no future collision ever occurs.
4. **Tail recurrence observed in the direct horizon:** for all
   `t in [345, 497]` the direct microscopic rows satisfy
   `X_{t+3} = shift_2(X_t)` (153 checks, 0 failures); the predicted rows
   satisfy the same relation (153 checks, 0 failures).

### 6.2 Induction (explicit argument)

Let `q=3`, `e=2`, `s=10`, so `s*q = 30 ≡ 2 (mod p=14)`.  Claim: for every
`t >= T_pre`, `X_{t+q} = shift_e(X_t)` and the state is the pure-shift
background plus two isolated `R110-S06` defects.

- **Base case:** at `t = T_pre = 345` the state is exactly the declared
  background plus the two `R110-S06` defect templates (the prelude's final
  event left zero residual, and the two surviving templates were evolved
  exactly by species kinematics; this is also verified against the direct CA at
  `T_pre` and nearby times inside `T_verify`).
- **Step:** assume the state at time `t` is `B_t` plus two isolated `S06`
  defects at phases `phi_i`, anchors `a_i`.  By the verified species cycle,
  one block of `q=3` CA steps maps each isolated defect to the same phase with
  anchor `a_i + e`; supports remain disjoint because the relative anchor
  evolution over a block is periodic (min distance 1022) and the species
  supports are disjoint.  The pure-shift background satisfies
  `B_{t+q} = shift_{s q}(B_t) = shift_2(B_t)` (since `14 | (30-2)` and `B_t`
  has period 14).  Since the CA is translation-equivariant and radius-one,
  and all local interaction cones during the block stay inside the declared
  disjoint supports, `X_{t+q} = B_{t+q} XOR D_{t+q} = shift_2(B_t) XOR
  shift_2(D_t) = shift_2(X_t)`.
- **Conclusion:** for all `t >= T_pre` the full microscopic state is determined
  by the recurrence `X_{t+3} = shift_2(X_t)`.  Combining with the exact prelude
  events gives `X_t = event_driven_prediction(t)` for every
  `0 <= t <= T_declared = 100000`.

This is a proof conditional on the declared exact finite checks, radius-one
locality, and the committed species/entry definitions; it is labelled
`proved` in `claims.tsv` with those assumptions stated.  It is not an
asymptotic classification of Rule 110 and does not certify arbitrary
configurations outside the declared hypotheses.

## 7. Cost evidence (exact counts, no scalar complexity)

| coordinate | exact value |
|---|---:|
| ring size `N` | 2,240 cells |
| declared horizon `T_declared` | 100,000 steps |
| hypothetical direct simulation cell-steps `N*T` | 224,000,000 |
| hypothetical direct cell-values `N*(T+1)` | 224,002,240 |
| direct verification cell-steps used (`T_verify=500`) | 1,120,000 |
| direct verification rows compared | 501 |
| table certification cell-steps (24 entries × 980 × 220) | 5,174,400 |
| species-cycle verification cell-steps | 35,000 |
| event-driven events | 3 |
| event-driven lattice updates in prediction | 0 |
| event-driven pair scans | 26 |
| event-driven τ probes (`pair period 12`) | 312 |
| event-driven kinematic probes | 624 |
| event-driven explicit advance calls | 708 |
| event-driven patch-mask lookups | 171 |
| support-separation checks | 684 |
| query-row evaluations | 5 |

These are separate exact coordinates; no single scalar "complexity" is
asserted.  Table certification and species-cycle checks are one-time offline
precomputation and are reported separately from prediction operations.

## 8. Negative controls (hypotheses violated => prediction rejected/fails)

All exact, recorded in `results.json["negative_controls"]`:

1. **Uncatalogued single-cell perturbation** (toggle one empty background cell
   at cell 1000): precondition check rejects with
   `initial_defect_not_decomposable: extra_cells=1, first_offsets=[1000]`; the
   direct control evolution already differs from the declared prediction at
   `t=0` (1 cell, offset 1000).  The particle decomposition does not cover the
   perturbation.
2. **Overlapping valid-alignment pair** (move id 4, `R110-S01` phase 3, from
   anchor 331 to the valid residue anchor 205 overlapping id 3, `R110-S06`
   phase 1 at anchor 208): precondition check rejects with
   `overlapping_initial_supports: [(3,4)]` and
   `initial_anchor_separation: 3 < 60`; sum particle cells 64 vs XOR defect
   cells 58.  A naive table-simulation probe that skips the precondition still
   produces 3 events but diverges from direct CA at **t=1** with 3 cells
   (offsets 207, 209, 215), an explicit minimal mismatch witness.
3. **Unsupported species pair** (replace id 2 by catalogued `R110-S03`):
   rejected by `unsupported_species:R110-S03`; the committed collision table
   for `(R110-S03, R110-S01)` contains 56 entries, all `emergent_resolved`, so
   there is no certified annihilation rule in this lane's scattering table.

The declared simulator itself is not applied to these controls; they
demonstrate exactly the boundaries of its hypotheses.

## 9. Limitations and open risks

- **Bounded to the declared configuration and caps.**  The proof is for this
  declared `N=2240`, 8-particle configuration, `T=100000`, and the two declared
  species only.  It is not a theorem about arbitrary Rule-110 initial
  conditions or all gliders.
- **Consumes committed Stage-A data.**  Species definitions, alignments,
  collision entries and the ether word are read from the committed collision
  and catalogue artifacts (hashes recorded).  This lane independently
  re-verifies the entry hashes and species cycles, but a change to the
  committed Stage-A data would invalidate the recorded hashes and require
  re-running.  `round11_conserved` and `round11_simulator` were absent from
  this worktree; B3 is independent of them.
- **Prelude is finite + recurrent free tail.**  Within the committed collision
  table there are no `resolved_known` (elastic) pairwise entries among the
  table species; the only certified S06/S01 interaction is annihilation.
  Consequently the collision schedule here is a finite certified prelude
  followed by an exact collision-free recurrent tail (`X_{t+3}=shift_2(X_t)`),
  not a closed periodic *collision* cycle.  Constructing a nontrivial periodic
  collision cycle would require extending the certified scattering table to
  additional species (e.g. emergent species or species outside the A4 caps).
- **Bounded first-contact uniqueness.**  The uniqueness check covers 12
  alignment pairs × 8 declared far separations (96 checks) and all scale-0
  entries; it is a bounded finite statement for the declared domain.
- **Ring geometry.**  All statements are on the 2240-cell periodic ring; no
  open-line / zero-padded limit is claimed.  Direct verification covers
  `T_verify=500`; beyond that the evidence is the finite-premise induction of
  section 6, not a direct simulation of all intervening spacetime.
- **Committed table certification cost.**  The 24-entry hash reproduction is
  exact local CA evolution on the committed 980-cell ring (offline, 5,174,400
  cell-steps), clearly separated from the event-driven prediction path whose
  lattice-update count is zero.

## 10. Next step

Extend the certified scattering table with the emergent species
(`R110-N01`, `R110-N02`, `R110-N03`) and the wider catalogued species (both
Stage-A compatibility permitting), then search for a closed periodic collision
cycle (or certify its absence within explicit caps); additionally inspect
whether the 210 committed `unresolved` pair entries resolve into rigid
interacting species at larger horizons or on larger rings.

## 11. Claims summary

See `claims.tsv` (9-column header, owner `round11-rule110-long-horizon`, round `11`).
Central statuses: ether/species data independently reproduced; 24/24 entry
hash reproduction proved; first-contact uniqueness proved on declared domain;
declared configuration and event schedule proved; direct `T_verify=500`
verification 0/501 mismatches; tail recurrence and finite-premise induction
proved; active prediction path performs 0 lattice updates; negative controls
reject/fail with exact witnesses.
