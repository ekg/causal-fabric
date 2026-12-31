# The Fabric of Sustained Generative Organization — Necessary Fabric Program

*Program brief and living synthesis. Governing vision: [`DIRECTION.md`](DIRECTION.md).*
*Current snapshot: Necessary Fabric Stage 1 (reworked finite operational core,
retention/resource theorems, diverse-rule discovery, geometry response).*

## Orientation record (required by AGENTS.md)

Stage-1 orientation is recorded in `notes/necessary_fabric/stage1/orientation.md`.
Summary:
1. **Conceptual question from `DIRECTION.md`:** what must a world's causal
   fabric support for sustained, generative organization to exist, without
   assuming a primitive global clock, foliation, spatial lattice, metric,
   dimension, fixed graph topology, or physical substrate? Which requirements
   are necessary across explicit admissible realizations, contingent on
   implementation/representation/observer access, and what extra axioms would a
   geometrical/quantum/gravitational lift require?
2. **Alternatives/assumptions:** organization could be an observer artifact;
   persistence can be static, periodic, functional under replacement, or
   generative accumulation; fast low-diameter broadcast can mimic geometry;
   external supplied geometry can differ from internal organization-relative
   geometry; viability/exclusion is distinct from evolutionary selection.
3. **Advance/boundary/failure:** advance is an exact operational framework plus
   non-tautological conditional necessary/resource results and controlled
   geometry-response/discovery findings with exact witnesses and boundaries;
   failure/redirection is recorded if results reduce to definitions or
   artifacts.
4. **Avoiding count/checklist progress:** theorem/tamper/certificate/Lean counts
   are verification scaffolding, not progress; the measure is conceptual answer,
   scope honesty, and surviving exact/adversarial checks.
5. **Unresolved:** general/asymptotic organization theory, adaptive/policy
   repair necessity, broader cost/fabric response laws, physical lifts (all
   unclaimed), full-text prior-art theorem reading.

## Stage-1 operational framework (`core.py`)

- **Local-event worlds:** `LocalEvent(name, reads, write, rule, cost)` reads
  declared sites plus old write site and writes exactly one site; disabled event
  returns `None`; histories are finite event/protocol action words; rational
  event costs are explicit costs, not global time.
- **Observer/intervention interface:** read sites + action alphabet; exact
  `observation_trace` (initial projection, observation after each successful
  action, terminal disabled event marker preserving prior observations);
  finite-product `interface_bisimulation` for all finite words; adaptive
  strategies add no power beyond all finite words for this deterministic model.
- **Adaptive causal networks:** `AdaptiveNetworkSpec` maps directed signal-site
  pairs to local topology-register sites; register value 1 enables the link;
  propagation events read registers. Active causal topology is a function of
  evolving local state, not a fixed supplied graph.
- **Organization profiles:** internal closure, single-damage
  recovery/repair with exact budget, expanded-role generativity,
  `periodic_persistence_profile` (reachable organization-state cycle),
  `accumulation_profile` (strictly expanding role chain), and
  `functional_replacement_profile` (changed state same declared role readout).
- **Realization/representation layers:** observable behavior/interventions,
  causal realization (events/topology/realization cost), and geometric/other
  representation (operational-distance matrices, fixed supplied model, internal
  organization-relative geometry) remain distinct.

## Stage-1 results (all finite exact unless scoped)

### Lane A — persistence, repair, periodic/functional/accumulation
Five controls: dying (closed true, recoverable false, generative false, 1
state), static (closed/recoverable vacuously, non-generative, 1), noisy (closed/
recoverable, non-generative, 2), repair (closed/recoverable max cost 1,
non-generative, 1), reproductive_repair (closed/recoverable/generative, 3).
Richer profiles: periodic oscillator cycle length 2 (`[0,1]->[1,1]` via
`toggle0` twice); functional replacement witness `["set1"]` to `[1,1]` preserving
role readout; accumulation chain `[1,0,0]->[1,1,0]->[1,1,1]` via
`["reproduce1","reproduce2"]` (roles `[0]->[0,1]->[0,1,2]`, 2 growth events).
Round 14/15 lineage is restated without primitive cellular/global time.

### Lane B — conditional retention and generative resource lower bound
- Retention: common repair word restores all states in subset `S` after damage
  only if damage preserves behavioral distinctions on `S`. Lean
  `recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`,
  `repair_restores_empty_continuation` (all no axioms). Positive witness
  `scramble1`/`clear1`; collapse boundary `erase0` (no common word length<=3);
  64-combination enumeration (4 universal restore pairs, 0 collapsed). Hidden
  label repair `[]`/`["set0"]` evades common-policy necessity (F3).
- Resource lower bound: one-site-write local-event world accumulating `k` new
  active roles needs >= `k` events and, under additive cost model min cost
  `cmin`, cost >= `k*cmin` (Lean `generative_event_lower_bound`,
  `generative_cost_lower_bound`; standard Mathlib axioms only). Tight witnesses:
  uniform 2 events/cost2; weighted site costs 2+3=5; redundant storage 1
  event/cost3; chain shortcut cost2 preferred (1 event/cost2), cost4 weighted
  optimum stays base chain cost3 despite 1-event shortcut; nonlocal broadcast
  boundary violates local lower bound by 1.
- Observer pair: direct vs relay bisimilar on read sites `{0,2}`, actions
  `pulse,reset1,toggle` (relation size 6), pulse costs 1 vs 2, hidden h 0 vs 1;
  minimum enabled one-step costs both 1.

### Lane C — diverse worlds and blinded labs
C1 feature lab: 7/7 exact, committed tree before reveal, no confident wrong,
generic query descriptions, separate `lab_observer.py`. C2 diverse-rule
discovery: 25 train worlds (5 fabrics × 5 train rules `const0,const1,identity,
copy,or`), 10 query worlds on held-out `xor,majority` across geometric
(`cycle5,path5,grid2x3`) and low-diameter (`star5,complete5`) fabrics; separate
stdlib-only `lab_observer_discovery.py` reads public transition tables only,
commits before reveal, exact 10/10 persistent/generative/core/max discoveries
(0 mismatches). By heldout rule xor true 3/5, majority 1/5; by fabric class
geometric 2/6, low-diameter 2/4. Finite n<=6 evidence; not universal emergence.

### Lane D — common fabric and dynamical geometry
Matched 8-signal-site fabrics (9 local sites including one persistent flag
site): ring source-0 `[0,1,2,3,4,5,6,7]->[0,1,2,3,1,2,3,4]` (sum 28->16 delta
12; all-pairs 224->194 delta30; pair 0->4 4->1); star hub 7->7 delta0; leaf1
13->12 delta1 (pair 1->2 2->1), diameter 2. Full-interface signal observer
separates baseline/shortcut with `["short_forward"]` (relation size 4); reading
flags separates at empty word; restricted interface excluding short_forward is
bisimilar (size 24). Fixed supplied model 0->4=4 vs internal geometry 1.
Adaptive topology-register world installs/removes link 0->2 changing 0->3
distance `3->2->3` and restoring initial state. No physical curvature/dimension/
universal geometry claim.

### Lane E — conditional lifts/source scope
Five lift interfaces (relativity, shared geometry, quantum, gravity,
biological/engineered) record explicit extra axioms A1–A4/B1–B3/C1–C3/D1–D4/
E1–E2; all `claimed_this_stage=false`. Source review abstract/metadata-level
only (`prior_art/source_review.md`); full-text theorem-label debt explicit; no
priority, physical, quantum-gravity, or agency claim.

### Lane F — adversarial/foundational synthesis
F1 static/noisy scalar trap; F2 low-diameter/geometry conflation; F3 hidden-label
repair boundary; F4 behavior vs realization distance; F5 resemblance/label
leakage mitigations; F6 fixed external model vs internal geometry plus
full-interface separation witness. Disagreements and refuted claims preserved;
no universe-resemblance selection.

## Verification / audit status

`verifier.py` PASS (9 checks, 0 errors, 61 tamper probes, 10 categories);
`check_stage1.py --json` PASS from repo root and `/tmp`; pytest 13 passed;
Lean compile rc0 with axioms verified (3 retention/correspondence declarations
no axioms; 2 resource theorems standard Mathlib axioms); 3 accessible SVGs
matching raw semantics. Independent review P1/P2 and auditor-rejection rework
are recorded in `notes/necessary_fabric/stage1/audit/*.md`; prior Stage 1–6
necessary-causal-geometry artifacts and root `claims.tsv` preserved
byte-identically.

## Next directions (findings may redirect)

1. General/asymptotic organization and resource theory beyond finite n<=6 and
   one-site deterministic worlds; stochastic/alternative local models.
2. Observer-adaptive/policy-relative necessity and repair conditions; hidden
   channel/access tradeoffs.
3. Broader cost models and intervention-interface comparisons; shared-fabric
   response laws and scale behavior.
4. Explicit physical/quantum/gravity lifts only with stated additional axioms;
   remain unclaimed.
5. Preserve independent/adversarial exploration and historical refutations; do
   not treat theorem/tamper counts as conceptual progress.

## Stage-2 addendum — policy classes, scaling, interface access

Stage 2 nests under `experiments/necessary_fabric/stage1/stage2/` and
`notes/necessary_fabric/stage1/stage2/`, preserving frozen Stage-1 artifacts
(Stage-1 manifest living-doc hashes refreshed only).

- **Policy classes:** exact finite product-state BFS on common-repair,
  noncollapsing and collapsing worlds. Common repair word exists on control;
  noncollapsing pair has no common word but deterministic state-feedback and
  full/site0 observation policies succeed, coarse observation fails, hidden
  label succeeds; collapsed pair fails every deterministic policy based only on
  damaged state/observation, while hidden original-class label succeeds.
  Lean no-axiom theorems `state_feedback_policy_retains_distinction` and
  `observer_policy_retains_distinction` extend retention to these policy classes.
- **Scaling/interface:** parametric ring source-sum delta grows from 12 at n=8
  to 992 at n=64 while star hub delta stays 0 and leaf delta 1 (diameter 2);
  formulas verified against independent exact BFS for n<=10. Observer-interface
  ladder n=8: restricted signal interface excluding `short_forward` bisimilar
  (relation24), full interface separates witness `["short_forward"]` (relation4),
  flag reading separates at empty word, min actions 0/1/none.
- **Asymptotic scope:** Stage-1 all-n Lean resource bounds apply over all finite
  n/Q; parametric finite-family formulas exact to n=64; infinite-state/unbounded
  history theory explicitly scoped/open requiring extra assumptions.
- **Dispositions:** `notes/necessary_fabric/stage1/stage2/dispositions.md`
  explicitly disposes every carried-forward tension and open question. No
  physical/quantum/gravity claim.

## Stage-3 addendum — adaptive policies, stochastic local events, bounded observation, multi-family response

Stage 3 nests under `experiments/necessary_fabric/stage1/stage2/stage3/` and
`notes/necessary_fabric/stage1/stage2/stage3/`, preserving Stage-1/Stage-2
frozen files (Stage-1 manifest living-doc hashes refreshed only).

- **Adaptive observation-history synthesis:** exact belief-state AND-OR
  reachability; active_probe world admits adaptive sensor-history policy where
  common-word and one-step sensor policies fail; collapsing pair recoverable
  with pre-damage observation memory but not post-damage deterministic policy;
  Lean `history_policy_collapsed_prefix_cannot_restore_distinguishable`
  (no axioms).
- **Stochastic local events:** exact rational probabilities distinguish
  positive recovery (risky 1/2), almost-sure recovery (retry eventual1,
  steps 1/2,3/4,15/16), failure absorption (noisy survival 1/2,1/4,1/16,
  eventual failure1), and pathwise accumulation lower bound (growth within1=0,
  optimal 2-step prob1/4, bound2).
- **Bounded counter boundary:** for every B=1..8, W_{B+1} and W_{B+2} have
  identical at_bound traces up to length B and minimal distinguishing length
  B+1; no uniform finite observation depth identifies arbitrary unbounded bound
  without extra assumptions.
- **Multi-family response/interface scaling:** n=6 responses ring delta6,
  path delta4, grid2x3 delta2, star hub0/leaf1 delta1, complete delta0;
  restricted ring interface relation size =3n for n=4..10 (12..30), full
  relation4 witness `["short_forward"]`, flag relation1 witness `[]`, min
  actions None/1/0.
- **Dispositions:** every carried Stage-2 tension/open question addressed or
  explicitly scoped/open in `notes/necessary_fabric/stage1/stage2/stage3/dispositions.md`;
  no physical/quantum/gravity claim.

## Stage-4 addendum — finite-horizon stochastic POMDP, infinite-site nonuniformity, bounded-eccentricity response law

Stage 4 nests under `experiments/necessary_fabric/stage1/stage2/stage3/stage4/`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/`, preserving Stage-1–3
frozen files (Stage-1 manifest living-doc hashes refreshed only).

- **Stochastic POMDP:** exact rational finite-horizon belief-DP over
  `(orig_role0,current_role1,sensor)` with sensor observation and restoration
  goal `current_role1==orig_role0`; deterministic probe H0..4 optimal success
  `1/2,1/2,1,1,1`; noisy p=1/4 `1/2,1/2,3/4,3/4,27/32`; p=1/2 all `1/2`;
  pre-damage observation memory p=1/4 gives H2/3/4=`1` vs no-memory
  `3/4,3/4,27/32`.
- **Infinite-site uniformity:** line repair min events `n-1` for n=2..12; for
  every finite budget B choose n=B+2 to require B+1>B, so per-n recoverability
  does not imply a finite uniform repair budget over unbounded site families.
- **Bounded-eccentricity response law:** source eccentricity <=2 plus one
  directed shortcut decreases source distance sum by at most1; exhaustive all
  directed graphs n=2,3,4 gives 8292 eccentricity<=2 source cases, 24772 checks,
  0 violations, max delta1. Eccentricity>2 counterexamples ring6 delta6,
  ring8 delta12, path6 delta4 show no universal cap1 law.
- **Lean:** `NecessaryFabricStage4.lean` proves bounded-counter
  `bounded_counter_no_uniform_finite_depth` and
  `bounded_counter_separating_word` (standard axioms only).
- All six carried Stage-3 tensions/open questions disposed in Stage-4
  `dispositions.md`; general infinite-state/stochastic/shared-fabric laws remain
  open/scoped, all physical/quantum/gravity lifts unclaimed.

## Stage-5 addendum — plateau resolution, infinite-horizon values, one-shortcut identity, infinite-site limit

Stage 5 nests under `experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/`, preserving
Stage-1–4 frozen files (Stage-1 manifest living-doc hashes refreshed only).

- **H2/H3 plateau resolved:** H2 one probe+repair 1-p=3/4; H3 two-probe Bayes
  =1-p=3/4 (both-wrong agreement error; mixed tie 1/2); H4 three-probe
  majority 27/32. Majority odd p=1/4 values 3/4,27/32,459/512,...,131895783/134217728
  tend to1. Infinite-horizon noisy-probe supremum: p=1/4→1, p=1/2→1/2,
  p=3/4→1, p=0→1; pre-damage memory=1 for all p; at p=1/2 no-memory limit1/2.
- **Exact single-shortcut identity:** d_new(s,v)=min(d(s,v),1+d(t,v)) and
  Delta=sum max(0,d(s,v)-1-d(t,v)); algebraic proof plus exhaustive all
  directed graphs n=2,3,4: 49544 source-target checks, 197776 vertex checks,
  0 violations, max delta2; eccentricity≤2 cap1 is a corollary; ring6=6,
  ring8=12, path6=4, star6=1.
- **Symbolic infinite-site limit:** line repair cost n-1 for n=1..14; infinite
  path sites Nat has every target k reachable in k events, no finite word
  activates all infinitely many sites, and no uniform finite budget; explicit
  uniformity/finiteness assumptions required for infinite-site claims.
- All six Stage-4 tensions/open questions disposed in Stage-5 `dispositions.md`;
  continuous/general POMDP controllers, general infinite networks, multi-shortcut/
  adaptive fabric laws remain open/scoped; all physical/quantum/gravity lifts
  unclaimed.
