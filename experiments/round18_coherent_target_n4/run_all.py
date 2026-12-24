"""Deterministic runner for Round-18 lane round18_coherent_target_n4."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_target_n4'
OWNER = 'round18-coherent-target-n4'
ROUND = 18
PREFIX = 'R18CTN4-'
COMMAND = 'python3 -m experiments.round18_coherent_target_n4.run_all'
TEST_COMMAND = (
    'python3 -m pytest -q tests/test_round18_coherent_target_n4.py'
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
    'field': 'Q for all finite certificates; C/Q for character, Fourier '
             'and rank/dimension arguments; C for cited asymptotic '
             'statements',
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'dense_box_contractions_m_max': 4,
        'dense_box_r_max': 6,
        'dense_contraction_coefficients_max': 1296,
        'pairing_system_entries_max': 1296,
        'character_certificates_N_max': 16,
        'character_span_subset_enumeration_N_max': 8,
        'x_diagonal_arithmetic_n_max': 8,
        'case_table_N': 8,
        'target_tables_n_max': 12,
        'method_cap_tables_n_max': 8,
        'quadratic_refinement_m_max': 64,
        'fraction_matrix_dim_max': 16,
        'dense_N2_flattening_rank': 'not used (structural arguments)',
        'unbounded_search': 'not used',
        'brute_force_backtracking_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    frontier = checks['target_frontier_exact_tables'][
        'frontier_rows_n1_to_n8']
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
        'sources': checks['sources_and_startup_provenance']['sources'],
        'quotes_sha256':
            checks['sources_and_startup_provenance']['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'frontier_n1_to_n8': frontier,
            'open_targets': checks['target_frontier_exact_tables'][
                'open_targets'],
            'slice_dimension_theorem':
                checks['slice_dimension_inequality']['theorem'],
            'slice_dimension_certificate_rows':
                checks['slice_dimension_inequality']['certificate_rows'],
            'fourier_pairing_theorem':
                checks['fourier_pairing_system']['theorem'],
            'x_diagonal_theorem':
                checks['x_diagonal_no_go']['theorem'],
            'x_diagonal_table_n1_to_n8':
                checks['x_diagonal_no_go']['table_n1_to_n8'],
            'two_sided_character_theorem':
                checks['two_sided_character_support']['theorem'],
            'two_sided_character_rows':
                checks['two_sided_character_support'][
                    'certificate_rows'],
            'hadamard_lemma':
                checks['hadamard_subspace_lemma']['lemma'],
            't_G3_r5_reduction': {
                'interval': checks['t_G3_r5_case_reduction']['interval'],
                'remaining_pairs':
                    checks['t_G3_r5_case_reduction']['remaining_pairs'],
                'status': checks['t_G3_r5_case_reduction']['status'],
            },
            'open_target_conditions_n4_trivial':
                checks['target_witness_necessary_conditions'][
                    'open_target_n4_trivial'],
            'open_target_conditions_n6_pauli':
                checks['target_witness_necessary_conditions'][
                    'open_target_n6_pauli'],
            'resolved_targets':
                checks['target_witness_necessary_conditions'][
                    'resolved_targets'],
            'quadratic_refinement_table':
                checks['target_witness_necessary_conditions'][
                    'quadratic_integer_refinement_table'],
            'no_go_and_open_ledger': {
                'no_go': checks['no_go_and_open_ledger']['no_go'],
                'open_ledger':
                    checks['no_go_and_open_ledger']['open_ledger'],
                'residual_risks':
                    checks['no_go_and_open_ledger']['residual_risks'],
                'positive_findings':
                    checks['no_go_and_open_ledger']['positive_findings'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact '
                      'certificates',
            'independently_reproduced': 'named external/committed result '
                                        'with exact version/theorem and '
                                        'exact certificate',
            'open': 'honest open problem; no impossibility claim',
            'scoped_structured_no_go': 'proved only for a declared '
                                       'restricted family of local maps',
        },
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_target_n4.py'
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
            'exact symbolic theorems CTN4-1 (slice-space dimension '
            'inequality d + d_prime <= N + r and exact off-diagonal '
            'dimensions), CTN4-2 (Fourier pairing system for '
            'T_trivial), CTN4-3 (input-side diagonal no-go '
            'r*ceil(N/(2N-2r+1)) <= N, hence r <= N/2 for even N), '
            'CTN4-4 (two-sided character-support bound r <= |P cap P\'|), '
            'elementary lemma CTN4-5; exact finite certificates for the '
            'n=1/n=2 boxes (both twists), the N=4/N=8/N=16 character '
            'certificates, Q(M_4)=9 and the CALG-1 integer refinement; '
            'exact case reduction for Q(T(F_2^3)) in [4,5]; target '
            'witness necessary-condition tables; primary sources with '
            'response ids and quote hashes'),
        'notes': (
            'Open targets T_trivial^{tensor 4} (163, upper 181) and '
            'T_pauli^{tensor 6} (2076, upper 2079, margin 3) remain '
            'open; no unconditional bound is improved. New structural '
            'results: d + d_prime <= N + r for all all-nonzero phases; '
            'exact Fourier pairing system and biorthogonality for '
            'T_trivial; input-side diagonal no-go r <= N/2 for even N '
            '(tight at N=4,8); two-sided character-support bound '
            'r <= |P cap P\'| (tight at N=4,8). Q(T(F_2^3)) in [4,5] '
            'with r=5 reduced to (d,d_prime) in {(6,6),(6,7),(7,6)}. '
            'Honest negatives: lemma CTN4-5 dominated; no Pauli analogue '
            'of CTN4-3; no asymptotic improvement.'),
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
