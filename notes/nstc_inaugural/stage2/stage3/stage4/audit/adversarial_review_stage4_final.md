## Review

**Verdict: BLOCK** (2 residual P1, 1 P2)

- **Correct:**
  - **P1-1 numeric fix is present in code/table/verifier:** `core.py:287-290` sets `em_chain=m+1`, `vc_c=Pc*_ceil_log2(em_chain+1)`, `em_fork=m+1`, `vc_f=Pf*_ceil_log2(em_fork+1)`; `verifier.py:226` independently checks `vc_c=2*_ceil_log2(m+2)` and `vc_f=(m+1)*_ceil_log2(m+2)`; `results.json` analytic table has m=2..8 with `e_max=m+1` (e.g. m=2: chain e_max 3/vc 4, fork P 3/vc 6; m=7: chain e_max 8/vc 8, fork P 8/vc 32).
  - **P1-2 witness and slice data are present:** `core.py:189` adds `late_fork_m3_one_cover_missing`; `results.json` deadline summary has `execution_count: 8`, `total_schedules_checked: 29`, `correctness_condition_equiv_all: true`, `uncapped_identity_condition_equiv_all: true`, `capped_equivalence_for_cover_count_le_2: true`, `capped_equivalence_all_including_masked: false`, `capped_masked_witness_count: 1`, `all_records_complete_at_wait: true`. Claims NSTC4-01/02, `ASSUMPTIONS.md:5`, and manuscript §1 are qualified.
  - **P2-2 dead placeholder removed:** `core.py:243-265` `encoding_costs` no longer returns `vc_repair_matches_reference`; `core.py:278` sets the real comparison in `encoding_campaign`.
  - **Mutation suite extended:** `verifier.py:257-258` adds `capped_masked_count` and `uncapped_identity`; total is 22 tests. Audit artifacts exist (`audit/adversarial_review_stage4.md`, `audit/rework_after_review_stage4.md`) and claims NSTC4-06 references them. Checker/tests pass is asserted in claims/manuscript but was not re-run in this read-only review.

- **Finding P1 (residual P1-2):** `core.py:323` and regenerated `results.json:4063,4072` still state the unqualified condition: repair is correct **iff** every visible cover is delivered / missing cover record undercounts. This is directly contradicted by the newly added masked witness (`8` executions, capped all-including-masked equivalence `false`, masked count `1`) and by manuscript §1/claims NSTC4-01. *Smallest fix:* update `core.py` model `correctness_condition` and `theoretical_results.deadline_partial_delivery` to distinguish uncapped maximal-origin identity from capped readout `min(2,...)` and cap-masking, then regenerate `results.json`.

- **Finding P1 (residual P1-1):** manuscript Stage-4 addendum `manuscript_necessary_spacetime.md:217` still says `chain_m` favors VC with `2*ceil log2(m+1)` vs `2m+1`; corrected formula is `2*ceil log2(m+2)`. `core.py:342` and `results.json:4073` (`theoretical_results.metadata_tradeoff`) likewise still say `chain_m (P=2, e_max=m)` when `e_max=m+1`. *Smallest fix:* change both to `e_max=m+1` / `2*ceil_log2(m+2)` and regenerate results/manifest hashes.

- **Finding P2:** stale counts remain in otherwise updated artifacts: `claims.tsv` NSTC4-02 scope says “declared 7-execution finite slice” despite 8 executions/29 schedules; NSTC4-07 caveat says “mutation count 20” despite 22/22; `ASSUMPTIONS.md:8` says “all 14 deadline schedules” instead of 29. *Smallest fix:* update those three fields to 8/22/29.

- **Merge verdict: BLOCK** — the numerical/table fixes and masked witness are in place, but the P1-1/P1-2 contradictions remain in core/results/manuscript addendum prose.