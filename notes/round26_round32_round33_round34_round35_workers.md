# Round 35 Workers

- `worker_harness.py` independently reconstructs enumeration, layout outcomes, separation counts, first-completion and complete lossless regression, and Round-34 binding validation.
- Independent verifier `verifier.py` reconstructs family/layout/budget/separation data and runs 17 certificate mutations; separate `round34_bindings.py` validates preserved Round-34 keys/profiles with 10 mutations.
- Independent adversarial audit using `lunaroute/deepseek-4.1-flash:max` persisted in `notes/round26_round32_round33_round34_round35_adversarial_worker.md` after final substantive implementation; see audit note for findings and resolution.

- Final post-fix adversarial audit persisted at `notes/round26_round32_round33_round34_round35_adversarial_worker_final.md`; prior audit findings and resolution above preserved.
