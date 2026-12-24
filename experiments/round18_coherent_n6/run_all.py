"""Deterministic runner for the Round-18 lane round18_coherent_n6."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_n6'
OWNER = 'round18-coherent-n6'
ROUND = 18
PREFIX = 'R18CN6-'
COMMAND = 'python3 -m experiments.round18_coherent_n6.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_n6.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels; no floats, no '
        'RNG, no clock, no sibling imports'
    ),
    'field': 'Q for all finite certificates; Q/C via cited theorems',
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'tensor_power_n_max_certified': 2,
        'box_dim_max': 16,
        'crossing_bijection_n_max': 3,
        'crossing_arithmetic_n_max': 8,
        'pair_class_construction_m_max': 4,
        'calg1_ilp_r_max': 64,
        'target_table_n_max': 8,
        'combined_bounds_n_max': 8,
        'unbounded_search': 'not used',
        'heavy_black_box_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    cross = checks['crossing_cut_sylvester_bound']
    comb = checks['combined_bound_tables']
    nhalf = checks['proposed_n_half_conditionality']
    n6 = checks['pauli_n6_frontier_and_calg1_limit']
    return {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'base_commit': sections.BASE_COMMIT,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'parameters': PARAMETERS,
        'startup_web_search': checks['sources_and_startup_provenance']['startup_web_search'],
        'sources': checks['sources_and_startup_provenance']['sources'],
        'quotes_sha256': checks['sources_and_startup_provenance']['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'targets_n1_to_n8': checks['targets_and_exact_arithmetic']['targets_n1_to_n8'],
            'crossing_cut_rmax_n1_to_n8': cross['rmax_values_n1_to_n8'],
            'new_obstructions': checks['new_obstructions_trivial_n2_n3'],
            'bound_rows': comb['rows'],
            'intervals': comb['intervals'],
            'class_structured_n_half': {
                'status': 'proved for class-structured (selector) family',
                'tight_example_N8_r': checks['class_structured_n_half_theorem']
                ['tight_example_N8']['r'],
            },
            'pair_class_bound': {
                'formula': 'min(m+1, 2^{m-1})',
                'm4_N16_max_r': 5,
                'box_n2_lower': 6,
            },
            'proposed_n_half': {
                'status': nhalf['status'],
                'conditional_obstructed_n': [
                    r['n'] for r in nhalf['rows'] if r['N_half_lt_target']],
                'asymptotic_note': nhalf['asymptotic_note'],
            },
            'pauli_n6': n6['window_n6'],
            'pauli_n6_method_limit': n6['method_limit_statement'],
            'no_go_and_open_ledger': {
                'no_go': checks['no_go_open_ledger']['no_go'],
                'open_ledger': checks['no_go_open_ledger']['open_ledger'],
                'residual_risks': checks['no_go_open_ledger']['residual_risks'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact certificates',
            'independently_reproduced': 'named external result with exact version/theorem and exact certificate',
            'conjectural': 'honest open problem; no impossibility claim',
            'refuted': 'explicit exact counterexample',
            'scoped_structured_no_go': 'proved only for a declared restricted family',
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
        source_hashes[str(REL_DIR / name)] = sha256_bytes(
            (LANE_DIR / name).read_bytes())
    test_file = ROOT / 'tests' / 'test_round18_coherent_n6.py'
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
            'exact symbolic crossing-cut Sylvester bound, class-structured '
            'N/2 theorem and pair-class rank obstruction; exact Q-rank '
            'flattening and bijection certificates; exact n=1,2 box '
            'contractions; exact pair-class construction certificates; exact '
            'integer target/rmax/ILP tables; reproduced counterexample; cited '
            'primary sources with response ids'
        ),
        'notes': (
            'New unconditional crossing-cut bound Q(T_omega^{tensor n}) <= '
            'r_max(n) with 2r^2 - r <= 16^n obstructs target 13 at n=2 and '
            'target 46 at n=3 for T_trivial. Class-structured restrictions '
            'satisfy r <= N/2 (sharp at N=8). Pair-class character '
            'constructions satisfy r <= min(m+1, 2^{m-1}) (max 5 at N=16). '
            'Proposed Q<=N/2 remains open in general; n=6 Pauli window is '
            '[216,2079] vs target 2076 and CALG-1 cannot exclude 2079.'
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
