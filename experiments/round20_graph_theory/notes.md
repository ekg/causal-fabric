# Round-20 lane `round20_graph_theory` — four-state collision-set graph theory

Lane: `round20_graph_theory` (prefix `R20GT-`), owner `round20-graph-theory`,
round 20, starting snapshot `2fa96cc`.

This lane is self-contained. No external web/source retrieval tool was available in
this worker allowlist, so no search ids or external quotations are claimed. Every
quantitative statement below is either proved analytically here or certified by an
exact finite check in `sections.py` / `data/results.json`. All arithmetic is exact
Python `int`; logarithms are symbolic `a + b*log2(3)` compared by exact integer
exponentiation. No floats, no RNG, no clock, no third-party library, no sibling lane
import. Caps are declared in `sections.CAPS`.

## 1. Model

Let `X = {0,1,2,3}` (four states). A **message** is a partition `pi` of `X`,
equivalently its class map `m: X -> image(m)` normalized to the image; the class
count is `q(pi) = |image(m)| in {1,2,3,4}`. Its **collision set** is

```
C(pi) = { {x,y} subset X : x != y and pi(x)=pi(y) } subset of the 6 unordered pairs.
```

A **four-state graph instance** is a finite simple undirected graph `H=(V,E)` (loops
are excluded; isolated vertices and constant messages are allowed) together with one
partition `pi_v` per vertex. The edge constraint for `uv in E` is

```
meet(pi_u, pi_v) = discrete  <=>  C(pi_u) intersect C(pi_v) = empty.
```

So a realization is a weighted graph homomorphism `H -> C_15`, where `C_15` is the
15-state compatibility graph of disjoint collision sets (with a loop only at the
discrete state). The exact cost is the integer product

```
P(pi) = prod_{v in V} q(pi_v),    bit cost = log2 P = sum_v log2 q(pi_v).
```

`P*(H)` is the minimum product over all realizations; `P*(H) <= 4^{|V|}` always via
all-discrete messages. For log2 comparisons, every `q in {1,2,3,4}` gives a symbol
`(a,b)` meaning `a + b log2(3)`; comparison against an integer `z` is exact via
`a >= z` or `3^b >= 2^{z-a}`.

A **uniform binary cap** restricts every `q(pi_v) <= 2`. We also track the sharp
**collision-budget relaxation** using `a_min(q) = (6,2,1,0)` for `q=1,2,3,4`.

## 2. The 15 partitions and their collision sets

Exhaustive exact catalogue (`core.STATES`; check `partition_collision_catalogue`):

| type | block sizes | count | q | a = |C| | note |
|---|---|---|---|---|---|---|
| constant | 4 | 1 | 1 | 6 | collision set = all 6 pairs; compatible only with discrete |
| unbalanced binary | 3+1 | 4 | 2 | 3 | collision set = a triangle in K4 |
| balanced binary | 2+2 | 3 | 2 | 2 | collision sets = the 3 perfect matchings `M1,M2,M3` |
| ternary | 2+1+1 | 6 | 3 | 1 | collision set = one of the 6 single pairs |
| discrete | 1+1+1+1 | 1 | 4 | 0 | empty collision set; unique self-loop in `C_15` |

Bell(4)=15; the collision map `pi -> C(pi)` is injective (15 distinct subsets of the
6 pairs). The six pairs split into the three complementary perfect matchings

```
M1={{0,1},{2,3}},  M2={{0,2},{1,3}},  M3={{0,3},{1,2}},
```

which are exactly the collision sets of the 3 balanced binary partitions. Every
unbalanced triangle meets each matching in exactly one pair. Under the `S4`
relabelling action the type orbits have sizes 1, 4, 3, 6, 1 (all 15 states covered).

Compatibility degrees in `C_15` (excluding self) by type are:
constant 1, unbalanced 4, balanced 7, ternary 10, discrete 14. The only loop is at
the discrete state. The non-discrete states have a **unique maximum clique of size
6**, namely all six ternary states (distinct singleton collision sets are pairwise
disjoint); the 3 balanced states form a `K3`; `q<=2` induced graph is `K3 + 5`
isolated states (see Section 7).

An unbalanced binary state is *dominated in the weighted collision inequality*
(same `q=2` as balanced but `a=3` instead of the minimum 2), but it is **not
subset-dominated**: among `q<=2` states, the only collision set contained in its
triangle is the triangle itself. It has no compatible `q<=2` state (its only
compatible states are the discrete state and the three ternary states whose single
pair lies in the complementary star). Whether every graph has an optimum without
unbalanced states is open (checked exhaustively on all 52 unlabeled graphs with
`|V|<=5`, no counterexample; see Section 10).

## 3. Weighted inequality, alpha bound and equality

**T2 (pointwise weighted inequality).** For every partition `pi` of the 4-set,

```
q(pi)^2 * 2^{a(pi)} >= 16,  equivalently  log2 q(pi) + a(pi)/2 >= 2.
```

Check all 15 states: constant `1*64=64`; unbalanced `4*8=32`; balanced `4*4=16`;
ternary `9*2=18`; discrete `16*1=16`. Equality holds **exactly** for the three
balanced binary states and the discrete state.

**T3 (collision-alpha bound; candidate `2|V| - 3 alpha(H)` is TRUE).** For every
realization and every input pair `p in C(X,2)`, let `S_p = {v : p in C(pi_v)}`. If
`uv in E`, then `C(pi_u)` and `C(pi_v)` are disjoint, so `u,v` cannot both contain
`p`; hence `S_p` is an independent set of `H` and `|S_p| <= alpha(H)`. Summing over
the 6 pairs gives

```
sum_v a(pi_v) = sum_p |S_p| <= 6 alpha(H).
```

Combining with T2:

```
log2 P(pi) = sum_v log2 q(pi_v) >= 2|V| - (1/2) sum_v a(pi_v) >= 2|V| - 3 alpha(H).
```

Thus `2|V| - 3 alpha(H)` is a proved universal lower bound (no counterexample).
When `2|V| - 3 alpha(H) <= 0` it is vacuous (log2 P >= 0 already). Equivalently,
in integer product form, `P >= 2^{2|V|-3 alpha(H)}` whenever the exponent is
nonnegative.

**T4 (equality characterization).** Equality `log2 P = 2|V| - 3 alpha(H)` holds iff:

1. every vertex carries a balanced binary or discrete partition (T2 equality), and
2. `H` contains three pairwise disjoint independent sets `C1,C2,C3`, each of size
   `alpha(H)`; vertices in `Ci` carry matching `Mi` and all remaining vertices are
   discrete.

*Proof.* Equality in the chain requires pointwise equality (balanced/discrete) and
`sum_p |S_p| = 6 alpha(H)`, so each `|S_p| = alpha(H)`. A balanced state with
matching `Mi` contains exactly the pairs of `Mi`; hence for `p in Mi`, the set `S_p`
is precisely `Ci = {v : pi_v = Mi}`. Thus `|Ci| = alpha(H)`, and `Ci` is independent
because two adjacent vertices cannot carry the same matching (they would share both
pairs). The `Ci` are disjoint and all other vertices are discrete. Conversely, given
three disjoint independent sets `Ci` of size `alpha(H)`, assign `Mi` on `Ci` and the
discrete state elsewhere: adjacent vertices either lie in different classes (disjoint
matchings) or involve a discrete state; the product is
`2^{3 alpha} * 4^{|V|-3 alpha} = 2^{2|V|-3 alpha}`. In particular `|V| >= 3 alpha(H)`.

Computed equality families: `K_m` for `m>=3` (alpha=1; 3 singleton maximum
independent sets possible), and disjoint unions of cliques each of size at least 3
(alpha = number of cliques). Verified exhaustively: on all 52 unlabeled graphs with
`|V|<=5`, the condition matches `P*(H) = 2^{2|V|-3 alpha(H)}` exactly; the only
alpha-tight instances are `K3, K4, K5` (products 8, 32, 128).

## 4. Sharp collision-budget relaxation and refutation of its converse

The weighted collision inequality only needs `a_min(q) = min_{q(pi)=q} a(pi)`:
`a_min(1)=6, a_min(2)=2, a_min(3)=1, a_min(4)=0`. Every realization satisfies

```
sum_v a_min(q_v) <= sum_v a(pi_v) <= 6 alpha(H).
```

**T5 (sharp integer budget bound).** Minimize `prod q_v` over integer profiles
`(n1,n2,n3,n4)` with `n1+n2+n3+n4=|V|` and `6n1 + 2n2 + n3 <= 6 alpha`. The minimum
is `2^b` with

```
b = 2|V| - 3 alpha                     if 3 alpha <= |V|,
b = ceil(3(|V| - alpha)/2)             if 3 alpha > |V|.
```

*Proof.* Compare with the all-discrete baseline `4^{|V|}` (bit cost `2|V|`). A
constant saves 2 bits for 6 collisions (ratio 1/3 per collision); a balanced binary
saves 1 bit for 2 collisions (ratio 1/2); a ternary saves `2 - log2 3` bits for 1
collision, and `2 - log2 3 < 1/2` exactly because `9 > 8` (so `log2 3 > 3/2`); an
unbalanced binary has `a=3 > a_min(2)=2`, so it is strictly worse than balanced for
the same `q`. Thus balanced binary is the most collision-efficient saving. The budget
`6 alpha` allows `3 alpha` balanced vertices.

- If `3 alpha <= |V|`: take `n2 = 3 alpha`, all budget used, saving `3 alpha`,
  bit cost `2|V| - 3 alpha`. This equals the alpha bound in this regime.
- If `3 alpha > |V|`: first take all `|V|` vertices balanced (using `2|V|`
  collisions, saving `|V|`). Each conversion balanced -> constant uses 4 extra
  collisions and saves 1 extra bit; the number of conversions is
  `k = floor((6 alpha - 2|V|)/4) = floor((3 alpha - |V|)/2)` (capped by `|V|`),
  giving bit cost `|V| - k = ceil(3(|V| - alpha)/2)`. Ternary never enters an
  optimum (verified: no argmin contains `n3 > 0` for all `m<=12`).

The formula was verified against brute profile enumeration for all 78 pairs
`1 <= alpha <= m <= 12`; the budget bound dominates the alpha bound in every case,
strictly when `3 alpha > |V|` and the alpha bound is weaker (e.g. `C5`: alpha bound 4
bits, budget 5 bits, exact 5 bits; `K3+4 isolates`: alpha bits -1, budget 0 bits,
exact 3 bits).

**Converse refuted (weighted characterization is not sufficient).** On `C4`:
`|V|=4, alpha=2`, budget `6 alpha=12`, and the profile `(n1,n2,n3,n4)=(1,3,0,0)`
(one constant, three balanced binary) satisfies the budget and gives product
`1*2^3=8` (3 bits). But the exact optimum is `P*(C4)=16` (4 bits), and exhaustive
search finds **0** feasible assignments with product <= 8. The obstruction is
local compatibility: a constant vertex has two neighbours in `C4`, and every
neighbour of a constant must be discrete, while the budget profile has no discrete
state. `P5` also separates (budget 8, exact 16). Therefore the collision-count
weighted characterization is a valid lower-bound dual only, not an exact
characterization.

## 5. Exact cost theorems

**T6 (matching lower bound and bipartite exact formula).** For any compatible pair of
partitions, `q_u q_v >= 4` (minimum 4, attained by constant+discrete or by two
distinct balanced matchings). For any graph `H` and any maximum matching of size
`nu(H)`, multiplying over matched pairs (unmatched vertices have `q>=1`) gives

```
P*(H) >= 4^{nu(H)}.
```

Conversely, for a maximum independent set `I`, `|I|=alpha(H)`, assigning the
constant partition on `I` and the discrete partition on `V\I` is feasible (no two
constants are adjacent since `I` is independent; constant is compatible with
discrete; discrete is compatible with everything) and has product
`1^{alpha} * 4^{|V|-alpha} = 4^{|V|-alpha}`. For bipartite `H`, König's theorem
gives `nu(H) = tau(H) = |V| - alpha(H)` (complement of an independent set is a
vertex cover; in bipartite graphs min vertex cover = max matching by the standard
alternating-path argument). Hence

```
P*(H) = 4^{|V| - alpha(H)} = 4^{nu(H)}   for every bipartite graph H.
```

This covers all forests, paths, even cycles, complete bipartite graphs and edgeless
graphs. Verified on all bipartite atlas graphs (26 bipartite among the 52; all match,
with `nu = |V|-alpha`), and on `K_ab` with `a+b <= 8`, `P_1..P_10`, even cycles.

**T7 (cycle exact formula).** For every `C_m`, `m>=3`:

```
P*(C_m) = 2^m  (bit cost m).
```

Upper: every cycle is 3-colourable, so assigning the three balanced matchings along a
proper 3-colouring gives product `2^m`. Lower: if some vertex is constant, its two
neighbours must be discrete (`q=4` each), contributing factor `1*4*4=16`; the
remaining `m-3` vertices form a path whose product is at least `4^{floor((m-3)/2)}`
(by T6 applied to the path). For even `m=2k`, total `>= 2^4 * 2^{2(k-2)} = 2^{2k}`
(for `m=4`, `m-3=1`, factor >=1 gives `2^4`); for odd `m=2k+1`, total
`>= 2^4 * 2^{2(k-1)} = 2^{2k+2} = 2^{m+1} > 2^m`. If no vertex is constant, every
`q_v >= 2`, so product `>= 2^m`. Computed values `C_3..C_12`: 8,16,32,64,128,256,512,
1024,2048,4096.

**T8 (complete graph exact formula).** `P*(K_1)=1`, `P*(K_2)=4`, and for `m>=3`:

```
P*(K_m) = 2^{2m-3}.
```

Upper: three balanced matchings on three vertices and discrete on the remaining
`m-3` vertices (all distinct matchings are pairwise compatible and discrete is
universal): product `2^3 * 4^{m-3} = 2^{2m-3}`. Lower: `alpha(K_m)=1`, so T3 gives
`log2 P >= 2m-3`. Values: `K_3=8, K_4=32, K_5=128, K_6=512, K_7=2048, K_8=8192,
K_9=32768`; the `K_2=4` exception has alpha bound only 1 bit.

**T9 (component factorization).** If `H = H1 disjoint-union H2` then
`P*(H) = P*(H1) * P*(H2)` (constraints decouple and positive integer products
multiply; minimizing independently multiplies minima). Isolated `K1` has `P*=1`
(constant), so `P*(H + K1)=P*(H)`. Note the alpha bound is not monotone under adding
isolates: `alpha` increases by 1 and `|V|` by 1, so `2|V|-3 alpha` decreases by 1
per isolate and becomes negative for `K3` plus 4 isolates (`-1`) while `P*=8` is
unchanged. This is an adversarial edge case for using the bound as a cost predictor.

## 6. Exhaustive small-graph atlas

All 52 unlabeled graphs with `|V| in {1,2,3,4,5}` (counts 1,2,4,11,34) were solved
exactly by branch-and-bound; all 18 with `|V|<=4` were independently cross-checked by
complete enumeration of all `15^{|V|}` assignments (no disagreement). Summary:

- exact product value distribution across the 52 graphs:
  `1:5, 4:10, 8:3, 16:19, 32:12, 64:2, 128:1`;
- all realizations satisfy `P >= collision-budget product >= 2^{alpha bits}`
  (when alpha bits nonnegative) and `P <= 4^{|V|-alpha} <= 4^{|V|}`;
- alpha bound tight on exactly 3 instances: `K3, K4, K5`; the equality condition
  `three disjoint maximum independent sets` matches tightness on all 52;
- sharp collision-budget bound tight on 31 of 52; non-tight instances include `C4`
  (8 vs 16), `P5` (8 vs 16), and several graphs with constants/degree structure;
- all 26 bipartite graphs satisfy `P*=4^{|V|-alpha}` (10 non-bipartite graphs happen
  to coincide with that value too, which does not contradict the theorem for
  bipartite graphs);
- component factorization holds on every disconnected atlas graph;
- forbidding unbalanced binary states raises the optimum on **0** of the 52 graphs.

Total branch-and-bound nodes for the atlas: 799 (cap 2,000,000).

## 7. Uniform binary cap iff 3-colourability

The 8 states with `q<=2` are 1 constant, 3 balanced, 4 unbalanced. Their induced
compatibility graph is exactly `K3` on the three balanced states plus 5 isolated
states (constant and all 4 unbalanced have no q<=2 neighbour, including themselves).
A graph homomorphism `H -> (K3 + isolates)` can map every non-isolated vertex only
into the `K3` component; adjacent vertices get distinct matching colours, i.e. a
proper 3-colouring. Conversely a proper 3-colouring assigns three distinct balanced
matchings and is feasible (isolated vertices may take a constant or any balanced
state). Hence:

```
uniform binary cap feasible on H  <=>  H is 3-colourable.
```

The same equivalence holds when constants are forbidden (`q=2` exactly), since the
`q=2` target is `K3 + 4 isolates`. When `H` is 3-colourable with `z` isolated
vertices, the binary-cap minimum product is exactly `2^{|V|-z}` (constants on
isolates, balanced states on the rest; verified on all atlas 3-colourable graphs, all
`<= 8^m` restricted assignments checked). Example: `K_{2,3}` is 3-colourable, so its
binary-cap optimum is `2^5=32`, while its unconstrained optimum is `4^{5-3}=16`
(constants on the independent side of size 3, discrete on the side of size 2). `K4`
is not 3-colourable, so its binary cap is infeasible, while its unconstrained optimum
is 32 using 3 balanced states plus discrete. Exhaustively, 3-colourability and binary
cap feasibility agree on all 52 atlas graphs.

## 8. Homomorphism and covering-array connections

Realizations on `H` are exactly weighted homomorphisms `H -> C_15` (checked: direct
homomorphism counts equal brute-force feasible-assignment counts for all unlabeled
graphs with `|V|<=3`). Non-discrete cliques in `C_15`: 157 total; maximum size 6
(unique: all six ternary states); balanced `K3` is a maximum binary clique.

For `H=K_m`, a realization is a multiset of `m` partitions with pairwise disjoint
collision sets; equivalently a `4`-row mixed-level array whose columns are the
messages and every pair of columns has injective projection on the 4 rows (two input
rows agree in at most one coordinate). All six ternary states (distinct single pair
collisions) are pairwise compatible, giving a `K6` clique and product `3^6=729`, but
this is not optimal for `K_m`: e.g. for `K_7`, `3^6*4=2916` versus the optimum
`2048` from three balanced states plus four repeated discrete states. Clique
enumeration reproduces `K_m` optima for `m=1..9`.

At the binary level (`q<=2`), the three balanced partitions are columns
`0011, 0101, 0110` on the four input rows, which form the binary orthogonal array
`OA(4,3,2,2)` (each pair of columns contains all four binary patterns exactly once;
distinct rows agree in at most one column). The maximum of 3 binary columns follows
from the binary clique number 3, i.e. the classical `q+1=3` binary Bush/Hadamard
bound for `N=4`. The mixed-level `K_7` witness has row code with every pair of
columns projecting injectively, verified explicitly.

## 9. Dual/algorithmic characterization beyond enumeration

- **Forests:** rooted tree DP over the 15 states, exact `O(|V|*15^2)` operations,
  `dp[v][s] = q_s * prod_{child u} min_{t compatible s} dp[u][t]`. Verified against
  the bipartite formula on all atlas forests and paths `P_1..P_10`
  (`P*(P_m)=4^{floor(m/2)}`).
- **Cycles:** fixed-first-state path DP `O(m*15^3)`; verified against `2^m` for
  `m=3..12` and against branch-and-bound for `m<=5`.
- **General graphs:** exact branch-and-bound with admissible lower bound: for each
  unassigned vertex compute the minimum `q` among allowed states compatible with
  already-assigned neighbours; on a greedy matching of the remaining induced graph
  multiply `max(4, minq_u*minq_v)` for matched pairs and `minq` for unmatched
  vertices. Admissibility: actual `q>=minq` per vertex, and every compatible matched
  pair has product at least 4. Node cap 2,000,000; all reported certificates have
  `cap_hit=False`. Cross-checked against brute force on all unlabeled graphs with
  `|V|<=4`.
- **Dual bounds:** the alpha bound (from six independent sets `S_p`, T3) and the
  sharp collision-budget integer program (T5). They are lower bounds; neither is an
  exact general characterization (`C4`, `P5`, Grötzsch show positive gaps).
- No polynomial general algorithm is claimed: binary-cap feasibility encodes
  3-colourability (NP-complete in general), and general weighted homomorphism
  optimization to the fixed 15-state target with unary weights need not be tractable.

## 10. Adversarial edge cases

- **Isolated vertices:** `P*(H + K1)=P*(H)` by T9; `K3 + t isolates` has exact
  product 8 for `t=0..4`, while alpha bound bits are `3-t` (becomes `-1` at `t=4`).
  Empty graphs `m=1..6` have `P*=1` (all constants), `alpha=m`, alpha bits `-m`,
  collision budget product 1.
- **Constants:** constant is compatible only with discrete; constant forcing lemma:
  every neighbour of a constant vertex is discrete. `P3` has unique optimum
  `(constant, discrete, constant)` product 4; stars `K_{1,k}` have optimum 4 for
  `k=1..4` (centre discrete, leaves constant); `K_{2,3}` optimum 16 via 3 constants
  + 2 discrete. Forbidding constants raises `P3` 4->8, `K_{1,4}` 4->32, `K_{2,3}`
  16->32 (but `K4` stays 32). Any model restricting `q>=2` misses these optima.
- **Small exceptions:** `K1=1`, `K2=4` versus `2^{2m-3}` giving `1/2` and `2`;
  the complete-graph theorem is stated for `m>=3` with explicit `K1/K2` cases.
- **Cycles:** `C4` refutes budget sufficiency (8 vs 16); `C5` has budget=exact=32
  but alpha bound only 4 bits vs exact 5 bits; `C3=8` is alpha-tight.
- **Unbalanced binary:** no `q<=2` compatible neighbour; not subset-dominated among
  `q<=2`; feasible but non-optimal witness on `K2`: unbalanced + compatible ternary
  gives product 6 (exact `K2` optimum 4). Exhaustively no graph with `|V|<=5`
  requires unbalanced states in an optimum; general statement open/conjectural.
- **Relabelling and duplicate edges:** canonical graph normalization ignores
  duplicate edges; vertex relabelling leaves `P*` invariant (checked).
- **Loops:** outside the simple-graph model; if a self-loop were added, the vertex
  would be forced to discrete (`q=4`), noted as a convention rather than modelled.

## 11. Grötzsch/Mycielski, local-vs-global and girth scope

**Mycielski construction and proof.** Given `G` on `m` vertices, `mu(G)` has
vertices `v_i` (original), `u_i` (shadows), and apex `w`; edges are `v_i v_j` for
`ij in E(G)`, `u_i v_j` and `u_j v_i` for `ij in E(G)`, and `w u_i` for all `i`.
Then `|V(mu(G))|=2m+1`, `|E(mu(G))|=3|E(G)|+m`.

- *Triangle-free preservation:* `w` only sees the independent shadow set; a triangle
  on originals would be in `G`; a triangle using one shadow `u_i` and two originals
  `v_j, v_k` would require edge `v_j v_k` and `i` adjacent to both `j,k`, i.e. a
  triangle in `G`; two shadows are non-adjacent.
- *`chi(mu(G)) = chi(G)+1`:* upper bound: colour `v_i` and `u_i` with the same
  colour of a proper `chi(G)`-colouring of `G`, and give `w` a new colour. Lower
  bound: suppose `mu(G)` has a `c`-colouring; let the colour of `w` be `c`. No `u_i`
  has colour `c`. Recolour each `v_i` of colour `c` by the colour of `u_i` (which is
  in `1..c-1`), keeping other `v_i` colours. For an edge `v_i v_j` of `G`, if one
  endpoint was recoloured, `u_i` is adjacent to `v_j` in `mu(G)`, so their colours
  differ; if neither was recoloured, original properness suffices. This is a proper
  `(c-1)`-colouring of `G`, so `chi(G) <= c-1`.

Hence `mu^t(C5)` (`t>=0`) is connected, triangle-free and has
`chi = 3+t`. For `t>=1`, `chi>=4`, so it is not 3-colourable and its uniform binary
cap is infeasible, while every radius-1 ball is a tree/star (triangle-free
neighbourhoods are independent) and thus locally binary-cap feasible. This is a
scalable connected **triangle-free** local-vs-global separation at radius 1. (Girth
remains 4 for `t>=1`: `mu(G)` with minimum degree at least 2 contains a 4-cycle
`w-u_i-v_j-u_k-w` for two neighbours `i,k` of `j`, and `mu^t(C5)` contains `mu(C5)`
as an induced subgraph.)

**Girth local theorem.** If `2r+1 < girth(H)`, then no cycle lies inside a radius-`r`
ball around any vertex (a cycle through a vertex at distance `<=r` on both sides
would have length `<=2r+1`), so every radius-`r` ball is a tree and hence
3-colourable. Local tree feasibility at radius `r` therefore cannot certify global
3-colourability. Verified on cycles `C_3..C_9` for all valid `(r,center)` pairs and
on Grötzsch radius 1.

**Grötzsch graph `mu(C5)` exact certificate.** `m=11`, 20 edges, connected,
triangle-free, girth 4, `alpha=5`, 4-chromatic (`k=3` infeasible in 78 backtracking
nodes; `k=4` feasible in 12 nodes), 4-critical (all 11 vertex-deleted induced
subgraphs 3-colourable, 132 nodes total), all 11 radius-1 balls are trees, binary cap
infeasible. Exact branch-and-bound optimum `P*=4096=2^12` (429 nodes, no cap hit),
while alpha bound is `2^7` and sharp collision-budget bound `2^9`; constant/discrete
upper bound `4^{11-5}=2^12` equals exact, attained by the 4-colouring with one
discrete vertex.

**`mu^2(C5)` structural certificate.** `m=23`, 71 edges, connected, triangle-free,
girth 4; `k=3` infeasible (231 nodes), `k=4` infeasible (32363 nodes), `k=5`
feasible (24 nodes), certifying `chi=5` directly in caps.

**High-girth scope (open).** No connected scalable family with girth `>=5` and
infeasible binary cap is constructed in this lane. Classical Erdős high-girth
high-chromatic existence is context only (no external retrieval), not lane evidence.
A bounded exact construction/family with girth `>=5` remains open (T14).

## 12. Open problems and residual risks

1. **General exact `P*(H)`** for arbitrary `H` (outside complete graphs, bipartite
   graphs, cycles and disjoint unions) is open; no closed form or polynomial
   algorithm is claimed (T15).
2. **Unbalanced-binary elimination**: checked for all `|V|<=5`, but whether every
   graph has an optimum without unbalanced binary states is open/conjectural (T16).
3. **High-girth scalable family** with girth `>=5` and infeasible binary cap is not
   constructed; only triangle-free scalable Mycielski and finite girth-4 Grötzsch are
   certified (T14).
4. The sharp collision-budget bound is not exact (`C4` 8 vs 16, `P5` 8 vs 16,
   Grötzsch 512 vs 4096); a stronger dual or exact characterization remains open.
5. All finite atlas and colouring certificates are bounded by declared caps and prove
   only finite instances; the all-`m` theorems (T2-T11, T13) are analytic proofs.
6. No priority or literature novelty claim is made; classical background (König,
   Mycielski, Erdős, orthogonal arrays) is named only as context.
7. No floats, RNG, clock, third-party library or sibling-lane import used anywhere;
   log2 costs are symbolic and every comparison is exact integer arithmetic.

## 13. Claim index

`claims.tsv` records 14 claims (`R20GT-01`..`R20GT-14`) covering: exact contract and
catalogue; partition/collision structure; weighted inequality and alpha bound;
equality characterization; collision-budget relaxation and converse refutation;
bipartite/cycle/complete/factorization exact theorems; exhaustive atlas; binary-cap
iff 3-colourability; homomorphism/OA connections; dual/algorithmic solvers;
adversarial edge cases; Grötzsch/Mycielski local-vs-global; high-girth/open scope and
honest status ledger.
