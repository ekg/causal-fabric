# Round 30 Status

- Baseline: clean approved Round-29 commit
  `71970a56bcbf562932b95a81a8696ef1a38ad443`.
- Lane status: theory/implementation/verifier/Lean/docs/claims updated after
  independent audit findings; pending final manifest/hash refresh, quick gate,
  independent final re-audit and clean commit/push.
- Exact lane: `python3 -m experiments.round26_round30.run_all` ->
  `data/results.json`, **7/7 checks passed** (includes exact bounded
  duplicate-support scope check).
- Verifier: reconstructs from original spec, validates well-formedness/stutter/
  arity/owner, verifies cover certificate all fields and frontier completeness;
  rejects 17 tampered certificate categories.
- Lean: `proofs/lean_mathlib/round26_metadata/Round30/CausalJointCover.lean`,
  31 theorem/lemma declarations, direct compile rc=0, standard axioms only.
- Claims: `R30JNT-01..11`, root historical `claims.tsv` untouched.
- Open scoped item: universal duplicate-support elimination remains explicitly
  open/conjectural beyond proved congruent case and finite domains; see
  `notes/round26_round30_adversarial.md` and
  `notes/round26_round30_duplicate_worker.md`.
- Next gates: regenerate manifest, run Round-30 checker, preserved Round-26/29
  checkers, pytest, `REPRO_JOBS=16 bash tools/reproduce.sh --quick` with log,
  independent final audit, clean push (`HEAD == origin/main`).
