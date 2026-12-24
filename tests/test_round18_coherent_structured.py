"""Tests for Round-18 lane round18_coherent_structured."""

from __future__ import annotations

import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_structured import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_structured'
RESULTS_PATH = LANE / 'data' / 'results.json'
RESULTS_TEXT = RESULTS_PATH.read_text(encoding='utf-8')
RESULTS = json.loads(RESULTS_TEXT)
MANIFEST = json.loads((LANE / 'manifest.json').read_text(encoding='utf-8'))
TEST_FILE = ROOT / 'tests' / 'test_round18_coherent_structured.py'


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# Independent exact helpers
# ---------------------------------------------------------------------------

def _rank(M):
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows, cols = len(A), len(A[0])
    rank = 0
    for c in range(cols):
        piv = None
        for r in range(rank, rows):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][c]
        row = A[rank]
        for j in range(c, cols):
            row[j] /= pv
        for r in range(rows):
            if r != rank and A[r][c] != 0:
                fac = A[r][c]
                row2 = A[r]
                for j in range(c, cols):
                    row2[j] -= fac * row[j]
        rank += 1
        if rank == rows:
            break
    return rank


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


def _phase(kind, m, a, b):
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        out = 1
        for j in range(m // 2):
            sh = 2 * (m // 2 - 1 - j)
            aa = (a >> sh) & 3
            bb = (b >> sh) & 3
            out *= -1 if (((aa >> 1) & 1) & (bb & 1)) else 1
        return out
    raise ValueError(kind)


def _target(n):
    A = 16 ** n
    B = 729 ** n
    lo, hi = 1, 1
    while A * hi ** 3 <= B:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if A * mid ** 3 > B:
            hi = mid
        else:
            lo = mid + 1
    return lo


def _rmax(n):
    N2 = 16 ** n
    r = 0
    while 2 * (r + 1) ** 2 - (r + 1) <= N2:
        r += 1
    return r


def _parse_maps(frac_maps):
    return [[[Fraction(x) for x in row] for row in M] for M in frac_maps]


def _independent_contract_maps(N, kind, maps):
    """Independent direct full-support contraction check of <r>_4."""
    r = len(maps[0])
    m = N.bit_length() - 1
    got = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            coef = _phase(kind, m, a, b)
            coords = (a, b, c, c)
            nz = []
            for party in range(4):
                M = maps[party]
                nz.append([(i, M[i][coords[party]])
                           for i in range(r) if M[i][coords[party]] != 0])
            for i0, v0 in nz[0]:
                for i1, v1 in nz[1]:
                    for i2, v2 in nz[2]:
                        for i3, v3 in nz[3]:
                            key = (i0, i1, i2, i3)
                            got[key] = got.get(key, Fraction(0)) + (
                                Fraction(coef) * v0 * v1 * v2 * v3)
    target = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {k: v for k, v in got.items() if v != 0} == target


# ---------------------------------------------------------------------------
# Schema, provenance, hygiene
# ---------------------------------------------------------------------------

def test_schema_prefix_and_counts():
    assert RESULTS['lane'] == 'round18_coherent_structured'
    assert RESULTS['owner'] == 'round18-coherent-structured'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CSTR-'
    assert RESULTS['base_commit'] == sections.BASE_COMMIT
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_count'] == 9
    assert len(RESULTS['check_names']) == 9
    assert len(RESULTS['checks']['check_names']) == 9


def test_startup_provenance_and_hashes():
    src = RESULTS['checks']['checks']['sources_and_startup_provenance']
    assert src['ok'] is True
    assert src['startup_web_search']['web_search_response_ids'] == [
        'my0zsz06n78jyf', 'my0zt3uwuviohr']
    assert src['startup_web_search']['fetch_content_response_ids'] == [
        'my0zzhzt8orp32']
    ids = {s['id'] for s in src['sources']}
    assert {'CVZ_JAMS2023', 'KMZ_DA2023', 'KLEINBERG2016',
            'R18_SIBLINGS_COMMITTED_TEXT'}.issubset(ids)
    for key, val in src['quotes_sha256'].items():
        assert val == hashlib.sha256(
            sections.QUOTES[key].encode('utf-8')).hexdigest()


def test_manifest_hashes_and_deterministic_rebuild():
    assert MANIFEST['lane'] == 'round18_coherent_structured'
    assert MANIFEST['prefix'] == 'R18CSTR-'
    assert MANIFEST['check_count'] == 9
    assert MANIFEST['claim_count'] == 14
    raw = RESULTS_PATH.read_bytes()
    assert MANIFEST['results_bytes'] == len(raw)
    assert MANIFEST['results_sha256'] == hashlib.sha256(raw).hexdigest()
    for rel, digest in MANIFEST['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert digest == hashlib.sha256(path.read_bytes()).hexdigest(), rel
    assert 'tests/test_round18_coherent_structured.py' in MANIFEST[
        'source_sha256']
    rebuilt = run_all.build_results()
    assert json.dumps(rebuilt, sort_keys=True, indent=2,
                      ensure_ascii=True) + '\n' == RESULTS_TEXT


def test_claims_schema_and_hygiene():
    lines = (LANE / 'claims.tsv').read_text(encoding='utf-8').splitlines()
    header = lines[0].split('\t')
    assert header == ['id', 'claim', 'status', 'evidence', 'source',
                      'assumptions', 'strongest_objection', 'owner', 'round']
    rows = [line.split('\t') for line in lines[1:] if line.strip()]
    assert len(rows) == 14
    allowed = {'proved', 'independently reproduced', 'conjectural', 'refuted'}
    for idx, row in enumerate(rows, start=1):
        assert len(row) == 9
        assert row[0] == f'R18CSTR-{idx:02d}'
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-structured'
        assert row[8] == '18'
        assert all(cell.strip() for cell in row)
    # hygiene: no floats / Fraction( text in results.json
    assert not _has_float(RESULTS)
    assert 'Fraction(' not in RESULTS_TEXT
    forbidden = re.compile(
        r'^\s*(import|from)\s+(numpy|scipy|random|time|datetime|pandas|'
        r'sklearn|torch|sympy)\b', re.MULTILINE)
    sibling_import = re.compile(
        r'^\s*(import|from)\s+experiments\.round(17|18)_(?!coherent_structured)',
        re.MULTILINE)
    for name in ('__init__.py', 'core.py', 'sections.py', 'run_all.py'):
        text = (LANE / name).read_text(encoding='utf-8')
        assert not forbidden.search(text), name
        assert not sibling_import.search(text), name


# ---------------------------------------------------------------------------
# Target/frontier arithmetic independent reconstruction
# ---------------------------------------------------------------------------

def test_target_frontier_tables_independent():
    check = RESULTS['checks']['checks']['target_frontier_and_bounds']
    assert check['ok'] is True
    assert [row['target'] for row in check['targets']] == [
        _target(n) for n in range(1, 9)] == [
            4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert check['rmax_crossing'] == [_rmax(n) for n in range(1, 9)] == [
        3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert check['pauli_quadratic_upper'] == [
        2, 9, 35, 135, 527, 2079, 8255, 32895]
    assert check['lower_bounds']['trivial'] == [
        2, 6, 16, 36, 96, 256, 576, 1536]
    assert check['lower_bounds']['pauli'] == [
        2, 6, 12, 36, 72, 216, 432, 1296]
    assert check['c_checks']['c_gt_2'] is True
    assert check['c_checks']['c_gt_3'] is True
    for row in check['frontier_rows']:
        n = row['n']
        assert row['N'] == 4 ** n
        assert row['target'] == _target(n)
        assert row['diag_class_upper'] == 4 ** n // 2
        assert row['sqrtN_structured_upper'] == 2 ** n
        assert row['target_obstructed_by_sqrtN_families'] is True
        if n <= 6:
            assert row['target_obstructed_by_diag_class'] is True
        else:
            assert row['target_obstructed_by_diag_class'] is False


def test_structured_obstruction_all_n_arithmetic():
    led = RESULTS['checks']['checks']['target_frontier_and_bounds'][
        'obstruction_ledger']
    assert led['all_n_sqrtN_no_go']['c_gt_2_exact'] is True
    assert led['all_n_pair_class_char_no_go']['c_gt_3_exact'] is True
    rows = led['rows']
    assert len(rows) == 8
    for row in rows:
        n = row['n']
        assert row['sqrtN'] == 2 ** n
        assert row['pair_class_char_upper'] == min((2 * n + 1),
                                                   2 ** (2 * n - 1))
        assert row['sqrtN_lt_target'] is True
        assert row['pair_class_char_lt_target'] is True


# ---------------------------------------------------------------------------
# CSTR theorem certificates independent reconstruction
# ---------------------------------------------------------------------------

def test_cstr_fourier_rank_and_signature_certificates():
    check = RESULTS['checks']['checks']['structured_fourier_block_theorems']
    assert check['ok'] is True
    # verify one coset rank certificate independently
    for c in check['coset_rank_checks']:
        assert c['direct_sum'] is True
        assert c['H_closed'] and c['Q_closed']
        r = c['Q_size']
        assert c['min_target_rank'] == r
        assert c['max_fourier_T_rank'] == 1
        assert c['rank_inequality_holds'] is True
        assert c['requirement_r_le_H'] == (r <= c['H_size'])
    # explicit N=4 tight and N=16 non-tight rows
    sizes = [(c['N'], c['H_size'], c['Q_size']) for c in
             check['coset_rank_checks']]
    assert sizes == [(4, 2, 2), (16, 2, 8), (16, 4, 4)]
    # signature block certificates independently reconstruct block sizes
    for s in check['subgroup_signature_checks']:
        assert s['ok'] is True
        assert s['subgroup_closed'] is True
        assert s['all_blocks_expected_size'] is True
        assert s['signature_matrix_full_rank'] is True
    # N=8 character set is not an affine subspace
    assert check['n8_character_set_affine_check'][
        'is_affine_subspace'] is False
    # independent N=4 subgroup signature check for K={0,3}
    N = 4
    K = [0, 3]
    groups = {}
    for p in range(N):
        sig = tuple(_chi(p, k) for k in K)
        groups.setdefault(sig, []).append(p)
    assert len(groups) == 2
    assert sorted(len(v) for v in groups.values()) == [2, 2]
    # N=16 tight construction implementation values
    table = check['sqrt_bound_table_n1_to_n8']
    assert [row['sqrt_N'] for row in table] == [2, 4, 8, 16, 32, 64, 128, 256]
    assert all(row['sqrt_lt_target'] for row in table)


def test_tight_constructions_independent_contraction():
    tight = RESULTS['checks']['checks']['structured_tight_constructions']
    assert tight['ok'] is True
    assert all(tight['per_family_ok'].values())
    specs = [
        ('coset_n4', 4, 2, 'trivial'),
        ('coset_n16', 16, 4, 'trivial'),
        ('singleton_subgroup_n4', 4, 2, 'trivial'),
        ('singleton_subgroup_n16', 16, 4, 'trivial'),
        ('affine_character_n4', 4, 2, 'trivial'),
        ('affine_character_n16', 16, 4, 'trivial'),
    ]
    for key, N, r, kind in specs:
        rep = tight[key]
        assert rep['N'] == N and rep['r'] == r
        maps = _parse_maps(rep['maps_fraction_strings'])
        assert len(maps) == 4
        assert all(len(M) == r and len(M[0]) == N for M in maps)
        assert all(_rank(M) == r for M in maps)
        assert _independent_contract_maps(N, kind, maps) is True
    # subgroup / affine flags
    assert tight['singleton_subgroup_n4']['labels_form_subgroup'] is True
    assert tight['singleton_subgroup_n16']['labels_form_subgroup'] is True
    assert tight['singleton_subgroup_n16']['singleton_support'] is True
    assert tight['affine_character_n4']['affine_check'][
        'is_affine_subspace'] is True
    assert tight['affine_character_n16']['affine_check'][
        'is_affine_subspace'] is True
    # coset N=16 classes are four cosets of H={0,1,4,5}
    H = {0, 1, 4, 5}
    classes = tight['coset_n16']['classes']
    assert len(classes) == 4
    for C in classes:
        assert len(C) == 4
        rep0 = C[0]
        assert {rep0 ^ h for h in H} == set(C)


# ---------------------------------------------------------------------------
# Reproduced boxes, character certificates and gap ledger
# ---------------------------------------------------------------------------

def test_reproduced_certificates_and_gap_ledger():
    cc = RESULTS['checks']['checks'][
        'class_structured_and_reproduced_certificates']
    assert cc['ok'] is True
    for key in ('n1_trivial', 'n1_pauli', 'n2_trivial', 'n2_pauli'):
        box = cc['box_certificates'][key]
        assert box['good'] is True
        assert box['contraction_matches'] and box['direct_matches']
        assert all(rank == box['r'] for rank in box['map_ranks'])
    assert cc['box_certificates']['n2_trivial']['r'] == 6
    assert cc['box_certificates']['n2_pauli']['r'] == 6
    c8 = cc['n8_character_certificate']
    assert c8['condition_ok'] and c8['contraction_matches']
    assert c8['r'] == 4 and c8['ps'] == [3, 5, 6, 7]
    c16 = cc['n16_pair_class_character_certificate']
    assert c16['condition_ok'] and c16['contraction_matches']
    assert c16['r'] == 5 and c16['ps'] == [0, 1, 2, 4, 8]
    pair_table = cc['pair_class_character_bound_table_m1_to_m8']
    assert [row['pair_class_char_bound'] for row in pair_table] == [
        1, 2, 4, 5, 6, 7, 8, 9]
    # N=8 r=4 certificate lambda values match independent formula
    lams8 = {int(k): Fraction(v) for k, v in c8['lambdas'].items()}
    assert lams8[0] == Fraction(1, 16)
    assert lams8[4] == Fraction(1, 16)
    assert lams8[1] == Fraction(-1, 16)
    assert lams8[3] == Fraction(-1, 16)
    # gap ledger
    gap = RESULTS['checks']['checks']['coherent_monomial_gap_ledger']
    assert gap['ok'] is True
    assert gap['n2_box_lower6_recertified'] is True
    rows = {row['N']: row for row in gap['gap_rows_N4_N8_N16']}
    assert rows[4]['monomial_box_exact_known'] == 2
    assert rows[4]['gap_status'].startswith('no gap')
    assert rows[8]['monomial_box_exact_known'] == 2
    assert rows[8]['coherent_lower_known'] == 4
    assert 'gap' in rows[8]['gap_status']
    assert rows[16]['monomial_box_lower'] == 6
    assert rows[16]['monomial_box_upper'] == 8
    assert rows[16]['coherent_upper_structured_diag'] == 8
    assert rows[16]['coherent_upper_structured_sqrtN'] == 4
    # monomial bound table
    mb = gap['monomial_bound_table_n1_to_n8']
    for row in mb:
        assert row['monomial_bound_floor'] == (4 ** row['n']) // 2
        assert row['target'] == _target(row['n'])


def test_witness_no_go_and_open_ledger():
    witness = RESULTS['checks']['checks']['witness_search_no_go_ledger']
    assert witness['ok'] is True
    fams = {f['family']: f for f in
            witness['family_search_summary_at_N16']}
    assert fams['coset_structured_diagonal']['upper_at_N16'] == 4
    assert fams['singleton_output_subgroup']['upper_at_N16'] == 4
    assert fams['affine_character_diagonal']['upper_at_N16'] == 4
    assert fams['pair_class_character']['upper_at_N16'] == 5
    assert fams['diagonal_output_class_structured']['upper_at_N16'] == 8
    assert fams['general_restriction']['upper_at_N16'] == 11
    assert all(not f['constructed_above_6'] for f in fams.values())
    assert witness['n3_n4_structured_families']['n3_N64'][
        'sqrtN_tight_construction'] == 8
    assert witness['n3_n4_structured_families']['n4_N256'][
        'sqrtN_tight_construction'] == 16
    assert witness['n3_n4_structured_families']['n3_N64'][
        'improvement'] is False
    assert witness['n3_n4_structured_families']['n4_N256'][
        'improvement'] is False
    ledger = RESULTS['checks']['checks']['no_go_open_ledger']
    assert ledger['ok'] is True
    assert len(ledger['no_go']) >= 6
    assert len(ledger['open_ledger']) >= 5
    assert len(ledger['residual_risks']) >= 4
    assert len(ledger['positive_findings']) >= 3
    caps = RESULTS['checks']['checks']['caps_fields_scope']
    assert caps['ok'] is True
    assert caps['caps']['backtracking_search'] == 'not used'
    assert caps['caps']['black_box_optimization'] == 'not used'
    assert caps['fields']['no_floating_point'] is True
    assert caps['fields']['no_randomness'] is True
    assert caps['fields']['no_sibling_imports'] is True
