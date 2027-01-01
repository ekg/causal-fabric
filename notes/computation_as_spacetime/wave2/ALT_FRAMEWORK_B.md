# ALT_FRAMEWORK_B — Rootless Port Algebra (RPA)

## Orientation record

- **Question from `DIRECTION.md`.** What does sustained, generative computation require of a causal fabric? This note tests a foundation in which there are no primitive events-as-elements, no time direction, no space, and no information bits: the primitive is an algebra of multi-port composition (a cyclic operad) plus closure of ports. Time, space, information and objects are then derived, and each can fail to appear.
- **Alternative explanations and assumptions.** Causal-set, event-structure, tensor-network and cellular-automaton approaches start from events, incidence or a lattice/order. Here the atemporal algebra of gluing ports is primary; an event, a causal order and a geometry occur only in a chosen presentation. Explicit assumptions are listed in §5. The main competing explanation is that composition is itself already a hidden directed/factorized spacetime, in which case this is a representation of causal structure rather than a reduction of it.
- **What counts as advance, boundary or failure.** Advance: a non-vacuous algebra in which space/time/information/object criteria are definitions with exact necessary and impossible cases. Boundary: sharp obstructions (self-loops forbid temporalization; a Hamiltonian-path criterion decides when space can disappear; finite groups have no non-cancellative stable object). Failure: collapse of all models to one outcome, inability to express fan-out without adding a split event, or a proof that intrinsic geometry is present in the algebra independent of presentation.
- **Avoiding proxy progress.** No theorem count, simulation count or Lean target is treated as progress. The test is whether the central causal-fabric question is clarified: what is primitive, what is derived, and where the derivation is non-identifiable.
- **Unresolved / possible redirection.** The framework has no selection principle, dynamics, continuum limit, metric, probability/amplitude or embedded observer. If every interesting computational world needs extra arity-3 gates, colored interfaces or a supplied direction, then the "port algebra" is too skeletal and the next object should be a colored polycategory or sheaf of local algebras.

## 1. Primitives and axioms

### 1.1 Port species and rootless join

A **port species** is a functor \(\mathcal P:\mathbf{Bij}^{\mathrm{op}}\to\mathbf{Set}\). For a finite set \(X\), an element \(p\in\mathcal P(X)\) is an operation with port set \(X\); ports are unlabelled up to bijection. There is no distinguished input or output, no root, no global time coordinate and no set of primitive event-nodes.

For disjoint finite sets \(X,Y\), \(x\in X\), \(y\in Y\), there is a partial **join**
\[
   {}^{x}\!\circ_{y}:\mathcal P(X)\times\mathcal P(Y)\longrightarrow
   \mathcal P\bigl((X\setminus\{x\})\sqcup(Y\setminus\{y\})\bigr).
\]
The axioms are the entries-only cyclic-operad axioms of Obradović [O, Definition 3.2, p. 12]; by Lemma 3.3, p. 12, they imply equivariance, the unit wires \(\mathrm{id}_{xy}\in\mathcal P(\{x,y\})\) for every two-element set, parallel associativity (A1), sequential associativity (A2), and **commutativity**
\[
   {}^{x}\!\circ_{y} p\,q \;=\; {}^{y}\!\circ_{x} q\,p
\]
(on the same remaining port set after the evident renaming). We drop Obradović's constant-free restriction \( \mathcal P(\varnothing)=\mathcal P(\{x\})=\varnothing \): small-arity operations are needed below because closing ports produces them. The standard cyclic-operad source is Getzler–Kapranov [GK, Definition (2.1), p. 6; Theorem (2.2), p. 6]; their 2-entry sector is an associative algebra with involution.

Intuitively an element of \(\mathcal P(X)\) is a connected open interaction with boundary ports \(X\). Joining consumes two ports and creates one interaction edge. **There is deliberately no direction on a join.** In particular, the entries-only join is commutative; an ordering of "first \(p\), then \(q\)" is not in the structure.

### 1.2 Closure

Add maps, natural in bijections,
\[
   \mathrm{cl}_{xy}:\mathcal P(X)\longrightarrow \mathcal P(X\setminus\{x,y\}),
   \qquad x\ne y\in X,
\]
called **closure**. Closing two ports pairs them into an internal interaction edge; closing both ports of a two-port operation yields a closed history in \(\mathcal P(\varnothing)\). We require the minimal graph-gluing coherences:

1. disjoint closures commute: \(\mathrm{cl}_{uv}\mathrm{cl}_{xy}=\mathrm{cl}_{xy}\mathrm{cl}_{uv}\) for four distinct ports;
2. closing ports that are not the join ports commutes with a join: if \(u\in X\setminus\{x,y\}\) and \(x,y\in X\), then
   \[
      \mathrm{cl}_{xy}(p\,{}^{u}\!\circ_{v} q)
      =
      \bigl(\mathrm{cl}_{xy}p\bigr)\,{}^{u}\!\circ_{v} q
   \]
   after the evident port renaming;
3. unit wires are allowed to close; the resulting wire loop is a degenerate closed history.

These are a fragment of the composition/contraction structure of modular operads [GK-M], with no genus grading and no claim of a full modular-operad axiom system. The word "closure" is chosen to emphasize that it is an additional port-consuming operation, not a physical collapse of the record of events.

### 1.3 Observations and worlds

A **world** is a port algebra \(\mathcal P=(\mathcal P,\circ,\mathrm{cl})\) together with a family of outcome maps
\[
   v_Y:\mathcal P(Y)\longrightarrow V_Y
\]
for finite boundary profiles \(Y\). Write simply \(v\) for the family. Without a valuation, set all \(V_Y\) singleton: there is then no information notion, though the algebra can still contain structure.

A **fabric** is a finite family of closed histories \(h_1,\dots,h_k\in\mathcal P(\varnothing)\), each equipped with a graph presentation below. Components of a fabric are disjoint by declaration; within one closed element, connectedness is part of being a presentation.

## 2. Derived notions

### 2.1 Presentation and event

A **graph presentation** of \(h\in\mathcal P(\varnothing)\) is a finite connected multigraph \(G=(V,E)\), together with:

- for each vertex \(w\in V\), a finite port set \(X_w\) and an operation \(a_w\in\mathcal P(X_w)\), with a bijection between the half-edges incident at \(w\) and \(X_w\);
- for every edge \(e\in E\), an identification of its two half-edges (a self-loop identifies two ports of the same vertex);
- an evaluation obtained by repeated joins and closures according to a spanning-tree-then-contraction order.

An **event occurrence** is a vertex of a chosen presentation, not an element of \(\mathcal P(\varnothing)\). Different presentations of the same \(h\) can have different event counts. For example, in a two-port world with \(e^2=e\), the closed histories presented by one \(e\)-vertex and by two \(e\)-vertices evaluate to the same element after closure.

For an open history \(h\in\mathcal P(B)\), the unpaired half-edges are the boundary profiles \(B\).

### 2.2 Time

A **temporalization** of a presentation \(G\) is an orientation of every internal edge such that the resulting directed multigraph has no directed cycle and no self-loop. The induced **causal order** is reachability:
\[
   u\prec v \quad\Longleftrightarrow\quad
   \text{there is a directed path of positive length from }u\text{ to }v.
\]
Because the orientation is acyclic, \(\prec\) is a strict partial order. Time is thus an orientation of a chosen decomposition, not a primitive.

Two properties follow immediately.

- **No intrinsic arrow.** Reversing every edge is also a temporalization and gives the opposite order. Evaluation of the presentation uses only joins and closures, which are symmetric; it does not inspect orientation. Hence no valuation on \(\mathcal P(Y)\) can distinguish a temporalization from its global reversal. An arrow of time requires extra structure: a polarized boundary, an irreversible intermediate observable, or a designated direction on generators.
- **No temporalization.** If \(G\) contains a self-loop, no acyclic orientation exists. The free closed port algebra on two three-port generators \(p,q\) supplies a nondegenerate example: close two ports of \(p\) (a self-loop), join the remaining port of \(p\) to one port of \(q\), and close the remaining two ports of \(q\) (a second self-loop). This is a connected closed history with two event-vertices and no temporalization of this presentation.

### 2.3 Space

For a temporalization \((G,\prec)\), two distinct events are:

- **time-like/temporally ordered** if \(u\prec v\) or \(v\prec u\);
- **space-like** if neither \(u\prec v\) nor \(v\prec u\).

Thus space-like separation is defined only relative to a temporalization. The only orientation-independent separation notion is **interaction disconnectedness**: two events in different connected components of a fabric have no edge or path between them, hence are incomparable under every temporalization. Within a connected history, space-like relations are not invariant under change of orientation or presentation.

The next section gives an exact graph-theoretic boundary: when a temporalization can make every pair time-like, and when space-like pairs are forced.

### 2.4 Information

Fix a profile \(X\). An \(X\)-**context** is an element \(C\in\mathcal P(X\sqcup Y)\) for some finite \(Y\); **filling** the hole with \(f\in\mathcal P(X)\) means joining every port of \(f\) to the corresponding port of \(C\), producing \(C[f]\in\mathcal P(Y)\). (If no such joins are defined, that context is not admissible for \(f\).)

Define **contextual equivalence**
\[
   f\sim_X g
   \quad\Longleftrightarrow\quad
   v_Y\bigl(C[f]\bigr)=v_Y\bigl(C[g]\bigr)
   \quad\text{for every finite }Y,\ C\in\mathcal P(X\sqcup Y).
\]
The **information carried at profile \(X\)** is the quotient \(\mathcal P(X)/\!\sim_X\). A **distinction** exists if this quotient has at least two classes. Ports are therefore not information by themselves: an unobserved port or a valuation that collapses all outcomes supports no distinction.

Two immediate consequences:

- **Valuation-relativity.** In the free two-port algebra generated by \(a\), let \(v_{\varnothing}\) send the closure of \(a^n\) to \(n\). Then \(a^n\) and \(a^m\) are distinguished by filling with a wire/a suitable context, so information exists at every finite \(n\). If instead all \(V_Y\) are singletons, every profile has one contextual class and there is no information at all.
- **No port fan-out.** In a graph presentation every half-edge belongs to exactly one edge or boundary leg. A single port cannot feed two contexts. Branching of information requires a vertex of valency at least three—a local split gate. If every operation has at most two ports, the interaction graph has maximum degree at most two, so no orientation can give a vertex two outgoing internal edges. This is a resource-theoretic boundary, not a quantum no-cloning claim.

### 2.5 Objects, persistence, repair and generativity

Let \(A=\mathcal P(\{*, \dagger\})\) be the two-port sector, with the product \(a\cdot b\) given by joining the \(\dagger\)-port of \(a\) to the \(*\)-port of \(b\) (with the evident bijections), and unit \(u=\mathrm{id}_{*,\dagger}\). Getzler–Kapranov Theorem (2.2) gives that \(A\) is an associative monoid with an anti-involution \(\tau\) exchanging the two ports.

A **sustaining object** is an element \(a\in A\) for which there is a non-unit \(b\in A\setminus\{u\}\) such that
\[
   a\cdot b=a
   \qquad\text{or}\qquad
   b\cdot a=a.
\]
The non-unit condition is essential. If arbitrary endocontexts were allowed, then in any group \(c\,x\,c^{-1}\) fixes every \(x\); that is reversible relabelling, not maintenance. With the non-unit condition, this is a clean non-cancellative fixed-point notion.

Derived variants:

- **robust**: fixed by every non-unit interaction in a specified set \(B\);
- **repairable**: non-units \(d,r\in A\setminus\{u\}\) with \((a\cdot d)\cdot r=a\);
- **generative**: there is a two-hole multiplication context sending sustaining objects to a new sustaining object distinct from both inputs.

These are algebraic criteria, not biological fitness. They make precise when a pattern is reproduced by an interaction rather than merely existing once.

## 3. Exact results and examples

### Proposition 1 (space disappears iff the interaction graph has a Hamiltonian path)

Let \(G\) be a finite connected loopless multigraph. There exists a temporalization of \(G\) with no space-like pair if and only if \(G\) has a Hamiltonian path.

**Proof.** Suppose a temporalization has total reachability order \(v_1\prec v_2\prec\cdots\prec v_n\). For each consecutive pair \(v_i,v_{i+1}\), there is a directed path. If that path had an internal vertex \(w\), then \(v_i\prec w\prec v_{i+1}\), contradicting consecutiveness. Hence \(v_i v_{i+1}\) is an edge; the sequence is a Hamiltonian path. Conversely, given a Hamiltonian path \(v_1,\dots,v_n\), orient every edge from the lower index to the higher. This is acyclic; the path gives a directed path \(v_i\to\cdots\to v_j\) for every \(i<j\), so every pair is comparable. ∎

**Consequences.**

- **Space can fail.** A cycle \(C_n\), \(n\ge 3\), has a Hamiltonian path. Realize it in a port algebra with \(n\) two-port generators: join \(n-1\) edges along a path, then close the two remaining ports. Orienting the cycle along the path and the closing edge forward yields a total causal order with no space-like pair. The same closed history also admits orientations with incomparabilities, so the absence of space is not intrinsic to the element.
- **Space is forced.** The complete bipartite graph \(K_{2,4}\) admits no Hamiltonian path: an alternating path can contain at most two of the part of size two and at most three of the part of size four, hence at most five of its six vertices. Realize \(K_{2,4}\) as a closed history: two four-port operations and four two-port operations, gluing each of the four two-port vertices to both four-port vertices by closure/join. Every temporalization of this presentation has a space-like pair.
- **Disconnected fabrics.** Two isolated closed components are incomparable in every temporalization; their separation is the only orientation-independent spatial fact in this model.

### Proposition 2 (time fails for self-loops, and direction is unobservable)

For the free two-vertex example with a self-loop at each vertex described in §2.2, this presentation has no temporalization. For any loopless presentation, every temporalization has a global reversal giving the opposite causal order; reversal preserves the evaluation and gives the same value under every \(v\). Hence the algebra plus observation determines no arrow of time.

**Proof.** A self-loop is a directed path from a vertex to itself, so an acyclic orientation cannot contain it. For a loopless graph, choose any linear ordering of the vertices and orient every edge forward; this is acyclic, so temporalizations exist. Reversal preserves acyclicity, reverses reachability, and does not alter the undirected join/closure expression. ∎

### Proposition 3 (no intrinsic dimension; arbitrary interaction topology is representable)

Let \(G\) be any finite connected multigraph (loops allowed), and let \(\mathcal P_G\) be the free cyclic operad generated by one operation \(a_w\) of arity \(\deg(w)\) for each vertex \(w\in V_G\), together with closure. Pairing the ports of \(a_w\) according to the edges of \(G\) evaluates to a closed history \(h_G\in\mathcal P_G(\varnothing)\).

**Proof.** Take a spanning tree of \(G\), join its vertices recursively along tree edges, then close the remaining paired ports in any order; the closure axioms make the result independent of that order. ∎

Thus every finite graph topology—line, cycle, star, complete bipartite, high diameter or low diameter—is admitted. Nothing in the axioms forces a dimension, homogeneity, metric, curvature or bounded degree. This is a **negative** result: geometry is supplied by the choice of generators and pairings, not derived from composition alone.

### Proposition 4 (objects in the two-port sector: finite groups are empty, finite non-groups are not)

Let \(A\) be the two-port monoid of a port algebra.

1. If \(A\) is a group, it has no sustaining object: \(a\cdot b=a\) or \(b\cdot a=a\) implies \(b=u\).
2. If \(A\) is a finite monoid that is not a group, it has a sustaining object.
3. The free monogenic monoid \(A=\{a^n:n\ge 0\}\) has no sustaining object.
4. In a commutative idempotent monoid (a semilattice), every non-unit idempotent is sustaining and products of sustaining objects are sustaining.

**Proof.** (1) Right/left cancellation in a group. (2) Choose a non-unit \(x\in A\). The powers \(x,x^2,\dots\) are eventually periodic and contain a non-identity idempotent \(e\): choose a multiple \(k\) of the period with \(x^k=x^{2k}\); then \(e=x^k\ne u\) and \(e^2=e\), so \(e\cdot e=e\). (3) \(a^n\cdot a^m=a^{n+m}\ne a^n\) for every non-unit \(a^m\), \(m\ge 1\). (4) Immediate from \(e^2=e\) and commutativity. ∎

So **objects can fail** even while the world is rich in information: take \(A\) to be a finite group with at least two elements, define \(v_{\varnothing}\) by recording the group element obtained by closing a two-port word, and set other valuations constant. Contextual equivalence distinguishes group elements through multiplication, but no non-unit element fixes another by multiplication. Conversely, a semilattice has many sustaining objects.

### Proposition 5 (event count and spacetime relations are presentation-relative)

In a port algebra with \(e^2=e\), the closed history obtained by closing \(e\) and the closed history obtained by joining two copies of \(e\) and closing are equal. A one-vertex presentation and a two-vertex presentation therefore present the same element. Consequently event number, causal order and space-like relation are not functions of \(\mathcal P(\varnothing)\) alone; they belong to a chosen presentation.

This is not a defect of the definitions but the main structural warning: unless a canonical presentation or an invariant across all presentations is proved, claims about emergent events or geometry are claims about a representation.

## 4. Prior art checked

- Getzler–Kapranov introduced cyclic operads and proved the exchangeable-output characterization (Definition (2.1), Theorem (2.2), pp. 6–9) and that cyclic operads have an underlying associative \(P(1)\) with involution (Theorem (2.2), p. 6); `Ass` and `UAs` are cyclic (Proposition (2.4), pp. 6–7). These are the standard source for rootless composition.
- Obradović gives the entries-only axioms used here: Definition 3.2, p. 12, and Lemma 3.3, p. 12 (commutativity, parallel/sequential associativity, unitality), and proves equivalence with exchangeable-output cyclic operads. Her constant-free restriction is dropped in the present proposal.
- Modular operads add contraction and loops to cyclic operads [GK-M]; the closure maps in §1.2 are a deliberately minimal fragment, not a new modular-operad theorem.
- Benini–Schenkel–Woike construct a colored operad from an *orthogonal category* whose objects include the spacetimes of interest; causal disjointness is supplied as an orthogonality relation and encoded in the operad [BSW, §1 and §3, Definition 2.1]. Spacetime geometry is an input there, not a derived time/space split. This is the closest operadic neighbor found; it does not present the RPA presentation-relative spacetime dichotomy.
- Bounded web searches for "operad causal histories", "operad causal set spacetime", "cyclic operad concurrency" and "operadic spacetime emergence" found no established theorem deriving causal order or spacetime from cyclic/port composition. Absence from searches is not a novelty proof; the cyclic-operad definitions and the graph/Hamiltonian facts are standard or elementary, and only the synthesis is offered as a candidate framework.

## 5. Hidden assumptions and limitations

1. **Global algebra.** \(\mathcal P\) is still a supplied global set of all possible operations. Locality is in the composition law, not in the existence of a global ambient species. A genuinely local theory would replace \(\mathcal P\) by a sheaf/colored operad of local algebras.
2. **Linear ports.** Each port is used exactly once; no sharing, duplication or erasure unless an explicit higher-arity generator supplies it. This makes fan-out a resource and rules out arbitrary DAG sharing.
3. **Composition is tree/graph gluing.** Relations identify terms, but the primitive expression shape is generated by joins and pair closures; hypergraph or non-binary interactions are not primitive unless coded as operations.
4. **Closure is extra.** Without closure there are no closed histories; with closure there are loops, and self-loops block temporalization under the stated definition. This is a substantive axiom, not a consequence of cyclic operads alone.
5. **No intrinsic direction.** All observations evaluate undirected expressions. Any arrow of time requires a boundary polarization, an irreversible intermediate variable, or a chosen orientation of a presentation.
6. **Space is orientation-relative.** Only interaction disconnectedness is invariant across orientations; the space-like relation is a feature of a temporalized presentation.
7. **Information is valuation-relative.** Ports alone do not carry information. The choice of outcome maps \(v_Y\) is an observer/environment assumption; without it all profiles collapse.
8. **Objects are thin.** Fixed points of non-unit right/left multiplication are a minimal algebraic analogue of self-maintenance. They do not capture replacement, boundary repair, reproduction or function under all environments; those require additional contexts and are only sketched above.
9. **No quantum, probabilistic, resource-cost or continuum structure.** The framework is Set-valued, qualitative and finite-presentation based. No claim about Lorentz geometry, quantum amplitudes, gravity or physical selection is made.
10. **Graph presentations are syntax.** The present algebra does not enforce a canonical factorization; representation-dependence is explicit and should not be mistaken for an emergent physical geometry.

## 6. What would falsify or redirect the framework

- **Expressiveness failure.** A computational phenomenon held to be primitive—unbounded fan-out from a single port without a split event, hypergraph sharing, or feedback that cannot be encoded by closure—cannot be represented without adding hidden events or changing the operad. This would force a move to props, polycategories or a richer category.
- **Intrinsic-order counterexample.** A port algebra and observation family from which a unique causal orientation or a non-trivial metric is recoverable independently of presentation would refute the claim that time/space are only presentation-relative here. The Hamiltonian and reversal results delimit where such a claim could still arise.
- **Sustained-object counterexample.** A world in which an obvious persistent object exists but fails every non-unit right/left fixed-point criterion (or where a finite group should count as sustaining) would show the object definition is too narrow.
- **Non-vacuity failure.** If the closure coherence plus unit laws forced all closed histories to collapse to one outcome or all two-port operations to equal the unit, the model would be useless. The free monogenic model, the finite-group model and the \(K_{2,4}\) realization show non-vacuity.
- **Observer obstruction.** If every observer must itself be a sub-port-algebra with internal memory, the external valuation family in §1.3 is an idealization; embedding the observer could change contextual equivalence and must be tested next.

## 7. Open problems

1. Prove a normal-form theorem for the free closed port algebra, so that graph presentations are unique up to the stated equivalences; then the \(K_{2,4}\) and self-loop obstructions become intrinsic to elements rather than presentations.
2. Formulate the observer itself as a connected sub-port-algebra and define relative contextual equivalence without an external valuation family.
3. Add a notion of resource cost (size, arity, closure count) and characterize when a closed history can be generated by bounded-arity operations.
4. Determine whether there is a canonical quotient of the closure axioms under which wire loops are a unit and no vacuum degeneracies remain.
5. Compare with a topos/locale alternative in which opens/frames, rather than ports, are primitive; the present RPA is a composition/algebra lane, and an independent logic lane should test whether its space-like/space-failure verdicts are artifacts of undirected gluing.

## References

- [GK] E. Getzler and M. M. Kapranov, "Cyclic operads and cyclic homology", 1995. PDF: https://bpb-us-e1.wpmucdn.com/sites.northwestern.edu/dist/c/2278/files/2019/08/cyclic.pdf (Definition (2.1), Theorem (2.2), Proposition (2.4), pp. 6–9).
- [O] J. Obradović, "Monoid-like definitions of cyclic operads", Theory and Applications of Categories 32 (2017), no. 12, 396–436; arXiv:1607.02438v2. https://arxiv.org/abs/1607.02438 (Definition 3.2 and Lemma 3.3, p. 12; equivalence Theorem 3.22).
- [GK-M] E. Getzler and M. M. Kapranov, "Modular operads", arXiv:dg-ga/9408003. https://arxiv.org/abs/dg-ga/9408003
- [BSW] M. Benini, A. Schenkel and L. Woike, "Operads for algebraic quantum field theory", Communications in Contemporary Mathematics 23(2), 2050007 (2021); arXiv:1709.08657v3. https://arxiv.org/abs/1709.08657 (Definition 2.1; §1 and §3).
