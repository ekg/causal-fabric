# Lane C team 1 — self-maintaining causal fabric

Orientation: `DIRECTION.md`; full record in lane `ORIENTATION.md`.

World: finite symmetric local events on n nodes plus supplied potential pair registers P (K4/C4/P4/2K2), binary node activity, edge lifetime 0..L (L=2). grow (exactly one endpoint active -> lifetime 1 boundary), conduct (both directions; active source + active pathway -> target active), renew (both endpoints active -> lifetime L), decay_node/decay_edge. One-site writes; no privileged node/index. K4 is S4-equivariant (24 permutations, 9,517,824 checks, 0 mismatches); all four single-seed starts isomorphic (min 2 events); all-inactive dead.

Generated connectivity E(s) starts empty and differs from supplied P. For identical damaged state (active {0,1}, no edges), constructive repair: K4 3, C4 5, P4/2K2 unrecoverable. Allowing decay as repair collapses all to 3 by shrinking the active set (sensitivity, not maintenance).

Closed/regenerative: full-lifetime ring S_cycle has 8/8 single active-site decays restored exactly in 1 event (conduct/renew); tree 7/7. Bursts k<=3 recoverable; all-node decay k=4 (1/70) and k=8 unrecoverable. Failed closure: P4 bridge edge after 2 decays unrecoverable; C4 edge loss retains connected closed collective but no cycle_core.

Matched controls: retain-vs-remove 2-cost succeeds/fails at budget 2; maintain-vs-decay 3-cost succeeds/fails at budget 3; no_renew L2 matches base L1; no_decay has 0 damage cases (static persistence). Uniform n=3: goal hit 1/6 by H=2, extinction 1/3 after one event (finite-horizon only).

Artifacts: `experiments/spontaneous_organization/lanes/c_self_maintenance/` (code, data, tests, literature, SVG). Adaptive model read-only: its i<j orientation, node-0 dependence and absent decay remain its scope boundaries, removed here not refuted. No unbounded/fair-schedule/physical claim.
