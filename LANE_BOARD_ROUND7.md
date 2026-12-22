# Lane board — Round 7

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 clock-free theory | worker | `experiments/round7_clockfree_theory/`, `tests/test_round7_clockfree_theory.py` | definitions + recovery/cost theorem |
| 2 interface/clock experiments | worker | `experiments/round7_clockfree_models/`, `tests/test_round7_clockfree_models.py` | exact finite witnesses + composition/feedback |
| 3 Lean clock-free | worker | `proofs/lean/Round7.lean`, `proofs/lean/round7/`, `tests/test_round7_lean.py` | narrow formal core |
| 4 compressed prediction theory | worker | `experiments/round7_compressed_theory/`, `tests/test_round7_compressed_theory.py` | model + classification theorems |
| 5 affine/additive SLP algorithms | worker | `experiments/round7_slp_algorithms/`, `tests/test_round7_slp_algorithms.py` | poly(g,logN,logT) algorithms + validation |
| 6 nonlinear ECA screening | worker | `experiments/round7_nonlinear_screen/`, `tests/test_round7_nonlinear_screen.py` | structural classes/candidates |
| 7 hardness reductions | worker | `experiments/round7_hardness/`, `tests/test_round7_hardness.py` | explicit reduction/conditional lower bound |
| 8 source/novelty audit | researcher | `sources/round7_*` | closest prior work ledger |
| 9 adversarial replication | worker | `experiments/round7_adversarial/`, `tests/test_round7_adversarial.py` | independent audit of all claims |
| 10 goal protocol + benchmark | worker | `experiments/round7_goal_bench/`, `mission_queue.json`, `tests/test_round7_goal_bench.py` | explicit goal protocol + query benchmark |

No two mutation lanes share a worktree. Parent owns integration and final report.
