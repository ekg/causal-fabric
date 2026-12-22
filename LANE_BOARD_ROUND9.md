# Lane board — Round 9 (emergent computational structure / CRG)

Coordinator/integration owner: parent session. Model/thinking for workers: `lunaroute/deepseek-4.1-flash-1214:max`. Max 20 concurrent agents.

| Lane | Agent | Owned files/tests | Contract / next gate |
|---|---|---|---|
| W1 `renorm-model` | worker | `experiments/round9_renorm_model/`, `tests/test_round9_renorm_model.py` | Exact spacetime-region boundary-transducer, behavioral quotient, cost tuple, composition/coarse-graining/frame definitions; hypotheses table; exact small checks; no prior proof claim |
| W2 `renorm-compose` | worker | `experiments/round9_renorm_compose/`, `tests/test_round9_renorm_compose.py` | Minimal quotient uniqueness, composition/feedback/cascade algebra, submultiplicativity/exact witnesses, clock/interface cost accounting |
| W3 `renorm-additive` | worker | `experiments/round9_renorm_additive/`, `tests/test_round9_renorm_additive.py` | Linear/additive CA boundary operator/linear quotient scaling across block sizes; exact formulas/theorem or counterexamples for H1–H5 regimes |
| W4 `renorm-nonlinear` | worker | `experiments/round9_renorm_nonlinear/`, `tests/test_round9_renorm_nonlinear.py` | Nonlinear ECA block minimization/coarse-graining exact bounded scans, regime witnesses, explicit conjectures and negatives |
| W5 `renorm-frame` | worker | `experiments/round9_renorm_frame/`, `tests/test_round9_renorm_frame.py` | Galilean/time-block/spatial-block frame transformations; covariance/non-invariance theorem/counterexample; effective geometry/scale experiments |
| W6 `object-theory` | worker | `experiments/round9_object_theory/`, `tests/test_round9_object_theory.py` | Definition of moving/persistent computational object, minimal-economy criterion, sensors/actuators/memory/environment extraction, natural boundary criterion, identifiability limits |
| W7 `object-rule110` | worker | `experiments/round9_object_rule110/`, `tests/test_round9_object_rule110.py` | Constructive glider/object discovery on Rule 110 from microscopic dynamics; exact moving-region certificate, minimal transducer, sensor/actuator/memory analysis, alternative candidates |
| W8 `object-rule184` | worker | `experiments/round9_object_rule184/`, `tests/test_round9_object_rule184.py` | Same for Rule 184 traffic particles or another exactly tractable ECA; independent object/boundary witness and comparison |
| W9 `source-audit` | researcher | `sources/round9_*` | Primary-source novelty audit: CA renormalization/coarse-graining, computational RG, glider/particle/agent detection, causal emergence/states, minimal transducers; exact citations/URLs/theorems |
| W10 `lean-renorm` | worker | `proofs/lean/Round9.lean`, `proofs/lean/round9/`, `tests/test_round9_lean.py` | Mathlib-free Lean core: behavioral quotient/minimal realization or composition/frame cost lemmas; no `sorryAx`; do not edit `lakefile.toml` |
| W11 `renorm-bench` | worker | `experiments/round9_bench/`, `tests/test_round9_bench.py` | Exact finite benchmark across ECA rules/block sizes/partitions; cost-vector tables; held-out checks and failure cases |
| W12 `renorm-spec-adv` | worker | `experiments/round9_spec_adv/`, `tests/test_round9_spec_adv.py` | Adversarial audit of definitions/cost conventions and finite results; alternative interpretations/encodings; minimal counterexamples |

Wave 2 (after wave-1 merge or in parallel where independent): CRG theorem/scaling push, object adversarial replication, natural boundaries/effective geometry, source cross-check, certificate registry/evaluator, integration/report/paper. No two mutation lanes share a worktree. Parent owns integration and final report.
