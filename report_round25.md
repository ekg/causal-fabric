# Round-25 report — causality, memory, networks and Cadence refinement

Starting baseline: clean approved Round-24 commit `e45ff97`, cadence-lean
snapshot `1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`.

Delivered six research experiment lanes and one adversarial audit lane:
- `round25_reconcile`: baseline/history preservation, Cadence hashes/source
  alignment, D=1 errata (second class has all q constants b in F_q).
- `round25_memory`: saturation equality checks, finite-state construction and
  decoder endpoint checks, D=0/memoryless rigidity, resource table and memory
  theorem proof/claims (`S_min=q^(2D)`, `M=(q+1)sqrt(S_min)` at equality).
- `round25_networks`: commutation/refinement invariance, observable channel
  charging (hidden order bit), no-common-source network example and conditional
  causal-cut calibration.
- `round25_cadence_refinement`: vendored actual Cadence core modules (Basic, Bound, Chain, Recursion, Interrogation, Falsify, Spec.BoundDynamics, Network.TwoNode) compiled in-project; kernel-checked bridge from actual step/run, Node.commit and Schedule consumption to event/cut/frontier, commitment, residual and send-before-receive payload semantics; finite trace-to-event checks.
- `round25_crossdomain`: exact linear-matroid rank connection, orthogonal-array tensor flattening ranks, distributed cut communication bound, declared delay-D tracking regulator state accounting, universal resource tradeoffs and symmetry-reduced partition search.
- `round25_sources`: 26 content-validated primary records (including newly fetched Shannon 1948, two Myhill-Nerode notes, matroid notes, Latin-square/OA notes, tensor-rank survey, distributed functional-compression paper and delayed causal state-estimation paper) and 13-row conservative Round-25 novelty matrix with URLs/theorem labels/support scope.
- `round25_adversarial_audit`: baseline/manifests, independent recomputations
  (Pareto q=2 D=1, diamond geometry, partition clique certificates, D=1
  saturation), claim/evidence/source scope, manuscript hygiene and computed
  discrepancy ledger.  A fresh independent reviewer audit report and
  remediation record are saved in `notes/independent_round25_wave10_audit.md`;
  a post-remediation independent wave-12 audit (no mandatory blockers) and
  coordinator remediation record are saved in `notes/independent_round25_wave12_audit.md`.

Open research directions are explicit: arbitrary nonlinear encoder
classification beyond the declared projective class/grids, infinite-trace
liveness/fairness, a separate Lake-package Cadence dependency and non-vendored
Cadence network modules, and broader cross-domain/asymptotic questions.  The
declared resource-region, network cut-residual, charged-observation, geometry,
time-varying Lean and cross-domain deliverables are developed and checked.
No priority, physical-spacetime, biological or agency claim is made.


## Verification snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` passes with zero failures
(4,791 pytest tests across 423 files); old Mathlib-free checker 180 probes PASS;
Round-24 checkers/manifests PASS; Round-25 end-to-end operational projective Lean module `CausalProjectiveOperational` plus `check_all`, `verify_manifests`
(61 hashes) and Lean checker (8 modules, 159 public declarations, 28 statement-token
correspondences, vendored actual Cadence modules compiled, allowed axioms only) PASS. The separate Round-25 claim ledger
includes explicit requirement-status rows R25REQ-01..12; all
Lean metadata and experiment claims are included; root `claims.tsv`
remains byte-identical to `e45ff97` (5,655 rows). Only test-runner discovery
tooling (`tools/run_tests_parallel.py`) differs from the baseline; no historical
Round 1-24 artifact is modified.
