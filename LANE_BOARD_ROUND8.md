# Lane board — Round 8 (frontier resolution)

Coordinator/integration owner: parent session. Model/thinking: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Owned files/contract | Next gate |
|---|---|---|---|
| A1 additive theory | worker | `experiments/round8_additive_theory/`, `tests/test_round8_additive_theory.py` | poly arbitrary-SLP algorithm or lower-bound theory |
| A2 additive algorithms | worker | `experiments/round8_additive_algos/`, `tests/test_round8_additive_algos.py` | exact SLP/automatic-kernel implementation/validation |
| A3 additive lower bounds | worker | `experiments/round8_additive_bounds/`, `tests/test_round8_additive_bounds.py` | explicit reductions/conditional hardness |
| A4 additive boundaries | worker | `experiments/round8_additive_boundary/`, `tests/test_round8_additive_boundary.py` | ring/open/non-dyadic encoding audit |
| A5 additive adversarial | worker | `experiments/round8_additive_adv/`, `tests/test_round8_additive_adv.py` | independent audit of A |
| B1 H1 ring theory | worker | `experiments/round8_rule110_h1/`, `tests/test_round8_rule110_h1.py` | prove/refute H1/H110-ring |
| B2 H1 construction | worker | `experiments/round8_rule110_gadgets/`, `tests/test_round8_rule110_gadgets.py` | explicit periodic-block/target checks |
| B3 nonlinear hardness | worker | `experiments/round8_nonlinear_hardness/`, `tests/test_round8_nonlinear_hardness.py` | alternative Rule30/block/q-ary reduction |
| B4 Rule110 adversarial | worker | `experiments/round8_rule110_adv/`, `tests/test_round8_rule110_adv.py` | independent audit of B |
| C1 partial/feedback theory | worker | `experiments/round8_partial_feedback/`, `tests/test_round8_partial_feedback.py` | exact contextual realization theorem |
| C2 partial/feedback models | worker | `experiments/round8_partial_models/`, `tests/test_round8_partial_models.py` | exact finite witnesses/solver |
| C3 Leaning partial/feedback | worker | `proofs/lean/Round8.lean`, `proofs/lean/round8/`, `tests/test_round8_lean.py` | narrow formal core |
| C4 partial/feedback adversarial | worker | `experiments/round8_partial_adv/`, `tests/test_round8_partial_adv.py` | independent audit of C |
| S1 source audit | researcher | `sources/round8_*` | exact closest-work audit for all three targets |
| X1 global adversarial | worker | `experiments/round8_global_adv/`, `tests/test_round8_global_adv.py` | challenge all three frontier claims |
| X2 goal/claims integration | worker | `experiments/round8_goal/`, `mission_queue_round8.json`, `tests/test_round8_goal.py` | goal evaluator + claim novelty gate |
| X3 complexity benchmark | worker | `experiments/round8_bench/`, `tests/test_round8_bench.py` | held-out algorithm/query benchmark vs baselines |
| X4 model bridge | worker | `experiments/round8_bridge/`, `tests/test_round8_bridge.py` | relate A/B/C models and reductions |
| X5 proof/certificate checker | worker | `experiments/round8_certcheck/`, `tests/test_round8_certcheck.py` | independent certificate verifier/registry |

No two mutation lanes share a worktree. Parent owns integration and final report.
