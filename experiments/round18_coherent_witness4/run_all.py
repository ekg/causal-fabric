"""Deterministic runner for Round-18 lane round18_coherent_witness4."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_witness4'
OWNER = 'round18-coherent-witness4'
ROUND = 18
PREFIX = 'R18CW4-'
COMMAND = 'python3 -m experiments.round18_coherent_witness4.run_all'
TEST_COMMAND = (
    'python3 -m pytest -q tests/test_round18_coherent_witness4.py'
)

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels for group '
        'elements and Walsh characters; no floats, no RNG, no clock, no '
        'third-party library and no sibling imports'
    ),
    'field': 'Q for all finite certificates; C via cited CVZ/KMZ '
             'definitions and committed sibling text',
    'no_floating_point': True,
    'no_randomness': True,
    'no_wall_clock': True,
    'no_sibling_imports': True,
    'caps': {
        'target_tables_n_max': 12,
        'crossing_table_n_max': 8,
        'finite_rate_threshold_m_max': 10,
        'exact_contraction_r_max': 6,
        'tensor_square_certificate_r_max': 4,
        'matrix_dimension_max': 16,
        'structured_caps_m_values': [2, 3, 4, 6, 8],
        'candidate_condition_N_max': 256,
        'candidate_condition_r_max': 41,
        'candidate_pair_list_limit': 200,
        'box_enumeration': 'not performed in this lane',
        'backtracking_search': 'not used',
        'black_box_optimization': 'not used',
        'unbounded_search': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    target = checks['targets_and_crossing_arithmetic']
    rates = checks['finite_rate_thresholds']
    caps = checks['structured_caps_ledger']
    cand = checks['candidate_necessary_conditions']
    lb = checks['lower_bounds_and_tensor_products']
    ledger = checks['no_go_open_ledger']
    return {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'base_commit': sections.BASE_COMMIT,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'parameters': PARAMETERS,
        'startup_web_search':
            checks['sources_and_startup_provenance'][
                'startup_web_search'],
        'sources':
            checks['sources_and_startup_provenance']['sources'],
        'quotes_sha256':
            checks['sources_and_startup_provenance']['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'targets_n1_to_n8': target['targets_n1_to_n8'],
            'crossing_n1_to_n8': target['crossing_n1_to_n8'],
            'finite_rate_threshold_rows':
                rates['threshold_rows_m2_to_m10'],
            'rate_certificates': rates['rate_certificates'],
            'current_best_rates': rates['current_best_summary'],
            'structured_caps_rows':
                caps['rows_m2_m3_m4_m6_m8'],
            'candidate_necessary_conditions': cand['summary'],
            'lower_bounds_n1_to_n8': {
                'trivial': [r['trivial_lower']
                            for r in lb['lower_bound_rows_n1_to_n8']],
                'pauli': [r['pauli_lower']
                          for r in lb['lower_bound_rows_n1_to_n8']],
            },
            'no_go': ledger['no_go'],
            'open_ledger': ledger['open_ledger'],
            'residual_risks': ledger['residual_risks'],
            'positive_findings': ledger['positive_findings'],
        },
        'status_labels': ledger['status_labels'],
    }


def write_outputs(results):
    results_path = LANE_DIR / 'data' / 'results.json'
    results_path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(results, sort_keys=True, indent=2,
                      ensure_ascii=True) + '\n'
    results_path.write_text(data, encoding='utf-8')
    results_bytes = results_path.read_bytes()
    source_hashes = {}
    for name in SOURCE_NAMES:
        source_hashes[str(REL_DIR / name)] = sha256_bytes(
            (LANE_DIR / name).read_bytes())
    test_file = ROOT / 'tests' / 'test_round18_coherent_witness4.py'
    if test_file.exists():
        source_hashes[str(test_file.relative_to(ROOT))] = sha256_bytes(
            test_file.read_bytes())
    manifest = {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'check_count': results['check_count'],
        'claim_count': sum(
            1 for line in (LANE_DIR / 'claims.tsv').read_text(
                encoding='utf-8').splitlines()[1:] if line.strip()
        ),
        'results_file': 'data/results.json',
        'results_bytes': len(results_bytes),
        'results_sha256': sha256_bytes(results_bytes),
        'source_sha256': source_hashes,
        'evidence_type': (
            'exact integer/Fraction computations only: exact target, '
            'crossing-cut Sylvester cap and finite-rate threshold tables; '
            'exact rational witness certificates for the n=1 boxes (r=2), '
            'n=2 boxes (r=6) both twists, N=8 r=4 character certificate '
            'and n=1 tensor square (r=4) with direct and compressed '
            'contraction checks; exact slice-dimension certificates '
            'e_x=d-r, e_w=d_prime-r, d+d_prime<=N+r; exact structured-cap '
            'and candidate necessary-condition tables; primary sources '
            'with exact versions, DOIs, response ids and quote hashes. '
            'No numerical optimisation, floating point or approximate '
            'candidate enters lane results.'
        ),
        'notes': (
            'Honest negative lane: no rational coherent witness above the '
            'committed boxes is constructed, and no certified finite rate '
            'above theta_* >= 2^{2/3} or Q~ >= 2^{4/3} is obtained. The '
            'best trivial rates remain 4^{1/3}=2^{2/3} and 16^{1/3}=2^{4/3}; '
            'Pauli best finite rate remains 6^{1/2} < 2^{4/3}. First '
            'rate-improving thresholds are r=3 (m=2), r=5 (m=3), r=7 '
            '(m=4), r=11 (m=5), r=17 (m=6), r=41 (m=8); exact structured '
            'caps exclude r=5 at N=8 from all listed structured families '
            'and r=7 at N=16 from monomial, pair-class-character and '
            'sqrt(N) families, leaving exact surviving dimension cases '
            '(3 pairs at N=8 r=5; 55 pairs at N=16 r=7). Open targets '
            'T_trivial^{tensor 4} (163 in [36,181]) and T_pauli^{tensor 6} '
            '(2076 in [216,2079]) are unchanged.'
        ),
        'notes_file': 'notes.md',
        'parameters': PARAMETERS,
    }
    (LANE_DIR / 'manifest.json').write_text(
        json.dumps(manifest, sort_keys=True, indent=2,
                   ensure_ascii=True) + '\n',
        encoding='utf-8',
    )
    return manifest


def main():
    results = build_results()
    manifest = write_outputs(results)
    print('lane:', LANE)
    print('checks:', results['check_count'],
          'failures:', results['failure_count'])
    print('results_sha256:', manifest['results_sha256'])
    print('results_bytes:', manifest['results_bytes'])
    if results['failure_count'] != 0:
        for name, rep in results['checks']['checks'].items():
            if not rep.get('ok'):
                print('FAILED CHECK:', name)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
