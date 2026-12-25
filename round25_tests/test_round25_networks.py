import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_networks'
def test_network_checks():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[]
 assert res['checks']['commutation_refinement_invariance']['ok']
 assert res['checks']['observable_channel_accounting']['ok']
 assert res['checks']['no_common_source_network']['ok']


def test_geometry_and_scalable_order():
    res=json.loads((LANE/"data/results.json").read_text())
    assert res["checks"]["intrinsic_geometry_and_duration"]["ok"]
    assert res["checks"]["scalable_order_channel_family"]["ok"]
    row=res["checks"]["intrinsic_geometry_and_duration"]["rows"]
    assert row["height"]==3 and row["shortest_distance_0_3"]==2 and not row["layering_invariance"]


def test_cut_residual_characterization():
    res=json.loads((LANE/"data/results.json").read_text())
    c=res["checks"]["cut_residual_characterization"]
    assert c["ok"] and c["residual_histories"]==8 and c["eight_is_not_4_to_D"]


def test_general_geometry_charged_cut_and_payload():
    res=json.loads((LANE/"data/results.json").read_text())
    assert res["checks"]["general_geometry_and_foliation"]["ok"]
    assert res["checks"]["general_geometry_and_foliation"]["negative_downset_witness_fails"]
    assert res["checks"]["charged_observation_program"]["ok"]
    assert res["checks"]["general_cut_residual_capacity"]["ok"]
    payload=res["checks"]["send_before_receive_network"]
    assert payload["ok"] and payload["negative_cut_rejected"] and payload["payloads_distinct"]
    assert payload["receiver_delivered_payloads"]["3"]["consumed"] is True and payload["receiver_delivered_payloads"]["3"]["id"] == payload["messages"]["m1"]["payload"]["id"]
