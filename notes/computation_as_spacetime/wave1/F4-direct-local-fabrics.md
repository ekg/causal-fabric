# F4 — Direct Local Fabrics: Constraints, Causal Order, and Realized Dependence

*Program F4 report, wave 1. Assigned angle: construct universes directly from local relationships/constraints without first generating a synchronously layered cellular automaton (CA).*

## 0. Orientation record (required by `DIRECTION.md`)

1. **Conceptual question addressed.** `DIRECTION.md` asks what properties a causal fabric must possess for sustained, generative computation, and insists on separating observable behaviour/interventions, causal realization, and geometric or other representation. This report asks the F4 specialization: if a universe is specified directly by local relationships/constraints rather than by a global clock and synchronous update, what is the minimal formal object, what distinguishes its syntactic dependency structure from effective computational dependence and actual realized correlations, and how does such an object compare with a causal order?

2. **Alternative explanations, competing formulations, assumptions.** The main alternatives compared are: (i) *constraint-first* fabrics — a hypergraph of local relations with global sections, no direction; (ii) *order-first* fabrics — locally finite partial orders (causal sets) or event structures with enabling/conflict, no state relations; (iii) *event-first local fabrics* — an event structure carrying local transition relations (the construction advocated here); (iv) *CA-first* spacetime — a synchronous layered CA whose spacetime is then encoded as a 2D shift of finite type (SFT), treated as a special case and control; (v) *operational/quantum alternatives* — process matrices and causaloids with non-fixed or indefinite causal order (boundary comparisons only). Assumptions in the base construction: classical finite local state spaces, finite constraint arity, locally finite causal past, no supplied global time/foliation, no supplied metric or spatial lattice. Probabilistic and quantum lifts are noted as open extensions, not assumed.

3. **What counts as conceptual advance, boundary result, or failure.** An advance would be an exact definition of a direct-local fabric with separate syntactic/effective/realized layers, an invariant (e.g., determinacy closure) that is presentation-independent, and a theorem connecting local resources/extensibility to causal factorization or computational capacity. A boundary result is an exact finite or infinite construction where one candidate condition (syntactic degree, local consistency, entropy/capacity, pairwise correlation, causal order) is provably insufficient or non-identifiable. A failure would be concluding "computation exists" from existence of a global constraint solution, or importing a fixed foliation/graph geometry into the definition. Section 8 states candidate requirements and their limits, not necessity over all conceivable fabrics.

4. **Avoiding surrogate metrics.** This stage does not count theorems, examples, solver certificates, or audit checklists as progress. The examples below are included only because each separates a specific layer or refutes a specific sufficiency claim. Static entropy or number of global sections is explicitly rejected as a single scalar for generativity (Section 6–8).

5. **Unresolved and possible redirection.** Unresolved: whether the causal order/factorization condition can be derived from local constraints plus an intrinsic extension/intervention condition rather than imposed; how to exclude a single global hidden common cause ("seed") with enough state to simulate any finite solution space; how to define interventions and an input/output interface intrinsically (Program G); and how the classical analysis lifts to probabilistic/quantum fabrics. If later work shows that a centralized seed is always admissible under the stated resource bounds, the F4 program must strengthen its bounded-resource or autonomy assumptions rather than claim causal locality alone yields distributed computation.

## 1. The object: undirected local fabrics and their sections

**Definition 1 (Local constraint fabric).** A *local constraint fabric* is a tuple
\[
F=(V,(A_v)_{v\in V},E,(R_e)_{e\in E}),
\]
where $V$ is a set of sites/events, each $A_v$ is a nonempty (in the base case finite) local state space, $E$ is a family of finite nonempty subsets of $V$, and $R_e\subseteq \prod_{v\in e} A_v$ is a local constraint. It has no order, no layers, and no global state space by construction. The **global section set** is
\[
\Gamma(F)=\{x\in \prod_{v\in V}A_v : x|_e\in R_e\ \text{for all }e\in E\}.
\]
For $S\subseteq V$, the **realized marginals** are $\Omega_F(S)=\pi_S(\Gamma(F))$. An infinite fabric is locally finite if every site lies in finitely many constraints of bounded size and every bounded region meets finitely many constraints.

This is the relational/probabilistic form studied in database theory and sheaf contextuality: a global section is a joint assignment whose projections match the local constraints (Beeri–Fagin–Maier–Yannakakis 1983, Theorem 3.4; Abramsky–Brandenburger 2011, §3; Atserias–Kolaitis 2020, Theorem 4). Pairwise consistency of the local relations is necessary but not sufficient for $\Gamma(F)\neq\varnothing$ unless the hypergraph is acyclic (Section 4).

**Definition 2 (Syntactic dependency).** The **syntactic dependency structure** of $F$ is its incidence structure: the hypergraph $(V,E)$, or the primal graph $G_{\rm syn}(F)$ with an edge $\{u,v\}$ whenever $u,v\in e$ for some $e\in E$. It records which sites are mentioned together in a constraint. It records neither direction nor whether the mention has any effect.

**Definition 3 (Effective determination and closure).** For $S,T\subseteq V$, say $S$ **determines** $T$, written $S\Rightarrow_F T$, if
\[
x,y\in\Gamma(F)\ \text{and}\ x|_S=y|_S \implies x|_T=y|_T .
\]
Define the **determinacy closure**
\[
\operatorname{cl}_F(S)=\{v\in V : S\Rightarrow_F\{v\}\}.
\]
Then $\operatorname{cl}_F$ is a closure operator on $V$: extensive ($v\in S\Rightarrow S\Rightarrow v$), monotone, and idempotent. Idempotence follows from transitivity of determination: if $S\Rightarrow T$ and $T\Rightarrow U$, then $S\Rightarrow U$; hence $D(D(S))\subseteq D(S)$, while $S\subseteq D(S)$ and monotonicity give the reverse inclusion. This is the database functional-dependency closure (cf. Beeri et al. 1983, §2 and §7; Armstrong's axioms cited there).

Two degeneracies must be flagged. First, if $|\Gamma(F)|=1$ (a frozen universe), every determination holds vacuously and $\operatorname{cl}_F(\varnothing)=V$; this carries zero information. Second, a variable may be constant on $\Gamma(F)$ even when other variables vary. Say $S$ **essentially determines** $v$ if $S\Rightarrow_F\{v\}$ and $v$ is nonconstant on $\Gamma(F)$; equivalently, under a chosen ensemble $p$ on $\Gamma(F)$, $H_p(v\mid S)=0$ and $H_p(v)>0$.

**Definition 4 (Intervention response / relevance).** For disjoint $S,T$ and $s\in\Omega_F(S)$, let $\Omega_F(T\mid S=s)=\{t:\exists x\in\Gamma(F),\ x|_S=s,\ x|_T=t\}$. Say $S$ is **$T$-relevant** if $s\mapsto\Omega_F(T\mid S=s)$ is nonconstant over the image of $\pi_S$. This is the static analogue of intervening by restricting to $S=s$ and re-solving. Nonconstancy is a property of the joint projection $\Omega_F(S\cup T)$; it does **not** orient $S\to T$ versus $T\to S$. For example, a bijective functional dependence yields nonconstant fibers in both directions. Direction requires additional structure (event enabling, autonomous mechanisms, or an intervention semantics; Pearl 2000, Ch. 3; Spirtes–Glymour–Scheines 2000).

**Definition 5 (Three realized levels).** It is useful to distinguish:
- **modal support** $\Gamma(F)$: all global sections admitted by the specification;
- **ensemble** $p$ on $\Gamma(F)$: a weighting used for probabilistic correlations;
- **actual section** $\omega\in\Gamma(F)$: the one history realized in a particular universe.

A single realized $\omega$ shows values, not counterfactual dependence. "Effective dependence" is a property of $\Gamma(F)$ (or of an ensemble plus interventions); "realized correlation" in the statistical sense requires an ensemble or repeated/intervened realizations. An embedded observer with access to one section cannot read off $\operatorname{cl}_F$ without counterfactual variation (Program G).

## 2. Exact examples separating the layers

### 2.1 A vacuous syntactic edge

Let $R_e=A_u\times A_v\subseteq A_u\times A_v$. Then $G_{\rm syn}$ contains $\{u,v\}$, but $\Gamma(F)$ is the full product on $\{u,v\}$; neither variable determines the other, and $u$ is not $v$-relevant. Syntactic incidence can be added at will and is not evidence of computation. The same point appears in a CA rule whose declared scope includes a neighbor that the rule ignores (Section 2.5).

### 2.2 A frozen 1D SFT with a dead-end local patch

Let $V=\mathbb Z$, $A=\{0,1\}$, and let $E$ contain all adjacent pairs with forbidden blocks $\{00,10\}$ (so $F$ is a 1D shift of finite type). Any $0$ in a bi-infinite global section would have a predecessor in $\{0,1\}$, producing $00$ or $10$; hence no $0$ occurs and
\[
\Gamma(F)=\{1^{\mathbb Z}\}.
\]
Thus $\Gamma(F)$ is a singleton (no distinctions, no capacity). Moreover the finite word "$0$" contains no forbidden block, so it is locally admissible, yet it is not a factor of any global section: a local patch with no global extension. This is a minimal counterexample to "locally allowed finite patch $\Rightarrow$ extendable" even in 1D. For contrast, forbidding only $11$ gives the golden-mean SFT with positive topological entropy $\log\varphi$; it has unbounded capacity, but as a static constraint it still supplies no event structure, direction, or computation.

### 2.3 XOR cycle: low syntactic degree, complete effective determination, global frustration

Let $V=\mathbb Z_n$, $A_v=\{0,1\}$, and for each $i$ impose the binary constraint $x_i\oplus x_{i+1}=b_i$ (indices mod $n$). Summing all constraints mod 2 gives the solvability condition $\bigoplus_i b_i=0$. If $\bigoplus_i b_i=1$, no global section exists, although every proper subcollection of constraints (a path) is satisfiable and the pairwise projections of the edge relations are full: this is a pairwise-consistent, globally inconsistent cycle. It is the parity form of the Tseitin/cycle counterexample used by Atserias–Kolaitis (2020, proof of Theorem 3, Case 2, arXiv pp. 29–30) and is the classical core of a Popescu–Rohrlich-type compatibility obstruction (their §1 notes the 4-cycle case is the PR box support).

If all $b_i=0$, then $\Gamma(F)=\{0^n,1^n\}$. Now:
- syntactic primal graph: the cycle $C_n$, degree $2$;
- effective determination: for every $i$, $\{x_i\}\Rightarrow_F V$, so $\operatorname{cl}_F(\{x_i\})=V$; pairwise (indeed all-to-all) perfect determination;
- realized ensemble (uniform on two sections): all variables carry one shared bit; every pair is perfectly correlated.

The primal cycle is a **compatibility cycle, not a causal cycle**. The same $\Gamma(F)$ is realized by many acyclic causal local fabrics: a single common cause broadcasting to all sites, a chain $x_1\to x_2\to\cdots\to x_n$, or a branching fork. Conditioning on a suitable intermediate variable screens one side from the other in the chain realization. Thus (i) the syntactic cycle does not identify a causal order; (ii) if one *identifies* the primal graph with causal order, one gets a directed causal cycle, which is an illegitimate identification; and (iii) the determinacy closure alone is compatible with multiple causal orders.

### 2.4 A genuine 3-ary relation: pairwise independence with higher-order determination

Let $V=\{x,y,z\}$, one hyperedge $e=V$, and
\[
R_{\rm even}=\{000,011,101,110\}.
\]
Then:
- syntactic: one 3-edge, primal graph $K_3$;
- effective: any two variables determine the third ($\{x,y\}\Rightarrow z$, etc.), no single variable determines another, and quadratic closure has rank 2 (in matroid language, the three variables form a rank-2 circuit);
- realized ensemble (uniform on the 4 sections): every pair is uniform on $\{0,1\}^2$, hence pairwise independent, while the 3-way parity is perfectly determined.

No conjunction of binary constraints on these three variables yields $R_{\rm even}$, because each pairwise projection is full; the third-order constraint is essential arity 3. This is also the classical GHZ-type support structure used in sheaf contextuality, where nonlocality/contextuality is an obstruction to a global section (Abramsky–Brandenburger 2011, §6 and Theorem 8.1). It shows that *realized pairwise correlations* can vanish while *effective higher-order determination* is maximal.

### 2.5 A CA spacetime encoded directly as a 2D local fabric

Let $A$ be finite and $f:A^3\to A$ a CA local rule. Take $V=\mathbb Z_t\times\mathbb Z_x$ and, for each site, the 4-ary constraint
\[
x_{(t+1,x)}=f\bigl(x_{(t,x-1)},x_{(t,x)},x_{(t,x+1)}\bigr).
\]
Global sections are spacetime histories. No row $t=\text{const}$ is primitive in the constraint; rows are a foliation one may choose. The directed edges from $(t,x-1),(t,x),(t,x+1)$ to $(t+1,x)$ generate a locally finite causal order (a light-cone partial order), and the constraint can equally be read as an event-first causal local fabric (Section 3).

If $f(a,b,c)=b$, the syntactic constraint still mentions $(t,x-1)$ and $(t,x+1)$ (if written in the full 4-ary form), but the effective rule depends only on $(t,x)$. The syntactic grid has horizontal edges; effective dependence is vertical. If the initial row is fixed, one realized section is singled out; if all initial rows are admitted, $\Gamma(F)$ is the full set of histories and has positive capacity. For $t\ge 0$, restriction to the row $t=0$ is a bijection from $\Gamma(F)$ to all initial configurations: the row is a *complete deterministic boundary*. For $t\in\mathbb Z$, this fails when $f$ is not surjective; only initial rows with an infinite backward history extend. Thus the "synchronous CA" picture is a special case with a chosen complete deterministic boundary, not the general direct-local construction.

### 2.6 Event structures: causal order without a global layer

Winskel's general event structure is $(E,\mathrm{Con},\vdash)$: $E$ is a set of events, $\mathrm{Con}\subseteq \operatorname{Fin}(E)$ a nonempty consistency predicate closed under subsets, and $\vdash\subseteq \mathrm{Con}\times E$ an enabling relation, monotone in the consistent set (Winskel 1987, Definition 1.1.1, p. 326). A **configuration** is a set $X\subseteq E$ that is consistent (every finite subset in $\mathrm{Con}$) and secured: every $e\in X$ has a finite enabling chain from $\varnothing$ within $X$ (Definition 1.1.2, p. 327). Examples in the primary text include a ticking clock (Example 1.1.4), nondeterministic conflict (1.1.5), true concurrency (1.1.6), and a parallel switch where an event $b$ is enabled by either of two events (1.1.7, pp. 327–328). The parallel switch shows why a single global causal partial order is not general enough: causal predecessors of an event can depend on the configuration.

Stability (Definition 1.2.1, p. 331) is the axiom ensuring that within any configuration an event has an essentially unique minimal enabling; for stable event structures there is a **configuration-local** causal dependency order $\le_x$ on each configuration $x$ (Definition 1.2.5, p. 332), which need not be the restriction of a global order on events. Prime event structures with a global causal partial order and binary conflict are the better-known special case; general event structures retain disjunctive causation and multi-way conflict. Event structures are closely related to Petri nets and occurrence nets (Nielsen–Plotkin–Winskel 1981).

### 2.7 Symmetric support and causal non-identifiability; quantum boundary

Let $\Gamma=\{000,111\}$ on three variables with the uniform ensemble. Every variable determines every other; the support is invariant under all permutations, so every variable is a possible "cause," common cause, or effect. Causal discovery from conditional independences faces Markov equivalence and, in general, unfaithfulness: extra cancellations can hide a true edge (Spirtes–Glymour–Scheines 2000). Here no causal direction is identifiable from $\Gamma$ or $p$.

A stronger operational boundary is the process-matrix framework: local quantum operations are combined without assuming a pre-defined global causal order, and some valid process matrices yield correlations that violate causal inequalities satisfied by every mixture of fixed orders (Oreshkov–Costa–Brukner 2012, arXiv:1105.4464, abstract; *Nature Communications* 3:1092). Hardy's causaloid framework similarly formulates probabilistic theories without a fixed background causal structure via physical compression, but is explicitly a framework/research program rather than a completed theory (Hardy 2007, arXiv:gr-qc/0608043, abstract). These do not invalidate classical F4 constructions; they mark a boundary: a globally realizable correlation structure need not admit a definite causal order once the local operational theory is non-classical.

## 3. Causal orders versus constraint networks

| Aspect | Causal order / event structure | Constraint network |
|---|---|---|
| Primitive data | a partial order (causal set), or enabling + conflict (event structure) | variable domains + local relations on hyperedges |
| Direction | asymmetric precedence or enabling; histories are downsets/configurations | symmetric compatibility; hyperedges are unoriented |
| What is generated | causal past/future, possible histories, conflicts | global sections $\Gamma(F)$ and their projections |
| Local-to-global issue | extension of partial histories; deadlock; local finiteness | pairwise consistency vs global consistency; α-acyclicity/join tree |
| Failure modes | causal cycles, deadlock, nontermination, unbounded past | frustration/contextuality, dead-end patches, undecidable tiling, frozen solution |
| Typical examples | Lamport happened-before; causal set; Winskel event structure | XOR cycle; $K_4$ 3-coloring; Wang tiling; 2D SFT |
| What it does not determine | effective dependence if local rules are trivial | causal direction and order |

Several precise distinctions follow.

1. **Lamport's "possible causal affect" is already a syntactic/order notion.** Lamport defines $a\to b$ as the smallest relation containing process order, message send/receive, and transitivity, and states that $a\to b$ means "it is possible for event $a$ to causally affect event $b$" (1978, pp. 559–560). This is a structural enabling/communication order; it does not assert that a particular value at $a$ changes the realized value at $b$. Two events are concurrent when neither precedes the other. A message that carries no information still contributes a syntactic causal edge; a shared correlation with no message path contributes none.

2. **Acyclicity of a constraint hypergraph is not acyclicity of a causal graph.** Beeri–Fagin–Maier–Yannakakis (1983, Theorem 3.4, p. 488) prove the equivalence of twelve conditions for a hypergraph, including: acyclicity, existence of a join tree, the running-intersection property, and the semantic condition that every pairwise-consistent database is globally consistent. This is a statement about tractable gluing of local relations, not about temporal order. A cyclic constraint hypergraph can be globally consistent (equality around a cycle) or globally inconsistent (odd parity cycle); a directed acyclic causal graph has no bearing on either. Conversely, a causal DAG can have cyclic primal constraint structure if local rules couple several parents.

3. **Constraint networks do not supply direction.** A static constraint network defines a symmetric relation among variables. Direction can be introduced by (i) an event enabling/occurrence structure (Winskel), (ii) a structural causal model with autonomous mechanisms and an intervention semantics replacing equations (Pearl 2000; Spirtes et al. 2000), or (iii) an operational local theory whose composition rules are asymmetric (process matrices). Without such an addition, "computation" is only a relation between chosen boundary variables, and the choice of boundary is not intrinsic (Section 7).

4. **Event structures generalize causal orders.** In a stable event structure the causal order is configuration-local (Winskel 1987, Definition 1.2.5); disjunctive enabling and conflict are primitive. Thus even a single global partial order is a specialization, not the general case of a causally organized fabric.

## 4. Direct event-first construction (without a synchronous CA)

**Definition 6 (Causal local fabric).** Let $\mathcal E=(E,\mathrm{Con},\vdash)$ be an event structure. Assign to each event $e\in E$ a finite state space $A_e$. For each enabling pair $(X,e)$ with $X\vdash e$, assign a local relation
\[
R_{X,e}\subseteq A_e\times \prod_{x\in X}A_x .
\]
A **history** is a pair $(C,a)$ where $C$ is a configuration of $\mathcal E$ and $a:C\to \bigcup_e A_e$ assigns $a(e)\in A_e$, such that every $e\in C$ has some enabling $X\subseteq C$ with $X\vdash e$ and $a|_{X\cup\{e\}}\in R_{X,e}$. A **global history** is a history whose configuration is maximal (or, when $E$ is itself consistent and secured, $C=E$). The **causal order** is the enabling/configuration order; no global time coordinate or layer index occurs in the definition.

When $\mathcal E$ is stable, each event has a unique minimal enabling inside a configuration, so the local rule attached to an event is unambiguous. When $\mathcal E$ is a partial order with finite principal downsets and $\mathrm{Con}$ all finite subsets, histories are downward-closed subsets; if in addition each event has a finite immediate predecessor set $\mathrm{Pred}(e)$ and a relation $R_e\subseteq A_e\times\prod_{p\in\mathrm{Pred}(e)}A_p$, we obtain the simpler **causal constraint system** $(\mathcal E,\{R_e\})$. The 2D CA spacetime of §2.5 is the special case where the event order is generated by $(t,x-1),(t,x),(t,x+1)<(t+1,x)$ and every event has the same local rule $f$.

**Why this is not merely a constraint network.** The enabling/configuration layer supplies direction, conflict, and the distinction between a history and a global section. It is possible to forget this layer and take the union of all local relations as a constraint network; the result loses which events can coexist and which precedence relations generated the dependencies. Conversely, a constraint network can be "causally presented" only by choosing an event structure and factorizing the constraints through finite local rules. That factorization is a substantive condition, not an automatic reformatting.

**Causal locality condition (to test, not assume).** For a causal local fabric, every factor at event $e$ is scoped within $e$ and its causal predecessors; no factor directly couples two incomparable events unless they share a common causal descendant at which the factor is localized. The probabilistic analogue is the causal Markov condition (conditional independence of non-descendants given parents; d-separation), with faithfulness as an additional, non-automatic assumption (Pearl 2000; Spirtes et al. 2000). In constraint terms, one should test whether the observed determinacy/intervention structure factors through a causal order; if not, the fabric is either globally constrained, fine-tuned, or causally non-identifiable.

**Centralization caveat.** Bounded arity and acyclicity alone do not exclude a centralized explanation: given any finite $\Gamma$, a single root event with state space $\Gamma$ and local "broadcast the appropriate coordinate" rules realizes every section, causally and acyclically. Excluding this hidden common cause/seed requires additional assumptions — uniformly bounded local state independent of system size, restrictions on globally correlated initial conditions, or observer/interface limits — and remains an open problem shared with Program H. F4 should not claim that local arity by itself forces distributed computation.

## 5. Invariants

The following are proposed as presentation-independent or explicitly structural invariants of direct local fabrics. None alone is sufficient for generative computation.

1. **Global section set $\Gamma(F)$** (existence, cardinality, topological entropy / growth rate of allowed patches). $\Gamma=\varnothing$: no universe. $|\Gamma|=1$: frozen universe; vacuous determinacy. Positive entropy: capacity, but not yet computation (golden-mean SFT).
2. **Marginal/context family $\{\Omega_F(S)\}_{S\subseteq V}$** and compatibility. Its failure to glue is the obstruction to a global section (Abramsky–Brandenburger 2011, §3 and Theorem 8.1; Beeri et al. 1983, Theorem 3.4; Atserias–Kolaitis 2020, Theorem 4).
3. **Determinacy closure $\operatorname{cl}_F$** (Definition 3): a closure operator; its closed sets form a Moore family. For a linear fabric over a field, if $\Omega\subseteq\mathbb F^n$ is a linear subspace, $S\Rightarrow_F v$ iff the coordinate functional $v$ lies in the span of the coordinate functionals in $S$; equivalently, $\operatorname{cl}_F$ is the closure operator of the linear matroid represented by the coordinate projections on $\Omega$ (cf. Oxley 2011, Ch. 1). The rank function $r(S)=\dim \pi_S(\Gamma)$ and its circuits are then invariants of effective dependence. This links F4 to the matroid/tensor-complexity direction (Program C).
4. **Essentiality / entropy**: nontrivial determination $H(v\mid S)=0$ with $H(v)>0$; mutual information and higher-order correlations for an ensemble; conditional determination $S\Rightarrow T\mid C$ (within each $C$-fiber). This filters the vacuous $|\Gamma|=1$ case.
5. **Intervention/relevance profiles** (Definition 4): the family of fibers $\Omega_F(T\mid S=s)$. Symmetric; cannot orient causality, but detects functional dependence and screening behavior.
6. **Syntactic parameters**: maximum arity, primal-graph degree, treewidth, α-acyclicity/running-intersection property, join-tree existence. These govern whether pairwise consistency suffices globally and the complexity of local propagation (Beeri et al. 1983; Atserias–Kolaitis 2020; Feder–Vardi 1998 for CSP complexity). They are **not** measures of effective dependence.
7. **Extension/amalgamation property**: every finite locally consistent partial assignment (or partial history) extends to a global section/history. Stronger than nonemptiness; fails in the 1D SFT of §2.2 and in the $K_4$ example below. For 2D Wang tilings, the completion problem for a finite partial tiling is undecidable (Robinson 1971, p. 182).
8. **Causal/order invariants** (event-first): number and structure of configurations, conflict degree, causal depth/height, width/antichains, local finiteness (finite principal downsets), maximality/branching of histories.
9. **Deterministic boundary / Cauchy slice**: a set $S\subseteq V$ such that the restriction map $\Gamma(F)\to \prod_{v\in S}A_v$ is injective (unique extension of a boundary condition) or bijective onto the image; *complete* if onto the full product. A row of a forward-deterministic CA with $t\ge 0$ is complete; for non-surjective rules and $t\in\mathbb Z$ it is not. This is the formal content of "a synchronous foliation" and is additional structure in a general local fabric.
10. **Decidability/complexity invariants**: for finite constraint networks, satisfiability is NP-complete in general (e.g., 3-coloring); for 1D SFTs existence is decidable via cycles in a de Bruijn graph; for 2D SFTs existence is undecidable and aperiodic tile sets exist (Berger 1966; Robinson 1971, pp. 177–182). For fully asynchronous fault-tolerant consensus, FLP gives an impossibility (Section 7).

## 6. Failure modes and boundary results

- **F1. Empty global sections / frustration.** Odd-parity cycle (§2.3), K4 3-coloring (§6 below), unsat CSP. Locally satisfiable constraints may have no global model.
- **F2. Local consistency without global consistency (contextuality).** Pairwise-consistent relations with no global section; minimum cyclic cases and the parity/Tseitin construction are characterized by hypergraph acyclicity (Beeri et al. 1983, Theorem 3.4; Atserias–Kolaitis 2020, Theorem 4 and pp. 29–30). In the sheaf setting this is precisely contextuality/nonlocality as obstruction to a global section (Abramsky–Brandenburger 2011, §2.5, §3, Theorem 8.1).
- **F3. Dead-end local patches.** A finite patch can satisfy every local constraint yet extend to no global section (the word "$0$" in the SFT forbidding $00,10$). In 2D this becomes undecidable in general (Wang completion problem; Robinson 1971, p. 182).
- **F4. Frozen unique section.** $|\Gamma|=1$: all variables constant; $\operatorname{cl}_F(\varnothing)=V$; every implication holds vacuously; no distinctions, no generativity. The SFT forbidding $00,10$ is an exact example.
- **F5. Vacuous syntactic dependence.** Redundant factors, ignored variables, constraints that are cylinders; syntactic scope $\neq$ effective scope. The CA rule $f(a,b,c)=b$ written with full 4-ary scope is a clean instance.
- **F6. Nonlocal effective dependence with low syntactic degree, and causal non-identifiability.** XOR cycle with zero parity: degree 2 syntactically, complete determinacy effectively; the same $\Gamma$ admits common-cause, chain, and fork causal fabrics; the primal cycle cannot be read as a causal cycle.
- **F7. Pairwise independence hiding higher-order determination.** Even-parity relation: zero pairwise correlation, any two determine the third; symmetric support $\{000,111\}$ prevents causal orientation.
- **F8. Missing intrinsic interface/foliation.** A static local fabric specifies $\Gamma$ but not inputs, outputs, interventions, or a preferred slice. Unless a deterministic boundary, event structure, or observer boundary is supplied, the "computation realized" is representation-dependent. This is the main limitation of constraint-first fabrics for F4.
- **F9. Unbounded arity/centralized constraint.** A single global relation can encode any $\Gamma$; locality is then decorative. Bounded arity plus acyclic causal presentation still allows a single root seed (Section 4). Bounded-resource and no-global-seed assumptions are needed to avoid trivialization.
- **F10. Asynchronous coordination impossibility (boundary for robustness).** FLP: in a completely asynchronous system with reliable message delivery, no deterministic consensus protocol is totally correct in spite of one unannounced crash; the model has no synchronized clocks and no failure detection (Fischer–Lynch–Paterson 1985, model p. 375, Theorem 1 p. 377). This does not prevent all computation in asynchronous fabrics, but it shows that coherent global agreement cannot be assumed from local asynchronous interactions alone; extra synchrony, randomization, or failure-model assumptions are required.
- **F11. Undecidability/aperiodicity.** Wang tiling existence is undecidable (Berger 1966; Robinson 1971, pp. 177–182), and aperiodic tile sets exist. A local constraint specification can therefore have no effective procedure for deciding whether its universe exists, and static local rules can force nonperiodic global structure without any supplied clock.
- **F12. Quantum/indefinite-order boundary.** Process matrices admit correlations with no definite causal order (Oreshkov et al. 2012); causaloids reformulate non-fixed causal structure (Hardy 2007). These are operational frameworks beyond the classical constraint-network setting; they caution against asserting that every admissible correlation structure must possess a unique causal order.
- **F13. Geometry caution.** A bounded-valence graph extracted from a Poisson sprinkling cannot be chosen Lorentz-equivariantly; Bombelli–Henson–Sorkin (2006) prove an obstruction to measurable Lorentz-equivariant direction assignment, with the finite-valency corollary following. One must not silently identify a short-range local constraint graph with intrinsic spacetime geometry.

### K4 3-coloring: an exact local-to-global failure

Take $V=\{1,2,3,4\}$, $A_v=\{0,1,2\}$, and binary constraints $x_i\ne x_j$ for all pairs. Every three-vertex subset is a triangle and is 3-colorable; the local relations $R_T$ (proper 3-colorings of the triangle $T$) project onto any shared pair as $\{(a,b):a\ne b\}$, so the four triple-relations are pairwise consistent. Yet no assignment colors $K_4$ with three colors. This is a family of local sections on contexts with no global section, a bounded-width/local-propagation failure (3-consistency does not decide 3-coloring; 3-coloring is NP-complete). It also demonstrates that the constraint hypergraph of four triples is not acyclic, consistent with Beeri et al. (1983, Theorem 3.4).

## 7. What properties are needed? Candidate requirements, with limits

Within the direct-local program, the following are candidate requirements for coherent, extended, generative computation. They are proposed as load-bearing hypotheses and boundary conditions, not as a proven necessity theorem over all fabrics.

- **R1 (Existence and non-degeneracy).** $\Gamma(F)\neq\varnothing$ and not a singleton; enough variation to carry distinctions. For extended generativity, one wants an unbounded family of sections/histories or unbounded causal depth, not merely a finite static set. R1 fails in F1/F4; positive entropy alone is not sufficient (golden-mean SFT has capacity but no event structure or computation).
- **R2 (Coherence without dead ends).** Either the local constraint hypergraph is α-acyclic/join-tree so local consistency glues globally (Beeri et al. 1983; Atserias–Kolaitis 2020), or global sections are taken as primitive and the system exhibits an extension/amalgamation property: every finite locally consistent partial history extends. Dead-end patches and $K_4$ show that nonemptiness plus local consistency is too weak. Note: α-acyclicity is sufficient but not necessary for a *particular* fabric to be globally consistent; it is necessary for the *uniform guarantee* over all pairwise-consistent families.
- **R3 (Causal occurrence structure).** Computation should be carried by an event structure or causal local fabric — enabling/conflict plus local relations attached to events and their causal past — rather than a single global constraint. This supplies direction and history without a global clock; stability may be needed for unique local enabling. Event structures show that even a single global partial order may be too restrictive (configuration-local causality).
- **R4 (Causal compatibility of effective dependence).** Determinacy/intervention dependencies between incomparable events should be mediated by causal structure (common past or chains), not by a direct global constraint. Test via causal factorization/Markov screening; failure is F6/F7-type acausal correlation or non-identifiability. However, causal compatibility alone does not rule out a single hidden common cause/seed (Section 4).
- **R5 (Bounded local resources).** Finite local state spaces, bounded arity, finite immediate past / local finiteness (causal sets make local finiteness primitive; Bombelli et al. 1987; Surya 2019, abstract). Without R5, any relation can be one global constraint. But bounded arity alone is insufficient (centralized seed); one needs a uniform bound or autonomy/no-global-seed condition, still unresolved.
- **R6 (Intrinsic interface/intervention).** To speak of a computation rather than a static modal correlation structure, the fabric needs an intrinsic notion of boundary/input or local choice: a complete deterministic boundary (Cauchy slice), repeated enabling events, or an embedded observer's intervention interface. Without it, input/output relations depend on an arbitrary choice of variables. This is the F4 interface problem; it connects directly to Program G and to the inverse problem H.
- **R7 (Robust coherence).** If "coherent extended" includes maintaining global agreement under faults, additional assumptions beyond pure asynchrony are needed (FLP). This is a conditional requirement on fault-tolerant versions of the program, not a claim that all computation requires consensus.
- **R8 (Open-ended generativity).** Generativity should be tested structurally (unbounded causal depth, new events/configurations, recombination, repair) and through multiple invariants (capacity, extension, causal width, determinacy rank, effective light cones), not a single scalar. Whether static SFT capacity plus an event interpretation is enough for open-ended generativity is unresolved.

A useful next theorem would characterize a class of bounded-arity causal local fabrics satisfying R2–R5 for which effective determinacy necessarily factors through the causal order, or construct an exact asynchronous universal fabric without any layer index and prove its invariants. A useful boundary theorem would show that relaxing any of R1–R6 admits a trivializing construction (empty, frozen, centralized, acausal, or representation-dependent).

## 8. Status, evidence, and what remains unresolved

**Evidence status.** Primary texts read in this pass: Lamport 1978; Winskel 1987; Beeri–Fagin–Maier–Yannakakis 1983; Atserias–Kolaitis 2020; Abramsky–Brandenburger 2011 (HTML, §§2–3 and abstract/intro); Robinson 1971; Fischer–Lynch–Paterson 1985. Abstracts read: Surya 2019; Oreshkov–Costa–Brukner 2012; Hardy 2007. Bibliographic verification only (not full text read): Vorob'ev 1962; Berger 1966; Bombelli–Lee–Meyer–Sorkin 1987; Nielsen–Plotkin–Winskel 1981; Feder–Vardi 1998; Bombelli–Henson–Sorkin 2006. Background standard texts not fully read in this pass: Pearl 2000; Spirtes–Glymour–Scheines 2000; Oxley 2011. The finite examples (§2.1–2.4, $K_4$) and the SFT/CA constructions (§2.2, §2.5) are hand-verifiable; no code or Lean formalization was run.

**Residual risks.**
- The candidate requirements in Section 7 are not proved necessary over all admissible fabrics; they are constraints within the direct-local construction, each supported by examples but not by a classification theorem.
- The hidden-common-cause/centralized-seed problem is not solved; bounded arity plus acyclicity does not exclude it.
- "Effective dependence" via functional determinacy is one choice among possible notions (cf. conditional independence, quantitative information flow, constraints with costs); the report defines it explicitly but does not compare all alternatives axiomatically.
- The passage from one realized section to effective dependence is an inverse/counterfactual problem; no observer-level inference theorem is given.
- Quantum/probabilistic extensions are only flagged through process matrices/causaloids and sheaf contextuality; no quantum local-fabric construction is developed.
- The literature claims about Pearl/Spirtes/Oxley are background and should be primary-checked if used as load-bearing premises in a later stage.

**References (with exact locators).**
1. L. Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," *Communications of the ACM* 21(7):558–565 (1978). Definition of "happened before" p. 559; "possible for event $a$ to causally affect event $b$" p. 560. PDF: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Time-Clocks-and-the-Ordering-of-Events-in-a-Distributed-System.pdf
2. G. Winskel, "Event Structures," in *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer (1987), pp. 325–392. Definition 1.1.1 p. 326; Definition 1.1.2 p. 327; Examples 1.1.4–1.1.7 pp. 327–328; Definition 1.2.1 p. 331; Definition 1.2.5 p. 332. PDF: https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf
3. M. Nielsen, G. Plotkin, G. Winskel, "Petri nets, event structures and domains, Part I," *Theoretical Computer Science* 13(1):85–108 (1981). DOI: 10.1016/0304-3975(81)90112-2.
4. C. Beeri, R. Fagin, D. Maier, M. Yannakakis, "On the Desirability of Acyclic Database Schemes," *Journal of the ACM* 30(3):479–513 (1983). Condition 3.7 pp. 485–486; Theorem 3.4 p. 488. PDF: https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-jacm83a.pdf
5. N. N. Vorob'ev, "Consistent Families of Measures and Their Extensions," *Theory of Probability and Its Applications* 7(2):147–163 (1962); Russian original *Teor. Veroyatnost. i Primenen.* 7(2):153–169. DOI: 10.1137/1107014. Theorem 4.2 as cited in Atserias–Kolaitis (2020), Theorem 5.
6. A. Atserias, P. G. Kolaitis, "Consistency, Acyclicity, and Positive Semirings," arXiv:2009.09488 (2020). Abstract and introduction pp. 1–3; Theorem 3 and its parity/Tseitin proof pp. 29–30; Theorem 4 p. 33; Theorem 5 (recovering Vorob'ev) p. 34. URL: https://arxiv.org/abs/2009.09488
7. S. Abramsky, A. Brandenburger, "The Sheaf-Theoretic Structure of Non-Locality and Contextuality," *New Journal of Physics* 13:113036 (2011); arXiv:1102.0264. §2.5 (empirical models/no-signalling), §3 (global sections), Theorem 8.1, §6 (strong contextuality). URL: https://arxiv.org/abs/1102.0264
8. O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* 3:1092 (2012); arXiv:1105.4464. Abstract read. URL: https://arxiv.org/abs/1105.4464
9. L. Hardy, "Towards quantum gravity: a framework for probabilistic theories with non-fixed causal structure," *Journal of Physics A* 40:3081 (2007); arXiv:gr-qc/0608043. Abstract read. URL: https://arxiv.org/abs/gr-qc/0608043
10. L. Bombelli, J. Lee, D. Meyer, R. D. Sorkin, "Space-time as a causal set," *Physical Review Letters* 59(5):521–524 (1987). DOI: 10.1103/PhysRevLett.59.521. Locally finite partial order; also S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* 22:1 (2019), arXiv:1903.11544 (abstract read). URL: https://arxiv.org/abs/1903.11544
11. R. Berger, *The Undecidability of the Domino Problem*, Memoirs of the American Mathematical Society 66 (1966). DOI: 10.1090/memo/0066.
12. R. M. Robinson, "Undecidability and Nonperiodicity for Tilings of the Plane," *Inventiones Mathematicae* 12:177–209 (1971). Berger undecidability and aperiodic tilings discussed pp. 177–182; completion problem p. 182. PDF: https://lipn.univ-paris13.fr/~fernique/qc/robinson.pdf
13. M. J. Fischer, N. A. Lynch, M. S. Paterson, "Impossibility of Distributed Consensus with One Faulty Process," *Journal of the ACM* 32(2):374–382 (1985). Asynchronous model p. 375; Theorem 1 p. 377. PDF: https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf
14. J. Pearl, *Causality: Models, Reasoning, and Inference*, Cambridge University Press (2000), Ch. 3 (intervention vs conditioning). Background.
15. P. Spirtes, C. Glymour, R. Scheines, *Causation, Prediction, and Search*, 2nd ed., MIT Press (2000) (faithfulness, Markov equivalence). Background.
16. J. Oxley, *Matroid Theory*, 2nd ed., Oxford University Press (2011), Ch. 1 (closure/rank). Background for the linear-fabric matroid observation.
17. M. Feder, M. Y. Vardi, "The Computational Structure of Monotone Monadic SNP and Constraint Satisfaction: A Study through Datalog and Group Theory," *SIAM Journal on Computing* 28(1):57–104 (1998). DOI: 10.1137/S0097539794266766. Background on CSP complexity.
18. L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," arXiv:gr-qc/0605006 (2006). Obstruction to measurable Lorentz-equivariant direction assignment in Poisson sprinklings; finite-valency corollary. URL: https://arxiv.org/abs/gr-qc/0605006
