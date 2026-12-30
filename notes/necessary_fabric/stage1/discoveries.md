# Stage 1 Discoveries — Necessary Fabric

Stage 1 note for the Necessary Fabric program. Governing vision read in full:
`DIRECTION.md`. The stage question: what must a world's causal fabric support
for sustained, generative organization, without assuming a primitive clock,
foliation, lattice, metric, dimension, fixed graph topology, or substrate; which
requirements are necessary, contingent, or representation artifacts; what extra
axioms do geometric/quantum/gravity lifts require? Exact values from
`experiments/necessary_fabric/stage1/data/raw.json`; claim statuses from
`notes/necessary_fabric/stage1/claims.tsv`.

## Findings

- **Finite operational formalization exists without primitive time.**
  `experiments/necessary_fabric/stage1/core.py` defines finite asynchronous
  local-event worlds: events read declared sites and write at most one site;
  histories are finite event/protocol words; event count is an explicit cost;
  observation projections/traces and exact finite interface bisimulation are
  defined; organizational profiles separate closure, single-damage
  recoverability, repair cost, and expanded-role generativity.
- **Five control profiles separate persistence from generativity**
  (`lane_a.py`; NF1-03). Exact summary: `dying` closed true / recoverable false
  / generative false, 1 state; `static` closed true / recoverable true (no
  declared damage events) / generative false, 1 state; `noisy_non_generative`
  closed true / recoverable true / generative false, 2 states;
  `repair` closed true / recoverable true (max repair cost `1`) / generative
  false, 1 state; `reproductive_repair` closed true / recoverable true /
  generative true, 3 states. In `reproductive_repair`, the expanded witness
  `path = ["repair1"]` reaches `(1, 1, 0)` with expanded roles `[0, 1]` and new
  roles `[1]`; expanded-role damage repairs have cost `"1"` for `damage1` and
  `"0"` for `damage2` (profile-level `max_repair_cost` for predicate recovery is
  `"0"`).
- **Conditional retention injection theorem** (`lane_b.py`;
  `NecessaryFabricStage1.lean`; NF1-02). In a finite deterministic local-event
  world, if one common repair action word restores behavior of every state in
  `S` after a fixed deterministic damage action `d`, then `d` is injective on
  behaviorally distinguishable states in `S`. Lean theorems
  `recovery_preserves_distinct_damaged_states` (behavioral subset-S) and
  `state_repair_preserves_distinct_damaged_states` (exact-state witness
  condition), plus operational corollary `repair_restores_empty_continuation`,
  all have no axioms. Positive witness: `scramble1` maps `(0,0) -> (0,0)` and
  `(1,0) -> (1,1)` (distinct), common repair `[clear1]` restores both.
  Collapse boundary: `erase0` maps both to `(0,0)`; no common repair word up to
  length 3. Finite enumeration over 64 combinations (all unary-bit damage maps
  and length-2 repair maps): 4 universal-restore pairs, 0 with collapsed damage.
- **Hidden-label repair scope boundary** (NF1-04, attack F3). With a hidden
  original-class label channel, the collapsed state `(0,0)` is repaired
  differently (`[]` for class `0`, `[set0]` for class `1`), so retention
  necessity is conditional on a common observer-accessible repair policy.
- **Behavior does not identify realization distance** (NF1-05, attack F4).
  Three-site direct realization (inert hidden `h = 0`) and relay realization
  through `h` are exactly bisimilar on read sites `{0, 2}` and actions
  `pulse`, `reset1`, `toggle` (relation size `6`), while `pulse` costs `1` vs
  `2` local events and hidden `h` after `pulse` is `0` vs `1`; reading `h`
  distinguishes them.
- **Blinded lab classifies operational families** (Lane C; NF1-07). Public
  features separate `grid_3x3` (source max 4, diameter 4), `ring_8` (4, 4),
  `star_8` (1, 2), and `complete_8` (1, 1), with dying/noisy controls. Disjoint
  generator/observer/evaluator roles; observer reads only public files; tree
  committed before reveal: `source_max_distance <= 3/2`, then
  `role_fraction <= 2/3` (`negative_control` vs `low_diameter_non_geometric`),
  else `geometric_low_dim`. Evaluator: 7 query worlds, 7 correct, accuracy
  `"1"`, no confident wrong.
- **Persistent-structure geometry response is fabric- and layer-dependent**
  (Lane D; NF1-06, F6). Ring source-0 distances `[0,1,2,3,4,5,6,7]` ->
  `[0,1,2,3,1,2,3,4]`; source sum `28 -> 16` (delta `12`); all-pairs sum
  `224 -> 194` (delta `30`); pair `0->4` `4 -> 1`. Star hub source
  `[0,1,1,1,1,1,1,1]` unchanged (`7 -> 7`, delta `0`); leaf-1 source
  `[1,0,2,2,2,2,2,2]` -> `[1,0,1,2,2,2,2,2]`; sum `13 -> 12` (delta `1`);
  pair `1->2` `2 -> 1`; diameter `2`; all-pairs `98 -> 97`. External observer
  bisimulation between ring baseline and shortcut-installed state is closed
  (relation size `24`), yet internal organization-relative distance `0->4` is
  `4` baseline vs `1` after shortcut; star external `1->2` is `2` vs internal
  `1`.
- **All lifts explicitly unclaimed** (Lane E; NF1-09). Five lifts (relativity,
  shared geometry, quantum, gravity, biological/engineered) list extra axioms
  A1–A4/B1–B3/C1–C3/D1–D4/E1–E2; every `claimed_this_stage = false`;
  `all_physical_claims_unclaimed = true`.
- **Six adversarial attacks preserved** (Lane F): F1 refuted single-scalar
  generativity; F2 refuted low-diameter-as-geometry/generativity identification;
  F3 established Lane B policy scope boundary; F4 refuted causal-distance
  identifiability for the hidden-relay interface; F5 mitigated
  resemblance/leakage (finite lab only; no selection-for-universe claim); F6
  refuted single-layer observer-independent supplied geometry.
- **Validation evidence**: independent verifier `PASS` (9 checks, 0 errors,
  45 tamper probes rejected across 8 categories, 0 failures); Lean compiles
  rc0; claims `claims.tsv` has 9 rows (5 theorem, 3 counterexample, 1 open).

## Surprises

- **More reachable states is not more organization.** `noisy_non_generative`
  has 2 reachable states and passes closure/recoverability while creating no new
  active role; `static` has 1 state and vacuous recoverability; only
  `reproductive_repair` is generative. State-count/activity scalars point the
  wrong way.
- **The collapse obstruction is policy-relative.** The same collapsed damaged
  state can be repaired differently with a hidden original-class label channel
  (F3). What looked like an absolute information-loss boundary is a boundary
  on a common accessible repair protocol.
- **Behavioral equivalence hides realization cost.** Direct and relay worlds
  have identical traces for every word over read sites `{0, 2}` (relation size
  `6`), yet `pulse` costs `1` vs `2` local events and the hidden site differs.
  Causal distance is not a behavioral observable under that interface.
- **A fixed external observer can miss an exact internal geometry change.**
  The external bisimulation relation stays closed at size `24` across ring
  baseline vs shortcut-installed state while internal `0->4` operational
  distance changes from `4` to `1`.
- **Low diameter nearly saturates the response contrast.** The star's hub source
  distances are unchanged (delta `0`) and leaf-1 response is only `1`, versus
  ring source-sum delta `12`; fast global broadcast is not geometric order or
  generativity.
- **Lean axiom status.** All three Lean declarations
  (`recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`, and
  `repair_restores_empty_continuation`) depend on no axioms in the final file.
- **Retention injection is elementary.** The theorem is an injectivity
  consequence of a common repair/restoration composition; no priority claim is
  made, and neighboring zero-error/preserved-information literature (checked only
  at abstract/metadata level) already studies preservation of distinguishability
  under recovery.

## Open questions

- What operational model class beyond finite deterministic local-event worlds is
  needed for general necessary organization: infinite/asymptotic families,
  stochastic transitions, adaptive causal networks, replacement/alternative
  encodings, generative accumulation?
- What resources or accessible distinctions characterize when a repair policy
  can retain distinctions without a single common open-loop word? How do
  adaptive/observer-dependent policies alter necessity bounds?
- Which conclusions survive changes of cost model (event count vs other
  resources) and intervention interface? The direct/relay `1` vs `2` distinction
  is declared-cost-model-relative.
- Are there universal shared-fabric response laws (axioms B1–B3), or is the
  ring/star contrast only a finite n=8 controlled finding?
- Can geometric/low-dimensional and low-diameter non-geometric fabrics have the
  same generativity/repair profile? Stage 1 gives separate profiles and
  distance families; it does not classify generative fabrics by geometry.
- What full-text prior-art results exist for retention/preservation and
  observer-relative realization cost? Only abstract/metadata-level checks were
  performed for the Stage-1 interface sources; no theorem labels or priority
  claims are made.
- Which load-bearing definitions beyond the retention theorem should be
  formalized in Lean, and how should finite lab/classifier evidence be extended
  to genuinely new rule families without leaking labels?
- Do any physical/quantum/gravity lifts hold once their listed extra axioms
  (A1–A4/B1–B3/C1–C3/D1–D4/E1–E2) are supplied and independently checked? All
  remain unclaimed; no curvature, Lorentzian dimension, quantum reconstruction,
  quantum-gravity, agency, evolutionary selection, or empirical biology claim is
  made.
