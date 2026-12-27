# Round 36 Workers

- `worker_harness.py` independently reconstructs counts, class pruning, convergence histograms and max decision count from `verifier.independent_reference`.
- `verifier.py` independently reconstructs decision spaces, width-1/2 pruning traces, fixed-point closure, minimal examples and 20 adversarial mutations; it does not import `decision_filter` for its verdict.
- Independent adversarial audits using `lunaroute/deepseek-4.1-flash:max`: initial report `notes/round26_round32_round33_round34_round35_round36_adversarial_worker.md` (P1 finalization + P2 notes), final post-fix report `notes/round26_round32_round33_round34_round35_round36_adversarial_worker_final.md` (OK with P2 notes: 15-branch manuscript count, replay-derived witness supports, trace domain/round count); all P2 items resolved.

- New concrete-semantic Lean proof and theorem count 10 audited in final2 report `notes/round26_round32_round33_round34_round35_round36_adversarial_worker_final2.md` (after final substantive commit).
