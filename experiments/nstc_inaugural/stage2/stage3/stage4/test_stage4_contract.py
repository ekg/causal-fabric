import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4 import core, verifier
def test_stage4_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==4
    ds=r['deadline_slice']; assert ds['execution_count']==8 and ds['total_schedules_checked']==29
    assert ds['correctness_condition_equiv_all'] is True and ds['all_records_complete_at_wait'] is True
    assert ds['capped_equivalence_for_cover_count_le_2'] is True and ds['capped_masked_witness_count']==1
    by={e['name']:e for e in ds['executions']}
    by_fork3=by['late_fork_m3_one_cover_missing']
    assert by_fork3['repair_at_b']==2 and by_fork3['reference']['capped_visible_predecessors']==2 and by_fork3['condition_holds_at_b'] is False
    assert by['late_maximal_fork_m2']['repair_at_b']==1 and by['late_maximal_fork_m2']['repair_at_wait']==2
    assert by['late_dominated_past_only_m2']['repair_at_b']==1 and by['late_dominated_past_only_m2']['missing_visible_a_at_b']==['1:0']
    sm=r['encoding_comparison']['summary']
    assert sm['all_vc_exact_causality'] and sm['all_vc_repair_correct'] and sm['delta_formula_all_match']
    assert (sm['vc_cheaper_count'],sm['explicit_cheaper_count'],sm['tie_count'])==(4,14,1)
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage4_tamper_and_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==22 and t['all_rejected']
    rebuilt=core.build_results(); assert verifier.verify_package(rebuilt)[0] is True
    assert rebuilt['deadline_slice']['correctness_condition_equiv_all'] is True
    assert rebuilt['deadline_slice']['capped_masked_witness_count']==1
