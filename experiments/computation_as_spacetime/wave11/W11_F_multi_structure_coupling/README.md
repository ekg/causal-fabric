# W11-F multi-structure local carrier — finite laboratory

Exact finite, deterministic, stdlib-only corroboration for
`notes/computation_as_spacetime/wave11/W11-F_multi_structure_coupling.md`.

## Files

- `w11f_lab.py` — producer. Exact `int`/`fractions.Fraction`; writes
  `results.json`.
- `results.json` — deterministic output (`5/5` top-level check groups true,
  `all_checks_pass=true`).
- `tests/test_w11f_lab.py` — independent `unittest` checker; does not import
  the producer and rebuilds the local token dynamics, structure types, views
  and rational arithmetic from scratch.
- `README.md` — this file.

## Commands (from the worktree repository root)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/w11f_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/results.json
```

Recorded: producer `checks: 5/5`; independent suite `Ran 7 tests ... OK`;
`results.json` SHA-256
`7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900`;
repeated producer runs under `PYTHONHASHSEED=1,2` are byte-identical; no
`random`/`time`/`datetime` import.

## Model and scope

Finite directed carrier `(X,L,c0)` with one mobile token. Three persistent
structure types can be attached to links, each with its own local state,
update rule, scale and channel (no common coupling algebra declared):

- `L` (load): counter `a_e` capped; `a_e <- min(capL, a_e+1)` on traversal;
  effective cost contribution `+lamL*a_e`.
- `F` (facilitation): counter `b_e` capped; `b_e <- min(capF, b_e+1)` on
  traversal; effective cost contribution `-lamF*b_e`, floored at `floor`.
- `G` (gate): wear `w_e`; `w_e <- min(K_e, w_e+1)` on traversal; link is
  available iff `w_e < K_e`.

At the token's current vertex the next event is local: among available
outgoing arcs, choose the lexicographically first minimiser of
`c_t(e) = max(floor, c0(e) + lamL*a_e - lamF*b_e)`. Only the traversed arc's
counters change; there is no global route minimum, demand pair, global
scheduler or global clock in the state. The event index `t` is external
analysis bookkeeping. All counters are capped, so the state space is finite
and every trajectory halts or is eventually periodic.

Groups: `choice_vertex` (L self-repels, F locks in at the floor, G exhausts
after 3 uses, matched L+F cancels, mismatched units switch);
`local_trap` (global path `0->2->3` cost 3 exists while the local greedy rule
loops on `0<->1`; L(lam=2) and G(K=2) rescue, zero-initialised F cannot
bootstrap); `trajectory_indistinguishability` (L and G have identical
departure traces `e1,e1,e1,e2,...`; deleting `e2` separates them: L traverses
`e1` at cost 5/2, G halts); `common_algebra_obstructions` (G availability is
not finite-additive; matched-activity values 5/2, 1/2, unavailable at n=3; a
single L activity breaks the diamond's gradient representability; matched
L+F cancellation is tuned); `geometry_observers` (fixed weighted-cost change,
G adapting-carrier reachability loss, outside-cone observer witness with
identical radius-1 view at `o=1` but external weighted distance 2 vs 3 and
different future local views; local token-vertex view determines the next
arc).

Exact finite computations on declared finite carriers only. No asymptotic
claim is inferred from finite windows; no physical curvature, metric
dimension, quantum-gravity, agency or universal-response claim is made.
