import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6 import core, verifier
def test_stage6_results():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==6
    es=r['optimized_encoding']['summary']; assert es['execution_count']==10 and (es['total_v1_bits'],es['total_v2_bits'],es['total_delta_v2_minus_v1_bits'],es['total_independent_slot_payload_lower_bound_bits'])==(402,291,-111,22) and es['all_slot_optimal_within_declared_class']
    s=r['summary']; assert s['omission_subsets_checked']==518 and s['omission_safety_failures']==0 and s['omission_stop_subsets']==27 and s['omission_no_stop_subsets']==491
    assert s['duplication_permutations']==46081 and s['duplication_all_stop'] and s['duplication_all_safe'] and s['churn_unsafe_without_epoch_tag']
    ch=r['fault_campaign']['churn_epoch']; assert ch['unsafe_same_roster_new_epoch'] and ch['total_epoch_tag_bits_K2']==4
    assert r['fault_campaign']['crash_vs_slow']['stop_condition_holds'] is False
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage6_tamper_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['count']==24 and t['all_rejected']
    assert verifier.verify_package(core.build_results())[0] is True
