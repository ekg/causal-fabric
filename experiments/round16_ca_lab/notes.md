# Round-16 Stage-B lane B1 (ca-lab): cellular-automaton spacetime as an exact tensor-geometry laboratory

Owner: `round16-ca-lab` (Stage B, lane B1). Owned paths:
`experiments/round16_ca_lab/`, `tests/test_round16_ca_lab.py`.
Command: `python3 -m experiments.round16_ca_lab.run_all`.
Test command: `python3 -m pytest -q tests/test_round16_ca_lab.py`.

This lane uses radius-one cellular-automaton (CA) spacetime as an exact
laboratory for the tensor geometry of intrinsic computational complexity.  All
core computations are exact: integer bit arithmetic, `fractions.Fraction`,
binary linear algebra over GF(2), and modular ranks at fixed primes.  The only
floating-point quantities are none in this lane.  Bounded computations are
supporting evidence only; they do not prove asymptotic or unbounded statements.
Every theorem below states its field, hypotheses, quantifiers and finite caps.

Status labels: **proved** (exact algebraic proof and/or exhaustive exact finite
certificate), **independently reproduced** (re-derived from definitions or
source statements), **numerically supported** (not used here), **conjectural**,
**refuted**.  The results are **static tensor-geometry statements**, never CA
runtime bounds, physical energy, or a new matrix-multiplication algorithm.
Source status of the Stage-A Euclidean/BFG inputs is preserved as conditional
where it is preprint-based.

---

## 0. Conventions, provenance and layout

Primary conventions from `context.md` / `ROUND16_BRIEF.md`:

* ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring cell `i` is bit `i`;
  ring neighbours are `i-1, i+1 mod N`; open blocks are declared explicitly.
* Ring graph tensor:
  `T_R = sum_x |x_0,y_0>_A |x_1,y_1>_B ... |x_{N-1},y_{N-1}>_C` (unnormalized,
  amplitude 1 over Q; normalized by `2^{-N/2}` only for entropies).
  Leg order is `(x0,...,x_{N-1}, y0,...,y_{N-1})`.
* For scaled tests `t = 2^k`, `N = 3t`, evolve `t` steps; parties A/B/C are
  contiguous blocks of `t` cells paired input-output at the same coordinates.
* GF(2) support codes and Q/C amplitudes are kept distinct.  A binary matroid
  connectivity number is not a Q rank; a rational flattening exactly of a linear
  code is `2^{connectivity}`, not the connectivity itself.
* Allowed-operation separation: static tensor prices/frames are not physical or
  nearest-neighbour causal costs.  Output translations/reflections are treated
  as zero-cost frame relabelings only in the static frame ablation.

Read-only provenance (SHA-256 recorded in `data/results.json`
`provenance_sha256`): `ROUND16_BRIEF.md`, `LANE_BOARD_ROUND16.md`, `context.md`,
`sources/round16_findings.md`, `sources/round16_claims.tsv`,
`sources/round16_sources.md`, the three Stage-A `data/results.json` and
`notes.md` files (`round16_tensor_foundations`, `round16_euclidean_chart`,
`round16_arithmetic_geom`), `experiments/geometry/notes.md`,
`experiments/ring_atlas/notes.md`.  No sibling-lane code is imported.

---

## 1. Exact tensor constructions from CA spacetime

All four constructions below are implemented in `core.py` and checked against
direct evolution in `data/results.json` under `tensor_constructions`.

### 1.1 Ring graph tensor with party grouping

For a ring of `N` cells, depth `T`, rule `R`:

```
legs    = (x0,...,x_{N-1}, y0,...,y_{N-1})       (2N binary legs, local dim 2^N)
entries = { (x, y) : y = F_R^T(x) }, amplitude 1
```

`x_i` is bit `i`; `y_i` is bit `N+i`.  For `N = 3t` the party grouping is

* `A = {(x_i,y_i) : 0 <= i < t}`,
* `B = {(x_i,y_i) : t <= i < 2t}`,
* `C = {(x_i,y_i) : 2t <= i < 3t}`.

Each party has local dimension `4^t = 2^{2t}`.  Output frames replace the
output part of party `p` by cells
`{(offset + sign*(p*t + j)) mod N : 0 <= j < t}` with `sign=+1` (translation)
or `-1` (reflection); `offset=0, sign=+1` is the fixed laboratory frame.
The input blocks are fixed.

Exact consistency check: for rules 90, 102, 110, 30 on `N=3,4`, `T=1`, the
entries are exactly `2^N` graph points.  The input|output flattening has rank
exactly the image size `|F_R^T({0,1}^N)|` (rows are distinct unit vectors
indexed by outputs; e.g. rule 90 at N=3 has image size 4, rule 110 at N=4 has
image size 10), which is checked in `tensor_constructions`.

### 1.2 Open spacetime boundary tensor

For an open chain of `M` cells and depth `T`, with external neighbour traces
`L_0..L_{T-1}` (left) and `R_0..R_{T-1}` (right):

```
state^{(0)} = x^(0) in {0,1}^M
(state^{(s+1)})_i = f_R( left, state^{(s)}_i, right )
  left  = L_s                if i = 0       else state^{(s)}_{i-1}
  right = R_s                if i = M-1     else state^{(s)}_{i+1}
z = state^{(T)}
```

Tensor legs (declared order):

```
(x0,...,x_{M-1}, L0,...,L_{T-1}, R0,...,R_{T-1}, z0,...,z_{M-1})
d = M + 2T boundary input legs, M final output legs, total 2M + 2T binary legs
```

entries `{(b,z) : z = evolve_open(x0,L,R)}`, amplitude 1.  The boundary
inputs are fully free and `z` is determined; there are exactly `2^{M+2T}`
nonzero terms.  Checked for rules 90, 110, 22 and `(M,T)=(2,1),(2,2)`.

For a linear rule, the boundary-to-final map is a GF(2)-linear matrix `P_open`
with `M` rows and `d = M+2T` columns (columns ordered `x0,L,R`).  This is the
open analogue of the ring transfer matrix.

### 1.3 Causal-cone tensor

The future light cone of the origin cell on the infinite line at depth `T` has
base `x_{-T},...,x_T` (2T+1 bits) and readout `y` at the origin after `T` steps
(the region outside the cone is irrelevant and set to 0).  Legs:
`x_{-T},...,x_T,y` (2T+2 binary legs).  Checked for rules 90,110,22,30 and
`T=1,2`.

### 1.4 MPO / transfer operator

* **GF(2) linear transfer**: for a linear rule, `M_R` is the `N x N` GF(2)
  matrix with `(M_R)_{ij} = 1` iff output cell `i` depends on input cell `j`;
  `P = M_R^T` is the depth-`T` transfer matrix.  Direct evolution and matrix
  powering agree on all checked cases; for `t=2^k` the Frobenius shift
  polynomials also agree (`tensor_constructions`).
* **One-step local MPO tensor over Q/C**: declared bond dimension 4, bond legs
  carry pairs of adjacent cell bits; the local tensor is
  `W[y_i,x_i,bL,bR] = delta(y_i, f(bL,x_i,bR))`.  Contracting the ring for
  N=3 rules 90/102/110 reproduces the graph tensor exactly.
* **T-step minimal contiguous MPO bond dimensions**: for a fixed open-chain
  ordering, the exact minimal contiguous MPO bond dimensions equal flattening
  ranks (baseline in `mpo_baseline`; not a new invariant).

### 1.5 Fields, gauge, normalization

* GF(2) object: the graph support code `C = {(x,Px)} subset F_2^{2N}` (dimension
  N for ring linear maps), its binary matroid connectivity, and support
  flattening matrices interpreted over GF(2).
* Q/C object: the same 0/1 graph tensor with rational amplitudes 1; flattening
  rank over Q (exact `Fraction` Gaussian elimination); normalized eigenvalues
  divide by `2^N` when entropies are reported.
* Gauge: fixed basis ordering; static prices are invariant under local
  invertible maps; output frames are explicit relabelings, not local maps on a
  fixed party partition.
* Entropy conversion: `log_2 rank` of a flattening is the party Schmidt rank in
  bits.

---

## 2. Theorem B1-02/B1-03: exact additive-CA flattening theorem

**Theorem B1-02 (linear/affine CA flattening ranks).**
*Field:* GF(2) linear algebra for the rule, Q and GF(2) for the 0/1 flattening
matrix.  *Hypotheses:* radius-one ECA rule `R` linear over GF(2); ring size `N`;
depth `T`; `P = M_R^T` the `N x N` GF(2) transfer matrix; graph tensor
`T = sum_x |x,Px>` with amplitude 1.  Let `U = {x_i : i in I} union
{y_j : j in J}` and `V` be the complementary legs.  Then

```
rank_Q(M_{U|V}) = rank_GF(2)(M_{U|V}) = 2^{lambda(I,J)},
lambda(I,J) = rank_GF(2) P[J, I^c] + rank_GF(2) P[J^c, I].
```

Moreover the nonzero row patterns of `M_{U|V}` are indicator vectors of
disjoint cosets of `K = {c in C : c_U = 0}`, so all nonzero normalized squared
singular values equal `1/2^{lambda}` (multiplicity `2^{lambda}`).

*Proof.*  Let `C = graph(P)` of dimension N.  Flattening rows are indexed by
projections `u in proj_U C`; the row of `u` is the indicator vector of the
fiber `{v : (u,v) in C}`, which is an affine coset of `K = C cap (0_U x F^V)`.
Distinct cosets of `K` are disjoint, so their indicator vectors are linearly
independent over every field, including Q and GF(2).  The number of distinct
cosets is `|proj_U C| / |C cap (F^U x 0)| = 2^{dim proj_U C + dim proj_V C - N}`.
Now `dim proj_U C = |I| + rank_F2 P[J,I^c]` because projecting `(x,Px)` to
`(x_I, (Px)_J)` has kernel `{x : x_I = 0, (Px)_J = 0}`, whose dimension is
`|I^c| - rank_F2 P[J,I^c]`.  Similarly `dim proj_V C = |I^c| + rank_F2
P[J^c,I]`.  Adding and subtracting N gives the formula.  Distinct coset rows
have disjoint supports and equal weight `|K|`, so the Gram matrix on distinct
rows is `|K| I`.  The full Gram `M M^T` has `2^{lambda}` nonzero eigenvalues
of value `2^{N - lambda}` (trace `sum entries^2 = 2^N`); after normalization
by `2^N` each nonzero squared singular value is `2^{-lambda}`.  ∎

*Affine extension.*  An affine non-linear rule has `f'(l,c,h) = f(l,c,h) + 1`
for the eight affine-nonlinear ECAs; its graph is the linear graph translated
by a constant output vector.  A fixed output translation permutes output rows
and columns of every flattening matrix independently, hence preserves rank
over Q and GF(2).  Checked exhaustively: 328 cuts at N=3,T=1, 0 mismatches.

*Exact certificate.*  `theorem_linear_cut_formula`: all 8 linear rules, N in
{3,4}, T in {1,2}, all cuts with `|U| <= N`: **3248 cuts, 0 Q-rank mismatches,
0 GF(2)-rank mismatches**; flat-spectrum checks on all N=3,T=1 cuts: **328
checks, 0 mismatches**.

*Important non-conflation.*  The ranks in `lambda` are ranks of the binary
matrix `P` **over GF(2)**; `P` viewed as a 0/1 integer matrix may have a
different Q-rank.  The flattening rank is `2^{lambda_GF2}`, independent of the
choice of Q/GF(2) *for the flattening matrix*, because coset indicators are
disjoint over both fields.

---

## 3. Theorem B1-04: locality / causal-cone rank bound

**Theorem B1-04 (locality bound).**
*Field:* GF(2) transfer matrix ranks.  *Hypotheses:* radius-one ECA on a ring of
N cells, depth T; `P` the depth-T GF(2) transfer matrix; for a set `J` of output
indices let `N_T(J)` be the set of input cells at cyclic distance `<= T` from
some `j in J`.  For any cut `I` (input legs in U), `J` (output legs in U):

```
lambda(I,J) <= min(|J|, |I^c cap N_T(J)|)
             + min(|I|, |J^c cap N_T(I)|).
```

*Proof.*  A radius-one update propagates at speed at most one cell per step, so
`P[i,j] = 0` whenever cyclic distance `dist(i,j) > T`.  Hence the submatrix
`P[J,I^c]` has nonzero columns only in `I^c cap N_T(J)` and at most `|J|`
rows, so its GF(2) rank is at most the minimum of those two dimensions.  The
same applies to `P[J^c,I]` and Theorem B1-02 sums the two ranks.  ∎

*Corollary (depth lower bound from tensor geometry).*  If a tensor has an
individual-leg flattening of rank `2^lambda` across `I|J` and every radius-one
depth-`T` CA realization would require `lambda` above the right-hand side, then
no radius-one realization of depth `<= T` exists: the tensor-geometry invariant
lower-bounds the light-cone depth.  This is a static obstruction, not a runtime
claim.

*Exact finite certificate.*  `theorem_locality_bound`: 1008 actual transfer
support-containment checks, 0 failures; 211440 cut-bound evaluations, **0
violations**, 70966 saturations, 140474 strict (the bound is not tight in
general).

---

## 4. Theorem B1-06: calibration family at `t = 2^k`

**Theorem B1-06 (calibration family normal form).**
*Field:* GF(2) linear algebra and the cited BFG tripartite stabilizer
classification over C.  *Hypotheses:* `t = 2^k`, `N = 3t`, depth `T = t`, ring
periodic, fixed laboratory frame (offset 0, reflection +1).  For the eight
linear ECA rules:

| rule class | rules | `s_A=s_B=s_C` | `(e_AB,e_BC,e_CA,g)` | tensor product structure |
|---|---|---:|---|---|
| trivial | 0, 204 | 0 | (0,0,0,0) | local product |
| pure GHZ | 90, 150 | 2t | (0,0,0,2t) | `t` copies of 3-cell normal form |
| pure EPR triangle | 102, 170, 60, 240 | 2t | (t,t,t,0) | `t` copies of 3-cell normal form |

*Proof.*  Let `S` be the `N x N` cyclic shift `(Sx)_i = x_{i+1}`.  In
`F_2[x]/(x^N - 1)`, Frobenius gives for `t = 2^k`:
`(S^{-1}+S)^t = S^{-t}+S^t`, `(I+S)^t = I+S^t`, `(I+S^{-1}+S)^t =
I+S^{-t}+S^t`, and `(S)^t = S^t`, `(S^{-1})^t = S^{-t}`.  Thus the depth-`t`
transfer matrices are the shift polynomials of
`expected_shift_polynomial_rows` (checked exactly for t=1,2,4,8).  On the ring
`N = 3t`, `S^t` preserves each residue class `r mod t` and acts inside the
triple `{r, r+t, r+2t}` as the cyclic 3-shift.  Hence `P` is block diagonal by
residue classes mod `t`, and the restriction to each class is exactly the
one-step transfer matrix of the same rule on a 3-cell ring.  Because each party
block A/B/C contains exactly one cell of each residue class, the graph tensor
is (up to a within-party leg permutation) the tensor product over `r=0..t-1`
of the 3-cell graph tensor `T^{(r)}_R`.  BFG counts add under tensor products
(local ancillas do not affect them), so the signature is `t` times the
signature of the 3-cell state:
* rules 90 and 150 on N=3 give pure GHZ with `(0,0,0,2)`;
* rules 102,170,60,240 on N=3 give pure EPR triangle `(1,1,1,0)`;
* rules 0 and 204 are local product.
The exact GF(2) linear algebra certificates for the 3-cell signatures and for
t=1,2,4,8 are in `calibration_family` (32 rule-depth rows, all match).
∎

*Exact certificate.*  `calibration_family`: all 32 rows match expected family;
`all_shift_polynomial_matches=true`, `all_residue_block_diagonal=true`,
`all_class_match_3cell=true`.

*Gap / conditional input.*  The step "BFG signature adds under tensor products
and classifies tripartite stabilizer states up to local Clifford" is a cited
classical theorem (Bravyi-Fattal-Gottesman); our code verifies the exact binary
linear-algebra counts and identities independently.  We do not re-prove the BFG
classification.

---

## 5. Theorem B1-07/B1-08/B1-10: Euclidean price, spectral collapse and frames

### 5.1 Euclidean price is a function of party ranks only (B1-07)

For a tripartite stabilizer normal form with counts `e_AB,e_BC,e_CA,g` and
party Schmidt ranks `s_A=e_AB+e_CA+g` (cyclic), with rational distances
`d_AB,d_BC,d_CA`,

```
H_E = e_AB d_AB + e_BC d_BC + e_CA d_CA + g (d_AB+d_BC+d_CA)/2
    = d_AB(s_A+s_B-s_C)/2 + d_BC(s_B+s_C-s_A)/2 + d_CA(s_C+s_A-s_B)/2.
```

The equality is an exact rational linear-form identity (checked in
`calibration_family` on four rational distance triples and all t=1,2,4,8).
Consequence: `H_E` is blind to `g` at fixed `s`; Rule 90 (`g=2t`) and Rule 102
(`e=t,g=0`) have equal Euclidean price `6t` on unit-arm tripod leaves
(`d_ij = 2`) for every tested `t`, and equal price for every rational distance
triple.  This is the preserved calibration negative control; the tripod contact
price `2 sum e + (8/3) g` would differ by `2t/3`, but that value is
**conditional** on the unverified contact/tripod construction (Stage-A audit).

### 5.2 Spectral/no-go collapse (B1-08/B1-09)

**Theorem B1-08 (BFG collapse on additive CA).**
*Field:* Q/C tensor amplitudes; local invertible maps over C.  *Hypotheses:*
tripartite graph tensor of a linear/affine ECA rule at `N=3t`, amplitude 1; its
normalized state is a tripartite pure stabilizer state on parties of dimension
`2^{2t}` each (power of two).  Then every local-Clifford-invariant quantity,
in particular every Strassen/CVZ spectral point `F` (and hence every price
`H=log F`, every quantum functional, all cut ranks/entropies, and the Euclidean
price), is constant on local-Clifford orbits and therefore factors through the
four integers `(e_AB,e_BC,e_CA,g)`.  In particular spectral tools can see
additive CA spacetime only through this 4-integer BFG signature; they cannot
reconstruct depth/width geometry beyond it.

*Proof.*  Local Clifford transformations are local invertible linear maps; if
`S = (tensor_p U_p) T` with `U_p` invertible then `S <= T` and `T <= S`
(using `U_p^{-1}`), and restriction monotonicity of a spectral point gives
`F(S) = F(T)`.  Local ancilla qubits change `F` by multiplicative `F(|0>)=1`.
The BFG normal-form theorem says two tripartite stabilizer states are
local-Clifford equivalent iff they have the same counts `(e,g)` (up to local
ancillas); hence `F` is a function of `(e,g)`.  ∎

*Conditionality:* the BFG classification is cited classical source; our lane
verifies the counts, identities, and party-subset entropies exactly.

*Party-cut blindness.*  For Rule 90 and Rule 102 at every tested `t=1,2,4`:
`s=(2t,2t,2t)` in both, `g` differs (`2t` vs `0`); all six party-subset cut
genus values are identical and equal the normal-form value (`2t` for every
singleton and pair at t=1 etc.).  Therefore party-cut ranks, party entropies
and Euclidean price cannot see the GHZ-vs-EPR distinction.  A **finer
individual-leg cut** does: at `N=3,T=1`, `U={x0,x1,y0}` has `lambda=3`
(flattening rank 8) for Rule 90 versus `lambda=2` (rank 4) for Rule 102.  This
is an exact cut-function witness that the full binary matroid is richer than
the party-bundled cut profile.

### 5.3 Frame-equivalence theorem (B1-10)

**Theorem B1-10 (output-permutation frame orbits).**
*Hypotheses:* ring `N=3t`, party input blocks fixed; output frame
`F in D_N` a translation or reflection of output sites, yielding party output
blocks `F(block p)`.  If two transfer matrices are related by an output
permutation `Q in D_N`, `P' = Q P`, then for every frame `F in D_N` there is a
frame `F' = F Q^{-1} in D_N` with `F' P' = F P`; the multiset over all frames
of labelled party signatures is therefore equal.  Consequently:

* the multiset over all frames of party-cut rank tuples `(s_A,s_B,s_C)`,
  BFG signatures `(e,g)`, and (for party-symmetric distance geometry, e.g. all
  leaf distances equal) Euclidean prices is identical for `P` and `P'`;
* frame-optimized values (min/max over frames) cannot separate such rules.

*Proof.*  Frames act on the output legs; composing two output permutations is
an output permutation in `D_N`.  The map `F -> F Q^{-1}` is a bijection of
`D_N`, and for each frame the party grouping is `F(Q(block p)) = (F Q)(block
p)`.  Hence the family of induced party partitions is the same multiset.  ∎

*Application at `t=2^k`.*  With `S` the cyclic shift: `P_90 = S^t P_102 =
S^{2t} P_60`, `P_170 = S^t = S^t P_204`, `P_240 = S^{-t} = (S^t)^{-1}`.
Therefore the calibration classes `{90,102,60}` and `{170,240,204}` each form
one output-translation orbit.  Exact frame scan (`frames`: all offsets
`0..N-1`, reflection 0/1, rules 90,102,150,170,60,240,204,0 at t=1,2): the
multisets of BFG signatures are **identical** within each orbit class (all 8
orbit checks pass; e.g. rule 90 and rule 102 have identical frame multisets,
including frames realizing `(0,0,0,2t)` and `(t,t,t,0)`).

*Interpretation and caveat.*  Under the "output translations are zero cost"
static ablation, the lab-frame difference between Rule 90 and Rule 102
vanishes at the level of full frame orbits: each rule can be moved to a frame
with the other's signature.  If output translation is charged as a concrete
nearest-neighbour wiring/causal relocation, this equivalence is no longer free;
this lane does not price that wiring (open next step, cf. `context.md` first
open target).

---

## 6. Theorem B1-05: open spacetime boundary tensors

**Theorem B1-05.**  For a linear radius-one rule on an open width-M chain at
depth T, let `P_open` be the `M x (M+2T)` GF(2) matrix mapping boundary variables
`(x0,L0..L_{T-1},R0..R_{T-1})` to the final row `z`.  For any bipartition of
the tensor legs into `U = (I boundary legs, J final-output legs)` and `V`:

```
rank_Q = rank_GF(2) = 2^{lambda(I,J)},
lambda(I,J) = rank_F2 P_open[J, I^c] + rank_F2 P_open[J^c, I].
```

*Proof.*  Same coset argument as Theorem B1-02 with code
`C = {(b, P_open b) : b in F_2^{M+2T}}` of dimension `M+2T`: rows are cosets
of `K = C cap (0_U x F^V)`, distinct cosets are disjoint, and the projection
dimensions are `|I|+rank P_open[J,I^c]`, `|I^c|+rank P_open[J^c,I]`.  ∎

Boundary-trace causal reach sets for output cell `i` (proved by propagation
speed one): `x0_j` can influence `i` iff `|i-j| <= T`; `L_s` iff
`i <= T-1-s`; `R_s` iff `M-1-i <= T-1-s`.  All actual transfer supports are
contained in these sets (`open_spacetime_boundary_tensors`: 0 reach failures).

Exact certificate: `open_spacetime_boundary_tensors` checks all cuts for
`M=2,T=1` and `M=2,T=2` over all 8 linear rules: formula mismatches 0 over Q
and GF(2).  The formula proof is general; the finite checks are supporting
evidence.

---

## 7. Theorem B1-11/B1-12/B1-13: support vs rational field separation

**Theorem B1-11 (rank inequality and strict witnesses).**
For any integer matrix `M` and any prime `p`, `rank_GF(2)(M) <= rank_Q(M)` and
`rank_Fp(M) <= rank_Q(M)` (a nonzero rank-`r` minor mod `p` or mod 2 is a
nonzero integer `r`-minor over Q).  Hence `rank_Fp(M) > rank_GF(2)(M)`
rigorously certifies `rank_Q(M) > rank_GF(2)(M)`; no ordering between
`rank_GF(2)` and `rank_Fp` is asserted.  In particular, for any 0/1
graph-tensor flattening:

* **Affine CA:** equality holds for every cut (Theorem B1-02).
* **Nonlinear CA:** strict separation is realizable.  Exact witnesses:
  1. **Causal cone, Rule 110, T=2** (`5` base inputs + output, cut
     `{x_{-2},x_{-1},x_0}` vs rest): `8 x 8` flattening matrix,
     `rank_GF(2)=4`, `rank_mod(1000003)=rank_mod(1000033)=5`, exact
     `rank_Q=5`.
  2. **Ring, Rule 22, N=4, T=2**, cut `U={x0,x2,y0,y1}`: `9 x 9` flattening
     matrix, `rank_GF(2)=8`, `rank_mod=9`, exact `rank_Q=9`; exact integer
     determinant is `-2` (even nonzero).
  Exact B1-11 for Rule 22 also certifies the mechanism: a nonzero even minor
makes rank drop modulo 2 while surviving over Q.

*Interpretation.*  For nonlinear spacetime, GF(2) support/matroid ranks
strictly underestimate rational/complex flattening ranks.  Therefore binary
support information alone is insufficient; amplitude-level rank carries strictly
more tensor geometry.  Caveat: `rank_GF(2)` of a flattening is
presentation/basis-dependent for general local Q maps; the separation is a
property of the declared 0/1 graph-tensor presentation, not a local-orbit
invariant.

**Scoped finite screens (exact modular ranks, B1-12).**  Enumerating all 256
ECA rules and all bipartition masks `|U| <= N/2` (balanced cuts counted twice;
unique unordered cut counts are 7936 and 32512, equivalently 31 and 127 per rule):

| screen | cuts | strict witnesses detected | rules with separation |
|---|---:|---:|---|
| ring N=3, T=2 | 10496 | 0 | none |
| ring N=4, T=1 | 41472 | 0 | none |
| causal cone T=2 (5 base + 1 out) | 10496 | 110 | 28 rules |
| ring N=4, T=2 explicit witness | — | 1 witness | Rule 22 (9x9, det -2) |

Negative rows are **modular screen** statements at primes 1000003 and 1000033,
not proofs of equality over Q at larger sizes or other primes.  The absence of
detected separation at depth 1 (all 256 rules on N=4 rings) and at N=3 depth 2
suggests the strict field gap requires depth 2 and enough spatiotemporal size;
this is recorded as **conjectural** (B1-13): every non-affine radius-one ECA
rule admits a finite tensor/cut with strict `rank_Q > rank_GF(2)`, with
smallest witnesses so far at depth 2.  Not proved; failed/negative cones/rings
are preserved.

---

## 8. MPO baseline and non-replacement of exact baselines

For fixed open-chain ordering `x0,y0,x1,y1,...`, exact minimal contiguous MPO
bond dimensions are the prefix flattening ranks (baseline required by
`context.md`).  `mpo_baseline` records them for N=3,T=1 rules 90,102,110,22:
e.g. rule 90 prefix ranks `[2,4,8,4,2]`, rule 102 `[2,4,4,4,2]`.  These are
baselines; no new invariant here beats them for the same task.  One-step MPO
bond dimension is declared 4 and its contraction reproduces the graph tensor.

---

## 9. Limitations, proof gaps and scope

1. **Static only.**  No runtime, physical energy, nearest-neighbour wiring cost,
   or protocol claim is made.  Output translations are treated as free only in
   the static frame ablation; charging them requires a separate geometric
   nearest-neighbour wiring/moving-frame model.
2. **BFG classification is cited, not re-proved.**  Our contribution is exact
   GF(2) verification of counts/identities and the reduction argument; the
   stabilizer local-Clifford classification is classical imported theorem.
3. **Euclidean price and tripod contact inherit Stage-A source status.**  The
   Euclidean price formula for shared labels and the tripod contact `8/3` are
   preprint/conditional inputs (Stage-A source audit); all algebra here is exact
   conditional on them.  No generic complexity claim is made for `omega`.
4. **Finite caps.**  Screens cover only declared small N,T and primes; absence
   of a detected modular gap does not prove rational-rank equality or an
   asymptotic statement.  The additive-CA rank formula theorem is proved for
   all N,T, but its computer checks are finite.
5. **Field/basis dependence.**  The GF(2) support rank is not a local-orbit
   invariant for arbitrary nonlinear tensors; only `rank_Q` is local-map
   monotone.  The strict gap is a presentation-level obstruction, not a new
   spectral point.
6. **No new operational bridge.**  As in prior rounds, no advantage over exact
   causal-state / MPO / truth-table baselines is established.  The result is a
   structural obstruction (additive collapse) plus a finite-but-general exact
   rank theorem for additive CA, plus field-separation witnesses.

---

## 10. Prioritized open questions / next step

1. **Charged moving-frame / nearest-neighbour wiring model.**  Give output
   translations a concrete lattice wiring cost; recompute the Rule 90/102 frame
   orbit tradeoff and compare lab frame vs best moving frame vs worst frame
   under a declared causal cost.  Our Theorem B1-10 identifies the zero-cost
   collapse; a charged model is the decisive next step for the "first open
   target".
2. **Characterize field-rank separation for nonlinear CA.**  Prove or refute
   B1-13 (every non-affine rule eventually has strict `rank_Q > rank_GF(2)`);
   find a structural algebraic characterization (algebraic degree/ANF of
   local rule, depth threshold) and whether depth 1 can ever separate on larger
   rings.
3. **Tightness of the locality bound.**  Determine for which rules/cuts the
   causal-cone bound (B1-04) is tight and whether a CA-specific algebraic
   formula (e.g., rank of banded Toeplitz/shift polynomials over `GF(2)[x]`)
   refines it to equality; connect depth/aspect ratio to exact rank growth.
4. **Generalize beyond tripartite / stabilizer.**  Extend exact cut formulas to
   nonlinear spacetime, mixed boundary/party groupings, and higher-dimensional
   CA lattices; test whether field separation can distinguish nonlinear rules
   with identical party-cut profiles (analogue of 90/102).
5. **Inverse problem from spacetime boundary tensors.**  Given boundary tensor
   data (support + amplitudes + cut function), what effective geometry (depth,
   width, rule class, boundary placement) is reconstructible up to gauge?  Our
   B1-02/B1-05 formulas and the BFG collapse suggest a precise identifiability
   no-go for additive CA and an open reconstruction question for nonlinear CA.

---

## 11. Claim ledger summary (see `claims.tsv`, 17 rows)

**Proved exact results.**
- B1-01 constructions/consistency; B1-02 additive cut-rank formula (`2^{lambda}`);
  B1-03 flat spectrum; B1-04 locality inequality; B1-05 open boundary formula
  and reach sets; B1-06 calibration family `t=2^k`; B1-07 Euclidean price
  function of s only; B1-08 BFG spectral collapse; B1-09 party-subset entropy
  coincidence and mixed-cut witness; B1-10 output-permutation frame orbits;
  B1-11 field-rank inequality and strict witnesses; B1-12 scoped modular
  screens; B1-14 MPO baseline; B1-15 scope/static separation; B1-16 preserved
  negative/obstruction results; B1-17 provenance hashes.

**Conjectural.**
- B1-13 universal field separation for non-affine ECA rules (with depth-2
  witnesses and finite negative screens).

**Conditional inputs preserved.**
- BFG normal-form classification (classical cited source);
- Euclidean price/shared-label framework and tripod contact `8/3` (Stage-A
  preprint/conditional status; parameterized by `omega` where relevant).

---

## 12. Reproduction

From repository root:

```bash
python3 -m experiments.round16_ca_lab.run_all
python3 -m pytest -q tests/test_round16_ca_lab.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic canonical JSON `data/results.json`; the
manifest records its SHA-256 and the source hashes of this lane.  Current
summary: linear cut formula 3248 cuts 0 mismatches; locality 211440 cuts 0
violations; calibration family t=1,2,4,8 all 32 rows match; frames all 8 orbit
checks equal; open spacetime all checks pass; field separation witnesses strict
and screens recorded.
