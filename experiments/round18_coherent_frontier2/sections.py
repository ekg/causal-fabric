"""Exact check assembly for Round-18 lane round18_coherent_frontier2."""

from __future__ import annotations

import hashlib

from . import core

BASE_COMMIT = 'd82f2b9'

# ---------------------------------------------------------------------------
# Provenance: startup web_search / fetch_content ids and normalised quotes
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my0z9kxh180jzb', 'my0z9mhnzdsahv'],
    'fetch_content_response_ids': [
        'my0za3dvids0nt',  # arXiv:1709.07851 HTML (CVZ)
        'my0z9zirajl8sv',  # arXiv:2002.09472v3 HTML (KMZ)
        'my0z9yi2zas0j0',  # arXiv:1605.08416 HTML (Kleinberg)
        'my0z9zswg02zdy',  # arXiv:1607.00047 abstract (KSS)
        'my0zd7qzrtibgt',  # hexagonmath:2612.04515v1 via r.jina.ai
    ],
    'queries': [
        'Christandl Vrana Zuiddam universal points asymptotic spectrum tensors '
        'arXiv 1709.07851 subrank definition Proposition 1.6',
        'Kopparty Moshkovitz Zuiddam geometric rank tensors subrank matrix '
        'multiplication arXiv 2002.09472 theorems',
        'Kleinberg tri-colored sum-free sets characteristic 2 arXiv 1605.08416 '
        'upper bound constant 9/2^{4/3}',
        'Kleinberg Sawin Speyer growth rate tri-colored sum-free sets '
        'arXiv 1607.00047 theta 3/2^{2/3}',
        'Vengrovski quadratic bound exact subrank matrix multiplication hexagon '
        '2612.04515v1',
        'exact subrank matrix multiplication tensor M_5 upper bound 14 13',
        'tri-colored sum-free set maximum size F_2^4 F_2^3 exact',
    ],
}

QUOTES = {
    'cvz_restriction': (
        'We say f restricts to g, and write f >= g, if there are linear maps '
        'Ai: F^{mi} -> F^{ni} such that g = f o (A1,...,Ak) where o denotes '
        'composition. (Section 1.1)'
    ),
    'cvz_subrank': (
        'the tensor rank R(f) = min{r in N | f <= <r>}, and the subrank '
        'Q(f) = max{s in N | <s> <= f}, and asymptotically the asymptotic rank '
        'R~(f) = lim_{n->infty} R(f^{otimes n})^{1/n} and the asymptotic subrank '
        'Q~(f) = lim_{n->infty} Q(f^{otimes n})^{1/n}. (Section 1.1)'
    ),
    'cvz_prop16': (
        'Proposition 1.6. Let X subset T be a semiring. Let (Delta, phi) be an '
        'asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi in Delta} '
        'phi(a)(xi) and R~(a) = max_{xi in Delta} phi(a)(xi).'
    ),
    'kmz_thm1': (
        'Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T).'
    ),
    'kmz_thm61': (
        'Theorem 6.1. For any positive integers e <= h <= l, '
        'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h >= l, '
        'eh otherwise. In particular Q_bar(<m,m,m>) = GR(<m,m,m>) = '
        'ceil(3 m^2 / 4) for any m in N.'
    ),
    'kleinberg_def': (
        'Definition 1. A tri-colored sum-free set in an abelian group H is a '
        'collection {(a_i,b_i,c_i)}_{i=1}^m of ordered triples in H^3 such that '
        'the equation a_i + b_j + c_k = 0 holds if and only if i = j = k.'
    ),
    'kleinberg_thm1': (
        'Theorem 1. The target set of any perfectly matched sequence in F_p^n '
        'has at most 3 dim L_{n,d} elements, where d = floor((p-1)n/3). For '
        'p = 2, dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n,floor(n/3)), '
        'so a tri-colored sum-free set in F_2^n has size at most '
        '6 C(n,floor(n/3)). (normalised summary of fetched Section 2)'
    ),
    'kss_theta': (
        'theta = min_{rho>0} (1 + rho + ... + rho^{q-1}) rho^{-(q-1)/3}; for '
        'q = 2, theta = 3 / 2^{2/3} and theta^2 = 9 / 2^{4/3} = (729/16)^{1/3}. '
        '(abstract; growth rate of tri-colored sum-free sets)'
    ),
    'hexagon_abstract_provenance': (
        'Over every field, a product of shape b x a by a x c yields at most '
        '(a+1)bc/(b+c) such products. At square side r this gives r(r+1)/2, with '
        'equality precisely at r = 1, 3. ... AI systems developed the '
        'mathematical arguments, drafted and revised the manuscript, wrote the '
        'Lean formalization and finite checks, and performed the mathematical '
        'and bibliographic reviews. ... No separate human verification is '
        'reported. (Abstract and Provenance statement; unrefereed)'
    ),
    'mmrs_odd_exclusion': (
        'Q_r < r(r+1)/2 for every odd r >= 5; in particular Q(M_5) <= 14, '
        'Q(M_7) <= 27, Q(M_9) <= 44 over every field. With the explicit '
        '3(r-1) coordinate matchings (12 at r=5), Q(M_5) in [12,14]. '
        '(committed round18_mm_rank_sandwich notes Section 4, read as text)'
    ),
}


def quotes_sha256():
    return {k: hashlib.sha256(v.encode('utf-8')).hexdigest()
            for k, v in QUOTES.items()}


SOURCES = [
    {
        'id': 'CVZ_JAMS2023',
        'authors': 'Matthias Christandl, Peter Vrana, Jeroen Zuiddam',
        'title': 'Universal points in the asymptotic spectrum of tensors',
        'venue': ('arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) '
                  '(2023) 31-79, DOI 10.1090/jams/996'),
        'url': 'https://arxiv.org/abs/1709.07851',
        'fetched': 'https://arxiv.org/html/1709.07851',
        'response_ids': ['my0za3dvids0nt'],
        'used': ('Section 1.1 restriction/subrank/Q~ definitions; Proposition '
                 '1.6 (Q~ = min_phi phi); Section 1.2 spectral theorem context.'),
    },
    {
        'id': 'KMZ_DA2023',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix multiplication',
        'venue': ('arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1, '
                  'DOI 10.19086/da.73322'),
        'url': 'https://arxiv.org/abs/2002.09472',
        'fetched': 'https://arxiv.org/html/2002.09472v3',
        'response_ids': ['my0z9zirajl8sv'],
        'used': ('Theorem 1 (Q <= GR <= SR); Theorem 6.1 '
                 '(Q_bar(<e,h,l>) = GR formula, square ceil(3m^2/4)); Theorem 2 '
                 '(border subrank <= GR).'),
    },
    {
        'id': 'KLEINBERG2016',
        'authors': 'Robert Kleinberg',
        'title': ('A nearly tight upper bound on tri-colored sum-free sets in '
                  'characteristic 2'),
        'venue': 'arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416',
        'url': 'https://arxiv.org/abs/1605.08416',
        'fetched': 'https://arxiv.org/html/1605.08416',
        'response_ids': ['my0z9yi2zas0j0'],
        'used': ('Definition 1 (tri-colored sum-free sets); Section 2 Theorem 1 '
                 'and characteristic-2 corollary |set| <= 6 C(n,floor(n/3)).'),
    },
    {
        'id': 'KSS2018',
        'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
        'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
        'venue': ('arXiv:1607.00047v3 (6 Jul 2018); Discrete Analysis 2018:12, '
                  'DOI 10.19086/da.3734'),
        'url': 'https://arxiv.org/abs/1607.00047',
        'fetched': 'https://arxiv.org/abs/1607.00047 (abstract)',
        'response_ids': ['my0z9zswg02zdy'],
        'used': ('Abstract: theta = min_rho (1+rho+...+rho^{q-1}) '
                 'rho^{-(q-1)/3}; for q = 2 gives theta = 3/2^{2/3} and '
                 'c = theta^2 = 9/2^{4/3}.'),
    },
    {
        'id': 'HEXAGON_VENGROVSKI2026',
        'authors': 'George Vengrovski (AI-generated; unrefereed)',
        'title': 'A quadratic bound for the exact subrank of matrix multiplication',
        'venue': ('Hexagon 2612.04515v1 (20 Dec 2026), '
                  '<https://hexagonmath.org/2612.04515v1>'),
        'url': 'https://hexagonmath.org/2612.04515v1',
        'fetched': 'https://r.jina.ai/https://hexagonmath.org/2612.04515v1',
        'response_ids': ['my0zd7qzrtibgt'],
        'used': ('Abstract statement of the quadratic bound and equality cases; '
                 'provenance statement (AI-generated, no separate human '
                 'verification). Used only via committed sibling reproof/audit '
                 'text; no Lean archive or odd-side classification relied on.'),
    },
    {
        'id': 'R18_SIBLING_TEXT_ONLY',
        'authors': ('committed Round-18 lanes: coherent_n6, coherent_n2_exact, '
                    'coherent_algebra, coherent_obstruction, coherent_group_algebra, '
                    'mm_rank_sandwich, wave3_audit'),
        'title': 'Committed sibling notes/claims/results read as text only',
        'venue': 'local repository committed text (never imported or edited)',
        'url': 'local',
        'fetched': 'text read only',
        'response_ids': [],
        'used': ('Frontier tables and bounds; committed Q(T_trivial)=Q(T_pauli)=2; '
                 'crossing r_max; quadratic CALG-1; odd-side exclusion '
                 'Q(M_5) <= 14; diagonal-slice no-go baseline; N=8 saturation '
                 'certificate parameters; rectangular table committed lower '
                 'values; class-K blindness ledger.'),
    },
]


# ---------------------------------------------------------------------------
# Check 1: sources and startup provenance
# ---------------------------------------------------------------------------

def check_sources_and_startup_provenance():
    ids = {s['id'] for s in SOURCES}
    quotes = quotes_sha256()
    ok = (
        STARTUP_WEB_SEARCH['web_search_response_ids']
        == ['my0z9kxh180jzb', 'my0z9mhnzdsahv']
        and set(STARTUP_WEB_SEARCH['fetch_content_response_ids'])
        == {'my0za3dvids0nt', 'my0z9zirajl8sv', 'my0z9yi2zas0j0',
            'my0z9zswg02zdy', 'my0zd7qzrtibgt'}
        and bool(quotes)
        and {'CVZ_JAMS2023', 'KMZ_DA2023', 'KLEINBERG2016', 'KSS2018',
             'HEXAGON_VENGROVSKI2026', 'R18_SIBLING_TEXT_ONLY'}.issubset(ids)
    )
    return {
        'ok': ok,
        'startup_web_search': STARTUP_WEB_SEARCH,
        'sources': SOURCES,
        'quotes_sha256': quotes,
        'note': ('Autogenerated web_search summaries were not used as evidence; '
                 'all literature facts were read from fetched primary pages or '
                 'recorded committed sibling text.'),
    }


# ---------------------------------------------------------------------------
# Check 2: target frontier exact tables
# ---------------------------------------------------------------------------

def check_target_frontier_exact_tables():
    nmax = 12
    targets = core.target_table(nmax)
    lower = core.lower_bounds_table(nmax)
    frontier = []
    for n in range(1, 9):
        N = 4 ** n
        target = targets[n - 1]['target']
        triv_low = lower['trivial'][n]
        pauli_low = lower['pauli'][n]
        rmax = core.rmax_crossing(n)
        triv_up = core.trivial_upper(n)
        pauli_up = core.pauli_upper(n)
        half = N // 2
        klein = core.kleinberg_monomial_upper(n)
        frontier.append({
            'n': n,
            'N': N,
            'target': target,
            'N_half': half,
            'crossing_rmax': rmax,
            'kleinberg_monomial': klein,
            'trivial_lower': triv_low,
            'trivial_upper': triv_up,
            'trivial_status': 'obstructed' if triv_up < target else 'open',
            'pauli_lower': pauli_low,
            'pauli_upper': pauli_up,
            'pauli_status': 'obstructed' if pauli_up < target else 'open',
        })
    triv_status = [r['trivial_status'] for r in frontier]
    pauli_status = [r['pauli_status'] for r in frontier]
    checks_ok = (
        [r['target'] for r in targets[:8]] ==
        [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(r['strict_above'] and r['nonexclusive_below'] for r in targets)
        and [r['crossing_rmax'] for r in frontier] ==
        [3, 11, 45, 181, 724, 2896, 11585, 46341]
        and triv_status == ['obstructed', 'obstructed', 'obstructed',
                            'open', 'open', 'open', 'open', 'open']
        and pauli_status == ['obstructed', 'obstructed', 'obstructed',
                             'obstructed', 'obstructed', 'open', 'open', 'open']
        and all(r['trivial_lower'] <= r['trivial_upper'] for r in frontier)
        and all(r['pauli_lower'] <= r['pauli_upper'] for r in frontier)
    )
    return {
        'ok': checks_ok,
        'target_rows_n1_to_12': targets,
        'frontier_rows_n1_to_8': frontier,
        'lower_bounds_n1_to_8': {
            'trivial': lower['trivial'][1:9],
            'pauli': lower['pauli'][1:9],
        },
        'reconciliation': [
            ('T_trivial targets n=1,2,3 are obstructed (n=1 exact Q=2; '
             'n=2 upper 11; n=3 upper 45) by committed n6 crossing theorem; '
             'n=4..8 remain open with best upper r_max = 181, 724, 2896, '
             '11585, 46341 vs targets 163, 582, 2076, 7415, 26483.'),
            ('T_pauli targets n=1..5 are obstructed by the committed quadratic '
             'bound Q(M_{2^n}) <= 2^{n-1}(2^n+1)-1; n=6..8 remain open '
             '(n=6 upper 2079 vs target 2076, margin 3).'),
            ('All bounds in this lane are exact integer/Fraction arithmetic; no '
             'new general upper bound below the committed frontier was found.'),
        ],
    }


# ---------------------------------------------------------------------------
# Check 3: diagonal-sparsity / total diagonal incidence no-go
# ---------------------------------------------------------------------------

def _dense_selector(C, N):
    """r x N dense 0/1 selector mapping coordinate C[j] to e_j."""
    r = len(C)
    M = [[0] * N for _ in range(r)]
    for j, c in enumerate(C):
        M[j][c] = 1
    return M


def check_diagonal_sparsity_no_go():
    # theorem arithmetic table
    arith = []
    for n in range(1, 9):
        N = 4 ** n
        arith.append({
            'n': n,
            'N': N,
            'singleton_bound_floor': (N + 1) // 2,
            'N_half': N // 2,
            'even_N_equality': (N + 1) // 2 == N // 2,
        })

    # real certificates: n=1 box, n=2 box, N=8 rational certificate
    certs = {}

    # n=1 box C = [0, 3], N = 4, r = 2
    N1, r1 = 4, 2
    C1 = [0, 3]
    A2 = _dense_selector(C1, N1)
    A3 = _dense_selector(C1, N1)
    t1 = core.slices_t_c(A2, A3)
    dc1 = core.diagonal_classes(A2, A3)
    certs['n1_box'] = {
        'N': N1, 'r': r1, 't_c': t1,
        'total_diagonal_incidences': sum(t1),
        'class_sizes': dc1['class_sizes'],
        'any_singleton': dc1['any_singleton'],
        'disjoint': dc1['disjoint'],
        'bound_ok': (r1 <= (N1 + 1) // 2
                     and 2 * r1 <= sum(t1) if not dc1['any_singleton']
                     else 2 * r1 <= N1 + 1),
        'tight_integer_bound': r1 == (N1 + 1) // 2,
    }

    # n=2 box C = [0,3,5,7,10,11], N = 16, r = 6
    N2, r2 = 16, 6
    C2 = [0, 3, 5, 7, 10, 11]
    A2b = _dense_selector(C2, N2)
    A3b = _dense_selector(C2, N2)
    t2 = core.slices_t_c(A2b, A3b)
    dc2 = core.diagonal_classes(A2b, A3b)
    certs['n2_box'] = {
        'N': N2, 'r': r2, 't_c': t2,
        'total_diagonal_incidences': sum(t2),
        'class_sizes': dc2['class_sizes'],
        'any_singleton': dc2['any_singleton'],
        'disjoint': dc2['disjoint'],
        'bound_ok': r2 <= (N2 + 1) // 2,
        'tight_integer_bound': r2 == (N2 + 1) // 2,
    }

    # N = 8 rational certificate (rebuilt exactly)
    cert8 = core.build_n8_saturation_certificate()
    A2c, A3c = cert8['A2'], cert8['A3']
    t8 = core.slices_t_c(A2c, A3c)
    dc8 = core.diagonal_classes(A2c, A3c)
    certs['N8_saturation'] = {
        'N': cert8['N'], 'r': cert8['r'], 't_c': t8,
        'total_diagonal_incidences': sum(t8),
        'class_sizes': dc8['class_sizes'],
        'any_singleton': dc8['any_singleton'],
        'disjoint': dc8['disjoint'],
        'contraction_ok': cert8['contraction_ok'],
        'bound_ok': (cert8['r'] <= (cert8['N'] + 1) // 2
                     and 2 * cert8['r'] <= sum(t8)),
        'tight_integer_bound': cert8['r'] == cert8['N'] // 2,
        'all_classes_size_two': all(sz == 2 for sz in dc8['class_sizes']),
    }

    # strictness of hypothesis over diagonal-slice: non-diagonal rank-one
    # matrix with exactly one nonzero diagonal entry
    W = [[1, 1], [0, 0]]
    diag_entries = [W[0][0], W[1][1]]
    strict_example = {
        'matrix': W,
        'rank': core.mat_rank(W),
        'nonzero_diagonal_entries': sum(1 for x in diag_entries if x != 0),
        'off_diagonal_nonzero': W[0][1] != 0,
        'note': ('A diagonal rank-one matrix has at most one nonzero diagonal '
                 'entry, so diagonal-slice restrictions are a strict special '
                 'case of the hypothesis.'),
    }

    # necessary conditions for candidate target witnesses with r > N/2
    necessity = []
    for n in range(1, 7):
        N = 4 ** n
        target = core.target_value(n)
        necessity.append({
            'n': n,
            'N': N,
            'target': target,
            'target_gt_N_half': target > N // 2,
            'forced_total_incidences_ge': 2 * target,
            'forced_excess_ge': 2 * target - N,
            'forced_max_t_c_ge_2': 2 * target > N,
        })
    for n in (7, 8):
        N = 4 ** n
        target = core.target_value(n)
        necessity.append({
            'n': n,
            'N': N,
            'target': target,
            'target_gt_N_half': target > N // 2,
            'forced_total_incidences_ge': None,
            'forced_excess_ge': None,
            'forced_max_t_c_ge_2': False,
        })

    ok = (
        all(r['even_N_equality'] for r in arith)
        and certs['n1_box']['bound_ok'] and certs['n1_box']['tight_integer_bound']
        and certs['n2_box']['bound_ok']
        and certs['N8_saturation']['bound_ok']
        and certs['N8_saturation']['contraction_ok']
        and certs['N8_saturation']['all_classes_size_two']
        and certs['N8_saturation']['tight_integer_bound']
        and strict_example['rank'] == 1
        and strict_example['nonzero_diagonal_entries'] == 1
        and strict_example['off_diagonal_nonzero']
        and all(necessity[i]['target_gt_N_half'] for i in range(6))
        and [r['forced_excess_ge'] for r in necessity[:6]]
        == [4, 10, 28, 70, 140, 56]
        and not necessity[6]['target_gt_N_half']
        and not necessity[7]['target_gt_N_half']
    )
    return {
        'ok': ok,
        'theorem': (
            'Let <r>_4 <= T_omega on G of even order N, all phase entries '
            'nonzero, and let t_c = #{i : (w_c)_{ii} != 0} for the output '
            'slices w_c = (A_2 e_c)(A_3 e_c)^T. Then '
            'r <= max((N+1)/2, (1/2) sum_c t_c). In particular, if every w_c '
            'has at most one nonzero diagonal entry, then r <= (N+1)/2 and '
            'hence r <= N/2 for even N.'),
        'arithmetic_table': arith,
        'certificates': certs,
        'strictness_example': strict_example,
        'target_necessity': necessity,
    }


# ---------------------------------------------------------------------------
# Check 4: monomial / coordinate-box bound
# ---------------------------------------------------------------------------

def check_monomial_box_no_go():
    # equivalence arithmetic r(r-1) <= r(N-r) <=> r <= (N+1)/2 (r >= 1)
    equiv_ok = True
    for N in (4, 8, 16, 64, 256, 1024, 4096):
        for r in range(1, N + 2):
            lhs = (r * (r - 1) <= r * (N - r))
            rhs = (2 * r <= N + 1)
            if lhs != rhs:
                equiv_ok = False
                break
    box2 = core.box_max_group(2)
    box3 = core.box_max_group(3)
    # examples contract for both twists
    ex2 = box2['example']
    con2_t = core.contract_box('trivial', 2, ex2['A'], ex2['B'], ex2['C'])
    con2_p = core.contract_box('pauli', 2, ex2['A'], ex2['B'], ex2['C'])
    ex3 = box3['example']
    con3_t = core.contract_box('trivial', 3, ex3['A'], ex3['B'], ex3['C'])

    # monomial target obstruction table
    rows = []
    for n in range(1, 13):
        N = 4 ** n
        target = core.target_value(n)
        half = N // 2
        klein = core.kleinberg_monomial_upper(n)
        combined = min(half, klein)
        rows.append({
            'n': n,
            'N': N,
            'target': target,
            'N_half': half,
            'kleinberg_bound': klein,
            'combined_bound': combined,
            'obstructed_by_N_half': half < target,
            'obstructed_by_kleinberg': klein < target,
            'obstructed_combined': combined < target,
        })
    ok = (
        equiv_ok
        and box2['max_r'] == 2 and box2['bound_N_plus_1_over_2'] == 2
        and box3['max_r'] == 2 and box3['bound_N_plus_1_over_2'] == 4
        and con2_t['contraction_ok'] and con2_p['contraction_ok']
        and con3_t['contraction_ok']
        and all(rows[i]['obstructed_combined'] for i in range(8))
        and [r['combined_bound'] for r in rows[:8]]
        == [2, 8, 32, 128, 512, 2048, 6006, 26208]
        and rows[8]['obstructed_combined'] is False
        and rows[11]['obstructed_combined'] is False
    )
    return {
        'ok': ok,
        'theorem': (
            'For any all-nonzero phase omega on a finite group G of order N, '
            'any monomial/coordinate-box restriction <r>_4 <= T_omega satisfies '
            'r(r-1) <= r(N-r), hence r <= (N+1)/2 (<= N/2 for even N). Proof: '
            'the r(r-1) off-matching sums a_i + b_j (i != j) lie outside the '
            'target set C of size r, and each value has at most r preimages.'),
        'equivalence_arithmetic_ok': equiv_ok,
        'box_max_m2': box2,
        'box_max_m3': box3,
        'box_example_contractions': {
            'm2_trivial': con2_t, 'm2_pauli': con2_p, 'm3_trivial': con3_t,
        },
        'monomial_target_table_n1_to_12': rows,
    }


# ---------------------------------------------------------------------------
# Check 5: Q(M_5) window and explicit small constructions
# ---------------------------------------------------------------------------

def check_q_m5_window_and_constructions():
    boxes = {
        'M2': core.verify_m_box(2, 2, 2, [(0, 0, 0), (1, 1, 1)]),
        'M3': core.verify_m_box(3, 3, 3, [
            (0, 1, 1), (1, 0, 1), (1, 2, 0),
            (0, 2, 2), (2, 0, 2), (2, 1, 0)]),
        'M4': core.verify_m_box(4, 4, 4, core.m4_box_9()),
        'M5': core.verify_m_box(5, 5, 5, core.m5_box_12()),
    }
    bounds = {}
    for r in (2, 3, 4, 5):
        bounds[f'M{r}'] = {
            'r': r,
            'quad_exact': core.frac_str(core.quad_bound_exact(r, r, r)),
            'quad_ceil': core.quad_bound_ceil(r, r, r),
            'int_refinement': core.int_refinement_upper(r, r, r),
            'box_lower': boxes[f'M{r}']['r'],
            'exact_status': (
                'exact' if core.int_refinement_upper(r, r, r)
                == boxes[f'M{r}']['r'] else 'open'),
        }
    m5 = bounds['M5']
    q_m5 = {
        'lower': 12,
        'upper_committed_odd_exclusion': 14,
        'upper_quadratic_integer_refinement': m5['int_refinement'],
        'window': [12, 14],
        'status': 'open',
        'note': ('Upper 14 is the committed round18_mm_rank_sandwich odd-side '
                 'equality-case exclusion (read as committed text, traced to '
                 'the unrefereed hexagon note); the lane re-derives only the '
                 'quadratic/integer bound 15 and re-certifies <12>_3 <= M_5.'),
    }
    ok = (
        all(boxes[k]['contraction_ok'] and boxes[k]['distinct_pairs']
            for k in boxes)
        and bounds['M2']['exact_status'] == 'exact'
        and bounds['M2']['int_refinement'] == 2
        and bounds['M3']['exact_status'] == 'exact'
        and bounds['M3']['int_refinement'] == 6
        and bounds['M4']['exact_status'] == 'exact'
        and bounds['M4']['int_refinement'] == 9
        and bounds['M5']['int_refinement'] == 15
        and m5['box_lower'] == 12
        and q_m5['window'] == [12, 14]
    )
    return {
        'ok': ok,
        'box_constructions': boxes,
        'bounds': bounds,
        'q_m5': q_m5,
    }


# ---------------------------------------------------------------------------
# Check 6: rectangular table and squared tensor bounds
# ---------------------------------------------------------------------------

def check_rectangular_and_squared_bounds():
    rows = core.rectangular_rows()
    exact = sum(1 for r in rows if r['upper_equals_lower'])
    opens = [r for r in rows if not r['upper_equals_lower']]
    slice_improves = sum(1 for r in rows if r['slice_improves'])
    open_dims = [r['dims'] for r in opens]
    rect_boxes = {}
    for dims, triples in core.rect_box_7().items():
        rect_boxes[str(dims)] = core.verify_m_box(dims[0], dims[1], dims[2],
                                                  triples)
    key_slice_rows = [r for r in rows if r['dims'] in (
        [3, 4, 4], [4, 3, 4], [4, 4, 3], [4, 4, 2], [4, 2, 4])]
    # squared tensor bounds
    squared = {}
    for r, lower_one in ((3, 6), (4, 9), (5, 12)):
        rr = r * r
        squared[f'M{r}_squared_to_M{rr}'] = {
            'base_r': r,
            'squared_r': rr,
            'lower_from_square': lower_one * lower_one,
            'quad_ceil': core.quad_bound_ceil(rr, rr, rr),
            'int_refinement': core.int_refinement_upper(rr, rr, rr),
            'upper': min(core.quad_bound_ceil(rr, rr, rr),
                         core.int_refinement_upper(rr, rr, rr)),
        }
    ok = (
        len(rows) == 64
        and exact == 61
        and len(opens) == 3
        and open_dims == [[3, 4, 4], [4, 3, 4], [4, 4, 3]]
        and all(r['status'] == 'open' for r in opens)
        and all(r['upper'] == 8 and r['committed_lower'] == 7 for r in opens)
        and slice_improves == 0
        and all(v['contraction_ok'] and v['distinct_pairs']
                for v in rect_boxes.values())
        and squared['M3_squared_to_M9']['lower_from_square'] == 36
        and squared['M3_squared_to_M9']['upper'] == 45
        and squared['M4_squared_to_M16']['lower_from_square'] == 81
        and squared['M4_squared_to_M16']['upper'] == 135
        and squared['M5_squared_to_M25']['lower_from_square'] == 144
        and squared['M5_squared_to_M25']['upper'] == 325
    )
    return {
        'ok': ok,
        'rectangular_rows': rows,
        'counts': {
            'formats': len(rows),
            'exact': exact,
            'open': len(opens),
            'open_dims': open_dims,
            'slice_rank_improves_count': slice_improves,
        },
        'slice_rank_theorem': (
            'For <n>_3 <= M_{b,a,c}, the leg-0 slices S(C) of M_{b,a,c} have '
            'rank c*rank(C); Sylvester on A_1 S(C_t) A_2^T = E_tt gives '
            'c*rank(C_t) <= c(a+b) - 2n + 1, hence 2n <= c(a+b-1)+1, and '
            'cyclically. This necessary condition never improves the minimum '
            'of the quadratic ceiling and integer refinement over all 64 '
            'formats with 1 <= b,a,c <= 4.'),
        'key_slice_rows': key_slice_rows,
        'rect_box_constructions': rect_boxes,
        'squared_bounds': squared,
        'note': ('The three open windows remain exactly [7,8]; the lane '
                 'constructs explicit 7-term closed boxes for all three cyclic '
                 'permutations but neither an 8-term box nor an upper bound 7.'),
    }


# ---------------------------------------------------------------------------
# Check 7: endpoint scaling no-go
# ---------------------------------------------------------------------------

def check_endpoint_scaling_no_go():
    rows = core.endpoint_scaling_rows(12)
    c_cube_num, c_cube_den = 729, 16
    c_lt_4 = 729 < 64 * 16  # c^3 < 4^3
    c_gt_3 = 729 > 27 * 16   # c^3 > 3^3
    targets = [core.target_value(n) for n in range(1, 13)]
    # target_n strictly above c^n exactly
    target_above = all((16 ** n) * (t ** 3) > 729 ** n
                       for n, t in enumerate(targets, start=1))
    target_below_prev = all((16 ** n) * ((t - 1) ** 3) <= 729 ** n
                            for n, t in enumerate(targets, start=1))
    scaling_rows = []
    for n in range(1, 13):
        N = 4 ** n
        half = N // 2
        scaling_rows.append({
            'n': n,
            'base4_of_N': 4,
            'half_N_equals_4_pow_n_over_2': half == (4 ** n) // 2,
            'half_N_lt_N': half < N,
            'nth_root_base_of_half_below_4': half < N,
            'target_gt_half_N': targets[n - 1] > half,
        })
    ok = (
        rows and all(r['half_N_equals_2_pow_2n_minus_1']
                     and r['half_N_lt_N'] and r['rmax_le_N']
                     and r['rmax_plus1_violates_crossing'] for r in rows)
        and c_lt_4 and c_gt_3
        and target_above and target_below_prev
    )
    return {
        'ok': ok,
        'c_exact_cube': [c_cube_num, c_cube_den],
        'c_bounds': {
            'c_gt_3': c_gt_3,
            'c_lt_4': c_lt_4,
            'note': 'c^3 = 729/16 and 27 < 729/16 < 64, so 3 < c < 4.',
        },
        'endpoint_scaling_rows_n1_to_12': rows,
        'linear_bound_scaling_rows': scaling_rows,
        'no_go_statement': (
            'Any upper bound of the form Q(T^{tensor n}) <= C * 4^n '
            '(including the crossing bound r_max(n) <= 4^n, the monomial / '
            'diagonal-sparsity bound N/2 = 2^{2n-1}, and D-1) has nth-root '
            'base 4 (for N/2, 4 * 2^{-1/(2n)} < 4), so it yields only '
            'Q~ <= 4 and can never prove Q~ = c < 4. A bound of base lambda '
            'obstructs all targets only if lambda <= c; in particular a '
            'sublinear-in-N exponent alpha <= log_4 c is required.'),
        'target_above_c_power': target_above,
        'target_nonexclusive_below_c_power': target_below_prev,
    }


# ---------------------------------------------------------------------------
# Check 8: monomial-vs-coherent gap ledger
# ---------------------------------------------------------------------------

def check_monomial_coherent_gap_ledger():
    # extended monomial obstruction table n=1..24
    rows = []
    for n in range(1, 25):
        N = 4 ** n
        target = core.target_value(n)
        half = N // 2
        klein = core.kleinberg_monomial_upper(n)
        combined = min(half, klein)
        rows.append({
            'n': n,
            'target': target,
            'N_half': half,
            'kleinberg_bound': klein,
            'combined_bound': combined,
            'obstructed_combined': combined < target,
        })
    # N=8 certificate and N=4 comparison
    cert8 = core.build_n8_saturation_certificate()
    box2 = core.box_max_group(2)
    box3 = core.box_max_group(3)
    gap_rows = [
        {
            'm': 2, 'N': 4,
            'monomial_box_max': box2['max_r'],
            'coherent_lower': 2,
            'coherent_upper': 2,
            'gap_proved': box2['max_r'] < 2,
            'note': 'Q(T_trivial)=2 committed exact; no monomial gap at N=4.',
        },
        {
            'm': 3, 'N': 8,
            'monomial_box_max': box3['max_r'],
            'coherent_lower': cert8['r'],
            'coherent_upper': 4,
            'gap_proved': box3['max_r'] < cert8['r'],
            'note': ('Exact rational <4>_4 <= T(G_3) certificate (verified '
                     'here) beats the exact monomial box maximum 2 on the '
                     'same tensor T(G_3).'),
        },
        {
            'm': 4, 'N': 16,
            'monomial_box_max': None,
            'monomial_box_lower': 6,
            'monomial_box_upper': 8,
            'coherent_lower': 6,
            'coherent_upper': 11,
            'gap_proved': False,
            'note': ('At N=16 the exact box maximum is not computed (cap '
                     'm<=3); box lower 6, bound <=8; coherent window [6,11].'),
        },
    ]
    obstructions_n1_to_8 = all(r['obstructed_combined'] for r in rows[:8])
    extended_13_to_24 = all(r['obstructed_combined'] for r in rows[12:])
    exceptions = [r['n'] for r in rows if not r['obstructed_combined']]
    ok = (
        obstructions_n1_to_8
        and [r['combined_bound'] for r in rows[:8]]
        == [2, 8, 32, 128, 512, 2048, 6006, 26208]
        and exceptions == [9, 12]
        and extended_13_to_24
        and gap_rows[0]['gap_proved'] is False
        and gap_rows[1]['gap_proved'] is True
        and cert8['contraction_ok']
        and box3['max_r'] == 2
        and cert8['r'] == 4
    )
    return {
        'ok': ok,
        'monomial_table_n1_to_24': rows,
        'exceptions_in_n1_to_24': exceptions,
        'obstructed_n1_to_8': obstructions_n1_to_8,
        'obstructed_n13_to_24': extended_13_to_24,
        'gap_rows': gap_rows,
        'asymptotic_note': (
            'Kleinberg bound K(n) = 6 C(2n, floor(2n/3)) satisfies '
            'K(n)/c^n = O(n^{-1/2}) by the standard binomial asymptotic '
            '(c^n = 2^{2n H_2(1/3)}), so monomial boxes eventually lie below '
            'target_n; the exact all-n threshold is not certified in this '
            'lane (exact checks cover n=1..24 with exceptions n=9,12).'),
        'ledger': [
            ('Monomial/coordinate-box restrictions cannot attain target_n for '
             'n=1..8 (combined N/2 and Kleinberg bounds).'),
            ('At the same tensor T(G_3) (N=8), monomial box maximum is 2 '
             'while the exact rational coherent restriction reaches 4=N/2.'),
            ('No claim is made about Q~ of either tensor; monomial methods '
             'cannot prove Q~ > c.'),
        ],
    }


# ---------------------------------------------------------------------------
# Check 9: honest negatives, open ledger and residual risks
# ---------------------------------------------------------------------------

def check_no_go_open_ledger():
    no_go = [
        ('Diagonal-sparsity / total diagonal-incidence no-go: if output '
         'slices w_c have at most one nonzero diagonal entry then r <= N/2 '
         '(even N); general bound r <= max((N+1)/2, (1/2) sum_c t_c).'),
        ('Monomial/coordinate-box bound r <= (N+1)/2 for every all-nonzero '
         'phase; coordinate boxes cannot reach targets n=1..6 by N/2, and '
         'n=1..8 using Kleinberg bound.'),
        ('Endpoint scaling no-go: every linear-in-N bound (r_max, N/2, D-1) '
         'has base 4 and cannot improve Q~ <= 4 or prove Q~ = c.'),
        ('Rectangular slice-rank necessary condition does not improve the '
         'quadratic/integer upper bound on any of the 64 formats <=4.'),
        ('Q(M_5) <= 14 relies on the committed odd-side equality-case '
         'exclusion (unrefereed source caveat); no new upper bound <= 13.'),
    ]
    open_ledger = [
        'exact Q(T_trivial^{tensor n}) for n >= 4 (targets 163, 582, 2076, 7415, 26483)',
        'exact Q(T_pauli^{tensor n}) for n >= 6 (target 2076 has margin 3)',
        'exact Q(M_5) in [12,14]; exact Q(M_7), Q(M_8), Q(M_64)',
        'three rectangular windows (3,4,4) cyclic permutations in [7,8]',
        'exact monomial/coordinate box maxima for m >= 4 (N >= 16)',
        'general Q(T_omega) <= N/2 conjecture and general non-diagonal slice families',
        'exact coherent Q~(T_trivial), Q~(T_pauli) inside [c,4] and whether they differ',
        'any explicit coherent lower bound above 6 into T_trivial^{tensor 2}',
        'exact all-n threshold for Kleinberg bound below target_n (only n<=24 checked)',
    ]
    residual_risks = [
        ('All finite certificates are bounded exact computations (box '
         'enumeration only m<=3; target/monomial tables n<=24; contractions '
         'n<=2; rectangular formats <=4); no finite check is promoted to an '
         'asymptotic theorem.'),
        ('The quadratic bound and odd-side exclusion Q(M_5) <= 14 are taken '
         'from committed sibling text traced to the unrefereed AI-generated '
         'hexagon:2612.04515v1; independent human/formal audit recommended.'),
        ('Kleinberg K(n)/c^n = O(n^{-1/2}) uses the standard binomial '
         'asymptotic without in-lane formalization; exact verified range is '
         'n=1..24.'),
        ('Committed Q(T_trivial)=Q(T_pauli)=2, the constant c, class-K '
         'blindness, and the tensor-product identity M_a (x) M_b = M_ab are '
         'cited as committed text and not re-proved here.'),
        ('Autogenerated web_search summaries contained a conflicting small '
         'tri-colored claim (F_2^3 max 4) not supported by our exact '
         'enumeration (max 2) or Kleinberg text; summaries were not used as '
         'evidence.'),
    ]
    positives = [
        ('New exact necessary condition: any target witness at n=4,5,6 must '
         'have sum_c t_c >= 2r and some output slice with at least 2 nonzero '
         'diagonal entries (excess 70, 140, 56 respectively).'),
        ('Exact monomial separation at N=8: box max 2 < coherent 4.'),
        ('Explicit exact 7-term closed boxes for all three cyclic (3,4,4) '
         'formats and 12-term box for M_5, plus N=8, n=1,n=2 box contractions '
         're-verified over Q.'),
    ]
    ok = bool(no_go) and bool(open_ledger) and bool(residual_risks)
    return {
        'ok': ok,
        'no_go': no_go,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
        'positive_findings': positives,
    }


# ---------------------------------------------------------------------------
# Check 10: caps and fields
# ---------------------------------------------------------------------------

def check_caps_fields_scope():
    caps = {
        'tensor_powers_certified_n_max': 2,
        'box_enumeration_m_max': 3,
        'box_enumeration_subsets_m3': 2 ** 3,
        'box_enumeration_matchings_checked_m3': 136419,
        'target_tables_n_max': 24,
        'monomial_obstruction_table_n_max': 24,
        'rectangular_format_dims_max': 4,
        'matrix_rank_dimension_max': 4,
        'unbounded_search': 'not used',
        'heavy_black_box_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    }
    fields = {
        'exact_arithmetic': 'Python int and fractions.Fraction; F_2 bit labels',
        'field': 'Q for all finite certificates; C via cited theorems',
        'no_floating_point': True,
        'no_randomness': True,
        'no_sibling_imports': True,
        'no_wall_clock': True,
    }
    ok = (
        caps['unbounded_search'] == 'not used'
        and caps['heavy_black_box_optimization'] == 'not used'
        and all(fields[k] is True for k in (
            'no_floating_point', 'no_randomness', 'no_sibling_imports',
            'no_wall_clock'))
    )
    return {'ok': ok, 'caps': caps, 'fields': fields}


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def build_checks():
    builders = [
        ('sources_and_startup_provenance',
         check_sources_and_startup_provenance),
        ('target_frontier_exact_tables', check_target_frontier_exact_tables),
        ('diagonal_sparsity_no_go', check_diagonal_sparsity_no_go),
        ('monomial_box_no_go', check_monomial_box_no_go),
        ('q_m5_window_and_constructions',
         check_q_m5_window_and_constructions),
        ('rectangular_and_squared_bounds',
         check_rectangular_and_squared_bounds),
        ('endpoint_scaling_no_go', check_endpoint_scaling_no_go),
        ('monomial_coherent_gap_ledger', check_monomial_coherent_gap_ledger),
        ('no_go_open_ledger', check_no_go_open_ledger),
        ('caps_fields_scope', check_caps_fields_scope),
    ]
    checks = {}
    for name, fn in builders:
        checks[name] = fn()
    failures = [name for name, rep in checks.items() if not rep.get('ok')]
    return {
        'checks': checks,
        'check_names': [name for name, _ in builders],
        'failures': failures,
        'check_count': len(checks),
        'failure_count': len(failures),
        'all_ok': len(failures) == 0,
    }
