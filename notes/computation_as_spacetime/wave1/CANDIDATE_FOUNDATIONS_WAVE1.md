# CANDIDATE_FOUNDATIONS_WAVE1 — A Smallest Viable Framework for Computation as Extended Causal Fabric

*Wave 1 synthesis note. Inputs: `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` read in full; 18 wave-1 reports read (A1, A2, A3, A4, B2, B3, C1, C2, D1, D4, E1, E4, F4, G4, H4, I3, J1, J2). No new external literature search was run; literature attributions below are inherited from those reports, which state their own primary-source locations. No other file was modified; no commit.*

---

## 0. Orientation record

1. **Conceptual question (`DIRECTION.md`).** What must a causal fabric possess for coherent, extended, generative computation to exist in it? Conversely, given local computational relationships, which global structures are compatible and which are inevitable?
2. **Alternative formulations held open.** Order-first (causal set / poset, A1, D1, E4); compatibility-first (family of admissible histories, J1); rewriting/process-first (states + rules + occurrence semantics, A4, F4); composition-first (trace monoid, SMC, causal categories, bigraphs, J2); value-constraint networks (tensors, matroids, sheaves, C1, C2). Assumption: classical, definite, acyclic event structure unless a boundary is flagged; no supplied clock, foliation, metric, dimension, lattice or topology.
3. **Advance / boundary / failure.** Advance: one layered carrier in which order-first, compatibility-first and process-first structures embed, with the minimal axioms and the derived/assumed split explicit. Boundary: exact places where the carrier cannot decide generativity, orientation, geometry or identity without extra axioms. Failure: a framework that cannot represent disjunctive causation or ternary conflict, or that silently installs a poset order, a binary conflict relation, a clock or a metric.
4. **Avoiding proxy progress.** No theorem, example or probe counts are treated as progress. The test is only whether the carrier makes the loads on generativity, geometry and observer-relative identifiability precise and non-vacuous.
5. **Unresolved.** Generativity predicate (G1), orientation (G2), geometry (G3), resource bounds (G4), object/observer canonicity (G5), quantum/probabilistic lift (G6), obstruction theory with conflict (G7). Verdict in §7: a shared layered carrier is warranted; a single primitive ontology is not.

---

## 1. Primitives: the smallest carrier

**D1 (Possibility fabric).** A possibility fabric is $\mathcal P=(E,\mathcal C,\ell)$ where $E$ is a set of **event occurrence tokens** (not action types); $\mathcal C\subseteq\mathcal P(E)$ is a nonempty family of **admissible histories** with $\varnothing\in\mathcal C$ and downward closure ($C\in\mathcal C, D\subseteq C \Rightarrow D\in\mathcal C$); and $\ell$ is optional finite local data (D2). This is the hereditary configuration structure of J1 (§2.1) / van Glabbeek–Plotkin; the dependence is on occurrences, not labels (A3 §2.1; A2 §1.5).

**D2 (Finite local interface).** $\ell(e)=(I_e,O_e,\rho_e)$: finite disjoint input/output port sets and a local relation $\rho_e\subseteq \prod_{p\in I_e}V_p \to \prod_{q\in O_e}V_q$; or, more weakly, a finite enabling scope $X_e\subseteq E$ and local constraint $R_{X_e,e}$ on the finitely many enabling events (A1 Def. 3.1; F4 Def. 6). Interfaces are point-to-point and the induced event graph acyclic.

**D3 (Actual history fabric).** A chosen maximal $C\in\mathcal C$ (or designated actual configuration) with restricted order and labels. Events outside $C$ are *alternative* events, not destroyed events. A single actual history cannot represent conflict; a possibility fabric can (A1 §3.3).

**D4 (Occurrence, compatibility, conflict).** $e$ occurs iff $\{e\}\in\mathcal C$. $e\sim f$ iff some $C\ni e,f$. Conflict $e\#f$ iff no $C$ contains both (irreflexive, symmetric). No conflict relation is assumed binary or hereditary in general.

**D5 (Forcing order; derived causal order).**
$$e\sqsubseteq f \iff \forall C\in\mathcal C\ (f\in C\Rightarrow e\in C).$$
This is a preorder; $e\equiv f$ iff $e\sqsubseteq f\sqsubseteq e$; $\le$ is the induced partial order on $E/{\equiv}$ (J1 Lemma 3.1). Read "necessitation," not automatically production.

**D6 (Configuration-local enabling order).** For $C\in\mathcal C$ and $e\in C$, define
$$d\prec_C e \iff \forall C'\in\mathcal C\ \bigl(C'\subseteq C,\ e\in C' \Rightarrow d\in C'\bigr).$$
This local order is the event-structure causal dependency inside $C$ (Winskel stable/config-local order; A1 §3.2; B3 §2.5). It is *not* the restriction of one global order when causes are disjunctive.

**D7 (Intervention).** $\mathcal I$ is a family of clamping/removal operations on local constraints or on the configuration family (restrict to assignments of a chosen interface / cut a port / pin a local rule). Candidate interventionist dependence $e\rightsquigarrow f$: some intervention at $e$ changes the admissible extensions of $f$ while every intervention at $f$ leaves $e$ invariant (sketch; J1 Def. 2.7; D4 §1). Not axiomatized here.

**D8 (Composition).**
- Parallel: $\mathcal P_0\parallel\mathcal P_1$: disjoint union of events, $\mathcal C=\{(C_0\cup C_1): C_i\in\mathcal C_i\}$.
- Gluing along a finite interface $S$: identify interface events, take $\mathcal C$ as the hereditary closure of unions $C_0\cup C_1$ whose restrictions to $S$ agree.
- Hiding/restriction: project configurations to a subset and close downward.
These are partial operations; gluing may be empty (A1 §3.1; A2 §2.1; J2 §2).

**D9 (Observer).** An embedded observer is a substructure $O\subseteq E$ (typically a chain or finite subfabric). Accessible past $A^-(O)=\bigcup_{o\in O}\{z:z\le o\}$; the **view** is the isomorphism class of the labelled induced subhistory on $A^-(O)\cap C$. This is access, not deletion (A1 §4.1; G4 §1.2; D4 §2.3).

**D10 (Observation-indexed equivalence).** $\mathrm{Obs}:\mathsf{Fab}\to\mathsf{Obs}$; $F\equiv_{\mathrm{Obs}}F'$ iff $\mathrm{Obs}(F)=\mathrm{Obs}(F')$; a geometry functional $G$ is recoverable iff $\ker\mathrm{Obs}\subseteq\ker G$ (H4 Prop. 1). Cases: boundary I/O, traces, pomsets, hhp-bisimulation, views/universal covers, observational vs interventional SCM.

**D11 (Time).** Intrinsic temporal structure = $\le$ and the configuration-local $\prec_C$; a **presentation time** is a linear extension $L$ of $\le$ or a strictly order-preserving slicing $t:E\to T$ with antichain fibers (A1 Prop. 2.2; E4 §2; E1 Lemmas 1–2). Duration is not supplied: a graded fabric's rank is intrinsic (E1 Prop.), otherwise chain length/volume require additional structure (D1, D4).

**D12 (Space).** Interaction graph $H(F)$: edges are cover relations of $\le$ plus conflict pairs (B3 §1.2). Spatial separation is absence of causal relation and of connecting constraint. No metric or dimension is derived; operational distance requires declared costs, and has a min/max asymmetry (signalling distance = min over paths; duration = max over chains; D4 §1.2, §3).

**D13 (Information).** A distinction between histories $C,C'$ on a region $X$ is *present* if they differ there, *accessible* if some admissible extension/intervention separates them, *recoverable from observer $O$* if a decoding from $O$'s view determines it (B2 §2.4). History preservation in the complete fabric is definitional; it is not injectivity, reversibility, conservation or recoverability.

**D14 (Object).** Candidates: causal-convex substructure; strong module (uniform relation to outside; canonical modular decomposition tree for finite fabrics); persistent schema under extension with embeddings agreeing on overlaps modulo hhp/folding. None is canonical without extra conditions (B2 §§2.5, 4; B3 §2).

---

## 2. Axioms: what is constitutive, what is candidate

**Core (constitutive of the carrier).**
- **A0.** $(E,\mathcal C)$ rooted, hereditary, nonempty; events are occurrence tokens.
- **A1 (finite justification).** Every occurring event is secured by finitely many predecessors and has finite causal past (or at least finite intervals). Distinguish: local finiteness $\not\Rightarrow$ past-finiteness $\not\Rightarrow$ bounded valency (A1 §2.2; A2 §1.1).
- **A2 (finite local interface).** Each event carries a finite interface/local constraint scoped on finitely many predecessors; acyclic directed dependency (D2). Rationale: finite local explanation, not a global relation.

**Candidate criteria (necessary filters, not proven necessary/sufficient).**
- **A3 (higher-order coherence).** $\mathcal C$ is given by explicit local constraints of arity $\ge 2$, closed under directed/consistent unions; pairwise consistency alone is insufficient (J1 Prop. 3.5; A3 §3.2). $\alpha$-acyclicity of the scope hypergraph is sufficient for pairwise-to-global, not necessary for a given fabric.
- **A4 (unbounded extension).** Every finite $C\in\mathcal C$ is properly contained in some $C'\in\mathcal C$. Necessary for open-ended computation; satisfied by antichains, cycling and noise (A1 §3.6).
- **A5 (compositional presentation).** The fabric arises from finite local fabrics by parallel composition, finite-interface gluing and hiding (D8); uniform finite rule description across events.
- **A6 (interventional/interface access).** Only when causal direction, mechanism or observer claims are at issue: an intervention family $\mathcal I$ and an observer substructure $O$ are declared (D7, D9).

**Scope flags (to be carried into every claim).** Supplied vs derived vs intrinsic vs necessary vs emergent vs representation-invariant. In this carrier: $\mathcal C,\ell,\mathcal I,O$ are supplied; occurrence/conflict/compatibility/forcing/$\prec_C$/access/linear-extension space are derived; no metric, dimension, global time or canonical decomposition is intrinsic without extra axioms.

---

## 3. Derived results (imported, with sources)

- **T1 (unique past-closed causal order).** If $\le'$ is a partial order on occurring events extending $\sqsubseteq$ such that every $C\in\mathcal C$ is a lower set, then $\le'=\sqsubseteq$ on $E/{\equiv}$ (J1 Theorem 3.3, immediate proof). Hence *a* causal partial order is canonical whenever histories are past-closed; its reading is necessitation, conflation with production remains.
- **T2 (order is computationally empty).** Every finite poset is realized by a finite acyclic deterministic interface fabric (A1 Prop. 3.7; cf. NPW elementary event structures). So no order-theoretic predicate distinguishes computational from arbitrary causal orders; extra structure (uniform finite description, interfaces, generativity) does the work.
- **T3 (no intrinsic total time).** For finite posets, $x\le y$ iff $x$ precedes $y$ in every linear extension; incomparable pairs can be ordered either way (A1 Prop. 2.2; E4 Lemma 2; Lamport). A single total order or slicing is a presentation. Slice-Markov dynamics requires a graded, cover-preserving fabric; non-graded fabrics admit temporal foliations but need memory/history state (E1 §3).
- **T4 (coherence obstructions).** Pairwise consistency does not imply joint consistency: ternary conflict $\mathcal C=\mathcal P(\{a,b,c\})\setminus\{\{a,b,c\}\}$ has trivial forcing and empty conflict yet no (poset+binary conflict) recovers it (J1 Prop. 3.5; vGP Ex. 19); cyclic parity has no global section; $K_4$ 3-coloring is locally consistent and globally not (F4 §6; A3 §3.2). General value constraints: acyclicity/join-tree is exactly the uniform pairwise-to-global condition (BFM 1983, via A3/C1/F4); non-polyhedral entropy region ($n\ge 4$) (C2 §1).
- **T5 (recoverability kernel).** Geometry is recoverable from an observation semantics iff $\ker\mathrm{Obs}\subseteq\ker G$; sharp iff fibres are gauge classes (H4 Prop. 1). Witnesses: 4-input AND chain vs balanced tree (same boundary function, different depth/width); relay subdivision (same boundary I/O, hidden depth); $a\parallel b$ vs $ab+ba$ (same traces, concurrency differs); $C_3$ vs $C_6$ (same anonymous views/fibration base, different size/girth/bipartiteness); chain vs fork (Markov equivalent, interventionally distinct).
- **T6 (decomposition).** Parallel components are the connected components of $H(F)$ (covers + conflict); unique finest parallel decomposition (B3 Prop. 1). Behavioural prime decomposition is unique only for strong bisimulation on finite process terms (Milner–Moller Thm. 2.4); fails for failures/traces, for infinite processes ($a^*=a\parallel a^*$), and bisimulation conflates $a.a$ with $a\parallel a$ (B3 §3). Modules: canonical strong-module tree for finite fabrics; intermediate convex partitions non-unique (B3 §2; B2 §4).
- **T7 (finite-state obstruction).** A finite configuration space forces every deterministic run eventually periodic; open-ended generativity requires unbounded state/occurrence structure (A4 Prop. 3). Necessary, not sufficient: P/T nets have unbounded state and decidable reachability; inhibitor arcs/pattern tests give universality (A4 §4.4).
- **T8 (finite local-resource boundary).** Finite local-state components with handshake synchronization realize exactly trace-closed regular behaviors, a class not closed under Kleene star; purely local updates are strictly weaker (Zielonka Thm. 4.5, Thm. 5.4, §3, via A3/A2). Iteration/accumulation can force state growth: a resource cost of generativity.
- **T9 (unbounded reflective accumulation).** Finite stages $C_{n+1}=C_n\cup\{d_n,I_n\}$ (description + interpreter of $C_n$) give unbounded reflection depth with every stage finite and no global clock (I3 Construction D). Total semantic self-closure is impossible under effective representability (Turing diagonal, Gödel, Tarski, Löb; I3 §4), while syntactic self-reference (Kleene) is available.
- **T10 (geometry boundary).** Order determines conformal geometry only under continuum FPD hypotheses (HKMM/Malament; D1, D4); scale/volume/duration require a further measure; causal-set order+number is statistical, ensemble-level, with open Hauptvermutung and generic non-manifoldlike KR posets; no Lorentz-equivariant finite-valency graph on Poisson sprinklings (BHS; D1, A4 §4.5); finite $K$-sample order statistics fail to identify geometry (Müller, D4 §4.2).

---

## 4. Tests against reported counterexamples

**T1-test: ternary conflict (J1 Prop. 3.5; vGP Ex. 19).**
$\mathcal C=\{\varnothing,\{a\},\{b\},\{c\},\{a,b\},\{a,c\},\{b,c\}\}$ on three events. Carrier represents it exactly. Forcing: for each $e\ne f$, $\{f\}\in\mathcal C$ lacks $e$, so $\sqsubseteq$ is discrete; conflict is empty; yet $\{a,b,c\}\notin\mathcal C$. Any framework taking (poset $\le$, binary conflict $\#$) as primitive fails: the only conflict-free left-closed family compatible with the derived data is $\mathcal P(E)$. **Failure point / extra assumption:** pairwise and binary data are insufficient; A3 must retain the full $k$-ary configuration family or explicit 3-ary constraint. Carrier survives only because $\mathcal C$ itself is primitive.

**T2-test: disjunctive causation (A1 Prop. 3.10; B3 §2.5; de Visme–Winskel).**
$E=\{0,1,2\}$, $0\#1$, enablings $\{0\}\vdash 2$, $\{1\}\vdash 2$; configurations $\{\varnothing,\{0\},\{1\},\{0,2\},\{1,2\}\}$. Carrier represents it. But forcing gives $0\not\sqsubseteq 2$ (the configuration $\{1,2\}$ omits $0$) and $1\not\sqsubseteq 2$; derived global order is discrete. Configuration-local order gives $0\prec_{\{0,2\}}2$ and $1\prec_{\{1,2\}}2$. **Failure point:** the framework cannot yield *one* causal order expressing this dependence; "the causal order" must be either configuration-indexed (D6) or replaced by an equivalence class of histories (de Visme–Winskel). Prime event structures, posets and causal sets all fail here. Extra assumption if a global poset is demanded: restrict to conjunctive (unique-cause) fabrics.

**T3-test: confluence $\ne$ causal invariance (A4 §5.1; E4 N5).**
Rules $a\to b$, $b\to c$, $a\to c$ from $a$: every derivation ends at $c$ (confluent), but direct derivation has one event and indirect has two; causal histories differ. Rules $a\to b$, $a\to c$: causal graphs are isomorphic one-vertex histories, terminal labels differ. **Carrier behaviour:** occurrence-token histories $C$ distinguish the first pair (different event sets), so a single fabric's history family cannot be recovered from terminal state. In the second, distinctness is carried by $\ell$ (terminal value labels); if labels are dropped, $\mathrm{Obs}$ (order only) identifies them and T5 says no geometry is recoverable. **Lesson / extra assumption:** "same computation" must declare whether labels/terminals or only causal graphs are observed; generativity must be history-sensitive, and labels are part of the fabric only by stipulation.

**T4-test: antichain, pure duplication, period-2 cycling (A1 §3.6; A4 Table; I3 §2).**
Infinite antichain: A0–A2, A4 hold; forcing/conflict/$\prec_C$ all trivial; no interactions. Duplication $x\to x_1x_2$: unique infinite binary causal tree; locally finite, finite pasts, immediate degree 3, unbounded width; A0–A2, A4, A5 hold; yet no persistent role, memory or module (pure proliferation). Cycle $x\to y$, $y\to x$: infinite causal chain on occurrence tokens, finite pasts, finite state space; A0–A2, A4 hold; persistent without accumulation. **Failure point:** the carrier plus A0–A5 admits all three, so it is an *admissible universe*, not a definition of coherent generative computation. Extra assumption needed: a designated structural predicate — unbounded classes of designated modules / unbounded reflection depth (I3 W3–W4), or unbounded distinguishable causal depth (D4 $T_{\mathrm{op}}$) — and even these are representation-relative and do not exclude all degenerate cases.

**T5-test: covering twins and XOR cycle (D4 §3.4; G4 Puzzle 1; H4 §3.4; F4 §2.3).**
Cycles $C_3$, $C_6$ with consistent port labels have identical rooted universal covers; the observation map view gives $C_3\equiv_{\mathrm{view}}C_6$ while $|V|$, diameter, girth, bipartiteness differ: T5 confirms geometry is not recoverable, exactly and at unbounded rounds. XOR cycle $x_i\oplus x_{i+1}=b_i$ with $\bigoplus b_i=0$: $\Gamma$ has two sections; forcing trivial; every coordinate determines every other (determinacy closure); the same $\mathcal C$ is realized by a common cause, a chain, or a fork, and the syntactic cycle cannot be a causal cycle (antisymmetry). **Failure point / extra assumption:** orientation is not derived from compatibility; A6 (interventions) or an assumed production asymmetry is required (Markov equivalence; Hauser–Bühlmann Thm. 3/10).

Summary: the carrier passes Tests 1, 3, 5 by representing them; it partially passes Test 2 only by demoting "the causal order" to configuration-local data; it fails Test 4 as a criterion of generativity and fails Test 5 for any orientation claim. Each failure identifies exactly one extra axiom (A3 full k-ary/closure; configuration-local order or conjunctivity; history/label-sensitive equivalence; designated-module or resource predicate; intervention/arrow).

---

## 5. Comparison with alternative frameworks in the reports

| Framework | Primitive object | What it derives well | Where it fails / what it must assume | Relation to the carrier |
|---|---|---|---|---|
| **Order-first causal set** (A1, D1, E4; Surya, Malament, Zeeman, Rideout–Walden) | events + acyclic transitive locally finite relation | precedence, conformal geometry under FPD continuum assumptions, causal diamonds, linear-extension space | no conflict/branching; no alternatives in one object; generic posets non-manifoldlike; no intrinsic scale/volume; $1+1$ non-rigid; BHS finite-valency no-go | special case $\mathcal C=$ downsets of a poset with no conflict; carrier's forcing theorem recovers the poset under past-closure; carrier is strictly more expressive and loses "one primitive order" |
| **Rewriting/process-first (DPO, event structures, occurrence nets)** (A4, A1, F4, A2) | states (hypergraphs) + finite rules; occurrences; asymmetric conflict; event structures | event provenance, read/write vs overlap dependence, finite pasts from finite interfaces, local Church–Rosser, process up to switch equivalence, universality thresholds | confluence $\ne$ causal invariance; branching needs unfolding; finite local syntax may lack finite coherence (Squier FDT/left-FP3 no-go); bounded degree neither necessary nor sufficient for universality; hidden central seed; no geometry | supplies a *generation mechanism* for $\mathcal C$ and A5; carrier's D5/D6 are its forcing/local orders; carrier lacks its rule-level provenance unless $\ell$ encodes interfaces |
| **Composition-first algebra** (J2; traces, SMC, caucats, operads, bigraphs) | composition ($\circ,\otimes$), independence, substitutions; diagrams | precedence graph from non-commutation; parallel factorization; bigraph place/link locality; operational distinguishability and no-signaling (caucat Thm. 17); foliation-independent local states | each needs extra axioms (independence relation, terminal unit, partial tensor, acyclicity/transitivity; caucat precedence not transitive); SMC coherence is 4D isotopy not 2D geometry; operads quotient tree histories; compact/dagger/traced structure destroys acyclicity; process matrices admit no definite order | alternative *presentation* of D8 and of the composition laws; its derived notions (partial order, factorization, distinguishability) coincide with D5, D12, D13 only under matching axioms; no conflict family |
| **Value-constraint / tensor network** (C1, C2, A3, F4) | sites + local relations/tensors; no events or direction | global sections/contraction, separator-rank obstructions, acyclicity criterion, sheaf $H^1$, non-polyhedral entropy region, asymptotic spectra | supplied port factorization; symmetric, no orientation or occurrence identity; $H^1$ sufficient not necessary; contraction hardness; entropy region not finitely axiomatizable; no metric | supplies the local-to-global obstruction theory for A3; its sections are value assignments, not history families; the carrier's $\mathcal C$ plays the role of the feasible set with event tokens instead of port values |

**Reading.** These are not rival answers to the same question; they are incomparable primitive carriers with different derived invariants. Order-first is strongest on continuum geometry; rewriting is strongest on provenance; composition-first is strongest on parallel/tensor structure and no-signaling; tensors are strongest on quantitative compatibility obstructions. None derives the others' primitive without extra axioms (A1/Parsons-style: order-first cannot express conflict; rewriting cannot derive geometry; composition algebra needs the DAG/signature; tensors lack events).

---

## 6. Open gaps

- **G1 Generativity.** No representation-invariant predicate excludes antichains, pure duplication, period-2 cycling and noise while admitting genuine cumulative construction. W3–W4 (designated module classes / reflection depth) and unbounded $T_{\mathrm{op}}$ are candidates, both representation-relative; finite $E$ cannot support unbounded histories; unbounded state necessary, not sufficient (T7).
- **G2 Orientation.** Compatibility is symmetric; direction requires interventions, irreversible production, free choice or an arrow (J1 §4.2; Markov equivalence; process matrices). How intervention semantics interacts with D5 and with hidden preconditions (global precondition $p$ forces $p$ before all events — necessitation vs cause) is unresolved.
- **G3 Geometry.** No discrete Malament theorem; order+number is statistical and ensemble-level; scale/volume/duration are extra; no Lorentz-equivariant finite-valency graph; finite-sample order statistics do not identify geometry; what computational generativity constrains about geometry is open.
- **G4 Resources.** Bounded local state/arity does not exclude a centralized seed; finite local resources $\Rightarrow$ trace-closed regular not closed under star; infinite state needed for open-endedness; FLP boundary for fault-tolerant coordination; unknown whether resource bounds force distributed structure.
- **G5 Identity and observers.** Canonicity of objects only for strong modules (finite) and hhp-foldings (undirected/prime finite event structures; fails for flow structures and infinite processes); no formal architecture class as substructures with resource costs; generic rigidity vs reusable equivalent roles tension.
- **G6 Quantum/probabilistic lift.** Distinguishability is primitive (D4); composition of local operational models can be causally nonseparable (process matrices; classical limit separable); the carrier is classical-definite-order and does not encode amplitudes, probability or no-cloning.
- **G7 Obstruction theory with conflict.** Order-typed fabrics have only cycle obstructions and at most one glue; with conflict the configuration domain is coherent, not a lattice; sheaf cohomology is not complete; non-polyhedral entropy region. Right obstruction theory for branching fabrics is open.
- **G8 Formalization.** Load-bearing core for Lean: T1 (forcing uniqueness), T4 (ternary conflict/parity), T5 (kernel criterion), T7 finite-state obstruction, T9 finite-stage construction; Squier's theorem and BHS are large external developments.

---

## 7. Verdict: is a single framework warranted yet?

**No single primitive framework is warranted.** Four reasons from the tests: (i) ternary conflict and disjunctive causation force the configuration family $\mathcal C$ to be primitive, not a poset plus binary conflict; (ii) order-first causal sets, rewriting, composition algebras and tensor networks have mutually irreducible primitives and each has invariants the others cannot state (conformal geometry; provenance/finite interface; no-signaling/parallel factorization; rank/entropy obstructions); (iii) generativity (G1) and forced geometry (G3) are not delivered by any carrier without extra, partly competing, axioms; (iv) the central negative results (T2, T4, T5, T7, T10) are *framework-relative* and are best stated relative to an explicit carrier and observation semantics, not as facts about "the" fabric.

**A single layered carrier is warranted now.** The tuple
$$\mathfrak F=(E,\mathcal C,\ell,\mathcal I,O,\mathrm{Obs})$$
with D1–D14, core A0–A2, candidate A3–A6, and the status flags is a common denominator into which order-first fabrics, event structures, configuration structures, trace/pomset presentations and finite constraint networks embed; it states the derived results T1–T10 once, and it forces every necessity claim to quantify over an explicit class of admissible fabrics and an observation semantics. Recommended next steps: (1) prove embeddings of each wave-1 framework into $\mathfrak F$ and state which invariants are preserved/fibre-lost; (2) test candidate generativity predicates (designated module classes, reflection depth, operational depth) against the counterexample battery of §4; (3) formalize the core (T1, T4, T5, T7, T9) in Lean; (4) keep at least three alternative-formulation lanes alive until a generativity predicate and a discrete geometry interface are settled.

---

## 8. Sources

Wave-1 reports read in full or substantially: A1 (posets/events), A2 (nets/categories), A3 (traces/relations), A4 (rewriting), B2 (identity), B3 (decomposition), C1 (tensors), C2 (matroids/entropy), D1 (order to metric), D4 (operational metrics), E1 (foliations), E4 (time as presentation), F4 (direct local fabrics), G4 (observer invariance), H4 (non-identifiability), I3 (unbounded accumulation), J1 (compatibility-first causality), J2 (algebra of composition). Governing documents: `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`. Primary bibliographic locations are those recorded in the individual reports; no independent new web search was run for this note.
