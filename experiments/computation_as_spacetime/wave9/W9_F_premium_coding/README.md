# W9-F lab — premium/coding exact checks

Stdlib-only deterministic lab for `notes/computation_as_spacetime/wave9/W9-F_premium_coding.md`.
No prior files modified; `_w7d_core.py` and `_w8f_lib.py` are verbatim copies of the
frozen W8-F core/helper (SHA-256 `8382bbd0…`, `582244f4…`).

Files:
- `w9f_lib.py` — multipartite count-blind 1-SLR family and upper-bound layer DP;
  bridge-interface rules and exhaustive P1 checks; exact tensor checks for the
  W8-F stutter spec and `C_2(R)+e`; bounded R34 3+4 output-partition scan.
- `experiment.py` — writes `results.json`; prints summary JSON.
- `independent_check.py` — independent re-derivation of the multipartite P1
  equation, layer bound, bridge rule cases, tensor (2,2) existence, and R34
  min-size-3 partition uniqueness; does not import `w9f_lib`.
- `tests/test_w9f.py` — 8 unittest checks.

Run from repo root:
```bash
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_F_premium_coding/tests/test_w9f.py -v
```
