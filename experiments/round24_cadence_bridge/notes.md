# Round-24 Cadence bridge and causal-organization Lean library audit

This lane audits the Lean interface extracted from the pinned `~/cadence-lean`
snapshot and maintained in `proofs/lean_mathlib/NecessaryOrganizationMathlib/`.
It records source hashes and checks the required declarations and metadata.

## Verified interface

- `CausalEvent.lean`: event partial orders, downset cuts (closed under union and
  intersection), maximal-frontier antichain, non-antichain boundary-source
  witness, local execution pass counts, refinement reachability preservation,
  layering and finite residual equivalence.
- `CausalCommitment.lean`: `CommitmentContract` has local state, a strict
  `next`, and derived `passCount` with `passCount(next s)=passCount s+1`; `runN`
  advances pass count by exactly `n`; finite commitment chains embed in path
  causal orders.
- `CausalCadenceBridge.lean`: `CadenceNodeModel` mirrors the audited Cadence
  local-recursion present contract without a clock field; message flows have
  send causally before receive and causal reversal is impossible;
  `AsyncCompatibility` is a family of message flows on one event structure;
  `pathLayering` recovers a synchronous coordinate for the finite path order.
- `CausalSpatial`, `CausalMemory`, `CausalDelay`, `CausalGraph`,
  `CausalRegularization`: the remaining causal-organization library modules
  used by Round 24.

## Honest scope / toolchain boundary

`cadence-lean` is pinned to `leanprover/lean4:v4.35.0-rc21`, while
`proofs/lean_mathlib` is pinned to `v4.37.1` and Mathlib commit
`58f6e1ab...`; direct cross-toolchain import was therefore not attempted.
Instead, `round24_reconcile` and this lane hash the audited Cadence source files
and this lane verifies the extracted Lean contract/declarations and metadata.
This is an explicit audited interface, not a claim of importing the other
project's compiled oleans. No forbidden proof tokens occur in the interface
sources; the Mathlib checker probes every public theorem and records the axiom
footprint.
