# Round-17 Wave-1 lane `stabilizer` — stabilizer / graph-state / CSS / linear-code / matroid / perfect (holographic) tensors under matching complete labeled cut spectra

Owner: `round17-stabilizer` · round 17 · lane `stabilizer` · claim prefix `R17STAB-`.
Owned paths: `experiments/round17_stabilizer/`, `tests/test_round17_stabilizer.py`.
Command: `python3 -m experiments.round17_stabilizer.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_stabilizer.py`.

This lane asks whether the complete labeled bipartition spectral profile
`B(T)` of a *stabilizer-type* tensor determines its tensor rank / local orbit /
restriction relations / realization cost, and whether the Round-16 cut-collapse
theorem (proved there only for products of shared labels,
`experiments/round16_separations/notes.md`) extends beyond shared-label
products in declared stabilizer classes.

All arithmetic in the core is exact: integers, `fractions.Fraction`, exact
`GF(2)`/`GF(3)` elimination. No floating point, no randomness, no wall clock, no
sibling-lane imports. Bounded enumerations support proofs and certify finite
witnesses; they never prove an all-`n` statement.

---

## 0. Conventions, fields, labels

**Tensor models** (`data/results.json → definitions`).

* *Linear-code tensor* (binary): `T_C = sum_{x in C} |x>` over `Q`, `C <= GF(2)^n`
  a binary linear code; unnormalized amplitudes `1`; party `i` is bit `i`.
* *Qubit graph-state tensor*: `|G> = sum_x (-1)^{q(x)} |x>` with
  `q(x) = sum_{i<j} Gamma_ij x_i x_j` over `F_2`, `Gamma` the adjacency matrix.
* *Qubit stabilizer tensor*: common eigenvector of `n` independent commuting
  Pauli generators (equal labeled local dimensions `d_i = 2`). *CSS tensors* are
  the subclass whose stabilizer group splits into `X`-type and `Z`-type parts
  (so linear-code tensors are CSS tensors, see Theorem 2).
* *Perfect / AME / holographic tensor*: `n` parties, local dimension `d`, every
  cut `A` with `|A| <= n/2` maximally entangled (`rho_A` flat of full rank
  `d^{|A|}`).
* **`B(T)`** = the *complete labeled bipartition spectral profile*: for every
  labeled nontrivial cut `A` (`empty(A) != A != [n]`) the multiset of eigenvalues
  of `rho_A(T) = Tr_{A^c}|T><T| / <T,T>` with multiplicities, including zeros.
* **`lambda_T(A) := log_q rank(flattening of T across A|A^c)`**, i.e. the
  entanglement entropy in base `q`. `lambda_T(A) = lambda_T(A^c)` always.
* **Preorders / gauges**: `S <= T` iff `S = (tensor_i A_i) T` with arbitrary
  linear maps `A_i` (the repo's static restriction preorder; free operations
  `G_GL`). `G_U` = local unitaries (the gauge in which `B` lives). "SLOCC" =
  restriction with all `A_i` invertible.
* **Restriction monotonicity** (used repeatedly): `S <= T` implies
  `rank(fl_A S) <= rank(fl_A T)` for every cut `A`, and `rank_tensor(S) <=
  rank_tensor(T)`, and `P(S) <= P(T)` for any restriction-monotone price `P`.

**Status labels** (repo convention): *proved* (exact proof here and/or exact
finite certificate), *independently reproduced* (cross-checked by a second
independent method in this lane), *numerically supported* (not used),
*conjectural*, *refuted*.

**Source discipline.** Established literature is separated from this lane's
results in §8; every literature input is cited with URL and exact statement,
and every result that depends on one is marked conditional.

---

## 1. Theorem 1 (flat spectra; `rank_Q = 2^{lambda_M}`)

**Theorem 1.** Let `C <= GF(2)^n` be a binary linear code of dimension `k`, `M`
the binary matroid whose column representation is a generator matrix of `C`
(`r_M(A) = dim proj_A C`, connectivity `lambda_M(A) = r_M(A) + r_M(A^c) - k`).
Then for every nontrivial cut `A`:

1. `rank_Q(flatten_A T_C) = 2^{lambda_M(A)}`;
2. the normalized squared singular values across that cut are **flat**:
   every nonzero one equals `2^{-lambda_M(A)}` with multiplicity
   `2^{lambda_M(A)}`;
3. equivalently `lambda_M(A) = k - s(A) - s(A^c)` where
   `s(A) = dim(C cap F_2^A)` is the dimension of the subcode supported inside `A`.

**Proof.** Rows of the flattening are indexed by `u in F_2^A`; the support of row
`u` is the fibre `R_u = {v : (u,v) in C}`, which is empty when `u not in
proj_A C` and otherwise a coset of `K_V = {v : (0,v) in C}` (dimension `k - a`
with `a = dim proj_A C`). Two nonempty rows agree iff `u - u' in L_U = {u :
(u,0) in C}` (dimension `k - b`, `b = dim proj_A C`), so there are
`2^a / 2^{k-b} = 2^{a+b-k} = 2^{lambda_M(A)}` distinct rows, and they are
indicators of pairwise disjoint cosets, hence linearly independent over `Q`.
The flattening is therefore `M = P D` with `D` a 0/1 incidence matrix of
`2^{lambda}` disjoint equal-size blocks and `P` a multiplicity matrix of rank
`2^{lambda}`, giving squared singular values `|K_V| = 2^{k-a}` before
normalization; dividing by `||T_C||^2 = 2^k` (equivalently by the row
multiplicity `2^{k-b}` in the `r x r` Gram) yields `2^{k-a} 2^{k-b} 2^{-k} =
2^{-(a+b-k)} = 2^{-lambda_M(A)}` with multiplicity `2^{lambda_M(A)}`, trace 1.
Finally `r_M(A) = dim proj_A C = k - s(A^c)` by rank-nullity on the projection
`C -> F_2^{A^c}`, so `lambda_M(A) = k - s(A) - s(A^c)`. ∎

**Exact verification** (`data/results.json → linear_code_cut_spectra`). All
subspaces of `GF(2)^n` are enumerated (`2, 5, 16, 67, 374` for `n = 1..5`).
For every code and every cut the runner checks three exact assertions:
`rank_Q(flatten) == 2^{lambda}`, flatness via the integer identity
`G^2 = c G` on `G = M M^T` (`c = tr(G)/rank(G)`), and
`c / ||T_C||^2 == 1/2^{lambda}` as a `Fraction`.

| n | codes | distinct labeled `lambda` profiles | cut checks | rank mismatches | flat failures |
|---|---|---|---|---|---|
| 2 | 5 | 2 | 10 | 0 | 0 |
| 3 | 16 | 5 | 96 | 0 | 0 |
| 4 | 67 | 18 | 938 | 0 | 0 |
| 5 | 374 | 92 | 5610 | 0 | 0 |

(`n <= 4`: all nontrivial cuts; `n = 5`: one representative per complementary
pair, since the spectra of `A` and `A^c` coincide.) The `n = 4,5` profile counts
`18, 92` reproduce Round-16's independent count of distinct labeled `lambda`
functions over binary codes (`experiments/round16_inverse/notes.md` §3:
`18, 92, 693` for `n = 4,5,6`); Theorem 1 is Round-16's "flat spectrum =
matroid connectivity" identity, restated here in the notation of this lane and
independently reproduced with a second certificate (`G^2 = cG`).

**Consequence 1a (flatness of stabilizer spectra).** Every stabilizer tensor
(qubit or qudit) has flat nonzero bipartition spectra, so for a stabilizer
tensor `B(T)` is *equivalent* to its labeled entropy profile
`(lambda_T(A))_A`: the full spectra add no information beyond the ranks. This
is the phase in which the lane's question becomes purely combinatorial.

---

## 2. Theorem 2 (linear-code tensors are CSS/stabilizer tensors)

**Theorem 2.** For every binary linear code `C <= GF(2)^n`, `T_C` is a stabilizer
state; explicitly the abelian group generated by `X^a` (`a in C`) and `Z^w`
(`w in C^perp`) has order `2^n` and stabilizes `T_C` uniquely. Hence the binary
linear-code tensor class is a subclass of the CSS/stabilizer class.

**Proof.** `Z^w T_C = sum_{x in C} (-1)^{x.w}|x> = T_C` for `w in C^perp`, and
`X^a T_C = sum_{x in C}|x+a> = T_C` for `a in C`. All generators commute since
`a.w = 0`, the group has `2^{n-k} 2^k = 2^n` elements, and `T_C` is the unique
common `+1` eigenvector. ∎

**Exact check.** `is_stabilizer_code_tensor` verifies
`|C| * |C^perp| = 2^n` and generator count `n` for all `67` codes at `n = 4` and
all `16` at `n = 3` (`linear_code_cut_spectra.all_linear_code_tensors_are_stabilizer = true`).

---

## 3. Theorem 3 (qubit stabilizer cut-collapse: `B` determines the LC orbit)

**Theorem 3 (conditional on the two cited literature inputs (L1), (L2)).** Let
`T, S` be `n`-qubit stabilizer tensors (equal labeled local dimensions 2). Then

  `B(T) = B(S)`  `<=>`  `T` and `S` are local-Clifford (LC) equivalent
  `=>`  `T = (tensor_i U_i) S` for local **unitaries** `U_i`.

Consequently, whenever `B(T) = B(S)`:

* identical tensor rank, border rank, subrank-invariants, and all flattening
  ranks/border-flattening ranks;
* identical orbit closures under local invertible maps, and identical
  restriction relations (`T <= S` and `S <= T` are equivalent trivially; every
  restriction-monotone price satisfies `P(T) = P(S)`);
* identical network realization costs (any cost that is a function of the state
  up to local unitaries, e.g. minimal product-term count = tensor rank, minimal
  generator count in the stabilizer formalism, circuit/gate counts modulo local
  unitaries);
* **no** qubit stabilizer / graph-state / CSS / binary-linear-code pair with
  equal `B` and different tensor rank, orbit or price exists, at any `n`.

**Proof chain.**

1. *(Flat spectra and profiles, Theorem 1 / §1.)* For stabilizer `T`, `rho_A(T)`
   is flat, so `B(T)` is equivalent to the labeled profile
   `lambda_T(A)`.
2. *(L1) Graph-state reduction.* Every `n`-qubit stabilizer state is
   LC-equivalent to a graph state `|G>` (Van den Nest–Dehaene–De Moor 2004,
   PRA 69, 022316; see §8). `B` is an `LU` invariant and LC is local unitary,
   so `B(T) = B(|G>)` for any graph state `|G>` in the LC orbit of `T`.
3. *(Cut-rank formula.)* For a graph state, `lambda_{|G>}(A) = rho_G(A) :=
   rank_{F_2} Gamma[A, A^c]`, the **cut-rank** of `G`
   (`stabilizer_symplectic` cross-checks this against the stabilizer-group
   formula `lambda(A) = |A| - dim_F2{stabilizers supported in A}` on all
   `8 + 64 + 1024` labeled graphs for `n = 3,4,5`, `1616 * (2^n - 2)` cut checks,
   0 mismatches). Hence `B(T) = B(S)` iff `rho_G = rho_{G'}` for graph-state
   representatives `G, G'` of the two orbits.
4. *(L2) Cut-rank rigidity (Bouchet).* Two graphs have the same cut-rank
   function iff they are locally equivalent (Bouchet 1991, Combinatorica 11,
   315–329; Bouchet 1993, Discrete Math. 114, 75–86; the one-way preservation
   statement is quoted in Oum's rank-width survey §4.1). Since LC on graphs is
   local Clifford on graph states (L1), `r |-> rho` being injective on LC orbits
   gives: `rho_G = rho_{G'}` implies `T ~_LC S`, hence `T ~_LU S`. ∎

**Status.** *Proved*, conditional on (L1) and (L2); the combinatorial core
(`rho` injective on LC orbits, i.e. the "converse" half of (L2)) is additionally
verified exhaustively for `n <= 6` (§4). Neither (L1) nor (L2) is a new result
of this lane; what is new here is the tensor-geometry consequence that the
Round-16 cut-collapse theorem *extends from products of shared labels to the
entire qubit stabilizer class* with `B` determining the state up to local
unitaries — a strictly stronger conclusion than price collapse, since the
entire local-unitary orbit and all restriction-monotone prices are fixed.

**Strongest objection.** If (L2) had exceptions (graphs with equal cut-rank
functions that are not LC-equivalent), Theorem 3 would fail at those graphs.
This lane's exhaustive `n <= 6` enumeration finds **no** exception: the profile
classes are exactly the LC orbits (`profile_class_equals_lc_orbit = true` for
every `n <= 6`, `46032` graphs in total). Note also that the *labeled* statement
is essential: two graphs that are equal up to a vertex permutation need not have
equal labeled `B` (indeed they differ whenever the permutation is not an LC
symmetry), and this lane's `B` is labeled.

---

## 4. Theorem 4 (exhaustive exact enumeration, `n <= 6`)

`data/results.json → graphs_cutrank_lc`.

| n | labeled graphs | distinct labeled cut-rank profiles | labeled LC orbits | profile class = LC orbit | LC orbits up to isomorphism | connected LC orbits (labeled) | connected, up to isomorphism |
|---|---|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | true | 2 | 1 | 1 |
| 3 | 8 | 5 | 5 | true | 3 | 1 | 1 |
| 4 | 64 | 18 | 18 | true | 6 | 4 | 2 |
| 5 | 1024 | 93 | 93 | true | 11 | 27 | 4 |
| 6 | 32768 | 760 | 760 | true | 26 | 312 | 11 |

* The labeled profile/orbit counts `2, 5, 18, 93, 760` are exactly the number of
  distinct complete labeled spectra `B` attained by `n`-qubit stabilizer
  tensors (`n = 2..6`).
* The connected-graph LC classes up to isomorphism `1, 1, 2, 4, 11` for
  `n = 2..6` reproduce the published graph-state LC classification
  (`1,1,1,2,4,11,26,101,440,3132` for `n = 1..10`; Hein–Eisert–Briegel,
  `quant-ph/0602096` / Hein et al., Phys. Rep. 2006, and the graph-state
  database `codetables.de/larsed/entanglement/`). This is a cross-check of the
  implementation, not a new result.
* Round-16 counted `92` distinct labeled `lambda` profiles at `n = 5` and `693`
  at `n = 6` over **binary linear-code** tensors; here the *stabilizer* counts
  are `93` and `760`. So linear-code tensors realize `92/93` (`n = 5`) and
  `693/760` (`n = 6`) of the stabilizer classes: the linear-code subclass is
  strictly smaller, and even its missing classes cannot host a counterexample
  to Theorem 3.
* **Direct rational verification** (independent of the graph cut-rank formula):
  the explicit state vector `|G>` is built over `Q` and the flattening rank and
  flat eigenvalue are recomputed by exact rational linear algebra:
  `n = 3` all `8` graphs (`24` cut checks), `n = 4` all `64` graphs (`448`),
  `n = 5` every 8th of `1024` (`128` graphs, `1920` checks), `n = 6` every
  2048th of `32768` (`16` graphs, `496` checks): `0` rank mismatches, `0`
  flatness failures. (`n = 5, 6` are deterministic strided samples, not
  exhaustive, because of runtime caps declared in `parameters.caps`.)

---

## 5. Theorem 5 (matroid/code non-identifiability does *not* lift to tensors)

**Theorem 5.** For every `n >= 2`:
`C_rep = <11...1>` (dimension `1`, matroid `U_{1,n}`) and `C_even = {x in
F_2^n : |x| even}` (dimension `n-1`, matroid with `r(A) = |A| - 1`) have

* the *same* labeled connectivity profile `lambda ≡ 1` on every nontrivial cut,
  hence the same complete `B`;
* *different* code dimensions (`1` vs `n-1`) and different matroid rank
  functions (`r_M(A) = 1` vs `r_M(A) = min(|A|, n-1)`);
* yet `(H^{tensor n}) T_{C_even} = 2^{n-1} T_{C_rep}` exactly (`H` the unnormalized
  Hadamard `[[1,1],[1,-1]]`), because `C_even^perp = C_rep` and `H^{tensor n}`
  maps `|C>` to `2^{n/2}` times the sum over the dual code.

So `B` does **not** determine the linear code or its matroid, but the two
tensors are local-**unitary** equivalent: the code-level non-identifiability is
invisible to the tensor-geometry invariants of Theorem 3.

**Exact certificates** (`code_vs_matroid_identifiability`): verified for
`n = 3, 4, 5` with `same_complete_B = true`, `lambda_all_one = true`,
`different_matroid_rank_profile = true`, `proportional = true`, with
`(H^{tensor n}) T_even = 2^{n-1} T_rep` (multipliers `4, 8, 16`).

**Lesson.** Any future "cut-rank determinism" claim on linear codes must be
stated at the level of the *state* (local-unitary orbit), not the matroid.

---

## 6. Perfect / AME / holographic tensors: `B` is information-free

**Theorem 6 (constant `B`).** For fixed `(n, d)` all perfect (AME/holographic)
tensors have the **identical** complete labeled profile: `lambda(A) =
min(|A|, n - |A|)`, flat, with rank `d^{min(|A|, n-|A|)}` on cut `A`. Hence `B`
carries *no* information inside the perfect class at all.

**Theorem 6' (restriction preorder on the perfect class).** If `S <= T` with
`T` perfect and `S` perfect (same labeled local dimensions `d_i`), then every
local map `A_i` in `S = (tensor_i A_i) T` is invertible; hence on the perfect
class the restriction preorder coincides with SLOCC equivalence.

**Proof.** `rank(fl_i S) = d_i = rank(fl_i T)` (perfectness on the singleton cut
`{i}`), and `fl_i S = A_i fl_i T (tensor_{j != i} A_j)^T`; since `fl_i T` has
full row rank `d_i`, `A_i` must be injective, i.e. invertible. ∎

**Consequences (all proved here).**

* No pair of perfect tensors can be separated by `B`, by flattening ranks, by
  border rank *lower* bounds, or by any restriction-monotone quantity that only
  depends on `B`; in particular the `(n,d)` perfect class is a single `B`-class.
* Tensor rank is **not** determined by `B` on this class: `B` gives only the
  lower bound `d^{floor(n/2)}`. For the 5-cycle graph state (perfect, `n=5,d=2`)
  the published bounds are `5 <= rank <= 6` (Schatzki–Ma–Solomonik–Chitambar,
  PRA 110, 032409 (2024), arXiv:2209.06320), strictly above the `B`-bound `4`.
* For `(n,d) = (4,3)` the AME tensor is unique up to local unitaries (PRA 108,
  032412 (2023)), so no `(4,3)` separation exists.
* For `(n,d) = (5,2)` the LU classification has **infinitely many** classes
  (arXiv:2507.02185, 2025), while `B` is constant: `B` does *not* determine the
  local-unitary orbit on perfect tensors, so the natural extension of Theorem 3
  to perfect/holographic tensors is **refuted** (conditional on the cited
  classification).

**Exact certificates in this lane.**

* The 5-qubit code `[[5,1,3]]` logical states `|0_L>, |1_L>` (exact rational
  vectors with 16 terms each, `||·||^2 = 1/16`, disjoint supports, zero
  overlap).
* The exact family `T_c = |0_L> + c |1_L>` for `c in {0, 1, 2, 3, 1/2, -1}`
  (rational, `n = 5`): for **every** `c` the complete labeled `B` is the perfect
  profile with all cuts flat; all six `B` signatures are *identical*
  (`complete_B_identical_for_all_c = true`). Reason (proof): for the 5-qubit
  code state, `Tr_{45}|0_L><1_L| = 0` because `X_L = X^{tensor 5}` has weight 5
  and `rho_{rest}` is a product of maximally mixed marginals, so every `T_c` is
  2-uniform, and 2-uniformity on a 5-party state fixes all cuts: `|A|=1` gives
  `I/2`, `|A|=2` gives `I/4`, complements give the same nonzero spectra.
  (Verified exactly, not merely argued: 6 x 30 = 180 exact cut certificates.)
* The 5-cycle graph state has the same complete `B` as the family
  (`five_cycle_same_B = true`).
* `AME(4,3)`: `T = sum_{i,j in Z3}|i, j, i+j, i+2j>` (integer amplitudes);
  flattening ranks `3^{min(|A|,4-|A|)} = 3, 9, 9, 3, ...` as expected
  (`ame43_flattening_ranks` true); tensor rank **exactly 9** (lower bound from
  the `2|2` flattening rank `9`, upper bound from the 9-term product
  expansion).

Status: Theorems 6 and 6' are *proved*. The statement "`B` does not determine
the LU orbit / SLOCC orbit on the perfect class" is *refuted* (the collapse
extension fails) conditional on the cited `AME(5,2)` LU classification; the
*self-contained* part is: `B` is constant on the perfect class (`c`-family
certificates), while the local-unitary *invariants computable here* fail to
separate the family (§7).

---

## 7. Exact SLOCC / LU invariants on the AME(5,2) family — honest negative

Computed exactly for `c in {0, 1, 2, 3, 1/2}`
(`data/results.json → slocc_invariants`):

| invariant | value (all `c`) |
|---|---|
| `dim L(T) = dim{(A_i) : sum_i (I..A_i..)T = 0}` | 4 |
| `dim LS(T) = dim{(A_i, lambda) : sum_i (I..A_i..)T = lambda T}` | 5 |
| party-projection dims of `LS(T)` (all 5 single-party, all 10 two-party) | 1 and 2 |
| `dim LU-stab(T)` (Hermitian generators; = `dim_R + dim_S`) | 4 (4 + 0) |

`dim L` and `dim LS` (and the projection dimensions of `LS`) are **SLOCC
invariants**; `dim LU-stab` is a **local-unitary invariant**. All of them are
constant along the family: they do **not** separate `T_c` from `T_0`. This is
recorded as a negative result.

*Methodological negative.* A floating-point local-map search
(Powell/Nelder–Mead over `GL(2)^5`) for maps with `(tensor_i A_i) T_0 ~ T_2` was
attempted during exploration and abandoned: it failed to reach zero residual
even for the pair `(T_0, T_1)` whose local-unitary equivalence is *exactly known*
(`T_1` is the logical `|+_L>` state, a stabilizer state with the same cut-rank
profile, hence LC-equivalent to `T_0` by Theorem 3). That search is therefore
uninformative and is **not** used as evidence anywhere.

*Residual open question.* Whether two AME(5,2) states with identical `B` are
incomparable in the restriction preorder is **open**: by Theorem 6',
incomparability is equivalent to SLOCC inequivalence, and the (exactly
computable) invariants above do not decide it. What *is* proved: `B` does not
determine the LU orbit (Theorem 6 plus the cited classification), and no
restriction-monotone price is forced to agree on incomparable pairs.

Also recorded: the low-order LU invariants of the "reduced-state" type are
*provably* blind here — for a perfect tensor every `k`-party marginal with
`k < n/2` is maximally mixed and every `k`-party marginal with `k >= n/2` has
the spectrum of its complement, so all marginal-spectrum (LUR / quantum marginal
spectrum) invariants coincide for the whole class. Any separation must use
genuinely multipartite invariants.

---

## 8. Bounded qudit (`GF(3)`) extension

`data/results.json → qutrit_weighted_graphs`. Weighted graphs on `n` vertices
over `GF(3)` (symmetric zero-diagonal adjacency), labeled cut-rank profile
`rho_G(A) = rank_{F_3} Gamma[A,A^c]`, and the `SL(2,3)^n` orbit of the
graph-state Lagrangian `L = span{ (e_v, Gamma_row_v) } <= F_3^{2n}`:

| n | weighted graphs | distinct labeled profiles | profile determines the `SL(2,3)^n` orbit |
|---|---|---|---|
| 2 | 3 | 2 | true |
| 3 | 27 | 5 | true |
| 4 | 729 | not computed | open (runtime cap) |

So at `n <= 3` (exact, exhaustive) the cut-rank profile determines the local
Clifford orbit for qutrit weighted graph states as well, supporting — not
proving — qudit rigidity. The `n = 4` scan (729 weighted graphs against the
`24^4`-element local Clifford orbit group) was cut by the lane runtime budget;
it is recorded as a bounded gap, not as impossibility.

---

## 9. Literature comparison (exact sources)

| input | statement used | source (URL) | status |
|---|---|---|---|
| L1 | local complementation on graphs = local Clifford action on graph states; every stabilizer state is LC-equivalent to a graph state | Van den Nest, Dehaene, De Moor, "Graphical description of the action of local Clifford transformations on graph states", PRA 69, 022316 (2004), https://arxiv.org/abs/quant-ph/0308151 | established, cited |
| L2 | two graphs have equal cut-rank function iff they are locally equivalent | Bouchet, "An efficient algorithm to recognize locally equivalent graphs", Combinatorica 11 (1991) 315–329, https://doi.org/10.1007/BF01275668 ; Bouchet, "Recognizing locally equivalent graphs", Discrete Math. 114 (1993) 75–86, https://doi.org/10.1016/0012-365X(93)90357-Y ; one-way preservation quoted in Oum, "Rank-width: algorithmic and structural results" §4.1, https://mathsci.kaist.ac.kr/~sangil/pdf/2016survey.pdf (and "Rank-width and vertex-minors", JCTB 95 (2005), https://doi.org/10.1016/j.jctb.2005.03.003) | established, cited; the readable survey states only the preservation direction, so the *converse* used in Theorem 3 is anchored on Bouchet 1991/1993 and additionally verified exhaustively here for `n <= 6` |
| L3 | LC classes of connected `n`-qubit graph states up to isomorphism: `1,1,1,2,4,11,26,101,440,3132` (`n = 1..10`) | Hein, Eisert, Briegel, "Multiparty entanglement in graph states" (quant-ph/0602096, Phys. Rev. A 69, 062311 (2004)); Hein et al., "Entanglement in graph states and its applications" (quant-ph/0602096 / Phys. Rep.); graph-state database https://www.codetables.de/larsed/entanglement/ | established; used only as a cross-check (`1,1,2,4,11` for `n = 2..6` reproduced) |
| L4 | tensor rank bounds for graph states; odd-cycle states satisfy `2^n + 1 <= rank <= 3*2^{n-1}` | Schatzki, Ma, Solomonik, Chitambar, "Tensor rank and other multipartite entanglement measures of graph states", PRA 110, 032409 (2024), https://arxiv.org/abs/2209.06320 | established, cited |
| L5 | `AME(4,3)` unique up to local unitaries | "Absolutely maximally entangled state equivalence and the construction of infinite quantum solutions to the problem of 36 officers of Euler", PRA 108, 032412 (2023), https://journals.aps.org/pra/abstract/10.1103/PhysRevA.108.032412 | established, cited (secondary source; the exact theorem number was not re-verified) |
| L6 | `AME(5,2)` has infinitely many local-unitary classes (every state LU-equivalent to a state in the `((5,2,3))` code, modulo a finite group of transversal gates) | "Classification of four-qubit pure codes and five-qubit absolutely maximally entangled states", https://arxiv.org/abs/2507.02185 (2025) | cited, recent; the refutation in §6 is conditional on it |
| L7 | flat entanglement spectrum of stabilizer states; graph-state cut-rank entropy | standard; used here only as background to Theorem 1 | established |
| L8 | Round-16 flat-spectrum/matroid connectivity identity and linear-code profile counts `18, 92, 693` | `experiments/round16_inverse/notes.md` (Theorems 1, 3, 4) | prior repo result, independently reproduced here |

**Novelty assessment.** The individual ingredients are established. This lane's
narrow contributions are: (i) the *tensor-geometry collapse theorem* for the
whole qubit stabilizer class (Theorem 3: `B` determines the state up to local
unitaries, hence all ranks/orbits/prices) — an extension of the Round-16
cut-collapse theorem beyond shared-label products; (ii) the exact exhaustive
`n <= 6` certification of the profile/orbit correspondence (`46032` labeled
graphs, `0` exceptions) and the resulting `B`-class counts `2, 5, 18, 93, 760`;
(iii) the constant-`B` theorem for perfect tensors plus the exact `T_c` family
and rank certificates; (iv) the exact non-separation result of §7 and the
`GF(3)` bounded table of §8; (v) the code/matroid non-identifiability versus
state-equivalence theorem (Theorem 5). No priority beyond "partially novel" is
claimed.

---

## 10. Negative, bounded and open results (preserved)

1. **No qubit stabilizer counterexample exists** (Theorem 3): the search space
   for "identical complete labeled `B`, different tensor rank/orbit/price" is
   *empty* in the qubit stabilizer, graph-state, CSS and binary-linear-code
   classes, unconditionally given (L1)+(L2). Negative result, sharp.
2. **Code/matroid data is coarser than `B` but the state is finer** (Theorem 5).
3. **`B` does not fix tensor rank** even on the perfect class: `5 <= rank(5-cycle
   graph state) <= 6` versus the `B`-bound `4` (L4).
4. **Exact SLOCC/LU invariants computed here do not separate** the `AME(5,2)`
   family (§7). The floating-point local-map search was unreliable and is
   discarded.
5. **Qutrit `n = 4` scan not completed** (§8): bounded gap.
6. **Theorems 3 relies on cited literature** (L1)+(L2); the combinatorial
   converse is machine-verified only for `n <= 6`.
7. **Missing linear-code classes**: `92/93` (`n = 5`) and `693/760` (`n = 6`)
   stabilizer classes are realized by binary linear-code tensors.

## 11. Open questions

* Q1. Is the restriction preorder (SLOCC) on `AME(5,2)` a single class, or are
  there incomparable pairs with identical `B`? Equivalently, find an exactly
  computable SLOCC invariant that separates `T_0` from `T_2` (e.g. an explicit
  `SL(2)^5`-invariant polynomial with different values).
* Q2. Does an explicit *geometric price* differ on two `AME(5,2)` states with
  identical `B`? (Level-III question; requires a price constructed in the
  `diagonal`/`functionals` lanes.)
* Q3. Complete the `GF(3)` `n = 4` scan and prove qudit cut-rank rigidity via a
  cited generalization of Bouchet's theorem over arbitrary fields (statement and
  theorem number not verified here).
* Q4. Are there non-stabilizer flat-spectrum tensors with identical `B` and
  *different tensor rank* (the cleanest Level-I separation)? The perfect class
  cannot provide it (Theorem 6'); candidates must be non-perfect flat-profile
  tensors at `n >= 4`.
* Q5. Minimal `n` for a non-stabilizer flat-`B` separation: at `n <= 3` the flat
  profiles collapse, using the *cited* three-party normal-form theorem
  (Verstraete-Dehaene-De Moor, PRA 65, 052112 (2002): a three-party state whose
  one-party marginals are all proportional to the identity is local-unitary
  equivalent to a GHZ-type normal form), so the smallest candidate is `n = 4`,
  which this lane does not settle. (This citation was not re-verified here; the
  claim is conditional on it.)
