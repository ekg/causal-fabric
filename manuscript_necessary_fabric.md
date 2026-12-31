# The Fabric of Sustained Generative Organization — Stage 1 Manuscript

*Stage 1 working synthesis. Governing vision: [`DIRECTION.md`](DIRECTION.md).*
*This revised manuscript supersedes the pre-rework Stage-1 text after independent
auditor rejection; it records exact results and explicit scope limits.*

## 1. Question and orientation

`DIRECTION.md` asks what computation's existence requires of the world. Stage 1
asks what a world's causal fabric must support for **sustained, generative
organization** to exist, without assuming a primitive global clock, foliation,
spatial lattice, metric, dimension, fixed graph topology, or physical substrate.
We separate observable behavior/interventions, causal realization, and
geometric/other representation; distinguish supplied, recoverable, intrinsic,
necessary, emergent, and representation-invariant structure; and make no
physical, quantum, gravitational, agency, or evolutionary-selection claim.
Orientation details: `notes/necessary_fabric/stage1/orientation.md`.

## 2. Operational framework without primitive global time

`core.py` makes finite asynchronous local-event worlds explicit:
- a `LocalEvent` reads declared sites plus its write site and writes exactly one
  site; a disabled event returns `None`;
- histories are finite event/protocol action words; event costs are exact
  rationals/integers, not clocks;
- observer access is a read-site list and action alphabet; `observation_trace`
  records initial observation, every successful-event observation, and a
  terminal disabled-event marker while keeping prior observations;
  `interface_bisimulation` checks all finite words by exact finite product BFS;
- `AdaptiveNetworkSpec` interprets local sites as signal sites plus mutable
  topology registers; a register value 1 enables a directed causal link, and
  propagation events read registers, so active causal topology evolves locally
  rather than being a fixed supplied graph;
- `organizational_profile` defines internal closure, single-damage
  recovery/repair with exact budget, and expanded-role generativity;
  `periodic_persistence_profile` finds reachable organization-state cycles;
  `accumulation_profile` finds strictly expanding role chains;
  `functional_replacement_profile` finds a changed state with the same declared
  role readout satisfying the organization predicate.

## 3. Persistence, repair, periodic/functional/accumulation (Lane A)

Exact controls (`data/raw.json`): dying closed/non-recoverable/non-generative
(1 state); static closed/recoverable-vacuous/non-generative (1); noisy
closed/recoverable/non-generative (2); repair closed/recoverable max cost 1/
non-generative (1); reproductive_repair closed/recoverable/generative (3).
Richer profiles: oscillator periodic cycle length 2 (`[0,1] -> [1,1]` via two
`toggle0` events); replacement witness `["set1"]` to `[1,1]` preserving
organization predicate and role readout `"1"` in a changed state; accumulation
chain `[1,0,0] -> [1,1,0] -> [1,1,1]` via `["reproduce1","reproduce2"]` with
roles `[0] -> [0,1] -> [0,1,2]` (2 growth events / 2 new roles). Static/noisy
controls refute single-scalar generativity; Round 14/15 lineage is restated
without primitive cellular/global time.

## 4. Conditional retention and generative resource lower bound (Lane B)

### 4.1 Retention injection

For a finite deterministic local-event world, if a single common repair action
word restores every state in a declared subset `S` after deterministic damage,
then damage must preserve behavioral distinctions on `S`: for distinct
behaviorally distinguishable `s,t in S`, `damage s != damage t`.

Lean definitions and theorems (`NecessaryFabricStage1.lean`):
- `LocalState n Q = Fin n -> Q`; `LocalEvent` writes one site; `runLocal`
  executes finite words; `outputTrace` records initial observation, per-successful
  observation, and terminal disabled marker retaining prior observations (no
  duplicated final observation; structurally matches Python
  `core.observation_trace`);
- `BehEq` compares traces for all finite words; `Distinguishable` is its
  negation witness; `Restores obs damage repair s` is
  `exists mid, runLocal (damage s) repair = some mid and BehEq obs mid s`;
  `RestoresState damage repair s` is exact-state restoration
  `runLocal (damage s) repair = some s`, matching the Python witness search;
- `recovery_preserves_distinct_damaged_states` (subset-`S` behavioral) and
  `state_repair_preserves_distinct_damaged_states` (subset-`S` exact-state)
  prove damage injectivity on distinguishable states; both and
  `repair_restores_empty_continuation` have no axioms.

Exact finite evidence: positive states `(0,0),(1,0)`, `scramble1` gives
`(0,0),(1,1)`, common repair `["clear1"]` restores both; collapse boundary
`erase0` maps both to `(0,0)` with no common repair word up to length 3;
64-combination enumeration gives 4 universal restore pairs and 0 collapsed.
Hidden original-class label repair (`[]` for class 0, `["set0"]` for class 1)
evades the common-policy condition; the theorem is conditional on a common
observer-accessible repair policy.

### 4.2 Resource lower bound and cost-model comparison

Lean `activeSites`, `activeCount`, `wordCost`, `generative_event_lower_bound`,
and `generative_cost_lower_bound` (standard Mathlib axioms `propext,
Classical.choice, Quot.sound`) formalize: in a one-site-write local-event world,
reaching a state with `k` newly active organizational roles requires at least
`k` events; under any additive nonnegative event-cost model with minimum event
cost `cmin`, cost is at least `k*cmin`; each new active site requires an event
writing it, yielding a per-site sum lower bound.

Exact study (`raw.json` `resource_lower_bound_study`):
- uniform accumulation (events cost 1): count lower bound 2 = exact min length
  2, cost `"2"`, tight;
- weighted (site1 cost2, site2 cost3): count bound 2, weighted bound `"5"` =
  exact min cost `"5"`, tight;
- redundant storage (init `[1,1,0]`): count bound 1 = exact 1 event, weighted
  `"3"` tight;
- chain shortcut comparison: no shortcut (3 events, cost `"3"`); shortcut cost2
  (1 event, cost `"2"`, preferred); shortcut cost4 (1 event, weighted optimum
  stays `"3"` via chain word, so uniform count prefers shortcut while weighted
  cost rejects it);
- nonlocal broadcast boundary (explicitly outside LocalEvent one-site-write
  class): one multi-write event activates 2 new sites, violating local bound by 1.

### 4.3 Observer equivalence

Direct vs hidden-relay worlds are bisimilar on read sites `{0,2}` and actions
`pulse,reset1,toggle` (relation size 6); pulse realization costs are `1` vs `2`
local events and hidden site h after pulse is `0` vs `1`; minimum enabled
one-step action costs are both `"1"`. Observable behavior does not identify
causal realization distance for this declared interface.

## 5. Diverse worlds and blinded discovery labs (Lane C)

- **C1 feature lab:** 7 train / 7 query worlds, committed depth-2 threshold tree
  (`source_max_distance <= 3/2`, `role_fraction <= 2/3`), 7/7 correct, no
  confident wrong query, generic query descriptions, separate `lab_observer.py`.
- **C2 diverse-rule discovery:** 5 fabrics (`cycle5`,`path5`,`grid2x3` geometric;
  `star5`,`complete5` low-diameter), 25 train worlds across 5 training rule
  families (`const0,const1,identity,copy,or`), 10 query worlds from held-out rule
  families `xor` and `majority`. Public data contain generic transition tables
  only (no rule/fabric/label words); separate stdlib-only
  `lab_observer_discovery.py` computes exact terminal-SCC core/max-support
  discoveries and commits predictions before reveal. Evaluator: 10/10 exact
  persistent organization, generativity, core size and max active support
  (0 mismatches). Heldout rule true counts: xor persistent/generative 3/5,
  majority 1/5; by fabric class geometric 2/6, low-diameter 2/4. Finite n<=6
  evidence for one operational discovery definition, not universal emergence.

## 6. Common fabric and dynamical geometry response (Lane D)

Matched 8-signal-site local-event fabrics (nine local sites including one
persistent flag site): install/remove a persistent internal shortcut.

- **Geometric directed ring:** source-0 base `[0,1,2,3,4,5,6,7]`, shortcut
  `[0,1,2,3,1,2,3,4]`; source sum 28->16 delta 12; all-pairs 224->194 delta 30;
  pair 0->4 4->1; removal restores baseline.
- **Low-diameter star:** hub source `[0,1,1,1,1,1,1,1]` unchanged (7->7 delta
  0); leaf-1 source `[1,0,2,2,2,2,2,2] -> [1,0,1,2,2,2,2,2]` (13->12 delta 1;
  pair 1->2 2->1); all-pairs 98->97; diameter 2->2.
- **Observer/model layers:** full-interface signal observer (all actions
  including `short_forward`) separates baseline and shortcut state with witness
  `["short_forward"]` (relation size 4); reading flags separates at empty word;
  restricted signal interface excluding `short_forward` is bisimilar (relation
  size 24). A fixed supplied-topology geometry model reports 0->4=4 while internal
  organization-relative geometry reports 1. Thus geometry inference is
  model/intervention-layer relative, not inherently hidden.
- **Adaptive topology-register network:** signal sites 0..3 with register sites
  4..7 for links 0->1,1->2,2->3,0->2; initial edges `{0->1,1->2,2->3}` give
  distances `[0,1,2,3]`; install 0->2 adds `0->2` giving `[0,1,1,2]`; remove
  restores initial state and `[0,1,2,3]`.

No metric, dimension, physical curvature or universal geometry claim is made.

## 7. Conditional lifts, adversarial synthesis, verification

Lane E records five lift interfaces (relativity, shared geometry, quantum,
gravity, biological/engineered) with explicit extra axioms A1–A4/B1–B3/C1–C3/
D1–D4/E1–E2; every lift has `claimed_this_stage=false`. Source review is
abstract/metadata-level with explicit full-text debt; no priority claim.

Lane F preserves six attacks: F1 static/noisy scalar trap; F2 low-diameter/
geometry conflation; F3 hidden-label repair policy boundary; F4 behavior vs
realization distance; F5 resemblance/label-leakage mitigation; F6 fixed external
model vs internal geometry with full-interface witness. Disagreements and
refuted claims are retained; no universe-resemblance selection.

Verification: `verifier.py` PASS (9 checks, 0 errors, 61 tamper probes across 10
categories); `check_stage1.py --json` PASS both repo root and `/tmp`; pytest 13
passed; Lean rc0 with three no-axiom retention/correspondence theorems and two
resource theorems using standard Mathlib axioms; 3 accessible SVGs + metadata
matching raw semantics. Prior necessary-causal-geometry artifacts and root
`claims.tsv` are preserved byte-identically. Independent review and
auditor-rejection rework are recorded under `notes/necessary_fabric/stage1/audit/`.

## 8. What is necessary, contingent, representational/open

- **Necessary in declared finite classes/conditions:** retention injectivity on
  subsets under common repair policy; one-site-write accumulation event/cost
  lower bounds; exact terminal-SCC organizational profile on finite public
  transition tables.
- **Contingent on model/interface:** direct/relay realization distance;
  fixed-model vs internal geometry; cost-model preferences for shortcuts;
  observer access to topology registers; finite-lab discovery outcomes.
- **Representation artifact/choice:** terminal-SCC core/max support as one
  operational organization definition; finite matrix visualizations; event-cost
  accounting.
- **Open:** asymptotic/general necessary organization, stochastic/alternative
  local models, observer-adaptive policy necessity, shared-fabric universal
  response laws, physical/quantum/gravity lifts requiring extra axioms.

---

# Stage 2 Addendum — Policy Classes, Parametric Scaling, and Interface Access

Stage-2 artifacts live in `experiments/necessary_fabric/stage1/stage2/` and
`notes/necessary_fabric/stage1/stage2/` and preserve Stage-1 frozen files.
Every carried-forward tension/open question is disposed in
`notes/necessary_fabric/stage1/stage2/dispositions.md`.

## Policy-class refinement

Exact finite product-state BFS gives the policy table:
- common-repair control (`scramble1`/`clear1`): common word, state-feedback, full
  observation, site0 observation, coarse observation, hidden-label all possible;
- noncollapsing damage pair (`(0,0),(1,1)`; `D(0,0)=(0,1)`, `D(1,1)=(1,1)`):
  no common word; state-feedback/full/site0 policies possible; coarse
  observation impossible; hidden-label possible;
- collapsing pair (`erase0: (0,0),(1,0)->(0,0)`): all deterministic policies
  based only on damaged state/observation impossible; hidden-label policy
  possible (`[]` vs `["set0"]`).

Lean `NecessaryFabricStage2.lean` proves
`state_feedback_policy_retains_distinction` and
`observer_policy_retains_distinction` (no axioms): deterministic policies
depending only on damaged state or a declared observation preserve damage
injectivity on distinguishable states in subset S. The hidden-label boundary
shows necessity is condition-sensitive; blind classification performance is not
a necessity theorem.

## Parametric scaling and observer-interface ladder

- Directed ring formula `d_k(j)=min(j,1+((j-k) mod n))` for `k=floor(n/2)`
  and all-pairs formula verified against independent BFS for n<=10 and
  evaluated to n=64: source-sum delta 12 (n=8) -> 992 (n=64), pair 0->target
  `32 -> 1` at n=64.
- Low-diameter star: hub source delta 0, leaf1 delta 1, diameter 2 for all
  tested n; low diameter saturates persistent-structure response rather than
  exposing geometric order.
- Observer-interface ladder: restricted signal interface excluding
  `short_forward` equivalent (relation24 at n=8); full interface not equivalent
  with witness `["short_forward"]` (relation4); flag reading not equivalent at
  empty word; minimum separating actions 0/1/none. Same pattern verified n=4,6,8.
- Fixed supplied-topology model vs internal organization-relative geometry
  remains a model-layer distinction; restricted interface is a declared control,
  not inherent unobservability.

## Asymptotic scope and verification

Stage-1 Lean resource lower bounds apply for all finite n/Q without global
clock; parametric finite-family formulas are exact; genuinely infinite-state /
unbounded-history theory is explicitly scoped/open requiring extra assumptions.
Stage-2 gates: verifier PASS (30 tamper probes/6 categories); checker PASS root
and `/tmp`; pytest 4; Lean Stage-2 rc0 no axioms; 3 accessible SVGs matching
raw; Stage-1 checker PASS with only living-doc hash refresh; Stage-1 frozen
files and prior artifacts preserved.

---

# Stage 3 Addendum — Adaptive History, Stochastic Boundaries, and Multi-Family Response

Stage-3 workspaces: `experiments/necessary_fabric/stage1/stage2/stage3/`,
`notes/necessary_fabric/stage1/stage2/stage3/`; Stage-1/Stage-2 frozen files
preserved. All six carried tensions/open questions are disposed in
`dispositions.md`.

## Adaptive policy synthesis

Exact finite belief-state AND-OR reachability yields:
- common_repair control: common word and all adaptive observation-history
  policies possible;
- noncollapsing pair: common word false; adaptive post full/site observation
  possible, coarse observation false;
- collapsing pair: all post-damage deterministic policies false, but
  pre+post full observation history policy possible (pre-damage observation
  memory), pre+post coarse false;
- active_probe world (role sites 0,1; sensor site2 copies site0 on `probe`):
  common word false, one-step sensor policy false, state-feedback true,
  adaptive post-damage sensor-history policy true; adaptive full history true,
  pre+post sensor history true.

Lean `NecessaryFabricStage3.lean` proves
`history_policy_collapsed_prefix_cannot_restore_distinguishable` (no axioms):
if two distinguishable states share the same pre-damage observation and same
damaged state, no deterministic policy using that observation history can
restore both. Observation history is itself an access resource.

## Stochastic local-event boundary study

Every stochastic branch is a Stage-1 one-site-write local event; exact rational
probabilities:
- deterministic repair: step1/2=1, eventual1, almost-sure;
- retry repair: step 1/2, 3/4, 15/16; eventual1 almost-sure;
- risky repair: step 1/2,2=1/2,4=1/2; eventual1/2 positive but not almost-sure
  (absorbing failure);
- noisy decay: failure steps 1/2,3/4,15/16; active survival 1/2,1/4,1/16;
  eventual failure1, eventual active persistence0;
- stochastic growth: prob target within1=0, optimal two-step word prob1/4,
  pathwise event lower bound2.

## Infinite/bounded observation and multi-family response

Bounded counter W_m: for every B=1..8, W_{B+1} and W_{B+2} have identical
`at_bound` traces for all words length <=B and minimal separating length B+1
(witness `inc` repeated B+1); hence no uniform finite observation depth
identifies arbitrary unbounded bound without extra assumptions. Stage-1 all-n
resource lower bounds apply to unbounded local values with finite site count;
infinite-site theory remains open.

Multi-family n=6 fabric responses: ring6 source delta6 (15->9), path6 delta4
(15->11), grid2x3 bidir delta2 (9->7), star6 hub delta0/leaf delta1 (9->8),
complete6 delta0 (5->5). Restricted ring interface relation size is exactly 3n
for n=4..10 (12..30), full interface relation4 witness `["short_forward"]`,
flag reading relation1 witness `[]`, min actions None/1/0. These show
heterogeneous finite responses and identify low-diameter saturation as a
boundary pattern, not a universal shared law; all physical/quantum/gravity
claims remain unclaimed.

## Verification

Stage-3 verifier PASS 32 tamper probes/6 categories; `check_stage3.py --json`
PASS root and `/tmp`; pytest 5 passed; Stage-3 Lean rc0/no axioms; 3 accessible
SVGs matching raw; Stage-1 and Stage-2 checkers PASS; Stage-1/2 frozen files
preserved.

---

# Stage 4 Addendum — Stochastic POMDP Horizon, Infinite-Site Nonuniformity, and Bounded-Eccentricity Law

Stage-4 workspaces: `experiments/necessary_fabric/stage1/stage2/stage3/stage4/`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/`; Stage-1–3 frozen
files preserved. All carried Stage-3 tensions/open questions are disposed in
`dispositions.md`.

## Stochastic POMDP horizon and pre-damage memory

State is `(orig_role0,current_role1,sensor)`; observation is sensor only;
restoration goal is `current_role1==orig_role0`; initial belief has class0 and
class1 each probability1/2 with current_role1=0; probe copies orig_role0 to
sensor with flip probability p. Exact rational belief-DP yields:
- deterministic probe (p=0): H0..4 optimal success `1/2,1/2,1,1,1`;
- noisy probe p=1/4: `1/2,1/2,3/4,3/4,27/32`;
- noisy probe p=1/2: all horizons `1/2`;
- pre-damage observation memory p=1/4: H2/3/4 success `1` vs no-memory
  `3/4,3/4,27/32`.

## Infinite-site budget nonuniformity and Lean boundary

Line worlds n=2..12 require `n-1` repair events (propagation along path); for
any finite budget B choosing n=B+2 requires B+1>B, so finite-n recoverability
does not yield a uniform finite repair budget across unbounded site families.
Lean `NecessaryFabricStage4.lean` formalizes bounded-counter observation-depth
theorems: for every B, W_{B+1}/W_{B+2} identical at_bound observations up to
length B, and length B+1 separates them (`bounded_counter_no_uniform_finite_depth`,
`bounded_counter_separating_word`; standard Mathlib axioms only).

## Bounded-eccentricity shortcut-response law

For any finite simple directed graph and source s with finite source
eccentricity <=2, adding one directed shortcut s->t reduces source distance sum
by at most1 and only the target can drop 2->1. Exhaustive check all directed
graphs n=2,3,4: 8292 eccentricity<=2 source cases, 24772 source-target checks,
0 violations, max delta1. Counterexamples with eccentricity>2: ring6 delta6,
ring8 delta12, path6 delta4. No universal cap1 law beyond bounded eccentricity;
all physical/quantum/gravity lifts remain unclaimed.

## Verification

Stage-4 verifier PASS 22 tamper probes/4 categories; `check_stage4.py --json`
PASS root and `/tmp`; pytest 4 passed; Lean rc0/standard axioms; 3 accessible
SVGs matching raw; Stage-1/2/3 checkers PASS; prior frozen stages preserved.

---

# Stage 5 Addendum — Plateau Resolution, Infinite-Horizon Values, One-Shortcut Identity, Infinite-Site Limit

Stage-5 workspaces: `experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/`
and `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/`; Stage-1–4
frozen files preserved. All six Stage-4 tensions/open questions disposed in
`dispositions.md`.

## Noisy-probe plateau and infinite-horizon values

H2 one-probe+repair success = 1-p = 3/4; H3 two-probe Bayes+repair success =
(1-p)^2 + p(1-p) = 1-p = 3/4 (both-wrong agreement causes error; mixed pair is
a 1/2 tie); H4 three-probe majority = 27/32. Odd-probe majority p=1/4 values:
3/4, 27/32, 459/512, 3807/4096, 124659/131072, 1012581/1048576,
131895783/134217728, tending to1. Infinite-horizon supremum: p=1/4→1,
p=3/4→1, p=0→1; p=1/2 stays 1/2 because probe observations are independent
fair bits carrying no class information. Pre-damage observation memory gives 1
for all p; at p=1/2 no-memory limit1/2 vs pre-memory1.

## Exact one-shortcut response identity and infinite-site limit

For every finite simple directed graph, source s and target t!=s, adding one
directed shortcut s->t gives d_new(s,v)=min(d(s,v),1+d(t,v)) and source-sum
reduction Delta=sum_{v reachable} max(0,d(s,v)-1-d(t,v)). Exhaustive all
directed graphs n=2,3,4: 49544 source-target checks, 197776 vertex-distance
checks, 0 violations, max delta2. Source eccentricity<=2 cap1 is a corollary;
ring6 delta6, ring8 delta12, path6 delta4, star6 delta1.

Finite line repair costs n-1 for n=1..14. Symbolic infinite path W_infinity on
sites Nat has every target k reachable in k events, no single finite word can
activate all Nat sites, and no uniform finite repair budget. Explicit finite-
site boundary, bounded target organization, or uniformity/compactness
assumptions are needed for infinite-site theory; no global clock/metric imported.

## Verification

Stage-5 verifier PASS 26 tamper probes/4 categories; `check_stage5.py --json`
PASS root and `/tmp`; pytest 4 passed; 3 accessible SVGs matching raw; Stage-1–4
checkers PASS; prior frozen stages preserved. General continuous-observation/
infinite-horizon POMDP synthesis, general infinite networks, multi-shortcut/
adaptive shared-fabric laws, and all physical/quantum/gravity lifts remain
open/unclaimed.
