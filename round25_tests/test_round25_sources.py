import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_sources'
def test_sources():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[]
 assert res['checks']['primary_source_content_validation']['ok']
 assert len(res["sources"])==26 and len(res["novelty_matrix"])==13
