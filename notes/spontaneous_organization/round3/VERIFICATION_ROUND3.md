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

## Post-audit corrected snapshot

*2027-01-01 12:57 UTC; HEAD `2835e236` plus uncommitted auditor corrections. Read required docs; edited only this file; all runs in `/tmp` copies; lane files unchanged (diff/hash equal, apart from pre-existing caches); no staged files. Prior snapshot above (12:12 UTC): A6 9 tests/verify 18; B6 8/250; B4 12/654.*

**Corrected lanes** (`PYTHONDONTWRITEBYTECODE=1`, pytest `-q -p no:cacheprovider`; from lane dirs):
- **A6** (11 passed; `verify.py` rc0 `VERIFY A6 PASS`, 20 groups; `study.py` rc0, 0 failures; regenerated `data/results.json` sha `87293165…4c1866` identical): independent 2,889-check re-derivation confirms `1/λ` factor (α=β=0, λ=1/2: `E1(n)=2(1−2^−n)→2`, not 1; limits `2log2`, `π²/6−(log2)²`), and complete-graph `B=1` exact single-seed vs full-occupancy values n=8,16,32,64 (ratio 2.41→5.29); critical transfer full-occupancy only, single finite seed at `λ_c(Z)` a.s. extinction cited.
- **B6** (8 passed; `verify_b6.py` rc0: 250/0, 12/12 tamper; `b6_study.py` rc0; regenerated sha `9115c16d…c3dc1f47` identical): direct binomial check verifies `D(k)=1−pk−p^k` (`k<M`), `D(M)=1−pM−p^M−(1−p)^M≤−p^M<0`, interior/boundary differences, non-full capacity `(M−1)p+p^{M−1}<1`, `k_cap=3,5,9,19`.
- **B4** (13 passed; `b4_verify.py` rc0 `PASS 1568 independent checks, 0 errors`; `b4_study.py` rc0; results sha `a1542441…31681b`; verification sha `49f4abc7…dd0073`): independent replay all topologies/directions confirms conduct-only accessibility (l=1: 1 enabled/min 1; l=0: 0/None; two-active pairs 0 enabled, accessibility 0 in closure; full-support 0 enabled), full six-kind alphabet in prevented/removed controls.
- **Lean** (`cd proofs/lean_mathlib`): `lake env lean` rc0 for `Round2Central.lean` (`780e1b78…b968`), `LaneCExtinction.lean` (`9f8e35c6…d66929`), `Round3Lean.lean` (`a764c63b…b42df`); standard axioms only.

**Totals/status.** Corrected lane tests 32; resnapshotted sum 216 (213−9−12+11+13). Incomplete preserved: A3, D7 partial, G6; G2 note; absent C5/B5/B7/D5/E5/G5/F4/E1. Concurrent 12:56 updates to round3 synthesis/status/claims/evidence were not made by this verification; `b4_verification.json` remains untracked. Residual: A6 asymptotic claims are literature not primary-re-reviewed; B6 is chain-specific; B4 accessibility 0 denotes active closure, not hop distance.

## Final post-audit corrections snapshot — E3/B4/B6/A6

*2027-01-01 14:17 UTC; HEAD `891d456c` plus uncommitted Round-3 corrections. Read required docs; edited only this file; no lane edits; no commit; no staged files.* All writing commands ran in `/tmp/r3final` copies with `PYTHONDONTWRITEBYTECODE=1` and pytest `-q -p no:cacheprovider` under `timeout`; 71 lane files had identical pre/post SHA-256 (diff rc0). Concurrent updates to 7 round3 summary files (`claims.tsv`, `discoveries.md`, `dispositions.md`, `evidence_record.md`, `STATUS.md`, `SYNTHESIS_ROUND3.md`, `theorem_map.tsv`) occurred during the snapshot and were not made by this verification.

**E3** (`round2/e_scheduler_information`): `python3 check_e3.py` = 396 checks, 0 errors; `pytest test_e3.py` = 12 passed; `run_study.py` rc0 (wall 94.00 s; internal `runtime_seconds_approx` 93.73 vs stored 94.57) with stored results sha `781838e22429066a287d9f4d396dde2c8a7629a18a5005ff8f247505d7a87dda`, raw regenerated sha `ef70971a8b51375f1c14246273ef7afcb17e92b109ff8d0b86dd20a32d343e37` differing only `runtime_seconds_approx` (94.57 stored vs 93.73 rerun); canonical JSON without that field sha `40f7ffe29d552b76b580e9293742e52510b7b47f918b188bb76a52cdeb32014c` identical both. Manifest 6/6 artifact hashes + note hash match; peer files unchanged. Independent enumeration: 12 unrestricted/10 feasible/2 target words; sequential P_UE=P_US=`1/6` (`ab`,`ba` each `1/12`) vs conditioned/uniform P_UH=P_UC=`1/5` (2/10; 5 feasible classes/1 target); cheap-first vs expensive-first weights `1/12`/`1/8` vs conditioned `1/10`; difference `-1/30`.

**B4** (`round2/b_endogenous_geometry`): `b4_verify.py` = PASS 1715 independent checks, 0 errors (results sha `325e6fd25ddb8eb243ffa30b48d7102bc151c9f177320edbb76524b95040b3bf`; verification `cba74967dddc2cee6e32904cff346ea06b9c7b90d1fcf55cd000b4c7cc545a32`); `pytest test_b4.py` = 15 passed; `b4_study.py` rc0 (13.75 s), regenerated results hash identical. Independent replay all four topologies (`complete6`,`grid2x3`,`ring6`,`star6`): auditor word rejected at 0-indexed step 3 (`seed_1`); fresh empty replay `initial_empty_history`, supplied all-zero resume `post_first_event`, `seed_1` from all-zero rejected; full six-kind alphabet `seed,form,renew,decay_edge,decay_node,conduct` asserted in prevented/removed controls and all six enabled in reachable full-alphabet BFS (depth<=5).

**B6** (`round3/b_geometry`): `verify_b6.py` = 292/292 checks, 0 errors, 18/18 tamper caught (results sha `91e714e4f142e15340156e0efac199f8196dbd306037346998d9476c5bc17854`; verification `d725431bff6f29288b579754e8d0e1707a8d8aebb77d55a2d57f1e54c90a3a0f`); `pytest test_b6.py` = 13 passed; `b6_study.py` rc0 (2.53 s), regenerated results hash identical. Independent tuple BFS: complete5 two five-register goal states both constructed in 9 events; break edge (3,4) repair 0 (non-bridge) vs 1 (bridge); executable propagation 0->2 direct 1 / relay 2, dead-supplied potential hop 1 / executable 2; direct all-live unreachable (max live support 3, interleaved cycle 3) vs relay all-live reachable (5, cycle 5); simultaneous full reset absorbing (all kill-all unreachable); full-occupancy drift D(M)<0 across grid; p=1/16 `k_cap=15`, D(14)>0 at M=15 (+0.125) and D(19)<0 at M=20 (-0.1875), larger M lowers tolerable p. Note states interleaved reset assumption explicitly.

**A6** (`round3/a_extinction_scaling`): `verify.py` = PASS 21 check groups; `pytest test_a6.py` = 12 passed; `study.py` rc0 (10.05 s, 0 self-consistency failures), results sha `635c7b2c8a7615d3bb4f1333ed9ed3791639e9bee77fead50d14dd2940088b3b` identical before/after. Independent exact recurrence/Gaussian solve: `q0=9502720/27544209` (=0.3449988), suppressed product `17/33`, `q0<25/68<e^{-1}` via exact Taylor certificate `e<68/25`. Note/README/claims wording verified: full-occupancy `Z^d` has `P^V(tau=inf)=1` for all `lambda>=0`, fixed-site density ->0 for `lambda<=lambda_c` and converges to a nontrivial stationary distribution with positive fixed-site density for `lambda>lambda_c` (not necessarily full occupancy); single-seed survival iff `lambda>lambda_c` and critical extinction a.s.; `P_n(tau>e^{bn})->1` for `K_n`/star restricted to macroscopic/full-occupancy initial law.

**Superseded prior counts.** In-file earlier snapshots: A6 9->11 tests (18->20 groups), B6 8 tests/250 checks/12 tamper, B4 12->13 tests (654->1568 checks); E3 was not recorded. Latest: A6 12/21, B6 13/292/18, B4 15/1715, E3 12/396. **Incomplete lanes preserved:** A3 (py_compile only; no runner/tests/data/note), D7 partial (no verifier/note), G6 code/results only (no README/note/test/verify), G2 note absent; C5/B5/B7/D5/E5/G5/F4/E1 absent. **Residual:** E3 note does not mention Counterexample 1/6 vs 1/5 (README/data/check do); A6 infinite-volume claims are cited/elementary and not primary-re-reviewed in this snapshot; B6 capacity identity is chain-specific; B4 accessibility 0 is active closure, not hop distance.
