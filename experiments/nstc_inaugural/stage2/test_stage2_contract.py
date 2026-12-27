from experiments.nstc_inaugural.stage2 import core, verifier

def test_stage2_core():
    r=core.build_results()
    assert r['ok'] is True
    assert [r['baseline_stage1_reproduction'][k] for k in ('settings','total_language_classes','proper_language_classes','total_worlds')]==[15,3018,2366,13088]
    assert [r['domain']['observable_world_count'],r['domain']['silent_control_world_count'],r['domain']['total_domain_count']]==[167,10,177]
    obs={k:v['class_count'] for k,v in r['observer_comparison']['observers'].items()}
    assert obs=={'full_language':97,'partial_prefix_last':75,'partial_adjacent_pairs':74,'partial_word_count':16,'local_cap0':21,'local_cap1':47,'local_cap2':57}
    g=r['observer_comparison']['local_information_gain']
    assert g['full_language_classes_split_by_local_cap2']==24
    p=g['same_language_pair_aab']; assert p['cap0_equal'] and p['cap1_equal'] and not p['cap2_equal']

def test_stage2_verifier():
    r=core.build_results(); ok,info=verifier.verify_package(r); assert ok, info
    t=verifier.verify_tamper_set(r); assert t['all_rejected'] and t['count']==22
