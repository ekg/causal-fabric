"""Tests for the Round-18 lane ``round18_coherent_bounds5``.

Lane-local tests only: schema of results.json/claims.tsv/manifest.json, exact
arithmetic hygiene, manifest SHA-256 verification and independent exact
recomputation of the headline numbers.
"""

import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LANE = 'round18_coherent_bounds5'
LANE_DIR = ROOT / 'experiments' / LANE

FORBIDDEN_IMPORT = re.compile(
    r'^\s*(?:import|from)\s+(numpy|scipy|sympy|random|time|datetime|math|'
    r'experiments\.round18_(?!coherent_bounds5))',
    re.MULTILINE)


@pytest.fixture(scope='module')
def results():
    return json.loads((LANE_DIR / 'data' / 'results.json').read_text())


@pytest.fixture(scope='module')
def manifest():
    return json.loads((LANE_DIR / 'manifest.json').read_text())


def test_lane_files_present():
    for name in ('__init__.py', 'core.py', 'sections.py', 'run_all.py',
                 'notes.md', 'claims.tsv', 'manifest.json',
                 'data/results.json'):
        assert (LANE_DIR / name).exists(), name


def test_manifest_hashes(results, manifest):
    raw = (LANE_DIR / 'data' / 'results.json').read_bytes()
    assert manifest['results_sha256'] == hashlib.sha256(raw).hexdigest()
    assert manifest['results_bytes'] == len(raw)
    for rel, digest in manifest['source_sha256'].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    assert str(LANE_DIR.relative_to(ROOT) / 'core.py') in manifest[
        'source_sha256']


def test_results_schema(results):
    assert results['lane'] == LANE
    assert results['round'] == 18
    assert results['prefix'] == 'R18CB5-'
    assert results['all_checks_pass'] is True
    assert results['failure_count'] == 0
    assert results['check_count'] == len(results['check_names'])
    assert results['check_count'] >= 12
    for name in results['check_names']:
        assert results['checks']['checks'][name]['ok'] is True, name


def test_claims_tsv_schema():
    lines = (LANE_DIR / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == ['id', 'claim', 'status', 'evidence', 'source',
                      'assumptions', 'strongest_objection', 'owner', 'round']
    rows = [l.split('\t') for l in lines[1:] if l.strip()]
    assert len(rows) == 11
    for i, row in enumerate(rows, start=1):
        assert len(row) == len(header), row[0]
        assert row[0] == 'R18CB5-%02d' % i
        assert row[2] in ('proved', 'independently_reproduced', 'open',
                          'conjectural', 'refuted',
                          'scoped_structured_no_go')
        assert row[7] == 'round18-coherent-bounds5'
        assert row[8] == '18'
        assert row[1].strip() and row[3].strip()


def test_no_forbidden_imports_and_no_floats():
    for name in ('__init__.py', 'core.py', 'sections.py', 'run_all.py'):
        text = (LANE_DIR / name).read_text()
        assert not FORBIDDEN_IMPORT.search(text), name
    obj = json.loads((LANE_DIR / 'data' / 'results.json').read_text())

    def walk(node, path=''):
        if isinstance(node, float):
            raise AssertionError('float value at ' + path)
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, path + '/' + str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, path + '/%d' % i)

    walk(obj)


def test_targets_and_endpoints():
    def target(n):
        r = 1
        while 16 ** n * r ** 3 <= 729 ** n:
            r += 1
        return r
    assert [target(n) for n in range(1, 9)] == [4, 13, 46, 163, 582, 2076,
                                                 7415, 26483]
    c3 = Fraction(729, 16)
    assert Fraction(27) < c3 < Fraction(64)
    assert c3 > 16
    assert Fraction(12) ** 3 < c3 ** 2 < Fraction(13) ** 3


def test_crossing_caps_and_frontier():
    res = json.loads((LANE_DIR / 'data' / 'results.json').read_text())
    caps = res['checks']['checks']['crossing_and_frontier_intervals'][
        'crossing_caps_n1_to_n8']
    assert caps == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    for n, r in enumerate(caps, start=1):
        N = 4 ** n
        assert 2 * r * r - r <= N * N
        assert 2 * (r + 1) ** 2 - (r + 1) > N * N
    rows = {row['n']: row for row in
            res['checks']['checks']['crossing_and_frontier_intervals'][
                'frontier_rows']}
    assert (rows[2]['trivial_lower'], rows[2]['trivial_upper']) == (6, 11)
    assert (rows[2]['pauli_lower'], rows[2]['pauli_upper']) == (6, 9)
    assert (rows[3]['trivial_lower'], rows[3]['trivial_upper']) == (16, 45)
    assert (rows[6]['pauli_lower'], rows[6]['pauli_upper']) == (216, 2079)
    assert rows[4]['trivial_status'] == 'open'
    assert rows[6]['pauli_status'] == 'open'
    assert rows[7]['pauli_status'] == 'open'


def _rank_q(rows):
    M = [[Fraction(x) for x in row] for row in rows]
    nrows, ncols = len(M), len(M[0])
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(nrows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


def test_independent_m4_r5_certificate():
    """Independently rebuild the m=4, r=5 pair-class certificate and contract."""
    N, r = 16, 5
    p_list = [15, 7, 11, 13, 14]
    deltas = [15, 8, 4, 2, 1]
    # M[i][j] = p_i . delta_j over F_2 must be I + J
    for i in range(r):
        for j in range(r):
            assert bin(p_list[i] & deltas[j]).count('1') % 2 == (
                0 if i == j else 1)
    # disjoint pairs by deterministic greedy
    used = set()
    pairs = []
    for d in deltas:
        for u in range(N):
            v = u ^ d
            if u in used or v in used:
                continue
            pairs.append((u, v))
            used.update((u, v))
            break
    assert len(pairs) == r and len(used) == 2 * r
    A0 = [[Fraction(_chi(p, a)) for a in range(N)] for p in p_list]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for j, (u, v) in enumerate(pairs):
        lam = Fraction(1, 2 * N * _chi(p_list[j], u))
        A2[j][u] = lam
        A2[j][v] = lam
        A3[j][u] = Fraction(1)
        A3[j][v] = Fraction(1)
    maps = [A0, A1, A2, A3]
    assert all(_rank_q(A) == r for A in maps)
    # compressed slice identity: sum_c (x_c)_{ij} w_c = delta_ij E_ii
    for i in range(r):
        for j in range(r):
            acc = [[Fraction(0)] * r for _ in range(r)]
            for c in range(N):
                xij = Fraction(0)
                for a in range(N):
                    b = a ^ c
                    xij += A0[i][a] * A1[j][b]
                w = [[A2[k][c] * A3[l][c] for l in range(r)]
                     for k in range(r)]
                for k in range(r):
                    for l in range(r):
                        if w[k][l] != 0:
                            acc[k][l] += xij * w[k][l]
            want = [[Fraction(1) if (k == i and l == i and i == j)
                     else Fraction(0) for l in range(r)] for k in range(r)]
            assert acc == want, (i, j)


def test_independent_n2_box_both_twists():
    """Independent exact contraction of the n=2 box for both twists."""
    N, r = 16, 6
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 14, 13, 12]
    C = {0, 3, 5, 7, 10, 11}
    match = [a ^ b for a, b in zip(A, B)]
    assert sorted(set(match)) == sorted(C)
    for i in range(r):
        for j in range(r):
            if i != j:
                assert (A[i] ^ B[j]) not in C
    for twist in ('trivial', 'pauli'):
        def omega(a, b):
            if twist == 'trivial':
                return 1
            return -1 if bin((a >> 2) & (b & 3)).count('1') % 2 else 1
        A0 = [[Fraction(1) if a == A[i] else Fraction(0)
               for a in range(N)] for i in range(r)]
        A1 = [[Fraction(1) if b == B[j] else Fraction(0)
               for b in range(N)] for j in range(r)]
        A2 = [[Fraction(1) if c == match[k] else Fraction(0)
               for c in range(N)] for k in range(r)]
        A3 = [[Fraction(1, omega(A[l], B[l])) if c == match[l]
               else Fraction(0) for c in range(N)] for l in range(r)]
        out = {}
        for i in range(r):
            for j in range(r):
                for k in range(r):
                    for l in range(r):
                        s = Fraction(0)
                        for a in range(N):
                            if A0[i][a] == 0:
                                continue
                            for b in range(N):
                                if A1[j][b] == 0:
                                    continue
                                c = a ^ b
                                if A2[k][c] != 0 and A3[l][c] != 0:
                                    s += (omega(a, b) * A0[i][a] * A1[j][b]
                                          * A2[k][c] * A3[l][c])
                        if s != 0:
                            out[(i, j, k, l)] = s
        unit = {(j, j, j, j): Fraction(1) for j in range(r)}
        assert out == unit, twist
        assert all(_rank_q(M) == r for M in (A0, A1, A2, A3))


def test_manifest_claim_count(manifest):
    lines = (LANE_DIR / 'claims.tsv').read_text().splitlines()
    rows = [l for l in lines[1:] if l.strip()]
    assert manifest['claim_count'] == len(rows)
    assert manifest['check_count'] >= 12
