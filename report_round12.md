# Round 12 — Iterated particle-ontology closure and sustained interacting long-horizon dynamics

Goal id `mxyur03v-2jhokw`. All arithmetic is exact Boolean/integer/rational
(plus SHA-256 over deterministic ASCII); floating point is not used; every
number below is a finite certificate under declared caps unless explicitly
marked `proved` (kernel-checked Lean) or `conjectural`/open. Status labels:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.

## 1. Short answer (strongest defensible result)

**The iterated particle-ontology closure procedure is now formally defined and
executed with exact certificates on Rule 110 and a 13-rule ECA panel; the two
constructions of the original `round12_sustained` lane have explicit certified
obstructions, and the decisive sustained-interacting requirement is achieved by
the added `round12_cycle` lane: a Rule-54 p=8 domain-phase interface trajectory
with four certified elastic collisions per 250-step recurrence block,
`X_{t+250} = shift_238(X_t)`, event-driven prediction to `T=100000` with zero
predictor lattice steps, direct prefix verification through `t=2500` and direct
spot checks at `t=25000,50000,75000,100000` (all 0 mismatches).**

1. **Species canonicalization and IDs** (`round12_closure_model`,
   `round12_rule110_closure`): under declared equivalences (spatial
   translation/anchor choice, temporal phase shift, background-orbit
   rotation; reflection only for declared reflection-symmetric rules), species
   canonical IDs are deterministic `R{rule}-{sha256(payload)[:12]}`. All 23
   committed Round-11 species canonicalize with 0 prefix collisions at 12 hex
   characters. The Round-11 cross-lane ID mismatch is reconciled:
   catalogue `S01` and collision `R110-S05` both canonicalize to
   `R110-d0db176d2662`; catalogue `S09` = collision `R110-S03` =
   `R110-36c51d6909ef`; collision `R110-S01` (`q=4,e=-2,w=27`) and the
   `q=30,e=-8` emergent species are absent from the catalogue. Rule 110's
   reflected rule is `124 != 110`, so reflection is **not** a species
   equivalence on Rule 110 (a declaration is rejected); symmetric rules such
   as 54/90 quotient reflection only when declared. **Qualification from
   Stage C:** each lane's canonical ID is a hash of its own declared payload;
   IDs for the same physical species differ across lane namespaces (e.g.
   A1/rule110/panel/hierarchy `R110-d0db176d2662` vs bench/cybernetic
   `R110-5ae936beac9d`; sustained Rule-54 aliases differ from A1). Global
   cross-lane ID identity is therefore **refuted as a global identifier**;
   cross-lane joins must use exact kinematics/canonical shape cycles or a
   declared alias map (D1, §6). A1's 23-row reconciliation also omits the
   retained Rule-54 emergent `R54-N01` (canonical `R54-2bc507f9e5c7` in
   hierarchy/panel); it covers the 17 collision species (D2, §6).
2. **Iterated closure on Rule 110 from the rule alone**
   (`round12_rule110_closure`): the Rule-110 ether is re-derived from the
   rule alone over `p <= 14` (32,766 words: 36 pure-shift hits, 5 distinct
   orbits; selected `00010011011111`, `p=14`, raw `s=10`, `L=7`), 8 canonical
   species are discovered from rule+ether alone, and the committed 544-entry
   Round-11 collision table is reproduced exactly (544/544 keys, 0
   mismatches). Iterating the update operator `Phi` on the 8 rule-derived
   species gives round 1: 2,350 keys (2,344 pair + 6 arity-3 probes),
   8 -> 15 species (579 emergent NEW, 192 annihilation, 60 resolved_known,
   1,346 unresolved, 173 foreign); round 2: 15,798 keys, -> 30 species; round
   3 terminates by declared collision-domain cap escape (`68,790 > 16,000`
   keys). On the 7-species Round-11 table seed, round 1 (550 keys) adds only
   `N01,N02,N03` and round 2 reaches 21 species before domain-cap escape.
   **Bounded verdict: `non_closure` (domain cap escape) within declared
   caps** — not an asymptotic claim. Conservation nullspace on the resolved
   subtable is rank 7 / nullity 3 on the 10 Round-11 species (matching the
   committed basis), and **collapses to nullity 0** once closure-generated
   species populate the resolved subtable (primary round 1: rank 15 / nullity
   0 on 15 species; round 2: 3,708 equations, rank 30 / nullity 0).
3. **Panel closure classification** (`round12_panel_closure`): across the
   13-rule panel `[110,54,184,30,45,22,90,0,255,170,204,60,102]` with
   exact background census (425,958 states, 3,564 canonical orbits) and
   declared caps: `strong_closure` 5 rules (`184,45,22,170,204`; 45/22/170/204
   degenerate with zero collision keys), `weak_closure` 2 (`110,54`),
   `vacuous` 6 (`30,90,0,255,60,102`). Rule 184 exhibits exact particle/hole
   conservation on the alternating `01` background (6 raw species, strong
   closure); affine rules split into vacuous spreading rules (90,60,102) and
   rigid affine rules (170,204) with exact superposition (3,584 checks, 0
   failures). Exact new localized species are found for Rule 45 (1 species
   `R45-909fd47e900e`, `q=6,d=6,w=5`) and Rule 22 (3 stationary `q=4,d=0`
   species). Verdicts are **cap/background/representation-dependent**, with
   exact witnesses (Rule-110 `q_max 8->4` weak->strong; Rule-54 background
   flip vacuous<->strong; Rule-54 `width_max` hierarchy; reflection on
   symmetric Rule 54 merges mirror movers; reported Wolfram classes do not
   determine closure verdicts).
4. **Sustained interacting long-horizon** (`round12_sustained` and
   `round12_cycle`): the task-standard requirement is a non-trivial recurring
   collision schedule with **>= 2 collisions per recurrence block**, direct
   prefix verification, and an induction/recurrence certificate. The earlier
   `round12_sustained` lane certified **explicit obstructions for its two
   declared constructions** (below); the added `round12_cycle` lane then
   **achieves the requirement** with an exact periodic collision schedule:
   Rule 54 on ring `N=320`, background `00010111` (p=8, s=5 signed -3, L=8),
   sharp domain-phase interfaces `I1` (charge +1, q=3, e=-1) and `I4`
   (charge +4, q=2, e=+2), initial cuts `[40,96,152,208,248]` with domain
   phases `[0,1,2,3,4]` (total charge 8 = 0 mod 8); **4 elastic `I4+I1`
   collisions per 250-step recurrence block** at onsets `42,87,132,163`
   (positions `82,124,166,194`; 5-step windows); exact recurrence
   `X_{t+250} = shift_238(X_t)` (= shift -82 mod 320) proved by direct check
   `X_250 = shift_238(X_0)` + radius-one shift-commutation induction and
   verified over `t=0..2500` (2,251/2,251 checks, 0 failures); event-driven
   prediction to `T=100000` (1,600 collision events, 0 predictor lattice
   steps), direct base-block verification 250/250 rows, prefix 2,501/2,501
   rows, spot checks at `25000,50000,75000,100000` all match, and 5 negative
   controls all refuted. The obstructions for the two earlier constructions
   are:
   - **Rule 110:** the committed 544-entry table has outcome counts
     `emergent_resolved 238`, `annihilation 96`, `unresolved 210`, with **0**
     resolved outcomes having more than one outgoing species and **0**
     resolved-to-known elastic entries (checked also on an extended 10-species
     sample: 35 pairs, `free0 8`, `free1 5`, `unresolved_or_other 22`,
     `multi_outgoing_resolved 0`). Every resolved collision therefore
     preserves or decreases particle count; on a finite ring collisions are
     bounded by initial particle count and any trajectory has a collision-free
     tail unless new species outside the committed table arise. Separately, the
     **sustained seven-domain periodic interface recurrence** is reconstructed
     independently on `N=1120` (phases `[0,8,2,10,4,12,6]`, cuts
     `[160,322,480,641,803,961,1109]`, alignments `[6,0,4,11,5,9,3]`,
     committed Round-13 initial-row SHA-256 matches): exact
     `X_{t+4} = shift_{-2} X_t` (5 checks, 0 failures), direct CA verification
     through `t_verify=2000` (2,001 rows, 0 mismatches, identical series
     hashes), direct spot hashes at `t=3000,10000,50000,100000` all match the
     committed Round-13 spot hashes, **0 collisions** (`events=0`,
     `collisions_per_period=0`). Cost: 112,000,000 hypothetical direct
     cell-steps, 2,240,000 prefix verification cell-steps, 700,000 interface
     operations, 3 predictor base rows; direct spot-check evolution to
     `T=100000` uses 112,000,000 cell-steps. This is a sustained **periodic
     interface** schedule, emphatically not a collision schedule.
   - **Rule 54:** a 36-entry exact regenerative collision certificate over 8
     declared species (`creation 8`, `absorption 6`, `annihilation 2`,
     `unresolved_or_other 20`) with exact witnesses `S12+L -> L+R+R`,
     `R+S12m -> L+L+R`, `R+L -> []`, absorption `-> Q`. The declared
     interacting long-horizon configuration (`N=48000`, `T=10000`: one
     stationary `S12` and one `L` mover at certified alignment) has **one**
     prelude regenerative collision `S12+L -> L+R+R` in window `[32,120]`,
     then collision-free separation of one `L` and two `R` particles (21
     separation checks, 0 failures). Direct
     CA verification through `t_verify=300` matches the event-driven
     prediction on all 213 rows outside the collision window (0 mismatches);
     direct spot checks at `t=1000,5000,10000` match. Cost: 480,000,000
     hypothetical direct cell-steps; 14,400,000 prefix verification cell-steps
     (full direct horizon evolution for spot checks uses 480,000,000); 1
     collision lookup + 11 particle advances; 0 predictor base-lattice steps.
     `event_count=1`, `collision_recurrent=false`,
     `collisions_per_period=0`: **not a >=2-collision periodic schedule**.
5. **Microscopic conservation bridges** (`round12_conserved_bridge`):
   table-relative exact rational nullspace and microscopic additive/linear
   invariants are separated with exact searches and refutations. **Rule 184**:
   exact microscopic particle-number bridge proved (ring 8,190 states, open
   8,190 states, superposition 9,548 state-time checks; 0 failures; local
   continuity 0 failures). **Rule 54**: no nontrivial `Q`-valued
   translation-invariant local additive density for support `k <= 8` (and no
   staggered density `k <= 6`); mod-2 torsion (count nullity 1, mod-2 nullity
   2, 1 torsion-only vector); the table charge `[1,0,1,0]` requires the
   alignment-less emergent `R54-N01`, and total ones is not conserved
   (`1000 -> 1101`). **Rule 110**: resolved-table count nullity 3 is killed
   by velocity-moment equations (nullity 0); no `Q`-valued local additive
   density `k <= 8`; no nonzero raw-spin linear invariant over
   `GF(2),GF(3),GF(5),GF(7),Q` for `n=3..12`; zero-extending the 210
   unresolved residuals fails on 168/42/210 entries; no microscopic additive
   bridge in caps. **Sausedo-Solorio 2010** (full text obtained by this lane:
   UAEH institutional-repository PDF `https://www.uaeh.edu.mx/investigacion/productos/5158/ijmpc2010.pdf`,
   HTTP 200, 551,524 bytes, 12 pages, SHA-256
   `91da2a83cdd11a029aec779333cd23bb076b5b578904eefc03c33e24ebca41cd`;
   independently re-fetched by the coordinator with identical SHA-256,
   superseding the Stage-A source-audit abstract-only status): exact Table
   2/3/4 values and Eqs. (1)-(3) were transcribed and the printed system
   audited — of 83 printed relations only 76/83 have zero residual (3 use
   `alpha=14`; 4 have residuals `+4,+14,-14,-14`), the full 83+alpha system has
   nullity 0, and count+moment nullity is 0 (69/74 velocity-moment
   violations; the velocity-moment audit depends on external Martínez et al.
   2007 Table 2 speeds not embedded in committed data, D6); comparison with
   Round-11 is partial and name-identification-dependent (unique kinematic
   match gives −3 on N01 vs `xi_Ebar=-7`, so a simultaneous match is
   impossible). **Naive table candidates** (particle number, lab velocity
   sum, net mover count) are computed and refuted by exact witnesses.
6. **Closure-based cybernetic criteria** (`round12_cybernetic`): six base
   predicates `FIN, FF, TOT, SEP, FIX, ESC` with derived `STRONG, WEAK, HIER,
   FOREIGN, SUFFICIENT`; exact truth-table over 64 models (15 implications,
   95 non-implications, verdict functional). Proved theorems: `T1` sufficiency
   (`FIN AND FF AND TOT AND SEP` implies exact event-driven reproduction
   outside collision windows — 2,259 reproduction checks, 0 failures, 396 FF
   checks, 0 failures; one declared separation failure witness retained);
   `T2` bounded obstruction (`ESC` or not-`FIX` implies not strongly closed);
   `T3` width obstruction (Rule 90 span `2t+1`: no bounded-width rigid defect);
   `T4` compactness gap (`K=3`, 364 strictly increasing histories, infinitely
   many unbounded continuations, not decidable from finite history);
   `T5` failure precisions (each witness exact); `T6` intrinsic vs
   representation; `T7` one-round growth witness (bounded evidence: 7 species,
   max width 27 -> 3 new species max width 38, new species do not survive a
   second round). Representation witnesses: `w1` cap flip Rule 110
   (weak/strong/vacuous); `w2` background flip Rule 54 (vacuous vs
   strong); `w3` discovery procedure Rule 184 (2 vs 6 species, verdict
   unchanged); `w4` reflection equivalence Rule 204; `w5` objective
   background selection Rule 184. Panel verdicts: 110 weak; 54, 184, 204
   strong; 30, 45, 22, 90, 0, 255 vacuous. Rule-184 touching-shock witness
   (`delta=1` foreign; `delta=3` free passthrough) shows `TOT` on declared
   separated keys does not imply `SEP`. Rule 0/255 exhaustive (256 configs,
   ring 8): all map to uniform in one step and fixed.
7. **Composite hierarchy growth** (`round12_hierarchy`): exact provenance
   DAGs/composition layers/growth metrics (80 checks, 0 failures). Rule 110
   shows bounded growth (round-1 max new width 38, depth 1; round-2 relaxed
   max new width 45, depth 2; under declared `width_max=40` the width-41/45
   products escape caps: 3 species, 116 keys; accepted max width 37).
   Rule 54 grows through 4 rounds with width growth breaking at round 4 while
   depth continues, and multi-component minimization removes retained
   width-26 movers. Rule 184 shows no growth. Bench cross-lane confirms cap
   sensitivity (Rule-110 2-species weak closure under bench caps).
   **Unbounded hierarchy is open/conjectural**: finite data shows neither
   unbounded hierarchy nor asymptotic non-closure; explicit theorem schema
   (family `S_n`, computable `w_n -> infinity`, embedding/formation, canonical
   non-identification, persistence induction or cap-escape family) and finite
   obstruction requirements are recorded.
8. **Lean core** (`proofs/lean/Round12.lean`, `proofs/lean/round12/`):
   33 public theorems (+19 private auxiliary lemmas), no `sorryAx`, 49 Lake
   jobs in the default build. Kernel-checked: finite closure iteration
   monotonicity/inflation/cardinality/fixed point; phase-code injectivity and
   canonical rotation invariance/minimality; finite width-cap growth
   obstruction; Rule-110 table agreement and event-driven/ECA soundness;
   collision-table weight conservation and count-not-conserved; provenance key
   injectivity.
9. **Benchmark** (`round12_bench`): deterministic exact panel benchmark over
   9 rules, 7,202 seeds tested, 778 accepted, 12 unique species, 3 rounds,
   3 rules with species and 6 vacuous; background census 397 candidate
   orbits / 292,284 minimal words / 4,911 phase checks; 2,210 collision
   checks (3 detected, 34 probes); 222 event-driven checks 0 failures;
   9 transducers built / 3 skipped / 27 holdout checks 0 failures; no width
   growth or unresolved growth observed; failure cases/controls recorded
   (reflection excluded; patch consistency 0 failures).
10. **Source novelty audit** (`sources/round12_*`): 26 Round-12 claim rows;
    every ingredient (species/reaction closure, chemical organizations,
    particle systems, Rule-110 glider systems, BBS scattering algebra,
    Rule-54 charges, Rule-184 particle conservation, Sausedo-Solorio full-text
    glider-value equation, Pivato/Kari–Taati additive invariants, causal states,
    event-driven CA simulation) is prior; the only defensible novelty is
    **"partially novel at most"** for the exact finite formalism/canonical
    IDs/reconciliation, exact bounded closure traces/classifications,
    sustained-schedule obstruction certificates, exact conservation-bridge
    proofs/refutations and closure criteria. The Stage-A abstract-only
    Sausedo-Solorio entries were superseded during integration by the Stage-B
    full-text fetch (PDF hash re-verified; exact printed-relation audit
    recorded in `conserved_bridge`, source-audit claims C05/C19/C23/C26 and
    findings/sources addenda updated).
11. **Adversarial replication and specification audit** (`round12_adv`,
    `round12_spec_adv`): Stage-C fresh code replicated every central lane with
    exact checks 0 mismatches (closure-adv: 380/380 closure-model, 63 + 544
    direct Round-110 replays, 145 panel/bench, 20 + 1,997 recurrence + 40
    extended-sample + 24 + 213 prefix + 9,700 tail Rule-54/sustained checks,
    183 + 176 raw-spin + 54 local-additive + 27 open-block + 15 Sausedo
    conservation checks, 83 cybernetic, 58 hierarchy; verdicts: replicated,
    one cap-relative qualification, one qualified audit, data limits; global
    cross-lane ID identity refuted). Spec-adv: 664 schema contract checks
    (0 violations after integration repair), 656 additional checks (0
    violations), 127 exact rederivations, 32 reconciliation and 44 sustained
    checks (all 0 failures), 12 convention witnesses, 9 declaration gaps, 36
    ledger entries, 0 adjudicated overclaims; full details in §6.

## 2. Worked example: canonical ID reconciliation and one closure iteration

Take Rule 110's committed cross-lane mismatch. The Round-11 catalogue lists
`S01` with `(q=3, d=2, w=7)` on the ether `00010011011111`; the Round-11
collision table lists `R110-S05` for the same species and `R110-S01` with
`(q=4, e=-2, w=27)`. Applying the Round-12 canonicalization (quotient
spatial anchor, temporal phase, background-orbit rotation; reflection
forbidden because `reflected_rule(110)=124`):

- `S01` and `R110-S05` both canonicalize to `R110-d0db176d2662`
  (`q=3, d=2, w=7`);
- `R110-S01` (`q=4, e=-2, w=27`) has canonical ID absent from the catalogue;
- the emergent `q=30, e=-8` species (width 38) is likewise not in the
  catalogue.

Starting from the 8 rule-derived species, one exact `Phi` iteration over all
approaching pairs and 6 arity-3 probes produces 2,350 keys: 579 emergent new
species (17 new canonical species, widths 20..38), 192 annihilations, 60
resolved-to-known outcomes, 1,346 unresolved, 173 foreign cap escapes. Round
2 adds 15 more species and 13,448 more keys; round 3 hits the declared
`max_keys=16000` collision-domain cap (`domain_cap_escape`). In parallel the
resolved-table count-conservation nullspace shrinks from 3 to 0 because the
new species introduce independent stoichiometric constraints. Thus on Rule
110 the exact finite answer within the declared caps is: **no finite closure;
the vocabulary keeps growing and exhausts the declared collision-domain cap,
with 210 Round-11 unresolved entries still unresolved and no asymptotic
conclusion drawn.**

## 3. Sustained interacting long-horizon: obstructions and achieved periodic collision schedule

### 3.0 Obstructions for the two `round12_sustained` declared constructions

The original `round12_sustained` lane tested two declared constructions. For
those exact declarations, no periodic collision schedule with `>=2` collisions
per recurrence block exists within the declared caps; the certified traces are:

- **Rule 110**: a sustained **seven-domain periodic interface recurrence** on
  ring `N=1120`: `X_{t+4} = shift_{-2} X_t` with seven moving interfaces
  (phases `0,8,2,10,4,12,6`, cuts at
  `160,322,480,641,803,961,1109`), direct CA verification to `t=2000`
  (2,001/2,001 rows) and spot hashes at `t=3000,10000,50000,100000` matching
  the committed Round-13 direct evolution; **0 collision events**. Its value
  is a collision-free interface schedule plus a proved structural obstruction:
  every resolved committed-table collision has at most one outgoing species,
  so collisions cannot increase particle count and must terminate in a
  collision-free tail on any finite ring.
- **Rule 54**: an exact regenerative local reaction `S12+L -> L+R+R` (and
  mirror `R+S12m -> L+L+R`), and a declared interacting trajectory with one
  prelude collision `[32,120]` followed by exact free separation of `L+R+R`
  to `T=10000`, directly verified outside the collision window (213 rows, 0
  mismatches) and at `t=1000,5000,10000`.
- **Explicit obstruction for these two constructions:** neither has `>= 2`
  collisions per recurrence block; `collision_recurrent=false` and
  `collisions_per_period=0` are stored in both results and are preserved as
  the lane's honest negative result for those declared species tables.

### 3.1 Achieved periodic collision schedule (`round12_cycle`)

The sustained-interacting requirement is **achieved** by `experiments/round12_cycle/`
(independent fresh code, `data/results.json`, manifest, 10 claims, 6 tests):

- **Model:** Rule 54, background `00010111` (p=8, raw s=5, signed s=-3, L=8),
  vacuum-phase pattern `phase_r[i]=w[(i-r) mod 8]`, interfaces as sharp domain
  walls with charge `Q = phi_right - phi_left mod 8`. Two species:
  `I1` (charge +1, q=3, e=-1, velocity -1/3) and `I4` (charge +4, q=2, e=+2,
  velocity +1), both width 0, empty shape cycle.
- **Initial configuration:** ring `N=320` (= 40p); walls at cuts
  `[40, 96, 152, 208, 248]` with domain phases `[0,1,2,3,4]` starting at those
  cuts (cell 0 in wrap domain phase 4); charges `4,1,1,1,1` sum to `8=0 mod 8`.
  Initial row SHA-256 recorded.
- **Free kinematics certificate:** exact open-line simulation (`LINE_N=512`,
  `t=0..180`) certifies I1 upper-endpoint table
  `V={0:(0,0,-1),1:(3,2,2),2:(3,2,2),3:(3,2,2),5:(5,5,5),6:(8,8,7),7:(8,8,7)}`
  for valid residues `{0,1,2,3,5,6,7}` and linear center `c0+t` for I4 valid
  residues `{0,1,3,4,5,7}` — 2,353 checks, 0 failures.
- **Certified pair-collision lookup:** `I4+I1 -> I1+I4` elastic pass-through
  (charge 5 = 5 mod 8) at canonical merged-cut residue `r*=4`: a 5-step local
  line trace (offsets `-12..+12`, 25 bits/step); scattering shifts `I4 -3`
  per collision, `I1` time-offset `-4` (displacement `+4/3`); outgoing free
  line checks 3/3 pass.
- **Event schedule:** onsets `42, 87, 132, 163` at `x*=82, 124, 166, 194`
  (windows `[onset, onset+4]`, free resumes at `onset+5`: 47, 92, 137, 168).
  The arithmetic solver continuing past the block gives next event
  `t_onset=292, x*=0` = `42+250, 82+238 mod 320`, confirming schedule
  recurrence.
- **Base-block event-driven prediction:** matches direct radius-one ring CA on
  all 250 rows (`t=0..249`, 0 mismatches, identical direct/predicted series
  SHA-256) with 0 lattice stepping in the prediction path.
- **Recurrence/induction certificate:** direct ring CA gives
  `X_250 = shift_238(X_0)`; radius-one shift-commutation plus determinism
  yields `X_{t+250} = shift_238(X_t)` for all `t>=0`; direct checks at every
  `t=0..2250` pass (2,251/2,251, 0 failures). Hence the four-collision base
  block repeats forever: **4 collisions per 250-step recurrence block**
  (`>=2`; `collision_recurrent=true`, `periodic_collision_schedule=true`).
- **Long-horizon direct verification:** event-driven prediction to `T=100000`
  uses only free kinematics, the certified lookup trace and the recurrence
  (0 lattice rows; 1,600 collision events in `[0,100000)`, 2,000
  interface-block advances, 400 recurrence shifts). Direct prefix through
  `T_verify=2500`: 2,501/2,501 rows, 0 mismatches. Direct spot evolution to
  `T=100000`: rows at `t=25000, 50000, 75000, 100000` all match (0
  mismatches). Base-block direct verification: 250/250 rows, 0 mismatches.
- **Costs:** hypothetical direct `N*T = 32,000,000` cell-steps; direct
  verification actually used base block 80,000, prefix 800,320, and full
  spot/horizon evolution 32,000,000 cell-steps; prediction path uses 0
  lattice steps, 1,600 collision lookups, 2,000 interface-block advances,
  400 recurrence shifts.
- **Negative controls (all refuted):** single-cell flip at cell 100 (first
  mismatch t=1, 2 cells); pre-collision counters at t=47 (163 mismatch cells);
  wrong pair trace `r*=5` at t=42 (13 cells); wrong I1 counter at t=60 (1
  cell); tampered recurrence shift 237 rejected.
- **Scope:** the earlier Rule-110 table obstruction and Rule-54 8-species
  ether one-prelude obstruction remain valid for those declarations; this is a
  separate declared Rule-54 interface ontology, not a global uniqueness or
  asymptotic universality claim.

## 4. Deepest counterexamples and obstructions

- **Obstructions for the two earlier declared `round12_sustained`
  constructions** (not global): no periodic collision schedule in either
  (`R12SUS-006`); Rule-110 table outcome obstruction (`<=1` outgoing species
  for every resolved entry; 210/544 unresolved) (`R12SUS-004`); Rule-54
  8-species ether one-prelude collision (`R12SUS-003`).
- **Periodic collision schedule achieved (`round12_cycle`):** Rule 54 p=8
  interface ring N=320 has 4 elastic collisions per 250-step recurrence block
  (`onsets 42,87,132,163`), `X_{t+250}=shift_238(X_t)`, 2,251 recurrence
  checks 0 failures, prefix 2,501/2,501 direct rows 0 mismatches, spot checks
  at 25000/50000/75000/100000 all match, 1,600 events to T=100000 and 0
  predictor lattice steps (`R12CYCLE-*`).
- **Rule-110 closure non-termination within caps**: 8 -> 15 -> 30 species
  before `domain_cap_escape`; 610 primary foreign cap escapes in rounds 1-2
  all width 41..75 (> `width_max=40`); secondary 7 -> 10 -> 21 species, 116
  escapes width 41..45 (`R12R110-07/08/11`). Cap changes flip verdicts:
  Rule-110 `q_max 8->4` changes `weak_closure -> strong_closure`; horizon
  16 vs 64 flips strong/weak; Rule-54 background choice flips vacuous/strong
  (`R12PANEL-10`, `R12CYB` witnesses).
- **No microscopic additive bridge** for Rule 110 or Rule 54 within caps
  (Q nullspace 0 for `k<=8`; raw-spin linear nullity 0 for `n=3..12`; Rule-54
  mod-2 torsion only; total ones changes `1000->1101`) (`R12BRIDGE-*`).
- **Sausedo-Solorio printed relations inconsistent**: full text obtained (UAEH
  PDF, 12 pages, SHA-256 `91da2a83...`, coordinator re-fetch confirmed); only
  76/83 printed relations have zero residual; 3 use `alpha=14`; 4 residuals
  `+4,+14,-14,-14`; all-83+alpha nullity 0; count+moment velocity violations
  69/74 (external Martínez Table 2 speeds not embedded, qualified);
  Round-11 comparison partial/name-dependent (`R12BRIDGE-*`).
- **Hierarchy bounded evidence only**: Rule-110 width-41/45 products exceed
  `width_max=40`; Rule-54 width growth breaks at round 4 while depth
  continues; Rule-184 no growth; no unbounded-hierarchy claim (`R12HIER-*`).
- **Rule-110 reflection is not a symmetry** (`reflected_rule=124`); declaring
  reflection is rejected; canonical IDs preserve mirror distinction (`A6`,
  `R12CLOS-08`).
- **Compactness gap** (`K=3`; unbounded continuations from finite histories)
  and Rule-90 width obstruction `span=2t+1` (`R12CYB` T3/T4).
- **Finite-round vs asymptotic**: every lane explicitly labels bounded scans;
  no claim of asymptotic closure/non-closure/hierarchy is made.

## 5. Exact assumptions and conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring cell `i` is bit
  `i`, cell 0 leftmost, neighbours `i-1,i+1 mod N`; `shift_s(w)[i] =
  w[(i-s) mod p]` (patterns move right for `s>0`); open blocks zero-padded.
- Background: minimal temporal cycle of minimal-period spatial words; pure
  shift `F_R(B_t) = shift_s(B_t)`, temporal period `L = p/gcd(p,s)`; Rule-110
  ether `00010011011111`, `p=14`, raw `s=10`, signed `s=-4`, `L=7`.
- Defect `D_t = X_t XOR B_t`; rigid localized species with minimal temporal
  period `q`, displacement `d`, canonical normalized shape/step cycle,
  minimal window width; velocities reported as lab `d/q`, ether-frame residue
  `(d-sq) mod p`, and raw `(d-sq)/q` separately.
- Closure: language state `L=(rule, backgrounds, species set S, reaction table
  R keyed by species pair/alignment/separation scale/horizon plus declared
  arity-3 probes, conservation basis C, caps, provenance DAG)`; update
  operator `Phi`; closure modalities `strong_closure`, `weak_closure` /
  `round_fixed_point`, `hierarchy`, `non_closure`, `vacuous`; outcome classes
  `annihilation`, `resolved_known`, `non_colliding`, `emergent_resolved`
  (known/new), `unresolved`, `foreign` (cap escape witness); species
  vocabulary closure vs grammar closure vs track closure kept distinct.
- Canonical IDs: `R{rule}-{sha256(canonical payload)[:12]}` with collision-free
  prefix registry; reflection quotiented only when `reflected_rule(R)=R`.
- Sustained schedule requirement: `>= 2` collisions per recurrence block;
  direct prefix verification plus exact recurrence/induction certificate;
  cost units separated (cell-steps vs event operations regardless of wall
  clock).
- Exact caps recorded in every lane's `manifest.json`/`data/results.json`;
  bounded scans never establish asymptotic or universal claims; labels follow
  `proved`/`independently reproduced`/`numerically supported`/`conjectural`/
  `refuted`. No quantum/SR/physics, completed-theory, physical-constant,
  agency or biological-boundary claims.

## 6. Adversarial replication and specification audit

**C1 `round12_adv` (fresh code, no target-lane imports, AST-audited; 6,605
check counts across 15 target artifacts, 0 mismatches):**

- Verdicts: `round12_closure_model` **replicated** (380 checks, 0 mismatches;
  17 Round-11 collision records independently partitioned into 17 canonical
  classes; 23/23 mapping rows field-consistent; 334 resolved rows rank
  7/nullity 3; committed basis 1,002/0); `round12_rule110_closure`
  **replicated** (own p≤14 census 32,766/32,476/36/5; all 30 species
  structurally checked; all 544 committed Round-11 entries re-evaluated
  directly — onset, residual cells/span, outcome class, unresolved last-window
  vectors — 0 mismatches; round-2 15,798 keys not all re-evaluated directly,
  arithmetic/status/witness-level checks only); `round12_panel_closure` /
  `round12_bench` **replicated with cap-relative qualification** (145 checks 0
  mismatches; differences on Rules 22, 45, 54 are declared-cap/background/
  seed-cap differences); `round12_sustained` Rule-110 **replicated** (1997/1997
  recurrence checks, 4/4 spot hashes to `T=100000`, flip-575 control, 20
  extended-sample entries); `round12_sustained` Rule-54 **replicated** (own
  stationary `w=12` scan uniquely selects S12; prefix 213/213 rows, first
  divergence t=32, tail 9,700/9,700 rows, 3/3 spot hashes, final particles and
  negative controls match); `round12_conserved_bridge` **replicated with one
  qualified audit** (183 + 176 raw-spin + 54 local-additive + 27 open-block +
  15 Sausedo checks 0 mismatches; velocity-moment 69/74 depends on external
  Martínez Table 2 speeds absent from committed data); `round12_cybernetic`
  **replicated** (83 checks 0 mismatches; 64-model truth table; 15 valid
  implications; exact verdict counts; Rule-90 span, Rule-204 identity,
  Rule-184 touching shock); `round12_hierarchy` **replicated with data
  limits** (58 checks 0 mismatches; 5 stored-edge DAGs recomputed; Rule-54
  widths `[7,8,26,19]`, depths `[1,2,3,4]`; 4/4 Round-110 witness replays;
  H-ALIAS-01 source-inspection only; unminimized DAG has no stored edge list).
- **Global-ID claim refuted:** 7 exact witnesses show canonical species IDs
  are lane-local hashes of different declared payloads (A1 vs bench/cybernetic
  vs sustained namespaces; e.g. `R110-d0db176d2662` vs `R110-5ae936beac9d` for
  `q=3,d=2,w=7`). Cross-lane joins require exact kinematics/canonical shape
  cycles or declared alias maps.
- Discrepancies recorded: **D1** lane-local ID namespaces; **D2** A1 23-row
  mapping omits retained Rule-54 emergent `R54-N01` (canonical
  `R54-2bc507f9e5c7` in hierarchy/panel; also 8 decomposable-removed records
  absent); **D3** bounded A3-panel vs A6-bench verdict differences on Rules
  22/45/54; **D4** sustained Rule-110 certificate references committed
  Round-13 domain-sim data (SHA-256 recorded); **D5** neither sustained
  construction meets `>=2` collisions per recurrence block (0 and 1 prelude
  collision — independently confirmed); **D6** Sausedo velocity-moment audit
  depends on unembedded external Table 2 speeds; **D7** B4 H-ALIAS-01
  source-inspection-only; **D8** B4 unminimized branch DAG lacks stored edges.

**C2 `round12_spec_adv` (read-only convention/axiom/schema audit + independent
exact re-derivation):**

- Totals after integration repair: 664 schema contract checks **0
  violations** (initial audit found one: cybernetic CYB-05 compound status
  label, repaired to `refuted`), 656 additional checks 0 violations, 127
  exact re-derivation checks 0 failures (12/12 Rule-110 catalogue species
  seed trajectories, 14/14 retained collision species, 544-entry counts
  96/238/210, 7 exact collision replays, exact rational nullspaces Rule-110
  353/rank 7/nullity 3/moment 10/0, Rule-54 16/3/1, Rule-184 alt 5/1/1 and
  zero 1/0/1, local additive Q-dimensions (Rule 184 nontrivial 1 for k=1..8;
  Rules 54/110 0; Rule 170 2^(k−1)), raw-spin linear nullities over 65,472
  state enumerations), 32 reconciliation checks 0 failures, 44 sustained
  checks 0 failures, 12 convention witnesses, 9 declaration gaps, 36 ledger
  entries, **0 adjudicated overclaims**, 0 positive quantum/SR/physics hits,
  0 positive novelty claims.
- Ledger after repair: 22 consistent, 10 needs_qualification, 2
  consistent_with_declared_scope, 1 consistent_with_hygiene, 1
  consistent_with_qualification, 0 conflict; 5 non-contract hygiene
  deviations remain (manifest lane vs owner in bench/sustained, owner vs board
  lane in cybernetic/hierarchy, 13 shared bare claim IDs across four lanes —
  uniquely prefixed in the integrated ledger).
- Convention findings: ECA rule/ring/shift/ether agree; signed `s=-4` and
  ether-frame residues are reported only by a subset of lanes; three ID
  namespaces coexist; panel `strong_closure` for Rules 45/22/170/204 is
  empty-domain degenerate (flagged); hierarchy strict-width flag is
  max-width/cap-sensitive; Rule-110 secondary round-2 strict increase false;
  no bounded-asymptotic overclaim; no hidden lattice simulation.
- **Sausedo-Solorio conflict resolved at integration:** the Stage-A source
  audit (abstract-only) vs Stage-B `conserved_bridge` (full 12-page UAEH PDF,
  SHA-256 `91da2a83...`, 551,524 bytes) contradiction was resolved by
  independently re-fetching the URL and verifying the identical hash, then
  updating `sources/round12_claims.tsv` C05/C19/C23/C26 and the
  findings/sources addenda to record the supersession. Source-audit row count
  remains 26. No remaining conflict.
- Integration repairs applied: CYB-05 status → `refuted` (cybernetic manifest
  refreshed); conserved_bridge Stage-A note updated (`absent_in_this_worktree
  = []`, historical `absent_at_lane_start` retained; run_all regenerated
  results/manifest); Sausedo conflict resolved as above; spec-adv core/tests
  updated to the integrated 163-row top-level R12 claims state (93
  experimental + 26 source + 13 Lean + 14 closure-adv + 17 spec-adv) and
  rerun deterministically (results/manifest refreshed). Remaining
  qualifications: D1–D8 above, lane-local ID namespaces, A1 omission of
  R54-N01, cap-relative panel/bench differences, Sausedo comparison
  name-dependence, and the un-recomputed (arithmetic/witness-checked only)
  Rule-110 round-2 full key set.
- **Note on Stage C timing:** the Stage-C adversarial lanes (`round12_adv`,
  `round12_spec_adv`) audited the Stage-A/B Round-12 lanes before the added
  `round12_cycle` lane; their D5 finding ("neither B1 construction meets the
  >=2-collisions-per-block target; 0 and 1 prelude collisions") remains an
  accurate audit of `round12_sustained`. The subsequent `round12_cycle` lane
  supplies the missing periodic collision schedule with its own exact
  certificates/tests/manifest (see §3.1); the earlier obstructions remain
  preserved.

## 7. Open map and next decisive experiment

- **Resolved in this work:** sustained interacting long-horizon periodic
  collision schedule (4 collisions per 250-step block, `T=100000`,
  `round12_cycle`), with earlier `round12_sustained` obstructions preserved for
  their declared constructions; exact species canonicalization/IDs and
  Round-11 reconciliation; bounded Rule-110 closure iterations and 13-rule
  panel classification; microscopic conservation bridges/obstructions; closure
  cybernetic criteria; bounded hierarchy evidence; Lean Round12 core;
  adversarial replication and source-audited novelty.
- **Open:** asymptotic closure vs unbounded hierarchy of Rule-110 composite
  vocabulary; cap-independent classification; microscopic additive charge
  bridge for Rule 110/54; resolved full-text Sausedo-Solorio comparison with
  unambiguous glider-name mapping (printed-relation audit complete; Round-11
  correspondence remains partial/name-dependent); maximal/complete species
  catalogues; multi-body composition laws; global cross-lane canonical ID
  namespace unification (currently lane-local payload hashes; joins via
  kinematics/aliases); classification of all periodic collision schedules
  across rules/backgrounds and whether elastic interface events can be
  combined with the 8-species particle reactions in one grammar.
- **Next decisive experiment:** extend the certified interface/particle
  ontology to a multi-rule, multi-background survey of periodic collision
  schedules with exact recurrence/induction certificates; in parallel attempt a
  declared-cap extension of the Rule-110 collision table resolving the 210
  unresolved entries enough to admit a regenerative cycle, or prove an
  obstruction conditional on the resolved-outcome at-most-one-outgoing
  property, and test whether `round12_cycle`-type elastic interface events
  compose with `round12_sustained` particle reactions in a single exact
  closure language.

## 8. Reproduction and verification

- Integrated lane tests: `tests/test_round12_*.py`; manifests checked by
  `tools/verify_manifests.py` (`round12_hashes`); claims rebuilt by
  `tools/build_claims.py` (`R12*` prefixes); `bash tools/reproduce.sh --quick`
  runs the full test suite, Lean build (including `Round12`, 49 jobs) and
  manifest verification; `--full` includes Round-12 Stage A/B/C waves.
- All Round-12 lane results are deterministic exact outputs of their
  `python3 -m experiments.round12_<lane>.run_all` commands; source/results
  SHA-256 hashes are in each lane `manifest.json`.
- Final integrated counts at the Round-12 checkpoint: `claims.tsv` 2,629
  claims (173 Round-12: 127 proved, 27 independently reproduced, 11 refuted,
  8 conjectural); 13 Round-12 ledgers; 11 Round-12 experimental manifests
  (100 manifest hashes); Lean build 49 jobs; quick suite 2,029 tests across
  170 files, 0 failures. Stage-C verdicts are preserved in
  `experiments/round12_adv/` and `experiments/round12_spec_adv/` (integrated
  post-repair state: 0 contract violations, 5 hygiene deviations, 36 ledger
  entries, 0 adjudicated overclaims).
