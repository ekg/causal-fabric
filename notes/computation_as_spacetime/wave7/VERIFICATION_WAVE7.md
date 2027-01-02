# Wave-7 Independent Verification

*Independent verification pass, 2027-01-02, repository `/home/erikg/causal-fabric`. Baseline `HEAD` is Wave-6 commit `13a8417e924736497043455cfaba8c6a1682f452`. This pass read `DIRECTION.md` and `notes/computation_as_spacetime/wave7/WAVE7_BRIEF.md` in full, ran the documented Wave-7 checks from the repository root with strict timeouts, and wrote only this file. No research/lab source was edited; no commit; no staged files.*

**Evidence labels.** **[C]** command/count/hash observed in this pass; **[D]** documentation/drift observation; **[O]** residual limitation. Counts, tests, hashes and Lean probes below are audit evidence only, not progress on the central question.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Whether the Wave-7 artifacts actually support their stated claims about what sustained generative computation requires of a causal fabric, and whether the layered separation of observable behavior/interventions, causal realization and geometric representation is preserved rather than replaced by supplied geometry/clock/physics. This pass asks a verification question: are the lane outputs, hashes, finite labs, Lean core and scientific record internally consistent and independently repeatable?
2. **Alternatives and assumptions held open.** The Wave-7 lanes use several carriers (realization fibers, ULRF rewriting, CTX/CNS convex data, PES/event structures, chromatic protocol complexes, async distributed systems, coding/hardening graphs, finite causal sets). The verification keeps each lane's declared class/cost/observation/encoding; it does not collapse them into one ontology and does not treat a finite lab as an all-parameter theorem. The W6-J behavior-indexed fiber grammar is tested as a proposed formulation, not assumed successful.
3. **What counts as advance, boundary or failure.** For this verification pass: advance is an independent, reproducible confirmation of the documented lane outputs and exact boundary statements. Boundary is an exact failure/drift that changes trust in an artifact. Failure is a nonzero RC where success was claimed, a hash/determinism contradiction beyond a declared volatile field, a missing deliverable or stale formula reasserted as live, or a claimed check count that does not reproduce.
4. **Avoiding proxy progress.** The lane counts (7/9/16/6/9/8/207+507+12/79+6/21 modules+1871 constants+1116 theorems+861 probes/3/15+7 tests) are reported as audit coverage only. The conceptual question remains whether the underlying claims exclude a class of worlds, characterize a necessary structure or produce a genuine construction; a high check count does not establish that.
5. **Unresolved/redirection.** The verification found one timestamp-only artifact-hash drift in W7-H's regenerated `run_eval/verification.json` and a late-arriving W7-L synthesis during the pass; both are recorded below. No lane's scientific conclusion was re-audited from first principles, and external primary literature/databases were not re-fetched (see §8).

---

## 1. Repository and deliverable hygiene

All commands from `/home/erikg/causal-fabric`.

| Check | Command | Result |
|---|---|---|
| Baseline commit | `git rev-parse HEAD` | `13a8417e924736497043455cfaba8c6a1682f452` (Wave 6) **[C]** |
| Whitespace | `git diff --check`; `git diff --cached --check` | RC 0 and RC 0; no output **[C]** |
| Staged files | `git diff --cached --name-only` | empty; `staged_count=0` **[C]** |
| Tracked modifications | `git status --porcelain=v1` | only `M proofs/lean/CausalFabric/{CORRESPONDENCE.md,Integration.lean,README.md}` **[C]** |
| Untracked additions | `git status --porcelain=v1` | `experiments/computation_as_spacetime/wave7/`, `notes/computation_as_spacetime/wave7/`, `proofs/lean/CausalFabric/Wave7Formal.lean` **[C]** |
| Root `claims.tsv` | `sha256sum claims.tsv` vs `git show HEAD:claims.tsv \| sha256sum` | both `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc`; unchanged vs `HEAD` **[C]** |
| Symlinks in deliverables | `find notes/.../wave7 experiments/.../wave7 proofs/lean/CausalFabric -type l` | empty; `wave7_symlink_count=0` **[C]** |
| Only repo symlink | `find . -path ./.git -prune -o -type l -print` | `./proofs/lean_mathlib/.lake/packages/batteries/docs/README.md` (pre-existing dependency tree, unrelated) **[C]** |

**Exact file accounting.** Tracked diff vs `HEAD`: three tracked Lean-tree files (`CORRESPONDENCE.md`, `Integration.lean`, `README.md`), `141 insertions(+), 30 deletions(-)`. Untracked deliverables: 10 lab directories under `experiments/computation_as_spacetime/wave7/` (70 non-cache files), 11 lane notes (`W7-A`–`W7-K`) plus `WAVE7_BRIEF.md`, `ORCHESTRATION_LOG.md`, `SYNTHESIS_WAVE7.md` (late addition, §7) and this file under `notes/computation_as_spacetime/wave7/`, and new `proofs/lean/CausalFabric/Wave7Formal.lean`. No other tracked path changed.

**Build caches.** Untracked `__pycache__` directories (A–H, J, K labs; 16 cache directories in total) and `W7_H.../.pytest_cache/` are generated by test runs. They are not deliverables, contain no symlinks, and should be excluded from any commit.

**Path accounting.** A script extracted all `experiments/computation_as_spacetime/wave7/...` paths mentioned in the lane notes: 55 distinct mentioned paths, 0 missing. All 10 lab directories map to a lane note; all 70 non-cache lab files are referenced by the lane notes/READMEs/SYNTHESIS except five W7-H `run_eval` artifacts (`observer_self_report.json` ×3, `salt_reveal.json`, `truth_private.json`) that are covered by the W7-H protocol-log/README manifest.

---

## 2. Lane-by-lane checks

All commands were run with explicit `timeout`. Producer rewrites were checked pre/post by SHA-256; every producer listed here reproduced its prior `results.json` byte-identically unless noted.

| Lane | Documented command(s) run | RC | Observed result / counts | `results.json` SHA-256 (pre = post) |
|---|---|---:|---|---|
| **W7-A** | `cd experiments/.../W7_A_ulrf_generativity && timeout 120 python3 w7a_ulrf.py`; `timeout 120 python3 -m unittest discover -s tests -v` | 0; 0 | `ALL_CHECKS_PASS True`; `RESULTS_SHA256 8b5c926f…`; **7 tests, OK** | `8b5c926fd5ac4e12dc4b30ad3d966f33e0b45e18ab5deb276716e01c3f66e96e` **[C]** |
| **W7-B** | `timeout 300 python3 experiments/.../W7_B_realization_fibers/w7b_realization_fibers.py`; `timeout 180 python3 -m unittest .../test_w7b_realization_fibers.py -v` | 0; 0 | `checks: 67/67`; `repair f=1 transitions: 40476`; **9 tests, OK** | `f7a922a74907e06b235400ebf1105160f12de5275cc14ef47b2a3921ef54a0c7` **[C]** |
| **W7-C** | `timeout 240 python3 .../W7_C_realization_galois/experiment.py`; `timeout 180 python3 .../check.py`; `timeout 180 python3 -m unittest .../tests/test_w7_c.py -v` | 0; 0; 0 | parity `sections=0 forbidden=6 ell_PAR 2/3 gap 1`; Mermin `sections=0 forbidden=24 max=4 face=6 gap=2`; OCB `p_succ=(2+√2)/4`, pinch `(4+√2)/8`, `reductions_equal=True`; `check.py` prints `CHECK OK`; **16 tests, OK** | `ddb5b32e6b42b39daaf6172dfa7a153b30a18f576ebff67115397b42499b0e8f` **[C]** |
| **W7-D** | `timeout 180 python3 .../W7_D_operational_premium/experiment.py`; `timeout 180 python3 .../independent_check.py`; `timeout 240 python3 -m pytest -q .../tests/` | 0; 0; 0 | `all_checks_ok: true`, 14,440 bytes; independent `{"checks": 119, "failures": [], "ok": true}`; **6 pytest passed in 0.27s** | `b0341e7b986326c309ff4c5c112ecbd5b30588fc7976050dda2ded9c2f74c5cf` **[C]** |
| **W7-E** | `cd .../W7_E_minimum_base && timeout 180 env PYTHONHASHSEED=1 python3 minimum_base_w7.py`; same with `PYTHONHASHSEED=2`; `timeout 90 python3 check_results.py`; `timeout 180 python3 -m unittest -v test_minimum_base_w7.py` | 0; 0; 0; 0 | both seeds wrote identical bytes (`cmp` RC 0); `check_results.py`: `ALL W7-E CHECKS PASSED` (sep/split/prime16/hex_failed all OK); **9 tests, OK** | `782f06fc466c6be680cab3e090981595c14c10b2368037123af332d2f62c55e0` **[C]** |
| **W7-F** | `cd .../W7_F_organized_generativity && timeout 180 python3 w7f_lab.py`; `timeout 180 python3 -m unittest discover -s tests -v` | 0; 0 | `all_checks_pass: True`; **8 tests, OK** | `151569318e460ede22467994132caaba3abc9bde342a7a77a1a9d8bd45ec5edd` **[C]** |
| **W7-G** | `timeout 600 python3 .../W7_G_coding_hardening/w7g_coding_hardening.py`; `timeout 300 python3 .../independent_check.py`; `timeout 300 python3 -m unittest .../tests/... -v` | 0; 0; 0 | producer `checks: 207/207 passed; all_passed=True`; independent `{"checks": 507, "failures": [], "ok": true}`; **12 tests, OK** | `0d811b28c1ea41e48b610eacbfc2b525d6fe4d7c95bef79aa183b1f0a6f6fee2` **[C]** |
| **W7-H** | copy `run_eval` to `/tmp/w7verify/w7h_run_eval_copy`; `timeout 300 python3 -I .../independent_verify.py /tmp/w7verify/w7h_run_eval_copy`; `cd .../W7_H_blinded_round2 && timeout 240 python3 -m pytest -q` | 0; 0 | verifier on copy: `{"failures": [], "metric_mismatches": [], "n_checks": 79, "ok": true}`; official verifier record still `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`; **6 pytest passed in 55.39s**; see §3 for hashes/drift | no `results.json`; official `run_eval/verification.json` hash drift in §3 **[C]** |
| **W7-I** | `timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w7_final.json` | 0 (2m5.6s) | **PASS**: 21/21 modules compile; 1871 constants audited; 1116 theorem constants; 861/861 axiom probes; 0 violations; static scan 21 files, no forbidden/advisory hits; integration pass; full JSON SHA-256 `fb73500588b09893e0a93b771c6bca6ef98c1ab2a329ff48be7cfb98a4d6c9cc` | no lab `results.json` (Lean gate) **[C]** |
| **W7-J** | `timeout 180 python3 .../W7_J_fresh_alternative/protocol_complex_lab.py`; `timeout 120 python3 -m unittest discover -s .../tests -v` | 0; 0 | all lab checks `PASS`, final `ALL CHECKS PASSED` (22 PASS lines); `Ch(T)` f-vector `(12,24,13)`; consensus `0/16`, quasi-consensus `3/16`; O_T f-vector `(9,27,21)`, Betti `(1,1,3)`, `0/1728`; proper 1-face fibers `4/4` each; Task A `0/4`, B `1/4`; **3 tests, OK** | no `results.json` **[C]** |
| **W7-K** | `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 180 python3 .../W7_K_cross_disciplinary/w7k_lab.py`; same with `PYTHONHASHSEED=2`; `PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest discover -s .../tests -p 'test_*.py' -v` | 0; 0; 0 | `all_checks_pass: True`, `failed_checks: []`, 15/15 individual checks true; both seeds byte-identical (`cmp` RC 0); no `random`/`time`/`datetime` imports; **7 tests, OK** | `a48d1cdf5b28bedc2fc92c6ab6b1049bd05d1072848d4752f2248842d0596070` **[C]** |

**Recorded-vs-observed hash agreement.** All lane notes that record a `results.json` hash match the observed hashes above: W7-A `8b5c926f…`, W7-B `f7a922a7…`, W7-C `ddb5b32e…`, W7-D `b0341e7b…`, W7-F `15156931…`, W7-G `0d811b28…`, W7-K `a48d1cdf…`. W7-E's note records no hash; SYNTHESIS records `782f06fc…`, matching this pass. W7-J's Part-I snapshot `/tmp/W7-J_part1_snapshot.md` exists and hashes `8530c581c5b634a7ea2c3157a22b2582f246d273876e519e082e2f6dd3f58e9a`, matching the note.

**W7-D bounded diagnostic (not rerun).** `r4_bounded_summary.json` (`a5070dfa…`) records a 6,750-spec, filter-level `R=4,A=1` scan, explicitly marked bounded/not a theorem; `bounded_r4_scan.py` (`c0acb8ce…`) is stored for provenance. It was not rerun in this pass (declared bounded/volatile; no theorem depends on it).

---

## 3. W7-H deep audit: blinded protocol, isolation, honest misses and drift

**Frozen files.** `PREREGISTRATION.md` hashes `acd07fbbc6f7b759690928922a10992e0cb734dac62a66992da01d7df8b8c268`; `frozen_calibration.json` hashes `f6bfdd24cb758a7c373eab8b1007c6fdc85f05fd38046e9a40e12e264f8dfc8c`. Both match README, note, protocol log and commitment records. **[C]**

**Official artifact hashes verified against README/protocol log.** `public/public_fabrics.json` `f82db5aa…`; `private/truth_private.json` `edd06076…`; `predictions.json` `cf716a2f…`; `evaluation/evaluation.json` `847e3c01…`; `protocol_log.json` `ce7d3088…`; `blinding_audit.json` `951e1d0a…`; commitment payload files `3787e6ef…` and `8fcc2bb0…`; `salt_reveal.json` `9e0d1b47…`. All 11 entries of `protocol_log.file_hashes` match their files. **[C]**

**Salt/order/isolation audit (independent read of protocol log and protocol artifacts).** All assertions below returned true: six processes with distinct PIDs (`857038, 857441, 857453, 857465, 857480, 857484`), all exit 0 and not timed out; generator end `05:05:56.820341Z` < truth commitment `05:05:56.821261Z` < observer start `05:05:56.837336Z`; all observer/audit ends (`05:05:59.469834Z`) < salt reveal `05:05:59.482235Z` < pre-reveal commitment `05:05:59.483519Z` < evaluator start `05:05:59.484872Z`; evaluator end < blinding audit start. Salt `b73a8c2018b295a5ab3617ab059b70e9` hashes to the committed salt digest `11b08307…` and does not appear in the public bundle or in the observer/audit-observer argv, env keys or sandbox cwd; the three observers used `python3 -I observer.py public_fabrics.json predictions.json` with only `PATH` and `PYTHONDONTWRITEBYTECODE`. `private/` mode was `0o0` through all observers and restored `0o775`; sandbox root was outside `run_eval` and removed; sandbox files before observation were exactly `{frozen_calibration.json, observer.py, public_fabrics.json}`; both orchestrator and observer restricted-path probes returned `PermissionError`; observer imports were exactly `{json, math, os, sys}` with a clean forbidden-string scan. With the revealed salt, 96/96 public ids and 96/96 truth records reconstruct; without it, legacy public-id matches 0/96, legacy-order exact-spec matches 1/96, canonical-order 0/96. Isolation is explicitly local cooperative code hygiene only, not OS confinement; timestamps are local. **[C]**

**Honest misses (preserved, not a verification failure).** `run_eval/evaluation/evaluation.json` has `prereg_all_checked_pass=false`. Exactly three band-accuracy checks are false as documented: `H1_myrheim_meyer_geometry.geometric_2class_accuracy_ge_0.95` (observed 43/48 = 0.895833…), `H2_naive_metric.metric_geometric_accuracy_ge_0.85` (observed 38/48 = 0.791666…), and `H4_mm_band_rejection_fails.mm_geometric_accuracy_ge_0.95` (observed 43/48). Every other primary hypothesis check and all four diagnostic checks are true. Observed `O_MM` geometric accuracy 43/48, `O_MM` null false-geometry rate 45/48 = 0.9375, `O_metric` geometric accuracy 38/48, `O_metric` null false-geometry 39/48 = 0.8125, `O_struct` accuracy/balanced accuracy 0.75/0.75, metadata baseline 0.50, 96 examples / 48 source–null pairs, exact degree matching 48/48, non-isomorphism certificates 48/48. These match the W7-H README and note. **[C]**

**Reporting nit (already recorded by lane; confirmed).** `evaluation.json` stores the pre-registration *path* string in its `preregistration_sha256` field and the calibration path in `calibration_sha256`; the actual pre-registration hash is verified in `protocol_log.json`, `truth_commitment.json`, `prereveal_commitment.json` and the blinding audit. No threshold/result changed. **[D]**

**Drift found in official `run_eval/verification.json` (timestamp-only).** At the start of this pass the official file hashed `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c`, matching the W7-H README, W7-H note and SYNTHESIS. Its `verified_utc` was `2027-01-02T05:06:35.752782Z` and its content was `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`. At `2027-01-02T05:11:10Z` (during this verification window, before my copy-based verifier invocation at 05:12:47) the official file was rewritten with `verified_utc=2027-01-02T05:11:10.210864Z`; its current SHA-256 is `657c0242868f3f354c0662a83a7814797f6a8373574e43821c43ab81a708d7f7`. Re-serializing the current JSON with the old `verified_utc` reproduces `5727d180…` exactly, proving the only difference is the timestamp field. The current file still has `ok=true`, 79/79 checks, `failures=[]`, `metric_mismatches=[]`. No other `run_eval` file changed (all other mtimes remain 05:05:56–05:05:59). A fresh verifier run on a `/tmp` copy of `run_eval` independently returned `{"ok": true, "n_checks": 79, "failures": [], "metric_mismatches": []}` at 05:12:47. The official experiment itself was not re-executed (it uses a fresh random salt and volatile timestamps); the verifier was run on a copy to avoid further mutating official artifacts. **[C]/[D]**

---

## 4. W7-I Lean gate

Fresh full verifier run from repository root:

```
timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_w7_final.json
```

RC 0; wall time 2m5.6s; summary `# summary: PASS`. JSON SHA-256 `fb73500588b09893e0a93b771c6bca6ef98c1ab2a329ff48be7cfb98a4d6c9cc`. Counts **[C]**:

- `passed=true`, `failures=[]`, schema `causal-fabric-lean-verification-v1`.
- 21/21 modules compile (including `CausalFabric.Wave7Formal` and `CausalFabric.Integration`); topology pass; integration return code 0, status pass, 20 imports.
- Static scan: 21 files scanned, `forbidden_hits=[]`, `advisory_hits=[]`.
- Axiom audit: `checked_constants=1871`, `row_count=1871`, `theorems=1116`, `violation_count=0`, status pass; allowed axioms `["propext","Classical.choice","Quot.sound"]`.
- Public-theorem probes: `requested=861`, `observed=861`, `missing=[]`, `violations=[]`, status pass.

These match the expected 21 modules / 1871 constants / 1116 theorems / 861 probes / 0 violations. The lane README/CORRESPONDENCE snapshot records the same counts with lane-run timestamp `2027-01-02T04:46:20Z`; this fresh run has `generated_utc=2027-01-02T05:14:28Z` (timestamp only; counts identical). The tracked diffs in `Integration.lean` add the `Wave7Formal` import and explicit `#print axioms` anchors; `README.md`/`CORRESPONDENCE.md` update the module count/table/snapshot. `Wave7Formal.lean` is a new file. No `sorry`/`admit`/`native_decide`/`unsafe`/custom axiom was found by the verifier's static scan or kernel audit. **[C]**

---

## 5. Stale-formula and orientation checks

**Stale formulas from Wave-6 corrections.** Lexical greps over all Wave-7 notes, lab Python/JSON and README files found no live reassertion of the known superseded formulas:

| Known stale item | Grep result in W7 artifacts |
|---|---|
| T11 old total bound `2⌈√R⌉` / `2R − 2⌈√R⌉` / `2R - 2*ceil` | 0 hits. W7-D uses corrected `⌈2√R⌉`, `Δ_total≤2R−⌈2√R⌉` and explicitly labels `3/14`/`3/7` as W6-A achieved ratios/lower bounds, not proved optimal. |
| T11 Lemma 1 `σ`-equality | No `σ_a(X_s)` equality asserted; W7-D explicitly says containment closure only and that the old equality is false and unused. |
| T11 Theorem A trivial-step zero-premium class for all `R` | W7-D explicitly records infeasibility for `R>1` and replaces it with constant-map class. |
| T13-C/R14 `t+3` repeated hardening or BCH-only `Θ(f log(n/f))` | `t+3`: 0 hits. `BCH` appears only as prior art/superseded context (W7-B notes W6-C supersedes odd-`f` BCH); W7-G uses GV and exact Hamming/NR/QR constructions. |
| Singleton bound "false at `b=1`" | 0 hits; W7-G/W7-B use the corrected Singleton-vs-tightness distinction. |
| Erasure witness `{00,11}` / `{01,10}` | 0 hits. |
| Old W6-G S1(iii) `8/9` wording / one-sided AUC | 0 hits; W7-H uses a new pre-registration with two-sided checks and records its own honest misses. |
| Old W6-A stale lab metadata `2R - 2*ceil(sqrt R)` | 0 hits in W7 artifacts. |

Lexical greps are a hygiene check, not a semantic proof; they cover the known W6 errata named in `W6_CORRECTIONS_T11_T13.md` and `W6_CONSISTENCY_CORRECTIONS.md`. **[C]**

**Orientation records.** Every Wave-7 lane note contains an orientation record citing `DIRECTION.md` (`W7-A`–`W7-K`; `grep -ci orientation` ≥1 for all; W7-A/B/C/D/E/F/G/H/I/J/K each have a `## 0` or `## Stage orientation` section). `WAVE7_BRIEF.md` itself carries the stage orientation record required by `AGENTS.md`; `SYNTHESIS_WAVE7.md` (W7-L, late arrival) has a `## 0. Orientation record` citing `DIRECTION.md`. **[C]**

---

## 6. Summary of pass/fail

**PASS** for all requested W7-A–W7-K checks, with one non-semantic documentation drift:

- 11/11 lanes plus the Lean gate reproduced their documented RCs and counts.
- 8/8 producer `results.json` hashes reproduced byte-identically; W7-E and W7-K two-seed runs were byte-identical.
- 83 lane tests passed in total (W7-A 7, W7-B 9, W7-C 16, W7-D 6, W7-E 9, W7-F 8, W7-G 12, W7-H 6, W7-J 3, W7-K 7 = 83; W7-I is a compile/axiom gate, not a unit-test count). No test failed.
- Root `claims.tsv` unchanged; no staged files; no symlinks in deliverables; `git diff --check` clean.
- W7-I fresh Lean gate: 21 modules, 1871 constants, 1116 theorems, 861 probes, 0 violations.
- W7-H official content remains `ok=true`, 79 checks, no failures/mismatches, with honest misses intact; only `verification.json`'s `verified_utc` caused its SHA-256 to change from `5727d180…` to `657c0242…`.

**Non-fatal drift / lapses to record for the parent:**

1. W7-H `run_eval/verification.json` timestamp-only rewrite (§3): README, W7-H note and `SYNTHESIS_WAVE7.md` still cite `5727d180…`; current hash is `657c0242…`, with old-hash reconstruction proving only `verified_utc` changed. If the parent wants a stable committed hash, either restore the old `verified_utc` (not done here) or update the docs to note the regenerated timestamp.
2. `SYNTHESIS_WAVE7.md` appeared during this pass (mtime 05:13:38, SHA-256 `632e1ce187c47a4dfc0f00aad4be0f5d3bd8e2e91dd5a61101bebad27aa43aef`); it is W7-L, outside the requested A–K lane checks, and its W7-H row cites the pre-rewrite `5727d180…` hash. It was spot-checked for orientation and stale formulas but not fully re-audited here.
3. Untracked `__pycache__`/`.pytest_cache` artifacts are present in lab dirs; exclude them from any commit.
4. `evaluation.json`'s `preregistration_sha256` field is a path string (lane-reported reporting typo); the actual hash is verified in protocol/commitment records.

---

## 7. Residual limitations

- This pass verified artifacts, hashes, counts, reproducibility and hygiene; it did not re-prove the lane theorems or re-run the W7-H official experiment (fresh salt/timestamps are volatile; the independent verifier was run on a copy).
- External primary literature and the Brouwer/codetables database rows used by W7-E/W7-G were not re-fetched; those lanes label them `[P]`/`[R]` and in several places inherit locators from prior waves. W7-G explicitly labels database-derived rows `[R]`, not reproved.
- Finite-lab results remain finite checks; they do not establish infinite/asymptotic claims. W7-E's `n=4` search is explicitly incomplete (65,536 candidates before filtering); W7-D's `R=4,A=1` scan is filter-level and bounded, not rerun.
- W7-H isolation is local cooperative code hygiene only (not OS/namespace/MAC confinement); timestamps are local wall-clock/filesystem only.
- W7-I Lean coverage is formal coverage of the finite core; README/CORRESPONDENCE explicitly delimit unformalized PES/`CofAcc⇔CofScheme`/organized-generativity/geometry claims. No lab JSON is mechanically connected to Lean.
- The verifier did not run the optional targeted `LEAN_PATH=... lake env lean` command separately; the authoritative full verifier compiled all 21 modules and ran the axiom/probe audit.
- All test cache directories generated by this pass are untracked; no commit was made and no files were staged.

---

## 8. Files written and final repository state

- **Written by this pass:** `notes/computation_as_spacetime/wave7/VERIFICATION_WAVE7.md` (only file).
- **Final state:** `HEAD` `13a8417e924736497043455cfaba8c6a1682f452`; `git diff --check` RC 0; `git diff --cached --check` RC 0; `git diff --cached --name-only` empty; `git status --porcelain` shows only the three W7-I tracked doc/Integration modifications plus the untracked Wave-7 directories and `Wave7Formal.lean` (this new note lives inside the untracked notes directory).
- **Final deliverable hashes:** A `8b5c926f…`, B `f7a922a7…`, C `ddb5b32e…`, D `b0341e7b…`, E `782f06fc…`, F `15156931…`, G `0d811b28…`, K `a48d1cdf…`; W7-H official verification `657c0242…` (post-timestamp rewrite; pre-run `5727d180…`).

*End of verification record.*

---

## 9. Post-audit addendum (2027-01-02): reconciliation with `W7_AUDIT_FIXES.md`

*Appended after the Wave-7 adversarial-review correction pass and the Draft 0.7 integration pass. Sections 0–8 above are the historical pre-correction verification record and are not rewritten; the observations below supersede them only for the stated items.*

- **Scope.** The independent verification in §§0–8 passed on the pre-correction Wave-7 artifacts. The subsequent adversarial review (`ADVERSARIAL_REVIEW_WAVE7.md`) identified eight findings F1–F8; the correction pass (`W7_AUDIT_FIXES.md`) repaired them. This addendum records the current post-correction state without altering the historical pre-audit counts, hashes or command outcomes in §§1–6.
- **W7-D (changed `results.json`).** Pre-correction values in §2/§6: `results.json` SHA-256 `b0341e7b986326c309ff4c5c112ecbd5b30588fc7976050dda2ded9c2f74c5cf`, independent checker 119 checks, 6 pytest passed. Post-correction: general tensor submultiplicativity is retracted (explicit `S` counterexample with `S⊗S` empty realization fiber); only the conditional exactly-synchronized Proposition 3/Corollary 3.1 and the directly strict-verified R34 tensor-square witnesses remain. Current `results.json` SHA-256 `422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a` (16,589 bytes); `independent_check.py` 126 checks/0 failures; 7 pytest passed. The pre-correction hash remains only in this historical record and in the review/correction notes.
- **W7-A, W7-B, W7-C, W7-G, W7-J (note/README/docstring-only corrections).** F2–F5, F7 and F8 changed proof/scope/definition/heading wording only; their `results.json` hashes are unchanged: W7-A `8b5c926f…`, W7-B `f7a922a7…`, W7-C `ddb5b32e…`, W7-G `0d811b28…`; W7-J has no `results.json`. W7-E/W7-F/W7-K were untouched.
- **W7-H official artifacts and timestamp-only drift.** `run_eval/**` was not edited or rerun by the correction pass; all 11 `protocol_log.file_hashes` entries match. The current tree `run_eval/verification.json` hashes `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c` (`verified_utc=2027-01-02T05:06:35.752782Z`), matching §3's start-of-pass state; the adversarial/verification pass observed the timestamp-only rewrite `657c0242868f3f354c0662a83a7814797f6a8373574e43821c43ab81a708d7f7` (`verified_utc=2027-01-02T05:11:10.210864Z`). Both have `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`; only `verified_utc` differs. The honest misses (`O_MM` 43/48, `O_metric` 38/48; `prereg_all_checked_pass=false`) and the commitment-naming clarification (`truth_commitment.json` true pre-observer commitment; `prereveal_commitment.json` post-salt-reveal/pre-evaluator prediction commitment, not a leak) are preserved as recorded by F6; the verifier's reuse of `generator.py` limits its independence to recomputation/observer/protocol auditing.
- **W7-I Lean snapshot.** The fresh gate recorded in §4 (21/21 modules, 1871 audited constants, 1116 theorem constants, 861/861 probes, 0 violations) reproduced the lane counts; only `generated_utc` differed (`05:14:28Z` versus the lane snapshot `04:46:20Z`). No Lean file changed after the lane run.
- **Repository state and pending items.** `git diff --check` clean; `git diff --cached --name-only` empty; baseline `HEAD` `13a8417e924736497043455cfaba8c6a1682f452`. Final post-synthesis verification of Draft 0.7/`STATUS_WAVE7.md` and the Wave-7 commit remain pending at the time of this addendum.
