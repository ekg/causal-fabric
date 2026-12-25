import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_memory'
def test_memory_checks():
 res=json.loads((LANE/'data/results.json').read_text())
 assert res['summary']['failed_checks']==[] and res['checks']['saturation_equality_checks']['ok']
 assert res['checks']['resource_region_table']['ok']
 # q=2,D=1: 6 streams, 4 states, M=6
 row=[r for r in res['checks']['resource_region_table']['rows'] if r['q']==2 and r['D']==1][0]
 assert row['S_min_claimed']==4 and row['M_max']==6


def test_constructive_synthesis():
    res=json.loads((LANE/"data/results.json").read_text())
    assert res["checks"]["constructive_synthesis_algorithm"]["ok"]
    row=res["checks"]["constructive_synthesis_algorithm"]["rows"][1]
    assert row["q"]==2 and row["D"]==1 and row["streams_synthesized"]==6 and row["encoder_states"]==4


def test_hierarchy_and_suboptimal_families():
    res=json.loads((LANE/"data/results.json").read_text())
    assert res["checks"]["finite_prefix_and_state_hierarchy"]["ok"]
    assert res["checks"]["suboptimal_resource_tradeoffs"]["ok"]
    fam=res["checks"]["suboptimal_resource_tradeoffs"]["family_rows"]
    assert any(r["family"]=="first_class_only" and r["q"]==2 and r["D"]==1 and r["streams"]==4 and r["memory_states"]==2 for r in fam)


def test_projective_region_and_labs():
    res=json.loads((LANE/"data/results.json").read_text())
    assert res["checks"]["projective_suboptimal_region"]["ok"]
    rows=res["checks"]["projective_suboptimal_region"]["rows"]
    q2d1=[r for r in rows if r["q"]==2 and r["D"]==1][0]
    assert q2d1["pareto_frontier"][-1]["memory_states"]==4 and q2d1["pareto_frontier"][-1]["max_streams_at_delay_le_D"]==6
    assert res["checks"]["state_transition_rigidity"]["ok"]
    assert res["checks"]["scalable_synthesis_gf"]["ok"]
    assert res["checks"]["scalable_synthesis_gf"]["field4_ok"]
    nl=res["checks"]["nonlinear_and_time_varying"]
    assert nl["ok"]
    assert nl["rows"][0]["nonlinear_permutation_non_affine"] is True
    assert nl["rows"][1]["phase_rows"][0]["phase_from_state_field"] is True
