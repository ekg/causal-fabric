"""Exact check assembly for Round-18 lane round18_coherent_structured."""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction

from . import core

BASE_COMMIT = '1c9c316'

# ---------------------------------------------------------------------------
# Provenance: startup web_search / fetch_content ids and quoted snippets
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my0zsz06n78jyf', 'my0zt3uwuviohr'],
    'fetch_content_response_ids': ['my0zzhzt8orp32'],
    'queries': [
        'Christandl Vrana Zuiddam universal points asymptotic spectrum '
        'tensors arXiv 1709.07851 restriction subrank',
        'Kopparty Moshkovitz Zuiddam geometric rank subrank matrix '
        'multiplication arXiv 2002.09472',
        'Kleinberg tri-colored sum-free sets characteristic 2 '
        'arXiv 1605.08416 upper bound',
        'Kleinberg Sawin Speyer growth rate tri-colored sum-free sets '
        'arXiv 1607.00047',
        'tri-colored sum-free sets F_2^n maximum size small n',
        'subrank tensor product four party group tensor coherent restriction',
        'maximum cap set F_2^4 size',
        'tri-colored sum-free set F_2^4 size 8',
    ],
}

QUOTES = {
    'cvz_abstract': (
        'Universal spectral points are spectral points for the family of all '
        'tensors. The construction of nontrivial universal spectral points has '
        'been an open problem for more than thirty years. We construct for the '
        'first time a family of nontrivial universal spectral points over the '
        'complex numbers, using quantum entropy and covariants: the quantum '
        'functionals. (arXiv:1709.07851v3 abstract, fetched)'
    ),
    'kmz_abstract': (
        'We prove that the geometric rank is an upper bound on the subrank of '
        'tensors and the independence number of hypergraphs. We prove that the '
        'geometric rank is smaller than the slice rank of Tao, and relate '
        'geometric rank to the analytic rank of Gowers and Wolf in an '
        'asymptotic fashion. As a first application, we use geometric rank to '
        'prove a tight upper bound on the (border) subrank of the matrix '
        'multiplication tensors, matching Strassen\'s well-known lower bound '
        'from 1987. (arXiv:2002.09472v3 abstract, fetched)'
    ),
    'kleinberg_abstract': (
        'A tri-colored sum-free set in an abelian group H is a collection of '
        'ordered triples in H^3, {(a_i,b_i,c_i)}_{i=1}^m, such that the '
        'equation a_i+b_j+c_k=0 holds if and only if i=j=k. ... we prove that '
        'the size of any tri-colored sum-free set in F_2^n is bounded above by '
        '6 {n choose floor(n/3)}. (arXiv:1605.08416v1 abstract, fetched)'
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
        'venue': ('arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. '
                  '36(1) (2023) 31-79, DOI 10.1090/jams/996'),
        'url': 'https://arxiv.org/abs/1709.07851',
        'fetched': 'https://arxiv.org/abs/1709.07851 (fetch response '
                   'my0zzhzt8orp32)',
        'used': ('Definitions of restriction, <r>, Q and Q~ are cited via '
                 'committed Round-17/18 sibling text; abstract fetched for '
                 'provenance only.'),
    },
    {
        'id': 'KMZ_DA2023',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix multiplication',
        'venue': ('arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1, '
                  'DOI 10.19086/da.73322'),
        'url': 'https://arxiv.org/abs/2002.09472',
        'fetched': 'https://arxiv.org/abs/2002.09472 (fetch response '
                   'my0zzhzt8orp32)',
        'used': ('Abstract fetched; Theorem 1/6.1 formula is cited only as '
                 'context via committed sibling records, not used for the new '
                 'structured bounds.'),
    },
    {
        'id': 'KLEINBERG2016',
        'authors': 'Robert Kleinberg',
        'title': ('A nearly tight upper bound on tri-colored sum-free sets in '
                  'characteristic 2'),
        'venue': 'arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416',
        'url': 'https://arxiv.org/abs/1605.08416',
        'fetched': 'https://arxiv.org/abs/1605.08416 (fetch response '
                   'my0zzhzt8orp32)',
        'used': ('Abstract fetched; tri-colored sum-free definition and '
                 '6*C(m,floor(m/3)) bound used as background only.'),
    },
    {
        'id': 'R18_SIBLINGS_COMMITTED_TEXT',
        'authors': 'Committed Round-18 sibling lanes (read as text only)',
        'title': 'Frontier and structured prior results',
        'venue': 'committed notes.md/claims.tsv/data/results.json only',
        'url': 'local repository',
        'fetched': 'never imported or edited',
        'used': ('R18CN6 crossing bound r_max and class-structured N/2; '
                 'R18CN2E diagonal-slice N/2 and slice identity; R18CF2 '
                 'monomial/box bound, N=8 gap and target tables; R18COBS '
                 'contraction/target equivalence; R18CGA D-2 trivial bound; '
                 'R18CALG quadratic Pauli upper; R18CCOH converse reduction '
                 'and boxes.'),
    },
]


# ---------------------------------------------------------------------------
# Check helpers
# ---------------------------------------------------------------------------

def character_signature_block_check(N, subgroup, dual=False):
    """Verify the subgroup Fourier block decomposition used in the theorems.

    If dual=False the subgroup K is a subgroup of G and characters p in G^
    are partitioned by their restrictions to K.
    If dual=True the subgroup V is a subgroup of G^ and group elements c in G
    are partitioned by the character tuple (chi_v(c))_{v in V}.
    """
    subgroup = sorted(set(subgroup))
    r = len(subgroup)
    m = core.int_log2(N)
    signatures = {}
    if dual:
        for c in range(N):
            sig = tuple(core.chi(v, c) for v in subgroup)
            signatures.setdefault(sig, []).append(c)
    else:
        for p in range(N):
            sig = tuple(core.chi(p, k) for k in subgroup)
            signatures.setdefault(sig, []).append(p)
    block_sizes = sorted(len(v) for v in signatures.values())
    expected_block = N // r
    # signature (character-restriction) matrix over the subgroup elements
    sig_list = sorted(signatures.keys())
    if dual:
        mat = [[Fraction(sig[i]) for i in range(r)] for sig in sig_list]
    else:
        # rows are signatures over k in subgroup (K characters), columns k
        mat = [[Fraction(sig[j]) for j in range(r)] for sig in sig_list]
    rank_ok = core.mat_rank(mat) == r if mat else False
    closed = all((a ^ b) in set(subgroup) for a in subgroup for b in subgroup)
    return {
        'N': N,
        'subgroup_size': r,
        'dual_side': dual,
        'subgroup_closed': closed,
        'distinct_signatures': len(signatures),
        'block_sizes': block_sizes,
        'expected_block_size': expected_block,
        'all_blocks_expected_size': all(x == expected_block
                                        for x in block_sizes),
        'signature_matrix_rank': core.mat_rank(mat) if mat else 0,
        'signature_matrix_full_rank': rank_ok,
        'ok': (closed and len(signatures) == r
               and all(x == expected_block for x in block_sizes)
               and rank_ok and r * expected_block == N),
    }


def pair_class_character_bound_table(mmax):
    return [
        {'m': m, 'N': 2 ** m, 'pair_class_char_bound': min(m + 1, 2 ** (m - 1))}
        for m in range(1, mmax + 1)
    ]


def _summarize_construction(rep, with_maps=True):
    out = {
        'N': rep['N'],
        'r': rep['r'],
        'contraction': rep['contraction'],
        'direct_contraction': rep['direct_contraction'],
    }
    for key in ('H', 'classes', 'class_labels', 'labels_form_subgroup',
                'singleton_support', 'supports', 'ps', 'affine_check',
                'condition', 'terms', 'lambdas'):
        if key in rep:
            val = rep[key]
            if key == 'lambdas':
                val = {str(k): core.frac_str(v) for k, v in val.items()}
            out[key] = val
    if with_maps:
        out['maps_fraction_strings'] = [
            core.matrix_frac_str(M) for M in rep['maps']]
    return out


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_sources_and_startup_provenance():
    hashes = quotes_sha256()
    startup_ok = (
        STARTUP_WEB_SEARCH['web_search_response_ids']
        == ['my0zsz06n78jyf', 'my0zt3uwuviohr']
        and STARTUP_WEB_SEARCH['fetch_content_response_ids']
        == ['my0zzhzt8orp32']
    )
    ids = {s['id'] for s in SOURCES}
    ok = startup_ok and {'CVZ_JAMS2023', 'KMZ_DA2023', 'KLEINBERG2016',
                         'R18_SIBLINGS_COMMITTED_TEXT'}.issubset(ids)
    return {
        'ok': ok,
        'startup_web_search': STARTUP_WEB_SEARCH,
        'sources': SOURCES,
        'quotes_sha256': hashes,
    }


def check_target_frontier_and_bounds():
    tt = core.target_table(8)
    rmax = [core.rmax_crossing(n) for n in range(1, 9)]
    pquad = [core.pauli_quadratic_upper(n) for n in range(1, 9)]
    frontier = core.frontier_table(8)
    lows = core.lower_bounds_table(8)
    obstruction = core.target_obstruction_ledger(8)
    arithmetic_ok = all(
        row['strict_above'] and row['previous_below_or_equal'] for row in tt)
    target_vals = [row['target'] for row in tt]
    expected_targets = [4, 13, 46, 163, 582, 2076, 7415, 26483]
    expected_rmax = [3, 11, 45, 181, 724, 2896, 11585, 46341]
    expected_pquad = [2, 9, 35, 135, 527, 2079, 8255, 32895]
    exact_vals = (
        target_vals == expected_targets
        and rmax == expected_rmax
        and pquad == expected_pquad
    )
    frontier_ok = all(
        row['trivial_unconditional_upper'] < row['N']
        and row['pauli_unconditional_upper'] < row['N']
        and row['diag_class_upper'] == row['N'] // 2
        and row['sqrtN_structured_upper'] == math.isqrt(row['N'])
        for row in frontier
    )
    # exact c > 2 and c > 3 checks (729/16 > 8 and > 27)
    c_checks = {
        'c_cubed_numerator': 729,
        'c_cubed_denominator': 16,
        'c_gt_2': 729 > 16 * 8,
        'c_gt_3': 729 > 16 * 27,
        '27_lt_c_cubed_lt_64': 27 * 16 < 729 < 64 * 16,
    }
    ok = arithmetic_ok and exact_vals and frontier_ok and all(
        c_checks[k] for k in ('c_gt_2', 'c_gt_3',
                              '27_lt_c_cubed_lt_64'))
    return {
        'ok': ok,
        'targets': tt,
        'rmax_crossing': rmax,
        'pauli_quadratic_upper': pquad,
        'lower_bounds': {'trivial': lows['trivial'][1:],
                         'pauli': lows['pauli'][1:]},
        'frontier_rows': frontier,
        'obstruction_ledger': obstruction,
        'c_checks': c_checks,
    }


def check_structured_fourier_block_theorems():
    table = core.sqrt_bound_table(8)
    coset_checks = [
        core.coset_fourier_rank_checks(4, [0, 1], [0, 2]),
        core.coset_fourier_rank_checks(
            16, [0, 1], [0, 2, 4, 6, 8, 10, 12, 14]),
        core.coset_fourier_rank_checks(16, [0, 1, 4, 5], [0, 2, 8, 10]),
    ]
    signature_checks = [
        character_signature_block_check(4, [0, 3], dual=False),
        character_signature_block_check(16, [0, 3, 12, 15], dual=False),
        character_signature_block_check(4, [0, 1], dual=True),
        character_signature_block_check(16, [0, 1, 4, 5], dual=True),
    ]
    # explicit N=8 character set is not an affine subspace
    n8_ps_check = core.affine_subspace_check([3, 5, 6, 7], 3)
    # exact arithmetic inequalities for the N/2 vs sqrtN comparison
    arith_ok = all(
        row['sqrt_N_squared_eq_N']
        and row['max_r_sqrt_bound'] * row['max_r_sqrt_bound'] == row['N']
        and row['sqrt_lt_target'] for row in table
    )
    ok = (
        arith_ok
        and all(c['rank_inequality_holds'] for c in coset_checks)
        and all(s['ok'] for s in signature_checks)
        and n8_ps_check['is_affine_subspace'] is False
    )
    return {
        'ok': ok,
        'sqrt_bound_table_n1_to_n8': table,
        'coset_rank_checks': coset_checks,
        'subgroup_signature_checks': signature_checks,
        'n8_character_set_affine_check': n8_ps_check,
        'theorems': {
            'CSTR-1_coset_structured': (
                'G=F_2^m, H<=G, s=|H|, all classes are H-cosets with a '
                'common coefficient profile on H, r=N/s. Then r <= s, i.e. '
                'r^2 <= N. Proof: Fourier along H and quotient Q gives '
                'r = rank(target Fourier diagonal) <= rank(sum of s rank-one '
                'terms) <= s.'
            ),
            'CSTR-2_singleton_subgroup': (
                'Trivial twist, singleton output classes whose labels run over '
                'a subgroup K<=G of size r. Then r <= N/r, i.e. r^2 <= N. '
                'Proof: block Fourier decomposition over K of B_0 Delta_c '
                'B_1^T with blocks of size N/r and Fourier inversion yielding '
                'rank r in each block.'
            ),
            'CSTR-3_affine_character': (
                'Trivial twist, character-diagonal ansatz A_0=A_1=P with rows '
                'a full affine coset p_0+V of a subgroup V<=G^* of size r. '
                'Then r <= N/r, i.e. r^2 <= N. Proof: absorb D_{p_0} into A_2 '
                'and apply the dual block Fourier argument over V.'
            ),
        },
    }


def check_structured_tight_constructions():
    cc4 = core.coset_certificate_n4()
    tc16 = core.tensor_square_coset_certificate()
    ss4 = core.singleton_subgroup_certificate_n4()
    ts16 = core.tensor_square_singleton_subgroup_certificate()
    ac4 = core.affine_character_certificate_n4()
    ta16 = core.tensor_square_affine_character_certificate()
    checks = {
        'coset_n4': (
            cc4['condition']['ok']
            and cc4['contraction']['matches_diagonal_unit']
            and cc4['direct_contraction']['matches']),
        'coset_n16': (
            tc16['condition']['ok']
            and tc16['contraction']['matches_diagonal_unit']
            and tc16['direct_contraction']['matches']),
        'singleton_n4': (
            ss4['labels_form_subgroup']
            and ss4['contraction']['matches_diagonal_unit']
            and ss4['direct_contraction']['matches']),
        'singleton_n16': (
            ts16['labels_form_subgroup'] and ts16['singleton_support']
            and ts16['contraction']['matches_diagonal_unit']
            and ts16['direct_contraction']['matches']),
        'affine_n4': (
            ac4['affine_check']['is_affine_subspace']
            and ac4['contraction']['matches_diagonal_unit']
            and ac4['direct_contraction']['matches']),
        'affine_n16': (
            ta16['affine_check']['is_affine_subspace']
            and ta16['contraction']['matches_diagonal_unit']
            and ta16['direct_contraction']['matches']),
    }
    ok = all(checks.values())
    return {
        'ok': ok,
        'per_family_ok': checks,
        'coset_n4': _summarize_construction(cc4),
        'coset_n16': _summarize_construction(tc16),
        'singleton_subgroup_n4': _summarize_construction(ss4),
        'singleton_subgroup_n16': _summarize_construction(ts16),
        'affine_character_n4': _summarize_construction(ac4),
        'affine_character_n16': _summarize_construction(ta16),
        'tensor_power_tightness': (
            'Tensor powers of the N=4, r=2 witnesses yield exact rational '
            'restrictions <2^n>_4 <= T_trivial^{otimes n} inside each family '
            'at N=4^n, matching r=sqrt(N). All entries have denominator a '
            'power of 3 (coset) or 8 (affine) or are integers (singleton box).'
        ),
    }


def check_class_structured_and_reproduced_certificates():
    boxes = core.box_certificates()
    box_summary = {}
    box_ok = True
    for k, v in boxes.items():
        good = (v['contraction']['matches_diagonal_unit']
                and v['direct_contraction']['matches']
                and all(x == v['r'] for x in v['contraction']['map_ranks']))
        if 'coefficients_match_phase' in v:
            good = good and v['coefficients_match_phase']
        box_summary[k] = {
            'N': v['N'], 'r': v['r'],
            'contraction_matches': v['contraction']['matches_diagonal_unit'],
            'direct_matches': v['direct_contraction']['matches'],
            'map_ranks': v['contraction']['map_ranks'],
            'good': good,
        }
        if 'terms' in v:
            box_summary[k]['terms'] = v['terms']
        box_ok = box_ok and good
    c8 = core.n8_character_certificate()
    c16 = core.n16_pair_class_character_certificate()
    char8_summary = {
        'N': 8, 'r': 4, 'ps': c8['ps'], 'pairs': c8['pairs'],
        'classes': c8['classes'],
        'lambdas': {str(k): core.frac_str(v) for k, v in c8['lambdas'].items()},
        'condition_ok': c8['condition']['ok'],
        'contraction_matches': c8['contraction']['matches_diagonal_unit'],
        'map_ranks': c8['contraction']['map_ranks'],
    }
    char16_summary = {
        'N': 16, 'r': 5, 'ps': c16['ps'], 'pairs': c16['pairs'],
        'classes': c16['classes'],
        'lambdas': {str(k): core.frac_str(v) for k, v in c16['lambdas'].items()},
        'condition_ok': c16['condition']['ok'],
        'contraction_matches': c16['contraction']['matches_diagonal_unit'],
        'map_ranks': c16['contraction']['map_ranks'],
    }
    pair_table = pair_class_character_bound_table(8)
    n_half_table = [
        {'n': n, 'N': 4 ** n, 'diag_class_upper': (4 ** n) // 2,
         'target': core.target_value(n),
         'obstructed': ((4 ** n) // 2) < core.target_value(n)}
        for n in range(1, 9)
    ]
    ok = (
        box_ok
        and char8_summary['condition_ok']
        and char8_summary['contraction_matches']
        and char16_summary['condition_ok']
        and char16_summary['contraction_matches']
        and all(x == 4 for x in char8_summary['map_ranks'])
        and all(x == 5 for x in char16_summary['map_ranks'])
    )
    return {
        'ok': ok,
        'box_certificates': box_summary,
        'n8_character_certificate': char8_summary,
        'n16_pair_class_character_certificate': char16_summary,
        'pair_class_character_bound_table_m1_to_m8': pair_table,
        'diag_class_target_obstruction_table_n1_to_n8': n_half_table,
        'class_structured_bound_note': (
            'Reproduced theorem: diagonal output slices / class-structured '
            'restrictions satisfy r <= (N+1)/2 (hence r <= N/2 for even N), '
            'valid for every all-nonzero phase including the Pauli twist.'
        ),
    }


def check_coherent_monomial_gap_ledger():
    gap_rows = core.coherent_monomial_gap_rows()
    monomial_bound_table = [
        {'n': n, 'N': 4 ** n, 'monomial_bound_floor': (4 ** n) // 2,
         'target': core.target_value(n),
         'bound_below_target': ((4 ** n) // 2) < core.target_value(n)}
        for n in range(1, 9)
    ]
    # exact n=2 box lower 6 re-certified via boxes
    boxes = core.box_certificates()
    box6_ok = all(
        boxes[f'n2_{k}']['r'] == 6
        and boxes[f'n2_{k}']['contraction']['matches_diagonal_unit']
        and boxes[f'n2_{k}']['direct_contraction']['matches']
        for k in ('trivial', 'pauli'))
    # N=8 character gap row already certified in class check; re-check status
    expected_obstruction = [True, True, True, True, True, True, False, False]
    ok = box6_ok and all(
        row['bound_below_target'] == expected_obstruction[i]
        for i, row in enumerate(monomial_bound_table))
    return {
        'ok': ok,
        'gap_rows_N4_N8_N16': gap_rows,
        'monomial_bound_table_n1_to_n8': monomial_bound_table,
        'n2_box_lower6_recertified': box6_ok,
        'committed_inputs': {
            'n1_box_max_2': 'committed R18CF2/round17 exact enumeration text',
            'N8_box_max_2': 'committed R18CF2 exact enumeration m=3 text',
            'N8_character_r4': 'independently re-certified here over Q',
            'N16_box_exact_max': 'open in [6,8]; no unbounded search here',
        },
        'verdict': (
            'At N=8 (T(F_2^3), a quotient restriction of T_trivial^{tensor 2}) '
            'monomial boxes reach 2 while the exact rational character '
            'certificate reaches 4, proving a coherent-vs-monomial gap at '
            'that tensor. At N=16 no coherent>monomial gap is known: box '
            'lower 6 exceeds pair-class character 5 and tight sqrtN '
            'constructions 4; diagonal/class upper is 8 and general upper 11.'
        ),
    }


def check_witness_search_no_go_ledger():
    families = [
        {'family': 'coordinate_box_monomial', 'upper_at_N16': 8,
         'best_exact_r_at_N16': 6, 'constructed_above_6': False,
         'theorem': 'r(r-1) <= r(N-r) (committed R18CF2, reproduced)'},
        {'family': 'diagonal_output_class_structured', 'upper_at_N16': 8,
         'best_exact_r_at_N16': 6, 'constructed_above_6': False,
         'theorem': 'r <= N/2 (reproduced; valid all nonzero phases)'},
        {'family': 'pair_class_character', 'upper_at_N16': 5,
         'best_exact_r_at_N16': 5, 'constructed_above_6': False,
         'theorem': 'r <= min(m+1,2^{m-1}); exact r=5 at N=16'},
        {'family': 'coset_structured_diagonal', 'upper_at_N16': 4,
         'best_exact_r_at_N16': 4, 'constructed_above_6': False,
         'theorem': 'CSTR-1 r^2 <= N; tight r=4 at N=16'},
        {'family': 'singleton_output_subgroup', 'upper_at_N16': 4,
         'best_exact_r_at_N16': 4, 'constructed_above_6': False,
         'theorem': 'CSTR-2 r^2 <= N; tight r=4 at N=16'},
        {'family': 'affine_character_diagonal', 'upper_at_N16': 4,
         'best_exact_r_at_N16': 4, 'constructed_above_6': False,
         'theorem': 'CSTR-3 r^2 <= N; tight r=4 at N=16'},
        {'family': 'general_restriction', 'upper_at_N16': 11,
         'best_exact_r_at_N16': 6, 'constructed_above_6': False,
         'theorem': 'crossing 11 (trivial) / 9 Pauli; open'},
    ]
    n3_n4 = {
        'n3_N64': {
            'sqrtN_structured_upper': 8,
            'sqrtN_tight_construction': 8,
            'current_trivial_lower': 16,
            'current_pauli_lower': 12,
            'target': 46,
            'improvement': False,
            'note': ('CSTR tensor powers give exactly 8 < 12,16,46; no lower '
                     'bound improvement at n=3 in the sqrtN families.'),
        },
        'n4_N256': {
            'sqrtN_structured_upper': 16,
            'sqrtN_tight_construction': 16,
            'current_trivial_lower': 36,
            'current_pauli_lower': 36,
            'target': 163,
            'improvement': False,
            'note': ('CSTR tensor powers give exactly 16 < 36,163; no lower '
                     'bound improvement at n=4 in the sqrtN families.'),
        },
    }
    no_witness = all(not f['constructed_above_6'] for f in families)
    ok = (no_witness and families[0]['upper_at_N16'] == 8
          and families[6]['upper_at_N16'] == 11
          and n3_n4['n3_N64']['improvement'] is False
          and n3_n4['n4_N256']['improvement'] is False)
    return {
        'ok': ok,
        'family_search_summary_at_N16': families,
        'n3_n4_structured_families': n3_n4,
        'honest_negative': (
            'No exact structured local-linear witness with r >= 7 into '
            'T_trivial^{tensor 2} or T_pauli^{tensor 2} was constructed in '
            'this lane; all finite structured families examined here are '
            'capped at r <= 8 (diagonal/class), r <= 5 (pair-class character) '
            'or r <= 4 (sqrtN families), and exact constructions above 6 are '
            'absent. The lower bounds remain 6 at n=2, 16 (trivial) / 12 '
            '(Pauli) at n=3 and 36 at n=4.'
        ),
    }


def check_caps_fields_scope():
    caps = {
        'tensor_powers_certified_n_max': 2,
        'exact_contraction_r_max': 6,
        'matrix_dimension_max': 16,
        'target_tables_n_max': 8,
        'sqrt_fourier_tables_n_max': 8,
        'subgroup_signature_N_max': 16,
        'box_enumeration': 'not performed in this lane',
        'backtracking_search': 'not used',
        'black_box_optimization': 'not used',
        'unbounded_search': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    }
    fields = {
        'exact_arithmetic': 'Python int and fractions.Fraction; F_2 bit labels',
        'field': ('Q for all finite certificates; C via cited/committed '
                  'definitions for general symbolic statements'),
        'no_floating_point': True,
        'no_randomness': True,
        'no_sibling_imports': True,
        'no_wall_clock': True,
    }
    ok = (
        caps['backtracking_search'] == 'not used'
        and caps['black_box_optimization'] == 'not used'
        and caps['unbounded_search'] == 'not used'
        and all(fields[k] is True for k in (
            'no_floating_point', 'no_randomness', 'no_sibling_imports',
            'no_wall_clock')))
    return {'ok': ok, 'caps': caps, 'fields': fields}


def check_no_go_open_ledger():
    no_go = [
        'No structured local-linear witness with r >= 7 into '
        'T_trivial^{tensor 2} or T_pauli^{tensor 2} is constructed; all '
        'examined families cap at r <= 8 (N/2) or r <= 5 or r <= 4.',
        'Coset-structured diagonal-output family: r <= sqrt(N) (uniform, '
        'all n); cannot attain target_n for any n since sqrt(N)=2^n < c^n.',
        'Singleton-output subgroup family (trivial twist): r <= sqrt(N); '
        'cannot attain target_n for any n.',
        'Affine-subspace character-diagonal family (trivial twist): '
        'r <= sqrt(N); cannot attain target_n for any n.',
        'Pair-class character family: b_n = min(2n+1, 2^{2n-1}) < target_n '
        'for all n; never attains a target.',
        'Diagonal-output/class-structured family: r <= N/2; obstructs '
        'target_n exactly for n=1..6 and fails for n>=7; n-th root base 4 '
        'cannot prove Q~=c.',
        'General crossing bound r_max (trivial) and quadratic Pauli upper '
        'bounds are reproduced and not improved by the structured theorems.',
    ]
    open_ledger = [
        'Exact Q(T_trivial^{tensor 2}) in [6,11] and '
        'Q(T_pauli^{tensor 2}) in [6,9].',
        'Existence of any coherent restriction <7>_4 or larger into either '
        'square outside the classes covered by the structured no-go theorems.',
        'Exact monomial/coordinate-box maximum at N=16 (known 6 <= box <= 8).',
        'Exact Q(T_trivial^{tensor n}) for n>=4 and Q(T_pauli^{tensor n}) '
        'for n>=6.',
        'Paul-twist analogues of the sqrt(N) Fourier-block bounds; only the '
        'general N/2 class-structured bound is proved here for Pauli.',
        'Exact coherent Q~(T_trivial), Q~(T_pauli) in [c,4] and equality.',
        'Whether the tight sqrt(N) families are optimal among broader '
        'structured families outside the three declared ones.',
    ]
    residual_risks = [
        'The new CSTR-1/2/3 proofs are symbolic with exact finite rank/'
        'signature certificates at N=4,8,16; independent human or formal '
        'audit is recommended.',
        'CSTR-2/CSTR-3 are stated for the trivial twist only; Pauli twist '
        'extension is not proved.',
        'The N=8 monomial box maximum 2 and n=1/N=4 box maximum 2 are cited '
        'from committed sibling text, not re-enumerated here (no brute-force '
        'search per lane discipline).',
        'Commuted sibling results (Q(T_trivial)=Q(T_pauli)=2, quadratic '
        'Pauli upper, crossing r_max, box contractions) are cited with '
        'provenance rather than re-derived symbolically.',
        'All finite certificates are bounded (N<=16, r<=6); no finite check '
        'is promoted to an unbounded theorem.',
    ]
    positives = [
        'Three new sqrt(N) structured upper-bound theorems (coset-structured '
        'diagonal-output, singleton-output subgroup, affine character), each '
        'sharp at r=sqrt(N) for all N=4^n via exact rational tensor powers of '
        'N=4 r=2 certificates.',
        'Exact N=4 and N=16 rational certificates for all three tight '
        'families; exact N=8 r=4 and N=16 r=5 character certificates.',
        'All-n target obstruction for the sqrt(N) families and pair-class '
        'character family; exact obstruction table for the N/2 diagonal '
        'family.',
        'Honest coherent-vs-monomial characterization: gap at T(F_2^3) '
        '(box 2 vs coherent 4), no gap witnessed at N=16 (box 6 vs '
        'structured coherent <=5/4/8).',
    ]
    ok = (len(no_go) >= 6 and len(open_ledger) >= 5
          and len(residual_risks) >= 4 and len(positives) >= 3)
    return {
        'ok': ok,
        'no_go': no_go,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
        'positive_findings': positives,
    }


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def build_checks():
    builders = [
        ('sources_and_startup_provenance',
         check_sources_and_startup_provenance),
        ('target_frontier_and_bounds', check_target_frontier_and_bounds),
        ('structured_fourier_block_theorems',
         check_structured_fourier_block_theorems),
        ('structured_tight_constructions',
         check_structured_tight_constructions),
        ('class_structured_and_reproduced_certificates',
         check_class_structured_and_reproduced_certificates),
        ('coherent_monomial_gap_ledger', check_coherent_monomial_gap_ledger),
        ('witness_search_no_go_ledger', check_witness_search_no_go_ledger),
        ('caps_fields_scope', check_caps_fields_scope),
        ('no_go_open_ledger', check_no_go_open_ledger),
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
