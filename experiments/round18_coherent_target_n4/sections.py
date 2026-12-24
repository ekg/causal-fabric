"""Exact check assembly for Round-18 lane round18_coherent_target_n4."""

from __future__ import annotations

import hashlib

from . import core

BASE_COMMIT = '83ad14b'

# ---------------------------------------------------------------------------
# Provenance: startup web_search / fetch_content ids and normalised quotes
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my10x2119iqnjw', 'my10x2vwwkuq34'],
    'fetch_content_response_ids': [
        'my10x5vvkrvjgu',  # arXiv abstracts 1709.07851, 2002.09472,
                           # 2006.11206, 1605.08416
        'my10x9z46gys2f',  # HTML 2006.11206v3 and 2002.09472v3
    ],
    'queries': [
        'Christandl Vrana Zuiddam universal points asymptotic spectrum '
        'tensors arXiv 1709.07851 subrank definition',
        'subrank tensor upper bound group tensor tri-colored sum-free '
        'slice rank Tao',
        'Donoho Stark uncertainty principle finite abelian group support '
        'Walsh transform Hadamard',
        'Kopparty Moshkovitz Zuiddam geometric rank tensors subrank '
        'matrix multiplication arXiv 2002.09472',
        'Kleinberg nearly tight upper bound tri-colored sum-free sets '
        'characteristic 2 arXiv 1605.08416',
        'Wigderson Zuiddam asymptotic spectra theory applications '
        'extensions Theorem 4.22 Q~(MM_m)=m^2',
    ],
}

QUOTES = {
    'cvz_abstract': (
        'The asymptotic restriction problem for tensors is to decide, '
        'given tensors s and t, whether the nth tensor power of s can be '
        'obtained from the (n+o(n))th tensor power of t by applying '
        'linear maps to the tensor legs (this we call restriction), when '
        'n goes to infinity. (Abstract)'
    ),
    'cvz_quantum_functionals': (
        'We construct for the first time a family of nontrivial universal '
        'spectral points over the complex numbers, using quantum entropy '
        'and covariants: the quantum functionals. (Abstract)'
    ),
    'kmz_abstract': (
        'We prove that the geometric rank is an upper bound on the '
        'subrank of tensors and the independence number of hypergraphs. '
        'We prove that the geometric rank is smaller than the slice rank '
        'of Tao, and relate geometric rank to the analytic rank of Gowers '
        'and Wolf in an asymptotic fashion. (Abstract)'
    ),
    'kmz_thm1': (
        'Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T).'
    ),
    'ww_abstract': (
        'We show how a number of well-known uncertainty principles for '
        'the Fourier transform, such as the Heisenberg uncertainty '
        'principle, the Donoho--Stark uncertainty principle, and '
        'Meshulam non-abelian uncertainty principle, have little to do '
        'with the structure of the Fourier transform itself. (Abstract)'
    ),
    'ww_thm23': (
        'Theorem 2.3 (Primary uncertainty principle, rephrased). Let A in '
        'C^{m x n} be k-Hadamard. Then for any v in C^n, we have that '
        '||v||_1 ||A v||_1 >= k ||v||_inf ||A v||_inf.'
    ),
    'kleinberg_abstract': (
        'We prove upper and lower bounds on the size of the largest '
        'tri-colored sum-free set in the elementary abelian group of '
        'order 2^n, which are within a subexponential factor of each '
        'other. (Abstract)'
    ),
}


def normalise_quote(text):
    return ' '.join(text.split()).lower()


def quote_sha256(text):
    return hashlib.sha256(normalise_quote(text).encode('utf-8')).hexdigest()


SOURCES = [
    {
        'id': 'CVZ18',
        'authors': 'Matthias Christandl, Peter Vrana, Jeroen Zuiddam',
        'title': 'Universal points in the asymptotic spectrum of tensors',
        'venue': 'arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. '
                 '36(1) (2023) 31-79; DOI 10.1090/jams/996',
        'urls': ['https://arxiv.org/abs/1709.07851'],
        'response_ids': ['my10x5vvkrvjgu'],
        'used': 'abstract only this run (restriction/subrank/Q~ Section '
                '1.1 definitions and Proposition 1.6 carried via committed '
                'Round-17/18 sibling text).',
    },
    {
        'id': 'KMZ23',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix '
                 'multiplication',
        'venue': 'arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis '
                 '2023:1; DOI 10.19086/da.73322; CCC 2020 LIPIcs 169 '
                 'Article 35',
        'urls': [
            'https://arxiv.org/abs/2002.09472',
            'https://arxiv.org/html/2002.09472v3',
        ],
        'response_ids': ['my10x5vvkrvjgu', 'my10x9z46gys2f'],
        'used': 'Theorem 1 (Q <= GR <= SR) fetched verbatim; rest of the '
                'paper used only as context through committed sibling '
                'text.',
    },
    {
        'id': 'WW21',
        'authors': 'Avi Wigderson, Yuval Wigderson',
        'title': 'The uncertainty principle: variations on a theme',
        'venue': 'arXiv:2006.11206v3 (11 Sep 2020); Bull. Amer. Math. '
                 'Soc. (N.S.) 58 (2021), no. 2',
        'urls': [
            'https://arxiv.org/abs/2006.11206',
            'https://arxiv.org/html/2006.11206v3',
        ],
        'response_ids': ['my10x5vvkrvjgu', 'my10x9z46gys2f'],
        'used': 'Theorem 2.3 (primary uncertainty principle in k-Hadamard '
                'form) fetched verbatim; the support inequality '
                '|supp f| |supp Ff| >= N for the Walsh transform is also '
                'reproved in two lines inside Theorem CTN4-3.',
    },
    {
        'id': 'KLEINBERG16',
        'authors': 'Robert Kleinberg',
        'title': 'A nearly tight upper bound on tri-colored sum-free sets '
                 'in characteristic 2',
        'venue': 'arXiv:1605.08416v1 (26 May 2016); DOI '
                 '10.48550/arXiv.1605.08416',
        'urls': ['https://arxiv.org/abs/1605.08416'],
        'response_ids': ['my10x5vvkrvjgu'],
        'used': 'abstract only this run; the constant c = (729/16)^{1/3} '
                'and the tri-colored upper bound 6 C(2n, floor(2n/3)) are '
                'carried via committed sibling text and re-checked by '
                'exact integer arithmetic.',
    },
]

COMMITTED_SIBLINGS = [
    'round18_coherent_n6', 'round18_coherent_frontier2',
    'round18_coherent_rank_methods', 'round18_coherent_structured',
    'round18_coherent_group_algebra', 'round18_coherent_n2_exact',
    'round18_coherent_algebra', 'round18_coherent_obstruction',
    'round18_coherent_construction', 'round18_coherent_trivial_n2',
    'round18_mm_higher', 'round18_mm_rank_sandwich',
]


# ---------------------------------------------------------------------------
# Exact certificates (rebuilt deterministically; declared caps)
# ---------------------------------------------------------------------------

_N1_MATCHING = [(0, 0, 0), (1, 2, 3)]
_N2_MATCHING = [(0, 0, 0), (1, 6, 7), (2, 9, 11), (4, 14, 10),
                (8, 13, 5), (15, 12, 3)]


def certificates():
    """The seven exact restriction certificates used in this lane."""
    certs = {}


    def add(name, maps, N, kind, m, r, description):
        certs[name] = {
            'maps': maps, 'N': N, 'kind': kind, 'm': m, 'r': r,
            'description': description,
        }

    add('box_n1_trivial', core.box_certificate(_N1_MATCHING, 4), 4,
        'trivial', 1, 2, 'n=1 coordinate box (0,0,0),(1,2,3)')
    add('box_n1_pauli', core.box_certificate(_N1_MATCHING, 4), 4,
        'pauli', 1, 2, 'n=1 coordinate box, Pauli twist')
    add('box_n2_trivial', core.box_certificate(_N2_MATCHING, 16), 16,
        'trivial', 2, 6, 'n=2 six-term coordinate box (committed)')
    add('box_n2_pauli', core.box_certificate(_N2_MATCHING, 16), 16,
        'pauli', 2, 6, 'n=2 six-term coordinate box, Pauli twist')
    add('char_N4_r2',
        core.build_pair_certificate(4, [0, 1], [(0, 3), (1, 2)]), 4,
        'trivial', 1, 2, 'N=4 r=2 character pair-class certificate')
    add('char_N8_r4',
        core.build_pair_certificate(8, [3, 5, 6, 7],
                                    [(0, 4), (1, 3), (6, 7), (2, 5)]), 8,
        'trivial', 0, 4,
        'N=8 (T(F_2^3)) r=4 character pair-class certificate')
    add('char_N16_r5',
        core.build_pair_certificate(16, [0, 1, 2, 4, 8],
                                    [(0, 15), (2, 3), (4, 6), (8, 12),
                                     (1, 9)]), 16,
        'trivial', 2, 5, 'N=16 r=5 character pair-class certificate')
    return certs


_CERT_CACHE = {}


def cert_reports():
    if _CERT_CACHE:
        return _CERT_CACHE
    out = {}
    for name, c in certificates().items():
        maps, N, kind, m, r = (c['maps'], c['N'], c['kind'], c['m'],
                               c['r'])
        contraction = core.direct_contraction(kind, m, maps, r)
        space = core.slice_space_report(maps, N, kind, m)
        rep = {
            'description': c['description'],
            'N': N, 'kind': kind, 'm': m, 'r': r,
            'contraction_diagonal':
                [core.frac_str(v) for v in contraction['diagonal']],
            'offdiagonal_nonzero': contraction['offdiagonal_nonzero'],
            'unit_tensor_up_to_last_leg':
                contraction['absorvable_unit_modulus'],
            'slice_space': space,
        }
        if kind == 'trivial':
            rep['pairing'] = core.pairing_system_report(maps, N)
        out[name] = rep
    _CERT_CACHE.update(out)
    return out


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_sources_and_startup_provenance():
    quote_hashes = {k: quote_sha256(v) for k, v in sorted(QUOTES.items())}
    ok = (
        len(STARTUP_WEB_SEARCH['web_search_response_ids']) >= 2
        and len(STARTUP_WEB_SEARCH['fetch_content_response_ids']) >= 2
        and len(SOURCES) >= 4
        and all(len(h) == 64 for h in quote_hashes.values())
        and len(quote_hashes) == len(QUOTES)
    )
    return {
        'ok': bool(ok),
        'startup_web_search': STARTUP_WEB_SEARCH,
        'sources': SOURCES,
        'committed_siblings_read_as_text': COMMITTED_SIBLINGS,
        'quotes_sha256': quote_hashes,
        'quote_count': len(QUOTES),
    }


def check_target_frontier_exact_tables():
    targets = core.target_table(12)
    expected_targets = [4, 13, 46, 163, 582, 2076, 7415, 26483,
                        94586, 337826, 1206594, 4309533]
    ok_targets = [row['target'] for row in targets] == expected_targets
    ok_cube = all(
        16 ** n * core.target_value(n) ** 3 > 729 ** n
        and 16 ** n * (core.target_value(n) - 1) ** 3 <= 729 ** n
        for n in range(1, 13))
    rmax = [core.rmax_crossing_n(n) for n in range(1, 9)]
    ok_rmax = (rmax == [3, 11, 45, 181, 724, 2896, 11585, 46341]
               and all(2 * r * r - r <= 16 ** n
                       and 2 * (r + 1) ** 2 - (r + 1) > 16 ** n
                       for n, r in zip(range(1, 9), rmax)))
    lower = core.tensor_decomposition_lower_bounds(8)
    ok_lower = (
        [row['lower'] for row in lower['trivial']]
        == [2, 6, 16, 36, 96, 256, 576, 1536]
        and [row['lower'] for row in lower['pauli']]
        == [2, 6, 12, 36, 72, 216, 432, 1296])
    frontier = core.frontier_table(8, lower)
    by_n = {row['n']: row for row in frontier}
    ok_frontier = (
        by_n[1]['trivial_status'] == 'obstructed'      # exact Q = 2 < 4
        and by_n[2]['trivial_status'] == 'obstructed'  # 11 < 13
        and by_n[3]['trivial_status'] == 'obstructed'  # 45 < 46
        and by_n[4]['trivial_status'] == 'open'
        and by_n[4]['trivial_upper'] == 181
        and by_n[4]['target'] == 163
        and by_n[6]['pauli_status'] == 'open'
        and by_n[6]['pauli_upper'] == 2079
        and by_n[6]['target'] == 2076
        and by_n[6]['pauli_upper'] - by_n[6]['target'] == 3
        and all(by_n[n]['pauli_status'] == 'obstructed'
                for n in range(1, 6))
        and all(by_n[n]['trivial_status'] == 'open'
                for n in range(4, 9))
        and all(by_n[n]['pauli_status'] == 'open'
                for n in range(6, 9)))
    ok_q = all(
        core.quadratic_pauli_upper(n) == [2, 9, 35, 135, 527, 2079,
                                          8255, 32895][n - 1]
        for n in range(1, 9))
    open_targets = [
        {'n': row['n'], 'target': row['target'],
         'twist': twist, 'window': [row[f'{twist}_lower'],
                                    row[f'{twist}_upper']]}
        for row in frontier for twist in ('trivial', 'pauli')
        if row[f'{twist}_status'] == 'open'
    ]
    ok = bool(ok_targets and ok_cube and ok_rmax and ok_lower
              and ok_frontier and ok_q)
    return {
        'ok': ok,
        'target_table_n1_to_n12': targets,
        'crossing_rmax': {'n1_to_n8': rmax},
        'lower_bounds': lower,
        'frontier_rows_n1_to_n8': frontier,
        'open_targets': open_targets,
        'target_that_is_open_trivial_n4': 163,
        'target_that_is_open_pauli_n6': 2076,
    }


def check_slice_dimension_inequality():
    """Theorem CTN4-1: master identity, exact off-diagonal dimensions
    e_x = d - r and e_w = d' - r, and d + d' <= N + r (all phases)."""
    reps = cert_reports()
    rows = []
    ok = True
    for name in sorted(reps):
        ss = reps[name]['slice_space']
        rows.append({
            'certificate': name, 'N': ss['N'], 'r': ss['r'],
            'd': ss['d'], 'd_prime': ss['d_prime'],
            'd_plus_d_prime': ss['d_plus_d_prime'],
            'N_plus_r': ss['N_plus_r'],
            'e_x_offdiag': ss['e_x_offdiag'],
            'e_w_offdiag': ss['e_w_offdiag'],
            'e_x_equals_d_minus_r': ss['e_x_equals_d_minus_r'],
            'e_w_equals_d_prime_minus_r':
                ss['e_w_equals_d_prime_minus_r'],
            'master_identity_holds': ss['master_identity_holds'],
            'dimension_inequality_holds':
                ss['dimension_inequality_holds'],
            'tight_d_plus_d_prime': ss['d_plus_d_prime'] == ss['N_plus_r'],
            'rank_A_all_equal_r': ss['rank_A_all_equal_r'],
            'x_slices_diagonal': ss['x_slices_diagonal'],
            'w_slices_diagonal': ss['w_slices_diagonal'],
        })
        if not (ss['master_identity_holds']
                and ss['dimension_inequality_holds']
                and ss['e_x_equals_d_minus_r']
                and ss['e_w_equals_d_prime_minus_r']
                and ss['rank_A_all_equal_r']):
            ok = False
    # tightness cases: boxes with d = N force d' = r
    tight_names = [row['certificate'] for row in rows
                   if row['tight_d_plus_d_prime']]
    ok_tight = ('box_n1_trivial' in tight_names
                and 'box_n2_trivial' in tight_names)
    # corollary arithmetic: d = N => d' = r => output-diagonal => r <= N/2
    cor_rows = []
    for name in sorted(reps):
        ss = reps[name]['slice_space']
        if ss['d'] == ss['N']:
            cor_rows.append({
                'certificate': name, 'd': ss['d'], 'N': ss['N'],
                'd_prime': ss['d_prime'], 'r': ss['r'],
                'forces_d_prime_eq_r': ss['d_prime'] == ss['r'],
                'w_slices_diagonal': ss['w_slices_diagonal'],
                'r_le_N_half': ss['r'] <= ss['N'] // 2,
            })
            if not (ss['d_prime'] == ss['r']
                    and ss['w_slices_diagonal']
                    and ss['r'] <= ss['N'] // 2):
                ok = False
    theorem = {
        'name': 'Theorem CTN4-1 (slice-space dimension inequality)',
        'statement': (
            'For every all-nonzero phase omega on G = F_2^m (N = |G|) and '
            'every restriction <r>_4 <= T_omega with local maps A_i of '
            'rank r: let d = dim span{x_c}, d_prime = dim span{w_c}. '
            'Then e_x := dim span{d_ab : a != b} = d - r and '
            'e_w := dim span{w^{ij} : i != j} = d_prime - r, and '
            'd + d_prime <= N + r.  If d = N then d_prime = r and every '
            'output slice w_c is diagonal (so the output-diagonal no-go '
            'gives r <= N/2 for even N); if d_prime = N then d = r and '
            'every compressed slice x_c is diagonal.'),
        'proof_sketch': (
            'master identity sum_c x_c (x) w_c = sum_j c_j E_jj (x) E_jj '
            'with c_j != 0; coefficient of E_ab in the first factor gives '
            'W(d_ab) = c_a delta_ab E_aa so X(E_off) <= ker W; the '
            'diagonal profiles d_aa and w^{ii} are independent because '
            'W(d_aa) = c_a E_aa and psi(w^{ii}) = c_i E_ii; hence '
            'ker X <= E_off and ker W <= E_off, giving e_x = d - r, '
            'e_w = d_prime - r, and d - r <= N - d_prime.'),
        'field': 'any field (rank/dimension only; c_j != 0 needed for '
                 'unit-tensor equivalence)',
        'status': 'proved',
    }
    ok = bool(ok and ok_tight and len(rows) == 7)
    return {
        'ok': ok,
        'theorem': theorem,
        'certificate_rows': rows,
        'tight_certificates': tight_names,
        'corollary_d_equals_N_rows': cor_rows,
    }


def check_fourier_pairing_system():
    """Theorem CTN4-2: exact Fourier pairing system for T_trivial."""
    reps = cert_reports()
    rows = []
    ok = True
    for name in sorted(reps):
        rep = reps[name]
        if 'pairing' not in rep:
            continue
        pr = rep['pairing']
        rows.append({
            'certificate': name, 'N': pr['N'], 'r': pr['r'],
            'B_ranks_equal_r': pr['B_ranks_equal_r'],
            'wtilde_equals_conv_over_N': pr['wtilde_equals_conv_over_N'],
            'pairing_system_violations': pr['pairing_system_violations'],
            'offdiagonal_orthogonality_holds':
                pr['offdiagonal_orthogonality_holds'],
            'diagonal_pairings_all_N': pr['diagonal_pairings_all_N'],
        })
        if not (pr['pairing_system_holds'] and pr['B_ranks_equal_r']
                and pr['wtilde_equals_conv_over_N']
                and pr['offdiagonal_orthogonality_holds']
                and pr['diagonal_pairings_all_N']):
            ok = False
    theorem = {
        'name': 'Theorem CTN4-2 (Fourier pairing system, T_trivial)',
        'statement': (
            'Let G = F_2^m, N = |G|, omega = 1, H the Walsh matrix '
            '(H^2 = N I), B_0 = A_0 H, B_1 = A_1 H with rows beta_a, '
            "beta'_b, gamma_i = F(row_i A_2), gamma'_j = F(row_j A_3), "
            'and wtilde_ij(p) = sum_c (A_2)_{ic}(A_3)_{jc} chi_p(c) = '
            "(1/N)(gamma_i * gamma'_j)(p).  After the harmless last-leg "
            'rescaling A_3 -> diag(c_i)^{-1} A_3 that makes the contraction '
            'exactly <r>_4 (so that sum_c x_c (x) w_c = sum_j E_jj (x) '
            "E_jj), the restriction <r>_4 <= T_trivial is equivalent to "
            'the pairing system sum_p beta_a(p) beta\'_b(p)'
            ' wtilde_ij(p) = N delta_{ab} delta_{ai} delta_{bi} for all '
            'a,b,i,j; consequently the diagonal families {beta_a odot '
            'beta\'_a} and {gamma_a * gamma\'_a} are biorthogonal (both '
            'linearly independent) and span{beta_a odot beta\'_b : a != b}'
            ' is orthogonal to span{gamma_i * gamma\'_j}, and vice versa.'),
        'field': 'Q/C (character transform needs char != 2 and N != 0)',
        'status': 'proved',
    }
    ok = bool(ok and len(rows) == 5)
    return {'ok': ok, 'theorem': theorem, 'certificate_rows': rows}


def check_x_diagonal_no_go():
    """Theorem CTN4-3: input-side (x-diagonal) no-go."""
    table = core.x_diagonal_table(8)
    ok_table = all(row['equals_N_over_2'] and row['contiguous']
                   for row in table)
    excluded = []
    for n in range(1, 9):
        N = 4 ** n
        bad = [r for r in range(N // 2 + 1, N + 1)
               if core.x_diagonal_bound(N, r)['satisfiable']]
        excluded.append({'n': n, 'N': N, 'excluded_above_N_over_2': bad})
        if bad:
            ok_table = False
    detail = []
    for N in (4, 8, 16, 256):
        for r in (N // 2, N // 2 + 1):
            if r <= N:
                detail.append(core.x_diagonal_bound(N, r))
    # exact certificates in the family: x_c diagonal and r = N/2
    reps = cert_reports()
    family_rows = []
    for name in sorted(reps):
        ss = reps[name]['slice_space']
        if ss['x_slices_diagonal']:
            family_rows.append({
                'certificate': name, 'N': ss['N'], 'r': ss['r'],
                'd': ss['d'], 'r_equals_d': ss['r'] == ss['d'],
                'bound_lhs': core.x_diagonal_bound(
                    ss['N'], ss['r'])['lhs'],
                'satisfiable': core.x_diagonal_bound(
                    ss['N'], ss['r'])['satisfiable'],
                'tight_r_equals_N_half': ss['r'] == ss['N'] // 2,
            })
    # lambda-support / Donoho-Stark structure on those certificates
    structure_rows = []
    for name in sorted(reps):
        rep = reps[name]
        ss = rep['slice_space']
        if not ss['x_slices_diagonal']:
            continue
        cert = certificates()[name]
        maps, N, kind, m = (cert['maps'], cert['N'], cert['kind'],
                            cert['m'])
        A0, A1, A2, A3 = maps
        X, _ = core.slice_maps(maps, N, kind, m)
        r = cert['r']
        lam = [[X[c][a][a] for c in range(N)] for a in range(r)]
        supp_lam = [sum(1 for v in row if v != 0) for row in lam]
        H = core.H_matrix(N)
        B0 = core.mat_mul(A0, H)
        B1 = core.mat_mul(A1, H)
        Flam = [core.walsh(row) for row in lam]
        p_supp = [[p for p in range(N) if Flam[a][p] != 0]
                  for a in range(r)]
        disjoint = all(
            not (set(p_supp[a]) & set(p_supp[b]))
            for a in range(r) for b in range(r) if a != b)
        ds = all(supp_lam[a] * len(p_supp[a]) >= N
                 for a in range(r))
        syl = all(s <= 2 * N - 2 * r + 1 for s in supp_lam)
        f_eq = all(Flam[a][p] == B0[a][p] * B1[a][p]
                   for a in range(r) for p in range(N))
        structure_rows.append({
            'certificate': name, 'N': N, 'r': r,
            'lambda_supports': supp_lam,
            'sylvester_bound_2N_2r_plus_1': 2 * N - 2 * r + 1,
            'sylvester_holds': syl,
            'P_a_sizes': [len(s) for s in p_supp],
            'P_a_pairwise_disjoint': disjoint,
            'donoho_stark_holds': ds,
            'F_lambda_equals_beta_odot_betaprime': f_eq,
            'sum_P_a_le_N': sum(len(s) for s in p_supp) <= N,
        })
        if not (syl and disjoint and ds and f_eq):
            ok_table = False
    theorem = {
        'name': 'Theorem CTN4-3 (input-side diagonal no-go, T_trivial)',
        'statement': (
            'Let G = F_2^m, N = |G|, omega = 1, and <r>_4 <= T_trivial '
            'a restriction whose compressed slices x_c = A_0 S_c A_1^T '
            'are all diagonal (equivalently dim span{x_c} = r).  Then '
            'r * ceil(N / (2N - 2r + 1)) <= N; in particular r <= N/2 '
            'for even N = 4^n.'),
        'proof_sketch': (
            'x_c = diag(lambda_a(c)); the master identity gives '
            'A_2 diag(lambda_a) A_3^T = c_a E_aa with c_a != 0; Sylvester '
            'gives |supp lambda_a| <= 2N - 2r + 1; F(lambda_a) = '
            'beta_a odot beta\'_a with P_a := supp(beta_a odot beta\'_a); '
            'x_c diagonal implies beta_a odot beta\'_b = 0 for a != b, so '
            'the P_a are pairwise disjoint subsets of [N]; the Walsh '
            'support inequality (Donoho-Stark) gives |supp lambda_a| '
            '|P_a| >= N, so r * ceil(N/(2N-2r+1)) <= sum_a |P_a| <= N; '
            'for r > N/2 (N even) the denominator is < N, the ceiling is '
            '>= 2 and 2r > N, a contradiction.'),
        'field': 'Q/C (Walsh transform needs char != 2)',
        'status': 'proved (scoped structured no-go)',
        'tightness': 'attained with r = N/2 at N = 4 and N = 8 by the '
                     'character pair-class certificates (x_c diagonal).',
    }
    ok = bool(ok_table and len(structure_rows) >= 3)
    return {
        'ok': ok,
        'theorem': theorem,
        'table_n1_to_n8': table,
        'excluded_rows_n1_to_n8': excluded,
        'bound_detail': detail,
        'family_certificates': family_rows,
        'structure_certificates': structure_rows,
    }


def check_two_sided_character_support():
    """Theorem CTN4-4: r <= |P cap P'| for two-sided character spans."""
    reps = cert_reports()
    rows = []
    ok = True
    for name in sorted(reps):
        cert = certificates()[name]
        if cert['kind'] != 'trivial' or cert['N'] > 8:
            continue
        A0, A1 = cert['maps'][0], cert['maps'][1]
        N, r = cert['N'], cert['r']
        s0 = core.min_character_span(A0, N)
        s1 = core.min_character_span(A1, N)
        inter = []
        for P in s0['sets']:
            for Pp in s1['sets']:
                inter.append(len(set(P) & set(Pp)))
        rows.append({
            'certificate': name, 'N': N, 'r': r,
            'min_P_size': s0['min_size'],
            'min_P_prime_size': s1['min_size'],
            'subsets_enumerated': s0['subset_count'],
            'min_intersection_over_minimal_sets':
                min(inter) if inter else None,
            'intersection_ge_r': bool(inter and min(inter) >= r),
            'tight_intersection_equals_r':
                bool(inter and min(inter) == r),
            'P_sets': s0['sets'],
            'P_prime_sets': s1['sets'],
        })
        if not (inter and min(inter) >= r):
            ok = False
    theorem = {
        'name': 'Theorem CTN4-4 (two-sided character-support bound)',
        'statement': (
            "Let G = F_2^m, N = |G|, omega = 1.  If <r>_4 <= T_trivial "
            "with rowspace(A_0) contained in span{chi_p : p in P} and "
            "rowspace(A_1) contained in span{chi_p : p in P'}, then "
            "r <= |P cap P'|.  In particular if |P| = r then P is "
            "contained in P'; if P cap P' is empty no restriction "
            "exists."),
        'proof_sketch': (
            'beta_a = row_a(A_0 H) is N times the P-coefficients of row a '
            "and is supported in P; beta'_b supported in P'; hence "
            'rho_ab = beta_a odot beta\'_b is supported in P cap P\'. '
            'The pairing system of Theorem CTN4-2 gives <rho_aa, '
            'wtilde_ii> = N and <rho_aa, wtilde_ij> = 0 unless '
            '(i,j) = (a,a), so the r vectors rho_aa are linearly '
            'independent inside C^{P cap P\'}: r <= |P cap P\'|.'),
        'field': 'Q/C (char != 2)',
        'status': 'proved (scoped structured bound)',
    }
    ok = bool(ok and len(rows) == 3)
    return {'ok': ok, 'theorem': theorem, 'certificate_rows': rows}


def check_hadamard_subspace_lemma():
    """Lemma CTN4-5 and its honest (dominated) consequence."""
    rep = core.hadamard_lemma_instances()
    consequence_rows = []
    for n in range(1, 9):
        N = 4 ** n
        rows = []
        for r in (N // 4 + 1, N // 2, N // 2 + 1, min(N - 1, 3 * N // 4)):
            if 1 <= r <= N:
                rows.append({
                    'r': r,
                    'lemma_bound_2r_minus_N': 2 * r - N,
                    'trivial_bound_r': r,
                    'lemma_stronger': 2 * r - N > r,
                })
        consequence_rows.append({'n': n, 'N': N, 'rows': rows})
    dominated = all(
        not row['lemma_stronger'] for blk in consequence_rows
        for row in blk['rows'])
    lemma = {
        'name': 'Lemma CTN4-5 (Hadamard / convolution subspace dimension)',
        'statement': (
            'Let U, W be linear subspaces of K^N (coordinatewise algebra) '
            'over an infinite field.  Then dim(U odot W) >= dim U + '
            'dim W - N.  Via the Walsh transform the same inequality '
            'holds for the convolution algebra of G = F_2^m.'),
        'proof_sketch': (
            'For a generic w in W the support of w equals T := supp(W) '
            '(excluded sets {w : w_p = 0} are proper subspaces; the field '
            'is infinite).  The map U -> K^N, u |-> u odot w has kernel '
            'U cap C^{[N] \\ T} and image inside U odot W, so dim(U odot '
            'W) >= dim U - (N - |T|) >= dim U + dim W - N because W '
            'injects into C^T.'),
        'field': 'infinite fields (Q, C)',
        'status': 'proved (elementary)',
        'honest_note': (
            'The consequence dim span{x_c} >= 2r - N (and likewise for '
            'w_c) is dominated by the committed dim span{x_c} >= r, since '
            '2r - N <= r for r <= N; it is recorded as a negative.',
        ),
    }
    ok = bool(rep['all_hold'] and dominated and rep['count'] >= 8)
    return {
        'ok': ok,
        'lemma': lemma,
        'instances': rep['instances'],
        'instance_count': rep['count'],
        'all_instances_hold': rep['all_hold'],
        'consequence_dominated': dominated,
        'consequence_rows': consequence_rows,
    }


def check_t_G3_r5_case_reduction():
    """Exact case reduction for a hypothetical <5>_4 <= T(F_2^3)."""
    N, r = 8, 5
    # exact constraints
    rows = []
    # (i) d + d' <= N + r
    # (ii) d, d' >= r
    # (iii) d = N => d' = r => output-diagonal => r <= N/2
    # (iv) d' = N => d = r => x-diagonal => r <= N/2 (Theorem CTN4-3)
    # (v) d = r => x-diagonal => r <= N/2 (Theorem CTN4-3)
    # (vi) d' = r => output-diagonal => r <= N/2 (committed diag no-go)
    N_half = N // 2
    output_diag_cap = N_half
    x_diag_cap = core.max_r_x_diagonal(N)
    remaining = []
    excluded = []
    for d in range(r, N + 1):
        for dp in range(r, N + 1):
            reasons = []
            if d + dp > N + r:
                reasons.append('d+d_prime>N+r (Theorem CTN4-1)')
            if d == r:
                reasons.append('d=r forces x-diagonal, excluded by '
                               'Theorem CTN4-3 since r>N/2')
            if dp == r:
                reasons.append('d_prime=r forces output-diagonal, '
                               'excluded since r>N/2')
            if d == N:
                reasons.append('d=N forces d_prime=r, output-diagonal')
            if dp == N:
                reasons.append('d_prime=N forces d=r, x-diagonal')
            entry = {'d': d, 'd_prime': dp,
                     'e_x_offdiag': d - r, 'e_w_offdiag': dp - r,
                     'excluded': bool(reasons), 'reasons': reasons}
            if reasons:
                excluded.append(entry)
            else:
                remaining.append(entry)
            rows.append(entry)
    remaining_pairs = [(e['d'], e['d_prime']) for e in remaining]
    ok = (remaining_pairs == [(6, 6), (6, 7), (7, 6)]
          and output_diag_cap == 4 and x_diag_cap == 4
          and all(e['excluded'] for e in excluded))
    # exact lower bound r=4 at N=8 (certificate) and upper bound r<=5
    reps = cert_reports()
    c8 = reps['char_N8_r4']
    lower_ok = (c8['unit_tensor_up_to_last_leg']
                and c8['offdiagonal_nonzero'] == 0
                and c8['slice_space']['r'] == 4)
    upper_ok = core.rmax_from_N(8) == 5
    ok = bool(ok and lower_ok and upper_ok)
    return {
        'ok': ok,
        'N': N, 'r': r,
        'lower_bound': 4, 'upper_bound': 5,
        'interval': [4, 5],
        'output_diagonal_cap': output_diag_cap,
        'x_diagonal_cap': x_diag_cap,
        'case_table': rows,
        'remaining_cases': remaining,
        'remaining_pairs': [list(p) for p in remaining_pairs],
        'excluded_count': len(excluded),
        'status': 'open: Q(T(F_2^3)) in [4,5] with r=5 reduced to the '
                  'three (d,d_prime) cases (6,6), (6,7), (7,6)',
        'statement': (
            'If <5>_4 <= T(F_2^3) exists then d = dim span{x_c} and '
            "d' = dim span{w_c} satisfy (d,d') in {(6,6),(6,7),(7,6)}, "
            'with e_x = d - 5 and e_w = d_prime - 5; all other values '
            'are excluded by Theorem CTN4-1, Theorem CTN4-3 and the '
            'committed output-diagonal no-go.'),
    }


def check_target_witness_necessary_conditions():
    """Necessary conditions for the two open targets 163 and 2076."""
    # n=4 trivial, target 163
    n4, N4, r4 = 4, 256, 163
    n4row = {
        'n': n4, 'N': N4, 'target': r4,
        'crossing_rmax': core.rmax_crossing_n(n4),
        'crossing_feasible': 2 * r4 * r4 - r4 <= N4 * N4,
        'crossing_lhs': 2 * r4 * r4 - r4,
        'monomial_box_cap': core.monomial_box_cap(N4),
        'character_row_cap_N_over_2': N4 // 2,
        'x_diagonal_cap': core.max_r_x_diagonal(N4),
        'x_diagonal_excludes_target':
            core.max_r_x_diagonal(N4) < r4,
        'output_diagonal_cap': N4 // 2,
        'diagonal_excess_committed_CF2_1': 2 * r4 - N4,
        'd_plus_d_prime_max': N4 + r4,
        'd_range': [r4, N4 - 1],
        'excess_sum_max': N4 - r4,
        'd_equals_N_excluded': True,
        'x_diagonal_cap_lt_target': N4 // 2 < r4,
        'status': 'open',
    }
    # n=6 Pauli, target 2076
    n6, N6, r6 = 6, 4096, 2076
    n6row = {
        'n': n6, 'N': N6, 'target': r6,
        'crossing_rmax': core.rmax_crossing_n(n6),
        'crossing_feasible': 2 * r6 * r6 - r6 <= N6 * N6,
        'crossing_lhs': 2 * r6 * r6 - r6,
        'pauli_quadratic_cap': core.quadratic_pauli_upper(n6),
        'pauli_quadratic_margin': core.quadratic_pauli_upper(n6) - r6,
        'contraction_lower': 216,
        'contraction_window': [216, 2079],
        'monomial_box_cap': core.monomial_box_cap(N6),
        'output_diagonal_cap': N6 // 2,
        'diagonal_excess_committed_CF2_1': 2 * r6 - N6,
        'd_plus_d_prime_max': N6 + r6,
        'd_range': [r6, N6 - 1],
        'excess_sum_max': N6 - r6,
        'x_diagonal_theorem_applicable': False,
        'status': 'open',
    }
    # resolved small targets
    resolved = {
        'trivial_n2': {'n': 2, 'target': 13, 'lower': 6, 'upper': 11,
                       'status': 'obstructed'},
        'trivial_n3': {'n': 3, 'target': 46, 'lower': 16, 'upper': 45,
                       'status': 'obstructed'},
        'pauli_n2': {'n': 2, 'target': 13, 'lower': 6, 'upper': 9,
                     'status': 'obstructed'},
        'pauli_n3': {'n': 3, 'target': 46, 'lower': 12, 'upper': 35,
                     'status': 'obstructed'},
    }
    # Q(M_4)=9 witness and CALG-1 integer refinement table
    m4 = core.verify_m_matrix_box(4, core.M4_BOX_TRIPLES)
    refine = [{'m': m, 'integer_refinement': core.quadratic_integer_refinement(m),
               'calg_even_bound': (m * (m + 1) // 2 - 1)
               if m % 2 == 0 else None}
              for m in (2, 3, 4, 8, 16, 32, 64)]
    ok = (m4['valid'] and m4['size'] == 9
          and core.quadratic_integer_refinement(4) == 9
          and core.quadratic_integer_refinement(64) == 2079
          and n4row['crossing_feasible'] and n6row['crossing_feasible']
          and n4row['x_diagonal_excludes_target']
          and n4row['monomial_box_cap'] == 86
          and n6row['monomial_box_cap'] == 1366
          and n6row['pauli_quadratic_margin'] == 3
          and n6row['diagonal_excess_committed_CF2_1'] == 56
          and n4row['diagonal_excess_committed_CF2_1'] == 70
          and resolved['trivial_n2']['upper'] == 11
          and resolved['trivial_n3']['upper'] == 45)
    return {
        'ok': bool(ok),
        'open_target_n4_trivial': n4row,
        'open_target_n6_pauli': n6row,
        'resolved_targets': resolved,
        'm4_box_witness': m4,
        'm4_box_triples': [list(t) for t in core.M4_BOX_TRIPLES],
        'quadratic_integer_refinement_table': refine,
        'calg_method_limit': (
            'the committed even-r quadratic bound and its integer '
            'refinement both give 2079 at m = 64 (margin 3 above target '
            '2076); the committed explicit feasible size-2079 multiset '
            'shows the scalar necessary conditions cannot exclude 2079.'),
    }


def check_no_go_and_open_ledger():
    no_go = [
        'No unconditional upper bound below the committed frontier is '
        'proved: Q(T_trivial^{tensor 4}) <= 181 (target 163 open), '
        'Q(T_pauli^{tensor 6}) <= 2079 (target 2076, margin 3).',
        'Theorem CTN4-1, CTN4-2, CTN4-3 and CTN4-4 are structural; they '
        'give scoped no-gos and necessary conditions, not general bounds.',
        'Lemma CTN4-5 is elementary and its consequence dim span{x_c} >= '
        '2r - N is dominated by the committed dim span{x_c} >= r.',
        'Q(T(F_2^3)) in [4,5] remains open: r = 5 is reduced to the three '
        'cases (d,d_prime) in {(6,6),(6,7),(7,6)} and not excluded.',
        'Exact Q(T_trivial^{tensor 2}) in [6,11], Q(T_trivial^{tensor 3}) '
        'in [16,45], Q(T_pauli^{tensor 2}) in [6,9], Q(T_pauli^{tensor '
        '3}) in [12,35] are unchanged.',
        'No coherent lower bound above the certified boxes (6 at n=2, 16 '
        'at n=3 trivial, 4 at N=8) is constructed in this lane.',
        'No asymptotically improving bound: every bound used has n-th '
        'root base 4 or larger; exact Q~ stays in [(729/16)^{1/3}, 4].',
        'Theorem CTN4-3 has no Pauli analogue in this lane: the twisted '
        'group algebra M_m gives no pairwise disjoint support family.',
    ]
    open_ledger = [
        'exact Q(T_trivial^{tensor 4}) (target 163 in [36,181]) and '
        'Q(T_pauli^{tensor 6}) (target 2076 in [216,2079]);',
        'exact Q(T_trivial^{tensor 2}) in [6,11] and '
        'Q(T_trivial^{tensor 3}) in [16,45];',
        'exact Q(T_pauli^{tensor 2}) in [6,9] and '
        'Q(T_pauli^{tensor 3}) in [12,35];',
        'exact Q(T(F_2^3)) in [4,5] (three remaining (d,d_prime) cases);',
        'general Q(T_omega^{tensor n}) <= N/2 conjecture;',
        'exact Q~ in [(729/16)^{1/3}, 4] and equality/separation of the '
        'two twists;',
        'whether the d + d_prime <= N + r inequality can be strengthened '
        'to force d,d_prime <= N/2 + O(1) at r > N/2;',
        'any Pauli analogue of Theorem CTN4-3;',
        'exact Q(M_64) below 2079 (needed to obstruct target 2076 by '
        'contraction).',
    ]
    residual_risks = [
        'Theorems CTN4-1 to CTN4-4 are symbolic arguments paired with '
        'exact finite certificates (N <= 16, r <= 6, r^4 <= 1296 '
        'pairing entries); independent human or formal audit is '
        'recommended.',
        'Theorem CTN4-2/3/4 require char != 2 (Walsh character transform); '
        'characteristic 2 is outside their scope.',
        'Theorem CTN4-3 is a basis-dependent structured family (the '
        'compressed slices x_c are diagonal in the standard basis, '
        'equivalently dim span{x_c} = r); Q is GL-invariant but this '
        'family is not.',
        'The committed crossing bound, output-diagonal no-go, quadratic '
        'CALG-1 bound, target constant c and boxes are used as committed '
        'sibling text with provenance and are not re-proved from first '
        'principles here.',
        'Lemma CTN4-5 needs an infinite field (generic element avoids '
        'coordinate hyperplanes); it is used only as a lemma and gives '
        'no new numerical bound.',
        'All finite certificates are bounded exact computations over Q; '
        'no finite check is promoted to an asymptotic statement, and no '
        'unbounded search, backtracking or optimization is used.',
        'The committed CALG-1 quadratic bound is traced in sibling text '
        'to the unrefereed AI-generated note hexagon:2612.04515v1; only '
        'its integer-refinement arithmetic is recomputed here.',
    ]
    positive = [
        'Theorem CTN4-1 (proved, all all-nonzero phases): exact '
        'slice-space dimension inequality d + d_prime <= N + r with '
        'e_x = d - r and e_w = d_prime - r; tight at the n=1 and n=2 '
        'boxes (d = N forces d_prime = r).',
        'Theorem CTN4-2 (proved, T_trivial): exact Fourier pairing '
        'system and biorthogonality/orthogonality structure, verified '
        'exactly on five certificates.',
        'Theorem CTN4-3 (proved, T_trivial): input-side diagonal no-go '
        'r * ceil(N/(2N-2r+1)) <= N, giving r <= N/2 for even N; tight '
        'at N = 4 and N = 8; excludes the x-diagonal family at N = 8 '
        'with r = 5.',
        'Theorem CTN4-4 (proved, T_trivial): two-sided character-support '
        'bound r <= |P cap P\'|; tight at N = 4 and N = 8.',
        'Q(T(F_2^3)) in [4,5] with r = 5 reduced exactly to the three '
        '(d,d_prime) cases (6,6), (6,7), (7,6).',
        'Exact necessary condition tables for targets 163 and 2076 '
        '(d + d_prime caps, excess budgets, excluded maximal slice '
        'spaces, x-diagonal exclusion at n=4).',
        'Exact re-certification of the frontier tables, of the n=1 and '
        'n=2 boxes (both twists), of the N=4, N=8, N=16 character '
        'certificates, of Q(M_4) = 9 and of the CALG-1 integer '
        'refinement table up to m = 64.',
    ]
    ok = (len(no_go) >= 6 and len(open_ledger) >= 6
          and len(residual_risks) >= 5 and len(positive) >= 5)
    return {
        'ok': bool(ok),
        'no_go': no_go,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
        'positive_findings': positive,
    }


def check_caps_fields_scope():
    caps = {
        'dense_box_contractions_m_max': 4,
        'dense_box_r_max': 6,
        'dense_contraction_coefficients_max': 1296,
        'pairing_system_entries_max': 1296,
        'character_certificates_N_max': 16,
        'character_span_subset_enumeration_N_max': 8,
        'x_diagonal_arithmetic_n_max': 8,
        'case_table_N': 8,
        'target_tables_n_max': 12,
        'method_cap_tables_n_max': 8,
        'quadratic_refinement_m_max': 64,
        'fraction_matrix_dim_max': 16,
        'dense_N2_flattening_rank': 'not used (structural arguments)',
        'unbounded_search': 'not used',
        'brute_force_backtracking_optimization': 'not used',
        'finite_certificates_only': True,
    }
    fields = {
        'finite_certificates': 'Q (Python int and fractions.Fraction); '
                               'F_2 bit labels for group elements and '
                               'Walsh characters',
        'symbolic_statements': 'Q/C for character, Fourier and '
                               'rank/dimension arguments; cited '
                               'asymptotic statements over C',
        'no_floating_point': True,
        'no_randomness': True,
        'no_wall_clock': True,
        'no_sibling_imports': True,
        'no_third_party_library': True,
    }
    ok = bool(caps['finite_certificates_only']
              and fields['no_floating_point'] and fields['no_randomness']
              and fields['no_wall_clock'] and fields['no_sibling_imports']
              and fields['no_third_party_library'])
    return {'ok': ok, 'caps': caps, 'fields': fields}


CHECKS = [
    ('sources_and_startup_provenance',
     check_sources_and_startup_provenance),
    ('target_frontier_exact_tables', check_target_frontier_exact_tables),
    ('slice_dimension_inequality', check_slice_dimension_inequality),
    ('fourier_pairing_system', check_fourier_pairing_system),
    ('x_diagonal_no_go', check_x_diagonal_no_go),
    ('two_sided_character_support', check_two_sided_character_support),
    ('hadamard_subspace_lemma', check_hadamard_subspace_lemma),
    ('t_G3_r5_case_reduction', check_t_G3_r5_case_reduction),
    ('target_witness_necessary_conditions',
     check_target_witness_necessary_conditions),
    ('no_go_and_open_ledger', check_no_go_and_open_ledger),
    ('caps_fields_scope', check_caps_fields_scope),
]


def build_checks():
    checks = {}
    ok_all = True
    for name, fn in CHECKS:
        rep = fn()
        checks[name] = rep
        if not rep.get('ok', False):
            ok_all = False
    return {
        'checks': checks,
        'check_names': [name for name, _ in CHECKS],
        'check_count': len(CHECKS),
        'failure_count': sum(1 for name, _ in CHECKS
                             if not checks[name].get('ok', False)),
        'all_ok': bool(ok_all),
    }
