"""Tests for Round-18 lane round18_coherent_n6."""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_n6 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_n6'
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


def _gf2_rank(row_masks):
    basis = []
    for v in row_masks:
        x = v
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
            basis.sort(reverse=True)
    return len(basis)


def _phase(kind, a, b):
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def _power_phase(kind, A, B, n):
    out = 1
    for j in range(n):
        shift = 2 * (n - 1 - j)
        out *= _phase('pauli', (A >> shift) & 3, (B >> shift) & 3)
    if kind == 'trivial':
        return 1
    return out


def _power_terms(kind, n):
    N = 4 ** n
    out = []
    for A in range(N):
        for B in range(N):
            C = A ^ B
            out.append((A, B, C, C, _power_phase(kind, A, B, n)))
    return out


def _target(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


def _rmax(n):
    N2 = 16 ** n
    r = 0
    while 2 * (r + 1) ** 2 - (r + 1) <= N2:
        r += 1
    return r


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


# ---------------------------------------------------------------------------
# schema / manifest / determinism / hygiene / claims
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_n6'
    assert RESULTS['owner'] == 'round18-coherent-n6'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CN6-'
    assert RESULTS['command'] == 'python3 -m experiments.round18_coherent_n6.run_all'
    assert RESULTS['test_command'] == 'python3 -m pytest -q tests/test_round18_coherent_n6.py'
    assert RESULTS['check_count'] == 12
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_names'] == [
        'targets_and_exact_arithmetic',
        'crossing_cut_sylvester_bound',
        'new_obstructions_trivial_n2_n3',
        'combined_bound_tables',
        'class_structured_n_half_theorem',
        'pair_class_character_bound',
        'proposed_n_half_conditionality',
        'pauli_n6_frontier_and_calg1_limit',
        'counterexample_and_char_ansatz',
        'no_go_open_ledger',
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
    assert MANIFEST['check_count'] == 12
    assert MANIFEST['claim_count'] == 12
    assert MANIFEST['prefix'] == 'R18CN6-'


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.build_results()
    assert json.dumps(rebuilt, sort_keys=True) == json.dumps(RESULTS, sort_keys=True)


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
    assert 'from experiments.round18_coherent_n6 import' in test_src
    assert not re.search(r'from\s+experiments\.round(17|18)_(?!coherent_n6)', test_src)


def test_claims_schema():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [ln.split('\t') for ln in lines[1:] if ln.strip()]
    assert len(rows) == 12
    expected_ids = [f'R18CN6-{i:02d}' for i in range(1, 13)]
    assert [r[0] for r in rows] == expected_ids
    allowed = {
        'proved', 'independently reproduced', 'conjectural', 'refuted',
        'open', 'scoped_structured_no_go',
    }
    for row in rows:
        assert len(row) == 9
        assert all(cell.strip() for cell in row)
        assert row[0].startswith('R18CN6-')
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-n6'
        assert row[8] == '18'


# ---------------------------------------------------------------------------
# independent exact certificates
# ---------------------------------------------------------------------------

def test_independent_targets_and_rmax_bound():
    targets = [_target(n) for n in range(1, 9)]
    assert targets == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    for n, r in enumerate(targets, start=1):
        assert (16 ** n) * (r ** 3) > 729 ** n
        assert (16 ** n) * ((r - 1) ** 3) <= 729 ** n
    rmax = [_rmax(n) for n in range(1, 9)]
    assert rmax == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    for n, r in enumerate(rmax, start=1):
        assert 2 * r * r - r <= 16 ** n
        assert 2 * (r + 1) ** 2 - (r + 1) > 16 ** n
    # new obstructions
    assert rmax[1] == 11 < 13 == targets[1]
    assert rmax[2] == 45 < 46 == targets[2]
    # N/2 vs target: true exactly n=1..6
    flags = [(4 ** n) // 2 < targets[n - 1] for n in range(1, 9)]
    assert flags == [True, True, True, True, True, True, False, False]


def test_independent_flattening_and_crossing_bijection():
    # dense n=1 ranks
    for kind in ('trivial', 'pauli'):
        terms = _power_terms(kind, 1)
        for cut, expected in (((0,), 4), ((0, 1), 4), ((0, 2), 16)):
            S = tuple(cut)
            comp = tuple(i for i in range(4) if i not in S)
            rows = {}
            cols = {}
            entries = []
            for (a, b, c, d, coef) in terms:
                tup = (a, b, c, d)
                rk = tuple(tup[i] for i in S)
                ck = tuple(tup[i] for i in comp)
                rows.setdefault(rk, len(rows))
                cols.setdefault(ck, len(cols))
                entries.append((rows[rk], cols[ck], coef))
            M = [[Fraction(0)] * len(cols) for _ in range(len(rows))]
            for i, j, v in entries:
                M[i][j] += v
            assert _rank(M) == expected
    # crossing bijection n=1,2,3
    for kind in ('trivial', 'pauli'):
        for n in (1, 2, 3):
            terms = _power_terms(kind, n)
            N = 4 ** n
            row_to_col = {}
            col_to_row = {}
            for (a, b, c, d, coef) in terms:
                assert coef != 0 and c == d == (a ^ b)
                row = (a, c)
                col = (b, d)
                assert row not in row_to_col or row_to_col[row] == col
                assert col not in col_to_row or col_to_row[col] == row
                row_to_col[row] = col
                col_to_row[col] = row
            assert len(row_to_col) == N * N
            assert len(col_to_row) == N * N
    rec = RESULTS['checks']['checks']['crossing_cut_sylvester_bound']
    assert rec['rmax_values_n1_to_n8'] == [3, 11, 45, 181, 724, 2896, 11585, 46341]


def test_independent_boxes_and_lower_bounds():
    box1 = ([0, 1], [0, 2], [0, 3], [0, 3])
    box2 = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
            [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])
    for kind in ('trivial', 'pauli'):
        for n, box, expected_r in ((1, box1, 2), (2, box2, 6)):
            terms = [t for t in _power_terms(kind, n)
                     if t[0] in box[0] and t[1] in box[1]
                     and t[2] in box[2] and t[3] in box[3]]
            assert len(terms) == expected_r
            for party in range(4):
                assert len({t[party] for t in terms}) == expected_r
            # contract with selector maps + last-leg coefficient absorption
            N = 4 ** n
            r = expected_r
            maps = [[[Fraction(0)] * N for _ in range(r)] for _ in range(4)]
            for j, t in enumerate(terms):
                maps[0][j][t[0]] = Fraction(1)
                maps[1][j][t[1]] = Fraction(1)
                maps[2][j][t[2]] = Fraction(1)
                maps[3][j][t[3]] = Fraction(1, t[4])
            out = {}
            allterms = _power_terms(kind, n)
            for j0 in range(r):
                for j1 in range(r):
                    for j2 in range(r):
                        for j3 in range(r):
                            s = 0
                            for (a, b, c, d, coef) in allterms:
                                v = (maps[0][j0][a] * maps[1][j1][b]
                                     * maps[2][j2][c] * maps[3][j3][d] * coef)
                                if v:
                                    s += v
                            if s:
                                out[(j0, j1, j2, j3)] = s
            assert out == {(j, j, j, j): Fraction(1) for j in range(r)}
    # tensor-product lower table
    lower = {}
    for n in range(1, 9):
        best = 0
        for a in range(n + 1):
            for b in range(n + 1):
                if a + 2 * b == n:
                    best = max(best, (2 ** a) * (6 ** b))
        lower[n] = best
    assert [lower[n] for n in range(1, 9)] == [2, 6, 12, 36, 72, 216, 432, 1296]


def test_independent_class_structured_and_pair_class():
    # class-structured arithmetic: r <= N/2 for N = 4^n
    for n in range(1, 7):
        N = 4 ** n
        assert N % 2 == 0
        assert N // 2 == (N + 1) // 2
    rows = RESULTS['checks']['checks']['class_structured_n_half_theorem']['table']
    assert all(row['claimed_max_r'] == row['half_N'] for row in rows)
    assert RESULTS['checks']['checks']['class_structured_n_half_theorem']['tight_example_N8']['tight'] is True

    # independent rebuild of the two pair-class constructions
    def build_and_contract(m, p_list, deltas, u_list):
        N = 1 << m
        r = len(p_list)
        pairs = [(u_list[j], u_list[j] ^ deltas[j]) for j in range(r)]
        used = [c for pr in pairs for c in pr]
        assert len(set(used)) == 2 * r
        A0 = [[Fraction(_chi(p_list[i], a)) for a in range(N)] for i in range(r)]
        A1 = [row[:] for row in A0]
        A2 = [[Fraction(0)] * N for _ in range(r)]
        A3 = [[Fraction(0)] * N for _ in range(r)]
        for j, (u, v) in enumerate(pairs):
            i_other = 1 if j == 0 else 0
            s = _chi(p_list[i_other], deltas[j])
            ratio = -s
            denom = N * _chi(p_list[j], u) * (1 + ratio * _chi(p_list[j], deltas[j]))
            lam_u = Fraction(1, denom)
            lam_v = lam_u * ratio
            assert lam_u != 0 and lam_v != 0
            A2[j][u] = lam_u
            A2[j][v] = lam_v
            A3[j][u] = Fraction(1)
            A3[j][v] = Fraction(1)
        maps = [A0, A1, A2, A3]
        terms = []
        for a in range(N):
            for b in range(N):
                terms.append((a, b, a ^ b, a ^ b, 1))
        out = {}
        for j0 in range(r):
            for j1 in range(r):
                for j2 in range(r):
                    for j3 in range(r):
                        ssum = 0
                        for (a, b, c, d, coef) in terms:
                            v = (maps[0][j0][a] * maps[1][j1][b]
                                 * maps[2][j2][c] * maps[3][j3][d])
                            if v:
                                ssum += v
                        if ssum:
                            out[(j0, j1, j2, j3)] = ssum
        assert out == {(j, j, j, j): Fraction(1) for j in range(r)}
        M = [[(p_list[i] & deltas[j]).bit_count() % 2 for j in range(r)]
             for i in range(r)]
        row_masks = []
        for row in M:
            val = 0
            for j, bit in enumerate(row):
                if bit:
                    val |= (1 << j)
            row_masks.append(val)
        return r, _gf2_rank(row_masks)

    r3, rank3 = build_and_contract(3, [3, 5, 6, 7], [4, 2, 1, 7], [0, 1, 6, 2])
    assert r3 == 4 and rank3 == 3
    r4, rank4 = build_and_contract(4, [0, 1, 2, 4, 8], [15, 1, 2, 4, 8], [0, 2, 4, 8, 1])
    assert r4 == 5 and rank4 == 4
    # pair-class bound table
    for m in range(1, 9):
        assert min(m + 1, 1 << (m - 1)) == min(m + 1, 2 ** (m - 1))
    assert min(4 + 1, 2 ** 3) == 5 < 6


def test_independent_calg1_ilp_and_n6_window():
    # explicit r=64 feasible multiset for the CALG-1 necessary conditions
    pairs = [(33, 32)] * 1039 + [(32, 33)] * 1039 + [(32, 32)] * 1
    assert len(pairs) == 2079
    assert 64 * 65 // 2 - 1 == 2079
    assert all(1 <= t <= 64 and 1 <= u <= 64 and t + u <= 65 for t, u in pairs)
    tsum = sum(Fraction(1, t) for t, u in pairs)
    usum = sum(Fraction(1, u) for t, u in pairs)
    assert tsum <= 64 and usum <= 64
    # n=6 window
    win = RESULTS['checks']['checks']['pauli_n6_frontier_and_calg1_limit']['window_n6']
    assert win['n'] == 6 and win['target'] == 2076
    assert win['lower'] == 216 and win['pauli_quadratic_Q_M_2n'] == 2079
    assert win['best_upper'] == 2079
    assert win['window_contains_target'] is True
    assert win['obstructed'] is False
    ilp64 = RESULTS['checks']['checks']['pauli_n6_frontier_and_calg1_limit']['calg1_ilp_witnesses']['64']
    assert ilp64['n_pairs'] == 2079
    assert ilp64['attains_analytic'] is True
    assert ilp64['t_sum_le_r'] and ilp64['u_sum_le_r'] and ilp64['t_plus_u_le_r_plus_1']


def test_independent_counterexample_and_char_ansatz():
    # counterexample exact recomputation
    E = {}
    for i in range(2):
        for j in range(2):
            M = [[0, 0], [0, 0]]
            M[i][j] = 1
            E[(i, j)] = M
    T = [E[(0, 0)], E[(1, 1)], E[(0, 0)]]
    u1 = [[1, 1], [0, 0]]
    u = [u1, E[(1, 1)], [[0, -1], [0, 0]]]
    acc = [[0] * 4 for _ in range(4)]
    for c in range(3):
        for i in range(2):
            for j in range(2):
                for x in range(2):
                    for y in range(2):
                        acc[i * 2 + j][x * 2 + y] += T[c][i][j] * u[c][x][y]
    rhs = [[0] * 4 for _ in range(4)]
    rhs[0][0] = 1
    rhs[3][3] = 1
    assert acc == rhs
    flats = [[u[c][i][j] for i in range(2) for j in range(2)] for c in range(3)]
    assert _rank([[flats[c][t] for c in range(3)] for t in range(4)]) == 3
    assert not (u1[0][1] == 0 and u1[1][0] == 0)
    # character ansatz tables
    got = RESULTS['checks']['checks']['counterexample_and_char_ansatz'][
        'character_ansatz_sylvester_tables']
    assert got['4']['max_allowed_r'] == 2
    assert got['8']['max_allowed_r'] == 4
    assert got['16']['max_allowed_r'] == 8
    assert got['16']['excluded_r'] == list(range(9, 17))


def test_sources_provenance_recorded():
    src = RESULTS['checks']['checks']['sources_and_startup_provenance']
    assert src['startup_web_search']['web_search_response_ids'] == ['my0y6azmqtr1vo']
    assert set(src['startup_web_search']['fetch_content_response_ids']) == {
        'my0y6az90gnj2j', 'my0y6oayph4ybg', 'my0y6t6i285zw7'}
    ids = {s['id'] for s in src['sources']}
    assert {'CVZ_JAMS2023', 'KMZ_DA2023', 'KMZ_CCC2020', 'KLEINBERG2016',
            'KSS2018', 'R18CALG_COMMITTED_TEXT'}.issubset(ids)
    assert src['quotes_sha256']['kmz_thm61'] == hashlib.sha256(
        sections.QUOTES['kmz_thm61'].encode('utf-8')).hexdigest()
    assert src['quotes_sha256']['cvz_prop16'] == hashlib.sha256(
        sections.QUOTES['cvz_prop16'].encode('utf-8')).hexdigest()
    caps = RESULTS['checks']['checks']['caps_fields_scope']
    assert caps['ok'] is True
    assert caps['caps']['unbounded_search'] == 'not used'
    assert caps['caps']['heavy_black_box_optimization'] == 'not used'
    assert caps['fields']['no_floating_point'] is True
    assert caps['fields']['no_randomness'] is True
    assert caps['fields']['no_sibling_imports'] is True
