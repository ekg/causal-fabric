# E3 — Simulation, replacement, and bounded-distortion equivalence of causal fabrics

*Wave 1, Program E3. Independent angle: replacement by equivalent computational substructures and simulation with bounded resource distortion; equivalence classes of causal spacetimes.*

---

## 0. Orientation record

**Governing question (DIRECTION.md).** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? E3 asks the special question: when can one causal fabric be replaced by another, or simulated by it, without unbounded distortion of the causal resources available to computation? This is a precondition for talking about "the same computation" or "an equivalent object" across different causal realizations.

**Competing formulations and assumptions.**
- *Structural identity*: a bijective order embedding (isomorphism). This is exact but representation-sensitive and too strict to capture replacement, relabelling, coarse-graining, or hidden interior structure.
- *Operational equivalence*: equality of the outcomes of a class of observers/interventions. This is the natural notion for "same computation", but it depends on the observer's access, interfaces, memory and causal depth; with full access to a finite labelled order it collapses back to isomorphism.
- *Simulation with bounded distortion*: encodings that need not be bijections and may introduce or omit causal relations up to a budget. There is no single canonical definition: one-sided embeddings, quotient/refinement maps, and coarse quasi-isometries give different preorders and different induced equivalence relations.
- *Coarse geometric equivalence*: quasi-isometry of the intrinsic Hasse (cover) graph. This forgets local causal detail and retains large-scale growth and dimension-like invariants.

Assumptions: a causal fabric is a partial order \((\mathcal E,\leq)\); \(x<y\) means causal precedence/influence. No global time, foliation, lattice, metric, dimension, or physical substrate is assumed. Event labels/local rules are extra structure; when present they are preserved by structural isomorphism. Infinite fabrics used for asymptotic statements are locally finite, connected in the cover graph, and uniformly bounded degree. Interfaces are designated subsets of events. The base object is unlabelled order; operational equivalence is always relative to a declared observation class.

**What would count as progress / boundary / failure.**
Progress: definitions separating structural, local/operational, and coarse notions; sharp small counterexamples; lower bounds on the distortion needed to move between classes; invariants that are preserved or controlled under a declared simulation notion.
Boundary: a proof that a putative invariant fails under a natural replacement, or that local/operational equivalence can hide unbounded global resources.
Failure: treating one simulation notion as canonical, mistaking a syntactic presentation for a causal fabric, or claiming behavioral equality from a structural distortion bound without specifying observations.

---

## 1. Causal fabrics, layers, and exact encodings

### 1.1 Basic objects

**Definition 1.1 (causal fabric).** A causal fabric is a pair \(F=(\mathcal E_F,\leq_F)\) with \(\leq_F\) a partial order. We write \(x<y\) for \(x\leq y\), \(x\ne y\). For \(x<y\), the *order interval* is \([x,y]=\{z:x\leq z\leq y\}\). The *cover relation* \(x\prec y\) means \(x<y\) and no \(z\) lies strictly between. A finite fabric is a finite poset; a locally finite one is the causal-set object of Surya 2019 (a locally finite poset). The *height* \(h(F)\) is the maximum cardinality of a chain; the *width* \(w(F)\) is the maximum cardinality of an antichain; \(e(F)\) is the number of comparable unordered pairs and \(i(F)=\binom n2-e(F)\) the number of incomparable pairs. The *ordering fraction* is
\[
r(F)=\frac{2R}{n(n-1)}=\frac{e(F)}{\binom n2},\qquad n=|\mathcal E_F|,
\]
where \(R\) is the number of ordered related pairs \(e_i\prec e_j\) (Surya 2019, Eq. (14), p. 27).

No element of this definition uses a time coordinate or a spatial embedding. Chains are intrinsic causal extents; antichains are causally unrelated events, not necessarily simultaneous in any frame.

**Definition 1.2 (labelled fabric, interface, context).** A labelled fabric is \((\mathcal E,\leq,\lambda)\) with \(\lambda\) a labelling. An interface is a subset \(\partial\subseteq\mathcal E\) (often with fixed labels). A context \(C[\,\cdot\,]\) is a fabric with a hole glued along an interface. Structures on the hole that are not accessible through \(\partial\) are still events of the fabric; they are hidden from an observer, not removed.

**Layer separation.** We distinguish throughout:
1. *observable behavior*: outcomes of an observation algebra \(O\) (Section 2);
2. *causal realization*: the partial order \(F\), including events inaccessible to an observer;
3. *geometric representation*: intrinsic metrics and asymptotics derived from \(F\), such as the cover-graph metric, growth, and dimension-like invariants (Section 3.3).
Simulation maps compare layers; distortion measures the cost of passing between them.

*Continuum specialization.* In the smooth Lorentzian setting, causal structure already determines conformal geometry: a chronological bijection between two future- and past-distinguishing \(d\)-dimensional spacetimes (\(d>2\)) implies conformal isometry (Hawking–King–McCarthy–Malament theorem, stated in Surya 2019, Theorem 1, p. 9). This is a specialization requiring a smooth manifold; it is not assumed in the discrete fabric setting and is mentioned only to locate the structural notion.

### 1.2 Exact encodings, coverings, local views

**Definition 1.3 (order embedding, isomorphism).** A map \(f:\mathcal E_F\to\mathcal E_G\) is an *order embedding* if it is injective and
\[
x\leq_F y \iff f(x)\leq_G f(y).
\]
A *structural isomorphism* is a bijective order embedding. An anti-isomorphism (all order reversed) is not an isomorphism; causal orientation matters unless a time-symmetric observation is explicitly declared.

**Definition 1.4 (covering of fabrics).** Following the categorical definition for posets (Barmak–Minian 2016, Definition 5 and Remark 8, p. 3; Proposition 9, pp. 3–4), a map \(p:\mathcal E_G\to\mathcal E_F\) is a *covering* if it is surjective, order-preserving, and for every \(g\in\mathcal E_G\),
\[
p:\downarrow g\to\downarrow p(g),\qquad p:\uparrow g\to\uparrow p(g)
\]
are bijections, where \(\downarrow g=\{x:x\leq g\}\) and \(\uparrow g=\{x:g\leq x\}\). A covering is the order-theoretic analogue of a local isomorphism of causal neighborhoods. Covers of posets are posets (Barmak–Minian, Proposition 6, p. 3), and the functor sending a poset to its order complex gives a bijection between covering classes of posets and of complexes (Theorem 13, p. 6). In particular, a finite poset has a universal cover, unique up to isomorphism (Barmak–Minian, p. 2, and Theorem 13).

**Definition 1.5 (rooted view and view profile).** For an event \(e\) of a connected fabric \(F\), let \(U(F,e)\) be the rooted universal cover of \(F\) at \(e\) (as a rooted poset). Its depth-\(t\) truncation \(U^t(F,e)\) is the rooted subposet induced by elements within \(t\) cover steps of the root. The *depth-\(t\) view profile* is the set of isomorphism types of \(U^t(F,e)\) over \(e\in\mathcal E_F\); the full view profile uses \(U(F,e)\). For finite bounded-degree graph-like fabrics, these are the "views" of anonymous-network theory (Yamashita–Kameda 1996, Definition 1, author PDF p. 6; compare the universal-cover trees \(U_x(G)\) of Krebs–Verbitsky 2015, §2.1, pp. 5–6).

**Proposition 1.6 (coverings preserve local views and height, not global size or width).** Let \(p:G\to F\) be a covering of finite fabrics. Then:
1. \(h(G)=h(F)\);
2. for every \(g\in\mathcal E_G\), the rooted universal covers \(U(G,g)\) and \(U(F,p(g))\) are isomorphic; hence \(G\) and \(F\) have the same full view profile;
3. \(|G|\), \(w(G)\), and the interval-size profile need not be preserved; a covering may be arbitrarily larger and wider than its base.

*Proof.* (1) Any finite chain in \(F\) lifts to a chain of the same length in \(G\) (Barmak–Minian, Corollary 11, p. 4: the preimage of a finite chain is a disjoint union of chains mapped homeomorphically). Conversely, a chain in \(G\) maps injectively to a chain in \(F\): if \(x<y\) and \(p(x)=p(y)\), then both \(x\) and \(y\) lie in \(\downarrow y\) and map to \(p(y)\), contradicting bijectivity of \(p\) on \(\downarrow y\). (2) Lifting chains in the universal cover gives an isomorphism between \(U(G,g)\) and \(U(F,p(g))\); uniqueness of universal covers (Barmak–Minian, p. 2 and Theorem 13; the same argument as Krebs–Verbitsky, Lemma 2.2 and Lemma 2.4, p. 6). (3) The examples \(P_k\to P_1\) in Section 2.2. \(\square\)

---

## 2. Operational equivalence is not structural isomorphism

### 2.1 Observation-relative equivalence

**Definition 2.1 (O-equivalence).** Fix a class \(O\) of observations. For a fabric \(F\) let \(O(F)\) be its observation set (or outcome distribution). Two fabrics are *\(O\)-equivalent*, \(F\equiv_O G\), if \(O(F)=O(G)\). For contexts, define *contextual \(O\)-equivalence*: \(F\equiv^{\mathrm{ctx}}_O G\) if \(O(C[F])=O(C[G])\) for every context \(C\) gluing along the declared interface. Isomorphism always implies contextual \(O\)-equivalence for label-invariant \(O\).

Examples of observation classes, all of which occur naturally:
- **full labelled order access**: \((E,\leq)\) with event names (or the set of all labelled linear extensions);
- **view profile**: rooted universal covers, or their depth-\(t\) truncations (local observers);
- **interface traces**: projections of executions onto an interface \(\partial\);
- **order invariants**: any function of the order, e.g. the ordering fraction \(r(F)\), height, width, or the number \(L(F)\) of linear extensions;
- **statistical/interventional observations** (neighboring field, Section 2.4).

**Proposition 2.2 (full labelled traces recover the order).** Let \(F,G\) be finite labelled fabrics whose event labels are distinguishable and drawn from a common set. Then \(F\cong G\) iff their sets of labelled linear extensions coincide.

*Proof.* Isomorphism clearly preserves linear extensions. Conversely, for labelled events \(x,y\), \(x\leq_F y\) iff \(x\) precedes \(y\) in every linear extension of \(F\): if \(x\not\leq_F y\), then adding \(y<x\) preserves acyclicity (a cycle would give \(x\leq_F y\)), so there exists a linear extension with \(y\) before \(x\). Hence the set of linear extensions determines the partial order, and equality of the two sets gives \(x\leq_F y\iff x\leq_G y\). \(\square\)

Thus, on finite fabrics, an observer with complete access to labelled executions has no nontrivial operational equivalence classes beyond isomorphism. **Nontrivial operational equivalence is necessarily resource-relative**: it requires restricted access, partial interfaces, bounded depth/memory, or observations that intentionally discard information. This is the central boundary fact of this section.

**Proposition 2.3 (interface traces see only the induced interface subfabric).** Let \(F\) be a finite fabric and \(\partial\subseteq\mathcal E_F\) a labelled interface. Let \(\pi_\partial\) map each labelled linear extension of \(F\) to its restriction to \(\partial\). Then
\[
\pi_\partial\bigl(\mathrm{LinExt}(F)\bigr)=\mathrm{LinExt}(F|_\partial),
\]
where \(F|_\partial\) is the induced subfabric on \(\partial\). Consequently, two fillings \(F,F'\) with the same labelled interface subfabric have identical interface trace languages; no feature of the hidden interior is visible through projected traces alone.

*Proof.* Restriction of a linear extension is a linear extension of the induced order. Conversely, every linear extension \(L\) of \(F|_\partial\) extends to a linear extension of \(F\): adding the total order \(L\) to \(F\) creates no cycle, because a cycle would give a directed path \(y\leq_F x\) with \(x\) before \(y\) in \(L\) for \(x,y\in\partial\), contradicting that \(L\) extends \(F|_\partial\). Extend the resulting acyclic relation to a total order. \(\square\)

Consequently, replacing the interior of a module with arbitrarily many events of arbitrary causal depth can leave interface traces unchanged. If an observer can also measure interval sizes, causal depth, timing, or counts of parallel paths, then the induced interface subfabric is no longer a sufficient summary; those additional observables bring back resource distortion (Section 3).

### 2.2 Small counterexamples

#### (a) Causal crowns: locally equivalent fabrics of unbounded global size and width

For \(k\ge 1\), let \(P_k\) have \(2k\) minimal events \(m_0,\dots,m_{2k-1}\) and \(2k\) maximal events \(M_0,\dots,M_{2k-1}\), with
\[
m_i<M_i,\qquad m_i<M_{i-1\ (\mathrm{mod}\ 2k)},
\]
and no other strict relations. Then \(P_k\) is a height-2 fabric with order complex (comparability graph) the cycle \(C_{4k}\). For \(k=1\), \(P_1\) is the four-element "crown" with two minima and two maxima, all four cross-comparable. Define \(p_k:P_k\to P_1\) by \(p_k(m_i)=a_{i\bmod 2}\) and \(p_k(M_i)=b_{i\bmod 2}\), where \(a_0,a_1\) are the minima and \(b_0,b_1\) the maxima of \(P_1\). For every minimal and every maximal element, the lower and upper cones map bijectively, so \(p_k\) is a covering in the sense of Definition 1.4 (verified directly; also a special case of the poset-covering correspondence of Barmak–Minian).

Consequences:
- \(|P_k|=4k\), \(h(P_k)=2\), \(w(P_k)=2k\); hence \(P_2,P_3\) are non-isomorphic.
- All \(P_k\) have the same universal cover: the infinite alternating (zigzag) poset, whose order complex is the infinite line. Hence all \(P_k\) have the same full view profile, and the same depth-\(t\) view profile for every \(t\).
- Moreover, no \(P_1\) embeds order-theoretically in \(P_k\) for \(k\ge 2\) (the comparability graph \(C_{4k}\) contains no 4-cycle), and more generally no \(P_k\) order-embeds in \(P_l\) for \(k\ne l\) (an induced subgraph of a cycle is a disjoint union of paths, not a cycle). So one local-equivalence class contains infinitely many pairwise non-embeddable fabrics, with unbounded cardinality and width.

This is the causal-fabric analogue of the fact that the cycles \(C_6\) and \(C_3\) share the infinite-path universal cover (Krebs–Verbitsky, Figure 1, p. 2), and of Angluin's observation that graphs with a common cover are indistinguishable in anonymous distributed computation (reported in Krebs–Verbitsky, §1, p. 2).

#### (b) Same summary invariants, different fabrics

Let \(P\) be the four-element fabric with one minimum \(a\) below three pairwise incomparable maxima, and let \(Q\) be its dual: three pairwise incomparable minima below one maximum. Both have \(|E|=4\), height 2, width 3, \(e=3\), ordering fraction \(r=3/6=1/2\), and \(6\) labelled linear extensions. Yet \(P\not\cong Q\): \(P\) has one minimal and three maximal elements, \(Q\) the reverse. Under the order-distortion metric of Section 3.1, \(d(P,Q)=1/2\) (exact exhaustive check; see Section 7). Thus the ordering fraction, height, width and number of linear extensions together do not determine a causal fabric. (Even the 5-tuple \((e,h,w,L,\#\text{min})\) fails on four elements: the diamond \(0<a,b<1\) and the "stem-fork" poset \(x<y<\) two maximal elements both give \((5,3,2,2,1)\); verified by the same enumeration.)

A continuum-ensemble estimator does not change this: Surya's Myrheim–Meyer relation says that for a random sprinkling into a \(d\)-dimensional Alexandrov interval, the expectation of the ordering fraction is a function \(f_0(d)\) (Surya 2019, Eq. (18), p. 28). That is a statement about the ensemble; the ordering fraction itself is an order invariant that fails to separate \(P\) and \(Q\).

#### (c) Hidden interior replacement

Take an interface \(\partial=\{u,v\}\) with \(u<v\). Let \(F_1\) be the 3-chain \(u<w<v\), and \(F_2\) the diamond \(u<w_1,w_2<v\). Both induced orders on \(\{u,v\}\) are the 2-chain, so by Proposition 2.3 both have the same interface trace language; both have \(u\)-to-\(v\) causal depth 2. They are non-isomorphic (3 vs 4 events). If the observation can address \(w_i\) or count parallel causal paths, they are distinguished; if only \(\partial\) is accessible, they are operationally interchangeable. The replacement changes resources (one extra hidden event), which is exactly what a bounded-distortion profile measures.

#### (d) Statistical causal-model equivalence (neighboring field)

Verma and Pearl (1990) define two causal models (DAGs plus compatible parameters) as equivalent if no experiment can distinguish them, and prove (Theorem 1) that two DAGs are equivalent iff they have the same links and the same uncoupled head-to-head nodes (arXiv:1304.1108 p. 222; UAI 1990 p. 256). In particular the chain \(X\to Y\to Z\) and the fork \(X\leftarrow Y\to Z\) are non-isomorphic DAGs that are observationally equivalent; an intervention distinguishes them. This is a different object (a DAG of conditional independences, not a causal-order fabric), but it is a precise precedent for the general point: which equivalence classes of causal structures exist depends on the chosen class of experiments; observational equivalence is strictly coarser than structural isomorphism, and interventional equivalence is finer.

### 2.3 Resource-relative observer classes: views, side information, and depth

In the anonymous-network model, each processor has no identity and runs a deterministic algorithm; its view \(T_f(v)\) is the infinite rooted tree of all labelled walks starting at \(v\) (Yamashita–Kameda 1996, Definition 1, author PDF p. 6). Lemma 5 (author PDF pp. 11–12) shows that in each phase the processor can send only \(T^p_f(v)\), and that this contains all information any algorithm can exchange up to that phase. Theorem 1 (p. 13) gives a precise operational equivalence-class statement: leader election is solvable (with known topology) iff the graph's *symmetricity* \(\sigma(G)=1\), meaning all views are distinct; \(\sigma(G)\) divides \(|V|\) (Proposition 3, p. 9). Four further points transfer to causal-fabric observers:

1. **Covers are invisible locally.** If \(H\) covers \(G\), they are indistinguishable in the distributed model (Angluin, reported in Krebs–Verbitsky 2015, §1, p. 2). This matches Proposition 1.6 and the \(P_k\) family: \(P_k\) and \(P_1\) cannot be separated by any local view of the unfolding, although they differ in size and width.
2. **Supplied side information changes the equivalence class.** Yamashita–Kameda distinguish four information regimes—no information, an upper bound on size, exact size, and known topology—and prove the solvable classes are monotone in this information (Proposition 1, author PDF p. 7; Theorems 1–3). Exact size or topology breaks the local indistinguishability of \(P_k\) and \(P_1\). Thus an operational equivalence class must specify what global side information is supplied to the observer.
3. **Depth is a hard resource, with linear lower bounds.** For connected graphs with at most \(n\) vertices, Krebs–Verbitsky prove (Lemma 2.7, pp. 8–9) that isomorphism of rooted universal covers follows from isomorphism of depth-\((2n-1)\) truncations, and (Theorem 3.2, p. 11) that for every \(n\) there are \(n\)-vertex graphs \(G,H\) with roots \(x,y\) such that
\[
U_x^i(G)\cong U_y^i(H)\quad\text{for all }i\le 2n-16\sqrt n,\qquad\text{yet }U_x(G)\not\cong U_y(H).
\]
They also show that color refinement needs \((1-o(1))n\) rounds on each graph and \((2-o(1))n\) on their disjoint union (abstract; Corollary 3.6). Hence the worst-case causal depth needed just to distinguish two structurally different local covers is linear in the number of events; no sublinear-depth local observer can distinguish all non-isomorphic fabrics.
   - *Transfer to causal fabrics (derived).* Given a finite simple graph \(G\), let \(I(G)\) be its incidence fabric on \(V(G)\cup E(G)\), with \(v<e\) iff \(v\) is incident to \(e\). This is a height-2 poset; \(I(G)\cong I(H)\) iff \(G\cong H\), and a graph covering induces a poset covering. A graph walk of length \(t\) corresponds to a zigzag of \(2t\) cover steps in \(I(G)\), so agreement of graph universal covers to graph depth \(T\) gives agreement of rooted causal views of \(I(G)\) to causal depth \(2T\). Applying Krebs–Verbitsky's Theorem 3.2 gives non-isomorphic incidence causal fabrics with \(n+O(n)\) events (the constructed graphs have bounded-size blocks and \(O(n)\) edges) and roots whose causal views agree to depth \(4n-32\sqrt n\). Thus the linear depth lower bound transfers to causal fabrics (constant factors not optimized).
4. **Model dependence of the view.** The above uses the *universal-cover* view (an unfolding that does not identify repeated visits). If an observer instead sees its *finite induced causal ball with identifications*, then \(P_k\) and \(P_l\) differ once the radius exceeds the period. The two observer models are inequivalent; the universal-cover model is appropriate when no global topology or event identities are supplied, whereas finite-ball access requires additional positional information. This must be declared explicitly in any operational equivalence claim.

---

## 3. Simulation with bounded resource distortion

We now formalize three complementary notions of faithful simulation: (i) pairwise order distortion of injections/bijections; (ii) structured gadget refinement; (iii) coarse quasi-isometry. They measure different resources and are not inter-reducible in general. This plurality is itself a finding: no single "simulation" notion can serve as *the* equivalence of causal fabrics.

### 3.1 Order distortion and extremal lower bounds

**Definition 3.1 (order distortion).** For a finite fabric \(F\) and distinct \(x,y\in\mathcal E_F\), define the three-valued status
\[
\sigma_F(x,y)=
\begin{cases}
+ & x<y,\\
- & y<x,\\
0 & x\parallel y.
\end{cases}
\]
For finite fabrics \(F,G\) with \(|F|=|G|=n\) and a bijection \(f:\mathcal E_F\to\mathcal E_G\), let
\[
D(f)=\bigl|\{\{x,y\}\subseteq\mathcal E_F:\ \sigma_F(x,y)\ne \sigma_G(f(x),f(y))\}\bigr|,
\qquad
d(F,G)=\min_f \frac{D(f)}{\binom n2}.
\]
The count includes both changes of comparability and reversals of causal orientation.

**Proposition 3.2 (d is a metric on isomorphism classes).** For fixed \(n\), \(d\) is a metric on the set of isomorphism classes of \(n\)-element causal fabrics.

*Proof.* \(d(F,G)=0\) iff some \(f\) preserves the status of every pair, i.e. \(f\) is an order isomorphism. Symmetry follows by replacing \(f\) with \(f^{-1}\). For the triangle inequality, if \(f:F\to G\) and \(g:G\to H\) are bijections, any pair \(\{x,y\}\) with \(\sigma_F(x,y)\ne\sigma_H(gf(x),gf(y))\) must disagree either at \(F\to G\) (at most \(D(f)\) pairs) or at \(G\to H\) on the corresponding pair (at most \(D(g)\) pairs in total); hence \(D(g\circ f)\le D(f)+D(g)\), and minimizing gives \(d(F,H)\le d(F,G)+d(G,H)\). \(\square\)

For injections \(f:\mathcal E_F\to\mathcal E_G\) with \(|F|\le |G|\), define \(D(f)\) over pairs of \(\mathcal E_F\) and let the padding be \(p(f)=|G|-|F|\). If \(F\mapsto G\mapsto H\) are injections, then \(D_{\text{comp}}\le D_1+D_2\) and paddings add. This gives a *graded preorder*: \(F\sqsubseteq_{(p,D)}G\) iff there is an injection with padding at most \(p\) and absolute distortion at most \(D\); composition adds the budgets. It is not a single budget-indexed preorder, and so it induces no equivalence relation at a fixed budget without taking a symmetric closure.

**Proposition 3.3 (counting bound).** For any bijection \(f\), with \(e(F)\) and \(e(G)\) the numbers of comparable pairs,
\[
D(f)\ge |e(F)-e(G)|.
\]
*Proof.* Let \(A\) be the set of comparable pairs of \(F\) and \(B\) the pullback via \(f\) of comparable pairs of \(G\). Any pair in \(A\triangle B\) is a disagreement, so \(D(f)\ge |A\triangle B|\ge ||A|-|B||=|e(F)-e(G)|\). \(\square\)

**Theorem 3.4 (height/width Turán bound).** Let \(F,G\) be \(n\)-element fabrics, \(h=h(G)\), \(w=w(G)\), and let \(\tau_k(n)\) be the Turán number of an \(n\)-vertex \(k\)-colorable graph (the maximum number of edges in a complete, balanced \(k\)-partite graph). Then for every bijection \(f\),
\[
D(f)\ \ge\ \bigl[e(F)-\tau_h(n)\bigr]_+ + \bigl[i(F)-\tau_w(n)\bigr]_+ .
\]
In particular, using the actual \(e(G)\), \(D(f)\ge e(F)-e(G)\) when \(e(F)>e(G)\) and \(D(f)\ge e(G)-e(F)\) when \(e(G)>e(F)\).

*Proof.* By Mirsky's theorem, a poset of height \(h\) can be partitioned into \(h\) antichains. Coloring by an antichain partition, the comparability graph of \(G\) is \(h\)-colorable, so it has at most \(\tau_h(n)\) edges. Thus at most \(\tau_h(n)\) pairs that are comparable in \(F\) can remain comparable (in either orientation) in \(G\), and at least \(e(F)-\tau_h(n)\) pairs contribute a disagreement (if this number is positive). Dually, by Dilworth's theorem, \(G\) can be partitioned into \(w\) chains; each chain is a clique in the comparability graph and hence an independent set in the incomparability graph, so the incomparability graph is \(w\)-colorable and has at most \(\tau_w(n)\) edges. Thus at most \(\tau_w(n)\) pairs that are incomparable in \(F\) can remain incomparable in \(G\), and at least \(i(F)-\tau_w(n)\) pairs become comparable (false causality). The two families of pairs are disjoint, so their bounds add. \(\square\)

*Sharpness of the ingredient.* The bound is sharp for the extremal fabrics: a layered poset consisting of \(h\) antichain levels in ordinal sum order attains \(\tau_h(n)\) comparabilities, and a disjoint union of \(w\) chains attains \(\tau_w(n)\) incomparabilities. Thus no bound using only \((n,h,w)\) can be improved.

**Corollary 3.5 (chain/antichain lower bounds).**
1. If \(F\) contains a chain of length \(\ell\) and \(G\) has height \(h\), then every injection of \(F\) into \(G\) has at least \(\binom{\ell}{2}-\tau_h(\ell)\) disagreements among the pairs of that chain.
2. If \(F\) contains an antichain of size \(a\) and \(G\) has width \(w\), every injection has at least \(\binom{a}{2}-\tau_w(a)\) disagreements among the pairs of that antichain.

In particular, an \(n\)-chain and an \(n\)-antichain have \(d=1\) (all pairs disagree: \(e(C_n)=\binom n2\), \(\tau_1(n)=0\)); for a four-event fabric containing a 4-chain, encoding it by a height-2 fabric forces at least \(\binom42-\tau_2(4)=6-4=2\) disagreements among those pairs (\(d\ge 1/3\) when all four pairs are counted against \(\binom42=6\)).

**Corollary 3.6 (ordering fraction and Myrheim–Meyer stability).** For equal-size fabrics, \(|r(F)-r(G)|=|e(F)-e(G)|/\binom n2\le d(F,G)\). Hence bounded order distortion changes the ordering fraction by at most the distortion budget. In the manifold-like ensemble where Surya's \(f_0(d)\) relates the expected ordering fraction to dimension (Surya 2019, Eq. (18), p. 28), a bounded distortion can shift the inferred dimension only by the corresponding change in \(r\); locally where \(d\mapsto r(d)\) is invertible this is bounded by the inverse slope. No uniform dimension stability is claimed over all dimension ranges or for non-manifold-like fabrics.

**Exact small values (exhaustive check).** Over all \(16\) unlabeled posets on four elements (from \(219\) labelled posets), the metric gives:
\[
\begin{array}{c|c|c}
F & G & d(F,G)\\ \hline
C_4\ (\text{4-chain}) & A_4\ (\text{4-antichain}) & 1\\
C_4 & \text{diamond }D & 1/6\\
C_4 & P_1\ (\text{4-crown}) & 1/3\\
A_4 & P_1 & 2/3\\
A_4 & D & 5/6\\
P\ (\text{1 min}\to 3\text{ max}) & Q\ (\text{3 min}\to 1\text{ max}) & 1/2
\end{array}
\]
For \(C_4,D\): \(e(C_4)=6\), \(e(D)=5\), \(\tau_3(4)=5\), giving the matching lower bound \(1/6\). For \(C_4,P_1\): \(e=6\) vs \(4\), \(\tau_2(4)=4\), matching \(1/3\). For \(A_4,P_1\): \(e=0\) vs \(4\), matching \(2/3\). For \(P,Q\): \(e=3\) both, so Propositions 3.3 and 3.4 give only \(0\); the exact value \(1/2\) shows these counting invariants are not complete, and that structural information beyond \((e,h,w)\) is needed. All values were verified by exhaustive enumeration (Section 7).

### 3.2 Gadget refinement: structured replacement of events

**Definition 3.7 ((s,r)-refinement).** Let \(F,G\) be finite fabrics. A surjection \(\pi:\mathcal E_G\to\mathcal E_F\) is an *(s,r)-refinement* if:
1. \(1\le |\pi^{-1}(x)|\le s\) for all \(x\in\mathcal E_F\);
2. each fiber \(\pi^{-1}(x)\) has height at most \(r\);
3. for distinct \(x,y\in\mathcal E_F\): \(x<y\) iff every \(g\in\pi^{-1}(x)\) and \(h\in\pi^{-1}(y)\) satisfy \(g<h\); and if \(x\parallel y\), no element of \(\pi^{-1}(x)\) is comparable with any element of \(\pi^{-1}(y)\).

Thus \(G\) is obtained by replacing each event of \(F\) by a gadget of at most \(s\) events and internal height at most \(r\), with complete causal precedence between comparable blocks and complete independence between incomparable blocks. This is a causal-fabric analogue of the block-substitution/rescaling used in cellular-automaton bulking (Delorme–Mazoyer–Ollinger–Theyssier 2011, §1.1 PCS transforms and Definitions 2.1–2.3, arXiv:1001.5471v2 pp. 3–6), without a supplied global time.

**Proposition 3.8 (resource scaling under refinement).** If \(G\) is an \((s,r)\)-refinement of \(F\), then
\[
|G|\le s|F|,\qquad h(G)\le r\,h(F),\qquad w(G)\le s\,w(F),
\]
and for every \(g\le h\) in \(G\), \(|[g,h]_G|\le s\,|[x,y]_F|\) where \(x=\pi(g),y=\pi(h)\). Consequently, any refinement between given fabrics must satisfy
\[
s\ge \max\!\Bigl(\frac{|G|}{|F|},\frac{w(G)}{w(F)},\sup_{x\le y}\frac{|[g,h]_G|}{|[x,y]_F|}\Bigr),\qquad
r\ge \frac{h(G)}{h(F)}.
\]
If \(r=1\) (all fibers are antichains), then \(h(G)=h(F)\) and cover-graph distances between distinct blocks are preserved exactly while cardinality and width scale by at most \(s\) (spatial replication with no temporal dilation). If \(s=1\), then \(G\cong F\).

*Proof.* Cardinality and fiber conditions are immediate. A chain in \(G\) meets a nondecreasing sequence of blocks in \(F\) (if \(g<h\), then \(\pi(g)\leq\pi(h)\); blocks cannot go down), and within a block contributes at most \(r\) elements; hence its length is at most \(r\,h(F)\). An antichain in \(G\) has at most \(s\) elements per block, and its blocks must be pairwise incomparable in \(F\); hence size at most \(s\,w(F)\). For an interval, \(g\leq z\leq h\) implies \(\pi(g)\leq\pi(z)\leq\pi(h)\), so the interval is contained in at most \(s\) elements per block of \([x,y]_F\). The \(r=1\) distance statement follows because for a cover \(x\prec y\) in \(F\) every lift \(g\in\pi^{-1}(x)\), \(h\in\pi^{-1}(y)\) is a cover in \(G\) (no intermediate block exists, and fibers are antichains), so cover paths lift and project. \(\square\)

Refinement profiles compose multiplicatively: if \(H\) is an \((s_2,r_2)\)-refinement of \(G\) and \(G\) an \((s_1,r_1)\)-refinement of \(F\), then \(H\) is an \((s_1s_2,r_1r_2)\)-refinement of \(F\). Thus refinement is a graded preorder. For finite fabrics, mutual refinement forces equal cardinality and singleton fibers, hence \(G\cong F\); refinement is a resource-monotone partial order up to isomorphism, not a source of nontrivial equivalence classes. The nontrivial equivalence classes arise from local/operational equivalence and coarse equivalence.

**Example 3.9 (covering is not refinement).** The covering \(P_k\to P_1\) does **not** satisfy Definition 3.7: fibers over a minimum and maximum of \(P_1\) are not completely cross-comparable in \(P_k\) (each minimum of \(P_k\) is below only two maximal elements in total, not all \(k\) maxima in the opposite fiber). Its width ratio is \(w(P_k)/w(P_1)=k\to\infty\), and its cardinality ratio is \(k\to\infty\). So a local isomorphism can hide unbounded global width; a bounded \((s,r)\)-refinement cannot. These two notions of "equivalent substructure" are genuinely different.

### 3.3 Coarse distortion: quasi-isometry of causal fabrics

For infinite connected locally finite fabrics, define the *cover graph* \(\mathrm{Cov}(F)\) with vertex set \(\mathcal E_F\) and an undirected edge \(\{x,y\}\) whenever \(x\prec y\) or \(y\prec x\). Let \(d_F\) be graph distance in \(\mathrm{Cov}(F)\). This is intrinsic arithmetic of the causal order (no physical metric). Assume uniformly bounded degree.

**Definition 3.10 (quasi-isometry; Gromov 1993).** A map \(f:\mathcal E_F\to\mathcal E_G\) is a \((\lambda,c)\)-quasi-isometric embedding (\(\lambda\ge 1\), \(c\ge 0\)) if
\[
\lambda^{-1}d_F(x,y)-c\le d_G(f(x),f(y))\le \lambda d_F(x,y)+c
\]
for all \(x,y\in\mathcal E_F\). It is a quasi-isometry if additionally there is \(D>0\) such that every element of \(G\) lies within \(d_G\)-distance \(D\) of \(f(\mathcal E_F)\). Being quasi-isometric is an equivalence relation on connected uniformly bounded-degree fabrics.

**Proposition 3.11 (growth and asymptotic dimension are coarse invariants).**
1. Define the ball-growth function \(\beta_F(r)=|B_F(x_0,r)|\) for a basepoint \(x_0\). If connected uniformly bounded-degree fabrics \(F,G\) are quasi-isometric, then there are constants \(A\ge1\), \(B\ge0\) such that
\[
\beta_F(r)\le A\,\beta_G(Ar+B),\qquad \beta_G(r)\le A\,\beta_F(Ar+B)
\]
for all \(r\). Hence polynomial-growth degree (when polynomial) and the class {linear, polynomial degree \(d\), exponential/intermediate} are quasi-isometry invariants.
2. The asymptotic dimension \(\operatorname{asdim}\) is a quasi-isometry invariant (Gromov 1993; for an accessible statement see Hamann, Proposition 3.2).

*Proof sketch of (1).* If \(f\) is a \((\lambda,c)\)-quasi-isometry with coarse inverse \(g\), choose basepoints \(x_0,y_0\) at bounded distance from \(f(x_0)\). Then \(f(B_F(x_0,r))\subseteq B_G(y_0,\lambda r+c+D)\). Conversely, coarse surjectivity gives \(B_G(y_0,r)\subseteq N_D\bigl(f(B_F(x_0,\lambda' r+c'))\bigr)\) for suitable \(\lambda',c'\) from a coarse inverse. Uniform bounded degree bounds the size of \(N_D(S)\) by a constant times \(|S|\), and \(|f(S)|\le|S|\), giving the two inequalities. \(\square\)

**Examples separating coarse classes.**
- *Line \(\mathbb Z\)* (chain): cover graph is a path, \(\beta(r)=2r+1\), \(\operatorname{asdim}=1\).
- *2D causal lattice* \(L=\{(t,x)\in\mathbb Z^2:t\equiv x\pmod 2\}\) with \((t,x)\le(t',x')\) iff \(t'-t\ge|x'-x|\): covers are \((t,x)\prec(t+1,x\pm1)\); under coordinates \(u=(t+x)/2,v=(t-x)/2\) the cover graph is \(\mathbb Z^2\). Thus \(\beta(r)\asymp r^2\) and \(\operatorname{asdim}=2\).
- *Infinite binary ancestry tree* \(B\): events are finite binary words, \(s<t\) iff \(s\) is a proper prefix of \(t\); cover graph is the rooted binary tree. \(\beta(r)\) grows exponentially, while \(\operatorname{asdim}=1\) (trees have asymptotic dimension at most 1).

No two of these three fabrics are quasi-isometric: the line and the tree have different growth type (linear vs exponential), the lattice has growth degree 2 and asymptotic dimension 2, vs degree 1 / dimension 1 for the others. Therefore **bounded-distortion coarse simulation cannot change effective growth type or asymptotic dimension**; any attempt to simulate a 2D causal lattice by a 1D chain, or an exponentially branching causal fabric by a linear one, requires unbounded \((\lambda,c)\) distortion. This is a sharp statement about equivalence classes of infinite causal fabrics: quasi-isometry classes are coarser than isomorphism but still detect effective dimension/growth, while view equivalence (Section 2.2) does not.

**Finite local-volume lower bound.** For a ball \(B_F(x_0,r)\) of volume \(V\) in a bounded-degree fabric, if \(G\) has every ball of radius \(\lambda r+c\) of volume at most \(M\), then a \((\lambda,c)\)-quasi-isometric embedding with fibers in each ball of size at most \(k\) requires \(V\le kM\). For injective encodings \(k=1\), this directly bounds finite local volume distortion by ball-growth mismatch. Thus growth arguments also yield finite lower bounds on distortion, not only asymptotic ones.

### 3.4 Behavioral budgets

Combining Section 2.3 with the locality of views: if a protocol with causal depth budget \(t\) probes a root event, its outcome is determined by the rooted depth-\(t\) view. Therefore equal rooted depth-\(t\) views imply indistinguishability by every such protocol (Yamashita–Kameda Lemma 5; Krebs–Verbitsky §1). Krebs–Verbitsky's Theorem 3.2 and its incidence transfer (Section 2.3) show a linear lower bound on the budget needed to distinguish different structural classes: for \(n\)-vertex graph-like fabrics, some pairs have identical rooted views through depth \(2n-16\sqrt n\). This is a *behavioral* lower bound on distortion: the observer cannot compress the required causal depth below linear in the worst case, even with unbounded local memory, because the difference between the two structures lies beyond its horizon.

---

## 4. Replacement, contextual equivalence, and equivalence classes

### 4.1 Interface replacement

Let \(F,F'\) be finite fabrics with labelled interface \(\partial\). Call \(F'\) a *\(\partial\)-replacement* of \(F\) in context \(C[\cdot]\) if \(C[F]\) and \(C[F']\) are glued along \(\partial\). By Proposition 2.3:
- If the observation is the outer-interface trace language, then the outer trace language equals the set of all linear extensions of the induced order on the outer interface. That induced order depends on the filling only through causal paths entering and leaving via \(\partial\); hence if \(F|_\partial\cong F'|_\partial\) fixing \(\partial\), then \(C[F]\equiv_O C[F']\) for every context \(C\) gluing only along \(\partial\). Any two fillings with the same interface are interchangeable at the interface, regardless of how many hidden events they contain.
- If the observation includes interval sizes, causal depth, timing, or parallel-path counts, this collapse fails; then the appropriate comparison is the bounded-distortion machinery of Section 3.

A *resource profile* of the replacement \(F\mapsto F'\) can be taken as the tuple of ratios of cardinality, height, width, and interval sizes. For finite \(F\), there are only finitely many isomorphism classes of fabrics with at most \(N\) events. Therefore **bounded-profile admissible replacements form a finite set up to isomorphism**, whereas unbounded-profile trace-equivalent replacements form an infinite set (add arbitrarily large hidden interiors). The profile makes "equivalent computational substructure with bounded resource distortion" precise relative to an interface and an observation algebra.

### 4.2 Simulation preorders are not unique

The literature on cellular automata makes the same structural point in a synchronous, supplied-time setting. Delorme, Mazoyer, Ollinger and Theyssier (2011) define three bulking simulations: injective \(A\sqsubseteq_i B\) via a sub-automaton after rescaling, surjective \(A\sqsubseteq_s B\) via a quotient after rescaling, and mixed \(A\sqsubseteq_m B\) via a quotient of a sub-automaton (Definitions 2.1–2.3, pp. 5–6). All three are quasi-orders (Theorem 2.2, p. 6); the injective and surjective relations are incomparable (Theorem 2.4, p. 8); the induced equivalences \(\sim_i,\sim_s,\sim_m\) are distinct; every class contains a representative with a quiescent state and a representative of radius 1 (Theorem 2.3, p. 7). Thus even where a global time and uniform lattice are supplied, there is no unique simulation preorder; equivalence classes depend on whether one allows injection, projection, or mixed rescaling. Our three finite/infinite notions above (order distortion, gadget refinement, quasi-isometry) are the no-global-time counterparts of this plurality.

### 4.3 Summary table of notions and their invariants

| Notion | Relation / data | Non-isomorphic witnesses | Preserved / controlled | Fails to preserve |
|---|---|---|---|---|
| Structural isomorphism | bijective order embedding | — | all order invariants | — |
| Covering / universal-cover view | common cover | \(P_2,P_3\) | height, local cones, rooted universal covers | cardinality, width, embeddability |
| Depth-\(t\) view | truncated rooted cover | Krebs–Verbitsky pairs (transferred) | all \(t\)-round local protocols | finer global structure until depth \(\sim n\) |
| Interface trace | induced subfabric on \(\partial\) | chain vs diamond filling | induced order on \(\partial\) | hidden interior size/depth |
| Ordering fraction + linext count | \(r(F),L(F)\) | \(P,Q\) | order invariants | complete structure |
| Order-distortion ball \(d\le\delta\) | pairwise status metric | exact small pairs (Section 3.1) | comparability counts, \(r\) within \(\delta\) | not an equivalence relation at fixed \(\delta\) |
| \((s,r)\)-refinement | gadget substitution | strictly resource-monotone | \(|E|,h,w\), intervals bounded by \(s,r\) | covering-like local equality |
| Quasi-isometry | Hasse-graph coarse equivalence | \(\mathbb Z\), \(L\), binary tree | growth type, asdim, coarse volume | local detail, finite structure |
| Statistical causal-model equivalence (analogy) | same observational CI structure | chain vs fork DAGs (Verma–Pearl) | observational distribution | interventional direction |

### 4.4 Bearing on the central question

E3 does not construct generative computation itself, but it constrains any claim that a causal fabric supports computation independently of presentation:

- **Identity of computable objects is interface- and resource-relative.** A fabric can contain an embedded computation whose behavior is preserved under replacement of hidden substructures by arbitrarily different interiors, provided the replacement is only observed through a boundary and no resource (depth, count, timing) is exposed. "Same computation" therefore cannot be read as structural identity of its entire causal fabric.
- **Local equivalence can hide unbounded resources.** Coverings such as \(P_k\to P_1\) are locally indistinguishable but have unbounded cardinality and width. Any claim that a fabric's computational capacity is determined by its local causal structure alone must exclude such coverings or impose global resource bounds.
- **Coarse invariants are the robust global constraints.** Growth type and asymptotic dimension are preserved only under bounded-distortion coarse equivalence, not under locality alone. If a causal fabric is to host coherent extended computation, the resources relevant to persistence (causal depth, volume growth, fan-in/fan-out, width) must be invariant under whatever simulation/replacement relation is claimed to preserve the computation. Bounded-distortion equivalence is the precise sense in which a fabric can be "replaced by an equivalent one" without changing those resources.
- **Open architectural question (hypothesis).** One may conjecture that generativity requires causal fabrics that are *not* rigid under bounded-distortion replacement: there should exist nontrivial admissible replacements of persistent substructures within bounded resource profiles (repair, redundancy, alternative encodings), while the effective coarse invariants remain stable. Conversely, a fabric with no nontrivial bounded-profile replacements in any context would be unable to support structural self-maintenance under local damage. This is a program-level hypothesis suggested by the E3 framework, not a theorem established here.

---

## 5. Unresolved questions

1. **No canonical simulation notion.** Is there a categorical formulation (e.g., in terms of open causal fabrics, spans, or bicategories) that unifies injections, coverings, refinements, quasi-isometries and behavioral budgets as morphisms with resource profiles? Current evidence from CA bulking says multiple inequivalent preorders are unavoidable, but a general classification is missing.
2. **Dynamics and generators.** This note compares static causal fabrics. A computational fabric also has local rules, state, or constraints whose evolution yields the fabric. How do simulation maps of fabrics lift to simulation maps of local rules, and what is the additional distortion? The CA bulking definitions are the closest precedent but assume a supplied synchronous time.
3. **Exact complexity of poset-view distinguishability.** Krebs–Verbitsky's linear lower bound is for undirected graphs. Does the same \(\Theta(n)\) depth lower bound hold for arbitrary locally finite posets under causal views? Our incidence transfer gives examples, but not a characterization of the worst-case depth over all \(n\)-event posets.
4. **Operational algebra of interfaces.** We analyzed interface trace equivalence and bounded-resource refinements separately. A full congruence theorem for arbitrary interventional observation algebras (including adaptive probes, memory, and probabilistic outcomes) is not established.
5. **Manifold-like coarse geometry.** Do bounded-order-distortion classes of causal sets have a meaningful continuum limit related to Gromov–Hausdorff or causal-set Hauptvermutung? The Myrheim–Meyer estimator is statistical; a deterministic distortion theorem connecting finite order distortion to Lorentzian geometry is open. This is where E3 meets the necessary-geometry program.
6. **Computational capacity vs. coarse invariants.** Is there a universal-computation or generativity threshold expressible purely in terms of growth/asdim/width/depth? Or do different fabrics with the same coarse invariants differ in computational power? No answer is claimed here.

---

## 6. Sources consulted (primary, with exact locations)

1. S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* **22**, 5 (2019); arXiv:1903.11544v2; DOI 10.1007/s41114-019-0023-1. Used: definition of causal set as locally finite poset; order invariants independent of labelling (§4, p. 27); ordering fraction Eq. (14), p. 27; Myrheim–Meyer \(f_0(d)\) Eq. (18), p. 28; longest-chain timelike distance §4.3, pp. 31–32; Hawking–King–McCarthy–Malament Theorem 1, p. 9; Appendix A definitions.
2. J. A. Barmak and E. G. Minian, "A note on coverings of posets, \(A\)-spaces and polyhedra," *Homology, Homotopy and Applications* **18**(1), 143–150 (2016); author PDF: https://mate.dm.uba.ar/~jbarmak/note_on_coverings.pdf. Used: universal cover existence (p. 2); Definition 5 (categorical covering, p. 3); Proposition 6 (covers of preorders are preorders, p. 3); Remark 8 (poset covering = surjective with \(\downarrow,\uparrow\) bijections, p. 3); Proposition 9 (topological = categorical, pp. 3–4); Corollary 11 (finite-chain preimages, p. 4); Theorem 13 (coverings of posets ↔ coverings of order complexes, p. 6).
3. M. Yamashita and T. Kameda, "Computing on anonymous networks: Part I — Characterizing the solvable cases," *IEEE Transactions on Parallel and Distributed Systems* **7**(1), 69–89 (1996), DOI 10.1109/71.481599; author PDF: https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf. Used: Definition 1 (view, PDF p. 6); Lemma 1 (view similarity, pp. 6–8); Lemma 3 (Norris's depth \(n-1\) bound, PDF p. 10); Proposition 3 and Definition 2 (symmetricity divides \(n\), PDF p. 9); Lemma 5 (view captures all exchanged information, PDF pp. 11–12); Proposition 1 and Theorems 1–3 (information regimes and solvable classes, PDF pp. 7, 13–16).
4. A. Krebs and O. Verbitsky, "Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth," *LICS 2015*, pp. 689–700; arXiv:1407.3175v2. Used: Angluin's cover-indistinguishability observation and \(T(n)\) formulation (§1, pp. 2–3); Lemmas 2.4, 2.7, 2.8 (common covers, depth \(2n-1\), color refinement, pp. 6–9); Theorem 3.2 (depth \(2n-16\sqrt n\) agreement without isomorphism, p. 11); Corollary 3.6 (stabilization on disjoint union, p. 14); abstract bounds for color refinement and quantifier depth. Norris's \(n-1\) result is cited here as reported by Krebs–Verbitsky; Norris's original paper was not independently read: N. Norris, "Universal covers of graphs: Isomorphism to depth \(n-1\) implies isomorphism to all depths," *Discrete Applied Mathematics* **56**(1), 61–74 (1995).
5. M. Delorme, J. Mazoyer, N. Ollinger and G. Theyssier, "Bulking II: Classifications of cellular automata," *Theoretical Computer Science* **412**(30), 3881–3905 (2011); arXiv:1001.5471v2. Used: §1.1 PCS transforms \(\langle m,\tau,T,s\rangle\) and grouping (pp. 3–4); §2.1 sub-automaton/quotient and Theorem 2.1 (pp. 4–5); Definitions 2.1–2.3 (injective/surjective/mixed simulation, pp. 5–6); Theorem 2.2 (quasi-orders, p. 6); Theorem 2.3 (normal forms, p. 7); Theorem 2.4 (incomparability of injective and surjective simulations, p. 8).
6. T. Verma and J. Pearl, "Equivalence and synthesis of causal models," *Proceedings of the Sixth Conference on Uncertainty in Artificial Intelligence (UAI 1990)*, pp. 255–270; arXiv:1304.1108. Used: abstract definition of experimental equivalence; Lemma 1; Theorem 1 (same links and uncoupled head-to-head nodes; arXiv PDF p. 222 / UAI p. 256); Figure 1 examples.
7. M. Gromov, "Asymptotic invariants of infinite groups," in *Geometric Group Theory, Vol. 2* (Sussex, 1991), London Mathematical Society Lecture Note Series **182**, Cambridge University Press, 1993, pp. 1–295. Used for quasi-isometry and coarse invariants (growth, asymptotic dimension). Accessible statement of quasi-isometry invariance of asymptotic dimension in: M. Hamann, "Asymptotic dimension of multi-ended quasi-transitive graphs," Proposition 3.2 (preprint, https://www.math.uni-hamburg.de/home/hamann/papers/AsDim.pdf), citing Gromov [11] and Bell–Dranishnikov.
8. R. P. Dilworth, "A decomposition theorem for partially ordered sets," *Annals of Mathematics* **51**(1), 161–166 (1950). L. Mirsky, "A dual of Dilworth's decomposition theorem," *American Mathematical Monthly* **78**(8), 876–877 (1971). P. Turán, "On an extremal problem in graph theory" (Hungarian), *Matematikai és Fizikai Lapok* **48**, 436–452 (1941). Standard theorems used in Theorem 3.4; short proofs of the needed colouring facts: Mirsky partitions a height-\(h\) poset into \(h\) antichains; Dilworth partitions a width-\(w\) poset into \(w\) chains.

*Novelty note.* We did not locate, in the sources consulted, an existing standard definition of bounded order-distortion between abstract causal fabrics, nor the \(P_k\) crown family as a separation of local view equivalence from embeddability. The definitions and derived results here are offered as formalizations for program E3, not as priority claims. The ingredients are standard (poset coverings, universal covers, Turán bounds, quasi-isometry, CA bulking, causal-set order invariants).

---

## 7. Validation performed

- **Exhaustive finite enumeration (Python, no repository files created).** All strict partial orders on \(n\le4\) were enumerated by assigning \(+,-,0\) to each unordered pair and checking transitivity: \(n=3\) gives \(19\) labelled posets and \(5\) isomorphism classes; \(n=4\) gives \(219\) labelled posets and \(16\) isomorphism classes. For each class, height, width, \(e\), number of linear extensions, numbers of minimal/maximal elements, and the exact minimal order distortion \(D(f)\) over all bijections were computed.
- Verified values reported in the text: \(d(C_4,D)=1/6\), \(d(C_4,P_1)=1/3\), \(d(A_4,P_1)=2/3\), \(d(A_4,D)=5/6\), \(d(C_4,A_4)=1\), \(d(P,Q)=1/2\). At \(n=4\), the 4-tuple \((e,h,w,L)\) collides for \(P,Q\) at \((3,2,3,6)\) and for diamond/stem-fork at \((5,3,2,2)\); adding \(\#\min\) separates \(P\) and \(Q\) (1 vs 3) but not diamond and stem-fork (both 1; their \(\#\max\) differ, 1 vs 2).
- Verified cover property \(P_2\to P_1\) and \(P_3\to P_1\) by checking that \(p\) maps \(\downarrow g\) and \(\uparrow g\) bijectively for every element; \(|P_k|=4k\), \(h=2\), \(w=2k\).

---

*End of E3 report.*
