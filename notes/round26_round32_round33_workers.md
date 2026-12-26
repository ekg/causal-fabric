# Round 33 Worker/Harness Coverage

- Committed `worker_harness.py` independently reproduces: counterexample loss 1 at q=5; bipartite exhaustive 592 relations ok; k3 exhaustive 256 relations ok; parity k=2..6 loss rows ok; invariant checks ok; replicated/diagonal memory ok.
- Standalone independent verifier `check_round26_round33_projection.py` recomputes certificate fields and runs 12 corruption categories; all rejected.
- No uncommitted narrative counts are used as claim evidence.
