import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage5 import core,visualize
if __name__=='__main__':
 r=core.build_results(); n=visualize.generate(r); r['visual_metadata']=core.visual_metadata()
 raw={'baseline':core.BASELINE,'general':r['open_frontiers']['general'],'calibration_raw':r['open_frontiers']['calibration']['raw']}
 (HERE/'data/raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
 (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
 print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1600])
