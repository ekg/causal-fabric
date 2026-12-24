"""Deterministic runner for the Round-18 lane round18_coherent_frontier2."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_frontier2'
OWNER = 'round18-coherent-frontier2'
ROUND = 18
PREFIX = 'R18CF2-'
COMMAND = 'python3 -m experiments.round18_coherent_frontier2.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_frontier2.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels; no floats, no '
        'RNG, no clock, no sibling imports'
    ),
    'field': 'Q for all finite certificates; C via cited theorems',
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'tensor_powers_certified_n_max': 2,
        'box_enumeration_m_max': 3,
        'box_enumeration_matchings_checked_m3': 136419,
        'target_tables_n_max': 24,
        'monomial_obstruction_table_n_max': 24,
        'rectangular_format_dims_max': 4,
        'matrix_rank_dimension_max': 4,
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
    frontier = checks['target_frontier_exact_tables']['frontier_rows_n1_to_8']
    diag = checks['diagonal_sparsity_no_go']
    mono = checks['monomial_box_no_go']
    m5 = checks['q_m5_window_and_constructions']['q_m5']
    rect = checks['rectangular_and_squared_bounds']
    gap = checks['monomial_coherent_gap_ledger']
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
            checks['sources_and_startup_provenance']['startup_web_search'],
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
            'diagonal_sparsity_theorem': diag['theorem'],
            'diagonal_target_necessity': diag['target_necessity'],
            'monomial_theorem': mono['theorem'],
            'monomial_target_obstructions_n1_to_8': (
                mono['monomial_target_table_n1_to_12'][:8]),
            'q_m5_window': m5['window'],
            'q_m5_status': m5['status'],
            'rectangular_counts': rect['counts'],
            'squared_bounds': rect['squared_bounds'],
            'monomial_coherent_gap': gap['gap_rows'],
            'monomial_asymptotic_note': gap['asymptotic_note'],
            'endpoint_no_go': checks['endpoint_scaling_no_go'][
                'no_go_statement'],
            'no_go_and_open_ledger': {
                'no_go': ledger['no_go'],
                'open_ledger': ledger['open_ledger'],
                'residual_risks': ledger['residual_risks'],
                'positive_findings': ledger['positive_findings'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact certificates',
            'independently_reproduced': (
                'named external/committed result with exact version/theorem '
                'and exact certificate'),
            'open': 'honest open problem; no impossibility claim',
            'conjectural': 'conditional statement',
            'refuted': 'explicit exact counterexample',
            'scoped_structured_no_go': (
                'proved only for a declared restricted family'),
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_frontier2.py'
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
            'exact symbolic diagonal-sparsity no-go and monomial box bound; '
            'exact finite contractions for n=1,2 boxes, N=8 rational '
            'certificate, M_2..M_5 coordinate boxes and cyclic (3,4,4) '
            '7-term boxes; exact target/frontier/rectangular/monomial tables; '
            'exact endpoint scaling arithmetic; primary sources with response '
            'ids and quote hashes'),
        'notes': (
            'Diagonal-sparsity no-go r <= max((N+1)/2, (1/2) sum_c t_c) '
            'generalises the diagonal-slice N/2 bound; monomial boxes satisfy '
            'r(r-1) <= r(N-r) hence r <= N/2, and combined with Kleinberg '
            'K(n)=6 C(2n,floor(2n/3)) cannot attain targets n=1..8. At N=8 '
            'monomial box max 2 < coherent 4. Q(M_5) stays in [12,14]; '
            'rectangular table 61 exact / 3 open unchanged; all linear-in-N '
            'bounds have base 4 and cannot prove Q~=c.'),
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
