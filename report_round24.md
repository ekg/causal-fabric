# Round-24 report — The geometry of necessary organization under causality

Starting snapshot: clean `f92944e`; audited `cadence-lean` snapshot
`1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`. All historical Rounds 1–23 files
(claims, manifests, Round-23 adversarial audit, Round-17 spec snapshot, old
manuscripts/docs) remain byte-identical to `f92944e`; Round-24 claims are a
separate top-level ledger `claims_round24.tsv` (14 lanes: 77 claims + 12 MM
claims = 89; historical `claims.tsv` remains 5,655 rows).

## Delivered lanes and key outputs

| Lane | Main exact output | Checks / claims |
|---|---|---|
| round24_reconcile | Cadence/causal snapshots, 10-row clock-invariance ledger, historical prefix preservation | 3 / 5 |
| round24_foundations | event orders, cuts/frontiers/boundary witness, relation distinctions, residuals, refinement, layering | 6 / 6 |
| round24_flagship | M_q(D)=(q+1)q^D prime-power exact + all-q collision upper, finite/infinite checks, q=6 scope, memoryless embedding | 4 / 6 |
| round24_graphs | weighted/fractional bound, exact D=0 Orth_q, KG(6,2) chi_f=3 vs chi=4 | 6 / 7 |
| round24_higher_order | generalized converse, binary MDS exact/non-sharpness, GF(4) bounds, Smith delay, chain-ring | 5 / 7 |
| round24_memory_rigidity | q^D/q^(2D)/q^(4D+2) bounds, residual q^D lower bounds, memoryless collapse, D=0 rigidity | 7 / 6 |
| round24_spatial_geometry | layout gap2, path burst counterexample, relay additivity, causal metric, Rule-150 | 5 / 7 |
| round24_regularization_deadlines | C5 collapse, burst/T_epsilon tables, identical asymptotics different T_epsilon, fixed-state gap | 5 / 6 |
| round24_cadence_bridge | Causal Lean interface/source audit and correspondence | 2 / 4 |
| round24_nonshannon | binary 13/5 code, Table-6 759/298 dual algebra, Appendix C copy certificates, bounded nonlinear frontier | 6 / 7 |
| round24_causal_lab | finite-window residual minimization, partition enumeration, collision profile, transfer matrix | 4 / 5 |
| round24_sources | 18 source records (7 fetched primary files + 11 metadata/search-bounded), 10-row conservative novelty matrix | 4 / 3 |
| round24_priority_time | tau_U(F) definition, atomic/decomposed noncollapse, composition/regularization, refinement/memory distinctions | 4 / 4 |
| round24_adversarial_audit | manifest/root-prefix hygiene, independent recomputations, clock/source scope, D-R24-01..04 ledger | 4 / 4 |

## Formal correspondence (pinned Mathlib-backed CausalOrganization)

`NecessaryOrganizationMathlib/CausalOrganization/` contains 13 modules:
CausalEvent, CausalDelay, CausalGraph, CausalMemory, CausalSpatial,
CausalRegularization, CausalCommitment, CausalCadenceBridge, CausalBinaryCode,
CausalPriority, CausalProjective, CausalGraphDefs, CausalHigherOrder.
`tools/check_round24_lean.py` builds all 13 targets, probes 65 public theorems
with `#print axioms`, rejects forbidden tokens/imports, and verifies
theorem-map/claim correspondence in
`proofs/lean_mathlib/causal_organization_metadata/`. The old Round-22/23
Mathlib project and its checker remain byte-identical to `f92944e`.

## Verification snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` passes with zero failures
(4,768 tests across 413 files); old Mathlib-free checker 180 probes PASS; old
Round-22/23 Mathlib checker 9/9 PASS; new Causal Lean checker 13 modules/65
theorems PASS; `tools/check_round24_all.py` PASS (14 lane manifests, 89 claims,
root historical 5,655 rows byte-preserved); `tools/verify_round24_manifests.py`
PASS; all historical manifests verified. Historical files/audit logic were
restored from `f92944e`; no historical audit semantic rule was rewritten.

## Audit remediation record

- Priority theorem program added (`round24_priority_time` + `CausalPriority`) with
  admissibility definition, tau noncollapse, composition/regularization,
  refinement/memory distinctions and explicit open statuses.
- Lean missing modules added: CausalProjective (D=0 exact pair recovery +
  general truncated-family cardinality), CausalGraphDefs (finite graph,
  independent/alpha/fractional-chromatic and Orth partitions), CausalHigherOrder
  (k=2 bound reduction + binary k=3,m=4 code), CausalPriority; CausalBinaryCode
  extended for decoder identity/interference-killing checks.
- Non-Shannon front: Appendix C Tables 11–16 certificates parsed from fetched
  PDF and exact-algebra verified; Table-6 dual algebra exact; bounded integer
  nonlinear frontier t=1..12 recorded; Copy Lemma cited as classical theorem.
- Sources expanded to 18 records/7 fetched primary files with byte/quote hashes,
  theorem labels and explicit unfetched caveats; conservative novelty matrix.
- Historical preservation: restored all pre-existing historical files to
  `f92944e`; root historical `claims.tsv` remains byte-identical; Round-24
  claims separate; no historical audit logic/test rewritten.
- Deliverables expanded: standalone `manuscript_round24.md` with proofs,
  statements, status ledger and bibliography; revised foundational edition
  `manuscript_necessary_organization_round24.md`; updated coordinator ledger.
-- All central claims exact/Lean-checked; bounded checks never promoted to
asymptotic claims. Open frontiers: composite-q/async exact law, general graph
invariant, higher-order D>0 exactness, global memory minimality, universal
geometry/regularization, copy-lemma from-scratch formalization, exact nonlinear
capacities. No priority/physical-spacetime/biology/agency claim.
