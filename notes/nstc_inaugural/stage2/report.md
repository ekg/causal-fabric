# Stage 2 Report

- **Exact baseline/domain:** stage-1 baseline reproduced (15 settings, 3018 classes, 2366 proper, 13,088 worlds); domain 167 observable + 10 silent controls = 177; required controls counts aab=2, aab_aba=2, abc_acb_bac=1.
- **Log-derived partial observers:** prefix_last 75 classes, adjacent_pairs 74, word_count 16 vs full_language 97; 0 same-language distinguishing pairs (obstruction).
- **Local predecessor observer:** class counts cap0=21, cap1=47, cap2=57; cap2 splits 24 full-language classes. `{aab}` chain/fork: cap0 and cap1 equal, cap2 distinct. Exact threshold cap=2 predecessor slots per target event in n<=3 domain (max indegree 2); lower bound cap<=1 witness; resource accounting identity/memory/communication/init/sync/observation explicit.
- **Silent controls:** all 10 silent controls observation-invariant under all observers while properties vary height 2..6, width 1..5, serial/tick/equigraded; separates admissible-world enlargement from observation coarsening.
- **Single-run inference:** possible worlds aab->6, aab_aba aab->6/aba->7, abc/acb/bac->7 each, silent ab->10; every single-run class property-ambiguous; distinct from full-language classes.
- **Lean:** Stage2Observers.lean compiles rc0 standard axioms; factorization obstruction + chain/fork language equality/cap1 equality/cap2 distinctness.
- **Verification:** independent verifier recomputes all above and rejects 22/22 mutations; stage2 checker PASS; manifest/roster/assumptions/manuscript updated; queued scaffold labs retired/not evidence.


## Closeout additions

- Executable asynchronous local mailbox protocol (`run_local_process_protocol`) with local ports, arrival counters, deterministic replacement, two legal firing schedule replays; all charge fields (identity, initialization, memory, type+port communication, causal-only sync=0, collector aggregation, observation output, total) recomputed by independent verifier.
- Complete equivalence partitions with 167 replayable member world records per observer and forced-true/forced-false/forced-other/ambiguous per-class counts/histograms are stored in `results.json` and verified.
- Independent full novelty/inherited-assumption audit persisted (265 lines); every queued stage-1/stage-2 scaffold and research lane explicitly closed or retired in `audit/stage2_closeout_decisions.md`; no unfinished stage-2 lane remains queued.
- Verifier rejects 22/22 mutations; final independent re-review `audit/adversarial_review_final2.md` covers this final substantive tree.

Final post-closeout independent review (`audit/adversarial_review_final2.md`) verdict APPROVE on substantive tree at 9077cca; no P1 remaining. P2 report-only notes: verifier checks chain/fork replay protocol metadata plus independent covers-based output rather than byte-comparing every replay log entry; two legal firing schedules are exercised (deterministic replacement argument covers all schedules); runtime checker/pytest/Lean commands were run by supervisor after review.
