# Stage 1 Assumptions — Autonomous Organization Dialectic

- Finite deterministic asynchronous local-event semantics from
  `experiments/autonomous_organization/autonomy_core.py`: an event reads its
  declared local sites plus its write site and writes exactly one site; a
  disabled event returns `None`; histories are finite event words; cost is
  event count (1 per successful event), not a clock. No primitive global
  clock, foliation, spatial lattice, metric, dimension or physical substrate
  is assumed.
- Generational family state values: vacant0, raw1, scaffold2, role3. Initial
  states contain raw monomers only (path/cycle/grid: raw at sites 0 and 2;
  star: raw at sites 1 and 2); no scaffold or role is supplied or installed.
  Rules are uniform per site: nucleate (vacant with >=2 raw neighbors ->
  scaffold), grow (vacant/raw with adjacent scaffold -> scaffold), role
  (vacant/raw with adjacent scaffold/role -> role), catalyze (vacant with
  adjacent role -> scaffold), disrupt (site -> vacant). Goal: scaffold>=3,
  role>=2 AND a simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of
  length 4. Matched budget is 5; removed prefix is
  `nucleate_seed`, `disrupt_seed` (cost 2).
- Resource condensation state values: vacant0, raw1, double2, catalyst3,
  role4. Same initial raw configurations (star seed 0, others seed 1); no
  catalyst/role supplied or installed. Uniform rules: gather (vacant with
  >=2 raw neighbors -> double), condense (double with >=2 raw neighbors ->
  catalyst), grow_catalyst (vacant/raw/double with adjacent catalyst ->
  catalyst), organize (vacant/raw/double with adjacent catalyst/role ->
  role), disrupt (-> vacant). Goal: catalyst>=3 and role>=2. Matched budget
  is 7; removed prefix is `gather_seed`, `condense_seed`, `disrupt_seed`
  (cost 3).
- Rule variants are declared per-family only: generational `allow_catalyze`,
  `allow_grow`, `role_rule="scaffold_only"` on path6; condensation
  `gather_threshold`/`condense_threshold`, `allow_grow`, `allow_organize` on
  path6. The preserved `direct_raw` role-rule counterexample is cited from
  the prior refocus study (`notes/autonomous_organization/claims.tsv` AA-06
  and `experiments/autonomous_organization/autonomy_worlds.py:275-282`), not
  re-run in this stage's modules.
- Representation variant relabels integer states to strings on path6 with
  the same event rules/neighbors; invariance is tested at the achieved
  min-cost witness level on that world only.
- Scale studies: explicit local-rule schedules (not BFS) over path/cycle
  n in {5,6,8,10,12} and even chain lengths L in {4,6,8} with capacity
  n>=max(L,5) for generational (24 rows), and over path/cycle/star
  n in {6,8,10,12} for condensation k in 1..4, r in 0..3 with capacity
  k+r<=n (189 rows). Generational minimum events are `max(L,5)` (each of L
  chain sites needs a write, and goal counts need >=5 distinct structure
  sites), not the refuted old `L+1`; capacity is `n>=max(L,5)`, not
  `n>=L+2`. Exact BFS checks are only for n=6 finite worlds (generational
  path L=4 -> 5 and L=6 -> 6; condensation five (k,r) rows); n<=12 schedules
  are symbolic witnesses checked by direct local rule simulation.
  Infinite/asymptotic/stochastic/continuous extensions remain open/scoped.
- Recovery is measured from the final goal state: disrupt one goal
  scaffold/catalyst/role site, then exact BFS back to the same goal
  predicate; `all_single_site_recoverable` is false when no goal state exists
  (star generational), so no repair claim is made there.
- Lean `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean`
  defines finite `LocalState n Q = Fin n -> Q` and one-site-write
  `LocalEvent` (correspondence to `autonomy_core.py` documented in the file);
  the three `theorem_map.tsv` declarations `first_writer_necessity`,
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` are verified with standard axioms
  only, with helper lemmas `new_active_mem_writes`,
  `newly_active_sites_lower_bound` and `applyEvent_eq_of_ne`. These establish
  the shared one-site-write first-writer/accumulation and two-predicate
  structure-growth bounds over arbitrary finite n/Q; family-specific
  transition rules are carried by exact BFS and counterexamples only.
- Cross-family synthesis: `cross_family.build_study()` now works directly,
  reading `first_role_removed_total` from both family studies (values 4
  generational / 6 condensation) with no alias, monkeypatch or `KeyError`;
  `cross_family_module_note` has been removed. `run_all.py` calls the three
  module studies directly. Shared principles are scoped to the declared two
  families, qualify path/cycle/grid2x3 (and star in condensation), record the
  generational star alternating-chain exception, and cite the preserved
  parent direct-role boundary rather than re-running it; no universal
  necessity is claimed. Stored `data/raw.json` (sha256
  `de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2`) and
  `data/results.json` (sha256
  `032c21a5740d2c6fc337f5d09ab25fe793251f84ad137f650fcf72a532c41853`) match
  direct/in-memory build outputs.
- Manifest and gate state: `manifest.json` predates the revised code, data,
  visualizations and notes; the final manifest will be regenerated by the
  final gate worker, and no checker PASS is claimed until that actual refresh.
  At this documentation snapshot `verifier.py` and
  `test_stage1_contract.py` still encode the pre-review 18-check/`L+1`
  schema and currently fail; `run_all.py` lacks the test-expected
  `cross_family_study()` helper. These are gate-worker residuals, not
  changes made here.
- No physical curvature, relativity, quantum, gravity, agency, evolutionary-
  selection or spatial-dimension claim is made; low-diameter star/grid
  topologies are not equated with dimension. Prior local threshold growth
  and RAF/autocatalytic closure literature is acknowledged; no novelty claim
  is made over those general concepts.
