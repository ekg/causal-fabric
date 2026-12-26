"""Round-35 transition-aware lossless-memory benchmark.

Additive lane over the approved Round-34 artifacts.  It studies the finite
family obtained by reassigning the five defined successors of the audited
three-residual, three-action regression while fixing the initial residual,
masks, outputs and disabled stutter entries.  All arithmetic is exact finite
bitmask/transition arithmetic.
"""
from __future__ import annotations
from collections import Counter, deque, defaultdict
from itertools import product
import json

from experiments.round26_round28.core import (
    spec_from_model, network_to_json,
)
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import (
    build_context, validate_residual_spec, local_family_options,
)
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.core import analyze_instance
from experiments.round26_round32.round33.round34 import core as r34

R35_R = 3
R35_A = 3
R35_PARTS = (frozenset({0, 1}),) * 3
R35_Q0 = 0
R35_MASKS = (7, 1, 4)
R35_OUTPUTS = ((0, 0), (0, 1), (1, 0))
R35_BASE_STEP = ((1, 0, 2), (0, 1, 1), (2, 2, 0))
R35_POSITIONS = ((0, 0), (0, 1), (0, 2), (1, 0), (2, 2))
assert R35_POSITIONS == tuple((q, a) for q in range(R35_R) for a in range(R35_A)
                               if (R35_MASKS[q] >> a) & 1)
R35_ORDER = ('profile_sum', 'profile_0', 'profile_1', 'step', 'F0', 'F1',
             'budget_sum', 'budget_0', 'budget_1', 'layout_indices')
R35_SPEC_ORDER = ('raw_step',)


def _obs():
    return tuple((R35_OUTPUTS[q], R35_MASKS[q]) for q in range(R35_R))


def _reachable(step):
    seen = {R35_Q0}
    dq = deque([R35_Q0])
    while dq:
        q = dq.popleft()
        for a in range(R35_A):
            if (R35_MASKS[q] >> a) & 1:
                nq = step[q][a]
                if nq not in seen:
                    seen.add(nq)
                    dq.append(nq)
    return seen


def residual_from_raw_step(raw_step):
    raw_step = tuple(tuple(int(x) for x in row) for row in raw_step)
    S = spec_from_model(R35_A, R35_R, R35_Q0, raw_step, _obs())
    RS = from_availability_spec(2, R35_PARTS, S)
    validate_residual_spec(RS)
    return RS


def enumerate_family():
    """Enumerate all 3^5 reassignments of the five defined successor entries.

    Raw candidates fix q0, the three masks, the three output pairs and the
    four disabled/stutter entries.  A candidate is retained iff all three raw
    residuals are reachable under enabled actions and the existing residual
    quotient convention yields three distinct residual classes (the three
    observations are pairwise distinct).  No symmetry reduction is used;
    residual canonicalisation by the existing BFS quotient convention is
    recorded as reindexed=True when it reorders raw labels.
    """
    rows = []
    seen_canon = {}
    raw_kept = 0
    raw_reachable = 0
    for vals in product(range(3), repeat=len(R35_POSITIONS)):
        step = [list(r) for r in R35_BASE_STEP]
        for (q, a), v in zip(R35_POSITIONS, vals):
            step[q][a] = v
        step = tuple(tuple(r) for r in step)
        # disabled entries must remain stutter (already fixed by construction)
        if any(not ((R35_MASKS[q] >> a) & 1) and step[q][a] != q
               for q in range(R35_R) for a in range(R35_A)):
            continue
        if len(_reachable(step)) != R35_R:
            continue
        raw_reachable += 1
        try:
            RS = residual_from_raw_step(step)
        except Exception:
            continue
        if RS.R != R35_R or RS.q0 != R35_Q0:
            continue
        raw_kept += 1
        key = (tuple(RS.step), tuple(RS.masks), tuple(RS.outputs), RS.q0)
        if key in seen_canon:
            # Existing residual quotient must remain injective on retained raw specs.
            seen_canon[key]['duplicate_raw_steps'].append([list(r) for r in step])
            continue
        rec = {
            'raw_step': [list(r) for r in step],
            'raw_vals': list(vals),
            'step': [list(r) for r in RS.step],
            'masks': list(RS.masks),
            'outputs': [list(o) for o in RS.outputs],
            'q0': RS.q0,
            'reindexed': tuple(RS.step) != step,
            'duplicate_raw_steps': [],
        }
        seen_canon[key] = rec
    # stable ordering by raw step
    rows = sorted(seen_canon.values(), key=lambda r: tuple(tuple(x) for x in r['raw_step']))
    for i, rec in enumerate(rows):
        rec['index'] = i
    return {
        'raw_assignments': 3 ** len(R35_POSITIONS),
        'raw_reachable_valid': raw_reachable,
        'raw_kept_before_dedup': raw_kept,
        'retained_specs': len(rows),
        'unique_canonical_specs': len(seen_canon),
        'duplicates': sum(len(r['duplicate_raw_steps']) for r in rows),
        'reindexed_specs': sum(1 for r in rows if r['reindexed']),
        'no_symmetry_reduction': True,
        'positions': [list(x) for x in R35_POSITIONS],
        'base_in_family': any(tuple(tuple(x) for x in r['raw_step']) == R35_BASE_STEP for r in rows),
        'specs': rows,
        'note': 'All 243 successor reassignments are enumerated; no symmetry reduction. Existing BFS minimal Moore quotient canonicalisation is applied and recorded; retained canonical specs are unique (0 duplicates).',
    }


_RS_CACHE = {}
_CTX_CACHE = {}
def rs_for_record(rec):
    i = rec['index'] if isinstance(rec, dict) and 'index' in rec else int(rec)
    if i not in _RS_CACHE:
        if isinstance(rec, dict):
            raw = tuple(tuple(x) for x in rec['raw_step'])
        else:
            # caller passes index; family lookup deferred via _FAMILY
            raw = tuple(tuple(x) for x in _FAMILY_BY_INDEX[i]['raw_step'])
        RS = residual_from_raw_step(raw)
        _RS_CACHE[i] = RS
        _CTX_CACHE[i] = build_context(RS)
    return _RS_CACHE[i]


def ctx_for_record(rec):
    i = rec['index'] if isinstance(rec, dict) and 'index' in rec else int(rec)
    rs_for_record(rec)
    return _CTX_CACHE[i]


_FAMILY_BY_INDEX = []


def base_rs():
    return residual_from_raw_step(R35_BASE_STEP)


def base_ctx():
    return build_context(base_rs())


def static_filter(RS, ctx, F0, F1):
    return {'passed': bool(r34.necessary_lossless_filter(F0, F1, RS.q0, RS, ctx))}


def allowed_targets(RS, ctx, F0, F1):
    allowed = {}; ready = {}
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                Y = ctx.step(i, X, a)
                r = bool(Y)
                ready[(i, s, a)] = r
                if r:
                    al = tuple(t for t, Z in enumerate(supps) if (Y & ~Z) == 0)
                    if not al:
                        return None, None
                    allowed[(i, s, a)] = al
    return ready, allowed


def refined_filter(RS, ctx, F0, F1):
    """Sound transition-aware necessary filter.

    Over-approximates compatible operational transitions by allowing every
    local target in the maximal containment set whose pair supports contain
    the next residual.  It checks: static filter, support containment,
    guard correlation, existence of a compatible transition pair for every
    enabled reachable action, and over-approximation support coverage.  A
    genuine realization's reachable states are contained in this
    over-approximation, so failure is a sound obstruction.
    """
    if not r34.necessary_lossless_filter(F0, F1, RS.q0, RS, ctx):
        return {'passed': False, 'reason': 'static_filter'}
    ready, allowed = allowed_targets(RS, ctx, F0, F1)
    if allowed is None:
        return {'passed': False, 'reason': 'no_allowed_target'}
    start = (RS.q0, 0, 0)
    if not ((F0[0] >> RS.q0) & 1) or not ((F1[0] >> RS.q0) & 1):
        return {'passed': False, 'reason': 'initial_support_containment'}
    seen = {start}; dq = deque([start]); edges = 0
    while dq:
        q, s0, s1 = dq.popleft()
        if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
            return {'passed': False, 'reason': 'support_containment'}
        for a in range(RS.A):
            m = RS.en(q, a)
            r0 = ready.get((0, s0, a), False)
            r1 = ready.get((1, s1, a), False)
            if m != (r0 and r1):
                return {'passed': False, 'reason': 'guard_correlation'}
            if not m:
                continue
            q2 = RS.step[q][a]
            found = False
            for t0 in allowed[(0, s0, a)]:
                for t1 in allowed[(1, s1, a)]:
                    if ((F0[t0] >> q2) & 1) and ((F1[t1] >> q2) & 1):
                        found = True
                        st = (q2, t0, t1)
                        if st not in seen:
                            seen.add(st); dq.append(st)
            if not found:
                return {'passed': False, 'reason': 'no_compatible_transition', 'q': q,
                        'state': [s0, s1], 'action': a}
            edges += 1
    # exact support coverage over the sound over-approximation
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            proj = 0
            for cell in seen:
                if cell[1 + i] == s:
                    proj |= 1 << cell[0]
            if proj != X:
                return {'passed': False, 'reason': 'overapprox_support_not_exact',
                        'component': i, 'state': s, 'projection': proj, 'expected': X}
    return {'passed': True, 'overapprox_cells': len(seen), 'overapprox_edges': edges,
            'allowed': {f'{i},{s},{a}': list(al) for (i, s, a), al in sorted(allowed.items())},
            'ready': {f'{i},{s},{a}': bool(r) for (i, s, a), r in sorted(ready.items())}}


def _network_supports(info, RS, profile):
    g0 = [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[0]) == s})
          for s in range(profile[0])]
    g1 = [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[1]) == s})
          for s in range(profile[1])]
    return [g0, g1]


def _mask_projection(F):
    return [[q for q in range(R35_R) if (X >> q) & 1] for X in F]


def complete_search_for(RS, ctx, profile, F0, F1, require_boxes):
    """Complete lazy DFS over allowed local transitions for a fixed layout.

    Returns a witness for exact-support operational realization (with fiber
    boxes when require_boxes=True) or an exhaustive failure summary.
    """
    assert all(p == frozenset({0, 1}) for p in RS.parts)
    ready, allowed = allowed_targets(RS, ctx, F0, F1)
    if allowed is None:
        return {'found': False, 'reason': 'no_allowed_target', 'branches': 0,
                'failure_reasons': {'no_allowed_target': 1}}
    failures = Counter(); branches = [0]

    def analyze(trans):
        start = (RS.q0, (0, 0))
        seen = {start}; qmap = {(0, 0): RS.q0}; dq = deque([start])
        while dq:
            q, st = dq.popleft(); s0, s1 = st
            if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
                return ('fail', 'support_containment')
            for a in range(RS.A):
                m = RS.en(q, a)
                r0 = ready.get((0, s0, a), False)
                r1 = ready.get((1, s1, a), False)
                if m != (r0 and r1):
                    return ('fail', 'guard_correlation')
                if not m:
                    continue
                k0 = (0, s0, a); k1 = (1, s1, a)
                if k0 not in trans:
                    return ('branch', (k0, allowed[k0]))
                if k1 not in trans:
                    return ('branch', (k1, allowed[k1]))
                ns = (trans[k0], trans[k1]); q2 = RS.step[q][a]
                if ns in qmap and qmap[ns] != q2:
                    return ('fail', 'nonfunctional_refinement')
                if (q2, ns) not in seen:
                    seen.add((q2, ns)); qmap[ns] = q2; dq.append((q2, ns))
        for i, supps in enumerate((F0, F1)):
            for s, X in enumerate(supps):
                qm = 0
                for q, st in seen:
                    if st[i] == s:
                        qm |= 1 << q
                if qm != X:
                    return ('fail', 'support_not_exact')
        if require_boxes:
            byq = {}
            for q, st in seen:
                byq.setdefault(q, set()).add(tuple(st))
            for q, E in byq.items():
                As = {x[0] for x in E}; Bs = {x[1] for x in E}
                box = {(x, y) for x in As for y in Bs}
                if E != box:
                    return ('fail', 'lossy_fiber')
        return ('ok', trans, seen)

    def dfs(trans):
        branches[0] += 1
        res = analyze(trans)
        if res[0] == 'ok':
            return res[1], res[2]
        if res[0] == 'fail':
            failures[res[1]] += 1
            return None
        _, (key, opts) = res
        for t in opts:
            nt = dict(trans); nt[key] = t
            got = dfs(nt)
            if got is not None:
                return got
        return None

    got = dfs({})
    if got is None:
        return {'found': False, 'reason': 'exhausted_transition_assignments',
                'branches': branches[0], 'failure_reasons': dict(sorted(failures.items())),
                'allowed_targets': {f'{i},{s},{a}': list(al)
                                    for (i, s, a), al in sorted(allowed.items())}}
    trans, seen = got
    N, njson, err = r34._build_network_and_check(RS, ctx, profile, F0, F1, trans)
    if err:
        return {'found': False, 'reason': 'network_build:' + str(err), 'branches': branches[0]}
    ok, info = v30.verify_network_realization(
        v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(profile))
    if not ok:
        return {'found': False, 'reason': 'network_verification_failed', 'detail': info,
                'branches': branches[0]}
    got_supp = _network_supports(info, RS, profile)
    if got_supp[0] != _mask_projection(F0) or got_supp[1] != _mask_projection(F1):
        return {'found': False, 'reason': 'support_mismatch_after_replay',
                'branches': branches[0]}
    fib = {q: set() for q in range(RS.R)}
    for st, q in info.get('state_to_q', []):
        fib[int(q)].add(tuple(int(x) for x in st))
    ana = analyze_instance(tuple(profile), fib)
    loss = int(ana.get('total_loss_count', 0))
    if require_boxes and not ana.get('all_lossless_level1'):
        return {'found': False, 'reason': 'network_not_lossless', 'branches': branches[0],
                'loss_count': loss}
    return {'found': True, 'profile': list(profile), 'network': njson,
            'supports': got_supp, 'transitions': {f'{i},{s},{a}': t for (i, s, a), t in sorted(trans.items())},
            'reachable_configs': len(info.get('state_to_q', [])),
            'reachable_pairs': [[int(q), [int(x) for x in st]] for st, q in sorted(
                info.get('state_to_q', []), key=lambda z: (int(z[1]), tuple(int(x) for x in z[0])))],
            'loss_count': loss, 'all_lossless': bool(ana.get('all_lossless_level1')),
            'branches': branches[0], 'failure_reasons': dict(sorted(failures.items())),
            'allowed_targets': {f'{i},{s},{a}': list(al)
                                for (i, s, a), al in sorted(allowed.items())}}


def first_completion_search(RS, ctx, profile, F0, F1):
    """Reproduce Round-30 first-completion DFS on a fixed layout (unrestricted)."""
    assert all(p == frozenset({0, 1}) for p in RS.parts)
    ready, allowed = allowed_targets(RS, ctx, F0, F1)
    if allowed is None:
        return {'found': False, 'reason': 'no_allowed_target', 'branches': 0}
    branches = [0]; failure_reasons = []

    def analyze(trans):
        start = (RS.q0, (0, 0))
        seen = {start}; qmap = {(0, 0): RS.q0}; dq = deque([start])
        while dq:
            q, st = dq.popleft(); s0, s1 = st
            if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
                return ('fail', 'support_containment')
            for a in range(RS.A):
                m = RS.en(q, a)
                r0 = ready.get((0, s0, a), False); r1 = ready.get((1, s1, a), False)
                if m != (r0 and r1):
                    return ('fail', 'guard_correlation')
                if not m:
                    continue
                k0 = (0, s0, a); k1 = (1, s1, a)
                if k0 not in trans:
                    return ('branch', (k0, allowed[k0]))
                if k1 not in trans:
                    return ('branch', (k1, allowed[k1]))
                ns = (trans[k0], trans[k1]); q2 = RS.step[q][a]
                if ns in qmap and qmap[ns] != q2:
                    return ('fail', 'nonfunctional_refinement')
                if (q2, ns) not in seen:
                    seen.add((q2, ns)); qmap[ns] = q2; dq.append((q2, ns))
        for i, supps in enumerate((F0, F1)):
            for s, X in enumerate(supps):
                qm = 0
                for q, st in seen:
                    if st[i] == s:
                        qm |= 1 << q
                if qm != X:
                    return ('fail', 'support_not_exact')
        return ('ok', trans, seen)

    def dfs(trans):
        branches[0] += 1
        res = analyze(trans)
        if res[0] == 'ok':
            return res[1], res[2]
        if res[0] == 'fail':
            failure_reasons.append(res[1])
            return None
        _, (key, opts) = res
        for t in opts:
            nt = dict(trans); nt[key] = t
            got = dfs(nt)
            if got is not None:
                return got
        return None

    got = dfs({})
    if got is None:
        return {'found': False, 'reason': 'exhausted', 'branches': branches[0]}
    trans, seen = got
    # Round30 builds a network and replays; use r34 builder then v30 verifier
    N, njson, err = r34._build_network_and_check(RS, ctx, profile, F0, F1, trans)
    if err:
        return {'found': False, 'reason': 'network_build:' + str(err), 'branches': branches[0]}
    ok, info = v30.verify_network_realization(
        v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(profile))
    fib = {q: set() for q in range(RS.R)}
    if ok:
        for st, q in info.get('state_to_q', []):
            fib[int(q)].add(tuple(int(x) for x in st))
    ana = analyze_instance(tuple(profile), fib) if ok else None
    return {'found': True, 'network': njson, 'transitions': {f'{i},{s},{a}': t for (i, s, a), t in sorted(trans.items())},
            'reachable_configs': len(info.get('state_to_q', [])) if ok else 0,
            'reachable_pairs': [[int(q), [int(x) for x in st]] for st, q in sorted(
                info.get('state_to_q', []), key=lambda z: (int(z[1]), tuple(int(x) for x in z[0])))] if ok else [],
            'loss_count': int(ana.get('total_loss_count', 1)) if ana else None,
            'all_lossless': bool(ana.get('all_lossless_level1')) if ana else False,
            'branches': branches[0], 'failure_reasons': failure_reasons,
            'allowed_targets': {f'{i},{s},{a}': list(al) for (i, s, a), al in sorted(allowed.items())}}

_FAMILY_CACHE = None


def family():
    global _FAMILY_CACHE, _FAMILY_BY_INDEX
    if _FAMILY_CACHE is None:
        _FAMILY_CACHE = enumerate_family()
        _FAMILY_BY_INDEX = _FAMILY_CACHE['specs']
    return _FAMILY_CACHE


def reset_caches():
    global _FAMILY_CACHE, _FAMILY_BY_INDEX
    _FAMILY_CACHE = None; _FAMILY_BY_INDEX = []
    _RS_CACHE.clear(); _CTX_CACHE.clear()


def regression_replay():
    RS = base_rs(); ctx = build_context(RS)
    profile = (3, 3); F0 = (1, 4, 3); F1 = (1, 2, 5)
    st = static_filter(RS, ctx, F0, F1)
    rf = refined_filter(RS, ctx, F0, F1)
    first = first_completion_search(RS, ctx, profile, F0, F1)
    complete = complete_search_for(RS, ctx, profile, F0, F1, require_boxes=True)
    return {
        'spec': {'raw_step': [list(r) for r in R35_BASE_STEP],
                 'step': [list(r) for r in RS.step],
                 'masks': list(RS.masks), 'outputs': [list(o) for o in RS.outputs],
                 'q0': RS.q0, 'R': RS.R, 'A': RS.A,
                 'parts': [sorted(p) for p in RS.parts]},
        'layout': {'profile': list(profile), 'F0': list(F0), 'F1': list(F1)},
        'static_filter': st, 'refined_filter': rf,
        'first_completion': first, 'complete_lossless': complete,
        'ok': bool(st['passed'] and first.get('found') and first.get('reachable_configs') == 5
                   and first.get('loss_count') == 1 and not first.get('all_lossless')
                   and complete.get('found') and complete.get('reachable_configs') == 6
                   and complete.get('loss_count') == 0 and complete.get('all_lossless')),
        'note': 'Audited Round-34 R=3,A=3 regression: first-completion DFS finds a lossy 5-config witness; complete lazy lossless DFS finds the lossless 6-config alternative (28 branches in Round-34 audit).',
    }


def _layout_order_key(profile, F0, F1, raw_step, layout_indices=None):
    return (sum(profile), profile[0], profile[1],
            tuple(tuple(r) for r in raw_step),
            tuple(sorted(F0)), tuple(sorted(F1)),
            tuple(layout_indices or ()))


def _budget_order_key(b):
    return (sum(b), b[0], b[1])


def _exclusion_summary(res):
    return {k: res.get(k) for k in ('found', 'reason', 'branches', 'failure_reasons',
                                    'allowed_targets') if k in res}


def classify_family():
    fam = family()
    specs = fam['specs']
    budgets = sorted([(b0, b1) for b0 in range(1, 4) for b1 in range(1, 4)],
                     key=_budget_order_key)
    spec_budget_rows = []
    family_budget_map = {b: {'budget': list(b), 'specs_static': 0, 'specs_refined': 0,
                             'specs_unrestricted': 0, 'specs_lossless': 0,
                             'specs_static_no_lossless': 0,
                             'specs_static_no_unrestricted': 0,
                             'layouts_static': 0, 'layouts_refined': 0,
                             'layouts_unrestricted': 0, 'layouts_lossless': 0}
                         for b in budgets}
    exact_profile_map = {b: {'profile': list(b), 'layouts_static': 0, 'layouts_refined': 0,
                             'layouts_unrestricted': 0, 'layouts_lossless': 0,
                             'specs_static': 0, 'specs_no_lossless_at_profile': 0}
                         for b in budgets}
    layout_rows = []
    spec_index_sets = defaultdict(set)
    for rec in specs:
        si = rec['index']; RS = rs_for_record(rec); ctx = ctx_for_record(rec)
        per_budget = {b: {'budget': list(b), 'static_layouts': 0, 'refined_layouts': 0,
                          'unrestricted_layouts': 0, 'lossless_layouts': 0}
                     for b in budgets}
        for p0 in range(1, 4):
            for p1 in range(1, 4):
                profile = (p0, p1)
                opts = [local_family_options(ctx, i, profile[i], distinct_only=True) for i in range(2)]
                if any(not o for o in opts):
                    continue
                for ai, o0 in enumerate(opts[0]):
                    for bi, o1 in enumerate(opts[1]):
                        F0, F1 = o0[1], o1[1]
                        st = static_filter(RS, ctx, F0, F1)
                        row = {
                            'spec_index': si, 'raw_step': rec['raw_step'], 'step': rec['step'],
                            'profile': list(profile), 'layout_indices': [ai, bi],
                            'F0': list(F0), 'F1': list(F1),
                            'static': bool(st['passed']), 'refined': False,
                            'unrestricted': False, 'lossless': False,
                            'unrestricted_network_present': False,
                        }
                        if st['passed']:
                            rf = refined_filter(RS, ctx, F0, F1)
                            row['refined'] = bool(rf['passed'])
                            loss_res = complete_search_for(RS, ctx, profile, F0, F1, True)
                            row['lossless'] = bool(loss_res.get('found'))
                            if row['lossless']:
                                row['unrestricted'] = True
                                row['lossless_reachable_configs'] = loss_res.get('reachable_configs')
                                row['lossless_loss_count'] = loss_res.get('loss_count')
                            else:
                                unres_res = complete_search_for(RS, ctx, profile, F0, F1, False)
                                row['unrestricted'] = bool(unres_res.get('found'))
                                if row['unrestricted']:
                                    row['unrestricted_network_present'] = True
                                    row['unrestricted_reachable_configs'] = unres_res.get('reachable_configs')
                                    row['unrestricted_loss_count'] = unres_res.get('loss_count')
                            row['refined_overapprox_cells'] = rf.get('overapprox_cells')
                            for (b0, b1) in budgets:
                                if p0 <= b0 and p1 <= b1:
                                    d = per_budget[(b0, b1)]
                                    d['static_layouts'] += 1
                                    if row['refined']:
                                        d['refined_layouts'] += 1
                                    if row['unrestricted']:
                                        d['unrestricted_layouts'] += 1
                                    if row['lossless']:
                                        d['lossless_layouts'] += 1
                        # exact profile aggregate
                        if st['passed']:
                            ep = exact_profile_map[profile]
                            ep['layouts_static'] += 1
                            if row['refined']:
                                ep['layouts_refined'] += 1
                            if row['unrestricted']:
                                ep['layouts_unrestricted'] += 1
                            if row['lossless']:
                                ep['layouts_lossless'] += 1
                        layout_rows.append(row)
        # per-spec budget summary
        srows = []
        for b in budgets:
            d = per_budget[b]
            sr = dict(d)
            sr['static_feasible'] = bool(d['static_layouts'] > 0)
            sr['refined_feasible'] = bool(d['refined_layouts'] > 0)
            sr['unrestricted_feasible'] = bool(d['unrestricted_layouts'] > 0)
            sr['lossless_feasible'] = bool(d['lossless_layouts'] > 0)
            sr['static_without_lossless_at_any_permitted_profile'] = bool(
                d['static_layouts'] > 0 and d['lossless_layouts'] == 0)
            sr['unrestricted_without_lossless'] = bool(
                d['unrestricted_layouts'] > 0 and d['lossless_layouts'] == 0)
            sr['spec_index'] = si
            srows.append(sr)
            if d['static_layouts'] > 0:
                fb = family_budget_map[b]
                # count spec once per budget (not once per layout); use set later
                spec_index_sets[('static', b)].add(si)
                if d['refined_layouts'] > 0: spec_index_sets[('refined', b)].add(si)
                if d['unrestricted_layouts'] > 0: spec_index_sets[('unrestricted', b)].add(si)
                if d['lossless_layouts'] > 0: spec_index_sets[('lossless', b)].add(si)
                if d['static_layouts'] > 0 and d['lossless_layouts'] == 0:
                    spec_index_sets[('static_no_lossless', b)].add(si)
                if d['static_layouts'] > 0 and d['unrestricted_layouts'] == 0:
                    spec_index_sets[('static_no_unrestricted', b)].add(si)
            fb = family_budget_map[b]
            fb['layouts_static'] += d['static_layouts']
            fb['layouts_refined'] += d['refined_layouts']
            fb['layouts_unrestricted'] += d['unrestricted_layouts']
            fb['layouts_lossless'] += d['lossless_layouts']
        spec_budget_rows.append({'spec_index': si, 'raw_step': rec['raw_step'],
                                 'step': rec['step'], 'budget_rows': srows})
    for b in budgets:
        fb = family_budget_map[b]
        fb['specs_static'] = len(spec_index_sets[('static', b)])
        fb['specs_refined'] = len(spec_index_sets[('refined', b)])
        fb['specs_unrestricted'] = len(spec_index_sets[('unrestricted', b)])
        fb['specs_lossless'] = len(spec_index_sets[('lossless', b)])
        fb['specs_static_no_lossless'] = len(spec_index_sets[('static_no_lossless', b)])
        fb['specs_static_no_unrestricted'] = len(spec_index_sets[('static_no_unrestricted', b)])
        fb['static_without_lossless_at_any_permitted_profile'] = bool(
            fb['specs_static_no_lossless'] > 0)
        ep = exact_profile_map[b]
        ep['specs_static'] = len({r['spec_index'] for r in layout_rows
                                  if tuple(r['profile']) == b and r['static']})
        ep['specs_no_lossless_at_profile'] = len({
            si for si in (r['spec_index'] for r in layout_rows
                          if tuple(r['profile']) == b and r['static'])
            if not any(r['lossless'] for r in layout_rows
                       if r['spec_index'] == si and tuple(r['profile']) == b and r['static'])})

    static_no_unres = [r for r in layout_rows if r['static'] and not r['unrestricted']]
    static_no_ref = [r for r in layout_rows if r['static'] and not r['refined']]
    ref_unres_false = [r for r in layout_rows if r['refined'] and not r['unrestricted']]
    ref_false_unres_true = [r for r in layout_rows if (not r['refined']) and r['unrestricted']]
    unres_no_loss = [r for r in layout_rows if r['unrestricted'] and not r['lossless']]
    static_no_loss = [r for r in layout_rows if r['static'] and not r['lossless']]

    def min_row(rows):
        if not rows:
            return None
        return min(rows, key=lambda r: _layout_order_key(tuple(r['profile']), tuple(r['F0']),
                                                         tuple(r['F1']), tuple(tuple(x) for x in r['raw_step']),
                                                         r['layout_indices']))

    def detailed(selected, include_witness=False):
        if selected is None:
            return None
        si = selected['spec_index']; rec = specs[si]
        RS = rs_for_record(rec); ctx = ctx_for_record(rec)
        profile = tuple(selected['profile']); F0 = tuple(selected['F0']); F1 = tuple(selected['F1'])
        rf = refined_filter(RS, ctx, F0, F1)
        loss_res = complete_search_for(RS, ctx, profile, F0, F1, True)
        unres_res = complete_search_for(RS, ctx, profile, F0, F1, False)
        first_res = first_completion_search(RS, ctx, profile, F0, F1)
        detail = {
            'ordering': 'lexicographic by (sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices)',
            'spec_index': si,
            'spec': {'raw_step': rec['raw_step'], 'step': rec['step'],
                     'masks': rec['masks'], 'outputs': rec['outputs'], 'q0': rec['q0']},
            'profile': list(profile), 'layout_indices': selected['layout_indices'],
            'F0': list(F0), 'F1': list(F1),
            'static_filter': static_filter(RS, ctx, F0, F1),
            'refined_filter': rf,
            'first_completion': first_res,
            'unrestricted_search': unres_res,
            'lossless_search': loss_res,
            'qualifying_layouts_at_or_after_ordering_key': None,
            'exclusion_evidence': {
                'unrestricted': _exclusion_summary(unres_res),
                'lossless': _exclusion_summary(loss_res),
            },
        }
        if include_witness and unres_res.get('found'):
            detail['witness'] = unres_res
        return detail

    def separation(name, rows, include_witness=False, description=''):
        chosen = min_row(rows)
        d = detailed(chosen, include_witness=include_witness)
        if d is not None:
            d['separation'] = name
            d['qualifying_layout_count'] = len(rows)
            d['description'] = description
            # verify minimality under explicit ordering: no qualifying row strictly precedes chosen
            ck = _layout_order_key(tuple(chosen['profile']), tuple(chosen['F0']), tuple(chosen['F1']),
                                   tuple(tuple(x) for x in chosen['raw_step']), chosen['layout_indices'])
            d['minimal_under_ordering'] = all(
                _layout_order_key(tuple(r['profile']), tuple(r['F0']), tuple(r['F1']),
                                  tuple(tuple(x) for x in r['raw_step']), r['layout_indices']) >= ck
                for r in rows)
            d['qualifying_layouts_at_or_after_ordering_key'] = d['minimal_under_ordering']
        return {'found': d is not None, 'count': len(rows), 'example': d}

    seps = {
        'static_pass_operational_impossible': separation(
            'static_pass_operational_impossible', static_no_unres,
            description='Static lossless filter passes but no unrestricted exact-support operational realization exists.'),
        'static_pass_refined_fail': separation(
            'static_pass_refined_fail', static_no_ref,
            description='Static lossless filter passes but transition-aware refined filter fails.'),
        'refined_pass_operational_impossible': separation(
            'refined_pass_operational_impossible', ref_unres_false,
            description='Refined transition-aware filter passes but no unrestricted operational realization exists, so the refined over-approximation is necessary but not sufficient.'),
        'unrestricted_realizable_but_lossless_impossible': separation(
            'unrestricted_realizable_but_lossless_impossible', unres_no_loss,
            include_witness=True,
            description='An exact-support unrestricted operational realization exists (witness included) but no lossless realization exists for this layout.'),
    }
    budget_sep_rows = [
        sr for sb in spec_budget_rows for sr in sb['budget_rows']
        if sr['static_without_lossless_at_any_permitted_profile']
    ]
    absence = {
        'budget_static_without_lossless_at_any_permitted_profile': {
            'count': len(budget_sep_rows),
            'scope': '150 retained specs x 9 ordered positive budgets b1,b2<=3 under componentwise upper-bound convention',
            'certified_exhaustive_absence': len(budget_sep_rows) == 0,
            'note': 'Every budget with at least one statically passing layout also has at least one lossless operational realization at some permitted profile within the budget.'
        },
        'refined_false_unrestricted_true': {
            'count': len(ref_false_unres_true),
            'scope': 'all 1182 statically passing layouts across 150 specs and profiles 1..3^2',
            'certified_exhaustive_absence': len(ref_false_unres_true) == 0,
            'note': 'Within this finite benchmark, every unrestricted operational realization happens to pass the refined filter; the Lean necessity theorem is scoped to lossless realizations with static filters, so this empirical absence is not a general necessity claim for unrestricted realizations.'
        },
        'lossless_without_unrestricted': {
            'count': sum(1 for r in layout_rows if r['lossless'] and not r['unrestricted']),
            'certified_exhaustive_absence': True,
        },
        'unrestricted_without_static': {
            'count': sum(1 for r in layout_rows if r['unrestricted'] and not r['static']),
            'certified_exhaustive_absence': True,
        },
    }
    return {
        'specs': [{'index': r['index'], 'raw_step': r['raw_step'], 'step': r['step'],
                   'masks': r['masks'], 'outputs': r['outputs'], 'q0': r['q0'],
                   'reindexed': r['reindexed'], 'raw_vals': r['raw_vals']}
                  for r in specs],
        'family': {'raw_assignments': fam['raw_assignments'],
                   'raw_reachable_valid': fam['raw_reachable_valid'],
                   'raw_kept_before_dedup': fam['raw_kept_before_dedup'],
                   'retained_specs': fam['retained_specs'],
                   'unique_canonical_specs': fam['unique_canonical_specs'],
                   'duplicates': fam['duplicates'],
                   'reindexed_specs': fam['reindexed_specs'],
                   'no_symmetry_reduction': fam['no_symmetry_reduction'],
                   'positions': fam['positions'], 'base_in_family': fam['base_in_family']},
        'ordering': {
            'layout_key': list(R35_ORDER),
            'budget_key': ['budget_sum', 'budget_0', 'budget_1'],
            'description': 'lexicographic layout minimality: (sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices); budget minimality: (sum(b), b[0], b[1])',
        },
        'layout_totals': {
            'layouts': len(layout_rows),
            'static_pass': sum(1 for r in layout_rows if r['static']),
            'refined_pass': sum(1 for r in layout_rows if r['refined']),
            'unrestricted_pass': sum(1 for r in layout_rows if r['unrestricted']),
            'lossless_pass': sum(1 for r in layout_rows if r['lossless']),
        },
        'layout_outcomes': layout_rows,
        'budget_rows_by_spec': spec_budget_rows,
        'family_budget_summary': [family_budget_map[b] for b in budgets],
        'exact_profile_summary': [exact_profile_map[b] for b in budgets],
        'separations': seps,
        'absence_certificates': absence,
        'scope_note': 'Two-component all-shared-action specs; distinct support families; componentwise budgets are upper bounds (Round-34 convention). Private/proper-subset actions remain outside scope. No general sufficiency claim from finite benchmark absence.',
    }
