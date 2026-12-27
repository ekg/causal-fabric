#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5 import core
ROOT=Path(__file__).resolve().parents[6]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'executions':r['adversarial_family']['execution_count'],'perms':r['summary']['permutations_checked'],'all_stop':r['summary']['all_fair_schedules_stop'],'all_safe':r['summary']['all_stop_outputs_correct'],'ok':r['ok']},sort_keys=True))
