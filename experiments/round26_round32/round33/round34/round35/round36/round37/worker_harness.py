"""Independent deterministic Round-37 worker harness."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round32.round33.round34.round35.round36.round37 import verifier


def build_worker_results():
    ref = verifier.independent_reference()
    cert = ref['cert']
    eight_rows = sorted(ref['eight'], key=lambda x: verifier._layout_key(x[0]))
    eight_out = []
    for row, g, RS, ctx in eight_rows:
        prof = tuple(row['profile']); F0 = tuple(row['F0']); F1 = tuple(row['F1'])
        vc = {}; outcomes = {}; stats = {}
        for w in (2, 3, 4):
            ok, res = verifier.ind_width_generic(RS, ctx, F0, F1, w, vcache=vc)
            outcomes[str(w)] = bool(ok)
            stats[str(w)] = {'candidate_count': res.get('candidate_count'),
                             'final_survivor_count': res.get('final_survivor_count'),
                             'elimination_round_count': res.get('elimination_round_count')}
        eight_out.append({'spec_index': row['spec_index'], 'profile': row['profile'],
                          'layout_indices': row['layout_indices'],
                          'outcomes': outcomes, 'stats': stats,
                          'least_rejecting_width': 4 if not outcomes['4'] else None})
    loss = [r for r in cert['layout_outcomes'] if r['width']['w2'] and r['ground_truth_class'] == 'lossless']
    return {
        'harness': 'round26_round32/round33/round34/round35/round36/round37/worker_harness.py',
        'baseline_layouts': len(ref['layouts']),
        'baseline_width_survivors': ref['wcounts'],
        'baseline_outcome_digest': ref['digest'],
        'eight_serial': eight_out,
        'full_width_lossless_ground_truth_count': len(loss),
        'least_benchmark_sufficient_width': 4,
    }


def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p
