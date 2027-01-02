# Wave-11 Audit-Fix Pass

*Dated 2027-01-02; worktree HEAD `218b89ee5ea47a4cf9e9ceeb646ddb440a878866`. Scope: apply concrete corrections for all findings in `ADVERSARIAL_REVIEW_WAVE11.md` and close the verification gaps in `VERIFICATION_WAVE11.md`, including the review's W11-H/W11-J coverage blocker. `ADVERSARIAL_REVIEW_WAVE11.md` is preserved unedited as historical. No prior-wave file, manuscript, `ORCHESTRATION_LOG.md`, Lean source, or `run_eval/` file was modified; no commit; no staged files. `run_eval/independent_verify.py` was never run on live `run_eval/` by this pass.*

## 0. Summary of resolutions

| Finding / item | Resolution | Status |
|---|---|---|
| E1 W11-D 4-cycle counts `24/32` vs `48/56` | Independent direct enumeration and standard identity give **24 vs 32** (traces 640 vs 704); the review's `48/56` came from omitting a factor 2 in `Σd(d−1)`. Kept 24/32; note/lab/test now display the identity and test adds direct enumeration; non-isomorphism preserved. | **refuted reviewer arithmetic; clarified** |
| E2 W11-A Theorem 1(4) false sentence | Replaced with terminal `A_v=1` ⇒ later `R2`/`R5`-from-`v` (or `R5` arrival) argument; theorem preserved. | fixed |
| E3 W11-C overclaim | Title/abstract/headline/README/synthesis explicitly qualified as finite-seed retaining term-grammar closure over supplied `{e,s,p}`, unbounded token-count/retention cost, fixed-budget cap `q_b`, two-token leaf-deletion absorbing failure, not semantic novelty/anti-spectator/W10-B escape. | fixed |
| E4 W11-I W2 infinite rule schema | W2 placed in a declared finite parametric meta-schema `Dbl[X]: X↦XX` with explicit bounded 1-in/1-out ports (`≤b=2`) and locality proof; cost (exponentially growing word-type labels) stated; widths/fresh counts unchanged (1 vs 7); producer/independent checks added. | fixed |
| E5 W11-A noisy control | Declared exogenous token-relabeling process (not a rule-instance world); mass-drift fields/checks added (initial 8, observed range 8–22, max drift 14, not conserved); org-fraction/spell numbers explicitly not a property of the positive rule class. | fixed |
| E6 W11-D `λ` overload + Moore/lattice-ball mix-up | `Λ_dbl` (doubling), `λ_2` (spectral gap) and `λ(a,S)` (cut distance) separated in W11-D; W11-B separates exact square-lattice ball `1+2r(r+1)` (⇒ `r≳√(f/2)`) from Moore corollary `M(4,r)=2·3^r−1` (⇒ `r≥log_3((f+2)/2)`). | fixed |
| E7 W11-E `τ_B` ambiguity | Explicit `τ_A^enc`/`τ_B^enc` (encoding-specific) vs `τ_bit1`/`τ_bit0` (logical-bit) predicates defined; both variants tested/reported. Under `R_copy`, `B_1` fails the same-codeword target but is repairable to `τ_bit1` (reaching `1111`). | fixed |
| G1/G3/G4 synthesis framing | `SYNTHESIS_WAVE11.md` updated with finite/declared scope, conservation/bounded accumulation, partial active-A repair, standard/convergent hitting-set characterizations, graph-theory prior-art limits, W11-C retention, W11-E finite witness, W11-F single-token limits, `Q4≅C4□C4`, `g=0` precision, and audit-integration note. | fixed |
| G2 + verification gaps (W11-G) | Note/README now carry `54/55`, failed `h3_census1_cx_exact_blind`, `prereg_all_checked_pass=false`, verifier `ok=true` with `evaluator_failures=["h3_census1_cx_exact_blind"]` and no `failures` key, `n_checks=31`, `n_statuses_recomputed=55`, 40 effective sources; evaluator hash corrected to `8ee6e09f…5295f8ed`; never 55/55; `run_eval/` untouched. | fixed |
| W11-H provenance | Note, Lean `README.md`, `CORRESPONDENCE.md` record that preserved `cf_verify_w11.json` embeds generation-worktree absolute paths rooted at `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`; JSON hash unchanged `cd2db05c…be11797`; independent full-verifier PASS recorded. | fixed |
| Coverage blocker (W11-H/W11-J audit) | W11-H note/Lean/Integration/docs/report audited (30 theorem/lemma declarations, 19 anchors, report fields match; only provenance wording defect fixed). W11-J note/ledger/lab/results audited and lab rerun byte-identical; only Dittrich `S2` version/date defect corrected. | closed |
| VERIFICATION/SYNTHESIS integration | Dated post-audit addendum appended to `VERIFICATION_WAVE11.md` preserving historical text; `SYNTHESIS_WAVE11.md` audit-integration note added; `ADVERSARIAL_REVIEW_WAVE11.md` unchanged. | fixed |

## 1. Detailed resolutions

### E1 — W11-D 4-cycle counts (reviewer arithmetic refuted; counts kept at 24/32)

**Finding premise.** The review claimed the standard unoriented 4-cycle counts for `torus4x4` vs `circ16(1,5)` are 48 vs 56 and that the note's 24/32 are half-counts.

**Verification.** Direct enumeration of 4-vertex subsets inducing a 4-cycle gives 24 for `C4□C4` and 32 for `circ16(1,5)`. The standard identity for a simple graph is
`tr(A^4) = 2E + 2 Σ_v d_v(d_v−1) + 8·C4`
(equivalently `2E + 4 Σ_v C(d_v,2) + 8·C4`), not `2E + Σ d(d−1) + 8·C4`. For the two 4-regular `n=16, E=32` graphs: `2E=64`, `2Σd(d−1)=2·16·12=384`, so `C4=(640−448)/8=24` and `(704−448)/8=32`. Sanity check on the 4-cycle graph `C4`: `tr(A^4)=32`, `E=4`, `Σd(d−1)=4·2·1=8`, and the correct formula gives `8+16+8=32`; the reviewer's formula gives `8+8+8=24`, which is wrong. The `48/56` values are therefore not the standard counts and were not adopted.

**Changes.** `W11-D_derived_geometry.md` D7(1) now states the identity explicitly and calls 24/32 the standard simple unoriented 4-cycle counts; lab `four_cycles()` docstring records the identity; `tests/test_w11d_derived_geometry.py` adds an independent direct 4-vertex enumeration and identity assertion for 24/32; README clarifies. Non-isomorphism conclusion unchanged (`trace(A^4)` 640 vs 704; also exponent 4 vs 16 in the cyclic group). W11-D `results.json` unchanged (`2290879e…`).

### E2 — W11-A Theorem 1(4) proof

Replaced the false sentence “More directly every R1 or R5-from-`v` leaves structural mass at `v`” with: since terminal `F_v=0` and `m_v≥1`, some `F_v`-consuming event at `v` fired (`R1` at `v` or `R5`-from-`v`), so `A_v` became ≥2; terminal `A_v=1` forces a later `R2` or `R5`-from-`v` at `v`, each creating a `C` at `v`; an `R5` arrival similarly raises `A_v` to ≥2 and forces the same later `R2`/`R5`-from-`v`; structural mass at `v` never moves/decreases, so terminal `S_v≥1`. Theorem and finite `[E]` checks preserved.

### E3 — W11-C finite-seed retaining term-grammar closure (not semantic novelty)

Updated `W11-C_unbounded_interface_growth.md` title, headline qualification, opening paragraph, §2.1 heading and README to state: finite seed `{e:2}`, supplied constructor basis `{e,s,p}`, free term algebra (large Schröder counts), every firing retains inputs and increases token count by one (unbounded token-count/retention cost; no non-increasing additive valuation), fixed-budget role cap `q_b` (`1,3,13,183,33673,1133904603`), single-token repair but deleting both seed leaves is a two-token absorbing failure, trace computable and gadget-like (fails `¬Comp`/`Nov`), not semantic novelty and not an anti-spectator/W10-B/W10-J escape. `SYNTHESIS_WAVE11.md` and W11-A/W11-A §6 unresolved wording updated accordingly. No W11-C lab/results changes; `results.json` hash remains `d7944b0a…`.

### E4 — W11-I W2 declared finite parametric meta-schema

- `W11-I_fresh_alternative.md` Definition 1 now explicitly permits a declared finite parametric meta-schema with type-word metavariables, with bounded ports per event and no global/context matching.
- W2 now uses the single declared scheme `Dbl[X]: X↦XX`, 1 input port / 1 output port (`1≤b=2`), implicitly defined by consuming the single incoming port `w` and emitting `ww`; cost is growing type-label size (word lengths 1,2,4,…,64), not unbounded port arity and not an infinite concrete rule list.
- `pef_lab.py` records `rule_scheme`, `input_ports_per_event=1`, `output_ports_per_event=1`, `arity_bound_b=2`, `ports_within_declared_bound=True` and adds a port-bound check; `independent_check.py` adds the same check.
- Widths/fresh counts unchanged: subword width 1, fresh 1; equality width 7, fresh 7. Post-audit: producer 27/27, independent 36/36, `results.json` `dcd0ce76b97d8dd3d9695228deb7e081efbc9e42c2da4904aa7f9646655f2549`; note §7/§8/§10 and synthesis updated.

### E5 — W11-A exogenous noisy control

- Lab noise process is now explicitly documented and declared as an **exogenous token-species relabeling process**, not a rule-instance world; per-row and ensemble mass fields added (`initial_mass=8`, `min_mass`, `max_mass`, `final_mass`, `max_abs_mass_drift`; overall range 8–22, max drift 14, `mass_conserved=false`).
- `check_w11a.py` recomputes all mass fields and adds checks `noise:declared_exogenous_not_rule_world` and `noise:declared_mass_not_conserved` (95/95 total). `test_w11a.py` asserts exogenous/mass non-conservation. Note §4 table, exact control counts, §5 and §6(5) state org-fraction/spell numbers are properties of the null process only, not of the positive rule class.
- Post-audit W11-A: 95/95 checker, 11 tests OK, `results.json` `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4`; note/README hashes and counts updated.

### E6 — W11-D/W11-B notation and bounds

- W11-D: graph-metric doubling constant renamed `Λ_dbl(G)` throughout D5/theorems/ledger/limits; spectral gap written `λ_2(G)` (including quoted HLW/Ramanujan statements); cut distance remains `λ(a,S)`. Formula (D3) is `Λ_dbl(G) ≥ T_{2r}/T_r ≥ ((Δ−2)/Δ)(Δ−1)^r`. Finite lab values unchanged; results hash unchanged.
- W11-B Theorem 2(4) now separates: (i) Moore upper-bound corollary for all max-degree-`Δ` graphs (`M(2,r)=2r+1`; `M(4,r)=2·3^r−1` ⇒ `r≥log_3((f+2)/2)`; fixed `Δ≥3` permits `r=Ω(log_Δ f)` on locally tree-like carriers), from (ii) the exact square-lattice ball size `1+2r(r+1)` (⇒ `r≥(−1+√(1+2f))/2≈√(f/2)`), which is sharper than the Moore corollary for that carrier. Summary line 168 qualified. Synthesis line 45 updated.

### E7 — W11-E explicit repair target predicates

- D6/§2.2 now define:
  - encoding-specific same-codeword targets `τ_A^enc(x)⇔x=1111`, `τ_B^enc(x)⇔x=1010`;
  - logical-bit targets `τ_bit1(x)⇔x∈{1111,1010}`, `τ_bit0(x)⇔x∈{0000,0101}`.
- `w11e_lab.py` computes both variants: encoding-specific flags keep `rep_1111_Rcopy=True`, `alt_1010_Rcopy=False`, `alt_1010_Rcn=True`; new logical-bit flags `bit1_from_1111_Rcopy=True`, `bit1_from_1010_Rcopy=True`, `bit1_from_1111_Rcn=True`, `bit1_from_1010_Rcn=True`, `bit0_from_0000_Rcopy=True`, `bit0_from_0101_Rcopy=True`; target-predicate strings and per-damage detail rows recorded.
- `check_results.py` independently verifies the logical-bit variant and recorded predicates (37/37); `test_w11e.py` asserts both variants (5 tests OK); note §2.2/§2.7/§3 F2/§4 and README updated. Post-audit: producer 28/28, `results.json` `495f5db8425044c5c4d1a6d4542ca66d31de7ce9ad464b4bdcb974c3c44fbe21`.

### G1/G3/G4 — Synthesis and affected lane prose

`SYNTHESIS_WAVE11.md` now carries (i) a post-audit integration note referencing this file; (ii) explicit statement that no Wave-11 lane is a supplied-structure-free non-gadget positive anti-spectator/organized-generativity world; (iii) W11-A `S=M` conservation/bounded accumulation, partial/schedule-dependent active-A repair (`55/62`, `1,360,012/1,376,364`), exogenous noisy control; (iv) W11-B/I standard/elementary copy-percolation and convergent transversal/hitting-set characterizations; (v) W11-C retention/supplied basis/`q_b`/2-token absorbing failure/no semantic novelty; (vi) W11-D graph-theory/prior-art limits and `Λ_dbl`/`λ_2` separation; (vii) W11-E 16-state finite witness/target predicates; (viii) W11-F single-token limits; (ix) preserved `Q4≅C4□C4` correction and W11-H/W10-G `g=0` precision; (x) updated post-audit hashes/check counts and W11-G field names. `W11-A` unresolved wording also qualified.

### G2 + verification gaps (W11-G)

- `W11-G_blinded_round6.md` §7 frozen implementation hash for `evaluator.py` corrected to `8ee6e09f548ca2c202261df9646038917005f4bd1f1f7dfe43195f228295f8ed` (actual file; matches `PREREGISTRATION.md` frozen block and protocol log). `627df08a…` remains only in the explicit historical correction note.
- Note header, §4 and §7 and README now describe `run_eval/verification.json` accurately: `ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, **no `failures` key**, `metric_mismatches=[]`, `status_mismatches=[]`. `failures` and `prereg_all_checked_pass=false` are in `evaluation/evaluation.json` (`n_checks=55`, 54 pass, 1 fail `h3_census1_cx_exact_blind`).
- Never stated as 55/55; verifier `ok=true` distinguished from all-preregistered-pass; effective sample 40 sources (160 derived worlds, not i.i.d.). `run_eval/` was not modified; live `run_eval` was never passed to `independent_verify.py`. `run_eval` manifest unchanged by this pass; `verification.json` hash remains `4bb0554e…3c44cae9`; pytest in lab dir: 4 passed.

### W11-H provenance and independent Lean verifier PASS

- `W11-H_lean_cores.md`, `proofs/lean/CausalFabric/README.md`, `proofs/lean/CausalFabric/CORRESPONDENCE.md` now record: preserved `experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json` (SHA-256 `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797`, unchanged) embeds absolute compile-command/warning paths rooted at generation worktree `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`, not the integrated checkout; this is generation provenance only.
- Recorded the independent full-verifier rerun PASS from `VERIFICATION_WAVE11.md` §5: 25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 public-theorem probes, 0 forbidden/advisory tokens, 0 violations, allowed axioms only `propext`, `Classical.choice`, `Quot.sound`; stable fields identical (only `generated_utc` and compile-root provenance differ). Lean sources and the report JSON were not modified.

### Coverage blocker: W11-H and W11-J audit

**W11-H.** Read `W11-H_lean_cores.md`, `Wave11Formal.lean`, `Integration.lean`, `README.md`, `CORRESPONDENCE.md` §16 and `cf_verify_w11.json`. Cross-checks: 30 `theorem`/`lemma` declarations in `Wave11Formal.lean` match the note's count; 19 explicit `#print axioms` anchors in `Integration.lean` correspond to declarations in the module; report fields (`passed=true`, `failures=[]`, 25 modules, 2411/1404/1097, 0 violations, allowed axioms) match note/README; no `sorry`/`admit`/`native_decide`/`unsafe`/custom axioms in the module; W10-G `g=0` precision present. **Defect found:** note sentence “all pointing inside this worktree” was true only of the generation worktree for the preserved integrated report; qualified in note/README/CORRESPONDENCE. No Lean statement defect found. (This pass did not re-run the Lean toolchain; the independent full rerun recorded in `VERIFICATION_WAVE11.md` §5 is the Lean verification evidence.)

**W11-J.** Read `W11-J_cross-disciplinary_transfer.md`, source ledger (S1–S18), `w11j_lab.py`, `results.json`. Reran `w11j_lab.py`: `ALL_CHECKS_PASS: True` (8/8), byte-identical `results.json` (`a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004`), `w11j_lab.py` SHA-256 unchanged `a3da93e9155625a4197ad12ada88dbb7732d0bb5efbc1efe8c5f3cfa37aa17ed`; Life glider/period-4 deletion, Dijkstra finite `K≥N` window, Dittrich Example 2 tables/flux/fixed points and `[S]/[P-a]/[I]` labels are consistent with the note. **Defect found:** S2 citation said “arXiv:q-bio/0501016 (22 June 2005)”; the arXiv record has v1 12 Jan 2005 (only version shown; journal version *Bull. Math. Biol.* 69(4):1199–1231, 2007, DOI 10.1007/s11538-006-9130-8), and the 7-page local PDF copy is headed 22 June 2005. Corrected/qualified in the note and residual-risk item 2. No other defect found; several sources remain explicitly `[S]`/`[P-a]`/`[I]` (not upgraded).

### VERIFICATION_WAVE11.md and SYNTHESIS_WAVE11.md integration

- Appended a dated “Post-audit addendum (Wave-11 audit-fix pass)” to `VERIFICATION_WAVE11.md`; all historical text preserved. It records resolutions of gaps 1–3, the W11-H/W11-J coverage audit, E1 refutation/arithmetic, E2–E7/G1–G4 fixes, post-audit hashes/reruns, and points to this file.
- `SYNTHESIS_WAVE11.md` updated as described in G1/G3/G4 and includes a post-audit integration note referencing `W11_AUDIT_FIXES.md`.
- `ADVERSARIAL_REVIEW_WAVE11.md` untouched (verified by `git diff`).

## 2. Post-audit hashes and validation

Changed artifact hashes after this pass:

| File | SHA-256 |
|---|---|
| `experiments/.../W11_A_constructive_worlds/results.json` | `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4` |
| `experiments/.../W11_E_objects_identity_memory/results.json` | `495f5db8425044c5c4d1a6d4542ca66d31de7ce9ad464b4bdcb974c3c44fbe21` |
| `experiments/.../W11_I_fresh_alternative/results.json` | `dcd0ce76b97d8dd3d9695228deb7e081efbc9e42c2da4904aa7f9646655f2549` |
| `experiments/.../W11_D_derived_geometry/results.json` | `2290879e93a1f3b5e7555b170b66cd3f39d8c69407770be37905d5ab53b76f5b` (unchanged) |
| `experiments/.../W11_B_local_repair_architecture/results.json` | `3e267c9d3763c8e54f8fbb406daeabe4d66b850ab434eb4b776adde3b4019d80` (unchanged) |
| `experiments/.../W11_C_unbounded_interface/results.json` | `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee` (unchanged) |
| `experiments/.../W11_F_multi_structure_coupling/results.json` | `7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900` (unchanged) |
| `experiments/.../W11_J_cross_disciplinary/results.json` | `a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004` (unchanged) |
| `experiments/.../W11_H_lean/cf_verify_w11.json` | `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797` (unchanged) |
| `experiments/.../W11_G_blinded_round6/run_eval/verification.json` | `4bb0554ed551b80f47713c5bbd8436b8d9b8949e745405057af0a3023c44cae9` (unchanged) |

Commands rerun after edits (from worktree root unless noted):

```bash
cd experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds
PYTHONDONTWRITEBYTECODE=1 python3 w11a_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 check_w11a.py            # 95/95
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_w11a.py  # 11 OK
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=123 python3 w11a_lab.py  # same SHA-256
cd ../W11_B_local_repair_architecture
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -q tests/test_w11b.py  # OK
cd ../W11_C_unbounded_interface
PYTHONDONTWRITEBYTECODE=1 python3 check_w11c.py results.json          # 43/43
cd ../W11_D_derived_geometry
PYTHONDONTWRITEBYTECODE=1 python3 w11d_derived_geometry.py           # 17/17; hash unchanged
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -q tests/test_w11d_derived_geometry.py  # 11 OK
cd ../W11_E_objects_identity_memory
PYTHONDONTWRITEBYTECODE=1 python3 w11e_lab.py                        # 28/28
PYTHONDONTWRITEBYTECODE=1 python3 check_results.py                   # 37/37
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_w11e.py        # 5 OK
cd ../W11_G_blinded_round6
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q                       # 4 passed (no live run_eval verify)
cd ../W11_I_fresh_alternative
PYTHONDONTWRITEBYTECODE=1 python3 pef_lab.py                         # 27/27
PYTHONDONTWRITEBYTECODE=1 python3 independent_check.py               # 36/36
cd ../W11_J_cross_disciplinary
PYTHONDONTWRITEBYTECODE=1 python3 w11j_lab.py                        # 8/8; byte-identical results
```

`git diff --check`, `git diff --cached --name-only`, and changed-file scope checks are reported in the final validation (no staged files; no disallowed paths).

## 3. Residual risks

1. **E1 refutation is a documented disagreement with the review.** The review's `48/56` counts are arithmetically incorrect; this pass keeps the correct 24/32 and documents the identity plus direct enumeration so an independent reviewer can re-check. If a downstream document still carries 48/56 it should be corrected to 24/32.
2. **Lean verification not re-executed here.** The full independent Lean verifier PASS recorded in `VERIFICATION_WAVE11.md` §5 (25/25, 2411, 1404, 1097/1097, 0 violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`) is carried forward; this pass did not rematerialize the ~8G Mathlib cache. Lean sources and `cf_verify_w11.json` are untouched.
3. **W11-G official `run_eval/` untouched.** Only note/README prose/hashes corrected; no frozen implementation or official artifact changed. The honest miss (`54/55`, `h3_census1_cx_exact_blind`, `prereg_all_checked_pass=false`) remains; verifier `ok=true` is not all-preregistered-pass.
4. **W11-A/W11-E/W11-I results hashes changed** because new required fields/checks were added; all notes/README/synthesis/verification addendum record the new hashes. Other lane results hashes unchanged.
5. **W11-J literature audit was bounded.** Dittrich date/version corrected; other source claims remain lane self-reports with `[P]/[P-a]/[S]/[I]` labels (no external re-fetch beyond the bounded Dittrich arXiv check this pass), and no novelty claim is made.
6. **No physical/quantum-gravity/curvature/dimension/agency/selection/novelty claim** is added anywhere; no prior-wave/manuscript/ORCHESTRATION/Lean/run_eval edit; no commit; no staged files.
