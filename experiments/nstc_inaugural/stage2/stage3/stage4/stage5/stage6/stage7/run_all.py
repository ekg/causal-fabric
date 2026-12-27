#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7 import core
ROOT=Path(__file__).resolve().parents[8]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'executions':r['summary']['execution_count'],'assignments':r['summary']['total_assignments'],'merged_stops':r['summary']['merged_stops'],'diagonal':[r['summary']['diagonal_subsets'],r['summary']['diagonal_stops'],r['summary']['diagonal_non_stops']],'ok':r['ok']},sort_keys=True))
