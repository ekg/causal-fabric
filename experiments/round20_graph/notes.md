# Round-20 lane `round20_graph` — four-state graph-partition model

Lane: `round20_graph` (prefix `R20GRAPH-`), owner `round20-graph`, Round 20.
Scope: a self-contained exact-arithmetic lane for the **four-state graph model**:
each vertex chooses a partition of `X = range(4)`; each graph edge demands
`meet(pi_u, pi_v) = discrete`.  We establish the binary-cap/3-coloring
equivalence, the collision-set formulation and independence-number bounds, the
sharp profile relaxation, exact small-graph certificates, the high-girth
local/global separation, the `b^2` extension, and the `GF(2^t)` projective
t-copy joint-encoding question with explicit proved-vs-open boundaries.

All arithmetic is exact: Python `int`, `fractions.Fraction`, GF(2) polynomial
vectors and integer bitmasks.  Costs are stored as exact integer class-count
products `prod_v q_v` (log cost `sum log2 q_v`) or exact integer ceiling-bit
sums.  No floating point, no RNG, no clock, no third-party library, no
sibling-lane import.  All finite searches are bounded by `sections.CAPS`.

## 1. Provenance and arithmetic contract

This worker subagent had no live web-search tool; no search response ids are
fabricated.  `sections.STARTUP_PROVENANCE` records background references used
only for existence statements (LPS1988, HOFFMAN1970, FRIEDMAN2008, ERDOS1959,
BUSH1952) with theorem statements and caveats.  These high-girth existence
references are now cross-checked in the Round-20 prior-art verified source
ledger (`experiments/round20_prior_art`), where `LPS1988` is a scanned
author PDF without a text layer, `STIER_LPS_NOTES` and `FRIEDMAN2008` have
fetched text quotes, `HOFFMAN1970` is metadata-only corroborated by
`SPIELMAN_SAGT2025`, and `ERDOS1959` is a fetched scanned PDF.  Every
quantitative bound used for a lane claim is proved below from scratch, except
the explicitly labelled conditional existence of connected graph families with
`girth -> infinity` and `alpha/|V| -> 0`; no constructive such family is built
here.  The averaging bound needed in Section 12 is re-proved here.

## 2. Model and collision catalog

A partition `pi` of `X = {0,1,2,3}` is identified with its **collision set**

    C(pi) = { {x,y} : 0 <= x < y <= 3, pi(x) = pi(y) } subset of the 6 unordered pairs.

`core.py` builds all 15 restricted growth strings (`Bell(4) = 15`) and verifies
that `pi -> C(pi)` is a bijection onto

* `empty` (discrete, q=4, 1 partition),
* 6 singletons `{ij}` (q=3, 6 partitions),
* 3 perfect matchings `{01,23}, {02,13}, {03,12}` (balanced binary, q=2, 3 partitions),
* 4 triangles (unbalanced binary, q=2, 4 partitions),
* full `K_4` (constant, q=1, 1 partition).

Key equivalence (proved and verified for all 15x15 pairs against explicit
meet of restricted growth strings):

    meet(pi_u, pi_v) = discrete   <=>   C(pi_u) & C(pi_v) = 0.

Indeed, a pair `{x,y}` is identified in the common refinement iff it is
identified by both partitions.

For graph `H=(V,E)` a feasible assignment is `v -> C(pi_v)` such that adjacent
collision sets are disjoint.  Isolated vertices have no constraints; the
constant partition `q=1` has cost 0 (log product factor 1) and is always optimal
there unless a cap forbids it.

* Exact log-product cost: `C_log(H) = min sum_v log2 q_v = log2 min prod_v q_v`.
* Ceiling-bit cost: `C_ceil(H) = min sum_v ceil(log2 q_v)`.

## 3. Dominated/unbalanced behavior

Representative compatibility counts (`checks.collision_catalog`,
`checks.unbalanced_and_weighted`):

| kind | q | collision size | compatible masks | compatible kinds |
|---|---|---|---|---|
| constant | 1 | 6 | 1 | discrete only |
| discrete | 4 | 0 | 15 | all |
| singleton | 3 | 1 | 10 | singletons, 2 matchings, 2 triangles, discrete |
| balanced binary | 2 | 2 | 7 | 2 matchings, 4 singletons, discrete |
| unbalanced binary | 2 | 3 | 4 | discrete, 3 star singletons |

No partition is **pointwise dominated** by another in the order `q' <= q` and
`C' subseteq C`: checked over all 15x15 pairs (`strict_pointwise_dominated_pairs = []`).
Unbalanced triangles are nevertheless severely constrained: an unbalanced
vertex has all neighbours discrete or singleton pairs in the 3-edge star which
is the complement of its triangle.

Finite exhaustive evidence: on all 52 unlabeled graphs with `n <= 5`, all 23
named solver graphs (`n <= 11`), and both cost conventions, forbidding
unbalanced binary partitions never changes the exact minimum; and among all
55800 feasible assignments for `n <= 4`, no optimal assignment uses one.
Whether unbalanced partitions can ever be strictly necessary is left open
(claim R20GRAPH-10, conjectural); a higher-vertex gadget forcing neighbours to
cover the complement star is not ruled out.

## 4. Uniform binary cap `q_v <= 2` iff 3-colorable

Suppose `q_v <= 2` on every non-isolated vertex (isolated vertices are free).

* A non-isolated vertex cannot have `q=1` (constant): its collision set is all
  6 pairs, which intersects every `q <= 2` collision set (discrete `q=4` is
  excluded by the cap).
* A non-isolated vertex cannot use an unbalanced triangle: a triangle
  intersects all 3 matchings and all other triangles and the constant, so it
  has no compatible partner with `q <= 2`.
* Hence every non-isolated vertex uses one of the 3 balanced matchings.  Two
  matchings are disjoint iff distinct.

Therefore a feasible cap assignment is exactly a proper 3-coloring of `H` with
the three matchings as colors; isolated vertices take the constant `q=1`.
Conversely a 3-coloring assigns distinct matchings on adjacent vertices and is
feasible.  When feasible, the optimal cap cost is `prod 2 = 2^{#active}`
(log cost `#active`, ceiling cost `#active`).

Exhaustive certificates: all 52 unlabeled graphs `n <= 5`, all 24 named graphs,
and all feasible binary-cap assignments for `n <= 4` verify the equivalence and
the all-balanced-matching property.  Witnesses: `K3` -> three matchings product
8; `K4` infeasible; `K5` infeasible; `C5` feasible; `K1,3` binary-cap product
16 vs unrestricted optimum 4 (center discrete + leaf constants); `K3` plus an
isolated vertex has product 8 and the isolated vertex gets the constant.

## 5. Collision inequality and sharp profile relaxation

For every unordered state pair `p`, define `V_p = {v : p in C(pi_v)}`.  If
`u,v` are adjacent then `C(pi_u) & C(pi_v) = 0`, so not both are in `V_p`;
hence `V_p` is independent and `|V_p| <= alpha(H)`.  Summing over the 6 pairs:

    sum_v |C(pi_v)| = sum_p |V_p| <= 6 alpha(H),
    sum_v a(q_v) <= sum_v |C(pi_v)| <= 6 alpha(H),

with `a(q) = min |C(pi)|` over `q`-class partitions: `a(1)=6, a(2)=2, a(3)=1, a(4)=0`.
This is valid for every feasible assignment; verified on all 55800 feasible
assignments `n <= 4`.  Equality holds e.g. for `K_n` (`n >= 3`).

**Profile relaxation.**  With `N` vertices and `alpha = alpha(H')` (reduced
active graph), minimize `prod q^{n_q}` (log mode) or `sum n_q ceil(log2 q)`
(ceiling mode) over integer counts `n_q >= 0`, `sum n_q = N`,
`sum n_q a(q) <= 6 alpha`.  Exact enumeration (`N <= 9`, both modes, exact
size profiles `N <= 6`) gives the closed form

    E(N, alpha) = 2N - 3 alpha               if 3 alpha <= N,
                  ceil(3(N - alpha)/2)       otherwise,

with minimum product `2^E` and minimum ceiling sum `E`; optimal profiles use
only `q in {1,2,4}`.  Proof sketch: per-vertex saving `2 - log2 q` is
`(2,1,2-log2 3,0)` at collision cost `(6,2,1,0)`; `q=2` is best per collision
(`1/2`), `q=1` saves 2 per vertex but costs 6; an integer LP over
`(n_1,n_2)` gives saving `min(3 alpha, floor((3 alpha+N)/2))` when
`alpha <= N`, yielding the formula.

Verified lower bound on every exact catalog/named graph; equality holds e.g.
for `K_n`, stars `K_{1,k}`, `C_3`, `C_5`, triangular prism; strict gaps exist
because the relaxation sees adjacency only through `alpha` (see Section 7).

## 6. Candidate `2|V| - 3 alpha(H)`

Pointwise for every partition: `2 - log2 q <= |C(pi)|/2` (values: q=1: 2<=3;
q=2 balanced 1<=1, unbalanced 1<=1.5; q=3: 0.415<=0.5; q=4: 0<=0).  Hence for
any feasible assignment on the reduced active graph `H'` (`N=|V(H')|`,
`alpha'=alpha(H')`):

    C_log(H) >= 2N - (1/2) sum_v |C(pi_v)| >= 2N - 3 alpha'.

So `2|V'| - 3 alpha'` is a **valid lower bound** (and the same for ceiling
cost), verified on all catalog and named graphs.  It is:

* **tight** for `K_n` (`n >= 3`): exact `2n-3` bits, attained by 3 binary
  matchings + `n-3` discrete vertices, with collision equality `sum a = 6 = 6 alpha`;
  also tight for triangular prism and for 3-colorable graphs with `alpha=N/3`;
* **not an upper bound**: `K_2` has bound 1 but exact cost 2 bits; `C_4` bound
  2 vs exact 4; `C_6` bound 3 vs exact 6; Petersen bound 8 vs exact 10; `W_5`
  bound 6 vs exact 7;
* **not sharp** when `alpha > N/3`: `C_6` has candidate 3, profile `E=5`, exact
  ceiling 6; `W_5` has candidate 6 = `E=6` but exact 7 (profile gap).

The correct sharp profile statement is `E(N, alpha) >= 2N - 3 alpha`.

## 7. Exact small-graph catalog and certificates

All 52 unlabeled graphs `n <= 5` and 23 named graphs with exact unrestricted
solver (`n <= 11`) were solved for both conventions; the solver is cross-checked
against exhaustive assignment enumeration for `n <= 4` (and weighted for
`n <= 3`).  Selected exact values (products; bit cost = log2 product where a
power of two):

| graph | alpha | binary cap product | exact product | exact ceiling |
|---|---|---|---|---|
| `K_2` | 1 | 4 | 4 | 2 |
| `K_3` | 1 | 8 | 8 | 3 |
| `K_4` | 1 | infeasible | 32 | 5 |
| `K_5` | 1 | infeasible | 128 | 7 |
| `K_6` | 1 | infeasible | 512 | 9 |
| `K_7` | 1 | infeasible | 2048 | 11 |
| star `K_{1,3}` | 3 | 16 | 4 | 2 |
| `C_5` | 2 | 32 | 32 | 5 |
| `C_6` | 3 | 64 | 64 | 6 |
| `W_5` | 2 | infeasible | 128 | 7 |
| triangular prism | 2 | 64 | 64 | 6 |
| Petersen | 4 | 1024 | 1024 | 10 |
| Groetzsch | 5 | infeasible | 4096 | 12 |
| Heawood | 7 | 16384 | not run (cap) | not run |

Heawood invariants: `n=14`, girth 6, bipartite (`chi=2`), `alpha=7`; its binary
cap product is `2^14` and full unrestricted search was not run within the
declared node/time budget (marked `full_exact_solver_run: false`).

Equality/strictness for the profile relaxation `E`: equality for `K_n`
(`n>=2`), stars `K_{1,k}`, `C_3`, `C_5`, triangular prism; strict for `C_6`
(`E=5`, exact 6), `C_7` (`E=6`, exact 7), `K_{2,3}` (`E=3`, exact 4), `W_5`
(`E=6`, exact 7), `K_{3,3}` (`E=5`, exact 6), Petersen (`E=9`, exact 10),
Groetzsch (`E=9`, exact 12).

## 8. Weighted characterization

For positive integer weights `w_v`, define `alpha_w(H)` as the maximum weight
independent set.  The same independent-set argument gives
`sum_v w_v |C(pi_v)| <= 6 alpha_w(H)` and `sum_v w_v a(q_v) <= 6 alpha_w(H)`,
and the pointwise saving bound gives

    C_w(H) = min sum_v w_v log2 q_v >= 2W - 3 alpha_w(H),   W = sum_v w_v,

and the same bound for weighted ceiling cost.  Verified on all unlabeled graphs
`n <= 5` with weights `(1,...,n)`; weighted solver matches exhaustive
enumeration for `n <= 3`.  Sample `K_4`, weights `(1,2,3,4)`: `alpha_w=4`,
`W=10`, bound 8, exact min product 2048 (ceiling 11).  The sharp weighted
analogue of `E(N,alpha)` is not determined here (open).

## 9. High-girth connected graphs: local vs global

**Implication proved in-lane.**  If `girth(H) > k`, every induced subgraph
`H[S]` with `|S| <= k` is acyclic (a cycle in `H[S]` would be a cycle in `H` of
length `<= |S| <= k`), hence a forest, hence bipartite.  A bipartition plus
two distinct balanced matchings gives the uniform binary cap with cost
`2^{#nonisolated}` product, i.e. at most `|S|` bits (`<= 1` bit/vertex locally).
Globally, `C_log(H) >= E(N,alpha) >= 2N - 3 alpha` when `alpha <= N/3`; if
`alpha/|V| -> 0` along a family, global cost per vertex tends to 2 while every
induced `<= k` subgraph costs at most 1 bit/vertex (factor `2 - o(1)`).

**Existence (conditional, cited and source-ledger cross-checked).**  `LPS1988` gives connected `(p+1)`-regular Ramanujan
graphs (all nontrivial eigenvalues `<= 2 sqrt(p)` in absolute value) with girth
growing logarithmically in the number of vertices; `HOFFMAN1970` (inequality
corroborated by `SPIELMAN_SAGT2025` Theorem 19.3.1) then gives

    alpha(G)/n <= (-lambda_min)/(d - lambda_min) <= 2 sqrt(d-1)/d -> 0

as `d = p+1 -> infinity` (taking `p -> infinity` along primes while `n -> infinity`
makes girth -> infinity too).  `FRIEDMAN2008` (random d-regular eigenvalues)
and `ERDOS1959` (probabilistic high-girth high-chromatic graphs) are recorded as
secondary existence routes.  None of these external theorems is re-proved or
constructively instantiated; the resulting high-girth separation is therefore
conditional on the cited source ledger and is not claimed as an independent
scalable construction.

**Scope limits.**  Subject to the cited source-ledger existence input, the
conditional separation is between induced-subgraph local feasibility/cost and
global cost.  It does **not** separate overlapping
marginal hierarchies, and it does **not** prove new global
independence-number bounds (it relies on the cited `alpha/|V| -> 0` families).
Finite high-girth graphs do not themselves show ratio 2: Petersen (`n=10`,
girth 5, `alpha/n=2/5`, `alpha <= N/3` fails) has `E=9`, exact 10 bits;
Heawood (`n=14`, girth 6, `alpha/n=1/2`, bipartite) has `E=11` and binary-cap
14 bits.

Finite checks: for all catalog and named graphs, every induced subgraph on
`< girth` vertices is a forest; for subsets up to size 4 on graphs `n <= 10`
the binary-cap product is exactly `2^{#nonisolated(H[S])} <= 2^{|S|}`.

## 10. `b^2` extension (general state space)

State space `X_b = range(b^2)`; collision sets are subsets of `C(b^2,2)` pairs.
Let `a_b(q)` be the minimum number of identified pairs of a `q`-class partition:
balanced block sizes minimize (convexity of `C(s,2)`), formula in `core.a_b`.
For every state pair `p`, `V_p` is independent, so

    sum_v |C(pi_v)| <= C(b^2,2) * alpha(H).

With `c_b = max_q (2 log2 b - log2 q)/a_b(q)`,
pointwise saving `log2(b^2/q) <= c_b |C(pi_v)|` gives

    C_b(H) >= log2( b^{2N} / r_b^{K alpha(H)} ),   r_b = b^2/q_best, K = C(b^2,2)/a_b(q_best).

Exact constants (`core.best_collision_constant_b`, pointwise inequality
verified for every `q` by exact rational exponent comparison):

| b | best q | a_b(q) | r_b | K | bound consequence |
|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 3 | `2N - 3 alpha` |
| 3 | 5 | 4 | 9/5 | 9 | `log2(9^N / (9/5)^{9 alpha})` |
| 4 | 8 | 8 | 2 | 15 | `4N - 15 alpha` |
| 5 | 13 | 12 | 25/13 | 25 | `log2(25^N / (25/13)^{25 alpha})` |

Local forest construction: the row and column partitions of `[b]x[b]` are
orthogonal `b`-class partitions (verified for `b=2,3,4`), so alternating them
on a bipartition assigns every forest vertex `q=b` at cost `log2 b` per vertex
(`<= log2 b` per vertex locally).  Exact bounded profile relaxations for `b=2,3,4`
are recorded in `checks.b2_local_and_global_collision`.

## 11. t-copy joint encoding, `GF(2^t)` projective directions, open status

For `b = 2^t`, identify `range(4^t)` with `GF(2^t)^2` (states `x*q + y`).
The functionals `L_c(x,y) = x + c*y` (`c in GF(2^t)`) and `L_inf(x,y) = y`
give `q+1` partitions into `q = 2^t` classes; distinct directions are linearly
independent over `GF(2^t)`, so their meet is discrete.  `core.gf_projective_direction_partitions`
builds them with exact GF(2) polynomial arithmetic (`t=1..4`), verifies the
field axioms, class counts `q`, and pairwise disjointness; `t=1` reproduces the
three balanced matchings.

**Bush-type upper bound (re-proved).**  For `m` pairwise orthogonal `q`-class
partitions of `q^2` points, let `pi_i` have class counts `q`.  Counting
agreeing unordered input pairs across coordinates gives the pair-agreement
inequality `sum_i 1/q_i <= 1 + (m-1)/q^2` (for `q_i = q`): on one hand every
pair of points agrees in at most one coordinate, and on the other hand
Cauchy-Schwarz bounds the agreeing-pair count of each partition from below by
`(n^2/q_i - n)/2` with `n = q^2`.  Substituting `q_i = q` yields
`m/q <= 1 + (m-1)/q^2`, hence `m(q-1) <= q^2-1 = (q-1)(q+1)`, so `m <= q+1`.
Thus the graph `G_b` of `b`-class partitions with orthogonality edges has
clique number `b+1`.

**Consequences.**
* `(b+1)`-colorable `H` is feasible under uniform `q=b` cap via the `b+1`
  directions at cost `t` bits/vertex (verified constructively for `b=2` and
  `b=4` cliques up to `K_5`).
* For `b=2`, the only `q<=2` masks compatible in pairs are the 3 matchings, so
  the orthogonality graph is `K_3` and feasibility is exactly 3-colorability.
  For `b>=4`, feasibility is homomorphism to `G_b`; we only know
  `omega(G_b)=b+1`, and whether `chi(G_b)=b+1` (which would give equivalence
  with `(b+1)`-colorability) is **open**.
* **Fractional perfect matching bound:** for any edge `(u,v)`,
  `q_u q_v >= b^2`; summing with fpm weights `x_e`, `sum_{e∋v} x_e = 1`, gives
  `sum_v log2 q_v >= |V| log2 b `.  If `chi(H) <= b+1`, the direction
  construction attains it, so `C_b(H) = t |V|` exactly.
* For cliques `K_n` with `n >= b+2`, `C_b(K_n) > t n` (fpm equality on a clique
  forces all `q_v=b`, but `n` pairwise orthogonal `b`-class partitions exceed
  the Bush bound `b+1`).

**Exact/open certificates for `b=4` (`t=2`).**  `K_3`: exact 6 bits; `K_4`:
exact 8 bits; `K_5`: exact 10 bits (fpm lower bound + constructive direction
assignment).  `K_6`: fpm lower bound 12 bits, exact profile relaxation lower
product 10000, upper construction (5 spread directions + 1 discrete `q=16`)
product `4^5 * 16 = 16384`; hence `10000 <= P*(K_6) <= 16384`
(`13 < C <= 14` bits), exact value **open**.  `K_7`: profile lower 108000,
upper `4^5 * 16^2 = 262144`, exact **open**.

**What is proved vs open.**
* Proved: GF(2^t) direction construction; Bush `m<=b+1`; `(b+1)`-colorable
  implies feasible; b=2 equivalence with 3-colorability; fpm lower bound;
  exact equality for fpm graphs with `chi <= b+1`; strictness for cliques
  `n >= b+2`; exact `b=4` values for `K_3,K_4,K_5`.
* Open: `chi(G_b)=b+1` for `b>=4`; exact `C_4(K_6), C_4(K_7)`; general exact
  `C_b(H)` for fpm graphs with `chi > b+1`; existence of `q+1` pairwise
  orthogonal `q`-class partitions for non-prime-power `q`; nonlinear mixed
  profile gains; eliminability of unbalanced binary partitions (R20GRAPH-10).

## 12. Files, reproduction, and caps

* `core.py` — exact collision catalog, graph invariants, exact solver (with
  orbit symmetry and lower-bound pruning), profile relaxations, weighted
  bounds, fpm solver/criterion, GF(2^t) constructions.
* `sections.py` — `CAPS`, definitions, theorems, provenance, 12 checks.
* `run_all.py` — writes `data/results.json` and `manifest.json` with SHA-256
  hashes of all lane sources, `notes.md`, `claims.tsv`, and the test file.
* `notes.md`, `claims.tsv` — this document and the 16-row claim ledger.
* `tests/test_round20_graph.py` — targeted hygiene, schema, manifest and exact
  core tests.

Reproduce full lane:

    python3 -m experiments.round20_graph.run_all
    python3 -m pytest -q tests/test_round20_graph.py

Declared caps (`sections.CAPS`): exhaustive unlabeled graphs `n <= 5` (52
graphs); named solver graphs `n <= 11` (23 graphs; Heawood n=14 not full-solved);
exact solver node cap 600000 per graph (certified unused on all listed solver
graphs); feasible-assignment enumeration `n <= 4` (55800 total); profile
enumeration `N <= 9`; GF(2^t) `t <= 4` (256 states).
