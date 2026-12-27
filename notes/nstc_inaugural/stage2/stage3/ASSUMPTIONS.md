# Stage-3 Assumptions, Monitor Class, and Resource Ledger

## Model and schedules
- **Finite asynchronous processes:** each process has a finite local event sequence; events are private (`None`), visible `a`, or visible `b`; exactly one `b` is target. Reliable messages create explicit send-event -> receive-event causal edges. Causality is the strict transitive closure of process-order edges plus message edges. No global clock, barrier, metric, topology oracle, or simultaneous update is assumed.
- **Independent reference evaluator:** given the global event graph it reconstructs causal closure, induced visible order on `a`/`b` events, maximal visible causal predecessors of `b` (covers of `b` in the induced visible poset), and reports `min(2, |covers|)`. The reference is used only to check outputs, never by an embedded monitor.
- **Admissible schedules:** all linear extensions of process order plus send-to-receive edges (`all_schedules`), subject to declared finite enumeration cap; messages are reliable and delivered once along their declared edge. A receive event causally precedes a later local event including `b`. Observation deadline of the monitor is at `b`; monitor local knowledge is only its own process-local event history and delivered message payloads at/before `b`. Monitoring is noninterfering: payload routing/annotations do not change visible labels, process order, message causality, or reference schedule set.
- **Initialization/local knowledge:** process IDs, local event counters, local ports/queues, monitor target-type declaration, and any ID namespace are explicit initialization costs. Monitor does not know remote process count, topology, or global covers except as carried by messages it receives.

## Monitor classes
1. **Anonymous identity-free token monitor (impossibility class):** deterministic map from local monitor trace `T` to output, where `T` contains only identity-free token symbol `a` per delivered monitor message and visible `b`, in monitor local event order; arbitrary memory/computation allowed. No origin, ancestry, channel ID, requested time, or global ID is present. The theorem is a trace-collision impossibility: two admissible executions with equal `T` and different reference statistics defeat every such monitor.
2. **Provenance repair monitor (costed construction):** each process maintains records `origin -> frozenset(visible ancestor origins)`; upon firing it receives message record sets, visible `a` events add their own origin with past equal to currently known origins, and every message carries the sender's full known record set. At `b` the monitor deduplicates origins, marks any origin occurring in any record's past as dominated, and reports `min(2, |origins \ dominated|)`. Origin IDs are local process/local-counter pairs. Assumption for declared constructions: every visible `a` record is routed to a monitor receive event causally before `b` (metadata-complete delivery); slice constructors ensure this, and verifier checks records-at-b completeness.

## Resource conventions (exact)
Let `n` be total events, `P` processes, `e_max` max events per process, `m_msgs` message edges, `payload_occ` total record occurrences across message payloads (schedule-invariant for slice), `mon_recs` unique records at monitor b, `relay_recs` sum of unique record counts held by non-monitor processes at end of execution.
- `origin_id_bits = (ceil log2 P if P>1 else 0) + ceil log2(e_max+1)`.
- `past_metadata_bits_per_record = n` (fixed namespace bitset of visible-event IDs; ID namespace itself costs `n` init bits).
- `record_bits = origin_id_bits + past_metadata_bits_per_record`.
- `communication_bits = m_msgs * ceil log2(n+1) [length prefix] + payload_occ*origin_id_bits [origin identity] + payload_occ*n [causal metadata]`.
- `monitor_memory_bits = mon_recs*record_bits + n` (record set + seen-ID table); `relay_memory_bits = relay_recs*record_bits + (P-1)*n`; `memory_bits = monitor_memory_bits + relay_memory_bits`.
- `initialization_bits = P*ceil log2(P) [process IDs] + P*ceil log2(e_max+1) [local counters] + n [ID namespace] + 1 [target/label type]`.
- `synchronization_bits = 0` (causal delivery only; no clock/barrier/coordination oracle).
- `readout_bits = 2` (three outputs 0,1,2).
- `total_charged_bits = initialization_bits + memory_bits + communication_bits + synchronization_bits + readout_bits`.
- Anonymous token summary: identity=0, init=1, retained token memory=#tokens, communication=#messages to monitor (1 bit/token), sync=0, readout=2; total recorded for comparison only; anonymous impossibility holds even with arbitrary memory.

## Scope
Finite slice enumeration and schedule counts are exact within the documented slice (19 executions, 1,653 schedules, up to 6 visible events). Statements for unbounded `m` are uniform construction/impossibility arguments (chain_m vs fork_m for all m>=2), not exhaustive enumeration of all process networks. No claim of universal minimality against arbitrary encodings beyond the anonymous monitor obstruction plus explicit costed provenance repair.
