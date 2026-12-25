# A Theory of Necessary Organization

**Finite deterministic message networks, distinguishability across finite
interfaces, and the gap between local and global realization**

*Round-19 foundational manuscript* · repository `causal-fabric`, clean base
`acfe8ce` (Round-18 completion and measurable continuation). All central
statements declare their finite model, fields, hypotheses, caps and exact
certificates. The work is a theory of **necessary organization** in the
declared finite deterministic setting: it is not a completed theory of
computation, physics, agency or biology.

## Abstract

We ask a single elementary question: given a finite externally specified
behavior `F: X -> Y` and a finite universe of admissible local interactions,
what internal organization is logically necessary to realize `F`? The
foundational object is a finite deterministic acyclic message network: a
finite DAG whose edges carry deterministic message maps `m_e: X -> A_e` and
whose vertices apply local deterministic functions. Every message induces a
partition `ker(m_e)` of the finite input set `X`. For unrestricted deterministic
local operations, a message `m_e` is computable from incoming messages
`m_1,...,m_k` if and only if
`⋂_i ker(m_i) ⊆ ker(m_e)` (with the empty intersection equal to the universal
relation `top`). This quotient-factorization lemma is classical; its value here
is to make global realizability an exact simultaneous partition-lattice
constraint problem and to expose precisely what is, and is not, necessary.

We develop four connected layers. (1) Local/global compatibility: fixed-DAG
realization is equivalent to a single simultaneous assignment of equivalence
relations on the edge set satisfying source, vertex, fanout/capacity and output
constraints; capacity-free cases collapse to meet propagation, while
capacities introduce a finite lattice CSP with an exact executable solver and
bounded certificates. (2) Necessary distinctions: arbitrary finite
interfaces induce quotient equivalence relations `x ~_A x'` over admissible
continuations; the quotient `D_E(A)` has a universal minimal property and
recovers Myhill–Nerode minimization, communication row quotients, partition
lattices and causal-cut necessities, while failing canonicity under restricted
operations or non-closed continuation families. (3) Local versus global
compatibility: we define explicit cost-preserving relaxations and an
organization gap `Δ = C_realizable - C_local ≥ 0`; chains, trees and
reconvergent diamonds have `Δ=0` under the appropriate declared bounds.  A
minimal 3-edge kernel-shape counterexample has `Δ=1` bit.  For the pairwise-
injective reconvergent gadget `G*` the exact standard-message optimum is
`2048=2^3·4^4` (the three balanced binary splits and four copies of the
discrete partition; repeated discrete partitions are self-orthogonal),
`R4*=1458` gives the diagnostic log-product gap `log2(2048/1458)=log2(1024/729)`
(about 0.4902 bits), and the integer collision bound `R4c` proves `2048`, so
the combined declared bounds close the gap (`Δ_combined=0`).  The all-distinct
variant `2916` versus `1458` is retained only as a labeled historical variant;
Cartesian products preserve exact cost additivity.
(4) Algebra, resources, cellular spacetime and cybernetics: linear messages give
a subspace-lattice specialization with rank/entropy losses and an explicit
8-point Ingleton separation; resource regions exhibit star collapse,
composition/amortization and locality tradeoffs; the verified Round-18
cellular-spacetime results (Rule-150 matched spectra and costs, Myhill–Nerode
memory and higher-dimensional boxes) embed as exact special cases; and finite
interactive/feedback systems recover precise bounded versions of requisite
variety and good-regulator conditions. An independent primary-source and
adversarial audit identifies the classical anchors (functional dependencies,
zero-error network function computation, communication complexity, graph
entropy, behavioral/categorical systems, cybernetics, tensor restriction and
CSP) and fixes the scope: the contribution is the exact finite specialization,
bounded certificates, characterization/impossibility statements and transfer
theorems, not a new universal algebra or priority claim.

---

## 1. The question and the finite model

### 1.1 Behavior, universe and necessary organization

Let `X` and `Y` be finite nonempty sets and let `F: X -> Y` be a deterministic
behavior. A **universe** is specified by a class of finite interaction
networks, finite alphabets, local operation constraints, topology/locality
conventions and costs. A **realization** of `F` in a universe is an assignment
of finite internal messages and local operations that computes `F` on every
input in `X`. The space of realizations is denoted `R(F|U)`, with resource
signature `c(R)` and achievable region

```
C_U(F) = { c(R) : R in R(F|U) }.
```

The **necessary organization** of `F` is the structure shared by every
`R in R(F|U)` and the exact lower boundary of `C_U(F)`. We study it in the
simplest non-trivial setting where everything is finite, deterministic and
executable.

### 1.2 Finite deterministic acyclic message networks

A network `N = (G, I, F, cap)` consists of:

- a finite nonempty set `X` of global inputs;
- normalized boundary inputs `I_j: X -> X_j` (on finite nonempty `X_j`);
- a finite directed acyclic graph `G=(V,E)` with source boundary vertices,
  internal vertices and output boundary vertices, with declared source
  availability sets `S(e)` for source edges and declared incidence sets
  `In(v)`, `Out(v)`;
- output behaviors `F_k: X -> Y_k` attached to output vertices with incoming
  edges `In(F_k)`;
- a finite alphabet `A_e` and deterministic message map `m_e: X -> A_e` on every
  edge, normalized to `A_e = image(m_e) = X/ker(m_e)` (hereditarily finite
  canonical quotient labels);
- an integer edge capacity `cap_e` with `|A_e| <= cap_e` (`cap_e = |X|` means
  vacuous; `null` is treated as `|X|`).

For every vertex `v`, an **unrestricted deterministic local operation** for
outgoing edge `e in Out(v)` is a function
`g_{v,e}: prod_{i in In(v)} A_i -> A_e` satisfying
`m_e(x)=g_{v,e}((m_i(x))_{i in In(v)})` for all `x in X`. A source edge `e`
must be computable from its declared boundary inputs:
`h_e: prod_{j in S(e)} X_j -> A_e` exists with
`m_e(x)=h_e((I_j(x))_{j in S(e)})`; the empty intersection convention gives
the universal relation `top = X x X`. An output `F_k` must be decodable:
`d_k: prod_{i in In(F_k)} A_i -> Y_k` exists with
`F_k(x)=d_k((m_i(x))_i)`.

**Fanout and copies.** Free fanout passes one edge message to arbitrarily many
consumers (one alphabet, one class count, one capacity). Optional `copy_of`
edges carry the same canonical relation as their root at zero additional
class cost; a variant may charge copies explicitly. Boundary inputs/outputs
and output decoders are not charged unless a declared variant charges them.
Topology is fixed in the realization problem unless a topology optimization is
explicitly declared.

**Costs.** The primary integer cost is the sum of normalized edge class counts
over root edge groups, `C(R) = sum_g |X/R_g|`; a fixed-wire bit cost is the
exact integer ceiling `ceil(log2 |image(m_e)|) = (|im|-1).bit_length()`, and
`total_communication_bit_ceiling = sum_e ceil(log2 |A_e|)`. Integer class
counts are primary; fractional `log2` class counts are symbolic only and never
exact integer evidence. Resource signatures also record depth (longest path),
vertices, total/source/internal/copy edges, edge groups, max class count,
maximum in-degree (declared locality proxy when no geometric metric is set),
and declared interaction/alphabet caps.

### 1.3 Scope tiers and status discipline

Every statement in this manuscript is explicitly in one of three tiers:

- **Tier 1 (classical / unrestricted):** quotient-factorization, capacity-free
  meet propagation and classical prior-art specializations;
- **Tier 2 (bounded finite exact):** exhaustive enumeration/solver certificates
  with declared caps (`|X| <= 4/5`, declared templates/caps); finite scans never
  promote to all-`n` claims;
- **Tier 3 (analytical all-`n`/asymptotic):** symbolic proofs for arbitrary
  finite `X`, all declared DAGs, all `n`/`d` or unbounded product families.

Statuses in the integrated ledger are `proved`, `independently reproduced`,
`conjectural`, `refuted`/`negative`, `attested`/`qualified`; every promoted
claim names its field/ring, hypotheses and exact certificates.

---

## 2. Local compatibility and global realization

### 2.1 The local quotient-factorization theorem

**Theorem 2.1 (local compatibility; `R19FND-02`, all finite `X`). [Tier 1]** Let
`m_i: X -> A_i` (`i in S`, `S` finite possibly empty) and `m_e: X -> A_e` be
finite maps. There exists a deterministic
`g: prod_{i in S} A_i -> A_e` with
`m_e(x) = g((m_i(x))_{i in S})` for all `x in X` if and only if

```
    ⋂_{i in S} ker(m_i)  ⊆  ker(m_e),
```

where `ker(m) = {(x,x') : m(x)=m(x')}` and the empty intersection is
`X x X = top`. In that case `ker(m_e)` is coarser than (contains) the meet of
the incoming kernels; the reverse inclusion is false in general.

*Proof.* If `(x,x')` belongs to `ker(m_i)` for every `i`, then all incoming
values agree, so `g` gives equal outputs and `(x,x') in ker(m_e)`. Conversely
let `R = ⋂_i ker(m_i) ⊆ ker(m_e)` and let
`P = {(m_i(x))_i : x in X}` be the reachable incoming tuples. Define
`g(y) = m_e(x_y)` for any `x_y` with tuple `y`. If `x,x'` have the same tuple
`y`, then `(x,x') in R ⊆ ker(m_e)`, so `m_e(x)=m_e(x')` and `g` is
well-defined. For unreachable tuples choose any element of the nonempty
`A_e`. The empty-`S` case has the unique empty tuple and `R = X x X`; then
`g` exists iff `m_e` is constant. Normalizing to `A_e=image(m_e)` removes
unused values and leaves the reachable truth table unchanged. QED

This lemma is the classical functional-dependency/partition factorization
principle (`A -> B` iff `ker(A) ⊆ ker(B)`; Armstrong 1974; partition lattice
`Pi(X)`; deterministic one-way footprint/characteristic graph; see §8). It is
reproduced here as the local engine of the network model, not claimed as a
new theorem.

### 2.2 Global fixed-network realization

**Theorem 2.2 (global realization equivalence; `R19FND-03`, all finite
DAGs). [Tier 3]** Fix finite nonempty `X` and a network `N=(G,I,F,cap)` as in §1.2.
Then `N` has a realization of `(X,F)` satisfying all edge capacities if and
only if there exists a **single simultaneous assignment** of equivalence
relations `R_e` on `X` (one per edge) such that:

- **(S) Source:** for every source edge `e`,
  `B_e := ⋂_{j in S(e)} ker(I_j) ⊆ R_e` (empty `S(e)` gives `top`);
- **(V) Vertex:** for every internal vertex `v` and `e in Out(v)`,
  `⋂_{i in In(v)} R_i ⊆ R_e`;
- **(F) Fanout/copy:** every edge has one relation shared by all consumers;
  each `copy_of` edge `e'` has `R_{e'}=R_e` (if charged separately, its
  alphabet is the same normalized alphabet);
- **(O) Output:** for every output `F_k`,
  `⋂_{i in In(F_k)} R_i ⊆ ker(F_k)`;
- **(C) Capacity:** `|X/R_e| <= cap_e` for every edge.

The passage is canonical: a realization gives `R_e=ker(m_e)`; conversely a
relation assignment gives `A_e=X/R_e`, canonical quotient messages
`m_e(x)=[x]_{R_e}`, and local truth tables/decoders by Theorem 2.1.

*Proof.* (=>) Set `R_e=ker(m_e)`. If `(x,x')` agrees on all boundary inputs
available at a source, the source function gives `m_e(x)=m_e(x')`; if it agrees
on all incoming messages at a vertex, the local function gives equality of
outgoing messages; fanout reads one message; output decoding gives
equality of `F_k`; and `|X/R_e|=|image(m_e)|<=cap_e`. (<=) Given relations,
normalize `A_e=X/R_e` and `m_e` the quotient map. Each source/vertex/output
containment invokes Theorem 2.1 to produce the required truth table; free
fanout copies the single map; the capacity condition is (C). Local
compatibility at separate vertices alone is not enough—one shared relation
assignment must satisfy all constraints simultaneously (this is why
decoupled local relaxations can be strictly weaker, §3). QED

### 2.3 Capacity-free collapse and capacitated CSP

**Theorem 2.3 (capacity-free characterization and partial extension;
`R19FND-04`). [Tier 3]** Suppose `cap_e >= |X|` for every edge (no effective
capacity constraint). Define `R^min` in topological order by setting source
groups to `B_e`, internal edge groups to the intersection (meet) of incoming
`R^min` relations, and copy groups equal to their root. Then for every
capacity-free realization `R`, `R^min_e ⊆ R_e` for all `e`. Hence `N` is
realizable iff for every output `k`,
`⋂_{i in In(F_k)} R^min_i ⊆ ker(F_k)`. The capacity-free feasible set is
closed under intersection and `R^min` is its unique least (finest) element.
Given fixed relations `P` on a subset of edges, the forced closure is computed
in topological order and `P` extends to a capacity-free realization iff every
fixed group contains its propagated lower bound, copy equalities hold and all
output containments hold on the closure.

*Proof.* By induction in topological order: source relations contain `B_e`;
if incoming `R^min_i ⊆ R_i`, then their meet is contained in any vertex
outgoing relation; copies share their root. Output containments are necessary
because any realization's incoming meet contains the `R^min` meeting. For
sufficiency, if all output checks hold, `R^min` itself satisfies (S),(V),(F),(O),
and (C) is vacuous. Intersections preserve source/vertex/output containments
and copy equalities, so the finite product `Pi(X)^E` has a least feasible
element, necessarily `R^min`. The partial-extension statement follows by
running the same closure with fixed groups pinned and checking the resulting
conditions. QED

**Proposition 2.4 (capacities: monotonicity, attained minima and no least
element under caps; `R19FND-05`). [Tier 3]** Increasing any `cap_e` preserves every
realization and its cost. If the capacitated feasible set is nonempty, the
integer cost `C(R)=sum_g |X/R_g|` attains a positive minimum over the finite
set `prod_e Pi(X)`. Capacitated partial extension is exactly the same finite
lattice CSP with fixed group domains restricted to singletons, and is decided
by the exact solver for declared small caps. Under caps the feasible set need
not be intersection-closed: on `X={0,1,2}` the two 2-class partitions
`(0,1,1)` and `(0,0,1)` are feasible at cap 2 but their meet `(0,1,2)` has 3
classes and violates cap 2.

*Proof.* Constraints (S),(V),(F),(O) are independent of caps and (C) is
monotone, giving monotonicity. Finiteness gives the minimum. The explicit
three-point partitions and their meet certificate establish non-closure. QED

### 2.4 Exact executable solver and bounded foundation atlas

The lane `round19_foundation` implements `core.solve_network(net,
verify=True, fixed_relations=None)` over partitions of `X` with declared caps
(`|X| <= 4`, at most six edge groups). It enumerates source/capacity partition
domains deterministically in topological group order, returns a least-cost
certified realization (relations, canonical edge maps, source tables, vertex
truth tables, output decoders, exact feasible-assignment count) or an
exhaustive infeasibility certificate; `verify_realization` re-evaluates all
constraints on all `X`, and `brute_force_feasible`/`forced_closure` provide
independent checks. Bounded exact certificates include: partition-lattice
meet/join laws on all triples for `|X|=2,3,4` (8/125/3375, zero failures);
single-input local-compatibility predictions matching explicit truth tables on
3/12/60 pairs; joint two-input predictions matching on 7/94/2188 cases;
`7,425` exact solver calls with zero predictor mismatches; 15 representative
instances (8 feasible, 7 infeasible) 8 realization certificates verified, 7 exhaustive infeasibility certificates,
and all 15 instances cross-checked by brute force; and minimal infeasible examples including the cap-2 broadcast
fanout obstruction and cap-induced `two_index` obstruction. All are Tier-2
finite statements inside declared caps; the analytic theorems above are not
promoted from these enumerations.

---

## 3. Necessary distinctions across arbitrary interfaces

### 3.1 Continuation equivalence and the minimal quotient

Let `A` be an interface/region of a finite system with boundary input set `X`,
admissible continuation family `E`, and behavior `F_A: X x E -> Y_e` (deterministic
finite outputs). Define

```
    x ~_A x'   iff   for all e in E,  F_A(x,e) = F_A(x',e),
    D_E(A) = X / ~_A.
```

Variants cover distributed tuple observations `(F_1,...,F_r)`, multiple output
ports, interventions `do(u)` represented as additional continuation symbols,
and composed/adaptive continuations represented by finite interaction trees.

**Theorem 3.1 (universal property and minimal interface; `R19DIST-03`). [Tier 3]** For
finite `X` and deterministic experiments, `~_A` is an equivalence relation and
`q_A: X -> D_E(A)` is the coarsest sufficient message: a message map
`m: X -> A_m` is sufficient to compute every `F_A(.,e)` iff
`ker(m) ⊆ ~_A`; every sufficient `m` factors uniquely as `q_A = phi o m`; and
`D_E(A)` is unique up to unique bijection. The separating subfamily of
continuations can be taken finite with size at most `C(|X|,2)`. For an adaptive
closure `cl(E_0)`, `~_{cl(E_0)} = ~_{E_0}`, so adaptivity does not refine the
interface equivalence. Restricted local operations or costs can destroy
existence/uniqueness of a least allowed interface; non-closed continuation
families need not give congruence relations on a state space.

*Proof.* Each `F_A(.,e)` is a function, so `~_A` is an intersection of kernels
of functions, hence an equivalence relation. If `m` allows computation of each
`F_A(.,e)`, then equal `m`-values force equal outputs for all `e`, so
`ker(m) ⊆ ~_A`; conversely if `ker(m) ⊆ ~_A`, `F_A(x,e)` depends only on the
`m`-class of `x` and factors through `m`. Define `phi([x]_{ker(m)})=[x]_{~_A}`;
this is well-defined and unique. For each pair `(x,x')` of distinct classes
choose one continuation separating it; the finite collection has size at most
`C(|X|,2)`. Adaptive compositions concatenate deterministic experiments, so
every adaptive output is already a function of the base continuation tuple;
the converse holds because `E_0 ⊆ cl(E_0)`. The non-canonicity/non-congruence
examples are exact finite witnesses in the lane (3-state DFA with non-closed
word set, two incomparable sufficient restricted messages, topology/restricted
operation witnesses). QED

The lane recovers classical Myhill–Nerode automaton minimization as the
special case of sequential state words: for a reachable
`n`-state DFA the equivalence classes are determined by words of length
`<= n-1` and equal Moore refinement (exhaustive binary DFA census `n=2`: 64
automata zero failures; `n=3`: 5,832 zero failures). It also recovers
communication-matrix row/column quotients, the equivalence between the
partition lattice `Pi_n` and the flat lattice of the graphic matroid `M(K_n)`
(verified for `n=3,4,5`, flats 5,15,52), and exact causal-cut necessity: any
cut separating boundary inputs from an output carries a joint message partition
refining `~_A`. For exact communication certificates, 11 Boolean functions on
`4x4` inputs are evaluated for row/col quotients, protocol depth, leaf count,
rectangle partition, fooling set and GF(2)/Q rank; and 512 functions on `3x3`
give a bounded gap census (`R19DIST-08/09`, caps declared). Quotient class
counts are not submodular in general (8-point witness `4·5<7·3`), so rank and
entropy analogs must be proved, not assumed.

### 3.2 Failure catalogue and causal-cut gap

`R19DIST-10/11/12` records exact failure modes: local views that satisfy every
local condition but have zero global realizations at cap 4; a topology
obstruction where the target depends on an unseen bit; restricted-operation
incomparability; non-closed continuation non-congruence; wrong-direction
factorization; and naive claims N1–N8/N10 refuted with explicit witnesses.
The single-shared-edge gap on `X` of size 4 with two binary outputs has global
minimum 4 classes (2 exact bits) versus decoupled local maximum 2 classes
(1 bit), class gap 2 and bit gap 1. Seven open questions on canonical
interfaces under costs/restrictions, infinite-`X` compactness and adaptive
capacity are preserved.

---

## 4. Local relaxations and the organization gap

### 4.1 Definitions and validity

For a declared cost `C` and network universe `U`, let
`C_realizable(F|U)` be the minimum over global realizations. A **local
relaxation** is specified by an explicit cost-preserving restriction/map from
every global realization to a relaxed feasible object of the same declared
cost (or a proved direct lower bound), so that
`C_local(F|U) <= C_realizable(F|U)`. The **organization gap** is

```
    Δ_U(F) = C_realizable(F|U) - C_local(F|U) >= 0.
```

`round19_gap` defines five exact relaxations for the finite partition network:
**R1** separator/cut scalar rational LP; **R3** dominator-meet bound;
**R2** incidence-decoupled (equals R1 on 2-layer networks);
**R4/R4\*** pair-agreement averaging inequality `Σ 1/q_i <= (n-1)/n + m/n`
(proved by agreement counting; re-derives Bush's `m≤q+1` bound with sharp
integer form); and **R5** vertexwise optimum sum. Integer class counts are
primary; `log2` products are compared symbolically/exactly; `Δ` is bounded
nonnegative and expressed in exact bits/class counts. Scalar/cut/entropy
inequalities are valid lower bounds only when proved; they are not equivalent
to kernel containment.

### 4.2 Tractable cases and minimal counterexamples

**Theorem 4.1 (`R19GAP-03/04/05`). [Tier 3]** For the declared network classes:

- **Chains:** source -> `e_1 -> ... -> e_L` -> output with final kernel `θ`
  has `C_realizable = L log2|θ|`, achieved by `π_e=θ` on every edge; R1
  attains it, so `Δ=0`. Exact certificates at `|X|=4`, `L=1,2,3` give products
  `4,16,64` and R1/R1+DMB `2,4,6` bits.
- **Trees:** an arborescence with leaf outputs `F_j` has exact
  `C_realizable = Σ_e log2 |⋂_{j below e} ker F_j|`, achieved by
  `π_e = ⋂_{j below e} ker F_j`. R1 alone is strictly insufficient on a trunk
  feeding `k` independent bit outputs; R3 (DMB) is exact on trees (with the
  declared bound), so the combined relaxation has `Δ=0`.
- **Diamonds:** a two-path reconvergent DAG has
  `C_realizable = 2 log2|θ|` (split `ker θ` across the two paths), equal to
  R1, so `Δ=0`; exact `|X|=4` certificate gives product 16 and R1 4 bits.
- Directed cycles are outside the declared single-shot DAG model.

*Proof.* Along a chain every message must refine the output kernel `ker θ` at
the terminal condition and meet propagation preserves it; with `L` edges the
chain cost is `L` times the class count of `θ` (normalized alphabets), attained
by constant `θ`. For a tree, the intersection of all output kernels below an
edge is a necessary lower bound by source/vertex/output containments, and
assigning exactly that meet to each edge satisfies all local constraints
because meets commute with intersections; hence it is optimal. A reconvergent
diamond requires two edge partitions whose meet is `θ`, and taking both equal
to `θ` gives cost `2 log2|θ|`, meeting the R1 bound. QED

**Theorem 4.2 (minimal structural counterexample and bounded enumeration;
`R19GAP-06/07`). [Tier 2]** For `|X|=4`, `m=3` broadcast source edges and three pair
outputs with kernels `{2,4}`, exhaustive enumeration of all 512 networks
(`15^3=3375` relation tuples each) finds 493 networks with `Δ>0` against R1:
268 fractional-LP artifacts (LP optimum half-integral and realizable product
`2^ceil(LP)`) and 225 structural. A minimal structural 3-edge, 3-output
counterexample has kernels `(θ,θ,id)` with `θ={{0,1,2},{3}}`: R1 and R1+DMB
give 2 bits but the realizable product is 8 (3 bits), with exactly 0 feasible
tuples of product ≤4, so `Δ=1` bit; the obstruction is kernel shape, invisible
to scalar class counts. The pairwise-injective two-layer family
(all `C(m,2)` pair outputs with identity kernels) is tabulated exactly for
`n∈{4,5,6}` and declared `m` ranges with constants allowed and discrete
partitions repeatable; e.g. `(|X|,m)=(4,7)` has exact minimum product
`2048=2^3·4^4` (profile `(2,2,2,4,4,4,4)`), while the separately labeled
all-distinct variant has minimum `2916=4·3^6` (profile `(3,3,3,3,3,3,4)`).
All tables are bounded exact certificates, not asymptotic claims.

*Proof.* Exhaustive finite enumeration verifies the counts and the minimal
counterexample; the zero-feasible-tuple statement follows by checking all
`15^3` partition triples. The pairwise-injective minimum is computed by exact
integer product optimization over the declared finite partitions. QED

### 4.3 Corrected canonical gadget, collision bound and product additivity

**Theorem 4.3 (corrected gadget, collision bound and product additivity;
`R19GAP-13/14/15/16`). [Tier 3]** Let `G*` be the canonical gadget with
`|X|=4`, `m=7` broadcast source edges and `21` pair outputs with identity
kernels. Under the standard deterministic message model (constants allowed;
a discrete partition is self-orthogonal and may repeat on constrained edges,
while non-discrete partitions cannot repeat on a constrained pair), the exact
realizable minimum is

```
C(G*) = log2 2048 = 11 bits,
```

attained by the three balanced binary splits and four copies of the discrete
partition, profile `(2,2,2,4,4,4,4)`.  The pair-agreement R4\* bound (with
`q_i∈[1,4]`; its historical nonconstant domain `q_i∈[2,4]` gives the same
minimum) is `1458`, profile `(2,3,3,3,3,3,3)`, so the R4\*-only diagnostic
log-product gap is `log2(2048/1458)=log2(1024/729)` (about 0.4902 bits), not
one bit.  For a q-class partition let `a(q)` be its minimum number of
identified unordered input pairs; on four points `(a(1),a(2),a(3),a(4))=
(6,2,1,0)`.  Pairwise injectivity makes the seven collision sets disjoint, so
`Σ_i a(q_i)≤C(4,2)=6`; since `q^2·2^{a(q)}≥16`, multiplying gives
`(Π_i q_i)^2≥16^7/2^6=2^22`, hence `Π_i q_i≥2048`.  This integer collision
bound `R4c` attains the exact optimum and closes the log-product gap against
the combined bound `max(R4*,R4c)`.  The all-distinct variant has minimum
`2916=4·3^6` and `Δ=1` bit against R4\* alone; it is retained only as a
separately labeled historical variant, not the message model.

For the declared coordinate-wise Cartesian product `G^t` (domain `X^t`, `t`
edge copies, outputs deciding each coordinate), the realizable minimum cost is
exactly additive:

```
    C_realizable(G^t) = t C_realizable(G).
```

Consequently `Δ_combined(G*)=0` and `Δ_combined(tG*)=0`; the historical
distinct-only unbounded-gap claim is refuted for the standard model and
preserved in the lane's historical ledger.  Linear vs nonlinear messages: on
`X=F_2^d` (`d` even) with `q=2^{d/2}`, the pairwise-injective family has
exactly `q+1` pairwise-orthogonal partitions, so linear coset/subspace messages
attain the extremum for `d=2,4` (Desarguesian spread of 5 planes in `F_2^4`,
product 1024); nonlinear one-factorization designs at `n=6,m=5` hit R4\* 243.
**Honest limit:** the corrected pairwise family has no unbounded gap once
`R4c` is included; no superlinear-in-single-gadget gap or connected high-girth separation is proved here, and the exact extremal least-product function (including
Tarry's no-`OA(36,4,6,2)` and unequal-alphabet questions) remains open.

*Proof.* The collision-bound argument above proves `2048` directly from
message semantics and the witness attains it; replacement-partition semantics
was independently enumerated in `round19_gap` and recorded with the historical
refutation in `historical_ledger.md`.  Additivity lower bound: restricting a
realization of `G^t` to any coordinate slice gives a realization of `G` of at
least `C_realizable(G)`; summing over the `t` slices gives `C(G^t)≥t C(G)`.
Upper bound: take the coordinatewise Cartesian product of optimal
realizations; outputs depend only on their coordinate, and every vertex
constraint is local to one copy, giving cost `t C(G)`. QED

---

## 5. Algebra, geometry and ranks

### 5.1 Linear specialization

Let the finite set be `X=V` a finite-dimensional vector space over a declared
field `F` (`F2,F3,F5,F7` or `Q`), and let edge messages be `F`-linear maps
`m_e: V -> W_e` with kernel subspaces `R_e=ker(m_e)`.

**Theorem 5.1 (linear factorization; `R19ALG-A`). [Tier 3]** For finite linear maps
`M: V -> U` and `L: V -> W` over a field, the following are equivalent:
`ker M ⊆ ker L`; `rowspace L ⊆ rowspace M`; there exists a linear map `A`
with `L=A M`; `rank M = rank [M;L]`; and
`dim(rowspace L) - dim(rowspace L ∩ rowspace M)=0`. In global networks, a linear
edge assignment exists iff the rowspaces `R_e` satisfy source, vertex and
output containments and rank/capacity inequalities; every linear realization
induces the normalized monotone submodular rank profile
`rho(S)=dim(sum_{e in S} R_e)` with local tightness
`rho(In(v) ∪ {e})=rho(In(v))`.

*Proof.* The kernel containments and rowspace inclusion are dual under finite
rank-nullity; if `ker M ⊆ ker L`, the induced map on `im M` sending `Mx` to
`Lx` is well-defined and linear, extending to `A` with `L=AM`. The rank and
intersection criteria are equivalent by rank-nullity. Global realizability
reduces to choosing subspace kernels satisfying the same containments; the
perfect matroid/linear rank profile is submodular because subspace dimension
is submodular. QED

**Proposition 5.2 (what partitions lose; `R19ALG-04`). [Tier 3]** Class counts map to ranks as
`|image(m_e)|=|F|^{r_e}` (so class-count log costs become rank times
`log2|F|`), joint class counts become `|F|^{rho(S)}`, and conditional costs
become rank increments. This dictionary is exact for linear partitions, but
not every finite partition is linear: the binary AND partition on `F2^2` has
two classes with non-coset fibers `[1,3]` and period subspace `{0}`
(dimension 0), so its 1-bit nonlinear cost cannot be realized by a linear
message of rank 1 (minimal linear rank is 2). Raw class counts need not be
submodular (`2+2<4+1`); the partition lattice is non-modular (`Pi_3=M_3`,
`Pi_4` contains `N_5`); and partition quotient cardinality is not submodular
(8-point witness `4·5<7·3`). Scalar rank relaxations can be strictly weak: on
`F2^2`, `m_in=[1,0]`, `m_out=[0,1]` have scalar rank `1<=1` but no rowspace
factorization. Field-dependent representability occurs already for `U_{2,4}`
(F3/Q yes, F2 no).

*Proof.* The linear partition is exactly the coset partition of a linear map,
so its fibers all have size `|ker|` and class count `|F|^r`. AND has unequal
fibers so cannot be a coset partition; the listed small witnesses directly
verify non-submodularity/non-modularity and the rank relaxation gap. QED

**Theorem 5.3 (Ingleton separation and representability; `R19ALG-06`). [Tier 3]**
Ingleton's inequality holds for every 4-subspace quadruple of `F2^2` (all 625
checked, zero violations) and declared `F3/Q` instances. An explicit
deterministic profile of four partitions on 8 points has joint class counts
`4,3,5,3,5,4,6,3,5,5,6,6,6,7,7` and violates Ingleton (`2592>2500`), hence no
linear realization over any field exists (by field-homogeneity of the linear
formulas and Ingleton's theorem). The exact profile is a finite certificate;
the classical Ingleton inequality and the Kinser/Vámos/DFG/Zhang–Yeung
representability landscape are cited, not reproved.

*Proof.* For subspaces, Ingleton's inequality is the classical submodular
inequality on the rank profile; the exhaustive `F2^2` check and symbolic
`F3/Q` checks verify it. For the 8-point partition profile, direct evaluation
of the class-count/profile expressions gives the displayed integer counts and
the strict violation `2592>2500`; any linear representation over any field
would satisfy Ingleton for its subspace rank function, contradiction. QED

Linear CA transfer, graph-state cut rank and tensor flattening restriction are
recovered as exact special cases (`R19ALG-07/08`): for
`R_n=GF(2)[S]/(S^n+1)`, `rank_F2(M_p)=n-deg gcd(p,S^n+1)` over all units
tested `n=4,5,6` and `M_pM_q=M_{pq}`; Rule 150 is invertible for `3∤n` and
rank 4<6 at `n=6`; cut rank equals `log2` flattening rank on 76 cuts; and
`flatten_S((A_1⊗A_2⊗A_3)T)=(⊗_{i∈S}A_i) flatten_S(T)(⊗_{i∉S}A_i)^T`
shows flattening ranks are non-increasing under local maps. Strict tensor-rank
drops on `W_4` and a non-submodular flattening-rank witness are recorded; the
full CA layout-wise radius uncertainty does not recover from rank alone.

---

## 6. Resource theory

### 6.1 Declarative resource coordinates and lower bounds

The lane `round19_resource` declares 13 exact resource fields on finite
networks (depth, internal_vertices, edges, source_edges, active_edges,
interaction_vertices, max_classes, sum_classes, comm_product,
local_max_table, local_sum_table, max_span, active_span) and variants
BASE/PRODUCT/LOCALITY/LOCAL_CAP/BROADCAST. Cut and path monotonicity hold for
all finite networks: any cut separating input from all outputs has
`∏_{e∈C} q_e >= q` (where `q` is the output class count), so
`log2` total bits `>= log2 q`; at any vertex `q_e <= ∏_{i∈In(v)} q_i` and
class counts do not increase along paths; at least one active edge is needed
when `q>=2`. These are exact integer inequalities (no floating-point logs).

### 6.2 Exact regions and tradeoffs

**Theorem 6.1 (BASE collapse/star normal form; `R19RES-03`). [Tier 3]** In BASE (a
fixed single output behavior with free output boundary), every realization is
coordinatewise dominated by a depth-1 star using the same source messages at
the uncharged output. A star with capacities `c_i` realizes `F` iff there exist
integers `1<=a_i<=min(c_i,|X|)` with `∏_i a_i >= q`; hence the q-only
achievable region is exact and depends only on `(q,|X|)`. In particular the
minimum maximum class count is `ceil(q^{1/k})` for `k` star edges and the
minimum integer class-sum is the least sum of factors with product `>=q`.

*Proof.* Removing intermediate vertices only removes constraints: any path
from source to output can be replaced by a direct source edge carrying that
source message, with no larger class count (the output decoder can consume the
same tuple). Conversely a star satisfying product `>=q` directly realizes the
behavior by the decoder on the product alphabet. Minimizing the largest factor
or sum of integer factors with product at least `q` gives the stated exact
region. QED

**Theorem 6.2 (serial composition, product and amortization;
`R19RES-04/05/06`). [Tier 3]** Serial boundary gluing adds depth/edges/class sums,
takes maxima of max coordinates, and multiplies communication products; its
optimum is not additive (two `q=2` steps compose to depth 2/edges 2/product 4
vs direct identity depth 1/edge 1/product 2). PRODUCT (coordinate-respecting
disjoint union) gives the exact product region: costs combine by depth max,
additive sums, max, and product multiplication, with
`q_{F^{×k}}=q_F^k`; independent `k` copies have total bits `>= k log2 q_F`,
attained by copies (no amortization gain in BASE). Direct sums are not additive:
tagged disjoint union has `q_1+q_2` classes while untagged has `max(q_i)`, so
`log2(q_1+q_2) != log2 q_1 + log2 q_2`. Shared-prefix local tables amortize as
`T_1+T_0/k` with infimum `T_1`; BROADCAST shared messages give
`log2 q_b + log2 q_h/k` (XOR `q_h=q_b=2` has exact certificate `1+1/k` vs
edge-charged 2). Locality/local-cap tradeoffs give exact small tables; for
`q=6` factors `(6)`/`(2,3)`/`(2,2,2)` give `max classes` `6/3/2`, total class
sums `6/5/6` and `M=2 -> k=3,Q=8,penalty log2(4/3)`.

*Proof.* Serial gluing composes decoders and encoders on the shared boundary
alphabet; counting classes gives the additive/product laws and the strict
suboptimality witness. PRODUCT acts on independent coordinates so every
relation is a componentwise product and the exact region is the product of
component regions. Repeated independent copies are the `k`-fold PRODUCT and
class counts multiply. The direct-sum and shared-prefix/broadcast formulas
follow by counting the global quotient classes and reading off the shared edge
bits. QED

Open items: combined range+local+broadcast+boundary-charge DAG regions,
all-`n` 2D/3D surfaces and a sufficiency characterization of joint regions
remain explicitly open (`R19RES-08`).

---

## 7. Cellular spacetime as a special case

### 7.1 Exact embedding of layered CA presentations

Let a deterministic cyclic layered CA presentation on `n` cells have radii
`R_0,...,R_{tau-1}` and Boolean local rules. Declaring `X=F_2^n` with boundary
inputs `I_i(x)=x_i`, time-slice edges `e=(s,i)` carrying the cell value at
time `s`, and vertices applying the local truth table gives a network
realization in the §1 model with `cap_e=2`, source condition trivial on
available input bits, vertex condition exactly the dependency meet, and output
decoder the last layer. Conversely every deterministic layered CA presentation
yields such a network; the dictionary is exact for both linear and nonlinear
layers. The same embedding works on `d`-dimensional tori with product-box
layers, and a delay-`d` causal streaming transducer embeds as a uniform
time-expanded finite network whose state-edge class count is the
Myhill–Nerode residual count.

**Theorem 7.1 (causal-cone bridge; `R19CA-02/03/04/07`). [Tier 3]** In model `N`, for
every edge `e` the message `m_e` factors through the boundary inputs in the
ancestor set `Anc(e)`; hence every output `F_k` factors through its ancestral
boundary inputs. For a cyclic layered CA on `Z_n` computing a map `f` with
dependency radius `dep(f)`, every presentation satisfies
`Σ_s R_s >= dep(f)`, `tau >= ceil(dep(f)/R0)` when all layer radii `<=R0`,
and wire communication `Ω_wire >= n(2dep(f)+1)` for non-identity `f`. On a
`d`-dimensional torus, after radii `u_1,...,u_s` the output depends only on the
Minkowski box `B(Σ u_t)`, giving `V_cone=∏_i(2Σ_i+1)` and
`Σ_i >= rho_i(p_M)`; for product masks the layered minimum is
`Omega_min=N(2∑_i rho_i+k)` with `k=#{i:rho_i>=1}`, attained by `k` axis
layers and strictly below one box layer `N∏_i(2rho_i+1)` whenever at least
two coordinates are active (`k>=2`; in particular when all `rho_i>=1`).

*Proof.* Induct on layers: the ancestor set of an edge is contained in the
union of ancestor sets of its incoming edges; a layer of box radius `u` expands
a dependency box by Minkowski sum `u`. If `Σ_i<rho_i`, an input at the
maximal support coordinate cannot reach the output, contradicting genuine
dependence. The layer-volume expansion and product-box factorization give the
communication minimum and strict axis inequality. QED

### 7.2 Recovered matched-spectrum pair and new attainability results

For `n>=4, 3∤n`, `R_n=GF(2)[S]/(S^n+1)`, `P_n=1+S+S^{-1}` has inverse
`Q_n=D_k(S^3)=1+∑_{i=1}^k(S^{3i}+S^{-3i})` (`n=3k+r`, `r∈{1,2}`), support
`2k+1`, `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, and `P_n=Q_n` only at `n=4`.
The graph-code duality `C_{P_n}^⊥=C_{Q_n}` and flat Gram formula imply
`B(T_{P_n})=B(T_{Q_n})` on all `2^{2n}-2` labeled cuts, and the product
Hadamard unitary maps one boundary tensor to the other (`R19CA-05`,
recovering Round 18). Under layout minimization `Λ≤R_tw≤R_circ≤ρ` and for
the pair `R_circ=R_tw=1` vs `floor((n-1)/3)` (`R19CA-06`). These are exact
specializations of the message-network model; no static-spectrum function
`f(B)` can separate the pair, while the rule/partition reachability coords
differ.

**Theorem 7.2 (attainability vs algebraic factorization; `R19CA-08`). [Tier 3]** In
the binary translation-invariant reversible linear radius-one CA regime,
every layer is a radius-one unit mask and the radius-one unit group is
`G_n=<S,P_n>` with canonical form `S^s P_n^j` and `d_n=ord(P_n)`. The exact
minimum depth is the word length
`D_1(S^s P_n^j)=j+min(s,n-s)`; for `Q_n=P_n^{-1}` it is `d_n-1`. The causal
cone bound `floor((n-1)/2)` is attained at `n=5` and all `n=2^A` (`A>=2`) and
fails strictly elsewhere among certified `n<=43` within the declared
`3∤n` regime (max ratio `14563/9` at `n=37`). Unboundedness of the ratio
`D_1/dep` reduces exactly to the open question
`sup_{m odd,3∤m} ord(P_m)/m = infinity`.

*Proof.* Both the shift `S` and `P_n` are polynomials in `S`, hence commute;
the order recurrence gives `G_n≈Z_n×Z_{d_n}` with canonical form `S^sP_n^j`.
The normal-form reduction gives the word metric
`D_1(S^sP_n^j)=j+min(s,n-s)`; therefore `D_1(P_n)=1` and
`D_1(Q_n)=d_n-1` because `Q_n=P_n^{-1}`. Comparing with the causal-cone
dependency bound `rho(Q_n)=floor((n-1)/2)` gives the equality criterion,
the certified ratio table and the reduction to `sup ord(P_m)/m`. QED

**Theorem 7.3 (communication-constrained product force; `R19CA-09`). [Tier 3]** For
the `d`-dimensional product Rule-150 mask `p=∏_{i=1}^d P_{n_i}`
(`n_i>=4,3∤n_i`), `rho_i(p)=1`, `dep(p)=1` in the product-box metric, and a
single box layer of radius `(1,...,1)` computes `p` at depth 1 with
communication `N 3^d`. The exact minimum communication is `3dN`; constraining
communication to that minimum forces `d` axis layers, so the minimum
execution depth is `d` while propagation distance is 1, giving an unbounded
depth-to-propagation ratio `d` as `d→∞`. All `d>=2` are proved; DP certifies
`d=2..5`.

*Proof.* For the product box, each coordinate layer is a factor `P_{n_i}`;
the `Omega_min=3dN`
factorization forces exactly one nonzero axis layer per coordinate, so depth
is at least `d` and `d` axis layers attain it; propagation distance in the
product metric is 1 because each single layer has radius 1. QED

For nonlinear layers, the dependency-cone inequalities are alphabet-size
independent, and the affine obstruction for partitioned 2-block layers
(`S_4=AGL(2,2)`, closure sizes 48,360,3072 at n=4,6,8; `P_8,Q_8` outside)
is recorded; all finite certificates and open items (`R19CA-10/11/12`) retain
their declared caps. `round19_ca_recovery` checks 38 Rule-150 rows, all
17,404 cuts at `n=5,7`, 320 Gram spots and 276/16/1772 suffix-profile rows
with zero mismatches.

---

## 8. Cybernetics and interactive behavior

### 8.1 Finite interaction frames and one-shot necessity

A declared deterministic interaction frame consists of finite horizon `T`,
state set `X`, disturbance/action sets `D,A`, observation set `Y`, initial
uncertainty `X_0⊆X`, observation map `h`, transition `δ(x,d,a)`, action-dependent
observation, and target/goal sets. A controller is a finite-state machine with
initial state, action map and memory-update map.

**Theorem 8.1 (blockwise common-action and exact hitting number;
`R19CYB-02`). [Tier 3]** For a finite one-shot table `φ:D×A→Z` with per-disturbance
goal sets `G_d` and admissible action sets `R_d={a:φ(d,a)∈G_d}`, a memoryless
observation regulator exists for observation partition `π` of `D` iff every
block `B∈π` has `⋂_{d∈B} R_d != ∅`. Equivalently full access exists iff all
`R_d` are nonempty. The minimum number of admissible observation classes is the
exact hitting number `τ` of the family `{R_d}`, and the admissible partitions
are those refining the block condition. A Helly obstruction witness
`R=[{0,1},{1,2},{0,2}]` has pairwise intersections nonempty but triple
intersection empty, `τ=2`, with 4/5 partitions admissible.

*Proof.* An observation strategy assigns one action per observed block; it
works iff that action lies in every `R_d` of the block, giving the intersection
condition. Minimum admissible observation classes measure how many blocks are
needed to cover the demand family by sets with common actions, i.e. the
hitting number. The three-demand witness directly checks pairwise/nonempty
triple intersections. QED

**Theorem 8.2 (integer requisite variety and deterministic good regulator;
`R19CYB-03/04`). [Tier 3]** Under Ashby's column-injectivity hypothesis (for each
action `a`, `d↦φ(d,a)` is injective on `D`), every deterministic strategy
`h:D→A` satisfies `V_O·V_R >= V_D` where `V_D=|D|`, `V_R=|image(h)|` and
`V_O=|{φ(d,h(d))}|`; equivalently `V_O>=ceil(V_D/V_R)` and
`log2 V_O >= log2 V_D - log2 V_R` for fixed goal of size `s` variants with
matching bound. Failures occur without column injectivity (constant-table
collision gives `1<4`), restricted actuation (bound can hold with no regulator)
and partial observation (trivial partition fails while a discrete partition
works). For demand lists `R_d`, any good policy `h(d)∈R_d` must separate every
incompatible pair `R_d∩R_{d'}=∅`; an observation partition of a good
memoryless policy must separate incompatible pairs, and when demand lists are
pairwise disjoint, `h` and the observation partition are determined by the
demand sets. The deterministic good-regulator/model statement is proved with
incompatible-demand separation and converse; the Conant–Ashby entropy theorem
is explicitly not re-proved.

*Proof.* For any strategy, for each pair `(d,a)` with `h(d)=a`, the
column-injectivity hypothesis assigns distinct outputs to distinct `d` in the
same action class; counting pairs `(d,h(d))` by action and observation classes
gives `V_D <= V_O·V_R`. The failures and good-regulator separation follow
directly from the demand-set definitions. QED

**Theorem 8.3 (belief recursion and time-unrolling; `R19CYB-05/06`). [Tier 3]** For a
belief `B` and action `a`, define
`B_{a,y}={δ(x,d,a):x∈B,d∈D,h(δ(x,d,a),a)=y}`. Then `Win_0(B)` iff
`B⊆target`, and `Win_r(B)` iff some action `a` makes all nonempty `B_{a,y}`
winning at horizon `r-1`; a horizon-`T` controller exists iff
`Win_T(B_0(y_0))` for every possible initial observation. Every finite-state
controller on a finite-horizon frame unrolls to a layered finite DAG in the
§1 model with global input `X_0×D^T`, controller/plant/observation vertices
and output boundary, and its edge class counts give an exact resource
certificate.

*Proof.* Induction on horizon: a policy chooses an action now and a
continuation policy after each observation outcome; the belief update is
exactly the set of reachable states consistent with the observed outcome.
Time-unrolling writes the controller state, plant state and observation at each
time as edge messages; local transition/observation functions give the vertex
compatibility condition. QED

Exact bounded certificates (`R19CYB-07/09/10/11`) include: a `T=2,X=4,D=2,A=2,Y=2`
probe where 0 open-loop sequences work, exactly 1 of 4 memoryless observation
policies wins, 1 of 4 full-history strategies wins, with a 7-node/4-leaf
interaction tree; a `T=3,X=6` memory-necessity frame where `0/4` memoryless
policies (equivalently `0/4` one-state controllers) win while `24/256`
two-state controllers win and safe sets are disjoint; a 64-model adaptation family with
`308` individually regulable ordered pairs having no common policy and `100`
identical-observation conflicts; belief DP checked against brute force
`4096/4096` and `2224/2224`; and exact finite ashby/table ledgers
(19,683 scanned / 216 column-injective at `D=A=Z=3`, 0 Ashby violations).
Limits: all scans bounded by declared caps; no stochastic POMDP, universal
Ashby law, Conant–Ashby entropy theorem re-proof, Francis–Wonham
internal-model-principle derivation, or biological/physical/agency claim is
made.

---

## 9. What behavior determines organization

The results yield a precise, scoped answer to the organizing question.

1. **Local necessity is exact at a vertex.** The internal message `m_e` can
   be computed from incoming messages iff `ker(m_e)` contains the meet of the
   incoming kernels (`⋂ ker(m_i) ⊆ ker(m_e)`; empty meet = `top`). This is the
   classical quotient-factorization criterion; no hidden algebra is needed
   (Theorem 2.1).
2. **Global organization is a simultaneous partition-lattice constraint
   problem.** For a fixed finite DAG, capacities, sources, fanout and outputs,
   realization is exactly a single edge-relation assignment satisfying (S),
   (V), (F), (O), (C). Capacity-free instances collapse to meet propagation;
   capacities turn it into a finite lattice CSP with exact solver and minimal
   infeasibility certificates (Theorem 2.2, Theorem 2.3 and Proposition 2.4).
3. **Boundary behavior alone is insufficient.** Complete labeled spectra and
   even local-unitary equivalence do not determine causal realization costs:
   the Rule-150 inverse pair has identical `B(T)` and product-Hadamard
   local-unitary relation while its fixed-layout one-layer radius, depth,
   communication volume and streaming memory diverge (Theorem 7.2 and §7.2).
   For arbitrary interfaces, the minimal sufficient quotient `D_E(A)` is
   characterized by continuation equivalence but can fail to be congruent or
   canonical under restricted operations/non-closed continuation families
   (§3).
4. **Local relaxations can be insufficient, but the corrected pairwise
   family is closed by collision costs.** The organization gap
   `Δ=C_realizable-C_local≥0` vanishes on declared chains, trees (with the
   appropriate combined bound) and reconvergent diamonds; it is strictly
   positive on a minimal 3-edge kernel-shape counterexample (`Δ=1` bit). On
   the canonical pairwise gadget `G*` the standard model has exact optimum
   `2048` versus R4\* `1458` (diagnostic log-gap `log2(1024/729)`), while the
   integer collision bound R4c=2048 closes the gap for the combined declared
   bounds; the all-distinct `2916` variant and its 1-bit/unbounded additive
   claims are preserved as refuted historical entries (Theorems 4.1–4.3).
   Product additivity of `C_realizable` is exact.
5. **Algebraic/geometric specialization is partial.** Linear messages reduce
   the problem to subspace arrangements, matroids and rank profiles with exact
   linear factorization and exact rank/class-count dictionary, but lose
   nonlinear partition distinctions (AND on 8 points; 8-point Ingleton
   violation `2592>2500`; field-dependent representability), and rank/entropy
   scalar relaxations can fail (Theorem 5.1–5.3). Tensor restriction recovers
   exactly the flattening-rank aspects, not the full partition realization
   problem.
6. **Resource and CA geometry recover from the same model.** The BASE exact
   region is a star factorization; composition/product/amortization give exact
   tradeoff laws and counterexamples (§6); deterministic layered cellular
   automata embed exactly as time-unrolled message networks, recovering the
   Rule-150 matched-spectrum pair, causal-cone lower bounds, intrinsic
   coordinates, transducers/Myhill–Nerode laws, 2D/higher-dimensional box
   factorization and unbounded communication-constrained depth ratios
   (§7).
7. **Cybernetics is a bounded interactive special case.** Finite frames,
   partial observation and feedback unroll into the same network; blockwise
   common-action conditions, exact integer requisite variety and deterministic
   good-regulator statements are proved with explicit failures and resource
   certificates, while stochastic/entropic/biological extensions remain
   outside scope (§8).

**What remains open.** General capacity-constrained closed forms and
complexity of the partition CSP; superlinear/growing-relative single-gadget
gap families and exact extremal pairwise-orthogonal designs (containing
Tarry's `OA(36,4,6,2)` question); canonical minimal interfaces under costs and
restricted operations; infinite-`X` compactness; adaptive/one-way capacity
separations beyond finite caps; combined locality+local-table+broadcast+boundary
resource regions and all-`n` surfaces; exact non-submodularity/entropy
characterizations; full all-`n` odd Rule-150 multiplicative order and
unbounded `sup ord(P_m)/m`; nonlinearly matched pairs outside caps; and a general
universal characterization beyond the declared linear, symmetric, threshold,
class-A and bounded-network classes. These are honest research directions, not
blockers, and no statement above promotes them to resolved theorems.

---

## 10. Prior art, adversarial audit and scope

An independent primary-source and adversarial lane (`round19_prior_art`,
R19AUD) audited the proposed framework against 27 source records, 9 search
response ids and 31 fetch records. Its main findings are incorporated:

- The local kernel-factorization criterion is the classical quotient-
  factorization/partition-lattice lemma (Armstrong 1974 functional
  dependencies; Birkhoff partition lattice; Witsenhausen 1976 zero-error side
  information; Appuswamy et al. 2011 Definition I.4/Remark I.6; Koulgi et al.
  2003). The global fixed-DAG problem is a finite deterministic zero-error
  specialization of network coding for computing (Ahlswede et al. 2000;
  Li–Yeung–Cai 2003; Appuswamy et al. 2011), and organization-gap phenomena
  are familiar relaxation gaps (Appuswamy et al. Theorem IV.7; Yang 2017;
  Zhang–Yeung 1998; Dougherty–Freiling–Zeger 2005).
- Partition structure matters: `Pi_3=M_3` non-distributive, `Pi_4` contains
  `N_5`, class counts do not determine meet size, and scalar inequalities are
  not equivalent to kernel containment. Automata/behavioral/coalgebraic
  (Moore 1956; Willems 2007; Rutten 2000), categorical (Fong 2015; Spivak
  2022), cybernetics (Ashby 1958; Conant–Ashby 1970), graph entropy
  (Körner 1973; Gács–Körner 1973; Lovász 1979), tensor restriction (CVZ 2023;
  Håstad 1990), CSP (Zhuk 2017; Bulatov 2017), database dependencies/data
  exchange (Fagin–Kolaitis–Popa 2005; Denning 1976) and finite-state
  realization are classical/analogous/specialized contexts, not consequences
  of a proved new universal algebra.
- Specification faults found by the audit were fixed in Revision 2 of
  `ROUND19_BRIEF.md`: empty meet = `top`; per-edge/per-copy integer capacity
  and exact ceil-bit accounting; free fanout/uncharged boundaries; fixed
  topology; unrestricted local gate class; relaxation-by-cost-preserving
  restriction with explicit edge charging; time-unrolling semantics; three
  scope tiers; and no completed-unification/priority claims. Records not
  text-fetched in the audit (e.g. Witsenhausen 1976; Körner 1973;
  Gács–Körner 1973; DFE 2005; Bulatov 2017) remain marked secondary/
  unverified and are not used for promoted theorem numbers; they are listed
  here only as prior-art context.

**Scope boundaries.** Out of scope throughout: quantum mechanics, special
relativity/particle physics, biology/agency, P-vs-NP or other major open
problem resolutions claimed without proof, counting definitions/reformulations/
catalogues/tests as substantive advances, asymptotic conclusions from finite
enumerations, unsupported priority/novelty claims, and any deletion or
dilution of prior Rounds 1–18 negative/scoped/refuted results. All central
claims are exact finite-set, integer/Fraction, GF(2)/finite-field or symbolic
statements with declared caps; finite scans certify only Tier-2 facts.

---

## 11. References and certificate map

### 11.1 Primary and classical literature (exact records in committed Round-19 lanes)

1. W. W. Armstrong, *Dependency Structures of Data Base Relationships*, IFIP
   1974 (functional dependencies/full families; fetched, source ledger).
2. E. F. Moore, *Gedanken-experiments on Sequential Machines*, 1956,
   DOI `10.1515/9781400882618-006`.
3. A. Nerode, *Linear Automaton Transformations*, Proc. AMS 1958,
   DOI `10.1090/S0002-9939-1958-0135681-9`.
4. J. C. Willems, *The Behavioral Approach to Open and Interconnected
   Systems*, IEEE Control Systems Magazine 2007, DOI `10.1109/MCS.2007.906923`.
5. J. J. M. M. Rutten, *Universal coalgebra: a theory of systems*, TCS 2000,
   DOI `10.1016/S0304-3975(00)00056-6`.
6. H. S. Witsenhausen, *The zero-error side information problem and chromatic
   numbers*, 1976 (record metadata; not text-fetched in the audit).
7. J. Körner, *Coding of an information source having ambiguous alphabet and
   the entropy of graphs*, 1973 (record; secondary context); P. Gács and
   J. Körner, *Common information is far less than mutual information*, 1973;
   L. Lovász, *On the Shannon Capacity of a Graph*, IEEE TIT 1979,
   DOI `10.1109/TIT.1979.1055985`.
8. R. Ahlswede, N. Cai, S.-Y. R. Li and R. W. Yeung, *Network Information
   Flow*, IEEE TIT 2000, DOI `10.1109/18.850663`.
9. S.-Y. R. Li, R. W. Yeung and N. Cai, *Linear Network Coding*, IEEE TIT
   2003, DOI `10.1109/TIT.2002.807285`.
10. P. Koulgi, E. Tuncel, S. L. Regunathan and K. Rose, *On Zero-Error Source
    Coding with Decoder Side Information*, IEEE TIT 2003,
    DOI `10.1109/TIT.2002.806154`.
11. R. Appuswamy, M. Franceschetti, N. Karamchandani and K. Zeger, *Network
    Coding for Computing: Cut-Set Bounds*, IEEE TIT 2011,
    DOI `10.1109/TIT.2010.2095070` (Definitions I.4/I.5, Remark I.6,
    Theorem IV.7).
12. S. Yang, *Comments on Cut-Set Bounds on Network Function Computation*,
    arXiv:1501.01084v3 / DOI `10.48550/arXiv.1501.01084`.
13. Z. Zhang and R. W. Yeung, *On Characterization of Entropy Function via
    Information Inequalities*, IEEE TIT 1998, DOI `10.1109/18.681320`.
14. R. Dougherty, C. Freiling and K. Zeger, *Insufficiency of Linear Coding in
    Network Information Flow*, IEEE TIT 2005, DOI `10.1109/TIT.2005.851744`
    (record secondary in the audit).
15. W. R. Ashby, *Requisite variety and its implications for the control of
    complex systems*, 1958; R. C. Conant and W. R. Ashby, *Every good regulator
    of a system must be a model of that system*, Int. J. Systems Science 1970,
    DOI `10.1080/00207727008920220`.
16. R. Fagin, P. G. Kolaitis and L. Popa, *Data Exchange: Getting to the Core*,
    TODS 2005; D. E. Denning, *A Lattice Model of Secure Information Flow*,
    CACM 1976, DOI `10.1145/360051.360056`.
17. M. Christandl, P. Vrana and J. Zuiddam, *Universal points in the asymptotic
    spectrum of tensors*, JAMS 2023, DOI `10.1090/jams/996` (arXiv:1709.07851);
    J. Håstad, *Tensor Rank Is NP-Complete*, JCSS 1990, DOI
    `10.1016/0196-6774(90)90014-6`.
18. D. Zhuk, *A Proof of the CSP Dichotomy Conjecture*, FOCS 2017,
    DOI `10.1109/FOCS.2017.38`, arXiv:1704.01914; A. A. Bulatov, *A Dichotomy
    Theorem for Nonuniform CSPs*, FOCS 2017, DOI `10.1109/FOCS.2017.37`.
19. B. Fong, *Decorated Cospans*, arXiv:1502.00872; D. I. Spivak, *A reference
    for categorical structures on Poly*, arXiv:2202.00534.
20. Pairwise-orthogonal design bounds and orthogonal arrays (Bush bound;
    Tarry's no-`OA(36,4,6,2)` open limit) are discussed and certified in
    `round19_gap`; they are context/limits there, not used as unproved
    quantitative premises in this manuscript.
21. D. Hernandez Serrano and A. Martin del Rey, *A closed formula for the
    inverse of a reversible cellular automaton with (2R+1)-cyclic rule*,
    Appl. Math. Comput. 357 (2019) 23–34, DOI `10.1016/j.amc.2019.03.060`
    (Rule-150 inverse prior art; exact source record in `round19_ca_recovery`).
22. J. Kari, *Cellular Automata* lecture notes (University of Turku, 2024)
    and P. Beaur and J. Kari, *Decidability in Group Shifts and Group Cellular
    Automata*, MFCS 2020, LIPIcs 170 Art. 12, DOI
    `10.4230/LIPIcs.MFCS.2020.12` (background notation/caveats; source record
    in `round19_ca_recovery`/`round19_foundation`). Kinser, Vámos and related
    non-Shannon/representability context is cited in `round19_algebra`; those
    names are context pointers, not promoted theorem-number sources.

### 11.2 Exact certificate map (committed lanes)

- `round19_foundation` (R19FND-01..12; 9/9 checks, 24 tests): model,
  quotient-factorization theorem, global realization equivalence, capacity
  collapse/partial extension, monotonicity/no-least-element, exact solver and
  7,425-call bounded atlas.
- `round19_distinctions` (R19DIST-01..13; 18/18 checks, 25 tests):
  continuation quotients, universal minimal quotient, finite separating
  subfamily, adaptive closure, DFA/communication/matroid/lattice censuses,
  causal-cut gap and non-canonicity/failure witnesses.
- `round19_gap` (R19GAP-01..16; 10/10 checks; corrected baseline): valid
  local relaxations including R4c collision bound, chains/trees/diamonds
  exactness, exhaustive 512-network gap census, minimal structural 3-edge
  counterexample, corrected `G*` optimum `2048` (profile `(2,2,2,4,4,4,4)`),
  R4* `1458` diagnostic log-gap `log2(1024/729)`, combined gap `0`, exact
  product additivity, separately labeled distinct-only `2916` historical
  variant, linear vs nonlinear extremality; refuted old values preserved in
  `historical_ledger.md`.
- `round19_algebra` (R19ALG-01..09; 8/8 checks, 13 tests): linear
  factorization/global realization, partition-to-rank dictionary and losses,
  AND/U24 field-dependence, Ingleton `2592>2500` separation, CA transfer-ring
  and tensor-flattening recoveries.
- `round19_resource` (R19RES-01..09; 12/12 checks, 10 tests): cut/path bounds,
  BASE star normal form and exact q-only region, serial/product/direct-sum
  laws, amortization/broadcast, locality/local-cap tradeoffs.
- `round19_ca_recovery` (R19CA-01..13; 10/10 checks): exact CA/transducer
  embeddings, recovered Rule-150/matched-spectrum/intrinsic/2D/higher-d
  results, causal-cone bridge, depth-vs-symbolic-factorization and
  communication-constrained depth ratio theorems.
- `round19_cybernetics` (R19CYB-01..12; 12/12 checks, 9 tests): frames,
  blockwise hitting theorem, integer Ashby bound, deterministic good-regulator
  statement, belief DP, time unrolling, probe/memory/adaptation certificates.
- `round19_prior_art` (R19AUD-01..16; 13/13 checks, 8 tests): 27-source
  primary ledger, 9 search ids, 31 fetch records, classical-anchor findings,
  specification faults, Revision-2 required coordinator changes preserved.
- Independent audits `round19_core_audit` (14/14 checks; 32 confirmed/8
  qualified/4 refuted/3 open after baseline repair), `round19_applied_audit`
  (12/12 checks; 50 verdict rows, 11 discrepancies) and
  `round19_manuscript_audit` (9/9 checks; historical 15 discrepancies
  D01–D15 with remediation verified; 64/64 numeric cross-checks), plus all
  historical Rounds 1–19 ledgers preserved. The 11 Round-19 lanes carry 139
  claims and 153 targeted tests across 11 files; the repository snapshot has
  5,285 historical Round-19 claims and 4,471 tests/352 files with 88 Round-19
  manifest hashes. The Round-20 extension adds 13 lanes and 168 claims (151
  lane claims plus 17 Lean claims), 4,661 tests/366 files and 105 Round-20
  manifest hashes; the corrected Round-20 snapshot has 5,457 total claims.
- **Round-20 integrated extensions** (see `report_round20.md` and the
  `round20_*` certificate lanes): the baseline correction is independently
  audited (`round20_baseline_audit`), operational semantics and the
  three-problem separation are in `round20_foundation`, the four-state graph
  program (`round20_graph`, `round20_graph_theory`) proves uniform binary cap
  iff 3-colourability, the weighted collision-alpha lower bound
  `C_w(H) >= 2W-3α_w(H)` with its equality scope, the sharp unweighted
  collision-budget profile relaxation `R20GT-06` (general weighted
  minimization remains open and the weighted collision-budget converse is
  refuted by `C4`), exact complete/bipartite/cycle values, conditional
  citation-dependent high-girth local-vs-global scope (no constructive family
  is built), and `t`-copy `GF(2^t)` projective-direction encoding; `round20_composition`/`round20_csp_hierarchy` add partial-domain
  continuations, join-tree/RIP gluing, hierarchy inclusions, holonomy and
  contextual composition/fusion gaps; `round20_ca_repair`/`round20_ca_nonlinear`
  repair and extend CA statements; `round20_algebra_ca_control` synthesizes
  algebra/CA/control; `round20_solver`/`round20_solver_audit` give two
  independent exact solvers; `round20_prior_art` records 38 sources, 19 fetched
  files, 12 topics, 8 novelty verdicts and 7 uncertainty items (including
  verified high-girth source records with explicit scanned/metadata caveats).
  The Mathlib-free `NecessaryOrganization` Lean library (12 modules + umbrella,
  123 public declarations/probes, theorem map, checker) builds in 93 default
  Lake jobs and 29 target jobs, with 123 theorem probes within the allowed
  axiom footprint and explicit open statuses; NO-10/NO-11 are explicitly
  partial/open with no `FieldDuality` hypothesis or definitional `wordLength`
  coverage, retaining concrete finite cyclic-ring checks and dimension-one
  GF(2) duality. These are exact finite-model and analytic results,
  not a completed universal theory or priority claim; all open problems from
  Rounds 1–20 remain explicit.

All certificate files are deterministic canonical JSON with SHA-256 manifests;
full-repository reproduction is verified by
`REPRO_JOBS=16 bash tools/reproduce.sh --quick` (0 failures) under clean
`origin/main`.


## 12. Round-20 extension snapshot

The Round-20 baseline repair corrects the standard-message-model optimum of
`G*` to `2048=2^3·4^4` (profile `(2,2,2,4,4,4,4)`) while retaining the
distinct-partitions-only `2916=4·3^6` value as a labelled historical variant,
with `R4*=1458`, collision bound `R4c=2048` and combined gap `0`; the
independent baseline audit and historical ledger are in
`experiments/round20_baseline_audit` and
`experiments/round19_gap/historical_ledger.md`.  Round-18 Proposition 6.1 and
Theorem 6.2 are repaired in `round20_ca_repair` and
`manuscript_cellular_spacetime.md`.  The four-state graph program proves
`binary cap iff 3-colorable`, the weighted collision-alpha lower bound
`C_w(H) >= 2W-3α_w(H)` with its equality scope, the sharp unweighted
collision-budget profile relaxation `R20GT-06`, and exact unweighted
complete/bipartite/cycle values; general weighted minimization is not claimed
(the weighted collision-budget converse is refuted by `C4` and exact weighted
optimization remains open). The conditional high-girth argument separates
cardinality/edge-decoupled local bounds assuming external existence theorems
cross-checked in the verified source ledger (no constructive family is built;
the LPS original scan lacks a text layer and Hoffman is secondary-corroborated),
within the declared scope and not against global alpha-aware hierarchies.  The
composition, CSP/gluing, CA-nonlinear, algebra/CA/control, solver, prior-art
and Lean lanes supply the remaining Round-20 extensions; the formal library
`NecessaryOrganization` has 12 modules plus umbrella, 123 public
declarations/probes checked with allowed axioms and an acyclic import graph,
with NO-10/NO-11 explicitly partial/open (no tautological `FieldDuality` or
definitional `wordLength` coverage). All open problems and bounded caps remain
explicit; this extension is not a completed universal characterization.


## 13. Round-21 extension: joint encoding, regularization and Lean upgrade

**Theorem 13.1 (joint-encoding regularization law; `R21JE-02/03/04`, `R21JA-02/03`). [Tier 3]**
Let `H` be a finite simple graph, `t>=1`, `X={0,1,2,3}`, and let a `t`-copy
realization assign partitions `pi_v` of `X^t` with `q_v` classes so that
`pi_u ^ pi_v` is discrete on every edge; constants (`q_v=1`) are allowed.
For nonnegative rational weights `w`, define `C_t^w(H)`, `C_t^{w,ceil}(H)` and
`tau_f^w(H)` as in `experiments/round21_joint_encoding/notes.md`.  Then for
every `t>=1` both costs are at least `2t*tau_f^w(H)`.  Moreover, using an
optimal half-integral cover `x in {0,1/2,1}^V` and
`T(chi)=1` if `chi<=3` else `ceil(log_2(chi-1))` with
`chi=chi(H[V_{1/2}])`, for every `t>=T(chi)` one has exact equality
`C_t^w(H)=C_t^{w,ceil}(H)=2t*tau_f^w(H)`.  For unweighted `w=1`, the
attaining product is `2^{2t*tau_f(H)}`.  Consequently every finite graph
attains its LP lower bound for all sufficiently large `t`; batching with
constants allowed eliminates the one-shot simultaneous-representation
obstruction in this model.  *Proof.*  Discrete meet implies `q_u q_v>=4^t`
on every edge (each class-pair intersection has size at most one), so both
log and ceiling edge costs are at least `2t`.  Averaging against a dual
fractional matching and strong LP duality gives the weighted lower bound.
Half-integrality of vertex-cover LP extreme points gives an optimal
`x in {0,1/2,1}^V`; assign constant partitions on `x=0`, discrete partitions
on `x=1`, and `GF(2^t)` linear-functional direction partitions (`q=2^t`) to
`x=1/2`, choosing distinct directions for adjacent half-integral vertices via
a proper coloring with `chi` colors and the `2^t+1` projective directions.
Distinct directions are linearly independent, so adjacent partitions meet
discretely; costs are `0,t,2t=2t x_v`, attaining the bound in both cost
conventions. ∎

**Theorem 13.2 (clique threshold and regularization taxonomy;
`R21JE-06`, `R21REG-02/03/04/05`, `R21REGA-02`). [Tier 3]**  For `m>=2`,
`tau_f(K_m)=m/2` and `C_t(K_m)=m*t` iff `m<=2^t+1`; if `m>2^t+1` then
`C_t(K_m)>m*t` by the pair-agreement/Bush bound `q+1`, and at `t=1` the exact
base cost is `2m-3` bits for `m=3..8`.  Thus `K_m` (`m>=4`) has one-shot gap
`m-3` bits removed by batching.  By contrast: (i) bipartite graphs have
integral optimal cover, threshold 1, and `C_t=2t*tau` for all `t>=1`;
(ii) with constants forbidden the star `K_{1,k}` has exact cost
`2t+k-1=2t*tau+k-1`, an additive gap surviving every finite `t`;
(iii) under copywise product-form local maps `C_t^{prod}(H)=t*C_1(H)`, so
`K_m` retains a linear gap `t(m-3)` at every `t`.  *Proof.*  Lower bounds
follow from edge product and LP dual averaging; upper constructions use
constant/discrete partitions or the `2^t+1` projective directions.  The
star lower bound follows from `q_leaf>=2` and `q_center q_leaf>=4^t`
attained by `center=state>>1`, `leaf=state&1`; product-form feasibility is
equivalent to base feasibility coordinatewise, so costs scale by `t`. ∎

**Proposition 13.3 (exact certificates, solvers and Lean correspondence;
`R21GX-02/03/04`, `R21FND-01/02/03`, `R21CAR-01/02/03`,
`R21SOLV-01/02/03`, `R21SRC-01/02`, `R21FCA-01`). [Tier 2]**  Finite exact
certificates cover all 52 unlabeled graphs `n<=5` (1,2,4,11,34), 218 weighted
`n<=4` cases by two independent exact solvers with verified primal witnesses
and dual negative certificates, all 36 base `t=1` allowed/forbidden rows, 26
bipartite graphs at `t=1,2,3`, clique `m=2..9`, `GF(2^t)`/`GF(3^t)`
directions, shared-interface gluing counts, Rule-150 ring orders/word metrics
for declared `n`, and monomial layout defects for `4|n<=32`.  The
`NecessaryOrganization` Lean library now has 13 modules + umbrella and passes
the checker with 152 theorem probes, NO-01..NO-18.  `JointEncoding.lean`
defines `CtValue` (exact weighted ceiling minimum relation), `TauFValue`
(rational fractional vertex cover LP optimum relation), `HalfIntegralCover`,
`TauFHalfValue`, `ProjectiveFamily`, `DirectionAssignment`, `DualCertificate`,
and `OrganizationRegime`, and proves `classCount_product_ge_of_meetDiscrete`,
`edge_bits_lower_bound`, `weighted_lower_bound_of_dual`,
`coverPartition_feasible`, `weightedCeilCost_coverPartition`, the
certificate-scope weighted law `weighted_joint_encoding_law_certified`, the
general clique lower bound and conditional/equality threshold
`clique_threshold_of_projective_family`, the concrete `clique_threshold_two`
from `Gstar.dirPart5`, and concrete regularization separation
`regularization_constants_gap` (star K_{1,2}: constants-allowed exact 2 vs
constants-forbidden exact 3).  `Gluing.lean` proves finite shared-interface
gluing `shared_interface_gluing_iff`/`shared_interface_cost_product`;
`Gstar.k4T2_*` remains the concrete GF(4) product-256 certificate.  The refuted
threshold-free all-`t` statement is preserved as row `R21JE-11`; the
certificate form leaves half-integrality/LP-existence and all-`t` projective
family existence explicit, and full operational DAG equivalence remains open.
*Proof.*  The finite claims are verified by exhaustive exact enumeration, the
two independent `Fraction` solvers, independent audit lanes and the Lean
checker; no finite check is promoted to an all-`n` theorem, and the open
frontier is recorded in `report_round21.md` §6. ∎

### 13.1 Novelty matrix and theorem-to-Lean correspondence

| Component | Status / source basis | Lean / lane correspondence |
|---|---|---|
| Half-integral vertex-cover LP, LP duality | classical prior (`NEMHAUSER_TROTTER1975` metadata, own tight-edge proof) | `R21JE` notes; theorem 13.1 |
| Bush `q+1` bound / finite-field directions | classical prior (`BUSH1952`, `MANGANIELLO2008` fetched, `GORLA_RAVAGNANI2013` fetched) | `R21JE`; `R21GX`; `k4T2_*` NO-18 |
| `C_t=2t*tau_f` constants-allowed joint law | finite structural specialization (no priority claim) | `R21JE` + `R21JA`; theorem 13.1; Lean `JointEncoding.weighted_joint_encoding_law_certified` (certificate form with definitions `CtValue`, `TauFValue`, `HalfIntegralCover`, `ProjectiveFamily`), concrete `clique_threshold_two`; all-t projective family/LP existence remains certificate-scope/open |
| Regularization taxonomy / constants-forbidden / product-form survival | bounded lane synthesis with exact finite witnesses | `R21REG` + `R21REGA`; theorem 13.2; Lean `JointEncoding.regularization_constants_gap` (star K_{1,2}: allowed 2 vs forbidden 3) and `OrganizationRegime` |
| 3-colourability one-shot anchor; order-6 MOLS background | classical (`MEAGHER2007` fetched, `STINSON1984`/`BETTEN2020` metadata) | `R21GX` scope; `threeColorable_iff_binaryCap` |
| Shared-interface gluing | finite partition-component theorem + disjoint-argmin witness | `R21FND` + `R21FCA`; Lean `Gluing.shared_interface_gluing_iff`/`shared_interface_cost_product`; general network interface optimization open |
| Finite exact certificates and solvers | bounded exact verification only | `R21FND`/`R21CAR`/`R21SOLV`/`R21SRC`; checker 152 probes, 13 modules |

## 14. Round-22 irreducible organization under arbitrary joint encoding

**Theorem 14.1 (thresholded weighted constants-forbidden law; `R22CF-02/03`, `R22CFA-02..05`).
[Tier 3]** Let `H` be a finite simple graph with nonnegative rational weights `w`, `W=sum_v w_v`,
and let `x in {0,1/2,1}^V` be an optimal half-integral fractional vertex cover with
`V=V_0 union V_{1/2} union V_1` and `chi=chi(H[V_{1/2}])`. Define
`T_dir=min{t>=1:2^t+1>=chi}` and `T_aff=1` if `V_1` is empty, otherwise
`min{t>=1:2^{2t-1}-|V_{1/2}|2^{t-1}>=|V_1|}`. Then for every `t>=max(1,T_dir,T_aff)`,
`C_{t,+}^w(H)=C_{t,+}^{w,ceil}(H)=W+(2t-2)tau_f^w(H)`; a uniform sufficient threshold is
`t>=ceil(log_2(|V|+2))`.

**Proof.** Since every constants-forbidden message is nonconstant, `q_v>=2` and
`c_v=log_2 q_v>=1`; discrete meet gives `q_u q_v>=4^t` and `c_u+c_v>=2t`. For `t>=2`,
`x_v=(c_v-1)/(2t-2)` is a fractional cover, giving the weighted lower bound for both log and
ceiling costs. For the upper bound, use the fixed nonzero `F_2`-functional `ell` on `F_{2^t}^2`:
`V_0` sends the two cosets of `ker ell`; `V_{1/2}` uses a proper colouring of
`H[V_{1/2}]` into the `2^t+1` projective directions `x+c y` and `y`; `V_1` sends cosets of
distinct binary lines `span(z_v)` with `ell(z_v)=1` selected outside the at most
`|V_{1/2}|2^{t-1}` forbidden vectors in the affine hyperplane of size `2^{2t-1}`. All edge
kernel intersections are trivial; the class counts are `2`, `2^t`, `2^{2t-1}`, so ceiling and
log costs equal `W+(2t-2)tau_f^w`. At `t=1` the lower bound is `W`, attained exactly for
3-colourable graphs. QED

**Proposition 14.2 (constants-forbidden exact/negative extensions; `R22CF-04..09`). [Tier 2/3]**
(i) All 52 atlas graphs `n<=5` and 218 weighted `n<=4` cases verify the construction at threshold
and threshold+1; exhaustive t=1 enumeration gives K4 forbidden product `32` (5 bits) versus lower
`4` bits. (ii) Stars satisfy `C_{t,+}(K_{1,k})=2t+k-1` for all `t>=1,k>=1`. (iii) Replacing
constants by binary partitions gives `0<=C_{t,+}^w-C_t^w<=W`, with eventual difference
`W-2tau_f^w`. (iv) The naive odd prime-power same-formula law is refuted: for `p=3,t=1`,
K_{1,2} has exact product `20` versus predicted `18`; the rounded gap is `O(p^{-2t})`.
(v) Bit caps require `beta_v>=1` and `beta_u+beta_v>=2t`, with exact K2/K3 boundary examples.
(vi) Uniform mandatory-rank K_m LP optimum is `mt`, attained by all-half projective directions
iff `m<=2^t+1`; K4 t=1 obstruction and t=2 GF(4) attainment are exact. General arbitrary-`r_v`
LP, non-projective `m>2^t+1`, and non-prime-power ceiling formulas remain open. ∎

**Theorem 14.3 (common-source hypergraph MDS collapse; `R22HG-02/03/08`, `R22HGA-02..04`).
[Tier 3]** For every finite common-source full-recovery hypergraph `H` with nonnegative rational
weights, `lim_{t->infty} C_t^w(H)/t = lim_{t->infty} C_t^{w,ceil}(H)/t = tau_f^w(H)`; every
rational feasible local resource vector is asymptotically realizable.

**Proof.** Edge transcript injectivity gives `prod_{v in e} q_v >= 2^t`, hence
`sum_{v in e} c_v>=t` for log/ceiling costs and the lower bound `t tau_f^w`. For a rational
optimal cover `x=a/D`, scale by `k`, set `R=kD`, `r_v=ka_v`, `M=sum r_v`, `s=max(1,ceil(log_2 M))`,
`q=2^s>=M`, `t_0=Rs`. Distinct `GF(q)` evaluation points give a Vandermonde MDS generator; any
`R` shares recover the input. Distribute `r_v` shares to vertex `v`; edge share count is at least
`R`, class count `2^{s r_v}`, and weighted cost exactly `t_0 tau_f^w` (ceiling=log). Concatenate
blocks for exact multiples of `t_0`; for `t=a t_0+b` send all `b` leftover bits at every vertex,
giving `t tau_f^w<=C_t<=a t_0 tau_f^w+Wb`, hence the limit. QED

**Proposition 14.4 (finite-blocklength boundary; `R22HG-04..07`). [Tier 2]** Exact vertex
enumeration certifies five hypergraph LP values (`3/2,1,4/3,5/2,1`) and MDS rank checks at
scales 1,2; exhaustive 2/4-state partition checks give triangle exact costs 2 bits at `t=1`
(lower `1.5`) and 3 bits at `t=2`; fixed bounded alphabets satisfy `B^|e|<2^t` impossibilities.
General nonmultiple exact finite-blocklength optima/multilevel diversity remain open. ∎

**Theorem 14.5 (persistent C5 and observation-locality obstructions; `R22IC-02..07`,
`R22CMP-02`, Lean `distributed_vs_common_persistent_gap`). [Tier 3]** (i) For undirected C5
index coding, MAIS/cardinality gives 2 and fails; seven Shannon submodularity inequalities plus
five decoding equalities sum to `2H(Y)-5t>=0`, scalar binary t=1 cost is 3, a rank-5 t=2 vector
code attains `5/2`, and block concatenation yields `C_t<=5t/2+1/2` for odd `t`, so
`C_infty(C5)=5/2` with persistent gap `t/2`. (ii) Separate-source t-bit encoders recovering
`(X+Y) mod 2^t` must each be injective (cost `>=2t`) while a common-source encoder needs exactly
`t`; gap `t` persists for all `t>=1` and exact t=1,2 enumeration gives products 4 vs2 and 16 vs4.
∎

**Proposition 14.6 (campaigns, hierarchies, locality; `R22CMP-03..05`, `R22HIE-02..05`,
`R22CAL-02..05`). [Tier 2/3]** Directed 3-cycle index rate is 2 versus undirected triangle rate
1. The 4-variable Shannon polymatroid `h(single)=2, h(01)=4, other pairs=3, triples/all=4` has
Zhang–Yeung functional `-1` (non-entropic). Vámos V8 has Ingleton defect `-1` (non-representable
over every field). On paths AC=tree-DP=global for all 256 relation pairs; K3/C5 not-equal are
arc-consistent but not globally 2-colourable; K3 has feasible L2 but empty L3. Min-plus/Pareto/
Kronecker algebra, regularized min-cycle-mean equivalence, named-order contextual cancellation,
growing-family noncommuting limits and unbounded clique thresholds are exact. A four-site layout
conflict has shared cost 8 versus separate 6 (gap 2), resolved by per-copy rearrangement but not
by a shared layout; swap cut bit-distance is `2L` per copy for all `t`; 1D radius-1 all-input
dependence needs depth at least `ceil((n-1)/2)` with sweep upper `n-1` and exact cost-vector
tradeoffs; Rule-150 finite ring powers are exact for n=4,5,7. General optimal depth, catalytic
and multidimensional locality classification remain open. ∎

**Proposition 14.7 (formal correspondence, solvers and audits; `R22SOLV-01..08`,
`R22ADV-01..07`, NO-18..NO-23). [Tier 2]** Independent primal/dual exact solvers agree on 25
graph/hypergraph LP cases with verifiable primal/dual witnesses and negative certificates;
metamorphic and multi-source/index/entropy/Vámos checks pass; CAT-01..CAT-10 classify bounded
instances. The Mathlib-free `NecessaryOrganization` library now has 18 modules and 180 probed
public theorems: NO-19 all-`t,k` constants-forbidden star, NO-20 arbitrary hyperedge ceiling
lower + single-edge exact collapse, NO-21 all-`t` distributed-vs-common gap, NO-22 executable
local-table realization equivalence, NO-23 executable shared-interface tables/product cost;
no `sorry`/`admit`/custom axioms/circular or tautological hypotheses, checker 9/9 PASS, allowed
axiom footprint. **Explicit gap D-R22-04:** the general weighted Round-21 theorem `NO-18`
remains certificate-scope (supplied half-integral cover/dual packing/projective family); all-`t`
projective-family and half-integrality/dual existence and general hypergraph MDS upper bounds
are not yet formalized in Lean. Independent audits R22CFA/R22HGA/R22ICA/R22CMPA/R22HIEA/R22CALA
and adversarial R22ADV pass with discrepancy ledger D-R22-01 resolved, D-R22-02/03 preserved
refutations and D-R22-04..08 qualified/open caveats preserved. ∎

**Open frontier (Round-22).** General R21 half-integrality/dual/projective and hypergraph MDS
Lean formalization; exact below-threshold non-clique constants-forbidden costs; non-prime-power
ceiling/orthogonality; arbitrary mandatory-dimension/capacity LP; general distributed/index
classification; non-Shannon/copy-lemma separations beyond C5; catalytic/non-additive contexts;
optimal local CA depths/multidimensional locality; structural collapse-vs-persistent
classification and undecidability frontiers; preserved Rounds 1–21 open tensor/geometric/CA/
control fronts. No priority or completed-theory claim is made. ∎

## §15 Round 23 — distributed observations, heterogeneous demands, and a Shannon-surviving separation

**Setting. [Tier 2/3]** Round 23 starts from clean Round-22 post-audit commit
`512b0ec` and extends the partition model to finite distributed
observation/demand instances: `t` independent copies of `n` binary source
coordinates, observers sending arbitrary deterministic functions of declared
observed coordinate subsets, demands with target coordinates (or GF(2)-linear
masks such as per-copy XOR), receiver side-information sets, and decoder
observer sets; zero-error feasibility, weighted ceiling-bit cost
`sum_v w_v ceil(log2 q_v)`, `C_t`, subadditive block concatenation and
`C_infty` via eventual linear-rate infimum; and a five-level relaxation
hierarchy (cardinality/cut, Shannon polymatroid, non-Shannon/copy-lemma,
operational, asymptotic).

**Theorem 15.1 (characterization classes; R23FND/R23CHR, Lean
`Round23Model`). [Tier 2, proved]** (i) For coordinate-target demands, a
finite deterministic zero-error realization exists iff every target coordinate
not in side information is observed by at least one decoder observer; sufficiency
is raw forwarding and necessity is the indistinguishable coordinate pair.
Exhaustive `n=2` calibration checks all one/two-observer configurations. (ii) For
a single coordinate demand with side information disjoint from target and
pairwise-disjoint decoder observations on target, exact weighted ceiling cost is
`t * sum_v w_v |T ∩ O_v|` (Lean `single_demand_disjoint_lower/upper`). (iii) For
common-source full-recovery hypergraphs, the 3-cycle has fractional-cover value
`3/2`, integral-cut optimum `2`, explicit `t=2` cost 3 and `t=3` cost 5 codes
with asymptotic rate `3/2`; integral cuts fail while fractional-cover collapse
holds. (iv) Two disjoint observers recovering per-copy XOR need exactly `2t`
(each local map injective on `2^t` observations), while one common-source
observer needs `t`; normalized gap 1 vs 2 persists for all `t`. ∎

**Theorem 15.2 (explicit operational family surviving every Shannon inequality;
R23SEP/R23SEPA). [Tier 2/3, proved]** The 11-message multiple-unicast family of
Sun–Jafar (arXiv:1303.7000 Fig.1(c), Theorem 1; fetched PDF/source hashes in
round23_sources) has Shannon relaxation value `5/2`: the explicit 12-variable
vector `h(W_A)=10|A|`, `h(Y,W_A)=10|A|+25 T(A^c)` satisfies monotonicity, all
`8,386,560` unordered submodularity pairs, source independence, determinism and
11 decoder equalities (`T` = Sun–Jafar T-polymatroid).  Two Zhang–Yeung
applications plus Shannon/decoder inequalities produce, by exact
nonnegative linear combination, `11 H(Y)-28 H(W_i) >= 0` for every deterministic
nonlinear zero-error t-block code, giving `C_t/t >=28/11` and
`C_infty >=28/11`.  The explicit 3-bit clique-cover XOR code
`{6,7,8,9,10}`, `{1,2,9,10,11}`, `{3,4,5}` decodes all 11 messages over all 2048
states (8 classes, uniform fiber 256), so block repetition gives `C_infty<=3`.
Hence `28/11 >5/2` with exact gap `1/22`, surviving every combination of
Shannon inequalities; exact `C_infty` remains open in `[28/11,3]`. ∎

**Proposition 15.3 (calibrations, solvers and Lean; R23CAL/R23SRC/R23SOLV/
R23ADV/MM-00..MM-08). [Tier 2]** Round-23 recalibrates C5 (`C_infty=5/2` vs
MAIS 2, exact 7+5 Shannon certificate and t=2 rank-5 code), directed 3-cycle
rate 2 vs undirected K3 rate 1, XXOR 2t vs t, Zhang–Yeung polymatroid functional
`-1`, Vámos V8 Ingleton defect `-1`, and locality swap cut `2tL` with a
model-level adjacent-swap schedule plus exhaustive 24-permutation layout gap 2.
Independent exact primal active-set and dual packing LP solvers agree on 12
bounded hypergraph cases with verified strong-duality witnesses; a second
differential compares canonical partition vs labeled-map finite operational
solvers on 9 distributed-demand cases; 260 systematic coordinate feasibility
cases carry negative indistinguishable-state witnesses; CAT-01..CAT-10 has
mechanically checked tier columns (CAT-05 marks integral 2 as a failed model, not
a lower bound; CAT-07 marks exact `C_infty` open with explicit upper 3).  The
Mathlib-backed Lean project (`Round23Model`, `Round23`, `Round23Linear`) proves
unconditionally the finite observation/demand model and coverage/disjoint
characterizations, all-t distributed XOR 2t vs t, the linear 11-message
operational-to-conditional-rank profile reduction, Ingleton's subspace
inequality and the consequent linear lower bound `13t <= 5H` (`C_infty>=13/5 >
5/2`) with no unproved inequality hypotheses.  An adversarial audit
recomputes critical witnesses, manifests, source hashes, scope and discrepancy
ledger D-R23-01..07 with no blocking unremediated finding; root
`claims.tsv` integrates 34 Round-23 lane claims plus 9 Mathlib MM claims while
preserving all 5,612 Rounds 1–22 rows. ∎

**Open frontier (Round 23).** General observation-demand asymptotic
classification; exact `C_infty` of the 11-message family; arbitrary
alphabets/capacities and overlapping-observation weighted polymatroids; full
non-Shannon/copy-lemma hierarchy and nonlinear-vs-linear hierarchies beyond
the proved Ingleton linear subclass; exact nonmultiple hypergraph optima; and
all preserved Rounds 1–22 open tensor/geometric/CA/control fronts.  No priority
or completed-theory claim is made. ∎

---

# Round-24 revised edition: endogenous causal organization and its measurement

This revised edition preserves §§1–15 as the historical theory record and adds
the Round-24 framework, theorem statements, proofs, formal correspondence and
open frontiers. A separate revised file is used so historical round manifests
and snapshots remain byte-preserved.

## R24.1 Endogenous event semantics and admissibility

We replace any primitive clock by finite causal event orders. Events carry
local node labels and generate a strict partial order through declared local
successor and message dependencies; local pass counts are derived chain
positions. Cuts are downsets; union/intersection closure and maximal-frontier
antichain laws are exact. Boundary-source witnesses show interfaces need
boundary traces/edges, not only maximal events. Residual equivalence of finite
transducers is the finite interface quotient; refinement preserves causal
reachability among declared primitive events while raw event height can change.
A synchronous system is recovered only by a declared rank/layering or explicit
specialization. Cadence's audited local present (`run` has no time argument,
`now=st.n`, strict pass advance) is contracted in Lean
`CausalCommitment`/`CausalCadenceBridge`: iteration advances passCount by n,
message flows cannot causally reverse, asynchronous compatibility is a family
of flows, and path layering supplies a synchronous coordinate.

Admissible realization: for declared primitive repertoire U and emission map
`em : U -> List A`, a realization is a finite poset with labels in U and
external trace behavior equal to the concatenated-emission set over all linear
extensions. Refinement/valuation conventions are part of the specification.

## R24.2 `tau_U(F)` and representation-independent duration

Define `tau_U(F)=min{height(P): P admissible, B(P)=F}` (undefined if empty).
Proved: nonempty behavior has tau>=1 and tau=1 iff an admissible single-event
realization exists; primitive repertoire changes tau (atomic `ab` event gives 1
vs separate `a,b` chain length 2 for trace `[a,b]`); sequential composition of
distinguishable traces obeys `tau(F;G)<=tau(F)+tau(G)` (exact 1+2=3) while
independent parallel events have antichain height 1; repeated identical symbols
collapse to height 1 under height-only tau (`aa`) whereas distinguishable
`[a,d]` needs height 2; silent subdivision inflates fixed-chain height 1->2 but
parallel silent universe retains minimized tau=1; parity residual memory=2 with
height1 and fixed two-step chain memory=1 with height2 show memory and duration
are distinct invariants. General weighted partial-order tau, asynchronous
interface semantics, regularization limits and computability thresholds remain
open/conjectural. Meaningful intrinsic duration therefore requires an explicit
primitive repertoire/refinement map or resource valuation; no physical-spacetime
uniqueness is claimed.

## R24.3 Delayed compatibility and projective causal construction

Theorem (collision converse, all q>=2): `M_q(D) <= (q+1)q^D`. Proof uses
Cauchy–Schwarz collision lower bound `m q^{-(D+1)} <= C(h)`, at most one
colliding stream when first source tuples differ, the q-extension prefix bound
for equal first tuples, finite-horizon recurrence
`C(h)<=(1-q^{-2})+q^{-1}avg C(h+x)` and limiting `C(h)<=1+1/q`; Lean
`CausalDelay` formalizes the exact finite averages and limit without measure
theory or supremum attainment.

Theorem (prime power): the family `Y_a=A+a(z)B` (deg a<=D, q^(D+1) streams)
and `Z_b=zb(z)A+B` (deg b<D, q^D streams) has determinant `a'-a`, `z(b-b')`,
or unit `1-zab`, hence `z^k u(z)` with `0<=k<=D`, `u(0)!=0`; adjugate/unit
causal inverse recovers with delay k and fixed zero initialization. Total size
`(q+1)q^D`; family is `P^1(F_q[z]/(z^(D+1)))`. Lean `CausalProjective` proves
D=0 pair-recovery over any finite field and general cardinality; Python flagship
verifies all pairs on declared GF(p)/GF(4) grids including C*M=z^k I; algebraic
proof covers all D. At q=6,D=0 Tarry's theorem excludes affine plane order 6, so
max streams 3 < upper 7; composite-q/async exact laws open.

Memory: per-stream <=q^D states, common encoder <=q^(2D), decoder <=q^(4D+2)
via last-D source/last-(D+1) output windows; residual Myhill–Nerode lower q^D
for declared streams; memoryless q=2,D=1 max 3<6; at q=2,D=0 the three balanced
partitions are pairwise orthogonal, giving exactly 3-colourability; equality K3
uses all three up to relabeling.

## R24.4 Graph, higher-order, spatial and deadline extensions

Weighted collision gives `sum w <= (q+1)q^D alpha_w(H)` and necessary
`chi_f(H)<=(q+1)q^D` (Lean `CausalGraph`; definitions in `CausalGraphDefs`).
At D=0 feasibility is exact homomorphism into `Orth_q` of balanced orthogonal
partitions; q=2 is 3-colourability, checked on 1,099 graphs <=5 vertices.
KG(6,2) has exact chi_f=3 (six-star primal + uniform dual, alpha=5) but chi=4,
refuting fractional sufficiency. Higher-order converse:
`M_{q,k}(D)<=(k-1)q^(D+1)(1-q^-k)/(1-q^{1-k})`; at D=0 q-ary MDS. Binary
`M_{2,3}(0)=4`, non-sharp `M_{2,4}(0)=5` (A_2(6,3)=8<16 vs floor6), GF(4)
[5,3] gives `5<=M_{2,3}(1)<=9`; Smith invariant values control inverse delay
more sharply than det valuation (`M2` det3/factors(1,2)/delay2; `zI_3`
det3/factors(1,1,1)/delay1). Lean `CausalHigherOrder` proves k=2 reduction and
binary k=3,m=4 any-three recovery.

Spatial: layout conflict gap2; path burst `L+k-1` with L=2,k=2,T=2 separate
cone/capacity satisfaction but no joint schedule; dedicated relay D+D; line
metric axioms and Rule-150 invertibility iff 3∤n on n=2..12 + radius-1 cone.
Lean `CausalSpatial` certifies line metric and finite path order; no physical
spacetime emergence claim.

Deadlines: `C_causal(F,D)=min_{L<=D+1}C_L/L`, `C_infty=inf C_t/t`,
`Delta_D`, `T_epsilon`, state-cap `min(D+1,S+1)`. C5 exact `C_t=ceil(5t/2)`
gives `C_infty=5/2`, C_causal(0)=3, D>=1=5/2, Delta_0=1/2, T_epsilon 0/1.
Burst `C_t=rt+e` gives `C_causal=r+e/(D+1)`, exact T_epsilon; F_{1,1},
F_{1,10} share C_infty=1 with T_{1/10}=9/99; fixed S gap e/(S+1)>0 persists.
Lean `CausalRegularization` proves burst/state laws.

## R24.5 Non-Shannon frontier, binary 13/5 and source scope

AIRR v1 PDF hash `fd981bc8...` retrieved; working paper not peer reviewed.
Independently verified: Table-6 dual algebra cancels all g(S) and yields
`4172H(X)-10626u` -> `298H>=759u`; Appendix C Tables 11–16 copy-certificate
algebra exact against 2*LHS(4) (star 9 vars: 3 CI/32 marginal/107 submod;
C163 8 vars: 3/25/83), conditional on classical Copy Lemma. Binary 13/5
assignment independently verified (receiver position disjointness, explicit
5x13 D_i matrices, all 55 bits/13 positions); combined with Lean
`Round23Linear` Ingleton bound gives linear capacity exactly 5/13. Bounded
integer frontier t=1..12 records lower/upper matches and open gap blocks
t=3,6,7,9,11; no heuristic promotion. Frontier:
`28/11 <= 759/298 <= C_infty <= 13/5` with exact nonlinear capacity open.

Sources: 18 records, 7 fetched primary files with hashes/quotes/theorem labels
and 11 explicit metadata/search-bounded records; 10-row conservative novelty
matrix with contrary evidence and no priority claim. All historical rounds 1–23
are immutable at f92944e; Round-24 claims separate (89 rows: 77 lane + 12 MM).

## R24.6 Open frontier

Composite-q and asynchronous exact compatibility, general graph invariant
between chi_f and chromatic, higher-order D>0 exactness/MDS classification,
global memory minimality for all optimal codes, universal causal geometry,
general regularization/undecidability thresholds, from-scratch formalization of
Copy Lemma, and exact unrestricted nonlinear capacity remain open. ∎
