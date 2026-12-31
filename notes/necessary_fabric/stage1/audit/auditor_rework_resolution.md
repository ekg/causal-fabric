# Auditor-rejection rework resolution

Auditor rejected completion request for goal `myaojfsz-6k4alw` (commit
`23a2e60e`) with five substantive objections. All addressed before re-request:

1. **Lane B missing resource lower-bound theorem/cost-model comparison.**
   Added Lean `generative_event_lower_bound` and `generative_cost_lower_bound`
   (one-site-write accumulation: >=k events, cost >= k*cmin under any additive
   cost model with minimum cost cmin) and exact Python study
   `resource_lower_bound_study`: uniform 2 events/cost2, weighted sites 2+3=5,
   redundant storage 1 event/cost3, chain shortcut comparisons (cost2 preferred;
   cost4 weighted optimum stays base cost3 despite 1-event shortcut), and
   nonlocal broadcast boundary counterexample. Updated claims NF1-02,
   theorem_map (5 rows), report/status/assumptions/evidence, verifier/tests.
2. **Operational formalization incomplete.** Added `AdaptiveNetworkSpec` and
   adaptive topology-register world (active edge set/distance 3->2->3 on link
   install/remove, removal restores), exact `periodic_persistence_profile`,
   `functional_replacement_profile`, `accumulation_profile`; Lane A richer
   exact profiles (periodic cycle length2; replacement witness `["set1"]`;
   accumulation chain `[0]->[0,1]->[0,1,2]`). Updated NF1-01/status/report.
3. **Lane C shallow proxy/no new rule families.** Added `lane_c_discovery.py` +
   stdlib-only `lab_observer_discovery.py`: 25 train worlds across 5 fabrics ×
   5 rule families, 10 query worlds from held-out `xor`/`majority` rule families
   across geometric and low-diameter fabrics; public transition tables only,
   observer commits terminal-SCC organizational discoveries before reveal;
   exact 10/10 persistent/generative/core/max metrics, 0 mismatches; heldout
   rule/fabric summaries. Updated NF1-07/status/report/assumptions/evidence.
4. **Lean/operational correspondence misstated.** Replaced `outputTrace` with
   exact trace structure: initial observation + per-success observation +
   terminal disabled marker retaining prior observations (no duplicate final
   observation/dropped prefix); `Restores` is `∃ mid, runLocal (damage s) repair
   = some mid ∧ BehEq mid s` and manuscript matches exactly; added exact-state
   counterpart. Lean now imports Mathlib only for active-role cardinality;
   three retention/correspondence declarations have no axioms; two resource
   theorems use standard Mathlib axioms `propext, Classical.choice, Quot.sound`.
   theorem_map/evidence/status docs aligned.
5. **Geometry-response external observer nearly definitional.** Added
   full-interface signal observer including `short_forward`/install/remove:
   baseline/shortcut separated with witness `["short_forward"]`, relation size 4;
   flag-reading observer separates at empty word. Restricted interface excluding
   use `short_forward` is explicitly a declared control (bisimilar size 24).
   Reframed finding as fixed supplied-topology model vs internal
   organization-relative geometry and intervention-sensitive observer separation;
   updated claim NF1-06, lane D/F notes, report, visualizations, verifier/tests.

Final gates after rework: verifier PASS (9 checks, 0 errors, 61 tamper probes,
10 categories); checker PASS root and `/tmp`; pytest 13 passed; Lean rc0 and
axiom check; 3 accessible SVGs matching raw; prior Stage 1–6 artifacts and root
claims preserved.
