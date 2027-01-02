# Wave-11 Final Post-Synthesis Verification

*Independent final verification of Wave 11 at HEAD `67f6e336c4c71644727672f7482426361926f29a` (isolated worktree `pi-worktree-df0db5ea-3141-4702-bb6b-f086a3358098-s0-0`), prior-wave baseline `804a839c` (Wave 10). Verifier: `research-worker` subagent. Date: 2027-01-02. Read first: `DIRECTION.md` in full, `WAVE11_BRIEF.md`, `SYNTHESIS_WAVE11.md`, `STATUS_WAVE11.md`, `ADVERSARIAL_REVIEW_WAVE11.md`, `VERIFICATION_WAVE11.md` (+ post-audit addendum), `W11_AUDIT_FIXES.md`, `ORCHESTRATION_LOG.md`, `manuscript_causal_fabric.md` Draft 0.11 (header, change-log row 0.11, §20, and preservation of §§1–19), all W11-A–J notes and lane READMEs/results, and W11-H Lean source/integration/docs/report. Only this note was written; no lane/prior/manuscript/status/Lean source/official `run_eval`/log file was edited; no commit; no staged files.*

**Evidence labels.** **[H]** file/JSON/hash read back in this pass; **[E]** exact command rerun in this pass (on a mirror where mutating); **[V]** protocol/evaluation/verifier JSON independently parsed/checked; **[R]** residual risk/verification limitation; **[O]** open item. Counts of checks, tests, modules, constants, theorems, probes, hashes and lanes below are reproducibility/audit evidence only, not progress on the central question of `DIRECTION.md`.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation — distinctions maintained through interventions, transformations continuing, new organization arising and interacting without annihilation — and which global causal/spacetime structures are compatible with local computational relationships? This final pass does not reopen the mathematics; it verifies that the Wave-11 artifacts claiming to address this question are in scope, preserved, reproducible, hashed correctly, honestly scoped and mutually consistent after synthesis, adversarial review, audit fixes, status ledger and Draft 0.11.
2. **Alternatives and assumptions held open.** The ten lanes are declared finite/parametric specializations: asynchronous consumptive reaction/assembly worlds (W11-A); template-free catalytic copy/repair on bounded-degree and low-diameter carriers (W11-B); a finite-seed retaining term-grammar closure (W11-C); finite graph intervention/response carriers (W11-D); a 16-state local binary-site world (W11-E); a deterministic single-token heterogeneous carrier (W11-F); locally generated catalytic-rewrite histories (W11-G); finite Lean cores of W10-G/W10-J (W11-H); a port-event causal fabric (W11-I); and a cross-disciplinary source ledger with finite controls (W11-J). No primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate, observer frame or quantum-gravity/curvature/agency/selection claim is installed or verified. Logical viability is not evolutionary selection; low diameter is not dimension; existence in the fabric is not observer accessibility.
3. **What counts as pass, boundary or failure for this pass.** *Pass:* authorized scope/preservation intact; every executable lane reproduces recorded counts and byte-identical post-audit result hashes from mirrored copies; W11-G official snapshot untouched with honest miss disclosed and protocol-bound hashes/blinding audit verified; W11-H report/anchors/docs validate and the full Lean verifier passes; audit corrections E1–E7/G1–G4 applied and historical text preserved; language remains non-completion/no-physical-claim and counts are not treated as progress. *Boundary:* disclosed finite/declared-class limits, the preserved W11-G miss, Lean manual correspondence/provenance paths, and minor documentation residues. *Failure:* non-reproducible hash/count, altered official `run_eval`, unauthorized/prior-wave edit, hidden post-reveal tuning, missing/stale official record, staged/untracked leftovers, or counts treated as conceptual progress.
4. **How proxy progress is avoided.** The load-bearing tests are exact reproduction, preservation, protocol/commitment/blinding integrity, honest-miss preservation, full Lean verification, audit-correction consistency, and whether scope/limits/non-completion language is intact. The counts below (95/95, 43/43, 25 modules, 2411 constants, 1404 theorems, 1097 probes, 55 checks, etc.) are audit evidence only; no lane, theorem, check, test, module or hash count is treated as conceptual advance.
5. **Unresolved / redirection.** This verification does not close any Wave-11 open item. No single Wave-11 world jointly achieves sustained turnover, robust active-component repair and unbounded cumulative structural/interface growth from one fixed finite supporter; no supplied-structure-free anti-spectator witness, intrinsic geometry value, common coupling law or intrinsic object ontology is established; the overall program remains **not completed**.

---

## 1. Verdict

**PASS-with-gaps (minor documentation inconsistencies only; no artifact, scope, preservation, reproducibility, protocol, audit-correction or Lean defect found).**

- **Repository hygiene/scope: PASS.** Since `804a839c`, exactly **84 paths** changed: **62** under `experiments/computation_as_spacetime/wave11/`, **17** under `notes/computation_as_spacetime/wave11/`, **4** authorized Lean paths (`Wave11Formal.lean` new; `Integration.lean`, `README.md`, `CORRESPONDENCE.md` modified), and `manuscript_causal_fabric.md`. No disallowed path; prior waves and `claims.tsv`/`claims_round*.tsv` byte-identical; `git diff --check` RC 0; 0 staged files; 0 untracked files after cleanup; 0 symlinks.
- **Nine executable lanes (W11-A–F, I, J + W11-G protocol): PASS.** All producer/checker/test commands reran RC 0 on mirrored copies; every mirrored `results.json` was byte-identical to the official post-audit artifact and matched the hash in its note/README/status/manuscript.
- **W11-G blinded Round 6: PASS (with the preserved honest miss).** Official evaluation: **55 checks, 54 pass, 1 fail** (`h3_census1_cx_exact_blind`), `n_failures=1`, `failures=["h3_census1_cx_exact_blind"]`, `prereg_all_checked_pass=false`; official verification `ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, **no `failures` key**; SHA-256 `4bb0554e…3c44cae9`; 11/11 protocol-bound hashes and 12/12 blinding checks verified; copy-only verifier only; 4 pytest pass; official `run_eval` untouched (18-file manifest identical before/after).
- **W11-H Lean: PASS.** Static validation succeeded and the full verifier reran independently in this worktree: **`passed=true`, `failures=[]`, 25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 public-theorem probes, 0 violations**, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; 30 theorem/lemma declarations and 19 integration anchors resolve; docs consistent; preserved report unchanged.
- **Audit corrections and historical preservation: PASS.** E1 independently confirmed (24/32 standard 4-cycles via direct enumeration and trace identity `tr(A^4)=2E+2Σd(d−1)+8C4`; traces 640/704). E2–E7/G1–G4 applied; W11-G hash/field transcription corrected; W11-H/J coverage audited; `ADVERSARIAL_REVIEW_WAVE11.md` preserved unedited; `VERIFICATION_WAVE11.md` historical text preserved with an append-only addendum; stale pre-audit hashes occur only in explicit supersession/historical records.
- **Language/open items: PASS.** All ten notes have orientation records citing `DIRECTION.md`, supplied-vs-derived accounting, explicit limits/open items, non-completion and no-physical-claim language. Counts are labelled audit/attestation evidence, not conceptual progress.
- **Gaps (documentation only, non-blocking).**
  1. `SYNTHESIS_WAVE11.md` retains two residual `λ(G)` occurrences for the doubling constant in the D5 statement (lines 51 and 120) where post-E6 `W11-D_derived_geometry.md` uses `Λ_dbl(G)` and the same synthesis line says `Λ_dbl`/`λ_2`/`λ(a,S)` are kept distinct. No theorem, lab result or manuscript §20 value is affected.
  2. `VERIFICATION_WAVE11.md` says the W11-G official `run_eval` manifest has **17 files** (lines 51, 80, 215); the actual manifest has **18 files** (`find … -type f`). Manifest contents were identical before/after all checks and `run_eval` is unchanged since commit `8f079c9a`; only the historical count is inaccurate (preserved unedited per rules).
  3. W11-D and W11-E READMEs do not repeat their `results.json` SHA-256; the hashes are in the lane notes, status table and Draft 0.11 and were verified. Not a defect, recorded for completeness.
  4. W11-H preserved report embeds absolute compile/warning paths rooted at generation worktree `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0` (documented provenance); only `generated_utc` and compile-provenance paths differ in this worktree's rerun report.

---

## 2. Repository hygiene, scope and preservation

All commands from the worktree root with relative paths. Working tree HEAD `67f6e336`; baseline `804a839c`.

| Check | Exact command | Observed |
|---|---|---|
| Changed paths vs Wave-10 baseline | `git diff --name-only 804a839c HEAD \| wc -l` and grouping | **84**: 62 experiments/wave11 + 17 notes/wave11 + 4 authorized Lean + 1 manuscript |
| Authorized-path filter | `git diff --name-only 804a839c HEAD \| grep -v -E '^(notes/computation_as_spacetime/wave11/.*\|experiments/computation_as_spacetime/wave11/.*\|proofs/lean/CausalFabric/(Wave11Formal\.lean\|Integration\.lean\|README\.md\|CORRESPONDENCE\.md)\|manuscript_causal_fabric\.md)$'` | **NONE** |
| Prior waves preservation | `git diff --stat 804a839c HEAD -- notes/computation_as_spacetime/wave{1..10} experiments/computation_as_spacetime/wave{1..10}`; tree-hash compare | empty; identical tree hash `f541624123b02660fccce2807ea82d4cc3d84283077248f9019b9784257d7b36` |
| Prior key files | `git diff --quiet 804a839c HEAD -- claims.tsv claims_round23.tsv claims_round24.tsv claims_round25.tsv claims_round26.tsv STATUS.md README.md DIRECTION.md AGENTS.md COMPUTATION_AS_SPACETIME_PROGRAM.md manuscript_necessary_spacetime.md manuscript_necessary_organization.md` | all RC 0 (byte-identical) |
| Whitespace/conflict | `git diff --check` | RC 0, no output |
| Staged / untracked | `git diff --cached --name-only \| wc -l`; `git status --porcelain=v1` | 0 staged; clean after cleanup (only final note before this file) |
| Symlinks | `find notes/computation_as_spacetime/wave11 experiments/computation_as_spacetime/wave11 -type l \| wc -l` | 0 |
| Manuscript §§1–19 | `git diff -U0 804a839c HEAD -- manuscript_causal_fabric.md \| grep '^@@'`; word-diff scan | only header line 3 (`0.10`→`0.11`, Wave-11/§20 wording), inserted change-log row at line 392, appended §20 at line 962; §§1–19 otherwise byte-identical (`960` baseline lines preserved) |
| Draft 0.11 consistency | read header, change-log row 0.11, §20; compare against status/synthesis/lane values | consistent: 9 lanes + Lean/Synthesis; 24/32 4-cycles; 54/55 one honest miss; 25/2411/1404/1097/0; post-audit hashes; final verification pending lines only |
| Official experiment manifest | 62 files under `experiments/computation_as_spacetime/wave11` at start; mutating reruns confined to `.w11final_tmp` mirror | official tree unchanged; status clean after cleanup |

**Scope.** No Wave-11 status/manuscript file was edited by this pass; `STATUS_WAVE11.md`, `ORCHESTRATION_LOG.md` Dispatch 6 and Draft 0.11 carry "final post-synthesis verification pending" and are consistent with this note being the pending record. No prior wave, claims file, Lean source or official `run_eval` file was modified.

---

## 3. Executable lane reruns (mirrored copies only)

Method: `cp -a experiments/computation_as_spacetime/wave11/W11_* .w11final_tmp/experiments/computation_as_spacetime/wave11/`; ran with `PYTHONDONTWRITEBYTECODE=1` and bounded `timeout 300` inside each mirrored directory. Official artifacts were never written. All commands exited 0.

| Lane | Exact commands (in mirrored lane directory) | Observed results | Official results SHA-256 (MATCH) |
|---|---|---|---|
| **W11-A** | `python3 w11a_lab.py`; `python3 check_w11a.py`; `python3 -m unittest -v test_w11a.py` | checker `checks_total=95 checks_passed=95` / `CHECK OK`; `Ran 11 tests … OK` | `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4` |
| **W11-B** | `python3 w11b_lab.py`; `python3 -m unittest -v tests/test_w11b.py` | producer `checks: 9 / 9`; `Ran 8 tests … OK` | `3e267c9d3763c8e54f8fbb406daeabe4d66b850ab434eb4b776adde3b4019d80` |
| **W11-C** | `python3 w11c_lab.py results.json`; `python3 check_w11c.py results.json`; `python3 -m unittest -v test_w11c.py` | checker `43 total, 43 passed, 0 failed`, digest `7d21fb99…0e2f3b`; `Ran 6 tests … OK` | `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee` |
| **W11-D** | `python3 w11d_derived_geometry.py`; `python3 -m unittest -v tests/test_w11d_derived_geometry.py` | producer `checks: 17/17`; `Ran 11 tests … OK` | `2290879e93a1f3b5e7555b170b66cd3f39d8c69407770be37905d5ab53b76f5b` |
| **W11-E** | `python3 w11e_lab.py`; `python3 check_results.py`; `python3 -m unittest -v test_w11e.py` | producer `checks: 28 / 28 all_checks_pass= True`; checker `INDEPENDENT CHECK: 37 / 37 passed; ok= True`; `Ran 5 tests … OK` | `495f5db8425044c5c4d1a6d4542ca66d31de7ce9ad464b4bdcb974c3c44fbe21` |
| **W11-F** | `python3 w11f_lab.py`; `python3 -m unittest discover -s tests -p 'test_*.py' -v` | producer `checks_passed: 5, checks_total: 5`; `Ran 7 tests … OK` | `7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900` |
| **W11-I** | `python3 pef_lab.py`; `python3 independent_check.py` | producer `n_checks 27, n_pass 27, all_checks_pass true`; checker `passed 36, failed []`, `results_json_file_sha256` matches | `dcd0ce76b97d8dd3d9695228deb7e081efbc9e42c2da4904aa7f9646655f2549` |
| **W11-J** | `python3 w11j_lab.py` | producer RC0, byte-identical `results.json`; `all_checks_pass=True`, 8/8 check flags true | `a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004` |

**Cross-checks [H]/[E].** Every executed `results.json` hash matches the full hash recorded in its lane note (W11-D/E hashes are in notes; their READMEs omit hashes) and in `STATUS_WAVE11.md`/Draft 0.11. W11-A exact rows confirm 7 settings (`P2_m2..m5`, `C3_m2..m3`, `P3_m2`), including `P2_m5` 5,489 states, 13 terminals, 57,152,640,943,766 maximal runs; noise control declares `mass_conserved=false`. W11-B producer `all_checks_pass=true`. W11-I `results.json` contains `Dbl`/`rule_scheme`, `input_ports_per_event=1`, `output_ports_per_event=1`, `arity_bound_b=2`, `ports_within_declared_bound=true`. W11-E `results.json` contains both encoding-specific and logical-bit predicates/flags (`bit1_from_1111_Rcopy`, `bit1_from_1010_Rcopy`, `bit0_from_0000_Rcopy`, `alt_1010_Rcopy`). W11-C `results.json` has recurrence/closure/profile/repair/external-control fields; all independent checks pass.

---

## 4. W11-G — blinded Round 6 protocol, hashes and copy-only verification

Official artifacts under `experiments/computation_as_spacetime/wave11/W11_G_blinded_round6/run_eval/` were read only. `audit_blinding.py` and `independent_verify.py` ran **only against a byte copy** of `run_eval` under `.w11final_tmp`; the live official `run_eval` was **never** passed to either verifier. Official manifest (18 files) before vs after all operations: byte-identical.

**Official fields [V]/[H].**
- `run_eval/evaluation/evaluation.json` (SHA-256 `e6f4e74ca3d4f502b695197a630b76d81ca076ffa90f581b57b7d1f942a25b17`): `n_checks=55`, status map has **54 `"pass"` and 1 `"fail"`** (`h3_census1_cx_exact_blind`), `n_failures=1`, `failures=["h3_census1_cx_exact_blind"]`, `prereg_all_checked_pass=false`, `n_sources=40`, `n_examples=160`.
- `run_eval/verification.json` (SHA-256 `4bb0554ed551b80f47713c5bbd8436b8d9b8949e745405057af0a3023c44cae9`; unchanged): `ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, **no `failures` key**, `status_mismatches=[]`, `metric_mismatches=[]`, `verifier_self_hash = verifier_prereg_hash = 2c1c0dad…5a91a7da`.
- Frozen preregistration `PREREGISTRATION.md` SHA-256 `ea9cae1d49b0d776fc4ed9e397c6c781673396573a8b62d35a952e4c9f75159c`; actual `evaluator.py` SHA-256 `8ee6e09f548ca2c202261df9646038917005f4bd1f1f7dfe43195f228295f8ed` (matches prereg frozen block and protocol log; the old `627df08a…` appears only in explicit historical-correction prose).
- Salt commitment independently checked: `SHA-256(bytes.fromhex(salt_hex))` equals `salt_reveal.salt_sha256` and `truth_commitment.salt_commitment_sha256`.
- `run_eval/blinding_audit.json` SHA-256 `4f2210a127afccd9e6b23c988daa9c46ae33b181aefc7d28962baf53d2932fc6`; `ok=true`; **12/12** checks true.
- `run_eval/protocol_log.json` SHA-256 `d445e49c6701582fcebaa8975e2676b6a21c26915c5423c2dc5b2f0614c036a1`: **11** `artifact_hashes_final` entries; all 11 recomputed file hashes match (0 mismatches).
- `run_eval` unchanged since lane integration commit `8f079c9a` (`git diff --stat 218b89ee HEAD -- run_eval` and `7f80f8f7 HEAD -- run_eval` empty).

**Commands and outputs [E].** From the mirrored lane directory (no live official writes):
- `python3 -m pytest -q` → `4 passed in 0.05s`.
- `python3 -I audit_blinding.py --run-dir <byte copy of run_eval>` → exit 0, `ok=true`, 12/12 checks true.
- `python3 -I independent_verify.py <byte copy of run_eval>` → exit 0, `{"metric_mismatches": 0, "n_checks": 31, "n_statuses_recomputed": 55, "ok": true, "status_mismatches": 0, "verifier_self_hash": "2c1c0dad…5a91a7da"}`. (The copy's `verification.json` acquires a new `verified_utc`, so its byte hash differs from the official snapshot; the official snapshot remained `4bb0554e…3c44cae9`.)
- **Reporting discipline:** the record is 54 of 55 pre-registered checks pass with one honest miss; verifier `ok=true` is protocol/status success, not an all-pass claim; effective independent units are 40 sources (160 derived worlds, not 160 i.i.d.); this verification never treats the result as all-55-pass.

**Gap [H]:** `VERIFICATION_WAVE11.md` lines 51, 80 and 215 state the official `run_eval` manifest has 17 files; actual count is 18. The manifests before/after are identical and `run_eval` is untouched; only the historical count is inaccurate.

---

## 5. W11-H — Lean cores: static validation and full verifier rerun

**Static validation [H].**
- Files on disk under `proofs/lean/CausalFabric/`: **25** `.lean` modules; preserved report `experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json` module list equals disk module set exactly (25/25, no extra/missing).
- `Wave11Formal.lean` SHA-256 `cc5729f4a9410a6bc55b050774627ffe27c05f10107ad47258b0b901335e60d5`; `Integration.lean` `3dd755b3fa3d01d4be0f0e8bb45a2ee23dbaf8a6b687787c17af5b32df943352`; `README.md` `9b3a51a720b6e030694d9f27b7325c68ebf1856712f53729d56a140344613449`; `CORRESPONDENCE.md` `1b46932cc3fb56ff819efe0de90c7872b0a57e64be5003e200d2c1f459073c1f`; preserved report `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797` (unchanged after this pass).
- Report fields: `passed=true`, `failures=[]`, 25 modules, `axiom_audit.checked_constants=2411`, `axiom_audit.theorems=1404`, `axiom_audit.violation_count=0`, allowed `["propext","Classical.choice","Quot.sound"]`; `print_axioms.requested=1097`, `observed=1097`, `missing=[]`, `violations=[]`; `static_scan={files_scanned:25, forbidden_hits:[], advisory_hits:[], status:"pass"}`; `topology.status="pass"`, `integration.status="pass"`, `compile.all_ok=true`.
- `Wave11Formal.lean` has **30** `theorem`/`lemma` declarations; `Integration.lean` has **19** explicit `CausalFabric.Wave11Formal.*` `#print axioms` anchors (11 `Maintenance.*`, 8 `Information.*`), every anchor name resolving to a declaration in `Wave11Formal.lean`.
- Docs `README.md`/`CORRESPONDENCE.md`/`W11-H_lean_cores.md` consistently record 25/2411/1404/1097/0, allowed axioms, manual correspondence/gaps, W10-G `g=0` precision, and generation-worktree provenance of the preserved report.

**Full verifier rerun in this worktree [E].** Initially `proofs/lean_mathlib/.lake` was absent. Materialized the pinned Mathlib cache inside the project (ignored, removed after):
```bash
mkdir -p proofs/lean_mathlib/.lake/tmp
( cd proofs/lean_mathlib && MATHLIB_CACHE_DIR=.lake/cache XDG_CACHE_HOME=.lake/xdg TMPDIR=.lake/tmp lake exe cache get )
# rc 0; 9211 cache files decompressed (8.2G)
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out .w11final_tmp/lean/cf_verify_w11_rerun.json
| tail -n 1
```
Verifier exited **0**, summary `# summary: PASS`: `passed=true`, `failures=[]`, `generated_utc=2027-01-02T18:30:05Z`, **25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 probes, 0 violations**, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; `static_scan` 25 files, 0 forbidden/0 advisory; `topology.status=pass`, `integration.status=pass`, `compile.all_ok=true`. Comparison with the preserved report: all fields equal except `generated_utc` and `compile.per_module[*].command`/`output_tail` absolute generation/temp paths (preserved report root `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`; rerun root this worktree). Official `cf_verify_w11.json` was not overwritten; temporary mirror and `.lake` cache were removed.

---

## 6. Audit corrections, historical preservation and stale-claim check

- **E1 (W11-D 4-cycle counts) independently confirmed [E].** Direct 4-vertex enumeration on `C4□C4` and `circ16(1,5)` gives **24** and **32** simple unoriented 4-cycles; `E=32`, degrees 4, and the standard identity `tr(A^4)=2E+2Σd(d−1)+8·C4` give `64+384+192=640` and `64+384+256=704`. The review's 48/56 omitted a factor 2 on `Σd(d−1)`. `W11-D_derived_geometry.md` D7 states the identity and enumerates; the test adds a direct enumeration assertion; W11-D 11 tests pass; non-isomorphism survives.
- **E2–E7 [H].** E2: W11-A Theorem 1(4) now uses the terminal `A_v=1` ⇒ later `R2`/`R5`-from-`v` (or `R5` arrival) argument; old false sentence occurs only in historical review/audit records. E3: W11-C title/headline/abstract/README explicitly qualify as finite-seed retaining term-grammar closure over supplied `{e,s,p}`, unbounded token-count/retention cost, fixed-budget cap `q_b`, two-token leaf-deletion absorbing failure, not semantic novelty/anti-spectator/W10-B escape. E4: W11-I declares the finite parametric meta-schema `Dbl[X]:X↦XX` with 1-in/1-out ports (`arity_bound_b=2`) and growing label cost; results JSON contains the scheme/port fields; 27/27 and 36/36 pass. E5: W11-A noisy control declared exogenous token-relabeling process, not a rule-instance world; results/note/checker record mass non-conservation (`initial_mass=8`, range 8–22, max drift 14). E6: W11-D uses `Λ_dbl` (doubling), `λ_2` (spectral gap), `λ(a,S)` (cut distance); W11-B separates Moore `M(4,r)=2·3^r−1` from exact square-lattice ball `1+2r(r+1)`. E7: W11-E defines `τ_A^enc`/`τ_B^enc` and `τ_bit1`/`τ_bit0`; both variants reported in note/results (`B_1` fails same-codeword target under `R_copy` but reaches `τ_bit1` via `1111`).
- **G1–G4 synthesis updates [H].** `SYNTHESIS_WAVE11.md` carries the post-audit integration note, conservation/bounded accumulation and partial active repair (`55/62`; `1,360,012/1,376,364`), standard/convergent copy/hitting-set characterization, W11-C retention/grammar price, W11-E finite witness, W11-F single-token limit, `Q4≅C4□C4`, W10-G `g=0` precision, and post-audit hashes.
- **W11-G corrections [H].** Note/README carry 54-of-55 with `h3_census1_cx_exact_blind`, `prereg_all_checked_pass=false`, verifier `ok=true`/31/31/55 with `evaluator_failures` and no `failures` key, effective sample 40, and corrected evaluator hash `8ee6e09f…5295f8ed`. Official `run_eval` and hashes unchanged.
- **W11-H provenance / W11-J coverage audit [H].** Note/README/CORRESPONDENCE record preserved report generation-worktree paths as provenance; preserved report hash unchanged. `W11-J_cross-disciplinary_transfer.md` S2 records Dittrich & Speroni di Fenizio as arXiv `q-bio/0501016` v1 **12 January 2005**, journal *Bull. Math. Biol.* 69(4):1199–1231 (2007), DOI `10.1007/s11538-006-9130-8`, with the local 7-page PDF copy headed 22 June 2005. Bounded external spot-check this pass (`fetch_content` on `https://arxiv.org/abs/q-bio/0501016`, stored response `myerhh9gnmpwb0`) confirms v1 Wed, 12 Jan 2005 and the 2007 journal reference/DOI. Other ledger sources remain explicit `[P]/[P-A]/[S]/[I]` self-reports, not upgraded here.
- **Historical preservation [H].** `git diff --stat 218b89ee HEAD -- notes/computation_as_spacetime/wave11/ADVERSARIAL_REVIEW_WAVE11.md` empty (review preserved unedited). `VERIFICATION_WAVE11.md` diff from `218b89ee` is 16 insertions/0 deletions (dated post-audit addendum appended; all historical text preserved).
- **Stale-claim scan [H].** Pre-audit hashes (`81264793…`, `b08e8cba…`, `d5ed4de1…`) occur only in explicit "superseded/pre-audit" records in notes/verification/synthesis/status. `627df08a…` occurs only in explicit historical-correction prose. `48/56` occurs only as the refuted reviewer count/correction context. No live note/status/manuscript claims all-55-pass or claims the review's 48/56 as fact. Two residual documentation slips remain: (i) `SYNTHESIS_WAVE11.md` lines 51/120 still write `λ(G)` for doubling despite E6 `Λ_dbl`; (ii) the historical `VERIFICATION_WAVE11.md` 17-file count vs actual 18.

---

## 7. Language: open items, non-completion and no-physical-claim

- All ten lane notes include an orientation record citing `DIRECTION.md`, a supplied-vs-derived accounting, explicit finite/declared-class limits, unresolved/open items, and no-completion/no-physical-claim language. W11-A–F, I, J notes explicitly label check/test/state/theorem counts as audit/verification evidence only (e.g. W11-A §0.4/README, W11-D §0.4, W11-F §0.4, W11-H "attestation counts, not research progress", W11-G count discipline, W11-J §0.4).
- `STATUS_WAVE11.md`, `SYNTHESIS_WAVE11.md` §10–§11, `ORCHESTRATION_LOG.md` and Draft 0.11 §20 consistently state: the overall program is **not completed**; no supplied-structure-free open-ended organization or anti-spectator witness; no jointly self-maintaining/generative single world; no verified positive ULRF table; no forced intrinsic geometry value; no common CTX/CNS cohomology or ALT-E; no general minimum-base classification; no improved premium ratio; no endogenous coupling selection/dynamics; no physical, quantum-gravity, curvature, Lorentzian, spatial-dimension, agency, selection or novelty claim. Low diameter ≠ dimension, graph connectivity/cycle rank ≠ curvature, existence in fabric ≠ observer accessibility, syntactic dependency ≠ effective dependence/realized correlation.
- W11-G is never reported as all-pass in live notes/status/manuscript: it carries 55 checks with 54 pass and one preserved miss, verifier `ok=true` distinguished from all-preregistered-pass, 40 effective sources. W11-H is formalization attestation only with manual correspondence and no constructive organization/geometry conclusion. Counts are repeatedly labelled audit evidence only.

---

## 8. Discrepancies, gaps, residual risks and open items

**Discrepancies (both non-blocking documentation-only; no artifact/hash/count defect):**
1. `SYNTHESIS_WAVE11.md` lines 51 and 120 retain `λ(G)` for the doubling constant in the D5 summaries; post-E6 W11-D uses `Λ_dbl(G)` and the synthesis itself says `Λ_dbl`/`λ_2`/`λ(a,S)` are distinct. Recommend a future prose-only correction; do not alter official artifacts/results.
2. `VERIFICATION_WAVE11.md` (historical + addendum) says the official W11-G `run_eval` manifest has 17 files; actual is 18. The manifest content was identical before/after all checks and `run_eval` is unchanged since `8f079c9a`; historical text is preserved unedited per instructions.

**Known gaps/residual risks (as recorded, not failures):**
1. W11-G honest calibration-band miss (`h3_census1_cx_exact_blind`, 54 of 55 checks; `prereg_all_checked_pass=false`); effective sample 40 sources (160 derived worlds); declared synthetic classes not dynamical trajectories; verifier replay reuses `generator.py`/`observer.py`; local cooperative isolation only; 2-WL untested.
2. W11-H formalizes W10-G/W10-J finite cores only, with manual correspondence and no lab JSON link; unrestricted reconstruction repair criterion; supplied phase bit; no W11-A/B/C/D/E/F/I constructive cores; preserved report embeds generation-worktree absolute paths as provenance.
3. W11-J literature ledger has many abstract/secondary/search-level entries with explicit labels; only the Dittrich date/arXiv/journal metadata was spot-checked this pass; no novelty/priority claim.
4. W11-A conservation `S=M` and bounded accumulation, schedule-dependent partial active-A repair; W11-B/W11-I standard/elementary copy-percolation/hitting-set/order facts; W11-C retention/non-conservation price, supplied `{e,s,p}`, fixed-budget cap `q_b`, two-token absorbing failure; W11-D graphical carrier/prior-art conditionals, no representation-invariant geometry value; W11-E 16-state finite witness; W11-F single-token finite carrier.
5. Overall open question: no single finite supporter-indexed local world jointly achieves sustained active turnover, robust active-component/structure repair and unbounded cumulative structural/interface growth; the next-cycle joint-realization/tradeoff question in `SYNTHESIS_WAVE11.md` §9.1 remains `[O]`. Overall program not completed.

**Verification limits.** This pass independently reran all lane producers/checkers/tests on mirrors, the W11-G copy-only blinding audit/verifier and pytest, and the full W11-H Lean verifier; it did not re-fetch every external primary source in W11-J/D/B ledgers, did not re-derive every lengthy hand proof, and did not run `independent_verify.py` or `audit_blinding.py` on live official `run_eval` (by design). Official artifacts were never overwritten.

---

## 9. Commands run and changed files (summary)

Representative exact commands (all from worktree root; mirror in `.w11final_tmp`, removed after):
```bash
git rev-parse HEAD; git status --porcelain=v1; git diff --cached --name-only | wc -l
git diff --name-only 804a839c HEAD | wc -l; git diff --stat 804a839c HEAD
git diff --quiet 804a839c HEAD -- claims.tsv ...; git diff --check
find experiments/computation_as_spacetime/wave11 -type f -print0 | sort -z | xargs -0 sha256sum
# lane reruns on cp -a mirror, PYTHONDONTWRITEBYTECODE=1, timeout 300:
#  W11-A: python3 w11a_lab.py; python3 check_w11a.py; python3 -m unittest -v test_w11a.py
#  W11-B: python3 w11b_lab.py; python3 -m unittest -v tests/test_w11b.py
#  W11-C: python3 w11c_lab.py results.json; python3 check_w11c.py results.json; python3 -m unittest -v test_w11c.py
#  W11-D: python3 w11d_derived_geometry.py; python3 -m unittest -v tests/test_w11d_derived_geometry.py
#  W11-E: python3 w11e_lab.py; python3 check_results.py; python3 -m unittest -v test_w11e.py
#  W11-F: python3 w11f_lab.py; python3 -m unittest discover -s tests -p 'test_*.py' -v
#  W11-I: python3 pef_lab.py; python3 independent_check.py
#  W11-J: python3 w11j_lab.py
# W11-G on mirrored lane + byte copy only:
( cd .w11final_tmp/.../W11_G_blinded_round6 && python3 -m pytest -q )
python3 -I audit_blinding.py --run-dir <copy>
python3 -I independent_verify.py <copy>
# W11-H static + full verifier (cache materialized under proofs/lean_mathlib/.lake, then removed):
( cd proofs/lean_mathlib && MATHLIB_CACHE_DIR=.lake/cache XDG_CACHE_HOME=.lake/xdg TMPDIR=.lake/tmp lake exe cache get )
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out .w11final_tmp/lean/cf_verify_w11_rerun.json
# cleanup and final hygiene
rm -rf -- .w11final_tmp proofs/lean_mathlib/.lake
git status --porcelain=v1; git diff --check; git diff --cached --name-only
```

**Created (only this file; no lane/prior/manuscript/status/Lean/run_eval/log file edited; no commit; no staged files):**
- `notes/computation_as_spacetime/wave11/FINAL_VERIFICATION_WAVE11.md` (this note).

*Final Wave-11 verification is PASS-with-gaps (documentation-only discrepancies). It does not complete Wave 11's open conceptual question or the overall computation-as-spacetime program, and makes no physical, curvature, dimension, quantum-gravity, agency, selection or novelty claim.*
