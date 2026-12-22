# Lane board — Round 4

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 response-equality collapse | worker | `experiments/context4_collapse/`, `tests/test_context4_collapse.py` | exact theorem + failure conditions |
| 2 partial-observation cover | worker | `experiments/context4_partial/`, `tests/test_context4_partial.py` | minimum cover/replacement witnesses + hardness scope |
| 3 CA partial-observation witness | worker | `experiments/context4_ca_partial/`, `tests/test_context4_ca_partial.py` | genuine CA/context witness where quotient not optimal |
| 4 h>=2 scan + non-frame CA rectangles | worker | `experiments/context4_scan/`, `tests/test_context4_scan.py` | response-matched scan + GL/SLOCC search |
| 5 constrained tensor context | worker | `experiments/context4_tensor/`, `tests/test_context4_tensor.py` | local/CP/sparse contextual rank counterexamples |
| 6 composition/feedback invariance | worker | `experiments/context4_composition/`, `tests/test_context4_composition.py` | preservation theorem + obstruction witnesses |
| 7 Lean collapse/partial cover | worker | `proofs/lean/Context4.lean`, `proofs/lean/context4/`, `tests/test_context4_lean.py` | narrow Lean theorems build |
| 8 adversarial replication | worker | `experiments/context4_adversarial/`, `tests/test_context4_adversarial.py` | independent audit of all survivors |
| 9 source novelty follow-up | researcher | `sources/round4_*` | targeted closest-work ledger |
| 10 operational h>=2 benchmark | worker | `experiments/context4_use/`, `tests/test_context4_use.py` | held-out benchmark vs response behavior/full state |

No two mutation lanes share a worktree. Parent owns integration and final report.
