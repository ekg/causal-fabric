"""Independent verifier for Round-36 bounded-consistency evidence.

Reconstructs all 1182 Round-35 layouts, independent decision spaces,
width-1/2 pruning traces, fixed-point closure, outcome/pruning/convergence
statistics and minimal examples.  Does not import the Round-36 decision_filter
module for its verdict.
"""
from __future__ import annotations
import copy, json
from collections import Counter, deque
from itertools import combinations
from pathlib import Path

from experiments.round26_round30.core import build_context, local_family_options
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.core import analyze_instance
from experiments.round26_round32.counterexample import counterexample_spec
from experiments.round26_round32.round33.round34.round35 import core as r35

ROOT = Path(__file__).resolve().parents[6]
R35_CERT = ROOT / 'experiments/round26_round32/round33/round34/round35/data/certificate.json'
DECISION_FILTER = ROOT / 'experiments/round26_round32/round33/round34/round35/round36/decision_filter.py'
FORBIDDEN = ('complete_search_for', 'first_completion_search', 'layout_outcomes',
             'ground_truth', 'R35_CERT')

def _norm(x):
    if isinstance(x, dict):
        return {str(k): _norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_norm(v) for v in x]
    if isinstance(x, tuple):
        return [_norm(v) for v in x]
    return x


def _sha_ref():
    return None


def ind_space(RS, ctx, F0, F1):
    dom = {}
    unused = []
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                Y = ctx.step(i, X, a)
                if Y:
                    al = tuple(t for t, Z in enumerate(supps) if (Y & ~Z) == 0)
                    if not al:
                        return None
                    dom[(i, s, a)] = al
                else:
                    unused.append((i, s, a))
    req = frozenset((q, s0, s1) for q in range(RS.R)
                    for s0, X in enumerate(F0) if (X >> q) & 1
                    for s1, Y in enumerate(F1) if (Y >> q) & 1)
    return {'keys': sorted(dom), 'domains': dom, 'unused_slots': unused,
            'required_cells': req}


def ind_reach(RS, F0, F1, domains, fixed):
    if not ((F0[0] >> RS.q0) & 1) or not ((F1[0] >> RS.q0) & 1):
        return set(), set()
    seen = {(RS.q0, 0, 0)}; dq = deque(seen); exercised = set()
    while dq:
        q, s0, s1 = dq.popleft()
        for a in range(RS.A):
            if not RS.en(q, a):
                continue
            q2 = RS.step[q][a]
            k0 = (0, s0, a); k1 = (1, s1, a)
            if k0 in domains: exercised.add(k0)
            if k1 in domains: exercised.add(k1)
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


def ind_viable(RS, F0, F1, space, alpha):
    fixed = dict(alpha)
    domains = space['domains']; req = space['required_cells']
    seen, exercised = ind_reach(RS, F0, F1, domains, fixed)
    if not req.issubset(seen):
        return False, 'required_box_unreachable', seen, exercised
    for q, s0, s1 in sorted(req):
        for a in range(RS.A):
            if not RS.en(q, a):
                continue
            q2 = RS.step[q][a]; k0 = (0, s0, a); k1 = (1, s1, a)
            o0 = (fixed[k0],) if k0 in fixed else domains.get(k0, ())
            o1 = (fixed[k1],) if k1 in fixed else domains.get(k1, ())
            ok = False
            for t0 in o0:
                if not ((F0[t0] >> q2) & 1):
                    continue
                for t1 in o1:
                    if (F1[t1] >> q2) & 1:
                        ok = True; break
                if ok: break
            if not ok:
                return False, 'no_compatible_transition', seen, exercised
    return True, 'ok', seen, exercised


def _insert(alpha, key, val):
    return tuple(sorted(alpha + ((key, int(val)),)))


def _alpha_key(alpha):
    return tuple((tuple(k), int(v)) for k, v in alpha)


def ind_width(RS, ctx, F0, F1, width, full=False):
    if width == 0:
        r = r35.refined_filter(RS, ctx, F0, F1)
        return {'width': 0, 'passed': bool(r['passed']), 'reason': r.get('reason', 'ok')}
    base = r35.refined_filter(RS, ctx, F0, F1)
    space = ind_space(RS, ctx, F0, F1)
    if space is None:
        return {'width': width, 'passed': False, 'reason': 'no_decision_space'}
    keys = space['keys']; domains = space['domains']; req = space['required_cells']
    if not base['passed']:
        return {'width': width, 'passed': False, 'reason': 'width0_filter_failed',
                'decision_keys': keys, 'domains': domains, 'space': space}
    cand = {(): None}
    for k in keys:
        for v in domains[k]:
            cand[((k, int(v)),)] = None
    if width >= 2:
        for a, b in combinations(keys, 2):
            for va in domains[a]:
                for vb in domains[b]:
                    cand[tuple(sorted(((a, int(va)), (b, int(vb)))))] = None
    evalmap = {}
    init_viable = Counter(); init_bad = Counter(); init_bad_size = Counter()
    for alpha in cand:
        ok, reason, _, _ = ind_viable(RS, F0, F1, space, alpha)
        evalmap[alpha] = (ok, reason)
        if ok:
            init_viable[len(alpha)] += 1
        else:
            init_bad[reason] += 1; init_bad_size[len(alpha)] += 1
    S = {a for a, (ok, _) in evalmap.items() if ok}
    rounds = []; elim_reasons = Counter(); elim_sizes = Counter()
    full_rounds = []
    while True:
        removed = {}
        for alpha in sorted(S):
            reason = None; detail = None
            for i in range(len(alpha)):
                beta = alpha[:i] + alpha[i + 1:]
                if beta not in S:
                    reason = 'subassignment'; detail = _alpha_key(beta); break
            if reason is None and len(alpha) < width:
                assigned = {k for k, v in alpha}
                for d in keys:
                    if d in assigned:
                        continue
                    if not any(_insert(alpha, d, v) in S for v in domains[d]):
                        reason = 'no_extension'; detail = [list(d), list(domains[d])]; break
            if reason:
                removed[alpha] = (reason, detail)
        if not removed:
            break
        for alpha, (reason, detail) in removed.items():
            S.remove(alpha)
            elim_reasons[reason] += 1
            elim_sizes[len(alpha)] += 1
        rounds.append({
            'round': len(rounds) + 1,
            'eliminated_count': len(removed),
            'eliminated_by_reason': dict(sorted(Counter(r for r, _ in removed.values()).items())),
            'eliminated_by_size': dict(sorted(Counter(len(a) for a in removed).items())),
            'survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
            'empty_alive': () in S,
        })
        if full:
            full_rounds.append({
                'round': len(rounds),
                'eliminated': [{'assignment': [[list(k), v] for k, v in a],
                                'reason': reason,
                                'detail': detail}
                               for a, (reason, detail) in sorted(removed.items())],
            })
        if not S:
            break
    passed = () in S
    out = {
        'width': width, 'passed': bool(passed),
        'reason': 'empty_assignment_survived' if passed else 'empty_assignment_eliminated',
        'decision_keys': keys, 'domains': domains, 'space': space,
        'candidate_count': len(cand),
        'candidate_by_size': dict(sorted(Counter(len(a) for a in cand).items())),
        'initial_viable_by_size': dict(sorted(init_viable.items())),
        'initial_nonviable_by_size': dict(sorted(init_bad_size.items())),
        'initial_nonviable_by_reason': dict(sorted(init_bad.items())),
        'iterations': rounds,
        'elimination_round_count': len(rounds),
        'fixed_point_checks': len(rounds) + 1,
        'eliminated_by_rounds_reason': dict(sorted(elim_reasons.items())),
        'eliminated_by_rounds_size': dict(sorted(elim_sizes.items())),
        'final_survivors_by_size': dict(sorted(Counter(len(a) for a in S).items())),
        'final_survivor_count': len(S),
        'empty_survivor': bool(passed),
        'final_set': S,
        'init_set': {a for a, (ok, _) in evalmap.items() if ok},
    }
    if full:
        out['full_elimination_rounds'] = full_rounds
    return out


def _layout_key(row):
    return (sum(row['profile']), row['profile'][0], row['profile'][1],
            tuple(tuple(x) for x in row['raw_step']),
            tuple(sorted(row['F0'])), tuple(sorted(row['F1'])),
            tuple(row['layout_indices']))


def _layout_identity(row):
    return (row['spec_index'], tuple(row['profile']), tuple(row['layout_indices']),
            tuple(row['F0']), tuple(row['F1']))


_REF_CACHE = None


def independent_reference():
    global _REF_CACHE
    if _REF_CACHE is not None:
        return _REF_CACHE
    cert = json.loads(R35_CERT.read_text())
    gt_by_key = {_layout_identity(r): r for r in cert['layout_outcomes']}
    specs = {r['index']: r for r in cert['specs']}
    rows = []
    for si, rec in specs.items():
        RS = r35.residual_from_raw_step(tuple(tuple(x) for x in rec['raw_step']))
        ctx = build_context(RS)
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
                        ident = (si, profile, (ai, bi), tuple(F0), tuple(F1))
                        g = gt_by_key[ident]
                        w0 = ind_width(RS, ctx, F0, F1, 0)
                        w1 = ind_width(RS, ctx, F0, F1, 1)
                        w2 = ind_width(RS, ctx, F0, F1, 2)
                        cls = ('lossless' if g['lossless'] else
                               'unrestricted_only' if g['unrestricted'] else
                               'operational_impossible')
                        row = {
                            'spec_index': si, 'raw_step': rec['raw_step'], 'step': rec['step'],
                            'masks': rec['masks'], 'outputs': rec['outputs'], 'q0': rec['q0'],
                            'profile': list(profile), 'layout_indices': [ai, bi],
                            'F0': list(F0), 'F1': list(F1),
                            'ground_truth': {'static': bool(g['static']), 'refined': bool(g['refined']),
                                             'unrestricted': bool(g['unrestricted']), 'lossless': bool(g['lossless'])},
                            'ground_truth_class': cls,
                            'width': {'w0': bool(w0['passed']), 'w1': bool(w1['passed']), 'w2': bool(w2['passed'])},
                            'w0_res': w0, 'w1_res': w1, 'w2_res': w2,
                            'RS': RS, 'ctx': ctx,
                        }
                        rows.append(row)
    _REF_CACHE = {'rows': rows, 'gt_by_key': gt_by_key, 'specs': specs}
    return _REF_CACHE


def _verify_full_trace(trace, ind_full, width):
    raw_domains_map = dict(ind_full['domains'])
    raw_domains = {str(list(k)): list(v) for k, v in raw_domains_map.items()}
    trace = _norm(trace)
    ind_full = _norm(ind_full)
    errs = []
    if trace.get('passed') != ind_full['passed']:
        errs.append('trace_passed')
    if trace.get('reason') != ind_full['reason']:
        errs.append('trace_reason')
    detail = trace.get('detail') or {}
    if detail.get('decision_count') != len(ind_full['decision_keys']):
        errs.append('trace_decision_count')
    if detail.get('decision_count') is not None:
        expected_keys = [list(k) for k in ind_full['decision_keys']]
        if trace.get('decision_keys') != expected_keys:
            errs.append('trace_decision_keys')
    expected_dom = _norm(raw_domains)
    if trace.get('domains') != expected_dom:
        errs.append('trace_domains')
    if detail.get('required_cells') != [list(x) for x in sorted(ind_full['space']['required_cells'])]:
        errs.append('trace_required_cells')
    if detail.get('unused_local_transition_slots') != [list(x) for x in ind_full['space']['unused_slots']]:
        errs.append('trace_unused_slots')
    if trace.get('candidate_count') != ind_full['candidate_count']:
        errs.append('trace_candidate_count')
    for fld in ('candidate_by_size', 'initial_viable_by_size', 'initial_nonviable_by_size',
                'initial_nonviable_by_reason', 'final_survivors_by_size', 'eliminated_by_rounds_reason'):
        if _norm(trace.get(fld)) != _norm(ind_full.get(fld)):
            errs.append('trace_' + fld)
    if _norm(trace.get('initial_nonviable_by_size')) != _norm(ind_full['initial_nonviable_by_size']):
        errs.append('trace_initial_nonviable')
    if trace.get('elimination_round_count') != ind_full['elimination_round_count']:
        errs.append('trace_round_count')
    # Compare iterations coarse counts/reasons and empty flags; final set exact and closed
    tr_iters = trace.get('iterations') or []
    if len(tr_iters) != len(ind_full['iterations']):
        errs.append('trace_iter_len')
    else:
        for a, b in zip(tr_iters, ind_full['iterations']):
            for key in ('round', 'eliminated_count', 'eliminated_by_reason', 'eliminated_by_size',
                        'survivors_by_size', 'empty_alive'):
                if _norm(a.get(key)) != _norm(b.get(key)):
                    errs.append('trace_iter_' + key); break
    final = {_alpha_key(tuple((tuple(k), int(v)) for k, v in a)) for a in trace.get('final_surviving_assignments', [])}
    exp_final = {_alpha_key(a) for a in ind_full['final_set']}
    if final != exp_final:
        errs.append('trace_final_set')
    if trace.get('final_survivor_count') != len(exp_final):
        errs.append('trace_final_count')
    if trace.get('empty_survivor') != ind_full['passed']:
        errs.append('trace_empty_survivor')
    # Replay full elimination rounds justifications and check fixed-point closure on final set
    if 'full_elimination_rounds' in trace:
        rounds = trace.get('full_elimination_rounds') or []
        if len(rounds) != ind_full['elimination_round_count']:
            errs.append('trace_full_rounds_len')
        prev = set(ind_full['init_set'])
        for rnd in rounds:
            eliminated = set()
            for ev in rnd.get('eliminated', []):
                assn = tuple((tuple(k), int(v)) for k, v in ev.get('assignment', []))
                if assn in eliminated:
                    errs.append('trace_dup_eliminated'); continue
                if ev.get('reason') == 'subassignment':
                    det = ev.get('detail') or []
                    try:
                        beta = tuple((tuple(k), int(v)) for k, v in det)
                    except Exception:
                        errs.append('trace_bad_detail'); continue
                    if beta in prev or beta == assn:
                        errs.append('trace_bad_subassignment_justification')
                    elif len(assn) != len(beta) + 1 or not any(
                            beta == assn[:i] + assn[i + 1:] for i in range(len(assn))):
                        errs.append('trace_bad_subassignment_detail')
                elif ev.get('reason') == 'no_extension':
                    det = ev.get('detail') or {}
                    try:
                        d = tuple(det.get('decision'))
                        dom = det.get('domain')
                    except Exception:
                        errs.append('trace_bad_extension_detail'); continue
                    assigned = {tuple(k) for k, v in assn}
                    if tuple(d) in assigned or d not in raw_domains_map:
                        errs.append('trace_bad_extension_decision'); continue
                    if _norm(dom) != _norm(list(raw_domains_map[d])):
                        errs.append('trace_bad_extension_domain'); continue
                    if not all(_insert(assn, d, v) not in prev for v in raw_domains_map[d]):
                        errs.append('trace_bad_extension_justification')
                else:
                    errs.append('trace_unknown_reason')
                if assn not in prev:
                    errs.append('trace_elim_without_member')
                eliminated.add(assn)
            ridx = rnd.get('round', 0) - 1
            if ridx < 0 or ridx >= len(ind_full['iterations']) or len(eliminated) != ind_full['iterations'][ridx]['eliminated_count']:
                errs.append('trace_full_round_count')
            prev -= eliminated
        if prev != exp_final:
            errs.append('trace_final_not_replayed')
    return errs


def _check_closure(final_set, space, RS, F0, F1, width):
    errs = []
    for alpha in final_set:
        ok, _, _, _ = ind_viable(RS, F0, F1, space, alpha)
        if not ok:
            errs.append('closure_viability')
        for i in range(len(alpha)):
            if alpha[:i] + alpha[i + 1:] not in final_set:
                errs.append('closure_subassignment'); break
        if len(alpha) < width:
            assigned = {k for k, v in alpha}
            for d in space['keys']:
                if d in assigned:
                    continue
                if not any(_insert(alpha, d, v) in final_set for v in space['domains'][d]):
                    errs.append('closure_extension'); break
    return errs


def verify_package(pkg):
    pkg = _norm(copy.deepcopy(pkg))
    errs = []
    if not isinstance(pkg, dict) or pkg.get('ok') is not True:
        errs.append('ok_flag')
    # Filtering source audit
    src = DECISION_FILTER.read_text()
    forbidden_found = [t for t in FORBIDDEN if t in src]
    if forbidden_found:
        errs.append('filtering_forbidden_tokens:' + ','.join(forbidden_found))
    ia = pkg.get('filtering_input_audit', {})
    if ia.get('forbidden_complete_search_tokens_absent') is not True or ia.get('forbidden_tokens_found') != []:
        errs.append('filtering_audit_metadata')
    ordm = pkg.get('ordering', {})
    expected_order = ['profile_sum', 'profile_0', 'profile_1', 'raw_step', 'F0', 'F1', 'layout_indices']
    if ordm.get('layout_key') != expected_order or 'lexicographic' not in str(ordm.get('description', '')):
        errs.append('ordering_metadata')
    ref = independent_reference()
    ref_rows = ref['rows']; rows = pkg.get('layout_outcomes', [])
    if len(rows) != 1182 or len(ref_rows) != 1182:
        errs.append('layout_count')
    rmap = {}
    for r in rows:
        rmap[_layout_identity(r)] = r
    fmap = {_layout_identity(r): r for r in ref_rows}
    if set(rmap) != set(fmap):
        errs.append('layout_set_mismatch')
    else:
        for k, ind in fmap.items():
            pr = rmap[k]
            if pr.get('ground_truth_class') != ind['ground_truth_class']:
                errs.append('ground_truth_class')
            if pr.get('ground_truth') != ind['ground_truth']:
                errs.append('ground_truth_labels')
            for w in ('w0', 'w1', 'w2'):
                if pr.get('width', {}).get(w) != ind['width'][w]:
                    errs.append('width_outcome:' + w)
            if pr.get('decision_count') != len(ind['w1_res'].get('decision_keys', [])):
                errs.append('decision_count')
            if pr.get('unused_local_transition_slot_count') != len(ind['w1_res'].get('space', {}).get('unused_slots', [])):
                errs.append('unused_slot_count')
            if pr.get('required_cell_count') != len(ind['w1_res'].get('space', {}).get('required_cells', [])):
                errs.append('required_cell_count')
            # compare selected compact stats for width1/2
            for wkey, iw in [('w1_stats', ind['w1_res']), ('w2_stats', ind['w2_res'])]:
                ps = pr.get(wkey) or {}
                if ps.get('passed') != iw.get('passed'):
                    errs.append(wkey + '_passed')
                if iw.get('width', 1) >= 1 and 'candidate_count' in iw:
                    for fld, ival in [('candidate_count', iw['candidate_count']),
                                      ('candidate_by_size', iw['candidate_by_size']),
                                      ('initial_viable_by_size', iw['initial_viable_by_size']),
                                      ('initial_nonviable_count', sum(iw['initial_nonviable_by_size'].values())),
                                      ('initial_nonviable_by_size', iw['initial_nonviable_by_size']),
                                      ('initial_nonviable_by_reason', iw['initial_nonviable_by_reason']),
                                      ('elimination_round_count', iw['elimination_round_count']),
                                      ('iterations', iw['iterations']),
                                      ('eliminated_by_subassignment', iw['eliminated_by_rounds_reason'].get('subassignment', 0)),
                                      ('eliminated_no_extension', iw['eliminated_by_rounds_reason'].get('no_extension', 0)),
                                      ('final_survivor_count', iw['final_survivor_count']),
                                      ('final_survivors_by_size', iw['final_survivors_by_size']),
                                      ('empty_survivor', iw['empty_survivor'])]:
                        if _norm(ps.get(fld)) != _norm(ival):
                            errs.append(wkey + ':' + fld)
    # aggregate fields recomputed from reference
    w0 = [r for r in ref_rows if r['width']['w0']]
    w1 = [r for r in ref_rows if r['width']['w1']]
    w2 = [r for r in ref_rows if r['width']['w2']]
    loss = [r for r in ref_rows if r['ground_truth_class'] == 'lossless']
    unres_only = [r for r in ref_rows if r['ground_truth_class'] == 'unrestricted_only']
    impossible = [r for r in ref_rows if r['ground_truth_class'] == 'operational_impossible']
    exp_counts = {
        'w0_survivors': len(w0), 'w1_survivors': len(w1), 'w2_survivors': len(w2),
        'lossless_total': len(loss),
        'lossless_w2_survivors': sum(1 for r in loss if r['width']['w2']),
        'w1_improvement_over_w0': sum(1 for r in ref_rows if r['width']['w0'] and not r['width']['w1']),
        'w2_improvement_over_w1': sum(1 for r in ref_rows if r['width']['w1'] and not r['width']['w2']),
        'w2_improvement_over_w0': sum(1 for r in ref_rows if r['width']['w0'] and not r['width']['w2']),
        'unrestricted_only_total': len(unres_only),
        'unrestricted_only_w2_survivors': sum(1 for r in unres_only if r['width']['w2']),
        'operational_impossible_total': len(impossible),
        'operational_impossible_w2_survivors': sum(1 for r in impossible if r['width']['w2']),
    }
    if pkg.get('width_counts') != exp_counts:
        errs.append('width_counts')
    # nesting
    for r in ref_rows:
        if r['width']['w2'] and not r['width']['w1']:
            errs.append('nesting_w2_w1'); break
        if r['width']['w1'] and not r['width']['w0']:
            errs.append('nesting_w1_w0'); break
    if any(r['ground_truth_class'] == 'lossless' and not r['width']['w2'] for r in ref_rows):
        errs.append('unsound_lossless_deletion')
    # pruning tables
    classes = ['operational_impossible', 'unrestricted_only', 'lossless']
    pc = pkg.get('pruning_by_ground_truth_class', {})
    for c in classes:
        sub = [r for r in ref_rows if r['ground_truth_class'] == c]
        for w in ('w0', 'w1', 'w2'):
            surv = sum(1 for r in sub if r['width'][w])
            if pc.get('cumulative', {}).get(c, {}).get(w + '_survivors') != surv:
                errs.append('pruning_cum_surv:' + c + ':' + w)
            if pc.get('cumulative', {}).get(c, {}).get(w + '_rejected') != len(sub) - surv:
                errs.append('pruning_cum_rej:' + c + ':' + w)
        for w, prev, key in [('w0', None, 'w0_from_all'), ('w1', 'w0', 'w1_from_w0_survivors'),
                             ('w2', 'w1', 'w2_from_w1_survivors')]:
            rej = sum(1 for r in sub if (prev is None or r['width'][prev]) and not r['width'][w])
            if pc.get('incremental', {}).get(key, {}).get(c, {}).get('rejected') != rej:
                errs.append('pruning_inc:' + c + ':' + w)
    # absence
    ab = pkg.get('absence_certificates', {})
    if ab.get('lossless_pruned_by_width1', {}).get('count') != sum(1 for r in loss if not r['width']['w1']):
        errs.append('absence_lossless_w1')
    if ab.get('lossless_pruned_by_width2', {}).get('count') != sum(1 for r in loss if not r['width']['w2']):
        errs.append('absence_lossless_w2')
    if ab.get('operational_impossible_surviving_width2', {}).get('count') != sum(1 for r in impossible if r['width']['w2']):
        errs.append('absence_impossible_w2')
    exp_non1 = sum(1 for r in ref_rows if r['width']['w0'] and not r['width']['w1']
                   and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only'))
    exp_non2 = sum(1 for r in ref_rows if r['width']['w1'] and not r['width']['w2']
                   and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only'))
    if ab.get('width1_pruned_non_expected_classes', {}).get('count') != exp_non1 or ab.get('width1_pruned_non_expected_classes', {}).get('certified_exhaustive_absence') != (exp_non1 == 0):
        errs.append('absence_non_expected_w1')
    if ab.get('width2_pruned_non_expected_classes', {}).get('count') != exp_non2 or ab.get('width2_pruned_non_expected_classes', {}).get('certified_exhaustive_absence') != (exp_non2 == 0):
        errs.append('absence_non_expected_w2')
    if ab.get('lossless_pruned_by_width1', {}).get('certified_exhaustive_absence') != (sum(1 for r in loss if not r['width']['w1']) == 0):
        errs.append('absence_flag_lossless_w1')
    if ab.get('lossless_pruned_by_width2', {}).get('certified_exhaustive_absence') != (sum(1 for r in loss if not r['width']['w2']) == 0):
        errs.append('absence_flag_lossless_w2')
    if ab.get('operational_impossible_surviving_width2', {}).get('certified_exhaustive_absence') != (sum(1 for r in impossible if r['width']['w2']) == 0):
        errs.append('absence_flag_impossible_w2')
    fc = ab.get('width2_survivor_failure_classes', {})
    if fc.get('unrestricted_only') != sum(1 for r in unres_only if r['width']['w2']) or \
       fc.get('operational_impossible') != sum(1 for r in impossible if r['width']['w2']) or \
       fc.get('lossless') != sum(1 for r in loss if r['width']['w2']):
        errs.append('absence_w2_classes')
    # convergence stats recompute from reference
    conv = pkg.get('convergence_statistics', {})
    for wk, w in [('w1', 1), ('w2', 2)]:
        hist = Counter(); passr = Counter(); failr = Counter(); w0fail = 0
        for r in ref_rows:
            if not r['width']['w0']:
                w0fail += 1; continue
            iw = r[wk + '_res']
            rounds = iw.get('elimination_round_count', 0)
            hist[rounds] += 1
            (passr if r['width'][wk] else failr)[rounds] += 1
        ec = conv.get(wk, {})
        if _norm(ec.get('histogram_elimination_rounds')) != _norm(dict(sorted(hist.items()))) or \
           _norm(ec.get('pass_by_round')) != _norm(dict(sorted(passr.items()))) or \
           _norm(ec.get('fail_by_round')) != _norm(dict(sorted(failr.items()))) or \
           ec.get('width0_failed_not_run') != w0fail or \
           ec.get('max_elimination_rounds') != (max(hist) if hist else 0) or \
           ec.get('max_fixed_point_checks') != ((max(hist) + 1) if hist else 0):
            errs.append('convergence:' + wk)
    # separation minimal examples
    sep = pkg.get('separations', {})
    preds = {
        'w1_strict_improvement': lambda r: r['width']['w0'] and not r['width']['w1'],
        'w2_strict_improvement': lambda r: r['width']['w1'] and not r['width']['w2'],
        'w2_strict_improvement_over_w0': lambda r: r['width']['w0'] and not r['width']['w2'],
        'remaining_failure_width2_unrestricted_only': lambda r: r['width']['w2'] and r['ground_truth_class'] == 'unrestricted_only',
    }
    for name, fn in preds.items():
        xs = [r for r in ref_rows if fn(r)]
        sp = sep.get(name, {})
        if sp.get('qualifying_count') != len(xs) or sp.get('minimal_under_ordering') is not True:
            errs.append('sep_count_or_flag:' + name)
            continue
        if not xs:
            continue
        chosen = min(xs, key=_layout_key)
        if sp.get('spec_index') != chosen['spec_index'] or sp.get('profile') != chosen['profile'] or sp.get('layout_indices') != chosen['layout_indices'] or sp.get('F0') != chosen['F0'] or sp.get('F1') != chosen['F1']:
            errs.append('sep_metadata:' + name)
        if sp.get('spec', {}).get('raw_step') != chosen['raw_step'] or sp.get('spec', {}).get('step') != chosen['step']:
            errs.append('sep_spec_metadata:' + name)
        if _layout_key_ref(sp) != _layout_key(chosen):
            errs.append('sep_not_minimal:' + name)
        # check widths/traces
        f0 = tuple(sp['F0']); f1 = tuple(sp['F1']); prof = tuple(sp['profile'])
        RS = chosen['RS']; ctx = chosen['ctx']
        for wkey in ('w1', 'w2'):
            tr = sp.get('traces', {}).get(wkey)
            if tr is None:
                continue
            if tr.get('width') != int(wkey[1]):
                errs.append('trace_width:' + name)
            # independent full recomputation of this layout at that width
            iwfull = ind_width(RS, ctx, f0, f1, int(wkey[1]), full=True)
            terr = _verify_full_trace(tr, iwfull, int(wkey[1]))
            if terr:
                errs.append('trace:' + name + ':' + wkey + ':' + terr[0])
            cerr = _check_closure(iwfull['final_set'], iwfull['space'], RS, f0, f1, int(wkey[1]))
            if cerr:
                errs.append('closure_trace:' + name + ':' + cerr[0])
        # w0 must be refined pass/fail as declared
        w0ref = ind_width(RS, ctx, f0, f1, 0)
        if sp.get('width_outcomes', {}).get('w0') != w0ref['passed']:
            errs.append('sep_w0:' + name)
        # witness / exclusion evidence
        if sp.get('has_unrestricted_witness'):
            w = sp.get('unrestricted_search') or {}
            if not w.get('found') or not w.get('network'):
                errs.append('sep_witness_missing:' + name)
            else:
                ok, info = v30.verify_network_realization(
                    v30.residual_from_spec(RS.orig, RS.parts), w['network'], expected_profile=list(prof))
                if not ok:
                    errs.append('sep_witness_replay:' + name)
                else:
                    exp_supp = [[[q for q in range(RS.R) if (X >> q) & 1] for X in f0],
                                [[q for q in range(RS.R) if (X >> q) & 1] for X in f1]]
                    replay_supp = [
                        [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[0]) == s})
                         for s in range(prof[0])],
                        [sorted({int(q) for st, q in info.get('state_to_q', []) if int(st[1]) == s})
                         for s in range(prof[1])],
                    ]
                    if _norm(replay_supp) != _norm(exp_supp):
                        errs.append('sep_witness_replay_supports:' + name)
                    if _norm(w.get('supports')) != _norm(exp_supp):
                        errs.append('sep_witness_supports:' + name)
                    fib = {q: set() for q in range(RS.R)}
                    for st, q in info.get('state_to_q', []):
                        fib[int(q)].add(tuple(int(x) for x in st))
                    ana = analyze_instance(prof, fib)
                    if ana.get('all_lossless_level1') is not False or int(ana.get('total_loss_count', 0)) <= 0:
                        errs.append('sep_witness_lossy:' + name)
            le = sp.get('lossless_exclusion') or {}
            if le.get('found') is not False:
                errs.append('sep_lossless_exclusion:' + name)
        else:
            # no unrestricted witness: searches must report failure
            if (sp.get('unrestricted_search') or {}).get('found') is not False:
                errs.append('sep_unres_should_fail:' + name)
            if (sp.get('lossless_search') or {}).get('found') is not False:
                errs.append('sep_loss_should_fail:' + name)
        # independent replay of complete search evidence using preserved Round-35 search
        ur_replay = r35.complete_search_for(RS, ctx, prof, f0, f1, False)
        lr_replay = r35.complete_search_for(RS, ctx, prof, f0, f1, True)
        us = sp.get('unrestricted_search') or {}
        ls = sp.get('lossless_search') or {}
        if bool(us.get('found')) != bool(ur_replay.get('found')):
            errs.append('sep_unres_replay_found:' + name)
        if not lr_replay.get('found'):
            if (sp.get('lossless_exclusion') or {}).get('found') is not False:
                errs.append('sep_lossless_exclusion_replay:' + name)
            if ls.get('found') is not False or _norm(ls.get('branches')) != _norm(lr_replay.get('branches')) or _norm(ls.get('failure_reasons')) != _norm(lr_replay.get('failure_reasons')):
                errs.append('sep_lossless_replay_fields:' + name)
        else:
            errs.append('unexpected_lossless_witness:' + name)
    return not errs, {'errors': errs, 'layouts': len(ref_rows)}


def _layout_key_ref(sp):
    return (sum(sp['profile']), sp['profile'][0], sp['profile'][1],
            tuple(tuple(x) for x in sp['spec']['raw_step']),
            tuple(sorted(sp['F0'])), tuple(sorted(sp['F1'])), tuple(sp['layout_indices']))


def verify_tamper_set(pkg):
    tests = []
    def add(name, fn):
        bad = copy.deepcopy(pkg); fn(bad)
        ok, info = verify_package(bad)
        tests.append({'mutation': name, 'rejected': bool(not ok),
                      'reason': info.get('errors', [])[:2]})
    # unsound deletions
    add('delete_lossless_w1', lambda p: next(r for r in p['layout_outcomes']
        if r['ground_truth_class'] == 'lossless').__setitem__('width', {'w0': True, 'w1': False, 'w2': True}))
    add('delete_lossless_w2', lambda p: next(r for r in p['layout_outcomes']
        if r['ground_truth_class'] == 'lossless')['width'].__setitem__('w2', False))
    add('lossless_pruned_count', lambda p: p['absence_certificates']['lossless_pruned_by_width2'].__setitem__('count', 1))
    add('width2_survivors_edit', lambda p: p['width_counts'].__setitem__('w2_survivors', 832))
    add('removed_layout_row', lambda p: p['layout_outcomes'].pop())
    # invalid extensions / decisions
    add('invalid_domain_target', lambda p: p['separations']['w1_strict_improvement']['traces']['w1']['domains'].__setitem__(
        next(iter(p['separations']['w1_strict_improvement']['traces']['w1']['domains'])), [99]))
    add('invalid_decision_key', lambda p: p['separations']['w2_strict_improvement']['traces']['w2']['decision_keys'].append(
        [9, 9, 9]))
    add('bad_extension_justification', lambda p: p['separations']['w2_strict_improvement']['traces']['w2']['full_elimination_rounds'][0]['eliminated'][0].__setitem__('reason', 'subassignment'))
    def _bad_subassignment(p):
        rounds = p['separations']['w1_strict_improvement']['traces']['w1']['full_elimination_rounds']
        ev = next(e for r in rounds for e in r['eliminated'] if e.get('reason') == 'subassignment')
        ev['detail'] = [[[9, 9, 9], 0]]
    add('bad_subassignment_detail', _bad_subassignment)
    # incomplete closure / trace
    add('remove_final_survivor', lambda p: p['separations']['remaining_failure_width2_unrestricted_only']['traces']['w2']['final_surviving_assignments'].pop())
    add('remove_empty_survivor', lambda p: p['separations']['remaining_failure_width2_unrestricted_only']['traces']['w2']['final_surviving_assignments'].__setitem__(
        slice(None), [a for a in p['separations']['remaining_failure_width2_unrestricted_only']['traces']['w2']['final_surviving_assignments'] if a]))
    add('trace_round_count', lambda p: p['separations']['w2_strict_improvement']['traces']['w2'].__setitem__('elimination_round_count', 999))
    add('trace_iterations_edit', lambda p: p['separations']['w2_strict_improvement']['traces']['w2']['iterations'][0].__setitem__('eliminated_count', 999))
    add('trace_full_rounds_removed', lambda p: p['separations']['w2_strict_improvement']['traces']['w2'].__setitem__('full_elimination_rounds', []))
    # inconsistent metadata
    add('minimality_flag_false', lambda p: p['separations']['w1_strict_improvement'].__setitem__('minimal_under_ordering', False))
    add('minimal_spec_swap', lambda p: p['separations']['w1_strict_improvement'].__setitem__('spec_index', 26))
    add('pruning_class_edit', lambda p: p['pruning_by_ground_truth_class']['cumulative']['operational_impossible'].__setitem__('w1_survivors', 1))
    add('convergence_edit', lambda p: p['convergence_statistics']['w2'].__setitem__('max_elimination_rounds', 1))
    add('ordering_key_edit', lambda p: p['ordering'].__setitem__('layout_key', ['bad']))
    add('filter_audit_false', lambda p: p['filtering_input_audit'].__setitem__('forbidden_complete_search_tokens_absent', False))
    return {'count': len(tests), 'tests': tests, 'all_rejected': all(t['rejected'] for t in tests)}
