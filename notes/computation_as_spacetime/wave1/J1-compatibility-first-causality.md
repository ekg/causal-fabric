# Program J1 — Compatibility-First Causality

**Wave:** 1 (independent foundational lane)
**Scope:** Read `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` in full. Did not read prior internal dialectic/round notes or the wave orientation note.
**Question:** Can causal order itself be derived from more primitive compatibility constraints? Can one globally specified relational structure admit multiple causal interpretations? Does time/order emerge from compatibility, or must it be added?
**Evidence labels:** `[D]` derived/argued here; `[L]` checked against primary text fetched and read; `[L-2]` secondary report of a primary result; `[Lead]` search lead/abstract only, not relied on as established; `[O]` open.

*No novelty is claimed. All lemmas below are elementary; Theorem 3.3 and the reconstruction discussion overlap substantially with known event-structure/configuration-structure results (van Glabbeek–Plotkin 2009).*

---

## 0. Orientation record (per AGENTS.md)

1. **Conceptual question from `DIRECTION.md`:** What must a causal fabric possess for coherent, extended, generative computation to exist? J1 addresses the prior question of whether *causal order itself* is a primitive or a derived/compatibility-dependent structure, and whether a single global relational structure can support multiple causal readings. This bears on `DIRECTION.md`'s demand to separate observable behaviour, causal realization, and geometric representation, and on the charter's hypothesis "computation as a globally compatible arrangement of local constraints."
2. **Alternatives and assumptions:** (a) order primitive (causal sets, occurrence nets, the partial order assumed in process-matrix theory); (b) order derived from a family of jointly admissibile local event sets (configuration structures / event structures); (c) no global order at all, or only a compression/propensity object (causaloid, process matrices); (d) order inferred statistically from conditional independences, which is generally non-identifiable (Markov equivalence). Assumptions here: event tokens and a family of admissible configurations are supplied; no probability, metric, clock, dimension, topology, or dynamics is assumed; the meta-level is classical.
3. **What counts as advance / boundary / failure:** Advance = an explicit formalism in which compatibility is primitive and causal order is a derived object, with sharp criteria for when the derivation is canonical. Boundary = examples where order collapses, is over-generated, or is non-unique. Failure = the formalism yields only trivial/vacuous order, or arbitrary order. A useful result would be a theorem that the order is forced when all admissible histories are to remain past-closed, plus a clear list of what is not forced.
4. **Avoiding proxy metrics:** This note reports three small lemmas and five explicit examples. It does not use theorem counts, numerical probes, certificates, or auditor checklists as evidence of progress; the test is whether the central conceptual question ("does causal order emerge or must it be added?") is made sharper.
5. **Unresolved:** interventionist semantics of causation; generative/extendability definitions; probabilities and quantum indefinite causal order; local finiteness and resource bounds. These remain for later waves.

---

## 1. Compatibility-first: the primitive object

Start with what is *given*: a set of local event tokens and a specification of which finite collections can be jointly realized. Nothing about order, time, clock, space, dimension, graph topology, or dynamics is supplied. This is essentially the configuration-structure perspective of van Glabbeek and Plotkin [L], stripped of auxiliary structure, and it is the formal counterpart of "computation as a globally compatible arrangement of local constraints."

**Definition 2.1 (Precausal / compatibility structure).** A *precausal structure* (PCS) is a pair \((E,\mathcal{C})\) where \(E\) is a set of event tokens and \(\mathcal{C}\subseteq\mathcal{P}(E)\) is a nonempty family of *admissible configurations* that is hereditary:
\[
C\in\mathcal{C},\ D\subseteq C \implies D\in\mathcal{C}.
\]
We also assume \(\varnothing\in\mathcal{C}\) (*rooted*) unless stated otherwise. A configuration structure in the sense of van Glabbeek–Plotkin need not in general be hereditary; imposing heredity makes \((E,\mathcal{C})\) a simplicial complex (a "possibility complex"). The heredity assumption is itself a substantive closure condition, discussed below.

**Definition 2.2 (Derived notions).**
- *Occurring event:* \(e\in E\) occurs iff \(\{e\}\in\mathcal{C}\).
- *Compatibility:* \(e\sim f\) iff \(\{e,f\}\in\mathcal{C}\) (equivalently, some \(C\in\mathcal{C}\) contains both, by heredity).
- *Conflict:* \(e\# f\) iff no \(C\in\mathcal{C}\) contains both. (\(\#\) is irreflexive and symmetric.)
- *Global coherence:* \(\mathcal{C}\neq\varnothing\) and every finite locally compatible set extends to a global configuration. This is **not** automatic.

**Definition 2.3 (Forcing / direct causal precedence).**
\[
e\sqsubseteq f \iff \forall C\in\mathcal{C}\ (f\in C \implies e\in C).
\]
Read: "\(f\) cannot occur without \(e\)." This is a *necessitation* relation. It mirrors the direct causality relation of van Glabbeek–Plotkin §4.1, Definition 4.1 [L], where for a pure event structure \(d\prec e\) iff every enabling set for \(e\) contains \(d\), and the causality relation \(\le\) is the reflexive–transitive closure of \(\prec\). In the hereditary/pure setting the two definitions coincide: every configuration containing \(f\) corresponds to an enabling context \(C\setminus\{f\}\) for \(f\).
- *Strict forcing:* \(e\sqsubset f\) iff \(e\sqsubseteq f\) and not \(f\sqsubseteq e\).
- *Coincidence (mutual forcing):* \(e\equiv f\) iff \(e\sqsubseteq f\) and \(f\sqsubseteq e\).

**Definition 2.4 (Temporal reading; global time).** A *temporal reading* of \((E,\mathcal{C})\) is a partial order \(\le'\) on \(E\) such that:
- (T1) \(\sqsubseteq\ \subseteq\ \le'\);
- (T2) every admissible configuration \(C\in\mathcal{C}\) is a lower set of \(\le'\): \(f\in C,\ e\le' f \implies e\in C\).

A *global time* is a total order extending the derived partial order (a linear extension). A total order need not make all configurations lower sets when there are conflicts: a total order must order incompatible alternatives, which is convention rather than causal dependence.

**Definition 2.5 (Causal past).** For an occurring event \(e\), define
\[
p(e):=\bigcap\{C\in\mathcal{C}: e\in C\}.
\]
If \(\mathcal{C}\) is closed under nonempty intersections (\(\bigcap^\bullet\)-closed, in the terminology of van Glabbeek–Plotkin Definition 5.2), then \(p(e)\in\mathcal{C}\) is the unique least admissible configuration containing \(e\), i.e. its minimal causal past.

**Definition 2.6 (Candidate generativity predicates — preliminary, not claimed sufficient).**
- A configuration \(C\) is *extendable* if there is \(C'\in\mathcal{C}\) with \(C\subsetneq C'\).
- A PCS is *unboundedly extendable* if every finite \(C\in\mathcal{C}\) is extendable.
- It is *branching at \(C\)* if there exist \(e,f\) with \(C\cup\{e\}, C\cup\{f\}\in\mathcal{C}\) but \(e\#f\).
- *Causal depth* is the height of \((E/\!\equiv,\sqsubseteq)\); *concurrency* is measured by antichains of mutually compatible events. These are diagnostic predicates, not a single scalar; no claim is made that they capture sustained generativity.

**Definition 2.7 (Intervention structure — sketch).** A *PCS with interventions* is \((E,\mathcal{C},\mathcal{I})\) where \(\mathcal{I}\) is a family of admissible operations that remove/override some local constraints while leaving the rest fixed (a "clamping" family). A candidate interventionist causal dependence \(e\rightsquigarrow f\) holds if some intervention on \(e\) changes the set of admissible extensions of \(f\) while every admissible intervention on \(f\) leaves \(e\) invariant. This is only a sketch; its axioms and relation to \(\sqsubseteq\) are open.

---

## 2. What emerges from compatibility alone

### Lemma 3.1 (Forcing is a preorder; histories are lower sets; conflict heredity) `[D]`
Let \((E,\mathcal{C})\) be a PCS.
1. \(\sqsubseteq\) is reflexive and transitive. Hence \(\equiv\) is an equivalence relation and \(\sqsubseteq\) induces a partial order \(\le\) on the quotient \(E/\!\equiv\).
2. Every \(C\in\mathcal{C}\) is a lower set for \(\sqsubseteq\): if \(f\in C\) and \(e\sqsubseteq f\), then \(e\in C\).
3. *Conflict heredity:* if \(e\# f\) and \(e\sqsubseteq e'\), then \(e'\# f\).
4. On occurring events, \(e\sqsubseteq f \iff e\in p(f)\), and \(p(f)\) is a lower set. If \(\mathcal{C}\) is \(\bigcap^\bullet\)-closed, then \(p(f)\in\mathcal{C}\) is the least admissible configuration containing \(f\).

**Proof.** (1) Reflexivity is immediate. If \(e\sqsubseteq f\) and \(f\sqsubseteq g\), any \(C\ni g\) contains \(f\) and hence \(e\); so \(e\sqsubseteq g\). Mutual forcing is clearly an equivalence relation compatible with the preorder. (2) is the definition. (3) Suppose \(C\ni e'\) and \(C\ni f\). By \(e\sqsubseteq e'\), \(e\in C\); then \(C\ni e,f\), contradicting \(e\#f\). (4) \(e\sqsubseteq f\) says every \(C\ni f\) contains \(e\), i.e. \(e\in\bigcap_{C\ni f}C=p(f)\). If \(C\ni f\) and \(e\sqsubseteq f\), then \(e\in C\), so \(p(f)\) is a lower set. Closure under intersections puts \(p(f)\) back in \(\mathcal{C}\). \(\square\)

**Consequence 3.1a (Reconstruction under closure).** If \(\mathcal{C}\) is rooted and closed under bounded unions and under nonempty intersections, van Glabbeek–Plotkin Theorem 5 and Corollaries 14–17 [L] give a pure event structure whose left-closed configuration family is exactly \(\mathcal{C}\); the event structure's causality is the closure of the derived direct causality. Thus, under explicit closure axioms, compatibility does determine a causal event structure and all its histories. Without those axioms it need not (Proposition 3.5 below).

### Lemma 3.2 (Order on the quotient; coincidences) `[D]`
Let \(\equiv\) be mutual forcing. In \(E/\!\equiv\), every admissible configuration is a union of \(\equiv\)-classes, and configuration membership is well-defined on classes. The induced relation \(\le\) is a partial order. If the PCS is *coincidence-free* in the sense that no two distinct occurring events satisfy \(e\equiv f\), then \(\sqsubseteq\) itself is a partial order on occurring events.
The notion of coincidence-free is exactly van Glabbeek–Plotkin Definition 5.4 [L]; Proposition 5.3 there shows that for singular, conjunctive, irredundant event structures, cycle-freeness is equivalent to coincidence-freeness of the left-closed configuration family.

**Proof.** If \(e\equiv f\) and \(C\ni e\), then \(e\sqsubseteq f\) gives \(f\in C\), and symmetrically \(e\in C'\) iff \(f\in C'\) for every \(C'\); so every \(C\) is saturated. Antisymmetry on classes follows from the definition of \(\equiv\). \(\square\)

### Theorem 3.3 (Uniqueness of history-closed temporal readings) `[D]`
Let \((E,\mathcal{C})\) be a PCS and let \(\le'\) be a partial order on the occurring events of the quotient \(E/\!\equiv\) satisfying (T1) and (T2) of Definition 2.4. Then \(\le'\ =\ \sqsubseteq\) on \(E/\!\equiv\). Equivalently: **there is at most one causal partial order whose admissible configurations are all past-closed, and it is the forcing order derived from compatibility.**

**Proof.** (T1) gives \(\sqsubseteq\ \subseteq\ \le'\). For the converse, suppose \([e]\le'[f]\). Since \(f\) occurs, pick \(C\in\mathcal{C}\) containing \(f\). By (T2), \(C\) is a \(\le'\)-lower set, so \(e\in C\). Since \(C\) was arbitrary among configurations containing \(f\), \(e\sqsubseteq f\). Antisymmetry on classes then gives equality. \(\square\)

**Interpretation.** A causal *partial order* does emerge from compatibility alone—canonically, whenever admissible histories are required to be past-closed. No orientation can be added between events separable by some admissible configuration without violating the admissibility of that configuration. The order is, however, a *necessitation/necessity order*, not automatically a causal-production order: a global precondition present in every configuration is \(\sqsubseteq\)-below every other event, and represents a presupposition rather than an influence. Example: \(E=\{p,a,b\}\), \(\mathcal{C}=\{\{p\},\{p,a\},\{p,b\},\{p,a,b\}\}\); then \(p\sqsubset a\), \(p\sqsubset b\), \(a,b\) incomparable. This is the sense in which the derived order conflates causation with background conditions.

### Theorem 3.4 (Global time is not unique) `[D]`, with `[L]` Lamport
Even when the causal partial order is canonical, a total time is not. If \((E/\!\equiv,\sqsubseteq)\) is a finite partial order and has two incomparable occurring events, every linear extension gives a distinct total ordering extending \(\sqsubseteq\); there are at least two. If the order is total, the linear extension is unique. This is the order-theoretic content of Lamport's "happened-before": the happened-before relation is an irreflexive partial order generated by process order and message send→receive, and "it is only the partial ordering which is uniquely determined by the system of events"; total orderings are arbitrary completions depending on the chosen logical clock [L, pp. 559–561].
**Caveat:** when the PCS has conflicts, a total extension of \(\sqsubseteq\) orders alternatives that never co-occur. Such ordering is bookkeeping convention, not a causal claim, and need not make all configurations lower sets.

**Consequence 3.4a.** "Time" splits into: (i) the *causal partial order* (\(\sqsubseteq\) on \(E/\!\equiv\)) — derived, canonical, acyclic; (ii) *global time* (a linear extension) — added, non-unique; (iii) *direction among symmetric dependencies* — not determined at all (next section).

---

## 3. What does not emerge: boundaries and counterexamples

### Proposition 3.5 (Boundary 1: pairwise compatibility over-generates; higher-order constraints are needed) `[D]`
Let \(E=\{a,b,c\}\) and let
\[
\mathcal{C}=\mathcal{P}(E)\setminus\{E\}=\{\varnothing,\{a\},\{b\},\{c\},\{a,b\},\{a,c\},\{b,c\}\}.
\]
This is a hereditary, rooted PCS. All events occur; there are no conflicts (\(\#=\varnothing\)); and forcing is trivial: for any distinct \(e,f\), \(\{f\}\in\mathcal{C}\) lacks \(e\), so \(e\not\sqsubseteq f\). Hence \((E/\!\equiv,\sqsubseteq)\) is the discrete three-element order and the only conflict-free left-closed family compatible with the derived order and conflict is all of \(\mathcal{P}(E)\), which **strictly contains** \(\mathcal{C}\): the triple \(\{a,b,c\}\) is pairwise compatible but not jointly admissible. Thus no pair (forcing partial order, binary conflict) derived from \(\mathcal{C}\) recovers \(\mathcal{C}\).

**Proof.** Immediate from the definitions. \(\square\)

**Why it matters.** This is a minimal "higher-order compatibility" obstruction: the 2-skeleton is a triangle boundary (\(H_1\neq 0\)), and the missing 3-cell is invisible to pairwise data. It corresponds to binary-conflict/\(\bigcup_2\)-closure failures in van Glabbeek–Plotkin: their Example 19 (due to Arend Rensink) is a closely related non-realizable configuration structure, and their Corollary 16 characterizes event-structure configuration families by closure under \(\bigcup_2\) (and \(\bigcap^\bullet\) for stable structures) [L]. It also mirrors sheaf-theoretic contextuality: pairwise/context-local compatibility need not glue into a global section (Abramsky–Brandenburger [Lead], not read in full here). *A compatibility-first fabric must therefore carry higher-order (not merely pairwise) compatibility constraints, or satisfy explicit gluing/closure axioms.*

### Proposition 3.6 (Boundary 2: coincidence destroys event-level causal order) `[D]`
Let \(E=\{a,b,c\}\), \(\mathcal{C}=\{\varnothing,\{a,b\},\{a,b,c\}\}\). This is hereditary and rooted. Every configuration containing \(a\) contains \(b\) and vice versa, so \(a\equiv b\), while \(a\not\equiv c\). The quotient identifies \(a,b\); no temporal reading on the original event tokens can be a partial order extending \(\sqsubseteq\) (antisymmetry is violated), and the original distinction between \(a\) and \(b\) is invisible to compatibility. Event tokens that are always co-present must be supplied with extra structure (labels, occurrence identity, or an external refinement) if they are to be distinguished.

### Proposition 3.7 (Boundary 3: symmetric correlation admits multiple causal readings) `[D]`, with `[L]` for the statistical analogue
Let \(E=\{a,\bar a,b,\bar b\}\) and \(\mathcal{C}_{par}\subset\mathcal{P}(E)\) be generated by the two maximal configurations \(\{a,b\}\) and \(\{\bar a,\bar b\}\) (perfect parity correlation: \(x=y\) where \(a\): "\(x=1\)", \(b\): "\(y=1\)"). Then:
- forcing is trivial on occurring events: no distinct events are comparable (for any \(e\neq f\), a singleton configuration \(\{f\}\) omits \(e\));
- the only conflicts are between opposite-value events (\(a\#\bar a\), \(b\#\bar b\), \(a\#\bar b\), \(\bar a\# b\));
- the two causal orientations "\(x\) before \(y\)" and "\(y\) before \(x\)" (and a common-cause reading with a latent variable) all reproduce exactly the same compatibility family.

The same non-identifiability is a theorem in the statistical setting. Hauser–Bühlmann [L] Definition 2 defines Markov equivalence by equality of the sets \(\mathcal{M}(D)\) of positive densities obeying a DAG \(D\), and their Theorem 3 (Verma and Pearl 1990) states: two DAGs are Markov-equivalent iff they have the same skeleton and the same v-structures. For three variables, \(A\to C\to B\), \(A\leftarrow C\to B\), \(A\leftarrow C\leftarrow B\) all support the same distributions, characterized by \(A\perp\!\!\!\perp B\mid C\) (Wood–Spekkens [L] Fig. 3). Observational data alone therefore cannot orient these dependencies; interventions refine the equivalence (Hauser–Bühlmann Definition 9 and Theorem 10: interventional Markov equivalence is finer and characterized by equality of skeletons of intervened graphs). *Orientation is additional information, not a consequence of compatibility.*

**Consequence 3.7a (Interventions needed).** In a purely symmetric compatibility structure, causal direction is not identifiable. An intervention structure (Definition 2.7), or an explicitly assumed asymmetry (e.g. irreversible production, free choice, an arrow of time), must be added. This is the formal core of "order must be added."

### Proposition 3.8 (Boundary 4: CI-compatibility is too coarse to capture causal explainability) `[L]` Wood–Spekkens
Wood and Spekkens [L] show that causal-discovery algorithms based only on conditional independences give the same conclusions for EPR and CHSH correlations (same generating CI set \(S\perp\!\!\!\perp T\), \(A\perp\!\!\!\perp T\mid S\), \(B\perp\!\!\!\perp S\mid T\)), even though CHSH violates Bell inequalities and cannot be explained by a locally causal model without fine-tuning. Their "faithfulness/no fine-tuning" assumption is exactly a demand that the observed compatibility relations be explained by causal structure rather than parameter coincidences. This is a sharp limit on any compatibility-first inference: different relational structures with identical observable compatibility (CI) data can require different causal explanations, and some require fine-tuning or no classical causal reading at all.

### Proposition 3.9 (Boundary 5: in quantum theory a globally specified object may admit several orders or none) `[L]` Oreshkov–Costa–Brukner
OCB [L] drop a fixed global causal structure while retaining local quantum mechanics. A bipartite *process matrix* \(W_{A_1A_2B_1B_2}\) satisfies \(W\ge 0\) and normalization over all local CPTP maps (eqs. (4)–(5), p. 4). They define *causally separable* processes by \(W=qW^{B\preceq A}+(1-q)W^{A\preceq B}\) (eq. (6), p. 4), noting the decomposition need not be unique because non-signalling processes can be included in either order. They exhibit a causally nonseparable process violating a causal inequality (eqs. (7)–(8), p. 5), and prove that all classical (pointer-diagonal) processes are causally separable (Appendix F). Their Appendix A defines a causal structure as a partial order on event locations (reflexive, transitive, antisymmetric — antisymmetry rules out causal loops).
**Reading for J1:** the same global object (a non-signalling process matrix) is compatible with both causal orders, and a causally nonseparable process is compatible with no definite total/partial order; yet in the classical limit a causal order always exists. This is a theorem-level demonstration that a globally specified relational object can have multiple causal interpretations, and that the existence of a causal reading is a nontrivial classical-limit property rather than a consequence of local compatibility.

### Proposition 3.10 (Trace square: same trace, two temporal readings) `[L-2]` Mazurkiewicz / Lamport
In Mazurkiewicz trace theory, fix a symmetric irreflexive independence relation \(I\); a trace is an equivalence class of words under adjacent swaps \(ab\leftrightarrow ba\) for \((a,b)\in I\). The dependence graph of a word has occurrences as vertices, with an order edge between occurrences of dependent actions; its linearizations are exactly the words in the trace. For independent \(a,b\), the trace of \(ab\) has dependence graph with \(a\parallel b\), and both \(ab\) and \(ba\) are linearizations. The partial order (causal dependence) is fixed; the temporal word is not. (Checked against a Mazurkiewicz lecture deck defining dependence/independence and the trace congruence; the original 1977 report / *Book of Traces* chapter was not directly read—see limitations.)

---

## 4. Answer to the central question of J1

### 4.1 What emerges
From compatibility alone (a hereditary family \(\mathcal{C}\) of admissible event sets) one obtains, without adding time, clock, metric, dimension, topology, or dynamics:
1. **A forcing preorder** \(e\sqsubseteq f\) ("every admissible history containing \(f\) contains \(e\)"), hence a canonical **partial order** on the quotient by coincidence (Lemma 3.1, Lemma 3.2).
2. **Causal pasts** \(p(e)=\bigcap\{C:e\in C\}\), which are minimal admissible histories under intersection closure; and \(e\sqsubseteq f\iff e\in p(f)\) (Lemma 3.1(4)).
3. **Conflict heredity** and the fact that admissible histories are lower sets (Lemma 3.1).
4. **A canonical history-closed causal partial order**: any partial order that extends forcing and for which all admissible configurations are past-closed equals the forcing order (Theorem 3.3). In this precise sense, *the causal partial order emerges and is unique*.
5. **Acyclicity is free**: strict forcing is automatically acyclic, because a forcing cycle collapses into a coincidence class. No separate "no closed timelike curves" axiom is needed at the level of the derived order on the quotient; it is automatic. (Loops may still appear only if one adds orientations/interventions or retains non-quotiented tokens.)

### 4.2 What must be added
1. **Event-token identity / refinement**, to break coincidences (Prop. 3.6) and to represent repeated occurrences. Compatibility alone cannot distinguish events that always co-occur. In particular, a finite event-token set can support only finite configurations; unbounded computation requires infinitely many occurrence tokens, or a typing/occurrence structure that compatibility alone does not supply.
2. **Higher-order compatibility or gluing axioms.** Pairwise compatibility plus derived conflict can strictly over-generate admissible histories (Prop. 3.5). One needs k-ary compatibility constraints, or closure conditions (e.g. \(\bigcap^\bullet\), \(\bigcup_2\), coherence) that guarantee local-to-global gluing (vGP Cor. 14–17, Thm. 8 [L]). Without them, "globally compatible" is not determined by local/pairwise data.
3. **Asymmetry/interventions, to obtain causal direction.** Compatibility is symmetric. For symmetric correlations and reversible dependencies, forcing collapses to coincidences; \(A\to B\), \(B\to A\), and common-cause readings are indistinguishable (Prop. 3.7; Markov equivalence). Direction requires an intervention structure, free choice, irreversibility, or an assumed arrow of time (Definition 2.7; Hauser–Bühlmann Thm. 10; Wood–Spekkens).
4. **A linear extension for global time.** Even given a complete causal partial order, a total order is an added, non-unique choice (Theorem 3.4; Lamport). Different linear extensions are different "temporal readings" of the same causal order; with conflicts, a total order also orders alternatives that never co-occur.
5. **Causal explanation beyond CI:** identical conditional-independence data can correspond to causal structures with very different explanatory status (EPR vs CHSH; Prop. 3.8). A fabric adequate for causal inference needs more than which events are compatible; it needs information about mechanisms, interventions, or an explicit causal model.
6. **Quantum caveat:** in the process-matrix framework the primitive is a multilinear functional, not a family of subsets of a fixed event set; a single globally specified process may be decomposable in multiple causal orders, or in none (Prop. 3.9). A compatibility-first formalism that wants to include such structures must generalize from possibility families to operator/process objects and replace "does a causal reading exist?" by "is the process causally separable?".

### 4.3 What a fabric needs for coherent, extended, generative computation (candidate list) `[D]/[O]`
Qualitative necessary conditions suggested by the above (to be tested, not assumed sufficient):
- **Global coherence + extension:** \(\mathcal{C}\neq\varnothing\), and for unbounded histories, every finite admissible configuration is extendable (Def. 2.6). Local consistency does not imply global consistency (Prop. 3.5; sheaf contextuality lead); gluing must be guaranteed by higher-order structure or closure.
- **Non-trivial causal asymmetry:** a strict forcing chain or an intervention structure, so that the fabric has an arrow (a "tick" can be modeled by the minimal non-trivial PCS \(\varnothing,\{a\},\{a,b\}\): \(a\sqsubset b\)). Without this, the causal order is trivial or merely symmetric.
- **Conflict and branching:** incompatible alternatives \(e\#f\) with both compatible with a common past, to allow distinct possible continuations (generativity of alternatives, not merely continuation of one branch).
- **Unbounded occurrence structure:** enough event tokens/occurrences and unbounded depth/width, since a finite \(E\) has finitely many configurations. Distinguish event *types* from occurrence *tokens*; time/order on types is not a history order on occurrences.
- **Higher-order gluing:** configurations must be closed under appropriate bounded unions/intersections (or carry explicit k-ary constraints) to avoid pairwise-compatible-but-globally-impossible triples.
- **Intervention/mechanism structure:** to distinguish causation from correlation and to support compositional reasoning about which changes affect which extensions.

None of these has been proved sufficient for universal or generative computation; they are a sharpened hypothesis list, not a result.

---

## 5. Examples of one relational structure with different causal readings (consolidated)

| # | Structure held fixed | Different causal readings | Source / status |
|---|----------------------|---------------------------|-----------------|
| 1 | Parity possibility set: maximal configs \(\{a,b\},\{\bar a,\bar b\}\) | \(x\) before \(y\), \(y\) before \(x\), common cause (with latent); forcing order trivial | `[D]` Prop. 3.7; Markov-equivalence analogue `[L]` |
| 2 | 3-variable observational distributions with \(A\perp B\mid C\) | \(A\to C\to B\), \(A\leftarrow C\to B\), \(A\leftarrow C\leftarrow B\) | `[L]` Hauser–Bühlmann Def. 2 & Thm. 3 (Verma–Pearl 1990); Wood–Spekkens Fig. 3 |
| 3 | CI generating set of EPR and CHSH | same CI-compatible readings; one locally causal, one requires fine-tuning | `[L]` Wood–Spekkens |
| 4 | Trace of two independent events \(a,b\) | linearizations \(ab\) and \(ba\); dependence poset \(a\parallel b\) fixed | `[L-2]` Mazurkiewicz / Lamport; `[L]` Lamport for partial-vs-total order |
| 5 | Non-signalling bipartite process matrix \(W\) | any mixture of \(A\preceq B\) and \(B\preceq A\) (decomposition non-unique) | `[L]` OCB eq. (6), p. 4 |
| 6 | Causally nonseparable process matrix (eq. (7)) | no definite causal order; classical limit always separable | `[L]` OCB eqs. (7)–(8), p. 5; Appendix F |
| 7 | PCS \(\mathcal{C}=\mathcal{P}(\{a,b,c\})\setminus\{\{a,b,c\}\}\) | pairwise reading would infer no order/conflict and admit the triple; no event-structure reading with binary conflict | `[D]` Prop. 3.5; compare vGP Example 19 & Cor. 16 `[L]` |
| 8 | PCS \(\mathcal{C}=\{\varnothing,\{a,b\},\{a,b,c\}\}\) | any reading must identify \(a,b\) (coincidence) | `[D]` Prop. 3.6; vGP Def. 5.4 / Prop. 5.3 `[L]` |
| 9 | Global precondition \(p\) in all configs | forcing places \(p\) before all events; this is presupposition, not influence | `[D]` §2 |

---

## 6. Relation to primary literature (exact sources and use)

**Verified against fetched primary text (`[L]`):**

1. **R. J. van Glabbeek and G. D. Plotkin, "Configuration structures, event structures and Petri nets," Theoretical Computer Science 410(41):4111–4159, 2009; arXiv:0912.4023; DOI 10.1016/j.tcs.2009.06.014.**
   - Configuration structures, configurations, step transition (Definition 2.1).
   - Definition 4.1: direct causality \(d\prec e\iff\forall X\,(X\vdash\{e\}\Rightarrow d\in X)\); causality \(\le\) = reflexive–transitive closure of \(\prec\). This is the direct ancestor of my \(\sqsubseteq\).
   - Definition 4.2: singularity, conjunctivity, local conjunctivity (stability), S/L-irredundancy, cycle-freeness, finite/binary conflict.
   - Definition 5.1: consistency \(\mathrm{Cn}(X)\iff\exists z\in\mathcal{C}:X\subseteq z\); Definition 5.2: closure properties (\(\bigcup\), \(\bigcap^\bullet\), \(\bigcup_2\), \(\bigcup_f\), etc.); Definition 5.4: coincidence-free; Proposition 5.3: cycle-free iff coincidence-free.
   - Theorem 5: packages of properties correspond to pure event structures with same left-closed configurations (construction \(X\vdash Y\iff X\cap Y=\varnothing,\ X\cup Y\in\mathcal{C}\)).
   - Theorem 8: properties of secured configuration structures.
   - Corollaries 14–17: characterizations of event structures of Winskel [34,35], stable variants, prime event structures by rootedness, finiteness, coincidence-freeness, (finite-completeness/coherence), irredundancy, closure under \(\bigcap^\bullet\), \(\bigcup_2\).
   - Example 19 (credit Arend Rensink): configuration structure \(\{\varnothing,\{a\},\{b\},\{a,b\},\{a,c\},\{b,c\}\}\) satisfies rootedness, finiteness, coincidence-freeness, \(\bigcap^\bullet\)-closure and coherence but fails \(\bigcup_2\); hence not an event-structure configuration family [35].
   - Corollary 19–21: finitary and finite-reachable characterizations.
   - Pages cited from arXiv:0912.4023v1: Definition 4.1 and 4.2 occur in §4.1 (p. 19); Definition 5.2/5.4 and Theorem 5/Prop. 5.3 in §5.1–5.3; Theorem 8 and Cor. 14–17 in §5.3; Cor. 19–21 in §5.4.

2. **L. Hardy, "Towards quantum gravity: a framework for probabilistic theories with non-fixed causal structure," J. Phys. A 40:3081, 2007; arXiv:gr-qc/0608043; DOI 10.1088/1751-8113/40/12/S12.**
   - Physical compression as the "mathematical signature of causal structure"; causal adjacency defined by second-level physical compression (p. 5–6).
   - Causaloid product eq. (27), p. 14, unifying tensor product (spacelike), direct product (sequential), and question-mark product.
   - Causaloid \(\Lambda=(\text{subset of }\Lambda\text{s}\mid\text{RULES})\), eq. (31), p. 15: "contains information about the propensities for different causal structures"; no fixed causal structure assumed.
   - Use: the closest "compression-first" precedent; but it produces a propensity object, not a derived causal partial order.

3. **O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," Nature Communications 3:1092, 2012; arXiv:1105.4464; DOI 10.1038/ncomms2076.**
   - Process matrix Definition eqs. (4)–(5), p. 4; causally separable eq. (6), p. 4 and non-uniqueness of decomposition; causally nonseparable process eqs. (7)–(8), p. 5; classical processes always causally separable (p. 5 and Appendix F); Appendix A defines causal structure as a partial order (reflexive, transitive, antisymmetric, no causal loops); Appendix B derives process-matrix conditions; Appendix E violates causal inequality.
   - Use: quantum multi-reading/non-reading; classical limit theorem.

4. **A. Hauser and P. Bühlmann, "Characterization and greedy learning of interventional Markov equivalence classes of directed acyclic graphs," JMLR 13:2409–2464, 2012; arXiv:1104.2808.**
   - Definition 2 (Markov equivalence: \(\mathcal{M}(D_1)=\mathcal{M}(D_2)\)); Theorem 3 (Verma and Pearl 1990): same skeleton and same v-structures; Definition 4 (causal model); Definition 7/9 (interventional Markov equivalence); Theorem 10 (graph-theoretic criterion; finer partition); p. 3–5.
   - Use: statistical analogue of non-identifiability and the role of interventions.

5. **L. Lamport, "Time, clocks, and the ordering of events in a distributed system," Communications of the ACM 21(7):558–565, 1978; DOI 10.1145/359545.359563.**
   - Definition of happened-before \(\to\) as smallest relation satisfying (1) process order, (2) message send→receive, (3) transitivity; irreflexive partial order (p. 559).
   - "It is only the partial ordering which is uniquely determined by the system of events" (p. 561); total order depends on chosen clocks and is not unique.
   - Use: derived partial order vs added total time.

6. **L. Bombelli, J. Lee, D. Meyer, R. D. Sorkin, "Space-time as a causal set," Physical Review Letters 59(5):521–524, 1987.**
   - Causal structure \(P\) as primitive relation; from \(P\) one recovers topology, differentiable structure, and conformal metric; "A causal set is then by definition a locally finite, partially ordered set" (p. 522); antisymmetry excludes closed timelike curves.
   - Use: contrast case where order is primitive rather than derived.

7. **C. J. Wood and R. W. Spekkens, "The lesson of causal discovery algorithms for quantum correlations: causal explanations of Bell-inequality violations require fine-tuning," New J. Phys. 17:033002, 2015; arXiv:1208.4119; DOI 10.1088/1367-2630/17/3/033002.**
   - Causal Markov condition (Theorem 1); Fig. 3: three DAGs with same CI \(A\perp B\mid C\); faithfulness/no-fine-tuning; EPR and CHSH same CI generating set; CHSH cannot be explained by locally causal model without fine-tuning; p. 6–19 of arXiv version.
   - Use: CI compatibility is insufficient for causal explanation; multi-readability of identical CI data.

**Secondary / lead only (`[L-2]`, `[Lead]`):**
- **A. Mazurkiewicz**, "Concurrent program schemes and their interpretations," Report DAIMI PB-78, Aarhus University, 1977; and **V. Diekert, G. Rozenberg (eds.), The Book of Traces, World Scientific, 1995**, ch. 1 by Mazurkiewicz. Definition of independence/dependence and trace congruence checked via a 22-page Mazurkiewicz lecture slide deck (https://www.mimuw.edu.pl/~ph209519/zajecia/WSPOLBIEGI2018/Mazurkiewicz.pdf; fetched local copy `/tmp/pi-web-pdf/mazurkiewicz.md`). The original book chapter/1977 report was not directly read (timebox; concurrent file collision). The standard definition is: \(I\) symmetric irreflexive independence; trace = equivalence class of words under \(ab\leftrightarrow ba\) for \((a,b)\in I\); dependence graph poset; linearizations = words in trace.
- **S. Abramsky and A. Brandenburger**, "The sheaf-theoretic structure of non-locality and contextuality," New J. Phys. 13:113036, 2011; arXiv:1102.0264. Only the search-result summary was available (local context: local sections, compatibility on overlaps, global section, contextuality as obstruction to gluing); full text not read. Used only as an analogy for higher-order gluing obstructions.
- **J. Verma and J. Pearl**, "Equivalence and synthesis of causal models," UAI 1990, pp. 255–270. Original PDF fetch failed (empty extraction); theorem statement taken from Hauser–Bühlmann Theorem 3.
- **M. Nielsen, G. Plotkin, G. Winskel**, "Petri nets, event structures and domains, Part I," Theoretical Computer Science 13(1):85–108, 1981; **G. Winskel**, "Event structures," in Petri Nets: Applications and Relationships to Other Models of Concurrency, LNCS 255, Springer, 1987, pp. 325–392. Cited via van Glabbeek–Plotkin [L]; original texts not fetched.

**Search trail (tool response IDs, for audit):** initial searches `mydimgymsrjokh` (configuration structures), `mydimevg3s2bk1` (causaloid), `mydimfkwgjfp1v` (OCB), `mydimeh86k0sz8` (Markov equivalence); second batch `mydjt82pvmrdz8` (Verma–Pearl), `mydjtbhwiikhml` (trace theory), `mydjtacfcwr8p8` (sheaf), `mydjtaem1f0abe` (Wood–Spekkens); PDF fetches `mydj0iy7q39jbm` (first set) and `mydjubckukk49m` (second set). Local extracted texts under `/tmp/pi-web-pdf/arxiv-09124023.md`, `arxivgr-qc0608043v1-9-aug-2006.md`, `arxiv-11054464.md`, `arxiv-11042808.md`, `time-clocks-and-the-ordering-of-events-in-a-distributed-system.md`, `space-time-as-a-causal-set.md`, `mazurkiewicz.md` (note: some shared `/tmp` filenames were overwritten by concurrent workers; see limitations).

---

## 7. Limitations, caveats, and next steps

1. **No novelty claim.** The forcing-order/configuration-structure correspondence is, in substance, the event-structure theory of van Glabbeek–Plotkin and Winskel (Definition 4.1, Theorem 5, Corollaries 14–17). Whether Theorem 3.3 as stated appears verbatim elsewhere was not exhaustively checked; it is an immediate consequence of their framework and should be cited as such.
2. **Classicality.** The formalism is a family of subsets (possibility structure). It does not represent probabilities, amplitudes, or process matrices; OCB process matrices are not joint distributions over a fixed event set. Extending compatibility-first causality to quantum/indefinite causal order requires replacing \(\mathcal{C}\) by a process/operator object and studying causal separability (Prop. 3.9).
3. **Interventions only sketched.** Definition 2.7 is not axiomatized; no theorem connects it to \(\sqsubseteq\). The distinction between necessitation and causation is argued conceptually (global precondition example), not settled formally.
4. **Generativity is only a predicate list.** Definitions 2.6 are candidates; no sufficient condition for sustained/generative computation, no resource bounds, no local finiteness or bounded-degree assumptions. Finite \(E\) cannot support unbounded configurations; occurrence tokens vs event types must be separated.
5. **Event identity is assumed primitive.** Compatibility alone cannot identify coincident events (Prop. 3.6). The program asks for objects as coherent substructures; here event tokens are still supplied. Deriving events/occurrences from a more primitive structure is open.
6. **Local-to-global.** For infinite \(E\), finite configurations need not determine the family; compactness, finite causes, and closure of directed unions matter (vGP §4–5 [L]). This note uses finite examples; infinite extension is open.
7. **Source-access limitations.** Timeboxed; some primary sources (Mazurkiewicz original, Abramsky–Brandenburger, Verma–Pearl original, Winskel/Nielsen–Plotkin–Winskel originals) were only available via secondary reports/snippets or were not read in full. The local extracted-text cache was concurrently modified by other workers, so some fetched files may not correspond to the original URL; the citations above distinguish verified-read from secondary/lead.
8. **Next steps (for subsequent waves):**
   - Prove or refute Theorem 3.3 in the weakest natural notion of "causal interpretation" (e.g. allow partial histories, local readings, or acyclic orientations that need not make all configurations lower sets).
   - Axiomatize interventions and compare with \(d\)-separation / causal abstraction.
   - Define generative capacity via unbounded extension/branching on infinite PCS and test on concrete rule families (cellular automata without supplied schedules).
   - Generalize to probabilistic/quantum compatibility (process matrices, causaloids) and characterize when a globally specified process admits a causal reading (classical limit theorem of OCB; causal separability).
   - Check sheaf/cohomology obstructions (Abramsky–Brandenburger) against the minimal higher-order example (Prop. 3.5) and vGP closure conditions.

---

*End of J1 wave-1 report. One file written; no commit.*
