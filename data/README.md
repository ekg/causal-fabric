# Data index

Generated datasets are kept next to their lane code and accompanied by SHA-256 manifests:

- `experiments/ring_atlas/data/` — `detailed_cases.jsonl.gz` (792 rows), `enumeration_256.jsonl.gz` (4608 rows), `linear_scaling.jsonl.gz` (392 rows), `matched_pairs.json`, `manifest.json`.
- `experiments/frames/results/` — frame calibration CSV/JSON, charged wiring comparison, observer-access profile, ring/open scans, certified gaps, `manifest.json`.
- `experiments/transducer/results.json` — exact open-transducer gluing, cut profiles, memory quotient, environment, and apex-message results.
- `experiments/observability/results.json` — linear/grouped sensors, active probing and control scans.
- `experiments/composition/data/results.json` and `summary_tables.md` — gluing witness, coarse-graining and approximation tables.
- `experiments/adversarial/results.json` and `round2_results.json` — independent replication and port-rebundling checks.
- `experiments/matroids/enumeration_summary.json`, `round2_results.json` — subspace/stabilizer enumerations and ordinary-time characterization.
- `experiments/contextual_ca/data/` — Round-3 CA context atlas JSON files + `manifest.json` (13 files).
- `experiments/contextual_tensor/data/` — linear contextual rank certificates and CA-rectangle search summary.
- `experiments/contextual_use/` — operational benchmark `results.json` + `manifest.json`.
- `experiments/contextual_theory/`, `contextual_control/`, `contextual_composition/`, `contextual_bridge/`, `contextual_adversarial/` — Round-3 exact witness/quotient/policy result JSONs.
- `experiments/context4_collapse/`, `context4_partial/`, `context4_ca_partial/`, `context4_scan/`, `context4_tensor/`, `context4_composition/`, `context4_adversarial/`, `context4_use/` — Round-4 collapse, closed-cover, CA partial, response-scan, constrained tensor, feedback invariance, adversarial, and benchmark results/manifests.
- `experiments/round5_*` and `experiments/r5b_*` — Round-5/5B shared-program economics, boundary processes, hierarchy/grammar compression, predictors, port partitions, approximation, unknown environments, lower bounds, causal/stochastic, library caching, grammar inference, and incompressibility data/manifests.
- `experiments/round6_*` — Round-6 time-invariant bounds, feedback/partial lower-bound splits, compact predictors, general partitions, additive-CA grammar, query bounds, library hardness, cascade errors, causal/generator separation, and adversarial audit.
- `experiments/round7_*` and `experiments/round7b_*` — Round-7/7B clock-free interface theory/models, async protocols, observation/control, clock cost, compressed CA theory/SLP algorithms/nonlinear screens/hardness, grammar/SLP bounds, nonlinear families, benchmarks, goal evaluator, and adversarial audit.
- `experiments/reference/fixture.json` — canonical calibration fixture.

Verify the two manifest-backed datasets with:

```bash
python3 tools/verify_manifests.py
```

Round-3/4 manifests verified: `contextual_ca` (13 files), `contextual_use` (1), `context4_use` (1), `context4_ca_partial` (1), in addition to `ring_atlas` and `frames`.
