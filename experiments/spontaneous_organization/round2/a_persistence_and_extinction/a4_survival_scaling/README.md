# A4 — Survival and lifetime scaling laws (Round 2, Program A)

Additive implementation for Program A4 of Spontaneous Organization Round 2.
Writes only inside this directory; no prior-lane files are modified and no
global clock, metric, lattice or physical lift is claimed.

## Files

| File | Role |
|---|---|
| `models.py` | Exact birth-death expectation formulas and elementary counterexample families (pure decay, per-capita renewal, complete-graph pathway conduct/contact, basal repair, exact rational linear solver). |
| `register_model.py` | Self-contained minimal reimplementation of the Round-1 Lane-C symmetric boundary-pathway/decay register world; exact UES transition lists, equivariance, reachability, orbit quotient, all-zero reachability. |
| `study.py` | Deterministically computes exact finite tables, register-world exact rational expectations, exact finite-horizon survival, counterexample ledger, and the explicitly labelled numeric QSD diagnostic; writes `data/results.json`. |
| `verify.py` | Independent checks: direct dense BD solves, direct full-state register solves for K3 L=1 and L=2, transition-set equivalence with prior `c_world.py` (read-only), exact identity tables, survival monotonicity, QSD residual. |
| `test_a4_survival_scaling.py` | Pytest contract tests (8 tests). |
| `data/results.json` | Deterministic exact results and labelled numeric diagnostics. |

## Commands

```bash
cd experiments/spontaneous_organization/round2/a_persistence_and_extinction/a4_survival_scaling
PYTHONDONTWRITEBYTECODE=1 python3 study.py    # ~16 s; writes data/results.json
PYTHONDONTWRITEBYTECODE=1 python3 verify.py   # ~15 s; PASS
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest test_a4_survival_scaling.py -q  # 8 passed
```

`PYTHONDONTWRITEBYTECODE=1` (and `sys.dont_write_bytecode = True` in scripts)
prevents any bytecode writes outside the allowed directory.

## Declared models and process measures

For finite `n`, count-lumped symmetric models on `k=1..n` active nodes with
absorbing `k=0`; death rate `d_k=k` (each active node decays independently at
rate 1) and various birth/renewal rates:

- `D_n`: `b_k=0` — uniform active-node decay only.
- `R_n(rho)`: `b_k=rho*k` (`k<n`), `b_n=0` — per-capita pathway renewal.
- `C_n(c)`: `b_k=c*k*(n-k)/n` (`k<n`), `b_n=0` — complete-graph conduct at
  per-active-inactive-pair rate `c/n` (contact process / SIS convention).
- `B_n(m)`: `b_k=k+m` (`k<n`), `b_n=0` — critical renewal plus `m` supplied
  basal repair channels (control, not self-maintained).
- `L_n(P,L)`: full symmetric Lane-C register world (nodes + edge registers
  0..L; grow/conduct/renew/decay_edge/decay_node), initial single active seed,
  uniform enabled-event selection (UES).

Two declared lifetime measures are kept separate:

1. **UES event count** — number of uniformly selected enabled events until the
   all-inactive absorbing state.
2. **Rate-weighted duration** — continuous-time duration with the stated rates
   (sum of independent exponential holding times); treated as a declared
   process measure, not a physical global clock.

## Headline exact results (details in `data/results.json` and the A4 note)

- Pure decay: rate-weighted `E[T]=H_n=ln n+gamma+O(1/n)` (logarithmic), but
  UES event count is exactly `n` (linear). Same chain, two classes.
- Renewal `R_n(1)`: `E_1=H_n`, `E_n=n`, UES `N_1=2n-1`; `rho<1` gives bounded
  `E_1` and logarithmic `E_n`; `rho>1` gives exponential `E_1~rho^n/((rho-1)n)`.
- Contact `C_n(c)`: `c<1` bounded from one seed; `c=1` `E_1~0.5 ln n` from one
  seed but `E_n~1.5687 sqrt(pi/2) sqrt(n)` from macroscopic occupancy; `c>1`
  exponential rate `g(c)=ln c-1+1/c`.
- Basal `B_n(m)`: `E_1~n^m/(m m!)`; adding any fixed basal repair rate turns
  logarithmic critical lifetime into polynomial degree `m`.
- Lane-C register worlds: exact UES expected extinction events:
  K3 L1 `38767629/6265825` = 6.187..., K3 L2 = 6.717..., C4 L1 = 6.540...,
  C4 L2 = 7.117..., C5 L1 = 6.635..., K4 L1 = 11.680... . All finite register
  worlds have all-zero reachable from every state and hence a.s. extinction with
  finite mean; no scaling extrapolation is claimed from these small exact values.

## Scope and caveats

- Finite-state extinction obstruction only; exponentially large finite mean is
  metastability, not positive probability of eternal survival.
- Contact-process and birth-death asymptotics are established prior art
  (Doering-Sargsyan-Sander 2005; Ball-Britton-Neal 2016; Mountford-Mourrat-
  Valesin-Yao 2016; Huang-Durrett 2020; Jo 2025); the novelty here is the
  explicit self-maintenance model synthesis, elementary bounds, exact finite
  register calculations, and counterexamples distinguishing measures, initial
  conditions and QSD conditioning. No new general mathematics is claimed.
- `qsd_numeric_diagnostic` is numerical (numpy eigenvalues) and explicitly
  labelled; all load-bearing expectations/identities are exact.
- No physical, quantum or gravitational interpretation is claimed.
