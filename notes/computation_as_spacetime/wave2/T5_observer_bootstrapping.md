# T5 — Embedded Observer Bootstrapping and Architecture-Relative Recoverability

*Wave 2 Theory T5. Builds on Wave-1 G1–G4; no novelty/priority claim.*

## 0. Orientation record

1. **Question (`DIRECTION.md`).** What must a fabric provide so that an observer *inside the same fabric*, with no external clock, state, labels or frame, can maintain a local reference (clock, memory, landmark) and recover structure? The angle is bootstrapping and architecture-relative recoverability, connecting G1 (observer substructure), G2 (internal clocks/memory), G3 (intervention/covering) and G4 (invariance taxonomy).
2. **Alternatives / assumptions.** (a) External omniscient observer (rejected); (b) observer-relative intrinsic facts fixed by its own body; (c) class-uniform recovery over a declared nondegenerate architecture class; (d) absolute isomorphism-invariant fabric properties. Working model: G1 prime-event fabric \((E,\preceq,\#,\lambda)\), specialized to a conflict-free causal poset where proofs need acyclic order; anonymous networks are a declared *spatial-substrate specialization*, not the definition of a causal fabric (an acyclic poset has no nontrivial connected graph coverings). Explicit assumptions are stated per proposition: finite state, sequential read model, known bound \(N\), read/write interface.
3. **Advance / boundary / failure.** Advance: formal definitions of reference substructures and bootstrapping, proved memory/landmark/reference bounds, indistinguishable pairs, and a precise split of four "intrinsic" notions with non-vacuity condition. Boundary: no intrinsic duration from order; no finite-state unbounded exact counting; no topology recovery in covering twins even with known size; bootstrapped marks are only \(O\)-relative. Failure: granting an external observer, treating network size as intrinsic, or confusing existence in \(\mathcal F\) with recoverability.
4. **Proxy-progress check.** Results are included only if they separate existence / accessibility / recordability / intrinsicality or constrain what an embedded observer must possess to bootstrap a frame. The number of propositions is not the target.
5. **Unresolved.** General causal-fabric fibration/minimum-base theory; memory lower bounds over arbitrary local algorithms; write-access conservation; quantum and indefinite-order observers (see §7).

## 1. Observers, architectures, reference substructures

Use G1 Definition 2 verbatim: an **embedded observer stage** is \(\mathcal O=(O,B,\mathcal A)\) with \(O\subseteq E\) conflict-free, \(B\subseteq O\) nonempty, integration \(O\subseteq\downarrow B\), coherence (comparability graph on \(O\) connected), and access sets \(A_b\subseteq\downarrow b\). Write \(R_\alpha(\mathcal O)\in\prod_{b\in B}M_b\) for its record under architecture type \(\alpha\).

**Definition 1 (architecture parameters).** \(\alpha=(I,W,m,K,P)\) where \(I\) is the read interface (the sets \(A_b\) and readout maps), \(W\) an allowed intervention/mark-write interface (possibly none), \(m=\sup_b|M_b|\in\mathbb N\cup\{\infty\}\) the internal record capacity, \(K\) a clock substructure (none, a chain, or a periodic substructure) plus readout, and \(P\) prior/attribute information (size or upper bound, topology, orientation, a supplied landmark). All parameters must be realized by substructures/events of the same fabric; \(P\) is *supplied* information in the sense of G1/G4.

**Definition 2 (reference substructures).** Within a stage \(\mathcal O\):
- A **landmark** is a pointed substructure \((L,\ell)\) that is \(\alpha\)-readably distinguished from its peers (e.g. a unique \(\alpha\)-invariant satisfying a predicate on accessible events), or equivalently a symmetry-breaking feature with nontrivial stabilizer reduced by the observer's interface.
- A **clock** is a distinguished chain \(C=(c_0\prec c_1\prec\cdots)\) (or periodic substructure) with an \(\alpha\)-readout assigning ticks to boundary events. Tick count is ordinal; a *calibrated* duration additionally requires a periodic substructure or stipulated scale.
- **Memory** is record capacity: internal \(m\), or external persistent marks whose distinguishable configurations are readable at later boundaries. This matches G2's "dependence between causally separated regions": a mark is a persistent dependence between the marking event and later readout.
- A **persistent reference substructure** for an observer history \((\mathcal O_i)\) is a family \((R_i)\) with \(\alpha\)-readable transport maps \(f_{ij}:R_i\to R_j\) consistent on compositions, surviving the declared perturbation/intervention class.

**Definition 3 (bootstrapping).** A finite observer history \(\mathcal O_0,\ldots,\mathcal O_n\) (directed by causal extension as in G1 §2.1) **bootstraps** reference substructures \(R_n\) if \(R_0\) is empty or supplied, each \(O_{i+1}\) extends \(O_i\), and events in \(O_{i+1}\setminus O_i\) construct or select \(R_{i+1}\) using only \(\alpha\)-accessible structure and prior marks. A bootstrapping package is **non-circular at stage 0** if \(R_0\) is supplied or created by \(W\); otherwise every later reference is traceable to \(R_0\).

## 2. Bounds and indistinguishable pairs

### Proposition 1 (anchor; no absolute self-location)
Every integrated stage has a maximal boundary event in \(O\), and its record is invariant under any automorphism \(\phi\) of \(\mathcal F\) preserving \(\alpha\) and carrying \(\mathcal O\) to \(\phi(\mathcal O)\). Thus (i) the observer's own boundary supplies an \(O\)-relative past/future arrow, and (ii) no protocol, with any memory or write access, can recover an absolute location or pick a unique member of an automorphism orbit of stages.

*Proof.* \(\mathcal O\) carries \(B\subseteq O\subseteq\downarrow B\); a \(\lambda\)-preserving automorphism induces an isomorphism of accessible views \(\mathcal F\restriction A_b\cong\mathcal F\restriction A_{\phi(b)}\) carrying architecture data, hence equal records (G1 Theorem 5.1). \(\square\)

### Proposition 2 (no intrinsic duration from order)
Let \(C\) be a chain and \(v:C\to\mathbb R\) strictly order-preserving. Every strictly increasing \(f:\mathbb R\to\mathbb R\) gives \(f\circ v\) with the same induced comparisons; an order-only architecture cannot distinguish them. More sharply, the diamond \(D_k=\{x,y,z_1,\ldots,z_k\}\) with \(x\prec z_i\prec y\) has height \(2\) for all \(k\) and interval size \(|[x,y]|=k+2\). A height clock reads the same elapsed extent for all \(k\); a cardinality clock differs. There is no order-invariant resolution without a stipulated dimension/scale or a physical periodic substructure.

*Proof.* Order relations are invariant under monotone revaluation; the diamond facts are immediate. In the continuum specialization this is the conformal freedom of Malament's theorem (G2 §3a, G4 §2b): causal order fixes conformal class, not scale. \(\square\)

### Proposition 3 (landmark / symmetry lower bound; view-equivalence)
If \((\mathcal F,\mathcal O)\) and \((\mathcal F',\mathcal O')\) admit an \(\alpha\)-preserving isomorphism of their full accessible views \(\mathcal F\restriction\downarrow B\cong\mathcal F'\restriction\downarrow B'\) (or a covering-lifting match), then \(R_\alpha(\mathcal O)=R_\alpha(\mathcal O')\). Consequently any property varying across such a pair is not \(\alpha\)-uniformly recoverable.

*Instantiations.*
1. **Global horizon pair.** \(\mathcal F_1\) = finite chain ending at \(b\); \(\mathcal F_2\) = the same past plus one future event or one causally disconnected event. \(\downarrow b\) is identical; "fabric is finite" / "no event outside my past" differs. No architecture, finite or infinite memory, uniformly recovers it (G1 Theorem 5.5, Theorem 4.3).
2. **Anonymous covering twins (network specialization).** Let \(\mathcal F\) be the walk-unfolding fabric of an anonymous undirected port-numbered network: events are finite walks from the root, ordered by prefix. The rooted causal fabric is the universal covering tree. Two connected graphs covering a common base with the same sheet number have isomorphic rooted views, hence identical records. Explicit pair: the cube \(Q_3\) and the 8-vertex \(\mathbb Z_2\)-voltage cover \(H\) of \(K_4\) from G3 Construction 2.2; both are non-isomorphic 2-sheeted covers of \(K_4\) ( \(Q_3\) is bipartite, \(H\) has triangles), both have \(n=8\). With \(n\) known, topology recognition is still impossible for both; with no size prior, \(C_3\) and \(C_6\) have identical views.
   *Primary support.* Yamashita–Kameda: view Definition 1 (PDF p. 6), Lemma 3 (Norris, p. 10), Lemma 5 (all algorithm information is in the view, pp. 11–12), Lemma 7/Theorem 1 (\(\sigma(G)=1\) iff leader election solvable, p. 13), Lemma 14/Corollary 6 (topology recognition with known size, p. 28), Theorem 16 (p. 30). Casteigts–Métivier–Robson: Proposition 5.1 (proper cover impossible without additional knowledge), Proposition 5.3 (non-isomorphic same-size covers indistinguishable even with \(n\) known), Theorem 5.5 (recognition iff unique simple connected \(q\)-sheeted symmetric covering; arXiv:2101.01409v2 §5.1–5.2); also Proposition 5.3's lifting proof. Boldi–Vigna: minimal fibration base and view/fibre correspondence (Discrete Math. 243 (2002) 21–66, as quoted in Casteigts et al. §1.1 and G3/G4).
3. **Unmarked cycle without size prior.** Every vertex of every \(C_n\) has the same view; even unbounded memory and any deterministic anonymous protocol cannot recover \(n\), topology or bipartiteness without a mark or prior. Here symmetry, not memory, is the obstruction.

*Proof.* Records are functions of the accessible view; an isomorphism (or covering lifting) transports the architecture. Lifting produces identical executions on preimage vertices (Casteigts Prop. 5.1 proof; YK Lemma 5). \(\square\)

### Proposition 4 (memory lower bound for counting; write access trades capacity)
Fix a sequential embedded observer reading ticks along a homogeneous chain from a unique anchor/landmark to a target event, with finite internal state set \(Q\), \(|Q|=m\), deterministic update \(q_k=\delta(q_{k-1},\sigma)\) on constant unmarked local input \(\sigma\). If the architecture must output the exact tick count \(k\) for all \(1\le k\le N\), then \(q_1,\ldots,q_N\) are pairwise distinct; hence \(m\ge N\) and at least \(\lceil\log_2 N\rceil\) bits of retained state. Without a known bound \(N\), a finite-state observer cannot count exactly: the orbit enters a cycle of period \(p\le m\), so ticks \(k\) and \(k+p\) are indistinguishable.

If the observer has write access, each step may alter persistent marks; let \(r\) be the number of distinguishable readable mark configurations. The combined capacity is at most \(mr\). Unbounded exact counting then requires unbounded total capacity (internal \(\times\) external) or unbounded causal depth (G1 Theorem 6.3). Writing does not create information for free; it moves the record into a persistent substructure of the fabric.

*Qualification.* This is a finite-state sequential lower bound. An arbitrary readout map \(r_b\) on the full unbounded past can encode a count directly (G1 Theorem 6.1: capacity \(m\) bounds distinct record classes); that is unbounded record capacity, not a contradiction. \(\square\)

### Proposition 5 (reference/clock-rate bounds and frame width)
1. **No frame multiplicity in a chain.** If \(\preceq\) is a total order, every pair of events is comparable; any two chains inherit the same order and every projection is order-preserving and unique. No relative motion or frame disagreement is definable, and no clock calibration is fixed (Prop. 2). Independent reference frames require causal width \(\ge 2\) (incomparable chains) plus a synchronization/projection structure and common-future integration (G2 §4; G1 Theorem 4.4). Incomparable events whose order is reversed by two projections (Knuth–Bahreyni-type constructions) require explicit extra axioms; this is a structural precondition, not a derivation.
2. **Orientation.** An architecture reading only the symmetric comparability relation cannot distinguish \(\mathcal F\) from its order dual \(\mathcal F^{op}\): every protocol gives the same record. The observer's own integration \(O\subseteq\downarrow B\) supplies an \(O\)-relative arrow, but it does not orient disconnected or causally inaccessible regions. Malament-type reconstruction also assumes temporal orientation (G4 §2b, G3 §4.2).

### Proposition 6 (minimal bootstrapping package)
An embedded observer that maintains a non-trivial local reference frame (ordinal clock, persistent memory, landmark) across an unbounded observer history inside a homogeneous fabric must possess at least one of:
1. an initial persistent asymmetry in its accessible past (landmark, typed event, defect), or a supplied prior (size/scale/orientation) in \(P\);
2. write access \(W\) able to create and later read persistent asymmetries (marks as external memory).

If neither is present and the environment is homogeneous, no record can depend on unbounded elapsed length or global structure (Props. 3–5). If unbounded exact counting is required, total distinguishable record capacity or causal depth must grow without bound (Prop. 4; G1 Theorem 6.3). Moreover, marks created under (2) are **\(O\)-relative** reference substructures: they are recognized by the observer's own body and history, but by Prop. 1 they do not yield an absolute frame or break a global automorphism. Supplying an initial asymmetry is not "from nothing"; it is a seed. The bootstrapping circle is broken either by a seed or by endogenous persistent marking, and the latter is exactly generativity at observer scale (qualitative consequence, not a sufficiency claim).

## 3. What "intrinsic" can mean without an external observer

Extend G1 Definition 8 and G4 §1.3:

| Notion | Definition | Example |
|---|---|---|
| **Absolutely intrinsic** | Invariant under every label-preserving isomorphism of fabrics (all automorphisms) | "there are incomparable events"; "the fabric is finite"; "there are two causal components" |
| **\(O\)-relative intrinsic** | Invariant under automorphisms fixing the observer stage \(O,B,\mathcal A,\alpha\) | "event \(x\) is in my past"; "my clock tick is \(k\)"; "this is my mark" |
| **Architecture-relative** | Varies with \(\alpha\) while the fabric is fixed | "there are at most \(m\) record classes"; "the readout order is \(x\) then \(y\)"; "size \(n\) is known" |
| **Observer-invariant / class-uniform** | Uniformly recoverable by every \(\alpha\)-stage across a declared nondegenerate architecture class \(\mathscr A\) | "the accessed past is a chain of length \(k\)" on a class where every stage has a terminal marker |

**Proposition 7 (relations among the notions).**
1. If \(\alpha\) is isomorphism-invariant and \(P\) is \(\alpha\)-uniformly recoverable on a class \(\mathscr C\), then \(P\) is absolutely intrinsic on \(\mathscr C\) (G1 Prop. 3.3).
2. The converse fails: finiteness of a chain is absolutely intrinsic but not uniformly recoverable (Prop. 3, G1 Theorem 5.5).
3. **Non-vacuity condition.** If the declared class \(\mathscr A\) contains an architecture \(\alpha_0\) with constant record map (a single-event/blind interface), then the only properties uniformly recoverable across \(\mathscr A\) are those constant on the scenario class. *Proof:* all scenarios share the same \(\alpha_0\)-record. Thus "observer-invariant" is vacuous unless \(\mathscr A\) is nondegenerate (e.g. every stage has at least one accessible event and a nontrivial readout).
4. Architecture-relative facts become \(O\)-relative intrinsic once the architecture is fixed as a substructure; they are not absolute unless the architecture itself is uniquely structurally determined by the fabric.
5. Gauge/presentation invariance (isomorphism of descriptions, relabeling, state recoding) is a separate axis from observational equivalence: two distinct fabrics can be \(\alpha_0\)-equivalent without being gauge-equivalent (G4 Puzzle 1).

**Consequence: four defensible readings of "intrinsic" without an external observer.** (i) *Structural invariant:* invariant under all automorphisms of the entire possibility fabric — the closest to observer-independent, but in general not recoverable by any embedded bounded observer. (ii) *Internal invariant:* invariant under automorphisms fixing the observer's own constitutive substructure — the only kind an embedded observer can bootstrap, and always \(O\)-relative. (iii) *Class-uniform:* recoverable by every architecture in a stated nondegenerate class — an epistemic notion depending on the class. (iv) *Necessity:* true in every fabric of the class, regardless of recoverability — a logical/exclusion claim, not an observational achievement. Confusing (i), (ii), (iii) or (iv) is the central error the Wave-2 brief warns against; bootstrapped references are (ii), never (i).

## 4. Indistinguishable pairs at a glance

| Pair | Architecture / missing resource | Indistinguishable because | Consequence |
|---|---|---|---|
| finite chain vs infinite chain at \(b\) | any \(\alpha\) | same \(\downarrow b\) | finiteness not uniformly recoverable |
| \(Q_3\) vs \(H\) (8-vertex \(K_4\) 2-covers) | anonymous, known \(n=8\) | isomorphic universal covers/lifting | topology not recoverable; known size insufficient |
| \(C_3\) vs \(C_6\) | anonymous, no size prior | all views identical (universal cover) | cardinality/bipartiteness not recoverable |
| \(\mathcal F\) vs \(\mathcal F^{op}\) | comparability-only, no orientation | symmetric comparability relation | global time orientation not recoverable |
| \(D_k\) vs \(D_{k'}\) (diamond) | height-only clock | same height \(2\), different cardinality | duration scale not order-intrinsic |
| tick \(k\) vs \(k+m\) on unmarked chain | \(m\)-state finite reader | pigeonhole state recurrence | exact unbounded counting impossible without external marks/depth |

## 5. Relation to the Wave-2 brief and limits

- Theorems are resource-bounded and interface-indexed: they name \(m\), \(W\), prior \(P\), the accessible past, and the observation semantics, and match Redirect 2 (unbounded resources/encodings collapse geometry-from-computation necessity).
- Existence of events in the complete fabric, causal accessibility (\(\downarrow B\)), recordability under \(\alpha\), and \(O\)-relative intrinsicality are kept distinct throughout (Program Charter; G1).
- **Causal-poset vs network caveat.** Covering twins above live in the declared walk-unfolding network specialization. A bare acyclic causal poset has no nontrivial connected graph covers; there the global indistinguishability results are the horizon/extension pairs and finite/infinite view-equivalence, not graph coverings. This is exactly why the anonymous-network literature must be imported with its model hypotheses (port numbers, asynchronous message passing, known size, same algorithm at every node; YK §2, pp. 4–6).
- The finite-state counting bound assumes a sequential deterministic reader with constant unmarked input. It is not a lower bound over arbitrary readout maps on unbounded views; G1's capacity theorem covers that regime.
- No claim is made that the bootstrapping package is sufficient for generativity or that it induces geometric dimension/curvature. Quantum, contextual, and indefinite-order observers are not analysed; extending the definitions needs the possibility-fabric/configuration-local semantics of Wave 2.
- Primary sources read directly for this note: Yamashita–Kameda (1996, IEEE TPDS 7(1):69–89, PDF; locators above), Casteigts–Métivier–Robson (arXiv:2101.01409v2 §5.1–5.2, Props. 5.1/5.3/5.4, Thm. 5.5), Markopoulou (Commun. Math. Phys. 211:559–583 (2000), arXiv:gr-qc/9811053v2, \(Past(p)\) eq. (2), pp. 6, 11; internal descriptions are past-functor-relative). Boldi–Vigna (2002), Bartlett–Rudolph–Spekkens (2007) and the causal-set/SCM results are used as recorded in the Wave-1 ledgers (G2–G4); they were not independently re-read in full here. No novelty priority claim is made.

## 6. Open questions

1. A causal-fabric analogue of graph fibrations and the minimum base: morphisms of event structures/configurations with a lifting property preserving local readout; characterize the quotient visible to every embedded architecture.
2. Memory lower bounds over arbitrary local algorithms (not just finite-state sequential readers), including tradeoffs among \(m\), persistent mark capacity \(r\), and causal depth.
3. When can an observer create a mark that is persistent under all interactions yet not merely \(O\)-relative? Characterize fabrics where endogenous marking increases the absolute automorphism quotient versus only the \(O\)-relative one.
4. Do conflict/obstruction fabrics (possibility fabric with nonempty conflict) admit covering twins with no single actual history, and does the observer's local causal order still support Props. 1–6?
5. Quantum/indefinite-order reference frames and clocks: which of Props. 2, 4, 5 survive with superposed frames or no global definite past? (Compare G2 §7, G4 §6.)
