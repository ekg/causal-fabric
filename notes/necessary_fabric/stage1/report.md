# Necessary Fabric Stage 1 Report — The Fabric of Sustained Generative Organization

Governing vision: `DIRECTION.md` (read in full before work); repository rules
`AGENTS.md`; orientation record `notes/necessary_fabric/stage1/orientation.md`.
Baseline before this stage: commit `b99d1800`; prior Stage 1–6
necessary-causal-geometry trees preserved byte-identically.

## 1. What Stage 1 delivered

1. **Operational formalization (no primitive global time):** exact finite
   asynchronous local-event worlds (`core.py`) where each event reads declared
   sites and writes one site, histories are finite event/protocol words, event
   counts or rational costs are explicit costs not clocks, and observation
   equivalence is exact finite interface bisimulation. Adaptive causal networks
   are worlds with mutable local topology-register sites whose values gate
   directed propagation events (`AdaptiveNetworkSpec`). Operational profiles
   define internal closure, single-damage recovery/repair, expanded-role
   generativity, non-stationary **periodic persistence**, **functional
   persistence under replacement** (same role readout in a different state), and
   strictly expanding **accumulation chains**.
2. **Necessary organization + resource tradeoff (Lane B):** conditional
   retention injection and a one-site-write generative accumulation resource
   lower bound, formalized in Lean, with exact witnesses, collapse/nonlocal
   boundary counterexamples, and comparison of uniform event-count versus
   weighted cost models.
3. **Diverse computational worlds and blinded discovery (Lane C/C2):** an
   initial geometric/low-diameter feature lab (7/7) plus a new exact
   diverse-rule discovery lab over 5 fabrics, 5 training rule families and
   held-out `xor`/`majority` query rule families (25 train / 10 query worlds),
   with disjoint generator, stdlib-only observer, and evaluator; 10/10 exact
   organizational discovery metrics and 0 mismatches.
4. **Controlled common-fabric/dynamical-geometry response (Lane D):** matched
   8-signal-site (+1 persistent flag site) ring and star fabrics show large
   ring response (source sum delta 12; 0->4 4->1) vs saturated star response
   (hub delta 0; leaf delta 1; diameter 2), full-interface observer separation
   witness `["short_forward"]`, restricted-interface bisimulation relation 24,
   fixed-topology model vs internal-geometry disagreement, and an adaptive
   topology-register world whose 0->3 distance changes 3->2->3 on link
   install/remove.
5. **Conditional lifts/source scope (Lane E):** explicit extra axioms for five
   lift interfaces; all physical/quantum/gravity/biological claims unclaimed.
6. **Adversarial/foundational synthesis (Lane F):** six attacks preserving
   counterexamples, scope boundaries, and disagreements.
7. **Verification and audit artifacts:** independent stdlib verifier PASS (61
   tamper probes, 10 categories), checker PASS root and `/tmp`, 13 pytest tests,
   Lean rc0/axioms check, 3 accessible SVGs matching raw metadata, and independent
   review/rework records.

## 2. Lane A — persistence, repair, periodic/functional/accumulation

Exact profiles (`data/raw.json`):

| Profile | closed | recoverable | generative | max repair cost | states |
|---|---:|---:|---:|---:|---:|
| dying | true | false | false | "0" | 1 |
| static | true | true (vacuous damage) | false | "0" | 1 |
| noisy_non_generative | true | true | false | "0" | 2 |
| repair | true | true | false | "1" | 1 |
| reproductive_repair | true | true | true | "0" | 3 |

Richer exact profiles:
- **Periodic persistence:** oscillator world marker site 1 held while site 0
  toggles; cycle length 2, cycle states `[0,1]`,`[1,1]`, actions
  `["toggle0","toggle0"]`, path to cycle `["toggle0"]`; nontrivial periodic true.
- **Functional replacement:** active marker moves encoding site 0 -> site 1 via
  witness `["set1"]` to state `[1,1]`, preserving organization predicate and
  role readout `"1"` in a changed state.
- **Accumulation:** reproductive world chain states `[1,0,0] -> [1,1,0] ->
  [1,1,1]`, actions `["reproduce1","reproduce2"]`, roles `[0] -> [0,1] ->
  [0,1,2]`, max growth events 2, new roles 2.
- Round 14/15 lineage supplies closure/repair/recruitment concepts; Stage 1
  restates them without a primitive cellular/global clock.

## 3. Lane B — retention and generative resource lower bound

### 3.1 Conditional retention injection

For a finite deterministic local-event world, if one common repair word restores
every state in a declared subset `S` after deterministic damage, then damage
must preserve behavioral distinctions on `S`. Lean:
`recovery_preserves_distinct_damaged_states` (subset-S behavioral) and
`state_repair_preserves_distinct_damaged_states` (exact-state condition matching
Python witness search), plus `repair_restores_empty_continuation`; all three
have **no axioms**. Positive witness: states `(0,0)`,`(1,0)`, `scramble1` gives
`(0,0)`,`(1,1)`, common repair `["clear1"]`; collapse boundary `erase0` maps both
to `(0,0)` and exhaustive common repair search up to length 3 finds none;
64-combination unary-bit enumeration has 4 universal restore pairs and 0 with
collapsed damage. Hidden-label repair (`[]` vs `["set0"]`) evades the common
policy condition (F3).

### 3.2 Resource lower bound and cost models

Theorem statement (Lean `generative_event_lower_bound`,
`generative_cost_lower_bound`; standard Mathlib axioms `propext,
Classical.choice, Quot.sound`): in a finite one-site-write local-event history
reaching a state with `k` newly active organizational roles, the word has at
least `k` events; under any additive nonnegative event-cost model with minimum
event cost `cmin`, cost is at least `k*cmin`; each new active site needs an event
writing it, giving per-site weighted lower bound. Exact results:
- uniform accumulation (`reproduce1`, `reproduce2`, both cost 1): lower bound
  event count 2, exact min length 2, exact min cost `"2"`, tight;
- weighted (site1 cost 2, site2 cost 3): count bound 2, weighted bound `"5"`,
  exact min cost `"5"`, tight;
- redundant storage (site1 already active, init `[1,1,0]`): count bound 1, exact
  1 event, weighted bound/actual `"3"`, tight;
- cost-model comparison on 4-site chain with shortcut 0->3: no shortcut 3 events
  cost `"3"`; shortcut cost 2 gives 1 event cost `"2"` (preferred); shortcut
  cost 4 gives 1 event but weighted optimum remains cost `"3"` via the chain
  word, so uniform count prefers shortcut while weighted cost rejects it;
- nonlocal broadcast boundary (outside LocalEvent one-site-write class): one
  multi-write event activates 2 new sites, violating the local lower bound by 1.

### 3.3 Observer equivalence

Direct vs relay worlds are bisimilar on read sites `{0,2}` and actions
`pulse,reset1,toggle` (relation size 6); pulse costs `1` vs `2` local events,
hidden `h` after pulse `0` vs `1`; minimum enabled one-step action costs both
`"1"`. Behavior does not identify causal realization distance.

## 4. Lane C — diverse worlds and blinded labs

- **C1 feature lab:** 7 training / 7 query worlds, committed depth-2 tree
  (`source_max_distance <= 3/2`, `role_fraction <= 2/3`), 7/7 correct, no
  confident wrong query, generic query descriptions, separate `lab_observer.py`.
- **C2 diverse-rule discovery:** 5 fabrics (`cycle5`,`path5`,`grid2x3`
  geometric; `star5`,`complete5` low-diameter), 5 training rule families
  (`const0,const1,identity,copy,or`, 25 worlds), held-out query rule families
  `xor` and `majority` (10 worlds). Separate stdlib-only
  `lab_observer_discovery.py` reads only public transition tables and commits
  terminal-SCC support discoveries before reveal. Exact 10/10 for persistent
  organization, generativity, core size and max active support (0 mismatches).
  By held-out rule: xor persistent/generative true 3/5; majority 1/5. By fabric
  class: geometric 2/6; low-diameter 2/4. Finite n<=6 discovery only.

## 5. Lane D — geometry response and adaptive network

- Ring source-0 `[0,1,2,3,4,5,6,7]` -> shortcut
  `[0,1,2,3,1,2,3,4]`; source sum `28 -> 16` delta 12; all-pairs `224 -> 194`
  delta 30; pair `0->4 4 -> 1`; removal restores baseline.
- Star hub `[0,1,1,1,1,1,1,1]` unchanged (7->7); leaf-1
  `[1,0,2,2,2,2,2,2] -> [1,0,1,2,2,2,2,2]` (13->12, delta1); all-pairs 98->97;
  diameter 2->2.
- Full-interface signal observer separates baseline/shortcut with witness
  `["short_forward"]`, relation size 4; reading flag separates at empty word;
  restricted interface excluding `short_forward` is bisimilar relation size 24.
  Fixed supplied model gives 0->4=4 vs internal organization-relative 1; no
  claim of physical curvature/dimension.
- Adaptive topology-register world: initial edges `0->1,1->2,2->3`, distances
  `[0,1,2,3]`; install 0->2 gives edges plus `0->2`, distances `[0,1,1,2]`;
  remove returns initial state and `[0,1,2,3]`.

## 6. Lane E/F and audit rework

Lane E: five lift interfaces with explicit extra axioms; all
`claimed_this_stage=false`. Lane F: F1–F6 preserved, including updated F6
wording (full-interface observer not blind; restricted interface is a declared
control; fixed model vs internal layer). Auditor-rejection rework resolved the
five objections: resource lower-bound theorem/cost model comparison; adaptive
networks and periodic/functional/accumulation definitions; diverse-rule held-out
discovery lab; Lean trace/Restores correspondence and resource theorems; full
interface geometry witness. See `audit/auditor_rework_resolution.md`.

## 7. Verification and limits

`verifier.py` PASS (9 checks, 0 errors, 61 tamper probes, 10 categories);
`check_stage1.py --json` PASS root and `/tmp`; pytest 13 passed; Lean compile
rc0 and axiom check (3 no-axiom declarations, 2 Mathlib-standard resource
theorems); 3 accessible SVGs matching raw. Validation counts are scaffolding,
not conceptual progress. Limits: finite deterministic one-site-write worlds;
conditional retention policy; local lower bound fails for nonlocal broadcast;
discovery is terminal-SCC support discovery on n<=6; no physical/quantum/
gravity/asymptotic theory claim. Open directions: asymptotic/general
organization theory, observer-adaptive policy repair, broader cost models,
shared-fabric response laws, explicit physical lifts with extra axioms.
