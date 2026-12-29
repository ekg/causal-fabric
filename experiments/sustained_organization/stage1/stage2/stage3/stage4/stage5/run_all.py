#!/usr/bin/env python3
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[6]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5 import general_monotonicity,core,visualize
if __name__=='__main__':
    subprocess.check_call([sys.executable,str(HERE/'run_adaptive5_pipeline.py')],stdout=subprocess.DEVNULL)
    m=general_monotonicity.build_general(); ad=json.loads((HERE/'data/adaptive5_summary.json').read_text())
    n=visualize.generate(m,ad); r=core.build_results(m,ad)
    (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1500])
