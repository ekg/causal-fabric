# Lane board — Round 5

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 amortized theory | worker | `experiments/round5_amortized_theory/`, `tests/test_round5_amortized_theory.py` | model + thresholds/bounds |
| 2 shared-program CA benchmark | worker | `experiments/round5_shared_program/`, `tests/test_round5_shared_program.py` | compiled programs vs per-instance tables; thresholds |
| 3 boundary-process theory | worker | `experiments/round5_boundary_theory/`, `tests/test_round5_boundary_theory.py` | trace language monotonicity/upper bounds |
| 4 correlated CA environments | worker | `experiments/round5_boundary_ca/`, `tests/test_round5_boundary_ca.py` | same alphabet/different process witnesses |
| 5 hierarchy theory | worker | `experiments/round5_hierarchy_theory/`, `tests/test_round5_hierarchy_theory.py` | SLP/DAG/recursive transducer theory |
| 6 grammar-compressed benchmark | worker | `experiments/round5_hierarchy_bench/`, `tests/test_round5_hierarchy_bench.py` | exact small compression/query benchmark |
| 7 Lean formalization | worker | `proofs/lean/Round5.lean`, `proofs/lean/round5/`, `tests/test_round5_lean.py` | narrow Lean certificates |
| 8 adversarial replication | worker | `experiments/round5_adversarial/`, `tests/test_round5_adversarial.py` | independent attacks/verification |
| 9 source/novelty audit | researcher | `sources/round5_*` | closest-work ledger |
| 10 operational economics | worker | `experiments/round5_use/`, `tests/test_round5_use.py` | held-out multi-copy exact accounting |

No two mutation lanes share a worktree. Parent owns integration and final report.
