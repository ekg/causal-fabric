# Wave-5 R11 — Independent Wave-4 replication note

**Scope/timebox.** 15-minute pass; selected exact deterministic lanes only:
R1 contextual boundary, R7 conflict coverings/base tables, R8 factorization /
join loss / premium. R3 and R4 not replicated. No sibling module imported; no
Wave-4 `results.json` read during recomputation. Comparison was post-hoc in a
separate script.

**Artifacts.** `experiments/computation_as_spacetime/wave5/R11_replication/`:
`replicate_wave4.py`, `compare_wave4.py`, `results.json`, `comparison.json`,
`tests/test_r11_replication.py`, `README.md`.

**Validation.**
- `python3 .../replicate_wave4.py` exit 0 (~8 s), deterministic `results.json`.
- `python3 .../compare_wave4.py` exit 0: **267/267 exact fields match, 0
  mismatches** (`all_match: true`).
- `python3 -m unittest .../tests/test_r11_replication.py -v` → **14 tests
  passed** (~32 s).
- Primary Wave-4 source values compared only from stored `results.json` after
  independent computation.

**Exact matches (highlights).**
- R1: parity local 2/2/2, global 0, GF(2) ranks 2/3; Mermin local 4×6, global
  0, ranks 5/6; stochastic parity ranks 7/7, one free parameter, nonnegativity
  bounds `[1/2, 0]`, no nonnegative joint; OCB algebra all true, trace 4,
  `tr P+=8`, rank 8; OCB `p_succ=(2+√2)/4` violates 3/4 by `(√2−1)/4`;
  pinched `p_succ=(4+√2)/8` does not violate.
- R7: fabric counts 1/4/41/916; `F_2`/`F_3` 8/12 events, 11/16 configs, 2/3
  components, weak yes strong no, intra-fibre pairs 8/24; minimum base size 4,
  12 admitting fabrics = 1 diamond iso class; `B/P/V` configs 6/11/5, `P`
  derived-conflict 32 ordered pairs; `P→B` proper ACF with all fibres 2 and all
  checks true; `V` only weak-unlabelled valid; all five `P` base iso tables
  match; R6 oriented caveat matches.
- R8: 25/25 factorization rows match `ord=ceil(n/A)`, `beta=2^(ceil(n/A)-1)`;
  `E_5` (loss 1/ord 2 at A=1; loss 0/ord 1 at A=2); 350/350 join-loss identity
  and lossless iff L1∧L2, 230 lossless; premium Q=2 144/26/2, Q=3 3136/1258/2;
  complete-availability sequence `[0,2,3,4,10,12,14,16]`, exhaustive m≤3 peaks
  `{1:1,2:4,3:6}`.

**Mismatches.** None among the 267 compared fields.

**Residual risks / limits.**
- Replication is finite-value only; shares mathematical definitions (independent
  code, not independent theory). R1 OCB exact matrix arithmetic uses SymPy.
- R3/R4/R6/R9/R10 not independently replicated.
- No claim of novelty, physical spacetime, curvature, quantum gravity or agency.
