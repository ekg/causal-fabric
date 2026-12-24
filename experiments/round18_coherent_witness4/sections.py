"""Exact check assembly for Round-18 lane round18_coherent_witness4.

Every reported fact is an exact integer/Fraction computation, an exact
symbolic identity, or a cited primary/committed statement with provenance.
No numerical optimisation, floating point, randomness or sibling import is
used anywhere in this lane.
"""

from __future__ import annotations

import hashlib

from . import core

BASE_COMMIT = '1fc2e9f'

# ---------------------------------------------------------------------------
# Startup provenance: web_search / fetch_content response ids and quotes
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH = {
    'web_search_response_ids': ['my11y7v433952h'],
    'fetch_content_response_ids': ['my12mo0pyhyq4u', 'my12mu0tua4yax'],
    'queries': [
        'subrank group algebra tensor trivial phase coherent restriction',
        'tri-colored sum-free sets subrank tensor powers',
        'Christandl Vrana Zuiddam universal points subrank example group '
        'tensor',
        'Kopparty Moshkovitz Zuiddam geometric rank subrank matrix '
        'multiplication',
    ],
}

SOURCES = [
    {
        'key': 'CVZ18',
        'authors': 'Matthias Christandl, Peter Vrana, Jeroen Zuiddam',
        'title': 'Universal points in the asymptotic spectrum of tensors',
        'arxiv': 'arXiv:1709.07851v3',
        'version_date': 'v3, 26 May 2018',
        'journal': 'Journal of the American Mathematical Society 36(1) '
                   '(2023) 31-79',
        'doi': '10.1090/jams/996',
        'url': 'https://arxiv.org/abs/1709.07851',
        'html_url': 'https://arxiv.org/html/1709.07851v3',
        'fetched_response_ids': ['my12mo0pyhyq4u', 'my12mu0tua4yax'],
        'used': 'restriction/subrank/asymptotic-subrank definitions via the '
                'abstract and Proposition 1.6 quote; detailed definitions '
                'carried via committed sibling text with exact provenance',
        'theorem_or_section': 'Abstract; Proposition 1.6',
    },
    {
        'key': 'KMZ23',
        'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
        'title': 'Geometric rank of tensors and subrank of matrix '
                 'multiplication',
        'arxiv': 'arXiv:2002.09472v3',
        'version_date': 'v3, 26 Apr 2023',
        'journal': 'Discrete Analysis 2023:1',
        'doi': '10.19086/da.73322',
        'url': 'https://arxiv.org/abs/2002.09472',
        'html_url': 'https://arxiv.org/html/2002.09472v3',
        'fetched_response_ids': ['my12mo0pyhyq4u', 'my12mu0tua4yax'],
        'used': 'subrank/slice-rank upper-bound context for the Pauli '
                'duplicate-output contraction cap; quote of Theorem 1',
        'theorem_or_section': 'Theorem 1',
    },
    {
        'key': 'KLEINBERG16',
        'authors': 'Robert Kleinberg',
        'title': 'A nearly tight upper bound on tri-colored sum-free sets '
                 'in characteristic 2',
        'arxiv': 'arXiv:1605.08416v1',
        'version_date': 'v1, 26 May 2016',
        'journal': 'preprint',
        'doi': '10.48550/arXiv.1605.08416',
        'url': 'https://arxiv.org/abs/1605.08416',
        'html_url': None,
        'fetched_response_ids': ['my12mo0pyhyq4u'],
        'used': 'tri-colored sum-free set definition and characteristic-2 '
                'upper bound context for the monomial/coordinate-box rate',
        'theorem_or_section': 'Abstract',
    },
    {
        'key': 'KSS18',
        'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
        'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
        'arxiv': 'arXiv:1607.00047v3',
        'version_date': 'v3, 6 Jul 2018',
        'journal': 'Discrete Analysis 2018:12',
        'doi': '10.19086/da.3734',
        'url': 'https://arxiv.org/abs/1607.00047',
        'html_url': 'https://arxiv.org/html/1607.00047v3',
        'fetched_response_ids': ['my12mo0pyhyq4u'],
        'used': 'growth-rate formula theta = min_{rho>0} (1+rho+...'
                'rho^{q-1}) rho^{-(q-1)/3} giving the monomial rate '
                'theta^2 = c = 9/2^{4/3} via committed sibling text',
        'theorem_or_section': 'Abstract',
    },
]

SIBLING_LANES_READ_AS_TEXT = [
    'round18_coherent_asymptotic3',
    'round18_coherent_rank_methods',
    'round18_coherent_structured',
    'round18_coherent_frontier2',
    'round18_coherent_n6',
    'round18_coherent_group_algebra',
    'round18_coherent_target_n4',
    'round18_coherent_n2_exact',
    'round18_coherent_algebra',
    'round18_coherent_construction',
    'round18_coherent_obstruction',
    'round18_coherent_audit',
]

QUOTES = {
    'cvz_abstract': (
        'The asymptotic restriction problem for tensors is to decide, given '
        'tensors s and t, whether the nth tensor power of s can be obtained '
        'from the (n+o(n))th tensor power of t by applying linear maps to '
        'the tensor legs (this we call restriction), when n goes to '
        'infinity. (Abstract)'
    ),
    'cvz_prop16': (
        'Proposition 1.6. Let X subseteq T be a semiring. Let (Delta, phi) '
        'be an asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi '
        'in Delta} phi(a)(xi), R~(a) = max_{xi in Delta} phi(a)(xi).'
    ),
    'kmz_abstract': (
        'We prove that the geometric rank is an upper bound on the subrank '
        'of tensors and the independence number of hypergraphs. We prove '
        'that the geometric rank is smaller than the slice rank of Tao, and '
        'relate geometric rank to the analytic rank of Gowers and Wolf in '
        'an asymptotic fashion. (Abstract)'
    ),
    'kmz_thm1': (
        'Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T).'
    ),
    'kleinberg_abstract': (
        'A tri-colored sum-free set in an abelian group H is a collection '
        'of ordered triples in H^3, {(a_i,b_i,c_i)}_{i=1}^m, such that the '
        'equation a_i+b_j+c_k=0 holds if and only if i=j=k. ... we prove '
        'that the size of any tri-colored sum-free set in F_2^n is bounded '
        'above by 6 {n choose floor(n/3)}. (Abstract)'
    ),
    'kss_abstract': (
        'A tri-colored sum-free set in G^n is a collection of triples ... '
        'Fix a prime q and let C_q be the cyclic group of order q. Let '
        'theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}. ... '
        'there are tri-colored sum-free sets in C_q^n of size (theta-delta)^n. '
        '(Abstract)'
    ),
}


def normalize_quote(text):
    return ' '.join(text.split())


def quote_hashes():
    out = {}
    for key, text in QUOTES.items():
        norm = normalize_quote(text)
        out[key] = hashlib.sha256(norm.encode('utf-8')).hexdigest()
    return out


def matrix_fraction_strings(M):
    return [[core.frac_str(x) for x in row] for row in M]


def maps_fraction_strings(maps):
    return [matrix_fraction_strings(M) for M in maps]


# ---------------------------------------------------------------------------
# Check 1: sources and startup provenance
# ---------------------------------------------------------------------------

def check_sources_and_startup_provenance():
    hashes = quote_hashes()
    ok = (
        bool(STARTUP_WEB_SEARCH['web_search_response_ids'])
        and bool(STARTUP_WEB_SEARCH['fetch_content_response_ids'])
        and len(SOURCES) == 4
        and all(s['arxiv'] and s['url'] and s['doi'] for s in SOURCES)
        and len(SIBLING_LANES_READ_AS_TEXT) == 12
        and all(len(h) == 64 for h in hashes.values())
    )
    return {
        'ok': ok,
        'startup_web_search': STARTUP_WEB_SEARCH,
        'sources': SOURCES,
        'quotes_normalized': {
            k: normalize_quote(v) for k, v in QUOTES.items()
        },
        'quotes_sha256': hashes,
        'sibling_lanes_read_as_text_only': SIBLING_LANES_READ_AS_TEXT,
        'note': (
            'Primary arXiv abstract/HTML pages fetched with exact versions, '
            'DOIs and response ids; committed sibling lanes read as text/'
            'JSON/TSV only and never imported or edited.'
        ),
    }


# ---------------------------------------------------------------------------
# Check 2: targets and crossing caps
# ---------------------------------------------------------------------------

def check_targets_and_crossing():
    targets = core.target_table(12)
    crossing = core.rmax_crossing_table(8)
    ok = (
        all(t['certified_minimal'] for t in targets)
        and all(r['lower_holds'] and r['upper_strict'] for r in crossing)
        and [t['target'] for t in targets[:8]]
        == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and [r['r_max'] for r in crossing]
        == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    )
    return {
        'ok': ok,
        'target_rows': targets,
        'crossing_rows_n1_to_n8': crossing,
        'targets_n1_to_n8': [t['target'] for t in targets[:8]],
        'crossing_n1_to_n8': [r['r_max'] for r in crossing],
    }


# ---------------------------------------------------------------------------
# Check 3: finite-rate thresholds and certified rates
# ---------------------------------------------------------------------------

def check_finite_rate_thresholds():
    thresholds = core.finite_rate_thresholds(10)
    certs = core.rate_certificates()
    expected_r = {2: 3, 3: 5, 4: 7, 5: 11, 6: 17,
                  7: 26, 8: 41, 9: 65, 10: 102}
    ok = (
        all(t['minimal_certified'] for t in thresholds)
        and all(t['threshold_r'] == expected_r[t['m']]
                for t in thresholds)
        and certs['c_gt_2_4over3']['holds']
        and certs['c_between_3_and_4']['holds']
        and certs['best_trivial_theta_rate']['identity_4_eq_2sq']
        and certs['best_trivial_theta_rate']['identity_16_eq_2_4']
        and certs['best_monomial_box_finite_rate']['holds']
        and certs['pauli_best_finite_rate']['holds']
    )
    return {
        'ok': ok,
        'threshold_definition': (
            'least r >= 1 with r^3 > 4^m; equivalently r^{1/m} > 2^{2/3}. '
            'For m = 2n this is also least r with r^3 > 16^n, i.e. '
            'Q(T^{tensor n})^{1/n} > 2^{4/3}.'
        ),
        'threshold_rows_m2_to_m10': thresholds,
        'rate_certificates': certs,
        'current_best_summary': {
            'trivial_theta_star_lower': '2^{2/3} = 4^{1/3} '
                                        '(from exact N=8 character '
                                        'certificate <4>_4 <= T(F_2^3))',
            'trivial_Q_tilde_lower': '2^{4/3} = 16^{1/3}',
            'pauli_theta_star_lower': '6^{1/4} (from exact n=2 box)',
            'pauli_Q_tilde_lower': '6^{1/2}',
            'best_monomial_box_finite_theta_rate': '6^{1/4} < 2^{2/3}',
            'note': 'no finite rate above the listed trivial lower bound '
                    'is certified in this lane',
        },
    }


# ---------------------------------------------------------------------------
# Check 4: exact witness certificates
# ---------------------------------------------------------------------------

def _cert_record(kind, m, maps, term_list=None, extra=None):
    direct = core.direct_contraction(kind, m, maps)
    comp = core.compressed_report(kind, m, maps)
    rec = {
        'kind': kind,
        'm': m,
        'N': 1 << m,
        'r': len(maps[0]),
        'direct_contraction': direct,
        'compressed_contraction': comp,
        'maps_fraction_strings': maps_fraction_strings(maps),
    }
    if term_list is not None:
        rec['terms'] = [
            [a, b, c, coef] for (a, b, c, coef) in term_list
        ]
    if extra:
        rec.update(extra)
    return rec


def check_exact_witness_certificates():
    records = {}
    for kind in ['trivial', 'pauli']:
        m, maps, tl = core.n1_box_maps(kind)
        records[f'n1_box_{kind}'] = _cert_record(
            kind, m, maps, tl, {'label': f'n1 box both twists ({kind})'})
        m2, maps2, tl2 = core.n2_box_maps(kind)
        records[f'n2_box_{kind}'] = _cert_record(
            kind, m2, maps2, tl2, {'label': f'n2 box ({kind})'})
        m3, sq = core.tensor_square_of_n1_box(kind)
        records[f'n1_box_square_{kind}'] = _cert_record(
            kind, m3, sq, None,
            {'label': f'tensor square of n1 box ({kind}); r=4'})
    cert = core.n8_character_certificate()
    records['n8_character_trivial'] = _cert_record(
        'trivial', cert['m'], cert['maps'], None,
        {
            'label': 'N=8 r=4 rational character certificate',
            'ps': cert['ps'],
            'pairs': cert['pairs'],
            'lambdas_fraction_strings': {
                str(k): core.frac_str(v)
                for k, v in sorted(cert['lambdas'].items())
            },
        },
    )
    ok = True
    expected = {
        'n1_box_trivial': 2, 'n1_box_pauli': 2,
        'n2_box_trivial': 6, 'n2_box_pauli': 6,
        'n1_box_square_trivial': 4, 'n1_box_square_pauli': 4,
        'n8_character_trivial': 4,
    }
    for key, r in expected.items():
        rec = records[key]
        if rec['r'] != r:
            ok = False
        if rec['direct_contraction']['mismatch_count'] != 0:
            ok = False
        if not rec['direct_contraction']['matches_unit_tensor']:
            ok = False
        if rec['direct_contraction']['nonzero_entries'] != r:
            ok = False
        if rec['direct_contraction']['map_ranks'] != [r, r, r, r]:
            ok = False
        if rec['compressed_contraction']['mismatch_count'] != 0:
            ok = False
        if not rec['compressed_contraction']['matches_diagonal_unit']:
            ok = False
    return {
        'ok': ok,
        'certificates': records,
        'note': (
            'Every map entry is an exact integer/Fraction; both the sparse '
            'direct coordinate contraction and the compressed slice '
            'identity sum_c x_c (x) w_c = sum_j E_jj (x) E_jj are checked '
            'with zero mismatches.'
        ),
    }


# ---------------------------------------------------------------------------
# Check 5: slice-space dimension certificates
# ---------------------------------------------------------------------------

def check_slice_dimension_certificates():
    rows = []
    for kind in ['trivial', 'pauli']:
        m, maps, _ = core.n1_box_maps(kind)
        rows.append({'label': f'n1_box_{kind}', 'kind': kind,
                     'm': m, 'N': 1 << m, 'r': len(maps[0]),
                     'report': core.compressed_report(kind, m, maps)})
    for kind in ['trivial', 'pauli']:
        m, maps, _ = core.n2_box_maps(kind)
        rows.append({'label': f'n2_box_{kind}', 'kind': kind,
                     'm': m, 'N': 1 << m, 'r': len(maps[0]),
                     'report': core.compressed_report(kind, m, maps)})
    cert = core.n8_character_certificate()
    rows.append({
        'label': 'n8_character_trivial', 'kind': 'trivial',
        'm': cert['m'], 'N': cert['N'], 'r': 4,
        'report': core.compressed_report(
            'trivial', cert['m'], cert['maps']),
    })
    ok = True
    for row in rows:
        rep = row['report']
        if not rep['matches_diagonal_unit']:
            ok = False
        if rep['e_x'] != rep['d_x'] - rep['r']:
            ok = False
        if rep['e_w'] != rep['d_w'] - rep['r']:
            ok = False
        if not rep['slice_dimension_inequality_holds']:
            ok = False
        if rep['max_w_rank'] > 1:
            ok = False
    return {
        'ok': ok,
        'certificates': rows,
        'theorem_reference': (
            'Independently recomputed committed R18CTN4-01/03: e_x = d - r, '
            'e_w = d_prime - r and d + d_prime <= N + r for any restriction '
            'with rank-r local maps; d = r forces x-diagonal (cap r <= N/2 '
            'for even N) and d_prime = r forces output-diagonal (cap N/2).'
        ),
    }


# ---------------------------------------------------------------------------
# Check 6: structured cap ledger
# ---------------------------------------------------------------------------

def check_structured_caps_ledger():
    rows = core.structured_caps_table()
    by_m = {row['m']: row for row in rows}
    ok = (
        by_m[2]['monomial_box_cap'] == 2
        and by_m[3]['monomial_box_cap'] == 3
        and by_m[4]['monomial_box_cap'] == 6
        and by_m[2]['class_structured_or_output_diagonal_cap'] == 2
        and by_m[3]['class_structured_or_output_diagonal_cap'] == 4
        and by_m[4]['class_structured_or_output_diagonal_cap'] == 8
        and by_m[3]['pair_class_character_cap'] == 4
        and by_m[4]['pair_class_character_cap'] == 5
        and by_m[4]['sqrt_families_cap'] == 4
        and by_m[2]['x_diagonal_cap'] == 2
        and by_m[3]['x_diagonal_cap'] == 4
        and by_m[4]['x_diagonal_cap'] == 8
        and by_m[3]['crossing_cap'] == 5
        and by_m[4]['crossing_cap'] == 11
        and by_m[2]['pauli_quadratic_cap'] == 2
        and by_m[4]['pauli_quadratic_cap'] == 9
        and by_m[6]['pauli_quadratic_cap'] == 35
        and by_m[8]['pauli_quadratic_cap'] == 135
    )
    return {
        'ok': ok,
        'rows_m2_m3_m4_m6_m8': rows,
        'anchor_values': {
            'N4_exact_Q_committed': 2,
            'N8_exact_Q_committed_interval': [4, 5],
            'N8_monomial_box_committed_exact_max': 2,
            'N16_monomial_box_exact_attained': 6,
            'note': 'Committed exact Q(T_trivial)=Q(T_pauli)=2, exact N=8 '
                    'box maximum 2 and Q(T(F_2^3)) in [4,5] are cited from '
                    'committed sibling text; structured caps are exact '
                    'arithmetic of the committed theorems.',
        },
    }


# ---------------------------------------------------------------------------
# Check 7: candidate necessary conditions for rate improvement
# ---------------------------------------------------------------------------

def check_candidate_necessary_conditions():
    rows = core.candidate_condition_tables()
    triv = [r for r in rows if r['family'] == 'trivial']
    pauli = [r for r in rows if r['family'] == 'pauli']
    by_m = {r['m']: r for r in triv}
    ok = True
    # N=8, r=5 exact reduction
    c3 = by_m[3]['dimension_cases']
    if c3['surviving_pair_count'] != 3:
        ok = False
    if c3['pairs'] != [[6, 6], [6, 7], [7, 6]]:
        ok = False
    if by_m[3]['candidate_r'] != 5:
        ok = False
    if by_m[3]['monomial_box_cap'] >= 5:
        ok = False
    if by_m[3]['class_structured_cap'] >= 5:
        ok = False
    if by_m[3]['pair_class_character_cap'] >= 5:
        ok = False
    # N=16, r=7 first finite-rate improvement threshold
    c4 = by_m[4]['dimension_cases']
    if by_m[4]['candidate_r'] != 7:
        ok = False
    if c4['surviving_pair_count'] != 55:
        ok = False
    if not (by_m[4]['monomial_box_cap'] < 7
            and by_m[4]['pair_class_character_cap'] < 7
            and by_m[4]['sqrt_families_cap'] < 7):
        ok = False
    if not (by_m[4]['class_structured_cap'] >= 7
            and by_m[4]['x_diagonal_cap'] >= 7):
        ok = False
    # N=64 r=17 and N=256 r=41 counts
    if by_m[6]['candidate_r'] != 17:
        ok = False
    if by_m[6]['dimension_cases']['surviving_pair_count'] != 1176:
        ok = False
    if by_m[8]['candidate_r'] != 41:
        ok = False
    if by_m[8]['dimension_cases']['surviving_pair_count'] != 23436:
        ok = False
    # Pauli n=2 candidates r=7,8,9
    pc = {r['candidate_r']: r for r in pauli}
    if set(pc) != {7, 8, 9}:
        ok = False
    if pc[7]['dimension_cases']['surviving_pair_count'] != 55:
        ok = False
    if pc[8]['dimension_cases']['surviving_pair_count'] != 45:
        ok = False
    if pc[9]['dimension_cases']['surviving_pair_count'] != 21:
        ok = False
    if not (pc[9]['candidate_r'] > pc[9]['class_structured_cap']
            and pc[9]['candidate_r'] > pc[9]['x_diagonal_cap']):
        ok = False
    if not all(p['pauli_quadratic_cap'] == 9 for p in pauli):
        ok = False
    return {
        'ok': ok,
        'rows': rows,
        'summary': {
            'trivial_r5_N8_surviving_pairs': c3['pairs'],
            'trivial_r7_N16_surviving_pair_count':
                by_m[4]['dimension_cases']['surviving_pair_count'],
            'trivial_r17_N64_surviving_pair_count':
                by_m[6]['dimension_cases']['surviving_pair_count'],
            'trivial_r41_N256_surviving_pair_count':
                by_m[8]['dimension_cases']['surviving_pair_count'],
            'pauli_n2_candidate_r_counts': {
                str(r): pc[r]['dimension_cases']['surviving_pair_count']
                for r in [7, 8, 9]
            },
            'status': 'necessary conditions only; no candidate excluded '
                      'by dimension inequality alone except the three '
                      'reproduced N=8 r=5 pairs and diagonal-family '
                      'exclusions; no witness constructed',
        },
    }


# ---------------------------------------------------------------------------
# Check 8: lower bounds and tensor-product ledger
# ---------------------------------------------------------------------------

def check_lower_bounds_and_tensor_products():
    rows = core.lower_bounds_table(8)
    triv = [r['trivial_lower'] for r in rows]
    pauli = [r['pauli_lower'] for r in rows]
    ok = (
        triv == [2, 6, 16, 36, 96, 256, 576, 1536]
        and pauli == [2, 6, 12, 36, 72, 216, 432, 1296]
        and [r['target'] for r in rows]
        == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    )
    return {
        'ok': ok,
        'lower_bound_rows_n1_to_n8': rows,
        'blocks': {
            'trivial': {'1': 2, '2': 6, '3': 16},
            'pauli': {'1': 2, '2': 6},
        },
        'provenance': (
            'Blocks 1 and 2 are exact boxes re-certified in this lane for '
            'both twists; trivial block 3 = 16 is the tensor square of the '
            'exact N=8 r=4 character certificate (committed R18CCOH text, '
            'factor certificate re-verified here, elementary tensor-product '
            'closure); Pauli block 3 = 12 = 6*2 by tensor products of the '
            'certified blocks. DP maximizes exact products over partitions.'
        ),
    }


# ---------------------------------------------------------------------------
# Check 9: honest no-go, open ledger, residual risks
# ---------------------------------------------------------------------------

NO_GO = [
    'No rational local linear witness <r>_4 <= T_kind^{tensor n} above '
    'the committed boxes is constructed or certified in this lane; in '
    'particular no <5>_4 <= T(F_2^3), no <7>_4 <= T_trivial^{tensor 2}, '
    'no <17>_4 <= T_trivial^{tensor 3} and no <41>_4 <= '
    'T_trivial^{tensor 4} witness is produced.',
    'No certified finite rate above theta_* >= 2^{2/3} or Q~ >= 2^{4/3} '
    'is obtained; the best trivial certificates remain 4^{1/3} = 2^{2/3} '
    'and 16^{1/3} = 2^{4/3}.',
    'No unconditional upper bound below the committed frontier is proved: '
    'T_trivial^{tensor 4} target 163 remains in [36,181]; T_pauli^{tensor 6} '
    'target 2076 remains in [216,2079] (margin 3).',
    'The dimension inequality d + d_prime <= N + r and the diagonal-family '
    'caps are necessary conditions only; they do not exclude the N=16 r=7 '
    'candidate (55 surviving dimension pairs) or higher candidates.',
    'The structured family caps exclude only the declared structured '
    'families; they are not general no-gos for coherent restrictions.',
]

OPEN_LEDGER = [
    'Exact Q(T(F_2^3)) in [4,5]; a witness <5>_4 would first improve the '
    'certified finite rate at m=3.',
    'Exact Q(T_trivial^{tensor 2}) in [6,11] and Q(T_pauli^{tensor 2}) in '
    '[6,9]; first rate-improving threshold r=7.',
    'Exact Q(T_trivial^{tensor 3}) in [16,45] and Q(T_pauli^{tensor 3}) in '
    '[12,35]; rate-improving threshold r=17.',
    'Exact Q(T_trivial^{tensor 4}) in [36,181] (target 163) and '
    'Q(T_pauli^{tensor 6}) in [216,2079] (target 2076).',
    'Exact coherent Q~(T_trivial), Q~(T_pauli) in [c,4] with c = '
    '9/2^{4/3}; no separation of the two twists is established.',
    'Exact monomial/coordinate-box maximum at m=6 (N=64) and at m>=5; '
    'exact Q(M_5) in [12,14] and omega > 2.',
]

RESIDUAL_RISKS = [
    'All positive certificates in this lane are exact rational '
    'certificates for known small witnesses (boxes and the N=8 character '
    'certificate); no new witness is certified.',
    'The structured caps and slice-dimension reductions are referenced to '
    'committed sibling theorems and recomputed exactly; they are not '
    'independently re-proved from first principles in full generality here.',
    'The tensor-product closure used for block lower bounds is elementary '
    'and verified at the exact map level on the n=1 box square (r=4); the '
    'N=8 factor tensor square giving block 16 is cited from committed '
    'sibling text.',
    'Numerical exploration is not used as lane evidence; no approximate '
    'or floating-point object enters data/results.json or manifest.json.',
    'All finite tables are bounded exact computations and certify finite '
    'facts only; no finite failure is promoted to an asymptotic theorem.',
]

POSITIVE_FINDINGS = [
    'Exact re-certification of the n=1 boxes (r=2), n=2 boxes (r=6) for '
    'both twists and the N=8 r=4 rational character certificate, with every '
    'map entry stored as an exact Fraction string and zero contraction '
    'mismatches in both direct and compressed forms.',
    'Exact finite-rate threshold table: the first r improving '
    'theta_* >= 2^{2/3} (equivalently Q~ >= 2^{4/3} at tensor powers) is '
    '3,5,7,11,17,26,41,65,102 for m=2..10, and 7,17,41,102 for tensor '
    'powers n=2..5.',
    'Exact structured-cap ledger at N=4,8,16,64,256 showing which families '
    'exclude each rate-improvement threshold, and exact surviving '
    'dimension-condition tables for N=8 r=5 (3 pairs), N=16 r=7 (55 pairs), '
    'N=64 r=17 (1176 pairs), N=256 r=41 (23436 pairs).',
    'Exact slice-dimension certificates e_x = d - r, e_w = d_prime - r, '
    'd + d_prime <= N + r on five witnesses.',
]


def check_no_go_open_ledger():
    ok = (
        len(NO_GO) == 5 and all(isinstance(x, str) and x.strip()
                                for x in NO_GO)
        and len(OPEN_LEDGER) == 6
        and len(RESIDUAL_RISKS) == 5
        and len(POSITIVE_FINDINGS) == 4
    )
    return {
        'ok': ok,
        'no_go': NO_GO,
        'open_ledger': OPEN_LEDGER,
        'residual_risks': RESIDUAL_RISKS,
        'positive_findings': POSITIVE_FINDINGS,
        'status_labels': {
            'proved': 'exact symbolic/integer argument here',
            'independently_reproduced': 'committed sibling statement '
                                        'recomputed exactly with '
                                        'provenance',
            'scoped_structured_no_go': 'exact cap for a declared '
                                       'structured family only',
            'conjectural': 'open problem; no impossibility claim',
        },
    }


# ---------------------------------------------------------------------------
# Check 10: caps, fields, scope
# ---------------------------------------------------------------------------

def check_caps_fields_scope():
    caps = {
        'target_tables_n_max': 12,
        'crossing_table_n_max': 8,
        'finite_rate_threshold_m_max': 10,
        'exact_contraction_r_max': 6,
        'tensor_square_certificate_r_max': 4,
        'matrix_dimension_max': 16,
        'structured_caps_m_values': [2, 3, 4, 6, 8],
        'candidate_condition_N_max': 256,
        'candidate_condition_r_max': 41,
        'candidate_pair_list_limit': 200,
        'box_enumeration': 'not performed in this lane',
        'backtracking_search': 'not used',
        'black_box_optimization': 'not used',
        'unbounded_search': 'not used',
        'note': 'bounded exact computations certify finite facts only',
    }
    ok = (
        caps['exact_contraction_r_max'] == 6
        and caps['matrix_dimension_max'] == 16
        and caps['backtracking_search'] == 'not used'
        and caps['black_box_optimization'] == 'not used'
    )
    return {
        'ok': ok,
        'parameters_caps': caps,
        'exact_fields': (
            'Q for all finite certificates (Python int and '
            'fractions.Fraction); F_2 bit labels for group elements; '
            'C via cited CVZ/KMZ definitions and committed sibling text.'
        ),
        'no_floating_point': True,
        'no_randomness': True,
        'no_wall_clock': True,
        'no_sibling_imports': True,
        'finite_certificates_only': True,
    }


CHECKS = [
    ('sources_and_startup_provenance',
     check_sources_and_startup_provenance),
    ('targets_and_crossing_arithmetic', check_targets_and_crossing),
    ('finite_rate_thresholds', check_finite_rate_thresholds),
    ('exact_witness_certificates', check_exact_witness_certificates),
    ('slice_dimension_certificates', check_slice_dimension_certificates),
    ('structured_caps_ledger', check_structured_caps_ledger),
    ('candidate_necessary_conditions', check_candidate_necessary_conditions),
    ('lower_bounds_and_tensor_products',
     check_lower_bounds_and_tensor_products),
    ('no_go_open_ledger', check_no_go_open_ledger),
    ('caps_fields_scope', check_caps_fields_scope),
]


def build_checks():
    reports = {}
    names = []
    failures = []
    for name, fn in CHECKS:
        rep = fn()
        reports[name] = rep
        names.append(name)
        if not rep.get('ok'):
            failures.append(name)
    return {
        'check_names': names,
        'check_count': len(names),
        'checks': reports,
        'failure_count': len(failures),
        'failures': failures,
        'all_ok': len(failures) == 0,
    }
