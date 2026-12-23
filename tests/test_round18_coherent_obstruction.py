"""Tests for Round-18 lane round18_coherent_obstruction."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_obstruction import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_obstruction'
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
# independent exact helpers used by tests
# ---------------------------------------------------------------------------

def _rank(M):
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0])
    rank = 0
    for c in range(cols):
        piv = None
        for r in range(rank, rows):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        if piv != rank:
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
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    return -1 if ((a1 * b2 + a2 * b1) & 1) else 1


def _base_tensor(kind):
    d = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            d[(a, b, c, c)] = _phase(kind, a, b)
    return d


def _flatten_rank(kind, mask):
    t = _base_tensor(kind)
    lp = [i for i in range(4) if (mask >> i) & 1]
    rp = [i for i in range(4) if not ((mask >> i) & 1)]
    li, ri = {}, {}
    rows = {}
    for key, val in t.items():
        lk = tuple(key[i] for i in lp)
        rk = tuple(key[i] for i in rp)
        li.setdefault(lk, len(li))
        ri.setdefault(rk, len(ri))
        rows.setdefault(li[lk], {})
        rows[li[lk]][ri[rk]] = rows[li[lk]].get(ri[rk], 0) + val
    M = [[0] * len(ri) for _ in range(len(li))]
    for i, row in rows.items():
        for j, v in row.items():
            M[i][j] = v
    return _rank(M)


def _pt_rank_01(kind):
    t = _base_tensor(kind)
    rho = {}
    for k1, v1 in t.items():
        for k2, v2 in t.items():
            if k1[2] == k2[2] and k1[3] == k2[3]:
                i, j = (k1[0], k1[1]), (k2[0], k2[1])
                rho[(i, j)] = rho.get((i, j), 0) + v1 * v2
    labels = sorted(set([i for pair in rho for i in pair]))
    idx = {x: k for k, x in enumerate(labels)}
    n = len(labels)
    PT = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        (a, b), (a2, b2) = i, j
        PT[idx[(a2, b)]][idx[(a, b2)]] = v
    R = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        R[idx[i]][idx[j]] = v
    return _rank(R), _rank(PT), n


def _fourier_base(kind):
    t = _base_tensor(kind)
    H = [[1 if ((u & a).bit_count() % 2 == 0) else -1 for a in range(4)]
         for u in range(4)]
    d = {}
    for (a, b, c, e), coef in t.items():
        for u in range(4):
            for v in range(4):
                for w in range(4):
                    for x in range(4):
                        val = coef * H[u][a] * H[v][b] * H[w][c] * H[x][e]
                        if val:
                            key = (u, v, w, x)
                            d[key] = d.get(key, 0) + val
    return {k: v for k, v in d.items() if v != 0}


def _target(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


# ---------------------------------------------------------------------------
# schema / manifest / determinism
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_obstruction'
    assert RESULTS['owner'] == 'round18-coherent-obstruction'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18COBS-'
    assert RESULTS['command'] == 'python3 -m experiments.round18_coherent_obstruction.run_all'
    assert RESULTS['test_command'] == 'python3 -m pytest -q tests/test_round18_coherent_obstruction.py'
    data = (LANE / 'data' / 'results.json').read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST['results_sha256']
    assert len(data) == MANIFEST['results_bytes']
    for name, want in MANIFEST['source_sha256'].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST['notes_file'] == 'notes.md'
    assert MANIFEST['check_count'] == RESULTS['summary']['check_count']
    assert MANIFEST['claim_count'] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + '\n').encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST['results_sha256']


def test_claims_schema_and_statuses():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    rows = [line.split('\t') for line in lines]
    assert rows[0] == ['id', 'claim', 'status', 'evidence', 'source',
                       'assumptions', 'strongest_objection', 'owner', 'round']
    assert len(rows) - 1 == 14
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == 'R18COBS-%02d' % int(r[0].split('-')[1])
        assert r[7] == 'round18-coherent-obstruction'
        assert r[8] == '18'
        assert r[2] in {'proved', 'independently reproduced',
                        'numerically supported', 'conjectural/open',
                        'conjectural', 'refuted'}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ['experiments/round18_coherent_obstruction/core.py',
                'experiments/round18_coherent_obstruction/sections.py',
                'experiments/round18_coherent_obstruction/run_all.py']:
        text = (ROOT / rel).read_text()
        assert 'numpy' not in text
        assert 'scipy' not in text
        assert 'import random' not in text
        assert 'import time' not in text
        assert 'datetime' not in text
        assert 'math.log' not in text
        assert 'float(' not in text
        assert 'math.sqrt' not in text
    for rel in ['experiments/round18_coherent_obstruction/core.py',
                'experiments/round18_coherent_obstruction/sections.py']:
        text = (ROOT / rel).read_text()
        assert 'experiments.round17_' not in text
        assert 'from experiments' not in text
    assert 'Fraction(' not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS['checks']
    assert len(checks) == RESULTS['summary']['check_count'] == 10
    assert all(x['ok'] for x in checks), [x['name'] for x in checks if not x['ok']]
    assert RESULTS['summary']['all_checks_passed'] is True
    assert RESULTS['summary']['checks_failed'] == 0


# ---------------------------------------------------------------------------
# independent exact recomputations
# ---------------------------------------------------------------------------

def test_targets_and_bounds_independent():
    targets = [_target(n) for n in range(1, 9)]
    assert targets[:5] == [4, 13, 46, 163, 582]
    assert RESULTS['targets_and_bounds']['target_values_n1_to_n5'] == targets[:5]
    for n, r in zip(range(1, 9), targets):
        assert (16 ** n) * (r ** 3) > 729 ** n
        if r > 1:
            assert (16 ** n) * ((r - 1) ** 3) <= 729 ** n
    # exact inequalities for c and the Pauli upper bound 3*4^{n-1}
    assert 729 > 27 * 16      # c^3 > 3^3
    assert 729 < 64 * 16      # c^3 < 4^3
    assert 729 * 729 > 216 * 16 * 16  # c^6 > 6^3
    for n in range(3, 9):
        assert 27 * (1024 ** n) > 64 * (729 ** n)
        assert 3 * (4 ** (n - 1)) > _target(n)
    assert RESULTS['contraction_and_geometric_rank']['obstruction_n2_pauli'] == {
        'target': 13, 'upper_bound': 12, 'strict': True,
        'status': 'target 13 for T_pauli at n=2 is impossible',
    }


def test_profiles_balanced_pt_independent():
    for kind in ('trivial', 'pauli'):
        prof = [_flatten_rank(kind, m) for m in (1, 3, 5, 7, 9, 11, 13)]
        assert prof == [4, 4, 16, 4, 16, 4, 4]
        rrho, rpt, n = _pt_rank_01(kind)
        assert n == 16 and rrho == 4
        assert rpt == (16 if kind == 'pauli' else 4)
        assert RESULTS['profiles_and_invariants'][kind]['cut_profile']['canonical_ranks'] == prof
        assert RESULTS['profiles_and_invariants'][kind]['partial_transpose_01']['partial_transpose_rank'] == rpt
        # balanced singleton marginals are 4 I_4
        t = _base_tensor(kind)
        for party in range(4):
            diag = {}
            for key, val in t.items():
                diag[key[party]] = diag.get(key[party], 0) + val * val
            assert sorted(diag.items()) == [(0, 4), (1, 4), (2, 4), (3, 4)]
    # T_alt is a coboundary twist of T_trivial
    f = [1 if not (((a >> 1) & 1) and (a & 1)) else -1 for a in range(4)]
    for a in range(4):
        for b in range(4):
            assert _phase('alt', a, b) == f[a] * f[b] * f[a ^ b]
    assert RESULTS['profiles_and_invariants']['alt_coboundary']['T_alt_equals_diagonal_maps_on_parties_0_1_2_of_T_trivial'] is True


def test_fourier_and_box_certificates_independent():
    for kind, want_support, want_dist in (
        ('trivial', 16, {'16': 16}),
        ('pauli', 64, {'8': 48, '-8': 16}),
    ):
        d = _fourier_base(kind)
        assert len(d) == want_support
        dist = {}
        for v in d.values():
            dist[str(v)] = dist.get(str(v), 0) + 1
        assert dist == want_dist
        assert RESULTS['fourier_and_boxes']['fourier'][kind]['n1']['support_size'] == want_support
        assert RESULTS['fourier_and_boxes']['fourier'][kind]['n1']['coefficient_distribution'] == want_dist
        assert RESULTS['fourier_and_boxes']['fourier'][kind]['n1']['projection_sizes'] == [4, 4, 4, 4]
    # n=2 witness box terms and coefficients recomputed from the support formula
    A = [0, 1, 4, 6, 9, 10]
    B = [0, 2, 8, 11, 14, 15]
    C = [0, 3, 5, 7, 12, 13]
    for kind, want_coeffs in (('trivial', [1, 1, 1, 1, 1, 1]),
                              ('pauli', [1, 1, 1, -1, -1, 1])):
        terms = []
        for a in A:
            for b in B:
                c = a ^ b
                if c in C:
                    coef = 1
                    if kind == 'pauli':
                        coef = _phase('pauli', a & 3, b & 3) * _phase('pauli', (a >> 2) & 3, (b >> 2) & 3)
                    terms.append((a, b, c, c, coef))
        assert len(terms) == 6
        assert [t[4] for t in terms] == want_coeffs
        assert len(set(t[0] for t in terms)) == 6
        assert len(set(t[1] for t in terms)) == 6
        assert len(set(t[2] for t in terms)) == 6
        rec = RESULTS['fourier_and_boxes']['box_n2_explicit_unit_6'][kind]
        assert rec['is_matching'] and rec['term_count'] == 6
        assert rec['exact_rescaling_to_unit'] is True
    assert RESULTS['fourier_and_boxes']['box_n1_exhaustive']['trivial']['max_matching_size'] == 2
    assert RESULTS['fourier_and_boxes']['box_n1_exhaustive']['pauli']['max_matching_size'] == 2


def test_group_algebra_and_geometric_rank_independent():
    # Pauli matrices I, X, Z, XZ and all 16 products
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    def mul(A, B):
        return [[A[0][0]*B[0][0] + A[0][1]*B[1][0], A[0][0]*B[0][1] + A[0][1]*B[1][1]],
                [A[1][0]*B[0][0] + A[1][1]*B[1][0], A[1][0]*B[0][1] + A[1][1]*B[1][1]]]
    XZ = mul(X, Z)
    mats = [I, X, Z, XZ]
    for a in range(4):
        for b in range(4):
            ph = _phase('pauli', a, b)
            prod = mul(mats[a], mats[b])
            target = [[ph * mats[a ^ b][i][j] for j in range(2)] for i in range(2)]
            assert prod == target
    assert RESULTS['group_algebra']['n1']['pauli']['all_16_products_match_matrices'] is True
    assert RESULTS['group_algebra']['n1']['pauli']['center_dimension'] == 1
    assert RESULTS['group_algebra']['n1']['trivial']['center_dimension'] == 4
    assert RESULTS['group_algebra']['n2']['trivial']['center_dimension'] == 16
    assert RESULTS['group_algebra']['n2']['pauli']['center_dimension'] == 1
    # geometric rank n=1 dimension stratification
    # trivial: each subset S gives component dimension 8 -> GR = 12-8 = 4
    N = 4
    rows = RESULTS['contraction_and_geometric_rank']['geometric_rank_trivial_n1_certificate']['rows']
    for row in rows:
        S = row['S']
        M = [[1 if ((c & u).bit_count() % 2 == 0) else -1 for u in range(4)] for c in S]
        rk = _rank(M) if S else 0
        assert row['constraint_rank'] == rk
        assert row['dim_VS'] == N - rk
        assert row['component_dim'] == len(S) + N + (N - rk)
        assert row['component_dim'] == 8
    assert RESULTS['contraction_and_geometric_rank']['geometric_rank_trivial_n1_certificate']['geometric_rank'] == 4
    pr = RESULTS['contraction_and_geometric_rank']['geometric_rank_pauli_n1_certificate']
    assert pr['geometric_rank'] == 3
    assert max(r['component_dim'] for r in pr['rows']) == 9
    for n in range(1, 9):
        D = 4 ** n
        assert RESULTS['contraction_and_geometric_rank']['geometric_rank_values'][n - 1]['trivial_gr'] == D
        assert RESULTS['contraction_and_geometric_rank']['geometric_rank_values'][n - 1]['pauli_gr'] == 3 * (4 ** (n - 1))


def test_spectral_values_and_verdict_independent():
    rows = RESULTS['functional_values']['rows']
    assert len(rows) == 8
    for n, row in enumerate(rows, start=1):
        D = 4 ** n
        assert row['local_dim'] == D
        assert row['gauge_point_value'] == D
        assert row['singleton_quantum_functional_value'] == D
        assert row['support_functional_singleton_value'] == D
        assert row['partition_rank'] == D
        assert row['asymptotic_slice_rank_power_value'] == D
    v = RESULTS['verdict']['rows']
    assert [r['target'] for r in v] == [4, 13, 46, 163, 582]
    assert v[1]['pauli_target_status'] == 'obstructed'
    assert v[1]['trivial_target_status'] == 'open'
    assert all(r['pauli_target_status'] == 'open' for r in v[2:])
    assert all(r['trivial_target_status'] == 'open' for r in v[2:])
    sp = RESULTS['spectral_equivalences']
    assert 'dichotomy_witness_vs_minimizer' in sp['proved']
    assert 'dichotomy_new_spectral_point' in sp['proved']
    assert 'finite_monotone_obstruction' in sp['proved']
    ws = RESULTS['sources']['startup_web_search']
    assert ws['web_search_enabled_verified'] is True
    assert 'my0rr8v4ivaacv' in ws['fetch_content_response_ids']
    assert 'my0rruavw1o6qz' in ws['fetch_content_response_ids']
    assert 'my0rd' not in json.dumps(ws)  # sanity: no truncated/sibling ids
