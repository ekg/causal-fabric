# Wave-6 Independent Verification Report

*Independent verification of the Wave-6 computation-as-spacetime artifacts at repository HEAD `1b6ab0af018170554c33912a2906b02fef1a7bb2` (branch `main`), working tree including three Wave-6 correction lanes and Wave-6 notes/labs. Run 2027-01-02T03:19Z–03:33Z UTC. No commit; no staged files; this file is the only file authored by this verification pass.*

## 0. Orientation record (per `AGENTS.md` / `WAVE6_BRIEF.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md` being addressed.** This pass is not new research; it checks whether the Wave-6 apparatus faithfully supports the program's central question — what a complete causal fabric must have for sustained computation, with observable behavior, causal realization, and representation kept distinct. Specifically it tests whether the Wave-6 corrections (separate-process blinded protocol, name-free anonymous reconstruction, refreshed explorer, Lean carrier bridges/non-vacuous frontier, lab claims) hold up as *executable evidence* rather than prose.
2. **Alternatives, assumptions, and qualifications held open.** All Wave-6 scope qualifications are retained: finite laboratories and bounded searches; `[E]`/`[H]`/`[P]`/`[R]`/`[I]` evidence labels; no global clock, supplied geometry, lattice, dimension or physical/quantum-gravity/curvature/agency/novelty claim; low diameter is not dimension; finite windows do not prove infinite claims; exact arithmetic is checked only where the labs actually render it exact. The verification exercises documented commands rather than re-implementing every proof; its positive findings are therefore about artifact consistency, reproducibility, and stated claims, not about the truth of unformalized hand proofs.
3. **What counts as conceptual advance, boundary result, or failure here.** Advance (of this pass): every load-bearing correction/lab check reproduces, exact headline values match, Lean compiles and axiom-audits cleanly, and no old defective wording remains in living files. Boundary: findings that do not refute a claim but limit its use, namely cross-lane volatility of L1's full-file hash relative to R9's pinned snapshot and W6-E's byte-level witness nondeterminism. Failure: a documented command failing, a checker/tests not passing, a results/claims mismatch, an axiom violation/missing import, a stale/incorrect headline claim in a living file, or a hidden untracked symlink. One induced R9 test failure and one non-deterministic producer were found and are reported below rather than repaired.
4. **How this avoids proxy progress.** Command counts, test counts, module counts, probe counts, and hashes below are verification coverage and auditability only. They are not counted as progress on the central question; the synthesis judgment remains W6-J's. This report explicitly separates "ran/passed" from "conceptually established".
5. **Unresolved questions and redirection.** R9's freshness dependence on L1's volatile full-file hash and W6-E's non-deterministic witness serialization are open infrastructure issues that should be fixed before any later cycle treats CI/test freshness or byte hashes as evidence. W6-J's still-open frontiers (e.g. conflict-robust `GA^{∀∞∃}`, intrinsic geometry, unified CTX/CNS) are unchanged. Because verification itself re-executed documented producers, some run-specific artifacts were rewritten; exact hash transitions are recorded in §3 so later reviewers can distinguish reproducibility from documentation drift.

## 1. Environment

| Item | Value |
|---|---|
| Working directory | `/home/erikg/causal-fabric` |
| Git HEAD | `1b6ab0af018170554c33912a2906b02fef1a7bb2` (`main`, "Wave 5 synthesis and manuscript 0.5") |
| Python | 3.12.3 |
| Node | v26.13.1 |
| pytest | 9.0.2 |
| Lean / Lake | Lean 4.37.1 (`6be762c4573d467cf3159beda61a8e74cc269a36`), Lake 5.0.0-src+6be762c |
| Verification UTC window | 2027-01-02T03:19Z–03:33Z |
| Staged files | none (`git diff --cached --check` exit 0; no `git add`) |

Pre-run hashes of all load-bearing result/artifact files were recorded (and copied to `/tmp/w6_prehashes*.txt`) before any producer or checker was executed; post-run values are compared in §3.

## 2. Per-lane command/result summary

| Lane | Command (from repo root unless noted) | RC | Result |
|---|---|---:|---|
| R4 | `python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py` | 0 | 17.42 s; 4 distinct subprocess PIDs; order/isolation true; `results.json` byte-identical (`61b20f05…`) |
| R4 | `python3 -m pytest -q experiments/computation_as_spacetime/wave4/R4_noports/tests/` | 0 | **14 passed** in 0.31 s (8 original + 6 protocol) |
| L1 | `python3 experiments/computation_as_spacetime/wave2/verify_all.py` | 0 | **PASS: 168/168 checks, 15/15 commands**, 18.333 s; `overall_ok=true`; canonical core digest `6fd41594…` |
| L1 | `python3 -m pytest -q experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/` | 0 | **3 passed** in 4.27 s |
| L1 | `python3 experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/test_name_free.py` | 0 | `{"ok": true, "tests": 3}` |
| R9 | `python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v` | **1** | **Ran 11; 8 passed, 3 failed** — all three solely from volatile L1 full-file hash (§4.3) |
| R9 | `node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs` | 0 | **421 exact checks passed** |
| R9 | `python3 …/R9_explorer/generate_explorer.py --outdir /tmp/r9_fresh_check` | 0 | 218,799 bytes; differs from committed index only in the one `wave2_L1` sha256 field |
| Lean | `python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w6_verify.json` | 0 | **PASS**, 127.41 s; 20 modules; 1795 constants / 1069 theorems; 826/826 probes; 0 violations/missing imports |
| W6-A | `python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/experiment.py` | 0 | 101.43 s; `results.json` hash unchanged `74169c93…` |
| W6-A | `python3 …/W6_A_operational_premium/independent_check.py` | 0 | **174 checks, failures `[]`, ok true**, 20.53 s |
| W6-A | `python3 …/W6_A_operational_premium/r12_strict_recheck.py` | 0 | 3.48 s; `matches_R12_committed=true`; R3 72/576, R4 24/256, premium 0 |
| W6-A | `python3 -m pytest -q …/W6_A_operational_premium/tests/` | 0 | **7 passed** in 113.41 s (README had said tests not run in that pass) |
| W6-B | `cd …/W6_B_cofinal_accumulation && python3 w6b_cofinal.py` | 0 | 0.05 s; `all_checks_pass: True`; hash unchanged `c58a85cb…`; `.sha256` matches |
| W6-B | `cd …/W6_B_cofinal_accumulation && python3 -m unittest discover -s tests -v` | 0 | **10 tests OK** (0.069 s) |
| W6-C | `python3 …/W6_C_uniform_geometry/w6c_uniform_geometry.py` | 0 | 0.53 s; producer reports 34 independent checks `all_passed=True`; hash unchanged `185f7076…` |
| W6-C | `python3 -m unittest …/W6_C_uniform_geometry/tests/test_w6c_uniform_geometry.py -v` | 0 | **13 tests OK** (0.582 s) |
| W6-D | `cd …/W6_D_conflict_generativity && python3 w6d_lab.py` | 0 | 0.09 s; hash unchanged `e4b1e60e…` |
| W6-D | `cd …/W6_D_conflict_generativity && python3 -m unittest discover -s tests -v` | 0 | **11 tests OK** (0.040 s) |
| W6-E | `cd …/W6_E_minimum_base && python3 check_results.py` | 0 | **INDEPENDENT CHECK PASSED** (0.11 s); passes on both nondeterministic variants tested |
| W6-E | `cd …/W6_E_minimum_base && python3 -m unittest -v test_minimum_base.py` | 0 | **9 tests OK** (3.239 s) |
| W6-E | `cd …/W6_E_minimum_base && python3 minimum_base.py` (twice) | 0 | 2.57 s; **byte-nondeterministic** witness fields; see §4.5 |
| W6-F | `python3 …/W6_F_nonextensive/experiment.py` | 0 | 0.14 s; hash unchanged `52d26c25…` |
| W6-F | `python3 …/W6_F_nonextensive/check.py` | 0 | **CHECK OK** (0.13 s); parity (0,2,3), Mermin (0,4,6), BW (`1`, `5/8`) |
| W6-F | `python3 -m unittest …/W6_F_nonextensive/tests/test_w6_f.py -v` | 0 | **8 tests OK** (0.244 s) |
| W6-G | `cd …/W6_G_blinded_unseen && python3 -I independent_verify.py run_eval` | 0 | 1.30 s; `ok=true`, `failures=[]`; only pre-registered S1 slope-diff band false (`0.17747 > 0.15`) |
| W6-G | `cd …/W6_G_blinded_unseen && python3 -m unittest discover -s tests -v` | 0 | **6 tests OK** (5.898 s) |
| Global | `git diff --check` / `git diff --cached --check` | 0 / 0 | no whitespace errors |
| Global | targeted greps + `claims.tsv` blob comparison + symlink scan | 0 | clean; see §6 |

## 3. Hash and determinism record (before → after verification)

| Artifact | Pre-run SHA-256 | Post-run SHA-256 | Interpretation |
|---|---|---|---|
| R4 `results.json` | `61b20f05…` | `61b20f05…` | **byte-identical** (deterministic) |
| R4 `protocol_artifacts/predictions.json` | `f51f0650…` | `f51f0650…` | **byte-identical** (deterministic bundle) |
| R4 `PREREGISTRATION.md` | `8db1118c…` | `8db1118c…` | preserved; matches correction note |
| R4 `protocol_log.json` | `a3327044…` | `78f258af…` | run-specific PIDs/timestamps rewritten by requested run |
| R4 `commitment.json` | `02e55a73…` | `ed7bc258…` | run-specific commitment timestamp; commits to same predictions bundle `f51f0650…` |
| R4 `evaluation_attestation.json` | `e94d9f74…` | `5fd7c4ed…` | run-specific PID/timestamps; `verified=true` |
| L1 `results.json` (full file) | `f0a21cfa…` | `bcd44ba5…` | volatile `runtime_seconds`/`generated_utc` only; **canonical core digest unchanged `6fd41594…`** |
| L1 `verification_summary.json` | `f29630bb…` | `2d2b9215…` | regenerated by `verify_all.py` (elapsed time / recorded hashes) |
| L1 fabrics (5 files) | note hashes | identical | all five match correction-note hashes |
| R9 `index.html` | `057ff50b…` | `057ff50b…` | untouched by verification (not regenerated in place) |
| W6-A `results.json` | `74169c93…` | `74169c93…` | **byte-identical** over 101 s rerun |
| W6-B `results.json` / `.sha256` | `c58a85cb…` / `977f25fc…` | same / same | **byte-identical**; recorded hash matches |
| W6-C `results.json` | `185f7076…` | `185f7076…` | **byte-identical** |
| W6-D `results.json` | `e4b1e60e…` | `e4b1e60e…` | **byte-identical** |
| W6-E `results.json` | `fa46eceb…` | `c2138a64…` | **NOT reproducible bytewise**: two reruns gave `3cc753d1…`, then `c2138a64…`; differences only in certificate witness/order (§4.5). Original pre-verification bytes were overwritten by the requested producer run and are not recoverable from git (untracked). |
| W6-F `results.json` | `52d26c25…` | `52d26c25…` | **byte-identical** |
| W6-G `run_eval/verification.json` | `68c51118…` | `eeb439ce…` | rewritten with new `verified_utc`; `ok=true` |
| W6-G other `run_eval` files | prereg `2fb06f40…`, public `823ae017…`, truth `2f5fb6aa…`, predictions `2692f7fa…`, evaluation `4976af5f…`, protocol_log `27655191…`, commitments `a703cbc7…`/`bd2bc238…` | all unchanged | official run artifacts preserved |

`verify_all.py` also re-executed Wave-2 lane commands whose tracked outputs were byte-identical (no git status change): L2/L4/L5/L6/L8 `results.json`, L7 SVGs, and the five L1 fabrics.

## 4. Lane details

### 4.1 R4 — separate-process fix (Wave-4 R4 + `R4_PROTOCOL_CORRECTION.md`)

- `run_experiment.py` exit 0; output reported `commitment predictions_sha256=f51f0650… verified=True`, `distinct subprocess PIDs={'generate': 710456, 'predict_main_noports': 710521, 'predict_ordered_reference': 710583, 'evaluate': 710653}` `distinct=True`, `order_checks_passed=True`, `isolation_passed=True`, `results_sha256=61b20f05…`.
- Independent re-parse of `protocol_log.json` (44/44 assertions passed; then 16/16 schema-key assertions):
  - Stage sequence `generate → predict(main) → predict(ordered) → commit → reveal → evaluate`; 4 subprocess stages with 4 distinct PIDs equal to their Popen PIDs; all return codes 0; monotonic timestamps; every boolean in `order_checks` true.
  - `results.json` SHA-256 and size (`1,470,107` bytes) in the log equal the actual file; all logged source hashes equal current source files.
  - Sandboxes: main 2631 files = `observer.py` + 2630 public JSON; ordered 1513 = `observer_ordered.py` + 1512 public JSON; top-level entries only observer module + `public_inputs`; zero schema violations/forbidden names; no private path in argv/env/cwd; private dir not inside sandbox; runner harness outside both sandboxes (`inside_sandbox=false`); `python_isolated_flag=true`; runtime input digest equals orchestrator pre-run digest; module copies inside sandbox with matching hashes.
  - Commitment: `commitment.json` commits to predictions bundle `f51f0650…`, size 515,384; commitment mtime `03:19:15.835963Z` precedes evaluator launch `03:19:15.833…`/reported start `03:19:15.882649Z` (evidenced by `commitment_mtime_before_process_start=true`); evaluator attestation `verified=true`, `hash_match=true`, `size_match=true`, `verification_completed_before_truth_read=true`, `truth_read=true`; verification completed `03:19:15.888477Z` before truth read completed `03:19:15.900632Z`.
  - Unchanged frozen files: `generator.py 92fab92c…`, `observer.py af7f626c…`, `observer_ordered.py d5e46f7e…`, `evaluator.py 65a6b854…`; orchestrator `run_experiment.py 57bb5ed7…`, `dataset_spec.py 6c964e11…`, `stage_generate.py 0034348a…`, `observer_sandbox_runner.py 4290dfd4…`, `stage_evaluate.py 4e72531a…` all equal logged hashes.
  - Orchestrator imports only stdlib + `dataset_spec` (no in-process `generator`/`observer`/`evaluator` imports); observer runner imports only stdlib/observer.
- **Pass.** Note: `R4_noports/README.md:90` and `R4_PROTOCOL_CORRECTION.md` quote PIDs/commitment hashes from the earlier recorded `02:51` run; after this verification run the persisted `protocol_log.json` has new PIDs/timestamps. Deterministic `results.json` and predictions bundle are unchanged, so this is documentation drift for run-specific fields, not a protocol failure.

### 4.2 L1 — name-free correction (Wave-2 L1)

- `verify_all.py`: `PASS: 168/168 checks, 15/15 commands, 18.333s`; exit 0; `overall_ok=true`; expected L1 core digest `6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd` recorded and matched.
- Independent recomputation of canonical digest (strip `runtime_seconds`, `generated_utc`; `json.dumps(sort_keys,separators=(',',':'))`; SHA-256) gave exactly `6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd`.
- Fabric hashes match correction note: `block_cnot bd1afa00…`, `life 2e5ba74a…`, `radius4_1d_template df8f0cca…`, `rule110 2a82e56f…`, `rule90 47502500…`.
- Tests: pytest 3 passed; direct runner `{"ok": true, "tests": 3}` exit 0.
- Static AST/grep audit of the six selection/reconstruction functions (`analyze_fabric`, `overlap_and_dispatch`, `dimension_estimate`, `determinism_ring_structured`, `determinism_block_structured`, `determinism_forward_reverse`): zero generator-name string literals and zero `if`/comparison conditions on `name`. The only remaining `name` conditions in `run_experiment.py` are dict-comprehension summary loops at lines 1370–1375 over fabric labels by design. `name_free_structural_dispatch` in `results.json` records detectors `rule90/rule110/radius4 → ring_cycle`, `life → block_2d`, `block_cnot → generic_local`; thresholds `2/2/8/4/2`; H `8/8/8/7/8`; sample rank 1 for all five — matching the correction note's table.
- **Pass.** Full-file hash change `f0a21cfa… → bcd44ba5…` is solely volatile; canonical digest unchanged.

### 4.3 R9 — explorer (Wave-4 R9)

- `python3 -m unittest discover … -v`: **Ran 11, 8 passed, 3 failed** (exit 1):
  1. `test_committed_index_is_fresh_and_deterministic` — committed index embeds `wave2_L1` sha `f0a21cfa…`; current L1 full-file hash is `bcd44ba5…`.
  2. `test_embedded_data_equals_independent_build` — same one-field hash difference.
  3. `test_source_hashes_match_committed_json` — explicitly `'f0a21cfa…' != 'bcd44ba5…'` for `wave2_L1`.
- Root cause: `generate_explorer.py` hashes each source file's full bytes (`sha256_text(raw)`); L1 `results.json` contains volatile `runtime_seconds`/`generated_utc`, so **any rerun of L1 (including the required `verify_all.py`) invalidates the committed R9 source hash**. Pre-run, the committed index embedded `f0a21cfa…`, which equalled the then-current L1 full-file hash; freshness therefore held before verification and failed only as a consequence of the L1 rerun. No other difference exists between the committed index and freshly generated output (`diff`: one line only; fresh generation to `/tmp/r9_fresh_check/index.html` exit 0, 218,799 bytes; committed index 218,799 bytes).
- `node test_core.mjs`: **421 exact checks passed** (exit 0) — embedded data, pure core functions (star allocations/nerve, parity tensor ranks, BFS balls/live doubling), DOM-stub initialization all pass.
- Interactive structure on committed `index.html`: all eight panels present (`panel-ca`, `panel-fol`, `panel-gen`, `panel-con`, `panel-obs`, `panel-note`, `panel-tensor`, `panel-geo`); 8 `role="tabpanel"`, 9 `role="tab"`, 4 `<select>`, 2 `type="range"`, 30 `<button>`; controls include `tensor-m/mode/r/s`, `geo-carriers/center/radius`, `fol-*-buttons`, `gen-scalar-buttons`, `obs-sheet-buttons`.
- **Verdict: verification-induced failure** of 3/11 tests due to cross-lane hash volatility; the committed index was fresh pre-run and differs from fresh build only by that volatile hash. I did not regenerate `index.html` in place (scope: no source edits). Recommended remediation: either rerun `generate_explorer.py` after L1 runs, or hash L1's canonical core digest in R9. Note also that `W6_L1_NAME_FREE_CORRECTION.md` mentions R9 embedding the older `1de1d72…` snapshot; the W6 explorer lane regenerated R9 to `f0a21cfa…`, so the L1 note's remark is historical/partly stale.

### 4.4 Lean formalization (Wave-6 W6-I + prior modules)

`verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w6_verify.json` exit 0, wall 127.41 s, summary `PASS`:

- `passed=true`, `failures=[]`; toolchain `leanprover/lean4:v4.37.1`; project `proofs/lean_mathlib`, scope `proofs/lean/CausalFabric`.
- **20 modules** compiled in dependency order, all returncode 0, `error_count=0` everywhere, `sorry_warning=false` everywhere; includes new `CausalFabric.Bridge` and `CausalFabric.Integration`.
- Topology: `problems=[]`, dependency order includes all 20 modules; integration imports all other modules, `missing_imports=[]`, `audit_status=pass`.
- Axiom audit: `AXIOM_AUDIT_STATUS pass checked=1795 theorems=1069 violations=0`; allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; `print_axioms` requested 826, observed 826, missing 0, violations 0.
- Static scan: 20 files, `forbidden_hits=[]`, `advisory_hits=[]`.
- Nonvacuity witness declarations present and compiled/audited: `CausalFabric.LocalSystem.boundary_card_lower_multi`, `boundary_assignment_injective`, `single_output_injective_bits_le_one`, `ResourceWitnesses.twoCopy_frontier_witness` (two-copy `n=2`, boundary `{0,1}` exact, cardinality 2), `ResourceWitnesses.twoCopy_bridge_witness`, `twoCopy_no_downset_configFabric`, plus `Bridge.lean` carrier conversion theorems (`observer_le_eq_ancestor`, `downSet_iff_observer_lower`, `downset_forcing_iff_ancestor`, `global_iff_ruleCompatible`, `compatible_iff_global_and_sources`, `mem_backCone_ancestor`).
- README claims (`20 verified modules`, `1795 constants (1069 theorem constants)`, `826/826 public-theorem axiom probes`, zero violations) match exactly.
- **Pass.**

### 4.5 Wave-6 labs A–F

- **W6-A (premium):** producer reproduced hash `74169c93…` in 101.43 s. Independent checker: `{"checks": 174, "failures": [], "ok": true}`. R12 strict recheck exit 0 in 3.48 s; `matches_R12_committed=true`; strict R3 `72/576` feasible (all premium 0), R4-grid `24/256` (all premium 0). Pytest: **7 passed** (113.41 s). Spot values in `results.json` match README: composite family closed forms (`P_u=3m`, `T_u=6m`, `P_l=3m+3⌈m/2⌉`, `T_l=9m`, `Δ_peak=3⌈m/2⌉`, `Δ_total=3m`), every row `matches_claim=true`; star constant-map rows peak `=⌈√R⌉` for `R=1..10`; tensor witnesses `(9,9)` with join loss 19, `(18,18)`, `(36,9)`, all `ok=true`. **Pass.**
- **W6-B (cofinal):** producer exit 0, `all_checks_pass: True`, hash `c58a85cb…` equals recorded `results.json.sha256` and pre-run hash; **10 tests OK**. Finite-window artifacts present (E7 top jump `N=6`, family size 2; O2 `N=48`; 22-datum completions; separation rows consistent; 9 symbolic claims). **Pass.**
- **W6-C (uniform geometry):** producer exit 0, reports 34 independent checks `all_passed=True`; hash `185f7076…` unchanged; **13 tests OK**. Rule hashes match README: `f_rep 3f4c5776…`, hardened `h d46f0f9e…`. Carrier summary matches README table exactly: blow-up `N`/diam/ball-r2 — path 110/61/82-11, cycle 112/33/53-7, heap 110/29/82-11, torus 144/17/9, random 144/15/9; all `campaign_ok=true`, separators and doubling values as tabulated; nonlinear finite advantage `r_nonlin(8,4)=7<8`, `r_nonlin(8,5)=8<9`. **Pass.**
- **W6-D (conflict generativity):** producer exit 0, hash `e4b1e60e…` unchanged; **11 tests OK**. Spot values: 676 trees depth ≤3, 255 no-dead-end trees, greedy succeeds on all; 15 Bell-4 partitions; trace encoding checked to `n=10`; complement measures/checks present. **Pass.**
- **W6-E (minimum base):** `check_results.py` exits 0 (`INDEPENDENT CHECK PASSED`) and **9 tests OK**. **Finding:** producer `minimum_base.py` is **not byte-deterministic** despite README wording "deterministic output". Two consecutive runs produced `3cc753d1…` then `c2138a64…` (pre-run was `fa46eceb…`). Diff is confined to certificate `witness` example fields/list order: `witness_chain2/P_valid/derived_conflict_hereditary/witness` ordering `[x1,x2,y,left_upward]` vs `[x2,x1,y,left_upward]`; `witness_hub/P_valid/derived_conflict_hereditary/witness` `[r0,b1,e1,left_upward]` vs `[r1,r0,e0,left_upward]`. All other content is byte-equal (`equal ignoring witness fields: True`), and `check_results.py` passes on both variants. The nondeterminism is set-iteration ordering in witness example selection, not a claim/count error. **Semantic pass; byte-reproducibility failure.** The pre-verification untracked `results.json` (`fa46eceb…`) was overwritten by the requested producer run and cannot be restored from git.
- **W6-F (realization geometry / ALT-E-adjacent):** producer exit 0, hash `52d26c25…` unchanged; `check.py` exit 0 `CHECK OK`; **8 tests OK**. Values match note: parity triangle 0/8 sections, 6 forbidden events, separator max 2 vs face 3; Mermin square 0/512 sections, 24 forbidden events, separator max 4 vs face 6; BW `E_det1` `L=1`, max total-order deterministic `5/8` over 488 environments, gap `3/8`. **Pass.**

### 4.6 W6-G — blinded unseen universes

- Read `README.md`, `PREREGISTRATION.md` (SHA `2fb06f40…`), `run_eval/protocol_log.json`, `run_eval/evaluation/evaluation.json`, `run_eval/verification.json`.
- `python3 -I independent_verify.py run_eval`: exit 0 in 1.30 s; `ok=true`, `failures=[]`; every verifier check true except the pre-registered S1 sub-band `slope_median_diff_le_0.15` (`observed 0.177468…`), which matches the documented honest miss (2D median slope 1.85256 vs control 2.03003). `verification.json` rewritten with new `verified_utc`; all other `run_eval` artifacts unchanged (hashes in §3).
- Official protocol evidence from `protocol_log.json`: PIDs 692356 (generator), 692377 (observer), 692388 (invariance audit), 692392 (label-shuffle audit), 692396 (evaluator), all distinct; truth commitment `03:01:32.385535Z` → observer window `03:01:32.393879Z–03:01:32.753580Z` → audits complete `03:01:33.731290Z` → prereveal commitment `03:01:33.731310Z` → evaluator start `03:01:33.734896Z`; sandbox before observer exactly `["observer.py","public_fabrics.json"]`; private dir mode `0o0` during observer with probe `PermissionError`; observer imports `{json,math,os,sys}` only; invariance and label-shuffle predictions identical 144/144.
- Metrics match README/note: 144 examples; 3-way accuracy/balanced accuracy `1.0`; 1D-vs-2D `96/96`; negative-control recall `48/48` (`none`), false geometry `0/48`; m2 1D exactly 9, 2D in {11,12,13}, control mean 19.2924; naive exponent rule assigns 48/48 controls to `2D`; metadata baseline balanced accuracy 1/3. `prereg_all_checked_pass=false` solely for the S1 slope-difference miss; prereg P1 parenthetical `(48/48)` vs observed `96/96` is the documented drafting typo.
- `python3 -m unittest discover -s tests -v`: **6 tests OK** (exit 0). **Pass** (with preserved honest miss).

### 4.7 Other Wave-6 notes/lanes

- `W6-H_source_page_maps.md`: literature/page-map note with no executable lab/checker (source-locator work only); orientation present.
- `W6-I_formal_bridge.md`: Lean bridge work; verified via the 20-module Lean verifier above. Its recorded scope conflict (no `Config.Fabric` namespace; hereditary arbitrary-subset `Fabric` vs parent-closed downsets) is documented and matches `Bridge.lean`'s `toConfigFabric` / `no_downset_configFabric_of_parent` and `twoCopy_no_downset_configFabric`.
- `W6-J_fresh_synthesis.md`: fresh synthesis exists (249 lines) with orientation, §§1–5 answering what was learned / emerged vs assumed / presentation-survival / single-object question / what would change understanding, and a concrete next-cycle reformulation ("behavior-indexed realization fibers"; next load-bearing question `GA^{∀∞∃}`). It also records the T11 arithmetic erratum and other stale/overstated prose.
- `W6_EXPLORER_TENSOR_GEOMETRY.md`: companion to the R9 extension; verified through R9 checks above.
- Correction notes `R4_PROTOCOL_CORRECTION.md`, `W6_L1_NAME_FREE_CORRECTION.md`, `W6_CONSISTENCY_CORRECTIONS.md`: each carries the required orientation record.

## 5. Claim spot-audit

| Claim / source | Independent check | Outcome |
|---|---|---|
| R4 `results.json` unchanged through separate-process pipeline | SHA-256 before/after + log cross-check | match `61b20f05…`; size 1,470,107; log hash equals file; committed predictions `f51f0650…` |
| R4 pre-reveal ordering/isolation | 44 protocol invariants + 6 new pytest tests + 8 legacy tests | all pass |
| L1 name-free structural dispatch | AST audit + dynamic `test_name_free.py` + `verify_all.py` | no name-conditioned branch in selection path; digest `6fd41594…`; 168/168 checks |
| R9 interactive panels/data | Node 421 checks + panel/DOM inventory | 8 panels/tabpanels, controls present, core passes; 3 unittest failures hash-induced (§4.3) |
| Lean frontier nonvacuity | Build + axiom audit + source inspection | `boundary_card_lower_multi`, `twoCopy_frontier_witness` compile; 1795/1069/826 stats; 0 violations |
| W6-A unbounded premium closed forms | `independent_check.py` 174 checks + results inspection | `P_u=3m`, `P_l=3m+3⌈m/2⌉`, `T_l=9m`, `Δ_peak=3⌈m/2⌉ → ∞`; R34 `3/3`; star lift premium 0; strict R12 recheck matches |
| W6-C carrier/nonlinear table | Producer 34 checks + 13 tests + results summary | all table entries match; `f_rep`/`h` hashes match; NR (16,256,6)/(15,256,5) independently confirmed; Guruswami GV/Singleton p. 1 and MDS-growing-alphabet p. 2 confirmed via primary PDF fetch; Malament 1977 JMP 18(7):1399–1404 bibliographic data confirmed via web search |
| W6-F Baumeler–Wolf witness | Primary fetch of arXiv HTML v2 + lab check.py/tests | Eq. (97) matrix matches transcription entrywise; Eq. (98) map matches all 8 columns; Example 4 3/4 predefined-order bound confirmed; lab 488-env max 5/8, gap 3/8. (PDF v2 numbers the deterministic map as Eq. (13); the note cites the arXiv HTML numbering Eq. (97)/(98), which verified.) |
| W6-G blinding/commitments/metrics | `independent_verify.py` + protocol log + evaluation + 6 tests | all A1–A6 audits pass; 144/144; 96/96; 48/48; one preserved S1 miss `0.17747 > 0.15` |
| Corrected two-state erasure witness (T8) | Exact enumeration | `{00,10}→[0,0]`, `{01,11}→[1,1]` collide; old `{00,11}→[0,1]`, `{01,10}→[1,0]` are injective; T8 lists old pairs only as erratum |
| T8 occurrence formula | Grep manuscript/T8 | manuscript uses `e occurs iff ∃C∈𝒞 with e∈C`; singleton wording only qualified hereditary statement; old formula appears only quoted inside `W6_CONSISTENCY_CORRECTIONS.md` |
| Singleton/MDS wording | Grep manuscript/SYNTHESIS_WAVE5/T13 | living text states Singleton bound true, asymptotic tightness/O(1)/fixed-alphabet MDS false, MDS needs growing alphabet; old "Singleton … false" only quoted in correction note |
| T11 arithmetic erratum (W6-J; concurrent T11 §8 addendum) | Exact enumeration `min{p+q:pq≥R}` for `R=1..20` | `2⌈√R⌉` differs from true minimum at R∈{2,5,6,10,11,12,17–20} (first at R=2: 3<4), confirming W6-J §6.2 item 1; `⌈2√R⌉` matches throughout. The old formula remains in the preserved §§0–7 of `notes/computation_as_spacetime/wave5/T11_operational_factorization_premium.md`; a concurrent external addendum §8 (mtime 03:32, not authored by this verification pass) was appended during verification and states the correction. Manuscript quotes only the correct peak bound `Δ≤R−⌈√R⌉`. |
| W6-E independent witness checker | `check_results.py` on two different producer outputs | passes both; semantic content equal ignoring witness fields |
| W6-D census/trace/normal form | results inspection + 11 tests | 676/255 trees, 15 partitions, trace `n=10`; all pass |

## 6. Global consistency checks

- `git diff --check` → exit 0; `git diff --cached --check` → exit 0; no whitespace errors; no staged files (`git diff --cached --stat` empty).
- **Old defective wording greps** (over `manuscript_causal_fabric.md`, Wave-2 T8, Wave-5 SYNTHESIS/T13/T11, and Wave-6 notes/labs):
  - T8 occurrence singleton formula: absent from living manuscript/T8; only quoted as old wording in the correction note.
  - Old erasure pairs `{00,11}/{01,10}`: only in T8's explicit erratum parenthesis.
  - `Singleton … false` / tightness wording: corrected everywhere in living files; old sentence only quoted in the correction note.
  - T11 `2⌈√R⌉` arithmetic: still present in preserved §§0–7 of the Wave-5 T11 note; a concurrent external §8 addendum (appended at 03:32 during this verification, not by this pass) explicitly corrects it; manuscript does not state it. The addendum cites `W6_CORRECTIONS_T11_T13.md`, which is absent from `notes/computation_as_spacetime/wave6/` at the end of verification (dangling reference).
  - L1 name-conditioned dispatch (`name in ("rule90","rule110")`, `name == "life"`, etc.): only quoted in `W6_L1_NAME_FREE_CORRECTION.md`; no code occurrence in `experiments/computation_as_spacetime/wave2/`.
- **Root historical `claims.tsv`:** tracked file `./claims.tsv` worktree blob `2415780a4590b2027608d076df378317d20730f8` equals `HEAD:claims.tsv`; no tracked `claims.tsv` anywhere appears in `git status`.
- **Symlinks:** `find` over repo reports exactly one symlink: `proofs/lean_mathlib/.lake/packages/batteries/docs/README.md → ../README.md`, which is gitignored (`proofs/lean_mathlib/.gitignore: .lake/`), untracked, pre-existing dependency metadata (Dec 28), and not in any deliverable directory. No symlinks in `experiments/computation_as_spacetime/wave6`, `notes/computation_as_spacetime/wave6`, Wave-2 L1, R4 or R9; no untracked symlinks from `git ls-files --others --exclude-standard`.
- **Git status summary:** the working tree was modified by a **concurrent external integration process** during this verification. At the start: 23 modified tracked paths + 11 untracked paths. At the 03:33 UTC snapshot: **25 modified tracked paths** (the initial 23 plus `notes/computation_as_spacetime/wave5/T11_operational_factorization_premium.md` and `notes/computation_as_spacetime/wave5/STATUS_WAVE5.md`, both modified externally at ~03:32–03:34) + 11 untracked paths (82 files, plus this new note and the externally created `ADVERSARIAL_REVIEW_WAVE6.md` inside the untracked `notes/computation_as_spacetime/wave6/` directory); `T13_uniform_geometry_task_forcing.md`, `SYNTHESIS_WAVE5.md`, `manuscript_causal_fabric.md` and `W6-A_operational_premium.md` were also re-touched concurrently. All 25 modified files are working-tree changes delivered by the Wave-6 lanes and concurrent integration; this verification pass authored only `VERIFICATION_WAVE6.md` and made no source edits. No tracked `claims.tsv` modification; no staged files.
- **Orientation check (`AGENTS.md` / `WAVE6_BRIEF.md`):** all eleven main Wave-6 notes (`W6-A` … `W6-J`, `W6_EXPLORER_TENSOR_GEOMETRY`) contain orientation material covering the conceptual question, alternatives/assumptions, advance/boundary/failure, proxy-progress caution, and unresolved items. `W6-I` does not use the word "proxy" but explicitly states that counts measure verification coverage only and the conceptual test is the multi-output frontier; that satisfies the substantive requirement. The three correction notes also carry orientation records. `W6-J_fresh_synthesis.md` is present and is a genuine fresh synthesis (not a checklist): it states what has been learned, what emerged vs was assumed, which results survive re-presentation, that no single ontology is justified, proposes behavior-indexed realization fibers as compression, and names the next cycle's single load-bearing reformulation.

## 7. Findings, failures, and residual limitations

**Reported failures (not repaired, per scope):**

1. **R9 explorer unittest: 3/11 fail after L1 rerun** (`test_committed_index_is_fresh_and_deterministic`, `test_embedded_data_equals_independent_build`, `test_source_hashes_match_committed_json`). Cause: R9 pins L1's full-file SHA-256 including volatile `runtime_seconds`/`generated_utc`; the required `verify_all.py` rerun changed L1's full-file hash `f0a21cfa… → bcd44ba5…`. Pre-run the committed index was fresh; fresh generation differs from committed index only in that one hash field; Node core 421 checks pass; all panels/controls present. Remediation (not performed here): rerun `generate_explorer.py` after L1, or anchor the source hash on L1's canonical core digest.
2. **W6-E producer is byte-nondeterministic**, contradicting its README "deterministic output": witness example lists/selection vary across runs via set-iteration ordering (`3cc753d1…` vs `c2138a64…`; pre-run `fa46eceb…`). All non-witness content is equal and the independent checker passes on both; but the `results.json` hash is not reproducible. The pre-verification untracked `results.json` bytes were overwritten by the requested producer run and cannot be recovered from git.
3. **Run-specific artifacts rewritten by verification:** R4 `protocol_log.json`/`commitment.json`/`evaluation_attestation.json`, L1 `results.json`/`verification_summary.json`, W6-G `run_eval/verification.json`, and W6-E `results.json`. Deterministic artifacts remain byte-identical where applicable (R4 `results.json`/predictions, L1 canonical core, W6-A/B/C/D/F). Documentation quoting earlier PIDs/commitment hashes (R4 README/correction note) is a historical run record, now different from the live log; deterministic claims are unaffected.

**Non-blocking observations:**

- **Concurrent external edits during verification.** At 03:32–03:34 UTC (while this report was being finalized) another process appended `§8 Wave-6 correction/addendum (W6-A)` to `notes/computation_as_spacetime/wave5/T11_operational_factorization_premium.md` (+49 lines, making it a new modified tracked file), appended `§9 Wave-6 correction/addendum (W6-C)` to `notes/computation_as_spacetime/wave5/T13_uniform_geometry_task_forcing.md` (+47/−2 relative to HEAD), touched `notes/computation_as_spacetime/wave6/W6-A_operational_premium.md`, modified `STATUS_WAVE5.md`/`SYNTHESIS_WAVE5.md`/`manuscript_causal_fabric.md`, and created `notes/computation_as_spacetime/wave6/ADVERSARIAL_REVIEW_WAVE6.md`. These are outside this pass. Both addenda cite `W6_CORRECTIONS_T11_T13.md`, which does not exist under `notes/computation_as_spacetime/wave6/` at the end of verification; `W6-J_fresh_synthesis.md` §6.2 still says "No prior file was edited" for T11, now stale relative to the addendum. `git diff --check` remains exit 0 after these edits. Executable verification was completed before these late prose/concurrent changes; the addenda's prose was read but not independently re-audited clause-by-clause.
- W6-A README states its pytest suite "was not run in this pass"; this verification ran it: 7 passed.
- W6-J's Lean snapshot cites the earlier 19-module/1725-constant/1012-theorem/781-probe snapshot; the current verifier reports 20 modules/1795/1069/826 because Wave-6 `Bridge.lean` was added after that snapshot. W6-J explicitly labels it a snapshot not re-run.
- W6-G's `verification.json` `ok=true` with one false subcheck (`slope_median_diff_le_0.15`) matches the documented honest S1 miss; no hidden repair occurred. The prereg P1 parenthetical `(48/48)` vs observed `96/96` is the documented drafting typo.
- `verify_all.py` re-executed dependency commands and rewrote mtimes only for byte-identical tracked Wave-2 outputs; no unexpected git status changes.

**Residual limitations of this verification:**

- Verification did not re-prove every hand theorem in the notes; it checked executable claims, checkers/tests, Lean compilation/axioms, exact arithmetic spot checks, and internal consistency. Symbolic infinite claims (W6-B, W6-C, W6-D) remain hand proofs and are not machine-checked; only finite windows/constructions were re-executed.
- External-source verification was targeted, not exhaustive: primary checks were made for Baumeler–Wolf Eq. (97)/(98) + Example 4, Guruswami GV/Singleton/MDS statements, Nordström–Robinson parameters, and Malament 1977 bibliographic pages. Other Wave-6 source page-map claims (W6-H) were not independently re-fetched page-by-page.
- The R4 isolation claim remains process/directory/argv hygiene on one machine with a local SHA-256 commitment and filesystem mtime ordering, not OS-level confinement or third-party timestamping; an observer could probe guessed absolute paths. That matches the stated limits.
- W6-E's non-determinism and the R9 volatile-hash coupling should be fixed before tests/hashes are used as reproducibility gates in later cycles.

## 8. File manifest

- **Added by this pass:** `notes/computation_as_spacetime/wave6/VERIFICATION_WAVE6.md` (this file).
- **No research/lab source file edited by this pass; no commit; no staged files.**
- **Rewritten by executing the assigned documented commands** (hashes in §3): `experiments/computation_as_spacetime/wave4/R4_noports/protocol_log.json`, `protocol_artifacts/commitment.json`, `protocol_artifacts/evaluation_attestation.json` (and byte-identical `results.json`/`predictions.json`); `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json`, `experiments/computation_as_spacetime/wave2/verification_summary.json`; `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/results.json`; `experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/run_eval/verification.json`.
- Temporary verification outputs: `/tmp/cf_verify_w6_verify.json`, `/tmp/cf_verify_w6_verify.log`, `/tmp/r9_fresh_check/`, `/tmp/w6e_run1.json`, `/tmp/w6e_run2.json`, `/tmp/w6_prehashes*.txt`, `/tmp/w6_finalhashes.txt`.
- **Concurrent modifications observed but not made by this pass:** `notes/computation_as_spacetime/wave5/T11_operational_factorization_premium.md` (new §8 addendum, 03:32 UTC), `notes/computation_as_spacetime/wave5/T13_uniform_geometry_task_forcing.md` (new §9 addendum, 03:32 UTC), `notes/computation_as_spacetime/wave5/STATUS_WAVE5.md`, `notes/computation_as_spacetime/wave5/SYNTHESIS_WAVE5.md`, `manuscript_causal_fabric.md`, `notes/computation_as_spacetime/wave6/W6-A_operational_premium.md` (03:32–03:34 UTC), and new file `notes/computation_as_spacetime/wave6/ADVERSARIAL_REVIEW_WAVE6.md`.
