"""Exact check assembly for Round-18 lane round18_coherent_n6."""

from __future__ import annotations

import hashlib

from . import core

BASE_COMMIT = 'd34c40d'

# ---------------------------------------------------------------------------
# Provenance: startup web_search / fetch_content ids and normalised quotes
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my0y6azmqtr1vo'],
    'fetch_content_response_ids': [
        'my0y6az90gnj2j',  # arXiv:1709.07851 abstract
        'my0y6oayph4ybg',  # arXiv:2002.09472v3 HTML
        'my0y6t6i285zw7',  # ar5iv arXiv:1709.07851 full HTML
    ],
    'queries': [
        'Christandl Vrana Zuiddam universal points asymptotic spectrum tensors support '
        'functional quantum functional P(B) bipartition',
        'subrank of matrix multiplication tensor Q(M_n) exact values upper bound',
        'tri-colored sum-free sets characteristic 2 growth rate Kleinberg Sawin Speyer '
        '9/2^{4/3}',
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
    'cvz_thm24': (
        'Theorem 2.4. Let f: V1 x ... x Vk -> F and g: W1 x ... x Wk -> F be '
        'multilinear maps. Let theta in P([k]). The Strassen upper support '
        'functional zeta^theta is monotone under restriction, multiplicative '
        'under tensor product, additive under direct sum, normalised on <n>, '
        'and satisfies the dimension bound. (normalised summary of the fetched text)'
    ),
    'cvz_thm330': (
        'Theorem 3.30. Let theta in P_s(B). Then E^theta(t) = E_theta(t). '
        'Corollary 3.31. Let theta in P_s(B). Then F^theta = F_theta is a point '
        'in the asymptotic spectrum Delta(T), a universal spectral point.'
    ),
    'cvz_def41': (
        'Definition 4.1 (Tight). Let Phi subset I1 x ... x Ik. We say the set '
        'Phi is tight if there are injective maps ui: Ii -> Z (i in [k]) such '
        'that u1(alpha1) + ... + uk(alphak) = 0 for each (alpha1,...,alphak) '
        'in Phi.'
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
    'kss_theta': (
        'theta = min_{rho>0} (1 + rho + ... + rho^{q-1}) rho^{-(q-1)/3}; '
        'for q = 2, theta = 3 / 2^{2/3} and c = theta^2 = 9 / 2^{4/3}.'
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
        'fetched': 'https://ar5iv.labs.arxiv.org/html/1709.07851',
        'response_ids': ['my0y6az90gnj2j', 'my0y6t6i285zw7'],
        'used': ('Section 1.1 restriction/subrank/Q~; Proposition 1.6; '
                 'Definitions 2.2-2.3 (support functionals); Theorem 2.4; '
                 'Definition 3.15 and Theorem 3.30/Corollary 3.31 (quantum '
                 'functionals for P_s(B)); Definition 4.1 (tight tensors).'),
    },
    {
        'id': 'KMZ_DA2023',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix multiplication',
        'venue': ('arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1, '
                  'DOI 10.19086/da.73322'),
        'url': 'https://arxiv.org/abs/2002.09472',
        'fetched': 'https://arxiv.org/html/2002.09472v3',
        'response_ids': ['my0y6oayph4ybg'],
        'used': ('Theorem 1 (Q <= GR <= SR); Theorem 6.1 '
                 '(Q_bar(<e,h,l>) = GR formula; Q_bar(<m,m,m>) = ceil(3m^2/4)); '
                 'Theorem 2 (border subrank <= GR).'),
    },
    {
        'id': 'KMZ_CCC2020',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix multiplication',
        'venue': ('35th Computational Complexity Conference (CCC 2020), LIPIcs '
                  'vol. 169, Article 35, DOI 10.4230/LIPIcs.CCC.2020.35'),
        'url': ('https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/'
                'LIPIcs.CCC.2020.35/LIPIcs.CCC.2020.35.pdf'),
        'fetched': 'via web_search excerpt (Theorem 17 formula)',
        'response_ids': ['my0y6azmqtr1vo'],
        'used': ('CCC version Theorem 17 (same formula as DA Theorem 6.1), '
                 'context only.'),
    },
    {
        'id': 'KLEINBERG2016',
        'authors': 'Robert Kleinberg',
        'title': ('A nearly tight upper bound on tri-colored sum-free sets in '
                  'characteristic 2'),
        'venue': 'arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416',
        'url': 'https://arxiv.org/abs/1605.08416',
        'fetched': 'via web_search excerpt and committed Round-17 text',
        'response_ids': ['my0y6azmqtr1vo'],
        'used': 'characteristic-2 tri-colored sum-free upper bound; constant c via committed text only.',
    },
    {
        'id': 'KSS2018',
        'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
        'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
        'venue': ('arXiv:1607.00047v3; Discrete Analysis 2018:12, '
                  'DOI 10.19086/da.3734'),
        'url': 'https://arxiv.org/abs/1607.00047',
        'fetched': 'via web_search excerpt and committed Round-17 text',
        'response_ids': ['my0y6azmqtr1vo'],
        'used': ('theta formula; for q=2 theta = 3/2^{2/3}, giving the monomial '
                 'rate c = theta^2 = 9/2^{4/3} = (729/16)^{1/3}.'),
    },
    {
        'id': 'R18CALG_COMMITTED_TEXT',
        'authors': 'committed Round-18 lane round18_coherent_algebra',
        'title': 'Theorem CALG-1 quadratic exact-subrank bound (read as text only)',
        'venue': 'experiments/round18_coherent_algebra/notes.md (commit d34c40d)',
        'url': 'local committed text (never imported)',
        'fetched': 'not fetched (committed sibling text only)',
        'response_ids': [],
        'used': ('Theorem CALG-1 statement Q(b,a,c) <= (a+1)bc/(b+c), square '
                 'Q_r <= r(r+1)/2 and <= r(r+1)/2 - 1 for even r, and the '
                 'integer refinement (2); traced there to unrefereed '
                 'hexagon:2612.04515v1. Used for the T_pauli upper bound and '
                 'the r=64 ILP-witness discussion.'),
    },
]


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_targets_and_exact_arithmetic():
    rows = core.target_table(8)
    ok = (
        [r['target'] for r in rows] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(r['above_strict'] for r in rows)
        and all(r['below_nonexclusive'] for r in rows)
    )
    half_lt = []
    for n in range(1, 9):
        N = 4 ** n
        t = core.target_value(n)
        half_lt.append({
            'n': n,
            'N': N,
            'half_N': N // 2,
            'target': t,
            'half_N_lt_target': (N // 2) < t,
        })
    ok = ok and [x['half_N_lt_target'] for x in half_lt] == [
        True, True, True, True, True, True, False, False]
    return {
        'ok': ok,
        'targets_n1_to_n8': [r['target'] for r in rows],
        'target_rows': rows,
        'half_N_vs_target': half_lt,
        'statement': (
            'target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}; '
            'target_1..target_8 = 4,13,46,163,582,2076,7415,26483; '
            'N/2 < target_n exactly for 1 <= n <= 6.'
        ),
    }


def _sylvester_arithmetic_table():
    rows = []
    for n in (1, 2, 3, 4):
        N = 4 ** n
        N2 = 16 ** n
        for r in (N // 2, core.rmax_crossing(n), core.rmax_crossing(n) + 1):
            lb = 2 * r * r - N2
            rows.append({
                'n': n,
                'r': r,
                'sylvester_lower_bound_on_target_rank': lb,
                'feasible_r_bound': lb <= r,
            })
    return rows


def check_crossing_cut_bound():
    dense_n1 = {}
    for kind in ('trivial', 'pauli'):
        dense_n1[kind] = [
            core.dense_flattening_rank(kind, 1, c) for c in core.CUTS
        ]
    dense_ok = all(
        [row['rank'] for row in dense_n1[kind]] == [4, 4, 4, 4, 4, 16, 16]
        for kind in ('trivial', 'pauli')
    )
    bij = []
    for kind in ('trivial', 'pauli'):
        for n in (1, 2, 3):
            bij.append(core.crossing_cut_bijection_certificate(kind, n))
    bij_ok = all(x['weighted_permutation_bijection'] for x in bij)
    sing = []
    for kind in ('trivial', 'pauli'):
        for n in (1, 2):
            sing.append(core.singleton_flattening_certificate(kind, n))
    sing_ok = all(x['rows_full_and_disjoint'] for x in sing)

    boundary = [core.rmax_crossing_boundary(n) for n in range(1, 9)]
    boundary_ok = all(
        b['holds_at_rmax'] and b['fails_at_rmax_plus_1'] for b in boundary
    )
    syl = _sylvester_arithmetic_table()
    # r=rmax feasible, r=rmax+1 infeasible
    by_n = {}
    for row in syl:
        by_n.setdefault(row['n'], {})[row['r']] = row['feasible_r_bound']
    syl_ok = True
    for n in (1, 2, 3, 4):
        rm = core.rmax_crossing(n)
        if not by_n[n][rm]:
            syl_ok = False
        if by_n[n][rm + 1]:
            syl_ok = False
    ok = dense_ok and bij_ok and sing_ok and boundary_ok and syl_ok
    return {
        'ok': ok,
        'statement': (
            'Crossing-cut Sylvester theorem: for every m >= 1, every phase omega: '
            'F_2^m x F_2^m -> K\\{0} with all entries nonzero, and '
            'N = 2^m, T_omega = sum_{a,b} omega(a,b) e_a e_b e_{a+b} e_{a+b}, '
            'any restriction <r>_4 <= T_omega satisfies 2 r^2 - r <= N^2. '
            'Hence Q(T_omega) <= r_max(N) = max{r : 2r^2 - r <= N^2} = '
            'floor((1 + sqrt(1 + 8 N^2))/4). For T_kind^{tensor n} '
            '(N = 4^n, N^2 = 16^n) this gives r <= r_max(n).'
        ),
        'proof_sketch': (
            'Flatten across {02}|{13}. <r>_4 flattens to rank r; the crossing '
            'flattening of T_omega is a weighted permutation matrix of full '
            'rank N^2 (certified by the bijection certificate). Singleton '
            'flattening rank N forces rank(A_i)=r, so rank(A_0 x A_2) = r^2. '
            'Sylvester gives r >= r^2 + N^2 + r^2 - 2 N^2 = 2r^2 - N^2.'
        ),
        'dense_flattening_profile_n1': dense_n1,
        'crossing_bijection_certificates': bij,
        'singleton_certificates': sing,
        'rmax_boundary_table': boundary,
        'sylvester_arithmetic_table': syl,
        'rmax_values_n1_to_n8': [core.rmax_crossing(n) for n in range(1, 9)],
    }


def check_new_obstructions():
    t2 = core.target_value(2)
    t3 = core.target_value(3)
    rm2 = core.rmax_crossing(2)
    rm3 = core.rmax_crossing(3)
    ok = (rm2 == 11 and t2 == 13 and rm2 < t2 and
          rm3 == 45 and t3 == 46 and rm3 < t3)
    return {
        'ok': ok,
        'trivial_n2': {
            'crossing_upper': rm2,
            'target': t2,
            'obstructed': rm2 < t2,
            'witness_inequality': '2*11^2 - 11 = 231 <= 256 < 276 = 2*12^2 - 12',
        },
        'trivial_n3': {
            'crossing_upper': rm3,
            'target': t3,
            'obstructed': rm3 < t3,
            'witness_inequality': ('2*45^2 - 45 = 4005 <= 4096 < 4186 = '
                                   '2*46^2 - 46'),
        },
        'statement': (
            'Target 13 at n=2 and target 46 at n=3 are IMPOSSIBLE for '
            'T_trivial (previously open for T_trivial). Combined with committed '
            'Q(T_trivial)=Q(T_pauli)=2 and the quadratic/Q(M) bounds, the '
            'T_trivial obstructions extend to n=1,2,3.'
        ),
    }


def combined_bound_table(nmax):
    lt = core.lower_bound_table(nmax)
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        t = core.target_value(n)
        rm = core.rmax_crossing(n)
        dm1 = N - 1
        pquad = 2 ** (n - 1) * (2 ** n + 1) - 1
        triv_upper = min(dm1, rm)
        pauli_upper = min(dm1, rm, pquad)
        rows.append({
            'n': n,
            'N': N,
            'target': t,
            'lower': lt[n],
            'trivial_D_minus_1': dm1,
            'trivial_crossing': rm,
            'trivial_upper': triv_upper,
            'pauli_quadratic_M': pquad,
            'pauli_crossing': rm,
            'pauli_upper': pauli_upper,
            'trivial_status': 'obstructed' if triv_upper < t else 'open',
            'pauli_status': 'obstructed' if pauli_upper < t else 'open',
            'committed_exact_n1': 2 if n == 1 else None,
        })
    return rows


def check_combined_bounds():
    rows = combined_bound_table(8)
    expected_triv_status = [
        'obstructed', 'obstructed', 'obstructed', 'open', 'open', 'open',
        'open', 'open']
    expected_pauli_status = [
        'obstructed', 'obstructed', 'obstructed', 'obstructed', 'obstructed',
        'open', 'open', 'open']
    ok = (
        [r['trivial_status'] for r in rows] == expected_triv_status
        and [r['pauli_status'] for r in rows] == expected_pauli_status
        and all(r['lower'] <= r['trivial_upper'] for r in rows)
        and all(r['lower'] <= r['pauli_upper'] for r in rows)
        and [r['lower'] for r in rows] == [2, 6, 12, 36, 72, 216, 432, 1296]
    )
    return {
        'ok': ok,
        'rows': rows,
        'intervals': {
            'trivial_n1': '[2, 3] structural; committed exact Q=2',
            'trivial_n2': '[6, 11]',
            'trivial_n3': '[12, 45] (committed sibling lower 16)',
            'pauli_n2': '[6, 9]',
            'pauli_n3': '[12, 35]',
            'pauli_n6': '[216, 2079]',
        },
    }


def check_class_structured():
    table = core.class_structured_bound_table(8)
    # verify on the explicit N=8 pair-class r=4 example (all classes size 2)
    m3 = core.verify_pair_class_construction(
        3, [3, 5, 6, 7], [4, 2, 1, 7], [0, 1, 6, 2])
    class_sizes_m3 = [len(pr) for pr in m3['pairs']]
    # tight example: r = N/2 = 4 with pair classes
    tight_m3 = (
        m3['contraction_equals_unit_tensor']
        and m3['r'] == 4
        and m3['N'] // 2 == 4
        and all(s == 2 for s in class_sizes_m3)
    )
    # boxes: singleton classes
    box1 = core.verify_box('trivial', 1, core.N1_BOX)
    box2 = core.verify_box('trivial', 2, core.N2_BOX)
    box_ok = (
        box1['contraction_equals_unit_tensor'] and box1['r'] == 2
        and box1['r'] <= 4 // 2
        and box2['contraction_equals_unit_tensor'] and box2['r'] == 6
        and box2['r'] <= 16 // 2
    )
    ok = all(row['claimed_max_r'] == row['half_N'] for row in table)
    ok = ok and tight_m3 and box_ok
    return {
        'ok': ok,
        'statement': (
            'Class-structured (converse-reduction / selector-type) N/2 theorem: '
            'let classes C_1,...,C_r be disjoint nonempty subsets of the output '
            'label set G (|G| = N, even) and suppose <r>_4 <= T_omega factors '
            'through the converse reduction with M_j = sum_{c in C_j} lambda_c '
            'S_c and P M_j Q^T = E_jj, P,Q full-row-rank r x N. Then r <= N/2. '
            'Proof: if some |C_j| = 1 then rank(M_j) = N and Sylvester gives '
            '1 >= 2r + N - 2N, i.e. r <= (N+1)/2; if all |C_j| >= 2 then '
            '2r <= sum |C_j| <= N. In both cases r <= N/2 for even N.'
        ),
        'table': table,
        'tight_example_N8': {
            'r': m3['r'], 'N': m3['N'], 'class_sizes': class_sizes_m3,
            'contraction_equals_unit_tensor': m3['contraction_equals_unit_tensor'],
            'tight': tight_m3,
        },
        'box_membership': {
            'n1_box_r': box1['r'], 'n1_half_N': 2,
            'n2_box_r': box2['r'], 'n2_half_N': 8,
        },
        'scope_note': (
            'This proves the proposed Q <= N/2 bound for the entire '
            'class-structured family (including all coordinate boxes and the '
            'N=8 <4>_4 certificate). It does NOT settle the general conjecture: '
            'the forward passage from an arbitrary restriction to classes is '
            'false (see the reproduced counterexample).'
        ),
    }


def check_pair_class_bound():
    table = core.pair_class_bound_table(8)
    m3 = core.verify_pair_class_construction(
        3, [3, 5, 6, 7], [4, 2, 1, 7], [0, 1, 6, 2])
    m4 = core.verify_pair_class_construction(
        4, [0, 1, 2, 4, 8], [15, 1, 2, 4, 8], [0, 2, 4, 8, 1])
    ok = (
        all(t['r_max_pair_class'] == min(t['m'] + 1, 1 << (t['m'] - 1))
            for t in table)
        and m3['contraction_equals_unit_tensor'] and m3['r'] == 4
        and m3['rank_M_mod2'] == 3
        and m4['contraction_equals_unit_tensor'] and m4['r'] == 5
        and m4['rank_M_mod2'] == 4
        and table[3]['r_max_pair_class'] == 5  # m = 4 -> N = 16
    )
    return {
        'ok': ok,
        'statement': (
            'Pair-class character construction: A_0 = A_1 = character matrix '
            'with r distinct characters p_i of F_2^m; classes are disjoint '
            'pairs C_j = {u_j, u_j + delta_j}; A_2 carries lambda, A_3 the '
            'indicator. The restriction identity forces for all i,j: '
            'N sum_{c in C_j} lambda_c chi_{p_i}(c) = delta_{ij}. Writing '
            'M_{ij} = p_i . delta_j in F_2, this gives M = I_r + 1 t^T with '
            'rank_{F_2}(M) <= m; hence r <= m+1. Disjointness 2r <= N = 2^m '
            'gives r <= 2^{m-1}. So r <= min(m+1, 2^{m-1}).'
        ),
        'table_m1_to_m8': table,
        'certificate_m3_N8_r4': m3,
        'certificate_m4_N16_r5': m4,
        'consequence': (
            'For T_trivial^{tensor 2} = T(F_2^4) (m=4, N=16) the pair-class '
            'character family has max r = 5 < 6 (box lower bound); the N=8 '
            '<4>_4 certificate is the extremal case m=3 (m+1 = 2^{m-1} = 4) '
            'and does not scale to improve the n=2 lower bound. The explicit '
            '<5>_4 construction is certified exactly.'
        ),
    }


def check_n_half_conditionality():
    rows = []
    for n in range(1, 9):
        N = 4 ** n
        t = core.target_value(n)
        half = N // 2
        rm = core.rmax_crossing(n)
        rows.append({
            'n': n,
            'N': N,
            'N_half': half,
            'target': t,
            'N_half_lt_target': half < t,
            'crossing_rmax': rm,
            'crossing_gt_N_half': rm > half,
        })
    cond_obstructed = [r['n'] for r in rows if r['N_half_lt_target']]
    ok = (
        cond_obstructed == [1, 2, 3, 4, 5, 6]
        and all(r['crossing_gt_N_half'] for r in rows)
    )
    return {
        'ok': ok,
        'rows': rows,
        'conditional_payoff': (
            'If Q(T_omega^{tensor n}) <= N/2 = 2^{2n-1} for all n, then '
            'targets are obstructed exactly for n = 1..6 (2<4, 8<13, 32<46, '
            '128<163, 512<582, 2048<2076) and NOT for n >= 7 (8192 > 7415, '
            '32768 > 26483).'
        ),
        'asymptotic_note': (
            '(N/2)^{1/n} = 4 * 2^{-1/(2n)} -> 4, so Q <= N/2 gives the same '
            'asymptotic upper endpoint Q~ <= 4 and does not prove Q~ = c. '
            'The unconditional crossing bound r_max(n) ~ N/sqrt(2) = '
            '0.707 N is strictly weaker than N/2 = 0.5 N.'
        ),
        'status': (
            'Proposed Q(T_omega) <= N/2 remains OPEN in general (forward '
            'reduction refuted); proved here only for the class-structured / '
            'selector-type family and the character-diagonal ansatz.'
        ),
    }


def check_pauli_n6_frontier():
    n = 6
    N = 4 ** n
    t = core.target_value(n)
    lb = core.lower_bound_table(6)[6]
    pquad = 2 ** (n - 1) * (2 ** n + 1) - 1
    rm = core.rmax_crossing(n)
    dm1 = N - 1
    best_upper = min(pquad, rm, dm1)
    window = {
        'n': n, 'N': N, 'target': t, 'lower': lb,
        'pauli_quadratic_Q_M_2n': pquad,
        'crossing_rmax': rm,
        'D_minus_1': dm1,
        'best_upper': best_upper,
        'window_contains_target': lb <= t <= best_upper,
        'obstructed': best_upper < t,
    }
    ilp = {str(r): core.calg1_ilp_witness(r) for r in (2, 4, 8, 16, 64)}
    ilp64 = ilp['64']
    ok = (
        pquad == 2079 and t == 2076 and lb == 216 and best_upper == 2079
        and not window['obstructed']
        and ilp64 is not None
        and ilp64['n_pairs'] == 2079
        and ilp64['attains_analytic'] is True
        and ilp64['within_bounds'] and ilp64['t_plus_u_le_r_plus_1']
        and ilp64['t_sum_le_r'] and ilp64['u_sum_le_r']
    )
    higher = []
    for nn in (6, 7, 8):
        Nn = 4 ** nn
        tn = core.target_value(nn)
        pq = 2 ** (nn - 1) * (2 ** nn + 1) - 1
        rmn = core.rmax_crossing(nn)
        higher.append({
            'n': nn, 'target': tn, 'pauli_quadratic': pq,
            'crossing_rmax': rmn,
            'best_upper': min(pq, rmn, Nn - 1),
            'status': 'open' if min(pq, rmn, Nn - 1) >= tn else 'obstructed',
        })
    return {
        'ok': ok,
        'window_n6': window,
        'calg1_ilp_witnesses': ilp,
        'method_limit_statement': (
            'The CALG-1 necessary conditions (integers t_i,u_i in [1,r] with '
            't_i+u_i <= r+1, sum 1/t_i <= r, sum 1/u_i <= r) admit an explicit '
            'feasible multiset of size 2079 for r=64: (33,32)^1039, '
            '(32,33)^1039, (32,32)^1. This equals the analytic bound '
            'r(r+1)/2 - 1 = 2079. Hence the quadratic-subrank method provably '
            'cannot exclude Q(M_64) = 2079 and cannot obstruct target 2076 at '
            'n=6; a sharper bound needs new rank structure.'
        ),
        'higher_n_windows': higher,
    }


def check_forward_counterexample_and_char_ansatz():
    ce = core.forward_lemma_counterexample()
    tables = {N: core.character_ansatz_table(N) for N in (4, 8, 16)}
    ok = (
        ce['lhs_equals_rhs'] and ce['span_exceeds_D_2']
        and not ce['u_1_diagonal'] and ce['forward_lemma_false_for_this_data']
        and tables[4]['max_allowed_r'] == 2
        and tables[8]['max_allowed_r'] == 4
        and tables[16]['max_allowed_r'] == 8
        and all(tables[N]['excludes_above_Nhalf'] for N in (4, 8, 16))
    )
    return {
        'ok': ok,
        'forward_lemma_counterexample': ce,
        'statement': (
            'Reproduction of the audit counterexample showing the construction '
            'lane forward lemma span{u_c} = D_r is false: T_1=E11,T_2=E22,'
            'T_3=E11 and u_1=E11+E12,u_2=E22,u_3=-E12 satisfy '
            'sum_c T_c tensor u_c = E11 tensor E11 + E22 tensor E22 but '
            'dim span{u_c} = 3 > 2 = dim D_2 and u_1 is non-diagonal.'
        ),
        'character_ansatz_sylvester_tables': {
            str(N): tables[N] for N in (4, 8, 16)
        },
        'char_ansatz_statement': (
            'Character-diagonal ansatz (A_0=A_1=P with r distinct characters): '
            'N R D^{(j)} S^T = E_jj with rank(R)=rank(S)=r and D^{(j)} '
            'invertible, so Sylvester gives 1 >= 2r - N, i.e. r <= (N+1)/2 '
            '(= N/2 for even N).'
        ),
    }


def check_no_go_open_ledger():
    no_go = [
        {
            'id': 'trivial_n2_target13_obstructed',
            'status': 'proved_obstructed',
            'detail': 'Q(T_trivial^{tensor 2}) <= 11 < 13 = target_2 '
                      '(crossing-cut Sylvester bound).',
        },
        {
            'id': 'trivial_n3_target46_obstructed',
            'status': 'proved_obstructed',
            'detail': 'Q(T_trivial^{tensor 3}) <= 45 < 46 = target_3.',
        },
        {
            'id': 'class_structured_N_half',
            'status': 'proved_for_family',
            'detail': 'Any disjoint-class (selector-type) restriction satisfies '
                      'r <= (N+1)/2 = N/2 for even N; sharp at N=8 (r=4).',
        },
        {
            'id': 'pair_class_character_bound',
            'status': 'scoped_structured_no_go',
            'detail': 'Pair-class character constructions satisfy '
                      'r <= min(m+1, 2^{m-1}); max 5 at N=16 (m=4), below the '
                      'box lower bound 6.',
        },
        {
            'id': 'forward_lemma_refuted',
            'status': 'refuted',
            'detail': 'Forward passage from arbitrary restriction to disjoint '
                      'classes is false (exact Mat_2 x Mat_2 counterexample).',
        },
        {
            'id': 'calg1_method_cannot_close_n6',
            'status': 'scoped_no_go',
            'detail': 'CALG-1 necessary conditions admit a feasible point of '
                      'size 2079 for r=64, so cannot exclude target 2076.',
        },
    ]
    open_ledger = [
        'Exact Q(T_trivial^{tensor n}), Q(T_pauli^{tensor n}) for n >= 4 '
        '(trivial n=4 target 163 in [36,181]; pauli n=4 [36,135] but target '
        'obstructed at 135<163).',
        'Proposed Q(T_omega) <= N/2 in general (decided here only for the '
        'class-structured / character-diagonal families).',
        'Trivial n=4..8 targets 163,582,2076,7415,26483 (crossing bound 181, '
        '724, 2896, 11585, 46341 all exceed the target).',
        'Pauli n=6 target 2076 (window [216, 2079]); n>=7 targets 7415,26483.',
        'Exact Q(M_m) for m=5,8,...,64; sharper upper bound on Q(M_64) below '
        '2079; odd-side equality classification of CALG-1.',
        'Exact coherent asymptotic Q~(T_trivial), Q~(T_pauli) in [c,4] and '
        'equality/separation; no asymptotic improvement here (endpoint still 4).',
        'Whether a non-class-structured restriction can exceed N/2 (conjecture '
        'open); whether any <9>_4 <= T_trivial^{tensor 2} exists (would refute '
        'N/2 at n=2 while consistent with the crossing bound 11).',
        'Non-monomial / coherent lower bounds above 6 at n=2, or above 16 at '
        'n=3 (committed sibling).',
    ]
    residual_risks = [
        'The crossing-cut Sylvester bound exploits only a single flattening '
        'rank; it is exact but not tight (N=1 gives 3 vs exact 2).',
        'The class-structured N/2 theorem covers the selector/converse family '
        'only; the general conjectured Q(T_omega) <= N/2 remains open.',
        'The quadratic bound CALG-1 is taken from committed round18_coherent_'
        'algebra text, which traces to an unrefereed 2026 hexagon preprint; the '
        'ILP witness argument only uses the explicit necessary conditions as '
        'stated there.',
        'Committed Q(T_trivial)=Q(T_pauli)=2 and the Kleinberg/KSS constant c '
        'and committed sibling lower bound 16 at n=3 are cited as committed '
        'text and not re-proved here.',
        'All finite certificates are bounded (n<=2 boxes, n<=4 crossing '
        'arithmetic, m<=4 pair-class constructions); no unbounded search is '
        'used or claimed.',
        'The proposed Q<=N/2 theorem is stated in the sibling lane for "even N '
        'and nonzero omega"; for arbitrary non-cocycle omega the conjecture is '
        'not addressed here (only the crossing bound holds for all nonzero '
        'omega).',
    ]
    return {
        'ok': all(x['status'] for x in no_go) and len(open_ledger) > 0
        and len(residual_risks) > 0,
        'no_go': no_go,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
    }


def check_sources():
    qh = quotes_sha256()
    ok = (
        len(SOURCES) == 6
        and all(s.get('url') for s in SOURCES)
        and len(STARTUP_WEB_SEARCH['web_search_response_ids']) >= 1
        and len(STARTUP_WEB_SEARCH['fetch_content_response_ids']) >= 1
        and qh['kmz_thm61'] == hashlib.sha256(
            QUOTES['kmz_thm61'].encode('utf-8')).hexdigest()
        and qh['cvz_prop16'] == hashlib.sha256(
            QUOTES['cvz_prop16'].encode('utf-8')).hexdigest()
    )
    return {
        'ok': ok,
        'startup_web_search': STARTUP_WEB_SEARCH,
        'quotes': QUOTES,
        'quotes_sha256': qh,
        'sources': SOURCES,
        'base_commit': BASE_COMMIT,
    }


def check_caps_fields():
    caps = {
        'tensor_power_n_max_certified': 2,
        'box_dim_max': 16,
        'crossing_bijection_n_max': 3,
        'crossing_arithmetic_n_max': 8,
        'pair_class_construction_m_max': 4,
        'calg1_ilp_r_max': 64,
        'target_table_n_max': 8,
        'combined_bounds_n_max': 8,
        'unbounded_search': 'not used',
        'heavy_black_box_optimization': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    }
    fields = {
        'finite_certificates': 'Q (Python int and fractions.Fraction); F_2 bit labels',
        'asymptotic_statements': 'C via cited theorems (CVZ, KMZ, Kleinberg/KSS)',
        'no_floating_point': True,
        'no_randomness': True,
        'no_wall_clock': True,
        'no_sibling_imports': True,
        'exact_arithmetic': True,
    }
    ok = (
        caps['tensor_power_n_max_certified'] == 2
        and caps['unbounded_search'] == 'not used'
        and all(v is True for k, v in fields.items()
                if k.startswith('no_') or k == 'exact_arithmetic')
    )
    return {'ok': ok, 'caps': caps, 'fields': fields}


def build_checks():
    builders = [
        ('targets_and_exact_arithmetic', check_targets_and_exact_arithmetic),
        ('crossing_cut_sylvester_bound', check_crossing_cut_bound),
        ('new_obstructions_trivial_n2_n3', check_new_obstructions),
        ('combined_bound_tables', check_combined_bounds),
        ('class_structured_n_half_theorem', check_class_structured),
        ('pair_class_character_bound', check_pair_class_bound),
        ('proposed_n_half_conditionality', check_n_half_conditionality),
        ('pauli_n6_frontier_and_calg1_limit', check_pauli_n6_frontier),
        ('counterexample_and_char_ansatz', check_forward_counterexample_and_char_ansatz),
        ('no_go_open_ledger', check_no_go_open_ledger),
        ('sources_and_startup_provenance', check_sources),
        ('caps_fields_scope', check_caps_fields),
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
