# Process, Epistemic, Operational, Game and Observer-Relative Foundations for Computational Spacetime

**Lane:** `process_epistemic_operational` — NSTC inaugural fresh-approach memo  
**Date:** 2026-12-27  
**Scope discipline:** Prepared from `NECESSARY_SPACETIME_PROGRAM.md` alone. Per the lane instruction, I did not read `manuscript_necessary_spacetime.md`, prior lane notes, or inherited artifacts. Prior art was checked externally with web search, primary-source fetches, and source checks.  
**Labeling:** **[Established]** = literature result (with citation and caveats); **[Standard witness]** = textbook-level small construction independently reconstructed and verified here; **[New formulation]** = proposed definitions/schema for this program; **[Speculation]** = analogy or exploratory direction, not a result.

---

## 0. Thesis and summary

The five frameworks in this lane converge on one structural lesson:

> **Behavior is always behavior relative to an observer/test class and a notion of local commitment; a spacetime recovered from behavior is therefore never observer-independent unless one proves invariance across all declared observer classes and all admissible realizations.**

Process algebras and operational semantics supply the vocabulary of **events, actions, transitions, parallel composition, causality, and conflict**. Epistemic/distributed knowledge logic supplies **observer-relative indistinguishability and knowledge**. Game semantics supplies a general way to make **who chooses when** explicit through strategies. Non-interleaving operational models (event structures, Mazurkiewicz traces, Petri nets) supply a clock-free **causal partial order**. But each framework hides assumptions that can silently manufacture a global time, a global observer, or a spatial topology. Separating those assumptions is the main work of this memo.

The concrete proposal is:

1. Take a **distributed prime event structure** `(E, ≤, #, owner, λ)` as a clock-free realization. A **run** is a maximal configuration plus a linear extension (a schedule), not a physical global clock.
2. Add a **local commitment order** `<_p` on each process's irreversible events. The union of causal edges and local orders must be acyclic; it need not be total. Its linear extensions are the possible global commitment schedules.
3. Define observational equivalence **relative to an observer/test family** `𝒪`: `R ≡_𝒪 R'` iff every `O ∈ 𝒪` has the same outcome set on `R` and `R'`. Trace/may, failures, readiness, bisimulation, game/strategy, and epistemic equivalences become instances—with different discriminating power.
4. Define observer knowledge from local histories `h_o` and indistinguishability `~_o`; define an **endogenous clock** as a strictly monotone function of an agent's local history, with no cross-agent comparisons unless a synchronization structure is explicitly added.
5. Refuse to claim a unique "observational equivalence" or an intrinsic global order. State exactly which properties survive under which observer/test class and which synchronization/communication assumptions.

Four small results anchor the memo:

- **Precommitment vs delayed choice:** `P = a.b + a.c` and `Q = a.(b+c)` have identical traces and are may-equivalent, are not strongly bisimilar, and are separated by failures/refusal tests and the De Nicola–Hennessy must condition. Thus timing of local choice is invisible to trace/may semantics but visible to richer observers.
- **Concurrency vs sequential choice:** the parallel composition `a ∥ b` and the nondeterministic sequential choice `a.b + b.a` induce the **same action-labelled interleaving LTS** and the **same prefix-closed trace language** `{ε, a, b, ab, ba}` (completed traces `{ab, ba}`), hence are strongly bisimilar in interleaving semantics, although their event structures differ (independence vs conflict + causal dependency). Action-labelled interleaving semantics cannot recover concurrency from behavior.
- **Local order multiplicity:** a finite poset with two concurrent events has two linear extensions; distinct event structures can share the same labelled linearization language. The intersection of all linear extensions recovers the partial order only when event identity is tracked across all extensions.
- **Observer knowledge and clocks:** in the finite 3-world S5 model given below, everyone knows `p` but everyone does not know that everyone knows `p`; common knowledge fails. Scalar Lamport clocks order concurrent events spuriously; vector clocks detect concurrency but require one component per process in the worst case. Halpern–Moses show that unreliable or unbounded-delay communication cannot create common knowledge; a known delivery bound or global clock is an extra epistemic resource.

---

## 1. What question are these frameworks being asked to answer?

The program asks what causal, informational, and geometric organization is forced by computation under explicit physical constraints. From the perspective of this lane, any foundational framework must answer three questions separately:

- **Q1 (Realization).** What is the mathematical object that represents a computation? A labelled transition system? A term in a process algebra? A Petri net? A prime event structure? A bigraph? A set of runs with local states?
- **Q2 (Observation).** What can an observer or test see, and what counts as an outcome? Completed traces? Refusals? Branching observations? Interactive strategies? Local histories and knowledge formulas?
- **Q3 (Time).** Is there a primitive total order or clock? If not, what replaces it: local program order, send→receive edges, configurations, causal partial order, local counters, vector timestamps, synchronization rounds?

A framework that answers Q2 with a global observer, or Q3 with a global clock, can derive a spacetime only relative to those augmentations. "Necessary" claims must then be of the form: *if* a realization satisfies assumptions `A` and *if* observers belong to class `𝒪`, then property `Φ` holds in every realization indistinguishable to those observers. Conversely, every counterexample that removes an assumption is a boundary on necessity.

Three further distinctions are used throughout:

- **Causal order** (`≤`, send→receive, program order) vs **schedule order** (a chosen linear extension, often arbitrary for concurrent events) vs **clock reading** (a numerical representation of local or synchronized progress).
- **Event occurrence** (a specific occurrence with identity) vs **action label** (an observable type such as `a` or `b`). Most interleaving equivalences forget event identity; this is exactly what hides concurrency in many examples.
- **Internal nondeterminism** (choice resolved by the system, e.g. CCS `+` after the same prefix) vs **external choice** (choice offered to the environment, CSP `□`). Which one a calculus uses determines what "may" and "must" mean.

---

## 2. Critical prior-art map

### 2.1 Process algebras

**Established core.**

- **CCS**: Milner, *A Calculus of Communicating Systems*, LNCS 92, Springer, 1980; Milner, *Communication and Concurrency*, Prentice Hall, 1989. Actions, parallel composition, restriction, relabelling, recursion; strong and weak bisimulation; internal silent action `τ`. [Established]
- **CSP**: Hoare, "Communicating sequential processes", *CACM* 21(8):666–677, 1978; *Communicating Sequential Processes*, Prentice Hall, 1985. Traces, failures/refusals, external vs internal choice, synchronization on shared actions. [Established]
- **ACP**: Baeten and Weijland, *Process Algebra*, Cambridge Tracts in Theoretical Computer Science 18, CUP, 1990 (with the earlier Bergstra–Klop line of work). Algebraic axioms for communication and encapsulation. [Established]
- **π-calculus**: Milner, Parrow and Walker, "A Calculus of Mobile Processes, I", *Information and Computation* 100(1):1–40, 1992, DOI `10.1016/0890-5401(92)90008-4`; Part II, pp. 41–77. Channels/names can themselves be communicated; dynamic communication topology; mobility. [Established]
- **Mobile ambients**: Cardelli and Gordon, "Mobile Ambients", *Theoretical Computer Science* 240(1):177–213, 2000, DOI `10.1016/S0304-3975(99)00231-5`. Hierarchical locations, boundaries, `in`/`out`/`open` moves. [Established]
- **Bigraphs**: Milner, "Bigraphical reactive systems: basic theory", UCAM-CL-TR-523, University of Cambridge, September 2001, 87 pp.; Milner, *The Space and Motion of Communicating Agents*, CUP, 2009. A bigraph consists of a **place graph** (nesting/containment: "where things are") and a **link graph** (connections: "who communicates with whom") over the same nodes; bigraphical reactive systems add reaction rules that move agents and change connectivity. [Established]

**What process algebra contributes to this program.**

- Compositional descriptions of interacting systems.
- A mature family of behavioural equivalences (trace, failures, bisimulation, testing) and congruence/refinement questions.
- Explicit treatment of mobility and names, which is essential if the architecture itself may vary.
- Bigraphs are the clearest process-algebraic attempt to represent *space* (containment) and *connectivity* (linking) independently.
- Abramsky's "Observation equivalence as a testing equivalence", *TCS* 53(2–3):225–241, 1987, DOI `10.1016/0304-3975(87)90065-X`, directly unifies observational equivalence with testing by observers. [Established]

**Hidden assumptions and limitations relevant to spacetime.**

1. **Interleaving semantics.** Standard CCS/CSP/π-calculus operational semantics are interleaving: a global configuration is a term (or tuple of local states), and a transition is one atomic action or synchronization. This makes `a ∥ b` and `a.b + b.a` indistinguishable when only action-labelled transition structure matters (see T2). It also makes "when a choice is committed" partly invisible (see T1).
2. **Term structure is a chosen syntax, not derived geometry.** Parallel composition is associative/commutative modulo structural congruence; no metric or neighbourhood structure is present. Bigraphs and ambients add spatial structure, but as an explicitly chosen syntax (place graph/nesting), not as a consequence of computational necessity.
3. **Reaction is usually a global rewrite step.** Bigraphical reaction and ambient reduction define a transition relation on whole configurations. A sequence of rewrites is still a global abstract time unless one localizes steps, adds event structure, or restricts observations. Matching/reaction rules can also hide computation and coordination costs.
4. **Fixed process set and names.** Vector-clock arguments and many verification results assume a fixed finite set of processes/channels. π-calculus/ambients/bigraphs allow dynamic creation and scoping, which complicates any fixed-dimension clock or finite-observer analysis.
5. **Atomic actions.** Actions are treated as indivisible and instantaneous. Non-atomic commitments require refinement; linearizability and action refinement are separate theories.

### 2.2 Operational semantics and non-interleaving concurrency

**Established core.**

- **Structural operational semantics (SOS)**: Plotkin, "A structural approach to operational semantics", DAIMI FN-19, Aarhus University, 1981; reprinted in *Journal of Logic and Algebraic Programming* 60–61:17–139, 2004, DOI `10.1016/j.jlap.2004.05.001`. Inference rules on syntax generate labelled transition systems; the meta-level is a global set of states/terms. [Established]
- **Labelled transition systems (LTS)**: states, action labels, transition relation; traces, completed traces, failures, readiness, simulations, bisimulations. The linear-time/branching-time spectrum is classified by van Glabbeek, "The linear time—branching time spectrum I: The semantics of concrete, sequential processes", in *Handbook of Process Algebra*, Elsevier, 2001, pp. 3–99, DOI `10.1016/B978-044482830-9/50019-9`; a uniform modern treatment with exact definitions is de Frutos Escrig, Gregorio Rodríguez, Palomino and Romero Hernández, "Unifying the linear time-branching time spectrum of strong process semantics", *Logical Methods in Computer Science* 9(2:11):1–74, 2013, DOI `10.2168/LMCS-9(2:11)2013`. [Established]
- **Hennessy–Milner logic (HML)** and bisimulation: Hennessy and Milner, "Algebraic laws for nondeterminism and concurrency", *JACM* 32(1):137–161, 1985, DOI `10.1145/2455.2460`. HML characterizes strong bisimulation on **image-finite** LTSs; image-finiteness is a real caveat. [Established]
- **Prime event structures**: Winskel, "Event structures", in *Petri Nets: Central Models and Their Properties*, LNCS 255, Springer, 1987, pp. 325–392; Nielsen, Plotkin and Winskel, "Petri nets, event structures and domains, Part I", *TCS* 13(1):85–108, 1981, DOI `10.1016/0304-3975(81)90112-2`. A prime event structure `(E, ≤, #)` has a causal partial order `≤` with finite downward closures and a symmetric irreflexive conflict relation `#` inherited upward (`e # e'` and `e' ≤ e''` imply `e # e''`). A configuration is a downward-closed, conflict-free subset of `E`; concurrent events are incomparable and not in conflict. [Established]
- **Petri nets**: Petri, "Kommunikation mit Automaten", PhD thesis, Universität Bonn, 1962 (English translation "Communication with Automata", 1966). Places, transitions, tokens; concurrency without a global clock; occurrence nets/unfoldings. [Established]
- **Mazurkiewicz traces**: Mazurkiewicz, "Concurrent program schemes and their interpretations", DAIMI PB-78, Aarhus University, 1977; Diekert and Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995. A dependence alphabet `(Σ, D)` gives an independence relation `I = (Σ×Σ)\D`; trace equivalence is generated by commuting adjacent independent actions `u a b v ≡_I u b a v` when `(a,b) ∈ I`. [Established]
- **Causal trees / history-preserving equivalences**: Darondeau and Degano, "Causal trees: interleaving + causality", in *Semantics of Systems of Concurrent Processes*, LNCS 469, Springer, 1990, pp. 239–255, DOI `10.1007/3-540-53479-2_10`; and "Refinement of actions in event structures and causal trees", *TCS* 118(1):21–48, 1993. Goltz and van Glabbeek, "Refinement of actions and equivalence notions for concurrent systems", *Acta Informatica* 37(4–5):229–327, 2001, study which equivalences survive action refinement; interleaving and step equivalences generally do not, while appropriate partial-order/history-preserving notions do. [Established, with terminology caveat: history-preserving bisimulation, hereditary history-preserving bisimulation, causal bisimulation, and fully concurrent bisimulation are distinct notions in the literature and should not be identified without fixing the definition.]
- **Coalgebraic behavioural equivalence**: Rutten, "Universal coalgebra: a theory of systems", *TCS* 249(1):3–80, 2000, DOI `10.1016/S0304-3975(00)00056-6`. Bisimulation as the coalgebraic generalization of congruence; useful as a unifying categorical language for "behaviour relative to a transition type". [Established]

**What non-interleaving semantics contributes.**

- A genuine clock-free representation of causal dependence and conflict: a configuration is a downset, not a point in global time.
- Event identity across histories (needed to distinguish concurrency from nondeterministic sequential order).
- The ability to define measures such as causal depth, antichain width, and causal past; and to distinguish "same trace language" from "same causal structure".

**Hidden assumptions and limitations.**

1. **Independence or conflict is primitive.** Mazurkiewicz traces take `I`/`D` as input; event structures take `#` and `≤` as input. Neither is inferred from bare action traces (see T3).
2. **Event identities are global mathematical objects.** Observers of a real system usually see labels/records, not event IDs. Comparing event structures up to event-preserving isomorphism can be stronger than any observer can verify.
3. **Prime event structures exclude disjunctive causality.** More general stable/flow event structures or configuration structures allow disjunctive causes; the prime model is a convenient specialization, not the general theory.
4. **No metric or dimension.** Event structures encode causal order and conflict, not spatial distance. Any "dimension" or "geometry" must be defined and justified separately.
5. **Infinite behaviour.** Finite examples are exact and easy; infinite event structures require ideal completion/domain theory and fairness assumptions. Winskel's configurations form a domain; finite checks do not automatically extend.
6. **Finiteness/branching caveats in equivalences.** The van Glabbeek spectrum has many distinctions on finitely branching concrete sequential processes; some collapse for deterministic or image-finite processes; weak semantics with `τ` and divergence add further caveats. Do not quote trace/failures/bisimulation coincidences outside their stated classes.

### 2.3 Epistemic and distributed knowledge logic

**Established core.**

- **Interpreted systems**: Fagin, Halpern, Moses and Vardi, *Reasoning About Knowledge*, MIT Press, 1995, ISBN 978-0-262-56200-3. A global state is `(s_e, s_1, ..., s_n)`; a run is a time-indexed sequence of global states; a point is `(r,m)`; agent `i`'s local state at a point is `r_i(m)`; `(r,m) ~_i (r',m')` iff `r_i(m) = r'_i(m')`; knowledge is truth at all indistinguishable points:
  `(I,r,m) ⊨ K_i φ  iff  (I,r',m') ⊨ φ for all (r',m') ~_i (r,m)`.
  Mutual knowledge `E_G φ = ∧_{i∈G} K_i φ`, common knowledge `C_G φ = ∧_{k≥0} E_G^k φ`, and distributed knowledge `D_G φ` (truth at all points indistinguishable to every agent in `G` collectively) are defined in the standard way. [Established]
- **Coordinated attack and common knowledge**: Halpern and Moses, "Knowledge and common knowledge in a distributed environment", *JACM* 37(3):549–587, 1990, DOI `10.1145/79147.79161`; revised expanded version arXiv:`cs/0006009v1`, 2 Jun 2000 (the authors state it is essentially identical to the JACM version). Key labeled results:
  - **Proposition 4:** any correct protocol for coordinated attack has the property that whenever the generals attack, it is common knowledge that they are attacking.
  - **Corollary 6:** any correct protocol for coordinated attack guarantees that neither party ever attacks.
  - **Theorem 5:** if communication is not guaranteed (conditions **NG1** and **NG2**), then for a run `r` and a run `r⁻` with the same initial configuration and clock readings where no messages are received up to time `t`, `(I,r,t) ⊨ C_G φ` iff `(I,r⁻,t) ⊨ C_G φ`. Communication cannot create new common knowledge.
  - **Theorem 7:** same conclusion for systems with unbounded message delivery times (NG2 plus NG1′: arbitrarily long no-message periods possible).
  - **Theorem 8:** for systems with **temporal imprecision** (uncertain start times and message delays), `(I,r,t) ⊨ C_G φ` iff `(I,r,0) ⊨ C_G φ` for all runs and times: common knowledge cannot be newly attained; it can only be inherited from time 0.
  - The paper remarks that if it were common knowledge that messages take exactly `ε` time units, then `sent(m)` would be common knowledge at the send time plus `ε`; removing delivery-time uncertainty by a known exact delay or a common global clock makes common knowledge attainable. [Established; caveat: the theorems depend on the paper's definitions of communication not guaranteed, unbounded delivery, and temporal imprecision, and on `|G| ≥ 2`; they are not blanket impossibilities for every conceivable model.]
- **Knowledge gain**: Chandy and Misra, "How processes learn", *Distributed Computing* 1(1):40–52, 1986, DOI `10.1007/BF01843569`. The knowledge-gain theorem: if a nested knowledge claim `P_1 knows ... P_n knows b` becomes true while `P_n` did not know `b` earlier, information must have flowed through a chain `P_n → P_{n-1} → ... → P_1`; dual for knowledge loss. [Established]
- **Topological distributed computing**: Herlihy and Shavit, "The topological structure of asynchronous computability", *JACM* 46(6):858–923, 1999, DOI `10.1145/331524.331529`. The **Asynchronous Computability Theorem (ACT)**: a task `(I, O, Δ)` is wait-free solvable in asynchronous read/write shared memory iff there exists a chromatic subdivision `Chr^k(I)` and a color-preserving simplicial map `μ : Chr^k(I) → O` such that for every simplex `σ`, `μ(σ) ∈ Δ(carrier(σ, I))`. Here vertices are colored by process ID; carrier condition enforces allowed outputs. Herlihy, Kozlov and Rajsbaum, *Distributed Computing Through Combinatorial Topology*, Morgan Kaufmann, 2013, ISBN 978-0-12-404578-1, develops protocol complexes and the broader theory. [Established, within the stated shared-memory wait-free crash model.]
- **Causality and clocks**:
  - Lamport, "Time, clocks, and the ordering of events in a distributed system", *CACM* 21(7):558–565, 1978, DOI `10.1145/359545.359563`. Defines the happens-before partial order: (1) local order within a process; (2) send of a message precedes its receipt; transitive closure. Concurrent events are incomparable. Logical clocks give a total order consistent with causality by arbitrary tie-breaking; the total order is not intrinsic. [Established]
  - Fidge, "Timestamps in message-passing systems that preserve the partial ordering", *Proc. 11th Australian Computer Science Conference*, 1988, pp. 55–66; Mattern, "Virtual time and global states of distributed systems", *Proc. Int. Workshop on Parallel and Distributed Algorithms*, 1988/1989, pp. 215–226. Vector timestamps: `V(e) < V(f)` iff `e` causally precedes `f`; incomparable vectors iff concurrent. [Established]
  - Charron-Bost, "Concerning the size of logical clocks in distributed systems", *Information Processing Letters* 39(1):11–16, 1991, DOI `10.1016/0020-0190(91)90055-M`. For `n` processes, vector clocks of dimension `n` may be required to characterize causal independence in the worst case; smaller clocks do not suffice if only the number of processes is known. [Established; caveat: a particular computation or extra knowledge may need fewer entries, so `n` is a worst-case representation bound, not a claim that every spacetime must have `n` dimensions.]
  - Chandy and Lamport, "Distributed snapshots: determining global states of distributed systems", *ACM Transactions on Computer Systems* 3(1):63–75, 1985, DOI `10.1145/214451.214456`. Consistent global cuts: no message received in the cut without being sent in the cut; demonstrates that a global state/time is a reconstructed, coordinated notion. [Established]

**What epistemic logic contributes.**

- A precise, observer-relative semantics for knowledge and higher-order knowledge.
- Formal impossibility results tying coordination to communication/synchrony assumptions (coordinated attack, common knowledge).
- A bridge from local indistinguishability structures to topology (protocol complexes; ACT).
- Clock and causal-order notions derived from local histories rather than primitive time.

**Hidden assumptions and limitations.**

1. **Time-indexed runs.** Standard interpreted systems index runs by natural numbers `m` ("time"), even for asynchronous systems. Asynchrony is encoded by allowing many runs with different delays, not by eliminating the semantic time index. For a clock-free foundation one should either reinterpret the index as a local-event count or define points directly from configurations/local histories. This memo adopts the latter.
2. **Model-relative knowledge.** `K_i φ` is relative to the set of runs and local-state equivalence relation. Changing the model (adding/removing possible runs, changing failure/delay assumptions, changing local state/noise) changes knowledge. Knowledge statements must always specify the model class.
3. **Perfect recall / no forgetting.** Standard perfect-recall interpreted systems accumulate local history. Without perfect recall, knowledge and common knowledge change; the local-state map is no longer just history.
4. **Fixed agents and common protocols.** Common knowledge of protocol/system structure is usually assumed. Agents may also be assumed to know the global system, initial configurations, and failure model.
5. **Topological results are model-specific.** ACT concerns asynchronous shared-memory wait-free computation with crash failures and atomic read/write registers. It is a strong existence proof that topological invariants can be forced by distributed computation, but it is not an unrestricted spacetime theorem.
6. **Synchrony assumptions add power.** Known clock synchronization bounds, bounded message delays, failure detectors (Chandra and Toueg, "Unreliable failure detectors for reliable distributed systems", *JACM* 43(2):225–267, 1996, DOI `10.1145/226643.226647`), or global clocks are additional resources that make knowledge/common knowledge attainable; FLP (Fischer, Lynch and Paterson, "Impossibility of distributed consensus with one faulty process", *JACM* 32(2):374–382, 1985, DOI `10.1145/3149.214121`) shows deterministic consensus cannot guarantee termination in fully asynchronous message passing with one crash. Do not import these powers silently.

### 2.4 Game semantics

**Established core.**

- Surveys: Abramsky, "Semantics of interaction: an introduction to game semantics", in *Proceedings of the 1996 CLiCS Summer School*, CUP, 1997, pp. 1–31; Abramsky and McCusker, "Game semantics", in *Computational Logic: Proceedings of the 1997 Marktoberdorf Summer School*, Springer, 1999, pp. 1–56. Games are arenas/forests of moves between Player (Proponent) and Opponent; strategies are sets of plays closed under appropriate conditions; composition is interaction through shared interfaces with internal moves hidden. [Established]
- Full abstraction for PCF: Hyland and Ong, "On full abstraction for PCF: I, II, and III", *Information and Computation* 163(2):285–408, 2000, DOI `10.1006/inco.2000.2917`; Abramsky, Jagadeesan and Malacaria, "Full abstraction for PCF", *Information and Computation* 163(2):409–470, 2000, DOI `10.1006/inco.2000.2930`. Game semantics gives order-extensional/full abstraction models where semantic equality matches contextual/observational equivalence for PCF, with definability results. [Established]
- Concurrent games: Abramsky and Melliès, "Concurrent games and full completeness", *LICS 1999*, pp. 431–442, DOI `10.1109/LICS.1999.782638`. Concurrent games drop the strict alternation/sequential-play picture; proves full completeness for multiplicative-additive linear logic (MALL). [Established]
- Observational equivalence as testing equivalence: Abramsky (1987), as above. [Established]

**What game semantics contributes.**

- A canonical way to make **timing and control of choice explicit**: a strategy specifies responses to every possible history of opponent moves; whether a player commits before or after observing an opponent move is part of the strategy structure, not erased as in trace semantics.
- A robust notion of **observer as interactive context**: two systems are contextually/game-observationally equivalent iff no observer strategy in the allowed class can distinguish them. This is exactly the observer-relative schema this memo abstracts.
- Compositionality: interfaces and interaction; a "space of interfaces" is a logical/compositional structure, not a physical space.

**Hidden assumptions and limitations.**

1. **Sequential alternation and polarity.** Traditional game semantics for programming languages assumes alternating moves, well-bracketing, innocence/visibility, or history-free strategies depending on the language. These are language-design constraints, not physical necessities. They make "who moves when" precise only inside that game format.
2. **No built-in concurrency.** Standard sequential games model sequential programs/processes; concurrent games (Abramsky–Melliès) are a separate, technically heavier development. A concurrent-game semantics for general distributed computation/spacetime is not established.
3. **Full abstraction is model-specific.** Full abstraction results for PCF/lazy lambda calculus/IA/ML references etc. do not imply full abstraction for concurrent process calculi or for physical realization.
4. **Strategies are mathematical omniscient objects.** A strategy can depend on the full history of the play; a physical observer may have bounded memory/computation. Restricting observer strategies changes the induced equivalence (an assumption of Q2).
5. **Game semantics supplies no metric.** The arena/forest structure encodes move dependencies and causal order of interaction; it is not a spatial metric or dimension.

### 2.5 Observer-relative semantics (and adjacent formalisms)

**Established core.**

- **Contextual equivalence / testing equivalence.** In process algebra and programming languages, a term's semantics is determined by its behavior in all contexts/observers: De Nicola–Hennessy (1984), Abramsky (1987), and full abstraction in game semantics (Hyland–Ong; AJM, 2000). This is the canonical formal sense in which behavior is observer-relative. [Established]
- **Interpreted systems.** The epistemic framework of Fagin et al. (1995) and Halpern–Moses (1990) defines truth and knowledge at a local point; it is inherently observer-relative. [Established]
- **Coalgebraic behavioural equivalence.** Rutten (2000) makes "behavioral equivalence" relative to a coalgebraic transition type; bisimulation is the generic notion of observation-preserving relation. [Established]
- **Adjacent but not adopted as computational foundations:**
  - Rovelli, "Relational quantum mechanics", *International Journal of Theoretical Physics* 35:1637–1678, 1996, arXiv:`quant-ph/9609002`. States/properties defined relative to other physical systems. [Speculation/analogy for this program: it is an interpretation of quantum mechanics with its own physical assumptions (Hilbert space, measurement), not a process/epistemic semantics of computation.]
  - Abramsky and Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality", *New Journal of Physics* 13:113036, 2011, DOI `10.1088/1367-2630/13/11/113036`, arXiv:`1102.0264`. Context-relative local outcome assignments need not extend to a global assignment; obstruction is cohomological. [Established in its own domain; Speculation for computational spacetime: a possible formal language for context-relative observations, but it assumes measurement contexts/scenarios and does not supply process semantics, clocks, or dynamics.]

**Key observer-relative principle.**

There is no "view from nowhere" observational equivalence unless one fixes an observer class. A spacetime property is *observer-necessary* for `o` if it holds in every realization compatible with `o`'s local observations; it is *framework-necessary* only if it holds across every admissible observer class and every admissible realization under the program's primitive constraints. These are very different claims, and much of the literature confusion about "observational equivalence" comes from comparing results for different observer classes without saying so.

---

## 3. Proposed core definitions

All definitions in this section are **[New formulation]** unless marked **[Established]**. They are deliberately minimal and compatible with the cited event-structure semantics.

### 3.1 Clock-free distributed realizations

**Definition 3.1 (Prime event structure, after Winskel 1987).** A prime event structure is a triple `𝔈 = (E, ≤, #)` where:

- `E` is a set of events;
- `≤ ⊆ E × E` is a partial order with finite downward closures (`↓e = {e' : e' ≤ e}` is finite for each `e`);
- `# ⊆ E × E` is symmetric and irreflexive, and inherited upward: if `e # e'` and `e' ≤ e''`, then `e # e''`.

A **configuration** is `C ⊆ E` such that (i) `e ∈ C` and `e' ≤ e` imply `e' ∈ C` (left-closed/downward closed), and (ii) no `e,e' ∈ C` satisfy `e # e'` (conflict-free). Let `Conf(𝔈)` be the set of configurations. Events `e,e'` are **concurrent**, written `e ∥ e'`, iff neither `e ≤ e'` nor `e' ≤ e` and not `e # e'`. A **maximal configuration** is a configuration not strictly contained in another configuration. [Established definitions]

**Definition 3.2 (Distributed realization).** A distributed realization is a tuple

`𝔈 = (E, ≤, #, P, owner, λ, obs)`

where `(E, ≤, #)` is a prime event structure, `P` is a set of processes/agents, `owner : E → P`, `λ : E → L` assigns observable action/record labels, and `obs` specifies for each observer `o` a visibility/record map on events. A **run** is a pair `r = (C, ≺)` where `C` is a maximal configuration and `≺` is a linear extension of `≤` restricted to `C`, identifying `C` with `{0, ..., |C|-1}` along `≺`. A **prefix point** is `(r, C')` where `C'` is an initial segment of `≺`. Explicitly: `≺` is a bookkeeping **schedule**, not a primitive physical clock; no observer is assumed to see `≺` as a global order.

*Assumption note.* For infinite computations, maximal configurations and linear extensions require domain-theoretic treatment (ideal completion, fairness). All finite tests below restrict to finite configurations and are exact.

### 3.2 Local commitment ordering

A **commitment** is an event whose occurrence is treated as irreversible (a local output emission, a durable state update, a decision, a message send, or a transaction boundary). The term "commitment" here means an irreversible local event in the operational model, not a database transaction commit order.

**Definition 3.3 (Local commitment order).** Let `K ⊆ E` be a set of commitment events and `K_p = K ∩ owner^{-1}(p)` for each `p ∈ P`. A local commitment order is a family `< = {<_p}_{p∈P}` such that each `<_p` is a strict total order on `K_p`. Define `≺_K` as the transitive closure of

`≤ ∪ ⋃_{p∈P} <_p`.

Call `(𝔈, K, <)` **commitment-consistent** if:

- **(LC1) Local totality.** For distinct `k,k' ∈ K_p`, either `k <_p k'` or `k' <_p k`.
- **(LC2) Causal extension.** If `k,k' ∈ K_p` and `k ≤ k'` with `k ≠ k'`, then `k <_p k'`.
- **(LC3) Global acyclicity.** The relation `≺_K` is acyclic (hence extends to a strict partial order on `E`; in the finite case, a topological order exists).
- **(LC4) No global order requirement.** For `p ≠ q`, commitments `k ∈ K_p` and `k' ∈ K_q` are not required to be comparable unless linked by `≤`. The order need not be total.
- **(LC5) Observational determination (assumption on `obs`).** An observer sees a commitment only through its effects on its local observation record; a commitment with no effect on any observer's future observations is observationally invisible.

A **global commitment schedule** is a linear extension of `≺_K` on `K`. A **local commitment projection** is, for each `p`, the sequence of labels `λ(k)` for `k ∈ K_p` in the order `<_p`.

**Proposition 3.4 (Schedules and ambiguity; elementary).** For finite `𝔈` and finite `K`, if `(𝔈,K,<)` is commitment-consistent then at least one global commitment schedule exists. If `≺_K` is not total on `K`, then there are at least two distinct global commitment schedules: for some incomparable `k,k'`, there are schedules with `k` before `k'` and with `k'` before `k`. Hence local commitment consistency never by itself yields a unique global commitment order.

*Proof sketch.* A finite acyclic relation has a topological sort (Kahn's algorithm). If `k,k'` are incomparable in the partial order, both `≺_K ∪ {(k,k')}` and `≺_K ∪ {(k',k)}` are acyclic; topological sorts give a schedule in each order. ∎

**Proposition 3.5 (Causal cycle obstruction; elementary).** Suppose two processes have local orders `r_1 < c_1 < s_1` and `r_2 < c_2 < s_2`, with communication edges `s_1 → r_2` and `s_2 → r_1` (send-to-receive). Then `≺_K` contains the directed cycle

`r_1 → c_1 → s_1 → r_2 → c_2 → s_2 → r_1`,

so no commitment-consistent realization exists with those local orders and message edges. This is an exact finite obstruction; see T5.

**Relation to linearizability/sequential consistency [Established context].** Herlihy and Wing's linearizability (*ACM TOPLAS* 12(3):463–492, 1990) requires concurrent operations to be linearizable: there exists a legal sequential order of operations extending each process's program order and the real-time order of non-overlapping operations. Lamport's sequential consistency (*IEEE Transactions on Computers* C-28(9):690–691, 1979) requires a total order of memory operations extending each processor's program order. Both are existential-global-order conditions with atomic operations as an assumption. LC3 is weaker: it only demands an acyclic causal/local-order graph, not semantic legality of a linearization. A program that assumes a unique global order or linearizability is adding a coordination/atomicity/real-time assumption; it is not deriving a clock from local commitments.

### 3.3 Observers, tests, and observational equivalence

**Definition 3.6 (Observer/test schema).** An observer/test family is a triple `Ω = (𝒪, Runs, Out)` where `𝒪` is a class of observers/tests/strategies, `Runs(R,O)` is the set of interaction runs of realization `R` with `O ∈ 𝒪`, and `Out` maps each interaction run to an outcome in an outcome set `V` (e.g. `{success, failure, deadlock, divergence}`, or a winning/losing value, or a set of true formulas). Define:

- `R` **may-pass** `O` iff some maximal interaction in `Runs(R,O)` has outcome `success` (or contains success).
- `R` **must-pass** `O` iff every maximal interaction in `Runs(R,O)` has outcome `success` (with an explicit convention for infinite runs: a run without success counts as failure of must).
- **Observational equivalence relative to `Ω`**:
  `R ≡_{Ω} R'  iff  ∀O ∈ 𝒪, {Out(ρ) : ρ ∈ Runs(R,O)} = {Out(ρ) : ρ ∈ Runs(R',O)}`.

This schema is **[New formulation]** as a unifying bookkeeping device; its instances are established:

- `𝒪` = trace tests (a test observes a completed trace and checks a predicate): trace equivalence / may testing.
- `𝒪` = refusal/offer tests: failures equivalence (or must-testing condition, with caveats; see §5 and [D&H]).
- `𝒪` = modal observers observing branching trees: Hennessy–Milner logic / strong bisimulation (on image-finite LTSs).
- `𝒪` = interactive strategy trees: game-semantic/contextual equivalence.
- `𝒪` = set of embedded agents with local observation maps: epistemic equivalence (same local-view indistinguishability structure/valuation).

**Important:** `≡_Ω` depends on `𝒪` and on the nondeterminism resolution policy (existential may / universal must / opponent strategy). There is no canonical choice without declaring `Ω`.

### 3.4 Local histories, knowledge, and endogenous clocks

**Definition 3.7 (Local history and indistinguishability).** Fix an observer `o` with visibility predicate `V_o ⊆ E` and record map `ρ_o`. For a run `r = (C, ≺)` and prefix point `C'`, define the local history

`h_o(r, C') = (ρ_o(e_1), ..., ρ_o(e_m)) ∈ Obs_o^*`,

where `e_1, ..., e_m` are the elements of `C' ∩ V_o` in the order induced by `≺`. Two points `(r,C')` and `(r',C'')` are **indistinguishable to `o`**, written `(r,C') ~_o (r',C'')`, iff `h_o(r,C') = h_o(r',C'')`.

**Definition 3.8 (Knowledge, mutual, common, distributed).** At a point `(r,C')` of an interpreted event system with valuation of atomic propositions:

- `K_o φ` holds iff for all `(r',C'') ~_o (r,C')`, `φ` holds at `(r',C'')`.
- `E_G φ := ∧_{o∈G} K_o φ`.
- `C_G φ := ∧_{k≥0} E_G^k φ` (equivalently, `φ` holds at every point reachable from `(r,C')` by a finite chain of `~_o` relations, `o ∈ G`).
- `D_G φ` holds iff `φ` holds at every `(r',C'')` with `(r',C'') ~_G (r,C')`, where `~_G = ∩_{o∈G} ~_o` (what the group would know by pooling local states, not what any agent necessarily knows).

These are the standard S5 epistemic definitions [Fagin et al. 1995; Halpern–Moses 1990], restated over event-based points.

**Definition 3.9 (Endogenous local clock).** An endogenous local clock for observer `o` is a function `τ_o : Obs_o^* → ℕ` (or any linearly ordered value set) such that:

- **(CK1)** `τ_o` depends only on `h_o` (no external global time);
- **(CK2)** `τ_o(h · x) = τ_o(h) + 1` for every extension `h · x` by a local observation event `x` (or at least strictly increases on every local observation event);
- **(CK3)** no comparison between `τ_o(h)` and `τ_{o'}(h')` for `o ≠ o'` is implied unless an additional synchronization structure is declared.

A **synchronization structure** is extra data `Σ` (for example: a global-clock map `g` assigning a common time to local points; a known upper bound `Δ` on message delivery; a round structure; or a failure-detector oracle). Knowledge and clock statements in this memo should always be read relative to a declared `Σ` or to its absence.

**Proposition 3.10 (Concurrent events cannot be ordered by local clocks alone; elementary).** Let `𝔈` be a finite prime event structure, `e,f ∈ E` concurrent (`e ∥ f`) and belonging to a common maximal configuration. Then there exist runs `r_1 = (C, ≺_1)` and `r_2 = (C, ≺_2)` with the same maximal configuration `C` such that `e ≺_1 f` and `f ≺_2 e`. If `o` observes neither `e` nor `f` (or observes only local records that are independent of their relative order), then `h_o(r_1,C) = h_o(r_2,C)`, so `o` cannot know the relative schedule order of `e` and `f`. No function of `τ_o` alone distinguishes the two runs.

*Proof sketch.* Downward closures of `e` and `f` are conflict-free because `e ∥ f`; their union extends to a maximal configuration `C`. Because `e,f` are incomparable in `≤`, adding either `e<f` or `f<e` keeps the partial order acyclic; topological sorts yield `≺_1`, `≺_2`. Local histories that omit both events (or see only order-independent records) coincide. ∎

**Causal order as a representation, not an inference.** Lamport's scalar clock and vector clocks are *representations* of an already-given causal order:

- Scalar Lamport clock update (starting from 0): on a local event, `L := L + 1`; on send, attach current `L`; on receive, `L := max(L, L_msg) + 1`. Then `e → f ⇒ L(e) < L(f)`, but the converse fails (T8).
- Vector clocks for `n` fixed processes `p_1, ..., p_n`: `V(e) ∈ ℕ^n`; each local event increments own component; send attaches `V`; receive takes componentwise max then increments own component. Then for events `e,f`: `e → f ⇔ V(e) < V(f)`, and `e ∥ f ⇔ V(e)` and `V(f)` are incomparable. [Fidge 1988; Mattern 1988/89; standard]
- Charron-Bost (1991) shows an `n`-component clock may be necessary in the worst case when only `n` is known. However, vector clocks presuppose a fixed process set and an already-defined causal relation; they do not derive the spacetime dimension from behavior. They provide a candidate **representation dimension** for coordination/communication that should be compared with event-structure width and topological invariants, not identified with geometric dimension without argument.

**Observable causal order [New formulation].** Fix a designated event `e` and `f` (rigidly designated across runs). Define at a point `(r,C')`:

`e ≺_o f  iff  K_o(e → f) holds at (r,C')`,

where `e → f` is the proposition that `e` causally precedes `f` in the run's causal order. If every run's causal order is a strict partial order and `~_o` is an equivalence relation with nonempty information cells, then `≺_o` is a strict partial order: irreflexivity and asymmetry follow because every run satisfies `¬(e→e)` and `¬(e→f ∧ f→e)`; transitivity follows because if every accessible point satisfies `e→f` and every accessible point satisfies `f→g`, then every accessible point satisfies `e→g`. This gives a precise sense in which an observer can *know* a causal order. **Caveat:** rigid designation of events across indistinguishable runs is a strong assumption; without it, one can only speak of knowledge of observable pattern relations, not of specific global event identities.

---

## 4. Candidate observational equivalences and what they preserve

Throughout, `input` means the structure on which equivalence is defined; `distinguishes P/Q` refers to T1 (`P=a.b+a.c`, `Q=a.(b+c)`); `distinguishes ∥/choice` refers to T2 (`a∥b` vs `a.b+b.a`).

| Equivalence | Defined from | Distinguishes P vs Q? | Distinguishes `a∥b` vs `a.b+b.a`? | Preserves causal partial order / concurrency? | Preserves observer knowledge? | Main caveats / prior art |
|---|---|---|---|---|---|---|
| Trace equivalence / may testing | Set of action-labelled words | No (both `{ε,a,ab,ac}`) | No (both `{ab,ba}` plus prefixes) | No; interleaving | No | For strongly convergent CCS, may/trace is characterized by trace inclusion (D&H 1984, Thm 6.4.9; cf. Thm 6.4.5). Divergence caveats. |
| Completed-trace | Traces plus deadlocks after trace | No (same completed traces) | No | No | No | Captures some termination/deadlock distinctions only. |
| Failures / refusals | `(trace, X)` with `X` refused | Yes (`(a,{b})`, `(a,{c})` in Fail(P) not Q) | No | No; interleaving | No | Refusal sets at stable states; divergence handling matters. D&H §6.3 notes close but non-identical to their must model. |
| Readiness / failure trace / ready trace | Traces with offered action sets / readiness info | Yes (after `a`, P offers `{b}` or `{c}`, Q offers `{b,c}`) | No | No | No | Finer than failures; still interleaving; van Glabbeek spectrum. |
| Must testing | Universal over computations with an observer | Yes (must condition `after a must {b}`: Q true, P false) | No | No | No | D&H 1984 Thm 6.4.9(ii); assumptions on strongly convergent terms for clean comparisons; observer class matters. |
| Strong bisimulation | Largest relation matching each action transition | Yes (P and Q not bisimilar) | **No**: action-labelled interleaving LTSs are isomorphic | No (interleaving) | No | Hennessy–Milner HML characterizes it on image-finite LTSs; partition refinement decidable for finite LTS. |
| Weak bisimulation (with `τ`) | Bisimulation abstracting silent `τ` steps | Depends on `τ` placement | Depends; standard interleaving still | No | No | More delicate: divergence, branching/weak variants; not used for concrete finite tests here. |
| History-preserving / causal bisimulation | Event structures/configurations with history isomorphisms | Yes | **Yes** (independence vs conflict/causal dependency) | Yes | Potentially, if local records included in labels | Definition variants: HPB, hereditary HPB, causal trees, fully concurrent bisimulation; not interchangeable. Goltz–van Glabbeek 2001; Darondeau–Degano 1990/1993. |
| Event-structure / labelled-poset isomorphism | Bijection preserving events, labels, `≤`, `#`, local orders | Yes | Yes | Yes | Yes (if observation labels included) | Stronger than any finite observer can normally verify; requires global event identity. |
| Epistemic equivalence | Models `(runs, ~_o, valuation)`; all formulas `K_o`, `C_G`, `D_G` | Depends: if local observations include branching/refusal outcomes, can distinguish; bare traces cannot | Depends on model; pure trace observations cannot | Can encode `K_o(e→f)` if events rigidly designated | Yes, by definition | Model-relative; requires interpreting runs/local states; time-indexed runs may smuggle global time unless reinterpreted. |
| Game / strategy equivalence | Outcomes against all observer strategies `𝒪` | Yes if game records commitment timing; trace-like games no | Depends on concurrent-game variant | Yes in concurrent games; standard sequential games not | Not directly | Standard game semantics imposes alternation/innocence/well-bracketing; concurrent games separate, full completeness for MALL, full abstraction for concurrent languages not general. |
| Local-projection equivalence | For each observer `o`, same set of local histories over all runs | May, if local history records choice/refusal effects; bare action histories may not | No: both `{x,y}` local views | No global order; only local orders | Coarse: only facts determined by local views | Coarsest observer-relative notion; no observer can distinguish runs differing only in ordering of concurrent unseen events (T9). |

**Reading the table.** The equivalences are not linearly ordered across rows because they observe different kinds of objects (words vs refusals vs branching trees vs event structures vs local histories). Within the standard interleaving LTS spectrum for finitely branching concrete sequential processes, trace equivalence sits at the coarse/linear end and bisimulation at the fine/branching end; completed trace, failures, readiness, failure trace, ready trace, simulation, ready simulation, possible futures, impossible futures, complete simulation, possible worlds, and 2-nested simulation are partially ordered in between (de Frutos Escrig et al. 2013, Fig. 1, p. 4; van Glabbeek 2001). The exact implications depend on the class and definitions; some distinctions collapse on deterministic or image-finite subclasses, and silent moves/divergence add further caveats. Do not extrapolate a coincidence from a restricted subclass to all distributed systems.

**Two direct consequences for "necessary spacetime":**

1. If one equates behavior with traces/may testing, then concurrency and commitment timing are not observable; any recovered "spacetime" is at most a trace language plus chosen interpretation. This is a no-go on recovering causal structure from trace behavior alone.
2. If one uses bisimulation or epistemic/game equivalences, the equivalence is richer but still not observer-independent: bisimulation forgets true concurrency in interleaving LTSs, and epistemic/game equivalences depend on the observer class and local-state map.

---

## 5. Concrete small finite tests and counterexamples

All finite claims below were verified with exact enumeration in Python 3 (sets, permutations, no floating point, no randomness); outputs are reproduced in Appendix A. Labels are **[Standard witness]** unless marked otherwise.

### 5.1 T1 — Precommitment vs delayed choice (local commitment timing)

Let action alphabet be `{a,b,c}`. Define two finite LTSs:

- `P = a.b + a.c`: states `p0, pb, pc, end`; transitions
  `p0 --a--> pb`, `p0 --a--> pc`, `pb --b--> end`, `pc --c--> end`.
- `Q = a.(b+c)`: states `q0, q, end`; transitions
  `q0 --a--> q`, `q --b--> end`, `q --c--> end`.

Computed exact facts:

1. **Traces:** `Traces(P) = Traces(Q) = {ε, a, ab, ac}`. May/trace semantics does not distinguish them.
2. **Strong bisimulation:** `P` and `Q` are **not** strongly bisimilar. Proof: any bisimulation relating `P` and `Q` must match the unique `a`-successor `q` of `Q` with one of `pb` or `pc`. `q` has both `b` and `c` transitions; `pb` has only `b`, `pc` has only `c`, so neither can match both. (No bisimulation can relate across these states.)
3. **Failures:** With failures `(s, X)` meaning "after trace `s`, the process can be in a state where no action from `X` is enabled", `Fail(P)` properly contains `Fail(Q)`. Explicitly, `(a,{b})`, `(a,{c})`, `(a,{a,b})`, `(a,{a,c})` are failures of `P` but not of `Q`; `Fail(Q) ⊆ Fail(P)`.
4. **Readiness:** After `a`, `P` has ready sets `{b}` and `{c}` (depending on the branch), while `Q` has ready set `{b,c}`. Readiness semantics distinguishes them.
5. **Must condition (De Nicola–Hennessy):** Using the characterisation condition `p after s must L` meaning every state reachable from `p` by `s` can perform some action in finite `L` (D&H 1984, Theorem 6.4.9(ii), for strongly convergent terms), after `s = a`:
   - `P after a must {b}` is **false** (the `pc` state cannot do `b`);
   - `Q after a must {b}` is **true** (`q` can do `b`);
   - symmetrically `P after a must {c}` is false, `Q after a must {c}` is true.
   Thus must testing distinguishes them (the preorder is not symmetric). Under may testing they remain equivalent.
6. **Offer/refusal harness:** Offer only `{b}` after observing `a`:
   - `may` outcome: both pass (P has a resolution choosing `b`; Q has `b` enabled);
   - `must` outcome: P fails (resolution choosing `c` deadlocks), Q passes (`b` enabled in the unique state). See T11 for the matrix.

**Interpretation.** `P` commits to the `b`- or `c`-branch at the `a`-step; `Q` leaves the choice open until `b` or `c` occurs. The observer/test class determines whether this difference is visible. Local commitment timing is thus **not** an intrinsic behavioral invariant; it is an interactional one. Caveat: De Nicola and Hennessy themselves emphasize that testing equivalences "tend to abstract away from when choices are made" in general (Example 2.3.5), and their must semantics is close to, but not identical to, the refusal-set model (Section 6.3; the empty acceptance set is needed for divergence). Our finite separates are consistent with their Theorem 6.4.9 condition; do not overgeneralize to all testing equivalences or divergent terms.

### 5.2 T2 — Concurrency vs sequential choice (interleaving collapse)

Define two event structures as in §3.1.

- **`𝔈_conc = ({a,b}, ≤ = ∅, # = ∅)`.** Configurations: `∅`, `{a}`, `{b}`, `{a,b}`. Maximal configuration `{a,b}`; linear extensions `ab`, `ba`. Events `a` and `b` are concurrent.
- **`𝔈_choice`** with events `a_1, b_1, a_2, b_2`, labels `λ(a_1)=λ(a_2)=a`, `λ(b_1)=λ(b_2)=b`; causal order generated by `a_1 < b_2` and `b_1 < a_2`; conflict generated by `a_1 # b_1` with upward inheritance (so `a_1 # a_2` and `b_1 # b_2`). Configurations: `∅`, `{a_1}`, `{b_1}`, `{a_1,b_2}`, `{b_1,a_2}`. Maximal configurations: `{a_1,b_2}` (labels `ab`) and `{b_1,a_2}` (labels `ba`). In each history, one event causally follows the other; the first `a` and first `b` are in conflict.

**Computed / exact facts:**

- The action-labelled interleaving LTS obtained by forgetting event identity and merging terminal states is the same for both:
  states `0, sa, sb, end`; `0 --a--> sa --b--> end`; `0 --b--> sb --a--> end`.
- Therefore their trace languages are both `{ε, a, b, ab, ba}` and they are **strongly bisimilar in action-labelled interleaving semantics** (indeed the LTSs are isomorphic).
- They are **not** history-preserving/event-structure equivalent: `𝔈_conc` has a single maximal configuration with concurrent `a,b`, while `𝔈_choice` has two maximal configurations and conflict `a_1 # b_1`. A history-preserving bisimulation that tracks event identities and causal dependency cannot relate them.

**Interpretation.** Interleaving semantics—even strong bisimulation—cannot distinguish true concurrency from nondeterministic sequential order. The difference is lost by forgetting event identity and conflict. Any program that wants to recover concurrency/spatial parallelism from behavior must either (i) use a non-interleaving model/observations (event structures, Mazurkiewicz traces with dependence, history-preserving equivalence, concurrent games), or (ii) accept that concurrency is unobservable from interleaving behavior. This is one of the cleanest small no-go witnesses for "spacetime from pure interleaving behavior".

### 5.3 T3 — The independence/dependence relation is not determined by a word language

Let `Σ = {a,b}` and let the observed word language be `L = {ab, ba}` (all finite traces including prefixes if desired).

- If `(a,b) ∈ I` (independent), then `L` is a **single** Mazurkiewicz trace class `[ab]_I = {ab, ba}`.
- If `(a,b) ∉ I` (dependent), then `L` is **two** trace classes `[ab] = {ab}` and `[ba] = {ba}`.

The same word language is compatible with either a single concurrent trace or two sequential traces. Therefore a dependence alphabet `(Σ,D)` (or event-structure conflict/independence) is an additional structural input; it cannot be inferred from the set of words alone. This is a direct prior-art caveat on Mazurkiewicz trace theory: trace equivalence is defined relative to a declared independence relation (Mazurkiewicz 1977; Diekert–Rozenberg 1995). Inferring `D` from observations is a separate inverse problem requiring richer experiments/assumptions.

### 5.4 T4 — Linear extensions, order recovery, and ambiguity

Exact counts for finite posets on labelled events (all linear extensions enumerated):

| Poset | Relations | Number of linear extensions | Linear extensions |
|---|---|---:|---|
| chain of 3 | `a < b < c` | 1 | `abc` |
| V shape | `a < b`, `a < c` | 2 | `abc`, `acb` |
| antichain of 2 | none | 2 | `ab`, `ba` |
| antichain of 3 | none | 6 | `abc`, `acb`, `bac`, `bca`, `cab`, `cba` |
| two disjoint chains | `a < b`, `c < d` | 6 | `abcd`, `acbd`, `acdb`, `cabd`, `cadb`, `cdab` |

**Standard lemma.** For a finite poset with distinct event identities, `e ≤ f` iff `e` precedes `f` in every linear extension. Hence if an observer could see **all** linear extensions with event identities, the causal partial order would be recoverable as their intersection. But:

- in a real asynchronous realization only one schedule is realized; unobserved concurrent events have no intrinsic order;
- local observers see only projections (T9);
- if event identities are forgotten or labels repeat, distinct event structures can share the same linearization language (T2);
- ambiguity is the norm: any nontrivial concurrency gives `|Lin| ≥ 2` (exact count for antichain of `k` events is `k!`).

Thus "global order is a linear extension chosen arbitrarily among many" is structurally generic, not a minor technicality.

### 5.5 T5 — Inconsistent local commitment orders plus messages (causal cycle)

Processes `p_1, p_2` with events:

- `p_1`: local order `r_1 < c_1 < s_1` (`r_1` receive, `c_1` commit, `s_1` send);
- `p_2`: local order `r_2 < c_2 < s_2`;
- messages: `s_1 → r_2` and `s_2 → r_1`.

Edges:

`r_1 → c_1`, `c_1 → s_1`, `r_2 → c_2`, `c_2 → s_2`, `s_1 → r_2`, `s_2 → r_1`.

Kahn topological sort on the 6 events produces the empty ordering; the graph contains the 6-cycle `r_1 → c_1 → s_1 → r_2 → c_2 → s_2 → r_1`. Hence no commitment-consistent realization exists with these local orders and communication dependencies. This is an exact minimal-style witness for LC3 acyclicity. It also shows that consistency is a genuine joint condition on local commitment orders and communication, not a property of each process separately.

*Remark.* In physical terms, each process would have to receive a message whose send causally depends on a commitment that itself depends on the other process's commit, forming an impossible causal loop. Any implementation claiming these local orders must have hidden shared state, simultaneous events, or a violated message-order assumption.

### 5.6 T6 — Mutual knowledge without common knowledge (finite S5 model)

Worlds `W = {w_0, w_1, w_2}`. Atomic proposition `p` is true at `w_0, w_1` and false at `w_2`.

Agent partitions (S5 equivalence relations):

- Agent `A`: cells `{w_0}` and `{w_1, w_2}`.
- Agent `B`: cells `{w_0, w_1}` and `{w_2}`.

Exact evaluation:

- At `w_0`: `K_A p` is true (`A`'s cell `{w_0}` has `p` true); `K_B p` is true (`{w_0,w_1}` both `p` true). Hence `E p = K_A p ∧ K_B p` is **true** at `w_0`.
- At `w_1`: `K_A p` is false because `w_2 ∈ A`'s cell and `¬p` at `w_2`; hence `E p` is false at `w_1`.
- At `w_0`: `B`'s cell contains `w_1`, so `K_B E p` is false; hence `E E p` is **false** at `w_0`.
- Common knowledge `C p` is false at `w_0`: `w_0 ~_B w_1 ~_A w_2` and `¬p` at `w_2`; the reachable set from `w_0` under `A/B` relations is `{w_0,w_1,w_2}`.

Thus `E p ∧ ¬E E p ∧ ¬C p` holds at `w_0`: mutual knowledge is strictly weaker than common knowledge; even second-order mutual knowledge can fail. This is a minimal finite witness [Standard witness, standard muddy-children-style model]. It assumes agents know the model/partitions and `p`'s valuation; it has no clock; it is purely observer-relative.

### 5.7 T7 — Coordinated attack and common knowledge unattainability

Rather than reproducing a large protocol model, cite the exact established theorem statements (Halpern–Moses 1990, arXiv:`cs/0006009v1`):

- **Proposition 4:** any correct coordinated-attack protocol satisfies: whenever the generals attack, they have common knowledge that they are attacking.
- **Corollary 6:** any correct protocol guarantees neither party ever attacks.
- **Theorem 5 (communication not guaranteed, NG1/NG2):** no new common knowledge can be gained from communication: for any run `r` and no-message run `r⁻` with same initial configuration and clock readings, `C_G φ` has the same truth value at `(r,t)` and `(r⁻,t)`.
- **Theorem 7 (unbounded delivery, NG2 + NG1′):** same invariance; unbounded message delays prevent communication from creating common knowledge.
- **Theorem 8 (temporal imprecision):** `(I,r,t) ⊨ C_G φ` iff `(I,r,0) ⊨ C_G φ`; common knowledge can only be inherited from time 0.

Small-protocol intuition: a finite `k`-message acknowledgement chain can give at most `E^k`-style finite levels of knowledge; for every finite `k`, there is a last-message-loss run indistinguishable to the sender, so common knowledge never closes the infinite hierarchy. The general theorems above prove this without relying on a fixed `k`.

**Escape clauses:** Halpern–Moses explicitly note that if it is common knowledge that messages take exactly `ε` time units, then `sent(m)` becomes common knowledge at send time `+ ε`; alternatively a common global clock removes delivery-time uncertainty. So synchrony/known delay/global clock is a genuine epistemic resource. **Caveat:** The theorems are relative to the H&M model conditions NG1, NG2, NG1′, and temporal imprecision, and to `|G| ≥ 2`; they do not assert that common knowledge is impossible in every imaginable system (e.g. with guaranteed instantaneous broadcast or common global clock).

### 5.8 T8 — Scalar vs vector clocks

Two processes `p_1, p_2`; events `a` then `b` on `p_1`, event `c` on `p_2`, no messages. Assume local clocks start at `0`.

- Scalar Lamport clock values: `L(a)=1`, `L(b)=2`, `L(c)=1`.
  - `L(a) = L(c)=1`, yet `a` and `c` are concurrent (spurious equality).
  - `L(c) < L(b)` (`1 < 2`), yet `b` and `c` are concurrent (spurious order).
  - Only the implication `e → f ⇒ L(e) < L(f)` holds; its converse fails.
- Vector clocks (components for `p_1,p_2`): `V(a)=(1,0)`, `V(b)=(2,0)`, `V(c)=(0,1)`.
  - `V(a) < V(b)` componentwise and `a → b` (same process).
  - `V(a)` and `V(c)` incomparable; `a ∥ c`.
  - `V(b)` and `V(c)` incomparable; `b ∥ c`.
  - Exact causality detected: for all pairs among `a,b,c`, vector `<` matches causal `→`, and incomparability matches concurrency.

**Caveats.** Vector clocks assume a fixed finite process set and a prior causal relation; Charron-Bost (1991) shows `n` components may be necessary in the worst case when only `n` is known. Particular computations may need fewer entries; the representation is not a geometric dimension. Scalar clocks totalize by arbitrary tie-breaking (e.g., process ID), which adds a non-intrinsic global order. Any algorithm that uses scalar total order to order commitments is adding a scheduling/coordination convention.

### 5.9 T9 — Local views do not determine global order of concurrent commitments

Two processes `p, q`; events `x` (owned by `p`) and `y` (owned by `q`), independent/concurrent. Consider two runs:

- `r_pq`: `x` then `y` (schedule order `x ≺ y`);
- `r_qp`: `y` then `x` (schedule order `y ≺ x`).

Local views:

- `p`'s local history is `(x)` in both runs.
- `q`'s local history is `(y)` in both runs.

Both local views are identical, so `p` and `q` cannot distinguish `r_pq` from `r_qp`; neither knows a global order `x before y` or `y before x` (and physically there is no causal order between concurrent events). If a message is sent by `p` after `x` and received by `q`, then `q`'s local history contains evidence causally after `x`; knowledge of the causal precedence `x → ... → y` can then arise. This test makes precise the idea that global time/order is not an observer-independent fact of concurrent histories; only causal paths or explicit synchronization create knowable order.

### 5.10 T10 — Asynchrony vs bounded-delay/clock assumptions change knowledge

Consider a sender `s` and receiver `r`, and a message `m` sent at a known point in the sender's local history.

- **Asynchronous model (unbounded delay):** For every finite local delay `d`, there is a run in which `m` is delivered after `d` receiver events, and a run in which `m` is not delivered within that prefix. Up to the receiver's local state before delivery, these runs are indistinguishable (`~_r`). Therefore `r` cannot infer delivery from silence; `¬K_r(delivered)` and `¬K_r(¬delivered)` hold before delivery. Halpern–Moses Theorem 7/NG1′ formalizes that no-message periods can be arbitrarily long, preventing communication from producing common knowledge.
- **Synchronous bounded-delay model (known bound `Δ`, reliable channel):** If it is common knowledge that any message sent is delivered within `Δ` receiver ticks and send time is known (or start times synchronized to within known bounds), then after the bound with no delivery, `r` can rule out "sent and still in transit"; absence becomes informative. With guaranteed exact/bounded delivery as common knowledge, common knowledge of delivery can be attained (Halpern–Moses remark; see also failure-detector models, Chandra–Toueg 1996).
- **Partial synchrony / failure detectors:** A failure detector is an extra oracle; it changes the epistemic model, not a consequence of asynchronous computation. FLP (1985) shows why deterministic consensus cannot guarantee termination in a fully asynchronous crash model without such extra assumptions.

**Takeaway.** "No global clock" is not merely a modeling aesthetic: adding known delivery bounds, synchronized starts, or a global clock changes which knowledge formulas are true. Any claim about necessary temporal structure must state whether such synchrony assumptions are present; if absent, timeout-based inferences and common knowledge are generally unavailable.

### 5.11 T11 — Observer/test matrix for T1

Refusal/offer harness: after observing `a`, an observer chooses an offer set `O ⊆ {b,c}`; the system may perform any enabled action in `O`; if none is enabled, that resolution deadlocks. `may` = some nondeterministic resolution succeeds; `must` = every maximal resolution succeeds.

Test offers after `a`:

- `T_any`: offer `{b,c}`.
- `T_b`: offer `{b}` only.

| System | Traces | `T_any` may | `T_any` must | `T_b` may | `T_b` must | Trace equiv? | Strong bisim? |
|---|---|---:|---:|---:|---:|---|---|
| `P = a.b + a.c` | `{ε,a,ab,ac}` | yes | yes | yes | **no** | yes | **no** |
| `Q = a.(b+c)` | `{ε,a,ab,ac}` | yes | yes | yes | **yes** | yes | **no** |

This matrix is the finite core of the "gain of observation" claim: trace/may tests cannot separate P and Q; universal quantification over resolutions combined with an offer/refusal test does. In game terms, the observer is choosing a strategy (which offer to make after `a`); the systems differ in which opponent strategies they can guarantee success against—commitment timing is part of the strategy structure. Caveat: this is our explicitly defined offer/refusal harness; do not silently identify it with every CCS testing construction. It agrees with the failures/refusal witness and with the D&H must condition on this finite example.

---

## 6. Assumptions, hidden clocks, synchronization, and geometry

The following table records the key hypotheses used or exposed by this lane. A necessary-spacetime theorem must declare which of these are primitive constraints and which are extra resources.

| ID | Assumption | Where it enters | What changes if removed or altered |
|---|---|---|---|
| A1 | No primitive global clock/total order of events | Event structure base; schedules only | Removing global time yields partial order/local views; adding a global clock or common round structure makes global commitment order and common knowledge easier (H&M Thm 8 remark; T10). |
| A2 | Events atomic; commitments irreversible | Event structures; LC axioms | Non-atomic events need refinement; commitments may overlap; linearizability/atomicity assumptions change (Herlihy–Wing 1990). |
| A3 | Each process has a total local order on its commitments | LC1 | If intra-process concurrency exists, refine owner to threads/cells; local totality is relative to process granularity. |
| A4 | Causal/local-order graph acyclic | LC3; T5 | Cycles make realization impossible (T5); infinite histories need ideal completion/domain theory, fairness. |
| A5 | Observation is local: observer sees only its local record | `~_o`; knowledge | An omniscient or shared-memory observer can know global order; epistemic distinctions collapse; broadcast/shared memory adds coordination power. |
| A6 | Perfect recall (local history retained) | `h_o`; knowledge semantics | Forgetting/local-state abstraction changes `K_o` and common knowledge; knowledge-gain theorem assumptions change. |
| A7 | Fixed finite process set for vector clocks/finite tests | Vector clocks; Charron-Bost | Dynamic process creation/names (π-calculus, bigraphs) breaks fixed dimension; finite-state tests may not suffice. |
| A8 | Communication reliability and delay model | H&M theorems; FLP; T10 | Unreliable/unbounded delay kills common knowledge and consensus termination; bounded delays/global clock/failure detectors are extra resources. |
| A9 | Resolution policy for nondeterminism | May/must; game outcomes; T1/T11 | Existential may vs universal must vs adversarial strategy changes outcome; must testing can separate systems that trace/may cannot. |
| A10 | Declared observer/test class `𝒪` | `≡_Ω`; all equivalence table rows | No unique observational equivalence; trace, failures, bisimulation, game, epistemic equivalences disagree on identical finite systems. |
| A11 | Rigid designation of events across runs | `e ≺_o f` as `K_o(e→f)` | Without rigid event IDs, only pattern/observable-property knowledge is meaningful; cross-run identity is a nontrivial assumption. |
| A12 | No hidden shared memory/broadcast/instantaneous synchronization | All local-view arguments | Shared memory or broadcast can reveal order/choices that local process semantics loses; must be declared as architecture primitive. |
| A13 | Explicit divergence/fairness convention | May/must, D&H; infinite runs | Divergence/empty acceptance sets affect must testing and liveness; D&H §6.3 notes differences from refusal-set model. |
| A14 | Event structure is prime/conflict-inherited | Winskel-style event structures | Disjunctive causality requires stable/flow event structures/configuration structures; results may not transfer unchanged. |

**What may be genuinely necessary (conditional on the above):**

- Any finite asynchronous realization with message causality and per-process irreversible events has an **acyclic local/causal commitment graph** and at least one global schedule; the schedule is not unique when there are concurrent commitments (Props. 3.4–3.5, T4, T5).
- **Local clocks cannot compare concurrent events** (Prop. 3.10, T8, T9); vector-clock representations require a coordinate per process in the worst case (Charron-Bost 1991).
- **Observer knowledge is local-view relative** (Def. 3.7–3.8, T6); common knowledge cannot be created by unreliable/unbounded-delay communication (H&M Thm 5, 7), and under temporal imprecision can only be inherited from time 0 (H&M Thm 8).
- **Interleaving action-labelled behavior cannot recover true concurrency** (T2, T3); recovering causal structure requires non-interleaving observations/event identity/conflict or observer interactions sensitive to concurrency.
- **Must/refusal observations can reveal commitment timing invisible to trace/may** (T1, T11), but the result is observer-class dependent.

**What is not derived by these frameworks alone:**

- A spatial metric, lattice, fixed dimensionality, or neighbourhood geometry. Event structures give causal partial orders and conflict; bigraphs give chosen place/link graphs; topological distributed computing gives protocol-complex topology under a specific shared-memory model; none of these alone derives a physical metric.
- A unique global timeline or global commitment order. Schedules are multiple; global clocks/synchrony must be added.
- A unique observer-independent observational equivalence. Without `𝒪`, trace/failures/bisimulation/game/epistemic answers differ.
- Common knowledge in asynchronous unreliable or unbounded-delay settings. Under H&M assumptions it is impossible; bounded-delay/global-clock assumptions are extra resources.
- Event identities or independence relations from bare traces. They are structural inputs or require richer observations (T2, T3).

---

## 7. Open questions and candidate research directions for the program

1. **Observer-class invariance.** Can we classify which properties of computational spacetime are invariant across all reasonable observer classes (trace? failures? game? epistemic?) and which require a richer observer? T2 suggests concurrency requires non-interleaving observations; is there a minimal observer capability (event identity, refusal, strategy interaction) that makes causal structure identifiable?
2. **Local-commitment identifiability.** Given only local input/output histories and limited tests, when can the partial order of local commitments be inferred up to history-preserving equivalence? Which causal structures are observationally indistinguishable under all finite tests? T1/T2/T3/T9 provide obstructions; a general characterization is open.
3. **Non-interleaving may/must testing.** Develop a game/refusal semantics over event structures with compositionality, congruence, and decidability for finite systems. Does a non-interleaving version of De Nicola–Hennessy testing correspond to a natural equivalence between trace, failures, and history-preserving bisimulation? What is its relation to concurrent games (Abramsky–Melliès)?
4. **Event-based epistemic logic.** Standard interpreted systems index runs by `ℕ`; replace this by local event histories/configurations and ask: what is the model theory of `K_o`, `C_G`, `D_G` over event structures? Are there finite-model/decidability results? Does the extra structure yield new notions of "causal common knowledge" or "distributed causal knowledge"? How does it relate to Chandy–Misra's knowledg-gain theorem and to consistent cuts (Chandy–Lamport)?
5. **Coordinate/dimension measures.** Vector-clock dimension (Charron-Bost) and event-structure width/antichains are two candidate measures of coordination/concurrency complexity. Are they related to topological dimension in protocol complexes (Herlihy–Shavit) or to minimal numbers of communication links? When, if ever, do these measures correspond to a geometric dimension rather than a representation artifact?
6. **Dynamic architectures and bigraphs.** Fixed-process vector clocks fail under process creation/name mobility. What are the clock/knowledge invariants for π-calculus, mobile ambients, or bigraphical reactive systems? Can bigraph place/link graph structure be *recovered* from restricted observations, or is it always a chosen ontology?
7. **Synchronization cost.** Halpern–Moses shows global clock/known delay unlocks common knowledge; FLP/failure detectors show how partial synchrony unlocks consensus. Can one quantify the minimum synchronization assumption needed for a given observational/knowledge task, and compare that cost with causal graph depth/width? This is a promising bridge between epistemic logic and intrinsic spacetime resources.
8. **Game semantics for physical observers.** Standard game semantics assumes perfect strategies and language-specific restrictions. What happens if observer strategies are resource-bounded (finite memory, local information)? Does the induced equivalence interpolate between trace, failures, and bisimulation, and can it serve as a model of embedded observers with horizons?

---

## 8. Prior-art ledger (exact sources, versions, caveats)

The citations below were verified with web search/fetch/source-check. Where page/theorem numbers were available they are recorded; where an item is a survey or book without a single theorem number, the relevant scope is stated. URLs are given for primary pages/PDFs/DOIs.

### 8.1 Process algebra and concurrency

- Milner, *A Calculus of Communicating Systems*, LNCS 92, Springer, 1980. DOI `10.1007/3-540-10235-3` (book). CCS interleaving semantics.
- Milner, *Communication and Concurrency*, Prentice Hall, 1989. Book; standard CCS/bisimulation.
- Hoare, "Communicating sequential processes", *CACM* 21(8):666–677, 1978; *Communicating Sequential Processes*, Prentice Hall, 1985. Trace/failure/refusal semantics for CSP.
- Baeten and Weijland, *Process Algebra*, Cambridge Tracts in Theoretical Computer Science 18, CUP, 1990. ACP.
- Milner, Parrow and Walker, "A Calculus of Mobile Processes, I", *Information and Computation* 100(1):1–40, 1992, DOI `10.1016/0890-5401(92)90008-4`; Part II pp. 41–77. URL: `https://www.sciencedirect.com/science/article/pii/0890540192900084`.
- Cardelli and Gordon, "Mobile Ambients", *Theoretical Computer Science* 240(1):177–213, 2000, DOI `10.1016/S0304-3975(99)00231-5`. URL: `https://www.sciencedirect.com/science/article/pii/S0304397599002315`.
- Milner, "Bigraphical reactive systems: basic theory", UCAM-CL-TR-523, September 2001, 87 pp. URL: `https://www.cl.cam.ac.uk/techreports/UCAM-CL-TR-523.html`.
- Milner, *The Space and Motion of Communicating Agents*, CUP, 2009, 214 pp. URL: `https://www.cambridge.org/core/books/space-and-motion-of-communicating-agents/267A0C3F2DB68EF43E7158DB5A7016C3`.
- Plotkin, "A structural approach to operational semantics", DAIMI FN-19, Aarhus University, 1981; *Journal of Logic and Algebraic Programming* 60–61:17–139, 2004, DOI `10.1016/j.jlap.2004.05.001`.
- Winskel, "Event structures", in *Petri Nets: Central Models and Their Properties*, LNCS 255, Springer, 1987, pp. 325–392. PDF: `https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf`.
- Nielsen, Plotkin and Winskel, "Petri nets, event structures and domains, Part I", *Theoretical Computer Science* 13(1):85–108, 1981, DOI `10.1016/0304-3975(81)90112-2`.
- Mazurkiewicz, "Concurrent program schemes and their interpretations", DAIMI PB-78, Aarhus University, 1977. URL: `https://tidsskrift.dk/daimipb/article/view/7691`.
- Diekert and Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995. Trace theory standard reference.
- Rutten, "Universal coalgebra: a theory of systems", *Theoretical Computer Science* 249(1):3–80, 2000, DOI `10.1016/S0304-3975(00)00056-6`.
- Darondeau and Degano, "Causal trees: interleaving + causality", LNCS 469, Springer, 1990, pp. 239–255, DOI `10.1007/3-540-53479-2_10`; "Refinement of actions in event structures and causal trees", *Theoretical Computer Science* 118(1):21–48, 1993.
- Goltz and van Glabbeek, "Refinement of actions and equivalence notions for concurrent systems", *Acta Informatica* 37(4–5):229–327, 2001. URL: `https://www.research.ed.ac.uk/en/publications/refinement-of-actions-and-equivalence-notions-for-concurrent-syst/`.

### 8.2 Observational equivalences and testing

- De Nicola and Hennessy, "Testing equivalences for processes", *Theoretical Computer Science* 34(1–2):83–133, 1984, DOI `10.1016/0304-3975(84)90113-0`. PDF: `https://www.cmi.ac.in/~madhavan/courses/concurrency2019/literature/denicola-hennessy-tcs84.pdf`. Used: Definition 1.2.3 (may/must satisfaction), Proposition 1.2.4; Example 2.3.5 ("abstract away from when choices are made"); §6.3 (close but not identical to refusal-set model; empty acceptance set for divergence); Theorem 6.4.5, Theorem 6.4.9 (trace and failure-like characterisations for strongly convergent CCS agents), Corollary 6.2.6. Caveats: Section 6 comparisons restricted to strongly convergent agents; testing equivalence is observer-class defined; divergence matters.
- Hennessy and Milner, "Algebraic laws for nondeterminism and concurrency", *JACM* 32(1):137–161, 1985, DOI `10.1145/2455.2460`. PDF: `https://www.scss.tcd.ie/Matthew.Hennessy/pubs/old/HMjacm85.pdf`. HML characterizes strong bisimulation on image-finite LTSs.
- van Glabbeek, "The linear time—branching time spectrum I: The semantics of concrete, sequential processes", in *Handbook of Process Algebra*, Elsevier, 2001, pp. 3–99, DOI `10.1016/B978-044482830-9/50019-9`. Spectrum ordering; caveats about finite branching/concrete sequential processes and collapse on subclasses.
- de Frutos Escrig, Gregorio Rodríguez, Palomino and Romero Hernández, "Unifying the linear time-branching time spectrum of strong process semantics", *Logical Methods in Computer Science* 9(2:11):1–74, 2013, DOI `10.2168/LMCS-9(2:11)2013`. PDF: `https://lmcs.episciences.org/983/pdf`. Used: Figure 1 (spectrum order, p. 4), Definition 2.1 BCCSP, Definitions 4.11/4.12 linear observations, Definition 4.14, Propositions 4.15, 4.16, 4.18, 4.26, Examples 4.44 and 4.48 (`a(b+c)` vs `ab+ac` distinctions), Remark 4.41 image-finiteness caveat for infinite processes. Caveat: strong semantics only; finite BCCSP focus.
- Abramsky, "Observation equivalence as a testing equivalence", *Theoretical Computer Science* 53(2–3):225–241, 1987, DOI `10.1016/0304-3975(87)90065-X`. URL: `https://www.sciencedirect.com/science/article/pii/030439758790065X`.

### 8.3 Epistemic logic, clocks, distributed computing

- Fagin, Halpern, Moses and Vardi, *Reasoning About Knowledge*, MIT Press, 1995, ISBN 978-0-262-56200-3. URL: `https://mitpress.mit.edu/9780262562003/reasoning-about-knowledge/`. Interpreted systems, local states, runs, points, indistinguishability, knowledge; common and distributed knowledge.
- Halpern and Moses, "Knowledge and common knowledge in a distributed environment", *JACM* 37(3):549–587, 1990, DOI `10.1145/79147.79161`; revised expanded version arXiv:`cs/0006009v1` (2 Jun 2000), PDF: `https://arxiv.org/pdf/cs/0006009`. Used: Proposition 4, Corollary 6, Theorem 5 (NG1/NG2), Theorem 7 (NG2/NG1′), Theorem 8 (temporal imprecision), Theorem 9, Proposition 10, Theorem 11; remarks on exact `ε` delay and global clock. Caveats: relative to the paper's interpreted-system definitions/conditions; `|G| ≥ 2`; not blanket impossibility under guaranteed synchrony.
- Chandy and Misra, "How processes learn", *Distributed Computing* 1(1):40–52, 1986, DOI `10.1007/BF01843569`. PDF: `https://www.cs.utexas.edu/~misra/scannedPdf.dir/HowProcessLearn.pdf`. Knowledge-gain theorem; nested knowledge requires information flow through process chain.
- Herlihy and Shavit, "The topological structure of asynchronous computability", *JACM* 46(6):858–923, 1999, DOI `10.1145/331524.331529`. PDF: `https://www.cs.yale.edu/homes/aspnes/pinewiki/attachments/CS425%282f%29Schedule/HerlihyShavit1999.pdf`. Asynchronous Computability Theorem (chromatic subdivision + color-preserving simplicial map + carrier condition); shared-memory wait-free crash model.
- Herlihy, Kozlov and Rajsbaum, *Distributed Computing Through Combinatorial Topology*, Morgan Kaufmann, 2013, ISBN 978-0-12-404578-1. URL: `https://shop.elsevier.com/books/distributed-computing-through-combinatorial-topology/herlihy/978-0-12-404578-1`.
- Lamport, "Time, clocks, and the ordering of events in a distributed system", *CACM* 21(7):558–565, 1978, DOI `10.1145/359545.359563`. URL: `https://dl.acm.org/doi/pdf/10.1145/359545.359563`. Happens-before partial order; logical clocks totalize by arbitrary order.
- Fidge, "Timestamps in message-passing systems that preserve the partial ordering", *Proc. 11th Australian Computer Science Conference*, 1988, pp. 55–66. PDF: `https://www.cs.uky.edu/~manivann/cs570/Fidge.pdf`.
- Mattern, "Virtual time and global states of distributed systems", *Proc. Int. Workshop on Parallel and Distributed Algorithms*, 1988/1989, pp. 215–226. PDF: `https://homes.cs.washington.edu/~arvind/cs425/doc/mattern89virtual.pdf`.
- Charron-Bost, "Concerning the size of logical clocks in distributed systems", *Information Processing Letters* 39(1):11–16, 1991, DOI `10.1016/0020-0190(91)90055-M`. Worst-case `n` components for `n` processes when only `n` is known.
- Chandy and Lamport, "Distributed snapshots: determining global states of distributed systems", *ACM Transactions on Computer Systems* 3(1):63–75, 1985, DOI `10.1145/214451.214456`.
- Fischer, Lynch and Paterson, "Impossibility of distributed consensus with one faulty process", *JACM* 32(2):374–382, 1985, DOI `10.1145/3149.214121`. PDF: `https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf`.
- Chandra and Toueg, "Unreliable failure detectors for reliable distributed systems", *JACM* 43(2):225–267, 1996, DOI `10.1145/226643.226647`. PDF: `https://courses.csail.mit.edu/6.852/08/papers/CT96-JACM.pdf`.
- Herlihy and Wing, "Linearizability: a correctness condition for concurrent objects", *ACM TOPLAS* 12(3):463–492, 1990. PDF: `https://www.cs.columbia.edu/~wing/publications/HerlihyWing90.pdf`.
- Lamport, "How to make a multiprocessor computer that correctly executes multiprocess programs", *IEEE Transactions on Computers* C-28(9):690–691, 1979. PDF: `https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/How-to-Make-a-Multiprocessor-Computer-That-Correctly-Executes-Multiprocess-Programs.pdf`. Sequential consistency.

### 8.4 Game semantics

- Abramsky, "Semantics of interaction: an introduction to game semantics", *Proceedings of the 1996 CLiCS Summer School*, CUP, 1997, pp. 1–31. URL (author page/notes): `https://www.cs.ox.ac.uk/samson.abramsky/gsem/gs.pdf`.
- Abramsky and McCusker, "Game semantics", in *Computational Logic: Proceedings of the 1997 Marktoberdorf Summer School*, Springer, 1999, pp. 1–56. Listed on Abramsky's publication page: `https://www.cs.ox.ac.uk/samson.abramsky/pubsthematic.html`.
- Hyland and Ong, "On full abstraction for PCF: I, II, and III", *Information and Computation* 163(2):285–408, 2000, DOI `10.1006/inco.2000.2917`.
- Abramsky, Jagadeesan and Malacaria, "Full abstraction for PCF", *Information and Computation* 163(2):409–470, 2000, DOI `10.1006/inco.2000.2930`. URL: `https://www.sciencedirect.com/science/article/pii/S0890540100929304`.
- Abramsky and Melliès, "Concurrent games and full completeness", *LICS 1999*, pp. 431–442, DOI `10.1109/LICS.1999.782638`. URL: `https://lics.siglog.org/archive/1999/AbramskyMellis-ConcurrentGamesandF.html`. Full completeness for MALL, not a general concurrent-language full-abstraction theorem.

### 8.5 Observer-relative and adjacent formalisms

- Rovelli, "Relational quantum mechanics", *International Journal of Theoretical Physics* 35:1637–1678, 1996, arXiv:`quant-ph/9609002`. URL: `https://arxiv.org/abs/quant-ph/9609002`. [Speculation/analogy only for this lane.]
- Abramsky and Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality", *New Journal of Physics* 13:113036, 2011, DOI `10.1088/1367-2630/13/11/113036`, arXiv:`1102.0264`. URL: `https://arxiv.org/abs/1102.0264`. [Established in its domain; analogy/speculation for computational spacetime.]

---

## 9. Summary for synthesis

### Findings

1. **No canonical behavioral equivalence.** Trace/may, failures/refusals, readiness, must testing, bisimulation, history-preserving bisimulation, game/strategy, and epistemic equivalences are all observer-class relative and disagree on small finite systems. The unifying schema `R ≡_Ω R'` (Definition 3.6) makes this explicit; choosing `Ω` is part of any necessity claim.
2. **Interleaving semantics loses spacetime-relevant structure.** Under action-labelled interleaving semantics, `a ∥ b` and `a.b + b.a` are isomorphic/strongly bisimilar and have the same prefix-closed trace language `{ε, a, b, ab, ba}` (completed traces `{ab, ba}`), yet differ in concurrency/conflict. Even strong bisimulation cannot recover concurrency from interleaving LTSs.
3. **Trace/may equivalence loses local commitment timing.** `P = a.b + a.c` and `Q = a.(b+c)` are trace/may equivalent but separated by failures, readiness, bisimulation, and the D&H must condition. Commitment timing is observer-dependent, not intrinsic to completed traces.
4. **Local commitments give a partial order, not a global order.** A finite acyclic union of local orders and message causality always has at least one schedule; nontrivial concurrency gives multiple linear extensions. Local orders plus messages can form causal cycles (T5) that make a proposed realization inconsistent.
5. **Local clocks cannot compare concurrent events.** Scalar clocks order concurrent events spuriously; vector clocks exactly recover causality but need a coordinate per fixed process in the worst case (Charron-Bost 1991); neither inference is derived from behavior alone.
6. **Epistemic knowledge is model-relative.** The finite 3-world model has mutual knowledge `E p` without `E E p` or common knowledge `C p`. Halpern–Moses show unreliable/unbounded-delay communication cannot create common knowledge, and temporal imprecision leaves only time-0 common knowledge; known delivery bounds/global clocks are extra epistemic resources. FLP/failure detectors show analogous resource thresholds for consensus.
7. **Non-interleaving and game/observer frameworks are necessary for richer structure.** Event structures, causal trees, history-preserving equivalences, concurrent games, and local-history epistemic models can represent concurrency/commitment timing, but their definitions carry additional primitives (event identities, conflict/independence, observer strategies, local state maps) and do not automatically yield metric geometry.

### Surprises

- **The same action-labelled LTS can represent both true concurrency and nondeterministic sequential choice** (T2). This is a much sharper obstruction than trace equivalence alone, because even branching-time bisimulation fails to see concurrency in interleaving semantics.
- **The independence relation is not a property of a word language** (T3): `{ab,ba}` is one concurrent trace under `(a,b) ∈ I` and two sequential traces under `(a,b) ∉ I`. Any "causal geometry" recovered from traces must specify or infer `I`.
- **Testing equivalences abstract from when choices are made** (D&H Example 2.3.5), yet the D&H must condition on strongly convergent CCS still separates precommitment from delayed choice in our finite example. The observer class/divergence convention is doing real work; it is not a technical footnote.
- **Common knowledge is an all-or-nothing threshold resource.** A known exact delay `ε` or a common global clock can turn an unattainable epistemic state into an attainable one (H&M remarks), while arbitrarily high but uncertain finite bounds do not. This suggests spacetime/organization theorems should quantify over synchronization assumptions rather than assume or exclude a global clock globally.
- **Topological distributed computing demonstrates a genuine computation→topology bridge** (Herlihy–Shavit ACT), but only inside a strongly specified shared-memory wait-free crash model. It is a proof of concept that computational constraints can force topological invariants, not a general derivation of spatial geometry.

### Open questions

1. What is the minimal observer capability (event identity? refusal? strategy interaction? local histories?) needed to identify causal/commitment structure up to a natural history-preserving equivalence?
2. Can non-interleaving may/must testing be made compositional and decidable, and how does it relate to concurrent games and history-preserving bisimulation?
3. What is the right event-based epistemic logic without `ℕ`-indexed runs? Does it yield decidable finite model theory and new notions of causal common knowledge? How does it relate to Chandy–Misra knowledge gain and consistent cuts?
4. Are vector-clock dimension, event-structure width, and protocol-complex topological dimension related, or do they measure fundamentally different resources? Which could plausibly count as intrinsic "coordination dimension"?
5. How do dynamic process creation and name mobility (π-calculus/bigraphs/ambients) change clock dimension, observer knowledge, and the possibility of recovering place/link structure from observations?
6. Can synchronization cost (minimum known delay bound/clock/failure-detector strength) be characterized as a function of a causal or epistemic task, and compared with causal depth/concurrency width?

---

## Appendix A. Exact finite verification transcript

These checks were executed with Python 3 using only exact set/permutation enumeration (no floating point, no randomness). They verify the finite claims in §5; the definitions in the memo are sufficient to replay them. The script did not write to the repository; only this memo file was edited.

Key outputs:

```text
T1 P=a.b+a.c, Q=a.(b+c):
  traces(P) = traces(Q) = [(), ('a',), ('a','b'), ('a','c')]
  traces equal: True
  strong bisimilar: False
  failures(P) - failures(Q) includes:
    ('a','b'), ('a','c'), ('a','ab'), ('a','ac')   [where tuples are (trace, refused set)]
  failures(Q) - failures(P): []
  after 'a', finite L:
    L={b}:   P must-L = False, Q must-L = True
    L={c}:   P must-L = False, Q must-L = True
    L={b,c}: P must-L = True,  Q must-L = True

T2 a||b vs a.b+b.a:
  traces both: [(), ('a',), ('a','b'), ('b',), ('b','a')]
  strong bisimilar in action-labelled interleaving LTS: True

T4 linear extension counts (finite posets, exact permutations):
  chain3 (a<b<c): 1  ['abc']
  V (a<b, a<c): 2  ['abc','acb']
  antichain2: 2  ['ab','ba']
  antichain3: 6  ['abc','acb','bac','bca','cab','cba']
  two disjoint chains (a<b, c<d): 6 ['abcd','acbd','acdb','cabd','cadb','cdab']

T5 6-event local-order/message cycle:
  nodes=6, Kahn topological order=[], acyclic=False
  cycle: r1 -> c1 -> s1 -> r2 -> c2 -> s2 -> r1

T6 3-world S5 model:
  w0: p=True, E p=True, E E p=False, C p=False, reachable={w0,w1,w2}
  w1: p=True, E p=False, E E p=False, C p=False
  w2: p=False, E p=False, E E p=False, C p=False

T8 scalar vs vector clocks (p1: a then b; p2: c; no messages):
  scalar L: a=1, b=2, c=1
  L(c) < L(b) while b and c are concurrent: True
  vector V: a=(1,0), b=(2,0), c=(0,1)
  V(a)<V(b): True; V(a)||V(c): True; V(b)||V(c): True

T9 local views of independent x,y:
  r_pq: view_p=('x',), view_q=('y',)
  r_qp: view_p=('x',), view_q=('y',)
  same p-view=True, same q-view=True
```

**Python check (compact, exact):**

```python
from itertools import permutations

# LTS representation: state -> list of (label, next_state)
def traces(L, start='0'):
    out, stack = set(), [(start, ())]
    while stack:
        s, w = stack.pop()
        out.add(w)
        for a, t in L.get(s, []):
            stack.append((t, w + (a,)))
    return out

def bisim(L1, L2, s1='0', s2='0'):
    S1 = {s1} | {t for tr in L1.values() for _, t in tr}
    S2 = {s2} | {t for tr in L2.values() for _, t in tr}
    R = {(a, b) for a in S1 for b in S2}
    while True:
        new = set()
        for a, b in R:
            t1, t2 = L1.get(a, []), L2.get(b, [])
            ok = all(any(lab == lab2 and (x, y) in R for lab2, y in t2) for lab, x in t1)
            ok = ok and all(any(lab == lab2 and (x, y) in R for lab2, x in t1) for lab, y in t2)
            if ok: new.add((a, b))
        if new == R: return (s1, s2) in R
        R = new

P = {'0': [('a','pb'), ('a','pc')], 'pb': [('b','end')], 'pc': [('c','end')], 'end': []}
Q = {'0': [('a','q')], 'q': [('b','end'), ('c','end')], 'end': []}
assert traces(P) == traces(Q) == {(), ('a',), ('a','b'), ('a','c')}
assert bisim(P, Q) is False

C = {'0': [('a','ca'), ('b','cb')], 'ca': [('b','end')], 'cb': [('a','end')], 'end': []}
D = {'0': [('a','db'), ('b','da')], 'db': [('b','end')], 'da': [('a','end')], 'end': []}
assert traces(C) == traces(D) == {(), ('a',), ('b',), ('a','b'), ('b','a')}
assert bisim(C, D) is True

# Linear extensions
def lin_ext(rel, elems):
    return [''.join(p) for p in permutations(elems)
            if all(p.index(a) < p.index(b) for a, b in rel)]
assert len(lin_ext([('a','b'),('b','c')], 'abc')) == 1
assert len(lin_ext([('a','b'),('a','c')], 'abc')) == 2
assert len(lin_ext([], 'ab')) == 2
assert len(lin_ext([], 'abc')) == 6
assert len(lin_ext([('a','b'),('c','d')], 'abcd')) == 6

# Cycle test (Kahn)
def acyclic(nodes, edges):
    indeg = {v: 0 for v in nodes}
    adj = {v: [] for v in nodes}
    for u, v in edges:
        adj[u].append(v); indeg[v] += 1
    q = [v for v in nodes if indeg[v] == 0]; seen = 0
    while q:
        u = q.pop(); seen += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    return seen == len(nodes)
edges = [('r1','c1'),('c1','s1'),('r2','c2'),('c2','s2'),('s1','r2'),('s2','r1')]
assert acyclic(sorted({x for e in edges for x in e}), edges) is False

# Kripke model check
W = ['w0','w1','w2']
p_true = {'w0': True, 'w1': True, 'w2': False}
part = {'A': [{'w0'}, {'w1','w2'}], 'B': [{'w0','w1'}, {'w2'}]}
def cell(ag, w): return next(c for c in part[ag] if w in c)
def K(ag, f, w): return all(f(x) for x in cell(ag, w))
def Ep(w): return all(K(ag, p_true.__getitem__, w) for ag in 'AB')
def E2p(w): return all(K(ag, Ep, w) for ag in 'AB')
def reach(w):
    seen, st = {w}, [w]
    while st:
        x = st.pop()
        for ag in 'AB':
            for y in cell(ag, x):
                if y not in seen: seen.add(y); st.append(y)
    return seen
assert p_true['w0'] and Ep('w0') and not E2p('w0') and not all(p_true[x] for x in reach('w0'))

# Vector/scalar clock witness
V = {'a': (1,0), 'b': (2,0), 'c': (0,1)}
lt = lambda x, y: all(i <= j for i, j in zip(x, y)) and x != y
assert lt(V['a'], V['b']) and not lt(V['a'], V['c']) and not lt(V['c'], V['a'])
assert not lt(V['b'], V['c']) and not lt(V['c'], V['b'])
print("ALL FINITE CHECKS PASSED")
```

The `failures(P) - failures(Q)` result uses the standard stable-state definition: `(s, X)` is a failure if after trace `s` the process can be in a state where no action in `X` is enabled. In T1 this includes `('a','b')` and `('a','c')` (plus supersets containing `a` when `a` is not enabled after `a`), and does not include any failures unique to `Q`.

---

## Appendix B. Notation and reading guide

- `+` in CCS/LTS examples is nondeterministic choice; `a.b` is prefixing; `a ∥ b` denotes parallel composition with independent actions (interleaving product) unless event-structure configuration semantics is explicitly intended.
- `Fail(P)` = set of failures `(s, X)`; `Traces(P)` = set of finite action words.
- `E_G` = "everyone in `G` knows"; `C_G` = common knowledge; `D_G` = distributed knowledge (pooled local states, not necessarily communicated).
- `𝔈_conc`, `𝔈_choice`, `P`, `Q`, `T_any`, `T_b` refer to the concrete systems in §5.
- `≤` is the event-structure causal partial order; `#` is conflict; `<_p` is a local commitment order; `≺_K` is the transitive closure used for consistency; `≺_o` is the observer's known causal order (Definition 3.8).
- "May" = existential over computations; "must" = universal over maximal computations, with divergence explicitly counted as non-success unless stated otherwise.
