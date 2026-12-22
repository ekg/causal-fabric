from experiments.round9_coord_horizon import core
import json
from pathlib import Path

def test_affine_classification():
    rules=core.affine_rules()
    assert len(rules)==16
    assert {r for r,_,_ in rules} == {0,15,51,60,85,90,102,105,150,153,165,170,195,204,240,255}

def test_exact_formula_small():
    for rule,(a,b,c),e in core.affine_rules():
        for w in range(1,7):
            for T in range(0,5):
                assert core.observability_rank_exact(a,b,c,w,T)==core.formula_rank(a,b,c,w,T)

def test_composition_compression_witness():
    a,b,c=1,0,1 # Rule 90
    x=core.compose_minimize_bounds(a,b,c,1,1,0)
    assert x["global_minimized_state_bits"]==2
    assert x["local_product_state_bits"]==2
    y=core.compose_minimize_bounds(a,b,c,4,4,1)
    assert y["local_product_state_bits"]==8
    assert y["global_minimized_state_bits"]==4
    assert y["strict_compression"]

def test_committed_results_and_manifest():
    root=Path(__file__).resolve().parents[1]
    res=json.loads((root/"experiments/round9_coord_horizon/data/results.json").read_text())
    assert res["rank_checks"]==1440
    assert res["rank_failures"]==[]
    assert res["composition_cases"]>0
    man=json.loads((root/"experiments/round9_coord_horizon/manifest.json").read_text())
    import hashlib
    assert man["results_sha256"]==hashlib.sha256((root/"experiments/round9_coord_horizon/data/results.json").read_bytes()).hexdigest()
