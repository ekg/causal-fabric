# Wave-7 Audit Fixes — adversarial-review corrections applied

*Post-review correction pass at `/home/erikg/causal-fabric`, 2027-01-02. Read `DIRECTION.md` in full first, then `notes/computation_as_spacetime/wave7/WAVE7_BRIEF.md`, `ADVERSARIAL_REVIEW_WAVE7.md`, `VERIFICATION_WAVE7.md`, and the targeted Wave-7 notes/labs. Edited only Wave-7 notes/labs and wrote this new note; no commit; no staged files; official W7-H `run_eval` artifacts were not modified or rerun.*

**Evidence labels.** **[D]** definition/proof/derivation; **[C]** exact finite command/output or hash observed in this pass; **[H]** historical record/review finding; **[O]** residual limitation.

## 0. Orientation record (`AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md` being addressed.** `DIRECTION.md` asks what sustained generative computation requires of a causal fabric and insists on separating observable behavior/interventions, causal realization, and geometric representation, with every claim naming its declared class and scope. This correction pass asks a rigor question: do the Wave-7 artifacts state their exact results at the declared scope without claiming more than their hypotheses/witnesses establish? The adversarial review identified eight places where a statement, proof, definition, scope qualification, or artifact description outran the finite/lab evidence.
2. **Alternative explanations / assumptions held open.** The corrections do not change the competing Wave-7 carriers (realization fibers, ULRF rewriting, convex realization data, PES/event structures, chromatic protocol complexes, async distributed systems, coding graphs, causal sets). They preserve each lane's declared class, cost convention, observation map, encoding and finite/asymptotic boundary; they do not collapse the carriers or replace one with another.
3. **What counts as advance, boundary, or failure for this pass.** Advance: a repaired conditional theorem and explicit counterexample that make the W7-D tensor claim truth-conditionally exact, plus repaired proof/scope statements in W7-A/B/C/G/H/J that survive adversarial reading. Boundary: the exact `S` counterexample (general tensor submultiplicativity false; `S⊗S` empty-fiber), the W7-H timestamp-only verification hash drift, and the absent process-matrix bridge in W7-C. Failure would be silently retaining an unconditional false statement, weakening a theorem without recording it, editing official hashed artifacts, or presenting documentation changes as new scientific progress.
4. **Avoiding proxy progress.** No theorem/test/check count is treated as progress on the central question; the checks below are audit corroboration only. The load-bearing outcome is that every repaired statement is now scoped to the exact hypotheses and explicit witnesses, and the historical refuted/qualified claims are preserved in the notes and `SYNTHESIS_WAVE7.md`.
5. **Unresolved / redirection.** All prior Wave-7 open gaps remain open (ULRF verified positive table, organized/interactional generativity criterion, intrinsic geometry forcing, common CTX/CNS obstruction theory, ALT-E, general minimum-base uniqueness, exact coding regimes, tensor-power optima, asymptotic premium ratio). This pass redirects nothing and claims no completion.

## 1. Summary of corrections

| ID | Lane | Correction applied | Files changed | Status |
|---|---|---|---|---|
| **F1** | W7-D | Removed false unconditional tensor submultiplicativity and its reachable-set-product proof; replaced by strictly conditional Proposition 3 under exact synchronization `R_{S⊗T}=R_S×R_T`, explicit common-stutter sufficient condition, metric-wise Corollary 3.1; recorded exact `S` counterexample (`S⊗S` unreachable residuals/empty realization fiber; naive product witness fails exact projection at 2 pairs); kept R34 tensor-square witnesses separate/directly verified; updated lab/results/tests/README | `W7-D_operational_premium_asymptotics.md`; `w7d_lib.py`, `experiment.py`, `independent_check.py`, `tests/test_w7d.py`, `README.md`, `results.json` | Done |
| **F2** | W7-D | Repaired Theorem 2 proof: inert components have `A_i=∅`, `R_Q=∅`; declared guard quantifies only over `i∈parts[a]⊆{0,1}`; boxes gain singleton factor; separated all-shared corollary argument (`R_Q=A`) | `W7-D_operational_premium_asymptotics.md` | Done |
| **F3** | W7-B | Defined `Obs_view,R` as set/deduplicated rooted views and `R`-view-local as duplication-invariant/`N`-blind predicates on that set (no multiset or `|V|`); kept `K4/Q3` and matched-`N` witnesses | `W7-B_realization_fibers_nonforcing.md` | Done |
| **F4** | W7-C | Retitled/qualified Theorem 5 no-gos: (1) feasibility in the W6-F realization-datum/Boolean-support lift, not full process-matrix CNS; (2) declared two-lab finite-dimensional process class; stated absent transfer bridge throughout note and README | `W7-C_ctxt_cns_or_alt_e.md`; `W7_C_realization_galois/README.md` | Done |
| **F5** | W7-G | Amended Theorem 3.3 to "at most one external neighbour" (exactly one for `f=2`); proof handles `e∈{0,1}`; added Corollary 3.3a covering `B'_f` for all `f≥2` (unported deleted `n=f−1≥2`, `b=1` for `f≥3`); `n=16` campaigns unchanged | `W7-G_coding_hardening.md` | Done |
| **F6** | W7-H | Clarified `truth_commitment.json` is true pre-observer commitment and `prereveal_commitment.json` is post-salt-reveal/pre-evaluator prediction commitment (not a leak); qualified verifier as reusing `generator.py` (recomputation/observer/protocol audit, not generator reconstruction); documented timestamp-only verification hashes `5727d180…` vs `657c0242…`; official `run_eval` untouched | `W7-H_blinded_round2.md`; `W7_H_blinded_round2/README.md`; `independent_verify.py` (docstring only) | Done |
| **F7** | W7-A | Fixed C4 stage-`n` indexing to `K(T_n)=K(p↾n)+O(1)` in its stated stage indexing; D3 clarifies one-bit shift to W6-D indexing; rates unchanged (`ι=1`) | `W7-A_ulrf_generativity.md` | Done |
| **F8** | W7-J | Removed duplicate `## Part II` heading and stale "Part II placeholder" wording; no mathematical claim changed | `W7-J_fresh_alternative.md` | Done |

`SYNTHESIS_WAVE7.md` was updated throughout (summary, lane tables, presentation-survival section, §6.1 limits, new §6.2 audit-correction record, §8 hashes/validation/residual risks) to reflect all corrections, the adversarial review, and the W7-H verification hash drift while preserving the non-completion statement and open `[O]` list.

## 2. Detailed corrections

### F1 — W7-D tensor Proposition 3 (actual mathematical error)

**Finding [H].** The original proof asserted that the reachable tuple set of the product spec is the product of the reachable pair sets, so product supports/transitions always yield a realization and the peak/total minima are submultiplicative. That is false: product actions are enabled only when both component actions are enabled, so reachable pairs are synchronized equal-length pairs, and products can have unreachable product residuals (whence empty realization fiber).

**Exact counterexample recorded [D,C].** `S` is the `k=2` all-shared spec with `Q={0,1}`, `A={a}`, `parts[a]={0,1}`, `m(0)=m(1)={a}`, `step(0,a)=1`, `step(1,a)=1`, constant outputs `(0,0)`, `q0=0`. `S` is strict-verified lossless with supports `X_0={0}`, `X_1={1}` in both components, initial tuple `(X_0,X_0)`, transitions `X_0 --a--> X_1`, `X_1 --a--> X_1` (2 reachable tuples, `join_loss=0`, profile `(2,2)`); the `(1,2)` lossless profile is also lab-verified, so `S` is zero-premium. `S⊗S` has `R=4` residuals `(0,0),(0,1),(1,0),(1,1)`, one product action `(a,a)`, all masks `{(a,a)}`, and every step to `(1,1)` (index 3). From `q0=(0,0)` only indices `{0,3}` are reachable; `(0,1)` and `(1,0)` (indices 1,2) are unreachable. Under exact projection a realizable spec must realize every residual by a reachable tuple, so `S⊗S` has empty realization fiber; `u_peak` of the empty fiber is undefined/`∞`, so the unrestricted inequality fails/ill-poses (`∞≤4`). The naive product witness from the `(2,2)` witness has 4 supports `X_i⊗Y_j` and 2 reachable tuples; `w7d_lib.verify(..., lossless=True)` rejects it with `exact_projection_fail_0_1`, `exact_projection_fail_0_2`, `exact_projection_fail_1_1`, `exact_projection_fail_1_2`, `lossy_fiber_1`, `lossy_fiber_2`, `projection*_fail_1/2` (`pairs=2`, `join_loss=2`).

**Replacement [D].** `W7-D` §4 now states:
- the counterexample above;
- **exact synchronization** of a realization pair (`R_{S⊗T}=R_S×R_T`), with a common always-enabled identity/stutter action implemented on local states as a sufficient condition;
- **Proposition 3** for exactly synchronized realizations: product profile `(n_0m_0,n_1m_1)`, losslessness preserved, peak/total inequalities for that profile;
- **Corollary 3.1**: metric-wise submultiplicativity only if exactly synchronized optimal witnesses exist for the relevant metric;
- **Proposition 4** unchanged in its strict non-multiplicativity statement, but no longer claiming general Prop. 3 upper bounds;
- R34 tensor-square witnesses `(9,9)/(18,18)/(36,9)` kept separate as directly strict-verified [C], with an added exact-synchronization pair-count check (`81=9·9`, `64=8·8`, `64=8·8`).

**Lab/results/tests updated [C].** `w7d_lib.tensor_witness` now derives the product action range from `s1.A`,`s2.A` (identical R34 behavior); `experiment.py` records `tensor_products.r34_tensor_square.general_submultiplicativity` (`status=false_as_unconditional_statement`, full counterexample, conditional hypothesis/statement), removes `submultiplicativity_proved`, and adds exact-synchronization flags for the three R34 witnesses. `independent_check.py` adds independent counterexample/reachability/naive-witness rejection and exact-sync checks (126 checks, 0 failures). `tests/test_w7d.py` adds `test_tensor_product_unrestricted_counterexample_and_sync` (7 pytest passed). README updated (7 tests; explicit tensor note).

**Results hash [C].** `W7_D_operational_premium/results.json` changed from `b0341e7b986326c309ff4c5c112ecbd5b30588fc7976050dda2ded9c2f74c5cf` (pre-correction) to `422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a` (post-correction, 16,589 bytes). The pre-correction hash remains only in the historical `VERIFICATION_WAVE7.md` and review records.

### F2 — W7-D Theorem 2 guard proof (proof error; theorem true)

Original proof used the unrestricted `k`-way intersection `⋂_{i<k} R^{(i)}` for inert components and claimed `R_Q=⋃_q m(q)`; under proper-subset participation `parts[a]⊆{0,1}`, an inert `i≥2` has `A_i=∅`, so `R_Q=∅` and the unrestricted intersection would be empty. The note now states: inert components have `A_i=∅` and `R^{(i)}_Q=∅`; the declared guard `a∈m(q) iff a∈R^{(i)}_{t_i}` for all `i∈parts[a]` involves only `i∈{0,1}`, so inert coordinates do not enter it; boxes gain a singleton factor. The all-shared embedding corollary separately retains the full-action argument (`A_i=A`, `R_Q=A`). No lab/theorem conclusion changed; the verifier already used the parts-restricted guard.

### F3 — W7-B `Obs_view,R` / `N`-blind behavior class

`W7-B` §2.1 now defines `Obs_view,R(r) := {∂_R(r,v):v∈V}` (set/deduplicated rooted views; multiplicities and `|V|` are not observed), and defines `R`-view-local behaviors as predicates on that set (equivalently duplication-invariant/`N`-blind predicates of `(∂_R(r,v))_{v∈V}`), e.g. `∀v P`, `∃v P`, or a declared function of the distinct-view set. A predicate depending on multiplicity or `|V|` is explicitly not `R`-view-local; if `|V|` is part of the task interface it must be declared as a separate budget coordinate. Theorem 2.2, Lemma 2.3, Corollary 2.5, §2.2/§7 wording updated accordingly. `K4/Q3` and matched-`N` (`K_{3,3}`/prism `N=6`, `Q3`/`M8` `N=8`) witnesses kept; W7-B `results.json` unchanged (`f7a922a7…`).

### F4 — W7-C Theorem 5 scope

`W7-C` Theorem 5(1) is retitled **"No sign-support-factorable complete invariant for feasibility in the W6-F realization-datum encoding of the Boolean/support probabilistic lift"**; `R_{1/2}`, `R_{3/2}` are explicitly W6-F realization data, not general process matrices, and the theorem states that no transfer bridge to full process-matrix CNS is constructed/supplied. Theorem 5(2) is qualified to the **declared two-lab finite-dimensional process class**, with the same bridge caveat for relating it to the W6-F feasibility encoding. The §0 orientation summary, §1 summary, §7 heading/consequence, §9 limits, §12 residual risks, and lab README carry the qualification. No finite witness/algebra changed; W7-C `results.json` unchanged (`ddb5b32e…`).

### F5 — W7-G Theorem 3.3 scope and `B'_f`

Theorem 3.3 now assumes **at most one external neighbour** per block vertex, with **exactly one** when `f=2` (so the `f=2` `n≥2` clause is available; `f≥3` allows unported vertices with none). Proof: for deleted `v` with `s=f−1`, `n≥(f−1)+e`, `e∈{0,1}`; `f≥3` gives `n≥f−1≥2` even for `e=0`, and `f=2` gives `e=1`, `n≥2`; hence `b=1,n≥2` and Rule C outputs `x_i`. Added **Corollary 3.3a**: `B'_f(G_n)` satisfies the amended hypothesis for every `f≥2` (for `f=2` pendants give exact one; for `f≥3` unported deleted vertices have `e=0`, `s=f−1`, `n=f−1≥2`, `b=1`), so Theorem 3.3 applies to `B'_f`. Construction 3.5 prose updated; `n=16` campaigns and all finite lab checks unchanged (`results.json` `0d811b28…`, producer 207/207, independent 507, 12 tests).

### F6 — W7-H commitment naming, verifier independence, verification hash drift

- **True pre-observer commitment [H,C]:** `run_eval/commitment/truth_commitment.json` (`created_utc=2027-01-02T05:05:56.821261Z`, SHA-256 `3787e6ef…`), persisted after generator and before observer start; contains the salt hash only (no salt).
- **Named `prereveal_commitment.json` [H,C]:** persisted at `05:05:59.483519Z`, **after** salt reveal `05:05:59.482235Z` and **before** evaluator start `05:05:59.484872Z` (SHA-256 `8fcc2bb0…`). It is a post-salt-reveal/pre-evaluator prediction commitment (prediction/public/truth hashes, salt/truth commitment hashes), not a pre-observer/pre-salt commitment and not a leak. Filename and format string `w7h_prereveal_commitment_v1` retained to avoid changing official hashed artifacts.
- **Verifier independence [H]:** `independent_verify.py` reuses the same `generator.py` for deterministic replay. Note, README and docstring now state that independence is limited to recomputation/observer/protocol auditing (fresh observer sandboxes, core feature/metric recomputation, hash/leak/ordering checks), **not** independent generator reconstruction.
- **`run_eval/verification.json` hash drift [H,C]:** two recorded byte states differ only in `verified_utc`: original `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c` (`verified_utc=2027-01-02T05:06:35.752782Z`), and timestamp-rewritten `657c0242868f3f354c0662a83a7814797f6a8373574e43821c43ab81a708d7f7` (`verified_utc=2027-01-02T05:11:10.210864Z`). Both have `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`. At the time of this correction pass the file in the tree hashes `5727d180…`; the adversarial/verification pass observed `657c0242…` after a verifier run. Documented in W7-H note/README and `SYNTHESIS_WAVE7.md`.
- Official `run_eval` files were not edited; all 11 `protocol_log.file_hashes` entries re-checked and match [C].

### F7 — W7-A C4 stage indexing

C4's stated stage-`n` type is `v_{b_1…b_n}` (n bits), so Theorem C4(2) now states `K(T_n)=K(p↾n)+O(1)` in the stated C4 stage indexing; equivalently under W6-D reindexing `T_{n+1}` determines `p↾(n+1)` with the same rate. D3 explains both indexings and the one-bit shift; proof updated from `p↾(n+1)` to `p↾n` (`K(T_n)≥n−O(1)`, `K(T_n)≤n+O(log n)`, `ι=1`). Rates unchanged; W7-A `results.json` unchanged (`8b5c926f…`).

### F8 — W7-J merge defect

Removed the duplicate `## Part II — Comparison with the Wave-6-J realization-fiber proposal` heading and replaced "ending at the `Part II` placeholder" with "ending before this Part II"; top-of-file pointer changed to `§II.0`. No mathematical claim or lab output changed; W7-J has no `results.json`; lab `ALL CHECKS PASSED` and 3 tests OK.

## 3. Validation commands and observed outputs [C]

All commands from `/home/erikg/causal-fabric` with explicit timeouts.

| Lane | Command | Observed |
|---|---|---|
| W7-D | `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py` | `{"all_checks_ok": true, "bytes": 16589, "sha256": "422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a", ...}` |
| W7-D | `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/independent_check.py` | `{"checks": 126, "failures": [], "ok": true}` |
| W7-D | `timeout 240 python3 -m pytest -q experiments/computation_as_spacetime/wave7/W7_D_operational_premium/tests/ -p no:cacheprovider` | `7 passed in 0.28s` |
| W7-A | `timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_A_ulrf_generativity/w7a_ulrf.py`; `timeout 120 python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_A_ulrf_generativity/tests -v` | `RESULTS_SHA256 8b5c926f…`, `ALL_CHECKS_PASS True`; `Ran 7 tests ... OK` |
| W7-B | `timeout 300 python3 experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py`; `timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/tests/test_w7b_realization_fibers.py -v` | `checks: 67/67`, `repair f=1 transitions: 40476`; `Ran 9 tests ... OK` |
| W7-C | `timeout 240 python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/experiment.py`; `timeout 180 python3 .../check.py`; `timeout 180 python3 -m unittest .../tests/test_w7_c.py -v` | exact parity/Mermin/OCB outputs unchanged; `CHECK OK`; `Ran 16 tests ... OK` |
| W7-G | `timeout 600 python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/w7g_coding_hardening.py`; `timeout 300 python3 .../independent_check.py`; `timeout 300 python3 -m unittest .../tests/test_w7g_coding_hardening.py -v` | `producer checks: 207/207 passed; all_passed=True`; `{"checks":507,"failures":[],"ok":true}`; `Ran 12 tests ... OK` |
| W7-J | `timeout 180 python3 experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py`; `timeout 120 python3 -m unittest discover -s .../tests -v` | `ALL CHECKS PASSED`; `Ran 3 tests ... OK` |
| W7-H | `cd experiments/computation_as_spacetime/wave7/W7_H_blinded_round2 && timeout 240 python3 -m pytest -q` | `6 passed in 55.72s`; official `run_eval/verification.json` still SHA-256 `5727d180…` |
| Hygiene | `git diff --check`; `git diff --cached --check`; `git diff --cached --name-only` | both RC 0; no output; staged list empty (`noStagedFiles=true`) |

**Results hashes observed [C].** W7-A `8b5c926fd5ac4e12dc4b30ad3d966f33e0b45e18ab5deb276716e01c3f66e96e` (unchanged); W7-B `f7a922a74907e06b235400ebf1105160f12de5275cc14ef47b2a3921ef54a0c7` (unchanged); W7-C `ddb5b32e6b42b39daaf6172dfa7a153b30a18f576ebff67115397b42499b0e8f` (unchanged); **W7-D `422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a` (changed)**; W7-E `782f06fc466c6be680cab3e090981595c14c10b2368037123af332d2f62c55e0` (untouched); W7-F `151569318e460ede22467994132caaba3abc9bde342a7a77a1a9d8bd45ec5edd` (untouched); W7-G `0d811b28c1ea41e48b610eacbfc2b525d6fe4d7c95bef79aa183b1f0a6f6fee2` (unchanged); W7-K `a48d1cdf5b28bedc2fc92c6ab6b1049bd05d1072848d4752f2248842d0596070` (untouched).

**W7-H official artifacts [C].** All 11 `protocol_log.file_hashes` entries match; `verification.json` current tree bytes hash `5727d180…` (`verified_utc=2027-01-02T05:06:35.752782Z`; `ok=true`, 79 checks). No official `run_eval` file was modified or the official eval rerun in this pass.

## 4. Residual risks and limits

1. **W7-D tensor statement is now conditional only.** No general tensor submultiplicativity or multi-tensoring claim is proved; the `S⊗S` counterexample is a genuine empty-fiber boundary. The exact tensor optima of `R34⊗R34` remain `[O]`; the R34 witnesses are directly strict-verified, not inferred from a general theorem.
2. **W7-D results hash supersedes pre-correction records.** `VERIFICATION_WAVE7.md` (and `ADVERSARIAL_REVIEW_WAVE7.md` counts) are historical records of the pre-correction state: W7-D `results.json` was `b0341e7b…`, independent checker 119 checks, 6 pytest. The current state is `422a76b5…`, 126 checks, 7 pytest.
3. **W7-H verification hash drift is timestamp-only.** The current tree has `5727d180…`; the adversarial/verification pass observed `657c0242…` after a verifier run. Both have identical `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`; future verifier runs on the official directory will rewrite `verified_utc` again, so the hash must be read together with the timestamp-only qualification. The official eval was not rerun and no official artifact was altered in this pass.
4. **W7-H independence is limited.** The verifier recomputes features/metrics and runs fresh observer sandboxes but replays the same `generator.py`; generator independence and OS-level confinement are not claimed (isolation remains local cooperative code hygiene).
5. **Lemma/theorem scope unchanged elsewhere.** W7-C Theorem 5(1) remains a realization-datum/Boolean-support feasibility no-go, not a full process-matrix CNS theorem; no bridge is supplied. W7-G Theorem 3.3 remains under its amended carrier hypotheses; the finite `n=16` campaigns remain corroboration only.
6. **No external literature was re-fetched in this correction pass.** The corrections are internal proof/scope/definition/artifact-hygiene repairs; primary-source labels in the lane notes remain inherited and must not be promoted without a fresh primary read.
7. **No commit, no staged files, no prior-wave/manuscript/Lean edits by this pass.** Only Wave-7 notes/labs changed; the pre-existing W7-I tracked Lean/doc modifications remain as they were, and this note records the current state.

## 5. File manifest for this correction pass

**Created:** `notes/computation_as_spacetime/wave7/W7_AUDIT_FIXES.md` (this file).

**Modified Wave-7 notes:** `W7-A_ulrf_generativity.md`, `W7-B_realization_fibers_nonforcing.md`, `W7-C_ctxt_cns_or_alt_e.md`, `W7-D_operational_premium_asymptotics.md`, `W7-G_coding_hardening.md`, `W7-H_blinded_round2.md`, `W7-J_fresh_alternative.md`, `SYNTHESIS_WAVE7.md`.

**Modified Wave-7 labs:** `W7_D_operational_premium/{w7d_lib.py,experiment.py,independent_check.py,tests/test_w7d.py,README.md,results.json}`, `W7_C_realization_galois/README.md`, `W7_H_blinded_round2/{README.md,independent_verify.py}` (docstring only).

**Not modified:** `run_eval/**` (all official W7-H artifacts byte-intact), all prior-wave files, `manuscript_causal_fabric.md`, `ADVERSARIAL_REVIEW_WAVE7.md`, `VERIFICATION_WAVE7.md` (historical records preserved), and the pre-existing W7-I Lean/doc changes. No staged files; no commit.
