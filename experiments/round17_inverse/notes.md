# Round-17 Wave-1 lane `inverse` — inverse computational geometry and intrinsic resource lower bounds

Owner `round17-inverse`; claim prefix `R17INV-`; round 17.
Charge: given tensor/boundary data, characterise geometries of networks realising
it at bounded cost and derive lower bounds on spatial dimension, interaction
range, communication volume, circuit depth, spacetime volume, local memory and
tensor-network bond resources, compared rigorously against cut bounds,
treewidth/branchwidth, matroid connectivity, communication complexity and
tensor-network inequalities — with exact small-model theorems/counterexamples
and bridges only inside precisely declared causal/network models.

All arithmetic in this lane is exact (`fractions.Fraction`, packed `GF(2)`,
exact rational simplex/vertex enumeration). No floating point is used. Every
bounded enumeration is a finite certificate only; **no asymptotic or unbounded
statement is inferred from any scan**.

---

## 1. Declared conventions

* **Tensor**: `T in V_1 (x) ... (x) V_n` over a declared field `F`, declared leg
  order and local dimensions `d_i`; sparse rational representation.
* **Flattening rank**: `rank_A(T) = rank_F(T_{(A)|(A^c)})`, rows indexed by
  `A`-words in increasing leg order, columns by `A^c`-words
  (`rank_emptyset(T) = rank_[n](T) = 1` for `T != 0`).
* **Spectral profile** `B(T)`: for every `emptyset != A ⊊ [n]`, the labeled
  multiset of eigenvalues of `rho_A(T) = Tr_{A^c}|T><T| / <T,T|T>` with
  multiplicities and zero eigenvalues (so the full multiset, not only the
  nonzero spectrum).
* **Bond network** `N = (G = (W,E), D : E -> Z_{>=1}, beta, {T_v})`: graph,
  bond dimensions `D_e`, party `i` attached to a vertex `beta(i)` (one leg of
  dimension `d_i` each), arbitrary vertex tensors, realised tensor = exact
  contraction over all bond indices. Cost coordinates are kept separate:
  max bond `max_e D_e`; total bond bits `sum_e log_2 D_e`; graph size
  (`|E|`, `|W|`); tensor rank `R(T)`; circuit depth `tau`.
* **Restriction preorder**: `S <= T` iff `S = (tensor of local linear maps) T`.
* **Bus (hyperedge / broadcast) model**: one hyperedge shared by all parties
  of dimension `D`; the realised tensors are exactly the `D`-term product sums
  `T = sum_{a<=D} (x)_i v_i^{(a)}`, so the minimal bus dimension is the tensor
  rank `R(T)`.
* **Circuit model C(n,q,tau,R)**: `n` sites on a line, local dimension `q`,
  product input state, `tau` layers; each layer is a matching of two-site gates
  `{i,j}` with interaction range `|i-j| <= R`; the boundary tensor is the final
  state. **Causal statements are made only inside this declared model** and are
  never identified with static restriction obstructions.

Field usage: `Q` for amplitudes, flattening ranks, constructions and LPs;
`GF(2)` for Boolean codes, matroid connectivity and the 4-party profile scan.

---

## 2. Theorem 1 (network cut bound)

**Statement.** Let `N` be a bond network realising `T` with bond dimensions
`D_e`, and let `S ⊆ W` be a vertex subset with party set
`A(S) = {i : beta(i) in S}`. Then

```
rank_{A(S)}(T) <= prod_{e in delta(S)} D_e ,
```

where `delta(S)` is the set of bond edges with exactly one endpoint in `S`.
Equivalently, with `x_e = log_2 D_e`,
`sum_{e in delta(S)} x_e >= log_2 rank_{A(S)}(T)`.

**Proof.** Contract the network: `T = sum_{f} (x)_{v in S} T_v[f|_S] (x)
(x)_{v notin S} T_v[f|_{W\S}]`, where `f` runs over all assignments of bond
indices and `f|_S` denotes the restriction of `f` to bonds incident to `S`.
Split the sum over assignments to the cut bonds `delta(S)`: two assignments
that agree on `delta(S)` give the same pair of "left"/"right" tensors, and
different cut assignments give linearly independent... more precisely, the
sum has exactly `prod_{e in delta(S)} D_e` distinct summands of the form
`L_f (x) R_f` with `L_f in (x)_{i in A(S)} V_i` and
`R_f in (x)_{i notin A(S)} V_i`. Hence `T_{A(S)|A(S)^c}` is a sum of
`prod_{e in delta(S)} D_e` rank-one matrices, so its rank is at most that
number. ∎

Remarks. (i) The argument needs no hypothesis on the vertex tensors, on
`G` connectivity, or on the field. (ii) It is the standard
"Schmidt rank <= product of cut bond dimensions" fact
(Schmidt rank across a cut is bounded by the number of index values across any
cut of the network; e.g. MPS lecture notes, Fawzi Lecture 5, and
Shi–Duan–Vidal PRA 74, 022320 (2006) for tree networks); the proof is included
for self-containment. (iii) For disconnected `S` the cut can contain several
bonds; the bound still holds, and such cuts give the non-trivial LP constraints
used in §3.

**Certificates** (`results.json: network_cut_bound`): 8 declared shapes
(party path P4, star K_{1,4}, cycle C4, K4, double star, triangle with bond
dim 3, 2x3 grid, ring C6), 8 random rational networks each: 1132 cut checks,
**0 violations**; 6 tight cuts, all on tree shapes (party path 2, star 4; the
4-party double star 0 — its internal cut is rarely tight for random tensors),
0 on cyclic shapes (cycle, complete, 2x3 grid, ring) — consistent with the exact
attainability theorems of §4.

---

## 3. Theorem 2 (cut-LP lower bounds) and exact layout optima

**Statement.** Fix a graph `G` with party placement `beta` and let `L_A` be
integers with `L_A <= log_2 rank_A(T)` (e.g. `L_A = lambda_M(A)` for code
tensors, §7). Every realisation of `T` on `(G, beta)` with bond exponents
`x_e = log_2 D_e >= 0` satisfies `sum_{e in delta(S)} x_e >= L_{A(S)}` for
every vertex subset `S`. Consequently

* `max_e x_e >= max_S L_{A(S)} / |delta(S)|`,
* `sum_e x_e >= LP*  := min { sum_e x_e : x >= 0, x(delta(S)) >= L_{A(S)} }`,
* for any nonnegative dual weights `y_S`: `sum_e x_e >= (sum_S y_S L_{A(S)}) / max_e (sum_{S ∋ e} y_S)`.

**Proof.** First two: Theorem 1 plus nonnegativity (`sum_{delta(S)} x_e <=
|delta(S)| max_e x_e`). Third: weak duality —
`sum_S y_S L_{A(S)} <= sum_S y_S sum_{e in delta(S)} x_e = sum_e x_e (sum_{S ∋ e} y_S) <=
(sum_e x_e) max_e (sum_{S ∋ e} y_S)`. ∎

The LP is solved exactly (`Fraction` simplex with Bland's rule on the dual
packing LP `max b.y, A^T y <= c`), and each optimum is self-certified by a
primal vertex `x` and dual weights `y` with `A x >= b, x >= 0`, `A^T y <= c,
y >= 0`, `c.x = b.y = LP*`; for small instances the vertex-enumeration solver
in `lp_min` (independent code path) returns the same optimum.

**Exact optima** (total bond bits `LP*`, max-bond exponent `LP*_max`;
`results.json: cut_lp_bounds`):

| tensor | party_path | star | cycle | complete | 2x3 grid | ring | double star |
|---|---|---|---|---|---|---|---|
| `rep4` code tensor (all cuts 1 bit) | 3 (max 1) | 4 (1) | 2 (1/2) | 2 (1/3) | – | – | – |
| `even4` code tensor (all cuts 1 bit) | 3 (1) | 4 (1) | 2 (1/2) | 2 (1/3) | – | – | – |
| mixed profile `(2,2,1,2,4,4,2)` | 2 (1) | 4 (1) | 2 (1) | 2 (1/2) | – | – | – |
| `code6_a` `[6,3]` (lambda in {1,2,3}) | 8 (2) | 6 (1) | – | – | 6 (1) | 8 (3/2) | 8 (2) |
| `rep6` = GHZ_6 (all cuts 1 bit) | 5 (1) | 6 (1) | – | – | 3 (1/2) | 3 (1/2) | 7 (1) |

Reading. (a) For the **path** the LP value coincides with the exact attainable
cost of §4 (e.g. `code6_a`: 8 = 1+2+2+2+1 prefix bits in the natural order,
and the subset DP of §7 shows 8 is optimal over all 720 orderings; `rep6`: 5).
(b) For the **star** the LP value coincides with the exact star cost
`sum_i lambda({i})` (`code6_a`: 6 = 1+1+1+1+1+1). (c) For **cyclic** shapes
(cycle, complete, grid, ring) the LP values are certified **lower bounds only**:
no achievability theorem for interaction graphs with cycles is proved here (§10).

---

## 4. Theorems 3–5 (exact attainability on tree geometries)

**Theorem 3 (path exactness).** Fix a party order `pi = (p_1,...,p_n)` and let
`r_k = rank_{p_1..p_k}(T)` (`1 <= k <= n-1`). Then `T` has an exact MPS in the
order `pi` with bond dimensions exactly `r_1,...,r_{n-1}`; and every exact MPS
in that order has bond `D_k >= r_k`. Hence the minimal exact bond dimensions
for that fixed geometry are exactly `(r_k)`.

*Proof.* Lower bound: Theorem 1 applied to the vertex cut separating
`{1..k}` from the rest (a single bond). Upper bound (construction, the
"left-nested row-space factorization", executed exactly in `build_mps`):
put `T^{(0)} = T`. At step `k`, `T^{(k)}` is a tensor on
`(bond_{k-1}, party_{k+1},...,party_n)` (with `bond_0` trivial); flatten it at
the pair `(bond, party)` coordinate: the matrix `M` has `r_k` independent rows
and rank `r_k` (the bond index space maps injectively into the prefix space, so
this rank equals `rank_{prefix}(T)`); RREF in the form `M = E^{-1} R` with the
first `r_k` rows of `R` a basis of the row space yields the site tensor
`A_k[bond_{k-1}][party_k][a] = (E^{-1})[bond_{k-1},party_k][a]` and the new
residual `T^{(k+1)}[a, rest] = R[a][rest]`. At the end the last site absorbs
the remaining `2`-leg factor. Every step is an exact identity
`T^{(k)} = sum_a A_k[...][a] T^{(k+1)}[a,...]`, hence the contraction of the
site tensors is exactly `T`. ∎

*Corollary 3a.* The optimal-layout 1D chain cost
`M_1(T) = min_pi sum_{k=1}^{n-1} log_2 rank_{p_1..p_k}(T)` is a **function of
the labeled rank profile**, computed exactly by subset DP
(`chain_memory_min`, verified against exhaustive permutations for `n <= 6`).

*Corollary 3b (layout optimisation).* Every prefix of an ordering is a
bipartition, so `min_pi max_k rank_{prefix_k}(T) <= max_A rank_A(T)`, and the
inequality can be **strict** (§11.1: `code6_a` gives 2 bits vs `lambda_max = 3`).
Hence both the **max-bond** cost and the **total (memory)** cost of a 1D chain
depend on the party placement, and both are functions of the labeled rank
profile. The quantity `min_pi max_k log_2 rank_{prefix_k}` is the tensor
analogue of the minimum trellis state complexity / matroid pathwidth of
Kashyap (arXiv:0705.1384), which is NP-hard to compute.

**Theorem 4 (star exactness).** For the star geometry (one internal vertex,
one bond per party) the minimal exact bond dimensions are exactly
`r_i = rank_i(T)`, simultaneously attained.

*Proof.* Lower bound: Theorem 1 with `S = {party i}`-side
`delta(S) = {e_i}`. Upper bound: choose for each `i` a basis of
`C_i = colspace(T_{(i)|(i^c)}) ⊆ V_i`; then `T in C_i (x) V_{≠i}` for every
`i`, and in a product basis adapted to the `C_i`,
`T in ∩_i (C_i (x) V_{≠i}) = (x)_i C_i`. Expanding `T` in those bases and
using the dual functionals `D_i` with `D_i B_i^T = I_{r_i}` gives
`T = sum_{a} X[a] (x)_i B_i[a_i]` with `X[a] = (x)_i D_i[a_i] (T)` — the
claimed network. ∎

**Theorem 5 (double-star exactness, 4 parties).** For the double star
(leaves 0,1 at `u`, leaves 2,3 at `w`, bond `u-w`) the minimal exact bond
dimensions are `rank_i(T)` on the four leaf bonds and `rank_{01|23}(T)` on the
internal bond, simultaneously attained.

*Proof.* Lower bounds: Theorem 1. Upper bound: expand `T` in the product basis
of the `C_i` (as in Theorem 4) and rank-factorise the resulting
`(r_0 r_1) x (r_2 r_3)` matrix `X_{(i_0 i_1),(i_2 i_3)} = sum_{a<=r} M_{.,a} N_{.,a}`
with `r = rank X = rank_{01|23}(T)`; then `u`'s tensor is `M`, `w`'s is `N`,
leaf tensors are the basis inclusions. ∎

**Certificates** (`results.json: exact_geometries`): 9 declared tensors over `Q`
(`ghz3`, `w3`, `delta4`, `m2_grouped`, two 4-party code tensors, two random
rational 4-party tensors, one 6-party code tensor); **18/18** path
certificates (natural and reversed orders) with exact contraction equality and
bond dims equal to the prefix ranks; **9/9** star certificates; **4/4**
double-star certificates.

**Negative/scope finding.** The general statement "for *every* tree geometry
the cut bound is exactly attained" is *not* proved in this lane. It is
consistent with, and in the literature follows from, the canonical form for
tree tensor networks (Shi–Duan–Vidal, PRA 74, 022320 (2006),
arXiv:quant-ph/0511070, where the canonical bond dimension on a tree edge is
the Schmidt rank / reduced-state rank of the edge's bipartition). We prove it
here only for paths, stars and the 4-party double star and verify the
constructions exactly. This is recorded as an explicit gap (no claim row of this
lane asserts the general tree case; §11.3).

---

## 5. Theorem 6 (communication costs: bus and two-party)

**Theorem 6a (two-party exact one-way preparation cost).** Model: Alice and
Bob start from a product state, Alice applies a local map and sends `c`
classical bits, then both prepare local states (Bob conditioned on the
message). The exact cost for a bipartite tensor of Schmidt rank `r` is
`ceil(log_2 r)` bits.

*Proof.* Lower: the final state is one of at most `2^c` product states, so
`r <= 2^c`. Upper: `ceil(log_2 r)` bits let Alice announce the Schmidt index
`i in [r]`, and both prepare `|a_i>`, `|b_i>` from the (pre-agreed) Schmidt
decomposition. ∎

**Theorem 6b (bus / broadcast cost).** Model: a coordinator broadcasts one
message `m in [D]` to all parties, each party then outputs a local vector. The
realisable tensors are exactly `T = sum_{a<=D} (x)_i v_i^{(a)}`, so the exact
minimal dimension is `D = R(T)` (tensor rank) and the exact cost is
`ceil(log_2 R(T))` bits. ∎

Consequence: the two-party one-way cost is a function of `B(T)`
(`ceil(log_2 rank)`), while the bus cost is **not** (§6). In the bus model the
cut bound only gives `D >= max_A rank_A(T)`, i.e. `ceil(log_2 max_A rank_A)`
bits — a strictly weaker bound (§5.1).

**Certificates** (`communication_costs`): two-party table `r = 1..8` with exact
`ceil(log_2 r)` (`0,1,2,2,3,3,3,3`); bus table: `ghz3` 1 bit (tight), `w3`
2 bits vs cut bound 1 bit, `delta4` 2 bits (tight), `m2_grouped` 3 bits vs cut
bound 2 bits.

### 5.1 Theorem 7 (the cut bound is not tight): `W_3`

`W_3 = |100> + |010> + |001>`: all three party-cut ranks are 2, so
`max_A rank_A(W_3) = 2`; yet `R(W_3) = 3`.

*Upper bound.* The support gives a 3-term product decomposition.

*Lower bound (self-contained).* Party-0 slices of `W_3` are
`S_0 = [[0,1],[1,0]]` (rank 2) and `S_1 = [[1,0],[0,0]]` (rank 1). Suppose
`W_3 = u_0 (x) M + u'_0 (x) M'` with `M = v (x) w`, `M' = v' (x) w'` rank-one
matrices. From `rank S_0 = 2` we get that `M, M'` are linearly independent and
both `u_0, u'_0 != 0`. Then `S_1 = u_1 M + u'_1 M'` has rank 1, forcing one of
`u_1, u'_1` to vanish; WLOG `u_1 = 0`, so `S_1 = u'_1 M'` has rank 1 and
`M' = alpha E_00`. Then `u_0 M = S_0 - u'_0 alpha E_00` is, up to scale,
`[[-a, 1],[1, 0]]` whose determinant is `-1 != 0`, contradicting `rank M = 1`.
∎

Exhaustive finite-field cross-checks (`w3_rank2_obstruction_gf`): over `GF(2)`
(720 rank-<=2 tensors examined) and `GF(3)` (11 016) no rank-2 decomposition of
`W_3` exists. (The algebraic proof above covers every field, so these are
redundant bounded confirmations.)

**Consequence (honest framing).** Static cut data (hence `B(T)`, and any
cut-collapse argument) **cannot** certify the bus cost: `max_A rank_A` is a
function of the rank profile, `R(T)` is not. Contrast: the cut bound *is* tight
for `GHZ_3` (`R = 2 = max_A rank_A`) and for `Delta_4` (`R = 4 = max_A rank_A`).

---

## 6. Theorem 8 (isospectral tensors with different intrinsic resource)

Let `Delta_4 = sum_{i=0}^{3} |iii>` (3-party diagonal, local dims 4) and
`M_2 = sum_{i,j,k in {0,1}} |ij> (x) |jk> (x) |ki>` (the 2x2 matrix
multiplication tensor regrouped as the triangle `A=(i,j)`, `B=(j,k)`,
`C=(k,i)`, local dims 4).

**Statement.** `B(Delta_4) = B(M_2)` — identical complete **labeled**
bipartition spectra for all six ordered nontrivial cuts, including
multiplicities and zero eigenvalues (every cut: nonzero spectrum `1/4` with
multiplicity 4, rank 4, sum 1; single-party cuts live on a 4-dimensional side
with no zero eigenvalues, two-party cuts on a 16-dimensional side with 12 zero
eigenvalues) — while

* `R(Delta_4) = 4 < 5 <= R(M_2)` (classical exact value `R(M_2) = 7`:
  Winograd 1971 algorithm for `<= 7`, border-rank
  `>= 7` from Landsberg, arXiv:math/0407224, so `R >= 7`);
* hence `M_2 <= Delta_4` fails (rank monotonicity under restriction);
* hence the bus/broadcast costs differ: `2` bits vs `3` bits, while the
  cut-derived bound is `2` bits for both.

**Proof of `R(M_2) >= 5` (self-contained, exact).** Party-`A` slices of `M_2`
are, after grouping `B`-rows by `k` and `C`-columns by `k`, of the form
`P diag(c, c) P^T` with `c in Q^{2x2}` free (verified symbolically: the general
linear combination of the four slices has exactly 8 nonzero entries at
`(row (j,k), col (k,i))` with value `c_{ij}`, in two identical 2x2 blocks).
Hence every slice has even rank (`0, 2, 4`), `dim S_A(M_2) = 4`, and the slice
space contains **no** nonzero rank-one matrix. If `M_2 = sum_{a<=R} u_a (x) v_a (x) w_a`
then `S_A(M_2) ⊆ span{v_a (x) w_a}`, so `R >= dim S_A(M_2) = 4`; if `R = 4` the
four rank-one matrices would form a basis of `S_A(M_2)` and lie in it, a
contradiction. Hence `R >= 5`; `R(Delta_4) = 4` by the 4-term expansion and the
flattening bound. ∎

**Provenance / novelty honesty.** The pair `(Delta_4, M_2)` and the slice-space
bound `R(M_2) >= 5` are *Round-16 results*
(`R16INV-10`, `R16INV-11`, `experiments/round16_invariants/notes.md` Lemma E and
§5.1). What this lane adds is (i) exact verification of the **complete labeled**
spectral equality under Round-17 conventions (all six ordered cuts, zero
eigenvalues and multiplicities included, with the diagonal-source flags and the
pure-state complement symmetry made explicit) and (ii) the **inverse-resource
corollary** in the bus/broadcast model: an exact 2-bit vs 3-bit resource
separation between two tensors with identical complete bipartition spectra,
together with the observation that the cut-derived bound cannot see it. No new
independent claim of novelty is made for the pair itself; the resource
corollary is new to this lane.

*Caveat retained.* This is a separation for the **bus/product-sum resource**
and for the restriction order; it is not a separation of any Euclidean/geometric
price and it is not an asymptotic statement.

---

## 7. Matroid connectivity vs cut ranks (code-tensor catalogue)

**Theorem 9 (recertified Round-16 identity).** For a binary linear code
`C <= GF(2)^n` and `T_C = sum_{x in C} |x>` over `Q`,
`rank_U(T_C) = 2^{lambda_M(U)}` with
`lambda_M(U) = r_M(U) + r_M(U^c) - r_M(E)` the matroid connectivity function.

**Certificates** (`matroid_catalogue`): 8 declared codes (`rep4`, `even4`,
`span{1100,1010}`, a cycle-edge code, `rep6`, `code6_a` `[6,3]`, the `[7,4]`
Hamming parity-check code and its `[7,3]` simplex dual — dimensions and minimum
distances 4/3, 3/4 verified by exhaustive word enumeration), **432 cut
identities, 0 violations**. The Hamming code's minimum distance 3 and the
simplex code's 4 are verified, justifying the names.

For the same codes, exact structural quantities:

| code | n | dim | d_min | lambda_max | min_pi max_k lambda(prefix) | min_pi sum_k lambda(prefix) |
|---|---|---|---|---|---|---|
| `rep4` | 4 | 1 | 4 | 1 | 1 | 3 |
| `even4` | 4 | 3 | 2 | 1 | 1 | 3 |
| `span{1100,1010}` | 4 | 2 | 2 | 1 | 1 | 2 |
| `cycle_edge_code4` | 4 | 3 | 2 | 1 | 1 | 3 |
| `rep6` | 6 | 1 | 6 | 1 | 1 | 5 |
| `code6_a` | 6 | 3 | 3 | 3 | 2 (!) | 8 |
| `hamming74` | 7 | 4 | 3 | 3 | – | 11 |
| `simplex73` | 7 | 3 | 4 | 3 | – | 11 |

The `code6_a` row is a genuine finding, not an identity: `max_U lambda(U) = 3`
but `min_pi max_k lambda(prefix_k) = 2`, i.e. **optimising the party placement
on a 1D chain reduces the required max-bond exponent strictly below the
max-over-all-bipartitions cut bound**. By Theorem 3 the value `2` is exactly
attained (the canonical MPS of the natural ordering has bond exponents
`(1,2,2,2,1)`) and by Theorem 1 no layout can do better than the minimum over
layouts, so
`min_layout max_e log_2 D_e = 2 < 3 = log_2 max_A rank_A(T)`. The naive
expectation `min_pi max_k lambda(prefix_k) = max_U lambda(U)` is therefore
**refuted** (it confuses "some ordering attains `max_U lambda`", which is true,
with "every ordering has max-prefix `>= max_U lambda`", which is false: the
arg-maximising set need not be a prefix and the natural ordering has all
prefix values `<= 2`). This is exactly why the quantity is the nontrivial
matroid pathwidth / minimum trellis state complexity of the literature
(NP-hard to compute, Kashyap arXiv:0705.1384).

---

## 8. Theorem 10 (geometry ranking: the optimal topology depends on the tensor)

Exact achievable costs (both theorems exact, no relaxation) for the same tensor
across geometries (`results.json: geometry_gap`):

| tensor | exact path cost (min over all orderings) | exact star cost | cheaper |
|---|---|---|---|
| `code6_a` (6-party, dims 2) | **8** bits (order 0,1,2,3,4,5 or reverse) | **6** bits | star, by 2 bits |
| `rep6` = GHZ_6 | **5** bits | **6** bits | path, by 1 bit |
| `Delta_4` (3-party, dims 4) | **4** bits | **6** bits | path, by 2 bits |
| `M_2` grouped | **4** bits | **6** bits | path, by 2 bits |

Reading: in the declared bond-network model with unbounded vertex degree the
branching star geometry is exactly 2 bond bits cheaper than any 1D chain for
`code6_a`, while for GHZ-type and diagonal/matrix-multiplication tensors every
1D chain is cheaper. Hence "spatial dimension"/branching is a genuine cost
coordinate (not a reparametrisation of the cut data), and the optimal geometry
is tensor dependent. Both costs are functions of the labeled rank profile
(Theorem 3, Theorem 4) so this is a *positive* inverse-geometry statement (the
geometry ranking is computed from cut data), not a separation.

---

## 9. Theorem 11 (range–depth trade-off in the declared circuit model)

**Statement.** In the declared model `C(n,q,tau,R)` (§1), for every prefix cut
`A|A^c` of the sites,

```
rank_A(T) <= q^{2 R tau},   i.e.   tau >= ceil( log_q rank_A(T) / (2 R) ).
```

**Proof.** The produced state's flattening across the cut is obtained by
contracting the circuit; take a spacetime cut separating the `A`-legs from the
`A^c`-legs. Each layer contributes at most `R` gates that span the spatial cut,
because a layer is a matching and a spanning gate `{i,j}` with `i <= cut < j`,
`|i-j| <= R` uses a distinct site among the `R` sites at distance `< R` on the
near side. Each spanning gate contributes at most 2 wires (its two past legs) to
the spacetime cut, and each wire has bond dimension `q`. Theorem 1 applied to
this spacetime network gives `rank <= q^{#wires crossing} <= q^{2R tau}`. ∎

**Certificates.** Exhaustive matching enumeration for `3 <= n <= 8`,
`R in {1,2,3}` (18 configurations): the maximum number of gates crossing any
cut in one layer never exceeds `R` (0 violations). Depth lower bounds: for
`code6_a` (`max_A log_2 rank_A = 3`): `R = 1 => tau >= 2` (spacetime volume
`>= 12`), `R = 2 => tau >= 1` (volume `>= 6`); for `rep6` `tau >= 1` for both.

**Caveats (declared, not optional).** (i) This is a statement about circuit
depth **inside this causal model**; it is not a restriction-preorder statement
and says nothing about static restriction obstructions. (ii) It fails for
depth-1 circuits with unbounded range or unbounded local dimension (e.g. a
`2^((n/2))`-dimensional gate can prepare any state in one layer), so the model
declaration (range bound, two-site gates, bounded local dimension) is essential.
(iii) The factor `2R` is a conservative per-layer capacity bound, not a tight
constant for specific gate sets.

---

## 10. What the complete bipartition spectrum determines (and what it does not)

| resource | determined by `B(T)`? | evidence |
|---|---|---|
| all labeled flattening ranks `rank_A(T)` | **yes** | `rank_A(T)` = number of nonzero eigenvalues of `rho_A(T)` |
| exact bond dims for a fixed-order 1D chain | **yes** | Theorem 3 (certified) |
| optimal 1D layout max-bond exponent `min_pi max_k log_2 rank(prefix_k)` | **yes** | Theorem 3 + exhaustive search; strictly below `max_A log_2 rank_A` for `code6_a` (2 vs 3) |
| exact bond dims for the star | **yes** | Theorem 4 (certified) |
| exact bond dims for the 4-party double star | **yes** | Theorem 5 (certified) |
| optimal 1D chain memory `min_pi sum_k log_2 rank(prefix_k)` | **yes** | subset DP (certified) |
| cut-LP bounds for a declared layout | **yes** | LP data are ranks (certified) |
| two-party one-way preparation cost | **yes** | Theorem 6a |
| tensor rank `R(T)` | **no** | `Delta_4` vs `M_2` (Theorem 8) |
| bus/broadcast cost `ceil(log_2 R(T))` | **no** | 2 vs 3 bits (Theorem 8) |
| restriction order | **no** | `M_2 <= Delta_4` fails while `B` equal |
| exact minimum on cyclic / 2D-grid layouts | **open** | LP bound only (§3) |
| exact minimum circuit depth for a declared gate set | **open** | range-depth bound only (§9) |

---

## 11. Negative results, obstructions and honest gaps

### 11.1 Refuted expectation: the layout optimisation of the max bond is *not* trivial

An initial expectation of this lane was `min_pi max_k lambda(prefix_k) =
max_U lambda(U)` for symmetric `lambda`, which would have made the max-bond
path cost layout independent. **This is false** and is refuted by the exact
`code6_a` computation: `max_U lambda = 3` (attained, e.g., at the set
`{0,2,3}`) while the natural ordering `(0,1,2,3,4,5)` has prefix values
`(1,2,2,2,1)`, so `min_pi max_k lambda(prefix_k) = 2 < 3`. The error in the
attempted proof was to conclude equality from "the ordering that puts an
arg-maximising set first attains `max_U lambda`"; that only gives
`min <= max_U lambda`. The corrected statement is

* `min_layout max_e log_2 D_e = min_pi max_k log_2 rank_{prefix_k}(T) <= log_2 max_A rank_A(T)`,
  with equality refuted in general and **strict** for `code6_a` (2 vs 3 bits);
* the value is exactly attained for the optimising layout (Theorem 3) and is a
  function of the labeled rank profile;
* the computation is nontrivial (exhaustive `n!` search for `n <= 6`).

No claim of this lane depends on the refuted expectation; the refutation is
preserved as a negative finding.

### 11.2 Submodularity is normalisation dependent

* In the **rank normalisation** `f(A) = rank_A(T)` with `f(emptyset) = f([n]) = 1`,
  submodularity `f(A) + f(B) >= f(A cup B) + f(A cap B)` **fails**:
  9 of the 25 distinct labeled `GF(2)` profiles realised by 4-party dim-2
  binary tensors (exhaustive scan of all 65 535 nonzero tensors), and 198 of
  400 sampled `Q` tensors (`0/1` entries). First `GF(2)` counterexample:
  profile `(2,2,1,2,4,4,2)` on the canonical cuts `{1},{2},{3},{4},{5},{6},{7}`
  with violating pair `A={0}`, `B={1}`: `2+2 < 4+1`.
* **Every** violation found in the scans has `A cap B = emptyset` or
  `A cup B = [n]`: the failure is exactly the value `f(emptyset) = 1` versus
  `f(singleton) >= 2`. Subtracting the constant (`h(A) = f(A) - 1`) does not
  change submodularity, so the failure is genuine for the rank function but is
  confined to the boundary pairs.
* In the **log normalisation** `g(A) = log_2 rank_A(T)` (`g(emptyset) = 0`, the
  same normalisation in which matroid connectivity `lambda` is symmetric,
  normalised and submodular — verified on all 18 labeled `lambda` functions at
  `n = 4`), **no** violation was found: 0 of 18 power-of-two profiles in the
  exhaustive `n = 4` `GF(2)` scan, 0 of 52 power-of-two `Q` samples, and 0 of
  2 653 power-of-two tensors in a 4 000-sample `n = 5, GF(2)` scan (declared
  seed 4242).

**Honest status**: rank-normalised submodularity fails (proved, with explicit
counterexamples); log-normalised submodularity of general-tensor cut ranks has
**no counterexample in bounded scans** and **no proof** — it is left open.
The consequence for cut-collapse-style arguments is therefore: arguments that
use submodularity of the cut function have to fix the normalisation and, in the
rank normalisation, cannot be applied to general tensors.

### 11.3 Open problems

1. **Cyclic / 2D achievability.** The cut-LP bounds of §3 for cycle, complete,
   grid and ring layouts are certified lower bounds; whether they are attained
   is open. Concretely (conjectural): for `code6_a` the 2x3 grid LP optimum of
   6 bond bits is attained by an exact bond network on the 2x3 grid.
2. **General tree achievability** beyond paths/stars/4-party double star
   (literature: canonical forms, Shi–Duan–Vidal 2006; not reproved here).
3. **Log-normalised submodularity** of cut ranks in general (§11.2).
4. **Isospectral pairs with equal tensor rank** but different restriction order,
   or with a larger bus-cost gap; and the **asymptotic** version (tensor powers,
   asymptotic rank/subrank) of the bus separation — nothing asymptotic is
   claimed here.
5. **Tighter per-layer capacity constants** in the circuit model for specific
   gate sets (and 2D lattices: the analogue of `2R` per layer is an
   isoperimetric slab count, not computed here).
6. **Treewidth/branchwidth comparisons.** The lane compares against (a) cut
   bounds via Theorem 1/2, (b) matroid connectivity via the code-tensor
   identity, (c) communication complexity via Theorems 6a/6b, (d) tensor-network
   inequalities (submultiplicativity of flattening ranks across cuts, cut
   product bounds). It does **not** prove new theorems relating the minimal
   exact bond cost to graph treewidth/branchwidth of the interaction graph:
   for trees the cut bound is attained (so treewidth plays no role there), and
   for cyclic graphs only the LP lower bound is available. The matroid
   connectivity function `lambda_M` used here is *not* the graph branchwidth of
   an underlying graph (for a forest graphic matroid `lambda` vanishes
   identically); this mismatch is documented so that no false identification
   with graph treewidth/branchwidth is made.

---

## 12. Literature (exact pointers; used only as context, not reproved)

* R. Dougherty, C. Freiling, K. Zeger, "The Vámos Network", WiOpt 2006,
  doi:10.1109/wiopt.2006.1666511; "Insufficiency of Linear Coding in Network
  Information Flow", IEEE Trans. Inform. Theory 51(8) (2005),
  doi:10.1109/tit.2005.851744; "Networks, Matroids, and Non-Shannon Information
  Inequalities", IEEE Trans. Inform. Theory 53(6) (2007)
  (ieeexplore.ieee.org/document/4215134). Context: matroidal networks show that
  cut-set bounds are in general not achievable and that linear coding can be
  insufficient — the network-coding analogue of the cut-bound non-tightness
  proved elementarily here for `W_3` in the bus model.
* N. Kashyap, "Matroid Pathwidth and Code Trellis Complexity",
  arXiv:0705.1384v1 (2007): matroid pathwidth = minimum trellis state
  complexity = `min_pi max_k lambda_M(prefix_k)`-type quantity; NP-hard to
  compute. Consistent with Proposition 11.1 (the min-over-orderings form
  collapses, but the quantity is hard to evaluate).
* P. Hliněný, G. Whittle, "Matroid tree-width", European J. Combin. 27(7)
  (2006), doi:10.1016/j.ejc.2006.06.005: connectivity function definition
  (symmetric + submodular), `lambda_M(A) = r_M(A) + r_M(S\A) - r_M(S)`.
* J. F. Geelen, A. M. H. Gerards, G. Whittle, "Branch-Width and
  Well-Quasi-Ordering in Matroids and Graphs", J. Combin. Theory Ser. B 84(2)
  (2002), doi:10.1006/jctb.2001.2082: branch-width.
* Y. Shi, L.-M. Duan, G. Vidal, "Classical simulation of quantum many-body
  systems with a tree tensor network", Phys. Rev. A 74, 022320 (2006),
  doi:10.1103/PhysRevA.74.022320, arXiv:quant-ph/0511070: canonical forms for
  tree tensor networks; bond dimension across a tree edge = Schmidt rank of the
  induced bipartition. Cited for the general tree achievability that this lane
  only proves for paths, stars and the 4-party double star.
* J. M. Landsberg, "The border rank of the multiplication of two by two
  matrices is seven", arXiv:math/0407224 (J. Amer. Math. Soc. 19 (2006)
  447–459): border rank `>= 7`, hence `R(M_2) >= 7`; with S. Winograd,
  "On multiplication of 2x2 matrices", Linear Algebra Appl. 4 (1971) 381–388
  (7 multiplications), `R(M_2) = 7`. Only the self-contained bound
  `R(M_2) >= 5` is used in Theorem 8, and `ceil(log_2 5) = ceil(log_2 7) = 3`.
* Standard tensor-network fact: Schmidt rank across a bipartition is bounded by
  the product of the bond dimensions across the cut (used as Theorem 1;
  self-contained proof given).
* Round-16 provenance: `experiments/round16_invariants/notes.md` Lemma E and
  §5.1; `R16INV-10` (party-cut spectra incomplete), `R16INV-11` (slice-space
  rank lower bound `R(M_2) >= 5`); `experiments/round16_inverse/notes.md`
  Theorem 1 (`rank_Q(T_C) = 2^{lambda_M}`).

---

## 13. Reproduction, caps, and residual risks

* Deterministic core `experiments/round17_inverse/core.py`; runner
  `python3 -m experiments.round17_inverse.run_all` writes
  `experiments/round17_inverse/data/results.json`
  (canonical JSON, sorted keys); tests `tests/test_round17_inverse.py`.
* Caps (`results.json: caps`): 4-party dim-2 `GF(2)` exhaustive 65 536 tensors;
  400 `Q` random 0/1 samples; 4 000 `GF(2)` 5-party samples; 64 bond networks
  over 8 declared shapes; LP variables `<= 6`, constraints `<= 63` after
  deduplication; matroid catalogue `n <= 7`; circuit matching enumeration
  `n <= 8, R <= 3`.
* Runtime: ~8 s; no randomness outside declared seeds (17170, 1701, 5, 20250,
  4242, 99); no floating point anywhere.
* Residual risks: (i) bounded scans are not proofs of unbounded statements — all
  general statements are proved separately and identified as such; (ii) the
  cut-LP exactness is restricted to power-of-two flattening ranks; (iii) the
  naive identity `min_pi max_k lambda(prefix_k) = max_U lambda(U)` is refuted
  (§11.1) — the `min_over_orderings_of_max_prefix_lambda` column is the
  nontrivial layout-optimisation value, not `lambda_max`; (iv) the
  `R(M_2) = 7` value is cited, not reproved;
  (v) cyclic achievability, general tree achievability and log-normalised
  submodularity remain open; (vi) no asymptotic claim is made anywhere.
