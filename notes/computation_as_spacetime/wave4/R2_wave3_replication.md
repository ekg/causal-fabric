# Wave-4 R2 — Independent Replication of Wave-3 Labs

*Timeboxed replication lane, 22 minutes. No commit. Artifacts: `experiments/computation_as_spacetime/wave4/R2_replication/`.*

## Question

Do core Wave-3 finite claims recompute from their definitions under a second, independent implementation that neither imports Wave-3 code nor reads Wave-3 stored JSON?

## What was replicated

Four lanes, chosen for exact finite claims with crisp definitions:

1. **R3 geometry** — deterministic small controls (`path_16`, `cycle_16`, `grid_4x4_torus`, `tree_16`, `star_16`, `complete_16`) and deterministic N=36 families (`path_36`, `cycle_36`, `grid_6x6_torus`, `tree_36`): degrees, diameter/radius, exact balanced separators, exact doubling constant, anonymous overlap-graph edge F1, and the Gray-code `C4 × C4 ≅ Q4` isomorphism.
2. **R4 repair/threads** — own permutation embedding enumerator, strict-interior vs literal D4 replacement edges, union-find threads on `relay_chain`, `branch_merge`, `two_copies`, `redundant_repair`, and the erasure-record injectivity audit.
3. **R6 covering twins/obstructions** — diamond base, 2-/3-sheet conflict covers, brute-force conflict-free downsets, canonical rooted past-view codes over all root-preserving permutations, explicit bijection witness, twisted negative control, triangle minimal-unsat CSP, FIN ∧ INF prefix table.
4. **R8 rooted families** — exhaustive rooted-family enumeration `n=0..4`, hereditary and all-active counts, forcing relation and quotient distribution on `n=3`, lower-set property, configuration-local non-global pair count.

## Exact agreements (78/78 checks; 6/6 tests)

- **R3**: Q4 bijection and edge preservation true (32 edges); small separators path 1, cycle 2, torus 6, tree 1, star 1, complete 8; small λ 3, 3, 5, 5, 16, 16; diameters/radii 15/8, 8/8, 4/4, 7/4, 2/1, 1/1; overlap F1 1.0 for path/cycle/tree/star/complete, `0.571429` for 4×4 torus (32 true, 80 predicted, 32 TP); N=36 path d35/r18/sep1/F1 1, cycle d18/r18/sep2/F1 1, 6×6 grid d6/r6/sep≥4/F1 0.666667 (72 true, 144 predicted), tree d9/r5/sep1/F1 1.
- **R4**: relay chain 15 realizations, 20 strict edges, threads `[5,4,3,2,1]`, in/out max 4, literal 40 edges; branch merge 11 realizations, 8 strict edges, threads `[5,2,2,1,1]`, in-max 4, out-max 2, literal 24 edges; two copies threads `[1,1]`; redundant repair strict threads `[2,2]`, literal merges to one. Erasure delete bit 0: `{00,11}` injective, `{01,10}` injective, `{00,10}` collides at `0,0` — confirms the corrected T8 witness.
- **R6**: base diamond 6 configurations; cover2 8 events/11 configs/2 maximal/10 causal relations; cover3 12/16/3/15; all rooted past views equal base with explicit bijection witness; twisted control false; every event in a configuration, no global configuration; fibres all 2; triangle unique minimal unsat `[0,1,2]`; FIN ∧ INF no finite witness.
- **R8**: totals `[1,2,8,128,32768]`; hereditary `[1,2,5,19,167]`; active `[1,1,5,109,32297]`; forcing quotient `{1:2,2:18,3:108}`; 128/128 lower-set families; 38/128 families with a local non-global order pair.

All values were also manually compared against the stored Wave-3 `results.json` files and match exactly, except the R6 conflict-orientation artifact below.

## Disagreement / bug

**R6 stores the conflict relation in one orientation only.** Stored cover counts are 16 and 48 conflict pairs with `conflict_hereditary = false`; the symmetric relation implied by conflict/heredity has **32** and **96** pairs and is hereditary. The orientation comes from emitting only `i<j` sheet pairs. Configuration counts, maximal-event counts, fibre sizes and rooted past-view codes are unaffected. This is a representation/implementation bug in R6's output (already caveated in its README), not a failure of the covering-twin claim.

## Residual risks

- R1 and R2 were not replicated in this timebox; seeded R3/R6/R8 families and infinite-family certificates were not recomputed.
- R3 replication covers deterministic families only; no majority/parity dynamics or defect counts.
- Exactness is finite and brute-force; 78 checks are headline equalities, not proofs of the underlying claims.
