import json
from experiments.round26_round32.round33.round34.round35.round36 import core, verifier


def test_width_counts_and_pruning():
    pkg = core.evaluate_all()
    wc = pkg['width_counts']
    assert wc['w0_survivors'] == 937 and wc['w1_survivors'] == 835 and wc['w2_survivors'] == 833
    assert wc['lossless_total'] == 825 and wc['lossless_w2_survivors'] == 825
    assert wc['w1_improvement_over_w0'] == 102 and wc['w2_improvement_over_w1'] == 2
    assert wc['operational_impossible_total'] == 321 and wc['operational_impossible_w2_survivors'] == 0
    assert wc['unrestricted_only_total'] == 36 and wc['unrestricted_only_w2_survivors'] == 8
    assert pkg['absence_certificates']['lossless_pruned_by_width2']['count'] == 0
    for k, cnt in [('w1_strict_improvement', 102), ('w2_strict_improvement', 2),
                   ('w2_strict_improvement_over_w0', 104),
                   ('remaining_failure_width2_unrestricted_only', 8)]:
        assert pkg['separations'][k]['qualifying_count'] == cnt
        assert pkg['separations'][k]['minimal_under_ordering'] is True


def test_independent_verifier_and_tamper():
    pkg = core.evaluate_all()
    ok, info = verifier.verify_package(pkg)
    assert ok, info
    tam = verifier.verify_tamper_set(pkg)
    assert tam['all_rejected'] and tam['count'] == 20
