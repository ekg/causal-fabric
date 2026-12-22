# Lane 3 — Contextual tensor/linear rank

Owner: lane 3. Scope: formalize a linear context `E=(U,W)` (allowed input
subspace / observed output quotient / boundary contraction), prove the minimum
rank formula for replacements `W S|_U = W T|_U`, record where it fails for
tensor preimages and nonlinear contexts, and run a bounded search for actual
elementary-CA open-rectangle pairs with identical declared individual cut
spectra but different coupled behavior/composite profiles.

All ranks/spectra in this lane are exact over `Q` (Fraction Gaussian
elimination; 0/1 tensor entries) or exact over `GF(2)` (bit rows). No numerical
SVD or floating-point tolerance is used as a certificate. `seed.py` was not
modified. The price/tensor work is static relational/tensor reasoning: it is
not a general tensor price formula, not a physical energy, and not a CA
runtime bound.

## 0. Status labels

- **proved**: exact algebra and/or exhaustive finite verification in this
  worktree (finite domains stated explicitly).
- **verified / exact certificate**: exact rational/GF(2) computation in
  `data/results.json`, reproducible by `python3 -m
  experiments.contextual_tensor.run_checks`.
- **coverage-limited negative**: exhaustive only over declared finite domains;
  no claim for larger shapes, complex amplitudes, arbitrary local dimensions,
  or arbitrary party-local GL equivalence when not explicitly tested.

## 1. Linear context and minimum replacement rank

### 1.1 Model and cost

Let `F` be a field, `T in Hom_F(X,Y)` a linear transfer map, `U <= X` an
admissible input subspace (inclusion `i_U: U -> X`), and `W: Y -> Z` a linear
observation/quotient map. A linear context is the pair `E=(U,W)`; the
contextual constraint is

```
W S i_U = W T i_U          (equivalently W S|_U = W T|_U)
```

for a replacement `S: X -> Y`. If the allowed replacement class is all linear
maps `Hom_F(X,Y)`, define

```
C_lin(T | E) = min { rank_F(S) : S in Hom_F(X,Y), W S|_U = W T|_U }.
```

The cost unit is matrix rank over `F` (equivalently the flattening rank of the
linear map's graph tensor across the full input/output boundary). This is not
a causal memory/state count. For a deterministic boundary contraction on a
linear transfer map, a boundary environment fixing input constraints gives a
subspace `U`, and observing a quotient of boundary outputs gives `W`; a
general linear contraction can be reduced to `(U,W)` after separating the
contracted boundary legs into fixed input constraints and retained output
functionals. (We do not claim this reduction for arbitrary nonlinear
contractions; see §1.4.)

### 1.2 Exact theorem (unrestricted linear replacements)

**Theorem 1 (proved).** For every finite-dimensional `X,Y`, every
`T in Hom_F(X,Y)`, every `U <= X`, and every linear `W: Y -> Z`,

```
C_lin(T | U,W) = rank_F(W T|_U).
```

*Proof.*
Lower bound: if `W S|_U = W T|_U`, then
`rank(W T|_U) = rank(W S|_U) <= rank(S|_U) <= rank(S)`, so every feasible `S`
has rank at least `rank(W T|_U)`.

Upper bound: let `A = W T|_U: U -> Z`, `r = rank(A)`. Choose a basis
`a_1,...,a_r` of `im A`; since `a_j in im W`, pick `y_j in Y` with
`W y_j = a_j`. Choose `u_j in U` with `A u_j = a_j` and define `L: U -> Y` by
`L u_j = y_j`, extending linearly (e.g. zero on `ker A`). Then
`W L = A = W T|_U` and `im L = span(y_1,...,y_r)` has dimension `r` because
`W` maps `y_j` to independent `a_j`. Choose any complement `C` of `U` in `X`
and extend `L` by `S(u+c)=L(u)` for `u in U, c in C`. Then
`W S|_U = W L = W T|_U` and `rank(S)=rank(L)=r`. ∎

Exact implementation: `linear_context.contextual_rank_q` and
`minimal_replacement_q` (the latter constructs `S`, verifies `W S B = A`, and
checks `rank(S)=rank(A)`); an exhaustive GF(2) enumeration over all `2x2`
maps `T`, all `2x2` observation maps `W`, all 5 subspaces `U <= GF(2)^2`, and
all 16 replacements `S` (1280 cases) confirms the equality with zero
mismatches (`exhaustive_gf2_theorem_check`).

Sanity limits (all exact):
- empty environment `W=0` or no admissible input `U=0` gives `C_lin=0`;
- full observation `W` injective on `Y` (e.g. `W=I`) gives
  `rank(T|_U)`;
- `U=X, W=I` gives `rank(T)`.

**Monotonicity (proved).** If `U_1 <= U_2` and `ker W_2 <= ker W_1`
(E1 exposes no more than E2), then `W_1 = Q W_2` for some linear `Q`
(factoring through `im W_2`), so with `i_{U_1}=i_{U_2} j`,
`rank(W_1 T|_U1) = rank(Q W_2 T|_U2 j) <= rank(W_2 T|_U2)`. The exact
monotonicity suite is in `monotonicity_check_q`.

**Context-frame invariance (proved; important for the CA audit).** If
`A: X->X'` and `B: Y->Y'` are invertible linear frame changes and we transform
both the map and the context by `T' = B T A^{-1}`, `U' = A U`,
`W' = W B^{-1}`, then `W' T'|_U' = W T|_U` under the corresponding bases, so
`C_lin(T'|U',W') = C_lin(T|U,W)`. Transforming `T` alone while holding the
old `(U,W)` fixed is a *different* physical alignment; this is exactly the
frame effect audited for the CA pairs below.

### 1.3 Blocks, sparsity, and where the exact formula needs hypotheses

- **Block-aligned diagonal contexts (proved).** Let `X=⊕ X_i`, `Y=⊕ Y_i`,
  `Z=⊕ Z_i`, `U=⊕ U_i`, `W=⊕ W_i`, and restrict allowed replacements to
  block-diagonal maps `S=⊕ S_i`. Let `A=W T|_U`. If any off-diagonal block
  `A_{ij}` (`i != j`) is nonzero, no block-diagonal `S` matches `A`, so the
  minimum is `+infinity`. If `A` is block diagonal, then
  `min rank(S) = Σ_i rank(A_{ii}) = rank(A) = rank(W T|_U)`. Checked by
  `block_aligned_rank_q` (aligned feasible and off-diagonal infeasible
  examples).
- **General coordinate sparsity.** For an arbitrary allowed support pattern
  `E` (`S_{ij}=0` for `(i,j) not in E`), `rank(W T|_U)` remains a valid lower
  bound, but equality can fail. Exact counterexample (`proved`):
  `X=Y=F^2`, `T=I_2`, `U=X`, `W=[1,1]`. Then `rank(W T|_U)=1` and an
  unrestricted rank-1 lift is `S=[[1,1],[0,0]]` (or transposed depending on
  row convention; `minimal_replacement_q` returns one). If `S` is required to
  be diagonal, `W S=[s_1,s_2]=[1,1]` forces `S=I_2`, rank 2. Thus
  `C_sparse=2 > rank(W T|_U)=1`. The minimum over a general sparsity/block/
  local-network class is a constrained minimum-rank completion problem, not
  the unconstrained rank formula; when a rank-`rank(A)` lift exists in the
  class, the formula is attained.
- The CA rectangle analogues also have declared port/party blocks; keeping
  the bond/party structure fixed matters and is audited in §2.4.

### 1.4 Where the formula fails: tensor preimages and nonlinear contexts

**(a) Tensor rank / arbitrary tensor preimages.** Suppose `T` is a tensor in
`V_1 ⊗ ... ⊗ V_k`, `E` a linear boundary contraction/observation, and the
replacement cost is tensor rank `R(S)` over a declared preimage class. The
linear proof's lift is rank-optimal for matrices, but for tensors:

1. Flattening rank is only a lower bound on tensor rank. Exact example
   (`proved`): the three-party W state `W = |100>+|010>+|001>` has all three
   party flattening ranks equal to 2, yet tensor rank is exactly 3. Slice for
   party A: `M0=[[0,1],[1,0]]`, `M1=[[1,0],[0,0]]`; a general slice
   `αM0+βM1` has `det=-α^2`, so the only rank-one projective point is `[M1]`
   and the 2-D slice space cannot be spanned by two independent rank-one
   matrices (which a rank-2 tensor decomposition would require). Three
   explicit product terms give rank 3. With full-observation context
   `E=id` (the tensor itself must be preserved), the contextual minimum is 3,
   while every matrix/flattening formula gives at most 2.
2. For a local contraction, each product term maps to a product term, so
   `R(E(S)) <= R(S)`; hence `R(S) >= R(E(T))` is a lower bound, but equality
   may fail because the preimage class may not contain a rank-`R(E(T))`
   lift. Minimizing tensor rank over the affine space `E(S)=E(T)` is not a
   flattening-rank formula.
3. If arbitrary linear maps `E` and arbitrary preimage/ancilla dimensions are
   allowed, the answer changes drastically. Exact example
   (`arbitrary_tensor_preimage_example`): on the 8-dimensional
   `2x2x2` tensor space, define `E(e_000)=W` (the W vector above) and
   `E(e_b)=0` for the other seven basis vectors. `E` is an arbitrary linear
   map on tensor space (not a local boundary contraction). `T=e_000` has
   tensor rank 1 and `E(T)=W` has tensor rank 3; the minimum tensor rank of a
   preimage `S` with `E(S)=W` is exactly 1 (any such `S` has nonzero
   `e_000` coefficient; `S=e_000` attains it). Thus the preimage class and the
   class of `E` must be stated before defining contextual tensor cost; a
   "wire picture" does not determine a price. We do not claim a general
   tensor price formula.
4. If the replacement is restricted to deterministic graph tensors (as in
   CA rectangles), the linear lift may be a superposition/nondeterministic
   tensor and is not an admissible deterministic block; deterministic
   replacement under a boundary environment is a nonlinear/discrete
   constraint handled directly in §2, not by the linear rank formula.

**(b) Nonlinear observation/context.** If `W` is nonlinear, `W S|_U = W T|_U`
does not factor through a linear kernel and `rank(W T|_U)` is undefined.
Exact GF(2) example (`nonlinear_observation_gf2_check`): `T=I_2` on `GF(2)^2`,
`U=all`, and `W_and(y)= y_0 AND y_1`. A linear replacement `S` must satisfy
`AND(S x)=AND(x)` for all four inputs. Exhaustive enumeration over all 16
`2x2` GF(2) matrices shows the minimum rank is 2 (no rank-1 map works:
rank-1 forces `S(e_0+e_1) in {S e_0, S e_1}` over GF(2), contradicting
`AND(e_0)=AND(e_1)=0`, `AND(e_0+e_1)=1`). For the linear observation
`W_lin(y)=y_0` the contextual rank is 1. Thus one nonlinear observed bit can
force full rank 2, while one linear observed bit gives rank 1: observation
*dimension* alone is not the resource. For a nonlinear `T` (e.g. AND truth
table) with full observation, exhaustive check shows no linear map matches
(`min rank = infinity` over linear replacements), even though a finite
graph/flattening tensor exists. The formula is a linear-map theorem, not a
general nonlinear-context theorem.

### 1.5 Exact examples: identical individual cut spectra, different contextual rank

**(a) Minimal 2x2 linear maps (`proved`).** Let
`M1=[[1,1],[0,1]]`, `M2=[[1,0],[1,1]]` over GF(2) (same integer entries over
Q give the same contextual values below). All seven four-party cut spectra of
their 0/1 graph tensors are identical, including exact Gram characteristic
polynomials: ranks `[2,2,2,2,4,2,4]` for cuts
`(x0,x1,y0,y1,x0x1,x0y0,x0y1)`. Yet for context
`U=span(e0)`, `W=y1^*`, `rank(W T|_U)` is 0 for M1 and 1 for M2
(`linear_cut_rank_example`; exact minimal lifts rank 0 and 1). Both maps are
invertible, hence locally GL-equivalent as two-party tensors; the difference
is alignment of the map with the fixed context `(U,W)`, illustrating the frame
invariance statement.

**(b) Actual CA rectangles 90 vs 150 at `(w,h)=(2,1)` (`proved`).** Rules
90 and 150 have identical all-seven exact Gram spectra (ranks
`[4,4,4,4,16,8,8]`, identical charpoly SHA-256) and the same full transfer
rank 4. With `U = {external L_t=R_t=0}` and `W = projection onto final F`
over GF(2), the restricted observed maps are
`A_90 = [[0,1],[1,0]]` (rank 2) and `A_150 = [[1,1],[1,1]]` (rank 1), so
`C_lin(90|E)=2` and `C_lin(150|E)=1` (`linear_ca_context_certificate`). At
`(1,1)` the same context gives 0 vs 1. These two rectangle tensors are related
by an explicit party-local basis permutation (`P_left=P_right=[0,1,3,2]`,
`P_bottom=P_top=identity` at `(2,1)`), verified by direct support mapping.
Thus the contextual rank difference is fixed-context frame alignment, not a
SLOCC separation; transforming the context with the frame restores equality
(§1.2).

## 2. Actual CA-rectangle pair search and audit

### 2.1 Definitions and search domain

Open-rectangle definitions match `experiments/transducer/rectangle.py`:
width `w`, horizon `h`, ports `I`(w), `L`(h), `R`(h), `F`(w), `LT`(h),
`RT`(h); the 0/1 tensor is the deterministic relation
`(I,L,R) -> (F,LT,RT)`. Four geometric parties:
`left_wall=(L,LT)`, `right_wall=(R,RT)`, `bottom=I`, `top=F`; we use all
seven bipartitions (`left_wall`, `right_wall`, `bottom`, `top`,
`left_wall+right_wall`, `left_wall+bottom`, `left_wall+top`), with exact
rational flattening rank and Gram characteristic polynomial on a fixed side
per cut (smaller side for the Gram matrix). We additionally audit the vector
of ranks over **all bipartitions of individual boundary ports** (31 cuts at
`(1,1)`, 127 at `(2,1)`, 511 at `(1,2)`).

Explicit environments audited on the right wall:
- boundary closure `E_g`: `R_t = g(RT_t)` for all `t`, with
  `g in {zero,one,id,not}`, contracting both `R` and `RT` and retaining
  `I,L,F,LT`; composite cut profile over the three remaining parties
  `left=(L,LT), bottom=I, top=F`, and exact behavior signature of retained
  entries;
- neighbor gluing: attach a width-1, same-horizon open rectangle with rule
  `N in {0,51,90,170,204}` on the right, using exact horizontal gluing
  (verified equal to direct heterogeneous simulation; also cross-checked
  against `transducer.compose_horizontal` semantics). Compare the combined
  width `w+1` seven-cut rank profile and the exact relation behavior table.

Cross-validation (`run_checks.cross_validate_with_transducer`): relation
maps and seven-cut ranks match the transducer lane on rules
`{1,5,22,90,7,30,102}` at the tested shapes; explicit gluing equals direct
heterogeneous simulation on four multi-cell examples, all exact.

### 2.2 Witness hierarchy (exact certificates)

**(A) Minimal shape `(1,1)`, rules 1 vs 2 — frame witness.**
`data/results.json` `minimal_shape_1_2`: all seven exact cut spectra equal;
all 31 individual-port cut ranks equal; under `E_zero` the composite profile
differs (`left` 3 vs 2, `top` 2 vs 1) and behavior differs for all four
closures. They are related by an explicit party-local basis permutation
(`P_right` swaps basis states 0 and 1, all other parties identity), and
coordinate-frame equivalence is true. Thus the smallest actual rectangle pair
is a local-frame alignment artifact.

**(B) Shape `(1,2)`, rules 22 vs 26 — bundling-robust behavior witness.**
`robust_behavior_22_26`:
- all seven exact Gram spectra equal (ranks `[14,14,2,2,4,14,14]`);
- all 511 individual-port bipartition ranks equal (digest equality; no finer
  port cut rank separates them);
- conventional rule invariants equal: weight 3, full-block image size 8,
  nonlinear, AGL(3,2) representative 7; sorted basis-slice rank multisets
  equal;
- under every closure `E_g` the composite three-cut rank profiles are equal
  but behavior signatures differ (support size 8 each; signature symmetric
  difference 6);
- under every audited neighbor `N in {0,51,90,170,204}` the combined
  seven-cut rank profiles are equal but exact coupled behavior differs on
  24 of 64 inputs;
- an explicit party-local basis permutation on the right wall maps rule 22's
  tensor to rule 26's (`P_right` list in `data/results.json`); coordinate
  frame equivalence is false (so this is not a simple bit-flip/coordinate
  permutation), but the general party-local basis-permutation audit does find
  a non-coordinate permutation. Thus under static party-local free operations
  the two isolated rectangles are the same tensor; their fixed-environment
  behavior difference is alignment of the environment with the right-wall
  basis, not SLOCC separation.

**(C) Shape `(1,2)`, rules 5 vs 6 — composite-cut-profile witness.**
`profile_separating_5_6`:
- all seven exact Gram spectra equal (ranks `[12,12,2,2,4,12,12]`);
- under `E_zero` the composite profile differs (`left` 4 vs 3) and behavior
  differs; under neighbors 0 and 204 the combined seven-cut rank profiles
  differ (`left_wall`, `left_wall+right_wall`, etc.) while neighbor 90 keeps
  the profile equal and still differs in behavior 36/64;
- audit: 122 of 511 individual-port cut ranks already separate these blocks,
  so the `(1,2)` geometric-cut equality is not robust to finer port bundling;
  conventional invariants weight 2, image size 8, nonlinear, AGL
  representative 3 are equal; coordinate-frame equivalence is false, but an
  explicit non-coordinate party-local basis permutation on the right wall
  maps rule 5's tensor to rule 6's. Fixed-context separation is again frame
  alignment under static free operations. Causal Mealy quotient bits for the
  tested task differ (`finalF`: 0 vs 1), illustrating that static cut equality
  does not determine causal memory.

**(D) Shape `(2,1)`, rules 7 vs 11 — rank-equal, non-basis-permutation witness.**
`rank_profile_nonperm_7_11`:
- all seven rational cut **ranks** equal `[4,3,4,4,9,7,4]`, but exact Gram
  spectra differ (specifically on `left_wall+bottom`), so this satisfies only
  the weaker rank declaration;
- composite profiles differ under all four closures (`zero`: bottom 3 vs 4;
  `one/id`: bottom 4 vs 3; `not`: bottom 3 vs 4) and under neighbor 90
  (`left_wall+bottom` 13 vs 12); neighbor behavior differs 16/32 for all five
  neighbors;
- exhaustive party-local **basis-permutation** audit over `S4^4` returns
  false; coordinate frame equivalence false; same weight 3, image size 9,
  nonlinear, same AGL representative 7; sorted slice-rank multisets differ;
- causal quotient bits are the same (2) for the tested Mealy task. Arbitrary
  party-local GL equivalence remains unchecked, so this is a candidate
  non-frame pair under the weaker rank declaration, not a certified SLOCC
  separation.

**(E) Coverage-limited minimality / non-frame negative.**
- Exhaustive exact seven-cut spectrum classes over all 256 rules:
  - `(1,1)`: 18 classes; all 2908 within-class pairs are related by a
    party-local basis permutation (exact `S4×S4×S2×S2` audit; zero
    non-equivalent pairs). No non-frame exact-spectrum witness at the
    smallest shape.
  - `(2,1)`: 53 exact classes; all 596 within-class pairs are related by a
    party-local basis permutation (exact `S4^4` audit; zero non-equivalent
    pairs). No non-frame exact-spectrum witness at this shape either.
  - `(1,2)`: rank-profile classes 23; all-port cut-rank classes 35. Full
    exact seven-cut spectra were not enumerated for all 256 rules (32x32
    Gram polynomials are expensive); the specific witness pairs above were
    verified exactly. All tested exact-spectrum pairs at `(1,2)` again had
    explicit party-local basis-permutation maps, but the audit is not
    exhaustive over all rules at this shape.
- Conclusion: in the searched tiny CA-rectangle domain we did **not** find a
  certified non-frame (SLOCC-invariant) pair with identical declared
  individual cut spectra; the smallest exact-spectrum witnesses are local
  basis-frame alignments. The only certified SLOCC-invariant non-CA witness
  remains the abstract tripartite `T1/T2` pair from lane 8: summaries equal,
  SLOCC classes W vs GHZ (normalized 3-tangle 0 vs 1/2), and gluing to the
  same parity neighbor gives composite `AD`-cut ranks 3 vs 4
  (`composition_nonca_reference`, independently re-checked here). It is not a
  CA rectangle.

### 2.3 Static tensor rank vs causal memory (audited)

- "Individual cut spectra" here are exact flattening ranks/Gram charpolys of
  the static spacetime indicator tensor. They are not causal memory. The
  exact causal-state quotient in `transducer.benchmark` uses task-specific
  state/residual behavior and gives persistent bits
  `ceil(log2 max class count)`.
- Pair 22/26 has equal all-port cut ranks, equal exact seven-cut spectra, and
  equal causal quotient bits on the tested tasks (1 bit for `finalF` and
  `finalT` at `w=1,h=2`, init all, full input alphabet), yet different
  coupled behavior; so static cut equality neither implies nor is implied by
  memory equality.
- Pair 5/6 has equal exact seven-cut spectra but different causal bits for
  `finalF` (0 vs 1) and different fixed-environment behavior; the causal
  difference must be computed from the task, not read off a static cut rank.
- Pair 90/150 has equal exact seven-cut spectra and equal full transfer rank,
  but different linear contextual rank `rank(W T|_U)` (2 vs 1) under fixed
  boundary/observation; a linear transfer-map/observability calculation
  captures the context, whereas static party cuts do not. No bridge claiming
  static tensor rank bounds causal runtime/memory is made.

## 3. Reproduction and artifacts

```bash
python3 -m pytest -q tests/test_contextual_tensor.py
python3 -m experiments.contextual_tensor.run_checks
python3 -m experiments.contextual_tensor.search   # bounded fast summary
# optional full exact spectrum audit for (1,1),(2,1) (about 75 s):
# python3 -m experiments.contextual_tensor.search --full-exact
python3 seed.py
```

Observed in this worktree:
- `pytest -q tests/test_contextual_tensor.py`: 13 passed (about 16 s).
- `run_checks`: 15.6 s, `cross_validation_ok: true`; writes
  `data/results.json` with code SHA-256 hashes and exact certificates.
- `data/search_summary.json` records bounded class counts; exact audit counts
  for `(1,1)`/`(2,1)` were computed by the bounded full-exact enumeration
  during the lane (5 s / 70 s) and are reproducible with `--full-exact`.
  The parent orchestrator cancelled a long rerun of the search after these
  certificates were produced; no numbers here depend on that cancelled rerun.
- Existing open-rectangle/transducer compatibility verified exactly on
  selected rules and gluing splits (`cross_validation`).

## 4. Open risks / limitations

1. **Frame collapse at tiny shapes.** All exact-spectrum-equal pairs checked
   at `(1,1)` and `(2,1)`, and all tested exact-spectrum pairs at `(1,2)`,
   are party-local basis-permutation equivalent. Whether a non-SLOCC-equivalent
   CA rectangle pair exists at a slightly larger shape (e.g. `(2,2)` or
   `(1,3)`) is open; our search does not settle it. Arbitrary party-local GL
   equivalence (beyond basis permutations) was not solved for larger parties.
2. **Limited declared spectra.** Exact Gram spectra were fully enumerated
   only for shapes `(1,1)` and `(2,1)`; at `(1,2)` we verified witness pairs
   exactly and enumerated all individual-port cut **ranks**, not charts for
   all 256 rules. At `(2,2)` only rank profiles were sampled for a few
   witnesses (not part of the final certificates beyond the ones listed).
3. **Tensor preimage cost.** The W-state and arbitrary linear `E` examples
   show that tensor-rank contextual cost depends on the stated preimage
   class/linear-map class; no general tensor price formula is claimed. For a
   local contraction, rank monotonicity is only a lower bound.
4. **Nonlinear contexts.** The GF(2) AND observation is a counterexample to
   extending the linear formula; no general nonlinear contextual rank theory
   is claimed here (lanes 1/2/4/9 cover other models).
5. **Causal memory**. Causal quotients are task- and alphabet-dependent;
   tested values use `init_mode=all` and `input_alphabet={0,1,2,3}` (and
   restricted `{0,2}` in earlier lane checks); they are not claimed universal.
6. **No general price/runtime bound.** Static cut/rank/contextual-rank
   statements are not physical energies, protocols, or CA runtime bounds.
