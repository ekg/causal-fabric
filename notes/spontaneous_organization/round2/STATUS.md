# Round 2 STATUS — Persistence, extinction, endogenous geometry and the necessary fabric

*Round-2 synthesis status, 2027-01-01. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*This file is part of the seven-file synthesis written under `notes/spontaneous_organization/round2/`; no research note, experiment, data or manifest was edited.*

## Overall status

- **Synthesis:** complete for the material present in the tree. All 23 Round-2 subprogram notes and all round2 experiment lane READMEs/results/data were read and cross-checked.
- **Research program:** **incomplete**. Seven subprograms (A3, B1, B4, E1, F4, G2, G4) are absent; several present subprograms are finite calibration/theory only; the primary preregistered blinded discovery hypothesis (C4 H1) failed.
- **Operator acceptance / merge:** accepted (2026-12-31); procedural audit loop closed; historical provenance preserved without retrospective compliance claims. Round-1 contributions are merged into `main` at commit `131755e921a699d9873d08bd6819e150e685786b`; both ancestry branches preserved.
- **Worktree:** only untracked `experiments/spontaneous_organization/round2/` and `notes/spontaneous_organization/round2/`; **no staged files**.
- **Unified gate:** none run or claimed by this synthesis. Per-subprogram verifier/test outputs exist; they are reproducibility scaffolding, not a Round-2 gate and not progress measures. **No invented gate totals.** A concurrent `VERIFICATION_ROUND2.md` reports `verification_core.py selftest` 31/31 and `validate` failing every lane dir (no protocol-complete lane); that is a concurrent worker's record, not this synthesis's gate.
- **Physical/quantum/gravity claims:** none; all such lifts remain conditional and unclaimed.

## Subprogram status (per files)

| Program | ID | Status | Present artifacts | Recorded per-subprogram validation | Scope / honest qualifier |
|---|---|---|---|---|---|
| A | A1 | present | note; `a_persistence_and_extinction/` (`extinction_model.py`, `extinction_theory.py`, `build_study.py`, `verify_study.py`, `test_extinction.py`, `LEAN_READY_STATEMENTS.md`, `data/`) | `verify_study.py`: `VERIFY PASS: 144 exact checks, 0 errors`; synthesis rerun rc0 | finite-state extinction obstruction + exact K4/C4/P4; **LEAN_READY statements not compiled**; concurrent `Round2Central.lean` covers only generic obstruction, not Lane-C instantiation |
| A | A2 | present | note; `general_extinction.py` | synthesis rerun rc0: `all_assertions_passed: true`; 216 kernels / 29,808 assertions / 0 failures; mini mean `136/43` | finite general dichotomy/classification + counterexamples; no committed JSON/README; infinite-state open |
| A | A3 | **missing** | none | — | subprogram absent |
| A | A4 | present | note; `a4_survival_scaling/` (models, register model, study, verify, tests, `data/results.json`) | `verify.py` synthesis rerun rc0, all checks PASS; QSD numeric diagnostic passes | exact finite identities + declared reduction asymptotics; full Lane-C asymptotics open; QSD numeric only |
| B | B1 | **missing** | none | — | matched-cost endogenous/adaptive connectivity subprogram absent |
| B | B2 | present | note; `b_endogenous_geometry/` (`b2_core.py`, `b2_study.py`, `verify_b2.py`, `test_b2.py`, `b2_results.json`, `b2_verification.json`, sources) | committed `b2_verification.json`: `ok: true`, 74 checks, 0 failed, 9/9 tamper probes; not re-run in synthesis because verifier writes file | conditional finite geometry necessities + n=8 calibration; supplied adjacency; single-worker unblinded |
| B | B3 | present | note; `b3_core.py`, `b3_worlds.py`, `run_study.py`, `verify_study.py`, `test_b3.py`, `data/results.json`, sources | `verify_study.py` synthesis rerun: `PASS 989 independent checks, 0 errors` | four-layer exact separation on seven finite worlds; supplied protocol links; no endogenous formation |
| B | B4 | **missing** | none | — | subprogram absent |
| C | C1 | present | `c1_rule_search/` (prereg, generator/observer/evaluator, run manifest, claims, evidence, dispositions, data, tests, README, REPORT) | committed `data/run_manifest.json`: 576/576 worlds, 33,408/33,408 fields, 0 mismatches, 6/6 controls pass, regeneration true; not re-run in synthesis | H360 exact exhaustive search; mechanical single-worker role separation; supplied K_n/C_n; no self-maintenance/cumulative |
| C | C2 | present | `c2_blinded_observer_evaluator/` (prereg, observer/evaluator, leakage/sensitivity/null modules, validation/verification, 17 tests, README) | committed `data/validation.json`: `all_validation_gates_passed: true`; `data/verification.json`: status PASS (8/8); leakage 13/13; not re-run in synthesis | 180 worlds / 132 queries / 1,716 fields exact; supplied vertex-transitive fabrics n≤8; exactness is definitional/pipeline validation |
| C | C3 | present | note; `c_autonomous_discovery/null_models.py` | synthesis rerun: `C3 null-model exact self-tests PASS` | protocol/design + exact null arithmetic; no empirical discovery claim |
| C | C4 | present; **primary H1 failed** | `c4_blinded_homogeneous/` (prereg, manifest, claims, dispositions, evidence, data, trajectories, SVGs, tests, README) | committed `data/results.json`: primary_H1 status `fail` (accuracy 0.893519 = majority, balanced 0.500, TP 0, FN 23); hypotheses H2=False, H3=True, H4=False, H5=True; not re-run in synthesis | preregistered blinded homogeneous study; L3 balanced 0.857626 but +0.023 < +0.10 gate; H3/H5 supported; single-agent procedural blinding; no damage/repair/generativity |
| D | D1 | present | note; `d_organizational_necessity/` (`d1_world.py`, `d1_ablation.py`, tests, `data/d1_results.json`, README/orientation/literature) | synthesis rerun `d1_ablation.py --check`: `byte_identical=True`, sha256 `cd3358...`; 8 pytest | exact n=4 L=2 two-sort ablation study; supplied complete pair opportunity and symmetric nucleation |
| D | D2 | present | note; `d2_model.py`, `d2_worlds.py`, `d2_exhaustive.py`, `d2_study.py`, `d2_verify.py`, tests, `data/d2_results.json`, README | synthesis rerun `d2_verify.py`: PASS, `recompute_equals_json: true`, 19/19 tamper rejected, sha256 `6c9683...`; 10 pytest | ten witness worlds + 64/4,096 architecture library; predicates/guards/D-closure obstruction; finite deterministic single-damage |
| D | D3 | present | note; `depth_families.py` | synthesis rerun rc0; digest `0b6b868d...` matches note | infinite `C_k`/`F_k`/`T_k` depth families + single-guard MGR theorem; supplied core; rootless unbounded depth open; no Lean |
| D | D4 | present (theory only) | note; no dedicated code file | hand-enumerated exact witnesses; no script run | N0–N3, duality Lemmas 1–3, X1–X5, fake-core taxonomy, obligations DO1–DO9; N3/TM-40 open |
| E | E1 | **missing** | none | — | complete scheduling-information theory subprogram absent |
| E | E2 | present | note; `e_scheduler_information/attribution.py` | synthesis rerun rc0; exact outputs verified (e.g. trace masses 3/4, 2/3, 1/2; I_sel ≈0.585; structure credits 4, 8/5; Doob KL 1 bit) | corrected independence/trace soundness, KL/Doob bounds, attribution profile; external scheduler baseline; infinite-horizon open |
| E | E3 | present | note (short); `E3_README.md`, `E3_MANIFEST.json`, `e3_core.py`, `run_study.py`, `check_e3.py`, `test_e3.py`, `data/e3_results.json` | synthesis rerun `check_e3.py`: `{"checks_passed": 358, "errors": [], "ok": true}`; 11 pytest | path6/cycle6 calibration; resource architectures; Theorems 1–3, C1–C9; renewable organization-maintained budgets open |
| E | E4 | present | note; `scheduler_checks.py` | synthesis rerun: `SUMMARY checks=104 failures=0` | policy-class gap A8, q_min support, P_T lift correction, fairness/measure-zero boundaries, Round-1 B scoping corrections |
| F | F1 | present (reference map) | note; primary-source ledger | synthesis re-fetched Mountford et al. arXiv:1203.2972 (p.2; Thms 1.1–1.3 p.3); other sources rely on note ledger | contact-process/DK/dynamic/adaptive reference map; explicit non-transfer boundaries; no new FACM theorem |
| F | F2 | present | note; `f_infinite_asymptotic/` (`f2_core.py`, `f2_study.py`, `check_f2.py`, `test_f2.py`, `results.json`, README, run_all) | synthesis rerun `check_f2.py`: `31/31 checks passed`; 9 pytest | exact lumpability, mean-field ODE thresholds/bistability, exact N=6..16 rationals, flagged numerics; no rigorous asymptotic threshold/scaling |
| F | F3 | present (note only) | short note | — | persistence-notion distinction ledger; no code; no new theorem |
| F | F4 | **missing** | none | — | subprogram absent |
| G | G1 | present | note; `G1_README.md`, `g1_core.py`, `g1_run_all.py`, `verify_g1_results.py`, tests, `data/g1_*.json` | synthesis rerun: `independent G1 recomputation PASS (153 grouped checks, 0 mismatches)`; 9 pytest | finite support/damage capacity theorem, L1 census, representation map, premium, complexity, alphabet frontier |
| G | G2 | **missing** | none | — | subprogram absent |
| G | G3 | present | note; `G3` README, `g3_core.py`, `run_all.py`, `verify_results.py`, tests, `data/results.json`, sources | synthesis rerun: `independent recomputation PASS (67 grouped checks, 0 mismatches)`; 6 pytest | finite tensor blindness pairs, forced correlation, repair complexity, Singleton bound; tensor is representation not physical geometry |
| G | G4 | **missing** | none | — | subprogram absent |
| H | H1 | present | note; `h_foundations/ocs_core.py`, `run_toy.py`, `verify_toy.py`, `tests/test_ocs.py`, `data/ocs_exact_results.json`, `H1_OCS_README.md` | synthesis rerun `verify_toy.py`: `ALL CHECKS PASSED`; 8 pytest | OCS finite 3-probe support-level toy; supplied cover, existential only; no shared-benchmark compare; novelty unresolved (Segura 2026 inaccessible) |
| H | H2 | present | note; `h_foundations/csm_foundation.py`, `data/raw.json`, `test_csm_foundation.py`, README | synthesis rerun: `13 tests passed (stdlib runner)` | CSM finite 3-state law/controls/counterexamples; no formation/generativity; dimensionless log-ratio EPR not physical entropy; no shared-benchmark compare |

## Explicit missing / failed / partial register

- **Missing subprograms:** A3, B1, B4, E1, F4, G2, G4.
- **Failed primary hypothesis:** C4 H1 at L=2 (constant-negative tree; balanced accuracy 0.500; accuracy equals majority 0.893519); H2 and H4 not supported; C4 remains a negative result with H3/H5 supported. L=3 improves DYN balanced to 0.857626 but misses the preregistered accuracy gate (+0.023 < +0.10).
- **Present but calibration/theory only:** C1 (finite exact mechanical search, supplied graphs, no self-maintenance/cumulative), C2 (exact definition/pipeline validation, supplied fabrics), C3 (design/calculator), D1–D3 (finite deterministic supplied-seed/nucleation/adjacency or core), D4 (theory/obligations note only, no dedicated executable artifact), E2/E3/E4 (finite exact; E3 supplied path6/cycle6), F1 (reference map), F2 (mean-field ODE + finite-N exact + flagged numerics; no rigorous asymptotic FACM), F3 (note only), G1/G3 (finite support/damage/erasure), H1/H2 (finite calibration foundations; not benchmark-compared).
- **Round-2 Lean partial (concurrent):** `experiments/spontaneous_organization/round2/lean/Round2Central.lean` (sha256 `780e1b783b6a9dc7fd0a7d9a9c9617c3c6b3134a76064ce6533a66844674b968`, 08:37) compiled rc0 in synthesis with 12 standard-axiom `#print axioms` checks, covering the generic finite uniform-enabled extinction obstruction and a 2-state witness/boundary. It is not ours; a concurrent worker wrote it and `VERIFICATION_ROUND2.md` notes an earlier 08:33 revision failed rc1. A1 `LEAN_READY_STATEMENTS.md` (Lane-C instantiation/model obligations) is still statements-only/uncompiled; D3, D4, E3, F2, G1, G3, H1, H2 have no Lean formalization. Round-1 `experiments/spontaneous_organization/lean/SpontaneousOrganization.lean` exists but is not Round-2 evidence.
- **Protocol artifacts incomplete:** full shared-protocol lane artifact set (`prereg.json`, `roles.json`, `controls.json`, `benchmarks.json`, `claims.tsv`, `evidence_record.md`, `dispositions.md`, `manifest.json`) is present only for C1 and C4 (C2 has prereg + validation/verification; E3 has its own manifest). It is absent at lane level for A, B, D, F, G, H. No unified Round-2 verification gate or total is claimed. Concurrent `VERIFICATION_ROUND2.md` reports `verification_core.py selftest` 31/31 and `validate` failing every lane dir (C1/C2/C4 schemas incomplete; no roles/controls/benchmarks/protocol manifest).
- **Concurrent records not authored here:** `ADVERSARIAL_REVIEW_ROUND2.md` (08:35), `VERIFICATION_ROUND2.md` (08:38), and `experiments/spontaneous_organization/round2/lean/Round2Central.lean` (08:37) appeared during synthesis; they were read for status, not edited. Re-check final tree if concurrency continued after 08:42.
- **Provenance caveats:** C2/C4 shared-parent directory collision (C4 root prereg verified rewritten identically in isolated directory); C1/C2/C4 single-worker procedural/mechanical blinding; B2 unblinded calibration prototype; D4 hand-enumerated; H2 drafted using H1 README only; A4 arXiv locator label discrepancy (Theorem 2.1/Lemma 3.2 in fetched PDF vs "Theorem 1/Lemma 3" in note; content matches).

## Current open board

1. Endogenous, costed, self-maintained causal geometry (B1/B4) and autonomous rootless formation/cumulative organization — **open; no Round-2 demonstration**.
2. Class-level realization necessity (D4 N3) and self-necessitation (TM-40) — **open**.
3. Full Lane-C asymptotic extinction scaling and general infinite/growing FACM thresholds/scaling (A3/F4) — **open**.
4. Complete scheduling-information theory, infinite-horizon KL, measure-zero fair robustness, self-paid endogenous control budgets (E1) — **open**.
5. Representation-invariant persistence predictors and coarse-graining/asymptotic extensions (G2/G4) — **open**.
6. Independent-team blinded replication and richer-rule/generated-topology discovery (after C4 H1 failure) — **open**.
7. Shared-benchmark comparison of OCS/CSM against operational lanes and each other — **open**.
8. Round-2 Lean formalization — **partial (concurrent generic extinction obstruction only)**; Lane-C/D3/D4/E3/F2/G/H claims unformalized.
9. Physical/quantum/gravity lifts — **unclaimed; require explicit extra axioms**.

## Synthesis files written (only these)

- `notes/spontaneous_organization/round2/SYNTHESIS_ROUND2.md`
- `notes/spontaneous_organization/round2/STATUS.md`
- `notes/spontaneous_organization/round2/claims.tsv`
- `notes/spontaneous_organization/round2/dispositions.md`
- `notes/spontaneous_organization/round2/evidence_record.md`
- `notes/spontaneous_organization/round2/discoveries.md`
- `notes/spontaneous_organization/round2/theorem_map.tsv`
