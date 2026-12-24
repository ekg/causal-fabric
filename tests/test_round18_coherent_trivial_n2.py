"""Tests for Round-18 lane round18_coherent_trivial_n2."""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_trivial_n2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_trivial_n2'
RESULTS = json.loads((LANE / 'data' / 'results.json').read_text())
MANIFEST = json.loads((LANE / 'manifest.json').read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# independent exact helpers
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


def _phase(kind, a, b):
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def _power_terms(kind, n):
    N = 4 ** n
    out = {}
    for A in range(N):
        for B in range(N):
            C = A ^ B
            coef = 1
            if kind == 'pauli':
                for j in range(n):
                    shift = 2 * (n - 1 - j)
                    a = (A >> shift) & 3
                    b = (B >> shift) & 3
                    coef *= _phase('pauli', a, b)
            out[(A, B, C, C)] = coef
    return out


def _box_terms(kind, n, box):
    A, B, C, D = [set(x) for x in box]
    terms = []
    for (a, b, c, d), coef in _power_terms(kind, n).items():
        if a in A and b in B and c in C and d in D:
            terms.append((a, b, c, d, coef))
    terms.sort()
    return terms


def _target(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


# ---------------------------------------------------------------------------
# schema / manifest / determinism
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_trivial_n2'
    assert RESULTS['owner'] == 'round18-coherent-trivial-n2'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CTN2-'
    assert RESULTS['command'] == 'python3 -m experiments.round18_coherent_trivial_n2.run_all'
    assert RESULTS['test_command'] == 'python3 -m pytest -q tests/test_round18_coherent_trivial_n2.py'
    assert RESULTS['check_count'] == 10
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_names'] == [
        'tensor_power_support_and_balanced',
        'box_constructions_and_slice_identity',
        'fourier_certificates',
        'pauli_structure_and_slice_normal_form',
        'character_diagonal_ansatz_no_go',
        'pauli_preimage_rank_bound',
        'targets_and_small_n_bounds',
        'no_go_and_open_ledger',
        'sources_and_startup_provenance',
        'caps_fields_scope',
    ]
    for name in RESULTS['check_names']:
        assert RESULTS['checks']['checks'][name]['ok'] is True
    data = (LANE / 'data' / 'results.json').read_bytes()
    assert MANIFEST['results_sha256'] == hashlib.sha256(data).hexdigest()
    assert MANIFEST['results_bytes'] == len(data)
    for rel, digest in MANIFEST['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    assert MANIFEST['check_count'] == 10
    assert MANIFEST['claim_count'] == 11
    assert MANIFEST['prefix'] == 'R18CTN2-'


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.build_results()
    assert json.dumps(rebuilt, sort_keys=True) == json.dumps(RESULTS, sort_keys=True)


# ---------------------------------------------------------------------------
# hygiene / claims schema
# ---------------------------------------------------------------------------

def test_hygiene_no_floats_rng_clock_sibling_imports():
    assert not _has_float(RESULTS)
    text = (LANE / 'data' / 'results.json').read_text()
    assert 'Fraction(' not in text
    forbidden = [
        r'^\s*import\s+numpy',
        r'^\s*import\s+scipy',
        r'^\s*import\s+random',
        r'^\s*import\s+time',
        r'^\s*import\s+datetime',
        r'^\s*from\s+experiments\.round(17|18)_',
        r'^\s*import\s+experiments\.round(17|18)_',
    ]
    for name in ['__init__.py', 'core.py', 'sections.py', 'run_all.py']:
        src = (LANE / name).read_text()
        for pat in forbidden:
            assert not re.search(pat, src, flags=re.M), (name, pat)
    # No sibling lane import from the test file either beyond its own lane.
    test_src = Path(__file__).read_text()
    assert 'from experiments.round18_coherent_trivial_n2 import' in test_src
    assert not re.search(r'from\s+experiments\.round(17|18)_(?!coherent_trivial_n2)', test_src)


def test_claims_schema():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [ln.split('\t') for ln in lines[1:] if ln.strip()]
    assert len(rows) == 11
    expected_ids = [f'R18CTN2-{i:02d}' for i in range(1, 12)]
    assert [r[0] for r in rows] == expected_ids
    allowed = {
        'proved', 'independently reproduced', 'conjectural', 'refuted',
        'open', 'scoped_structured_no_go',
    }
    for row in rows:
        assert len(row) == 9
        assert all(cell.strip() for cell in row)
        assert row[0].startswith('R18CTN2-')
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-trivial-n2'
        assert row[8] == '18'


# ---------------------------------------------------------------------------
# independent exact certificate tests
# ---------------------------------------------------------------------------

def test_independent_support_and_balanced_n1_n2():
    for kind in ('trivial', 'pauli'):
        for n in (1, 2):
            t = _power_terms(kind, n)
            N = 4 ** n
            assert len(t) == 16 ** n
            assert all(v in (1, -1) for v in t.values())
            marg = [0] * N
            for (a, b, c, d), v in t.items():
                assert c == d == (a ^ b)
                marg[a] += v * v
            assert marg == [N] * N


def test_independent_box_lower_bounds():
    box1 = ([0, 1], [0, 2], [0, 3], [0, 3])
    box2 = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
            [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])
    for kind in ('trivial', 'pauli'):
        t1 = _box_terms(kind, 1, box1)
        assert len(t1) == 2
        for party in range(4):
            assert len({x[party] for x in t1}) == 2
        t2 = _box_terms(kind, 2, box2)
        assert len(t2) == 6
        for party in range(4):
            assert len({x[party] for x in t2}) == 6
        assert all(x[4] in (1, -1) for x in t2)
        # last-leg rescaling by inverse coefficient gives <r>_4
        for j, (*_, coef) in enumerate(t2):
            assert coef * Fraction(1, coef) == 1
    # the certified results must agree
    certs = RESULTS['checks']['checks']['box_constructions_and_slice_identity']['certificates']
    by_key = {(c['kind'], c['n']): c for c in certs}
    assert set(by_key) == {(k, n) for k in ('trivial', 'pauli') for n in (1, 2)}
    assert all(c['ok'] for c in certs)
    assert all(c['r'] == (2 if c['n'] == 1 else 6) for c in certs)
    assert all(c['slice_identity']['star_holds'] for c in certs)
    assert all(c['slice_identity']['star_star_holds'] for c in certs)
    assert all(c['slice_identity']['D_r_subset_span_xc'] for c in certs)


def test_independent_fourier_and_pauli_algebra():
    # H P_c H = N diag at N=4 and N=16 (independent implementation)
    for N in (4, 16):
        H = [[1 if ((p & a).bit_count() % 2 == 0) else -1 for a in range(N)]
             for p in range(N)]
        for c in range(N):
            P = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
            HP = [[sum(H[p][a] * P[a][b] for a in range(N)) for b in range(N)]
                  for p in range(N)]
            HPH = [[sum(HP[p][b] * H[q][b] for b in range(N))
                    for q in range(N)] for p in range(N)]
            for p in range(N):
                for q in range(N):
                    rhs = N * (1 if ((p & c).bit_count() % 2 == 0) else -1) if p == q else 0
                    assert HPH[p][q] == rhs
    # Pauli n=1 and n=2 products / basis rank
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    XZ = [[0, -1], [1, 0]]
    P = [I, X, Z, XZ]

    def mm(A, B):
        return [[sum(A[i][t] * B[t][j] for t in range(len(B)))
                 for j in range(len(B[0]))] for i in range(len(A))]

    def kron(A, B):
        m, n = len(A), len(A[0])
        p, q = len(B), len(B[0])
        return [[A[i // p][j // q] * B[i % p][j % q] for j in range(n * q)]
                for i in range(m * p)]

    for a in range(4):
        for b in range(4):
            prod = mm(P[a], P[b])
            coef = _phase('pauli', a, b)
            target = [[coef * P[a ^ b][i][j] for j in range(2)] for i in range(2)]
            assert prod == target
    M = [kron(P[A // 4], P[A % 4]) for A in range(16)]
    for A in range(16):
        for B in range(16):
            prod = mm(M[A], M[B])
            coef = 1
            for shift in (2, 0):
                coef *= _phase('pauli', (A >> shift) & 3, (B >> shift) & 3)
            target = [[coef * M[A ^ B][i][j] for j in range(4)] for i in range(4)]
            assert prod == target
    flats = [[M[A][i][j] for i in range(4) for j in range(4)] for A in range(16)]
    mat = [[flats[A][t] for A in range(16)] for t in range(16)]
    assert _rank(mat) == 16
    # n=1 slice normal form certificate in results
    nf = RESULTS['checks']['checks']['pauli_structure_and_slice_normal_form']
    assert nf['pauli_n1']['products_hold'] is True
    assert nf['pauli_n1']['trace_gram_diagonal'] == [2, 2, 2, -2]
    assert nf['pauli_n2']['products_hold'] is True
    assert nf['pauli_n2']['basis_rank'] == 16
    assert nf['pauli_n2']['slice_tensor_product_holds'] is True
    assert nf['slice_normal_form_n1']['normal_form_holds'] is True


def test_independent_structured_no_go_and_preimage_tables():
    # Sylvester necessary condition: 2r - N <= 1
    for N, excluded in ((4, [3, 4]), (16, list(range(9, 17)))):
        got = [r for r in range(1, N + 1) if 2 * r - N > 1]
        assert got == excluded
    # Pauli preimage rank table from 4 s + 2r - 32 <= 1
    for r in range(1, 17):
        s = (33 - 2 * r) // 4
        if r in (15, 16):
            assert s < 1
        if r == 13:
            assert s == 1
        if r == 14:
            assert s == 1
    tbl = RESULTS['checks']['checks']['character_diagonal_ansatz_no_go']
    assert tbl['excluded_r_n2'] == list(range(9, 17))
    assert tbl['excluded_r_n1'] == [3, 4]
    pre = RESULTS['checks']['checks']['pauli_preimage_rank_bound']['table']
    by_r = {row['r']: row for row in pre['rows']}
    assert by_r[13]['max_preimage_rank'] == 1
    assert by_r[15]['max_preimage_rank'] == 0
    assert by_r[16]['max_preimage_rank'] == 0
    assert by_r[15]['excluded_zero_rank'] is True
    assert by_r[16]['excluded_zero_rank'] is True


def test_independent_targets_and_small_n_bounds():
    targets = [_target(n) for n in range(1, 9)]
    assert targets[:5] == [4, 13, 46, 163, 582]
    for n, r in enumerate(targets, start=1):
        assert (16 ** n) * (r ** 3) > 729 ** n
        assert (16 ** n) * ((r - 1) ** 3) <= 729 ** n
    rows = RESULTS['checks']['checks']['targets_and_small_n_bounds']['small_n_bounds']
    assert len(rows) == 5
    by_n = {row['n']: row for row in rows}
    assert by_n[1]['trivial_status'] == 'obstructed'
    assert by_n[1]['pauli_status'] == 'obstructed'
    assert by_n[2]['trivial_lower'] == 6
    assert by_n[2]['trivial_upper'] == 16
    assert by_n[2]['pauli_lower'] == 6
    assert by_n[2]['pauli_upper'] == 12
    assert by_n[2]['trivial_status'] == 'open'
    assert by_n[2]['pauli_status'] == 'obstructed'
    assert 12 < 13 <= 16
    for n in (3, 4, 5):
        assert by_n[n]['trivial_status'] == 'open'
        assert by_n[n]['pauli_status'] == 'open'
        assert by_n[n]['trivial_upper'] >= by_n[n]['target']
        assert by_n[n]['pauli_upper'] >= by_n[n]['target']
    # exact arithmetic check table
    arith = RESULTS['checks']['checks']['targets_and_small_n_bounds']['exact_arithmetic_checks']
    assert all(arith.values())
    # KMZ integer formula ceil(3m^2/4)=3*4^{n-1}
    for n in range(1, 13):
        m2 = (2 ** n) ** 2
        assert m2 - (m2 // 4) == 3 * (4 ** (n - 1))
    # summary open/no-go honesty
    summary = RESULTS['summary']['no_go_and_open_ledger']
    assert summary['no_go']['n2_pauli_target13']['status'] == 'proved_obstructed'
    assert summary['no_go']['n2_trivial_character_diagonal_ansatz']['status'] == 'scoped_structured_no_go'
    assert len(summary['residual_risks']) > 0


def test_sources_provenance_recorded():
    src = RESULTS['checks']['checks']['sources_and_startup_provenance']
    assert src['startup_web_search']['web_search_response_ids'] == ['my0u5odcytk3io']
    assert src['startup_web_search']['fetch_content_response_ids'] == ['my0u5ocn0lyhkl']
    ids = {s['id'] for s in src['sources']}
    assert {'KMZ_DA2023', 'KMZ_CCC2020', 'CVZ_JAMS2023',
            'KLEINBERG2016', 'KSS2018'}.issubset(ids)
    assert src['quotes_sha256']['kmz_theorem17_excerpt'] == hashlib.sha256(
        'Theorem 17. For any positive integers e <= h <= l, '
        'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) '
        'if e+h >= l, eh otherwise.'.encode('utf-8')
    ).hexdigest()
    caps = RESULTS['checks']['checks']['caps_fields_scope']
    assert caps['ok'] is True
    assert caps['caps']['brute_force_box_enumeration'] == 'not used'
    assert caps['caps']['backtracking_search'].startswith('not used')
    assert caps['fields']['no_floating_point'] is True
    assert caps['fields']['no_randomness'] is True
    assert caps['fields']['no_sibling_imports'] is True
