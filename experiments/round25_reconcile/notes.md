# Round-25 reconciliation and D=1 errata

Starting baseline is clean approved Round-24 commit
`e45ff97f39b4ff9ec834b7b3e86499b1cf9c1bc4`; root `claims.tsv` remains
byte-identical (5,655 historical rows).  The audited `cadence-lean` snapshot is
commit `1c12b0aac19ad75ce3cd03a8bea42ab77ff62640`; actual `Recursion.lean`,
`Now.lean`, `Arrow.lean` and network modules are hashed and their operational
definitions are read for the Round-25 refinement.

The Round-24 D=1 note mistake is recorded in `errata.md`: for D=1 the second
projective family contains all q constant field elements b, not only b=0, and
the common memory remains `q^(2D)=q^2`.  The historical Round-24 ledger is
preserved.


Round-25 also vendors eight actual Cadence core Lean files under `proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CadenceVendor/` (Basic, Bound, Chain, Recursion, Interrogation, Falsify, Spec.BoundDynamics, Network.TwoNode), byte-for-byte except adapted module import prefixes; both original and local hashes plus reverse-import check are recorded in `results.json` and the manifest.
