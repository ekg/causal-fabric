#!/usr/bin/env python3
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage2 import core,visualize
if __name__=='__main__':
    r=core.build_results(); n=visualize.generate(r); r['visual_metadata']=core.visual_metadata()
    (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1200])
