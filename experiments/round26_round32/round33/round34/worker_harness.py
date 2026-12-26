"""Independent deterministic Round-34 worker harness."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round32.round33.round34 import core, verifier

def build_worker_results():
    pkg = core.budget_classification()
    ok, info = verifier.verify_package(pkg)
    tam = verifier.verify_tamper_set(pkg)
    counts = {}
    for p in [(3,3),(3,4),(4,3),(4,4),(5,5)]:
        counts[str(p)] = verifier.independent_filtered_count(p)
    return {'harness': 'round26_round32/round33/round34/worker_harness.py',
            'classification_ok': bool(pkg['ok']),
            'verifier_ok': bool(ok), 'verifier_detail': info,
            'tamper_all_rejected': bool(tam['all_rejected']), 'tamper_count': tam['count'],
            'excluded_filter_counts': counts,
            'min_peak_lossless': pkg['lossless']['min_peak'],
            'min_total_lossless': pkg['lossless']['min_total'],
            'min_peak_unrestricted': pkg['unrestricted']['min_peak'],
            'min_total_unrestricted': pkg['unrestricted']['min_total'],
            'premium': pkg['correlation_elimination_premium']}

def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p
