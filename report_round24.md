# Round-24 report — The geometry of necessary organization under causality

Starting snapshot: clean `f92944e`; audited `cadence-lean` snapshot
`1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`. All historical Rounds 1–23 files
(claims, manifests, Round-23 adversarial audit, Round-17 spec snapshot, old
manuscripts/docs) remain byte-identical to `f92944e`; Round-24 claims are a
separate top-level ledger `claims_round24.tsv` (14 lanes: 85 claims + 12 MM
claims = 97; historical `claims.tsv` remains 5,655 rows).

## Delivered lanes and key outputs

| Lane | Main exact output | Checks / claims |
|---|---|---|
| round24_reconcile | Cadence/causal snapshots, 10-row clock-invariance ledger, historical prefix preservation | 3 / 5 |
| round24_foundations | event orders, cuts/frontiers/boundary witness, relation distinctions, residuals, refinement, layering | 6 / 6 |
| round24_flagship | M_q(D)=(q+1)q^D prime-power exact + all-q collision upper, finite/infinite checks, q=6 scope, memoryless embedding | 4 / 6 |
| round24_graphs | weighted/fractional bound, exact D=0 Orth_q, KG(6,2), Grötzsch/W5 exact separations | 7 / 9 |
| round24_higher_order | generalized converse, binary MDS exact/non-sharpness, memory-1 F2[z] bounds (GF4 block claim refuted), Smith delay, chain-ring | 5 / 8 |
| round24_memory_rigidity | q^D/q^(2D)/q^(4D+2) bounds, residual q^D lower bounds, memoryless collapse, D=0 rigidity | 7 / 6 |
| round24_spatial_geometry | layout gap2, path burst counterexample, relay additivity, causal metric, Rule-150 | 5 / 7 |
| round24_regularization_deadlines | C5 collapse, burst/T_epsilon tables, identical asymptotics different T_epsilon, fixed-state gap | 5 / 6 |
| round24_cadence_bridge | Causal Lean interface/source audit and correspondence | 2 / 4 |
| round24_nonshannon | binary 13/5 code, Table-6 759/298 dual algebra, Appendix C copy certificates, bounded nonlinear frontier plus linear-column/DSATUR/deletion searches | 6 / 7 |
| round24_causal_lab | residual minimization, partition enumeration, collision profile, transfer matrix, projective decoder grid, graph/higher-order, SAT certificates, realizability hierarchy | 8 / 8 |
| round24_sources | 18 fetched primary PDF/HTML/local-snapshot records with content-validated quotes/titles and 10-row conservative novelty matrix | 4 / 3 |
| round24_priority_time | tau_U(F) definition, atomic/decomposed noncollapse, composition/regularization, refinement/memory distinctions | 4 / 4 |
| round24_adversarial_audit | manifest/root-prefix hygiene, independent recomputations, clock/source scope, source/historical content audit, contract/lab/search audit, Lean/manuscript audit, third–fifth-audit consistency, D-R24-01..08 ledger | 10 / 6 |

## Formal correspondence (pinned Mathlib-backed CausalOrganization)

`NecessaryOrganizationMathlib/CausalOrganization/` contains 13 modules:
CausalEvent, CausalDelay, CausalGraph, CausalMemory, CausalSpatial,
CausalRegularization, CausalCommitment, CausalCadenceBridge, CausalBinaryCode,
CausalPriority, CausalProjective, CausalGraphDefs, CausalHigherOrder.
`tools/check_round24_lean.py` builds all 13 targets, probes 78 public theorems
with `#print axioms`, rejects forbidden tokens/imports, and verifies
theorem-map/claim correspondence in
`proofs/lean_mathlib/causal_organization_metadata/`. The old Round-22/23
Mathlib project and its checker remain byte-identical to `f92944e`.

## Verification snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` passes with zero failures
(4,775 tests across 415 files); old Mathlib-free checker 180 probes PASS; old
Round-22/23 Mathlib checker 9/9 PASS; new Causal Lean checker 13 modules/78
theorems PASS; `tools/check_round24_all.py` PASS (14 lane manifests, 97 claims,
root historical 5,655 rows byte-preserved); `tools/verify_round24_manifests.py`
PASS; all historical manifests verified. Historical files/audit logic were
restored from `f92944e`; no historical audit semantic rule was rewritten.

## Audit remediation record

- Priority theorem program added (`round24_priority_time` + `CausalPriority`) with
  admissibility definition, tau noncollapse, composition/regularization,
  refinement/memory distinctions and explicit open statuses.
- Lean modules strengthened: CausalProjective proves D=0 exact pair recovery,
  general truncated-family cardinality q^(D+1)+q^D=(q+1)q^D, nonzero truncated
  determinant and the all-D formal-power-series causal inverse identity
  C(z)M(z)=z^k I with k<=D (combined exact-construction theorem); CausalGraphDefs
  defines finite graphs/independence/Orth partitions and links weighted ratios;
  CausalGraph proves graph-parameterized weighted bound; CausalHigherOrder proves
  k=2 reduction, binary k=3,m=4 code and non-sharpness 4<14/3; CausalPriority
  proves tau witness/order-characterization/universal lower bound; CausalBinaryCode
  kernel-checks decoder identities/interference killing.
- Non-Shannon front: Appendix C Tables 11–16 certificates parsed from fetched
  PDF and exact-algebra verified; Table-6 dual algebra exact; bounded integer
  frontier t=1..12 plus symmetry-reduced linear-column search (H=1,2 exhausted
  infeasible; H=3 feasible), completed DSATUR nonlinear 4-color search on the
  exact 2048-state confusion graph, and exhaustive 13-coordinate deletion check;
  Copy Lemma cited as classical theorem; committed PDF path replaces any /tmp
  dependency.
- Sources expanded to 18 independently fetched primary PDF/HTML/local-snapshot
  records (17 PDF/HTML + Cadence snapshot) with byte hashes, content-validated
  quote substrings/title tokens, theorem labels and caveats; corrected Gürpınar–
  Romashchenko to arXiv:1901.07476; conservative novelty matrix; no synthetic
  metadata-only quotes remain.
- Historical preservation: all historical claims/manifests/audits/documents
  tracked at `f92944e` remain byte-identical; root `claims.tsv` byte-preserved;
  Round-24 claims separate; new Round-24 tests live in `round24_tests/` so the
  historical snapshot test counts are unchanged; only the test-runner tool is
  extended to discover them, while `tools/reproduce.sh` itself is preserved and
  the quick pytest suite invokes all Round-24 checkers.
- Deliverables: `manuscript_round24.md` and standalone integrated edition
  `manuscript_necessary_organization_round24.md` carry proofs, statements,
  status map and bibliography without internal management language; coordinator
  ledger updated; adversarial audit checks sources, historical preservation,
  contract/lab/search coverage and manuscript hygiene.
-- All central claims exact/Lean-checked; bounded checks never promoted to
asymptotic claims. Open frontiers: composite-q/async exact law, general graph
invariant, higher-order D>0 exactness, global memory minimality, universal
geometry/regularization, copy-lemma from-scratch formalization, exact nonlinear
capacities. No priority/physical-spacetime/biology/agency claim.
