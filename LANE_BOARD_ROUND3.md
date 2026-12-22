# Lane board — Round 3

Coordinator/integration owner: parent session. Model/thinking for all lanes: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| 1 contextual theory | worker | `experiments/contextual_theory/`, `tests/test_contextual_theory.py` | definitions + minimal-quotient/monotonicity proofs + fixture |
| 2 contextual CA | worker | `experiments/contextual_ca/`, `tests/test_contextual_ca.py` | environment-family atlas + closed/open + held-out rules |
| 3 tensor/linear context | worker | `experiments/contextual_tensor/`, `tests/test_contextual_tensor.py` | contextual rank theorem + CA-rectangle gluing witness |
| 4 observation/control | worker | `experiments/contextual_control/`, `tests/test_contextual_control.py` | environment-dependent sensing/control exact small cases |
| 5 composition/feedback | worker | `experiments/contextual_composition/`, `tests/test_contextual_composition.py` | composition inequalities + ordering reversal witness |
| 6 source/novelty audit | researcher | `sources/round3_*` | exact source ledger + closest prior work |
| 7 adversarial replication | worker | `experiments/contextual_adversarial/`, `tests/test_contextual_adversarial.py` | independent witnesses + trivialization attacks |
| 8 Lean formalization | worker | `proofs/lean/Contextual.lean`, `proofs/lean/contextual/`, `tests/test_contextual_lean.py` | core theorems build in Lean 4.37.1 |
| 9 cross-model bridge | worker | `experiments/contextual_bridge/`, `tests/test_contextual_bridge.py` | exact linear/state/tensor correspondence + counterexamples |
| 10 operational benchmark | worker | `experiments/contextual_use/`, `tests/test_contextual_use.py` | held-out benchmark vs strong baselines |

No two mutation lanes share a worktree. Main remains integration owner.
