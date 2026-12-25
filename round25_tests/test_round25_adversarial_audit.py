import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_adversarial_audit'
def test_audit():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[] and res['summary']['check_count']==6
