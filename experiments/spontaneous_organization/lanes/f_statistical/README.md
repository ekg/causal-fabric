# Lane F — Statistical and Asymptotic Theory (Team 1)

Governing vision: `DIRECTION.md` (read first), `AGENTS.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`, `notes/spontaneous_organization/orientation.md`.

This lane studies **exact and symbolic families indexed by size, resources,
interaction structure, disturbance and rule complexity**: thresholds, scaling,
extinction/persistence regimes, typicality, nonvanishing probability, and the
distinction between finite recurrence and infinite/growing persistence.

All computations here are deterministic exact integer/rational linear algebra,
symbolic polynomial interpolation, or exact enumeration with `Fraction`. There
is no Monte Carlo, no random seed, and no fitted numerical parameter. Where a
statement is numeric (e.g. algebraic roots, asymptotic comparison), it is
labelled explicitly.

## Declared specializations (explicit, not hidden assumptions)

1. **Deterministic generational local-event world** (matching the Stage-1
   path-6 calibration rules): graph `G` with `n` sites; states
   `VAC=0, RAW=1, SCAF=2, ROLE=3`; one-site writes; local events
   `nucleate` (VAC→SCAF if ≥θ raw neighbours), `grow` (VAC/RAW→SCAF adjacent
   to SCAF), `role` (VAC/RAW→ROLE adjacent to SCAF/ROLE, or SCAF-only
   variant), `catalyze` (VAC→SCAF adjacent to ROLE), optional `disrupt`
   (non-VAC→VAC). Initial raw sites are supplied and named. Goal:
   `scaffold≥3`, `role≥2`, and an alternating SCAF–ROLE–SCAF–ROLE simple path
   of length 4.
2. **Continuous-time contact-process family**: named finite graph `G_n`
   (path, cycle, star `S_N`, complete `K_n`); per-neighbour infection rate
   `λ`, recovery rate `1`; optional spontaneous nucleation rate `ε` per empty
   site. State is a subset of occupied sites. This is a declared
   interacting-particle-system specialization, not a claim about the primitive
   fabric.

No primitive global clock, metric, dimension, foliation or supplied geometry is
assumed; the finite graph and local rules above are the declared interaction
structure. No physical/quantum/gravity lift is claimed.

## Files

| File | Role |
|---|---|
| `f_core.py` | Self-contained exact finite local-event semantics, graph families, exact word DP, endogenous choice-law DP, BFS, rational Gaussian elimination |
| `f_study.py` | Builds the deterministic and contact-process family results |
| `run_all.py` | Recomputes everything and writes `results.json` |
| `results.json` | Exact/symbolic stored results |
| `check_f_statistical.py` | Independent recomputation of key claims + 15 tamper probes |
| `test_f_statistical.py` | Pytest suite |

## Commands

```bash
cd experiments/spontaneous_organization/lanes/f_statistical
python3 run_all.py                    # ~14s, writes results.json
python3 check_f_statistical.py        # 49 checks + 15/15 tamper rejection
python3 -m pytest test_f_statistical.py -q   # 11 tests
```

## Headline exact results

- **Calibration reproduction**: path6 disruption-free words: L=5 `80 total / 10 goal = 1/8`;
  L=6 `160 total / 35 goal = 7/32`; all 160 length-6 path6 words are terminal
  without disruption, 5 end all-scaffold; structure histogram
  `(6,0):5, (5,1):25, (4,2):50, (3,3):50, (2,4):25, (1,5):5`.
- **Termination bound**: every non-disrupt event writes a `VAC/RAW` site once
  and restores neither, so every disruption-free run on `n` sites stops within
  `n` events; for `n=6` all runs in path/cycle/star/grid2x3 are terminal at
  L=6, hence L=6 gives the exact eventual goal probabilities.
- **Typicality depends on the endogenous law**: on path6 L=5,6 word / uniform
  enabled event / uniform enabled site all coincide (`1/8`, `7/32`); on cycle6
  L=6 they split (`53/156` vs `11/32` vs `11/32`); on grid2x3 L=5 they are
  `43/260`, `2123/12960`, `107/648`.
- **Exact scaling laws** (verified exactly for `n=5..12`):
  star L=5 total `16(n−1)(n−2)(n−3)(n−4)`, star L=6 total
  `32(n−1)…(n−5)`, **star goal = 0 for all n** (no 4-vertex simple path in a
  star); complete-graph total/goal are degree-5/6 polynomials in `n` with
  explicit rational coefficients in `results.json`.
- **Negative regimes**: θ=3 or a single raw monomer on path6 ⇒ zero enabled
  non-disrupt words; no catalysis ⇒ zero goal words at L≤6; `scaffold_only`
  role rule gives only `1/17` (L=5) and `5/25` (L=6).
- **Disturbance**: exact rational hitting probabilities on path4 for a reduced
  goal (`≥2 organized, ≥1 role`), e.g. `h(1)=6139/23860`, `h(1/2)=3223/7122`;
  monotone decreasing, half-probability bracket `d* ∈ (1/4, 1/2)`.
- **Contact process exact**: complete-graph expected extinction from one seed
  has exact recurrence `Δ_k = 1/k + λ(n−k)Δ_{k+1}`, `E_1=Δ_1`; with `λ=c/n`,
  `E_1 → −log(1−c)/c` for `c<1`, `Θ(log n)` at `c=1`, and
  `(1/n)log E_1 → log c − 1 + 1/c` for `c>1` (slowly approached). Exact
  stationary product form with nucleation; exact star ladder-chain times for
  `N≤10` approach Jo's exponent `2log(1+λ)−log(1+2λ)`; exact path/cycle
  extinction times for `n≤7`.

## Boundaries and cautions (see notes)

- All finite contact-process chains with `ε=0` absorb almost surely; there is
  no sharp finite-`n` phase transition. Definitions of "threshold" differ
  (invasion `R_0=1`, positive-density equilibrium, metastable lifetime,
  star spectral/NIMFA vs modified-SIS vs prolonged persistence).
- Word-uniform typicality differs from event-/site-uniform typicality in
  general; a single "probability of spontaneous organization" is
  measure-dependent and budget/conditioning-dependent.
- Scaling limits require care: `log E/n` approaches the asymptotic exponent
  slowly (e.g. `c=2`, `n=120`: `0.1810` vs `0.1931`); small-`n` exact values
  cannot distinguish polynomial from exponential growth.
- Literature results (contact process phase transitions, star Eyring–Kramers,
  threshold obstructions, RAF, QSD, RSA jamming) are prior art; the exact
  finite-family synthesis here is not claimed to be new mathematics beyond
  standard birth–death/interacting-particle formulas. Details in
  `notes/spontaneous_organization/programs/F_statistical_team1.md`.
