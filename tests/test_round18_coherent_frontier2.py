"""Tests for Round-18 lane round18_coherent_frontier2."""

from __future__ import annotations

import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_frontier2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_frontier2'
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


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


def _group_terms(m, kind):
    N = 1 << m
    terms = []
    for a in range(N):
        for b in range(N):
            coef = 1
            if kind == 'pauli':
                for j in range(m // 2):
                    sh = 2 * (m // 2 - 1 - j)
                    aa = (a >> sh) & 3
                    bb = (b >> sh) & 3
                    coef *= -1 if (((aa >> 1) & 1) & (bb & 1)) else 1
            terms.append((a, b, a ^ b, a ^ b, coef))
    return terms


def _contract_dense(maps, terms):
    """maps[party] dense r x N; exact Q; returns nonzero dict."""
    r = len(maps[0])
    out = {}
    for (a, b, c, d, coef) in terms:
        coords = (a, b, c, d)
        nz = []
        for party in range(4):
            mp = maps[party]
            nz.append([i for i in range(r) if mp[i][coords[party]] != 0])
        for i0 in nz[0]:
            v0 = maps[0][i0][a]
            for i1 in nz[1]:
                v1 = maps[1][i1][b]
                for i2 in nz[2]:
                    v2 = maps[2][i2][c]
                    for i3 in nz[3]:
                        v = v0 * v1 * v2 * maps[3][i3][d] * coef
                        if v:
                            key = (i0, i1, i2, i3)
                            out[key] = out.get(key, Fraction(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def _verify_m_box_independent(b, a, c, triples):
    r = len(triples)
    p0 = [(i, j) for i, j, k in triples]
    p1 = [(j, k) for i, j, k in triples]
    p2 = [(k, i) for i, j, k in triples]
    if len(set(triples)) != r or len(set(p0)) != r:
        return False
    if len(set(p1)) != r or len(set(p2)) != r:
        return False
    t0 = {p: t for t, p in enumerate(p0)}
    t1 = {p: t for t, p in enumerate(p1)}
    t2 = {p: t for t, p in enumerate(p2)}
    out = {}
    for i in range(b):
        for j in range(a):
            if (i, j) not in t0:
                continue
            for k in range(c):
                if (j, k) in t1 and (k, i) in t2:
                    key = (t0[(i, j)], t1[(j, k)], t2[(k, i)])
                    out[key] = out.get(key, 0) + 1
    return out == {(t, t, t): 1 for t in range(r)}


def _box_matching_valid(A, B, C):
    r = len(A)
    if len(set(A)) != r or len(set(B)) != r or len(set(C)) != r:
        return False
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            if ((a ^ b) in C) != (i == j):
                return False
    return True


def _independent_box_max(m):
    N = 1 << m
    bound = (N + 1) // 2
    for r in range(bound, 0, -1):
        import itertools
        subs = list(itertools.combinations(range(N), r))
        for A in subs:
            for B in subs:
                for perm in itertools.permutations(B):
                    sums = tuple(a ^ b for a, b in zip(A, perm))
                    if len(set(sums)) != r:
                        continue
                    C = tuple(sorted(sums))
                    if _box_matching_valid(A, B, C):
                        return r
    return 0


# ---------------------------------------------------------------------------
# schema / manifest / determinism / hygiene / claims
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_frontier2'
    assert RESULTS['owner'] == 'round18-coherent-frontier2'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CF2-'
    assert RESULTS['base_commit'] == 'd82f2b9'
    assert RESULTS['command'] == (
        'python3 -m experiments.round18_coherent_frontier2.run_all')
    assert RESULTS['test_command'] == (
        'python3 -m pytest -q tests/test_round18_coherent_frontier2.py')
    assert RESULTS['check_count'] == 10
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_names'] == [
        'sources_and_startup_provenance',
        'target_frontier_exact_tables',
        'diagonal_sparsity_no_go',
        'monomial_box_no_go',
        'q_m5_window_and_constructions',
        'rectangular_and_squared_bounds',
        'endpoint_scaling_no_go',
        'monomial_coherent_gap_ledger',
        'no_go_open_ledger',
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
    assert MANIFEST['claim_count'] == 12
    assert MANIFEST['prefix'] == 'R18CF2-'


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.build_results()
    assert json.dumps(rebuilt, sort_keys=True) == json.dumps(
        RESULTS, sort_keys=True)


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
    assert 'from experiments.round18_coherent_frontier2 import' in test_src
    assert not re.search(
        r'from\s+experiments\.round(17|18)_(?!coherent_frontier2)',
        test_src)


def test_claims_schema():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [ln.split('\t') for ln in lines[1:] if ln.strip()]
    assert len(rows) == 12
    assert [r[0] for r in rows] == [f'R18CF2-{i:02d}' for i in range(1, 13)]
    allowed = {
        'proved', 'independently reproduced', 'conjectural', 'refuted',
        'open', 'scoped_structured_no_go',
    }
    for row in rows:
        assert len(row) == 9
        assert all(cell.strip() for cell in row)
        assert row[0].startswith('R18CF2-')
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-frontier2'
        assert row[8] == '18'


# ---------------------------------------------------------------------------
# independent exact certificates
# ---------------------------------------------------------------------------

def test_independent_targets_frontier_and_scaling():
    targets = [_target(n) for n in range(1, 13)]
    assert targets[:8] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    for n, r in enumerate(targets, start=1):
        assert (16 ** n) * (r ** 3) > 729 ** n
        assert (16 ** n) * ((r - 1) ** 3) <= 729 ** n
    rmax = [_rmax(n) for n in range(1, 9)]
    assert rmax == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    for n, r in enumerate(rmax, start=1):
        assert 2 * r * r - r <= 16 ** n
        assert 2 * (r + 1) ** 2 - (r + 1) > 16 ** n
    # endpoint scaling
    for n in range(1, 13):
        N = 4 ** n
        assert N // 2 == 2 ** (2 * n - 1) < N
        assert _rmax(n) <= N
        assert 2 * (N + 1) ** 2 - (N + 1) > N * N
    assert 27 * 16 < 729 < 64 * 16
    rows = RESULTS['checks']['checks']['target_frontier_exact_tables'][
        'frontier_rows_n1_to_8']
    assert [r['trivial_status'] for r in rows] == [
        'obstructed', 'obstructed', 'obstructed',
        'open', 'open', 'open', 'open', 'open']
    assert [r['pauli_status'] for r in rows] == [
        'obstructed', 'obstructed', 'obstructed', 'obstructed',
        'obstructed', 'open', 'open', 'open']


def test_independent_box_maxima_and_monomial():
    targets = [_target(n) for n in range(1, 13)]
    assert _independent_box_max(2) == 2
    assert _independent_box_max(3) == 2
    # equivalence arithmetic
    for N in (4, 8, 16, 64, 256):
        for r in range(1, N + 2):
            assert (r * (r - 1) <= r * (N - r)) == (2 * r <= N + 1)
    # Kleinberg table
    klein = [6 * math.comb(2 * n, (2 * n) // 3) for n in range(1, 13)]
    assert klein[:8] == [6, 24, 90, 168, 720, 2970, 6006, 26208]
    combined = [min(4 ** n // 2, klein[n - 1]) for n in range(1, 13)]
    assert combined[:8] == [2, 8, 32, 128, 512, 2048, 6006, 26208]
    flags = [combined[n - 1] < targets for n, targets in
             enumerate(targets, start=1)]
    assert flags[:8] == [True] * 8
    assert [n for n in range(1, 13) if not flags[n - 1]] == [9, 12]
    rect = RESULTS['checks']['checks']['monomial_box_no_go'][
        'monomial_target_table_n1_to_12']
    assert [r['combined_bound'] for r in rect] == combined
    # box example contractions (m=2 both twists)
    def _sel_maps(sel, N):
        rows = [[Fraction(0)] * N for _ in sel]
        for j, c in enumerate(sel):
            rows[j][c] = Fraction(1)
        return rows
    for kind in ('trivial', 'pauli'):
        maps = [_sel_maps([0, 1], 4), _sel_maps([0, 2], 4),
                _sel_maps([0, 3], 4), _sel_maps([0, 3], 4)]
        terms = _group_terms(2, kind)
        out = _contract_dense(maps, terms)
        assert out == {(j, j, j, j): Fraction(1) for j in range(2)}


def test_independent_n1_n2_boxes_and_diagonal_sparsity():
    # n=1 box with last-leg coefficient absorption (coefficients are +1 here)
    for kind in ('trivial', 'pauli'):
        terms = _group_terms(2, kind)
        selected = [t for t in terms
                    if t[0] in (0, 1) and t[1] in (0, 2)
                    and t[2] in (0, 3)]
        assert len(selected) == 2
        maps = [[{} for _ in range(2)] for _ in range(4)]
        for j, t in enumerate(selected):
            maps[0][j][t[0]] = Fraction(1)
            maps[1][j][t[1]] = Fraction(1)
            maps[2][j][t[2]] = Fraction(1)
            maps[3][j][t[3]] = Fraction(1, t[4])
        dense = [[[m.get(c, Fraction(0)) for c in range(4)] for m in mp]
                 for mp in maps]
        out = _contract_dense(dense, terms)
        assert out == {(j, j, j, j): Fraction(1) for j in range(2)}
    # n=2 box (trivial and Pauli)
    box = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
           [0, 3, 5, 7, 10, 11])
    for kind in ('trivial', 'pauli'):
        terms = _group_terms(4, kind)
        selected = [t for t in terms
                    if t[0] in box[0] and t[1] in box[1]
                    and t[2] in box[2] and t[3] in box[2]]
        assert len(selected) == 6
        assert len({t[0] for t in selected}) == 6
        maps = [[{} for _ in range(6)] for _ in range(4)]
        for j, t in enumerate(selected):
            maps[0][j][t[0]] = Fraction(1)
            maps[1][j][t[1]] = Fraction(1)
            maps[2][j][t[2]] = Fraction(1)
            maps[3][j][t[3]] = Fraction(1, t[4])
        dense = [[[m.get(c, Fraction(0)) for c in range(16)] for m in mp]
                 for mp in maps]
        out = _contract_dense(dense, terms)
        assert out == {(j, j, j, j): Fraction(1) for j in range(6)}
    # diagonal-sparsity certificates and target necessity
    rec = RESULTS['checks']['checks']['diagonal_sparsity_no_go']
    certs = rec['certificates']
    assert certs['n1_box']['total_diagonal_incidences'] == 2
    assert certs['n1_box']['bound_ok'] is True
    assert certs['n2_box']['total_diagonal_incidences'] == 6
    assert certs['n2_box']['bound_ok'] is True
    assert certs['N8_saturation']['t_c'] == [1] * 8
    assert certs['N8_saturation']['all_classes_size_two'] is True
    assert certs['N8_saturation']['contraction_ok'] is True
    nec = rec['target_necessity']
    assert [r['forced_excess_ge'] for r in nec[:6]] == [4, 10, 28, 70, 140, 56]
    assert all(r['forced_max_t_c_ge_2'] for r in nec[:6])
    assert not nec[6]['target_gt_N_half'] and not nec[7]['target_gt_N_half']
    # strictness example rank-one non-diagonal with one diagonal entry
    W = [[1, 1], [0, 0]]
    assert _rank(W) == 1
    assert sum(1 for i in range(2) if W[i][i] != 0) == 1
    assert W[0][1] != 0


def test_independent_n8_rational_certificate():
    m, N = 3, 8
    r = 4
    p_list = [3, 5, 6, 7]
    deltas = [4, 2, 1, 7]
    u_list = [0, 1, 6, 2]
    pairs = [(u_list[j], u_list[j] ^ deltas[j]) for j in range(r)]
    A0 = [[Fraction(_chi(p_list[i], a)) for a in range(N)]
          for i in range(r)]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for j, (u, v) in enumerate(pairs):
        i_other = 1 if j == 0 else 0
        s = _chi(p_list[i_other], deltas[j])
        ratio = -s
        denom = N * _chi(p_list[j], u) * (
            1 + ratio * _chi(p_list[j], deltas[j]))
        lam_u = Fraction(1, denom)
        lam_v = lam_u * ratio
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = Fraction(1)
        A3[j][v] = Fraction(1)
    terms = _group_terms(m, 'trivial')
    out = _contract_dense([A0, A1, A2, A3], terms)
    assert out == {(j, j, j, j): Fraction(1) for j in range(r)}
    t_c = [sum(1 for i in range(r)
               if A2[i][c] != 0 and A3[i][c] != 0) for c in range(N)]
    assert t_c == [1] * 8
    assert sum(t_c) == 8
    assert 2 * r == sum(t_c)


def test_independent_m_boxes_and_rectangular():
    m2 = [(0, 0, 0), (1, 1, 1)]
    m3 = [(0, 1, 1), (1, 0, 1), (1, 2, 0),
          (0, 2, 2), (2, 0, 2), (2, 1, 0)]
    m4 = [(0, 1, 1), (1, 0, 1), (1, 2, 0), (0, 2, 2), (2, 0, 2),
          (2, 3, 0), (0, 3, 3), (3, 0, 3), (3, 1, 0)]
    m5 = []
    for i in range(1, 5):
        pi = 1 + (i % 4)
        m5.extend([(0, i, i), (i, 0, i), (i, pi, 0)])
    assert _verify_m_box_independent(2, 2, 2, m2)
    assert _verify_m_box_independent(3, 3, 3, m3)
    assert _verify_m_box_independent(4, 4, 4, m4)
    assert _verify_m_box_independent(5, 5, 5, m5)
    assert len(m5) == 12
    rect = {
        (3, 4, 4): [(0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 3),
                    (1, 3, 1), (2, 1, 3), (2, 3, 0)],
        (4, 3, 4): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 2, 1),
                    (2, 0, 3), (3, 1, 2), (3, 2, 0)],
        (4, 4, 3): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 2, 1),
                    (2, 1, 2), (2, 2, 0), (3, 3, 0)],
    }
    for (b, a, c), tri in rect.items():
        assert _verify_m_box_independent(b, a, c, tri)
    checks = RESULTS['checks']['checks']['rectangular_and_squared_bounds']
    assert checks['counts'] == {
        'formats': 64, 'exact': 61, 'open': 3,
        'open_dims': [[3, 4, 4], [4, 3, 4], [4, 4, 3]],
        'slice_rank_improves_count': 0,
    }
    sq = checks['squared_bounds']
    assert sq['M3_squared_to_M9']['lower_from_square'] == 36
    assert sq['M3_squared_to_M9']['upper'] == 45
    assert sq['M4_squared_to_M16']['lower_from_square'] == 81
    assert sq['M4_squared_to_M16']['upper'] == 135
    assert sq['M5_squared_to_M25']['lower_from_square'] == 144
    assert sq['M5_squared_to_M25']['upper'] == 325
    assert RESULTS['checks']['checks']['q_m5_window_and_constructions'][
        'q_m5']['window'] == [12, 14]


def test_sources_provenance_and_quotes():
    src = RESULTS['checks']['checks']['sources_and_startup_provenance']
    assert src['startup_web_search']['web_search_response_ids'] == [
        'my0z9kxh180jzb', 'my0z9mhnzdsahv']
    assert set(src['startup_web_search']['fetch_content_response_ids']) == {
        'my0za3dvids0nt', 'my0z9zirajl8sv', 'my0z9yi2zas0j0',
        'my0z9zswg02zdy', 'my0zd7qzrtibgt'}
    ids = {s['id'] for s in src['sources']}
    assert {'CVZ_JAMS2023', 'KMZ_DA2023', 'KLEINBERG2016', 'KSS2018',
            'HEXAGON_VENGROVSKI2026', 'R18_SIBLING_TEXT_ONLY'}.issubset(ids)
    for key in ('cvz_subrank', 'cvz_prop16', 'kmz_thm61',
                'kleinberg_thm1', 'kleinberg_def', 'kss_theta',
                'hexagon_abstract_provenance', 'mmrs_odd_exclusion'):
        assert src['quotes_sha256'][key] == hashlib.sha256(
            sections.QUOTES[key].encode('utf-8')).hexdigest()
    caps = RESULTS['checks']['checks']['caps_fields_scope']
    assert caps['ok'] is True
    assert caps['caps']['unbounded_search'] == 'not used'
    assert caps['caps']['heavy_black_box_optimization'] == 'not used'
    assert caps['fields']['no_floating_point'] is True
    assert caps['fields']['no_randomness'] is True
    assert caps['fields']['no_sibling_imports'] is True
    ledger = RESULTS['checks']['checks']['no_go_open_ledger']
    assert ledger['ok'] is True
    assert ledger['no_go'] and ledger['open_ledger']
    assert ledger['residual_risks']
