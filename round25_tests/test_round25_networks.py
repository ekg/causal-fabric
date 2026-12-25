import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_networks'
def test_network_checks():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[]
 assert res['checks']['commutation_refinement_invariance']['ok']
 assert res['checks']['observable_channel_accounting']['ok']
 assert res['checks']['no_common_source_network']['ok']
