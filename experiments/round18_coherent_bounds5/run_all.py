"""Deterministic runner for the Round-18 lane ``round18_coherent_bounds5``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_bounds5'
OWNER = 'round18-coherent-bounds5'
ROUND = 18
PREFIX = 'R18CB5-'
COMMAND = 'python3 -m experiments.round18_coherent_bounds5.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_bounds5.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels; no floats, no '
        'RNG, no clock, no third-party library, no sibling-lane imports'
    ),
    'field': (
        'Q for every finite certificate; rank/dimension statements over any '
        'field; Walsh/character statements (Lemmas B0, B1) require char != 2; '
        'no asymptotic statement is new'
    ),
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'caps': sections.check_caps_scope()['caps'],
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results():
    assembled = sections.build_checks()
    checks = assembled['checks']
    frontier = checks['crossing_and_frontier_intervals']['frontier_rows']
    certs = checks['pair_class_certificates_m3_m4']['certificates']
    ledger = checks['no_go_open_ledger']
    fam = checks['character_family_caps_and_targets']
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
            'new_theorem_B1_character_spanning_bound': fam['statement'],
            'character_family_caps_n1_to_n4': [
                {
                    'n': row['n'], 'N': row['N'], 'target': row['target'],
                    'per_t': row['per_t'], 'family_cap': row['family_cap'],
                    'obstructs_target': row['obstructs_target'],
                }
                for row in fam['rows']
            ],
            'character_family_N8_no_go': fam['N8_no_go'],
            'new_lemma_B0_c_monomial': checks['lemma_B0_c_monomial_grid'],
            'new_lemma_A_slice_dependency': {
                'statement': (
                    'any nonzero lambda in ker(lambda -> sum_c lambda_c w_c) '
                    'of a restriction <r>_4 <= T_omega has '
                    '|supp lambda| <= 2(N - r); hence dim ker <= 2(N - r) and '
                    'd_w = dim span{w_c} >= 2r - N'
                ),
                'reports': checks['lemma_A_slice_dependencies']['reports'],
                'tight_at_N8_r4':
                    checks['lemma_A_slice_dependencies']['tight_at_N8_r4'],
            },
            'method_no_go': checks['slice_dimension_method_no_go'],
            'exact_certificates': {
                'boxes': checks['box_certificates_n1_n2']['certificates'],
                'N8_r4_character_ansatz':
                    certs['m3_r4_N8']['character_ansatz'],
                'N16_r5_character_ansatz':
                    certs['m4_r5_N16']['character_ansatz'],
                'N16_r5_pairs': certs['m4_r5_N16']['pairs'],
            },
            'box_escape_from_character_family':
                checks['theorem_B1_character_ansatz_audit']['box_escape'],
            'no_go_and_open_ledger': {
                'no_go': ledger['no_go'],
                'open_ledger': ledger['open_ledger'],
                'honest_negatives': ledger['honest_negatives'],
                'residual_risks': ledger['residual_risks'],
            },
        },
        'status_labels': {
            'proved': (
                'exact symbolic argument in notes.md plus finite exact '
                'certificates inside declared caps'),
            'independently_reproduced': (
                'named committed sibling result (text only) re-certified by '
                'exact arithmetic in this lane'),
            'scoped_structured_no_go': 'proved only for a declared family',
            'open': 'honest open problem; no impossibility claim',
            'conjectural': 'conditional statement',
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_bounds5.py'
    if test_file.exists():
        source_hashes[str(test_file.relative_to(ROOT))] = sha256_bytes(
            test_file.read_bytes())
    claim_lines = [
        line for line in (LANE_DIR / 'claims.tsv').read_text(
            encoding='utf-8').splitlines()[1:] if line.strip()
    ]
    manifest = {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'check_count': results['check_count'],
        'claim_count': len(claim_lines),
        'results_file': 'data/results.json',
        'results_bytes': len(results_bytes),
        'results_sha256': sha256_bytes(results_bytes),
        'source_sha256': source_hashes,
        'evidence_type': (
            'exact symbolic Lemma A (output-slice dependency support bound), '
            'Lemma B0 (mixing matrix is monomial) and Theorem B1 (character '
            'spanning bound 2r <= 2^t + N/2^t refining the committed '
            'one-sided character bound); exact rational certificates for the '
            'n=1/n=2 boxes (both twists), the m=3 r=4 and m=4 r=5 pair-class '
            'character restrictions; exact target/crossing/frontier/rank '
            'tables; bounded grid check of Lemma B0'),
        'notes': (
            'No new general upper bound below the committed frontier and no '
            'asymptotic improvement: the exact window Q~ in [(729/16)^{1/3},4] '
            'and the open targets T_trivial n>=4 and T_pauli n>=6 are '
            'preserved.  Theorem B1 caps the one-sided character family at '
            'floor((N+1)/2) (recovering the committed bound at t = m) and at '
            'r = 4 = N/2 for N = 8, so that family cannot close the [4,5] gap '
            'of Q(T(F_2^3)).  Lemma A gives |supp lambda| <= 2(N-r) for output '
            'slice dependencies (tight at N=8, r=4) and the combination with '
            'the slice-dimension inequality collapses to the trivial r <= N.'),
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
