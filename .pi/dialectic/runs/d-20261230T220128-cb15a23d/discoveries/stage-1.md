# Stage 1 discoveries — The Fabric of Sustained Generative Organization

Run `d-20261230T220128-cb15a23d`, stage 1.

## Findings

- Built an exact finite asynchronous local-event framework in `experiments/necessary_fabric/stage1/core.py`: events read only declared sites (plus their write site), write at most one site, histories are finite action/event words, and event count/rational weights are explicit costs rather than a global clock. Adaptive causal structure is represented locally (e.g. persistent shortcut flags in Lane D). Observer access is an explicit read-site/action interface with exact finite bisimulation (`interface_bisimulation`), and observer cost is protocol-expanded event count.
- Lane A (`lane_a.py`, `notes/necessary_fabric/stage1/lanes/A_persistence.md`) separated five operational profiles: dying control closed true but not recoverable/generative; static control closed/recoverable (vacuous damage) but not generative; noisy non-generative control has two reachable states but no new organizational role; single-site repair world closed/recoverable (max repair cost 1) but not generative; reproductive/repair world is closed, single-damage recoverable, and generative (new roles {1,2} reachable and repairable).
- Lane B (`lane_b.py`, Lean `NecessaryFabricStage1.lean`) established the conditional retention injection theorem: a single common repair word restoring behaviorally distinguishable states after deterministic damage requires damage to preserve those distinctions. Lean theorems `recovery_preserves_distinct_damaged_states` (subset-S behavioral) and `state_repair_preserves_distinct_damaged_states` (subset-S exact-state witness condition) have no axiom dependencies; positive witness uses states (0,0)/(1,0), damage `scramble1` -> (0,0)/(1,1), common repair `[clear1]`. Collapse boundary `erase0` maps both to (0,0); exhaustive common-repair search up to word length 3 finds none; finite enumeration over 64 unary-bit damage/repair-map combinations found 4 universal restores and 0 universal restores with collapsed damage.
- Observer equivalence finding: direct and hidden-relay realizations are bisimilar under read sites {0,2} and actions pulse/reset1/toggle (product relation size 6), while pulse realization costs are 1 vs 2 local events and hidden h after pulse is 0 vs 1. Causal realization distance is not identifiable from this behavioral interface alone.
- Lane C (`lane_c.py`, separate stdlib-only `lab_observer.py`, `data/lab/`) implemented disjoint generator/observer/evaluator roles: generator wrote public train/query features (generic query descriptions) and private labels separately; observer read only public files, fit a deterministic depth-2 threshold tree, and committed rule + predictions before evaluator reveal. All 7 queries correct (accuracy 1), including larger sizes within the same families, with no confident wrong query.
- Lane D (`lane_d.py`) produced the controlled geometry-response finding in matched 8-signal-site fabrics (nine local sites including one persistent flag site). Directed geometric ring source-0 distances change from [0,1,2,3,4,5,6,7] to [0,1,2,3,1,2,3,4] when persistent shortcut 0->4 is installed: source sum 28->16 (delta 12), pair 0->4 4->1, all-pairs sum 224->194; removal restores baseline. Low-diameter star hub-source sum is unchanged (7->7), leaf-1 source sum changes 13->12 (delta 1), diameter remains 2. A fixed external signal-only observer is bisimilar between baseline and shortcut-installed states (relation size 24), while internal organization-relative geometry changes 0->4 distance from 4 to 1.
- Lane E (`lane_e.py`, `notes/necessary_fabric/stage1/prior_art/source_review.md`) keeps all physical/quantum/gravity/biological claims unclaimed (`all_physical_claims_unclaimed=true`), lists explicit extra axioms for five lift interfaces, and records abstract/metadata-level source checks (Chiribella–D'Ariano–Perinotti 1011.6451, Müller–Masanes 1206.0630, Hardy gr-qc/0608043, Surya 1903.11544) with full-text theorem-label debt explicit.
- Lane F (`lane_f.py`) preserved six adversarial attacks and disagreements: single-scalar activity/persistence is insufficient for generativity; low diameter does not identify geometry/generativity; Lane B necessity is conditional on common accessible repair policy (hidden-label channel evades); behavioral equivalence does not identify causal distance; resemblance/label-leakage is mitigated by role separation/commitment; external and internal geometry disagree while external bisimulation stays closed.

## Surprises

- Installing a persistent shortcut in the geometric ring lowers its operational-distance sum by 12 while the matched low-diameter star response is at most 1 (hub source 0), showing that low diameter saturates causal accessibility response rather than revealing geometric order.
- The external fixed signal-only observer cannot distinguish baseline from shortcut-installed ring state at all (exact bisimulation relation size 24), yet internal operational geometry changes off-diagonal pair 0->4 from 4 to 1. This sharply separates observer-interface behavior from realization-internal geometry.
- A common blind depth-2 tree over public features achieved 7/7 query classification while the retention theorem's necessity collapsed under a hidden original-class label channel, emphasizing condition sensitivity of both positive necessity and classification results.
- All three Lean declarations (behavioral retention, exact-state retention, and empty-continuation corollary) depend on no axioms.

## Open questions

- Does any non-tautological structural necessity beyond conditional retention hold across **all** finite local-event worlds, or must every useful necessity theorem state explicit interface/policy/observer conditions?
- How should asymptotic families, unbounded sites/state spaces, and infinite histories be handled without importing a global clock or metric? Stage 1 is finite exact only.
- Can geometry-response findings be lifted to universal shared-fabric constraints when persistent structures are arbitrary and observers may be internal/partial? Lane D only compares finite ring/star controls and reports external/internal layer disagreement.
- Which additional axioms are genuinely needed for Lorentzian/quantum/gravity interfaces, and can any operational premise of those lifts be derived from sustained-generativity requirements rather than assumed? All such claims remain unclaimed.
- Should the next objective pursue (a) a general conditional classification of necessary organization with explicit observer/policy classes, (b) broader dynamic fabric response across families, or (c) adversarial testing of candidate general necessity statements against hidden-policy/label and low-diameter controls? Stage-1 findings favor redirecting toward explicit condition classification and broader controlled fabric response rather than accumulating local theorem/probe counts.


## Rework after auditor rejection (goal myaojfsz-6k4alw)

- Added Lane B generative resource lower bound and cost-model comparison:
  Lean `generative_event_lower_bound` and `generative_cost_lower_bound` (k new
  active roles need >=k local events and cost >=k*cmin; standard Mathlib axioms
  only); exact uniform 2 events/cost2, weighted 2+3=5, redundant storage
  1 event/cost3, chain shortcut cost2 vs cost4 tradeoff, nonlocal broadcast
  boundary violation. Updated `lane_b.py`, `raw.json`, verifier/tests.
- Completed operational formalization: `AdaptiveNetworkSpec` topology-register
  adaptive network with 0->3 distance 3->2->3 on install/remove and state
  restoration; Lane A periodic oscillator cycle length 2, functional replacement
  witness `["set1"]` with preserved role readout, accumulation chain
  `[0]->[0,1]->[0,1,2]` in 2 growth events.
- Added Lane C2 diverse-rule discovery lab (`lane_c_discovery.py`,
  `lab_observer_discovery.py`): 25 train worlds across 5 fabrics × 5 rule
  families, 10 held-out-rule (`xor`,`majority`) query worlds across geometric
  and low-diameter fabrics; public transition tables only, observer commits
  before reveal; exact 10/10 persistent/generative/core/max discoveries,
  0 mismatches; geometric 2/6 and low-diameter 2/4 persistent/generative.
- Fixed Lean/Python correspondence: `outputTrace` now records initial
  observation, per-success observations, and terminal disabled marker retaining
  prefix (no duplicate final observation); `Restores` is `exists mid, runLocal
  (damage s) repair = some mid and BehEq mid s`, matching manuscript; added
  exact-state counterpart. Axiom ledger: 3 retention/correspondence theorems
  no axioms; 2 resource theorems standard Mathlib axioms.
- Strengthened Lane D geometry finding: full-interface signal observer separates
  baseline/shortcut with witness `["short_forward"]` (relation size 4), flag
  reading separates at empty word, restricted signal interface excluding
  short_forward (relation size 24) is declared control; fixed supplied model vs
  internal geometry distinction retained.
- Final gates: verifier PASS 9 checks/0 errors/61 tamper probes/10 categories;
  checker PASS root and /tmp; pytest 13 passed; Lean 5 theorems rc0/axioms;
  3 accessible SVGs matching raw; prior artifacts/root claims preserved.
