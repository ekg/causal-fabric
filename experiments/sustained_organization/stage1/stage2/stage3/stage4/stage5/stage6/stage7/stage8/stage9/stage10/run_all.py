#!/usr/bin/env python3
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[11]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import core,visualize
if __name__=='__main__':
    r=core.build_results(); n=visualize.generate(r); r['visual_metadata']=core.visual_metadata()
    (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1000])
