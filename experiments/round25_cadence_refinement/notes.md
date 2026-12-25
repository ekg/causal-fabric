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

The Lean module `CausalCadenceOperational.lean` in Round25 mirrors the pinned
operational definitions and proves local advance, deadline firing, run-pass
bounds and event-chain refinement in-project.  Direct cross-toolchain import is
not claimed because Cadence uses Lean `v4.35.0-rc21` while this project pins
`v4.37.1`; source hashes and exact equation alignment are recorded.
