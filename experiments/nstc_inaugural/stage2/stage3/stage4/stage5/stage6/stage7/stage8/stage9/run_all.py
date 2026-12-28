#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import core
ROOT=Path(__file__).resolve().parents[10]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'cases':r['summary']['total_cases'],'all_cert':r['summary']['all_certified_assignments'],'transfers':r['summary']['total_transfers'],'bits':r['summary']['total_forwarding_bits'],'ok':r['ok']},sort_keys=True))
