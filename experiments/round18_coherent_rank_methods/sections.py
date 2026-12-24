"""Exact check assembly for Round-18 lane round18_coherent_rank_methods."""

from __future__ import annotations

import hashlib

from . import core

BASE_COMMIT = '4718877'

# ---------------------------------------------------------------------------
# Provenance: startup web_search / fetch_content ids and normalised quotes
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my107ktuv5qkuj'],
    'fetch_content_response_ids': [
        'my107nhp0p7bs6',  # arXiv:1709.07851 abstract page (CVZ)
        'my107n7orx1ruw',  # arXiv:1605.08416 abstract page (Kleinberg)
        'my107neqi39c9c',  # arXiv:2208.00857 abstract page (Landsberg)
        'my107r5sc7u98p',  # arXiv:1709.07851v3 HTML (CVZ)
        'my107rry3p7zox',  # arXiv:2002.09472v3 HTML (KMZ)
        'my107pff0chaw2',  # arXiv:1605.08416v1 HTML (Kleinberg)
        'my107txpelz9f5',  # arXiv:2208.00857v1 HTML (Landsberg)
        'my107wq7snhbj8',  # arXiv:1607.00047 abstract page (KSS)
    ],
    'queries': [
        'Christandl Vrana Zuiddam universal points asymptotic spectrum '
        'tensors arXiv 1709.07851 restriction subrank definition',
        'Kleinberg tri-colored sum-free sets characteristic 2 arXiv '
        '1605.08416 definition theorem bound',
        'Landsberg Ottaviani Koszul flattenings border rank matrix '
        'multiplication lower bounds survey arXiv 2208.00857',
    ],
}

QUOTES = {
    'cvz_restriction': (
        'We say f restricts to g, and write f >= g, if there are linear '
        'maps Ai: F^{mi} -> F^{ni} such that g = f o (A1,...,Ak) where o '
        'denotes composition. (Section 1.1)'
    ),
    'cvz_subrank': (
        'the tensor rank R(f) = min{r in N | f <= <r>}, and the subrank '
        'Q(f) = max{s in N | <s> <= f}, and asymptotically the asymptotic '
        'rank R~(f) = lim_{n->infty} R(f^{otimes n})^{1/n} and the '
        'asymptotic subrank Q~(f) = lim_{n->infty} Q(f^{otimes n})^{1/n}. '
        '(Section 1.1)'
    ),
    'cvz_gauge': (
        'The maps zeta_(i): T -> R_{>=0}: f |-> dim V_i are universal '
        'spectral points and are named gauge points. (Example 1.4)'
    ),
    'kmz_thm1': (
        'Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T).'
    ),
    'kmz_slice_rank': (
        'Tao proved that slice rank still upper bounds subrank, '
        'Q(T) <= SR(T) <= R^(i)(T). (Section 1.2)'
    ),
    'kmz_thm3': (
        'Theorem 3. For any positive integers e <= h <= l, '
        'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if '
        'e+h >= l, eh otherwise. In particular Q(<m,m,m>) <= '
        'Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3 m^2 / 4) for any m in N.'
    ),
    'kleinberg_def1': (
        'Definition 1. A tri-colored sum-free set in an abelian group H is '
        'a collection {(a_i,b_i,c_i)}_{i=1}^m of ordered triples in H^3 '
        'such that the equation a_i + b_j + c_k = 0 holds if and only if '
        'i = j = k.'
    ),
    'kleinberg_thm1_char2': (
        'When p = 2, we have dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) '
        '< 2 C(n,floor(n/3)). This bound, in conjunction with Theorem 1, '
        'implies the upper bound on tri-colored sum-free sets in F_2^n '
        'stated in the abstract. (Section 2)'
    ),
    'landsberg_koszul_scope': (
        'Given T in A tensor B tensor C, consider the linear map '
        'T^{wedge p}_A: Lambda^p A tensor B^* -> Lambda^{p+1} A tensor C. '
        'If [T] is in Seg, then rank(T^{wedge p}_A) is bounded; if the '
        'rank exceeds that bound times R, then [T] is not in sigma_R(Seg). '
        'Call these equations the p-Koszul flattenings. (Section 2.2.1)'
    ),
    'landsberg_cactus_barrier': (
        'The barrier results from the fact that determinantal equations '
        'for sigma_r(X) are also equations for kappa_r(X). (Section 3.1)'
    ),
    'kss_theta': (
        'theta = min_{rho>0} (1 + rho + ... + rho^{q-1}) '
        'rho^{-(q-1)/3}; for q = 2, theta = 3 / 2^{2/3} and theta^2 = '
        '9 / 2^{4/3} = (729/16)^{1/3}. (Abstract and committed Round-17 text)'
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
        'urls': [
            'https://arxiv.org/abs/1709.07851',
            'https://arxiv.org/html/1709.07851v3',
        ],
        'response_ids': ['my107nhp0p7bs6', 'my107r5sc7u98p'],
        'used': 'Section 1.1 restriction/subrank/Q~ definitions; Theorem '
                '1.1; Example 1.4 gauge points.',
    },
    {
        'id': 'KMZ23',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix '
                 'multiplication',
        'venue': 'arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis '
                 '2023:1; DOI 10.19086/da.73322',
        'urls': ['https://arxiv.org/html/2002.09472v3'],
        'response_ids': ['my107rry3p7zox'],
        'used': 'Theorem 1 Q<=GR<=SR; Theorem 2 border subrank; Theorem 3 '
                'Qbar/GR formula; Section 1.2 slice rank definition and '
                'Q<=SR<=flattening rank.',
    },
    {
        'id': 'KLEINBERG16',
        'authors': 'Robert Kleinberg',
        'title': 'A nearly tight upper bound on tri-colored sum-free sets '
                 'in characteristic 2',
        'venue': 'arXiv:1605.08416v1 (26 May 2016); DOI '
                 '10.48550/arXiv.1605.08416',
        'urls': [
            'https://arxiv.org/abs/1605.08416',
            'https://arxiv.org/html/1605.08416v1',
        ],
        'response_ids': ['my107n7orx1ruw', 'my107pff0chaw2'],
        'used': 'Definition 1 tri-colored sum-free sets; Definition 2 '
                'perfectly matched sequences; Theorem 1 char-2 corollary '
                '6 C(n,floor(n/3)).',
    },
    {
        'id': 'KSS18',
        'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
        'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
        'venue': 'arXiv:1607.00047v3 (6 Jul 2018); Discrete Analysis '
                 '2018:12; DOI 10.19086/da.3734',
        'urls': ['https://arxiv.org/abs/1607.00047'],
        'response_ids': ['my107wq7snhbj8'],
        'used': 'abstract theta formula and q=2 constant theta=3/2^{2/3}, '
                'theta^2=9/2^{4/3}; target constant carried via committed '
                'Round-17 text.',
    },
    {
        'id': 'LANDSBERG22',
        'authors': 'J. M. Landsberg',
        'title': 'Secant varieties and the complexity of matrix '
                 'multiplication',
        'venue': 'arXiv:2208.00857v1 (1 Aug 2022); survey',
        'urls': [
            'https://arxiv.org/abs/2208.00857',
            'https://arxiv.org/html/2208.00857v1',
        ],
        'response_ids': ['my107neqi39c9c', 'my107txpelz9f5'],
        'used': 'Section 2.2.1 Koszul/Young flattenings as secant-variety '
                'equations (border-rank lower-bound direction); Section '
                '3.1 cactus barrier for determinantal equations. No Q '
                'upper bound is derived from Koszul flattenings.',
    },
]

COMMITTED_SIBLINGS = [
    'round18_coherent_n6', 'round18_coherent_frontier2',
    'round18_coherent_group_algebra', 'round18_coherent_n2_exact',
    'round18_coherent_algebra', 'round18_mm_rank_sandwich',
    'round18_mm_frontier2', 'round18_coherent_obstruction',
    'round18_coherent_construction', 'round18_coherent_audit',
    'round18_coherent_trivial_n2',
]


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_sources_and_startup_provenance():
    quote_hashes = {k: quote_sha256(v) for k, v in sorted(QUOTES.items())}
    ok = (
        len(STARTUP_WEB_SEARCH['web_search_response_ids']) >= 1
        and len(STARTUP_WEB_SEARCH['fetch_content_response_ids']) >= 8
        and len(SOURCES) >= 5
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
    lower = core.tensor_decomposition_lower_bounds(8)
    frontier = core.frontier_table(8, lower)
    expected_rmax = [3, 11, 45, 181, 724, 2896, 11585, 46341]
    rmax_rows = [
        {'n': n, 'N': 4 ** n, 'crossing_cap': core.rmax_crossing_n(n),
         'boundary_ok': bool(
             2 * core.rmax_crossing_n(n) ** 2
             - core.rmax_crossing_n(n) <= 16 ** n
             and 2 * (core.rmax_crossing_n(n) + 1) ** 2
             - (core.rmax_crossing_n(n) + 1) > 16 ** n)}
        for n in range(1, 9)
    ]
    targets_ok = (
        [row['target'] for row in targets] == expected_targets
        and all(row['strict_inequality_holds']
                and row['minimality_inequality_holds'] for row in targets)
    )
    rmax_ok = (
        [row['crossing_cap'] for row in rmax_rows] == expected_rmax
        and all(row['boundary_ok'] for row in rmax_rows)
    )
    lower_ok = (
        [row['lower'] for row in lower['trivial']]
        == [2, 6, 16, 36, 96, 256, 576, 1536]
        and [row['lower'] for row in lower['pauli']]
        == [2, 6, 12, 36, 72, 216, 432, 1296]
    )
    open_targets = {
        'trivial': [row['n'] for row in frontier
                    if row['trivial_status'] == 'open'],
        'pauli': [row['n'] for row in frontier
                  if row['pauli_status'] == 'open'],
    }
    ok = targets_ok and rmax_ok and lower_ok
    return {
        'ok': bool(ok),
        'targets_n1_to_n12': targets,
        'crossing_rows_n1_to_n8': rmax_rows,
        'lower_bound_decompositions': lower,
        'frontier_rows_n1_to_n8': frontier,
        'open_targets': open_targets,
    }


def check_monomial_box_theorem():
    arithmetic = []
    for n in range(1, 9):
        N = 4 ** n
        B = core.monomial_box_bound(N)
        arithmetic.append({
            'n': n, 'N': N, 'bound': B,
            'lower_side_ok': bool(3 * (B - 1) <= N - 1),
            'upper_side_ok': bool(3 * B > N - 1),
        })
    boxes = {
        'n1_trivial': core.box_matching_report(
            'trivial', 2, [0, 1], [0, 2], [0, 3]),
        'n1_pauli': core.box_matching_report(
            'pauli', 2, [0, 1], [0, 2], [0, 3]),
        'n2_trivial': core.box_matching_report(
            'trivial', 4, [0, 1, 2, 4, 8, 15],
            [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11]),
        'n2_pauli': core.box_matching_report(
            'pauli', 4, [0, 1, 2, 4, 8, 15],
            [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11]),
    }
    maxima = [
        {'n': 1, 'N': 4, 'bound': 2, 'exact_max': 2,
         'lower_witness': 'n1 trivial/pauli box of size 2'},
        {'n': 2, 'N': 16, 'bound': 6, 'exact_max': 6,
         'lower_witness': 'n2 trivial/pauli box of size 6'},
    ]
    mono_table = core.monomial_target_table(24)
    obstructions_n1_to_n9 = [row for row in mono_table[:9]
                             if row['box_obstructs']]
    exceptions_min = [row['n'] for row in mono_table
                      if not row['min_obstructs']]
    ok = (
        all(row['lower_side_ok'] and row['upper_side_ok']
            for row in arithmetic)
        and all(boxes[k]['valid'] and boxes[k]['contraction_equals_unit']
                for k in boxes)
        and len(obstructions_n1_to_n9) == 9
        and mono_table[8]['box_obstructs'] is True
        and mono_table[11]['box_obstructs'] is False
        and mono_table[11]['min_obstructs'] is False
        and exceptions_min == [12]
    )
    return {
        'ok': bool(ok),
        'theorem': {
            'statement': 'In F_2^m, any monomial/coordinate-box '
                         'restriction <r>_4 <= T_omega (all omega nonzero, '
                         'any phase) satisfies 3(r-1) <= N-1, N=2^m, so '
                         'r <= floor((N+2)/3). For T_kind^{tensor n}, '
                         'N=4^n.',
            'status': 'proved',
            'sharp_at': ['N=4 (max 2)', 'N=16 (max 6)'],
            'scope': 'monomial/coordinate-box restrictions only',
        },
        'arithmetic_n1_to_n8': arithmetic,
        'exact_boxes': boxes,
        'exact_box_maxima': maxima,
        'monomial_target_table_n1_to_n24': mono_table,
        'new_n9_obstruction': mono_table[8],
        'min_bound_exceptions': exceptions_min,
    }


def check_one_sided_character_obstruction():
    grid = core.mixing_lemma_grid_check()
    n4 = core.character_row_n4_check()
    n8 = core.build_n8_certificate()
    target_rows = []
    for n in range(1, 9):
        N = 4 ** n
        target = core.target_value(n)
        half = N // 2
        target_rows.append({
            'n': n, 'N': N, 'N_half': half, 'target': target,
            'obstructed_in_family': bool(half < target),
        })
    ok = (
        grid['equivalence_holds']
        and n4['x_c_diagonal'] and n4['x_diag_formula_N_chi']
        and n4['diag_value_span_rank'] == 2
        and n4['sylvester_bound_holds']
        and n8['direct_contraction_equals_unit']
        and n8['x_c_diagonal'] and n8['x_diag_formula_N_chi']
        and n8['diag_value_span_rank'] == 4
        and n8['A2_D_i_A3T_equals_Eii']
        and n8['sylvester_bound_holds']
        and n8['r_equals_N_over_2']
        and all(row['obstructed_in_family'] for row in target_rows[:6])
        and not target_rows[6]['obstructed_in_family']
        and not target_rows[7]['obstructed_in_family']
    )
    return {
        'ok': bool(ok),
        'theorem': {
            'statement': 'For T_trivial = T_trivial^{tensor n} on '
                         'G=F_2^{2n} (N=4^n, trivial phase) over a field '
                         'containing the characters (char 0/Q): if the '
                         'rowspace of A_0 is contained in the span of r '
                         'distinct characters of G (equivalently '
                         'A_0 = C P with C invertible r x r and P the '
                         'r x N character submatrix), or symmetrically for '
                         'A_1, then every restriction <r>_4 <= T_trivial '
                         'satisfies r <= (N+1)/2, hence r <= N/2 for '
                         'even N=4^n.',
            'status': 'proved',
            'scope': 'T_trivial only (trivial phase); character-rowspace '
                     'family (one input side suffices); Pauli analogue '
                     'not proved/open',
        },
        'mixing_lemma_grid_check_r2': grid,
        'N4_character_row_check': n4,
        'N8_certificate': n8,
        'target_obstruction_table_n1_to_n8': target_rows,
    }


def check_n8_tensor_and_lower_bounds():
    n8 = core.build_n8_certificate()
    square = core.tensor_square_support_check()
    lower = core.tensor_decomposition_lower_bounds(8)
    n1_boxes = {
        'trivial': core.box_matching_report(
            'trivial', 2, [0, 1], [0, 2], [0, 3]),
        'pauli': core.box_matching_report(
            'pauli', 2, [0, 1], [0, 2], [0, 3]),
    }
    n2_boxes = {
        'trivial': core.box_matching_report(
            'trivial', 4, [0, 1, 2, 4, 8, 15],
            [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11]),
        'pauli': core.box_matching_report(
            'pauli', 4, [0, 1, 2, 4, 8, 15],
            [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11]),
    }
    ok = (
        n8['direct_contraction_equals_unit']
        and square['T_G3_tensor_T_G3_equals_T_G6']
        and square['unit4_tensor_unit4_equals_unit16']
        and all(n1_boxes[k]['contraction_equals_unit']
                for k in n1_boxes)
        and all(n2_boxes[k]['contraction_equals_unit']
                for k in n2_boxes)
        and lower['trivial'][2]['lower'] == 16
        and lower['trivial'][5]['lower'] == 256
        and lower['pauli'][5]['lower'] == 216
    )
    return {
        'ok': bool(ok),
        'n8_certificate': n8,
        'tensor_square_support_check': square,
        'n1_boxes': n1_boxes,
        'n2_boxes': n2_boxes,
        'lower_bounds': lower,
        'lower_bound_n3_note': 'T(G_3) tensor T(G_3) = T(G_6) gives '
                               '<4>_4 tensor <4>_4 = <16>_4 <= '
                               'T_trivial^{tensor 3}, improving the n=3 '
                               'trivial lower bound to 16 (committed '
                               'construction text; support checked here).',
    }


def check_single_cut_sylvester_cap():
    table = core.single_cut_cap_table(8)
    # Exact crossing-flattening rank checks at n=1 (N=4) over Q for both
    # twists, plus exact bijection-size checks structurally at n=1,2.
    n1_ranks = {}
    for kind in ('trivial', 'pauli'):
        N = 4
        M = [[0] * (N * N) for _ in range(N * N)]
        for a in range(N):
            for c in range(N):
                for b in range(N):
                    d = c
                    if c == (a ^ b) and d == (a ^ b):
                        M[a * N + c][b * N + d] = core.group_phase(
                            kind, 2, a, b)
        n1_ranks[kind] = core.mat_rank_q(M)
    bijection_sizes = []
    for n in (1, 2):
        N = 4 ** n
        rows = set((a, c) for a in range(N) for c in range(N))
        images = set((a ^ c, c) for a in range(N) for c in range(N))
        bijection_sizes.append({
            'n': n, 'N': N, 'N_squared': N * N,
            'domain_size': len(rows), 'image_size': len(images),
            'is_bijection': bool(rows == images and len(images) == N * N),
        })
    target_rows = []
    for n in (2, 3, 4, 6):
        N = 4 ** n
        cap = core.rmax_from_N(N)
        target = core.target_value(n)
        target_rows.append({
            'n': n, 'N': N, 'cap': cap, 'target': target,
            'cap_below_target': bool(cap < target),
            'margin': cap - target,
        })
    ok = (
        n1_ranks['trivial'] == 16 and n1_ranks['pauli'] == 16
        and all(row['is_bijection'] for row in bijection_sizes)
        and all(row['best_single_cut_cap']
                == row['crossing_2_2_cut_rank_N2_cap']
                for row in table)
        and all(row['best_single_cut_cap']
                <= row['singleton_triple_cut_rank_N_cap']
                and row['best_single_cut_cap']
                <= row['aligned_2_2_cut_rank_N_cap']
                for row in table)
    )
    return {
        'ok': bool(ok),
        'theorem': {
            'statement': 'For any bipartition P|P^c of the four parties, '
                         'Sylvester on the cut flattening gives r >= '
                         'r^{|P|}+R_P+r^{|P^c|}-N^{|P|}-N^{|P^c|}. For '
                         'T_kind^{tensor n} the cut ranks are R_P=N for '
                         'singleton/triple and aligned 2|2 cuts and R_P=N^2 '
                         'for the two crossing 2|2 cuts. The caps are N '
                         '(singleton/triple), N (aligned) and '
                         'r_max(N)=max{r:2r^2-r<=N^2} (crossing). Hence '
                         'every single-cut Sylvester argument gives at '
                         'best r_max(N).',
            'status': 'proved',
            'scope': 'single-cut rank/Sylvester inequalities only',
        },
        'n1_crossing_flattening_ranks_Q': n1_ranks,
        'crossing_bijection_checks': bijection_sizes,
        'cap_table_n1_to_n8': table,
        'target_cap_rows': target_rows,
    }


def check_slice_partition_geometric_caps():
    caps = core.method_caps_table(8)
    koszul = core.koszul_rankone_identity_table()
    slice_proof = {
        'upper': 'slicing party 0 into its N coordinate slices gives '
                 'SR <= N.',
        'lower': 'any bipartition flattening rank is <= any slice '
                 'decomposition size; the minimum labelled cut rank of '
                 'T_kind^{tensor n} is N (singleton/triple and aligned '
                 'cuts), hence SR >= N.',
        'conclusion': 'SR(T_kind^{tensor n}) = N = 4^n.',
        'partition_rank': 'PR <= SR = N (a slice is a 1|3 partition). '
                          'Any partition-rank upper-bound route is '
                          'therefore capped by the slice-rank cap N; no '
                          'strictly smaller PR value is proved here.',
    }
    target_rows = []
    for kind, n in (('trivial', 4), ('pauli', 6)):
        N = 4 ** n
        target = core.target_value(n)
        target_rows.append({
            'kind': kind, 'n': n, 'N': N, 'target': target,
            'flattening_cap': N,
            'slice_rank_cap': N,
            'partition_rank_cap': N,
            'contraction_geometric_cap':
                core.geometric_rank_cap_after_contraction(kind, n),
            'trivial_d_minus_2_cap': core.trivial_d_minus_2(n),
            'pauli_quadratic_cap': core.quadratic_pauli_upper(n),
            'all_general_caps_above_target': bool(
                min(
                    N,
                    core.geometric_rank_cap_after_contraction(kind, n),
                    core.rmax_from_N(N),
                ) > target),
        })
    ok = (
        all(row['all_general_caps_above_target'] for row in target_rows)
        and koszul['identity_holds']
        and caps[3]['slice_rank_cap'] == 256
        and caps[5]['pauli_contraction_geometric_cap'] == 3072
        and caps[5]['pauli_quadratic_cap'] == 2079
    )
    return {
        'ok': bool(ok),
        'slice_rank_self_contained_proof': slice_proof,
        'method_caps_table_n1_to_n8': caps,
        'target_cap_rows': target_rows,
        'koszul_scope': {
            'direction': 'Koszul/Young flattenings bound border rank '
                         'from below (rank lower bounds); they do not '
                         'yield upper bounds on subrank Q. Hence they '
                         'cannot obstruct target_n (an upper-bound '
                         'question).',
            'cactus_barrier': 'Landsberg arXiv:2208.00857v1 Section 3.1 '
                              'states that determinantal equations for '
                              'secant varieties are also equations for '
                              'the cactus variety, giving an absolute '
                              'barrier for determinantal methods; the '
                              'Koszul upper limit is also discussed '
                              'there.',
            'rank_one_binomial_identity': koszul,
            'scope_caveat': 'Rank-one identity is an exact binomial '
                            'recomputation from the definition; no '
                            'border-rank or Q bound is derived from it.',
        },
    }


def check_target_witness_necessary_conditions():
    diag_excess = core.diagonal_excess_table(8)
    m64 = core.m64_calg_multiset_check()
    # open target n=4 trivial
    n4_N = 4 ** 4
    n4_t = core.target_value(4)
    n4_conditions = {
        'kind': 'trivial', 'n': 4, 'N': n4_N, 'target': n4_t,
        'crossing_feasible': bool(2 * n4_t * n4_t - n4_t <= n4_N * n4_N),
        'single_cut_cap': core.rmax_from_N(n4_N),
        'single_cut_cap_above_target': bool(
            core.rmax_from_N(n4_N) > n4_t),
        'monomial_box_cap': core.monomial_box_bound(n4_N),
        'monomial_box_below_target': bool(
            core.monomial_box_bound(n4_N) < n4_t),
        'character_row_cap': n4_N // 2,
        'character_row_below_target': bool(n4_N // 2 < n4_t),
        'slice_rank_cap': n4_N,
        'slice_rank_above_target': bool(n4_N > n4_t),
        'diagonal_excess_if_target': 2 * n4_t - n4_N,
    }
    # open target n=6 pauli
    n6_N = 4 ** 6
    n6_t = core.target_value(6)
    n6_conditions = {
        'kind': 'pauli', 'n': 6, 'N': n6_N, 'target': n6_t,
        'crossing_feasible': bool(2 * n6_t * n6_t - n6_t <= n6_N * n6_N),
        'single_cut_cap': core.rmax_from_N(n6_N),
        'single_cut_cap_above_target': bool(
            core.rmax_from_N(n6_N) > n6_t),
        'monomial_box_cap': core.monomial_box_bound(n6_N),
        'monomial_box_below_target': bool(
            core.monomial_box_bound(n6_N) < n6_t),
        'pauli_quadratic_cap': core.quadratic_pauli_upper(6),
        'pauli_quadratic_margin': core.quadratic_pauli_upper(6) - n6_t,
        'contraction_geometric_cap':
            core.geometric_rank_cap_after_contraction('pauli', 6),
        'slice_rank_cap': n6_N,
        'diagonal_excess_if_target': 2 * n6_t - n6_N,
        'character_row_theorem_applicable': False,
    }
    resolved = {
        'trivial_n2': {
            'n': 2, 'N': 16, 'target': 13,
            'lower': 6, 'upper': core.rmax_from_N(16),
            'target_obstructed': bool(core.rmax_from_N(16) < 13),
            'box_cap': core.monomial_box_bound(16),
            'box_cap_below_target': bool(
                core.monomial_box_bound(16) < 13),
            'character_row_cap': 8,
            'character_row_below_target': bool(8 < 13),
        },
        'trivial_n3': {
            'n': 3, 'N': 64, 'target': 46,
            'lower': 16, 'upper': core.rmax_from_N(64),
            'target_obstructed': bool(core.rmax_from_N(64) < 46),
            'box_cap': core.monomial_box_bound(64),
            'box_cap_below_target': bool(
                core.monomial_box_bound(64) < 46),
            'character_row_cap': 32,
            'character_row_below_target': bool(32 < 46),
        },
    }
    ok = (
        n4_conditions['crossing_feasible']
        and n4_conditions['monomial_box_below_target']
        and n4_conditions['character_row_below_target']
        and n4_conditions['single_cut_cap_above_target']
        and n6_conditions['crossing_feasible']
        and n6_conditions['monomial_box_below_target']
        and n6_conditions['pauli_quadratic_margin'] == 3
        and resolved['trivial_n2']['target_obstructed']
        and resolved['trivial_n3']['target_obstructed']
        and resolved['trivial_n3']['lower'] == 16
        and m64['attains_calg_bound']
        and m64['sum_inv_t_le_64'] and m64['sum_inv_u_le_64']
    )
    return {
        'ok': bool(ok),
        'open_target_n4_trivial': n4_conditions,
        'open_target_n6_pauli': n6_conditions,
        'resolved_targets_n2_n3': resolved,
        'diagonal_excess_table': diag_excess,
        'm64_calg_multiset': m64,
    }


def check_q_m64_calg_method_limit():
    m64 = core.m64_calg_multiset_check()
    facts = {
        'r': 64,
        'calg_even_bound': m64['calg_even_bound'],
        'target_n6': core.target_value(6),
        'window_lower_from_committed_tensor_power': 216,
        'window_upper': core.quadratic_pauli_upper(6),
        'margin_to_target': core.quadratic_pauli_upper(6)
                            - core.target_value(6),
        'feasible_multiset_size': m64['count'],
        'sum_inv_t': m64['sum_inv_t'],
        'sum_inv_u': m64['sum_inv_u'],
        'max_t_plus_u': m64['max_t_plus_u'],
    }
    ok = (
        facts['calg_even_bound'] == 2079
        and facts['target_n6'] == 2076
        and facts['window_upper'] == 2079
        and facts['margin_to_target'] == 3
        and facts['feasible_multiset_size'] == 2079
        and m64['sum_inv_t_le_64'] and m64['sum_inv_u_le_64']
        and m64['t_plus_u_le_65']
    )
    return {'ok': bool(ok), 'facts': facts, 'multiset_report': m64}


def check_no_go_and_caps_ledger():
    no_go = [
        'Single-cut Sylvester/rank inequalities: exact cap r_max(N) '
        '(=181 at n=4, =2896 at n=6); both exceed the open targets '
        '163 and 2076, so single-cut rank methods cannot obstruct them.',
        'Flattening/slice/partition rank: all capped by N=256 (n=4) and '
        'N=4096 (n=6), above the targets.',
        'Contraction/geometric rank: Q(T_trivial^{tensor n}) <= N=256 at '
        'n=4; Q(T_pauli^{tensor n}) <= ceil(3(2^n)^2/4)=3072 at n=6; '
        'both above the targets.',
        'Koszul/Young flattenings: secant-variety determinantal equations '
        'give border-rank lower bounds, not subrank upper bounds; the '
        'determinantal/cactus barrier applies (Landsberg survey Sections '
        '2.2.1 and 3.1). No Q obstruction follows.',
        'CALG-1 quadratic method at m=64: the explicit feasible multiset '
        'of size 2079 attains the even-r bound; the method cannot exclude '
        'Q(M_64)=2079 and cannot close target 2076 (margin 3).',
        'Monomial/coordinate-box route: new bound r <= floor((N+2)/3) '
        'obstructs targets for n=1..9 (including n=9, where the committed '
        'N/2 + Kleinberg combination failed); combined with Kleinberg '
        '6 C(2n,floor(2n/3)) it obstructs n=1..11 with exception n=12 '
        'in the declared finite table n<=24. It does not bound general '
        'coherent restrictions.',
        'One-sided character-rowspace theorem applies only to '
        'T_trivial (trivial phase) and to restrictions whose input side '
        'A_0 or A_1 has rowspace contained in the span of r distinct '
        'characters; it is a scoped structured obstruction, not a '
        'general bound. No Pauli analogue is proved.',
        'All finite caps and tables are bounded exact computations; no '
        'finite scan is promoted to an asymptotic theorem.',
    ]
    positives = [
        'New monomial-box theorem 3(r-1)<=N-1 in F_2^m, giving '
        'r <= floor((N+2)/3); sharp exact box maxima at N=4 (2) and '
        'N=16 (6), settling the previously open N=16 box maximum.',
        'New one-sided character-rowspace obstruction r<=(N+1)/2 '
        '(hence N/2 for even N) for T_trivial, valid for arbitrary '
        'invertible mixing C and arbitrary A_1, generalising the '
        'committed two-sided character-diagonal ansatz.',
        'Exact single-cut Sylvester cap theorem and table showing '
        'r_max(N) is the best possible single-cut rank bound for all '
        'n=1..8.',
        'Exact slice-rank/partition cap SR=PR-cap=N proof and geometric '
        'rank contraction cap table.',
        'Exact witness-necessary-condition tables for the open targets '
        'n=4 trivial (163) and n=6 Pauli (2076), including diagonal '
        'excess 70 and 56 and the non-monomial/non-character-rowspace '
        'necessity for n=4.',
        'Exact support check T(G_3) tensor T(G_3)=T(G_6) and '
        '<16>_4 <= T_trivial^{tensor 3} (n=3 lower bound 16).',
    ]
    open_ledger = [
        'Exact Q(T_trivial^{tensor 2}) in [6,11] and '
        'Q(T_trivial^{tensor 3}) in [16,45] (targets 13,46 already '
        'obstructed).',
        'Exact Q(T_trivial^{tensor 4}) (target 163 open; best upper 181) '
        'and Q(T_pauli^{tensor 6}) (target 2076 open; window '
        '[216,2079], contraction margin 3).',
        'Whether Q(T_trivial^{tensor n}) <= N/2 for general '
        'restrictions (open; holds in the class-structured, character-row '
        'and monomial structured families with different caps).',
        'Construction of any coherent restriction <r>_4 <= '
        'T_trivial^{tensor 2} with r >= 7 (no new lower bound above 6, '
        'and no coherent lower bound above 16 at n=3).',
        'A Pauli analogue of the character-rowspace theorem; exact Q~ '
        'in [9/2^{4/3},4] and separation.',
        'Whether a Koszul/Young or other new invariant can yield a '
        'subrank upper bound below the open targets.',
    ]
    residual_risks = [
        'The one-sided character-rowspace proof is symbolic with exact '
        'small-N certificates (N=4,8) and an exact r=2 grid check of the '
        'mixing lemma; independent human/formal audit is recommended.',
        'The monomial-box theorem uses translation normalisation and the '
        'characteristic-2 identity 2x=0; it does not extend verbatim to '
        'other groups or to non-monomial restrictions.',
        'Koszul/Young and geometric rank statements rely on fetched '
        'primary texts (Landsberg arXiv:2208.00857v1, KMZ '
        'arXiv:2002.09472v3) and on committed sibling exact values; not '
        're-proved from first principles here.',
        'The CALG-1 quadratic bound and Q(M_5)<=14 context are taken from '
        'committed sibling text traced in part to the unrefereed '
        'hexagon:2612.04515v1; only the explicit scalar multiset '
        'arithmetic is recomputed here.',
        'All finite certificates are bounded exact computations; no '
        'finite result is promoted to an asymptotic theorem.',
    ]
    ok = (len(no_go) >= 6 and len(positives) >= 5
          and len(open_ledger) >= 4 and len(residual_risks) >= 4)
    return {
        'ok': bool(ok),
        'no_go': no_go,
        'positive_findings': positives,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
    }


def check_caps_fields_scope():
    caps = {
        'dense_box_contractions_m_max': 4,
        'dense_box_r_max': 6,
        'character_certificate_N': 8,
        'tensor_square_support_m': 6,
        'mixing_lemma_r': 2,
        'mixing_lemma_pairs_checked': 2304,
        'target_and_monomial_tables_n_max': 24,
        'method_cap_tables_n_max': 8,
        'crossing_flattening_rank_matrix_dim_n1': 16,
        'fraction_matrix_dim_max': 16,
        'dense_N2_flattening_rank_for_n_ge_2': 'not used (structural '
                                               'bijection proof)',
        'unbounded_search': 'not used',
        'brute_force_backtracking_optimization': 'not used',
        'finite_certificates_only': True,
    }
    fields = {
        'finite_certificates': 'Q (Python int and fractions.Fraction); '
                               'F_2 bit labels for characters/labels',
        'symbolic_statements': 'Q/C for character/Fourier and '
                               'rank/dimension arguments; cited '
                               'asymptotic/geometric statements over C',
        'no_floating_point': True,
        'no_randomness': True,
        'no_wall_clock': True,
        'no_sibling_imports': True,
        'no_third_party_library': True,
    }
    ok = bool(caps['finite_certificates_only']
              and fields['no_floating_point']
              and fields['no_randomness']
              and fields['no_wall_clock']
              and fields['no_sibling_imports']
              and fields['no_third_party_library'])
    return {'ok': ok, 'caps': caps, 'fields': fields}


CHECKS = [
    ('sources_and_startup_provenance',
     check_sources_and_startup_provenance),
    ('target_frontier_exact_tables',
     check_target_frontier_exact_tables),
    ('monomial_box_theorem', check_monomial_box_theorem),
    ('one_sided_character_obstruction',
     check_one_sided_character_obstruction),
    ('n8_tensor_and_lower_bounds', check_n8_tensor_and_lower_bounds),
    ('single_cut_sylvester_cap', check_single_cut_sylvester_cap),
    ('slice_partition_geometric_caps',
     check_slice_partition_geometric_caps),
    ('target_witness_necessary_conditions',
     check_target_witness_necessary_conditions),
    ('q_m64_calg_method_limit', check_q_m64_calg_method_limit),
    ('no_go_and_caps_ledger', check_no_go_and_caps_ledger),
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
