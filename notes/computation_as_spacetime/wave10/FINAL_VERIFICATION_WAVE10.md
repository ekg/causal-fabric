# Wave-10 Final Post-Synthesis Verification

*Final post-synthesis verification of Wave 10 and manuscript Draft 0.10, isolated worktree at HEAD `ae63daafeaf1dc34f0d17cd522bfd19845cfc817` (`Wave 10: status ledger, Draft 0.10 with section 19, orchestration record`). Verifier: `research-worker` subagent. Wave-9 baseline `61833272`. Python 3.12.3, git 2.43.0. `DIRECTION.md` was read in full first, then `WAVE10_BRIEF.md`, `SYNTHESIS_WAVE10.md`, `STATUS_WAVE10.md`, `ADVERSARIAL_REVIEW_WAVE10.md`, `VERIFICATION_WAVE10.md` (+ §8 addendum), `W10_AUDIT_FIXES.md`, `ORCHESTRATION_LOG.md`, manuscript Draft 0.10 (header, change-log row 0.10, §19, and baseline comparison), all W10-A–J notes/labs, and W10-I Lean artifacts. No lane note/lab/result/table, prior-wave file, manuscript, Lean source, `ORCHESTRATION_LOG.md`, status file, or official `run_eval/` file was modified by this pass; no commit; no staged files; only this note was written. Temporary verification mirror `.w10final_tmp/` and the partially materialized `proofs/lean_mathlib/.lake/` were removed before the final hygiene check.*

**Evidence labels.** **[H]** file/JSON/hash read back in this pass; **[E]** exact command rerun in this pass with RC/count/hash recorded; **[V]** verifier/protocol JSON parsed and validated; **[I]** inherited documented value (main-checkout Lean PASS) not independently rerun here; **[R]** residual risk/verification limitation; **[O]** open. Check, test, theorem, probe, module, lane and hash counts below are reproducibility/audit evidence only, not progress on the central question.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints—and which global causal/spacetime structures are compatible with or forced by local computational relationships? This final verification does not reopen the mathematics; it checks whether the Wave-10 artifacts and Draft 0.10 that claim to address or bound that question are in scope, reproducible, correctly hashed, audit-corrected, honestly scoped and mutually consistent before the Wave-10 integration commit.
2. **Alternatives and assumptions held open.** All Wave-10 carriers remain declared specializations: typed meaningful-regularity grammars; infinite-rank/oracle/restricted-syntax semantic classes; Petri/VASS/Büchi boundary objects; convex-presheaf CTX/CNS comparison data; saturated 2-truncated typed PESs; finite graph/DAG/hypergraph carriers with supplied interfaces; declared use–decay dynamics; synthetic turnover-assembly blinded fabrics; finite Lean cores; finite well-founded two-label causal-fabric presentations. No global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame or quantum-gravity/curvature/agency/selection claim is installed or verified here.
3. **What counts as advance, boundary or failure for this pass.** *Pass:* every executable lane command reproduces its recorded counts and byte-identical hashes; scope/preservation is intact; the official W10-H snapshot and 11 protocol-bound hashes match; the E1–E4/G1–G5 corrections are present with no live stale error claim; historical review/verification text is preserved; status/manuscript/orchestration are internally consistent; non-completion and open-item language is intact. *Boundary:* the disclosed class-indexed/finite-window limits, the W10-H narrow S4b margin, and the isolated-worktree Mathlib-cache blocker for the W10-I full Lean rerun. *Failure:* a non-reproducible result/hash, altered official `run_eval`, unauthorized/prior-wave edit, live uncorrected audit error, missing/stale historical record, staged/untracked leftovers, or counts presented as conceptual progress.
4. **Avoiding proxy progress.** The counts below (22/22, 114/114, 37/37, 63/63, 24 modules, 2237 constants, 1311 theorems, 1036 probes, etc.) are audit evidence only. The substantive checks are exact reproduction, scope preservation, protocol/hash integrity, audit-correction presence, and whether open items and non-completion are stated honestly. No count here is treated as conceptual progress.
5. **Unresolved and redirection.** No Wave-10 open item is closed by this verification. W10-A/B sharpen/redirect but do not resolve the meaningful-regularity/anti-spectator escape routes (no positive witness); W10-C leaves the verified positive ULRF table open; W10-D leaves ALT-E absent and constructs no common cohomology; W10-E settles saturated 2-truncated typed PES coverings only; W10-F forces robustness values/inequalities but no representation-invariant intrinsic value and leaves monotone necessity/expressiveness open; W10-G supplies a declared A6 law with the intermediate window open; W10-H is a declared finite synthetic-class boundary with 40 effective sources and narrow S4b margin; W10-I formalizes finite W9-A/W9-J cores with manual correspondence; W10-J is a finite well-founded basis-relative reformulation with no positive relative witness. The overall program is **not completed**.

---

## 1. Verdict

**PASS-with-gaps (verification-coverage gap only; no artifact, scope, protocol, hash or consistency defect found).**

- **Repository hygiene/scope: PASS.** 91 paths changed since `61833272` = 87 added (69 experiment files + 17 Wave-10 notes + `Wave10Formal.lean`) and 4 modified (`manuscript_causal_fabric.md`, `proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md}`); no disallowed path. Prior waves and `claims.tsv` are byte-identical to `61833272`. `git diff --check` RC 0; 0 staged files; 0 symlinks; no untracked leftovers after cleanup (only this new note).
- **Manuscript Draft 0.10: PASS.** Diff is exactly three hunks: header Draft 0.9→0.10, one added change-log row 0.10, appended §19. Programmatic check: restoring the baseline header line and removing the 0.10 row makes the pre-§19 text **byte-identical** to baseline `61833272` (§§1–18 preserved; baseline has no §19). Header, change-log row, §19, `STATUS_WAVE10.md` and `ORCHESTRATION_LOG.md` are internally consistent for a pre-final-verification state (all state final post-synthesis verification pending).
- **Ten lanes: PASS.** W10-A–G and W10-J producers/checkers/tests reran RC 0 from mirrored directories with recorded counts and byte-identical reconstructed `results.json`/tables; W10-H official snapshot hashes/fields/evaluation/blinding audit match and copy-only verifier + 4 pytest pass; W10-I preserved verifier JSON statically validates (24 modules, 2237 constants, 1311 theorems, 1036 probes, 0 violations) and the recorded main-checkout PASS is inherited.
- **W10-H: PASS.** Official `run_eval/verification.json` SHA-256 is exactly `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031` with `verified_utc = 2027-01-02T11:31:30.867188Z`; all 11 protocol-bound hashes match; evaluation 63/63 pass; blinding audit 12/12; independent verifier run only on a byte copy (`ok=true`, `n_checks=63`, `n_verified_checks=20`, `n_statuses_recomputed=63`, no failures/mismatches); 4 pytest pass.
- **Audit corrections: PASS.** E1/G5/G1 (W10-A), E2/G3 (W10-F), G2 (W10-B), E3/E4/G4 (W10-H/I) are present in the live notes/READMEs/synthesis/status/manuscript §19; no live claim asserts a corrected error. `ADVERSARIAL_REVIEW_WAVE10.md` and the pre-fix `VERIFICATION_WAVE10.md` text are preserved unedited as history.
- **Open-item/non-completion/no-physical-claim language: PASS.** All notes/synthesis/status/manuscript carry explicit `[O]` items, non-completion statements and no-physical/quantum-gravity/curvature/dimension/agency/selection/novelty qualifications; counts are labelled audit evidence/attestation/verification coverage only.
- **Gap [R] (verification coverage only).** The W10-I full Lean verifier was **not** re-executed in this isolated worktree: `proofs/lean_mathlib/.lake` was absent and dependency materialization exceeded the timebox (exact command and RC 124 below). The preserved `cf_verify_w10.json` was validated statically and cross-checked against the Lean sources/docs; the previously recorded 24/24-module/2237/1311/1036/0-violation PASS in the integrated main checkout is inherited (`W10_AUDIT_FIXES.md` §7, `VERIFICATION_WAVE10.md` §8, `STATUS_WAVE10.md`, Lean README/CORRESPONDENCE).
- **Minor bookkeeping observation (non-blocking, not edited).** `STATUS_WAVE10.md` says the integration pass made no commit and `ORCHESTRATION_LOG.md`/Draft 0.10 mark the "Wave-10 integration commit" pending, while HEAD `ae63daaf` is the status-ledger/Draft-0.10/orchestration commit. These statements were written before that commit and remain accurate about the still-pending *post-final-verification* integration commit; no action was taken because status/orchestration logs are read-only for this pass.

---

## 2. Repository hygiene, scope and manuscript preservation

All commands run from the worktree root with relative paths.

| Check | Exact command | Observed |
|---|---|---|
| Changed paths vs Wave-9 baseline | `git diff --name-status 61833272 HEAD` | 91 paths: 87 `A`, 4 `M`; all under `notes/computation_as_spacetime/wave10/` (17), `experiments/computation_as_spacetime/wave10/` (69), `proofs/lean/CausalFabric/Wave10Formal.lean` (1 new), manuscript (1), authorized Lean docs/integration (3) |
| Disallowed-path filter | filter changed paths against authorized prefixes | **NONE** |
| Prior waves byte-identity | `git diff --stat 61833272 HEAD -- notes/computation_as_spacetime/wave{1..9} experiments/computation_as_spacetime/wave{1..9}` | empty (0 files) |
| `claims.tsv` byte-identity | `git diff --exit-code 61833272 HEAD -- claims.tsv` | RC 0, empty diff |
| Whitespace/conflict check | `git diff --check` | RC 0, no output |
| Staged files | `git diff --cached --name-only \| wc -l` | `0` |
| Symlinks in Wave-10 notes/labs | `find notes/computation_as_spacetime/wave10 experiments/computation_as_spacetime/wave10 -type l \| wc -l` | `0` |
| Working-tree status at end | `git status --short` | only `?? .w10final_tmp/` during the pass (removed before final check); after note write only `?? notes/computation_as_spacetime/wave10/FINAL_VERIFICATION_WAVE10.md` |
| Official experiment manifest (69 files) | `find experiments/computation_as_spacetime/wave10 -type f -print0 \| sort -z \| xargs -0 sha256sum` before vs after all reruns | **identical** (`diff` RC 0) — no official lane artifact or `run_eval` file modified |
| `__pycache__` under tracked worktree | `find . -path ./.w10final_tmp -prune -o -name __pycache__ -print` | none |

**Manuscript preservation [E]/[H].** `git diff --numstat 61833272 HEAD -- manuscript_causal_fabric.md` = `78 1`; hunks only at the header line, the added change-log row 0.10, and the appended §19. Programmatic check: after substituting the baseline Draft-0.9 header line and deleting the single `| 0.10 (Wave-10 consolidation) |` row, the text before `\n\n---\n\n## 19. Wave-10 consolidation` is **byte-identical** to `git show 61833272:manuscript_causal_fabric.md` (length 342587 vs baseline 342588 incl. trailing newline); baseline has no §19. Draft 0.10 header, change-log row 0.10 and §19 all present.

**Internal consistency [H].** Draft 0.10 header, change-log row 0.10, §19.1–§19.14, `STATUS_WAVE10.md` and `ORCHESTRATION_LOG.md` agree on: baseline `61833272`; checkpoints `b45492de` (lane artifacts), `bc97519b` (synthesis/review/verification + restored official W10-H snapshot), `1512bb01` (audit fixes); all ten lanes A–J delivered; W10-K synthesis, adversarial review (E1–E4/G1–G5), independent verification (PASS-with-gaps + §8 addendum), audit-fix pass, restored W10-H snapshot and main-checkout Lean PASS; final post-synthesis verification pending at note-write time; overall program not completed. No positive physical/completion claim appears. The only timeliness observation is the bookkeeping note in §1 above.

---

## 3. Lane-by-lane executable reruns and recorded hashes

Method: the Wave-10 experiment subtree was copied to `.w10final_tmp/experiments/computation_as_spacetime/wave10/`; all producers/checkers/tests ran there with `PYTHONDONTWRITEBYTECODE=1` and bounded `timeout`, so official artifacts were never rewritten. The 69-file official manifest before/after is identical. Every lane RC was 0 unless stated.

| Lane | Exact commands (from mirrored lane dir unless shown) | Observed results | Reconstructed artifact SHA-256 (matches official) |
|---|---|---|---|
| **W10-A** | `python3 meaningful_lab.py ../../../../w10a_results.json`; `python3 check_meaningful.py ../../../../w10a_results.json`; `python3 -m unittest discover -s tests -v` | producer `checks: 22/22 all_checks_pass=True`; checker `INDEPENDENT CHECK PASSED (24 checks)`; `Ran 7 tests ... OK` | `results.json` `8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405` |
| **W10-B** | `python3 w10b_lab.py ../../../../w10b_results.json`; `python3 check_w10b.py ../../../../w10b_results.json`; `python3 -m unittest discover -s tests -v` | `checks: 114/114 all_checks_pass: True`; `ALL CHECKS PASSED (87 independent checks)`; `Ran 6 tests ... OK` | `results.json` `51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015` |
| **W10-C** | `python3 w10c_ulrf.py`; `python3 -m unittest discover -s tests -v` | exit 0 `ALL_CHECKS_PASS: True`; `V_1` counts `[1,1,2,4,9,21,51,127,323]`, invariant mismatches 0, ordered prefix 125/0, extensions 38/0 bad, pumping 1106 decompositions/0 survivors, Büchi replay 10 visits, Dickson end `(1,0,11)`; `Ran 7 tests ... OK` | `results.json` `c577cbb4868481e07d457a0868af9266682a6d7c1d2cc4a56dd8a5c7a5338d42`; `tables/V1_petri.json` `e1225dad6cf072a3c2883605610f2039faaa27ecc46c74f1208e96fce4fb6d92`; `tables/Buchi_example.json` `6d18ab6de13e17ae69279878fa358efed7fb9301dfb5f72e6d2460f19c5ca4f5` |
| **W10-D** | `python3 experiment.py`; `python3 check.py`; `python3 -m unittest tests/test_w10_d.py -v` | `all_checks_pass: True`; `CHECK OK`; CHSH `rank_A=9`, `linear_sol_dim=7`, uniform feasible True / quantum False; CNS signed weights `(1,-1),(0,1/2),(0,1/2)`, `p_succ (1/2,1/4)`; parity sections 0/gap 1; Mermin 0/512; T14 independent True; `Ran 4 tests ... OK` | `results.json` `bae82a8055a394f1894799270d75ed402800464f8ea711f951b0e2b7529ceb2c` |
| **W10-E** | `python3 minimum_base_w10.py`; `python3 check_results.py`; `python3 -m unittest -v test_minimum_base_w10.py` | producer `dictionary_mismatches: 0`, `family_rows: 15`, `m_ge_1_non_graph_rows: 12`, all flags true; checker `ALL W10-E CHECKS PASSED; group_size=4 orbits=4 nonrev+1rev, family rows=15, dict instances=12628`; `Ran 7 tests ... OK` | `results.json` `be2542d30d4f89881f94be9a5d64cdff4fe57e32b1e8b1f27856538bb46e92a8` |
| **W10-F** | from mirror root: `python3 experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py`; `python3 -m unittest experiments/.../W10_F_intrinsic_geometry/tests/test_w10f_intrinsic_geometry.py -v` | producer `checks: 37/37`; `Ran 7 tests ... OK` | `results.json` `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66` |
| **W10-G** | from mirror root: `python3 experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/w10g_lab.py`; `python3 -m unittest discover -s .../W10_G_endogenous_coupling/tests -p 'test_*.py' -v` | producer `checks_passed: 7`, `checks_total: 7`, all groups true; `Ran 8 tests ... OK` | `results.json` `5bf5b867548c2838ccaf32a3ab8d4b67584c67959cfc2173d1926b3de9a8bbc4` |
| **W10-J** | from mirrored lane dir: `python3 w10j_lab.py`; `python3 independent_check.py`; `python3 -m unittest -v test_w10j.py` | producer exit 0 (`b2_roles=16`, `completed_fabrics=64`, `presentations_total=216`, `repair_no_uniform=true`, `swap_min_support=1`); checker `checks_total=38, checks_passed=38, digest_match=true, ok=true`; `Ran 6 tests ... OK` | file `results.json` `381e871d559ad6cfeec5b789f00ab3151215cd9ca3b9e47897552a972ed26b67`; internal canonical digest `e91273b2f50725119c68ca1a9cf14eee7ec2b1bb6de2515d9c4f0de39436f0aa` (matches note/README) |
| **W10-H** | see §4 | copy verifier RC 0, blinding RC 0, `4 passed` | official `run_eval/verification.json` `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031` |
| **W10-I** | see §5 | static JSON validated; full Lean rerun RC 124 (blocked) | `cf_verify_w10.json` `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8`; `Wave10Formal.lean` `af720937e08e245cff5ac21f1db3c8ac21b2c094b5d9f11bf67aa8b10dfab4a4` |

All reconstructed `results.json`/tables are byte-identical (same SHA-256) to the committed official artifacts; the W10-J note's recorded `e91273b2…` is its internal canonical content digest, and `independent_check.py` confirmed `digest_match=true`. The W10-H `run_experiment.py` was deliberately not rerun: it generates a new salt/timestamps and would not reproduce the official record; its frozen scripts/calibration/preregistration hashes and the copy-only verifier/blinding chain were checked instead.

---

## 4. W10-H — blinded Round 5 protocol, hashes and copy-only verification

All official artifacts under `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval/` were read only; the verifier and blinding audit ran against a byte copy `.w10final_tmp/run_eval_copy/`. `independent_verify.py` was **never** invoked on live `run_eval` in this pass.

**Official snapshot and fields [H]/[V].**

- `run_eval/verification.json` SHA-256 = **`0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031`** (exact match to required value and note/README/status/synthesis); `verified_utc = 2027-01-02T11:31:30.867188Z`; `ok=true`; `n_checks=63`; `n_verified_checks=20`; `n_statuses_recomputed=63`; `failures=[]`; `metric_mismatches=[]`; `status_mismatches=[]`; `verifier_self_hash = be5db8d52fadf752c03ef1b56c1b5191907c082d411ad4ccebac3b15d66c6e59`; `verifier_self_equals_prereg=true`; `verifier_self_equals_committed=true`; `fresh_observer_runs` official/permuted/relabel all `160/160`; `recomputed_truth_rates` `C=1.0, X=0.0, D=0.3, M=0.6`; `recomputed_construction_checks` all `40/40` entries.
- Timing chain: `commitment/truth_commitment.json` `created_utc 2027-01-02T11:31:27.154614Z`; `commitment/salt_reveal.json` `revealed_utc 2027-01-02T11:31:28.522972Z` (`observer_end_max_utc 11:31:28.433627Z`); `commitment/prereveal_commitment.json` `persisted_utc 2027-01-02T11:31:28.526982Z`; `evaluation/evaluation.json` `generated_utc 2027-01-02T11:31:28.780635Z`; `protocol_log.phase_order` completes `2027-01-02T11:31:28.963354Z`; official verification `verified_utc 11:31:30.867188Z`.
- Evaluation: SHA-256 `08078a8d64c30b5bc3c1c50ac2d685c3f1b26d08f61fe225bd88a015ef1aff74`; `n_checks=63`, `n_passed=63`, `failed_checks=[]`, `prereg_all_checked_pass=true`; all 63 recorded check statuses are `pass` (no honest misses; narrow S4b margin `0.575` vs lower edge `0.55` is recorded, not tuned).
- Blinding audit: SHA-256 `5a2ba94b79b07805aca988683366957bd91a749e7da8b6d78c4fc3defbcd180f`; `ok=true`, 12/12 checks true (`salt_absent_*`, schema leak scan clean, salt reconstruction 160/160, permutation/relabel identical, without-salt chance-level, etc.).
- Frozen/implementation hashes: `PREREGISTRATION.md` `8d457d582929c595ab9793f11a9a1623c977b047c0763405175dc15148b2b2c8`; `frozen_calibration.json` `52e256b9c4fdf5d2e5298d9359472330c0b6594173ec4e97e44cfe1621e4bfb9`; `independent_verify.py` `be5db8d52fadf752c03ef1b56c1b5191907c082d411ad4ccebac3b15d66c6e59`; `run_eval/protocol_log.json` `66931603b90cacb8c0d832a075c48fd16a2da515437ffec209d0d456ea4ff9bd`.
- **All 11 protocol-bound hashes in `protocol_log.artifact_hashes_final` match on-disk files (11/11):** `audits/permutation/predictions.json` `5cddd0704690545ac00cec929a87cbffbae6fc55f234f94056765f7e3ebeb02a`; `audits/public_id_relabel/predictions.json` `31c9b5c5171e78afdc5919f0a9013f29c3ec3b149f48eeaad0f1922a96f038cb`; `blinding_audit.json` `5a2ba94b…bcd180f`; `commitment/prereveal_commitment.json` `274ff6b7ad32d1fd039d7d6f7137d83d4d8572dc7c1f292b1828e5c7648effbf`; `commitment/salt_reveal.json` `d9cb851a1ba59d4a5297489c9026a06df1dba56aa70eeed44ce3d9516e8ff451`; `commitment/truth_commitment.json` `b89159cbb1209e6d9c00f2918330f078d9f5299e4685411fbeab6077cb484fb0`; `evaluation/evaluation.json` `08078a8d…f1aff74`; `observer_self_report.json` `d83413e49741d61a861740f175a8d1207bb684fbc1b92bc6d7913d496667d2bc`; `predictions.json` `5cddd070…ebeb02a`; `private/truth_private.json` `95f8c836b32039ba45a18b198f87caf5364fe722e9f0ce5f83355162fb9d052b`; `public/public_fabrics.json` `e3d1ed61b5f56e90fbf1d6d9e1410bdb4bde6eaacd07572e546a68c04ee7b9d0`.

**Copy-only reruns [E]/[V].**

```bash
cp -a experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval .w10final_tmp/run_eval_copy
cd .w10final_tmp/experiments/computation_as_spacetime/wave10/W10_H_blinded_round5
TMPDIR=../../../../tmp PYTHONDONTWRITEBYTECODE=1 timeout 300 python3 -I -B independent_verify.py ../../../../run_eval_copy
TMPDIR=../../../../tmp PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -I -B audit_blinding.py --run-dir ../../../../run_eval_copy
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m pytest -q -p no:cacheprovider
```

- Independent verifier: RC 0; printed `{"failures": [], "metric_mismatches": [], "n_checks": 63, "ok": true, "status_mismatches": [], "verifier_self_equals_prereg": true}`; copy report `n_verified_checks=20`, `n_statuses_recomputed=63`; copy `verified_utc = 2027-01-02T12:2xZ` (timestamp volatile), copy SHA-256 `7c72e2fa4cf059a2816d202e51f1346b4f92340b59b377e0cc36987834b265b5`; **copy report equals official report except `verified_utc`** (programmatic comparison). Official file hash remained `0c77b35a…` throughout.
- Blinding audit on copy: RC 0, `ok=true`, all 12/12 true; copy hash `5a2ba94b79b07805aca988683366957bd91a749e7da8b6d78c4fc3defbcd180f` = official.
- Pytest: RC 0, `4 passed in 0.34s`.
- Conclusion: E3 hash/provenance fix holds; `verification.json` is timestamp-volatile by construction, the official 11:31 snapshot is intact and all 11 protocol-bound hashes are root-independent and matching; notes/README correctly warn to use a copy and record `n_checks=63`/`n_verified_checks=20`/`n_statuses_recomputed=63` (G4).

---

## 5. W10-I — Lean verifier: static validation and isolated-worktree blocker

**Preserved report static validation [H]/[V].** `experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json` SHA-256 = `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8`; schema `causal-fabric-lean-verification-v1`; scope `proofs/lean/CausalFabric`; `generated_utc 2027-01-02T11:30:11Z`; toolchain `leanprover/lean4:v4.37.1`; `passed=true`; `failures=[]`.

| Gate | Report value |
|---|---|
| Modules | 24 declared; `per_module` 24 entries, **all return codes 0**; `compile.all_ok=true` |
| Static scan | 24 files scanned, `forbidden_hits=[]`, `advisory_hits=[]`, `status=pass` |
| Topology / integration | pass; `Integration.lean` present, 23 imports including `CausalFabric.Wave10Formal`, `missing_imports=[]`, return code 0, audit status pass |
| Axiom audit | `AXIOM_AUDIT_STATUS pass checked=2237 theorems=1311 violations=0`; allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; `violation_count=0` |
| Public axiom probes | `requested=1036`, `observed=1036`, `missing=[]`, `violations=[]`, `status=pass` |

**Source/doc cross-checks [H].** `Wave10Formal.lean` SHA-256 `af720937e08e245cff5ac21f1db3c8ac21b2c094b5d9f11bf67aa8b10dfab4a4`; raw token scan for `sorry|admit|native_decide|unsafe|axiom` finds **no hits**; `Integration.lean` SHA-256 `11e15f463b8747810d661b1cffcc03ec6972b435f99c707e255297086233d59c`, imports `CausalFabric.Wave10Formal` and contains exactly **17** `#print axioms CausalFabric.Wave10Formal.*` anchors (diff vs baseline shows only the import, header Wave-9→10 wording, and those 17 anchors); `README.md` SHA-256 `d164742ac9a97edd2001c92604de3d0f7a219b11e6e1a08691562bafe406e1f8` and `CORRESPONDENCE.md` SHA-256 `48cb208f7db74328759ad8277124c780f766e9acea7246aec38098a5d4458ee5` both record the 24-module/2237/1311/1036 snapshot, allowed axioms, `Wave10Formal` scope, manual correspondence, unformalized items, and post-audit main-checkout PASS. No Lean source was edited in this pass.

**Full verifier attempt and blocker [E]/[R].** At pass start `proofs/lean_mathlib/.lake` did **not** exist (no Mathlib dependency cache in this isolated worktree). The exact W10-I command (with `--json-out` redirected to a temporary path to avoid overwriting the official snapshot, and `timeout` wrappers added) was:

```bash
mkdir -p proofs/lean_mathlib/.lake/tmp
TMPDIR=proofs/lean_mathlib/.lake/tmp timeout 45 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out .w10final_tmp/cf_verify_w10_rerun.json --timeout 15
```

Outcome: **RC 124** (timed out; no JSON produced) while Lake materialized pinned dependencies into `proofs/lean_mathlib/.lake` (204 MB partial tree; packages `Cli`, `LeanSearchClient`, `batteries`, etc.). The full run requires a Mathlib cache/download and compile beyond this 25-minute verification timebox. The partial `.lake` directory was removed after the attempt (`rm -rf proofs/lean_mathlib/.lake` only; confirmed absent). The preserved report is therefore independently cross-checked statically but **not independently recompiled here**. Inherited evidence **[I]**: `W10_AUDIT_FIXES.md` §7, `VERIFICATION_WAVE10.md` §8, `STATUS_WAVE10.md`, `SYNTHESIS_WAVE10.md` and the Lean README/CORRESPONDENCE record a full verifier **PASS in the integrated main checkout** with the same counts (24/24 modules, 2237 audited constants, 1311 theorem constants, 1036/1036 probes, 0 forbidden/advisory hits, 0 violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`), resolving verification gap G2. No Lean source or report file was changed by this pass.

---

## 6. Audit corrections E1–E4 / G1–G5 — presence and no live stale claims

Verified by reading the corrected notes and grepping all Wave-10 notes/READMEs, synthesis, status and manuscript for the old error formulations. All occurrences of old error text are confined to the preserved historical review (`ADVERSARIAL_REVIEW_WAVE10.md`), the preserved pre-fix part of `VERIFICATION_WAVE10.md`, and the audit-fix record's descriptions of what was corrected. No live claim asserts a corrected error.

| Finding | Live correction verified [H] | Lab/artifact hash unchanged? |
|---|---|---|
| **E1/G5/G1 — W10-A** | Definition 2.3 MR3 requires `δ_n(x_n^C \| d_n) = O(log n)` with explicit note that conditioning on design/length index costs `O(log n)` and no uniform `O(1)` claim is made; Theorem 3.1 is titled for the corrected `MR-OG` with `MR3` tolerance `O(log n)` and says the witness would fail a literal `O(1)` requirement; Theorem 5.2 states explicit DPC-i (lift), DPC-ii (projection), DPC-iii (content compatibility) with `κ_G=O(1)` and proves both directions under DPC, noting the declared lab mapping satisfies DPC; §6–§9 and closing summary carry `O(log n)`/DPC qualifications and no anti-spectator claim; 16 `O(log n)` and 15 `DPC` mentions | yes — `results.json` `8a9c8fe7…a5f405` |
| **E2/G3 — W10-F** | Theorem C(4) exhibits genuine edge-maximal `K_4−e` on `{0,1,2,3}` plus low adjacent pair `{4,5}` attached `4–2`,`5–3` (degrees `(3,3,3,3,2,2)`, `E=8`, `β₁=3`, `λ=2`, zero addable edges; one of the census's 180 maximal non-regular `E=8` graphs) and explicitly warns `K3,3−e` has degree-2 non-adjacent endpoints and is not edge-maximal (belongs to the 1410 addable graphs); corollary is now “sufficient pinning; expressiveness left open” (vertex-saturation sufficient; necessity/positive-clause expressiveness open; 180 `E=8` maximal graphs noted); single-atom profile has **2** semantic fibers; no live “only way”/“4 semantic fibers”/`K3,3−e` maximal claim | yes — `results.json` `fc8d0ef2…8ed66` |
| **G2 — W10-B** | Definition 5.1 defines `OG_0^O`, `GA^O`, `Nov^O`; unqualified `Nov`/`OG_0`/`GA` are the original effective-data predicates; Theorem 5.2(2) states `T_R` is an external-stream datum **outside `R_eff`** satisfying unrelativized `Nov`/`OG_0` while relative to `O=R` its trace is `O`-computable so `Nov^O` fails and `OG_0^O` does not hold; Theorem 6.1(1) separates the rank/effectivity-independent ceiling from the fixed-finite-stage-program gadget reduction and leaves the non-effective branch-dependent stage template `[O]`; no live “unrelativized `OG_0` holds in the `O`-effective class” claim | yes — `results.json` `51b0352c…1bed015` |
| **E3/E4/G4 — W10-H/I** | Official `run_eval/verification.json` is the restored 11:31 snapshot with exact SHA-256 `0c77b35a…00ce10031` and `verified_utc 11:31:30.867188Z`; all 11 protocol-bound hashes match; W10-H note/README and synthesis/status/manuscript §19 state `n_checks=63` (recomputed pre-registered statuses), `n_verified_checks=20` (verifier protocol/extra predicates), `n_statuses_recomputed=63`; notes/README include E4 path-provenance notes for original isolated-worktree absolute paths in `protocol_log.json` (`66931603…` unchanged) and `cf_verify_w10.json` (`99b40dd8…` unchanged), warn not to run `independent_verify.py` on live `run_eval`, and W10-I note/Lean README record the path provenance and main-checkout PASS | yes — all official/lab/Lean-snapshot hashes unchanged |
| **History preserved** | `ADVERSARIAL_REVIEW_WAVE10.md` retains E1–E4/G1–G5 and the stale `fe9c74c9…` observation unedited; `VERIFICATION_WAVE10.md` retains its historical pre-fix PASS-with-gaps text unedited with the dated §8 addendum appended; `W10_AUDIT_FIXES.md` records the changes and explicitly preserves `ADVERSARIAL_REVIEW_WAVE10.md` as the historical review | yes |

Additional correction checks: W10-F note states vertex-saturation necessity/`ℒ_I^+` expressiveness open (not “only way”); W10-A closing summary says not an anti-spectator witness and `F_struct⊗G` satisfies corrected `MR-OG` under DPC; W10-B limitations keep the non-effective branch-dependent stage template open; W10-H README repeats counts/provenance; no W10-I lab JSON link to Lean is claimed.

---

## 7. Open items, non-completion, and no-proxy-progress consistency

- **Non-completion / no physical claim [H].** Every Wave-10 lane note, `SYNTHESIS_WAVE10.md`, `STATUS_WAVE10.md`, `WAVE10_BRIEF.md`, `ORCHESTRATION_LOG.md`, and Draft 0.10 §19 carries explicit non-completion and/or no-physical-claim language (e.g., no physical spacetime, quantum-gravity, curvature, Lorentzian, spatial-dimension, agency, selection or novelty claim; W10-C/D/E/F/G/J notes each state no physical/geometry/generativity/completion claim in scope/limits; W10-I note says overall program remains incomplete; W10-J says program is not completed). No positive assertion of program completion or a derived physical spacetime was found by grep.
- **Open items preserved.** `STATUS_WAVE10.md` “Honest incomplete / open items” and `SYNTHESIS_WAVE10.md` §8/Draft §19.14 record: no positive anti-spectator organized-generativity witness (W10-A/B sharpen/redirect; W10-J absolute exclusion vacuous; non-effective branch-dependent stage template not constructed); no verified positive finite ULRF table (`O-W10C-1`); no representation-invariant intrinsic geometry value (monotone necessity/expressiveness open); no common CTX/CNS obstruction theory or ALT-E (remains absent); no general finite-PES/flow minimum-base classification; no endogenous coupling derivation/universal response/intermediate-window classification; W10-H finite declared classes only (40 sources, narrow S4b margin 0.575 vs 0.55); W10-I manual correspondence and unformalized items; W10-J no positive relative witness; overall program **not completed**.
- **Counts as audit evidence, not progress.** Synthesis, status, W10-I, W10-G, W10-J and W10-H explicitly label check/test/theorem/probe/module/lane/hash counts as audit evidence/attestation/verification coverage only, not progress on the central question; Draft 0.10 header/row/§19 repeat “Counts … are audit evidence only and are not progress on the central question.” No live text presents lane/test/theorem counts as conceptual progress. W10-H distinguishes 20 verifier predicates from 63 recomputed pre-registered statuses; W10-I states Lean counts are artifact coverage only.
- **W10-H honest misses/margins.** No failed pre-registered check concealed: all 63 statuses are `pass`, `failed_checks=[]`, `prereg_all_checked_pass=true`; the narrow S4b margin (0.575 vs 0.55) is recorded untuned; W10-J reports no priority/novelty claim; W10-C’s acceptance-scope caveat (not arbitrary marking Büchi/Muller/parity) is explicit.

---

## 8. Discrepancies, gaps and residual risks

1. **[R] W10-I full Lean gate not independently rerun here (verification coverage gap).** `proofs/lean_mathlib/.lake` absent; exact verifier command timed out at 45 s (RC 124) during dependency materialization and produced no JSON; partial `.lake` removed. Preserved `cf_verify_w10.json` statically validates all gates/counts (24/24, 2237, 1311, 1036/1036, 0 violations, allowed axioms only) and matches the Lean sources/docs; the recorded main-checkout PASS (same counts) is inherited, not re-executed. No evidence of a Lean defect.
2. **[R] W10-H report hash is timestamp-volatile.** Official `verification.json` is intact at `0c77b35a…` (`verified_utc 11:31:30.867188Z`); any rerun changes the file hash because `verified_utc` is embedded, and copy rerun produced `7c72e2fa…` (equal content except timestamp). Notes/README warn to run on a copy; `protocol_log.json` and `cf_verify_w10.json` retain original isolated-lane-worktree absolute paths as documented generation provenance (artifacts unchanged, hashes preserved).
3. **[H] Minor bookkeeping timeliness (non-blocking).** `STATUS_WAVE10.md` (“no commit was made by the integration pass”; “final post-synthesis verification is pending”) and `ORCHESTRATION_LOG.md`/Draft 0.10 (“Final post-synthesis verification — pending”; “Final Wave-10 integration commit — pending”) were authored before the status/manuscript integration commit `ae63daaf`; they accurately describe the current pre-final-verification state, but the commit itself now exists. Per instructions, no status/orchestration/manuscript edit was made.
4. **[R] Scope of this pass.** No mathematical proof was re-derived by hand beyond static cross-checks; no new external literature search/primary fetch was performed (none required for artifact/hash/hygiene verification); symbolic claims (Kolmogorov/ML-random, infinite-rank/oracle, non-ω-CFL/Dickson, duality/no-go, all-`k` family, analytical W10-G, W10-H construction lemmas, W10-J general theorems) remain as recorded in lane notes. W10-H `run_experiment.py` was not rerun (it would generate new salt/timestamps and cannot reproduce the official record); the frozen hash chain, copy verifier, blinding audit and pytest were checked instead. No `claims.tsv` or prior-wave drift was found.
5. **[H] W10-J hash representation.** Note records canonical content digest `e91273b2…36f0aa`; file SHA-256 is `381e871d…26b67`; independent checker confirms `digest_match=true` and status/synthesis record both accurately — not a discrepancy.
6. **[B] Overall program remains not completed; all Wave-10 open items remain open.** This verification adds no research result and closes no open item.

---

## 9. Commands and changed files

Representative exact commands actually run (all from the worktree root with relative paths; full outputs summarized above):

```bash
git diff --name-status 61833272 HEAD
git diff --numstat 61833272 HEAD -- manuscript_causal_fabric.md
git diff --exit-code 61833272 HEAD -- claims.tsv
git diff --stat 61833272 HEAD -- notes/computation_as_spacetime/wave{1..9} experiments/computation_as_spacetime/wave{1..9}
git diff --check
git diff --cached --name-only | wc -l
find notes/computation_as_spacetime/wave10 experiments/computation_as_spacetime/wave10 -type l | wc -l
# manuscript preservation: programmatic restore header + remove 0.10 row -> byte-identical pre-§19 text

# 69-file official manifest before/after all reruns
find experiments/computation_as_spacetime/wave10 -type f -print0 | sort -z | xargs -0 sha256sum > .w10final_tmp/official_before.sha
# mirror: cp -a experiments/computation_as_spacetime/wave10/<lane> .w10final_tmp/experiments/computation_as_spacetime/wave10/
# W10-A..G, J producer/checker/unittest commands (table in §3; PYTHONDONTWRITEBYTECODE=1, timeout wrappers)
sha256sum .w10final_tmp/.../W10_*/results.json .w10final_tmp/.../W10_C_ulrf/tables/*.json
diff .w10final_tmp/official_before.sha .w10final_tmp/official_after.sha   # RC 0, identical

# W10-H (official read-only; verifier/blinding on byte copy)
sha256sum experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval/{verification.json,evaluation/evaluation.json,protocol_log.json,blinding_audit.json}
cp -a experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval .w10final_tmp/run_eval_copy
cd .w10final_tmp/experiments/computation_as_spacetime/wave10/W10_H_blinded_round5
TMPDIR=../../../../tmp PYTHONDONTWRITEBYTECODE=1 timeout 300 python3 -I -B independent_verify.py ../../../../run_eval_copy
TMPDIR=../../../../tmp PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -I -B audit_blinding.py --run-dir ../../../../run_eval_copy
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m pytest -q -p no:cacheprovider   # 4 passed

# W10-I static validation + full-gate probe
sha256sum experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json proofs/lean/CausalFabric/{Wave10Formal.lean,Integration.lean,README.md,CORRESPONDENCE.md}
python3 - <<'PY'  # parsed cf_verify_w10.json, source token scan, anchor count
PY
mkdir -p proofs/lean_mathlib/.lake/tmp
TMPDIR=proofs/lean_mathlib/.lake/tmp timeout 45 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out .w10final_tmp/cf_verify_w10_rerun.json --timeout 15   # RC 124; partial .lake removed
rm -rf proofs/lean_mathlib/.lake
rm -rf .w10final_tmp
git status --short
```

**Changed files by this pass:** only `notes/computation_as_spacetime/wave10/FINAL_VERIFICATION_WAVE10.md` (new). No other file modified; no commit; index empty; no temporary mirror/bytecode/Lean-cache leftovers. The official 69-file Wave-10 experiment manifest was byte-identical before/after all reruns.

---

*Final verification conclusion: **PASS-with-gaps** for Wave 10 and Draft 0.10 consistency — all executable lanes, recorded hashes/counts, W10-H protocol/hash/blinding/evaluation checks, audit corrections E1–E4/G1–G5, historical preservation, scope/preservation and non-completion/no-physical-claim language verify; the sole gap is verification coverage: the W10-I full Lean verifier could not be recompiled in this isolated worktree for lack of a Mathlib dependency cache (exact command recorded, RC 124), with the preserved report statically validated and the integrated-main-checkout 24/24-module/2237-constant/1311-theorem/1036-probe/0-violation PASS inherited. The overall research program remains not completed; no Wave-10 open item is closed.*
