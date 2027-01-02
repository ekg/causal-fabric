# Wave-6 Final Post-Synthesis Verification — Draft 0.6

*Final post-synthesis verification pass for Computation as Spacetime Wave 6 at `/home/erikg/causal-fabric`. Run 2027-01-02T04:24Z–04:36Z UTC (see per-command wall times; the Lean check alone was 128.3 s). Read-only on all research/lab source; this file is the only new artifact. No commit; no staged files. The only optional edit outside this file is the final status marker in `ORCHESTRATION_LOG.md` (recorded in §7).*

*Verification-only record: counts of checks, tests, modules, probes, worker runs and hashes below are audit evidence, not progress on the central question. This pass does not re-prove hand theorems or re-run every producer, and it does not claim program completion.*

---

## 0. Orientation record (per `AGENTS.md` / `WAVE6_BRIEF.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation, while separating observable behaviour/interventions, causal realization, and geometric/mathematical representation? This pass is not new research: it asks whether the Wave-6 apparatus and `manuscript_causal_fabric.md` Draft 0.6 faithfully and reproducibly support that question as checked, claim-disciplined evidence. In particular it tests the completed repair/audit pass rather than re-litigating the route.
2. **Alternatives and assumptions held open.** All Wave-6 scope qualifications are retained: declared carriers/classes are specializations, not ontology; finite labs and finite windows are not all-parameter claims; `[P]/[C]/[B]/[L]/[F]/[O]` and lab `[E]/[H]/[R]/[I]` labels keep hypotheses explicit; no primitive global clock, foliation, metric, dimension, lattice, topology or observer frame is assumed; no physical, quantum-gravity, curvature, agency, selection or novelty claim is made. The verification checks artifact consistency, reproducibility, exact arithmetic, test/checker verdicts, Lean compilation/axioms and documentation status; it does not independently re-prove unformalized hand proofs or re-fetch every external source.
3. **What counts as conceptual advance, boundary, or failure here.** Advance (of this pass): every required gate reproduces, all six W6 lab result hashes equal their recorded values, the repaired W6-G protocol passes its independent verifier with the honest miss preserved, Lean compiles and axiom-audits cleanly, and the Draft 0.6/synthesis/status record is consistent. Boundary: findings that limit use without refuting a claim, namely run-specific artifact drift, the W6-G verifier's volatile timestamp hash, and historical/stale status sentences in files outside this pass's edit scope. Failure: a documented command failing, a hash or result mismatch, a test/checker not passing, an axiom violation or missing import, stale defective wording asserted as live in manuscript/Wave-6 text, a hidden untracked symlink, or staged files. None of these occurred; see §6 for non-blocking doc drift.
4. **How proxy progress is avoided.** Tests passed, checks passed, module counts, probe counts, worker-run counts and hashes below are verification coverage and auditability only. They are not counted as progress on the central question; the synthesis judgment remains `W6-J_fresh_synthesis.md` and the reconciliations in `SYNTHESIS_WAVE6.md`.
5. **Unresolved questions and redirection.** No new mathematical result is claimed. The unresolved programme list is unchanged and matches Draft 0.6 §15.6 (ULRF compilation and an organized-generativity criterion; intrinsic geometry forcing; common CTX/CNS obstruction theory or ALT-E; faithful hereditary `Config.Fabric` bridge; minimum-base uniqueness/strong properness; exact `r_2(n,f)` for `f≥4`; repeated-fault hardening classification; operational-premium ratio/tensor optima; restricted trace-space `Π⁰₃` completeness; several journal page maps). This pass redirects nothing; it verifies that Draft 0.6 and the Wave-6 record accurately carry those limits. Stale “final verification pending” lines are noted in §6 but are outside this pass's edit scope.

---

## 1. Environment and starting state

| Item | Value |
|---|---|
| Working directory | `/home/erikg/causal-fabric` |
| Git HEAD | `1b6ab0af018170554c33912a2906b02fef1a7bb2` (`main`, “Wave 5 synthesis and manuscript 0.5”) |
| Python / pytest | 3.12.3 / 9.0.2 |
| Node | v26.13.1 |
| Lean / Lake | Lean 4.37.1 (`6be762c4573d467cf3159beda61a8e74cc269a36`) |
| Staged files | none (`git diff --cached --check` RC 0; `git diff --cached --name-only` empty; 0 staged entries) |
| Working tree at start and after executable checks | 25 modified tracked paths + 11 untracked entries (36 `git status --short` lines); identical before/after; no new entries from this pass |
| Symlinks | one repository symlink only: `proofs/lean_mathlib/.lake/packages/batteries/docs/README.md -> ../README.md`, gitignored `.lake` pre-existing dependency metadata; **zero** symlinks in `experiments/computation_as_spacetime/wave6`, `notes/computation_as_spacetime/wave6`, R4, L1, R9 or `proofs/lean/CausalFabric`; zero untracked symlinks from `git ls-files --others --exclude-standard` |
| `claims.tsv` | worktree blob `2415780a4590b2027608d076df378317d20730f8` equals `HEAD:claims.tsv`; `git diff --stat -- claims.tsv` empty; no `claims.tsv` in `git status` |
| Pre-run hashes | recorded before any executed producer/checker in `/tmp/w6final_prehashes.txt`; post-run comparison in §3 |

Proofs/lab `.pyc` caches exist under some lab directories; they are gitignored (`.gitignore:1-2 __pycache__/`, `*.pyc`), not symlinks and not deliverables.

---

## 2. Gate matrix (exact commands, RC, results)

All commands were run from the repository root unless a `cd` is shown. No R4 driver, no L1 `verify_all.py`, and no W6-A `experiment.py` was rerun, to avoid unnecessary volatile artifact churn; their persisted artifacts were checked directly.

| Gate | Command | RC | Result |
|---|---|---:|---|
| Global | `git diff --check` | 0 | no output (no whitespace errors) |
| Global | `git diff --cached --check` | 0 | no output |
| Global | `git diff --cached --name-only` | 0 | empty; no staged files |
| Global | `git status --short` | 0 | 25 modified tracked + 11 untracked entries at start and after checks; no new entries |
| Global | symlink scan (`find … -type l` over deliverables; `git ls-files --others --exclude-standard` symlink loop) | 0 | zero symlinks in deliverables; one pre-existing gitignored `.lake` symlink repo-wide |
| Global | `git hash-object claims.tsv` vs `git rev-parse HEAD:claims.tsv` | 0 | both `2415780a4590b2027608d076df378317d20730f8`; root `claims.tsv` unchanged vs HEAD |
| R4 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q experiments/computation_as_spacetime/wave4/R4_noports/tests/` | 0 | **14 passed** in 0.32 s (8 legacy + 6 protocol) |
| R4 | `python3 /tmp/w6final_r4_reparse.py` (independent re-parse of persisted `protocol_log.json` + `protocol_artifacts/`; no driver rerun) | 0 | **157 checks, 157 passed, failures `[]`, ok true** |
| L1 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/` | 0 | **3 passed** in 4.27 s |
| L1 | independent Python canonical-digest recomputation (strip `runtime_seconds`/`generated_utc`; `json.dumps(sort_keys,separators=(',',':'))`; SHA-256) | 0 | `6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd`, equal to `EXPECTED_L1_CORE_DIGEST` at `wave2/verify_all.py:60`; earlier recorded `verify_all.py` run **168/168 checks, 15/15 commands** (not rerun here) |
| R9 | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v` | 0 | **Ran 12 tests, OK** in 1.293 s, including canonical L1 digest and source-hash freshness tests |
| R9 | `node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs` | 0 | **421 exact checks passed** |
| W6-A | `python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/independent_check.py` | 0 | `{"checks": 184, "failures": [], "ok": true}` (20.2 s) |
| W6-A | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q experiments/computation_as_spacetime/wave6/W6_A_operational_premium/tests/` | 0 | **8 passed** in 114.34 s |
| W6-A | exact old-formula grep over W6-A lab/note (`2*ceil(sqrt`, `2 ceil(sqrt`, `2⌈√`, `2R-2 ceil/⌈`) | 1 | **no matches** (grep RC 1 = no lines; no old doubled-ceiling formula in lab/note) |
| W6-B | `cd experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation && python3 w6b_cofinal.py` | 0 | `all_checks_pass: True`; hash unchanged `c58a85cb…` |
| W6-B | `cd …/W6_B_cofinal_accumulation && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | 0 | **Ran 10 tests, OK** (0.073 s) |
| W6-C | `python3 experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/w6c_uniform_geometry.py` | 0 | `independent checks: 34 all_passed= True`; hash unchanged `185f7076…` |
| W6-C | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/tests/test_w6c_uniform_geometry.py -v` | 0 | **Ran 13 tests, OK** (0.592 s); determinism test rewrote `results.json` byte-identically (before == after asserted) |
| W6-D | `cd …/W6_D_conflict_generativity && python3 w6d_lab.py` | 0 | producer wrote `results.json`; hash unchanged `e4b1e60e…` |
| W6-D | `cd …/W6_D_conflict_generativity && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | 0 | **Ran 11 tests, OK** (0.040 s) |
| W6-E | `cd …/W6_E_minimum_base && PYTHONHASHSEED=1 python3 minimum_base.py` and `PYTHONHASHSEED=2 python3 minimum_base.py` | 0 | both runs SHA-256 `00ca3c93…` (`byte_identical_across_PYTHONHASHSEED=1,2: true`) |
| W6-E | `cd …/W6_E_minimum_base && python3 check_results.py` | 0 | `INDEPENDENT CHECK PASSED: all witness, theorem-instance, base-count and results.json checks ok` |
| W6-E | `cd …/W6_E_minimum_base && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_minimum_base.py` | 0 | **Ran 9 tests, OK** (3.259 s) |
| W6-F | `python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/experiment.py` | 0 | producer wrote `results.json`; hash unchanged `52d26c25…` |
| W6-F | `python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/check.py` | 0 | `CHECK OK`; parity `(0, 2, 3)`, Mermin `(0, 4, 6)`, toy mean `1/2`, BW `(1, 5/8)` |
| W6-F | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest experiments/computation_as_spacetime/wave6/W6_F_nonextensive/tests/test_w6_f.py -v` | 0 | **Ran 8 tests, OK** (0.244 s) |
| W6-G | `cd …/W6_G_blinded_unseen && python3 -I independent_verify.py run_eval` | 0 | `ok=true`, `failures=[]`, `metric_mismatches=[]`; 57 check entries: 54 literal `true`, 1 numeric `naive_exponent_control_2d_rate=1.0`, **2 expected `false`** (`slope_median_diff_le_0.15`, `slope_auc_2d_vs_none_two_sided_overlap_0.25_0.75`); `verification.json` rewritten (see §3) |
| W6-G | `cd …/W6_G_blinded_unseen && PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q` | 0 | **7 passed** in 7.68 s |
| W6-G | protocol re-parse of `run_eval/{protocol_log,commitment,blinding_audit,evaluation}` and SHA-256 checks | 0 | salt commitment/reveal ordering valid; 144/144 with salt vs 0/144 legacy public-id matches; `PREREGISTRATION.md` hash unchanged; addendum present |
| Lean | `python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w6_final.json` | 0 | **PASS**, 128.3 s; 20/20 modules, 1795 constants, 1069 theorems, 826/826 probes, 0 violations |

Command transcripts/logs: `/tmp/cf_verify_w6_final.json`, `/tmp/cf_verify_w6_final.log`, `/tmp/w6final_r4_reparse.py`, `/tmp/w6final_prehashes.txt`, `/tmp/w6final_gitstatus_{start,end}.txt`. Backups of artifacts touched by producers/tests were kept in `/tmp/w6final_backup/` for the duration of this pass.

---

## 3. Exact hashes and artifact transitions

### 3.1 Pre-run → post-run comparison

Only one file changed bytes during this pass: `W6_G_blinded_unseen/run_eval/verification.json`, rewritten by the required `independent_verify.py run_eval` (its `verified_utc` field is the only changed content). All producers/tests that rewrote `results.json` did so **byte-identically**.

| Artifact | Pre-run SHA-256 | Post-run SHA-256 | Interpretation |
|---|---|---|---|
| R4 `results.json` | `61b20f05bb0c339cca2b802cb20ab6d54ded29191098d3b003a3924071750d59` | same | unchanged; 1,470,107 bytes |
| R4 `protocol_artifacts/predictions.json` | `f51f0650db0bda9df5a32e69de2ad9a21c64da49e9937043c28c01caf5763efd` | same | unchanged; 515,384 bytes |
| R4 `protocol_artifacts/commitment.json` | `ed7bc2585f09509af58fa098efd0c67f4492e97058d6cdc3f7866454259e84e1` | same | unchanged; commits to `f51f0650…` |
| R4 `protocol_artifacts/evaluation_attestation.json` | `5fd7c4eddcc2dc3f912d0def8d879c25fcb6e535d42b4c1d5fd58314023a4946` | same | unchanged |
| R4 `protocol_log.json` | `78f258af2c98810fe40cd66e68617ab9a97e57d6b097f909eb0947a53ee9f28e` | same | unchanged (no driver rerun) |
| R4 `PREREGISTRATION.md` | `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd` | same | unchanged |
| L1 `results.json` (full file) | `e282ede2ad01371ca23eeebf9ffaccccd356bf71edc9c023fbc0c02219489e6d` | same | unchanged; 64,617 bytes; volatile fields preserved |
| L1 canonical core digest | `6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd` | same | independently recomputed; equals `wave2/verify_all.py:60` expected constant |
| R9 `index.html` | `cde4fa3c0405e5fa0cce924536658603278e9c577586b8d65c706821c246ad7b` | same | unchanged; 219,319 bytes |
| W6-A `results.json` | `098ac7d4e2c9bec56a3c6f319bc55587a5dbb3ffc2efb4f984722cbbc09ed97f` | same | unchanged; 26,380 bytes |
| W6-B `results.json` | `c58a85cb37dc80402aafb8f423ecfaf39dc35c5bd076d174b5a15053ae44222e` | same | unchanged; 15,776 bytes; `.sha256` file `977f25fc9799f0eb0e57ad8e8327f72c53d989ff3037c75631472a836c25ce48` matches content |
| W6-C `results.json` | `185f7076de02df9e515b34de8c4a1d58a49bc799af416a555ff6f7d85c23d944` | same | unchanged; 97,343 bytes (byte-identical rewrite by its determinism test) |
| W6-D `results.json` | `e4b1e60e2df569c97a49c5ed8ad557c3fbd878159d58a101e38f8dcc8b4b68d1` | same | unchanged; 5,337 bytes |
| W6-E `results.json` | `00ca3c93ac19459474976f12a34f3e152df56ae0f541b2e218cc741dad494bc0` | same | unchanged; 14,353 bytes; two producer runs (`PYTHONHASHSEED=1,2`) byte-identical |
| W6-F `results.json` | `52d26c259c9782eb233b9879bd9fd5a4844a8cc16b76eb66ea73469559dade23` | same | unchanged; 4,063 bytes |
| W6-G `PREREGISTRATION.md` | `2fb06f40ab97ec9f01afba05b0264ffdb295a9e4a628e04c18c1544bdb2cb251` | same | frozen prereg preserved; 19,269 bytes |
| W6-G `PREREGISTRATION_REPAIR_ADDENDUM.md` | `d11529cd5df12ab107bde110e22547e8c4cfd510f3888e58ee3a7f327f934767` | same | present; 7,326 bytes |
| W6-G `run_eval/public/public_fabrics.json` | `96e1f8d4a910b201539da571490bf228a00641c718e29f28e5bd0f37bc669b6f` | same | preserved |
| W6-G `run_eval/private/truth_private.json` | `f324bd2905c56e4d0ec3ac2a33d82ad182408df91d1507b6b0f9cafdc13bb77e` | same | preserved |
| W6-G `run_eval/predictions.json` | `048b346dc723d664d4d5c4404782767be3cbe3efd0936651a97dcf075815b70b` | same | preserved |
| W6-G `run_eval/evaluation/evaluation.json` | `885ccfe5307994a1fb22ffd7dbc711c2f49100b00ec41824fdf47116090fa7bb` | same | preserved |
| W6-G `run_eval/protocol_log.json` | `1e5a2f14d694781494bb0e85773676ec3d843c2ca42f45eab50f99afae42a8d5` | same | preserved |
| W6-G `run_eval/blinding_audit.json` | `e471dc164891bf7d29c17d65be0660a7df3b74f2f376cc166c296c649f00d5c2` | same | preserved |
| W6-G `run_eval/commitment/truth_commitment.json` | `86476eb7158b64f6f43b0057c2cfa4625b05d8638527af86f16836333125a383` | same | preserved |
| W6-G `run_eval/commitment/salt_reveal.json` | `38c589cfadd8e9019134d354d37419646aeaa51d020736e1448ae5f30f542941` | same | preserved |
| W6-G `run_eval/commitment/prereveal_commitment.json` | `92467f5d68bfc0c8e7ff66e680af1b0f90f866f2f07de42f6503213f930f14fd` | same | preserved |
| W6-G `run_eval/verification.json` | `a5da9a71ca760d59569fdb82184f670229c8ee6c3960bbef40efdfab7f509611` | `0a07c8ea89581e0d64114277dd69b564918977b9409a869cf2998d07ab2ccd0e` | rewritten by required verifier run; JSON equal ignoring `verified_utc` (`04:17:57.628976Z` → `04:31:57.561481Z`); no check/metric content changed |

### 3.2 Lean output (`/tmp/cf_verify_w6_final.json`)

- `passed: true`, `failures: []`; generated `2027-01-02T04:32:13Z`; scope `proofs/lean/CausalFabric`; project `proofs/lean_mathlib`; toolchain `leanprover/lean4:v4.37.1`.
- `compile`: **20 modules**, `all_ok: true`, all 20 return codes 0, all `error_count: 0`, all `sorry_warning: false`; `CausalFabric.Bridge` present.
- `topology`: status `pass`, `problems: []`, dependency order length 20.
- `integration`: present, imports 19 other modules, `missing_imports: []`, return code 0, `audit_status: pass`, `audit_violations: []`.
- `axiom_audit`: `checked_constants: 1795`, `theorems: 1069`, `violation_count: 0`; allowed axioms `["propext","Classical.choice","Quot.sound"]`; status line `AXIOM_AUDIT_STATUS pass checked=1795 theorems=1069 violations=0`.
- `print_axioms`: requested 826, observed 826, missing `[]`, violations `[]`.
- `static_scan`: 20 files scanned, `forbidden_hits: []`, `advisory_hits: []`.

---

## 4. Lane detail

### 4.1 R4 separate-process persistence (no driver rerun)

- `pytest` 14/14 passed.
- Independent re-parse (`157/157` assertions) confirms from the persisted `protocol_log.json` and files on disk:
  - Stage sequence `generate → predict(main) → predict(ordered) → commit → reveal → evaluate`; 4 subprocess stages, 4 distinct PIDs `710456`, `710521`, `710583`, `710653`, each equal to its reported PID and return code 0; all 16 boolean `order_checks` true; monotonic timeline with all 13 expected events.
  - `results.json` actual SHA-256 `61b20f05…` and size `1,470,107` equal the log; predictions bundle `f51f0650…` / `515,384` bytes equals log and commitment; commitment file `ed7bc258…` and evaluator attestation `5fd7c4ed…` match log; all 10 logged source-file hashes match current files.
  - Commitment mtime `03:19:15.835963Z` precedes evaluator launch `03:19:15.840607Z` and reported start `03:19:15.882649Z`; evaluator attestation has `verified=true`, `hash_match=true`, `size_match=true`, `commitment_mtime_before_process_start=true`, `verification_completed_before_truth_read=true`, `truth_read=true`.
  - Both observer sandboxes: `observer.py` + 2630 public JSONs / `observer_ordered.py` + 1512 public JSONs; top-level entries only observer module + `public_inputs`; zero forbidden-name or schema violations; private dir outside sandbox and absent from argv/env/cwd; runner harness outside sandbox; `python3 -I`; runtime observed-input digest matches pre-run; module copy hashes match sources.
  - Import audit: `run_experiment.py` imports only stdlib + `dataset_spec` (no in-process `generator`/`observer`/`evaluator`); `observer_sandbox_runner.py` imports only stdlib + observer modules.
- Ephemeral run directory `/tmp/r4_protocol_run_idq4hgsl` no longer exists (expected for a run dir); persisted hash/order/isolation fields re-parse cleanly without it.

### 4.2 L1 name-free and canonical digest

- `pytest` 3/3 passed. The tests exercise AST name-free dispatch checks, structural detector classes/parameters, and invariance under fabric-file/key renaming.
- Canonical digest recomputed from `results.json` equals the expected constant at `experiments/computation_as_spacetime/wave2/verify_all.py:60`; full-file hash is `e282ede2…` (volatile `runtime_seconds=7.11`, `generated_utc=2027-01-02T03:41:25Z`). `verify_all.py` was deliberately not rerun; the previously recorded run remains **168/168 checks, 15/15 commands PASS**.

### 4.3 R9 explorer

- 12 Python tests passed (1.293 s), including `test_committed_index_is_fresh_and_deterministic`, `test_embedded_data_equals_independent_build`, `test_source_hashes_match_committed_json`, `test_l1_source_digest_ignores_volatile_fields`.
- Node core: **421 exact checks passed**. `index.html` unchanged (`cde4fa3c…`, 219,319 bytes).

### 4.4 W6-A

- `independent_check.py`: 184 checks, 0 failures. Pytest: 8 passed. `results.json` unchanged at `098ac7d4…`, 26,380 bytes.
- Exact old-formula grep over lab text deliverables and the W6-A note returned no matches (grep RC 1); the corrected `ceil(2*sqrt R)` / `⌈2√R⌉` forms appear 36 times, and “naive doubled-ceiling bound 4” appears only as an explicit correction contrast. `results.json` stores `T_l - T_u <= 2R - ceil(2*sqrt R)` and `T_u >= ceil(2*sqrt R)`.

### 4.5 W6-B/C/D/E/F

- **W6-B:** producer `all_checks_pass: True`; 10 unit tests OK; hash `c58a85cb…` unchanged; `.sha256` matches.
- **W6-C:** producer 34 independent checks all passed; 13 unit tests OK; hash `185f7076…` unchanged; determinism test's in-place rewrite was byte-identical.
- **W6-D:** producer OK; 11 unit tests OK; hash `e4b1e60e…` unchanged.
- **W6-E:** two producer runs under `PYTHONHASHSEED=1,2` byte-identical `00ca3c93…`; `check_results.py` passed; 9 unit tests OK.
- **W6-F:** producer OK; `check.py` `CHECK OK`; 8 unit tests OK; hash `52d26c25…` unchanged.

### 4.6 W6-G repaired blinded protocol

- `independent_verify.py run_eval`: exit 0; `ok=true`, `failures=[]`, `metric_mismatches=[]`; 57 check entries = 54 literal `true` + numeric `naive_exponent_control_2d_rate=1.0` + 2 expected `false` (`slope_median_diff_le_0.15`, `slope_auc_2d_vs_none_two_sided_overlap_0.25_0.75`). The frozen one-sided `slope_auc_2d_vs_none_le_0.75` remains true only for traceability; recorded S1(iii) status is `failed` on both median (`0.17746838948224353 > 0.15`) and two-sided AUC (`0.171875` outside `[0.25,0.75]`); `prereg_all_checked_pass=false`.
- `pytest -q`: 7 passed.
- Protocol re-parse: 6 processes (generator `780547`, observer `780558`, invariance audit `780567`, label-shuffle audit `780573`, evaluator `780577`, blinding audit `780578`), all PIDs distinct, all `exit_code=0`, none timed out.
  - Truth+salt commitment `2027-01-02T04:17:54.260616Z` < observer start `04:17:54.301364Z`; observer end `04:17:54.657967Z`; audit invariance end `04:17:55.177612Z`; audit label-shuffle end `04:17:55.567480Z`; salt reveal `04:17:55.578266Z`; prereveal commitment `04:17:55.579218Z` < evaluator start `04:17:55.582261Z`.
  - Revealed salt is 16 bytes (`447ee79f2fc3b5ca84843ff1ac7a6b87`); its SHA-256 `2f5f4c0d058cf88cff0ebd12fc27d2a01f0934f3c5aa623d3d42f9839549a3b8` equals the pre-observer salt commitment recorded in `truth_commitment.json` and `protocol_log.json`.
  - `blinding_audit.json`: with revealed salt, 144/144 public-id matches and 144/144 exact truth-record matches; without secret, 0/144 legacy public-id matches, 1/144 legacy-order exact spec (family 47/144), 1/144 canonical-unshuffled exact spec (family 48/144), class agreement 0.3264 vs chance 0.3333.
- Frozen `PREREGISTRATION.md` hash unchanged `2fb06f40…` (19,269 bytes); `PREREGISTRATION_REPAIR_ADDENDUM.md` present `d11529cd…` (7,326 bytes).
- `verification.json` is the only artifact whose bytes changed in this pass (`a5da9a71… → 0a07c8ea…`, only `verified_utc`); all other official `run_eval` artifacts preserved byte-identically.

---

## 5. Draft 0.6, synthesis, status, orchestration, and consistency audit

### 5.1 Manuscript and record structure

- `manuscript_causal_fabric.md` header line 3: **`Draft 0.6 — Wave-6 consolidation`** with the stated provisional status and label legend; §1–§14 preserved and §15 present.
- §15 `## 15. Wave-6 consolidation — results, corrections, and explicit gaps` has six subsections: **15.1** operational factorization premium and T11 corrections (W6-A); **15.2** cofinal accumulation, conflict-robust generativity, and presentability (W6-B, W6-D); **15.3** uniform-rule coding, repeated faults, and geometry non-forcing (W6-C); **15.4** minimum base, nonclassical realization geometry, formal bridge, and sources (W6-E, W6-F, W6-I, W6-H); **15.5** blinded discovery, protocols, explorer, and adversarial corrections (W6-G, R4, L1, R9, audits); **15.6** reconciled gaps and non-completion. The closing line states provisional/non-completion and “Final post-synthesis verification is pending” (now stale; see §6).
- `SYNTHESIS_WAVE6.md` (57,896 bytes), `STATUS_WAVE6.md` (18,914 bytes), `ORCHESTRATION_LOG.md` (5,812 bytes before this pass's optional status-marker edit; 5,943 bytes after) all present.
- `ORCHESTRATION_LOG.md` records **24 delegated worker runs actually launched**: Dispatches 1–3 = 5 + 5 + 4 = 14 initial lanes; Dispatches 4–5 = 4 + 6 = 10 further runs; 10 run IDs are listed explicitly, with three non-delivering attempts recorded as replaced (`de19802f…` → `fcf5fc8e…`; `696e0b7a…` → `831c9689…`; `ebe1b02a…` → `cc1b495a…`), and 20 delivered before the synthesis pass.

### 5.2 Stale-defect greps

Scanned 123 living text files (manuscript, Wave-6 notes/labs, Wave-5 notes, L1/R4/R9) with targeted regexes; classification of hits:

| Defect / query | Findings | Verdict |
|---|---|---|
| Singleton occurrence live formula | 0 hits for a singleton-occurrence formula in living files; manuscript D4 states `e occurs iff there exists C∈C with e∈C` (non-hereditary note explicit) | **clean** |
| Old T8 erasure pairs as live witness | Wave-2 T8 line 118 uses corrected `{00,10}`/`{01,11}` as the live non-injective witness and marks `{00,11}`/`{01,10}` in an explicit erratum parenthesis; other hits are quoted erratum/correction history in `W6_CONSISTENCY_CORRECTIONS.md`, `R6`, `SYNTHESIS_WAVE5`, `VERIFICATION_WAVE6` (plus unrelated parity values in L4) | **no live defective claim** |
| “Singleton bound false” wording | Living text states Singleton bound `m≥n+f` is **true**, asymptotic tightness/O(1) redundancy/fixed-alphabet MDS families are **false**, and MDS needs growing alphabet (`manuscript §14.2` line 483; `T13` lines 57, 166–167; `SYNTHESIS_WAVE5` line 44; `W6-C` refs); old `Singleton … false` sentence appears only as quoted old wording in `W6_CONSISTENCY_CORRECTIONS.md:50` | **no live defective claim** |
| Old T11 total formula (`2⌈√R⌉` / `2 ceil(sqrt R)`) outside quoted history | All 28 regex hits are in: preserved Wave-5 T11 §§0–7 (explicitly marked historical by the dated addendum at line 7: “do not use the old total formulas”), quoted old-wrong correction blocks in `T11 §8`, `W6_CORRECTIONS_T11_T13.md`, `W6-J §6.2`, `ADVERSARIAL_REVIEW_WAVE6.md`, `VERIFICATION_WAVE6.md`, `SYNTHESIS_WAVE5` Wave-6 erratum note, `SYNTHESIS_WAVE6` correction narrative, and `manuscript` §14.2/§15 correction notes (where the corrected `⌈2√R⌉` is live and the old formula is explicitly called wrong). W6-A note/README/lab contain **zero** old-formula matches. One stale residual sentence at `T11 §8` line 170 says the W6-A lab still carries the old bound metadata; this is historically stale and already flagged in `SYNTHESIS_WAVE6`/`STATUS_WAVE6`/manuscript §15.6(e). | **no live assertion**; one flagged historical residual line |
| Name-based L1 dispatch | No name-conditioned branch in L1 `run_experiment.py` or `verify_all.py` (3/3 L1 tests pass; AST scan finds no `name` condition in selection path); generator-name literals in L1 are ground-truth construction/report keys, as declared in limits. Hits occur only in quoted old code in `W6_L1_NAME_FREE_CORRECTION.md` and the audit note in `VERIFICATION_WAVE6.md`; the one code hit outside notes is the reporting loop `for name in (...)` at `R9_explorer/generate_explorer.py:1348`, which assembles the L1 summary table and is not dispatch. | **clean** |

### 5.3 Working tree / deliverables

- `git diff --check` RC 0; `git diff --cached --check` RC 0; no staged files; 25 modified tracked + 11 untracked entries before and after the executable checks, no new entries.
- Root `claims.tsv` unchanged vs HEAD (blob `2415780a…`); no tracked `claims.tsv` modification.
- No symlinks in any deliverable directory; the only repo symlink is the pre-existing gitignored `.lake` dependency metadata.
- No research/lab source edited by this pass; no commit.

---

## 6. Failures, doc drift, and residual limitations

### 6.1 Blocking failures

**None.** Every required gate passed: all expected test counts and checker counts reproduced, all six W6 lab hashes and the R4/L1/R9 hashes equal their recorded values, Lean passes with 0 axiom violations, W6-G's independent verifier is `ok=true` with `metric_mismatches=[]` and only the two pre-registered S1(iii) failures, the frozen preregistration and addendum hashes are unchanged, and no stale defective claim was found as live text. The W6-G S1(iii) failure is a preserved honest miss, not a gate failure.

### 6.2 Non-blocking documentation drift (reported, not edited outside scope)

1. **`W6_G/run_eval/verification.json` hash changed** `a5da9a71… → 0a07c8ea…` because the required independent verifier run rewrites its `verified_utc`; JSON content is identical ignoring that timestamp. Batch docs that quote `a5da9a71…` (STATUS/SYNTHESIS/manuscript §15.5) are historically accurate for the official run artifact, while the live file now carries `0a07c8ea…`. All other official W6-G artifacts are byte-identical.
2. **R4 README run-specific drift.** `R4_noports/README.md:90` quotes PIDs `682885/682974/683033/683106` and commitment `02e55a73…` from the 02:51Z run, whereas the persisted `protocol_log.json` is the 03:19Z verification rerun with PIDs `710456/710521/710583/710653` and commitment `ed7bc258…`. `R4_PROTOCOL_CORRECTION.md §9` and STATUS/SYNTHESIS record the current persisted run; deterministic `results.json` and predictions are unchanged. This is the known historical run-specific drift.
3. **T11 §8 residual line stale.** `notes/computation_as_spacetime/wave5/T11_operational_factorization_premium.md:170` still says the W6-A lab carries the old `2R−2⌈√R⌉` metadata; the W6-A lab/note were subsequently corrected (`2R−ceil(2*sqrt R)`, hash `098ac7d4…`). SYNTHESIS/STATUS/manuscript §15.6(e) already flag this line as historical. Also, STATUS/SYNTHESIS/CORRECTIONS mention a “W6-A note 185 vs 184 transcript” nit, but the current W6-A note transcript prints `184` (no `185` remains there); that meta-comment is stale.
4. **Pending-status lines.** `STATUS_WAVE6.md` and the closing line of manuscript §15 still say “final post-synthesis verification … pending” because those files were outside this pass's edit scope; this note is the verification they refer to. `ORCHESTRATION_LOG.md`'s final checkbox/status sentence was optionally updated to point here (see §7).
5. **Run-specific mtimes:** producers/tests for W6-B/C/D/E/F rewrote `results.json` byte-identically (mtime changed, hashes unchanged); `W6_G` verification.json was rewritten as in item 1. R4 driver and L1 `verify_all.py` were not rerun.

### 6.3 Residual verification limitations

- This pass did not re-prove hand theorems, re-run R4's driver, re-run `verify_all.py`, or re-run W6-A `experiment.py`; it verified persisted artifacts, exact hashes, independent checkers/tests, direct re-parses, and the compiled Lean snapshot. Symbolic infinite claims in W6-B/C/D remain hand proofs; finite windows were re-executed only where labs/tests cover them.
- External-source claims (W6-H page maps, cited coding/contextuality literature) were not re-fetched here; that was a literature pass, not a source re-audit.
- W6-G isolation remains local cooperative code hygiene with local timestamps, not OS confinement or third-party timestamping; the 32-structure effective sample and finite declared families remain as documented.
- R4 isolation remains local same-user process/directory/argv hygiene; its ephemeral run directory is gone, so sandbox inventories are verified from the persisted `protocol_log.json` fields rather than re-inspected filesystem contents.
- W6-E determinism was checked with two `PYTHONHASHSEED` values on this Python 3.12.3 environment; no claim beyond that is made.
- Lean verification checks the finite committed modules only (20 modules, 1795 constants, 1069 theorems, 826 probes); it is not a proof of the conceptual programme.

---

## 7. Verdict and file manifest

**Verdict: all required final gates pass.** Draft 0.6, `SYNTHESIS_WAVE6.md`, `STATUS_WAVE6.md`, `ORCHESTRATION_LOG.md`, the Wave-6 lanes/labs, protocol repairs, and the Lean snapshot are mutually consistent within the recorded scope; only non-blocking documentation drift and the preserved S1(iii) honest miss remain, and the open programme items are explicitly `[O]`.

**Files added/changed by this pass:**
- **Added:** `notes/computation_as_spacetime/wave6/FINAL_VERIFICATION_WAVE6.md` (this file).
- **Optional allowed status-marker update:** `notes/computation_as_spacetime/wave6/ORCHESTRATION_LOG.md` — final checkbox checked and closing status sentence updated to reference this file. No research/lab source, manuscript, synthesis, status, or lab result file was edited.
- **Rewritten by executing required commands:** `experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/run_eval/verification.json` (volatile `verified_utc` only; hash transition in §3.1); W6-B/C/D/E/F `results.json` rewritten byte-identically by their own producers/tests (hashes unchanged); no other bytes changed.
- **No commit; no staged files.**

### 6.4 Post-verification integration note

After the executable gates above, the integration pass updated the non-blocking documentation drift without touching any research/lab source or result artifact: (i) manuscript Draft 0.6, `STATUS_WAVE6.md`, `SYNTHESIS_WAVE6.md` now state that final post-synthesis verification passed and cite this report; (ii) they note the official W6-G verification hash `a5da9a71…` and the live timestamp-only hash `0a07c8ea…`; (iii) T11 §8.6's residual statement about the W6-A lab metadata now records the later lab-robustness correction; (iv) W6_CORRECTIONS and synthesis no longer describe a 185/184 transcript discrepancy (the W6-A note was corrected to 184); and (v) `ORCHESTRATION_LOG.md` records the final verification run as the 25th delegated worker run (22 delivered, 3 non-delivering replacements). The only remaining run-specific difference is the historical R4 README PID table from the earlier 02:51Z run, as documented in §6.2 item 2 and in `R4_PROTOCOL_CORRECTION.md`.

*End of final verification record.*
