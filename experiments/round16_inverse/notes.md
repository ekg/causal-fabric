# Round-16 Stage-B lane B3 — Inverse problem: boundary tensors to computational geometry

Owner: `round16-inverse` · round 16 · lane `round16_inverse`.
Command: `python3 -m experiments.round16_inverse.run_all`.
Test command: `python3 -m pytest -q tests/test_round16_inverse.py`.
Owned paths: `experiments/round16_inverse/`, `tests/test_round16_inverse.py`.

This lane formalizes the **inverse map** from boundary data of a computational
region to features of its effective computational geometry, proves exact
identifiability / non-identifiability theorems, gives constructive
reconstruction algorithms with exact correctness and query-cost proofs where
the data suffice, and records rigorous no-go results and open gaps where they do
not.  Finite enumerations, graph/CA scans and exact certificates are supporting
evidence for the general statements, never the central claim.

## 0. Conventions and evidence labels

- **Fields.** Boolean dynamics/support code over `GF(2)`; tensor amplitudes and
  flattening ranks over `Q` (rational Gaussian elimination).  The support code
  and the amplitude tensor are never conflated: the `GF(2)` generator rank is
  `k`, while the `Q` flattening rank of the support tensor is `2^{lambda}`.
- **Boundary tensor.** `T in tensor product over declared ports of V_i`, with a
  declared placement/partition `pi` of ports into parties and (for Boolean
  support data) a declared computational basis.  All ranks/spectra are labeled
  by the port bipartition; quotient by a gauge is always stated.
- **Gauges.**
  - `G_GL`: arbitrary invertible local linear maps on each party (the repo's
    static free operations / restriction equivalence both ways).
  - `G_U`: local unitaries (strict subset of `G_GL`; preserves Schmidt spectra
    and entropy profiles).
  - `G_H`: local Hadamard on arbitrary coordinate subsets (`G_H < G_U < G_GL`).
  - `G_perm`: relabeling of ports (changes labeled data unless it is a symmetry).
- **Boundary datasets.**
  - `D_full`: the full tensor up to declared gauge.
  - `D_mat`: the fully labeled binary matroid rank oracle of the support code,
    `r_M(A) = dim proj_A C` for `A subset E = [n]`.
  - `D_rank`: labeled bipartition flattening ranks (`party-level` or `leg-level`).
  - `D_spectrum`: labeled bipartition Schmidt spectra / entropy profiles
    (`G_U`-invariant only).
  - `D_price`: selected spectral points / prices (Euclidean mean width, tripod
    contact functional).
- **Geometry feature tuple `G_eff`.** Support/dependency matroid and its
  circuits; connectivity/cut function `lambda_T(U) = log2 flattening rank`;
  tripartite stabilizer normal-form counts `(g, e_ij)`; minimal realization
  costs (tensor rank / wire and hyperedge counts); weighted network topology
  under a graph-tensor promise; CA rule, lightcone and depth/locality radius.
- **Identifiability.** `G_eff` is identifiable from dataset `D` in gauge `G` iff
  every two realizations in the same `G`-class with equal `D` have equal `G_eff`.
- **Labels.** `proved` = exact proof in these notes and/or exact finite
  certificate; `observed/bounded` = exact finite enumeration supporting a
  conjectural general statement; `conjectural` = open; `refuted` = explicit
  exact counterexample.

All arithmetic in `data/results.json` is exact (`GF(2)` packed elimination,
`Fraction`, exact integer Gram/hyperdeterminant).  No floating point is used.

---

## 1. Theorem 1 (flat spectrum = matroid connectivity; exact identity)

**Theorem 1.** Let `C <= GF(2)^n` be a binary linear code of dimension `k`,
and let `T_C = sum_{x in C} |x>` be the unnormalized support tensor with all
amplitudes equal to 1 over `Q`.  Let `M = M(C)` be the binary matroid whose
column representation is a generator matrix of `C`, with rank function
`r_M(A) = dim proj_A C` and connectivity
`lambda_M(U) = r_M(U) + r_M(E\U) - r_M(E)`.  For every bipartition `U | E\U`:

1. `rank_Q(T_C flattened across U|V) = 2^{lambda_M(U)}`.
2. The normalized squared singular values of that flattening are **flat**:
   every one equals `2^{-lambda}` with multiplicity `2^{lambda}`.
3. The equality is over `Q`; the `GF(2)` rank of a generator matrix is `k` and
   is a different object.

**Proof.**  Write `a = r_M(U) = dim proj_U C`, `b = r_M(V) = dim proj_V C`,
`lambda = a + b - k`.  Every flattening row is indexed by `u in proj_U C` and
its support is the fibre `R_u = {v : (u,v) in C}`.  Fix one preimage; then
`R_u = v_0 + K_V` where `K_V = {v : (0,v) in C}` has dimension `k - a`.  Rows
for two values `u, u'` are identical iff `(u-u',0) in C`, i.e. iff `u-u'` lies
in `L_U = {u : (u,0) in C}` of dimension `k - b`.  Hence there are

  `2^a / 2^{k-b} = 2^{a+b-k} = 2^{lambda}`

distinct rows; they are cosets of `K_V` in `proj_V C`, hence pairwise disjoint
supports of size `2^{k-a}`.  Therefore the flattening matrix `M` has rank
`2^{lambda}` over `Q` (distinct rows are orthogonal and nonzero), each distinct
row appears with multiplicity `|L_U| = 2^{k-b}`, and `M M^T` restricted to the
distinct rows is `2^{k-a} I`.  Normalizing `T_C` by `2^{-k/2}` multiplies
squared singular values by `2^{-k}`, giving `2^{k-a} * 2^{k-b} * 2^{-k} =
2^{k-a-b} = 2^{-lambda}` with multiplicity `2^{lambda}`; the trace is
`2^{lambda} * 2^{-lambda} = 1`.  ∎

**Exact certificate implementation.** `support_code_cut_certificate` builds the
distinct-row decomposition, verifies pairwise disjointness, equal row norm,
multiplicity and exact rational rank, and emits
`flat_normalized_squared_singular_value = "2^-lambda"` with
`flat_multiplicity = 2^lambda`.  `data/results.json` stores 146 such exact
certificates for CA ring codes (Rules 90/102/170 at `N=3,t=1` and Rules 90/102
at `N=6,t=2`) plus arbitrary codes; all are flat.

**Consequence (data hierarchy on stabilizer / linear-Boolean boundaries).**
Every linear-code support tensor is a CWS stabilizer state, so its bipartition
Schmidt spectra are flat and determined by the ranks.  Therefore on this large
family `D_spectrum` adds no information beyond `D_rank` (entropy profile is a
function of the cut ranks).  Note this does *not* say entropy is a `G_GL`
invariant (Theorem 2).

---

## 2. Theorem 2 (gauge lemma: ranks/prices are GL-invariant, spectra are not)

**Theorem 2.** Let `F` be any spectral point (restriction-monotone,
multiplicative under grouped tensor products, additive under direct sums) and
let `A = tensor product of invertible local maps`.  Then
`F(A T) = F(T)`, and every bipartition flattening rank of `A T` equals that of
`T`.  In contrast, the Schmidt spectrum and entropy profile of `A T` can differ
from those of `T`; they are invariant only under local unitaries `G_U`.

**Proof.**  If `A` is locally invertible, `T = A^{-1}(A T)` as well, so
`F(A T) <= F(T)` and `F(T) <= F(A T)` by restriction monotonicity; equality
follows.  A flattening matrix transforms as `M' = X M Y` with `X,Y` invertible,
so `rank(M') = rank(M)`.  For spectra, take `T = |000> + |111>` (GHZ_3) and the
local filter `A = diag(1,2)` on party A.  All flattening ranks stay 2, but the
normalized reduced diagonal on A changes from `(1/2, 1/2)` to `(1/5, 4/5)`;
binary Shannon entropy is strictly concave and symmetric, so the entropy
changes.  ∎

**Exact checks in `gauge_invariance` section:** ranks before/after the filter
are equal; spectra `(1/2,1/2)` vs `(1/5,4/5)` differ; an identity unitary keeps
the spectrum unchanged.

**Consequence.** `D_rank` and `D_price` are `G_GL`-invariant objects; `D_spectrum`
and entropy profiles belong to `G_U`.  A reconstruction theorem that mixes
`D_rank`/`D_price` with `D_spectrum` without declaring a single gauge is
gauge-inconsistent.  In particular, `D_spectrum` cannot be used to reconstruct a
`G_GL`-geometry feature unless the gauge is restricted to `G_U`.

---

## 3. Theorem 3 (labeled matroid rank oracle reconstructs the Boolean relation)

**Theorem 3.** The fully labeled binary matroid rank oracle
`r_M(A) = dim proj_A C` on all `A subset [n]` uniquely determines the support
code `C` and hence the support tensor `T_C`.  There is a constructive algorithm
using at most `1 + n + floor(n^2/4)` rank-oracle queries and `O(n^3)` `GF(2)`
work.

**Algorithm.**
1. `k = r_M([n])` (one query).
2. Greedy column basis `B = [b_1,...,b_k]`: scan `i = 1..n`, add `i` to `B` if
   `r_M(B union {i}) = |B| + 1` (one query per coordinate).
3. Coordinate vectors: set `v_{b_j} = e_j`.  For each non-basis coordinate `i`
   and each `b_j in B`, let `S = (B \ {b_j}) union {i}`.  Then the `j`-th
   coordinate of `v_i` is 1 iff `r_M(S) = k` (because `i` is outside
   `span(B \ {b_j})` exactly when `v_i` has a nonzero `b_j` component).
4. The reconstructed code is the row space of the `k x n` matrix whose columns
   are the `v_i`; output its canonical `GF(2)` RREF basis.

**Correctness.** The matroid rank function determines the linear dependency
structure among columns; column coordinates in a chosen basis are recovered
uniquely by step 3; the resulting matrix has the same labelled column matroid
and row space `C`.  **Cost.** One query for `k`, `n` for the greedy basis, and
`(n-k)k` for coefficients; `(n-k)k <= floor(n^2/4)`.  ∎

**Exact verification (`boolean_matroid_reconstruction`).**
- Reconstructs **all** subspaces exactly for `n = 4, 5, 6`:
  `67/67`, `374/374`, `2825/2825` codes; observed max queries `9, 12, 16`,
  matching `1 + n + floor(n^2/4)`.
- `r_M` including `r_M(E)` is injective on codes: distinct labeled rank
  functions `67, 374, 2825` equal the number of codes.
- `D_rank` (labeled `lambda` function) is strictly coarser: only `18, 92, 693`
  distinct labeled `lambda` functions for `n = 4, 5, 6`.
- Largest `lambda`-group has size `2^n` (`16, 32, 64`) and consists exactly of
  the `lambda = 0` product codes (Theorem 4).

---

## 4. Theorem 4 (`lambda = 0` collapse and port-coarsening monotonicity)

**Theorem 4a.** For a binary linear code `C <= GF(2)^n`,
`lambda_C(U) = 0` for all nontrivial `U` iff `T_C` is a product (rank-1)
tensor iff `C = span{e_i : i in F}` for some `F subset [n]`.  There are exactly
`2^n` such codes, with code dimensions `k = |F| = 0..n`; all give the same
complex product tensor up to local Hadamards (local basis changes).

**Proof.**  `lambda_C(U)=0` means every flattening rank is 1.  If every
bipartition flattening rank of a tensor is 1, induction on the number of legs
writes `T = tensor product of local vectors`.  Since the support of `T_C` is
the linear subspace `C` and contains 0, each local vector is supported on `{0}`
or on `{0,1}` with equal nonzero amplitudes (linear support and equal
amplitudes).  Hence `C` is a coordinate subspace `span{e_i : i in F}`.
Conversely a coordinate subspace yields a product state.  ∎

**Theorem 4b (coarsening lemma).** If `pi'` refines `pi` (finer port
partition), every `pi`-cut is a union of `pi'`-blocks, so the labeled
`lambda`-function on `pi` is a deterministic function of the `lambda`-function
on `pi'`.  Therefore port bundling can only coarsen the invariant; finer port
labels can only refine it.

**Exact check:** `largest_group_is_lambda_zero_product_codes = true` for
`n = 4, 5, 6`, with group sizes `2^n`.

---

## 5. Theorem 5 (all-cut ranks do not determine tensor rank or local-GL orbit)

**Theorem 5.** All labeled bipartition flattening ranks (even leg-level) do not
determine the local-GL orbit, tensor rank, or minimal product-realization cost of
a multipartite boundary tensor.

**Exact witness:** `GHZ_3 = |000> + |111>` versus `W_3 = |100> + |010> + |001>`
(unnormalized, 3 qubits, `G_GL` gauge).

1. **All-cut ranks equal.** Both have flattening rank 2 across every
   bipartition of the 3 qubits (`all_cut_ranks_equal = true`).  For GHZ this is
   immediate; for W the `A|BC` flattening has rows `(0,1,1,0)` and `(1,0,0,0)`
   (basis `BC in {00,01,10,11}`), rank 2, and cyclic symmetry gives the other
   cuts.
2. **Not `G_GL`-equivalent.** The Cayley hyperdeterminant is a local-GL relative
   invariant of weight 2 per party (`Det(M_1 x M_2 x M_3 T) =
   (det M_1 det M_2 det M_3)^2 Det(T)`, verified on a shear and a det-2
   scaling).  `Det(GHZ_3) = 1`, `Det(W_3) = 0`; nonzero vs zero is invariant.
3. **Tensor rank differs.** `GHZ_3` has exact tensor rank 2
   (`|0>|00> + |1>|11>`).  `W_3` has tensor rank 3: rank `<= 3` is immediate;
   rank `<= 2` would force the row space of the one-leg flattening (a 2-dim
   subspace of the `BC` tensor space) to contain two linearly independent
   product vectors.  With row matrices
   `row0 = [[0,1],[1,0]]`, `row1 = [[1,0],[0,0]]`, the determinant polynomial is
   `det(alpha row0 + beta row1) = -alpha^2` (exact coefficient certificate in
   `results.json`), which vanishes only on the single line `alpha = 0`; only one
   product vector exists, so rank 2 is impossible.  (For GHZ the determinant
   polynomial is `alpha*beta`, two lines, consistent with rank 2.)
4. **Unitary-gauge spectra differ** (not a `G_GL` invariant): reduced diagonal on
   one party is `(1/2, 1/2)` for GHZ and `(2/3, 1/3)` for W.

**Consequences for the inverse problem.** Even full labeled leg-level cut ranks
cannot determine minimal product realization (tensor rank).  Entropy/spectra
separate this witness, but they are `G_U`-invariants (Theorem 2), so restricting
to them changes the gauge.  Reconstructing tensor rank from the full tensor is
NP-hard in general (Håstad 1990, cited prior); cut data are strictly weaker.

**Bounded structural observation (conjecture, not proved).** On the linear-code
/CWS subfamily, the labeled `lambda` function is much better behaved than on
all tensors: for `n = 4, 5` every nontrivial labeled `lambda`-group is a single
orbit under local Hadamards on coordinate subsets (`G_H`), and for `n = 6` our
exploratory enumeration found the same.  Committed bounded check in `run_all`:
`groups_with_multiple_local_H_orbits = 0` for `n = 4, 5`.  **Conjecture:** for
every binary linear code `C`, the labeled cut-rank function determines the CWS
state `T_C` up to local Hadamards and label automorphisms.  This would be a sharp
positive identifiability theorem on the stabilizer subfamily; it is open in
general and is not used to prove anything else here.

---

## 6. Theorem 6 (graph-tensor topology reconstruction under promise)

**Theorem 6.** Suppose the boundary tensor is promised to be a **wire graph
tensor**: a weighted simple graph `G` on parties `1..m` with nonnegative wire
weights `c_{uv}` (a wire of dimension `2^{c}` or `c` parallel qubit equality
wires) and no self-wires, parties grouping their incident half-edges.  Then the
labeled party cut-rank function determines the weighted graph uniquely:

  `lambda(U) = sum_{e in delta_G(U)} c_e`,
  `deg(u) = lambda({u})`,
  `c_{uv} = (deg(u) + deg(v) - lambda({u,v})) / 2`.

**Proof.**  Each wire crossing the cut contributes an equality matrix of rank
`2^{c_e}`; wires internal to one side contribute rank 1; flattening rank
multiplies under tensor products.  Hence `lambda(U) = sum_{e in delta(U)} c_e`.
For `U = {u}` the cut is the star at `u`, giving `deg(u)`.  For `U = {u,v}`,
the edge `uv` (if present) becomes internal and is counted twice in
`deg(u)+deg(v)` but zero times in the cut, while all other incident edges are
counted once in both, giving `lambda({u,v}) = deg(u)+deg(v)-2 c_{uv}`.  ∎

**Algorithm and cost.** Query `lambda` on the `m` singletons and `C(m,2)` pairs
(`m(m+1)/2` cut-rank queries), reconstruct `c_{uv}` exactly by the formula, and
optionally verify all `2^m - 2` cuts in `O(2^m m^2)`.  This also gives an exact
**promise recognition** test for whether a declared party `lambda`-function is
a weighted-graph cut function.

**Exact verification (`graph_reconstruction`).**
- All simple graphs on `m = 4` (64) and `m = 5` (1024): reconstructed weights
  and predicted `lambda` match for every party subset.
- All weighted multigraphs on `m = 4` with weights in `{0,1,2}` (729):
  exact reconstruction.

**Promise necessity (no-go).** Without the promise the same labeled party cut
function can be realized by a non-graph tensor with different geometry/cost.
Concretely, at `N = 3, t = 1`:
- Rule 90 has party `lambda = (2,2,2)` (ranks `(4,4,4)`) and flat party spectra;
- Rule 102/170 has the **same** party `lambda = (2,2,2)` and flat spectra;
- `lambda = 2` on all three party cuts is also exactly the cut function of the
  unit-weight triangle wire graph;
- yet Rule 90 has BFG counts `g = 2, e = (0,0,0)` and tensor rank 4 (it is
  `Delta_4(2)`, four product terms, lower bound from flattening rank 4), while
  Rule 102 is the `M_2` triangle normal form with `g = 0, e = (1,1,1)` and exact
  tensor rank 7 (Strassen upper / Winograd lower, cited external; not re-proved
  here).
So the graph-tensor promise is not checkable from the party cut-rank function;
the same party-level data are compatible with a wire graph and a non-graph
shared-label network with different minimal realization cost.  Full leg-level
data separate them (Section 7).

---

## 7. CA spacetime as an exact inverse-problem laboratory

### 7.1 Linear ring CA at `t = 1` and `t = 2`

Conventions: ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring cell `i`
bit `i`, neighbours `i-1, i+1 mod N`.  For additive rules the boundary support
code is `C_{N,t,R} = {(x, F_R^t(x)) : x in GF(2)^N}` in interleaved coordinates
`(x_0,y_0,x_1,y_1,...)`; parties group the two coordinates of each cell (or of
each block of cells for scaled tests).  Because every linear-code support
tensor is a CWS stabilizer state, BFG counts apply (Theorem 1 and the `G_H`
orbit picture).

Exact results at `N = 3, t = 1` (three parties of two coordinates each):

| rule | party `lambda` | party ranks | flat party spectra | BFG `g` | BFG `e` | leg-level `lambda` multiset (30 unordered bipartitions) |
|---|---|---|---:|---:|---|---|
| 90  | (2,2,2) | (4,4,4) | yes | 2 | (0,0,0) | 6 rank 2, 19 rank 4, 6 rank 8 |
| 102 | (2,2,2) | (4,4,4) | yes | 0 | (1,1,1) | 6 rank 2, 19 rank 4, 6 rank 8 |
| 170 | (2,2,2) | (4,4,4) | yes | 0 | (1,1,1) | 3 rank 1, 12 rank 2, 12 rank 4, 4 rank 8 |

So **all three rules have identical party-level cut ranks, identical flat party
spectra and identical local entropies (2 bits per party)**, but different BFG
normal forms and different minimal realizations:
- Rule 90: `g = 2`, `e = (0,0,0)` (two GHZ triples, `Delta_4(2)`).
- Rule 102 and Rule 170: `g = 0`, `e = (1,1,1)` (EPR triangle; locally
  equivalent via the coordinate permutation `(x_i,y_i) -> (x_i, y_i XOR x_i)`).
- Rule 170 additionally has trivial cuts (`lambda = 0`, rank 1) at the leg
  level; its leg multiset differs from Rule 90/102.

Thus the party-level ambiguity is not an engineered example: it is exactly the
Rule 90 / Rule 102 calibration pair realized by CA dynamics.  This is
**No-go 1** (party-level cut ranks do not determine `g/e`).  Full leg-level
labeled cuts **do** separate Rule 90 from Rule 102: they differ on 12 labeled
ordered cuts = 6 unordered bipartitions, with smallest witness
`{x0, y0, x1}`: flattening rank 8 (Rule 90) vs 4 (Rule 102).  This reproduces
the prior Round-1 lane-9 result (`sources.md` corrections: 6 labeled 3-vs-3
cuts, smallest `{x0,y0,x1}` rank 8 vs 4).

Scaled check `N = 6, t = 2` (three parties of 2 cells = 4 coordinates each):
party ranks are `(16,16,16)` for both rules; Rule 90 has `g = 4, e = (0,0,0)`
and Rule 102 has `g = 0, e = (2,2,2)`.  This is the `t`-copy scaling `g = 2t`
vs `e_ij = t` of the brief, verified exactly at `t = 2`.

### 7.2 Open spacetime boundary relation and rule identifiability

Define the open spacetime boundary relation for a radius-1 ECA rule with `w`
internal cells, `h` synchronous steps, exogenous left/right neighbour bits per
step, and boundary outputs = final row plus both endpoint traces at times
`0..h-1`.  The boundary tensor is the indicator of this relation.

**Theorem 7a (fixed-architecture rule identifiability at `h = 1`).** For `h = 1`
and any width `w >= 1`, the open boundary relation determines the ECA rule
uniquely.  **Algorithm:** for each of the 8 neighborhood triples `(l,c,r)`, set
cell 0's input to `c`, its right neighbour (cell 1 if `w >= 2`, else exogenous
right bit) to `r`, and its left exogenous bit to `l`; read the final state of
cell 0, which equals `f_R(l,c,r)`.  Cost: 8 table lookups.  ∎

**Exact checks:** decoder reconstructs all 256 ECA rules for `w = 1, 2, 3` at
`h = 1`.  For `h = 2, 3` the boundary relation still distinguishes all 256 rules
in our bounded scan (`w = 1, 2, 3`), but this is labelled **bounded evidence
only**; a general theorem beyond `h = 1` is not claimed.

### 7.3 No-go 3: boundary relation does not determine spacetime depth/locality

On the ring `N = 3`, Rule 170 is the shift `y_i = x_{i+1}`; its third iterate is
the identity.  Rule 204 is the identity rule.  Therefore
- `(Rule 170, depth 3, radius 1)` and `(Rule 204, depth 1, radius 0)` have
  **identical** boundary support codes, identical leg-level and party-level
  `lambda` functions (`codes_identical = true`,
  `all_leg_cut_ranks_identical = true`), and hence identical tensors up to the
  declared ports;
- but different interior geometry (depth 3 / locality radius 1 vs depth 1 /
  radius 0).

So boundary tensors do not determine actual interior depth or locality radius;
only the minimal depth over a declared architecture is well-defined (and even
that needs an architecture promise).  This is a clean exact **No-go 3**.

### 7.4 Boolean support vs complex gauge (`G_H` duality)

For linear-code support tensors, local Hadamard on every coordinate maps
`T_C` to a scalar multiple of `T_{C^perp}` (Fourier transform of a subspace
indicator).  Hence the Boolean support code/matroid is **not** a `G_GL`-invariant
of the complex boundary tensor: `C` and `C^perp` are locally equivalent over `C`
(by local Hadamards), although their Boolean dependency graphs are different
(e.g. a single shared parity label vs an all-coordinate parity constraint).
This is **No-go 4**: reconstructing a Boolean dependency geometry requires
declaring the computational basis (gauge), and basis changes can exchange a
matroid with its dual.  The labeled matroid `D_mat` is complete only relative to
that declared basis.

---

## 8. Price reconstruction and the `g`-identifiability boundary

From Stage-A lane A3: for EPR/GHZ normal-form counts `(e_AB, e_BC, e_CA; g)` and
party local ranks `s_A = e_AB + e_CA + g` (cyclic), the Euclidean price is

  `H_E = sum_{i<j} e_ij d_ij + g (d_AB+d_BC+d_CA)/2
      = sum_{i<j} d_ij (s_i + s_j - s_k)/2`,

a function of the local ranks `s_i` and site distances alone.  It is blind to
the null direction `(e_ij + u, g - 2u)` (Stage-A blindness criterion).

The reported tripod/contact price `P = 2 sum e_ij + (8/3) g = sum s_i - g/3`
depends on `g`.  Exact checks on the `t`-copy calibration pair
(`Rule 90: (0,0,0; 2t)` vs `Rule 102: (t,t,t; 0)`):

| `t` | distances | Euclidean Rule 90 | Euclidean Rule 102 | tripod Rule 90 | tripod Rule 102 |
|---:|---|---:|---:|---:|---:|
| 1 | (1,1,1) | 3 | 3 | 16/3 | 6 |
| 1 | (2,3,4) | 9 | 9 | 16/3 | 6 |
| 2 | (1,1,1) | 6 | 6 | 32/3 | 12 |
| 2 | (2,3,4) | 18 | 18 | 32/3 | 12 |

(`all_euclid_equal = true`, `all_tripod_separate = true`.)

**Inverse-problem consequence.**  The Euclidean price is reconstructible from
`D_rank(party)` + site distances.  The tripod price requires `g`, which party
cut ranks do not determine; it is determined by the full labeled binary/Pauli
matroid (Theorem 3 / BFG formula) or, on the stabilizer family, bounded-verified
to be determined by full labeled leg cut ranks for `n <= 5`.  On stabilizer
triples the tripod price is not an independent predictor: it is the linear
combination `sum s_i - g/3` of already-present counts.

---

## 9. Identification summary

| geometry feature | `D_rank` (party) | `D_rank` (legs) | `D_mat` | `D_full` (`G_GL`) | `D_price` |
|---|---|---|---|---|---|
| local Schmidt ranks `s_i` | determined | determined | determined | determined | Euclidean price determined from `s_i`,`d_ij` |
| stabilizer `g` (3 parties) | **NOT** (Rule 90 vs 102) | determined for CWS `n<=5` (bounded; open general) | determined | determined | tripod price needs `g` |
| EPR counts `e_ij` | **NOT** | determined for CWS `n<=5` (bounded) | determined | determined | tripod price needs `g` |
| support code / Boolean matroid | no | only connectivity (coarser) | **exact** (`O(n^2)` queries) | basis-dependent (`C` ↔ `C^perp`) | not a price invariant |
| tensor rank / minimal realization | **NOT** (GHZ_3 vs W_3) | **NOT** (GHZ_3 vs W_3) | n/a (non-stabilizer) | determined by definition (NP-hard) | lower bounds only |
| weighted graph topology under wire promise | **exact** (`O(m^2)` queries) | determined | determined | determined | graph tensor price = sum wire lengths |
| CA rule (fixed architecture) | no | no (cuts); full open relation at `h=1` yes | linear rules: code | full relation determines rule at `h=1` | n/a |
| spacetime depth / locality radius | no | no | no | **NOT** (Rule 170^3 = Rule 204^1) | n/a |

---

## 10. Gaps, open questions, prioritized next steps

**Proved positive results (this lane):**
1. Theorem 1: flat spectrum = matroid connectivity identity for linear-code
   boundary tensors; `D_spectrum` is determined by `D_rank` on stabilizer/CWS
   boundaries.
2. Theorem 2: gauge lemma (spectral points/ranks `G_GL`-invariant; spectra
   `G_U`-only).
3. Theorem 3: labeled matroid rank oracle reconstructs the Boolean support
   code in `1+n+floor(n^2/4)` queries (exact, verified `n<=6`).
4. Theorem 4: `lambda=0` iff product tensor iff coordinate subspace, exactly
   `2^n` codes; port coarsening monotonicity.
5. Theorem 5: all-cut rank sufficiency fails (GHZ_3 vs W_3: tensor rank 2 vs 3,
   hyperdet `1` vs `0`, different `G_GL` orbit).
6. Theorem 6: wire-graph promise reconstruction and exact recognition formula.
7. Theorem 7a: open CA boundary relation determines the ECA rule at `h=1` for
   all `w>=1`.
8. Price identifiability: Euclidean price is a function of `s_i` and distances;
   tripod price requires `g`.

**Rigorous no-go results:**
- Party-level cut ranks do not determine `g/e` (CA calibration pair).
- Full leg-level cut ranks do not determine tensor rank or local-GL orbit
  (GHZ_3 vs W_3).
- Boundary relation does not determine spacetime depth/locality (Rule 170^3 =
  Rule 204^1).
- Boolean support matroid is not a complex `G_GL`-invariant (local Hadamard
  maps `C` to `C^perp`).

**Open questions (prioritized).**
1. **Prove or refute the local-H orbit conjecture** for linear-code/CWS states:
   does the labeled `lambda` function determine `T_C` up to `G_H` and label
   automorphisms for all `n`?  Need a matroid-connectivity reconstruction
   theorem modulo local basis changes; our data are bounded to `n<=5` (run_all)
   and `n=6` (exploratory).
2. **Full labeled spectra in the unitary gauge (`G_U`)**: is the complete
   bipartition Schmidt-spectrum profile a complete local-unitary invariant for
   multipartite pure states beyond small `n`?  We have no exact counterexample;
   for stabilizer states it collapses to `D_rank` (Theorem 1).
3. **Dimensionality/depth/treewidth from boundary data.**  No general theorem;
   cut data are coarser than tensor rank (NP-hard from full tensor), and depth
   requires an architecture promise.  Natural next step: define an exact minimal
   depth over a declared local-gate family and prove exact reconstruction or
   NP-hardness.
4. **Promise detection beyond graph tensors.**  When is a given party
   `lambda`-function realizable by a graph tensor versus a shared-label
   hypergraph, and can the actual tensor be decided from party cut data?  Our
   Theorem 6 gives an exact recognition test for the *cut function*, but Rule 90
   shows the underlying tensor need not be the recognized graph tensor.
5. **Finite-dimensional/port-bundling gauge taxonomy.**  Formalize which port
   rebundlings are gauge (local basis/ancilla) versus genuinely change
   geometry; coarsening is monotone (Theorem 4b) but non-nested rebundlings can
   reverse order (prior frames lane; calibration pair).
6. **Operational bridge.**  No operational advantage is claimed here.  All
   results are static boundary-tensor identifiability/no-go statements; any
   causal prediction/simulation advantage must still be compared against exact
   MPO flattening ranks, causal-state quotient, observability rank and message
   counts (prior rounds found none).

**Limitations.**  Enumerations `n <= 6`, graph scans `m <= 5`, weighted graphs
`m <= 4`, and CA scans `w,h <= 3` are exact finite certificates, not proofs of
unbounded statements.  Exact rank 7 of `M_2` is cited (Strassen/Winograd), not
re-proved; only the 4-term `Delta_4` decomposition and flattening lower bounds
are local.  No asymptotic/unbounded claim is inferred from the finite scans.

---

## 11. Reproduction and file manifest

```
python3 -m experiments.round16_inverse.run_all
python3 -m pytest -q tests/test_round16_inverse.py
```

- Exact arithmetic: `GF(2)` packed elimination, `Fraction`, exact integer
  Gram/hyperdeterminant; no floating point.
- `data/results.json`: canonical JSON with sections `definitions`,
  `flat_spectrum_and_connectivity`, `gauge_invariance`,
  `cut_rank_insufficiency`, `boolean_matroid_reconstruction`,
  `graph_reconstruction`, `ca_boundary_geometry`, `price_reconstruction`,
  `identification_table`, `obstructions_and_gaps`, `caps`,
  `provenance_sha256`.
- `manifest.json`: `results_file="data/results.json"`, `results_sha256`,
  `results_bytes`, `source_sha256` map for all lane files and the test,
  `command`, `test_command`, `lane`, `owner`, `parameters`.
- `claims.tsv`: 16 rows, exact 9-column schema, owner `round16-inverse`,
  round `16`.
