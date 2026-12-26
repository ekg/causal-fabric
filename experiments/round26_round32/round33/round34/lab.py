"""Round-34 exact synthesis certificate and independent verification lab."""
from __future__ import annotations
import copy, json
from experiments.round26_round32.round33.round34 import core, verifier

def build_certificate():
    return core.budget_classification()

def run_checks():
    pkg = build_certificate()
    okv, vinfo = verifier.verify_package(pkg)
    tam = verifier.verify_tamper_set(pkg)
    checks = {
        'budget_classification': {'ok': bool(pkg.get('ok') and okv), 'verifier_detail': vinfo},
        'synthesis_witnesses': {'ok': bool(pkg['unrestricted']['witness']['feasible'] and pkg['lossless']['witness_6_3']['feasible'] and pkg['lossless']['witness_3_6']['feasible'] and pkg['lossless']['witness_7_7']['verified'])},
        'exclusion_certificates': {'ok': bool(pkg['excluded_lossless_certificate']['ok'] and all(r['unrestricted_feasible']==(r['budget'][0]>=3 and r['budget'][1]>=3) and r['lossless_feasible']==((r['budget'][0]>=6 and r['budget'][1]>=3) or (r['budget'][0]>=3 and r['budget'][1]>=6)) for r in pkg['budget_rows']))},
        'certificate_verifier': {'ok': bool(tam['all_rejected']), 'tamper_tests': tam},
    }
    fails = [k for k, v in checks.items() if not v.get('ok')]
    return {'ok': not fails, 'checks': checks, 'certificate': pkg,
            'summary': {'check_count': len(checks), 'checks_passed': len(checks)-len(fails),
                        'failed_checks': fails,
                        'budget_rows': pkg['budget_row_count'],
                        'unrestricted_min_peak': pkg['unrestricted']['min_peak'],
                        'unrestricted_min_total': pkg['unrestricted']['min_total'],
                        'lossless_min_peak': pkg['lossless']['min_peak'],
                        'lossless_min_total': pkg['lossless']['min_total'],
                        'premium': pkg['correlation_elimination_premium'],
                        'excluded_profiles': len(pkg['excluded_lossless_certificate']['profiles'])}}
