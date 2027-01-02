# W11-A constructive worlds lab

Deterministic stdlib-only lab/checker/tests for the Wave-11 lane W11-A note
`notes/computation_as_spacetime/wave11/W11-A_constructive_worlds.md`.

## Files

- `w11a_lab.py` — model, exact state-graph/maximal-run enumeration, repair and
  control analyses, token-provenance causal-reach runs, seeded rule-noise
  ensemble; writes `results.json`.
- `check_w11a.py` — independent from-scratch checker (does not import the lab);
  re-implements the local rewrite semantics via generic consume/produce vectors
  and recomputes 93 checks against `results.json`.
- `test_w11a.py` — 11 stdlib `unittest` tests.
- `results.json` — deterministic output (SHA-256
  `8126479382458112a0bda13bef1277644af6c4d2c6be9fc6123085d5d92a3c69`; canonical
  JSON digest `659eaa73fde1bdf282cdee82cc19240ee8ee5a0d26c35f934c728064fdab49cd`).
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
- checker: `checks_total=93 checks_passed=93` / `CHECK OK`;
- tests: 11/11 OK.

## Scope and limits

Finite declared worlds only. The interface vocabulary `{F,A,C,D,T}`, supporter
budget convention, carrier graphs and control semantics are supplied. The
positive rules do not encode a module/site/pattern; the controls are declared.
No physical, geometric-dimension, curvature, quantum or selection claim is made.
See the lane note for exact results, controls, honest negative results
(non-uniform active-A repair under adversarial continuations, finite structural
vocabulary, supplied carrier/budget) and unresolved items.
