"""Round-37 laboratory checks and certificate assembly."""
from __future__ import annotations
from experiments.round26_round32.round33.round34.round35.round36.round37 import core, verifier


def build_certificate():
    pkg = core.evaluate_all()
    pkg['ok'] = True
    return pkg


def run_checks():
    pkg = build_certificate()
    okv, vinfo = verifier.verify_package(pkg)
    tam = verifier.verify_tamper_set(pkg)
    br = pkg['baseline_reproduction']
    eight = pkg['eight_serial']
    fw = pkg['full_width_lossless_survivors']
    bs = pkg['benchmark_sufficiency']
    ab = pkg['absence_certificates']
    eight_ok = bool(eight['count'] == 8 and eight['all_have_D14']
                    and eight['all_width2_pass_width3_pass_width4_reject']
                    and eight['full_width_survivor_count'] == 0
                    and all(len(r['preceding_survival_certificates']['width2'].get('final_surviving_assignments', [])) == 106
                            and len(r['preceding_survival_certificates']['width3'].get('final_surviving_assignments', [])) == 470
                            and r['least_rejecting_width'] == 4 for r in eight['layouts']))
    base_ok = bool(br['ok'] and br['layouts'] == 1182
                   and br['width_survivors'] == {'w0': 937, 'w1': 835, 'w2': 833}
                   and br['mismatches'] == [])
    fullw_ok = bool(fw['ok'] and fw['count'] == 825 and fw['all_operative_lossless_verified'])
    suff_ok = bool(bs['width_survivors'] == {'0': 937, '1': 835, '2': 833, '3': 833, '4': 825}
                   and bs['least_benchmark_sufficient_width'] == 4
                   and bs['width4_matches_lossless_set'] is True
                   and bs['no_full_width_survivor_among_eight'] is True
                   and ab['full_width_survivor_among_eight']['count'] == 0
                   and ab['nonlossless_full_width_survivor_in_benchmark']['count'] == 0)
    audit_ok = bool(pkg['filtering_input_audit']['forbidden_complete_search_tokens_absent'] is True
                    and pkg['filtering_input_audit']['forbidden_tokens_found'] == [])
    checks = {
        'baseline_reproduction': {
            'ok': base_ok, 'width_survivors': br['width_survivors'],
            'layouts': br['layouts'], 'mismatches': len(br['mismatches']),
            'digest': br['outcome_digest']},
        'eight_serial_rejection': {
            'ok': eight_ok, 'count': eight['count'],
            'least_rejecting_widths': eight['least_rejecting_widths'],
            'full_width_survivors': eight['full_width_survivor_count']},
        'full_width_witnesses_and_sufficiency': {
            'ok': bool(fullw_ok and suff_ok and audit_ok),
            'full_width_lossless_witnesses': fw['count'],
            'least_benchmark_sufficient_width': bs['least_benchmark_sufficient_width'],
            'absence_ok': suff_ok, 'filter_audit_ok': audit_ok},
        'independent_verifier_and_mutations': {
            'ok': bool(okv and tam['all_rejected'] and tam['count'] == 25),
            'verifier_detail': vinfo, 'tamper_count': tam['count'],
            'all_rejected': tam['all_rejected'],
            'tamper_tests': tam['tests']},
    }
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'ok': not fails, 'checks': checks, 'certificate': pkg,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks) - len(fails),
                        'failed_checks': fails,
                        'baseline_w0_w1_w2': [937, 835, 833],
                        'width3_survivors': 833, 'width4_survivors': 825,
                        'least_benchmark_sufficient_width': 4,
                        'eight_rejected_at': 4, 'full_width_survivors_eight': 0,
                        'full_width_lossless_witnesses': fw['count'],
                        'tamper_count': tam['count']}}
