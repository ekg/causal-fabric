import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import core, verifier
def test_stage9_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==9
    s=r['summary']; assert s['total_cases']==2363904 and s['total_mismatches']==0
    assert s['all_certified_assignments']==s['source_condition_assignments']==478526 and s['some_certified_assignments']==1144820
    assert s['certified_observers']==[805056,805056,805056]
    assert (s['total_transfers'],s['total_forwarding_bits'])==(8657280,84789504)
    assert len(r['per_graph'])==64 and len(r['per_execution'])==4
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage9_tamper_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==22 and t['all_rejected']
    assert verifier.verify_package(core.build_results())[0] is True
