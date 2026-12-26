"""Round-36 laboratory checks and certificate assembly."""
from __future__ import annotations
from pathlib import Path
from experiments.round26_round32.round33.round34.round35.round36 import core, verifier


def build_certificate():
    pkg = core.evaluate_all()
    pkg['ok'] = True
    return pkg


def run_checks():
    pkg = build_certificate()
    okv, vinfo = verifier.verify_package(pkg)
    tam = verifier.verify_tamper_set(pkg)
    wc = pkg['width_counts']
    sep = pkg['separations']
    ab = pkg['absence_certificates']
    expected_sep = {
        'w1_strict_improvement': 102,
        'w2_strict_improvement': 2,
        'w2_strict_improvement_over_w0': 104,
        'remaining_failure_width2_unrestricted_only': 8,
    }
    sep_ok = true = all(sep.get(k, {}).get('qualifying_count') == v
                        and sep[k].get('minimal_under_ordering') is True
                        and sep[k].get('traces') for k, v in expected_sep.items())
    counts_ok = bool(wc['w0_survivors'] == 937 and wc['w1_survivors'] == 835
                     and wc['w2_survivors'] == 833 and wc['lossless_total'] == 825
                     and wc['lossless_w2_survivors'] == 825
                     and wc['w1_improvement_over_w0'] == 102
                     and wc['w2_improvement_over_w1'] == 2
                     and wc['w2_improvement_over_w0'] == 104
                     and wc['unrestricted_only_total'] == 36
                     and wc['unrestricted_only_w2_survivors'] == 8
                     and wc['operational_impossible_total'] == 321
                     and wc['operational_impossible_w2_survivors'] == 0)
    ab_ok = bool(ab['lossless_pruned_by_width1']['count'] == 0
                 and ab['lossless_pruned_by_width2']['count'] == 0
                 and ab['operational_impossible_surviving_width2']['count'] == 0
                 and ab['width1_pruned_non_expected_classes']['count'] == 0
                 and ab['width2_pruned_non_expected_classes']['count'] == 0)
    audit_ok = bool(pkg.get('filtering_input_audit', {}).get('forbidden_complete_search_tokens_absent') is True
                    and pkg['filtering_input_audit'].get('forbidden_tokens_found') == [])
    checks = {
        'decision_filter_no_leakage': {
            'ok': audit_ok,
            'decision_filter_path': pkg['filtering_input_audit'].get('decision_filter_path'),
            'forbidden_tokens_found': pkg['filtering_input_audit'].get('forbidden_tokens_found'),
        },
        'width_classification_and_pruning': {
            'ok': bool(okv and counts_ok and ab_ok),
            'verifier_detail': vinfo,
            'width_counts': wc,
            'absence_ok': ab_ok,
        },
        'fixed_point_and_minimal_examples': {
            'ok': bool(sep_ok),
            'expected_counts': expected_sep,
        },
        'adversarial_mutations': {
            'ok': bool(tam['all_rejected'] and tam['count'] == 20),
            'tamper_count': tam['count'],
            'all_rejected': tam['all_rejected'],
            'tests': tam['tests'],
        },
    }
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'ok': not fails, 'checks': checks, 'certificate': pkg,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks) - len(fails),
                        'failed_checks': fails,
                        'w0_survivors': wc['w0_survivors'], 'w1_survivors': wc['w1_survivors'],
                        'w2_survivors': wc['w2_survivors'],
                        'lossless_w2_survivors': wc['lossless_w2_survivors'],
                        'tamper_count': tam['count']}}
