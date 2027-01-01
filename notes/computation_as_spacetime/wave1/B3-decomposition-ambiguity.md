# B3 — Decomposition Ambiguity: Canonicality, Overlap, and Observer Dependence

*Independent wave-1 lane B3. Read `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` in full; no prior dialectic or round notes were consulted.*

## Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? Lane B3 asks a constitutive sub-question: when does a fabric decompose into objects/substructures at all, and when is such a decomposition unique, canonical, overlapping, or observer-dependent?
2. **Alternatives and assumptions.** "Object" may mean a parallel factor, a causal-convex interval, a module of a relational structure, a causal history, or a macro-variable in an abstracted causal model. These are not equivalent notions. The finite examples below assume finite labelled event structures/process terms, binary conflict, and explicitly specified observational equivalences; no global clock, foliation, metric or topology is assumed. Infinite, probabilistic and quantum fabrics are mostly left open.
3. **Advance / boundary / failure.** Conceptual advance: separate *gauge/redescription ambiguity* (reordering, isomorphism, associativity bracketing) from *structural overlap* and *observational non-identifiability*; and show that canonicality is a joint property of a fabric *and* an operational equivalence/interface. Boundary result: explicit small fabrics where structural decompositions are canonical yet behavior-level prime decompositions are not (and conversely where a unique behavioral prime decomposition forgets causal order). Failure: treating non-uniqueness as merely a missing algorithm, or positing an intrinsic object decomposition without specifying the observable interface.
4. **Avoiding false progress.** The report does not count theorem/probe/certificate totals as progress. It tests whether a decomposition notion answers the central conceptual question; several small examples and one literature theorem are used only because they sharply locate necessary conditions and counterexamples.
5. **Unresolved and redirection.** Open: infinite/generative fabrics, probabilistic/quantum observation, higher-arity consistency, and whether a canonical *cover* (rather than partition) is the right object for sustained organization. These findings redirect away from searching for one universal object decomposition and toward specifying admissible interfaces/equivalences and multivalued or overlapping canonical forms.

---

## 1. Formal setting and a taxonomy of ambiguity

### 1.1 Finite causal fabrics as labelled event structures

A **finite causal fabric** (binary-conflict presentation) is a tuple
\[
F=(E,\le,\#,\ell),
\]
where \(E\) is finite nonempty; \(\le\) is a partial order (causal precedence); \(\#\) is a symmetric irreflexive conflict relation hereditary along causality: \(e\#e'\) and \(e'\le e''\) imply \(e\#e''\); and \(\ell:E\to\Sigma\) labels events. This is the binary-conflict special case of a prime event structure; for the consistency-relation presentation see de Visme–Winskel §2.1, pp. 4:4–4:5 [DVW23].

A **configuration** is a down-closed conflict-free set \(C\subseteq E\). A **history** is a sequence of configurations adding one enabled event. The **observable transition system** \(T(F)\) has configurations as states and transitions \(C\xrightarrow{\ell(e)}C\cup\{e\}\) whenever \(e\) is enabled in \(C\).

We compare fabrics by an explicitly chosen operational equivalence:
- **Strong bisimilarity** \(\equiv_{\mathrm{bis}}\): standard bisimulation on \(T(F)\).
- **Failures equivalence** \(\equiv_{\mathrm{fail}}\): equality of failure sets \((s,R)\), where after trace \(s\) some reachable configuration refuses every action in \(R\) (Milner–Moller p. 361 [MM93]).
- **Trace equivalence** \(\equiv_{\mathrm{tr}}\): equality of sets of finite labelled traces.

Finite **basic parallel processes** over \(0\), prefix \(a.P\), nondeterministic choice \(P+Q\), and parallel composition \(P\parallel Q\) embed into finite prime event structures: prefix adds a new event below all events of \(P\); choice makes all events of \(P\) conflict with all events of \(Q\); parallel is disjoint union with no cross order or conflict. Thus process-algebra theorems are theorems about a concrete class of causal fabrics.

### 1.2 Decomposition notions

- **Parallel decomposition:** \(F=F_1\parallel\cdots\parallel F_k\), \(k\ge2\), with a partition \(E=E_1\sqcup\cdots\sqcup E_k\) and no causal or conflict relation between different \(E_i\). \(F\) is **\(\parallel\)-prime** (structurally) if no such decomposition exists.
- **Interaction graph** \(H(F)\): vertices \(E\); edges are cover relations of \(\le\) plus conflict pairs. Its connected components are the maximal structurally independent factors (using all comparable pairs gives the same components, since any comparable pair is joined by a chain of covers).
- **Ordinal-sum decomposition:** \(F=F_1\oplus\cdots\oplus F_k\) if every event of \(E_i\) precedes every event of \(E_j\) for \(i<j\) (and there are no cross conflicts).
- **Causal-convex subset:** \(S\subseteq E\) such that \(e\le e'\le e''\) and \(e,e''\in S\) imply \(e'\in S\).
- **Module** (of a graph or finitary relational structure): \(S\subseteq E\) such that every \(x\notin S\) relates uniformly to all members of \(S\) (all/none, in both directions for non-symmetric relations). **Strong modules** overlap no module; overlap means intersection, both differences nonempty.
- **Separator:** \(S\subseteq E\) such that \(H(F)\setminus S\) is disconnected; \(S\) is minimal if no proper subset separates.
- **Causal history:** a minimal partial order realizing an event/configuration (general event structures; §2.5).

### 1.3 Four kinds of ambiguity

1. **Gauge/redescription ambiguity.** Reordering of parallel factors, isomorphism/renaming of components, associativity bracketing of a degenerate series/parallel node, different linearizations of one partial order. A decomposition should be called canonical only *after* quotienting by these.
2. **Structural overlap.** A single fabric admits different covers or partitions into substructures that are not equivalent under a composition law (convex cuts, overlapping modules, alternative separators).
3. **Observational non-identifiability.** Two fabrics have the same behavior under a fixed \(\equiv\), but different decompositions; hence \(\equiv\) does not induce a well-defined map from behavior to decomposition.
4. **Observer dependence.** Changing the operational equivalence, allowed interventions, or past/future/lightcone interface changes which decomposition is canonical. This is not necessarily an epistemic defect; it can mean "object" is relative to an interface.

Only (2)–(4) are substantive after (1) is factored out. Much apparent non-uniqueness in the literature is (1).

---

## 2. Structural decompositions: what is forced and what is not

### 2.1 Parallel components are forced by connectivity

**Proposition 1 (proved here).** Let \(F=(E,\le,\#,\ell)\) be finite and let \(C_1,\dots,C_r\) be the connected components of \(H(F)\).
1. There are no causal or conflict relations between distinct \(C_i\).
2. Every parallel decomposition of \(F\) partitions \(E\) into unions of the \(C_i\).
3. Consequently the decomposition into the \(C_i\) is the unique finest parallel decomposition, canonical up to ordering and isomorphism of factors; the \(C_i\) are exactly the maximal structurally \(\parallel\)-prime factors.

*Proof.* (1) is immediate: any cover relation or conflict edge joins its endpoints in \(H(F)\), so distinct components have none; transitivity gives no comparable cross pairs. (2) In any parallel decomposition every relation is internal to a part, so no edge of \(H(F)\) crosses parts; each part is a union of connected components. (3) follows. \(\square\)

Two cautions matter for objecthood:
- **Conflict is interaction.** The two-event fabric \(a\#b\) has \(a,b\) causally incomparable, but \(H(F)\) is connected by the conflict edge; it is structurally \(\parallel\)-prime. The behavior is binary choice, not two independent objects. Decomposing from causal order alone would give the false answer \(\{a\},\{b\}\).
- **Concurrency is not independence.** In the diamond \(a<b,c<d\) with \(b\parallel c\) causally, \(b\) and \(c\) are in the same component because both are cover-linked to \(a\) and \(d\). Shared causes/effects bind concurrent events into one interacting structure.

### 2.2 Ordinal-sum (epoch) decomposition is canonical only at its finest level

**Proposition 2 (proved here; finite posets).** Every finite nonempty poset \(P=(E,\le)\) has a unique finest decomposition
\[
P=P_1\oplus\cdots\oplus P_k
\]
into nonempty ordinally indecomposable factors. The factors are the connected components of the incomparability graph of \(P\), ordered by \(\le\).

*Proof sketch.* If \(C,D\) are distinct incomparability components, every \(x\in C\), \(y\in D\) is comparable. The direction of comparison is uniform across each component: along an incomparability edge \(z\sim z'\), if \(y<z\) then \(y<z'\) (otherwise \(z'<y<z\), contradicting \(z'\sim z\)); similarly for \(z<y\). Hence components are totally ordered and all cross pairs have the same direction, giving an ordinal sum. Each component is ordinally indecomposable because an ordinal sum would have no incomparability edges across its summands. Finest uniqueness follows. \(\square\)

Coarsenings are not canonical. For a chain \(a<b<c\), ordinal factors are singletons; the two-block cuts \(\{a,b\}\mid\{c\}\) and \(\{a\}\mid\{b,c\}\) are both valid, and the partition lattice of a chain into convex blocks is Boolean with \(2^{n-1}\) elements (finest and coarsest unique, intermediate many). Without an additional "maximal object" or resource criterion, a cut in causal time is not intrinsically located. This is directly relevant to a program with no global clock: causal order fixes the finest ordinal/parallel structure, not preferred coarse epochs.

### 2.3 Modules: canonicity depends on excluding overlaps

For graphs, the family of modules is a **partitive family**: unions, intersections, differences and symmetric differences of overlapping modules are modules. Strong modules form a laminar family; their inclusion tree is the unique modular decomposition tree, with parallel, series (complete quotient) or prime nodes, with no two consecutive degenerate parallel/series nodes. These are Definitions 1–3 and Theorems 1–2 of Habib–Paul [HP09, pp. 3–7], reporting Gallai [Gal67] and [CHM81]. For a finitary relational structure with several binary relations, the same partitive closure argument applies (uniformity over a common intersection forces matching truth values), so the strong-module hierarchy is again laminar and unique; the quotient classification is graph-specific.

The uniqueness is conditional on **strongness**. In the three-event chain \(a<b<c\), the comparability graph is \(K_3\). Every subset is a module; in particular \(\{a,b\}\) and \(\{b,c\}\) are overlapping modules, and both partitions \(\{a,b\}\mid\{c\}\) and \(\{a\}\mid\{b,c\}\) are modular. None of these ordinary modules except singletons and \(E\) are strong. The unique strong-module tree has a single series root with three leaves; the binary bracketing ambiguity is gauge (associativity of series composition), removed by flattening degenerate nodes. Thus graph modular decomposition eliminates overlap-based ambiguity by choosing the strong subfamily, not by claiming all modules are unique.

### 2.4 Separators, interfaces, and boundary ownership

When a fabric is connected, decomposition requires cutting interfaces, and interfaces create overlap and ownership questions.

- **Diamond** \(F_\diamond\): events \(a,b,c,d\) with covers \(a<b,a<c,b<d,c<d\); \(b\parallel c\). The unique internal minimal \(a\)-to-\(d\) separator is \(\{b,c\}\). The maximal proper causally convex subsets are \(\{a,b,c\}\) and \(\{b,c,d\}\); they overlap exactly at the separator, and each is an intrinsic object of the family. Disjoint causal-convex partitions include \(\{a\}\mid\{b,c,d\}\), \(\{a,b,c\}\mid\{d\}\), and \(\{a\}\mid\{b,c\}\mid\{d\}\); assigning the separator to left or right gives different disjoint decompositions. The set of maximal proper convex subsets is canonical as an unordered family but is not a partition.
- **Two-layer ladder** \(F_\text{lad}\): events \(a,b,c,d,e,f\) with ordinal-sum layers \(\{a\}\oplus\{b,c\}\oplus\{d,e\}\oplus\{f\}\) (all cross causal relations from earlier to later layers). Internal minimal \(a\)-to-\(f\) separators are both \(S_1=\{b,c\}\) and \(S_2=\{d,e\}\). Thus even minimal interfaces are non-unique; cutting at \(S_1\) gives overlapping pieces \(\{a,b,c\}\) and \(\{b,c,d,e,f\}\), cutting at \(S_2\) gives \(\{a,b,c,d,e\}\) and \(\{d,e,f\}\). An observer anchored at \(a\) can choose the earliest separator \(S_1\), an observer anchored at \(f\) the latest \(S_2\); the unanchored causal fabric has no intrinsic choice.
- **Split decomposition** provides a sharp structural contrast. For a connected undirected graph (or strongly connected digraph), Cunningham's split decomposition tree is unique up to isomorphism; it represents even exponentially many split sets using prime/degenerate/circular nodes [JLM11, pp. 1, 5–7]. But the same source (p. 10, Fig. 12) shows that for arbitrary non-strongly-connected digraphs there is no longer a unique decomposition tree: maximal split sets can properly overlap. Strong connectivity is the condition ensuring the split family is partitive. This is the structural analogue of requiring enough global cohesion before overlaps can be canonically organized.

**Lesson.** A fixed separator determines its complement components uniquely, but not the ownership of the separator or the choice among minimal separators. Canonical separator-based decomposition requires either (i) a unique relevant interface (e.g. unique articulation), (ii) a global orientation/anchor selecting an extremal separator (supplied externally, like a source), or (iii) decomposing along *all* members of a partitive split/series family, accepting overlapping virtual interfaces.

### 2.5 Causal histories: prime structures versus disjunctive causes

De Visme–Winskel [DVW23] analyze a second decomposition axis: minimal causal histories of events.
- In a **prime event structure**, each event has a unique causal history \([e]\) (pp. 4:4–4:5).
- In a **general event structure**, events may have disjunctive or parallel causes. Their Example 2.1 (p. 4:6) is the three-event fabric \(a,b,d\) with all subsets consistent and minimal enablings \(\varnothing\vdash a,\ \varnothing\vdash b,\ \{a\}\vdash d,\ \{b\}\vdash d\). Both \(a<d\) and \(b<d\) are prime extremal causal histories for \(d\), and neither is preferred. The authors note that an extremal realization "need not be unique" (p. 4:8).
- To obtain a universal canonical unfolding, they split \(d\) into prime causes \(d_a,d_b\) and add an equivalence relation \(d_a\equiv d_b\), with all events consistent; the canonical construction is an adjunction into prime event structures with equivalence, not a choice of one history (pp. 4:6–4:9).

So "the causal past of an event" is canonical only under the structural restriction that events have unique prime causes. Relaxing that restriction yields an intrinsically multivalued history; the canonical object becomes an equivalence class of histories.

---

## 3. Operational equivalence decides behavioral prime decompositions

Milner–Moller [MM93] give the cleanest known positive/negative boundary for finite fabrics.

### 3.1 Positive: strong bisimulation

Let \(\mathcal B\) be the finite process terms over \(0\), prefix, \(+\) and \(\parallel\). Strong bisimilarity is a congruence and satisfies a **Cancellation Lemma**: \(P\parallel R\equiv_{\mathrm{bis}}Q\parallel R\) implies \(P\equiv_{\mathrm{bis}}Q\) (Lemma 2.3, p. 359). Using induction on term size, they prove:

**Theorem 2.4 [MM93, p. 360].** Every finite term \(P\in\mathcal B\) can be expressed uniquely up to strong bisimilarity as a parallel composition of prime terms (irreducible non-\(0\) terms). The decomposition is unique as a multiset of behavioral equivalence classes of primes.

This is a genuine finite canonicity theorem: associativity/commutativity are absorbed, and the factors are prime under the *semantics*, not merely under event partition.

### 3.2 Negative: failures and traces destroy uniqueness

**Failures equivalence (van Glabbeek, reported in [MM93, p. 361]).** Let \(a^n\) denote \(n\) consecutive \(a\)-prefixes, \(P_1\equiv a+a^2\), \(P_2\equiv a+a^2\), \(Q_1\equiv a\), \(Q_2\equiv a+a^2+a^3\), with \(\mathrm{Act}=\{a\}\). All four are prime for \(\equiv_{\mathrm{fail}}\), \(P_i\not\equiv_{\mathrm{fail}}Q_j\) for all \(i,j\), yet
\[
P_1\parallel P_2\equiv_{\mathrm{fail}}Q_1\parallel Q_2.
\]
Their common failures are exactly
\[
(\varepsilon,\varnothing),(a,\varnothing),(a^2,\varnothing),(a^2,\{a\}),(a^3,\varnothing),(a^3,\{a\}),(a^4,\varnothing),(a^4,\{a\}).
\]
Thus the failures-equivalence class of the behavior has two different multisets of prime factors: \(\{P_1,P_2\}\) and \(\{Q_1,Q_2\}\). A failures-only observer cannot know which causal decomposition is realized.

**Trace equivalence (Hirshfeld, reported in [MM93, p. 362]).** Let \(A=\{\varepsilon,a,b\}\) and \(B=\{\varepsilon,a,aa,b,bb\}\) be finite prefix-closed trace languages, with alphabet \(\{a,b\}\). Both are prime under the shuffle product, yet
\[
A\parallel A\parallel A =_{\mathrm{tr}} A\parallel B.
\]
The same trace behavior has a three-factor prime decomposition and a two-factor prime decomposition. We verified both counterexamples directly by finite-language/LTS computation: the failures list above, primitivity of \(P_1,P_2,Q_1,Q_2\) under \(\equiv_{\mathrm{fail}}\), and \(A\parallel A\parallel A=A\parallel B\) with \(A,B\) shuffle-prime.

**Why the boundary lies here.** Failures and traces forget which choices/concurrencies are correlated across factors; strong bisimulation records the branching structure of every state. The uniqueness theorem is therefore not a fact about a bare set of events; it is a fact about behavior together with an equivalence fine enough to distinguish the causal product. It also shows that congruence of \(\equiv\) with respect to \(\parallel\) is insufficient: all three equivalences are congruences, yet only the finest one gives unique decomposition.

### 3.3 Strong bisimulation is canonical but not faithful to causal order

A crucial limitation: strong bisimulation still ignores occurrence identity/multiplicity when labels coincide. For one label \(a\),
\[
a.a \equiv_{\mathrm{bis}} a\parallel a,
\]
and also \(\equiv_{\mathrm{fail}}\) and \(\equiv_{\mathrm{tr}}\). More generally, an unlabelled \(n\)-event chain and \(n\) pairwise incomparable events have the same labelled transition system up to bisimulation: every state is determined only by how many events have occurred. Consequently, the unique bisimulation-prime decomposition of a chain \(a.a\) is the multiset \(\{a,a\}\), indistinguishable from the genuinely parallel fabric \(a\parallel a\). Distinct natural labels restore order: \(a.b\not\equiv_{\mathrm{bis}}a\parallel b\) because the latter admits \(ba\) and \(b\) as traces.

**Consequence.** Behavioral prime decomposition answers "what independent processes generate this observable behavior?", not "what was the actual causal realization?". To recover causal order from behavior one needs event-sensitive labels, branching/conflict structure, or a richer observation that counts event occurrences.

### 3.4 Infinite and unbounded fabrics

The positive theorem is finite-only. Milner–Moller p. 362 report that for infinite processes unique finite prime decomposition fails even under bisimulation: \(a^*\) satisfies \(a^*=a\parallel a^*\), so if \(a^*=P_1\parallel\cdots\parallel P_n\) some \(P_j=a^*\), but \(a^*\) is not prime; Groote's pure counterexample satisfies \(P=P\parallel P\); and infinite-state pure counter-networks \(C_i\) satisfy \(C_i=\mathrm{up.down}\parallel C_i\). They prove a cancellation lemma for live finite-state processes (Lemma 3.3, p. 363) but leave unique decomposition of live finite-state processes as a conjecture. This is a direct warning for any program that treats sustained/generative computation as necessarily unbounded: the finite canonicality theorem does not automatically extend, and may fail even with a branching-sensitive equivalence.

---

## 4. Observer dependence: supplied interfaces are part of the decomposition

1. **Causal abstraction.** Beckers–Halpern define constructive abstraction by a *partition* \(\mathcal P=\{\vec Z_1,\dots,\vec Z_{n+1}\}\) of low-level variables, with \(\vec Z_i\) mapped to high-level variable \(Y_i\) and \(\vec Z_{n+1}\) marginalized (Definition 3.19, [BH19]). The partition is part of the abstraction specification, not derived uniquely from the low-level model. They show exact transformations can relate unrelated models when the allowed intervention set is sparse (Example 3.4) and that whether a macro model counts as an abstraction can depend on which interventions are allowed (Example 3.18). The causal-decomposition conclusion is thus relative to an intervention interface.
2. **Local causal states.** Rupe–Crutchfield define causal states by predictive equivalence of pasts; temporal causal states are the unique minimal sufficient statistic for predicting the future given the supplied past/future split (p. 4 of [RC18]). Local causal states generalize this to lightcones \(L^-,L^+\), but require choosing finite lightcone horizons \(h^-,h^+\) and speed of propagation \(c\) as inference parameters (pp. 5–6). Domains are regions where the local causal state field has spacetime translation symmetries; coherent structures are localized deviations from those symmetries (pp. 3, 22). Thus the partition is canonical *conditional on* the chosen lightcone template; analyses of different cellular automata indeed use different horizons (\(h^-=h^+=3\) for ECA 54; \(h^-=8,h^+=3\) for ECA 18). The authors argue Euclidean-isometry objectivity (p. 23), but this is objectivity relative to the supplied lightcone and lattice construction, not a derivation of objects independent of those assumptions.
3. **Interface consistency versus global object (analogy only).** In the sheaf-theoretic treatment of contextuality, overlapping measurement contexts carry local data that agree on overlaps (no-signalling), while contextuality is precisely the obstruction to a global section [AB11, abstract]. This is not a claim about physical decomposition here; it is a mathematical warning that pairwise interface agreement need not glue into one global object. The overlapping maximal convex subsets and split interfaces above have the same logical form: locally consistent pieces may not admit a preferred global partition.

---

## 5. Summary table: what forces or precludes canonical decomposition

| Decomposition notion | Canonical object | Condition forcing canonicity | What fails / counterexample |
|---|---|---|---|
| Structural parallel components | Finest partition into connectivity components of \(H(F)\) | Include conflict as interaction; no cross relations | False split if only causal order is used (\(a\#b\)); shared causes bind concurrency (diamond) |
| Ordinal-sum (epochs) | Unique finest factors | Finite poset; incomparability graph components | Coarse cuts non-unique; \(2^{n-1}\) convex partitions of an \(n\)-chain |
| Modules | Unique strong-module tree | Restrict to non-overlapping (strong) modules; partitive family | Ordinary modules overlap (\(K_3\): \(\{a,b\},\{b,c\}\)); multiple modular partitions; binary bracketings are gauge |
| Causal-convex objects | Intrinsic family of maximal proper convex subsets | Allow overlap; do not demand partition | Not a partition; diamond pieces overlap at \(\{b,c\}\) |
| Separator/interface | Components of \(F\setminus S\) for fixed \(S\) | Unique relevant separator or extremal anchor; or all splits of a partitive family | Multiple minimal separators (ladder \(S_1,S_2\)); boundary ownership; non-strongly-connected split decomposition has no unique tree |
| Causal histories | Unique \([e]\) in prime event structures | Unique prime cause per event | General event structures: disjunctive/parallel causes give multiple extremal histories (doctors example); canonical version uses equivalence classes |
| Behavioral prime factors | Unique multiset up to \(\equiv\) | Strong bisimulation on finite terms (cancellation + induction) | Failures/trace counterexamples; infinite processes \(a^*=a\parallel a^*\), \(P=P\parallel P\); bisimulation conflates \(a.a\) with \(a\parallel a\) |
| Macro-variables | Unique only relative to supplied abstraction map | Explicit partition/intervention specification; strong abstraction | Exact transformations too broad; constructive abstraction supplies partition (Beckers–Halpern) |
| Local causal states / coherent structures | Unique predictive partition once lightcone template fixed | Supplied past/future split, \(h^-,h^+,\!c\); lattice finite propagation | Different templates/horizons; no unique observer-independent choice |

---

## 6. Consequences for the central question

1. **Coherent objects are not automatic from causal structure.** A fabric has intrinsic finest parallel components and (for posets) finest ordinal factors, but richer object notions (intervals, modules, interfaces, causal histories) require choosing a composition/observation law. Overlap and boundary ownership are genuine structural phenomena, not artifacts of incomplete knowledge (diamond, ladder, doctors example).
2. **Canonicality has identifiable sufficient conditions.** Unique decomposition arises when one has (a) a partitive family and takes strong members (strong modules, splits of strongly connected graphs), (b) a connectivity graph whose components are forced (parallel factors), (c) a unique/anchor-selected separator, or (d) a finite behavioral equivalence with cancellation and a size/termination argument (strong bisimulation of finite processes).
3. **Canonicality has sharp failure modes.** Coarser operational equivalences (failures, traces), infinite/unbounded behavior, overlapping ordinary modules, multiple minimal separators, disjunctive causes, and supplied observer templates each destroy uniqueness. Some failures are intrinsic and can be resolved only by enriching the object: multivalued causal histories with equivalence classes, overlapping canonical covers, or local-to-global sheaf-style compatibility.
4. **Sustained generative computation may need overlap rather than partition.** If open-ended computation requires unbounded causal depth, repair, or contexts that share boundary events, then finite unique-prime-decomposition theorems are not the right canonicity target. The more appropriate target may be a canonical family of overlapping substructures (all maximal convex pieces, split trees with virtual interfaces, or equivalence-class unfoldings), plus invariance of that family under admissible interventions and representations.
5. **Do not claim physical curvature/dimension from these observations.** All results are combinatorial/operational, about decomposition and observer dependence in finite relational systems; they are compatible with geometric and non-geometric fabrics and entail no relativity/quantum-gravity claim.

### Limits and next questions

- The formal results here concern finite binary-conflict prime event structures and finite process terms. Higher-arity consistency, stochastic/probabilistic fabrics, quantum operational models, and infinite/generative fabrics remain open.
- The structural examples are small and were checked computationally; no Lean formalization was undertaken in this lane.
- Open: whether a canonical maximal-convex cover or split-tree-like structure is stable under local rule evolution; whether live finite-state processes satisfy unique decomposition (Milner–Moller conjecture); whether a notion of "object" can be selected from interventions rather than supplied; and how probabilistic weighted decompositions trade uniqueness for statistical identifiability.
- A promising redirection is to treat non-unique decomposition as a feature: represent a fabric by the canonical *set* of admissible decompositions and ask which invariants (component counts, interfaces, histories, resource bounds) are shared across all of them. This preserves the `DIRECTION.md` emphasis on observer equivalence and independent exploration rather than forcing a single ontology.

---

## References and primary-source evidence

All external sources below were read via web search/fetch; theorem/definition/page locations are given where available.

1. **[MM93]** R. Milner and F. Moller, "Unique decomposition of processes," *Theoretical Computer Science* 107(2) (1993) 357–363. DOI: 10.1016/0304-3975(93)90176-T. PDF: `https://www.pure.ed.ac.uk/ws/portalfiles/portal/15221298/Unique_decomposition_of_processes.pdf`.
   - Language \(\mathcal B\), strong bisimulation: pp. 358–359.
   - Cancellation Lemma 2.3: p. 359. Unique prime decomposition Theorem 2.4: p. 360.
   - Failures equivalence; van Glabbeek counterexample \(P_1=P_2=a+a^2,\ Q_1=a,\ Q_2=a+a^2+a^3\) and failure list: p. 361.
   - Trace-equivalence counterexample \(A=\{\varepsilon,a,b\}\), \(B=\{\varepsilon,a,aa,b,bb\}\), \(A\parallel A\parallel A=A\parallel B\): p. 362.
   - Infinite-process counterexamples \(a^*=a\parallel a^*\), Groote's \(P=P\parallel P\), \(C_i\) nets: p. 362; live finite-state cancellation Lemma 3.3 and open conjecture: p. 363.
2. **[HP09]** M. Habib and C. Paul, "A survey on algorithmic aspects of modular decomposition," arXiv:0912.1457v2 (2009), PDF `https://arxiv.org/pdf/0912.1457`.
   - Definition 1 (partitive family), Definition 2 (strong element), Definition 3 (degenerate/prime): p. 3.
   - Theorem 1 [CHM81] representation of partitive families by strong-element tree: p. 3.
   - Definition 5 (module), Lemma 2 (modules form partitive family): pp. 4–5.
   - Definition 6 and unique maximal modular partition: p. 5; Theorem 2 (Modular decomposition theorem) [Gal67, CHM81]: pp. 6–7; unique tree, parallel/series/prime nodes, p. 7.
3. **[DVW23]** M. de Visme and G. Winskel, "Causal unfoldings and disjunctive causes," *Logical Methods in Computer Science* 19(2):4 (2023), pp. 4:1–4:30. PDF: `https://strathprints.strath.ac.uk/85878/1/de_Visme_Winskel_LMCS_2023_Causal_unfoldings_and_disjunctive.pdf`.
   - Prime event structure \((E,\le,\mathrm{Con})\), unique causal history \([e]\): §2.1, pp. 4:4–4:5.
   - General event structures and parallel causes: §2.2, p. 4:4.
   - Doctors example \(a,b,d\) with disjunctive enabling of \(d\); failure of naive unfolding; need for equivalence classes \(d_a\equiv d_b\): Example 2.1 and §3, pp. 4:6–4:7.
   - Extremal causal realisation "need not be unique": §4.2, p. 4:8.
4. **[JLM11]** B. L. Joeris, S. Lundberg, R. M. McConnell, "O(m log n) split decomposition of strongly connected graphs," preprint, 19 May 2011. PDF: `https://www.cs.colostate.edu/~rmm/splitDecomp2010.pdf`.
   - Cunningham's unique split decomposition of strongly connected graphs and tree representation: pp. 1, 5–7.
   - For arbitrary (not strongly connected) digraphs "there is no longer a unique decomposition tree"; maximal split sets can properly overlap: p. 10 and Fig. 12.
5. **[BH19]** S. Beckers and J. Y. Halpern, "Abstracting causal models," AAAI-19, arXiv:1812.03789v4. PDF: `https://arxiv.org/pdf/1812.03789`.
   - Exact transformation Definition 3.1; over-broad exact transformations Example 3.4; abstraction dependence on allowed interventions Example 3.18.
   - Constructive abstraction Definition 3.19: high-level mapping includes a partition of low-level variables (supplied, not uniquely derived).
6. **[RC18]** A. Rupe and J. P. Crutchfield, "Local causal states and discrete coherent structures," arXiv:1801.00515v1 (2018). PDF: `https://arxiv.org/pdf/1801.00515`.
   - Causal states as unique minimal sufficient statistic for prediction from a supplied past/future split: p. 4.
   - Local causal states via lightcones \(L^-,L^+\), with finite horizons \(h^-,h^+\) and speed \(c\) as inference parameters: pp. 5–6.
   - Domains as translation-symmetry regions of the local causal state field; coherent structures as localized deviations: pp. 3, 22.
   - Different lightcone horizons used for ECA 54 (\(h^-=h^+=3\)) and ECA 18 (\(h^-=8,h^+=3\)): pp. 13, 18–19 (see figure captions).
   - Objectivity under Euclidean isometries: p. 23.
7. **[AB11]** S. Abramsky and A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New Journal of Physics* 13 (2011) 113036, arXiv:1102.0264. Abstract: contextuality corresponds to obstructions to the existence of global sections; used here only as a mathematical analogy for interface compatibility versus global gluing.

### Computational checks run for this report

A small inline Python finite-term checker (not committed; `/tmp/check_b3.py`) implemented trace sets, failures, strong bisimulation, and bounded prime-factor search for finite terms. It confirmed:
- \(P_1\parallel P_2\equiv_{\mathrm{fail}}Q_1\parallel Q_2\) with exactly the failure list quoted on p. 361, while \(P_1,P_2,Q_1,Q_2\) are failures-prime and pairwise failures-inequivalent; the two products are not strongly bisimilar.
- \(A\parallel A\parallel A\) and \(A\parallel B\) have identical 15-word trace sets and \(A,B\) are shuffle-prime.
- \(a.a\equiv_{\mathrm{bis}}a\parallel a\) (also equal under failures and traces), while \(a.b\not\equiv_{\mathrm{bis}}a\parallel b\).
These checks support the finite examples; they are not a proof assistant formalization.
