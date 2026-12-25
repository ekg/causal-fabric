import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_cadence_refinement'
def test_cadence_refinement():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[]
 assert res['checks']['actual_cadence_source_alignment']['ok']
 assert res['checks']['operational_step_run_trace_refinement']['ok']
