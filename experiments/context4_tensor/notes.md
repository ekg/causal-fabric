# Lane 5 (Round 4) — constrained contextual tensor rank

Owner: lane 5.  Scope: characterize

```
min { rank(S) : E(S) = E(T), S in declared replacement class C }
```

for a linear/static context `E = (U, W)` and a restricted replacement class
`C` (diagonal/sparse supports, block/direct sums, projection masks, local
product operators, CP tensors, chain tensor-network/MPS blocks, Hankel maps).
We extend the unrestricted formula `rank(W T|_U)`, give minimal exact
witnesses where the constrained minimum is strictly larger (or infeasible),
identify tractable exact cases, relate the optimization to partial
realization/minrank/matrix completion/index coding, and state precisely what a
wire picture can and cannot formalize.  No general nonlinear tensor price is
claimed.

All ranks are exact GF(2) row ranks or exact rational ranks (`fractions.
Fraction`); no floating point or numerical SVD is used as a certificate.  All
certificates are reproducible by
`python3 -m experiments.context4_tensor.run_checks` and asserted by
`python3 -m pytest -q tests/test_context4_tensor.py`.

Files owned by this lane:

- `experiments/context4_tensor/core.py` — exact constraint extraction, support
  class solver, direct-sum and projection-mask formulas, exact rational helper.
- `experiments/context4_tensor/witnesses.py` — all exact certificates and
  finite exhaustive checks.
- `experiments/context4_tensor/run_checks.py` — deterministic data writer.
- `experiments/context4_tensor/data/results.json` — generated certificates.
- `experiments/context4_tensor/notes.md`, `claims.tsv`.
- `tests/test_context4_tensor.py`.

Resource log: full certificate run about `0.6 s`; 11-test suite about `0.7 s`;
Python 3 standard library only; deterministic (no random scan, no seed).
SHA-256 of code files is stored in `data/results.json`.

---

## 0. Status labels

- **proved**: algebraic proof in these notes and/or exact exhaustive finite
  verification over a stated domain.
- **exact certificate**: exact GF(2)/Q computation in `data/results.json`,
  reproducible by `run_checks.py`.
- **coverage-limited negative**: exhaustive only over the stated finite domain
  (e.g. all 2x2 GF(2) contexts/supports); no claim for larger dimensions.
- **external literature (not audited here)**: complexity statements cited only
  for context; lane 9 owns the source/novelty audit.  They are not used as
  premises for any lane-5 theorem.

---

## 1. Model, cost units, and the unrestricted theorem

### 1.1 Linear-map context

Work over a field `F` (certificates use `F = GF(2)`, with exact Q counterparts
where stated).  Let `T : X -> Y` be linear, `U <= X` the admissible input
subspace, and `W : Y -> Z` the observed output quotient.  A replacement
`S : X -> Y` satisfies

```
W S |_U = W T |_U.                                    (1)
```

The unrestricted linear replacement class is all linear maps `S : X -> Y`,
with cost unit `rank_F(S)` (matrix rank; equivalently the `log_2` of the
rational flattening rank of the graph tensor for 0/1 maps, not a causal state
count).

**Theorem 1 (unrestricted; reproved/checked here, lane 3 primary).**
`min rank_F(S) = rank_F(W T|_U)` over all linear `S`.

*Proof.*  Lower bound: `rank(W T|_U) = rank(W S|_U) <= rank(S|_U) <= rank(S)`.
Upper bound: choose a section `s : im W -> Y` of `W` and define `S(u) = s(W T u)`
for `u in U`, zero on a complement of `U`; then `W S|_U = W T|_U` and
`rank(S) = rank(W T|_U)`. ∎

Exact implementation and independent check: `core.constraint_rows_gf2`
computes the matrix `A = W T|_U` on a basis of `U`;
`core.unrestricted_min_rank_gf2` returns `rank(A)`.
`witnesses.unrestricted_formula_exhaustive_check_gf2` enumerates all
`16 * 16 * 5 = 1280` choices of 2x2 GF(2) `T`, 2x2 `W`, and `U <= F_2^2` and
verifies that the generic full-support solver returns exactly `rank(A)`
(0 mismatches).  Sanity limits: `W = 0` or `U = 0` gives 0; `W = I` gives
`rank(T|_U)`.

### 1.2 Constrained classes: what changes

For any declared class `C` of replacement maps/tensors with cost `cost(S)`,
define

```
C_ctx(T | E, C) = inf { cost(S) : S in C, E(S) = E(T) }.
```

For a **linear** class `C` (a subspace of maps, e.g. a coordinate support
pattern, Hankel maps, or block-diagonal maps) the optimization is an exact
linear/rank program:

- `rank(W T|_U)` is always a lower bound on `rank(S)` whenever (1) holds and
  rank is matrix rank (`rank(W S|_U) <= rank(S)`);
- equality holds iff the class contains a rank-`rank(A)` lift; this is
  **not** automatic;
- the minimum can be finite and strictly larger than `rank(A)`, or `+infinity`
  when no class element satisfies (1).

For **nonlinear classes** (local product operators `S = A ⊗ B`, CP decomposable
tensors, bounded-bond tensor networks) the feasible set is not a linear space;
minimization is a nonconvex rank/network problem.  Flattening rank remains a
lower bound for CP/tensor rank, and local contractions are monotone for CP
rank, but attainment is not guaranteed.

All witnesses below are static finite-dimensional statements over GF(2)/Q.
They are not physical energies, communication protocols, or CA runtime bounds.

---

## 2. Exact witnesses where constrained minimum > unrestricted

Summary table (dimensions are the smallest in which the obstruction can occur
for the stated class; see individual proofs):

| # | class | instance | unrestricted | constrained | field |
|---|---|---|---:|---:|---|
| 1 | diagonal/sparse support | `T=I_2`, `U=full`, `W=[1,1]` | 1 | 2 | GF(2), Q |
| 2 | sparse support with free entry | 3x3, support `{(0,0),(1,2),(2,2)}`, nullity 1 | 1 | 2 | GF(2) |
| 3 | block-diagonal direct sum | off-block target entry nonzero (2x2) | 2 | infeasible (∞) | GF(2) |
| 4 | local product operator | Bell vector `v=|00>+|11>`, `T=W=I_4`, `U=span(v)` | 1 | 4 | GF(2), Q/C proof |
| 5 | CP tensor rank | W-state `|100>+|010>+|001>` full observation | 2 (flattening) | 3 (CP) | GF(2), Q/C |
| 6 | Hankel / partial realization | `T=[[0,1],[0,0]]`, `U=full`, `W=row_0` | 1 | 2 | GF(2), Q |

### 2.1 Minimal diagonal/sparse witness (2x2)

Over GF(2): `p=q=2`, `T_rows=[1,2]` (identity), `U_basis=[1,2]` (full), and
`W_rows=[3]` (observes `y_0 + y_1`).  Then

```
A = W T|_U = [1, 1],  rank(A) = 1.
```

The unrestricted rank-1 lift is `S=[[1,1],[0,0]]` (`rows [3,0]`; `W S = [1,1]`).
Under the diagonal support `S=diag(d_0,d_1)`, equation (1) is
`[d_0,d_1]=[1,1]`, forcing `S=I_2`, rank 2.  The support solver reports
`feasible=True`, `nullity=0`, `min_rank=2`, rank histogram `{"2":1}`.  Exact Q
counterpart (`diagonal_sparse_witness_q`) gives the same 1 vs 2 with
`rank_fraction`; the rational determinant/linear argument does not depend on
the field.

Minimality: at `p=q=1`, diagonal = all maps, so no gap; 2x2 is the smallest
dimension.  The diagonal class over GF(2) is the minimum-Hamming-weight
solution problem for the linear system obtained by expanding (1) on `U`:
`S=diag(d)` has `rank(S)=wt(d)`.  This is the combinatorial minrank/linear-
system core; see §4.

Exhaustive 2x2 scan (`support_gap_scan_2x2_gf2`): over all 1280 contexts and
all 16 coordinate support patterns (20480 cases), there are 72 strict-gap
cases; every one has solver nullity 0 (all allowed entries are constrained by
(1)).  This is a coverage-limited negative for free-entry gaps at 2x2.

### 2.2 Sparse support with a free entry (3x3)

`T_rows=[6,5,4]`, `U_basis=[7,1]`, `W_rows=[3]`, `p=q=3`; allowed support
`support_rows=[1,4,4]` = entries `(0,0)`, `(1,2)`, `(2,2)`.  Target:
`A=[0,1]`, `rank(A)=1`; the unrestricted formula value is 1 (attained by an
unrestricted rank-1 linear replacement with explicit lift `rows [3,0,0]`;
`T` itself has rank 3).  Under the support class the affine solution space has
dimension 1 (the entry `(2,2)` is free),
so there are two feasible matrices, `[[1,0,0],[0,0,1],[0,0,0]]` and
`[[1,0,0],[0,0,1],[0,0,1]]`; both have rank 2 (rows 0 and 1 have independent
pivot columns 0 and 2; the free row 2 shares column 2 with row 1).  Exact
solver output: `feasible=True`, `nullity=1`, `feasible_count=2`, histogram
`{"2":2}`, `min_rank=2`.

This shows that a strict gap does not require every allowed entry to be fixed.
The 2x2 exhaustive scan found no free-entry gap; the 3x3 witness is exact, but
we do not claim 3x3 minimality beyond that exhaustive 2x2 negative.

### 2.3 Direct-sum / block-diagonal class

Let `X = ⊕_i X_i`, `Y = ⊕_i Y_i` with matching block decompositions.  The
aligned class consists of block-diagonal maps `S = ⊕_i S_i` (input block `i`
to output block `i`).  If `U = ⊕ U_i` and `W = ⊕ W_i` (each basis vector of
`U` is supported in one input block, each row of `W` in one output block), then
`A = W T|_U` splits into blocks `A_{ij}` (output block `i`, input block `j`).

**Theorem 2 (aligned direct sums, proved).**
If any off-block entry `A_{ij}` (`i != j`) is nonzero, no block-diagonal `S`
satisfies (1), so the minimum is `+infinity`.  Otherwise the constraints
decouple into independent block equations `W_i S_i|_{U_i} = A_{ii}`; by
Theorem 1 within each block,

```
min rank(S) = Σ_i rank(A_{ii}) = rank(A).
```

*Proof.*  Block-diagonal `S` has zero `(i,j)` blocks for `i != j`; evaluating
`W S|_U` blockwise gives `(W_i S_i|_{U_i})` on diagonal blocks and 0 off
diagonal.  Thus nonzero off-block entries of `A` are infeasible.  If all
off-block entries vanish, rank of `S=⊕ S_i` is `Σ rank(S_i)` and each block
satisfies the unrestricted lower bound `rank(S_i) >= rank(A_{ii})`, attained
by blockwise Theorem 1 lifts.  Since `A` is block diagonal,
`rank(A)=Σ rank(A_{ii})`. ∎

Certificate: aligned feasible `T_rows=[3,2,4]` with 2x2+1x1 blocks gives
`block_ranks=[2,1]`, `min_rank=3=target_rank`; aligned infeasible `T_rows=[3,2]`
has one nonzero off-block entry and formula returns infeasible, confirmed by
the support solver.  Exhaustive check over 1024 2x2 cases (576 valid decompositions compared, 448
decomposition-invalid cases flagged; mixing `U` basis vectors or `W` rows are
flagged `decomposition_valid=False`) matches the support solver with 0
mismatches.  When `W` or `U` does not align with the blocks,
the problem reverts to the general support/minrank case (e.g. the diagonal
witness is two 1x1 blocks with non-aligned `W=[1,1]`, giving 1 vs 2).  At 1x1
there is one block and no constraint; 2x2 is minimal for the infeasibility
example.

### 2.4 Local/product operator class: Bell stabilizer (2x2)

Over GF(2) (and analogously over Q/C), let `X = Y = F^2 ⊗ F^2`, `T = I_4`,
`U = span(v)` with `v = |00> + |11>` (`mask 0b1001`), `W = I_4`.  Then
`A = T v = v` has rank 1; unrestricted minimum rank is 1, attained by the
rank-1 matrix `v e_0^T` (`rows [1,0,0,1]`).

The local/product class is `S = A ⊗ B` with 2x2 `A,B`.  Using
`(A ⊗ B) Σ_k e_k ⊗ e_k = Σ_{i,j} (A B^T)_{i,j} e_i ⊗ e_j`, the constraint
`(A ⊗ B) v = v` is exactly `A B^T = I_2`.  Hence `A` and `B` are invertible,
so `rank(A ⊗ B) = rank(A) rank(B) = 2*2 = 4` over any field.

Certificate (`bell_local_operator_certificate`): all 256 pairs `(A,B)` over
GF(2) are enumerated; exactly 6 satisfy `(A ⊗ B)v = v`, all rank 4, and all 6
satisfy `A B^T = I`.  Thus the constrained minimum is 4 > unrestricted 1.
Minimality: if either local dimension is 1, every operator is local and there
is no product obstruction; 2x2 is the smallest bipartite local class.

### 2.5 CP tensor class: W-state (2x2x2)

Let `T = |100> + |010> + |001>` on `(F^2)^{⊗3}`.  All three party flattening
ranks are 2 over GF(2) and Q.  With full observation `E = id`, the unrestricted
flattening contextual value is 2.  The CP/tensor rank is exactly 3 over GF(2)
and over Q/C:

**Proof (`slice` argument, all fields).**  Flatten across party A: the two
2x2 slices over `(B,C)` are

```
row a=0: [[0,1],[1,0]] = S,    row a=1: [[1,0],[0,0]] = E_00.
```

A general element of the 2-dimensional slice span is
`β E_00 + α S = [[β,α],[α,0]]`, whose determinant is `-α^2`.  A rank-2 CP
decomposition would write the tensor as two product terms; each term's `(B,C)`
slice `b_i ⊗ c_i` must be a rank-1 element of the slice space.  But rank 1
forces `α=0`, so every rank-1 element is a multiple of `E_00`; two multiples
cannot span the 2-dimensional slice space.  Hence CP rank >= 3; the explicit
three-term decomposition `|100>+|010>+|001>` gives <= 3. ∎

GF(2) exhaustive certificate: 27 nonzero rank-1 2x2x2 tensors (all distinct),
none equals the W-state, and all 378 unordered sums of at most two rank-1
tensors are checked; none equals W.  The explicit 3-term sum matches W.  Hence
`cp_rank_gf2=3`, while `flattening_max_rank=2`; strict gap `3 > 2` under full
observation.  Minimality: for two parties CP rank equals matrix/flattening
rank; for a 2x1x... shape it reduces to a matrix; 2x2x2 is the smallest
multipartite case where CP rank can exceed flattening rank.

### 2.6 Tensor-network topology: chain MPS bond dimension 2 vs CP rank 3

For the same W-state, the chain MPS with physical dimension 2 per site and
bond dimensions `[2,2]` is given explicitly in `w_state_mps_certificate`:

```
A0[0,0]=1, A0[1,1]=1
A1[0,0,0]=1, A1[0,1,1]=1, A1[1,0,1]=1
A2[0,1]=1, A2[1,0]=1
```

Contracting over the two bond indices reproduces exactly the W-state entries.
For a fixed open-chain ordering and full observation, the minimum possible
maximum bond dimension of an exact MPS is the maximum flattening rank across
the two chain cuts (`rank(A|BC)=2`, `rank(AB|C)=2`): every exact MPS with bond
dimensions `(D_1,D_2)` gives flattening ranks `<= D_i`, and a TT/sequential
rank factorization attains `D_i` equal to the cut flattening ranks.  Thus the
same tensor has chain-MPS cost 2 but CP/star cost 3.  This is a wire-topology
cost difference, not a contradiction: CP and MPS are different declared
replacement classes/cost units (see §5).

### 2.7 Partial realization / Hankel-structure witness (2x2)

Time-invariant realization treats a matrix `S` as Hankel structured,
`S[i,j] = h_{i+j}`.  Take `p=q=2`, `T = [[0,1],[0,0]]` (`T_rows=[2,0]`),
`U = F_2^2`, and `W` observing output row 0 (`W_rows=[1]`).  The observed
constraint is `W T = [0,1]` (`target_rows=[2]`), rank 1; the unrestricted
formula value is 1 (and `T` itself has rank 1).  A Hankel replacement is

```
S = [[h0,h1],[h1,h2]].
```

Row 0 of `S` must equal `[0,1]`, forcing `h0=0, h1=1`; then
`S = [[0,1],[1,h2]]` has determinant `-1` over GF(2) (same over Q; `-1` is
nonzero), so rank 2 for every feasible `h2`.  Enumeration of all 8 binary
Hankel matrices finds 2 feasible (`h=[0,1,0]` and `[0,1,1]`), both rank 2;
exact Q ranks of `[[0,1],[1,0]]` and `[[0,1],[1,1]]` are both 2.  Thus minimum
Hankel rank is 2 > unrestricted 1.  Minimality: at 1x1 the Hankel condition is
vacuous; 2x2 is minimal.

In Ho–Kalman terms, the observed finite Markov row has rank 1, but any
rank-1 Hankel completion would need `S[1,0]=S[0,1]=1`, hence determinant `-1`;
the minimal time-invariant realization dimension of any compatible sequence is
2.

---

## 3. Tractable exact cases

### 3.1 Aligned direct sums / block-diagonal classes

Theorem 2 above: feasibility is exactly vanishing off-block target entries;
when feasible, minimum rank is `Σ_i rank(A_ii) = rank(A)`, computable by exact
linear algebra with no search.  Nonaligned `W`/`U` or non-block `T` breaks the
decoupling and reduces to the support-class minrank problem; the diagonal
witness is the 2x2 instance of that failure.

### 3.2 Input/output projection masks

Let `O` be allowed output coordinates and `I` allowed input coordinates; the
class is all matrices supported on `O x I`, equivalently
`S = P_Y S' P_X` for coordinate projections.  Write `A = W T|_U` as a map
`U -> Z`.  Let `P = P_X|_U : U -> X_I` and `\tilde W_O = W P_Y : Y -> Z`
(equivalently the map from allowed output coordinates into `Z`).

**Theorem 3 (projection masks, proved).**
There exists `S` supported on `O x I` satisfying (1) iff

1. every row of `A` lies in `rowspace(P)` (equivalently `A` factors through
   `P_X|_U`, i.e. `A` vanishes on `ker(P_X|_U)`); and
2. every column of `A` lies in `im(W P_Y)` (allowed output coordinates can
   realize all observed target values).

If feasible, `min rank(S) = rank(A)`; otherwise the minimum is `+infinity`.

*Proof.*  Necessity is immediate from `W S|_U = (W P_Y) S' (P_X|_U)`.
Conversely, choose independent rows of `P` (rank `s`) and factor
`P = L P_0` with `P_0` `s x dim U` full row rank and `L` full column rank.
Condition 1 writes `A = C_0 P_0`; columns of `C_0` lie in `im(A)` (use a right
inverse of `P_0`), hence by condition 2 columns of `C_0` lie in `im(W P_Y)`.
Lift `C_0` through `W P_Y` to a map `L_0` of rank `rank(A)` (choose
preimages of an independent basis of `im(A)`), extend by zero on a complement
of `P(U)` in `X_I`, and compose with `P_X`; then `rank(S)=rank(A)` and
`W S|_U=A`.  Lower bound `rank(S) >= rank(A)` completes equality. ∎

Certificate `projection_mask_certificates` includes feasible/infeasible
output-only, input-only, and combined examples, all matching the exact support
solver.  `projection_mask_exhaustive_check_gf2` checks all
`16*16*5*4*4 = 20480` 2x2 contexts with all coordinate input/output masks
against the support solver: 0 mismatches (13022 feasible, 7458 infeasible).
This is a fully tractable exact case of the constrained contextual rank
problem (linear-time span/rank checks), in contrast to the general support
problem of §2.2.

### 3.3 Coordinate support with coordinate W/U

If in addition to coordinate projections `W` selects output rows and `U` is a
coordinate input subspace, then the constraint fixes a Cartesian submatrix and
the zero-padding construction shows the coordinate-projection formula; any
strict gap requires non-coordinate `W`/`U` (as in the 2x2 diagonal witness) or
additional structure (Hankel, local factorization, CP).  Standard partial
matrix completion with scattered specified entries is a related minrank
problem, not literally a single coordinate-mask instance; see §4.

### 3.4 Chain MPS/MPO under full observation (single-cut remark)

For a fixed open-chain ordering and full observation (`E=id`), minimum max
bond dimension of an exact MPS equals the maximum flattening rank across the
chain cuts.  For a single cut (or an MPO with one cut), the minimum bond
dimension under arbitrary linear replacement constraints is a matrix
minimum-rank completion problem; the unrestricted linear context
`S=X, W=I, U` single-cut value is `rank(T|_U)` by Theorem 1.  Partial
observation across multiple coupled cuts is not given by a max-cut formula;
we do not claim a general tractable algorithm there.

---

## 4. Relations to partial realization, minrank, matrix completion, index coding

- **Minrank / rank-constrained linear systems.**  For any coordinate support
  pattern `E` (allowed entries) and context `(U,W)`, equation (1) is a linear
  system over `F` in the allowed entries; minimizing matrix rank subject to it
  is a minrank-type problem.  `core.support_class_min_rank_gf2` solves it
  exactly by affine-space enumeration on small instances and always obeys the
  lower bound `rank(W T|_U) <= min rank(S)`.  The diagonal class over GF(2)
  reduces exactly to minimum-Hamming-weight solution of a GF(2) linear system
  (`S=diag(d)`, `rank(S)=wt(d)`); our 2x2 diagonal witness forces `d=(1,1)`
  (weight 2) while the unrestricted rank is 1.  We do not prove a general
  hardness result for this structured family in this lane; general min-weight
  decoding/minrank hardness is external literature.
- **Partial matrix completion.**  Standard completion fixes some entries and
  forbids others, minimizing rank of the completion.  In our framework,
  coordinate `W`/`U` with coordinate projections fixes a Cartesian submatrix;
  the projection-mask theorem shows this case is tractable and the zero-fill
  meets `rank(A)` whenever feasible.  Nontrivial gaps arise from non-coordinate
  `W`/`U` coupling (2x2 diagonal, 3x3 free-entry support) or from structured
  map classes (Hankel).  Thus the contextual support problem is a structured
  superfamily/analogue of completion; we do not claim an exact reduction to
  arbitrary scattered-entry completion.
- **Partial realization.**  For a linear time-invariant system the minimal
  realization dimension of a Markov sequence is the rank of its Hankel matrix
  (Ho–Kalman).  Restricting replacements to Hankel-structured maps is a
  partial-realization/minimum Hankel completion problem.  The 2x2 Hankel
  witness is an exact minimal instance: observed first row rank 1, minimal
  Hankel rank 2 over GF(2) and Q.
- **Index coding / fitting matrices.**  Scalar linear index coding over GF(q)
  has optimal broadcast length equal to the minimum rank of a fitting matrix
  with prescribed nonzero diagonal and forbidden zero entries where receivers
  lack side information (Bar-Yossef–Birk–Jayaram–Kol; external literature, not
  audited here).  Our support/entry-constrained minimization is the same
  fitting-matrix rank-minimization template.  Over GF(2), "nonzero diagonal"
  equals 1; the 2x2 diagonal class witness is the empty side-information graph
  fitting problem (diagonal forced to 1, off-diagonals forbidden), min rank 2,
  while relaxing the fitting constraints gives rank 1.  We do not claim a
  general reduction between our one-context support classes and arbitrary
  index-coding fitting problems, nor any communication/protocol implication;
  the connection is the shared rank-minimization structure.
- **External complexity context (not used as a premise; lane 9 audit
  pending).**  Computing tensor/CP rank and general minrank/matrix-completion
  decisions are known hard in general (over finite fields and Q/C).  Our exact
  statements are only for the explicitly enumerated small instances and the
  tractable cases above; no polynomial-time claim is made for general support,
  local-product, CP, or tensor-network classes, and no hardness proof is
  claimed in this lane.

---

## 5. Wire pictures: what can and cannot be formalized

A wire/tensor-network picture specifies a factorization of a tensor/map:
tensor factors attached to legs, local tensors/nodes, contraction pattern,
possibly internal bond dimensions, and which legs are contracted by the
environment `E` or retained as observed ports.  What it can formalize:

1. a finite-dimensional ambient tensor/map space and a **declared replacement
   class** `C` (e.g. arbitrary linear maps, coordinate support classes, local
   product operators, CP tensors with a star topology, chain MPS with a fixed
   ordering and bond dimensions, Hankel/realization-structured maps);
2. the **environment map** `E` when the contraction/wiring is written
   explicitly (linear `(U,W)`, local contraction, or a specified nonlinear map);
3. the exact optimization problem
   `min { cost(S) : S in C, E(S) = E(T) }` once a **cost unit** is declared
   (matrix/flattening rank, tensor/CP rank, maximum bond dimension, parameter
   count, ...).

What a wire picture alone **cannot** determine:

- **No canonical price.**  The same W-state has CP/star cost 3 but chain-MPS
  cost 2; the same Bell context has unrestricted matrix rank 1 but local
  product minimum 4; the 2x2 diagonal/support context has 1 vs 2; the 2x2
  Hankel context has 1 vs 2; the nonlinear OR observation has linear minimum
  rank 1 vs nonlinear minimum 2.  Choosing a topology/cost unit changes the
  answer; a diagram is not a number.
- **Preimage class and `E` class matter.**  Replacing the unrestricted linear
  class by local/CP/tensor-network or support classes can raise the minimum or
  render it infeasible.  Replacing a linear context by an arbitrary linear map
  on tensor space can break rank monotonicity (lane 3: rank-1 `e_000` maps to
  W-state under a non-local linear `E`, so preimage rank 1 < image rank 3).
  Local contractions do preserve CP-rank monotonicity as a lower bound (each
  product term maps to a product term or zero), but equality/attainment still
  requires a declared lift.
- **Deterministic graph tensors vs superpositions.**  A wire picture of a
  deterministic finite relation/CA block does not imply that the linear
  rank-optimal lift in Theorem 1 is a deterministic relation; the lift may be
  a nondeterministic superposition.  Deterministic replacement is a separate
  discrete/nonlinear constraint (lane 3/6), not a linear rank formula.
- **Nonlinear context.**  The formula `rank(W T|_U)` is undefined for
  nonlinear `E`; `nonlinear_observation_certificate` gives an exact GF(2)
  example where a linear observation gives minimum linear-replacement rank 1
  while the nonlinear OR observation forces all feasible linear replacements
  to be invertible (minimum rank 2, 6 feasible maps rank 2).  More generally no
  general nonlinear tensor price is asserted or proved; nonlinear tensor cost
  must be posed as an explicit finite optimization over a declared class/cost,
  and even the definition of cost (CP vs network vs parameter count) is not
  canonical.
- **Field/ring.**  Rank depends on the field; our exact witnesses agree over
  GF(2) and Q/C where proved, but general rank statements are field-labelled.
- **Causal/operational meaning.**  Static constrained rank/price is not a
  causal memory, communication cost, runtime, or physical energy; no bridge
  from a wire picture to such a quantity is claimed.

What can be formalized from a wire picture is therefore the declared finite
optimization and its exact small certificates/tractable cases/lower bounds,
not a universal "price of the picture".

---

## 6. Reproduction and validation

From repository root:

```bash
python3 -m pytest -q tests/test_context4_tensor.py
python3 -m experiments.context4_tensor.run_checks
```

Observed in this worktree:

- `pytest -q tests/test_context4_tensor.py`: **11 passed** in about `0.7 s`.
- `python3 -m experiments.context4_tensor.run_checks`: runtime about `0.6 s`;
  writes `experiments/context4_tensor/data/results.json`; summary flags
  `unrestricted_exhaustive_ok=true`, `block_exhaustive_ok=true`,
  `projection_exhaustive_ok=true`, `all_strict_gaps_verified=true`,
  `wire_topology_contrast_verified=true`.
- Exact finite domains checked:
  - unrestricted formula vs full-support solver: 1280 2x2 GF(2) contexts,
    0 mismatches;
  - block-diagonal formula vs support solver: 1024 2x2 cases, 576 valid
    decompositions compared with 0 mismatches (448 invalid cases flagged);
  - projection-mask formula vs support solver: 20480 2x2 cases, 0 mismatches;
  - 2x2 support scan: 20480 cases, 72 strict gaps all nullity 0;
  - W-state CP: 27 rank-1 tensors, 378 pairs, exact GF(2); Q/C slice proof;
  - Bell local: 256 product pairs, 6 exact all rank 4;
  - nonlinear OR: 16 matrices, 6 feasible all rank 2.

---

## 7. Open risks / limitations

1. **Small exactness, not classification.**  The tractable formulas (direct
   sums, projection masks, chain MPS full observation) and witnesses are
   exact; the general support/local/CP/tensor-network optimization is not
   classified.  Our exhaustive claims are bounded to the listed finite domains
   (2x2 GF(2) for scans; specific 3x3/2x2x2 instances).
2. **Free-entry support gap minimality.**  We exhaustively checked all 2x2
   contexts/supports (no free-entry gaps) and found a 3x3 free-entry witness;
   we did not exhaustively classify 3x3 support classes, so 3x3 minimality is
   not claimed.
3. **Field generality.**  All exhaustive scans are GF(2); Q counterparts are
   exact algebraic checks for the diagonal and Hankel witnesses and the
   W-state CP proof.  Field dependence for larger classes is not classified.
4. **Hardness/complexity literature.**  General tensor rank/minrank/NP-hardness
   statements are external context, not audited/proved here; lane 9 should
   verify sources before citing them in the final report.
5. **Index-coding equivalence.**  Only the shared fitting-matrix template and
   the empty-graph diagonal example are stated; no general reduction or
   operational/protocol claim is made.
6. **Wire picture scope.**  The no-canonical-price conclusion is supported by
   exact witness contrasts, not a universal impossibility theorem about all
   possible physical/tensor-network definitions; any particular proposed
   wire-price definition must still declare its class, cost unit, context map,
   and field.
7. **Static vs causal.**  The lane is static linear/tensor algebra; no causal
   memory or runtime bound is derived, consistent with lane 3/9 guardrails.
