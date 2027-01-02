# W9-G dynamical coupling — finite laboratory

Exact finite, deterministic, stdlib-only corroboration for
`notes/computation_as_spacetime/wave9/W9-G_dynamical_coupling.md`.

## Files

- `w9g_lab.py` — producer. Exact `int`/`fractions.Fraction`; writes `results.json`.
- `results.json` — deterministic output (`7/7` top-level check groups true).
- `tests/test_w9g_lab.py` — independent `unittest` checker; does not import the
  producer and rebuilds carriers, paths, views, posets, linear-extension
  certificates and ranks from scratch.
- `README.md` — this file.

## Commands (from `/home/erikg/causal-fabric`)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/results.json
```

Recorded: producer `checks: 7/7`; independent suite `Ran 9 tests ... OK`;
`results.json` SHA-256
`ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`;
repeated producer runs under `PYTHONHASHSEED=1,2` are byte-identical; no
`random`/`time`/`datetime` import.

## Scope

Finite declared directed/undirected carriers, additive coupling profiles,
exact rational weights, finite posets (`n ≤ 6`; all `219` labeled posets on
four points), rooted weighted radius-`R` views, exact cycle-space ranks over
`Q`. No asymptotic claim is inferred from finite windows. No physical
curvature, metric dimension, quantum-gravity or agency claim is made.
