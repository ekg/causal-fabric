# Verification — Spontaneous Organization Round 3

2027-01-01 12:12 UTC snapshot; baseline `16082b14`. Read required docs; edited only this file; no lane edits; no staged files. Pre/post hashes of 193 lane files unchanged; concurrent `ADVERSARIAL_REVIEW_ROUND3.md` appeared 12:09.

**Commands/results** (writing verifiers run on full-tree `/tmp` copies; `PYTHONDONTWRITEBYTECODE=1`; pytest `-q -p no:cacheprovider`).
- A6: `pytest test_a6.py` 9P; `python3 verify.py` 18/0; `study.py --check` 0 failures, regenerated `data/results.json` sha `e30f1ebd…9e7a20` identical.
- A5: 11P; `verify.py` 629/0. A7: 11P; `verify_qsd.py` 3557/0. A7 initially failed in incomplete `/tmp` copy (needs repo-root `DIRECTION.md`+round2 A4).
- B6: 8P; `verify_b6.py` 250/0, 12/12 tamper.
- C6: `python3 -B -m unittest tests/test_c6.py` 8 OK; `verify_c6.py` 275/0.
- C7: 10P; `verify_c7.py` 16/16; verification JSON differs only path strings; bundle sha `ce2c703f…d82343`.
- D6: 13P; `d6_study.py --check` PASS `8f29e0b6…6deb17`; `d6_verify.py` 26/26.
- D7: 13P; `d7_study.py` rc0; no verifier/data/README (partial).
- E6: 11P; `check_e6.py` 302/0. E7: 10P; `verify_e7.py` 143/0.
- F5: 11P; `check_f5.py` 56/0. F6: 10P; `check_f6.py` 275/0, 6 tamper.
- F7: 9P; `verify_study.py` 13/13 (needs `.git` root+round2 model).
- G6: `g6_run_all.py` rc0; `data/g6_results.json` sha `b60515b7…a581a` identical; no README/note/test/verify (incomplete).
- H3: 19P; `verify_rcr.py` 609/18 worlds. H4: 13P; `verify_tsf.py` 648.
- Round2 new: B1 12P; `b1_verify.py` 653/0,10/10. B4 12P; `b4_verify.py` 654/0. G2 13P; `verify_g2_results.py` 343/0; note absent. G4 10P; `g4_verify_results.py` 200/0. A3 `py_compile` rc0 only; no runner/tests/data/note (incomplete). E6/E7 manifests: 6/6 hashes match.

**Lean** (`cd proofs/lean_mathlib`): `lake env lean ../../experiments/spontaneous_organization/{round2/lean/Round2Central.lean,round2/lean/LaneCExtinction.lean,round3/lean/Round3Lean.lean}` all rc0, 0 errors; only standard axioms. Hashes: `780e1b78…b968`, `9f8e35c6…d66929`, `a764c63b…b42df`.

**Totals.** 213 tests passed. Complete: A5/A6/A7,B6,C6/C7,D6,E6/E7,F5/F6/F7,H3/H4,B1/B4,G2/G4 code. Incomplete: A3,D7(partial),G6.
