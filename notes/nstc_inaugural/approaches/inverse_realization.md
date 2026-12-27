# Inverse Realization: Foundations of a Clock-Free, Primitive-Relative Inverse Theory

*Inaugural-cycle foundational memo. Lane: `notes/nstc_inaugural/approaches/inverse_realization.md`. Additive; no other repository file is modified.*

**Status and provenance discipline.**
This memo distinguishes four kinds of content:

1. **Established literature.** Sources were checked with `web_search`/`fetch_content` and, in one case, `source_check`. Verification level is recorded per source in §10: *full-text excerpt fetched* (e.g. Finkbeiner–Schewe LICS 2005, Schewe–Finkbeiner LOPSTR 2006, Zielonka 1987), *metadata + abstract verified*, or *metadata only*. One `source_check` query returned only secondary lecture notes and was graded low-confidence by the tool; no claim below rests on it.
2. **Inherited `causal-fabric` results.** These were inspected at manuscript/errata level (Round 26–37 files named in §8); their Python and Lean artifacts were not re-executed by this lane.
3. **Independent lane pilot.** I wrote and ran throw-away exact-enumeration scripts in `/tmp/nstc_inv/` (Python integers and tuples only; no floating point) and report exact outputs in Appendix A. Because this lane owns only this memo, the pilot code is not committed; §7 specifies the lab deliverable that would supersede it.
4. **New formulations and speculation.** Definitions, the certificate calculus, and the IR-2 experiment proposal are new formulations for this program; they are not claimed as theorems of the literature and no priority is claimed. Open questions are labelled.

---

## 0. Executive summary

The inverse problem studied here is:

> Given a finite observable behavior datum (or the total behavior of a finite-state system) and a declared class of admissible physical primitives, characterize the space of causal architectures that realize it, what properties are identifiable, what is merely interchangeable, which realizations are minimal or Pareto-optimal, what finite certificates support positive or negative claims, and how observer-equivalence classes depend on the observation protocol.

The memo makes the following load-bearing moves.

1. **Relativize the inverse problem to a *primitive frame*.** There is no frame-free answer to “what architectures realize this behavior?” A frame declares the candidate architecture class, the operational semantics (with **no global clock**), the admissible compositions/contexts, the observation protocol, the cost vector and its accounting conventions, and the structural equivalence used to identify presentations. Changing the frame can change feasibility, identifiability, Pareto frontiers, and even whether components are distinguishable.
2. **Define the realization fiber and the identifiability envelope.** For behavior \(\mathcal O\) and frame \(\mathfrak P\), let \(\mathcal F_{\mathfrak P}(\mathcal O)\) be the set of admissible architectures (modulo declared isomorphism) whose observable behavior is \(\mathcal O\). A property \(\Phi\) is identifiable exactly when \(\Phi\) is constant on this fiber; otherwise its *ambiguity set* \(\Phi(\mathcal F_{\mathfrak P}(\mathcal O))\) is the correct output, together with a witness pair. Identifiability is relative to the protocol, horizon, primitive class, and any declared cost bound or minimality selection.
3. **Separate identifiability from interchangeability.** In-situ behavioral equivalence (same behavior from the initial configuration under one protocol) is weaker than contextual/interface equivalence (same behavior in every declared context). Neither implies architectural isomorphism, and an identifiable property does not imply a unique architecture. Charged recodings and interface guard readiness are part of this distinction.
4. **Minimality is cost- and refinement-relative.** Scalar state-count minimization in the deterministic sequential total-behavior class is classical and has a unique least quotient up to initial-state-preserving isomorphism. In multi-component/asynchronous and multi-objective frames, least elements need not exist, Pareto frontiers can be non-singleton, componentwise minima can be incompatible, and multiple non-isomorphic realizations can share the same minimal cost profile. The inherited Round-30 shared-chain family, Round-32 projection counterexample, Round-34 correlation premium, and the pilot witnesses below are exact finite instances.
5. **Certificates are typed and scope-bounded.** Positive realization, behavioral-equivalence, non-identifiability, non-interchangeability, invariant lower-bound, and exhaustive-bounded-exclusion certificates prove different things. A finite-horizon replay never proves total-behavior equivalence; a residual lower bound bounds global reachable configurations, not individual component counts; absence of a found witness is not a proof of impossibility; and exhaustive exclusion is valid only inside its declared finite box and canonicalization.
6. **Observer-equivalence classes are protocol quotients, not architecture isomorphism classes.** Refining an observer family can only shrink equivalence classes and can only make more properties identifiable; restricting ports or actions can merge behavior classes. In the exact pilot frame, the same 13,584 trimmed architectures collapse to 6,768 behavior classes under full observation, 980 under observing only component 0, 56 under testing only action `a`, and 12 under both restrictions. A finite-horizon observer needs horizon 5 to separate all total behaviors in this bounded domain; horizons 1–4 leave exact ambiguities.
7. **Scope correction to working conjecture C1 in the program synthesis note.** The claim that every admissible finite causal behavior has a canonical minimal deterministic realization unique up to initial-state-preserving isomorphism is true for the classical sequential deterministic total-behavior frame, but false as a general claim across component architectures. Under labeled local-state-count costs, exact pilot fibers yield Pareto tradeoffs; under a singleton profile, non-isomorphic same-profile minimal realizations occur; and classical asynchronous-automata theory already shows minimum uniqueness depends on the concurrency/dependence structure (Bruschi–Pighizzini–Sabadini 1988).
8. **Concrete experiment proposal.** §7 defines **IR-2**, a tiny exact inverse-realization atlas over 2-component, 1-bit-output, bounded-state asynchronous machines with multiple participant patterns and observation protocols, together with pre-registered predictions, certificate schemas, an independent verifier, and a blinded architecture-inference stage. The pilot in Appendix A already establishes feasibility (13,584 canonical architectures and 6,768 behaviors in about 8 seconds of exact enumeration in this environment).

---

## 1. Given objects, primitive frames, and the clock-free core

### 1.1 Two readings of “finite observable behavior”

The phrase *finite observable behavior* is used in two materially different ways and must not be conflated:

* **(H) Finite-horizon/partial observation datum.** A finite prefix-closed set of test words \(W\subset A_{\mathrm{obs}}^*\) with recorded outcomes. This is the typical experimental situation and never determines total behavior without a promise class (state bound, candidate set, or equivalence oracle).
* **(T) Total behavior of a finite-state architecture.** The full behavior tree, finitely presentable up to residual equivalence for finite deterministic systems. This is the classical automaton-realization setting and supports exact quotient/minimality theorems within declared classes.

A statement “behavior determines architecture” without qualification is therefore ambiguous. Every claim in this memo declares whether it is about (H) or (T).

### 1.2 Observation object and protocol

**Definition 1.1 (Observation protocol and behavior object).**
An *observation protocol* \(\mathsf{Obs}\) fixes:

1. a finite set \(A_{\mathrm{obs}}\) of testable/observable action labels (possibly a subset of the architecture's full action alphabet);
2. an outcome alphabet \(Y_{\mathrm{obs}}\) and a visible-output map from global configurations (or events/cuts) to \(Y_{\mathrm{obs}}\);
3. whether refusal/disabledness is recorded as an explicit outcome \(\bot\) or only as absence of a successful continuation;
4. how concurrency is presented: as a linear action word, as a Mazurkiewicz trace / labeled causal partial order (independent occurrences identified), as a refusal-aware branching tree, or as observations at declared cuts;
5. the test discipline: active queries, passive traces, reset oracle, finite horizon \(L\), cut-sampling protocol, etc.

Given \(\mathsf{Obs}\) and an architecture \(M\), the *behavior object* is
\[
\mathrm{Beh}_{\mathsf{Obs}}(M) \;\in\; \mathcal B_{\mathsf{Obs}},
\]
the rooted, prefix-closed, labeled behavior tree of all \(\mathsf{Obs}\)-visible finite histories. A behavior datum is *finite-horizon* if only words \(|w|\le L\) (or a finite prefix-closed \(W\)) are recorded, and *total* if all test words in \(A_{\mathrm{obs}}^*\) are recorded. For a deterministic architecture, a behavior tree has at most one child per testable action label.

In the pilot (§7, Appendix A): \(A_{\mathrm{obs}}=\{a,b\}\); outcome at a configuration is the ordered pair of local bits; a disabled action emits \(\bot=(\mathrm{D},\mathrm{D})\) and leaves the configuration unchanged; all words are tested; thus the total behavior is a complete deterministic Moore/Mealy-type tree over all finite words.

### 1.3 Primitive frame

**Definition 1.2 (Admissible physical primitive frame).**
A *primitive frame* is a record
\[
\mathfrak P \;=\; \bigl(\mathcal A_{\mathfrak P},\; \mathrm{Beh}_{\mathfrak P},\; \mathrm{Cost}_{\mathfrak P},\; \mathrm{Adm}_{\mathfrak P},\; \simeq_{\mathfrak P},\; \mathcal C_{\mathfrak P},\; \mathsf{Obs}_{\mathfrak P}\bigr)
\]
where:

* \(\mathcal A_{\mathfrak P}\) is a class of finite architectures/presentations;
* \(\mathrm{Beh}_{\mathfrak P}:\mathcal A_{\mathfrak P}\to\mathcal B_{\mathsf{Obs}_{\mathfrak P}}\) is the operational semantics;
* \(\mathrm{Adm}_{\mathfrak P}\) declares admissibility conditions: finiteness, determinism, local causality, reachability/trim conventions, acyclicity of wiring, channel semantics, no global clock, and any liveness/fairness assumptions;
* \(\mathrm{Cost}_{\mathfrak P}:\mathcal A_{\mathfrak P}\to \mathbb N_{\ge0}^{d}\cup\{\infty\}^{d}\) is a vector of charged resources with declared conventions;
* \(\simeq_{\mathfrak P}\) is the declared structural equivalence (isomorphism up to a declared relabeling group, e.g. state names and possibly component permutations);
* \(\mathcal C_{\mathfrak P}\) is a class of contexts/interface compositions with holes, used to define contextual interchangeability (Definition 3.1).

A frame is *clock-free* if its semantics is generated by local states, local partial transitions, and finite set-valued actions with participants as in Definition 1.3, with no global clock/tick, no simultaneous update of unrelated components, and no external scheduler as a primitive. A frame that declares synchronous rounds or a global update step adds an explicit primitive and must be labelled accordingly; theorem transfers between synchronous and asynchronous frames require separate justification (see §10, distributed synthesis).

### 1.4 Clock-free finite asynchronous architecture frame \(\mathfrak P_0\)

The memo's concrete core frame is a deterministic finite asynchronous architecture in the sense of Zielonka (1987), extended with local outputs and partial guards. It is deliberately a *specialization*; other frames can be plugged into the definitions above.

**Definition 1.3 (Frame \(\mathfrak P_0(k,N,\mathrm{pt})\)).**
Fix a finite set of labeled components \(I=\{0,\dots,k-1\}\), a finite action alphabet \(A\), and a participation map
\[
\mathrm{pt}:A\to 2^I\setminus\{\emptyset\},\qquad A_i:=\{a\in A : i\in\mathrm{pt}(a)\}.
\]
An architecture \(M\) consists of, for each \(i\in I\):

* a finite nonempty local state set \(S_i\);
* an initial state \(s_i^0\in S_i\);
* a local output set \(O_i\) and output map \(o_i:S_i\to O_i\);
* a partial local transition function \(\delta_i:S_i\times A_i\rightharpoonup S_i\).

The *global configuration set* is \(G(M)=\prod_{i\in I}S_i\) with initial configuration \(s^0=(s_i^0)\). For a configuration \(c\) and action \(a\in A\):

* \(a\) is *enabled* at \(c\) iff \(\delta_i(c_i,a)\) is defined for every \(i\in\mathrm{pt}(a)\);
* firing \(a\) updates participants \(c'_i=\delta_i(c_i,a)\) and leaves nonparticipants unchanged: \(c'_i=c_i\) for \(i\notin\mathrm{pt}(a)\).

The *reachable configuration set* \(R(M)\subseteq G(M)\) is the least set containing \(s^0\) and closed under enabled firings. A *run* is a finite word \(w=a_1\cdots a_m\) such that every prefix step is enabled. A *trim normal form* restricts local states to projections of \(R(M)\) and removes never-exercised guards (Lemma 4.4). The local state bound is \(|S_i|\le N\); cost vectors may record \(|S_i|\), \(\sum_i |S_i|\), \(|R(M)|\), \(\prod_i |S_i|\), bits \(\sum_i\lceil\log_2 |S_i|\rceil\), and transition-table entries.

**Derived causality, not a global clock.** A run \(w=a_1\cdots a_m\) generates a labeled event poset: event occurrences \(e_1,\dots,e_m\) with labels \(\ell(e_t)=a_t\); occurrences sharing a participant are ordered by their order along that participant's local chain; the causal order \(\preceq_w\) is the transitive closure of these local orders. Two occurrences on disjoint participant sets are concurrent (incomparable). This is precisely the Mazurkiewicz trace dependence
\[
aDb \iff \mathrm{pt}(a)\cap\mathrm{pt}(b)\ne\emptyset
\]
(and equal actions are dependent). The causal history of a run is the labeled poset \((E,\preceq_w,\ell)\); two linearizations of the same poset are the same trace. Objective time-coordinates are absent. Derived notions include:

* **local commitment count** \(t_i(w)=|\{t: i\in\mathrm{pt}(a_t)\}|\) (number of local passes of component \(i\));
* **causal depth** \(\max\{\text{chain length in }(E,\preceq_w)\}\);
* **cut** of a causal history: a downset of \((E,\preceq_w)\); a global snapshot is a cut chosen by a protocol, not a clock tick (Chandy–Lamport 1985; Mattern 1993).

If a frame adds a synchronous global round or a shared wall-clock, that is a declared additional primitive, and all clock-free conclusions are to be re-derived rather than assumed.

**Remark 1.4 (Pilot specialization).** The pilot frame is \(\mathfrak P_0(2,2,\{(a,\{0,1\}),(b,\{0,1\})\})\): two labeled components, two actions both shared by both components, local state bound 2. In this frame the dependence relation is universal, so there are no independent action occurrences; it is a clock-free rendezvous frame with degenerate concurrency, not a test of commutation. The IR-2 proposal (§7) adds mixed and private participation frames where independent actions actually commute.

### 1.5 Resource and assumption accounting

The following table is the standing accounting checklist for any inverse-realization claim. The second column is the default convention used in \(\mathfrak P_0\)/pilot; any deviation must be stated in the frame and in certificates.

| Item | Default convention in this memo and pilot | Alternate or hidden convention that must be declared |
|---|---|---|
| Components | Labeled indices \(I\); outputs observed as an ordered tuple | Unlabeled components or permutation quotient; anonymous processes; dynamic creation; address bits |
| Local states | Reachable local states only; dead states removed by reachability | Raw table rows including unreachable/dead states; uninitialized states; hidden caches |
| State encoding | Cardinality \(|S_i|\) and bits \(\lceil\log_2 |S_i|\rceil\) reported separately | Encoding efficiency, variable-length codes, output/state sharing, code tables |
| Local transition/guard table | Partial \(\delta_i\), undefined = disabled; table entries counted only for declared observable/trim entries | Full totalized transition tables, stutter flags, phantom unexercised guards, table storage |
| Global state | \(G(M)=\prod_i S_i\); reachable configurations \(R(M)\); \(|R(M)|\le\prod_i |S_i|\) | Product cardinality vs reachable cardinality vs per-component counts; don't conflate |
| Action alphabet / wiring | \(A\) and participation \(\mathrm{pt}\) fixed and declared; topology is part of the architecture | Unknown topology; reconfigurable wiring; broadcast vs point-to-point; port labels |
| Communication | Shared action/rendezvous is one atomic event involving its participants | Message channels: FIFO vs unordered, bounded/unbounded buffers, delays, loss, duplication, in-transit storage |
| Shared memory | None in \(\mathfrak P_0\) | Atomic registers vs non-atomic; read/write counts; consensus power (Herlihy 1991); locking/synchronization |
| Scheduling | No free scheduler: any enabled action may be fired; finite safety traces need no fairness | Fairness assumptions for liveness; adversarial scheduler; full scheduler vs scheduler-independent semantics |
| Time | No global clock; local pass counts and poset height are derived | Synchronous ticks, global rounds, wall-clock latency, signal propagation distances |
| Initialization | Initial local states declared; switching-on events not counted by default | Precharged states/bits, reset oracles, initialization protocols, start-up events (must be charged) |
| Recoding / translation | No free relabeling; state-dependent relabeling tables, recoder state and delay are charged | Fixed-input conjugacy, state-dependent input relabeling, causal invertible recoding (see Round 27 R1–R7) |
| Dead/phantom structure | Pilot: reachable-only + trim normal form; both raw and trim counts should be reported | If physical tables count all entries, trim form is not the right cost; also trim is not preserved under module contexts |
| Observer/test protocol | Declared separately: visible actions/ports, refusal observability, horizon, reset, concurrency presentation | Cost of observer experiments, number of tests, oracle quality, hidden test channels |
| Randomness | Deterministic only | Random bits, shared/private coins, probabilistic behavior, seeds, statistical tolerance |
| Geometry | None assumed | Lattice, metric, dimension, embedding, signal-distance metric, locality radius |
| Liveness | Not covered by finite trace safety claims | Fairness, termination, infinite traces, ω-regular objectives; undecidability boundaries apply |

**No hidden geometry or clock.** No spatial lattice, metric, dimension, preferred foliation, global tick, or universal “now” is used. The only order in \(\mathfrak P_0\) is generated by local transitions and participant action dependencies; cuts and snapshots are protocol-relative. Physical geometry is out of scope for this memo (it would require additional declared locality/neighborhood/metric assumptions; the program brief's warnings apply).

---

## 2. The space of causal architectures and the realization fiber

### 2.1 Realization fiber

**Definition 2.1 (Realization fiber and feasibility).**
For a frame \(\mathfrak P\), observation protocol \(\mathsf{Obs}\), and behavior datum \(\mathcal O\in\mathcal B_{\mathsf{Obs}}\), define the *realization fiber*
\[
\mathcal F_{\mathfrak P}(\mathcal O)
\;:=\;
\bigl\{\, M\in\mathcal A_{\mathfrak P} : \mathrm{Adm}_{\mathfrak P}(M),\ \mathrm{Beh}_{\mathsf{Obs}}(M)=\mathcal O \,\bigr\}\big/\simeq_{\mathfrak P}.
\]
The behavior is *realizable* (or feasible) in the frame if the fiber is nonempty. When a cost bound \(b\in\mathbb N^d\) is declared, write \(\mathcal F_{\mathfrak P,\le b}(\mathcal O)\) for the subset with \(\mathrm{Cost}(M)\le b\). When \(\mathcal O\) is finite-horizon, equality means agreement on the recorded test tree; when \(\mathcal O\) is total, equality means equality on all test words (equivalently, for deterministic finite systems, equality of canonical reachable residual presentations).

An architecture is a *presentation*; its isomorphism class \( [M]_{\simeq_\mathfrak P}\) is the declaring frame's identity object. Behavioral equivalence is a quotient of isomorphism classes via \(\mathrm{Beh}\); schematic stratification:
\[
\mathcal A_{\mathfrak P}
\;\xrightarrow{\ \simeq_{\mathfrak P}\ }\;
\mathcal A_{\mathfrak P}/\!\simeq_{\mathfrak P}
\;\xrightarrow{\ \mathrm{Beh}_{\mathsf{Obs}}\ }\;
\mathcal B_{\mathsf{Obs}}/\text{total-behavior equality}
\;\xrightarrow{\ \mathrm{Cost}_{\mathfrak P}\ }\;
\mathbb N^{d}\cup\{\infty\}^{d}.
\]

### 2.2 Architecture isomorphism, contextual equivalence, and charged recoding

**Definition 2.2 (Structural isomorphism \(\simeq\)).** In \(\mathfrak P_0(k,N,\mathrm{pt})\), a component-label-preserving isomorphism from \(M\) to \(M'\) is a family of bijections \(f_i:S_i\to S'_i\) fixing initial states, preserving outputs, and satisfying
\[
f_i(\delta_i(s,a))=\delta'_i(f_i(s),a)\quad\text{whenever }\delta_i(s,a)\text{ is defined},
\]
with undefinedness preserved, and respecting the declared participation map. An *unlabeled* frame additionally permits a permutation of \(I\) preserving \(\mathrm{pt}\); an *anonymous* frame may quotient further. In the pilot, components are labeled and \(|S_i|\le2\) with initial state fixed, so there is no nontrivial initial-preserving local relabeling for \(n_i=2\).

**Definition 2.3 (In-situ equivalence and contextual equivalence).**
Fix a behavior protocol \(\mathsf{Obs}\) and a class \(\mathcal C\) of contexts (architectures with a hole and declared composition semantics).

* \(M\) and \(M'\) are *in-situ behaviorally equivalent* (at protocol \(\mathsf{Obs}\)) if \(\mathrm{Beh}_{\mathsf{Obs}}(M)=\mathrm{Beh}_{\mathsf{Obs}}(M')\) from their initial configurations.
* \(M\) and \(M'\) are *contextually interchangeable* w.r.t. \(\mathcal C\), written \(M\equiv_{\mathcal C} M'\), if for every \(C\in\mathcal C\),
  \[
  \mathrm{Beh}_{\mathsf{Obs}}(C[M])=\mathrm{Beh}_{\mathsf{Obs}}(C[M']).
  \]
  This is a congruence whenever \(\mathcal C\) is composition-closed.

In a deterministic sequential machine class with complete behavior, equal total behavior is a right congruence (Nerode 1958; Moore 1956; Rutten 2000), so in-situ and contextual equivalence coincide for the usual parallel/serial context classes under suitable interface semantics. In component/asynchronous frames with partial guards, standalone behavior does not determine interface readiness outside the sampled wiring: a local transition that is never exercised in the closed architecture can become observable if the component is placed in a context that enables it. Hence contextual interchangeability is strictly stronger than in-situ equivalence in general. This is exactly why:
* the trim normal form of Lemma 4.4 preserves closed-architecture behavior but is **not** a congruence for module substitution;
* a trace-only observer is generally not a congruence for nondeterministic parallel composition (Milner 1980; Hennessy–Milner 1985; van Glabbeek 2001); refusal-aware/bisimulation-style observer equivalences are needed for compositional replacement;
* the program's inherited shift-vs-cumulative recoding case (Round 27) requires care: equal state count and transition incidence do not imply fixed-input conjugacy; equivalence is restored only under state-dependent input-edge relabeling or a causal recoder, whose state, delay, and table cost must be charged (R3/R4 in the inherited hierarchy).

**Four distinct relations** (none should be conflated):
\[
\text{isomorphism }\cong
\;\Longrightarrow\;
\text{contextual interchangeability }\equiv_{\mathcal C}
\;\Longrightarrow\;
\text{in-situ behavioral equivalence }\equiv_{\mathsf{Obs}},
\]
with cost-profile equality an orthogonal equivalence. None of the reverse implications holds in general:
* in-situ equivalent but not contextually interchangeable: hidden guard/interface behavior matters in a different wiring; trace-equivalent nondeterministic processes may fail bisimulation (classical, van Glabbeek 2001);
* in-situ equivalent, non-isomorphic, and possibly same cost profile: pilot behavior fibers (e.g. 632 behaviors with a singleton profile set and more than one canonical architecture in \(\mathfrak P_0(2,2,\text{shared})\));
* isomorphic architectures may have different *presentation* costs if uncharged encodings are allowed, so isomorphism is not cost invariance unless the encoding is charged.

### 2.3 What “space of causal architectures” means here

The space is not assumed to have a metric or topology. It is the set \(\mathcal A_{\mathfrak P}/\!\simeq\) together with the semantics map to behavior objects and the cost map to resource vectors. Its informative structure is:

1. **Fiber stratification.** For each behavior \(\mathcal O\), the fiber \(\mathcal F_{\mathfrak P}(\mathcal O)\) and its cardinality (possibly infinite). A fiber with multiple isomorphism classes is an exact non-identifiability region of architecture.
2. **Presentation-to-behavior map.** Behavioral quotients can collapse massively. In the pilot, 13,584 trimmed canonical architectures collapse to 6,768 total behavior classes; 1,120 behavior classes have more than one canonical architecture, with fiber sizes up to 169.
3. **Cost images and Pareto frontiers.** For each fiber, the image \(\mathrm{Cost}(\mathcal F)\) and its Pareto-minimal subset; the *frontier itself is a behavior-relative invariant*, even when its minimizing architectures are non-unique (Definition 4.1).
4. **Property ranges / identifiability envelopes.** For each property \(\Phi\), the range \(\Phi(\mathcal F_{\mathfrak P}(\mathcal O))\). If the range is a singleton, \(\Phi\) is identifiable; if it has more than one value, the range and witness pairs describe the ambiguity.
5. **Observer quotients.** For an observer family \(\mathbf O\), the equivalence relation \(M\sim_{\mathbf O}M' \iff \forall O\in\mathbf O,\ \mathrm{Beh}_O(M)=\mathrm{Beh}_O(M')\). These quotients refine as the observer family is enriched (§6).

A **hierarchy of properties**, from least to most behavior-determined, is useful for reporting:

| Level | Property type | Typical status |
|---|---|---|
| 0 | State names/labels, redundant table entries, component naming | Presentation artifacts; identifiable only up to declared isomorphism or not at all |
| 1 | Local state counts/component allocation | Often non-identifiable; Pareto frontier may be identifiable as a set |
| 2 | Guard/interface readiness and hidden-cycle structure | Not determined by isolated traces; contextual tests needed |
| 3 | Reachable residual quotient, minimal sequential state count, trace language, refusal tree | Identifiable in declared deterministic total-behavior classes; protocol-relative |
| 4 | Participant wiring, communication topology | Not identifiable if frame is union; identifiable only under declared frame/structural assumptions |
| 5 | Causal depth/width, interval structure, emergent geometry | Requires declared causal/refinement/metric assumptions; not inferred by this memo |

---

## 3. Identifiability versus interchangeability

### 3.1 Identifiability and its envelopes

**Definition 3.1 (Identifiability).**
Let \(\mathfrak P\) be a frame and \(\mathcal O\) a behavior datum. Let \(\Phi:\mathcal A_{\mathfrak P}\to X\) be a property (isomorphism-invariant when \(\simeq\) is quotiented). At \((\mathfrak P,\mathcal O)\), define the *ambiguity set*
\[
\mathrm{Amb}_{\mathfrak P,\mathcal O}(\Phi)
\;:=\;
\bigl\{\Phi(M) : M\in\mathcal F_{\mathfrak P}(\mathcal O)\bigr\}\subseteq X.
\]
Then:

* \(\Phi\) is *identifiable from \(\mathcal O\) in frame \(\mathfrak P\)* iff \(|\mathrm{Amb}_{\mathfrak P,\mathcal O}(\Phi)|=1\);
* \(\Phi\) is *budget-identifiable at \(b\)* iff it is constant on \(\mathcal F_{\mathfrak P,\le b}(\mathcal O)\);
* \(\Phi\) is *Pareto-identifiable* iff constant on the Pareto-minimal subset of \(\mathcal F_{\mathfrak P}(\mathcal O)\);
* \(\Phi\) is *minimal-identifiable* (weaker than budget-identifiable) if constant on every structurally minimal realizer set under a declared refinement order.

A *non-identifiability witness* is a pair \(M,M'\in\mathcal F_{\mathfrak P}(\mathcal O)\) with \(\Phi(M)\ne\Phi(M')\); a *minimal witness* additionally minimizes a declared presentation norm or distinguishing context length. Non-identifiability is not merely failure to prove; the witness pair is a positive proof of ambiguity.

**Resolvability of ambiguity.** Relative to a declared class of permissible protocol enrichments (longer horizon, more observed ports/actions, refusal observation, causal-order observation, interventions/resets, internal measurement), say \(\Phi\) is:

* *horizon-resolvable* if some finite \(L'\) makes \(\Phi\) identifiable on the horizon-\(L'\) dataset within a declared promise class;
* *protocol-resolvable* if refining the observation protocol (without breaching the declared interface) separates all values of \(\Phi\);
* *structurally resolvable* if adding a structural promise (state bound, linearity, acyclic wiring, minimality) makes \(\Phi\) identifiable;
* *irreducible behavioral ambiguity* if two realizations have the same total behavior under every allowed behavioral protocol but different \(\Phi\); then only internal access, changed primitives, or additional structural assumptions can separate them.

**Lemma 3.2 (Protocol refinement monotonicity).**
Let \(\mathsf P_1,\mathsf P_2\) be observation protocols such that \(\mathsf P_2\) determines everything \(\mathsf P_1\) does (every \(\mathsf P_1\)-test is a function of \(\mathsf P_2\)-observations). Then for every behavior realized in the frame,
\[
\sim_{\mathsf P_2}\;\subseteq\;\sim_{\mathsf P_1}
\quad\text{on architectures,}
\]
and every property identifiable from \(\mathsf P_1\)-observations is identifiable from \(\mathsf P_2\)-observations. Consequently the set of identifiable properties is monotone nondecreasing under protocol refinement.

*Proof.* Immediate from the definitions: if two architectures agree on all \(\mathsf P_2\)-observations they agree on the derived \(\mathsf P_1\)-observations, so each \(\mathsf P_2\)-class lies inside a \(\mathsf P_1\)-class; a property constant on a larger fiber is constant on every subset fiber. \(\square\)

**Corollary 3.3 (Horizon).** For deterministic finite-state machines with bounded residual size, the shortest distinguishing word length between two minimal total behaviors is bounded (product-state refinement bound). In the exact pilot frame, two inequivalent total behaviors can agree on every word of length at most 3 and first differ at length 4; 48 ambiguity groups remain at horizon 4 and none at horizon 5 (Appendix A). Finite horizon \(L\) therefore cannot be assumed to identify total behavior without a declared bound exceeding the maximum distinguishing depth in the candidate class.

**Finite-data warning.** Without a state/class promise, finite-horizon data cannot identify a total machine: for any finite test tree, distinct extensions exist (the inherited Round-27 two-machine pair agrees through length 1 and differs at word `(1,1)`; the pilot pair agrees through length 3 and differs at length 4). The classical finite-data identification complexity (Paull–Unger 1959; Gold 1978) and active learning with equivalence oracles (Angluin 1987) are the relevant prior art. A finite horizon records *what happened on tested words*, not a closed-world theorem about untested words.

### 3.2 Interchangeability is a different question

A pair \((M,M')\) can be:

* **in-situ indistinguishable under \(\mathcal O\)** (same behavior datum), yet **not** interchangeable in a larger context \(C\) (because hidden guards, hidden states, or internal interface timing respond differently);
* **contextually interchangeable** w.r.t. \(\mathcal C\) yet **not isomorphic** (two different mechanisms implement the same interface behavior);
* **resource-interchangeable** if in addition substituting one for the other does not increase any declared cost coordinate (or if the recoding overhead is charged and accounted). The shift/cumulative case shows a pair can be behaviorally equivalent under a charged recoder but not under free fixed-input relabeling: the recoder needs state, delay, and a table.

Thus the inverse problem has two logically independent outputs:

1. **Identifiability output:** for each \(\Phi\), is it constant on \(\mathcal F\)? What is the ambiguity set and smallest witness?
2. **Interchangeability output:** for each pair/class, under which context class and with which charged conversion (if any) can one realization replace another?

A unique minimal architecture would imply identifiability of all isomorphism-invariant properties and would make interchangeability trivial (up to isomorphism). Failure of uniqueness does not mean no rigorous inverse theory; it means the right objects are fibers, ambiguity sets, Pareto frontiers, and context-indexed equivalences.

### 3.3 Scope of working conjecture C1

The working synthesis note (`notes/nstc_inaugural/synthesis/foundational_framework.md`, §3) lists:

> **C1 (Residual congruence / minimal realization):** Under finite local operational descriptions with declared observation protocols, observational equivalence is a congruence and there is a canonical minimal deterministic causal realization up to initial-state-preserving isomorphism.

This needs the following restrictions:

* **Sequential deterministic total-behavior class.** In the classical Mealy/Moore frame with complete total behavior, the reachable residual quotient is minimal in state count and unique up to initial-state-preserving isomorphism; residual equivalence is a right congruence. This is established literature (Myhill 1957 attribution; Nerode 1958; Moore 1956; Hopcroft 1971; Rutten 2000) and formalized for finite transducers in the inherited Round-27 Lean development (inspected at manuscript level; not re-run here). Even there, uniqueness is up to isomorphism, not fixed-state identity: the inherited Moore echo vs precharged example (same two-state minimal behavior, unique isomorphism swaps initial state, no fixed-state isomorphism) is an exact counterexample to a fixed-state reading.
* **Failure outside that class.** In multi-component/asynchronous frames:
  1. target behavior can have multiple non-isomorphic realizations at the same minimal local-state profile (pilot: 632 behaviors with singleton profile set and more than one canonical architecture; explicit key `e768a9d39b2b4b1d` pair below);
  2. Pareto frontier can contain multiple incomparable local-cost profiles (pilot: 116 behaviors with frontier \(\{(1,2),(2,1)\}\));
  3. componentwise independent minima can be simultaneously unattainable (inherited Round-30 shared-action chain: frontier is the \(k\) unit profiles \((L,1,\dots,1),\dots,(1,\dots,1,L)\), all with the same total \(k+L-1\), for every \(k\ge2,L\ge2\));
  4. joint realization cannot be reconstructed from marginal support families in general (inherited Round-32 certified counterexample: \(k=2,R=7,A=7\), marginal minima \((3,3)\), four size-3 marginal option pairs, zero all-pair GC pairs, yet a verified joint 3×3 network; projection-then-intersection loses conditioned correlations);
  5. the lossless correlation-elimination requirement can raise minima strictly above unrestricted minima (inherited Round-34 for the Round-32 spec: unrestricted feasible iff \(b_1,b_2\ge3\); lossless feasible iff \((b_1\ge6,b_2\ge3)\) or \((b_1\ge3,b_2\ge6)\), premium 3 states peak/total; inspected from `notes/round26_round32_round33_round34_manuscript.md`, not re-run);
  6. classical trace-language asynchronous-automata theory proves that uniqueness of a minimum automaton depends on the concurrency structure: Bruschi–Pighizzini–Sabadini (1988) characterize concurrent alphabets for which every recognizable trace language admits a minimum, with transitivity of dependence as the reported criterion; nontransitive dependence can yield two non-isomorphic state-minimal realizations. Their model (trace acceptance, no output/refusal automata) is not identical to \(\mathfrak P_0\), so this is prior-art confirmation of model-relative uniqueness, not a direct transfer theorem.

**Illustrative pilot witness of non-unique minimal realizations.** Consider \(\mathfrak P_0(2,2,\text{shared})\), and let `N*` be the behavior with keys `e768a9d39b2b4b1d` from Appendix A. Two canonical architectures with identical profile \((2,2)\), identical reachable global configuration count \(3\), identical residual quotient size \(3\), and same total behavior are:
\[
\begin{aligned}
m_0^A&=(2,(0,0),\ \delta_0^A:\ 0\mapsto(-,1),\ 1\mapsto(0,-)),\\
m_1&=(2,(0,1),\ \delta_1:\ 0\mapsto(-,1),\ 1\mapsto(1,-)),\\
m_0^B&=(2,(0,0),\ \delta_0^B:\ 0\mapsto(1,0),\ 1\mapsto(-,-)),
\end{aligned}
\]
where row entries are `(a,b)` and `-` means undefined. The architectures \((m_0^A,m_1)\) and \((m_0^B,m_1)\) are not isomorphic and are not related by component swap; both are Pareto-minimal because the profile set for this behavior is the singleton \(\{(2,2)\}\). The behavior is: initial observation \((0,0)\); `a` disabled; `b` gives observation \((0,1)\); then `a` gives observation \((0,1)\); then both actions disabled. The two machines differ in where the intermediate global memory sits; no behavioral test within the frame distinguishes them. This is a concrete refutation of the unrestricted reading of C1.

**Caution about gauge symmetries and cost choice.** The headline tradeoff behavior \(\mathcal O_\star\) below has witnesses \((1,2)\) and \((2,1)\) that are exchanged by swapping component labels. In the *labeled* frame they are distinct non-isomorphic architectures and give a genuine component-allocation tradeoff; in an *unlabeled/permutation-quotient* frame or under an unordered output observer they are the same gauge orbit. Likewise, if cost is \(|R(M)|\) rather than \((n_0,n_1)\), the profile tradeoff can disappear (for \(\mathcal O_\star\), all three profiles have two reachable global configurations). Identifiability and Pareto claims must always state the quotient group and cost vector; gauge-relative distinctions are not physical identifiability claims.

---

## 4. Minimal and Pareto realizations

### 4.1 Cost order and minimality

**Definition 4.1 (Cost vectors, dominance, Pareto, least).**
Let \(\mathrm{Cost}_{\mathfrak P}(M)=c(M)\in\mathbb N_{\ge0}^{d}\cup\{\infty\}^{d}\). Define componentwise order \(c\le c'\) iff \(c_j\le c'_j\) for all \(j\).

* \(M\) *dominates* \(M'\) (or \(c(M)\) dominates \(c(M')\)) if \(c(M)\le c(M')\) and \(c(M)\ne c(M')\);
* \(M\) is *Pareto-minimal* in the fiber if no \(M'\in\mathcal F_{\mathfrak P}(\mathcal O)\) dominates \(M\);
* the *Pareto frontier* is \(\mathrm{Front}_{\mathfrak P}(\mathcal O)=\{c(M): M\in\mathcal F,\ M\text{ Pareto-minimal}\}\);
* a *least* cost \(c^*\) exists if \(c^*\le c(M)\) for every \(M\in\mathcal F\);
* a *minimum* of a scalar \(c_1\) exists if the image subset of \(\mathbb N\) has a least element (well-ordering if nonempty bounded below by 0);
* the *exact minimal-realization decision problem* \(\mathrm{REALIZE}(\mathcal O,\mathfrak P,b)\) asks whether \(\mathcal F_{\mathfrak P,\le b}(\mathcal O)\ne\emptyset\).

**Facts.**

1. **Finite box:** If \(\mathcal A_{\mathfrak P}\) is finite (bounded \(k,N,A\)), every nonempty fiber has a nonempty finite Pareto frontier and scalar minima. Exact enumeration decides \(\mathrm{REALIZE}\).
2. **Infinite/unbounded frames:** Scalar minima in \(\mathbb N\) exist for nonempty fibers, but multi-objective Pareto frontiers may be infinite (e.g. unbounded tradeoffs between component counts), and a least element may not exist. Unbounded hidden cycles also make fibers infinite even for a fixed behavior: adding a hidden state with identical output and a self-loop leaves total behavior unchanged. Therefore "the minimal realization" must specify both the cost order and whether unreachable/redundant state padding is quotiented or charged.
3. **Padding/upward closure:** For a fixed behavior, budget realizability is upward-closed *only* when the frame permits padding by unreachable/dead or hidden states and the cost counts them. If cost counts reachable local states and the trim normal form is enforced, padding may fail; under composition, costs are not monotone at all (inherited Round-27 exact witnesses: parity \(P\) has 2 states, constant \(C\) has 1, serial composition \(C\circ P\) has minimal state count 1, while parallel \(P\parallel P\) has 4; no universal monotonicity law without declaring the composition).
4. **Pareto vs least:** A finite Pareto frontier with more than one point has no least element. The pilot has 116 such behaviors; the inherited shared-chain family has exactly \(k\) incomparable unit profiles on the frontier for all \(k\ge2,L\ge2\), so componentwise minima \((1,\dots,1)\) are never jointly attainable although each component's marginal minimum is 1.

### 4.2 Structural refinement and the trim normal form

Minimality with respect to *state count* is not the same as structural minimality under quotienting/reduction. Define a (partial) refinement preorder: \(M'\preceq_{\mathrm{ref}}M\) if \(M'\) is obtained from \(M\) by a declared behavior-preserving reduction (removing dead local states, quotienting congruent duplicate states, deleting never-exercised guards, replacing a component by a canonical view machine, etc.). A realization is *refinement-minimal* if no strict refinement preserves the behavior at no greater cost. Unlike cost dominance, refinement minimality is not guaranteed to be confluent or unique in distributed frames (inherited Round-32/34 behaviors show that different reductions and correlation requirements trade off).

**Lemma 4.4 (Trim normal form in \(\mathfrak P_0\)).** In a fixed \(\mathfrak P_0\) architecture \(M\), let \(R(M)\) be its reachable global configuration set. Delete every local state not occurring in any \(c\in R(M)\). For each component \(i\), local state \(s\) occurring in \(R(M)\), and action \(a\in A_i\), set \(\delta_i(s,a)\) to undefined if there is no reachable configuration \(c\in R(M)\) with \(c_i=s\) at which \(a\) is globally enabled (equivalently, at which every participant's guard is defined). Then:

1. the resulting trim architecture \(M^\mathrm{tr}\) has the same reachable global configurations up to the state restriction, the same enabled action at every reachable configuration, and the same total behavior under any protocol that observes enabledness/outputs;
2. every realization in \(\mathfrak P_0\) has a trim normal form of no greater local state count;
3. trim is **not** a congruence for module substitution: an unexercised local guard may be exercised after rewiring the component into a context.

*Proof sketch.* (1) Local states outside \(R(M)\) never occur in a reachable run, so deleting them changes no reachable configuration. If at a reachable \(c\) action \(a\) is enabled, then every participating \(\delta_i(c_i,a)\) is defined and is exercised, so the trimming condition keeps it; removing an entry that is never exercised at any reachable configuration cannot change enabledness/outputs at any reachable configuration. Reachability is unchanged because no enabled transition is removed. (2) Follows from (1). (3) A guard entry that is never exercised in the closed current wiring can be the only difference between two modules that behave identically in the closed architecture but differently after rewiring; trim keeps only the closed-context normal form. \(\square\)

The pilot reports **trim** counts: 110,224 normalized raw pairs collapse to 13,584 trimmed canonical architectures. If a cost model counts all physical table slots including unexercised entries, the raw count (or a separate accounting) is the appropriate one; both must be reported in certificates. The trim lemma also does not remove *exercised but behaviorally invisible* cycles: e.g. key `a35e711d4c6ca9e5` in the pilot has a two-state component that alternates needslessly while all outputs and guards are unchanged; such hidden-cycle duplicates are genuine non-identifiability.

### 4.3 Non-uniqueness mechanisms (taxonomy)

For reporting and for future theorems, distinguish at least five mechanisms by which minimal/Pareto realizations fail to be unique:

1. **Gauge/label symmetry.** The same physical architecture modulo component or port permutation; an artifact of declared structural equivalence (caution for \(\mathcal O_\star\)).
2. **Hidden internal state multiplicity.** Behaviorally identical redundant states/cycles (e.g. pilot two-state component cycling invisibly); eliminated only by minimality/trim or not, depending on the cost and observer.
3. **Component allocation tradeoffs.** A behavior with \(r\) global residual classes can be realized by putting the required local memory in either of two components, producing profiles \((1,2),(2,1)\) for \(r=2\); for a fixed labeled cost vector this is a non-singleton Pareto frontier; for an unlabeled/product/global-state cost it may collapse.
4. **Joint-correlation/factorization obstructions.** Local marginal supports/options can pass all local necessary conditions yet fail joint guard/refusal correlation or functional refinement. This generates two phenomena: (i) a joint realization at a profile despite no product/marginal factorization (Round-32 counterexample); (ii) a strict resource premium when lossless factorized/marginal reconstruction is required (Round-34: unrestricted \((3,3)\) versus lossless \((6,3)/(3,6)\)).
5. **Algebraic/nonlinear expressivity gaps.** A behavior's residual quotient can be realizable nonlinearly with 3 states but not linearly over \(\mathbb F_2\) at rank 2 (inherited Round-27 Hankel rank gap; classical weighted/linear realization theory: Schützenberger 1961; Ho–Kalman 1966; Tether 1970; Oseledets 2011). The lower bound is field- and class-relative; it does not lower-bound arbitrary nonlinear/stateful realizations.

### 4.4 The pilot Pareto example \(\mathcal O_\star\)

In \(\mathfrak P_0(2,2,\text{shared})\), define the total behavior \(\mathcal O_\star\) by: initial observation \((0,0)\); action `a` is always disabled; action `b` is enabled exactly once from the initial configuration (emitting observation \((0,0)\)), and every subsequent action attempt is disabled (emitting \((\mathrm D,\mathrm D)\)). Equivalently, the behavior tree has two residual classes: “`b` still available” and “`b` exhausted”.

Three canonical realizations (component tables; row entries `(a,b)`; `-` undefined) are:

| Profile | Component 0 | Component 1 |
|---|---|---|
| \((1,2)\) | \(n=1\), output \(0\), \(\delta_0(0)=(-,0)\) | \(n=2\), outputs \((0,0)\), \(\delta_1(0)=(-,1)\), \(\delta_1(1)=(-,-)\) |
| \((2,1)\) | \(n=2\), outputs \((0,0)\), \(\delta_0(0)=(-,1)\), \(\delta_0(1)=(-,-)\) | \(n=1\), output \(0\), \(\delta_1(0)=(-,0)\) |
| \((2,2)\) | same 2-state one-shot as above | same 2-state one-shot as above |

All three yield the same minimal behavior serialization with two residual classes; exact replay (Appendix A) confirms. Under the labeled cost vector \(c(M)=(|S_0|,|S_1|)\), the profile set is \(\{(1,2),(2,1),(2,2)\}\); the Pareto frontier is \(\{(1,2),(2,1)\}\); \((2,2)\) is dominated. The two Pareto points are incomparable: neither component allocation is forced. Under unlabeled component quotient they are a single orbit; under cost \(|R(M)|\) all three have 2 reachable global configurations; under cost \(\sum_i|S_i|\) the two Pareto profiles tie at 3 and \((2,2)\) has 4. This single example exhibits cost-model relativity, gauge relativity, and the difference between local and global resource accounting.

The local synchronizability property (does some word defined from all local states send them to one state?) is `true` for the 1-state component and `false` for the 2-state one-shot component. Thus \((1,2)\) gives `(sync0,sync1)=(true,false)` and \((2,1)\) gives `(false,true)`: even among Pareto-minimal realizations, “which component is synchronizing” is not identifiable in the labeled frame. Across the whole pilot frame, 648 behavior classes have varying `(sync0,sync1)` over their fibers (Appendix A).

---

## 5. Witness and exclusion certificates

### 5.1 Certificate framework

**Definition 5.1 (Scoped certificate).**
A *certificate* is a finite object \(c\) presented with a claim \(\psi\), a frame \(\mathfrak P\), a behavior datum \(\mathcal O\), a protocol \(\mathsf{Obs}\), a declared cost vector and a declared finite/bounded or unbounded scope. A verifier is a total computable predicate
\[
\mathrm{Verify}_{\mathfrak P,\mathsf{Obs}}(\mathcal O,\psi,c)\in\{0,1\}
\]
such that soundness holds: if the verifier accepts and the scope preconditions are met, then \(\psi\) is true in the declared scope. A certificate never proves more than its scope; in particular, bounded exclusion is not global impossibility and finite-horizon replay is not total-behavior equivalence.

### 5.2 Positive and separation certificates

1. **Finite-horizon realization witness.** An architecture \(M\) (canonical local tables plus participation map) together with a replay table of observed outcomes for every test in \(W\). Verifier independently reconstructs reachable configurations and checks each recorded word. Proves \(M\) is consistent with the finite datum; does **not** prove total behavior or uniqueness.
2. **Total-behavior realization/equivalence witness.** For deterministic finite systems: (a) a bisimulation/refinement relation \(\mathcal R\subseteq S_M\times S_N\) (or a two-way simulation/back-and-forth relation) with initial pair, output matching, and transition matching; or (b) canonical reachable residual presentations (minimal Mealy/Moore tables up to initial-state-preserving isomorphism) with equality proof via partition refinement. Proves total trace equality in the declared class. Caveat: bisimulation is sufficient, not necessary for trace equivalence in nondeterministic/concurrent systems; the certificate must name the equivalence it proves.
3. **Contextual interchangeability witness.** A bisimulation/ congruence relation, or an explicit simulation in both directions for all declared contexts, or a certified compositional translation with charged interface protocol. Proves replaceability only for the declared context class and observation equivalence.
4. **Observer partition certificate.** For a finite architecture domain, a table mapping each canonical architecture to its canonical behavior serialization under each declared protocol, with counts and hashes; proves exact observer-equivalence class counts and inclusion relations between partitions (e.g. pilot table 6,768/980/56/12).

### 5.3 Negative and exclusion certificates

1. **Residual lower-bound certificate.** A list of \(r\) pairwise distinguishable reachable residuals \(q_1,\dots,q_r\) and, for each pair \((i,j)\), a test word \(w_{ij}\) with recorded differing outcome. Verifier checks pairwise distinctions and reachability from the initial residual. Consequence: any deterministic realization with the same total behavior has at least \(r\) reachable configurations/residual classes. In \(\mathfrak P_0\) with \(k\) components and local state counts \(n_i\), this yields the global product lower bound
   \[
   r\le |R(M)|\le \prod_{i\in I} n_i.
   \]
   Caveat: this does **not** lower-bound each \(n_i\) individually or the sum \(n_0+n_1\) (e.g. pilot residual-3/4 behaviors force only \((2,2)\) through the product bound, whereas residual-2 behaviors can also force \((2,2)\) via local output requirements not captured by the global count).
2. **Component/local projection bound.** If a behavior's restriction to observations emitted by component \(i\) requires \(\ell_i\) distinguishable classes (or if a declared projection factors through \(S_i\)), then \(n_i\ge \ell_i\). More generally, any invariant of a declared quotient representation gives a class-relative lower bound. For example, if both components' observed local outputs must change between two residuals and both are participants in the action, both components need at least two local states; the pilot's `forced_2_2` behavior (Appendix A) realizes residual size 2 only at profile \((2,2)\).
3. **Algebraic/invariant obstruction.** A checked symbolic/algebraic inequality in a declared linear/affine class, e.g. exact Hankel-rank over \(\mathbb F_p\) exceeding a proposed state count, or rank gap between fields (inherited Round-27 3-state unary DFA has \(\mathbb F_2\)-rank 2, rational rank 3, so no \(\mathbb F_2\)-linear realization with 2 states though a nonlinear 3-state realization exists). The verifier checks the finite rank computation exactly. Scope: only the declared algebraic realization class and field.
4. **Support/guard/joint-closure obstruction (distributed availability frame).** A finite support-family/profile certificate showing that some necessary local or joint condition fails: output consistency, initial/I-closure, Step-target containment, exact guard correlation, functional refinement, exact support projection, reachability of the required configuration closure, or lossless fiber-box equality. If the certificate is a complete proof that the finite obligation set is unsatisfiable (e.g. exhaustive option elimination or an independently checked unsat core), it excludes that profile. Caveat: satisfaction of local marginal conditions alone is not sufficient; Round-32 explicitly refutes marginal-minimum factorization. Conversely, absence of a surviving layout in a *complete* enumerated profile box is an exclusion certificate for that box.
5. **Exhaustive bounded exclusion certificate.** A description of the finite generator: local-state bound, action alphabet, participant patterns, canonicalization/quotient (including labeled/unlabeled and trim conventions), a complete enumeration/deduplication rule, a count of architecture isomorphism classes searched, a per-candidate behavior fingerprint table/hash, and an independent verifier that recomputes a sample or all entries. Consequence: no admissible architecture within the declared finite box realizes \(\mathcal O\) (or none at the stated cost). Scope caveat: the claim is relative to the exact generator, quotient and trim convention; changing any of them invalidates the count. For example, the pilot's `forced_2_2` exclusion of \((1,2)/(2,1)\) is certified by the global residual lower bound plus local-output lower bound, while the 180 residual-2 only-\((2,2)\) behaviors are excluded at lower profiles only by the exhaustive enumeration (their residual count alone does not exclude product 2 profiles).
6. **Undecidability/decision boundary.** In broad distributed architectures, some realizability/exclusion questions have no uniform decision algorithm: Pnueli–Rosner 1990 (LTL, two independent processes architecture \(A_0\)); Finkbeiner–Schewe 2005 (synchronous shared-variable architectures characterized by information forks; LICS 2005 Theorem 3.1 gives weakly ordered iff no information fork, undecidable with fork); Schewe–Finkbeiner 2006 (asynchronous multi-process synthesis under full scheduling, Theorem 3: undecidable for ≥2 black-box processes; decidable iff at most one black box); Schewe 2014 (undecidable even for simple safety/reachability in LTL∩ACTL for synchronous architectures); decidable special cases with acyclic rendezvous communication (Muscholl–Walukiewicz 2014) and signal-based strongly connected networks (Gastin–Sznajder 2013). These are *boundary results for related models*, not immediately transferable to \(\mathfrak P_0\) without a model translation; they tell us no universal finite certificate schema can be complete for all frames and infinite behavior.
7. **Non-interchangeability witness.** A context \(C\) in the declared class and a visible outcome on which \(\mathrm{Beh}_{\mathsf{Obs}}(C[M])\ne\mathrm{Beh}_{\mathsf{Obs}}(C[M'])\). Proves not contextually interchangeable, even if in-situ equivalent.

### 5.4 Non-identifiability witnesses

A pair \(M,M'\in\mathcal F_{\mathfrak P}(\mathcal O)\) with \(\Phi(M)\ne\Phi(M')\). Verification requires:

* same behavior on the declared protocol (finite replay for (H); bisimulation/canonical minimal equality for (T));
* both architectures admissible and within any declared cost bound or minimality class;
* \(\Phi\) is \(\simeq\)-invariant (otherwise the difference may be pure presentation/gauge);
* declared quotient (labeled vs unlabeled, action labels fixed vs permuted).

This is a *positive* proof of ambiguity, not a negative result. It also identifies what additional observation or assumption is needed: e.g., for \(\mathcal O_\star\), adding an internal observation of which component has two states, or declaring a component-labeled cost that penalizes one side, resolves the ambiguity; behavioral tests alone cannot.

### 5.5 Certificate soundness and anti-overclaim rules

1. Finite-horizon consistency \(\ne\) total behavior. Never upgrade a finite replay to a total-behavior claim without a promise class or an inductive/bisimulation proof.
2. Residual lower bounds bound reachable global configurations (or sequential states); they are not componentwise bounds unless a projection invariant is supplied.
3. Local marginals \(\ne\) joint correlations; do not infer joint realizability or nonexistence from marginal support families alone (Round-32 counterexample).
4. Exhaustive box exclusion \(\ne\) global impossibility; record generator, bounds, quotient group, trim convention, and count.
5. Bisimulation \(\ne\) trace equivalence in general; name the equivalence and observer class. Refusal/trace distinctions matter (van Glabbeek 2001; De Nicola–Hennessy 1984).
6. Simulating/encoding a different synthesis model (synchronous vs shared-memory vs rendezvous vs signal) is not free; state the translation or refrain from transferring theorem labels.
7. Every claimed optimum must state whether it is a value optimum (least scalar), Pareto frontier, or minimizer uniqueness; these are different claims.
8. Independent verification should reconstruct semantics from the raw frame/specification rather than trusting solver-supplied fields, and should include corruption-rejection tests (the inherited Round-28–37 labs provide a model of this discipline).

A summary table:

| Certificate type | Proves | Scope / principal caveat |
|---|---|---|
| Finite replay | agreement on declared finite tests | no total-behavior/uniqueness claim |
| Bisimulation/refinement | equivalence in declared equivalence | sufficient not necessary for trace equivalence |
| Canonical minimal table equality | total behavior equality for deterministic finite machines | class must be deterministic/complete |
| Residual distinguishing words | number of reachable residuals/global configs \(\ge r\) | not componentwise; class-relative |
| Projection/invariant bound | component or class-specific lower bound | only for declared projection/algebraic class |
| Support/joint-closure certificate | profile infeasibility/prohibition or witness | availability semantics; marginal conditions insufficient |
| Exhaustive bounded enumeration | exclusion within finite box | generator/quotient/trim-sensitive; not global |
| Pair + differing property | non-identifiability of \(\Phi\) | requires same protocol and quotient-invariant \(\Phi\) |
| Context + distinguishing trace | non-interchangeability | context class relative |
| Bisimulation/congruence + charge accounting | contextual interchangeability | context class relative |
| Partition table | observer-equivalence counts/refinement | finite domain/canonicalization relative |
| Undecidability theorem (prior art) | no uniform algorithm for a model class | model translation required; not a finite certificate |

---

## 6. Observer-equivalence classes

### 6.1 Three notions that must be separated

1. **State-observer equivalence (inside one architecture).** Fix a protocol \(\mathsf{Obs}\) and an architecture \(M\). Two local/global states \(s,t\) are \(\mathsf{Obs}\)-indistinguishable if all \(\mathsf{Obs}\)-visible continuations from \(s\) and \(t\) produce the same visible histories.
   * For deterministic total sequential Mealy/Moore machines, this is residual equivalence and is a right congruence; its quotient is the minimal observer/predictor machine (Nerode 1958; Moore 1956; Shalizi–Crutchfield 2001 for causal states).
   * For concurrent/refusal-sensitive systems, plain trace equality of states need not be a congruence for parallel composition; ready/failures/bisimulation-style equivalences are the classical tools (Milner 1980; Hennessy–Milner 1985; De Nicola–Hennessy 1984; Abramsky 1987; van Glabbeek 2001). In \(\mathfrak P_0\) with blockable actions, the *interface profile* (which actions are locally enabled as a function of state/history) is the relevant observable, not only emitted outputs.
2. **Architecture observer equivalence (protocol fiber).** For an observer protocol \(O\) (or family \(\mathbf O\)), define
   \[
   M\sim_{\mathbf O}M' \iff \forall O\in\mathbf O:\ \mathrm{Beh}_O(M)=\mathrm{Beh}_O(M').
   \]
   An *observer-equivalence class* is \([M]_{\mathbf O}\). This is the fiber of the behavior map, not an isomorphism class; it may contain many non-isomorphic architectures. It is in-situ equivalence under the observer family.
3. **Contextual/interface equivalence.** \(M\equiv_{\mathcal C}M'\) for a declared context class \(\mathcal C\) (Definition 2.3). This is the right notion for substituting a module in a larger architecture; it is typically finer than any fixed isolated protocol equivalence because contexts can enable hidden guards or query refusal behavior.

**Implication structure:**
\[
\text{isomorphism}\;\Longrightarrow\;\text{contextual equivalence}\;\Longrightarrow\;\text{in-situ observer equivalence for every }O\in\mathcal C.
\]
Reverse implications fail; non-identifiability is precisely the failure of observer equivalence to determine a property, while non-interchangeability is failure of contextual equivalence. A property can be identifiable across an observer class even though the class contains many non-isomorphic architectures; conversely, two architectures can be in the same observer class yet differ in a property and fail interchangeability in a richer context.

### 6.2 Observer families, refinement, and exact pilot counts

An *observer family* \(\mathbf O\) can combine different protocols: visible output ports, testable actions, refusal observation, horizon, trace vs linear order, reset/intervention ability. Refinement \(O_1\preceq O_2\) means every \(O_1\)-test is derivable from \(O_2\)-data; by Lemma 3.2, \(\sim_{O_2}\subseteq\sim_{O_1}\).

In the pilot frame \(\mathfrak P_0(2,2,\text{shared})\) over 13,584 trimmed canonical architectures, exact partition counts are:

| Observer protocol | Testable actions | Visible output | Behavior classes | Note |
|---|---:|---|---:|---|
| full | `a,b` | ordered pair \((o_0,o_1)\); refusal \(\mathrm D\) observed | 6,768 | reference total behavior |
| port-0 only | `a,b` | \(o_0\) only | 980 | coarsening by port projection |
| action-`a` only | `a` only | ordered pair | 56 | coarsening by test alphabet |
| action-`a`, port-0 | `a` only | \(o_0\) only | 12 | combination of two independent coarsenings |

The two single restrictions (980 and 56) are incomparable in the protocol lattice; combining them yields 12 classes, the common coarsening. This is exact evidence that “the number of observer-equivalence classes” is a function of the protocol, not of the architecture class alone. It also quantifies how much architecture distinguishability is supplied by a port or an action. A simple illustrative pair: two one-state architectures differing only in component 1's output bit are distinct under the full protocol but collapse under port-0 observation; architectures differing only in a `b` guard collapse under action-`a` observation.

**Horizon is also an observer parameter.** In the pilot frame, behavior classes from finite-horizon signatures:

| Horizon \(L\) (words of length \(\le L\)) | distinct signature classes | classes merging \(>1\) total behavior |
|---:|---:|---:|
| 1 | 100 | 96 |
| 2 | 3,208 | 1,096 |
| 3 | 6,056 | 504 |
| 4 | 6,720 | 48 |
| 5 | 6,768 | 0 |

Thus horizon 5 is the least horizon in this bounded frame that separates all 6,768 total behaviors; at horizons 1–4 there are explicit finite-horizon ambiguity classes (a pair agreeing through length 3 and first differing at length 4 is recorded in Appendix A). This is exact finite evidence for the finite-horizon warnings of §3.1.

### 6.3 Resolving observer-relative ambiguity

A practical output of an inverse analysis is a *resolution ladder* for each non-identifiable property \(\Phi\):

1. Increase horizon \(L\) (only works for finite truncation ambiguity; does not resolve total-behavior-equivalent architectures).
2. Observe more ports/actions or refusal/availability (refines observer protocol; pilot counts show large effect).
3. Observe causal order rather than a particular linearization (or vice versa); for independent actions, trace observation identifies swaps (Mazurkiewicz 1977; Zielonka 1987). In the pilot's all-shared frame this ladder rung is degenerate; IR-2 adds private/mixed frames.
4. Allow active interventions/resets/controlled contexts (contextual testing); this is analogous to interventional versus observational identifiability in causal models (§10).
5. Declare a cost/state budget or minimality selection; this may eliminate non-identifiability on the Pareto or minimal subset, but can also carve away the wrong realizations if the physical cost model is misspecified.
6. Declare structural assumptions (single component, linear dynamics over a field, acyclic information flow, no hidden states, lossless factorization). These change the frame and may make actual impossibility statements or introduce new biases.
7. Internal access/measurement (beyond the behavioral interface) if the property is an irreducible behavioral ambiguity.

For \(\mathcal O_\star\), horizon and port observations do not resolve which component carries the one-shot flag (all outputs are constant and behavior total); only additional port/label identification of the local state allocation, a non-symmetric cost, or internal access would resolve it. This is an *irreducible* ambiguity within the declared behavioral interface (modulo labeled-component gauge).

### 6.4 Embedded observers and cuts

In the clock-free semantics, global configurations are only defined relative to a cut (downset) of a run's causal poset. A cut is a consistent global snapshot in the sense of Chandy–Lamport (1985); cuts are not consequences of a clock. An embedded observer with limited access typically observes a protocol-selected projection of events/cuts, not the global state. Therefore:

* “the state at time \(t\)” must be replaced by “the state at a protocol-observable cut” or “local state after a local commitment count”;
* observer-equivalence classes of cuts can merge distinct global configurations even when the full configuration differs (the pilot's port-0 observer is a simple instance of projection loss);
* geometry/distance claims require declared locality and signaling/cut protocols; this memo deliberately stops before that layer.

---

## 7. Concrete finite formal/executable experiment proposal: IR-2

### 7.1 Purpose and hypotheses

**Name:** IR-2 (Inverse Realization Atlas, 2-component exact domain).
**Goal:** Produce an exact, independently verifiable atlas of the inverse problem for a tiny clock-free asynchronous frame: fibers of behaviors, isomorphism classes, identifiability envelopes, Pareto frontiers, witness/exclusion certificates, horizon curves, observer-equivalence lattices, and cross-frame identifiability. It should be a reproducibility-first lab artifact, not a prose exercise.

**Pre-registered hypotheses (all falsifiable in the exact finite domain):**

* **H1 (Architecture non-identifiability).** There exist behavior classes with more than one canonical architecture isomorphism class, including classes with a singleton cost profile and non-isomorphic realizations. *Pilot baseline: confirmed; 1,120 multi-architecture behaviors; 632 singleton-profile multi-architecture behaviors in the shared frame.*
* **H2 (Pareto tradeoff).** There exist behavior classes whose Pareto frontier under the declared labeled local-state cost \((n_0,n_1)\) is non-singleton. *Pilot baseline: confirmed; 116 classes with frontier \(\{(1,2),(2,1)\}\).*
* **H3 (Identifiability vs Pareto).** Some property (e.g. local synchronizability, component allocation) is non-identifiable on the full fiber and remains non-identifiable on the Pareto-minimal subset under the declared labeled quotient. *Pilot baseline: confirmed via \(\mathcal O_\star\) and 648 sync-varying classes; caveat gauge-only cases.*
* **H4 (Observer relativity).** Distinct protocols induce strictly different numbers of behavior classes, and the partition refinement order is nontrivial. *Pilot baseline: 6,768 / 980 / 56 / 12 full/port0/action-a/both-restricted.*
* **H5 (Finite-horizon insufficiency with bound).** Even within the bounded state frame, some horizon \(L\) smaller than the domain's separation horizon merges total behaviors; a least separating horizon exists. *Pilot baseline: L=1–4 merge 96/1096/504/48 groups; L=5 separates all 6,768.*
* **H6 (Frame relativity / wiring non-identifiability).** The union of participation frames yields behavior overlaps, so participant wiring is not identifiable from behavior alone unless the frame is declared. *Pilot baseline: mixed 1,120 and independent 144 behavior classes are subsets of the shared 6,768 class set; 1,204 behaviors occur in at least two frames; 60 in all three; union = shared set.*
* **H7 (Certificate completeness in bounded box).** For every profile below a computed Pareto frontier, an independent verifier can validate either a residual/projection lower bound or an exhaustive enumeration exclusion; no frontier profile is dominated. *Pilot baseline: structurally verified by enumeration; full certificate bundle is proposed for IR-2 implementation.*
* **H8 (Extension discovery, to be tested on \(N=3\)).** Raising the local bound to 3 and adding mixed/private frames will reveal new behavior classes, new Pareto frontiers, and potentially counterexamples to simple residual-cardinality or marginal-factorization heuristics. *Open; not run in pilot; a negative result (no new qualitative phenomenon) is also informative.*

### 7.2 Frame and universe

The proposed primary universe is the union of three declared frames \(\mathfrak P_0(k=2,N=2,\mathrm{pt})\) with \(A=\{a,b\}\):

* **F_shared:** \(\mathrm{pt}(a)=\mathrm{pt}(b)=\{0,1\}\) (pilot).
* **F_mixed:** \(\mathrm{pt}(a)=\{0,1\}\), \(\mathrm{pt}(b)=\{0\}\) (shared + private).
* **F_indep:** \(\mathrm{pt}(a)=\{0\}\), \(\mathrm{pt}(b)=\{1\}\) (two independent private actions; true concurrency/commutation test).

Optionally include **F_privsame:** both actions private to component 0 (component 1 output-only passive) to test trivial wires. Each architecture is a tuple of local tables \((n_i,o_i,\delta_i)\), initial states fixed at local 0, with \(n_i\le N\). The exact pilot ran F_shared, F_mixed, F_indep; F_mixed/F_indep counts are in Appendix A.

### 7.3 Canonicalization and enumeration (exact rules)

1. Generate all local machines for each \(n_i\in\{1,\dots,N\}\) and output maps \(o_i:S_i\to\{0,1\}\) and partial transition tables over participating actions. Deduplicate local tables that ignore non-participating actions (set those entries to a canonical `undefined` before dedup).
2. For each pair of local machines, compute reachable global configurations \(R(M)\) from \((0,0)\) under enabled actions.
3. Apply the trim normal form (Lemma 4.4): restrict to local states occurring in \(R(M)\), set never-exercised local guards to undefined, then re-canonicalize local state numbering (for \(N\le2\) with initial state fixed, no nontrivial state bijection exists; for \(N=3\), canonicalize by enumerating all state bijections fixing 0 and taking the lexicographically least serialization under the declared labeled/unlabeled group).
4. Deduplicate canonical architectures. *Completeness check:* independent generator with a different enumeration order reproduces the same set/count; explicit orbit-count check for \(N=3\) verifies every deduplicated class is in exactly one orbit and no class is omitted.
5. Compute for each architecture: total behavior (canonical minimal reachable Mealy/Moore table including initial observation and refusal marker), reachable local state profile \((n_0,n_1)\), reachable global configuration count \(|R(M)|\), local synchronizability, local output constancy, guard counts, and declared witness properties.
6. Group by exact behavior serialization (not solely by hash; record a cryptographic digest for the file manifest). For each fiber compute all output statistics below.

### 7.4 Observation protocols to run

For each architecture and each protocol, compute the canonical behavior and class counts:

1. `P_full`: both outputs, both actions, refusal `D` observable, linear word order, total.
2. `P_comp0`: only component 0 output; both actions and refusal visible.
3. `P_action_a`: only action `a` testable; ordered output pair; refusal visible.
4. `P_comp0_action_a`: combination of 2 and 3.
5. `P_horizon(L)` for \(L=0,1,2,\dots,L_{\mathrm{sep}}\): finite behavior tree; compute class counts and minimal separating horizon.
6. `P_trace` (for F_mixed/F_indep): identify words differing by swaps of action occurrences on disjoint participant sets (Mazurkiewicz trace); compare with linear-order observation. Implement by canonicalizing runs to labeled dependence posets (or quotienting words by commutation on independent letters) and minimizing the trace behavior as a labeled event structure/Moore-style automaton. Record exact class counts and pairs merged by trace observation.
7. `P_no_refusal`: only successful continuations recorded, if a meaningful distinction exists; compare class counts with `P_full`. (If the successful trace language happens to determine refusal for this deterministic class, record that as an exact invariant.)

### 7.5 Measurements and output schema

The lab should emit deterministic JSON/TSV artifacts:

* `architectures.jsonl`: canonical architecture tables + profile + declared properties + digest.
* `fibers.json`: behavior key → list of canonical architectures, profile set, Pareto frontier(s) for cost vectors \(c_1=(n_0,n_1)\), \(c_2=(n_0+n_1)\), \(c_3=(|R(M)|)\), \(c_4=(\lceil\log_2 n_0\rceil+\lceil\log_2 n_1\rceil,\ \text{defined guards})\); property ambiguity sets; smallest non-identifiability witnesses.
* `horizon.tsv`: \(L\), class count, number of merged total-behavior groups, explicit ambiguity pair(s), first distinguishing word length.
* `observers.tsv`: protocol class counts, pairwise intersection counts, refinement relation checks, explicit architecture pairs separated by one protocol but not another.
* `certificates/`: (i) residual distinguishing-word certificates for every behavior's minimal quotient; (ii) product/projection lower-bound certificates for excluded profiles; (iii) exhaustive bounded exclusion manifests with generator parameters, counts and digests for any frontier claim; (iv) witness pairs for every non-identifiable property.
* `frame_overlap.json`: behavior overlaps across frames; which behaviors are realizable in multiple participant patterns.
* `verifier.py`: independent verifier that reconstructs semantics from raw local tables, re-minimizes behaviors, replays certificates, recomputes frontier minimality and counts, and rejects corrupted certificate categories (at least 20 mutations: false profile, wrong witness word, missing architecture, hash mismatch, dominated frontier entry, wrong observer class count, false horizon, wrong quotient group, etc.).

### 7.6 Pilot run report (what this lane actually ran)

A throw-away prototype (`/tmp/nstc_inv/atlas2.py`, `analyze.py`, `verify_witness.py`; not committed) executed the F_shared, F_mixed, F_indep enumerations with the exact rules above (labeled components, trim normal form, refusal `D` observable, total behavior). Runtime for the full analysis was ~8 seconds in this environment. Exact outputs are in Appendix A. Key verified results:

* F_shared: 110,224 normalized raw pairs → **13,584** trimmed canonical architectures → **6,768** total behaviors; fiber distribution recorded; **1,120** behaviors have \(>1\) canonical architecture; max fiber 169.
* Pareto frontiers: **116** behaviors with non-singleton frontier \(\{(1,2),(2,1)\}\); all other 6,652 frontier-singleton behaviors have frontier size 1; profile-set distribution recorded; **632** behaviors have a singleton profile set and \(>1\) canonical architecture.
* Cross-frame: F_mixed: 2,056 archs / 1,120 behaviors; F_indep: 256 archs / 144 behaviors; all mixed and independent behaviors appear within the shared behavior set; 1,204 behaviors occur in \(\ge2\) frames and 60 in all three (union 6,768).
* Identifiability: **648** behaviors vary `(sync0,sync1)` across their fiber; \(\mathcal O_\star\) is a concrete Pareto-tradeoff witness; `forced_2_2` is a concrete residual-2 behavior requiring both components to have 2 states.
* Horizon: class separations 100 / 3,208 / 6,056 / 6,720 / 6,768 for \(L=1,\dots,5\); explicit L=3 ambiguity pair and length-4 distinction.
* Observers: 6,768 / 980 / 56 / 12 classes for full / port0 / action-a / both.

The pilot uses **no floating point**, no randomization, no hash-based grouping (exact serialization grouping verified to equal 64-bit hash grouping for the pilot with zero collisions; hashes are labels only).

### 7.7 Exact witnesses to preserve in the lab

* **\(\mathcal O_\star\)** (one-shot shared action, Pareto tradeoff; Appendix A.1): profiles \((1,2),(2,1),(2,2)\); frontier \(\{(1,2),(2,1)\}\); local sync values differ.
* **`forced_2_2`** (one-shot action flips both local outputs): residual size 2; only profile \((2,2)\); certified by local output requirement + enumeration.
* **`N*`** (non-isomorphic minimal same-profile pair, Appendix A.2): two different \((2,2)\) architectures for the same total behavior; residual size 3; reachable global configs 3; profile set singleton.
* **Horizon ambiguity pair** (Appendix A.3): 2-state vs 4-state behaviors agreeing through length 3 and differing at word `(b,a,b,a)`.
* **Observer pair:** one-state architectures differing only in component 1 output (full vs port0), or differing only in `b` guard (full vs action-a).
* **Gauge caution:** state explicitly in the witness file that \(\mathcal O_\star\)'s two Pareto points are component-label-swap related; include both labeled and unlabeled quotient results so no reader overclaims.

### 7.8 Extensions and blinded stage

* **IR-2(N=3):** raise local bound to 3; enumerate to find new Pareto frontier types and test whether any behavior with residual size \(r\ge2\) has only \((3,1)\)/\((1,3)\) minima or frontier exceeding \(N\); compute exact orbits under state and component permutations; compare against product/residual bounds. Expected cost grows roughly as \(( (N+1)^{2N}\cdot 2^N )^2\); for \(N=3\) per-component local tables = \(2^3\cdot 4^6? \) (with 2 actions: \(4^6=4096\), ×8 outputs = 32,768 per component; pairs ~10^9 raw, so use pruning/orbit generation rather than naive product; benchmark first on restricted output/action subsets). This is a concrete scale-up challenge; do not launch naive full \(N=3\) cross-product without pruning.
* **IR-3 (k=3 components, fixed small N=2):** test whether shared-chain Pareto phenomena generalize to three components and whether pairwise GC certificates fail at triple closure (inherited Round-32 already has k=3 examples in the availability spec model; this frame would test an independent encoding).
* **Blinded architecture-inference stage:** generate a sample of small architectures from F_mixed/F_indep/F_shared; give an independent inference team only (i) the declared frame, (ii) behavior tree(s) at a chosen horizon/protocol, (iii) optional cost/state budget, and ask them to output: the exact fiber size (or a lower bound), identifiability ranges for a declared property list, Pareto frontier, and witness pairs; then reveal the generator set and score exact matches. Pre-register the property list and protocol before revealing. This operationalizes the program's blinded lab commitment and tests whether the inverse formulation's outputs are computable by an independent observer, not just verifiable by the generator.

---

## 8. Relation to the inherited corpus and scope correction

I inspected (manuscript/errata level) the following inherited artifacts; I did not re-run their labs or Lean modules. They already contain substantial finite exact work and should be preserved and cited, not overwritten:

* `manuscript_round26_round27_realization.md` (Round 27): residual quotient/right congruence and reachable minimality formalized for finite Mealy/Moore; uniqueness only up to initial-state-preserving isomorphism (echo/precharged counterexample); finite-horizon insufficiency pair; state-budget synthesis and distinguishing-word certificates; resource non-monotonicity under composition; recoding hierarchy R1–R7 (shift vs cumulative); endogenous-order model. This is the strongest inherited support for the sequential deterministic core and its limits.
* `manuscript_round26_round27_inverse.md`: experiment-alphabet relativity (`M3`: 3 classes under full alphabet, 1 under restricted input); linear/tensor Hankel rank vs state count and the 3-state unary/\(\mathbb F_2\)-rank-2 obstruction; six-event asynchronous causal poset with 12 downsets/12 linear extensions/12 predictor states under a declared event-schedule protocol. This supports §6's observer-relative class counts and the distinction between local physical state and historical execution position.
* `manuscript_round26_inverse.md`: interval transfer matrices, composition by matrix multiplication, exact central/groupoid rigidity facts (`A^D=J`), cumulative-recoding counterexample, representation-dependent geometry (diamond vs refinement height 3 vs 4), and the inverse reconstruction hierarchy. Relevant background for representation-scoped claims; not all details independently re-verified here.
* `manuscript_round26_round30_joint_cover.md`: exact support-cover characterization for finite availability specifications; necessary local support conditions not sufficient; shared-action chain Pareto law (k unit profiles, no simultaneous component minima); joint vs marginal distinctions; duplicate-support elimination; exact finite Pareto computations. This is the closest inherited relative of §3–§4's Pareto/identifiability framework and a direct counterexample to componentwise minimality.
* `manuscript_round26_round32_refinement.md` and `notes/round26_round32_counterexample_errata.md`: refutation of the old k=2 minimal-profile factorization theorem; certified counterexample \(k=2,R=7,A=7\), marginal minima \((3,3)\), zero all-pair GC pairs, joint 3×3 realization; k≥3 projection hierarchy; corrected cutoff scope. This establishes that projection-then-intersection loses conditioned joint correlations; it is a crucial prior constraint for any claim of reconstructing architecture from marginal/local views.
* `notes/round26_round32_round33_round34_manuscript.md`: lossless-memory synthesis for the Round-32 spec; unrestricted vs lossless budgets; \((6,3)/(3,6)\) lossless minima versus \((3,3)\) unrestricted; exact correlation-elimination premium of 3 states peak/total; verifier/exclusion counts. It is a strong instance of "interchangeability/resource reconstruction changes minima".
* `notes/round26_round32_round33_round34_round35_round36_round37_manuscript.md`: arbitrary-width consistency/characterization and benchmark sufficiency (width-4 least sufficient on its benchmark); relevant later refinement of the bounded synthesis/exclusion theme. I inspected the opening sections; detailed claims are outside this memo's scope.
* `notes/nstc_inaugural/synthesis/foundational_framework.md`: working framework and conjectures; §3.3 above records the class restriction needed for C1.

**Historical preservation note.** The Round-32 errata correct an earlier overclaim (minimal-profile factorization); Round-34 corrects Round-33 counts in an additive errata; no historical file is modified here. Any future inverse-realization lab should likewise preserve failed hypotheses and refuted claims as negative evidence.

---

## 9. Limitations and open questions

### 9.1 Explicit limitations of this memo

1. **Pilot domain is tiny and mostly degenerate concurrency.** \(k=2\), \(N=2\), two actions, 1-bit outputs; F_shared has all actions shared, so no independent commuting actions and no true trace-vs-word distinction. Results are exact for that finite frame and are not asymptotic or universal. The IR-2 proposal includes mixed/private frames and trace observation, but those analyses are not fully piloted (only counts for F_mixed/F_indep).
2. **Labeled components/outputs and declared quotient.** Pilot results treat components labeled and ordered output tuples observed. Unlabeled/permutation quotients can collapse tradeoff/gauge cases. All future claims must state the quotient group.
3. **Trim normal form vs physical tables.** Pilot counts are trim-normal-form counts; raw normalized pairs are reported (110,224). If a physical theory counts unexercised guards or dead states, the fiber and costs change. Trim is not a congruence under module substitution.
4. **No liveness, fairness, infinite traces, or timing.** The pilot covers finite safety behavior (total finite-state tree; refusal recorded per attempted action). Fairness/scheduler assumptions, infinite-run properties, and causal-latency claims are not addressed; the prior-art undecidability results (§10) limit general claims.
5. **Finite-horizon identification remains bounded.** The pilot found separation horizon 5 for its finite domain, but this does not imply a general finite horizon or identifiability from finite data without a state/class promise. Gold 1978/Paull–Unger 1959/Angluin 1987 remain the relevant boundaries for (H).
6. **Cost model is incomplete.** Only local state counts, reachable configs, bits, and table-entry counts are discussed. Real physical resources (energy, volume, wire length, message latency, memory access conflicts, addressing, initialization, observer cost, randomized protocols) are not modeled; Pareto frontiers are relative to the declared vector.
7. **Inherited results were inspected, not re-executed.** Round 27/30/32/34 claims are cited at manuscript level; exact certification would require re-running their checkers and, for Lean claims, compiling with the recorded toolchain. The pilot is independent but does not verify those artifacts.
8. **No Lean formalization by this lane.** The memo proposes definitions/lemmas; it does not commit Lean files. The inherited Round-27 Lean core covers sequential residual/minimality; no Lean theorem yet covers the primitive-frame fiber/Pareto/certificate definitions or the trim non-congruence claim. Proposed Lean targets: (a) right-congruence/minimal quotient (already inherited); (b) protocol refinement monotonicity; (c) fiber-based identifiability and non-identifiability witness type; (d) finite exact tradeoff witness \(\mathcal O_\star\) / `N*` via `decide`-style finite proof without `native_decide`; (e) trim behavior-preservation (and its failure of congruence under a declared context).
9. **Causal/structural identifiability analogy is not a theorem transfer.** Causal identifiability (Bellman–Åström; Tian–Pearl; Shpitser–Pearl) concerns probabilistic/structural models and interventional distributions; this memo's deterministic trace/structure frame has no probabilities or latent confounders. The analogy (observational vs interventional ↔ in-situ vs contextual) is conceptual.
10. **Prior-art verification depth varies.** Many citations were verified at metadata/abstract level, not by re-deriving every theorem from the full text; theorem labels are recorded only where verified. Absence of a located prior source is not a novelty proof.
11. **No geometry.** The memo makes no claim about emergent spatial dimension, metric, curvature, volume, or signal distance. Those require additional locality/neighborhood/metric assumptions and are explicitly out of scope.

### 9.2 Open problems

* **P1 (Fiber characterization theorem).** For a nontrivial clock-free finite-state asynchronous frame, characterize the set of behaviors with a singleton total-behavior fiber (up to declared isomorphism) or with unique minimal profile; what structural conditions (e.g. transitivity of dependence, determinism/observability, no hidden states) suffice? Bruschi et al. give one classical point in the trace-language model; our deterministic output/guard frame needs its own characterization.
* **P2 (Componentwise lower bounds).** Given behavior, derive sharp lower bounds on each \(n_i\) (not just product) via projection invariants, interface testing profiles, or communication-complexity arguments. Pilot examples show global residual bounds are insufficient.
* **P3 (Exact complexity).** What is the complexity of deciding \(\mathrm{REALIZE}(\mathcal O,\mathfrak P_0,b)\) for finite behavior/total behavior? Where do information-fork-style undecidability results (Finkbeiner–Schewe 2005; Schewe–Finkbeiner 2006; Pnueli–Rosner 1990) translate to \(\mathfrak P_0\) with sharp model embeddings?
* **P4 (Minimal observer enrichment).** Given a property \(\Phi\), compute a minimal protocol enrichment (horizon, ports, action tests, refusal, causal-order observation) that makes it identifiable on a declared class; characterize irreducible ambiguity.
* **P5 (Correlation and marginal loss).** Integrate the Round-32/34 support/joint-correlation phenomena with the primitive-frame fiber formalism: what is the correct categorical object for joint supports, and when does an all-pair (or r-wise) condition become necessary or sufficient? (Round-32 establishes pairwise GC neither necessary nor sufficient in general.)
* **P6 (Observers at cuts).** Formalize an embedded observer protocol in \(\mathfrak P_0\) over downsets/cuts, including what causal order/availability is visible; relate to Chandy–Lamport consistent cuts and to distributed-knowledge definitions.
* **P7 (Geometry layer).** Once an interface/architecture class is identified (or a family of possible architectures is characterized), derive intrinsic neighborhood/distance/dimension invariants under declared communication/causal assumptions; determine which are observer-invariant and which need extra assumptions. Out of scope here.

---

## 10. Prior art (verified sources, theorem labels, caveats)

*Verification legend:* **FT** = full text or substantial PDF excerpt fetched and inspected; **MA** = metadata and abstract verified via search/DOI landing; **M** = metadata only. URLs are exact access targets used; DOI links are canonical when available. Where a theorem label was not verified in the primary text, I say so rather than inventing one.

### 10.1 Automata realization, minimization, and system theory

* **D. A. Huffman (1954), “The Synthesis of Sequential Switching Circuits,” *J. Franklin Inst.* 257, Part I 161–190; Part II 275–303.** DOIs: `10.1016/0016-0032(54)90574-8`, `10.1016/0016-0032(54)90618-3`. **M/MA.** Foundational sequential-circuit synthesis and flow-table minimization; older naming conventions.
* **E. F. Moore (1956), “Gedanken-experiments on sequential machines,” in *Automata Studies*, pp. 129–154 (De Gruyter).** DOI `10.1515/9781400882618-006`. **MA.** Machine equivalence/experiments; page ranges in secondary sources vary 129–153/154; exact theorem numbering not extracted.
* **J. R. Myhill (1957), “Finite Automata and the Representation of Events,” WADC Technical Report 57-624, pp. 112–137.** Bibliographic record only via CIR (`https://cir.nii.ac.jp/crid/1570854176000165888`); no public full text verified. **M.** Commonly paired with Nerode for the Myhill–Nerode theorem; I do not assign a theorem number from it.
* **A. Nerode (1958), “Linear automaton transformations,” *Proc. Amer. Math. Soc.* 9, 541–544.** DOI `10.1090/S0002-9939-1958-0135681-9`. **MA.** Right-congruence/residual characterization of finite automata; the standard label “Myhill–Nerode theorem” is textbook usage, not a numbered theorem quoted here.
* **M. O. Rabin and D. Scott (1959), “Finite Automata and Their Decision Problems,” *IBM J. Res. Dev.* 3(2), 114–125.** DOI `10.1147/rd.32.0114`. **M/MA.** Classical decision/equivalence results; note publication year 1959 (not 1957).
* **M. P. Schützenberger (1961), “On the definition of a family of automata,” *Information and Control* 4, 245–270.** DOI `10.1016/S0019-9958(61)80020-X`. **M.** Weighted automata/minimal realization lineage; relevant to scoped linear-algebraic realizations.
* **J. A. Brzozowski (1964), “Derivatives of regular expressions,” *J. ACM* 11(4), 481–494.** DOI `10.1145/321239.321249`. **M.** Derivative-based canonical automaton; note year 1964, not 1962.
* **B. L. Ho and R. E. Kalman (1966), “Effective construction of linear state-variable models from input/output functions,” *Regelungstechnik* 14, 545–548.** DOI `10.1524/auto.1966.14.112.545`. **MA.** Minimal linear realization from Markov parameters; linear/field scope only.
* **A. J. Tether (1970), “Construction of minimal linear state-variable models from finite input-output data,” *IEEE Trans. Automat. Control* 15(4), 427–436.** DOI `10.1109/TAC.1970.1099514`. **M.** Finite-data linear realization; not a general nonlinear state lower bound.
* **J. E. Hopcroft (1971), “An n log n algorithm for minimizing states in a finite automaton,” in *Theory of Machines and Computations*, pp. 189–196.** DOI `10.1016/B978-0-12-417750-5.50022-1`; Stanford report `https://www.cs.cmu.edu/~cdm/resources/Hopcroft1971.pdf`. **MA.** Partition-refinement minimization; relevant to canonical residual computation.
* **J. J. M. M. Rutten (2000), “Universal coalgebra: a theory of systems,” *Theoret. Comput. Sci.* 249(1), 3–80.** DOI `10.1016/S0304-3975(00)00056-6`. **MA.** Behavioral equivalence/final coalgebra framework; broad unification of system equivalences.
* **C. R. Shalizi and J. P. Crutchfield (2001), “Computational Mechanics: Pattern and Prediction, Structure and Simplicity,” *J. Stat. Phys.* 104(3–4), 817–879.** DOI `10.1023/A:1010388907793`; arXiv `cond-mat/9907176v2`. **MA.** Causal-state/ε-machine minimal predictive representations for stochastic processes; not a deterministic architectural uniqueness theorem in our sense.
* **I. V. Oseledets (2011), “Tensor-Train Decomposition,” *SIAM J. Sci. Comput.* 33(5), 2295–2317.** DOI `10.1137/090752286`. **M.** Tensor flattening/rank; relates to linear realization/TT rank, field/class scoped.
* **M. Fannes, B. Nachtergaele, R. F. Werner (1992), “Finitely correlated states on quantum spin chains,” *Comm. Math. Phys.* 144, 443–490.** DOI `10.1007/BF02099178`. **M.** Matrix-product/finitely correlated state realization; tensor-network prior art.

### 10.2 Finite-data identification and learning

* **M. C. Paull and S. H. Unger (1959), “Minimizing the number of states in incompletely specified sequential switching functions,” *IRE Trans. Electron. Comput.* 8(3), 356–367.** DOI `10.1109/TEC.1959.5222697`. **MA.** Incomplete-machine minimization complexity; early evidence finite/incomplete data changes the problem.
* **E. M. Gold (1978), “Complexity of automaton identification from given data,” *Information and Control* 37(3), 302–320.** DOI `10.1016/S0019-9958(78)90562-4`. **MA.** Identification from finite data is computationally hard; no unrestricted identification from finite samples.
* **D. Angluin (1987), “Learning regular sets from queries and counterexamples,” *Information and Computation* 75(2), 87–106.** DOI `10.1016/0890-5401(87)90052-6`. **MA.** Exact active learning with equivalence oracle; shows what extra oracle resolves finite-horizon ambiguity.

### 10.3 Structural/system identifiability and inverse problems

* **R. E. Kalman (1960), “On the general theory of control systems,” *Proc. First IFAC Congress* 1, 491–502.** URL `https://www.sciencedirect.com/science/article/abs/pii/S1474667017700948`. **MA.** Controllability/observability/state-space; conceptual root of realization/identifiability.
* **R. Bellman and K. J. Åström (1970), “On structural identifiability,” *Math. Biosci.* 7(3–4), 329–339.** DOI `10.1016/0025-5564(70)90132-X`. **MA.** Original local/global identifiability definitions via discrepancy minima; caveat: modern usage often restates identifiability as uniqueness of parameter/output behavior, and definitions vary.
* **A. F. Villaverde, A. Barreiro, A. Papachristodoulou (2016), “Structural Identifiability of Dynamic Systems Biology Models,” *PLOS Comput. Biol.* 12(10):e1005153.** DOI `10.1371/journal.pcbi.1005153`. **MA.** Modern definition/method survey; not a trace/automata theorem.
* **O. Chis, J. R. Banga, E. Balsa-Canto (2011), “Structural identifiability of systems biology models: a critical comparison of methods,” *PLoS ONE* 6(11):e27755.** DOI `10.1371/journal.pone.0027755`. **MA.** Methods comparison; note publication details vary in search snippets; cite with care.

### 10.4 Causal-model identifiability, equivalence, and intervention

* **T. S. Verma and J. Pearl (1990), “Equivalence and synthesis of causal models,” *UAI '90*, pp. 255–270 (also UCLA TR R-150, with page variants 220–227).** ACM record `https://dlnext.acm.org/doi/10.5555/647233.719736`; TR `https://ftp.cs.ucla.edu/pub/stat_ser/R150.pdf`. **MA.** Observational equivalence without latent variables = same skeleton and unshielded colliders; latent-variable case needs extra care (do not overgeneralize).
* **C. Meek (1995), “Causal inference and causal explanation with background knowledge,” *UAI 1995*, pp. 403–410; and “Strong completeness and faithfulness in Bayesian networks,” *UAI 1995*, pp. 411–418.** DBLP `https://www.vldb.org/dblp/db/conf/uai/uai1995.html`. **M.** Orientation rules/background knowledge; later work formalizes equivalence classes.
* **J. Tian and J. Pearl (2002), “A General Identification Condition for Causal Effects,” *AAAI-02*, pp. 567–573.** PDF `https://aaai.org/Papers/AAAI/2002/AAAI02-085.pdf`. **MA.** Search identifies Theorem 1 on p. 3; necessary-and-sufficient criterion for single treatment effects on all other variables, sufficient criterion for target set (abstract); I did not re-derive the criterion.
* **I. Shpitser and J. Pearl (2006), “Identification of Joint Interventional Distributions in Recursive Semi-Markovian Causal Models,” *AAAI-06*, pp. 1219–1226.** PDF `https://aaai.org/Papers/AAAI/2006/AAAI06-191.pdf`. **MA.** Search reports Theorem 5 (hedge criterion) and completeness of do-calculus for this identification problem; labels not fully re-read.
* **E. Bareinboim and J. Pearl (2016), “Causal inference and the data-fusion problem,” *PNAS* 113(27), 7345–7352.** DOI `10.1073/pnas.1510507113`. **MA.** Multi-source/interventional identifiability; conceptual analogy only.
* **T. S. Richardson and P. Spirtes (2002), “Ancestral graph Markov models,” *Ann. Statist.* 30(4), 962–1030.** DOI `10.1214/aos/1031689015`. **M.** Latent-variable graph equivalence classes; prior art for observer/interventional equivalence notions.
* **P. Spirtes, C. Glymour, R. Scheines (2000), *Causation, Prediction, and Search*, 2nd ed., MIT Press.** `https://mitpress.mit.edu/9780262527927/`. **M.**
* **J. Pearl (2009), *Causality: Models, Reasoning, and Inference*, 2nd ed., Cambridge Univ. Press.** ISBN 978-0-521-89560-6; front matter `https://assets.cambridge.org/97805218/95606/frontmatter/9780521895606_frontmatter.pdf`. **M.** Do-calculus/interventions; conceptual analogy: observational equivalence vs interventional equivalence parallels in-situ vs contextual/interface equivalence.
* **J. Peters, D. Janzing, B. Schölkopf (2017), *Elements of Causal Inference*, MIT Press.** `https://mitpress.mit.edu/9780262344296/`. **M.**

### 10.5 Trace theory, asynchronous automata, regions, and Petri-net synthesis

* **A. Mazurkiewicz (1977), “Concurrent Program Schemes and their Interpretations,” DAIMI Report PB-78.** DOI `10.7146/dpb.v6i78.7691`. **MA.** Traces as labeled partial orders; origin of trace theory.
* **A. Mazurkiewicz (1987), “Trace theory,” in *Lectures on Petri Nets II*, LNCS (DOI `10.1007/3-540-17906-2_30`).** **MA.** Standard trace-theory reference; exact volume/pages not independently checked.
* **W. Zielonka (1987), “Notes on finite asynchronous automata,” *RAIRO—Theoret. Inform. Appl.* 21(2), 99–135.** DOI `10.1051/ita/1987210200991`; PDF `https://www.numdam.org/item/ITA_1987__21_2_99_0.pdf`. **FT.** Verified Theorem 4.4 (every finite asynchronous automaton's trace language is regular) and Theorem 4.5 (every regular trace language is recognized by a finite deterministic asynchronous automaton), with processes/`Dom(a)` action domains as in our \(\mathfrak P_0\). Caveat: construction may blow up; their notion of regular trace language and recognition differs from our output/guard behavior frame.
* **V. Diekert and G. Rozenberg (eds.) (1995), *The Book of Traces*, World Scientific.** DOI `10.1142/2563`. **M.** Handbook.
* **D. Bruschi, G. Pighizzini, N. Sabadini (1988), “On the existence of the minimum asynchronous automaton and on decision problems for unambiguous regular trace languages,” *STACS 88*, LNCS 294, pp. 334–345.** DOI `10.1007/BFb0035857`; AIR record `https://air.unimi.it/handle/2434/214287`. **MA** (abstract) plus secondary descriptions; full text not accessed. Reported criterion: unique minimum for every recognizable trace language iff dependence relation is transitive; nontransitive dependence can yield non-isomorphic state-minimal realizations. Caveat: theorem number not verified and model is trace language, not output/refusal automata.
* **A. Ehrenfeucht and G. Rozenberg (1990), “Partial (Set) 2-Structures. Part II: State Spaces of Concurrent Systems,” *Acta Informatica* 27(4), 343–368.** DOI `10.1007/BF00264612`. **M.** Theory of regions precursor; inverse reconstruction of concurrent state spaces.
* **J. Desel and W. Reisig (1996), “The Synthesis Problem of Petri Nets,” *Acta Informatica* 33(4), 297–315.** PDF `https://www.mimuw.edu.pl/~sl/teaching/21_22/TW/LITERATURA/desel1996.pdf`; DBLP `https://dblp1.uni-trier.de/db/journals/acta/acta33.html`. **MA.** Region-based Petri-net synthesis from transition systems; exact DOI not relied upon here.
* **É. Badouel, L. Bernardinello, P. Darondeau (2015), *Petri Net Synthesis*, Springer.** DOI `10.1007/978-3-662-47967-4`. **M.** Comprehensive synthesis reference.
* **N. Baudru (2011), “Compositional synthesis of asynchronous automata,” *Theoret. Comput. Sci.* 412(29), 3701–3716.** DOI via ScienceDirect PII `S0304397511002672` / `10.1016/j.tcs.2011.03.030`. **MA.** Compositional Zielonka-style synthesis.
* **W. M. P. van der Aalst et al. (2008), “Process mining: a two-step approach to balance between underfitting and overfitting,” *Software & Systems Modeling* 9, 87–111.** DOI `10.1007/s10270-008-0106-z`; and W. van der Aalst, “Process mining,” *Commun. ACM* 55(8), 76–83 (2012), URL `https://dl.acm.org/doi/fullHtml/10.1145/2240236.2240257`. **MA.** Applied inverse problem from event logs; incomplete/noisy/conformance caveats, not exact total-behavior realization.

### 10.6 Distributed synthesis, partial information, and asynchronous realizability

* **A. Pnueli and R. Rosner (1989), “On the synthesis of a reactive module,” *POPL 1989*, pp. 179–190.** DOI `10.1145/75277.75293`. **MA.** Single-module reactive synthesis (decidable doubly exponential for finite-domain variables); do not conflate with the distributed undecidability result.
* **A. Pnueli and R. Rosner (1990), “Distributed Reactive Systems Are Hard to Synthesize,” *FOCS 1990*, pp. 746–757.** DOI `10.1109/FSCS.1990.89597`. **MA.** Main undecidability result: distributed realizability for architecture \(A_0\) (two independent processes, no communication) with LTL is undecidable; hierarchical architectures decidable but non-elementary. Theorem number not extracted; 1989 vs 1990 distinction matters.
* **O. Kupferman and M. Y. Vardi (2001), “Synthesizing Distributed Systems,” *LICS 2001*, pp. 2–12.** DOI `10.1109/LICS.2001.932514`; PDF `https://www.cs.rice.edu/~vardi/papers/lics01.pdf`. **MA.** Decidable sufficient conditions based on linear/cyclic process orders; not an if-and-only-if for all architectures.
* **B. Finkbeiner and S. Schewe (2005), “Uniform Distributed Synthesis,” *LICS 2005*, pp. 321–330.** DOI `10.1109/LICS.2005.53`; PDF `https://finkbeiner.groups.cispa.de/_assets/paper.BUE6QkoK.pdf`. **FT.** Verified Theorem 3.1: architecture weakly ordered iff it has no information fork; main result: synthesis decidable iff architecture has no information fork, with a uniform algorithm for decidable cases; undecidability uses LTL or CTL, works for all ω-regular tree specs including μ-calculus. Caveat: synchronous shared-variable/broadcast model, not clock-free async.
* **S. Schewe and B. Finkbeiner (2006), “Synthesis of Asynchronous Systems,” *LOPSTR 2006*, pp. 127–142.** DOI `10.1007/978-3-540-71410-1_10`; PDF `https://finkbeiner.groups.cispa.de/_assets/paper.CsX2LgIt.pdf`. **FT.** Verified Theorem 1 (single black-box full scheduling: EXPTIME-complete for CTL/μ-calculus, 2EXPTIME-complete for CTL*), Theorem 2 (scheduler-independent 2EXPTIME/3EXPTIME), Theorem 3 (undecidable for ≥2 black-box processes with CTL or LTL under full scheduling, by reduction from PCP); abstract: decidable iff at most one process implementation is unknown. Caveat: their async model has shared variables and schedulers, not our rendezvous/trace frame.
* **S. Schewe (2014), “Distributed synthesis is simply undecidable,” *Inform. Process. Lett.* 114(4), 203–207.** DOI `10.1016/j.ipl.2013.11.012`. **MA.** Synchronous distributed synthesis undecidable even for simple safety/reachability specs in LTL∩ACTL; caveat synchronous.
* **P. Gastin and N. Sznajder (2013), “Fair Synthesis for Asynchronous Distributed Systems,” *ACM Trans. Comput. Logic* 14(2), Art. 9.** DOI `10.1145/2480759.2480761`. **MA.** Signal-based immediate communication, uncontrollable environment, fair behaviors; decidability for strongly connected communication graphs; model differs from rendezvous/Zielonka automata.
* **A. Muscholl and I. Walukiewicz (2014), “Distributed Synthesis for Acyclic Architectures,” *FSTTCS 2014*, LIPIcs 29, 639–651.** DOI `10.4230/LIPIcs.FSTTCS.2014.639`; arXiv `1402.3314`. **MA.** Zielonka automata with rendezvous actions and fixed acyclic communication graph; decidable for local ω-regular specs; acyclic special case complementing undecidability.

### 10.7 Process equivalences, observers, and testing

* **R. Milner (1980), *A Calculus of Communicating Systems*, LNCS 92, Springer.** DOI `10.1007/3-540-10235-3`. **M.** CCS/bisimulation.
* **M. Hennessy and R. Milner (1985), “Algebraic laws for nondeterminism and concurrency,” *J. ACM* 32(1), 137–161.** DOI `10.1145/2455.2460`. **MA.** Bisimulation is a congruence for CCS-style composition.
* **R. De Nicola and M. Hennessy (1984), “Testing equivalences for processes,” *Theoret. Comput. Sci.* 34(1–2), 83–133.** DOI `10.1016/0304-3975(84)90113-0`. **MA.** Testing equivalence and observer capabilities; motivation for protocol-relative observer classes.
* **S. Abramsky (1987), “Observation equivalence as a testing equivalence,” *Theoret. Comput. Sci.* 53(2–3), 225–241.** DOI `10.1016/0304-3975(87)90065-X`. **MA.** Testing/observation equivalence connection.
* **R. J. van Glabbeek (2001), “The Linear Time – Branching Time Spectrum I,” in *Handbook of Process Algebra*, ch. 1, pp. 3–99, Elsevier.** DOI `10.1016/B978-044482830-9/50019-9`. **MA.** Uniform comparison of trace/failures/ready/simulation/bisimulation semantics; abstract notes 15 distinct semantics for finitely branching concrete sequential processes (earlier version had 12); caveat edition/version matters.

### 10.8 No-clock distributed systems and coordination primitives

* **L. Lamport (1978), “Time, Clocks, and the Ordering of Events in a Distributed System,” *Commun. ACM* 21(7), 558–565.** DOI `10.1145/359545.359563`. **MA.** Happens-before partial order; no global clock.
* **K. M. Chandy and L. Lamport (1985), “Distributed Snapshots: Determining Global States of Distributed Systems,” *ACM Trans. Comput. Syst.* 3(1), 63–75.** DOI `10.1145/214451.214456`. **MA.** Consistent cuts/global snapshots as protocol achievements.
* **F. Mattern (1993), “Efficient Algorithms for Distributed Snapshots and Global Virtual Time Approximation,” *J. Parallel Distrib. Comput.* 18(4), 423–434.** DOI `10.1006/jpdc.1993.1075`. **MA.** Consistent snapshots without FIFO assumptions.
* **M. P. Herlihy (1991), “Wait-Free Synchronization,” *ACM Trans. Program. Lang. Syst.* 13(1), 124–149.** DOI `10.1145/114005.102808`. **MA.** Consensus hierarchy; communication/synchronization primitives have different implementability power, supporting primitive-relative resource accounting.

### 10.9 Novelty boundaries

* **Classical/established:** Myhill–Nerode/Moore residual quotient and minimization; Ho–Kalman/Tether linear realization; finite-data identification complexity; structural identifiability; causal graph equivalence/do-calculus; trace theory, Zielonka asynchronous automata, regions/Petri synthesis; distributed synthesis undecidability/decidability boundaries; process/testing/bisimulation equivalences; happens-before and consistent cuts.
* **Independent lane contribution (not priority claim):** the pilot exact finite frame results (13,584/6,768 counts, Pareto tradeoff family, `N*`, horizon table, observer counts, frame overlaps), and the explicit scope audit of C1. These are small exact witnesses/finite enumerations; analogous phenomena are expected from the classical ingredients, and no novelty is claimed for the underlying mechanisms.
* **New formulation:** primitive-frame-relative inverse realization with (i) identifiability envelopes, (ii) cost-vector Pareto/refinement stratification, (iii) typed certificate calculus with scope obligations, (iv) observer-protocol quotient lattice, and (v) the IR-2 atlas design. Whether these formulations are fruitful is to be judged by future theorem/experiment outcomes.
* **Speculation/open:** that a general characterization theorem can relate dependence transitivity/observability to uniqueness classes in output/refusal asynchronous frames; that componentwise lower bounds can be derived from a general projection/information invariant; that geometry invariants can be recovered after architecture class identification. These are open, not established.

---

## 11. Synthesis points and handoff

1. **Adopt primitive frames and fibers as the base language.** Any future claim of the form “behavior B forces architecture property P” should specify \((\mathfrak P,\mathsf{Obs},\mathcal O,\simeq,\mathrm{Cost},b)\) and provide either an identifiability proof or a witness pair. This directly answers the brief's inverse-realization direction and prevents hidden-clock/geometry assumptions.
2. **Do not rely on unrestricted C1.** Keep the classical sequential total-behavior residual theorem as a theorem of that frame; in multi-component frames use fibers, Pareto frontiers, and ambiguity sets. The inherited Round-30/32/34 results and pilot witnesses are counterexamples to componentwise uniqueness/factorization.
3. **Separate the three observer notions.** In-situ protocol equivalence, contextual/interface interchangeability, and state-residual equivalence are distinct; report which one is claimed. A trace-only equivalence is not automatically a congruence in concurrent/partial-guard frames.
4. **Build IR-2 as the next exact lab.** Reuse the pilot's exact rules but commit code, certificates, independent verifier, corruption tests, and a blinded inference stage. Include F_mixed/F_indep and trace observation to exercise real concurrency, and run N=3 with orbit-pruned enumeration.
5. **Formalize the light core in Lean.** The highest-value formal statements are: protocol-refinement monotonicity; fiber identifiability/witness types; the exact finite \(\mathcal O_\star\)/`N*` witnesses; trim normal form behavior preservation and its contextual non-congruence. Do not formalize universal “minimal realization unique” outside the sequential class.
6. **Track resource accounting explicitly.** For every frontier/certificate, record raw vs trim counts, labeled vs unlabeled quotient, cost vector, recoder/table charges, and observer cost. The program's attention to hidden coordination/scheduling/communication assumptions is best implemented as a mandatory frame record in every artifact.
7. **Respect model differences in prior art.** Synchronous shared-variable synthesis, scheduler-based asynchronous synthesis, signal/reduced models, rendezvous/Zielonka automata, and trace languages are not interchangeable; when citing undecidability/decidability, state the translation or the model difference.
8. **Preserve history and negative evidence.** Keep the Round-32 refutation, Round-34 errata, and any failed IR-2 hypotheses as additive records; do not rewrite them into apparent successes.

---

## Appendix A. Exact pilot outputs and witnesses

*All numbers below are exact outputs of the throw-away lane scripts (`/tmp/nstc_inv/atlas2.py`, `analyze.py`, `verify_witness.py`; not committed). Components are labeled; outputs ordered; disabled action symbol \(\mathrm D\) is observed; trim normal form; local state bound 2; total behavior minimization with initial observation included.*

### A.1 Frame counts and fiber structure

| Frame (participation of a; b) | normalized raw pairs | trim canonical architectures | total behavior classes |
|---|---:|---:|---:|
| F_shared: ({0,1}; {0,1}) | 110,224 | 13,584 | 6,768 |
| F_mixed: ({0,1}; {0}) | 13,280 | 2,056 | 1,120 |
| F_indep: ({0}; {1}) | 1,600 | 256 | 144 |

Cross-frame behavior overlaps (exact serialization keys; hashes used only as labels and verified collision-free):
F_shared ∩ F_mixed = 1,120; F_shared ∩ F_indep = 144; F_mixed ∩ F_indep = 60; triple = 60; union = 6,768; behaviors in \(\ge2\) frames = 1,204.

F_shared fiber-size distribution (fiber size: number of behavior classes):
\[
\{1:5648,\ 2:520,\ 3:40,\ 4:104,\ 6:40,\ 7:16,\ 8:24,\ 9:28,\ 10:32,\ 11:72,\ 12:48,\ 13:96,\ 15:8,\ 17:8,\ 19:16,\ 21:40,\ 23:24,\ 169:4\}.
\]
Behaviors with \(>1\) canonical architecture: 1,120. Max fiber: 169.

F_mixed fiber-size distribution: \(\{1:776,\ 2:68,\ 3:252,\ 9:4,\ 11:4,\ 12:4,\ 13:8,\ 39:4\}\).
F_indep fiber-size distribution: \(\{1:100,\ 3:40,\ 9:4\}\).

### A.2 Profile sets, residual sizes, and Pareto frontiers (F_shared)

Minimal quotient (total-behavior residual) sizes: \(\{1:16,\ 2:656,\ 3:3436,\ 4:2660\}\).

Cross-tab of residual size and set of realizable local-state profiles \((n_0,n_1)\):

| residual size | profile set | number of behaviors |
|---:|---|---:|
| 1 | \(\{(1,1)\}\) | 4 |
| 1 | \(\{(1,1),(1,2),(2,1),(2,2)\}\) | 12 |
| 2 | \(\{(1,2),(2,1),(2,2)\}\) | 116 |
| 2 | \(\{(1,2),(2,2)\}\) | 180 |
| 2 | \(\{(2,1),(2,2)\}\) | 180 |
| 2 | \(\{(2,2)\}\) | 180 |
| 3 | \(\{(2,2)\}\) | 3,436 |
| 4 | \(\{(2,2)\}\) | 2,660 |

Pareto frontier sizes (cost vector \((n_0,n_1)\)): 116 behaviors have frontier size 2, each with frontier \(\{(1,2),(2,1)\}\); all other 6,652 have frontier size 1. All 116 tradeoff behaviors have realizable profile set \(\{(1,2),(2,1),(2,2)\}\) (the \((2,2)\) profile is dominated). Behaviors with singleton profile set and \(>1\) canonical architecture: 632. Tradeoff behaviors with multiple architectures at a Pareto profile: 12.

Local synchronizability variation: 648 behavior classes have varying `(sync0,sync1)` over their fiber. Example key `a35e711d4c6ca9e5` realizes all four values:
* `(true,true)` profile \((1,1)\);
* `(true,false)` profile \((1,2)\);
* `(false,true)` profile \((2,1)\);
* `(false,false)` profile \((2,2)\);
with the corresponding architectures listed in the lane stdout (e.g. profile \((1,2)\): \(m_0=(1,(0),((-1,0),))\), \(m_1=(2,(0,0),((-1,1),(-1,0)))\)).

### A.3 Headline witnesses

**(1) \(\mathcal O_\star\): one-shot shared action (Pareto tradeoff, labeled frame).**
Architecture table format \(m=(n,\text{outputs};\ \delta(0),\delta(1),\dots)\), row entries `(a,b)`, `-` undefined:

| profile | \(m_0\) | \(m_1\) | reachable global confs | residual classes | `(sync0,sync1)` |
|---|---|---|---:|---:|---|
| \((1,2)\) | \((1,(0);\ (-,0))\) | \((2,(0,0);\ (-,1),\ (-,-))\) | 2 | 2 | `(true,false)` |
| \((2,1)\) | \((2,(0,0);\ (-,1),\ (-,-))\) | \((1,(0);\ (-,0))\) | 2 | 2 | `(false,true)` |
| \((2,2)\) | \((2,(0,0);\ (-,1),\ (-,-))\) | \((2,(0,0);\ (-,1),\ (-,-))\) | 2 | 2 | `(false,false)` |

All three minimize to the same canonical behavior serialization:
`(((0,0), (('D','D'), (0,0)), (0,1)), ((0,0), (('D','D'), ('D','D')), (1,1)))`.
Exact total behavior: initial observation \((0,0)\); `a` disabled always; `b` enabled once emitting \((0,0)\); thereafter all actions disabled. Note gauge caveat: \((1,2)\) and \((2,1)\) are related by component swap; treat as gauge-equivalent if the frame quotients component permutations.

**(2) `forced_2_2`: one-shot action changing both local outputs.**
\(m_0=(2,(0,1);\ (-,1),\ (-,-))\), \(m_1=(2,(0,1);\ (-,1),\ (-,-))\). Profile set singleton \(\{(2,2)\}\); residual size 2; reachable global configurations 2; behavior: initial \((0,0)\); `a` disabled; one `b` emits \((1,1)\); thereafter both actions disabled. Realization at profiles with a 1-state component is impossible because both components' observable outputs must change and both participate in `b`; the pilot exhaustive enumeration confirms profile set singleton.

**(3) `N*`: non-isomorphic same-profile minimal pair (key `e768a9d39b2b4b1d`).**
\[
m_0^A=(2,(0,0);\ (-,1),(0,-)),\qquad
m_0^B=(2,(0,0);\ (1,0),(-,-)),\qquad
m_1=(2,(0,1);\ (-,1),(1,-)).
\]
Both \((m_0^A,m_1)\) and \((m_0^B,m_1)\) have profile \((2,2)\), 3 reachable global configurations, residual size 3, and identical minimal behavior serialization
`(((0,0), (('D','D'), (0,1)), (0,1)), ((0,1), ((0,1), ('D','D')), (2,1)), ((0,1), (('D','D'), ('D','D')), (2,2)))`.
They are not isomorphic (local state 0 fixed; tables differ; component swap is blocked since \(m_1\) outputs \((0,1)\) while \(m_0\) outputs \((0,0)\)). Behavior: initial \((0,0)\); `a` disabled; `b` gives \((0,1)\); then `a` gives \((0,1)\); then both disabled. Profile set for this behavior is singleton \(\{(2,2)\}\), so both are Pareto-minimal under cost vectors depending only on the profile.

**(4) Horizon ambiguity pair at \(L=3\) (keys `ae482cbc07fb9779` (2-state) and `177609642ba02fcd` (4-state)).**
\(M_1\): states 0,1; \(T_0=(0,1)\) (`a` self, `b` to 1), \(T_1=(0,1)\); out row 0: `(D,(0,0))`, row 1: `((0,0),D)`; all state observations \((0,0)\).
\(M_2\): states 0,1,2,3; \(T_0=(0,1), T_1=(2,1), T_2=(2,3), T_3=(3,3)\); out rows: 0 `(D,(0,0))`, 1 `((0,0),D)`, 2 `(D,(0,0))`, 3 `(D,D)`; all state observations \((0,0)\).
They agree on all words of length \(\le3\); the word `b a b a` \((1,0,1,0)\) has output sequences ending `(0,0)` for \(M_1\) and `D` for \(M_2\), so they first differ at length 4.

**(5) Observer separation examples.**
* Difference in component 1 only: \(M=(m_0,m_1)\) with \(m_0=(1,(0);((0,0)))\), \(m_1=(1,(0);((0,0)))\) versus \(m_1'=(1,(1);((0,0)))\). Full protocol distinguishes initial output \((0,0)\) vs \((0,1)\); port-0-only protocol gives the same behavior.
* Difference in `b` guard only: e.g. one-state machines with `a` self-loop and `b` self-loop vs `a` self-loop and `b` undefined; action-`a`-only protocol (and port-0 only) cannot distinguish them; full protocol can.

### A.4 Horizon and observer tables

| horizon \(L\) | signature classes | classes merging \(>1\) total behavior |
|---:|---:|---:|
| 1 | 100 | 96 |
| 2 | 3,208 | 1,096 |
| 3 | 6,056 | 504 |
| 4 | 6,720 | 48 |
| 5 | 6,768 | 0 |

Observer protocol counts on F_shared canonical architectures (13,584 architectures; 6,768 full behavior classes):

| protocol | classes |
|---|---:|
| full: both actions, ordered outputs, refusal observed | 6,768 |
| port-0 only: both actions, \(o_0\) only | 980 |
| action-`a` only: both outputs | 56 |
| action-`a` only + port-0 only | 12 |

### A.5 Exact-serialization grouping and runtime

Grouping by exact canonical behavior serialization gives the same counts as the 16-hex display tags (verified: 6,768 exact signature classes = 6,768 hash buckets, max distinct signatures per bucket = 1, collisions = 0). Full F_shared enumeration + analysis ran in ≈7.8 seconds in this environment (Python 3, exact integers/tuples). The pilot did not use randomness; all witnesses above were rechecked by `verify_witness.py` (outputs matched serializations reproduced).

---

## Appendix B. Compact recurrence/pseudocode for IR-2

```
entries_local(n, actions):          # all partial local tables with outputs
  for outs in {0,1}^n:
    for each action a:
      table[a] in ({-1,0,...,n-1})^n   # -1 = undefined
  yield (n, outs, table)

reachable(M0, M1, parts):            # BFS over global configs; disabled actions excluded
  start = (0,0); R = {start}; queue = [start]
  while queue:
    c = pop(queue)
    for a in actions:
      if all(delta_i[c_i][a] != -1 for i in parts[a]):
        c' = update participants; add c' to R/queue
  return R

behavior(M0, M1, parts, Obs):
  build reachable deterministic Mealy/Moore machine:
    obs[c] = visible_output(Obs, c)
    trans[c][a] = c' if a enabled else c
    out[c][a] = visible_output(Obs, c') if enabled else refusal_symbol(Obs)
  if Obs.is_trace: quotient words by independent-action commutation before building tree

minimize_mealy(M):                   # exact partition refinement
  initial partition by (obs[s], out[s])
  refine by (obs[s], out[s], class(trans[s][a]) for all a) until stable
  canonical BFS serialization from class of initial state; return serialization

trim(M, parts):                      # Lemma 4.4; behavior-preserving for closed M
  R = reachable(M)
  used_i = states occurring in R
  exercised_i(s,a) = exists c in R with c_i=s and a enabled at c
  set delta_i(s,a) = -1 if not exercised_i(s,a)
  restrict states to used_i; canonicalize numbering

atlas(frame):
  A_set = dedup(canonicalize(trim(M)) for M in all local pairs)
  group A_set by exact behavior serialization per Obs
  for each fiber:
    profiles = set(cost(A) for A in fiber)
    frontier = pareto_min(profiles)             # cost order declared
    properties = ranges over fiber
    witnesses = minimal pairs with differing property
    horizon/observer/quotient stats over declared protocols
  emit JSON + certificate bundle; run independent verifier and corruption suite
```

**Minimal Lean targets (proposed, not implemented here):**
1. `protocol_refinement_identifiable_monotone` — Lemma 3.2 as abstract theorem over behavior maps and equivalence relations.
2. `fiber_identifiable_iff_constant` / `nonidentifiability_witness` — Definition 3.1 in a finite type.
3. `trim_preserves_behavior` and `trim_not_congruence` — Lemma 4.4 with explicit finite examples.
4. `Ostar_tradeoff` and `Nstar_same_profile_noniso` — finite tables + `decide`/inductive proofs of behavior equality and non-isomorphism; no `native_decide`, `sorry`, `admit`, `unsafe`, or custom axioms.
5. `observer_quotient_refinement` — partition refinement monotonicity for declared protocols.

---

*End of memo. This lane owns only this file; no other repository artifact was modified.*
