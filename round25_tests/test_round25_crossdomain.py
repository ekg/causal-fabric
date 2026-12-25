import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_crossdomain'
def test_crossdomain_checks():
    res=json.loads((LANE/'data/results.json').read_text())
    assert res['summary']['failed_checks']==[]
    for k in ('linear_matroid_connection','tensor_geometry_connection','distributed_computation_connection','causal_regulation_connection','universal_resource_tradeoff','symmetry_reduced_partition_search'):
        assert res['checks'][k]['ok'], k
    assert res['checks']['symmetry_reduced_partition_search']['max_orthogonal_family']==3
