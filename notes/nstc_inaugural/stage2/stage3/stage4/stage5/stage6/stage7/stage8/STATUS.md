# Stage 8 Status

Status: complete candidate; independent review pending; core/verifier/Lean/docs/checker/tests prepared.
- Baseline c54fd39; nested Stage-8 lane; root/Stage1-7 preserved.
- 64 graphs × 10 executions × 4^m = 4,949,248 cases; zero mismatches; all-certified/source-condition 291,768; some 800,490; per-obs cert 515,472 each.
- Stage7 reproduction matches 77,332 totals; witnesses stored; Lean graph/fairness/SCC/composition rc0 standard axioms; verifier rejects 25/25 mutations.

Auditor-rejection rework: populated discoveries note Findings/Surprises/Open questions, added report Findings/Surprises/Open questions, added direct Lean `fair_run_reachable_union_certification_characterization` tying eventual certification directly to reachable-union evidence; manifest/checker refreshed and rerun PASS.
