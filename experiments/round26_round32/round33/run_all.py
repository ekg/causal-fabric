import json
from pathlib import Path
from . import lab, worker_harness

def build_all():
    c = lab.run_checks()
    checks = c['checks']
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'round': 33, 'prefix': 'R33LOSS', 'lane': 'round26_round32.round33',
            'owner': 'round33-projection-loss',
            'checks': checks, 'projection_loss_detail': c,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks)-len(fails),
                        'failed_checks': fails}}

def main():
    base = Path(__file__).resolve().parent
    res = build_all()
    (base/'data'/'results.json').write_text(json.dumps(res, indent=2, sort_keys=True) + '\n')
    (base/'data'/'projection_certificate.json').write_text(json.dumps(res['projection_loss_detail']['certificate'], indent=2, sort_keys=True) + '\n')
    worker_harness.main()
    print(json.dumps(res['summary'], sort_keys=True))

if __name__ == '__main__':
    main()
