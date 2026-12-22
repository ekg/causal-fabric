# Lane 5 — Nonlinear dynamics and finite ring atlas (Round 1)

## Scope and conventions

Worktree branch: `pi-subagents/round1-l5-ring-atlas-444a9e6-8397-s0-t0`.

Radius-one synchronous Boolean rules on a finite ring of `N` sites:

```
f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
y_i = f_r(x_{i-1}, x_i, x_{i+1})
```

Global bit coordinates for tensors are `x_i -> bit i`, `y_i -> bit N+i`.
The graph tensor is the unnormalized equal superposition over the graph
`T_F = sum_x |x, F(x)>`; entropies use normalization `2^(-N/2)` (squared
singular values of a flattening sum to 1 after dividing Gram eigenvalues by
`2^N`).  Three parties are contiguous input blocks paired with contiguous
output blocks; `make_blocks(n, sizes, offset, reflection)` defines the frame.
`offset=0, reflection=0` is the fixed laboratory frame; nonzero offsets or
reflection are zero-cost output-port relabelings used in the ablation.

Allowed-operation caveat: the static calibration comparison allows arbitrary
invertible local maps on parties.  Results below are static tensor facts, not
CA runtime bounds, physical energy, or a new matrix-multiplication algorithm.
No vague complexity scalar is used to rank rules.

## Reproduction

Quick checks (from repository root):

```bash
python3 seed.py
python3 -m pytest -q tests/test_ring_atlas.py
```

Regenerate all committed data and manifest (deterministic seed `20241222`,
measured ~50 s with 16 worker processes on the 256-core host):

```bash
python3 -m experiments.ring_atlas --mode all --workers 16
```

Mode subsets: `--mode detailed`, `--mode enum256`, `--mode linear`.
Deterministic outputs: parallel workers are sorted by `(N,t,blocks,offset,
reflection,rule)` (or `(N,t,rule)` for enumeration), factor splitting uses a
fixed seed, and all file hashes are in `data/manifest.json`.

## Deliverables and data manifest

All paths under `experiments/ring_atlas/`:

- `gf2.py` — packed GF(2) rank/nullspace, polynomial multiplication/division,
  square-free + distinct-degree + Cantor–Zassenhaus factorization, cyclic ring
  arithmetic in `GF(2)[z]/(z^N+1)`.
- `rules.py` — rule truth tables, affine classifier (8 linear, 8 affine
  non-linear, 240 nonlinear), vectorized sparse `2^N` tables, packed affine
  operator powering, shift-polynomial records.
- `classical.py` — exact image/preimage multiplicity counts, entropy profiles
  from exact multiplicities, exact integer GF(2)-matroid ranks for linear maps.
- `tensors.py` — party/MPO flattening Grams, exact Bareiss rank, modular
  ranks/full-rank modulus witnesses, numerical tolerance-swept spectra,
  linear code projection formula, stabilizer `g/e`, finer-port masks, certified
  tensor-rank intervals.
- `atlas.py`, `matching.py`, `__main__.py` — case grids, staged matching,
  output-frame checks, deterministic data generation.
- `data/detailed_cases.jsonl.gz` — 792 rows (8 screened rules × 99 curated
  specs; N=3,6,7,8,9,10,12; t=1..N and selected pre-wraparound/aspect-ratio/
  unequal-block/offset/reflection cases).
- `data/enumeration_256.jsonl.gz` — 4608 rows = all 256 rules × N∈{3,6,9} ×
  t=1..N, equal contiguous blocks, fixed frame.
- `data/linear_scaling.jsonl.gz` — 392 rows (8 linear rules × selected specs,
  N up to 48) from packed GF(2) algebra, never `2^N` enumeration for N>12.
- `data/matched_pairs.json` — staged control matching counts, context reports,
  named pair analyses (`90/102`, `3/17`, `11/13`).
- `data/manifest.json` — parameters, seed, evidence-label definitions, coverage
  limits, row counts, byte sizes and SHA-256 hashes of all data files.

Current manifest summary (hashes in `data/manifest.json`; regenerate rebuilds
ids if data changes):
- detailed: 792 rows, 322,774 bytes, max sparse terms 4096 (N=12), max active
  Gram bytes 77,277,312 (dense active Gram only; dense `4^N` never allocated).
- enumeration: 4608 rows, 2,280,375 bytes, sparse terms ≤512 (N=9), max active
  Gram bytes 524,288.
- linear: 392 rows, 89,912 bytes, `max_active_gram_bytes=0`.
- matched pairs: 190,260 bytes.

## Evidence labels (never promoted silently)

- `exact_rational_bareiss_integer_gram` — fraction-free integer elimination of
  the active Gram matrix, rank over Q = rank over C. Capped at active Gram
  dimension ≤ 64 in atlas runs (`max_exact_active=64`; larger dense rational
  elimination is too slow and was explicitly avoided).
- `exact_rational_full_rank_modulus_witness_prime_2147483647` — rank mod
  `2^31-1` equals active dimension; since rational rank ≤ active dimension,
  this certifies exact rank.
- `modular_lower_bound_prime_2147483647` — rank mod prime; a certified lower
  bound on rational rank and on tensor rank, **not** an exact rational rank.
- `numerical_eigvalsh_tol_sweep` — eigenvalues of integer Gram divided by
  `2^N`, tolerance sweeps `1e-6, 1e-8, 1e-10`, rank-stability recorded; not a
  certificate by itself.
- `exact_linear_code_projection_formula` — for affine/linear rules,
  `log2 flattening rank = dim proj_U C + dim proj_V C - N` for
  `C = {(x, F x)}`; exact GF(2) projection ranks, verified against exact Gram
  ranks/spectra on small cases in tests.
- `exact_gf2_matroid_rank` — linear entropy profiles equal GF(2) row ranks of
  observations from `[I; F]`; verified against table entropies on small cases.
- `numerical_from_exact_multiplicities` — nonlinear entropies evaluated
  (natural log of 2) from exact integer multiplicity counts; counts are exact.
- `exact_gf2_stabilizer_linear_algebra` — `g/e` from exact binary stabilizer
  subspace dimensions; only defined for affine rules (support affine subspace).

Enumeration evidence totals: all 13,824 party-cut ranks are exact (12,960
Bareiss, 864 linear formula); MPO cuts have 25,692 exact (23,856 Bareiss, 108
full-rank witnesses, 1,728 linear formula) and 1,956 modular lower-bound cuts.
Detailed atlas: 1,782 linear party cuts and 4,032 linear MPO cuts exact;
nonlinear party cuts 502 Bareiss + 57 full-rank witnesses + 35 modular;
nonlinear MPO cuts 1,090 Bareiss + 60 full-rank witnesses + 194 modular.
This asymmetry is a stated coverage limit, not a hidden exactness claim.

## Stabilizer `g/e` conventions and validation

For affine `F`, `C` is the N-dimensional graph subspace in `F_2^{2N}`.
The stabilizer generator space `L` has dimension `2N` with basis
`{X^c : c in C} union {Z^d : d in C^perp}`.  `L_hat_P` is the kernel of
restriction to party P's input/output qubits (both X and Z components zero).
Then `g = dim L - dim(L_hat_A + L_hat_B + L_hat_C)` and
`e_AB = (s_A + s_B - s_C - g)/2`, where `s_P = log2 Schmidt rank` is the
exact linear projection rank.  Code asserts nonnegative integer `e`, valid
parity, and the normal-form identities `s_A = e_AB+e_CA+g` (cyclic).
Validation anchors: N=3 Rule 90/150 give `(g,e)=(2,0,0,0)`; Rule 102/170 give
`(0,1,1,1)`; Rule 204/0 give `(0,0,0,0)`.  For nonlinear rules `g/e` is
reported as not defined/justified because the support is not affine.
The normal-form upper bound `2^(g+e_AB+e_BC+e_CA)` is used only as an upper
construction for affine rules (tripartite stabilizer normal form theorem), and
is labeled `stabilizer_normal_form_product_decomposition`.

## Certified cost intervals

`cost_interval` is an interval on tensor rank over C, not a physical price:
- lower bound = maximum over recorded party and MPO flattening ranks (every
  exact or modular flattening rank is a certified lower bound);
- upper bound = minimum of the canonical `2^N` product-term sum and, for
  affine rules, the normal-form construction `2^(g+sum e)`.

At N=3,t=1: Rule 204/0 lower=upper=1; Rule 90/150 lower=upper=4 (normal-form
construction saturates flattening lower bound); Rule 102/170 interval [4,8]
(canonical and normal-form upper both 8).  The context cites the established
2×2 matrix-multiplication rank 7 for Rule 170/102; we did not construct an
explicit rank-7 decomposition certificate here, so the committed interval stays
[4,8] and the rank-7 statement is external/contextual, not locally certified.

## Main findings

1. **Calibration pair at fixed frame (N=3, t=1).** Rules 90 and 102 have
   identical party-cut profiles: ranks (4,4,4), flat normalized squared spectra
   `[1/4,1/4,1/4,1/4]` on all three cuts, and identical classical output
   statistics: image size 4, multiplicity histogram `{2:4}`, output entropy
   2 bits, identical output/party subset entropies and interval profiles.
   They differ in exact stabilizer counts: Rule 90 `(g,e_AB,e_BC,e_CA)=
   (2,0,0,0)` vs Rule 102 `(0,1,1,1)`, and in finer 6-leg cuts; e.g. cut
   `{x0,x1,y0}` (mask `0xb`) has rank 8 for Rule 90 and 4 for Rule 102.
   This is the smallest concrete matched-pair candidate under the declared
   staged order; first additional separating statistic is `g/e` (exact for
   both, with finer-port cut rank as a second separator).

2. **The 90/102 distinction collapses under zero-cost output frame.** Exact
   tables satisfy `F_90(x) = P_out F_102(x)` for all x with output rotation
   `shift=1, orientation=+1`; the full 31-cut 6-leg profile matches after the
   dihedral transform, and matching output offset/reflection frames have equal
   party/classical/stabilizer profiles.  Rule 90 with output offset 2 has
   `g=0,e=(1,1,1)`, while Rule 102 with offset 1 has `g=2`.  Thus a fixed-frame
   party-cut + `g/e` difference is not an operational distinction without
   charging output-frame changes (lane 10).  This refutes the naive claim that
   matched party-cut/classical profiles imply operational inequivalence.

3. **Other matched candidates.** Stage totals over all 256 rules at N=3,6,9
   (t=1..N): 87,540 matching pairs at party ranks, 20,116 at party spectra,
   9,952 at classical profiles.  Many are reflection/complement/shift
   symmetries.  Example `3/17` at N=3,t=1 matches party spectra/classical
   profiles (rank 3 nonflat all cuts), differs at a finer cut (`mask 0xa`
   ranks 4 vs 3), yet is output-dihedral equivalent (`shift=2, orientation=+1`)
   and collapses under frame.  A candidate that survives our output-dihedral
   frame test at N=3,t=3 is `11/13` (nonlinear): party ranks (4,4,4), identical
   nonflat spectra `[0.4522542486,0.25,0.1727457514,0.125]`, identical
   classical profiles, but finer cut `mask 0xa` (`{x1,y0}`) ranks 3 vs 4 and no
   output dihedral map relation or output-dihedral-aligned finer profile
   match (6 frames tested).  Caveat: we did **not** test arbitrary invertible
   party-local maps; a finer cut splitting x/y legs is not invariant under
   party-local basis mixing, so `11/13` is a candidate for the charged/local
   quotient analysis, not a proved operational separation.  Full 256-rule
   finer-port enumeration at N=6,9 was not exhausted.

4. **Screening 30/110 vs calibration rules.** At N=3,t=1 Rule 30 is in the
   flat-rank-4 party-spectrum class with 90/102/150/170, but classical output
   statistics separate it immediately: image size 5, multiplicity histogram
   `{1:3,2:1,3:1}`, output entropy ≈2.155639 bits (vs image 4, entropy 2 for
   90/102).  Rule 110 has distinct nonflat party spectra with squared values
   ≈`[0.45225425,0.25,0.17274575,0.125]` on all cuts; its classical image size
   is also 5 with the same entropy 2.155639 but the spectrum separates it at
   stage 2.  Neither statement uses universality claims or trajectory scores.

5. **Linear scaling via packed algebra.** For 8 linear rules up to N=48:
   Rule 90 and Rule 102 at `N=3t`, `t=2^k` (verified t=1,2,4,8,16 and
   N=3t=6,12,24,48) have all three party-cut `log2 rank = 2t`; Rule 90 has
   `g=2t, e=0` and exact rank interval `[2^(2t), 2^(2t)]` (via normal-form
   upper); Rule 102 has `g=0, e_AB=e_BC=e_CA=t`, interval
   `[2^(2t), 2^(3t)]`.  For `z^N+1` with `N=3*2^k`, factorization degrees are
   `[(1, 2^k), (2, 2^k)]`; `popcount(t)=1` for power-of-two t.  Contiguous MPO
   bond dimensions (exact from the linear code projection formula) rise linearly
   in log2 to a plateau of `2t` across the middle cuts (e.g. N=12 gives log2
   dims `[2,4,6,8,8,8,8,8,6,4,2]`).  Rule 90 and 102 have identical MPO
   profiles, illustrating that MPO bond dimensions are a baseline that does
   not separate this pair.  Example nonpower/pre-wraparound and t=2^k±1 data
   are in `linear_scaling.jsonl.gz` with binary popcount and full shift-poly
   factor records.

## Negative results and coverage limits

- Full 256 enumeration is only N=3,6,9, t=1..N, equal blocks, fixed frame.
  Nonlinear N=7,8,10,12 appear only in curated screened atlas; no nonlinear
  N>12 data.  Linear scaling covers N≤48 for the 8 linear rules (and affine
  shift polynomial records for screened affine rules).  No claim of exponents
  is made from small sizes.
- Exact rational ranks were computed only to active Gram dimension 64; larger
  cuts use modular lower bounds or full-rank modulus witnesses, and numerical
  spectra need tolerance sweeps.  We explicitly did not promote modular/numeric
  values to exact certificates.
- Memory: no dense `4^N` allocation.  Sparse enumeration is `2^N` rows
  (`512` at N=9, `4096` at N=12); flattening Grams are compressed to observed
  active local rows.  Largest detailed active Gram was ~77 MB (N=12 case), well
  within the host; per-case estimates are in row `memory` fields and manifest.
  At N=12 some MPO cuts exceed active cap and carry modular lower-bound labels.
- Finer 6-leg full bipartition enumeration is complete only for N=3 (31 cuts);
  N=6/9 matching uses representative stage-4 separations and structured cuts
  on named pairs.  Arbitrary invertible local maps (the static free operation)
  are not quotiented by the finer-port cut rank statistic; a difference there
  can be port-bundling/basis-mixing rather than an invariant.
- The 90/102 pair's exact rank 7 for Rule 102 is not locally certified by an
  explicit decomposition; interval is [4,8] locally.  No operational task or
  CA runtime bound is claimed from this atlas.

## Open questions / next steps

1. Add a charged nearest-neighbor wiring/causal model (lane 10) to price output
   translations/reflections and test whether the 90/102 `g/e` gap survives in
   fixed vs best vs worst frame.
2. Test local invertible (party-local) equivalence for nonlinear candidate
   `11/13` and the surviving stage-3 groups; compute matroid/rank invariants of
   `[I;F]` and restriction/contraction invariants that are invariant under
   arbitrary invertible local operations rather than finer coordinate cuts.
3. Push the nonlinear matched-pair search to N=6,9 finer ports and N=12
   selected cases with a faster exact rank or modular-witness pipeline; record
   smallest pair surviving local-invertible and frame filters.
4. For affine calibration pair, construct an explicit rank-7 Strassen
   decomposition certificate to certify the upper bound matching the established
   2×2 matrix-multiplication rank, distinguishing exact rank, border rank and
   asymptotic rank.
