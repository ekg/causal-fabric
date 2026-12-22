# Lane board — Round 5B (second 10-agent wave)

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 compact predictors | worker | `experiments/r5b_predictors/`, `tests/test_r5b_predictors.py` | exact prediction or counterexamples |
| 2 port-partition optimization | worker | `experiments/r5b_partition/`, `tests/test_r5b_partition.py` | exhaustive partition/bundling analysis |
| 3 approximate minimization | worker | `experiments/r5b_approx/`, `tests/test_r5b_approx.py` | exact error-cost tradeoff witnesses |
| 4 unknown/adaptive environments | worker | `experiments/r5b_unknown_env/`, `tests/test_r5b_unknown_env.py` | robust/adaptive policies or impossibility |
| 5 lower-bound hierarchy | worker | `experiments/r5b_lower_bounds/`, `tests/test_r5b_lower_bounds.py` | exact inclusions/separations |
| 6 causal/stochastic bridge | worker | `experiments/r5b_causal_stochastic/`, `tests/test_r5b_causal_stochastic.py` | entropy vs state-count theorems/counterexamples |
| 7 heterogeneous library economics | worker | `experiments/r5b_library/`, `tests/test_r5b_library.py` | exact caching/compilation thresholds |
| 8 automatic grammar inference | worker | `experiments/r5b_grammar_infer/`, `tests/test_r5b_grammar_infer.py` | exact DAG/SLP compression + query benchmark |
| 9 incompressibility/hardness | worker | `experiments/r5b_incompressibility/`, `tests/test_r5b_incompressibility.py` | lower bounds/phase scans |
| 10 source/novelty audit | researcher | `sources/round5b_*` | closest-work ledger |

No two mutation lanes share a worktree. Parent owns integration and final report.
