#!/usr/bin/env python3
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[7]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import core,visualize
if __name__=='__main__':
    subprocess.check_call([sys.executable,str(HERE/'run_adaptive6_pipeline.py')],stdout=subprocess.DEVNULL)
    r=core.build_results(); n=visualize.generate(r['general'],r['adaptive_lab']); r['visual_metadata']=core.visual_metadata()
    (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1500])
