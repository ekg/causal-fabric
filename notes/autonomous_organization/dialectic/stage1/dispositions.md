# Stage 1 Dispositions — Autonomous Organization Dialectic

Run `d-20261231T092855-86b69918`, stage 1. Each seed/agenda item is disposed
with the status and exact finite evidence measured in this stage.

- **Autonomous formation (no supplied/installed structure) — RESOLVED in the
  declared worlds.** Both `generational_organization.py` and
  `resource_condensation.py` start from raw monomers only under uniform local
  one-site-write events; there is no installation action or initial
  scaffold/catalyst/role. Generational path/cycle/grid2x3 nucleate and grow to
  the goal in 5 events
  (`nucleate_1,grow_0,role_2,catalyze_3,role_4` on path); condensation
  path/cycle/star/grid2x3 form 3 catalysts + 2 roles in 6 events. Growth
  traces show the ordered first-writer sequence, not a supplied structure.
- **Intact/prevented/removed matched rules and budgets — RESOLVED on
  path/cycle/grid2x3 in both families and on star in condensation; star
  generational alternating-chain exception recorded.** Same declared rules
  and event costs per family: generational budget 5 gives intact success in
  5, prevented single-raw unreachable at any budget, removed
  (`nucleate_seed,disrupt_seed`, returns to initial) total min 7 and goal
  failure at matched budget 5; first role intact 2, removed total 4,
  prevented unreachable. Condensation budget 7 gives intact success in 6,
  prevented unreachable, removed
  (`gather_seed,condense_seed,disrupt_seed`, returns to initial) total min 9
  and failure at matched budget 7; first role intact 3, removed total 6,
  prevented unreachable. Thus structure presence lowers resource cost and
  enables role organization causally unreachable without it under the
  declared base rules. Generational star6 is the recorded boundary: its
  alternating-chain goal is unreachable while count-only goal is reachable in
  5 events.
- **Cumulative organization (not static/noisy/isolated repair) — RESOLVED
  with a scope boundary.** Generational path growth trace has organized
  (`scaffold+role`) counts 0,1,2,3,4,5 strictly cumulative and ends in an
  actual alternating chain `[1,2,3,4]`; condensation path grows
  catalyst+role counts 0->5 across 6 events. Every goal site in path/cycle/
  grid2x3 (generational) and all four topologies (condensation) recovers from
  single-site disruption in 1 local event; star generational has no goal
  state so recovery is empty. Star6 reaches the generational count-only goal
  in 5 while the alternating-chain goal is unreachable, so counts alone do
  not establish cumulative adjacency/generation.
- **Rule/topology/representation/scale principles — RESOLVED/PARTIALLY
  SCOPED.** Rule variants: generational path6 no_catalyze needs 7 (count-only
  5; uses `disrupt_2`), no_grow 5, role_scaffold_only 5; condensation path6
  threshold1 on prevented single raw reaches 6, threshold3/no-grow/no-
  organize intact unreachable. Topology: condensation cost profile is
  invariant across path/cycle/star/grid; generational path/cycle/grid2x3
  share the cost-5 alternating goal but star blocks the chain while count-only
  remains 5. Representation: symbolic relabeling preserves generational min
  cost 5 and the same witness. Scale: corrected generational law is
  `max(L,5)` minimum events and capacity `n>=max(L,5)` on path/cycle;
  24/24 explicit schedules (n in {5,6,8,10,12}, L in {4,6,8}, n>=max(L,5))
  are optimal, with explicit L=4 (5 events, n>=5), L=6 (6 events, n>=6) and
  L=8 (8 events, n>=8) schedules; exact n6 path BFS matches L=4 -> 5 and
  L=6 -> 6. Old `L+1` events / `n>=L+2` capacity is explicitly refuted by
  L6 n8 (6 events), L8 n9 (8 events) and L4 n5 (5 events). Condensation
  189/189 schedules (path/cycle/star n=6..12) achieve k+r+1 and are optimal;
  exact n6 BFS matches 2,3,4,5,6. General all-rule/infinite/asymptotic
  claims remain open.
- **Cross-family synthesis — RESOLVED for the two declared families.**
  Direct `cross_family.build_study()` now works (no alias/monkeypatch/
  `KeyError`), reading `first_role_removed_total` directly (4 generational /
  6 condensation); `cross_family_module_note` removed; `run_all.build_raw()`
  equals stored `data/raw.json`. Shared principles (9) qualify path/cycle/
  grid2x3, record the star exception, cite the preserved parent direct-role
  boundary rather than re-running it, and avoid universal overgeneralization.
  Six tension keys are disposed above; general cross-family claims remain
  scoped/open.
- **Lean necessity — RESOLVED for the shared local-write bounds, SCOPED.**
  `experiments/autonomous_organization/dialectic/stage1/AutonomousDialecticStage1.lean`
  compiles rc0; theorem_map declarations `first_writer_necessity` [propext,
  Quot.sound], `autonomous_accumulation_lower_bound` [propext,
  Classical.choice, Quot.sound] and `combined_structure_growth_lower_bound`
  [propext, Classical.choice, Quot.sound] are verified via `#print axioms`;
  helper lemmas `new_active_mem_writes`, `newly_active_sites_lower_bound` and
  `applyEvent_eq_of_ne` also verified. No `sorry`/`admit`/`native_decide`/
  `unsafe`/custom `axiom` code tokens. This proves one-site-write first-writer/
  accumulation and combined two-predicate structure-growth lower bounds over
  arbitrary finite n/Q local-event worlds. Family-specific transition rules
  are not additionally formalized; their necessity is finite exact BFS plus
  counterexamples.
- **Counterexamples — RECORDED.** Generational: star blocks alternating chain
  despite count-only 5; no_catalyze costs 7 with disrupt; no_grow still
  reaches 5 via catalyzed scaffolds; role_scaffold_only still reaches 5;
  explicit scale counterexamples `L6_n8_refutes_L_plus_1`,
  `L8_n9_refutes_L_plus_1_and_capacity`, and
  `L4_n5_refutes_n_ge_L_plus_2_capacity` refute the old formula and delimit
  the corrected `max(L,5)` law. Condensation: threshold1 lets a single raw
  seed the goal in 6 (prevention boundary removed); threshold3 on degree-2
  path is unreachable (threshold exceeds local capacity); no catalyst growth
  and no organize are unreachable. Preserved prior refocus evidence
  (`notes/autonomous_organization/claims.tsv` AA-06 and
  `experiments/autonomous_organization/autonomy_worlds.py:275-282`) records
  `direct_raw` roles forming without scaffold; not re-run here. These
  establish that scaffold/catalyst/growth/threshold necessity is
  rule-conditioned, not universal.
- **Fan-out — EXECUTED across two rule families/variants and shared Lean;
  STILL LIMITED.** Explored: generational scaffold/role vs resource
  condensation token/catalyst; four topologies (path/cycle/star/grid2x3);
  rule variants; representation relabeling; scale n=5..12 schedules; matched
  intact/prevented/removed budgets; single-site recovery; shared Lean
  first-writer/accumulation/structure-growth bounds; direct `cross_family.py`
  synthesis; and targeted prior-art review (Gravner–Griffeath 1998 threshold
  growth; Hordijk–Hein–Steel 2010 RAF closure; no novelty claim). Not yet
  covered in this stage's code: stochastic/continuous/infinite-state worlds,
  adaptive topologies, blinded discovery labs, and family-specific Lean rule
  formalization. The agenda's immediate deliverables are therefore finite
  exact evidence with explicit scope limits, not a completed general theory.
- **Physical/quantum/gravity lifts unclaimed — RESOLVED as unclaimed.** No
  relativity, physical curvature, quantum, gravity, agency or evolutionary-
  selection claim is made; finite deterministic local-event worlds only.
  Low-diameter star/grid topologies are not equated with spatial dimension.
  Any physical/quantum/gravity interface requires explicit additional axioms
  and remains unclaimed. Prior results and old files were not edited.
- **No single scalar / success criteria — RESOLVED in scope.** Static/noisy/
  isolated proxies are excluded by the cumulative growth + alternating chain
  + single-site repair profile; counts alone fail on star. Validation counts
  (BFS checks, 24/189 schedules, Lean rows) are scaffolding, not progress
  measures. Stored raw/results are consistent with direct builds and
  `visualize.py --check`/Lean pass; however, at this documentation snapshot
  `verifier.py` and `test_stage1_contract.py` still encode the pre-review
  18-check/`L+1` schema and fail, `run_all.py` lacks the test-expected
  `cross_family_study()`, and `manifest.json` is stale. The final gate worker
  must refresh these and regenerate the manifest; no checker PASS is claimed.
- **Reviewer P0/P1/P2 documentation fixes — APPLIED (gate refresh pending).**
  P0 scale formula corrected to `max(L,5)`/`n>=max(L,5)` with 24 checks,
  L4/L6/L8 schedules, explicit refutation counterexamples and exact n6
  L4=5/L6=6 checks. P1 direct `cross_family.build_study()` works without
  alias/KeyError, `first_role_removed_total` 4/6, `cross_family_module_note`
  removed, shared-principles wording qualification updated. P2 stale
  documentation and manifest claims corrected; final manifest regeneration
  and verifier/test refresh remain with the final gate worker.
