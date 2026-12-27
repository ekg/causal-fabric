"""Run Round-37 lane and write reproducible data artifacts."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round32.round33.round34.round35.round36.round37 import lab, worker_harness


def build_all():
    c = lab.run_checks()
    return {'round': 37, 'prefix': 'R37AWK', 'lane': 'round26_round32.round33.round34.round35.round36.round37',
            'owner': 'round37-arbitrary-width',
            'checks': c['checks'], 'synthesis_detail': c,
            'summary': {'check_count': c['summary']['check_count'],
                        'checks_passed': c['summary']['checks_passed'],
                        'failed_checks': c['summary']['failed_checks']}}


def main():
    base = Path(__file__).resolve().parent
    (base / 'data').mkdir(parents=True, exist_ok=True)
    res = build_all()
    (base / 'data' / 'results.json').write_text(json.dumps(res, indent=2, sort_keys=True) + '\n')
    (base / 'data' / 'certificate.json').write_text(json.dumps(res['synthesis_detail']['certificate'], indent=2, sort_keys=True) + '\n')
    worker_harness.main()
    print(json.dumps(res['summary'], sort_keys=True))


if __name__ == '__main__':
    main()
