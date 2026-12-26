"""Round-35 laboratory checks and certificate assembly."""
from __future__ import annotations
from experiments.round26_round32.round33.round34.round35 import core, verifier


def build_certificate():
    pkg = core.classify_family()
    pkg['regression_replay'] = core.regression_replay()
    pkg['ok'] = True
    return pkg


def run_checks():
    pkg = build_certificate()
    fam = pkg['family']
    ind_fam = verifier.independent_family()
    enum_ok = bool(fam['raw_assignments'] == 243 and fam['raw_reachable_valid'] == 150
                   and fam['raw_kept_before_dedup'] == 150 and fam['retained_specs'] == 150
                   and fam['unique_canonical_specs'] == 150 and fam['duplicates'] == 0
                   and fam['reindexed_specs'] == 75 and fam['no_symmetry_reduction'] is True
                   and fam['base_in_family'] is True
                   and ind_fam['raw_assignments'] == 243 and ind_fam['raw_reachable_valid'] == 150
                   and ind_fam['retained_specs'] == 150 and ind_fam['unique_canonical_specs'] == 150
                   and ind_fam['reindexed_specs'] == 75)
    okv, vinfo = verifier.verify_package(pkg)
    tam = verifier.verify_tamper_set(pkg)
    sep = pkg['separations']
    sep_ok = bool(sep['static_pass_operational_impossible']['count'] == 321
                  and sep['static_pass_refined_fail']['count'] == 245
                  and sep['refined_pass_operational_impossible']['count'] == 76
                  and sep['unrestricted_realizable_but_lossless_impossible']['count'] == 36
                  and all(sep[k]['example'] and sep[k]['example']['minimal_under_ordering']
                          for k in sep))
    ab = pkg['absence_certificates']
    ab_ok = bool(ab['budget_static_without_lossless_at_any_permitted_profile']['count'] == 0
                 and ab['budget_static_without_lossless_at_any_permitted_profile']['certified_exhaustive_absence'] is True
                 and ab['refined_false_unrestricted_true']['count'] == 0
                 and ab['refined_false_unrestricted_true']['certified_exhaustive_absence'] is True)
    reg = pkg['regression_replay']
    reg_ok = bool(reg['ok'] and reg['first_completion']['reachable_configs'] == 5
                  and reg['first_completion']['loss_count'] == 1
                  and reg['first_completion']['all_lossless'] is False
                  and reg['complete_lossless']['reachable_configs'] == 6
                  and reg['complete_lossless']['loss_count'] == 0
                  and reg['complete_lossless']['branches'] == 28)
    b34_ok, b34_info = verifier.verify_round34_layer()
    checks = {
        'family_enumeration': {'ok': enum_ok,
            'raw_assignments': fam['raw_assignments'],
            'raw_reachable_valid': fam['raw_reachable_valid'],
            'retained_specs': fam['retained_specs'],
            'unique_canonical_specs': fam['unique_canonical_specs'],
            'reindexed_specs': fam['reindexed_specs'],
            'independent_retained': ind_fam['retained_specs'],
            'no_symmetry_reduction': fam['no_symmetry_reduction']},
        'static_refined_complete_classification': {
            'ok': bool(okv and tam['all_rejected'] and sep_ok and ab_ok),
            'verifier_detail': vinfo, 'tamper_all_rejected': tam['all_rejected'],
            'tamper_count': tam['count'], 'separation_counts': {
                k: sep[k]['count'] for k in sep}, 'absence_ok': ab_ok},
        'round34_witness_bindings': {
            'ok': b34_ok, 'detail': b34_info['detail'],
            'tamper_count': b34_info['tamper']['count'],
            'tamper_all_rejected': b34_info['tamper']['all_rejected']},
        'regression_replay': {
            'ok': reg_ok, 'first_configs': reg['first_completion']['reachable_configs'],
            'first_loss': reg['first_completion']['loss_count'],
            'complete_configs': reg['complete_lossless']['reachable_configs'],
            'complete_branches': reg['complete_lossless']['branches']},
    }
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'ok': not fails, 'checks': checks, 'certificate': pkg,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks) - len(fails),
                        'failed_checks': fails,
                        'retained_specs': fam['retained_specs'],
                        'layouts': pkg['layout_totals']['layouts'],
                        'static_pass': pkg['layout_totals']['static_pass'],
                        'refined_pass': pkg['layout_totals']['refined_pass'],
                        'unrestricted_pass': pkg['layout_totals']['unrestricted_pass'],
                        'lossless_pass': pkg['layout_totals']['lossless_pass'],
                        'tamper_count': tam['count'],
                        'round34_tamper_count': b34_info['tamper']['count']}}
