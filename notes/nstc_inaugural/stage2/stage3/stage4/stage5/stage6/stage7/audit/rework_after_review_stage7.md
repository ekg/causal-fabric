# Stage-7 Rework After Adversarial Review

Reviewer `adversarial_review_stage7.md` returned BLOCK with two P1s and one P2; historical review preserved.

1. **P1 all-reports prerequisite in Lean:** `fair_forwarding_both_certify_iff` now states `(allReports ∧ S0 ...) ↔ (allReports ∧ maxima⊆U)` using `S0_with_reports_characterization`; `fair_forwarding_eventually_both_certify_and_agree` takes `allReports` and premise `hrep : allReports` and concludes `allReports ∧ S0 ... ∧ exact/capped agreement`. Recompiled rc0 standard axioms.
2. **P1 verifier input/witness reconstruction:** verifier now reconstructs expected record/closure messages from validated events/roster and compares `messages` and `message_count`; validates witness exact/capped outputs, A/B/U message sets, reference fields, globally-missing missing_messages, and each witness category premise (complementary, no_forward_progress, certify_forward_after, different_prefix, globally_missing_essential).
3. **P2 tamper coverage:** added mutations record_past, closure_payload, message_count_mismatch, witness_exact; mutation suite extended 24 -> 28; checker/tests/claims/docs counts updated. Rework note persisted; final checker/tests/Lean to be rerun.

4. **Final review P2s:** Lean composite docstring and NSTC7-03 explicitly include allReports premise/hrep; verifier mutation suite requires record_past/closure_payload rejections to report messages_reconstructed (mutation isolation); final review `adversarial_review_stage7_final.md` APPROVE with no remaining P0/P1.
