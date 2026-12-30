import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage4 import core,visualize
if __name__=='__main__':
 r=core.build_results(); n=visualize.generate(r); r['visual_metadata']=core.visual_metadata()
 raw={'baseline':core.BASELINE,'general_worlds':r['open_frontiers']['general']['worlds'],
      'calibration_raw':r['open_frontiers']['calibration']['raw'],
      'physical_raw':{'scale_factors':['1','2'],'operational_pair':r['open_frontiers']['physical']['observational_equivalence_pair']['worlds']}}
 (HERE/'data/raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
 (HERE/'data/results.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
 print('visuals',n,'summary',json.dumps(r['summary'],sort_keys=True)[:1500])
