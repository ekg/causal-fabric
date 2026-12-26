# Round 32 Worker/Harness Coverage

- Committed deterministic harness `experiments/round26_round32/worker_harness.py` writes `data/worker_results.json`.
- Reproduced exhaustive R=2 factorization counts: 6012 quotient specs, 3052 marginal, 2760 GC-true = 2760 jointly feasible, 0 mismatches, 2760 factorization diagnostics with 0 violations.
- Deterministic independent-primitive spot check (seed 4242): 80 cases, 73 GC-true = 73 jointly feasible, 0 mismatches.
- Reproduced cutoff witness (`cutoff_spec_reproduced=true`) and k=3 witness (`k3_witness_reproduced=true`).
- Standalone `tools/check_round26_round32_counterexample.py` and `data/counterexample_certificate.json` reproduce and certify the external counterexample; worker harness remains scoped finite evidence.
