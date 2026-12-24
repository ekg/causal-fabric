"""Tests for Round-18 lane round18_coherent_witness4."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_witness4 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / 'experiments' / 'round18_coherent_witness4'
RESULTS_PATH = LANE_DIR / 'data' / 'results.json'
MANIFEST_PATH = LANE_DIR / 'manifest.json'
CLAIMS_PATH = LANE_DIR / 'claims.tsv'
LANE_PY_FILES = [
    LANE_DIR / '__init__.py',
    LANE_DIR / 'core.py',
    LANE_DIR / 'sections.py',
    LANE_DIR / 'run_all.py',
]


def load_results():
    return json.loads(RESULTS_PATH.read_text(encoding='utf-8'))


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def walk_no_floats(obj):
    if isinstance(obj, float):
        return False
    if isinstance(obj, dict):
        return all(walk_no_floats(k) and walk_no_floats(v)
                   for k, v in obj.items())
    if isinstance(obj, list):
        return all(walk_no_floats(x) for x in obj)
    return True


def recompute_case_count(N, r, xdiag, diag):
    total = 0
    pairs = []
    for d in range(r, N + 1):
        if d == r and r > xdiag:
            continue
        for dp in range(r, N + 1):
            if dp == r and r > diag:
                continue
            if d + dp <= N + r:
                total += 1
                pairs.append((d, dp))
    return total, pairs


def test_schema_manifest_and_hashes():
    results = load_results()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
    assert results['lane'] == 'round18_coherent_witness4'
    assert results['owner'] == 'round18-coherent-witness4'
    assert results['round'] == 18
    assert results['prefix'] == 'R18CW4-'
    assert results['base_commit'] == '1fc2e9f'
    assert results['check_count'] == 10
    assert results['failure_count'] == 0
    assert results['all_checks_pass'] is True
    assert manifest['lane'] == results['lane']
    assert manifest['prefix'] == 'R18CW4-'
    assert manifest['check_count'] == 10
    assert manifest['claim_count'] == 10
    assert manifest['results_sha256'] == sha256_file(RESULTS_PATH)
    assert manifest['results_bytes'] == RESULTS_PATH.stat().st_size
    for rel, digest in manifest['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert sha256_file(path) == digest, rel
    test_rel = 'tests/test_round18_coherent_witness4.py'
    assert test_rel in manifest['source_sha256']
    assert manifest['source_sha256'][test_rel] == sha256_file(Path(__file__))


def test_deterministic_rebuild_equality():
    committed = load_results()
    rebuilt = run_all.build_results()
    assert json.dumps(rebuilt, sort_keys=True) == json.dumps(
        committed, sort_keys=True)


def test_claims_schema_and_ledger():
    lines = [line for line in CLAIMS_PATH.read_text(
        encoding='utf-8').splitlines() if line.strip()]
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [line.split('\t') for line in lines[1:]]
    assert len(rows) == 10
    assert [r[0] for r in rows] == [f'R18CW4-{i:02d}'
                                    for i in range(1, 11)]
    allowed = {'proved', 'independently reproduced', 'conjectural',
               'scoped_structured_no_go', 'refuted'}
    for row in rows:
        assert len(row) == 9, row[0]
        assert row[2] in allowed, (row[0], row[2])
        assert row[7] == 'round18-coherent-witness4'
        assert row[8] == '18'
        assert row[1].strip() and row[3].strip() and row[4].strip()


def test_hygiene_no_floats_rng_clock_or_sibling_imports():
    forbidden_roots = {
        'numpy', 'scipy', 'random', 'time', 'datetime', 'math', 'cmath',
        'statistics',
    }
    for path in LANE_PY_FILES:
        text = path.read_text(encoding='utf-8')
        assert 'float(' not in text, path.name
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split('.')[0]
                    assert root not in forbidden_roots, (path.name, alias.name)
                    assert not alias.name.startswith('experiments.round18_'), (
                        path.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ''
                root = mod.split('.')[0]
                assert root not in forbidden_roots, (path.name, mod)
                assert not mod.startswith('experiments.round18_'), (
                    path.name, mod)
                assert 'round18_' not in mod, (path.name, mod)
    results_text = RESULTS_PATH.read_text(encoding='utf-8')
    assert 'Fraction(' not in results_text
    results = json.loads(results_text)
    assert walk_no_floats(results)


def test_targets_crossing_and_rate_thresholds():
    assert [core.target_value(n) for n in range(1, 13)] == [
        4, 13, 46, 163, 582, 2076, 7415, 26483,
        94586, 337826, 1206594, 4309533,
    ]
    for n in range(1, 13):
        r = core.target_value(n)
        assert 16 ** n * r ** 3 > 729 ** n
        assert 16 ** n * (r - 1) ** 3 <= 729 ** n
    assert [core.rmax_crossing(4 ** n) for n in range(1, 9)] == [
        3, 11, 45, 181, 724, 2896, 11585, 46341,
    ]
    for n in range(1, 9):
        N = 4 ** n
        r = core.rmax_crossing(N)
        assert 2 * r * r - r <= N * N
        assert 2 * (r + 1) ** 2 - (r + 1) > N * N
    expected = {2: 3, 3: 5, 4: 7, 5: 11, 6: 17,
                7: 26, 8: 41, 9: 65, 10: 102}
    for m, r in expected.items():
        assert core.min_r_cube_gt(4 ** m) == r
        assert (r - 1) ** 3 <= 4 ** m < r ** 3
    certs = core.rate_certificates()
    assert certs['c_gt_2_4over3']['holds'] is True
    assert certs['c_between_3_and_4']['holds'] is True
    assert certs['best_monomial_box_finite_rate']['holds'] is True
    assert certs['pauli_best_finite_rate']['holds'] is True
    assert 6 ** 3 < 4 ** 4 and 6 ** 3 < 2 ** 8


def test_exact_witness_contractions_and_maps():
    results = load_results()
    certs = results['checks']['checks']['exact_witness_certificates'][
        'certificates']
    expected_r = {
        'n1_box_trivial': 2, 'n1_box_pauli': 2,
        'n2_box_trivial': 6, 'n2_box_pauli': 6,
        'n1_box_square_trivial': 4, 'n1_box_square_pauli': 4,
        'n8_character_trivial': 4,
    }
    for key, r in expected_r.items():
        rec = certs[key]
        assert rec['r'] == r
        assert rec['direct_contraction']['mismatch_count'] == 0
        assert rec['direct_contraction']['matches_unit_tensor'] is True
        assert rec['direct_contraction']['nonzero_entries'] == r
        assert rec['direct_contraction']['map_ranks'] == [r, r, r, r]
        assert rec['compressed_contraction']['mismatch_count'] == 0
        assert rec['compressed_contraction']['matches_diagonal_unit'] is True
        # parse stored exact strings back to Fractions and recompute directly
        maps = [
            [[Fraction(x) for x in row] for row in M]
            for M in rec['maps_fraction_strings']
        ]
        kind = rec['kind']
        m = rec['m']
        direct = core.direct_contraction(kind, m, maps)
        assert direct['mismatch_count'] == 0
        assert direct['matches_unit_tensor'] is True
    # independent construction of n=2 boxes and N=8 character certificate
    for kind in ('trivial', 'pauli'):
        m, maps, _ = core.n2_box_maps(kind)
        direct = core.direct_contraction(kind, m, maps)
        assert m == 4 and len(maps[0]) == 6
        assert direct['matches_unit_tensor'] is True
        assert direct['mismatch_count'] == 0
        m1, maps1, _ = core.n1_box_maps(kind)
        assert m1 == 2 and len(maps1[0]) == 2
        assert core.direct_contraction(kind, m1, maps1)[
            'matches_unit_tensor'] is True
    cert = core.n8_character_certificate()
    rep = core.direct_contraction('trivial', 3, cert['maps'])
    assert cert['r'] == 4 and rep['mismatch_count'] == 0
    assert rep['matches_unit_tensor'] is True


def test_slice_dimension_certificates():
    expected = {
        'n1_box_trivial': (4, 4, 2, 2, 0, 6),
        'n1_box_pauli': (4, 4, 2, 2, 0, 6),
        'n2_box_trivial': (16, 16, 6, 10, 0, 22),
        'n2_box_pauli': (16, 16, 6, 10, 0, 22),
        'n8_character_trivial': (8, 4, 4, 0, 0, 8),
    }
    by_label = {}
    for kind in ('trivial', 'pauli'):
        m, maps, _ = core.n1_box_maps(kind)
        by_label[f'n1_box_{kind}'] = core.compressed_report(kind, m, maps)
        m2, maps2, _ = core.n2_box_maps(kind)
        by_label[f'n2_box_{kind}'] = core.compressed_report(kind, m2, maps2)
    cert = core.n8_character_certificate()
    by_label['n8_character_trivial'] = core.compressed_report(
        'trivial', cert['m'], cert['maps'])
    for label, (N, d, dp, ex, ew, s) in expected.items():
        rep = by_label[label]
        assert rep['N'] == N and rep['d_x'] == d and rep['d_w'] == dp
        assert rep['e_x'] == ex and rep['e_w'] == ew
        assert rep['d_x'] + rep['d_w'] == s
        assert rep['e_x'] == rep['d_x'] - rep['r']
        assert rep['e_w'] == rep['d_w'] - rep['r']
        assert rep['slice_dimension_inequality_holds'] is True
        assert rep['max_w_rank'] <= 1


def test_structured_caps_candidate_counts_and_lower_bounds():
    caps = {row['m']: row for row in core.structured_caps_table()}
    assert caps[2]['monomial_box_cap'] == 2
    assert caps[3]['monomial_box_cap'] == 3
    assert caps[4]['monomial_box_cap'] == 6
    assert caps[3]['class_structured_or_output_diagonal_cap'] == 4
    assert caps[4]['class_structured_or_output_diagonal_cap'] == 8
    assert caps[4]['pair_class_character_cap'] == 5
    assert caps[4]['sqrt_families_cap'] == 4
    assert caps[3]['x_diagonal_cap'] == 4
    assert caps[4]['x_diagonal_cap'] == 8
    assert caps[4]['crossing_cap'] == 11
    assert caps[6]['pauli_quadratic_cap'] == 35
    assert caps[8]['pauli_quadratic_cap'] == 135

    # independent candidate counts
    assert recompute_case_count(8, 5, 4, 4) == (
        3, [(6, 6), (6, 7), (7, 6)])
    assert recompute_case_count(16, 7, 8, 8)[0] == 55
    assert recompute_case_count(64, 17, 32, 32)[0] == 1176
    assert recompute_case_count(256, 41, 128, 128)[0] == 23436
    assert recompute_case_count(16, 7, 8, 8)[0] == 55
    assert recompute_case_count(16, 8, 8, 8)[0] == 45
    assert recompute_case_count(16, 9, 8, 8)[0] == 21

    rows = core.lower_bounds_table(8)
    assert [r['trivial_lower'] for r in rows] == [
        2, 6, 16, 36, 96, 256, 576, 1536]
    assert [r['pauli_lower'] for r in rows] == [
        2, 6, 12, 36, 72, 216, 432, 1296]
    assert [r['target'] for r in rows] == [
        4, 13, 46, 163, 582, 2076, 7415, 26483]


def test_provenance_and_no_go_ledger():
    results = load_results()
    src = results['checks']['checks']['sources_and_startup_provenance']
    assert src['startup_web_search']['web_search_response_ids'] == [
        'my11y7v433952h']
    assert src['startup_web_search']['fetch_content_response_ids'] == [
        'my12mo0pyhyq4u', 'my12mu0tua4yax']
    assert len(src['sources']) == 4
    assert len(src['sibling_lanes_read_as_text_only']) == 12
    for digest in src['quotes_sha256'].values():
        assert len(digest) == 64
    ledger = results['checks']['checks']['no_go_open_ledger']
    assert len(ledger['no_go']) == 5
    assert len(ledger['open_ledger']) == 6
    assert len(ledger['residual_risks']) == 5
    assert ledger['ok'] is True
    # no float or Fraction text in results
    text = RESULTS_PATH.read_text(encoding='utf-8')
    assert 'Fraction(' not in text
    assert walk_no_floats(results)
