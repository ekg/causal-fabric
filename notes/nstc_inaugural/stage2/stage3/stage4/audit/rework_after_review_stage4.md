# Stage-4 Rework After Adversarial Review

Reviewer `adversarial_review_stage4.md` (DeepSeek, read-only) returned BLOCK with 2 P1/2 P2. This note records resolutions; historical review is preserved.

1. **P1-1 analytic chain formula fixed:** actual `chain_m` `e_max=m+1` (monitor has m+1 events, producer m), so VC bits = `2*ceil_log2(m+2)` vs past bitset `2m+1`. Corrected in `core.py` analytic table, `verifier.py` independent formula/field checks, `claims.tsv` NSTC4-03, `ASSUMPTIONS.md`, `report.md`, `STATUS.md`, and manuscript Stage-4 addendum; `data/results.json` regenerated and manifest refreshed.
2. **P1-2 capped-vs-uncapped deadline condition fixed:** deadline theorem is exact for **uncapped maximal-origin identity set** (`D` contains all covers); dominated missing tolerated; missing cover changes identity. For capped readout `min(2,|D∩C|+|F|)` (or `min(2,|origins\dominated|)`), missing cover can be cap-masked when >=3 covers remain >=2, and false maximal origins can overcount. Added `late_fork_m3_one_cover_missing` witness (3 covers, a2 late: at b uncapped identity misses a2 and condition false, capped output 2 == capped reference 2 masked). Deadline slice now 8 executions/29 schedules; uncapped identity condition equivalence true; capped equivalence true for cover_count<=2; all-including-masked false; masked witness count1. Claims/manuscript/ASSUMPTIONS/checker/tests updated; scope wording qualifies slice and capped masking.
3. **P2-1 audit artifact persistence:** reviewer report persisted at `audit/adversarial_review_stage4.md`; manifest/checker/claims/STATUS updated to include it and this rework note; final manifest hashes recomputed after all files.
4. **P2-2 dead helper return removed:** `encoding_costs` no longer returns the always-false placeholder `vc_repair_matches_reference`; `encoding_campaign` sets the actual boolean from reference comparison. Verifier mutation set extended to 22/22 (added `capped_masked_count`, `uncapped_identity`) and checker/tests updated.

Residual scope: general termination detection at b, arbitrary digest/compression lower bounds, and broad fault models remain explicitly open; Stage-3 findings/errata preserved.

5. **Residual one-line manuscript formula fixed:** Stage-4 addendum `chain_m` VC formula corrected to `2*ceil log2(m+2)` (e_max=m+1) per `adversarial_review_stage4_final2.md`; manifest hash refreshed and checker rerun PASS. Historical BLOCK reviews preserved; all listed items now fixed.

6. **Final re-review:** `adversarial_review_stage4_final3.md` verifies the residual one-line manuscript fix at 0adc61c and returns OK/APPROVE (read-only); no P1 remains.
