"""Stage-3 exact lab: embedded asynchronous observers, capped visible predecessors, provenance repair.

Model: finite asynchronous processes with private/visible events and reliable causal
messages. Causality is the transitive closure of process order plus send-to-receive
edges. A monitor is an embedded process at the unique visible b; it is never supplied
the global causal relation or induced visible cover graph. The independent reference
evaluator reconstructs visible covers globally only to check monitor outputs.
"""
from __future__ import annotations
from functools import lru_cache
import hashlib, json

MONITOR_PROC = 0
DEFAULT_TARGET = 'b'
MAX_CAP = 2


def _ceil_log2(n):
    if n <= 1:
        return 0
    b = 0; x = 1
    while x < n:
        x <<= 1; b += 1
    return b


def make_execution(name, kind, m, proc_labels, msg_edges, note=''):
    """Build an event graph from per-process label lists and (sp,si,rp,ri) message edges."""
    events = []
    by_proc = []
    for p, labels in enumerate(proc_labels):
        ids = []
        for i, lab in enumerate(labels):
            eid = len(events)
            events.append({'id': eid, 'proc': p, 'local': i, 'label': lab})
            ids.append(eid)
        by_proc.append(ids)
    n = len(events)
    proc_edges = []
    for p, ids in enumerate(by_proc):
        for a, b in zip(ids, ids[1:]):
            proc_edges.append([a, b])
    medges = []
    for sp, si, rp, ri in msg_edges:
        s = by_proc[sp][si]; r = by_proc[rp][ri]
        medges.append({'from': s, 'to': r, 'from_proc': sp, 'from_local': si,
                       'to_proc': rp, 'to_local': ri})
    edges = proc_edges + [[x['from'], x['to']] for x in medges]
    # causal transitive closure (strict reachability)
    reach = [[False] * n for _ in range(n)]
    for u, v in edges:
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                rowi = reach[i]; rowk = reach[k]
                for j in range(n):
                    if rowk[j]:
                        rowi[j] = True
    if any(reach[i][i] for i in range(n)):
        raise ValueError('cycle in event graph: ' + name)
    causal_pairs = [[i, j] for i in range(n) for j in range(n) if reach[i][j]]
    vis = [e for e in events if e['label'] in ('a', 'b')]
    bs = [e for e in events if e['label'] == 'b']
    if len(bs) != 1:
        raise ValueError('execution must have unique b: ' + name)
    return {
        'name': name, 'kind': kind, 'm': m, 'note': note,
        'n': n, 'process_count': len(proc_labels),
        'events': events, 'proc_edges': proc_edges, 'message_edges': medges,
        'causal_pairs': causal_pairs,
        'visible_events': [{'id': e['id'], 'proc': e['proc'], 'local': e['local'], 'label': e['label']} for e in vis],
        'target_event': bs[0]['id'],
        'monitor_proc': MONITOR_PROC,
        'spec': {
            'proc_labels': [list(x) for x in proc_labels],
            'msg_edges': [[int(a), int(b), int(c), int(d)] for a, b, c, d in msg_edges],
        },
    }


def _pred_masks(execution):
    n = execution['n']; pre = [0] * n
    for u, v in execution['proc_edges']:
        pre[v] |= 1 << u
    for e in execution['message_edges']:
        pre[e['to']] |= 1 << e['from']
    return pre


def schedule_count(execution):
    n = execution['n']; pre = _pred_masks(execution); full = (1 << n) - 1
    @lru_cache(None)
    def dp(mask):
        if mask == full:
            return 1
        total = 0
        for x in range(n):
            if not (mask >> x) & 1 and (pre[x] & ~mask) == 0:
                total += dp(mask | (1 << x))
        return total
    return dp(0)


def all_schedules(execution, limit=250000):
    n = execution['n']; pre = _pred_masks(execution); full = (1 << n) - 1
    cnt = schedule_count(execution)
    if cnt > limit:
        raise RuntimeError('schedule enumeration exceeds limit: %d > %d' % (cnt, limit))
    out = []; cur = []
    def rec(mask):
        if mask == full:
            out.append(tuple(cur)); return
        for x in range(n):
            if not (mask >> x) & 1 and (pre[x] & ~mask) == 0:
                cur.append(x); rec(mask | (1 << x)); cur.pop()
    rec(0)
    return out


def reference_evaluation(execution, schedules=None):
    """Global reference evaluator: induced visible order, covers of b, stat, language."""
    n = execution['n']; events = execution['events']
    reach = [[False] * n for _ in range(n)]
    for u, v in execution['causal_pairs']:
        reach[u][v] = True
    vis = [e for e in events if e['label'] in ('a', 'b')]
    b = execution['target_event']
    covers = []
    for p in vis:
        if p['label'] != 'a' or not reach[p['id']][b]:
            continue
        dominated = any(q['id'] != p['id'] and q['id'] != b and reach[p['id']][q['id']] and reach[q['id']][b]
                        for q in vis)
        if not dominated:
            covers.append(p['id'])
    stat = min(MAX_CAP, len(covers))
    if schedules is None:
        schedules = all_schedules(execution)
    words = set()
    for sch in schedules:
        w = ''.join(events[e]['label'] for e in sch if events[e]['label'] in ('a', 'b'))
        words.add(w)
    return {
        'visible_event_ids': [e['id'] for e in vis],
        'visible_event_count': len(vis),
        'visible_a_count': sum(1 for e in vis if e['label'] == 'a'),
        'cover_ids': sorted(covers),
        'cover_count': len(covers),
        'capped_visible_predecessors': stat,
        'language_words': sorted(words),
        'visible_causal_pairs': [[p['id'], q['id']] for p in vis for q in vis
                                 if reach[p['id']][q['id']]],
    }


def monitor_local_trace(execution):
    """Anonymous monitor trace from local event order and delivered token symbols.

    Every message entering the monitor process contributes the identity-free token
    symbol 'a'; monitor events in local order emit the symbol 'b' at the target and
    any visible 'a' symbol at monitor events. Silent receive events contribute only
    incoming token symbols. No sender ID, ancestry, global clock or topology is present.
    """
    events = execution['events']
    mon = execution['monitor_proc']
    incoming = {}
    for e in execution['message_edges']:
        if e['to_proc'] == mon:
            incoming.setdefault(e['to'], 0)
            incoming[e['to']] += 1
    trace = []
    for e in sorted([x for x in events if x['proc'] == mon], key=lambda x: x['local']):
        for _ in range(incoming.get(e['id'], 0)):
            trace.append('a')
        if e['label'] == 'a':
            trace.append('a')
        elif e['label'] == 'b':
            trace.append('b')
    return ''.join(trace)


def provenance_simulate(execution, schedule):
    """Execute the provenance repair protocol along one admissible schedule.

    Each process keeps known visible-event records origin -> frozenset(visible past).
    On firing: union incoming message payloads (captured at sender firing); visible a
    adds its own record with past=known origins; each outgoing message edge carries the
    sender's current known records. No global relation is consulted; the monitor at b
    decides only from records known at b. Returns monitor records, output, payload stats.
    """
    events = execution['events']; n = execution['n']
    outgoing = {i: [] for i in range(n)}
    for idx, e in enumerate(execution['message_edges']):
        outgoing[e['from']].append((e['to'], idx))
    inbox = {i: [] for i in range(n)}
    known = [dict() for _ in range(execution['process_count'])]
    payload_counts = [0] * len(execution['message_edges'])
    records_at_b = None
    for eid in schedule:
        e = events[eid]; p = e['proc']
        for recmap in inbox[eid]:
            known[p].update(recmap)
        if e['label'] == 'a':
            origin = '%d:%d' % (p, e['local'])
            past = tuple(sorted(known[p].keys()))
            known[p][origin] = frozenset(past)
        if eid == execution['target_event']:
            records_at_b = {k: frozenset(v) for k, v in known[p].items()}
        for to, mi in outgoing[eid]:
            payload = {k: frozenset(v) for k, v in known[p].items()}
            inbox[to].append(payload)
            payload_counts[mi] += len(payload)
    if records_at_b is None:
        raise RuntimeError('target did not fire')
    out, maximal = repair_decide(records_at_b)
    return {
        'monitor_records': {k: sorted(v) for k, v in sorted(records_at_b.items())},
        'repair_output': out,
        'maximal_origins': maximal,
        'payload_counts_per_message': payload_counts,
        'process_record_counts': {str(p): len(known[p]) for p in range(len(known))},
    }


def repair_decide(records):
    """Deduplicate by origin, drop origins appearing in any record's visible past, cap 2."""
    origins = set(records.keys())
    dominated = set()
    for origin, past in records.items():
        dominated |= set(past)
    maximal = sorted(origins - dominated)
    return min(MAX_CAP, len(maximal)), maximal


def check_all_schedules(execution):
    schedules = all_schedules(execution)
    traces = set(); outputs = set(); payload_sets = set(); records_sets = set()
    for sch in schedules:
        traces.add(monitor_local_trace(execution))
        sim = provenance_simulate(execution, sch)
        outputs.add(sim['repair_output'])
        payload_sets.add(tuple(sim['payload_counts_per_message']))
        records_sets.add(json.dumps(sim['monitor_records'], sort_keys=True))
    trace = monitor_local_trace(execution)
    if len(traces) != 1 or len(outputs) != 1 or len(payload_sets) != 1 or len(records_sets) != 1:
        raise RuntimeError('schedule dependence in %s' % execution['name'])
    sim = provenance_simulate(execution, schedules[0])
    return {
        'schedule_count': len(schedules),
        'all_schedules_checked': True,
        'monitor_trace': trace,
        'repair_output': sim['repair_output'],
        'maximal_origins': sim['maximal_origins'],
        'monitor_records': sim['monitor_records'],
        'payload_counts_per_message': sim['payload_counts_per_message'],
        'process_record_counts': sim['process_record_counts'],
        'schedule_invariant': True,
        'first_schedule': list(schedules[0]),
        'last_schedule': list(schedules[-1]),
    }


def _anonymous_resources(execution):
    mon = execution['monitor_proc']
    incoming = [e for e in execution['message_edges'] if e['to_proc'] == mon]
    trace = monitor_local_trace(execution)
    tokens = trace.count('a')
    return {
        'identity_bits_declaration': 0,
        'initialization_bits': 1,
        'memory_bits_retained_tokens': tokens,
        'communication_messages_to_monitor': len(incoming),
        'communication_bits': len(incoming),
        'causal_metadata_bits': 0,
        'synchronization_bits': 0,
        'readout_bits': 2,
        'total_charged_bits': 1 + tokens + len(incoming) + 2,
        'canonical_naive_count_capped2': min(MAX_CAP, tokens),
        'note': 'identity-free token monitor resource summary (arbitrary memory impossible by trace collision)'}

def _repair_resources(execution, schedule_info):
    events = execution['events']; n = execution['n']; P = execution['process_count']
    max_ep = max(sum(1 for e in events if e['proc'] == p) for p in range(P))
    origin_id_bits = (_ceil_log2(P) if P > 1 else 0) + _ceil_log2(max_ep + 1)
    past_bits = n
    record_bits = origin_id_bits + past_bits
    msgs = execution['message_edges']
    payload_counts = schedule_info['payload_counts_per_message']
    total_payload_records = sum(payload_counts)
    length_prefix_bits = _ceil_log2(n + 1)
    origin_comm_bits = total_payload_records * origin_id_bits
    causal_meta_bits = total_payload_records * past_bits
    comm_bits = len(msgs) * length_prefix_bits + origin_comm_bits + causal_meta_bits
    mon_records = len(schedule_info['monitor_records'])
    monitor_memory_bits = mon_records * record_bits + n
    proc_counts = [int(schedule_info['process_record_counts'][str(p)]) for p in range(P)]
    relay_counts = sum(c for p, c in enumerate(proc_counts) if p != execution['monitor_proc'])
    relay_memory_bits = relay_counts * record_bits + (P - 1) * n
    total_memory_bits = monitor_memory_bits + relay_memory_bits
    process_id_bits = P * _ceil_log2(P)
    local_counter_bits = P * _ceil_log2(max_ep + 1)
    init_bits = process_id_bits + local_counter_bits + n + 1
    sync_bits = 0
    readout_bits = 2
    total_bits = init_bits + total_memory_bits + comm_bits + sync_bits + readout_bits
    return {
        'protocol': 'provenance_replay_repair',
        'origin_id_bits_per_record': origin_id_bits,
        'past_metadata_bits_per_record': past_bits,
        'record_bits': record_bits,
        'message_count': len(msgs),
        'payload_record_occurrences': total_payload_records,
        'message_length_prefix_bits': len(msgs) * length_prefix_bits,
        'origin_identity_comm_bits': origin_comm_bits,
        'causal_metadata_bits': causal_meta_bits,
        'communication_bits': comm_bits,
        'monitor_memory_bits': monitor_memory_bits,
        'relay_memory_bits': relay_memory_bits,
        'memory_bits': total_memory_bits,
        'initialization_bits': init_bits,
        'identity_bits_declaration': process_id_bits + local_counter_bits,
        'id_namespace_bits': n,
        'synchronization_bits': sync_bits,
        'readout_bits': readout_bits,
        'total_charged_bits': total_bits,
        'charged_formula': 'init(proc ids+local counters+id namespace+label) + memory(monitor/relay records+seen tables) + comm(length prefixes+origin ids+past metadata) + sync(0) + readout(2)',
    }


def _add(proc_labels, msg_edges):
    return [list(x) for x in proc_labels], [list(x) for x in msg_edges]


def build_slice():
    """Documented finite slice (visible events extend beyond 3; m=1..5)."""
    exs = []
    # chain_m: single producer process a1<...<am, monitor receives one token per a
    for m in range(1, 6):
        proc_labels = [['b'] if False else [None] * m + ['b'], ['a'] * m]
        medges = [(1, i, 0, i) for i in range(m)]
        pl, me = _add(proc_labels, medges)
        exs.append(make_execution('chain_m%d' % m, 'chain', m, pl, me,
                                  'total visible chain a1<...<am<b; every a sends a token; reference capped covers=1'))
    # fork_m: m independent a processes, monitor receives one token per a
    for m in range(1, 6):
        proc_labels = [[None] * m + ['b']] + [['a'] for _ in range(m)]
        medges = [(i + 1, 0, 0, i) for i in range(m)]
        pl, me = _add(proc_labels, medges)
        exs.append(make_execution('fork_m%d' % m, 'fork', m, pl, me,
                                  'm concurrent visible a events all precede b; reference capped covers=min(2,m)'))
    # converging visible branches: one visible source -> two branches -> b; covers=2
    for m in range(3, 6):
        k1 = (m - 1) // 2
        k2 = m - 1 - k1
        proc_labels = [[None] * m + ['b'], ['a'], ['a'] * k1, ['a'] * k2]
        medges = [(0 + 1, 0, 0, 0)] if False else []
        # source -> first of branch1 & branch2 (message as causal delivery to visible events)
        medges = [(1, 0, 2, 0), (1, 0, 3, 0)]
        # source and each branch event send a token to monitor receive event index
        # event ids: source (1,0); branch1 (2,i); branch2 (3,j)
        medges.append((1, 0, 0, 0))
        ridx = 1
        for i in range(k1):
            medges.append((2, i, 0, ridx)); ridx += 1
        for j in range(k2):
            medges.append((3, j, 0, ridx)); ridx += 1
        pl, me = _add(proc_labels, medges)
        exs.append(make_execution('converging_branches_m%d' % m, 'converging_visible_branches', m, pl, me,
                                  'one visible source branches into two chains; two maximal visible leaves cover b'))
    # silent chain m: visible a_i joined through silent relay events, all send tokens
    for m in range(2, 6):
        # monitor has m receives + b; proc1 source a; then for i=1..m-1 a process with silent relay then visible a
        proc_labels = [[None] * m + ['b'], ['a']]
        medges = [(1, 0, 0, 0)]
        for i in range(1, m):
            p = i + 1
            proc_labels.append([None, 'a'])
            # previous visible event index on proc p-1: if p-1==1 then local0 else local1
            prev_p = p - 1
            prev_i = 0 if prev_p == 1 else 1
            medges.append((prev_p, prev_i, p, 0))
            medges.append((p, 0, p, 1))
            medges.append((p, 1, 0, i))
        pl, me = _add(proc_labels, medges)
        exs.append(make_execution('silent_chain_m%d' % m, 'silent_chain', m, pl, me,
                                  'chain a events separated by silent relay processes; each visible a sends token; reference covers=1'))
    # one visible source -> two silent relays -> monitor (same anonymous trace as fork_2, different language)
    pl, me = _add([[None, None, 'b'], ['a'], [None], [None]],
                  [(1, 0, 2, 0), (1, 0, 3, 0), (2, 0, 0, 0), (3, 0, 0, 1)])
    exs.append(make_execution('single_source_two_silent_relays', 'silent_relay_control', 1, pl, me,
                              'one visible a reaches b through two silent relays; anonymous trace (a,a,b), reference covers=1'))
    # redundant causal path from a0 through silent relay plus direct a1 token; chain covers=1, same language/trace as fork_2
    pl, me = _add([[None, None, 'b'], ['a'], ['a'], [None]],
                  [(1, 0, 2, 0), (1, 0, 3, 0), (3, 0, 0, 0), (2, 0, 0, 1)])
    exs.append(make_execution('redundant_silent_path_2', 'redundant_causal_paths', 2, pl, me,
                              'visible chain a0<a1; a1 sends one token, a0 reaches monitor by redundant silent path; covers=1, trace (a,a,b)'))
    # independent two sources = fork_m2 already; explicit alias-kind witness is covered by fork_m2
    return exs


def build_results():
    exs = build_slice()
    entries = []
    by_name = {}
    for ex in exs:
        schedules = all_schedules(ex)
        ref = reference_evaluation(ex, schedules)
        sch = check_all_schedules(ex)
        anon = _anonymous_resources(ex)
        rep = _repair_resources(ex, sch)
        entry = {
            'name': ex['name'], 'kind': ex['kind'], 'm': ex['m'], 'note': ex['note'],
            'spec': ex['spec'],
            'events': ex['events'],
            'proc_edges': ex['proc_edges'],
            'message_edges': ex['message_edges'],
            'causal_pairs': ex['causal_pairs'],
            'reference': ref,
            'schedules': sch,
            'anonymous_protocol': anon,
            'repair_protocol': {
                'records_at_b': sch['monitor_records'],
                'maximal_origins': sch['maximal_origins'],
                'repaired_capped_predecessors': sch['repair_output'],
                'matches_reference': sch['repair_output'] == ref['capped_visible_predecessors'],
                'resource_accounting': rep,
            },
        }
        entries.append(entry); by_name[ex['name']] = entry
    # indistinguishability witnesses
    witnesses = []
    for m in range(2, 6):
        a = by_name['chain_m%d' % m]; b = by_name['fork_m%d' % m]
        witnesses.append({
            'pair': [a['name'], b['name']],
            'same_monitor_trace': a['schedules']['monitor_trace'] == b['schedules']['monitor_trace'],
            'monitor_trace': a['schedules']['monitor_trace'],
            'same_full_language': a['reference']['language_words'] == b['reference']['language_words'],
            'language_words': a['reference']['language_words'],
            'capped_reference_stats': [a['reference']['capped_visible_predecessors'], b['reference']['capped_visible_predecessors']],
            'same_m_visible_a': a['reference']['visible_a_count'] == b['reference']['visible_a_count'],
            'description': 'same language {a^m b} and same identity-free local trace yet reference 1 vs 2',
        })
    for n1, n2, same_lang in [('redundant_silent_path_2', 'fork_m2', True),
                              ('single_source_two_silent_relays', 'fork_m2', False)]:
        a = by_name[n1]; b = by_name[n2]
        witnesses.append({
            'pair': [n1, n2],
            'same_monitor_trace': a['schedules']['monitor_trace'] == b['schedules']['monitor_trace'],
            'monitor_trace': a['schedules']['monitor_trace'],
            'same_full_language': a['reference']['language_words'] == b['reference']['language_words'],
            'language_words': [a['reference']['language_words'], b['reference']['language_words']],
            'capped_reference_stats': [a['reference']['capped_visible_predecessors'], b['reference']['capped_visible_predecessors']],
            'description': 'redundant/silent path vs separate visible sources' if same_lang else 'one visible source via two silent relays vs two visible sources',
        })
    # language groups and single-trace groups (finite slice separation)
    from collections import defaultdict
    lang_groups = defaultdict(list); trace_groups = defaultdict(list)
    for e in entries:
        lang_groups[tuple(e['reference']['language_words'])].append(e['name'])
        trace_groups[e['schedules']['monitor_trace']].append(e['name'])
    def group_summary(groups, getter):
        out = []
        for k, names in sorted(groups.items(), key=lambda kv: str(kv[0])):
            vals = sorted({by_name[n]['reference']['capped_visible_predecessors'] for n in names})
            out.append({'key': list(k) if isinstance(k, tuple) else k, 'members': sorted(names),
                        'possible_capped_stats': vals})
        return out
    return {
        'lab': 'nstc_stage3_embedded_observers', 'stage': 3, 'ok': True,
        'approved_baseline': 'ecc6ff6',
        'model': {
            'processes': 'finite declared processes with private/visible events and reliable messages; causality = transitive closure of process order + send-to-receive edges; unique visible b on monitor process',
            'schedules': 'all linear extensions of process-order plus message edges; messages reliable; no global clock/barrier; monitor sees local history only',
            'reference_evaluator': 'global evaluator reconstructs visible causal relation and induced visible covers of b (covers = maximal visible causal predecessors of b); report min(2, |covers|); used only by independent reference, never by embedded monitor',
            'monitor_class_anonymous': 'deterministic monitor at b whose local observation is the identity-free token trace obtained from monitor-process local history and delivered symbol a (single alphabet symbol; no event origin, ancestry, sender ID, channel ID, clock, or topology); arbitrary local memory/computation allowed',
            'monitor_repair': 'monitor receives messages carrying visible-event records (origin ID and set of visible ancestor origin IDs propagated through local process histories/messages), deduplicates origins, discards origins appearing in any record past, reports min(2, number of maximal origins)',
            'noninterference': 'monitor receives observation/protocol messages only; visible labels and causal order are unchanged by monitoring; reference ignores monitor metadata; schedules are independent of monitor annotations',
        },
        'finite_slice': {
            'description': 'documented slice extending beyond three visible events: chain/fork m=1..5, converging visible branches m=3..5, silent-relay chains m=2..5, single visible source via two silent relays, redundant silent path with two visible chain events; includes original chain/fork m=2 witness',
            'execution_count': len(entries),
            'max_visible_events': max(e['reference']['visible_event_count'] for e in entries),
            'total_schedules_checked': sum(e['schedules']['schedule_count'] for e in entries),
            'all_execution_schedules_checked': all(e['schedules']['all_schedules_checked'] for e in entries),
            'repair_matches_reference_all': all(e['repair_protocol']['matches_reference'] for e in entries),
            'executions': entries,
        },
        'indistinguishability_witnesses': {
            'anonymous_class_theorem_scope': 'for every m>=2, chain_m and fork_m have common full language {a^m b}, identical identity-free monitor local trace a^m b, and reference capped predecessor statistics 1 and 2; no deterministic anonymous monitor (any memory) can be correct on both. The finite slice checks m=2..5; the construction is uniform for unbounded m.',
            'witnesses': witnesses,
        },
        'single_execution_vs_full_language': {
            'single_execution_trace_groups': group_summary(trace_groups, None),
            'full_language_groups_on_slice': group_summary(lang_groups, None),
            'interpretation': 'single-execution trace and full-language word set are different observation protocols; on the slice both have groups with differing reference capped stats, and a local trace can conflate different m via redundant/silent paths while language distinguishes m; language still cannot distinguish chain_m from fork_m for fixed m>=2.',
        },
        'theoretical_results': {
            'unbounded_m_indistinguishability': 'chain_m vs fork_m for all m>=2: same language {a^m b}, same anonymous trace a^m b, reference 1 vs 2; trace collision holds for arbitrary deterministic monitor of local trace.',
            'repair_correctness': 'for every slice execution and every admissible schedule, provenance records reach monitor; deduplicating origins and removing origins dominated by any recorded visible past yields min(2, maximal visible predecessors) equal to the global reference statistic.',
            'resource_scope': 'repair charges process/local IDs, ID namespace, label/init, monitor and relay memory, origin-ID and past-metadata communication bits, causal-only synchronization=0, and readout bits; no universal minimality claim against arbitrary unbounded encodings is made beyond the anonymous-class impossibility plus explicit costed repair.',
        },
        'stage2_errata': {
            'count_bit_prose': 'Audited Stage-2 results/verifier are correct; Stage-2 manuscript/ASSUMPTIONS prose omitted the target_events>1 guard for collector_aggregation_bits and observation-output count bits. Correction recorded without changing approved Stage-2 data: for target_events=1 collector bits = 0 and observation count bits = 0; for target_events>1 collector_aggregation_bits = target_events * ceil(log2(target_events+1)) and the observation-output count term is ceil(log2(target_events+1)).',
            'nstc2_08_evidence_reference': 'NSTC2-08 evidence mentions a README update that was not made; Stage-2 Lean file/README remained unchanged. Recorded as evidence-reference discrepancy; Stage-2 approved results are not altered.',
        },
        'scope_and_limits': 'Finite async event-graph model; all schedules enumerated only for the documented finite slice; unbounded-m statements are analytic constructions/theorems, not exhaustive enumeration of all posets/process networks. Anonymous impossibility is for identity-free local trace monitors; repair correctness assumes records are routed to the monitor before b (guaranteed by declared slice/protocol); no physical metric/global clock claim; no claim of minimality against arbitrary metadata encodings.',
    }
