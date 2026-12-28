import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7 import core, verifier
def test_stage7_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==7
    s=r['summary']
    assert s['execution_count']==10 and s['total_assignments']==77332
    assert (s['local_A_stops'],s['local_B_stops'],s['both_local_stops'],s['either_local_stops'],s['merged_stops'],s['no_merged_stop'])==(1814,1814,121,3507,15141,62191)
    assert (s['complementary_recovery'],s['merged_only_no_forward'])==(15020,11634)
    assert s['unsafe_certifications']==s['agreement_failures']==s['characterization_mismatches']==0
    assert (s['forwarding_steps_total'],s['forwarding_continued_after_local_cert'],s['forwarding_different_cert_phases'],s['forwarding_both_eventually_cert'],s['forwarding_output_failures'],s['forwarding_agreement_failures'],s['forwarding_union_mismatch'])==(295442,15114,15020,15141,0,0,0)
    assert (s['diagonal_subsets'],s['diagonal_stops'],s['diagonal_non_stops'])==(518,27,491)
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage7_tamper_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==29 and t['all_rejected']
    assert verifier.verify_package(core.build_results())[0] is True
