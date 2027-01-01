# Dispositions — Lane C team 1

Statuses use protocol vocabulary: resolved / resolved-scoped / refuted / open.
Every disposition points to exact evidence in `data/results.json`,
`data/raw.json`, `LITERATURE.md`, `claims.tsv` or tests.

- **Privileged node 0 and index-directed activation (adaptive model).**
  **Resolved-scoped (in lane C model, n=4 L=2).** K4 local rules are
  S4-equivariant under all 24 permutations (9,517,824 state/action checks, 0
  mismatches); all four single-seed initials have identical exact profiles
  (11,664 reachable states, 716 closed collectives, min 2 events); seed 3
  organizes via `grow_03, conduct_3_to_0`. Grow is symmetric XOR; every pair
  has both conduct directions. Evidence: `law_symmetry`,
  `seed_analysis`, test `test_world_rules_symmetric_no_privileged_node`.
  Caveat: non-complete supplied potentials C4/P4 have only Aut(P) symmetry
  (D4 order 8, order 2 with orbits {0,3}/{1,2}); this is supplied-potential
  structure, labelled rather than hidden.

- **Adaptive-model read-only contrast.** **Resolved-scoped (calibration).**
  Read-only probes confirm adaptive initial node 0 only, highest seed 3
  unreachable (2 states explored), pair 01 bond lower-active/higher-inactive
  only with reverse disabled, no renew/decay actions; saved results record
  all-pairs complete supplied index and 38/296 irrecoverable cases all
  node-0 disruptions. Lane C removes these three features; the adaptive model
  is preserved unmodified. Evidence: `adaptive_contrast_read_only`, test
  `test_adaptive_model_read_only_contrast`. No claim that the adaptive model
  is refuted as a whole.

- **Supplied potential connectivity vs genuinely generated connectivity.**
  **Resolved-scoped (finite n=4).** P is the supplied pair index; E(s) = active
  edge registers subset P, initially empty. At a first K4 goal, generated
  active edges = 1 while supplied potential pairs = 6. For the identical
  damaged state (active {0,1}, no edges) constructive repair is K4 3, C4 5,
  P4 unrecoverable, 2K2 unrecoverable; 2K2 cannot exceed 2 active nodes in a
  closed collective. Evidence: `controls.potential_connectivity`, test
  `test_supplied_potential_vs_generated_connectivity_repair_separation`.
  Caveat: allowing decay as repair makes all four min 3; the separation is
  constructive-only. Whether richer generated connectivity beyond pair
  registers is needed remains open.

- **Decay/unavailability unless maintained; maintenance through enabled
  operations.** **Resolved-scoped (single damage and finite bursts).** Local
  `decay_node`/`decay_edge` plus `renew` (enabled by both active endpoints)
  and `conduct` (enabled by an active pathway) form a mutual maintenance loop
  with one-site writes only. Full-lifetime ring S_cycle: 8/8 single active-site
  decays exact-restorable in 1 event (node by conduct, edge by renew); tree
  S_tree 7/7. Evidence: `closed_regenerative_case`,
  `failed_closure_cases`, tests. Caveat: no arbitrary/fair-schedule or
  infinite-horizon persistence claim; repeated same-edge decay exhausts L=2
  lifetime and is unrecoverable for P4 bridge (closed_collective None) and C4
  cycle_core (None) while C4 connected path survives.

- **Failed-closure and extinction boundaries.** **Resolved-scoped.** Distinct
  site burst k=1..3 on S_cycle all recoverable; k=4 has 1/70 unrecoverable
  (exactly all four nodes decayed); k=8 is 1/1 unrecoverable; all-inactive is
  absorbing with zero enabled actions. P4 bridge exhaustion after 2 decays is
  constructively unrecoverable. Evidence: `burst_distinct_site_decays`,
  `failed_bridge_after_two_decays`, `all_inactive_dead_state`.

- **Static persistence and "decay-as-repair" false positives.** **Refuted as
  self-maintenance.** no_decay variant has 0 damage cases (quiet persistence,
  not self-maintenance; cf. Dittrich & Speroni di Fenizio 2007 Def. 10 /
  Example 10). Allowing decay events as repair converts all 288 K4
  constructive-unrecoverable cases to cost 1 by shrinking the active set and
  equalizes potential connectivity, so it is a sensitivity/negative control,
  not maintenance. Evidence: `controls.static_persistence_negative`,
  `damage_profiles`, `claims.tsv C-REF-01/C-REF-02`. Recorded as an explicit
  prereg amendment.

- **Matched controls.** **Resolved-scoped.** Equal-cost retain-vs-remove (2
  events) success vs failure at matched budget 2 (total min 2 vs 4);
  equal-cost maintain-vs-decay (3 events) success vs failure at matched budget
  3 (total min 3 vs 6); no_renew L=2 isomorphic to base L=1 (1024 states, 60
  goals, 398 cases, same histogram); ablations no_grow/no_conduct/
  grow_both_active reach 0 closed collectives; no_edge_decay has 2688 node-only
  cases; no_node_decay has 288 unrecoverable edge cases. Evidence:
  `controls`, tests `test_matched_controls_and_negative_examples`.

- **Finite-horizon typicality negative.** **Resolved-scoped (horizon H<=4,
  n=3).** Planner min 2 events, but uniform enabled-event sampling visits a
  closed collective with exact probability 0, 1/6, 1/6, 29/126 for H=1..4 and
  is all-inactive with 1/3, 1/3, 5/9, 5/9. Evidence:
  `controls.typicality_finite_horizon`. No asymptotic/infinite claim.

- **Literature prior art claims.** **Resolved-scoped.** Autopoiesis,
  organizational closure, decay-aware chemical self-maintenance, RAF closure
  and closure of constraints are established prior art; lane C's loop is a
  finite operationalization, not claimed as a new principle. The exact
  rootless finite model/potential separation is the scoped new contribution.
  Montévil & Mossio engagement is abstract-level only (full PDF endpoints
  failed); explicitly qualified in `LITERATURE.md`.

- **Open items.** Long-horizon typical/endogenous dynamics; fair-schedule
  robust organization; self-enabling and cumulative organization; emergent
  geometry; randomized simple-rule ensembles; three-role blinding; Lean
  formalization; physical/quantum/gravity lifts. **Open**, carried forward.
