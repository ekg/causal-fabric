# W10-G endogenous coupling — finite laboratory

Exact finite, deterministic, stdlib-only corroboration for
`notes/computation_as_spacetime/wave10/W10-G_endogenous_coupling.md`.

## Files

- `w10g_lab.py` — producer. Exact `int`/`fractions.Fraction`; writes
  `results.json`.
- `results.json` — deterministic output (`7/7` top-level check groups true,
  `all_checks_pass=true`).
- `tests/test_w10g_lab.py` — independent `unittest` checker; does not import
  the producer and rebuilds carriers, paths, views, dynamics and rational
  arithmetic from scratch.
- `README.md` — this file.

## Commands (from the worktree repository root)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/w10g_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/results.json
```

Recorded: producer `checks: 7/7`; independent suite `Ran 8 tests ... OK`;
`results.json` SHA-256
`5bf5b867548c2838ccaf32a3ab8d4b67584c67959cfc2173d1926b3de9a8bbc4`;
repeated producer runs under `PYTHONHASHSEED=1,2` are byte-identical; no
`random`/`time`/`datetime` import.

## Model and scope

Finite directed carriers `(X,L,c0)`, declared demand pair `(x,y)`, activity
`a_e >= 0` on elementary links (single-link persistent structures),
effective cost `c_t(e) = c0(e) + a_e(t)`, tie-broken shortest simple path
`P_t`, usage `u_e(t)=1[e in P_t]`, synchronous update
`a_e(t+1)=(1-delta)a_e(t)+eta u_e(t)`, with optional threshold availability
`e active iff a_e(t) >= theta_e`.

Groups: `diamond_two_route` (fixed point vs exact period-2 dichotomy over a
`36`-row rational `(delta,g)` scan), `fixed_point_classification` (4 finite
carriers), `gradient_class` (16-point grid, route invariance and closed form),
`aggregate_invariant` (graded identity, `delta=1` conservation, non-graded
failure), `availability_thresholds` (maintenance capacity vs absorbing
collapse), `observer_witnesses` (demand and outside-cone visibility), and
`geometry_modes` (fixed/adapting/inferred summary).

Exact finite computations on declared finite carriers only. No asymptotic
claim is inferred from finite windows; no physical curvature, metric
dimension, quantum-gravity, agency or universal-response claim is made.
