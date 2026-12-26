"""Independent deterministic Round-33 worker harness."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round32.round33 import core, verifier

def build_worker_results():
    sizes, fibers = core.round32_counterexample_instance()
    ana = core.analyze_instance(sizes, fibers)
    return {
        'harness': 'round26_round33/worker_harness.py',
        'counterexample_loss': ana['total_loss_count'],
        'counterexample_lossless': ana['all_lossless_level1'],
        'counterexample_per_residual': {q: v['loss_count'] for q, v in ana['per_residual'].items() if v['loss_count']},
        'bipartite_exhaustive_ok': core.exhaustive_bipartite_checks()['ok'],
        'k3_exhaustive_ok': core.exhaustive_k3_hierarchy()['ok'],
        'parity_samples_ok': core.parity_hierarchy_samples()['ok'],
        'invariant_ok': core.invariant_checks()['ok'],
        'memory_ok': core.memory_examples()['ok'],
        'diagonal_family_ok': core.diagonal_family_check()['ok'],
    }

def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p
