"""Independent verifier for the Round-35 transition-aware benchmark.

Reconstructs family candidates, local support options, static/refined filters,
complete transition searches, budget aggregates, minimal separation examples
and Round-34 witness bindings from raw specification data.  It does not call
Round-35 core search functions for its verdict.
"""
from __future__ import annotations
import copy
from collections import Counter, deque
from itertools import product

from experiments.round26_round28.core import spec_from_model
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import (
    build_context, validate_residual_spec, local_family_options,
)
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.round34.round35 import round34_bindings

R = 3; A = 3
PARTS = (frozenset({0, 1}),) * 3
MASKS = (7, 1, 4)
OUTPUTS = ((0, 0), (0, 1), (1, 0))
Q0 = 0
BASE_STEP = ((1, 0, 2), (0, 1, 1), (2, 2, 0))
POSITIONS = ((0, 0), (0, 1), (0, 2), (1, 0), (2, 2))


def _obs():
    return tuple((OUTPUTS[q], MASKS[q]) for q in range(R))


def _rs_from_raw(raw_step):
    raw = tuple(tuple(int(x) for x in row) for row in raw_step)
    S = spec_from_model(A, R, Q0, raw, _obs())
    RS = from_availability_spec(2, PARTS, S)
    validate_residual_spec(RS)
    return RS


def independent_family():
    out = []
    reachable = 0
    for vals in product(range(3), repeat=5):
        st = [list(r) for r in BASE_STEP]
        for (q, a), v in zip(POSITIONS, vals):
            st[q][a] = v
        st = tuple(tuple(r) for r in st)
        if any(not ((MASKS[q] >> a) & 1) and st[q][a] != q
               for q in range(R) for a in range(A)):
            continue
        seen = {Q0}; dq = deque([Q0])
        while dq:
            q = dq.popleft()
            for a in range(A):
                if (MASKS[q] >> a) & 1:
                    nq = st[q][a]
                    if nq not in seen:
                        seen.add(nq); dq.append(nq)
        if len(seen) != 3:
            continue
        reachable += 1
        try:
            RS = _rs_from_raw(st)
        except Exception:
            continue
        if RS.R != 3 or RS.q0 != 0:
            continue
        out.append({'raw_step': st, 'rs': RS, 'vals': vals,
                    'step': RS.step, 'masks': tuple(RS.masks), 'outputs': tuple(RS.outputs)})
    out.sort(key=lambda r: r['raw_step'])
    for i, r in enumerate(out):
        r['index'] = i
    return {'raw_assignments': 243, 'raw_reachable_valid': reachable,
            'retained': out, 'retained_specs': len(out),
            'unique_canonical_specs': len({(r['step'], r['masks'], r['outputs']) for r in out}),
            'reindexed_specs': sum(1 for r in out if r['step'] != r['raw_step'])}


def _ready_vec(ctx, X):
    v = 0
    for a, en in enumerate(ctx.en_masks):
        if X & en:
            v |= 1 << a
    return v


def independent_static(RS, ctx, F0, F1):
    if (F0[0] & F1[0]) != (1 << RS.q0):
        return False
    rv0 = [_ready_vec(ctx, X) for X in F0]
    rv1 = [_ready_vec(ctx, Y) for Y in F1]
    for i, X in enumerate(F0):
        for j, Y in enumerate(F1):
            I = X & Y
            if I:
                if I.bit_count() != 1:
                    return False
                q = (I & -I).bit_length() - 1
                if (rv0[i] & rv1[j]) != RS.masks[q]:
                    return False
    return True


def independent_refined(RS, ctx, F0, F1):
    if not independent_static(RS, ctx, F0, F1):
        return False
    allowed = {}; ready = {}
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                Y = ctx.step(i, X, a); r = bool(Y)
                ready[(i, s, a)] = r
                if r:
                    al = tuple(t for t, Z in enumerate(supps) if (Y & ~Z) == 0)
                    if not al:
                        return False
                    allowed[(i, s, a)] = al
    start = (RS.q0, 0, 0)
    if not ((F0[0] >> RS.q0) & 1) or not ((F1[0] >> RS.q0) & 1):
        return False
    seen = {start}; dq = deque([start])
    while dq:
        q, s0, s1 = dq.popleft()
        if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
            return False
        for a in range(RS.A):
            m = RS.en(q, a)
            r0 = ready.get((0, s0, a), False); r1 = ready.get((1, s1, a), False)
            if m != (r0 and r1):
                return False
            if not m:
                continue
            q2 = RS.step[q][a]; ok = False
            for t0 in allowed[(0, s0, a)]:
                for t1 in allowed[(1, s1, a)]:
                    if ((F0[t0] >> q2) & 1) and ((F1[t1] >> q2) & 1):
                        ok = True
                        if (q2, t0, t1) not in seen:
                            seen.add((q2, t0, t1)); dq.append((q2, t0, t1))
            if not ok:
                return False
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            proj = 0
            for cell in seen:
                if cell[1 + i] == s:
                    proj |= 1 << cell[0]
            if proj != X:
                return False
    return True


def _allowed(ctx, RS, F0, F1):
    allowed = {}; ready = {}
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                Y = ctx.step(i, X, a); r = bool(Y)
                ready[(i, s, a)] = r
                if r:
                    al = tuple(t for t, Z in enumerate(supps) if (Y & ~Z) == 0)
                    if not al:
                        return None, None
                    allowed[(i, s, a)] = al
    return ready, allowed


def _net_profile_ok(info, profile, F0, F1):
    g0 = [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[0]) == s})
          for s in range(profile[0])]
    g1 = [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[1]) == s})
          for s in range(profile[1])]
    exp0 = [[q for q in range(R) if (X >> q) & 1] for X in F0]
    exp1 = [[q for q in range(R) if (X >> q) & 1] for X in F1]
    return g0 == exp0 and g1 == exp1


def _box_ok(info, profile):
    fib = {q: set() for q in range(R)}
    for st, q in info.get('state_to_q', []):
        fib[int(q)].add(tuple(int(x) for x in st))
    loss = 0
    for q, E in fib.items():
        As = {x[0] for x in E}; Bs = {x[1] for x in E}
        box = {(x, y) for x in As for y in Bs}
        loss += len(box - E)
    return loss == 0, loss


def independent_complete(RS, ctx, profile, F0, F1, require_boxes):
    ready, allowed = _allowed(ctx, RS, F0, F1)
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
        if require_boxes:
            byq = {}
            for q, st in seen:
                byq.setdefault(q, set()).add(tuple(st))
            for q, E in byq.items():
                As = {x[0] for x in E}; Bs = {x[1] for x in E}
                if E != {(x, y) for x in As for y in Bs}:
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
                'branches': branches[0], 'failure_reasons': dict(sorted(failures.items()))}
    trans, seen = got
    from experiments.round26_round32.round33.round34 import core as r34
    N, njson, err = r34._build_network_and_check(RS, ctx, profile, F0, F1, trans)
    if err:
        return {'found': False, 'reason': 'network_build', 'branches': branches[0]}
    ok, info = v30.verify_network_realization(
        v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(profile))
    if not ok:
        return {'found': False, 'reason': 'network_verification', 'branches': branches[0]}
    if not _net_profile_ok(info, profile, F0, F1):
        return {'found': False, 'reason': 'support_mismatch', 'branches': branches[0]}
    box_ok, loss = _box_ok(info, profile)
    if require_boxes and not box_ok:
        return {'found': False, 'reason': 'network_lossy', 'branches': branches[0]}
    return {'found': True, 'network': njson, 'branches': branches[0],
            'reachable_configs': len(info.get('state_to_q', [])),
            'loss_count': loss, 'all_lossless': box_ok}


def independent_first(RS, ctx, profile, F0, F1):
    ready, allowed = _allowed(ctx, RS, F0, F1)
    if allowed is None:
        return {'found': False, 'branches': 0}
    branches = [0]

    def analyze(trans):
        start = (RS.q0, (0, 0))
        seen = {start}; qmap = {(0, 0): RS.q0}; dq = deque([start])
        while dq:
            q, st = dq.popleft(); s0, s1 = st
            if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
                return ('fail',)
            for a in range(RS.A):
                m = RS.en(q, a)
                r0 = ready.get((0, s0, a), False); r1 = ready.get((1, s1, a), False)
                if m != (r0 and r1):
                    return ('fail',)
                if not m:
                    continue
                k0 = (0, s0, a); k1 = (1, s1, a)
                if k0 not in trans:
                    return ('branch', (k0, allowed[k0]))
                if k1 not in trans:
                    return ('branch', (k1, allowed[k1]))
                ns = (trans[k0], trans[k1]); q2 = RS.step[q][a]
                if ns in qmap and qmap[ns] != q2:
                    return ('fail',)
                if (q2, ns) not in seen:
                    seen.add((q2, ns)); qmap[ns] = q2; dq.append((q2, ns))
        for i, supps in enumerate((F0, F1)):
            for s, X in enumerate(supps):
                qm = 0
                for q, st in seen:
                    if st[i] == s:
                        qm |= 1 << q
                if qm != X:
                    return ('fail',)
        return ('ok', trans, seen)

    def dfs(trans):
        branches[0] += 1
        res = analyze(trans)
        if res[0] == 'ok':
            return res[1], res[2]
        if res[0] == 'fail':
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
        return {'found': False, 'branches': branches[0]}
    trans, seen = got
    from experiments.round26_round32.round33.round34 import core as r34
    N, njson, err = r34._build_network_and_check(RS, ctx, profile, F0, F1, trans)
    if err:
        return {'found': False, 'branches': branches[0]}
    ok, info = v30.verify_network_realization(
        v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(profile))
    box_ok, loss = _box_ok(info, profile) if ok else (False, None)
    return {'found': bool(ok), 'branches': branches[0],
            'reachable_configs': len(info.get('state_to_q', [])) if ok else 0,
            'loss_count': loss, 'all_lossless': bool(box_ok), 'network': njson}


def _layout_key(r):
    return (sum(r['profile']), r['profile'][0], r['profile'][1],
            tuple(tuple(x) for x in r['raw_step']),
            tuple(sorted(r['F0'])), tuple(sorted(r['F1'])),
            tuple(r['layout_indices']))


def independent_classification():
    fam = independent_family()
    budgets = sorted([(a, b) for a in range(1, 4) for b in range(1, 4)],
                     key=lambda z: (sum(z), z[0], z[1]))
    layout_rows = []
    per_spec_budget = {}
    for rec in fam['retained']:
        si = rec['index']; RS = rec['rs']; ctx = build_context(RS)
        per = {b: {'static': 0, 'refined': 0, 'unrestricted': 0, 'lossless': 0}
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
                        st = independent_static(RS, ctx, F0, F1)
                        row = {'spec_index': si, 'raw_step': [list(x) for x in rec['raw_step']],
                               'step': [list(x) for x in rec['step']],
                               'profile': list(profile), 'layout_indices': [ai, bi],
                               'F0': list(F0), 'F1': list(F1), 'static': bool(st),
                               'refined': False, 'unrestricted': False, 'lossless': False}
                        if st:
                            row['refined'] = independent_refined(RS, ctx, F0, F1)
                            lr = independent_complete(RS, ctx, profile, F0, F1, True)
                            row['lossless'] = bool(lr.get('found'))
                            if row['lossless']:
                                row['unrestricted'] = True
                            else:
                                ur = independent_complete(RS, ctx, profile, F0, F1, False)
                                row['unrestricted'] = bool(ur.get('found'))
                            for b in budgets:
                                if p0 <= b[0] and p1 <= b[1]:
                                    d = per[b]
                                    d['static'] += 1
                                    if row['refined']: d['refined'] += 1
                                    if row['unrestricted']: d['unrestricted'] += 1
                                    if row['lossless']: d['lossless'] += 1
                        layout_rows.append(row)
        per_spec_budget[si] = per
    return {'family': fam, 'budgets': budgets, 'layout_rows': layout_rows,
            'per_spec_budget': per_spec_budget}


_IND_CACHE = {}


def _cached_independent(key_specs):
    key = tuple(tuple(tuple(x) for x in raw) for raw in key_specs)
    if key not in _IND_CACHE:
        _IND_CACHE[key] = independent_classification()
    return _IND_CACHE[key]


def verify_package(pkg):
    errs = []
    if not isinstance(pkg, dict) or pkg.get('ok') is not True:
        errs.append('ok_flag')
    specs = pkg.get('specs', [])
    if len(specs) != 150:
        errs.append('spec_count')
    try:
        ind = _cached_independent([tuple(tuple(x) for x in r['raw_step']) for r in specs])
    except Exception as e:
        return False, {'errors': ['independent_family_failed:' + str(e)]}
    fam = ind['family']
    if fam['raw_assignments'] != 243 or fam['raw_reachable_valid'] != 150 or fam['retained_specs'] != 150:
        errs.append('family_meta')
    if fam['raw_reachable_valid'] != 150 or len(fam['retained']) != 150:
        errs.append('family_counts')
    if fam['unique_canonical_specs'] != 150 or fam['reindexed_specs'] != 75:
        errs.append('canonical_unique_or_reindex')
    pf = pkg.get('family', {})
    for k, exp in [('raw_assignments', 243), ('raw_reachable_valid', 150),
                   ('raw_kept_before_dedup', 150), ('retained_specs', 150),
                   ('unique_canonical_specs', 150), ('duplicates', 0),
                   ('reindexed_specs', 75), ('no_symmetry_reduction', True),
                   ('base_in_family', True)]:
        if pf.get(k) != exp:
            errs.append('family_field:' + k)
    if not pkg.get('scope_note') or 'private' not in str(pkg.get('scope_note')).lower():
        errs.append('scope_note')
    ordm = pkg.get('ordering', {})
    if not isinstance(ordm, dict) or not ordm.get('layout_key') or 'lexicographic' not in str(ordm.get('description', '')):
        errs.append('ordering_metadata')
    if len(specs) != len(fam['retained']):
        errs.append('spec_list_len')
    else:
        for a, b in zip(specs, fam['retained']):
            if tuple(map(tuple, a['raw_step'])) != b['raw_step']:
                errs.append('spec_raw_step_mismatch'); break
            if tuple(map(tuple, a['step'])) != b['step']:
                errs.append('spec_canonical_step_mismatch'); break
            if list(a['masks']) != list(b['masks']) or [tuple(x) for x in a['outputs']] != [tuple(x) for x in b['outputs']]:
                errs.append('spec_obs_mismatch'); break
    layout_rows = pkg.get('layout_outcomes', [])
    ind_rows = ind['layout_rows']
    if len(layout_rows) != 1182 or len(ind_rows) != 1182:
        errs.append('layout_count')
    # compare layout rows by exact structural key
    def rid(r):
        return (r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
                tuple(r['F0']), tuple(r['F1']))
    pmap = {rid(r): r for r in layout_rows}
    imap = {rid(r): r for r in ind_rows}
    if set(pmap) != set(imap):
        errs.append('layout_set_mismatch')
    else:
        for k, ir in imap.items():
            pr = pmap[k]
            for f in ('static', 'refined', 'unrestricted', 'lossless'):
                if bool(pr.get(f)) != bool(ir[f]):
                    errs.append('layout_outcome_mismatch:' + f)
                    break
    # layout totals
    lt = pkg.get('layout_totals', {})
    for f, key in [('layouts', 'layouts'), ('static_pass', 'static'), ('refined_pass', 'refined'),
                   ('unrestricted_pass', 'unrestricted'), ('lossless_pass', 'lossless')]:
        exp = len(ind_rows) if f == 'layouts' else sum(1 for r in ind_rows if r[key])
        if lt.get(f) != exp:
            errs.append('layout_total:' + f)
    # budget rows by spec
    brows = pkg.get('budget_rows_by_spec', [])
    if len(brows) != 150:
        errs.append('budget_spec_row_count')
    seen_budget_rows = 0
    for sb in brows:
        si = sb.get('spec_index')
        if si not in ind['per_spec_budget']:
            errs.append('budget_spec_index'); continue
        if len(sb.get('budget_rows', [])) != 9:
            errs.append('budget_row_len'); continue
        seen_budget_rows += len(sb['budget_rows'])
        byb = {tuple(r['budget']): r for r in sb['budget_rows']}
        if set(byb) != set(ind['budgets']):
            errs.append('budget_pairs_missing'); continue
        for b, ir in ind['per_spec_budget'][si].items():
            pr = byb[b]
            for f, ik in [('static_layouts', 'static'), ('refined_layouts', 'refined'),
                          ('unrestricted_layouts', 'unrestricted'), ('lossless_layouts', 'lossless')]:
                if pr.get(f) != ir[ik]:
                    errs.append('budget_count_mismatch')
            if pr.get('static_feasible') != (ir['static'] > 0):
                errs.append('budget_static_feasible')
            if pr.get('refined_feasible') != (ir['refined'] > 0):
                errs.append('budget_refined_feasible')
            if pr.get('lossless_feasible') != (ir['lossless'] > 0):
                errs.append('budget_lossless_feasible')
            if pr.get('unrestricted_feasible') != (ir['unrestricted'] > 0):
                errs.append('budget_unrestricted_feasible')
            if pr.get('static_without_lossless_at_any_permitted_profile') != (ir['static'] > 0 and ir['lossless'] == 0):
                errs.append('budget_separation_flag')
    if seen_budget_rows != 1350:
        errs.append('budget_total_rows:' + str(seen_budget_rows))
    # family budget summary
    fb = {tuple(r['budget']): r for r in pkg.get('family_budget_summary', [])}
    if len(fb) != 9 or set(fb) != set(ind['budgets']):
        errs.append('family_budget_rows')
    # independent spec sets
    spec_sets = {b: {k: set() for k in ('static', 'refined', 'unrestricted', 'lossless', 'sno', 'sun')} for b in ind['budgets']}
    for r in ind_rows:
        si = r['spec_index']; p = tuple(r['profile'])
        for b in ind['budgets']:
            if p[0] <= b[0] and p[1] <= b[1] and r['static']:
                spec_sets[b]['static'].add(si)
                if r['refined']: spec_sets[b]['refined'].add(si)
                if r['unrestricted']: spec_sets[b]['unrestricted'].add(si)
                if r['lossless']: spec_sets[b]['lossless'].add(si)
    for b in ind['budgets']:
        pr = fb.get(b, {})
        vals = {
            'specs_static': len(spec_sets[b]['static']),
            'specs_refined': len(spec_sets[b]['refined']),
            'specs_unrestricted': len(spec_sets[b]['unrestricted']),
            'specs_lossless': len(spec_sets[b]['lossless']),
            'specs_static_no_lossless': len(spec_sets[b]['static'] - spec_sets[b]['lossless']),
            'specs_static_no_unrestricted': len(spec_sets[b]['static'] - spec_sets[b]['unrestricted']),
        }
        for k, v in vals.items():
            if pr.get(k) != v:
                errs.append('family_budget:' + k)
        for k, ik in [('layouts_static', 'static'), ('layouts_refined', 'refined'),
                      ('layouts_unrestricted', 'unrestricted'), ('layouts_lossless', 'lossless')]:
            exp = sum(1 for r in ind_rows if r[ik] and r['profile'][0] <= b[0] and r['profile'][1] <= b[1])
            if pr.get(k) != exp:
                errs.append('family_budget_layout:' + k)
    # exact profile summary
    ep = {tuple(r['profile']): r for r in pkg.get('exact_profile_summary', [])}
    if len(ep) != 9 or set(ep) != set(ind['budgets']):
        errs.append('exact_profile_rows')
    for b in ind['budgets']:
        rows = [r for r in ind_rows if tuple(r['profile']) == b and r['static']]
        pr = ep.get(b, {})
        if pr.get('layouts_static') != len(rows):
            errs.append('exact_layouts_static')
        for f, ik in [('layouts_refined', 'refined'), ('layouts_unrestricted', 'unrestricted'),
                      ('layouts_lossless', 'lossless')]:
            if pr.get(f) != sum(1 for r in rows if r[ik]):
                errs.append('exact_' + f)
        specs_at = {r['spec_index'] for r in rows}
        no_loss_specs = {si for si in specs_at if not any(
            r['lossless'] for r in rows if r['spec_index'] == si)}
        if pr.get('specs_static') != len(specs_at):
            errs.append('exact_specs_static')
        if pr.get('specs_no_lossless_at_profile') != len(no_loss_specs):
            errs.append('exact_specs_no_lossless')
    # separation examples minimality and outcomes
    seps = pkg.get('separations', {})
    pred = {
        'static_pass_operational_impossible': lambda r: r['static'] and not r['unrestricted'],
        'static_pass_refined_fail': lambda r: r['static'] and not r['refined'],
        'refined_pass_operational_impossible': lambda r: r['refined'] and not r['unrestricted'],
        'unrestricted_realizable_but_lossless_impossible': lambda r: r['unrestricted'] and not r['lossless'],
    }
    for name, fn in pred.items():
        rows = [r for r in ind_rows if fn(r)]
        sp = seps.get(name, {})
        if sp.get('count') != len(rows) or sp.get('found') != bool(rows):
            errs.append('separation_count:' + name)
            continue
        if not rows:
            continue
        ex = sp.get('example') or {}
        chosen = min(rows, key=_layout_key)
        if not ex.get('minimal_under_ordering'):
            errs.append('separation_minimal_flag:' + name)
        if ex.get('spec_index') != chosen['spec_index'] or ex.get('profile') != chosen['profile'] or ex.get('F0') != chosen['F0'] or ex.get('F1') != chosen['F1'] or ex.get('layout_indices') != chosen['layout_indices']:
            errs.append('separation_example_not_minimal:' + name)
        if ex.get('qualifying_layout_count') != len(rows):
            errs.append('separation_qualifying_count:' + name)
        if ex.get('ordering') and 'lexicographic' not in ex['ordering']:
            errs.append('ordering_metadata')
        # verify detailed searches independently
        rec = fam['retained'][chosen['spec_index']]
        RS = rec['rs']; ctx = build_context(RS)
        profile = tuple(chosen['profile']); F0 = tuple(chosen['F0']); F1 = tuple(chosen['F1'])
        rf = independent_refined(RS, ctx, F0, F1)
        lr = independent_complete(RS, ctx, profile, F0, F1, True)
        ur = independent_complete(RS, ctx, profile, F0, F1, False)
        dr = ex.get('refined_filter', {})
        if bool(dr.get('passed')) != bool(rf):
            errs.append('separation_refined:' + name)
        drr = ex.get('lossless_search', {})
        if bool(drr.get('found')) != bool(lr.get('found')):
            errs.append('separation_lossless:' + name)
        dur = ex.get('unrestricted_search', {})
        if bool(dur.get('found')) != bool(ur.get('found')):
            errs.append('separation_unrestricted:' + name)
        if not lr.get('found') and lr.get('branches') is not None and drr.get('branches') != lr.get('branches'):
            errs.append('separation_lossless_branches:' + name)
        if ex.get('witness') is not None:
            w = ex['witness']
            if not w.get('found') or not w.get('network'):
                errs.append('separation_witness_missing:' + name)
            else:
                ok, info = v30.verify_network_realization(
                    v30.residual_from_spec(RS.orig, RS.parts), w['network'],
                    expected_profile=list(profile))
                box_ok, loss = _box_ok(info, profile) if ok else (False, None)
                if not (ok and (not box_ok) and loss > 0):
                    errs.append('separation_witness_replay:' + name)
    # absence certificates
    ab = pkg.get('absence_certificates', {})
    budget_sep = sum(1 for sb in pkg.get('budget_rows_by_spec', []) for r in sb['budget_rows']
                     if r.get('static_without_lossless_at_any_permitted_profile'))
    if ab.get('budget_static_without_lossless_at_any_permitted_profile', {}).get('count') != budget_sep or budget_sep != 0:
        errs.append('absence_budget')
    ref_false_unres = sum(1 for r in ind_rows if (not r['refined']) and r['unrestricted'])
    if ab.get('refined_false_unrestricted_true', {}).get('count') != ref_false_unres:
        errs.append('absence_refined_false_unres')
    if ref_false_unres != 0:
        errs.append('absence_refined_not_zero')
    if sum(1 for r in ind_rows if r['lossless'] and not r['unrestricted']) != 0:
        errs.append('absence_lossless_unres')
    # regression replay
    reg = pkg.get('regression_replay', {})
    RS0 = _rs_from_raw(BASE_STEP); ctx0 = build_context(RS0)
    first = independent_first(RS0, ctx0, (3, 3), (1, 4, 3), (1, 2, 5))
    comp = independent_complete(RS0, ctx0, (3, 3), (1, 4, 3), (1, 2, 5), True)
    rf = reg.get('first_completion', {}); rc = reg.get('complete_lossless', {})
    if not (reg.get('ok') is True and first.get('reachable_configs') == 5 and first.get('loss_count') == 1
            and first.get('all_lossless') is False
            and comp.get('found') and comp.get('reachable_configs') == 6 and comp.get('loss_count') == 0
            and comp.get('branches') == 28
            and rf.get('reachable_configs') == 5 and rf.get('loss_count') == 1
            and rf.get('all_lossless') is False
            and rc.get('reachable_configs') == 6 and rc.get('loss_count') == 0
            and rc.get('branches') == 28 and rc.get('found') is True):
        errs.append('regression_replay')
    # Round-34 independent binding validation are handled by separate layer/tamper suite.
    return not errs, {'errors': errs, 'stats': {'layouts': len(ind_rows), 'budget_rows': seen_budget_rows,
                                                'separation_counts': {k: len([r for r in ind_rows if fn(r)])
                                                                      for k, fn in pred.items()}}}


def verify_tamper_set(pkg):
    tests = []
    def add(name, fn):
        bad = copy.deepcopy(pkg)
        fn(bad)
        ok, info = verify_package(bad)
        tests.append({'mutation': name, 'rejected': bool(not ok),
                      'reason': info.get('errors', [])[:2]})
    add('family_retained_specs', lambda p: p['family'].__setitem__('retained_specs', 149))
    add('family_reindexed_specs', lambda p: p['family'].__setitem__('reindexed_specs', 74))
    add('layout_total_lossless', lambda p: p['layout_totals'].__setitem__('lossless_pass', 824))
    add('layout_outcome_refined_flip', lambda p: p['layout_outcomes'][0].__setitem__('refined', not p['layout_outcomes'][0]['refined']))
    add('layout_outcome_unrestricted_flip', lambda p: p['layout_outcomes'][0].__setitem__('unrestricted', not p['layout_outcomes'][0]['unrestricted']))
    add('layout_outcome_removed', lambda p: p['layout_outcomes'].pop())
    add('budget_row_count_edit', lambda p: p['budget_rows_by_spec'][0]['budget_rows'][0].__setitem__('static_layouts', 99))
    add('budget_spec_removed', lambda p: p['budget_rows_by_spec'].pop())
    add('family_budget_summary_edit', lambda p: p['family_budget_summary'][4].__setitem__('specs_static', 99))
    add('exact_profile_summary_edit', lambda p: p['exact_profile_summary'][0].__setitem__('layouts_static', 99))
    add('separation_minimal_flag', lambda p: p['separations']['static_pass_operational_impossible']['example'].__setitem__('minimal_under_ordering', False))
    add('separation_count_edit', lambda p: p['separations']['refined_pass_operational_impossible'].__setitem__('count', 75))
    add('separation_example_profile_swap', lambda p: p['separations']['static_pass_operational_impossible']['example'].__setitem__('profile', [3, 2]))
    add('absence_budget_count', lambda p: p['absence_certificates']['budget_static_without_lossless_at_any_permitted_profile'].__setitem__('count', 1))
    add('regression_first_loss_zero', lambda p: p['regression_replay']['first_completion'].__setitem__('loss_count', 0))
    add('regression_complete_configs', lambda p: p['regression_replay']['complete_lossless'].__setitem__('reachable_configs', 5))
    add('ordering_scope_note', lambda p: p.__setitem__('scope_note', ''))
    return {'count': len(tests), 'tests': tests,
            'all_rejected': all(t['rejected'] for t in tests)}


def verify_round34_layer():
    pkg = round34_bindings.load_certificate()
    ok, info = round34_bindings.validate_package(pkg)
    tam = round34_bindings.verify_tamper_set(pkg)
    return bool(ok and tam['all_rejected']), {'ok': ok, 'detail': info, 'tamper': tam}
