# Wave-10 Independent Artifact Verification

*Independent verification of the Wave-10 Computation-as-Spacetime artifact set in an isolated Wave-10 worktree. Verifier: `research-worker` subagent. HEAD `b45492de9d230e63057cdd0bde4b1660c6f65004` (`Wave 10: integrate isolated lane artifacts (pre-audit checkpoint)`); Wave-9 baseline `61833272`. Verification window: 2027-01-02T11:47Z–11:50Z (UTC). No lane artifact, manuscript, Lean source or commit was edited by this pass; only this note was written.*

**Evidence labels.** **[H]** file read/hash-checked in this pass; **[E]** exact finite command rerun in this pass (exit status/count/hash recorded); **[V]** verifier report parsed/validated; **[G]** verification gap; **[O]** open. Check, test, module, probe and hash counts below are reproducibility evidence only, not progress on sustained organization.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints—and which global causal/spacetime structures are compatible with or forced by local computational relationships? This pass does not reopen the mathematical programme; it checks whether the Wave-10 artifacts that claim to advance or bound that question are reproducible, in scope, correctly hashed, honestly qualified, and mutually consistent.
2. **Alternative explanations and assumptions held open.** All Wave-10 lanes remain declared specializations: typed meaningful-regularity carriers; infinite-rank/oracle/restricted semantic classes; Petri/VASS/Büchi boundary objects; convex-presheaf CTX/CNS data; saturated 2-truncated typed PESs; finite graph/DAG/hypergraph carriers with supplied interfaces; declared use–decay dynamics; synthetic turnover-assembly blinded fabrics; finite Lean cores; finite DAG causal-fabric presentations. No primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame or quantum-gravity/curvature/agency/selection claim is installed or verified here.
3. **What counts as advance, boundary or failure for this pass.** *Pass:* every documented lane producer/checker/test reruns with the recorded counts and hashes, preservation/scope is intact, and notes disclose scope, supplied assumptions, boundedness, failures and open items. *Boundary:* preserved limits and explicit gaps (W10-H verification-report hash/regeneration, W10-I full Lean gate not rerun for lack of dependency cache). *Failure:* a non-reproducible lane result, unauthorized or prior-wave edit, altered official W10-H eval data/commitments, or concealed failed pre-registered check.
4. **Avoiding proxy progress.** The 22/22, 114/114, 37/37, 63/63, 24-module, 2237-constant and similar counts are audit evidence only. The substantive checks are preservation, exact reproduction, honesty of scope/negative results, and whether the blinded protocol and commitments support its claims.
5. **Unresolved and redirection.** No Wave-10 open item is closed by this pass. W10-A/B still have no positive anti-spectator witness; W10-C has no positive ULRF table; W10-D's ALT-E remains absent; W10-E has no general finite-PES classification; W10-F has no representation-invariant value; W10-G leaves the intermediate coupling window open; W10-H is a declared finite-class boundary with a narrow S4b margin; W10-I has manual correspondence and unformalized items; W10-J is a finite-DAG boundary/reformulation. The overall programme is not completed.

---

## 1. Verdict

**PASS-with-gaps.** All ten lanes' executable artifacts reproduce their recorded results and hashes (W10-J's recorded value is its canonical content digest, not file SHA-256), the worktree contains only authorized Wave-10 additions/Lean edits, prior waves and the manuscript are untouched, and the notes disclose scope, supplied assumptions, boundedness, failures and open items. Two verification gaps remain, neither refuting a scientific lane result:

- **[G1]** W10-H's committed `run_eval/verification.json` does **not** have the SHA-256 recorded in the W10-H note/README (`0c77b35a…` vs actual `fe9c74c9…`). The committed file embeds `verified_utc = 2027-01-02T11:45:46.845834Z`, later than the official eval window ending `11:31:28.963300Z`; it was therefore regenerated after the official run (the report is timestamp-volatile and was not included in `protocol_log.artifact_hashes_final`). All evaluation data, commitments and blinding artifacts are untouched and hash-consistent; the *recorded hash* and the strict claim that official `run_eval` was untouched are not fully correct.
- **[G2]** The W10-I Lean full verifier was **not** re-executed in this isolated worktree because no `.lake` dependency cache existed. `lake env lean --version` timed out during dependency materialization; the existing `cf_verify_w10.json` was validated statically and cross-checked against the Lean sources/docs, but the 24-module compile/axiom gate is inherited, not independently rerun here.

No FAIL-level computational or scope violation was found.

---

## 2. Environment, method and repository hygiene

| Item | Value |
|---|---|
| Working directory | isolated Wave-10 worktree root (`causal-fabric/pi-worktree-d1f0075c-…-s0-0`) |
| `HEAD` | `b45492de9d230e63057cdd0bde4b1660c6f65004` |
| Wave-9 baseline | `61833272` |
| Python | `Python 3.12.3` |
| Lean toolchain on disk | `leanprover/lean4:v4.37.1` (`proofs/lean_mathlib/lean-toolchain`); `.lake` absent at start |
| Lane rerun isolation | lab directories copied under `.w10verify_tmp/`; producers run against the mirror; mirror removed before note write |
| Official manifest | 108 files (Wave-10 notes/labs + `proofs/lean/CausalFabric`): SHA-256 manifest before/after reruns **identical** (`diff` RC 0) |

Exact hygiene commands and results **[H]**:

- `git diff --name-status 61833272..HEAD` — **85 paths**, all under `notes/computation_as_spacetime/wave10/`, `experiments/computation_as_spacetime/wave10/`, or the four authorized Lean files (`Wave10Formal.lean` new; `Integration.lean`, `README.md`, `CORRESPONDENCE.md` modified). Disallowed-path filter: **NONE**.
- `git diff --cached --name-only | wc -l` — `0`; `git diff --check` — RC 0.
- `git status --porcelain=v1` before note write — clean (only temporary verification mirror during the pass; removed).
- `claims.tsv` SHA-256 `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc` = `git show 61833272:claims.tsv` hash; `manuscript_causal_fabric.md` SHA-256 `84bfdcdf1f600ae27f9e808bd8d803fbd1d8cc171a6de326b2c486baef58ece3` = baseline blob hash. No prior-wave file appears in the diff.
- Symlinks under Wave-10 notes/labs/Lean deliverable paths: `0`.
- **Official W10-H `run_eval`:** 18 files; `protocol_log.artifact_hashes_final` lists 11 files and all 11 hashes match the on-disk files. Note-listed hashes match for `public/public_fabrics.json`, `private/truth_private.json`, `predictions.json`, `evaluation/evaluation.json`, `blinding_audit.json`, `protocol_log.json`, all three commitment files; **`run_eval/verification.json` mismatches the note/README claim** (see §4, G1). Pre/post manifest of all 18 files was identical during this pass; the official eval data and commitments were not modified here.

---

## 3. Lane-by-lane executable reruns

All producers were run from mirrored copies (`cp -a` of each lane directory under `.w10verify_tmp/experiments/computation_as_spacetime/wave10/`) with `PYTHONDONTWRITEBYTECODE=1` and bounded `timeout`, so no official lane file was rewritten. Commands below are the exact README commands with the mirror as repository root or lane cwd; `timeout` was added as a safety wrapper. The official pre/post manifest confirms this isolation. Every exit status is **0** unless stated.

### W10-A — meaningful regularity **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_A_meaningful_regularity
timeout 120 python3 meaningful_lab.py results.json
timeout 120 python3 check_meaningful.py results.json
timeout 120 python3 -m unittest discover -s tests -v
sha256sum results.json
```

- Producer: RC 0, `checks: 22/22  all_checks_pass=True`.
- Checker: RC 0, `INDEPENDENT CHECK PASSED (24 checks)`.
- Tests: RC 0, `Ran 7 tests … OK`.
- `results.json` SHA-256 `8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405` — **matches note §8 and README**.

### W10-B — infinite-rank/restricted/non-effective classes **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_B_infinite_rank
timeout 120 python3 w10b_lab.py results.json
timeout 120 python3 check_w10b.py results.json
timeout 120 python3 -m unittest discover -s tests -v
sha256sum results.json
```

- Producer: RC 0, `checks: 114/114 all_checks_pass: True`; checker: RC 0, `ALL CHECKS PASSED (87 independent checks)`; tests: RC 0, `Ran 6 tests … OK`.
- `results.json` SHA-256 `51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015` — **matches note/README**.

### W10-C — Petri/VASS ω-language boundary **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_C_ulrf
timeout 120 python3 w10c_ulrf.py
timeout 120 python3 -m unittest discover -s tests -v
sha256sum results.json tables/V1_petri.json tables/Buchi_example.json
```

- Producer: RC 0, `ALL_CHECKS_PASS: True`; `V1_counts [1,1,2,4,9,21,51,127,323]`, invariant mismatches 0, ordered prefix 125 checks 0 mismatches, 38 extensions 0 bad, pumping 1106 decompositions 0 survivors, Büchi replay 10 visits, `V_1` replay ending `(1,0,11)`.
- Tests: RC 0, `Ran 7 tests … OK`.
- Hashes: `results.json` `c577cbb4868481e07d457a0868af9266682a6d7c1d2cc4a56dd8a5c7a5338d42`; `tables/V1_petri.json` `e1225dad6cf072a3c2883605610f2039faaa27ecc46c74f1208e96fce4fb6d92`; `tables/Buchi_example.json` `6d18ab6de13e17ae69279878fa358efed7fb9301dfb5f72e6d2460f19c5ca4f5` — all **match note/README**.

### W10-D — CTX/CNS presheaf comparison and affine-solvability no-go **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle
timeout 120 python3 experiment.py
timeout 120 python3 check.py
timeout 120 python3 -m unittest tests/test_w10_d.py -v
sha256sum results.json
```

- Producer: RC 0, `all_checks_pass: True`; CHSH ranks 8/9/solution dim 7, uniform feasible true, quantum feasible false, parity sections 0/gap 1, Mermin 0/512, T14 independent true.
- Checker: RC 0, `CHECK OK`; tests: RC 0, `Ran 4 tests … OK`.
- `results.json` SHA-256 `bae82a8055a394f1894799270d75ed402800464f8ea711f951b0e2b7529ceb2c` — **matches note/README**.

### W10-E — minimum ACF bases beyond graph PES **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_E_minimum_base
timeout 180 python3 minimum_base_w10.py
timeout 120 python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w10.py
sha256sum results.json
```

- Producer: RC 0; output flags all true (`family_rows=15`, `dictionary_mismatches=0`, `m_ge_1_non_graph_rows=12`, etc.).
- Checker: RC 0, `ALL W10-E CHECKS PASSED; group_size=4 orbits=4 nonrev+1rev, family rows=15, dict instances=12628`.
- Tests: RC 0, `Ran 7 tests … OK`.
- `results.json` SHA-256 `be2542d30d4f89881f94be9a5d64cdff4fe57e32b1e8b1f27856538bb46e92a8` — **matches note/README**.

### W10-F — intrinsic geometry value / interventional classification **[E]**

```bash
cd <mirror>
timeout 120 python3 experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py
timeout 120 python3 -m unittest experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/tests/test_w10f_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/results.json
```

- Producer: RC 0, `checks: 37/37`; tests: RC 0, `Ran 7 tests … OK`.
- `results.json` SHA-256 `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66` — **matches note/README**.

### W10-G — endogenous coupling **[E]**

```bash
cd <mirror>
timeout 120 python3 experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/w10g_lab.py
timeout 120 python3 -m unittest discover -s experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/results.json
```

- Producer: RC 0, `checks_passed: 7`, `checks_total: 7` (all seven groups true); tests: RC 0, `Ran 8 tests … OK`.
- `results.json` SHA-256 `5bf5b867548c2838ccaf32a3ab8d4b67584c67959cfc2173d1926b3de9a8bbc4` — **matches note/README**.

### W10-J — fresh-alternative finite lab **[E]**

```bash
cd <mirror>/experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative
timeout 120 python3 w10j_lab.py
timeout 120 python3 independent_check.py
timeout 120 python3 -m unittest -v test_w10j.py
sha256sum results.json
```

- Producer: RC 0; `b2_roles=16`, `b2_genuinely_both=10`, `completed_fabrics=64`, `presentations_total=216`, `repair_no_uniform=true`, `swap_min_support=1`.
- Checker: RC 0, `checks_total=38, checks_passed=38, digest_match=true, ok=true`; tests: RC 0, `Ran 6 tests … OK`.
- `results.json` file SHA-256 `381e871d559ad6cfeec5b789f00ab3151215cd9ca3b9e47897552a972ed26b67`; its internal canonical `digest_sha256` is `e91273b2f50725119c68ca1a9cf14eee7ec2b1bb6de2515d9c4f0de39436f0aa`, **which is the value recorded in the note/README** (confirmed by independent checker `digest_match=true`). Not a mismatch; the note reports the canonical digest, not the file hash.

---

## 4. W10-H — blinded round 5: independent verifier, commitments, blinding, honest misses

Official eval artifacts are under `experiments/computation_as_spacetime/wave10/W10_H_blinded_round5/run_eval/`; the verifier was run on a byte copy (`cp -a run_eval .w10verify_tmp/run_eval_copy_pre`) so official files were not overwritten in this pass.

### 4.1 Frozen hashes and commitments **[H]/[E]**

- `PREREGISTRATION.md` SHA-256 `8d457d582929c595ab9793f11a9a1623c977b047c0763405175dc15148b2b2c8` — matches note/README/commitments.
- Frozen block lists 8 files; all 8 on disk match: `audit_blinding.py 6df6ff35…`, `calibrate.py 9557d525…`, `evaluator.py 1ceec8ae…`, `frozen_calibration.json 52e256b9…`, `generator.py e160e923…`, `independent_verify.py be5db8d5…`, `observer.py 9e76b430…`, `run_experiment.py 9d678c6a…`.
- `truth_commitment.json`: `created_utc 2027-01-02T11:31:27.154614Z` (after generator 11:31:27.151782Z, before observer start 11:31:27.197679Z), contains salt commitment only; hash `b89159cb…` matches note.
- `salt_reveal.json`: `revealed_utc 11:31:28.522972Z`, after observer end max `11:31:28.433627Z`; salt hash `4c91f59d…`; file hash `d9cb851a…` matches note.
- `prereveal_commitment.json`: `persisted_utc 11:31:28.526982Z`, after salt reveal and before evaluator start `11:31:28.528203Z`; file hash `274ff6b7…` matches note.
- All six processes exited 0 with distinct PIDs; `protocol_log.json` hash `66931603…` matches note. Isolation is local cooperative code hygiene only, as disclosed (no OS namespace confinement).

### 4.2 Independent verifier rerun **[E]/[V]**

```bash
cd experiments/computation_as_spacetime/wave10/W10_H_blinded_round5
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 300 python3 -I -B independent_verify.py <cwd>/.w10verify_tmp/run_eval_copy_pre
```

- RC 0; printed `{"failures": [], "metric_mismatches": [], "n_checks": 63, "ok": true, "status_mismatches": [], "verifier_self_equals_prereg": true}`.
- Copy report: `ok=true`, `n_checks=63`, `n_verified_checks=20`, `n_statuses_recomputed=63`, `failures=[]`, `metric_mismatches=[]`, `status_mismatches=[]`, `verifier_self_hash == verifier_prereg_hash == be5db8d5…`.
- Copy report vs committed official report: **equal except `verified_utc`** (`2027-01-02T11:49:10.518909Z` vs `2027-01-02T11:45:46.845834Z`).
- **G1:** committed `run_eval/verification.json` SHA-256 is `fe9c74c9d291e04c640b78b3cb6b0e0940d0c2416c12a1ebfb5a14c43fd7300d`; the note §7 and README record `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031`. The committed file's `verified_utc` (`11:45:46`) is ~14 minutes after the eval window (`11:31:26–11:31:28`), showing it was regenerated after the official eval. The report format embeds `verified_utc`, so its file hash is timestamp-volatile; it is not among the 11 files bound in `protocol_log.artifact_hashes_final`. All evaluation data/commitment hashes match; the record/claim of untouched official `run_eval` and the recorded hash are nevertheless inaccurate.

### 4.3 Blinding audit and pre-registered checks **[E]/[V]**

```bash
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 180 python3 -I -B audit_blinding.py --run-dir <cwd>/.w10verify_tmp/run_eval_copy_pre
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m pytest -q -p no:cacheprovider
```

- Blinding audit: RC 0, `ok=true`, **12/12** checks true; file hash `5a2ba94b79b07805aca988683366957bd91a749e7da8b6d78c4fc3defbcd180f` matches note; values: `with_salt_public_id_matches 160/160`, `with_salt_truth_spec_matches 160/160`, `without_salt_legacy_id_matches 0`, `without_salt_order_class_agreement 0.2875`, exact legacy-order matches `0`, permutation/relabel `160/160`, leak scan clean, salt absent.
- Pytest: RC 0, `4 passed`.
- `run_eval/evaluation/evaluation.json` hash `08078a8d…` matches note; `n_checks=63`, `n_passed=63`, `failed_checks=[]`, `prereg_all_checked_pass=true`; all 63 checks have status `pass`. Metrics reproduce note table (e.g. `turn` C/X AUC 1.0, BA 1.0, 3-way BA 0.858333, C/X paired same 0/40; blind unrooted/anchor observers AUC 0.5 and paired same 40/40; `turn` truth agree C/X 1.0/1.0, D 0.7, M 0.575).
- **No honest-miss concealment:** all 63 pre-registered checks genuinely pass; there are no failed recorded checks. The narrowest margin disclosed in note §3.5/S4b is `turn` truth agreement on M `0.575` vs pre-registered band `[0.55, 0.95]`; recorded, not tuned. Negative controls D/M truth rates 0.300/0.600 and D/M preservation checks all match. The frozen preregistration hash and implementation hashes predate the eval, and no post-eval implementation/verifier change is present.

---

## 5. W10-I — Lean verifier: static validation and full-gate blocker

**Existing report validated [V].** `experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json` (SHA-256 `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8`) parses as `causal-fabric-lean-verification-v1`, `generated_utc 2027-01-02T11:30:11Z`, `passed=true`, `failures=[]`:

| Gate | Report value |
|---|---|
| Modules compiled | **24/24**, all `per_module` return codes 0, all statuses pass; `compile.all_ok=true` |
| Constants audited / theorem constants | **2237 / 1311**; `violation_count=0`; allowed exactly `propext`, `Classical.choice`, `Quot.sound` |
| Public-theorem axiom probes | **1036/1036** requested/observed, `missing=[]`, `violations=[]` |
| Static scan | 24 files scanned, `forbidden_hits=[]`, `advisory_hits=[]`, status pass |
| Topology / integration | pass; `Integration.lean` imports `CausalFabric.Wave10Formal`, no missing imports |
| Wave-9 comparison (note) | adds 1 module, 91 audited constants, 60 theorem constants, 52 public probes; baseline 23/2146/1251/984 → 24/2237/1311/1036 |

**Source/doc cross-checks [H].** `Wave10Formal.lean` SHA-256 `af720937e08e245cff5ac21f1db3c8ac21b2c094b5d9f11bf67aa8b10dfab4a4` (380 lines); `Integration.lean` `11e15f463b8747810d661b1cffcc03ec6972b435f99c707e255297086233d59c`; `README.md` `5d611707bc41cd9d128238ca40a3a55ba892f2813f040549dc0f3cf22ac72d19`; `CORRESPONDENCE.md` `48cb208f7db74328759ad8277124c780f766e9acea7246aec38098a5d4458ee5`. Raw regex scan of `Wave10Formal.lean` for `sorry|admit|native_decide|unsafe|axiom` finds **no hits**. `Integration.lean` contains exactly **17** `#print axioms CausalFabric.Wave10Formal.*` anchors (all leaf names present in the module). README and CORRESPONDENCE both mention 24 modules/2237/1311/1036, the allowed axioms and `Wave10Formal`. No symlinks. No Lean source was edited in this pass.

**Full verifier rerun — blocker [G2].** At pass start `proofs/lean_mathlib/.lake` did **not** exist (no Mathlib dependency cache in this isolated worktree). Exact attempted command:

```bash
cd proofs/lean_mathlib
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 25 lake env lean --version
```

Outcome: **RC 124** (timed out) while Lake materialized/fetched dependencies (`mathlib: materializing new dependency`, fetching pinned revision `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`, plus `plausible`, `LeanSearchClient`, `importGraph`, `proofwidgets`, `aesop`, `Qq`, …). No Mathlib cache (`9211 files` per note) was available; a full `verify_causal_fabric_lean.py` run would require network materialization plus a full Mathlib build/cache and exceeded the 25-minute verification timebox. The exact full command recorded in the W10-I note is:

```bash
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json
```

It was **not executed** here; the existing report is therefore independently cross-checked statically but not independently recompiled. The partial `.lake` directory created by the aborted probe was removed before the note write; no Lean source was modified. This is a scope/timebox limitation of this verification, not evidence of a Lean failure.

---

## 6. Disclosure cross-check: scope, boundedness, supplied assumptions, failures, open items

All ten notes were read in full (plus `WAVE10_BRIEF.md`, `ORCHESTRATION_LOG.md` and the Wave-9 baseline synthesis/status/final-verification records). Each note contains an explicit orientation record, scope/limits section, supplied-vs-derived accounting and open-item list; no note claims completion of the overall programme or a physical/quantum-gravity/curvature/agency/selection result.

| Lane | Scope/boundedness and supplied assumptions disclosed | Failures/limits/open items disclosed |
|---|---|---|
| W10-A | Declared finite `D_8` class (391 models; costs are declared, not `K`); supplied grammar/content-auxiliary partition; infinite-rate/ML-random claims symbolic | §7: no anti-spectator witness; design supplied; novelty is residual incompressibility; grammar-relative; finite-lab limits; full-stage deletion excluded; gadget boundary only |
| W10-B | Four regimes separated; abstract infinite-rank model is not a Boolean clone; oracle/stream idealized; finite lab parts A–E | §8: no positive anti-spectator witness; `𝒢_fs` vs `𝒢_prog` relativity; restricted syntax only dilemma; non-effective branch-dependent selector open; oracle/stream non-effective |
| W10-C | Boundary lane only; no positive `GA^{∀∞∃}` table; Theorem 1 covers finite-state/config/transition/upward-marking Büchi, **not** arbitrary marking Büchi/Muller/parity; non-CFL proof symbolic | §6.3–6.6: positive table open (`O-W10C-1`), Dickson argument non-effective, finite diagnostics only, no periodic-state claim, no physical claim, acceptance-scope caveat |
| W10-D | Finite sites/fibers; `R=𝔹`/`ℝ≥0`; finite-dimensional behavior spaces; declared 3-point CNS subset; **ALT-E remains absent**; no common cohomology/latent-space identification | §11: no cohomology/equivalence, affine-solvability no-go only declared class, W_sep∉Comb inherited, face-target proof scope, prior-art overlap, T14 O2 open, no physical claim |
| W10-E | Saturated 2-truncated order-unambiguous PES ↔ triangle-free typed graph; bounded dictionary `n≤4`/`≤4` edges; family `k=0..2, m=0..4` in lab, all-`k` symbolic | §5.2/§7: no general finite-PES classification; flow/asymmetric 3-event carriers open; ≥2 non-isomorphic bases (not exactly 2); no resource-bounded observer recovery; constant-label family |
| W10-F | Finite graph/DAG/hypergraph carriers with supplied interface `(a,S,f,R,N,Δ)`; edge/arc/hyperedge faults; exhaustive `N=6`, `f≤2`; `β₁`/`β₁^L` finite 1-complex invariants | §6: no representation-invariant value; relative profile classification; fault/carrier scope; planarity not forced; Menger/rotation originals not fetched; no curvature/dimension claim |
| W10-G | Declared synchronous use–decay A6 law on finite directed carriers; symmetric subspace for two-route diamond; bounded rational grid; global route rule; supplied demand | §3/§6: intermediate window `[2η/(2−δ),2η/δ)` unclassified; multi-demand/async/signed profiles open; no universal convergence; internal non-determination; no physical curvature claim |
| W10-H | Declared synthetic turnover-assembly classes, `N∈{74,76,78}`, 40 source skeletons/160 paired fabrics, effective sample caveat, local cooperative isolation only, reuses generator/observer | §6: no honest misses; S4b M margin 0.575 vs 0.55; declared classes only; `turn` classifier partial on nulls; 1-WL pair diagnostic; timestamps local; verifier limits; no physical claim |
| W10-I | Finite Lean cores only; manual correspondence; explicit list of unformalized W9 results; no lab JSON link; finite capability witnesses not W9-A Boolean census | Correspondence/limits: no semantic/support identification, no recovery algorithm, preserved W9-J prose issue, manual lab correspondence, no anti-spectator/generativity conclusion |
| W10-J | Finite well-founded DAG/two-label specialization; general theorems stated with finite-interface/well-foundedness assumptions; support counting basis-relative; post-derivation comparison only to brief/Wave-9 (A/B notes absent in lane worktree) | §4/§6: no positive anti-spectator witness; non-well-founded/infinite-interface cases open; deterministic only; repair assumes surviving records; finite lab; no physical/quantum claim |

**Disclosure assessment.** All notes explicitly distinguish supplied vs derived structure and state boundedness/open items. No lane claims its finite computations prove all-parameter claims; no lane presents a supplied parameter as emergent; no lane claims a positive anti-spectator witness or completion. W10-H's narrow margin and W10-I's manual correspondence are disclosed in the notes and verified here.

---

## 7. Commands, changed files and residual risks

**Only file written by this verification pass:** `notes/computation_as_spacetime/wave10/VERIFICATION_WAVE10.md` (this file). Temporary verification mirror `.w10verify_tmp/` and partial `proofs/lean_mathlib/.lake/` were removed; no official lane file, prior wave, manuscript, Lean source or commit was modified; index remains empty (`git diff --cached --name-only` = 0); `git diff --check` RC 0.

**Representative commands actually run (all from the worktree, relative paths; full logs summarized in §§2–5):**

```bash
git diff --name-status 61833272..HEAD
git diff --stat 61833272..HEAD
git diff --cached --name-only | wc -l
git diff --check
sha256sum claims.tsv manuscript_causal_fabric.md

# mirror copy + lane reruns
cp -a experiments/computation_as_spacetime/wave10/<lane> .w10verify_tmp/...
for each lane: producer -> checker -> unittest/pytest; sha256sum results.json (and W10-C tables)

# W10-H (on copy of official run_eval)
cd experiments/computation_as_spacetime/wave10/W10_H_blinded_round5
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 300 python3 -I -B independent_verify.py <cwd>/.w10verify_tmp/run_eval_copy_pre
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 180 python3 -I -B audit_blinding.py --run-dir <cwd>/.w10verify_tmp/run_eval_copy_pre
PYTHONDONTWRITEBYTECODE=1 timeout 180 python3 -m pytest -q -p no:cacheprovider

# W10-H frozen/commitment/blinding/evaluation/check inspection
python3 - <<'PY'  # parsed PREREGISTRATION frozen block, commitments, protocol_log, evaluation, blinding_audit
...
PY

# W10-I static validation + dependency probe
python3 - <<'PY'  # parsed cf_verify_w10.json, checked anchors/counts/docs/source scan
...
PY
cd proofs/lean_mathlib
TMPDIR=<cwd>/.w10verify_tmp/tmp timeout 25 lake env lean --version   # RC 124; dependency materialization blocked
```

**Residual risks/gaps.**

1. **G1 (W10-H):** committed `run_eval/verification.json` hash `fe9c74c9…` ≠ note/README hash `0c77b35a…`; file was regenerated at `11:45:46` after the official eval (`11:31:26–11:31:28`) and embeds a timestamp. Evaluation data, commitments, blinding audit and all 11 protocol-bound artifact hashes are intact and match. The note's recorded verification hash is stale; the strict "official run_eval untouched" claim is not satisfied for this one verifier-output file. Fix recommendation: either omit `verified_utc` from hashed artifacts or record the actual committed hash and disclose the regeneration.
2. **G2 (W10-I):** full Lean compile/axiom gate not rerun here; `.lake`/Mathlib dependency cache absent and dependency materialization timed out in the 25-minute timebox. Existing `cf_verify_w10.json` is internally consistent and cross-checked statically (24 modules/2237 constants/1311 theorems/1036 probes/0 violations/17 anchors/no forbidden raw tokens); independent compiler confirmation remains pending in an environment with the Mathlib cache.
3. **No other lane-hash mismatch:** W10-A/B/C/D/E/F/G/J all match recorded hashes (W10-J internal canonical digest matches; its file SHA differs by design because the note reports the canonical digest).
4. **No prior-wave/manuscript/claims drift:** `claims.tsv` and `manuscript_causal_fabric.md` equal their `61833272` blobs; only authorized Wave-10 paths changed.
5. **No external literature re-retrieval:** this pass verified artifacts and internally reported evidence labels; it did not re-fetch external primary sources or re-audit the mathematical proofs beyond what the lane notes/labs record. Scope/limits statements were checked against the notes themselves; prior-wave references remain inherited.
6. **Overall programme:** not completed; no Wave-10 open item is closed by this verification pass.

---

*Verification conclusion: **PASS-with-gaps** — all ten lane computations and recorded hashes reproduce, scope/preservation is intact, and notes are honest about supplied assumptions, boundedness, failures and open items; the two gaps are the stale/timestamp-regenerated W10-H `verification.json` hash and the unrerun W10-I full Lean gate due to the absent dependency cache.*

---

## 8. Post-audit addendum (2027-01-02)

*The historical verification text above is preserved unedited; this addendum records resolutions established in the Wave-10 audit-fix pass, documented in `W10_AUDIT_FIXES.md` and integrated into the affected lane notes/READMEs and `SYNTHESIS_WAVE10.md`.*

- **G1 / E3 (W10-H verification snapshot) — resolved.** The official `run_eval/verification.json` has been restored from the retained lane worktree to the exact official 11:31 snapshot: SHA-256 `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031`, `verified_utc=2027-01-02T11:31:30.867188Z`, matching the W10-H note/README hash and the official evaluation window (`evaluation.json` `generated_utc=2027-01-02T11:31:28.780635Z`; `protocol_log.phase_order` completion `2027-01-02T11:31:28.963354Z`). All 11 files listed in `protocol_log.artifact_hashes_final` match their on-disk SHA-256. The earlier `fe9c74c9…` file was caused by running `independent_verify.py` directly on live `run_eval` during integration verification (the report embeds `verified_utc`, so its file hash is timestamp-volatile); it is not part of the official record. No `run_eval` file was modified during the audit-fix pass, and `independent_verify.py` was not run against live `run_eval`.
- **G2 (W10-I Lean full gate) — resolved.** The full Lean verifier subsequently passed in the integrated main checkout: 24/24 modules, 2237 audited constants, 1311 theorem constants, 1036/1036 public-theorem axiom probes, 0 forbidden/advisory hits, 0 violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`. This independently confirms the inherited `cf_verify_w10.json` snapshot; the snapshot remains timestamp/build-path-volatile and unchanged.
- **E4 (path provenance) — noted, artifacts unchanged.** `run_eval/protocol_log.json` and `W10_I_lean/cf_verify_w10.json` embed the original isolated lane worktree roots in recorded command/cwd paths; this is generation provenance only, all recorded hashes are preserved, and the W10-H/W10-I notes and READMEs now state how to rerun from repository-relative paths.
- **G4 (W10-H counts) — clarified.** `verification.json` reports `n_checks=63`, `n_verified_checks=20` (protocol/extra verifier predicates), `n_statuses_recomputed=63`; the W10-H note/README and synthesis now state both counts and do not describe 20 verifier checks as 63 independent checks.
- **E1/G5, G1, E2, G3, G2 (W10-A/W10-B/W10-F math/reporting) — corrected in lane notes and synthesis** as documented in `W10_AUDIT_FIXES.md`: W10-A `MR3` tolerance is `O(log n)` and Theorem 5.2 carries the explicit design-class projection compatibility hypothesis; W10-B relativizes `OG_0/Nov` claims for `O`-effective/external-stream data and separates the ceiling from the fixed-program gadget reduction in Theorem 6.1(1); W10-F replaces the false `K3,3−e` witness with a genuine edge-maximal graph, weakens the overbroad monotone corollary, and corrects the single-atom fiber count to 2. No lab `results.json`/table/Lean-source/official `run_eval` hash changed; W10-A/B/F tests and W10-H pytest rerun clean (see `W10_AUDIT_FIXES.md`).
