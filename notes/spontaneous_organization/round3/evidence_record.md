# Round 3 evidence record

*Snapshot: 2027-01-01; baseline `16082b14` plus Round-3 work. Governing
vision: `DIRECTION.md`; operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.*

## Verified artifacts (snapshot plus auditor-corrected lane reruns)

- A5: 11 tests passed; verify 629/0.
- A6: 11 tests passed; verify PASS 20 check groups; regenerated data sha
  `87293165…4c1866` (corrected `1/lambda` subcritical factor and critical
  initial-law boundary).
- A7: 11 tests passed; verify_qsd 3557/0.
- B6: 8 tests passed; verify_b6 250/0, 12/12 tamper (corrected interior/full
  drift and capacity-boundary formulas verified).
- C6: 8 unit OK; verify_c6 275/0.
- C7: 10 tests passed; verify_c7 16/16; commitment bundle sha `ce2c703f…d82343`.
- D6: 13 tests passed; study check PASS `8f29e0b6…6deb17`; verify 26/26;
  MD/SED separation requires damaged value 2; raw-reset shared-event
  single-input-guard MGR gives SED=MD 90/90; AND-guard seeding fails 9/64,
  1080/4096.
- D7: partial; 13 tests passed; study rc0; no verifier/data/README.
- E6: 11 tests passed; check_e6 302/0. E7: 10 tests; verify_e7 143/0.
- F5: 11 tests passed; check_f5 56/0. F6: 10 tests; check_f6 275/0, 6 tamper.
- F7: 9 tests; verify 13/13.
- H3: 19 tests; verify_rcr 609/18 worlds. H4: 13 tests; verify_tsf 648.
- Round-2 completed repairs: B1 12 tests; b1_verify 653/0, 10/10 tamper;
  B4 corrected to 13 tests; b4_verify 1568/0; results sha
  `a1542441…31681b`; G4 10 tests; verify 200/0; G2 code 13 tests and verify
  343/0 (note absent); A3 incomplete (py_compile only).
- G6 code only (`g6_run_all.py` rc0, data sha `b60515b7…a581a` identical);
  no README/note/test/verifier.
- Lean: `Round2Central.lean` sha `780e1b78…b968`,
  `LaneCExtinction.lean` sha `9f8e35c6…d66929`,
  `Round3Lean.lean` sha `a764c63b…b42df` all compile rc0 with standard axioms
  only. Round3Lean lacks an operational Python correspondence and documents
  only an additive Round-2 E3 cost identity.
- Verification total snapshot: 213 tests passed (2027-01-01); post-audit lane
  reruns A6 11, B4 13, B6 8 passed, giving a lane-test sum of 216 if
  re-snapshotted; incomplete lanes A3, D7 partial, G6 plus missing
  note/verifier files for G2 and absent lanes C5/B5/B7/D5/E5/G5/F4/E1.

## Read-only/prior context

All work is additive under `experiments/spontaneous_organization/round3/`,
`notes/spontaneous_organization/round3/`, and newly completed Round-2 lane
files. Historical branches and Round-1/Round-2 artifacts are preserved. No
physical, quantum, gravitational, metric, dimension or agency claim is made.
No unified verification gate total beyond the snapshot above is asserted.

## Evidence boundaries

The adversarial review (`ADVERSARIAL_REVIEW_ROUND3.md`) establishes that
Round 3 provides boundary/calibration and definitional advances, not a positive
demonstration of rootless autonomous cumulative organization without supplied
seed/potential connectivity. All numerical brackets/eigenvalue claims must be
read with the exact-vs-numeric caveats recorded in the lane notes and review.
D6's MD/SED separation relies on the declared damaged value 2; raw-reset
shared-event single-input-guard MGR collapses to SED=MD. B4 graph hop metrics
are not executable conduct costs; operational accessibility uses executable
conduct events and full-alphabet controls.
