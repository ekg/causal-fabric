"""Generator team: creates hidden Moore worlds and public trace-only corpus."""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from experiments.sustained_organization.stage1 import world_models
if __name__=='__main__':
    pub,hid=world_models.generate_moore_corpus()
    base=Path(__file__).resolve().parent/'data'
    (base/'private').mkdir(parents=True,exist_ok=True)
    (base/'public_corpus.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (base/'private'/'hidden_truth.json').write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    print(len(pub['cases']))
