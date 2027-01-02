# R2 — Independent Replication of Wave-3 Lanes (Wave 4)

*Stdlib only; no Wave-3 imports; `replicate.py` never reads Wave-3 JSON. Written within one 22-minute timebox, no commit, no edits outside this lane and `notes/computation_as_spacetime/wave4/R2_wave3_replication.md`.*

## Conceptual orientation (per `DIRECTION.md`)

- **Question.** Are the Wave-3 laboratory claims reproducible from their stated definitions by an independent implementation, and which apparent results are artifacts of representation?
- **Alternatives.** Exact agreement indicates robust finite invariants; disagreement or representation-dependence (e.g. symmetric vs oriented conflict storage) indicates a modelling artifact rather than a structural fact.
- **Advance / boundary / failure.** Advance: independent recomputation of 78 exact checks across four lanes. Boundary: scope is core finite claims, not every Wave-3 field; seeded R3/R6/R8 families and R1/R2 are not replicated here. Failure would be copying stored JSON or importing lane code; neither occurs.
- **Avoiding proxy progress.** Checks are exact equalities against published headline values, not a score. The 78/78 count is a coverage report, not evidence of conceptual progress.
- **Unresolved.** R1 generativity certificate/controls and R2 blinded reconstruction metrics remain unreplicated in this lane; seeded R3 families (`random_4reg_36_*`, `rewired_grid_36_*`, `random_layered_*`) and R6 infinite-family windows are not covered.

## Files

- `replicate.py` — independent implementations:
  - **R3**: graph builders, diameter/radius, exact balanced separator (n=16; lower bound to size 3 for n=36), exact doubling cover number (n=16), overlap-graph observer F1, explicit Gray-code `C4 × C4 ≅ Q4` edge isomorphism.
  - **R4**: own permutation embedding enumerator, strict-interior and literal D4 replacement edges, union-find threads, two-copies and redundant-repair checks, erasure-record injectivity audit.
  - **R6**: diamond and 2-/3-sheet covers, conflict-free downsets by brute force, canonical past-view codes over all root-preserving permutations, explicit bijection witness, triangle CSP minimal unsat, FIN ∧ INF finite-prefix table.
  - **R8**: exhaustive rooted-family enumeration `n=0..4`, hereditary and all-active counts, forcing relation, quotient classes, lower-set property, configuration-local non-global pairs on `n=3`.
- `tests/test_replication.py` — 6 stdlib `unittest` tests, including independent recomputation of key invariants (not just JSON inspection).
- `results.json` — full computed values, hard-coded headline expectations and per-check agreements.

## Commands

```bash
cd experiments/computation_as_spacetime/wave4/R2_replication
python3 replicate.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Both pass: **`all_checks_passed = true`, 78/78 checks; 6/6 tests**.

## Exact agreements (computed = Wave-3 published, also manually compared to Wave-3 `results.json`)

### R3 (deterministic controls and main families)

| value | replicated |
|---|---|
| `grid_4x4_torus` = `Q4` via explicit Gray-code bijection, 32 edges | bijection + edge-preserved true |
| small exact separators | path 1, cycle 2, torus 6, tree 1, star 1, complete 8 |
| small exact λ | path/cycle 3, torus 5, tree 5, star/complete 16 |
| small diameters (radius) | path 15(8), cycle 8(8), torus 4(4), tree 7(4), star 2(1), complete 1(1) |
| overlap F1 | path/cycle/tree/star/complete 1.0; torus 0.571429 (32 true, 80 predicted, 32 TP) |
| main deterministic N=36 | path d35/r18 sep1 F1 1; cycle d18/r18 sep2 F1 1; 6×6 grid d6/r6 sep≥4 F1 0.666667 (72 true, 144 predicted); tree d9/r5 sep1 F1 1 |

### R4

- `relay_chain::chain2_rooted`: 15 realizations, 20 strict edges, threads `[5,4,3,2,1]`, in/out max 4; literal D4 has 40 edges, same threads.
- `branch_merge::chain2_rooted`: 11 realizations, 8 strict edges, threads `[5,2,2,1,1]`, in-max 4, out-max 2; literal 24 edges.
- `two_copies`: 2 realizations, 0 edges, threads `[1,1]`.
- `redundant_repair::V_rooted_same_label`: 4 realizations, 2 strict edges, threads `[2,2]`; literal D4 merges to one thread.
- Erasure audit delete bit 0: `{00,11}` → `0,1` injective; `{01,10}` → `1,0` injective; `{00,10}` → `0,0` collision. Confirms the printed T8 witness `{00,11}` was wrong and `{00,10}` is the corrected witness.

### R6

- Base diamond: 6 configurations; cover2: 8 events, 11 configurations, 2 maximal events, causal relations 10; cover3: 12 events, 16 configurations, 3 maximal events, causal relations 15.
- Every cover event's rooted past view (poset + conflict) equals its base image view; independent explicit bijection witness passes; twisted negative control fails.
- Cover2 has no configuration of all events, yet every event lies in some configuration; fibre sizes all 2.
- Triangle binary CSP: exactly one unsatisfiable subset `[0,1,2]`, all 2-subsets satisfiable; FIN ∧ INF has no finite witness and every prefix extends both ways.

### R8

- Rooted families `n=0..4`: totals `[1,2,8,128,32768]`; hereditary `[1,2,5,19,167]` (Dedekind−1); all-active `[1,1,5,109,32297]`.
- Forcing on all 128 rooted families on 3 events: quotient-size distribution `{1:2, 2:18, 3:108}`; all 128 families have configurations as lower sets; 38 families have a configuration-local order pair not globally forced.

## Disagreement / bug found

**R6 conflict storage is oriented, not symmetric.** Wave-3 `results.json` records `num_conflict_pairs = 16` (cover2) and `48` (cover3) and `conflict_hereditary = false`. Recomputing with the mathematically symmetric conflict relation gives **32** and **96** pairs and `conflict_hereditary = true`. The stored orientation is an artifact of emitting only `i<j` sheet pairs in `_pairs`; the symmetric closure is what the definitions imply. Configuration counts (11/16), maximal counts (2/3), fibre sizes and all rooted past-view codes are unchanged, so every headline twin claim survives; only the pair count and heredity flag in Wave-3 are representation artifacts (already caveated in the R6 README, now independently confirmed). No other replicated value disagreed.

## Limits and residual risks

- No R1/R2 replication; no seeded R3/R6/R8 families; no infinite-family R6 symbolic certificates; no full R3 majority/parity dynamics or defect counts.
- R3 overlap classifier is deterministic and same-worker; F1 is descriptive, not a generalization measure.
- Exact small doubling covers are brute force; N=36 geometry uses only deterministic families and a separator lower bound up to size 3.
- The 78 checks are headline-value equalities, not a proof of the underlying mathematical claims.
