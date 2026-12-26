# Round 30 Status

- Baseline: clean approved Round-29 commit
  `71970a56bcbf562932b95a81a8696ef1a38ad443`.
- Lane status: complete and committed; post-audit documentation refresh applied.
  Final independent audits verified Lean, reproducibility, sources/claims,
  verifier/checker, and correctness; final audit record is stored in
  `notes/round26_round30_final_audit_worker.md`.
- Exact lane: `python3 -m experiments.round26_round30.run_all` ->
  `data/results.json`, **7/7 checks passed** (includes exact bounded
  duplicate-support scope check).
- Verifier: reconstructs from original spec, validates well-formedness/stutter/
  arity/owner, verifies cover certificate all fields and frontier completeness;
  rejects 18 tampered certificate categories.
- Lean: `proofs/lean_mathlib/round26_metadata/Round30/CausalJointCover.lean`,
  31 theorem/lemma declarations, direct compile rc=0, standard axioms only.
- Claims: `R30JNT-01..11`, root historical `claims.tsv` untouched.
- Quick gate: `REPRO_JOBS=16 bash tools/reproduce.sh --quick` exit 0,
  `4808 passed across 430 files`, Lake builds 105/41 jobs,
  `theorem_count=180 overall=PASS`, manifests verified; log at
  `notes/round26_round30_quick_gate.txt`.
- Duplicate-support determination: Theorem 4 proves duplicate states in any
  chosen component can be eliminated without changing other budgets via
  canonical view-set replacement; same-budget congruent quotient also proved.
  Finite duplicate search remains as exact supporting evidence.
