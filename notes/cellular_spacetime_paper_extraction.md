# Cellular-spacetime standalone paper — extraction plan, scope and deviations

Base integrated commit: `c90de8a` (Round-18 completion state, clean pushed
`origin/main`). This note records the scope extraction for
`manuscript_cellular_spacetime.md` (task `paper-scope-extraction`) and the
records for later integration tasks.

## Included material (all previously verified and audited)

- `round18_ca_spacetime` and `round18_ca_bridge_audit`: cyclic Rule-150
  inverse pair, complete labeled spectrum equality, exact intrinsic and
  fixed-layout costs, Model K bridge and its audit corrections (reversible
  linear scope narrowed to permutation shifts, `n>=5` distinct pairs,
  identity `tau=0`, sparse-offset `X_A` scope).
- `round18_ca_nonlinear`: deterministic nonlinear dependency-radius
  inequalities, local-unitary Klein orbit no-go, streaming-transducer lower
  bound, partitioned layer restrictions and bounded nonlinear spectra.
- `round18_ca_bridge`: Model K cost coordinates, dependence-radius bridge,
  all-`m` `N=2^m` family (`D_1=1 vs d-1`, `W_R_min=4N vs N^2`), corrected
  `P_60` leg-permutation example and full-window scope.
- `round18_ca_general`: unit duality `tau(p)=rev(p^{-1})`, exact finite unit
  census and exhaustive matched-spectrum census, layout-invariant
  `rho_circ`/`rho_span`, shared-layout no-go, Frobenius collapse.
- `round18_ca_analytic` and `round18_ca_intrinsic2`: intrinsic `Aff(Z_n)`
  calculus (`R^*`, `Omega^*`, range-capped depth, `Lambda`), `R_circ` versus
  `R_tw`, s-window inverse theorem (with HSMR2019 prior-art caveat), range-0/1
  classification, layout-wise uncertainty/non-subadditivity, dilation functor.
- `round18_ca_process2`: generalized odd-ball family `B_h` and exact cost
  vector `rho h vs k`, support/span/memory/communication, shared-layout no-go,
  non-subadditivity, powers, caps.
- `round18_ca_memory3`, `round18_ca_nonlinear3`, `round18_ca_nonlinear4`:
  Myhill–Nerode delay monotonicity, extreme-permutive formula, all-256 ECA
  distribution, left-permutive and two-offset composition laws, one-sided
  dilation asymmetry, four-cell-window exhaustive classification, all-width
  suffix-profile theorem, symmetric path/Fibonacci attainment law, threshold
  binomial formula, class-A `W+1` law, composition and obstruction registers.
- `round18_ca_2d`, `round18_ca_composition4`, `round18_ca_higherdim`:
  2D/d-dimensional dependency-cone bridge, product-ring transfer algebra,
  exact fixed-layout layered communication minimum for product masks,
  box-vs-axis inequality, code-duality matched spectra for every invertible
  symmetric GF(2) matrix, `Vol_aut>=|supp|`, layout/automorphism results,
  extensive cone versus communication scaling, repeated powers/Frobenius
  no-go, exact word-metric/composition defects and disjoint optimal layouts.
- `round18_ca_multirule`: radius-one unit semigroup `G_n=<S,P_n>`, word metric
  `D_1(S^sP_n^j)=j+|s|_n`, duality word gap, decimation cap/classification
  certified `n<=44`, intrinsic cost chains and layout conflicts.

## Deliberately excluded from this paper

- Tensor-coherent extraction, matrix-multiplication, algebraic group-basis,
  operator-system, spectral-point and moment-polytope campaigns (in
  `manuscript_round18.md`; they are separate programmes).
- Quantum/SR/physics, biological/agency, P-vs-NP/omega, completed-theory or
  priority claims.
- Unverified or unreferenced speculation about a universal characterization.
  The paper states exact determination/obstruction theorems for declared
  models and leaves the general characterization problem explicit.

## Deviations / clarifications to preserve

1. The motivating summary table uses the standard circular radius
   `rho(Q_n)=floor((n-1)/2)` and fixed-layout communication `n(2rho+1)`
   (`~n^2`). Layout-minimized `Omega_circ` has ratio `(2k+1)/3`, only linear
   in the ring side; the paper reports both and never conflates them.
2. Uncapped depth is 1 for every non-identity map (one wide layer); the
   `Omega(n)` depth separation is the range-capped nearest-neighbor
   (`R0=1`)/fixed-radius statement `D_R0(Q_n)>=ceil(rho(Q_n)/R0)`.
3. `n=4` has `P_4=Q_4`; distinct matched pairs require `n>=5`. The identity
   map has the empty `tau=0` presentation with `Omega_min=0`.
4. Global reversible-linear CA do not have zero gap (`N=8` Rule-150 masks
   131/109); only permutation shifts `S^s` have the shift-only zero-gap
   statement. Sparse-offset presentations violate the contiguous-arc `X_A`
   formula; it is scoped to full-window presentations.
5. Complete labeled spectra and local-unitary equivalence do not determine
   causal cost (code-duality/Hadamard pair), but this is not a claim that no
   boundary-derived or presentation-aware characterization exists. The exact
   one-layer law is via `dep(f)`; streaming memory is via Myhill–Nerode
   residual classes; layout-minimized costs use orbit minima; all general
   characterization claims remain explicitly scoped/open.
6. All bounded computations are finite certificates only; all-`n`/all-`d`
   statements rely on the analytical proofs in the cited lanes, not on finite
   enumeration.

## Provenance and companion manuscript separation

`manuscript_cellular_spacetime.md` is standalone and self-contained for the
declared classical CA models. `manuscript_round18.md` remains the broad
integrated research manuscript (coherent/tensor/MM/algebra/operator/moment
programmes plus CA); the standalone paper does not import claims from those
programmes and does not claim novelty over cited primary literature
(`HSMR2019`, `KARI2024`, `BEAURKARI2020`, `CVZ` only where spectral context
is invoked; exact source/provenance records remain in the corresponding
committed lane notes/results).

## Characterization follow-on added to standalone paper

`round18_ca_characterization` (R18CACH-01..09, 12/12 checks, 8 tests) is
included in the standalone paper's Section 7 as the determination/obstruction
ledger: cost-determination theorems for cyclic/d-dimensional models
(R18CACH-02), sharp boundary-only separation starting n>=7 with n=4/n=5
degenerate edges and labeled-slice separation caveat (R18CACH-03), exact
Myhill–Nerode small nonlinear counterexamples and formulas (R18CACH-04),
algebraic graph-code/tau/weight-not-preserved/support-orbit characterization
(R18CACH-05), and D1–D8/O1–O6/Q1–Q5 ledger (R18CACH-06). Independent audits
cover both the characterization lane and this standalone manuscript.
