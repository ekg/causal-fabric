# Round 15 — Endogenous homeostatic regulation and the first thermostat in cellular spacetime

Goal id `mxz7xg16-lt6i14` (continuation of Rounds 1–14; Round-14 checkpoint
`481aa3b`). All arithmetic is exact Boolean/integer/rational/GF or finite-set
enumeration plus SHA-256 over deterministic ASCII; floating point is not used.
Every result is a bounded finite certificate under declared caps unless marked
`proved` or `conjectural`/open. Status labels: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.

## 1. Short answer (strongest defensible result)

**Round 15 made endogenous homeostatic regulation operationally exact and
experimentally testable, derived from the microscopic Rule-54 resource-recruiting
oscillator family that it cannot by itself be an endogenous thermostat, and
constructed/verified a minimal endogenous thermostat in a declared finite-radius
4-state cellular automaton: the construct conditions resource uptake on
internal state, splits refusal from repair, restores interior damage, resists
overgrowth under excess supply, and persists under sustained fluctuation with a
`T=100000` exact recurrence/induction certificate. The literal claim "first
thermostat in the universe" is refuted by prior cybernetics (Ashby, Cannon,
Varela, Gács, etc.); the defensible result is the exact finite derivation and
minimal-condition certificate within declared CA classes/caps.**

1. **Formalism, predicates and intervention semantics**
   (`round15_homeo_formalism`): exact operational data model for finite-control
   and ECA-ring schemas: internal state/readout, target/set-point class with
   translation/temporal-origin/phase/readout/window gauge, deterministic
   environment/disturbance schedule, uptake/refusal response table, restoration,
   overgrowth resistance, fluctuation persistence, cell/state-level
   `do()` intervention semantics, causal feedback graph, sensor/actuator/memory/
   control table and external-control ablation. 20-entry axiom census A1–A20;
   8 base atoms + 5 derived predicates (`ENDOGENOUS, EXOGENOUS, MAINTAIN,
   PERSIST_ONLY, HOMEOSTATIC_REGULATION`); 256 truth assignments -> 142
   admissible / 114 inadmissible; 21 valid implications / 135 non-implications;
   59-entry headline ledger (27 valid, 32/32 invalid covered by concrete
   models; 0 axiom violations across 11 reference models). Positive synthetic
   endogenous homeostat `M_ENDO_POS` (all six properties true) plus negative/
   exogenous/persistence-only/gauge witnesses; CA witnesses Rule-170 background
   `01` N=8 and Rule-54 N=7 uptake table; 90 checks 0 failures, 15 claims,
   16 tests. The `RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST` evaluation is
   autonomous; redundant present-but-not-required control yields neither
   `ENDOGENOUS` nor `EXOGENOUS` (explicit gap witness).
2. **Rule-54 resource-recruiting oscillator family is NOT an endogenous
   thermostat within caps** (`round15_rule54_thermostat`,
   `round15_competitive_thermostat`, `round15_panel_homeostasis`,
   `round15_bench`):
   - Own exact core reproduces Round-14 `A_2..A_12` catalog hashes (11/11),
     48/48 M/P injection checks, 255/255 growth checks, 434/434 stepper checks,
     background `1000->1101->0010->0111` p=4 L=4 `s=null`. Extended aligned
     catalog `A_2..A_38` on N=80; raw-orbit alias pairs `A_n/A_{40-n}` (18);
     wrap orders 39/40; safe-anchor capacity ends at order 31 (M)/32 (P).
   - **Uptake is unconditional:** safe uptake `A_n + M/P -> A_{n+1}` succeeds
     1040/1040 (all orders 2..11, phases, M/P; 1122/1122 in competitive lane)
     with **0 same-order refusals**; fixed-channel repeated supply grows
     `A_4 -> A_5..A_14` monotonically (0 brake/refusal events); bounded
     localized period-4 scan 24 candidates/2,541 safe injections gives 2,485
     growth, 56 other non-growth, **0 REFUSAL_SAME, 0 CAP**.
   - **Restoration partial:** single-component deletion restores 108/308
     exact framed targets in 2–4 steps, all interior indices, 0 boundary;
     multi-component deletions 0; region even lengths L=2,4,6,8 = 0; L=3
     background-only; L=5 one overlap witness. Phase-dependent: phase-0 A4
     repair 118/118, phases 1/3 58/115, interior flips 0/115; A5 has 2 framed
     damage-gated pair witnesses per phase (gauge shifts); A6 has 4/phase
     including non-gauge `(2,12)`+component `[8]` (intact 2, repair 4) and
     `(8,78)`+`[2]` (intact 4, repair 4). Conditional order-gated set-point/
     down-regulation token search 0/3480 for A5/A6/A7.
   - **Overgrowth fails:** simultaneous first q safe anchors give exact
     `A_{4+q}` (29/29); repeated safe supply grows `A4 -> A32` (M, 28 rounds,
     17,920 cell-steps)/`A33` (P, 29 rounds, 78,960)/`A32` (alternating); safe
     anchors vanish at order 33; excess all-anchor supply escapes to periods
     32/80/168; full-ring A4 saturation gives frame-shifted background with 20
     components. The Rule-54 `A_n` family thermostat claim is **refuted** within
     declared caps.
   - **Fluctuation schedules are externally imposed:** no-resource A4/A6 persist
     320/320; all-M and alternating schedules 4/4 framed A4 (36 and 148
     recovery steps); on/off 1/4; no-resource damage, unsafe-anchor and
     always-on schedules fail 0/4. Category `externally_controlled_only` /
     `dynamics_implemented_repair_no_overgrowth_resistance`.
   - **Panel** (`round15_panel_homeostasis`, 15 rules, 491,490 ring states,
     5,660 pure-shift orbits, 1,118 seeds/318 accepted/41 species/42
     constructs): pure-shift classification **non_regulating 9
     (`30,45,22,90,0,255,60,102,8`), persistent_only 5 (`54,184,170,204,232`),
     unresolved/non_closure 1 (`110`), externally_controlled_only 0,
     endogenous_homeostatic_candidate 0**; constructs including declared
     Rule-54 general-cycle A4: persistent_only 39, unresolved 3,
     externally_controlled 1, endogenous 0. Structural lemmas: Rules 0/255
     vacuity 1,020 checks, Rule 8 nilpotence 1,020, Rule 184 conservation 518,
     Rule 90 543, Rules 170/204 1,020 (0 failures); 5 category-flipping
     cap/background/readout witnesses; reflection 5->3 classes; translation/
     temporal-origin gauge 84/84; 7,724 checks across 102 items 0 failed.
     Benchmark (`round15_bench`): 2,482 checks 0 failures (2,423 held-out);
     single-cell A4 phase-0 map `A3:4,A4:33,A5:4,A6:30,A7:1,OTHER:8`, all 33
     cycle-class returns are background flips and 0/4 defect-component cells
     return; overgrowth refutation and scripted/aliasing witnesses.
3. **Positive endogenous thermostat in a declared finite-radius construct**
   (`round15_competitive_thermostat`, `round15_regulatory_mechanisms`,
   `round15_sustained_homeostasis`, `round15_cybernetic`):
   - **Construct:** declared 4-state, radius-3 non-ECA cellular automaton
     (16,384-entry rule table SHA `3b78b8f7...`), free M/P ballistic 576/576,
     translation covariance 25/25; trivial all-zero background (p=1, s=0, L=1).
     **Explicitly non-ECA and non-Rule-54**; no ECA/Rule-54 thermostat claim.
   - **Property 1 (internal-state-conditioned uptake):** identical external P
     injection at site 2 gives **intact refusal** (S count 3->3, final target)
     on an intact run of length 3 vs **uptake/repair** (2->3, final target) on
     a boundary-damaged run of length 2. Same mechanism at M/P other sites.
   - **Property 2 (autonomous restoration/repair):** interior hole restores in
     1 step (24/24 translations); boundary repair 48/48 with P and 48/48 with
     M; double-delete remains an explicit obstruction.
   - **Property 3 (overgrowth resistance):** excess batches k=1,2,4,8 (M/P,
     mixed) and continuous 160-step 4-channel supply preserve max S-run 3;
     overgrowth lengths 4..8 are shed in `L-3` steps; ring scaling
     `16,24,32,40` all pass.
   - **Property 4 (fluctuation persistence):** combined supply+damage `T=240`:
     12/12 intact checkpoints, 6/6 recoveries, 83 injections, max run 4 with
     documented 1-step shed at step 116; alternating `T=200`: 10/10 intact
     checkpoints, max run 3; 12/12 periodic repair rounds (48 steps, 1,152
     cell-steps).
   - **Ablations:** full 5/5; `no_refusal` 3/5, `no_repair` 4/5, `no_hole_fill`
     4/5, `no_shedding` 4/5, `radius2` 2/5 (radius-2 sensor collision
     `[0,0,0,3,1,1,0]`, radius 3 distinguishes); P-only 3-state subautomaton
     closure recorded; 9 explicit obstructions in mechanisms lane.
   - **Local mechanism extraction** (`round15_regulatory_mechanisms`): exact
     Rule-54 ANF `h XOR c XOR l XOR l*h`; sensor/actuator/memory/control
     tables; 18-category reduced control table, 7x3 state-action table (3
     refuse / 7 restore / 6 shed / 5 not-restored) for construct; matched
     external-controller trajectory aliases (same 5 witness trajectories
     reproduced by non-regulating base + 1 clocked external cell write each;
     alternating T=200 identical with 166 events / 232 cell writes vs 0
     endogenous post-initial writes); event-sparse prediction identical at
     T=400/T=2000 (31,001 sparse affected-window evaluations vs 48,000 direct
     cell evaluations; 100/100 intact checkpoints); 53 checks 0 failed.
   - **Sustained long-horizon certificate** (`round15_sustained_homeostasis`):
     period `P=50`, primary `N=24`, `T=100000`, `T_verify=2500`; exact
     `X_50 = X_0` recurrence + induction `X_{t+50}=X_t`; prefix 2,501/2,501
     rows, full direct 100,001/100,001 rows, 99,951/99,951 recurrence checks,
     14/14 spot checks, 0 mismatches; all 2,000 block boundaries target.
     Continuous 4-channel excess over 100,000 steps keeps organization intact
     on 100,001/100,001 rows with max S-run 3; negative controls: no-resource
     schedule fails (2/100,001 target rows, 0/2,000 block boundaries), forced
     external actuator restores target but is **exogenous** (4,000 external
     actuator repair writes vs 0 in main endogenous protocol), out-of-target
     deletions leaving `<=1` S not restored (15/15), background/gauge control
     passes. Costs: prediction path **0 lattice steps**, 66,001 event patch
     lookups, 34,000 baseline rows, 2,000 recurrence blocks; direct main/full/
     negative-control runs 2,400,000 cell-steps each; ring scaling 28,000.
4. **Minimal structural conditions and cybernetic criteria**
   (`round15_minimal_conditions`, `round15_cybernetic`):
   - Finite plant/environment + Mealy-controller formalism; **5,050 Boolean
     sensor/target tables scanned**: 2,924 admit regulator, 2,126 empty
     admissible; min used actions = tau in 2,924/2,924; min sensor cells = tau
     in 2,924/2,924; `tau=|D| <=> pairwise disjoint` in 2,924/2,924; 66 Helly
     pairwise-compatible/joint-empty tables.
   - **Minimal endogenous thermostat:** memoryless suffices; min sensor values
     **2**, min actions **2**, min memory **1** (4/22 memoryless policies
     valid; single-action/action-independent/no-refusal ablations all 0).
     Coarse sensor memoryless 0/4, memory-2 8/256; constant sensor 0/2, 0/16,
     0/216 up to cap 3; refined 3-cell partition memoryless works; different
     2-cell partition also works memorylessly. Exogenous separation:
     constant-sensor endogenous 0/234 cap 3; clocked open-loop 0/16; exogenous
     damage-notification 3/3; 2-cell internal sensor makes it endogenous.
     Persistence-only nominal 3/3, excess violations 3/3, restoration
     violations 7/7. Plant scan 256 two-state plants: 31 const-sensor/49
     identity-sensor memoryless valid, 18 sensor-needed, 0 memory-advantage,
     207 impossible under scanned controllers. Obstructions: conservation 8/8
     + Rule-184 4,096/4,096 + 12/12 single flips change popcount; monotonicity
     8/8 + 6/6 forced-growth; universal ejection 3/3 action checks, 0/57
     invariant policies; transitive reset 18/18; actuator authority 0/6.
     52 checks 0 failed, 18 theorems; the minimal thermostat is a 3-state toy
     abstraction of the Rule-54 `A3/A4/A5` ladder, not a microscopic CA
     witness.
   - **Cybernetic-requisite** (`round15_cybernetic`): exact truth table 4,096
     assignments -> 1,020 admissible / 3,076 inadmissible; 36 valid
     implications / 270 non-implications; 10 concrete exact models 0 axiom
     violations; 44-entry headline ledger 21/21 invalid covered. Requisite
     variety 5,050 tables (2,126 empty, 2,924 regulator; tau histogram
     `{1:994,2:1792,3:138}`, 0 mismatches); good-regulator scan 25,185 good
     partitions, 5,773 faithful, 19,412 good-but-not-faithful, 994
     constant-good; feedback/thermostat scan 4 valid policies, min 2 sensor
     cells, min 2 actions, 0 wrong polarity, 0 valid single-action/
     action-independent/constant-sensor; obstructions Rule-184 conservation
     8/8 local 510/510 ring, conservation/monotonicity 0/94 valid policies
     each, Z3 universal ejection 0 valid across 22 memoryless + 16 constant /
     4,096 identity 2-state Mealy, actuator authority 0/6; exogenous
     separation 0/2, 0/16, 0/216 constant-sensor endogenous, 0/16 open-loop,
     1-bit external notice suffices, scripted alias identical trajectory but
     held-out divergence; panel 15 rules `conditional_response_not_homeostatic
     10 / persistence_only 2 / non_regulating 3`, 0 endogenous; Rule-54 11/11
     baseline catalog, A4 hashes, uptake 286/286 growth 0 refusals, deletion
     interior 5/6, boundary 0/24, excess A4+2 -> A6, category
     `persistence_only`. `ENDOGENOUS` is operational
     `FEEDBACK AND NOT EXT_CONTROL_PRESENT`; does not assert maintenance or
     universal impossibility.
5. **Lean core** (`proofs/lean/Round15.lean`, `proofs/lean/round15/`): 44
   public kernel-checked theorems + 12 private helper theorems + 2 private
   definitions, no `sorry`/`admit`, imports only `Contextual`; checker
   compiles via `lake env lean Round15.lean` and probes all 44 public theorem
   names + `#print axioms` (axiom footprints subset `{propext, Classical.choice,
   Quot.sound}`); Lake `Round15` target added, `lake build` 57 jobs; 15
   claims, 3 tests. Finite-model statements are kernel-checked, not claims that
   a specific Rule-54/CA organization satisfies them.
6. **Source novelty audit** (`sources/round15_*`): 66 new entries
   `R15-S01..R15-S66` (26 Direct, 14 Abstract, 26 Metadata, 0 Reported),
   30 claims (17 proved / 12 conjectural / 1 refuted). Strongest priors:
   Varela et al. 1974 boundary restoration, Gács 2001 self-stabilization,
   Piedrafita et al. 2010 catastrophic-loss recovery, Öztürkeri & Johnson 2014
   self-repair, CA regional controllability/control (Bagnoli et al.),
   Conant–Ashby / Virgo et al. good-regulator results, Ashby's
   essential-variable/ultrastable/requisite-variety framework (Cannon, Wiener,
   Powers, Beer, Rosen, autopoiesis, ALIFE). **Literal "first thermostat in
   the universe" priority is not defensible** (thermostats are canonical
   cybernetic/physiological examples; Ashby already posed self-rearranging
   thermostat questions; "universe" is unbounded). Safe claim: partially novel
   exact finite deterministic Rule-54/ECA certificates, endogenous-vs-exogenous
   separation, minimal-condition/obstruction results within caps, negative
   controls and baseline comparisons. Many classical/closed sources remain
   metadata/abstract-only (Cannon, Wiener, Powers, Beer, Rosen, Giunti, several
   Springer/Elsevier items); blockers recorded.
7. **Adversarial replication and specification audit** (`round15_adv`,
   `round15_spec_adv`): Stage C; see §6 for verdict ledger and qualifications.

## 2. Worked example: the declared 4-state radius-3 endogenous thermostat

The positive Round-15 thermostat is a **declared finite-radius non-ECA
construct** (not an ECA and not Rule-54; 16,384-entry radius-3 rule table, SHA
`3b78b8f7...`) on rings `N=16,24,32,40` with trivial all-zero background
(p=1, s=0, L=1) and resource species M/P. Its behavior realizes the four
properties operationally:

- **State-conditioned uptake/refusal:** a P resource arriving at site 2 is
  refused when the internal S-run already has target length 3 (3->3, target
  preserved) but taken up when boundary damage has left run length 2 (2->3,
  target restored).
- **Autonomous restoration:** an interior hole is filled in 1 step (24/24
  translations); boundary deletions are repaired by M/P in 48/48 each;
  double deletion remains non-restorable (explicit bounded obstruction).
- **Overgrowth resistance:** batches k=1,2,4,8 and continuous 4-channel supply
  preserve max S-run 3; runs of length 4..8 are shed in `L-3` steps.
- **Sustained fluctuations:** supply+damage T=240 achieves 12/12 intact
  checkpoints and 6/6 recoveries (83 injections, max run 4 shed in 1 step);
  alternating T=200 has 10/10 intact checkpoints and 12/12 periodic repair
  rounds; the full `T=100000` event-driven certificate has period `P=50`,
  `X_{t+50}=X_t`, direct prefix 2,501/2,501 and full direct 100,001/100,001
  rows with 0 mismatches, 0 predictor lattice steps.
- **External vs endogenous separation:** a forced external actuator can
  restore the target but requires 4,000 external repair writes (exogenous,
  fails endogenous classification); matched non-regulating base + clocked
  external cell write reproduces the 5 witness trajectories identically while
  failing held-out trajectories; control table has 18 reduced categories, 7x3
  state-action entries (3 refuse/7 restore/6 shed/5 not-restored).
- **Minimality:** in the finite controller formalism, 2 sensor values, 2
  actions, memory 1 suffice; single-action or action-independent policies fail;
  coarse sensor partitions collapse (constant sensor endogenous 0/234 up to
  cap 3); a refined 3-cell or alternative 2-cell sensor partition works.

In contrast, the Rule-54 `A_n/M/P` family (Round-14 baseline) is shown within
caps to have **unconditional uptake** (1,040/1,040 and 1,122/1,122 safe
injections grow, 0 refusal) and **no overgrowth resistance** (A4 grows to
A32/33, excess escapes to OTHER cycles, full-ring saturation yields 20
components), plus only partial interior/phase-dependent restoration; hence the
Rule-54 `A_n` family is explicitly classified `externally_controlled_only` /
`persistence_only`, not an endogenous thermostat.

## 3. Strongest result vs. honest limits

- The strongest result is the **exact operational three-way separation plus
  the minimal finite-radius endogenous thermostat and its mechanism/sustained
  certificates**, with the Rule-54 baseline **refuted as an endogenous
  thermostat within declared caps** and the panel classified with 0 endogenous
  candidates. The literal "first thermostat in the universe" is refused;
  Round-15 claims only a bounded derived endogenous thermostat in a declared CA
  class.
- Positive thermostat is a **declared non-ECA 4-state radius-3 construct** with
  trivial all-zero background; no ECA/Rule-54 positive thermostat exists in
  our caps. Rule-54 repairs are partial (108/308 interior, phase-dependent
  118/118 vs 58/115), region/multi-component deletions fail, and overgrowth
  resistance fails. The minimal-conditions thermostat is a 3-state toy
  abstraction of the Rule-54 ladder, not a microscopic CA witness.
- All results are bounded finite certificates; bounded scans do not prove
  universal impossibility or asymptotic claims. Repair basin is bounded
  (double-delete not restored; out-of-target `<=1` S deletions not restored),
  combined fluctuation schedule permits a documented 1-step run-4 transient
  before shedding, and resource arrivals are an externally declared periodic
  schedule — the endogenous claim concerns the internal state-conditioned
  local response, not exogenous timing.
- Many prior sources are abstract/metadata-only; `Eykhoff 1994` pages 3–5
  unread, and the brief's "Giunti" pointer could not be matched to a specific
  CA homeostasis/self-reproduction work (provisional).

## 4. Deepest counterexamples and obstructions

- **Rule-54 thermostat refutation:** unconditional uptake (1,040/1,040 and
  1,122/1,122), 0 same-order refusals (2,541 safe injections scan), monotone
  growth A4->A32/33, 29/29 simultaneous growth `A_{4+q}`, safe-anchor capacity
  ends order 31/32, excess escapes to periods 32/80/168; only 108/308 interior
  component deletions restore (0 boundary), region L=2/4/6/8 repair 0, L=3
  background-only; phase-dependent repair 118/118 vs 58/115; conditional
  order-gated set-point/down-regulation tokens 0/3480.
- **Panel negative:** 15-rule pure-shift panel 0 endogenous homeostatic
  candidates; constructs incl Rule-54 A4 externally_controlled_only; B3 panel
  conditional_response_not_homeostatic 10 / persistence_only 2 /
  non_regulating 3 / endogenous 0; Rule-184 conservation 510/510 ring states
  and 4,096/4,096 checks; Rule 0/255 vacuity, Rule 8 nilpotence, Rule 90
  spreading; 5 category-flipping cap/background/readout witnesses; reflection
  5->3 classes.
- **Minimal/cybernetic obstructions:** requisite variety fails for 2,126/5,050
  tables; single-action/action-independent/constant-sensor controllers 0
  valid; coarse sensor memoryless 0/4, memory-2 8/256; constant sensor
  endogenous 0/234 cap 3; open-loop clocked 0/16; universal ejection 0/57
  invariant policies; transitive reset 18/18; actuator authority 0/6;
  conservation/monotonicity 0/94 valid policies each; 66 Helly
  pairwise-compatible/joint-empty tables; good-regulator 19,412 good-but-not-
  faithful vs 5,773 faithful.
- **Thermostat limits:** construct is non-ECA, radius-2 sensor collision
  `[0,0,0,3,1,1,0]`; ablated variants partial (`no_refusal` 3/5, `no_repair`
  4/5, `no_hole_fill` 4/5, `no_shedding` 4/5, `radius2` 2/5); double-delete
  obstruction; out-of-target `<=1` S deletions 15/15 not restored; forced
  external actuator is exogenous (4,000 external writes); scripted alias
  matches trajectories but fails held-out; P-only 3-state closure.
- **Gauge/aliasing/exogenous traps:** single-cell A4 phase-0 map 33/33 cycle
  returns are background flips, 0/4 defect-component cells return; readout
  `phase+component_index` 3 alias pairs across orders 5/6; readout flip 4 vs
  12/28 components on same row sequence; FSM/scripted witnesses identical
  trajectory hashes with different classification; `ENDOGENOUS` operational
  definition does not imply maintenance; `REDUNDANT external control` yields
  neither exogenous nor endogenous.
- **Novelty refutation:** literal "first thermostat in the universe" is
  prior/unsupported; all ingredients are prior (Varela 1974 boundary
  restoration, Gács 2001 self-stabilization, Piedrafita 2010 catastrophic-loss
  recovery, Öztürkeri & Johnson 2014 self-repair, Bagnoli et al. CA control,
  Conant–Ashby/Virgo good-regulator, Ashby/Cannon/Wiener/Powers/Beer/Rosen).

## 5. Exact assumptions and conventions

- ECA rule `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`; ring cell `i` bit `i`, cell 0
  leftmost; ring neighbours `i-1,i+1 mod N`; open blocks zero-padded/declared
  boundary; pure-shift background `F_R(w)=shift_s(w)` with temporal
  `L=p/gcd(p,s)` unless a general temporal-cycle background is declared
  (Rule-54 `B_0=1000->B_1=1101->B_2=0010->B_3=0111`, p=4, L=4, `s=null`).
- Defect `D_t = X_t XOR B_t`; components maximal cyclic defect runs; declared
  target/set-point class, readout/window, gauge (translation, temporal origin/
  phase, background; reflection not quotiented unless declared), resource
  formulas `M_t(m), P_t(m)`, safe-anchor margin 8 (Rule-54) and trivial
  all-zero background for the non-ECA construct; lane-local canonical IDs with
  cross-lane joins by exact parameters/witnesses.
- Operational predicates and definitions from `round15_homeo_formalism`:
  `PERSIST, REG_INTERNAL, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST,
  INTERNAL_FEEDBACK, ENDOGENOUS, EXOGENOUS, PERSIST_ONLY, MAINTAIN,
  HOMEOSTATIC_REGULATION`; causal `do()` intervention semantics; external
  schedule/readout/actuator/background excluded from endogenous mechanism;
  copying/refusal/repair/shedding tables declared; all caps in manifests.
- Exact arithmetic and deterministic schedules; bounded scans never prove
  asymptotic/unbounded/absolute claims; status labels proved / independently
  reproduced / numerically supported / conjectural / refuted; no biological-
  agency, actual-life, physical-thermostat/hardware, physical-constant,
  completed-theory or absolute first-thermostat overclaim.

## 6. Adversarial replication and specification audit

**C1 `round15_homeostasis-adv` (fresh non-importing code, AST-audited, zero
target-lane import violations; 12 target artifacts parsed as data with SHA-256
provenance):**

- **Checks/verdicts:** **1,798 field checks, 1,798 matches, 0 mismatches**;
  target results: **10 replicated, 2 replicated_with_qualification
  (`round15_cybernetic`, `round15_regulatory_mechanisms`), 0 refuted, 0
  underdetermined**. Claims audit: 11 claims files, 179 rows, exact 9-column
  headers/owners/round, 0 noncanonical status rows and 0 unqualified
  prohibited occurrences after integration repairs (initial audit recorded 8
  and 1 respectively, now repaired D2/D4); Lean file-level check: 44 public
  theorems, 0 `sorryAx`.
- **Discrepancies preserved:** **D1** Rule-54 component-deletion restoration
  depends on the declared odd-order cycle representative: shared subset
  (orders 4,5,6; phases 0,2; 30 deletions, 6 interior) restores 6/30 under
  A2's domain-seed extended catalog vs 5/30 under B3's safe-M catalog;
  witness order 5, phase 2, component index 2 (cells `[4]`), same raw cycle
  key, different `start_t` (0 vs 9); overall 108/308 vs 107/308. **D2**
  initial 8 B1 noncanonical status labels repaired at integration (canonical
  proved/independently reproduced; current 0). **D3** A3 panel taxonomy
  (9/5/1) vs B3 cybernetic taxonomy (10/2/3) and A3 vs A5 primary background
  selection differ by declared scheme/policy (not contradictions). **D4**
  initial A4 claim 17 wording "microscopic first thermostat (bounded)"
  repaired at integration to "bounded derived endogenous thermostat" (current
  unresolved prohibited-phrase occurrences 0).
- **Replication highlights:** A1 truth table 256/142/21/135; A2 1040/1040 safe
  uptake, 108/308 interior restoration, growth A4->A32/33; A6 1122/1122
  unconditional uptake, 0 refusals; construct 16,384-entry rule table SHA
  `3b78b8f7...`, 5-property ablations, T=100000 period-50 certificate; B3
  4096/1020/36/270 truth table, 5050 requisite-variety tables, 25,185
  good-regulator partitions, 15-rule panel and Rule-54 `persistence_only`;
  B2 T=100000 prefix 2501/2501, full 100001/100001 rows, 99,951 recurrence
  checks, 14/14 spots; B1 53 local-rule/mechanism checks, 5 aliasing
  trajectories, 31,001 vs 48,000 event-sparse evaluations; 10 tests.

**C2 `round15_spec_adv` (read-only specification, axiom, reconciliation and
schema audit of 9 experimental lanes + source ledger + Lean):**

- **Post-repair totals:** **373 schema checks 0 failed / 0 contract
  violations**, 9/9 manifests consistent, 11 claims files / 179 rows with 0
  noncanonical statuses, 8 hygiene deviations (5 optional
  `missing_source_files` keys, 2 id-format variants, Lean proof-lane shape);
  142 convention anchors 0 failed; 17-row convention table (7 consistent, 9
  consistent_with_declared_scope, 1 needs_qualification); 20 conflict
  witnesses post-repair (8 consistent, 9 consistent_with_declared_scope, 3
  needs_qualification, 0 conflict); 15 axiom checks 0 failed; 79 independent
  rederivation checks 0 failed; 30 verdict-ledger entries post-repair (24
  consistent, 11 consistent_with_declared_scope, 3 needs_qualification, 0
  conflict); overclaim scan 125 prohibited-phrase occurrences, all 125 in
  disclaimer contexts, 0 unresolved; 144 proved claims checked for
  unqualified asymptotic/universal wording, 0 violations; Lean 44 public + 12
  private theorems + 2 private defs, 0 sorry/admit, Contextual only; source
  ledger 66 entries (26 Direct, 14 Abstract, 26 Metadata); 30/30 audit checks
  passed; 10 tests.
- **Remaining qualifications (preserved):** A1 Rule-170 p=2 raw shift -1 vs
  A3 shift_s=1/signed=1 (equal mod 2, identical rows); A1 and B3 share
  predicate names (`ENDOGENOUS, MAINTAIN, HOMEOSTATIC_REGULATION,
  PERSIST_ONLY`) with different formulas (cross-lane use must cite algebra);
  odd-order Rule-54 cycle-representative differences (domain-seed vs Round-14
  M-uptake: order 3 phase-0 safe anchors 14+14 vs 15+15; order 5 phase-2
  component `[4]` restored true vs false; phase-resolved counts quoted with
  representative); A3/A5/B3 panel taxonomy and background policy differences;
  all positive endogenous/homeostat witnesses are declared non-ECA
  models/constructs; no Rule-54 positive thermostat/overgrowth/full-restoration
  claim (27 Rule-54-related claims all negative/bounded).
- **Integration repairs applied:** B1 `claims.tsv` 8 noncanonical statuses
  normalized to canonical proved/independently reproduced (7/1), B1 notes ANF
  coefficient typo corrected to `[0,1,1,0,1,1,0,0]`, A5 bench
  `r54_general_background` typo corrected in core + results regenerated, A4
  claim 17 wording replaced with "bounded derived endogenous thermostat", B3
  cybernetic prior-provenance hash refreshed after bench results change,
  spec-adv `_collect_manifest_source_files` excludes `__pycache__`/*.pyc and
  post-repair audit/claims/notes/tests updated, adv D2/D4 summaries, claims,
  notes and tests updated to post-repair values. All target manifests verify;
  no central Round-15 claim was refuted.

## 7. Open map and next decisive experiment

- **Representative convention:** all Rule-54 phase-resolved counts from this
  round use the domain-seed extended-catalog cycle representative unless
  explicitly marked Round-14 M-uptake/catalog representative; cross-lane
  comparisons (safe anchors, component deletions) must state the representative
  because odd-order phase-resolved counts differ (raw orbit keys unchanged).
- **Open:** an ECA/Rule-54 organization with a genuine **endogenous** thermostat
  separating refusal from repair within a bounded radius (not the declared
  non-ECA 4-state construct); non-trivial temporal-cycle background for a
  positive thermostat; larger multi-defect/multi-object organization with
  robust domain-interior restoration basin; self-produced count-increasing
  recruitment/reproduction; full-text access to classical cybernetics sources
  (Cannon, Wiener, Powers, Beer, Rosen, Giunti); minimality relative to
  remaining sensor-partition/readout choices; asymptotic theorems beyond
  finite caps.
- **Next decisive experiment:** search for a bounded radius-2/3 ECA rule
  (or Rule-54 extension) whose local defect/resource dynamics implements the
  condition validated in the 4-state construct (refusal vs repair split on a
  target run-length set-point) while retaining non-trivial background/gauge
  covariance, then verify the same four properties + minimality and extend to
  long-horizon repeated fluctuations; in parallel, classify overgrowth-resistance
  capacity across rule/background families and derive exact cap-dependent
  existence/obstruction bounds.

## 8. Reproduction and verification

- Integrated lane tests: `tests/test_round15_*.py`; Lean `Round15` target
  (default `lake build`, 57 jobs); manifests checked by
  `tools/verify_manifests.py` (`round15_hashes`); claims rebuilt by
  `tools/build_claims.py` (`R15*` prefixes); `bash tools/reproduce.sh --quick`
  runs the full suite, Lean build and manifest verification; `--full` includes
  Round-15 Stage A/B/C waves.
- All Round-15 lane results are deterministic exact outputs of their
  `python3 -m experiments.round15_<lane>.run_all` commands; source/results
  SHA-256 hashes are in each lane `manifest.json`.
- Final integrated counts at the Round-15 checkpoint: `claims.tsv` **3,065**
  claims (213 Round-15: 169 proved, 21 independently reproduced, 13
  conjectural, 10 refuted), 13 Round-15 ledgers; 11 Round-15 experimental
  manifests (**89 Round-15 manifest hashes** plus all prior manifests); Lean
  build **57 jobs** (including `Round15`); quick suite **2,361 passed across
  195 files**, 0 failures. Stage-C verdicts: `round15_adv` 1,798/1,798
  matches (10 replicated/2 qualified/0 refuted/0 underdetermined; 10 tests);
  `round15_spec_adv` 0 contract violations, 0 conflicts, 3 needs_qualification
  in ledger, 0 unresolved prohibited phrases, 30/30 audit checks, 10 tests.
