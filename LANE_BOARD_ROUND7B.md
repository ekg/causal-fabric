# Lane board — Round 7B

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 async protocols | worker | `experiments/round7b_async/`, `tests/test_round7b_async.py` | clock-free event/handshake semantics |
| 2 observation/control interfaces | worker | `experiments/round7b_observe/`, `tests/test_round7b_observe.py` | event-based sensors/actuators |
| 3 clock information cost | worker | `experiments/round7b_clock_cost/`, `tests/test_round7b_clock_cost.py` | phase/clock bit bounds |
| 4 nonlinear algebra | worker | `experiments/round7b_nonlinear_algebra/`, `tests/test_round7b_nonlinear_algebra.py` | structural query theorem/witness |
| 5 SLP query lower bounds | worker | `experiments/round7b_slp_bounds/`, `tests/test_round7b_slp_bounds.py` | exact tradeoffs/lower bounds |
| 6 nonlinear candidate families | worker | `experiments/round7b_nonlinear_families/`, `tests/test_round7b_nonlinear_families.py` | algorithms/counterexamples |
| 7 SLP CA hardness | worker | `experiments/round7b_hardness/`, `tests/test_round7b_hardness.py` | explicit reductions |
| 8 Lean compressed/clock | worker | `proofs/lean/Round7B.lean`, `proofs/lean/round7b/`, `tests/test_round7b_lean.py` | narrow formal certificates |
| 9 nonlinear benchmark | worker | `experiments/round7b_bench/`, `tests/test_round7b_bench.py` | exact query benchmark |
| 10 automated goals | worker | `experiments/round7b_goals/`, `mission_queue_round7b.json`, `tests/test_round7b_goals.py` | goal extraction/evaluator |

No two mutation lanes share a worktree. Parent owns integration and final report.
