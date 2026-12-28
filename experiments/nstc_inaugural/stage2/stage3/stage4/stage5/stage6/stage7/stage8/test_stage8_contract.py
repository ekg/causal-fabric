import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8 import core, verifier
def test_stage8_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==8
    s=r['summary']; assert s['total_cases']==4949248 and s['total_mismatches']==0
    assert s['all_certified_assignments']==s['source_condition_assignments']==291768 and s['some_certified_assignments']==800490
    assert s['certified_observers']==[515472,515472,515472]
    assert len(r['per_graph'])==64 and len(r['per_execution'])==10
    assert r['stage7_reproduction']['matches_stage7'] is True and r['stage7_reproduction']['counts']['total_assignments']==77332
    assert (r['stage7_reproduction']['counts']['diagonal_subsets'],r['stage7_reproduction']['counts']['diagonal_stops'],r['stage7_reproduction']['counts']['diagonal_non_stops'])==(518,27,491)
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage8_tamper_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==25 and t['all_rejected']
    assert verifier.verify_package(core.build_results())[0] is True
