# Round-14 lane B1 — perturbation, autonomous repair and resource recruitment

Operational exact finite-cap experiments on declared cellular-automaton
constructs.  This lane owns `experiments/round14_perturbation/` and
`tests/test_round14_perturbation.py` only.  No sibling-lane code is imported:
committed Stage-A, Round-13 and competitive-organization JSON artifacts are
parsed as read-only data with recorded SHA-256 provenance.

All statements are finite-cap exact Boolean/integer/finite-state results.  No
biological-agency, actual-life, physical-constant, completed-theory or
quantum/SR/physics claim is made.  "Organization", "repair", "recruitment" and
"maintenance" are operational terms under the definitions below.

## 1. Conventions (fixed by the lane)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell 0 is leftmost; neighbours `(i-1,i+1 mod N)`.
- **Open line/window:** cells `0..N-1`; outside neighbour bits each step are the
  declared pure-shift background bits at cells `-1` and `N` at time `t`
  (exact infinite-background padding).  No perturbation is injected outside the
  window; a perturbation whose defect support reaches cell `0` or `N-1` is
  flagged (`window_boundary_touched`) because the declared background padding
  truncates any outward propagation there.
- **Shift:** `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right for `s>0`).
- **Background/ether:** primitive word `w` of minimal spatial period `p` with
  exact `F_R(w) = shift_s(w)`; temporal period `L = p/gcd(p,s)` (1 if `s=0`);
  row at time `t`, phase `phi`: `B_t[i] = w[(i-s*t-phi) mod p]`.  Both raw
  `s in 0..p-1` and a signed representative are reported.
- **Defect set:** `D_t = {i : X_t[i] != B_t[i]}` relative to the declared
  background phase.
- **Interface detector (Rule 54):** declared sharp-window detector.  A cut `c`
  is a candidate interface iff the cyclic left window `[c-w,c)` matches a
  unique background phase `phi_L` and the cyclic right window `[c,c+w)` matches
  a unique phase `phi_R != phi_L`; consecutive candidates with gap `<= w` and
  the same phase pair collapse into one cluster; cluster charge is
  `(phi_R - phi_L) mod p`.  The declared window is `w = 10` for Rule 54; the
  detector is exact for that declared window and is reported as a detector, not
  an intrinsic segmentation.
- **Target classes (declared per construct):**
  - Rule-110 glider line: defect set equals the reference defect set at the
    same time translated by a multiple of the background period `p=14`
    (`k in {-14, 0, +14}`); `restored_exact` additionally requires equality
    with the reference row at the same time.
  - Rule-110 glider ring: spatial-translation orbit of the three canonical
    cycle phases of the reference ring trajectory (`R_{t+3} = shift_2(R_t)`).
  - Rule-184 car line/ring: exactly one particle (defect count 1).
  - Rule-184 alternating wall ring: relative to `B_t`, defect is one contiguous
    cyclic interval of length `min(10+2t, 80)` (reference reaches the opposite
    alternating phase at `t=35` and is then on its period-2 cycle).
  - Rule-54 organization ring: spatial-translation and temporal-cycle-phase
    gauge orbit of the 250 certified cycle rows of the 5-wall organization.
  - Rule-232 all-ones ring (off-panel control): all-ones row.
- **Restoration/repair predicates.**  `identical_no_effect` (operation did not
  change the reference row) and `initial_class_member` (operation left the row
  in the target class at the operation time) are recorded separately and are
  **never** counted as repair.  A strict repair/restoration requires
  `t > t_start` with `restored_exact` (same row, same time) or `restored_class`
  (declared gauge target class).  `annihilated_to_background`,
  `decayed_to_background`, `bounded_other`, `spreading`, `other_cycle` and
  `cap_no_cycle` are separate outcome classes.
- **Recruitment predicates.**  Two operational notions are kept separate:
  1. *uptake with maintenance*: an exogenous token is injected into a declared
     construct and the trajectory returns to the original target class strictly
     after injection, without the defect support touching a declared open-window
     boundary;
  2. *growth recruitment*: an exogenous phase droplet is injected into the
     Rule-54 background/organization sector and the trajectory enters an exact
     canonical cycle whose **maximum** detected interface inventory equals the
     constructed wall count, has a unique charge multiset, contains the
     injected charge, preserves the original `{Q1,Q4}` vocabulary and has more
     components than the 5-wall baseline (5 -> 7 -> 9).
- **Arithmetic:** exact integer/Boolean/finite-state enumeration and SHA-256
  over deterministic ASCII; no floating point, no RNG, no wall-clock dependence.

## 2. Declared panel and constructs (`constructs.py`, `CAPS`)

Panel rules (13): `110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102`.
Constructs (8):

| construct | rule | geometry | background | initial organisation/defect | horizon / caps |
|---|---|---|---|---|---|
| `r110_glider_line` | 110 | open line 600 | `00010011011111` p=14 s=10 (signed -4), phi=0 | defects `{152,154,155}`, mode width cap 7 | ref 90, perturb 60 |
| `r110_glider_ring` | 110 | ring 602 (43*14) | same ether | same 3 defects on ring | ref 120, exact-cycle cap 1000 |
| `r110_interface_pair_ring` | 110 | ring 1120 (80*14) | same ether | interval `[281,302)` shifted by phase delta 8 | ref 120, two-domain arc target |
| `r184_car_line` | 184 | open line 160 | `0` p=1 s=0 | single particle at 20, mode width cap 6 | 60 |
| `r184_car_ring` | 184 | ring 160 | `0` | single particle at 20 | 80 |
| `r184_alternating_wall_ring` | 184 | ring 80 | `01` p=2 s=1 | interval `[30,40)` flipped from background | ref 120, cycle transient 35 period 2 |
| `r54_interface_org_ring` | 54 | ring 320 | `00010111` p=8 s=5 (signed -3) | walls `[(40,4),(96,1),(152,1),(208,1),(248,1)]`, anchor phase 4 | ref 1000, exact recurrence period 250 shift 238 |
| `r232_all_ones_ring` (off-panel) | 232 | ring 16 | `1` p=1 s=0 | all ones | 4 |

Control-rule backgrounds (`panel_controls`): natural uniform vacuums `0` for
Rules 0, 60, 90, 102, 170, 204 and `1` for Rule 255; for nonlinear Rules 30, 45,
22 a declared census selection policy over pure-shift words `p <= 8` (maximize
`p`, then `L`, then lexicographically smallest canonical rotation) selects
`00111` (30, p=5, s=3), `00010111` (45, p=8, s=6) and `0001011` (22, p=7, s=4).
Control rings have size `p * ceil(48/p)` (48, 50, 49, 48 for p=1,5,7,8) and
horizon 24; no organization construct is declared on control rules.

## 3. Algorithms and exact certificates

- **Bitwise ECA primitives** (`core.py`) are checked against independent
  tuple/list implementations on rings and lines; the two paths agree exactly
  (see control-lemma and test checks).
- **Backgrounds:** every declared background is certified by exact
  `F_R(w) = shift_s(w)` on the period-`p` ring (`pure_shift_certificate`).
  Phase formula rows are built directly and cached only as an exact
  optimisation (cache key includes word, shift, time, width, phase).
- **Exact ring cycles:** `find_exact_cycle` iterates until exact row repeat or
  declared horizon; `find_canonical_cycle` keys on the minimal integer cyclic
  rotation and separately finds the exact translation shift between the cycle
  start and the repeated row.  For Rule 110 ring 602 the exact cycle period is
  `903 = 3*301` and the canonical cycle has period 3 with shift 2 (the
  relation `R_{t+3} = shift_2(R_t)` holds for the reference).
- **Rule-54 reference certificate:** initial row SHA-256
  `8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6`
  (matches committed Round-12/A5 witness) and `t=250` row SHA-256
  `9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b`;
  751 exact recurrence checks `rows[t+250] == shift_238(rows[t])` with 0
  failures; all 1001 reference rows `t=0..1000` lie in the 80,000-row
  translation-orbit target set of the 250 cycle rows.
- **Closed forms:** Rule-110 glider line at block times `t=3n` has
  `D_{3n} = shift_{2n}(D_0)`: 31 block times, 18,600 cell comparisons, 0
  mismatches.  Rule-184 car line has `D_t = shift_t(D_0)`: 61 times, 9,760
  comparisons, 0 mismatches.
- **Fast interface detector** (`core.interface_clusters`) uses bit-parallel
  window masks; it is tested equal to an independent naive window scan on
  reference and injected rows.
- **Pair-construction wall inventory:** Rule-54 phase-domain rows are built
  from a declared cyclic `(cut, phase)` pair list; a droplet injection replaces
  a segment by phase `phi+charge`, creating two walls whose charges sum to 0
  mod `p`.  The constructed wall count and charge multiset are recorded before
  evolution and compared with the canonical-cycle maximum detected inventory.

## 4. Exact evidence

### 4.1 Baseline reproduction (Round-13 committed scan, A4 bench)

- Rule-110 glider line, cells `150..157`, horizon 60, mode cap 7: outcomes
  `7 spreading, 1 annihilates (cell 157), 0 identical trajectory`; per-cell
  exact match 8/8 with Round-13 committed data and 8/8 with A4 bench named
  construct.
- Rule-184 car line, cells `17..23`, horizon 60, mode cap 6:
  `1 annihilates (cell 20), 6 bounded_other, 0 restored to single-particle
  mode`; per-cell exact match 7/7 with Round-13 and 7/7 with A4 bench.
- Both committed artifacts and all Stage-A result files are parsed as data
  with SHA-256 recorded in `manifest.json`/`results.json` provenance.

### 4.2 Autonomous restoration and perturbation families

- **Rule-110 glider line, extended single cells `142..168` (27 cells, horizon
  60):** 3 `restored_exact` (cells `143` at t=12, `166` at t=3, `168` at t=13),
  3 `annihilated_to_background`, 21 `spreading`, 0 inside the original
  `150..157` support window.  Thus the Round-13 b0/8 support-window result is
  preserved and extended: the single-cell restoration basin is non-empty
  outside that window.
- **Rule-110 glider line, full declared window `0..599` (600 cells, horizon
  60):** 204 `restored_exact`, 391 `spreading`, 5 `annihilated_to_background`;
  197 restored trajectories never touch cell 0 or 599 (unflagged), 7 touch a
  declared window boundary (`0,3,4,11,597,598,599`) and are flagged as
  boundary absorption; within the conservative 480-cell interior causal cone
  `[60,539]` (distance to both boundaries > horizon): 160 `restored_exact`,
  315 `spreading`, 5 `annihilated_to_background`.
- **Rule-110 glider line multi-bit/region/timed:** 66/66 two-bit flips of
  window `148..159` give 11 annihilated and 55 spreading, 0 restored; 20 triples
  of core `151..156` give 1 restored_exact, 4 annihilated, 15 spreading; 36
  declared region flip/erase operations around the support give 3 restored_exact,
  10 identical_no_effect (regions that miss all defect cells), 7 annihilated,
  16 spreading; 10 timed comoving single-defect flips give 10 spreading; 10
  timed fixed-cell-155 flips give 1 restored_exact and 9 spreading.
- **Rule-110 glider ring 602:** exact cycle period 903, canonical period 3 shift
  2.  Full 602-cell single-bit scan horizon 120: 280 `restored_exact`, 314
  `cap_no_cycle`, 8 `decayed_to_background`; 7 component operations (delete
  defect cells, erase/flip region, move defects by +14 gauge and +7 break-phase)
  and 6 timed leftmost-defect flips are reported in `results.json`.
- **Rule-110 two-interface separating pair ring 1120:** initial row SHA-256
  `08ac3fb98e9fdc97bb43fd29222ae5dc08cfbb3a8ce25f4b07eb97e0635e7bbe`
  matches the committed Round-13 ring-1120 witness; diff counts at declared
  sample times `0,84,120` are `11,67,91` (t=0,84 match committed `11,67`).
  Target class is the exact two-domain cyclic-arc predicate with phase delta 8
  (including the cut-slack window).  13 declared single-cell flips give 6
  strict restorations (5 restored_class + 1 restored_exact), 4
  initial_class_member and 3 cap_no_cycle; 6 region/component operations give
  1 restored_class, 4 initial_class_member and 1 cap; 5 timed flips at cell 281
  give 1 restored_exact, 1 initial_class_member and 3 cap.
- **Rule-184 car:** line extended `14..30` (17 cells, horizon 60) gives 0
  restored, 1 annihilated, 10 bounded_other, 6 spreading; ring 160 full
  160-cell scan horizon 80 gives 0 restored, 1 `decayed_to_background` (flip
  cell 20 removes the car), 1 `other_cycle` (flip cell 100 gives the opposite
  two-car configuration, exact period 80), 158 `cap_no_cycle`.  Rule-184
  particle-number conservation is checked on all ring states widths 1..8 (510
  checks/rule total in lemmas) and on all 160 scan trajectories over 80 steps
  (12,960 step-checks, 0 failures).  Component deletion and region damage
  change particle number and never return to the one-particle class.
- **Rule-184 alternating wall ring 80:** reference piecewise form verified for
  20 steps; exact finite-ring cycle transient 35, period 2 (pure alternating
  background).  All 80 single-cell flips and 14 timed flips enter `other_cycle`
  within horizon 120; 5 component/domain operations are reported; none restore
  the declared two-domain class.  This is a decaying-wall negative control, not
  a self-maintaining organization.
- **Rule-54 organization ring 320:** full 320-cell single-bit scan horizon 1000
  gives 3 restored cells `[39,41,43]` (cells 39 and 41 `restored_exact` at
  t=2 and t=4; cell 43 `restored_class` at t=1 with spatial shift 1, cycle
  phase 4); 301 `cap_no_cycle`, 16 `other_cycle`.  The 44 region/wall operations
  give 2 strict restored (with 1 additional initial class member, 10 identical
  no-effect, 3 other_cycle, 28 cap); 16 timed single-cell flips at cells
  `39,100` and times `0,50,...,350` give 1 restored_exact, 1 other_cycle and 14
  cap; 13 explicit component/damage operations give 0 repaired, 2 initial
  class members, 1 decayed to background (erase all walls), 10 cap.
- **Rule-232 all-ones ring 16 (off-panel positive control):** all 16
  single-cell holes repair at t=1; all 16 adjacent pair holes are stable
  (`other_cycle`); all 12 block holes (lengths 2,3,4 at 4 starts) are stable;
  3/3 non-adjacent two-hole samples repair.  This separates single-hole repair
  from larger damage and is explicitly not a panel claim.

### 4.3 Resource recruitment

- **Rule-54 organization (window 10 detector):** baseline cycle period 250
  shift 238; 250-row inventory count distribution `{3:48, 4:16, 5:186}`, free
  count 5 with unique multiset `{Q1:4, Q4:1}`, 4 interaction episodes
  `[36,51], [81,96], [126,141], [157,172]` (exact match to committed
  competitive-org window-10 data).  Charge scan q=1..7 at pos 280, length 8:
  only q=4 enters a cycle (period 252, shift 240, 7 interfaces, unique maximum
  multiset `{Q1:4, Q4:3}` -> strict `recruited=True`); q=1,2,3,5,6,7 are
  `cap_no_cycle` at horizon 1500.  Position/length sweep q=4 at positions
  `[100,280,300]`, lengths `[4,8,12]`: 6/9 enter the period-252 shift-240
  cycle (all lengths 8 and 12; length 4 all cap); strict recruitment is 3/9
  (length 8 only) because length-12 injections create narrow domains where the
  declared 10-window detector sees a maximum of 8 clusters instead of the
  constructed 7 (recorded detector-aliasing obstruction).  Iterated second
  q=4 injection at positions `[100,20]` gives both cycles period 254 shift 242,
  9 interfaces, unique multiset `{Q1:4, Q4:5}` -> recruited.  Isolated q=4
  droplet on pure background is a 2-wall `{Q4:2}` period-2 resource cycle,
  not recruited (no original organization components).
- **Rule-184 car ring:** 7 exogenous token cases (positions 60,100,140; lengths
  1,2,3): particle count stays constant `1+k`, 0 target-class hits, 0 recruited
  (exact conservation obstruction).  Open-line boundary tokens at cells 158,159
  leave the window and restore the single-car class at t=2,t=1, but are flagged
  boundary-touched and counted as 0 recruitment (no net uptake/components).
- **Rule-110 glider line:** 8 declared token cases (positions 160,165,170,140,
  145; timed pos165 at t=15; boundary 0,599): 1 interior uptake-with-maintenance
  at pos140 (restored exact at t=13, no boundary touch); pos0 and pos599
  restore only after touching the declared window boundary and are excluded;
  the other 5 spread.  Counts: 1/8 recruited under the declared strict predicate.
- **Rule-110 interface pair tokens:** 3 declared single-bit injections: cut
  cell 281 is `initial_class_member` (not counted), interior cell 560 and
  background cell 900 return to the exact reference two-domain row at t=13 and
  t=83 respectively (2/3 uptake-with-maintenance; no component growth and no
  boundary flag on the ring).  The return is due to ether absorption of an
  isolated single-bit defect far from/inside the domains, not token
  incorporation into a new component.
- **Vacuity/controls:** Rules 0 and 255 absorb the injected ring-16 pattern to
  the uniform row in one step (both absorbed, 0 recruited; exhaustive widths
  1..6 over all 126 states per rule gives 252 checks, 0 failures).  Rule 90
  single-seed ring-48 resource spreads with spans `2t+1` (t=0..11) and is not
  recruited; line-90 Lucas counts `2^popcount(t)` match 21/21 checks.

### 4.4 Panel control probes and exact lemmas

- Rules 0 and 255: 4/4 probes absorbed to background in 1 step.  Rule 204:
  4/4 bounded persistent defects (identity rule; flip count preserved).
  Rule 170: 4/4 bounded persistent defects (left shift; two-bit wrap defect
  has circular span 2, linear span 48 due to ring wrap, hence circular metric
  is declared).  Rules 30, 45, 22, 90, 60, 102: 4/4 probes spread on the
  declared backgrounds.
- Control lemmas (16 checks, 0 failures): local truth-table identities for
  Rules 0/255/90/170/204/184; exhaustive Rule-0/255 absorption widths 1..6
  (252 checks); ring identities for 170/204/90 and Rule-184 bit-count
  conservation on all rings widths 1..8 (2,040 checks); Rule-90 Lucas counts
  (21 checks); Rule-30 spans `2t+1` (31 checks); unperturbed reference
  trajectories satisfy declared target classes (1,602 rows); empty
  perturbation is never counted as repair (7 constructs); Rule-54 recurrence
  751 checks and 1,001 target-set membership rows; glider ring exact cycle
  903; car ring popcount conservation across full scan (12,960 checks).

### 4.5 Cross-lane comparisons and provenance

Parsed as data only, with SHA-256 and byte size in `manifest.json`:
`experiments/round13_cybernetics/data/results.json`,
`experiments/round14_org_formalism/data/results.json`,
`experiments/round14_org_discovery/data/results.json`,
`experiments/round14_panel_org/data/results.json`,
`experiments/round14_bench/data/results.json`,
`experiments/round14_competitive_org/data/results.json`.

- **Round-13 cybernetics:** exact per-cell reproduction of the 8-cell glider
  (`7 spreading, 1 annihilates`) and 7-cell car (`6 bounded_other, 1 annihilates`)
  scans; negative controls `single_bit_perturbations_restore_modes = 0/0`
  reproduced in the support window, while B1's extended scan finds a non-empty
  restoration basin outside that window.
- **A4 bench:** named glider/car closed-form and perturbation counts match
  cell-by-cell; A4 proxy counts are over a different species/cell/horizon panel
  and are recorded as contextual data, not conflated with B1 construct counts.
- **A1 org formalism:** B1 independently realizes the A1 Rule-184 car
  `PERSIST=True, PERTURB_RECOVER=False, REPAIR=False` pattern and the Rule-232
  all-ones repair separation (single hole repairs, adjacent pair/block does not).
- **A2 org discovery:** B1 does not reclassify Stage-A algebraic/dynamical
  organization classes; it adds perturbation/repair/recruitment evidence on
  explicitly declared constructs.
- **A3 panel org:** Stage-A panel candidate count remains 0; A3's Rule-184
  zero-recovery matches B1; Rule-54 differences are due to A3's 20-step
  single-species probes vs B1's ring-320 organization cycle-target scan and are
  recorded explicitly as declared-construct differences, not contradictions.
- **A5 competitive org (independent same-construct overlap):** exact matches of
  initial/x250 row hashes, recurrence period 250 shift 238, single-cell restored
  cells `[39,41,43]` (2 exact + 1 gauge), matched-region counts (2 dynamic: 1
  exact + 1 class; 1 initial gauge), recruitment cycle periods `[250,252,254]`,
  shifts `[238,240,242]`, interface counts `[5,7,9]`, all 9 position-length
  seed hashes and both iterated seed hashes (11/11).

## 5. Results summary and checks

`python3 -m experiments.round14_perturbation.run_all` is deterministic and
writes `data/results.json` and `manifest.json`.  The results document contains
82 lane checks in 8 sections (including the 16 control-lemma checks) with 0
failures; counts are recorded under `counts` (2,220
perturbation outcome entries including the full 600-cell/602-cell scans, 112
damage-repair operations, 42 recruitment cases, 40 panel-control probes,
15 baseline reproduction tests).

## 6. Limitations and open scope

- All results are bounded by declared rules, backgrounds, constructs, windows,
  horizons and target classes; bounded scans never prove asymptotic absence.
- Open-window line perturbations that touch cell `0` or `N-1` are flagged; their
  returns are boundary absorption, not interior repair claims.  The interior
  causal cone `[60,539]` is the conservative unambiguous subset of the glider
  line scan.
- Restoration is target-class/gauge-relative; `initial_class_member` and
  `identical_no_effect` are excluded from repair counts.  The Rule-110
  two-domain pair target class includes its cut-slack window, so some declared
  flips are initial/restored class gauge events, and token uptake returns to
  the class via ether absorption rather than component growth.
- Rule-54 interface inventory is detector-window-relative (`w=10`); narrow
  length-12 recruited domains exhibit detector aliasing (max clusters 8 vs
  constructed 7 walls) and are recorded as cycles found but not strict-recruited.
- The Rule-54 q=4 growth recruitment is exogenous resource uptake into larger
  persistent cycles, not self-reproduction and not evidence that the
  organization creates its own resource.
- The Rule-232 repair-positive witness is a homogeneous ring-16 off-panel
  control, not a localized-complexity or biological-maintenance witness.
- Whether a declared panel rule contains a localized composite organization
  that is both perturbation-restoring and resource-recruiting under larger caps
  or other backgrounds remains open (conjectural; no bounded scan excludes it).

## 7. Next step

Hand the exact outcome tables, target-class predicates, conservation
obstructions and the Rule-54 detector-aliasing witness to the Stage-C
adversarial lanes; candidate construction target: a non-homogeneous localized
organization with both a non-empty interior restoration basin and a verified
uptake-with-maintenance resource channel under declared finite caps.
