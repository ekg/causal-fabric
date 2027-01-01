# G1 — The Observer as an Extended Computational Substructure

*Computation as Spacetime, Wave 1, lane G1.*
*Working paper: definitions, propositions, counterexamples, literature comparison. No numerical experiments and no Lean formalization were performed. No priority/novelty claim is made; verification status of sources is recorded in §9.*

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question (from `DIRECTION.md`).** `DIRECTION.md` asks what properties the world must have for sustained, generative organization and computation to exist, and insists that no global clock, foliation, metric, spatial lattice, dimension, graph topology, or external state description be assumed at the outset. This lane addresses the sub-question: **given a causal fabric with no supplied global state, time, labels, coordinates, or preferred foliation, what can an observer that is itself an extended computational substructure of that same fabric establish, and how does its architecture constrain that?**
2. **Alternative explanations, competing formulations, assumptions.** (a) An omniscient observer external to the fabric reads a global state or a preferred slice; (b) a point observer reads the entire causal past of a single event; (c) an **extended observer stage** has a coherent set of constitutive events, a readout boundary, restricted access, and bounded or unbounded internal memory; (d) only observer-relative or structural facts are available. I adopt (c) as the working formulation and compare (a), (b), and (d). Explicitly declared assumptions: a prime-event-structure presentation with a partial order, a conflict relation, and event types; no local finiteness, bounded degree, metric, dimension, topology, or uniformity is assumed unless stated. Access maps and record maps are abstract architecture data. "Establishable" is always relative to a stated class of admissible fabrics and architectures. Competing explanation for any limitation: it might be an artifact of a coarse observer architecture rather than a property of the fabric; the theorems below separate these by parameterizing on architecture.
3. **What would count as a conceptual advance, a boundary result, or a failure.** Advance: a precise, non-circular account of embedded observation that uses only causal order and internal structure; a taxonomy of observational equivalence, accessibility, and intrinsicality; and theorems showing how architecture changes establishable facts. Boundary results: intrinsic-but-unrecoverable properties; symmetry no-go theorems for absolute labels/order; local underdetermination; integration constraints. Failure: definitions that collapse into vacuity, grant an external global observer, or cannot separate architecture effects from fabric structure. Whether these results advance the central question (rather than merely formalizing it) remains to be judged at synthesis; §7 lists concrete consequences and §8 lists what is not shown.
4. **Avoiding checklist progress.** This report is not organized around maximizing theorem or counterexample count. The organizing target is the distinction between **existence in the fabric**, **causal accessibility**, **recordability under an architecture**, and **observer-independent intrinsicality**. A theorem is useful only if it separates these or constrains coherent extended observers; otherwise it is omitted.
5. **Unresolved and possible redirection.** The main gaps are: a causal-fabric analogue of graph fibrations/minimum bases; a classification of admissible finite architectures; dynamics of observers that build and repair their own body; and the link from observer architecture to generativity (lane I). If the access/record abstraction is too permissive to prove non-trivial necessary conditions for computation, the next step should add explicit local-transition and resource axioms rather than multiply more abstract observer theorems.

## 1. Setting: causal fabrics without a supplied time or state

### 1.1 Causal fabric

**Definition 1 (Causal fabric; prime-event-structure presentation).** A causal fabric is a quadruple

\[
\mathcal F=(E,\preceq,\#,\lambda)
\]

where:

- \(E\) is a nonempty set of events;
- \(\preceq\) is a partial order on \(E\); write \(x\prec y\) for \(x\preceq y\) and \(x\neq y\);
- \(\#\) is an irreflexive symmetric conflict relation, hereditary downward: \(x\#y\) and \(x'\preceq x\) imply \(x'\#y\);
- \(\lambda:E\to\Lambda\) is an event-type map (possibly trivial).

A **configuration** is a subset \(H\subseteq E\) that is conflict-free (no \(x,y\in H\) with \(x\#y\)) and downward closed (\(y\in H\) and \(x\preceq y\) implies \(x\in H\)). Write \(\mathrm{Conf}(\mathcal F)\) for the set of configurations. A **causal-poset fabric** is the special case \(\#=\emptyset\) with trivial \(\lambda\); then every downward-closed subset is a configuration.

The event symbols are names for mathematical description only. All definitions and results below quantify over label/type-preserving isomorphisms and automorphisms; nothing depends on an enumeration of events. The relation \(\preceq\) is the only primitive temporal notion: there is **no global linear order, no maximal antichain selected as "the present," no time coordinate, no spatial coordinate, no metric, no dimension, and no foliation**. In particular, when \(x\) and \(y\) are incomparable (written \(x\parallel y\)), the fabric itself does not order them.

For \(x\in E\) and \(S\subseteq E\), write

\[
\downarrow x=\{y:y\preceq x\},\qquad \downarrow S=\bigcup_{x\in S}\downarrow x,
\]
\[
\uparrow x=\{y:x\preceq y\},\qquad \uparrow S=\bigcup_{x\in S}\uparrow x.
\]

If \(H\in\mathrm{Conf}(\mathcal F)\) and \(b\in H\), then \(\downarrow b\subseteq H\); in a prime event structure \(\downarrow b\) is always conflict-free and hence itself a configuration. A **slice** (if one is ever supplied externally) would be a maximal antichain or a deliberate linear extension; it is never intrinsic data of \(\mathcal F\).

Because conflict is part of the fabric, an event remains in \(E\) even when it belongs to no configuration compatible with another event. This models the program's distinction between the **complete fabric** and a particular **history**: selecting a configuration does not delete conflicting or non-chosen events from \(\mathcal F\).

**Definition 1.1 (Causal components).** The **comparability graph** of \(\mathcal F\) has vertex set \(E\) and an edge between distinct \(x,y\) exactly when \(x\preceq y\) or \(y\preceq x\). A **causal component** is a connected component of this graph. This graph is *derived* from the order, not assumed as spatial or network topology.

Events in different causal components are incomparable and have neither a common future nor a common past inside the fabric; a chain of causal comparisons cannot connect them. Hence no order-theoretic route can transmit a record between components.

### 1.2 What is not assumed

No global time or global present; no fixed foliation; no spatial lattice, dimension, metric, or graph topology; no supplied event labels, coordinates, process IDs, or port numbers; no assumption that every event has finitely many predecessors; no assumption that the fabric has a top event above all events; no assumption that all events lie in one causal component. Local finiteness, bounded degree, uniformity, and a top event are specializations to be declared explicitly when used (for instance when importing results from anonymous-network theory).

## 2. Embedded observers and their views

### 2.1 Observer stage and architecture

**Definition 2 (Embedded observer stage).** Let \(\mathcal F=(E,\preceq,\#,\lambda)\) be a causal fabric. An **embedded observer stage** is a triple

\[
\mathcal O=(O,B,\mathcal A)
\]

with the following properties.

1. \(O\subseteq E\) is nonempty and conflict-free (all its events can occur together); events in \(O\) are the observer's *constitutive events* (its body and internal memory).
2. \(B\subseteq O\) is nonempty and is the **readout boundary**: the events whose records count as the observer stage's outputs. We require **integration**, \(O\subseteq\downarrow B\): every constitutive event causally precedes some boundary event. Thus every part of the stage can influence a readout.
3. \(O\) is **coherent**: the comparability graph induced on \(O\) is connected. This is an order-theoretic condition, not a supplied network topology. It rules out a "stage" consisting of causally unrelated fragments that merely happen to be listed together.
4. \(\mathcal A=\{A_b\}_{b\in B}\) is a family of **access sets** with \(A_b\subseteq\downarrow b\). The readout at \(b\) may depend on events in \(A_b\) (and on internal structure of \(O\cap\downarrow b\)); events in \(\downarrow b\setminus A_b\) are in the causal past but not accessed.

An **architecture type** \(\alpha\) specifies which triples \((O,B,\mathcal A)\) are admissible and, for each \(b\in B\), a nonempty set \(M_b\) of possible record values together with a readout function

\[
r_b:\ \mathrm{AdmView}_\alpha(b)\longrightarrow M_b,
\]

where \(\mathrm{AdmView}_\alpha(b)\) is the class of admissible accessible views (defined in Definition 3). An architecture may specify a finite memory bound \(|M_b|\le m\), a restriction on the number of boundary events, a causal-radius or interaction-depth bound, or unrestricted memory. Crucially, **the architecture is modelled as structure carried by events inside the same fabric**; no external device or observing agency is introduced. A record is not a "copy of the global state"; it is a value produced at a boundary event from the observer's own accessible structure.

**Definition 3 (Causal view, accessible view, record).** Let \(\mathcal O=(O,B,\mathcal A)\) be an embedded stage in \(\mathcal F\).

- The **causal view** at \(b\in B\) is the isomorphism class of the rooted pointed fabric
  \[
  \mathrm{CV}_{\mathcal O}(b):=\bigl[\mathcal F\restriction\downarrow b;\ b\bigr],
  \]
  preserving \(\preceq,\#,\lambda\). It is the full causal past of \(b\), whether or not the observer can read it.
- The **accessible view** at \(b\) is the isomorphism class
  \[
  \mathrm{AV}_{\mathcal O}(b):=\bigl[\mathcal F\restriction A_b;\ O\cap\downarrow b,\ B\cap\downarrow b,\ \text{architecture data}\bigr],
  \]
  i.e. the accessed part of the past together with the observer's internal events and architecture. The full causal past \(\downarrow b\) may be much larger than \(A_b\).
- The **record** of the stage is the tuple
  \[
  R_{\mathcal O}(B):=\bigl(r_b(\mathrm{AV}_{\mathcal O}(b))\bigr)_{b\in B}\in\prod_{b\in B}M_b.
  \]

An architecture is **faithful** if \(A_b=\downarrow b\) for every \(b\in B\) and the readout map is injective on accessible views up to isomorphism, so that the record determines the entire causal past at \(B\). Even a faithful architecture with unbounded memory does not automatically see events outside \(\downarrow B\).

**Operational consequence (no global present).** A stage with boundary \(B\) is a *local* object: its entire record is a function of \(\mathcal F\restriction\downarrow B\) and its architecture. It is not a state of the whole fabric. Saying that an observer persists means specifying a directed family of stages (an **observer history**) whose readout events are linked by causal order; it does not assume a global time parameter.

**Definition 3.1 (Observer history; operational clock).** An **observer history** is a family of embedded stages \((\mathcal O_i)_{i\in I}\) ordered by causal extension: for \(i<j\), every boundary event of \(\mathcal O_i\) precedes (or is compatible with and below) some boundary event of \(\mathcal O_j\), and the later observer contains the earlier constitutive events in its causal past. A **thread** of readout events is a chain \(b_0\prec b_1\prec\ldots\) in \(O\). An **operational clock** is a thread together with an architecture that reads successive events. Its "ticks" are intrinsic to the observer's chain; they are not a supplied global time coordinate. Relative motion and frame transformations are not definable from the order alone and are left open (§8); they would require additional derived geometry.

### 2.2 Internal memory is a causal substructure

There is no separate memory medium in Definition 2. Internal memory is carried by the arrangement and types of events in \(O\): distinctions in internal state correspond to distinctions in the causal structure/readout of \(O\cap\downarrow b\). Thus "memory capacity" is not an extra primitive; it is the number of record values \(|M_b|\) that the architecture can realize, and can be bounded independently as a resource. This also means that an observer can build, alter, or repair parts of its own memory only through further events inside the same fabric; architecture is endogenous.

## 3. Observational equivalence, record algebras, and recoverability

### 3.1 Observational equivalence

Fix an architecture type \(\alpha\) and a class \(\mathscr C\) of admissible pointed fabrics/scenarios closed under label-preserving isomorphism. A **scenario** is a pair \((\mathcal F,\mathcal O)\) with \(\mathcal F\in\mathscr C\) and \(\mathcal O\) an embedded \(\alpha\)-stage in \(\mathcal F\).

**Definition 4 (Observational equivalence).** Two scenarios \(s=(\mathcal F,\mathcal O)\) and \(s'=(\mathcal F',\mathcal O')\) are **\(\alpha\)-observationally equivalent**, written \(s\equiv_\alpha s'\), iff their records agree after matching boundary events:
\[
R_{\mathcal O}(B)=R_{\mathcal O'}(B')
\]
under an isomorphism of the index/boundary structure (for a single boundary event, simply \(R_{\mathcal O}(b)=R_{\mathcal O'}(b')\)).

Two further equivalences are useful:

- **Causal-past equivalence:** \(\mathrm{CV}_{\mathcal O}(b)\cong\mathrm{CV}_{\mathcal O'}(b')\) for the boundary event(s).
- **Full causal equivalence:** \(\mathcal F\cong\mathcal F'\) via a \(\lambda\)-preserving isomorphism carrying \(\mathcal O\) to \(\mathcal O'\).

**Proposition 3.1 (Ordering of equivalences).** For every architecture \(\alpha\),
\[
\text{full causal equivalence}\ \Longrightarrow\ \text{causal-past equivalence}\ \Longrightarrow\ \alpha\text{-observational equivalence}.
\]
For a faithful architecture, the second implication is an equivalence (record equality \(\Leftrightarrow\) causal-past isomorphism) *at the boundary*, but still does not imply full causal equivalence. Without faithfulness, even causal-past equivalence need not imply observational equivalence? No: if two pasts are isomorphic, the accessible views/records can be matched by transporting the architecture, so causal-past equivalence implies observational equivalence for all architectures. The first implication is strict in general (local underdetermination, Theorem 4.3); the second is strict when readout forgets distinctions (Example C3, §6). For architectures that read only a proper subset or use a many-to-one record map, observational equivalence can be strictly coarser than causal-past equivalence.

*Proof.* An isomorphism of full fabrics restricts to an isomorphism of any definable past and transports the internal observer data and record functions; hence the implications. Strictness is witnessed by the examples cited. \(\square\)

**Definition 5 (Architecture refinement/simulation).** Let \(\alpha_1,\alpha_2\) be architecture types on a common scenario class. Say \(\alpha_1\) is **simulated by** \(\alpha_2\), written \(\alpha_1\preceq\alpha_2\), if for every scenario there is a function \(h\) with
\[
R_{\mathcal O_1}=h\bigl(R_{\mathcal O_2}\bigr)
\]
whenever both architectures are embedded on a common fabric/stage (or across the specified comparison class). Intuitively \(\alpha_2\) can compute everything \(\alpha_1\) records.

**Proposition 3.2 (Refinement monotonicity).** If \(\alpha_1\preceq\alpha_2\), then every property establishable with architecture \(\alpha_1\) is establishable with \(\alpha_2\), and \(\equiv_{\alpha_2}\subseteq\equiv_{\alpha_1}\) (on the common class). In particular, enlarging the access set \(A_b\) or the record state set \(M_b\), or adding causally later readout events that retain earlier records, can only refine observational equivalence. Adding an internal ordered readout chain of events can refine records, but the order it adds is an order among the observer's own events (see Theorem 5.3).

*Proof.* If \(R_1=h\circ R_2\), equality of \(R_2\)-records implies equality of \(R_1\)-records. \(\square\)

### 3.2 Record algebras and what can be established

**Definition 6 (Record algebra and establishability).** Fix architecture \(\alpha\) and a scenario class \(\mathscr S\) with a fixed stage \(\mathcal O\) (or a fixed family of stages). The record map \(R=R_{\alpha}:\mathscr S\to M\) (write \(M=\prod_{b\in B}M_b\)) induces the **record algebra**
\[
\Sigma_{\alpha,\mathcal O}:=\sigma\bigl(\{R^{-1}(m):m\in M\}\bigr),
\]
the \(\sigma\)-algebra of subsets of \(\mathscr S\) measurable with respect to the record. A property \(P:\mathscr S\to\{0,1\}\) is **establishable by the observer (at this stage, relative to \(\mathscr S\))** iff \(P^{-1}(1)\in\Sigma_{\alpha,\mathcal O}\); equivalently, \(P\) is constant on every record class.

For a property \(P\) of fabrics in a class \(\mathscr C\), say \(P\) is **uniformly \(\alpha\)-recoverable on \(\mathscr C\)** if there is a protocol (decision rule) \(\Pi\) such that for every \(\mathcal F\in\mathscr C\) and every embedded \(\alpha\)-stage \(\mathcal O\) in \(\mathcal F\),
\[
\Pi\bigl(R_{\mathcal O}(B)\bigr)=P(\mathcal F).
\]
Uniformity over all admissible observers is deliberate: if two different embedded observers can have the same record in fabrics with different \(P\)-values, then the record alone does not establish \(P\), even if some specially placed observer could be told the answer by prior knowledge. (A weaker existential notion, "there exists an observer in \(\mathcal F\) that decides \(P\)," is also definable; I use the uniform notion for the results below and flag it when relevant.)

**Proposition 3.3 (Recoverability implies intrinsicality).** Assume architecture types are isomorphism-invariant (defined without supplied labels, coordinates, or foliations). If \(P\) is uniformly \(\alpha\)-recoverable on \(\mathscr C\), then \(P\) is invariant under label-preserving isomorphism of fabrics in \(\mathscr C\). If \(\alpha\) includes extra structure (IDs, coordinates, a chosen foliation), the conclusion holds only for isomorphisms preserving that extra structure; \(P\) need not be absolutely intrinsic.

*Proof.* Let \(h:\mathcal F\to\mathcal F'\) be a label-preserving isomorphism in \(\mathscr C\) and let \(\mathcal O\) be any \(\alpha\)-stage in \(\mathcal F\). Then \(h(\mathcal O)\) is an \(\alpha\)-stage in \(\mathcal F'\) with the same accessible view and record. Uniform recoverability gives \(P(\mathcal F)=\Pi(R_{\mathcal O}(B))=\Pi(R_{h(\mathcal O)}(h(B)))=P(\mathcal F')\). In the presence of extra structure, the same argument applies to the structure-preserving isomorphisms only. \(\square\)

The converse fails: an intrinsic property need not be recoverable; see Theorem 5.5 (finite versus infinite causal chains). This is the central separation between **existence/intrinsicality** and **observability**.

## 4. Accessible and inaccessible regions

### 4.1 Four notions of inaccessibility

Let \(\mathcal O=(O,B,\mathcal A)\) be an embedded stage in \(\mathcal F\).

**Definition 7 (Accessibility taxonomy).**

1. **Causal accessibility / causal horizon.** The **causally accessible region at \(B\)** is
   \[
   C_{\mathcal O}:=\downarrow B=\bigcup_{b\in B}\downarrow b.
   \]
   Its complement \(H_{\mathrm{caus}}(\mathcal O):=E\setminus\downarrow B\) is the **causal horizon** of the stage. No event in the horizon can have any causal influence on any boundary readout.
2. **Access accessibility.** The **accessed region** is
   \[
   A_{\mathcal O}:=\bigcup_{b\in B}A_b\subseteq\downarrow B.
   \]
   Events in \(\downarrow B\setminus A_{\mathcal O}\) are in the causal past but are not read by this architecture (a memory/readout limitation, not a causal barrier).
3. **Record accessibility / erasure.** An event/distinction \(x\) is **record-accessible** at the stage if some two scenarios in the comparison class differing in \(x\) have different records. If no such pair exists, the distinction is **record-inaccessible** (erased by the readout). Readout maps can be many-to-one; hence causal presence in the past does not imply recordability.
4. **Component accessibility.** Let \(\mathrm{Comp}(\mathcal O)\) be the causal component of \(\mathcal F\) containing \(O\). Events outside \(\mathrm{Comp}(\mathcal O)\) are **absolutely causally inaccessible to any extension of this observer**, since no sequence of causal comparisons can connect them to \(O\).

**Theorem 4.1 (Causal horizon theorem).** Every record \(R_{\mathcal O}(B)\) is a function of \(\mathcal F\restriction\downarrow B\) and the architecture; in particular it is independent of all events in \(E\setminus\downarrow B\). If \(x\notin\downarrow b\) for every \(b\in B\), then \(x\) is causally inaccessible at the stage.

*Proof.* By Definition 3, \(A_b\subseteq\downarrow b\) and \(r_b\) depends only on the accessible view \(\mathcal F\restriction A_b\) and internal events \(O\cap\downarrow b\subseteq\downarrow B\). The induced subfabric on \(\downarrow B\) contains all these. \(\square\)

**Theorem 4.2 (Component locality).** Any coherent integrated observer stage \(\mathcal O\) lies in a single causal component of \(\mathcal F\), and \(A_{\mathcal O}\subseteq\downarrow B\subseteq\mathrm{Comp}(O)\). Hence two causally disconnected components of a fabric can never be integrated into one observer record.

*Proof.* If \(o\in O\), integration gives \(o\preceq b\) for some \(b\in B\). If \(b\in B\), \(b\in O\), and every \(o\in O\) is comparable (below) some \(b\). Coherence says the comparability graph on \(O\) is connected, so all events of \(O\) lie in one component. For \(x\in\downarrow b\) with \(b\in O\), \(x\preceq b\), so \(x\) is in that component too. Thus everything in \(\downarrow B\) is in \(\mathrm{Comp}(O)\). \(\square\)

### 4.2 Local underdetermination

**Theorem 4.3 (Local underdetermination of causal fabrics).** Let \(\mathcal O\) be a stage with boundary \(B\) in \(\mathcal F\). If \(\mathcal F'\) is any causal fabric whose restriction to \(\downarrow B\) is isomorphic to \(\mathcal F\restriction\downarrow B\) through an isomorphism carrying the observer architecture, then \(\mathcal F'\) yields the same record \(R_{\mathcal O}(B)\). Consequently:

1. No event or structural fact outside \(\downarrow B\) can be established from the record.
2. If \(E\setminus\downarrow B\neq\emptyset\), or if \(\mathcal F\) is finite, there exist non-isomorphic fabrics with the same \(\alpha\)-record: for a finite \(\mathcal F\), adjoin one isolated event versus two isolated/incomparable events (or a 2-chain); these extensions do not alter \(\downarrow B\). For infinite fabrics, analogous extensions can be non-isomorphic whenever the fabric has finitely many causal components or a distinguished finite pattern; in general, "same record" at least defines a nontrivial equivalence class.
3. The only case in which the stage's causal past is the whole fabric is \(\downarrow B=E\) (a boundary set above every event). Such a "top boundary" is not guaranteed by Definition 1; it is the analogue of an omniscient/causally bizarre observer, not a generic embedded finite observer.

*Proof.* By Theorem 4.1 the record factors through \(\mathcal F\restriction\downarrow B\); the extensions described have the same restriction on \(\downarrow B\) and hence the same record. Non-isomorphism follows from cardinality (finite case) or the added component pattern. \(\square\)

**Literature precedent (general-relativistic analogue).** Manchak ([M09], Definition on p. 54) defines two spacetimes \((M,g)\) and \((M',g')\) to be **observationally indistinguishable** if for every \(p\in M\) there is \(p'\in M'\) such that the observational pasts \(I^-(p)\) and \(I^-(p')\) are isometric. He proves (p. 55): for any spacetime that is not *causally bizarre* (i.e. not having a point \(p\) with \(I^-(p)=M\)) and satisfies any set \(C\) of local conditions, there exists a non-isometric spacetime satisfying \(C\) and observationally indistinguishable from it. Theorem 4.3 is a discrete, metric-free, architecture-parameterized analogue of this result: "observational past" becomes \(\downarrow B\) (or the accessed part \(A_B\)), and "local isometry" becomes label-preserving isomorphism of causal structure. The GR theorem is a precedent, not a special case: it assumes a smooth Lorentzian manifold and local metric conditions absent here, and it uses point observers rather than extended substructures. It does, however, confirm the conceptual shape of the conclusion: **global structure is generally underdetermined by any observer's bounded past, even when local physics is fixed**.

### 4.3 Integration and common futures

**Theorem 4.4 (Integration requires a common future).** Let \(x,y\in E\). A single boundary record \(r_b\) with \(b\in B\) can depend on both \(x\) and \(y\) only if \(x,y\in\downarrow b\), i.e. \(b\) is a common upper bound of \(x\) and \(y\). More generally, an extended observer can combine information from regions \(S_1,\ldots,S_k\) into one integrated record only if there is a boundary event (or coherent network of boundary events inside \(O\)) in the common future of the relevant events: for a single record, a common upper bound; for a distributed record, a comparability-graph path inside \(O\) connecting readout events whose pasts include the different regions. If two regions have no common future event and no comparability path across components, no observer can integrate them.

*Proof.* If \(x\not\preceq b\), then \(x\notin\downarrow b\), so by Theorem 4.1 the record at \(b\) is independent of \(x\). If \(y\not\preceq b\), likewise. For several boundary events, the record is a tuple; a *single* integrated output is possible only at the causal join. Coherence of \(O\) requires a comparability path; if none exists, the body splits into causally disconnected components and by Theorem 4.2 cannot be one observer. \(\square\)

This is the precise sense in which extended observers are **endogenous**: combining observations from separate regions is itself a causal process requiring an event in a common future. It is not a free "global view." Fabrics may be *conditionally directed* (some region pairs have common futures) without being *globally directed* (all pairs have a common future); only conditional directedness is relevant to local integration.

### 4.4 No single global record; cofinal observers

**Theorem 4.5 (No single-state omniscience).** If \(\mathcal F\) has no event (or finite boundary set) above all events, then every single-boundary stage has a nonempty causal horizon. An infinite observer history with a cofinal set of boundary events can accumulate records whose union covers all events, but no single record in the history contains the whole fabric. In particular, a "global state of the whole fabric at a present" does not exist as an intrinsic object unless one supplies a slice/linear extension or an artificial top event.

*Proof.* If there is no \(b\) with \(E\subseteq\downarrow b\), then for any boundary \(B\) whose union of pasts is not all of \(E\), \(E\setminus\downarrow B\neq\emptyset\). For a cofinal family \((b_i)\), each individual record is a function of \(\downarrow b_i\), which is a proper subset of \(E\) in a causally unbounded fabric; the family \((\downarrow b_i)\) is directed and may cover \(E\), but no finite stage has all of it, and there is no additional "limit record" event unless the fabric has one. \(\square\)

**Theorem 4.6 (Preservation of history versus recoverability).** Suppose \(A_b=\downarrow b\) and \(r_b\) is injective on causal-past isomorphism types. Then record equivalence at \(b\) equals causal-past equivalence: the observer can recover the full causal past up to isomorphism. If \(r_b\) is not injective (e.g. it records only a coarse property of its inputs), two non-isomorphic pasts can yield the same record; the distinctions remain present in the complete fabric and in the histories but are not recoverable by that observer. Thus the fabric can preserve a distinction that the observer's record erases. Reversibility/injectivity of local transitions is a sufficient condition for fuller recovery, not a requirement for the distinction to exist in \(\mathcal F\).

*Proof.* Immediate from the definitions: injectivity gives equality of record scale and past scale; non-injectivity gives counterexamples via two distinct accessible views mapped to one value (Example C3 below). \(\square\)

## 5. Intrinsicality

### 5.1 Four kinds of intrinsicality

**Definition 8.** Fix a causal fabric \(\mathcal F\) and an embedded stage \(\mathcal O=(O,B,\mathcal A)\).

- A property \(P\) of fabrics is **absolutely intrinsic** if it is invariant under every label-preserving isomorphism \(\mathcal F\cong\mathcal F'\) (equivalently, under all automorphisms of each fabric).
- A property \(P\) of pointed scenarios is **\(\mathcal O\)-relative intrinsic** if it is invariant under every label-preserving automorphism \(\phi\) of \(\mathcal F\) that preserves \(O\), \(B\), the access family \(\mathcal A\), and the architecture type (and, if \(\lambda\) is present, preserves \(\lambda\)).
- A property is **architecture-relative** if its truth or availability changes when the architecture type \(\alpha\) changes while the underlying fabric is held fixed (as far as the comparison class permits). It is not a property of \(\mathcal F\) alone.
- A property is **supplied/external** if it is defined only after adding structure not present in \(\mathcal F\): event labels, unique IDs, coordinates, a metric, a chosen linear extension, or a preferred foliation.

The notions are ordered in strength for pointed properties: absolutely intrinsic facts are invariant under *all* automorphisms, hence in particular under those fixing \(\mathcal O\); \(\mathcal O\)-relative facts can depend on the observer substructure. Architecture-relative facts become \(\mathcal O\)-relative once the architecture is fixed in the fabric, but they are not absolute unless the architecture itself is uniquely structurally determined.

### 5.2 Symmetry no-go: no absolute location, label, or orientation

**Theorem 5.1 (Automorphism no-go).** Let \(\phi\) be a label-preserving automorphism of \(\mathcal F\). Suppose \(\phi(O)=O'\), \(\phi(B)=B'\), and \(\phi\) carries the access and readout architecture to that of another admissible stage \(\mathcal O'\). Then the scenarios \((\mathcal F,\mathcal O)\) and \((\mathcal F,\phi(\mathcal O))\) are \(\alpha\)-observationally equivalent: they have identical records. Consequently:

1. No protocol can establish an **absolute location** of the observer among the orbit of \(\mathcal O\) under \(\mathrm{Aut}(\mathcal F)\).
2. No protocol can establish an **absolute label** for an event if the same fabric is presented with labels permuted by an automorphism; at most it can report a structural role.
3. If \(\phi\) fixes \(O,B\) and the architecture but swaps two events \(x,y\) in the view, no establishable \(\mathcal O\)-relative fact can distinguish \(x\) from \(y\). Any report that does so depends on breaking the symmetry by extra structure (inside the observer architecture or supplied externally).

*Proof.* The record is a function of the accessible view (Definition 3); a label-preserving automorphism induces an isomorphism between the accessible views at \(b\) and \(\phi(b)\), and between the internal observer stages. Equal isomorphic views yield equal records. Case 3 follows because an \(\mathcal O\)-relative intrinsic property must be invariant under \(\phi\); a report distinguishing \(x,y\) is not. \(\square\)

**Corollary 5.2 (Relativity of "here" and "now").** If the fabric has a nontrivial automorphism moving an observer stage, "here" is not an absolute fact; it is at best relative to a structural feature preserved by the observer's architecture (a marker, a distinguished event type, an asymmetric causal pattern). Similarly, "now" can only mean the observer's boundary/thread event, not a global slice. Any attempt to assign absolute coordinates must supply a symmetry-breaking structure; if that structure is not intrinsic to the fabric, the resulting coordinate statements are supplied/external.

### 5.3 No intrinsic order of spacelike events; clocks are local

**Theorem 5.3 (Spacelike order is not intrinsic; clock foliation artifact).** Let \(a,b\in E\) with \(a\parallel b\).

1. The fabric's order relation contains neither \(a\prec b\) nor \(b\prec a\); both are incomparable. Any assertion that one "occurred before" the other is either false as a statement about \(\preceq\), or an assertion about a *supplied* total order (a linear extension) not present in \(\mathcal F\).
2. If an observer with an architecture symmetric under swapping \(a,b\) reports a strict order between them (or selects one as earlier/distinguished), Theorem 5.1 gives a contradiction with the autormorphism swapping them (when it exists); more generally, for any two incomparable events, both linear extensions \(a<b\) and \(b<a\) of the finite induced order exist, and a protocol that must be correct in all label-preserving presentations cannot choose one as intrinsic.
3. A clocked observer may have an internal thread \(c_0\prec c_1\prec\cdots\) and may report the order in which its readout events \(r_a,r_b\) occur. That order is a fact about the observer's own events, not about \(a,b\). If the architecture orders the readouts differently, the recorded order changes while \(a\parallel b\) remains true.

*Proof.* Part 1 is immediate from the definition of incomparability. Part 2: the diamond fabric with two incomparable predecessors \(a,b\) of a boundary \(c\) has an automorphism swapping \(a,b\) while fixing \(c\) (Example C2); a symmetric architecture cannot output an invariant distinguishing order. Part 3: readout events are in \(O\) and may be causally ordered even when the external events they read are not; no transitivity from readout order to external order holds. For arbitrary incomparable \(a,b\), if no automorphism swaps them, the fabric may still contain no relation between them; the only way to choose an order is an added linear extension. \(\square\)

**Corollary 5.4 (No preferred foliation).** A foliation is a family of slices or a linear extension of \(\preceq\), none of which is part of Definition 1. An embedded observer's thread selects a local chain, not a global foliation. Different observers or clocks can choose different linear extensions of the same spacelike region; these are not disagreements about causal dependence but different supplied presentations. Any global "simultaneity" claim is therefore supplied/external, not intrinsic.

**Example C2 (Diamond swap).** Let \(E=\{a,b,c\}\), with \(a\prec c\), \(b\prec c\), \(a\parallel b\), \(\#=\emptyset\), \(\lambda\) trivial. The only nontrivial automorphism swaps \(a\) and \(b\) and fixes \(c\). The full causal view at \(c\) is the three-element poset with two incomparable predecessors; it is invariant under the swap. No property of this view can single out \(a\) as earlier than \(b\). Any ordered readout apparatus at \(c\) must add an asymmetric internal event ordering; the resulting order is architecture-relative and not a fact of \(\mathcal F\).

### 5.4 Intrinsic but not recoverable

**Theorem 5.5 (Intrinsic does not imply recoverable).** Finiteness of a causal fabric is absolutely intrinsic (invariant under isomorphism), but there is no architecture \(\alpha\)—even with unbounded memory and full causal-past access at every boundary—that uniformly recovers it on the class
\[
\mathscr C_{\mathrm{fin/inf}}=\{(\{0,\ldots,n-1\},\le):n\ge 1\}\ \cup\ \{(\mathbb N,\le)\}
\]
(with trivial labels and no conflict). Here \((\mathbb N,\le)\) is the infinite chain \(0<1<2<\cdots\).

*Proof.* For every \(n\ge 1\), let \(b_n=n-1\) in the finite chain of length \(n\) and let \(b'_n=n-1\) in the infinite chain. Then \(\downarrow b_n\cong\downarrow b'_n\) is a finite chain of \(n\) events. Any record at a stage with boundary \(b_n\) or \(b'_n\) depends only on this common past and architecture, so it is identical in the two fabrics. Uniform recoverability would require the same output to be both "finite" and "infinite," a contradiction. \(\square\)

**Remarks.** (i) The only escape is to supply a terminal marker in \(\lambda\) or a top event known to be terminal, i.e. extra structure not intrinsic to the order; or to restrict the class by a known size bound (as in anonymous-network theory: with an upper bound on network size, views can be computed and sometimes topology recognized). (ii) This is a causal-poset analogue of anonymous-network impossibilities: a processor on a finite ring with consistent port labels has the same infinite view as one on the infinite line (see §6.4 and [YK96], [BV01]). (iii) The result is not about computational power: both fabrics can support computations; it says a **global existential property** of the fabric can fail to be establishable by any embedded observer stage, while remaining a perfectly good intrinsic property.

### 5.5 Taxonomy summary

| Notion | Definition | Examples |
|---|---|---|
| Absolutely intrinsic | Invariant under all label-preserving isomorphisms / automorphisms | "There exist incomparable events"; "this fabric is finite"; "there is no maximal event"; "fabric has two causal components" |
| \(\mathcal O\)-relative intrinsic | Invariant under automorphisms preserving observer \(O,B,\mathcal A,\alpha\) | "event \(x\) is in the past of my boundary \(b\)"; "my view contains a fork"; "my readout record is \(m\)" |
| Architecture-relative | Varies with \(\alpha\) (access/memory/clock/readout) | "parity of the two accessible inputs"; "the readout order is \(x\) then \(y\)"; "there are at most \(m\) distinguishable cases" |
| Supplied / external | Requires added labels, IDs, coordinates, metric, or foliation | "event number 17"; "the present slice \(t=3\)"; "absolute spatial coordinate"; "the unique leader is node 7" |
| Recoverable (uniform \(\alpha\)) | Value determined by \(\alpha\)-record for every embedded \(\alpha\)-stage on \(\mathscr C\) | "the root's past is a chain of length \(k\)" for a full-access architecture on a class where every fabric has a top boundary; "the accessed view is isomorphic to \(V\)" |

Recoverability is separated on both sides: it implies intrinsicality relative to the structure used by \(\alpha\) (Proposition 3.3), but intrinsicality does not imply recoverability (Theorem 5.5). Architecture-relative facts are often perfectly objective once the architecture is fixed, but they are not properties of the fabric alone.

## 6. How observer architecture changes what can be established

### 6.1 Memory and readout bounds

**Theorem 6.1 (Finite record capacity bound).** For a stage \(\mathcal O\) with boundary \(B\), if the set of possible record tuples has finite cardinality \(m\), then the record algebra \(\Sigma_{\alpha,\mathcal O}\) has at most \(m\) atoms; an observer can establish at most the distinctions among those \(m\) record classes. In particular, if a class of scenarios contains \(N\) cases that must receive different outputs, then \(m\ge N\) (or at least \(\lceil\log_2 N\rceil\) bits of record capacity, if records are binary strings of length at most \(k\)). No architecture with fixed finite \(m\) can uniformly distinguish an unbounded family of cases whose records must be pairwise distinct.

*Proof.* Immediate from Definition 6: a record map with \(m\) values induces at most \(m\) record classes and the measurable sets are unions of them. \(\square\)

This is a simple capacity theorem, but it separates an **architecture limitation** from a **causal limitation**: reducing accessible past (Theorem 4.1) or changing the readout map can lose information even when all events are in the causal past. A finite memory can still establish properties that are coarser functions of the accessible view (e.g., parity, "at least one event of type T occurred") without representing the whole view.

### 6.2 Finite interaction depth and views

**Theorem 6.2 (Finite-depth view bound; conditional on a computational realization).** Suppose the fabric carries a local interaction mechanism in which a record at boundary \(b\) after \(k\) interaction steps depends only on the depth-\(k\) causal/interaction view of \(b\) (the analogue of \(k\)-round message exchange). Then any observer terminating within \(k\) steps has a record determined by that depth-\(k\) view; two fabrics with isomorphic depth-\(k\) views at their boundaries are observationally equivalent for that observer, regardless of what lies beyond depth \(k\) or outside the causal past. For anonymous networks this is precisely the view theorem: a processor's state after \(k\) steps depends only on its truncated view of depth \(k\) ([BV01] §3.3; [YK96] Lemma 4 builds \(T^d(v)\) recursively and the introduction states that the view contains all information a distributed algorithm can use). With an upper bound \(n\) on the number of processors, full views are determined by depth \(n-1\) (Norris's lemma, quoted as Lemma 3 in [YK96]). The statement for causal fabrics requires an explicit local-interaction axiom; Definition 1 alone has no "rounds" or "propagation depth."

*Proof.* By induction on interaction depth: the depth-\(k\) view consists of the root's local type plus the depth-\((k-1)\) views received from immediate predecessors; a state computed after \(k\) steps is a function of exactly that data. The anonymous-network references establish the induction for their model; in a general causal fabric one must first specify what counts as a local interaction step. \(\square\)

This theorem is a concrete way architecture affects establishability: a protocol with bounded running time has a bounded causal horizon even when the fabric has unbounded depth. Extending the observer's lifetime or its permitted number of steps is an architectural change; it does not add an external clock.

### 6.3 Causal depth bounds sequential stages

**Theorem 6.3 (Depth bound on sequential stages).** Suppose every chain in \(\mathcal F\) has at most \(h\) events (the order height is at most \(h\)). Then every thread of readout events in any observer stage has length at most \(h\); hence any sequential observer protocol that requires one causally ordered readout event per step has at most \(h\) sequential steps. Internal computation at a single event is not bounded by height unless further local-state/resource bounds are assumed; e.g., one event could carry an arbitrarily large state set under an unrestricted architecture. To support unbounded sequential computation by an embedded observer with one readout per step, the fabric must contain arbitrarily long causal chains (unbounded height) or the architecture must store/process unbounded information at a bounded number of events.

*Proof.* A thread is a chain in \(\mathcal F\); its length is at most the height. If no chain is long enough, there are not enough causally ordered readout events to carry arbitrarily many sequential stages. The last sentence notes the alternative resource route. \(\square\)

This is a structural constraint on the fabric relevant to the central question: causal depth is a resource for sequential extended observers. It does not say that generative computation *requires* a single observer's sequential chain; distributed computation can proceed in parallel across incomparable events. But any claim of sequential observer computation across unboundedly many stages needs unbounded causal depth (or unbounded single-event state).

### 6.4 Incomparable architectures and symmetry-breaking

**Theorem 6.4 (Architectures can be incomparable).** There exist two architecture types \(\alpha_1,\alpha_2\) on the same class of local scenarios such that their record algebras are incomparable: some properties are establishable under \(\alpha_1\) but not \(\alpha_2\), and vice versa. Hence there is no architecture-independent answer to "what can be established" without specifying \(\alpha\); even properties of the same underlying fabric can be recoverable under one architecture and not another.

*Construction sketch.* Take a local scenario with two Boolean input events \(x_1,x_2\) and a boundary event \(b\). Let \(\alpha_1\) access both inputs but record only a single bit \(x_1\oplus x_2\); let \(\alpha_2\) access only \(x_1\) but record its exact value. Across a class of four input assignments, \(\alpha_1\) can establish the parity property but not the value of \(x_1\); \(\alpha_2\) can establish the value of \(x_1\) but not the parity. Neither record algebra contains the other. (Additional causal structure can realize the access sets by two distinct boundary events/substructures in the same fabric; the example is a local record-map illustration, not a claim that both observers must share a single boundary.) \(\square\)

**Proposition 6.5 (Symmetry-breaking is architecture/structure relative).** An architecture can break a symmetry and thereby enable selection of an otherwise indistinguishable alternative (e.g. a unique leader, a preferred direction, a local analog of "first"). But the symmetry-breaking feature is itself part of the observer body \(O\) or supplied externally; by Theorem 5.1 the resulting fact is at best \(\mathcal O\)-relative. Anonymous-network theory makes the same point operationally: adding network attribute information (size, upper bound, topology, identities, port labels) changes which tasks are solvable. In [YK96], under topology knowledge, leader election is solvable on a network iff its *symmetricity* \(\sigma(G)=1\) (Theorem 1); without sufficient attribute information even trees require care, and on symmetric networks (e.g. rings) deterministic leader election is impossible. [Angluin 1980] introduced the covering-map obstruction that underlies these results; [BV01] generalizes it to graph fibrations and gives a Lifting Lemma (Lemma 1) and a complete characterization of computable relations (Theorems 3 and 4).

### 6.5 What anonymous-network theory does and does not transfer

**Imported result [YK96] (view/symmetricity).** In the asynchronous anonymous-network model with unlimited local memory, identical deterministic algorithms, and port numbering, the **view** from a processor is the infinite rooted port-labeled tree of all walks from it (Definition 1, §3.1). Facts established there include: (a) each processor can compute its truncated view given an upper bound on network size; (b) labeling processors by their views is a similarity labeling—processors with equal views produce the same output under any timing; (c) the number of processors with a given view is view-independent (defining symmetricity); (d) views characterize equivalence classes tied to 1- and 2-factors; (e) views contain partial topology information. Lemma 3: with \(n\) processors, full view equality is equivalent to equality of depth-\((n-1)\) truncations (Norris). Definition 2: symmetricity \(\sigma(G)=\max_f s_f\). Theorem 1: \(G\) admits leader election under topology knowledge iff \(\sigma(G)=1\).

**Imported result [BV01] (fibrations).** Networks are strongly connected colored graphs; protocols are anonymous, same initial state, known bound on size. A graph fibration is a morphism with a unique lifting property for incoming arcs (Definition 1). **Lifting Lemma 1:** every synchronous computation on a base \(B\) lifts fibrewise to any \(G\) fibred over \(B\). **Theorem 1:** every graph has a unique fibration-prime minimum base \(\mathcal O_G\) whose nodes are the distinct views; processors have equal views iff they lie in the same fibre. **Theorem 3:** a relation \(R\) is (a)synchronously computable on a bounded-size class \(\mathcal C\) iff for all graphs \(B\) and inputs \(\sigma\) there is an output \(\omega\) such that for all \(G\in\mathcal C\) and all fibrations \(\phi:G\to B\), \(\sigma^\phi\in\mathrm{dom}(R_G)\) implies \(\sigma^\phi R_G \omega^\phi\). Theorem 4 gives the interleaved analogue with acyclic fibrations. The minimum base is thus an observer-quotient: what any anonymous protocol can compute is exactly what is invariant under fibration lifting from the base.

**Non-transfer caveat.** [YK96] and [BV01] assume finite strongly connected graphs, port/arc colors, synchronous or asynchronous global activation sequences, unbounded local memory, and a known size bound. Our causal fabric is an acyclic partial order with conflict and configurations; it has no global state vector or activation schedule, and no assumption that every pair of events has a common future. The "view theorem" is a strong precedent for the architecture-dependence of establishable facts, but a real transfer requires a **causal-fabric fibration/minimum-base theory**: a morphism of event structures/configurations with a lifting property that preserves local readout architecture. That is an open problem (§8), not a result of this report.

## 7. Consequences for the central question

G1's contribution is epistemic and structural; it does not assert that observers are necessary for computation, nor that the properties below are sufficient for generativity. With that caveat, the definitions and results yield the following constraints on any fabric that is to host **coherent, extended observers** (and therefore on any computation that relies on such observers):

1. **Causal integration (local, not global).** An integrated observer record that depends on events from more than one region requires a common-future event or a comparability-chain path inside the observer body (Theorem 4.4). A fabric whose events fall into causally disconnected components cannot support an observer that integrates across them (Theorem 4.2). Conditional common futures among interacting regions are a substantive structural resource; global directedness is not needed.
2. **Causal depth for sequential stages.** Multi-stage sequential observer computation requires sufficiently long causal chains (Theorem 6.3), unless unbounded information is compressed into a bounded number of events. A fabric with bounded height bounds sequential observer stages, though not parallel computation or single-event state capacity.
3. **Access/record capacity is not free.** Even when events lie in the causal past, the observer's access map and record function determine what is recoverable (Theorems 4.1, 4.6, 6.1). Record loss is not event destruction: the complete fabric retains distinctions that an observer's readout erases.
4. **Symmetry and asymmetry resources.** If an architecture-independent selection among symmetric alternatives (absolute location, absolute "first," unique leader, preferred orientation) is required, the fabric must supply an intrinsic symmetry-breaking structure; if that structure is added externally, the resulting fact is supplied/relative (Theorem 5.1, Proposition 6.5). Symmetric fabrics can still support internal, view-invariant computation.
5. **No global time, state, labels, coordinates, or foliation is required.** All definitions use only partial order, conflict, event types, and internal architecture (Definitions 1–3). All absolute intrinsic/temporal claims are either order-theoretic facts about comparable events or supplied linear extensions/foliations (Theorems 5.3–5.4). Local clocks are threads in the observer body, not a global clock.
6. **Existence versus observability.** Intrinsic properties can fail to be recoverable by any embedded observer (Theorem 5.5). Therefore the central question "what properties must a causal fabric possess?" cannot be answered solely by "what can any observer establish." One must keep separate: (i) what exists in the whole fabric; (ii) what is in an observer's causal past; (iii) what its architecture accesses and records; (iv) what is invariant under isomorphism. This separation is the main discipline this lane contributes to the program.

**What remains open regarding generativity.** Whether coherent extended computation—self-maintenance, repair, reproduction, accumulation—requires any of these observer conditions is not settled here. A generative process might be entirely distributed with no integrated observer; conversely, an observer might exist in a non-generative fabric (e.g. a static chain). The next step in this lane should connect observer architecture to the criteria for sustained/generative organization in lane I, not claim that observer theory alone characterizes generativity.

## 8. Open problems and limitations

1. **Causal-fabric fibration/minimum-base theory.** [BV01]'s exact characterization uses graph fibrations and global activation sequences. We need an event-structure/configuration analogue: which morphisms preserve configuration extension and local readout? Does a unique "minimum causal base" exist for finite causal fabrics? This would turn Theorem 5.5-type counterexamples into a full characterization of observer-invariant relations, not just examples.
2. **Admissible architecture axioms.** The abstract record maps \(r_b\) are deliberately permissive. To derive nontrivial lower bounds for computation, one needs explicit local-transition axioms: finite state, causal radius per event, resource-sharing, communication channels, reversibility or irreversibility conditions. Without them, an architecture can hide arbitrary computation in one event's state space; Theorem 6.3 makes this explicit.
3. **Partial vs global observation.** Definition 6's uniform recoverability is strong; weaker notions of "an observer somewhere can establish \(P\)" and "consensus among observers" need a careful treatment. In particular, whether a fact is "observer-invariant" when different observers in the same fabric have different records (and no common future) is unresolved; the record algebra is naturally local and index-dependent.
4. **Dynamical observers.** Real observers build sensors, communicate, repair, and reproduce. The observer history of Definition 3.1 is only a static family of stages; a theory of architecture growth, self-repair, and observer death is needed. This is where G1 meets the self-maintenance/reproduction work of the program.
5. **Geometry, frames, relative motion.** With no metric/dimension/space, only causal order and component structure are available. Operational clocks are threads; relative frames require a derived geometry and are not formalized here. Any identification of causal order changes with curvature or spatial geometry would require explicit additional axioms.
6. **Generativity.** Not addressed; see §7.
7. **Literature verification status.**
   - **Read from primary PDF in this pass:** [YK96] (first 12 pages extracted in full plus targeted full-text searches for definitions/theorems; enough to verify Definition 1, Definition 2, Lemma 3, Lemma 4, Theorem 1 and the introductory facts (a)–(e)); [BV01] (15-page PDF read; verified Definition 1, Lifting Lemma 1, Theorems 1–4 and §3.3 statement); [M09] (4-page PDF read in full; verified Definition on p. 54 and the theorem on p. 55).
   - **Partially verified / not re-read in full:** Winskel's *An Introduction to Event Structures* (PDF metadata and text extraction failed; only bibliographic metadata and search snippets were obtained; the prime-event-structure presentation used here is standard background, not a load-bearing quoted theorem); Lamport's *Time, Clocks, and the Ordering of Events in a Distributed System* (URL identified, PDF fetch failed; not used for any precise quoted claim); Fagin–Halpern–Moses–Vardi interpreted-systems comparison (not fetched in this pass; noted as a neighboring formalism only).
   - **Other literature noted by `DIRECTION.md`** (Knuth–Bahreyni observer chains, Wolfram Institute bounded observers, causal-set observer/horizon work) was not reviewed in this timeboxed pass and is a residual risk for novelty assessment. No claim is made that the present definitions or results are new; the closest precedents found are [YK96], [BV01], and [M09], plus the anonymous-network covering tradition ([Angluin 1980], cited through [BV01]).
8. **Formal verification and experiments.** None. All results are pen-and-paper; a Lean formalization of Definitions 1–6 and Theorems 4.1–4.3, 5.1–5.3, 5.5 is the natural next rigor step. The counterexamples are finite posets; no computational-generativity experiment was run in this lane.

## 9. References and source notes

1. **`DIRECTION.md`** (local repository file). Governing orientation; read in full at the start of this task. Relevant statements: no primitive global clock/foliation/spatial lattice/metric/dimension/topology; separate observable behavior/interventions, causal realization, representation; distinguish supplied, recoverable, intrinsic, necessary, emergent, representation-invariant structure; observer equivalence is central.
2. **`COMPUTATION_AS_SPACETIME_PROGRAM.md`** (local repository file). Read in full at the start. Program G ("Embedded observers"): observer as extended computational substructure of the same fabric; observational equivalence, inaccessible regions, internal memory, operational clocks, relative motion, intervention, reference frames, reconstruction; no implicit global state, external time, event labels, hidden coordinates, or preferred foliation; observer-invariant versus architecture-dependent properties.
3. **[YK96]** Masafumi Yamashita and Tsunehiko Kameda, *Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases*. IEEE Transactions on Parallel and Distributed Systems (to appear February 1996; 43-page PDF provided by the authors). URL: <https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf>. Primary source read in this pass. Cited: §2 network model (anonymous processors, deterministic same algorithm, port numbering, unlimited local memory, no local clocks); §3.1 Definition 1 (view as infinite rooted port-labeled walk tree); Lemma 3 (view equality iff depth-\((n-1)\) truncation equality, attributed to Norris); Lemma 4 (construction of \(T^d(v)\)); §3.1 Definition 2 (symmetricity \(\sigma(G)\)); §4.2/Theorem 1 (\(G\) leader-electable under topology iff \(\sigma(G)=1\)); introductory facts (a)–(e). Page references in this report are to the extracted PDF page numbers where the text was displayed; journal volume/page numbers were not present in the extracted text and are not invented here.
4. **[BV01]** Paolo Boldi and Sebastiano Vigna, *An Effective Characterization of Computability in Anonymous Networks*. URL: <https://vigna.di.unimi.it/ftp/papers/Effective.pdf>. Primary source read in this pass (15 pages). Cited: Definition 1 (graph fibration); Lemma 1 (Lifting Lemma [BV97a]); Theorem 1 (minimum base properties 1–4); Theorem 2 (finite view bound); Theorem 3 (synchronous/asynchronous relation computability iff fibration-lifting condition); Theorem 4 (interleaved/acyclic fibrations); §3.3 (the state after \(k\) steps depends only on the depth-\(k\) view). The paper states networks are strongly connected colored graphs and assumes anonymous protocols with same initial state and a bound on network size.
5. **[M09]** John Byron Manchak, *Can we know the global structure of spacetime?* Studies in History and Philosophy of Modern Physics 40 (2009) 53–56. DOI: 10.1016/j.shpsb.2008.07.004. URL used: <https://sites.socsci.uci.edu/~jmanchak/cwktsos.pdf>. Primary source read in full in this pass (4 pages). Cited: Definition of observational indistinguishability (p. 54; for every \(p\in M\) there is \(p'\in M'\) with \(I^-(p)\) and \(I^-(p')\) isometric; \(I^-(p)\) called observational past); Definition of causally bizarre (some \(p\) has \(I^-(p)=M\)); theorem (p. 55): for any non-causally-bizarre spacetime satisfying any set \(C\) of local conditions, there exists a non-isometric observationally indistinguishable spacetime satisfying \(C\). Malament's 1977 conjecture and the "clothesline construction" are discussed there; [M09] is a precedent for Theorem 4.3, not a special case.
6. **[Winskel]** Glynn Winskel, *An Introduction to Event Structures*, DAIMI PB-278 / CL research report. URL: <https://www.cl.cam.ac.uk/~gw104/An_Introduction_to_Event_Structures.pdf>. Bibliographic metadata obtained; full text extraction failed in this pass. The standard prime-event-structure definition (events, partial order, conflict, configurations as conflict-free downward-closed secured sets) is used as background; specific definitions/theorems are not quoted as verified here.
7. **[Lamport 1978]** Leslie Lamport, *Time, Clocks, and the Ordering of Events in a Distributed System*, Communications of the ACM 21(7) (1978) 558–565. URL: <https://lamport.org/pubs/time-clocks.pdf>. URL identified; fetch failed in this pass. Not used for any precise quoted claim; the partial order of causal precedence is treated directly from Definition 1.
8. **[Fagin et al. 1995]** Ronald Fagin, Joseph Y. Halpern, Yoram Moses, and Moshe Y. Vardi, *Reasoning about Knowledge*, MIT Press, 1995. Neighboring formalism (local-state indistinguishability in interpreted systems with runs/global states); not fetched in this pass. Not used for precise theorem claims; noted as a comparison target because its framework assumes a global run/time coordinate that Definition 1 avoids.

*End of report.*
