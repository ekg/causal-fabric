"""Deterministic runner for Round-18 lane round18_coherent_rank_methods."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_rank_methods'
OWNER = 'round18-coherent-rank-methods'
ROUND = 18
PREFIX = 'R18CRM-'
COMMAND = 'python3 -m experiments.round18_coherent_rank_methods.run_all'
TEST_COMMAND = (
    'python3 -m pytest -q tests/test_round18_coherent_rank_methods.py'
)

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels for the group '
        'labels and Walsh characters; no floats, no RNG, no clock, no '
        'sibling imports'
    ),
    'field': 'Q for all finite certificates; C for cited asymptotic/'
             'geometric theorems and character arguments',
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'dense_box_contractions_m_max': 4,
        'dense_box_r_max': 6,
        'character_certificate_N': 8,
        'tensor_square_support_m': 6,
        'mixing_lemma_r': 2,
        'mixing_lemma_pairs_checked': 2304,
        'target_and_monomial_tables_n_max': 24,
        'method_cap_tables_n_max': 8,
        'crossing_flattening_rank_matrix_dim_n1': 16,
        'fraction_matrix_dim_max': 16,
        'dense_N2_flattening_rank_for_n_ge_2': 'not used (structural '
                                               'bijection proof)',
        'unbounded_search': 'not used',
        'brute_force_backtracking_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    frontier = checks['target_frontier_exact_tables'][
        'frontier_rows_n1_to_n8']
    mono = checks['monomial_box_theorem']
    char = checks['one_sided_character_obstruction']
    syl = checks['single_cut_sylvester_cap']
    caps = checks['slice_partition_geometric_caps']
    nec = checks['target_witness_necessary_conditions']
    ledger = checks['no_go_and_caps_ledger']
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
            'monomial_box_theorem': mono['theorem'],
            'monomial_target_table_n1_to_n12':
                mono['monomial_target_table_n1_to_n24'][:12],
            'new_n9_obstruction': mono['new_n9_obstruction'],
            'min_bound_exceptions': mono['min_bound_exceptions'],
            'one_sided_character_theorem': char['theorem'],
            'one_sided_character_target_table':
                char['target_obstruction_table_n1_to_n8'],
            'single_cut_sylvester_theorem': syl['theorem'],
            'single_cut_target_caps': syl['target_cap_rows'],
            'slice_partition_geometric_proof':
                caps['slice_rank_self_contained_proof'],
            'slice_partition_geometric_target_caps':
                caps['target_cap_rows'],
            'koszul_scope': caps['koszul_scope'],
            'open_target_conditions_n4_trivial':
                nec['open_target_n4_trivial'],
            'open_target_conditions_n6_pauli':
                nec['open_target_n6_pauli'],
            'resolved_targets_n2_n3':
                nec['resolved_targets_n2_n3'],
            'diagonal_excess_table': nec['diagonal_excess_table'],
            'm64_calg_method_limit':
                checks['q_m64_calg_method_limit']['facts'],
            'no_go_and_open_ledger': {
                'no_go': ledger['no_go'],
                'open_ledger': ledger['open_ledger'],
                'residual_risks': ledger['residual_risks'],
                'positive_findings': ledger['positive_findings'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact '
                      'certificates',
            'independently_reproduced': 'named external/committed result '
                                        'with exact version/theorem and '
                                        'exact certificate',
            'open': 'honest open problem; no impossibility claim',
            'conjectural': 'conditional statement',
            'refuted': 'explicit exact counterexample',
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_rank_methods.py'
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
            'exact symbolic theorem CRM-1 (exponent-2 monomial box bound '
            'r <= floor((N+2)/3)) and theorem CRM-2 (one-sided '
            'character-rowspace obstruction r <= (N+1)/2 for '
            'T_trivial); exact finite contractions for n=1,2 boxes and '
            'N=8 rational certificate; exact tensor-square support check '
            'and lower-bound DP; exact single-cut Sylvester, slice-rank, '
            'geometric-rank and Koszul-scope caps; exact target and '
            'witness-necessary-condition tables; primary sources with '
            'response ids and quote hashes'),
        'notes': (
            'New sharp monomial-box bound r <= floor((N+2)/3) (exact '
            'maxima 2 at N=4, 6 at N=16; resolves n=9 monomial target). '
            'New one-sided character-rowspace obstruction r <= (N+1)/2 '
            'for T_trivial. Single-cut Sylvester cap r_max(N); general '
            'flattening/slice/partition/geometric caps exceed open '
            'targets n=4 trivial (163) and n=6 Pauli (2076); Koszul/Young '
            'flattenings are border-rank lower-bound methods. CALG-1 '
            'multiset of size 2079 remains feasible at r=64. '
            'Q(T_trivial^2) in [6,11] target 13 obstructed; '
            'Q(T_trivial^3) in [16,45] target 46 obstructed.'),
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
