# Round-19 lane `round19_gap` — notes and proofs

Lane: `round19_gap` (prefix `R19GAP-`), owner `round19-gap`, Round 19.
Scope: necessary organization — a rigorous local relaxation of finite DAG deterministic
partition-network realizability, the resulting **organization gap**
`Δ = C_realizable − C_local_bounds`, exact minimal incompatible partition systems, tractable
exact cases (`Δ = 0`), positive-gap cases, a scalable product family with unbounded gap, and
composition/regularization behaviour.

All arithmetic is exact: `int`, `fractions.Fraction`, GF(2) vectors, and symbolic `log2` of exact
rational class-count products compared by exact integer exponentiation. No floats, no RNG, no
clock, no third-party library, no sibling-lane import.

## 1. Startup provenance and sources

`web_search` was executed before any lane edit (response ids `my1iy9vf0jl2jg`, `my1j4e4h1wdskk`)
on: network coding / multicast max-flow-min-cut (ACLY2000), partition bounds / graph entropy /
distributed function computation (JK2010, KORNER1973), orthogonal arrays and the Bush bound
(BUSH1952), Gács–Körner common information and Witsenhausen zero-error side information
(GK1973, WITSENHAUSEN1976). Exact citations, URLs, DOIs, theorem statements and caveats are
recorded in `data/results.json` under `startup_provenance` and in check
`primary_sources_ledger`. Sources are cited background only: **every quantitative bound used in
this lane is proved from scratch below**, and no finite check is promoted to an asymptotic
theorem.

## 2. Model (instantiation of the Round-19 BRIEF, Section 1)

Let `X = range(n)`, `n = |X|`, and let partitions of `X` be canonical restricted growth strings
(`Bell(4)=15`, `Bell(5)=52`, `Bell(6)=203`).

* A **message** on edge `e` is a finite map `m_e: X → A_e` with `A_e = image(m_e)`, identified with
  its kernel partition `π_e` of `X`. Class count `q_e = |π_e| = |A_e|`; exact cost `log2 q_e` bits;
  declared scalar cost `C = Σ_e log2 q_e = log2 Π_e q_e` over all declared edges.
* Order: `π ≤ σ` iff `π` refines `σ` (every `π`-class is contained in a `σ`-class). **Meet** `∧` =
  common refinement (finer, more classes); **join** `∨` = common coarsening (coarser, fewer
  classes; the Gács–Körner common part of two messages).
* A **network** is a finite DAG with one boundary **source** vertex `s` holding all of `X`, internal
  vertices `v` with `In(v)`, `Out(v)`, and boundary **outputs** `j` with `In(j)` and required kernel
  `ker F_j`. Free **fan-out**: one outgoing message may be copied to several heads (charged once).
* A **realization** assigns partitions `π_e` to all edges such that
  1. *vertex*: `meet_{i ∈ In(v)} π_i ≤ π_e` for every internal `v` and `e ∈ Out(v)` (the outgoing
     message factors through the joint incoming tuple);
  2. *output*: `meet_{i ∈ In(j)} π_i ≤ ker F_j` for every output boundary `j`;
  3. *capacity*: `q_e ≤ cap_e` (alphabets normalized to images).
  The source's out-edges are unconstrained partitions of `X` (the source holds `X`).
* `C_realizable` = minimum of `log2 Π_e q_e` over global realizations; equivalently
  `log2 P*` with `P* = min Π_e q_e ∈ ℤ`, computed exactly by bounded enumeration.

**Nonnegativity principle.** A relaxation is valid iff every global realization induces a feasible
relaxed object whose relaxed value is at most the realized cost. Then
`C_local_bounds ≤ C_realizable` and `Δ = log2(P*/B*) ≥ 0`.

## 3. Declared local relaxations (each proved valid)

**R1 — separator/cut scalar LP (bits).** Variables `b_e ∈ ℚ_{≥0}`. Constraints:
`b_e ≤ log2 cap_e`; `b_e ≤ Σ_{i∈In(v)} b_i` for internal `v`, `e ∈ Out(v)`; and
`Σ_{e∈A} b_e ≥ log2 |ker F_j|` for every output `j` and every **minimal edge separator** `A` of
`source → j` (an edge set meeting every directed source-to-`j` path). Objective `min Σ_e b_e`.
*Validity:* if `A` separates `source` from `j`, topological induction shows every message arriving at
`j` is a function of the messages on `A`; hence `meet_{e∈A} π_e ≤ ker F_j`, so
`Π_{e∈A} q_e ≥ |ker F_j|` and `Σ_{e∈A} b_e ≥ log2|ker F_j|`. Coarsening: `q_e ≤ Π_{i∈In(v)} q_i`.
Caps and nonnegativity are immediate. ∎
This is the single-shot deterministic partition analogue of the network-information-flow cut-set
bound (ACLY2000); with several outputs sharing edges it is a multicommodity-style LP, strictly
stronger than a per-output min-cut.

**R3 — dominator–meet bound added to R1.** For an internal vertex `v`, let `Dom(v)` be the set of
outputs every source-to-`j` path passes through. Then
`Σ_{i∈In(v)} b_i ≥ log2 |meet_{j∈Dom(v)} ker F_j|`.
*Validity:* every message downstream of `v` is a coarsening of `J_v = meet_{i∈In(v)} π_i`
(induction: functions of coarsenings are coarsenings); the meet of coarsenings of `J_v` is a
coarsening of `J_v`; and the output meet dominates `ker F_j`, i.e. `J_v ≤ meet_{j∈Dom(v)} ker F_j`,
so `|J_v| ≥ |meet_{j∈Dom(v)} ker F_j|`. Finally `|J_v| ≤ Π_{i∈In(v)} q_i`. ∎
(The source vertex is exempt: its joint information is the discrete partition on `X`, so the
constraint is vacuous.)

**R2 — incidence-decoupled relaxation.** Give each `(vertex, edge)` incidence its own shadow budget
`b_{v,e}` and each edge a charge `m_e ≥ b_{v,e}`; impose the local constraints per vertex only
(output: `Σ_{In(j)} b ≥ log2|ker F_j|`; internal: `b_{v,e} ≤ Σ_{In(v)} b_{v,i}`; source: none);
objective `min Σ m_e`. *Validity:* a global realization with `b_{v,e} = m_e = log2 q_e` is feasible.
For 2-layer networks (no internal vertices) eliminating shadows gives `m_i + m_j ≥ log2|ker|` per
output, identical to R1, so `R2 = R1` there. ∎

**R4 — pair-agreement (Plotkin/Bush-type) averaging inequality.** Let `π_1,…,π_m` be partitions of
an `n`-set with `π_i ∧ π_j` discrete (pairwise injective) for all `i≠j`, class counts `q_i`.
Then `Σ_i 1/q_i ≤ (n−1)/n + m/n`, and more generally for a graph `G` of constrained pairs,
`Σ_i 1/q_i ≤ α(G)(n−1)/n + m/n` plus the clique inequalities.
*Proof:* the code words `c(x) = (π_1(x),…,π_m(x))` have the property that two distinct words agree
in at most one coordinate (else some pair map is not injective). Count agreeing incidences
`A = Σ_i Σ_{blocks B} C(|B|,2) = #{(x<y, i) : π_i(x)=π_i(y)}`. On one hand `A ≤ C(n,2)`; on the
other `Σ_{blocks B} C(|B|,2) = (Σ_B |B|² − n)/2 ≥ (n²/q_i − n)/2` (Cauchy–Schwarz). Hence
`Σ_i (n²/q_i − n) ≤ n(n−1)`, i.e. `Σ_i 1/q_i ≤ 1 + (m−1)/n`. ∎
Writing `N = λq²` and solving gives `m ≤ q(N−1)/(N−q)`, which for `λ = 1` is exactly the index-one
Bush bound `m ≤ q+1` (BUSH1952) and for `N = 2q` gives `m ≤ q+1 = 2n−1`-type 1-factorization
bounds. **R4\*** = the sharp integer form: minimize `Π_i q_i` over integers `q_i ∈ [2,n]` satisfying
also the LP pairwise capacity constraints `q_i q_j ≥ n`. Every realization satisfies all three, so
`Π_i q_i ≥ R4*`. ∎

**R5 — vertexwise relaxed-optimum sum.** `L(v)` = least sum of incident half-edge budgets satisfying
the vertexwise cardinality constraint; bound `Σ_v L(v) / max_e incidence_degree(e)`.
*Validity:* `Σ_e b_e · deg(e) ≥ Σ_v L(v)` and `deg(e) ≤ max deg`. ∎ (Very weak: without
output constraints internal vertex optima degenerate to 0; retained only as a valid declared bound.)

**Declared bound family:** `C_local_bounds = max{R1, R1+R3, R2, R4/R4*, R5}` (for the pairwise
family the binding bound is R4*, for trees R1+R3, for chains/diamonds R1). The organization gap is
`Δ = C_realizable − C_local_bounds = log2(P*/B*)`.

## 4. Tractable exact cases (`Δ = 0`)

**T1 chain.** Along a chain `π_{e_1} ≤ … ≤ π_{e_L} ≤ θ`, so `q_{e_i} ≥ |θ|` and
`C_realizable = L log2|θ|`, attained by `π_e = θ`; the R1 separators `{e_i}` force
`b_i ≥ log2|θ|`, so R1 is exact and `Δ = 0`.

**T2 tree.** At a branch, outgoing messages coarsen the incoming message, so for edge `e`,
`π_e ≤ meet_{j below e} ker F_j` and `q_e ≥ |meet_{j below e} ker F_j|`;
`π_e := meet_{j below e} ker F_j` is feasible (monotonicity of `below(·)`), giving
`C_realizable = Σ_e log2|meet_{j below e} ker F_j|` exactly. R1 alone gives only
`Σ_e max_{j below e} log2|ker F_j|` (unbounded strict deficit on a trunk feeding `k` independent
bit outputs), but DMB at each internal vertex gives exactly `log2|meet_{j below e} ker F_j|`
because in a tree `Dom(v)` is precisely the set of outputs below the in-edge of `v`. Hence
`max(R1, R1+R3) = C_realizable` and `Δ = 0`. Exact certificate (`|X|=4`, two crossing 2-class
leaf kernels): realizable product 16 (4 bits), R1 = 3 bits, R1+R3 = 4 bits.

**T3 diamond (two-path reconvergence).** Feasibility needs `π_{g1} ∧ π_{g2} ≤ θ` with `π_{gi}` a
coarsening of `π_{ei}`; optimal to pass messages through unchanged, so
`C_realizable = 2(log2 q_1 + log2 q_2)` with `q_1 q_2 ≥ |θ|`, hence `≥ 2 log2|θ|`; attained by
splitting the `|θ|` classes into two coordinates. R1 separators `{e_1,g_1}`, `{e_2,g_2}` give
`b ≥ log2|θ|` on each path, so R1 = `2 log2|θ|` and `Δ = 0`. Certificate (`|X|=4`, identity kernel):
realizable product 16, R1 = 4 bits.

**T4 cycles.** Directed cycles are outside the single-shot DAG model (they would need a fixed-point
semantics); undirected cycles in a DAG are reconvergence, and the minimal reconvergent DAGs with
`Δ > 0` are the 2-layer broadcast/pair-reconvergence networks of Section 5/6.

**T5 bounded treewidth.** Treewidth 1 (trees with one source): `Δ = 0` (T2). For the declared
2-layer broadcast networks the exact threshold is the design maximum: `Δ = 0` exactly while
`m ≤` the maximum number of pairwise-orthogonal `q`-class partitions of an `n`-set with
`q² ≥ n`, certified by the tables in Section 6.

**T6 linear vs nonlinear.** For `X = F_2^d`, `d` even, `q = 2^{d/2}`: the R4 inequality solved for
`λ=1` gives `m ≤ q+1`, and the finite-field/Desarguesian spread achieves `m = q+1` with **linear**
(coset) messages, so linear messages attain the exact extremum. Verified exactly: `d=2`
(three 1-dimensional subspaces of `F_2^2`, class profile (2,2,2)); `d=4` (five 2-dimensional
subspaces of `F_2^4` pairwise with full-rank sums, class profile (4,4,4,4,4), product 1024 =
optimum since pairwise capacity forces `q_i ≥ 4`). For non-prime-power `n = 6` the extremal design
is nonlinear: five pairwise-orthogonal 3-class partitions (= 1-factors of a 1-factorization of
`K_6`), product 243 = R4* exactly with `m = 5` (`Σ 1/q_i = 5/3 = (5/6)+(5/6)`). The cited
non-existence of two orthogonal Latin squares of order 6 (equivalently `OA(36,4,6,2)`) is
background only and is **not** re-proved here (honest cited item, marked open in this lane).

## 5. Minimal incompatible partition systems (`|X| = 4`, `m = 3`)

Exhaustive enumeration of all `8^3 = 512` 2-layer networks with `|X| = 4`, `m = 3` broadcast source
edges, pair outputs on `(e0,e1)`, `(e0,e2)`, `(e1,e2)` and kernels from the declared power-of-two
catalogue (class counts 2 and 4), each with exact enumeration over all `15^3 = 3375` realization
tuples:

* 493 of 512 have `Δ > 0` against R1; 268 are **fractional-LP artifacts** (LP optimum half-integral,
  e.g. three 2-class kernels: LP 3/2 bits, realizable product 4 = 2^ceil(3/2)); 225 are
  **structural** (realizable product strictly exceeds even `2^ceil(LP)`).
* **Minimal structural counterexample** (3 edges, 3 pair outputs, `θ = {0,1,2},{3}` 2 classes,
  identity 4 classes): kernels `(θ, θ, id)` on `(e0,e1), (e0,e2), (e1,e2)`.
  R1 = R1+R3 = **2 bits** (product 4, optimal `b = (0,1,1)`), while the exact realizable minimum is
  product **8 = 2^3** (profile (1,2,4): `π_0` trivial, `π_1 = θ`, `π_2 = id`), with **0** feasible
  tuples of product ≤ 4. So `Δ = 1` bit.
  *Why the LP fails:* `b_0 = 0` means `π_0` is trivial, which forces `π_1 ≤ θ` and `π_2 ≤ θ`;
  since `θ` has a 3-element block, no two partitions refining `θ` can meet in the discrete
  partition (4 classes). The obstruction is **kernel-shape (lattice position)** information that
  class counts cannot see; a cardinality LP must be allowed to "split" the 2+2 bits across a
  4-class identity partition that is structurally incompatible with refining `θ`.
* All-identity-kernel system at `m = 3` has R1 = 3 bits and realizable product 8, `Δ = 0` (three
  pairwise-orthogonal binary partitions exist: the `F_2^2` directions).

## 6. Pairwise-injective reconvergent family (exact tables, positive gaps)

Class: `|X| = n`, `m` broadcast source edges, all `C(m,2)` pair outputs with identity kernel
(degree-2 reconvergence with a single shared broadcast edge per source edge). Exact realizable
products `P*(n,m) = min Π q_i` over `m` pairwise-orthogonal partitions of an `n`-set, computed by a
bounded exact profile/clique search (profiles nondecreasing in `q`, exact bitset feasibility DFS),
cross-checked against brute force for `n = 4`, `m ∈ {2,3,4}` (4, 8, 32).

Selected exact rows (realizable product vs R4* product; LP product is `n^{m/2}`):

| n | m | realizable profile | P* | R4* | gap (bits, symbolic) |
|---|---|--------------------|----|-----|----------------------|
| 4 | 4 | (2,2,2,4) | 32 | 32 | 0 |
| 4 | 5 | (2,2,3,3,4) | 144 | 108 | log2(4/3) |
| 4 | 6 | (2,3,3,3,3,4) | 648 | 432 | log2(3/2) |
| 4 | 7 | (3,3,3,3,3,3,4) | **2916** | **1458** | **1** |
| 5 | 6 | (3,3,3,3,3,5) | 1215 | 729 | log2(5/3) |
| 5 | 11 | (4^10,5) | 5242880 | 1769472 | log2(80/27) |
| 6 | 6 | (3,3,3,3,3,6) | 1458 | 1296 | log2(9/8) |
| 6 | 7 | (3,3,3,3,4,5,6) | 9720 | 6912 | log2(45/32) |

(Full table of 22 rows in `data/results.json`; 12 rows have positive gap against the full declared
bound family.)

**Canonical gadget `G*`** = `(n = 4, m = 7)` with all 21 pair outputs:
`P* = 2916 = 2·3^6`, cost `2 + 6 log2 3` bits, optimal assignment = the six 3-class partitions of a
4-set plus the discrete partition (all pairwise orthogonal). R1 = 7 bits (product 128), R2 = R1,
R3 vacuous (no internal vertices), R4* = 1458 (`[2,3,3,3,3,3,3]`), so
**`Δ(G*) = log2(2916/1458) = 1` bit exactly**. The R4*-optimal profile satisfies the pair-agreement
inequality with equality (`1/2 + 6/3 = 5/2 = 3/4 + 7/4`) yet is **structurally infeasible**: all 16
profiles with product ≤ 1458 are infeasible (exact witness in results). Every declared cardinality
bound is simultaneously insufficient here.

## 7. Scalable family with unbounded gap

**Theorem (additivity).** For the coordinate-wise Cartesian product of networks (domain `X^t`, `t`
copies of the edges, outputs deciding each copy's own coordinate, or more generally output kernels
extended so that a slice fixes the other coordinates), `C_realizable` is exactly additive:
`C_realizable(N_1 ⊞ N_2) = C_realizable(N_1) + C_realizable(N_2)`.
*Proof.* (≤) combine per-copy optimal partitions depending only on their own coordinate.
(≥) restrict any realization to a slice `X_1 × {y}`: restriction preserves all refinement
constraints pointwise and never increases class counts, so each copy's restricted messages are a
feasible realization of that copy, giving `cost ≥ Σ_c C_realizable(N_c)`. ∎
Verified by brute force on the product of two `|X| = 2, m = 2` gadgets (product minimum 4 = 2·2).

**Consequence.** For `G*^t`: `C_realizable = t (2 + 6 log2 3)` bits; the component-wise declared
bound family gives `t (1 + 6 log2 3)` bits (LP `7t` bits is weaker); hence
`Δ(t G*) = t` bits → ∞, with constant relative gap `1/(2 + 6 log2 3) ≈ 0.0869`.

**Honest limits (open).**
1. The unbounded growth is obtained through the explicitly allowed product construction; the gap
   per copy is constant (1 bit) and the relative gap does **not** grow with `t`.
2. We do **not** prove a superlinear-in-gadget-size or growing-relative-gap family. For fixed
   `|X|` the single-network gap is bounded: the pair-agreement inequality caps `m` at the design
   maximum, and `q_i ≤ n`.
3. The naive joint application of R4 to all product edges is **invalid** (the "≤ 1 agreement"
   premise fails across copies; exact comparison: naive AM-GM product
   `800704476782743824084831595134976/297558232675799463481` ≫ realizable product `8503056`), so
   the bound family is declared component-wise.
4. A strictly stronger *instance-specific* bound (the exact extremal least-product
   pairwise-orthogonal partition design) would close the cost gap for `G*`; computing that extremal
   function is the combinatorial core and is open in general (it contains orthogonal-array/MOLS
   existence, e.g. no `OA(36,4,6,2)`).

## 8. Composition, parallel product, regularization

* `Δ` is exactly additive under the declared product, so the gap density
  `Δ / C_realizable = 1/(2 + 6 log2 3)` is a product invariant: **no regularization or repetition
  removes the gap** (`min_t Δ(t G*)/t = Δ(G*) = 1` bit).
* Tensor-style products (messages must be jointly injective across all coordinates) are a
  different operation: they raise the required kernel size to `n^t` and lie outside the declared
  bound family.
* Composition (cascading a behaviour computed at a boundary into a downstream network) is not
  needed for any claim here and is left undeveloped (open).

## 9. Open problems / residual risks

* Growth of `Δ` for a *single connected* network as the gadget grows: observed increasing but
  sublinear in the exact tables (n=5: 0.17, 0.74, 0.83, 0.92, 1.15, 1.24, 1.57 bits for m=5..11);
  no theorem.
* Exact extremal least-product pairwise-orthogonal partition function (OA existence); ties to
  Tarry/Euler-36-officers-type non-existence.
* Whether kernel-shape (lattice-position) obstructions can be bounded by a non-cardinality local
  dual (a "meet-feasibility rank" bound) — not attempted.
* Directed cycles / fixed-point semantics excluded by the model.
* All finite certificates are bounded by the declared caps and certify only the finite instances.
