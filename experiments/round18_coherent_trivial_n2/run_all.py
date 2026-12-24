"""Deterministic runner for the Round-18 lane round18_coherent_trivial_n2."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_trivial_n2'
OWNER = 'round18-coherent-trivial-n2'
ROUND = 18
PREFIX = 'R18CTN2-'
COMMAND = 'python3 -m experiments.round18_coherent_trivial_n2.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_trivial_n2.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; integer Hadamard/Pauli matrices; '
        'no floats, no RNG, no clock, no sibling imports'
    ),
    'field': 'Q for all finite certificates; asymptotic statements over C via cited theorems',
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'tensor_power_n_max_certified': 2,
        'slice_matrix_dim_max': 16,
        'hadamard_dim_max': 16,
        'pauli_algebra_n_max': 2,
        'target_table_n_max': 8,
        'small_n_bounds_table_n_max': 5,
        'brute_force_box_enumeration': 'not used',
        'backtracking_search': 'not used (stopped per steering)',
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
        'base_commit': 'c1ff9c7',
        'parameters': PARAMETERS,
        'startup_web_search': research['sources_and_startup_provenance']['startup_web_search'],
        'sources': research['sources_and_startup_provenance']['sources'],
        'quotes_sha256': research['sources_and_startup_provenance']['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'q_trivial_n2_interval': '[6, 16]',
            'q_pauli_n2_interval': '[6, 12]',
            'targets_n1_to_n5': [4, 13, 46, 163, 582],
            'n1_exact_values': {'trivial': 2, 'pauli': 2},
            'n2_target13_pauli': 'obstructed: 12 < 13',
            'n2_target13_trivial': 'open in [6, 16]',
            'character_diagonal_ansatz_n2_max_r': 8,
            'character_diagonal_ansatz_n1_max_r': 2,
            'pauli_preimage_rank_bound': (
                '4*rank(Z_j)+2r-32 <= 1, excluding r=15,16 and giving '
                'rank(Z_j)<=1 for r=13; does not improve Q<=12'
            ),
            'small_n_exceed_c_power': research['targets_and_small_n_bounds']['small_n_exceed_summary'],
            'no_go_and_open_ledger': {
                'no_go': research['no_go_and_open_ledger']['no_go'],
                'open_ledger': research['no_go_and_open_ledger']['open_ledger'],
                'residual_risks': research['no_go_and_open_ledger']['residual_risks'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact certificates',
            'independently_reproduced': 'named external result with exact version/theorem and exact certificate',
            'scoped_structured_no_go': 'proved only for the declared restricted family of local maps',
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_trivial_n2.py'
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
            'exact symbolic contraction/Fourier/Sylvester reductions; exact '
            'rational box contractions, slice-identity and Fourier rank-one '
            'certificates; exact Pauli algebra and n=1 normal-form '
            'certificates; exact integer target/bound tables; scoped no-go '
            'and open ledger; cited primary sources with response ids'
        ),
        'notes': (
            'Target 13 at n=2 is obstructed for T_pauli (Q<=12<13) and open '
            'for T_trivial ([6,16]). No new explicit coherent restriction '
            'above 6 is certified; the character-diagonal ansatz obeys r<=8 '
            'at n=2 and r<=2 at n=1. Brute-force searches were not used.'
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
