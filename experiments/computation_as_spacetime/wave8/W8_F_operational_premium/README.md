# W8-F operational premium lab

Deterministic stdlib-only lab for Wave-8 lane W8-F.  `_w7d_core.py` is a
verbatim copy of the frozen W7-D strict functional-chart core (prior file not
edited); `w8f_lib.py` adds the Wave-8 tensor, A=1, minimal R=3, block-composite
and k-component checks.

Run from the repository root:

```
timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/independent_check.py
timeout 120 python3 -m pytest -q experiments/computation_as_spacetime/wave8/W8_F_operational_premium/tests/ -p no:cacheprovider
```

`experiment.py` writes `results.json`; `independent_check.py` recomputes the
claims without reading `results.json`.  All claims are finite exact statements
under the strict functional-chart semantics of W7-D/T11 §1/W6-A.  Bounded
explorations and open items are recorded in the lane note
`notes/computation_as_spacetime/wave8/W8-F_operational_premium_tensor.md`.
