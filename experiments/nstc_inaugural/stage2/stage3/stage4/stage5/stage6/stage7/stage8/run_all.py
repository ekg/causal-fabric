#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8 import core
ROOT=Path(__file__).resolve().parents[9]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'cases':r['summary']['total_cases'],'graphs':r['summary']['graph_count'],'all_cert':r['summary']['all_certified_assignments'],'stage7':r['stage7_reproduction']['matches_stage7'],'ok':r['ok']},sort_keys=True))
