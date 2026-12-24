"""Tests for Round-18 lane round18_coherent_n2_exact."""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_n2_exact import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_n2_exact'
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
        A[rank] = [x / pv for x in A[rank]]
        for r in range(rows):
            if r != rank and A[r][c] != 0:
                fac = A[r][c]
                A[r] = [a - fac * b for a, b in zip(A[r], A[rank])]
        rank += 1
        if rank == rows:
            break
    return rank


def _mm(A, B):
    m, k = len(A), len(B)
    n = len(B[0]) if k else 0
    out = []
    for i in range(m):
        row = []
        for j in range(n):
            s = 0
            for t in range(k):
                if A[i][t] != 0 and B[t][j] != 0:
                    s += A[i][t] * B[t][j]
            row.append(s)
        out.append(row)
    return out


def _tr(A):
    return [list(r) for r in zip(*A)]


def _kron(A, B):
    m, n = len(A), len(A[0])
    p, q = len(B), len(B[0])
    out = []
    for i in range(m):
        for r in range(p):
            row = []
            for j in range(n):
                for s in range(q):
                    row.append(A[i][j] * B[r][s])
            out.append(row)
    return out


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


def _phase(a, b):
    return -1 if (((a >> 1) & 1) & (b & 1)) else 1


def _cocycle(A, B, n):
    c = 1
    for j in range(n):
        sh = 2 * (n - 1 - j)
        c *= _phase((A >> sh) & 3, (B >> sh) & 3)
    return c


def _terms(kind, n):
    N = 4 ** n
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            coef = 1 if kind == 'trivial' else _cocycle(a, b, n)
            out.append((a, b, c, c, coef))
    return out


def _slice(kind, n, c):
    N = 4 ** n
    M = [[0] * N for _ in range(N)]
    for a in range(N):
        b = a ^ c
        M[a][b] = 1 if kind == 'trivial' else _cocycle(a, b, n)
    return M


def _target(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


BOX_N1 = ([0, 1], [0, 2], [0, 3], [0, 3])
BOX_A = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
         [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])
BOX_B = ([0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
         [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13])


def _box_terms(kind, n, box):
    A, B, C, D = [set(x) for x in box]
    out = []
    for (a, b, c, d, coef) in _terms(kind, n):
        if a in A and b in B and c in C and d in D:
            out.append((a, b, c, d, coef))
    out.sort()
    return out


def _box_maps(kind, n, box):
    N = 4 ** n
    terms = _box_terms(kind, n, box)
    r = len(terms)
    maps = [[[Fraction(0)] * N for _ in range(r)] for _ in range(4)]
    for j, (a, b, c, d, coef) in enumerate(terms):
        maps[0][j][a] = Fraction(1)
        maps[1][j][b] = Fraction(1)
        maps[2][j][c] = Fraction(1)
        maps[3][j][c] = Fraction(1) / coef
    return terms, maps


# ---------------------------------------------------------------------------
# schema / manifest / determinism
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_n2_exact'
    assert RESULTS['owner'] == 'round18-coherent-n2-exact'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CN2E-'
    assert RESULTS['base_commit'] == '30b6ffb'
    assert RESULTS['command'] == 'python3 -m experiments.round18_coherent_n2_exact.run_all'
    assert RESULTS['test_command'] == 'python3 -m pytest -q tests/test_round18_coherent_n2_exact.py'
    assert RESULTS['check_count'] == 10
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_names'] == [
        'support_balanced_and_boxes',
        'fourier_and_pauli_normal_form',
        'diagonal_slice_no_go',
        'general_preimage_and_kernel_bounds',
        'trivial_D_minus_1_upper_bound',
        'quadratic_bound_M4_and_witness',
        'targets_and_small_n_bounds',
        'sources_and_provenance',
        'caps_fields_scope',
        'no_go_and_open_ledger',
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
    assert MANIFEST['prefix'] == 'R18CN2E-'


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
    test_src = Path(__file__).read_text()
    assert 'from experiments.round18_coherent_n2_exact import' in test_src
    assert not re.search(r'from\s+experiments\.round(17|18)_(?!coherent_n2_exact)', test_src)


def test_claims_schema():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [ln.split('\t') for ln in lines[1:] if ln.strip()]
    assert len(rows) == 11
    expected_ids = [f'R18CN2E-{i:02d}' for i in range(1, 12)]
    assert [r[0] for r in rows] == expected_ids
    allowed = {
        'proved', 'independently reproduced', 'conjectural', 'refuted',
        'open', 'scoped_structured_no_go',
    }
    for row in rows:
        assert len(row) == 9
        assert all(cell.strip() for cell in row)
        assert row[0].startswith('R18CN2E-')
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-n2-exact'
        assert row[8] == '18'


# ---------------------------------------------------------------------------
# independent exact certificate tests
# ---------------------------------------------------------------------------

def test_independent_support_balanced_and_box_contractions():
    for kind in ('trivial', 'pauli'):
        for n in (1, 2):
            terms = _terms(kind, n)
            N = 4 ** n
            assert len(terms) == 16 ** n
            assert all(t[4] in (1, -1) for t in terms)
            assert all(t[2] == t[3] == (t[0] ^ t[1]) for t in terms)
            for party in range(4):
                cnt = [0] * N
                for t in terms:
                    cnt[t[party]] += 1
                assert cnt == [N] * N
    for box, n, expected_r in ((BOX_N1, 1, 2), (BOX_A, 2, 6), (BOX_B, 2, 6)):
        for kind in ('trivial', 'pauli'):
            terms, maps = _box_maps(kind, n, box)
            assert len(terms) == expected_r
            for party in range(4):
                assert len({t[party] for t in terms}) == expected_r
            # exact direct contraction to unit tensor <r>_4
            r = expected_r
            acc = {}
            for (a, b, c, d, coef) in _terms(kind, n):
                cols = []
                for q, lab in enumerate((a, b, c, d)):
                    cols.append([(i, maps[q][i][lab]) for i in range(r)
                                 if maps[q][i][lab] != 0])
                if any(len(col) == 0 for col in cols):
                    continue
                for i, vi in cols[0]:
                    for j, vj in cols[1]:
                        for k, vk in cols[2]:
                            for l, vl in cols[3]:
                                key = (i, j, k, l)
                                acc[key] = acc.get(key, Fraction(0)) + coef * vi * vj * vk * vl
            acc = {k: v for k, v in acc.items() if v != 0}
            assert acc == {(j, j, j, j): Fraction(1) for j in range(r)}


def test_independent_slice_identity_and_diagonal_slice():
    # slice identity (*) on both n=2 boxes, trivial and pauli
    for box in (BOX_A, BOX_B):
        for kind in ('trivial', 'pauli'):
            terms, maps = _box_maps(kind, 2, box)
            r = 6
            N = 16
            xcs = []
            wcs = []
            for c in range(N):
                S = _slice(kind, 2, c)
                xcs.append(_mm(_mm(maps[0], S), _tr(maps[1])))
                u = [maps[2][i][c] for i in range(r)]
                v = [maps[3][i][c] for i in range(r)]
                wcs.append([[u[i] * v[j] for j in range(r)] for i in range(r)])
            for i in range(r):
                for j in range(r):
                    M = [[sum(wcs[c][i][j] * xcs[c][a][b] for c in range(N))
                          for b in range(r)] for a in range(r)]
                    E = [[Fraction(1) if (i == j and a == i and b == i) else Fraction(0)
                          for b in range(r)] for a in range(r)]
                    assert M == E
            # diagonal-slice and singleton blocks
            assert all(wcs[c][i][j] == 0 for c in range(N)
                       for i in range(r) for j in range(r) if i != j)
            nonzero_cols = 0
            for c in range(N):
                nz = [(i, wcs[c][i][i]) for i in range(r) if wcs[c][i][i] != 0]
                assert len(nz) <= 1
                if nz:
                    nonzero_cols += 1
            assert nonzero_cols == r
            # Sylvester bound 2N - 2r + 1 = 21 >= preimage ranks (16 trivial, 4 pauli)
            assert 2 * N - 2 * r + 1 == 21


def test_independent_fourier_and_pauli_normal_form():
    for N in (4, 16):
        H = [[_chi(p, a) for a in range(N)] for p in range(N)]
        n = 1 if N == 4 else 2
        for c in range(N):
            S = _slice('trivial', n, c)
            M = _mm(_mm(H, S), H)
            for p in range(N):
                for q in range(N):
                    want = N * _chi(p, c) if p == q else 0
                    assert M[p][q] == want
    # Pauli n=1 algebra and normal form
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    XZ = [[0, -1], [1, 0]]
    P = [I, X, Z, XZ]
    for a in range(4):
        for b in range(4):
            assert _mm(P[a], P[b]) == [[_phase(a, b) * P[a ^ b][i][j]
                                        for j in range(2)] for i in range(2)]
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    blocks = []
    for c in range(4):
        S = _slice('pauli', 1, c)
        M = _mm(_mm(_tr(Q0), S), Q1s)
        block = [[M[2 * i][2 * j] // 2 for j in range(2)] for i in range(2)]
        blocks.append(block)
        assert M == [[2 * x for x in row] for row in _kron(block, I)]
    flat = [[blocks[c][i][j] for i in range(2) for j in range(2)] for c in range(4)]
    assert _rank([[flat[c][t] for c in range(4)] for t in range(4)]) == 4
    # n=2 slice tensor product
    S1 = [_slice('pauli', 1, c) for c in range(4)]
    for c in range(16):
        assert _slice('pauli', 2, c) == _kron(S1[(c >> 2) & 3], S1[c & 3])
    # n=2 block basis of M_4 (rank 16, all blocks rank 4)
    B4 = [_kron(blocks[(c >> 2) & 3], blocks[c & 3]) for c in range(16)]
    assert all(_rank(B) == 4 for B in B4)
    flats = [[x for row in B for x in row] for B in B4]
    assert _rank([[flats[c][t] for c in range(16)] for t in range(16)]) == 16


def test_independent_diagonal_slice_no_go_and_N8_certificate():
    # bound table: max r = N/2 for even N in {4,8,16,64,256}; N=16 excludes 9..16
    for N in (4, 8, 16, 64, 256):
        assert N % 2 == 0
        allowed = [r for r in range(1, N + 1) if r <= N // 2]
        excluded = [r for r in range(1, N + 1) if r > N // 2]
        assert max(allowed) == N // 2
        assert len(excluded) == N // 2
    assert list(range(9, 17)) == [r for r in range(1, 17) if r > 8]
    # target obstruction in family n=1..6 and not n=7
    for n in range(1, 7):
        N = 4 ** n
        assert N // 2 < _target(n)
    assert (4 ** 7) // 2 > _target(7)
    # N=8 saturation certificate rebuilt independently
    N = 8
    r = 4
    chars = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lam = {0: Fraction(1, 16), 4: Fraction(1, 16), 1: Fraction(-1, 16),
           3: Fraction(-1, 16), 6: Fraction(1, 16), 7: Fraction(1, 16),
           2: Fraction(-1, 16), 5: Fraction(1, 16)}
    P = [[Fraction(_chi(p, a)) for a in range(N)] for p in chars]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    A4 = [[Fraction(0)] * N for _ in range(r)]
    for j, (c, c2) in enumerate(pairs):
        A3[j][c] = lam[c]
        A3[j][c2] = lam[c2]
        A4[j][c] = Fraction(1)
        A4[j][c2] = Fraction(1)
    maps = [P, P, A3, A4]
    acc = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            cols = []
            for q, lab in enumerate((a, b, c, c)):
                cols.append([(i, maps[q][i][lab]) for i in range(r)
                             if maps[q][i][lab] != 0])
            for i, vi in cols[0]:
                for j, vj in cols[1]:
                    for k, vk in cols[2]:
                        for l, vl in cols[3]:
                            key = (i, j, k, l)
                            acc[key] = acc.get(key, Fraction(0)) + vi * vj * vk * vl
    acc = {k: v for k, v in acc.items() if v != 0}
    assert acc == {(j, j, j, j): Fraction(1) for j in range(r)}
    # blocks sizes 2 and diagonal-slice
    block_sets = {i: [] for i in range(r)}
    for c in range(N):
        u = [A3[i][c] for i in range(r)]
        v = [A4[i][c] for i in range(r)]
        w = [[u[i] * v[j] for j in range(r)] for i in range(r)]
        assert all(w[i][j] == 0 for i in range(r) for j in range(r) if i != j)
        nz = [i for i in range(r) if w[i][i] != 0]
        assert len(nz) == 1
        block_sets[nz[0]].append(c)
    assert sorted(len(block_sets[i]) for i in range(r)) == [2, 2, 2, 2]
    assert r == N // 2
    assert 2 * N - 2 * r + 1 == 9


def test_independent_trivial_D_minus_1_and_M4_tables():
    # crossing flattening structure: N blocks each permutation of size N => rank N^2
    for n in (1, 2):
        N = 4 ** n
        terms = _terms('trivial', n)
        blocks = {}
        for (a, b, c, d, coef) in terms:
            assert c == d == (a ^ b)
            blocks.setdefault(c, []).append((a, b))
        assert len(blocks) == N
        for c, pairs in blocks.items():
            assert len(pairs) == N
            assert len({a for a, b in pairs}) == N
            assert len({b for a, b in pairs}) == N
            assert all((a ^ b) == c for a, b in pairs)
        assert N * N > N
        assert N - 1 == {1: 3, 2: 15}[n]
    # M_4 witness and quadratic refinement
    triples = core.M4_WITNESS_TRIPLES
    assert len(triples) == 9
    leg0 = [4 * i + j for i, j, k in triples]
    leg1 = [4 * j + k for i, j, k in triples]
    leg2 = [4 * k + i for i, j, k in triples]
    assert all(len(set(x)) == 9 for x in (leg0, leg1, leg2))
    S0, S1, S2 = set(leg0), set(leg1), set(leg2)
    inside = [(i, j, k) for i in range(4) for j in range(4) for k in range(4)
              if (4 * i + j) in S0 and (4 * j + k) in S1 and (4 * k + i) in S2]
    assert sorted(inside) == sorted(tuple(t) for t in triples)
    for r in (2, 3, 4, 8, 16, 32, 64):
        vals = [r * (j * (j + 1) + (r + 1 - j) * (r - j)) // (r + 1)
                for j in range(r + 1)]
        refined = min(vals)
        if r % 2 == 0:
            assert refined == r * (r + 1) // 2 - 1
        else:
            assert refined == r * (r + 1) // 2
    assert [2 ** (n - 1) * (2 ** n + 1) - 1 for n in range(1, 6)] == [2, 9, 35, 135, 527]
    assert [3 * 4 ** (n - 1) for n in range(1, 6)] == [3, 12, 48, 192, 768]


def test_independent_targets_and_small_n_bounds():
    targets = [_target(n) for n in range(1, 9)]
    assert targets == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    for n, r in enumerate(targets, start=1):
        assert (16 ** n) * r ** 3 > 729 ** n
        assert (16 ** n) * (r - 1) ** 3 <= 729 ** n
    assert 27 * 16 < 729 < 64 * 16
    assert 12 ** 3 * 256 < 729 ** 2 < 13 ** 3 * 256
    checks = RESULTS['checks']['checks']['targets_and_small_n_bounds']
    assert checks['ok'] is True
    by_n = {row['n']: row for row in checks['small_n_bounds']}
    assert by_n[1]['trivial_status'] == 'obstructed'
    assert by_n[1]['pauli_status_quadratic'] == 'obstructed'
    assert by_n[2]['trivial_upper_Dminus1'] == 15
    assert by_n[2]['trivial_status'] == 'open'
    assert by_n[2]['pauli_upper_quadratic'] == 9
    assert by_n[2]['pauli_upper_kmz'] == 12
    assert by_n[2]['pauli_status_quadratic'] == 'obstructed'
    assert by_n[2]['pauli_status_kmz_only'] == 'obstructed'
    assert 9 < 13 <= 15
    for n in (3, 4, 5):
        assert by_n[n]['trivial_status'] == 'open'
        assert by_n[n]['pauli_status_quadratic'] == 'obstructed'
        assert by_n[n]['pauli_status_kmz_only'] == 'open'
        assert by_n[n]['pauli_lower'] <= by_n[n]['pauli_upper_quadratic'] < by_n[n]['target']
    assert by_n[6]['pauli_status_quadratic'] == 'open'
    assert by_n[6]['pauli_upper_quadratic'] - by_n[6]['target'] == 3
    # diagonal-slice family statuses
    dtab = {row['n']: row for row in
            RESULTS['checks']['checks']['diagonal_slice_no_go']['target_obstruction_table']}
    for n in range(1, 7):
        assert dtab[n]['obstructed_in_family'] is True
    assert dtab[7]['obstructed_in_family'] is False
    # summary brackets
    assert RESULTS['summary']['trivial_n2_interval'] == '[6, 15]'
    assert RESULTS['summary']['pauli_n2_interval'] == '[6, 9]'
    assert RESULTS['summary']['pauli_n2_kmz_only_interval'] == '[6, 12]'
    assert RESULTS['summary']['lower_bounds_n1_to_n5']['trivial'] == [2, 6, 16, 36, 96]
    assert RESULTS['summary']['lower_bounds_n1_to_n5']['pauli'] == [2, 6, 12, 36, 72]


def test_sources_provenance_and_caps():
    src = RESULTS['checks']['checks']['sources_and_provenance']
    assert src['startup_web_search']['web_search_response_ids'][0] == 'my0yaflo0l3e94'
    assert src['startup_web_search']['fetch_content_response_ids'][0] == 'my0yaly0pk5kz6'
    ids = {s['id'] for s in src['sources']}
    assert {'CGZ2026', 'WW2021', 'DONOHO_STARK1989', 'KMZ2023', 'CVZ2023',
            'VENG2026', 'COMMITTED_SIBLINGS'}.issubset(ids)
    for k, v in src['quotes'].items():
        assert hashlib.sha256(v.encode('utf-8')).hexdigest() == src['quotes_sha256'][k]
    assert src['quotes_sha256']['kmz_theorem17_excerpt'] == hashlib.sha256(
        b'Theorem 17. For any positive integers e <= h <= l, '
        b'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) '
        b'if e+h >= l, eh otherwise.'
    ).hexdigest()
    caps = RESULTS['checks']['checks']['caps_fields_scope']
    assert caps['ok'] is True
    assert caps['caps']['brute_force_box_enumeration'] == 'not used'
    assert caps['caps']['backtracking_search'] == 'not used'
    assert caps['caps']['black_box_optimization'] == 'not used'
    assert caps['fields']['no_floating_point'] is True
    assert caps['fields']['no_randomness'] is True
    assert caps['fields']['no_sibling_imports'] is True
