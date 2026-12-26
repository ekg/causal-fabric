import json
from pathlib import Path
from . import lab, worker_harness

def build_all():
    checks = {'factorization': lab.factorization_check(),
              'projection_hierarchy': lab.projection_check(),
              'cutoff_tightness': lab.cutoff_check(),
              'certificate_verifier': lab.certificate_verifier_check()}
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'round': 32, 'prefix': 'R32REF', 'lane': 'round26_round32',
            'owner': 'round32-refinement', 'checks': checks,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks) - len(fails),
                        'failed_checks': fails}}

def main():
    out = Path(__file__).resolve().parent / 'data' / 'results.json'
    res = build_all()
    out.write_text(json.dumps(res, indent=2, sort_keys=True) + '\n')
    worker_harness.main()
    print(json.dumps(res['summary'], sort_keys=True))

if __name__ == '__main__':
    main()
