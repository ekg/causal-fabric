import json,subprocess,sys
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_finite_phase_impossibility():
    found=False
    for ph in product(range(4),repeat=4):
        for succ in product(range(4),repeat=4):
            if all(ph[succ[s]]==ph[s]+1 for s in range(4)):
                found=True
    assert not found
def test_nonvacuity_audit_artifact_and_no_redefinition():
    res=json.loads((ROOT/'experiments/round26_reconcile/data/results.json').read_text())
    a=res['checks']['nonvacuity_audit']
    assert a['ok'] and a['module_count']>=18
    assert len(a['flagged_structures'])==1 and a['flagged_structures'][0]['structure']=='PhasedCausalEncoder'
    nt=a['negative_tests']
    assert nt['finite_phase_counter_impossible'] and nt['historical_file_preserved']
    assert nt['round26_no_impossible_redefinition'] and nt['dropping_stream_breaks_exact_one']
    assert a['forbidden_tokens']==[]
def test_affected_claims_ledger():
    res=json.loads((ROOT/'experiments/round26_reconcile/data/results.json').read_text())
    c=res['checks']['affected_claims_classification']
    assert c['ok'] and c['rows']>=10
    txt=(ROOT/'notes/round26_affected_claims_classification.md').read_text()
    for k in ['R25MEM-02','R25MEM-17','MM-R25-04','MM-R25-05','MM-R25-06','manuscript_round25_memory.md','CausalTimeVarying.lean']:
        assert k in txt or k in str(c)
