# Stage 4 Status

Status: complete candidate; independent review persisted with P1/P2 rework applied; checker/tests/Lean pass.
- Baseline b5d2fb4; additive nested Stage-4 lane; root claims/Stage1-3 preserved.
- Deadline slice: 8 executions, 29 schedules; uncapped condition equivalence true; capped masked witness count 1; wait complete true.
- Encoding: 19 executions, VC exact/repair correct all, VC cheaper 4, explicit cheaper 14, tie 1, delta formula all match.
- Lean: general repair/schedule invariance/partial-delivery/cost tradeoff rc0 standard axioms.
- Verification: verifier rejects 22/22 mutations; stage4 pytest; checker includes stage1/2/3 checkers.

Reviewer P1/P2 rework: analytic chain e_max=m+1/vc=2ceil_log2(m+2) fixed in core/verifier/docs; capped-vs-uncapped deadline condition qualified and fork_m3 masked witness added; dead encoding_costs placeholder removed; audit artifacts persisted; see `audit/rework_after_review_stage4.md`.

Final re-review `audit/adversarial_review_stage4_final3.md`: residual one-line formula OK/APPROVE; all P1/P2 items from prior reviews resolved; checker/tests/Lean pass and manifest refreshed.
