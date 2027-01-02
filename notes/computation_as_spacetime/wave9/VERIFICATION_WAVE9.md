# Wave-9 Independent Verification

*Independent verification pass on Wave-9 artifacts at `/home/erikg/causal-fabric`, 2027-01-02, HEAD `d0b661d0` ("Wave 8: ..."). This pass was performed by a separate `research-worker` verifier; it edited no research/lab source, made no commit, staged no files, and wrote only this file. Adversarial/verification scope: artifact integrity, exact reruns of finite labs/tests, copy-only W9-H verification, full Lean gate, producer byte-identical rewrites, scope/orientation/honest-miss checks. It did not re-fetch external literature.*

**Verifier-time note.** The initial snapshot of Wave-9 deliverables contained 81 files (78 under `notes/`+`experiments/computation_as_spacetime/wave9/` plus 4 tracked Lean/modified doc files: `Wave9Formal.lean`, `Integration.lean`, `README.md`, `CORRESPONDENCE.md`). While this verification was running, `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md` appeared (mtime `2027-01-02 08:35:59 UTC`, SHA-256 `3bf86428e943cd86279424585acdff684ed374848adcf29d5e209d6735fd7f95`), created by a concurrent W9-K lane. It was not in the initial snapshot, was not written or edited by this verifier, and was read and checked after it appeared; its citations to verified hashes/counts match the values below. All 80 other baseline deliverable files were byte-identical to their pre-verification hashes after the reruns (see §5).

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended *sustained generative* computation—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints—and which global causal/spacetime structures are compatible with or forced by local computational relationships? Wave 9 follows W8-L's redirection: semantic joint construction from ≥2 incomparable prior resources in a non-monotone carrier, plus the listed remaining structural frontiers (positive ULRF table, intrinsic geometry, CTX/CNS or ALT-E, minimum bases, premium/coding, dynamical coupling, blinded round 4, Lean core, fresh alternative). Verification must test whether the artifacts actually support the stated claims and preserve the negative/boundary results rather than merely count checks.
2. **Alternative explanations and assumptions held open.** The Wave-9 artifact set contains competing formulations: semantic implementation structures with `⊩` and consuming assembly fabrics (W9-A); BDPT ULRF / WQO / named bounded-resource classes (W9-B); finite graph carriers with supplied anchor/source/fault/radius vs anonymous fault-local observation (W9-C); convex-presheaf comparison data vs a common CTX/CNS cohomology or ALT-E (W9-D); multiset construction fabrics and support-level antimatroids (W9-J); dense vs block-separated/bridge coding carriers (W9-F); finite coupled carriers with declared response functionals (W9-G); synthetic typed turnover fabrics (W9-H); and two separate Lean carriers for W8-A repair and W8-K production (W9-I). Every statement is checked against its declared realization class, observation/intervention semantics, cost/damage/encoding convention and scope; no primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate, quantum-gravity, curvature, agency or selection claim is accepted.
3. **What counts as advanced / boundary / failure for this verification pass.** *Verified advance* means the artifact's stated exact result is reproduced by its deterministic lab/checker/tests or by the full Lean gate and is correctly scoped. *Verified boundary* means an exact negative/no-go/obstruction is reproduced and the dropped hypothesis/class is named. *Failure* means any mismatch between claimed and observed checks, hashes, counts, test outcomes or Lean probes; any unacknowledged positive claim for a lane that only produced a boundary; any stale or contradicted claim; any missing/hidden lane presented as complete; or any violation of repository hygiene (staged files, modified frozen prior files, symlinks, changed `claims.tsv`). Counts of checks/tests/theorems/probes/modules/lanes are explicitly audit evidence only, not progress on the central question.
4. **Avoiding proxy progress.** No check, test, module, constant, probe, lane or hash count is treated as a conceptual advance here. The load-bearing verification questions are: (i) do the declared positive/negative results actually hold in their declared finite classes; (ii) are the boundary/obstruction claims honestly qualified (no anti-spectator witness, positive ULRF table still open, ALT-E absent, W9-E absent, three preserved W9-H misses, premium ratios unimproved, no endogenous coupling dynamics); (iii) are producer rewrites byte-identical and independent checkers genuinely separate; (iv) does W9-H's frozen verifier hash discipline hold without touching official `run_eval`; and (v) do the Lean modules compile and pass the full axiom/topology/static gates with only the allowed axioms?
5. **Unresolved / redirection.** The overall program is not completed: W9-A finds no positive anti-spectator witness and proves a class-indexed obstruction; W9-B leaves the positive ULRF table open; W9-C forces only a cycle-rank inequality/robustness class, not a value/dimension; W9-D leaves ALT-E absent and no common cohomology/functor; W9-F does not improve `(3/14)R`/`(3/7)R`; W9-G has no endogenous coupling selection; W9-H is a finite declared-class boundary with three honest misses; W9-I formalizes only W8-A/W8-K finite cores; W9-J is a support-level/antimatroid boundary; W9-E is absent. The next cycle's redirection is recorded in the lanes and (concurrently) in `SYNTHESIS_WAVE9.md`; this pass does not claim program completion.

---

## 1. Repository hygiene and scope check

Run from `/home/erikg/causal-fabric`:

| Command | RC | Observed result |
|---|---:|---|
| `git rev-parse --short=8 HEAD` | 0 | `d0b661d0` |
| `git diff --check` | 0 | no output (no whitespace errors) |
| `git diff --cached --check` | 0 | no output |
| `git diff --cached --name-only \| wc -l` | 0 | `0` staged files |
| `git status --short` | 0 | `M proofs/lean/CausalFabric/CORRESPONDENCE.md`, `M .../Integration.lean`, `M .../README.md`; untracked `experiments/computation_as_spacetime/wave9/`, `notes/computation_as_spacetime/wave9/`, `proofs/lean/CausalFabric/Wave9Formal.lean` |
| `git diff d0b661d0 -- claims.tsv \| wc -c` | 0 | `0` bytes; root `claims.tsv` unchanged versus `d0b661d0` |
| `git diff d0b661d0 --stat -- claims.tsv` | 0 | empty |
| `find notes/computation_as_spacetime/wave9 experiments/computation_as_spacetime/wave9 proofs/lean/CausalFabric/Wave9Formal.lean proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md} -type l \| wc -l` | 0 | `0` symlinks in deliverables |

Checked scope: the only tracked modifications are the three W9-I integration/docs files; all Wave-9 notes/labs and `Wave9Formal.lean` are untracked new files; no prior-wave note, lab, manuscript, status file or verifier was modified; no commit and no staged files. The root `claims.tsv` is unchanged against HEAD `d0b661d0`.

**Expected Wave-9 additions accounted:** `notes/computation_as_spacetime/wave9/` contains `WAVE9_BRIEF.md`, `ORCHESTRATION_LOG.md`, lane notes `W9-A`, `W9-B`, `W9-C`, `W9-D`, `W9-F`, `W9-G`, `W9-H`, `W9-I`, `W9-J` (no `W9-E`), and the concurrently created `SYNTHESIS_WAVE9.md`. `experiments/computation_as_spacetime/wave9/` contains lab directories `W9_A_joint_construction`, `W9_B_ulrf`, `W9_C_intrinsic_geometry`, `W9_D_common_ctxt_cns`, `W9_F_premium_coding`, `W9_G_dynamical_coupling`, `W9_H_blinded_round4`, `W9_J_fresh_alternative` (no W9-E, no W9-K lab). Tracked Lean additions are `Wave9Formal.lean` plus the W9-I diffs to `Integration.lean` (import + 15 `#print axioms` anchors; 16 lines mention `Wave9Formal`), `README.md` (23-module summary/projection), and `CORRESPONDENCE.md` (§14).

---

## 2. Per-lane verification (exact commands, RC, counts, hashes)

### W9-A — semantic joint construction in a non-monotone carrier

Commands (from `experiments/computation_as_spacetime/wave9/W9_A_joint_construction`):

```bash
timeout 120 python3 joint_lab.py results.json
timeout 120 python3 check_joint.py results.json
timeout 120 python3 -m unittest discover -s tests -v
sha256sum results.json
PYTHONHASHSEED=1 timeout 60 python3 joint_lab.py results.json && sha256sum results.json
```

Observed:
- Producer: RC 0; `checks: 63/63`; `all_checks_pass: True`; `results_sha256: 47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`.
- Independent checker: RC 0; `ALL CHECKS PASSED (74 independent checks)`.
- Unittests: RC 0; `Ran 12 tests in 0.003s` — `OK`.
- `results.json`: 9,322 bytes; SHA-256 `47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`; byte-identical after the producer rerun and under `PYTHONHASHSEED=1`.
- Scope honesty verified: note explicitly states **no positive anti-spectator witness**; `J(T)` and Boolean witnesses are finite gadgets; `OG_0(J(T)) ∧ Joint^{res} ⇔ GA^{∀∞∃}(F_T)`; class-indexed obstruction for declared `𝒞_eff`; escape routes listed. No physical/geometry/selection claim. Orientation record present.

### W9-B — ULRF boundary, explicit `E2` table, positive-table obligations

Commands (from `experiments/computation_as_spacetime/wave9/W9_B_ulrf`):

```bash
timeout 180 python3 w9b_ulrf.py
timeout 180 python3 -m unittest discover -s tests -v
sha256sum results.json tables/E2_ulrf.json tables/VASS_example.json
PYTHONHASHSEED=1 timeout 60 python3 w9b_ulrf.py && sha256sum results.json
```

Observed:
- Producer: RC 0; `ALL_CHECKS_PASS: True`; records by depth `{'0':1,'1':2,'2':3,'3':4,'4':5,'5':6,'6':7}`; `dead_ends: 0`; `max_det_steps_seen: 11`; `vass_monotonicity_checks: 1320`; `tm_steps: 6 tm_rules: 24`.
- Independent tests: RC 0; `Ran 9 tests in 0.100s` — `OK`.
- Hashes: `results.json` `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339` (3,624 bytes); `tables/E2_ulrf.json` `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`; `tables/VASS_example.json` `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`. All byte-identical after rerun and under `PYTHONHASHSEED=1`.
- Serialized tables checked: `E2_ulrf.json` has 15 alphabet symbols, 15 rules, 4 branch-phase symbols, 4 record symbols, seed `['|','Q0','$']`, and description `B(E2) = {0^ω} ∪ {3^ω} ∪ {0^n 1^n 2^n 3^ω : n≥1}` (negative boundary only; all branches ultimately periodic/computable). `VASS_example.json` has places `['q','A','B']`, 3 transitions, initial marking `[1,0,0]`.
- Scope honesty verified: note states the positive `GA^{∀∞∃}` finite ULRF table remains **open** (`O-W7A-1`/`O-W8B-1`/`O-W9B-1`); `E2` is a negative/boundary witness; WQO condition semantic/non-effective; block encoding of `MR`/VASS not serialized; no periodic-marking claim; no physical claim. Orientation record present.

### W9-C — interventional geometry forcing and fault-local no-go

Commands (from repo root):

```bash
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py
timeout 120 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/results.json
```

Observed:
- Producer: RC 0; `wrote .../results.json`; `checks: 26/26`.
- Independent tests: RC 0; `Ran 7 tests in 0.063s` — `OK`.
- `results.json`: 2,890 bytes; SHA-256 `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8`; byte-identical after rerun.
- Scope honesty verified: positive content is `β₁(G) ≥ f` / edge-connectivity/robustness class (not a value or dimension); vertex faults do not force a cycle; fault-local no-go only anonymous max-degree-2 fixed-`N` class; `β₁` is graph 1-complex cycle rank, not curvature/dimension; static-access saturation wording refined. Orientation record present.

### W9-D — convex-presheaf CTX/CNS comparison; ALT-E absent

Commands (from repo root):

```bash
timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/experiment.py
timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/check.py
timeout 120 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/tests/test_w9_d.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/results.json
```

Observed:
- Experiment: RC 0; wrote `results.json`; summary flags all expected; includes `t_star` exact `Q2(-1,1)` (`√2−1`), `W_sep`/`W_OCB` same support, `proper_reductions_all_equal: true`, tree/cycle gluing flags, Mermin/parity sections 0.
- Independent checker: RC 0; `CHECK OK` (explicit 16×16 OCB matrices/PSD/support/protocol/reductions plus CTX enumeration/tree/support/Mermin).
- Unittests: RC 0; `Ran 17 tests in 0.001s` — `OK`.
- `results.json`: 25,043 bytes; SHA-256 `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d`; byte-identical after rerun.
- Scope honesty verified: **ALT-E remains absent**; no common cohomology/homology; no functorial equivalence/natural isomorphism between CTX/CNS application categories; no latent-space identification; T14 O2 remains open; comparison datum is presheaf-level packaging; acyclicity primary-cited; CNS diamond declared two-parameter/two-lab class; HS-support no-go basis-relative; no physical claim. Orientation record present.

### W9-F — premium/coding

Commands (from repo root):

```bash
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_F_premium_coding/tests/test_w9f.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_F_premium_coding/results.json
```

Observed:
- Experiment: RC 0; `{"all_checks_ok": true, "sha256": "d7db137dc77ca7c981da263f478280d069cf30e12648a84f04a8a27eb48256bc", "bytes": 6499}`.
- Independent checker: RC 0; `{"ok": true, "checks": 20, "failures": []}`.
- Unittests: RC 0; `Ran 8 tests in 3.317s` — `OK`.
- `results.json`: 6,499 bytes; SHA-256 `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f`; byte-identical after rerun.
- Scope honesty verified: dense multipartite carrier (`Δ=f(m−1)` unbounded, diameter 2) caveat explicit; `(3/14)R`/`(3/7)R` ratios **not improved**; `k≥3` lossless/action-output costs/tensor powers open; bounded-degree nonlinear 1-SLR open; R34 scan bounded/ad hoc; no new external source/novelty claim; no physical claim. Orientation record present.

### W9-G — dynamical geometry and coupling

Commands (from repo root):

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m unittest discover -s experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/results.json
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py
```

Observed:
- Producer: RC 0; `checks: 7/7`; `sha256: ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`.
- Independent tests: RC 0; `Ran 8 tests in 0.589s` — `OK` (does not import producer).
- `results.json`: 10,226 bytes; SHA-256 `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`; byte-identical after rerun and under `PYTHONHASHSEED=1`.
- Scope honesty verified: positive response theorems conditional on declared A1–A3/A7a; no endogenous coupling selection/dynamics; A7a (common κ-algebra) is a declaration not derived; graph Helmholtz conservation is discrete cohomology not physical conservation/curvature; finite/bounded poset and cycle checks only; no physical dimension/quantum-gravity claim. Orientation record present.

### W9-H — independent blinded round 4 (copy-only verifier; official `run_eval` untouched)

Commands (from `experiments/computation_as_spacetime/wave9/W9_H_blinded_round4`):

```bash
sha256sum independent_verify.py PREREGISTRATION.md frozen_calibration.json
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w9h_runeval_pre.txt
rm -rf /tmp/w9h_run_eval_copy && cp -a run_eval /tmp/w9h_run_eval_copy
timeout 600 python3 -I independent_verify.py /tmp/w9h_run_eval_copy
find run_eval -type f -print0 | sort -z | xargs -0 sha256sum > /tmp/w9h_runeval_post.txt
diff /tmp/w9h_runeval_pre.txt /tmp/w9h_runeval_post.txt
timeout 180 python3 -m pytest -q
```

Observed:
- Verifier hash: `independent_verify.py` SHA-256 `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68`.
- Preregistration frozen block: `PREREGISTRATION.md` SHA-256 `f5887018f33ee3645c8182e848ac22271dc4b54fe0b7ef7f555bb8d56d23cbb6`; its `W9H_FROZEN_HASHES_BEGIN/END` JSON lists `independent_verify.py` as `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68` and calibration `304f6e0280d6f613af0cb481c9dafe5c458120639a675e150f71567233928544`; `frozen_calibration.json` SHA-256 matches `304f6e02…928544`.
- Copy verifier: RC 0; printed `{"failures": [], "metric_mismatches": [], "n_checks": 38, "n_failed_checks": 0, "ok": true}`; copy `verification.json` has `verifier_self_hash = verifier_prereg_hash = 8b7b0d84…`, `frozen_hashes_ok=true`, `only failures=[]`, `metric_mismatches=[]`.
- Verifier/commitment cross-check: `run_eval/protocol_log.json` `verifier_sha256_at_eval_time = 8b7b0d84…`; `run_eval/commitment/truth_commitment.json` `verifier_sha256 = 8b7b0d84…` (created `2027-01-02T07:45:08.755588Z`); `run_eval/commitment/prereveal_commitment.json` `verifier_sha256 = 8b7b0d84…` (persisted `2027-01-02T07:45:10.698138Z`). All equal the on-disk preregistered verifier hash.
- Copy verification hash `f7a30a6ab8cce2ca9c1b47a3654de25f326e9189fc4d7407ea7ad341d10dd168` is **byte-identical** to official `run_eval/verification.json` (`ok=true`, 38 checks, `failures=[]`, `metric_mismatches=[]`, self-hash `8b7b0d84…`).
- Official `run_eval` untouched: 18 files hashed before and after; `diff` empty (`RUN_EVAL_UNTOUCHED`). We did **not** rerun the official eval or regenerate it; only the verifier was run on the copy in `/tmp`.
- `python3 -m pytest -q`: RC 0; `5 passed in 4.22s`.
- Honest misses verified in `run_eval/evaluation/evaluation.json`: `n_checks = 71`, 68 `pass`, 3 `fail`, `prereg_all_checked_pass = false`, failed ids `['h6_I_joint_false_rate_band', 'h6_prov_I_truth_agreement_band', 's4b_prov_I_truth_band']`. Blinding audit `ok=true` with 10/10 boolean checks true. Note honestly preserves all three misses and does not repair them post hoc.
- Scope honesty verified: finite declared classes (`W=14`, `LEVELS=9`, `t*∈{3,4,5}`), 160 fabrics from 40 seeded skeletons, effective-sample caveat, local cooperative isolation only, no physical claim. Orientation record present.

### W9-I — Lean formalization of Wave-8 finite cores (full gate)

Commands (from repo root):

```bash
timeout 1800 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w9_final.json > /tmp/cf_verify_w9_final.log 2>&1
```

Observed: **RC 0**, log ends `# summary: PASS`. JSON `/tmp/cf_verify_w9_final.json` (generated `2027-01-02T08:32:43Z`, schema `causal-fabric-lean-verification-v1`, project `proofs/lean_mathlib`, toolchain `leanprover/lean4:v4.37.1`):

| Gate | Observed |
|---|---|
| Modules compiled | **23/23**, compile `all_ok: true`, every per-module `returncode=0`, `status=pass`, `error_count=0`, `sorry_warning=false`; `CausalFabric.Wave9Formal` and `CausalFabric.Integration` included |
| Constants audited | **2146** (`axiom_audit.checked_constants=2146`, `status_line: AXIOM_AUDIT_STATUS pass checked=2146 theorems=1251 violations=0`) |
| Theorem constants | **1251** |
| Public-theorem axiom probes | **984/984** (`requested=984`, `observed=984`, `missing=[]`, `violations=[]`, `returncode=0`) |
| Axiom violations | **0**; allowed only `propext`, `Classical.choice`, `Quot.sound` |
| Static scan | 23 files scanned; `forbidden_hits=[]`, `advisory_hits=[]`, `status=pass` |
| Topology / import completeness / integration audit | `pass` / `pass` / `present=true, status=pass` |
| Aggregate | `passed: true`, `failures: []` |

- File hashes: `proofs/lean/CausalFabric/Wave9Formal.lean` `0f701888c812b8145de29a15b5eb46e73711c0740ed2295bedcf6b0774e2ad17`; `Integration.lean` `009b6d5f20e18f4443f682a0b0dfef51c66b9858edfb516979969bf47751cb78`; `README.md` `b0d9c9cb1ba286597f02a896578d969143ed0bc68db870f2be8f1f47b5e2a63e`; `CORRESPONDENCE.md` `0fdfcba6a4ffe63233df3cba297017e688a2a1da034f63eaa4eba092b1308f85`.
- Doc consistency: README and CORRESPONDENCE state the same 23-module/2146/1251/984 counts and allowed axioms; `Integration.lean` adds `import CausalFabric.Wave9Formal` and 15 `#print axioms CausalFabric.Wave9Formal...` anchors (16 lines mention `Wave9Formal`); CORRESPONDENCE §14 maps W8-A Definitions 2.5/Lemma 2.6(b) and W8-K §1.2/Prop. 1/Theorems 1–3, with manual (not machine-checked) lab correspondence and explicit unformalized-result lists.
- Note's embedded verification timestamp/path (`07:36:13Z`, `/tmp/cf_verify_w9.json`) differ from this rerun's (`08:32:43Z`, `/tmp/cf_verify_w9_final.json`); counts/gates are identical and timestamps/paths are expected to vary per run. Per-module `output_tail` contains pre-existing linter warnings in older modules (`Observers.lean`, `Resources.lean`, `GenerativityBounds.lean`), none of which is a compile error or proof-hole warning; zero errors/sorry warnings overall.
- Scope honesty verified: W9-I note/README/CORRESPONDENCE state this is a finite core of W8-A/W8-K, not an anti-spectator/organized-generativity result; unformalized W8-A/W8-K results and unformalized W8-C/D/E/F/J are listed; no lab JSON extraction; no physical claim. Orientation section present (heading “Orientation before formalization”, five required points, cites `DIRECTION.md`).

### W9-J — fresh independent alternative

Commands (from `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative`):

```bash
timeout 180 python3 fabric_lab.py
timeout 180 python3 independent_check.py
sha256sum fabric_lab.py independent_check.py results.json
PYTHONHASHSEED=1 timeout 60 python3 fabric_lab.py && sha256sum results.json
```

Observed:
- Producer: RC 0; wrote `results.json`; `checks: 28 / 28`; `all_checks_pass: True`; `results.json sha256: f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`.
- Independent checker: RC 0; `independent checks: 72 / 72`; `INDEPENDENT CHECK PASSED`.
- Hashes: `fabric_lab.py` `100896f30dad59fe9b7fae09a90997e23040bcab6c2d5fde9348a792653ee53f`; `independent_check.py` `d6427cfca31cf8361ede79a97f9cd4ff0e3104d60eac3a6c8cdbe9bcebc1db16`; `results.json` 11,737 bytes, `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40` (byte-identical after rerun and under `PYTHONHASHSEED=1`).
- Test-suite note: W9-J has **no separate unit-test directory or pytest/unittest suite**; only the deterministic producer and the independent checker (`72` checks). The note and README do not claim a test suite, so this is an absent-checklist-item/scope gap rather than a false claim. Its lab checks cover exhaustive antimatroid/poset enumeration `n≤4`, six reaction examples, and a bounded tiny-net census; note explicitly limits claims accordingly.
- Scope honesty verified: no non-vacuous semantic joint-construction witness claimed (E1 is a single preprogrammed rule); no replacement of layered carrier; support-level invisibility, repair-requires-disjunction, finite-valuation bound; no novelty claim for antimatroid/poset/Horn/chemical-organization prior art; no physical/geometry/quantum claim. Orientation record present.

---

## 3. Cross-lane checks: honest misses, incomplete lanes, stale claims

### W9-E absent/incomplete

- No file matching `W9-E`/`W9_E` exists in `notes/computation_as_spacetime/wave9/` or `experiments/computation_as_spacetime/wave9/` (basename search: none; directory listings confirm no `W9-E` note and no `W9_E_*` lab).
- `ORCHESTRATION_LOG.md` lists `W9-E-minimum-base-general` only as a dispatched label; integration checkboxes remain unchecked; no W9-E completion is claimed anywhere.
- `SYNTHESIS_WAVE9.md` §1.10 explicitly records W9-E as **incomplete/absent** and preserves W8-E as the prior for minimum-base results. This is honest, not a stale claim.

### Honest misses / open items checked in lane notes

| Item | Recorded honestly? | Verification observation |
|---|---|---|
| W9-E absent/incomplete | Yes | No W9-E note/lab; SYNTHESIS §1.10 records absence; no false completion claim |
| W9-A no positive anti-spectator witness | Yes | Note §0.5, §10.1, final paragraph; `J(T)`/Boolean finite gadgets; class-indexed obstruction |
| W9-B positive ULRF table open | Yes | Note scope statement, §6.6 `O-W9B-1`, §6.8; `E2` negative/boundary only; all branches computable |
| W9-H three misses | Yes | Evaluation 68/71 pass, 3 fail IDs; note §3.5 preserves them, no post-reveal repair |
| W9-H effective sample / isolation | Yes | 160 derived from 40 sources; local cooperative isolation only; verifier reuse caveat |
| W9-C positive is inequality only | Yes | `β₁≥f`/edge-connectivity, not value/dimension; vertex-fault and anonymous fault-local limits explicit |
| W9-D ALT-E absent / no common cohomology | Yes | Note title, §0.3/§0.5, §1, §12.1; no ALT-E or latent-space identification claimed |
| W9-F premium ratios not improved | Yes | Note §0.3/§8.4; dense-carrier caveat; no bounded-degree claim |
| W9-G no endogenous coupling dynamics | Yes | Note §0.5/§4/§6.2; A7a is declared axiom; conservation is graph cohomology |
| W9-I finite-core only / manual correspondence | Yes | Note “Correspondence, evidence and gaps”; CORRESPONDENCE §14 gaps |
| W9-J no test suite / finite enumeration only | Yes (does not claim tests) | No tests dir; 28/72 lab checks; `n≤4`/census limits explicit |
| Program not completed / no physical claims | Yes | Every lane note and SYNTHESIS explicitly state non-completion and physical disclaimers |

### Stale obvious claims / doc drift

- **No contradicted hash, check count, test count, module count, constant count, probe count, or Lean gate was found.** All advertised values matched reruns or JSON read-back (see §2). W9-H verifier hash matches preregistration, protocol log, truth commitment, prereveal commitment, and verification JSON; official `run_eval` hashes are unchanged.
- **W9-I orientation heading differs** (`## Orientation before formalization` rather than `## 0. Orientation record`), but it contains the five required orientation points and cites `DIRECTION.md`; not a content gap.
- **W9-I note/README timestamp/path** (`07:36:13Z`, `/tmp/cf_verify_w9.json`) vs this rerun (`08:32:43Z`, `/tmp/cf_verify_w9_final.json`): expected non-stable timestamps/temp paths documented in the note; identical gate counts.
- **W9-H blinding audit** JSON has 10 boolean entries all true and `ok=true`; the note's “10/10 checks” is a count of those booleans (the JSON does not have an `n_checks` key). Consistent.
- **SYNTHESIS_WAVE9.md** was not in the initial snapshot (created concurrently at `08:35:59 UTC`); it explicitly says it did not rerun labs/Lean and cites lane records. Its cited W9-A/B/C/D/F/G/H results hashes and Lean module hashes (`0f701888…e2ad17`, `009b6d5f…51cb78`, 16 `Wave9Formal` lines) were checked against actual files and match.
- No lane claims W9-E completion, a positive anti-spectator witness, a verified positive ULRF table, ALT-E, a physical curvature/dimension claim, or program completion; no stale obvious claim found.

---

## 4. Producer rewrite determinism / byte-identity

Snapshot of all 81 initial baseline deliverable files was taken before reruns (`/tmp/w9_baseline_hashes.txt`). After rerunning producers (W9-A, W9-B, W9-C, W9-D, W9-F, W9-G, W9-J; W9-H producer intentionally not rerun) and running tests/Lean verifier, all 80 non-concurrently-added files retained identical SHA-256. Additionally, alternate-`PYTHONHASHSEED` producer runs reproduced the stored hashes:

- W9-A `47bb37df…39584b` (also under `PYTHONHASHSEED=1`)
- W9-B `ab7608b4…e3339` and both tables `c3c30a88…c58d`, `1ac94ead…4f3` (also under `PYTHONHASHSEED=1`)
- W9-C `d06f634e…65c8`
- W9-D `1a874ad8…0639d`
- W9-F `d5c4b84c…a10f` (and canonical `d7db137d…56bc`, 6499 bytes)
- W9-G `ab301c6c…1fdc` (also under `PYTHONHASHSEED=1`)
- W9-J `f2914a2f…1b40` (also under `PYTHONHASHSEED=1`)

Ephemeral `__pycache__`/`.pytest_cache` directories created by the verification test runs were removed before final hygiene checks; they were not deliverables. `SYNTHESIS_WAVE9.md` is the only new baseline-diff file (concurrent W9-K creation) and was left untouched.

---

## 5. Residual limitations of this verification

- Verification is artifact-level and finite: it reran the supplied producers/checkers/unittests and read the Lean JSON; it did **not** re-prove the hand proofs in the notes, re-fetch the external primary literature cited in W9-A/B/C/D/G/H, or establish priority/novelty. External literature ledgers `[P]`/`[P→]` were treated as lane-supplied and out of scope for this pass.
- W9-H official `run_eval` was intentionally not rerun; only the frozen verifier was run on a byte-copy in `/tmp`, and its output matched the official `verification.json`. W9-H isolation/timestamps remain local cooperative code hygiene and local wall-clock/filesystem records, not OS-confined or third-party-timestamped.
- W9-A/B/G/J rely on hand proofs for all-parameter/general statements; labs check finite instances only (e.g., Boolean 3-variable exact enumeration, `n≤4` posets/antimatroids, depth-6 records, bounded `(m,f)`/census windows). This pass confirms the finite lab outputs, not the general symbolic proofs.
- W9-B block encoding of `MR`/VASS into semi-Thue BDPT and the Theorem 5.2 compiler are not serialized/machine-checked (the lane says so).
- W9-D acyclicity is primary-cited rather than reproved; the CNS diamond/no-go are declared-class/two-parameter/basis-relative; no common cohomology or ALT-E.
- W9-I formalizes only W8-A/W8-K finite cores; correspondence to Python labs is manual; linter warnings remain in older modules (not errors); the full verifier report includes temporary build paths/timestamps and is not byte-stable.
- W9-J lacks a unit-test suite; its independent checker (72 checks) and producer (28 checks) passed, but no `tests/` directory exists.
- W9-E absent/incomplete; `SYNTHESIS_WAVE9.md` appeared concurrently mid-verification and was checked only by reading hashes/counts, not by rerunning W9-K (which performed no computations). No W9-K verification claim beyond consistency is made.
- W9-F/W9-G/W9-H/W9-J finite diagnostics cannot exclude all hidden counterexamples outside their declared finite/declared-class regimes; the notes explicitly preserve those bounds.

---

## 6. Verdict

**PASS with recorded gaps (no verification blocker found).**

- Repository hygiene: **PASS** — HEAD `d0b661d0`, `git diff --check` RC 0, cached check RC 0, 0 staged files, no symlinks, `claims.tsv` unchanged (0-byte diff), only expected Wave-9 files plus W9-I tracked Lean/docs changes and concurrent `SYNTHESIS_WAVE9.md`.
- W9-A/B/C/D/F/G/J labs, checkers and tests: **PASS** — all RCs 0; advertised check/test counts and hashes reproduced; producer rewrites byte-identical.
- W9-H: **PASS** — copy-only verifier `ok=true`, 38 checks, `failures=[]`, `metric_mismatches=[]`; verifier hash `8b7b0d84…` matches prereg/commitments/protocol; official `run_eval` 18 files byte-untouched; pytest 5 passed; 68/71 with 3 preserved honest misses and blinding audit 10/10.
- W9-I: **PASS** — full Lean verifier RC 0; 23 modules, 2146 constants, 1251 theorems, 984/984 probes, 0 violations, 0 failures; docs/correspondence counts consistent.
- Honest-miss / scope checks: **PASS** — W9-E absent explicitly recorded; W9-A no positive anti-spectator witness; W9-B positive ULRF table open; W9-D ALT-E absent; W9-C inequality-only; W9-F ratios unimproved; W9-G conditional/no endogenous dynamics; W9-H misses preserved; W9-J finite/support-level limits explicit; no stale obvious claims found.
- Known gaps (not blockers): W9-E absent/incomplete; W9-J has no separate unit-test suite; W9-I orientation heading is non-canonical (content present) and embedded verification timestamp/path are non-stable; `SYNTHESIS_WAVE9.md` appeared concurrently during verification; this pass did not re-fetch external literature or re-prove hand arguments; W9-H official eval was not rerun by design.

---

*Verification artifacts in `/tmp`: `/tmp/cf_verify_w9_final.json`, `/tmp/cf_verify_w9_final.log`, `/tmp/w9h_run_eval_copy/` (copy), `/tmp/w9h_runeval_pre.txt`, `/tmp/w9h_runeval_post.txt`, plus per-lane logs `/tmp/w9{a,b,c,d,f,g,h,j}_*.log`. Only this `VERIFICATION_WAVE9.md` was written inside the repository by the verifier.*

---

## 7. Dated post-audit addendum (2027-01-02; appended by the Wave-9 status/manuscript-integration pass)

*The pre-fix verification record in §§0–6 above is preserved unedited as the historical verification snapshot (it records `W9-C` `Ran 7 tests`, `W9-D` `Ran 17 tests`, `W9-G` `Ran 8 tests`, and the W9-J stale-text observation at its verification time). This addendum records the post-audit-fix state after `ADVERSARIAL_REVIEW_WAVE9.md` and the audit-fix pass recorded in `W9_AUDIT_FIXES.md`. The integration pass that appended this addendum did not rerun lane producers, checkers, tests or the Lean verifier; it read back hashes and the applied corrections only.*

- **Audit corrections applied (E1–E8 / G1–G7).** All findings in `ADVERSARIAL_REVIEW_WAVE9.md` were addressed per `W9_AUDIT_FIXES.md`, in the lane notes and (where executable) in regression tests: **E1/E4/E5/G5** (W9-C `RFT_edge` defined by finite path existence, excluding the vacuous literal extended-real `dist≤∞` reading at `R=∞` and recording the single-edge `a—s`, `f=1`, `S={s}`, `R=∞` counterexample; theta `V=f+3`; global `S=V\{a}` theta sharpness at `f=1` and `f≥2` obstruction needing two edge deletions; `C6`/`2C3` agreement restricted to degree/radius-0 data); **E2/G4** (W9-D graph-cover `iff forest` requires every cycle vertex `|O_v|≥2` or binary outcomes; triangle singleton-outcome counterexample `O_{v_0}={0}`, `O_{v_1}=O_{v_2}={0,1}`; Atserias–Kolaitis/Vorob'ev fixed-domain iff qualified by normalization and domain size, AK's Tseitin construction using values `0,…,d−1` with `d≥2`); **E3** (W9-J stale tiny-net numbers replaced); **E6** (W9-G bridge/cut corollary restricted to reachable crossing pairs; unreachable pairs have `d_0^{use}=d_0^{avoid}=+∞` and undefined `Δ` (`∞−∞`); directed single-arc `u→v`, pair `(v,u)` counterexample); **E7/E8/G3/G6** (W9-A Proposition 4.1 restricted to live token types or an explicit live-type observation hypothesis; Theorem 3.3(4) restated as a failure/weakened-hypothesis clause; Definition 5.1 C2 adds the base condition `β_0∈P_0` or `β_0∈ℳ(P_0)`; Theorem 5.3(2) presented as a definitional finite-gadget template, not a master obstruction, with the five escape routes listed; 256 repair patterns labelled as the bounded two-stage-record sample `16×4×4`); **G1/G2** (W9-B mixed 0-only/3-only `V_i` case supplied via `u(0^m3^k)^ω`; `3^ω`/mixed-word count corrected; atomic token-list wording); **minor W9-F** (`K_{f,…,f}` diameter 1 for `f=1`, 2 for `f≥2`). **G7** required no change (existence-not-algorithm wording already present).
- **Post-fix test counts (historical pre-fix counts in §§2 above):**
  - **W9-C tests 7 → 8:** `tests/test_w9c_intrinsic_geometry.py` adds one regression test for the `R=∞` path-existence convention/single-edge counterexample, theta sharpness and `C6`/`2C3` rooted radius-1 (Hanf) view difference; audit-fix rerun `Ran 8 tests ... OK`; producer still `26/26`; `results.json` unchanged.
  - **W9-D tests 17 → 18:** `tests/test_w9_d.py` adds one singleton-triangle extension regression test; audit-fix rerun `Ran 18 tests ... OK`; `experiment.py`/`check.py` still exit 0 (`CHECK OK`); `results.json` unchanged.
  - **W9-G tests 8 → 9:** `tests/test_w9g_lab.py` adds one directed-bridge reachability regression test; audit-fix rerun `Ran 9 tests ... OK`; producer still `checks 7/7`; `results.json` unchanged.
  - **W9-J stale numbers fixed:** the old §2.4/§5/§6 text (`8` unit rules, `74` nets, `30` capped, `44` finite, `15` rooted) was replaced by the current `results.json`/§3 values: **17 candidate rules, 308 nets total, 225 capped, 83 finite, 33 rooted antimatroids (33/33 normal-form matches), 50 non-rooted**; producer `28/28` and independent checker `72/72` pass; `results.json` unchanged.
  - Unchanged elsewhere: W9-A producer `63/63`, independent checker `74` checks, `12` unittests; W9-B `9` unittests; W9-F `20` independent checks / 0 failures, `8` unittests.
- **`results.json` (and table) hashes unchanged; read back in this integration pass.** W9-A `47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`; W9-B `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339` (`E2_ulrf.json` `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`, `VASS_example.json` `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`); W9-C `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8`; W9-D `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d`; W9-F `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f`; W9-G `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`; W9-J `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`. The audit-fix pass confirmed all were byte-identical after its reruns; this integration pass independently read the hashes back and they match the recorded values.
- **W9-H and W9-I untouched.** W9-H official `run_eval` was not rerun or edited in the audit-fix or integration passes; hashes read back unchanged: `PREREGISTRATION.md` `f5887018f33ee3645c8182e848ac22271dc4b54fe0b7ef7f555bb8d56d23cbb6`, `frozen_calibration.json` `304f6e0280d6f613af0cb481c9dafe5c458120639a675e150f71567233928544`, `independent_verify.py` `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68`, `run_eval/verification.json` `f7a30a6ab8cce2ca9c1b47a3654de25f326e9189fc4d7407ea7ad341d10dd168` (`ok=true`, 38 checks), `run_eval/evaluation/evaluation.json` `64d34e46ad42456290184b44d1db32920b0dbe3a99babaa19dbbb1564c13ec6a` (68/71, the same three preserved honest misses). W9-I Lean sources unchanged: `Wave9Formal.lean` `0f701888c812b8145de29a15b5eb46e73711c0740ed2295bedcf6b0774e2ad17`, `Integration.lean` `009b6d5f20e18f4443f682a0b0dfef51c66b9858edfb516979969bf47751cb78`; the full Lean verifier was not rerun in the audit-fix or integration passes (prior recorded PASS: 23 modules / 2146 audited constants / 1251 theorem constants / 984 probes / 0 violations).
- **W9-E remains attempted/absent/incomplete.** There is still no `W9-E` note and no `W9_E_*` lab directory. No Wave-9 minimum-base result exists and none may be cited; the W8-E prior and its open items stand (see `W9_AUDIT_FIXES.md` §5 and `SYNTHESIS_WAVE9.md` §6/§10).
- **Preserved scope and limits.** The audit corrections are note/test-level repairs with finite regression checks, not new all-parameter theorems; the hand proofs, primary-cited acyclicity criterion (with its domain-size/normalization qualification), basis-relative Hilbert–Schmidt no-go, W9-H cooperative isolation and effective-sample limits, W9-I manual correspondence, and all `[O]` items remain as recorded in §§0–6 above and in `SYNTHESIS_WAVE9.md` §6 and `W9_AUDIT_FIXES.md` §6. Overall program not completed; no physical/quantum-gravity/curvature/agency/selection/novelty claim.
- **Integration-pass artefacts.** This addendum was appended while writing `STATUS_WAVE9.md`, updating `ORCHESTRATION_LOG.md`, and updating `manuscript_causal_fabric.md` to Draft 0.9 (§18). No lane source, lab, Lean source, prior-wave file or official `run_eval/` file was edited; no commit; no staged files. Final post-synthesis verification is pending.
