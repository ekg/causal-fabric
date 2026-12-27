# Distributed private-action / proper-subset-action realization

**Stage-2 conceptual memo.** Scope: finite deterministic processes, private local events and explicit messages; a shared action is a derived protocol unless an atomic rendezvous is separately declared and priced. This memo proposes the frame and tests; it reports no new execution. Inherited exact/formal results are labelled **[I]**, proposed experiments **[P]**. Participant sets are part of the model type: an observation that forgets them can make wiring itself non-identifiable.

## 1. Clock-free message frame

For processes $I=\{0,\dots,k-1\}$, let process $i$ have finite state set $S_i$, initial state $s_i^0$, output $o_i:S_i\to O_i$, and partial local handlers. An interface action $a$ has nonempty participants $p(a)\subseteq I$; it is **private** when $|p(a)|=1$ and **proper-subset** when $p(a)\ne I$.

- Private $a=\{i\}$ is one local event: evaluate $\delta_i(s_i,a)$ locally and update only $i$.
- For $|p(a)|>1$, the specification-level enabled transition and joint commit must be *implemented* by local send/receive/reserve/commit events. Nonparticipants do not change. Reliable channels, capacity, delay, loss, duplication, failure, and overlapping-attempt assumptions must be named.
- One concrete implementation, under failure-free reliable channels and non-overlapping attempts, is a star two-phase protocol: the initiator sends prepare to each other participant, collects ready/refuse, then sends commit/abort. It uses exactly $3(|p(a)|-1)$ messages per attempt, plus reservation state, headers, buffers, and local guard evaluation. This is an upper-bound construction, not a message lower bound. Atomic subset rendezvous may instead be declared as a primitive, but its synchronization cost cannot silently be set to zero.
- A run generates an event poset from process order and send $<$ receive. Local commitment counts and poset height are derived times. An environment word and its index are test notation, not a global clock. Observations are declared local projections/protocol events; a global availability mask or snapshot is available only if some process/observer computes and communicates it.

This removes two subsidies identified in the stage-1 critique: free global AND-enabledness and free instantaneous all-participant update. In particular, an enabled self-loop and a disabled stutter need not be distinguishable to an embedded observer.

### Resource ledger

| Resource | Required declaration/charge |
|---|---|
| Identity/addressing | Process and port names, owner/participant tables, action and attempt identifiers, routing/header bits; labeled versus permutation-quotiented components. |
| Memory | Reachable $|S_i|$ and encoding bits; guard/output tables; reservation/protocol state; channel buffers and in-transit messages; raw versus trimmed tables. |
| Communication | Channels and directionality, message count/size, bandwidth/capacity, retransmission, multicast versus point-to-point. Private events cost zero messages only when no remote observation is required. |
| Initialization | Initial local states, correlated preload/residual agreement, routing tables, tokens, buffer/reset state, and the protocol that establishes any shared initial knowledge. |
| Synchronization | Guard collection, rendezvous/commit, locks or serialization tokens, attempt matching, scheduling/fairness, and treatment of concurrent attempts. No free global mask, barrier, or scheduler. |
| Observation | Visible processes/ports/actions, local versus global outputs, refusal observability, resets/horizon, trace versus partial-order presentation, snapshot/mask access, and observer storage/messages. |

A macro-level account that deletes pending messages or reservations is not a complete micro-level resource account.

## 2. What changes in fibers and supports?

For a fixed specification $\mathcal S$, frame $\mathfrak P$, observer $O$, and budget $b$, write
\[
\mathcal F_{\mathfrak P,O,b}(\mathcal S)=
\{N:\operatorname{Beh}_O(N)=\operatorname{Beh}_O(\mathcal S),\ \operatorname{Cost}(N)\le b\}/\simeq .
\]
For a realizing refinement $\rho$, let $J=\{(q,c)\}$ be reachable residual/configuration pairs, $E_q=\{c:(q,c)\in J\}$ the conditioned fiber, and
\[
X_i(s)=\{q:\exists(q,c)\in J,\ c_i=s\}
\]
the exact support of local state $s$. “Box-lossless” below means $E_q=\prod_i\pi_i(E_q)$ for every $q$; participant-restricted marginals $\pi_T(E_q)$ do not by themselves encode the full joint relation.

Private/proper-subset participation adds exact constraints:

1. **Nonparticipant persistence.** If $i\notin p(a)$ and $q\xrightarrow{a}q'$, then $c_i$ is unchanged while the residual may change. Hence $q,q'\in X_i(c_i)$ (the inherited I-closure). Supports can grow even though that process executes no event.
2. **Enabledness locality.** If $a$ is private to $i$, global readiness is just $i$’s local readiness; consequently $\operatorname{mask}_a(q)$ must be constant on each $X_i(s)$. For general $p(a)$, equal participant-state tuples must give equal readiness, while nonparticipant states may vary. Mixing mask-0 and mask-1 residuals in one private-owner support is therefore impossible, not merely expensive.
3. **Independent updates commute.** If $p(a)\cap p(b)=\varnothing$, firing both yields the same final local configuration in either order. Full word traces may still distinguish the orders; trace observation identifies exactly the corresponding linearizations. A specification demanding different $ab$ and $ba$ futures is privately unrealizable unless an observation/communication mechanism breaks the independence.
4. **Fibers do not change monotonically.** A fixed private signature plus strong observation can shrink a fiber or make it empty. Coarser local/trace observation can instead merge architectures and enlarge it. Thus neither “privacy always reduces memory” nor “privacy always enlarges the fiber” is valid.

### Controlled contrast with all-shared actions

If every $p(a)=I$, every event updates every component and the dependence relation is complete: there are no independent action occurrences. Diagonal residual replication,
\[
c=(q,\dots,q),\qquad q\xrightarrow{a}q'\ \Longrightarrow\ c\to(q',\dots,q'),
\]
then realizes the residual quotient at profile $(R,\dots,R)$, with singleton supports and $E_q=\{(q,\dots,q)\}=\prod_i\pi_i(E_q)$. This is the Round-33 all-shared lossless construction **[I]**.

For any enabled proper-subset action with a nonparticipant and a nontrivial residual update, diagonal replication leaves that nonparticipant at the old $q$, so the diagonal is not invariant. This refutes transfer of the universal lossless upper bound; it does **not** prove that every private realization is non-lossless. Off-diagonal singleton fibers can still be box-lossless.

The Round-32 all-shared example already shows $\bigcap_i X_i(c_i)\supsetneq\{\rho(c)\}$ is possible. Private actions add persistence, readiness, and commutation constraints; replacing the full reachable joint relation by pairwise/participant boxes remains unjustified.

## 3. Small exact tests and counterexamples

| Test | Exact content and expected result | Consequence / status |
|---|---|---|
| **Private parity versus diagonal sharing** | Two bits $x_0,x_1$, initially 00. Private $a$ toggles $x_0$, private $b$ toggles $x_1$; observed output is $x_0\oplus x_1$. The two-residual specification toggles on both actions. All four configurations are reachable; with residuals $r_0,r_1$, $E_{r_0}=\{00,11\}$ and $E_{r_1}=\{10,01\}$. Minimal profile is $(2,2)$; $(1,2)$ and $(2,1)$ are impossible. Each local support contains both residuals, and each marginal box has four configurations versus $|E_q|=2$. **[I: Round 28, Theorem 2.3/§4]** | Privacy forces refinement and this natural realization is not box-lossless. If both actions are instead all-shared, diagonal toggling at $(2,2)$ has $E_{r_0}=\{00\},E_{r_1}=\{11\}$ and is lossless. Observation coarsening from output tuple to parity changes residuals $4\to2$ but not the private $(2,2)$ local-state requirement. |
| **Noncommuting private behavior** | Two states, outputs $0,1$: $q_0\xrightarrow{a,b}q_1$, $q_1\xrightarrow{a}q_0$, $q_1\xrightarrow{b}q_1$. Post-action traces are $ab=[0,1,1]$ but $ba=[0,1,0]$. **[I: Round 28 adversarial C1]** | No finite realization with $a$ private to 0 and $b$ private to 1: disjoint local updates commute. The realization fiber is empty, despite residual count 2 and arbitrarily large product budget. |
| **Local period forces memory** | Three residuals cyclically advanced by private $a$ on component 0; private $b$ on component 1 stutters; outputs $[0,0,1]$. **[I: Round 28 adversarial C2]** | Profile $(3,1)$ is feasible, while $(2,2)$ is exhaustively excluded. Product cardinality $\ge R$ is insufficient; the $aa$ observation forces three owner states. |
| **Pairwise support data are insufficient for a proper subset** | $(k,R,A)=(3,2,2)$, participant sets $\{0,1,2\}$ and $\{1,2\}$, masks $(2,1)$, step table $((0,1),(0,1))$, outputs $((0,1,1),(0,0,0))$, tested profile $(2,2,2)$. **[I: Round 32 §2]** | Pair-GC families exist for all three pairs, yet full joint realization fails (`support_not_exact`). Proper-subset support projections do not replace reachable tuple closure. |
| **Diagonal/private readiness failure** | Two residuals, private $a$ on 0 and $b$ on 1; both are enabled at $q_0$, $a$ leads to $q_1$, and $b$ is disabled at $q_1$. The concrete Round-33 negative instance is `spec_from_model(2, 2, 0, [[1,1],[1,1]], [((0,0),3), ((0,0),0)])` with parts $(\{0\},\{1\})$. **[I]** | Component 1 cannot change during $a$, so its private-$b$ readiness cannot change. The demanded mask change is impossible; diagonal replication also leaves a stale ready state. This is an enabledness/support obstruction, not just a state-count issue. |
| **Local observer blindness [P]** | Repeat private parity with no messages and an observer only at process 0, seeing $a$ and $o_0$. Then $b$ occurrences and global parity are invisible; $ab$/$ba$ have the same local projection and the same two-event poset. Add one declared one-bit message from 1 to 0 and re-enumerate. | Predict: remote private history/global residual is not identifiable before communication; adding the message refines the local-observation fiber and charges channel, buffering, and receiver state. This is a test of the observer protocol, not a new physical no-go theorem. |
| **Macro versus message rendezvous [P]** | For $k=3$, implement $p(a)=\{0,1\}$ first as atomic subset rendezvous and then by the three-message star protocol above; process 2 executes unrelated private events. Compare stable macro-$J$ with micro-$J$ containing pending states. | Predict identical stable macro behavior, different micro-fibers/resources. Any claim that the two realizations have equal synchronization or observation cost is falsified; no message lower bound is inferred. |

**[P] Exact stage-2 enumeration:** for two processes/two states and then three processes with one proper-subset action, enumerate private/all-shared signatures under output-tuple, parity, silent, availability, local-projection, and word-versus-trace protocols. Record feasible profiles, $|J|$, supports, fiber boxes, commutation classes, message/state/initialization vectors, and smallest ambiguity witnesses. An independent checker should replay local guards, message posets, and refinement rather than trust reported fibers. Pre-registered expectations are the five inherited outcomes above, no participant-monotone fiber-size law, and failure of any uncharged lossless-diagonal or Round-37 width transfer.

## 4. Interpretation and limits

- The defensible invariant is the **frame/observer/budget-relative realization fiber**, not a universal private-action memory premium. Supports and fibers are useful because they expose exactly where joint correlation, persistence, and observation enter.
- Losslessness still needs an operational scenario: who holds which marginal, what joint question they must answer, and what communication is allowed. Micro-level message realizations need not inherit macro-level losslessness.
- The star protocol assumes reliable channels, non-overlapping attempts, and available participants. Failures, concurrent conflicting attempts, and liveness require a different atomic-commitment/consensus analysis; no general fault-tolerant or fairness claim is made here.
- Exact profile exclusions are bounded unless accompanied by an analytic proof. General distributed synthesis has classical undecidability/hardness boundaries; nothing here is an unbounded decision procedure.
- No metric, dimension, or spacetime geometry follows from participant sets or message counts alone. Those require additional locality/resource axioms.
- Classical background, not novelty claims: Zielonka-style asynchronous automata and Mazurkiewicz traces for participant-based independence, communicating finite-state processes for message realizations, and distributed-synthesis limitations (Zielonka 1987, DOI `10.1051/ita/1987210200991`; Brand–Zafiropulo 1983, DOI `10.1145/322374.322380`; Pnueli–Rosner 1990, DOI `10.1109/FSCS.1990.89597`). The proposed contribution is the resource-explicit NSTC fiber/support/observer test program, not those foundations.