# H3 — Forced Geometry? Dimensionality, Locality, Connectivity, Causal Depth and Volume under Bounded Resources

**Program:** *Computation as Spacetime*, Wave 1, lane H3 (inverse spacetime problem).
**Governing documents read in full before work:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`.
**Evidence labels:** `[P]` primary source read (extracted full text or substantial body); `[A]` abstract/metadata only; `[R]` bibliographic record/secondary summary, primary fetch failed or unreadable; `[H]` proved here, self-contained.

## Orientation record (required by AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** What properties must a causal fabric possess for coherent, extended, generative computation to exist in it? In particular, does a computation, or a family of computations, force a particular dimensionality, locality, connectivity, causal depth, volume or topology when resources are bounded?
2. **Competing formulations and assumptions.** (i) *Behavior-only necessity:* quantify over all causal fabrics that realize an input–output behavior with no cost bounds — then arbitrary joint encodings, unbounded local memory, hidden synchronization and centralized simulation may trivialize most geometry. (ii) *Bounded-resource necessity:* fix explicit classes (bounded local state/fan-in, bounded depth, bounded density, bounded growth/doubling dimension) and ask which lower bounds survive. (iii) *Representation vs intrinsic structure:* an observable behavior, its causal realization, and a metric/geometric representation are three layers. "Dimension" may mean doubling/growth dimension of a metric, isometric embedding dimension, topological dimension, poset order dimension, or causal-set Minkowski dimension; these are different invariants, and forcing one says nothing automatic about another.
3. **What would count as an advance, a boundary result, or a failure.** Advance: an explicit realization class plus a resource metric in which a lower bound or exact tradeoff is proved. Boundary result: a counterexample where the same behavior has realizations with different dimension/topology/connectivity, or a theorem isolating the extra assumption that makes dimension forced. Failure: importing a spatial dimension or graph topology as primitive, or deriving "geometry" from graph connectivity alone.
4. **Avoiding substitute progress.** The aim is not a count of lemmas or formal targets. The organizing question is whether **any** genuine forcing survives once representation freedom is acknowledged, and exactly which resource restriction creates the force. The results below are mostly boundary/negative results plus one dimension–depth–volume tradeoff; this redirects the next objective toward imposing and justifying resource metrics rather than searching for dimension from behavior alone.
5. **Unresolved.** This note treats finite input–output tasks, not unboundedly generative computation. Whether sustained generativity imposes stronger persistence/interaction constraints, and how intrinsic dimension could be defined without a supplied metric, remain open (§7).

---

## 1. Realization classes and resource metrics

### 1.1 Causal fabric (operational skeleton)

A **causal fabric** is a tuple `F = (E, ≺, I, O, Σ, {r_e})` where:

- `E` is a set of events; `≺` is an irreflexive, transitive **causal order**. We write `x ⤳ y` when `x ≺ y`; the generating relation `→` (direct causal step) is a directed acyclic graph whose transitive closure is `≺`. This is the happened-before order of Lamport `[P]`: (1) events of one process are ordered, (2) message send precedes receipt, (3) transitive closure; concurrent events are pairwise incomparable, and "`a → b` means that it is possible for event `a` to causally affect event `b`" (Lamport 1978, pp. 558–559).
- `I = {i_1,...,i_k}` is a finite set of **input events** at which external interventions supply inputs; `O = {o_1,...,o_m}` a set of **output events** at which outcomes are read. No global clock or foliation is assumed; only `≺`.
- Each event `e` has a local state over alphabet `Σ` and a local rule `r_e` mapping the messages/states incoming along its immediate causal predecessors (and any local intervention) to outgoing messages/state. A finite causal fabric is a DAG presentation; infinite fabrics are treated only as limits/remarks.

**Observational behavior.** A fabric realizes a relation `R ⊆ X × Y` (input assignments to output assignments) if for every `x ∈ X` the possible output readouts at `O` under intervention `x` at `I` are exactly `{ y : (x,y) ∈ R }`, uniformly over admissible schedules/completions. Two fabrics are **behaviorally equivalent** if they realize the same relation under all interventions in a specified probe set. No claim is made that event identities, unused events, or full topology are observable.

> **Why this matters.** Behavior is a quotient of the fabric. Lamport's partial order is already a *causal* description, not yet a metric or a dimension. Any geometric language in this note is an added representation, not a primitive.

### 1.2 Task requirements beyond the relation

An input–output relation alone may not specify extension or distribution. We separate the following optional requirements, each of which can make a difference:

- **(T1) Distributed inputs.** `k` input events are designated and distinct; the output depends on each (or on specified subsets). Each such event is a distinct origin of a causal dependency.
- **(T2) Causal independence (non-interference).** Specified pairs `(e,e')` of events are required to be causally incomparable in the realization (or at least no signal about one may reach the other before a designated event). This is a requirement on the causal order, not merely on the computed function.
- **(T3) Depth budget `t`.** Every event in the backward causal cone of an output that is relevant to an input is at causal path length at most `t` from the output (equivalently, longest relevant chain ≤ `t` elementary steps).
- **(T4) Fault tolerance `f`.** The behavior must still be realized after deletion of any set of at most `f` events, provided designated I/O events are not deleted.
- **(T5) Geometric locality (only when a representation is supplied).** A metric `d` on `E` and a bound such that every direct causal step spans metric distance ≤ 1, with a density bound (≤ `M` events per unit ball) and/or a doubling/growth bound on `d`.
- **(T6) Faithful causality.** Distinct task-relevant events must map to distinct fabric events, and no extra causal paths are allowed between task-independence pairs. Without T6, arbitrary joint encoding and hidden serialization are permitted and many lower bounds vanish (see §3.4).

### 1.3 Resource metrics

We measure only operational or explicitly geometric quantities:

| Metric | Definition | Intrinsic/relational? |
|---|---|---|
| Local state `S` | max number of distinguishable states (bits) per event | local resource |
| Fan-in / degree `Δ` | max number of immediate causal predecessors (or cover-graph degree) | causal graph property |
| Causal depth `D` | max length of a chain in `≺` between relevant events | order invariant, no clock needed |
| Volume `V` | number of events (or events in a causal interval / backward cone) | order invariant |
| Width `W` | max size of an antichain of mutually concurrent events | order invariant |
| Description size `R` | bits to specify local rules | representation cost |
| Graph connectivity | degree, vertex/edge cuts, edge expansion, diameter, separators of cover graph | graph-theoretic, not geometric dimension |
| Growth/doubling dimension `d` | metric `d` supplied or derived: `dbl_dim = log₂ λ`, where every ball is covered by `λ` half-radius balls; or ball growth `|B(v,r)| ≤ C r^d` | geometric representation |

**Key separation.** *Graph connectivity* names facts about the adjacency/cover graph (degree, cuts, expansion, diameter, separators). *Geometry* names a metric/volume structure on events (ball growth, doubling dimension, embedding dimension, boundary scaling). Neither determines the other (§5). A further distinction is between an **isometric/embedding dimension** and a **metric-growth dimension**; we keep the doubling dimension `d = log₂ λ` explicit because it yields a robust bound.

### 1.4 Four explicit classes of realizations

- **Class U (unrestricted).** All causal fabrics; local state, fan-in, depth and description size unbounded.
- **Class B (bounded local resources).** `|Σ| ≤ 2^S`, primal fan-in/out ≤ `Δ`, finite fabrics; no geometric metric assumed.
- **Class G_d (bounded-growth geometric).** Class B plus a metric `d` with direct causal steps of length ≤ 1, density ≤ `M` per unit ball, and doubling constant `λ = 2^d` (equivalently ball growth controlled as in §4).
- **Class L (Lorentz-invariant continuum limit, for the physical lift).** Class of structures intrinsically induced on Poisson sprinklings of Minkowski spacetime; Bombelli–Henson–Sorkin show finite-valency graphs are not available here `[P]` (§5.4).

Results below are stated relative to these classes. This avoids quietly generalizing one cost model.

---

## 2. What is forced by causal order alone?

### Lemma 2.1 (Causal separation of dependencies) `[H]`

Let `y ∈ O` and `x ∈ E`. If there exist two admissible input assignments, differing only at an input event `e` in the causal past of `x` (or at `x` itself), that yield different observable outputs at `y`, then `x` and the differing input event must be causally ordered to `y`: there is a directed causal path from that input event to `y` (in particular, `x ⪯ y` for the relevant predecessor).

**Proof sketch.** If there were no directed path from the differing input event `e` to `y`, then `e` and `y` are causally incomparable (or `y ≺ e`). Local rules at an event depend only on its immediate causal predecessors and interventions at that event; by induction along a topological order of the DAG, changing the state at `e` cannot alter the state or output readout at any event not reachable from `e`. Thus `y` cannot distinguish the two assignments. ∎

Consequences:

- The **task dependency relation** (which inputs must influence which outputs) must be contained in the transitive closure of the fabric's causal order. Causal reachability is the minimal, unavoidable "connectivity" requirement: an input event and an output event that must communicate must lie in the same directed reachability cone.
- If a task requires `k` pairwise **causally independent** input events (T1+T2), then those events form an antichain. Any causal chain contains at most one of them, so the fabric has **width `W ≥ k`**. This is a genuine forced order invariant — but an antichain is not a spatial dimension, and a single output event with unbounded fan-in can collect all `k` in one step in Class U/B without any geometry.
- If a task requires a chain `x_1 ≺ x_2 ≺ ... ≺ x_L` of distinguishable task events (faithful causality, T6), then the fabric's causal order contains a chain of `L` events, whose saturated refinement has at least `L−1` elementary steps, so its causal depth is `≥ L−1`. Without T6 the chain may be compressed into one event with a large local rule (see Lemma 2.2).

### Lemma 2.2 (Unbounded-resource collapse / non-forcing) `[H]`

For every finite input–output relation `R ⊆ X × Y` with finite `X`:

1. `R` is realizable in **Class U** on a fabric with a **single event** (or a single output event receiving all inputs): put all input bits into the local state and let one event's rule implement `R`. The fabric has no nontrivial topology and no metric geometry; causal depth 0.
2. If arbitrary local state and fan-in are unrestricted, `R` is realizable on a **linear chain** (a total order of events): sequentially encode the accumulator and apply one transition per input/step. The chain has doubling dimension `Θ(1)` (unit path metric), no cycles, and trivial connectivity (`λ_v = 1` for a path, `λ_e = 1`).
3. If local state and fan-in are bounded but depth is unrestricted, every finite computable task is still realizable on a path of finite length (with a finite-state machine plus input tape encoded along the path), or on a tree/grid/expander at corresponding depth costs.

**Parity counterexample (same behavior, radically different geometry).** Let the task be `n`-bit parity on `n` distinct distributed input events, with one output event. Realizations include:

- one event with a parity rule (Class U; depth 0);
- a path of `n` events, one bit of state each, depth `n−1`, unit path geometry (`dbl_dim Θ(1)`), no parallel width;
- a balanced binary tree of `n` leaves, fan-in 2 and state 1 bit, depth `⌈log₂ n⌉`, max degree 3, doubling dimension `Θ(log n)` (unbounded with `n`) because balls grow exponentially with radius `r`: `|B(root,r)| ~ 2^r`, while covering by half-radius balls requires `~2^{r-1}` balls;
- an `n`-vertex 2-D grid with a spanning tree/BFS gather, depth `O(√n)`, doubling dimension `Θ(2)`;
- a bounded-degree expander with a BFS tree from the output node, depth `O(log n)` (expander diameter `O(log n)`), doubling dimension growing as `Ω(log n)` by the bound in §4.

All five realize the same input–output relation on distinct distributed inputs, yet have different causal depth, degree profile, topology, growth dimension and diameter. Therefore **no particular dimensionality, topology, or graph connectivity is forced by the input–output behavior alone**. What differs is only the resource profile in a specified cost model: depth, volume, degree, or geometric dimension. This is the central counterexample family for H3.

**Remark (why "extended" matters).** The single-event realization does not satisfy any requirement that inputs be extended/distributed (T1), that independent regions remain non-interfering (T2), or that operations be locally implemented. Adding such operational requirements is what makes the question nontrivial; it does not resurrect a unique dimension.

---

## 3. Forced invariants under bounded local resources (Class B)

Assume Class B: primal fan-in ≤ `Δ` (each event has at most `Δ` immediate causal predecessors), local state ≤ `S` bits, and (when stated) depth ≤ `t`. No metric is assumed yet.

### Lemma 3.1 (Causal cone volume / fan-in bound) `[H]`

Fix an output event `y`. Let `C_0(y) = {y}` and `C_{j+1}(y) = {y} ∪ ⋃_{p → y or p immediate predecessor of y} C_j(p)`, i.e., the events reachable backward from `y` in ≤ `j` immediate steps. If every event has fan-in ≤ `Δ`, then
`|C_t(y)| ≤ 1 + Δ + Δ² + ... + Δ^t ≤ (Δ+1)^t` for `Δ ≥ 2`.

**Proof.** By induction on `t`. For each of the at most `Δ` immediate predecessors, its `(t−1)`-cone has at most `(Δ+1)^{t−1}` events; the union plus `y` has size at most `1 + Δ·(Δ+1)^{t−1} ≤ (Δ+1)^t` (for `Δ ≥ 2`, since `Δ+1 ≤ (Δ+1)` and `1 ≤ (Δ+1)^{t−1}` for `t ≥ 1`). ∎

**Corollary 3.1a (depth lower bound).** If a task requires `n` distinct input events each to influence one output event (T1, faithful causality), then any realization with fan-in ≤ `Δ` and causal depth `t` satisfies `n ≤ (Δ+1)^t`, hence
`t ≥ log_{Δ+1} n = Ω(log n / log Δ)`.

In particular, an `n`-bit parity or OR task on distinct inputs needs depth `Ω(log n)` with bounded fan-in, regardless of whether the geometry is a line, grid, tree or expander. This lower bound uses **only** fan-in and distinct input events; it is completely dimension-free. If fan-in is unbounded (`Δ` arbitrary), depth 1 suffices, so the bound is not a property of the function alone.

**Corollary 3.1b (storage/cut accounting).** If, in addition, every event stores at most `S` bits and a task requires `n` distinguishable bits to be simultaneously retained across a causal cut (e.g., the output reveals all `n` input bits), then every maximal antichain cut separating the inputs from the output has at least `n/S` events. More generally, no `S`-bit-per-event fabric can carry `n` distinguishable bits across a cut narrower than `⌈n/S⌉`. This is again a volume/cut bound, not a dimension bound. (For a task like parity, only 1 bit is needed at the final cut even though `n` input events lie in the backward cone; hence we do not conflate cone volume with simultaneously live information.)

### Lemma 3.2 (Order dimension forced by strict independence) `[H]`

Let `dim_OM(P)` be the **Dushnik–Miller order dimension** of a finite poset `P`: the least number of linear orders whose intersection is `P` (introduced in Dushnik & Miller 1941 `[R]`; bibliographic details verified: *Amer. J. Math.* 63(3), 600–610, DOI 10.2307/2371374).

- **Monotonicity.** If `P` is an induced subposet of `Q`, then `dim_OM(P) ≤ dim_OM(Q)`: restrict each linear order in a realizer of `Q` to `P`; the intersection is still `P` because all incomparabilities of `P` are also incomparabilities in `Q`.
- **Standard example.** Let `S_n` have elements `a_1,...,a_n, b_1,...,b_n` with `a_i < b_j` iff `i ≠ j`; `a_i` and `b_j` are incomparable iff `i = j`. Then `dim_OM(S_n) = n`.
  - *Lower bound:* For each `i`, since `a_i` and `b_i` are incomparable, some linear extension must place `b_i < a_i`. One linear extension cannot reverse two distinct pairs `(a_i,b_i)` and `(a_j,b_j)`: if `b_i < a_i` and `b_j < a_j` both hold in the same linear order `L`, then using the required relations `a_i < b_j` and `a_j < b_i` gives the cycle `b_i <_L a_i <_L b_j <_L a_j <_L b_i`, impossible. Hence at least `n` linear extensions are required. `n` suffice by taking, for `i = 1,...,n`, an order with `b_i` first, then all `a`'s, then all `b`'s except `b_i`. So `dim_OM(S_n) = n`.
  - *Consequence:* If a task requires events `a_i,b_j` whose required causal order is exactly `S_n` and requires **strict non-interference** (T2: no causal path between `a_i` and `b_i` for each `i`, faithful embedding T6), then the realization's causal order restricted to these events is an induced `S_n`, so its order dimension is `≥ n`.

**Qualification.** Two important contrasts:

1. **Order dimension is not spatial dimension.** `S_n` is a finite combinatorial object; its realization need not carry any metric, ball-growth or embedding dimension. The theorem forces a number of linear extensions, not a spatial dimension.
2. **The bound is fragile under hidden interaction.** If comparabilities `a_i ≺ b_i` are allowed (for instance, through a central coordinator that collects every `a_i` and then releases every `b_i`), the induced poset becomes the complete height-2 poset with all `a_i < b_j`, whose order dimension is 2 (two linear orders: all `a`'s then all `b`'s, and all `b`'s then all `a`'s). The observable input–output behavior can be unchanged; only the non-interference requirement was dropped. Thus even order dimension is forced only by an explicit independence requirement, not by the computed function.

### Lemma 3.3 (Connectivity forced by fault tolerance, not by computation) `[H]`

Require T4: for every deletion set `D ⊂ E` with `|D| ≤ f` and `D` disjoint from the designated I/O events, the remaining fabric still realizes the relation. If some input event `e ∈ I` must influence an output `y ∈ O` in every realization, then in the causal cover graph there must remain a directed path from `e` to `y` after deleting any `f` events. Equivalently, every vertex separator between `e` and `y` has size at least `f+1` (for directed graphs, by Menger's theorem; for undirected connectivity, the analogous `λ(s,t) ≥ f+1`). Thus fault tolerance forces **graph connectivity** (minimum cut > `f`).

Conversely, absent T4, connectivity 1 (a tree/path) suffices for every finite task. And high connectivity does not force geometry: a bounded-degree expander has vertex connectivity proportional to its degree while its doubling dimension grows with `n` (§4), and a 2-D grid has only `Θ(√n)` separator and low connectivity in the relevant cut sense. Connectivity is therefore a tunable graph resource, not a dimension.

### Lemma 3.4 (Locality bounds depend on topology/degree, not dimension)

Linial's synchronous LOCAL model `[P]` (Linial 1992, SIAM J. Comput. 21(1):193–201): each node runs an unbounded-computation processor; messages have unbounded size; in `t` rounds a processor can know exactly its radius-`t` labeled neighborhood; `O(diameter(G))` rounds solve every graph problem (p. 194: "It is clear that the present model allows us to compute every function of G in time O(diameter(G))"). Exact lower bounds read from the paper:

- **Theorem 2.1 (p. 195):** a synchronous algorithm finding a maximal independent set in a labeled `n`-cycle requires time at least `½(log* n − 1)`; 3-coloring requires at least `½(log* n − 3)`.
- **Theorem 2.2 (p. 196):** 2-coloring a labeled `2n`-cycle requires at least `n−1` units of time.
- **Theorem 3.1 and abstract:** coloring the `d`-regular tree of radius `r` in time at most `2r/3` requires at least `f(√d)` colors (abstract wording); the paper also shows a `d`-regular tree cannot be colored in time `r` with fewer than roughly `½√d` colors (OCR of the theorem statement is partially degraded; the abstract is clean).
- **Theorem 4.2 (p. 200):** an `O(Δ²)`-coloring can be found in `O(log* n)` time on any `n`-node graph of maximum degree `Δ`.

**Interpretation for H3.** These are genuine lower bounds on causal depth (rounds) that depend on topology, degree, and labeling/symmetry — not on any spatial dimension. The same model's `O(diameter)` upper bound shows that depth measures graph diameter (a connectivity metric), not geometric dimension. A star graph has diameter 2 and unbounded degree; a bounded-degree expander has diameter `O(log n)`; a 2-D grid has diameter `Θ(√n)`; all can realize the same logical task with different depth budgets. Thus locality forces *no* dimension unless the degree/density is separately bounded and a geometric representation is imposed.

---

## 4. When does geometry become forced? The depth–volume–dimension bound (Class G_d)

Geometry enters only when a metric representation is supplied or claimed (T5). We prove the elementary tradeoff using doubling dimension and bounded density. Recall `[P]` Gupta–Krauthgamer–Lee 2003, FOCS, pp. 1–3: the **doubling constant** `λ` of a metric `(X,d)` is the smallest number such that every ball can be covered by `λ` balls of half its radius; `dim(X) = log₂ λ`. The paper's **Proposition 1.1** states: if all pairwise distances in `Y ⊆ X` are at least `r`, then for every `x` and `t ≥ r`,
`|B(x,t) ∩ Y| ≤ λ^{⌈log₂(t/r)⌉}`.
(Our Direct bound below does not need the separated-net formulation; we state the density assumption explicitly to avoid hiding an assumption.)

### Theorem 4.1 (Depth–volume–growth-dimension bound) `[H]`

Let `F` be a causal fabric in Class G_d with:

- each direct causal step `u → v` satisfying metric length `d(u,v) ≤ 1`;
- bounded density: every metric ball of radius 1 contains at most `M` events;
- doubling constant `λ ≥ 2`, `d := log₂ λ` (so every ball of radius `r` is coverable by `λ` balls of radius `r/2`).

Let `y` be an output event at causal depth at most `t` from a set of `n` distinct input events `e_1,...,e_n` that all lie in the backward causal cone of `y` and must each have a causal path to `y` (T1, T6). Then:

`n ≤ |B(y,t)| ≤ M · λ^{⌈log₂ t⌉} ≤ M (2t)^d` for `t ≥ 1`.

Hence
`t ≥ ½ (n/M)^{1/d}`.

**Proof.** Along any causal path of length `ℓ ≤ t` from `e_i` to `y`, the triangle inequality and step-length bound give `d(e_i, y) ≤ ℓ ≤ t`, so every such `e_i` lies in `B(y,t)`. (Every event in the backward cone lies in `B(y,t)` as well.) Cover `B(y,t)` by `λ^{⌈log₂ t⌉}` balls of radius `≤ 1`: starting with one ball of radius `t`, each doubling step halves radius at the cost of a factor `λ`, and after `k = ⌈log₂ t⌉` steps radii are `t/2^k ≤ 1`. Each unit ball contains at most `M` events by bounded density. Since `λ^{⌈log₂ t⌉} ≤ λ · λ^{log₂ t} = λ t^{log₂ λ} = (2t)^d`, the bound follows. ∎

### Corollary 4.1 (No fixed finite geometric dimension for log-depth gathering) `[H]`

Let a task family indexed by `n` require `n` distinct distributed inputs to influence one output within causal depth `t(n)`. If `t(n) = o(n^{1/d})` along a sequence of unbounded `n` for fixed `d` and fixed density `M`, then the family has **no** realization in Class G_d for all sufficiently large `n`. In particular, if `t(n) = O(log n)`, then necessarily
`d ≥ log₂(n/M) / log₂(2t(n)) = Ω(log n / log log n)`
(or `M` must grow polynomially with `n`). Thus logarithmic-depth gathering forces the doubling/growth dimension to diverge with `n` (or density to blow up), not a particular constant dimension.

**Attainability and contrast with known results.**

- The bound is qualitatively tight in the model: a `d`-dimensional integer grid has doubling dimension `Θ(d)`, bounded density, and gather from all `Θ(L^d)` nodes in an `L^d` box takes `Θ(L)` depth, matching `t ~ n^{1/d}`. (For the `m`-dimensional cube, Linial–London–Rabinovich's Corollary 5.12 `[P]` notes `dim_c(G)=m` for the grid `[1,...,n]^m` when `c ≤ n^{1/m}`.)
- Linial–London–Rabinovich `[P]`, **Lemma 5.6** (p. 14): any graph isometrically embeddable in a `d`-dimensional normed space has `diam(G) ≥ ½(n^{1/d} − 1)`. This is the same volume-vs-diameter phenomenon in embedding language. Their **Proposition 5.5** (p. 14) also gives vertex degrees `≤ 3^d − 1` in a `d`-dimensional (isometrically embedded) graph. **Theorem 6.1** (p. 16): if `G` has distortion-`c` dimension `d` with `cd = o(n^{1/d})`, then `G` has a balanced separator of size `O(c d n^{1−1/d})` splitting off components of size at most `(1 − 1/(d+1) + o(1))n`.
- **Expander side.** By LLR **Proposition 4.2** and **Theorem 3.2(6)** `[P]` (pp. 6, 12): every embedding of an `n`-vertex constant-degree expander into any `ℓ_p` space, `2 ≤ p ≤ ∞`, of any dimension, has distortion `Ω(log n)`; and such a metric cannot be embedded with constant distortion in any normed space of dimension `o(log² n)`. In particular, a constant-degree expander has `Θ(log n)` diameter (matching the Moore lower bound `Ω(log n)` for bounded degree and the standard `O(log n)` upper bound; constant-degree expanders exist by Lubotzky–Phillips–Sarnak 1988, cited as [LPS] in Linial 1992 `[P]`), and its doubling dimension must grow with `n`: if it were bounded by `d` with density `M=1` and step lengths 1, then Corollary 4.1 with `t = O(log n)` would imply `n ≤ M(2C log n)^d`, impossible for fixed `d` as `n → ∞`. So an expander is **bounded degree, highly connected, small diameter, and has unbounded doubling dimension**.
- **Consequence.** A balanced binary tree (bounded degree 3, planar, acyclic) also has unbounded doubling dimension; a 2-D grid has bounded doubling dimension but exponent `1/d = 1/2`; a path has doubling dimension bounded by a constant and exponent `1`. All realize the same `n`-input gather relation, but with different `(geometry, depth)` pairs. Thus **the tradeoff is between depth and geometric growth dimension; neither dimension nor depth is forced alone**.

### 4.2 Separators, volume and cost metrics: geometry relative to a cost

There is no absolute answer to "is low-dimensional geometry forced?" unless one fixes what resource is being optimized:

- If **causal depth** is the resource, expanders and trees beat grids and paths for global gathering; low doubling dimension is a liability (`t ≥ ½(n/M)^{1/d}`), so depth pressure pushes toward **unbounded dimension** (or unbounded density/degree).
- If **geometric volume/boundary** is the resource (e.g., a layout cost with wires in a bounded-dimensional medium), low-dimensional graphs have small balanced separators `O(d n^{1−1/d})` (LLR Theorem 6.1 `[P]`), while constant-degree expanders have no sublinear balanced separator (edge expansion `Ω(1)` across every balanced cut; every balanced cut has `Ω(n)` crossing edges). A task requiring recursively small boundary at all scales (nested dissection, planar layout) is therefore incompatible with expansion, but this compatibility depends on the chosen cost model, not on the function computed.
- This is exactly the pattern of **VLSI area–time lower bounds** `[R]`: in Thompson's planar-grid VLSI model for the `N`-point DFT, `A T² ≥ c N² log² N` (Caltech VLSI Conference 1979; thesis CMU-CS-80-140, 1980, `[R]`, primary PDF fetch failed; theorem quoted from the bibliographic record/summary). The constraint comes from the *embedding class* (bounded-dimensional layout with area `A`, wire density) and the *communication demand*, not from the abstract computation forcing a dimension. The same DFT relation can be realized on a high-dimensional or non-geometric network with a different `(depth, volume)` profile.
- Lipton–Tarjan 1979 `[R]` (SIAM J. Appl. Math. 36(2):177–189, DOI 10.1137/0136016): every `n`-vertex planar graph has a vertex separator of size at most `2√(2n)` leaving components of size at most `2n/3`. This is the `d=2` special case of separator scaling and confirms that "planarity" is a geometric-embedding assumption, not a consequence of computation. (Primary PDF was not text-extractable in our fetch; statement taken from the verified paper record/summary.)

**Summary of §4.** If one supplies a metric representation with local steps, bounded density and doubling dimension `d`, then `d` is **forced upward** by a task family that demands too much computation in too small a causal depth: fixed finite `d` fails for log-depth `n`-gather. But exact topology, exact dimension, and connectivity are not forced; and without the geometric representation, only the dimension-free cone bound `t ≥ log_{Δ+1} n` survives.

---

## 5. Graph connectivity versus geometry; topology and physical lifts

### 5.1 Distinct notions, explicit non-implications

- **Bounded degree does not imply bounded dimension.** Complete binary trees (`Δ = 3`, planar) have ball growth `~2^r` and doubling dimension `Θ(log n)`; constant-degree expanders likewise have `Θ(log n)` doubling dimension and diameter `Θ(log n)` in the graph metric.
- **Small diameter does not imply dimension.** A bounded-degree expander has diameter `O(log n)` yet no constant-distortion embedding into any fixed-dimensional normed space (`Ω(log n)` distortion in any dimension; LLR Prop. 4.2 `[P]`), and requires `Ω(log² n)` dimension for constant distortion.
- **Bounded dimension does not imply small diameter.** The `d`-dimensional grid has doubling dimension `Θ(d)` and diameter `Θ(n^{1/d})`; a path (`d ≈ 1`) has diameter `n−1`.
- **Graph connectivity does not imply geometric connectivity or vice versa.** A star has diameter 2 and unbounded degree; a path has connectivity 1; a cycle has a global loop that a tree with one extra state variable can simulate; an expander has no small separators while a grid does.
- **Topology of the cover graph is not an observable.** `Betti numbers`, genus, planarity, presence of cycles/loops, and number of connected components of unused regions can all be changed by adding causally irrelevant gadgets or subdividing edges without changing any input–output behavior (Lemma 2.2). Even if all events are observed, event subdivision/aggregation (Program E) changes the cover graph while preserving the induced partial order up to refinement. Thus behavioral equivalence alone does not identify topology.

### 5.2 Finite-depth observation and anonymous symmetry

Two independent formal results make the non-identifiability precise:

- **Anonymous networks `[P]` (Yamashita & Kameda, *Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases*, IEEE TPDS to appear Feb. 1996, preprint read pp. 1–11).** Processors have unlimited memory, run the same deterministic algorithm, have no IDs and no local clocks; their possible information is their rooted **view** (universal cover with port labels). Lemma 3 (Norris): two vertices have the same infinite view iff their views truncated to depth `n−1` are isomorphic. The paper introduces **symmetricity** `σ(G)` and characterizes the solvable cases of leader election, edge election, spanning-tree construction, and topology recognition. Already in the introduction: in an anonymous 4-node ring, deterministic leader election is unsolvable (attributed to Angluin 1980 and Johnson–Schneider 1985); under `noinfo`/`upbound`, only trees admit all four problems; under `size`, there is a network for which topology recognition is unsolvable. So **topology is not derivable from local behavior even in principle in some anonymous settings**, and different fabrics can support the same local protocol with different global topologies.
- **Universal covers `[A]` (Krebs & Verbitsky, arXiv:1407.3175v2, 25 pp.).** Let `T(n)` be the least `T` such that for any graphs `G,H` on at most `n` vertices, isomorphism of rooted universal covers truncated at depth `T` implies isomorphism of the rooted universal covers. They prove `T(n) = (2 − o(1))n`, answering Norris's question negatively (Norris asked whether `T(n) ≤ n`). Thus even the universal-cover view requires causal depth nearly `2n` to distinguish graphs that can look identical at every smaller radius. Any finite-budget computation sees only a bounded-depth quotient; many non-isomorphic fabrics induce the same depth-`T` behavior for large `T`.

This gives an operational meaning to "same behavior, different topology": in the anonymous network model, any protocol of depth `t` is a function of the depth-`t` view; if two fabrics have matching views up to depth `t` at all relevant nodes, they are operationally identical for that protocol. Hence topology is not forced unless the class restricts topology (e.g., requires all events observable and homogeneous rules) or the task includes topology-recognition probes.

### 5.3 Causal depth and foliation independence

- Causal depth in our sense is intrinsic to the partial order (max chain length / cone radius); it does not require a global clock or foliation. In a synchronous layered CA the depth from inputs on a radius-`t` sphere to a central event is `t`; this is a specialization, not a general requirement.
- A computation can be represented with different foliations or sequentializations (choose different linear extensions of `≺`): the partial order is the invariant, the depth distribution is not unique across foliations but the longest-chain length is order-invariant. Different realizations may trade parallel width for depth (path vs binary tree realizations of parity, Lemma 2.2), so **causal depth is a resource choice, not a behavior invariant**, unless T3/T6 fix a cost model.

### 5.4 Physical lift: Lorentzian geometry and the obstruction to finite-valency graphs `[P]`

A physical lift must not infer curvature or dimension from graph connectivity (`DIRECTION.md`). The Bombelli–Henson–Sorkin theorem gives a concrete boundary:

- **Theorem 1 (p. 4 of PDF; arXiv:gr-qc/0605006, PDF dated May 30, 2009):** for dimensions `n > 1`, there is no measurable equivariant map `D: Ω → H` from Poisson sprinklings `Ω` of `n`-dimensional Minkowski space to the unit future timelike hyperboloid `H` under the Lorentz group `L_0`.
- **Corollary (p. 5):** no **finite-valency graph** can be associated to a sprinkling of Minkowski space consistently with Lorentz invariance; selecting finitely many neighbors per point would require selecting directional information, which the theorem forbids. The proof uses non-compactness of the Lorentz orbit plus invariance of the Poisson measure (no invariant probability measure on `H`).

**Implication for H3.** If one asks for an *intrinsic* Lorentz-invariant discrete fabric approximating Minkowski spacetime, a bounded-degree graph skeleton is not available for free; the causal set partial order is a finite-valency-free structure. This does not say graph connectivity is physical curvature; it says the opposite: a graph-connectivity resource metric is representation-dependent and can conflict with geometric symmetry. In the causal-set review `[A]` (Surya 2019, Living Rev. Relativ. 22:1, arXiv:1903.11544), dimension estimators such as Myrheim–Meyer (Section 3.2 pointer from the record; not read in full) infer an approximate continuum dimension from order-relation counts under sprinkling assumptions; such dimension estimates are estimator-dependent and require continuum/statistical hypotheses, not merely a finite causal order. Any claim that a task forces "Lorentzian dimension" therefore requires explicit extra assumptions beyond computation.

- **Locality in physical systems.** Lieb–Robinson `[P]` (Comm. Math. Phys. 28(3):251–257, 1972, DOI 10.1007/BF01645779): for a finite-range interaction on the `ν`-dimensional cubic lattice `Z^ν`, there exist finite group velocity `V_Φ` and `μ(v)>0` such that `lim_{t→∞} e^{μ(vt)} ‖[τ_t τ_x(A), B]‖ = 0` whenever `|x| > vt` and `v > V_Φ` (Theorem, p. 253; information propagates only with finite group velocity). In that supplied-lattice setting, the causal cone of radius `t` contains `O(t^ν)` sites, giving the quantum analogue of Theorem 4.1. But `ν` is an assumption of that model (a `ν`-dimensional lattice), not a consequence of computation; the causal-set case shows that strictly Lorentz-invariant discreteness does not come with a fixed-valency graph.

---

## 6. Synthesis table: what is forced, under which assumptions

| Assumption on realization class | Task requirement | What is forced | What is NOT forced | Witness / counterexample | Evidence |
|---|---|---|---|---|---|
| Class U (unlimited resources) | Any finite `R` | Causal reachability of dependencies (Lemma 2.1) | Dimension, topology, connectivity, depth, volume | Single-event realization; chain; Lemma 2.2 | `[H]` |
| Class U, distinct distributed inputs T1, no geometry | `n`-input gather/parity | At least `n` distinct events in backward cone; width ≥ `n` if T2 strict | Any metric dimension; unique topology | Parity on path/tree/grid/expander | `[H]`; Linial `[P]` |
| Class B (`Δ`, `S` bounded; no metric) | `n` distinct inputs to one output; depth `t` | `t ≥ log_{Δ+1} n`; cone volume `≥ n`; storage cut `≥ n/S` if output reveals all bits | Dimension, diameter, separator structure, topology | Path beats grid beats tree in depth; all bounded `Δ` | `[H]`; Lamport `[P]` |
| Class B + T2 strict independence pattern `S_n` | Required order `S_n`, no hidden comparabilities | Poset order dimension `≥ n` (Lemma 3.2) | Spatial/metric dimension | `S_n` is purely combinatorial; central coordinator drops `dim_OM` to 2 | `[H]`; Dushnik–Miller `[R]` |
| Class B + T4 fault tolerance `f` | Behavior survives `f` deletions | Vertex/edge connectivity `> f` of cover graph (Lemma 3.3) | Dimension; geometry; topology | Expander (high connectivity, unbounded `dbl_dim`) vs grid | `[H]` |
| Class B, bounded-depth local observation | Identify topology from behavior (all nodes) | Nothing beyond depth-`t` view; topology recognition may be impossible | Non-isomorphic topologies share truncated views; anonymous rings | Yamashita–Kameda `[P]`; Krebs–Verbitsky `[A]`; Angluin `[R]` | 
| Class G_d (`Δ`/density `M`, doubling `d`, step ≤1) | `n` inputs to one output in depth `t` | `t ≥ ½(n/M)^{1/d}`; log-depth gather needs `d = Ω(log n/log log n)` | Exact `d`, topology, curvature; dimension forced only relative to geometry + density + depth | Grid `t~n^{1/d}`; expander/tree requires `d` diverge | `[H]`; Gupta et al. `[P]`; LLR `[P]` |
| Class G_d + separator/layout cost | Nested-dissection/bounded-boundary task | Low-dimensional geometry has `O(c d n^{1−1/d})` separators; expanders need `Ω(n)` crossing edges across balanced cuts | Depth optimum; function-alone dimension | Planar separator `2√(2n)`; VLSI `AT²` tradeoff | LLR `[P]`; Lipton–Tarjan `[R]`; Thompson `[R]` |
| Class L (Lorentz-invariant continuum sprinkling) | Intrinsic finite-valency discrete graph | No Lorentz-equivariant direction/finite neighbor selection ⇒ no finite-valency graph | Any bounded-degree graph skeleton; "graph connectivity = geometry" | BHS theorem & corollary | BHS `[P]`; Surya `[A]` |
| Supplied `ν`-dim quantum lattice | Finite-range local dynamics | Finite propagation velocity; cone volume `O(t^ν)` | That `ν` is forced by computation | Lieb–Robinson bound | Lieb–Robinson `[P]` |

---

## 7. Reassessment against `DIRECTION.md`, limits, and unresolved questions

### 7.1 What changes conceptually

- The strongest defensible answer to H3 is **not** "computation requires dimension `d`." It is a **conditional tradeoff theorem**: once one fixes a geometric realization class with bounded density and growth dimension `d`, a task family with too many distributed independent inputs within too short a causal depth cannot be realized; hence geometric dimension is forced upward by depth pressure. The exact dimension, topology, connectivity and shape are not forced.
- The **connection between graph connectivity and geometry** is asymmetric and has explicit counterexamples: bounded degree and high connectivity do not bound doubling dimension (trees/expanders); low doubling dimension does not bound diameter (grids/paths); expansion and separator scaling are dual costs that pull in opposite directions under depth vs boundary/volume metrics.
- **Order dimension is the one genuinely forced "dimension-like" invariant** we found, but only under strict non-interference (T2), and it is a dimension of partial orders (number of linear extensions), not of space.
- **A single event with unbounded local state** realizes every finite relation, so any claim of forced geometry must explicitly exclude the collapse via bounded state/fan-in/description size. This is a sharp statement of why `DIRECTION.md`'s separation of behavior, causal realization, and geometric representation is essential.

### 7.2 What would count as failure / need redirection

- If the program's target is **sustained, generative organization**, the finite-task results here are only a boundary analysis. They do not show that generativity is possible in low or high dimension; they show that a *single* computation discriminates dimensions only through resource-model choices. A next objective should formulate generative persistence with explicit resource budgets and test whether accumulation/repair imposes volume or separation constraints beyond cone-volume bounds (e.g., independent subcomputations that must persist across causal intervals without interference; repair under deletion; nested boundaries).
- A claim that "geometry emerges from computation" would be unsupported if it rests on the depth–volume bound alone: the bound presumes a metric representation and density bound. Conversely, a claim that "no geometry is ever forced" would be equally unsupported: the depth–volume tradeoff is real in Class G_d, and fault-tolerance forces connectivity. Both over-claims should be rejected.

### 7.3 Explicit residual uncertainties and literature caveats

1. **`DIRECTION.md` vs checklist.** No conflict encountered between the governing direction and this task; the task asks an inverse-spacetime question explicitly listed as H in the program charter.
2. **Primary-source access limitations.** Full text read: Lamport 1978, Linial 1992, Linial–London–Rabinovich 1995, Yamashita–Kameda preprint Part I (pp. 1–11), Gupta–Krauthgamer–Lee 2003 (pp. 1–5), Lieb–Robinson 1972, Bombelli–Henson–Sorkin PDF. Abstract/metadata only: Krebs–Verbitsky 2014, Surya 2019. Bibliographic record/search-summary only (primary PDF unavailable or unextractable): Dushnik–Miller 1941, Lipton–Tarjan 1979, Thompson 1979/1980, Angluin 1980. The standard-example order-dimension theorem is proved self-containedly in Lemma 3.2, so it does not depend on unread text; Lipton–Tarjan's separator bound and Thompson's area-time bound are used only as cited contextual examples. No novelty claim is made; priority beyond the cited literature was not exhaustively checked.
3. **Definitional ambiguity of "dimension".** We used doubling/growth dimension for the tradeoff and Dushnik–Miller order dimension for independence. Isometric embedding dimension (`dim_c` in LLR), topological dimension, and causal-set Minkowski dimension are distinct; a task may force one and not another. Any cross-use should be stated explicitly.
4. **Unspecified parameters.** The Class G_d bound depends on `M`, `Δ`, `d`, and the metric step-length normalization. If step lengths are allowed to be non-uniform, or if messages carry unbounded information along a short edge, cone volume bounds are unaffected (events still must lie in the cone), but information-capacity statements require an explicit bit-per-event bound. If density `M` is unbounded, all `n` inputs can be colocated, and dimension is not forced (depth 1).
5. **Quantum/generative extensions.** The quantum lift (tensor/factorization structure, purification) is untouched here; Lieb–Robinson is cited only as the local finite-range specialization. Whether tensor rank/dependence geometry or generative closure imposes stronger structural constraints than cone volume is open and would redirect the next objective.

---

## References (exact records; evidence labels as above)

1. `[P]` L. Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," *Communications of the ACM* **21**(7), 558–565 (July 1978). PDF: https://lamport.azurewebsites.net/pubs/time-clocks.pdf. Relevant: pp. 558–560 (partial order definition, concurrency, causal influence).
2. `[P]` N. Linial, "Locality in Distributed Graph Algorithms," *SIAM Journal on Computing* **21**(1), 193–201 (1992). DOI 10.1137/0221015. PDF: https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf. Relevant: model pp. 193–194; Theorem 2.1 p. 195; Theorem 2.2 p. 196; Theorem 3.1 & abstract; Theorem 4.2 p. 200; [LPS] in bibliography p. 201.
3. `[P]` N. Linial, E. London, Y. Rabinovich, "The Geometry of Graphs and Some of Its Algorithmic Applications," *Combinatorica* **15**(2), 215–245 (1995). DOI 10.1007/BF01200757. PDF: https://www.cs.kent.edu/~dragan/ST/papers/LinLonRab.pdf. Relevant: Definition 2.1 p. 4; Theorem 3.2(6) p. 6; Proposition 4.2 p. 12; Proposition 5.5 & Lemma 5.6 p. 14; Corollary 5.12 p. 15; Theorem 6.1 p. 16.
4. `[P]` M. Yamashita, T. Kameda, "Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases," preprint (to appear *IEEE Transactions on Parallel and Distributed Systems*, Feb. 1996). PDF: https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf. Relevant: Sections 1–3, pp. 1–11; model p. 5; view/symmetricity pp. 7–9; Lemma 3 p. 10; Prop. 1–2 p. 7.
5. `[A]` O. Verbitsky et al. (A. Krebs, O. Verbitsky), "Universal covers, color refinement, and two-variable counting logic," arXiv:1407.3175v2 (2015), 25 pp. HTML: https://arxiv.org/abs/1407.3175. Relevant: abstract theorem `T(n)=(2−o(1))n`.
6. `[P]` A. Gupta, R. Krauthgamer, J. R. Lee, "Bounded Geometries, Fractals, and Low-Distortion Embeddings," *Proc. 44th IEEE FOCS* (2003). PDF: https://cs.nyu.edu/~anupamg/papers/focs03b.pdf. Relevant: doubling constant/dimension p. 1; Proposition 1.1 p. 3; KR/local-density discussion p. 4.
7. `[P]` E. H. Lieb, D. W. Robinson, "The Finite Group Velocity of Quantum Spin Systems," *Communications in Mathematical Physics* **28**(3), 251–257 (1972). DOI 10.1007/BF01645779. PDF: https://www-thphys.physics.ox.ac.uk/talks/CMTjournalclub/sources/LR.pdf. Relevant: theorem p. 253; lattice model p. 252.
8. `[P]` L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," arXiv:gr-qc/0605006 (PDF dated May 30, 2009). PDF: https://www2.perimeterinstitute.ca/personal/rsorkin/some.papers/121.sprinkling.pdf. Relevant: Abstract p. 1; Theorem 1 p. 4 of PDF; finite-valency corollary p. 5.
9. `[A]` S. Surya, "The Causal Set Approach to Quantum Gravity," *Living Reviews in Relativity* **22**, 1 (2019); arXiv:1903.11544v2. DOI 10.1007/s41114-019-0023-1. Relevant: abstract; §3.2 "Dimension" (Myrheim–Meyer estimator pointer, not read in full).
10. `[R]` B. Dushnik, E. W. Miller, "Partially Ordered Sets," *American Journal of Mathematics* **63**(3), 600–610 (1941). DOI 10.2307/2371374. Dimension of posets and standard example `S_n`; PDF host inaccessible during this run; theorem proved inline in Lemma 3.2.
11. `[R]` R. J. Lipton, R. E. Tarjan, "A Separator Theorem for Planar Graphs," *SIAM Journal on Applied Mathematics* **36**(2), 177–189 (1979). DOI 10.1137/0136016. Separator bound `≤ 2√(2n)` with parts `≤ 2n/3`; primary scan not text-extractable in fetch.
12. `[R]` C. D. Thompson, "Area-Time Complexity for VLSI," *Caltech Conference on VLSI* (Jan. 1979); and "A Complexity Theory for VLSI," Ph.D. thesis, Carnegie-Mellon University, CMU-CS-80-140 (Aug. 1980). Headline DFT bound `AT² ≥ cN² log² N`; primary PDF fetch failed; used only as a contextual example of layout-model-dependent bounds.
13. `[R]` D. Angluin, "Local and Global Properties in Networks of Processors," *Proc. 12th ACM STOC* (1980), pp. 82–93. DOI 10.1145/800141.804655. Anonymous ring leader-election impossibility cited via Yamashita–Kameda `[P]`; original not read.
14. `[R]` A. Lubotzky, R. Phillips, P. Sarnak, "Ramanujan graphs," *Combinatorica* **8**, 261–278 (1988). Constant-degree expander existence, cited as reference [LPS] in Linial 1992 `[P]`; original not read.

---

*Note on scope: this report contains definitions, self-contained proofs of Lemmas 2.1–3.3 and Theorem 4.1, explicit counterexamples, and a literature-grounded limits section. No files other than this report were created or modified; no commit was made.*
