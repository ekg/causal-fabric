# ALT-G — Operational Test-Statistic Framework

**Wave 5 independent lane G.** Read in full for this task: `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`. No wave 1–4 notes were consulted. This note defines a framework, not a claim of literature novelty; the particular no-go below is a known three-variable marginal obstruction, used here as a wave-5 discriminator.

## 0. Orientation record (required by AGENTS.md)

1. **Conceptual question.** `DIRECTION.md` asks what a fabric must possess for sustained, generative computation, and insists on starting from operational distinctions, transformations and composition rather than a supplied clock, lattice, metric or event ontology. ALT-G asks what can be said about global compatibility and necessary intermediate structure when the primitive is *operational test statistics* rather than events, open sets or chains.
2. **Alternatives and assumptions.** Competing primitives include event-posets/occurrence nets, sheaf-theoretic local-to-global objects, homology/obstruction classes, rewriting and circuit-based operational-probabilistic theories. ALT-G assumes finite classical outcome sets, one test at a time per port, and joint executability plus marginal consistency for every chosen profile of local tests. It does not assume a probability space over all mutually exclusive tests at a port, a temporal order, a graph topology or a quantum state space.
3. **What counts as progress.** A conceptual advance would be an operational compatibility condition that (i) is testable from joint outcome statistics, (ii) constrains all realizations of those statistics, and (iii) identifies an observable signature separating this primitive from event-incidence or purely local accounts. A boundary result is an explicit family of pairwise operational data with no global extension. Failure would be a framework whose only theorem is probability normalization or whose obstruction disappears once test contexts are distinguished.
4. **Avoiding proxy metrics.** A single inequality or theorem count is not progress on the central question. The no-go in §4 is included because it is a concrete adjudicating test; the load-bearing claim is that global compatibility is an additional constraint not visible pairwise, and that separator capacity is an intervention-level resource bound.
5. **Unresolved.** Infinite port sets, nonclassical single-port tests, dynamics, persistence/repair/generativity, and geometric reconstruction are not treated here. Whether the classical joint-execution assumption excludes physically relevant fabrics (and how to replace it with a test-circuit or effect algebra) is an open question for the next wave.

## 1. Primitive: finite operational test frames

**Definition 1 (test frame).** A finite operational test frame is
\[
\mathcal F=(V,\{T_x\}_{x\in V},\{O_x(t)\}_{x\in V,t\in T_x}),
\]
where \(V\) is a finite nonempty set of **ports**, each \(T_x\) is a finite nonempty set of **local tests** available at \(x\), and each \(t\in T_x\) has a finite nonempty **outcome set** \(O_x(t)\). A port is only an address for a local test menu; it has no supplied spatial or temporal attributes.

A **schedule** is a pair \((S,\mathbf t)\) with \(\emptyset\neq S\subseteq V\) and \(\mathbf t\in\prod_{x\in S}T_x\). For each schedule, write
\[
p_{S,\mathbf t}\in\Delta\!\left(\prod_{x\in S}O_x(\mathbf t_x)\right)
\]
for a probability distribution on joint outcomes. (Empty schedules are trivial.)

**Definition 2 (operational fabric).** An **operational fabric** on \(\mathcal F\) is a family \(p=\{p_{S,\mathbf t}\}\) over all schedules satisfying:

- **(F1) Normalization:** \(\sum_{\mathbf o}p_{S,\mathbf t}(\mathbf o)=1\).
- **(F2) Marginal consistency:** for every \(R\subseteq S\), the marginal of \(p_{S,\mathbf t}\) on \(\prod_{x\in R}O_x(\mathbf t_x)\) equals \(p_{R,\mathbf t|_R}\).

For finite \(V\), (F2) implies that a fabric is equivalently a family of joint laws \(\{p_{V,\mathbf t}\}_{\mathbf t}\), one for each global choice of one test per port, with all smaller-schedule laws obtained by marginalization. Crucially, **no relation is imposed between \(p_{V,\mathbf t}\) and \(p_{V,\mathbf t'}\) when \(\mathbf t\) and \(\mathbf t'\) differ at some port**: the primitive is a family of operational statistics indexed by test profiles, not a single probability space containing all tests simultaneously. This is the sense in which the framework starts from operational tests rather than event-posets, sheaves or chain complexes.

The vocabulary of tests, outcomes and composite experiments is aligned with the operational-probabilistic framework of Chiribella, D'Ariano and Perinotti [3, §II.1], where a test is one use of a physical device and each outcome is an event. ALT-G deliberately does **not** import their sequential circuit category, causal axiom or purification postulate: composition is initially only test-profile selection and marginalization. This is also distinct from correlation scenarios with posited sources [4]: ALT-G has no source variable in its primitive and asks when partial observed laws admit a global operational fabric at all.

## 2. Derived operational notions

All notions below are defined from the family \(p\); none is supplied as primitive.

- **Influence (relative to a readout).** For nonempty disjoint \(A,C\subseteq V\), say \(A\) *operationally influences* \(C\) at background test choices \(\mathbf t_{V\setminus(A\cup C)}\) and \(C\)-test \(t_C\) if there exist two \(A\)-test choices \(\mathbf t_A,\mathbf t_A'\) such that the \(C\)-marginals differ:
  \[
  p_{C;\mathbf t_A,t_C}\neq p_{C;\mathbf t_A',t_C}.
  \]
  The relation is directed from the local test knob to the readout, but this notation does not assert a temporal arrow; in a single test profile the statistical dependence is symmetric at the level of joint laws.
- **Screening / separator.** For pairwise disjoint nonempty \(A,B,C\) and fixed tests on the rest, \(B\) **screens** \(A\) from \(C\) in a context if there exists a Markov kernel \(K\) on \(O_B(\mathbf t_B)\times O_C(t_C)\) such that for every \(A\)-test choice \(\mathbf t_A\),
  \[
  p_{A,B,C;\mathbf t_A,\mathbf t_B,t_C}(a,b,c)
  =p_{A,B;\mathbf t_A,\mathbf t_B}(a,b)\,K(c\mid b)
  \tag{1}
  \]
  for all outcomes \(a,b,c\). Equation (1) is the operational content of “all dependence of \(C\) on the \(A\)-test choice and outcome factors through the complete \(B\)-outcome.”
- **Separator capacity.** For a fixed \(B\)-test \(\mathbf t_B\), define
  \[
  C(B,\mathbf t_B):=\log_2 |O_B(\mathbf t_B)|
  =\sum_{b\in B}\log_2 |O_b(\mathbf t_b)|
  \quad\text{bits},
  \]
  the maximum information the composite \(B\)-outcome can carry. This will bound observable influence across any claimed screen.
- **Partial-profile extendability.** Fix one global test profile \(\mathbf t\). A collection of pairwise consistent laws on a family \(\mathcal K\) of subsets of \(V\) is **extendable at \(\mathbf t\)** if there is a fabric whose global law \(p_{V,\mathbf t}\) has the prescribed laws as marginals. When \(\mathcal K\) is a simplicial complex and each port has one test, extendability of every consistent family is exactly Vorob'ev's regularity condition on \(\mathcal K\) [1, §4.2, p. 156].
- **Embedded observer (provisional).** An observer is a subset \(O\subseteq V\) together with the subcollection of test menus actually available to it. Its accessible statistic is the restriction of \(p\) to schedules \(S\subseteq O\). Ports outside \(O\) are not deleted from the fabric; they are simply absent from the observer's schedules. This captures the program's distinction between existence in the fabric and accessibility, without introducing events.

## 3. Theorem: interface bottleneck

**Theorem 1 (screening bottleneck).** Let \(p\) be an operational fabric on a finite frame, let \(A,B,C\) be pairwise disjoint nonempty port sets, and fix tests on \(V\setminus(A\cup B\cup C)\), \(\mathbf t_B\) on \(B\), and \(t_C\) on \(C\). Suppose \(B\) screens \(A\) from \(C\) in this context, i.e. (1) holds. For two \(A\)-test choices \(\mathbf t_A,\mathbf t_A'\), let \(r,r'\) be the induced marginals on \(O_B(\mathbf t_B)\) and \(q,q'\) the induced marginals on \(O_C(t_C)\). Then:

1. **Total-variation bound:**
   \[
   \|q-q'\|_{\mathrm{TV}}\le \|r-r'\|_{\mathrm{TV}},
   \qquad
   \|u-v\|_{\mathrm{TV}}:=\tfrac12\sum_z|u(z)-v(z)|.
   \]
2. **Information bound:** if \(T_A\) is uniform on \(\{\mathbf t_A,\mathbf t_A'\}\), then
   \[
   I(T_A;C)\le I(T_A;B)\le H(B)\le \log_2 |O_B(\mathbf t_B)|.
   \]

**Proof.** For every \(c\in O_C(t_C)\),
\[
q(c)=\sum_{a,b}p_{A,B,C;\mathbf t_A,\mathbf t_B,t_C}(a,b,c)
=\sum_b r(b)K(c\mid b),
\]
and similarly \(q'(c)=\sum_b r'(b)K(c\mid b)\). Hence
\[
\|q-q'\|_{\mathrm{TV}}
=\tfrac12\sum_c\Big|\sum_b(r(b)-r'(b))K(c\mid b)\Big|
\le \tfrac12\sum_b|r-r'|(b)\sum_c K(c\mid b)
=\|r-r'\|_{\mathrm{TV}},
\]
since \(K\) is stochastic (\(\sum_cK(c\mid b)=1\)). For (2), the joint law
\[
\Pr(T_A=\mathbf t,B=b,C=c)
=\tfrac12\,r_{\mathbf t}(b)K(c\mid b)
\]
is the marginal of the fabric after averaging the two \(A\)-test profiles, and it satisfies the Markov chain \(T_A-B-C\). Data processing for mutual information gives \(I(T_A;C)\le I(T_A;B)\), and \(I(T_A;B)\le H(B)\le\log_2|O_B(\mathbf t_B)|\). ∎

**Interpretation and lower bound.** Any distinguishability produced at \(A\) and read at \(C\) must be carried by the observable outcomes of every region that screens the cut. A binary \(B\) cannot screen a three-way \(A\)-test choice that is perfectly identified at \(C\): then \(I(T_A;C)=\log_2 3\) while \(\log_2|O_B|=1\). Since the proof uses only conditional factorization and data processing, it quantifies over all realizations of the same operational statistic, including hidden-variable, stochastic and (classical) circuit realizations. It is an instance of standard Markov-kernel data processing, not a new information inequality.

**Non-vacuity witness.** Take \(V=\{A,B,C\}\), two singleton-outcome tests at \(A\) representing preparations \(t_0,t_1\), one binary test at \(B\) and one at \(C\). Set
\[
\Pr(B=1\mid t_0)=1/3,\qquad \Pr(B=1\mid t_1)=2/3.
\]
Let \(C\) equal \(B\) with probability \(0.8\) and be flipped with probability \(0.2\), independently of the rest. Then \(B\) screens \(A\) from \(C\) with \(K(c\mid b)=0.8\) if \(c=b\), \(0.2\) otherwise. Here \(\|r-r'\|_{\mathrm{TV}}=1/3\) and \(\|q-q'\|_{\mathrm{TV}}=0.2\le 1/3\), confirming that (F1)–(F2), screening and the theorem are jointly satisfiable with nontrivial test-choice dependence.

## 4. No-go: pairwise-complete but globally empty

**No-go 1 (triangle marginal obstruction).** Let \(A,B,C\) each have one binary test with outcome set \(\{0,1\}\). Prescribe the three pairwise laws
\[
p_{AB}(a,b)=\begin{cases}1/2,&a=b,\\0,&a\neq b,\end{cases}
\qquad
p_{BC}(b,c)=\begin{cases}1/2,&b=c,\\0,&b\neq c,\end{cases}
\qquad
p_{AC}(a,c)=\begin{cases}1/2,&a\neq c,\\0,&a=c.\end{cases}
\]
Each pair law has uniform one-port marginals, so the three pairwise laws are pairwise consistent on overlaps. There is nevertheless **no** operational fabric on this test frame having these three pairwise laws as marginals.

**Proof.** Suppose a fabric existed and let \(p_{ABC}\) be its global law at the unique test profile. By marginal consistency,
\[
\Pr(A=B)=1,\qquad \Pr(B=C)=1,\qquad \Pr(A\neq C)=1.
\]
The first two imply \(\Pr(A=C)=1\), contradicting the third. More quantitatively, for *any* joint law on three binary outcomes,
\[
\Pr(A=B)+\Pr(B=C)+\Pr(A\neq C)\le 2,
\tag{2}
\]
because for each outcome the three indicator events cannot all hold: \(A=B\) and \(B=C\) imply \(A=C\), so at least one indicator is zero and the pointwise sum is at most two. The prescribed pairwise laws would attain \(1+1+1=3\), violating (2). ∎

**Location in the literature.** This is a three-variable instance of Vorob'ev's introductory counterexample [1, p. 147] and of the classical marginal-extension problem; the associated coordinate complex is the boundary \(G_3\) of a triangle, which is not regular [1, §1.5, p. 149]. Vorob'ev's theorem states that any consistent family on any finite generalized measurable space is extendable if and only if its coordinate complex is regular [1, §4.2, p. 156]. In the bivalent setting, the equivalence between a joint distribution, a factorizable stochastic/hidden-variable model and Bell-type inequalities is Fine's theorem [2, abstract and PRL 48, 291–295]; the three-variable Bell-inequality case is recalled by Halliwell [5, §IV, Eqs. (25)–(28)]. No novelty is claimed for (2). Its role in ALT-G is to show that pairwise operational consistency is not a fabric axiom consequence: global compatibility is a genuinely additional constraint, and (2) is its operational witness.

**Why this is not a sheaf or homology result.** There is no covering topology, no local-section gluing, and no chain group in the definition. Vorob'ev notes explicitly that regularity is not a topological invariant and cannot in general be expressed through homological properties [1, §1.5, p. 149]. The obstruction here is a finite marginal-extension/compatibility obstruction, witnessed by a linear inequality on joint outcome probabilities. Contextuality and Bell studies meet the same phenomenon when locally consistent empirical models lack a global joint distribution; ALT-G treats that as a failure to supply one joint-execution fabric, not as a quantum noncommutativity claim.

## 5. Discriminating predictions

These are test-level signatures that distinguish ALT-G from event-incidence, local-gluing or purely order-theoretic reconstructions; they are proposals, not reported experiments.

1. **Triple-versus-pair test.** Under one compatible test profile, any presumed fabric must satisfy (2). Observing \(\Pr(A=B)+\Pr(B=C)+\Pr(A\neq C)>2\) in three pair experiments refutes the claim that those pairwise statistics come from one global operational fabric. A theory that treats pairwise overlap consistency as sufficient local data is therefore falsified, while a context-dependent protocol can evade the inequality only by explicitly denying the common profile—an observable, testable distinction.
2. **Separator-capacity test.** If a region \(B\) is claimed to screen \(A\) from \(C\), then any A-test choice perfectly identified at \(C\) with mutual information \(I\) requires \(\log_2|O_B(\mathbf t_B)|\ge I\). For a binary \(B\), a third perfectly distinguishable A-preparation visible at \(C\) refutes the screening claim. Equivalently, enlarging \(B\)'s outcome alphabet to at least \(2^I\) must restore the possibility of screening. Pure order or incidence data without test-outcome counts cannot generate this bound.
3. **Test-choice sensitivity at fixed single-port marginals.** Two fabrics can agree on every one-port outcome law yet differ in a two-port conditional because a different joint test profile is executed. ALT-G predicts that screening and influence relations can change under such a test substitution while no single-port distribution and no event-incidence structure changes; therefore reconstructions that only read coarse single-port or event-incidence data are underdetermined. Operationally, measuring the conditional \(p(C\mid B)\) across test choices is the discriminating test.
4. **Direction non-identifiability from one profile.** A single global joint law \(p_{V,\mathbf t}\) with dependence between \(A\) and \(B\) is compatible with influence in either operational direction; it contains no intrinsic arrow. ALT-G therefore predicts that causal direction, temporal order and spatial geometry cannot be recovered from one test profile alone. Direction claims require intervention comparisons across profiles or additional assumptions, matching the program's separation of observable behavior, causal realization and geometric representation.

## 6. Limitations and next steps

- **Classicality.** The primitive assumes classical probability distributions at every schedule and joint executability of all chosen local tests. Quantum-contextual single-port tests violate the latter; the needed replacement is a test/effect or circuit algebra with non-jointly-distributable contexts. This is a boundary of the present first cut, not a result about quantum theory.
- **No dynamics yet.** Persistence, repair, reproduction and generativity are not defined. A natural next step is to define an operational object as a subset whose screening/influence capacities remain within a declared tolerance under a family of external test substitutions, and to ask which capacities must be maintained for a computational role to persist.
- **Geometry deferred.** Separator capacity and influence are defined relative to partitions and test menus; no operational distance, dimension or metric is asserted. Any geometric lift requires additional axioms, and the theorem's partition dependence must not be presented as curvature or emergent locality.
- **Cross-framework comparison.** Per task instructions, wave 1–4 notes were not read; a later synthesis should test whether special cases of this primitive reduce to event-poset or sheaf formulations (for finite classical distributions, Bayes-net/DAG representations exist only under extra faithfulness/acyclicity conditions) and whether the triangle obstruction is already encoded there.

## References and primary-source evidence

1. N. N. Vorob'ev, “Consistent Families of Measures and Their Extensions,” *Theory of Probability and Its Applications* **7**(2), 147–163 (1962); Russian original *Teor. Veroyatnost. i Primenen.* **7**(2), 153–169. DOI: [10.1137/1107014](https://epubs.siam.org/doi/10.1137/1107014). Full English translation consulted as scanned PDF: <http://www.panix.com/~jays/vorob.pdf>. Specific evidence: introductory three-pair no-joint example p. 147; definition of regular complex and statement that \(G_n,Z_n\) are nonregular for \(n\ge3\), and that regularity is not topological/homological, §1.5 p. 149; main theorem “necessary and sufficient that the complex \(K\) be regular,” §4.2 Theorem p. 156 (proof pp. 156–158).
2. A. Fine, “Hidden Variables, Joint Probability, and the Bell Inequalities,” *Physical Review Letters* **48**(5), 291–295 (1 February 1982). DOI: [10.1103/PhysRevLett.48.291](https://doi.org/10.1103/PhysRevLett.48.291). Publisher page/abstract: <https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.48.291>; author-hosted scanned PDF: <https://faculty.washington.edu/afine/PRL1982.pdf> (scanned; text extraction empty, so the verified claim here is limited to the published abstract: deterministic hidden-variables model, factorizable stochastic model, existence of a joint distribution, and Bell inequalities are mutually equivalent in the bivalent correlation experiment).
3. G. Chiribella, G. M. D'Ariano and P. Perinotti, “Informational derivation of Quantum Theory,” *Physical Review A* **84**, 012311 (2011); arXiv:1011.6451v3. DOI: [10.1103/PhysRevA.84.012311](https://doi.org/10.1103/PhysRevA.84.012311); URL: <https://arxiv.org/abs/1011.6451>. Read: §II.1 (“A test represents one use of a physical device… each outcome corresponds to a possible event”) and the introduction's list of five informational axioms plus purification. Used only to position the test/outcome vocabulary; ALT-G imports neither circuits nor the causal axiom.
4. T. Fritz, “Beyond Bell's theorem: correlation scenarios,” *New Journal of Physics* **14**, 103001 (2012); arXiv:1206.5115v2. DOI: [10.1088/1367-2630/14/10/103001](https://doi.org/10.1088/1367-2630/14/10/103001); URL: <https://arxiv.org/abs/1206.5115>. Read: abstract and framing of correlation scenarios with several sources and no measurement choices; used as a neighboring compatibility framework, not as ALT-G's primitive.
5. J. J. Halliwell, “Two Proofs of Fine's Theorem,” arXiv:1403.7136v2 (2014), <https://arxiv.org/abs/1403.7136>. Secondary exposition read for the explicit CHSH formulation (Eqs. (1)–(7)) and the three-bivalent-variable Bell case (§IV, Eqs. (23)–(33)); primary statement remains Fine [2] and the three-variable marginal result is contained in Vorob'ev [1].
