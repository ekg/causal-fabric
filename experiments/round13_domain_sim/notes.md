# Round-13 lane B1 (`domain-simulator`) — domain-aware event-driven simulator and sustained interface long-horizon certificate

**Status labels used:** `proved` (exact arithmetic plus a structural argument or an
exhaustive finite check inside the declared caps), `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`.  Everything in this lane is
exact integer / Boolean arithmetic on finite rings plus SHA-256 over declared
deterministic serialisations.  There is no floating point, no random sampling and
no wall-clock dependence.  Bounded scans never imply asymptotic claims.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_domain_sim.run_all          # ~15 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round13_domain_sim.py
```

Owned files:

- `experiments/round13_domain_sim/core.py` — exact ECA/ring primitives, rule-derived
  pure-shift vacuum-orbit census (`p <= 14`), phase background rows, exact
  operation counters, SHA-256 helpers.
- `experiments/round13_domain_sim/walls.py` — interface/morphism catalogue: local
  one-step certificate for a phase cut, deterministic alignment map, cycles and
  velocities, phase-displacement charges, morphism composition.
- `experiments/round13_domain_sim/domains.py` — domain configuration (cyclic cuts
  and phase domains), exact row reconstruction, exact collision-time search,
  event loop, rewrite table, declarative failures.
- `experiments/round13_domain_sim/objects.py` — composite bound objects with a
  declared internal cycle (co-moving arc/band/slab description).
- `experiments/round13_domain_sim/experiments.py` — declared experiments, direct
  verification, recurrence certificates, hypothesis-violation witnesses, cost
  accounting.
- `experiments/round13_domain_sim/run_all.py` — deterministic driver.
- `experiments/round13_domain_sim/notes.md`, `claims.tsv`, `data/results.json`,
  `manifest.json`, `tests/test_round13_domain_sim.py`.

Committed Stage-A artefacts are parsed as **data only** (SHA-256 recorded in
`results.json["stage_a_sources"]`):

| artefact | SHA-256 |
|---|---|
| `experiments/round13_refdom_formalism/data/results.json` | recorded in results |
| `experiments/round13_refdom_discovery/data/results.json` | recorded in results |
| `experiments/round11_rule110_catalog/data/results.json` | `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891` |

## 1. Conventions (all declared)

- **Rule:** `f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`, `R = 110`.
- **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost, synchronous
  radius-one update with neighbours `i-1, i+1 mod N`.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`).
- **Vacuum orbit:** periodic word `w` of minimal spatial period `p` with
  `F_R(w) = shift_s(w)`, temporal period `L = p/gcd(p,s)`, phase formula
  `F_R^t(w)[i] = w[(i - s*t) mod p]`.
- **Vacuum phase `phi in Z_p`:** background row `B_t^phi[i] = w[(i - s*t - phi) mod p]`;
  `F_R(B_t^phi) = B_{t+1}^phi`.  Gauge group: global spatial translation (`phi -> phi + k`)
  and temporal-origin shift (`phi -> phi + s*tau`); reflection is **not** quotiented
  (Rule 110 is not reflection symmetric).
- **Interface (cut):** a cyclic cell cut `(a -> b)` at cell `c` with **alignment**
  `y = (c - s*t) mod p`, separating phase `a` (left, smaller cell index) from phase
  `b` (right).  The row near the cut is the piecewise row
  `x[c+j] = w[(j + y - phi(j)) mod p]` with `phi(j) = a` for `j < 0`, `b` for `j >= 0`.
- **Phase-displacement charge:** `Q(a,b) = (b - a) mod p`, declared principal lift in
  `(-p/2, p/2]`; invariant under the gauge group.  Morphism composition
  `(a -> b) then (b -> c) = (a -> c)` is defined only for matching middle phases and
  adds charges exactly (mod `p`).
- **Reference-free states:** simulator states are phase domains plus interfaces; no
  background reference row is subtracted.  (The *witness cross-check* of Section 3
  computes a reference-relative defect count only to compare with committed lane-A1
  data, and says so.)
- **Arithmetic:** exact integers/Booleans; SHA-256 over declared deterministic
  strings.

### 1.1 Declared caps

| cap | value |
|---|---:|
| orbit census `p_max` | 14 |
| interface patch radius `R` | 20 |
| candidate displacement cap | `|d| <= 3` |
| ring periods on the interface-discovery ring | 4 |
| `contact_cap` (collision onset) | 14 |
| `min_domain_len` (separation cap for local composition) | 42 |
| `max_cuts` / `max_events` / `max_period_scan` | 8 / 64 / 64 |
| isolated rewrite lag cap | 64 |
| witness ring `N` / initial interval / horizon | 1120 / `[281, 330)` / 100000 |
| sustained ring `N` / cut positions / horizon | 1120 / `[160, 322, 480, 641, 803, 961, 1109]` / 100000 |
| direct verification prefix (`T_verify`), both experiments | 2000 |
| composite object ring / internal period / displacement | 560 / 30 / -8 |

`contact_cap` is 14 and `min_domain_len` 42: the separation cap exceeds the declared
`2*R` patch-composition bound, and no free-segment state ever has a domain shorter
than the separation cap.

## 2. Vacuum orbits and the certified interface catalogue

`enumerate_pure_shift_orbits(110, 14)` exhaustively tests every word of every
spatial period `p <= 14` for `F_R(w) = shift_s(w)` and canonicalises by the
lexicographically smallest cyclic rotation.  Exact result: **5 orbits**

| p | word | raw `s` | signed `s` | `L` |
|---:|---|---:|---:|---:|
| 1 | `0` | 0 | 0 | 1 |
| 4 | `0111` | 2 | 2 | 2 |
| 8 | `00101111` | 5 | 5 | 8 |
| 9 | `001111011` | 3 | 3 | 3 |
| 14 | `00010011011111` | 10 | -4 | 7 |

The unique maximal-period pure-shift orbit is the Rule-110 ether
`00010011011111` (`word_sha256 = 3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479`),
matching the committed lane-A1 selection.  Phase-formula validation on the
declared ring and times: 406 (phase, time) checks, **0 failures**.

### 2.1 One-step interface certificate (`walls.align_certificate`)

For a declared `(a, b, y)` and candidate displacement `d`, the certificate holds iff
the exact CA image of the patch `(a, b, y, cut at 0)` on the inner window
`[-R+1, R-2]` equals the patch at time `t+1` with the cut moved to offset `d`
(reference alignment `y - s`).  Certified `d` are **admissible displacements**: the
row image is exactly the piecewise row with the cut moved by `d`.

Exact results (declared caps `R = 20`, `|d| <= 3`):

- **1932 of 2548** states `(a, b, y)` are certified;
- **1246** certified states admit **more than one** admissible displacement
  (moving a cut across cells where the two phase backgrounds agree leaves the row
  unchanged) — the *cut position* is genuinely ambiguous, while the *row*
  prediction is unambiguous because every admissible `d` yields the same row;
- the declared deterministic canonical choice is `d = min(admissible)`; the induced
  map `y -> (y + d - s) mod p` on `Z_p` is deterministic;
- **velocity classes:** exactly two — **`-1/2`** (all charge-8 interfaces, 56
  interface cycles) and **`+2/3`** (charge-6 and charge-12 interfaces, 84 cycles).
  Every cycle satisfies the ether-frame residue condition `D - s*q = 0 (mod p)`
  automatically (the cycle returns to its starting `y`).

`results.json["background_and_catalogue"]` records all certified cycles with their
`ys`, `steps`, `period`, `displacement`, `velocity`, charge and lift.

### 2.2 Obstruction: recurrent configurations of certified clean interfaces

**Proposition (finite, proved).**

1. Every certified interface moves at `-1/2` (charge 8) or `+2/3` (charges 6, 12).
2. A domain bounded by interfaces of average velocities `v_i`, `v_{i+1}` changes
   length at rate `v_{i+1} - v_i`; hence a cyclic chain of certified interfaces
   keeps all domain lengths bounded only if all its interfaces share one velocity
   class.  Enumerating every charge-consistent cyclic chain of length
   `2 <= k <= 7` over the certified charge set `{6, 8, 12}` (469 chains) gives
   **23 equal-velocity chains**: the minimal lengths are **7** for velocity `-1/2`
   (`[8]*7`) and **4** for velocity `+2/3` (`[6, 12, 12, 12]` and rotations plus
   `[6,6,6,12,12]`, `[6]*6+[12]`, `[6]*7`, `[12]*7`, ...).
3. Every collision outcome implemented in this lane (`merge`) removes two
   interfaces and creates none, so the interface count strictly decreases at every
   certified collision.  Therefore **no collision-recurrent trajectory exists in
   the clean-interface grammar**: a sustained recurrent configuration must be
   either collision-free (the seven-interface ring of Section 5) or built from
   defect-rich interfaces outside the certified cut catalogue (the bound slab of
   Section 6).

This is a statement about the *declared catalogue and rewrite grammar* on the
declared caps, not about all of Rule 110.

## 3. Independent recomputation of the lane-A1 witness kinematics

Lane A1's committed `witness_certificate` parameters are read as data (file SHA-256
recorded) and recomputed from scratch with this lane's own code:

- the declared row (ring `N = 1120`, phase-8 domain on `[281, 302)` inside the
  phase-0 sea) is reconstructed from the declared interval;
- its two canonical cuts are `(281, 300)`, i.e. alignments `(0 -> 8)` at `y = 1`
  and `(8 -> 0)` at `y = 6`;
- the catalogue's deterministic schedules reproduce the **piecewise prediction for
  every row `t = 0..420` with 0 mismatches** (421 rows), and the reference-relative
  defect counts at `t = 0, 84, 168, 252, 336, 420` are exactly
  **`11, 67, 123, 179, 235, 291`**, matching the committed values;
- velocity certificates: left interface `-1/2` (cycle `ys = (1,2,6,11)`,
  `period 4`, `displacement -2`), right interface `+2/3` (cycle `ys = (6,11,2)`,
  `period 3`, `displacement +2`);
- charges `Q(0,8) = 8`, `Q(8,0) = 6`, sum `14 = 0 (mod 14)`.

All four declared checks pass (`velocities_match`, `charges_match`,
`diff_counts_match`, `piecewise_exact`).  Status: **independently reproduced**.

## 4. Reproduction theorem (conditional, proved)

**Theorem (domain-level reproduction).**  Fix the rule, the declared vacuum orbit
`(w, p, s)`, the declared ring `N` with `p | N`, the certified interface catalogue
and a rewrite table.  Assume:

- **H1 (orbit and phase formula).**  `w` has minimal spatial period `p`,
  `F_R(w) = shift_s(w)`, `L = p/gcd(p,s)`, and `F_R(B_t^phi) = B_{t+1}^phi` for the
  declared phases/times (checked: 406 checks, 0 failures).
- **H2 (interface certificates).**  Every interface cut of the state is in the
  certified catalogue `(a, b, y)` and satisfies its one-step local certificate on
  the declared patch radius `R` (checked: 1932 states, 0 failures).
- **H3 (separation).**  Every domain of every free-segment state has length at
  least `min_domain_len >= 2*R`, so the patches of distinct cuts are disjoint and
  the local certificates compose.
- **H4 (event coverage).**  Every collision onset state has a certified rewrite
  entry; collision windows are serialised (no second onset inside a window).
- **H5 (caps and observation semantics).**  Ring size, cut count, event count and
  horizon respect the declared caps; row queries are made only at integer times
  outside collision windows.
- **H6 (isolated rewrite certificate).**  For every rewrite entry, the isolated
  patch-ring experiment (the two colliding interfaces at their exact onset
  alignments, middle domain of the onset length) produces the declared
  post-collision state at the declared lag.

Then the simulator's `row_at(t)` equals the direct microscopic CA row bit-for-bit
for every `t` in the declared horizon outside collision windows, and the simulator
performs no lattice update in its prediction path.

**Proof (induction on free segments).**

- *Base.*  The state at `t0` is a declared domain configuration whose row
  reconstruction is exact at `t0` (for the declared configurations this is checked
  by construction: the row is built from the same domain/interfaces).
- *Free segment.*  On a free segment `[t_a, t_b)` no domain shrinks below
  `min_domain_len` (otherwise an onset would have been scheduled by the exact
  collision search).  By H3 the patch of radius `R` around each cut contains no
  other cut, so the piecewise description holds on the whole patch.  By H2 one CA
  step maps the patch of cut `i` onto the patch of the same cut with the declared
  displacement and next alignment; the interior bits are unchanged.  Induction over
  single steps gives `X_t = row_from_configuration(state(t), t)` for every
  `t in [t_a, t_b)`.
- *Event.*  At `t_onset` an enclosed domain reaches `contact_cap`.  By H4/H6 the
  local patch evolution from the onset state equals the isolated patch-ring
  experiment, which becomes the declared outcome at `t_react = t_onset + lag`; by
  the serialisation hypothesis no other onset falls in `[t_onset, t_react)`, so no
  second patch interferes.  The simulator advances all non-participating cuts by
  their certified schedules and installs the outcome, re-establishing the invariant
  at `t_react`.  No row claim is made inside `[t_onset, t_react)`.
- *Queries.*  `row_at` reconstructs the row from the unique free segment, and
  raises `time_inside_collision_window` inside a window.  ∎

**What is *not* claimed.**  The theorem is conditional on H1–H6 and on the declared
catalogue/rewrite table; it is not a classification of Rule 110.  Configurations
outside the catalogue (uncatalogued alignments, defect-rich interfaces, nucleation,
overlapping collisions) raise declarative failures and are never silently simulated
by lattice stepping.

## 5. Experiment 1 — event-driven collision and annihilation (`N = 1120`)

Declared initial row: phase-8 domain on `[281, 330)` inside the phase-0 sea
(canonical cuts `(281, 328)`, alignments `6` and `0`; row SHA-256 recorded).
Trajectory (pure kinematics, no lattice steps):

| quantity | exact value |
|---|---|
| onset time `t_onset` | 905 |
| onset state | left cut `(8 -> 0)` at cell 932, `y = 2`; right cut `(0 -> 8)` at cell 946, `y = 2` |
| vanishing domain | phase 0, length 14 (`= contact_cap`) |
| isolated rewrite certificate | ring `N_iso = 56`, onset positions `[2, 16]`, `lag = 12`, outcome `merge -> phase 8` |
| window | `[905, 917)` (no row claim) |
| events | 1, `rewrite_lookups = 1`, `pair_schedules = 3`, `cut_advances = 1834` |
| final state | uniform vacuum phase 8 (no interfaces) |

**Direct verification** (`T_verify = 2000`): 1989 rows compared outside the window,
**0 mismatches**, first mismatch `null`; the 12 window rows are skipped by
declaration.  **Tail:** after `t_react` the state is a uniform vacuum phase, whose
row is `.phase_row(N, t, 8)`; exact spot checks against direct CA agree at
`t = 2001, 5000, 10000, 50000, 100000` (row hashes recorded).  The tail prediction
is `proved` for all `t >= 917` conditional on the orbit certificate (H1) alone.

## 6. Experiment 2 — sustained multi-interface configuration (`N = 1120`, `T = 10^5`)

Declared configuration: ring `1120`, seven domains with phases
`0, 8, 2, 10, 4, 12, 6` and interfaces at cells
`160, 322, 480, 641, 803, 961, 1109` with certified alignments
`6, 0, 4, 11, 5, 9, 3`; initial domain lengths
`162, 158, 161, 162, 158, 148, 171`.  Every interface has charge
`Q = (b - a) mod 14 = 8`; the total charge is `7 * 8 = 56 = 0 (mod 14)` and the
chain is one of the 23 equal-velocity chains of Section 2.2.  All interfaces move at
`-1/2` with internal period-4 schedules, so the domain lengths oscillate:

| `t mod 4` | domain lengths |
|---:|---|
| 0 | 162, 158, 161, 162, 158, 148, 171 |
| 1 | 162, 157, 158, 162, 161, 148, 172 |
| 2 | 162, 158, 157, 162, 158, 148, 175 |
| 3 | 162, 161, 158, 162, 157, 148, 172 |

**Events: none** (`pair_schedules = 7`, no collisions, no windows) — the schedule is
a *sustained periodic interface schedule*, not a finite prelude plus collision-free
tail: every domain length oscillates forever with period 4.

**Direct verification** (`T_verify = 2000`): 2001 rows compared, **0 mismatches**;
predicted and direct row-series SHA-256 are equal
(`b49344b26d933122e68ebaab09bddebddd7f5b1cbeb6b5b573682d0c7ae2eb6f`).

**Recurrence certificate (exact, unbounded).**

- *Premise:* `X_4 = shift_{-2} X_0` (verified by direct CA at `t = 0,1,2,3`:
  4 checks, 0 failures) and the simulator reproduces the same cut displacement
  (`-2` per 4 steps) with unchanged alignments
  (`simulator_state_recurrence = true`).
- *Induction:* since the rule is radius-one and translation-equivariant,
  `X_{t+4} = F^t(X_4) = F^t(shift_{-2} X_0) = shift_{-2} X_t` for every `t >= 0`.
  This is a single-block exact check, not a bounded scan: it propagates to the whole
  horizon.
- *Conclusion:* the simulator's prediction is exact for every `t` up to the declared
  horizon `T = 10^5`; spot checks against direct CA at
  `t = 3000, 10000, 50000, 100000` all match (row hashes recorded).

Status: `proved` conditional on the declared catalogue certificates (H1–H3).

## 7. Boundary of the clean-interface class: a defect-rich bound slab

A second sustained object shows the *limit* of cut-based simulation.  Starting from
the committed Round-11 `S09` catalogue seed word (parsed as data, hash recorded) on
`N = 560`, the trajectory enters a rigidly translating bound slab (phase-9 slab in a
phase-2 sea) with

- exact rigid motion **`X_{t+30} = shift_{-8} X_t`**: internal period **30**,
  displacement **-8**, velocity **-4/15**, residue condition `D - s*q = 0 (mod 14)`;
- **arc length 104..115**, **slab length 90..102**, two **defect-rich interface
  bands** of width 1..13 whose charges are `(7, 7)` (`sum = 14 = 0 (mod 14)`);
- **not** representable by clean two-phase cuts: at every internal phase the exact
  two-phase piecewise description fails (`clean_cut_representable = false`), i.e.
  the bands carry cells matching *neither* adjacent phase background;
- predicted exactly by a declared co-moving arc/band/slab description:
  701 rows checked, **0 mismatches**, and exact spot checks at
  `t = 5000, 10000, 50000, 100000`.

This is why the sustained configuration of Section 6 must be collision-free: the
only sustained objects with *interacting* defect content found within the declared
caps lie outside the certified clean-interface catalogue, so a cut-based simulator
declines them (`uncatalogued_interface`) instead of guessing.

## 8. Hypothesis violations and negative controls

Seven declarative failure codes are exercised by explicit witnesses
(`results.json["hypothesis_violations"]`, all exact):

| witness | raised code | mechanism |
|---|---|---|
| `w_uncatalogued_interface_alignment` | `uncatalogued_interface` | cut `(0 -> 8)` at `y = 0` has no certified transition |
| `w_uncertified_transition` | `uncertified_transition` | `(8 -> 0)` at `y = 1` is certified but maps to uncertified `y = 5` |
| `w_uncatalogued_collision` | `uncatalogued_collision` | onset key `((0,8), (8,0), y=1, y=6, L=19)` absent from the rewrite table |
| `w_overlapping_collisions` | `overlapping_collisions` | two shrinking phase-0 domains (lengths 80, 80) reach the cap one step apart inside one window |
| `w_ring_alias` | `ring_alias` | ring size 1121 is not a multiple of `p = 14` |
| `w_domain_too_small` | `domain_too_small` | domain length 14 < `min_domain_len = 42` |
| `w_phase_mismatch` | `phase_mismatch` | cut `(0 -> 8)` followed by `(2 -> 0)` |
| `w_domain_nucleation` | (physical witness) | the static Round-11 `S08` defect nucleates a growing phase-2 domain: cells matching only phase 2 grow `6 -> 9 -> 40 -> 80` at `t = 0, 20, 60, 120` and no two-phase cut description exists at any of those times |

Negative controls (`results.json["negative_controls"]`):

- a uniform vacuum state has **no** interfaces and 0 events (trivially periodic);
- flipping one domain bit of the sustained configuration at cell 575 invalidates the
  description: the predicted row no longer matches direct evolution
  (`description_invalidated = true`), showing the hypotheses are load-bearing;
- every uncatalogued configuration is declined rather than guessed: the simulator
  never falls back to lattice simulation (also enforced by a test that monkeypatches
  `core.step_row` to raise and still runs a complete `T = 10^5` simulation).

## 9. Cost accounting (exact counts, coordinates kept separate)

| coordinate | collision witness | sustained ring |
|---|---:|---:|
| ring `N` | 1120 | 1120 |
| declared horizon `T` | 100000 | 100000 |
| hypothetical direct cell-steps `N*T` | 112,000,000 | 112,000,000 |
| direct verification cell-steps (`T_verify = 2000`) | 2,240,000 | 2,240,000 |
| direct verification rows | 2001 | 2001 |
| simulator events | 1 | 0 |
| simulator counters | `pair_schedules 3`, `rewrite_lookups 1`, `cut_advances 1834`, `events 1` | `pair_schedules 7` |

The event loop iterates over **events**, never over the horizon: the counters for
both `T = 10^5` predictions are independent of `T`.  No scalar "complexity" is
claimed; the coordinates (cell-steps, interface operations, events, table entries)
are reported separately.

## 10. Limitations and next step

- Everything is conditional on the declared caps and the one-step local
  certificate; the catalogue is a *local* statement (patch radius 20, `|d| <= 3`).
- `min_domain_len = 42` is a conservative separation cap; configurations with
  shorter domains are declined even when they would be exactly predictable.
- Only pure-shift vacuum orbits are handled; Rule-110 temporal-cycle backgrounds
  (and Rule 54's temporal-cycle ether) are out of scope, as are rules without a
  pure-shift orbit.
- The sustained configuration of Section 6 is collision-free; within the declared
  caps no *collision-recurrent* clean-interface configuration exists (Section 2.2)
  and no sustained *interacting* configuration was found outside the defect-rich
  class.  The exact obstruction is reported as a result.
- Next step: extend the interface species to defect-rich bands with declared
  internal phase cycles (as in `objects.py`) and search for periodic collision
  cycles among them under a declared occurrence cap; and re-run the collapse/
  obstruction question for a rule with genuine soliton collisions (e.g. Rule 54 on
  its temporal-cycle ether) where the pure-shift hypothesis fails by construction.
