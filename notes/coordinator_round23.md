# Coordinator ledger — Round 23

- Starting snapshot: clean `512b0ec`; historical Rounds 1–22 claims (5,612 root
  rows), manifests, audits and docs preserved unchanged.
- Round-23 lanes (8): `round23_foundations`, `round23_characterization`,
  `round23_separation`, `round23_separation_audit`, `round23_calibration`,
  `round23_sources`, `round23_solvers`, `round23_adversarial_audit`.
- New Lean modules: `Round23Model.lean` (finite observation/demand model,
  coverage iff, disjoint exact cost, tiers), `Round23.lean` (unconditional all-t
  distributed XOR 2t vs t), `Round23Linear.lean` (11-message linear operational
  profile reduction, subspace Ingleton proof, unconditional 13t<=5H lower bound).
- Claims: all 34 Round-23 lane claims plus 9 Mathlib MM claims merged via
  `tools/build_claims.py` into root `claims.tsv` (5,655 rows; 5,612 historical
  rows/IDs preserved); `verify_manifests.py` includes `verify_round23`.
- Central result: explicit 11-message index-coding family with Shannon relaxation
  witness 5/2, exact Zhang–Yeung lower 28/11, explicit clique-cover upper 3, gap
  1/22; exact C_infty open [28/11,3].
- Audits: `round23_separation_audit` independent recompute; adversarial audit
  hygiene/manifests/cross-lane/scope and discrepancy ledger D-R23-01..07; all
  pass, no blocking finding.
- Sources: Sun–Jafar 2013/2015 fetched PDF/source/figure hashes; ZY1998, DFZ2011,
  Boston–Nan2020, Vámos secondary hashed; caveats recorded; no unsupported
  priority/novelty claim.
- Deliverables: `manuscript_round23.md`, `report_round23.md`,
  `claims_round23.tsv`, all lane `data/results.json`, `manifest.json`,
  `notes.md`, `claims.tsv`, tests, and updated Mathlib Lean metadata.
