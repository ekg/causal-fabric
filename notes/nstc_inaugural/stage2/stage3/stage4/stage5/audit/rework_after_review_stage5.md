# Stage-5 Rework After Adversarial Review

Reviewer `adversarial_review_stage5.md` returned BLOCK with P1/P2; historical review preserved.

1. **P1 known-roster indistinguishability fixed:** record-only witness A changed from `fork_two_complete` (K=2 roster) to `fork_two_with_empty_third` (K=3 roster P0,P1,P2 with P2 empty), matching B `fork_two_extend_p2` (same K=3 roster; delayed P2#1 past [P0#1,P1#1]). Same known roster at initialization and same delivered record prefix P0#1,P1#1; A ref max {P0#1,P1#1}/capped2 vs B ref max {P2#1}/capped1. Results/fields include A_roster/B_roster/same_known_roster=true; record_only_state_equal includes roster equality. Claims/manuscript/report/status updated.
2. **P2 verifier independent prefix reconstruction fixed:** verifier independently rebuilds record-only A/B prefix state from raw record messages, checks roster equality and states, checks record-only theorem fields; for masking, independently simulates raw `prefix_messages`, computes stop condition/exact/capped recovered set and compares all fields. Mutation checks remain 24/24.
3. **Docs/audit:** reviewer report persisted; rework note added; manifest/checker/claims refreshed; Stage-4 erratum 8/29 schedules preserved.

4. **Final approval:** `adversarial_review_stage5_final.md` verdict APPROVE no remaining P1; report-only P2 test assertion added (`same_known_roster`/roster equality), manifest/checker/tests refreshed.
