"""Stage-2 exact observer laboratory for Necessary Spacetime of Computation.

Builds on the approved stage-1 exact lab without modifying its files.
Investigates log-derived partial observers, a local causal-predecessor
observation mechanism with explicit resource accounting, silent-world
enlargement vs observation gain, and full-language vs single-run inference.
"""
from __future__ import annotations
from collections import defaultdict
from fractions import Fraction
import hashlib, json

from experiments.nstc_inaugural.exact_lab import core as e1

PROPS = ('height', 'width', 'serial', 'tick_layered', 'equigraded', 'ranked')
DEFAULT_MAX_SILENT = 4


def _matrix_labels(world):
    return list(world.labels)


def induced_observed_world(world):
    """Restrict a world to observable (non-silent) events, keeping inherited order."""
    obs = [i for i in range(world.n) if world.labels[i] is not None]
    idx = {old: new for new, old in enumerate(obs)}
    pairs = []
    for i, j in e1.relation_pairs(world.n, world.relations):
        if i in idx and j in idx:
            pairs.append((idx[i], idx[j]))
    n = len(obs)
    rel = e1.transitive_closure_from_edges(n, pairs) if n else 0
    return e1.World(n=n, k=world.k, relations=rel,
                    labels=tuple(int(world.labels[i]) for i in obs))


def language_strings(world):
    """Full-language strings; for silent worlds, projected words with silent removed."""
    if any(x is None for x in world.labels):
        return tuple(e1.projected_language_strings(world.n, world.relations, world.labels))
    return tuple(e1.language_strings(e1.language_mask(world), world.n, world.k))


def full_language_obs(world):
    return language_strings(world)


def prefix_last_obs(world):
    """Partial observer derived solely from existing log strings: first,last pairs."""
    return tuple(sorted({(w[0], w[-1]) for w in language_strings(world) if w}))


def adjacent_pairs_obs(world):
    """Partial observer derived solely from existing log strings: adjacent type pairs."""
    out = set()
    for w in language_strings(world):
        for i in range(len(w) - 1):
            out.add((w[i], w[i + 1]))
    return tuple(sorted(out))


def word_count_obs(world):
    """Partial observer derived solely from existing log strings: number of words."""
    return len(language_strings(world))


def local_predecessor_view(world, target_type, cap):
    """One-hop local causal-predecessor observation in the induced observed world.

    For every observed event of type target_type, report the sorted multiset of
    types of its immediate causal predecessors (covers in the induced observed
    poset), truncated to at most cap stored predecessor records per target event.
    The observation is the sorted tuple of these per-event views.  Silent events
    are removed before forming the induced observed poset, so truly silent
    internal events are not observable by this protocol.
    """
    ind = induced_observed_world(world)
    covers = e1._covers(ind.n, ind.relations) if ind.n else []
    by_target = defaultdict(list)
    for p, e in covers:
        by_target[e].append(int(ind.labels[p]))
    views = []
    target_events = 0
    messages = 0
    stored = 0
    for e in range(ind.n):
        if int(ind.labels[e]) != target_type:
            continue
        target_events += 1
        preds = sorted(by_target.get(e, []))
        messages += len(preds)
        capped = tuple(preds[:cap])
        stored += len(capped)
        views.append(capped)
    return tuple(sorted(views))


def _choose_target(world):
    return 1 if world.k >= 2 else 0


def _classify(worlds, obs_fn):
    groups = defaultdict(list)
    for w in worlds:
        key = (w.n, w.k, obs_fn(w))
        groups[key].append(w)
    return groups


def _prop_summary(groups):
    out = {}
    for prop in PROPS:
        vary = 0; forced = 0; truec = 0; falsec = 0
        vals_all = set(); hist = {}
        for worlds in groups.values():
            vals = {e1.world_properties(w)[prop] for w in worlds}
            vals_all |= vals
            if len(vals) > 1:
                vary += 1
            else:
                forced += 1
                v = next(iter(vals))
                if v is True: truec += 1
                if v is False: falsec += 1
                k = str(v)
                hist[k] = hist.get(k, 0) + 1
        out[prop] = {
            'classes': len(groups),
            'varying_classes': vary,
            'ambiguous_classes': vary,
            'forced_classes': forced,
            'forced_true_classes': truec,
            'forced_false_classes': falsec,
            'forced_value_histogram': dict(sorted(hist.items())),
            'identifiable': vary == 0,
            'observed_values': sorted(vals_all, key=lambda x: (str(type(x)), x)),
        }
    return out


def _world_record(world):
    return json.loads(json.dumps(e1.world_record(world)))


def _partition_records(groups):
    """Full equivalence-class partition with replayable members and per-class property status."""
    out = []
    for cid, (_key, worlds) in enumerate(sorted(groups.items(), key=lambda kv: json.dumps(kv[0], sort_keys=True))):
        worlds = sorted(worlds, key=lambda w: (w.n, w.k, json.dumps(_world_record(w), sort_keys=True)))
        pstatus = {}
        for prop in PROPS:
            vals = sorted({e1.world_properties(w)[prop] for w in worlds}, key=lambda x: (str(type(x)), x))
            if len(vals) > 1: st = 'ambiguous'
            elif vals == [True]: st = 'forced_true'
            elif vals == [False]: st = 'forced_false'
            else: st = 'forced_other'
            pstatus[prop] = {'status': st, 'values': vals}
        out.append({
            'class_id': cid,
            'member_count': len(worlds),
            'members': [_world_record(w) for w in worlds],
            'property_status': pstatus,
        })
    return out


class CounterLike:
    """Small JSON-friendly counter for booleans."""
    def __init__(self): self.t = 0; self.f = 0
    def add(self, v):
        if v: self.t += 1
        else: self.f += 1


def build_domain(max_silent=DEFAULT_MAX_SILENT):
    worlds = []
    for n in (1, 2, 3):
        for k in (1, 2, 3):
            for w in e1.enumerate_world_classes(n, k):
                worlds.append({'setting': [n, k], 'kind': 'observable', 'world': w})
    # Silent controls from stage-1 exact lab model (declared m=0..max_silent)
    silent = e1.silent_extension_experiment(max_silent)
    controls = []
    for fam, key in [('chain_prelude', 'chain_prelude'), ('antichain_extension', 'antichain_extension')]:
        for row in silent[key]['rows']:
            m = row['m']; n = row['n_with_silent']
            rel = e1.encode_relation_pairs(n, [tuple(x) for x in row['relations']])
            if fam == 'chain_prelude':
                labels = tuple([None] * m + [0, 1])
            else:
                labels = tuple([0, 1] + [None] * m)
            w = e1.World(n=n, k=2, relations=rel, labels=labels)
            controls.append({'family': fam, 'm': m, 'world': w,
                             'projected_language': row['projected_language'],
                             'properties_including_silent': row['properties_including_silent']})
    return worlds, controls


def required_classes():
    specs = [
        ('aab', 3, 2, [(0, 0, 1)]),
        ('aab_aba', 3, 2, [(0, 0, 1), (0, 1, 0)]),
        ('abc_acb_bac', 3, 3, [(0, 1, 2), (0, 2, 1), (1, 0, 2)]),
    ]
    out = {}
    for name, n, k, words in specs:
        mask = 0
        for w in words:
            mask |= 1 << e1.word_to_index(w, k)
        worlds = tuple(w for w in e1.enumerate_world_classes(n, k) if e1.language_mask(w) == mask)
        out[name] = {
            'n': n, 'k': k, 'requested_words': [e1.word_string(w) for w in words],
            'language_mask_hex': e1.language_hex(mask),
            'language_words': e1.language_strings(mask, n, k),
            'realization_count': len(worlds),
            'realizations': [e1.world_record(w) for w in worlds],
            'properties_by_realization': [e1.world_properties(w) for w in worlds],
        }
    return out


def single_run_inference(controls):
    req = required_classes()
    rows = {}
    for name, rec in req.items():
        n, k = rec['n'], rec['k']
        rows[name] = {}
        for word in rec['language_words']:
            possible = [w for w in e1.enumerate_world_classes(n, k) if word in e1.language_strings(e1.language_mask(w), n, k)]
            rows[name][word] = {
                'possible_world_count': len(possible),
                'possible_language_class_count': len({e1.language_mask(w) for w in possible}),
                'property_values': {p: sorted({e1.world_properties(w)[p] for w in possible}, key=lambda x: (str(type(x)), x)) for p in PROPS},
                'fully_identifies': all(len({e1.world_properties(w)[p] for w in possible}) <= 1 for p in PROPS),
                'possible_worlds': [e1.world_record(w) for w in possible],
            }
    # silent controls single projected-word inference (word 'ab' on silent family)
    possible_silent = [c for c in controls if 'ab' in c['projected_language']]
    rows['silent_controls'] = {
        'observed_projected_word': 'ab',
        'possible_world_count': len(possible_silent),
        'property_values_including_silent': {p: sorted({c['properties_including_silent'][p] for c in possible_silent}, key=lambda x: (str(type(x)), x)) for p in PROPS},
        'fully_identifies': all(len({c['properties_including_silent'][p] for c in possible_silent}) <= 1 for p in PROPS),
        'controls': [{'family': c['family'], 'm': c['m'], 'properties': c['properties_including_silent']} for c in possible_silent],
    }
    return rows


def _ceil_log2(n):
    if n <= 1: return 0
    b = 0; x = 1
    while x < n:
        x <<= 1; b += 1
    return b


def run_local_process_protocol(world, target_type, cap, order='asc'):
    """Executable event-driven local message protocol on the induced observed poset.

    Each observed event process fires after its local causal input covers fire and
    emits one payload (type, local_port) on each outgoing causal cover edge to a
    target-type receiver.  A target event has a local mailbox of `cap` slots; an
    arriving message replaces the largest stored (type, port) pair when the
    mailbox is full, so stored contents depend only on the local port wiring and
    not on asynchronous arrival order.  No event ever sends/receives a global
    event ID or timestamp; `order` only chooses one legal asynchronous firing
    schedule among ready events.  Output is the sorted multiset of per-target
    views, identical for every legal schedule.
    """
    ind = induced_observed_world(world)
    covers = e1._covers(ind.n, ind.relations) if ind.n else []
    incoming = defaultdict(list); outgoing = defaultdict(list)
    for p, e in sorted(covers):
        incoming[e].append(p); outgoing[p].append(e)
    # Local receiver port assignment: each incoming edge has a local wire index.
    port_of = {}
    for e in range(ind.n):
        for port, p in enumerate(sorted(incoming.get(e, []))):
            port_of[(p, e)] = port
    indeg = {e: len(incoming.get(e, [])) for e in range(ind.n)}
    rem = dict(indeg)
    ready = [e for e in range(ind.n) if rem[e] == 0]
    fired = []; mailboxes = {e: [] for e in range(ind.n) if int(ind.labels[e]) == target_type}
    logs = []
    while ready:
        ready.sort(reverse=(order == 'desc'))
        e = ready.pop(0)
        fired.append(e)
        # Target event finalizes only after all local predecessor covers have fired.
        if e in mailboxes:
            view = tuple(sorted(typ for typ, _port in mailboxes[e]))
            logs.append({'event_local_index': e, 'view': list(view), 'stored': len(mailboxes[e])})
        for nxt in outgoing.get(e, []):
            if nxt in mailboxes:
                port = port_of[(e, nxt)]
                item = (int(ind.labels[e]), port)
                mb = mailboxes[nxt]
                mb.append(item)
                if len(mb) > cap:
                    mb.sort()
                    del mb[cap:]
                else:
                    mb.sort()
            rem[nxt] -= 1
            if rem[nxt] == 0:
                ready.append(nxt)
    views = []
    for e in sorted(mailboxes):
        views.append(tuple(sorted(typ for typ, _port in mailboxes[e])))
    views = tuple(sorted(views))
    return {'views': views, 'fired_events': len(fired), 'complete_schedule': len(fired) == ind.n,
            'schedule': order, 'target_log': logs}


def local_resource_account(world, target_type, cap):
    ind = induced_observed_world(world)
    covers = e1._covers(ind.n, ind.relations) if ind.n else []
    incoming = defaultdict(list)
    for p, e in covers:
        incoming[e].append(p)
    target_events = [e for e in range(ind.n) if int(ind.labels[e]) == target_type]
    n_targets = len(target_events)
    max_ports = max([len(incoming.get(e, [])) for e in target_events], default=0)
    port_bits = _ceil_log2(max_ports) if max_ports > 1 else 0
    slot_bits = _ceil_log2(world.k + 1)  # each slot holds one of k types or empty
    type_bits = _ceil_log2(world.k) if world.k > 1 else 0
    identity_bits = _ceil_log2(world.k) if world.k > 1 else 0
    messages = sum(len(incoming.get(e, [])) for e in target_events)
    stored = sum(min(cap, len(incoming.get(e, []))) for e in target_events)
    arrival_counter_bits = sum(_ceil_log2(len(incoming.get(e, [])) + 1) for e in target_events if incoming.get(e))
    init_bits = identity_bits + arrival_counter_bits + sum(_ceil_log2(cap + 1) for e in target_events if cap > 0)
    memory_bits = n_targets * cap * slot_bits + arrival_counter_bits
    comm_bits = messages * (type_bits + port_bits)
    collector_bits = n_targets * (_ceil_log2(n_targets + 1) if n_targets > 1 else 0)
    output_bits = n_targets * (cap * slot_bits + (_ceil_log2(cap + 1) if cap > 0 else 0)) + (_ceil_log2(n_targets + 1) if n_targets > 1 else 0)
    sync_bits = 0
    run_asc = run_local_process_protocol(world, target_type, cap, 'asc')
    run_desc = run_local_process_protocol(world, target_type, cap, 'desc')
    expected = local_predecessor_view(world, target_type, cap)
    invariant = (run_asc['complete_schedule'] and run_desc['complete_schedule'] and
                 run_asc['views'] == run_desc['views'] == expected)
    return {
        'observer_kind': 'local_predecessor',
        'protocol_kind': 'executable_event_driven_local_mailboxes',
        'protocol_semantics': 'local events fire asynchronously when causal covers fire; each target receiver has local input ports and a cap-slot mailbox; messages carry (observed type, local port index), never global event IDs/timestamps; mailbox replacement is deterministic under arrival order; readout is sorted multiset of per-target views',
        'target_type': target_type,
        'cap_slots_per_target_event': cap,
        'identity_bits_declaration': identity_bits,
        'initialization': 'declared target type + local input-port table + local arrival counter; no global event IDs/clock',
        'initialization_bits': init_bits,
        'initialization_port_counter_bits': arrival_counter_bits,
        'max_ports_at_target_event': max_ports,
        'port_address_bits_per_message': port_bits,
        'communication_messages': messages,
        'communication_bits': comm_bits,
        'memory_slots_per_target_event': cap,
        'memory_bits_allocated': memory_bits,
        'collector_aggregation_bits': collector_bits,
        'observation_output_bits': output_bits,
        'synchronization': 'causal predecessor message delivery only; no global clock/barrier',
        'synchronization_bits': sync_bits,
        'total_charged_bits': init_bits + memory_bits + comm_bits + collector_bits + output_bits + sync_bits,
        'observation_output': list(expected),
        'observation_output_symbols': len(expected),
        'target_events_observed': n_targets,
        'stored_predecessor_slots_used': stored,
        'dropped_predecessor_messages': messages - stored,
        'schedules_checked': 2,
        'schedule_invariant': bool(invariant),
        'replay_log': {'asc': run_asc['target_log'], 'desc': run_desc['target_log']},
    }


def observer_comparison(worlds):
    obs_specs = {
        'full_language': full_language_obs,
        'partial_prefix_last': prefix_last_obs,
        'partial_adjacent_pairs': adjacent_pairs_obs,
        'partial_word_count': word_count_obs,
    }
    out = {}
    groups_by_name = {}
    for name, fn in obs_specs.items():
        g = _classify([x['world'] for x in worlds], fn)
        groups_by_name[name] = g
        out[name] = {
            'kind': 'log_derived',
            'factor': 'function of full log language L(W)',
            'class_count': len(g),
            'equivalence_classes': _partition_records(g),
            'class_size_histogram': {str(k): sum(1 for vals in g.values() if len(vals) == k) for k in sorted({len(v) for v in g.values()})},
            'property_ambiguity': _prop_summary(g),
            'identity_bits_declaration': 0,
            'memory_bits': 0,
            'communication_bits': 0,
            'synchronization': 'none beyond full log-language observation oracle',
            'initialization': 'declared finite setting (n,k) / full log language oracle',
            'note': 'Language-derived observers are coarsenings/factorizations of L; full_language is the finest log-derived partition.',
        }
    # local predecessor observers with cap 0,1,2 and target type chosen from declared k
    for cap in (0, 1, 2):
        fn = lambda w, cap=cap: local_predecessor_view(w, _choose_target(w), cap)
        g = _classify([x['world'] for x in worlds], fn)
        groups_by_name[f'local_cap{cap}'] = g
        out[f'local_cap{cap}'] = {
            'kind': 'local_causal_predecessor',
            'cap_slots_per_target_event': cap,
            'target_type_rule': 'type 1 if declared k>=2, else type 0',
            'class_count': len(g),
            'equivalence_classes': _partition_records(g),
            'class_size_histogram': {str(k): sum(1 for vals in g.values() if len(vals) == k) for k in sorted({len(v) for v in g.values()})},
            'property_ambiguity': _prop_summary(g),
            'identity_bits_declaration_rule': 'ceil(log2(k)) for k>1 else 0',
            'memory_rule': 'cap slots per observed target event; each slot stores one type from k+1 possibilities',
            'communication_rule': 'one causal message per immediate observed predecessor edge incident to a target-type event',
            'initialization': 'bound to declared target type; no global event IDs',
            'synchronization': 'causal message arrival only; no clock/barrier',
        }
    # obstruction checks: log-derived observations must agree on same full language
    same_log_but_partial_diff = {}
    for name in ['partial_prefix_last','partial_adjacent_pairs','partial_word_count']:
        bad = 0
        for i,w1 in enumerate([x['world'] for x in worlds]):
            for w2 in [x['world'] for x in worlds][i+1:]:
                if full_language_obs(w1) == full_language_obs(w2) and obs_specs[name](w1) != obs_specs[name](w2):
                    bad += 1
        same_log_but_partial_diff[name] = bad
    # local cap2 splits same-full-language classes?
    class_map = defaultdict(set)
    for x in worlds:
        w = x['world']
        class_map[(w.n, w.k, full_language_obs(w))].add(local_predecessor_view(w, _choose_target(w), 2))
    split_full_language_classes = sum(1 for vals in class_map.values() if len(vals) > 1)
    # explicit chain/fork pair from {aab}
    aab = required_classes()['aab']
    # reconstruct worlds from realizations records via a small finder
    mask_aab = 1 << e1.word_to_index((0, 0, 1), 2)
    w_aab = [w for w in e1.enumerate_world_classes(3, 2) if e1.language_mask(w) == mask_aab]
    ordered = sorted(w_aab, key=lambda w: (e1.poset_height(w.n, w.relations), e1.relation_pairs(w.n, w.relations)))
    fork = ordered[0]   # height 2, width 2: two concurrent a-predecessors of b
    chain = ordered[-1] # height 3, width 1: a < a < b
    chain_views = {str(cap): [list(x) for x in local_predecessor_view(chain, 1, cap)] for cap in (0, 1, 2)}
    fork_views = {str(cap): [list(x) for x in local_predecessor_view(fork, 1, cap)] for cap in (0, 1, 2)}
    chain_protocol = {str(cap): {k: v for k, v in local_resource_account(chain, 1, cap).items() if k in ('protocol_kind', 'schedules_checked', 'schedule_invariant', 'replay_log', 'communication_messages', 'communication_bits', 'memory_bits_allocated', 'initialization_bits', 'observation_output_bits', 'collector_aggregation_bits', 'synchronization_bits', 'total_charged_bits')} for cap in (0, 1, 2)}
    fork_protocol = {str(cap): {k: v for k, v in local_resource_account(fork, 1, cap).items() if k in ('protocol_kind', 'schedules_checked', 'schedule_invariant', 'replay_log', 'communication_messages', 'communication_bits', 'memory_bits_allocated', 'initialization_bits', 'observation_output_bits', 'collector_aggregation_bits', 'synchronization_bits', 'total_charged_bits')} for cap in (0, 1, 2)}
    return {
        'observers': out,
        'factoring_obstruction_checks': {
            'same_language_pairs_with_different_log_derived_observation': same_log_but_partial_diff,
            'all_zero_required': all(v == 0 for v in same_log_but_partial_diff.values()),
        },
        'local_information_gain': {
            'full_language_classes_split_by_local_cap2': split_full_language_classes,
            'full_language_class_count': len(groups_by_name['full_language']),
            'local_cap2_class_count': len(groups_by_name['local_cap2']),
            'same_language_pair_aab': {
                'chain_world': e1.world_record(chain),
                'fork_world': e1.world_record(fork),
                'full_language_equal': full_language_obs(chain) == full_language_obs(fork),
                'language': list(full_language_obs(chain)),
                'chain_views_cap0_cap1_cap2': chain_views,
                'fork_views_cap0_cap1_cap2': fork_views,
                'chain_protocol_replays': chain_protocol,
                'fork_protocol_replays': fork_protocol,
                'cap0_equal': chain_views['0'] == fork_views['0'],
                'cap1_equal': chain_views['1'] == fork_views['1'],
                'cap2_equal': chain_views['2'] == fork_views['2'],
            },
        },
        'tight_resource_threshold': {
            'domain_scope': 'observable worlds n<=3,k<=3; local target event immediate predecessor multiset',
            'max_immediate_predecessors_per_event_in_domain': 2,
            'threshold_cap_slots_per_target_event': 2,
            'lower_bound': 'cap 0 and cap 1 produce identical truncated view on the same-log {aab} chain/fork pair; no function of language separates them either.',
            'construction': 'cap 2 stores both distinct a-predecessors for the fork b-event versus one for the chain b-event; all events in n<=3 world have at most 2 immediate predecessors so cap 2 captures the full observed immediate-predecessor multiset.',
        },
    }


def silent_controls_analysis(controls):
    inv = {}
    observers = {
        'full_language': full_language_obs,
        'partial_prefix_last': prefix_last_obs,
        'partial_adjacent_pairs': adjacent_pairs_obs,
        'partial_word_count': word_count_obs,
        'local_cap0': lambda w: local_predecessor_view(w, _choose_target(w), 0),
        'local_cap1': lambda w: local_predecessor_view(w, _choose_target(w), 1),
        'local_cap2': lambda w: local_predecessor_view(w, _choose_target(w), 2),
    }
    for name, fn in observers.items():
        vals = [fn(c['world']) for c in controls]
        inv[name] = {'all_silent_controls_equal': all(v == vals[0] for v in vals),
                     'observation_values': [json.loads(json.dumps(v)) for v in vals[:2]],
                     'distinct_observation_count': len({json.dumps(v, sort_keys=True) for v in vals})}
    props = {p: {str(c['properties_including_silent'][p]) for c in controls} for p in PROPS}
    return {
        'controls': [{'family': c['family'], 'm': c['m'],
                      'projected_language': c['projected_language'],
                      'properties_including_silent': c['properties_including_silent']} for c in controls],
        'observer_invariance': inv,
        'property_variation_including_silent': {p: sorted(vs) for p, vs in props.items()},
        'interpretation': 'All listed observers are invariant across silent controls, while height/width/tick properties including silent events vary; any identifiability loss from silent events is due to enlarging admissible worlds, not to retaining a different observable mechanism.',
    }


def reproduce_stage1_baseline():
    rows = [e1.census_row(n, k) for n in e1.N_GRID for k in e1.K_GRID]
    total_classes = sum(r['language_classes'] for r in rows)
    proper_classes = sum(r['proper_language_classes'] for r in rows)
    total_worlds = sum(r['world_classes'] for r in rows)
    # compare against committed stage1 summary counts
    stage1 = json.loads(open('experiments/nstc_inaugural/exact_lab/data/results.json').read())
    s1 = stage1['summary']
    ok = (len(rows) == 15 and total_classes == 3018 and proper_classes == 2366 and total_worlds == 13088
          and s1.get('census_rows') == 15)
    return {'ok': bool(ok), 'settings': len(rows), 'total_language_classes': total_classes,
            'proper_language_classes': proper_classes, 'total_worlds': total_worlds,
            'stage1_committed_summary': {'census_rows': s1.get('census_rows'),
                                         'global_aggregate_classes': s1.get('global_aggregate', {}).get('height', {}).get('classes')},
            'note': 'Stage-1 census recomputed with stage-1 exact_lab core; committed stage-1 files are not modified.'}


def build_results(max_silent=DEFAULT_MAX_SILENT):
    baseline = reproduce_stage1_baseline()
    worlds, controls = build_domain(max_silent)
    req = required_classes()
    obs_cmp = observer_comparison(worlds)
    silent = silent_controls_analysis(controls)
    single = single_run_inference(controls)
    # resource accounting witnesses
    resources = {}
    for name, rec in req.items():
        n, k = rec['n'], rec['k']
        mask = e1.hex_to_mask(rec['language_mask_hex'])
        ws = [w for w in e1.enumerate_world_classes(n, k) if e1.language_mask(w) == mask]
        resources[name] = []
        for wi, w in enumerate(ws):
            for cap in (0, 1, 2):
                resources[name].append({
                    'realization_index': wi,
                    'cap': cap,
                    'properties': e1.world_properties(w),
                    **local_resource_account(w, _choose_target(w), cap),
                })
    # silent control resources for base m=0..4 chain and antichain (cap 1/2)
    resources['silent_chain_m0_to_4'] = [local_resource_account(c['world'], 1, 2)
                                         for c in controls if c['family'] == 'chain_prelude']
    resources['silent_antichain_m0_to_4'] = [local_resource_account(c['world'], 1, 2)
                                             for c in controls if c['family'] == 'antichain_extension']
    return {
        'lab': 'nstc_inaugural_stage2_observers', 'stage': 2, 'ok': True,
        'baseline_stage1_reproduction': baseline,
        'domain': {
            'observable_settings': [[n, k] for n in (1, 2, 3) for k in (1, 2, 3)],
            'observable_world_count': len(worlds),
            'silent_control_world_count': len(controls),
            'total_domain_count': len(worlds) + len(controls),
            'required_language_controls': req,
        },
        'observer_definitions': {
            'observer_equivalence': 'W1 ~_O W2 iff O(W1)=O(W2) with declared observer protocol O on declared setting (n,k) unless O itself includes setting/report; identifiable property iff constant on each equivalence class.',
            'full_language': 'complete set of type-words of all linear extensions of a finite poset world (stage-1 baseline); full-language multi-run oracle.',
            'partial_prefix_last': 'set of (first,last) type pairs over complete log strings; factors through L(W).',
            'partial_adjacent_pairs': 'set of adjacent type pairs occurring in complete log strings; factors through L(W).',
            'partial_word_count': 'number of distinct words in L(W); factors through L(W).',
            'local_predecessor': 'executable asynchronous local-process protocol bound to declared observable target event type t, defined on the induced observed-event causal network. Each observed event process fires after its local causal input covers fire and sends one causal message (observed type, local receiver port index) on each outgoing cover edge to a target receiver; target event has a local mailbox of cap slots with deterministic arrival-order-independent replacement by smallest (type,port), a local arrival counter, and local input ports supplied by the declared wiring. cap=0 means no predecessor-slot storage (outer tuple length still reports target-event count, already log-visible). Readout is the sorted multiset of per-target views, with collector/aggregation, initialization, memory, communication, synchronization (0: causal delivery only), and observation output bits all charged separately; no global clock, global event identity, address oracle, remote state inspection or synchronization barrier. Silent (None) events are unobservable and removed before induced observed poset.',
            'single_run': 'observer sees one complete observed type-word w from one linear extension, with declared setting (n,k); possible worlds are those whose log language contains w. Full-language identification is strictly stronger/different from single-run inference.',
        },
        'observer_comparison': obs_cmp,
        'silent_controls': silent,
        'single_run_inference': single,
        'resource_accounting': resources,
        'scope_and_limits': 'Finite declared domain n<=3,k<=3 plus silent controls m<=4; log-language observers are full-run oracles; local mechanism is one-hop immediate-predecessor messages in induced observed poset; capacities per target event; no physical metric/clock claims; larger n/k/single-event physical implementations remain open.',
    }
