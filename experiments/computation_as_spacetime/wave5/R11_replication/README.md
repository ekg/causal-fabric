# R11 — Independent Wave-4 replication (Wave 5)

Timeboxed independent replication of three Wave-4 lanes from their definitions:
R1 (contextual boundary), R7 (conflict coverings / base tables), and R8
(factorization invariants, join-loss identity, lossless premium). No sibling
module is imported and no Wave-4 `results.json` is read by the replication
script; comparison against stored Wave-4 outputs happens only afterwards in a
separate script.

## Files

- `replicate_wave4.py` — self-contained independent computation; writes
  `results.json`. Uses stdlib plus SymPy for exact OCB matrix algebra.
- `compare_wave4.py` — post-hoc exact field comparison to stored Wave-4
  `results.json`; writes `comparison.json`; exits nonzero on mismatch.
- `results.json` — independent outputs (R1, R7, R8).
- `comparison.json` — 267 field-level comparisons with match/mismatch details.
- `tests/test_r11_replication.py` — 14 stdlib `unittest` checks.

## Run (from repo root)

```bash
python3 experiments/computation_as_spacetime/wave5/R11_replication/replicate_wave4.py
python3 experiments/computation_as_spacetime/wave5/R11_replication/compare_wave4.py
python3 -m unittest experiments/computation_as_spacetime/wave5/R11_replication/tests/test_r11_replication.py -v
```

Runtime: replication ~8 s, comparison <1 s, tests ~32 s.

## What was independently recomputed

### R1 — Contextual boundary

- Parity triangle: local sections 2/2/2, global 0; GF(2) coefficient rank 2,
  augmented rank 3.
- Mermin square (3 row + 3 column ±1 contexts, fifth/sixth product signs
  +1,+1,+1,+1,+1,−1): local sections 4×6, global 0; GF(2) ranks 5/6.
- Stochastic parity obstruction: 13 equations, coefficient rank 7, augmented
  rank 7, one free parameter, signed consistent, nonnegative joint impossible
  with parameter bounds `[1/2, 0]` (lower `1/2`, upper `0`).
- OCB 4-qubit witness `W = (I + (T1+T2)/√2)/4`: `T1²=T2²=I`, `{T1,T2}=0`,
  `P+` projection, `W=P+/2`, `tr W=4`, `tr P+=8`, rank `P+=8`, rank `W=8`.
- Exact OCB protocol: 32 outcomes normalized; `p_succ = (2+√2)/4`;
  violates causal bound 3/4 by `(√2−1)/4`.
- Pinched diagonal process: trace 4, causally ordered; `p_succ=(4+√2)/8`;
  does not violate 3/4 (margin `(√2−1)/4` below bound).

### R7 — Conflict coverings and base tables

- Exhaustive conflict-fabric counts on 1..4 events: 1, 4, 41, 916.
- Covers `F_2`/`F_3`: 8/12 events, 11/16 configurations, 2/3 order
  components, all past views equal base image; order fibration and weak
  conflict fibration hold, strong conflict fibration fails; intra-fibre
  ordered conflict pairs 8/24.
- Minimum past-view base for `F_2` and `F_3`: no base of size ≤3; 12 admitting
  size-4 fabrics forming 1 isomorphism class (unique diamond), 916 tested.
- Poset event structures `B,P,V`: 6/11/5 configurations; `B` 2 maximal
  histories, `P` 4; `P` derived conflict 32 ordered pairs, `B` 2, `V` 0;
  derived conflict non-hereditary in `B,P` (`V` conflict empty); `B` unique
  least event `r`, `P` minimal events `{r0,r1}`; all prefix-closed, coherent,
  strict-poset configs and non-hereditary event-set families.
- `P→B`: all fibres size 2; injective on configurations; order well-defined;
  base coverage; UEL; proper labelled history profile match; co-occurrence
  graph connected; sheet-swap automorphism.
- `V` partition `p_V`: valid only as weak unlabelled set-only base; invalid for
  weak labelled and both poset modes.
- Base iso-class tables for `P`: weak unlabelled `{3:1,4:3,5:4,6:5,7:3,8:1}`;
  weak labelled `{4:1,5:1,6:3,7:3,8:1}`; poset unlabelled `{4:1,5:2,6:3,7:3,8:1}`;
  proper labelled `{4:1,5:1,6:3,7:3,8:1}` with 9 valid partitions.
- R6 oriented-conflict caveat: stored relation not symmetric, orientation-
  closed; symmetrization hereditary and equals derived conflict.

### R8 — Factorization, join loss, premium

- Parity factorization table `n=2..8`, `A∈{1,2,3,n}` (25 rows): exact
  `ord_min=ceil(n/A)`, `beta_min=2^(ceil(n/A)-1)`, all rows match; partition
  counts and exhaustive flags match.
- Single-corner `E_5`: A=1 join loss 1, ord 2; A=2 join loss 0, ord 1.
- 350 functional two-component charted realizations on 2×2 states, Q≤3:
  join-loss identity holds in 350/350; lossless iff L1∧L2 in 350/350; 230
  lossless realizations.
- Incidence support-splitting premium: Q=2 144 specs, 26 positive, max 2;
  Q=3 3136 specs, 1258 positive, max 2.
- Complete-availability premium sequence m=1..8:
  `[0,2,3,4,10,12,14,16]`; exhaustive minimum peaks m≤3: `{1:1,2:4,3:6}`.

## Exact matches/mismatches

`compare_wave4.py` checks **267 exact fields**: **267 match, 0 mismatch**
(`comparison.json`: `"all_match": true`). This includes all values above,
R1 OCB algebra/protocol exact strings, R7 cover/fibration/base-table fields
and R8 factorization/join-loss/premium tables.

## Scope and honesty

- Timeboxed replication: only R1, R7, R7's core base tables, and R8 were
  recomputed. R3 (blinded generativity) and R4 (no-ports) were not replicated;
  R10/R9/R6 were out of scope.
- Reimplementation uses the same mathematical definitions, independently coded.
  It is a replication of finite exact values, not a new proof or novelty claim.
- R1 exact matrix algebra uses SymPy; R7/R8 use stdlib only.
- No physical, quantum-gravity, dimensional or agency claim.
