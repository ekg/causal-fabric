# Stage 3 Status

Status: complete; final independent adversarial review, mixed-model challenge/prior-art audits, and auditor-rejection rework persisted; checker/tests/Lean pass and commit/push clean.

- Baseline: approved ecc6ff6; nested additive stage3 under `experiments/nstc_inaugural/stage2/stage3/` and `notes/nstc_inaugural/stage2/stage3/`; root claims unchanged; stage1/2 artifacts preserved.
- Results: 19 executions, 1,653 schedules, max 6 visible events, repair matches reference all; chains/forks m=1..5, converging branches m=3..5, silent chains m=2..5, two silent-relay witnesses; anonymous token witness chain_m vs fork_m same language/trace stats1/2 for m=2..5 + all m analytic; provenance repair dedup/dominate/cap2.
- Verification: independent verifier recomputes from specs; 27/27 mutations rejected; stage3 tests/checker; Lean direct compile rc0 standard axioms; earlier checkers pass; manifests/hashes updated.

Final independent adversarial review persisted `audit/adversarial_review_stage3.md`: verdict APPROVE, no P1; P2 notes (verifier does not recompute some group/ancillary fields; Lean monitorTrace declared constant) addressed by narrowing claims NSTC3-06/07/08/10 wording and documenting scope; runtime checker/verifier/tests/Lean pass and commit/push clean.

Auditor-rejection rework complete: Lean derived causal closure/trace/protocol records + general maximal_eq_covers/repairMaxRel_eq_cap_covers theorem; verifier recomputes groups/ancillary fields and rejects 27/27 mutations; GLM-5.3 independent challenge and Ergo prior-art audit memos persisted; report/manuscript/roster/claims aligned; see `audit/rework_after_auditor_rejection.md`.
