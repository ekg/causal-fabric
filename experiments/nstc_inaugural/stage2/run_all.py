"""Run Stage-2 observer lab and write data/results.json."""
from __future__ import annotations
import json
from pathlib import Path
from . import core

def main():
    base=Path(__file__).resolve().parent
    res=core.build_results()
    (base/'data').mkdir(parents=True,exist_ok=True)
    (base/'data'/'results.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'ok':res.get('ok'),'domain':res['domain']['total_domain_count'],
                      'observer_classes':{k:v['class_count'] for k,v in res['observer_comparison']['observers'].items()},
                      'split':res['observer_comparison']['local_information_gain']['full_language_classes_split_by_local_cap2']},sort_keys=True))
if __name__=='__main__': main()
