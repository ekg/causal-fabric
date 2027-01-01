# G3 — Intervention, Experiment, and Reconstruction by an Embedded Observer

*Wave 1 independent angle. Governing documents: `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`.*

## Orientation record

1. **Question addressed.** Given the central question — what a causal fabric must be like for coherent, extended, generative computation — this angle asks what an *embedded, access-limited observer* can identify about its fabric through interventions and experiments, and when two fabrics are operationally indistinguishable.
2. **Alternatives and assumptions.** (i) Passive observation only (views/coverings); (ii) surgical interventions on a fixed causal model (structural causal models, `do`-operations); (iii) probe interventions that add events to a complete fabric (no external time or do-operation). Assumptions are flagged where used: local finiteness, deterministic mechanisms, causal sufficiency, faithfulness, acyclicity, known size, unbounded vs bounded memory, and the existence of a temporal orientation.
3. **Progress, boundary, failure.** Progress is a sharp equivalence/reconstruction theorem or an explicit indistinguishable pair for a specified observer architecture. A boundary is a precise condition under which a global property becomes unidentifiable (coverings, latent confounders, finite access, order-only geometry). Failure is formalising only one convenient model or treating intervention as an automatic oracle.
4. **Avoiding proxy progress.** The goal is not counting protocols or experiments, but locating the exact dependence of identifiability on the architecture’s access, marks, memory, and prior structural assumptions; hence every construction below is paired with an obstruction.
5. **Unresolved.** A general interventional Myhill–Nerode theorem for arbitrary causal posets; a purely event-structural (no-counterfactual) definition of surgical intervention; and how intervention/observation results transfer to indefinite causal order.

## 1. Formal core

### 1.1 Causal fabrics

**Definition 1.1 (fabric).** A causal fabric is a triple \(F=(E,<,\ell)\) where \(E\) is a set of events, \(<\) is a strict partial order (causal dependence), and \(\ell:E\to\Lambda\) assigns local labels/states. It is *locally finite* if every interval \((x,y)=\{z:x<z<y\}\) is finite. No global clock, foliation, metric, spatial lattice, or supplied graph topology is assumed. A *subfabric* is a subset of \(E\) with induced order and labels. Time is the order; a chain is an observer’s internal history.

*Remark.* The continuum/relativistic case is a specialization with additional structure (manifold, distinguishing, temporal orientation); it is not assumed below.

### 1.2 Architectures and intervention protocols

**Definition 1.2 (observer architecture).** An architecture \(A=(O,\chi,\rho,\mathcal{K})\) consists of:
- a finite pointed fabric \(O\) (the observer’s internal causal history) with a boundary interface;
- a finite set \(\chi\) of *intervention patterns*: finite pointed labeled fabrics that may be attached at the interface (control events are distinguished from passive events);
- a finite family \(\rho\) of *readout functions* on finite subfabrics (what the observer can learn);
- a class \(\mathcal{K}\) of finite adaptive protocol trees: at each node one chooses a pattern from \(\chi\) or stops; branches are readout values.

**Definition 1.3 (run and transcript).** A *pointed fabric* is \((F,o)\) with \(o\in E_F\). A protocol \(\pi\in\mathcal{K}\) is evaluated on \((F,o)\) by considering all order- and label-preserving embeddings of the finite accumulated probe pattern into \(F\) that fix the observer’s anchor (in probe semantics), or into the intervention-modified fabric \(F^{do}\) (in surgical semantics). Each embedding produces a readout vector; the *transcript set* \(T_\pi(F,o)\) is the set of all such vectors. For deterministic fabrics it is a singleton.
This is exactly the structure of testing equivalence in concurrency theory: an observer performs tests and records \(T/L\) outcomes (De Nicola & Hennessy 1984, §1; Definitions 1.2.1, 1.2.3, Prop. 1.2.2–1.2.4).

**Definition 1.4 (equivalence, identifiability, reconstruction).** For a fixed \(A\):
- \((F,o)\sim_A(F',o')\) iff \(T_\pi(F,o)=T_\pi(F',o')\) for every \(\pi\in\mathcal{K}\);
- a property \(P\subseteq\{\text{fabrics}\}\) is **\(A\)-identifiable** at \((F,o)\) iff \(P\) is constant on the \(\sim_A\)-class of \((F,o)\);
- \((F,o)\) is **\(A\)-reconstructible** iff every fabric \(A\)-equivalent to \((F,o)\) is isomorphic to \(F\) (as a pointed labeled fabric).

### 1.3 Two intervention semantics (distinction that matters)

- **Probe/extensional semantics (no external time).** The fabric is complete; an intervention is the creation of a new control event inside the fabric, followed by reading events in its causal future. Protocols are finite patterns embedded in \(F\). Nothing is deleted from history; inaccessible events still exist.
- **Surgical/model semantics.** A fabric is a model with local mechanisms (a structural causal model on a poset); an intervention on a target set \(I\) replaces the mechanisms at \(I\) or deletes incoming dependence, yielding \(F^{do(I)}\). This is the setting of Pearl (2009), Hauser & Bühlmann (2012), and Yang et al. (2018).

The two agree for deterministic models when the probe fixes a local value and removes competing incoming causes. Statements below are labeled with the semantics used. *Novelty check:* a direct search for “interventional equivalence on causal posets/fabrics” found no source stating the probe/embedding formalism verbatim; the closest precedents are testing equivalence (De Nicola–Hennessy), views/coverings (Yamashita–Kameda; Casteigts et al.), and interventional Markov equivalence (Hauser–Bühlmann; Yang et al.).

## 2. Passive observation: views, coverings, and an explicit indistinguishable pair

**Result 2.1 (view = causal unfolding; imported).** Model an anonymous port-numbered network \(G\) from an observer vertex \(v\) as the fabric whose events are finite walks starting at \(v\), ordered by prefix, and whose labels are the port numbers and local degrees encountered. Its causal future from \(v\) is the **view** \(T^f(v)\) of Yamashita & Kameda (1996, Definition 1): the infinite rooted labeled tree of all walks from \(v\). Key facts:
- views are rooted universal covers (Boldi & Vigna 2001);
- two nodes cannot be distinguished by any deterministic anonymous message-passing algorithm iff their views are isomorphic (Yamashita & Kameda 1996, Lemma 5; “the view contains all the information an algorithm can use”);
- in a network of \(n\) processors, view isomorphism through depth \(n-1\) implies full view isomorphism (Norris 1995; Yamashita & Kameda 1996, Lemma 3);
- if two finite connected graphs \(G_1,G_2\) cover a common connected base \(D\) (equivalently have isomorphic universal covers), they are passively indistinguishable; if \(G_1,G_2\) are non-isomorphic \(q\)-sheeted connected covers of the same \(D\), no distributed algorithm can recognize the topology of both, even knowing \(n\) (Casteigts, Métivier & Robson 2021, Prop. 1, Prop. 2, Cor. 1; Theorem 5.1 gives the exact uniqueness criterion).

**Construction 2.2 (explicit pair: cube vs. a twisted 8-vertex cover of \(K_4\)).** Let \(D=K_4\) with vertex set \(\{a,b,c,d\}\), spanning-tree edges \(ab,ac,ad\), and chords \(bc,bd,cd\). Take a 2-sheeted \(\mathbb Z_2\)-voltage cover: tree edges preserve sheet; chords \(bc\) and \(bd\) flip sheet; chord \(cd\) preserves sheet. Call the resulting 8-vertex simple 3-regular graph \(H\). Its edges are
\[
a_s b_s,\ a_s c_s,\ a_s d_s \ (s=0,1);\qquad
b_0 c_1,\ b_1 c_0;\quad b_0 d_1,\ b_1 d_0;\quad c_0 d_0,\ c_1 d_1.
\]
Both \(H\) and the cube \(Q_3\) are connected 2-sheeted covers of \(K_4\), hence have isomorphic universal covers (the infinite 3-regular tree) and identical passive views. They are non-isomorphic: \(H\) contains four triangles (e.g. \(a_0c_0d_0\)), while \(Q_3\) is triangle-free. They have the same order \(n=8\). Therefore, by Result 2.1, an observer in the walk fabric with passive local readouts cannot distinguish them, and by Casteigts et al. Prop. 2 no anonymous distributed algorithm can recognize topology for both even with \(n=8\) known. This is an explicit pair for a well-defined architecture \(A_0\) (no intervention, no unique marks).
*Caveat:* if the architecture supplies \(n\) as a prior, \(C_n\) and \(C_m\) (\(n\ne m\)) are distinguished trivially, but the \(Q_3/H\) pair survives because both have \(n=8\).

**Corollary 2.3.** Under \(A_0\), every topology property not constant on rooted-universal-cover classes is non-identifiable; in particular “the fabric is \(Q_3\)” and “the fabric is \(H\)” are both non-identifiable on their respective pointed fabrics. Reconstruction requires an additional condition: \(G\) must be the unique connected symmetric covering of its size of every base it covers (Casteigts et al. 2021, Theorem 5.1), plus a known size bound; otherwise no algorithm exists.

## 3. Interventions refine equivalence

### 3.1 Persistent marks break covering symmetry

**Proposition 3.1 (marking separates cycles).** Extend \(A_0\) by a *persistent mark action*: the observer may label one event \(\star\), and the readout detects whether a reached event carries \(\star\). Consider the walk fabric of a cycle \(C_n\) with compatible port numbering and memory sufficient to count steps. Then for \(n\ne m\), \((F_{C_n},v)\not\sim_{A_{\mathrm{mark}}}(F_{C_m},v')\). Protocol: mark the current event, traverse by repeatedly exiting the port other than the one just used, stop when \(\star\) is encountered again; the number of steps is \(n\) versus \(m\).
*Proof sketch.* The mark is a unique label not preserved by the non-trivial covering \(C_n\to C_d\); in \(F_{C_n}\) the marked event has a unique preimage on the observer’s sheet, so a covering-lifting argument no longer applies. \(\square\)
*Boundary:* a finite-state observer without a counter cannot count cycles longer than its state capacity; there will still be \(n\ne m\) giving identical transcripts. Unbounded local memory is an explicit assumption.

### 3.2 Surgical interventions on causal DAGs (imported characterization)

Specialize the fabric to a finite acyclic structural causal model on a variable set \([p]=\{1,\dots,p\}\), with a conservative family \(\mathcal I\) of perfect intervention targets (Hauser & Bühlmann 2012, Definition 6: every variable is left unintervened in at least one experiment).

**Theorem 3.2 (Hauser & Bühlmann 2012, Theorem 10).** For DAGs \(D_1,D_2\) on \([p]\) and conservative \(\mathcal I\), the following are equivalent:
(i) \(D_1\sim_{\mathcal I}D_2\) (same interventional distributions \(M_{\mathcal I}(D_1)=M_{\mathcal I}(D_2)\));
(ii) for all \(I\in\mathcal I\), \(D_1(I)\sim D_2(I)\) in the observational sense;
(iii) for all \(I\in\mathcal I\), \(D_1(I),D_2(I)\) have the same skeleton and v-structures;
(iv) \(D_1,D_2\) have the same skeleton and v-structures, and \(D_1(I),D_2(I)\) have the same skeleton for all \(I\).
Here \(D(I)\) deletes edges into vertices in \(I\).

**Corollary 3.3 (edge identifiability).** If some \(I\in\mathcal I\) contains exactly one endpoint of an edge \(a-b\), that edge’s orientation is \(\mathcal I\)-essential (Hauser & Bühlmann 2012, Cor. 13); the \(\mathcal I\)-essential graph (Def. 11) uniquely represents the class. In particular, singleton interventions on all vertices (or on all but one) make every edge essential, so the DAG is reconstructible. Partial families leave exactly the \(\mathcal I\)-Markov equivalence class as the boundary of identifiability.

**Theorem 3.4 (general/soft interventions; Yang, Katcoff & Uhler 2018).** Augment a DAG \(G\) with intervention vertices \(\zeta_I\) and edges \(\zeta_I\to i\) for \(i\in I\), forming the \(\mathcal I\)-DAG. With observational data included (\(\emptyset\in\mathcal I\)), \(G_1,G_2\) are \(\mathcal I\)-Markov equivalent iff their \(\mathcal I\)-DAGs have the same skeleton and v-structures (Thm. 3.9); for conservative \(\mathcal I\) without observational data, the criterion uses \(\tilde{\mathcal I}_I=\{\emptyset,\{I\cup J\}_{J\ne I}\}\) (Thm. 3.14). When \(\emptyset\in\mathcal I\), general and perfect interventions give the same class (Cor. 3.12).

**Active design.** Eberhardt et al. (2005) and Eberhardt (2008) supply target-choice algorithms for complete identification (as summarized in Hauser & Bühlmann 2012, §1.1). Eberhardt (2013, Appendix 1) proves that under causal Markov, faithfulness and acyclicity alone, \(n\) experiments are in the worst case necessary to discover the causal structure among \(n\) variables, with intervention sets of size at least \(n-i\). Thus reconstruction is not free: it consumes a separating family of interventions.

### 3.3 What interventions do not fix: latent structure

**Result 3.5 (experimental indistinguishability despite exhaustive single interventions; Eberhardt 2013).** In the 3-observed-variable system with latent \(u,v\) (Fig. 2 of Eberhardt 2013), the binary parameterizations PM1 and PM2 produce identical passive distributions and identical distributions under every single-variable surgical intervention on \(x\), \(y\), or \(z\), yet differ in the presence of the edge \(x\to z\); they are distinguished only by a double intervention on \(x\) and \(y\). The parameterization PM3 is identical to PM2 for *every* experiment intervening on subsets of the observed variables \(\{x,y,z\}\), while differing in the structure relative to the larger set \(\{x,y,z,u,v\}\). Hence no architecture that can only read and intervene on the observed events can identify the full fabric, even with exhaustive experimentation on those events.
*Qualification:* the obstruction is not universal. Eberhardt (2013, p. 9) reports that under linearity (any non-degenerate error distribution) single-variable interventions suffice even without causal sufficiency (Eberhardt et al. 2010), and special discrete families (noisy-OR; Hyttinen et al. 2011) also restore identifiability. Structural assumptions and intervention families trade off against one another.

## 4. Limits: access, orientation, and geometry

### 4.1 Access-limited pairs

**Proposition 4.1.** Let \(R_A(F,o)\subseteq E_F\) be the union of all events occurring in any run of an \(A\)-protocol on \((F,o)\). If an isomorphism of pointed subfabrics \(R_A(F,o)\cong R_A(F',o')\) intertwines all interventions and readouts, then \((F,o)\sim_A(F',o')\). Consequently any property depending only on events outside \(R_A\) is not \(A\)-identifiable.
*Example.* Let \(F\) be a finite pointed chain, and \(F'\) the same chain plus a causally disconnected copy of a 2-event chain. No protocol can read the extra copy, so the pointed fabrics are equivalent. (The example is trivial but it is the exact formal boundary corresponding to a causal diamond or horizon; it rules out any general theorem claiming that internal experiment alone recovers the whole fabric.)

### 4.2 Orientation-blind architectures

If the readout sees only the symmetric comparability relation (whether two events are causally related) and cannot tell past from future, then a poset \(F\) and its dual \(F^{op}\) have identical readouts under every protocol that uses only comparability and unordered labels: \((F,o)\sim_A(F^{op},o)\). If the observer’s own chain supplies a direction (past vs. future), the dual may be distinguishable. This is an architecture-dependent ambiguity, not a claim that time orientation is generally unobservable. It connects to the fact that causal-order reconstruction theorems assume temporal orientation (Malament 1977; see §4.3).

### 4.3 Geometry from order: scale is not supplied

**Result 4.2 (continuum; Malament 1977; survey Prop. 15).** Let \((M,g)\), \((M',g')\) be temporally oriented relativistic spacetimes that are both future- and past-distinguishing, and let \(\phi:M\to M'\) be a causal isomorphism (a bijection preserving the chronological relation \(p\ll q\) in both directions). Then \(\phi\) is a diffeomorphism and preserves \(g\) up to a smooth conformal factor. The hypotheses matter: without them the conclusion fails (causally degenerate spacetimes give arbitrary bijections), and it fails if only past- or only future-distinguishability is assumed (Malament 1977 counterexample, noted in the survey). The scale factor is not fixed: conformally equivalent metrics have the same causal order; clocks/proper time are needed to fix it (survey Prop. 3; P2).
**Discrete case.** For causal sets, the order alone directly encodes timelike precedence, not a spacelike interval; Rideout & Wallden (2009) show that a naive order-only spacelike distance proposal fails and propose order-plus-counting constructions (volume distance from the number of elements in an interval), with numerical evidence in finite Minkowski regions; recovery of the full metric remains open and the causal-set Hauptvermutung is unresolved. Counting events in intervals is an additional resource (volume), not a consequence of order alone.
**Observer chains.** Knuth & Bahreyni (2014) derive Minkowski interval structure by quantifying a causally ordered event set relative to an embedded observer chain, under coordination/valuation assumptions. This is a useful precedent for treating the observer as a subfabric rather than an external frame, but its Lorentzian conclusion depends on those assumptions and is not a general reconstruction theorem for arbitrary fabrics.

## 5. Conditions for reconstruction (synthesis)

Combining §§2–4, a pointed fabric \((F,o)\) is reconstructible by architecture \(A\) when all of the following hold (each is necessary in the examples above; jointly sufficient only within the stated model class):
- **(R1) Access.** Every event needed to fix the property lies in the \(A\)-protocol hull \(R_A(F,o)\) (otherwise Prop. 4.1).
- **(R2) Separation.** The available intervention patterns separate candidate structures: for DAG models, every edge has an intervention whose target set contains exactly one endpoint (Cor. 3.3), or a characterizing family \(\mathcal I\) is available (Thms. 3.2, 3.4).
- **(R3) Symmetry breaking.** Any covering/automorphism ambiguity among candidate fabrics is broken by persistent, detectable marks (Prop. 3.1; otherwise Result 2.1 and Construction 2.2 leave a proper covering indistinguishable).
- **(R4) Sufficient structural assumptions.** Either causal sufficiency, faithfulness, acyclicity, and a known size/structure bound hold, or the remaining equivalence class is accepted as the identifiable object; without causal sufficiency, latent structure can be experimentally invisible (Result 3.5).
- **(R5) Scale/clock and orientation resources.** Recovering geometry beyond conformal structure requires a clock/proper-time or volume-count resource, and reconstructing order requires a temporal orientation or an architecture that breaks order-dual symmetry (Results 4.2, §4.2).
Within finite DAG models, (R2)+(R4) reduce to the graph-theoretic \(\mathcal I\)-essential-graph test; within anonymous networks, (R1)+(R3) reduce to uniqueness of the connected symmetric covering of known size (Casteigts et al. Theorem 5.1).

## 6. Consequence for the central question

From this angle, coherent extended computation by an embedded observer requires the fabric to provide (i) *persistent, distinguishable events* that can serve as marks and landmarks, (ii) *causal reachability* between the observer’s interventions and the events to be read, and (iii) *asymmetric structure* that breaks covering and automorphism symmetries. A fabric that is homogeneous enough to make an observer’s interventions invisible (deep coverings, perfect symmetry) supports computation locally but prevents the observer from reconstructing the global organization that sustains it. Conversely, the ability to create new persistent distinctions — a non-passive intervention — is exactly what converts an inaccessible quotient into an identifiable fabric. This suggests a necessary condition on generative fabrics: they must admit *markable, composable interventions*, not merely passive observation, if an embedded subsystem is to identify and maintain extended structure. This is an interpretation of the theorems above, not an additional theorem.

## 7. Unresolved questions

1. Is there a general interventional Myhill–Nerode theorem for arbitrary locally finite causal posets: characterize the coarsest architecture \(A\) that reconstructs \(F\) from a given family of allowed marks/probes?
2. Can surgical intervention (deleting incoming causal edges) be defined *within* a complete event structure without a counterfactual model, or is it necessarily a model-relative operation? (The probe semantics and the SCM semantics diverge here.)
3. How do bounded memory, bounded local state, and finite protocol depth interact with covering indistinguishability (e.g. finite-state versions of Prop. 3.1)?
4. Does the \(Q_3/H\)-type covering ambiguity persist under all *local* markings, or does every non-isomorphic covering pair have a marking protocol that separates it? Conjecture: a single persistent mark separates any two finite connected covers that are not isomorphic as pointed covers, but the required exploration may need unbounded memory.
5. Which of these results survive indefinite causal order or probabilistic/non-classical operational theories, where interventions may not have a fixed causal past?

## 8. References checked (primary sources; theorem/page locators)

- R. De Nicola and M. C. B. Hennessy, “Testing equivalences for processes,” *Theoretical Computer Science* **34** (1984) 83–133. §1 general observer/test framework; Definitions 1.2.1, 1.2.3; Prop. 1.2.2–1.2.4. PDF: https://www.cmi.ac.in/~madhavan/courses/concurrency2019/literature/denicola-hennessy-tcs84.pdf
- M. Yamashita and T. Kameda, “Computing on anonymous networks: Part I — Characterizing the solvable cases,” *IEEE Trans. Parallel and Distributed Systems* **7**(1) (1996) 69–89. Definition 1 (view), Definition 2 (symmetricity), Lemma 3 (Norris), Lemma 5. DOI: 10.1109/71.481599. PDF: https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf
- N. Norris, “Universal covers of graphs: Isomorphism to depth \(n-1\) implies isomorphism to all depths,” *Discrete Applied Mathematics* **56**(1) (1995) 61–74. https://www.sciencedirect.com/science/article/pii/0166218X93E0133J
- P. Boldi and S. Vigna, “An effective characterization of computability in anonymous networks,” DISC 2001, LNCS 2180, 33–47. DOI: 10.1007/3-540-45414-4_3. PDF: https://vigna.di.unimi.it/ftp/papers/Effective.pdf
- A. Casteigts, Y. Métivier and J. M. Robson, “Revisiting the role of coverings in anonymous networks: Spanning tree construction and topology recognition,” arXiv:2101.01409v2 (2021). Prop. 1, Prop. 2, Cor. 1, Theorem 4.1, Theorem 5.1. https://arxiv.org/abs/2101.01409
- A. Hauser and P. Bühlmann, “Characterization and greedy learning of interventional Markov equivalence classes of directed acyclic graphs,” *JMLR* **13** (2012) 2409–2464. Definition 6, Theorem 10, Cor. 13, Definition 11. https://jmlr.csail.mit.edu/papers/volume13/hauser12a/hauser12a.pdf
- K. Yang, A. Katcoff and C. Uhler, “Characterizing and learning equivalence classes of causal DAGs under interventions,” arXiv:1802.06310v3 (2018/2019). Definitions 3.4, Theorem 3.9, Cor. 3.12, Theorem 3.14. https://arxiv.org/abs/1802.06310
- F. Eberhardt, “Experimental indistinguishability of causal structures” (2013). PM1/PM2/PM3 examples; Appendix 1 worst-case \(n\)-experiment theorem; remarks on linearity. https://www.its.caltech.edu/~fehardt/papers/Eberhardt2013a.pdf
- D. B. Malament, “The class of continuous timelike curves determines the topology of spacetime,” *J. Math. Phys.* **18**(7) (1977) 1399–1404. DOI: 10.1063/1.523436. Precise statement and caveats: Malament, “Classical relativity theory,” *Handbook of the Philosophy of Science* vol. 2 (2006), Prop. 15, §3.3. https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf
- D. P. Rideout and S. Wallden, “Spacelike distance from discrete causal order,” *Class. Quantum Grav.* **26** (2009) 155013, arXiv:0810.1768. https://arxiv.org/abs/0810.1768
- K. H. Knuth and N. Bahreyni, “A potential foundation for emergent space-time,” *J. Math. Phys.* **55** (2014) 112501, arXiv:1209.0881. https://arxiv.org/abs/1209.0881
