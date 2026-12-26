#!/usr/bin/env python3
"""Run Round-28 exact distributed realization laboratory and write results."""
from __future__ import annotations
import json
from pathlib import Path
from .core import CAPS
from .lab import build_all

def main():
    root=Path(__file__).resolve().parent
    (root/'data').mkdir(exist_ok=True)
    lab=build_all()
    out={'lane':'round26_round28','owner':'round28-distributed','round':28,'prefix':'R28DST',
         'parameters':CAPS,'checks':lab['checks'],'summary':lab['summary']}
    text=json.dumps(out,indent=2,sort_keys=True,default=list)+'\n'
    (root/'data'/'results.json').write_text(text,encoding='utf-8')
    print(json.dumps(out['summary'],sort_keys=True))
    return 0 if out['summary']['failed_checks']==[] else 1

if __name__=='__main__':
    raise SystemExit(main())
