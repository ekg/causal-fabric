# Round-25 Cadence operational refinement

We read and hash the actual pinned `cadence-lean` modules at commit
`1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`, including `Cadence/Recursion.lean`
(`Env`, `PassObs`, `RState`, `termTest`, `step`, `run`), `Now.lean`, `Arrow.lean`
and the two-node network fragments.

`core.py` mirrors the actual `step` and `run` equations and refines an executed
run trace into a finite causal event structure: pass events form a local chain,
each event records its pre/post pass count derived from local position, the
terminal branch is an event at the end of the chain, and no event contains a
time/clock field.  This is a substantive refinement of the operational `step`
equation, not merely a field asserting `n := n+1`.  The two-node fragment maps
send/receive flows to strict prerequisite edges with send before receive.

The Lean module `CausalCadenceOperational.lean` in Round25 now imports
byte-for-byte vendored copies of eight actual `cadence-lean` core modules
(Basic, Bound, Chain, Recursion, Interrogation, Falsify, Spec.BoundDynamics and
Network.TwoNode), with only module import prefixes adapted and source/local
hashes recorded in the reconciliation manifest.  It proves kernel-checked
bridge theorems directly about actual `Cadence.step`/`Cadence.run`,
`Cadence.Network.Node.commit` and `Cadence.Network.Schedule`: mirror-to-actual
step alignment, actual pass-event traces/run pass-count equality, CausalEvent
prefix cuts/frontiers, CausalCommitment contract chains, residual equivalence
laws, and concrete sender-message production/consumption with independent
termination.  The separate Lake-package dependency and other Cadence network
modules remain unimported and are not claimed.
