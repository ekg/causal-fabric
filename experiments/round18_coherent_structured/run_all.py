"""Deterministic runner for the Round-18 lane round18_coherent_structured."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = 'round18_coherent_structured'
OWNER = 'round18-coherent-structured'
ROUND = 18
PREFIX = 'R18CSTR-'
COMMAND = 'python3 -m experiments.round18_coherent_structured.run_all'
TEST_COMMAND = 'python3 -m pytest -q tests/test_round18_coherent_structured.py'

SOURCE_NAMES = [
    '__init__.py', 'core.py', 'sections.py', 'run_all.py',
    'notes.md', 'claims.tsv',
]

PARAMETERS = {
    'exact_arithmetic': (
        'Python int and fractions.Fraction; F_2 bit labels; no floats, no '
        'RNG, no clock, no third-party numerical library, no sibling imports'
    ),
    'field': ('Q for all finite certificates; C via cited CVZ/KMZ '
              'definitions and committed sibling text'),
    'no_floating_point': True,
    'no_randomness': True,
    'no_sibling_imports': True,
    'no_wall_clock': True,
    'caps': {
        'tensor_powers_certified_n_max': 2,
        'exact_contraction_r_max': 6,
        'matrix_dimension_max': 16,
        'target_tables_n_max': 8,
        'sqrt_fourier_tables_n_max': 8,
        'subgroup_signature_N_max': 16,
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
    src = checks['sources_and_startup_provenance']
    target = checks['target_frontier_and_bounds']
    fourier = checks['structured_fourier_block_theorems']
    tight = checks['structured_tight_constructions']
    class_cert = checks['class_structured_and_reproduced_certificates']
    gap = checks['coherent_monomial_gap_ledger']
    witness = checks['witness_search_no_go_ledger']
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
        'startup_web_search': src['startup_web_search'],
        'sources': src['sources'],
        'quotes_sha256': src['quotes_sha256'],
        'checks': assembled,
        'check_names': assembled['check_names'],
        'check_count': assembled['check_count'],
        'failure_count': assembled['failure_count'],
        'all_checks_pass': assembled['all_ok'],
        'summary': {
            'targets_n1_to_n8': [
                row['target'] for row in target['targets']],
            'rmax_crossing_n1_to_n8': target['rmax_crossing'],
            'frontier_rows': target['frontier_rows'],
            'structured_sqrtN_bounds_n1_to_n8':
                fourier['sqrt_bound_table_n1_to_n8'],
            'structured_tight_constructions_ok': tight['per_family_ok'],
            'class_structured_bound_note':
                class_cert['class_structured_bound_note'],
            'coherent_monomial_gap': gap['gap_rows_N4_N8_N16'],
            'witness_search_no_go': witness['family_search_summary_at_N16'],
            'n3_n4_structured_families': witness['n3_n4_structured_families'],
            'no_go_and_open_ledger': {
                'no_go': ledger['no_go'],
                'open_ledger': ledger['open_ledger'],
                'residual_risks': ledger['residual_risks'],
                'positive_findings': ledger['positive_findings'],
            },
        },
        'status_labels': {
            'proved': 'exact symbolic argument here plus exact finite certificates',
            'independently_reproduced': (
                'named external or committed result with exact provenance and '
                'exact in-lane certificate'),
            'conjectural': 'honest open problem; no impossibility claim',
            'refuted': 'explicit exact counterexample',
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
    test_file = ROOT / 'tests' / 'test_round18_coherent_structured.py'
    source_hashes[str(test_file.relative_to(ROOT))] = sha256_bytes(
        test_file.read_bytes())
    claims_lines = (LANE_DIR / 'claims.tsv').read_text(
        encoding='utf-8').splitlines()[1:]
    manifest = {
        'lane': LANE,
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'command': COMMAND,
        'test_command': TEST_COMMAND,
        'check_count': results['check_count'],
        'claim_count': sum(1 for line in claims_lines if line.strip()),
        'results_file': 'data/results.json',
        'results_bytes': len(results_bytes),
        'results_sha256': sha256_bytes(results_bytes),
        'source_sha256': source_hashes,
        'evidence_type': (
            'exact symbolic Fourier-block rank theorems CSTR-1/2/3 with exact '
            'rank/signature certificates; exact rational tight constructions '
            'at N=4,16 for three sqrtN families including all map entries; '
            'exact contractions for n=1,2 boxes and N=8/N=16 character '
            'certificates; exact target/frontier/obstruction/gap tables; '
            'primary source response ids and quote hashes'),
        'notes': (
            'Three new structured sqrtN upper bounds (coset-structured '
            'diagonal-output, singleton-output subgroup, affine-character '
            'diagonal) with exact tight r=2^n=sqrt(4^n) rational tensor-power '
            'certificates; all-n target obstruction for sqrtN and pair-class '
            'character families; no structured witness r>=7 at n=2 and no '
            'n=3/4 lower-bound improvement; honest coherent-vs-monomial gap '
            'characterization and open ledger.'),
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
