# Round-2 Program G1 — information lower bounds and persistence

Read `DIRECTION.md` first. Governing Round-2 orientation:
`notes/spontaneous_organization/round2/orientation.md`; operator directive:
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Research note:
`notes/spontaneous_organization/round2/G1_information_lower_bounds_persistence.md`.

This G1 artifact set is separate from the concurrent G3 artifact set in the same
program directory (`g3_core.py`, `run_all.py`, `data/results.json`); no G3 file
is modified. All arithmetic is finite and exact (`int`, `fractions.Fraction`,
exact log2-prime dicts read-only from committed Round-1 Lane G `g_core.py`). No
randomness, wall clock, global clock, supplied metric/topology or physical lift
is used.

## Files

- `g1_core.py` — Hamming damage graphs `G_k`, persistence capacity
  `cc(G_k(E))`, box/projection loss, box-separation lemma, local bijections /
  quotients / marginalization / conditioning / duplication / union, exact
  flattening ranks, binary L-shape and 2x2-box gadget candidates, exact maximum
  separated family search, Hamming and small codes.
- `g1_run_all.py` — deterministic generation of `data/g1_results.json`.
- `verify_g1_results.py` — independent compact recomputation (does not import
  `g1_core`/`g1_run_all`); exits 0 on PASS.
- `test_g1_exact.py` — pytest checks (9 tests).
- `G1_README.md` — this file.
- `data/g1_results.json` — exact certificates.
- `data/g1_sources.json` — external literature ledger with URLs, evidence
  labels, page/theorem labels and read-only provenance.
- `notes/spontaneous_organization/round2/G1_information_lower_bounds_persistence.md`
  — full research note.

## Commands

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/g1_core.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/g1_run_all.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/verify_g1_results.py
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/test_g1_exact.py -q
```

## Headline results

1. **Exact persistence capacity.** For support `E ⊆ ∏ Q_i`, known single-site
   overwrite/erasure capacity equals the number of connected components of the
   Hamming graph `G_1(E)` (edges at Hamming distance 1); unknown single-site
   overwrite capacity equals components of `G_2(E)` (distance ≤2). Every full
   box has capacity 1. Two box fibers are k-damage separated iff their
   coordinate projections are disjoint in at least `k+1` coordinates.
2. **Projection loss is not a monotone predictor.** Exact binary minimum `L_1`
   by capacity: `2^3 -> {1:0,2:2,3:5,4:4}`, `2^4 -> {1:0,2:2,3:5,4:4,5:7,6:10,7:9,8:8}`;
   capacity ≥2 forces `L_1 ≥ 2`, but `min L_1(3)=5 > min L_1(4)=4`.
3. **Representation map.** Capacity is invariant under local bijections,
   non-increasing under surjective local quotients and marginalization,
   non-decreasing under coordinate duplication, can increase under conditioning
   while `L_1` decreases, and union can increase or decrease it. TC and cut
   flattening ranks fail to order capacity (parity: TC=1 bit, all cut ranks 2,
   capacity exponential; connected 3x3: rank 3, capacity 1).
4. **Correlation premium and capability.** In the declared binary encoding,
   R connected 3-state fibers cost `3R` states unrestricted vs `4R` when each
   fiber is a Cartesian box (premium `R`). Exact separated-fiber census on
   `n=2..6` binary sites gives max `1,1,2,4,8` for both families. On `n=4`,
   R=2 needs 6 vs 8 states, so state budgets 6-7 support R=2 unrestricted but
   only R=1 lossless.
5. **Causal realization complexity.** Known single-site binary
   `n_min(R)=1+ceil(log2 R)` (tight by parity subsets). Unknown single-site
   overwrite exact small `n_min`: `{2:3, 3:5, 4:5, 8:6, 16:7}` using
   Hamming [7,4,3] and short codes with sphere-packing lower bounds. Minimum
   total alphabet sum `sum |Q_i|` for capacity `R=1..16` is exact and nonbinary
   at `R=9` (ternary `(3,3,3)`, sum 9, beats five binary sites sum 10).

## Nonclaims

All statements are finite exact statements about declared support relations,
damage maps and local repair vocabulary. Correlation premium value is relative
to the declared encoding class (binary sites, per-fiber box losslessness); with
q=3 alphabets a 3-state box exists. No novelty is claimed for Hamming codes,
lossless joins, total correlation or the Singleton form; no physical, quantum,
gravitational, evolutionary-selection, agency or biological claim is made.
