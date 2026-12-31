# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic.
Notes: `notes/autonomous_organization/dialectic/stage1/`. Documentation-only
update after independent review; no code/data/manifest edited. Current
artifacts: `experiments/autonomous_organization/dialectic/stage1/data/raw.json`
(sha256 `de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2`,
195779 bytes), `data/results.json` (sha256
`032c21a5740d2c6fc337f5d09ab25fe793251f84ad137f650fcf72a532c41853`, 10436
bytes), `generational_organization.py` (sha256
`ddc9bdcd23a43fd813ba0c2e872d596db6b78fd784bb8736a546cbb0eaf6acea`),
`cross_family.py` (sha256
`eedb4309fcf6ccd54ffeefcc4bbfdf0695b5a758438f5918e1da5dc38bebcbbc`),
`run_all.py` (sha256
`11a9160bbee548c7d45e13b6f136a8ef81d083bea2a591b71ee16fed1eb7e275`).

## Findings

- **Reviewer P0/P1/P2 documentation fixes applied.** P0: refuted old
  generational scale law `L+1` events / `n>=L+2` capacity replaced by
  `min_events=max(L,5)` and `capacity n>=max(L,5)`; `checks_total=24`
  schedules over path/cycle n in {5,6,8,10,12}, L in {4,6,8}, n>=max(L,5),
  all optimal; explicit L4 (5 events, `nucleate_1,role_2,catalyze_3,role_4,
  grow_0`), L6 (6 events, `nucleate_1,role_0,role_2,catalyze_3,role_4,
  catalyze_5`), L8 (8 events, adds `role_6,catalyze_7`) schedules; explicit
  counterexamples `L6_n8_refutes_L_plus_1` (n8 L6, 6 events, scaffold3/role3,
  old predicted7), `L8_n9_refutes_L_plus_1_and_capacity` (n9 L8, 8 events,
  scaffold4/role4, old predicted9 and capacity n>=10 false), and
  `L4_n5_refutes_n_ge_L_plus_2_capacity` (n5 L4, 5 events, scaffold3/role2,
  old capacity n>=6 false); exact n6 path BFS matches L4=5 and L6=6.
  P1: direct `cross_family.build_study()` succeeds (no alias/monkeypatch/
  `KeyError`), reads `first_role_removed_total` directly (4 generational /
  6 condensation), `cross_family_module_note` removed; shared principles (9)
  qualify path/cycle/grid2x3, record star exception, cite preserved parent
  direct-role boundary not re-run, no overgeneralization. P2: stale hashes/
  numbers removed; manifest explicitly pending final gate-worker regeneration;
  no checker PASS claimed.
- **Generational family** (n=6 exact BFS, raw monomers only, no supplied/
  installed structure; goal scaffold>=3, role>=2 AND length-4 alternating
  SCAFFOLD-ROLE-SCAFFOLD-ROLE chain): path6/cycle6/grid2x3 intact min 5
  events (path witness `nucleate_1,grow_0,role_2,catalyze_3,role_4`; growth
  trace organized counts `0,1,2,3,4,5` strictly cumulative, final chain
  `[1,2,3,4]`); star6 alternating-chain goal unreachable (1296 states) while
  count-only goal reaches 5 (`nucleate_0,grow_1,grow_2,role_3,role_4`);
  prevented single raw unreachable; removed prefix `nucleate_seed,
  disrupt_seed` (cost2) returns to initial, total min 7 on path/cycle/grid2x3
  (matched budget5 fails); first role intact 2, removed total 4, prevented
  unreachable; every goal-site single damage recovers in 1 event on
  path/cycle/grid2x3 (5 sites); star has no goal state.
- **Generational variants/scale**: path6 no_catalyze min 7 (count-only 5;
  uses `disrupt_2`), no_grow 5, role_scaffold_only 5; symbolic relabeling
  preserves min 5 and same witness; 24/24 path/cycle schedules optimal
  (`max(L,5)`), exact n6 BFS L4=5/L6=6.
- **Resource condensation family** (n=6 exact BFS): all four topologies
  path/cycle/star/grid2x3 intact min 6 (path witness `gather_1,condense_1,
  grow_catalyst_0,grow_catalyst_2,organize_3,organize_4`; star seeds at
  center 0); prevented unreachable; removed prefix `gather_seed,
  condense_seed,disrupt_seed` (cost3) returns to initial and total min 9
  (matched budget7 fails); first catalyst 2; first role intact 3, removed
  total 6, prevented unreachable; every goal site recovers in 1 event (5
  sites); path catalyst+role counts grow 0->5 across 6 events.
- **Condensation variants/scale**: threshold1 prevented single raw reaches
  goal in 6; threshold3 intact unreachable; no_grow and no_organize intact
  unreachable; 189/189 path/cycle/star n=6..12 schedules achieve k+r+1
  optimally; exact n6 BFS matches 2,3,4,5,6 for (k,r)=(1,0),(2,0),(2,1),
  (3,1),(3,2).
- **Cross-family direct build**: `cross_family.build_study()` runs directly
  and equals `raw["cross_family"]`; `run_all.build_raw() == raw.json`;
  `first_role_removed_total` 4/6; 9 shared principles; 6 tension keys;
  `cross_family_module_note` absent.
- **Lean** (`AutonomousDialecticStage1.lean`, sha256
  `dd43204d9cf51669cf415f8dba1b7f7306503b13408a4ee56d54020c9a974e2c`):
  compiles rc0; `first_writer_necessity` [propext, Quot.sound],
  `autonomous_accumulation_lower_bound` and
  `combined_structure_growth_lower_bound` [propext, Classical.choice,
  Quot.sound]; no forbidden tokens; arbitrary finite n/Q one-site-write
  worlds plus combined two-predicate structure sites.
- **Prior-art check, no novelty claim**: Gravner & Griffeath 1998 (Adv.
  Appl. Math. 21(2):241-304, DOI 10.1006/aama.1998.0599) Section 2 eq. (2.1)
  threshold growth and Theorem 1 Shape Theorem (PDF p. 6); Hordijk, Hein &
  Steel 2010 (Entropy 12(7):1733-1742, DOI 10.3390/e12071733) Section 2
  RA/F-generated/RAF definitions.
- **Artifact/gate status**: `visualize.py --check --json` returns `ok=true`
  for 3 SVGs with metadata sha256
  `c52dddfc76e9e7fac9d614fbe9abcba24b63b7781b8f7071fe6f11477c02d9d2`;
  Lean passes. At this snapshot `verifier.py` (`f3012de8...`) and
  `test_stage1_contract.py` (`53b947ce...`) still encode pre-review
  18-check/`L+1`/`cross_family_module_note` schema and fail (verifier
  `KeyError: exact_n6_bfs_check` at `verifier.py:1191`; pytest 2 failed,
  1 passed); `run_all.py` lacks test-expected `cross_family_study()`;
  `manifest.json` (`96b7d5b6...`) is stale pending final gate-worker
  regeneration; no checker PASS claimed.

## Surprises

- Star6 reaches count-only goal in 5 while alternating-chain goal is
  unreachable: counts alone can miss adjacency/generation.
- no_grow generational path6 still reaches full goal in 5 via role-catalyzed
  scaffolds; role_scaffold_only also reaches 5; catalysis off raises cost
  5->7 and needs `disrupt_2`.
- The old L+1 claim fails at L>=6 because the chain itself has L/2>=3
  scaffolds and L/2>=2 roles (L events on n=L suffice); L=4 needs a third
  scaffold site (5 events on n>=5), giving max(L,5).
- Condensation's count goal is topology-invariant across path/cycle/star/grid
  (6/9), whereas generational alternating-chain goal distinguishes star from
  path/cycle/grid2x3.
- Threshold1 turns prevented single raw into full seed at cost 6; threshold3
  on degree-2 path is impossible.
- Removal adds 2 (gen 5->7) or 3 (cond 6->9) total events and flips
  matched-budget success to failure while finite worlds remain recoverable
  with more budget.
- Cross-family direct build is now clean; remaining failures are solely
  pre-review gate tooling/manifest, not the revised study outputs.

## Open questions

- Which structural necessities survive arbitrary local rule classes beyond
  the one-site-write first-writer/accumulation bound? Present results are two
  finite rule families plus variants.
- Stochastic/continuous/infinite-state/asymptotic organization without a
  global clock or metric; stage 1 is finite deterministic exact only.
- Is alternation/generation necessary for cumulative organization generally,
  and how to compare profiles across rule families without a single scalar?
- Adaptive-topology and observer-relative discovery tests; shared-fabric laws;
  all physical/quantum/gravity/agency/selection lifts remain unclaimed
  (explicit extra axioms required).
- Gate follow-up: update `verifier.py`/`test_stage1_contract.py` and reconcile
  `run_all.cross_family_study()`, regenerate `manifest.json` in the final gate
  worker, then rerun `check_stage1.py --json`; do not claim PASS before actual
  refresh.
