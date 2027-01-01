# L4 — Local-to-global compatibility (Wave 2)

Exact finite experiment on local-to-global obstructions in causal-fabric
compatibility: parity triangle, K4 3-coloring, acyclic join-tree positive
control, certified Round-32 corner witness, and parity-fiber tensor ranks.

## Files

- `experiment.py` — self-contained exact computation (stdlib only); writes `results.json`.
- `independent_check.py` — from-scratch verifier (does not import `experiment.py`; checks 65 exact claims against `results.json` and the certified Round-32 projection certificate).
- `results.json` — generated exact output tables.

## Run (from repo root)

```bash
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/experiment.py
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/independent_check.py
```

The independent check prints `{"ok": true, "checks": 65, ...}` and exits 0 iff all checks pass.

Interpretation and literature cross-checks: `notes/computation_as_spacetime/wave2/L4_compatibility_obstructions.md`.
