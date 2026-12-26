"""Deterministic bounded duplicate-support search for Round 30.

This is an exploration/finite-evidence module, not a proof of universal
duplicate-support elimination.  It exhaustively enumerates all reachable raw
availability models with k=2, A=2, residual state count R=2, all nonempty
participant-set patterns, total disabled stuttering and all 16 binary output
patterns; deduplicates their quotient residual specifications; and compares
multiset-support feasibility with distinct-support feasibility over the
Round-29 2^R cutoff profiles.  A profile is a counterexample iff it is feasible
with multiset supports and no distinct-support feasible profile q <= p exists.
"""
from __future__ import annotations
from collections import deque
from itertools import product, combinations
from experiments.round26_round28.core import spec_from_model
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import (
    build_context, local_family_options, joint_profile_feasible, _weight_profiles,
)


def _all_part_patterns(k, A):
    subs = [frozenset(s) for r in range(1, k + 1) for s in combinations(range(k), r)]
    return list(product(subs, repeat=A))


def _raw_reachable(step, q0, R, A):
    seen = {q0}; dq = deque([q0])
    while dq:
        q = dq.popleft()
        for a in range(A):
            t = step[q][a]
            if t not in seen:
                seen.add(t); dq.append(t)
    return len(seen) == R


def enumerate_r2_all_specs():
    """All quotient-unique residual specs from reachable raw R=2,A=2,k=2 models."""
    seen = {}; rss = []
    out_patterns = list(product(product([0, 1], repeat=2), repeat=2))
    for parts in _all_part_patterns(2, 2):
        for codes in product(range(3), repeat=4):
            step = []; masks = []
            for q in range(2):
                row = []; m = 0
                for a in range(2):
                    d = codes[q * 2 + a]
                    if d == 2:
                        row.append(q)
                    else:
                        row.append(d); m |= 1 << a
                step.append(tuple(row)); masks.append(m)
            step = tuple(step)
            if not _raw_reachable(step, 0, 2, 2):
                continue
            for outputs in out_patterns:
                S = spec_from_model(2, 2, 0, step, [(outputs[q], masks[q]) for q in range(2)])
                RS = from_availability_spec(2, parts, S)
                key = (RS.k, RS.R, RS.A, RS.parts, RS.q0, RS.step, RS.masks, RS.outputs)
                if key not in seen:
                    seen[key] = RS; rss.append(RS)
    return rss


def _distinct_feasible(ctx, p):
    return (all(local_family_options(ctx, i, p[i], distinct_only=True) for i in range(ctx.RS.k)) and
            bool(joint_profile_feasible(ctx, p, distinct_only=True).get('feasible')))


def _has_dup_assign(opts, n):
    return any(len(set(assign)) < n for assign, _ in opts)


def check_spec_for_essential_duplicate(RS):
    """Return (status, info). status='found' yields a Pareto-essential duplicate
    profile; 'cap' means a layout cap intervened; 'ok' means no counterexample
    in the full 2^R cutoff box."""
    ctx = build_context(RS); k = RS.k; B = 2 ** RS.R
    distinct_profiles = []
    info = {'profiles_checked': 0, 'multiset_only': 0, 'layers': 0, 'duplicate_local_option_spec': False}
    for total in range(k, k * B + 1):
        layer = list(_weight_profiles(k, total, B))
        all_covered = True; info['layers'] += 1
        for p in layer:
            p = tuple(p)
            if any(all(q[i] <= p[i] for i in range(k)) for q in distinct_profiles):
                continue
            all_covered = False; info['profiles_checked'] += 1
            opt_d = [local_family_options(ctx, i, p[i], distinct_only=True) for i in range(k)]
            if all(opt_d):
                rd = joint_profile_feasible(ctx, p, distinct_only=True)
                if rd.get('reason') == 'layout_cap_reached':
                    return 'cap', {'profile': list(p), 'mode': 'distinct', 'info': info}
                if rd.get('feasible'):
                    distinct_profiles.append(p)
                    continue
            opt_m = [local_family_options(ctx, i, p[i], distinct_only=False) for i in range(k)]
            if not all(opt_m):
                continue
            if any(_has_dup_assign(opt_m[i], p[i]) for i in range(k)):
                info['duplicate_local_option_spec'] = True
            rm = joint_profile_feasible(ctx, p, distinct_only=False)
            if rm.get('reason') == 'layout_cap_reached':
                return 'cap', {'profile': list(p), 'mode': 'multiset', 'info': info}
            if rm.get('feasible'):
                info['multiset_only'] += 1
                dom = None
                for q in product(*[range(1, p[i] + 1) for i in range(k)]):
                    q = tuple(q)
                    if q != p and _distinct_feasible(ctx, q):
                        dom = q; break
                if dom is None:
                    return 'found', {'profile': list(p), 'info': info,
                                     'witness': rm.get('witness')}
                distinct_profiles.append(tuple(dom))
        if all_covered and layer:
            break
    return 'ok', info


def bounded_r2_search():
    specs = enumerate_r2_all_specs()
    statuses = {'ok': 0, 'found': 0, 'cap': 0}
    found = []; caps = []
    profiles_checked = 0
    multiset_only = 0
    dup_local_specs = 0
    for RS in specs:
        status, info = check_spec_for_essential_duplicate(RS)
        statuses[status] += 1
        inf = info.get('info', info) if isinstance(info, dict) else {}
        profiles_checked += inf.get('profiles_checked', 0)
        multiset_only += inf.get('multiset_only', 0)
        if inf.get('duplicate_local_option_spec'):
            dup_local_specs += 1
        if status == 'found':
            found.append({'R': RS.R, 'A': RS.A, 'parts': [sorted(p) for p in RS.parts],
                          'q0': RS.q0, 'step': [list(r) for r in RS.step],
                          'masks': list(RS.masks), 'outputs': [list(o) for o in RS.outputs],
                          'info': info})
        elif status == 'cap':
            caps.append({'R': RS.R, 'A': RS.A, 'info': info})
    return {
        'domain': 'k=2,A=2,raw_R=2,all nonempty participant patterns,all 16 binary output patterns,reachable models,quotient-dedup',
        'unique_quotient_specs': len(specs),
        'quotient_R_counts': {str(r): sum(1 for RS in specs if RS.R == r) for r in sorted({RS.R for RS in specs})},
        'profiles_checked': profiles_checked,
        'multiset_only_profiles_observed': multiset_only,
        'specs_with_duplicate_local_options': dup_local_specs,
        'status_counts': statuses,
        'counterexamples': found,
        'layout_caps': caps,
        'result': 'no_essential_duplicate_found' if statuses['found'] == 0 and statuses['cap'] == 0 else 'needs_review',
    }
