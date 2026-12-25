# Coordinator ledger — Round 23

- Starting snapshot: clean `512b0ec`; historical Rounds 1–22 claims (5,612 root
  rows), manifests, audits and docs preserved unchanged.
- Round-23 lanes (8): `round23_foundations`, `round23_characterization`,
  `round23_separation`, `round23_separation_audit`, `round23_calibration`,
  `round23_sources`, `round23_solvers`, `round23_adversarial_audit`.
- New Lean module: `proofs/lean_mathlib/NecessaryOrganizationMathlib/Round23.lean`
  (unconditional distributed XOR all-t 2t vs t; exact ZY conditional-entropy
  certificate 11H-28 from explicit Shannon/decoder/ZY-hypothesis profile).
- Claims: `claims_round23.tsv` has 34 merged lane claims (all new lanes; root
  historical `claims.tsv` left at 5,612 rows to preserve prior hashes/snapshots).
- Central result: explicit 11-message index-coding family with Shannon relaxation
  witness 5/2, exact Zhang–Yeung lower 28/11, explicit clique-cover upper 3, gap
  1/22; exact C_infty open [28/11,3].
- Audits: `round23_separation_audit` independent recompute; adversarial audit
  hygiene/manifests/cross-lane/scope and discrepancy ledger D-R23-01..05; all
  pass, no blocking finding.
- Sources: Sun–Jafar 2013/2015 fetched PDF/source/figure hashes; ZY1998, DFZ2011,
  Boston–Nan2020, Vámos secondary hashed; caveats recorded; no unsupported
  priority/novelty claim.
- Deliverables: `manuscript_round23.md`, `report_round23.md`,
  `claims_round23.tsv`, all lane `data/results.json`, `manifest.json`,
  `notes.md`, `claims.tsv`, tests, and updated Mathlib Lean metadata.
