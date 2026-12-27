#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3 import core
ROOT=Path(__file__).resolve().parents[4]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'executions':r['finite_slice']['execution_count'],'schedules':r['finite_slice']['total_schedules_checked'],'max_visible':r['finite_slice']['max_visible_events'],'repair_ok':r['finite_slice']['repair_matches_reference_all'],'ok':r['ok']},sort_keys=True))
