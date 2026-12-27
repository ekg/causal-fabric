APPROVE — Stage-4 residual one-line fix verified (read-only, HEAD 0adc61c claim not independently git-verified)
1. `manuscript_necessary_spacetime.md:217` now states `chain_m` favors VC (`2*ceil log2(m+2)` vs `2m+1`); wrong `2*ceil log2(m+1)` from final2 is gone.
2. Same line defines VC bits as `P*ceil(log2(e_max+1))`, consistent with `m+2 = (m+1)+1`; `e_max` itself is not restated in that sentence.
3. `experiments/nstc_inaugural/stage2/stage3/stage4/core.py:287` sets `em_chain=m+1`; `:288` computes `vc_c=2*_ceil_log2(m+2)`; `:290` computes `vc_f=(m+1)*_ceil_log2(m+2)`.
4. `core.py:342` (`theoretical_results.metadata_tradeoff`) states chain_m `P=2, e_max=m+1`, `vc_bits=2*ceil_log2(m+2)` vs `2m+1`; matches `:287-291`, claims, and manuscript.
5. `audit/rework_after_review_stage4.md` item 5 records the one-line fix, manifest hash refresh, and checker PASS; historical BLOCK reviews preserved.
6. `audit/adversarial_review_stage4_final2.md` had exactly one residual P1 (manuscript chain formula at line 217); that finding is resolved by current line 217.
7. No other residual P1 from final2: its item (b) was the sole finding, and code/data/claims were already verified correct there.
8. Caveat: I inspected only requested regions read-only; I did not re-run `check_stage4.py`/pytest/Lean, so manifest-hash and checker PASS are taken from the rework note.
9. Caveat: `watchdog_diff` cannot inspect committed ranges, so the fix is confirmed in the checkout files, not against commit 0adc61c's diff.
10. Merge verdict: OK (read-only verification; background checks remain as previously reported by final2).