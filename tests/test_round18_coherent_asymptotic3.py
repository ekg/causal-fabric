"""Tests for Round-18 lane round18_coherent_asymptotic3."""

from __future__ import annotations

import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_asymptotic3 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / 'experiments' / 'round18_coherent_asymptotic3'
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


def _chi(p, a):
    return -1 if bin(p & a).count('1') % 2 else 1


def _phase(kind, m, a, b):
    if kind == 'trivial':
        return 1
    s = 1
    for j in range(m // 2):
        if ((a >> (2 * j + 1)) & 1) and ((b >> (2 * j)) & 1):
            s = -s
    return s


def _terms(kind, m):
    N = 1 << m
    return [(a, b, a ^ b, a ^ b, _phase(kind, m, a, b))
            for a in range(N) for b in range(N)]


def _contract_sparse(maps, terms, r):
    out = {}
    for (a, b, c, d, w) in terms:
        cols = [[(j, maps[i][j][x]) for j in range(r) if maps[i][j][x] != 0]
                for i, x in enumerate((a, b, c, d))]
        if any(not cc for cc in cols):
            continue
        for j0, v0 in cols[0]:
            for j1, v1 in cols[1]:
                w01 = v0 * v1 * w
                for j2, v2 in cols[2]:
                    w012 = w01 * v2
                    for j3, v3 in cols[3]:
                        key = (j0, j1, j2, j3)
                        out[key] = out.get(key, Fraction(0)) + w012 * v3
    return {k: v for k, v in out.items() if v != 0}


def _target(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


def _rmax(N2):
    r = 0
    while 2 * (r + 1) ** 2 - (r + 1) <= N2:
        r += 1
    return r


# ---------------------------------------------------------------------------
# schema / manifest / determinism / hygiene / claims
# ---------------------------------------------------------------------------

def test_results_schema_and_manifest_hashes():
    assert RESULTS['lane'] == 'round18_coherent_asymptotic3'
    assert RESULTS['owner'] == 'round18-coherent-asymptotic3'
    assert RESULTS['round'] == 18
    assert RESULTS['prefix'] == 'R18CA3-'
    assert RESULTS['base_commit'] == '645964e'
    assert RESULTS['command'] == (
        'python3 -m experiments.round18_coherent_asymptotic3.run_all')
    assert RESULTS['test_command'] == (
        'python3 -m pytest -q tests/test_round18_coherent_asymptotic3.py')
    assert RESULTS['check_count'] == 12
    assert RESULTS['failure_count'] == 0
    assert RESULTS['all_checks_pass'] is True
    assert RESULTS['check_names'] == [
        'sources_and_startup_provenance',
        'target_and_constant_exact_arithmetic',
        'monomial_box_tcsf_equivalence',
        'monomial_rate_theorem',
        'strassen_support_functional_identity',
        'quantum_functional_constant_four',
        'balanced_coset_pair_no_go',
        'two_sided_character_singleton_lemma',
        'rate_and_exponent_conversion',
        'frontier_and_witness_ledger',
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
    assert MANIFEST['check_count'] == 12
    assert MANIFEST['claim_count'] == 12
    assert MANIFEST['prefix'] == 'R18CA3-'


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
    assert 'from experiments.round18_coherent_asymptotic3 import' in test_src
    assert not re.search(
        r'from\s+experiments\.round(17|18)_(?!coherent_asymptotic3)', test_src)


def test_claims_schema():
    lines = (LANE / 'claims.tsv').read_text().splitlines()
    header = lines[0].split('\t')
    assert header == [
        'id', 'claim', 'status', 'evidence', 'source', 'assumptions',
        'strongest_objection', 'owner', 'round',
    ]
    rows = [ln.split('\t') for ln in lines[1:] if ln.strip()]
    assert len(rows) == 12
    expected_ids = [f'R18CA3-{i:02d}' for i in range(1, 13)]
    assert [r[0] for r in rows] == expected_ids
    allowed = {
        'proved', 'independently reproduced', 'conjectural', 'refuted',
        'open', 'scoped_structured_no_go',
    }
    for row in rows:
        assert len(row) == 9
        assert all(cell.strip() for cell in row)
        assert row[0].startswith('R18CA3-')
        assert row[2] in allowed
        assert row[7] == 'round18-coherent-asymptotic3'
        assert row[8] == '18'


# ---------------------------------------------------------------------------
# independent exact certificates
# ---------------------------------------------------------------------------

def test_independent_targets_constants_and_rmax():
    targets = [_target(n) for n in range(1, 13)]
    assert targets == [4, 13, 46, 163, 582, 2076, 7415, 26483,
                       94586, 337826, 1206594, 4309533]
    for n, r in enumerate(targets, start=1):
        assert (16 ** n) * (r ** 3) > 729 ** n
        assert (16 ** n) * ((r - 1) ** 3) <= 729 ** n
    rmax_n = [_rmax((4 ** n) ** 2) for n in range(1, 9)]
    assert rmax_n == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    rmax_m = [_rmax((2 ** m) ** 2) for m in range(1, 9)]
    assert rmax_m == [1, 3, 5, 11, 22, 45, 90, 181]
    # constants: c = theta^2, c^3 = 729/16, theta^3 = 27/4
    assert Fraction(729, 16) == Fraction(27, 4) ** 2
    assert Fraction(729, 16) > 27 and Fraction(729, 16) < 64
    assert Fraction(27, 4) == Fraction(3, 2) ** 3 * 2  # min at rho = 1/2
    assert 4 < Fraction(27, 4)  # 2^{2/3} < theta


def test_independent_monomial_box_values():
    # box contractions at m = 2 (r = 2) and m = 4 (r = 6) for both twists
    boxes = [
        (2, [0, 1], [0, 2], [0, 3], 2),
        (4, [0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
         [0, 3, 5, 7, 10, 11], 6),
    ]
    for m, A, B, C, r in boxes:
        for kind in ('trivial', 'pauli'):
            SA, SB, SC = set(A), set(B), set(C)
            inside = [(a, b, c, w) for (a, b, c, d, w) in _terms(kind, m)
                      if a in SA and b in SB and c in SC]
            assert len(inside) == r
            assert len({t[0] for t in inside}) == r
            assert len({t[1] for t in inside}) == r
            assert len({t[2] for t in inside}) == r
            maps = [[[Fraction(0)] * (1 << m) for _ in range(r)]
                    for _ in range(4)]
            for j, (a, b, c, w) in enumerate(inside):
                maps[0][j][a] = Fraction(1)
                maps[1][j][b] = Fraction(1)
                maps[2][j][c] = Fraction(1)
                maps[3][j][c] = Fraction(1, w)
            out = _contract_sparse(maps, _terms(kind, m), r)
            assert out == {(j, j, j, j): Fraction(1) for j in range(r)}
    # m = 3 exhaustion: no valid coordinate box of size 3
    G = list(range(1, 8))
    cases = 0
    valid = 0
    for i in range(len(G)):
        for j in range(i + 1, len(G)):
            A2 = [G[i], G[j]]
            rest = [x for x in G if x not in A2]
            for p in range(len(rest)):
                for q in range(p + 1, len(rest)):
                    B2 = [rest[p], rest[q]]
                    rest2 = [x for x in rest if x not in B2]
                    for s in range(len(rest2)):
                        for t in range(s + 1, len(rest2)):
                            C2 = [rest2[s], rest2[t]]
                            cases += 1
                            A, B, C = [0] + A2, [0] + B2, [0] + C2
                            inside = [(a, b, c) for (a, b, c, d, w)
                                      in _terms('trivial', 3)
                                      if a in set(A) and b in set(B)
                                      and c in set(C)]
                            if (len(inside) == 3
                                    and len({x[0] for x in inside}) == 3
                                    and len({x[1] for x in inside}) == 3
                                    and len({x[2] for x in inside}) == 3):
                                valid += 1
    assert cases == 630
    assert valid == 0
    rec = RESULTS['checks']['checks']['monomial_box_tcsf_equivalence']
    assert rec['exact_values']['T1'] == 1
    assert rec['exact_values']['T2'] == 2
    assert rec['exact_values']['T3'] == 2
    assert rec['exact_values']['T4'] == 6
    assert rec['box_m3_exhaustion']['cases_checked'] == 630
    assert rec['box_m3_exhaustion']['valid_r3_boxes'] == 0


def test_independent_monomial_rate_binomial_certificate():
    # 4^k C(3k,k) <= 27^k, i.e. C(3k,k)^{1/(3k)} <= theta = 3/2^{2/3}
    for k in range(1, 13):
        assert (4 ** k) * math.comb(3 * k, k) <= 27 ** k
    # all-m exact certificate 2^{m-k} C(m,k) <= 3^m, k = floor(m/3)
    for m in range(1, 25):
        k = m // 3
        assert (2 ** (m - k)) * math.comb(m, k) <= 3 ** m
    assert (4 ** 1) * math.comb(3, 1) == 12 <= 27
    assert (4 ** 2) * math.comb(6, 2) == 240 <= 729
    rec = RESULTS['checks']['checks']['monomial_rate_theorem']
    assert rec['min_cap_exceptions'] == [12]
    assert rec['kleinberg_exceptions_n_ge_7'] == [9, 12]
    # box rate: T(2n) <= 6 C(2n, floor(2n/3)); sample check at n = 7
    K7 = 6 * math.comb(14, 4)
    assert K7 == 6006 < 7415 == _target(7)


def test_independent_marginals_and_functionals():
    # single-party marginals rho_j = I/N over Q for n = 1, 2, both twists
    for kind in ('trivial', 'pauli'):
        for m in (2, 4):
            N = 1 << m
            terms = _terms(kind, m)
            for party in range(4):
                groups = {}
                for (a, b, c, d, w) in terms:
                    tup = (a, b, c, d)
                    key = tuple(tup[i] for i in range(4) if i != party)
                    groups.setdefault(key, []).append((tup[party], w))
                rho = [[Fraction(0)] * N for _ in range(N)]
                for key, entries in groups.items():
                    for i, w1 in entries:
                        for j, w2 in entries:
                            rho[i][j] += Fraction(w1 * w2, N * N)
                for i in range(N):
                    for j in range(N):
                        want = Fraction(1, N) if i == j else Fraction(0)
                        assert rho[i][j] == want
    # support marginals uniform on N labels -> H_theta = log2 N = m bits
    for m in (2, 4):
        N = 1 << m
        terms = _terms('trivial', m)
        for party in range(4):
            counts = {}
            for t in terms:
                counts[t[party]] = counts.get(t[party], 0) + 1
            assert len(counts) == N
            assert set(counts.values()) == {N}
    rec = RESULTS['checks']['checks']['quantum_functional_constant_four']
    assert all(r['F_theta'] == 4 ** r['n'] for r in rec['theta_rows'])
    rec2 = RESULTS['checks']['checks']['strassen_support_functional_identity']
    assert all(r['zeta_theta'] == r['N'] for r in rec2['theta_rows'])


def test_independent_balanced_coset_inversion_and_hyperplane():
    for s in (1, 2, 3):
        r = 1 << s
        W = [[Fraction(_chi(p, a)) for a in range(r)] for p in range(r)]
        W2 = [[sum(W[i][k] * W[k][j] for k in range(r))
               for j in range(r)] for i in range(r)]
        for i in range(r):
            for j in range(r):
                assert W2[i][j] == (r if i == j else 0)
        # forced M_q = (1/r) sum_u chi_q(u) c_u E_uu has rank r > 1
        c = [Fraction(u + 1) for u in range(r)]
        for q in range(r):
            M = [[Fraction(0)] * r for _ in range(r)]
            for u in range(r):
                M[u][u] = Fraction(_chi(q, u)) * c[u] / r
            assert _rank(M) == r
            assert r > 1
    # I + D_delta diagonal pattern 2,0,2,0,... of rank N/2
    for m in (2, 3, 4):
        N = 1 << m
        diag = [1 + _chi(p, 1) for p in range(N)]
        assert set(diag) <= {0, 2}
        assert sum(1 for x in diag if x != 0) == N // 2
    rec = RESULTS['checks']['checks']['balanced_coset_pair_no_go']
    assert rec['n8_tight_certificate']['contraction_is_unit'] is True
    assert rec['n8_tight_certificate']['differences_constant'] is False
    assert rec['n4_coset_certificate']['weights_balanced_per_class'] is False


def test_independent_sign_matrix_two_sided_lemma():
    # r = 2: all 16 sign matrices; singular -> left kernel identity;
    # invertible -> forced diagonal family infeasible
    singular = 0
    invertible = 0
    for mask in range(1 << 4):
        W = [[Fraction(1) if (mask >> (i * 2 + j)) & 1 else Fraction(-1)
              for j in range(2)] for i in range(2)]
        det = W[0][0] * W[1][1] - W[0][1] * W[1][0]
        if det == 0:
            singular += 1
        else:
            invertible += 1
            inv = [[W[1][1] / det, -W[0][1] / det],
                   [-W[1][0] / det, W[0][0] / det]]
            ranks = []
            for p in range(2):
                M = [[Fraction(0)] * 2 for _ in range(2)]
                for j in range(2):
                    M[j][j] = Fraction(j + 1) * inv[p][j]
                ranks.append(_rank(M))
            assert not all(rk <= 1 for rk in ranks)
    assert singular == 8 and invertible == 8
    rec = RESULTS['checks']['checks']['two_sided_character_singleton_lemma']
    assert rec['sign_matrix_certificates']['r2']['matrices'] == 16
    assert rec['sign_matrix_certificates']['r2']['left_kernel_identity_ok'] is True
    assert rec['sign_matrix_certificates']['r2'][
        'forced_rank_le_one_infeasible'] is True
    assert rec['sign_matrix_certificates']['r3']['matrices'] == 512
    assert rec['sign_matrix_certificates']['r3']['singular'] == 320
    assert rec['sign_matrix_certificates']['r3']['invertible'] == 192
    # boxes have full character span t = N >= r + 1
    for m, subset in ((2, [0, 1]), (4, [0, 1, 2, 4, 8, 15])):
        N = 1 << m
        for p in range(N):
            vec = [_chi(p, a) for a in subset]
            assert any(x != 0 for x in vec)
        assert N >= len(subset) + 1


def test_independent_rate_conversion_and_tables():
    assert 4 ** 4 == 256 > 216 == 6 ** 3       # 4^{1/3} > 6^{1/4}
    assert 4 ** 5 == 1024 > 512 == 8 ** 3      # 4^{1/3} > 8^{1/5}
    assert 4 < Fraction(27, 4)                 # 2^{2/3} < theta
    assert 16 < Fraction(729, 16)              # 2^{4/3} < c
    rec = RESULTS['checks']['checks']['rate_and_exponent_conversion']
    assert rec['certified_rate_lower_bounds']['best']['tag'] == 'm3'
    assert rec['certified_rate_lower_bounds']['best']['value'] == 4
    triv = [2, 6, 16, 36, 96, 256, 576, 1536]
    pauli = [2, 6, 12, 36, 72, 216, 432, 1296]
    assert rec['n_tower_lower_bounds_trivial'] == triv
    assert rec['n_tower_lower_bounds_pauli'] == pauli
    # m-tower lower bounds satisfy product supermultiplicativity
    lower = {1: 1, 2: 2, 3: 4, 4: 6}
    for m in range(2, 10):
        cand = [lower[a] * lower[m - a] for a in range(1, m)
                if m - a in lower]
        best = max(cand) if cand else 0
        if best > lower.get(m, 0):
            lower[m] = best
    assert [lower[m] for m in range(1, 10)] == [1, 2, 4, 6, 8, 16, 24, 36, 64]


def test_independent_frontier_and_witness_tables():
    targets = [_target(n) for n in range(1, 9)]
    triv_upper = []
    pauli_upper = []
    for n in range(1, 9):
        N = 4 ** n
        rm = _rmax(N * N)
        pq = 2 ** (n - 1) * (2 ** n + 1) - 1
        triv_upper.append(min(N - 1, rm, N - 2))
        pauli_upper.append(min(N - 1, rm, N - 2, pq))
    assert triv_upper == [2, 11, 45, 181, 724, 2896, 11585, 46341]
    assert pauli_upper == [2, 9, 35, 135, 527, 2079, 8255, 32895]
    assert [triv_upper[n - 1] < targets[n - 1] for n in (1, 2, 3)] == [True] * 3
    assert triv_upper[3] > targets[3] == 163
    assert pauli_upper[5] > targets[5] == 2076 and pauli_upper[5] - 2076 == 3
    # witness conditions
    for n, tgt in ((4, 163), (6, 2076)):
        N = 4 ** n
        assert 2 * tgt * tgt - tgt <= N * N            # crossing feasible
        assert (N + 2) // 3 < tgt                       # non-monomial
        assert N // 2 < tgt                             # not diagonal class
        assert 2 * tgt - N > 0                          # diagonal excess
    rec = RESULTS['checks']['checks']['frontier_and_witness_ledger']
    assert rec['open_target_status']['T_trivial_n4_target_163'].startswith('open')
    assert rec['open_target_status']['T_pauli_n6_target_2076'].startswith('open')


def test_independent_sources_and_provenance_fields():
    rec = RESULTS['checks']['checks']['sources_and_startup_provenance']
    assert rec['startup_web_search']['web_search_response_ids'] == [
        'my11iile0u8tfr']
    assert set(rec['startup_web_search']['fetch_content_response_ids']) == {
        'my11iu7fntepsf', 'my11iufkpzf7fq', 'my11j2t33rwxbu',
        'my11n24pcrduf1'}
    ids = [s['id'] for s in rec['sources']]
    assert ids == ['CVZ18', 'KLEINBERG16', 'KSS18', 'KMZ20',
                   'COMMITTED_SIBLINGS']
    assert len(rec['quotes_sha256']) == 17
    assert all(len(v) == 64 for v in rec['quotes_sha256'].values())
    posts = (ROOT / 'experiments' / 'round18_coherent_asymptotic3' /
             'notes.md').read_text()
    for rid in ['my11iile0u8tfr', 'my11iu7fntepsf', 'my11iufkpzf7fq',
                'my11j2t33rwxbu', 'my11n24pcrduf1']:
        assert rid in posts
    rec2 = RESULTS['checks']['checks']['caps_fields_scope']
    assert rec2['caps']['box_contractions_m_max'] == 4
    assert rec2['caps']['sign_matrices_checked'] == 528
    assert rec2['fields']['no_floating_point'] is True
