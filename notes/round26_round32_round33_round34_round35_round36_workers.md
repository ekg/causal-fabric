# Round 36 Workers

- `worker_harness.py` independently reconstructs counts, class pruning, convergence histograms and max decision count from `verifier.independent_reference`.
- `verifier.py` independently reconstructs decision spaces, width-1/2 pruning traces, fixed-point closure, minimal examples and 20 adversarial mutations; it does not import `decision_filter` for its verdict.
- Independent adversarial audit using `lunaroute/deepseek-4.1-flash:max` persisted at `notes/round26_round32_round33_round34_round35_round36_adversarial_worker.md` (and final post-fix report when applicable); see audit note.
