#!/usr/bin/env python3
import json
from pathlib import Path
from experiments.geometry_emergence.stage1 import core
if __name__=='__main__':
    r=core.build_results()
    p=Path(__file__).resolve().parent/'data/results.json'
    p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps(r['summary'],sort_keys=True))
