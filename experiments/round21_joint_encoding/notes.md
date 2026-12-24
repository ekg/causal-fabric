# Round-21 lane `round21_joint_encoding` — exact joint-encoding law

Lane: `round21_joint_encoding` (prefix `R21JE-`, baseline snapshot `d5e9a35`).
Self-contained exact arithmetic lane: Python `int` and `fractions.Fraction`
only; no floats, RNG, clock, third-party library, or sibling-lane import.

## 1. Model and main theorem

Let `H=(V,E)` be a finite simple graph (isolated vertices allowed), `X={0,1,2,3}`,
and `t>=1`.  A **t-copy partition realization** assigns to each vertex `v` a
partition `pi_v` of `X^t` (so `|X^t|=4^t=2^{2t}` states), with `q_v` classes,
such that for every edge `uv in E` the meet `pi_u ^ pi_v` is the discrete
partition on `X^t`.  Constants (`q_v=1`) are allowed in the main theorem.

For nonnegative vertex weights `w: V -> Q_{>=0}`, define

```
C_t^w(H)       = inf  sum_v w_v log_2(q_v)              (log cost)
C_t^{w,ceil}(H)= inf  sum_v w_v ceil(log_2(q_v))        (ceiling cost)
tau_f^w(H)     = min { sum_v w_v x_v : x>=0, x_u+x_v>=1 for all uv in E }.
```

For unweighted `w=1`, write `C_t`, `C_t^ceil`, `tau_f`; the integer product
convention is `P_t(H)=min prod_v q_v` in the log-cost regime (when finite).

**Theorem (joint-encoding regularization law).**

1. **Lower bound (all t>=1).**  For every realization and every edge `uv`,
   `q_u q_v >= 4^t`, hence `log_2 q_u + log_2 q_v >= 2t` and also
   `ceil(log_2 q_u) + ceil(log_2 q_v) >= 2t`.  Therefore, for all
   `t>=1`,
   `C_t^w(H) >= 2t tau_f^w(H)` and `C_t^{w,ceil}(H) >= 2t tau_f^w(H)`.
2. **Half-integral cover and upper bound.**  The vertex-cover LP has an
   optimal extreme point `x in {0,1/2,1}^V`.  Let `H_{1/2}` be the induced
   subgraph on `{v:x_v=1/2}` and let `chi=chi(H_{1/2})` (0 if empty).  Define

   ```
   T(chi)=1                       if chi <= 3,
   T(chi)=ceil(log_2(chi-1))      if chi >= 4.
   ```

   For every `t >= T(chi)` (and `2^t+1 >= chi`), using `q=2^t` and the
   `q+1` projective linear-functional directions over `GF(q)^2`:

   - `x_v=0`: constant partition (`q_v=1`, cost `0`);
   - `x_v=1/2`: fibers of a direction partition (`q_v=q=2^t`, cost `t`),
     choosing distinct directions for adjacent half-integral vertices via a
     proper coloring of `H_{1/2}`;
   - `x_v=1`: discrete partition (`q_v=q^2=4^t`, cost `2t`).

   Every edge meets discretely and the total log and ceiling weighted costs
   equal `2t sum_v w_v x_v = 2t tau_f^w(H)`.  Thus, for all `t >= T(chi)`,

   ```
   C_t^w(H) = C_t^{w,ceil}(H) = 2t tau_f^w(H).
   ```

3. **Eventual collapse.**  Since `chi(H_{1/2}) <= |V(H)|` is finite, every
   finite graph `H` has a finite `t_0(H)` such that
   `C_t^w(H)=C_t^{w,ceil}(H)=2t tau_f^w(H)` for all `t >= t_0(H)`.
   For unweighted `w=1`, `tau_f(H) in (1/2) Z`, so `2t tau_f` is an integer,
   and the exact integer product at equality is `P_t(H)=2^{2t tau_f(H)}`.
   **Batching eliminates the one-shot simultaneous-representation obstruction
   for this model with constants allowed.**

## 2. Proof details

### 2.1 Edge product inequality and lower bound

If `pi_u ^ pi_v` is discrete, each class `A` of `pi_u` and `B` of `pi_v`
have `|A cap B| <= 1` (two points in the intersection would collide in both
coordinates).  Since the classes `A cap B` partition `X^t`,

```
4^t = sum_{A,B} |A cap B| <= q_u q_v,
```

giving the edge inequalities.  The ceiling inequality follows from
`2^{ceil(log q_u)+ceil(log q_v)} >= q_u q_v >= 2^{2t}`.

Let `y` be any feasible dual fractional matching: `y_e>=0` and
`sum_{e ni v} y_e <= w_v` for all `v`.  Multiplying the edge inequalities
`c_u+c_v>=2t` (with `c_v=log_2 q_v` or `c_v=ceil(log_2 q_v)`) by `y_e`,
summing, and using `c_v>=0` gives

```
sum_v w_v c_v >= sum_v c_v (sum_{e ni v} y_e)
              = sum_e y_e (c_u+c_v)
              >= 2t sum_e y_e.
```

Taking the maximum over dual feasible `y` and using finite LP strong duality
(`max_y sum_e y_e = tau_f^w(H)`) gives both lower bounds.

### 2.2 Half-integrality of the vertex-cover LP

Let `P={x>=0 : x_u+x_v>=1 for uv in E}`.  For an extreme point `x`, let
`F={v:0<x_v<1}`.  If a vertex in `F` has no tight incident edge, it can be
perturbed by a small `epsilon` (both signs stay nonnegative and satisfy all
inequalities), contradicting extremality.  Form the graph on `F` with the
tight edges `x_u+x_v=1`.  If a connected component were bipartite with
bipartition `(A,B)`, adding `epsilon` to `A` and subtracting `epsilon` from
`B` preserves all tight edges, maintains slack edges for small `epsilon`, and
yields a feasible perturbation; contradiction.  Hence every component is
non-bipartite, contains an odd cycle, and along tight edges an odd cycle forces
`x=1/2`; propagation along tight edges gives `x_v=1/2` for every vertex in the
component.  Thus every extreme point of `P` is half-integral.  With
nonnegative objective `w·x`, an optimum lies in the compact face
`0<=x_v<=1` and is attained at an extreme point of this polytope (the same
tight-edge argument gives half-integrality after fixing coords at 0 or 1).
This is the classical Nemhauser-Trotter/Balinski half-integrality theorem.

### 2.3 Projective directions and upper bound

Write `q=2^t` and identify `X^t` with `GF(q)^2`.  For `c in GF(q)` and
`c=infinity`, define linear forms `L_c(x,y)=x+c y` and `L_inf(x,y)=y`.
Each nonzero linear form has `q` fibers of size `q`, giving a `q`-class
partition.  Two forms of distinct projective direction are linearly
independent over `GF(q)`, so `(L,L'):GF(q)^2 -> GF(q)^2` is bijective; hence
the two partitions meet discretely.  There are exactly `q+1` directions
(equivalently a March/Bush pair-agreement count gives at most `q+1` pairwise
orthogonal `q`-class partitions of `q^2` points:
`m * q^2(q-1)/2 <= C(q^2,2)`).

Given an optimal half-integral cover `x` and a proper coloring of `H_{1/2}`
with `chi` colors, inject the color classes into `q+1` directions; this
exists exactly when `chi <= q+1` (with `T(chi)` ensuring it).  The assigned
partitions satisfy all edge meet conditions:
`x=0` has no edge to `x=0` or `x=1/2`; `x=0`--`x=1` is constant/discrete;
`x=1/2`--`x=1/2` uses distinct directions; any edge touching `x=1` uses the
discrete partition, which meets every partition discretely.  Costs are exactly
`0,t,2t=2t x_v`; hence equality in item 2.

### 2.4 Clique threshold theorem

For `K_m` (`m>=2`), `tau_f(K_m)=m/2` (all `x=1/2` is feasible and the uniform
fractional matching `y_e=1/(m-1)` has total `m/2`).  Thus the lower bound is
`mt`.  If `m <= 2^t+1`, use `m` distinct directions for all-half cover, giving
`C_t(K_m)=mt`.  Conversely, equality at `t` forces (for `m>=3`) every edge
inequality tight; for a triangle this forces `c_v=t` for every vertex, so
`q_v=2^t` and `K_m` would require `m` pairwise orthogonal `q`-class
partitions of `q^2` points.  The Bush/agreement-pair bound gives
`m <= q+1 = 2^t+1`, contradiction if `m>q+1`.  For `m=2`, equality holds for
all `t>=1` by `q=2^t` balanced partitions or constant/discrete.  The exact
base (`t=1`) clique costs are `2m-3` bits for `m=3..8` (`P_1(K_m)=2^{2m-3}`),
verified by exact clique search in the 15-state compatibility graph.

### 2.5 Constants forbidden (contrast)

For the star `K_{1,k}` with constants forbidden (`q_v>=2`), every leaf has
`q_l>=2`, so the edge product inequality forces `q_center>=4^t/2=2^{2t-1}`.
Thus the log cost is at least `(2t-1)+k = 2t+k-1`; the ceiling cost has the
same lower bound.  It is attained by the center partition
`state >> 1` (`2^{2t-1}` classes) and each leaf partition `state & 1`
(2 classes), which meet discretely.  Hence
`C_t^{forbid}(K_{1,k}) = 2t+k-1 = 2t tau_f + (k-1)` for all `t>=1,k>=1`.
The additive gap `k-1` persists at every finite `t` (but vanishes after
normalization by `t`); this is a concrete restricted-variant obstruction,
different from the constants-allowed exact equality.

## 3. Exact computational certificates (see `data/results.json`)

* `gf2t_projective_direction_partitions`: fields `GF(2^t)` verified for
  `t=1..8`; all `q+1` direction partitions verified pairwise meet-discrete for
  `t=1..4` (3,5,9,17 directions; 3/10/36/136 pairs; 0 mismatches).
* `edge_product_and_LP_dual_certificates`: all `15x15` partition pairs of 4
  states satisfy `meet discrete => q_u q_v>=4`; exact vertex enumeration of
  the vertex-cover polytope for all 18 unlabeled graphs `n<=4` gives only
  half-integral vertices.
* `regularized_theorem_atlas_n_le_5`: all 52 unlabeled graphs on `n<=5`
  (counts 1,2,4,11,34); for each graph an optimal half-integral cover and its
  threshold `T(chi)` are computed and actual `GF(2^t)` partitions are
  constructed at `T` and `T+1`; all products/ceiling sums equal
  `2^{2t tau_f}`.
* `weighted_regularized_theorem`: all 18 atlas graphs `n<=4` with all weight
  vectors in `{1,2}^V` (218 cases) plus two rational/zero-weight examples;
  exact LP vertex optimum equals half-integral optimum and both weighted
  log/ceiling constructions equal `2t tau_f^w`.
* `exact_t1_base_atlas`: exhaustive enumeration over all 15 partitions of 4
  states for all 18 unlabeled graphs `n<=4`, both constants allowed and
  forbidden (36 rows); minima for product and ceiling cost recorded.  The
  constants-allowed one-shot log gap is positive exactly for K4 (`32` vs
  `2^{2*tau_f}=16`, gap 1 bit) on this atlas; K5/K6 and larger cliques appear
  in the clique table.
* `clique_exact_base_and_threshold`: exact base clique costs for
  `m=2..8` (`4,8,32,128,512,2048,8192` products; `2m-3` bits for `m>=3`) and
  actual projective constructions at `T(m)` for `m=2..9`.
* `constants_forbidden_variants`: star exact formula checked for `k=1..4`,
  `t=1..3` with actual partitions; base forbidden values recorded.

## 4. Scope and open problems

Proved here: the weighted and unweighted log/ceiling joint-encoding theorem
with constants allowed, threshold `T(chi)` via an optimal half-integral cover,
eventual equality for every finite graph, exact clique threshold
`m<=2^t+1` and base clique values `m=3..8`, star constants-forbidden formula,
and finite exhaustive/LP certificates above.

Open / not claimed: exact constants-forbidden `C_t(H)` for arbitrary `H`
(only stars and base `n<=4` exhaustively); exact `C_t(H)` below the threshold
for non-cliques and exact minimal threshold among all optimal half-integral
covers; full characterization of restricted-gate/cost systems where
incompatibility survives batching (see the companion regularization lane);
complete orthogonality designs for non-prime-power alphabet sizes; and any
infinite/asymptotic claim beyond the proved finite structural theorem.  This
lane makes no priority or completed-theory claim.
