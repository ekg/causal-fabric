# Stage 1 Discoveries — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Concrete facts, files,
measurements and unresolved questions. Documentation-only update after the
independent review; no code, data or manifest edited here.

## Findings

- **Reviewer P0/P1/P2 documentation fixes applied.** P0: the refuted old
  generational scale law `L+1` events / `n>=L+2` capacity is replaced by
  `min_events=max(L,5)` and `capacity n>=max(L,5)`; `checks_total=24`
  schedules over path/cycle n in {5,6,8,10,12}, L in {4,6,8} with
  n>=max(L,5), all optimal; explicit L4 (5 events, n>=5, witness
  `nucleate_1,role_2,catalyze_3,role_4,grow_0`), L6 (6 events, n>=6,
  `nucleate_1,role_0,role_2,catalyze_3,role_4,catalyze_5`), and L8 (8 events,
  n>=8, adds `role_6,catalyze_7`) schedules; explicit refutation
  counterexamples `L6_n8_refutes_L_plus_1` (n8 L6, 6 events, scaffold3/role3,
  old predicted 7), `L8_n9_refutes_L_plus_1_and_capacity` (n9 L8, 8 events,
  scaffold4/role4, old predicted 9 and old capacity n>=10 false), and
  `L4_n5_refutes_n_ge_L_plus_2_capacity` (n5 L4, 5 events, scaffold3/role2,
  old capacity n>=6 false); exact n6 path BFS matches L4=5 and L6=6.
  P1: direct `cross_family.build_study()` works (no alias/monkeypatch/
  `KeyError`), reads `first_role_removed_total` directly (4 generational,
  6 condensation), `cross_family_module_note` removed, and shared-principles
  wording qualifies path/cycle/grid2x3, records the star exception, cites
  the preserved parent direct-role boundary not re-run, and avoids
  overgeneralization. P2: stale hashes/numbers removed; manifest explicitly
  pending final gate-worker regeneration; no checker PASS claimed.
- **Generational family** (`experiments/autonomous_organization/dialectic/stage1/generational_organization.py`,
  sha256 `ddc9bdcd23a43fd813ba0c2e872d596db6b78fd784bb8736a546cbb0eaf6acea`,
  exact finite BFS on n=6 asynchronous one-site-write worlds with raw
  monomers only): path6, cycle6 and grid2x3 reach the goal (scaffold>=3,
  role>=2 AND a length-4 alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain) in
  5 events; path witness `nucleate_1,grow_0,role_2,catalyze_3,role_4`; path
  growth trace organized counts `0,1,2,3,4,5` strictly cumulative, final
  chain `[1,2,3,4]`. Star6 reaches the count-only goal in 5 events
  (`nucleate_0,grow_1,grow_2,role_3,role_4`) but the alternating-chain goal is
  unreachable at any budget (1296 states).
- **Matched generational comparison**: prevented single raw unreachable;
  removed prefix `nucleate_seed,disrupt_seed` (cost 2) returns to initial and
  needs total min 7 on path/cycle/grid2x3 (fails matched budget 5; path max
  scaffold 3 / max role 2 separately, 28 states). First role costs 2 intact,
  unreachable prevented, 4 total removed. Every goal-site single damage
  recovers in 1 event on path/cycle/grid2x3 (5 sites each); star has no goal
  state so no recovery claim.
- **Generational variants**: path6 no_catalyze min 7 (count-only 5; uses
  `disrupt_2`), no_grow 5, role_scaffold_only 5; symbolic relabeling
  preserves min 5 and the same witness (`representation_invariant=true`).
- **Resource condensation family** (`resource_condensation.py`, exact finite
  BFS on n=6): all four topologies path/cycle/star/grid2x3 reach
  catalyst>=3 & role>=2 in 6 events (path witness `gather_1,condense_1,
  grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`; star seeds at center
  0); prevented unreachable; removed prefix `gather_seed,condense_seed,
  disrupt_seed` (cost 3) returns to initial and needs total min 9, failing
  matched budget 7; first catalyst 2; first role 3 intact, 6 removed total,
  unreachable prevented; every goal site recovers in 1 event (5 sites);
  catalyst+role count grows 0->5 across the 6 events on path.
- **Condensation variants/scale**: threshold1 on prevented single raw reaches
  the goal in 6; threshold3 intact unreachable; no_grow and no_organize
  intact unreachable; 189/189 path/cycle/star n=6..12 schedules achieve
  k+r+1 events optimally; exact n6 BFS matches 2,3,4,5,6 for (k,r) =
  (1,0),(2,0),(2,1),(3,1),(3,2).
- **Cross-family direct synthesis**: `cross_family.build_study()` succeeds
  directly; `raw["cross_family"] == cross_family.build_study()` and
  `run_all.build_raw() == raw.json` (raw sha256
  `de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2`,
  results sha256
  `032c21a5740d2c6fc337f5d09ab25fe793251f84ad137f650fcf72a532c41853`);
  9 shared principles and 6 tension keys; `first_role_removed_total` 4/6;
  `cross_family_module_note` absent.
- **Lean**: `AutonomousDialecticStage1.lean` compiles rc0; `#print axioms`
  gives `first_writer_necessity` [propext, Quot.sound],
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` [propext, Classical.choice,
  Quot.sound] (helpers `new_active_mem_writes` [propext, Quot.sound],
  `newly_active_sites_lower_bound` [propext, Classical.choice, Quot.sound],
  `applyEvent_eq_of_ne` [propext]). Theorems quantify over arbitrary finite
  n/Q one-site-write local-event worlds and combined two-predicate structure
  sites.
- **Prior art** (no novelty claim): Gravner & Griffeath (1998, Adv. Appl.
  Math. 21(2):241-304, DOI 10.1006/aama.1998.0599) Section 2 eq. (2.1)
  threshold growth and Theorem 1 Shape Theorem (PDF p. 6); Hordijk, Hein &
  Steel (2010, Entropy 12(7):1733-1742, DOI 10.3390/e12071733) Section 2
  RA/F-generated/RAF definitions. Neighboring established concepts; stage 1
  claims only its declared finite operational construction.
- **Artifact/gate status**: `visualize.py --check --json` returns `ok=true`
  for 3 SVGs (`metadata_sha256`
  `c52dddfc76e9e7fac9d614fbe9abcba24b63b7781b8f7071fe6f11477c02d9d2`);
  Lean passes. However, at this documentation snapshot `verifier.py`
  (`f3012de8...`) and `test_stage1_contract.py` (`53b947ce...`) still encode
  the pre-review 18-check/`L+1`/`cross_family_module_note` schema and fail
  (verifier `KeyError: exact_n6_bfs_check`; pytest 2 failed, 1 passed);
  `run_all.py` lacks the test-expected `cross_family_study()`; and
  `manifest.json` (`96b7d5b6...`) is stale. The final gate worker must
  refresh these and regenerate the manifest; no checker PASS is claimed
  until then.

## Surprises

- Star6 reaches the generational count-only goal in 5 events while the
  alternating-chain goal is unreachable: structure counts alone can hide
  missing adjacency/generation, so the cumulative-organization predicate needs
  more than counts.
- No-grow generational path6 still reaches the full goal in 5 events
  (`nucleate_1,role_2,catalyze_3,role_4,catalyze_5`), and role_scaffold_only
  also reaches 5: scaffold growth and role propagation are not necessary under
  these variants because role-catalyzed scaffold creation supplies alternation.
- Turning catalysis off only raises the generational path6 cost from 5 to 7
  and requires a local `disrupt` to free a site; the organizing scaffold is
  still reachable by another schedule.
- The old claimed `L+1` scale formula was not even a lower bound for L>=6:
  an alternating chain of length L>=6 itself supplies L/2>=3 scaffolds and
  L/2>=2 roles, so L events on n=L suffice; for L=4 the goal counts need a
  third scaffold site, making 5 events on n>=5 tight. Hence `max(L,5)`.
- Condensation's count goal is topology-invariant across path/cycle/star/grid
  at 6/9 costs, whereas the generational alternating-chain goal distinguishes
  star from path/cycle/grid2x3; topology matters when the goal contains an
  adjacency/chain requirement.
- Threshold1 turns the "prevented" single-raw initial state into a full
  condensation seed with the same 6-event cost; threshold3 on degree-2 path is
  impossible, showing prevention is threshold-capacity-sensitive.
- Removing an autonomously formed structure raises total minimum cost by 2
  (generational 5->7) or 3 (condensation 6->9) and flips matched-budget
  success to failure even though the finite world remains recoverable with
  more budget.

## Open questions

- Does any non-tautological structural necessity hold across arbitrary local
  rule classes, or only the one-site-write first-writer/accumulation bound
  plus rule-conditioned statements? The two families differ on whether counts
  or adjacency matter and on which rules are needed.
- How do stochastic, continuous, infinite-state and asymptotic versions
  behave without importing a global clock, metric or compactness? Stage 1 is
  finite deterministic exact BFS plus n<=12 schedules only.
- Is alternation/generation (not merely counts) required for cumulative
  organization in general, and how should organization profiles be compared
  across rule families without a single scalar or count target?
- What adaptive-topology and observer-relative discovery experiments would
  test these principles independently of the declared witnesses?
- What additional axioms would be required for any relativity/quantum/gravity
  lift, and can any of them be derived rather than assumed? All such lifts
  remain unclaimed.
- Gate follow-up: update `verifier.py` and `test_stage1_contract.py` from the
  pre-review 18-check/`L+1`/`cross_family_module_note` schema (and reconcile
  `run_all.cross_family_study()`), regenerate `manifest.json` in the final
  gate worker, then rerun `check_stage1.py --json`; do not claim PASS before
  that actual refresh.
