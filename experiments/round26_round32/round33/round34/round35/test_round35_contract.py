from experiments.round26_round32.round33.round34.round35 import core, verifier, lab


def test_family_and_regression():
    fam = core.family()
    assert fam['raw_assignments'] == 243 and fam['retained_specs'] == 150
    assert fam['unique_canonical_specs'] == 150 and fam['reindexed_specs'] == 75
    assert fam['no_symmetry_reduction'] and fam['base_in_family']
    r = core.regression_replay()
    assert r['ok'] and r['first_completion']['reachable_configs'] == 5
    assert r['first_completion']['loss_count'] == 1
    assert r['complete_lossless']['reachable_configs'] == 6
    assert r['complete_lossless']['branches'] == 28


def test_classification_and_verifier():
    pkg = lab.build_certificate()
    assert pkg['layout_totals'] == {'layouts': 1182, 'static_pass': 1182, 'refined_pass': 937,
                                    'unrestricted_pass': 861, 'lossless_pass': 825}
    sep = pkg['separations']
    assert sep['static_pass_operational_impossible']['count'] == 321
    assert sep['static_pass_refined_fail']['count'] == 245
    assert sep['refined_pass_operational_impossible']['count'] == 76
    assert sep['unrestricted_realizable_but_lossless_impossible']['count'] == 36
    assert all(sep[k]['example']['minimal_under_ordering'] for k in sep)
    assert pkg['absence_certificates']['budget_static_without_lossless_at_any_permitted_profile']['count'] == 0
    ok, info = verifier.verify_package(pkg)
    assert ok, info
    tam = verifier.verify_tamper_set(pkg)
    assert tam['all_rejected'] and tam['count'] == 17


def test_round34_bindings():
    ok, info = verifier.verify_round34_layer()
    assert ok, info
    assert info['tamper']['all_rejected'] and info['tamper']['count'] == 10
