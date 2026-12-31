# Lane A — Homogeneous universes (team 1 initial prototype)

This directory is additive work for the Spontaneous Organization program,
lane A: finite homogeneous local-event universes with interchangeable
components, uniform local transformations, and no root, site, developmental
sequence or preassigned roles.

## Declared specializations / scope

* A universe is `U = (V, E, Q, K, pi_E, mu_0)`:
  - `V` is a finite set of interchangeable components;
  - `E` is a **supplied** interaction-index set (complete graph `K_n` or ring
    `C_n`); this is supplied potential connectivity, not generated;
  - `Q` is a finite local state set;
  - `K` is a single swap-equivariant local pair kernel on `Q x Q`, independent
    of component name, event index, degree or global state;
  - `pi_E` is uniform on `E`, and `mu_0` is the initial distribution.
* Time is the event index. There is no synchronous global update and no
  primitive clock. Event words are identified up to adjacent swaps of disjoint
  events (Mazurkiewicz traces).
* The ring `C_n` is a declared 1D geometric specialization; the complete graph
  `K_n` has no supplied geometry and full `S_n` law symmetry. Results are
  compared across both.
* No target shape, target site set, root or preassigned role is used by any
  rule or measure. The search rules depend only on equality of the selected
  pair's states. Measures are relabeling-invariant profiles.

## Files

| file | purpose |
|---|---|
| `homogeneous_universe.py` | exact finite semantics: pair kernels, graphs, symmetry groups/stabilizers, Fraction transition matrix, recurrent classes, absorption, invariant measures, trace equivalence |
| `prototype_search.py` | exhaustive G36 structural rule search (36 rules = 16 deterministic + 20 with split coins) on `C_n` and `K_n`, n=4,5,6; selected scaling n=4..10 |
| `experiments.py` | symmetry-layer checks, asymmetry-source experiments, static/noisy/voter/complete controls, noise melting, repair, behavioral-partition Monte Carlo, ternary cyclic-dominance probe |
| `tests/test_a_homogeneous.py` | pytest exact-contract tests (11 tests) |
| `data/search_results.json` | full G36 profile data |
| `data/scaling_results.json` | exact recurrent-class scaling for selected rules |
| `data/experiment_results.json` | all E1–E4 results |

## Reproduction

```bash
cd experiments/spontaneous_organization/lanes/a_homogeneous
python3 prototype_search.py
python3 experiments.py
python3 -m pytest tests/test_a_homogeneous.py -q
```

## Key boundaries (see the Lane A note)

* Finite distribution symmetry: if the initial distribution is `G_law`-invariant
  and the law is `G_law`-equivariant, every finite-time state and path
  distribution is `G_law`-invariant. Individual realizations can nevertheless
  break symmetry (trivial history stabilizer).
* `K_n` has `spatial_order = 0` identically for every state (no supplied
  geometry); the same split rule produces alternating order on even rings and
  a wandering one-defect state on odd rings.
* Deterministic equivariant pair kernels cannot split an equal pair; the
  `XX-stay` local fair coin is a genuine local symmetry-breaking source.
* The G36 search finds many static, frozen, and noisy regimes; the split rule
  is a minimal ordered/repairing boundary case, not a self-maintaining or
  cumulative organization. Prior art: anti-voter / zero-temperature
  antiferromagnetic pair dynamics and anonymous population protocols.
