# Round 12 — Iterated particle-ontology closure and sustained interacting long-horizon dynamics

Goal id `mxyur03v-2jhokw`. All arithmetic is exact Boolean/integer/rational
(plus SHA-256 over deterministic ASCII); floating point is not used; every
number below is a finite certificate under declared caps unless explicitly
marked `proved` (kernel-checked Lean) or `conjectural`/open. Status labels:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.

## 1. Short answer (strongest defensible result)

**The iterated particle-ontology closure procedure is now formally defined and
executed with exact certificates on Rule 110 and a 13-rule ECA panel, and the
decisive sustained-interacting requirement is settled as an explicit
obstruction for the declared constructions rather than overclaimed.**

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
   as 54/90 quotient reflection only when declared.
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
4. **Sustained interacting long-horizon** (`round12_sustained`): the
   task-standard requirement was a non-trivial recurring collision schedule
   with **>= 2 collisions per recurrence block**, direct prefix verification,
   and an induction/recurrence certificate or explicit obstruction. **No such
   collision schedule is achieved in either declared construction; the
   obstruction is certified explicitly:**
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
     separation checks, 0 failures mainly because masks stay disjoint). Direct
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
   bridge in caps. **Sausedo-Solorio 2010** (abstract/metadata only; full text
   inaccessible): of 83 printed relations only 76/83 have zero residual (3 use
   `alpha=14`; 4 have residuals `+4,+14,-14,-14`), the full 83+alpha system has
   nullity 0, and count+moment nullity is 0 (69/74 velocity-moment
   violations); exact values/equation remain unverified and cannot be claimed
   as agreement or disagreement. **Naive table candidates** (particle number,
   lab velocity sum, net mover count) are computed and refuted by exact
   witnesses.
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
    Rule-54 charges, Rule-184 particle conservation, Sausedo-Solorio abstract
    only, Pivato/Kari–Taati additive invariants, causal states, event-driven
    CA simulation) is prior; the only defensible novelty is **"partially
    novel at most"** for the exact finite formalism/canonical IDs/reconciliation,
    exact bounded closure traces/classifications, sustained-schedule
    obstruction certificates, exact conservation-bridge proofs/refutations and
    closure criteria. Sausedo-Solorio full text remains inaccessible (the
    exact per-glider values and collision equation are unverified).
11. **Adversarial replication and specification audit** (`round12_adv`,
    `round12_spec_adv`): see §6 (independent fresh-code replication and
    convention/axiom audit; exact verdicts and any qualified items are
    preserved in the lane results and claim ledger).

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

## 3. Sustained interacting long-horizon: strongest honest certificate

The requested decisive experiment was a trajectory with a non-trivial periodic
collision schedule (>= 2 collisions per recurrence block), predicted to
`T >= 10^4-10^5` with direct prefix verification and an induction certificate.
What is certified instead, exactly and completely:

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
- **Explicit obstruction**: neither has `>= 2` collisions per recurrence
  block; `collision_recurrent=false` and `collisions_per_period=0` are stored
  in both results and reported as the lane's central negative result. The
  Rule-54 regenerative entry is the concrete raw material for the next
  experiment (a ring returning to its declared particle state up to a
  spacetime shift with at least two regenerative collisions per period).

## 4. Deepest counterexamples and obstructions

- **No periodic collision schedule** in either declared construction
  (`R12SUS-006`); Rule-110 table outcome obstruction (`<=1` outgoing species
  for every resolved entry; 210/544 unresolved) (`R12SUS-004`).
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
- **Sausedo-Solorio printed relations inconsistent**: only 76/83 have zero
  residual; 4 residuals `+4,+14,-14,-14`; all-83+alpha nullity 0; count+moment
  velocity violations 69/74; full text inaccessible (`R12BRIDGE-*`).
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

(Stage C: `round12_adv` fresh-code replication and `round12_spec_adv`
convention/axiom/schema audit. Exact verdicts, field-check counts,
discrepancies and qualifications are recorded in their lane results and
claims; this section is finalized after their merge.)

## 7. Open map and next decisive experiment

- **Open:** periodic collision schedule with `>= 2` collisions per recurrence
  block (Rule 54 using the certified `S12+L -> L+R+R` production rule, or a
  Rule-110 construction outside the committed table); asymptotic closure vs
  unbounded hierarchy of Rule-110 composite vocabulary; cap-independent
  classification; microscopic additive charge bridge for Rule 110/54;
  full-text comparison with Sausedo-Solorio 2010; maximal/complete species
  catalogues; multi-body composition laws.
- **Next decisive experiment:** build a finite ring of rule-54 solitons with
  at least two certified regenerative collisions per period returning to the
  declared particle state up to a spacetime shift (e.g. two `S12` emitters
  and timed `L` movers with certified collision entries), prove the event
  schedule repeats inductively, verify directly over at least one period plus
  several recurrences, and record exact cost separation; in parallel attempt a
  declared-cap extension of the Rule-110 collision table that resolves the 210
  unresolved entries enough to admit a regenerative cycle, or prove an
  obstruction conditional on the resolved-outcome at-most-one-outgoing
  property.

## 8. Reproduction and verification

- Integrated lane tests: `tests/test_round12_*.py`; manifests checked by
  `tools/verify_manifests.py` (`round12_hashes`); claims rebuilt by
  `tools/build_claims.py` (`R12*` prefixes); `bash tools/reproduce.sh --quick`
  runs the full test suite, Lean build (including `Round12`, 49 jobs) and
  manifest verification; `--full` includes Round-12 Stage A/B/C waves.
- All Round-12 lane results are deterministic exact outputs of their
  `python3 -m experiments.round12_<lane>.run_all` commands; source/results
  SHA-256 hashes are in each lane `manifest.json`.
