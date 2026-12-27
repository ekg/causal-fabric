#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4 import core
ROOT=Path(__file__).resolve().parents[5]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'deadline':r['deadline_slice']['execution_count'],'deadline_schedules':r['deadline_slice']['total_schedules_checked'],'cond_equiv':r['deadline_slice']['correctness_condition_equiv_all'],'enc_vc_cheaper':r['encoding_comparison']['summary']['vc_cheaper_count'],'ok':r['ok']},sort_keys=True))
