# ALT_FRAMEWORK_H — Defect-Flow Homology: computation without an event set

*Wave 4, independent alternative framework H. Sources read: `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` only. No prior-wave notes were read. Timeboxed single-pass construction; status labels are used throughout.*

## 0. Orientation record (per AGENTS.md / DIRECTION.md)

- **Question addressed.** What must a fabric be like for sustained, extended, generative computation to exist, when neither an event set nor a global causal order is assumed? This note proposes an answer in which *events are boundary charges of flows*, *order is configuration-relative*, and *persistent organization is a homology class*.
- **Alternatives and assumptions.** Main alternatives: (i) events are primitive and causal order is a primitive partial order; (ii) computation is a sheaf-valued constraint system on an supplied site; (iii) computation is a rewriting system on a supplied graph. Assumptions here: a finite oriented 2-dimensional carrier complex, abelian coefficients, designated ports. These are explicitly declared specializations, not ontology.
- **What counts as advance / boundary / failure.** Advance: a complete gauge-invariant classification of histories by boundary charge plus relative homology, and a construction in which a circulating computation exists with *no events at all* and *no induced global order*. Boundary: exact no-go theorems locating uniqueness, order, and generativity limits. Failure: inability to recover nonlinear logic, an embedded observer, or nontrivial autonomous dynamics in a fixed carrier (T5/T6 below).
- **Anti-checklist caution.** Counts of theorems or probes are not the measure. The load-bearing claims are the complete invariant (T2), the event-set non-uniqueness criterion (T3), the causal-order obstruction (T4), and the fixed-carrier no-autonomous-change result (T5). Each is elementary; the framework's value is the reinterpretation, not algebraic novelty.
- **Unresolved.** The carrier is supplied rather than derived; coefficients are linear; the observer is only a boundary port set; generative growth requires changing the carrier, which is not yet modeled.

## 1. The wager: deny the event set and the global order

Standard formulations of causal fabric begin with a set of events and a causal order (a poset, event structure, or causal set), then derive geometry or computation. Framework H inverts this:

> **Primitives are local interfaces and a conserved current through them. There is no primitive set of events and no primitive causal order. An event is a boundary charge of a current at a port; a causal order is a property of a chosen acyclic current, not of the fabric.**

The proposal is deliberately close to network flow / homology of currents, and shares that mathematics with standard conservation-law mechanics. Its distinctive commitments are (a) event charge is the *derived* object, (b) no history can be reconstructed from its events when the carrier has a cycle, and (c) a persistent computation may have no events and no global time at all.

## 2. Primitives

1. **Carrier.** A finite oriented CW complex \((K,B)\) of dimension \(\le 2\): 0-cells are *sites*, 1-cells *interfaces*, 2-cells *coherence cells*, and \(B\subseteq K^{(0)}\) is a set of **ports** (coupling places for an observer or exterior). \(K\) is not assumed to be a spacetime; cells carry no metric, coordinate, or order.
2. **Coefficients.** An abelian group \(A\) (default \(A=\mathbb{Z}\); \(A=\mathbb{F}\) a field for rank statements).
3. **Chain complex.** \(C_2(K;A)\xrightarrow{\partial_2}C_1(K;A)\xrightarrow{\partial_1}C_0(K;A)\), with \(\partial_1\partial_2=0\).
4. **History / world.** A **flow** \(f\in Z_1(K,B;A):=\{f\in C_1(K;A):\partial_1 f\in C_0(B;A)\}\): a relative 1-cycle, i.e. a current whose only possible sources and sinks are at ports. No component of a history is a set of events.
5. **Local recoding (gauge).** For \(c\in C_2(K;A)\), \(f\mapsto f+\partial_2 c\). A single 2-cell move is the elementary *representation change*. This is not postulated to be time evolution; it is explicitly a recoding.
6. **No external clock, no foliation, no supplied spatial structure.** These are absent from the primitives.

## 3. Derived structure

- **Event charge.** \(q(f):=\partial_1 f\in C_0(B;A)\). A nonzero coefficient is an event at a port; coefficients can add or cancel, so "event" is a charge, not a point or a set element. By T1 it is conserved.
- **Intrinsic state.** The gauge class of \(f\), equivalently the pair \((q(f),[f]\in H_1(K,B;A))\) (T2). The homology class is the persistent, distribution-level content of the history.
- **Object / memory.** A nonzero class in \(H_1(K,B;A)\) with \(q=0\) is a **circulation**: a persistent computation invisible to all boundary-charge observations. A relative class with nonzero \(q\) is a *signal*.
- **Configuration-relative causal order.** For \(A=\mathbb{Z}\), choose edge orientations and call \(f\ge 0\) if all coefficients are nonnegative. Define
  \[
  u\prec_f v \iff \exists\, g \text{ with } 0\le g\le f,\ g\ne 0,\ \partial_1 g = v-u .
  \]
  If the support of \(f\) is a directed acyclic graph, \(\prec_f\) is exactly directed reachability and hence a strict partial order; if the support has a directed cycle, it is not a partial order (T4). Thus causal order is a *property of a configuration*, not a primitive of the fabric.
- **Intrinsic duration.** On comparable pairs, \(c_f(u,v):=\min\{\sum_e g(e):0\le g\le f,\ \partial_1 g=v-u\}\), the minimum number of interface steps in a subflow. It is a directed path length, requiring no global clock. Where \(\prec_f\) fails (cyclic sectors), no global duration along the cycle exists.
- **Space-like separation.** Sites incomparable under \(\prec_f\); separation can be quantified by minimal undirected interface steps in the support. No spatial lattice or dimension is assumed.
- **Interaction .** Flows add: \((f,g)\mapsto f+g\), with \(\partial(f+g)=\partial f+\partial g\). Merge/split at a site is conservation (zero net event charge there). Decomposition of a flow into "elementary histories" is non-unique precisely when cycles exist (T3).

## 4. Exact examples

**(E1) Interval / tree, two ports.** \(K\) is an edge \(e:u\to v\), \(B=\{u,v\}\). \(H_1(K,B)=0\). Every flow is \(f=n e\); \(q=n(v-u)\). The history is completely determined by the port charge: no hidden sector, no persistent circulation. Exact model of signaling.

**(E2) Cycle, no ports.** \(K=C_n\), \(B=\varnothing\), \(A=\mathbb{Z}\). Then \(q=0\) for every flow, and \(Z_1(K)=H_1(K)\cong\mathbb{Z}\). A flow is \(f=k\sum_e e\), \(k\in\mathbb{Z}\). This is a **pure persistent computation with no events**: every site has zero divergence, so divergence-based observation sees nothing, yet \(k\) is a conserved integer. For \(k\ne 0\) the support is a directed cycle, so by T4 there is no induced strict partial order on its vertices: the circulation is timeless. \(k\) cannot be changed by any local recoding (there are no 2-cells).

**(E3) Disk (2-simplex), no ports.** \(K=\Delta^2\), \(B=\varnothing\). Here \(Z_1(K)=B_1(K)=\operatorname{im}\partial_2\), so \(H_1=0\). Every closed flow is a local recoding of zero: no persistent state survives. Simply connected linear carriers support no boundary-invisible organization.

**(E4) Two parallel paths, two ports.** \(K\) is a cycle made of two directed paths \(P_1,P_2\) from \(u\) to \(v\); \(B=\{u,v\}\); \(A=\mathbb{Z}\). Let \(f=P_1\), \(f'=P_2\). Both have \(q=v-u\), but \(f'-f=P_2-P_1\) is the nontrivial cycle class. So two histories with **identical events** are inequivalent computations; the difference is detected only by holonomy around the loop (a pairing with \(H^1\)). This is the minimal witness to T3, and the linear dimension of the ambiguity is \(b_1+|B|-1=1+1=2\) (one path class plus one winding class).

## 5. Theorems and no-go results

Labels: **[EXACT]** = proved here from the definitions; **[CONDITIONAL]** = exact under a named specialization.

**T1 — Event neutrality [EXACT].** For every \(f\in C_1\), the augmentation (total coefficient) of \(\partial_1 f\) is zero, and \(\partial_1 f\) vanishes on \(K^{(0)}\setminus B\). Hence in a connected closed fabric (\(B=\varnothing\)) there are **no events at all**; with ports, total event charge per component is zero. No isolated event can exist; events come only in net-neutral port charges. *Proof.* Each oriented 1-cell contributes \(+a\) and \(-a\) to its two endpoints; sum is zero. ∎

**T2 — Complete gauge invariant [EXACT].** Let \(f,f'\in Z_1(K,B;A)\). Then \(f\sim f'\) (i.e. \(f-f'\in\operatorname{im}\partial_2\)) iff \(q(f)=q(f')\) and \([f]=[f']\) in \(H_1(K,B;A)\). Equivalently, gauge classes are classified exactly by boundary charge and relative homology class. *Proof.* If \(f-f'=\partial_2 c\), both invariants agree. Conversely, if \(q(f)=q(f')\), then \(f-f'\in Z_1(K;A)\); if also \([f]=[f']\) in \(H_1(K,B;A)\), then \(f-f'\in B_1(K,B)=\operatorname{im}\partial_2\), since relative 1-boundaries on a 2-complex are exactly 2-boundaries. ∎

**T3 — No unique event-set reconstruction [EXACT].** Fix \(q\). The set of gauge classes of histories with boundary charge \(q\) is an affine torsor over \(H_1(K,B;A)\). Over a field, for connected \(K\):
\[
\dim_{\mathbb F} H_1(K,B;\mathbb F)=
\begin{cases}
b_1(K), & B=\varnothing,\\
b_1(K)+|B|-1, & B\neq\varnothing,
\end{cases}
\quad b_1(K):=\dim H_1(K;\mathbb F).
\]
Consequently reconstruction of a history from its events is unique **iff** \(H_1(K,B;\mathbb F)=0\): for a connected graph, iff \(K\) is a tree and \(|B|\le 1\). Whenever \(b_1>0\), every flow \(f\) has the distinct, event-identical twin \(f+z\) for every nonzero \(z\in Z_1(K,B;\mathbb F)\). *Proof.* Standard relative homology exact sequence \(0\to H_1(K)\to H_1(K,B)\to \tilde H_0(B)\to 0\) and \(0\to B_1\to Z_1(K,B)\to H_1(K,B)\to 0\); the fiber of \(q\) is a coset of \(Z_1/B_1\). ∎

**T4 — Causal-order obstruction [EXACT, \(A=\mathbb{Z}\)].** Let \(f\ge 0\). If the oriented support of \(f\) is a DAG, \(\prec_f\) is a strict partial order and equals directed reachability. If the support contains a directed cycle of length \(\ge 2\), there are vertices \(u\ne v\) with \(u\prec_f v\) and \(v\prec_f u\); if it contains a self-loop, \(u\prec_f u\). In either case no strict global event order exists on the support. *Proof.* A directed path is a subflow \(g\le f\) with \(\partial g=v-u\); a directed cycle is a nonzero divergence-free subflow, giving both directions on the cycle (or reflexivity). ∎ Rather than a defect, this is the intended reinterpretation: circulating computations are *legitimately* non-ordered, while ordinary acyclic currents recover a causal order internally.

**T5 — Local recoding is pure gauge [EXACT].** Every 2-cell move \(f\mapsto f+\partial_2 c\) preserves \(q\) and \([f]\). Hence in a **fixed** carrier, no finite sequence of local recodings changes the intrinsic state; any "evolution" generated solely by such moves is representation change. Nontrivial change requires either (i) charge exchange through ports (open system), (ii) alteration of the carrier \(K\) (adding/removing cells or ports), or (iii) leaving the linear abelian setting for state-dependent/nonlinear constraints. *Proof.* \(\partial_1\partial_2=0\) and \(\partial_2 C_2\subset B_1(K,B)\). ∎

**T6 — Fixed-carrier generativity bound [CONDITIONAL].** In a fixed finite \(K\) with finite \(A\), there are only finitely many gauge classes. Even over infinite \(A\), the number of *independent* boundary-invisible classes is at most \(b_1(K)+|B|-1\) (over a field; \(b_1(K)\) when \(B=\varnothing\)). Unbounded accumulation of independent persistent organization therefore requires enlarging the carrier (increasing \(b_1\)) or unbounded coefficients (which give multiples of existing classes, not new independent organization), or nonlinear structure. This is a boundary result: fixed finite linear fabrics cannot be indefinitely generative in the homology sense.

**T7 — Interpretive reading (not a theorem) [INTERPRETIVE].** A *persistent object* is a nonzero relative class; *interaction* is addition of flows; *damage* removes 1-cells or 2-cells, changing \(b_1\) and collapsing classes; *repair* re-adjoins cells; *reproduction* is a flowing map from a supported substructure to a disjoint copy. *Generativity* is the creation of new independent cycles (new handles) in the carrier. The linear model provides the conservation backbone; it does not yet supply nonlinear logic, branching programs, or an observer.

## 6. Discriminators

**Formal / algorithmic (all checkable on finite instances).**

- **D1 (event-identical twin).** Given any realized history with reported event charge \(q\) on a carrier with \(b_1>0\), compute a cycle \(z\) and construct \(f+z\). Any observer or algorithm whose only input is \(q\) must output the same result for both; an independent reconstruction of the history must either fail or return a non-unique set. This is a direct refutation of "events determine computation."
- **D2 (holonomy intervention).** Pair \([f]\) with \(H^1(K,B;A)\) via a cocycle \(\alpha\); \(\alpha(f)\) is gauge invariant and can distinguish \(k\) in E2 over \(\mathbb{Z}\). A loop-closure probe (send a unit test flow around each independent cycle, measure return coefficient) recovers the hidden sector exactly over \(\mathbb{Z}\), modulo \(p\) over \(\mathbb{F}_p\). Computational test: Smith normal form / rank of the incidence and boundary matrices.
- **D3 (global-order test).** Inspect the oriented support of a sampled flow. Predict: whenever the support has a directed cycle, no strict partial order can be reconstructed without an arbitrary cut; a causal-set-style reconstructor should fail at a rate matching the frequency of directed-support cycles. On DAG supports the reachability order should be recovered exactly.
- **D4 (local-rewrite invariance).** Enumerate all single 2-cell moves on a finite carrier and verify \(q\) and \([f]\) are constant. Any claimed autonomous drift of intrinsic state under local rewrites falsifies the model specialization; any observed drift calls for ports, carrier change, or nonlinearity.
- **D5 (saturation of persistent classes).** For fixed finite \(K,A\), enumerate gauge classes; predicted count is \(|A|^{b_1+|B|-1}\) over finite \(A\) (times allowed port charges). Any observation of unbounded new independent organization in a fixed finite linear carrier refutes T6; growth experiments should show persistent class count rising only when \(b_1\) rises.

**Empirical / operational (concrete, with honest scope).**

- **E1 (distributed network: divergence monitors vs loop probe).** On a ring/mesh of processes with conserved linear signals, run two configurations differing by a cycle current. All net in/out monitors give identical logs (T2); a loop tracer around the cycle distinguishes them. Control: a tree has \(b_1=0\) and no such pair. This is an operational realization of the hidden sector; it is close to standard conservation-law observation, so its force is the explicit no-go benchmark, not a new physical effect.
- **E2 (metabolic / reaction networks).** Steady-state cyclic flux modes are exactly the kernel of the stoichiometric divergence map. Prediction: the dimension of "futile cycles" invisible to net material balance equals the cycle rank of the interaction graph, and tracer/holonomy probes are necessary to identify them. This is a specialization to standard flux-balance analysis, useful as a worked empirical control; no new biology is claimed.
- **E3 (rewriting/CA laboratory) [OPEN].** Construct an effective interaction 2-complex from an asynchronous rule family, track intrinsic classes under proposed local rewrites, and test whether persistent structures saturate at \(b_1\) and whether genuine novelty appears only when the effective carrier grows. Not yet run; stated as a protocol, not a result.

## 7. External literature: what was verified and how this differs

Evidence labels: **[PRIMARY-FETCHED]** = abstract or pages read via `fetch_content`; **[SNIPPET-ONLY]** = search result only, not relied on for theorem content; **[NOT-CLAIMED]** = no claim of novelty.

- **[PRIMARY-FETCHED]** B. H. Flores, *A Sheaf-Theoretic Characterization of Tasks in Distributed Systems*, arXiv:2503.02556v2 (2025). Abstract fetched. Uses cellular sheaves: terminating solutions are global sections of a task sheaf obtained from an execution cut; cohomology encodes obstructions to solutions. Difference: still assumes runs/global states and an execution cut; DFH derives event charge as a boundary of a current and classifies histories by relative homology without a cut.
- **[PRIMARY-FETCHED]** M. P. Herlihy and N. Shavit, *The Topological Structure of Asynchronous Computability*, Journal of the ACM 46(6), November 1999, pp. 858–923, DOI 10.1145/331524.331529. Abstract and pp. 858–866 fetched. Associates tasks and protocols with simplicial complexes; solvability is via simplicial maps; wait-free protocol complexes have no holes; the paper explicitly replaces an operational unfolding-in-time description by a static combinatorial one. Difference: the protocol complex still starts from executions/global states and real-time order of events; DFH takes currents as primitive and derives event charges, with no global order in cyclic sectors.
- **[PRIMARY-FETCHED, abstract only]** J. H. Carroll, *Autopoietic Cohomology: Iterative Obstruction Repair, Manifold Emergence, and Gauge Structure on Causal Posets*, Zenodo preprint v2, 29 March 2026, DOI 10.5281/zenodo.19323307. Abstract fetched: \(\ell^1\) coboundary defects drive minimal structural augmentation of a causal poset via an Autopoietic Iterator, with monotone growth and discrete optimal transport; physical connections labeled speculative. Difference: retains a causal poset of events and an iterative repair dynamics; DFH denies a primitive poset and has no iterative repair inside a fixed carrier.
- **[SNIPPET-ONLY]** E. W. Chambers, J. Erickson, A. Nayyeri, *Homology Flows, Cohomology Cuts*, SIAM J. Comput., DOI 10.1137/090766863 (full text fetch returned 403). Topic: flows modulo facial cycles. Relevant prior art for homology-class flows; no theorem from it is used here.
- **[SNIPPET-ONLY, not used]** arXiv:2201.09856 (persistent homology of \(\mathbb Z_2\) gauge theories); arXiv:2303.04203v3 (homological memory). Search leads only.
- **Novelty status [NOT-CLAIMED].** The algebra (chain complexes, homology, cycle space, divergence) is classical network-flow/gauge mathematics. The framing of event charge as derived boundary, the denial of a primitive event set/order, and the fixed-carrier no-autonomous-change reading are the proposal; a full literature search for this exact framing was not completed within the timebox.

## 8. Residual gaps and what would redirect the work

1. **Carrier supplied, not derived.** \(K\) is an input. The framework denies event/order primitives but not the carrier primitive; a stronger version should derive \(K\) from compatibility data (e.g. a nerve of local contexts), or show why it cannot be derived.
2. **Linearity blocks universality.** Abelian coefficients cannot express conditional logic, branching, or reversible universal computation. A semiring-valued or sheaf-valued current is the natural extension; none of T1–T6 is established there. If such an extension makes local moves non-additive, T5 fails and genuinely autonomous dynamics becomes possible.
3. **Observer only as ports.** \(B\) is externally designated; observer-relative accessibility, multiple observers, and disagreement between them are not modeled. A likely next step is an observer as a subcomplex whose accessible homology is a quotient.
4. **T5 is both result and limitation.** A fixed closed linear carrier has no nontrivial intrinsic evolution. If sustained generative computation is the target, this framework must either make the carrier grow/rewire (and derive the growth rule) or abandon linearity. A proof that no fixed finite structure can be generative in a stated sense would be a useful boundary theorem; here it is only the conditional T6.
5. **No physical lift.** Nothing here derives Lorentzian geometry, quantum structure, or gravity; the flow cost is not a metric of physical spacetime, and cyclic sectors are not claimed as physical time loops. Do not present the framework as a physical model.
6. **Empirical discriminators are controls, not novel predictions.** E1–E2 are close to standard conservation-law/flux-balance tests. Their role is to make the no-go interpretation testable and to locate where holonomy probes are necessary.
7. **Framework comparison is outstanding.** Because prior waves were deliberately not read, it is unknown whether H overlaps their internal constructions; cross-wave comparison should precede any novelty or synthesis claim.
