"""Tests for Round-18 lane round18_coherent_rank_methods."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_rank_methods import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / 'experiments' / 'round18_coherent_rank_methods'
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


def test_schema_manifest_and_hashes():
    results = load_results()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
    assert results['lane'] == 'round18_coherent_rank_methods'
    assert results['owner'] == 'round18-coherent-rank-methods'
    assert results['round'] == 18
    assert results['prefix'] == 'R18CRM-'
    assert results['base_commit'] == '4718877'
    assert results['check_count'] == 11
    assert results['failure_count'] == 0
    assert results['all_checks_pass'] is True
    assert manifest['lane'] == results['lane']
    assert manifest['prefix'] == 'R18CRM-'
    assert manifest['check_count'] == 11
    assert manifest['claim_count'] == 12
    assert manifest['results_sha256'] == sha256_file(RESULTS_PATH)
    assert manifest['results_bytes'] == RESULTS_PATH.stat().st_size
    for rel, digest in manifest['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert sha256_file(path) == digest, rel
    test_rel = 'tests/test_round18_coherent_rank_methods.py'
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
    assert len(rows) == 12
    assert [r[0] for r in rows] == [f'R18CRM-{i:02d}'
                                    for i in range(1, 13)]
    allowed = {'proved', 'independently reproduced', 'conjectural',
               'scoped_structured_no_go', 'refuted'}
    for row in rows:
        assert len(row) == 9
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-rank-methods'
        assert row[8] == '18'
        assert row[1].strip() and row[3].strip() and row[4].strip()


def test_hygiene_no_floats_rng_clock_or_sibling_imports():
    import ast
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
    sources_text = '\n'.join(
        (LANE_DIR / name).read_text(encoding='utf-8')
        for name in ['__init__.py', 'core.py', 'sections.py', 'run_all.py']
    )
    assert 'import' in sources_text


def test_targets_crossing_and_frontier():
    expected_targets = [4, 13, 46, 163, 582, 2076, 7415, 26483,
                        94586, 337826, 1206594, 4309533]
    assert [core.target_value(n) for n in range(1, 13)] == expected_targets
    for n in range(1, 13):
        r = core.target_value(n)
        assert 16 ** n * r ** 3 > 729 ** n
        assert 16 ** n * (r - 1) ** 3 <= 729 ** n
    expected_rmax = [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert [core.rmax_from_N(4 ** n) for n in range(1, 9)] == expected_rmax
    for n in range(1, 9):
        r = core.rmax_from_N(4 ** n)
        assert 2 * r * r - r <= 16 ** n
        assert 2 * (r + 1) ** 2 - (r + 1) > 16 ** n
    lower = core.tensor_decomposition_lower_bounds(8)
    assert [row['lower'] for row in lower['trivial']] == [
        2, 6, 16, 36, 96, 256, 576, 1536]
    assert [row['lower'] for row in lower['pauli']] == [
        2, 6, 12, 36, 72, 216, 432, 1296]
    frontier = {row['n']: row for row in core.frontier_table(8, lower)}
    assert frontier[2]['trivial_status'] == 'obstructed'
    assert frontier[3]['trivial_status'] == 'obstructed'
    assert frontier[4]['trivial_status'] == 'open'
    assert frontier[4]['trivial_upper'] == 181
    assert frontier[6]['pauli_status'] == 'open'
    assert frontier[6]['pauli_upper'] == 2079
    assert frontier[6]['target'] == 2076
    assert frontier[2]['trivial_lower'] == 6
    assert frontier[3]['trivial_lower'] == 16


def test_monomial_box_theorem_and_new_n9():
    for n in range(1, 9):
        N = 4 ** n
        B = core.monomial_box_bound(N)
        assert B == (N + 2) // 3
        assert 3 * (B - 1) <= N - 1 < 3 * B
    assert core.monomial_box_bound(4) == 2
    assert core.monomial_box_bound(16) == 6
    box_n1 = core.box_matching_report('trivial', 2, [0, 1], [0, 2], [0, 3])
    box_n1p = core.box_matching_report('pauli', 2, [0, 1], [0, 2], [0, 3])
    box_n2 = core.box_matching_report(
        'trivial', 4, [0, 1, 2, 4, 8, 15],
        [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11])
    box_n2p = core.box_matching_report(
        'pauli', 4, [0, 1, 2, 4, 8, 15],
        [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11])
    for rep in (box_n1, box_n1p, box_n2, box_n2p):
        assert rep['valid'] and rep['contraction_equals_unit']
    assert box_n2['ordered_pairs'][1][:3] == [1, 6, 7]
    assert [p[3] for p in box_n2p['ordered_pairs']] == [
        1, 1, -1, 1, -1, -1]
    table = core.monomial_target_table(24)
    assert table[8]['n'] == 9
    assert table[8]['box_bound'] == 87382
    assert table[8]['target'] == 94586
    assert table[8]['box_obstructs'] is True
    assert table[11]['box_obstructs'] is False
    assert table[11]['min_obstructs'] is False
    assert [row['n'] for row in table if not row['min_obstructs']] == [12]


def test_one_sided_character_obstruction():
    grid = core.mixing_lemma_grid_check()
    assert grid['equivalence_holds'] is True
    assert grid['invertible_matrix_count'] == 48
    assert grid['pairs_checked'] == 2304
    assert grid['pairs_satisfying_diagonal_condition'] == 32
    n4 = core.character_row_n4_check()
    assert n4['x_c_diagonal'] and n4['x_diag_formula_N_chi']
    assert n4['diag_value_span_rank'] == 2
    assert n4['sylvester_bound_holds']
    n8 = core.build_n8_certificate()
    assert n8['direct_contraction_equals_unit']
    assert n8['x_c_diagonal'] and n8['x_diag_formula_N_chi']
    assert n8['diag_value_span_rank'] == 4
    assert n8['block_sizes'] == [2, 2, 2, 2]
    assert n8['A2_D_i_A3T_equals_Eii']
    assert n8['sylvester_2r_minus_N'] == 0
    assert n8['r_equals_N_over_2']
    for n in range(1, 7):
        assert (4 ** n) // 2 < core.target_value(n)
    assert (4 ** 7) // 2 > core.target_value(7)
    assert (4 ** 8) // 2 > core.target_value(8)


def test_n8_tensor_square_and_boxes():
    n8 = core.build_n8_certificate()
    assert n8['direct_contraction_equals_unit']
    sq = core.tensor_square_support_check()
    assert sq['T_G3_tensor_T_G3_equals_T_G6'] is True
    assert sq['square_support_size'] == 4096
    assert sq['unit4_tensor_unit4_equals_unit16'] is True
    assert sq['lower_bound_n3_from_N8_square'] == 16
    n1 = core.box_matching_report('trivial', 2, [0, 1], [0, 2], [0, 3])
    n2 = core.box_matching_report(
        'trivial', 4, [0, 1, 2, 4, 8, 15],
        [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11])
    assert n1['contraction_equals_unit']
    assert n2['contraction_equals_unit']


def test_single_cut_caps_and_method_caps():
    table = core.single_cut_cap_table(8)
    for row in table:
        assert row['best_single_cut_cap'] == row[
            'crossing_2_2_cut_rank_N2_cap']
        assert row['best_single_cut_cap'] <= row[
            'singleton_triple_cut_rank_N_cap']
        assert row['best_single_cut_cap'] <= row[
            'aligned_2_2_cut_rank_N_cap']
    assert [row['best_single_cut_cap'] for row in table] == [
        3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert core.rmax_from_N(256) == 181 > 163
    assert core.rmax_from_N(4096) == 2896 > 2076
    # n=1 crossing rank over Q for both twists
    for kind in ('trivial', 'pauli'):
        N = 4
        M = [[0] * 16 for _ in range(16)]
        for a in range(N):
            for c in range(N):
                for b in range(N):
                    if c == (a ^ b):
                        M[a * N + c][b * N + c] = core.group_phase(
                            kind, 2, a, b)
        assert core.mat_rank_q(M) == 16
    assert core.geometric_rank_cap_after_contraction('trivial', 4) == 256
    assert core.geometric_rank_cap_after_contraction('pauli', 6) == 3072
    assert core.quadratic_pauli_upper(6) == 2079
    assert core.trivial_d_minus_2(4) == 254
    assert core.koszul_rankone_identity_table()['identity_holds']


def test_m64_multiset_and_open_target_conditions():
    m64 = core.m64_calg_multiset_check()
    assert m64['count'] == 2079
    assert m64['calg_even_bound'] == 2079
    assert m64['t_plus_u_le_65'] is True
    assert m64['sum_inv_t'] == '4223/66'
    assert m64['sum_inv_u'] == '4223/66'
    assert Fraction(4223, 66) < 64
    assert m64['attains_calg_bound'] is True
    checks = sections.build_checks()['checks']
    n4 = checks['target_witness_necessary_conditions'][
        'open_target_n4_trivial']
    assert n4['crossing_feasible'] is True
    assert n4['monomial_box_cap'] == 86 < 163
    assert n4['character_row_cap'] == 128 < 163
    assert n4['diagonal_excess_if_target'] == 70
    n6 = checks['target_witness_necessary_conditions'][
        'open_target_n6_pauli']
    assert n6['pauli_quadratic_cap'] == 2079
    assert n6['pauli_quadratic_margin'] == 3
    assert n6['monomial_box_cap'] == 1366 < 2076
    assert n6['diagonal_excess_if_target'] == 56
    assert n6['character_row_theorem_applicable'] is False
    resolved = checks['target_witness_necessary_conditions'][
        'resolved_targets_n2_n3']
    assert resolved['trivial_n2']['upper'] == 11
    assert resolved['trivial_n3']['upper'] == 45
    assert resolved['trivial_n3']['lower'] == 16


def test_all_declared_checks_pass():
    results = load_results()
    names = results['check_names']
    assert len(names) == results['check_count'] == 11
    for name in names:
        assert results['checks']['checks'][name]['ok'] is True, name
    assert results['failure_count'] == 0
    ledger = results['checks']['checks']['no_go_and_caps_ledger']
    assert ledger['ok'] is True
    assert len(ledger['no_go']) >= 6
    assert len(ledger['positive_findings']) >= 5
    assert len(ledger['open_ledger']) >= 4
    assert len(ledger['residual_risks']) >= 4
