# Round-18 lane `round18_ca_higherdim` — exact cellular-spacetime costs on `d`-dimensional tori

Claim prefix: `R18CAHD-`.  Lane-owned files: `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv`, `data/results.json`,
`manifest.json`, and `tests/test_round18_ca_higherdim.py`.

All arithmetic in the evidence modules is exact: Python `int` bit masks, GF(2)
linear algebra, exact Boolean truth tables, exact integer Gram matrices and
Faddeev-LeVerrier characteristic polynomials, `fractions.Fraction` only for
ratio reduction.  No floats, no randomness, no wall clock, no third-party
import, no sibling-lane import (AST discipline scan in `run_all.py`, check
C11).  Committed sibling lanes (`round18_ca_2d`, `round18_ca_spacetime`,
`round18_ca_process2`, `round18_ca_general`, `round18_ca_intrinsic2`) are read
as committed text only; nothing is imported from them.

## 0. Position: what this lane adds beyond `round18_ca_2d`

`round18_ca_2d` develops the exact cost theory on 2-tori `Z_m x Z_n`.  This
lane extends it to arbitrary dimension `d >= 2` on
`Z_{n_1} x ... x Z_{n_d}`, proves the dimension-independent statements
symbolically, and records three honest corrections found while doing so:

1. the exact layered communication-volume minimum is `N (2 sum_i rho_i + k)`
   with `k = #{i : rho_i >= 1}` (2D stated the weaker `N(2 rho_r + 2 rho_c + 1)`
   always-bound plus `N(2 rho_r + 2 rho_c + 2)` for product rules with both
   radii `>= 1`; the new formula reduces to that at `d = 2` and sharpens it
   for `k < d`);
2. the GF(2) product of two box masks is *not* the Minkowski box mask in
   general (XOR cancellation); only the *support* containment is true for
   linear box layers (90 of 192 declared checks are equalities);
3. on `Z_2^d` every unit of the ring is an involution, so the matched-pair
   statement is vacuous there; the first 3-torus with a symmetric,
   non-self-inverse unit is `(2,2,5)` (`N = 20`).

## 1. Declared model `Gd` and conventions (claim `R18CAHD-01`)

* `d >= 2`, sides `n_1, ..., n_d >= 2`, torus group
  `G = Z_{n_1} x ... x Z_{n_d}`, `N = prod_i n_i` cells, indices modulo `n_i`.
* Ring `R = GF(2)[S_1, ..., S_d]/(S_1^{n_1}+1, ..., S_d^{n_d}+1)`.  Bit
  `flat(c) = sum_i c_i * prod_{j>i} n_j` of a mask is the coefficient of
  `prod_i S_i^{c_i}` (the last axis is the fastest; for `d = 2` this is
  `i*n + j`, matching `round18_ca_2d`).
* Transfer matrix `P_p`: `(P_p x)_c = sum_{a in supp p} x_{c+a}`; the graph
  code is `C_P = {(x, P x) : x in F_2^N}` on `2N` labelled legs
  `x_0..x_{N-1}, y_0..y_{N-1}`.
* One synchronous deterministic layer declares box radii
  `(u_1, ..., u_d)` and reads the Moore-type box
  `B(u) = {a in G : min(a_i, n_i - a_i) <= u_i for all i}` of size
  `prod_i (2 u_i + 1)`; the local rule is an arbitrary Boolean function of the
  box cells (not necessarily linear); `tau = 0` is the identity.
* Coordinates: `tau` (depth), `U_i = max_s u_{s,i}`, `Sigma_i = sum_s u_{s,i}`,
  `V_cone = prod_i (2 Sigma_i + 1)`, `A = tau prod_i (2 U_i + 1)`,
  `Omega = N sum_s prod_i (2 u_{s,i} + 1)` (communication volume = wire
  count), `V_st = N tau`, `M_peak = N if tau >= 2 else 0`,
  `rho_i(p) = max_{c in supp p} min(c_i, n_i - c_i)`,
  `k(p) = #{i : rho_i(p) >= 1}`, `Lambda_vol(p) = |supp p|`,
  `Vol_aut(p) = min_{M in Aut(G)} prod_i (2 rho_i(M p) + 1)`.
* Layout group `Aut(G)` = group automorphisms of `G`, enumerated exactly:
  `G = <e_1> x ... x <e_d>` with `ord(e_j) = n_j`, so an assignment of images
  `g_j = phi(e_j)` extends to a homomorphism iff `n_j g_j = 0` in `G`
  (i.e. `n_j g_j[t] = 0 mod n_t` for every `t`); it is an automorphism iff it
  is bijective.  Cell translations act trivially on circulant matrices, so
  the cell-relabelling orbit of `T_p` is `{T_{phi(p)} : phi in Aut(G)}`.
* Boundary profile `B(T)`: for every nonempty proper labelled subset `A` of
  the `2N` legs, the exact eigenvalue multiset over `Q` of
  `rho_A(T) = Tr_{A^c} |T><T| / <T,T>`, zeros and multiplicities included.

## 2. Theorem `R18CAHD-02` (proved, all `d >= 2`, all deterministic layers)

**(i) Dependency-cone bridge (exact box).**  After the layers `1..s` the value
of output cell `c` depends only on input cells in the box
`B(u_1 + ... + u_s)` (componentwise sum of the layer radius vectors).

*Proof.*  Induction on `s`.  `s = 0`: `c` depends only on `c in B(0)`.
Step: layer `s` computes cell `c` from cells `c + a` with `a in B(u_s)`; by the
induction hypothesis each `x_{c+a}` depends only on inputs in
`c + a + B(Sigma_{s-1}) <= c + B(u_s) + B(Sigma_{s-1})` where
`B(r) + B(r') = B(r + r')` componentwise (the group is a product of cyclic
groups and `min(a_i, n_i-a_i) <= r_i` is subadditive in each coordinate:
`min(a_i + b_i, n_i - (a_i + b_i)) <= min(a_i, n_i - a_i) + min(b_i, n_i - b_i)`
by the triangle inequality for the circular distance).  Hence the dependency
set is contained in `B(Sigma_s)`, empty for the "only if".  For a linear layer
the dependency set is exactly `supp p_s`, so the bound is tight for box masks.
Certified: 4657 weight/bounding-box checks (all masks on `(2,2,2)` and
`(2,2,3)`, all weight <= 2 masks on `(2,2,4)` and `(2,3,3)`), 192 exact
Boolean Minkowski-sum checks on 3 tori (support containment), and 5 *nonlinear*
composed layer evaluations (exact truth-table composition over all `2^N`
configurations, dependency set of output cell 0): the dependency cone is
contained in `B(Sigma)` in every case, and equals the full box in 4 of the 5
declared compositions.  Failures: 0.

**(ii) Cone lower bounds.**  For every layered presentation `C` of the graph
tensor `T_p` in a layout `M`:
`Sigma_i(C) >= rho_i(p_M)` for every `i`, hence
`V_cone(C) = prod_i (2 Sigma_i + 1) >= prod_i (2 rho_i(p_M) + 1)`.
If every layer has `u_{s,i} <= u0_i`, then
`tau(C) >= max_i ceil(rho_i(p_M) / u0_i)` and
`V_st(C) >= N max_i ceil(rho_i(p_M)/u0_i)`.

*Proof.*  The composite of the layers computes the same map as `p_M`; by (i)
its dependency set is contained in `B(Sigma)`, so `B(Sigma)` contains
`supp p_M`, i.e. `min(c_i, n_i - c_i) <= Sigma_i` for all `c in supp p_M`,
which is `rho_i(p_M) <= Sigma_i`.  The depth bound is immediate from
`Sigma_i = sum_s u_{s,i} <= tau u0_i`. ∎

**(iii) Exact intrinsic minima in a fixed layout.**  The minimum of `V_cone`
over presentations in the layout `M` is exactly
`prod_i (2 rho_i(p_M) + 1)`, attained by the one-layer box presentation of a
box mask with radii `rho_i` (and by the `k` axis layers of a product mask);
`Sigma_min = sum_i rho_i(p_M)`, and the minimum depth is `1` for `p` not the
identity and `0` for the identity.

**(iv) Refined layer-volume inequality (proved, all `d`, all radius vectors).**
For a layer with box radii `u = (u_1, ..., u_d)` and `c(u) = #{i : u_i >= 1}`:

```
prod_i (2 u_i + 1)  >=  2 sum_i u_i + c(u)  >=  1 + 2 sum_i u_i .        (1)
```

*Proof.*  Expand `prod_i (1 + 2 u_i) = 1 + 2 sum_i u_i + sum_{|I| >= 2}
prod_{i in I} 2 u_i`.  Every term of the second sum is a nonnegative integer;
if `u_i >= 1` for `i in I` then the term is `>= 4`, and there are
`C(c(u), 2)` index sets `I` with all `u_i >= 1`.  Hence
`prod_i (1+2u_i) >= 1 + 2 sum_i u_i + 4 C(c(u), 2)`, and `1 + 4 C(c,2) >= c`
for all integers `c >= 0` (equality at `c = 0, 1`), which gives the first
inequality of (1); the second is `c(u) >= 1` for nonzero `u` and `c(0) = 0`.
∎

**(v) Communication volume: exact layered minimum (proved, all `d`, all
masks, fixed layout).**  For every layered presentation `C` of `T_p` in the
layout `M`,

```
Omega(C) / N = sum_s prod_i (2 u_{s,i} + 1)  >=  2 sum_i rho_i(p_M) + k(p_M).
```

*Proof.*  By (1), layer `s` contributes at least `1 + 2 sum_i u_{s,i} + 4
C(c_s, 2) >= c_s + 2 sum_i u_{s,i}`, where `c_s = #{i : u_{s,i} >= 1}`.
Summing, using `Sigma_i = sum_s u_{s,i} >= rho_i(p_M)` from (ii):
`Omega/N >= sum_s c_s + 2 sum_i rho_i(p_M)`.  For every axis `i` with
`rho_i(p_M) >= 1` we have `Sigma_i >= 1`, so some layer has `u_{s,i} >= 1`;
therefore `sum_s c_s >= k(p_M)` and the claim follows. ∎

Note the elementary consequence `Omega(C) >= N (2 sum_i rho_i + 1)` holds for
every non-identity `p` (this is the exact `d`-dimensional form of
`R18CA2D-02 (iv)`).

**Attainment.**  For a product mask `p = prod_i q_i(S_i)` with
`p_M = p` in the standard layout, the `k = k(p)` axis layers
`L_i = q_i` lifted along axis `i` (radii `rho_i` in axis `i` and `0` else)
compose exactly to `p` (the ring is commutative and `q_i(S_i)` acts along
axis `i`), and their total volume is `sum_{i : rho_i >= 1} (2 rho_i + 1) =
2 sum_i rho_i + k`.  Combined with the lower bound:

```
Omega_min(product mask, standard layout) = N (2 sum_i rho_i + k).       (2)
```

In particular, when all `d` radii are `>= 1` the `d` coordinate-axis layers
cost `N (2 sum_i rho_i + d)`, whereas one `d`-dimensional box layer costs
`N prod_i (2 rho_i + 1)`, and for `rho_i >= 1`

```
prod_i (2 rho_i + 1)  >  2 sum_i rho_i + d      (d >= 2),                (3)
```

because `prod_i(1 + 2 rho_i) >= 1 + 2 sum_i rho_i + 4 C(d, 2) =
2 sum_i rho_i + 1 + 2d(d-1) > 2 sum_i rho_i + d` iff `2d^2 - 3d + 1 > 0` iff
`(2d-1)(d-1) > 0`, which holds for all `d >= 2`.  So the single box layer is
*never* optimal when at least two radii are positive: the axis split is
strictly cheaper.  **Honest negative / non-claim:** for a *non-product* mask
the lower bound (v) is not claimed to be attained; the min-cost factorization
characterization for general masks is open (Q2), exactly as in 2D
(`R18CA2D-10` O7).  **Honest negative:** (2) is a fixed-layout statement; over
all layouts the minimum is `N * min_{M in Aut} (2 sum_i rho_i(p_M) + k(p_M))`,
which can be smaller (see `K8`).

**Certificates.**  Exact DP over the radius grid (2, 3, 4 dimensions with
grids `[0..4]^2`, `[0..3]^3`, `[0..2]^4`: 25/64/81 radius vectors) confirms
`min over layerings of sum_s prod(2u+1) = 2 sum_i r_i + k(r_i)` for every
vector in the grid, and that the optimal layering has exactly `k` axis-aligned
layers; `prod(2r+1) > 2 sum r + d` holds for all 16/27/16 all-positive vectors.
12 comparison rows on the `d = 3` product family verify that the axis layers
compose exactly to `p` and that `Omega_box > Omega_axis = Omega_min`.
Failures: 0.

## 3. Theorem `R18CAHD-03` (proved, all `d >= 2`): transfer algebra

**(i) Tensor factorization.**  `R_{n_1..n_d} = R_{n_1} (x)_{GF(2)} ... (x)
R_{n_d}` (the ring is the group ring of a direct product).  For a product mask
`p = prod_i q_i(S_i)`: `supp p = prod_i supp q_i`,
`rho_i(p) = rho_1(q_i)` (the 1D circular radius), `p` is a unit iff every `q_i`
is a unit, and then `p^{-1} = prod_i q_i^{-1}`.

*Proof.*  The multiplication operator of `p` is the Kronecker product
`L_p = L_{q_1} (x) ... (x) L_{q_d}` acting on `(F_2^{n_1} (x) ... (x)
F_2^{n_d})`; over a field `rank(A (x) B) = rank(A) rank(B)`, so `L_p` is
invertible iff every `L_{q_i}` is, and the inverse of a Kronecker product of
invertible matrices is the Kronecker product of the inverses, which is the
multiplication operator of `prod_i q_i^{-1}`.  The support and radius
statements are immediate from the product structure. ∎

**(ii) Coarsening homomorphisms.**  For any group homomorphism
`phi: G -> Z_m` (determined by `h_i = phi(e_i)` with `n_i h_i = 0 mod m`), the
map `p -> sum_{c in supp p} S^{phi(c)}` (coefficients XORed) is a
GF(2)-algebra homomorphism `R_{n_1..n_d} -> R_m`; it maps units to units with
`phi(p^{-1}) = phi(p)^{-1}`.  Axis projections
(`phi(c) = c_i`) are the special cases.  *Proof.*  A group homomorphism induces
a group-ring homomorphism; a ring homomorphism maps units to units and
commutes with inversion. ∎  Certified: 15057 multiplicativity/unit checks over
3 tori, targets `{2,3,6}` and 6 homomorphisms classes per torus, plus 3 axis
projections of all 255 masks of `(2,2,2)` against all weight-1 masks.

**(iii) Dilation lifts.**  For a group homomorphism `iota: Z_{m_0} -> G`,
`e |-> (a_1 e, ..., a_d e)` (well defined iff `n_i | m_0 a_i` for all `i`), the
lift `psi_iota: R_{m_0} -> R_{n_1..n_d}`, `S^e |-> prod_i S_i^{a_i e}` is a
GF(2)-algebra homomorphism; it maps units to units with
`psi_iota(q^{-1}) = psi_iota(q)^{-1}` and preserves weight.  Certified: 4983
checks over 2 tori and sources `m_0 = 2..4`.

**(iv) Local rings.**  If every `n_i` is a power of two then
`R = GF(2)[x_1..x_d]/(x_1^{n_1}, ..., x_d^{n_d})` with `x_i = 1 + S_i` is a
local ring with maximal ideal `(x_1, ..., x_d)`, and a mask is a unit iff its
total weight is odd (because `R/m = GF(2)`, `p(1,...,1) = weight(p) mod 2`).
Certified: all 255 masks of `(2,2,2)`, all 696 masks of weight `<= 3` on
`(2,2,4)`; 0 mismatches.

**(v) CRT reduction (no-go).**  If the `n_i` are pairwise coprime then
`G ~= Z_N` (CRT) and `R_{n_1..n_d} ~= R_N`, so every `d`-dimensional circulant
rule is a 1D rule under relabelling (the box radius is then a different
metric on the same ring).  Certified on `(2,3,5)`, `(2,5,3)` and `(3,4,5)`:
the explicit CRT bijection is verified and the relabelling is a ring
isomorphism on all weight-1 mask pairs.  This generalises `R18CA2D` O4.

**(vi) Aut equivariance.**  Every `phi in Aut(G)` induces a GF(2)-algebra
automorphism of `R` preserving weight, units and inverses, and
`phi -> (p -> phi(p))` is a group homomorphism.  Certified: `|Aut|` census
(`(2,2,2)`: 168, `(2,2,4)`: 192, `(2,3,3)`: 48) with weight/unit/inverse and
composition checks; failures 0.  (Note `|Aut(Z_2^3)| = |GL_3(F_2)| = 168`.)

## 4. Theorem `R18CAHD-04` (proved, all `N`; certificates bounded)

Let `P` be an invertible **symmetric** `N x N` matrix over `GF(2)` and
`C_P = {(x, P x)}`.  Then:

1. `C_P^perp = C_{(P^T)^{-1}} = C_{P^{-1}}`;
2. for every labelled cut `A` (nonempty proper subset of the `2N` legs),
   `lambda_{C^perp}(A) = lambda_C(A)`, where
   `lambda_C(A) = r_C(A) + r_C(A^c) - dim C` and `r_C(A) = dim proj_A(C)`;
3. with the flat Gram spectrum (eigenvalues of `rho_A(T)` determined by
   `lambda`) one has `B(T_P) = B(T_{P^{-1}})`, while `T_P != T_{P^{-1}}`
   whenever `P != P^{-1}`.

*Proof.*  (1) `(y, z) in C_P^perp` iff `y^T x + z^T P x = 0` for all
`x in F_2^N`, i.e. iff `y = P^T z`; writing `y = P^T z` gives
`(y, z) = (P^T z, z) in C_{(P^T)^{-1}}`, and `P^T = P` gives
`C_{(P^T)^{-1}} = C_{P^{-1}}`.
(2) For any binary code `C` of length `2N` and dimension `N` and any leg set
`A`, `proj_A(C^perp) = (C ∩ F_2^{A^c})^perp` inside `F_2^A`, so
`r_{C^perp}(A) = |A| - dim(C ∩ F_2^{A^c}) = |A| - (N - r_C(A^c))`.  Hence
`lambda_{C^perp}(A) = (|A| - N + r_C(A^c)) + (|A^c| - N + r_C(A)) - N
= r_C(A) + r_C(A^c) - N = lambda_C(A)`.
(3) The reduced density matrix `rho_A(T)` of the equal-superposition tensor
`|T><T|/<T,T>` on a cut `A` has the flat Gram spectrum: with
`L_A = {v in F_2^A : (v,0) in C}` and `P = proj_A(C)`,
`(M_A M_A^T)[u][v] = 2^{N - r(A)}` when `u, v in P` and `u xor v in L_A`,
and `0` otherwise; its rank is `2^{r(A)}`, its characteristic polynomial is
`x^{2^{|A|} - 2^lambda} (x - 2^{N - lambda})^{2^lambda}`, so the spectrum
depends on `C` only through `lambda` and `N`. ∎

Proofs (1)-(3) never use the dimension, hence hold for every `d >= 2` and, in
fact, for every invertible symmetric `GF(2)` matrix (not only circulants).
For the `d`-dimensional product pair
`P = P_{n_1} (x) ... (x) P_{n_d}`, `Q = P^{-1}` (3 not dividing any `n_i`),
`P` is symmetric (each `P_{n_i} = 1 + S_i + S_i^{-1}` is reversal-symmetric)
and invertible, so `B(T_P) = B(T_Q)`; the pair is non-degenerate (i.e.
`P != P^{-1}`) iff some `k_{n_i} = floor((n_i - 1)/3) >= 2`.

**Scoped/honest limits.**  The explicit-subspace form of (1)
(`C_P^perp = C_{P^{-1}}` as sets over `F_2^{2N}`) needs `2^N` enumeration and
is certified only for `N <= 9`; for larger `N` the observable consequence (2)
is certified by exact `lambda` sampling on declared small-side cuts, and (1)
is proved symbolically.  Exhaustive all-`(2^{2N} - 2)`-cut verification is
feasible only at `N = 8`.

**Certificates.**
* `N = 8` (`2 x 2 x 2`): all `128` units (odd-weight masks) satisfy the
  subspace identity `C_P^perp = C_{P^{-1}}`; **all 128 are involutions**
  (`a^{-1} = a`), so no non-degenerate matched pair exists on `Z_2^3`; the
  declared symmetric mask `a = 11` is verified on **all 65534 labelled cuts**
  with 0 `lambda` mismatches.
* `N = 20` (`2 x 2 x 5`): symmetric unit `a = 13`, inverse `a^{-1} = 19`
  (`P != P^{-1}`, weights 3 and 3): 820 sampled small-side cuts
  (`|A| <= 2`), 0 mismatches.
* `N = 80` (`4 x 4 x 5`): product Rule-150 pair (`P != P^{-1}`, weights 27
  and 27, symmetric): 160 sampled cuts (`|A| <= 1`), 0 mismatches.
* 148 exact integer Gram matrices at `N = 8` (`|A| <= 4`): every
  characteristic polynomial equals the predicted flat polynomial
  `x^{2^{|A|} - 2^lambda} (x - 2^{8 - lambda})^{2^lambda}`, `dim L_A =
  N - r(A^c)` and `lambda = r(A) - dim L_A` in every row.

**Honest negative (K5).**  On `Z_2^d` the ring `R = GF(2)[x_1..x_d]/(x_i^2)`
has `f^2 = f(1,...,1)` for every `f` (in characteristic 2 only the squares of
the monomials survive, and all `x_i^2 = 0`), so every unit satisfies
`a^2 = 1`: all units are self-inverse and the matched-pair statement is
vacuous on `Z_2^d` (certified: all 128 units at `(2,2,2)`).  A weight-bounded
search finds no symmetric non-involutive unit on `(2,2,3)`, `(2,2,4)`, `(2,3,3)`
or `(3,3,3)`; the first 3-torus admitting one is `(2,2,5)` at `N = 20`.

## 5. Theorem `R18CAHD-05` (proved, all `d`, all masks): layout-minimised volume

For every mask `p` and every relabelling `M in Aut(G)`:

```
prod_i (2 rho_i(M p) + 1)  >=  |supp p|,      so   Vol_aut(p) >= |supp p|.
```

*Proof.*  `supp(M p) = M(supp p)` is contained in its own bounding box
`B(rho_1(Mp), ..., rho_d(Mp))` (by definition of the radii as maxima of the
circular coordinate distances), whose cardinality is `prod_i (2 rho_i + 1)`;
and `|supp(M p)| = |supp p|` because `M` is a bijection on cells. ∎

Equality is attained for product masks whose factors have full-box supports:
for the Rule-150 product `p = prod_i P_{n_i}` one has `Vol_aut(p) = 3^d =
weight(p)`, and for the inverse `q = p^{-1}` (support a full box of side
`2 k_i + 1` per axis in a suitable layout) `Vol_aut(q) = weight(q) =
prod_i (2 k_i + 1)`.  Note that the *fixed-layout* cone volume of `q` is
`prod_i (2 floor((n_i-1)/2) + 1)`, which is `>= weight(q)`; the gap is the
layout dependence, recorded by `V_cone_ratio_over_weight` in the separation
rows.

**Certificates.**  399 masks over `(2,2,2)` (weight `<= 3`, `|Aut| = 168`),
`(2,2,4)` (weight `<= 2`, `|Aut| = 192`), `(2,3,3)` (weight `<= 2`,
`|Aut| = 48`): `Vol_aut >= weight` in every row, 3 tight rows, 228 rows where
`min_M sum_i rho_i(Mp) > sum_i min_M rho_i(Mp)` (layout non-decomposability:
the per-axis minima cannot be attained simultaneously, which is the
`d`-dimensional form of the `R18CA2D-05`/O8 non-implication for Aut-minimised
radii).  Failures: 0.

## 6. Theorem `R18CAHD-06` (proved in sec. 2(v); certificates)

See `R18CAHD-02 (iv)-(v)`.  Summary of the axis-aligned comparison for a
product rule in dimension `d` with `rho_i >= 1` (`k = d`):

| object | value |
|---|---|
| one `d`-dimensional box layer | `Omega = N prod_i (2 rho_i + 1)` |
| `d` coordinate-axis layers | `Omega = N (2 sum_i rho_i + d)` |
| exact layered minimum (fixed layout) | `Omega_min = N (2 sum_i rho_i + k) = N (2 sum_i rho_i + d)` |
| strict inequality | `prod_i (2 rho_i + 1) > 2 sum_i rho_i + d` for `d >= 2`, `rho_i >= 1` |

Certificates: layered-minimum DP on 25/64/81 radius vectors in `d = 2,3,4`;
12 comparison rows on the `d = 3` product family with `Omega_box >
Omega_axis = Omega_min` (e.g. `(4,4,4)`: `1728 > 576 = 576`; `(7,7,7)`:
`27*343 = 9261 > 3087 = 3087`).  Failures: 0.

## 7. Theorem `R18CAHD-07` (proved, all `d >= 2`, `n_i >= 4`, `3` not dividing `n_i`): extensive separation

For the matched product pair `p = prod_i P_{n_i}`, `q = p^{-1}` on
`Z_{n_1} x ... x Z_{n_d}` with `k_i = floor((n_i - 1)/3)`:

* `weight(p) = 3^d`, `weight(q) = prod_i (2 k_i + 1)`;
* `rho_i(p) = 1` for all `i` (`k(p) = d`), `rho_i(q) = floor((n_i - 1)/2)`
  (from the 1D Rule-150 inverse radius `R18CA2D-03`/`R18CA2D-06`);
* `V_cone(p) = 3^d`, `V_cone(q) = prod_i (2 floor((n_i-1)/2) + 1)`; on cube
  tori of side `L` the ratio is `Theta(L^d) = Theta(N)`; the layout-minimised
  ratio `weight(q)/weight(p) = prod_i (2 k_i + 1)/3^d` is also `Theta(N)`;
* `Omega_min(p) = N (2d + d) = 3 d N`, `Omega_min(q) = N (2 sum_i k_i + d)`
  when all `k_i >= 1`; the ratio is `(2 sum_i k_i + d)/(3 d) = Theta(L) =
  Theta(N^{1/d})` — only linear in the side, i.e. **no** `Theta(N)`
  communication-volume claim (honest negative, `K7`);
* the cone bridge is a fixed-layout statement, so the `q`-side ratio depends
  on the layout; the layout-invariant (Aut-minimised) `Vol_aut` equals
  `weight` for both sides, giving an exact extensive separation in every
  dimension;
* good layouts: `d` axis layers compute both `p` and `q` in depth `d`;
* **ties (honest, `K3`)**: uncapped depth `d`, spacetime volume `V_st = N`,
  depth-1 peak interlayer memory `0`.

Certificates: 12 product rows (`d = 3`, `N` from 64 to 392), `3^d` and
`prod(2k+1)` weight/cone formulas verified in every row, 11 non-degenerate
rows, 1 declared tie `(4,4,4)` where `k_i = 1` in every axis and `p = p^{-1}`.
Failures: 0.

## 8. Theorem `R18CAHD-08` (proved, all `d`, `n_i >= 4`, `3` not dividing `n_i`): repeated execution

1. `(prod_i q_i(S_i))^k = prod_i q_i(S_i)^k` (the ring is commutative and
   the factors are in disjoint variables), and the product pair satisfies
   `p^k q^k = 1` with `p^k` symmetric, so the matched labeled spectra hold at
   every power by `R18CAHD-04`.
2. In the fixed standard layout `rho_i(p^k) = rho_1(P_{n_i}^k)` (the 1D radius
   of the `i`-th factor), which equals `k` in the linear regime
   `k <= min_i floor((n_i - 1)/2)` — so `V_cone_min` grows exactly as
   `prod_i (2k + 1)` there — and is non-monotone outside it.
3. In characteristic 2, `p^{2^a}` is the `(2^a, ..., 2^a)` decimation.  For
   odd `n_i`, `c |-> 2^a c` is a group automorphism of `Z_{n_i}`, so the
   decimation is the image of `p` under an explicit `M in Aut(G)`: hence every
   Aut-invariant coordinate is constant along Frobenius powers.  This is an
   **all-`d` no-go** for intrinsic linear repeated-execution amplification in
   any fixed-layout-independent coordinate.

Certificates: 9 power rows (`(4,4,5)`, `(4,5,5)`, `(5,5,5)`, `k = 1..3`) with
the factor formula, `p^k q^k = 1`, symmetry and the 1D radius identity;
matched power spectra at `k = 1,2,3` on `(4,4,5)` (160 cuts each, 0
mismatches); 4 Frobenius rows on `(5,5,5)` and `(5,5,7)` (`a = 1,2`) with
`decimation == Aut image` and weight preserved (the fixed-layout radii do
change, e.g. `(1,1,1) -> (2,2,2)` at `a = 1`: exactly the layout dependence
that the Aut-invariance of the no-go accounts for).  Failures: 0.

## 9. Reduction to `round18_ca_2d` (preserved 2D results)

Every statement above reduces to the committed 2D lane at `d = 2`:

| this lane | `d = 2` form | 2D claim |
|---|---|---|
| `V_cone = prod_i (2 Sigma_i + 1)` | `(2 Sigma_u + 1)(2 Sigma_v + 1)` | `R18CA2D-02 (i)` |
| `Omega >= N (2 sum_i rho_i + k)` | `N(2 rho_r + 2 rho_c + 2)` for product rules (`k = 2`), `N(2 rho_r + 2 rho_c + 1)` always | `R18CA2D-02 (iv)` (the `d`-form sharpens the `k < d` case) |
| product-ring tensor factorization, coarsening, dilations, Aut | same | `R18CA2D-03` |
| matched labeled spectra for symmetric invertible `P` | same | `R18CA2D-04` |
| `Vol_aut >= |supp p|` | `(2 rho_r+1)(2 rho_c+1) >= |supp p|` | `R18CA2D-02 (v)`, `R18CA2D-06` |
| product family radii/weights | `rho_rows(p) = rho_cols(p) = 1`, `weight(q) = (2k_m+1)(2k_n+1)` | `R18CA2D-06` |
| power law and Frobenius no-go | same | `R18CA2D-08` |
| CRT cyclic reduction | `gcd(m,n) = 1` cyclic | `R18CA2D-10` O4 |
| fixed-layout uncertainty non-implication | recorded as `K8` here | `R18CA2D-05`, O8 |

No prior result is contradicted; two 2D statements are refined (the Omega
bound, and the `Vol_aut` vs `V_cone` distinction for the inverse's support).

## 10. Bounded exact certificates (claim `R18CAHD-09`)

| certificate | count |
|---|---|
| weight/bounding-box checks (`(2,2,2)`, `(2,2,3)` all masks; weight `<= 2` on `(2,2,4)`, `(2,3,3)`) | 4657 |
| exact Boolean Minkowski-sum box checks (3 tori) | 192 |
| GF(2) box-mask product support checks (90 equalities, 102 strict cancellations) | 192 |
| nonlinear composed layer dependency-cone checks (exact truth tables) | 5 |
| declared layering cost rows | 16 |
| product unit-criterion triples (`(2,2,2)`, `(2,2,3)`, `(2,2,4)`, `(2,3,3)`, `(2,2,5)`) | 1216 (130 unit products) |
| coarsening homomorphism checks | 15057 |
| dilation lift checks | 4983 |
| local-ring rows | 2 (255 masks; 696 masks) |
| CRT rows | 3 tori, 5400 mask pairs |
| Aut census rows | 3 (`|Aut|` = 168, 192, 48) |
| exhaustive labeled cuts at `N = 8` | 65534 |
| subspace duality units at `N = 8` | 128 |
| sampled matched-cut rows | 820 cuts at `N = 20`; 160 cuts at `N = 80` |
| exact integer Gram rows | 148 |
| layout-minimised volume masks | 399 |
| layered-minimum DP radius vectors (`d = 2,3,4`) | 25 / 64 / 81 |
| axis comparison rows | 12 |
| power rows / power spectra rows / Frobenius rows | 9 / 3 (160 cuts each) / 4 |

Runner: 12/12 checks pass; `data/results.json` is deterministic (sorted keys,
no floats).

## 11. Obstruction, negative and open register (claim `R18CAHD-10`; `K1`-`K10`, `Q1`-`Q7`)

`section_obstructions` emits the full register.  Headlines: `K1` scoped
spectral-blindness no-go (any function of `B(T)` agrees on the matched
pairs); `K4` CRT no-go; `K5` all units on `Z_2^d` are involutions; `K6` the
single box layer is never optimal; `K7` no `Theta(N)` communication-volume
separation; `K8` fixed-layout uncertainty fails for Aut-minimised radii; `K9`
bounded caps; `K10` scope warning (no quantum/physics/geometric price).
Open: `Q1` intrinsic (all `S_N`) minima; `Q2` `Omega_min` for non-product
masks; `Q3` nonlinear matched pairs; `Q4` partitioned/reversible `d`-dimensional
CA; `Q5` radius law outside the linear regime; `Q6` classification of tori
admitting symmetric non-involutive units; `Q7` capped `Q`-side attainment.

## 12. Primary provenance (claim `R18CAHD-11`)

* `BEAURKARI2020`: P. Beaur, J. Kari, "Decidability in Group Shifts and Group
  Cellular Automata", MFCS 2020, LIPIcs vol. 170, Art. No. 12, pp. 12:1-12:13,
  DOI 10.4230/LIPIcs.MFCS.2020.12
  (`https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.MFCS.2020.12`,
  PDF `.../LIPIcs.MFCS.2020.12.pdf`); retrieved with web_search response
  `my143c2lkithhf` and fetch_content response `my143fuzy0c9pm` (full PDF
  text).  Background only: group CA over finite (possibly non-commutative)
  groups in arbitrary dimension; injectivity/surjectivity decidable in any
  dimension (Theorem 21 lists injectivity and surjectivity decided from the
  limit set; Theorem 22 periodic/nilpotent; Theorem 24 equicontinuity vs
  sensitivity dichotomy; Theorem 25 non-transitivity semi-decidable);
  injectivity implies surjectivity.  No proof here depends on it.
* `KARI2024`: J. Kari, University of Turku course/homework notes
  (`https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2024/03/hw9.pdf`),
  search-hit metadata only in this lane; notation for `d`-dimensional
  cellular spaces, Moore neighbourhoods of size `(2r+1)^d`, partitioned CA.
  The 2D lane fetched the companion notes; nothing is imported.
* `R18CA2D`: committed sibling lane `experiments/round18_ca_2d` read as text
  only (claims `R18CA2D-01..12`).

## 13. Reproduction, caps, residual risks (claim `R18CAHD-12`)

```
python3 -m experiments.round18_ca_higherdim.run_all      # ~4 s
python3 -m pytest -q tests/test_round18_ca_higherdim.py
```

Residual risks: (a) every certificate is bounded by the declared caps
(largest exhaustive cut scan `N = 8`; sampled cuts `N = 20` and `N = 80` with
`|A| <= 2` and `|A| <= 1`; Aut enumeration only for `N <= 18`); (b) the exact
`Omega_min` closed form is proved only for product masks in a fixed layout;
(c) `V_cone_min` over all relabelings `S_N` is open (`Q1`); (d) no nonlinear
matched pair (`Q3`); (e) the subspace form of code duality is verified only
for `N <= 9`; (f) the lane is a self-contained exact-arithmetic study of a
declared periodic binary torus model and claims nothing about quantum,
relativistic, or general computation models.
