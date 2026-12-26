"""Independent deterministic Round-36 worker harness."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path
from experiments.round26_round32.round33.round34.round35.round36 import verifier


def build_worker_results():
    ref = verifier.independent_reference()
    rows = ref['rows']
    w0 = sum(1 for r in rows if r['width']['w0'])
    w1 = sum(1 for r in rows if r['width']['w1'])
    w2 = sum(1 for r in rows if r['width']['w2'])
    loss = [r for r in rows if r['ground_truth_class'] == 'lossless']
    unres_only = [r for r in rows if r['ground_truth_class'] == 'unrestricted_only']
    impossible = [r for r in rows if r['ground_truth_class'] == 'operational_impossible']
    def counts(rs, w): return sum(1 for r in rs if r['width'][w])
    return {
        'harness': 'round26_round32/round33/round34/round35/round36/worker_harness.py',
        'layouts': len(rows),
        'w0_survivors': w0, 'w1_survivors': w1, 'w2_survivors': w2,
        'lossless_total': len(loss), 'lossless_w2': counts(loss, 'w2'),
        'unrestricted_only_total': len(unres_only), 'unrestricted_only_w2': counts(unres_only, 'w2'),
        'operational_impossible_total': len(impossible), 'operational_impossible_w2': counts(impossible, 'w2'),
        'w1_improvement_over_w0': sum(1 for r in rows if r['width']['w0'] and not r['width']['w1']),
        'w2_improvement_over_w1': sum(1 for r in rows if r['width']['w1'] and not r['width']['w2']),
        'w2_improvement_over_w0': sum(1 for r in rows if r['width']['w0'] and not r['width']['w2']),
        'rounds_w1_histogram': dict(sorted(Counter(
            r['w1_res'].get('elimination_round_count', 0) for r in rows if r['width']['w0']).items())),
        'rounds_w2_histogram': dict(sorted(Counter(
            r['w2_res'].get('elimination_round_count', 0) for r in rows if r['width']['w0']).items())),
        'extended_decision_count_max': max(len(r['w1_res'].get('decision_keys', [])) for r in rows),
    }


def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p
