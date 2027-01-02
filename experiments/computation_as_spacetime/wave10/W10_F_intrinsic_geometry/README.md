# W10-F lab — intrinsic geometry value / interventional task classification

Deterministic stdlib-only exact lab for Wave-10 lane W10-F
(`notes/computation_as_spacetime/wave10/W10-F_intrinsic_geometry_value.md`).

## Files

- `w10f_intrinsic_geometry.py` — producer; builds the graphs/DAGs/hypergraphs,
  computes exact invariants (`β₁`, edge connectivity, RFT tables, rotation-system
  planarity certificates, exhaustive `N=6` census, directed Menger counts,
  hypergraph Menger counts and Levi `β₁`), and writes `results.json`.
- `tests/test_w10f_intrinsic_geometry.py` — independent `unittest` checker
  (does not import the producer; rebuilds all objects and recomputes counts).
- `results.json` — exact finite evidence (`37/37` producer checks).
- `README.md` — this file.

## Commands

From the repository root:

```bash
python3 experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/tests/test_w10f_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/results.json
```

Expected:

- producer prints `checks: 37/37`;
- tests: `Ran 7 tests ... OK`;
- `results.json` SHA-256:
  `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66`.

## Scope

All computations are finite (`N≤8`, `f≤2`, exhaustive `N=6` labeled census over
`2^15` graphs, at most `256` cubic rotation systems). The analytic theorems in the
note are not extrapolated from these finite instances. `β₁`/`β₁^L` are first Betti
numbers of finite 1-complexes, not spatial dimensions or curvature; no physical
claim is made.
