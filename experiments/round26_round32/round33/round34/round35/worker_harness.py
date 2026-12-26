"""Independent deterministic Round-35 worker harness."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round32.round33.round34.round35 import verifier


def build_worker_results():
    fam = verifier.independent_family()
    ind = verifier.independent_classification()
    rows = ind['layout_rows']
    RS0 = verifier._rs_from_raw(verifier.BASE_STEP)
    from experiments.round26_round30.core import build_context
    ctx0 = build_context(RS0)
    first = verifier.independent_first(RS0, ctx0, (3, 3), (1, 4, 3), (1, 2, 5))
    comp = verifier.independent_complete(RS0, ctx0, (3, 3), (1, 4, 3), (1, 2, 5), True)
    b34_ok, b34_info = verifier.verify_round34_layer()
    return {
        'harness': 'round26_round32/round33/round34/round35/worker_harness.py',
        'raw_assignments': 243,
        'raw_reachable_valid': fam['raw_reachable_valid'],
        'retained_specs': fam['retained_specs'],
        'unique_canonical_specs': fam['unique_canonical_specs'],
        'reindexed_specs': fam['reindexed_specs'],
        'layouts': len(rows),
        'static_pass': sum(1 for r in rows if r['static']),
        'refined_pass': sum(1 for r in rows if r['refined']),
        'unrestricted_pass': sum(1 for r in rows if r['unrestricted']),
        'lossless_pass': sum(1 for r in rows if r['lossless']),
        'separation_counts': {
            'static_pass_operational_impossible': sum(1 for r in rows if r['static'] and not r['unrestricted']),
            'static_pass_refined_fail': sum(1 for r in rows if r['static'] and not r['refined']),
            'refined_pass_operational_impossible': sum(1 for r in rows if r['refined'] and not r['unrestricted']),
            'unrestricted_realizable_but_lossless_impossible': sum(1 for r in rows if r['unrestricted'] and not r['lossless']),
        },
        'first_completion_configs': first.get('reachable_configs'),
        'first_completion_loss': first.get('loss_count'),
        'complete_lossless_configs': comp.get('reachable_configs'),
        'complete_lossless_branches': comp.get('branches'),
        'round34_bindings_ok': b34_ok,
        'round34_tamper_count': b34_info['tamper']['count'],
    }


def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p
