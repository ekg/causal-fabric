# Stage 1 Discoveries — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1 (reworked after independent auditor
disapproval of commit `6aa4133b`). Concrete corrected facts, measurements,
files and open questions. The required discovery note is
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.

## Findings

- **Independent auditor rejection and all corrections addressed.** The
  committed checker had omitted the mandatory discovery-note path from
  preservation checks; `check_stage1.py` now allows exactly
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md` and
  passes from repo root and `/tmp`. The false claim that roles cannot neighbor
  scaffolds on star6 is corrected: the actual obstruction is that star6 has no
  4-vertex simple path (max simple path 3 vertices), and the legal witness
  `nucleate_0,grow_1,disrupt_0,role_0,catalyze_3` ends `[3,2,1,2,0,0]` with
  role0 adjacent to newly catalyzed scaffold3, chain3 `[1,0,3]`, chain4 `None`.
  Grid2x3 reaches the alternating goal in 5 events with catalysis disabled
  (witness `nucleate_1,grow_0,grow_3,role_2,role_4`, final chain
  `[2,1,4,3]`), so final adjacency is not causal generation by catalysis.
  Equal-cost retained/removed/no-op controls (idle site 5) isolate structural
  contribution from prefix cost. Condensation's organize rule is explicitly
  `0/1/2 -> 4` with raw 1 permitted (`organize_allowed_old_states=[0,1,2]`,
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189 scale
  schedules use raw-site organize), correcting the prior conflicting docstring.
  All Stage-1 notes now report the actual final gate results and the manifest
  was regenerated last; `orientation.md` is a compliant rework orientation
  recording the initial
  pass's missing pre-work orientation as a process defect.
- **Generational family** (`generational_organization.py`, sha256
  `65bc11ef185e803e21757061eea02aac3b662b3b71745911e244627fa0986466`; exact
  finite BFS on n=6 asynchronous one-site-write worlds from raw monomers only):
  path6, cycle6 and grid2x3 reach scaffold>=3, role>=2 AND a length-4
  alternating chain in 5 events (path witness
  `nucleate_1,grow_0,role_2,catalyze_3,role_4`; organized counts
  `0,1,2,3,4,5`; chain `[1,2,3,4]`). Star6 count-only goal reaches 5
  (`nucleate_0,grow_1,grow_2,role_3,role_4`) while the alternating-chain goal
  is unreachable (1296 states) due to the simple-path obstruction.
- **Matched and equal-cost generational controls:** prevented single raw
  unreachable; removed prefix `nucleate_seed,disrupt_seed` (cost 2) returns to
  initial and needs total min 7 on path/cycle/grid2x3 (matched budget 5 fails;
  path max scaffold 3 / max role 2 separately, 28 states). Equal-cost control:
  retained `nucleate_1,disrupt_5` vs removed `nucleate_1,disrupt_1` (both cost
  2) yields retained post 4/total 6 vs removed post 5/total 7, matched budget
  6 true/false, no-op initial total 7 equal to removed. First role intact 2,
  unreachable prevented, 4 total removed; every goal-site single damage
  recovers in 1 event on path/cycle/grid2x3; star has no goal state.
- **Generational variants and corrected scale:** path6 no_catalyze min 7
  (count-only 5; uses `disrupt_2`), no_grow 5, role_scaffold_only 5;
  grid2x3 no-catalyze alternating goal in 5; symbolic relabeling preserves min
  5 and same witness. Scale law is minimum events `max(L,5)` and capacity
  `n>=max(L,5)` on path/cycle for even `L>=4`, with 24/24 optimal schedules;
  explicit L4 n5 (5 events), L6 n6 (6 events), L8 n8 (8 events); exact n6 path
  BFS matches L4=5 and L6=6; counterexamples L6 n8 (6 events, scaffold3/role3,
  old predicted 7), L8 n9 (8 events, scaffold4/role4, old predicted 9 and
  capacity n>=10 false), L4 n5 (5 events, scaffold3/role2, old capacity n>=6
  false).
- **Resource condensation** (`resource_condensation.py`, sha256
  `e0cd5a10555ef9c61c2ac215f07775f80556dd2e58b0f40b6009d1cdccdf0eff`): all
  four topologies path/cycle/star/grid2x3 reach catalyst>=3, role>=2 in 6
  events (path/cycle/grid witness
  `gather_1,condense_1,grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`;
  star seed 0); prevented unreachable; removed prefix
  `gather_seed,condense_seed,disrupt_seed` (cost 3) returns to initial, total
  min 9, matched budget 7 fails; first catalyst 2; first role 3 intact, 6
  removed total, unreachable prevented; every goal site recovers in 1 event
  (5 sites); catalyst+role count grows 0->5 across 6 events on path.
- **Equal-cost condensation controls (all four graphs):** retained
  `gather_1,condense_1,disrupt_5` vs removed
  `gather_1,condense_1,disrupt_1` (both cost 3) gives retained post 4/total 7
  vs removed post 6/total 9; matched budget 7 true/false; no-op initial total 9
  equals removed (star uses seed 0 for gather/condense/disrupt).
- **Condensation variants/scale/rule:** threshold1 on prevented single raw
  reaches 6; threshold3, no-grow and no-organize intact unreachable; 189/189
  explicit path/cycle/star n=6..12 schedules achieve k+r+1 optimally; exact n6
  BFS matches 2,3,4,5,6; organize old states 0/1/2 with raw 1 permitted,
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]`, 141/189
  schedules use the raw-site transition.
- **Cross-family direct synthesis:** `cross_family.build_study()` runs
  directly and equals `raw["cross_family"]`; `run_all.build_raw()` equals
  stored raw (`6fcff0f7...`), `run_all.build_summary(...)` equals stored
  results summary (`eef635d7...`); `first_role_removed_total` 4/6; 9 shared
  principles and 6 tension keys; `cross_family_module_note` absent.
- **Lean:** `AutonomousDialecticStage1.lean` compiles rc0; `#print axioms`
  gives `first_writer_necessity` `[propext, Quot.sound]`,
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` `[propext, Classical.choice,
  Quot.sound]`, with helper lemmas verified; arbitrary finite n/Q
  one-site-write worlds and combined two-predicate structure sites; no
  forbidden tokens.
- **Prior art (no novelty claim):** Gravner & Griffeath (1998, *Adv. Appl.
  Math.* 21(2):241-304, DOI `10.1006/aama.1998.0599`) Section 2 eq. (2.1)
  threshold growth and Theorem 1 Shape Theorem (PDF p. 6); Hordijk, Hein &
  Steel (2010, *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`) Section 2
  RA/F-generated/RAF definitions (necessary not sufficient for life). Primary
  sources fetched and read; neighboring context only.
- **Final gates (actual):** verifier PASS (12 checks, 0 errors, 298 tamper
  probes, 8 categories); pytest 6 passed; `visualize.py --check --json` ok=true
  for 3 SVGs (`metadata_sha256=f1914c80...`); Lean compile/axioms rc0;
  `check_stage1.py --json` PASS with `errors=[]` from repo root and `/tmp`
  after manifest regeneration covering required Stage-1 code/data/docs/
  visualizations, agenda, root docs and discovery note with exact hashes,
  `claim_count=9` and matching `claim_sha256`.

## Surprises

- Star6 can have a role adjacent to a newly catalyzed scaffold (legal witness
  role0 adjacent scaffold3, chain3 `[1,0,3]`) and still be unable to satisfy a
  length-4 alternating-chain goal because the graph has no 4-vertex simple
  path; counts and adjacency alone do not diagnose the obstruction.
- Grid2x3 reaches the alternating-chain goal in 5 events with catalysis
  disabled, so final adjacency does not establish causal generation by
  catalysis; catalysis lowers path6 cost from 7 to 5 but is not a universal
  necessity for adjacency.
- Equal-cost retained/removed/no-op controls are essential: both removed
  histories return exactly to initial, so their extra total min (7 vs 5
  generational; 9 vs 6 condensation) could be confused with elapsed prefix
  cost. Holding prefix cost fixed with an idle-site no-op shows the formed
  structure contributes 2 events of remaining-goal reduction (generational
  post 4 vs 5; condensation post 4 vs 6), and the no-op initial control equals
  the removed total.
- The condensation rule conflict was substantive: organizing raw sites is not
  an edge case—141/189 explicit scale schedules use it, and the raw-using
  witness `gather_1,condense_1,organize_0` -> `[4,3,1,0,0,0]` relies on it.
- The old `L+1` scale formula failed at L>=6 because the alternating chain
  itself supplies L/2>=3 scaffolds and L/2>=2 roles (L events on n=L suffice);
  L=4 needs a third scaffold site (5 events on n>=5), giving `max(L,5)`.
- Condensation's count goal is topology-invariant across path/cycle/star/grid
  (6/9), whereas the generational alternating-chain goal distinguishes star
  from path/cycle/grid2x3; topology matters when the goal contains
  simple-path adjacency.
- no_grow and role_scaffold_only generational path6 still reach 5 via
  role-catalyzed scaffold creation; threshold1 turns the prevented single raw
  into a full condensation seed at cost 6; threshold3 on degree-2 path is
  impossible.

## Open questions

- Which structural necessities survive arbitrary local rule classes beyond
  the shared one-site-write first-writer/accumulation and two-predicate bounds?
  Stage 1 has two finite rule families plus variants; family-specific rules are
  not formalized in Lean.
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness? Stage 1 is finite
  deterministic exact BFS plus n<=12 schedules only.
- Is alternation/generation (not merely counts) required for cumulative
  organization generally, and how should organization profiles be compared
  across rule families without a single scalar or count target?
- What adaptive-topology and observer-relative discovery experiments would
  test these principles independently of the declared witnesses?
- What additional axioms would any relativity/quantum/gravity lift require,
  and can any be derived rather than assumed? All such lifts remain unclaimed.
