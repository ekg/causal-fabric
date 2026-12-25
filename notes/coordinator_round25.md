# Round-25 coordination notes

Baseline `e45ff97` and all Rounds 1-24 artifacts preserved.  Round-25 material
is separate (`experiments/round25_*`, `round25_tests/`, `claims_round25.tsv`,
Round-25 manuscripts).  Key result: memory lower bound `S>=q^(2D)` at maximum
capacity from saturation equality and history-state injection; construction
attains `q^(2D)`, giving `S_min=q^(2D)` and `M=(q+1)sqrt(S_min)`.  D=1 note
error corrected by erratum.  Cadence operational trace refinement delivered; general asynchronous capacity
and suboptimal resource region were initially open and are resolved for the
declared scopes in wave 10 (see below).


Updated audit remediation: all-D Lean general memory lower bound and operational pair-decoder semantics added in
`CausalOperationalGeneral.lean` (from exact-one collision + output surjectivity), run pass/event trace theorem added in CausalCadenceOperational,
first-class/second-class resource families and finite-prefix hierarchy checks
added, network intrinsic duration/distance/simultaneity and scalable k! order
channel family added, new Shannon 1948 primary web retrieval plus DOI/version
fields, requirement status matrix R25REQ-01..12, and non-vacuous Cadence
clock-field/channel checks. Historical open rows were retained during earlier waves; current status is
recorded in `experiments/round25_adversarial_audit/claims.tsv` and wave 10 below.

Cadence bridge further extended in wave 5: CausalEvent prefix cuts/frontiers, CausalCommitment contract chain and residual equivalence laws kernel-checked in CausalCadenceOperational, with run/passEvents correspondence and non-vacuous Python cut/residual checks.

Source ledger expanded to 21 records with two additional fetched Myhill-Nerode lecture-note PDFs; cut-residual characterization and Lean state-injectivity theorem added.

[Historical wave 7; superseded] End-to-end Lean collision/saturation/decoder/memory theorem added in CausalOperationalCollision.lean (then 103 declarations/5 modules); time-varying then qualified. Report counts corrected at that time to 21 primary sources and 5 modules/103 declarations.

[Historical wave 8; superseded] Vendored and compiled eight actual Cadence core Lean modules, added direct kernel bridge theorems; then 116 declarations, 17 statement correspondences, 52 manifest hashes. Time-varying then qualified.

Round-25 wave 10: completed projective subfamily Pareto region, equality state-rigidity, private/local memory, scalable GF synthesis, nonlinear/time-varying labs, general geometry/charged observation/cut-residual network theory, crossdomain matroid/tensor/distributed/regulation/universal tradeoffs, phased time-varying Lean and actual Cadence send-before-receive payload partial-order theorem; 7 Lean modules, 131 declarations, 24 statement correspondences; 26 primary sources and 13-row novelty matrix.

Round-25 wave 12: added end-to-end Lean finite-field projective operational encoder/decoder construction (CausalProjectiveOperational) proving Decodes/PairWordDecoder, q^(2D) state count, memory attainment and inverse-identity bridge; addressed post-audit stale statements and hardcoded checks; 8 Lean modules, 158 declarations, 27 statement correspondences.

Round-25 wave 12 final: genuine finite-field projective operational Lean encoder/decoder construction added (`CausalProjectiveOperational`) with 159 total Round-25 declarations/28 statement correspondences; all stale contradictions remediated; 67-claim union and 61 manifests verified.

Post-remediation independent wave-12 reviewer audit saved in notes/independent_round25_wave12_audit.md with no mandatory blockers; residual P1/P2 evidence-strengthening/wording items addressed and recorded; final round25_tests 16 passed, 61 manifest hashes, 8 Lean modules/159 declarations/28 statement correspondences, 4,791 quick tests/423 files.
