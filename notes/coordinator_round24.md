# Coordinator ledger — Round 24 (post-audit remediation)

- Start: `causal-fabric` `f92944e`, `cadence-lean`
  `1c12b0aac19ad75ce3cd03a8bea42ab77ff62640` (hashed in round24_reconcile).
- Historical preservation: every pre-existing historical file (Rounds 1–23
  claims/manifests/results/audits, Round-23 adversarial audit, Round-17 spec
  snapshot, old root docs and tools) restored to `f92944e`; root `claims.tsv`
  byte-identical (5,655 rows).
- 14 Round-24 lanes: reconcile, foundations, flagship, graphs, higher_order,
  memory_rigidity, spatial_geometry, regularization_deadlines, cadence_bridge,
  nonshannon, causal_lab, sources, priority_time, adversarial_audit.
- Round-24 separate ledger: `claims_round24.tsv` 89 rows (77 lane claims + 12
  MM claims); `tools/build_claims_round24.py` regenerates it; top-level root
  historical ledger untouched.
- Pinned Mathlib-backed CausalOrganization: 13 nested modules in
  `NecessaryOrganizationMathlib/CausalOrganization/`; metadata in
  `causal_organization_metadata/`; new `tools/check_round24_lean.py` builds all
  targets, probes 66 public theorems, checks axioms/forbidden tokens/theorem map.
- New results: clock-free event/cut/frontier/residual/refinement semantics,
  `tau_U(F)` priority program with noncollapse/composition/memory distinctions,
  all-q collision upper bound and prime-power projective construction, weighted
  fractional graph obstruction/D=0 Orth_q/KG(6,2) separation, higher-order
  converse/binary MDS exactness/Smith delay, memory bounds/residual lower
  bounds/memoryless collapse, spatial/path/Rule-150 checks, deadline
  regularization profiles, binary 13/5 code, Table-6 and Appendix C copy
  certificates, 18-source ledger/novelty matrix, bounded exact lab.
- Qualifications: AIRR 759/298 conditional on classical Copy Lemma (Appendix C
  algebra independently verified); Cadence cross-toolchain contract interface
  not compiled import; composite-q/async/higher-order D>0/global minimality/
  geometry/regularization/copy-lemma primitives/exact nonlinear capacity open.
- No priority, physical-spacetime, biological or agency claim.
