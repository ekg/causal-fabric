# Wave-10 Audit Fixes — post-review corrections, provenance restoration, and verification addendum

*Wave-10 audit-fix pass, independent `research-worker` subagent, 2027-01-02 (UTC). Worktree at HEAD `bc97519b`; baseline `b45492de`. `DIRECTION.md` was read in full first; `ADVERSARIAL_REVIEW_WAVE10.md`, `VERIFICATION_WAVE10.md`, `SYNTHESIS_WAVE10.md`, the affected W10-A/B/F/H/I notes and labs/READMEs, `WAVE10_BRIEF.md`, and `ORCHESTRATION_LOG.md` were read before editing. `ADVERSARIAL_REVIEW_WAVE10.md` is preserved unedited as the historical review. No prior-wave file, manuscript, Lean source, lab result/table, `results.json`, `cf_verify_w10.json`, official `run_eval/` artifact, or `ORCHESTRATION_LOG.md` was modified; no commit; no staged files. Only the corrections below, this record, and the verification/synthesis integration updates were written.*

**Evidence labels.** **[R]** readback of the audited file/field; **[E]** exact command rerun in this pass; **[H]** hash verified; **[C]** mathematical correction; **[P]** provenance record.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question unaffected by this pass.** The audit fixes do not add a Wave-10 result or reopen the `DIRECTION.md` question of what sustained generative organization requires. They correct definition/theorem/reporting defects and provenance in the existing Wave-10 boundary results so that the record is accurate for the next cycle.
2. **Alternatives/assumptions held open.** All Wave-10 lanes remain declared specializations (typed meaningful-regularity carriers; infinite-rank/oracle/restricted semantic classes; finite graph/DAG/hypergraph carriers; synthetic turnover-assembly blinded fabrics; finite Lean cores). No global clock, metric, dimension, lattice, topology, physical substrate, quantum-gravity, agency or selection assumption is installed.
3. **Advance/boundary/failure in this pass.** *Pass:* every documented audit defect (E1, G5, G1, E2, G3, E3, E4, G2, G4) has a concrete textual/record correction; all historical review text and all artifact hashes are preserved; tests/hashes reproduce. *Boundary:* the mathematical scope statements (e.g. `MR3` `O(log n)`, DPC hypothesis, sufficient-not-necessary monotone pinning, `OG_0^O`/`Nov^O` relativization) are now explicit. *Failure:* claiming a lab/check/theorem count as conceptual progress, modifying official artifacts instead of documenting provenance, or changing one side of a definition/theorem pair without the other.
4. **Avoiding proxy progress.** Counts of tests/checks/hashes below are reproducibility and audit evidence only, not progress on sustained organization.
5. **Residual redirection.** No Wave-10 mathematical open item is closed. The corrections sharpen what can be cited: W10-A's witness satisfies the corrected `O(log n)` criterion only under its declared design/grammar and DPC-caveated gadget theorem; W10-F's monotone pinning is sufficient, not proved necessary; W10-B's stream witness is outside `R_eff` and does not satisfy `Nov^O`; W10-H's official snapshot is restored and its 20 verifier predicates are distinguished from 63 recomputed statuses.

---

## 1. E1 + G5 + G1 — W10-A: `MR3` tolerance, `F_struct`, and Theorem 5.2 design-class compatibility

**Changed file:** `notes/computation_as_spacetime/wave10/W10-A_meaningful_regularity.md` (only; no W10-A lab/code/results edited).

- **E1/G5 `MR3` correction [C].** Definition 2.3 `MR3` now requires `δ_n(x_n^C | d_n) = O(log n)` (equivalently `O(log c(n))` for declared `c(n)=Θ(n)`), not `O(1)`, with an explicit note that conditioning on the design/length index generically costs `O(log n)` and that no uniform `O(1)` deficiency is claimed. Theorem 3.1 is titled as satisfying the **corrected** `MR-OG` with `MR3` tolerance `O(log n)`; its item (2) states `δ_n = n − K(r↾n) + O(log n) = O(log n)` and explicitly says this meets the declared `O(log n)` tolerance and would fail a literal `O(1)` requirement. §3.2, §6.1 table, §6.2, §7 items 1 and 5, §8 evidence summary, §9 residual risks items 2–3, and the closing summary were updated consistently so `F_struct` is not described as satisfying an `O(1)` definition. The finite depth-2 lab really is unaffected (finite `n`), and the lab still computes only finite image sizes, not `K` or `δ_n`.
- **G1 Theorem 5.2 projection compatibility [C].** Theorem 5.2 now states an explicit **design-class projection compatibility (DPC)** hypothesis on `(𝒳, 𝒳⊗G)`:
  - (DPC-i) lift: for every `d ∈ 𝒟_n(𝒳)` there is `L_G(d) ∈ 𝒟_n(𝒳⊗G)` with `|L_G(d)| ≤ |d| + κ_G` and `proj_C(S^+_{L_G(d)}) = S_d`;
  - (DPC-ii) projection: for every `d' ∈ 𝒟_n(𝒳⊗G)` there is `π_G(d') ∈ 𝒟_n(𝒳)` with `|π_G(d')| ≤ |d'| + κ_G` and `S_{π_G(d')} = proj_C(S^+_{d'})`;
  - (DPC-iii) content compatibility: declared restriction/damage/repair data on `𝒳⊗G`, restricted to content coordinates, are those of `𝒳` (fixed gadget decoder in public rules).
  Here `κ_G = O(1)` depends only on the fixed `G` and declared encodings; the equivalence is stated for `α(n) ≥ κ_G` eventually (or up to the fixed budget shift). The proof now proves both directions under the named hypothesis, with `spec`/`res` evaluated on the content projection for `𝒳⊗G` and `δ_n` preserved up to `O(1)` in the forward direction and bounded by `δ_n(d'_n)+O(1)` in the converse. A new G1 qualification paragraph states that the forward direction needs only DPC-i (+DPC-iii), the converse needs DPC-ii, and without DPC no invariance is asserted for arbitrary supplied design classes; the theorem is restricted to the declared lab class mapping, which satisfies DPC-i/ii at `m=8` with `κ_G=1` (lifted models `S_d × {0,1}^g` at cost `+1` plus gadget-graph models; content projection `proj_lg`). Corollary 5.3(2)/(3)/(4), §6.2, §7 item 7, §8, §9 residual risk 3, and the closing summary carry the DPC qualification. The finite `2560/2560` comparisons (all 256 codes × two gadgets × budgets `α=0..4`, `typed_spec_ext` at `α+1` = `typed_spec` at `α`) **remain consistent**: the lab's declared model class mapping satisfies DPC, so the corrected theorem includes the finite check rather than contradicting it.
- **Finite lab rerun [E]:** `meaningful_lab.py` on a temp output `22/22 all_checks_pass=True`; `check_meaningful.py` `INDEPENDENT CHECK PASSED (24 checks)`; unittest `Ran 7 tests ... OK`; temp output byte-identical to committed `results.json` SHA-256 `8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405` (unchanged).

---

## 2. E2 + G3 — W10-F: genuine edge-maximal witness, weakened corollary, single-atom fiber count

**Changed file:** `notes/computation_as_spacetime/wave10/W10-F_intrinsic_geometry_value.md` (only; no W10-F code/results/tests edited; `results.json` hash unchanged `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66`).

- **E2 witness replacement [C].** Theorem C(4) no longer names `K3,3−e` as edge-maximal. The proof exhibits: `K_4−e` on high vertices `{0,1,2,3}` (edges `(0,1),(0,2),(0,3),(1,2),(1,3)`, missing `(2,3)`) plus low adjacent pair `{4,5}` attached by `4–2` and `5–3`. Exact verification in this pass: degrees `(3,3,3,3,2,2)`, `E=8`, connected, `β₁=3`, `λ=2` (all single-edge deletions connected), addable edges `[]` (zero addable within `Δ_max=3`), so edge-maximal and not 3-regular. It is one of the enumeration's `180` edge-maximal non-regular graphs, all `E=8, β₁=3` (`lam2_no_addable_non_saturated=180`, `lam2_no_addable_non_saturated_by_E={8:180}`; census total `1660`, histogram `{1:60,2:720,3:810,4:70}`, `1410` graphs with an allowed add-edge). The parenthetical is corrected: `K3,3` minus one edge has degrees `(2,2,3,3,3,3)` (unlabeled `(2,2,3,3,3,3)` / labeled `(0)`-degree example `(2,3,3,2,3,3)` for deleted `(0,3)`), `E=8`, and its two degree-2 vertices are the endpoints of the deleted edge and are **non-adjacent**, so `(0,3)` is addable within `Δ_max=3`; it lies among the `1410` addable graphs, not the `180` maximal ones.
- **E2 corollary weakened [C].** The former "only way a clause in `ℒ_I^+` forces a single `β₁` value is through vertex-saturation" corollary is replaced by **"Corollary (sufficient pinning; expressiveness left open)"**: vertex-saturation is a sufficient budget-pinned condition forcing `β₁ = NΔ_max/2 − N + 1`; the converse/necessity is not proved. The note explicitly records that an upward-closed subset consisting solely of edge-maximal graphs with a single edge count `E` has constant `β₁ = E − N + 1` without vertex-saturation, that the `N=6, Δ_max=3, λ≥2` census has 180 edge-maximal non-regular `E=8` graphs, and that no expressiveness lemma for `ℒ_I^+` is given that would exclude a positive `RFT_edge` clause selecting only such maximal `E=8` graphs. The "only" wording was removed from the orientation/preview, §2.3(4), §2.3 corollary, §2 synthesis, §4 ledger, §6 residual risk 1–2, §7 novelty statement, and §0/§2 references.
- **G3 single-atom fiber count [C].** The single-query instance now says a single observed atom has two profile values `Φ∈{0,1}` and hence at most **2** semantic fibers (both nonempty here), not 4; the `Φ=1` fiber carries `C6` (`β₁=1`, planar) and `K3,3` (`β₁=4`, nonplanar).
- **Tests/hashes [E]/[H]:** independent unittests `Ran 7 tests ... OK`; committed `results.json` SHA-256 unchanged `fc8d0ef2…ed66`.

---

## 3. E3 — W10-H official `run_eval/verification.json` restored snapshot

**No `run_eval` file was modified in this pass. [P]/[H]**

- The official snapshot is restored and verified: `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval/verification.json` SHA-256 **`0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031`**, `verified_utc = 2027-01-02T11:31:30.867188Z`, `ok=true`, `n_checks=63`, `n_verified_checks=20`, `n_statuses_recomputed=63`, `failures=[]`, `metric_mismatches=[]`, `status_mismatches=[]`, `verifier_self_hash=be5db8d5…c6e59`. This matches the W10-H note/README claim and the official eval window (`evaluation.json` `generated_utc=2027-01-02T11:31:28.780635Z`, `n_checks=63`, `n_passed=63`, `prereg_all_checked_pass=true`; `protocol_log` completion `2027-01-02T11:31:28.963354Z`).
- All 11 files in `protocol_log.json` `artifact_hashes_final` match on-disk SHA-256 in this pass: `audits/permutation/predictions.json`, `audits/public_id_relabel/predictions.json`, `blinding_audit.json`, `commitment/prereveal_commitment.json`, `commitment/salt_reveal.json`, `commitment/truth_commitment.json`, `evaluation/evaluation.json`, `observer_self_report.json`, `predictions.json`, `private/truth_private.json`, `public/public_fabrics.json` (`11/11 match`).
- **Provenance of the earlier mismatch [P].** The earlier `fe9c74c9…` file reported in `ADVERSARIAL_REVIEW_WAVE10.md` was caused by running `independent_verify.py` directly on live `run_eval` during integration verification; the report embeds `verified_utc`, so overwriting the file changed its hash. The retained lane worktree's official 11:31 output was restored; the official record is now the 11:31 snapshot above. The audit-fix pass did **not** run `independent_verify.py` against live `run_eval`; it ran the verifier only on a byte copy (`.w10audit_tmp/run_eval_copy`, removed after use), obtaining `ok=true`, `n_checks=63`, `n_verified_checks=20`, `n_statuses_recomputed=63`, `failures=[]`, `metric_mismatches=[]`, `status_mismatches=[]` with copy `verified_utc=2027-01-02T12:03:05.712303Z` and copy SHA `fa62f26f…` (timestamp-volatile difference only), while the official file's SHA remained `0c77b35a…`.
- Recorded in `W10-H_blinded_round5.md` (§4 and §7), `W10_H_blinded_round5/README.md` (provenance notes), `VERIFICATION_WAVE10.md` (§8 post-audit addendum), and `SYNTHESIS_WAVE10.md` (§2 table and §9.6). The formal restoration cause/provenance is recorded here as requested.

---

## 4. E4 — W10-H/W10-I path provenance notes (artifacts and hashes unchanged)

**Changed files:** `notes/computation_as_spacetime/wave10/W10-H_blinded_round5.md`, `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/README.md`, `notes/computation_as_spacetime/wave10/W10-I_lean_wave9.md`, `proofs/lean/CausalFabric/README.md`.

- `run_eval/protocol_log.json` (SHA-256 `66931603…ff9bd`, unchanged) embeds the absolute root of the original isolated W10-H lane worktree (`.../pi-worktree-0a08a9b1-6e50-4412-94f5-73deb9dcd973-s0-0/...`) in recorded process commands/cwd. `W10_I_lean/cf_verify_w10.json` (SHA-256 `99b40dd8…1cd7b8`, unchanged) embeds the original isolated W10-I lane worktree root (`.../pi-worktree-73af7210-6aab-4f1b-9b07-6309e259735f-s0-0/...`) in Lean compile commands, warnings and build paths. Both are **generation provenance**, not portable paths; both artifacts are preserved unchanged so all recorded hashes stay valid and root-independent. Rerun instructions use repository-relative paths from the integrated checkout (`W10-H`: `python3 -I run_experiment.py`/`independent_verify.py` on a copy from the lane directory; `W10-I`: `cd proofs/lean_mathlib`, `lake env lean --root=../lean ...`, `python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/...`). The W10-H README/note also warn not to run `independent_verify.py` directly on live `run_eval` because `verified_utc` makes the file timestamp-volatile.
- No path string inside `protocol_log.json` or `cf_verify_w10.json` was sanitized or rewritten (avoiding silent historical artifact edits).

---

## 5. G2 — W10-B relativization of `OG_0`/`Nov` and Theorem 6.1(1) scope separation

**Changed file:** `notes/computation_as_spacetime/wave10/W10-B_infinite_rank_restricted.md` (plus W10-B row/synthesis wording).

- **Relativized criteria [C].** Definition 5.1 now defines `OG_0^O`, `GA^O` and `Nov^O` explicitly and states that unqualified `Nov`/`OG_0`/`GA` mean the original W7-F effective-data (`O=∅`) predicates, defined only when `T,τ,Φ,ρ` are finite-program effective; a stream datum `T_R` with noncomputable `R` is outside `R_eff`.
- **Theorem 5.2(2) corrected [C].** `T_R={R↾n}` (`R` ML-random, `O=R`) is an `O`-computable single-branch tree with `TotCont`; as an external-stream datum outside `R_eff` it satisfies **unrelativized** `Nov`/`OG_0` (branch `R` noncomputable, unrelativized `K(R↾n)≥n−c`, `ι=1`, `¬Comp`). This does not contradict the unrelativized W7-F `TotCont∧Nov` no-go, which applies only to effective data (computable `T`). Relativized to `O=R`, the trace is `O`-computable (`K^O(T_n)=O(1)`), so `Nov^O` fails and `OG_0^O` does **not** hold; Theorem 5.2(1) is consistent with noncomputable `R`. The old "unrelativized `Nov` holds in the `O`-effective class" wording was removed. Corollary 5.3 and Theorem 5.2(3) carry the same qualification (including `OG_0^O` in the relativized gadget no-go).
- **Theorem 6.1(1) separated [C].** The ceiling (`β_n∈ℳ(P_0)`, `⊕P_0⪰β_n`, Lemma 3.1) follows from `C2` + (I1)–(I5) for finite `P_0`, regardless of rank, arity, or **non-effective presentation of `ℳ(P_0)`**, and uses no computability of `𝒮` or of its presentation. The gadget reduction (`𝒲 = X(T)⊗G_prog`, unrelativized `OG_0∧Joint ⇔ GA(F_T)`, failure of `(𝒩,𝒢_prog)`-exclusion) additionally requires a **fixed finite stage program** independent of the branch/tree `T` and an effective base tree fabric `F_T`; non-effectivity of the *presentation of `ℳ(P_0)`* does not impede it. What is explicitly **not** established is the reduction for a branch-dependent non-effective *stage template* whose selector/observation/repair is not a fixed finite program (case (2)(d), `[O]`); for such a carrier only the ceiling holds. Theorem 6.1(2)(a), the §6.1 separation table (`R_oracle`, `R_ext`), §6.3 prior-no-go table, §8 items 1/4/5, and §0.5 were updated. §5.2/§8 already recorded that W7-F Thm 5.2/5.5 are not proved for arbitrary non-effective trees/templates; that remains explicit.
- **Synthesis updated [R]:** `SYNTHESIS_WAVE10.md` preview §0.5, §1.2(1), §2 W10-B row, §4.2 route 4 row, §4.3, §5 W10-B row, §7.2 and §9.5 now use the stream-datum/`Nov^O` qualification and separate ceiling from fixed-program reduction.
- No W10-B code/lab/results changed; W10-B tests/hashes rerun below.

---

## 6. G4 — W10-H counts stated precisely

**Changed files:** `notes/computation_as_spacetime/wave10/W10-H_blinded_round5.md`, `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/README.md`, `SYNTHESIS_WAVE10.md`, plus `VERIFICATION_WAVE10.md` addendum.

- All locations now state: `evaluation.json` has `n_checks=63`, `n_passed=63` pre-registered evaluator check statuses; `verification.json` has `n_checks=63`, **`n_verified_checks=20`** (the verifier's own protocol/extra `checks` list), **`n_statuses_recomputed=63`**. The notes no longer say or imply "63 independent verifier checks"; they explicitly say 20 is the verifier predicate count and 63 is the number of recomputed pre-registered statuses. The notes retain the honest statement that verifier replay reuses `generator.py`/`observer.py` and that independence is recomputation/metric/status/protocol auditing.
- No result, metric, threshold, seed or artifact changed; W10-H pytest `4 passed` in this pass.

---

## 7. Verification G2 resolution — full Lean PASS in integrated main checkout

Recorded in `W10_AUDIT_FIXES.md` (this section), appended to `VERIFICATION_WAVE10.md` §8, and noted in `W10-I_lean_wave9.md`, `proofs/lean/CausalFabric/README.md`, and `SYNTHESIS_WAVE10.md`:

- The full Lean verifier subsequently **passed in the integrated main checkout**: **24/24** modules compiled, **2237** audited constants, **1311** theorem constants, **1036/1036** public-theorem axiom probes, **0** forbidden/advisory token hits, **0** violations, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`. This resolves verification gap **G2** (the earlier isolated-worktree run lacked a `.lake` dependency cache).
- The preserved `W10_I_lean/cf_verify_w10.json` snapshot SHA-256 remains `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8` (unchanged; timestamp/build-path-volatile; embeds original lane-worktree compile paths as generation provenance, as noted above). `Wave10Formal.lean` SHA-256 remains `af720937e08e245cff5ac21f1db3c8ac21b2c094b5d9f11bf67aa8b10dfab4a4` (unchanged).

---

## 8. Verification and synthesis integration

- **`VERIFICATION_WAVE10.md`**: historical text preserved; appended **§8 Post-audit addendum (2027-01-02)** recording G1/E3 resolution (restored hash/timestamps and 11/11 protocol-bound hashes), G2 main-checkout Lean PASS, E4 path-provenance notes, G4 count clarification, and E1/G5/G1/E2/G3/G2 lane-note corrections; references this file.
- **`SYNTHESIS_WAVE10.md`**: affected claims in preview, load-bearing conclusions, lane ledger table (W10-A/B/F/H/I rows), route table (rows 1 and 4), critical reading, emerged-vs-supplied table, residual risks, and embedded acceptance-report wording were updated; **§9.6 Post-audit integration note (2027-01-02)** was added referencing this file. `ADVERSARIAL_REVIEW_WAVE10.md` was **not** edited.
- **`W10-H_blinded_round5.md` / `W10_H_blinded_round5/README.md`**: E3/E4 provenance notes and G4 counts added; official hashes unchanged.
- **`W10-I_lean_wave9.md` / `proofs/lean/CausalFabric/README.md`**: E4 path-provenance note and G2 main-checkout PASS added; no Lean source edited.
- **Not edited:** `ADVERSARIAL_REVIEW_WAVE10.md`, `ORCHESTRATION_LOG.md`, `WAVE10_BRIEF.md`, any Wave-1–9 file, `manuscript_causal_fabric.md`, `claims.tsv`, Lean `.lean` sources, any `results.json`/tables/lab scripts/tests, any official W10-H `run_eval/` file. No commit; index empty.

---

## 9. Commands run and observed evidence

All commands run from the worktree root with relative paths; temporary outputs/copies confined to `.w10audit_tmp/` inside the worktree and removed after use (`rm -rf .w10audit_tmp` only; no parent/worktree-root deletion).

```bash
# E1/G1/G5 — W10-A lab on a temp output, checker, unittests, hash comparison
cd experiments/computation_as_spacetime/wave10/W10_A_meaningful_regularity
PYTHONDONTWRITEBYTECODE=1 python3 meaningful_lab.py ../../../../.w10audit_tmp/w10a_results.json
PYTHONDONTWRITEBYTECODE=1 python3 check_meaningful.py ../../../../.w10audit_tmp/w10a_results.json
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
sha256sum results.json ../../../../.w10audit_tmp/w10a_results.json
# observed: checks 22/22; INDEPENDENT CHECK PASSED (24 checks); Ran 7 tests OK;
# both hashes 8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405

# G2 — W10-B lab on a temp output, checker, unittests, hash comparison
cd ../W10_B_infinite_rank
PYTHONDONTWRITEBYTECODE=1 python3 w10b_lab.py ../../../../.w10audit_tmp/w10b_results.json
PYTHONDONTWRITEBYTECODE=1 python3 check_w10b.py ../../../../.w10audit_tmp/w10b_results.json
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
sha256sum results.json ../../../../.w10audit_tmp/w10b_results.json
# observed: checks 114/114 all_checks_pass True; ALL CHECKS PASSED (87 independent checks);
# Ran 6 tests OK; both hashes 51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015

# E2/G3 — W10-F unittests and hash (no code edited)
cd ../W10_F_intrinsic_geometry
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_w10f_intrinsic_geometry.py -v
sha256sum results.json
# observed: Ran 7 tests OK; results.json fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66

# E2 — independent exact witness/census verification (inline stdlib script)
# observed: witness deg (3,3,3,3,2,2), E=8, connected, beta1=3, addable=[], lambda>=2 True;
# K3,3-(0,3): deg (2,3,3,2,3,3), E=8, addable [(0,3)];
# census lambda>=2 total 1660 histogram {1:60,2:720,3:810,4:70}, addable 1410,
# max non-regular 180 by E {8:180}, degree sequences [(2,2,3,3,3,3)]

# G4/E3 — W10-H pytest; copy-only independent verifier; official hash
cd ../W10_H_blinded_round5
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
sha256sum run_eval/verification.json
# observed: 4 passed; 0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031

# from the repository root, copy official run_eval inside the worktree temp dir
cp -a experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval .w10audit_tmp/run_eval_copy
cd experiments/computation_as_spacetime/wave10/W10_H_blinded_round5
TMPDIR="$OLDPWD/.w10audit_tmp" PYTHONDONTWRITEBYTECODE=1 python3 -I -B independent_verify.py "$OLDPWD/.w10audit_tmp/run_eval_copy"
# observed: {"failures": [], "metric_mismatches": [], "n_checks": 63, "ok": true,
#            "status_mismatches": [], "verifier_self_equals_prereg": true}
# copy fields: ok=true, n_checks=63, n_verified_checks=20, n_statuses_recomputed=63,
# verified_utc=2027-01-02T12:03:05.712303Z; official file untouched (hash 0c77b35a…)

# E3 protocol-bound hashes + official fields
python3 - <<'PY'  # parsed protocol_log.artifact_hashes_final (11 files) and verification/evaluation JSON
PY
# observed: artifact_hashes_final 11/11 match; evaluation n_checks=63 n_passed=63
# prereg_all_checked_pass=true generated_utc=2027-01-02T11:31:28.780635Z;
# official verification verified_utc=2027-01-02T11:31:30.867188Z sha256=0c77b35a…

# Final hygiene
git diff --check                       # RC 0
git diff --cached --name-only | wc -l  # 0
git status --short                     # only the modified notes/READMEs and this new file
```

**Final artifact hashes read back after edits (all unchanged) [H]:**

| Artifact | SHA-256 |
|---|---|
| W10-A `results.json` | `8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405` |
| W10-B `results.json` | `51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015` |
| W10-F `results.json` | `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66` |
| W10-H `run_eval/verification.json` | `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031` |
| W10-I `cf_verify_w10.json` | `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8` |

---

## 10. Changed files, residual risks

**Files changed by this audit-fix pass (9):**

1. `notes/computation_as_spacetime/wave10/W10-A_meaningful_regularity.md` (E1/G5/G1)
2. `notes/computation_as_spacetime/wave10/W10-B_infinite_rank_restricted.md` (G2)
3. `notes/computation_as_spacetime/wave10/W10-F_intrinsic_geometry_value.md` (E2/G3)
4. `notes/computation_as_spacetime/wave10/W10-H_blinded_round5.md` (E3/E4/G4 provenance and counts)
5. `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/README.md` (E3/E4/G4 provenance and counts)
6. `notes/computation_as_spacetime/wave10/W10-I_lean_wave9.md` (E4/G2)
7. `proofs/lean/CausalFabric/README.md` (E4/G2)
8. `notes/computation_as_spacetime/wave10/VERIFICATION_WAVE10.md` (§8 dated addendum only; historical text preserved)
9. `notes/computation_as_spacetime/wave10/SYNTHESIS_WAVE10.md` (affected claims + §9.6 audit-integration note)
plus this new file `notes/computation_as_spacetime/wave10/W10_AUDIT_FIXES.md`.

**Residual risks / notes:**

- The mathematical scope limits remain as in the corrected notes: W10-A `MR` is grammar-relative and `MR3` is `O(log n)` (not `O(1)`); Theorem 5.2 is conditional on DPC; W10-F's vertex-saturation pinning is sufficient, not proved necessary, and the `ℒ_I^+` expressiveness question is open; W10-B leaves a non-effective branch-dependent *stage template* with a proved non-gadget invariant open; W10-H is a finite declared synthetic-class boundary with effective sample 40 and narrow S4b margin `0.575` vs `0.55`.
- `ADVERSARIAL_REVIEW_WAVE10.md` deliberately retains its historical E1–E4/G1–G5 findings and its stale `verification.json` hash (`fe9c74c9…`) as the pre-fix review record; current state is documented in this file and the `VERIFICATION_WAVE10.md` §8 addendum.
- `W10_H_blinded_round5/run_eval/protocol_log.json` and `W10_I_lean/cf_verify_w10.json` still contain original isolated-worktree absolute paths by design (preserved hashes); reruns must use repository-relative commands and must not overwrite official timestamped snapshots.
- No new external literature search was performed in this audit-fix pass; no mathematical novelty claims were added.
- Overall Wave-10 program status remains **not completed**; no positive anti-spectator organized-generativity witness, verified positive ULRF table, intrinsic geometry value, common CTX/CNS obstruction theory/ALT-E, general minimum-base classification, improved premium ratio, or endogenous coupling derivation was produced or claimed.
