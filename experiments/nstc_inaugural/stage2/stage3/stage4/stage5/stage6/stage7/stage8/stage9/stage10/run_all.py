#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import core
ROOT=Path(__file__).resolve().parents[11]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'timezero':r['summary']['timezero_cases'],'all_surv':r['summary']['all_survivors_certified_total'],'universal':r['summary']['universal_assignments'],'ok':r['ok']},sort_keys=True))
