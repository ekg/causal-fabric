# Reference lane (lane 1): exact interpreter, sparse tensor engine, calibration fixtures

Status labels used below: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every value emitted by
`fixture.json` and every assertion in `tests/test_reference.py` is an exact
integer/rational/boolean certificate unless explicitly labeled otherwise.

## Files

- `experiments/reference/tensors.py` — named-leg sparse tensor over GF(2) bit
  supports with exact int/Fraction amplitudes and complex support; local
  matrix action, unnormalized Hadamard, contraction, factor-network
  contraction, sparse flattening, exact rational Gram matrix and Gaussian
  elimination rank, GF(2) bitmask rank.
- `experiments/reference/ca.py` — radius-one rule convention, named Rule
  90/102/170 definitions, generic `evolve`, sparse graph tensors, GF(2) linear
  rule matrices/powers, exact output distributions/entropies, scaled
  `N=3t` checks and party-block definitions.
- `experiments/reference/calibration.py` — party-local maps, explicit
  Rule 90 normal-form stages and scalar, triangle equality-pair tensor, local
  CNOT equivalence Rule 102/170, copy tensors, party-cut Gram/Schmidt
  analysis, temporal/fanout/spatial-block gluing, exact tensor-rank
  certificates and Strassen 7-term decomposition.
- `experiments/reference/fixture.py` and `fixture.json` — machine-readable
  conventions and exact expected values (generated deterministically by
  `python3 -m experiments.reference.fixture`).
- `experiments/reference/claims.tsv` — lane-local claim ledger.
- `tests/test_reference.py` — 55 exact acceptance tests.

## Independence from `seed.py`

The implementation was written from the definitions in `BRIEF.md` and
`context.md` before running any comparison with `seed.py`.  It uses a
different architecture: named-leg sparse tensors, explicit local matrix
actions, sparse flattening/Gram elimination over `Fraction`, and GF(2)
bitmask matrix algebra.  No code is copied from or imported out of `seed.py`.
Only the final test `test_seed_py_still_passes_unchanged` runs `seed.py` as an
untouched subprocess cross-check.

## Conventions fixed by this lane

1. **Rule encoding**: `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, with
   `l=x_{i-1}`, `c=x_i`, `h=x_{i+1}` on a periodic ring.  Rule 90 is
   `l XOR h`, Rule 102 is `c XOR h`, Rule 170 is `h`.  Set-bit index sets
   are 90 -> {1,3,4,6}, 102 -> {1,2,5,6}, 170 -> {1,3,5,7}.  The named
   definitions and the bit-extraction convention agree on all 8 triples.
2. **Graph tensor**: legs are `(x0,y0,x1,y1,...)`;
   `T_F = sum_{x in GF(2)^N} |x0,y0>_A ...` with amplitude 1 per input.
   For t=1, parties are `A=(x0,y0)`, `B=(x1,y1)`, `C=(x2,y2)`.  For
   `N=3t`, A holds cells `0..t-1`, B `t..2t-1`, C `2t..3t-1`, each cell
   contributing `(x_i,y_i)` in order.
3. **Local basis order**: a party basis `(first_leg, second_leg)` has index
   `2*first + second`.  For t=1, party index is `2*x_i + y_i`.
4. **Normalization**: the graph tensor has `2^N` terms of amplitude 1, so
   `||T_F||^2 = 2^N`.  Normalize amplitudes by `2^(-N/2)` (N = number of
   cells, not `2N` binary legs) only for entropies.  For `N=3`, the
   unnormalized cut Gram eigenvalue is `2`, so the normalized squared
   Schmidt coefficients are `2/8 = 1/4`.  Treating `N=6` would give a
   vector of squared norm `1/8`, so it is inconsistent with both probability
   normalization and the stated `1/4` spectra.
5. **Rule 90 local map**: party permutation `(x_i,y_i)->(x_i,z_i=x_i XOR y_i)`,
   then unnormalized `H=[[1,1],[1,-1]]` on every `x_i` leg (`b_i`), then
   diagonal gate `(-1)^(b0*z0)` on party A.  In basis `(b_i,z_i)`, the
   result is `4 * sum_{q in {0,1}^2} |q>_A|q>_B|q>_C`, i.e. `4` times
   two copies of `G=|000>+|111>` (equivalently `4*GHZ_4`).  Norm squared
   scales by `2^3 = 8`, matching three unnormalized Hadamards.
6. **Output shift**: `y90_i = y102_{i+t}`; equivalently
   `evolve(x,90,t) == rotate_left(evolve(x,102,t), t)` with
   `rotate_left(v,s) = v[s:]+v[:s]`.  With `S` defined by `(Sx)_i=x_{i+1}`,
   `M90 = S^t M102` and `S^(3t)=I`.

## Proof of the Rule 90 scalar and normal form (proved)

After the local CNOT, `z_i = y_i XOR x_i = (x_{i-1} XOR x_{i+1}) XOR x_i =
p` where `p = x0 XOR x1 XOR x2`, so the state is
`sum_x |x> |p,p,p>`.  Applying the unnormalized Hadamard to all three `x`
legs gives coefficient at `(b,p)` equal to
`sum_{x: parity(x)=p} (-1)^(x.b)`:
- `4` if `b=000`;
- `4*(-1)^p` if `b=111`;
- `0` otherwise.
The diagonal gate `(-1)^(b0*z0)` multiplies the `b=111` amplitudes by
`(-1)^p`, leaving all four combinations `(b,z) in {(000,000),(000,111),
(111,000),(111,111)}` with amplitude `+4`.  This is exactly
`4 * sum_{q in {0,1}^2} |q>_A|q>_B|q>_C` in basis `(b_i,z_i)`, matching
the seed's transformed dictionary `{(q,q,q): 4}`.

## Exact results (all independently reproduced; finite instances exhaustive)

- **t=1 party cuts** (all three rules 90, 102, 170 and all three cuts
  `A|BC`, `B|AC`, `C|AB`): flattening dimension 4, Gram matrix `2 I_4`,
  rank 4, four equal normalized squared Schmidt coefficients `1/4`, entropy
  exactly 2 bits.  The ungrouped 6-leg cuts are *not* claimed here.
- **Local equivalences**: Rule 102 and Rule 170 are mapped to one another by
  the party permutation `(x_i,y_i)->(x_i,y_i XOR x_i)` in both directions.
  Rule 170 equals a triangle of three equality pairs `E=|00>+|11>` after a
  local bit swap at party A.  Rule 90 maps to `4*GHZ_4`, whose exact tensor
  rank is 4 (flattening lower bound 4 plus explicit 4-term decomposition);
  the triangle tensor is the `2x2` matrix multiplication tensor `M_2` up to
  local relabeling, with Strassen's 7-term decomposition verified exactly.
  Exact rank 7's lower bound is the established Winograd (1971) result
  (cited, not re-proved in this lane); border rank 7 is likewise cited
  (Bini 1980); asymptotic rank is `2^omega` and is not evaluated
  numerically.  Conditional on the cited rank-7 lower bound and local rank
  invariance, Rule 90 is not party-locally equivalent to Rule 102/170.
- **Scaled `N=3t`, `t=1,2,4`**: for every rule 90/102/170 and every party
  cut, Gram matrix `2^t I_{4^t}`, rank `4^t = 2^(2t)`, flat normalized
  squared coefficients `2^(-2t) = 1/4^t`, entropy exactly `2t` bits.
  Because `N=3t` decomposes into the `t` residue classes mod `t`, the scaled
  tensor is `t` copies of the three-site example with parties regrouping the
  copies: Rule 90 has normal form `(4*GHZ_4)^{otimes t}` (`2t` GHZ bits) and
  Rule 102/170 has `triangle^{otimes t}` (`t` equality pairs per edge).
  Output maps: 90 and 102 have `4^t` distinct outputs each of multiplicity
  `2^t`, image equal to the block-wise even-parity subspace, output entropy
  exactly `2t` bits; 170 is a bijection with `8^t` outputs, multiplicity 1,
  output entropy exactly `3t` bits.  The shift relation and the GF(2)
  Frobenius matrix identities `M90^t = S^(-t)+S^t`, `M102^t = I+S^t`,
  `M170^t = S^t`, `M90^t = S^t M102^t`, and `S^(3t)=I` hold exactly on all
  inputs and matrices checked.
- **Copy tensors / fanout**: `COPY_k = |0...0>+|1...1>` has flattening rank
  2 across every nontrivial cut and normalized squared spectrum `1/2,1/2`;
  `COPY_3 = E_ab * E_bc` with shared `b`; the ring tensor network built from
  copy fanout tensors plus local rule tensors equals direct simulation for
  rules 90, 102, 170 and nonlinear rule 30 at N=3,4.
- **Gluing**: temporal composition of two one-step tensors (summing the
  middle state) equals direct two-step evolution for rules 90, 102, 170, 30
  at N=3,4.  Spatial gluing of two contiguous ring blocks with explicit
  boundary input ports equals direct simulation for N=6 (split 2 and 3) and
  N=5 (split 2).
- **Amplitudes and exactness**: all reported fixture outcomes are exact
  integers/Fractions.  Complex amplitude support is tested on Gaussian-integer
  states where arithmetic and conjugation are exact; no floating SVD or
  tolerance-based estimate is used.  `entropy_bits_from_counts` returns an
  exact `int` only for uniform power-of-two support and otherwise returns a
  floating-point estimate (explicitly tested as an estimate).

## Reproduction

```bash
python3 -m experiments.reference.fixture
python3 -m pytest -q tests/test_reference.py
python3 seed.py
```

Quick lane check: `python3 -m pytest -q tests/test_reference.py` (55 tests).
Full fixture regeneration is deterministic and takes ~2.5 s.

## Open risks / limits

- Exact tensor-rank-7 lower bound and border-rank-7 statements are cited
  established results, not formalized in this lane; lane 4 owns the source
  audit.  The Strassen 7-term upper bound is verified exactly here.
- Only party cuts are certified; cuts of the six ungrouped legs are outside
  this lane's fixtures and are not claimed.
- Scaled exhaustive checks cover `t=1,2,4`; general `t=2^k` formulas are
  supported by the Frobenius matrix identities, but larger `t` is not
  exhaustively enumerated here.
- Spatial block gluing and temporal gluing are checked up to the finite
  sizes listed above; no general composition theorem is asserted in this
  lane.
