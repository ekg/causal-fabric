import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5 import core, verifier
def test_stage5_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==5
    s=r['summary']
    assert s['execution_count']==10 and s['permutations_checked']==42171
    assert s['all_fair_schedules_stop'] and s['all_safety_clear'] and s['all_stop_outputs_correct']
    assert s['closure_before_data_total_schedules']==704
    assert (s['total_closure_bits'],s['total_wait_all_bits'],s['total_delta_bits'],s['total_delay_sum'])==(402,490,-88,-21583)
    imp=r['record_only_impossibility']; assert imp['record_only_state_equal'] and imp['same_known_roster'] is True and imp['A_roster']==imp['B_roster'] and imp['A_reference_maximal_set']!=imp['B_reference_maximal_set']
    m=r['capped_insufficiency']; assert not m['stop_condition_holds'] and m['capped_equality_holds'] and not m['exact_equality_holds']
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage5_tamper_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==24 and t['all_rejected']
    assert verifier.verify_package(core.build_results())[0] is True
