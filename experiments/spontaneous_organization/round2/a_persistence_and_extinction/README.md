# Round-2 Program A1 — finite extinction obstruction

Exact finite-state analysis of the Round-1 Lane-C symmetric self-maintenance
model under uniform enabled-event selection.

## Result

For every finite model of the class, the all-inactive/all-zero state is the
unique absorbing state; every non-zero state has an enabled decay action; every
decay lowers the rank `R = #active nodes + sum edge lifetimes` by exactly 1;
every state has an enabled all-decay path of length `R(s)` to extinction. Under
uniform selection over enabled events the finite Markov chain is therefore
absorbed almost surely, with explicit block bounds:

- general: `P_s(T > k D) ≤ (1 - M^{-D})^k`, `E_s[T] ≤ D M^D` (D max rank, M max enabled count);
- sharpened: `P_s(T > k D) ≤ (1 - q^D)^k`, `E_s[T] ≤ D / q^D`, with
  `q = min_{s≠0} (#enabled decays)/(#enabled actions)`.

Concrete exact worlds (n=4, L=2):

| world | states | actions | D | M | q | general E upper | sharp E upper |
|---|---:|---:|---:|---:|---:|---:|---:|
| K4 | 11664 | 34 | 16 | 16 | 1/4 | 295147905179352825856 | 68719476736 |
| ring C4 | 1296 | 24 | 12 | 12 | 1/3 | 106993205379072 | 6377292 |
| tree P4 | 432 | 19 | 10 | 10 | 1/3 | 100000000000 | 590490 |

All states/transitions verified exhaustively; transition-by-transition match
with frozen Round-1 `c_world.py` (0 mismatches). Hypothesis counterexamples:
no-decay variant (zero unreachable, non-extinct absorbing classes);
adversarial enabled 2-cycle `[decay_edge_01, renew_01]`; infinite-state chain
with extinction accessible from every state but non-absorption probability
≥ 1/2; reversible extinction; time-inhomogeneous selection.

## Files

- `extinction_model.py` — independent model specification and enumeration.
- `extinction_theory.py` — exact analysis, survival DP, bounds, counterexamples.
- `build_study.py` — regenerates `data/raw.json` and `data/results.json`.
- `verify_study.py` — independent exact verifier (`VERIFY PASS: 144 checks`).
- `test_extinction.py` — pytest contract tests.
- `LEAN_READY_STATEMENTS.md` — exact Lean-ready statements; **not compiled**
  (time-boxed; separate formalization obligation).
- `data/raw.json`, `data/results.json` — exact data and concise summary.

## Commands (from this directory)

```
python build_study.py
python verify_study.py
python -m pytest -q test_extinction.py
```

Full scientific note:
`notes/spontaneous_organization/round2/A1_extinction_obstruction.md`.

No physical/quantum/gravity claims; no asymptotic scaling or exact expected
time claims; decimal JSON fields are approximations, exact fractions/integers
are authoritative.
