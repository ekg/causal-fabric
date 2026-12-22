# Lane board — Round 6

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 time-invariant vs layered | worker | `experiments/round6_invariant/`, `tests/test_round6_invariant.py` | separation/bounds |
| 2 partial/feedback lower bounds | worker | `experiments/round6_feedback_bounds/`, `tests/test_round6_feedback_bounds.py` | exact equality/failure characterization |
| 3 compact predictors | worker | `experiments/round6_predictors/`, `tests/test_round6_predictors.py` | cheap exact predictor or query lower bound |
| 4 port-partition theorem | worker | `experiments/round6_partitions/`, `tests/test_round6_partitions.py` | general k theorem/hardness |
| 5 linear CA compression theorem | worker | `experiments/round6_linear_grammar/`, `tests/test_round6_linear_grammar.py` | proved compression/query family |
| 6 compressed query lower bounds | worker | `experiments/round6_query_bounds/`, `tests/test_round6_query_bounds.py` | exact tradeoff/hardness |
| 7 library complexity | worker | `experiments/round6_library_hardness/`, `tests/test_round6_library_hardness.py` | NP-hardness/reduction + small checks |
| 8 approximate cascade theory | worker | `experiments/round6_approx_cascade/`, `tests/test_round6_approx_cascade.py` | characterization/tight witness |
| 9 causal vs generative states | worker | `experiments/round6_causal_generator/`, `tests/test_round6_causal_generator.py` | unbounded separation/characterization |
| 10 adversarial synthesis | worker | `experiments/round6_adversarial/`, `tests/test_round6_adversarial.py` | independent audit of all Round-6 claims |

No two mutation lanes share a worktree. Parent owns integration and final report.
