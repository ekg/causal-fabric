# Round-25 coordination notes

Baseline `e45ff97` and all Rounds 1-24 artifacts preserved.  Round-25 material
is separate (`experiments/round25_*`, `round25_tests/`, `claims_round25.tsv`,
Round-25 manuscripts).  Key result: memory lower bound `S>=q^(2D)` at maximum
capacity from saturation equality and history-state injection; construction
attains `q^(2D)`, giving `S_min=q^(2D)` and `M=(q+1)sqrt(S_min)`.  D=1 note
error corrected by erratum.  Cadence operational trace refinement delivered;
general asynchronous capacity and suboptimal resource region preserved as open.


Updated audit remediation: all-D Lean general memory lower bound and operational pair-decoder semantics added in
`CausalOperationalGeneral.lean` (from exact-one collision + output surjectivity), run pass/event trace theorem added in CausalCadenceOperational,
first-class/second-class resource families and finite-prefix hierarchy checks
added, network intrinsic duration/distance/simultaneity and scalable k! order
channel family added, new Shannon 1948 primary web retrieval plus DOI/version
fields, requirement status matrix R25REQ-01..12, and non-vacuous Cadence
clock-field/channel checks. Open/qualified rows are retained honestly.

Cadence bridge further extended in wave 5: CausalEvent prefix cuts/frontiers, CausalCommitment contract chain and residual equivalence laws kernel-checked in CausalCadenceOperational, with run/passEvents correspondence and non-vacuous Python cut/residual checks.

Source ledger expanded to 21 records with two additional fetched Myhill-Nerode lecture-note PDFs; cut-residual characterization and Lean state-injectivity theorem added.

End-to-end Lean collision/saturation/decoder/memory theorem added in CausalOperationalCollision.lean (103 total declarations across 5 Round-25 modules); time-homogeneous fixed step/out model is formalized, time-varying remains qualified. Report counts corrected to 21 primary sources and 5 modules/103 declarations.

Round-25 wave 8: vendored and compiled eight actual Cadence core Lean modules, added direct kernel bridge theorems for Cadence.step/run, Node.commit/Schedule message consumption, CausalEvent cuts/frontiers, CommitmentContract chains and residual equivalence; theorem count 116, statement correspondences 17, manifest hashes 52. Time-varying Lean structure remains qualified.
