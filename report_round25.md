# Round-25 report — causality, memory, networks and Cadence refinement

Starting baseline: clean approved Round-24 commit `e45ff97`, cadence-lean
snapshot `1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`.

Delivered five research experiment lanes and one adversarial audit lane:
- `round25_reconcile`: baseline/history preservation, Cadence hashes/source
  alignment, D=1 errata (second class has all q constants b in F_q).
- `round25_memory`: saturation equality checks, finite-state construction and
  decoder endpoint checks, D=0/memoryless rigidity, resource table and memory
  theorem proof/claims (`S_min=q^(2D)`, `M=(q+1)sqrt(S_min)` at equality).
- `round25_networks`: commutation/refinement invariance, observable channel
  charging (hidden order bit), no-common-source network example and conditional
  causal-cut calibration.
- `round25_cadence_refinement`: vendored actual Cadence core modules (Basic, Bound, Chain, Recursion, Interrogation, Falsify, Spec.BoundDynamics, Network.TwoNode) compiled in-project; kernel-checked bridge from actual step/run, Node.commit and Schedule consumption to event/cut/frontier, commitment and residual semantics; finite trace-to-event checks.
- `round25_sources`: 21 content-validated primary files (including newly fetched Shannon 1948 PDF and two Myhill-Nerode lecture-note PDFs with URLs/versions) and 8-row conservative Round-25 novelty matrix with URLs/theorem labels.
- `round25_adversarial_audit`: baseline/manifests, independent recomputations,
  claim/evidence/source scope, manuscript hygiene and discrepancy ledger.

Open frontiers are explicit: time-varying Lean operational structure, separate Lake-package Cadence dependency and non-vendored Cadence network modules,
suboptimal capacity-memory region, higher-D rigidity/stability, general
asynchronous capacity without common-source cut and full intrinsic geometry.
No priority, physical-spacetime, biological or agency claim is made.


## Verification snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` passes with zero failures
(4,787 pytest tests across 422 files); old Mathlib-free checker 180 probes PASS;
Round-24 checkers/manifests PASS; Round-25 `check_all`, `verify_manifests`
(52 hashes) and Lean checker (5 modules, 116 public declarations, 17 statement-token
correspondences, vendored actual Cadence modules compiled, allowed axioms only) PASS. The separate Round-25 claim ledger
includes explicit requirement-status rows R25REQ-01..12; all
Lean metadata and experiment claims are included; root `claims.tsv`
remains byte-identical to `e45ff97` (5,655 rows). Only test-runner discovery
tooling (`tools/run_tests_parallel.py`) differs from the baseline; no historical
Round 1-24 artifact is modified.
