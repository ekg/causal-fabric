#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6 import core
ROOT=Path(__file__).resolve().parents[7]
if __name__=='__main__':
    r=core.build_results(); out=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/data/results.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'executions':r['summary']['execution_count'],'v1':r['summary']['total_v1_bits'],'v2':r['summary']['total_v2_bits'],'omission_subsets':r['summary']['omission_subsets_checked'],'dup_perms':r['summary']['duplication_permutations'],'ok':r['ok']},sort_keys=True))
