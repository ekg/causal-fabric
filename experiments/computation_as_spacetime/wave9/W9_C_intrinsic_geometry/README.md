# W9-C intrinsic geometry lab

Stdlib-only exact finite evidence for `notes/computation_as_spacetime/wave9/W9-C_intrinsic_geometry.md`.

- `w9c_intrinsic_geometry.py` — deterministic producer, writes `results.json` (26/26 checks).
- `tests/test_w9c_intrinsic_geometry.py` — independent `unittest` checker (does not import producer; 8 tests).
- `results.json` — exact invariants, edge-fault-tolerant reachability, fault-local observation signatures, subdivision checks.

Run:
```bash
python3 experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py -v
```
