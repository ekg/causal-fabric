#!/usr/bin/env python3
"""Run Round-27 exact inverse realization laboratory and write deterministic results."""
from __future__ import annotations
import json
from pathlib import Path
from .core import build_all, CAPS

def main():
    root=Path(__file__).resolve().parent
    (root/'data').mkdir(exist_ok=True)
    checks=build_all()
    out={
      'lane':'round26_round27',
      'owner':'round27-inverse',
      'round':27,
      'prefix':'R27INV',
      'parameters':CAPS,
      'checks':checks['checks'],
      'summary':checks['summary'],
    }
    text=json.dumps(out,indent=2,sort_keys=True,default=list)+'\n'
    (root/'data'/'results.json').write_text(text,encoding='utf-8')
    print(json.dumps(out['summary'],sort_keys=True))
    return 0 if out['summary']['failed_checks']==[] else 1

if __name__=='__main__':
    raise SystemExit(main())
