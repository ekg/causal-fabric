# Embedded observers: operational inference, clocks, depth, horizons, and simultaneity

**Status:** foundational lane memo, inaugural NSTC cycle  
**Scope:** finite, classical, message-passing models unless an extension is explicitly identified. The experiments below are **proposed exact experiments with hand-derived predictions**, not claims that laboratory code has already been run. No consciousness, human agency, continuum spacetime, or quantum measurement is built into the basic definition of an observer.

## 1. Executive position

The central discipline is:

> An embedded observer does not operationally possess a global run. It possesses a physically instantiated local record, produced under a declared protocol, and reasons relative to a declared class of admissible realizations.

This yields five elementary but load-bearing consequences.

1. **Interaction gives an equivalence class, not a unique universe.** A transcript can rule out realizations that cannot produce it; it cannot select among realizations that produce the same transcript under every allowed protocol.
2. **A clock is initially only a local order/counter.** Remote time comparison, clock-rate comparison, and simultaneity require additional protocol and physical assumptions. Causal-chain length is not automatically proper time.
3. **Causal, epistemic, and protocol horizons are different.** Membership in an actual model's causal past does not imply presence in the observer's record, and failure to receive a signal at a finite stage does not imply that no signal will ever arrive.
4. **Distributed knowledge is not localized physical knowledge.** Pooling several observers' records can determine a fact that no observer can yet act on. Communication changes the epistemic state; the pooling operation itself is not a physical signal.
5. **Observer dependence is not automatically gauge, and invariance is not automatically physical.** A quantity must be indexed by a protocol, a resource bound, and a realization class before its status can be assessed.

The closest prior frameworks are Lamport's happens-before relation and logical clocks, Halpern–Moses knowledge in distributed systems, Markopoulou's internal causal-past description of causal sets, operational/probabilistic spacetime models, and relational quantum descriptions. The synthesis here makes no priority claim. Its immediate mathematical content is a collection of small definitional theorems and counterexamples; its physical interpretation is conditional on the bridge assumptions in §8.

### Claim-status vocabulary

- **[E] Established literature:** attributable to a cited source, with that source's hypotheses.
- **[D] Derived here:** follows from the definitions in this memo; “derived” does not mean physically confirmed or novel.
- **[F] Formal synthesis:** a proposed definition or taxonomy intended to make later theorems precise.
- **[A] Analogy only:** a suggestive resemblance that is not presently a derivation.
- **[S] Speculation:** a research hypothesis requiring new assumptions, evidence, or proof.

## 2. What is an embedded observer?

### 2.1 Finite asynchronous interaction system

**[F] Definition 2.1 (interaction system).** A finite asynchronous interaction system consists of:

- a finite set $P$ of processes and a finite set $E$ of events, with $\pi:E\to P$;
- for each $p\in P$, a strict total order $<_p$ on $E_p=\pi^{-1}(p)$, representing the order in which that process undergoes events;
- a set of messages, each with a unique send event $s$ and receive event $r$, subject to $s\prec r$ in the causal order below;
- observation and action alphabets and maps assigning to each event its local observation and the action, if any, taken there.

The **causal preorder** $\preceq$ is the reflexive-transitive closure of the process orders and send–receive pairs. A well-formed system is required to be acyclic, so $\preceq$ is a partial order. Write $e\lessdot f$ when $f$ covers $e$. A **run** includes the events, their order and message matching, observations/actions, and any hidden variables specified by the realization. A **realization** is a set of admissible runs together with their hidden structure.

This is the standard distributed-systems pattern: Lamport's 1978 paper defines happened-before as a partial order and then adds logical clocks; it does not identify an arbitrary total timestamp order with physical simultaneity [1]. The finiteness above is a laboratory choice, not a physical postulate.

**No global clock is assumed.** The index $n$ in $e_{p,n}$ counts events along $p$'s own history. It is not a background time shared by other processes.

### 2.2 Local records and protocols

**[F] Definition 2.2 (record).** For a run $r$, the local record of $p$ through its $n$th event is
$$
\tau_p^n(r)=(a_{p,1},y_{p,1},\ldots,a_{p,n},y_{p,n}),
$$
where actions and observations are listed in local order. A bounded-memory observer may retain only $M_p(\tau_p^n)$; the full-record case is the perfect-recall special case.

An embedded observer $O=(p,\Pi,M,h_0)$ consists of a process, an optional memory map, initial local data $h_0$, and a deterministic protocol
$$
\Pi:\{\text{finite local records}\}\longrightarrow\{\text{actions}\}.
$$
Actions can include emitting a probe, choosing a measurement setting, sending a payload, updating a counter, or halting with a decision. Randomization, if later admitted, must be represented by an explicit random seed or probability law; it is not silently absorbed into “choice.”

**Resource convention.** The exact core counts local events, messages, record states, and protocol horizon. These counts have no energy, duration, length, or thermodynamic units. Group-knowledge calculations performed by an external analyst are not automatically protocols available to the observers.

### 2.3 Three levels that must not be conflated

1. **Object level:** a particular run has events and a causal order.
2. **Realization level:** a candidate universe class $\mathfrak U$ may contain runs with different causal orders, hidden events, channels, or geometries.
3. **Epistemic level:** the observer knows only which candidates in $\mathfrak U$ remain compatible with its record and protocol.

Using the object-level order to define information flow does **not** mean that the observer has inferred that order. If $\mathfrak U$ contains only one order, that order is prior model input. If the transcript is to identify order, $\mathfrak U$ must initially contain alternatives.

## 3. Operational inference as exact candidate elimination

### 3.1 Record equivalence and knowledge

Fix a protocol $\Pi$ and candidate realization class $\mathfrak U$. Pointed runs are $(r,n)_p$, where $n$ is local to $p$. Define
$$
(r,n)_p\sim_p(r',n')_{p'}
\quad\Longleftrightarrow\quad
p=p'\ \text{and}\ \tau_p^n(r)=\tau_{p'}^{n'}(r').
$$

**[F] Definition 3.1 (model-relative knowledge).** For a property $\varphi$ of pointed runs,
$$
(r,n)_p\models K_p\varphi
\quad\Longleftrightarrow\quad
\forall(r',n')\sim_p(r,n)_p,\quad (r',n')\models\varphi.
$$

This is precise information relative to $\mathfrak U$, $\Pi$, and the record—not psychological certainty. It is factive by construction because the actual pointed run belongs to its own equivalence class. It also idealizes the observer as able to compute all consequences of the candidate class; computational cost must be charged separately if that idealization is removed.

For a group $G$, a group-pointed run $(r,\mathbf n_G)$ carries a vector $\mathbf n_G=(n_p)_{p\in G}$ of local indices. Extend $\sim_p$ to such runs by comparing only the $p$th local records, leaving the other indices arbitrary. **Distributed knowledge** is then obtained by intersecting the members' indistinguishability relations:
$$
\sim_G^D=\bigcap_{p\in G}\sim_p,
\qquad
(r,\mathbf n_G)\models D_G\varphi
\iff
\text{every $\sim_G^D$-equivalent group-pointed run satisfies $\varphi$}.
$$
Equivalently, an external analyst pools the local records. “Everybody knows,” $E_G\varphi=\bigwedge_{p\in G}K_p\varphi$, is weaker. Common knowledge is the usual strongest fixed point/iterated-everybody-knows notion. These are the standard epistemic-logical distinctions developed for distributed systems by Halpern and Moses and treated systematically by Fagin, Halpern, Moses, and Vardi [2,3].

**[D] Proposition 3.2 (distributed knowledge need not be localized).** It is possible that $D_{\{L,R\}}\varphi$ holds while neither $K_L\varphi$ nor $K_R\varphi$ holds. Exact Experiment 5 gives a four-run witness. Therefore $D_G$ is a virtual pooling operation, not evidence of a physical communication channel or permission for any one member to act as if it knew $\varphi$.

Halpern–Moses also show why channel assumptions matter. Their Theorem 5 concerns systems satisfying their “communication not guaranteed” conditions and shows, in that setting, that common knowledge is independent of the messages received; their discussion explicitly notes exceptions such as facts already common initially through a globally accessible clock. Their Theorem 7 treats unbounded message delays. These results must not be paraphrased as “communication never creates knowledge” or “common knowledge is impossible in every conceivable physical system” [2].

### 3.2 The inference rule

For an observed transcript $\tau$ at a declared local horizon, define
$$
\mathfrak U[\tau]
=
\{U\in\mathfrak U:\text{some run of $U$ follows $\Pi$ and produces $\tau$}\}.
$$

Then:

- $\varphi$ is **operationally necessary relative to $(\mathfrak U,\Pi,\tau)$** if it holds in every member of $\mathfrak U[\tau]$;
- $\varphi$ is **operationally possible** if it holds in at least one member;
- $\varphi$ is **non-identifiable** if members disagree about it;
- a protocol **identifies $\varphi$** if all surviving candidates agree on $\varphi$, even if they disagree about other structure.

A non-identifiability certificate is a pair of explicit candidates that generate the same record but differ on $\varphi$. An identifiability certificate for a finite class is an exhaustive quotient of candidates by all allowed transcripts, together with a proof that each resulting class is constant on $\varphi$. Bounded searches over infinite classes give only bounded certificates.

**[D] Lemma 3.3 (record-indistinguishability bound).** If two pointed runs are $\sim_p$-equivalent, every deterministic embedded protocol has the same next action and the same decision at those points. Consequently no such protocol can distinguish a property that differs between them.

*Proof.* The protocol is a function of the local record, and the records are equal. $\square$

This is the basic obstruction behind the silence, refinement, and synchronization examples below.

### 3.3 Interaction, intervention, and causal inference

Passive observation and active probing can have strictly different identifying power; Exact Experiment 1 is a minimal witness. But an interventionist conclusion needs more than a changing record:

1. the observer must control the selected action rather than merely correlate with it;
2. the candidate class must include the relevant alternative responses and common-cause/confounding structures;
3. the intervention itself must not alter the target in an unmodelled way;
4. counterfactuals or repeated comparable trials must be meaningful for the claimed causal effect.

A single observed message is therefore not, by itself, a measurement of the sender's location, distance, speed, or internal state. Those are inferences relative to a channel and realization model.

Likewise, $e\npreceq f$ in one poset is not yet an operational no-signalling theorem. Physical no-signalling requires a quantifier over admissible interventions and runs: varying the allowed intervention at $e$ must leave the specified record or response distribution at $f$ unchanged, with shared causes and hidden variables treated explicitly.

## 4. Operational clocks and relative causal depth

### 4.1 Three different “clocks”

**[F] Definition 4.1 (local event clock).** A local event clock on $p$ is a monotone map $c_p:E_p\to\mathbb N$ derived only from $p$'s history. The canonical counter is $c_p(e_{p,n})=n$. A designated repeatable subprocess may instead increment the counter, with other events leaving it unchanged.

This gives the local clock condition
$$
e\preceq_p f\quad\Longrightarrow\quad c_p(e)\leq c_p(f).
$$

Three notions must be separated:

- **Event counter:** any reproducible local monotone counter. It supplies order and resource counts.
- **Logical clock:** a counter with message-update rules, potentially giving timestamps that respect cross-process causal order. Lamport's construction is of this kind [1]. Equality of timestamps from different processes does not establish simultaneity, and an arbitrary process-ID tie-break supplies only a conventional total order.
- **Physical clock:** a dynamical subsystem whose readings track a specified physical quantity, normally proper time in a stated regime. Stability, resolution, reproducibility, back-action, and calibration are additional physical hypotheses, not consequences of monotonicity.

A clock whose “period” is checked only against itself has not established a constant physical rate. A standard clock requires a dynamical law or comparison procedure external to the bare event counter.

### 4.2 What a two-way exchange establishes

Suppose $A$ emits $a$ at local reading $c_A(a)=t_1$, $B$ receives it at $r$ and replies, and $A$ receives the reply at $f$ with $c_A(f)=t_2$. Without more structure, the exchange establishes only
$$
a\prec r\prec f,\qquad t_1<t(r\text{ in any order-preserving }A\text{-coordinate})<t_2,
$$
together with the actual local readings and payloads. The round-trip count $t_2-t_1$ is operationally meaningful **for that protocol and that clock**. It does not by itself establish:

- which $A$-event is simultaneous with $r$;
- equality of outbound and return travel times;
- $B$'s clock rate relative to $A$'s;
- a spatial distance or one-way signal speed.

Under additional inertial-frame and light-propagation assumptions, Reichenbach's $\varepsilon$-description writes the $A$-time assigned to $r$ as
$$
t_\varepsilon(r)=t_1+\varepsilon(t_2-t_1),\qquad 0<\varepsilon<1.
$$
Einstein standard synchrony is $\varepsilon=\tfrac12$, the midpoint rule [9]. Exact Experiment 3 isolates what the bare exchange does and does not determine.

This must not be overstated as “Malament's theorem is irrelevant” or “all synchronies are physically equivalent in every respect.” Malament's Proposition 2 assumes the **full Minkowski causal-connectibility relation $K$ and an inertial timelike line $O$**, and proves that a non-universal equivalence relation implicitly definable from $K$ and $O$, with its stated nontriviality condition, is standard simultaneity [8]. A single finite round trip supplies vastly less structure than that theorem's hypotheses.

### 4.3 Relative causal depth

There are two useful but non-identical notions.

**[F] Definition 4.2 (order-depth interval).** In a finite interaction poset, for $e\preceq o$, let
$$
d_-(e,o)=\min\{m:e=x_0\lessdot\cdots\lessdot x_m=o\},
$$
$$
d_+(e,o)=\max\{m:e=x_0\lessdot\cdots\lessdot x_m=o\}.
$$
For an observer currently at $o$, the relative order-depth of $e$ is the interval $[d_-(e,o),d_+(e,o)]$. If $e\npreceq o$, this depth is undefined, not zero or infinite. A reduction to one scalar requires a declared choice such as $d_+$, $d_-$, or a calibrated path.

**[F] Definition 4.3 (record depth).** If an event first enters the observer's record at local reception $r_O(e)$, its operational record depth at current local event $o_n$ is
$$
\delta_O(e)=c_O(o_n)-c_O(r_O(e)).
$$
This is measured in the observer's own ticks and depends on the observation map. An event can have order-depth without yet appearing in the record.

**[D] Proposition 4.4 (raw depth is not record-invariant).** Observation-preserving refinement can change $d_+$ while leaving the endpoint transcript unchanged; Exact Experiment 4 gives the two- and three-event witness. Therefore raw chain length cannot be an operational measure of elapsed physical time without a refinement/coarse-graining principle and a calibration law.

Causal-set theory motivates longest-chain timelike-distance candidates in particular discrete/continuum settings; Surya's review discusses geodesic distance in §4.3 [5]. That literature does not justify identifying $d_+$ with proper time in an arbitrary asynchronous computation, especially when hidden refinement is an allowed realization change. **[A]** “Order-depth is proper time” is only an analogy until those extra hypotheses are supplied.

## 5. Horizons: causal, epistemic, and protocol-relative

**[F] Definition 5.1 (three horizons).** Relative to a fixed run and observer trajectory $O=(o_n)$:

1. **Stage causal past:** $\operatorname{Past}(o_n)=\{e:e\preceq o_n\}$.
2. **Trajectory causal past:** $\operatorname{Past}(O)=\bigcup_n\operatorname{Past}(o_n)$. Events outside it cannot influence any observer event in that run. This is the finite-model counterpart of a future-inaccessibility notion, not yet a general-relativistic event horizon.
3. **Epistemic/protocol horizon:** the candidate events and realization distinctions left open by the actual record under the declared protocol and resource bound. It is computed from $\mathfrak U[\tau]$, not from the actual $\operatorname{Past}(o_n)$ alone.

The inclusions one might want are not automatic:

- $\operatorname{Past}(o_n)$ can contain events that left no distinguishable record, so actual causal past need not be fully known.
- A candidate can contain possible events outside the actual run's past, so epistemic possibility need not match actual membership.
- A model-relative causal past is not itself inferred merely because it was used to generate the data.

**[D] Lemma 5.2 (silence is not absence without a timing assumption).** Let an empty record through local stage $n$ have both an admissible extension with a first message at $n+1$ and one with no such message ever. Then no embedded decision at stage $n$ can distinguish them.

This is Lemma 3.3 instantiated to the two extensions. A finite timeout becomes sound when the model supplies a known deadline, a specified probe opportunity, and delivery/abort semantics that eliminate every late-message alternative. Eventual fairness alone supplies no known finite deadline. Bounded delay, synchronized rounds, reliable channels, or an explicit “never” message are therefore physical/model assumptions, not free consequences of asynchrony.

**[A]** Calling the boundary of $\operatorname{Past}(O)$ a black-hole or cosmological horizon is only analogical until a continuum spacetime, observer worldline, metric/causal geometry, and the relevant global limiting construction are supplied. Thermodynamic or entanglement properties of horizons are still farther away.

## 6. Simultaneity and consistent cuts

Three relations answer different questions.

### 6.1 Coincidence

Two observations at the same event, or two payloads represented in one local record, are operationally comparable without remote synchronization. This is the strongest and least controversial sense of “same time” in the basic model.

### 6.2 Consistent cuts

A **consistent cut** is a downward-closed set of events: if it contains an event, it contains that event's causal past. Its maximal events form a frontier. In a process/message system it can serve as a consistent distributed snapshot.

- A cut is a choice of description, not a primitive global instant.
- Different observers can select different cuts without either making an algebraic error.
- “Same tick number on two processes” does not imply membership in a physically meaningful common frontier.
- A cut is not automatically a simultaneity surface of a Lorentzian metric.

### 6.3 Operational remote synchrony

A synchronization protocol adds structure to a cut or timestamp assignment. Standard Einstein synchrony uses the midpoint of an inertial observer's round-trip readings; alternative $\varepsilon$ coordinates illustrate the extra assumptions involved [8,9]. Malament's Proposition 2 is a conditional definability theorem in full Minkowski spacetime, not a contradiction of the finite one-round-trip underdetermination in Experiment 3.

**[A]** “Consistent cut = relativistic simultaneity” and “logical timestamp = physical time” are analogies. The exact common content is order preservation, not metrical time.

## 7. Observer-dependent descriptions and invariants

It is useful to separate four kinds of statement.

| Kind | Exact test | Examples in this memo |
|---|---|---|
| Representational/gauge | Changes under a bijection preserving all runs, protocols, and records | event names, linear-extension indices, arbitrary timestamp origin |
| Perspectival | Correct only relative to a local record, trajectory, cut, or synchronization protocol | record depth, stage past, timeout description, $\varepsilon$-time |
| Operational invariant | Same for every candidate identified by the declared protocol/record; any protocol on which it depends is part of its definition | order and payload within a shared record; round-trip tick count for a fixed protocol; successful message payload at a common receiver |
| Physical invariant | An operational invariant whose candidate class is argued to be physically sound and sufficiently complete, with empirical support where claimed | **none established by this memo alone** |

Two observers' descriptions can differ because:

1. they are gauge-equivalent re-descriptions of one run;
2. they are different marginals/perspectives of one run;
3. no single admitted realization currently explains both, in which case the model class or bridge assumptions must be revised.

Case 3 cannot be repaired merely by declaring all descriptions “relative.” A gluing claim requires a common realization or a precise translation preserving shared records.

Relational quantum mechanics is an important prior example of relational description: Rovelli's 1996 formulation rejects an observer-independent quantum state and describes information systems have about one another [6]. Quantum clock-reference-frame work similarly operationally localizes events relative to quantum clocks; Castro-Ruiz et al. find relative time localizability when clocks interact gravitationally, within their quantum/gravitational framework [10]. Neither result follows from the classical poset definitions above. In particular, $K_p\varphi$ is not a quantum state, and record equivalence is not a theorem about measurement, entanglement, or contextuality.

## 8. Assumptions required for physical interpretation

The following bridges are independent and should be declared separately.

| Desired interpretation | Additional assumptions needed | What fails without them |
|---|---|---|
| Order edge = possible physical influence | A realization map from $\preceq$ to interventions/dynamics, with exogenous actions and channel semantics | Order may be only computational bookkeeping or observed correlation |
| Tick count = elapsed proper time | Stable physical clock dynamics, calibration, regime of validity, and a metric or equivalent temporal geometry | Counts can be rescaled or refined without physical consequence |
| Message = propagating physical signal | Authenticated channel, emission/reception semantics, propagation law, delay/loss model | Payload receipt gives no distance, speed, or location |
| Past boundary = physical event horizon | Continuum or otherwise justified global geometry, trajectory, limiting procedure, and dynamics | Finite inaccessible set is only model-relative non-influence |
| Synchronized timestamp = relativistic time | Inertial/worldline and signal assumptions, clock transport or light-speed law, synchrony convention; full hypotheses for Malament-type definability | One exchange does not determine remote simultaneity or one-way speed |
| Candidate necessity = physical necessity | Soundness of each admitted realization **and** completeness for the claimed physical possibility class | A narrow class can miss physical alternatives; a broad class can include unphysical ones |
| Typical/probable inference | Probability measure or instrument semantics, noise model, conditioning, typicality/confidence criterion | Exact candidate elimination gives no probability or statistical confidence |
| Quantum relational interpretation | Hilbert/operator or operational-process structure, measurement/update rule, treatment of disturbance and contexts | Classical pointed-run knowledge does not derive quantum relativity |
| Thermodynamic arrow or record persistence | Irreversibility, stability/error-correction or low-entropy assumptions, and resource accounting | A stored record is not yet an irreversible physical memory |
| Emergent geometry | Refinement maps, scale identification, dimensional/topological recovery theorem, and observations separating alternatives | Drawing neighborhoods from messages does not establish geometry |

There is also a **hidden-coordination audit**. A scheduler, fairness rule, shared initial state, address book, synchronized round, message-order guarantee, or common random seed may be a real physical resource. If the observer is allowed to exploit it, it belongs in the record/protocol; if not, it must not silently strengthen the observer's knowledge.

Finally, soundness and completeness play different roles. An exhibited alternative defeats claimed *mathematical* necessity immediately, but defeats claimed *physical* necessity only if that alternative is physically realizable. Conversely, proving that every candidate in a class shares $\varphi$ establishes physical necessity only if the class covers all physical possibilities. Adding unphysical candidates can weaken necessity without supplying physical possibilities; omitting physical candidates can create spurious necessity. The quantifier “for every physically admissible realization” is therefore not interchangeable with “for every finite poset.”

## 9. Proposed small exact experiments

All five experiments are deliberately tiny. The predictions below are hand-derived from the displayed definitions; **they are not execution results**. A later implementation should use tuples/frozensets of integers, exact rational arithmetic where needed, exhaustive enumeration, and no floating point.

### Experiment 1 — Passive equivalence, active separation

**Candidates.** Two one-bit machines:
$$
U_{\mathrm{const}}:(x\mapsto y=0),\qquad
U_{\mathrm{id}}:(x\mapsto y=x).
$$

**Passive protocol.** The environment always supplies $x=0$. Both candidates return $y=0$, so the transcript is identical.

**Active protocol.** The observer performs the controlled intervention $do(x=1)$.

| Candidate | $x=0$ output | $x=1$ output |
|---|---:|---:|
| $U_{\mathrm{const}}$ | 0 | 0 |
| $U_{\mathrm{id}}$ | 0 | 1 |

**Prediction.** The passive candidate set has two elements and identifies neither truth table; the active transcript $y=1$ leaves only $U_{\mathrm{id}}$, while $y=0$ leaves only $U_{\mathrm{const}}$.

**Certificate.** The two output columns differ exactly at the actively selected input.  
**Boundary.** This proves greater identifying power only for this candidate class. It assumes the input is genuinely controlled; a common cause of the observer's nominal action and the machine input would invalidate that interpretation.

### Experiment 2 — Empty past: delayed signal versus no signal

**Candidates.** Both $U_{\mathrm{never}}$ and $U_{\mathrm{late}}$ have observer events $o_0\prec o_1\prec\cdots\prec o_4$. Their records at $o_0,o_1,o_2,o_3$ are identical and empty. In $U_{\mathrm{late}}$ only, an external send $s$ and message $s\to o_4$ produce a payload at $o_4$; $U_{\mathrm{never}}$ has no such message.

**Protocol.** At stage $o_3$, output “signal exists” or “no signal will arrive.”

**Prediction.** Every deterministic protocol gives the same output in the two candidates at $o_3$. The knowledge set contains both “first arrives at $o_4$” and “never arrives.” At $o_4$ the payload distinguishes $U_{\mathrm{late}}$. If the two-candidate class is retained, an empty record at $o_4$ selects $U_{\mathrm{never}}$; that uses the prior that $o_4$ was the only possible arrival opportunity. If candidates with first arrivals at arbitrarily late stages are admitted, no finite empty prefix proves “never.”

**Bounded-delay variant.** Add a declared probe and a model theorem that every possible response arrives by $o_2$ or is explicitly aborted by then. Silence through $o_2$ now excludes the response candidates. If instead the model says only “every sent message eventually arrives,” there is still no finite timeout that decides all runs.

**Certificate.** Equality of the two four-event local records; the two extensions differ only after the decision point.  
**Boundary.** No probability of a signal, no physical horizon, and no signal speed is inferred.

### Experiment 3 — One round trip does not determine remote synchrony

Let $L=1$ in the notation of §4.2, so $A$ has integer local tick events $0,1,2,3,4$, with emission $a$ at $0$ and final reception $f$ at $4$. Let $B$'s reflection/reception event $r$ satisfy
$$
a\prec r\prec f,\qquad a\to r,\qquad r\to f.
$$
There are no other observed events. $B$'s local record consists only of the fixed payload and a local marker held constant across the coordinate assignments below.

Consider three assignments to $r$:
$$
t_{1/4}(r)=1,\qquad t_{1/2}(r)=2,\qquad t_{3/4}(r)=3,
$$
using $t_\varepsilon(r)=0+\varepsilon(4-0)$.

**Prediction.** All three assignments preserve $0<t(r)<4$, the complete local $A$ record, and both message relations. The round-trip count $4$ and causal order are invariant across these descriptions; the midpoint $t(r)=2$ is not selected by the bare transcript. Standard synchrony selects $2$ only after its additional physical/synchrony postulates are imposed.

**Independent replay check.** Enumerate $\varepsilon\in\{1/4,1/2,3/4\}$ as exact rationals and verify the strict inequalities and equality of all local records.  
**Boundary.** This does **not** reproduce all Minkowski structure and therefore does not challenge Malament Proposition 2, whose full $K,O$ and equivalence-relation hypotheses are absent [8].

### Experiment 4 — Hidden refinement changes causal depth

Compare:
$$
U_1:\quad a\lessdot b,
\qquad\qquad
U_2:\quad a\lessdot x\lessdot b,
$$
where $x$ is a hidden relay event on a distinct process. In both, the observer at $b$ receives the same payload $m$, and $a$ has the same visible send action; no route metadata is exposed. Thus the receiver's local record is $(b,m)$ in both candidates. Also consider $U_3$ containing both a direct message $a\to b$ and the relayed path $a\to x\to b$, with duplicate delivery suppressed at the single receiver event $b$.

**Prediction.**

| Candidate | Receiver record | $d_-(a,b)$ | $d_+(a,b)$ |
|---|---|---:|---:|
| $U_1$ | $(b,m)$ | 1 | 1 |
| $U_2$ | $(b,m)$ | 2 | 2 |
| $U_3$ | $(b,m)$ | 1 | 2 |

Thus $d_+$ changes from 1 to 2 under a receiver-observation-preserving refinement, and $d_-$ and $d_+$ can disagree within one poset.

**Certificate.** The receiver observation map hides $x$ and any source-side routing data, so it identifies the local transcripts in $U_1$ and $U_2$.  
**Boundary.** A richer protocol that measures the relay could distinguish the candidates. The result refutes only the inference “same visible endpoints imply same raw depth,” not the physical usefulness of depth after calibration.

### Experiment 5 — Distributed knowledge before and after communication

There are four equally admissible pointed runs, indexed by $(x,y)\in\{0,1\}^2$. Observer $L$ records $x$, observer $R$ records $y$, and there is no communication before stage $k$.

For actual $(x_0,y_0)$:

- $L$'s equivalence class is $\{(x_0,0),(x_0,1)\}$;
- $R$'s equivalence class is $\{(0,y_0),(1,y_0)\}$;
- their intersection is the singleton $\{(x_0,y_0)\}$.

**Prediction.**

1. $D_{\{L,R\}}$ knows $(x,y)$, hence also $x\oplus y$.
2. Neither $L$ nor $R$ individually knows the pair or the XOR, since each varies over two runs with different values.
3. After a successful $L\to R$ message carrying $x$, $R$ knows the pair and XOR.
4. Without an acknowledgement, receipt is not added to $L$'s own record. If delayed/lost-delivery runs remain admissible, $L$ need not know that $R$ has received it.

**Certificate.** Direct enumeration of the four pairs and the two local equivalence relations.  
**Boundary.** The pre-communication $D_{\{L,R\}}$ fact is not stored at either location and cannot be used there without communication or pre-shared structure. This example does not by itself establish any common-knowledge claim.

## 10. Research consequences and next exact targets

1. **Formalize the finite epistemic core.** Define interaction systems, local-history equivalence, candidate elimination, and $K_p/D_G$ over finite types. Prove Lemma 3.3 and nonvacuous versions of Experiments 1, 2, 4, and 5. A good formalization must exhibit both alternatives; defining knowledge as the desired conclusion would be circular.
2. **Characterize protocol refinement.** For a finite candidate class and finite horizon, adaptive protocol transcripts form a partition-refinement process. Determine exactly which causal/order properties are identifiable at each partition and which require active interventions. Charge messages, memory, and computation separately.
3. **Turn silence into a sharp theorem.** State necessary and sufficient channel conditions under which an empty record by a local deadline excludes a declared response class. Separate bounded delay, eventual delivery, explicit abort, synchronized rounds, and known sender schedule.
4. **Find refinement-stable depth.** Seek conditions under which order-depth intervals converge or remain invariant under a declared family of observation-preserving refinements. Until then, do not use raw chain length as proper time.
5. **Separate local agreement from global gluing.** Given several observers' candidate sets, determine when a common realization exists and reproduces every shared record. Failure of gluing is a concrete obstruction, not a license for unconstrained relativism.
6. **Use blinded generator/observer tests.** A generator commits to a hidden member of a public finite realization class; an observer chooses a protocol within a public resource budget and returns a candidate set plus certificates; the generator reveals only after the prediction. Score exact identification, false necessity claims, and resource use. The public candidate class is essential: success without it is not evidence about physical identifiability.
7. **Only then add probability or quantum structure.** Specify measures/instruments and active measurement contexts rather than silently replacing sets of runs with quantum states.

### Speculative hypotheses worth testing, not assumed

- **[S]** A useful notion of physical law can be recovered as the common operational content stable across all embedded observers with bounded resources.
- **[S]** Geometry may be characterized by the resource-optimal protocols that distinguish causal organizations, rather than by a supplied embedding.
- **[S]** Stable intersubjective spacetime descriptions may require common-knowledge-like or fixed-point conditions. This may instead fail: the distributed-systems results show that such conditions can demand strong coordination [2].
- **[S]** Replacing pointed runs by quantum instruments may preserve parts of the horizon/clock taxonomy while changing the knowledge semantics. No such preservation theorem is presently available.

## 11. Prior-art map and defensible novelty position

- **Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System” (1978).** [E] Establishes happened-before as a partial order and constructs logical clocks [1]. The memo's warning that arbitrary total timestamp order is not physical simultaneity is a direct operational moral, not a new clock algorithm.
- **Halpern–Moses, “Knowledge and Common Knowledge in a Distributed Environment” (1990).** [E] Local-history knowledge, group/distributed knowledge, common knowledge, and channel-sensitive impossibility results [2]. The memo's candidate-realization class instantiates this style of semantics for universe inference; it does not claim to have invented epistemic logic.
- **Fagin–Halpern–Moses–Vardi, *Reasoning About Knowledge* (1995).** [E] Systematic Kripke/runs-based treatment of knowledge, common knowledge, and distributed knowledge [3].
- **Markopoulou, “The Internal Description of a Causal Set: What the Universe Looks Like from the Inside” (2000; arXiv v2 1999).** [E] Constructs an internal description from event causal pasts using evolving sets [4]. This is close prior art for taking embedded causal pasts seriously. The present memo instead starts with protocol records and candidate elimination; no equivalence between the frameworks has been proved.
- **Surya, “The Causal Set Approach to Quantum Gravity” (2019).** [E] Reviews causal-order/discreteness foundations and, in §4.3, timelike geodesic-distance candidates including longest-chain ideas [5]. It supplies context for, but not validation of, arbitrary computational depth as proper time.
- **Rovelli, “Relational Quantum Mechanics” (1996).** [E] Rejects observer-independent quantum states and formulates descriptions in terms of information systems have about each other [6]. This motivates relational descriptions but does not turn classical record equivalence into quantum mechanics.
- **Hardy, “Probability Theories with Dynamic Causal Structure” (2005).** [E] Gives an operational spacetime of elementary regions and a causaloid for probabilistic theories without fixed background causal structure/time [7]. It is a major operational-physics precedent. The present memo is deterministic and record-based; importing Hardy's probability or compositional assumptions would be an additional step.
- **Chiribella–D'Ariano–Perinotti, “Quantum Circuits Architecture” (2008).** [E] Quantum combs describe slots for interventions/subcircuits [11]. This is prior art for active operational protocols rather than passive global observation, but no comb theorem is used here.
- **Malament, “Causal Theories of Time and the Conventionality of Simultaneity” (1977), Proposition 2.** [E] Under full Minkowski causal connectibility, an inertial worldline, equivalence, and nontriviality hypotheses, the only non-universal definable candidate is standard simultaneity [8]. The finite synchrony example here neither satisfies nor purports to refute those hypotheses.
- **Castro-Ruiz–Giacomini–Belenchia–Brukner, “Quantum Clocks and the Temporal Localisability of Events...” (2020).** [E] Operationally localizes events relative to quantum clock reference frames and derives relative time localizability for gravitationally interacting clocks in that framework [10]. It is a quantum/gravitational extension, not evidence for the classical toy model.
- **Janis, “Conventionality of Simultaneity,” Stanford Encyclopedia of Philosophy, substantive revision 2018.** [E as a review] Gives the $\varepsilon$ formulation and a balanced account of Malament and the continuing definitional debate [9].

**Defensible position.** The useful contribution of this lane is a compact protocol/realization-indexed formulation and exact counterexamples that block common overinterpretations. No claim of mathematical priority, new physical clock theory, emergent Lorentzian geometry, or quantum-relational derivation is warranted without a deeper novelty audit.

## 12. Bottom line

The strongest safe statement is:

> For a fixed candidate realization class and protocol, an embedded observer's record determines a model-relative equivalence class of possible universes. Local order, record depth, and some round-trip quantities can be operationally meaningful, while remote simultaneity, physical elapsed time, signal propagation, and horizons require additional structure. Group-theoretic distributed knowledge can outrun anything physically available at one location.

The strongest immediate research move is to make the candidate-elimination semantics executable and formal, then prove exactly which extra channel, clock, refinement, and realization assumptions turn each analogy into a theorem. Until then, “the observer sees a horizon,” “depth is proper time,” and “cuts are relativistic simultaneity” should be treated as prompts for model-building, not established consequences.

## References

[1] Leslie Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System,” *Communications of the ACM* **21**(7), 558–565 (1978). DOI: <https://doi.org/10.1145/359545.359563>; author PDF: <https://www.lamport.org/pubs/time-clocks.pdf>.

[2] Joseph Y. Halpern and Yoram Moses, “Knowledge and Common Knowledge in a Distributed Environment,” *Journal of the ACM* **37**(3), 549–587 (1990), especially §§3, 5–8 and Theorems 5 and 7. DOI: <https://doi.org/10.1145/79147.79161>; revised/expanded arXiv version essentially identical to the journal paper: <https://arxiv.org/abs/cs/0006009v1>.

[3] Ronald Fagin, Joseph Y. Halpern, Yoram Moses, and Moshe Y. Vardi, *Reasoning About Knowledge*, MIT Press (1995). Publisher record: <https://mitpress.mit.edu/9780262562003/reasoning-about-knowledge/>; authors' book PDF: <https://www.cs.rice.edu/~vardi/papers/book.pdf>.

[4] Fotini Markopoulou, “The Internal Description of a Causal Set: What the Universe Looks Like from the Inside,” *Communications in Mathematical Physics* **211**, 559–583 (2000). DOI: <https://doi.org/10.1007/s002200050826>; arXiv:gr-qc/9811053v2: <https://arxiv.org/abs/gr-qc/9811053v2>.

[5] Sumati Surya, “The Causal Set Approach to Quantum Gravity,” *Living Reviews in Relativity* **22**, 5 (2019), especially §4.3. DOI: <https://doi.org/10.1007/s41114-019-0023-1>; arXiv:1903.11544v2: <https://arxiv.org/abs/1903.11544v2>.

[6] Carlo Rovelli, “Relational Quantum Mechanics,” *International Journal of Theoretical Physics* **35**, 1637–1678 (1996). DOI: <https://doi.org/10.1007/BF02302261>; arXiv:quant-ph/9609002v2: <https://arxiv.org/abs/quant-ph/9609002v2>.

[7] Lucien Hardy, “Probability Theories with Dynamic Causal Structure: A New Framework for Quantum Gravity,” arXiv:gr-qc/0509120v1 (2005): <https://arxiv.org/abs/gr-qc/0509120v1>.

[8] David B. Malament, “Causal Theories of Time and the Conventionality of Simultaneity,” *Noûs* **11**(3), 293–300 (1977), Proposition 2 on pp. 297–298. Stable JSTOR record: <https://www.jstor.org/stable/2214766>; inspected copy: <https://lps.elte.hu/gomori/reduction/readings/malament1977.pdf>.

[9] Allen Janis, “Conventionality of Simultaneity,” *Stanford Encyclopedia of Philosophy*, first published 1998, substantive revision 2018, §§1 and 3: <https://plato.stanford.edu/entries/spacetime-convensimul/>.

[10] Esteban Castro-Ruiz, Flaminia Giacomini, Alessio Belenchia, and Časlav Brukner, “Quantum Clocks and the Temporal Localisability of Events in the Presence of Gravitating Quantum Systems,” *Nature Communications* **11**, 2672 (2020). DOI: <https://doi.org/10.1038/s41467-020-16013-1>; published-version arXiv:1908.10165v2: <https://arxiv.org/abs/1908.10165v2>.

[11] Giulio Chiribella, Giacomo Mauro D'Ariano, and Paolo Perinotti, “Quantum Circuits Architecture,” *Physical Review Letters* **101**, 060401 (2008). DOI: <https://doi.org/10.1103/PhysRevLett.101.060401>; arXiv:0712.1325v1: <https://arxiv.org/abs/0712.1325v1>.