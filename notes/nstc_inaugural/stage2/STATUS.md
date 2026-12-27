# Stage 2 Status

Status: complete; final independent adversarial audit persisted, checker/tests/Lean pass, committed/pushed.

- Baseline: ebb935f; stage2 additive under `experiments/nstc_inaugural/stage2/`, `notes/nstc_inaugural/stage2/`, `proofs/lean_mathlib/NecessarySpacetime/Stage2Observers.lean`; stage1 exact lab/Lean preserved; root claims unchanged; living manuscript/roster updated explicitly (stage1 manifest hashes refreshed only for those living docs).
- Exact stage2 lab: baseline stage1 reproduced (15 settings/3018 classes/2366 proper/13088 worlds); domain 167 observable +10 silent=177; required controls counts aab=2,aab_aba=2,abc_acb_bac=1; partial log observers 75/74/16 vs full 97 with 0 split pairs; local cap0/1/2 classes 21/47/57 with 24 full-language classes split; {aab} chain/fork cap0/cap1 equal/cap2 distinct; silent controls observation-invariant while height/width/tick/serial/equigraded vary (ranked constant true); single-run counts 6,6/7,7/7/7,10 all property-ambiguous; threshold cap=2 predecessor slots per target event in n<=3 domain.
- Lean Stage2Observers.lean compiles rc=0 standard axioms only; independent verifier rejects 22/22 adversary mutations; stage2 checker PASS; stage2 pytest 2 passed; exact lab stage1 preserved.
- Audits: final independent review `audit/adversarial_review_final.md` and initial review `audit/adversarial_review.md`; all P0/P1/P2 blocking findings resolved; P2 report-only notes acknowledged. Scaffold triage decisions recorded in `audit/scaffold_lane_triage.md`; novelty/inherited assumptions in `audit/novelty_inherited_assumptions.md`.

Final post-closeout independent adversarial re-review at committed HEAD 9077cca: `audit/adversarial_review_final2.md` verdict APPROVE; all prior P0/P1 fixed; remaining P2s are report-only (replay log field-level comparison not byte-compared; two of legal schedules exercised; static reviewer left runtime commands to supervisor, now executed PASS).
