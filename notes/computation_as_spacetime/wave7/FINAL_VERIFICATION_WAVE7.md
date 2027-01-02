# Final Post-Synthesis Verification — Wave 7 and Manuscript Draft 0.7

*Final post-synthesis verification pass at `/home/erikg/causal-fabric`, 2027-01-02 (UTC start `2027-01-02T05:53:41Z`, report written `2027-01-02T06:01Z`). Baseline `HEAD` is Wave-6 commit `13a8417e924736497043455cfaba8c6a1682f452`. This pass read `DIRECTION.md`, `WAVE7_BRIEF.md`, `W7_AUDIT_FIXES.md`, `SYNTHESIS_WAVE7.md`, `STATUS_WAVE7.md`, `ADVERSARIAL_REVIEW_WAVE7.md`, `VERIFICATION_WAVE7.md`, the W7-H note/README, and `manuscript_causal_fabric.md` §16 (plus header and change log). It ran the final executable, Lean and consistency checks with explicit timeouts. No research/lab source was edited; no commit; no staged files. The only created file is this note; the only edit outside it is the final status marker in `ORCHESTRATION_LOG.md` (permitted by the task).*

**Evidence labels.** **[C]** exact command/RC/count/hash observed in this pass; **[D]** documentation/consistency observation; **[H]** historical record (read, not rewritten); **[O]** residual limitation. Counts of lanes, tests, checks, modules, probes, hashes and runs below are audit evidence only, not progress on the central question.

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks what sustained, generative computation requires of a causal fabric and requires keeping observable behaviour/interventions, causal realization, and geometric representation separate, with every claim naming its declared class, observation semantics, cost convention, encoding and scope. This pass asks a verification question: do the Wave-7 artifacts, the Lean gate, the adversarial corrections F1–F8, and manuscript Draft 0.7 / `STATUS_WAVE7.md` / `ORCHESTRATION_LOG.md` reproduce their exact documented counts, hashes and scope qualifications, and is the record internally consistent without silently promoting a boundary result or a finite lab to a general or physical claim?
2. **Alternative explanations and assumptions held open.** The Wave-7 record carries multiple competing carriers (realization fibers, ULRF rewriting, convex realization data, PES/event structures, chromatic protocol complexes, async distributed systems, coding graphs, finite causal sets). This pass does not collapse them, does not replace one with another, and preserves each lane's declared class, cost model, observation map and finite/asymptotic boundary. The W6-J behavior-indexed realization-fiber formulation is treated as a proposed grammar (redirected/delimited by W7-L), not as a settled theory.
3. **What counts as advance, boundary or failure for this pass.** For this verification pass: advance is an independently reproduced exact match of the documented executable outputs, hashes, counts, Lean gate and corrected statements. Boundary is an exact, non-semantic drift that changes trust in the record (e.g. a stale pending-verification claim or a stale working-tree description). Failure is a nonzero RC where success is claimed, a results-hash or count mismatch, an official W7-H artifact modified or rerun in place, a live unconditional tensor-submultiplicativity claim or an unqualified old W7-D hash, a missing F1–F8 correction, a Lean axiom/probe violation, or a missing/staged/committed artifact contrary to the brief. Documentation drift is reported honestly, not fixed outside the declared write scope.
4. **Avoiding proxy progress.** The pass reports tests, checks, constants, modules, probes and hashes strictly as verification coverage. The load-bearing scientific content remains the class-indexed non-forcing and boundary theorems, the positive/no-go organized-generativity tradeoff, the ULRF obstruction location, the object-level CTX/CNS exactness theory, the minimum-base non-uniqueness counterexample, the corrected coding/premium boundary results, the W7-H finite blindness boundary with honest misses, and the W7-L synthesis/redirection; none of these is established by a check count or by this pass.
5. **Unresolved / redirection.** All scientific gaps recorded in Draft 0.7 §16.9 and `SYNTHESIS_WAVE7.md` remain open (verified ULRF positive finite table, non-spectator organized/interactional generativity criterion, intrinsic geometry forcing, common CTX/CNS obstruction theory or ALT-E, faithful hereditary bridge, general minimum-base uniqueness, exact coding/premium/tensor regimes, W7-H finite sample and local isolation, source page maps). This pass redirects nothing scientifically. It records two documentation-only drifts in Draft 0.7/`STATUS_WAVE7.md` that remain outside its write scope (see §7).

---

## 1. Environment, scope and write manifest

- **Host/toolchain [C].** `Linux lambda01 6.8.0-139-generic #139-Ubuntu SMP PREEMPT_DYNAMIC Sat Aug 1 03:52:05 UTC 2026 x86_64`; `Python 3.12.3`; Lean toolchain `leanprover/lean4:v4.37.1` (from the verifier JSON).
- **Repository/baseline [C].** `/home/erikg/causal-fabric`; `git rev-parse HEAD` = `13a8417e924736497043455cfaba8c6a1682f452` (Wave 6).
- **Command convention.** All commands were run from `/home/erikg/causal-fabric` unless a `cd` is shown; every executable check used an explicit `timeout`. Outputs were captured in `/tmp` logs; producer pre/post hashes were captured in `/tmp/w7final_pre_hashes.txt`.
- **Write manifest.** Created only `notes/computation_as_spacetime/wave7/FINAL_VERIFICATION_WAVE7.md` (this file). Updated only the final status marker in `notes/computation_as_spacetime/wave7/ORCHESTRATION_LOG.md` (final two checklist lines and the closing status sentence; dispatch records unchanged). No research/lab source, manuscript, status, prior-wave file or official W7-H `run_eval` artifact was edited; no commit; no staged files.
- **Producer side effects [C].** Producer reruns rewrote only lane `results.json` files, byte-identically: pre-run and post-run SHA-256 equal for W7-A, W7-B, W7-C, W7-D, W7-E, W7-F, W7-G and W7-K. W7-E and W7-K two-seed runs were byte-identical (`cmp` RC 0). W7-H's official `run_eval` was read-only; the independent verifier was run on a `/tmp` copy and wrote only `/tmp/w7h_run_eval_copy/verification.json`.

---

## 2. Global repository hygiene [C]

| Check | Command | RC / observed |
|---|---|---|
| Baseline commit | `git rev-parse HEAD` | `13a8417e924736497043455cfaba8c6a1682f452` |
| Tracked whitespace | `git diff --check` | RC 0; no output |
| Staged whitespace | `git diff --cached --check` | RC 0; no output |
| Staged files | `git diff --cached --name-only` | empty; `staged_count=0` |
| Working tree | `git status --porcelain=v1` | ` M manuscript_causal_fabric.md`; ` M proofs/lean/CausalFabric/{CORRESPONDENCE.md,Integration.lean,README.md}`; `?? experiments/computation_as_spacetime/wave7/`; `?? notes/computation_as_spacetime/wave7/`; `?? proofs/lean/CausalFabric/Wave7Formal.lean` |
| Untracked paths outside wave7 dirs | `git status --porcelain=v1 --untracked-files=all \| grep '^??'` | only `proofs/lean/CausalFabric/Wave7Formal.lean` |
| Untracked accounting (before this note) | `git status --porcelain=v1 --untracked-files=all` | 70 files under `experiments/computation_as_spacetime/wave7/`, 18 files under `notes/computation_as_spacetime/wave7/`, 1 file `proofs/lean/CausalFabric/Wave7Formal.lean`; this note raises the notes count to 19 |
| Root `claims.tsv` vs `HEAD` | `sha256sum claims.tsv`; `git show HEAD:claims.tsv \| sha256sum` | both `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc`; unchanged |
| Symlinks in deliverables | `find notes/computation_as_spacetime/wave7 experiments/computation_as_spacetime/wave7 proofs/lean/CausalFabric -type l` | empty; `symlink_count=0` |
| Tracked diff | `git diff --numstat` / `git diff --stat` | `manuscript_causal_fabric.md` `74/1`; `CORRESPONDENCE.md` `68/7`; `Integration.lean` `19/2`; `README.md` `54/21`; total 4 files, 215 insertions(+), 31 deletions(-) |

**Tracked-diff scope check [C]/[D].** The manuscript diff is exactly: (i) line 3 header Draft 0.6 → Draft 0.7 with §16 pointer; (ii) one inserted change-log row `| 0.7 (Wave-7 consolidation) |` at line 388; (iii) an appended §16 block starting at line 555 (`@@ -550,0 +552,72 @@`). Sections §1–§15 and prior change-log rows are not rewritten. The three tracked Lean files are W7-I's authorized `Integration.lean` import/anchors and `README.md`/`CORRESPONDENCE.md` updates; `Wave7Formal.lean` is the new untracked Lean module. This matches "only Wave-7 additions plus W7-I tracked Lean files" once the expected Draft 0.7 manuscript modification is included; no other tracked path changed.

---

## 3. Exact final lane checks [C]

All 8 producer `results.json` hashes matched pre-run and post-run: W7-A `8b5c926fd5ac4e12dc4b30ad3d966f33e0b45e18ab5deb276716e01c3f66e96e`; W7-B `f7a922a74907e06b235400ebf1105160f12de5275cc14ef47b2a3921ef54a0c7`; W7-C `ddb5b32e6b42b39daaf6172dfa7a153b30a18f576ebff67115397b42499b0e8f`; **W7-D `422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a`** (16,589 bytes); W7-E `782f06fc466c6be680cab3e090981595c14c10b2368037123af332d2f62c55e0`; W7-F `151569318e460ede22467994132caaba3abc9bde342a7a77a1a9d8bd45ec5edd`; W7-G `0d811b28c1ea41e48b610eacbfc2b525d6fe4d7c95bef79aa183b1f0a6f6fee2`; W7-K `a48d1cdf5b28bedc2fc92c6ab6b1049bd05d1072848d4752f2248842d0596070`. W7-J has no `results.json` (deterministic lab only).

| Lane | Exact command(s) run (with timeout) | RC | Observed counts / outputs | Result |
|---|---|---:|---|---|
| **W7-A** | `cd experiments/computation_as_spacetime/wave7/W7_A_ulrf_generativity && timeout 120 python3 w7a_ulrf.py`; `timeout 120 python3 -m unittest discover -s tests -v` | 0; 0 | `RESULTS_SHA256 8b5c926f…`; `ALL_CHECKS_PASS True`; `Ran 7 tests in 0.166s` OK | PASS; hash unchanged |
| **W7-B** | `timeout 300 python3 experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py`; `timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/tests/test_w7b_realization_fibers.py -v` | 0; 0 | `checks: 67/67`; `repair f=1 transitions: 40476`; `Ran 9 tests in 0.072s` OK | PASS; hash unchanged |
| **W7-C** | `timeout 240 python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/experiment.py`; `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/check.py`; `timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave7/W7_C_realization_galois/tests/test_w7_c.py -v` | 0; 0; 0 | parity `sections=0 forbidden=6 ell_PAR max=2 face=3 gap=1`; Mermin `sections=0 forbidden=24 max=4 face=6 gap=2`; OCB `p_succ=(2+√2)/4>3/4` and pinch `(4+√2)/8≤3/4`, `reductions_equal=True`; `CHECK OK`; `Ran 16 tests in 0.054s` OK | PASS; hash unchanged |
| **W7-D** | `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py`; `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/independent_check.py`; `timeout 240 python3 -m pytest -q experiments/computation_as_spacetime/wave7/W7_D_operational_premium/tests/ -p no:cacheprovider` | 0; 0; 0 | `{"all_checks_ok": true, "bytes": 16589, "sha256": "422a76b5…"}`; `{"checks": 126, "failures": [], "ok": true}`; `7 passed in 0.27s` | PASS; hash `422a76b5…`; counterexample verified (§3.1) |
| **W7-E** | `cd experiments/computation_as_spacetime/wave7/W7_E_minimum_base && timeout 180 env PYTHONHASHSEED=1 python3 minimum_base_w7.py`; `timeout 180 env PYTHONHASHSEED=2 python3 minimum_base_w7.py`; `cmp` seed outputs; `timeout 90 python3 check_results.py`; `timeout 180 python3 -m unittest -v test_minimum_base_w7.py` | 0; 0; 0; 0; 0 | both seed runs wrote identical bytes (`cmp` RC 0); `check_sep OK`, `check_split OK`, `check_prime16 OK`, `check_hex_failed OK`, `ALL W7-E CHECKS PASSED`; `Ran 9 tests in 1.675s` OK | PASS; hash `782f06fc…` |
| **W7-F** | `cd experiments/computation_as_spacetime/wave7/W7_F_organized_generativity && timeout 180 python3 w7f_lab.py`; `timeout 180 python3 -m unittest discover -s tests -v` | 0; 0 | `all_checks_pass: true`; `Ran 8 tests in 0.014s` OK | PASS; hash `15156931…` |
| **W7-G** | `timeout 600 python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/w7g_coding_hardening.py`; `timeout 300 python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/independent_check.py`; `timeout 300 python3 -m unittest experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/tests/test_w7g_coding_hardening.py -v` | 0; 0; 0 | `producer checks: 207/207 passed; all_passed=True`; `{"checks": 507, "failures": [], "ok": true}`; `Ran 12 tests in 1.658s` OK | PASS; hash `0d811b28…` |
| **W7-H** | copy: `rm -rf /tmp/w7h_run_eval_copy && cp -a experiments/computation_as_spacetime/wave7/W7_H_blinded_round2/run_eval /tmp/w7h_run_eval_copy`; `timeout 420 python3 -I experiments/computation_as_spacetime/wave7/W7_H_blinded_round2/independent_verify.py /tmp/w7h_run_eval_copy`; `cd experiments/computation_as_spacetime/wave7/W7_H_blinded_round2 && timeout 300 python3 -m pytest -q -p no:cacheprovider` | 0; 0 | copy verifier: `{"failures": [], "metric_mismatches": [], "n_checks": 79, "ok": true}`; `6 passed in 55.19s` | PASS; official `run_eval` untouched; official hash consistency verified (§3.2) |
| **W7-J** | `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py`; `timeout 120 python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/tests -v` | 0; 0 | `ALL CHECKS PASSED`; `Ch(T)` f-vector `(12,24,13)`, Betti `(1,0,0)`; `O_T` f-vector `(9,27,21)`, Betti `(1,1,3)`, `0/1728`; proper 1-face fibers `4/4`; same-full-edge tasks A `0/4`, B `1/4`; `Ch^2(C4)` Betti `(1,1)`; `Ran 3 tests in 1.014s` OK | PASS; no `results.json` |
| **W7-K** | `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/w7k_lab.py`; same with `PYTHONHASHSEED=2`; `cmp` seed outputs; `PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/tests -p 'test_*.py' -v` | 0; 0; 0; 0 | both seed runs byte-identical (`cmp` RC 0); `all_checks_pass: True`, `failed_checks: []`; `Ran 7 tests in 0.216s` OK | PASS; hash `a48d1cdf…` |

**W7-L [C]/[D].** `SYNTHESIS_WAVE7.md` is present, read in full, and has no lab or `results.json`; it cites the lane inputs, the adversarial review/verification and `W7_AUDIT_FIXES.md`, and states that no new web search was run in synthesis. SHA-256 `750330cd74958b381612cf769e0c4462de709ffafd4648aa744daaf9dd4c0e30`.

### 3.1 W7-D counterexample presence check [C]

`W7-D_operational_premium_asymptotics.md` §4 states "**Unrestricted tensor submultiplicativity is false**", records the explicit `S` (`Q={0,1}`, `A=1`, one action, profiles `(2,2)`/`(1,2)`), states `S⊗S` has unreachable residuals `(0,1),(1,0)`, reachable `{0,3}`, and an **empty realization fiber**, and replaces the retracted claim by a strictly conditional Proposition 3 under exact synchronization `R_{S⊗T}=R_S×R_T` plus metric-wise Corollary 3.1 (lines 75–104). The regenerated `results.json` records:

- `sections.tensor_products.r34_tensor_square.general_submultiplicativity.status = "false_as_unconditional_statement"`;
- `counterexample.spec` = `R=2, A=1, k=2`; `counterexample.tensor_fiber_empty = true`; `tensor_reachable_residuals = [0, 3]`; `tensor_unreachable_residuals = [1, 2]`;
- `counterexample.naive_product_witness = {"ok": false, "pairs": 2, "profile": [4,4], "join_loss": 2, "errors_sample": ["exact_projection_fail_0_1", "exact_projection_fail_0_2", "exact_projection_fail_1_1", "exact_projection_fail_1_2", "lossy_fiber_1", ...]}`;
- exact-synchronization flags `synchronized_with_cartesian_product = true` for `u_x_u` (`pairs=81`, profile `(9,9)`), `l63_x_l36` (`pairs=64`, `(18,18)`), `l63_x_l63` (`pairs=64`, `(36,9)`).

### 3.2 W7-H copy verifier and official-hash consistency [C]

- **Copy run.** Copied `run_eval` to `/tmp/w7h_run_eval_copy`; `independent_verify.py` on the copy returned RC 0 and `{"failures": [], "metric_mismatches": [], "n_checks": 79, "ok": true}`. It wrote `/tmp/w7h_run_eval_copy/verification.json` with SHA-256 `c85458b921eb3ba7a494b68b7b58975548f96fb55b1b6fae33d2ff8cf90df5ef` and `verified_utc = 2027-01-02T05:55:33.900044Z` (expected new timestamp only). Its `independent_recompute` block agrees with the official evaluation: 96 examples / 48 pairs; `degree_matched_pairs=48`; `non_isomorphic_pairs=48`; `median_edge_symdiff_fraction=0.821044791999`; `o_mm_geometric_accuracy=0.8958333333333334`, `o_metric_geometric_accuracy=0.7916666666666666`; `o_struct_accuracy=0.75`, `balanced_accuracy=0.75`; `metadata_baseline_balanced_accuracy=0.5`; `prereg_all_checked_pass_recomputed=false`.
- **Official tree state (before and after every run).** `experiments/computation_as_spacetime/wave7/W7_H_blinded_round2/run_eval/verification.json` SHA-256 `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c`, `verified_utc = 2027-01-02T05:06:35.752782Z`, `ok=true`, `n_checks=79`, `failures=[]`, `metric_mismatches=[]`. This is the expected "current tree" state documented in the W7-H note/README, `SYNTHESIS_WAVE7.md`, `STATUS_WAVE7.md` and Draft 0.7 §16.7; the timestamp-rewritten state `657c0242868f3f354c0662a83a7814797f6a8373574e43821c43ab81a708d7f7` (`verified_utc = 2027-01-02T05:11:10.210864Z`) is not present in the tree and remains historical/documented only.
- **Frozen/official hash consistency.** `PREREGISTRATION.md` `acd07fbbc6f7b759690928922a10992e0cb734dac62a66992da01d7df8b8c268`; `frozen_calibration.json` `f6bfdd24cb758a7c373eab8b1007c6fdc85f05fd38046e9a40e12e264f8dfc8c`; `public/public_fabrics.json` `f82db5aaa4d2a85d74a0aee0ed99cea47e92dafde3b6a60f5f61bb8cd100b0a9`; `private/truth_private.json` `edd060763df614567b6ca23842e0ad992c076ed7a678ae4e93c7e1b9e5795d4c`; `predictions.json` `cf716a2f2e79404c5919937ad242e9bcd789eaa8f998a78f2078231839b4fc00`; `evaluation/evaluation.json` `847e3c01b3500232fe88f667db2b1d5c7d0b23af2ca24ce3d8f64695a701ed2e`; `protocol_log.json` `ce7d30884aa0ea6d147d4179a6446a8f6944e9db0a64003a2e85d602f9158e1c`; `blinding_audit.json` `951e1d0a4bb8142d5eb38dab1f017ae971b064a20424c6699b5dc634cf2ad222`; `commitment/truth_commitment.json` `3787e6ef5bcc19584a9a95cd7c63ae56c31f3bbac09602364a498ae37b3ea1f8`; `commitment/prereveal_commitment.json` `8fcc2bb0ec06c70f327c98dc03aeab448afc400435c21d551f3e8493aae45dde`; `commitment/salt_reveal.json` `9e0d1b4758442f5dbbd19e73e8ea3f7d9ce33c48f92127814b7e66764937b6b3`. All 11 entries of `protocol_log.file_hashes` match their files; phase order shows `truth_commitment` at `05:05:56.821261Z` before observer start `05:05:56.837336Z`, salt reveal `05:05:59.482235Z`, `prereveal_commitment` `05:05:59.483519Z` (after reveal, before evaluator `05:05:59.484872Z`), confirming the F6 naming clarification.

---

## 4. Lean gate [C]

Exact command and result:

```
timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_w7_final_post.json
```

RC 0; wall time `143.17s`; `# summary: PASS`; JSON SHA-256 `c95c33620bbeff7d3a62f0c8aebe8ed5072addff88ab7958d406e21dc9f08895`; `generated_utc = 2027-01-02T05:56:42Z`; schema `causal-fabric-lean-verification-v1`; `passed=true`, `failures=[]`.

| Lean check | Observed | Expected | Match |
|---|---:|---:|---|
| Modules compiled (`modules` list, compile `all_ok`) | 21/21 | 21 | yes |
| Topology/dependency pass | pass, problems `[]` | pass | yes |
| Audited constants (`checked_constants`, `row_count`) | 1871 / 1871 | 1871 | yes |
| Theorem constants (`theorems`) | 1116 | 1116 | yes |
| `#print axioms` probes (`requested` / `observed`) | 861 / 861; `missing=[]`, `violations=[]` | 861 / 861 | yes |
| Axiom violations (`violation_count`) | 0 | 0 | yes |
| Allowed axioms | `propext`, `Classical.choice`, `Quot.sound` | same | yes |
| Static scan | 21 files; `forbidden_hits=[]`, `advisory_hits=[]` | clean | yes |
| Integration | returncode 0, status pass, 20 imports | pass | yes |

The counts are identical to the W7-I lane snapshot (`2027-01-02T04:46:20Z`) and the earlier verification rerun (`2027-01-02T05:14:28Z`); only `generated_utc` (and hence JSON hash) differs. `Wave7Formal.lean` is in the compiled module list and `Integration.lean` imports `CausalFabric.Wave7Formal` with 16 `#print axioms` anchors.

---

## 5. Manuscript / status / audit consistency [C]/[D]

| Check | Command / method | Observed | Status |
|---|---|---|---|
| Draft 0.7 header | line 3 of `manuscript_causal_fabric.md` | `Draft 0.7 — Wave-7 consolidation (Waves 1–7; ... §16 for the Wave-7 record)` | PASS |
| §16 subsections 16.1–16.9 | `grep '^### 16\.'` count | `['1','2','3','4','5','6','7','8','9']`, count 9 | PASS |
| Change-log row 0.7 | `grep '^\| 0\.7 \(Wave-7 consolidation\)'` | present at line 388 | PASS |
| Live unconditional tensor submultiplicativity | `grep -rn submultiplicativ` over manuscript, status, synthesis, Wave-7 notes/labs/READMEs/results | every occurrence is negated/qualified ("false", "retracted", "conditional", "no unconditional version") or an explicit historical correction record; no live unconditional theorem sentence; `results.json` status `false_as_unconditional_statement` | PASS |
| Stale W7-D hash `b0341e7b…` | `grep -rn b0341e7b` over manuscript, Wave-7 notes/labs | appears only in historical/qualified contexts: `VERIFICATION_WAVE7.md` §§0–8 historical record; `W7_AUDIT_FIXES.md` pre/post correction record; `STATUS_WAVE7.md` labelled "historical/superseded only"; `SYNTHESIS_WAVE7.md` post-review residual risk; manuscript §§16.6/16.8 labelled pre-correction historical only | PASS |
| `SYNTHESIS_WAVE7.md` / `STATUS_WAVE7.md` / `ORCHESTRATION_LOG.md` present | file existence | all present (95,698 / 34,413 / 6,617 bytes) | PASS |
| W7-L synthesis and `W7_AUDIT_FIXES.md` included | presence and cross-references | both present; referenced 6× in manuscript, 3× in STATUS, 5× in SYNTHESIS; §16.7 summarizes W7-L; §16.8 summarizes F1–F8 and the correction pass | PASS |
| No pending final-verification claims in manuscript/status after final check | text search for `pending` / `final post-synthesis` | **FAIL (documentation drift)**: see §7 items 1–2 | FAIL (out of write scope) |
| Structured diff preserves prior history | `git diff --unified=0 manuscript_causal_fabric.md` | only line 3, one change-log row, and appended §16; §§1–15 preserved | PASS |

**Key document hashes [C].** `manuscript_causal_fabric.md` `d15f3eef3afcbf32a6502080fc9c1d6dfbaae377eebecd560d3ae6052175566e`; `SYNTHESIS_WAVE7.md` `750330cd74958b381612cf769e0c4462de709ffafd4648aa744daaf9dd4c0e30`; `STATUS_WAVE7.md` `a0839c0b16d288ec1f5c6f02b45d203b011a7e5dc0a2a1ca1160a2b558394481`; `ADVERSARIAL_REVIEW_WAVE7.md` `00439fdccb03625f70ec01a05976962dfa6de871ef7f2c05576323e28ccbe546`; `VERIFICATION_WAVE7.md` `781ff908aebee8d108a4ed4094c885a6540e45844267ef6a8f995ede5e88d263`; `W7_AUDIT_FIXES.md` `3f339802590b5c09603cf5c4e4789a32a336d9a29291fe0ced06e379248c03f2`; `Wave7Formal.lean` `d6a90c47e6ca08b48823c761a376e6f8c9119607e81b72df9e220b89c9d26d02`; `ORCHESTRATION_LOG.md` after this pass `21a9989e5d01f83ddd4ba0778f4252cc82191f98df2b8beac9f2b6807d980b66`.

---

## 6. Audit-fix texts F1–F8 applied and counts exact [C]/[D]

| Fix | Lane | Where verified | Observed text/evidence | Status |
|---|---|---|---|---|
| **F1** | W7-D | `W7-D_operational_premium_asymptotics.md` lines 75–104; `results.json`; `experiment.py`; `independent_check.py`; `tests/test_w7d.py`; `README.md` | "Unrestricted tensor submultiplicativity is false"; explicit `S` counterexample (`S⊗S` unreachable `(0,1),(1,0)`, reachable `{0,3}`, empty realization fiber, naive witness rejected at 2 pairs); strict conditional Proposition 3 under exact synchronization `R_{S⊗T}=R_S×R_T`; common-stutter sufficient condition; metric-wise Corollary 3.1; `results.json` status `false_as_unconditional_statement`; exact-sync flags true for `u_x_u (9,9)`, `l63_x_l36 (18,18)`, `l63_x_l63 (36,9)`; 126 independent checks/0, 7 pytest | Done |
| **F2** | W7-D | `W7-D_operational_premium_asymptotics.md` Theorem 2 statement/proof (lines 58–67) | inert components `A_i=∅`, `R^{(i)}_Q=∅`, `n_i=1`; declared guard quantifies only over `i∈parts[a]⊆{0,1}`; boxes gain singleton factor; unrestricted `k`-way intersection explicitly stated not to be the declared guard; all-shared embedding corollary separately retains `A_i=A`, `R^{(i)}_Q=A` full-action argument | Done |
| **F3** | W7-B | `W7-B_realization_fibers_nonforcing.md` §2.1 (lines 110–114) | `Obs_view,R(r) := { ∂_R(r,v) : v∈V }` set/deduplicated; multiplicities and `|V|` not observed; `R`-view-local = predicate on rooted-view set / duplication-invariant `N`-blind; predicate using multiplicity or `|V|` explicitly not `R`-view-local; `K_{3,3}`/prism and `Q_3`/`M_8` matched-`N` witnesses retained | Done |
| **F4** | W7-C | `W7-C_ctxt_cns_or_alt_e.md` §7 (lines 181–195), orientation/limits/README | Theorem 5(1) retitled "No sign-support-factorable complete invariant for feasibility in the W6-F realization-datum encoding of the Boolean/support probabilistic lift"; Theorem 5(2) qualified to "declared two-lab finite-dimensional process class"; explicit absence of transfer bridge to full process-matrix CNS in theorem, consequence, limits and README | Done |
| **F5** | W7-G | `W7-G_coding_hardening.md` Theorem 3.3 + Corollary 3.3a (lines 202–216) | hypothesis "at most one external neighbour" per block vertex, exactly one for `f=2`; proof handles `e∈{0,1}` (`n≥f−1≥2` for `f≥3`; `e=1` for `f=2`); Corollary 3.3a covers `B'_f` all `f≥2` with unported deleted vertex `e=0`, `s=f−1`, `n=f−1≥2`, `b=1` | Done |
| **F6** | W7-H | `W7-H_blinded_round2.md` lines 31, 67, 88; W7-H `README.md`; `independent_verify.py` docstring | `truth_commitment.json` = true pre-observer commitment (`05:05:56.821261Z`, salt hash only); `prereveal_commitment.json` (`05:05:59.483519Z`) explicitly post-salt-reveal/pre-evaluator prediction commitment, not a leak; verifier reuses `generator.py` so independence is recomputation/observer/protocol auditing, not generator reconstruction; both verification hashes `5727d180…` and `657c0242…` documented with timestamps; official `run_eval` not modified/rerun | Done |
| **F7** | W7-A | `W7-A_ulrf_generativity.md` D3 (line 46), Theorem C4 (line 154), proof (line 159) | fixed stage-`n` C4 indexing `K(T_n)=K(p↾n)+O(1)`; D3 states W6-D indexing `K(T_n)=K(p↾(n+1))+O(1)` and the one-bit index shift; rates unchanged (`ι=1` for incompressible branches) | Done |
| **F8** | W7-J | `W7-J_fresh_alternative.md` | exactly one `## Part II — Comparison with the Wave-6-J realization-fiber proposal` heading (line 545); `placeholder` occurrences: 0 | Done |

**Exact count check [C].** Observed vs expected: W7-A 7 unittest + producer `ALL_CHECKS_PASS True`; W7-B 67/67 producer + 9 unittest; W7-C 16 unittest + `CHECK OK`; W7-D 126 independent checks/0 failures + 7 pytest; W7-E 9 unittest + `check_results.py` PASSED + two-seed byte-identical; W7-F 8 unittest + `all_checks_pass=True`; W7-G 207/207 producer + 507 independent checks/0 failures + 12 unittest; W7-H 79 official/copy checks (`ok=true`, no failures/mismatches) + 6 pytest; W7-J 3 unittest + `ALL CHECKS PASSED`; W7-K 7 unittest + 15/15 producer checks + two-seed byte-identical; Lean 21 modules / 1871 constants / 1116 theorems / 861 probes / 0 violations. All match the audit-fix record and Draft 0.7 §16 exactly.

---

## 7. Failures, drift and non-failures

1. **Documentation drift — pending final-verification wording remains in Draft 0.7 and `STATUS_WAVE7.md` [D].** These files were written before this pass and state that final post-synthesis verification is still pending:
   - `manuscript_causal_fabric.md` line 388 (change-log row 0.7 status ends "final post-synthesis verification and commit pending");
   - `manuscript_causal_fabric.md` line 557 (§16 intro: "Final post-synthesis verification of Draft 0.7 and commit are pending.");
   - `manuscript_causal_fabric.md` line 621 (§16.9 non-completion statement: same);
   - `manuscript_causal_fabric.md` line 623 (final italic line: "final post-synthesis verification and commit are pending.");
   - `STATUS_WAVE7.md` line 3 (intro: "... final post-synthesis verification of Draft 0.7/status and commit are pending.");
   - `STATUS_WAVE7.md` line 22 (integration row: "... Final post-synthesis verification of Draft 0.7/status and commit are pending");
   - `STATUS_WAVE7.md` line 31 ("... final post-synthesis verification and commit pending.");
   - `STATUS_WAVE7.md` line 51 ("**Final post-synthesis verification of Draft 0.7/status and commit are pending.**").
   This pass did not edit the manuscript or `STATUS_WAVE7.md` (write scope: only this note plus the `ORCHESTRATION_LOG.md` final status marker). `ORCHESTRATION_LOG.md` now records verification complete (lines 71 and 74) while commit remains pending. If the parent treats "no pending final-verification claims" as a hard commit gate, Draft 0.7 and `STATUS_WAVE7.md` need a post-verification update before commit; the "commit pending" half remains literally true because no commit was made.
2. **Documentation drift — `STATUS_WAVE7.md` working-tree paragraph omits the modified manuscript [D].** Line 51 says "Tracked modifications present are W7-I's authorized `proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md}`", whereas the actual tracked modifications are those three files **plus** `manuscript_causal_fabric.md` (Draft 0.7 integration). Untracked additions listed there are correct. Out of write scope; reported only.
3. **Non-failure — W7-H official verification hash is the current-tree state [C].** The official file hashes `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c` with `verified_utc=2027-01-02T05:06:35.752782Z`, matching the documented current-tree expectation and all "current tree" statements; `657c0242…` is the documented timestamp-rewrite state and is not present. The copy verifier produced only a new-timestamp copy hash (`c85458b9…`) in `/tmp`; the official file was unchanged before and after the copy verifier and pytest. All 11 `protocol_log.file_hashes` entries match.
4. **Non-failure — producer determinism [C].** All 8 producer `results.json` hashes are byte-identical pre/post; W7-E and W7-K two-seed runs are byte-identical; W7-D is `422a76b5…` (16,589 bytes), not the superseded `b0341e7b…`.
5. **No source failure found and none fixed.** Every executable check, the Lean gate, the manuscript content checks, and all F1–F8 corrections passed. No research/lab source was edited.

---

## 8. Residual limitations [O]

- **Verification, not re-proof.** This pass reproduced executable outputs, counts, hashes, Lean verification, and consistency; it did not re-prove the lane theorems or re-run the W7-H official experiment (fresh salt/timestamps are volatile; the verifier was run on a copy). Counts remain audit coverage only.
- **No external literature/database re-fetch.** No `web_search`/`fetch_content` was run in this pass. Primary-source labels in the lane notes (`[P]`, `[P-A]`, `[R]`, abstract-only/secondary, Brouwer/codetables rows) remain inherited and must not be promoted without a fresh primary read; the W7-C OCB `≤3/4` bound, `E_det1`, W7-B Krebs–Verbitsky/Norris, and W7-G database rows are not independently reproved here.
- **W7-H limits.** Finite declared classes (`N∈{48,64,80}`, 48 paired effective units, not 96 i.i.d.); `N2`/`N3` are random degree/cover-preserving rewiring controls, not non-embeddability proofs; honest misses preserved (`O_MM` 43/48 = 0.8958 < 0.95; `O_metric` 38/48 = 0.7917 < 0.85; `prereg_all_checked_pass=false`, no post-reveal repair); local cooperative isolation only, local timestamps; verifier reuses `generator.py` (recomputation/observer/protocol audit, not generator reconstruction); `evaluation.json` stores the prereg *path* in `preregistration_sha256` (actual hash verified in protocol/commitment records); future in-place official verifier runs will rewrite `verified_utc` again, so `5727d180…` / `657c0242…` must be read with the timestamp qualification.
- **W7-D limits.** General tensor submultiplicativity is false; only the exact-synchronization conditional Proposition 3/Corollary 3.1 and the directly strict-verified `R34` tensor-square witnesses remain. Exact tensor optima, exact optimal asymptotic ratio, exact `k≥3` all-shared optima, action/output costs and `T_l≤R+c_min` remain open. The bounded `R=4,A=1` scan (6,750 specs, `r4_bounded_summary.json` `a5070dfa…`) is filter-level only, terminated and not rerun in this pass.
- **Other lane limits.** W7-A has no verified positive ULRF finite table (`𝔘₁` is conditional on (A1)–(A3); `C4` is only existential); W7-B has no general task-language classification and its positive forcing is clause-dependent; W7-C has no common cohomology/functor/latent-space identification, no T14 O2 closure, no ALT-E and no process-matrix transfer bridge; W7-E's `n=4` search is incomplete (65,536 candidates before filtering) and its results are finite; W7-F's `OG_0` is weak (spectator hardening `H(T)` reduces it to `GA`), has no interactional/anti-spectator criterion or ULRF version; W7-G database rows are `[R]` and all-`n` `r₂(n,4)`/exact growing-`f` constant remain open; W7-J theorems are cited, one-round lab only, not ALT-E; W7-K all finite declared models; Lean formalizes only the explicit-restriction fibration and finite cofinality core (not the full PES theorem, `CofAcc⇔CofScheme`, ULRF, organized generativity or geometry; no lab-JSON bridge).
- **Historical record.** `VERIFICATION_WAVE7.md` §§0–8 remain the historical pre-correction record (W7-D `b0341e7b…`, 119 checks, 6 pytest); the dated addendum records the current post-correction state (`422a76b5…`, 126 checks, 7 pytest). This pass did not rewrite that record.
- **No completion/physical claim.** Wave 7 does not complete the program and makes no physical, quantum-gravity, curvature, Lorentzian, dimension-emergence, agency, selection or novelty claim. Commit remains pending (no commit; no staged files).

---

## 9. Verdict and gates

| Gate | Result |
|---|---|
| **G1** Global hygiene: HEAD `13a8417e…`; `git diff --check`/`--cached --check` RC 0; staged count 0; `claims.tsv` unchanged; no symlinks; expected tracked/untracked Wave-7 additions | **PASS** |
| **G2** Lane executable checks W7-A/B/C/D/E/F/G/J/K (RC 0; exact counts; hashes unchanged; W7-D counterexample present; two-seed determinism) | **PASS** |
| **G3** W7-H copy verifier (`ok=true`, 79 checks, no failures/mismatches), 6 pytest, official `run_eval` untouched, official hash/timestamp consistency `5727d180…` (`05:06:35.752782Z`), 11/11 protocol hashes | **PASS** |
| **G4** Lean gate: 21 modules / 1871 constants / 1116 theorems / 861 probes / 0 violations / clean static scan / integration pass | **PASS** |
| **G5a** Manuscript content: Draft 0.7 header, §16.1–16.9, change-log row 0.7, no live unconditional tensor submultiplicativity, old W7-D hash historical only, W7-L/W7_AUDIT_FIXES included, §§1–15 preserved | **PASS** |
| **G5b** No pending final-verification claims in manuscript/STATUS after final check | **FAIL (documentation-only drift; out of write scope; reported §7.1)** |
| **G5c** STATUS current working-tree tracked-modifications list accuracy | **FAIL (documentation-only drift; out of write scope; reported §7.2)** |
| **G6** Audit-fix texts F1–F8 applied and counts exact | **PASS** |

**Overall verdict.** All executable, Lean, hash, hygiene and audit-fix gates pass; no source failure, hash/count mismatch, official-artifact mutation, staged file or commit was found. Two documentation-only drifts remain in `manuscript_causal_fabric.md` and `STATUS_WAVE7.md` (pending final-verification wording, and STATUS's working-tree tracked-modification list omitting the modified manuscript) because this pass's write scope is limited to this note plus the `ORCHESTRATION_LOG.md` final status marker. They require a parent integration update before commit if "no pending final-verification claims" is enforced literally; the commit itself remains pending as required. No scientific or verification result is changed by those drifts.

---

## 10. File manifest and final repository state

- **Created:** `notes/computation_as_spacetime/wave7/FINAL_VERIFICATION_WAVE7.md` (this file).
- **Modified:** `notes/computation_as_spacetime/wave7/ORCHESTRATION_LOG.md` — final status marker only (lines 71 and 74: final post-synthesis verification marked complete with pointer to this note; commit still pending). SHA-256 after edit `21a9989e5d01f83ddd4ba0778f4252cc82191f98df2b8beac9f2b6807d980b66`.
- **Not modified:** all research/lab source (`experiments/computation_as_spacetime/wave7/**` source/README/tests, `proofs/lean/CausalFabric/*.lean` and verifier), `manuscript_causal_fabric.md`, `STATUS_WAVE7.md`, `SYNTHESIS_WAVE7.md`, `ADVERSARIAL_REVIEW_WAVE7.md`, `VERIFICATION_WAVE7.md`, `W7_AUDIT_FIXES.md`, all prior-wave files, and all official W7-H `run_eval` artifacts (official `verification.json` still `5727d180…`). No commit; no staged files.
- **Final hygiene state [C].** `git diff --check` RC 0; `git diff --cached --check` RC 0; `git diff --cached --name-only` empty (`staged_count=0`); `claims.tsv` `5d27703b…` = `HEAD`; wave7/Lean symlink count 0; tracked modifications remain `manuscript_causal_fabric.md` + three W7-I Lean docs/Integration files; untracked additions remain `experiments/computation_as_spacetime/wave7/` (70 non-cache files), `notes/computation_as_spacetime/wave7/` (now 19 files including this note), and `proofs/lean/CausalFabric/Wave7Formal.lean`.
- **Results hashes after final checks [C].** A `8b5c926f…`, B `f7a922a7…`, C `ddb5b32e…`, D `422a76b5…`, E `782f06fc…`, F `15156931…`, G `0d811b28…`, K `a48d1cdf…`. W7-H official `verification.json` `5727d180…`; W7-H copy verification (in `/tmp` only) `c85458b9…` (`verified_utc=2027-01-02T05:55:33.900044Z`); Lean JSON (in `/tmp`) `c95c3362…` (`generated_utc=2027-01-02T05:56:42Z`).

### 11. Post-verification integration note

After the executable, Lean and content gates above, the parent integration pass updated the two documentation-only drifts reported in §7: (i) `manuscript_causal_fabric.md` Draft 0.7 and `STATUS_WAVE7.md` now state that final post-synthesis verification passed and cite this report; (ii) `STATUS_WAVE7.md`'s working-tree paragraph includes the modified manuscript among tracked changes; and (iii) `ORCHESTRATION_LOG.md` records Dispatch 6 (final verification run `ec4fdf08…`, 17/17 delegated runs completed) and marks the Wave-7 integration commit. No research/lab source, result hash, official W7-H artifact, or scientific claim was changed by that integration edit.

*This pass certifies artifact/hash/count reproducibility and the applied F1–F8 corrections at the reported scope. It does not complete the overall research program and makes no physical, quantum-gravity or novelty claim.*
