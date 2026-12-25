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
- `round25_cadence_refinement`: actual Cadence step/run mirror and finite
  trace-to-event refinement; two-node message flow chain.
- `round25_sources`: 18 content-validated primary files rechecked and 8-row
  conservative Round-25 novelty matrix.
- `round25_adversarial_audit`: baseline/manifests, independent recomputations,
  claim/evidence/source scope, manuscript hygiene and discrepancy ledger.

Open frontiers are explicit: all-D operational saturation derivation in Lean,
suboptimal capacity-memory region, higher-D rigidity/stability, general
asynchronous capacity without common-source cut and full intrinsic geometry.
No priority, physical-spacetime, biological or agency claim is made.
