import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import verifier
def _r(): return json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/data/results.json').read_text())
def test_stage10_results_and_verifier():
    r=_r(); assert r['ok'] is True and r['stage']==10
    s=r['summary']; assert s['no_crash_cases']==2363904 and s['timezero_cases']==7091712 and s['total_mismatches']==0
    assert (s['no_crash_all_certified'],s['no_crash_some_certified'])==(478526,1144820)
    assert s['no_crash_certified_observers']==[805056,805056,805056]
    assert (s['no_crash_transfers'],s['no_crash_bits'])==(8657280,84789504)
    assert s['all_survivors_certified_total']==s['source_condition_assignments_total']==612480
    assert s['some_survivors_certified_total']==1519104 and s['universal_assignments']==8846
    assert s['precrash_distinct_graph_states']=={'empty_single_producer':512,'empty_all_two_producers':4096}
    assert s['precrash_instances_state_crash']=={'empty_single_producer':2832,'empty_all_two_producers':43410}
    assert s['stabilization_mismatches']==s['precrash_stabilization_mismatches']==0
    assert s['precrash_mismatches']==s['precrash_universal_vs_timezero_mismatches']==s['precrash_cost_mismatches']==s['precrash_safety_mismatches']==s['precrash_agreement_mismatches']==s['precrash_characterization_mismatches']==s['precrash_stabilization_mismatches']==0
    assert len(r['per_graph'])==64 and len(r['per_execution'])==4
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage10_tamper_and_metadata():
    r=_r(); t=verifier.verify_tamper_set(r); assert t['count']==33 and t['all_rejected']
    for k in ['crash_before_onward_delivery','crash_after_onward_delivery','crash_timezero_observer1']: assert k in r['witnesses']
def test_stage10_scope_and_audit_corrections():
    p=Path('notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10')
    rep=(p/'report.md').read_text(); assert 'single permanent' in rep.lower() and 'Open questions' in rep
    asmt=(p/'ASSUMPTIONS.md').read_text(); assert 'weak fairness' in asmt and 'single permanent crash' in asmt.lower()
    corr=(p/'audit/stage9_audit_corrections.md').read_text(); assert '23/23' in corr
    assert '23 mutations' in Path('notes/nstc_inaugural/ROSTER.md').read_text()
