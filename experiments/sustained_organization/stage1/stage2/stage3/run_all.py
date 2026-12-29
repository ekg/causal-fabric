#!/usr/bin/env python3
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[4]))
from experiments.sustained_organization.stage1.stage2.stage3 import core
if __name__=='__main__':
    subprocess.check_call([sys.executable,str(HERE/'run_adaptive3_pipeline.py')],stdout=subprocess.DEVNULL)
    r=core.build_results(); (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps(r['summary'],sort_keys=True))
