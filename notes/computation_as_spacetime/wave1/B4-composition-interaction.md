# Wave 1 — B4: Interaction as Composition, Intersection and Transformation of Extended Computational Substructures

*Program B4 note. Prepared after reading `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` in full. No prior dialectic or round notes were consulted.*

## 0. Orientation record (required by `DIRECTION.md`)

1. **Conceptual question.** What must a causal fabric possess for coherent, extended, generative computation to exist? This note isolates one necessary ingredient: when two extended computational substructures (gliders, domains, signals) meet, under what intrinsic conditions is their composition, intersection, or envelope again a coherent substructure, is their interaction local, and which invariants survive?
2. **Alternatives and assumptions.** I model a fabric as a locally finite poset with an explicit family of finite-scope local constraints. Alternatives: a pure poset with no labels (only causal shape), a constraint/hypergraph fabric, event structures with conflict and synchronization, or a labelled causal set. The main assumptions are (i) partial order as the primitive causal relation, (ii) "coherence" chosen as order-convexity plus local constraint satisfaction, (iii) gliders defined only relative to a declared symmetry. No global time, foliation, lattice, or metric is assumed; complete spacetime diagrams of cellular automata are treated as one declared specialization.
3. **What counts as advance / boundary / failure.** Advance: a precise composition operation with proved closure/obstruction theorems and at least one non-trivial positive decomposition theorem. Boundary: examples where local pieces are coherent, compatible, and still do not compose, or where decomposition is non-canonical. Failure: claiming that glider interaction in general is composition of coherent objects; the counterexamples show this is false for generic nonlinear local rules.
4. **Avoiding surrogate progress.** The aim is not theorem count or simulation count. The conceptual payoff sought is a distinction between *conservative* composition (the union is already coherent), *enveloping* composition (the convex hull adds an interaction zone), and *obstructed* composition (no coherent extension exists). Only the last two are genuinely interactive; the examples separate them.
5. **Unresolved.** Coherence is supplied, not derived from a local rule; order-convexity is only one candidate; the positive decomposition theorem (box–ball) is special (integrable, one-dimensional, density < 1/2). Whether a representation-invariant definition of "glider" exists for arbitrary fabrics is open. These findings should push the next objective toward deriving coherent-object predicates from the local constraints rather than postulating them.

---

## 1. Setting and definitions

### 1.1 Causal fabric

A **causal fabric** is a tuple \(\mathcal F=(E,\preceq,\mathcal C)\) where:

- \((E,\preceq)\) is a locally finite partial order (a causal set in the sense of [9]); write \(x\prec y\) for \(x\preceq y\) and \(x\ne y\);
- \(\mathcal C\) is a family of **local constraints**, each with a finite scope \(s(C)\subseteq E\) and an allowed set of labelings \(s(C)\to\Sigma\); a **labeling** is a map \(\ell:U\to\Sigma\) on some \(U\subseteq E\);
- \(\ell\) is **\(\mathcal C\)-coherent on \(U\)** iff every constraint \(C\in\mathcal C\) with \(s(C)\subseteq U\) is satisfied by \(\ell{\restriction}_{s(C)}\).

No time coordinate, foliation, spatial dimension, or graph topology is assumed. A synchronous cellular automaton supplies an example: \(E=\mathbb Z_{\ge0}\times\mathbb Z\) (or \(\mathbb Z\times\mathbb Z\)), \((t,x)\preceq(t',x')\) iff \(t\le t'\) and \(|x'-x|\le t'-t\) (with a chosen finite speed bound \(R=1\)), constraints are the local rule on neighborhoods. The complete spacetime is primary; a configuration at a "time" is only a cut through it.

### 1.2 Coherent substructure, hull, interval

For \(A\subseteq E\) nonempty, define its **causal hull**
\[
\operatorname{conv}(A)\;:=\;\{y\in E:\ \exists\,a,b\in A,\ a\preceq y\preceq b\}=\uparrow\!A\cap\downarrow\!A .
\]
This is the smallest order-convex subset containing \(A\) (proof: any order-convex set containing \(A\) must contain every \(y\) between two of its elements; and \(\uparrow\!A\cap\downarrow\!A\) is order-convex).

A **coherent substructure** is a nonempty \(S\subseteq E\) that is order-convex and such that some labeling \(\ell\) on \(S\) is \(\mathcal C\)-coherent on \(S\). A **bounded coherent substructure** is one with \(S=\operatorname{conv}(F)\) for some finite \(F\subseteq E\). For \(a\preceq b\), the **interval** is \([a,b]=\{y: a\preceq y\preceq b\}\).

A **coherent process / glider** is not defined from the poset alone. Fix, if it exists, a nontrivial order- and label-preserving translation symmetry group \(T\) of \(\mathcal F\). A **solitary coherent substructure** (glider) is a coherent substructure \(W\) with \(W=\operatorname{conv}(F)\) for a finite seed \(F\), whose future is generated by iterating \(T\): \(W=\operatorname{conv}(\bigcup_{n\ge0}t^nF)\) for a translation \(t\in T\) with \(t^{n}F\) disjoint from earlier seeds, and such that the causal boundary of \(W\) is bounded relative to \(t\). In the CA specialization this is the standard picture: a finite seed \(p\) with \(T^{n}p\) its evolutions, so the worldtube is \(T\)-invariant. The symmetry assumption is an explicit addition; without it, only "coherent substructure" is intrinsic.

### 1.3 Composition, intersection, interaction zone

For coherent substructures \(A,B\) (with coherent labelings agreeing on \(A\cap B\) when they are to be glued):

- **intersection:** \(A\cap B\) (order-convex, see §2);
- **composition (envelope):** \(A\circledast B:=\operatorname{conv}(A\cup B)\);
- **interaction zone:** \(Z(A,B):=\operatorname{conv}(A\cup B)\setminus(A\cup B)\).

Composition is **conservative** if \(Z(A,B)=\varnothing\), i.e. if \(A\cup B\) is order-convex. Interaction is **local** if \(Z(A,B)\) is finite (or, in an infinite fabric, contained in a finite interval \(Z\subseteq[p,q]\) of bounded causal volume and every causal chain from \(A\) to \(B\) passes through \(Z\)); it is **nonlocal** if the hull must supply events unboundedly between \(A\) and \(B\). This definition is intrinsic, time-free, and makes "two gliders scatter and separate" the statement that the convex hull of their worldtubes minus the two worldtubes is bounded.

---

## 2. Composition and decomposition theorems for order-convex coherence

### 2.1 Intersections always compose; unions need not

**Proposition 1 (convex closure system).** Let \(S_i\subseteq E\) be order-convex. Then:
1. \(\bigcap_i S_i\) is order-convex (possibly empty); hence the coherent substructures are closed under arbitrary intersection.
2. For every nonempty \(A\subseteq E\), \(\operatorname{conv}(A)\) is the least order-convex set containing \(A\); in particular convex sets form a closure system.
3. The union of two order-convex sets need not be order-convex, even if they overlap.

*Proof.* (1) If \(x,z\in\bigcap S_i\) and \(x\preceq y\preceq z\), then \(y\in S_i\) for every \(i\). (2) is §1.2. (3) Let \(E=\{x,y,z,w\}\) with \(x\prec y\prec z\), \(x\prec w\prec z\), and \(y\parallel w\). Then \(C_1=[x,w]=\{x,w\}\) and \(C_2=[w,z]=\{w,z\}\) are intervals (convex), and \(C_1\cap C_2=\{w\}\neq\varnothing\), but \(C_1\cup C_2=\{x,w,z\}\) omits \(y\in[x,z]\), so it is not convex. Its hull is \(\operatorname{conv}(C_1\cup C_2)=[x,z]=\{x,y,z,w\}\) and the interaction zone is \(\{y\}\). ∎

This is a strict causal analogue of a gluing obstruction: two coherent pieces sharing an event can fail to be coherent jointly because a third event lies causally between them. In a causal chain the failure cannot occur for overlapping convex sets:

**Proposition 2 (total order).** If \((E,\preceq)\) is a total order and \(C_1,C_2\) are convex with \(C_1\cap C_2\neq\varnothing\), then \(C_1\cup C_2\) is convex.

*Proof.* Let \(x,z\in C_1\cup C_2\), \(x\preceq y\preceq z\), and fix \(w\in C_1\cap C_2\). If \(x,z\in C_i\), use convexity. If \(x\in C_1,z\in C_2\), then either \(y\preceq w\) or \(w\preceq y\); in the first case \(x\preceq y\preceq w\) with \(x,w\in C_1\) gives \(y\in C_1\); in the second \(w\preceq y\preceq z\) with \(w,z\in C_2\) gives \(y\in C_2\). ∎

So the obstruction in Proposition 1(3) is genuinely branching/non-totality of the causal order, not a definitional artifact.

### 2.2 Intervals: meet formula and union criterion

**Proposition 3 (interval algebra).** Let \(a\preceq b\) and \(c\preceq d\).
1. If \(a\vee c\) and \(b\wedge d\) exist, then
\[
[a,b]\cap[c,d]=\begin{cases}[\,a\vee c,\ b\wedge d\,],& a\vee c\preceq b\wedge d,\\ \varnothing,&\text{otherwise.}\end{cases}
\]
So in a lattice, intersection of bounded coherent intervals is again a bounded coherent interval (or empty), with no additional coherence cost.
2. \([a,b]\cup[c,d]\) is an interval iff it is convex iff \([a,b]\cup[c,d]=\operatorname{conv}([a,b]\cup[c,d])\). In a lattice this common hull is \([a\wedge c,\,b\vee d]\) when the meet/join exist; the union is conservative iff that hull adds no new point. In a total order this holds iff the intervals overlap or have no point strictly between them. In a discrete chain, \([0,1]\cup[2,3]=[0,3]\); in a dense chain the identical formula leaves a gap.

*Proof.* \(x\in[a,b]\cap[c,d]\) iff \(a\preceq x\preceq b\) and \(c\preceq x\preceq d\), i.e. \(a\vee c\preceq x\preceq b\wedge d\). Part (2) is the definition of convexity plus the observation that the hull of the two intervals is the interval between the outer endpoints. ∎

The granularity dependence in (2) is a controlled warning: even the union of adjacent intervals is representation-dependent (discrete vs dense causal order).

### 2.3 Local constraint gluing: when compatible pieces form a coherent union

**Proposition 4 (constraint-straddling obstruction).** Let \(\ell_A,\ell_B\) be \(\mathcal C\)-coherent labelings on \(U,V\subseteq E\) that agree on \(U\cap V\). Then \(\ell_A\cup\ell_B\) is \(\mathcal C\)-coherent on \(U\cup V\) iff it satisfies every constraint \(C\in\mathcal C\) with \(s(C)\subseteq U\cup V\). In particular, coherence of the two pieces plus agreement on their overlap is sufficient when every constraint scope in \(U\cup V\) is contained in \(U\) or in \(V\); it is not sufficient if a constraint scope crosses the boundary \(U\setminus V\) to \(V\setminus U\) and is not implied by the piecewise data.

*Proof.* Immediate from the definition of \(\mathcal C\)-coherence. ∎

The proposition is elementary but isolates the issue: a "crossing" constraint is an interaction that cannot be assigned to either substructure. The classical theorem characterizing when pairwise local compatibility *does* imply a global coherent assignment is the database/constraint-hypergraph acyclicity theorem:

**Theorem 5 (Beeri–Fagin–Maier–Yannakakis [5]).** For a hypergraph of attribute/scope sets \(\{X_1,\dots,X_m\}\), the following are equivalent: (i) the hypergraph is acyclic; (ii) it has a join tree (running-intersection property); (iii) every pairwise consistent family of relations on the \(X_i\) is globally consistent (has a join whose projections are the given relations). For cyclic scope hypergraphs there exist pairwise consistent local families with no global solution.

*Evidence status.* I verified the equivalence statement from author/publisher summaries of [5] (JACM 30(3), 1983); the full PDF was inaccessible here (HTTP 403), so I did not verify the theorem number in the original. The theorem is finite-relational; its extension to infinite causal fabrics is not automatic and is left open.

Applied to a fabric, Theorem 5 says: if the constraint scopes of a region form an acyclic hypergraph, pairwise agreement of coherent pieces is enough to glue them; cycles permit local-to-global failure. This is the combinatorial content behind "interaction is local": locality of constraints does not imply locality of coherence unless the scope hypergraph is acyclic (tree-like). The obstruction is a global cycle, not a defect of the order.

### 2.4 Interaction as restricted product: event structures

Winskel's event structures give a second exact composition theorem for genuinely interacting processes [4]. An event structure is a set of events with a family of configurations satisfying coherence, stability, coincidence-freeness and finitariness (Definition 1.1 of [4]). Labelled parallel composition \(\square_L\) is defined (Definition 5.7 of [4]) as a restriction of the categorical product to pairs \((e_0,e_1)\) whose labels have nonzero synchronization product; asynchronous events are represented as \((e_0,*)\) or \((*,e_1)\).

**Theorem 6 (Winskel [4], Proposition 5.11 and Example 5.12).**
1. Parallel composition is associative: \(E_0\square_L(E_1\square_L E_2)\cong(E_0\square_L E_1)\square_L E_2\).
2. \(E_0\square_L E_1\) with its projections is a categorical product in the category of labelled event structures iff for all labels \(\gamma\in L\), \(\alpha\in l_0E_0\), \(\beta\in l_1E_1\): if \(\alpha\) divides \(\gamma\) and \(\beta\) divides \(\gamma\), then \(\alpha\bullet\beta\) divides \(\gamma\).
3. This fails for the CCS synchronization algebra: \(\alpha\) and \(\beta\) both divide \(\tau\), but \(\alpha\bullet\beta=0\). Thus parallel composition need not be a product even though it is associative.

*Interpretation (analogy, not a physical claim).* Interaction as synchronization is associative, but the universal property of a product (unique projections / unique decomposition into factors) holds exactly when the synchronization operation behaves like a join/least common multiple. Partial synchronization (CCS-style complementary labels) breaks unique factorization. This is a precise algebraic shadow of the failure of naive union in Proposition 1(3): both say that composition of interacting substructures is not automatic and need not identify its factors uniquely.

---

## 3. Positive decomposition theorem: the box–ball system

The box–ball system (BBS) is the best-understood case in which extended substructures compose, interact locally, and decompose canonically.

**Definition (BBS; Takahashi–Satsuma [1], as formalized in [2]).** A configuration is \(\eta\in\{0,1\}^{\mathbb Z}\). Let \(R_\eta=\{x\in\mathbb Z:\ \sum_{y=z}^{x}\eta(y)<\sum_{y=z}^{x}[1-\eta(y)]\text{ for all }z\le x\}\), and define \(T\eta(x)=0\) if \(x\in R_\eta\) and \(1-\eta(x)\) otherwise ([2], eqs. (1.2)–(1.3)). On finite configurations this is the carrier/ball dynamics. For \(0<\lambda<\tfrac12\), \(\mathcal X_\lambda\) is the set of configurations with asymptotic density \(\lambda\) on both sides; \(\mathcal X=\bigcup_{0<\lambda<1/2}\mathcal X_\lambda\) ([2], eq. (1.1)). All BBS results below are stated by [2] on this density-\(<\tfrac12\) domain.

**Soliton decomposition.** A **\(k\)-soliton** is the set of \(2k\) boxes removed by the Takahashi–Satsuma algorithm: repeatedly, select the leftmost run of length at least \(k\) whose preceding run has length \(k\), record the last \(k\) boxes of that run and the preceding \(k\) boxes, and delete all \(2k\); a \(k\)-soliton has \(k\) head boxes (ones) and \(k\) tail boxes (zeros); leftover boxes are records ([2], §1.1). The algorithm was proposed by Takahashi and Satsuma in [1] (metadata verified; full text of [1] not accessed).

**Theorem 7 (canonical decomposition and linearization; [2]).**
1. **Tracking (Proposition 1.4).** For any \(\eta\in\mathcal X\) and \(A\subseteq\mathbb Z\), there is a \(k\)-soliton \(\gamma\in\Gamma_k\eta\) with tail \(\mathcal T(\gamma)=A\) iff there is a \(k\)-soliton \(\gamma^1\in\Gamma_k(T\eta)\) with head \(\mathcal H(\gamma^1)=A\). Hence each \(k\)-soliton at time \(t\) has a unique tracked trajectory \(\gamma^t\) with \(\mathcal H(\gamma^{t+1})=\mathcal T(\gamma^t)\).
2. **Nesting (Lemma 1.6).** Solitons are nested inside larger solitons; intervals \(I(\gamma)\) of different sizes either nest or are disjoint, and for equal sizes are disjoint.
3. **No creation or destruction (Overview; Proposition 1.4).** "Such collisions neither create nor destroy solitons"; the relative positions can change during collisions, and the distance between solitons of the same size is conserved after collisions.
4. **Invertible slot decomposition (Theorem 1.3).** The map \(M:\eta\mapsto(M_k\eta)_k\), giving the number of \(k\)-solitons in each \(k\)-slot, is invertible on its domain \(\widehat{\mathcal X}\). Theorem 1.4 and Theorem 3.1 show that under the dynamics each \(k\)-component shifts rigidly at speed \(k\).
5. **Effective speeds (Theorem 1.1).** For any \(T\)-invariant, shift-ergodic measure, tagged \(k\)-solitons have deterministic asymptotic speed \(v_k\), finite, positive, increasing in \(k\), satisfying the displayed system (1.11) of [2].

*Caveat, important for B4.* The decomposition is *global and hierarchical*: [2] states that "the interaction among components reappears when the ball configuration is reconstructed from the components," where the \(k\)-th component is appended to \(k\)-slots determined by the \(m>k\) components. Thus the BBS soliton content is not a homomorphism for naive union/intersection of configurations: the composition law is M^{-1}(M\eta_1+M\eta_2) only when the slot data are compatible, and one cannot in general read off the soliton content of a union from the contents of its parts. What survives composition is the *multiset* \(\{(k,m_k)\}\) (and the same-size distance data), not a pointwise additive density.

---

## 4. Counterexamples: generic nonlinear local rules

### 4.1 Conway Life: two coherent gliders can annihilate

Let the fabric be the standard Conway Life complete spacetime (rule B3/S23). Take the SE-moving glider
\[
G=\{(1,0),(2,1),(0,2),(1,2),(2,2)\}.
\]
Both \(G\) and \(G+v\) are coherent finite substructures transported by a translation symmetry. Direct simulation in this report (Python, standard Life update, 120-generation cap, exact fixed-point test) gave:

- \(G\cup(G+(-4,2))\): **vanishes completely at generation 9.** Neither piece persists, and the interaction zone leaves no coherent residue.
- \(G\cup(G+(-3,-1))\): **stabilizes at generation 60 to a \(2\times2\) block** (population 4, bounding box \(2\times2\)), a coherent still substructure that is not a union of the two incoming gliders.

*Evidence status.* These are exact finite simulations performed for this note, not literature claims; the \(2\times2\) block is a fixed point and the empty configuration is a fixed point, so the outcomes are exact once reached. They demonstrate that for a generic nonlinear rule:
1. the union of two coherent extended substructures is generally not coherent;
2. composition need not preserve the *type* or even the *number* of coherent components;
3. an interaction can be local (the hull is finite) yet non-conservative and non-invertible: there is no unique decomposition of the block into two gliders.

Thus "interaction = composition of gliders" is false as a general principle. It holds only under additional integrability/conservation structure such as BBS.

### 4.2 Rule 54: finite glider types, collisions, and gates

Rule 54 is the elementary CA with local function \(\varphi_{54}(x,y,z)=1\) for neighborhoods \(101,100,010,001\) and \(0\) for \(111,110,011,000\) ([6], §2). [6] reports a rich class-IV dynamics with **four primitive gliders** — \(w\) and \(\bar w\) (moving in opposite directions, speed 1), and stationary \(g_o,g_e\) — plus a compound **glider gun**, and reports "soliton-like interactions of gliders" and collision-based logical devices ([6], abstract and §§2–3). The companion paper [7] catalogs two- and three-glider collisions and associated logical gates. I could not access the full text of [7] (publisher and repository PDF both returned 403); I therefore rely on [6] (full author-hosted PDF read) for the primitive glider inventory and on [7]'s metadata/abstract for the collision-gate claim.

Rule 54 is a useful intermediate case: it has a finite catalog of coherent extended objects, so one can define composition tables on glider types, but collisions can change the multiset of types (gates, annihilation, glider guns). It therefore sits between BBS (canonical conserved content) and Life (no finite catalog, no conserved content).

### 4.3 Sheaf obstruction (structural analogy across substrates)

Abramsky and Brandenburger [3] formalize contextuality/non-locality as failure of local data on a measurement cover to glue to a global section. Their Theorem 8.1 states: an empirical model on a measurement cover \(\mathcal M\) (for a distribution functor \(\mathcal D_R\)) has a realization by a factorizable hidden-variable model **iff** it has a global section; Proposition 3.1 records the implication from a global section to a deterministic non-contextual hidden-variable model ([3], §§3, 8). The measurement cover need not be acyclic, and the failure is a global section obstruction even when every overlap is compatible.

This is not a claim about CA gliders. It is a precise, independently verified instance of the same abstract pattern isolated in Proposition 4 and Theorem 5: *local coherence plus pairwise agreement on overlaps does not guarantee global coherence; the obstruction is combinatorial (a cycle or a branch), and the correct repair is to add a global section/explicit envelope, not to assume composition.*

---

## 5. Invariants that survive composition

Let \(\mathcal F=(E,\preceq,\mathcal C)\) be a fabric.

1. **Causal-shape invariants.** Any order-automorphism-invariant of a convex substructure survives any change of representation: interval cardinalities \(|[a,b]|\) (causal volume in the causal-set sense [9]), height, width, comparability graph, the pair of outer endpoints of a bounded interval, and the hull operation itself. For finite coherent \(A,B\),
\[
|\operatorname{conv}(A\cup B)|=|A\cup B|+|Z(A,B)|=|A|+|B|-|A\cap B|+|Z(A,B)|.
\]
Hence the interaction-zone volume \(|Z(A,B)|\) is exactly the excess over inclusion–exclusion, and \(Z=\varnothing\) iff the volume is additive on the pair. This is the cleanest invariant relation in the time-free setting; it requires no dynamics.
2. **Conserved charges (when the local constraints admit them).** If there is an assignment \(q:E\to G\) to an abelian group such that every constraint preserves the sum over its scope (a discrete divergence-free current), then \(Q(S)=\sum_{e\in S}q(e)\) is well-defined on bounded coherent substructures. For overlapping coherent \(A,B\), \(Q(A\cup B)=Q(A)+Q(B)-Q(A\cap B)\) whenever \(A\cup B\) is coherent; if \(Z(A,B)\neq\varnothing\), then \(Q(A\circledast B)=Q(A)+Q(B)-Q(A\cap B)+Q(Z)\). So conserved charge is additive exactly on conservative compositions and receives an explicit interaction-zone contribution otherwise. Existence of such a \(q\) is a strong extra assumption, not a consequence of causality.
3. **Integrable soliton content (BBS).** The multiset of soliton sizes is invariant under the dynamics ([2], Overview and Proposition 1.4), together with same-size distance data. It survives collisions but, as noted, is a global invariant of the reconstructed configuration, not a valuation additive over arbitrary unions.
4. **What does not survive in general.** Life (§4.1) shows that glider number, type and identity are not preserved by local interaction; Rule 54 (§4.2) shows that a finite type catalog can still be transformed. There is no general nontrivial additive invariant of coherent-object number for an arbitrary local rule.

A conceptual consequence: any invariant that survives *arbitrary* composition must be constructible from the order and the local constraint system alone, since it must be invariant under all admissible transformations. Soliton content survives only the BBS dynamics (extra integrable structure), not composition in general. This is a boundary result for B4: **canonical composition/decomposition is a special property of a fabric, not a generic consequence of extended coherent structure.**

---

## 6. Contrast: fully compositional open systems

For comparison, Spivak [8] proves that the steady states of open dynamical systems compose according to matrix arithmetic: serial composition corresponds to matrix multiplication, parallel composition to Kronecker product, and feedback to partial trace ([8], abstract). There the composition law is a strict monoidal functor on steady-state matrices and no interaction-zone anomaly arises, because the object being composed is the *interface behaviour* (steady-state relation), not the spacetime worldtube. B4's obstruction results show exactly why this cannot be assumed for gliders in a spacetime fabric: the worldtube of the composite is not determined by the worldtubes of the parts alone; the convex hull may add events (Proposition 1), constraints may cross the boundary (Proposition 4), and synchronization may fail to be a product (Theorem 6).

---

## 7. Limitations and open problems

1. **Coherence is supplied, not derived.** Order-convexity is one of several reasonable predicates; "causally closed under the local rule," "domain of dependence," or "indistinguishability of external interventions" may cut differently. A representation-invariant derivation of the coherent-object predicate from \(\mathcal C\) is the main missing piece.
2. **Infinite fabrics.** Proposition 4 and the BBS theorems are finite-local or density-restricted. Whether the BFMY acyclicity theorem extends to infinite locally finite posets (or needs compactness/acceptance conditions) is open.
3. **No general glider definition.** §1.2 defines a glider only relative to a declared translation symmetry. A time-free, symmetry-free criterion (e.g., self-similar causal boundary, or persistence under all interventions outside a bounded region) is not yet available.
4. **BBS is special.** Results in [2] assume density \(<\tfrac12\) and one-dimensional configurations. The slot decomposition is invertible but its image is "not simple to characterize" ([2], §2.2); the composition law
   \(\eta_1\star\eta_2:=M^{-1}(M\eta_1+M\eta_2)\) is only partially defined. Whether higher-dimensional or non-integrable analogues exist is open.
5. **Evidence gaps.** [1] and [7] were not read in full (metadata/abstract only; [7] and [5] PDFs returned 403). The Life outcomes are finite simulations at a fixed small size; they establish non-conservation but not asymptotic claims about all initial conditions.
6. **Physics caution.** No claim here is a claim about physical curvature, quantum gravity, or agency. The poset/event-structure framework is a mathematical lift; identifying causal volume with spacetime volume or interactions with physical forces requires additional hypotheses not assumed here.

---

## References

1. D. Takahashi and J. Satsuma, "A Soliton Cellular Automaton," *Journal of the Physical Society of Japan* **59**(10), 3514–3519 (1990). DOI: 10.1143/JPSJ.59.3514. Metadata verified at J-STAGE; full text not accessed.
2. P. A. Ferrari, L. T. Nguyen, L. T. Rolla, and M. Wang, "Soliton decomposition of the Box-Ball System," *Forum of Mathematics, Sigma* **9** (2021), Paper No. e60, 37 pp. DOI: 10.1017/fms.2021.49; arXiv:1806.02798v6. Read HTML v6: eq. (1.1) (density domain), §1.1 (Takahashi–Satsuma algorithm), Proposition 1.4, Lemmas 1.6–1.8, Theorem 1.1, Theorem 1.3, Theorems 1.4/3.1, and Overview quotations.
3. S. Abramsky and A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New Journal of Physics* **13** (2011) 113036. DOI: 10.1088/1367-2630/13/11/113036; arXiv:1102.0264v7. Read HTML v7: §§2.4–2.5, Proposition 3.1, Theorem 8.1.
4. G. Winskel, "Event Structure Semantics for CCS and Related Languages," ICALP 1982, LNCS 140, 561–576; author-hosted PDF (April 1983 version, typed 2011) at https://www.cl.cam.ac.uk/~gw104/eventStructures82.pdf. Read Definition 5.7, Proposition 5.11, Example 5.12.
5. C. Beeri, R. Fagin, D. Maier, and M. Yannakakis, "On the Desirability of Acyclic Database Schemes," *Journal of the ACM* **30**(3), 479–513 (1983). DOI: 10.1145/322374.322380. Equivalence statement verified from secondary/publisher summaries; full PDF inaccessible (HTTP 403), theorem numbering unverified.
6. G. J. Martínez, A. Adamatzky, and H. V. McIntosh, "Complete Characterization of Structure of Rule 54," *Complex Systems* **23** (2014), 259–293 (pagination from PDF). Author-hosted PDF: https://wpmedia.wolfram.com/sites/13/2018/02/23-3-4.pdf. Read §2 (local rule), §3.2 (four primitive gliders and glider gun), abstract.
7. G. J. Martínez, A. Adamatzky, and H. V. McIntosh, "Phenomenology of glider collisions in cellular automaton Rule 54 and associated logical gates," *Chaos, Solitons & Fractals* **28**(1), 100–111 (2006). DOI: 10.1016/j.chaos.2005.05.013. Metadata/abstract only; full text inaccessible (HTTP 403).
8. D. I. Spivak, "The steady states of coupled dynamical systems compose according to matrix arithmetic," arXiv:1512.00802v2 (2016). Abstract verified: serial = matrix multiplication, parallel = Kronecker product, feedback = partial trace.
9. S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* **22**, 5 (2019). DOI: 10.1007/s41114-019-0023-1; arXiv:1903.11544v2. Used for locally finite poset/causal-interval framework.
