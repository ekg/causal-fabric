# Round 2 Evidence Record

*Round-2 synthesis evidence record, 2027-01-01. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*This record lists what was read, what was run, exact outputs, artifact hashes/values where available, external primary-source checks, and residual risks. It distinguishes the synthesis's own validation commands from the lane authors' recorded per-subprogram verification. No lane note, experiment, data or manifest was edited.*

## 1. Mandatory reads and inventory

Read in full before synthesis:

- `AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`;
- `notes/spontaneous_organization/round2/orientation.md`, `OPERATOR_DIRECTIVE.md`, `PROTOCOL_AND_EVALUATION.md`;
- `notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`;
- all 23 Round-2 subprogram notes: `A1_extinction_obstruction.md`, `A2_general_extinction_classes.md`, `A4_survival_scaling_laws.md`, `B2_necessary_geometry_conditions.md`, `B3_supplied_realized_effective_observer_geometry.md`, `C1_blinded_rule_search.md`, `C2_blinded_observer_evaluator.md`, `C3_null_models_and_controls.md`, `C4_blinded_discovery_report.md`, `D1_ablation_experiments.md`, `D2_minimal_self_maintaining.md`, `D3_infinite_organizational_depth.md`, `D4_necessity_vs_correlation.md`, `E2_selection_attribution.md`, `E3_resource_constrained_scheduling.md`, `E4_scheduler_measure_counterexamples.md`, `F1_contact_process_reference.md`, `F2_active_connectivity_model.md`, `F3_infinite_growing_persistence.md`, `G1_information_lower_bounds_persistence.md`, `G3_tensor_geometry_exact_examples.md`, `H1_alternative_foundation.md`, `H2_competing_foundation.md`.

Inspected experiment lane READMEs/results/data/code inventory under `experiments/spontaneous_organization/round2/` (a/b/c/d/e/f/g/h, `common`, `verification_core.py`, per-subprogram scripts/data/tests/manifests). File inventory confirmed the presence/absence of subprograms; see `STATUS.md` and `SYNTHESIS_ROUND2.md` §11.

## 2. Changed files (only these seven)

- `notes/spontaneous_organization/round2/SYNTHESIS_ROUND2.md`
- `notes/spontaneous_organization/round2/STATUS.md`
- `notes/spontaneous_organization/round2/claims.tsv`
- `notes/spontaneous_organization/round2/dispositions.md`
- `notes/spontaneous_organization/round2/evidence_record.md`
- `notes/spontaneous_organization/round2/discoveries.md`
- `notes/spontaneous_organization/round2/theorem_map.tsv`

No other files were written or edited. `git status --porcelain` before/after shows only the pre-existing untracked Round-2 trees `experiments/spontaneous_organization/round2/` and `notes/spontaneous_organization/round2/`; no staged files.

## 3. Synthesis commands run (read-only w.r.t. lane artifacts)

All synthesis validation runs used `PYTHONDONTWRITEBYTECODE=1`; scripts that write lane files were not rerun.

| # | Command (from repo root unless noted) | Result | Exact output / summary |
|---:|---|---|---|
| 1 | `PYTHONDONTWRITEBYTECODE=1 python3 experiments/spontaneous_organization/round2/a_persistence_and_extinction/general_extinction.py` | passed (rc0) | JSON printed `all_assertions_passed: true`; exhaustive 3-state half-integral: 216 kernels, 486 closed-E cases, 972 (E,O), 2,916 initial-state checks, 29,808 assertions, 0 failures; 216/216 local-event encodings; miniature n=2 K2 L=2 unique bottom SCC `[[0,0,0]]`, `q=1`, exact mean `136/43`, bound `9604`, rank descent true. |
| 2 | `cd experiments/spontaneous_organization/round2/a_persistence_and_extinction && PYTHONDONTWRITEBYTECODE=1 python3 verify_study.py` | passed (rc0) | `VERIFY PASS: 144 exact checks, 0 errors`. |
| 3 | `cd experiments/spontaneous_organization/round2/a_persistence_and_extinction/a4_survival_scaling && PYTHONDONTWRITEBYTECODE=1 python3 verify.py` | passed (rc0) | All checks PASS: exact formula identities; direct dense BD solves; transition-set equivalence with c_world n=4 ring L=2; independent full-state exact register solves K3 L=1,2; quotient equivariance/all-zero reachability K3/K4/C4/C5 L=1,2; survival monotonicity K3 L=1,2; `QSD numeric residual < 1e-6 and pure_decay lambda1=1: PASS (numeric diagnostic only)`. |
| 4 | `cd experiments/spontaneous_organization/round2/b_endogenous_geometry && PYTHONDONTWRITEBYTECODE=1 python3 verify_study.py` | passed (rc0) | `PASS 989 independent checks, 0 errors`. |
| 5 | `cd experiments/spontaneous_organization/round2/c_autonomous_discovery && PYTHONDONTWRITEBYTECODE=1 python3 -B null_models.py` | passed (rc0) | `C3 null-model exact self-tests PASS` (exact JSON self-test output). |
| 6 | `cd experiments/spontaneous_organization/round2/d_organizational_necessity && PYTHONDONTWRITEBYTECODE=1 python3 d1_ablation.py --check` | passed (rc0) | `saved_sha256=cd335820d74bcfcf854f39dce4d2c3e72e99fb4ebf95230302947959377f7f25`; `recomputed_sha256=...` same; `byte_identical=True`. |
| 7 | `cd experiments/spontaneous_organization/round2/d_organizational_necessity && PYTHONDONTWRITEBYTECODE=1 python3 d2_verify.py` | passed (rc0) | `d2_verify PASS`; `manual_checks: passed`; `recompute_equals_json: true`; `tamper_probes: 19/19 rejected`; `sha256: 6c968318e50ce64b1fc9d8afb9755bf439e73b265bf78e5f927641f21c069c48`. |
| 8 | `cd experiments/spontaneous_organization/round2/d_organizational_necessity && PYTHONDONTWRITEBYTECODE=1 python3 depth_families.py` | passed (rc0) | Canonical JSON; SHA-256 `0b6b868daface4e28d83a2a8f00f424fd766568f6cc82ef2420467f97f633d83` (matches note). |
| 9 | `cd experiments/spontaneous_organization/round2/e_scheduler_information && PYTHONDONTWRITEBYTECODE=1 python3 attribution.py` | passed (rc0) | Exact JSON: trace P_E=3/4, P_W=2/3, P_T=1/2; I_sel 0.5849625 bits; forced goal histories 1/4 each; Doob cyclic q=1/2, per-step KL 2/3, total KL 1 bit = log2(1/q); structure q=5/8, credit damaged factor 4 (2 bits), undamaged 8/5 (0.678 bits), build 1 bit, net damaged +1 bit, net undamaged -0.3219 bits, plan net 0; prior/baseline budget identity present. |
| 10 | `cd experiments/spontaneous_organization/round2/e_scheduler_information && PYTHONDONTWRITEBYTECODE=1 python3 check_e3.py` | passed (rc0) | `{"checks_passed": 358, "errors": [], "ok": true}`. |
| 11 | `cd experiments/spontaneous_organization/round2/e_scheduler_information && PYTHONDONTWRITEBYTECODE=1 python3 scheduler_checks.py` | passed (rc0) | `SUMMARY checks=104 failures=0`; includes D10 B-lane cross-checks (path reachable 983/goal 25, event-SF avoiding SCCs `[706,1]`, Gouda `[1]`; cycle reachable 1217/goal 44, event-SF `[690,1]`, Gouda `[1]`; all-VAC lasso verified). |
| 12 | `cd experiments/spontaneous_organization/round2/f_infinite_asymptotic && PYTHONDONTWRITEBYTECODE=1 python3 check_f2.py` | passed (rc0) | `31/31 checks passed`; includes critical E1 exceeds fixed CP at N=16 ratio 18.1186, fixed-CP subcritical limit ordering, fixed-CP critical log slope near half 0.472155. |
| 13 | `cd experiments/spontaneous_organization/round2/g_information_tensor && PYTHONDONTWRITEBYTECODE=1 python3 verify_g1_results.py` | passed (rc0) | `independent G1 recomputation PASS (153 grouped checks, 0 mismatches)`. |
| 14 | `cd experiments/spontaneous_organization/round2/g_information_tensor && PYTHONDONTWRITEBYTECODE=1 python3 verify_results.py` | passed (rc0) | `independent recomputation PASS (67 grouped checks, 0 mismatches)`. |
| 15 | `cd experiments/spontaneous_organization/round2/h_foundations && PYTHONDONTWRITEBYTECODE=1 python3 verify_toy.py` | passed (rc0) | `ALL CHECKS PASSED` (8 PASS groups including cohomology GF(2) brute force, sector graph, relabeling 405×6, extension monotonicity, specific instances/local indistinguishability). |
| 16 | `cd experiments/spontaneous_organization/round2/h_foundations && PYTHONDONTWRITEBYTECODE=1 python3 test_csm_foundation.py` | passed (rc0) | `13 tests passed (stdlib runner)`. |
| 17 | `cd proofs/lean_mathlib && timeout 240 lake env lean ../../experiments/spontaneous_organization/round2/lean/Round2Central.lean` | passed (rc0) | 28 output lines: 12 `#print axioms` declarations, each `[propext, Classical.choice, Quot.sound]`; no error/sorry warnings; file sha256 `780e1b783b6a9dc7fd0a7d9a9c9617c3c6b3134a76064ce6533a66844674b968` (28,751 bytes, mtime 2027-01-01 08:37:04); no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom` tokens in file. |

**Not rerun in synthesis (would write artifacts; committed records read instead):**

- B2 `verify_b2.py` — writes `b2_verification.json`; committed 74 checks, 0 failed, 9/9 tamper probes.
- C1 `run_all.py` — writes corpus/predictions/evaluation; committed run manifest: 576/576 worlds exact, 33,408/33,408 fields, 0 mismatches, 6/6 controls pass, deterministic regeneration true.
- C2 `verify_pipeline.py` — writes `verification.json`; committed `data/validation.json` `all_validation_gates_passed: true`, `commitment_before_reveal: true`, `deterministic_sandbox_rerun: true`, `leakage_checks_all_passed: true`, `observer_all_fields_exact: true`; `data/verification.json` status PASS (8/8); 13/13 leakage; 17 unittest.
- C4 `evaluate.py`/generation — writes results/figures; committed `data/results.json`: primary_H1 status `fail`, majority accuracy 0.8935185, balanced 0.5, TP 0, TN 193, FP 0, FN 23; hypotheses H2 False, H3 True, H4 False, H5 True; 648 trajectories; 4 SVGs hash-checked.
- B2/C2/C4 exact data reads confirmed the numbers above.

## 4. Repository state and operator/merge checks

Commands run:

```
git show -s --format='%H%n%ci%n%s' HEAD
# 131755e921a699d9873d08bd6819e150e685786b
# 2027-01-01 07:51:41 +0000
# Merge Spontaneous Organization Round 1 research into main under explicit operator acceptance; preserve main Stage-1 replacement on conflicts

git status --porcelain
# ?? experiments/spontaneous_organization/round2/
# ?? notes/spontaneous_organization/round2/
```

- HEAD is the Round-1 merge under operator acceptance. Both ancestry branches are preserved (per commit message and `OPERATOR_ACCEPTANCE_20261231.md`). Round-2 trees are untracked new work; no staged files.
- `notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md` was read verbatim; it records: "I explicitly accept the documented historical orientation and provenance exceptions identified through the twelfth audit"; preserves the factual record; forbids retrospective compliance; closes the audit loop; `DIRECTION.md` remains governing.
- **Concurrent records (not authored by this synthesis):** `notes/spontaneous_organization/round2/ADVERSARIAL_REVIEW_ROUND2.md` (08:35), `VERIFICATION_ROUND2.md` (08:38) and `experiments/spontaneous_organization/round2/lean/Round2Central.lean` (08:37) appeared while synthesis was running. They were read for final status; `Round2Central.lean` compile check is row 17 above. `VERIFICATION_ROUND2.md` reports `verification_core.py selftest` 31/31 and `validate` failing every lane dir (C1/C2/C4 schemas incomplete; no roles/controls/benchmarks/protocol manifest); earlier 08:33 Lean revision failed rc1 before the 08:37 snapshot. Re-check tree state if concurrency continued after 08:42.

## 5. External primary-source checks made during synthesis

Search results/snippets were treated as leads only; the following primary texts were fetched/read to verify key external statements used in the synthesis:

1. **T. Mountford, J.-C. Mourrat, D. Valesin, Q. Yao (2016), "Exponential extinction time of the contact process on finite graphs", arXiv:1203.2972** (fetched PDF `https://arxiv.org/pdf/1203.2972`):
   - p. 2, Section 1: "If G is a finite graph, the contact process on G dies out."
   - Theorem 1.1 (p. 3): for `d>=2`, `λ>λ_c(Z)`, exists `c>0` such that `inf_{T∈Λ(n,d)} log E[τ_T]/n >= c`.
   - Theorem 1.2 (p. 3): `τ_{G_n}/E[τ_{G_n}]` converges to unitary exponential for `G_n∈G(n,d)`.
   - Theorem 1.3 (p. 3): `inf_T P[τ_T >= e^{cn}] -> 1`.
2. **F. Ball, T. Britton, P. Neal (2016), "On expected durations of birth-death processes, with applications to branching processes and SIS epidemics", arXiv:1408.0641** (fetched PDF `https://arxiv.org/pdf/1408.0641`): exact duration equation (2.7) is labelled Theorem 2.1 (p. 7); SIS asymptotics are Lemma 3.2 (p. 11): critical `E[T^(N)] ~ (1/2) log N` eq. (3.13); supercritical `E[T^(N)] ~ sqrt(2π)/(λ-1) · exp((log λ - 1 + 1/λ)N)/sqrt(N)` eq. (3.14). **Locator discrepancy:** the A4 note cites "Theorem 1/Lemma 3"; content matches, label differs in this fetched PDF version.
3. **S. Abramsky and A. Brandenburger (2011), "The sheaf-theoretic structure of non-locality and contextuality", arXiv:1102.0264** (fetched PDF `https://arxiv.org/pdf/1102.0264`): §2.2 compatibility `s_i|U_i∩U_j = s_j|U_i∩U_j`; §2.5 empirical model as compatible family for `D_R E`; §3 global section `d|C=e_C`; abstract and §3: "contextuality, and non-locality as a special case, correspond exactly to obstructions to the existence of global sections"; §8 Theorem 8.1 equivalence with factorizable hidden-variable realization. OCS H1 note's definitions are a direct transposition (H1 §5, §7).
4. **R. W. Hamming (1950), "Error Detecting and Error Correcting Codes", Bell System Technical Journal 29(2):147–160** (fetched Yale mirror `https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf`): §3 p. 152 / Table III p. 153 seven-position single-error-correcting code has 16 code symbols (112 meaningless); §6 p. 156 at most `2^{n-1}` points distance >=2; §7 pp. 157–158 sphere-packing bound at most `2^n/(n+1)` spheres. Matches G1's ledger.
5. A web search (`Hamming 1950 Error Detecting and Error Correcting Codes sphere packing bound...`) located the Yale PDF and Bell System Technical Journal archive; search snippets were not used as claim evidence beyond locating the primary PDF.

Other external sources cited in the synthesis rely on the primary-source ledgers recorded in the lane notes (with read levels and locators): e.g., Harris (1974) via Valesin notes/Mountford et al.; Bezuidenhout–Grimmett (1990) abstract + restatement; Pemantle (1992), Huang–Durrett (2020), Jo (2025), Linker–Remenik (2020), Schapira–Valesin (2023), Gross et al. (2006), Fernley et al. (2023/2025), Doering et al. (2005), Darroch–Seneta (1965), Norris (1997), Gouda (2001), Clarke et al. (1999), Hamming (1950), Singleton (1964), Pérez-García et al. (2007), Aho–Beeri–Ullman (1979), Dittrich–Speroni di Fenizio (2007), Montévil–Mossio (2015), Varela et al. (1974), Halpern–Pearl (2005), Beckers–Halpern (2019), Klamt–Gilles (2004), Hordijk–Steel (2004/2015), Edelman–Gally (2001), Andrieux–Gaspard (2007), Altaner et al. (2012), Ball et al. (2016), Mountford et al. (2016), Abramsky–Brandenburger (2011), Segura (2026, abstract only; full text inaccessible). No claim of a new literature search beyond these recorded ledgers and the four primary re-checks above.

## 6. Key exact values used in the synthesis (authoritative sources)

| Value | Exact value / statement | Source |
|---|---|---|
| A1 K4 general block/E upper | `16·16^16 = 2^68 = 295147905179352825856`; sharp `16·4^16 = 2^36 = 68719476736` | A1 note; `data/raw.json` |
| A1 ring C4 | states 1,296; actions 24; D=M=12; q=1/3; general E `12^13 = 106993205379072`; sharp `3^12 = 6377292` | A1 note; `data/results.json` |
| A1 path P4 | states 432; actions 19; D=M=10; q=1/3; general E `10^10 = 100000000000`; sharp `3^10 = 590490` | A1 note; `data/results.json` |
| A1 survival at D | K4 `424317360169338102833797 / 1735308291965681664000000` (~0.244520); C4 `2997826217 / 17146080000` (~0.174840); P4 `27701 / 311040` (~0.089059) | A1 note; `data/raw.json` |
| A2 exhaustive | 216 kernels, 486 closed-E, 972 (E,O), 2,916 initial checks, 29,808 assertions, 0 failures; mini mean 136/43 | `general_extinction.py` run |
| A4 exact register means | K3 L1 `38767629/6265825`; K3 L2 exact rational in results (~6.717); C4 L2 (~7.117); K4 L1 (~11.680) | A4 note; `a4_survival_scaling/data/results.json` |
| B2 n=8 table | path8 diam7 κ1 sep1; cycle8 diam4 κ2 sep2; grid2x4 diam4 κ2 sep2; star8 diam2 κ1 sep1; complete8 diam1 κ7 none; cube_Q3 diam3 κ3 sep3; Wagner_M8 diam2 κ3 sep3; min unrecoverable damage 3 all | `b2_results.json`; `b2_verification.json` (74 checks, 9/9 tamper) |
| B3 exact relations | W4 direct/relay relation size 4; W5 dead/no-link relation size 2; W2 restricted interface relation size 4; B3 exact suite 989 checks | B3 note; `data/results.json`; `verify_study.py` |
| C1 exact scoring | 576 worlds, 33,408/33,408 fields, 0 mismatches; K6 iid 284 active-heterogeneous, 76 frozen; C6 iid 112/98/53 active pos/neg/zero, 97 frozen; 6/6 controls | `c1_rule_search/data/run_manifest.json`, evaluation report |
| C2 exact pipeline | 180 worlds, 132 queries, 1,716/1,716 fields, 13/13 leakage, verification 8/8, 17 unittest; 90 homogeneity checks / 258,336 triples | `c2_blinded_observer_evaluator/data/validation.json`, `verification.json` |
| C4 primary H1 | accuracy 193/216 = 0.893519 = majority; balanced 0.500; TP 0, FN 23, TN 193; L3 0.916667/0.857626 (18 TP,13 FP,5 FN); H2 False, H3 True, H4 False, H5 True | `c4_blinded_homogeneous/data/results.json` |
| C4 sensitivity positives | ACTIVE 148, GEN_INC 130, PN 52, CORE 29, FROZEN 29, DYN 23, GEN_UNIFORM 14; 125 ACTIVE not DYN | C4 README; results.json |
| D1 counts | 11,664 states, 38 actions; 716 closed, 466 same-support SM, 508 any-goal; 144/2,094 bridge kills; 30/2,094 extension rescue; 144/1,134 renewal kills; 1,080/1,920 preserve; 1,808 single-node restorable; 466 whole-support unrecoverable; 50 vacancy extend in 2; 0/348 maintenance-preserving extension-kill | `d1_results.json`; `--check` byte-identical |
| D2 counts | guarded singleton 12,416 cases 0 violations; D-closure guarded 3,632 cases 0; unguarded 17,320 controls; 19/19 tamper; 10 tests | D2 note; `d2_verify.py` |
| D3 digest | `0b6b868daface4e28d83a2a8f00f424fd766568f6cc82ef2420467f97f633d83` | `depth_families.py` run |
| E3 checks | 358 checks, 0 errors; 11 tests; path L5 all four goal probs 1/8, TV(UE,UH)=7/20, TV(UE,UC)=7/16; cycle L6 UE=US=11/32, UH=53/156, UC=19/56 | `check_e3.py` run; E3 README |
| E4 checks | 104 checks, 0 failures; A8 unrestricted log2(8/7) vs state-only 3 or 1 bits | `scheduler_checks.py` run |
| F2 checks | 31/31 checks; exact N=6..16 rational values; λ=1 N=6 54505/8748 vs fixed CP 1645/972; N=16 ≈38.4557 vs 2.1224; numerical slopes flagged 0.0873/0.2280/0.5225 | `check_f2.py` run; results.json |
| G1 checks | 153 grouped checks, 0 mismatches; capacity theorem; L1 census 2^4 `{1:0,2:2,3:5,4:4,5:7,6:10,7:9,8:8}`; n_min unknown `{2:3,3:5,4:5,8:6,16:7}`; alphabet sums `{2,4,6,6,8,8,8,8,9,10,10,10,10,10,10,10}` | `verify_g1_results.py` run; G1 note |
| G3 checks | 67 grouped checks, 0 mismatches; R4/P4 survival 15/16 vs 5/16, rounds 16 vs 16/11; C1/C2 survival 3/8 vs 1/2; n=4 maxima 16,8,2,2,1 | `verify_results.py` run; G3 note |
| H1 checks | 3,375 → 405/165/240; path 99/99; sector 27 = 11 viable + 16 obstructed; NNN extension 0/9 vs EEE 9/9 (6 nontrivial) | `verify_toy.py` run; H1 note |
| H2 checks | 100/100 two-state zero current; 3,756 nonzero-affinity / 340 zero-affinity; D mu_J/mu_T, currents 7/55 and 1/2, sigma, committor 9/10; 13 tests | `test_csm_foundation.py` run; H2 note |

## 7. Evidence labels, exactness and anti-inflation notes

- Exact finite results are integers/rationals as recorded in the notes/data; decimals in notes are displays only (marked ≈/approx in synthesis). QSD eigenvalue diagnostics in A4 and sparse larger-N F2 numerics are explicitly labelled numerical diagnostics with reliability cuts; they are not proof of scaling laws.
- Per-subprogram verifier/test counts (A1 144 checks; B3 989; C2 1,716 fields/13 leakage/8 verification checks; D2 19 tamper probes; E3 358 checks; E4 104 checks; F2 31 checks; G1 153 checks; G3 67 checks) are reproducibility scaffolding, not conceptual progress and not a unified Round-2 gate. **No gate totals are invented or claimed.**
- The synthesis did not run C1/C2/C4 generation/evaluation scripts because they write artifacts; committed JSON results were read and cross-checked against notes. B2's verifier writes `b2_verification.json` and was not rerun; committed values were read.
- No external literature theorem is used as proof of a new Round-2 result beyond the declared correspondences in the lane notes; all external claims are reference/prior-art or non-transfer boundaries.
- No physical, quantum, gravitational, curvature, dimension, agency, evolutionary-selection or universe-resemblance claim is made.

## 8. Residual risks and limitations

1. **Finite/model scope.** All Round-2 results are for declared finite state spaces, supports, rule families, damage processes or rate laws; no universal or asymptotic claim beyond explicitly proved/cited families. Full Lane-C asymptotic scaling, FACM infinite-volume/local-lattice thresholds, and general representation-invariant predictors remain open.
2. **Incomplete subprograms.** A3, B1, B4, E1, F4, G2, G4 are absent; Program B's matched-cost endogenous connectivity, Program E's complete scheduling-information theory, Program F's FACM asymptotics and Program G's general predictors are incomplete. No missing result is inferred.
3. **Negative/limited discovery.** C4 primary H1 failed at L=2; H2/H4 not supported; broad targets matched by nulls; single-agent procedural blinding; supplied topology. C1/C2 exactness is definitional/pipeline validation. No independent human-team blinded discovery is claimed.
4. **Supplied structure.** B2/B3 use supplied adjacency/protocol links; D1 uses supplied complete pair opportunity and symmetric nucleation; D3 uses a supplied core/seed; F2 is complete-graph/mean-field; H1/H2 are hand-specified finite covers/laws. No endogenous autonomous origin is demonstrated.
5. **Method/provenance.** C2/C4 shared-parent directory collision (C4 prereg rewritten identically in isolated subdir); B2 unblinded single-worker calibration; D4 and F3 note-only; H2 used H1 README only; A4 external locator label discrepancy (Theorem 2.1/Lemma 3.2 fetched vs Theorem 1/Lemma 3 in note; content matches); Segura (2026) full text inaccessible (H1 priority unresolved).
6. **Lean partial; no unified gate.** Concurrent `Round2Central.lean` formalizes only the generic finite uniform-enabled extinction obstruction and a 2-state witness/boundary (compile rc0; 12 standard-axiom checks); A1 `LEAN_READY_STATEMENTS.md` (Lane-C rank/instantiation) is uncompiled and D3/D4/E3/F2/G1/G3/H1/H2 have no Lean formalization. Protocol artifact sets are partial; concurrent `VERIFICATION_ROUND2.md` reports `verification_core.py selftest` 31/31 and `validate` failing every lane dir; no unified Round-2 gate/benchmark validation and no gate totals claimed.
7. **Non-uniqueness/relativity of necessity and attribution.** D4 N2 is model/ablation/disturbance-relative; N3 class-level necessity open; E2/E4 attribution depends on declared baseline/prior/cut/policy class; trace quotient is representation-relative. These are recorded as boundaries, not defects to hide.
8. **Synthesis is a reading of the existing records.** This synthesis adds no new theorem or experiment; exact claims trace to lane notes/data/verifiers. Where a note's locator or count differs across versions, the discrepancy is recorded above.
