# Round-2 Program G3 — exact tensor/network/correlation geometry examples

Read `DIRECTION.md` first. Governing Round-2 orientation:
`notes/spontaneous_organization/round2/orientation.md`; operator directive:
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Main note:
`notes/spontaneous_organization/round2/G3_tensor_geometry_exact_examples.md`.

All calculations are finite and exact (`int`, `fractions.Fraction`, exact
log2-prime dicts). No floating point, randomness, wall clock, supplied global
clock, metric or topology is used as a primitive. All physical/quantum/gravity
lifts are unclaimed.

## Files

- `g3_core.py` — exact rational flattening ranks, tensor-to-MPS decomposition
  and contraction, projection loss, exact uniform total correlation, Boolean
  rank (box cover), code distance/erasure-correctability profile,
  exact i.i.d.-erasure survival probability and expected rounds to extinction,
  and exact pair-read one-site-write GF(2)-linear repair-event BFS.
- `run_all.py` — deterministic generation of `data/results.json`.
- `verify_results.py` — separate compact recomputation of headline numbers from
  raw tuple lists; exits 0 on PASS.
- `test_g3_exact.py` — pytest assertions.
- `data/results.json` — exact certificates.
- `data/sources.json` — external literature ledger with URLs and fetched
  theorem/page labels.
- `notes/spontaneous_organization/round2/G3_tensor_geometry_exact_examples.md`
  — research note: claims, counterexamples, scope limits and literature ledger.

## Commands

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/run_all.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/verify_results.py
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/test_g3_exact.py -q
```

## Headline results

1. `repetition4` vs `even_parity4`: identical complete set of all 7 bipartition
   flattening ranks (all 2) and identical exact minimal OBC-MPS bond profile
   `(2,2,2)` with explicit verified contractions, yet code distances 4 vs 2,
   erasure survival at p=1/2 `15/16` vs `5/16`, expected extinction rounds
   `16` vs `16/11`.
2. `same_geometry_d1` vs `same_geometry_d2`: same size 3, same all 7 cut
   flattening ranks, same MPS profile `[1,2,2]`, same projection loss 5, same
   exact total correlation `2 log2(3) - 2`; distances 1 vs 2 and survival
   `3/8` vs `1/2` (Boolean rank 2 vs 3 does separate them; no single scalar is
   claimed sufficient).
3. Nondegenerate lossless product (box) relations have distance 1, hence no
   single-site erasure persistence. Two-component matching persistence forces
   projection loss `m^2-m` and local profiles `(m,m)`; exact family `m=2..6`.
4. Exact local repair-event complexity: repetition needs 1 pair-read
   one-site-write event per single erasure; even parity needs 2 for n=4
   (general lower bound `n-2`; 1 for n=3). This is distinct from MPS bond
   dimension, which is 2 for both repetition4 and parity4.
5. Singleton-type structural bound: tolerating all t erasures while retaining
   `|C|` states forces `|C| <= 2^(n-t)`; exact n=4 enumeration gives maximum
   sizes `16,8,2,2,1` for t=0..4, with bound tight at t=0,1,3,4 and non-tight at
   t=2 (`2 < 4`).

Nonclaims: these are exact finite relational/tensor facts. Tensor geometry here
is a linear-algebraic representation of abstract indicator tensors, not physical
spacetime, dimension, area law or curvature; "rounds" are a declared abstract
process step, not a primitive clock.
