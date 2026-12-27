"""Round-37 arbitrary-width bounded-consistency filter.

Pure filtering: uses only Round-36 decision-space / compatibility helpers,
static/refined baseline and the finite fixed-point elimination rules.  No
complete realization search or outcome-label tokens appear in this module.
"""
from __future__ import annotations
from collections import Counter

from experiments.round26_round32.round33.round34.round35 import core as r35
from experiments.round26_round32.round33.round34.round35.round36 import decision_filter as df


def all_candidates(keys, domains, width):
    out = []

    def rec(start, cur):
        out.append(tuple(cur))
        if len(cur) >= width:
            return
        for idx in range(start, len(keys)):
            key = keys[idx]
            for v in domains[key]:
                cur.append((key, int(v)))
                rec(idx + 1, cur)
                cur.pop()

    rec(0, [])
    return out


def _json_alpha(alpha):
    return [[[int(x) for x in k], int(v)] for k, v in alpha]


def _parse_alpha(a):
    return tuple(sorted(((tuple(int(x) for x in k), int(v)) for k, v in a)))


def _insert(alpha, key, value):
    return tuple(sorted(alpha + ((key, int(value)),)))


def _alpha_key(alpha):
    return tuple(sorted(alpha))


def width_filter(RS, ctx, F0, F1, width, full_trace=False, viability_cache=None):
    """Evaluate the arbitrary-width consistency filter.

    width=0 is the preserved Round-35 refined filter.  For width>=1, all
    partial assignments of size <= min(width, |D|) are enumerated; viability
    is cached across calls if viability_cache is supplied.  Elimination uses
    the exact Round-36 rules: non-viability, eliminated subassignment, or no
    surviving extension for an unassigned decision (only while size < width).
    """
    if width == 0:
        r = r35.refined_filter(RS, ctx, F0, F1)
        return {'width': 0, 'effective_width': 0, 'passed': bool(r['passed']),
                'reason': r.get('reason', 'ok' if r['passed'] else 'failed'),
                'refined_pass': bool(r['passed'])}
    base = r35.refined_filter(RS, ctx, F0, F1)
    ds = df.decision_space(RS, ctx, F0, F1)
    if not ds.get('ok'):
        return {'width': width, 'passed': False, 'reason': 'no_decision_space'}
    keys = ds['keys']; domains = ds['domains']; req = ds['required_cells']
    unused_slots = ds['unused_slots']
    _, exercised_empty = df.compatible_overapprox(RS, F0, F1, domains, {})
    detail = {
        'width0_refined_passed': bool(base['passed']),
        'width0_reason': base.get('reason', 'ok' if base['passed'] else 'failed'),
        'decision_count': len(keys),
        'unused_local_transition_slot_count': len(unused_slots),
        'unused_local_transition_slots': [list(x) for x in unused_slots],
        'required_cell_count': len(req),
        'required_cells': [list(x) for x in sorted(req)],
        'decision_keys': [list(k) for k in keys],
        'domains': {str(list(k)): list(v) for k, v in domains.items()},
        'exercised_decisions_empty': [list(k) for k in sorted(exercised_empty)],
        'unused_decisions_empty': [list(k) for k in keys if k not in exercised_empty],
        'full_width': len(keys),
        'domain_product_size': 1,
    }
    prod = 1
    for k in keys:
        prod *= (1 + len(domains[k]))
    detail['domain_product_size'] = prod
    if not base['passed']:
        return {'width': width, 'effective_width': min(width, len(keys)),
                'passed': False, 'reason': 'width0_filter_failed', 'detail': detail}
    eff_width = min(width, len(keys))
    if viability_cache is None:
        viability_cache = {}
    cand = all_candidates(keys, domains, eff_width)
    initial_viable = Counter(); initial_nonviable_size = Counter(); initial_nonviable_reason = Counter()
    for alpha in cand:
        if alpha not in viability_cache:
            ev = df.assignment_viability(RS, F0, F1, req, domains, alpha)
            viability_cache[alpha] = ev
        ev = viability_cache[alpha]
        if ev['ok']:
            initial_viable[len(alpha)] += 1
        else:
            initial_nonviable_size[len(alpha)] += 1
            initial_nonviable_reason[ev['reason']] += 1
    S = {a for a in cand if viability_cache[a]['ok']}
    initial_survivors_by_size = Counter(len(a) for a in S)
    iterations = []
    full_elimination_rounds = []
    elim_reason = Counter(); elim_size = Counter()
    while True:
        removed = {}
        for alpha in sorted(S):
            reason = None; det = None
            for i in range(len(alpha)):
                beta = alpha[:i] + alpha[i + 1:]
                if beta not in S:
                    reason = 'subassignment'; det = _json_alpha(beta); break
            if reason is None and len(alpha) < eff_width:
                assigned = {k for k, v in alpha}
                for d in keys:
                    if d in assigned:
                        continue
                    if not any(_insert(alpha, d, v) in S for v in domains[d]):
                        reason = 'no_extension'
                        det = {'decision': list(d), 'domain': list(domains[d])}
                        break
            if reason:
                removed[alpha] = (reason, det)
        if not removed:
            break
        for alpha, (reason, det) in removed.items():
            S.remove(alpha)
            elim_reason[reason] += 1
            elim_size[len(alpha)] += 1
        iterations.append({
            'round': len(iterations) + 1,
            'eliminated_count': len(removed),
            'eliminated_by_reason': dict(sorted(Counter(r for r, _ in removed.values()).items())),
            'eliminated_by_size': dict(sorted(Counter(len(a) for a in removed).items())),
            'survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
            'empty_alive': () in S,
        })
        if full_trace:
            full_elimination_rounds.append({
                'round': len(iterations),
                'eliminated': [{'assignment': _json_alpha(a), 'reason': reason, 'detail': det}
                               for a, (reason, det) in sorted(removed.items())],
            })
        if not S:
            break
    passed = () in S
    out = {
        'width': width, 'effective_width': eff_width,
        'passed': bool(passed),
        'reason': 'empty_assignment_survived' if passed else 'empty_assignment_eliminated',
        'detail': detail,
        'candidate_count': len(cand),
        'candidate_by_size': dict(sorted(Counter(len(a) for a in cand).items())),
        'initial_viable_by_size': dict(sorted(initial_viable.items())),
        'initial_survivors_by_size': dict(sorted(initial_survivors_by_size.items())),
        'initial_nonviable_count': sum(initial_nonviable_size.values()),
        'initial_nonviable_by_size': dict(sorted(initial_nonviable_size.items())),
        'initial_nonviable_by_reason': dict(sorted(initial_nonviable_reason.items())),
        'iterations': iterations,
        'elimination_round_count': len(iterations),
        'fixed_point_checks': len(iterations) + 1,
        'eliminated_by_rounds_reason': dict(sorted(elim_reason.items())),
        'eliminated_by_rounds_size': dict(sorted(elim_size.items())),
        'final_survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
        'final_survivor_count': len(S),
        'empty_survivor': bool(passed),
        'viability_checks_cached': len(viability_cache),
    }
    if full_trace:
        out['_candidate_cache'] = cand
        out['final_surviving_assignments'] = [_json_alpha(a) for a in sorted(S)]
        out['full_elimination_rounds'] = full_elimination_rounds
        # Minimal non-viable assignments (inclusion-minimal under immediate deletion)
        nonviable = {a for a in cand if not viability_cache[a]['ok']}
        minimal = []
        for a in sorted(nonviable):
            if all(a[:i] + a[i + 1:] not in nonviable for i in range(len(a))):
                ev = viability_cache[a]
                entry = {'assignment': _json_alpha(a), 'reason': ev.get('reason')}
                if ev.get('reason') == 'required_box_unreachable':
                    entry['missing_cells'] = ev.get('missing_cells', [])
                elif ev.get('reason') == 'no_compatible_transition':
                    entry['cell'] = ev.get('cell'); entry['action'] = ev.get('action')
                minimal.append(entry)
        out['minimal_nonviable_assignments'] = minimal
        if not passed:
            out['rejection_certificate'] = build_rejection_certificate(
                out, viability_cache, domains)
    return out


def _build_tree(res, viability_cache, domains):
    initial_bad = {}
    # Recompute candidate set from final trace? rebuild from full_elimination_rounds + survivors + eliminated
    eliminated_events = {}
    for rnd in res.get('full_elimination_rounds', []):
        for ev in rnd['eliminated']:
            alpha = _parse_alpha(ev['assignment'])
            eliminated_events[alpha] = (rnd['round'], ev['reason'], ev['detail'])
    # Recover all candidates via survivors, eliminated events, and minimal/bad viability cache entries
    keys = [tuple(k) for k in res['detail']['decision_keys']]
    # viability_cache may include assignments from larger widths; restrict to assignments over these keys
    keyset = set(keys)
    all_candidates_set = set(res.get('_candidate_cache', []))
    if not all_candidates_set:
        # reconstruct candidate universe from trace + survivors + minimal + viability cache keys within decision keys
        all_candidates_set = set(eliminated_events) | {() if res['empty_survivor'] else ()}
        for a in res.get('final_surviving_assignments', []):
            all_candidates_set.add(_parse_alpha(a))
        for a, ev in viability_cache.items():
            if all(tuple(k) in keyset for k, v in a):
                if len(a) <= res['effective_width']:
                    all_candidates_set.add(a)
    for a in all_candidates_set:
        if not viability_cache[a]['ok']:
            initial_bad[a] = viability_cache[a]
    nodes = {}
    active = set()

    def build(alpha):
        key = str(_json_alpha(alpha))
        if key in nodes:
            return key
        if key in active:
            nodes[key] = {'assignment': _json_alpha(alpha), 'kind': 'cycle', 'children': []}
            return key
        active.add(key)
        if alpha in initial_bad:
            ev = initial_bad[alpha]
            node = {'assignment': _json_alpha(alpha), 'kind': 'initial_nonviable',
                    'reason': ev.get('reason'), 'children': []}
            if ev.get('reason') == 'required_box_unreachable':
                node['missing_cells'] = ev.get('missing_cells', [])
            elif ev.get('reason') == 'no_compatible_transition':
                node['cell'] = ev.get('cell'); node['action'] = ev.get('action')
        else:
            rnd, reason, det = eliminated_events[alpha]
            node = {'assignment': _json_alpha(alpha), 'kind': 'pruned',
                    'round': rnd, 'reason': reason, 'detail': det, 'children': []}
            if reason == 'subassignment':
                beta = _parse_alpha(det)
                node['children'] = [build(beta)]
            elif reason == 'no_extension':
                d = tuple(det['decision'])
                node['children'] = [build(_insert(alpha, d, v)) for v in det['domain']]
        nodes[key] = node
        active.discard(key)
        return key

    root = build(())
    # Compute leaf missing cells union and depth
    def walk(key, depth, seen):
        seen.add(key)
        node = nodes[key]
        maxd = depth
        for ch in node.get('children', []):
            y = walk(ch, depth + 1, seen)
            if y > maxd:
                maxd = y
        return maxd

    visited = set()
    maxdepth = walk(root, 0, visited)
    missing_union = set()
    for node in nodes.values():
        if node.get('kind') == 'initial_nonviable' and node.get('reason') == 'required_box_unreachable':
            for cell in node.get('missing_cells', []):
                missing_union.add(tuple(cell))
    return {'root': root, 'nodes': nodes, 'node_count': len(nodes),
            'max_depth': maxdepth, 'empty_eliminated': True,
            'reachable_node_count': len(visited),
            'unreachable_required_cells_union': [list(x) for x in sorted(missing_union)]}


def build_rejection_certificate(res, viability_cache, domains):
    return _build_tree(res, viability_cache, domains)
