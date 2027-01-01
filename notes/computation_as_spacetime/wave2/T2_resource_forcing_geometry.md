# T2 — Resource-Bounded Geometry Forcing: Cost Models, Sharp Bounds, and Non-Forcing Counterexamples

**Program:** *Computation as Spacetime*, Wave 2, Theory T2 (resource-bounded geometry forcing).
**Governing documents read in full before work:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md`. Wave-1 reports H1, H2, H3 and H4 were consulted for prior results and are cited where used.
**Evidence labels:** `[P]` primary source read (full text or substantial body); `[A]` abstract/metadata only; `[R]` bibliographic record/secondary summary, primary fetch failed or unreadable; `[H]` proved here, self-contained.

## Orientation record (required by AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Given local computational relationships, which global spacetime structures are compatible with them, and which are mathematically inevitable? This lane asks specifically: under explicit bounds on local alphabet, fan-in/fan-out, memory, density, rule description and input encoding, when are causal depth, width, connectivity, dimension or topology forced, and when do counterexamples show non-forcing?
2. **Alternative explanations, competing formulations, assumptions.** (i) *Behavior-only necessity*: quantify over all realizations of an input–output behavior with no cost bounds; arbitrary joint encodings, unbounded local memory and centralized simulation are allowed. (ii) *Class-indexed necessity*: fix a named resource class (bounded local state/fan-in, source-separated vs serialized input, supplied metric with bounded density/doubling dimension) and ask what survives. (iii) *Representation vs intrinsic structure*: behavior, causal realization and a metric/dimension representation are distinct layers; "dimension" may mean doubling dimension, isometric embedding dimension, ball-growth exponent, graph diameter, poset order dimension, or causal-set Minkowski estimator, which are different invariants.
3. **What counts as an advance, a boundary result, or a failure.** Advance: explicit classes plus sharp lower bounds or exact tradeoffs with matching witnesses. Boundary result: a counterexample where the same behavior has realizations with different topology/dimension, or a theorem isolating the exact cost bound that creates force. Failure: importing a spatial lattice or metric as primitive, or inferring "physical geometry" from graph connectivity or a bounded-degree axiom.
4. **Avoiding substitute progress.** The measure is not theorem or citation count. It is whether the report locates exactly where a resource restriction creates a genuine necessary invariant and where representation/interface freedom destroys it. The one-shot results below are boundary analysis for generativity, not a solution to the sustained-generativity question.
5. **Unresolved.** Whether sustained generative organization (copying, repair, replacement, unbounded accumulation) forces a different resource tradeoff than one-shot computation; how conflicts/indefinite causal order change the classical DAG cut arguments; uniform-rule versus nonuniform presentations; observer-relative recoverability of any derived metric without supplied coordinates.

---

## 1. Explicit classes of local computational fabrics and cost models

### 1.1 Finite local fabric

A **finite local computational fabric** is
\[
F=(E,\prec,I,O,(\Sigma_e)_{e\in E},(\varphi_e)_{e\in E},\alpha,\beta),
\]
where:

- \(E\) is a finite set of events and \(\prec\) is a strict partial order (irreflexive, transitive) whose cover relation \(u\to v\) is the generating dependency DAG. Its transitive closure is \(\prec\). We write \(u\prec v\) for causal reachability and \(u\parallel v\) for incomparability. No global clock, foliation, metric, dimension or graph topology is primitive.
- Each event \(e\) has a finite local alphabet \(\Sigma_e\), with \(b_e:=\lceil\log_2|\Sigma_e|\rceil\) bits; \(B:=\max_e b_e\). The local rule \(\varphi_e:\prod_{p\to e}\Sigma_p\to\Sigma_e\) reads its immediate causal predecessors and (for designated input events) an external intervention. This is a deterministic causal presentation; nondeterminism/conflict is not needed for the lower bounds here.
- \(I\subseteq E\) is the input interface, \(O\subseteq E\) the output interface, \(\alpha:X\to\prod_{e\in I}\Sigma_e\) a fixed input encoding, and \(\beta:\prod_{e\in O}\Sigma_e\to Y\) a fixed output decoding. The **boundary behavior** is the realized relation \(R_F\subseteq X\times Y\).
- A **down-set** \(A\subseteq E\) satisfies \(v\in A\) and \(u\prec v\Rightarrow u\in A\). Its **out-boundary** is \(\partial A:=\{v\in A:\exists v\to w,\ w\notin A\}\), and its boundary capacity is \(\mathrm{cap}(\partial A):=\sum_{v\in\partial A}b_v\). The **causal depth** \(T\) is the longest directed path length; the **width** \(W\) is the maximum antichain size; \(N:=|E|\).

In-degree \(k:=\max_e |\{p:p\to e\}|\), out-degree \(d:=\max_e |\{w:e\to w\}|\), and \(\Delta:=\max(k,d)\) are local resource parameters. A rule description bound \(r\) is a bound on the description length of \((\varphi_e)\); it is a separate resource from \(B\) and \(k\). A **uniform presentation** has one finite rule family independent of the task size; a **nonuniform presentation** may choose rules per size.

### 1.2 Input interfaces (the representation of the task)

From T2's angle, the input interface is part of the realization class, not part of the input–output function.

- **Source-separated (SS).** Each input variable arrives at a distinct source event (no predecessors). The \(X\)- and \(Y\)-registers, when a two-party function is specified, arrive at disjoint sets \(S_X,S_Y\) of source events. Distinct sources form an antichain.
- **Packed-source (PS).** Input variables are packed \(b\) bits per source event; the number of source events is at least \(\lceil n/b\rceil\) for \(n\) independent bits.
- **Serialized-thread (ST).** External input values are supplied at events lying along a causal thread; input events may have predecessors, and the input word can arrive as a stream. This is a different interface and removes source-antichain and separated-cut constraints.
- **Interactive / observer-relative.** Inputs are supplied adaptively by an embedded observer at a sequence of interventions; recoverability of any geometry then depends on the observer's access and memory architecture.

The same boundary function can have radically different realizations under SS and ST; Proposition 3.3 below gives the exact witness for equality.

### 1.3 Observation semantics

At least three observation maps must be kept separate:

- \(O_{\mathrm{IO}}\): the boundary relation \(R_F\) under specified interventions (the weakest semantics used here).
- \(O_{\mathrm{full}}\): the labelled causal poset \((E,\prec,\text{local data})\) (strongest; not generally recoverable from behavior).
- \(O_{\mathrm{view}}\): a depth-\(t\) anonymous view of a processor/event (the operational data of a synchronous local protocol; see §5.2).

A geometric invariant is **recoverable** from an observation if it is constant on the observation fibres (H4 Prop. 1 kernel criterion). It may be **intrinsic** to a chosen fabric yet not recoverable from boundary behavior.

### 1.4 Declared resource classes

| Class | Local alphabet / fan-in / degree / rule | Input interface | Metric/geometry | Purpose |
|---|---|---|---|---|
| \(\mathcal C_{\mathrm U}\) (unrestricted) | all finite alphabets, degrees, rules, \(N\) | any | none supplied | collapse / non-forcing baseline |
| \(\mathcal C_{\mathrm B}(b,k,d,r)\) (bounded local, no geometry) | \(b_e\le b\), in-degree \(\le k\), out-degree \(\le d\), rule description \(\le r\) | declared per task: SS, PS or ST | no metric assumed | dimension-free order/graph lower bounds |
| \(\mathcal C_{\mathrm G}(\delta,M)\) (geometric) | as \(\mathcal C_{\mathrm B}\) | declared | supplied metric \(d_E\) with direct steps of length \(\le1\), unit-ball density \(\le M\), doubling constant \(\lambda=2^\delta\) (possibly plus \(b,k,d\) bounds) | depth–volume–dimension tradeoff |
| \(\mathcal C_{\mathrm L}\) (Lorentzian sprinkling boundary) | causal-set order from Poisson sprinkling; finite valency is not assumed | n/a | manifold Minkowski background as external continuum comparison only | physical-lift obstruction; not a computational forcing class |

**Cost vector.** A claim of forced geometry must name the tuple
\[
(\text{alphabet }b,\ \text{fan-in }k,\ \text{out-degree }d,\ \text{rule description }r,\ \text{density }M,\ \text{dimension notion},\ \text{input interface},\ \text{observation semantics}).
\]
Changing any component can change the truth of the claim. The theorems below make this dependence explicit.

---

## 2. No forcing under unbounded resources

### Proposition 2.1 (Centralized collapse) `[H]`

For every finite relation \(R\subseteq X\times Y\) with finite \(X,Y\):

1. If \(X\) is presented at one source event (or allowed in one event's alphabet), there is a two-event presentation \(s\to o\) with \(\Sigma_s=X\), \(\Sigma_o=Y\), and \(\varphi_o(x)=\) the unique \(y\) with \((x,y)\in R\) (for functional \(R\); for a relation, choose a rule outputting an allowed set or supply one output event per \(y\)). It has \(N=2\), \(T=1\), \(k=d=1\), \(W=1\), \(B=\max(\lceil\log_2|X|\rceil,\lceil\log_2|Y|\rceil)\).
2. If inputs are serialized along a thread, every finite sequence task is realized on a finite chain (total order) by carrying the whole state in one event at each step, at the cost of alphabet size \(B'=\sum_v b_v\) (linearization of any finite DAG presentation).
3. For a finite DAG with \(N_0\) events, topological ordering and one chain event carrying the tuple of all original states gives a total-order presentation with \(N\le N_0+1\), \(W=1\), and depth \(O(N_0)\), at the cost \(B'=\sum_v b_v\). Thus a single chain can realize every finite boundary relation when local memory is unbounded.

**Proof.** (1) is immediate from the definition of a local rule. (2)–(3): enumerate events in topological order \(v_1,\dots,v_{N_0}\). The chain event after step \(j\) stores the tuple of the first \(j\) original states; applying \(\varphi_{v_j}\) updates the \(j\)-th coordinate, ignoring already-computed predecessors, which are present in the tuple. Inputs at non-source events are inserted at their step. Boundary outputs are read from the tuple. ∎

**Consequence.** In \(\mathcal C_{\mathrm U}\), no nontrivial causal depth, width, branching, connectivity, dimension or topology is forced by boundary behavior. A one-event or chain realization is compatible with every finite behavior. This is the basic non-forcing theorem; any positive result must prohibit the collapse by bounding \(B\), \(k\), \(d\), \(r\), or by forbidding serialized input.

### Proposition 2.2 (Reachability necessity, class-independent) `[H]`

Let \(e\in I\) be an input event and \(o\in O\) an output event. If there exist two admissible input assignments differing only at \(e\) that yield different outputs at \(o\), then there is a directed causal path from \(e\) to \(o\) (so \(e\prec o\)). More generally, the **task dependency relation**—which inputs must influence which outputs—is contained in the transitive closure of the fabric's causal order.

**Proof.** If no directed path from \(e\) to \(o\) exists, then \(o\) is not reachable from \(e\). By induction on a topological order of the DAG, changing the state at \(e\) cannot change the state of any event not reachable from \(e\), because a local rule depends only on its immediate predecessors and on an intervention at that event. Hence \(o\)'s value is unchanged, contradiction. ∎

**Scope.** This is the only unconditional necessity found here: influence implies causal ancestry. It is not a statement about geometry: one event with unbounded fan-in may be the sole ancestor of all inputs and the output, and the path may have arbitrary length or branching.

### Proposition 2.3 (Topology and dimension non-forcing by refinement/gadgets) `[H]`

Let \(F\) be a finite presentation with boundary behavior \(R\). Subdivide any cover relation \(u\to v\) by inserting a chain of relay events \(u\to h_1\to\cdots\to h_m\to v\) whose rules copy their unique predecessor. The resulting \(F'\) has the same boundary behavior \(R\), while \(|E|\), causal depth, cover-graph girth/topology, and the cover-graph metric change. Adding causally irrelevant events or disconnected gadgets likewise preserves \(R\) while changing topology and event count.

**Proof.** Every relay copies its predecessor's state, so all original events receive the same values and the output is unchanged; reachability among original events is preserved. Causally irrelevant events are never ancestors of an output and do not affect propagation. ∎

**Consequence.** Cover-graph topology, planarity, Betti numbers, girth, event count and any cover-graph metric are not recoverable from \(O_{\mathrm{IO}}\). Even with \(O_{\mathrm{full}}\), a metric supplied externally on a subdivision is representation data, not behavior-forced. This also shows that a "causal distance" defined as shortest path in the cover graph is presentation-relative, not a behavior invariant.

### Proposition 2.4 (Same \(n\)-input parity behavior, radically different geometries) `[H]`

For the parity function on \(n\) distinct source inputs (or any symmetric Boolean function requiring all inputs), the following bounded-alphabet, bounded-fan-in realizations all compute the same boundary relation:

| Realization | Max fan-in / degree | Causal depth \(T\) | Diameter | Doubling dim of cover metric | Topology |
|---|---|---|---|---|---|
| one event, unbounded alphabet (\(\mathcal C_{\mathrm U}\)) | \(n\) / 0 | 0 | 0 | 0 | single event |
| path with 1-bit accumulator | 2 / 2 | \(n-1\) | \(n-1\) | \(\Theta(1)\) | chain |
| balanced binary tree of \(n\) leaves | 2 / 3 | \(\lceil\log_2 n\rceil\) | \(\Theta(\log n)\) | \(\Omega(\log n/\log\log n)\) (in fact \(\Theta(\log n)\) for a complete tree) | tree |
| 2-D grid of \(n\) vertices with BFS gather | \(\le4\) / \(\le4\) | \(\Theta(\sqrt n)\) | \(\Theta(\sqrt n)\) | \(\Theta(2)\) | grid |
| bounded-degree expander with BFS tree | \(O(1)\) / \(O(1)\) | \(O(\log n)\) | \(O(\log n)\) | \(\Omega(\log n/\log\log n)\) (unbounded) | expander |

For the expander row, constant-degree expanders exist (Lubotzky–Phillips–Sarnak 1988, cited in Linial 1992 `[P]`); their diameter is \(\Theta(\log n)\). The doubling-dimension lower bound follows from Theorem 4.1 with \(t=diam=O(\log n)\) and \(M=O(1)\) for the unit-step graph metric, or from the volume bound. The table is a non-forcing witness: the same function admits bounded-degree realizations in every listed topology with different dimension/diameter/depth profiles. The only tradeoffs are those of the chosen resource cost (fan-in/degree, depth, diameter, separator/volume).

---

## 3. Forced order and graph invariants in bounded local classes

### Theorem 3.1 (Cone bound, depth and source width) `[H]`

Let \(F\in\mathcal C_{\mathrm B}(b,k,d,r)\) have maximum in-degree \(k\ge2\), and let \(y\in E\) be an output event. The backward causal cone of radius \(t\) satisfies
\[
|C_t(y)|:=\left|\{x:x\preceq y \text{ and directed distance from }x\text{ to }y\le t\}\right|
\le 1+k+k^2+\cdots+k^t=\frac{k^{t+1}-1}{k-1}.
\]
Consequently:

1. **Depth lower bound.** If \(n\) distinct events must each lie in the causal past of \(y\) (in particular, if the output depends on \(n\) distinct source inputs by Proposition 2.2), then
\[
\frac{k^{t+1}-1}{k-1}\ge n
\quad\Longrightarrow\quad
t\ge \left\lceil \log_k\big(n(k-1)+1\big)-1\right\rceil.
\]
For fixed \(k\), \(t\ge \log_k n-O(1)\).
2. **Source width bound.** If \(n\) independent input bits are presented at source events with at most \(b\) bits per event, the encoding map is injective on a set of size \(2^n\), so the number \(s\) of source events satisfies \(sb\ge n\), i.e. \(s\ge n/b\). Distinct sources are pairwise incomparable, so the causal width is \(W\ge s\ge n/b\). For one-bit events, \(W\ge n\).

**Proof.** (1) Induction on \(t\): every predecessor contributes at most \(1+k+\cdots+k^{t-1}\) events, and there are at most \(k\) immediate predecessors, so \(|C_t(y)|\le 1+k(1+\cdots+k^{t-1})=(k^{t+1}-1)/(k-1)\) (with \(C_0(y)=\{y\}\)). (2) The input encoding \(\alpha:X\to\prod_{e\in I}\Sigma_e\) must separate all \(|X|=2^n\) input words, so \(\prod_{e\in I}|\Sigma_e|\ge 2^n\). Since each \(|\Sigma_e|\le 2^b\), \(2^{s b}\ge 2^n\), hence \(s\ge n/b\). Sources have no predecessors, so no directed path connects one source to another; they form an antichain. ∎

**Sharpness.** The cone bound is attained up to the additive one by a complete \(k\)-ary tree of height \(h=\lceil\log_k n\rceil\): a binary tree with \(n\) leaves has depth \(\Theta(\log n)\), and a \(k\)-ary fan-in tree achieves the exact recurrence with bounded local alphabet and rule size. The source-width bound is tight when inputs arrive one bit per source and no input compression is allowed; packing inputs into \(b\)-bit source events reduces it to \(\lceil n/b\rceil\), and serializing inputs onto a chain reduces the input antichain to 1 at the cost of depth \(O(n/b)\). **No metric dimension or topology is used or forced by this theorem.**

### Theorem 3.2 (Frontier-capacity / one-way communication bound) `[H]`

Consider a source-separated two-party task \(f:\{0,1\}^n\times\{0,1\}^n\to\{0,1\}\) with \(S_X\) the \(X\)-source events and \(S_Y\) the \(Y\)-source events. Let \(A\subseteq E\) be any down-set with \(S_X\subseteq A\), \(S_Y\cap A=\varnothing\), and \(o\notin A\) for an output event \(o\in O\). Then
\[
\sum_{v\in\partial A} b_v\ge \mathrm{CC}^{\to}(f),
\]
where \(\mathrm{CC}^{\to}(f)\) is deterministic one-way communication complexity from Alice (holding \(X\)) to Bob (holding \(Y\)). In particular, for equality \(f=\mathrm{EQ}_n\) (the function is \(1\) iff \(X=Y\)), \(\mathrm{CC}^{\to}(\mathrm{EQ}_n)=n\), so
\[
\sum_{v\in\partial A} b_v\ge n,\qquad |\partial A|\ge \left\lceil\frac{n}{B}\right\rceil
\]
for per-event alphabet at most \(B\) bits. If \(B=1\), every such cut has at least \(n\) events; by the vertex version of max-flow/min-cut (Menger), there are at least \(n\) internally vertex-disjoint directed paths from the \(X\)-source interface to \(o\). The bound is tight at the input boundary (take \(A\) to be the down-closure of \(S_X\); for source inputs this is simply \(S_X\)) and by \(n\) parallel one-bit channels.

**Proof.** For any \(v\in A\), all its ancestors are in \(A\) because \(A\) is a down-set; since \(S_Y\cap A=\varnothing\) and every \(Y\)-input enters at a source, the state of every event in \(A\) is a function of \(X\) alone. All causal edges from \(A\) to \(E\setminus A\) leave through \(\partial A\). Alice computes the vector of states on \(\partial A\) from \(X\) and sends it. Its length is at most \(\sum_{v\in\partial A}b_v\). Bob, knowing \(Y\) and these boundary states, can topologically simulate all events outside \(A\) (all their other predecessors lie in \(A\) or outside but are simulated in order) and evaluate \(o\), which must equal \(f(X,Y)\). This is a valid one-way protocol; hence the message length is at least \(\mathrm{CC}^{\to}(f)\). For EQ, if two distinct \(X\ne X'\) produced the same boundary message, then on \(Y=X\), Bob would have to output both \(1\) (for \(X\)) and \(0\) (for \(X'\)), contradiction; hence the message has at least \(n\) distinct values, i.e. at least \(n\) bits. The cut cardinality follows from \(b_v\le B\). Menger applies to the directed graph with vertex capacities (subdivide each vertex if a unit-capacity statement is desired); capacity \(n\) and unit vertex capacities give \(n\) internally vertex-disjoint paths. ∎

**Scope and qualifications.**
1. The theorem requires a down-set separating **all** \(X\)-sources from **all** \(Y\)-sources and an output outside \(A\). In a source-separated presentation this is available whenever the output genuinely depends on \(Y\) (otherwise the output would lie in the ancestor closure of \(S_X\) and be independent of \(Y\)). In a serialized/interleaved presentation no such down-set exists, and the bound is vacuous.
2. The bound is a **cut-capacity/connectivity** statement, not a width statement about the whole order. Separated sources already impose an input antichain of size \(2n\) (or \(2\lceil n/b\rceil\) if packed); the frontier bound is the additional constraint that information cannot be compressed into a smaller boundary capacity downstream without paying memory \(>B\) in some event.
3. The bound is independent of the function's internal logic beyond one-way communication complexity, and it is tight in the parallel-channel model. It does not bound dimension or topology.

### Proposition 3.3 (Serialized equality removes the cut obligation) `[H]`

Let the combined input word \(x_1,y_1,\dots,x_n,y_n\) be supplied as a causal stream at events \(t_1,\dots,t_n\), where \(t_i\) carries the pair \((x_i,y_i)\). Define a chain of accumulator events \(c_0=1\), \(c_i=c_{i-1}\land[x_i=y_i]\), with output \(c_n\). Set \(\Sigma_{c_i}=\{0,1\}\), \(\Sigma_{t_i}=\{0,1\}^2\), fan-in \(\le2\), and let each \(t_i\) be supplied externally along the causal thread (so \(t_i\to c_i\) and \(c_{i-1}\to c_i\), while the input events may be ordered along the thread). Then:
- the presentation computes \(\mathrm{EQ}_n\);
- \(B=2\), \(N=O(n)\), causal depth \(T=n\), width \(W=1\), degree \(O(1)\), and the cover graph is essentially a chain with input attachments;
- no down-set contains all \(X\)-bits while excluding all \(Y\)-bits, because \(x_i\) and \(y_i\) occur at the same event \(t_i\); hence Theorem 3.2 has no admissible cut and imposes no lower bound.

Thus the same function has:
- **SS interface:** every \(X|Y\) cut satisfies boundary capacity \(\ge n\), and with \(B=1\) at least \(n\) parallel channels across that cut;
- **ST interface:** a width-1, alphabet-2, bounded-degree chain with depth \(n\).

The geometric/cut obligation is an artifact of the joint choice of **separated input interface and per-event memory bound**, not of the truth table. This is the central boundary witness for input encoding.

### Theorem 3.4 (Fault tolerance forces connectivity, not dimension) `[H]`

Require robustness \(T4\): for every deletion set \(D\subseteq E\setminus(I\cup O)\) with \(|D|\le f\), the remaining fabric still realizes the boundary relation. If an input event \(e\in I\) must influence an output \(o\in O\) in every realization, then every vertex separator between \(e\) and \(o\) in the cover graph has size at least \(f+1\); equivalently, there are at least \(f+1\) internally vertex-disjoint directed paths from \(e\) to \(o\).

**Proof.** If a separator \(S\) of size \(\le f\) separated \(e\) from \(o\), deleting \(S\) would destroy all directed paths from \(e\) to \(o\), contradicting the requirement that \(e\)'s influence survive. The path conclusion is Menger's theorem (directed vertex form). ∎

**Sharpness and non-implications.**
- Tight: \(f+1\) parallel directed paths from \(e\) to \(o\) survive any \(f\) vertex deletions (for a task that only needs \(e\) to influence \(o\)); this is a minimal connectivity realization.
- No fault tolerance (\(f=0\)) allows a tree or path (vertex connectivity 1) for every finite task.
- High connectivity does not force low dimension or spatial geometry: a bounded-degree expander has vertex connectivity proportional to its degree and diameter \(O(\log n)\), yet unbounded doubling dimension (Theorem 4.1 and Proposition 4.2); a \(d\)-dimensional grid has bounded connectivity \(d\) and bounded doubling dimension \(d\).
- Low connectivity does not forbid bounded dimension: grids have separator size \(\Theta(n^{1-1/d})\) and vertex connectivity \(d\), while a path has connectivity 1 and doubling dimension 1.
- Thus connectivity is a graph parameter tunable independently of dimension, diameter and topology; robustness forces it only because deleting vertices must preserve a path.

### Proposition 3.5 (Depth as locality radius; graph diameter is not dimension) `[P]`/`[H]`

In the synchronous LOCAL model, a processor can collect only its radius-\(t\) labelled neighborhood in \(t\) rounds; no information from farther away reaches it in \(t\) rounds (Linial 1992, p. 194), and every function of the graph is computable in \(O(\mathrm{diameter}(G))\) rounds (p. 194, "It is clear..."). Exact lower bounds depend on topology, degree and available labels/IDs: an \(n\)-cycle requires \(\frac12(\log^* n-1)\) rounds for maximal independent set and \(\frac12(\log^* n-3)\) for 3-coloring (Theorem 2.1, p. 195); a labeled \(2n\)-cycle requires at least \(n-1\) rounds for 2-coloring (Theorem 2.2, p. 196); the \(d\)-regular tree of radius \(r\) cannot be colored in time \(\le 2r/3\) with fewer than \(\sim\frac12\sqrt d\) colors (Theorem 3.1 and abstract, p. 193/198).

**Interpretation.** In this model, causal depth \(t\) is exactly a locality radius in the **cover graph**. The resulting lower bounds are functions of degree, symmetry, labeling and diameter, not of any spatial dimension. The same lower bound can be satisfied by a grid, tree or expander at different depth scaling; and giving IDs breaks symmetry lower bounds without changing graph dimension. Causal depth is therefore an order/graph resource, not a geometric dimension.

---

## 4. When geometry becomes forced: the geometric cost model

### 4.1 Dimension notions kept separate

The following are distinct invariants; a theorem about one does not automatically transfer to another.

| Notation | Definition | What it is relative to |
|---|---|---|
| \(\delta_{\mathrm{dbl}}(E,d_E)\) | \(\log_2\lambda\), where \(\lambda\) is the least number of half-radius balls covering any ball (Gupta–Krauthgamer–Lee 2003, p. 1) | a **supplied/declared metric** \(d_E\) |
| \(\dim_c(G)\) | least dimension of a normed space into which \(G\)'s metric embeds with distortion \(\le c\) (Linial–London–Rabinovich 1995, Definition 2.1, p. 4) | supplied normed host space; representation |
| \(\dim_1(G)\) | isometric embedding dimension (same definition with \(c=1\)) | representation |
| \(\mathrm{growth}(G)\) | exponent \(\limsup_{r}\log |B(x,r)|/\log r\) (or the growth rate used in LLR §8) | graph metric; may differ from doubling dimension |
| \(\dim_{\mathrm{KR}}(X)\) | \(\log_2 K\) where \(|B(x,2r)|\le K|B(x,r)|\) (Gupta et al. p. 3) | graph/counting measure; bounded KR implies bounded doubling, but converse fails (Prop. 1.2, p. 3) |
| \(\mathrm{diam}(G)\) | maximum shortest-path distance in cover graph | graph parameter; not a dimension |
| \(\dim_{\mathrm{OM}}(P)\) | least number of linear orders whose intersection is the poset \(P\) (Dushnik–Miller 1941) | intrinsic to the causal poset; combinatorial, not spatial |
| \(\dim_{\mathrm{MM}}\) | Myrheim–Meyer ordering-fraction estimator \(r=r(d)\) under Poisson sprinkling into Minkowski space (Surya 2019 review, eq. (14); statistical) | requires a continuum sprinkling/ensemble assumption; not a finite-poset intrinsic dimension |
| topological dimension | covering/order-complex dimension of a chosen topology on events | representation/topology choice |

**Key separation.** In \(\mathcal C_{\mathrm G}(\delta,M)\), \(\delta\) is a **supplied representation parameter**: the theorem below is a conditional tradeoff in that metric model, not a derivation of that metric or \(\delta\) from computation. The cover-graph shortest-path metric is intrinsic to a chosen presentation but changes under subdivision (Proposition 2.3). Order dimension is intrinsic to the causal order but is not a spatial dimension. Myrheim–Meyer dimension is a statistical estimator requiring additional sprinkling/manifold assumptions.

### Theorem 4.1 (Sharp depth–volume–growth-dimension bound) `[H]`

Let \(F\in\mathcal C_{\mathrm G}(\delta,M)\): events carry a metric \(d_E\) such that every direct causal step \(u\to v\) has \(d_E(u,v)\le1\); every metric ball of radius \(1\) has at most \(M\) events; and the doubling constant is \(\lambda=2^\delta\ge2\) (every ball of radius \(r\) is coverable by at most \(\lambda\) balls of radius \(r/2\)). Suppose \(n\) distinct events \(e_1,\dots,e_n\) each have a directed causal path of length at most \(t\) to an output event \(y\). Then
\[
n\le |B(y,t)|\le M\,\lambda^{\lceil\log_2 t\rceil}\le M(2t)^\delta
\qquad (t\ge1),
\]
and therefore
\[
t\ge \frac12\left(\frac{n}{M}\right)^{1/\delta}.
\]

**Proof.** By the triangle inequality and the step-length bound, each \(e_i\) lies in the closed metric ball \(B(y,t)\). Starting with \(B(y,t)\), repeatedly cover each ball of radius \(r\) by at most \(\lambda\) balls of radius \(r/2\). After \(k=\lceil\log_2 t\rceil\) steps the radii are \(t/2^k\le1\); there are at most \(\lambda^k\) covering balls. Each unit ball contains at most \(M\) events, so \(|B(y,t)|\le M\lambda^{\lceil\log_2 t\rceil}\). Since \(\lambda^{\lceil\log_2 t\rceil}\le\lambda\cdot \lambda^{\log_2 t}=\lambda t^{\log_2\lambda}=2^\delta t^\delta\), the bound follows. ∎

**Corollary 4.1a (Logarithmic depth forces unbounded dimension or density).** `[H]` If \(t(n)=O(\log n)\), \(M=O(1)\) and \(\delta\) is fixed, then for sufficiently large \(n\), \(n\le M(2t(n))^\delta = O((\log n)^\delta)\), impossible. Quantitatively,
\[
\delta \ge \frac{\log_2(n/M)}{\log_2(2t(n))}
= \Omega\!\left(\frac{\log n}{\log\log n}\right)
\quad\text{when }t(n)=O(\log n),\ M=O(1).
\]
Equivalently, if the doubling dimension is fixed and density is bounded, gathering \(n\) distinct inputs to one event requires causal depth \(t=\Omega(n^{1/\delta})\). If density \(M\) is allowed to grow, a single unit ball can contain all \(n\) inputs, and the dimension lower bound disappears (the cost moves to density/degree).

**Sharpness / matching family.** For the integer grid \(\mathbb Z^\delta\) with unit steps, unit-ball density \(M=\Theta(2^\delta)\) (constant for fixed \(\delta\)), doubling dimension \(\Theta(\delta)\), and a box of \(n=\Theta(L^\delta)\) vertices, gathering all vertices to one output by BFS takes depth \(\Theta(L)=\Theta(n^{1/\delta})\); the inequality is sharp up to the constant in \(M\) and the factor \(2\). More precisely, LLR Corollary 5.12 (p. 15) shows \(\dim_1([1,\dots,n^{1/\delta}]^\delta)=\delta\) and \(\dim_c=\delta\) for \(c\le n^{1/\delta}\) for the \(d\)-dimensional cube grid. The logarithmic-depth lower bound is a necessary scaling condition; it is not claimed to be optimal in \(\delta\) for every graph family.

**What Theorem 4.1 does and does not force.**
- It forces a relation between **supplied** doubling dimension \(\delta\), **supplied** unit-ball density \(M\), and **causal depth** \(t\) for a task requiring \(n\) distinct influencing events in one cone.
- It does not force \(\delta\) from behavior alone: if the metric \(d_E\) is removed, replaced by an unbounded-degree tree, or the density bound \(M\) is dropped, the lower bound changes form or becomes vacuous.
- It does not force a particular topology, exact dimension, curvature, or manifold-like structure.

### Proposition 4.2 (Embedding and separator consequences of supplied dimension) `[P]`

The following are exact statements from Linial–London–Rabinovich 1995 (PDF page numbers of the author version):

- **Proposition 5.5** (p. 14): in a graph isometrically embedded in a \(d\)-dimensional normed space, every vertex degree is at most \(3^d-1\); the bound is tight (grid points in \(\ell_1^d\)).
- **Lemma 5.6** (p. 14): such a graph on \(n\) vertices has diameter
\[
\mathrm{diam}(G)\ge \frac12\big(n^{1/d}-1\big).
\]
The bound is nearly tight: graphs with diameter \(\sim (1/\sqrt2)(n^{1/d}-1)\) are known.
- **Theorem 6.1** (p. 16): if \(\dim_c(G)=d\) and \(c\,d=o(n^{1/d})\), then \(G\) has a balanced separator of size \(O(c\,d\,n^{1-1/d})\) whose removal leaves components of size at most \((1-\frac{1}{d+1}+o(1))n\).
- **Proposition 4.2** (p. 12): every embedding of an \(n\)-vertex constant-degree expander into an \(\ell_p\) space, \(2\le p\le\infty\), of any dimension, has distortion \(\Omega(\log n)\); such a metric cannot be embedded with constant distortion in any normed space of dimension \(o(\log^2 n)\).
- **Theorem 3.2(6)** (p. 6): constant-degree expanders have distortion \(\Omega(\log n)\) in any \(\ell_p\), \(2\le p\le\infty\).

These results are about **supplied embedding dimension**/normed host space, and about separator/expansion tradeoffs. They show that if one imposes a geometric realization class with low supplied dimension, then diameter and separator structure are constrained; they do not derive dimension from computation. In particular, the VLSI area–time bound of Thompson `[P]` (Assumption A-1 p. 374; Lemma 1-2 p. 375; Theorems 3-1 and 4-2 pp. 377, 379) is of the same conditional form: it assumes bounded wire bandwidth across rectangular cut surfaces and bit-serial I/O, and derives \(AT^2\ge cN^2\log^2N\) for sorting/DFT in that model. Thompson explicitly notes that the model assumptions are essential and that a 3-D version gives a volume–time tradeoff (p. 380). The robust representation-independent content is the cut-capacity inequality (Theorem 3.2), not the 2-D plane itself.

### Proposition 4.3 (Low diameter vs dimension; independence table) `[H]`/`[P]`

1. **Small diameter does not imply bounded dimension.** A constant-degree expander has diameter \(\Theta(\log n)\) and bounded degree, yet by Proposition 4.2 it cannot embed with constant distortion in dimension \(o(\log^2 n)\); by Theorem 4.1 with \(t=diam=O(\log n)\), \(M=O(1)\), its doubling dimension is \(\Omega(\log n/\log\log n)\). A balanced binary tree also has diameter \(O(\log n)\), degree 3, and doubling dimension \(\Theta(\log n)\) (balls of radius \(r\) contain \(\sim2^r\) nodes, and covering leaves by half-radius balls needs \(\Omega(2^{r/2})\) balls). Thus bounded degree + low diameter is compatible with unbounded doubling dimension and unbounded isometric dimension.
2. **Bounded dimension does not imply small diameter.** The \(d\)-dimensional grid has doubling dimension \(\Theta(d)\), isometric dimension \(d\), and diameter \(\Theta(n^{1/d})\) (LLR Lemma 5.6); a path has dimension \(1\) and diameter \(n-1\).
3. **Low diameter with unbounded degree/density is not a dimension statement.** A star has diameter \(2\) and unbounded degree; its unit-ball density at the center is \(n\), so it does not satisfy the bounded-density hypothesis of Theorem 4.1. A complete graph \(K_n\) has diameter \(1\) and doubling dimension \(\Theta(\log n)\) (with unit edge lengths and density \(M=n\)). Thus "low diameter implies low dimension" fails unless degree/density are separately bounded and a metric is supplied.
4. **Graph connectivity vs geometry.** A grid has small separator \(\Theta(n^{1-1/d})\) (LLR Theorem 6.1) and low vertex connectivity \(d\); an expander has \(\Omega(n)\)-size balanced cuts/edge expansion but no small separators and high connectivity; a star has vertex connectivity 1 (or 2 for leaf-to-leaf) and diameter 2 with unbounded degree. Connectivity, expansion, diameter and doubling dimension are independent graph parameters.

---

## 5. Supplied, recoverable, intrinsic and necessary: a ledger

### 5.1 Definitions used

For a task family \(\mathcal T\) and resource class \(\mathcal C\):

- A property \(P\) is **supplied** if it is part of the description of every \(F\in\mathcal C\) (e.g. a metric \(d_E\), density \(M\), alphabet bound \(b\), input interface).
- \(P\) is **intrinsic** to a fabric \(F\) if it is determined by the isomorphic causal structure of \(F\) (e.g. height, width, order dimension of \(\prec\), comparability).
- \(P\) is **recoverable** from observation semantics \(\mathrm{Obs}\) on \(\mathcal C\) if \(F,F'\in\mathcal C\) with \(\mathrm{Obs}(F)=\mathrm{Obs}(F')\) satisfy \(P(F)=P(F')\).
- \(P\) is **necessary in \(\mathcal C\) for \(\mathcal T\)** if every \(F\in\mathcal C\) realizing every task in \(\mathcal T\) (with the declared interface) satisfies \(P\).
- \(P\) is **representation-invariant** in a declared class of re-presentations if it is unchanged by subdivision, relabeling, retiming, or other allowed gauge transformations.

### 5.2 Ledger

| Property | Supplied / intrinsic / recoverable / necessary | Exact scope and evidence |
|---|---|---|
| Causal reachability \(e\prec o\) when input \(e\) influences output \(o\) | necessary in all local classes (under finite causal past/local rules); intrinsic to the poset | Prop. 2.2 `[H]`; one-event/chain realizations show reachability alone forces no geometry |
| Causal depth \(T\ge \log_k n-O(1)\) for \(n\) distinct inputs and fan-in \(k\) | necessary in \(\mathcal C_{\mathrm B}(b,k,\cdot,\cdot)\) with \(n\) distinct influencing inputs; intrinsic order invariant | Thm 3.1 `[H]`; tight by \(k\)-ary tree; fails if \(k\) or \(B\) unbounded (Prop. 2.1) |
| Width \(W\ge n/b\) | necessary in source-separated/packed-source interface with \(b\)-bit alphabets; intrinsic order invariant | Thm 3.1 `[H]`; fails under ST serialization (Prop. 3.3) |
| Cut capacity \(\sum_{\partial A}b_v\ge n\) for EQ and every \(X|Y\) down-set | necessary in SS interface with bounded alphabet; graph/boundary property, not a dimension | Thm 3.2 `[H]`; tight; vacuous under ST (Prop. 3.3) |
| Vertex connectivity \(\ge f+1\) between dependent input/output | necessary under fault tolerance \(f\); graph property | Thm 3.4 `[H]`; not forced when \(f=0\); independent of dimension |
| Doubling dimension \(\delta\ge \log_2(n/M)/\log_2(2t)\) when \(n\) inputs reach an output in depth \(t\) | necessary **only in \(\mathcal C_{\mathrm G}(\delta,M)\)**, where the metric \(d_E\) and density \(M\) are supplied; representation-relative | Thm 4.1 `[H]`; sharp on grid; no derivation of \(d_E\) from behavior |
| Isometric embedding dimension \(\dim_c(G)\) bounds on diameter, degree, separators | conditional on supplied normed embedding/norm; representation-relative | LLR Prop. 5.5, Lemma 5.6, Thm 6.1 `[P]` |
| Bounded degree/finite valency | not necessary from behavior; not Lorentz-neutral in sprinkling setting | Prop. 2.1 (unbounded fan-in collapse), Prop. 2.4; BHS Theorem 1 and corollary `[P]` |
| Topology (planarity, cycles, girth, Betti numbers, cover graph) | not recoverable from \(O_{\mathrm{IO}}\); presentation-relative | Prop. 2.3 `[H]`; relay subdivision/gadgets |
| Exact metric or dimension of event set | not recoverable from behavior; only supplied or estimated under extra assumptions | Prop. 2.3, 2.4 `[H]`; Myrheim–Meyer requires sprinkling/manifold assumptions `[A]`/`[R]` |
| Order dimension \(\dim_{\mathrm{OM}}(P)\) | intrinsic to the causal poset; not spatial dimension; fragile under hidden comparabilities | Dushnik–Miller standard example \(S_n\) has \(\dim_{\mathrm{OM}}(S_n)=n\) `[R]`; self-contained proof in H3 Lemma 3.2; central coordinator realizing all \(a_i<b_j\) drops order dimension to 2 |
| Minimum fibration base under anonymous local observation | recoverable from \(O_{\mathrm{view}}\) in anonymous network model; not from \(O_{\mathrm{IO}}\) | Boldi–Vigna Definition 1, Lifting Lemma, Theorem 1 `[P]`; topology and size can differ on same base |
| Depth-\(t\) view equivalence | finite budget \(t\) determines only radius-\(t\) view; non-isomorphic universal covers may agree to depth \((2-o(1))n\) | Linial p. 194 `[P]`; Krebs–Verbitsky abstract `[A]` |
| Myrheim–Meyer dimension | not intrinsic to a finite poset; statistical estimator requiring Poisson sprinkling and calibration | Surya review eq. (14) `[A]`/secondary; requires continuum/ensemble assumptions |
| Physical Lorentzian dimension/curvature | not established; no finite-valency graph associated equivariantly to Minkowski sprinklings for \(n>1\) | BHS Theorem 1, p. 4; corollary p. 5 `[P]` |

### 5.3 The non-forcing theorem in unrestricted classes (restated precisely)

**Theorem 5.1.** `[H]` For every finite boundary relation \(R\subseteq X\times Y\) and every connected causal DAG skeleton \(S\) containing a designated source event \(s\) and output event \(o\), there is a presentation with underlying causal order extending \(S\) that realizes \(R\) in \(\mathcal C_{\mathrm U}\) (unbounded alphabet/fan-in/rule description), and with arbitrary causally irrelevant gadgets attached. Hence no nontrivial property of \(S\) (degree, diameter, topology, embeddability, dimension, separator size) is necessary for \(R\) in \(\mathcal C_{\mathrm U}\).

**Proof.** Give the event \(s\) alphabet \(X\) (and \(o\) alphabet \(Y\)), and let the local rule at \(o\) implement a choice function for \(R\); or place a single event carrying both input and output and attach the remaining skeleton causally downstream or as irrelevant events. By Proposition 2.1 and 2.3 the boundary behavior is unchanged. ∎

**Qualification.** If the task includes a requirement that inputs be **distributed** at distinct sources, that independent regions remain causally incomparable, or that no large joint encoding be used, add those requirements explicitly as interface/cost axioms. They are not consequences of the boundary relation.

---

## 6. Synthesis, reassessment and open problems

### 6.1 What is actually forced

1. **Unconditional necessity is only ancestry.** If an input influences an output, it must lie in its causal past (Prop. 2.2). This is a theorem about local propagation, not geometry.
2. **Bounded local resources force order/graph lower bounds.** With fan-in \(k\), depth is at least \(\log_k n-O(1)\) for \(n\) distinct influencing events (Thm 3.1). With source-separated inputs and memory bound \(B\), width is at least \(n/B\) at the input interface; with a two-party separation and one-way communication complexity \(C\), every \(X|Y\) cut has boundary capacity at least \(C\) (Thm 3.2). With fault tolerance \(f\), vertex connectivity is at least \(f+1\) (Thm 3.4). These are sharp and dimension-free.
3. **Geometric dimension is forced only relative to a supplied metric and density.** In \(\mathcal C_{\mathrm G}(\delta,M)\), depth \(t\), \(n\) events in a causal cone, density \(M\) and doubling dimension \(\delta\) satisfy \(n\le M(2t)^\delta\); logarithmic-depth gathering forces \(\delta=\Omega(\log n/\log\log n)\) or \(M\) to grow (Thm 4.1). The statement is sharp on grids and does not force \(\delta\) without the supplied metric.
4. **Low diameter and dimension are independent.** Bounded-degree trees/expanders have diameter \(O(\log n)\) and unbounded doubling dimension; grids have bounded dimension and diameter \(\Theta(n^{1/d})\); stars have diameter 2 with unbounded degree/density. Connectivity, diameter, doubling dimension, and supplied embedding dimension are different parameters (Prop. 4.3).
5. **Input encoding changes the theorem.** Equality on separated \(X,Y\) registers has frontier cut capacity \(\ge n\), while interleaved serialized input realizes equality on a width-1, alphabet-2 chain of depth \(n\) (Prop. 3.3). Any claim of forced width/frontier/geometry must state the input interface.
6. **Topology and metric are not behavior-recoverable.** Subdivision, irrelevant gadgets, and centralized collapse change topology/depth/event count while preserving boundary behavior (Prop. 2.1, 2.3). Anonymous local observation recovers at most the minimum fibration base, and even universal covers can agree to depth \((2-o(1))n\) (Boldi–Vigna `[P]`; Krebs–Verbitsky `[A]`).
7. **Bounded degree is an extra axiom, not a consequence of locality or relativity.** In a Poisson sprinkling of Minkowski space for \(n>1\), no measurable Lorentz-equivariant map to directions exists, and no finite-valency graph can be associated consistently with Lorentz invariance (BHS Theorem 1 p. 4; corollary p. 5). Bounded degree is a model choice with a physical cost, not a neutral encoding of geometry.

### 6.2 Failure modes and redirections

- **Failure:** claiming "computation forces spatial dimension \(d\)" from Theorem 4.1 or LLR without stating that the metric, normed host space, density and input interface are supplied. The theorem is a conditional tradeoff inside a declared representation class.
- **Failure:** treating graph connectivity/expansion as dimension or curvature. The VLSI area–time bound is an embedding-and-bandwidth-model result; the robustness is the cut-capacity inequality, not the 2-D plane.
- **Failure:** treating a bounded-degree/finite-valency axiom as forced by locality while ignoring BHS and the unbounded-fan-in collapses.
- **Redirection:** for Wave-2 generativity, ask which resource bounds survive when the task is **sustained**—repeated repair, copying, replacement, unbounded accumulation—rather than one finite input–output relation. The one-shot bounds here show where to look (separator capacity, depth–volume, connectivity under repair) but do not prove any generativity-forcing theorem.

### 6.3 Open questions

1. **Generative resource forcing.** Does unbounded generative capacity (distinct from periodic persistence, noise or one-shot universality) force unbounded causal depth, width, separator capacity or memory in an explicit class? Construct a non-vacuous family and a matching finite-resource impossibility, or a counterexample on a low-diameter expander/tree.
2. **Uniform-rule tradeoffs.** All counting and communication bounds above are phrased for presentations; for uniform finite-rule families (one finite rule independent of \(n\)), local rule description \(r\) cannot grow with \(n\), so depth/event count must absorb the cost. A uniform causal-graph-dynamics analogue of Proposition 2.1's counting tradeoff is open.
3. **Conflict and indefinite order.** The cut-capacity and cone arguments use a definite DAG and down-sets. How do they generalize to event structures with conflict, sheaf/process models with possibly empty global sections, or indefinite causal order? Does connectivity/frontier forcing survive when there is no single actual causal order?
4. **Observational recoverability of metric dimension.** Under what observer/intervention architectures (full event access, local clocks, boundary probes, anonymous views) is a supplied metric dimension recoverable? The kernel criterion (H4) gives the framework; exact positive characterizations for resource-bounded fabrics are not known.
5. **Physical lift.** Are there resource-bounded computational conditions that single out Lorentzian causal structure/dimension rather than a graph metric? BHS blocks a naive finite-valency graph route; continuum-limit or statistical constructions require explicit extra assumptions (sprinkling, manifold-likeness, homogeneity).

---

## References (exact records; evidence labels as above)

1. `[P]` N. Linial, "Locality in Distributed Graph Algorithms," *SIAM Journal on Computing* **21**(1), 193–201 (1992). DOI 10.1137/0221015. PDF: https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf. Read: model and locality observation p. 194; Theorem 2.1 p. 195; Theorem 2.2 p. 196; Theorem 3.1 p. 198; Theorem 4.2 p. 200; abstract p. 193.
2. `[P]` N. Linial, E. London, Y. Rabinovich, "The Geometry of Graphs and Some of Its Algorithmic Applications," *Combinatorica* **15**(2), 215–245 (1995); preliminary version FOCS 35 (1994), 577–591. DOI 10.1007/BF01200757. PDF: https://www.cs.kent.edu/~dragan/ST/papers/LinLonRab.pdf. Read: Definition 2.1 p. 4; Theorem 3.2(6) p. 6; Proposition 4.2 p. 12; Proposition 5.5 and Lemma 5.6 p. 14; Corollary 5.12 p. 15; Theorem 6.1 p. 16; §8 growth discussion pp. 21–22.
3. `[P]` A. Gupta, R. Krauthgamer, J. R. Lee, "Bounded Geometries, Fractals, and Low-Distortion Embeddings," *Proc. 44th IEEE FOCS* (2003). PDF: https://www.cs.princeton.edu/courses/archive/spr05/cos598E/bib/Gupta-bounded-geometries-fractals.pdf. Read: doubling constant/dimension p. 1; Proposition 1.1 p. 3; KR-dimension and Proposition 1.2 p. 3; local density p. 3–4.
4. `[P]` C. D. Thompson, "Area-Time Complexity for VLSI," in *Artificial Intelligence and Information-Control Systems of Robots* (ed. I. Plander), Elsevier/North-Holland, 1984, pp. 373–380. PDF: https://www.cs.auckland.ac.nz/~cthombor/Pubs/Old/ATVLSI84.pdf. Read: Assumption A-1 p. 374; Lemma 1-2 p. 375; Theorems 3-1 and 4-2 pp. 377, 379; model caveats and 3-D extension p. 380.
5. `[P]` L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," arXiv:gr-qc/0605006v1 (2006), *Mod. Phys. Lett. A* **24** (2009) 2579–2587. DOI 10.1142/S0217732309031958. PDF: https://arxiv.org/pdf/gr-qc/0605006. Read: abstract p. 1; Theorem 1 p. 4; finite-valency corollary p. 5.
6. `[P]` P. Boldi, S. Vigna, "An Effective Characterization of Computability in Anonymous Networks," DISC 2001, LNCS 2180, pp. 33–47. PDF: https://vigna.di.unimi.it/ftp/papers/Effective.pdf. Read: model pp. 3–5; view construction p. 5; fibration Definition 1 p. 6; Lifting Lemma p. 8; Theorem 1 p. 9; Theorem 3 p. 11.
7. `[A]` A. Krebs, O. Verbitsky, "Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth," arXiv:1407.3175v2 (2015), 25 pp. URL: https://arxiv.org/abs/1407.3175. Abstract read: \(T(n)=(2-o(1))n\).
8. `[R]` B. Dushnik, E. W. Miller, "Partially Ordered Sets," *American Journal of Mathematics* **63**(3), 600–610 (1941). DOI 10.2307/2371374. Primary fetch failed; the standard example \(S_n\) and order dimension \(n\) are proved self-containedly in Wave-1 H3 Lemma 3.2.
9. `[A]` S. Surya, "The Causal Set Approach to Quantum Gravity," *Living Reviews in Relativity* **22**, 1 (2019); arXiv:1903.11544v2. DOI 10.1007/s41114-019-0023-1. Used only for the Myrheim–Meyer ordering-fraction estimator \(r(d)=\Gamma(d+1)\Gamma(d/2)/(2\Gamma(3d/2))\) and its statistical/continuum qualifications; review-level secondary use.
10. `[R]` M. Yamashita, T. Kameda, "Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases," *IEEE Transactions on Parallel and Distributed Systems* **7**(1), 69–89 (1996). DOI 10.1109/71.481599. Used via Wave-1 H3/H4 primary reading; relevant view/minimum-base background.
11. `[R]` A. Lubotzky, R. Phillips, P. Sarnak, "Ramanujan graphs," *Combinatorica* **8**, 261–278 (1988). Constant-degree expander existence, cited as `[LPS]` in Linial 1992 `[P]`; original not read.
12. Wave-1 reports consulted as prior internal evidence: `notes/computation_as_spacetime/wave1/H1-realization-classes.md`, `H2-representation-costs.md`, `H3-forced-geometry.md`, `H4-nonidentifiability.md`, `SYNTHESIS_WAVE1.md`.

---

*Scope note: this report contains self-contained proofs of Propositions 2.1–2.4, Theorems 3.1–3.4, 4.1, 5.1 and the ledger §5.2; no other files were modified and no commit was made. No novelty is claimed for the elementary cone/cut/degree bounds or for the cited primary theorems; the intended contribution is the explicit class-and-cost ledger, the sharpness/non-forcing counterexamples, and the separation of supplied/recoverable/intrinsic/necessary structure for the Wave-2 resource-bounded geometry forcing angle.*
