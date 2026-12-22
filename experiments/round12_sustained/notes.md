# Lane `round12_sustained` — sustained interacting long-horizon certificates (Rule 54 and Rule 110)

Status labels: **proved** (exact integer/Boolean certificate inside declared finite
caps), **independently reproduced**, **numerically supported**, **conjectural**,
**refuted**. All arithmetic is exact integer/Boolean plus SHA-256 over deterministic
ASCII serialisations; there is no floating point and no randomness.

## 1. Conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (left, centre, right bits).
- Ring: cell `i` is bit `i` of an integer, cell 0 leftmost, synchronous radius-one
  update with neighbours `i-1, i+1 mod N`.
- Background cycle `B_0..B_{L-1}`: spatial period `p`, temporal period `L`,
  `B_t[i] = B_0[(i - s*t) mod p]` with declared shift.
- Defect `D_t = X_t XOR B_t`; species are declared `(q, e, shapes, steps)` templates
  with alignments `(phase, anchor_residue)`; canonical species IDs are
  deterministic hashes of the canonical rotation/shift signature.
- **Requirement for a non-trivial periodic collision schedule:** at least two
  collisions per recurrence block (not a finite prelude followed by collision-free
  motion, and not a collision-free periodic interface motion).

## 2. Rule 54: regenerative collision certificate and interacting long-horizon trajectory

Universe: Rule 54, temporal-cycle ether `0001 -> 1011 -> 0100 -> 1110`
(`p = 4`, `L = 4`, exactly reproduced by rule-only cycle enumeration in `core.py`).

- **Species table** (8 declared labels): primitives `L` (`q=1,e=-1,w=2`),
  `R` (`q=1,e=+1,w=2`); composites `CR`, `CL`; stationary `P` (`w=4`),
  `Q` (`w=7`), `S12` (`w=12`, shape `(0,1,3,7,8,11)`), `S12m` (its mirror image).
  `L`/`R`/`P`/`Q` match committed Round-11 aliases `R54-S01`/`S03`/`S02`/`N01`.
- **Collision certificate** (`build_collision_certificate`, caps in `COLLISION_CAPS`):
  **36 entries** over ordered approaching species pairs × valid alignment pairs:
  `creation` 8, `absorption` 6, `annihilation` 2, `unresolved_or_other` 20.
  Exact witnesses:
  - regenerative: `S12 + L -> L + R + R` (`regenerative_S12_plus_L`, kind `creation`);
  - mirror: `R + S12m -> L + L + R` (`mirror_S12m_plus_R`, kind `creation`);
  - annihilation: `R + L -> []` (`annihilation_R_plus_L`);
  - absorption: `absorption_example -> ['Q']`.
  Entries record alignment pairs, separation, onset, settle time, outgoing
  multiset and parts (relative to entry ring centre) plus `entry_center` and
  `entry_ring_n`.
- **Declared interacting long-horizon configuration** (`long_horizon_configuration`):
  ring `N = 48000` (`12000 * p`), one `S12` stationary at the centre and one `L`
  mover to its right at the certified `(S12, L)` alignment residues and separation;
  horizon `T = 10000`, direct verification through `t_verify = 300`.
  - Perturbation/free-evolution onset and settle time: `[t_onset, t_settle] = [32, 120]`.
  - Prelude: exactly **one** certified regenerative collision `S12 + L -> L + R + R`.
    Afterwards three particles (one `L`, two `R`) evolve freely and remain
    pairwise disjoint at all declared separation sample times (no further collision
    on this ring before `T = 10000`).
  - **Direct microscopic verification:** direct CA evolution to `t_verify = 300`
    matches the event-driven prediction on all **213 rows outside the collision
    window** (`mismatches = 0`, `first_mismatch = None`).
  - **Direct spot checks** at `t = 1000, 5000, 10000` all match the predicted row
    hashes (`spot_mismatches = 0`).
  - Final predicted particles at `T = 10000`: one `L` at anchor 14032 and two `R`
    at anchors 33941 and 33949 (species `R54-06ffd50da866`, `R54-7b91305eb490`).
  - **Cost:** hypothetical direct simulation of the full horizon `N*T = 480,000,000`
    cell-steps; the direct prefix verification to `t_verify = 300` uses
    `N*t_verify = 14,400,000` cell-steps, and extending the direct simulation to
    `T = 10000` for the spot checks uses `N*T = 480,000,000` cell-steps in total
    (`direct_horizon_cell_steps_used = 480,000,000`); the event-driven prediction
    itself uses 1 collision lookup and 11 particle advances (2 pre-collision
    particles + 3 post-collision particles × 3 samples), with 0 predictor
    base-lattice steps.
  - **Negative controls:** a far-cell flip `(center+500)` produces a first
    mismatch at `t = 1` with 3 mismatch cells; the declared initial placement has
    0 mask-overlap bits, while an explicitly overlapping placement (L template
    anchored at the S12 anchor, not alignment-valid) has positive mask overlap
    (`overlapping_placement_mask_overlap_bits = 1`) and is rejected
    (`overlapping_placement_rejected = true`).
- **Honest obstruction (`collision_schedule`):** `event_count = 1`,
  `collision_recurrent = false`, `period = null`, `collisions_per_period = 0`,
  `statement = "prelude with one regenerative collision S12+L -> L+2R; then exact
  collision-free separation of one L and two R particles; NOT a >=2-collision
  periodic schedule"`.

## 3. Rule 110: table obstruction audit, 10-species sample and sustained seven-domain interface recurrence

Universe: Rule 110, ether `00010011011111` (`p = 14`, `s_raw = 10`, `s_signed = -4`,
`L = 7`).

- **Committed-table obstruction audit** (`committed_rule110_table_obstruction`):
  reads `experiments/round11_collisions/data/results.json` as data (SHA-256
  `4cd1bf15...` recorded in output): 544 entries with outcome counts
  `emergent_resolved 238`, `annihilation 96`, `unresolved 210`; resolved
  entities with more than one outgoing species = 0; resolved-to-known elastic
  entries = 0; exact witnesses `R110-00001` (emergent, one outgoing `R110-N01`),
  `R110-00113` (annihilation, zero outgoing), `R110-00137` (unresolved residual).
  **Structural obstruction:** every resolved outcome has at most one outgoing
  species (0 or 1), so under the committed table a finite particle multiset
  loses at least one particle at every resolved collision; on a finite ring the
  number of collisions is bounded by the initial particle count and any
  trajectory terminates in a collision-free tail unless new species/entries
  outside the committed table arise.
- **Extended 10-species sample** (`rule110_extended_10species_sample`): the
  committed 7 table species + 3 emergent species on `N = 980` (`70*14`), horizon
  220, first valid alignment, separation scale 0, verification margin 14;
  samples 35 pairs classified as `free0` 8, `free1` 5,
  `unresolved_or_other` 22 (20 entries recorded in `entries_sample`) and
  confirms `multi_outgoing_resolved = 0` (no sample has two known outgoing
  species).
- **Sustained seven-domain periodic interface recurrence**
  (`sustained_domain_interface_certificate`): reconstructed independently on
  `N = 1120` from the declared parameters (phases `[0,8,2,10,4,12,6]`, cuts
  `[160,322,480,641,803,961,1109]`, alignments `[6,0,4,11,5,9,3]`) and verified
  against the committed Round-13 initial-row SHA-256 (`initial_hash_matches_committed`).
  - **Exact recurrence:** `X_{t+4} = shift_{-2} X_t` on all checked base/rolling rows
    (`recurrence.checks = 5`, `recurrence.failures = 0`); base rows 0..3 hashes
    and recovered base cut positions recorded
    (`base_cut_positions_r0_to_r3`, with r0 `[160, 322, 480, 641, 803, 961, 1109]`);
    `base_cuts_match_declared_at_r0 = true`.
  - **Interface schedule:** 7 domains, 7 interfaces, **0 events / 0 collisions**
    (`events = 0`, `collisions_per_period = 0`, `sustained = true`,
    `collision_recurrent = false`), domain-length tables for each residue `r = 0..3`.
  - **Direct microscopic verification:** direct CA evolution through `t_verify = 2000`
    (`2001` rows) matches the predicted row for every `t` (`mismatches = 0`,
    `direct_series_sha256 == predicted_series_sha256`).
  - **Direct spot hashes** at `t = 3000, 10000, 50000, 100000` (direct evolution
    from the prefix to the full horizon `T = 100000`) all match
    (`spot_mismatches = 0`; `committed_spot_hash_match` compares to the committed
    Round-13 domain-sim hashes for the spot times).
  - **Negative control:** flipping cell 575 of the initial row breaks the
    prediction at the first checked time (`negative_control_flip_575` non-null).
  - **Cost:** hypothetical direct `N*T = 112,000,000` cell-steps; direct prefix
    verification through `t_verify = 2000` uses `N*2000 = 2,240,000` cell-steps,
    and direct evolution to `T = 100000` for the spot checks uses
    `direct_horizon_cell_steps_used = 112,000,000` cell-steps in total;
    event-driven interface operations `7 * 100000 = 700,000`; predictor
    base-lattice steps = 3 (base rows 0..3).
  - **Negative control:** flipping cell 575 of the initial row yields a first
    mismatch at `t = 1` with 2 mismatch cells.
- **Honest obstruction:** this is a **sustained periodic interface schedule with
  zero collisions**, not a collision schedule; the lane does not claim a
  >=2-collision periodic schedule for Rule 110.

## 4. Overall obstruction statement (central negative result)

Within the declared caps, **neither** the Rule-110 sustained construction (0
collisions) **nor** the Rule-54 interacting construction (1 prelude regenerative
collision followed by collision-free separation) yields a non-trivial periodic
collision schedule with `>= 2` collisions per recurrence block. The lane reports
this explicitly (`obstruction_summary`) rather than overclaiming. The Rule-54
regenerative entry `S12 + L -> L + R + R` is a concrete local regeneration
mechanism, so a repeated-collision-ring construction is a declared open target,
not a proven impossibility.

## 5. Limitations and next step

- All results are within the declared finite caps (`LONG_HORIZON`, `COLLISION_CAPS`,
  Rule-110 `SUSTAINED_*` constants); bounded evidence does not establish asymptotic
  or universal claims.
- The Rule-54 long-horizon horizon is `T = 10000` (target `>= 10^4`), with direct
  spot checks only at 1000/5000/10000 and direct row verification at `t <= 300`
  outside the collision window; rows inside `[t_onset, t_settle]` are not
  compared directly.
- Rule-110 direct verification is through `T = 100000` (spot hashes) with full
  prefix verification to `t = 2000`; the recurrence is exact over the checked
  base/rolling rows and is used to predict all later rows analytically.
- **Next decisive experiment:** build a ring supporting repeatedly interacting
  regenerative events (using the certified `S12 + L -> L + R + R` entry as a
  production rule) until the trajectory returns to its declared particle state up
  to a spacetime shift, giving a non-trivial periodic collision schedule with
  >= 2 collisions per period and an induction certificate to `T >= 10^4`.
