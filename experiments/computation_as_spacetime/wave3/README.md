# Wave-3 Computation-as-Spacetime Laboratory — Lane Index and Verification

This directory is the Wave-3 laboratory under the Computation as Spacetime
program ([`DIRECTION.md`](../../../../DIRECTION.md),
[`COMPUTATION_AS_SPACETIME_PROGRAM.md`](../../../../COMPUTATION_AS_SPACETIME_PROGRAM.md),
[`WAVE3_BRIEF.md`](../../../../notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md)).
Every lane is deterministic, standard-library only, and makes no physical,
relativity, quantum-gravity, dimensional or agency claim. Finite numbers are
exact computations; infinite/asymptotic statements are symbolic unless a
machine-checked proof is present.

## Verification entry point

```bash
cd experiments/computation_as_spacetime/wave3
python3 verify_all.py
```

`verify_all.py` is stdlib-only. It runs each lane's tests from the lane's own
directory with `PYTHONDONTWRITEBYTECODE=1` (plain test functions for R1/R2,
`unittest` for R3, R4, R6, R7, R8 and the visual story), checks the committed
JSON/SVG/HTML artifacts and key exact invariants, explicitly records that R5
is absent, and writes `verification_summary.json`. It exits 0 iff every command
and check passes.

Last run: **8/8 test commands passed; 113/113 checks passed;
`overall_ok = true`; `r5_absent = true`.**

## Available Wave-3 lanes

| Lane | Directory | Artifact(s) | Tests | What it is / honest status |
|---|---|---|---|---|
| R1 | `R1_falsification/` | `results.json`, `PREREGISTRATION.md` | `tests/test_r1_falsification.py` (8 plain tests; 14 verify checks) | Executed generativity falsification suite, 480 fabrics (12 families × 40 held-out seeds). `H-GEN-F` supported; `H-GEN-D` refuted by preregistered scalar rule (`S8` survives controls+gadget inflation); `H-GEN-O` refuted but flagged as a finite-window adaptation artifact. **Honest miss:** metadata-only classifier BA 0.9938 (>0.60 threshold) = preregistered blinding failure; `NEG-TOWER` accepted 40/40; full caveats in lane README. |
| R2 | `R2_blinded/` | `results.json`, `PREREGISTRATION.md` | `tests/test_r2_blinded.py` (9 plain tests; 25 verify checks) | Blinded reconstruction on 384 examples (main 356 + reversed 28). Localized core arity 0.8026; orbit-identifiable arity 112/112; underdetermined 71/116. **Honest boundaries:** reversed-presentation arrow 0.5714; uniform-orbit arity diagnostic 0.2105; legacy L5 audit kept historical and post-hoc diagnostic not promoted. |
| R3 | `R3_geometry/` | `results.json` | `tests/test_r3_geometry.py` (11 unittest tests; 14 verify checks) | Matched-budget geometry comparison, 10 main families (N=36) and 8 exact small controls (N=16). All four 4-regular families share degree sequence yet differ in overlap reconstruction/cancellation/growth/separators; 4×4 torus is exactly Q4; grid F1 2/3; small `grid_4x4_torus` control misses `2d_grid` class (honest negative). |
| R4 | `R4_repair/` | `results.json` | `tests/test_wave3_r4_repair.py` (6 unittest tests; 13 verify checks) | Damage, repair, replacement lineages and object identity on finite labelled posets. Relay-chain thread sizes `[5,4,3,2,1]`; copies share pattern but not thread; repair reachability is coarser than threads for two of five cases. **Correction recorded:** printed T8 witness `{00,11}` does not collapse; corrected witness `{00,10}` does. |
| **R5** | **ABSENT** | — | — | **No R5 lane exists in this Wave-3 directory.** There is no `R5_*` directory, script, results or tests; the lane numbering has a gap between R4 and R6. Do not infer or fabricate R5 results. `verify_all.py` records `r5_absent: true` and fails if any `R5*` directory appears (R5 is not an indexed lane). |
| R6 | `R6_infinite_obstructions/` | `results.json` (27,387 bytes, SHA-256 `64153be3…c0d694`) | `tests/test_r6_infinite_obstructions.py` (10 unittest tests; 23 verify checks) | Infinite/locally finite fabrics via exact finite windows + symbolic certificates; CSP finite-witness vs cofinal obstructions (triangle, odd cycles, `N`-decrement, cofinal `FIN`); 2-/3-sheet acyclic conflict-fabric covering twins with identical rooted past views; horizon-limit pairs. **Fix this pass:** mixed int/str `TypeError` in `downset`/`interval`/`covers` repaired with `key=str` / `(str,str)` keys, exact set semantics preserved. **Caveat:** committed `conflict_hereditary=False` reflects oriented conflict-pair storage (see lane README). |
| R7 | `R7_visuals/` | `outputs/fig1_grid_expander_tree.svg`, `fig2_covering_twins.svg`, `fig3_repair_lineage.svg` | `test_visuals.py` (14 unittest tests; 4 verify checks) | Stdlib inline-SVG visual explorations (grid vs tree vs expander; covering twins; repair lineage). Figures are exact finite illustrative fixtures, not theorems; SVG freshness/self-containment checked. `R7_visuals/README.md` also carries the older Wave-2+Wave-3 index. |
| R8 | `R8_independent/` | `results.json` | `tests/test_r8_independent.py` (10 unittest tests; 16 verify checks) | Independent Wave-3 oracle: 14/14 theorem checks passed; 8 benchmark families; covering graphs, finite-state and cofinal probes; targeted cross-checks of R1–R4. `results.json` was regenerated this pass so `crosscheck.wave3_results_discovered` includes R6 (5 discovered lanes, 4 targeted adapters). |
| M6 | `visual_story/` | `index.html` | `test_story.py` (10 unittest tests incl. Node core test; 3 verify checks) | Self-contained interactive explainer: complete fabric, two foliations, parity obstruction, C3/C6 covering twins, established-vs-speculative ledger. Node core test skips only if `node` is absent; this run had Node v26.13.1 and passed. Companion note `M6_visual_story.md`. |

## Wave-3 research notes

Lane notes and synthesis records live in
`notes/computation_as_spacetime/wave3/`: `WAVE3_BRIEF.md`, `T1`–`T10`,
`ALT_FRAMEWORK_D.md`, `ALT_FRAMEWORK_F.md`,
`CROSS_DISCIPLINARY_TRANSFER.md`, `INDEPENDENT_WAVE2_REVIEW.md`,
`R1_falsification_generativity.md`, `R2_blinded_reconstruction.md`,
`R3_geometry_matched_budget.md`, `R4_repair_lineages.md`,
`R6_infinite_coverings.md`, `R7_visuals.md`, `R8_independent_oracle.md`,
`M6_visual_story.md`.

## Scope and preservation rules

- No Lean files, manuscript edits or commits are part of the Wave-3 lab edits
  recorded here.
- No lane artifact is overwritten by `verify_all.py`; it only reads artifacts
  and writes `verification_summary.json`.
- Exact results and honest misses are preserved as computed (including R1
  blinding failure and boundary tower acceptance, R2 reversed-presentation and
  uniform-orbit boundaries, R3 small-grid control miss, R4 printed-witness
  correction and reachability/thread disagreement, R6 oriented-conflict flag).
- R5 remains absent; no placeholder counts or results are supplied for it.
