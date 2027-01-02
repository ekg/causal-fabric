# W11-A constructive worlds lab

Deterministic stdlib-only lab/checker/tests for the Wave-11 lane W11-A note
`notes/computation_as_spacetime/wave11/W11-A_constructive_worlds.md`.

## Files

- `w11a_lab.py` — model, exact state-graph/maximal-run enumeration, repair and
  control analyses, token-provenance causal-reach runs, and a declared
  exogenous token-relabeling control (not a rule-instance world; does not
  conserve mass); writes `results.json`.
- `check_w11a.py` — independent from-scratch checker (does not import the lab);
  re-implements the local rewrite semantics via generic consume/produce vectors
  and recomputes 95 checks against `results.json` (including noise mass drift).
- `test_w11a.py` — 11 stdlib `unittest` tests.
- `results.json` — deterministic output (SHA-256
  `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4`; canonical
  JSON digest `c2481a2e4db00e61df4623b3be04f6a04baa397ca6c3fd76b9c00899e9c01ed2`).
- `README.md` — this file.

## Model in one paragraph

A world is `(G, rules, initial multiset)`: a finite carrier graph `G`, a fixed
uniform local rule set, and an initial token multiset over species
`{F, A, C, D, T}` at carrier sites. Events are enabled site reactions
(`R1 A+F->2A`, `R2 2A->A+C`, `R3 2C->D`, `R4 C+D->T`) or oriented-edge
reactions (`R5 2A_u+F_u -> A_u+A_v+C_u`). Events consume tokens and produce new
tokens; any maximal finite event sequence is an admissible run. There is no
global clock, scheduler, metric, or designated persistent module. The positive
family initializes every site with `A=1` and `F=m`, and no `C/D/T`. Terminal
states and maximal-run counts are enumerated exactly; `org` requires every site
to retain `A>=1` and some structural unit, and at least one assembled token
(`D` or `T`) somewhere.

## Commands (from repository root)

```bash
python3 experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/w11a_lab.py
python3 experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/check_w11a.py
python3 -m unittest -v experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/test_w11a.py
```

Observed in this lane:

- lab exit 0, deterministic `results.json` (re-run under
  `PYTHONHASHSEED=123` gives the same SHA-256);
- checker: `checks_total=95 checks_passed=95` / `CHECK OK`;
- tests: 11/11 OK.

## Scope and limits

Finite declared worlds only. The interface vocabulary `{F,A,C,D,T}`, supporter
budget convention, carrier graphs and control semantics are supplied. The
positive rules do not encode a module/site/pattern; the controls are declared.
The noisy control is a declared exogenous token-relabeling process, **not** a rule-instance world and not a property of the positive rule class; it does not conserve the declared mass (initial 8, observed range 8–22, max drift 14). No physical, geometric-dimension, curvature, quantum or selection claim is made.
See the lane note for exact results, controls, honest negative results
(non-uniform active-A repair under adversarial continuations, finite structural
vocabulary, supplied carrier/budget) and unresolved items.
