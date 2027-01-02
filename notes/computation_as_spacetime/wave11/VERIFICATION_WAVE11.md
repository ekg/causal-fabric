# Wave-11 Artifact Verification (pre-synthesis, lane-artifact checkpoint)

*Independent verification of the Wave-11 integrated lane-artifact checkpoint. Worktree `pi-worktree-7ccb62a6-9783-452c-92db-8226c50b5a47-s0-0` at HEAD `e994331dbb32f79adf30474a412f103318540d4e` ("Wave 11: integrate replacement W11-A constructive worlds lane"); prior-wave baseline `804a839c` (Wave 10 integration). Verifier: `research-worker` subagent. Toolchain observed: Python 3, Lean `4.37.1`, Lake `5.0.0-src+6be762c`. Read first: `DIRECTION.md` in full, `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`, `notes/computation_as_spacetime/orientation.md`, Wave-10 baseline records (`notes/computation_as_spacetime/wave10/{SYNTHESIS_WAVE10.md,STATUS_WAVE10.md,FINAL_VERIFICATION_WAVE10.md}`), all W11-A–J notes and lane READMEs, and inspected all lane producers/checkers/tests and W11-H Lean sources/reports. No lane note/lab/result/table, prior-wave file, manuscript, `claims.tsv`, Lean source, or official `run_eval/` artifact was modified by this pass. Only this note was written; no commit; no staged files. Temporary mirror `.w11verify_tmp/`, `__pycache__` created by checks, and materialized `proofs/lean_mathlib/.lake/` were removed before the final hygiene check.*

**Evidence labels.** **[H]** file/JSON/hash read back in this pass; **[E]** exact command rerun in this pass; **[V]** protocol/evaluation/verifier JSON parsed and independently checked; **[R]** residual risk/verification limitation; **[O]** open. Counts of checks/tests/theorems/modules/probes/hashes below are reproducibility and audit evidence only, not conceptual progress on `DIRECTION.md`'s question.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation—distinctions maintained through interventions, transformations continuing, new organization arising and interacting without annihilation—and which structures are supplied, recoverable, necessary or only representation-relative? This pass does not reopen the mathematics; it verifies that the Wave-11 lane artifacts claiming to address this question are in scope, reproducible, correctly hashed, honestly scoped and mutually consistent before synthesis/audit/manuscript integration.
2. **Alternatives and assumptions held open.** All Wave-11 lanes are declared finite/declared-class specializations: asynchronous consumptive rewrite/assembly worlds (A), catalytic copy/repair architectures on bounded-degree and low-diameter carriers (B), unary-binary term growth (C), finite graph intervention/response carriers (D), a 16-state deterministic local world (E), a single-token heterogeneous carrier (F), locally generated catalytic-rewrite histories (G), finite Lean cores of W10-G/W10-J (H), a port-event causal fabric (I), and cross-disciplinary source transfer (J). No global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame or quantum-gravity/curvature/agency/selection claim is installed or verified. Logical viability is not evolutionary selection.
3. **What counts as pass, boundary or failure for this pass.** *Pass:* scope/preservation intact; every executable lane command reproduces recorded counts and byte-identical result hashes from mirrored copies; W11-G official snapshot and protocol-bound hashes match with the honest miss disclosed and not concealed; W11-H static report validates and (if feasible) the full Lean verifier passes; language is honestly limited. *Boundary:* disclosed finite/declared-class limits, provenance paths in the preserved Lean report, and the preserved honest miss in W11-G. *Failure:* a non-reproducible hash/count, altered official `run_eval`, unauthorized/prior-wave edit, hidden post-reveal tuning, missing/stale official record, staged/untracked leftovers, or counts treated as conceptual progress.
4. **Avoiding proxy progress.** The substantive checks are exact reproduction, preservation, protocol/commitment/blinding integrity, honest-miss preservation, full Lean verification, and whether scope/limits/non-completion language is intact. The many counts below (93/93, 43/43, 25/25 modules, 2411 constants, 1404 theorems, 1097 probes, 55 checks, etc.) are audit evidence only. No lane count, theorem count or check count is treated as conceptual advance.
5. **Unresolved / redirection.** Verification does not close any Wave-11 open item. No W11-K synthesis, adversarial review, audit-fix pass, status ledger or manuscript Draft 0.11 exists at this checkpoint (all correctly pending in `ORCHESTRATION_LOG.md`). The preserved discrepancies below (W11-G note evaluator-hash transcription, `verification.json` field-name description, W11-H report provenance paths) should be routed to the audit/synthesis pass; the overall program remains **not completed**.

---

## 1. Verdict

**PASS-with-gaps (documentation/provenance gaps only; no artifact, scope, reproducibility, protocol or integrity defect found).**

- **Repository hygiene/scope: PASS.** Since Wave-10 baseline `804a839c`, exactly **78 paths** changed: **62** under `experiments/computation_as_spacetime/wave11/`, **12** under `notes/computation_as_spacetime/wave11/` (11 notes/log/brief + `ORCHESTRATION_LOG.md`), and **4** authorized Lean paths (`Wave11Formal.lean` new; `Integration.lean`, `README.md`, `CORRESPONDENCE.md` modified). No disallowed path. Prior waves (`wave1`–`wave10` notes and experiments), `claims.tsv`, all `claims_round*.tsv`, `manuscript_causal_fabric.md`, other manuscripts, `STATUS.md`, `README.md`, `DIRECTION.md`, `AGENTS.md` are byte-identical to `804a839c`. `git diff --check` RC 0; 0 staged files; 0 symlinks in Wave-11 trees; final working tree clean except this new note. The 62-file official experiment manifest is identical before and after all reruns.
- **Nine executable lanes (W11-A–F, I, J and W11-G protocol): PASS.** Every producer/checker/test reran RC 0 from a mirrored copy; every reconstructed `results.json` is byte-identical to the committed official artifact and matches the hash recorded in its note/README.
- **W11-G blinded Round 6: PASS (with the preserved honest miss).** Official evaluation has **55 checks, 54 pass, 1 honest miss** (`h3_census1_cx_exact_blind`), `prereg_all_checked_pass=false` preserved; no concealment or post-reveal tuning found. Frozen preregistration/implementation hashes match the actual files; salt commitment, public-id blinding, commitment ordering, 11 protocol-bound hashes, copy-only independent verifier (`ok=true`, `n_checks=31`, `n_statuses_recomputed=55`, 0 status/metric mismatches) and 4 pytest pass all verified. Verifier/blinding audit were run only on a byte copy; live `run_eval/` was never passed to the verifier.
- **W11-H Lean: PASS (full verifier rerun in this worktree).** After materializing the pinned Mathlib cache (9211 files) inside `proofs/lean_mathlib/.lake`, the unchanged full verifier exited 0 with **`passed=true`, `failures=[]`, 25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 public-theorem probes, 0 forbidden/advisory tokens, 0 violations**, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`. Stable report fields are identical to the preserved `cf_verify_w11.json`; static validation of anchors/report/docs also passed.
- **Language/scope/limits: PASS.** All ten notes carry orientation records citing `DIRECTION.md`, supplied-vs-derived ledgers, limits/open items and explicit non-completion and no-physical-claim language. Honest negatives and boundaries are retained; counts are explicitly labelled audit/attestation evidence, not conceptual progress.
- **Gaps (all documentation/provenance; no recomputation or protocol failure).**
  1. **W11-G note §7 hash transcription error [H]:** the note's "Official hashes" frozen-implementation list records `evaluator.py` as `627df08a71b1cbae28880d19aa97468a8f0d6990d001b71a9f56cf3f2bbf14d1`. The actual file, `PREREGISTRATION.md` frozen block, `protocol_log.json` (`frozen_hash_check.actual/expected`), and official evaluation all use **`8ee6e09f548ca2c202261df9646038917005f4bd1f1f7dfe43195f228295f8ed`**. `627df08a…` occurs nowhere else in the repository. The protocol chain is internally consistent and passed its frozen-hash check; the note entry is a transcription error only (correct in synthesis/audit).
  2. **W11-G note/README field-name inaccuracy [H]:** both say `run_eval/verification.json` has `failures=[]`, but the actual `verification.json` has no `failures` key; it has `evaluator_failures=["h3_census1_cx_exact_blind"]`, `checks` (31/31 true), and `ok=true`. The honest miss is explicitly disclosed in note §3.4 and README, so this is naming imprecision, not concealment.
  3. **W11-H report provenance paths [H]:** the preserved `cf_verify_w11.json` embeds absolute compile commands rooted at the W11-H worker worktree `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`, not this integrated worktree. The note's "all pointing inside this worktree" is true of the generation worktree. This is generation provenance only (analogous to W10 E4/G2); stable fields were validated and the full verifier rerun here passed with identical counts.
  4. **Literature spot-check only [R]:** W11-J's structured source ledger and the smaller prior-art ledgers were read for labels/qualifications, not independently re-fetched end-to-end. A bounded spot-check confirmed the bibliographic locators for Dijkstra (1974, *Comm. ACM* 17(11):643–644, DOI `10.1145/361179.361202`) and Dittrich & Speroni di Fenizio (`arXiv:q-bio/0501016`, 12 Jan 2005) match W11-J S8/S2; the remaining source claims remain lane self-reports with explicit `[P]/[P-A]/[S]/[I]` labels and no novelty claims.
  5. **Recorded historical precisions (not edits) [H]:** W11-D records that W8-J's `Q4` vs `torus4x4` panel item is corrected by `Q4 ≅ C4 □ C4`; W11-H records that W10-G E2.1(ii) selected-route cost equality needs `g=0`. Prior notes are preserved unchanged; synthesis/audit should carry these forward.

---

## 2. Repository hygiene, scope and preservation

All commands run from the worktree root with relative paths.

| Check | Exact command | Observed |
|---|---|---|
| Changed paths vs baseline | `git diff --name-only 804a839c HEAD` | 78 paths: 62 experiments/wave11 + 12 notes/wave11 + 4 authorized Lean |
| Disallowed-path filter | programmatic filter against authorized prefixes/files | **NONE** |
| Prior waves preservation | `git diff --stat 804a839c HEAD -- notes/computation_as_spacetime/wave{1..10} experiments/computation_as_spacetime/wave{1..10}` | empty (0 files) |
| Key files preservation | `git diff --quiet 804a839c HEAD -- claims.tsv manuscript_causal_fabric.md STATUS.md README.md DIRECTION.md AGENTS.md COMPUTATION_AS_SPACETIME_PROGRAM.md` | all RC 0 (unchanged) |
| Whitespace/conflict | `git diff --check` | RC 0, no output |
| Staged files | `git diff --cached --name-only \| wc -l` | `0` |
| Symlinks | `find notes/computation_as_spacetime/wave11 experiments/computation_as_spacetime/wave11 -type l \| wc -l` | `0` |
| Official experiment manifest | `find experiments/computation_as_spacetime/wave11 -type f -print0 \| sort -z \| xargs -0 sha256sum` before vs after all reruns | **identical** (62 files) |
| W11-G official `run_eval` manifest | sha256sum before vs after copy-only verification/audit | **identical** (17 files) |
| Final working tree | `git status --short` | only `?? notes/computation_as_spacetime/wave11/VERIFICATION_WAVE11.md` |
| Lean mathlib cache | materialized temporarily under `proofs/lean_mathlib/.lake` (8.2G, 9211 files), then removed | no tracked/untracked leftovers |

**Scope note.** No Wave-11 status ledger, W11-K synthesis, adversarial review, audit fixes, or manuscript Draft 0.11 exists at this checkpoint; `ORCHESTRATION_LOG.md` keeps all six integration boxes unchecked and explicitly says status entries are appended only after artifacts/checks exist. Integrated commits (`675bddd4`, `8f079c9a`, `e994331d`) are labelled pre-audit checkpoints. This is consistent with the requested checkpoint.

---

## 3. Lane-by-lane executable reruns

Method: each lane directory was copied with `cp -a` into `.w11verify_tmp/experiments/computation_as_spacetime/wave11/`; all producers/checkers/tests ran there with `PYTHONDONTWRITEBYTECODE=1` and bounded `timeout`, so official artifacts were never rewritten. Every lane RC 0; every mirrored `results.json` SHA-256 matched both the official file and the value recorded in its note/README.

| Lane | Exact commands (from mirrored lane directory) | Observed results | Official results SHA-256 (MATCH) |
|---|---|---|---|
| **W11-A** | `python3 w11a_lab.py`; `python3 check_w11a.py`; `python3 -m unittest -v test_w11a.py` | producer RC0; checker `checks_total=93 checks_passed=93` / `CHECK OK`; `Ran 11 tests ... OK` | `8126479382458112a0bda13bef1277644af6c4d2c6be9fc6123085d5d92a3c69` |
| **W11-B** | `python3 w11b_lab.py`; `python3 -m unittest -v tests/test_w11b.py` | producer `checks: 9 / 9`; `Ran 8 tests ... OK` | `3e267c9d3763c8e54f8fbb406daeabe4d66b850ab434eb4b776adde3b4019d80` |
| **W11-C** | `python3 w11c_lab.py results.json`; `python3 check_w11c.py results.json`; `python3 -m unittest -v test_w11c.py` | producer `[1, 3, 13, 67, 121, 121]`, caps `[1,3,13,183,33673,1133904603]`, witness pairs ok, repair failures 0, canonical digest `7d21fb99…0e2f3b`; checker `43 total, 43 passed, 0 failed`; `Ran 6 tests ... OK` | `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee` |
| **W11-D** | `python3 w11d_derived_geometry.py`; `python3 -m unittest -v tests/test_w11d_derived_geometry.py` | producer `checks: 17/17`; `Ran 11 tests ... OK` | `2290879e93a1f3b5e7555b170b66cd3f39d8c69407770be37905d5ab53b76f5b` |
| **W11-E** | `python3 w11e_lab.py`; `python3 check_results.py`; `python3 -m unittest -v test_w11e.py` | producer `checks: 26 / 26 all_checks_pass= True`; checker `INDEPENDENT CHECK: 31 / 31 passed; ok= True`; `Ran 5 tests ... OK` | `b08e8cba2e2940ce1af7d754f5b778a403d4246476ce6faa02c8507a7f5ad8c8` |
| **W11-F** | `python3 w11f_lab.py`; `python3 -m unittest discover -s tests -p 'test_*.py' -v` | producer `checks_passed: 5, checks_total: 5`; `Ran 7 tests ... OK` | `7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900` |
| **W11-I** | `python3 pef_lab.py`; `python3 independent_check.py` | producer `n_checks 26, n_pass 26, all_checks_pass true`, canonical `5efbd472…404b4a2`; checker `independent_checks 35, passed 35, failed []`; results file hash confirmed | `d5ed4de1052600a6a79cfd374efee2a3a6a4b10ecff909a66451d7b494cb7b7e` |
| **W11-J** | `python3 w11j_lab.py` | producer RC0, all recorded check flags true, results rewritten deterministically; note records `ALL_CHECKS_PASS: True` (8/8) | `a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004` |

**Recorded lane-file hashes also confirmed [H]:** W11-I `pef_lab.py` `b1f0a884…0841a2a` and `independent_check.py` `cc8106ec…7c42f`; W11-J `w11j_lab.py` `a3da93e9…37aa17ed`. W11-A/B/C/D/E/F notes/READMEs record the same result hashes above (D's is in the note; E's in the note); no result-table hash mismatch found in A–F, I, J.

---

## 4. W11-G — blinded Round 6 protocol, hashes, copy-only verification

Official artifacts under `experiments/computation_as_spacetime/wave11/W11_G_blinded_round6/run_eval/` were read only. `audit_blinding.py` and `independent_verify.py` were run **only against a byte copy** `.w11verify_tmp/W11G_run_eval_copy/`; `independent_verify.py` was **never** invoked on live `run_eval`. Official `run_eval` manifest before/after all checks: identical (17 files).

**Frozen preregistration [H]/[E].** `PREREGISTRATION.md` SHA-256 `ea9cae1d49b0d776fc4ed9e397c6c781673396573a8b62d35a952e4c9f75159c` matches the note. The machine-readable frozen block's 8 entries all match actual files: `audit_blinding.py` `724ab230…8f0c1ca`, `calibrate.py` `1212e577…069ca3d`, `evaluator.py` `8ee6e09f…5295f8ed`, `frozen_calibration.json` `aecfd6ab…e33774ab55`, `generator.py` `e7e9512e…402caf257`, `independent_verify.py` `2c1c0dad…5a91a7da`, `observer.py` `4441d392…572fbfdb`, `run_experiment.py` `14a24457…b182563`.

**Commitment / secret-salt / blinding audit [V]/[E].**
- Fresh salt `69ab9329a89672595deafe3a50f1b3bd` (16 bytes); `SHA-256(raw salt) = 6548e03e2535e7ba9b6575bdcd0ac517788df50610036bfe5f2f91a43222ce1f` equals `truth_commitment.salt_commitment_sha256` and `salt_reveal.salt_sha256`. `truth_commitment.json` fields match public/truth/prereg/calibration/generator/verifier files; `prereveal_commitment.json` fields match public/truth/prereg/calibration/predictions/salt-reveal/verifier files (all 13 checks true). Neither commitment contains `salt_hex`.
- Phase ordering from `protocol_log.json`/commitments [H]: generator end `16:07:48.984906Z` < `truth_commitment` created `16:07:48.987015Z` < first observer `16:07:49.027351Z` < observer end max `16:07:50.313066Z` < salt reveal `16:07:50.454716Z` < `prereveal_commitment` `16:07:50.460139Z` < evaluator start `16:07:50.461481Z` < evaluator end `16:07:50.680260Z` < blinding-audit end `16:07:50.913421Z`. Six distinct PIDs (`2697108` generator, `2697113` observer, `2697133` permutation audit, `2697169` relabel audit, `2697178` evaluator, `2697183` blinding audit); `frozen_hash_check.ok=true`, `mismatches=[]`, `verifier_sha256_at_eval_time = 2c1c0dad…5a91a7da`.
- Secret-salt reconstruction independently checked [V]: with the revealed salt, 160/160 public ids reconstruct from `W11G_PUBLIC_TOKEN_v1|salt|split|canonical_index` (and 160/160 match the public bundle); the legacy token formula yields 0/160 without salt. Salt string is absent from `public_fabrics.json`, `predictions.json` and `observer_self_report.json`; public bundle contains none of `W11G_`, `self_maintenance`, `truth`, `class`, `source_index`, `canonical_index`, `template`, `repair`. `blinding_audit.json` copies were deterministic: copy SHA-256 equals official `4f2210a127afccd9e6b23c988daa9c46ae33b181aefc7d28962baf53d2932fc6`; 12/12 checks true.
- 11/11 protocol-bound hashes in `protocol_log.json.artifact_hashes_final` match the files on disk [V]: public `e07e3bdd…f007fa6`, truth `53363180…f536d17`, predictions `29df10c4…b60d5e73d`, evaluation `e6f4e74c…f942a25b17`, blinding audit `4f2210a1…d2932fc6`, protocol log `d445e49c…614c036a1`, observer self-report `b0525c12…bea8e8e8`, truth commitment `be9eebfa…c643665`, salt reveal `0b3d4c7c…ba88e50c`, prereveal commitment `b1519284…328d675`, relabel predictions `2f96498d…1f88b6154`.

**Official evaluation / honest miss [V].** `run_eval/evaluation/evaluation.json` (SHA-256 `e6f4e74c…25b17`) has **55 checks: 54 pass, 1 fail** — `h3_census1_cx_exact_blind`, `prereg_all_checked_pass=false`, `failures=["h3_census1_cx_exact_blind"]`. The failing check's observed values match the note: `census1` C/X paired same 40/40, paired AUC `0.500`, C/X two-class BA `0.4375` outside pre-registered `[0.45,0.55]`; truth rates C `1.000`, X `0.000`, S `0.500`, M `0.275`; C/X construction equalities 40/40; 1-WL distinguishes C/X 0/40 and C/M 0/40; `prov` 3-way BA `0.741667`, truth agreement C/X/M `1.000`, S `0.725`. The miss is preserved and openly analysed in note §3.4 and README; no threshold/feature/verifier change after eval (frozen hashes above; dev `cx_ba 0.479` inside band vs eval `0.4375`). No concealment found.

**Copy-only verifier and pytest [E].**
- `python3 -I audit_blinding.py --run-dir <copy>`: RC0, `ok=true`, 12/12 checks true.
- `python3 -I independent_verify.py <copy>`: RC0, `ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `status_mismatches=[]`, `metric_mismatches=[]`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, `verifier_self_hash = verifier_prereg_hash = 2c1c0dad…5a91a7da`. Official preserved `run_eval/verification.json` SHA-256 is `4bb0554ed551b80f47713c5bbd8436b8d9b8949e745405057af0a3023c44cae9`.
- Mirror `python3 -m pytest -q` (W11-G tests): **4 passed** in 0.05s.
- Note/README verification coverage limits are accurate: independence is recomputation/metric/status/protocol auditing; generator replay reuses `generator.py`, fresh observer runs reuse `observer.py`; isolation is local cooperative hygiene only, timestamps are local wall-clock/filesystem.

---

## 5. W11-H — Lean cores: static validation and full verifier rerun

**Static validation [H].**
- Files on disk under `proofs/lean/CausalFabric/`: 25 `.lean` modules; report `modules` matches exactly (25/25). `Wave11Formal.lean` SHA-256 `cc5729f4a9410a6bc55b050774627ffe27c05f10107ad47258b0b901335e60d5`; `Integration.lean` `3dd755b3…f943352`; `README.md` `4eead464…25e7d`; `CORRESPONDENCE.md` `82ae4bf2…bdb261`; preserved report `cf_verify_w11.json` `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797`.
- Static scan using the verifier's own `static_scan`: 25 files scanned, **0 forbidden hits** (`sorry`, `admit`, `native_decide`, `unsafe`, `axiom`) and **0 advisory hits** (`implemented_by`, `extern`, `skipKernelTC`); `status=pass`. `Wave11Formal.lean` has 51 top-level declarations (30 theorem/lemma), no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`. `Integration.lean` adds the `Wave11Formal` import and **19 explicit anchors** (11 `Maintenance.*`, 8 `Information.*`); every anchor has a matching declaration in `Wave11Formal.lean`; no missing imports/cycles.
- Report `cf_verify_w11.json` fields validate: `passed=true`, `failures=[]`, 25 modules, `axiom_audit`: `checked_constants=2411`, `theorems=1404`, `violation_count=0`, allowed `["propext","Classical.choice","Quot.sound"]`; `print_axioms`: `requested=1097`, `observed=1097`, `missing=[]`, `violations=[]`; `topology.status=pass`, `integration.status=pass`, `compile.all_ok=true`. Relative to the preserved W10 report (`24` modules, `2237`, `1311`, `1036`), deltas are `+1/+174/+93/+61`, matching the note. README/CORRESPONDENCE describe the same counts, scope, manual correspondence, and §16 gaps.

**Full verifier rerun in this worktree [E].** The worktree initially had no `proofs/lean_mathlib/.lake` (Mathlib cache absent). `lake env lean --root=../lean ../lean/CausalFabric/Wave11Formal.lean` was attempted with a 45 s bound and stopped during dependency materialization (not a Lean failure). The exact cache command from the note was then run from `proofs/lean_mathlib`:

```bash
mkdir -p proofs/lean_mathlib/.lake/tmp
cd proofs/lean_mathlib
MATHLIB_CACHE_DIR=.lake/cache XDG_CACHE_HOME=.lake/xdg TMPDIR=.lake/tmp lake exe cache get
```

It exited 0 and materialized **9211 cache files** (8.2G, `.lake/` ignored). From the repository root:

```bash
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out .w11verify_tmp/cf_verify_w11_rerun.json
```

Exited **0**: `passed=true`, `failures=[]`, **25/25 modules**, **2411 audited constants**, **1404 theorem constants**, **1097/1097 probes**, **0 violations**, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; `generated_utc=2027-01-02T17:09:56Z`. Stable fields are identical to the preserved report (including module list, imports, counts, allowed axioms, statuses; a programmatic stable-field comparison returned `True`). Only `generated_utc` and the absolute compile-command provenance root differ (rerun root is this worktree). The official `cf_verify_w11.json` was not overwritten; the rerun report was written under the temporary mirror (subsequently removed).

**Precision/scope checks [H].** The note's recorded W10-G precision (E2.1(ii) selected-route cost equality requires `g=0`; prior note preserved) is explicit in `W11-H_lean_cores.md` and `CORRESPONDENCE.md` §16. The note and README explicitly state the finite-core formalization is not a constructive local world, uses supplied synchronous updates/observation maps, and does not establish generativity, geometry, curvature or dimension.

---

## 6. Scope, limits, honest negatives, no-physical-claim and non-completion language

- **Orientation/supplied-data accounting:** every W11-A–J note has an orientation record citing `DIRECTION.md`/`AGENTS.md`, declares its carrier/realization class, observation/intervention semantics and supplied vs derived data, and lists files/commands/limits/open items. No primitive global clock, foliation, metric, lattice or geometry is installed as an emergent conclusion.
- **Honest negatives/boundaries preserved:** W11-A (non-uniform active-repair partial; finite structural vocabulary; supplied carrier/budget); W11-B (general consumption closure necessary but not sufficient; copy subclass lacks turnover; finite graph checks only); W11-C (fixed-budget cap `q_b`; retention/non-conservation load-bearing; no anti-spectator `Nov` claim); W11-D (no representation-invariant step/cone/repair value beyond coarse invariants; rule-faithfulness load-bearing; no graph-connectivity-as-curvature claim); W11-E (F1–F8 failure conditions; encoding/scale relativity; no intrinsic ontology); W11-F (local trap, no common algebra/potential, finite carrier limits); W11-G (one honest calibration-band miss; C/X not untyped-isomorphic; effective sample 40 sources, not 160 i.i.d.); W11-H (manual correspondence, supplied models, substantial constructive gap); W11-I (bounded finite checks; support sufficiency hypothesis; no geometry/observer construction; no completion); W11-J (refused transfers and exact guards; source-read-status caveats).
- **No physical/quantum-gravity/curvature/dimension/agency/selection claim:** all notes/READMEs carry explicit disclaimers; searches for affirmative emergent-curvature/dimension/gravity or program-completion claims found only negated statements. Low diameter is repeatedly distinguished from dimension; existence in the fabric is distinguished from observer accessibility; logical viability from evolutionary selection.
- **Counts are not progress:** lane notes label check/test/state/theorem counts as audit/verification/attestation evidence only (e.g., W11-A §0.4/README; W11-D §0.4; W11-F §0.4; W11-H "No proxy progress"/"attestation counts, not research progress"; W11-G "Accuracy, check, process and test counts are audit evidence only"; W11-J §0.4). No lane, check, probe, module or theorem count is treated as conceptual advance in the artifacts or in this note.
- **Non-completion:** the overall program is explicitly not completed in W11-B, W11-C, W11-G, W11-I, W11-J and the brief; W11-A/D/E/F/H state the corresponding boundary/unresolved scope. No Wave-11 synthesis/status/manuscript completion claim exists at this checkpoint.

---

## 7. Residual risks and verification limits

1. **W11-G note hash transcription error** (gap 1 above) remains in the artifact until the audit-fix pass; any downstream copy must use `8ee6e09f…5295f8ed` for `evaluator.py`, not `627df08a…`.
2. **W11-G verification.json field-name** (`failures=[]` vs actual `evaluator_failures=[...]`) should be corrected in synthesis/audit prose; the underlying miss is honestly recorded in the evaluation and note §3.4.
3. **W11-H report provenance** embeds the generation worktree absolute paths; preserved unchanged as historical report (same treatment as W10 E4/G2). The full rerun here independently confirms the counts and PASS.
4. **Literature ledgers:** only bounded spot-check of two citations was performed; all other primary/secondary labels, page/theorem locators and no-novelty claims remain lane self-reports. No external claim was promoted to primary verification by this pass.
5. **Finite/declared scope:** every lane result is finite or declared-class; no asymptotic or all-parameter claim is certified by finite lab runs. W11-G isolation is cooperative code hygiene only; effective sample is 40 sources.
6. **Checkpoint scope:** W11-K synthesis, adversarial review, audit fixes, status ledger and manuscript Draft 0.11 are absent by design; prior-wave preservation was verified against `804a839c`, not against a future audit-fix commit.
7. **Historical precisions** (W11-D `Q4≅C4□C4`; W11-H W10-G `g=0`) must be propagated by synthesis/audit without editing frozen prior notes.

---

## 8. Commands and changed files

Commands run (relative to worktree root unless shown; all official reads were non-mutating; reruns used a mirror):

```bash
# orientation and scope
git status --short; git log --oneline -5; git diff --name-only 804a839c HEAD
git diff --stat 804a839c HEAD
git diff --quiet 804a839c HEAD -- claims.tsv manuscript_causal_fabric.md STATUS.md README.md DIRECTION.md AGENTS.md
git diff --stat 804a839c HEAD -- notes/computation_as_spacetime/wave{1..10} experiments/computation_as_spacetime/wave{1..10}
git diff --check; git diff --cached --name-only

# mirror and lane reruns (A-F, I, J)
mkdir -p .w11verify_tmp/experiments/computation_as_spacetime/wave11
cp -a experiments/computation_as_spacetime/wave11/W11_* .w11verify_tmp/experiments/computation_as_spacetime/wave11/
find experiments/computation_as_spacetime/wave11 -type f -print0 | sort -z | xargs -0 sha256sum > .w11verify_tmp/official_manifest_before.sha256
# in each mirrored lane dir (PYTHONDONTWRITEBYTECODE=1, timeout 300):
#   W11-A: python3 w11a_lab.py; python3 check_w11a.py; python3 -m unittest -v test_w11a.py
#   W11-B: python3 w11b_lab.py; python3 -m unittest -v tests/test_w11b.py
#   W11-C: python3 w11c_lab.py results.json; python3 check_w11c.py results.json; python3 -m unittest -v test_w11c.py
#   W11-D: python3 w11d_derived_geometry.py; python3 -m unittest -v tests/test_w11d_derived_geometry.py
#   W11-E: python3 w11e_lab.py; python3 check_results.py; python3 -m unittest -v test_w11e.py
#   W11-F: python3 w11f_lab.py; python3 -m unittest discover -s tests -p 'test_*.py' -v
#   W11-I: python3 pef_lab.py; python3 independent_check.py
#   W11-J: python3 w11j_lab.py
sha256sum <mirrored results.json> vs <official results.json>   # all 8 MATCH

# W11-G (byte copy only; never verifier on live run_eval)
cp -a experiments/computation_as_spacetime/wave11/W11_G_blinded_round6/run_eval .w11verify_tmp/W11G_run_eval_copy
find .../W11_G_blinded_round6/run_eval -type f -print0 | sort -z | xargs -0 sha256sum > before
( cd experiments/computation_as_spacetime/wave11/W11_G_blinded_round6 && python3 -m pytest -q )
( cd experiments/computation_as_spacetime/wave11/W11_G_blinded_round6 && python3 -I audit_blinding.py --run-dir ../../../../.w11verify_tmp/W11G_run_eval_copy )
( cd experiments/computation_as_spacetime/wave11/W11_G_blinded_round6 && python3 -I independent_verify.py ../../../../.w11verify_tmp/W11G_run_eval_copy )
sha256sum run_eval before vs after   # identical

# W11-H static + full verifier (cache materialized temporarily, then removed)
lake --version; ( cd proofs/lean_mathlib && lake env lean --root=../lean ../lean/CausalFabric/Wave11Formal.lean )  # attempted; dependency fetch only before cache
( cd proofs/lean_mathlib && MATHLIB_CACHE_DIR=.lake/cache XDG_CACHE_HOME=.lake/xdg TMPDIR=.lake/tmp lake exe cache get )  # RC 0, 9211 files
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out .w11verify_tmp/cf_verify_w11_rerun.json  # RC 0, PASS

# cleanup
rm -rf -- experiments/computation_as_spacetime/wave11/W11_G_blinded_round6/__pycache__ proofs/lean/CausalFabric/__pycache__
rm -rf -- .w11verify_tmp proofs/lean_mathlib/.lake
git status --short; git diff --check
```

**Created (only this file; no lane/prior/manuscript/Lean/run_eval file edited; no commit; no staged files):**

- `notes/computation_as_spacetime/wave11/VERIFICATION_WAVE11.md` (this note).

*This verification is a pre-synthesis artifact/verification gate (PASS-with-gaps, documentation/provenance gaps only). It does not complete the Wave-11 cycle or the overall computation-as-spacetime program, and makes no physical, curvature, dimension, quantum-gravity, agency, selection or novelty claim.*

---

## Post-audit addendum (Wave-11 audit-fix pass)

*Dated 2027-01-02; appended by the Wave-11 audit-fix pass at HEAD `218b89ee5ea47a4cf9e9ceeb646ddb440a878866`. All historical text above is preserved unchanged. Detailed finding-by-finding resolutions are in `notes/computation_as_spacetime/wave11/W11_AUDIT_FIXES.md`.*

**Scope.** This addendum resolves the verification gaps recorded in §1/§7 and integrates the adversarial-review findings (`ADVERSARIAL_REVIEW_WAVE11.md`, preserved unedited). No `run_eval/` file, Lean source, manuscript, prior-wave file, `ORCHESTRATION_LOG.md` or staged file was modified; no commit.

1. **W11-G gap 1 resolved (evaluator hash transcription).** `W11-G_blinded_round6.md` §7 now records the actual frozen `evaluator.py` SHA-256 `8ee6e09f548ca2c202261df9646038917005f4bd1f1f7dfe43195f228295f8ed` (the pre-audit `627df08a…` entry is preserved only in the historical note with an explicit correction); `PREREGISTRATION.md`, `protocol_log.json` and `run_eval/` were not modified.
2. **W11-G gap 2 resolved (verification.json field names).** `W11-G_blinded_round6.md` and its README now correctly describe `run_eval/verification.json` as `ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, **no `failures` key**, `metric_mismatches=[]`, `status_mismatches=[]`. `run_eval/evaluation/evaluation.json` remains `n_checks=55`, 54 pass, 1 fail `h3_census1_cx_exact_blind`, `n_failures=1`, `failures=["h3_census1_cx_exact_blind"]`, `prereg_all_checked_pass=false`, 160 derived worlds from 40 effective sources. Never reported as 55/55; verifier `ok=true` is distinguished from all-preregistered-pass.
3. **W11-H gap 3 resolved (report provenance).** `W11-H_lean_cores.md`, `proofs/lean/CausalFabric/README.md` and `CORRESPONDENCE.md` now state that the preserved `experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json` (SHA-256 `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797`, unchanged) embeds absolute compile-command/warning paths rooted at the W11-H generation worktree `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`, not at the integrated checkout. The full independent Lean verifier PASS recorded in §5 above is carried forward: 25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 public-theorem probes, 0 violations, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; stable report fields identical to the preserved report (only `generated_utc` and compile-root provenance differ).
4. **Coverage blocker closed (audit of W11-H and W11-J).** `W11-H_lean_cores.md`, `Wave11Formal.lean`, `Integration.lean` (19 anchors), `README.md`, `CORRESPONDENCE.md` §16 and `cf_verify_w11.json` were read and cross-checked: 30 theorem/lemma declarations in the new module match the note; 19 explicit integration anchors match declarations; report fields match the note; the only defect found was the provenance wording now corrected above. `W11-J_cross-disciplinary_transfer.md`, its 18-source ledger, `w11j_lab.py` and `results.json` were audited: the lab was rerun and reproduced byte-identical `results.json` (`a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004`, 8/8 checks, `w11j_lab.py` hash unchanged `a3da93e9155625a4197ad12ada88dbb7732d0bb5efbc1efe8c5f3cfa37aa17ed`); the only defect found was the Dittrich `S2` version/date (arXiv v1 is 12 January 2005; the 7-page PDF copy is headed 22 June 2005; journal version 2007), now qualified in the note. No other W11-J ledger/lab/results defect was found; several sources remain honestly labelled `[S]`/`[P-a]`/`[I]`.
5. **Review finding E1 (W11-D 4-cycle counts) is refuted by independent recomputation.** Direct 4-vertex enumeration and the standard identity `tr(A^4) = 2E + 2Σ_v d_v(d_v−1) + 8·C4` give **24** unoriented 4-cycles for `torus4x4` and **32** for `circ16(1,5)` (traces 640/704), confirming the original note/lab. The review's `48/56` came from `2E + Σd(d−1) + 8C4`, missing a factor 2 on `Σd(d−1)` (for `C4` that formula gives 24 instead of 32). The `24/32` values are kept; the note/lab/test now display the identity and the test adds an independent direct enumeration check. Non-isomorphism conclusion survives.
6. **Review findings E2–E7 and G1–G4 applied.** W11-A Theorem 1(4) proof sentence replaced by the correct terminal `A_v=1` ⇒ later `R2`/`R5`-from-`v` (or `R5` arrival) argument; W11-A noisy control explicitly declared an exogenous token-relabeling process (not a rule-instance world) with mass-drift reporting (initial 8, range 8–22, max drift 14); W11-C title/abstract/headline/README/synthesis qualified as a finite-seed retaining term-grammar closure over supplied `{e,s,p}` with unbounded token-count/retention cost, fixed-budget cap `q_b`, two-token leaf-deletion absorbing failure, and not semantic novelty/anti-spectator/W10-B escape; W11-I W2 placed in a declared finite parametric meta-schema `Dbl[X]:X↦XX` with 1-in/1-out bounded ports and growing word-type-label cost (widths/fresh counts unchanged 1 vs 7; producer 27/27, independent 36/36); W11-D D5 notation separated (`Λ_dbl` doubling, `λ_2` spectral gap, `λ(a,S)` cut distance) and W11-B square-lattice exact ball bound `1+2r(r+1)` separated from the Moore corollary `M(4,r)=2·3^r−1`; W11-E explicit `τ_A^enc`/`τ_B^enc` (encoding-specific) vs `τ_bit1`/`τ_bit0` (logical-bit) predicates added with both variants reported (producer 28/28, checker 37/37); `SYNTHESIS_WAVE11.md` updated to carry finite/declared scope, conservation/bounded accumulation, partial active-A repair, convergence/standard hitting-set characterizations, graph-theory prior-art limits, W11-C retention limits, W11-E finite witness, W11-F single-token limits, the `Q4≅C4□C4` correction and `g=0` precision, and an audit-integration note referencing `W11_AUDIT_FIXES.md`.
7. **Post-audit reruns/hashes.** W11-A `results.json` `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4` (95/95 checks; 11 tests OK; deterministic); W11-E `results.json` `495f5db8425044c5c4d1a6d4542ca66d31de7ce9ad464b4bdcb974c3c44fbe21` (28/28; 37/37; 5 tests OK); W11-I `results.json` `dcd0ce76b97d8dd3d9695228deb7e081efbc9e42c2da4904aa7f9646655f2549` (27/27; 36/36); W11-D `results.json` `2290879e93a1f3b5e7555b170b66cd3f39d8c69407770be37905d5ab53b76f5b` (unchanged; 11 tests OK); W11-B/C/F/J results hashes unchanged (`3e267c9d…`, `d7944b0a…`, `7c3d935e…`, `a8184595…`); W11-G `run_eval/` manifest unchanged (17 files) and `verification.json` unchanged `4bb0554e…`; W11-H `cf_verify_w11.json` unchanged `cd2db05c…`.

*Final-verification correction (2027-01-02): the W11-G official `run_eval/` manifest has 18 files, not 17; the historical count in items 1–7 above is preserved as written, while the final verification confirmed the 18-file manifest was identical before and after all checks and `run_eval/` was untouched. No artifact changed.*
