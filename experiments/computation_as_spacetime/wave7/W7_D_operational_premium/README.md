# W7-D — Operational factorization premium (Wave-7 lane D)

Stdlib-only, deterministic lab for `notes/computation_as_spacetime/wave7/W7-D_operational_premium_asymptotics.md`.

Files:
- `w7d_lib.py` — strict functional-chart semantics (k components, proper-subset action parts; k=2 all-shared recovers W6-A), Round-34 data/witnesses, composite `S_m`, tensor product, k-component constant-map grids, inert embeddings.
- `experiment.py` — writes `results.json` (R34 regression; S_m profiles/cost models; tensor witnesses; unrestricted-submultiplicativity counterexample + exact-synchronization flags; k-component constant-map theorem; inert embeddings; universal arithmetic).
- `independent_check.py` — fresh verifier, no import of `experiment.py`/`w7d_lib.py`.
- `tests/test_w7d.py` — 7 pytest tests.
- `bounded_r4_scan.py` and `r4_bounded_summary.json` — one bounded, filter-level diagnostic scan (R=4, A=1). **Not used for any theorem**; brute-force search was stopped per Wave-7 steering.

Commands (from repo root, with timeouts):
```
timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/independent_check.py
timeout 180 python3 -m pytest -q experiments/computation_as_spacetime/wave7/W7_D_operational_premium/tests/
```

Scope: exact finite statements in the declared strict operational class only. No physical, geometric or novelty claims. **Tensor note (post-adversarial-review):** general tensor submultiplicativity is false as an unconditional statement; `experiment.py` records the explicit `S` counterexample (`S⊗S` has unreachable residuals and empty realization fiber) and the lab only asserts the conditional statement for exactly synchronized realizations plus directly verified `R34` tensor-square witnesses. Post-correction observed: `results.json` SHA-256 `422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a` (16,589 bytes); `independent_check.py` 126 checks, 0 failures; pytest 7 passed.
