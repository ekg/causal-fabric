# Stage-1 Rework After Independent Reviewer BLOCK

Reviewer findings and resolutions:
1. **P1 blinded `case_id` leakage:** public records now carry only opaque IDs `case_00`..`case_15`; name→geometry map is in hidden ground truth only; verifier requires top-level record schema exactly `{case_id, public}`, checks opaque ID regex, and adds tamper `blinded_case_id_leak` (suite now 15/15); data regenerated; docs/claims/ASSUMPTIONS/H memo updated to state schema accurately.
2. **P1 GEOM1-10 pushed-commit wording:** all verification rerun on final files; first commit contains rework; claim finalized at pushed commit on `origin/main` (clean tree).
3. **P2 Lean scope:** claims/theorem_map/manuscript/ASSUMPTIONS now state Lean formalizes the LocalFlood flooding propagation skeleton (`localFlood_iff_reach`, `or_certificate_forces_reach`) and concrete path3 theorems; the extension from flooding skeleton to arbitrary local protocols is explicitly a prose locality/sensitivity argument, not claimed as a separate Lean theorem.
4. **P2 mixed bool/int trace:** `core.local_observer_trace` initializes and returns booleans throughout (`final_state` all bool); data regenerated; verifier/local trace checks pass.

Final verification: `check_stage1.py --json` PASS (`errors: []`), `pytest test_stage1_contract.py` 3 passed, verifier PASS and tamper 15/15 rejected, Lean rc0 standard axioms only.

Final reviewer verdict: APPROVE (no remaining P0/P1; final review artifact `audit/adversarial_review_final.md`).
