# Stage 1 Status — Necessary Fabric

Complete for declared finite operational scope after auditor-requested rework.
Governing vision read in full: `DIRECTION.md`; orientation:
`notes/necessary_fabric/stage1/orientation.md`.

**Claims (`claims.tsv` exact):** 9 rows — 5 `theorem` (NF1-01, NF1-02, NF1-05,
NF1-06, NF1-07), 3 `counterexample` (NF1-03, NF1-04, NF1-08), 1 `open`
(NF1-09). No stale counts.

**Core results (exact `data/raw.json`):**
- **Operational formalization (NF1-01):** finite asynchronous local-event
  worlds (`core.py`): events read declared sites and write one site, histories
  are finite event/protocol words, exact rational event costs (no global clock),
  exact interface bisimulation, `AdaptiveNetworkSpec` mutable topology
  registers, and exact `periodic_persistence_profile`,
  `functional_replacement_profile`, `accumulation_profile`,
  `organizational_profile`. Lane A controls: dying closed/non-recoverable/
  non-generative (1 state); static closed/recoverable-vacuous/non-generative
  (1); noisy closed/recoverable/non-generative (2); repair closed/recoverable
  max cost `1`/non-generative (1); reproductive_repair closed/recoverable/
  generative (3). Richer profiles: periodic cycle length `2` (`[0,1] -> [1,1]`
  via two `toggle0` events); functional replacement witness `["set1"]` to state
  `[1,1]` preserving role readout and org predicate; accumulation chain
  `[0] -> [0,1] -> [0,1,2]` via `["reproduce1","reproduce2"]` (2 growth events,
  2 new roles).
- **Necessary organization + resource bound (NF1-02):** conditional retention
  injection (Lean `recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`, `repair_restores_empty_continuation`,
  all no axioms); positive witness `scramble1`/`clear1`, collapse `erase0`
  (no common repair word up to length 3), 64-combination unary-bit enumeration
  (4 universal restore pairs, 0 collapsed). Resource lower-bound theorem
  (Lean `generative_event_lower_bound`, `generative_cost_lower_bound`; standard
  Mathlib axioms `propext, Classical.choice, Quot.sound`): k newly active roles
  in a one-site-write local-event world need >= k events and cost >= k*cmin
  under any additive cost model with minimum event cost cmin. Exact witnesses:
  uniform 2 events/cost2 tight; weighted site costs 2+3=5 tight; redundant
  storage 1 event/cost3 tight; chain shortcut cost comparison no-shortcut
  (3 events, cost3), shortcut cost2 (1 event, cost2), shortcut cost4 (1 event,
  weighted optimum stays cost3 base word, showing model dependence); nonlocal
  broadcast boundary (1 event vs local lower bound 2, violates by 1).
- **Observer equivalence (NF1-05):** direct vs hidden-relay realizations are
  bisimilar for read sites `{0,2}` and actions `pulse,reset1,toggle` (relation
  size `6`), while pulse costs are `1` vs `2` local events and hidden site h
  differs after pulse (`0` vs `1`); minimum enabled one-step action costs are
  `1`/`1`.
- **Controlled geometry response (NF1-06):** matched 8-signal-site fabrics
  (9 local sites including one persistent flag site): ring source-0 base
  `[0,1,2,3,4,5,6,7]` -> shortcut `[0,1,2,3,1,2,3,4]` (sum `28 -> 16`, delta
  `12`; all-pairs `224 -> 194`; pair `0->4 4 -> 1`); star hub `7 -> 7` (delta
  `0`), leaf-1 `13 -> 12` (delta `1`, pair `1->2 2 -> 1`), diameter `2`.
  Full-interface signal observer separates baseline/shortcut with witness
  `["short_forward"]` (relation size `4`); restricted signal interface excluding
  `short_forward` is bisimilar (relation size `24`); reading flags separates at
  empty word. Fixed supplied-topology model reports `0->4 = 4`, internal
  organization-relative geometry reports `1`. Adaptive topology-register world
  active edge set `0->1,1->2,2->3` plus `0->2` on install changes 0->3 distance
  `3 -> 2 -> 3`; remove restores initial state.
- **Blinded labs (NF1-07):** (i) old feature lab 7/7 exact, no confident wrong,
  committed depth-2 tree before reveal. (ii) New diverse-rule discovery lab:
  25 training worlds across 5 fabrics × 5 rule families
  (`const0,const1,identity,copy,or`), 10 query worlds on held-out rule families
  (`xor,majority`) across geometric (`cycle5,path5,grid2x3`) and low-diameter
  (`star5,complete5`) fabrics; separate stdlib-only
  `lab_observer_discovery.py` reads only public transition tables, commits
  before reveal, and exactly discovers persistent organization, generativity,
  core size and max active support on 10/10 queries (0 mismatches). By heldout
  rule: xor persistent/generative true 3/5, majority 1/5; by fabric class:
  geometric 2/6, low-diameter 2/4.
- **Low-diameter boundary (NF1-08):** star/complete diameters <= 2 saturate
  source distances and persistent-structure response versus ring/grid/path
  graded distances; low diameter is not geometric order or generativity.
- **Lifts (NF1-09):** five lift interfaces record explicit extra axioms
  A1–A4/B1–B3/C1–C3/D1–D4/E1–E2; every `claimed_this_stage=false`,
  `all_physical_claims_unclaimed=true`. No physical/quantum/gravity/selection
  claim. Source review abstract/metadata-level; full-text debt explicit.
- **Adversarial lane (NF1-03/04/06):** F1 static/noisy scalar trap; F2
  low-diameter/geometry conflation; F3 hidden-label repair evades common-policy
  necessity; F4 behavior does not identify distance; F5 resemblance/leakage
  mitigation; F6 fixed external model vs internal geometry + full-interface
  separation.

**Verification (validation only, not conceptual progress):**
`verifier.py` -> PASS, 9 checks, 0 errors, 61 tamper probes across 10
categories, 0 tamper failures. `check_stage1.py --json` -> PASS from repo root
and `/tmp` (manifest hashes, claims/theorem map, prior Stage 1–6 preservation,
root `claims.tsv` unchanged, verifier, Lean, pytest, visualizations).
`pytest` -> 13 passed. Lean compiles rc0; `#print axioms`: no axioms for the
three retention/behavioral-correspondence declarations; standard Mathlib axioms
`propext, Classical.choice, Quot.sound` for the two resource lower-bound
theorems. Three accessible SVGs plus `metadata.json` match raw semantics.
Independent reviewer P1/P2 rework and auditor-rejection rework are recorded in
`notes/necessary_fabric/stage1/audit/independent_review.md`,
`rework_resolution.md`, and `auditor_rework_resolution.md`.

**Scope/caveats:** finite deterministic local-event worlds; exact one-site-write
event semantics; event costs are not time; lean retention theorem is conditional
on a common observer-accessible repair policy; resource bounds depend on the
one-site-write locality assumption (nonlocal broadcast boundary); discovery is
terminal-SCC support discovery on finite n<=6 worlds; no universal/asymptotic
organization theory, physical curvature, Lorentzian dimension, quantum
reconstruction, gravitational law, agency, evolutionary selection, or empirical
biological claim is made.

**Open/next directions:** general infinite/asymptotic organization and resource
theory; observer-adaptive/policy-relative repair; broader cost models and
intervention interfaces; observed persistent structures and shared-fabric
response laws; explicit physical/quantum/gravity lifts only with additional
axioms. Stage-1 findings should redirect Stage 2 rather than form an immutable
ladder.
