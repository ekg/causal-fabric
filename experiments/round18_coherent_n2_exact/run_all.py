"""Deterministic runner for Round-18 lane round18_coherent_n2_exact."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_n2_exact'
OWNER = 'round18-coherent-n2-exact'
ROUND = 18
PREFIX = 'R18CN2E-'
COMMAND = 'python3 -m experiments.round18_coherent_n2_exact.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_n2_exact.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; integer Hadamard/Pauli matrices; '
        'no floats, no RNG, no clock, no sibling imports'
    ),
    'field': (
        'Q for all finite certificates; upper bounds/asymptotic statements '
        'over C via symbolic proofs or cited theorems'
    ),
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'tensor_power_n_max_certified': 2,
        'tensor_power_n_max_target_table': 8,
        'slice_matrix_dim_max': 16,
        'hadamard_dim_max': 16,
        'pauli_algebra_n_max': 2,
        'n8_illustration_N': 8,
        'quadratic_integer_refinement_r_max': 64,
        'diagonal_slice_table_N_max': 256,
        'brute_force_box_enumeration': 'not used',
        'backtracking_search': 'not used',
        'black_box_optimization': 'not used',
        'unbounded_scan': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    research = assembled['checks']
    return {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'base_commit': '30b6ffb',
        'parameters': PARAMETERS,
        'startup_web_search': research['sources_and_provenance']['startup_web_search'],
        'sources': research['sources_and_provenance']['sources'],
        'quotes_sha256': research['sources_and_provenance']['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'stated_task_brackets_superseded': {
                'trivial_n2': '[6,16] -> [6,15] (trivial D-1 upper bound)',
                'pauli_n2': (
                    '[6,12] -> [6,9] using committed quadratic bound '
                    'Q(M_4)=9; conservative KMZ upper 12 retained'
                ),
            },
            'trivial_n2_interval': '[6, 15]',
            'pauli_n2_interval': '[6, 9]',
            'pauli_n2_kmz_only_interval': '[6, 12]',
            'targets_n1_to_n5': [4, 13, 46, 163, 582],
            'n1_exact_values': {'trivial': 2, 'pauli': 2},
            'n2_target13_pauli': 'obstructed: Q <= 9 < 13 (and Q <= 12 < 13)',
            'n2_target13_trivial': 'open in [6, 15]',
            'diagonal_slice_no_go': {
                'statement': (
                    'if all output slices w_c = A_2 E_cc A_3^T are diagonal '
                    'then r <= N/2'
                ),
                'n2_max_r': 8,
                'n2_excluded_r': list(range(9, 17)),
                'n8_sharp_certificate_r': 4,
                'target_obstruction_n1_to_n6': True,
                'target_obstruction_n7': False,
            },
            'trivial_D_minus_1_upper': 'Q(T_trivial^{tensor n}) <= 4^n - 1',
            'small_n_target_status': {
                'trivial': {
                    '1': 'obstructed',
                    '2': 'open',
                    '3': 'open',
                    '4': 'open',
                    '5': 'open',
                    '6': 'open',
                },
                'pauli_quadratic': {
                    '1': 'obstructed',
                    '2': 'obstructed',
                    '3': 'obstructed',
                    '4': 'obstructed',
                    '5': 'obstructed',
                    '6': 'open (margin 3)',
                },
                'pauli_kmz_only': {
                    '1': 'obstructed',
                    '2': 'obstructed',
                    '3': 'open',
                    '4': 'open',
                    '5': 'open',
                    '6': 'open',
                },
            },
            'lower_bounds_n1_to_n5': {
                'trivial': [2, 6, 16, 36, 96],
                'pauli': [2, 6, 12, 36, 72],
            },
            'no_go_and_open_ledger': {
                'negative_findings': research['no_go_and_open_ledger']['negative_findings'],
                'open_ledger': research['no_go_and_open_ledger']['open_ledger'],
                'residual_risks': research['no_go_and_open_ledger']['residual_risks'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact certificates',
            'independently_reproduced': (
                'named external result with exact version/theorem and exact '
                'certificate, or committed sibling certificate rebuilt here'
            ),
            'scoped_structured_no_go': (
                'proved only for the declared restricted family of local maps'
            ),
            'open': 'honest open problem; no impossibility claim',
        },
    }


def write_outputs(results):
    results_path = LANE_DIR / 'data' / 'results.json'
    results_path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True) + '\n'
    results_path.write_text(data, encoding='utf-8')
    results_bytes = results_path.read_bytes()
    source_hashes = {}
    for name in SOURCE_NAMES:
        source_hashes[str(REL_DIR / name)] = sha256_bytes((LANE_DIR / name).read_bytes())
    test_file = ROOT / 'tests' / 'test_round18_coherent_n2_exact.py'
    source_hashes[str(test_file.relative_to(ROOT))] = sha256_bytes(test_file.read_bytes())
    manifest = {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'check_count': results['check_count'],
        'claim_count': sum(
            1 for line in (LANE_DIR / 'claims.tsv').read_text(encoding='utf-8').splitlines()[1:]
            if line.strip()
        ),
        'results_file': 'data/results.json',
        'results_bytes': len(results_bytes),
        'results_sha256': sha256_bytes(results_bytes),
        'source_sha256': source_hashes,
        'evidence_type': (
            'exact symbolic normal-form/Sylvester/uncertainty proofs; exact '
            'rational box, N=8 saturation, Fourier, Pauli normal-form and M_4 '
            'witness certificates; exact integer target/bound tables; scoped '
            'diagonal-slice no-go; cited primary sources with response ids'
        ),
        'notes': (
            'Sharper exact brackets: Q(T_trivial^{tensor 2}) in [6,15], '
            'Q(T_pauli^{tensor 2}) in [6,9] (KMZ-only [6,12]); target 13 '
            'obstructed for Pauli and open for trivial. New diagonal output-'
            'slice no-go r<=N/2 (=8 at N=16), sharp at N=8 (r=4). Trivial '
            'D-1 upper bound for all n. Pauli targets n=3..5 obstructed under '
            'cited committed quadratic bound; n=6 open (2079 vs 2076). No '
            'explicit restriction above r=6 constructed; no brute force or '
            'black-box optimization used.'
        ),
        'notes_file': 'notes.md',
        'parameters': PARAMETERS,
    }
    (LANE_DIR / 'manifest.json').write_text(
        json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True) + '\n',
        encoding='utf-8',
    )
    return manifest


def main():
    results = build_results()
    manifest = write_outputs(results)
    print('lane:', LANE)
    print('checks:', results['check_count'], 'failures:', results['failure_count'])
    print('results_sha256:', manifest['results_sha256'])
    print('results_bytes:', manifest['results_bytes'])
    if results['failure_count'] != 0:
        for name, rep in results['checks']['checks'].items():
            if not rep.get('ok'):
                print('FAILED CHECK:', name)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
