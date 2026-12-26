# Round 32 Status

- Baseline `f9b69d0`; additive Round-32 tree only; root historical claims and Round1-31 artifacts preserved.
- Lane checks: 4/4 (`factorization`, `projection_hierarchy`, `cutoff_tightness`, `certificate_verifier`).
- Claims: `R32REF-01..09` corrected additively (`R32REF-01`/`R32REF-05` refuted; others qualified); certified counterexample certificate and Lean `CausalCounterexample.lean` committed; sources inherited 19-record ledger + 5-row novelty matrix updated in errata.
- Lean: `CausalRound32Refinement.lean`, 3 theorem declarations, compile rc=0, standard axioms only; theorem map 10 rows.
- Verifier: 37/37 corrupted fields rejected; worker harness results committed in `data/worker_results.json`.
- Gates: checker PASS; Round32 contract pytest PASS; preserved Round26-31 checkers PASS; REPRO_JOBS=16 quick gate log `notes/round26_round32_quick_gate.txt`; clean committed/pushed final tree.
