# Stage 2 Status — Necessary Fabric

Complete for declared Stage-2 finite scope; proceeding from approved Stage 1.
Orientation: `orientation.md`; dispositions: `dispositions.md`; evidence:
`evidence_record.md`.

- **Claims (`claims.tsv`):** 6 rows — 4 theorem (NB2-01, NB2-02, NB2-03,
  NB2-05), 1 counterexample (NB2-04), 1 open (NB2-06).
- **Policy classes:** exact table `common_repair` all true; `noncollapsing`
  common false/state-feedback true/full true/site0 true/coarse false/hidden
  true; `collapsing` deterministic all false/hidden true. Lean Stage-2 theorems
  `state_feedback_policy_retains_distinction`,
  `observer_policy_retains_distinction` (no axioms).
- **Scaling:** ring source delta 12 at n=8, 992 at n=64; star hub delta 0,
  leaf delta 1, diameter 2; formulas independently BFS-verified for n<=10.
- **Interface ladder:** restricted equivalent relation24; full non-equivalent
  witness `["short_forward"]` relation4; flag reading witness `[]` relation1;
  min actions 0/1/none.
- **Verification:** `verifier.py` PASS 30 tamper probes/6 categories;
  `check_stage2.py --json` PASS root/tmp; pytest 4 passed; Stage-2 Lean rc0/no
  axioms; Stage-1 checker PASS; 3 accessible SVGs matching raw; Stage-1 frozen
  stage files and prior artifacts preserved.
- **Scope:** finite exact local-event policy/scaling/access results; no
  infinite-state/unbounded-history theory without extra assumptions, no
  physical/quantum/gravity lift claim.
