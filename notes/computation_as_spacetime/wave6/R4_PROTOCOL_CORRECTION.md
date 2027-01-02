# R4 Protocol Correction — Separate-Process Blinded Discovery (Wave 6)

*Note written 2027-01-02. Target experiment: `experiments/computation_as_spacetime/wave4/R4_noports/`. No commit. Pre-registration `PREREGISTRATION.md` preserved byte-identically (SHA-256 `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd`).*

## Orientation record (per `DIRECTION.md` / `AGENTS.md` / `WAVE6_BRIEF.md`)

1. **Conceptual question from `DIRECTION.md`.** Direction 3 ("Emergence in computational worlds") requires "disjoint generator/observer roles, prediction before revelation, different initial conditions, and interventions." `FALSIFICATION_PROGRAM_WAVE2.md` §2.1 fixes three separate roles (generator, observer/reconstructor, evaluator) that "must not share a process or read each other's working directories during a run", with observer outputs SHA-256 committed and timestamped before truth reveal; §2.3 fixes pre-reveal commitment. `WAVE6_BRIEF.md` W6-G requires a separate-process generation/observer/evaluation protocol with a pre-reveal SHA-256 commitment recorded before the evaluator sees truth. The question addressed here is narrow and methodological: can the existing Wave-4 R4 blinded reconstruction be executed through genuinely separate processes so that the observer cannot see truth and the evaluator cannot see predictions before a persisted commitment exists?
2. **Alternatives / assumptions held open.** (a) The old single-process driver imported generator, observers and evaluator together; its numbers were computed correctly but did not satisfy the separate-role/pre-reveal protocol. (b) The corrected driver uses four fresh Python subprocesses (generator, two isolated observers, evaluator) plus orchestrator commit/reveal steps, with `PRIVATE/` truth separated from `PUBLIC/` fabrics and an ephemeral sandbox per observer. (c) The same frozen dataset, seeds, `generator.py`, `observer.py`, `observer_ordered.py`, `evaluator.py` and pre-registration are reused; no new universe/rule selection is claimed here (that remains W6-G's unseen-universe requirement). (d) The sandbox is process/directory/argv hygiene, not OS-level confinement; this limitation is stated explicitly below.
3. **What counts as conceptual advance, boundary result, or failure.** This is a **protocol/reproducibility correction**, not a new scientific discovery. Advance: the R4 experiment now satisfies the separate-process and pre-reveal-commitment protocol and exposes auditable evidence (`protocol_log.json`, committed predictions, commitment, evaluator attestation). Boundary: local same-machine subprocess isolation, deterministic opaque tokens, local wall-clock/mtime ordering, no third-party timestamp. Failure conditions checked and avoided: any stage sharing a PID; observer sandbox containing truth/private files or receiving a private path; commitment missing or created after evaluator start; evaluator reading truth before hash verification; any change to dataset/predictions/metrics/`results.json`. None occurred.
4. **Avoiding proxy progress.** The corrected protocol is not counted as progress on the central conceptual question merely because it adds stages, PIDs, checks or passing tests. The R4 results and their honest misses are unchanged; the value of this correction is that the observational claim (reconstruction without supplied port order) was produced with disjoint generator/observer roles and a pre-reveal commitment, and that the protocol can be audited from hashes and timestamps. No theorem count, probe count or accuracy number is promoted as progress.
5. **Unresolved questions and redirect.** Whether to apply the same separate-process/pre-reveal protocol retroactively to other lanes (e.g. Wave-2 L5, Wave-3 R2, Wave-4 R3) is out of scope and remains `[O]`. OS-level tamper-resistant confinement, independent process reimplementation of the observer, third-party/transparency-log timestamping, and genuinely unseen rules/families/seeds (W6-G) remain `[O]`. R4's scientific limits (finite laboratory; unordered ports are an extreme encoding; arrow target is definitional; object/dimension truth are threshold/declared-class-relative) are unchanged and recorded in the Wave-4 note.

## 1. Old defect (auditor finding)

The original `run_experiment.py` did:

```python
import evaluator
import generator
import observer
import observer_ordered
```

and in one process: generated `(public, truth)` for all 526 main + 504 ordered-reference examples, called `observer.observe` / `observer_ordered.observe` on them, computed the label-shuffle and permutation diagnostics, then called `evaluator.evaluate` on truth and predictions and wrote `results.json`. There was no separate observer process, no separate truth directory, no persisted pre-reveal commitment and no evaluator-side verification. This violated `FALSIFICATION_PROGRAM_WAVE2.md` §2.1 role separation and the W6-G/Wave-6 brief requirement for an independent blinded-discovery protocol, even though the stored metrics were arithmetically correct.

## 2. New architecture

Executable layout in `experiments/computation_as_spacetime/wave4/R4_noports/`:

- `dataset_spec.py` — frozen dataset spec (`build_structured_spec`, `build_control_spec`), pure public-data transforms (`permute_public_ids`, `shuffle_event_order`, `shuffle_preds_order`, `shuffled_labels`), no generator/observer/evaluator imports.
- `stage_generate.py` — fresh generator subprocess. Writes `PUBLIC/main/` (526 examples × 5 variants = 2630 files: original, `__idperm`, `__evorder`, `__predorder`, `__labelshuffle`) and `PUBLIC/ordered/` (504 × 3 = 1512 files: original, `__idperm`, `__evorder`), plus `PRIVATE/truth.json` and `PRIVATE/map.json`. Public files are named by opaque hashed tokens, never by `example_id`, rule/family/seed/orbit. Label-shuffle variants are generated for all 526 main examples so the sandbox file set does not reveal which 380 are the localized-core diagnostic subset; the evaluator selects the subset from truth.
- `observer_sandbox_runner.py` — stdlib-only harness executed from an ephemeral harness directory **outside** the observer sandboxes. Each sandbox contains exactly a copy of the observer module (`observer.py` or `observer_ordered.py`) plus `public_inputs/` with public JSON only — 2630 public files in the main sandbox and 1512 in the ordered sandbox (the harness is not inside either sandbox). The runner records its PID, timestamps, argv/env/sys.path checks, observer module path/hash, harness path/hash and whether it is inside the sandbox, its own full sandbox inventory and public-input schema check/digest before writing token-keyed `predictions.json` inside the sandbox. It imports only the sandbox observer and stdlib (tested via AST).
- `stage_evaluate.py` — fresh evaluator subprocess launched only after commitment exists. It hashes the predictions bundle, compares against `protocol_artifacts/commitment.json` (SHA-256, size, filename), verifies commitment file mtime precedes its own process start, and **only after successful verification** reads `PRIVATE/truth.json`, computes the unchanged `evaluator.evaluate` metrics, label-shuffle diagnostic and comparison, and writes an attestation. A mismatch exits code 2 without reading truth; a timing failure exits code 3.
- `run_experiment.py` — orchestrator only (no generator/observer/evaluator imports). Runs `generate -> predict(main) -> predict(ordered) -> commit -> reveal -> evaluate`; persists `protocol_artifacts/predictions.json` and `protocol_artifacts/commitment.json` before evaluator launch; writes `protocol_log.json` and the unchanged-schema `results.json`; removes the ephemeral run directory after recording hashes. Re-exports frozen spec constants/builders for existing tests.
- Unchanged byte-identically: `PREREGISTRATION.md`, `generator.py`, `observer.py`, `observer_ordered.py`, `evaluator.py`.

The canonical committed predictions bundle contains: main predictions and features (526), label-shuffle predictions (526; evaluator uses the 380 localized-core subset), main invariance mismatch lists, ordered-reference predictions and features (504), and ordered invariance mismatch lists. Commitment scope is the entire bundle; `protocol_artifacts/predictions.json` is retained so the commitment can be re-verified.

## 3. Exact run evidence (2027-01-02)

Command:

```text
python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py
```

Orchestrator PID `682884`; run window `2027-01-02T02:51:30.864198Z` – `2027-01-02T02:51:47.878142Z` (17.35 s wall, ~17.0 s reported). All four subprocess stages returned code 0 and reported PIDs equal to the Popen PIDs, all distinct:

| Stage | PID | Start (UTC) | End (UTC) | Command (exact argv in `protocol_log.json`) |
|---|---:|---|---|---|
| generate | 682885 | 02:51:30.864837 | 02:51:33.655899 | `/bin/python3 -I .../stage_generate.py --run-dir /tmp/r4_protocol_run_38stbars --report /tmp/r4_protocol_run_38stbars/reports/generation_report.json` |
| predict main (`observer.py`) | 682974 | 02:51:34.792224 | 02:51:37.769252 | `/bin/python3 -I /tmp/r4_protocol_run_38stbars/observer_harness/observer_sandbox_runner.py --sandbox-dir /tmp/r4_protocol_run_38stbars/observer_sandbox_main_noports --module observer --mode main --public-dir public_inputs --out predictions.json` |
| predict ordered (`observer_ordered.py`) | 683033 | 02:51:38.432659 | 02:51:42.985937 | `/bin/python3 -I /tmp/r4_protocol_run_38stbars/observer_harness/observer_sandbox_runner.py --sandbox-dir /tmp/r4_protocol_run_38stbars/observer_sandbox_ordered_reference --module observer_ordered --mode ordered --public-dir public_inputs --out predictions.json` |
| commit (orchestrator) | 682884 | 02:51:42.990207 | 02:51:42.998261 | in-process orchestrator action; predictions written 02:51:42.997889, commitment file mtime 02:51:42.997465 |
| reveal (orchestrator) | 682884 | 02:51:42.998288 | 02:51:43.000384 | handed `PRIVATE/truth.json` path to evaluator only after commitment exists/read-back |
| evaluate | 683106 | 02:51:43.000436 | 02:51:47.814593 | `/bin/python3 -I .../stage_evaluate.py --truth /tmp/r4_protocol_run_38stbars/PRIVATE/truth.json --predictions .../protocol_artifacts/predictions.json --commitment .../protocol_artifacts/commitment.json --out /tmp/r4_protocol_run_38stbars/evaluation/evaluation.json` |

Evaluator process-reported start `2027-01-02T02:51:43.038413Z` (after launch 02:51:43.000436 and after commitment mtime 02:51:42.997465), verification completed `2027-01-02T02:51:43.043356Z`, truth read started `02:51:43.043356Z`, truth read completed `02:51:43.053218Z`, reported process finish `02:51:47.753121Z`. All `order_checks` in `protocol_log.json` are true, including `generate_completed_before_predict_started`, `predict_completed_before_commit_started`, `commitment_persisted_before_reveal_started`, `reveal_completed_before_evaluator_started`, `commitment_mtime_before_evaluator_launch`, `commitment_mtime_before_evaluator_reported_start`, `verification_completed_before_truth_read`, `all_distinct_subprocess_pids`.

Hashes and counts (all in `protocol_log.json`):

- `PREREGISTRATION.md`: `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd` (unchanged).
- `results.json`: `61b20f05bb0c339cca2b802cb20ab6d54ded29191098d3b003a3924071750d59`, size 1,470,107 bytes — **byte-identical to the pre-correction Wave-4 `results.json`**.
- Public generation: main 2630 files digest `26a72ce30a85dc3002ac4e287610433fe437b2ddd575fd9ca911e295c8672f98`; ordered 1512 files digest `d5944351c8064fda31d971704e5743269a95105ca87b914492306ba1161adfdc`.
- `PRIVATE/truth.json`: `06be58108b51848eba86210a4a40d7f2b6ae05dd47a6ebdbdd29e4aa7333c395` (1,281,655 bytes, 1030 records); `PRIVATE/map.json`: `87aa372531d0c51f6dfcd122ed3aca30a5fbb75509d23870fc3673428ce4d629` (51,603 bytes).
- Observer outputs (token-keyed, include process metadata): main `f2870df5c3a6dd2ae25d6f6690ed0d8a2e05f09cce373d0c689d96641b2a57c9` (444,594 bytes; 526 predictions + 526 label-shuffle predictions); ordered `b3e0f8c9848ded5dd1bbbaada724b246768eae4dcae6bbc4092ba674173003c2` (324,757 bytes; 504 predictions).
- Committed predictions bundle `protocol_artifacts/predictions.json`: `f51f0650db0bda9df5a32e69de2ad9a21c64da49e9937043c28c01caf5763efd`, 515,384 bytes (unchanged across reruns; deterministic content).
- Commitment file `protocol_artifacts/commitment.json`: `02e55a735c645d27bc4ea3a6ab4b386bd2e29b3cb27b491a1700f2b0de5b7c4d`; committed-to predictions SHA-256 `f51f0650…`; `committed_at_utc` `2027-01-02T02:51:42.997889Z`; file mtime `2027-01-02T02:51:42.997465Z`.
- Evaluator attestation `protocol_artifacts/evaluation_attestation.json`: `e94d9f74623d6f5cf343612ddd8b8b45fad22fe23cbdbdff98d7ed977f5729a6`; `verified=true`, `hash_match=true`, `size_match=true`, `commitment_mtime_before_process_start=true`, `verification_completed_before_truth_read=true`, `truth_read=true`.
- Source hashes in `protocol_log.json`: `run_experiment.py` `57bb5ed7…`, `dataset_spec.py` `6c964e11…`, `stage_generate.py` `0034348a…`, `observer_sandbox_runner.py` `4290dfd4…`, `stage_evaluate.py` `4e72531a…`, `generator.py` `92fab92c…` (unchanged), `observer.py` `af7f626c…` (unchanged), `observer_ordered.py` `d5e46f7e…` (unchanged), `evaluator.py` `65a6b854…` (unchanged). Full hashes and argv are in `protocol_log.json`.

Isolation evidence (recorded both orchestrator-side before launch and inside the observer process):

- Main sandbox before run: 2631 files total = 1 non-input file (`observer.py` SHA-256 `af7f626c…`) + 2630 public JSON files; top-level entries `['observer.py', 'public_inputs']`; `public_input_schema_violations=[]`, `forbidden_name_matches=[]`, `private_dir_inside_sandbox=false`, `private_path_in_argv=false`, `private_path_in_env=false`, `private_path_in_cwd=false`. The stdlib-only runner is outside the sandbox at `/tmp/r4_protocol_run_38stbars/observer_harness/observer_sandbox_runner.py` (SHA-256 `4290dfd4…`, `inside_sandbox=false`).
- Ordered sandbox before run: 1513 files total = 1 non-input file (`observer_ordered.py` `d5e46f7e…`) + 1512 public JSON files; top-level entries `['observer_ordered.py', 'public_inputs']`; same clean isolation flags; same outside runner.
- Both observer processes ran with `-I` (`sys.flags.isolated=true`), `cwd` inside the sandbox, sanitized env (`PATH`, `PYTHONHASHSEED=0`, `LC_ALL`, `LANG` only), `sys.path` containing only the sandbox dir plus standard interpreter/site paths (no repo or private path), `argv/env/sys.path` suspicious-token scans empty, `module_file_inside_sandbox=true`, `harness_file_inside_sandbox=false` with harness hash matching the runner copy, and observed input count/digest matching the orchestrator pre-run inventory exactly. No truth/private filename or schema appears in either sandbox.

## 4. Validation commands and results

```text
python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py
# exit 0; wrote results.json (byte-identical), protocol_log.json, protocol_artifacts/*

python3 -m pytest -q experiments/computation_as_spacetime/wave4/R4_noports/tests/
# 14 passed in 0.36s
```

Existing 8 tests (`tests/test_r4_noports.py`) are unchanged and still pass. New `tests/test_protocol_isolation.py` (6 tests) asserts from the persisted log/artifacts:

1. `test_protocol_log_order_commands_and_distinct_subprocess_pids` — stage sequence `generate -> predict -> predict -> commit -> reveal -> evaluate`; 4 subprocess stages with 4 distinct PIDs equal to their reported PIDs; return codes 0; exact argv/command present; monotonic timestamps; all boolean `order_checks` true.
2. `test_observer_sandboxes_contain_only_observer_and_public_json` — main/ordered sandboxes contain only the observer module copy and expected 2630/1512 public JSON files (2631/1513 files total; top-level `observer.py`/`observer_ordered.py` + `public_inputs` only); zero schema violations; no truth/private filenames, paths in argv/env/cwd, or files; runner harness is outside both sandboxes (`inside_sandbox=false`, `harness_file_inside_sandbox=false`); `python_isolated_flag=true`; observer runtime audit matches orchestrator pre-run digest; no repo/private path in `sys.path`.
3. `test_commitment_existed_before_evaluator_start_and_evaluator_verified` — recomputes predictions SHA-256 equal to commitment; evaluator attestation reports verified hash/size/filename, commitment mtime before process start, verification before truth read; commitment mtime precedes evaluator launch and reported start; evaluator argv includes truth/predictions/commitment; logged hashes match current artifacts and source files; prereg hash exact.
4. `test_evaluator_rejects_tampered_predictions_before_reading_truth` — launches `stage_evaluate.py` on a same-length valid-JSON tampered predictions copy with a deliberately nonexistent truth path; return code 2, attestation `verified=false`, `hash_match=false`, `truth_read=false`, proving verification happens before any truth read.
5. `test_build_observer_sandbox_excludes_private_truth` — constructs a sandbox from a fake run dir containing `PRIVATE/truth.json`; asserts only the observer copy and public JSON are copied, no runner/PRIVATE/truth exists in the sandbox, and copy hashes match the source observer.
6. `test_observer_modules_and_runner_import_only_stdlib` — AST import check on `observer.py`, `observer_ordered.py`, `observer_sandbox_runner.py`: only stdlib modules.

## 5. Result preservation

`results.json` regenerated through the separate-process pipeline has the same SHA-256 as before the correction (`61b20f05bb0c339cca2b802cb20ab6d54ded29191098d3b003a3924071750d59`). Deep JSON comparison against the pre-correction file showed zero value/type/length differences and zero key-set differences; only dictionary key order had differed on the first attempt (bundle serialization), which was fixed by preserving observer feature/prediction insertion order in the committed bundle, yielding byte identity. All dataset counts (526 main = 504 structured + 22 controls; 504 ordered reference; 1030 total), blinding checks (0 forbidden metadata/text leaks; invariance 1.0), metrics, label-shuffle diagnostic (`n=380`, arity 0.0, object 0.7211, dimension 0.0026, arrow 0.4263), comparisons and legacy audits are unchanged. No README result number was changed; README now documents the separate-process protocol, artifacts and updated test count.

## 6. Honest limits / residual risks

1. **Local process isolation, not OS-level confinement.** Stages are separate Python processes with `-I`, sanitized env, sandbox cwd, no private path and audited sandbox contents/schema. A maliciously written observer process on the same user account could still probe guessed absolute paths; the frozen `observer.py`/`observer_ordered.py` do not, and the sandbox contains no private path or metadata. No seccomp/container/namespace/MAC boundary is claimed.
2. **Ephemeral directories removed.** `PUBLIC/`, `PRIVATE/`, the outside harness directory and observer sandboxes are deleted after the run; `protocol_log.json` records their hashes, digests, counts, schemas, harness location and PIDs, and `protocol_artifacts/predictions.json` persists the committed bundle. Re-inspection of the raw public/private files requires rerunning the driver.
3. **Local commitment/timing.** The pre-reveal commitment is a local SHA-256 file plus filesystem mtime and recorded UTC timestamps on one machine; no third-party timestamp/transparency log or cryptographic signature is claimed. Evaluator checks file mtime against its own process start and verifies hash/size before truth read.
4. **Opaque tokens are deterministic hashes.** Public filenames use `SHA-256("R4_PUBLIC_TOKEN_V1|block|example_id")[:20]`; the salt and spec are not in the observer sandbox and the observer runner uses filenames only for grouping. This is opacity, not information-theoretic anonymity against an adversary possessing the example_id list.
5. **No new scientific discovery.** Because dataset/predictions/metrics and `results.json` are unchanged, this note corrects protocol compliance and auditability only. R4's prior misses and limits (finite laboratory; unordered ports as extreme encoding; arrow target definitional; object/dimension truth relative to generator thresholds/declared classes) stand. W6-G's requirement of genuinely unseen rules/families/seeds is not satisfied by this correction and remains separate work.
6. **Scope.** Only Wave-4 R4 was corrected; other lanes are untouched. No commit was made.

## 7. File manifest

Changed/new under `experiments/computation_as_spacetime/wave4/R4_noports/`:

- `run_experiment.py` — rewritten as separate-process orchestrator (spec re-exports preserved for tests).
- `dataset_spec.py` — new: frozen spec + public transforms.
- `stage_generate.py` — new: generator subprocess.
- `observer_sandbox_runner.py` — new: stdlib sandbox observer harness (runs from an ephemeral directory outside the sandboxes; sandboxes contain only the observer module copy + public JSON).
- `stage_evaluate.py` — new: commitment-verifying truth-reveal evaluator subprocess.
- `protocol_log.json` — new: full protocol evidence (commands, argv, PIDs, return codes, timestamps, hashes, isolation/order checks).
- `protocol_artifacts/predictions.json` — new: committed predictions bundle.
- `protocol_artifacts/commitment.json` — new: pre-reveal commitment.
- `protocol_artifacts/evaluation_attestation.json` — new: evaluator verification/metrics attestation.
- `tests/test_protocol_isolation.py` — new: 6 protocol tests.
- `README.md` — updated protocol/evidence/limits sections; results numbers unchanged.
- `results.json` — regenerated byte-identically (no diff).
- Byte-identical/unmodified: `PREREGISTRATION.md`, `generator.py`, `observer.py`, `observer_ordered.py`, `evaluator.py`, `tests/test_r4_noports.py`.

New note: `notes/computation_as_spacetime/wave6/R4_PROTOCOL_CORRECTION.md` (this file).

## 8. Unresolved (`[O]`)

- `[O]` Apply separate-process/pre-reveal protocol to other lanes (L5, R2, R3) if required by later audit.
- `[O]` OS-level confinement / tamper-resistant observer execution and third-party/transparency-log commitment.
- `[O]` W6-G genuinely unseen universe/rules/families experiment (pre-registered surprising prediction and negative controls on unseen data); this correction does not satisfy it.
- `[O]` Independent reimplementation of the observer by a separate party; current observer is the frozen deterministic Wave-4 code.

---

## 9. Dated addendum — persisted run-specific artifacts after verification rerun (2027-01-02)

The Wave-6 independent verification pass (`VERIFICATION_WAVE6.md` §2, §3, §4.1) re-executed
`experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py` on 2027-01-02 at
03:19:03Z–03:19:20Z UTC. The persisted run-specific files now on disk reflect that **latest
verification rerun**, not the earlier 02:51Z run recorded in §3:

- orchestrator PID `710453`; subprocess PIDs `710456` (generate), `710521` (predict main),
  `710583` (predict ordered), `710653` (evaluate), all distinct and return code 0;
- commitment `committed_at_utc` `2027-01-02T03:19:15.837190Z`; evaluator reported process start
  `2027-01-02T03:19:15.882649Z` and finish `2027-01-02T03:19:20.572825Z`; all `order_checks`
  are true (commitment persisted before reveal/evaluator start; verification completed before
  truth read);
- `protocol_log.json` records the new ephemeral run directory `/tmp/r4_protocol_run_idq4hgsl` and
  the new stage timestamps/PIDs.

Deterministic artifacts remain unchanged and byte-identical to §3:

| Artifact | Current SHA-256 (2027-01-02) | Status |
|---|---|---|
| `results.json` (1,470,107 bytes) | `61b20f05bb0c339cca2b802cb20ab6d54ded29191098d3b003a3924071750d59` | byte-identical to §3 |
| `protocol_artifacts/predictions.json` (515,384 bytes) | `f51f0650db0bda9df5a32e69de2ad9a21c64da49e9937043c28c01caf5763efd` | byte-identical to §3; committed-to predictions hash |
| `PREREGISTRATION.md` | `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd` | unchanged |

Run-specific artifacts superseding the hashes quoted in §3:

| Artifact | Current SHA-256 (2027-01-02) |
|---|---|
| `protocol_log.json` | `78f258af2c98810fe40cd66e68617ab9a97e57d6b097f909eb0947a53ee9f28e` |
| `protocol_artifacts/commitment.json` | `ed7bc2585f09509af58fa098efd0c67f4492e97058d6cdc3f7866454259e84e1` |
| `protocol_artifacts/evaluation_attestation.json` | `5fd7c4eddcc2dc3f912d0def8d879c25fcb6e535d42b4c1d5fd58314023a4946` |

Thus the §3 PID/timestamp table and its run-specific hashes remain the historical 02:51Z record;
the files persisted in the repository are the 03:19Z verification rerun, while `results.json`,
the committed predictions bundle and the pre-registration are byte-identical across both. No
protocol or result changed; this addendum records the documentation drift noted in
`VERIFICATION_WAVE6.md` §4.1.
