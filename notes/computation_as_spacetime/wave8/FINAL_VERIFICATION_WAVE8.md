# Wave-8 Final Post-Synthesis Verification

*Final post-synthesis verification of Wave 8 and manuscript Draft 0.8, `/home/erikg/causal-fabric`, 2027-01-02 (UTC 07:23–07:3x). Verifier: `research-worker` subagent. Baseline `HEAD` is Wave-7 commit `9f61040db97a1ced5c2528a7041112f81a6678cd` (`main`). This pass follows `WAVE8_BRIEF.md`, `W8_AUDIT_FIXES.md`, `SYNTHESIS_WAVE8.md`, `STATUS_WAVE8.md`, `ADVERSARIAL_REVIEW_WAVE8.md`, `VERIFICATION_WAVE8.md` (including the dated post-audit addendum), `W8-H` `VERIFIER_HASH_DEVIATION.md`, and manuscript §17. No research/lab source, manuscript, Lean source, prior wave, or official W8-H `run_eval/` file was modified; no commit; no staged files. Only this file was created; the final status marker in `ORCHESTRATION_LOG.md` was updated.*

**Evidence labels.** **[H]** file read/checked in this pass; **[E]** exact finite command rerun in this pass (RC/count/hash recorded); **[I]** inherited documented value confirmed by actual file hash; **[V]** verifier report parsed in this pass; **[B]** boundary/non-completion status; **[O]** open; **[R]** residual risk/limitation. No new external literature search or primary-source fetch was performed in this pass (none was required for artifact/hash/hygiene/consistency verification; external scope statements remain as recorded in `W8_AUDIT_FIXES.md` §2 and lane notes).

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints — and which structures are necessary versus supplied, recoverable, intrinsic, emergent, or representation-relative? This final verification does not reopen the mathematical programme; it checks whether the Wave-8 artifacts and Draft 0.8 that claim to address that question are reproducible, correctly hashed, honestly scoped, mutually consistent, and free of live stale or overbroad formulations before commit.
2. **Alternatives and assumptions held open.** All Wave-8 carriers remain declared specializations (block-repair data, BDPT ULRFs, anonymous regular graph/poset fabrics, semiring realization data, PES/ACF bases, functional-chart specs, coding/hardening models, synthetic typed fabrics, finite dynamical carriers, catalytic production fabrics). This pass installs no global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame, or quantum-gravity/curvature/agency/selection claim.
3. **What counts as advance, boundary, or failure for this pass.** *Advance:* independent confirmation that every documented Wave-8 check, count, hash, and Lean gate reproduces and that Draft 0.8/status/audit records are internally consistent with all E1–E5/G1–G7 corrections applied. *Boundary:* the preserved pre-fix audit records and the explicitly disclosed post-hoc W8-H verifier deviation. *Failure:* a non-reproducible count/hash, a changed producer output, a staged/symlinked/unauthorized edit, a changed root `claims.tsv`, a live stale correction target, a missing E1–E5/G1–G7 fix, or a Lean axiom/proof-hole violation.
4. **Avoiding proxy progress.** The many checks, tests, hashes, constants, probes, modules, and agent runs recorded below are audit evidence only. They attest reproducibility and scope preservation, not progress on sustained organization. The substantive check is whether the artifacts faithfully carry the stated hypotheses, corrections, limits and non-completion status; no count here is treated as conceptual progress.
5. **Unresolved and redirection.** No Wave-8 open item is closed by this pass. The organized/interactional generativity question remains redirected to semantic joint construction from ≥2 incomparable prior resources on a non-monotone production/construction carrier (W8-L §7 / Draft §17.13); the ULRF positive table, intrinsic geometry forcing, common CTX/CNS obstruction theory and ALT-E, general minimum-base classification, exact premium/coding regimes, blinded broader classes, dynamical coupling `A2`, and non-monotone CPF remain `[O]`. The overall programme is **not completed**. Commit of the verified Wave-8 tree remains pending outside this worker's scope.

---

## 1. Environment

| Item | Value |
|---|---|
| Working directory | `/home/erikg/causal-fabric` |
| Kernel / platform | `Linux 6.8.0-139-generic x86_64` |
| Python | `Python 3.12.3` |
| Git | `git version 2.43.0` |
| Lean | `Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)` |
| Lake | `Lake version 5.0.0-src+6be762c (Lean version 4.37.1)` |
| Baseline `HEAD` | `9f61040db97a1ced5c2528a7041112f81a6678cd` (`main`; Wave-7 commit) |
| Verification window (UTC) | 2027-01-02T07:23:32Z start manifest; Lean report `generated_utc` `2027-01-02T07:23:48Z`; final hygiene check after note write |

All commands were run from the repository root unless a `cd` is shown. Every rerun used an explicit `timeout`; the Lean full verifier used `timeout 1800`.

---

## 2. Repository hygiene and preservation checks

Exact commands and results (`[E]`/`[H]`):

| Check | Command | RC / result |
|---|---|---|
| Whitespace / conflict check | `git diff --check` | RC 0, no output |
| Cached whitespace check | `git diff --cached --check` | RC 0, no output |
| Staged files | `git diff --cached --name-only \| wc -l` | `0` (no staged files) |
| Working-tree status | `git status --porcelain=v1` | exactly 7 entries: ` M manuscript_causal_fabric.md`; ` M proofs/lean/CausalFabric/CORRESPONDENCE.md`; ` M proofs/lean/CausalFabric/Integration.lean`; ` M proofs/lean/CausalFabric/README.md`; `?? experiments/computation_as_spacetime/wave8/`; `?? notes/computation_as_spacetime/wave8/`; `?? proofs/lean/CausalFabric/Wave8Formal.lean` |
| Tracked diff summary | `git diff --numstat` | `manuscript_causal_fabric.md` 135/1; `CORRESPONDENCE.md` 107/7; `Integration.lean` 24/2; `README.md` 53/17 — only the authorized Wave-8 files |
| Untracked file count | `git ls-files --others --exclude-standard \| wc -l` | `91` (18 notes + 72 experiment files + `Wave8Formal.lean`) |
| Root `claims.tsv` vs `HEAD` | `sha256sum claims.tsv`; `git show 9f61040d:claims.tsv \| sha256sum`; `git diff --stat 9f61040d -- claims.tsv` | both `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc`; diff empty |
| Symlinks in deliverables | `find notes/computation_as_spacetime/wave8 experiments/computation_as_spacetime/wave8 proofs/lean/CausalFabric -type l -print`; `git ls-files --others --exclude-standard -s \| awk '$1==120000{print}'` | 0 symlinks (`symlink_count=0`) |
| Pre/post full Wave-8 manifest (91 non-pyc files) | `find notes/computation_as_spacetime/wave8 experiments/computation_as_spacetime/wave8 -type f ! -path '*/__pycache__/*' ! -name '*.pyc' -print0 \| sort -z \| xargs -0 sha256sum` + `sha256sum proofs/lean/CausalFabric/Wave8Formal.lean`; `diff -u /tmp/w8_final/wave8_pre.sha256 /tmp/w8_final/wave8_post.sha256` | 91 files; `diff` RC 0 with **no output** — every producer rewrite was byte-identical; manifest path list equals the 91 untracked paths (`diff` RC 0) |
| Tracked hashes post-run | `sha256sum proofs/lean/CausalFabric/{Wave8Formal.lean,Integration.lean,README.md,CORRESPONDENCE.md} manuscript_causal_fabric.md claims.tsv` | `Wave8Formal.lean` `269efd9150fccb84965c23a0227f314aa8354da90eb22a4d0ef265b146dce7dd`; `Integration.lean` `409ed2d63327f1b98aba88412c027a6bef1cafd67f2223b9ad6ea630c3d9a738`; `README.md` `8b4fec0730418acdf9f4e1b1d2ba1a7adc2f5bc30c34f09bb6801430515c5b4f`; `CORRESPONDENCE.md` `60a3f6648e8c43e3dd555e95bb84098a803f84b741be66b43f21c131c0385bbb`; `manuscript_causal_fabric.md` `2cbdb832217ebac718d3c7b5a6afc1b77412262ee5a1ce213c450cd109af4b6b`; `claims.tsv` `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc` |

**Expected additions/modifications confirmed.** Untracked Wave-8 additions are `notes/computation_as_spacetime/wave8/` (18 files), `experiments/computation_as_spacetime/wave8/` (72 files), and `proofs/lean/CausalFabric/Wave8Formal.lean`; tracked modifications are the W8-I-authorized Lean docs/integration (`Integration.lean`, `README.md`, `CORRESPONDENCE.md`) plus the manuscript Draft 0.8. No other tracked file differs from `HEAD` `9f61040d`; root `claims.tsv` is unchanged.

---

## 3. Lane-by-lane executable checks (exact commands, RC, counts, hashes)

Every producer was run once (W8-E twice with different `PYTHONHASHSEED`) with a bounded timeout; all pre-run `results.json` hashes were recorded and compared after. The full 91-file pre/post manifest diff (above) proves every producer rewrite was byte-identical.

### W8-A — constructional dependence `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence
timeout 120 python3 w8a_lab.py results.json
timeout 120 python3 -m unittest discover -s tests -v
```

- Producer: RC 0; output `checks: 56/56`, `wrote results.json`.
- `results.json` SHA-256 pre and post: `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740` (matches STATUS/Draft 0.8; pre-fix `019a7b5a…` not present as current).
- Tests: RC 0; `Ran 8 tests in 0.051s`, `OK`.

### W8-B — ULRF boundary and serialized `E1` table `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_B_ulrf
timeout 120 python3 w8b_ulrf.py
timeout 120 python3 -m unittest discover -s tests -v
```

- Producer: RC 0; `ALL_CHECKS_PASS: True`; `TABLE_SHA256: 7137b79d…cf1c7`; `RESULTS_SHA256: 00d7da68…3c95`; records by depth `{0:1, 1:2, 2:3, 3:4, 4:5, 5:6, 6:7}`; `dead_ends: 12 distinct bad records: 12`.
- Hashes pre and post (unchanged): `tables/E1_ulrf.json` `7137b79ddb467e5bc5209c042d1c54aa7b996a79ebc4c24b150d416f1f4cf1c7`; `results.json` `00d7da68ee60b6afe9f6c6e96a5250ba9baac4f534df7f54f51d907681ca3c95`.
- Tests: RC 0; `Ran 7 tests in 0.005s`, `OK`.

### W8-C — task-language geometry classification `[E]`

```bash
cd /home/erikg/causal-fabric
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave8/W8_C_task_geometry/tests/test_w8c_task_geometry.py -v
```

- Producer: RC 0; `checks: 130/130`; printed and actual `results.json` SHA-256 `0c24f97e5bf249fa70f88dc9f59582dc7bb79010acc87c9b288839c7edc0af1d` (pre and post identical).
- Tests: RC 0; `Ran 11 tests in 0.978s`, `OK`.

### W8-D — semiring-uniform CTX/CNS realization geometry `[E]`

```bash
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/experiment.py
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/tests/test_w8_d.py -v
```

- Experiment: RC 0; printed parity/Mermin/CHSH/OCB/pinch/toy lines (`CHSH support identical: True`, `reductions equal: True`, `toy identity checks: True`).
- `check.py`: RC 0; `CHECK OK`.
- `results.json` SHA-256 pre and post: `984c2ad0fca097626357679b9ea4198e62822dc27796d2babd33da86de1b1bcd`.
- Tests: RC 0; `Ran 13 tests in 0.001s`, `OK`.

### W8-E — minimum bases and properness `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_E_minimum_base
cp results.json /tmp/w8_final/w8e_pre.json
PYTHONHASHSEED=1 timeout 180 python3 minimum_base_w8.py
cp results.json /tmp/w8_final/w8e_seed1.json
PYTHONHASHSEED=2 timeout 180 python3 minimum_base_w8.py
cmp /tmp/w8_final/w8e_seed1.json results.json
cmp /tmp/w8_final/w8e_pre.json results.json
timeout 120 python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w8.py
sha256sum results.json
```

- Two-seed producer runs: both RC 0; `cmp` seed1-vs-current RC 0 and pre-vs-current RC 0 (byte-identical).
- `results.json` SHA-256: `fc8a26707484c88dceb88133f3542b32ae9c1485c88ebe4e02ee3c75da5942c9`.
- `check_results.py`: RC 0; `ALL W8-E CHECKS PASSED` (including `ok: bounded n=3 prefix-antichain check 403/0`).
- Tests: RC 0; `Ran 11 tests in 0.259s`, `OK`.

### W8-F — operational factorization premium `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_F_operational_premium
timeout 120 python3 experiment.py
timeout 120 python3 independent_check.py
timeout 120 python3 -m pytest -q tests/ -p no:cacheprovider
sha256sum results.json
```

- Experiment: RC 0; `{"all_checks_ok": true, "sha256": "19cb10e6ef9f659914e004074f0738e06bba185e7023c374b255d934a916fd81", "bytes": 8948}`.
- Written `results.json` SHA-256: `8786e417b3b8a101e7b465eb79ac8fc04fc8d47dff246e0b358aab22bb473332` (pre and post identical); canonical content hash `19cb10e6…fd81`, 8,948 bytes.
- Independent checker: RC 0; `{"ok": true, "checks": 57, "failures": []}`.
- Pytest: RC 0; `5 passed in 0.10s`.

### W8-G — exact coding and repeated-fault hardening `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_G_coding_hardening
timeout 180 python3 w8g_coding_hardening.py
timeout 180 python3 independent_check.py
timeout 180 python3 -m unittest tests/test_w8g_coding_hardening.py -v
sha256sum results.json
```

- Producer: RC 0; `{"all_passed": true, "producer_checks": 1021}`.
- `results.json` SHA-256 pre and post: `343f35f936f358fa962ce6c9d0a807da850b4f425a77b429fd3468d66f85aa11`.
- Independent checker: RC 0; `{"checks": 377, "failures": [], "ok": true}`.
- Tests: RC 0; `Ran 11 tests in 0.069s`, `OK`.

### W8-H — blinded discovery round 3 (official `run_eval` untouched) `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_H_blinded_round3
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w8_final/w8h_runeval_pre.sha256
sha256sum PREREGISTRATION.md frozen_calibration.json independent_verify.py run_eval/verification.json VERIFIER_HASH_DEVIATION.md
rm -rf /tmp/w8_final/w8h_run_eval_copy && cp -a run_eval /tmp/w8_final/w8h_run_eval_copy
timeout 180 python3 -I independent_verify.py /tmp/w8_final/w8h_run_eval_copy
sha256sum /tmp/w8_final/w8h_run_eval_copy/verification.json run_eval/verification.json
cmp /tmp/w8_final/w8h_run_eval_copy/verification.json run_eval/verification.json
timeout 120 python3 -m pytest -q tests/ -p no:cacheprovider
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w8_final/w8h_runeval_post.sha256
diff -u /tmp/w8_final/w8h_runeval_pre.sha256 /tmp/w8_final/w8h_runeval_post.sha256
sha256sum /tmp/w8_final/w8h_runeval_post.sha256
```

- Official `run_eval` manifest: 18 files; outer manifest SHA-256 `af12b70de98e6c26926a81277c9a9c6c8f3ea11a4fc0d1ac1a36be8d3ddab918`; pre/post `diff` RC 0 (no change); post outer hash identical `af12b70d…b918`.
- Documented official hashes confirmed actual: `PREREGISTRATION.md` `e8c1e30956b486a33172a531e7a308bddbcf782fa736773e7826064b0265d418`; `frozen_calibration.json` `012d4fc85fd2af0619fc05084e88cc08daeb1b277180bf24119176cf8e80a79f`; `independent_verify.py` `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712` (post-eval fixed; prereg-listed `362d53a1…` differs as archived); `run_eval/verification.json` `824276c3780f9b946b9e69015358a45a62a32ea22ab7bcb044b11b0c89a286e0` (post-hoc); `VERIFIER_HASH_DEVIATION.md` `0559bed0986d69e913f15e66061e0247f6673f75f431d335297c7074a92f1e81`.
- Copy verifier: RC 0; output `{"failures": [], "metric_mismatches": [], "n_checks": 43, "n_failed_checks": 0, "ok": true}`; copy `verification.json` SHA-256 `824276c3…a286e0` equals official and `cmp` RC 0.
- Pytest: RC 0; `5 passed in 2.39s`.
- Official `run_eval/verification.json` parsed: `ok=true`, `n_checks=43`, `n_failed_checks=0`, `failures=[]`, `metric_mismatches=[]`. Official artifacts and honest miss (`h5_motif2_PR_ba_ge_0.80` 0.7917) preserved; verification is explicitly post-hoc per `VERIFIER_HASH_DEVIATION.md`.

### W8-I — full Lean verifier `[E]`/`[V]`

```bash
cd /home/erikg/causal-fabric
timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_w8_final_post.json \
  > /tmp/w8_final/lean_verify.stdout.json 2> /tmp/w8_final/lean_verify.stderr
```

- Verifier: RC 0 in 132 s; stderr `# summary: PASS`.
- Report: `/tmp/cf_verify_w8_final_post.json`, 43,013 bytes, SHA-256 `405a631fc16dc2e67100b17c5418c0ca6cce4f9f23917b4b93c3ff1d66f91f17`, `generated_utc` `2027-01-02T07:23:48Z` (report hash is timestamp/tempdir-volatile; see §6 drift).
- Parsed report: **22 modules** (`modules` list length 22, including `CausalFabric.Wave8Formal` and `CausalFabric.Integration`); `compile.all_ok: true`, per-module `CausalFabric.Wave8Formal` rc 0 status `pass` errors 0 `sorry_warning: false`, `CausalFabric.Integration` rc 0 status `pass` audit status `pass`; `static_scan`: 22 files, `forbidden_hits: []`, `advisory_hits: []`, `status: pass`; `topology.status: pass`; `integration`: present, 21 imports, `missing_imports: []`, status pass; **axiom audit**: `AXIOM_AUDIT_STATUS pass checked=2027 theorems=1189 violations=0` (`checked_constants=2027`, `row_count=2027`, `theorems=1189`, `violation_count=0`, allowed `["propext", "Classical.choice", "Quot.sound"]`); **print-axioms probes**: `requested=932`, `observed=932`, `missing=[]`, `violations=[]`, status pass; `passed: true`, `failures: []`.
- Source hashes match: `Wave8Formal.lean` `269efd91…e7dd`; `Integration.lean` `409ed2d6…a738`.
- Counts match W8-I note/STATUS/Draft §17.10: **22 modules / 2027 audited constants / 1189 theorem constants / 932 probes / 0 violations**.

### W8-J — dynamical geometry `[E]`

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/w8j_lab.py
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest discover -s experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/results.json
```

- Producer: RC 0; `checks: 25 all_pass: True`; printed `results sha256: aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`.
- `results.json` SHA-256 pre and post: `aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`.
- Tests: RC 0; `Ran 11 tests in 0.163s`, `OK`.

### W8-K — catalytic production fabrics `[E]`

```bash
cd experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative
timeout 120 python3 cpf_lab.py
timeout 120 python3 check_cpf.py
sha256sum results.json
```

- Producer: RC 0; printed exact `spectator` summary and `wrote …/results.json`.
- `results.json` SHA-256 pre and post: `166eb5928026985f4e4358590f3db35c0910df6578d2997a4ad5bc08df8b9955`.
- Checker: RC 0; `ALL CHECKS PASSED (140 independent checks)`; recomputed `n2` (`4096 fabrics`, `4 behaviors`, `max_fiber 2304`, `16384 terminal pairs`, `all_terminal_saturations_unique: True`) and `x4` (`1606 solutions`, `58 minimal_bases`, `size_counts {4:6,5:36,6:16}`) match.

**Producer rewrite byte-identity.** The 91-file pre/post manifest diff was empty (`RC 0`), so all producer rewrites (W8-A, W8-B, W8-C, W8-D, W8-E, W8-F, W8-G, W8-J, W8-K) and W8-H copy-verifier writes left all Wave-8 deliverables byte-identical; no official W8-H file was touched.

---

## 4. Manuscript / status / audit consistency

All checks `[H]`; exact locations on disk at the verified tree (`manuscript_causal_fabric.md` SHA-256 `2cbdb832…af4b6b`).

| Check | Result |
|---|---|
| Draft 0.8 header | Line 3: `*Living manuscript. Draft 0.8 — Wave-8 consolidation (Waves 1–8; … §16 for the Wave-7 record, and §17 for the Wave-8 record). … §17 the Wave-8 consolidation. …*` |
| §17 present with subsections | Line 628 `## 17. Wave-8 consolidation — results, corrections, and explicit gaps`; **15 subsections** `### 17.1`–`### 17.15` (lines 632–745) covering scope, W8-A–W8-K, W8-L synthesis, adversarial/audit/verification, reconciled gaps |
| Change-log row 0.8 | Line 389 `| 0.8 (Wave-8 consolidation) | …`; row `0.7 (Wave-7 consolidation)` preserved at line 388 |
| Preservation of §§1–16 | `git diff --unified=0 manuscript_causal_fabric.md` hunks only `@@ -3 +3 @@` (header), `@@ -388,0 +389 @@` (0.8 row), `@@ -623,0 +625,133 @@` (appended §17); `git diff --numstat` 135 insertions, 1 deletion; §§1–16 text preserved |
| W8-L synthesis and `W8_AUDIT_FIXES` included | §17 intro line 630 cites `SYNTHESIS_WAVE8.md` (W8-L) and `W8_AUDIT_FIXES.md`; §17.13 synthesizes W8-L; §17.14 records E1–E5/G1–G7 and the post-audit addendum; change-log row 0.8 records them; STATUS ledger rows for W8-L/Audits present |
| Status ledger completeness | `STATUS_WAVE8.md` has rows for W8-A–W8-K, W8-L, audits/fixes, Wave-8 integration/Draft 0.8, plus quick-reference counts/hashes and open items; actual hashes/counts in this pass match every row checked |
| Stale claim — `12/16` residue classes | No live claim. Live docs state **10 all-`f` residue classes `f mod 16 ∈ {6,…,15}` plus six isolated small values `f=0,1,2,3,4,5` at `q=0`, with width-≤2 brackets on remaining six residues `0,…,5 mod 16`**: W8-G note lines 13, 14, 125, 177, 374; SYNTHESIS §1.7/§1.12 and line 91 (which explicitly says the original “12 of 16” headline was a miscount); STATUS W8-G row; manuscript §17.8 (line 689) and §17.14 (line 740); change-log row. “12 of 16/12/16” appears only in preserved pre-fix audit records (`ADVERSARIAL_REVIEW_WAVE8.md` E5, `VERIFICATION_WAVE8.md` §§0–6 with historical labels) and as an explicit historical correction sentence. |
| Stale claim — reversed `≼_impl` | No live reversed symbol. W8-A Theorem 4.2 displays `b_n ≼_impl b_{n+1}` and `b_0 ≼_impl b_1 ≼_impl b_2 ⋯`, strict upward `b_{n+1} ≺_impl b_n`; Cor. 4.3 `b_0 ≼_impl b`; Definition 2.2 orientation consistent. Old `≽`/`b_n ≺ b_{n+1}` only in `ADVERSARIAL_REVIEW_WAVE8.md` finding quote. |
| Stale claim — bad coordinator realizer | No live bad order. W8-C line 221 displays `a_1<…<a_n<b_1<…<b_n` and `a_n<…<a_1<b_n<…<b_1`; `ADVERSARIAL_REVIEW_WAVE8.md` line 44 is the only old-order quote. |
| Stale claim — `3N_base≥m` | No live requirement. W8-C line 96 says equal counts below/above `m` suffice and “No choice of `N_base` large enough for `3N_base ≥ m` is needed (and none is available from the fixed `N_base=6` prism/`K3,3` pair)”; manuscript line 656 says the requirement is removed; W8-C §2.3/§2.2 uses max-degree-`≤3` after subdivision. Remaining mentions are audit-history statements (`W8_AUDIT_FIXES`, `ADVERSARIAL_REVIEW`, `VERIFICATION`). |
| Stale claim — broad no-Čech wording | No live broad claim. W8-D lines 33/176/179/235/238/298 and manuscript §17.5 (line 667) assert incompleteness only for the **standard AMB/Carù Čech obstruction hierarchy on the support presheaf**, while retaining the exact CHSH support-presheaf no-go (Theorem 6(1)) and proper-reduction CNS no-go (Theorem 6(3)). Broader phrase occurs only in `ADVERSARIAL_REVIEW_WAVE8.md` G3 finding quote and the stale-scan record in `VERIFICATION_WAVE8.md`. |
| Stale claim — W8-A old hash `019a7b5a…` | No live current claim. W8-A note/README/STATUS/Draft 0.8 report `81298092…`; old hash appears only with historical/superseded labels: `W8_AUDIT_FIXES.md` line 69 (“was …”), SYNTHESIS line 366 (“pre-audit-fix snapshot; superseded…”), `VERIFICATION_WAVE8.md` §§0–6 historical pre-fix, STATUS W8-A/Audits rows (historical only), manuscript lines 644/743 (historical only), change-log row (not current hash). |
| Stale claim — W8-H preregistered verifier as live | No live claim. W8-H note lines 79/94, README lines 57/59, SYNTHESIS lines 104/144, STATUS W8-H row/hashes, manuscript §17.9 lines 700/741 and change-log row all label `run_eval/verification.json` **post-hoc** and record prereg-listed `362d53a1…` vs post-eval fixed `7d6f539b…`; `PREREGISTRATION.md` frozen with prereg hash `e8c1e309…`; `VERIFIER_HASH_DEVIATION.md` present with hash `0559bed0…`; official 18-file `run_eval` manifest unchanged `af12b70d…`. |
| E1 fix present | W8-A note: Lemma 2.6(b)/D3 single-block hypothesis `|D|≤1, |S|≥3` (lines 165/170); exact multi-block counterexample `S={0,1,2}`, `W={(0,0,0),(1,1,1)}`, `D={0,1}`, `j=2` giving `2∈Dep(0)` and `Dep=K3` for all `|D|≤2` (line 172); lab Part A 6 added checks → 56/56, 8 tests; STATUS/Draft §17.2/§17.14/change log record it; parity-vs-replica Lemma 2.7/Thm 3.1 unaffected |
| E2 fix present | W8-A Thm 4.2/Cor. 4.3 corrected orientation (lines 306–320), Definition 2.2 unchanged; STATUS/Draft §17.2/§17.14/change log record it |
| E3 fix present | W8-B note line 32 D1(1) requires **per-phase** injectivity (no global injection); E1 line 86 says 13 single-token atomic symbols `Q0i/Q0d/…`; lab `branch_labels_unique_global=false`, `per_phase=true`; boundary proofs/table/results hashes unchanged |
| E4 fix present | W8-C line 221 corrected displayed realizer; lab `coordinator_realizer` matching; results hash unchanged |
| E5 fix present | W8-G note lines 13/14/125/177/374 corrected to 10 all-`f` classes + six isolated small values + six bracketed residues; SYNTHESIS/STATUS/manuscript §17.8/§17.14/change log same; results hash unchanged |
| G1 fix present | W8-A Prop. 1.2 (lines 66–83) restricted to branch-rich `(N1)–(N2)` and θ-recoverable `(R1)`, recursive `J` `σ_n=(τ_n,b_1,…,b_n)`, K preservation conditional on `(R1)`, single-branch deterministic counterexample recorded; lab Part D explicitly single-step only (line 395); STATUS/Draft §17.2 record hypotheses/single-step |
| G2 fix present | W8-C line 96 equal `d`-type counts suffice, no `3N_base≥m` blow-up, max-degree `≤3` after subdivision; manuscript line 656 records removal; results hash unchanged |
| G3 fix present | W8-D Thm 6(2)/scope narrowed to standard AMB/Carù Čech hierarchy (lines 33/176/179/235/238/298); primary evidence recorded in `W8_AUDIT_FIXES.md` §2 (AMB arXiv:1111.3620; Carù arXiv:1701.00656v1; Libkin Def. 4.23/Thm 4.24); exact CHSH and OCB/pinch no-gos retained |
| G4 fix present | `VERIFIER_HASH_DEVIATION.md` hash `0559bed0…` records prereg-listed `362d53a1…` vs post-eval fixed `7d6f539b…`, two verifier-only bugs/reason/behavioral diff, post-hoc label; W8-H note/README/STATUS/Draft §17.9/§17.14 record it; official `run_eval` untouched; honest miss preserved; `PREREGISTRATION.md` not edited |
| G5 fix present | W8-K §5.6 (line 897) marked `**STALE AS ORIGINALLY WRITTEN**; updated post hoc`, original text preserved, actual post-W8-A comparison added; Thm 4(4) lines 466–467 qualify `{a,z}` to bases already having `{a}` (as in lab `F_1`, not `F_0`); no mathematical error in Thms 1–5; lab results hash unchanged |
| G6 fix present | W8-A Prop. 1.1 lines 45–50 distinguish syntactic constructor expression (only if declared syntax may call restriction maps) from extensional function; “same declared operations” qualified; STATUS/Draft §17.2 record it |
| G7 fix present | W8-G Thm 5.2 proof (line 302): neighbour-pattern weight `≥f`, full projected `(d+1)`-vector weight `≥f+1`, inequality unchanged; W8-G audit revision line 4 records wording fix; results hash unchanged |
| W8-L and `W8_AUDIT_FIXES` in §17 | W8-L synthesis (`SYNTHESIS_WAVE8.md`, §17.13), `W8_AUDIT_FIXES.md` (§17.14 and intro), `ADVERSARIAL_REVIEW_WAVE8.md`/`VERIFICATION_WAVE8.md` + post-audit addendum (§17.14), `STATUS_WAVE8.md` (intro/rows) all referenced; change-log row 0.8 lists E1–E5/G1–G7 and W8-L |

No live stale claim from the task list remains in `manuscript_causal_fabric.md`, `SYNTHESIS_WAVE8.md`, `STATUS_WAVE8.md`, `W8_AUDIT_FIXES.md`, or the W8-A/B/C/D/G/H/K lane notes. Historical pre-fix text remains only in the preserved `ADVERSARIAL_REVIEW_WAVE8.md` and `VERIFICATION_WAVE8.md` §§0–6 (with dated post-audit addendum) and with explicit historical labels elsewhere.

---

## 5. Pending final verification / commit lines (reported, not rewritten except final log marker)

The following lines were written by the Wave-8 manuscript-integration pass before this final verification; they are accurate as “at write time” historical status and are reported here rather than edited (this worker may update only the final status marker in `ORCHESTRATION_LOG.md`):

- `manuscript_causal_fabric.md` line 630: “… Final post-synthesis verification and commit are pending at write time.”
- `manuscript_causal_fabric.md` line 757: “… Wave-8 integration is uncommitted; final post-synthesis verification and commit are pending at write time.”
- `STATUS_WAVE8.md` lines 3, 21, 22, 31, 60: “… Final post-synthesis verification and commit are still pending at write time.” / “… final post-synthesis verification/commit pending” / “… final post-synthesis verification and commit pending.”
- `STATUS_WAVE8.md` line 40: “Total worker runs: 16 = 15 completed + this active at write time …; final verification and commit pending.”
- `ORCHESTRATION_LOG.md` lines 37, 41: Dispatch 5 “active at write time; final post-synthesis verification and commit pending”; “Total: 16 worker runs = 15 completed + this active at write time … final post-synthesis verification and commit are pending.”
- `ORCHESTRATION_LOG.md` line 51: `- [ ] Final post-synthesis verification and commit (pending at write time)` — **updated by this final-verification pass** to record verification PASS and commit pending.
- `ORCHESTRATION_LOG.md` line 53: italic note that final verification/commit boxes remain open — **updated by this final-verification pass** to record that verification is in `FINAL_VERIFICATION_WAVE8.md` and commit remains pending.

**Status now.** Final post-synthesis verification **passed** (this file). **Commit remains pending**: this verification worker is prohibited from committing, and the Wave-8 tree (4 modified tracked files + 91 untracked deliverables) remains uncommitted with 0 staged files.

---

## 6. Failures and drift

**Failures: none.** Every requested executable check, hash, count, Lean gate, hygiene check, and live-claim consistency check matched its expected value; the 91-file Wave-8 manifest was byte-identical pre/post all producer reruns; official W8-H `run_eval` was unchanged; no source failure was found.

**Drift / volatility / historical qualifications (non-failures):**

1. **W8-I Lean report hash is volatile.** This run's report `/tmp/cf_verify_w8_final_post.json` has SHA-256 `405a631f…1f17` vs the document's original snapshot `bc65048d…039a` (`/tmp/cf_verify_w8.json`, `generated_utc` `2027-01-02T06:14:44Z`) and the pre-fix verification's fresh `aa86568a…2a60`. The report includes `generated_utc` and per-module random tempdir paths in `command` strings; all counts/statuses/module lists/audit rows are identical (**22 modules, 2027 audited constants, 1189 theorem constants, 932/932 probes, 0 violations, PASS**). The report hash must not be treated as cross-run deterministic.
2. **Pending-lines drift.** `manuscript_causal_fabric.md`, `STATUS_WAVE8.md`, and `ORCHESTRATION_LOG.md` still carry the integration pass's “pending at write time” statements (listed in §5) and `STATUS_WAVE8.md`'s “16 worker runs = 15 completed + this active at write time”. They are historical status statements; the commit part is genuinely still pending and was not performed. Only the `ORCHESTRATION_LOG.md` final status marker was updated by this pass.
3. **W8-H post-hoc verification remains disclosed.** `run_eval/verification.json` is the fixed post-eval verifier's output, not the preregistered verifier's (`362d53a1…` vs `7d6f539b…`); `PREREGISTRATION.md` is frozen and unedited; the honest miss `h5_motif2_PR_ba_ge_0.80` (0.7917 < 0.80) and generator/observer replay dependence remain as documented. The official 18-file `run_eval` manifest is byte-identical before/after this pass.
4. **Preserved pre-fix records.** `ADVERSARIAL_REVIEW_WAVE8.md` and `VERIFICATION_WAVE8.md` §§0–6 intentionally retain pre-fix stale findings/counts (e.g., W8-A 50/50, 7 tests, `019a7b5a…`; W8-G “12/16”) as historical audit evidence; the dated post-audit addendum and `W8_AUDIT_FIXES.md` supersede them. They must not be cited as current.
5. **W8-G note audit-revision line.** W8-G line 4 mentions “not 12 of 16” as an explicit historical correction; the live statements at lines 13/14/125/177/374 are the corrected 10+6+brackets accounting. Not a live stale claim.
6. **Generated bytecode.** Python runs may create ignored `__pycache__` directories; they are excluded by `.gitignore` and are not Wave-8 deliverables. `git status --porcelain` shows only the expected 7 entries.

---

## 7. Limitations

1. **Reproducibility/consistency scope, not re-proof.** This pass verifies reproducibility, hashes, counts, axiom gates, repository hygiene, and live-claim consistency. It does not independently re-derive the symbolic theorems, re-audit all cited external literatures, or repair the documented open/incomplete searches (e.g., W8-F `R=4,A=2` bounded incomplete search, W7-E `n=4` incomplete search, bounded W8-E `n≤6` census, bounded W8-K `n=4` scan).
2. **No new external literature fetch.** No new `web_search`/`fetch_content` was required for this artifact/hygiene verification; primary-source scope statements (AMB/Carù/Libkin) rely on the re-fetched locators recorded in `W8_AUDIT_FIXES.md` §2 and lane notes. No new external claim or novelty/priority claim is made here.
3. **Lean report snapshot.** The full verifier was rerun against the current source snapshot; counts/statuses were parsed and match, but the report file hash is volatile as in §6(1). Historical `/tmp` snapshots were not compared byte-for-byte in this pass; the count/status equality is the verified content.
4. **W8-H official artifacts not rerun.** The verifier was exercised on a `/tmp` copy of `run_eval` to avoid touching official artifacts; the official experiment/evaluation was not rerun. Official manifest invariance and the disclosed post-hoc verifier deviation are the verified facts.
5. **Uncommitted tree.** 4 tracked files and 91 untracked deliverables remain uncommitted (0 staged); commit is outside this worker's scope and remains pending for the parent/orchestrator.
6. **Open research items unchanged.** All Wave-8 `[O]` items and the overall non-completion status of the programme stand exactly as recorded in `SYNTHESIS_WAVE8.md` §7 and Draft 0.8 §17.15.

---

## 8. Verdict

**PASS for final post-synthesis verification of Wave 8 and manuscript Draft 0.8 consistency.** All eleven Wave-8 executable lanes reproduce their documented counts/hashes/tests exactly; the full Lean verifier passes (**22 modules, 2027 audited constants, 1189 theorem constants, 932/932 axiom probes, 0 violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`**); the 91-file Wave-8 deliverable manifest is byte-identical across all producer reruns; root `claims.tsv` matches `HEAD` `9f61040d`; no symlinks, no staged files, no unauthorized tracked edits, and no official W8-H `run_eval` modifications were found; Draft 0.8 header/§17.1–§17.15/change-log row 0.8/status ledger/audit records are consistent, include W8-L synthesis and `W8_AUDIT_FIXES`, contain all E1–E5/G1–G7 fixes, and contain **no live stale claim** from the verification list. The only open execution item is **commit**, which this worker must not perform; the W8-H post-hoc verifier deviation and the volatile Lean report hash are already disclosed and do not affect the verified counts/hashes/statuses. The overall research programme remains **not completed**, and no physical/quantum-gravity/curvature/dimension/agency/selection/novelty claim is made.

### Changed-files manifest (this pass)

- Created: `notes/computation_as_spacetime/wave8/FINAL_VERIFICATION_WAVE8.md` (this file).
- Updated: `notes/computation_as_spacetime/wave8/ORCHESTRATION_LOG.md` — **final status marker only** (final verification/commit checkbox and its italic note; line 51 and line 53; SHA-256 `f3ffe01230b61771401a64a08c102bce1632d74242d78b73fdc57a4963141e4a`, previously `e4a9fdb0d653af0a8814298b06203b25c5d1b4d172a2915d42d8abe9399d9e6b`).
- Not modified: any research/lab source, any lane note, any `results.json`, any Lean source, `manuscript_causal_fabric.md`, `STATUS_WAVE8.md`, any prior-wave file, root `claims.tsv`, any official W8-H `run_eval/` file, `PREREGISTRATION.md`. No commit; no staged files.
- Post-write re-scan: the Wave-8 manifest now has 92 files (91 pre-existing + this file); diff against the pre-run 91-file manifest shows **only** the addition of `FINAL_VERIFICATION_WAVE8.md` and the `ORCHESTRATION_LOG.md` final-status-marker change; all other 90 deliverables are byte-identical to pre-run. Post-write `git diff --check` RC 0; `git diff --cached --name-only` 0 lines; `git status --porcelain` still the same expected 7 entries; 0 symlinks.

---

### 9. Post-verification integration note

After the executable, Lean, hash, hygiene and live-claim gates above, the parent integration pass updated the historical pending-status wording in `manuscript_causal_fabric.md` Draft 0.8, `STATUS_WAVE8.md` and `ORCHESTRATION_LOG.md` to record that final post-synthesis verification passed and that Wave-8 integration is committed; it also added Dispatch 6 (17/17 worker runs completed) to the orchestration log. No research/lab source, result hash, official W8-H artifact or scientific claim was changed by this integration edit.

*End of FINAL_VERIFICATION_WAVE8. Verification PASS; Wave-8 integration committed.*
