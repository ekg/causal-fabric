"""Independent verifier for Stage-3 embedded async observer lab."""
from __future__ import annotations
from functools import lru_cache
import copy, json

MAX_CAP = 2


def _ceil_log2(n):
    if n <= 1:
        return 0
    b = 0; x = 1
    while x < n:
        x <<= 1; b += 1
    return b


def _reconstruct(entry):
    proc_labels = entry['spec']['proc_labels']; raw = entry['spec']['msg_edges']
    events = []; by_proc = []
    for p, labs in enumerate(proc_labels):
        ids = []
        for i, lab in enumerate(labs):
            ids.append(len(events)); events.append({'id': len(events), 'proc': p, 'local': i, 'label': lab})
        by_proc.append(ids)
    n = len(events)
    edges = []
    for p, ids in enumerate(by_proc):
        for a, b in zip(ids, ids[1:]):
            edges.append((a, b))
    medges = []
    for sp, si, rp, ri in raw:
        s = by_proc[sp][si]; r = by_proc[rp][ri]
        medges.append({'from': s, 'to': r, 'from_proc': sp, 'from_local': si, 'to_proc': rp, 'to_local': ri})
        edges.append((s, r))
    reach = [[False] * n for _ in range(n)]
    for u, v in edges:
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    b = [e['id'] for e in events if e['label'] == 'b']
    assert len(b) == 1
    pre = [0] * n
    for u, v in edges:
        pre[v] |= 1 << u
    return {'events': events, 'medges': medges, 'n': n, 'reach': reach, 'b': b[0], 'pre': pre,
            'P': len(proc_labels), 'proc_edges': [(u, v) for p, ids in enumerate(by_proc) for u, v in zip(ids, ids[1:])]}


def _count_sched(pre, n):
    full = (1 << n) - 1
    @lru_cache(None)
    def dp(mask):
        if mask == full:
            return 1
        return sum(dp(mask | (1 << x)) for x in range(n)
                   if not ((mask >> x) & 1) and (pre[x] & ~mask) == 0)
    return dp(0)


def _schedules(pre, n, limit=250000):
    if _count_sched(pre, n) > limit:
        raise RuntimeError('schedule_limit')
    full = (1 << n) - 1; out = []; cur = []
    def rec(mask):
        if mask == full:
            out.append(tuple(cur)); return
        for x in range(n):
            if not ((mask >> x) & 1) and (pre[x] & ~mask) == 0:
                cur.append(x); rec(mask | (1 << x)); cur.pop()
    rec(0)
    return out


def _ref(entry, recon, scheds):
    ev = recon['events']; reach = recon['reach']; b = recon['b']
    vis = [e for e in ev if e['label'] in ('a', 'b')]
    covers = []
    for p in vis:
        if p['label'] == 'a' and reach[p['id']][b] and not any(
                q['id'] != p['id'] and q['id'] != b and reach[p['id']][q['id']] and reach[q['id']][b]
                for q in vis):
            covers.append(p['id'])
    words = set()
    for s in scheds:
        w = ''.join(ev[x]['label'] for x in s if ev[x]['label'] in ('a', 'b'))
        words.add(w)
    return {'cover_ids': sorted(covers), 'covers': len(covers), 'stat': min(MAX_CAP, len(covers)),
            'language': sorted(words), 'visible_count': len(vis),
            'visible_a_count': sum(1 for e in vis if e['label'] == 'a')}


def _trace(entry, recon):
    mon = 0; ev = recon['events']
    inc = {}
    for e in recon['medges']:
        if e['to_proc'] == mon:
            inc[e['to']] = inc.get(e['to'], 0) + 1
    tr = []
    for e in sorted([x for x in ev if x['proc'] == mon], key=lambda x: x['local']):
        tr.extend(['a'] * inc.get(e['id'], 0))
        if e['label'] == 'a': tr.append('a')
        elif e['label'] == 'b': tr.append('b')
    return ''.join(tr)


def _sim(entry, recon, schedule):
    ev = recon['events']; n = recon['n']
    out = {i: [] for i in range(n)}
    for idx, e in enumerate(recon['medges']):
        out[e['from']].append((e['to'], idx))
    inbox = {i: [] for i in range(n)}
    known = [dict() for _ in range(recon['P'])]
    payload = [0] * len(recon['medges'])
    at_b = None
    for eid in schedule:
        e = ev[eid]; p = e['proc']
        for payload_map in inbox[eid]:
            known[p].update(payload_map)
        if e['label'] == 'a':
            origin = '%d:%d' % (p, e['local'])
            known[p][origin] = frozenset(known[p].keys())
        if eid == recon['b']:
            at_b = {k: frozenset(v) for k, v in known[p].items()}
        for to, mi in out[eid]:
            payload[mi] += len(known[p]); inbox[to].append(dict(known[p]))
    origins = set(at_b.keys()); dom = set()
    for v in at_b.values(): dom |= set(v)
    maximal = sorted(origins - dom)
    return {'records': {k: sorted(v) for k, v in sorted(at_b.items())}, 'output': min(MAX_CAP, len(maximal)),
            'maximal': maximal, 'payload': payload, 'proc_counts': [len(known[p]) for p in range(len(known))]}


def _resources(entry, recon, trace, sched_info, sim):
    ev = recon['events']; n = recon['n']; P = recon['P']
    max_ep = max(sum(1 for e in ev if e['proc'] == p) for p in range(P))
    oid = (_ceil_log2(P) if P > 1 else 0) + _ceil_log2(max_ep + 1)
    past_bits = n; rec_bits = oid + past_bits
    msgs = len(recon['medges']); pc = sum(sim['payload'])
    lp = _ceil_log2(n + 1)
    comm = msgs * lp + pc * oid + pc * past_bits
    mon_recs = len(sim['records'])
    mon_mem = mon_recs * rec_bits + n
    relay_counts = sum(c for p, c in enumerate(sim['proc_counts']) if p != 0)
    relay_mem = relay_counts * rec_bits + (P - 1) * n
    init = P * _ceil_log2(P) + P * _ceil_log2(max_ep + 1) + n + 1
    total = init + mon_mem + relay_mem + comm + 0 + 2
    incoming = sum(1 for e in recon['medges'] if e['to_proc'] == 0)
    anon_total = 1 + trace.count('a') + incoming + 2
    return {'oid': oid, 'past_bits': past_bits, 'rec_bits': rec_bits, 'msgs': msgs, 'payload_records': pc,
            'comm': comm, 'mon_mem': mon_mem, 'relay_mem': relay_mem, 'init': init, 'total': total,
            'incoming': incoming, 'anon_total': anon_total}


def independent_reference(pkg):
    entries = pkg['finite_slice']['executions']
    out = {}
    for ent in entries:
        name = ent['name']; recon = _reconstruct(ent)
        scheds = _schedules(recon['pre'], recon['n'])
        ref = _ref(ent, recon, scheds); tr = _trace(ent, recon)
        sims = [_sim(ent, recon, s) for s in scheds]
        outs = {x['output'] for x in sims}; recsets = {json.dumps(x['records'], sort_keys=True) for x in sims}
        pays = {tuple(x['payload']) for x in sims}
        res = _resources(ent, recon, tr, None, sims[0])
        out[name] = {'ref': ref, 'trace': tr, 'sched_count': len(scheds), 'sim0': sims[0],
                     'output_set': sorted(outs), 'record_set_count': len(recsets), 'payload_set_count': len(pays),
                     'res': res, 'recon': recon}
    return out


def verify_package(pkg):
    errs = []; refs = independent_reference(pkg)
    if pkg.get('ok') is not True or pkg.get('stage') != 3: errs.append('header')
    entries = pkg['finite_slice']['executions']
    if len(entries) != 19: errs.append('execution_count')
    if pkg['finite_slice']['execution_count'] != len(entries): errs.append('execution_count_meta')
    total_s = 0
    by_name = {}
    for ent in entries:
        name = ent['name']; ref = refs[name]; r = ent['reference']; s = ent['schedules']; by_name[name] = ent
        total_s += ref['sched_count']
        if r.get('cover_count') != ref['ref']['covers'] or r.get('capped_visible_predecessors') != ref['ref']['stat']:
            errs.append('reference_stat:' + name)
        if r.get('cover_ids') != ref['ref']['cover_ids']: errs.append('cover_ids:' + name)
        if r.get('language_words') != ref['ref']['language']: errs.append('language:' + name)
        if s.get('monitor_trace') != ref['trace']: errs.append('trace:' + name)
        if s.get('schedule_count') != ref['sched_count'] or s.get('all_schedules_checked') is not True or s.get('schedule_invariant') is not True:
            errs.append('schedules:' + name)
        if s.get('monitor_records') != ref['sim0']['records'] or s.get('maximal_origins') != ref['sim0']['maximal'] or s.get('payload_counts_per_message') != ref['sim0']['payload']:
            errs.append('schedule_ancillary:' + name)
        if {str(k): v for k, v in s.get('process_record_counts', {}).items()} != {str(i): v for i, v in enumerate(ref['sim0']['proc_counts'])}:
            errs.append('process_record_counts:' + name)
        exp_vis_ids = sorted(e['id'] for e in ref['recon']['events'] if e['label'] in ('a','b'))
        if r.get('visible_event_count') != ref['ref']['visible_count'] or r.get('visible_a_count') != ref['ref']['visible_a_count'] or sorted(r.get('visible_event_ids', [])) != exp_vis_ids:
            errs.append('reference_ancillary:' + name)
        if ref['output_set'] != [ref['ref']['stat']] or ref['record_set_count'] != 1 or ref['payload_set_count'] != 1:
            errs.append('schedule_dependence:' + name)
        rp = ent['repair_protocol']
        if rp.get('repaired_capped_predecessors') != ref['ref']['stat'] or rp.get('matches_reference') is not True:
            errs.append('repair:' + name)
        if rp.get('maximal_origins') != ref['sim0']['maximal']: errs.append('maximal:' + name)
        if rp.get('records_at_b') != ref['sim0']['records']: errs.append('records:' + name)
        # all visible a origins must be among records at b; every record origin visible a
        va = [e for e in ref['recon']['events'] if e['label'] == 'a']
        exp_orig = sorted('%d:%d' % (e['proc'], e['local']) for e in va)
        if sorted(rp.get('records_at_b', {}).keys()) != exp_orig: errs.append('record_completeness:' + name)
        # anonymous resources
        ap = ent['anonymous_protocol']
        if ap.get('communication_messages_to_monitor') != ref['res']['incoming'] or ap.get('communication_bits') != ref['res']['incoming']:
            errs.append('anon_comm:' + name)
        if ap.get('total_charged_bits') != ref['res']['anon_total']: errs.append('anon_total:' + name)
        if (ap.get('memory_bits_retained_tokens'), ap.get('initialization_bits'), ap.get('causal_metadata_bits'), ap.get('synchronization_bits'), ap.get('readout_bits'), ap.get('canonical_naive_count_capped2')) != (ref['trace'].count('a'), 1, 0, 0, 2, min(2, ref['trace'].count('a'))):
            errs.append('anon_ancillary:' + name)
        # repair resource fields
        ra = rp.get('resource_accounting', {}); rr = ref['res']
        if ra.get('origin_id_bits_per_record') != rr['oid'] or ra.get('past_metadata_bits_per_record') != rr['past_bits'] or ra.get('record_bits') != rr['rec_bits']:
            errs.append('record_bits:' + name)
        if ra.get('payload_record_occurrences') != rr['payload_records'] or ra.get('communication_bits') != rr['comm']:
            errs.append('comm_bits:' + name)
        if ra.get('monitor_memory_bits') != rr['mon_mem'] or ra.get('relay_memory_bits') != rr['relay_mem'] or ra.get('memory_bits') != rr['mon_mem'] + rr['relay_mem']:
            errs.append('memory_bits:' + name)
        if ra.get('initialization_bits') != rr['init'] or ra.get('synchronization_bits') != 0 or ra.get('readout_bits') != 2 or ra.get('total_charged_bits') != rr['total']:
            errs.append('init_or_total:' + name)
        if ra.get('identity_bits_declaration') != rr['oid'] * 0 + (_ceil_log2(ref['recon']['P']) * ref['recon']['P'] + ref['recon']['P'] * _ceil_log2(max(sum(1 for e in ref['recon']['events'] if e['proc'] == p) for p in range(ref['recon']['P'])) + 1)):
            errs.append('identity_bits:' + name)
    if pkg['finite_slice']['total_schedules_checked'] != total_s: errs.append('total_schedules')
    if pkg['finite_slice']['max_visible_events'] != max(refs[e['name']]['ref']['visible_count'] for e in entries): errs.append('max_visible')
    # witnesses
    wits = pkg.get('indistinguishability_witnesses', {}).get('witnesses', [])
    wmap = {tuple(w.get('pair', [])): w for w in wits}
    required = [('chain_m%d' % m, 'fork_m%d' % m) for m in range(2, 6)] + [('redundant_silent_path_2', 'fork_m2'), ('single_source_two_silent_relays', 'fork_m2')]
    for pair in required:
        w = wmap.get(pair)
        if w is None: errs.append('witness_missing:' + ':'.join(pair)); continue
        a, b = pair[0], pair[1]
        if w.get('same_monitor_trace') is not True or w.get('monitor_trace') != refs[a]['trace'] or refs[a]['trace'] != refs[b]['trace']:
            errs.append('witness_trace:' + ':'.join(pair))
        if w.get('capped_reference_stats') != [refs[a]['ref']['stat'], refs[b]['ref']['stat']]: errs.append('witness_stats:' + ':'.join(pair))
        if refs[a]['ref']['stat'] == refs[b]['ref']['stat']: errs.append('witness_stats_equal:' + ':'.join(pair))
        eq_lang = refs[a]['ref']['language'] == refs[b]['ref']['language']
        if w.get('same_full_language') != eq_lang: errs.append('witness_language:' + ':'.join(pair))
    if refs['chain_m2']['ref']['language'] != ['aab'] or refs['fork_m2']['ref']['language'] != ['aab']: errs.append('original_witness_language')
    if refs['redundant_silent_path_2']['ref']['language'] != ['aab']: errs.append('redundant_language')
    if refs['single_source_two_silent_relays']['ref']['language'] != ['ab']: errs.append('silent_source_language')
    if pkg['finite_slice']['repair_matches_reference_all'] is not True: errs.append('repair_meta')
    # recompute single-execution trace groups and full-language groups on slice
    from collections import defaultdict
    tg=defaultdict(list); lg=defaultdict(list)
    for ent in entries:
        nm=ent['name']; tg[refs[nm]['trace']].append(nm); lg[tuple(refs[nm]['ref']['language'])].append(nm)
    def _exp_group(groups):
        out=[]
        for k,names in sorted(groups.items(), key=lambda kv: str(kv[0])):
            out.append({'key': list(k) if isinstance(k,tuple) else k, 'members': sorted(names),
                        'possible_capped_stats': sorted({refs[n]['ref']['stat'] for n in names})})
        return sorted(out, key=lambda x: json.dumps(x, sort_keys=True))
    sev=pkg.get('single_execution_vs_full_language', {})
    if sorted(sev.get('single_execution_trace_groups', []), key=lambda x: json.dumps(x, sort_keys=True)) != _exp_group(tg): errs.append('single_trace_groups')
    if sorted(sev.get('full_language_groups_on_slice', []), key=lambda x: json.dumps(x, sort_keys=True)) != _exp_group(lg): errs.append('full_language_groups')
    err = pkg.get('stage2_errata', {})
    if not err.get('count_bit_prose') or not err.get('nstc2_08_evidence_reference'): errs.append('errata_missing')
    return not errs, {'errors': errs}


def verify_tamper_set(pkg):
    tests = []
    def add(name, fn):
        bad = copy.deepcopy(pkg); fn(bad); ok, info = verify_package(bad)
        tests.append({'mutation': name, 'rejected': not ok, 'reason': info.get('errors', [])[:2]})
    def ent(name):
        return lambda p: next(e for e in p['finite_slice']['executions'] if e['name'] == name)
    add('header_ok', lambda p: p.__setitem__('ok', False))
    add('slice_count', lambda p: p['finite_slice'].__setitem__('execution_count', 18))
    add('chain2_stat', lambda p: ent('chain_m2')(p)['reference'].__setitem__('capped_visible_predecessors', 2))
    add('fork2_stat', lambda p: ent('fork_m2')(p)['reference'].__setitem__('capped_visible_predecessors', 1))
    add('fork2_cover_ids', lambda p: ent('fork_m2')(p)['reference'].__setitem__('cover_ids', [1]))
    add('chain2_language', lambda p: ent('chain_m2')(p)['reference'].__setitem__('language_words', ['ab']))
    add('trace_change', lambda p: ent('fork_m2')(p)['schedules'].__setitem__('monitor_trace', 'ab'))
    add('schedule_count', lambda p: ent('fork_m4')(p)['schedules'].__setitem__('schedule_count', 104))
    add('schedule_invariant', lambda p: ent('chain_m3')(p)['schedules'].__setitem__('schedule_invariant', False))
    add('repair_output', lambda p: ent('fork_m3')(p)['repair_protocol'].__setitem__('repaired_capped_predecessors', 1))
    add('repair_matches', lambda p: ent('chain_m4')(p)['repair_protocol'].__setitem__('matches_reference', False))
    add('maximal_origins', lambda p: ent('fork_m3')(p)['repair_protocol'].__setitem__('maximal_origins', []))
    add('record_missing', lambda p: ent('fork_m2')(p)['repair_protocol']['records_at_b'].pop(next(iter(ent('fork_m2')(p)['repair_protocol']['records_at_b']))))
    add('origin_bits', lambda p: ent('fork_m3')(p)['repair_protocol']['resource_accounting'].__setitem__('origin_id_bits_per_record', 0))
    add('past_metadata_bits', lambda p: ent('chain_m3')(p)['repair_protocol']['resource_accounting'].__setitem__('past_metadata_bits_per_record', 0))
    add('comm_bits', lambda p: ent('fork_m4')(p)['repair_protocol']['resource_accounting'].__setitem__('communication_bits', 0))
    add('memory_bits', lambda p: ent('chain_m3')(p)['repair_protocol']['resource_accounting'].__setitem__('memory_bits', 0))
    add('init_bits', lambda p: ent('fork_m3')(p)['repair_protocol']['resource_accounting'].__setitem__('initialization_bits', 0))
    add('sync_bits', lambda p: ent('chain_m2')(p)['repair_protocol']['resource_accounting'].__setitem__('synchronization_bits', 1))
    add('readout_bits', lambda p: ent('fork_m2')(p)['repair_protocol']['resource_accounting'].__setitem__('readout_bits', 1))
    add('anon_comm', lambda p: ent('fork_m2')(p)['anonymous_protocol'].__setitem__('communication_bits', 0))
    add('witness_trace', lambda p: p['indistinguishability_witnesses']['witnesses'][0].__setitem__('same_monitor_trace', False))
    add('witness_language', lambda p: p['indistinguishability_witnesses']['witnesses'][-1].__setitem__('same_full_language', True))
    add('silent_source_stat', lambda p: ent('single_source_two_silent_relays')(p)['reference'].__setitem__('capped_visible_predecessors', 2))
    add('errata_missing', lambda p: p.__setitem__('stage2_errata', {}))
    add('single_trace_group_stat', lambda p: p['single_execution_vs_full_language']['single_execution_trace_groups'][0]['possible_capped_stats'].__setitem__(0, 99))
    add('stored_schedule_records', lambda p: ent('fork_m2')(p)['schedules'].__setitem__('monitor_records', {}))
    return {'count': len(tests), 'all_rejected': all(t['rejected'] for t in tests), 'tests': tests}
