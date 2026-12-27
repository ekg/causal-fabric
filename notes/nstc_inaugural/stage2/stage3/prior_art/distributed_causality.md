# Stage-3 Prior Art: Distributed Causality, Vector Clocks, Knowledge, and Monitor Limits

**Scope.** Source-checked research memo for the Stage-3 embedded observer problem; established literature is distinguished from the new finite Stage-3 formulation. No priority claim is made. Verification records are in `source_validation.json`.

## 1. Happened-before and logical clocks
Lamport (1978, CACM 21(7):558-565, DOI 10.1145/359545.359563) introduced the happened-before partial order from process order and send-to-receive edges, plus logical clocks as a sound (not complete) scalar abstraction. This is the direct ancestor of the Stage-3 causal graph: causality is derived from process order + messages, not a global clock. A scalar timestamp can fail to reflect incomparability/transitivity details needed for visible covers; hence Stage-3 uses local provenance rather than scalar clock values.

## 2. Vector clocks / causal histories
Fidge (1988, "Timestamps in Message-Passing Systems That Preserve the Partial Ordering", Proc. 11th Australian Computer Science Conference; PDF verified via University of Kentucky course archive) develops vector-clock/causal-history representations that characterize causality; broader vector-clock literature is not individually re-verified in this memo. Relevant lesson: capturing causal ancestry requires per-process/event metadata and message payloads; vector clocks preserve partial order but require sized vectors/identities and message fields. Stage-3's provenance repair is a particular explicit ancestry-record protocol (origin ID + visible past set), not the minimal possible vector clock; its cost formula makes this metadata explicit.

## 3. Global snapshots and consistent cuts
Chandy and Lamport (1985, ACM TOCS 3(1):63-75, DOI 10.1145/214451.214456) show how to record a consistent global state using marker messages on channels, without stopping computation or a global clock. This is classical prior art for global reconstruction/snapshots; Stage-3 deliberately reserves global reconstruction/visible-order covers for the independent reference evaluator and charges any monitor messages/state, rather than granting the monitor snapshot/channel-state access for free. Their marker protocol is also a reminder that channel state and control messages are resources, not free coordination.

## 4. Knowledge, common knowledge, and termination/detection limits
Halpern and Moses (1990, JACM 37(3):549-587, DOI 10.1145/79147.79161) formalize distributed knowledge/common knowledge and show limits on attaining common knowledge in asynchronous systems without coordination; classical distributed termination/snapshot literature similarly exposes the cost of knowing global quiescence. Stage-3's anonymous monitor obstruction is a smaller operational trace-collision result: an identity-free local trace cannot distinguish chain_m from fork_m even though both have the same full language and visible count. It does not invoke common-knowledge impossibility as a black box, and the repair explicitly assumes metadata-complete delivery to the monitor before b rather than assuming silent termination detection.

## 5. Trace theory / event structures / asynchronous automata
Mazurkiewicz trace theory (Mazurkiewicz 1977; Zielonka 1987 asynchronous automata, DOI 10.1051/ita/1987210200991) and event structures model concurrency as partial order modulo independence. Stage-2's prior-art memo `distributed_synthesis_partial_order.md` already records trace-theory/I/O-automata/distributed-synthesis references (e.g. Brand-Zafiropulo 1983 DOI 10.1145/322374.322380; Pnueli-Rosner 1990 DOI 10.1109/FSCS.1990.89597). Stage-3's graph is a finite event structure with explicit message edges and visible labels; the contribution is the resource-explicit embedded-monitor formulation and provenance repair/cost ledger, not generic trace theory.

## 6. Bearing on Stage-3 claims
- Established: happened-before, vector clocks/causal histories, consistent snapshots, distributed knowledge limits, trace/event-structure formalisms.
- New Stage-3 content: parameterized `chain_m`/`fork_m` operational indistinguishability for identity-free local traces with common language `{a^m b}`, plus concrete finite-slice exact schedule enumeration and explicit provenance repair/charge formulas.
- Caveats: prior art is not an exhaustive survey; no lower bound against arbitrary encodings is inferred from vector clocks; no claim that provenance repair is optimal; all Stage-3 scope limitations in `ASSUMPTIONS.md` apply.
