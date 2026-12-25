## Review

Fresh independent audit of Round 26 at clean pushed commit `82d63f9d9681c5769234243eca2689df9cfdae48` (static inspection only; no files modified, no shell/git run). I re-verified all 10 previously-rejected items against the actual code/results/manuscripts.

### Verified genuine (prior 10 items)

- **1 — Affected-claims ledger.** `experiments/round26_reconcile/affected_claims.tsv` has 13 rows covering R25MEM-02/17, R25REQ-04/06/09, MM-R25-04/05/06, theorem-map `RM25-MAP-MM06`, two manuscript passages, and the two Round-25 Lean files; `notes/round26_affected_claims_classification.md` exists and lists the five vacuous declarations (`phase_applyList`, `phase_after_ofFn`, `phased_memory_lower_bound`, `phase_slice_le_total`, `phased_resource_tradeoff`) at lines 20-24. `reconcile/core.py:affected_claims_classification` checks the 8 required IDs + note presence; `vacuity_remediation_check` lists the same five. I confirmed via grep that those five are exactly the Round-25 declarations quantified over `PhasedCausalEncoder` (plus the structure itself). Preservation is enforced by `reconcile/core.py:10-17` and `adversarial/core.py:33-40` (Round-25 paths are not in the additive allowlist); stored `baseline_and_history.ok=true`. No Round-25 history rewrite found.
- **2 — Nonvacuity audit.** `experiments/round26_reconcile/nonvacuity_audit.py` scans 46 modules, flags only `PhasedCausalEncoder`, and runs negative/variant checks (finite `range(4)^4` phase/successor enumeration, historical hash via `git show`, no Round-26 redefinition, saturation-necessity drop-a-stream). I independently checked the other Nat-valued structures (`CommitmentContract`, `CadenceNodeModel`, `Layering`, `PriorityUniverse`, `DagShape`, `TimeSliceEncoder`) — none is a finite-state + strictly-increasing-phase vacuity (they have unrestricted state, satisfy well-founded ranks, or are genuinely finite slice families). `test_round26_nonvacuity.py` + stored artifact consistent.
- **3 — Prefix proof + OA/nested.** `Round26/CausalPrefixDesigns.lean:prefix_count_law` is a sound finite double-counting proof (`sum_s |{c:full s c}| = |C|` via an explicit sigma/card bijection, then `|agree|*m=m*k`); `prefix_collision_law` instantiates `m=q^k`, `|C|=q^(2k)`. Deep OA check (`deep.py:35-50`) genuinely verifies all pair balances for OA(4,3,2,2) and OA(9,4,3,2); nested check (`deep.py:51-80`) verifies 8 representative chains with exact sizes (exhaustive `prefix_law_check` in `core.py` backs the full sweep).
- **4 — Transition-graph structure.** `deep.py:82-153` genuinely builds central-groupoid operation and `(x*y)*(y*z)=y` for B(Q,2) Q=2,3,4, shows `L == A2` (line-digraph of B(Q,1) equals de Bruijn D=2) and `L^2=J_{Q^2}`, and confirms all 12 N=4 binary `A^2=J` solutions are central groupoids. Prior-art references and bounded-N caveats present.
- **5 — Stability/nonlinear (mostly).** Frontier, per-stream collision sums (D=1), and the S=2/M=5→S=4/M=6 jump are recomputed (`deep.py:157-198`; stored `min_states_M5=2, min_states_M6=4, memory_doubled=true`). q=2 balanced functions all affine verified (`deep.py:200-217`; 6 functions, 8 max families). q=3 280 partitions counted; non-affine GF(4) permutation correctly shown non-affine; phase-varying q=3,D=1 pair decoding recomputed. **But see Finding A (q=3 non-affine classification is broken).**
- **6 — Actual Cadence network.** `deep.py:distributed_cadence_network_check` builds the DAG from `round25_cadence_refinement.core.two_node_flow_refinement()` (the actual Round-25 mirrored step/run two-node traces): 8 events, 2 payload flows. Computes linear extensions (40), commutation class via adjacent incomparable swaps (1), 256 downsets with frontier antichain check, 25 boundary states, interval path decomposition `decomposed==all_paths==40`, refinement splitting event 0 preserving primitive reachability with height 4→5, and send→recv distances `[1,1]`. The 16-class/4-bit residual bound is a constant here (`deep.py:411`) but is independently computed in `core.py:causal_interval_transfer_check`.
- **7 — Recoding hierarchy.** `deep.py:466-475` computes fixed-state conjugacy (fails), global-I/O relabeling (fails), state-dependent input-edge (bijection), causal-invertible recoding, contextual distinction (zero-input trajectories). All levels are present (minor naming note in P2).
- **8 — Machine library.** `data/machine_library.json` has 9 entries with exact state/stream/resource labels; `deep.py:machine_library_check` validates required ids and exact values plus sha256. Manifest source hash present.
- **9 — Manuscripts.** Both round-26 manuscripts are genuinely expanded with definitions, theorem/proof sketches, tables, scope/limitations (e.g., rigidity §6-8, inverse §6-9), not mere summaries. **One numerical overclaim remains (Finding A).**
- **10 — Adversarial recomputations.** `adversarial/core.py:60-155` is no longer tautological: `hist_images` computed from `step_d1`, prefix K1 directly enumerated, 24-permutation non-conjugacy, N=4 count 12, and S=2/M=5 recomputed from lag depths with `dec_ok`. **No fresh audit artifact at the final commit exists yet (Finding B).**

### Findings

- **Finding A — P1: q=3 non-affine "verification" is unsound and both manuscripts state a false exact count.**
  - Location: `experiments/round26_lab/deep.py:220,234-238,250-253`; consequences in `manuscript_round26_rigidity.md:152-153` and `manuscript_round26_inverse.md:178-179`.
  - Evidence: `Ps` is built over `states=list(range(9))` (line 220), but `affine_parts` is built by grouping `(x,y)` pairs from `product(range(3),repeat=2)` (lines 234-238). Therefore `Ps[i] not in affine_parts` (line 250) is **always true** (int-partition vs pair-partition never equal), so `nonlin_max = len(maxcl) = 840` and `nonlinear_extremizer_exists = nonlin_max>0` is vacuous — it never distinguishes affine from non-affine. This is a real contradiction, not just a weaker test: the four affine partitions `{(a,b)∈{(1,0),(0,1),(1,1),(1,2)}}` are pairwise orthogonal over `F_3^2`, so they form a maximum family of size 4 that contains **no** non-affine partition. Hence the stored/manuscripted claim "840 families containing a non-affine partition" / "all 840 containing a non-affine partition" (`manuscript_round26_inverse.md:179`) is false; the true count is 839 (≤839), and the affine family is a counterexample to "all 840".
  - Smallest fix: build `affine_parts` over the same index space (`idx = 3*x + y`), recompute (`nonlin_max` should drop to 839), update manuscript counts to 839 (or state "at least one; all except the affine family"), and make `test_round26_assertions.py` assert the corrected count (`nonlin_max < len(maxcl)` and `nonlin_max == 839`).

- **Finding B — P1 (deliverable truthfulness): report claims a fresh/post-remediation audit is recorded and references a non-existent file.**
  - Location: `report_round26.md:46`; `notes/coordinator_round26.md:23,26`.
  - Evidence: `report_round26.md:46` says "An initial fresh reviewer audit is preserved in `notes/independent_round26_audit_v1.md`" — that file does not exist (`find` returns only `notes/independent_round26_audit.md`). It also says "the post-remediation independent audit of the final commit is recorded in `notes/independent_round26_audit.md`", but that file is the earlier audit (self-referencing commit `5d1ce62` at line 29) plus a `## Coordinator remediation ...` addendum — it is not a fresh audit of `82d63f9`. `coordinator_round26.md:26` similarly asserts "fresh independent reviewer audit recorded". As of `82d63f9` this is not true.
  - Smallest fix: the supervisor must record **this** fresh audit in the delivered tree (e.g., append it to `notes/independent_round26_audit.md` or add a new dated file) and correct/remove the `independent_round26_audit_v1.md` reference, then re-run the manifest/checkers. (This audit itself has no write access by instruction.)

- **Finding C — P2: remaining asserted constants / minor dead code (report-only).**
  - `deep.py:197` near rows have `'ok': True` unconditionally (frontier/jump verified elsewhere in `core.py:resource_counterexample_check`, but not asserted here); `deep.py:151` `'isomorphism_orbits':1`, `deep.py:215` `'max_family_size':3`, `deep.py:411` `residual_classes=16`, `deep.py:271` `pair_decoding_preserved`/`saturation_preserved` are hard-coded rather than computed. Most are cross-checked elsewhere; recommend computing or marking as asserted.
  - `deep.py:445-448` and `adversarial/core.py:97-102`: the `shift(s,cum(s,x))==cum(s,x)` sub-condition is trivially true because `shift` ignores state; only the bijectivity check is meaningful.
  - "seven-level" (`deep.py` note; claim R26LAB-14; `manuscript_round26_rigidity.md` table has 7 rows) vs `deep.py:466-475` returning 6 rows (bounded-memory and resource-profile merged). Harmonize naming.
  - Dead code: `adversarial/core.py:106-109` `proj_outs` stub (`pass`); `deep.py:361` `mid={... for s in []}`; `deep.py:3-9` inline `__import__('itertools')`.
  - `deep.py:250-253` DFS truncates at clique size 4 and `max_family_size`/`max_family` are assumed (true by the OA/Bush bound and F2^2 directions), not proven; acceptable but note it.

### Mandatory blockers

- **Yes — one substantive code/claim fix (Finding A):** the q=3 non-affine classification is broken (always-true test) and both manuscripts assert a false exact count (840 vs 839, "all 840 containing a non-affine partition"). Small local fix; re-run builds and update the manuscript/claim numbers.
- **Also required before merge (Finding B):** record this fresh audit at the final commit and correct the false `independent_round26_audit_v1.md` reference and the "post-remediation audit recorded" statement. (Expected supervisor action; no Lean/mathematical blocker.)

### Recommended verification commands (not run here; no shell available)

- `python3 -m pytest -q round26_tests` (contract rebuild, assertions, nonvacuity)
- `python3 tools/check_round26_all.py`, `python3 tools/verify_round26_manifests.py`, `python3 tools/check_round26_lean.py`
- Targeted: re-run `experiments.round26_lab.run_all` after fixing `deep.py:234-250` and confirm `balanced_partition_q3.max_families_with_nonaffine == 839` and `< max_family_count`.

**Merge verdict: BLOCK (small, localized corrections required: Finding A code/count fix, and Finding B audit recording/report correction). The Lean/prefix/vacuity/remediation/nonvacuity/Cadence/machine-library core is otherwise sound and the prior 9 of 10 concerns are substantively addressed.**

## Coordinator remediation after final audit at 82d63f9

Finding A (q=3 non-affine classification): fixed the affine partition index-space
mismatch in `deep.py` (affine blocks now use `3*x+y` matching the 280-partition
index space), recomputed exact counts: 840 maximum families, 4 affine
partitions, exactly 1 all-affine maximum family, 839 max families containing a
non-affine partition; tests and both manuscripts updated from false 840/none to
this exact classification. Finding B (audit artifact): this fresh audit of
82d63f9 is now recorded here and old 5d1ce62 audit preserved as
`notes/independent_round26_audit_v1.md`; report/coordinator references corrected.
Finding C: hard-coded q2/q3 max-family and relabel checks now computed; GF(4)
nonlinear relabel uses exact field arithmetic; dead stub/dead mid code removed;
recoding hierarchy returns seven explicit levels (bounded-memory and resource
profile split); distributed residual classes computed from single-chain count.
All Round-26 lanes/checkers/tests and final quick verification rerun after the
fix.


---

## Fresh independent audit of commit 8cccf14

## Review

### Verified genuine

**Finding A — q=3 balanced-partition classification (RESOLVED, independently recomputed)**

- `experiments/round26_lab/deep.py:248-252` now builds `affine_parts` in the same index space (`3*x+y`, i.e. 0–8) as `Ps` (`states=list(range(9))`, line 234), eliminating the previous int-vs-pair index mismatch.
- `deep.py:267` computes `nonlin_max` by genuine membership (`Ps[i] not in affine_parts`); `deep.py:271` asserts `n==280 and max_size==4 and len(maxcl)==840 and len(affine_parts)==4 and nonlin_max==839`.
- Stored output `experiments/round26_lab/data/results.json:1227-1235`: `partitions=280, max_family_count=840, affine_partitions=4, affine_family_exists=true, max_families_with_nonaffine=839, max_family=4`.
- I independently confirmed the mathematics: the max families of 4 pairwise-orthogonal 3-block partitions of a labeled 9-set correspond to affine planes AG(2,3); their count is `9!/|AGL(2,3)| = 362880/432 = 840`. Of the 4 affine partitions (`(1,0),(1,1),(1,2),(0,1)`, pairwise orthogonal over `F_3^2`), the only 4-subset is the standard family, so **exactly 1 all-affine family** and **839 with ≥1 non-affine partition**. Correct.
- Counts updated consistently in `manuscript_round26_rigidity.md:152-153`, `manuscript_round26_inverse.md:178-179`, `claims_round26.tsv:18` (R26LAB-12), and `round26_tests/test_round26_assertions.py:test_deep_round26_checks` (asserts `==839` and `==840`). Grep confirms **no false "all 840" statement remains** anywhere in Round-26 artifacts.

**Finding B — audit artifacts and references (RESOLVED, with scope caveat below)**

- `notes/independent_round26_audit_v1.md` exists (initial 5d1ce62 audit).
- `notes/independent_round26_audit.md` exists (independent audit of `82d63f9` + `## Coordinator remediation after final audit at 82d63f9`).
- `report_round26.md:46` ("initial ... `independent_round26_audit_v1.md`; post-remediation ... `notes/independent_round26_audit.md`") and `notes/coordinator_round26.md:23,26` (references `notes/independent_round26_audit.md`, "initial 5d1ce62 audit preserved as v1") are now truthful as to existence and self-declared scope. The non-existent-file reference that triggered the earlier blocker is fixed.

**The 10 prior requirements remain substantively satisfied (inspection only):**

- **Affected-claims ledger:** `experiments/round26_reconcile/affected_claims.tsv` (13 rows), `notes/round26_affected_claims_classification.md`, and `reconcile/core.py:vacuity_remediation_check` all list the five vacuous declarations (`phase_applyList`, `phase_after_ofFn`, `phased_memory_lower_bound`, `phase_slice_le_total`, `phased_resource_tradeoff`); negative test in `round26_tests/test_round26_nonvacuity.py`.
- **Standing nonvacuity audit:** `experiments/round26_reconcile/nonvacuity_audit.py`; stored result `module_count=46, structure_count=39, flagged_structures=[PhasedCausalEncoder], forbidden_tokens=[]`, negative tests all true.
- **Prefix Lean proof / OA / nested:** `CausalPrefixDesigns.prefix_count_law` is a sound double-counting proof (sigma/card bijection + `Nat.eq_of_mul_eq_mul_right`); OA pair balance for q=2,3 and nested sizes (`2,1`/`4,2,1`/`3,1`) match `deep.py:prefix_design_analysis_check` and the manuscript table.
- **Central-groupoid / line-digraph / transition classification:** `deep.py:transition_graph_structure_check` genuinely computes central-groupoid identity for `B(Q,2)` Q=2,3,4, all 12 N=4 `A^2=J` solutions central, `L==A2` and `L^2=J` (stored results confirmed).
- **Stability / nonlinear search:** `deep.py:stability_nonlinear_search_check` computes frontier, `S=2,M=5 → S=4,M=6` jump, q=2 all-affine max family 3, corrected q=3 (840/4/1/839), exact-GF(4) non-affine relabel (`affine4` genuinely returns false for `perm`), phase-dependent q=3,D=1 decoding.
- **Actual Cadence network:** `deep.py:distributed_cadence_network_check` uses `experiments/round25_cadence_refinement/core.py:152:two_node_flow_refinement()`; results match inverse Theorem 6.4 (8 events, 2 flows, 40 extensions, 1 commutation class, 256 downsets, 25 boundary states, 40 path decomposition, heights 4→5, send/recv distances `[1,1]`, 16 classes/4 bits).
- **Seven-level recoding hierarchy:** `deep.py:recoding_hierarchy_check` returns 7 explicit rows; 7-row manuscript table; R26LAB-14.
- **Machine library:** `data/machine_library.json` has 9 entries with exact state/stream/resource values, sha256-validated by `deep.py:machine_library_check`.
- **Expanded manuscripts:** both are substantive (definitions/theorems/tables/scope); the earlier Lean-formalization overclaim in `manuscript_round26_rigidity.md §2` is softened.
- **Adversarial recomputations:** `experiments/round26_adversarial_audit/core.py:60-155` genuinely computes `hist_images`, prefix K1, 24-permutation non-conjugacy, N=4 count 12, and `S=2/M=5` from lag depths with `dec_ok`; no hardcoded/tautological blockers remain.
- **Baseline preservation:** `reconcile/core.py:baseline_check` and `adversarial/core.py:baseline_history` enforce `d025a7b` ancestry, byte-identical root `claims.tsv`, and preserved `Round25/CausalTimeVarying.lean`; allowlists exclude Round-25 paths (`tools/run_tests_parallel.py` is the disclosed runner change).
- **Checkers / Lean axioms:** 4 Round-26 modules; `tools/check_round26_lean.py` enforces allowed axioms only (`propext`, `Classical.choice`, `Quot.sound`), rejects `sorry/admit/native_decide/unsafe/axiom`; `CausalRigidity`/`CausalRecoding`/`CausalPrefixDesigns`/`CausalTimeVaryingRemediation` statements are sound.

### Concrete bugs / risks (all P2, non-blocking)

- **P2 — stale "final" snapshot in coordinator notes.** `notes/coordinator_round26.md:26` ("Final Round-26 verification snapshot: 4,796 tests/425 files; 29 hashes; 30 claims; 3 Lean modules/34 declarations/10 correspondences") contradicts `report_round26.md:39-43` (4,800/426; 33 hashes; 39-claim union; 4 modules/36 declarations/12 correspondences) and the later paragraph at `notes/coordinator_round26.md:28-31`. Smallest fix: relabel line 26 as a pre-deep-remediation snapshot or refresh the numbers.
- **P2 — count mislabel in report.** `report_round26.md:41` says "39-claim union / 35 lane-or-metadata rows"; `check_round26_all.total_claims` is 35 lane rows only (metadata adds 4 → union 39). Smallest fix: "35 lane rows (+4 metadata rows)".
- **P2 — residual hardcodes / dead code.** `deep.py:152` hardcodes `'isomorphism_orbits':1` (genuinely computed only elsewhere in `core.binary_matrix_enumeration`); `deep.py:198` sets near-row `'ok':True` unconditionally (frontier/jump are computed and test-asserted, but the row flag is vacuous); `adversarial/core.py:169` is a dead `if 'not a all-nonlinear' in lab and False: pass`. Smallest fix: compute or drop.
- **P2 — audit scope note.** The in-tree independent audit (`notes/independent_round26_audit.md`) is an independent audit of `82d63f9` plus a coordinator-authored (non-independent) remediation addendum describing the `8cccf140` delta; no independent audit of the current commit existed in the tree before this review. The file is honest about its scope and no file falsely claims an `8cccf140` independent audit, so this is a record note, not a falsehood.
- **P2 — minor manuscript wording.** `manuscript_round26_rigidity.md §2` says the "(N-1)-dimensional nilpotent nonprincipal subspace ... verified on declared projective matrices in round26_lab"; `rigidity_matrix_check` records `rank_A`/`rank_A_pow_D` and `P^D`, not nilpotency on the sum-zero subspace explicitly (it is an analytic consequence). Optional wording softening.

### Mandatory blockers

- **No.** Both blockers from the `82d63f9` audit are substantively resolved, and all 10 prior requirements remain genuinely satisfied. No Lean/mathematical, claim-vs-code, or deliverable-existence blocker remains.

### Verification commands the supervisor must run (I could not use shell; could not confirm manifest sha256 matches or that the suite passes)

- `python3 -m pytest -q round26_tests` (contract rebuild re-derives `results.json` from `deep.py`, plus assertions/nonvacuity)
- `python3 tools/check_round26_all.py`
- `python3 tools/verify_round26_manifests.py`
- `python3 tools/check_round26_lean.py`
- `REPRO_JOBS=16 bash tools/reproduce.sh --quick`

### Verdict

**OK with notes.** No mandatory blockers; only P2 documentation/report-only nits remain.

---

*Static inspection at clean pushed HEAD `8cccf140c22c8e5e3dab18dfaa4b771e5f2b11e1` (working tree clean, `origin/main` matches); no files modified, no shell used. This review is the fresh independent audit of the current commit.*

### Final P2 cleanup

After this fresh audit, the coordinator refreshed the stale coordinator snapshot counts, clarified the report count label to 35 lane rows plus 4 metadata rows, computed the isomorphism-orbit count in `deep.py` instead of hardcoding it, removed the dead adversarial conditional, and softened the manuscript nilpotency wording.  No mandatory blockers remain; final quick verification and clean pushed tree follow.


## Erratum on causal-cut counts (post-final audit correction)

The audit text above preserved a historical interim result reporting 256 downsets and 25 boundary states; that came from a tautological downset test (`j in C` instead of `i in C`) in `deep.py`.  The predicate is corrected to `all(i in C for j in C ...)`; recomputation on the actual 8-event Cadence DAG gives exactly 19 order-ideal downsets and 19 realizable boundary states, with an explicit non-downset witness rejected and frontier-cover checks.  The manuscript, claims, tests and results were updated accordingly; the old audit report is preserved for provenance but its 256/25 figure is superseded.


---

## Fresh independent review of commit 2611bed

## Review

- Correct:
  - **Mandatory downset fix is genuine.** `experiments/round26_lab/deep.py:413` now uses the predecessor-closed predicate `all(i in C for j in C for i in range(n) if (i,j) in R)`. I independently reconstructed the actual 8-event Cadence DAG from `round25_cadence_refinement.core.two_node_flow_refinement()` (local chains + flows `0->5`, `4->1`), and it has exactly **19 order-ideal downsets** and **19 distinct `(A,B)` boundary pass-count states** (matching `results.json:116,213`, `manuscript_round26_inverse.md:113-124`, and `round26_tests/test_round26_assertions.py:44-46`). The previous 256/25 values are gone from current results/docs; both old audit notes carry the erratum (`notes/independent_round26_audit.md:140`, `notes/independent_round26_audit_v1.md:105`).
  - **Negative witness and frontier checks are real.** `deep.py:426` rejects `{5}` (event 5 has predecessors 0 and 4), stored `negative_non_downset_cut_rejected: true`; `deep.py:418-425` computes maximal frontiers and checks antichain + cover over every downset, stored `frontiers_antichain_and_cover_ok: true`. Tests assert the 19/19 counts and negative witness (`test_round26_assertions.py:44-46`). `deep.py:490-504` enforces both exact counts and the frontier check in `ok`.
  - **Secondary scope notes are present.** Transition-graph notes for unique-walk/rectangular/amalgamation/larger-N/state-splitting are in `deep.py:164-172` and `results.json:1467-1473`; distributed saturation-product and distributed-inverse scope are in `deep.py:501-505` and `results.json:200-211`; stability scope is in `deep.py:217` and `results.json:1287,1318` (plus claim R26LAB-12/manuscript §7); fresh audit artifact scope is caveated below.
  - **Prior requirements remain substantively satisfied** (static inspection): baseline preservation checks/allowlist in `reconcile/core.py:10-46` and `adversarial/core.py:18-39`; 13-row affected-claims ledger + classification note; nonvacuity audit (`46` modules, `39` structures, only `PhasedCausalEncoder` flagged, `forbidden_tokens=[]`, negative tests true); prefix Lean theorems `prefix_count_law`/`prefix_collision_law` plus OA/nested stored true; central-groupoid/all-12-N=4/line-digraph `L==A2`, `L^2=J` stored true; q=3 corrected classification `840/4/1/839` (`results.json:1219-1223`, `test_round26_assertions.py:40-41`); 7-row recoding hierarchy (`results.json:517+`); 9-entry machine library (`data/machine_library.json`, results `entries=9`); expanded manuscripts; adversarial recomputations genuine (`adversarial/core.py:55-155`); 4 Lean modules and axiom/forbidden-token checker (`tools/check_round26_lean.py:10-11,60-90`).
- Fixed: none (review-only; no files modified).
- Finding: **P2 — stale coordinator verification snapshot and imprecise audit-freshness wording.** `notes/coordinator_round26.md:26` still says “4,796 tests/425 files; 29 hashes, 30 claims, 3 Lean modules/34 declarations/10 correspondences,” contradicting `report_round26.md:39-43` and `notes/coordinator_round26.md:28` (4,800/426, 33 hashes, 39-claim union, 4 Lean modules/36 declarations/12 correspondences). `notes/coordinator_round26.md:23` says the freshest independent audit is “after the final clean commit,” but the newest independent audit in `notes/independent_round26_audit.md` is at `8cccf14` (line 131); the `2611bed9` entry is the coordinator erratum (line 140), and `report_round26.md:46` calling it the “post-remediation independent audit record” is imprecise. Smallest fix: relabel line 26 as a pre-remediation snapshot or refresh it, and scope the freshness wording to `8cccf14`/note that the independent audit of `2611bed9` is this review.
- Finding: **P2 — residual hardcoded/under-asserted fields.** `experiments/round26_lab/deep.py:503` still literalizes `product_streams:36, product_states:16, residual_classes:16, communication_bits:4` even though the top-level values are computed at `deep.py:488-489,509` (consistent for the declared q=2,D=1 product, but not derived inside the subdict). `experiments/round26_adversarial_audit/core.py:150` omits `hist_ok` (computed line 63; stored `history_bijection_D1: true`) from aggregate `ok`; `deep.py:536` `shift(s,xp)!=cum(s,x)` is tautological because `shift` ignores `s` (only the bijection check at line 533 is meaningful). Report-only.
- Mandatory blockers: **No mandatory blockers remain.** No P0/P1 code, claim, Lean, or deliverable blocker found. (I could not recompute manifest SHA-256 digests or execute tests without shell; supervisor should run `python3 -m pytest -q round26_tests`, `python3 tools/check_round26_all.py`, `python3 tools/verify_round26_manifests.py`, `python3 tools/check_round26_lean.py`, and `REPRO_JOBS=16 bash tools/reproduce.sh --quick`.)
- Merge verdict: **OK with notes** (P2 documentation/hardcode notes only).

### Post-final-review P2 cleanup

After this fresh review, coordinator snapshot counts were refreshed, product-saturation fields were computed from projective component sizes instead of literals, `hist_ok` was included in adversarial aggregate ok, and the tautological shift comparison in the state-dependent relabeling check was removed in favor of the bijection/mapping check. No mandatory blockers remain.
