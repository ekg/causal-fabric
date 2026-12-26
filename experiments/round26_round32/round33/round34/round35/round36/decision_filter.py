"""Round-36 bounded-consistency decision filter.

This module implements ONLY the decision-consistency filter.  It uses the
Round-35 support-family / static / refined baseline and allowed local target
domains, but never calls complete realization search or consumes Round-35
outcome labels.
"""
from __future__ import annotations
from collections import Counter, deque
from itertools import combinations

from experiments.round26_round32.round33.round34.round35 import core as r35


def decision_space(RS, ctx, F0, F1):
    ready, allowed = r35.allowed_targets(RS, ctx, F0, F1)
    if allowed is None:
        return {'ok': False, 'reason': 'no_allowed_target'}
    keys = sorted(allowed)
    domains = {k: tuple(sorted(int(x) for x in allowed[k])) for k in keys}
    unused_slots = []
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                if ctx.step(i, X, a) == 0:
                    unused_slots.append((i, s, a))
    req = frozenset((q, s0, s1)
                    for q in range(RS.R)
                    for s0, X in enumerate(F0) if (X >> q) & 1
                    for s1, Y in enumerate(F1) if (Y >> q) & 1)
    return {'ok': True, 'keys': keys, 'domains': domains,
            'unused_slots': unused_slots, 'required_cells': req,
            'ready': {k: bool(v) for k, v in sorted(ready.items())}}


def compatible_overapprox(RS, F0, F1, domains, fixed):
    """Sound over-approximation of reachable cells compatible with fixed decisions."""
    if not ((F0[0] >> RS.q0) & 1) or not ((F1[0] >> RS.q0) & 1):
        return set(), set()
    seen = {(RS.q0, 0, 0)}
    dq = deque(seen)
    exercised = set()
    while dq:
        q, s0, s1 = dq.popleft()
        for a in range(RS.A):
            if not RS.en(q, a):
                continue
            q2 = RS.step[q][a]
            k0 = (0, s0, a); k1 = (1, s1, a)
            if k0 in domains:
                exercised.add(k0)
            if k1 in domains:
                exercised.add(k1)
            o0 = (fixed[k0],) if k0 in fixed else domains.get(k0, ())
            o1 = (fixed[k1],) if k1 in fixed else domains.get(k1, ())
            for t0 in o0:
                if not ((F0[t0] >> q2) & 1):
                    continue
                for t1 in o1:
                    if (F1[t1] >> q2) & 1:
                        cell = (q2, t0, t1)
                        if cell not in seen:
                            seen.add(cell); dq.append(cell)
    return seen, exercised


def assignment_viability(RS, F0, F1, req, domains, alpha):
    fixed = dict(alpha)
    seen, exercised = compatible_overapprox(RS, F0, F1, domains, fixed)
    if not req.issubset(seen):
        return {'ok': False, 'reason': 'required_box_unreachable',
                'missing_cells': sorted([list(x) for x in (req - seen)]),
                'reachable_cells': len(seen),
                'exercised_decisions': sorted([list(x) for x in exercised]),
                'unused_decisions': sorted([list(k) for k in domains if k not in exercised])}
    for q, s0, s1 in sorted(req):
        for a in range(RS.A):
            if not RS.en(q, a):
                continue
            q2 = RS.step[q][a]
            k0 = (0, s0, a); k1 = (1, s1, a)
            o0 = (fixed[k0],) if k0 in fixed else domains.get(k0, ())
            o1 = (fixed[k1],) if k1 in fixed else domains.get(k1, ())
            found = False
            for t0 in o0:
                if not ((F0[t0] >> q2) & 1):
                    continue
                for t1 in o1:
                    if (F1[t1] >> q2) & 1:
                        found = True; break
                if found:
                    break
            if not found:
                return {'ok': False, 'reason': 'no_compatible_transition',
                        'cell': [q, s0, s1], 'action': a,
                        'exercised_decisions': sorted([list(x) for x in exercised]),
                        'unused_decisions': sorted([list(k) for k in domains if k not in exercised])}
    return {'ok': True, 'reason': 'ok', 'reachable_cells': len(seen),
            'exercised_decisions': sorted([list(x) for x in exercised]),
            'unused_decisions': sorted([list(k) for k in domains if k not in exercised])}


def _insert(alpha, key, value):
    return tuple(sorted(alpha + ((key, int(value)),)))


def _json_alpha(alpha):
    return [[[int(x) for x in k], int(v)] for k, v in alpha]


def width_filter(RS, ctx, F0, F1, width, full_trace=False):
    """Evaluate bounded-consistency filter of width 0, 1 or 2 on a layout."""
    if width == 0:
        r = r35.refined_filter(RS, ctx, F0, F1)
        return {'width': 0, 'passed': bool(r['passed']),
                'reason': r.get('reason', 'ok' if r['passed'] else 'failed'),
                'refined_pass': bool(r['passed'])}
    base = r35.refined_filter(RS, ctx, F0, F1)
    ds = decision_space(RS, ctx, F0, F1)
    if not ds.get('ok'):
        return {'width': width, 'passed': False, 'reason': 'no_decision_space'}
    keys = ds['keys']; domains = ds['domains']; req = ds['required_cells']
    unused_slots = ds['unused_slots']
    # Empty-decision conditional/unused accounting
    _, exercised_empty = compatible_overapprox(RS, F0, F1, domains, {})
    unused_empty = [k for k in keys if k not in exercised_empty]
    base_info = {'width0_refined_passed': bool(base['passed']),
                 'width0_reason': base.get('reason', 'ok' if base['passed'] else 'failed'),
                 'decision_count': len(keys), 'unused_local_transition_slot_count': len(unused_slots),
                 'unused_local_transition_slots': [list(x) for x in unused_slots],
                 'required_cell_count': len(req), 'required_cells': [list(x) for x in sorted(req)],
                 'exercised_decisions_empty': [list(x) for x in sorted(exercised_empty)],
                 'unused_decisions_empty': [list(x) for x in sorted(unused_empty)]}
    if not base['passed']:
        return {'width': width, 'passed': False, 'reason': 'width0_filter_failed',
                'decision_keys': [list(k) for k in keys],
                'domains': {str(list(k)): list(v) for k, v in domains.items()},
                'detail': base_info}
    # Enumerate all partial assignments of size <= width over D.
    cand = {(): None}
    for k in keys:
        for v in domains[k]:
            cand[((k, int(v)),)] = None
    if width >= 2:
        for a, b in combinations(keys, 2):
            for va in domains[a]:
                for vb in domains[b]:
                    cand[tuple(sorted(((a, int(va)), (b, int(vb)))))] = None
    if width >= 3:
        for trip in combinations(keys, 3):
            for va in domains[trip[0]]:
                for vb in domains[trip[1]]:
                    for vc in domains[trip[2]]:
                        cand[tuple(sorted(((trip[0], int(va)),
                                           (trip[1], int(vb)),
                                           (trip[2], int(vc)))))] = None
    evaluates = {}
    init_viable_by_size = Counter()
    init_nonviable_by_reason = Counter()
    init_nonviable_by_size = Counter()
    init_nonviable_samples = {}
    for alpha in cand:
        ev = assignment_viability(RS, F0, F1, req, domains, alpha)
        evaluates[alpha] = ev
        if ev['ok']:
            init_viable_by_size[len(alpha)] += 1
        else:
            init_nonviable_by_size[len(alpha)] += 1
            init_nonviable_by_reason[ev['reason']] += 1
            if ev['reason'] not in init_nonviable_samples:
                init_nonviable_samples[ev['reason']] = {
                    'assignment': _json_alpha(alpha), 'detail': ev}
    S = {a for a in cand if evaluates[a]['ok']}
    initial_survivors_by_size = {str(k): v for k, v in sorted(Counter(len(a) for a in S).items())}
    iterations = []
    eliminated_reasons_rounds = Counter()
    eliminated_sizes_rounds = Counter()
    while True:
        removed = {}
        for alpha in sorted(S):
            reason = None; detail = None
            for i in range(len(alpha)):
                beta = alpha[:i] + alpha[i + 1:]
                if beta not in S:
                    reason = 'subassignment'; detail = _json_alpha(beta); break
            if reason is None and len(alpha) < width:
                assigned = {k for k, v in alpha}
                for d in keys:
                    if d in assigned:
                        continue
                    if not any(_insert(alpha, d, v) in S for v in domains[d]):
                        reason = 'no_extension'; detail = {'decision': list(d),
                                                           'domain': list(domains[d])}
                        break
            if reason is not None:
                removed[alpha] = {'reason': reason, 'detail': detail}
        if not removed:
            break
        for alpha, info in removed.items():
            S.remove(alpha)
            eliminated_reasons_rounds[info['reason']] += 1
            eliminated_sizes_rounds[len(alpha)] += 1
        iterations.append({
            'round': len(iterations) + 1,
            'eliminated_count': len(removed),
            'eliminated_by_reason': dict(sorted(Counter(v['reason'] for v in removed.values()).items())),
            'eliminated_by_size': dict(sorted(Counter(len(a) for a in removed).items())),
            'survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
            'empty_alive': () in S,
        })
        if not S:
            break
    survivors_by_size = Counter(len(a) for a in S)
    passed = () in S
    result = {
        'width': width, 'passed': bool(passed),
        'reason': 'empty_assignment_survived' if passed else 'empty_assignment_eliminated',
        'detail': base_info,
        'candidate_count': len(cand),
        'candidate_by_size': dict(sorted(Counter(len(a) for a in cand).items())),
        'initial_viable_by_size': dict(sorted(init_viable_by_size.items())),
        'initial_survivors_by_size': initial_survivors_by_size,
        'initial_nonviable_count': sum(init_nonviable_by_size.values()),
        'initial_nonviable_by_size': dict(sorted(init_nonviable_by_size.items())),
        'initial_nonviable_by_reason': dict(sorted(init_nonviable_by_reason.items())),
        'iterations': iterations,
        'elimination_round_count': len(iterations),
        'fixed_point_checks': len(iterations) + 1,
        'eliminated_by_subassignment': eliminated_reasons_rounds.get('subassignment', 0),
        'eliminated_no_extension': eliminated_reasons_rounds.get('no_extension', 0),
        'eliminated_by_rounds_reason': dict(sorted(eliminated_reasons_rounds.items())),
        'eliminated_by_rounds_size': dict(sorted(eliminated_sizes_rounds.items())),
        'final_survivors_by_size': dict(sorted(survivors_by_size.items())),
        'final_survivor_count': len(S),
        'empty_survivor': bool(passed),
        'decision_keys': [list(k) for k in keys],
        'domains': {str(list(k)): list(v) for k, v in domains.items()},
        'empty_fixed_point_closed': bool(passed),
    }
    if full_trace:
        result['final_surviving_assignments'] = [_json_alpha(a) for a in sorted(S)]
        result['initial_nonviable_samples'] = init_nonviable_samples
        # record full pruning rounds for replay on minimal examples
        result['full_elimination_rounds'] = []
        # recompute per-round eliminated assignment details for trace
        # (small only for full_trace calls)
        S2 = {a for a in cand if evaluates[a]['ok']}
        for rnd in range(1, len(iterations) + 1):
            rr = {'round': rnd, 'eliminated': []}
            S_prev = set(S2)
            for alpha in sorted(S_prev):
                reason = None; detail = None
                for i in range(len(alpha)):
                    beta = alpha[:i] + alpha[i + 1:]
                    if beta not in S_prev:
                        reason = 'subassignment'; detail = _json_alpha(beta); break
                if reason is None and len(alpha) < width:
                    assigned = {k for k, v in alpha}
                    for d in keys:
                        if d in assigned: continue
                        if not any(_insert(alpha, d, v) in S_prev for v in domains[d]):
                            reason = 'no_extension'; detail = {'decision': list(d), 'domain': list(domains[d])}
                            break
                if reason:
                    rr['eliminated'].append({'assignment': _json_alpha(alpha),
                                             'reason': reason, 'detail': detail})
                    S2.remove(alpha)
            result['full_elimination_rounds'].append(rr)
    return result
