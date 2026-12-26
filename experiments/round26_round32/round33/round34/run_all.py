import json
from pathlib import Path
from . import lab, worker_harness

def build_all():
    c = lab.run_checks()
    res = {'round': 34, 'prefix': 'R34MEM', 'lane': 'round26_round32.round33.round34',
           'owner': 'round34-lossless-memory',
           'checks': c['checks'], 'synthesis_detail': c,
           'summary': {'check_count': c['summary']['check_count'],
                       'checks_passed': c['summary']['checks_passed'],
                       'failed_checks': c['summary']['failed_checks']}}
    return res

def main():
    base = Path(__file__).resolve().parent
    res = build_all()
    (base/'data'/'results.json').write_text(json.dumps(res, indent=2, sort_keys=True) + '\n')
    (base/'data'/'synthesis_certificate.json').write_text(json.dumps(res['synthesis_detail']['certificate'], indent=2, sort_keys=True) + '\n')
    worker_harness.main()
    print(json.dumps(res['summary'], sort_keys=True))
if __name__ == '__main__':
    main()
