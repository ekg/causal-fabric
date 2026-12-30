# Stage-1 independent audit rework resolution

Independent reviewer artifact: `notes/necessary_fabric/stage1/audit/independent_review.md`.
Baseline commit reviewed: `b99d1800`; Stage-1 tree was untracked.

Resolved before completion:

- **P1 Lean subset/scope:** `NecessaryFabricStage1.lean` now has subset-`S`
  behavioral theorem `recovery_preserves_distinct_damaged_states`, exact-state
  witness counterpart `state_repair_preserves_distinct_damaged_states`, and
  observation-trace `output` semantics; all three declarations have no axioms.
  Docs now state the Python finite witness is an exact-state check over the
  declared two-state set, not a literal instantiation of behavioral `Restores`
  over all possible local events.
- **P1 Lane D world size:** ring/star fabrics now allocate `n+1 = 9` local sites
  (8 signal sites + 1 persistent flag); descriptions include `shortcut_initial`;
  raw records `signal_sites` and `world_n_sites`; docs say 8-signal-site/nine-site
  fabrics.
- **P1 NF1-07 wording:** claim changed to unseen sizes within the same training
  families (no unseen-family claim).
- **P1 lab leakage:** public query descriptions are generic `query world N`;
  verifier and tests reject family/class words or label fields semantically.
- **P2 role separation:** observer moved to separate stdlib-only
  `lab_observer.py`; role-separation flags computed from file/source audit;
  verifier independently audits imports and absence of hidden/private references;
  docs state procedural + source-audited separation, not an OS sandbox.
- **P2 theorem ledger:** `theorem_map.tsv` has 3 rows matching `#print axioms`
  (all none); Lean header updated.
- **P2 enumeration/key names:** docstring corrected (4 maps, 64 combinations);
  raw keys now `pulse_cost_direct/relay` (1/2) plus explicit
  `min_enabled_action_cost_direct/relay` (1/1).
- **P2 verifier coverage:** added independent Lane A cost/witness checks, Lane C
  family-distance matrix recomputation and semantic leak/role audits, Lane D
  site-size/persistent-restore checks; tamper probes now 45 across 8 categories.
- **P2 descriptions/literature/records:** bidirectional grid/ring labels fixed;
  `evidence_record.md` refreshed for visualizations/3 theorem rows/45 probes;
  source-review neighboring-literature pointer fixed; Lane A note aligned with
  stored witness (`new_roles [1]`).
- **P2 reproducibility:** raw lab observer return paths are filenames only, no
  machine-specific absolute paths.
