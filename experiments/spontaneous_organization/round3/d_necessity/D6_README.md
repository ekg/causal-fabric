# D6 — Minimal self-maintaining cores, maintenance depth, self-enabling depth, repair closure (Round 3)

*Single-worker exact finite study. Additive only. Governing vision:
`DIRECTION.md`; Round-3 orientation:
`notes/spontaneous_organization/round3/orientation.md`. Read in full:
`AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, Round-2 orientation/operator directive, and
Round-2 Program-D notes D2 and D3. No physical, quantum, gravitational,
agency, evolutionary-selection, stochastic or novelty claim is made.*

## Files

| File | Role |
|---|---|
| `d6_model.py` | Finite deterministic one-site-write local-event semantics: induced-world reachability, repair closure `RC`, maintenance necessity/depth `MD`, generation necessity/self-enabling depth `SED`, minimal RC cores, SCC condensation. |
| `d6_families.py` | Binary one-event-per-site MGR worlds; directed-cycle minimal cores; ternary two-mode family `Mode(k; gen_modes, rep_modes)` with chain/flat/none modes; exact MD/SED formulas. |
| `d6_study.py` | Exact exhaustive searches and family checks; writes `data/d6_results.json`; `--check` verifies freshness. |
| `d6_verify.py` | Independent structural validator, recomputation equality, digest check, 26 tamper probes. |
| `d6_test.py` | Pytest exact assertions (13 tests). |
| `data/d6_results.json` | All exact results, deterministic JSON. |
| `D6_README.md` | This file. |

The analytical note is
`notes/spontaneous_organization/round3/D6_minimal_cores_depth.md`.

## Run

```bash
cd experiments/spontaneous_organization/round3/d_necessity
python3 d6_study.py            # rewrite data/d6_results.json
python3 d6_study.py --check    # recompute and compare
python3 -m pytest -q d6_test.py
python3 d6_verify.py
```

Canonical result digest:
`8f29e0b69746753c650487f2dce0fcf3d63a1b08ca64a217c0ed6c379c6deb17`.

## Summary of exact results

* **MGR exhaustive** (`n=2,3,4`; 4,164 worlds, 61,900 nonempty subset checks):
  `RC(A)` iff `A` is predecessor-closed; minimal nonempty RC cores are exactly
  source SCCs of the guard digraph; guarded worlds have no singleton core and
  core sizes `2..n` all occur; `MD` equals guard-condensation height; guarded
  `MD <= n-2`, tight. Multiple disjoint minimal cores occur (3 guarded
  `n=4` worlds).
* **2x2 factorial exhaustive** (`k=1,2,3`; 84 worlds): four corner families
  have identical site/event/damage/state counts, complete `RC`, single-site
  repair cost 1 and shortest generation length `k`, but
  `MD in {1,k}` and `SED in {1,k}` all four combinations occur; exact
  per-site formulas `MD=1+max chain-repair run`, `SED=1+max chain-generation
  run`.
* **2x3 exhaustive** (`k=1,2,3`; 258 worlds): full `RC` iff no extension site
  has repair mode `none`; `SED` is unaffected by repair mode, so
  `SED=k` with `RC=false`; unique minimal RC core `{a,b}` always.
* **Infinite-family corners** `k=0..8`: `CC` `(MD,SED)=(k,k)`, `FF=(1,1)`,
  `CF=(1,k)`, `FC=(k,1)` for `k>=2`; all-active origin collapses `SED` to 0
  while `MD=k`; seed `{a}` plus extensions is not RC but has `SED=k`.
* **Directed cycles** `r=2..8`: unique minimal RC core is the whole `r`-cycle;
  `MD=0`, so minimal-core size does not bound depth.
* **D3 consistency** `k=1..6`: binary chain/fork `MD=k/1`, `RC` subset counts
  `k+1 / 2^k`.

## Scope

Finite deterministic exact Boolean/integer/BFS only; no floats, sampling,
global clock, metric, scheduler or probability. `RC` is one-shot single-site
repair closure in the induced world (D3's `SM`), not D2's robust `D`-closure.
`MD` is defined only when `RC` holds; `SED` is relative to a declared origin
`x0`. The ternary two-mode separation uses a damaged value 2 distinct from raw
0; in the binary MGR class with damage resetting to raw 0, generation and
repair events coincide and source-seeded single-input-guard SED equals MD on the
exhaustive small worlds. No physical or asymptotic claim beyond the proved
formulas is made.
