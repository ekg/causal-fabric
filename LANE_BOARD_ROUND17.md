# Round-17 lane board (`my00tti9-z7em1j`)

All lanes obey `ROUND17_BRIEF.md`, use exact arithmetic, own only listed paths,
commit on their isolated worktree branch, and report branch/commit/tests/
results/gaps/open risks. Claim prefixes map to `tools/build_claims.py`; lane
manifests are checked by `tools/verify_manifests.py::verify_round17`; waves are
in `tools/reproduce.sh --full`.

## Wave 1 (corrections + central constructions + main directions)

| lane | owned paths | claim prefix | core charge |
|---|---|---|---|
| `foundations` | `experiments/round17_foundations/`, `tests/test_round17_foundations.py` | `R17FOUND-` | Complete/correct Round 16: verify/refute Conjecture F proposed proof step-by-step, minimum-support identity proof, weakest hypotheses, higher-dimensional/planar-subspace status, convex-valuation/mixed-volume/cosine novelty; correct `d=25` overclaim (only sufficient inequality; actual threshold incl d=3), entropy `U_2=(1/3,2/3)` ~0.918296<1 bit and normalization audit, functional-classification/signed-Radon hypotheses; exact checks and corrected claims/report notes |
| `diagonal` | `experiments/round17_diagonal/`, `tests/test_round17_diagonal.py` | `R17DIAG-` | Audit `D_d=√(d-1)|000>+√2 Σ|jjj>` vs `U_d`: one-party Gram `diag(d-1,2,…,2)`, complete labeled bipartition spectra, local GL equivalence `D_d↔Y_d`, price monotonicity `P(D_d)=P(Y_d)`, strict Euclidean separation where Round-16 proof applies (for d≥25 sufficient inequality; actual threshold open), field/preorder/existence hypotheses, local-filtering loophole, lower bound/actual threshold investigation incl d=3, conditional statuses explicit |
| `balanced` | `experiments/round17_balanced/`, `tests/test_round17_balanced.py` | `R17BAL-` | Balanced representatives `ρ_i=I/d_i` (GIT/Kempf–Ness/moment polytopes); complete locally filtered spectral regions `M(T)` and marginal projections; regularized tensor-power spectral regions and asymptotic-spectrum elements determined by them; exact low-dimensional examples/counterexamples or determination/impossibility theorems under named hypotheses |
| `cw` | `experiments/round17_cw/`, `tests/test_round17_cw.py` | `R17CW-` | Small Coppersmith–Winograd tensor theory: identify exact `U_d` equivalence, rank/border rank/asymptotic rank/subrank, tightness/support/quantum/laser method, balanced d=3, ordinary-sum bound tightness/improvement, exact small-case certificates, literature comparison |
| `stabilizer` | `experiments/round17_stabilizer/`, `tests/test_round17_stabilizer.py` | `R17STAB-` | Graph/CSS/linear-code/matroid/perfect/holographic/stabilizer tensors: matching complete labeled cut spectra, flat stabilizer spectrum rank equivalence, cut-collapse beyond shared-label products (proof or minimal counterexample), exact certificates |
| `isospectral` | `experiments/round17_isospectral/`, `tests/test_round17_isospectral.py` | `R17ISO-` | Genuinely connected four-or-more-party isospectral families with all labeled nontrivial cuts matched and no product padding; AME/Latin/orthogonal array/design/group tensor/continuous deformation constructions; exact spectral/rank/restriction data |
| `functionals` | `experiments/round17_functionals/`, `tests/test_round17_functionals.py` | `R17FUNC-` | New geometric spectral functionals/determination/impossibility theory beyond bipartite data: axiom checks (additivity/multiplicativity/normalization/monotonicity), convex duality/separation, hierarchy beyond bipartite entanglement, logarithmic prices vs exponentiated functionals, proofs or rigorous obstructions |
| `inverse` | `experiments/round17_inverse/`, `tests/test_round17_inverse.py` | `R17INV-` | Inverse computational geometry: lower bounds on spatial dimension/interaction range/communication volume/congestion/depth/spacetime volume/memory/bond resources from tensor data; rigorous comparisons to cut/treewidth/branchwidth/matroid/communication/tensor-network baselines; proofs/counterexamples under declared models |
| `ca` | `experiments/round17_ca/`, `tests/test_round17_ca.py` | `R17CA-` | Analytic infinite CA-spacetime families with matched complete cut spectra and differing realization geometries; temporal blocking/spatial coarse-graining/frame change/boundary port regrouping/composition/reversible-irreversible dynamics; exact rule/boundary/readout/gauge and causal resource bridge or obstruction |
| `source` | `sources/round17_claims.tsv`, `sources/round17_sources.md`, `sources/round17_findings.md` | `R17SOURCE-` | Primary/current source audit (web_search/fetch_content): OpenAI tensor-geometry papers, nine-fourths, arithmetic/adelic, Strassen/CVZ/support functionals, entanglement polytopes/GIT, small Coppersmith–Winograd, stabilizer/graph-state cut-rank, convex valuation/mixed volumes, post-publication corrections/negative results; exact versions/URLs/theorem numbers/hypotheses and novelty audit |

## Wave 2 (after Wave-1 results)

| lane | owned paths | claim prefix | core charge |
|---|---|---|---|
| `lean17` | `proofs/lean/Round17.lean`, `proofs/lean/round17/`, `tests/test_round17_lean.py` | `R17LEAN-` | Mathlib-free Lean core of decisive Round-17 definitions/lemmas/theorems (Conjecture F proof, D_d/U_d spectral equality and price separation conditional identities, supported finite-model results); no sorry/admit; exact scope/conditionality |
| `adv` | `experiments/round17_adv/`, `tests/test_round17_adv.py` | `R17ADV-` | Fresh non-importing adversarial proof/counterexample audit of all Wave-1 lanes; exact verdicts/field checks/discrepancies/refutations; no-substitution and simplest-established-mathematics explanation; preserve negative/conditional findings |
| `spec_adv` | `experiments/round17_spec_adv/`, `tests/test_round17_spec_adv.py` | `R17SPEC-` | Convention/axiom/field/quantifier/caps/asymptotic/overclaim/schema audit; cross-lane reconciliation; exact contract violations vs hygiene deviations; post-repair re-audit |

## Integration rules

- Merge lane branches in owned-path order; no overlapping paths; resolve any
  cross-lane qualification in coordinator notes/report.
- Rebuild `claims.tsv` (`python3 tools/build_claims.py`), verify manifests
  (`python3 tools/verify_manifests.py`, `round17_hashes`), run lane tests and
  `bash tools/reproduce.sh --quick`.
- Add `Round17` to `proofs/lean/lakefile.toml` only after Lean lane review.
- Update `report_round17.md`, `GOAL_SPEC.md` G12, `ASSUMPTIONS.md`,
  `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`,
  `notes/coordinator_round17.md`; preserve every Round-16 and prior report.
