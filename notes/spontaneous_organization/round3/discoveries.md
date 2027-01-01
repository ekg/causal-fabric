# Round 3 discoveries and open questions

## Findings

- **Finite-state extinction is structurally general, but lifetime laws are not
  universal.** A5/A7 give exact transient-block survival/QSD identities and
  certified small-model spectra; A6 gives an exact damage/renewal trichotomy by
  `gamma=alpha-beta` for declared count-renewal models. At `gamma=0` the exact
  mean carries the `1/lambda` factor: `E1(n)=(1/delta) sum_{j=1}^n
  lambda^{j-1}/j^alpha -> Li_alpha(lambda)/(delta lambda)` for `lambda<1`;
  `alpha=beta=0,delta=1,lambda=1/2` gives `2(1-2^{-n})->2`, not `1`. Critical
  transfer is restricted to full-occupancy boxes; a single finite seed at
  `lambda_c(Z)` dies a.s., and critical complete-graph scaling is single-seed
  `~(1/2)log n` vs full-occupancy `Theta(sqrt n)`. Finite `rho<1` still
  absorbs, so exponential finite lifetimes are metastability, not persistence.
- **Geometry is made and paid for in writes.** B1/B4/B6 show exact register
  formation/maintenance costs, writable-vs-blocked damage separation, and
  cases where geometry is idle under writable minimal damage; low diameter is
  either supplied free or paid in active registers. B4 separates potential
  graph, realized active-pathway hop metrics, and executable conduct-only
  operational accessibility: intact-pair witnesses report zero enabled conduct
  events (accessibility 0, not graph distance 1), and prevented/removed
  controls evaluate the same full six-kind event alphabet. B6's
  maintenance-capacity condition applies to non-full states `1<=k<=M-1`:
  interior `D(k)=1-pk-p^k` for `1<=k<M`; all non-full states have positive
  drift iff `(M-1)p+p^{M-1}<1` (~`p<1/(M-1)`); full occupancy always has
  `D(M)=1-pM-p^M-(1-p)^M<=-p^M<0`. The current "self-built" models still
  activate registers on supplied potential edges.
- **Blinded discovery produced honest negatives and measurement boundaries.**
  C6 out-of-sample n=7/8 finds the Round-2 DYN target rare (`320/5760`;
  `P_DYNAMIC_CORE=0/5936`) and definition-dependent; C7 finds an 18-feature
  1-NN reaches 129/132/132/129, refuting strong surface-feature impossibility,
  and reveals provenance leaks and duplicate train/query tables.
- **Necessity needs tautology-free operational tests.** D6 separates
  maintenance/self-enabling depth and source-SCC structure; the separation is
  enabled by damaged value 2 (distinct generation `0->1` and repair `2->1`
  rules), while raw reset `1->0` with shared events gives `SED=MD` in all 90
  single-input-guard MGR worlds (`n=2,3,4`); AND-guard seeding fails in `9/64`
  (`n=3`) and `1080/4096` (`n=4`). D7 gives nine tautology-free criteria and
  fake-core counterexamples.
- **Scheduler information is baseline-relative and trace subtleties are
  real.** E6 separates UE/US/UH laws and shows unbounded credit from reuse of
  accumulated state; E7 gives exact finite counterexamples separating GF,
  event/site and WF fairness across linearizations (W_GF2: 6 linearizations,
  2 GF-fair, 4 not), resolving Round-2 T7.
- **Infinite limits must be quantified explicitly.** F5 separates linear vs
  quadratic mean-field feedback thresholds; F6 gives L0-L5 distinctions and
  noncommuting finite/infinite limits with a self-generated-neighbourhood
  repair-closed example; F7 maps finite topology/quenched-disorder boundaries.
- **Independent foundations exist but remain exploratory.** H3 (RCR) and H4
  (TSF) give exact finite formulations (609 and 648 checks) with no priority
  or physical claim.
- **No positive rootless autonomous cumulative organization yet.** Round 3
  remains boundary/calibration plus definitional advances; the central
  question is open.

## Surprises

- Spectral convexity brackets (`minE <= 1/alpha <= maxE`) are often mistaken
  for sharp lifetime laws; finite absorption invalidates persistence readings.
- The Round-2 C4 dynamic target is out-of-sample rare, and simple surface
  features nearly determine C2 outcomes—both strongly constrain earlier
  narratives.
- Writable damage can make causal geometry operationally idle even when
  topological inequalities look necessary.
- The D6 `MD`/`SED` separation runs opposite to a simple "damaged value causes
  collapse" reading: damaged value 2 enables the separation, while raw reset
  `1->0` with shared events collapses it (`SED=MD` 90/90).
- Same costed world can be observer-identical while differing in maintenance
  cost; handled/potential/realized/effective geometry must be kept separate.

## Open questions / Round-4 priorities

1. Build one genuinely positive rootless costed self-built-link
   self-maintaining world with stochastic damage/repair, matched geometric and
   low-diameter fabrics, and prevented/removed controls.
2. Complete interrupted lanes: A3, E1, F4, G5, C5, B5, B7, D5, E5, G6
   note/verifier, G2 note, D7 verifier/README.
3. Prove transfer/limit-order theorems and pair each load-bearing Lean theorem
   with an explicit operational Python correspondence.
4. Re-observe C1/C4 blinded outcomes with preregistered multiplicity and
   finish representation-invariant blind-pair tests.
