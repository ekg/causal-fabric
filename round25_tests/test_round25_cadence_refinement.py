import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_cadence_refinement'
def test_cadence_refinement():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[]
 assert res['checks']['actual_cadence_source_alignment']['ok']
 assert res['checks']['operational_step_run_trace_refinement']['ok']


def test_payload_flow_and_negative_downset():
    res=json.loads((LANE/"data/results.json").read_text())
    tn=res["checks"]["two_node_flow_refinement"]
    assert tn["ok"] and tn["payload_identity_preserved"] and tn["receiver_step_used_delivered_obs"]
    assert tn["payloads_distinct"] and tn["no_clock_predicate_nontrivial"]
    op=res["checks"]["operational_step_run_trace_refinement"]
    assert op["ok"]
