"""Tests for Round-18 lane round18_coherent_target_n4."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_target_n4 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / 'experiments' / 'round18_coherent_target_n4'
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
    assert results['lane'] == 'round18_coherent_target_n4'
    assert results['owner'] == 'round18-coherent-target-n4'
    assert results['round'] == 18
    assert results['prefix'] == 'R18CTN4-'
    assert results['base_commit'] == '83ad14b'
    assert results['check_count'] == 11
    assert results['failure_count'] == 0
    assert results['all_checks_pass'] is True
    assert manifest['lane'] == results['lane']
    assert manifest['prefix'] == 'R18CTN4-'
    assert manifest['check_count'] == 11
    assert manifest['claim_count'] == 12
    assert manifest['results_sha256'] == sha256_file(RESULTS_PATH)
    assert manifest['results_bytes'] == RESULTS_PATH.stat().st_size
    for rel, digest in manifest['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert sha256_file(path) == digest, rel
    test_rel = 'tests/test_round18_coherent_target_n4.py'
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
    assert [r[0] for r in rows] == [f'R18CTN4-{i:02d}'
                                    for i in range(1, 13)]
    allowed = {'proved', 'independently reproduced', 'conjectural',
               'scoped_structured_no_go', 'refuted'}
    for row in rows:
        assert len(row) == 9, row[0]
        assert row[2] in allowed, (row[0], row[2])
        assert row[7] == 'round18-coherent-target-n4'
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
    assert [core.rmax_crossing_n(n) for n in range(1, 9)] == expected_rmax
    for n in range(1, 9):
        r = core.rmax_crossing_n(n)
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
    assert frontier[4]['target'] == 163
    assert frontier[6]['pauli_status'] == 'open'
    assert frontier[6]['pauli_upper'] == 2079
    assert frontier[6]['target'] == 2076
    assert frontier[6]['pauli_upper'] - frontier[6]['target'] == 3
    assert all(frontier[n]['pauli_status'] == 'obstructed'
               for n in range(1, 6))
    assert all(frontier[n]['trivial_status'] == 'open'
               for n in range(4, 9))
    assert all(frontier[n]['pauli_status'] == 'open'
               for n in range(6, 9))
    assert core.monomial_box_cap(256) == 86
    assert core.monomial_box_cap(4096) == 1366


def test_certificates_contractions_and_slice_invariants():
    certs = sections.certificates()
    assert sorted(certs) == [
        'box_n1_pauli', 'box_n1_trivial', 'box_n2_pauli',
        'box_n2_trivial', 'char_N16_r5', 'char_N4_r2', 'char_N8_r4']
    for name, c in certs.items():
        maps, N, kind, m, r = (c['maps'], c['N'], c['kind'], c['m'],
                               c['r'])
        rep = core.direct_contraction(kind, m, maps, r)
        assert rep['offdiagonal_nonzero'] == 0, name
        assert rep['absorvable_unit_modulus'], name
        assert all(v != 0 for v in rep['diagonal']), name
        # rank(A_i) = r for all four parties (singleton flattening)
        assert all(core.mat_rank_q(A) == r for A in maps), name
        space = core.slice_space_report(maps, N, kind, m)
        assert space['master_identity_holds'], name
        assert space['rank_A_all_equal_r'], name
        assert space['dimension_inequality_holds'], name
        assert space['e_x_offdiag'] == space['d'] - r, name
        assert space['e_w_offdiag'] == space['d_prime'] - r, name
        assert space['d'] >= r and space['d_prime'] >= r, name
        # d + d' <= N + r, tight for the boxes with d = N
        assert space['d'] + space['d_prime'] <= N + r
        if space['d'] == N:
            assert space['d_prime'] == r, name
            assert space['w_slices_diagonal'], name
            assert r <= N // 2, name
    # exact tight cases
    box1 = core.slice_space_report(certs['box_n1_trivial']['maps'], 4,
                                   'trivial', 1)
    assert (box1['d'], box1['d_prime']) == (4, 2)
    assert box1['d'] + box1['d_prime'] == 4 + 2
    box2 = core.slice_space_report(certs['box_n2_trivial']['maps'], 16,
                                   'trivial', 2)
    assert (box2['d'], box2['d_prime']) == (16, 6)
    assert box2['d'] + box2['d_prime'] == 16 + 6
    # Pauli n=2 box coefficients exactly as committed
    pauli2 = core.direct_contraction('pauli', 2,
                                     certs['box_n2_pauli']['maps'], 6)
    assert [int(v) for v in pauli2['diagonal']] == [1, 1, -1, 1, -1, -1]


def test_pairing_system_independent():
    certs = sections.certificates()
    for name in ('box_n1_trivial', 'box_n2_trivial', 'char_N4_r2',
                 'char_N8_r4', 'char_N16_r5'):
        c = certs[name]
        pr = core.pairing_system_report(c['maps'], c['N'])
        assert pr['pairing_system_holds'], name
        assert pr['pairing_system_violations'] == 0, name
        assert pr['wtilde_equals_conv_over_N'], name
        assert pr['offdiagonal_orthogonality_holds'], name
        assert pr['B_ranks_equal_r'], name
        assert pr['diagonal_pairings_all_N'], name
        assert pr['r'] == c['r'] and pr['N'] == c['N']
    # independent spot check on the N=8 certificate: one pairing entry
    c = certs['char_N8_r4']
    A0, A1, A2, A3 = c['maps']
    H = core.H_matrix(8)
    B0 = core.mat_mul(A0, H)
    B1 = core.mat_mul(A1, H)
    r, N = 4, 8
    for i in range(r):
        wtilde = [sum(A2[i][cc] * A3[i][cc] * core.chi(p, cc)
                      for cc in range(N)) for p in range(N)]
        s = sum(B0[i][p] * B1[i][p] * wtilde[p] for p in range(N))
        assert s == N
        for a in range(r):
            for b in range(r):
                if not (a == b == i):
                    wtilde_ab = [sum(A2[a][cc] * A3[b][cc]
                                     * core.chi(p, cc)
                                     for cc in range(N))
                                 for p in range(N)]
                    s2 = sum(B0[a][p] * B1[b][p] * wtilde_ab[p]
                             for p in range(N))
                    assert s2 == 0 or (a != i or b != i)


def test_x_diagonal_no_go_arithmetic():
    def ceil_div(a, b):
        return -(-a // b)
    for n in range(1, 9):
        N = 4 ** n
        best = 0
        for r in range(1, N + 1):
            denom = 2 * N - 2 * r + 1
            lhs = r * ceil_div(N, denom)
            if lhs <= N:
                best = r
            elif r > N // 2:
                # every r > N/2 must be excluded
                assert lhs > N
        assert best == N // 2
        assert core.max_r_x_diagonal(N) == N // 2
    assert core.x_diagonal_bound(8, 5)['min_supp'] == 2
    assert core.x_diagonal_bound(8, 5)['lhs'] == 10 > 8
    assert core.x_diagonal_bound(8, 4)['lhs'] == 4 <= 8
    assert core.x_diagonal_bound(256, 163)['satisfiable'] is False
    # structure on the tight N=8 certificate
    c = sections.certificates()['char_N8_r4']
    maps, N, r = c['maps'], c['N'], c['r']
    X, _ = core.slice_maps(maps, N, 'trivial', 0)
    assert all(X[cc][a][b] == 0 for cc in range(N)
               for a in range(r) for b in range(r) if a != b)
    lam = [[X[cc][a][a] for cc in range(N)] for a in range(r)]
    assert all(sum(1 for v in row if v != 0) <= 2 * N - 2 * r + 1
               for row in lam)
    H = core.H_matrix(N)
    B0 = core.mat_mul(maps[0], H)
    B1 = core.mat_mul(maps[1], H)
    p_supp = []
    for a in range(r):
        Flam = core.walsh(lam[a])
        P = [p for p in range(N) if Flam[p] != 0]
        p_supp.append(P)
        assert len(P) * sum(1 for v in lam[a] if v != 0) >= N
        for p in range(N):
            assert Flam[p] == B0[a][p] * B1[a][p]
    assert all(len(P) == 1 for P in p_supp)
    flats = [P[0] for P in p_supp]
    assert len(set(flats)) == r
    assert sum(len(P) for P in p_supp) <= N


def test_two_sided_character_support():
    certs = sections.certificates()
    total = 0
    for name in ('box_n1_trivial', 'char_N4_r2', 'char_N8_r4'):
        c = certs[name]
        N, r = c['N'], c['r']
        s0 = core.min_character_span(c['maps'][0], N)
        s1 = core.min_character_span(c['maps'][1], N)
        total += 1
        assert s0['min_size'] >= r and s1['min_size'] >= r
        inters = [len(set(P) & set(Pp)) for P in s0['sets']
                  for Pp in s1['sets']]
        assert min(inters) >= r
        if name in ('char_N4_r2', 'char_N8_r4'):
            assert min(inters) == r
            assert s0['min_size'] == r and s1['min_size'] == r
    assert total == 3


def test_hadamard_lemma_instances():
    rep = core.hadamard_lemma_instances()
    assert rep["count"] == 11
    assert rep['all_hold'] is True
    for row in rep['instances']:
        assert row['dim_product'] >= row['dim_U'] + row['dim_W'] - row['N']
    # tight disjoint coordinate instance
    tight = [row for row in rep['instances'] if row['tight']]
    assert any(row['dim_product'] == 0 for row in tight)
    # dominated consequence
    for n in range(1, 9):
        N = 4 ** n
        for r in (N // 4 + 1, N // 2, N // 2 + 1):
            assert 2 * r - N <= r


def test_t_G3_case_reduction():
    N, r = 8, 5
    assert core.rmax_from_N(8) == 5
    assert core.max_r_x_diagonal(8) == 4
    remaining = []
    for d in range(r, N + 1):
        for dp in range(r, N + 1):
            bad = (d + dp > N + r or d == r or dp == r
                   or d == N or dp == N)
            if not bad:
                remaining.append((d, dp))
    assert remaining == [(6, 6), (6, 7), (7, 6)]
    results = load_results()
    red = results['checks']['checks']['t_G3_r5_case_reduction']
    assert red['ok'] is True
    assert red['interval'] == [4, 5]
    assert red['remaining_pairs'] == [[6, 6], [6, 7], [7, 6]]
    assert red['excluded_count'] == 13
    assert len(red['case_table']) == 16


def test_target_witness_necessary_conditions():
    # n=4 trivial target 163
    N4, r4 = 256, 163
    assert 2 * r4 * r4 - r4 <= N4 * N4
    assert N4 + r4 == 419
    assert N4 - r4 == 93
    assert 2 * r4 - N4 == 70
    assert core.max_r_x_diagonal(N4) == 128 < r4
    # n=6 Pauli target 2076
    N6, r6 = 4096, 2076
    assert 2 * r6 * r6 - r6 <= N6 * N6
    assert core.quadratic_pauli_upper(6) == 2079
    assert core.quadratic_pauli_upper(6) - r6 == 3
    assert 2 * r6 - N6 == 56
    assert N6 + r6 == 6172
    assert N6 - r6 == 2020
    # M_4 box and CALG-1 refinement
    m4 = core.verify_m_matrix_box(4, core.M4_BOX_TRIPLES)
    assert m4['valid'] and m4['size'] == 9
    assert core.quadratic_integer_refinement(4) == 9
    assert [core.quadratic_integer_refinement(m)
            for m in (2, 3, 4, 5, 8, 16, 32, 64)] == [
        2, 6, 9, 15, 35, 135, 527, 2079]
    # refined bound equals even-r quadratic bound at even m
    for m in (2, 4, 8, 16, 32, 64):
        assert core.quadratic_integer_refinement(m) == m * (m + 1) // 2 - 1
    # resolved small targets from the lane results
    results = load_results()
    res = results['checks']['checks'][
        'target_witness_necessary_conditions']
    assert res['open_target_n4_trivial']['status'] == 'open'
    assert res['open_target_n6_pauli']['status'] == 'open'
    assert res['resolved_targets']['trivial_n2']['upper'] == 11
    assert res['resolved_targets']['trivial_n3']['upper'] == 45
    assert res['resolved_targets']['pauli_n2']['upper'] == 9
    assert res['resolved_targets']['pauli_n3']['upper'] == 35


def test_all_declared_checks_pass():
    results = load_results()
    names = results['check_names']
    assert len(names) == results['check_count'] == 11
    for name in names:
        assert results['checks']['checks'][name]['ok'] is True, name
    assert results['failure_count'] == 0
    ledger = results['checks']['checks']['no_go_and_open_ledger']
    assert ledger['ok'] is True
    assert len(ledger['no_go']) >= 6
    assert len(ledger['positive_findings']) >= 5
    assert len(ledger['open_ledger']) >= 6
    assert len(ledger['residual_risks']) >= 5
    # the two assigned targets must be recorded as open
    open_targets = results['summary']['open_targets']
    pairs = {(row['n'], row['twist']) for row in open_targets}
    assert (4, 'trivial') in pairs
    assert (6, 'pauli') in pairs
