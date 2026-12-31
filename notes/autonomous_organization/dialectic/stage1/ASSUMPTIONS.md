# Stage 1 Assumptions — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1 (reworked after independent auditor
disapproval of commit `6aa4133b`). Assumptions below match the revised code,
data, verifier and documentation.

- **Local-event semantics.** Finite deterministic asynchronous local-event
  worlds from `experiments/autonomous_organization/autonomy_core.py`: an event
  reads its declared local sites plus its write site and writes exactly one
  site; a disabled event returns `None`; histories are finite event words; cost
  is event count (1 per successful event), not a clock. No primitive global
  clock, foliation, spatial lattice, metric, dimension or physical substrate is
  assumed.
- **Generational family** (vacant0, raw1, scaffold2, role3). Initial states
  contain raw monomers only (path/cycle/grid: raw at sites 0 and 2; star: raw
  at sites 1 and 2); no scaffold or role is supplied or installed. Uniform
  per-site rules: `nucleate_i` (vacant with >=2 raw neighbors -> scaffold),
  `grow_i` (vacant/raw with adjacent scaffold -> scaffold), `role_i`
  (vacant/raw with adjacent scaffold/role -> role), `catalyze_i` (vacant with
  adjacent role -> scaffold), `disrupt_i` (site -> vacant). Goal: `scaffold>=3`,
  `role>=2` **and** a simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of
  length 4. Matched budget is 5; removed prefix is `nucleate_seed`,
  `disrupt_seed` (cost 2).
- **Star obstruction semantics.** `alternating_chain` searches simple paths of
  distinct vertices (no repeated vertices or edges). Star6 has max simple path
  3 vertices (leaf-hub-leaf), so no 4-vertex simple path exists and the length-4
  alternation goal is structurally impossible regardless of states. This is not
  an inability of roles to neighbor scaffolds: the legal word
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]` with
  role0 adjacent to newly catalyzed scaffold3, chain length 3 `[1,0,3]`, chain
  length 4 `None`. Count-only goal is evaluated separately and reaches 5 on
  star6.
- **Grid no-catalyze control.** `intact_no_catalyze_grid` disables the
  `catalyze` rule on grid2x3 while keeping all other rules and initial raw
  monomers; goal reachability and minimum cost are recomputed by exact BFS.
  It reaches the alternating-chain goal in 5 events via
  `nucleate_1,grow_0,grow_3,role_2,role_4` (final chain `[2,1,4,3]`, zero
  catalyze events). Final adjacency is therefore not assumed to establish
  causal generation by catalysis.
- **Equal-cost intervention controls.** Each family compares a retained
  structure prefix and a removed-structure prefix of equal cost, using idle
  initially vacant site 5: `disrupt_5` is a no-op there, while disrupting the
  formed seed site returns to the initial state. For generational
  path/cycle/grid2x3: retained `nucleate_1,disrupt_5` vs removed
  `nucleate_1,disrupt_1` (both cost 2); for condensation all four graphs:
  retained `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3; star uses seed site 0 instead
  of 1). No-op initial controls use repeated `disrupt_5` of the same cost and
  leave the initial state unchanged. This holds elapsed prefix cost and event
  type fixed so the retained-versus-removed difference is attributable to the
  causal intervention on the formed structure. On generational star6 the
  remaining/total/matched values are `null` because the alternating-chain goal
  is unreachable.
- **Resource condensation family** (vacant0, raw1, double2, catalyst3, role4).
  Same initial raw configurations (star seed 0, others seed 1); no
  catalyst/role supplied or installed. Uniform rules: `gather_i` (vacant with
  >=2 raw neighbors -> double), `condense_i` (double with >=2 raw neighbors ->
  catalyst), `grow_catalyst_i` (vacant/raw/double with adjacent catalyst ->
  catalyst), `organize_i` (vacant/raw/double with adjacent catalyst/role ->
  role; old states 0/1/2, raw 1 explicitly permitted), `disrupt_i` (-> vacant).
  Explicit metadata `organize_allowed_old_states=[0,1,2]`; witness
  `gather_1,condense_1,organize_0` acts on old raw state 1 and yields
  `[4,3,1,0,0,0]`; 141/189 explicit scale schedules use the raw-site organize
  transition. Goal: `catalyst>=3` and `role>=2`. Matched budget is 7; removed
  prefix is `gather_seed`, `condense_seed`, `disrupt_seed` (cost 3).
- **Rule variants.** Declared per-family only: generational `allow_catalyze`,
  `allow_grow`, `role_rule="scaffold_only"` on path6 plus the separate grid2x3
  `allow_catalyze=False` control; condensation `gather_threshold`/
  `condense_threshold`, `allow_grow`, `allow_organize` on path6. The preserved
  `direct_raw` role-rule counterexample is cited from the prior refocus study
  (`notes/autonomous_organization/claims.tsv` AA-06 and
  `experiments/autonomous_organization/autonomy_worlds.py:275-282`), not
  re-run in this stage's modules.
- **Representation variant.** Relabels integer states to strings on path6 with
  the same event rules/neighbors; invariance is tested at the achieved min-cost
  witness level on that world only.
- **Scale studies.** Explicit local-rule schedules (not BFS) over path/cycle
  n in {5,6,8,10,12} and even chain lengths L in {4,6,8} with capacity
  `n>=max(L,5)` for generational (24 rows), and over path/cycle/star
  n in {6,8,10,12} for condensation k in 1..4, r in 0..3 with capacity
  k+r<=n (189 rows). Generational minimum events are `max(L,5)` (each of L
  chain sites needs a write, and goal counts need >=5 distinct structure
  sites), not the refuted old `L+1`; capacity is `n>=max(L,5)`, not `n>=L+2`.
  Exact BFS checks are only for n=6 finite worlds (generational path L=4 -> 5
  and L=6 -> 6; condensation five (k,r) rows); n<=12 schedules are symbolic
  witnesses checked by direct local rule simulation. Infinite/asymptotic/
  stochastic/continuous extensions remain open/scoped.
- **Recovery.** Measured from the final goal state: disrupt one goal
  scaffold/catalyst/role site, then exact BFS back to the same goal predicate;
  `all_single_site_recoverable` is false when no goal state exists (star
  generational), so no repair claim is made there.
- **Lean.** `experiments/autonomous_organization/dialectic/stage1/
  AutonomousDialecticStage1.lean` (sha256
  `dd43204d9cf51669cf415f8dba1b7f7306503b13408a4ee56d54020c9a974e2c`) defines
  finite `LocalState n Q = Fin n -> Q` and one-site-write `LocalEvent`
  (correspondence to `autonomy_core.py` documented in the file); the three
  `theorem_map.tsv` declarations `first_writer_necessity`,
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` compile and are verified with
  standard axioms only, with helper lemmas `new_active_mem_writes`,
  `newly_active_sites_lower_bound` and `applyEvent_eq_of_ne`. These establish
  the shared one-site-write first-writer/accumulation and two-predicate
  structure-growth bounds over arbitrary finite n/Q; family-specific
  transition rules are carried by exact BFS and counterexamples only.
- **Cross-family synthesis.** `cross_family.build_study()` works directly,
  reading `first_role_removed_total` from both family studies (values 4
  generational / 6 condensation) with no compatibility wrapper;
  `cross_family_module_note` is absent. `run_all.py` calls the three module
  studies directly. Shared principles are scoped to the declared two families,
  qualify path/cycle/grid2x3 (and star in condensation), record the
  generational star simple-path exception, grid no-catalyze boundary and
  equal-cost controls, and cite the preserved parent direct-role boundary
  rather than re-running it; no universal necessity is claimed.
- **Manifest and gates.** The final manifest was regenerated after all notes
  were final, covering required Stage-1 code/data/docs/visualizations, agenda,
  root docs and discovery note with exact hashes, `claim_count=9`, exact
  `claim_sha256` and actual verifier tamper counts. Final gates pass:
  verifier 12 checks / 0 errors / 298 tamper probes / 8 categories; pytest 6
  passed; visualize ok=true with 3 SVGs; Lean compile/axioms rc0; checker PASS
  from repository root and `/tmp`. All final gates pass against the refreshed
  manifest. Gate and probe counts are validation scaffolding, not progress
  measures.
- **Scope exclusions.** No physical curvature, relativity, quantum, gravity,
  agency, evolutionary-selection or spatial-dimension claim is made;
  low-diameter star/grid topologies are not equated with dimension. Prior local
  threshold growth and RAF/autocatalytic closure literature is acknowledged; no
  novelty claim is made over those general concepts.
