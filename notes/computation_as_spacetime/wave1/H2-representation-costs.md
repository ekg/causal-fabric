# H2 — Representation Costs, Joint Encodings, and Hidden Synchronization: What Geometry Is Actually Forced?

*Independent Wave 1 report, Program H2. Governing question: what properties must a causal fabric possess for coherent, extended, generative computation to exist within it? Orientation: `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`. This report tests the inverse-problem claim from the adversarial direction: before asserting that a behavior forces geometry, account for representation costs, arbitrary joint encodings, hidden synchronization, unbounded local memory, and centralized simulation.*

## 0. Bottom line

With unbounded per-event memory, unbounded fan-in/fan-out, nonuniform local rules, or arbitrary joint encodings, **no nontrivial geometric property of a causal fabric is forced by input-output behavior**: every finite behavior has a one-event or chain-like realization, and every finite causal presentation can be flattened to a total order or subdivided into a synchronous layering. Geometry becomes forced only after **explicit cost bounds and an input-interface convention** are imposed: bounded local memory, bounded arity/degree, a bound on local-rule description length, local factorization of constraints, and a representation of inputs as causally separated registers. Under those restrictions sharp lower bounds survive. The technical contribution here is a small set of elementary but sharp collapse, lower-bound, and simulation theorems that locate exactly where the cost goes.

## 1. Formal setting

A **finite causal presentation** is a tuple
\[
P=(V,E,(\Sigma_v)_{v\in V},(\varphi_v)_{v\in V},I,O,\alpha,\beta)
\]
where:

- \((V,E)\) is a finite DAG; the causal order is reachability: \(u\prec v\) iff a directed path from \(u\) to \(v\) exists. \(E\) is the generating (cover/essential) dependency set, not its transitive closure.
- \(\Sigma_v\) is a finite alphabet of local states; \(b_v:=\lceil\log_2|\Sigma_v|\rceil\); \(B:=\max_v b_v\) is the **local memory bound**.
- \(\varphi_v:\prod_{u\in N^-(v)}\Sigma_u\to\Sigma_v\) is a deterministic local rule. \(k:=\max_v|N^-(v)|\) is the **arity/in-degree bound**, \(d:=\max_v|N^+(v)|\) the out-degree bound, \(\Delta:=\max(k,d)\), and
  \[
  N:=|V|,\qquad T:=\text{longest directed path length (causal depth)},\qquad W:=\text{maximum antichain size (causal width)}.
  \]
- \(I\subset V\) are input events, \(O\subset V\) output events; \(\alpha:X\to\prod_{v\in I}\Sigma_v\) is a fixed input encoding and \(\beta:\prod_{v\in O}\Sigma_v\to Y\) a fixed output decoding. The realized behavior is the relation \(R_P\subseteq X\times Y\) obtained by propagating values along the DAG.
- A **source-input presentation** assumes every input event is a source (no predecessors). A **serialized-input presentation** allows input values to be supplied externally at events lying along a causal thread (a stream); this is a different input encoding, and the theorems below distinguish the two.
- A **down-set** \(A\subseteq V\) satisfies: if \(v\in A\) and \(u\prec v\), then \(u\in A\). Its **boundary** is \(\partial A:=\{v\in A:\exists (v,w)\in E,\ w\notin A\}\); its **boundary capacity** is \(\mathrm{cap}(\partial A):=\sum_{v\in\partial A}b_v\).

For a finite causal fabric, the full state vector is determined by source inputs; if source variables are independent random variables, the induced distribution factorizes along the DAG, \(P(v_1,\dots,v_N)=\prod_v P(v\mid \mathrm{pa}(v))\) (with deterministic kernels here). **Arbitrary joint encodings** are either (i) a single event/factor whose state couples many regions without a decomposition into parent-local rules, or (ii) a violation of this factorization. We return to this in §5.

**Representation-cost thesis.** A statement "behavior \(R\) requires geometry \(G\)" is under-specified unless it quantifies over a class of presentations and fixes \((B,\Delta,\text{rule description length},I,\alpha)\). The theorems below show that the same behavior can move its cost among these parameters; only when most are held fixed does a sharp geometric requirement follow.

## 2. No-free-lunch collapse theorems

### Proposition 1 (Centralized collapse and total-order universalization)

Let \(X,Y\) be finite and let \(f:X\to Y\) be any function.

1. **One-output-event realization.** With the input word \(x\) presented at one source event \(s\) (\(|\Sigma_s|=|X|\)), there is a two-event presentation \(s\to o\) with \(\Sigma_o=Y\) and \(\varphi_o(x)=f(x)\). It has \(N=2\), \(T=1\), \(\Delta=1\), \(W=1\), and \(B=\max(\lceil\log_2|X|\rceil,\lceil\log_2|Y\rceil)\).
2. **Bounded-alphabet, bounded-degree realization.** If \(X=\{0,1\}^n\) and \(Y=\{0,1\}\), every \(f\) has a source-input presentation with binary alphabets (\(B=1\)), max in-/out-degree \(\le 3\), \(N=O(2^n)\), and \(T=O(n)\): build a binary multiplexer/truth-table circuit of \(2^n\) leaves and duplicate each input bit with a binary fan-out tree.
3. **Linearization of any finite presentation.** Any presentation with \(N_0\) events and local alphabets \(\Sigma_v\) has a total-order (chain) realization with \(N\le N_0+1\) events: take a topological order \(v_1,\dots,v_{N_0}\), let one chain event store the tuple of all original event states (alphabet size \(\prod_v|\Sigma_v|\)), and at step \(j\) update the \(j\)-th coordinate by \(\varphi_{v_j}\), ignoring extra predecessors. The total-order presentation has \(W=1\) and \(B'=\sum_v b_v\). If inputs may be supplied at non-source events, this works for every finite input interface; if inputs must be sources, an antichain of independent sources cannot be embedded in a total order without merging them into fewer sources (paying memory).
4. **One event is degenerate geometry.** A single event has no pair of causally related events; any "geometry" attributed to it is external decoration.

**Consequence.** From input-output behavior alone, dimension \(\ge 2\), branching, a non-chain partial order, bounded degree, or a nontrivial topology cannot be deduced. The cost is relocated into the local rule \(\varphi_o\) (which is an arbitrary function in (1)), into the alphabet, or into the number of events. A "centralized simulation" with one enormous event is not a small realization in description length.

### Proposition 2 (Description conservation and counting no-free-lunch)

Fix a prefix-free universal description language. Let \(L(P)\) be a finite description length of a presentation \(P\) (DAG, alphabets, rule tables). Then for every input, a universal machine can simulate \(P\) from its description, so for the realized behavior \(f\),
\[
K(f)\le L(P)+O(1).
\]
For a Boolean function on \(n\) bits, a generic \(f\) has \(K(f)=2^n-O(1)\) (its truth table is incompressible); hence a generic behavior forces \(L(P)\ge 2^n-O(1)\) somewhere in the presentation. Centralizing into one event with a small alphabet leaves the \(\Theta(2^n)\) bits in its local rule table.

More concretely, the number of presentations with \(N\) events, alphabet size \(\le 2^B\), in-degree \(\le k\), and local rules drawn from a fixed set of at most \(2^r\) rules is at most
\[
(N+1)^{kN}\cdot 2^{BN}\cdot 2^{rN}\cdot N^{O(1)}
   =2^{O(N(B+r+k\log N))}.
\]
Each deterministic presentation computes at most one Boolean function of \(n\) designated source bits. Since there are \(2^{2^n}\) such functions, **most** \(n\)-bit Boolean functions require
\[
N\,(B+r+k\log N)=\Omega(2^n).
\]
In particular, with \(B,r,k=O(1)\), most functions require \(N=\Omega(2^n/n)\) events; Proposition 1(2) gives \(N=O(2^n)\), so the count is sharp up to the polynomial factor. This is a Shannon-style counting no-free-lunch: it is independent of any geometric embedding or dimension claim.

## 3. Sharp lower bounds once local resources are bounded

Now impose \(B<\infty\), \(k<\infty\). The following three bounds are elementary, but they are the representation-independent core that survives the collapse results.

### Proposition 3 (Influence, depth, and width)

Let \(P\) have maximum in-degree \(k\). At directed distance exactly \(t\) before an event \(v\) there are at most \(k^t\) events; hence
\[
|\{u:u\preceq v\ \text{and}\ \mathrm{dist}(u,v)\le t\}|
   \le \frac{k^{t+1}-1}{k-1}\quad(k\ge 2).
\]
Suppose the behavior depends on \(n\) independent input bits, and all input bits of a source-input presentation are ancestors of the output event \(o\). If the input bits are carried by \(s\) source events with at most \(B\) bits per event, injectivity of the input encoding gives \(sB\ge n\), so \(s\ge n/B\). Consequently
\[
\frac{k^{T+1}-1}{k-1}\ge s\ge \frac nB,
  \qquad\text{so}\qquad
  T\ge \log_k\!\left(\frac{n(k-1)}{B}+1\right)-1.
\]
Moreover, distinct source events are pairwise incomparable (two sources cannot be connected by a directed path, or the later would have a predecessor), so the source inputs form an antichain: \(W\ge s\ge n/B\). If all \(n\) input bits are separate sources and each carries one bit, \(W\ge n\) and \(T\ge \log_k n-O(1)\).

**Reading.** With bounded memory and fan-in, dependence on \(n\) independent inputs forces causal depth \(\Omega(\log n)\) and width \(\Omega(n/B)\) **at the input interface**. It does not force dimension: a height-\(\log_k n\) binary tree has width \(n\) yet is geometrically a tree, not a manifold-like causal order. Also, width \(n\) is already paid by presenting \(n\) independent bits as simultaneous sources; if inputs are serialized into a chain of events, the width bound disappears while the depth grows to \(O(n)\). The bound is about the representation of the input as much as about the computation.

### Theorem 4 (Frontier-capacity / one-way communication lower bound)

Let \(f:\{0,1\}^n\times\{0,1\}^n\to\{0,1\}\), where the first register \(X\) is held by Alice and the second \(Y\) by Bob. Let \(\mathrm{CC}^{\to}(f)\) be deterministic one-way communication complexity (Alice sends one message computed from \(X\); Bob, knowing \(Y\) and the message, must output \(f(X,Y)\); cost is worst-case message length in bits).

**Claim.** Let \(P\) be a deterministic source-input presentation of \(f\), with \(S_X\) the \(X\)-source events and \(S_Y\) the \(Y\)-source events. Let \(A\subset V\) be any down-set with \(S_X\subseteq A\), \(S_Y\cap A=\varnothing\), and with an output event \(o\notin A\). Then
\[
\sum_{v\in\partial A} b_v\ \ge\ \mathrm{CC}^{\to}(f),
  \qquad\text{equivalently}\qquad
  |\partial A|\cdot B\ \ge\ \mathrm{CC}^{\to}(f).
\]
**Proof sketch.** Since \(A\) is a down-set and contains no \(Y\)-source, every event in \(A\) has all ancestors among \(X\)-sources and constants; its state is a function of \(X\) alone. All edges from \(A\) to \(V\setminus A\) leave through \(\partial A\). Alice can compute the states of the events in \(\partial A\) from \(X\) and send them (total length at most \(\sum_{v\in\partial A}b_v\)). Bob, given \(Y\) and those boundary states, topologically simulates all events in \(V\setminus A\) and obtains \(o=f(X,Y)\). This is a valid one-way protocol, so its cost is at least \(\mathrm{CC}^{\to}(f)\). ∎

**Consequence for an explicit function.** For equality \(\mathrm{EQ}_n(X,Y)=1\iff X=Y\), \(\mathrm{CC}^{\to}(\mathrm{EQ}_n)=n\): if distinct \(X\ne X'\) produced the same message, then on \(Y=X\) Bob would have to output both \(1\) and \(0\). Hence every such causal \(X\)-\(Y\) cut satisfies
\[
|\partial A|\cdot B\ge n.
\]
In particular:
- In a total order of computation events with all \(X\)-supplied events before all \(Y\)-supplied events (so a prefix cut has one boundary event), the last prefix event must carry \(B\ge n\) bits. A bounded-memory chain cannot compute EQ in this causally separated interface.
- If \(B\le b\), every \(X\)-\(Y\) cut has at least \(n/b\) boundary events. For \(B=1\), the causal DAG must support \(n\) parallel channels across every such cut (equivalently, the minimum vertex cut between the \(X\) interface and the output has size \(\ge n\); by Menger, \(n\) internally vertex-disjoint paths are forced).
- With \(b=1\) and \(n\) \(X\)-inputs presented at \(n\) separate source ports, the cut \(A=S_X\) already has \(|\partial A|=n\), so the bound is tight at the input interface; the force of the theorem is that **no downstream causal region may compress the \(n\) bits into fewer than \(n/b\) boundary events unless some event has \(B\ge n\)**. This is the information-flow core behind area-time bounds (cf. Thompson, Lemma 1-2 and Assumption A-1 in §7).

**Qualification.** The theorem requires a causal cut that separates all of \(X\) from all of \(Y\). If the input encoding interleaves \(X\) and \(Y\) along a single causal stream, no such cut exists, and the lower bound is vacuous. This is not a defect: it identifies the exact representational premise.

### Proposition 5 (Same behavior, opposite geometric verdicts: separated vs serialized EQ)

Fix \(n\) and the function \(\mathrm{EQ}_n\).

1. **Separated-register presentation.** Present \(X_1,\dots,X_n\) and \(Y_1,\dots,Y_n\) as \(2n\) source events. By Theorem 4 every down-set containing all \(X\)-sources and excluding all \(Y\)-sources has boundary capacity \(\ge n\). If the presentation uses bounded degree and one-bit events, it must have a causal cut of width at least \(n\); a bounded-memory narrow chain cannot realize this interface.
2. **Serialized interleaved presentation.** Present the combined word as a causal stream of events \(t_1,\dots,t_n\), where \(t_i\) carries the pair \((x_i,y_i)\), and compute an accumulator \(c_0=1\), \(c_i=c_{i-1}\wedge[x_i=y_i]\) on a chain. Take alphabet \(\Sigma_{c_i}=\{0,1\}\), \(\Sigma_{t_i}=\{0,1\}^2\) (so \(B=2\)), \(N=2n+1\), depth \(n\), and bounded degree. No down-set contains all \(X\)-bits while excluding all \(Y\)-bits, because \(x_i\) and \(y_i\) occur in the same event \(t_i\). The causal fabric is chain-like, \(B=O(1)\), and realizes \(\mathrm{EQ}_n\).
3. The cost has moved into the **input encoding**: the two-party partition \(X|Y\) is no longer represented by a causal partition. If input events are required to be genuine sources, the \(t_i\) must be sources and the antichain width \(2n\) returns; the narrow fabric of (2) requires allowing externally supplied inputs along a causal thread.

**Moral.** "EQ requires a large frontier/wide causal cut" is true relative to a separated-register input interface and bounded per-event memory; it is false as a statement about the behavior alone. The geometric requirement is therefore an artifact of the **joint choice of input encoding and memory bound**, not of the function's truth table.

## 4. Joint encodings, separators, and factorization

### Theorem 6 (Separator-capacity bound under local factorization)

Let \(P\) be a deterministic causal presentation whose source variables are independent, so its joint distribution factorizes along the DAG. Let \(A,B_0\subset V\) be disjoint and let \(S\subset V\) be a vertex separator between them in the underlying undirected graph (every undirected path from \(A\) to \(B_0\) meets \(S\)). Then
\[
A\ \perp\ B_0\ \mid\ S .
\]
Indeed, removing \(S\) splits the DAG into components, and every factor \(P(v\mid\mathrm{pa}(v))\) for \(v\) in a component involves only that component and \(S\); no factor couples distinct components once \(S\) is fixed.

Now suppose events in \(A\) and \(B_0\) output two perfectly correlated \(m\)-bit strings \(U=U'\), with \(U\) uniform on \(\{0,1\}^m\). Conditional independence gives \(I(U;U'\mid S)=0\) while \(U=U'\) almost surely; hence \(H(U\mid S)=0\), so \(S\) determines \(U\) and
\[
m=H(U)\le H(S)\le \sum_{s\in S}b_s\le |S|\,B.
\]
Thus **\(m\) bits of correlation between two regions require a separator of capacity at least \(m\)**.

**Arbitrary joint encodings.** If the local-factorization premise is dropped—e.g., one allows a single global constraint over \(A\cup B_0\), or a joint variable whose state couples both regions without being decomposed into parent-local rules—then \(A\) and \(B_0\) may be perfectly correlated with \(S=\varnothing\). But such a global factor is a single joint object carrying \(m\) bits; in the event model it is represented by one common-cause event \(c\in S\) with \(b_c\ge m\). Therefore:

- a small separator and arbitrary long-range correlation are incompatible **unless** the model pays in unbounded event memory, unbounded factor arity, or unbounded bond dimension;
- "arbitrary joint encoding" is not a genuinely nonlocal free resource—it is an accounting device that moves the correlation cost into an unanalyzed global variable.

**Tensor-network aside (not assumed by the classical results).** For a pure state on a bipartition \((A,B_0)\) represented by a tensor network with bond dimension \(D\) on each edge, the Schmidt rank across the cut is at most \(D^{|\mathrm{cut}|}\), hence \(S(\rho_A)\le |\mathrm{cut}|\log_2 D\). Generic states on \(N\) qubits have volume-law entanglement (Eisert–Cramer–Plenio, §II, expected entropy of a balanced region is \(>|I|\log_2 d-O(1)\)), so volume-law correlations need either a large cut or exponential bond dimension; Theorem 18 of that review relates an area law for Rényi entropies to efficient MPS approximability and a volume law to inapproximability. The classical separator bound above is the same accounting in Shannon-entropy language; unbounded bond dimension is the tensor-network name for arbitrary joint encoding.

## 5. Simulation theorems: degree, synchronization, and broadcast

### Theorem 7 (Degree reduction and its price)

Let \(P\) be a finite presentation with \(N\) events, max in-/out-degree \(\Delta\), alphabet bits \(B\), and depth \(T\).

1. **Bounded-degree simulation with alphabet blow-up.** There is a presentation \(P'\) with the same behavior, max in-degree and out-degree \(\le 2\), \(O(N\Delta)\) events, depth \(O(T\log\Delta)\), and alphabet bits \(B'\le B\lceil\Delta/2\rceil=O(B\Delta)\). Construction: replace each \(d\)-way fan-out by a binary tree of copy events (in-degree 1, out-degree 2, alphabet unchanged), and each \(k\)-way fan-in by a balanced tree of tuple-concatenation events (in-degree 2, state a tuple of at most \(\lceil k/2\rceil\) old states), with the root applying the original local rule to the concatenated tuple.
2. **Constant alphabet costs exponential size in \(\Delta\).** If the alphabet is held binary (or fixed) and local rules are arbitrary, degree reduction cannot stay linear in \(\Delta\): a single event with in-degree \(k\) and arbitrary Boolean rule is a truth table of \(2^k\) bits, and the counting argument of Proposition 2 applied to bounded-degree binary presentations shows that some \(k\)-bit local rules require \(\Omega(2^k/k)\) events. More generally, removing unbounded arity with a fixed finite alphabet must pay either in alphabet size, in rule-description length, or in an exponential number of events.

**Reading.** Bounded degree is a mild restriction if memory/alphabet may grow: it costs only \(O(\Delta)\) factor in events and \(O(\Delta)\) in memory, and logarithmic overhead in depth. It is a severe restriction if both alphabet and local-rule description are held fixed: unbounded fan-in is then a hidden truth-table shortcut. Any claim that a behavior "requires bounded degree" or "requires a non-chain geometry" must specify which of these costs is allowed to blow up.

### Theorem 8 (Hidden synchronization and the cost of a global tick)

1. **Synchronous time is a grading, not a primitive.** A synchronous cellular-automaton spacetime has events \((x,t)\) and edges from layer \(t-1\) to layer \(t\); the map \(h(x,t)=t\) is recovered from the causal order as the rank (all maximal chains from sources to \((x,t)\) have length \(t\)). Thus a global clock is not an extra primitive in a graded causal fabric; it is a function of the order.
2. **Every finite DAG has a synchronous presentation.** Let \(h(v)\) be the length of a longest directed path from a source to \(v\). For every edge \(u\to v\), insert \(h(v)-h(u)-1\) dummy events on that edge. The resulting finite poset is graded by \(h\), every edge increases \(h\) by exactly \(1\), and reachability among original events is unchanged. It has \(O(N+|E|T)\) events and at most \(T\) layers; each layer may have large width. Hence any finite causal fabric can be presented as a synchronous layered computation at the cost of dummy events and a chosen layering. "Global synchronization" is a representational normalization; a uniform fixed-geometry grid is a stronger additional assumption.
3. **Asynchronous local simulation of synchronous dynamics has constant state overhead.** Baburin, Cook, Grötschla, Plesner and Wattenhofer (MFCS 2025) prove invariant simulation (Definition 15) of synchronous cellular automata by purely asynchronous cellular automata robust to any fair update schedule (their Definition 2; invariant histories as in their Theorem 7, attributed to Gács). Their Proposition 16 simulates any synchronous automaton with \(q\) states and von Neumann/Moore neighbourhood in real time using \(4q\) states; Proposition 17 improves this to \(3q\) states in 1.5-linear time in one dimension. Thus "no global clock" does not prevent synchronous-like computation: the synchronization is hidden in local timers/direction flags, paying a constant factor in local state and possibly time, not a new global geometry.
4. **Broadcast lower bound.** In a presentation with max out-degree \(d\), one event has at most \(1+d+\dots+d^t\) descendants at distance \(\le t\). If a single clock event is to be a causal ancestor of \(W\) distinct events, then
   \[
   T_{\text{broadcast}}\ge \log_d\!\big((d-1)W+1\big)-1=\Omega(\log_d W).
   \]
   A single central tick event can synchronize \(W\) cells at bounded degree only with logarithmic causal depth; otherwise one must allow unbounded fan-out (a central broadcaster), pre-share phase in local state (constant overhead per event, as in the timers above), or supply the layering externally as a grading. This is a concrete taxonomy of "hidden synchronization" costs.

## 6. When is geometry an artifact of a restricted encoding?

The theorems give a decision procedure for claims of forced geometry.

| Claim | Status | What it actually depends on |
|---|---|---|
| "Behavior \(f\) forces dimension \(\ge 2\) / branching / non-chain order" | **False in general** | Counterexample: Proposition 1(1),(3): one-event or total-order presentation with unbounded memory/rule complexity. |
| "Input word of \(n\) independent bits forces width \(\ge n\)" | True for source-input presentations | Antichain of sources; if inputs are serialized along a thread or packed into \(B\)-bit events, width becomes \(n/B\) or \(1\). |
| "Output depending on \(n\) inputs forces depth \(\ge \log_k n\)" | True for bounded in-degree \(k\) | If a source can hold \(n\) bits (\(B\ge n\)) or fan-in is unbounded, depth collapses. |
| "\(\mathrm{EQ}_n\) forces a wide causal cut / large boundary" | True **given** separated \(X|Y\) source registers and bounded \(B\) | Boundary capacity \(\ge n\); serialized interleaved input evades the cut (Proposition 5). |
| "Long-range correlation \(m\) forces separator capacity \(m\)" | True **given** local factorization | Arbitrary joint encodings/global factors replace \(S\) by an unbounded-capacity common event; tensor-network bond dimension \(D^{|\mathrm{cut}|}\) is the analogue. |
| "Bounded degree is forced by locality" | Model-dependent | Degree reduction proves it is cheap with growing alphabet, but constant alphabet makes it exponential; finite-valency graphs also conflict with Lorentz-equivariant sprinklings (see below). |
| "2D planar geometry/area-time bounds are intrinsic" | **False without the wire-capacity and I/O assumptions** | Thompson's model explicitly assumes bounded information per cut-surface and bit-serial I/O; the cut-capacity method, not the planar embedding, is the robust part. |

### 6.1 VLSI area-time: a worked case of geometry conditional on encoding

Thompson's VLSI model (1984) makes the dependency explicit:

- **Assumption A-1:** at most \(a\) bits can cross a rectangular cut-surface of area \(a\), for cuts parallel or perpendicular to the time axis (p. 374).
- **Lemma 1-1:** temporal information flow \(I\) implies area \(A\ge I\) (p. 375).
- **Lemma 1-2:** cross-chip information flow \(I\) implies \(AT^2\ge I^2\) (p. 375).
- **Theorem 3-1:** sorting with bit-serial I/O satisfies \(AT^2=\Omega(N^2\log^2 N)\); **Theorem 4-2:** bit-serial DFT satisfies \(AT^2=\Omega(N^2\log^2 N)\) (pp. 377, 379).

Thompson explicitly notes that the bit-serial I/O assumption excludes the general case (for DFT no lower bound without it is known in that paper) and that a 3D version gives a volume-time tradeoff; the bounds are statements about a model in which **wire bandwidth per unit area is bounded**. If an encoding gives every event unbounded memory or allows global broadcast, the area-time bound disappears—consistent with the collapse results here. The robust representation-independent content is the cut-capacity/information-flow inequality of Theorem 4, not the 2D plane itself.

### 6.2 Bounded degree versus Lorentz symmetry

A bounded-degree assumption is sometimes treated as a necessary condition of locality or geometry. Bombelli, Henson and Sorkin (2006/2009) prove a sharp obstruction in a Lorentzian setting: for Poisson sprinklings of \(n\)-dimensional Minkowski space with \(n>1\), there is no measurable equivariant map from sprinklings to the unit timelike hyperboloid (their Theorem 1, p. 4), hence no equivariant way to pick even one preferred direction; consequently no finite-valency graph can be associated to a sprinkling consistently with Lorentz invariance (corollary, p. 5). Their proof uses the non-compactness of the Lorentz group and the fact that in Minkowski space there is no nearest-neighbour point in a sprinkling. Thus a bounded-degree graph is not a Lorentz-neutral encoding of local geometry; exact Lorentz invariance may require unbounded valence or a non-graph causal order (as in causal sets). This is a physical caution against elevating a computational bounded-degree axiom into a necessary geometric principle.

### 6.3 Model assumptions visible in Causal Graph Dynamics

Arrighi and Dowek's causal graph dynamics make the restricted class explicit: graphs have at most \(\pi\) ports per vertex (Definition 1), finite state and edge alphabets, radius-\(r\) causality (Definition 9: uniform continuity on radius-\(r\) disks plus boundedness \(b\) on how many image vertices an antecedent can generate), and local rules are consistent bounded dynamics on disks (Definitions 12–15). Their main structure theorem (Theorem 1, p. 13, "Causal is localizable") states that a dynamics is causal iff it is localizable. The theorem is powerful **inside** this class; the bounded degree \(\pi\), finite radius \(r\), and bounded local state are definitional encodings, not conclusions derived from behavior. This is exactly the H2 point: to obtain a spacetime-like local structure theorem, one must first prohibit the centralized/joint-encoding shortcuts by axiom.

## 7. Counterexamples and limits

1. **One-event / total-order counterexamples.** Proposition 1 gives, for every finite function, a two-event chain with unbounded memory and an arbitrary output rule. Therefore no theorem of the form "this behavior is incompatible with a total causal order" can hold for fixed finite inputs without a memory or rule-complexity bound. The smallest causal orders are compatible with all finite behaviors once representation costs are placed in a local rule.
2. **Serialized \(\mathrm{EQ}_n\) counterexample.** Proposition 5(2) realizes equality with a chain, binary accumulator, \(B=2\), and \(O(n)\) events when the joint input arrives as an interleaved stream. The same function with separated source registers forces boundary capacity \(n\) by Theorem 4. This is the cleanest demonstration that the same behavior can have opposite geometric requirements under two input encodings.
3. **Common-cause / joint-encoding counterexample.** Theorem 6 forbids perfectly correlated \(m\)-bit outputs from a small separator only under local factorization. A single common cause with a \(2^m\)-state alphabet satisfies all correlations with \(|S|=1\); dropping factorization altogether makes even \(S=\varnothing\) possible. Either way, the \(m\) bits are paid in memory/capacity; the geometry is not free.
4. **Hidden-synchronization counterexample to "no global clock \(\Rightarrow\) no synchronous computation."** Baburin et al.'s Propositions 16–17 build a purely asynchronous local automaton with \(4q\) (or \(3q\) in 1D) states that invariantly simulates a \(q\)-state synchronous CA under every fair schedule. The global clock is replaced by local phase/arrow state, not by a global event. Conversely, Theorem 8(2) turns any finite causal fabric into a layered synchronous computation with dummy events. Synchronous versus asynchronous presentation is therefore not an intrinsic invariant of the causal order.
5. **Limits of the results.**
   - Everything is finite and deterministic. Randomization/shared randomness would replace deterministic one-way communication complexity by distributional or public-coin notions; a shared random seed of \(m\) bits is itself a common event carrying \(m\) bits and must be counted (otherwise it is an arbitrary joint encoding).
   - The lower bounds quantify over source-input presentations; the general case of externally supplied inputs at non-source events along a causal thread is handled only qualitatively (Proposition 5) and needs a precise input-interface cost model.
   - The counting bound treats nonuniform presentations; for **uniform families** (a single finite local rule and a family of input sizes), the description length cannot grow with \(n\), so the cost must be paid in depth \(T\) or event count \(N\); a uniform analogue of Proposition 2 would quantify over \(N\) and time and is a time-space tradeoff (cf. pebbling).
   - The separator theorem assumes a DAG with parent-local factorization. Causal fabrics presented as non-DAG relational structures, constraints with hyperedges, or partial orders without a chosen parent set need a hypergraph/tensor formulation; unbounded hyperedge arity is the general "joint encoding" case.
   - No claim is made that the lower bounds imply a geometric dimension. Depth, width, and separator capacity are cost invariants; passing to a manifold-like dimension requires additional assumptions (growth of causal cones, local finiteness, regularity, or an embedding into a Lorentzian manifold).

## 8. Open questions

1. **Exact Pareto frontier.** For a fixed behavior \(f\), characterize the set of achievable tuples \((N,T,W,B,\Delta,L_{\text{rule}})\). Proposition 1, Proposition 2, Proposition 3, Theorem 4 and Theorem 7 give isolated points/inequalities; is there a single invariant (communication matrix rank, partition rank, branchwidth, tensor rank, or a causal-width parameter) whose value determines the minimal geometric cost across all presentations?
2. **Uniform refinement.** Extend the counting and cut lower bounds to uniform causal graph dynamics (one finite local rule, unbounded graph size/time). Does the finite-state restriction force a sharp spacetime volume/time tradeoff for generically hard functions, or can a fixed universal local rule absorb all description complexity at the cost of unbounded depth?
3. **Input-interface taxonomy.** Formalize "separated registers," "streamed inputs," "interactive/interleaved I/O," and "observer-relative inputs," and determine which geometric lower bounds are invariant across them. Proposition 5 suggests that much of the apparent geometry of communication is interface-relative.
4. **Generative/organizational versions.** The present theorems concern one-shot input-output behavior. For ongoing generative computation (Program I), one needs lower bounds on *sustained* separator capacity or memory over unbounded causal histories, and a notion of continuation/repair that cannot be achieved by a one-time nonuniform rule table.
5. **Factorization from operational primitives.** Is local factorization a consequence of some operational assumption (e.g., bounded-event descriptions, no-signaling, or recovery/repair requirements), or is it an independent axiom? Under what operational conditions does a fabric violate conditional independence without hiding an unbounded joint event?
6. **Dimension from cost invariants.** Under what additional structural assumptions (homogeneity, local finiteness, gradedness, manifold-likeness) do the forced depth/width/cut-capacity inequalities translate into a nontrivial causal dimension or Lorentzian geometry? The bounded-degree/Lorentz tension (Bombelli–Henson–Sorkin) suggests the translation is not automatic.

## References (consulted primary sources)

1. **P. Arrighi and G. Dowek**, "Causal graph dynamics," *Information and Computation* / arXiv:1202.1098v3 (2012), 25 pp. URL: https://arxiv.org/abs/1202.1098. Definitions 1 (graphs of degree \(\pi\)), 9 (causality: radius \(r\), bound \(b\)), 12–15 (local rules/localizable dynamics), and **Theorem 1 (Structure)** ("\(F\) is causal if and only if it is localizable," §3.4, p. 13). The bounded-degree/finite-state assumptions are built into Definitions 1 and 9.
2. **L. Bombelli, J. Henson and R. D. Sorkin**, "Discreteness without symmetry breaking: a theorem," *Mod. Phys. Lett. A* **24** (2009) 2579–2587; arXiv:gr-qc/0605006v1 (2006), 7 pp. URL: https://arxiv.org/abs/gr-qc/0605006. **Theorem 1** (no measurable equivariant map from Poisson sprinklings of \(n>1\)-dimensional Minkowski space to the unit timelike hyperboloid, p. 4); corollary on nonexistence of a finite-valency graph associated to a sprinkling consistently with Lorentz invariance (p. 5).
3. **C. D. Thompson**, "Area-time complexity for VLSI," in *Artificial Intelligence and Information-Control Systems of Robots* (ed. I. Plander), Elsevier/North-Holland, 1984, pp. 373–380. URL: https://www.cs.auckland.ac.nz/~cthombor/Pubs/Old/ATVLSI84.pdf. **Assumption A-1** (at most \(a\) bits across a cut-surface of area \(a\), p. 374), **Lemma 1-1** (\(A\ge I\)), **Lemma 1-2** (\(AT^2\ge I^2\), p. 375), **Theorem 3-1** (sorting with bit-serial I/O, p. 377), **Theorem 4-2** (bit-serial DFT, p. 379); discussion of model-dependence and 3D extension.
4. **I. Baburin, M. Cook, F. Grötschla, A. Plesner and R. Wattenhofer**, "Universality Frontier for Asynchronous Cellular Automata," MFCS 2025 (LIPIcs), arXiv:2502.05989v3 (2025). URL: https://arxiv.org/abs/2502.05989. **Definition 2** (asynchronous CA), **Definition 15** (invariant simulation), **Theorem 7** (invariance theorem attributed to Gács), **Proposition 16** (real-time simulation with \(4q\) states), **Proposition 17** (\(3q\) states, 1.5-linear time in 1D).
5. **J. Eisert, M. Cramer and M. B. Plenio**, "Colloquium: Area laws for the entanglement entropy," *Rev. Mod. Phys.* **82** (2010) 277–306; arXiv:0808.3773v4. URL: https://arxiv.org/abs/0808.3773. §II (typical random states obey a volume law; expected entanglement of a balanced region is \(>|I|\log_2 d-O(1)\)), **Theorem 18** (MPS approximability from an area law for Rényi entropies; volume-law inapproximability).
6. **A. C.-C. Yao**, "Some complexity questions related to distributive computing (preliminary report)," *Proc. 11th ACM STOC* (1979), pp. 209–213, DOI 10.1145/800135.804414. Cited for the origin of the two-party communication model; the one-way lower bound for \(\mathrm{EQ}_n\) used in Theorem 4 is proved directly in this report.

*No novelty is claimed for the individual ingredients (communication cut bounds, counting bounds, degree reduction, the standard asynchronous simulation results, or the cited primary theorems). The intended contribution is their assembly as an accounting framework for Program H2 and the explicit separation of representation-independent lower bounds from encoding-dependent geometric claims.*
