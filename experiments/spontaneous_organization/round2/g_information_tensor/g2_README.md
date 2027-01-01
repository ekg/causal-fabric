# Round-2 Program G2 — representation/coarse-graining invariants for persistence

Read `DIRECTION.md` first. Governing Round-2 orientation:
`notes/spontaneous_organization/round2/orientation.md`; operator directive:
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`; Round-3
orientation: `notes/spontaneous_organization/round3/orientation.md`. Main note:
`notes/spontaneous_organization/round2/G2_representation_invariant_quantities.md`.

All calculations are finite and exact (`int`, `fractions.Fraction`, exact
`log2`-prime dictionaries). No floating point, randomness, wall clock, supplied
global clock, metric or topology is used as a primitive. All physical, quantum
and gravitational lifts are unclaimed.

## Files (all new; G1/G3 files untouched)

- `g2_core.py` — exact finite core: difference supports and their minimal
  clutter, decodable up-set `D(C)`, decodable size profile, adversarial erasure
  tolerance `tau`, exact i.i.d. erasure survival `s(p)` and expected extinction
  rounds, class-level damage capacity `kappa_k`, `L1`, exact uniform total
  correlation, exact cut-rank multiset; representation operations
  (`permute_sites`, `relabel_symbols`, `quotient_relation`,
  `condition_slice`, `marginalize`, `duplicate_coord`, `union_relation`,
  `cluster_relation`); observation frames `(C, Obs)` with `D_Obs`, `tau_obs`,
  `survival_obs`, `obs_component_count`, observation coarsening and block
  summaries.
- `g2_run_all.py` — deterministic generation of `data/g2_results.json`.
- `verify_g2_results.py` — independent compact recomputation from raw sets
  (does not import `g2_core`/`g2_run_all`); exits 0 on PASS.
- `test_g2_exact.py` — pytest assertions (13 tests).
- `data/g2_results.json` — exact certificates.
- `data/g2_sources.json` — external literature ledger with URLs and fetched
  section/page/lemma labels.
- `g2_README.md` — this file.
- `notes/spontaneous_organization/round2/G2_representation_invariant_quantities.md`
  — research note: definitions, theorems, exact censuses, counterexamples,
  literature boundary, scope limits.

## Commands

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/g2_core.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/g2_run_all.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/verify_g2_results.py
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/test_g2_exact.py -q
```

## Headline results

1. **Bijective invariance.** Coordinate permutation + per-site symbol
   bijections preserve the difference-support clutter up to permutation, hence
   `D`, `tau`, `s(p)`, `kappa_k`, `L1`, TC and the cut-rank multiset. Census:
   8160 cases on all 255 nonempty `2x2x2` relations and 756 cases on all 63
   `3x2` relations, 0 obstructions.
2. **Observation coarsening** (`o'_j = h_j o o_j` on a fixed state set):
   `D' subseteq D`, `tau' <= tau`, `s'(p) <= s(p)` for all p. Census 24,570
   cases, 0 violations; strict change in 19,092 cases.
3. **Relation quotient** (coordinatewise surjection `C -> q(C)`): `kappa_k` and
   `L1` are non-increasing (0 violations), but `D`, `s`, `tau` are not monotone
   in either direction (24,570 cases: survival up 2022 / down 2964; tau up 360
   / down 276; D incomparable 192), and TC changes in 21,408 cases. Exact
   dichotomy witness: one quotient raises `s(1/2)` from `1/8` to `1/4` while
   lowering `kappa_1` from `2` to `1`.
4. **Conditioning** (coordinate slice): `D` grows, `s` and `tau` are
   non-decreasing (0 violations in 1440 slices), while `kappa_1` goes up 36 and
   down 396 times. Capacity-raising witness `kappa_1: 1 -> 2`, `L1: 3 -> 2`,
   `s(1/2): 1/8 -> 3/4`.
5. **Duplication** identity `s_dup(p) = p*s(p) + s^{(i)}(p)` exact (0
   violations, 2x2 and 2x2x2); `s`, `tau`, `kappa_k` are all non-decreasing
   (proved; 0 counterexamples in 765 cases) — the only operation that weakly
   helps both erasure and class-capacity persistence.
6. **Marginalization**: `kappa_k` non-increasing (0 violations); every decodable
   set of the marginal lifts to a decodable set of the source after adjoining
   the deleted coordinates (0 violations); `s(1/2)` up 9524 / down 904 and
   `tau` up 168 / down 330 in 12,285 deletions.
7. **Local clustering** (blocks replaced by declared summaries): every
   cluster-decoding set lifts to a site-decoding set on the union of its blocks
   (0 violations in 4080 cases); cluster summarization can lose decodability
   (4008 cases) and changes survival in both directions (32 up, 3504 down at
   p=1/2).
8. **Entropy counterexample.** James–Ellison–Crutchfield dyadic and triadic
   supports over a 4-letter alphabet: identical all-subset entropy profile
   (singles 2, pairs 3, joint 3 bits), identical minimal difference supports
   `{01},{02},{12}`, identical distance histogram (12 at 2, 16 at 3), identical
   `D`, `s(1/2)=1/2`, `kappa_1=8`, `L1=56`, TC 3 bits, cut ranks all 4 — but
   `kappa_2 = 1` versus `2`. On binary domains the full entropy profile
   determines (`d`, decodable profile, `kappa_1`, `kappa_2`): 0 collisions on
   all 247 relations of `2^3`, all 65,519 of `2^4` (4262 classes) and 41,416
   relations of size 2..4 on `2^5`.
9. **Matroid counterexamples.** (i) Minimal difference supports of
   `{(0000),(0001),(0110),(1011)}` are `{3},{02},{12}`, violating the matroid
   circuit-elimination axiom for `{02},{12}, e=2`; 72 minimal 4-state witnesses
   on `2^4`. (ii) `U_{2,3}` (even parity `[3,2,2]`) and `U_{1,3}` (repetition
   `[3,1,3]`) have the same ground-set size 3 and the same number of bases 3,
   but `d=2` vs `3`, `s(1/2)=1/2` vs `7/8`; their Tutte polynomials are
   `x^2+x+y` and `x+y+y^2` (dual swap — correcting the Round-1 planning note).
   (iii) Same `(n,k)=(5,2)` binary linear codes with `d=3` vs `2` give
   `s(1/2)=3/4` vs `9/16`. (iv) For matroids the Tutte polynomial determines
   `T(x,1)`, hence the independent-set f-vector and therefore the
   matroid-erasure survival; finite censuses (22,243 simple binary matroids of
   rank <= 4, sizes 4..8: 24 Tutte classes; 5,596 rank-3 7-point partial STS:
   8 Tutte classes) find 0 same-Tutte survival differences.
10. **Tensor counterexample (GHZ vs W supports).** `{000,111}` and
    `{100,010,001}` have identical complete cut-rank multisets (all six ranks
    = 2), yet `d=3` vs `2`, `tau=2` vs `1`, `s(1/2)=7/8` vs `1/2`, `kappa_2=2`
    vs `1`; exact 1-site reduced spectra of the flat vectors are `diag(1/2,1/2)`
    vs `diag(2/3,1/3)`.

Nonclaims: see the main note. Tensor/MPS/entropy quantities are finite
linear-algebraic and relational representations, not physical spacetime,
dimension, curvature, quantum or gravitational claims; the matroid/entropy
examples are finite combinatorial counterexamples.
