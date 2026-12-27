from experiments.round26_round32.round33.round34.round35.round36.round37 import core, verifier


def test_arbitrary_width_benchmark():
    pkg = core.evaluate_all()
    assert pkg['ok'] is True
    assert pkg['baseline_reproduction']['width_survivors'] == {'w0': 937, 'w1': 835, 'w2': 833}
    assert pkg['baseline_reproduction']['mismatches'] == []
    eight = pkg['eight_serial']
    assert eight['count'] == 8 and eight['all_have_D14']
    assert eight['all_width2_pass_width3_pass_width4_reject']
    assert eight['full_width_survivor_count'] == 0
    assert all(r['least_rejecting_width'] == 4 for r in eight['layouts'])
    assert pkg['full_width_lossless_survivors']['count'] == 825
    assert pkg['benchmark_sufficiency']['least_benchmark_sufficient_width'] == 4


def test_verifier_and_tamper():
    pkg = core.evaluate_all()
    ok, info = verifier.verify_package(pkg)
    assert ok, info
    tam = verifier.verify_tamper_set(pkg)
    assert tam['all_rejected'] and tam['count'] == 27
