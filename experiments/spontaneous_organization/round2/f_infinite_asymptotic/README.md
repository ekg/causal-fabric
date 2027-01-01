# Round 2 Program F2 — Active-connectivity maintenance dynamic network

Self-contained exact/symbolic + finite-size numerical study for Round 2
Program F (`experiments/spontaneous_organization/round2/f_infinite_asymptotic/`).

## Files

- `f2_core.py` — micro dynamic-network model, exact lumping, exact rational
  absorption-time solver, floating-point sparse solver with reliability flags,
  fixed-contact-process recurrence, explicit labelled micro-network lumpability.
- `f2_study.py` — builds `results.json` (symbolic thresholds, exact small-N
  rational values, larger-N numerical scaling, fixed-CP comparison, micro
  verification).
- `check_f2.py` — self-checker (31 independent checks; recomputes exact tables,
  symbolic identities, lumpability, drift relation, numerical flags).
- `test_f2.py` — pytest unit tests (9 tests).
- `results.json` — generated data.
- `run_all.py` — runs study, checker, and pytest.

## Commands

```bash
python3 f2_study.py        # writes results.json (~9 s)
python3 check_f2.py        # 31 checks, exits 0 on PASS
python3 -m pytest -q test_f2.py
python3 run_all.py
```

## Model in one paragraph

`N` labelled sites carry active links forming a matching on active sites.
Active sites infect inactive sites at per-pair rate `lam/N`; two unpaired
active sites form a link at rate `beta/N`; links dissociate at rate `omega`;
unpaired active sites die at rate `delta_A`; each paired active endpoint dies
at rate `delta_D`. When one endpoint dies the link is removed and the survivor
becomes unpaired. Active links are created by active sites and maintain their
endpoints (`delta_D < delta_A`), while active endpoints reproduce. The empty
state `(a,d)=(0,0)` is absorbing. The lumped count state `(a,d)` is exactly
lumpable from the labelled micro-network (verified N=4,5).

Fixed-topology contact process: `beta=0`. Neutral pairing control:
`delta_D=delta_A` (total active count then evolves exactly as fixed CP).

## Authoritative vs numerical data

- `exact_finite_N`: exact rational absorption times for N=6..16 and selected
  rates; authoritative.
- `numerical_finite_size_scaling`: sparse double precision; every row carries
  `meta.diagnostic_ok`, `cond_inf_estimate`, `forward_error_indicator`.
  Rows above the reliability cut (e.g. lambda=1 at N=120, lambda=3/2 at
  N=50/60) are retained but excluded from the summary slopes. Slopes are
  numerical finite-size estimates, not proven limits.
- The ODE is a candidate infinite-population (mean-field) limit derived from
  exact finite-N drift; no infinite-site/local-lattice phase transition is
  claimed.
