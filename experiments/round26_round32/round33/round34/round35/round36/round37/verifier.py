"""Independent verifier for Round-37 arbitrary-width evidence.

Reconstructs baseline outcomes with an independent generic width filter,
replays the eight serial-width traces/rejection trees/closure, validates the
825 full-width lossless total assignments and replayed networks, and tests
adversarial mutations.  It does not import Round-37 width_filter or core.
"""
from __future__ import annotations
import copy, hashlib, json
from collections import Counter
from pathlib import Path

from experiments.round26_round30.core import build_context, local_family_options
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.core import analyze_instance
from experiments.round26_round32.round33.round34 import core as r34
from experiments.round26_round32.round33.round34.round35 import core as r35
from experiments.round26_round32.round33.round34.round35.round36 import verifier as v36

ROOT = Path(__file__).resolve().parents[7]
R36_CERT = ROOT / 'experiments/round26_round32/round33/round34/round35/round36/data/certificate.json'
WIDTH_FILTER = ROOT / 'experiments/round26_round32/round33/round34/round35/round36/round37/width_filter.py'
FORBIDDEN = ('complete_search_for', 'first_completion_search', 'layout_outcomes',
             'ground_truth', 'R36_CERT')


def _norm(x):
    if isinstance(x, dict):
        return {str(k): _norm(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_norm(v) for v in x]
    return x


def ind_eval(RS, F0, F1, space, alpha):
    fixed = dict(alpha)
    dom = space['domains']; req = space['required_cells']
    seen, exercised = v36.ind_reach(RS, F0, F1, dom, fixed)
    if not req.issubset(seen):
        return {'ok': False, 'reason': 'required_box_unreachable',
                'missing_cells': sorted([list(x) for x in (req - seen)]),
                'reachable_cells': len(seen), 'exercised': sorted(exercised)}
    for q, s0, s1 in sorted(req):
        for a in range(RS.A):
            if not RS.en(q, a):
                continue
            q2 = RS.step[q][a]
            k0 = (0, s0, a); k1 = (1, s1, a)
            o0 = (fixed[k0],) if k0 in fixed else dom.get(k0, ())
            o1 = (fixed[k1],) if k1 in fixed else dom.get(k1, ())
            ok = False
            for t0 in o0:
                if not ((F0[t0] >> q2) & 1):
                    continue
                for t1 in o1:
                    if (F1[t1] >> q2) & 1:
                        ok = True; break
                if ok:
                    break
            if not ok:
                return {'ok': False, 'reason': 'no_compatible_transition',
                        'cell': [q, s0, s1], 'action': a,
                        'reachable_cells': len(seen), 'exercised': sorted(exercised)}
    return {'ok': True, 'reason': 'ok', 'reachable_cells': len(seen),
            'exercised': sorted(exercised)}


def ind_html_alpha(alpha):
    return [[list(k), int(v)] for k, v in alpha]


def ind_parse_alpha(a):
    return tuple(sorted(((tuple(int(x) for x in k), int(v)) for k, v in a)))


def ind_insert(alpha, key, value):
    return tuple(sorted(alpha + ((key, int(value)),)))


def ind_width_generic(RS, ctx, F0, F1, width, full=False, vcache=None):
    if width == 0:
        r = r35.refined_filter(RS, ctx, F0, F1)
        return bool(r['passed']), {'width': 0, 'passed': bool(r['passed'])}
    base = r35.refined_filter(RS, ctx, F0, F1)
    space = v36.ind_space(RS, ctx, F0, F1)
    if space is None:
        return False, {'width': width, 'passed': False}
    if not base['passed']:
        return False, {'width': width, 'passed': False, 'reason': 'width0_failed',
                       'keys': space['keys'], 'domains': space['domains']}
    keys = space['keys']; dom = space['domains']; req = space['required_cells']
    eff = min(width, len(keys))
    if vcache is None:
        vcache = {}
    cand = []

    def rec(start, cur):
        cand.append(tuple(cur))
        if len(cur) >= eff:
            return
        for idx in range(start, len(keys)):
            key = keys[idx]
            for v in dom[key]:
                cur.append((key, int(v)))
                rec(idx + 1, cur)
                cur.pop()
    rec(0, [])
    for a in cand:
        if a not in vcache:
            vcache[a] = ind_eval(RS, F0, F1, space, a)
    S = {a for a in cand if vcache[a]['ok']}
    initial_bad = {a: vcache[a] for a in cand if not vcache[a]['ok']}
    init_set = set(S)
    initial_survivors_by_size = dict(sorted(Counter(len(a) for a in S).items()))
    eliminated_by_rounds_reason = Counter()
    eliminated_by_rounds_size = Counter()
    iterations = []
    full_rounds = []
    while True:
        removed = {}
        for alpha in sorted(S):
            reason = None; det = None
            for i in range(len(alpha)):
                beta = alpha[:i] + alpha[i + 1:]
                if beta not in S:
                    reason = 'subassignment'; det = ind_html_alpha(beta); break
            if reason is None and len(alpha) < eff:
                assigned = {k for k, v in alpha}
                for d in keys:
                    if d in assigned:
                        continue
                    if not any(ind_insert(alpha, d, v) in S for v in dom[d]):
                        reason = 'no_extension'
                        det = {'decision': list(d), 'domain': list(dom[d])}
                        break
            if reason:
                removed[alpha] = (reason, det)
        if not removed:
            break
        for a, (r, det) in removed.items():
            S.remove(a)
            eliminated_by_rounds_reason[r] += 1
            eliminated_by_rounds_size[len(a)] += 1
        iterations.append({
            'round': len(iterations) + 1,
            'eliminated_count': len(removed),
            'eliminated_by_reason': dict(sorted(Counter(r for r, _ in removed.values()).items())),
            'eliminated_by_size': dict(sorted(Counter(len(a) for a in removed).items())),
            'survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
            'empty_alive': () in S,
        })
        if full:
            full_rounds.append({
                'round': len(iterations),
                'eliminated': [{'assignment': ind_html_alpha(a), 'reason': r, 'detail': det}
                               for a, (r, det) in sorted(removed.items())],
            })
        if not S:
            break
    out = {
        'width': width, 'effective_width': eff, 'passed': () in S,
        'candidate_count': len(cand),
        'candidate_by_size': dict(sorted(Counter(len(a) for a in cand).items())),
        'initial_viable_by_size': dict(sorted(Counter(len(a) for a in init_set).items())),
        'initial_survivors_by_size': initial_survivors_by_size,
        'initial_nonviable_count': len(initial_bad),
        'initial_nonviable_by_size': dict(sorted(Counter(len(a) for a in initial_bad).items())),
        'initial_nonviable_by_reason': dict(sorted(Counter(v['reason'] for v in initial_bad.values()).items())),
        'iterations': iterations,
        'elimination_round_count': len(iterations),
        'fixed_point_checks': len(iterations) + 1,
        'eliminated_by_rounds_reason': dict(sorted(eliminated_by_rounds_reason.items())),
        'eliminated_by_rounds_size': dict(sorted(eliminated_by_rounds_size.items())),
        'final_survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
        'final_set': S,
        'final_survivor_count': len(S),
        'viability_checks_cached': len(vcache),
        'empty_survivor': () in S,
        'initial_bad': initial_bad,
        'full_rounds': full_rounds,
        'keys': keys, 'domains': dom, 'space': space,
    }
    return out['passed'], out


def _check_closure(final_set, space, RS, F0, F1, width):
    errs = []
    for alpha in final_set:
        ev = ind_eval(RS, F0, F1, space, alpha)
        if not ev['ok']:
            errs.append('closure_viability')
        for i in range(len(alpha)):
            if alpha[:i] + alpha[i + 1:] not in final_set:
                errs.append('closure_subassignment'); break
        if len(alpha) < width:
            assigned = {k for k, v in alpha}
            for d in space['keys']:
                if d in assigned:
                    continue
                if not any(ind_insert(alpha, d, v) in final_set for v in space['domains'][d]):
                    errs.append('closure_extension'); break
    return errs


_REF_CACHE = None


def independent_reference():
    global _REF_CACHE
    if _REF_CACHE is not None:
        return _REF_CACHE
    cert = json.loads(R36_CERT.read_text())
    specs = {}
    for r in cert['layout_outcomes']:
        si = r['spec_index']
        if si not in specs:
            specs[si] = {'index': si, 'raw_step': r['raw_step'], 'step': r['step'],
                         'masks': r['masks'], 'outputs': r['outputs'], 'q0': r['q0']}
    layouts = []
    rs_cache = {}
    for si in sorted(specs):
        rec = specs[si]
        RS = r35.residual_from_raw_step(tuple(tuple(x) for x in rec['raw_step']))
        ctx = build_context(RS); rs_cache[si] = (RS, ctx)
        for p0 in range(1, 4):
            for p1 in range(1, 4):
                profile = (p0, p1)
                opts = [local_family_options(ctx, i, profile[i], distinct_only=True) for i in range(2)]
                if any(not o for o in opts):
                    continue
                for ai, o0 in enumerate(opts[0]):
                    for bi, o1 in enumerate(opts[1]):
                        F0, F1 = o0[1], o1[1]
                        if not r35.static_filter(RS, ctx, F0, F1)['passed']:
                            continue
                        layouts.append({'spec_index': si, 'raw_step': rec['raw_step'],
                                        'step': rec['step'], 'masks': rec['masks'],
                                        'outputs': rec['outputs'], 'q0': rec['q0'],
                                        'profile': list(profile), 'layout_indices': [ai, bi],
                                        'F0': list(F0), 'F1': list(F1)})
    gt = {(r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
           tuple(r['F0']), tuple(r['F1'])): r for r in cert['layout_outcomes']}
    # independent baseline counts/digest
    wcounts = {'w0': 0, 'w1': 0, 'w2': 0}
    digest_rows = []
    eight_candidates = []
    baseline_mismatches = []
    for row in layouts:
        ident = (row['spec_index'], tuple(row['profile']), tuple(row['layout_indices']),
                 tuple(row['F0']), tuple(row['F1']))
        g = gt[ident]
        RS, ctx = rs_cache[row['spec_index']]
        F0, F1 = tuple(row['F0']), tuple(row['F1'])
        vc = {}
        w0 = ind_width_generic(RS, ctx, F0, F1, 0)[0]
        w1 = ind_width_generic(RS, ctx, F0, F1, 1, vcache=vc)[0]
        w2 = ind_width_generic(RS, ctx, F0, F1, 2, vcache=vc)[0]
        for w, val in [('w0', w0), ('w1', w1), ('w2', w2)]:
            if val:
                wcounts[w] += 1
        if [w0, w1, w2] != [g['width']['w0'], g['width']['w1'], g['width']['w2']]:
            baseline_mismatches.append([ident[0], list(ident[1]), list(ident[2])])
        digest_rows.append([row['spec_index'], row['profile'], row['layout_indices'],
                            row['F0'], row['F1'], w0, w1, w2])
        if w2 and g['ground_truth_class'] == 'unrestricted_only':
            eight_candidates.append((row, g, RS, ctx))
    digest_rows.sort(key=lambda x: json.dumps(x, sort_keys=True))
    digest = hashlib.sha256(json.dumps(digest_rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    _REF_CACHE = {'cert': cert, 'specs': specs, 'layouts': layouts, 'gt': gt,
                  'rs_cache': rs_cache, 'wcounts': wcounts, 'digest': digest,
                  'eight': eight_candidates, 'baseline_mismatches': baseline_mismatches}
    return _REF_CACHE


def _layout_key(row):
    raw = row.get('raw_step')
    if raw is None:
        raw = row['spec']['raw_step']
    return (sum(row['profile']), row['profile'][0], row['profile'][1],
            tuple(tuple(x) for x in raw),
            tuple(sorted(row['F0'])), tuple(sorted(row['F1'])), tuple(row['layout_indices']))


def _verify_rejection_tree(tree, ind_res, space, RS, F0, F1):
    errs = []
    nodes = tree.get('nodes', {})
    root = tree.get('root')
    if root not in nodes:
        return ['tree_root_missing']
    # expected elimination map
    events = {}
    for a, ev in ind_res['initial_bad'].items():
        events[a] = (0, 'initial', ev)
    for rnd in ind_res['full_rounds']:
        for ev in rnd['eliminated']:
            a = ind_parse_alpha(ev['assignment'])
            events[a] = (rnd['round'], ev['reason'], ev['detail'])
    seen = set()

    def check_node(key, depth):
        if key in seen:
            return depth
        if key not in nodes:
            errs.append('tree_child_missing'); return depth
        seen.add(key)
        node = nodes[key]
        try:
            alpha = ind_parse_alpha(node.get('assignment', []))
        except Exception:
            errs.append('tree_bad_assignment'); return depth
        if alpha not in events:
            errs.append('tree_node_not_eliminated'); return depth
        rnd, reason, det = events[alpha]
        if node.get('kind') == 'initial_nonviable':
            if rnd != 0 or reason != 'initial':
                errs.append('tree_initial_round')
            ev = ind_res['initial_bad'].get(alpha)
            if ev is None:
                errs.append('tree_initial_not_nonviable')
            else:
                if node.get('reason') != ev.get('reason'):
                    errs.append('tree_initial_reason')
                if ev.get('reason') == 'required_box_unreachable':
                    if _norm(node.get('missing_cells')) != _norm(ev.get('missing_cells')):
                        errs.append('tree_missing_cells')
                elif ev.get('reason') == 'no_compatible_transition':
                    if node.get('cell') != ev.get('cell') or node.get('action') != ev.get('action'):
                        errs.append('tree_transition_failure')
            if node.get('children'):
                errs.append('tree_initial_children')
            return depth
        if node.get('kind') != 'pruned' or rnd == 0 or node.get('reason') != reason:
            errs.append('tree_pruned_metadata')
        if node.get('round') != rnd:
            errs.append('tree_round')
        if _norm(node.get('detail')) != _norm(det):
            errs.append('tree_detail_mismatch')
        children = node.get('children', [])
        if reason == 'subassignment':
            if len(children) != 1:
                errs.append('tree_subassignment_children')
            else:
                beta = ind_parse_alpha(det)
                if not any(beta == alpha[:i] + alpha[i + 1:] for i in range(len(alpha))):
                    errs.append('tree_bad_subassignment')
                ch_a = ind_parse_alpha(nodes.get(children[0], {}).get('assignment', []))
                if ch_a != beta:
                    errs.append('tree_child_mismatch')
                cr = events.get(ch_a, (999,))[0]
                if not (cr == 0 or cr < rnd):
                    errs.append('tree_child_order')
                maxd = check_node(children[0], depth + 1)
                if depth > maxd:
                    maxd = depth
                return maxd
        elif reason == 'no_extension':
            d = tuple(det['decision']); dom = det['domain']
            if d not in space['keys'] or list(space['domains'][d]) != list(dom):
                errs.append('tree_bad_extension_domain')
            expected = {ind_insert(alpha, d, v) for v in dom}
            got = set(); maxd = depth
            for ch in children:
                if ch not in nodes:
                    errs.append('tree_child_missing'); continue
                ca = ind_parse_alpha(nodes[ch].get('assignment', []))
                got.add(ca)
                cr = events.get(ca, (999,))[0]
                if not (cr == 0 or cr < rnd):
                    errs.append('tree_child_order')
                md = check_node(ch, depth + 1)
                if md > maxd:
                    maxd = md
            if got != expected:
                errs.append('tree_extension_children_mismatch')
            return maxd
        else:
            errs.append('tree_unknown_reason')
        return depth

    check_node(root, 0)
    depth_memo = {}
    visiting = set()
    def longest(key):
        if key in depth_memo:
            return depth_memo[key]
        if key in visiting:
            errs.append('tree_cycle'); return 0
        if key not in nodes:
            return 0
        visiting.add(key)
        chs = nodes[key].get('children', [])
        val = 0 if not chs else 1 + max(longest(c) for c in chs)
        visiting.remove(key)
        depth_memo[key] = val
        return val
    maxdepth = longest(root)
    if tree.get('node_count') != len(nodes):
        errs.append('tree_node_count')
    if tree.get('max_depth') != maxdepth:
        errs.append('tree_max_depth')
    if tree.get('reachable_node_count') != len(seen):
        errs.append('tree_reachable_count')
    if seen != set(nodes):
        errs.append('tree_unreachable_nodes')
    # leaf missing cells union
    union = set()
    for node in nodes.values():
        if node.get('kind') == 'initial_nonviable' and node.get('reason') == 'required_box_unreachable':
            for c in node.get('missing_cells', []):
                union.add(tuple(c))
    if _norm(tree.get('unreachable_required_cells_union')) != _norm([list(x) for x in sorted(union)]):
        errs.append('tree_missing_union')
    return errs


def verify_package(pkg):
    pkg = _norm(copy.deepcopy(pkg))
    errs = []
    ref = independent_reference()
    if pkg.get('ok') is not True:
        errs.append('ok_flag')
    # filtering audit
    src = WIDTH_FILTER.read_text()
    ffound = [t for t in FORBIDDEN if t in src]
    if ffound:
        errs.append('filtering_forbidden_tokens')
    ia = pkg.get('filtering_input_audit', {})
    if ia.get('forbidden_complete_search_tokens_absent') is not True or ia.get('forbidden_tokens_found') != []:
        errs.append('filtering_audit_metadata')
    # baseline
    br = pkg.get('baseline_reproduction', {})
    if br.get('layouts') != 1182 or _norm(br.get('width_survivors')) != _norm(ref['wcounts']) or br.get('mismatches') != []:
        errs.append('baseline_reproduction_counts')
    if br.get('outcome_digest') != ref['digest']:
        errs.append('baseline_digest')
    if ref.get('baseline_mismatches') != []:
        errs.append('independent_baseline_mismatches')
    if br.get('expected') != {'layouts': 1182, 'w0': 937, 'w1': 835, 'w2': 833}:
        errs.append('baseline_expected')
    # eight serial
    eight = pkg.get('eight_serial', {})
    rows = eight.get('layouts', [])
    if eight.get('count') != 8 or len(rows) != 8:
        errs.append('eight_count')
    expected_eight = sorted(ref['eight'], key=lambda x: _layout_key(x[0]))
    rmap = {_layout_key(r): r for r in rows}
    if set(rmap) != {_layout_key(r[0]) for r in expected_eight}:
        errs.append('eight_set_mismatch')
    for row, g, RS, ctx in expected_eight:
        k = _layout_key(row)
        if k not in rmap:
            continue
        pr = rmap[k]
        if row['spec_index'] != pr.get('spec_index') or row['profile'] != pr.get('profile') or row['F0'] != pr.get('F0') or row['F1'] != pr.get('F1') or row['layout_indices'] != pr.get('layout_indices'):
            errs.append('eight_metadata')
        prof = tuple(row['profile']); F0 = tuple(row['F0']); F1 = tuple(row['F1'])
        space = v36.ind_space(RS, ctx, F0, F1)
        if _norm(pr.get('decision_keys')) != _norm([list(k) for k in space['keys']]) or _norm(pr.get('required_cells')) != _norm([list(x) for x in sorted(space['required_cells'])]):
            errs.append('eight_space')
        if pr.get('decision_count') != len(space['keys']) or pr.get('unused_local_transition_slot_count') != len(space['unused_slots']):
            errs.append('eight_space_counts')
        vcache = {}; ind = {}
        for w in (2, 3, 4):
            ok, res = ind_width_generic(RS, ctx, F0, F1, w, full=True, vcache=vcache)
            ind[str(w)] = res
            if pr.get('width_outcomes', {}).get(str(w)) != ok:
                errs.append('eight_width_outcome')
        if pr.get('least_rejecting_width') != 4 or pr.get('full_width_survivor') is not False:
            errs.append('eight_least_reject')
        if pr.get('higher_widths_rejected_by_nesting') is not True:
            errs.append('eight_higher_nesting')
        # width2/3 survival certs
        allowed_survival_keys = {'width', 'effective_width', 'passed', 'reason', 'candidate_count',
            'candidate_by_size', 'initial_viable_by_size', 'initial_survivors_by_size',
            'initial_nonviable_count', 'initial_nonviable_by_size', 'initial_nonviable_by_reason',
            'iterations', 'elimination_round_count', 'fixed_point_checks',
            'eliminated_by_rounds_reason', 'eliminated_by_rounds_size', 'final_survivors_by_size',
            'final_survivor_count', 'empty_survivor', 'viability_checks_cached',
            'detail', 'final_surviving_assignments', 'full_elimination_rounds'}
        for wkey in ('width2', 'width3'):
            wnum = 2 if wkey == 'width2' else 3
            cert = pr.get('preceding_survival_certificates', {}).get(wkey, {})
            iw = ind[str(wnum)]
            if set(cert.keys()) - allowed_survival_keys:
                errs.append('survival_unexpected_field:' + wkey)
            if cert.get('passed') is not True or iw['passed'] is not True:
                errs.append('survival_passed:' + wkey)
            if cert.get('candidate_count') != iw['candidate_count'] or cert.get('final_survivor_count') != iw['final_survivor_count']:
                errs.append('survival_counts:' + wkey)
            det = cert.get('detail') or {}
            if _norm(det.get('decision_keys')) != _norm([list(k) for k in space['keys']]) or \
               _norm(det.get('required_cells')) != _norm([list(x) for x in sorted(space['required_cells'])]):
                errs.append('survival_detail_space:' + wkey)
            expected_domains = {str(list(k)): list(v) for k, v in space['domains'].items()}
            if _norm(det.get('domains')) != _norm(expected_domains):
                errs.append('survival_detail_domains:' + wkey)
            if _norm(cert.get('iterations')) != _norm(iw['iterations']):
                errs.append('survival_iterations:' + wkey)
            for fld in ('candidate_by_size', 'initial_viable_by_size', 'initial_survivors_by_size',
                        'initial_nonviable_count', 'initial_nonviable_by_size', 'initial_nonviable_by_reason',
                        'elimination_round_count', 'fixed_point_checks', 'eliminated_by_rounds_reason',
                        'eliminated_by_rounds_size', 'final_survivors_by_size'):
                if _norm(cert.get(fld)) != _norm(iw.get(fld)):
                    errs.append('survival_field:' + wkey + ':' + fld)
            if _norm(cert.get('full_elimination_rounds')) != _norm(iw['full_rounds']):
                errs.append('survival_full_rounds:' + wkey)
            if cert.get('viability_checks_cached') != iw.get('viability_checks_cached'):
                errs.append('survival_viability_checks:' + wkey)
            base_ref = r35.refined_filter(RS, ctx, F0, F1)
            _, exercised_empty = v36.ind_reach(RS, F0, F1, space['domains'], {})
            domprod = 1
            for dk in space['keys']:
                domprod *= (1 + len(space['domains'][dk]))
            exp_detail = {
                'unused_local_transition_slots': [list(x) for x in space['unused_slots']],
                'exercised_decisions_empty': [list(x) for x in sorted(exercised_empty)],
                'unused_decisions_empty': [list(k) for k in space['keys'] if k not in exercised_empty],
                'width0_refined_passed': bool(base_ref['passed']),
                'width0_reason': base_ref.get('reason', 'ok' if base_ref['passed'] else 'failed'),
                'domain_product_size': domprod,
            }
            for fld, want in exp_detail.items():
                if _norm(det.get(fld)) != _norm(want):
                    errs.append('survival_detail:' + wkey + ':' + fld)
            try:
                cset = {ind_parse_alpha(a) for a in cert.get('final_surviving_assignments', [])}
            except Exception:
                errs.append('survival_parse:' + wkey); cset = set()
            if cset != iw['final_set']:
                errs.append('survival_final_set:' + wkey)
            cerr = _check_closure(iw['final_set'], space, RS, F0, F1, wnum)
            if cerr:
                errs.append('survival_closure:' + wkey)
        # width4 rejection trace
        rj = pr.get('rejection_trace_width4', {})
        iw4 = ind['4']
        if rj.get('passed') is not False or iw4['passed'] is not False:
            errs.append('rejection_passed')
        if rj.get('candidate_count') != iw4['candidate_count'] or rj.get('initial_nonviable_count') != iw4['initial_nonviable_count']:
            errs.append('rejection_counts')
        if rj.get('initial_nonviable_by_reason') != iw4['initial_nonviable_by_reason']:
            errs.append('rejection_initial_reason')
        if _norm(rj.get('iterations')) != _norm(iw4['iterations']):
            errs.append('rejection_iterations')
        for fld in ('candidate_by_size', 'initial_viable_by_size', 'initial_nonviable_by_size', 'elimination_round_count'):
            if _norm(rj.get(fld)) != _norm(iw4.get(fld)):
                errs.append('rejection_field:' + fld)
        rs = rj.get('resource_stats', {})
        if rs.get('candidate_count') != iw4.get('candidate_count') or rs.get('candidate_viability_records') != iw4.get('candidate_count') or rs.get('viability_checks_new_this_width') != (iw4.get('viability_checks_cached') - ind['3'].get('viability_checks_cached')) or rs.get('viability_cache_size') != iw4.get('viability_checks_cached') or rs.get('elimination_rounds') != iw4.get('elimination_round_count') or rs.get('fixed_point_checks') != iw4.get('fixed_point_checks'):
            errs.append('rejection_resource_stats')
        if rj.get('final_survivor_count') != 0 or rj.get('empty_survivor') is not False:
            errs.append('rejection_final')
        terr = _verify_rejection_tree(rj.get('rejection_certificate', {}), iw4, space, RS, F0, F1)
        if terr:
            errs.append('rejection_tree:' + terr[0])
        # minimal nonviable
        nonviable = set(iw4['initial_bad'].keys())
        expected_min = set()
        for a in nonviable:
            if all(a[:i] + a[i + 1:] not in nonviable for i in range(len(a))):
                expected_min.add(a)
        got_min = {ind_parse_alpha(x['assignment']) for x in rj.get('minimal_nonviable_assignments', [])}
        if got_min != expected_min or len(rj.get('minimal_nonviable_assignments', [])) != len(expected_min):
            errs.append('rejection_minimal_nonviable')
    if eight.get('all_have_D14') is not True or eight.get('all_width2_pass_width3_pass_width4_reject') is not True:
        errs.append('eight_summary_flags')
    # full-width lossless witnesses
    fw = pkg.get('full_width_lossless_survivors', {})
    fw_rows = fw.get('layouts', [])
    loss_rows = [r for r in ref['cert']['layout_outcomes']
                 if r['width']['w2'] and r['ground_truth_class'] == 'lossless']
    if fw.get('count') != 825 or len(fw_rows) != 825 or fw.get('ok') is not True or fw.get('all_operative_lossless_verified') is not True:
        errs.append('full_width_summary')
    fw_map = {(r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
               tuple(r['F0']), tuple(r['F1'])): r for r in fw_rows}
    loss_keys = {(r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
                  tuple(r['F0']), tuple(r['F1'])) for r in loss_rows}
    if set(fw_map) != loss_keys:
        errs.append('full_width_set')
    for key, rec in list(fw_map.items())[:825]:
        si, prof, lidx, F0, F1 = key
        RS, ctx = ref['rs_cache'][si]
        space = v36.ind_space(RS, ctx, F0, F1)
        try:
            alpha = ind_parse_alpha(rec.get('total_assignment', []))
        except Exception:
            errs.append('full_width_assignment_parse'); continue
        if [list(k) for k, v in alpha] != [list(k) for k in space['keys']]:
            errs.append('full_width_keys'); continue
        if any(v not in space['domains'][k] for k, v in alpha):
            errs.append('full_width_domain'); continue
        ev = ind_eval(RS, F0, F1, space, alpha)
        if not ev['ok']:
            errs.append('full_width_not_viable'); continue
        trans = {k: v for k, v in alpha}
        N, njson, err = r34._build_network_and_check(RS, ctx, prof, F0, F1, trans)
        if err:
            errs.append('full_width_network_build'); continue
        ok, info = v30.verify_network_realization(
            v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(prof))
        if not ok:
            errs.append('full_width_network_verify'); continue
        fib = {q: set() for q in range(RS.R)}
        for st, q in info.get('state_to_q', []):
            fib[int(q)].add(tuple(int(x) for x in st))
        ana = analyze_instance(prof, fib)
        if not ana.get('all_lossless_level1'):
            errs.append('full_width_lossless_boxes')
        h = hashlib.sha256(json.dumps(njson, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if rec.get('witness_network_sha256') != h:
            errs.append('full_width_network_hash')
        if rec.get('operational_exclusion_evidence') is not None:
            errs.append('full_width_exclusion_should_be_null')
        if rec.get('decision_count') != len(space['keys']) or rec.get('full_width') != len(space['keys']) or rec.get('required_cell_count') != len(space['required_cells']):
            errs.append('full_width_counts')
        for b in ('required_cells_covered', 'allowed_values_in_domains', 'full_width_criterion_holds',
                  'operational_network_verified', 'lossless_boxes_verified'):
            if rec.get(b) is not True:
                errs.append('full_width_flag:' + b)
        if rec.get('reachable_configs') != len(info.get('state_to_q', [])):
            errs.append('full_width_reachable')
    # benchmark sufficiency and absence
    bs = pkg.get('benchmark_sufficiency', {})
    if _norm(bs.get('width_survivors')) != _norm({'0': 937, '1': 835, '2': 833, '3': 833, '4': 825}):
        errs.append('benchmark_width_survivors')
    if bs.get('least_benchmark_sufficient_width') != 4 or bs.get('width4_survivor_count') != 825 or bs.get('lossless_total') != 825:
        errs.append('benchmark_sufficient_width')
    if bs.get('no_full_width_survivor_among_eight') is not True or bs.get('all_eight_least_rejecting_width4') is not True:
        errs.append('benchmark_flags')
    ab = pkg.get('absence_certificates', {})
    if ab.get('full_width_survivor_among_eight', {}).get('count') != 0 or ab.get('full_width_survivor_among_eight', {}).get('certified_exhaustive_absence') is not True:
        errs.append('absence_full_width_eight')
    if ab.get('nonlossless_full_width_survivor_in_benchmark', {}).get('count') != 0 or ab.get('nonlossless_full_width_survivor_in_benchmark', {}).get('certified_exhaustive_absence') is not True:
        errs.append('absence_nonlossless_full')
    if ab.get('unexpected_width4_rejections_among_lossless', {}).get('count') != 0 or ab.get('width4_survivor_nonlossless', {}).get('count') != 0:
        errs.append('absence_width4')
    fwi = pkg.get('full_width_implication', {})
    if fwi.get('status') != 'constructive_proved_in_lean' or len(fwi.get('lean_theorems', [])) != 5:
        errs.append('full_width_implication')
    # ordering metadata
    ordm = pkg.get('ordering', {})
    if ordm.get('layout_key') != ['profile_sum', 'profile_0', 'profile_1', 'raw_step', 'F0', 'F1', 'layout_indices']:
        errs.append('ordering_metadata')
    return not errs, {'errors': errs, 'layouts': 1182, 'eight': 8, 'full_width_lossless': len(fw_rows)}


def verify_tamper_set(pkg):
    tests = []
    def add(name, fn):
        bad = copy.deepcopy(pkg); fn(bad)
        ok, info = verify_package(bad)
        tests.append({'mutation': name, 'rejected': bool(not ok),
                      'reason': info.get('errors', [])[:2]})
    add('baseline_w0_count', lambda p: p['baseline_reproduction']['width_survivors'].__setitem__('w0', 938))
    add('baseline_mismatches', lambda p: p['baseline_reproduction'].__setitem__('mismatches', [{'bad': 1}]))
    add('baseline_digest', lambda p: p['baseline_reproduction'].__setitem__('outcome_digest', '0' * 64))
    add('eight_removed', lambda p: p['eight_serial']['layouts'].pop())
    add('false_minimal_width_3', lambda p: p['eight_serial']['layouts'][0].__setitem__('least_rejecting_width', 3))
    add('false_minimal_width_5', lambda p: p['eight_serial']['layouts'][0].__setitem__('least_rejecting_width', 5))
    add('false_width3_reject', lambda p: p['eight_serial']['layouts'][0]['width_outcomes'].__setitem__('3', False))
    add('false_width4_survivor', lambda p: (p['eight_serial']['layouts'][0]['width_outcomes'].__setitem__('4', True), p['eight_serial']['layouts'][0].__setitem__('full_width_survivor', True)))
    add('remove_w3_final_survivor', lambda p: p['eight_serial']['layouts'][0]['preceding_survival_certificates']['width3']['final_surviving_assignments'].pop())
    add('add_invalid_w3_survivor', lambda p: p['eight_serial']['layouts'][0]['preceding_survival_certificates']['width3']['final_surviving_assignments'].append(
        [[[[9, 9, 9], 0]]]))
    add('invalid_extension_domain', lambda p: p['eight_serial']['layouts'][0]['preceding_survival_certificates']['width3']['detail']['domains'].__setitem__('bad', []))
    add('rejection_tree_node_removed', lambda p: p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate']['nodes'].pop(
        next(iter(p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate']['nodes']))))
    add('rejection_tree_missing_cells', lambda p: next(n for n in p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate']['nodes'].values()
        if n.get('kind') == 'initial_nonviable' and n.get('reason') == 'required_box_unreachable').__setitem__('missing_cells', []))
    add('rejection_tree_max_depth', lambda p: p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate'].__setitem__('max_depth', 99))
    add('rejection_minimal_nonviable', lambda p: p['eight_serial']['layouts'][0]['rejection_trace_width4']['minimal_nonviable_assignments'].pop())
    add('rejection_candidate_count', lambda p: p['eight_serial']['layouts'][0]['rejection_trace_width4'].__setitem__('candidate_count', 1))
    add('full_width_count', lambda p: p['full_width_lossless_survivors'].__setitem__('count', 824))
    add('full_width_invalid_domain_value', lambda p: p['full_width_lossless_survivors']['layouts'][0]['total_assignment'][0].__setitem__(1, 99))
    add('full_width_missing_decision', lambda p: p['full_width_lossless_survivors']['layouts'][0]['total_assignment'].pop())
    add('full_width_bad_network_hash', lambda p: p['full_width_lossless_survivors']['layouts'][0].__setitem__('witness_network_sha256', '0' * 64))
    add('full_width_false_exclusion', lambda p: p['full_width_lossless_survivors']['layouts'][0].__setitem__('operational_exclusion_evidence', {'found': False}))
    add('least_sufficient_width_3', lambda p: p['benchmark_sufficiency'].__setitem__('least_benchmark_sufficient_width', 3))
    add('width4_survivor_count', lambda p: p['benchmark_sufficiency'].__setitem__('width4_survivor_count', 824))
    add('absence_full_width_count', lambda p: p['absence_certificates']['full_width_survivor_among_eight'].__setitem__('count', 1))
    def _bad_tree_ext(p):
        nodes = p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate']['nodes']
        node = next(n for n in nodes.values() if n.get('reason') == 'no_extension')
        node['detail']['domain'] = []
    add('rejection_tree_no_extension_domain', _bad_tree_ext)
    def _bad_tree_children(p):
        nodes = p['eight_serial']['layouts'][0]['rejection_trace_width4']['rejection_certificate']['nodes']
        node = next(n for n in nodes.values() if n.get('reason') == 'no_extension')
        node['children'] = node['children'][:-1]
    add('rejection_tree_no_extension_children', _bad_tree_children)
    add('full_width_implication_gap', lambda p: p['full_width_implication'].__setitem__('status', 'counterexample'))
    return {'count': len(tests), 'tests': tests, 'all_rejected': all(t['rejected'] for t in tests)}
