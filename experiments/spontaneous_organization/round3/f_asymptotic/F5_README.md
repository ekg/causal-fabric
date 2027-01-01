# Round 3 F5 — Adaptive-network phase diagram (linear budding vs quadratic pairing)

Exact/symbolic + exact finite-state phase-diagram study for Round 3 Program F,
lane F5.  Artifacts for the note
`notes/spontaneous_organization/round3/F5_adaptive_network_phase_diagram.md`.
This directory is shared with lanes F6/F7; all F5 artifacts carry the `f5_` /
`check_f5` / `test_f5` prefix and do not modify other lanes' files.

## Files

- `f5_core.py` — linear budding model M_L: exact lumped chain, exact micro
  labelled network and lumpability, exact rational absorption solver (Q),
  mean-field ODE, Jacobian/stability (including `empty_state_jacobian` and
  exact 2x2 eigenvalues), invasion-threshold and branching matrix, fixed
  complete-graph contact-process recurrence.
- `f5_study.py` — builds `f5_results.json`: symbolic threshold/branching
  identities, exact threshold-boundary witness, six exact parameter sets,
  exact finite-N tables N=6..16, neutral/fixed-CP/beta=0/micro/drift/absorption
  checks, F2 quadratic-pairing recap, counterexamples, literature ledger,
  diagnostic ODE scan.
- `check_f5.py` — independent checker (fresh transition assembly and fresh
  Gaussian elimination, sympy deterministic identities, stored-value checks;
  70 checks, exits 0 on PASS).
- `test_f5.py` — pytest unit tests (13 tests).
- `f5_results.json` — generated exact/symbolic data.
- `run_f5_all.py` — runs study, checker and pytest.

## Commands

```bash
python3 f5_study.py          # writes f5_results.json (~10 s)
python3 check_f5.py          # 70 checks; exit 0 on PASS
python3 -m pytest -q test_f5.py
python3 run_f5_all.py
```

## Model M_L in one paragraph

`N` labelled sites.  A **bud** is an ordered pair (active parent, inactive
target); buds are site-disjoint.  Lumped state `(a,b)`: `a` unpaired active
sites, `b` buds; active count `A=a+b`, constraint `a+2b <= N`.  Rates: baseline
infection of free inactive sites (`(a+1,b)`, `lam*A*(N-a-2b)/N`) and of bud
targets (`(a+2,b-1)`, `lam*A*b/N`); bud formation (`(a-1,b+1)`,
`beta*a*(N-a-2b)/N`); bud activation (`(a+2,b-1)`, `gamma*b`); bud
dissociation (`(a+1,b-1)`, `omega*b`); bud-parent death (`(a,b-1)`,
`delta_B*b`); unpaired death (`(a-1,b)`, `delta_A*a`).  `(0,0)` is absorbing.
Bud formation is **linear** in active count near empty, unlike Round-2 F2
active-active pairing which is **quadratic**.

Mean-field threshold (exact for the ODE / 2-type branching linearization):
`q = gamma+omega+delta_B`,
`lambda* = (delta_A*q + beta*(delta_B-gamma))/(beta+q)`.
`lambda* < delta_A` iff `delta_B < delta_A+gamma`; `lambda*=delta_A` on
`delta_B=delta_A+gamma`; `lambda* > delta_A` iff `delta_B > delta_A+gamma`.

Zero-threshold boundary (at `lam=0`, `trace(M)=-(delta_A+beta+q)<0` and
`det(M)=(beta+q)*lambda*`):

- `lambda* < 0` iff `beta*(gamma-delta_B) > delta_A*(delta_B+gamma+omega)`:
  `det(M)<0`, so the empty-state Jacobian has one positive and one negative
  eigenvalue (linearly unstable at zero baseline infection).
- `lambda* = 0` iff `beta*(gamma-delta_B) == delta_A*(delta_B+gamma+omega)`:
  `det(M)=0`, so the eigenvalues are `0` and `trace(M)` (which is negative): a
  neutral zero eigenvalue, not linear instability; nonlinear/center-manifold analysis is
  required.  Exact witness `beta=3,gamma=2,omega=0,delta_A=delta_B=1`:
  Jacobian `[[-4,4],[3,-3]]`, eigenvalues `0,-7` (`f5_results.json`
  `threshold_boundary_witness`).
- `lambda* <= 0` iff `beta*(gamma-delta_B) >= delta_A*(delta_B+gamma+omega)`.

## Scope

Exact finite-N absorption times and lumpability are authoritative.  Mean-field
thresholds, ODE equilibria and the 546-point diagnostic grid scan are
candidate infinite-population/diagnostic statements, not infinite-volume
theorems.  All
finite chains absorb a.s.  No physical/quantum/gravity/selection claim.
