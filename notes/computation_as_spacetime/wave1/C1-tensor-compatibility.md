# C1 — Tensor compatibility: contraction, rank, and asymptotic spectra

*Program C1 · Wave 1 · independent angle. No prior internal dialectic or round notes consulted.*

## 0. Orientation record (per `DIRECTION.md`)

- **Conceptual question.** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? C1 approaches this through one mathematical lens: local computational relationships as constraints on shared degrees of freedom ("ports"), and global compatibility as contraction.
- **Alternative explanations / competing formulations / assumptions.** Four formulations are distinguished: (i) relational / constraint-satisfaction semantics over a commutative semiring; (ii) linear-algebraic (quantum) tensor semantics; (iii) sheaf-theoretic gluing and cohomological obstruction; (iv) asymptotic-spectrum semantics. The only background structure assumed is a supplied finite set of ports and scopes (a hypergraph). No spacetime, global clock, foliation, metric, dimension, graph topology, ordering, or global state space is assumed. Causal orientation is added only where explicitly stated.
- **What counts as advance, boundary, failure.** Advance: a representation-independent account of which local relations admit global compatible sections, and what resources any realization must spend. Boundary: explicit obstructions (separator rank, cohomological class, contextuality, non-polyhedral entropy, rank-decomposition non-identifiability). Failure: mistaking a supplied port factorization or supplied tiling geometry for derived fabric structure, or replacing the conceptual question by counts of theorems/monotones.
- **Avoiding false progress.** The report does not define "generativity" by any single scalar. All rank/spectral quantities are presented as invariant *profiles* relative to a declared representation, not as progress measures.
- **Unresolved / redirecting.** Whether compatibility geometry can be made intrinsic under arbitrary local recoding and coarse-graining; completeness of local-to-global obstructions; whether asymptotic spectra of general networks are computable or separating; how an intrinsic causal orientation arises.

## 1. Scope and layers

Following `DIRECTION.md` and the Program charter, keep three layers separate:

1. **Observable behaviour / interventions** — which boundary assignments are possible, and what happens under local pinning/replacement;
2. **Causal realization** — an oriented dependency/composition structure relating local relationships;
3. **Mathematical representation** — a tensor network over a chosen port factorization, or a relation over a chosen semiring, or a sheaf on a scope poset.

The constructions below live in layer 3 and are used to state questions about layers 1–2. In particular, a tensor-product factorization of ports, a bond dimension, and an entanglement entropy are **representation-relative**; only quantities invariant under the declared class of local changes should be read as candidate fabric invariants.

## 2. Definitions: compatibility tensors and networks without presupposed spacetime

Let \(\mathcal P\) be a set of **ports** (distinguishable degrees of freedom). Attach to each port \(p\) a finite set \(X_p\) (relational case) or a finite-dimensional vector space \(V_p\) over a field \(\mathbb F\) (linear case).

**Definition 2.1 (Local computational relationship).** A *scope* is a finite nonempty subset \(e\subseteq\mathcal P\). A local relationship on \(e\) is a relation \(R_e\subseteq\prod_{p\in e}X_p\); its *characteristic tensor* is
\[
T_e=\sum_{x_e\in R_e}\ \bigotimes_{p\in e} e_{x_p}\ \in\ \bigotimes_{p\in e}\mathbb F^{X_p}.
\]
More generally, allowing weights in a commutative semiring \(S\), \(T_e\in S^{\prod_{p\in e}X_p}\). The values at a port are its possible local "states"; the tensor at a scope encodes which tuples of incident states the local relationship permits (or how they are weighted).

**Definition 2.2 (Compatibility network).** A *compatibility network* is
\[
N=(\mathcal P,\mathcal E,\{T_e\}_{e\in\mathcal E}),
\]
where \(\mathcal E\) is a set of scopes (each port belongs to finitely many scopes) and \(T_e\) is a local tensor on \(e\). The *incidence hypergraph* has vertices \(\mathcal P\) and hyperedges \(\mathcal E\); no order, geometry, or metric is part of the datum. A port in exactly one scope is a *boundary port*; write \(\partial N\) for the set of boundary ports. A network with \(\partial N=\varnothing\) is *closed*.

**Definition 2.3 (Global compatibility tensor / relation).** Fix a commutative semiring \(S\) (e.g. the Boolean semiring \(\mathbb B=\{0,1\}\) with \(\vee,\wedge\), or a field). Write \(x_{\mathrm{int}}=x_{\mathcal P\setminus\partial N}\). The *global compatibility tensor* is \(\Gamma_S(N)\in S^{\prod_{p\in\partial N}X_p}\) with
\[
\Gamma_S(N)(x_{\partial N})
= \sum_{x_{\mathrm{int}}\in\prod_{p\notin\partial N}X_p}\ \prod_{e\in\mathcal E} T_e(x_{e}),
\tag{2.1}
\]
where \(x_e\) denotes the restriction of the global assignment to \(e\). In the field case, (2.1) is precisely the usual contraction of a tensor network; in the Boolean case it is the quantifier formula \(\bigvee_{x_{\mathrm{int}}}\bigwedge_e T_e(x_e)\). Its support
\[
\mathcal G(N):=\{x_{\partial N}:\Gamma_{\mathbb B}(N)(x_{\partial N})=1\}
\]
is the set of *globally compatible boundary assignments* (the *global sections* of the constraint system). We call \(N\) *globally coherent* if \(\mathcal G(N)\neq\varnothing\) (for closed \(N\), if \(\Gamma(N)\neq 0\)).

*Remark 2.4 (unification).* Over \(S=\mathbb B\), \(\mathcal G(N)\) is the solution set of a constraint satisfaction problem (CSP); the full \(\mathbb N\)- or \(\mathbb R\)-valued contraction counts weighted solutions / gives a partition function; over \(S=\mathbb C\) with tensors representing linear maps it is a quantum amplitude tensor network. This is the standard CSP–tensor-network correspondence used computationally by Kourtis (2019) and Liu et al. (2024). No claim of a new formalism is made: the point here is to make the *no-spacetime* reading explicit and to attach invariants.

**Definition 2.5 (Adding causal orientation — a specialization, not a theorem).** A symmetric compatibility network (2.2) has no intrinsic temporal or causal order: contraction is commutative. To model causal dependence, declare some ports *directed*: a port may be an output of one scope and an input of another, and local tensors are then interpreted as multilinear maps or channels rather than symmetric constraints. The *causal order* of an oriented network is the reachability preorder on scopes in the resulting directed incidence structure. Under this specialization, "past/future" is derived from directed dependency, not supplied. The symmetric theory is retained as the undirected compatibility layer; confusion between the two is a category error (compatibility is not causation).

**Definition 2.6 (Intervention, conditioning, observer).** Fixing boundary values, cutting a port, or replacing a local tensor \(T_e\mapsto T'_e\) is an *intervention* within \(N\). For a *subnetwork* \(O\subseteq N\) (an observer), contract all scopes outside \(O\) onto the ports shared with \(O\); the result is the *reduced tensor* seen by \(O\). This gives a formal version of the charter's distinction: events in the contracted complement remain part of the fabric \(N\), but are inaccessible to \(O\). Two global realizations are *observationally equivalent for \(O\)* if they induce the same reduced tensor on \(O\)'s boundary. (For vector spaces, this is the partial-trace/contraction map; its representation-dependence must be kept explicit.)

## 3. Global assignment varieties and local-to-global structure

**Definition 3.1 (Assignment variety / fiber product).** In the linear case, suppose each scope \(e\) carries polynomial equations \(f_{e,1}=\cdots=0\) in the variables \(\{x_p:p\in e\}\), defining \(\mathcal V_e\). Then the global assignment variety is
\[
\mathcal V(N)=\bigcap_{e\in\mathcal E}\pi_e^{-1}(\mathcal V_e)
= \bigl\{(x_p)_{p\in\mathcal P}:\ \forall e,\ x_e\in\mathcal V_e\bigr\},
\]
the fiber product of the local varieties over the shared port coordinates. Questions about \(\mathcal G(N)\) are questions about points of \(\mathcal V(N)\) over a chosen boundary. For tensors, the analogous "variety of realizability" is the set of tensors of bounded rank (or bounded network bond dimension), discussed in §4.

**Proposition 3.2 (Separator rank obstruction).** Let \(N\) be partitioned into two groups of scopes \(A,B\) with shared ports \(S\), and write \(\partial_A,\partial_B\) for the remaining boundary ports of each group. Then
\[
\Gamma(N)_{x_{\partial_A},x_{\partial_B}}
=\sum_{s\in\prod_{p\in S}X_p} P_{x_{\partial_A},s}\,Q_{s,x_{\partial_B}},
\tag{3.1}
\]
where \(P\) and \(Q\) are the contractions of the two groups. Hence, over a field, the flattening
\[
\mathrm{rank}_{\mathbb F}\bigl(\Gamma(N)_{\partial_A\mid\partial_B}\bigr)
\le \prod_{p\in S}|X_p|.
\tag{3.2}
\]
In particular, if a network realization has a separator of port dimensions \(D_p\), any cut through it satisfies \(\mathrm{rank}\le\prod_{p\in S}D_p\); a cut of rank \(r\) requires \(\prod_{p\in S}D_p\ge r\). Over the Boolean semiring, (3.1) says \(\mathcal G(N)\) is covered by at most \(\prod_{p\in S}|X_p|\) product rectangles indexed by \(s\); the Boolean rectangle-covering number is the corresponding obstruction.

*Proof.* Reshape (2.1) by grouping the summation indices into \(s\) and the remaining internal indices into \(P,Q\); (3.1) is matrix multiplication and (3.2) follows from \(\operatorname{rank}(PQ)\le\min(\operatorname{rank}P,\operatorname{rank}Q)\). \(\square\)

*Interpretation.* Rank across a cut is a **lower bound on shared capacity** across that cut in *every* realization whose scopes meet only through \(S\). It is an obstruction, not a characterization: a network may fail to attain its min-cut rank (lower bounds from different cuts need not be simultaneously tight), and Wigderson–Zuiddam's spectrum interval \([\tilde Q,\tilde R]\) shows the full asymptotic story is not captured by one cut (see §5).

**Proposition 3.3 (Exactness on acyclic scope hypergraphs).** If the scope hypergraph has a *join tree* (is \(\alpha\)-acyclic), then a family of local relations is globally compatible if and only if every pair is consistent on its overlap; equivalently, every pairwise-consistent database instance over an acyclic scheme is globally consistent. Conversely, this pairwise-to-global property for all instances characterizes acyclicity. In the probabilistic marginal language, on trees/junction trees the global marginal polytope \(\mathcal M\) equals the local-consistency polytope \(\mathcal L\); on loopy graphs generally \(\mathcal M\subsetneq\mathcal L\), and points of \(\mathcal L\setminus\mathcal M\) are "pseudo-marginals" with no joint realization.

*Sources / status.* The acyclicity equivalence is the Beeri–Fagin–Maier–Yannakakis (1983) characterization (their abstract/PDF pp. 7–8; verified via posted-PDF excerpt, full text not read before timebox). The marginal-polytope statement is the standard junction-tree theorem presented in Wainwright–Jordan (2008) (M and L definitions; trees \(\mathcal M=\mathcal L\); loopy pseudo-marginals; higher-order clusters exact at treewidth; verified via posted-PDF excerpts pp. 79, 229).

**Proposition 3.4 (Linear completeness and cohomological obstruction).** Suppose all local constraints are affine-linear over a field: \(A_e x|_e=b_e\) for each scope \(e\). Stack all equations into \(Ax=b\), where \(A\) ranges over all ports (including internal ones). Then a global assignment exists iff
\[
y^{\mathsf T}b=0\quad\text{for every }y\in\ker A^{\mathsf T}.
\tag{3.3}
\]
The obstruction space is \(\operatorname{coker}(A)\); its dimension counts independent conservation laws (minimal row dependencies = circuits of the row matroid of \(A\)). For homogeneous constraints \(b=0\), \(x=0\) is always a solution; genuine obstructions require inhomogeneous local data or boundary conditions.

*Proof.* This is the finite-dimensional Fredholm alternative: \(\operatorname{im}A=(\ker A^{\mathsf T})^\perp\). \(\square\)

*Sheaf reading.* Equation (3.3) is the linear-algebraic core of local-to-global obstruction theory: local sections (port values on scopes) glue iff a certain class vanishes. Cellular sheaf cohomology supplies the general machinery on a scope poset/incidence graph (Curry 2014); the contextuality literature (Abramsky–Brandenburger 2011; Abramsky–Mansfield–Barbosa 2012) applies the same pattern to measurement contexts. **Important qualification:** the Čech \(H^1\) obstruction of Abramsky–Mansfield–Barbosa is *sufficient, not necessary* for contextuality (their abstract states this explicitly); thus a vanishing cohomology class does not generally prove global compatibility. Global-section existence, not \(H^1=0\), is the exact criterion.

## 4. Factorization, rank obstructions, and alternative realizations

**Definition 4.1 (Tensor rank, border rank, secant varieties).** For \(T\in V_1\otimes\cdots\otimes V_k\),
\[
R(T)=\min\{r: T=\sum_{i=1}^r v_i^{(1)}\otimes\cdots\otimes v_i^{(k)}\},
\]
the minimum number of product terms ("independent product realizations"); the set \(\{[T]:R(T)\le r\}\) is the \(r\)-th secant variety \(\sigma_r(\mathrm{Seg})\) of the Segre variety of rank-one tensors, and the *border rank* is \(\underline R(T)=\min\{r:[T]\in\sigma_r(\mathrm{Seg})\}\), i.e. the least \(r\) with \(T\) in the closure of rank-\(\le r\) tensors (Landsberg 2012, Ch. 5; Ch. 7 for equations). Asymptotically, \(\tilde R(T)=\lim_n R(T^{\otimes n})^{1/n}\) and the *subrank* \(Q(T)=\max\{s:\langle s\rangle\le T\}\) with \(\tilde Q(T)=\lim_n Q(T^{\otimes n})^{1/n}\) (Christandl–Vrana–Zuiddam 2018, §1.1).

*Compatibility reading.* A rank-1 compatibility tensor factors across every bipartition: its ports are conditionally independent given nothing, so it has no genuinely joint constraint. Rank counts how many product-compatible "routes" are needed to synthesize the global relation; high rank means the global assignment set is not a bounded union of independent product rules. Border rank records limits of such decompositions and can differ from rank: for \(a,b\) linearly independent,
\[
W=a\otimes a\otimes b+a\otimes b\otimes a+b\otimes a\otimes a
\]
has \(R(W)=3\) but \(\underline R(W)\le 2\), since
\[
\frac{(a+t b)^{\otimes 3}-a^{\otimes 3}}{3t}\ \xrightarrow[t\to 0]{}\ W
\]
and each numerator is a sum of two rank-one terms (explicit elementary calculation; border-rank strictness is the standard Segre/secant example, cf. Landsberg 2012).

**Alternative realizations and non-identifiability.** A global compatibility tensor may admit many inequivalent network factorizations. For matrices (\(k=2\)), rank factorization is unique up to \(\mathrm{GL}\) on the inner space; for \(k\ge 3\), uniqueness of rank decompositions fails in general. Kruskal's theorem gives a sufficient condition: if \(T=\sum_{i=1}^r a_i\otimes b_i\otimes c_i\) and \(k_A+k_B+k_C\ge 2r+2\) (where \(k_A\) etc. are the Kruskal ranks of the factor matrices), the decomposition is essentially unique (Kruskal 1977). Outside such conditions, the same global tensor can be realized with different local scopes, bond dimensions, or internal wiring. **Consequence for the inverse problem:** internal locality structure is not determined by global compatibility data; any claimed "necessary" internal geometry must be proved invariant across all factorizations, not read off one convenient network.

**Proposition 4.2 (Tree cut-rank tightness).** For a tree tensor network with one port per edge, the bond dimension on an edge must be at least the Schmidt rank of the global tensor across the bipartition induced by deleting that edge. Conversely, an exact tree tensor network realization exists with bond dimensions equal to those Schmidt ranks (iterated Schmidt decomposition / canonical MPS form), unique up to local isometries. This is the standard Schmidt/MPS canonical-form statement (see Verstraete–Murg–Cirac 2008, review; verified via abstract/metadata and standard textbook form, not re-derived here). It shows that on trees the cut-rank obstruction of Prop. 3.2 is tight for each single cut, but not that a single scalar captures all cuts.

## 5. Asymptotic spectra: the representation-invariant dual of composition

Consider the semiring \(\mathcal T\) of (equivalence classes of) tensors over a field under **direct sum** \(\oplus\) (alternative realizations) and **tensor product** \(\otimes\) (parallel/independent composition), with the **restriction preorder** \(T\succeq T'\) ("\(T\) can realize \(T'\)" by linear maps on the legs). The *asymptotic preorder* is \(a\lesssim b\) iff \(a^{\otimes n}\le b^{\otimes(n+o(n))}\) as \(n\to\infty\) (CVZ 2018, §1.1).

**Definition 5.1 (Spectral point).** A map \(\xi:\mathcal X\to\mathbb R_{\ge 0}\) on a subsemiring \(\mathcal X\subseteq\mathcal T\) is a *spectral point* if it is (a) monotone under restriction, (b) multiplicative under \(\otimes\), (c) additive under \(\oplus\), and (d) normalised so that \(\xi(\langle n\rangle)=n\) on diagonal tensors (CVZ 2018, §1.1).

**Theorem 5.2 (Strassen's spectral theorem; CVZ 2018, Theorem 1.1).** For every semiring \(\mathcal X\subseteq\mathcal T\) there exist a compact space \(\Delta\) and a semiring homomorphism \(\phi:\mathcal X\to C^+(\Delta)\) (nonnegative continuous functions) that separates points, such that
\[
a\lesssim b \iff \phi(a)\le\phi(b)\ \text{pointwise on }\Delta,
\]
and the pair \((\Delta,\phi)\) is essentially unique. Concretely one may take \(\Delta=\{\text{\(\succeq\)-monotone semiring homomorphisms }\mathcal X\to\mathbb R_{\ge 0}\}\).

*Consequences.* The asymptotic spectrum \(\Delta\) is the compact dual of the asymptotic compatibility preorder: knowing \(\Delta\) is equivalent to deciding which local compatibility tensors can be transformed into which at unbounded rate. Spectral points bound asymptotic subrank and rank: \(\tilde Q(a)\le\xi(a)\le\tilde R(a)\), with \(\tilde R(a)=\max_\Delta\xi(a)\) and \(\tilde Q(a)=\min_\Delta\xi(a)\) under the gapped/compactness conditions of Strassen duality (CVZ 2018 §1.1; Wigderson–Zuiddam 2025, §1.3).

**Examples of spectral points.**
- *Gauge points* \(\zeta_{(i)}(f)=\dim V_i\) (CVZ 2018, Example 1.4; Strassen 1988 Eq. 3.10).
- *Flattening ranks* \(T\mapsto\operatorname{rank}(T_S)\) for a bipartition \(S\mid S^c\) (Wigderson–Zuiddam 2025, Definition 12.6 and Lemma 12.7: they lie in the asymptotic spectrum).
- *Support functionals* \(\zeta^\theta\) for oblique tensors (Strassen 1991; CVZ 2018 §1.1).
- *Quantum functionals* over \(\mathbb C\): \(F_\theta(t)=2^{E_\theta(t)}\), where \(\theta\) is a probability distribution on \(\{1,\dots,k\}\) and
\[
E_\theta(t)=\sup_{g_i\in\mathrm{GL}(\mathbb C^{n_i})}\ \sum_{i=1}^k\theta(i)\,H\!\left(\operatorname{Tr}_i\,(g_1,\dots,g_k)\!\cdot t\right),
\]
with \(H\) the von Neumann entropy and \(\operatorname{Tr}_i\) a partial trace of the transformed tensor read as a pure state. CVZ prove these are **universal spectral points** (spectral points over all complex tensors), resolving a problem open for over 30 years (CVZ 2018, abstract and §1.1). They connect the asymptotic spectrum to the **quantum marginal problem** and the **entanglement polytope** \(\Delta_t\) of single-system marginal spectra over the orbit closure (CVZ 2018 §1.1).

**Theorem 5.3 (Wigderson–Zuiddam 2025, Chapter 12).** In the graph-tensor framework — graph \(G=(V,E)\), edge weights \(n\in\mathbb N^E\), and
\[
T_{G,n}=\sum_{i\in\prod_{e\in E}[n_e]}\ \bigotimes_{v\in V}\ \bigotimes_{e\ni v} f^i_e\ \in\ \bigotimes_{v\in V}W_v,\qquad
W_v=\bigotimes_{e\ni v}\mathbb F^{n_e}
\]
(Definition 12.1) — the following hold over a sufficiently large field:
1. **Compression theorem** (Theorem 12.17): if \(T_{G,n}\le S\oplus U\) with the \(w\)-flattening rank of \(S\) below \(\prod_{e\in E(w)}(n_e-m_e+1)\), then \(T_{G,m}\le U\).
2. **Flattening ranks are anchors** (Theorems 12.20–12.21).
3. **Connectedness** (Theorem 12.22): for every graph \(G\) with at least one edge, the asymptotic spectrum \(X(T_{G,2})\subseteq[1,\infty)\) is connected, hence equal to the closed interval \([\tilde Q(T_{G,2}),\tilde R(T_{G,2})]\).
4. **Log-star-convexity** (Theorem 12.23): the asymptotic spectrum is log-star-convex with respect to the \(w\)-flattening rank for every non-isolated \(w\in V\).

*Scope note (Observation 5.4).* EPR graph tensors plus the restriction preorder absorb arbitrary local tensors at vertices: applying linear maps \(A_v:W'_v\to W_v\) to the coarse legs of \(T_{G,n}\) yields exactly the contraction of local tensors \(A_v\) on \(G\). Under \(\otimes\), edge weights multiply (\(T_{G,n}\otimes T_{G,m}\simeq T_{G,nm}\)); hence the semiring generated by the weight vectors \(1+\delta_e\) contains all integer weight vectors. The WZ spectrum theorems therefore cover asymptotic restriction among tensor networks with arbitrary local tensors on a fixed graph, with integer bond dimensions. (This absorption is an elementary observation; the WZ theorems are stated for \(T_{G,n}\) and their restrictions.)

*What this does and does not establish.* It gives a genuine compact dual of asymptotic network composition, with flattening ranks as explicit spectral points and connectivity/log-star-convexity as structural theorems. It does **not** compute the spectrum for general \(G\), nor prove that flattening ranks exhaust it, nor that asymptotic rank equals the maximum flattening rank. WZ explicitly note that a single cut rank need not capture the whole asymptotic behavior (see also CVZ 2018: quantum functionals are not known to exhaust the spectrum of complex 3-tensors). Any causal-fabric use must respect this incompleteness.

## 6. Boundary results and counterexamples (where local-to-global fails)

1. **Cyclic constraints / contextuality.** On cyclic scope hypergraphs, pairwise consistency need not imply global consistency (Beeri et al. 1983 converse). In the sheaf formulation, non-locality and contextuality correspond *exactly* to absence of a global section (Abramsky–Brandenburger 2011). The Čech \(H^1\) class gives a computable witness, but its nonvanishing is only sufficient, not necessary, for contextuality (Abramsky–Mansfield–Barbosa 2012); e.g. PR boxes, GHZ, Peres–Mermin square, and the 18-vector 4D Kochen–Specker set carry nonzero obstructions.
2. **Pseudo-marginals.** For loopy graphical models, \(\mathcal M(G)\subsetneq\mathcal L(G)\): there are locally consistent marginal tables with no joint distribution (Wainwright–Jordan 2008). This is an explicit infinite family of local-to-global counterexamples.
3. **Compatibility hypergraphs.** Acín–Fritz–Leverrier–Sainz (2015) model contextuality scenarios as hypergraphs (vertices: outcomes; hyperedges: compatible measurement sets), with classical, quantum, and general probabilistic models and links to graph invariants (including Shannon capacity and the theta body). This is a non-tensor-network combinatorial compatibility geometry; it shows that compatibility structure need not come from a Hilbert-space tensor factorization.
4. **Non-polyhedral entropy region.** Zhang–Yeung (1997) gave a non-Shannon conditional inequality for four variables; Matúš (2007) proved that for \(n\ge 4\) the closure of the Shannon entropy region is *not polyhedral* (infinitely many independent linear information inequalities). Hence the space of compatible local information profiles is not finitely axiomatizable by linear inequalities. (This concerns entropy vectors of random variables; the tensor analogue is the entanglement polytope, which in CVZ's setting is a polytope. The contrast is itself instructive: not every compatibility geometry is polytopal.)
5. **Quantum marginal compatibility.** Klyachko (2004) gives a complete solution of the quantum marginal problem — existence of a global state with given local reduced density matrices/spectra — by linear inequalities from representation theory of the symmetric group. For \(\ge 3\) parties, local marginals do not determine the global state (dimension count for 3 qubits: 14 real parameters for a pure state up to phase vs 9 for the three one-body marginals), so alternative global realizations with identical local data exist; the marginal problem is the exact compatibility theory (see also Schilling 2014, 2015).
6. **Non-identifiability of rank factorization.** Beyond Kruskal's uniqueness regime (Kruskal 1977), a global tensor's product decomposition is not unique; rank and border rank can differ (e.g. the \(W\) tensor above). Thus neither internal scope structure nor "which subsystem carries the constraint" is identifiable from global compatibility alone.
7. **Computational hardness of global compatibility.** Exact contraction of PEPS is #P-complete in the worst case (Schuch–Wolf–Verstraete–Cirac 2007), while a quantum circuit with \(T\) gates whose underlying graph has treewidth \(d\) can be simulated by contraction in \(T^{O(1)}\exp[O(d)]\) time (Markov–Shi 2008). Hence global coherence may exist while being inaccessible/computationally intractable; small separators make global compatibility tractable but cap cut rank by Prop. 3.2. This is a genuine resource tradeoff, not a defect of one algorithm.
8. **Supplied geometry in holographic tensor networks.** Perfect tensors are defined locally (Pastawski et al. 2015, Definition 2: a \(2n\)-index tensor is perfect if every bipartition with \(|A|\le|A^c|\) gives a map proportional to an isometry \(A\to A^c\)). In the pentagon tiling on a hyperbolic tessellation, the network is an isometry from bulk logical legs to boundary physical legs (Theorem 1 of Pastawski et al. 2015), with an exact RT-like cut formula (their §4.1). This is an exact local-to-global construction, but **the hyperbolic tiling is supplied**, not derived from compatibility; perfectness alone does not force geometry. Likewise MERA's scale direction is read from a supplied hierarchical graph (Vidal 2005/2007; Swingle 2009/2012). Recovering distance from mutual information (Cao–Carroll–Michalakis 2016/2017) adds substantial extra assumptions. Under `DIRECTION.md`, these are representation models, not derivations of physical spacetime.

## 7. Causal-fabric interpretation (interpretive; clearly separated from results)

The following reading is a proposal, not a theorem.

- **Coherent computation** = a nonempty global section \(\mathcal G(N)\), i.e. local computational relationships that can be jointly satisfied. Acyclic scope structures make local coherence sufficient (Prop. 3.3); cyclic contextuality/no-global-section patterns are obstructions to coherence.
- **Extended computation** = non-factorizability across cuts. A global relation that factors as a product across a partition has no extended correlation; high separator flattening rank (Prop. 3.2) certifies that any realization must carry shared degrees of freedom across that separator. Extended structure is thus measured by a *profile* of separator ranks, not one number.
- **Causal orientation** (Def. 2.5) is an extra structure on ports/scopes, not furnished by symmetric contraction. Any "time" or "direction" in a tensor-network picture is either supplied by directed legs/channels or by a chosen graph layering (as in MERA); it is not emergent merely from compatibility.
- **Observer and accessibility.** Contracting the complement of an observer subnetwork yields the observer's reduced tensor (Def. 2.6); events remain in the fabric though their indices are summed out. Observational equivalence is equality of reduced tensors. This matches the charter's distinction between existence in the complete fabric and accessibility, without a global state or external time.
- **Generativity (proposal).** "Generative" should not be a single scalar. A minimal proposal: a fabric family is generative if the closure of its local compatibility tensors under composition (\(\otimes\), \(\oplus\), restriction, gluing/replacement) produces tensors with unbounded asymptotic rank/subrank and a nontrivial asymptotic spectrum separating inequivalent relations. The asymptotic spectrum of §5 is the natural invariant space for this; its incompleteness (Theorem 5.3 open scope) means generativity cannot currently be decided by any known finite list of invariants.
- **What is representation-invariant?** Within a fixed tensor model: restriction preorder, rank/border rank/asymptotic rank, flattening ranks, spectral points, support of \(\Gamma(N)\), separator rank lower bounds, cohomological obstruction class, acyclicity. Representation-relative: the port factorization, chosen semiring/field, bond dimensions, entropy of marginals, and the graph or tiling on which the network is drawn. A fully intrinsic fabric theory would need an equivalence notion under arbitrary local recoding and coarse-graining, which is not established here.
- **Answer to the central question (provisional).** For coherent, extended, generative computation, a fabric must at least possess: (i) enough shared degrees of freedom across every separator to support the required global compatibility rank (Prop. 3.2), without making global compatibility computationally/operationally inaccessible (hardness results); (ii) a composition closed under local replacement with persistent nonempty global sections; (iii) an orientation or dependency structure if causal order is required (Def. 2.5), since symmetric compatibility alone does not provide it; (iv) freedom from local-to-global obstructions when local coherence is the only available mode of control (acyclicity or vanishing obstruction). None of (i)–(iv) singles out a spacetime dimension or metric; all are compatible with low-dimensional and non-geometric fabrics alike.

## 8. Open problems / next targets

1. **Characterize the asymptotic spectrum of general network tensors**, beyond log-star-convexity; decide whether flattening ranks exhaust it; test WZ's spectrum on non-graph local tensors and hypergraphs (not only graphs \(G\)).
2. **Complete local-to-global criteria for relational/finite-valued networks**: when is a cohomological or rank obstruction complete? How do sheaf cohomology, CSP width, and marginal-polytope relaxations relate under semiring change?
3. **Intrinsic compatibility geometry**: define equivalence of networks under arbitrary port recoding/coarse-graining; find invariants that survive recoding (rank profiles? spectra? matroid/polymatroid profiles?).
4. **Directed/asymmetric compatibility**: a tensor/categorical theory of *causal* networks (channels, process theories) with the same asymptotic/rank invariants, and a comparison with the symmetric theory.
5. **Generativity without a scalar**: formalize closure under composition and local intervention such that static persistence and endless noise are both excluded; connect to the semiring/spectrum framework.
6. **Finite evidence vs infinite families**: combine non-polyhedral entropy results with tensor spectra to determine which compatibility constraints admit finite certificates at all.

## 9. Evidence and verification status

Read in full (governing documents): `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`.

Read substantially in the primary text before the timebox:
- Christandl–Vrana–Zuiddam, arXiv:1709.07851 (HTML: §1.1–1.2, Theorem 1.1, quantum functional definition).
- Pastawski–Yoshida–Harlow–Preskill, arXiv:1503.06237 (HTML: Definitions 1–4, Theorem 1, §4.1).
- Wigderson–Zuiddam, *Asymptotic Spectra* PDF (Chapter 12: Definitions 12.1, 12.6, Lemma 12.7, Theorems 12.17, 12.20–12.23, Corollary 12.25; references for Strassen CVZ).
- Strassen bibliographic data checked against the Wigderson–Zuiddam reference list (pp. 126–133) and search metadata.

Verified from author-written abstracts / arXiv records (not full text read):
- Markov–Shi (quant-ph/0511069), Klyachko (quant-ph/0409113), Abramsky–Brandenburger (1102.0264), Abramsky–Mansfield–Barbosa (1111.3620), Acín–Fritz–Leverrier–Sainz (1212.4084), Kourtis (1805.00475), Liu et al. (2501.00227), Schilling (1404.1085), Swingle (0905.1317, 1209.3304), Cao–Carroll–Michalakis (1606.08444).

Verified only via search excerpts of the posted primary PDF (full text not read before timebox — flagged as lower confidence):
- Wainwright–Jordan (2008), marginal/local-consistency polytopes and junction-tree theorem (posted PDF pp. 79, 229).
- Beeri–Fagin–Maier–Yannakakis (1983), acyclicity ⇔ pairwise-consistent implies globally consistent (posted PDF pp. 7–8).
- Landsberg (2012), secant-variety/border-rank setup (intro PDF p. 12; Chs. 5, 7).
- Schuch et al. (2007) #P-completeness claim (search summary of PRL/arXiv abstract).
- Zhang–Yeung (1997), Matúš (2007), Kruskal (1977), Curry (2014): bibliographic/statement-level search results only.

**Novelty.** No novelty is claimed for any component. CSP-as-tensor-network, acyclic join consistency, sheaf contextuality, tensor rank/border rank/secant varieties, Strassen's asymptotic spectrum, quantum functionals, and asymptotic spectra of tensor networks are all established in the cited literature. The only candidate contributions of C1 are (a) the explicit "no-spacetime" packaging via Definitions 2.1–2.6 and Propositions 3.2–3.4, (b) the systematic separation of representation-invariant vs representation-relative compatibility invariants, and (c) the provisional causal-fabric interpretation in §7. These are synthesis/interpretation, not mathematical novelty.

## References

1. V. Strassen, *The asymptotic spectrum of tensors and the exponent of matrix multiplication*, FOCS 1986, pp. 49–54.
2. V. Strassen, *Relative bilinear complexity and matrix multiplication*, J. Reine Angew. Math. 375/376 (1987), 406–443.
3. V. Strassen, *The asymptotic spectrum of tensors*, J. Reine Angew. Math. 384 (1988), 102–152. DOI: 10.1515/crll.1988.384.102.
4. V. Strassen, *Degeneration and complexity of bilinear maps: some asymptotic spectra*, J. Reine Angew. Math. 413 (1991), 127–180.
5. V. Strassen, *Rank and optimal computation of generic tensors*, Linear Algebra Appl. 52–53 (1983), 645–685. DOI: 10.1016/0024-3795(83)80041-X.
6. M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic spectrum of tensors*, STOC 2018; J. Amer. Math. Soc. 36(1) (2023), 31–79; arXiv:1709.07851. DOI: 10.1090/jams/996.
7. M. Christandl, P. Vrana, J. Zuiddam, *Asymptotic tensor rank of graph tensors: beyond matrix multiplication*, Comput. Complexity 28(1) (2019), 57–111.
8. A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory, applications and extensions*, Bull. Amer. Math. Soc. (2025), 199–331; PDF: https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf (Chapter 12, pp. 112–124).
9. S. Abramsky, A. Brandenburger, *The sheaf-theoretic structure of non-locality and contextuality*, New J. Phys. 13 (2011), 113036; arXiv:1102.0264. DOI: 10.1088/1367-2630/13/11/113036.
10. S. Abramsky, S. Mansfield, R. S. Barbosa, *The cohomology of non-locality and contextuality*, EPTCS 95 (2012), 1–14; arXiv:1111.3620. DOI: 10.4204/EPTCS.95.1.
11. A. Acín, T. Fritz, A. Leverrier, A. B. Sainz, *A combinatorial approach to nonlocality and contextuality*, Comm. Math. Phys. 334(2) (2015), 533–628; arXiv:1212.4084. DOI: 10.1007/s00220-014-2260-1.
12. J. Curry, *Sheaves, cosheaves and applications*, arXiv:1303.3255 (2014).
13. M. J. Wainwright, M. I. Jordan, *Graphical models, exponential families, and variational inference*, Found. Trends Mach. Learn. 1(1–2) (2008), 1–305.
14. C. Beeri, R. Fagin, D. Maier, M. Yannakakis, *On the desirability of acyclic database schemes*, J. ACM 30(3) (1983), 479–513. DOI: 10.1145/2402.322389.
15. A. Klyachko, *Quantum marginal problem and representations of the symmetric group*, arXiv:quant-ph/0409113 (2004).
16. C. Schilling, *The quantum marginal problem*, arXiv:1404.1085 (2014); *Quantum marginal problem and its physical relevance*, arXiv:1507.00299 (2015).
17. Z. Zhang, R. W. Yeung, *A non-Shannon-type conditional inequality of information quantities*, IEEE Trans. Inf. Theory 43(6) (1997), 1982–1986. DOI: 10.1109/18.641561.
18. F. Matúš, *Infinitely many information inequalities*, Proc. IEEE ISIT 2007.
19. J. B. Kruskal, *Three-way arrays: rank and uniqueness of trilinear decompositions, with application to arithmetic complexity and statistics*, Linear Algebra Appl. 18(2) (1977), 95–138. DOI: 10.1016/0024-3795(77)90069-6.
20. J. M. Landsberg, *Tensors: Geometry and Applications*, AMS Graduate Studies in Mathematics 128 (2012), Chs. 5, 7.
21. S. Markov, Y. Shi, *Simulating quantum computation by contracting tensor networks*, SIAM J. Comput. 38(3) (2008), 963–981; arXiv:quant-ph/0511069. DOI: 10.1137/050644756.
22. N. Schuch, M. M. Wolf, F. Verstraete, J. I. Cirac, *Computational complexity of projected entangled pair states*, Phys. Rev. Lett. 98 (2007), 140506; arXiv:quant-ph/0611050. DOI: 10.1103/PhysRevLett.98.140506.
23. F. Pastawski, B. Yoshida, D. Harlow, J. Preskill, *Holographic quantum error-correcting codes: toy models for the bulk/boundary correspondence*, JHEP 06 (2015), 149; arXiv:1503.06237. DOI: 10.1007/JHEP06(2015)149.
24. G. Vidal, *Entanglement renormalization*, arXiv:cond-mat/0512165; Phys. Rev. Lett. 99 (2007), 220405.
25. B. Swingle, *Entanglement renormalization and holography*, arXiv:0905.1317; Phys. Rev. D 86 (2012), 065007; *Constructing holographic spacetimes using entanglement renormalization*, arXiv:1209.3304.
26. C. Cao, S. M. Carroll, S. Michalakis, *Space from Hilbert space: recovering geometry from bulk entanglement*, arXiv:1606.08444; Phys. Rev. D 95 (2017), 024031. DOI: 10.1103/PhysRevD.95.024031.
27. F. Verstraete, V. Murg, J. I. Cirac, *Matrix product states, projected entangled pair states, and variational renormalization group methods for quantum spin systems*, Adv. Phys. 57(2) (2008), 143–224; arXiv:0907.2796. DOI: 10.1080/14789940801912366.
28. S. Kourtis, *Fast counting with tensor networks*, SciPost Phys. 7 (2019), 060; arXiv:1805.00475. DOI: 10.21468/SciPostPhys.7.5.060.
29. J.-G. Liu et al., *Programming guide for solving constraint satisfaction problems with tensor networks*, arXiv:2501.00227 (2024).
