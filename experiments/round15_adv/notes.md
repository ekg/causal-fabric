# Round-15 Stage-C lane C1: adversarial replication (`round15_adv`)

Owner: `round15-homeostasis-adv` · round 15 · command
`python3 -m experiments.round15_adv.run_all` · test command
`python3 -m pytest -q tests/test_round15_adv.py`.

## 1. Scope and independence

This lane independently re-derives and attacks the merged Round-15 results using
fresh, non-importing code. It owns only `experiments/round15_adv/` and
`tests/test_round15_adv.py`.

- Target lane outputs are read only as JSON/TSV **data**; the SHA-256 and byte
  count of every parsed file are recorded in `provenance` in
  `data/results.json`.
- No sibling-lane module is imported. `run_all.py` performs an AST audit over
  `core.py` and `run_all.py` proving that only Python standard-library modules
  and `experiments.round15_adv` appear in import nodes.
- Every quantity is recomputed from the declared microscopic definitions (ECA
  local rule, Rule-54 temporal-cycle background, free M/P kinematics, the
  declared 4-state radius-3 construct, the A1/A4/B3 finitary truth tables, the
  A3 structural identities, the B2 period-50 schedule). Hash recipes and
  enumeration orders are re-declared from the target declarations; only
  aggregate fields already committed by a target lane are used as comparison
  values, never as inputs to a computation.
- No file outside `experiments/round15_adv/` and `tests/test_round15_adv.py`
  is modified. No code, result, claim, or proof file of another lane is edited.

## 2. What was replicated (field-by-field)

Each comparison is a `Ledger` entry (`lane`, `field`, `adv`, `target`,
`match`) recorded in `data/results.json` under `field_crosscheck.all_items`.
The summary is 100% matched; see §7 for the full ledger and §8 for the
discrepancies (which are convention/taxonomy qualifications, not failed
field checks).

- **A1 `homeo_formalism`** — 256 assignments of the 8 base atoms under the 3
  definitional axioms: 142 admissible / 114 inadmissible; 21 valid implications
  and 135 non-implications over 13 predicates (all 156 ordered pairs compared
  including exact countermodel counts); 59-entry headline ledger: 27 valid,
  32 invalid with 32/32 covered by the 11 recorded concrete models; derived
  formulas and axiom consistency for all 11 concrete vectors; 20-axiom census;
  exact Rule-54/N=7 uptake probe (`delta_table`, `response_table`,
  `categories`, `reg_internal`); exact Rule-170/N=8 gauge-witness rows,
  pure-shift background, defect positions, translation commutation and
  intervention sensitivity; intervention-vocabulary and formalism-section
  checks.
- **A2 `rule54_thermostat`** — background `F(B_t)=B_(t+1)` (4/4),
  `B_(t+4)=B_t` (4/4), `p=4`, `L=4`, `F(1000)=1101` not a rotation of `1000`
  (`s=null`); catalog `A_2..A_12` (11/11 row and key SHA-256, periods,
  `start_t`, component/defect counts, 14 named classes); growth
  `A_n + safe M/P -> A_(n+1)` 255/255; safe-anchor uptake 1040/1040 raw-orbit
  and 1040/1040 framed-aligned; component deletion across orders 2..12 and
  phases 0..3: 308 deletions, 108 raw-orbit restored, 108 framed-aligned, all
  108 interior, 0 boundary; safe-anchor capacity curve for orders 2..38 with
  full anchor counts; 18 raw-orbit alias pairs; repeated safe supply
  `A4 -> A32` (M, 28 rounds, 224 steps, 17,920 cell-steps, SHA `7fefd566…`),
  `A4 -> A33` (P, 29 rounds, 987 steps, 78,960 cell-steps, SHA `20b3b4fb…`),
  `A4 -> A32` (alternating M,P, 28 rounds, 588 steps, 47,040 cell-steps, SHA
  `46ffbfe3…`); simultaneous safe-prefix rows (29/29 expected outcomes);
  conditional-gating pair scan (3,160 pairs per order/phase): framed gated
  counts 2,2,4,4 for (A5 p0, A5 p2, A6 p0, A6 p2), 0 raw-only, plus exact
  recomputation of the four recorded non-gauge A6 witnesses; down-regulation
  token obstructions (3,480 tokens, 0 witnesses).
- **A6 `competitive_thermostat`** — 22 named classes (A_2..A_20 + M/P/BG),
  A_2..A_12 row/key SHA + `start_t`; safe uptake 1122/1122; A4 component
  damage phase totals 118/118, 58/115, 118/118, 58/115 (352/466) with
  per-component/per-species anchor and success counts; fixed-channel supply
  grows A5..A14 in 10/10 rounds for both species; localized refusal scan:
  24 localized period-4 classes (7 A-family, 17 other) and 2,541 safe
  injections = 2,485 growth + 56 other non-growth + 0 same-order refusals +
  0 capped, with all 7 candidate labels matched by recomputed cycle-key SHAs.
- **Construct 4-state radius-3** — exhaustive 16,384-entry rule-table
  SHA-256 `3b78b8f7…`, output counts `{0:8015,1:4785,2:1792,3:1792}`;
  all-zero background fixed on rings 16/24/32/40; target words and stability;
  free M/P ballistic motion 576/576; translation covariance 25/25; ablation
  battery full 5/5, no_refusal 3/5, no_repair 4/5, no_hole_fill 4/5,
  no_shedding 4/5, radius2 2/5 (each of 5 property booleans matched);
  property 1 7×3 state-action outcome census (21 rows); property 2 21-row
  damage×supply table, 24/24 interior restorations, 48/48 P-boundary and
  48/48 M-boundary restorations, adjacent-double-delete obstruction 3/3 not
  restored; property 3 excess batches k=1,2,4,8 (P and M), mixed k=3,
  160-step continuous supply, shedding lengths 4..8 in exactly L-3 steps with
  exact trajectory SHAs, ring scaling 16/24/32/40; property 4 alternating
  T=200 (10/10 intact, 117 injections, SHA `3ae11a94…`), combined T=240
  (12/12 intact, 6/6 recoveries, 83 injections), periodic boundary repair
  12/12 with recovery steps `[7,6,6,5,5,4,4,3,3,2,2,1]`, ring-scaling
  persistence; radius-2 sensor collision and P-only subautomaton closure.
- **A3 `panel_homeostasis`** — all 15 declared primary pure-shift backgrounds
  verified exactly (word minimal period `p`, raw/ signed shift `s`, `L`) and
  every scanned background entry verified as a pure-shift orbit; panel
  category counts non_regulating 9 / persistent_only 5 / unresolved 1 /
  externally_controlled_only 0 / endogenous_homeostatic_candidate 0; construct
  category counts 39 persistent_only + 3 unresolved (42 panel constructs)
  plus the declared Rule-54 A4 externally_controlled_only; 41 species, 1,118
  seeds tested, 318 accepted, 79 backgrounds; structural lemmas (Rules 0/255
  collapse 510/510 each, Rule 8 nilpotence and no-adjacent-ones 510/510,
  Rule 184 local identity 8/8 and popcount conservation 510/510, Rule 90
  affine ring identity 510/510 and Lucas open-line support/span 33/33,
  Rules 170/204 rigid identities 510/510 each, Rule 232 majority 8/8 and
  single-cell healing 32/32 plus stable 3-cell block); A4 fixed-phase readout
  flip witness `[4,43,36,75]`.
- **A4 `minimal_conditions` + B3 `cybernetic` (shared scans)** — exhaustive
  requisite-variety scan of all 5,050 Boolean tables (|D| 1..4, |U| 1..3):
  2,126 with an empty admissible set, 2,924 admitting a regulator, `tau`
  histogram `{1:994, 2:1792, 3:138}`, 22,964 valid policies, 100% agreement
  of `tau` with minimum sensor cells and minimum distinct actions, 66
  pairwise-compatible-but-jointly-empty (Helly-failure) tables; good-regulator
  partition scan: 25,185 good partitions, 5,773 faithful partitions, 19,412
  good-but-not-faithful, 994 constant-regulator tables; minimal 3-state
  thermostat: 5 partitions × 22 memoryless policies = 4 valid policies
  (`[[0],[1,2]]`, `[[0,2],[1]]`, and two on the identity partition), minimum
  2 sensor values and 2 actions, polarity 4/4 valid with required polarity
  and 0 wrong-polarity, single-action restrictions 0/5 each, action-independent
  dynamics 0 valid; requisite-variety plant witness 4/22 valid, min sensor 2,
  single-action restrictions 0/5 each; memory-necessity plant: declared coarse
  partition 0/4 memoryless, all 256 two-state Mealy controllers with exactly
  8 valid, 5-partition memoryless scan, refinement making memoryless work with
  2 cells; obstruction certificates (conservation 8 checks, 94 policies 0
  valid, controlled reachable `{q1a,q1b}`; monotonicity 8 monotone + 6 forced
  growth checks, 94 policies 0 valid; universal ejection 3 action checks,
  57 policies 0 valid; transitive reset 18 reset checks, 22 policies 0 valid;
  actuator authority 6 policies 0 valid; Rule 184 conservation over 4,096
  ring states, 0 violations, 12/12 flips change popcount).
- **B3 `cybernetic`** — truth table over 4,096 assignments of 12 base atoms
  under 7 semantic axioms: 1,020 admissible / 3,076 inadmissible; 306 ordered
  predicate pairs = 36 valid implications + 270 non-implications (set equality
  plus recorded countermodel validity); 44-entry headline ledger: 23 valid,
  21 invalid covered 21/21 by the 10 concrete models; panel background match
  15/15 and category map; Rule-54 `A_2..A_12` catalog match, safe uptake
  286/286 (orders 2..6, phases 0,2, M/P) and component deletion 5/30 with
  0/24 boundary restorations (see discrepancy D1).
- **A5 `bench`** — 2,482 checks / 0 failures = 2,423 held-out checks / 0
  failures + other summaries; independently recomputed held-out components:
  600 primitive bitwise-vs-tuple checks, 8 Rule-54 background checks, 40
  ring-size replays (rings 16,20,24,32,40,48,80,120), 11 panel alternate-width
  replays, 18 FSM transition-table rows, 216 exhaustive two-step checks, 1,530
  panel conservation checks; 23 separated cost coordinates, no combined
  scalar; Rule-54 single-cell map (33 target-class cells, all in background,
  0 in defect components; outcomes A3:4, A4:33, A5:4, A6:30, A7:1, OTHER:8);
  all 12 bench panel pure-shift backgrounds verified; classification string.
- **B1 `regulatory_mechanisms`** — Rule-54 ANF `f(l,c,h) = h XOR c XOR l XOR
  l*h`, local table SHA `e8d29706…`; ANF-vs-naive stepper 434/434; construct
  16,384 rule-table SHA; 18-category reduced control table (category counts,
  entries, SHA `0913581c…`); 7×3 state-action outcome counts
  `{NOT_RESTORED:5, REFUSAL_OR_STABLE_AT_SETPOINT:3, RESTORED_TO_SETPOINT:7,
  SHED_TO_SETPOINT:6}`; event-sparse alternating prediction at T=2000:
  31,001 sparse-window evaluations vs 48,000 direct cell evaluations, 1,167
  injections, 100/100 intact checkpoints, max S-run 3, rows identical to
  direct, trajectory SHA `2a557511…`, per-category event counts; T=400
  trajectory SHA and sparse count; 9 obstructions present with evidence.
- **B2 `sustained_homeostasis`** — declared period-50 schedule (9 events,
  33 active transient rows, 11 resources per block: 6 P + 5 M, 4 damage writes,
  disjoint windows, ON phases `{4,9,13,17,22,35,42}`); direct T=100,000 run:
  100,001 rows, SHA `bf84c0d3…`, `X_50 = X_0`, 99,951/99,951 recurrence
  checks, 2,000/2,000 block boundaries at phase 49 in the target class,
  34,000 target rows, max S-run 4 only at the declared `overgrowth_add`
  rows (excess-batch rows max 3, 12 rows checked); event-driven prediction
  using only the period-50 reduction, base target and certified local event
  patch table: 0/100,001 row mismatches, 2,501/2,501 prefix rows, 14/14
  declared spots, base-block prediction SHA = direct SHA `006bb2c6…`,
  66,001 event-patch lookups, 34,000 baseline rows, 0 lattice steps, 1,00001
  period reductions, 18,001 inclusive event starts, 22,000 resource writes,
  8,000/8,001 damage writes; internal-state-conditioned probes (intact P/M
  refusal in 2 steps, left-boundary P repair in 3 steps, right-boundary M
  repair in 2 steps, exact trajectory SHAs); negative controls: no-resource
  maintenance fails (2 target rows, 0 block-boundary hits, SHA `ad74f2ca…`),
  external forced actuator restores target with 4,000 external writes
  (SHA `994ccd95…`, exogenous), out-of-target ≤1-S deletions 15/15 not
  restored (max S count 1, final S count 0), continuous 4-channel excess
  supply over 100,000 steps keeps organization intact on 100,001/100,001
  rows with max S-run 3 and final 12 resources (SHA `0aa53bf4…`).
- **B4 `Round15.lean` (file-level only)** — imports `["Contextual"]`,
  44 public theorems, 12 private theorems, 2 private `def`s, zero `sorry` /
  `admit` / `sorryAx` tokens outside comments; file SHA-256 recorded. This
  lane does **not** compile Lean (read-only file verification). The committed
  `tests/test_round15_lean.py` remains the compile-level certification of the
  same file; no target module was imported.

## 3. Verification of the "headline" numbers requested for this lane

| Lane | Required numbers | Independent recomputation |
|---|---|---|
| A1 | 20 axioms, 256 → 142/21/135, 32/32 covered | exact |
| A2/A6 | 1040/1040, 1122/1122, 108/308, 118/118 vs 58/115, A4→A32/A33, gating 2/2/4/4 | exact |
| Construct | 16,384 table SHA, 5/5, 3/5, 4/5, 4/5, 4/5, 2/5 | exact |
| A3 | 9/5/1/0/0, constructs 39+3+A4 | exact |
| A4/B3 | 5050 tables, 2924 admit, 25,185 good partitions, 3-state 2/2/1, 4096 → 1020/36/270 | exact |
| A5 | 2482 checks / 0 failures, 2423 held-out | exact |
| B1 | 31,001 vs 48,000 evals, 18 categories, 21 rows, 9 obstructions | exact |
| B2 | P=50, N=24, T=100000, 100001/100001 rows, 99,951 recurrence, 66,001/34,000/0 | exact |
| B4 | 44 public theorems, no `sorryAx`, only `Contextual` | read-only file check |

## 4. Adversarial attacks and alternative conventions

All attack results are in `alternative_conventions` and
`exogenous_alias_attacks` in `data/results.json`.

1. **Background/phase/temporal-origin readout.** Recomputing all 16
   `(temporal_delta, background_shift)` alignments of the A4 cycle matches the
   A2 table exactly: `(0,0)` gives 4 components / `[4,5,4,5]` defects,
   `(0,1)` → `[20,21,20,19]`, `(0,2)` → `[36,36,36,36]`, `(0,3)` →
   `[20,19,20,21]`, `(1,0)` → `[36,4,36,4]`. A fixed-phase-0 readout inflates
   the A4 defect counts to `[4,43,36,75]`, flipping the localized verdict. The
   declared-frame defect readout is an observer frame, not forcing.
2. **Target-class equivalence / raw-orbit aliasing.** `A_n` and `A_(40-n)`
   share an identical raw-orbit key for 18 alias pairs (e.g. `A10`/`A30`):
   the raw orbit alone cannot separate them, while the declared-frame
   component count `n` does. Orders 39 and 40 wrap to a 40-component raw
   orbit whose minimum over frames is **0 components** at
   `(temporal_delta=0, background_shift=2)`: component counts are frame
   relative and must not be minimized unless declared.
3. **Cap / ring-size / margin / horizon variation.**
   - Cycle-detection cap sweep on A4: caps 3 and 4 return `CAP`, cap 5 and
     above return `A4` (period 4). Any "absent" conclusion from a cap-4 scan
     is a cap artefact.
   - Safe-anchor margin sweep on A4 phase-0 component-0 damage: margin 0 gives
     20 anchors / 18 target successes, margin 2 → 18/18, 4 → 17/17,
     8 → 15/15, 12 → 13/13, 16/11, 20/9 (exact recomputation matches the
     bench table); success can lag anchor count at margin 0.
   - Ring size: intact A4 has zero safe anchors on rings 16, 20, 24 and
     positive counts from ring 32 upward (2, 4, 6, 14, 24 for M on rings
     32, 40, 48, 80, 120); a damaged A4 on ring 24 has 1 safe M anchor, so
     "repair succeeds on all safe anchors" is ring-size conditional.
   - B2 schedule horizon: 66,001 / 34,000 / 0 prediction operations are exact
     counts for T=100,000 under the declared period-50 reduction; they do not
     bound other schedules or non-periodic environments.
4. **Translation/temporal-origin gauge.** Rule-54 bitwise step commutes with
   spatial translation (4/4 A4 shifts, 3/3 Rule-170 shifts in A1), so
   translation-invariant conclusions are primary; time-origin shifts change
   raw hashes but not the raw cycle key.
5. **External vs endogenous aliasing.**
   - Construct: an external clocked script that writes every differing cell
     (200 write events, 862 cell writes, no microscopic construct step)
     reproduces the alternating T=200 trajectory row-for-row identically; the
     endogenous mechanism has 0 post-initial external writes. Row hashes alone
     cannot distinguish the two without the external-write trace.
   - Rule 54: a Rule-0 base plus external full-row writes reproduces the A4
     cycle rows identically (158 external cell writes); the endogenous
     Rule-54 cycle needs 0 external writes.
   - B2: the main period-50 environment schedule is itself a declared external
     schedule (18,001 event applications, 22,000 resource writes, 8,001
     damage writes). Endogeneity in B2 is claimed only for the internal
     sensor/actuator repair response; the forced-actuator control (4,000
     external repair writes) restores target but is explicitly exogenous.
   - A1 concrete witnesses already separate `ENDOGENOUS` (internal feedback,
     no external control) from `EXOGENOUS` (external control present and
     required) and record the `M_EXTERNAL_REDUNDANT` gap (MAINTAIN true,
     external control present but not required → neither endogenous nor
     exogenous).

## 5. Overclaim and claims-schema audit

`claims_audit` scans 11 `claims.tsv` files (179 claim rows: nine lane files,
the Lean claim file, and the source-audit file):

- Header is exactly the required 9 columns in all 11 files; every row has 9
  columns; owner and round (`15`) match every file.
- Prohibited-overclaim patterns (`first thermostat in the universe`,
  `first thermostat`, `first homeostatic`, `actual life`, `biological agency`,
  `physical thermostat`, `physical constant`, `completed theory`,
  `universal thermostat`, `proves the nature`, `absolute first`) occur only in
  explicit non-claim, negation or refutation sentences with one exception:
  `minimal_conditions` claim 17 uses `microscopic first thermostat (bounded)`
  as an operational label. Its sentence declares bounded scope and the
  generated claim file explicitly denies absolute-first-thermostat,
  biological-agency, actual-life, physical-thermostat, physical-constant and
  completed-theory claims, so this is recorded as a wording risk (D4), not an
  overclaim; recommended wording change is "bounded derived thermostat".
- No claim asserts an unbounded/unparameterized universal (`for all CA`,
  `any cellular automaton`, `asymptotically`, `unbounded`, `universally`)
  without a bounded/declared qualifier.
- 8 of 15 B1 `regulatory_mechanisms` status values are qualified variants
  outside the canonical five labels (`proved within declared caps`,
  `independently reproduced within caps`, `proved within caps`, `proved
  within declared construct`, `proved finite horizons`, `proved within caps;
  classification bounded`). Content is replicated; the status vocabulary is
  a schema deviation (D2).
- No literal "first thermostat in the universe" assertion, no actual-life or
  biological-agency claim, and no physical-thermostat/hardware claim was
  found in any claim row.

## 6. Limitations and non-claims

- Every result is a bounded finite check under declared caps (ring sizes,
  cycle caps, horizons, table sizes). No asymptotic, unbounded, universal or
  priority claim is made.
- Exact integer/Boolean/finite-set arithmetic and SHA-256 only; no floating
  point, RNG or wall clock.
- The Lean check is file-level (theorem count, imports, `sorry`/`admit`
  tokens) and does not recompile Lean; compile-level certification remains
  the B4 lane's own test.
- The A1 reference-model behavioural evaluations beyond the truth table,
  derived predicates and recorded atom vectors (e.g. its finite-control
  trajectory tables) were not re-simulated here; only their logical
  consequences and the explicit CA uptake/gauge witnesses were recomputed.
  The recorded 11 concrete atom vectors are treated as data for countermodel
  coverage; derived predicates and axiom consistency are recomputed.
- The B2 event-patch lookup was independently rebuilt from the declared local
  radius-3 rule on relative offsets `-14..+10`; it is a local-patch
  certificate, not a proof of arbitrary-environment persistence.
- Cross-lane phase-frame discrepancies (D1, D3) are resolved by convention
  declarations, not by choosing a winner; the coordinator should state the
  representative convention wherever per-phase counts are quoted.

## 7. Verdict ledger

| Lane | Verdict | Field checks | Mismatches |
|---|---|---|---|
| A1 `homeo_formalism` | replicated | 83 | 0 |
| A2 `rule54_thermostat` | replicated (phase-frame convention noted) | 691 | 0 |
| A6 `competitive_thermostat` | replicated | 324 | 0 |
| Construct 4-state r3 | replicated | 153 | 0 |
| A3 `panel_homeostasis` | replicated | 125 | 0 |
| A4 `minimal_conditions` | replicated | 78 | 0 |
| B3 `cybernetic` | replicated_with_qualification | 70 | 0 |
| A5 `bench` | replicated | 68 | 0 |
| B1 `regulatory_mechanisms` | replicated_with_qualification | 32 | 0 |
| B2 `sustained_homeostasis` | replicated | 106 | 0 |
| B4 Lean (file-level) | replicated | 6 | 0 |
| Adversarial conventions | replicated | 62 | 0 |

Total: 1,798 field checks, 1,798 matches, 0 mismatches (see
`field_crosscheck.by_lane` in `data/results.json`).

## 8. Discrepancies recorded

- **D1 (cross-lane convention discrepancy, exact witness).** On the shared
  Rule-54 subset (orders 4,5,6; phases 0,2), A2's domain-seed extended-catalog
  representative restores 6/30 component deletions, while B3's safe-M catalog
  representative restores 5/30. The witness is order 5, phase 2, component
  index 2 (cells `[4]`): `raw_cycle_key` is identical under both
  representatives, but the declared-frame component cells and the absolute
  time `t` differ (`start_t=0` vs `start_t=9`), so the same indexed deletion
  is restored under one declaration and not the other. Totals (108/308 under
  A2; 5/30 under B3) are each exact under their own declaration; per-phase
  counts are frame-relative.
- **D2 (schema qualification, repaired).** Initial audit recorded eight B1 `claims.tsv` status labels as qualified variants outside the canonical five labels; normalized at integration to canonical labels (manifest refreshed; current noncanonical rows 0).
- **D3 (taxonomy/background convention difference).** A3's homeostatic
  categories (9/5/1) and B3's cybernetic categories (10/2/3) classify the
  same 15 rules under different predicate schemes (e.g. rules 54, 184, 232
  are `persistent_only` in A3 and `conditional_response_not_homeostatic` in
  B3); A3 and bench also select different primary pure-shift backgrounds.
  Category counts are scheme-relative.
- **D4 (wording risk, repaired).** Initial audit flagged `minimal_conditions` claim 17 phrase "microscopic first thermostat (bounded)"; repaired at integration to "bounded derived endogenous thermostat" (manifest refreshed).

## 9. Next step

Coordinator: (i) state the catalog-representative convention (domain seed vs
safe-M) wherever Rule-54 per-phase deletion counts are quoted; (ii) B1 status labels normalized and minimal claim phrase repaired at integration; (iv) optionally have a follow-up
lane re-run the B4 Lean compile check in this worktree if compile-level
replication is desired.
