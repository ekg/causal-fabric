"""Round-36 bounded-consistency evaluation over all 1182 Round-35 layouts.

Filtering lives in decision_filter.py and never calls complete realization
search or consumes Round-35 outcome labels.  This module adds evaluation and
evidence assembly: ground-truth labels are matched from the read-only Round-35
certificate only after filtering; operational witnesses/exclusions use the
Round-35 complete search only as post-hoc evidence.
"""
from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path

from experiments.round26_round30.core import local_family_options
from experiments.round26_round32.round33.round34.round35 import core as r35
from experiments.round26_round32.round33.round34.round35.round36 import decision_filter as df

ROOT = Path(__file__).resolve().parents[6]
R35_CERT = ROOT / 'experiments/round26_round32/round33/round34/round35/data/certificate.json'
ORDER = ('profile_sum', 'profile_0', 'profile_1', 'raw_step', 'F0', 'F1', 'layout_indices')


def layout_key(row):
    return (sum(row['profile']), row['profile'][0], row['profile'][1],
            tuple(tuple(x) for x in row['raw_step']),
            tuple(sorted(row['F0'])), tuple(sorted(row['F1'])), tuple(row['layout_indices']))


def load_round35_ground_truth():
    cert = json.loads(R35_CERT.read_text())
    gt = {}
    for r in cert['layout_outcomes']:
        key = (r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
               tuple(r['F0']), tuple(r['F1']))
        gt[key] = {'static': bool(r['static']), 'refined': bool(r['refined']),
                   'unrestricted': bool(r['unrestricted']), 'lossless': bool(r['lossless'])}
    specs = {r['index']: r for r in cert['specs']}
    return cert, gt, specs


def enumerate_layout_inputs():
    fam = r35.family()
    layouts = []
    for rec in fam['specs']:
        si = rec['index']; RS = r35.rs_for_record(rec); ctx = r35.ctx_for_record(rec)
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
                        layouts.append({
                            'spec_index': si, 'raw_step': rec['raw_step'], 'step': rec['step'],
                            'masks': rec['masks'], 'outputs': rec['outputs'], 'q0': rec['q0'],
                            'profile': list(profile), 'layout_indices': [ai, bi],
                            'F0': list(F0), 'F1': list(F1),
                        })
    return layouts


def _compact_stats(res):
    if res.get('width') == 0 or 'candidate_count' not in res:
        return {'width': res.get('width'), 'passed': bool(res.get('passed')),
                'reason': res.get('reason')}
    return {
        'width': res['width'], 'passed': bool(res['passed']), 'reason': res['reason'],
        'decision_count': len(res.get('decision_keys', [])),
        'unused_local_transition_slot_count': res.get('detail', {}).get('unused_local_transition_slot_count'),
        'unused_local_transition_slots': res.get('detail', {}).get('unused_local_transition_slots'),
        'required_cell_count': res.get('detail', {}).get('required_cell_count'),
        'unused_decisions_empty': res.get('detail', {}).get('unused_decisions_empty'),
        'candidate_count': res.get('candidate_count'),
        'candidate_by_size': res.get('candidate_by_size'),
        'initial_viable_by_size': res.get('initial_viable_by_size'),
        'initial_survivors_by_size': res.get('initial_survivors_by_size'),
        'initial_nonviable_count': res.get('initial_nonviable_count'),
        'initial_nonviable_by_size': res.get('initial_nonviable_by_size'),
        'initial_nonviable_by_reason': res.get('initial_nonviable_by_reason'),
        'elimination_round_count': res.get('elimination_round_count'),
        'fixed_point_checks': res.get('fixed_point_checks'),
        'iterations': res.get('iterations'),
        'eliminated_by_subassignment': res.get('eliminated_by_subassignment'),
        'eliminated_no_extension': res.get('eliminated_no_extension'),
        'final_survivor_count': res.get('final_survivor_count'),
        'final_survivors_by_size': res.get('final_survivors_by_size'),
        'empty_survivor': res.get('empty_survivor'),
    }


def _full_trace(res):
    return {
        'width': res.get('width'), 'passed': bool(res.get('passed')),
        'reason': res.get('reason'), 'detail': res.get('detail'),
        'decision_keys': res.get('decision_keys'),
        'domains': res.get('domains'),
        'candidate_count': res.get('candidate_count'),
        'candidate_by_size': res.get('candidate_by_size'),
        'initial_viable_by_size': res.get('initial_viable_by_size'),
        'initial_survivors_by_size': res.get('initial_survivors_by_size'),
        'initial_nonviable_count': res.get('initial_nonviable_count'),
        'initial_nonviable_by_size': res.get('initial_nonviable_by_size'),
        'initial_nonviable_by_reason': res.get('initial_nonviable_by_reason'),
        'initial_nonviable_samples': res.get('initial_nonviable_samples'),
        'iterations': res.get('iterations'),
        'full_elimination_rounds': res.get('full_elimination_rounds'),
        'elimination_round_count': res.get('elimination_round_count'),
        'fixed_point_checks': res.get('fixed_point_checks'),
        'eliminated_by_rounds_reason': res.get('eliminated_by_rounds_reason'),
        'final_survivors_by_size': res.get('final_survivors_by_size'),
        'final_survivor_count': res.get('final_survivor_count'),
        'final_surviving_assignments': res.get('final_surviving_assignments'),
        'empty_survivor': res.get('empty_survivor'),
    }


def _exclusion_summary(res):
    return {k: res.get(k) for k in ('found', 'reason', 'branches', 'failure_reasons',
                                    'allowed_targets') if k in res}


def build_minimal_example(row, full_widths=(1, 2)):
    RS = r35.rs_for_record({'index': row['spec_index'], 'raw_step': row['raw_step']})
    ctx = r35.ctx_for_record({'index': row['spec_index'], 'raw_step': row['raw_step']})
    profile = tuple(row['profile']); F0 = tuple(row['F0']); F1 = tuple(row['F1'])
    traces = {}
    for w in full_widths:
        traces[f'w{w}'] = _full_trace(df.width_filter(RS, ctx, F0, F1, w, full_trace=True))
    traces['w0'] = r35.refined_filter(RS, ctx, F0, F1)
    unres = r35.complete_search_for(RS, ctx, profile, F0, F1, False)
    loss = r35.complete_search_for(RS, ctx, profile, F0, F1, True)
    ex = {
        'ordering': '(sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices)',
        'spec_index': row['spec_index'],
        'spec': {'raw_step': row['raw_step'], 'step': row['step'], 'masks': row['masks'],
                 'outputs': row['outputs'], 'q0': row['q0']},
        'profile': row['profile'], 'layout_indices': row['layout_indices'],
        'F0': row['F0'], 'F1': row['F1'],
        'round35_ground_truth': row['ground_truth'],
        'width_outcomes': row['width'],
        'traces': traces,
        'unrestricted_search': unres if unres.get('found') else _exclusion_summary(unres),
        'lossless_search': loss if loss.get('found') else _exclusion_summary(loss),
        'has_unrestricted_witness': bool(unres.get('found')),
        'lossless_exclusion': _exclusion_summary(loss) if not loss.get('found') else None,
    }
    return ex


def evaluate_all():
    layouts = enumerate_layout_inputs()
    cert, gt, specs = load_round35_ground_truth()
    gt_keys = set(gt.keys())
    input_keys = {(r['spec_index'], tuple(r['profile']), tuple(r['layout_indices']),
                   tuple(r['F0']), tuple(r['F1'])) for r in layouts}
    if input_keys != gt_keys:
        raise AssertionError(f'layout input/ground-truth mismatch {len(input_keys)} {len(gt_keys)}')
    rows = []
    for row in layouts:
        si = row['spec_index']; rec = specs[si]
        RS = r35.rs_for_record(rec); ctx = r35.ctx_for_record(rec)
        profile = tuple(row['profile']); F0 = tuple(row['F0']); F1 = tuple(row['F1'])
        key = (si, profile, tuple(row['layout_indices']), F0, F1)
        g = gt[key]
        if g['lossless']:
            cls = 'lossless'
        elif g['unrestricted']:
            cls = 'unrestricted_only'
        else:
            cls = 'operational_impossible'
        w0 = df.width_filter(RS, ctx, F0, F1, 0)
        w1 = df.width_filter(RS, ctx, F0, F1, 1)
        w2 = df.width_filter(RS, ctx, F0, F1, 2)
        ds = df.decision_space(RS, ctx, F0, F1)
        out = {
            'spec_index': si, 'raw_step': rec['raw_step'], 'step': rec['step'],
            'masks': rec['masks'], 'outputs': rec['outputs'], 'q0': rec['q0'],
            'profile': list(profile), 'layout_indices': row['layout_indices'],
            'F0': row['F0'], 'F1': row['F1'],
            'ground_truth_class': cls,
            'ground_truth': g,
            'width': {'w0': bool(w0['passed']), 'w1': bool(w1['passed']), 'w2': bool(w2['passed'])},
            'w1_stats': _compact_stats(w1),
            'w2_stats': _compact_stats(w2),
            'decision_count': len(ds.get('keys', [])) if ds.get('ok') else 0,
            'unused_local_transition_slot_count': len(ds.get('unused_slots', [])) if ds.get('ok') else 0,
            'required_cell_count': len(ds.get('required_cells', [])) if ds.get('ok') else 0,
        }
        rows.append(out)
    # Ordering of outcome rows follows input enumeration (spec, profile, option order).
    by_key = {layout_key(r): r for r in rows}
    classes = ['operational_impossible', 'unrestricted_only', 'lossless']
    class_counts_cum = {c: {'total': 0, 'w0_survivors': 0, 'w1_survivors': 0,
                            'w2_survivors': 0, 'w0_rejected': 0, 'w1_rejected': 0,
                            'w2_rejected': 0} for c in classes}
    for r in rows:
        c = class_counts_cum[r['ground_truth_class']]
        c['total'] += 1
        for w in ('w0', 'w1', 'w2'):
            c[w + '_survivors'] += int(r['width'][w])
            c[w + '_rejected'] += int(not r['width'][w])
    incremental = {
        'w0_from_all': {c: {'rejected': class_counts_cum[c]['w0_rejected'],
                            'survivors': class_counts_cum[c]['w0_survivors']} for c in classes},
        'w1_from_w0_survivors': {c: {
            'rejected': sum(1 for r in rows if r['ground_truth_class'] == c and r['width']['w0'] and not r['width']['w1']),
            'survivors': class_counts_cum[c]['w1_survivors']} for c in classes},
        'w2_from_w1_survivors': {c: {
            'rejected': sum(1 for r in rows if r['ground_truth_class'] == c and r['width']['w1'] and not r['width']['w2']),
            'survivors': class_counts_cum[c]['w2_survivors']} for c in classes},
    }
    # convergence histograms across all 1182 layouts
    def conv(width_key, stats_key):
        hist = Counter(); fails_w0 = 0; passes_by_round = Counter(); fails_by_round = Counter()
        for r in rows:
            if not r['width']['w0'] and r['ground_truth']['refined'] is False:
                # width k filter requires width0; width_filter returns width0_filter_failed
                fails_w0 += 1
                continue
            if not r['width']['w0']:
                # width0 filter failed even if ground truth refined flag mismatch should not occur
                fails_w0 += 1
                continue
            s = r[stats_key]
            rounds = s.get('elimination_round_count', 0)
            hist[rounds] += 1
            if r['width'][width_key]:
                passes_by_round[rounds] += 1
            else:
                fails_by_round[rounds] += 1
        return {'histogram_elimination_rounds': dict(sorted(hist.items())),
                'pass_by_round': dict(sorted(passes_by_round.items())),
                'fail_by_round': dict(sorted(fails_by_round.items())),
                'max_elimination_rounds': max(hist) if hist else 0,
                'max_fixed_point_checks': (max(hist) + 1) if hist else 0,
                'width0_failed_not_run': fails_w0}
    convergence = {'w1': conv('w1', 'w1_stats'), 'w2': conv('w2', 'w2_stats')}
    def minset(pred):
        xs = [r for r in rows if pred(r)]
        return xs, (min(xs, key=layout_key) if xs else None)
    w1_imp, w1_min = minset(lambda r: r['width']['w0'] and not r['width']['w1'])
    w2_imp, w2_min = minset(lambda r: r['width']['w1'] and not r['width']['w2'])
    w2_imp_w0, w2_min_w0 = minset(lambda r: r['width']['w0'] and not r['width']['w2'])
    rem_fail, rem_min = minset(lambda r: r['width']['w2'] and r['ground_truth_class'] == 'unrestricted_only')
    rem_imp, rem_imp_min = minset(lambda r: r['width']['w2'] and r['ground_truth_class'] == 'operational_impossible')
    # Minimal examples with full traces/evidence
    examples = {}
    if w1_min is not None:
        examples['w1_strict_improvement'] = build_minimal_example(w1_min, full_widths=(1,))
        examples['w1_strict_improvement']['qualifying_count'] = len(w1_imp)
        examples['w1_strict_improvement']['minimal_under_ordering'] = all(layout_key(r) >= layout_key(w1_min) for r in w1_imp)
    if w2_min is not None:
        examples['w2_strict_improvement'] = build_minimal_example(w2_min, full_widths=(1, 2))
        examples['w2_strict_improvement']['qualifying_count'] = len(w2_imp)
        examples['w2_strict_improvement']['minimal_under_ordering'] = all(layout_key(r) >= layout_key(w2_min) for r in w2_imp)
    if w2_min_w0 is not None:
        examples['w2_strict_improvement_over_w0'] = build_minimal_example(w2_min_w0, full_widths=(1, 2))
        examples['w2_strict_improvement_over_w0']['qualifying_count'] = len(w2_imp_w0)
        examples['w2_strict_improvement_over_w0']['minimal_under_ordering'] = all(layout_key(r) >= layout_key(w2_min_w0) for r in w2_imp_w0)
    if rem_min is not None:
        examples['remaining_failure_width2_unrestricted_only'] = build_minimal_example(rem_min, full_widths=(1, 2))
        examples['remaining_failure_width2_unrestricted_only']['qualifying_count'] = len(rem_fail)
        examples['remaining_failure_width2_unrestricted_only']['minimal_under_ordering'] = all(layout_key(r) >= layout_key(rem_min) for r in rem_fail)
    # no operational-impossible survivors at width2
    absence = {
        'lossless_pruned_by_width1': {
            'count': sum(1 for r in rows if r['ground_truth_class'] == 'lossless' and not r['width']['w1']),
            'scope': 'all 825 lossless layouts among 1182',
            'certified_exhaustive_absence': sum(1 for r in rows if r['ground_truth_class'] == 'lossless' and not r['width']['w1']) == 0},
        'lossless_pruned_by_width2': {
            'count': sum(1 for r in rows if r['ground_truth_class'] == 'lossless' and not r['width']['w2']),
            'scope': 'all 825 lossless layouts among 1182',
            'certified_exhaustive_absence': sum(1 for r in rows if r['ground_truth_class'] == 'lossless' and not r['width']['w2']) == 0},
        'operational_impossible_surviving_width2': {
            'count': len(rem_imp),
            'scope': 'all 321 operationally impossible static-passing layouts',
            'certified_exhaustive_absence': len(rem_imp) == 0,
            'note': 'Width-0 leaves 76 of 321 (the 245 refined failures are already gone); width-1 eliminates all remaining 76; width-2 adds none.'},
        'width2_survivor_failure_classes': {
            'operational_impossible': len(rem_imp),
            'unrestricted_only': len(rem_fail),
            'lossless': sum(1 for r in rows if r['width']['w2'] and r['ground_truth_class'] == 'lossless'),
            'note': 'Width-2 survivors are exactly 825 lossless plus 8 unrestricted-only layouts; no general sufficiency claim beyond benchmark.'},
        'width1_pruned_non_expected_classes': {
            'count': sum(1 for r in rows if r['width']['w0'] and not r['width']['w1']
                         and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only')),
            'certified_exhaustive_absence': sum(1 for r in rows if r['width']['w0'] and not r['width']['w1']
                         and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only')) == 0},
        'width2_pruned_non_expected_classes': {
            'count': sum(1 for r in rows if r['width']['w1'] and not r['width']['w2']
                         and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only')),
            'certified_exhaustive_absence': sum(1 for r in rows if r['width']['w1'] and not r['width']['w2']
                         and r['ground_truth_class'] not in ('operational_impossible', 'unrestricted_only')) == 0},
    }
    # source audit confirming filtering module has no complete-search calls
    src = (Path(__file__).parent / 'decision_filter.py').read_text()
    forbidden = [t for t in ('complete_search_for', 'first_completion_search', 'layout_outcomes',
                             'ground_truth', 'R35_CERT') if t in src]
    return {
        'ok': True,
        'ordering': {
            'layout_key': list(ORDER),
            'description': 'lexicographic minimality: (sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices)',
            'width_semantics': 'width0 = Round-35 refined transition-aware filter; width k>=1 requires width0 plus bounded-consistency fixed point over partial assignments of size <= k to reusable local transition decisions',
            'decision_definition': 'decision keys (i,s,a) where local step support ctx.step(i,F_i[s],a) is nonempty; domain = all support-contained target states; keys with empty local step are unused local-transition slots and are recorded explicitly',
            'conditional_unused_policy': 'decisions whose action is not enabled at any reachable residual are not decision keys (recorded as unused_local_transition_slots); under a partial assignment, decisions not exercised in the compatible over-approximation are recorded as unused_decisions_empty/unused_decisions; extension checks still range over all decision keys, and fixing an unused key leaves the compatible reach set unchanged. Width-0 filtered layouts do not enter width-1/2 assignment pipelines.',
        },
        'filtering_input_audit': {
            'decision_filter_path': 'experiments/round26_round32/round33/round34/round35/round36/decision_filter.py',
            'forbidden_complete_search_tokens_absent': len(forbidden) == 0,
            'forbidden_tokens_found': forbidden,
            'note': 'complete_search_for is called only after filtering for ground-truth classification corroboration and minimal operational witness/exclusion evidence; it does not participate in filtering.',
        },
        'layout_count': len(rows),
        'width_counts': {
            'w0_survivors': sum(1 for r in rows if r['width']['w0']),
            'w1_survivors': sum(1 for r in rows if r['width']['w1']),
            'w2_survivors': sum(1 for r in rows if r['width']['w2']),
            'lossless_total': sum(1 for r in rows if r['ground_truth_class'] == 'lossless'),
            'lossless_w2_survivors': sum(1 for r in rows if r['ground_truth_class'] == 'lossless' and r['width']['w2']),
            'w1_improvement_over_w0': len(w1_imp),
            'w2_improvement_over_w1': len(w2_imp),
            'w2_improvement_over_w0': len(w2_imp_w0),
            'unrestricted_only_total': sum(1 for r in rows if r['ground_truth_class'] == 'unrestricted_only'),
            'unrestricted_only_w2_survivors': len(rem_fail),
            'operational_impossible_total': sum(1 for r in rows if r['ground_truth_class'] == 'operational_impossible'),
            'operational_impossible_w2_survivors': len(rem_imp),
        },
        'pruning_by_ground_truth_class': {
            'cumulative': class_counts_cum,
            'incremental': incremental,
            'note': 'operational_impossible=321 static-pass/no-unrestricted; unrestricted_only=36 unrestricted/no-lossless; lossless=825. Width0 rejects 245 impossible; width1 adds 76 impossible + 26 unrestricted_only; width2 adds 0 impossible + 2 unrestricted_only.'
        },
        'convergence_statistics': convergence,
        'separations': examples,
        'absence_certificates': absence,
        'layout_outcomes': rows,
        'scope_note': 'Two-component all-shared-action semantics; exact supports; private/proper-subset actions outside scope. Width-2 leaves 8 unrestricted-only layouts; finite benchmark absence is not extrapolated to general sufficiency. Componentwise local state profiles <=3 are inherited from Round-35 mandatory benchmark.',
    }
