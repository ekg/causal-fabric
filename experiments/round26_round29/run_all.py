#!/usr/bin/env python3
import json
from pathlib import Path
from .lab import build_all
def main():
 root=Path(__file__).resolve().parent; (root/'data').mkdir(exist_ok=True)
 lab=build_all()
 out={'lane':'round26_round29','owner':'round29-availability','round':29,'prefix':'R29AVL','checks':lab['checks'],'summary':lab['summary']}
 (root/'data'/'results.json').write_text(json.dumps(out,indent=2,sort_keys=True,default=list)+'\n')
 print(json.dumps(out['summary'],sort_keys=True)); return 0 if out['summary']['failed_checks']==[] else 1
if __name__=='__main__': raise SystemExit(main())
