"""Deterministic runner for the Round-18 lane round18_coherent_asymptotic3."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_asymptotic3'
OWNER = 'round18-coherent-asymptotic3'
ROUND = 18
PREFIX = 'R18CA3-'
COMMAND = 'python3 -m experiments.round18_coherent_asymptotic3.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_asymptotic3.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels and Walsh '
        'characters; no floats, no square roots, no RNG, no clock, no '
        'sibling imports'
    ),
    'field': (
        'Q for all finite certificates; rank/dimension arguments over any '
        'field; char != 2 for Walsh/Fourier statements; C for the cited CVZ '
        'quantum functionals and KSS construction'
    ),
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': {
        'box_contractions_m_max': 4,
        'box_m3_exhaustion_cases': 630,
        'sign_matrix_checks_r_max': 3,
        'sign_matrices_checked': 528,
        'target_table_n_max': 12,
        'box_target_table_n_max': 24,
        'n_tower_table_n_max': 8,
        'm_tower_table_m_max': 12,
        'rmax_table_m_max': 8,
        'dense_rank_matrix_dim_max': 16,
        'unbounded_search': 'not used',
        'backtracking': 'not used',
        'heavy_black_box_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    rate = checks['rate_and_exponent_conversion']
    mono = checks['monomial_rate_theorem']
    qf = checks['quantum_functional_constant_four']
    ssf = checks['strassen_support_functional_identity']
    return {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'base_commit': sections.BASE_COMMIT,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'parameters': PARAMETERS,
        'startup_web_search': checks['sources_and_startup_provenance']
        ['startup_web_search'],
        'sources': checks['sources_and_startup_provenance']['sources'],
        'quotes_sha256': checks['sources_and_startup_provenance']
        ['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'targets_n1_to_n12': checks['target_and_constant_exact_arithmetic']
            ['targets_n1_to_n12'],
            'constants': checks['target_and_constant_exact_arithmetic']
            ['constants'],
            'monomial_rate_theorem': {
                'statement': mono['statement'],
                'consequence': mono['consequence'],
                'min_cap_exceptions_n_le_24': mono['min_cap_exceptions'],
                'kleinberg_exceptions_n_ge_7': mono['kleinberg_exceptions_n_ge_7'],
            },
            'strassen_support_functional': {
                'statement': ssf['statement'],
                'consequence': ssf['consequence'],
            },
            'quantum_functionals': {
                'statement': qf['statement'],
                'consequence': qf['consequence'],
            },
            'balanced_coset_pair_no_go': {
                'statement': checks['balanced_coset_pair_no_go']['statement'],
                'consequence': checks['balanced_coset_pair_no_go']['consequence'],
            },
            'two_sided_character_singleton_lemma': {
                'statement': checks['two_sided_character_singleton_lemma']
                ['statement'],
            },
            'rate_conversion': {
                'statement': rate['statement'],
                'best_certified_rate_m_tower': rate['certified_rate_lower_bounds']
                ['best'],
                'conclusion': rate['conclusion'],
            },
            'frontier_upper_bounds_n1_to_n8': {
                'trivial': [r['triv_upper'] for r in
                            checks['frontier_and_witness_ledger']
                            ['frontier_rows_n1_to_n8']],
                'pauli': [r['pauli_upper'] for r in
                          checks['frontier_and_witness_ledger']
                          ['frontier_rows_n1_to_n8']],
            },
            'no_go_and_open_ledger': {
                'no_go': checks['no_go_open_ledger']['no_go'],
                'positive_findings': checks['no_go_open_ledger']
                ['positive_findings'],
                'open_ledger': checks['no_go_open_ledger']['open_ledger'],
                'residual_risks': checks['no_go_open_ledger']['residual_risks'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus finite exact certificates',
            'independently_reproduced': (
                'named external result with exact version/theorem and exact '
                'certificate'
            ),
            'conjectural': 'honest open problem; no impossibility claim',
            'refuted': 'explicit exact counterexample',
            'scoped_structured_no_go': (
                'proved only for a declared restricted family'
            ),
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_asymptotic3.py'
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
            'exact monomial-rate theorem (Kleinberg upper + KSS lower with '
            'exact binomial certificate), exact Strassen support functional '
            'and CVZ quantum functional identity at 4 on T_trivial/T_pauli '
            '(flat marginals, exact Q certificates), new scoped no-gos '
            '(balanced coset-pair r = N/2; two-sided character-spanned '
            'singleton classes t >= r + 1), exact bounded T(m) values and '
            'box contractions, exact target/rate/frontier tables, cited '
            'primary sources with response ids'
        ),
        'notes': (
            'Monomial coordinate-box rate of T_omega^{tensor n} equals '
            'theta^2 = c = 9/2^{4/3} exactly, so c is the monomial rate and '
            'Q~ > c iff coherence beats boxes at the exponential rate. Every '
            'explicit CVZ universal spectral point (4 gauge points and the '
            'quantum simplex F_theta) equals exactly 4 on both twists, and '
            'every Strassen upper support functional zeta^theta equals 4^n '
            'on the n-th power; no explicit spectral point gives < 4. New '
            'scoped no-gos: balanced coset-pair class-structured family '
            'empty at r = N/2; two-sided character-spanned singleton classes '
            'need t >= r + 1. Q~ remains in [c, 4] for both twists.'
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
