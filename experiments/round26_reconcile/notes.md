# Round-26 reconciliation and vacuity remediation

Baseline: clean approved Round-25 commit `d025a7b`; root `claims.tsv` remains
byte-identical.  The historical `Round25/CausalTimeVarying.lean` file is
preserved unchanged as a recorded counterexample.  Its `PhasedCausalEncoder`
combines a finite state space with a strictly increasing phase counter and is
formally shown empty for every nonempty source alphabet in
`Round26/CausalTimeVaryingRemediation.lean` (`phasedCausalEncoder_impossible`).
All Round-25 declarations depending on that empty structure are explicitly
listed as vacuous.  The replacement `ReachableSliceEncoder` has an unrestricted
state type, finite phase slices, derived phase advancing per step, an explicit
inhabited example, a saturated binary D=0 example, a lifted saturated projective
D=1 example, and the genuine phase-D slice lower bound
`reachableSlice_memory_lower_bound`.
