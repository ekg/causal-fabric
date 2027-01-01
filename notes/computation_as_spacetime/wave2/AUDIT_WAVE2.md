# Wave-2 Audit — Computation as Spacetime (Computation-as-Spacetime program)

*Independent research-worker audit, 2027-01-02. Strict 20-minute timebox; no new web searches; no code fixes; no commit.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

- **Conceptual question.** Does the Wave-2 computational-spacetime laboratory and Lean core support the `DIRECTION.md` question — what must a causal fabric possess for coherent, extended, generative computation — without installing unearned clocks, geometry, primitive object labels, or vacuous formal certificates?
- **Alternatives kept distinct.** (i) Exact finite witnesses and counterexamples; (ii) blinded reconstruction/evaluation with controls; (iii) resource-bounded/interface-indexed theorems; (iv) classical-definite formal cores versus claims about general fabrics; (v) supplied representation versus derived/invariant structure. The audit checks whether artifact claims respect these distinctions.
- **What counts as advance / boundary / failure here.** Advance: exact constructions that separate represented structure from intrinsic structure. Boundary: named counterexamples or exact impossibility statements with hypotheses. Failure: wrong status labels, code/README/note contradictions, nonvacuous-witness claims without witnesses, forbidden axioms, or operational correspondence overstated.
- **Avoiding proxy progress.** Counts of tests, theorems, or accuracy are not treated as progress; the report checks whether stated claims are reproduced and whether the formal/lab correspondence is faithful.
- **Unresolved.** A full line-by-line audit of every Wave-2 theory note (`T1`–`T10`, `ALT_*`, `FALSIFICATION_PROGRAM`, `INDEPENDENT_SYNTHESIS`) was outside the strict timebox; this audit prioritizes the executable laboratory, Lean core, lab READMEs/notes, and the Lean integration README.

## Evidence: commands run and independent recomputation

All executables were run in a `/tmp` copy first so the repository artifacts were not overwritten; hashes of regenerated files were compared against the committed Wave-2 copies.

1. **Lab core tests.** `cd experiments/computation_as_spacetime/wave2 && python3 -m pytest -q` → `59 passed`.
2. **Lane tests + top-level Wave-2 tests.** `python3 -m pytest -q tests/test_l8_independent_oracle.py tests/test_wave2_l3_objects_gliders.py experiments/computation_as_spacetime/wave2/L2_foliations/tests experiments/computation_as_spacetime/wave2/L5_blinded/tests experiments/computation_as_spacetime/wave2/L6_observer/tests experiments/computation_as_spacetime/wave2/L7_visualizations/test_visualizations.py` → **1 failed, 61 passed** (failure detailed below).
3. **Lean verifier.** `python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_audit.json` → exit 0, PASS; 557 constants checked, 316 theorems, 0 axiom violations, 218/218 `#print axioms` probes observed, all dependencies within `{propext, Classical.choice, Quot.sound}`; no `sorry`, `admit`, `native_decide`, `unsafe`, or custom `axiom` in executable source. (An independent crude grep also found no executable forbidden tokens.)
4. **Lane regeneration (temp copy).** L1 `run_experiment.py`, L2 `l2_foliations.py`, L3 `l3_objects_gliders.py`, L4 `experiment.py`, L5 `run_experiment.py`, L6 `l6_observer_views.py`, L7 `generate_visualizations.py`, L8 `run_all.py` all exited 0. Regenerated L2/L3/L5/L6/L7/L8 `results.json` and SVGs were byte-identical to committed copies. L1 differed only in `generated_utc` and `runtime_seconds`; L4 differed in the temp copy only because the external Round-32 certificate path was not copied; re-running L4 in the repository gave `independent_check.py` exit 0 with `{"checks": 65, "failed": 0, "ok": true}`.
5. **Independent recomputations (not merely stored-result checks).**
   - **L1:** independently implemented Rule-90 mod-2 path DP on the 61-cycle and summed over source times → **313,418** effective pairs, matching stored `313418`. (Initial independent formula omitted the 61 spatial sources; corrected and matched exactly.)
   - **L2:** brute-force all 24 permutations of the diamond poset → **2** linear extensions; brute-force all surjective order-preserving maps → **3** strict layerings with simultaneous-pair counts `{(),((b,c),)}`, matching stored counts.
   - **L3:** independently simulated Rule 110 on `N=140, T=42`, constructed the ether reference and depth-2 past-cone defect predicate → **240** glider defect events; independently recomputed the uniform-1 reference → **5227** defects, matching `results.json` and the companion note (not the README; see finding M-04).
   - **L6:** independently generated depth-`h` non-backtracking view codes for `C3` and `C6` → identical for depths 0..6; independent clockwise return times **3** and **6**. Checked `C3/C6` passive equality against stored checks.
   - **L7:** independently simulated ECA Rule 80 open-box `W=13,T=9` → **117 events, 296 covers, 18 live defect events**; `F2` raw `2t+x` distinct values 29, merging endpoint pairs gives 27 slices, matching outputs.
   - **L8:** independently enumerated all rooted families on 3 tokens → **128 total, 109 active-all, 19 hereditary total, 9 hereditary active-all**, matching `test_lab_core.py` / `results.json` counts and clarifying the note wording.
   - **L5:** independently recomputed object accuracy and balanced accuracy from the stored confusion matrix: `(64+22)/92 = 0.9348`, balanced `(64/69+22/23)/2 = 0.9420`; verified preregistration SHA-256 `fb60c85a…d4` matches `PREREGISTRATION.md`. Full byte-identical regeneration confirms determinism.
   - **L4:** independent checker (does not import `experiment.py`) passed all **65/65** checks against `results.json` and the Round-32 certificate; parity triangle, K4, join-tree, parity-fiber rank and Round-32 fields are consistent with the note.

## Findings, ordered by severity

### Critical
- **None.** No false Lean theorem, forbidden axiom, fabricated stored result, or critical operational contradiction was found. All executable lane generators reproduce their committed outputs (up to timestamps/paths as noted), and the Lean verifier passes with standard axioms only.

### Major

**M-01 — Failing Wave-2 test/checker: `tests/test_l8_independent_oracle.py:69` (with `experiments/computation_as_spacetime/wave2/L8_independent_oracle/run_all.py:13-16`).**
`test_stdlib_only_and_no_nondeterministic_imports` fails with `AssertionError: ('run_all.py', 'core')` because the `ast.Import` branch asserts `root in stdlib`, while `run_all.py` has a deliberate `import core` fallback for direct script execution (line 16) and the same test defines `local = {"core", "run_all"}` only for the `ImportFrom` branch. This is a real failing checker and contradicts the note's reproduce-and-validate claim. **Suggested correction:** permit `root in stdlib or root in local` in the `ast.Import` branch (or remove the fallback import while keeping package execution); re-run the test.

**M-02 — Lean operational-correspondence gap / misleading “configuration-local” witness: `proofs/lean/CausalFabric/Config.lean:256-266, 292-336`, with `proofs/lean/CausalFabric/README.md:203` and `experiments/.../lab_core.py` (`witness_disjunctive_causation`).**
`disjunctiveFabric` is a hereditary family (`configs` are all subsets of `{0,2}` or `{1,2}`, so `{2}` is admitted). It is **not** the lab's `witness_disjunctive_causation`, whose family is deliberately non-hereditary and omits `{e}`; in the lab family configuration-local forcing gives `a < e` in `{a,e}` and `b < e` in `{b,e}`. In Lean, `disjunctiveLocalDep` is a hand-supplied annotation unrelated to the derived `Forcing`/configuration-local order, and `disjunctive_local_pattern`/`disjunctive_witness` are therefore true by definition of that annotation, not derivations of local causal order. The module docstring (lines 13-16) says the annotation “records” the local pattern, and the README maps `Config.lean` to `lab_core.py`/`test_lab_core.py`, creating an operational-correspondence overclaim. **Suggested correction:** either (a) add a non-hereditary configuration-family structure and derive configuration-local forced order in Lean, proving the lab witness; or (b) explicitly relabel `disjunctiveLocalDep` as a non-derived annotation in the theorem statements/docstrings and remove the implication that `disjunctive_witness` formalizes the lab's derived local order.

**M-03 — Missing advertised nonvacuity / false docstring in Lean: `proofs/lean/CausalFabric/Resources.lean:28-32` versus EOF at line 399; contradicted by `proofs/lean/CausalFabric/README.md:204`.**
The `Resources.lean` module “Main results” claims “Nonvacuous finite witnesses: a fan-in-2 parity tree on 4 inputs attaining `4 = 2^2`; a star realization ...; and a serialized-input equality chain ...”. No such declarations exist in `Resources.lean` (or any other Lean module); the README explicitly says these are “external T2/T6/L1 lab witnesses, not Lean declarations.” The main `card_sourceCone_le_pow`/`boundary_card_lower` statements therefore have no Lean nonvacuity witness. **Suggested correction:** delete/replace the false “Main results” bullet with a pointer to the external witnesses (or add the three concrete witness declarations, with their exactness checked, and include them in the axiom audit). This is the clearest missing-nonvacuity finding.

**M-04 — Wrong numbers in L3 README: `experiments/computation_as_spacetime/wave2/L3_objects_gliders/README.md:94-97`.**
The README says `a_glider` has `1526` defects under uniform-0 and `780` under uniform-1. Recomputed `results.json`, the companion note (`notes/computation_as_spacetime/wave2/L3_objects_gliders.md:67-68`) and an independent simulation give **5600** (every event, fraction 1.0) under uniform-0 and **5227** under uniform-1. (The 5600 event count is also consistent with `(T-2)·N = 40·140`.) **Suggested correction:** replace `1526`/`780` with `5600`/`5227`, and ideally generate these numbers in the README from `results.json` to prevent drift.

**M-05 — Incorrect interpretation of horizon/record-capacity result: `notes/computation_as_spacetime/wave2/L6_observer_views.md:75`.**
The note says “`past_size`/exact length needs `h≥3` on this family and is never recovered once saturated.” For the chain family `n=1..8`, the causal-horizon record is `min(n,h+1)`; at `h=3` the partition is `{1},{2},{3},{4..8}` (and `results.json` only computes horizon depths 0,1,2), so exact length is not reconstructed. Exact length requires `h≥7` (so `h+1≥8`); this is also inconsistent with the same note's own list `m=4: {1},{2},{3},{4..8}`. The `past_size`/`past_height` at `h=3` statement belongs to the separate poset-fabric universe (max height 4), not this chain family. **Suggested correction:** restate as “on the chain family, exact length requires horizon depth `h≥7`; the poset-fabric past_size/past_height needs h=3 in that separate universe,” and align with the computed horizon architectures.

### Minor

**m-01 — Stored L1 claim string contradicts code/README/note: `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json:941` vs `run_experiment.py:1122-1128` and `README.md:71` / note line 26.**
The results `claim` says the common initial patch is on `[-6,6]`; the actual code creates a patch of length `4h+1 = 25` and writes it over `range(-2h, 2h+1) = [-12,12]`. The README/note and code comment say `[-12,12]`/`[-h,h]` inconsistently; the code comment at 1122 is also wrong. The depth-6 causal future only depends on `[-6,6]`, so the non-identifiability conclusion is unaffected, but the stored claim is factually wrong about the construction. **Suggested correction:** change the claim/comment to `[-12,12]` (or change the patch construction to `[-6,6]` consistently and regenerate `results.json`).

**m-02 — Lean docstring names a non-existent declaration: `proofs/lean/CausalFabric/Observers.lean:24`.**
`Main results` lists `record_eq_of_boundary_view_iso` / `extension_indistinguishability`, but no constant named `extension_indistinguishability` exists; the relevant theorem is `record_eq_of_boundary_view_iso` (whose docstring says “Extension indistinguishability”). **Suggested correction:** remove the alias or rename the theorem consistently; regenerate the README snapshot only if theorem counts change.

**m-03 — L8 note wording ambiguity about hereditary counts: `notes/computation_as_spacetime/wave2/L8_independent_oracle.md:41-42`.**
“All rooted families on 3 events: 128, of which 109 have all events active; 19 hereditary” can be read as 19 of the 109 active families, but the actual count is 19 hereditary total and **9** hereditary with all events active (confirmed independently and by `test_lab_core.py`). **Suggested correction:** write “19 hereditary total, 9 of them with all events active.”

## Lane-by-lane status summary

| Lane | Stored result reproducibility | Independent recomputation | Status |
|---|---|---|---|
| `lab_core` | `pytest`: 59 passed | Exhaustive 3-token tests in suite; independent L8 enumeration 128/109/19/9 | Pass |
| L1 CA fabrics | Regenerated; only `generated_utc`/`runtime_seconds` differ | Rule-90 effective pairs 313,418 exact match | Pass with minor m-01 |
| L2 foliations | Byte-identical regeneration; lane tests pass | Diamond 2 linear extensions, 3 layerings | Pass |
| L3 objects/gliders | Byte-identical regeneration; tests pass | Rule-110 glider defects 240; uniform-1 5227 | Pass with major M-04 in README |
| L4 compatibility | Regenerated (certificate path caveat in temp); repo `independent_check.py` 65/65 | Independent checker does not import `experiment.py` | Pass |
| L5 blinded | Byte-identical regeneration; 9 tests pass; prereg SHA-256 matches | Accuracy/balanced accuracy recomputed from confusion matrix | Pass |
| L6 observer | Byte-identical regeneration; 16 tests pass | C3/C6 view equality and return times 3/6 | Pass with major M-05 in note |
| L7 visualizations | SVG outputs byte-identical; tests pass | Rule-80 fixture 117/296/18 and F2 27 slices | Pass |
| L8 independent oracle | `run_all` 11/11 checks; **top-level test failure** | Independent 3-token rooted-family counts match | Partial: M-01 failing test |
| Lean core | Verifier PASS, exit 0; 557 constants/316 theorems, 0 axiom violations | Independent static forbidden-token scan; inspected theorem statements | Pass verification; M-02/M-03 correspondence/nonvacuity gaps |

## Residual risks and limits

- No new web searches were performed (per task instruction); external literature claims in the notes were not re-fetched in this pass. The primary-source novelty/attribution claims are therefore left as found.
- The `T1`–`T10` theory notes, `ALT_FRAMEWORK_*`, `FALSIFICATION_PROGRAM_WAVE2.md`, `INDEPENDENT_SYNTHESIS_WAVE2.md`, `NULL_MODEL_CHALLENGE.md`, and `BIBLIOGRAPHY_GAPS.md` were only spot-checked, not line-audited; findings M-01–M-05 concern the executable lab, its READMEs/notes, and the Lean core.
- L4's `independent_check.py` depends on a repository-external path (`experiments/round26_round32/round33/data/projection_certificate.json`); it passes in the repository but is not self-contained when copied alone. This is a reproducibility limitation, not a mathematical contradiction.
- The Lean verifier's static scan is source-level and the axiom audit checks the compiled environment; docstring claims (M-03) are not kernel-checked and therefore require manual review.
- Regenerated L1/L4 files in the temp copy differed only for non-semantic/temporary-path reasons as described; no repository artifact was modified by regeneration.

**Bottom line:** Wave-2's executable core and Lean kernel checks are largely reproducible and axiom-clean, but acceptance review should not rely on the current README/note as-is: one existing Wave-2 test fails (M-01), two Lean claims overstate what is formalized or nonvacuous (M-02, M-03), and four documentation/interpretation mismatches need correction (M-04, M-05, m-01, m-02, m-03).
