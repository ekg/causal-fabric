# Wave-9 Final Post-Synthesis Verification

*Final post-synthesis verification of Wave 9 and manuscript Draft 0.9, `/home/erikg/causal-fabric`, 2027-01-02 (UTC 09:10–09:2x). Verifier: `research-worker` subagent. Baseline `HEAD` is Wave-8 commit `d0b661d00d800dfd7953be735d64f6e856e1ea89` (`main`). This pass follows `WAVE9_BRIEF.md`, `W9_AUDIT_FIXES.md`, `SYNTHESIS_WAVE9.md`, `STATUS_WAVE9.md`, `ADVERSARIAL_REVIEW_WAVE9.md`, `VERIFICATION_WAVE9.md` (including the dated post-audit addendum), `ORCHESTRATION_LOG.md`, and manuscript §18. No research/lab source, manuscript, Lean source, prior wave, root `claims.tsv`, or official W9-H `run_eval/` file was modified; no commit; no staged files. Only this file was created; the final status marker in `ORCHESTRATION_LOG.md` was updated.*

**Evidence labels.** **[H]** file read/checked in this pass; **[E]** exact finite command rerun in this pass (RC/count/hash recorded); **[I]** inherited documented value confirmed by actual file hash; **[V]** verifier report parsed in this pass; **[B]** boundary/non-completion status; **[O]** open; **[R]** residual risk/limitation. No new external literature search or primary-source fetch was performed in this pass (none was required for artifact/hash/hygiene/consistency verification; external scope statements remain as recorded in `W9_AUDIT_FIXES.md` §2 and lane notes).

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints — and which global causal/spacetime structures are compatible with or forced by local computational relationships? This final verification does not reopen the mathematical programme; it checks whether the Wave-9 artifacts and Draft 0.9 that claim to address that question are reproducible, correctly hashed, honestly scoped, mutually consistent, and free of live stale or overbroad formulations before commit.
2. **Alternatives and assumptions held open.** All Wave-9 carriers remain declared specializations (semantic implementation structures and consuming assembly fabrics; BDPT ULRF/WQO/bounded-resource classes; finite graph carriers with supplied interface versus anonymous fault-local observation; convex-presheaf comparison data versus common cohomology/ALT-E; dense/block-separated/bridge coding carriers; finite coupled carriers with declared response functionals and A1–A7; synthetic typed turnover fabrics; finite Lean cores; multiset construction fabrics/antimatroids). This pass installs no primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame, or quantum-gravity/curvature/agency/selection claim. Viability/exclusion stays distinct from evolutionary selection; existence in the complete fabric stays distinct from observer accessibility.
3. **What counts as advance, boundary, or failure for this pass.** *Advance:* independent confirmation that every documented Wave-9 check, count, hash, and Lean gate reproduces and that Draft 0.9/status/audit records are internally consistent with all E1–E8/G1–G7 corrections applied and W9-E recorded absent. *Boundary:* the preserved pre-fix audit records and explicitly disclosed limits (dense carrier, class-indexed obstruction, no anti-spectator witness, positive ULRF table open, ALT-E absent, W9-E absent, three W9-H honest misses, manual Lean correspondence). *Failure:* a non-reproducible count/hash, a changed producer output, a staged/symlinked/unauthorized edit, a changed root `claims.tsv`, a live stale correction target, a missing E1–E8/G1–G7 fix, a W9-E completion claim, or a Lean axiom/proof-hole violation.
4. **Avoiding proxy progress.** The many checks, tests, hashes, constants, probes, modules, and agent runs recorded below are audit evidence only. They attest reproducibility and scope preservation, not progress on sustained organization. The substantive check is whether the artifacts faithfully carry the stated hypotheses, corrections, limits and non-completion status; no count here is treated as conceptual progress.
5. **Unresolved and redirection.** No Wave-9 open item is closed by this pass. W9-A leaves a class-indexed obstruction and **no positive anti-spectator witness** (five escape routes open); W9-B leaves the positive verified ULRF table open; W9-C forces only an inequality/robustness class; W9-D leaves ALT-E absent and no common cohomology; W9-F improves no asymptotic premium ratio; W9-G has no endogenous coupling dynamics; W9-H is a finite declared-class boundary with three preserved honest misses; W9-I formalizes only W8-A/W8-K finite cores with manual correspondence; W9-J is support-level/`n≤4`/bounded-census; **W9-E is attempted/absent/incomplete**. The next-cycle question is `SYNTHESIS_WAVE9.md` §7 / Draft §18.11. The overall programme is **not completed**. Commit of the verified Wave-9 tree remains pending outside this worker's scope.

---

## 1. Environment

| Item | Value |
|---|---|
| Working directory | `/home/erikg/causal-fabric` |
| Kernel / platform | `Linux 6.8.0-139-generic x86_64` |
| Python | `Python 3.12.3` |
| Git | `git version 2.43.0` |
| Lean toolchain | `leanprover/lean4:v4.37.1` (project `proofs/lean_mathlib`, from fresh verifier report) |
| Baseline `HEAD` | `d0b661d00d800dfd7953be735d64f6e856e1ea89` (`main`; Wave-8 commit) |
| Verification window (UTC) | 2027-01-02T09:10:12Z start manifest; Lean report `generated_utc` `2027-01-02T09:11:20Z`; final hygiene check after note write |

All commands were run from the repository root unless a `cd` is shown. Every rerun used an explicit `timeout`; the Lean full verifier used `timeout 1800`. Python commands used `PYTHONDONTWRITEBYTECODE=1` (W9-H verifier used `python3 -I -B`; pytest used `-p no:cacheprovider`) so no bytecode/cache artifacts were left under the Wave-9 trees.

---

## 2. Repository hygiene and preservation checks

Exact commands and results (`[E]`/`[H]`):

| Check | Command | RC / result |
|---|---|---|
| Whitespace / conflict check | `git diff --check` | RC 0, no output (pre and post) |
| Cached whitespace check | `git diff --cached --check` | RC 0, no output |
| Staged files | `git diff --cached --name-only \| wc -l` | `0` (no staged files) |
| Working-tree status | `git status --porcelain=v1` | exactly 7 entries: ` M manuscript_causal_fabric.md`; ` M proofs/lean/CausalFabric/CORRESPONDENCE.md`; ` M proofs/lean/CausalFabric/Integration.lean`; ` M proofs/lean/CausalFabric/README.md`; `?? experiments/computation_as_spacetime/wave9/`; `?? notes/computation_as_spacetime/wave9/`; `?? proofs/lean/CausalFabric/Wave9Formal.lean` |
| Tracked diff summary | `git diff --numstat` | `manuscript_causal_fabric.md` 126/1; `CORRESPONDENCE.md` 90/3; `Integration.lean` 19/2; `README.md` 56/21 — only the authorized Wave-9 files |
| Manuscript diff hunks | `git diff --unified=0 manuscript_causal_fabric.md \| grep '^@@'` | only `@@ -3 +3 @@` (header), `@@ -389,0 +390 @@` (row 0.9), `@@ -757,0 +759,124 @@` (appended §18); §§1–17 text preserved |
| Tracked files vs HEAD | `git diff --name-only` | `manuscript_causal_fabric.md`, `proofs/lean/CausalFabric/{CORRESPONDENCE.md,Integration.lean,README.md}` only |
| Untracked file count / composition | `git ls-files --others --exclude-standard \| wc -l`; path-prefix count | `83` = `16` notes + `66` experiment files + `1` `Wave9Formal.lean` |
| Expected Wave-9 notes | `ls notes/computation_as_spacetime/wave9` | 16 files: `WAVE9_BRIEF.md`, `ORCHESTRATION_LOG.md`, `STATUS_WAVE9.md`, `SYNTHESIS_WAVE9.md`, `ADVERSARIAL_REVIEW_WAVE9.md`, `VERIFICATION_WAVE9.md`, `W9_AUDIT_FIXES.md`, lane notes `W9-A`, `W9-B`, `W9-C`, `W9-D`, `W9-F`, `W9-G`, `W9-H`, `W9-I`, `W9-J`; **no `W9-E`** |
| Expected Wave-9 labs | `ls experiments/computation_as_spacetime/wave9`; `find ... -type f \| wc -l` | 8 dirs `W9_A_joint_construction`, `W9_B_ulrf`, `W9_C_intrinsic_geometry`, `W9_D_common_ctxt_cns`, `W9_F_premium_coding`, `W9_G_dynamical_coupling`, `W9_H_blinded_round4`, `W9_J_fresh_alternative`; 66 files; **no `W9_E_*`** |
| W9-E absence search | `find notes/computation_as_spacetime/wave9 experiments/computation_as_spacetime/wave9 -iname '*W9-E*' -o -iname '*W9_E*'` | no output (0 matches) |
| Root `claims.tsv` vs `HEAD` | `sha256sum claims.tsv`; `git show d0b661d0:claims.tsv \| sha256sum`; `git diff d0b661d0 -- claims.tsv \| wc -c` | both `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc`; diff `0` bytes |
| Symlinks in deliverables | `find notes/computation_as_spacetime/wave9 experiments/computation_as_spacetime/wave9 proofs/lean/CausalFabric/Wave9Formal.lean proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md} -type l \| wc -l`; `git ls-files --others --exclude-standard -s \| awk '$1==120000{print}' \| wc -l` | `0` and `0` |
| Pre/post deliverable manifest (87 files: 82 Wave-9 notes/labs + 4 Lean docs + manuscript) | `find notes/computation_as_spacetime/wave9 experiments/computation_as_spacetime/wave9 -type f ! -path '*/__pycache__/*' ! -name '*.pyc' -print0 \| sort -z \| xargs -0 sha256sum; sha256sum proofs/lean/CausalFabric/{Wave9Formal.lean,Integration.lean,README.md,CORRESPONDENCE.md} manuscript_causal_fabric.md` before and after reruns; `diff -u /tmp/w9_final/deliverables_pre.sha256 /tmp/w9_final/deliverables_post.sha256` | 87 files; diff RC 0 with **no output** — every producer rewrite was byte-identical; no `__pycache__`/`.pyc` left under Wave-9 trees |
| Official W9-H `run_eval` manifest (18 files) | `find run_eval -type f -print0 \| sort -z \| xargs -0 sha256sum` before/after; `diff` | pre and post identical, outer manifest SHA-256 `62c375e398f91a2e625048dffd96a8da322f08ad1b792c408f93348e86388e19`; diff RC 0 (`RUN_EVAL_UNTOUCHED`) |
| Key document hashes (read back) | `sha256sum ...` | `WAVE9_BRIEF.md` `45cafe27f8d836874e59991289449ef32c1b02012fd4cf69fb40317af39b5693`; `ADVERSARIAL_REVIEW_WAVE9.md` `64904c92309e26fcd79c5627e6fd318a1a337737539b3bfc19b0ea0b00c77eed`; `VERIFICATION_WAVE9.md` `a7354cd1149079cd637a70eb37d8417d255f4a94878798926ef106d72c934106`; `W9_AUDIT_FIXES.md` `9e4a77635c0e792d0e26fbcf6d9e1ad68148637815f8cbb73868d60f85b2b669`; `SYNTHESIS_WAVE9.md` `426136bf26b4e622fd743039c3ce9b8a5d28df276f7dbafa1309cb3421468740`; `STATUS_WAVE9.md` `4d18ed00d824799cae3726c8b9afc2d5c2f79bfbc8c127e4d64c9b25b674979f`; `manuscript_causal_fabric.md` `8bfaf985734ef27995330ced1d3b76135e3f3f5157806dd8331fb80cb755c0e6`; `Wave9Formal.lean` `0f701888c812b8145de29a15b5eb46e73711c0740ed2295bedcf6b0774e2ad17`; `Integration.lean` `009b6d5f20e18f4443f682a0b0dfef51c66b9858edfb516979969bf47751cb78`; `README.md` `b0d9c9cb1ba286597f02a896578d969143ed0bc68db870f2be8f1f47b5e2a63e`; `CORRESPONDENCE.md` `0fdfcba6a4ffe63233df3cba297017e688a2a1da034f63eaa4eba092b1308f85` |

**Expected additions/modifications confirmed.** Untracked Wave-9 additions are `notes/computation_as_spacetime/wave9/` (16 files; no `W9-E`), `experiments/computation_as_spacetime/wave9/` (66 files in 8 lab directories; no `W9_E_*`), and `proofs/lean/CausalFabric/Wave9Formal.lean`. Tracked modifications are the W9-I-authorized Lean docs/integration (`Integration.lean` adds `import CausalFabric.Wave9Formal` and 15 `#print axioms` anchors — 16 lines mentioning `Wave9Formal`; `README.md` updates the 22→23-module snapshot; `CORRESPONDENCE.md` adds §14 and updates scope) plus the manuscript Draft 0.9. No other tracked file differs from `HEAD` `d0b661d0`; root `claims.tsv` is unchanged; no symlinks; no staged files.

---

## 3. Lane-by-lane executable checks (exact commands, RC, counts, hashes)

Every producer was run once with a bounded timeout and its pre/post `results.json`/table hashes compared; the full 87-file pre/post manifest diff (above) proves **every producer rewrite was byte-identical**. `timeout` reported 0 on every command unless noted.

### W9-A — semantic joint construction in a non-monotone carrier `[E]`

```bash
cd experiments/computation_as_spacetime/wave9/W9_A_joint_construction
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 joint_lab.py results.json
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 check_joint.py results.json
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest discover -s tests -v
sha256sum results.json
```

- Producer: RC 0; `checks: 63/63`; `all_checks_pass: True`; `results_sha256: 47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`.
- Independent checker: RC 0; `ALL CHECKS PASSED (74 independent checks)`.
- Unittests: RC 0; `Ran 12 tests in 0.003s` — `OK`.
- `results.json` SHA-256 pre and post, and printed: `47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b` (matches note/STATUS/Draft §18.2).
- Scope honesty verified: note states **no positive anti-spectator witness**; `J(T)`/Boolean witnesses are finite; `OG_0(J(T))∧Joint^{res}⇔GA^{∀∞∃}(F_T)`; class-indexed obstruction for declared `𝒞_eff` with definitional finite-gadget clause and five escape routes; Prop. 4.1 qualified to live token types; Thm 3.3(4) failure/weakened clause; C2 base `β_0∈P_0`/`ℳ(P_0)`; 256 repair patterns = bounded two-stage-record sample `16×4×4`. No physical/geometry/selection claim.

### W9-B — ULRF boundary, explicit `E2` table, positive-table obligations `[E]`

```bash
cd experiments/computation_as_spacetime/wave9/W9_B_ulrf
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 w9b_ulrf.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest discover -s tests -v
sha256sum results.json tables/E2_ulrf.json tables/VASS_example.json
```

- Producer: RC 0; `ALL_CHECKS_PASS: True`; `records_by_depth: {'0': 1, '1': 2, '2': 3, '3': 4, '4': 5, '5': 6, '6': 7}`; `dead_ends: 0`; `max_det_steps_seen: 11`; `vass_monotonicity_checks: 1320`; `tm_steps: 6 tm_rules: 24`.
- Unittests: RC 0; `Ran 9 tests in 0.102s` — `OK`.
- Hashes pre and post (unchanged): `results.json` `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339`; `tables/E2_ulrf.json` `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`; `tables/VASS_example.json` `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`.
- Scope honesty verified: WQO condition semantic/non-effective (existence, not algorithm; G7 wording intact); `E2` is a negative/boundary non-ω-CFL finite table with all branches computable, not positive-rate evidence; positive verified `GA^{∀∞∃}` finite table remains **open** (`O-W9B-1`); G1 mixed 0-only/3-only case `u(0^m3^k)^ω` and `3^ω` count correction present; G2 atomic token-list wording present; no periodic-marking claim; no physical claim.

### W9-C — interventional geometry forcing and fault-local no-go `[E]`

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/results.json
```

- Producer: RC 0; `checks: 26/26`; wrote `results.json`.
- Unittests: RC 0; `Ran 8 tests in 0.063s` — `OK` (post-fix suite; includes `test_rft_extended_real_convention_and_theta_sharpness` with `rft(single,0,[1],1,float("inf")) == False`, theta `f=1` sharpness / `f=2` failure, `C6`/`2C3` rooted radius-1 Hanf difference).
- `results.json` SHA-256 pre and post: `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8` (matches note/STATUS/Draft §18.5).
- Scope honesty verified: `RFT_edge` path-existence convention explicit; literal extended-real `dist≤∞` at `R=∞` excluded with single-edge counterexample; theta `V=f+3`; global `S=V\{a}` sharpness at `f=1` and two-deletion obstruction at `f≥2`; `β₁` is graph cycle rank, not spatial dimension/curvature; fault-local no-go only anonymous/max-degree-2/fixed-`N`/`f=1`; no physical claim.

### W9-D — convex-presheaf CTX/CNS comparison; ALT-E absent `[E]`

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/experiment.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/check.py
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/tests/test_w9_d.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/results.json
```

- Experiment: RC 0; wrote `results.json`; summary flags all expected (`tree_gluing_case1/2: true`, `t_star` exact `Q2(-1,1)`, `W_sep_W_OCB_same_support: true`, `proper_reductions_all_equal: true`, parity/Mermin sections 0).
- Checker: RC 0; `CHECK OK`.
- Unittests: RC 0; `Ran 18 tests in 0.003s` — `OK` (post-fix; includes singleton-outcome triangle extension test enumerating 35 denominator-4 rational-grid families).
- `results.json` SHA-256 pre and post: `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d` (matches note/STATUS/Draft §18.6).
- Scope honesty verified: graph-cover `iff forest` requires every cycle vertex `|O_v|≥2` (or binary outcomes); singleton triangle counterexample `O_{v_0}={0}`, `O_{v_1}=O_{v_2}={0,1}` recorded; AK/Vorob'ev fixed-domain iff qualified by normalization and `d≥2` domain size; **no common cohomology/homology, no natural equivalence, no latent-space identification, T14 O2 unclosed, ALT-E remains absent**; HS-support no-go basis-relative; no physical claim.

### W9-F — operational premium / coding `[E]`

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_F_premium_coding/tests/test_w9f.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_F_premium_coding/results.json
```

- Experiment: RC 0; `{"all_checks_ok": true, "sha256": "d7db137dc77ca7c981da263f478280d069cf30e12648a84f04a8a27eb48256bc", "bytes": 6499}`.
- Independent checker: RC 0; `{"ok": true, "checks": 20, "failures": []}`.
- Unittests: RC 0; `Ran 8 tests in 3.257s` — `OK`.
- `results.json` SHA-256 pre and post: `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f` (matches note/STATUS/Draft §18.7); canonical content hash `d7db137d…56bc` matches producer output.
- Scope honesty verified: dense multipartite carrier caveat explicit (`Δ=f(m−1)` unbounded; diameter 1 for `f=1`, 2 for `f≥2` — minor audit fix present); `(3/14)R`/`(3/7)R` ratios **not improved**; bounded-degree nonlinear 1-SLR, `k≥3` lossless/action-output costs, exact `r₂(n,4)`/`r₂(n,6)`/growing-`f` constants open; R34 scan bounded; no new external source/novelty claim; no physical claim.

### W9-G — dynamical geometry and coupling `[E]`

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest discover -s experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/results.json
```

- Producer: RC 0; `checks: 7/7`; `all_checks_pass: true`; printed `sha256: ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`.
- Unittests: RC 0; `Ran 9 tests in 0.589s` — `OK` (post-fix; includes `test_bridge_corollary_reachability_qualifier`).
- `results.json` SHA-256 pre and post: `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc` (matches note/STATUS/Draft §18.8).
- Scope honesty verified: bridge/cut response `t` only for **reachable** crossing pairs; same-side reachable pairs `0`; unreachable pairs `d_0^{use}=d_0^{avoid}=+∞` and undefined `Δ` (`∞−∞`); directed single-arc `u→v`, pair `(v,u)` counterexample recorded; positive theorems conditional on A1–A3/A7a; common coupling is declared A7a; **no endogenous coupling dynamics (A6)**; graph cohomology not physical conservation/curvature; no physical claim.

### W9-H — independent blinded round 4 (copy-only verifier; official `run_eval` untouched) `[E]`

```bash
cd experiments/computation_as_spacetime/wave9/W9_H_blinded_round4
sha256sum PREREGISTRATION.md frozen_calibration.json independent_verify.py run_eval/verification.json run_eval/evaluation/evaluation.json
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w9_final/w9h_runeval_pre.sha256
rm -rf /tmp/w9_final/w9h_run_eval_copy && cp -a run_eval /tmp/w9_final/w9h_run_eval_copy
timeout 600 python3 -I -B independent_verify.py /tmp/w9_final/w9h_run_eval_copy
sha256sum /tmp/w9_final/w9h_run_eval_copy/verification.json run_eval/verification.json
cmp /tmp/w9_final/w9h_run_eval_copy/verification.json run_eval/verification.json
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m pytest -q -p no:cacheprovider
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w9_final/w9h_runeval_post.sha256
diff /tmp/w9_final/w9h_runeval_pre.sha256 /tmp/w9_final/w9h_runeval_post.sha256
```

- Verifier hash: `independent_verify.py` SHA-256 `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68` — **equals** the preregistered hash block in `PREREGISTRATION.md` (`W9H_FROZEN_HASHES_BEGIN/END` lists 8 frozen files; all 8 match on disk), `run_eval/commitment/truth_commitment.json` (`verifier_sha256`), `run_eval/commitment/prereveal_commitment.json` (`verifier_sha256`), `run_eval/protocol_log.json` (`verifier_sha256_at_eval_time`), and `run_eval/verification.json` (`verifier_self_hash` = `verifier_prereg_hash`).
- Frozen hashes confirmed: `PREREGISTRATION.md` `f5887018f33ee3645c8182e848ac22271dc4b54fe0b7ef7f555bb8d56d23cbb6`; `frozen_calibration.json` `304f6e0280d6f613af0cb481c9dafe5c458120639a675e150f71567233928544`; `run_eval/verification.json` `f7a30a6ab8cce2ca9c1b47a3654de25f326e9189fc4d7407ea7ad341d10dd168`; `run_eval/evaluation/evaluation.json` `64d34e46ad42456290184b44d1db32920b0dbe3a99babaa19dbbb1564c13ec6a`.
- Copy verifier: RC 0; printed `{"failures": [], "metric_mismatches": [], "n_checks": 38, "n_failed_checks": 0, "ok": true}`; copy `verification.json` SHA-256 `f7a30a6a…d10dd168`, **byte-identical** to official `run_eval/verification.json` (`cmp` RC 0); parsed `ok=true`, `n_checks=38`, `n_failed_checks=0`, `failures=[]`, `metric_mismatches=[]`, `prereg_status_mismatches=[]`, `frozen_hashes_ok=true`, fresh permutation/relabel `160/160`, `n_examples=160`, `n_pairs=40`.
- Official `run_eval` untouched: all 18 files pre/post identical (outer manifest `62c375e3…388e19`, diff RC 0). Official `run_eval` was not rerun or regenerated; only the frozen verifier was exercised on a `/tmp` copy.
- Pytest: RC 0; `5 passed in 4.16s`.
- Three honest misses verified in `run_eval/evaluation/evaluation.json`: `n_checks=71`, `n_failed_checks=3`, `prereg_all_checked_pass=false`, failed ids `['h6_I_joint_false_rate_band', 'h6_prov_I_truth_agreement_band', 's4b_prov_I_truth_band']`; observed `h6_I_joint_false_rate_band` `8/40=0.20` (prereg band `[0.30,0.70]`), `h6_prov_I_truth_agreement_band` `19/40=0.475` (band `[0.55,0.85]`), `s4b_prov_I_truth_band` `19/40=0.475` (band `[0.55,0.85]`); misses preserved, no post-reveal repair.
- Blinding audit: `ok=true`; 10/10 boolean checks true (`canonical_order_near_chance`, `legacy_public_id_zero_matches`, `permutation_invariance`, `relabel_invariance`, `salt_absent_from_observer_surfaces`, `salt_absent_from_public`, `salt_reconstruct_public_ids`, `salt_reconstruct_truth_specs`, `sandbox_files_exact_and_no_private`, `schema_leak_scan_clean`).
- Scope honesty verified: declared finite classes (`160` fabrics from `40` source skeletons, `W=14`, `LEVELS=9`, `t*∈{3,4,5}`), effective-sample caveat, local cooperative isolation only, replay reuses generator/observer, 1-WL pair diagnostic, no semantic implementation/anti-spectator claim, no physical claim.

### W9-I — Lean formalization of Wave-8 finite cores (full gate) `[E]`/`[V]`

```bash
cd /home/erikg/causal-fabric
timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_w9_final_post.json \
  > /tmp/w9_final/lean_verify.stdout.log 2> /tmp/w9_final/lean_verify.stderr.log
```

- Verifier: **RC 0** in 141 s; stderr `# summary: PASS`; JSON `/tmp/cf_verify_w9_final_post.json` (43,511 bytes, SHA-256 `355a9d834cd8322ba4e0bc20d8876ada4de5a97943f9ba6d286888bbae7c679a`; schema `causal-fabric-lean-verification-v1`; project `proofs/lean_mathlib`; toolchain `leanprover/lean4:v4.37.1`; `generated_utc` `2027-01-02T09:11:20Z`).
- Parsed report:

| Gate | Observed |
|---|---|
| Modules compiled | **23/23** (`modules` list length 23; `compile.all_ok: true`; all 23 `per_module` entries `returncode=0`, `status=pass`, `error_count=0`, `sorry_warning=false`; includes `CausalFabric.Wave9Formal` and `CausalFabric.Integration`) |
| Constants audited | **2146** (`axiom_audit.checked_constants=2146`; `AXIOM_AUDIT_STATUS pass checked=2146 theorems=1251 violations=0`) |
| Theorem constants | **1251** |
| Public-theorem axiom probes | **984/984** (`requested=984`, `observed=984`, `missing=[]`, `violations=[]`, `returncode=0`, status `pass`) |
| Axiom violations | **0**; allowed exactly `["propext", "Classical.choice", "Quot.sound"]` |
| Static scan | 23 files scanned; `forbidden_hits=[]`, `advisory_hits=[]`, `status=pass` |
| Topology / integration | `topology.status=pass`; `integration.present=true`, `status=pass`, `missing_imports=[]` |
| Aggregate | `passed: true`, `failures: []` |

- Source hashes match note/STATUS/README/CORRESPONDENCE: `Wave9Formal.lean` `0f701888c812b8145de29a15b5eb46e73711c0740ed2295bedcf6b0774e2ad17`; `Integration.lean` `009b6d5f20e18f4443f682a0b0dfef51c66b9858edfb516979969bf47751cb78`; `README.md` `b0d9c9cb…a63e`; `CORRESPONDENCE.md` `0fdfcba6…8f85`.
- Docs/consistency: `Integration.lean` has `import CausalFabric.Wave9Formal`, 15 `#print axioms CausalFabric.Wave9Formal...` anchors, 16 lines mentioning `Wave9Formal`; README and CORRESPONDENCE state the same 23-module/2146/1251/984 counts and allowed axioms; `Wave9Formal.lean` static scan finds no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`; CORRESPONDENCE §14 maps the W8-A/W8-K finite cores with manual (not machine-checked) lab correspondence and explicit unformalized lists.
- Counts match W9-I note/STATUS/Draft §18.10: **23 modules / 2146 audited constants / 1251 theorem constants / 984 probes / 0 violations**; adds 1 module, 119 constants, 62 theorem constants, 52 probes versus the W8 snapshot 22/2027/1189/932. Report file hash is timestamp/tempdir-volatile (compare §6 drift), not a deterministic artifact.
- Scope honesty verified: finite-core attestation only; not anti-spectator/organized generativity; manual correspondence; no lab JSON link; W8-A parity/rigidity/task/staged/novelty and W8-K fair-async/infinite-acyclic/interactive/spectator/min-base cores not formalized; W8-C/D/E/F/J not formalized; no physical claim.

### W9-J — fresh independent construction-fabric alternative `[E]`

```bash
cd experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 fabric_lab.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 independent_check.py
sha256sum results.json
```

- Producer: RC 0; `checks: 28 / 28`; `all_checks_pass: True`; `results.json sha256: f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`.
- Independent checker: RC 0; `independent checks: 72 / 72`; `INDEPENDENT CHECK PASSED`.
- `results.json` SHA-256 pre and post: `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40` (matches note/STATUS/Draft §18.3); parsed `bounded_net_census` = `candidate_rules=17, nets_total=308, nets_capped=225, nets_finite=83, rooted_antimatroid_count=33, rooted_normal_form_matches=33, non_rooted_count=50`.
- No separate unittest suite exists (`W9_J_fresh_alternative/` has no `tests/`); note and README do not claim one, so this is an absent-checklist-item/scope gap, not a false claim.
- Scope honesty verified: stale §2.4/§5/§6 census numbers replaced (audit fix E3; current 17/308/225/83/33/50; old numbers only in explicit historical correction records); support-level semantics only; E1 preprogrammed one-rule witness; E2 monotone; `n≤4` exhaustive; tiny-net census bounded; no organized-generativity criterion; no novelty for antimatroid/poset/Horn/chemical-organization/Petri prior art; no physical claim.

### W9-E — attempted / absent / incomplete `[B]`

- **No `W9-E` note, no `W9_E_*` lab directory, no W9-E artifact** (`find` on notes and experiments returned no matches). Recorded honestly as attempted/absent/incomplete in `ORCHESTRATION_LOG.md`, `SYNTHESIS_WAVE9.md` §1.10/§6.17/§8.5/§9.4, `W9_AUDIT_FIXES.md` §5, `STATUS_WAVE9.md`, and Draft §18.12/§18.14; no W9-E result is claimed or cited. Prior W8-E remains the minimum-base record.

### Producer rewrite byte-identity

The 87-file pre/post manifest diff was empty (`RC 0`), so all producer rewrites (W9-A, W9-B, W9-C, W9-D, W9-F, W9-G, W9-J) and W9-H copy-verifier writes left all Wave-9 deliverables, Lean sources/docs and the manuscript **byte-identical**; no official W9-H file was touched and no `__pycache__`/`.pytest_cache` artifact was added under the repository deliverables.

---

## 4. Manuscript / status / audit consistency

All checks `[H]`; locations on disk at the verified tree (`manuscript_causal_fabric.md` SHA-256 `8bfaf985…5c0e6`, `SYNTHESIS_WAVE9.md` `426136bf…468740`, `STATUS_WAVE9.md` `4d18ed00…74979f`, `W9_AUDIT_FIXES.md` `9e4a7763…2b669`).

| Check | Result |
|---|---|
| Draft 0.9 header | Line 3: `*Living manuscript. Draft 0.9 — Wave-9 consolidation (Waves 1–9; … §17 for the Wave-8 record, and §18 for the Wave-9 record). … §18 the Wave-9 consolidation. …*` |
| §18 present with subsections | Line 762 `## 18. Wave-9 consolidation — results, corrections, and explicit gaps`; **14 subsections** `### 18.1`–`### 18.14` (lines 766–869): scope/non-completion; W9-A; W9-J; W9-B; W9-C; W9-D; W9-F; W9-G; W9-H; W9-I; W9-K; W9-E absent; adversarial/audit/verification addendum; reconciled gaps |
| Change-log row 0.9 | Line 390 `| 0.9 (Wave-9 consolidation) | Added §18 Wave-9 consolidation: … |`; row `0.8` preserved at line 389 |
| Preservation of §§1–17 | `git diff --unified=0 manuscript_causal_fabric.md` hunks only `@@ -3 +3 @@` (header), `@@ -389,0 +390 @@` (0.9 row), `@@ -757,0 +759,124 @@` (appended §18); numstat 126 insertions, 1 deletion; no other text changed |
| W9-K synthesis and `W9_AUDIT_FIXES` included | §18 intro (line 764) cites `SYNTHESIS_WAVE9.md` (W9-K), `ADVERSARIAL_REVIEW_WAVE9.md`, `VERIFICATION_WAVE9.md` + addendum, `W9_AUDIT_FIXES.md`, `STATUS_WAVE9.md`; §18.11 synthesizes W9-K; §18.13 records E1–E8/G1–G7 and the addendum; change-log row 0.9 records them; STATUS ledger rows for W9-K/Audits present |
| Status ledger completeness | `STATUS_WAVE9.md` has rows for W9-A/B/C/D/F/G/H/I/J/E/K, audits/fixes, Wave-9 integration/Draft 0.9, plus quick-reference counts/hashes and open items; actual hashes/counts in this pass match every row checked |
| Stale claim — `R=∞` `RFT_edge` | No live literal reading. `W9-C` note lines 7, 37, 41, 107 record path-existence definition and exclude the vacuous extended-real reading with the single-edge `a—s`, `f=1`, `S={s}`, `R=∞` counterexample; manuscript §18.5 (lines 799–801) and §18.13 (line 860) say the same; regression test `test_rft_extended_real_convention_and_theta_sharpness` asserts `rft(single,0,[1],1,∞)=False`. Literal reading appears only in preserved `ADVERSARIAL_REVIEW_WAVE9.md` E1 and historical correction records. |
| Stale claim — singleton `iff forest` | No live unqualified claim. `W9-D` note line 44/144/146–147/226/324 qualifies `iff forest` by `|O_v|≥2` (or binary outcomes), records the singleton triangle counterexample `O_{v_0}={0}`, `O_{v_1}=O_{v_2}={0,1}`, and qualifies AK/Vorob'ev by `d≥2` domain size and normalization; manuscript §18.6 states the same; regression test `test_singleton_outcome_cycle_has_global_extension` enumerates 35 rational-grid families. Older unqualified wording appears only in preserved `ADVERSARIAL_REVIEW_WAVE9.md` E2/G4. |
| Stale claim — W9-J census | No live stale number. `W9-J` note lines 143/182/250 and manuscript §18.3 use `17` candidate rules / `308` nets / `225` capped / `83` finite / `33` rooted (`33/33`) / `50` non-rooted; `results.json` matches. Old `8/74/30/44/15` numbers occur only in explicit historical correction records (W9-J note audit-fix line 7, `W9_AUDIT_FIXES.md` E3 table, `ADVERSARIAL_REVIEW_WAVE9.md` E3). |
| Stale claim — reversed ordering/orientation | No live reversed symbol found. W9-A/W9-J cite W8-A's corrected `≼_impl` orientation (`b_0≼_impl b_1≼_impl⋯`; strict upward `b_{n+1}≺_impl b_n` needs a new primitive; W8-A Thm 4.2/Cor. 4.3 consistent); W9-A `a⪰b⇔{a}⊩b` and join-collapse proof prove both `a⊕b⪰c` and `c⪰a⊕b`; W9-G detour-clamp direction `min(avoid, use+t)` and bridge responses (`t` reachable crossing, `0` same-side, undefined unreachable) are consistent with the definitions and the directed `u→v`/`(v,u)` counterexample. No stale W8 reversed `≼_impl` or realizer order is resurrected. |
| Stale claim — W9-E claimed complete | No such claim. Every W9-E occurrence says attempted/absent/incomplete with no note/lab/result; no W9-E completion or result text found in notes, synthesis, status or manuscript; W9-E directory search empty. |
| Stale claim — old hashes as current | All full hashes in `STATUS_WAVE9.md` (16) and all abbreviated hashes in `SYNTHESIS_WAVE9.md` (11) and manuscript §18/row 0.9 (12) match actual current files; only non-file full hash `d7db137d…56bc` is W9-F's printed canonical content hash (matches producer output, not the file hash `d5c4b84c…`). Historical snapshot counts (`22/2027/1189/932` W8 prior; pre-fix `Ran 7`/`17`/`8` tests; pre-fix W9-J text) are labeled historical in `VERIFICATION_WAVE9.md` §§0–6 / addendum and audit records; no old result hash is presented as current. |
| E1 fix present | W9-C path-existence `RFT_edge`, single-edge counterexample, `R=∞` exclusion, regression test; note/README/STATUS/SYNTHESIS/Draft §18.5/§18.13/change-log record it. |
| E2/G4 fix present | W9-D `|O_v|≥2`/binary qualification, singleton triangle counterexample, AK `d≥2`/normalization qualification, regression test (35 families); note/README/STATUS/SYNTHESIS/Draft §18.6/§18.13/change-log record it. |
| E3 fix present | W9-J stale numbers replaced by 17/308/225/83/33/50 in §2.4/§5/§6; results unchanged; steady in note/STATUS/SYNTHESIS/Draft §18.3/§18.13. |
| E4/E5/G5 fixes present | W9-C `V=f+3`; global `S=V\{a}` sharpness at `f=1` and two-deletion obstruction `f≥2`; `C6`/`2C3` qualified to degree/radius-0 data with rooted radius-1 Hanf difference; regression test covers all three; recorded in note/STATUS/SYNTHESIS/Draft §18.5/§18.13. |
| E6 fix present | W9-G reachable crossing pairs only; `∞−∞` undefined; directed single-arc `u→v`, pair `(v,u)` counterexample; regression test; recorded in note/STATUS/SYNTHESIS/Draft §18.8/§18.13. |
| E7/E8/G3/G6 fixes present | W9-A Prop. 4.1 restricted to live token types/observation hypothesis (`J(T)` infinite-type); Thm 3.3(4) failure/weakened-hypothesis clause; C2 base `β_0∈P_0`/`ℳ(P_0)`; Thm 5.3(2) definitional finite-gadget template with five escape routes; 256 patterns = `16×4×4` bounded two-stage-record sample; recorded in note/STATUS/SYNTHESIS/Draft §18.2/§18.13/change-log. |
| G1/G2/G7 fixes present | W9-B mixed 0-only/3-only `V_i` case via `u(0^m3^k)^ω`, `3^ω`/mixed-word count corrected, atomic token-list wording; G7 existence-not-algorithm wording intact (no change needed); recorded in note/STATUS/SYNTHESIS/Draft §18.4/§18.13. |
| Minor W9-F fix present | `K_{f,…,f}` diameter 1 for `f=1` (`G=K_m`), 2 for `f≥2`; in note/STATUS/SYNTHESIS/Draft §18.7/§18.13. |
| W9-K and audit records included | `SYNTHESIS_WAVE9.md` present with audit-fix addendum and §9; `W9_AUDIT_FIXES.md` present; `VERIFICATION_WAVE9.md` pre-fix §§0–6 preserved plus dated post-audit addendum §7; all cited in manuscript §18, STATUS, ORCHESTRATION_LOG, change-log row 0.9. |

**Minor documentation drift found (reported, not edited).** `SYNTHESIS_WAVE9.md` line 315 (§6 item 17, "Wave-9 integration status") retains the synthesis-pass sentence `Draft 0.9 not written.` This is a preserved synthesis-time status statement (the synthesis pass ran at 08:35 UTC before the Dispatch-5 integration happened); Draft 0.9 exists and is verified here, and no scientific claim depends on it. It is flagged for the parent if a follow-up status edit is desired; this verification worker may edit only `FINAL_VERIFICATION_WAVE9.md` and the `ORCHESTRATION_LOG.md` final status marker. Preserved `ADVERSARIAL_REVIEW_WAVE9.md` §0 and `VERIFICATION_WAVE9.md` §§0–6 retain their pre-fix observations (e.g., W9-C 7 tests, W9-D 17 tests, W9-G 8 tests, W9-J stale census, W9-K not yet present at adversarial review time) as labeled historical records; the dated addendum and `W9_AUDIT_FIXES.md` supersede them.

---

## 5. Pending final verification / commit lines (reported, not rewritten except final log marker)

Written by the Dispatch-5 integration pass before this verification; they are accurate as "at write time" historical status and are reported here rather than edited (this worker may update only the final status marker in `ORCHESTRATION_LOG.md`):

- `manuscript_causal_fabric.md` line 764 (§18 intro): "… Final post-synthesis verification is **pending**; Wave-9 integration is **not committed**."
- `manuscript_causal_fabric.md` line 882 (closing note): "… W9-E is absent; final post-synthesis verification is pending; Wave-9 integration is not committed."
- `manuscript_causal_fabric.md` line 390 (change-log row 0.9 tail): "… W9-E absent; final post-synthesis verification pending; Wave-9 integration not committed."
- `STATUS_WAVE9.md` lines 3, 20, 21, 30, 39, 56: "… Final post-synthesis verification is **pending**; Wave 9 is **not committed**." / "… final post-synthesis verification pending" / "… Final post-synthesis verification has not run; Wave-9 integration is not committed." / "… No commit was made; no files were staged. Final post-synthesis verification is **pending**."
- `ORCHESTRATION_LOG.md` lines 45, 69, 70, 72: Dispatch 5 write-time "**Final post-synthesis verification is pending**; no commit; no staged files"; integration-status `- [ ] Final post-synthesis verification — **pending**`; `- [ ] Commit — **not made** (Wave 9 remains uncommitted in the working tree)`; italic note "Final verification has not yet run; the overall program is not completed." — **lines 69 and 72 were updated by this final-verification pass** to record verification PASS (see `FINAL_VERIFICATION_WAVE9.md`) while leaving the commit line unchecked.

**Status now.** Final post-synthesis verification **passed with recorded gaps/drift** (this file). **Commit remains pending**: this verification worker is prohibited from committing; the Wave-9 tree (4 modified tracked files + 83 untracked deliverables) remains uncommitted with 0 staged files.

---

## 6. Failures and drift

**Failures: none.** Every requested executable check, hash, count, Lean gate, hygiene check, and listed live-claim consistency check matched its expected value; the 87-file Wave-9 deliverable manifest was byte-identical pre/post all producer reruns; official W9-H `run_eval` was unchanged (18-file manifest identical); root `claims.tsv` matches `HEAD` `d0b661d0`; no symlinks, no staged files, no unauthorized tracked edits; all E1–E8/G1–G7 fixes are present; W9-E is honestly absent everywhere.

**Drift / volatility / historical qualifications (non-failures):**

1. **Lean report hash is volatile.** This run's report `/tmp/cf_verify_w9_final_post.json` has SHA-256 `355a9d83…c679a` (`generated_utc` `2027-01-02T09:11:20Z`), distinct from the W9-I note snapshot (`/tmp/cf_verify_w9.json`, `07:36:13Z`) and the pre-fix verification run (`/tmp/cf_verify_w9_final.json`, `08:32:43Z`). The report includes `generated_utc` and per-module temporary build paths; all counts/statuses/module lists/audit rows are identical (**23 modules, 2146 audited constants, 1251 theorem constants, 984/984 probes, 0 violations, PASS**). The report file hash must not be treated as cross-run deterministic.
2. **W9-K preserved synthesis line 315.** `SYNTHESIS_WAVE9.md` §6 item 17 still says "Draft 0.9 not written." This is a synthesis-time status sentence superseded by the Dispatch-5 integration and this verification; Draft 0.9 exists and is consistent (header, §18, change-log row 0.9). Not edited here due to write-scope restriction; flagged for the parent.
3. **Pending-lines drift.** `manuscript_causal_fabric.md`, `STATUS_WAVE9.md`, and the Dispatch-5 paragraph of `ORCHESTRATION_LOG.md` still carry "final post-synthesis verification pending; not committed" statements (listed in §5); the commit part is genuinely still pending and was not performed. Only the `ORCHESTRATION_LOG.md` final status marker lines were updated.
4. **Preserved pre-fix records.** `ADVERSARIAL_REVIEW_WAVE9.md` and `VERIFICATION_WAVE9.md` §§0–6 intentionally retain pre-fix findings/counts (W9-C 7 tests, W9-D 17 tests, W9-G 8 tests, W9-J stale census, W9-K not yet present at review time) as historical audit evidence; the dated post-audit addendum §7 and `W9_AUDIT_FIXES.md` supersede them. They must not be cited as current.
5. **Lean docs embed the W9-I snapshot timestamp.** `proofs/lean/CausalFabric/README.md` and `CORRESPONDENCE.md` record `At 2027-01-02T07:36:13Z: PASS … 23/23, 2146, 1251, 984/984` as the W9-I snapshot; this fresh run at `09:11:20Z` reproduces identical counts/statuses. No doc edit was made (authorized files were untouched).
6. **W9-H protocol limits remain disclosed.** Local cooperative isolation only (not OS confinement), local wall-clock timestamps, deterministic replay reuses `generator.py`/`observer.py`, 1-WL is a pair diagnostic; frozen-before-eval verifier discipline is verified by hash block + commitments + protocol log + `verification.json`, and official `run_eval` was exercised only via a `/tmp` copy.
7. **Generated bytecode/caches.** Python runs used `PYTHONDONTWRITEBYTECODE=1` / `python3 -I -B` / `-p no:cacheprovider`; no `__pycache__` or `.pyc` was left under Wave-9 trees. The pre-existing root `.pytest_cache` is ignored and not a deliverable.

---

## 7. Limitations

1. **Reproducibility/consistency scope, not re-proof.** This pass verifies reproducibility, hashes, counts, axiom gates, repository hygiene, and live-claim consistency. It does not independently re-derive the symbolic/hand theorems, re-audit all cited external literatures, or close any documented open/incomplete search (e.g., W9-A escape routes, W9-B positive table, W9-C general interventional classification, W9-D ALT-E/common cohomology, W9-E minimum-base classification, W9-F bounded-degree nonlinear 1-SLR, W9-G endogenous coupling, W9-H broader classes, W9-J `n=5`).
2. **No new external literature fetch.** No new `web_search`/`fetch_content` was required for this artifact/hash/hygiene verification; external scope statements remain as recorded in `W9_AUDIT_FIXES.md` §2 (AK20 re-read) and lane notes. No new external claim or novelty/priority claim is made here.
3. **Lean report snapshot.** The full verifier was rerun against the current source snapshot; counts/statuses were parsed and match, but the report file hash is volatile as in §6(1). Historical `/tmp` snapshots were not compared byte-for-byte; count/status equality is the verified content.
4. **W9-H official artifacts not rerun.** The frozen verifier was exercised on a `/tmp` byte-copy of `run_eval` to avoid touching official artifacts; the official experiment/evaluation was not rerun. Official manifest invariance, verifier-hash equality across prereg/commitments/protocol/verification, the 3 preserved honest misses, and blinding audit 10/10 are the verified facts.
5. **W9-J lacks a unit-test suite.** Producer (28 checks) and independent checker (72 checks) passed; no `tests/` directory exists and no test suite is claimed.
6. **Uncommitted tree.** 4 tracked files and 83 untracked deliverables remain uncommitted (0 staged); commit is outside this worker's scope and remains pending for the parent/orchestrator.
7. **Open research items unchanged.** All Wave-9 `[O]` items and the overall non-completion status of the programme stand exactly as recorded in `SYNTHESIS_WAVE9.md` §6–§7 and Draft 0.9 §18.14. No physical/quantum-gravity/curvature/dimension/agency/selection/novelty claim is made.

---

## 8. Verdict

**PASS for final post-synthesis verification of Wave 9 and manuscript Draft 0.9 consistency (with recorded gaps and one minor preserved-synthesis status drift; no verification blocker).**

- **Repository hygiene: PASS** — HEAD `d0b661d0`; `git diff --check` and cached check RC 0; 0 staged files; no symlinks; root `claims.tsv` unchanged (both SHA-256 `5d27703b…966dc`, 0-byte diff); only the expected Wave-9 notes/labs/`Wave9Formal.lean` plus authorized W9-I tracked Lean docs/integration and Draft 0.9.
- **W9-A/B/C/D/F/G/J labs, checkers and tests: PASS** — all RCs 0; W9-A `63/63` + `74` independent + `12` tests + `47bb37df…`; W9-B `ALL_CHECKS_PASS` + `9` tests + `ab7608b4…`/`c3c30a88…`/`1ac94ead…`; W9-C `26/26` + `8` tests + `d06f634e…`; W9-D experiment/check OK + `18` tests + `1a874ad8…`; W9-F `all_checks_ok` + `20` checks/0 failures + `8` tests + `d5c4b84c…`; W9-G `7/7` + `9` tests + `ab301c6c…`; W9-J `28/28` + `72/72` + `f2914a2f…`; 87-file manifest byte-identical pre/post (producer rewrites byte-identical).
- **W9-H: PASS** — copy-only frozen verifier `ok=true`, 38 checks, `failures=[]`, `metric_mismatches=[]`; verifier hash `8b7b0d84…` equals prereg block/commitments/protocol/verification; official `run_eval` 18 files byte-untouched (manifest `62c375e3…`); pytest `5 passed`; `68/71` with the same three preserved honest misses (`8/40=0.20`; `19/40=0.475` twice); blinding audit `10/10`.
- **W9-I: PASS** — full Lean verifier RC 0 in 141 s; **23 modules, 2146 audited constants, 1251 theorem constants, 984/984 probes, 0 violations, 0 failures**, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`; docs/correspondence counts consistent; no forbidden tokens.
- **W9-E: recorded absent/incomplete** — no note/lab/artifact; no W9-E result cited anywhere.
- **Manuscript/status/audit consistency: PASS** — Draft 0.9 header, §18.1–§18.14, change-log row 0.9, §§1–17 preserved; W9-K synthesis and `W9_AUDIT_FIXES` included; all E1–E8/G1–G7 fixes present (with regression tests where executable); no live stale claim from the verification list (`R=∞` `RFT_edge`, singleton `iff forest`, W9-J census, reversed ordering, W9-E complete, old hashes as current); minor preserved-synthesis line `Draft 0.9 not written` (§6.2) reported, not a scientific/current-status claim.
- **Only open execution item: commit**, which this worker must not perform. Pending verification/commit lines in manuscript/STATUS/ORCHESTRATION_LOG are reported in §5; only the `ORCHESTRATION_LOG.md` final status marker was updated. The overall research programme remains **not completed**.

### Changed-files manifest (this pass)

- Created: `notes/computation_as_spacetime/wave9/FINAL_VERIFICATION_WAVE9.md` (this file).
- Updated: `notes/computation_as_spacetime/wave9/ORCHESTRATION_LOG.md` — **final status marker only** (integration-status line 69 and italic status note line 72; hash before `e2d0b4798da450fe612ef75ced1238c65a42c6092edc0e7b87d7f27db5f18ba1`; hash after recorded in §9).
- Not modified: any research/lab source, any lane note, any `results.json`/table, any Lean source, `manuscript_causal_fabric.md`, `STATUS_WAVE9.md`, any prior-wave file, root `claims.tsv`, any official W9-H `run_eval/` file, `PREREGISTRATION.md`. No commit; no staged files.

---

## 9. Post-write re-scan

After writing this file and updating the `ORCHESTRATION_LOG.md` final status marker, the Wave-9 deliverable manifest has 88 files (87 pre-existing + this note) and was re-diffed against the pre-run 87-file manifest: the only differences are the addition of `FINAL_VERIFICATION_WAVE9.md` and the `ORCHESTRATION_LOG.md` final-status-marker change (SHA-256 `e2d0b4798da450fe612ef75ced1238c65a42c6092edc0e7b87d7f27db5f18ba1` → `9c28807f4683dde62054b93baddb31d98fe527f0d3416824d4ddd27b6844ef21`); all other 86 files are byte-identical to pre-run. Post-write `git diff --check` RC 0; `git diff --cached --name-only` 0 lines; `git status --porcelain` still shows the same expected 7 entries (the new untracked note belongs to `notes/computation_as_spacetime/wave9/`); 0 symlinks; 0 `__pycache__`/`.pyc` under Wave-9 trees.

### 10. Post-verification integration note

After the executable, Lean, hash, hygiene and live-claim gates above, the parent integration pass updated historical pending-status wording in `manuscript_causal_fabric.md` Draft 0.9, `STATUS_WAVE9.md`, `SYNTHESIS_WAVE9.md` and `ORCHESTRATION_LOG.md` to record that final verification passed and Wave-9 integration is committed, and added Dispatch 6 to the orchestration log (19 launched runs, 15 delivered, 4 non-delivering attempts, W9-E absent). No research/lab source, result hash, official W9-H artifact or scientific claim was changed.

*End of FINAL_VERIFICATION_WAVE9. Verification PASS with recorded gaps; Wave-9 integration committed; W9-E absent; overall program not completed.*
