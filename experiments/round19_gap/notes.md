# Round-19 lane `round19_gap` — notes and proofs

Lane: `round19_gap` (prefix `R19GAP-`), owner `round19-gap`, Round 19.
Scope: necessary organization — a rigorous local relaxation of finite DAG deterministic
partition-network realizability, the resulting **organization gap**
`Δ = C_realizable − C_local_bounds`, exact minimal incompatible partition systems, tractable
exact cases (`Δ = 0`), the minimal 3-edge kernel-shape counterexample, corrected pairwise-injective
tables (including repeated discrete partitions), product additivity, and composition/regularization
behaviour.  The earlier G*=2916 vs R4*=1458 gap claim is preserved below as a refuted historical
ledger entry; the standard message-model optimum is 2048 and the combined declared bounds have zero
gap.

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
bounds. **R4\*** = the sharp integer form: minimize `Π_i q_i` over integers `q_i ∈ [1,n]` satisfying
also the LP pairwise capacity constraints `q_i q_j ≥ n` (the historical `q_i∈[2,n]` nonconstant
domain is also recorded; both give 1458 at n=4,m=7). **R4c** adds the integer collision bound
`Σ_i a(q_i) ≤ C(n,2)` with `a(q)` the minimum identified unordered input pairs for a q-class
partition. Every realization satisfies all these inequalities, so its product is at least their
combined lower bound. ∎

**R5 — vertexwise relaxed-optimum sum.** `L(v)` = least sum of incident half-edge budgets satisfying
the vertexwise cardinality constraint; bound `Σ_v L(v) / max_e incidence_degree(e)`.
*Validity:* `Σ_e b_e · deg(e) ≥ Σ_v L(v)` and `deg(e) ≤ max deg`. ∎ (Very weak: without
output constraints internal vertex optima degenerate to 0; retained only as a valid declared bound.)

**Declared bound family:** `C_local_bounds = max{R1, R1+R3, R2, R4/R4*, R4c, R5}` (for the
pairwise family the binding bound is `max(R4*, R4c)`, for trees R1+R3, for chains/diamonds R1).
The organization gap is `Δ = C_realizable − C_local_bounds = log2(P*/B*)`.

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

## 6. Pairwise-injective reconvergent family (corrected exact tables)

Class: `|X| = n`, `m` broadcast source edges, all `C(m,2)` pair outputs with identity kernel.
A message partition is any partition of `X`, including the constant partition `q=1`.  Thus
`P*(n,m) = min Π q_i` over `m` partitions with all pairwise meets discrete.

**Semantics correction (external counterexample reproduced).** A discrete partition is
pairwise-orthogonal to itself (`meet(id,id)=id`), so it may repeat on several constrained edges;
non-discrete partitions cannot repeat on a constrained edge because `meet(p,p)=p != id`.  The
earlier solver imposed strict partition-index ordering and an irreflexive compatibility graph,
excluding repeated discrete partitions.  For `n=4,m=7`, the valid rows

`0011, 0101, 0110, 0123, 0123, 0123, 0123`

have pairwise discrete meets and product `2^3·4^4 = 2048`.  Exhaustive search with replacement
over partitions (including constants) gives exact minimum `2048`, profile `(2,2,2,4,4,4,4)`.
The all-partitions-distinct variant gives `2916`, profile `(3,3,3,3,3,3,4)`; it is retained as a
separately labeled variant, not the message model.

**Integer collision bound R4c.** For a q-class partition let `a(q)` be the number of unordered
input pairs it identifies.  Balanced block sizes minimize this number: for `n=4`,
`a(1)=6, a(2)=2, a(3)=1, a(4)=0`.  Pairwise injectivity means the collision sets of all m messages
are pairwise disjoint, so `Σ_i a(q_i) ≤ C(4,2)=6`.  Since `q^2·2^{a(q)} ≥ 16` for all q in
`1..4`, multiplying gives `(Π q_i)^2 ≥ 16^7/2^6 = 2^22`, hence `Π q_i ≥ 2048`.  The witness attains
equality.  Thus the collision bound closes the log-product gap completely for `n=4,m=7` (and,
combined with R4*, equals the exact optimum on every declared pairwise table row).

**R4* domain.** With `q_i ∈ [2,4]` and `q_i q_j ≥ 4`, `Σ 1/q_i ≤ 5/2`, exact integer search gives
`R4*=1458`, profile `(2,3,3,3,3,3,3)`.  Extending to `q_i ∈ [1,4]` leaves the minimum `1458`
(the constant-containing profile `(1,4^6)` has product 4096), while correctly handling rows where
constants matter (e.g. `n=5,m=2`).  The log-product gap versus R4* alone is
`log2(2048/1458)=log2(1024/729)≈0.490225` bits, not 1 bit.  This is different from the sum of
per-edge fixed-length ceiling bits: the 2048 profile uses only class counts 2 and 4, so its exact
log-product and ceiling-bit sums are both 11 bits; R4*'s profile has exact log-cost
`1+6log2 3` but ceiling-bit sum `1+6·2=13` bits.  Any comparison must name the cost convention.

Corrected selected exact rows (full table in `data/results.json`; `R4*+R4c` means the maximum of
the two valid lower bounds, which equals the exact realizable product on all declared rows):

| n | m | realizable profile | P* | R4* | R4c | combined gap |
|---|---|--------------------|----|-----|-----|--------------|
| 4 | 4 | (2,2,2,4) | 32 | 32 | 32 | 0 |
| 4 | 5 | (2,2,2,4,4) | 128 | 108 | 128 | 0 |
| 4 | 6 | (2,2,2,4,4,4) | 512 | 432 | 512 | 0 |
| 4 | 7 | (2,2,2,4,4,4,4) | **2048** | **1458** | **2048** | **0** |
| 5 | 2 | (1,5) | 5 | 5 | 4 | 0 |
| 5 | 6 | (3,3,3,3,3,5) | 1215 | 729 | 1215 | 0 |
| 5 | 11 | (3,3,3,3,3,5,5,5,5,5,5) | 3796875 | 1769472 | 3796875 | 0 |
| 6 | 6 | (3,3,3,3,3,6) | 1458 | 1296 | 1458 | 0 |
| 6 | 7 | (3,3,3,3,3,6,6) | 8748 | 6912 | 8748 | 0 |

**Canonical gadget `G*`** is therefore exact minimum product `2048=2^11` (11 bits), attained by
three balanced binary partitions and four copies of the discrete partition.  Its 3 balanced
binary splits have class counts 2; four discrete partitions have class count 4, giving
`2^3·4^4=2048`.  R4* alone gives `1458`, so the R4*-only diagnostic gap is
`log2(1024/729)`; the combined valid bound `R4*+R4c` is `2048`, so `Δ_combined(G*)=0`.
Every declared pairwise table row also has `Δ_combined=0`; the 3-edge structural counterexample
of Section 5 remains a genuine kernel-shape gap not seen by the declared cardinality bounds.

**Historical refuted ledger (preserved).** The earlier `round19_gap` claims R19GAP-07/08/09/10/11
reported `2916` for `(4,7)`, `Delta=1` bit, and `Delta(tG*)=t` bits based on an irreflexive
compatibility graph that excluded repeated discrete partitions.  Those values are preserved here
as refuted for the standard message model; `2916` and the 1-bit distinct-only gap remain valid only
in the explicitly labeled distinct-partitions-only variant.

## 7. Product additivity and corrected gap

**Theorem (additivity).** For the coordinate-wise Cartesian product of networks (domain `X^t`, `t`
copies of the edges, outputs deciding each copy's own coordinate), `C_realizable` is exactly additive:
`C_realizable(N_1 ⊞ N_2) = C_realizable(N_1) + C_realizable(N_2)`.
*Proof.* (≤) combine per-copy optimal partitions depending only on their own coordinate.
(≥) restrict any realization to a slice `X_1 × {y}`: restriction preserves all refinement
constraints pointwise and never increases class counts, giving `cost ≥ Σ_c C_realizable(N_c)`. ∎
Verified by brute force on the product of two `|X|=2,m=2` gadgets (product minimum `4=2·2`).

**Consequence.** For `G*^{×t}`, `C_realizable= t log2 2048 = 11t` bits and the component-wise
combined local bound is also `2048^t`, hence `Δ_combined(tG*)=0`.  The distinct-only historical
variant has `2916^t` versus `1458^t` (additive `t`-bit gap against R4* alone), but that variant is
not the standard message model.

**Honest limits (open).**
1. The corrected standard pairwise family has no unbounded gap once the integer collision bound
   R4c is included; the historical unbounded `Delta(tG*)=t` claim is refuted for the model.
2. No superlinear-in-gadget-size or growing-relative-gap family is proved here; the stronger
   connected high-girth graph constriction is a separate Round-20 research target.
3. The naive joint application of R4 to all product edges is invalid (the "≤ 1 agreement" premise
   fails across copies; exact comparison remains in results.json), so the bound family is
   component-wise.
4. The exact extremal least-product function (OA/MOLS existence, e.g. `OA(36,4,6,2)`) remains open;
   no claim of a general closed form is made.

## 8. Composition, parallel product, regularization

* `C_realizable` is additive under the declared coordinate-wise product; with R4c included `Δ` is
  additive along products and `Δ_combined(G*)=0`.  The historical distinct-only gap density
  `1/(2+6 log2 3)` is retained only as a refuted/labeled variant.
* Tensor-style products (messages jointly injective across all coordinates) are a different
  operation outside the declared bound family.
* Composition (cascading a behavior into a downstream network) is left for the Round-20 theory.

## 9. Open problems / residual risks

* The corrected pairwise family is closed by R4c; the remaining true kernel-shape gap is the
  3-edge structural witness of Section 5, and the Round-20 four-state graph model provides a
  bridge to 3-coloring/high-girth obstructions.
* Exact extremal least-product pairwise-orthogonal partition function (OA existence); Tarry's
  `OA(36,4,6,2)` non-existence is prior mathematics; unequal-alphabet optimization remains open.
* Whether kernel-shape obstructions can be bounded by a non-cardinality local dual.
* Directed cycles / fixed-point semantics excluded by the model.
* All finite certificates are bounded by the declared caps and certify only finite instances.
