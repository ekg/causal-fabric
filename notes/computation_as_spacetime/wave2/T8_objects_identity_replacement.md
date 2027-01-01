# T8 — Intrinsic Objects, Identity, and Composition under Replacement, Repair, Scale and Alternative Decompositions

*Wave-2 Theory T8. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md` and `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` in full; inspected Wave-1 B1–B4, E2, I1 and the two Wave-1 syntheses. Primary literature was consulted directly (§6). No other file was modified; no commit.*

## 0. Orientation record

1. **Governing question (`DIRECTION.md`).** What must a causal fabric possess for coherent, extended, generative computation to exist in it? T8 asks the object-level part: in a complete causal fabric, what is an intrinsic object, what is identity through replacement, repair, scale change and alternative decompositions, and when is a decomposition canonical rather than ambiguous?
2. **Alternatives and assumptions.** (i) Objects as event sets with primitive event identity; (ii) objects as structural roles (schema realizations) whose identity is continuity across replacement; (iii) object talk as observer/interface-relative; (iv) decomposition as schema-dependent and scale-dependent. I work in the Wave-2 classical-definite specialization: a complete labelled possibility fabric $\mathcal F=(E,\mathcal C,\ell)$ (hereditary family of finite admissible histories), with an actual history, or a labelled poset, as a declared special case. Conflict, disjunctive causes and alternatives are represented where relevant; quantum/indefinite-order fabrics are out of scope. No supplied global time, foliation, coordinates, metric or dimension is used. The **schema family, interface and scale class are supplied**; realizations, replacement steps, lineages and canonical components are derived.
3. **What counts as advance / boundary / failure.** Advance: explicit definitions of realization, replacement, lineage, repair and scale-compatible objecthood; a proved separation of history preservation from reversibility, injectivity, conservation and recoverability; and a sharp canonicity criterion with exact small counterexamples. Boundary: fabrics where no schema-free object decomposition exists, and where exact repair or canonical lineage is impossible. Failure: installing a preferred object template, scale, or event-identity ontology and calling the result intrinsic.
4. **Avoiding proxy progress.** No theorem/example count is progress. The load is carried by the definitions, the separation proposition, and the exact witnesses that locate the boundaries.
5. **Unresolved / redirection.** Whether a non-supplied schema family can be selected intrinsically; infinite-fabric versions; and repair closure as a generative condition remain open. Findings redirect “object” claims toward structural-continuity relations and declared interfaces rather than a single intrinsic object ontology.

---

## 1. Carrier and definitions

### 1.1 Complete fabric and substructures

**D1 (complete fabric).** A *classical-definite causal fabric* is $\mathcal F=(E,\mathcal C,\ell)$: $E$ a set of event occurrence tokens, $\mathcal C\subseteq\mathcal P(E)$ a nonempty hereditary family of finite *admissible histories* ($\varnothing\in\mathcal C$; $C\in\mathcal C$, $D\subseteq C\Rightarrow D\in\mathcal C$), $\ell$ optional finite local labels. A *labelled poset* is the conflict-free special case (for a locally finite poset, $\mathcal C=\{$finite down-sets of $\le\}$), and a *prime event structure* $(E,\le,\#,\lambda)$ is the special case with binary hereditary conflict. A chosen maximal history is an *actual history*; events outside it are alternatives, not destroyed events. The complete fabric retains every event: later inaccessibility deletes nothing.

**D2 (substructure).** A *substructure* is the induced restriction to $S\subseteq E$ (with inherited configuration family/order/labels). $S$ is *causally convex* if $x,z\in S$ and $x\le y\le z$ imply $y\in S$ (in the poset specialization). A *region* is a finite convex substructure.

**D3 (schema, interface, realization).** An *interface-labelled object schema* is a pair $O=(O,\partial O)$, where $O$ is a finite labelled poset/prime event structure and $\partial O\subseteq O$ is a designated boundary (ports or interface events). A *realization* of $O$ in $\mathcal F$ is an injective history-preserving embedding $\iota:O\hookrightarrow\mathcal F$ (order/label preserving, mapping configurations to configurations and injective on each configuration; for posets, an induced order embedding). Its *support* is $\operatorname{im}\iota$. Realizations $\iota,\iota'$ are **structurally equivalent** ($\iota\approx\iota'$) if there is an isomorphism of supports carrying $O$ to $O$ and preserving $\partial O$; they are **fabric-indistinguishable** if $\iota'=\alpha\circ\iota$ for some $\alpha\in\operatorname{Aut}(\mathcal F)$. A *role* is a fabric-indistinguishable class; a *pattern* is a structural-equivalence class of realizations. This is the formal content of “identity as structural equivalence”.

### 1.2 Replacement, lineage, structural continuity

**D4 (replacement through an interface).** Fix $O=(O,\partial O)$ and an interface embedding $j:\partial O\hookrightarrow\mathcal F$. A *replacement step* $A\Rightarrow B$ through $j$ consists of realizations $\iota_A,\iota_B:O\hookrightarrow\mathcal F$ such that:

- (i) $\iota_A{\restriction}_{\partial O}=\iota_B{\restriction}_{\partial O}=j$ (the boundary is handed over);
- (ii) $\operatorname{im}\iota_A\cap\operatorname{im}\iota_B=j(\partial O)$ (interiors are disjoint);
- (iii) $\operatorname{im}\iota_B\subseteq\uparrow\operatorname{im}\iota_A$ (the successor lies in the causal future of the predecessor).

Condition (iii) is causal, not temporal: no global time is used. A *directed lineage* is a finite or infinite chain $A_0\Rightarrow A_1\Rightarrow\dots$; a **thread** is a connected component of the undirected graph generated by replacement steps. **Structural continuity** is membership in one thread. Thus:

> **Definition (object identity).** The object of a lineage is its thread; two realizations are *the same object* iff they are connected by a finite chain of replacement steps through the declared interface(s), modulo structural equivalence. Event-set overlap is neither required nor sufficient.

This is the “ship of Theseus” formalized without haecceities: identity is structural continuity, not event identity. The complete fabric still contains every replaced event; only the role continues.

### 1.3 Damage, repair and scale

**D5 (damage and repair).** A *damage class* $\Delta$ is a family of operations $\delta$ on regions (deletion $\delta_D(S)=S\setminus D$, label corruption, or replacement by a declared defective schema). A *repair specification* is a set $L$ of admissible boundary observations of $O$ (functional repair) or the requirement that the restored support be structurally equivalent to the undamaged $O$ (exact restoration). A *repair step* after $\delta$ is a replacement $A\setminus\delta\Rightarrow A'$ with $A'$ a realization of $O$ satisfying $L$ in the causal future of the surviving support. *Self-repair* additionally requires the repair mechanism to be a substructure of the fabric selected by a description/control relation in the sense of I1 Defs. 4–5 (no external constructor). **Replacement ≠ repair**: turnover can proceed with no damage; repair is replacement relative to $\delta$ and $L$. **Persistence ≠ either**: a single event satisfies persistence with no replacement or repair.

**D6 (scale presentation).** A *scale presentation* is a declared map $\pi:\mathcal F\to\mathcal F'$ in one of these classes (from E2): order-preserving surjection; strong map (every target relation witnessed); bounded morphism/p-morphism; event-structure morphism/folding (Baldan–Raffaetà Def. 3.1/3.3); or a subdivision/refinement $r:\mathcal F'\to\mathcal F$ (E2 §2.3), including CA rescaling $F^{\langle m,t,z\rangle}$ (Nesme–Theyssier 2012, pp. 77–78). A macro-schema $O'$ is *scale-compatible* with $O$ if for every fine realization of $O$ its $\pi$-image is a realization of $O'$, and conversely every realization of $O'$ is the image of some fine realization (up to declared equivalence). Coarse-graining by deletion (causal-set thinning) is not a presentation of the same fabric; it is a lossy operation.

### 1.4 Scope of claims

Unless stated, results are for finite classical-definite fabrics. Infinite versions are noted where they fail or need extra hypotheses. Necessity claims are indexed to the declared schema/interface/scale class and cost model, per Wave-2 redirect 2.

---

## 2. Preservation of causal history is not reversibility, injectivity, conservation or recoverability

Let $\mathcal F$ and $\mathcal F'$ be fabrics, and let $f:\mathcal F\to\mathcal F'$ be a causal map (order/label/configuration respecting). Define:

| Label | Notion | Formal condition |
|---|---|---|
| **H0** | Complete-fabric history preservation | Every event and causal relation of $\mathcal F$ remains an element of the complete fabric; no operation deletes past events. |
| **E** | History-preserving embedding | $f$ is injective and reflects and preserves order, labels and configurations. The pointed causal history of $f(x)$ is isomorphic to that of $x$. |
| **I** | Injectivity / non-merging | $f$ is one-to-one on events (and on each configuration). |
| **R** | Reversibility | There is a causal map $g:\mathcal F'\to\mathcal F$ with $g\circ f=\mathrm{id}$ and $f\circ g=\mathrm{id}$. |
| **C** | Conservation | A declared observable $q$ satisfies $q(f(X))=q(X)$ for all admissible $X$. |
| **Rec** | Recoverability from an accessible region $A$ | There is a decoder $d$ from the observer's record $o_A(X)$ with $d(o_A(X))$ equal to the target distinction (e.g. the $X$-restriction). Equivalently, the target distinction factors through $o_A$. |
| **T** | Type/role preservation | A support of $\mathcal F$ and one of $\mathcal F'$ are isomorphic as $O$-schemas (D3). |

### 2.1 Proposition (implication structure)

1. **H0 is automatic** in the complete-fabric ontology and is not a dynamical theorem. It is compatible with every failure of R, I, C, Rec and T below.
2. **R $\Rightarrow$ E $\Rightarrow$ I.** An isomorphism preserves and reflects order, labels and configurations; an embedding is injective by definition. Conversely, I does not imply E: the map from the 2-antichain $\{a,b\}$ to the 2-chain $u<v$ sending $a\mapsto u$, $b\mapsto v$ is injective and monotone but not order-reflecting (it introduces a comparability absent in the source), so causal history is not preserved. E does not imply R when the fabric is infinite (W1); for finite conflict-free fabrics a bijective embedding is an order isomorphism, so there R follows — an artefact of finiteness.
3. **E $\Rightarrow$ Rec?** No. Recoverability is a property of the chosen access map $o_A$ and decoder, not of the global embedding.
4. **C $\Rightarrow$ I?** No; **I $\Rightarrow$ C$_q$ for a given $q$?** No.
5. **T is independent of E and Rec.**

*Proofs by exact witnesses.*

- **W1 (injective not reversible).** $\mathcal F=\mathcal F'=(\mathbb N,<)$, $f(n)=n+1$. Then $n<m\iff f(n)<f(m)$, so E and I hold; $0$ has no preimage, so no two-sided inverse exists. (Same example in B2 I3.)
- **W2 (conserved but non-injective).** State space $\{00,01,10,11\}$ with the endomap
  $$f(00)=00,\quad f(11)=00,\quad f(01)=10,\quad f(10)=10.$$
  Parity ($\#1\bmod 2$) is preserved, yet four states map to two: C holds with I and R false. A conserved invariant is not reversibility.
- **W3 (history preserved, recoverability fails).** The flow event structure $E=\{a,b,c\}$ with binary conflict $a\#b$ and flow edges $a\prec c$, $b\prec c$ (configurations $\varnothing,\{a\},\{b\},\{a,c\},\{b,c\}$; checked in this report). Both histories of $c$ remain in the complete fabric, yet an observer anchored at $c$ (record $o_{\{c\}}$) cannot decode whether $a$ or $b$ occurred: Rec fails for the distinction $\{a\text{ vs }b\}$. A conflict-free poset cannot represent this situation: a single causal past of $c$ would have to contain both conflicting causes (B2 F7).
- **W4 (injective but type-changing / no recoverability of the original type).** Embed the 2-chain $O=p<q$ as the first two events of the 3-chain $p'<q'<r'$ in a future fabric. The embedding is history-preserving and injective, but the descendant support is not isomorphic to $O$: E holds, T fails. Conversely, a many-to-one description-construction map can preserve the schema type while losing the parent's identity: in a constructor-copier fabric, two description histories of the same type produce the same offspring type, exactly as in I1 Lemma-N3: T holds, Rec of the parent fails.
- **W5 (bijectivity does not force a declared conserved quantity).** Let $f$ be any nontrivial bijection of a finite set (e.g. swap $0\leftrightarrow1$ on $\{0,1\}$) and choose $q(x)=x$; then $q(f(0))=1\ne0=q(0)$, so I/R hold while C for this declared $q$ fails. Only cardinality-type invariants are forced by bijectivity.

**Corollary 2.2 (complete-fabric distinction vs accessibility).** “Information preservation in the complete fabric” means H0 only. The stronger operational statement in `DIRECTION.md`—that a distinction survives if some common future intervention separates it—is a statement about a declared intervention/observation class; it is independent of H0 (W3: the distinction $a$ vs $b$ persists as an event, but no future record at $c$ separates it). Four readings of “conservation of information” must be kept apart: (a) H0 (automatic), (b) E/I (no merging of events), (c) C for a specified $q$, (d) Rec from an accessible region. None implies another.

---

## 3. Identity under replacement and repair

### 3.1 Replacement is not event identity

**Proposition 3.1 (structural continuity across disjoint supports).** Let $O$ be a schema and let $A\Rightarrow B$ be a replacement step. Then $A$ and $B$ have disjoint interiors, so no event is preserved from $A$ to $B$; nevertheless $A$ and $B$ lie in the same thread and are structurally continuous. Consequently:

1. Event identity implies thread identity only when the two realizations coincide; the converse is false (identity of object does not require shared events).
2. A lineage need not be an invariant worldtube under any automorphism of $\mathcal F$: the exact periodic special case (B1 C4, $T(R)=R$) is a sufficient condition, not necessary. Replacement is the primitive; periodic persistence is a special case $A_i=T^iA$.
3. Type preservation across a replacement step is compatible with W3 (no recoverability of the predecessor's identity) and W4 (many-to-one descriptions). The complete fabric retains the predecessor, so H0 is untouched.

*Proof.* Immediate from D3–D4. Concrete finite witness with trivial boundary: let $O$ be the 2-chain and let $\mathcal F$ contain $A=\{a,b\}$ ($a<b$), $B=\{c,d\}$ ($c<d$), with the single cross relation $a<c$. Then $B\subseteq\uparrow A$, $A\cap B=\varnothing$, and both $A$ and $B$ realize $O$, so $A\Rightarrow B$ is a replacement step through $\partial O=\varnothing$; the thread is one object although all events differ. With a nonempty boundary $\partial O=\{a\}$ (the bottom event), $B$ must share $a$: take $B=\{a,c\}$ with $a<c$; the interiors $\{b\}$ and $\{c\}$ are disjoint while the interface event $a$ is handed over. $\square$

### 3.2 When is a replacement/lineage canonical?

**Proposition 3.2 (anchored rigidity criterion).** Fix $\mathcal F$, schema $O$, interface $\partial O$, and a substructure $A_0\subseteq\mathcal F$ (an anchor: an observer, a persistent interface, or a boundary condition). Suppose in the candidate successor region $U\subseteq\uparrow A_0$ there is **at most one** realization $\iota:O\hookrightarrow U$ extending the boundary assignment, up to $\approx$. Then every replacement path starting from a given realization is unique in its successors, and the thread is canonical relative to $(\mathcal F,A_0,O,\partial O)$. Conversely, if two distinct realizations exist in $U$ not related by an automorphism fixing the anchor, the successor is ambiguous and no purely structural predicate of the fabric selects one.

*Proof.* The set of admissible successor realizations is nonempty by hypothesis; uniqueness gives a singleton up to $\approx$; induction along a chain gives the lineage. If two inequivalent realizations exist, they are both realizations of the same schema in the same causal future; structural predicates are invariant under all automorphisms fixing the anchor, so any such predicate is either true of both (if automorphic) or does not by itself choose; an explicit selection rule is extra structure. $\square$

**Exact small witnesses.**

- **Y-poset ambiguity.** $\mathcal F$: events $p,q,r$ with $p<q$, $p<r$, $q\parallel r$ (checked: $\operatorname{Aut}\cong C_2$ swaps $q,r$). Let $O$ be the one-event schema and let $A=\{p\}$. Both $B=\{q\}$ and $C=\{r\}$ are successor realizations in the future of $p$ extending the trivial boundary; no automorphism fixing $p$ distinguishes them. Thus “the successor of $p$” is not canonical unless an anchor or interface is added; fixing the interface to a particular event breaks the symmetry.
- **Two disjoint copies.** Two disjoint 2-chains with identical labels in one fabric have automorphism swapping them; no event-level structure says which is “the same object” as a given prior copy. Thread identity is only defined up to fabric automorphism.
- **Prime rigid fabric still has ambiguous coarse-graining.** The 4-element $N$ poset $a<b$, $c<b$, $c<d$ is rigid ($|\operatorname{Aut}|=1$; checked) and has only trivial strong modules (below), yet has 14 proper convex partitions (checked). Rigidity of events therefore does not yield a canonical object decomposition at a chosen grain.
- **Y-poset is rigid only after anchoring?** $N$ is rigid and prime, showing even a rigid fabric can fail to have nontrivial canonical modules; the Y-poset is symmetric and shows successor ambiguity.

### 3.3 Exact versus functional repair; a no-repair boundary

**Proposition 3.3 (damage-record injectivity necessary for exact repair).** Let $\delta$ be a damage operation and let $o$ be the observer record on the damaged/surviving support. Suppose there are two admissible undamaged histories $X_0,X_1$ of schema $O$ with $X_0\not\approx X_1$ (or with different designated labels) such that $o(\delta(X_0))=o(\delta(X_1))$. Then no deterministic repair procedure supported only on the record $o(\delta(\cdot))$ can exactly restore both $X_0$ and $X_1$. Equivalently, exact restoration requires a surviving record that separates every pair of target states.

*Proof.* A repair map is a function $r$ of the record; $r(o(\delta(X_0)))=X_0$ and $r(o(\delta(X_1)))=X_1$ would give $X_0=X_1$, contradiction. $\square$

**Exact witnesses.** (i) *Two-state erasure*: valid states $\{00,11\}$ (or $\{01,10\}$), damage deletes the first bit; both records are $?0$; exact restoration of which valid state occurred is impossible, while functional repair to the canonical state $00$ is possible for both. (ii) *Flow erasure W3*: damage deletes $a$ and $b$ from $E=\{a,b,c\}$ after $c$ is formed; the record at $c$ is identical in histories $\{a,c\}$ and $\{b,c\}$; exact restoration of the cause fails, while a functional repair that leaves $c$ intact succeeds. (iii) *Positive*: if a disjoint copy of the erased distinction survives in the accessible support (e.g. a redundant copy of the first bit in three-bit repetition code), the record map separates the two histories and a decoder exists; this is the structural content of redundancy-based repair. Self-repair additionally requires that the decoder/constructor be realizable as a causally supported substructure of the fabric (I1 Defs. 4–5), which is a non-vacuous further condition.

**Corollary 3.4 (no creation of erased distinctions).** Under an affine resource discipline (each surviving token used at most once, no new tokens; I1 Prop. 2), exact repair of a distinction that has no surviving copy is impossible: a decoder cannot output two different restorations from one record. Redundancy (or external resource) is necessary. Functional repair trades exact identity of the microstate for membership in the design set $L$; this is the formal boundary between `DIRECTION.md` self-maintenance and genuine restoration.

**Repair vs type identity.** Repair may be *structurally* type-preserving (restoring an isomorphic $O$-support) or only *functionally* type-preserving (restoring a support with the same boundary behaviour). The two come apart exactly as T vs Rec in §2: the 2-chain $a<b$ and the 2-antichain $a\parallel b$ with single label $a$ have the same trace language $\{\varepsilon,a,aa\}$ and are strong-bisimilar (B3 §3.3; $a.a\equiv_{\mathrm{bis}}a\parallel a$), but are not isomorphic as causal orders. A repair replacing a 2-chain by a 2-antichain restores the trace behaviour and fails structural type preservation. Thus “repair of the object” is ambiguous between structural and functional notions unless the schema/observation equivalence is declared.

---

## 4. Scale and alternative decompositions: when canonical, when ambiguous

### 4.1 Scale: invariants and failures

**Proposition 4.1 (scale non-identifiability and its positive conditions).**

1. **Coarse-graining can destroy causal distinction.** The 4-event poset $a<b,\ a<c,\ c<d$ with $b\parallel c$, $b\parallel d$ (E2 C3) has a strong quotient aggregating $\{b,c\}$ to $M$: the quotient has $a<M$ and $M<d$ although in the source $b\parallel d$. A strong surjection therefore invents macro-causal dependence; it is not a valid presentation of causal structure. The same 4-event pattern is realized by the two ways of grouping: source has a causal path $a<c<d$ and an independent $b$; the quotient asserts $a<M<d$ uniformly.
2. **Micro-shape is not recovered from macro-shape.** The one-event fabric can be refined by bounded subdivision into the 2-chain $u<v$ or into the 2-antichain $u\parallel v$. Both project to the same one-event macro-presentation, but the first is order-homotopy-equivalent to a point and the second has order complex $S^0$ (two points). Thus a scale presentation does not determine the micro causal structure; bounded subdivision must carry a declared fiber condition (greatest/least element) to preserve homotopy (E2 Prop. 1(3), C7).
3. **Positive scale invariants.** Chain subdivision preserves order width (E2 Prop. 1(2)); bounded subdivision preserves order-complex homotopy type (E2 Prop. 1(3)); hhp-bisimilarity is preserved by action refinement (van Glabbeek–Goltz 1989, p. 246; E2 Prop. 1(4)), while interleaving trace/bisimulation are not (E2 C1). If $\pi$ is a folding (Baldan–Raffaetà Def. 3.3), the target is determined up to hhp and every poset event structure (including prime event structures) has a uniquely determined minimal quotient (Baldan–Raffaetà Thm 3.10/Remark 3.11, Thm 4.4; abstract); in the class of flow event structures under flow-morphisms, uniqueness of minimal foldings is lost (Remark 4.5, Fig. 3: $F_1,F_2$ are distinct minimal foldings of $F_0$). A folding may merge only conflicting alternatives, never causally ordered or concurrently co-occurring events (Cor. 4.3; E2 C2), so it is a behavioural reduction, not a physical part decomposition.
4. **Intrinsic-universality scale.** For CA spacetimes, the rescaling relation $G\preceq F$ of Nesme–Theyssier (2012, p. 77–78: packing $m$, iteration $t$, shift $z$, injection of state sets) makes scale a declared simulation relation; intrinsic universality is simulation of every target under some $(m,t,z)$, not a canonical block decomposition. Distinct rescalings can be incomparable (their Theorem 1/Cor. 1: e.g. a reversible linear CA may simulate its inverse but not the identity). This is a rigorous warning that “same computation at different scale” is model-relative.

### 4.2 Canonical vs ambiguous decomposition: criteria and exact witnesses

**Criterion 4.2.** Fix a class $\mathfrak D$ of fabrics, an object schema family $\mathcal O$, an equivalence on realizations (structural, hhp, trace, ...), and an interaction/replacement relation. A decomposition of a fabric into objects is **canonical** if the set of object realizations and their composition/interface structure is unique up to the declared equivalence (gauge); it is **ambiguous** if two inequivalent decompositions are admissible under the same declared data. The following are the sharp cases known from the primary sources and the exact witnesses checked here.

| Decomposition notion | Canonical object | Positive condition | Exact counterexample when dropped |
|---|---|---|---|
| Parallel factors | Connected components of the interaction graph $H(F)$ (cover edges of $\le$ plus conflict pairs) | Include conflict as interaction; no cross relations (B3 Prop. 1) | $a\#b$: causal order alone splits into $\{a\},\{b\}$, but conflict binds them into one binary choice; $a\parallel b$ is two objects. Same 2-element causal order, different fabric. |
| Ordinal-sum (epoch) factors | Components of incomparability graph, ordered by $\le$; unique finest factors | Finite poset (B3 Prop. 2) | 4-chain: 7 proper convex partitions (checked); $2^{3}-1$ cuts, none distinguished. |
| Strong modules | Unique laminar tree; maximal proper strong modules partition | Finite poset; uniformity to outside (Gallai, via Cooper–Kirkpatrick Thm 8, pp. 5–6; partitive families: Habib–Paul Thm 1–2) | 4-chain: all 10 intervals are modules, only singletons/whole are strong, so intermediate object cuts are non-canonical; 2+2: strong modules are $\{a,b\},\{c,d\}$ yet 14 convex partitions exist (checked). |
| Prime/indecomposable fabric | No nontrivial strong modules | If quotient is neither parallel nor series (Gallai Thm 8) | $N$: $a<b,\ c<b,\ c<d$ is prime and rigid ($|\mathrm{Aut}|=1$) yet has 14 convex partitions (checked): rigidity ≠ modular objecthood. |
| Behavioural prime factors | Unique multiset of primes under strong bisimulation | Finite process terms; cancellation lemma + induction (Milner–Moller Lem. 2.3, Thm 2.4, pp. 359–360) | Failures equivalence: $P_1=P_2=a+a^2$, $Q_1=a$, $Q_2=a+a^2+a^3$ are all prime and inequivalent, but $P_1\parallel P_2\equiv_{\mathrm{fail}}Q_1\parallel Q_2$ (p. 361). Trace equivalence: $A=\{\varepsilon,a,b\}$, $B=\{\varepsilon,a,aa,b,bb\}$ prime with $A^{\parallel3}=_{\mathrm{tr}}A\parallel B$ (p. 362). Infinite: $a^*=a\parallel a^*$, Groote's $P=P\parallel P$ (p. 362). |
| hhp behavioural quotient | Unique minimal quotient / folding | Poset event structures and prime event structures with finite configurations (Baldan–Raffaetà Thm 3.10, Thm 4.4); flow class loses uniqueness (Rem. 4.5) | Folding cannot merge concurrent events: $a\parallel a$ vs one $a$ (E2 C2); flow $F_0$ has two minimal foldings $F_1,F_2$ (Fig. 3, Rem. 4.5); hhp-bisimilarity is undecidable (Baldan–Raffaetà p. 30:13). |
| Separator/interface pieces | Components of $F\setminus S$ for a fixed separator $S$ | Unique minimal separator (or an anchor selecting extremal one) | Diamond: maximal proper convex pieces $\{a,b,c\}$ and $\{b,c,d\}$ overlap at $\{b,c\}$ and are non-isomorphic ($V$ vs $\Lambda$); not a partition. Ladder $\{a\}\oplus\{b,c\}\oplus\{d,e\}\oplus\{f\}$: two minimal $a$–$f$ separators $\{b,c\}$ and $\{d,e\}$; unanchored choice ambiguous (B3 §2.4). |
| Convex composition | Intersection always convex; union iff no new between-events | Total order, or lattice intervals with meet/join (B4 Props. 1–3) | B4 Prop. 1(3): $E=\{x,y,z,w\}$, $x<y<z$, $x<w<z$, $y\parallel w$; $C_1=[x,w]$, $C_2=[w,z]$ overlap at $w$ but their union omits $y\in[x,z]$. |
| Constraint piece gluing | Unique global section | Acyclic/join-tree scope hypergraph (BFMY, via B4 Thm 5) | Parity triangle: $x_1\oplus x_2=0$, $x_2\oplus x_3=0$, $x_3\oplus x_1=1$: every pair is consistent, no global $\{0,1\}$-valuation. Cyclic scopes can also have a unique solution (F4); acyclicity is sufficient, not necessary. |

**Exact finite checks performed for this report** (inline Python, not committed; see §6): strong modules and automorphism groups of the diamond, 4-chain, 2+2, $N$, and Y posets; convex partitions of each; parity map; flow-gadget configurations. Every number in the table above is from that run or directly from the cited primary theorem.

### 4.3 The canonicity verdict

1. **With no declared schema family**, the only intrinsic canonical partitions of an arbitrary finite fabric are the finest parallel components (of $H(F)$) and, for conflict-free posets, the finest ordinal factors, plus the strong-module tree. These may be trivial (all singletons) or coarse (one whole), and none selects a grain of “object”. Object talk therefore requires a declared schema/interface family.
2. **Given $(\mathcal O,\partial,\approx)$**, the realization/replacement graph and its connected components (threads) are canonical by construction (§3.1); ambiguity enters only through (a) grain/scale choice of $\mathcal O$, (b) choice of $\approx$ (trace/failures/bisimulation/hhp), (c) overlapping interfaces/multiple separators, (d) non-unique factorization (Milner–Moller counterexamples; flow foldings), and (e) unresolved automorphisms (Y-poset, disjoint copies).
3. **Composition is not automatically object-preserving.** Convex hull composition may add an interaction zone (diamond, B4); generic nonlinear dynamics can destroy or fuse objects (Life glider annihilation and $2\times2$ block formation, B4 §4.1, finite exact simulation; Rule 54 type changes, B4 §4.2; box–ball canonical soliton content only in the integrable density-$<\tfrac12$ case, B4 Thm 7). Conserved object count is not a general consequence of causality.

---

## 5. Consequences for sustained generative organization

1. **The complete fabric makes ontic preservation free (H0); everything dynamical is a statement about realizations, records and continuations.** A theory of objects in a fabric must therefore be a theory of schemas, interfaces, realizations and replacement/repair relations, not of event identity.
2. **Identity through replacement is structurally real but not event-real.** Threads can persist with disjoint supports; exact periodic worldtubes (B1 C4) are a special case. Genuine generativity (I1, I3) requires productive replacement/construction, not just persistence; repair is replacement constrained by damage and a design set, and exact repair requires a surviving separating record (Prop. 3.3), hence redundancy or external resource (Cor. 3.4).
3. **Canonicity is conditional and interface-indexed.** Strong modules and hhp foldings give the sharpest positive canonicality theorems, but strong modules can be trivial ($N$) and foldings are behavioural reductions, not physical decompositions. Under flows/infinite fabrics, uniqueness fails exactly as cited.
4. **Scale and composition are lossy in general.** Bounded subdivision preserves order homotopy and chain subdivision preserves width; arbitrary refinement, strong quotients, thinning and nonlinear collisions do not preserve object type/count (Prop. 4.1, B4). No claim of physical curvature, metric, dimension or quantum-gravity consequence is made or implied.
5. **Open.** (a) Intrinsic selection of schema family or scale from a fabric; (b) canonical decomposition for infinite locally finite fabrics (strong modules and minimal foldings fail/extend only under finiteness); (c) repair closure as a generativity predicate; (d) object identity in conflict/quantum/indefinite-order fabrics (only classical-definite specializations were treated); (e) empirical tests of replacement/repair in CA and asynchronous fabrics.

---

## 6. References and primary-source evidence

**Primary literature fetched and read for this report**

1. R. Milner and F. Moller, “Unique decomposition of processes,” *Theoretical Computer Science* **107**(2) (1993) 357–363, doi:10.1016/0304-3975(93)90176-T. PDF: https://www.pure.ed.ac.uk/ws/portalfiles/portal/15221298/Unique_decomposition_of_processes.pdf. Read: definition of $\mathcal B$, strong bisimilarity and irreducibles pp. 358–359; Lemma 2.3 (Cancellation) p. 359; Theorem 2.4 (unique prime decomposition) p. 360; failures counterexample and failure list p. 361; trace counterexample p. 362; infinite counterexamples $a^*=a\parallel a^*$, Groote's $P=P\parallel P$, $C_i$ p. 362; Lemma 3.3 and open conjecture p. 363.
2. P. Baldan and A. Raffaetà, “Minimisation of Event Structures,” *FSTTCS 2019*, LIPIcs 150, 30:1–30:15, doi:10.4230/LIPIcs.FSTTCS.2019.30. PDF: https://drops.dagstuhl.de/storage/00lipics/lipics-vol150-fsttcs2019/LIPIcs.FSTTCS.2019.30/LIPIcs.FSTTCS.2019.30.pdf. Read: Defs. 2.1–2.2 (poset event structures), 2.3 (history), 2.4–2.7 (prime and flow event structures), 2.9 (hhp-bisimulation); Def. 3.1 (morphism), 3.3 (folding), Lemma 3.6, Prop. 3.8, Thm 3.10, Remark 3.11; Cor. 4.3, Thm 4.4, Remark 4.5 (unique minimal folding lost for flow structures, $F_1,F_2$ minimal foldings of $F_0$); abstract and §5 (unique minimal quotient for poset event structures and for prime event structures).
3. J. Cooper and A. Kirkpatrick, “The complexity of counting poset and permutation patterns,” preprint, 15 September 2014. PDF: https://people.math.sc.edu/cooper/posetpatterns.pdf. Read: pp. 5–6, definition of (Gallai) module/strong module, Theorem 8: for a finite poset $|P|\ge2$, parallel-type (comparability graph disconnected; quotient empty poset), series-type (complement disconnected; quotient linear order), or indecomposable (quotient indecomposable); maximal proper strong modules partition $P$.
4. M. Habib and C. Paul, “A survey on algorithmic aspects of modular decomposition,” arXiv:0912.1457v2 (2009). PDF: https://arxiv.org/pdf/0912.1457. Read: Defs. 1–3 (partitive family, strong element, degenerate/prime), Thm 1 [CHM81] (strong-element tree representation), Lemma 2 (modules partitive), Thm 2 (modular decomposition theorem; unique tree, parallel/series/prime), p. 3–7.
5. R. van Glabbeek and U. Goltz, “Equivalence notions for concurrent systems and refinement of actions (extended abstract),” *MFCS 1989*, LNCS 379, 237–248 (cited through Wave-1 B2/E2, which record pp. 244–246: hhp and the refinement theorem on p. 246; $a\sim_h a+a$). I did not re-fetch this PDF in this timebox; details are attributed to B2/E2's verified reading.
6. C. Öztürkeri and C. G. Johnson, “Self-repair ability of evolved self-assembling systems in cellular automata,” *Genetic Programming and Evolvable Machines* **15** (2014) 313–341, doi:10.1007/s10710-014-9216-2. PDF: https://kar.kent.ac.uk/51431/1/art%253A10.1007%252Fs10710-014-9216-2.pdf. Read: abstract (p. 313: “reconfigure themselves following disruptions to bring them back into a defined normal state”); p. 314 definition of a self-repairing system as one that reconstructs a faulty part so function is restored, and contrast with fault-tolerance and fault-detection; developmental CA model §3.1. Used only as the literature anchor for the informal notion; the formal definitions D5 and Prop. 3.3 are this report's.
7. V. Nesme and G. Theyssier, “Selfsimilarity, Simulation and Spacetime Symmetries,” *DMTCS Proc. AP* (2012) 77–94. PDF: https://dmtcs.episciences.org/2973/pdf. Read: pp. 77–78 definition of sub-automaton and rescaling $F^{\langle m,t,z\rangle}$, simulation $G\preceq F$ via $G^{\langle m_1,t_1,z_1\rangle}\preceq F^{\langle m_2,t_2,z_2\rangle}$, intrinsic universality; Theorem 1 and Corollary 1 (p. 82: $X_p$ obstruction invariant; reversible CA can simulate its inverse but not the identity).

**Wave-1 internal evidence used (already primary-verified in those reports)**

- B1 (§3, Props. 1–5): Rule 110 ether/glider worldtube; background-relative defect; automorphism-based persistence C4; exact periodic worldtube.
- B2 (§2–§4, F1–F9, I1–I5): H0 vs injectivity/reversibility/conservation/recoverability; hhp minimal quotients; strong modules; rigidity; observer views.
- B3 (§2–§4, Props. 1–2, Milner–Moller and BFMY witnesses): parallel/ordinal/module/separator decompositions; finite-term checks of the failures and trace counterexamples.
- B4 (§2–§5, Props. 1–4, Life/Rule 54/BBS): convex intersection/union obstruction; interaction-zone volume; composition not conserving object count; integrable special case.
- E2 (§2–§4, C1–C7): subdivision, retiming, strong quotients, thinning; bounded subdivision homotopy; C3 aggregate causality; C7 2-antichain homotopy change.
- I1 (Defs. 1–7, Lemmas N1–N3, Props. 1–3): reproduction vs persistence; description-relative construction; EP1–EP3; affine resource obstruction; constructor-copier witness.
- `SYNTHESIS_WAVE1.md`, `CANDIDATE_FOUNDATIONS_WAVE1.md`: Wave-2 redirect (possibility fabric; resource-bounded claims; history vs reversibility; object canonicity open gap).

**Evidence labels.** The definitions D1–D6, Propositions 2.1, 3.1–3.4, 4.1, Criterion 4.2 and the Y/N/flow/parity witnesses are this report's formulations/derivations unless a cited theorem is named; positive decomposition theorems (Milner–Moller, Baldan–Raffaetà, Gallai, Habib–Paul, Nesme–Theyssier, Öztürkeri–Johnson) are literature results with locations above. No novelty claim is made for the component theorems; the contribution is their integration into a replacement/repair/scale account of object identity in a complete fabric. Wave-1 finite checks (Rule 110, Life, B3 process terms) are not re-run here; the finite-poset/module/parity/flow checks reported in §4.2 were run for this report.

**Residual risks.** (i) The carrier is classical-definite; conflict/alternative/quantum fabrics need a separate extension (possibility fabric supports alternatives but not indefinite global order). (ii) The definitions of schema family/interface/scale are supplied, so canonicity results are conditional; no intrinsic choice of $\mathcal O$ is proved. (iii) Infinite-fabric versions of strong modules and foldings are open; the finite results do not transfer automatically. (iv) The Life/Rule 110 evidence is inherited from Wave 1 (exact finite simulations there) and was not independently re-run in this timebox. (v) The self-repair literature anchor is qualitative (Öztürkeri–Johnson); the probabilistic/evolved notion is not modeled here. (vi) “Thread” identity as connected component of replacement is a modelling choice; alternative natural definitions (directed reachability only, or hhp-identification of realizations) would change which lineages count as same object, though the ambiguity taxonomy in §4.2 survives.
