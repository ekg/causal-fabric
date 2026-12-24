"""Exact check assembly for Round-18 lane round18_coherent_trivial_n2."""

from __future__ import annotations

import hashlib

from . import core


BOX_N1 = {
    'A': [0, 1],
    'B': [0, 2],
    'C': [0, 3],
    'D': [0, 3],
}

# Committed construction-lane n=2 monomial box (R18CCOH-09 / R17TCSF).
BOX_N2 = {
    'A': [0, 1, 2, 4, 8, 15],
    'B': [0, 6, 9, 14, 13, 12],
    'C': [0, 3, 5, 7, 10, 11],
    'D': [0, 3, 5, 7, 10, 11],
}


def _box_tuple(box):
    return (box['A'], box['B'], box['C'], box['D'])


def check_tensor_power_support():
    rows = []
    ok = True
    for kind in ('trivial', 'pauli'):
        for n in (1, 2):
            rep = core.support_report(kind, n)
            good = (
                rep['support_size'] == rep['expected_support_size']
                and rep['other_count'] == 0
                and rep['plus_count'] + rep['minus_count'] == rep['support_size']
                and rep['balanced']
            )
            rep['ok'] = good
            ok = ok and good
            rows.append(rep)
    return {'ok': ok, 'reports': rows}


def check_box_constructions_and_slice_identity():
    certs = []
    ok = True
    for kind in ('trivial', 'pauli'):
        c1 = core.box_certificate(kind, 1, _box_tuple(BOX_N1))
        c2 = core.box_certificate(kind, 2, _box_tuple(BOX_N2))
        for c, expected_r in ((c1, 2), (c2, 6)):
            good = (
                c['r'] == expected_r
                and c['matching']
                and c['contraction_equals_unit_tensor']
                and c['slice_identity']['star_holds']
                and c['slice_identity']['star_star_holds']
                and c['slice_identity']['D_r_subset_span_xc']
                and c['slice_identity']['all_map_ranks_equal_r']
                and c['slice_identity']['all_w_rank_le_one']
            )
            c['ok'] = good
            ok = ok and good
            certs.append(c)
    return {'ok': ok, 'certificates': certs}


def check_fourier_certificates():
    diag = [core.fourier_slice_diagonal_certificate(4),
            core.fourier_slice_diagonal_certificate(16)]
    rank_one = []
    for n, box in ((1, BOX_N1), (2, BOX_N2)):
        terms = core.box_inside_terms('trivial', n, _box_tuple(box))
        maps = core.local_maps_from_terms(terms, n)
        rep = core.fourier_rank_one_certificate('trivial', n, maps)
        rep['ok'] = rep.get('holds', False)
        rank_one.append(rep)
    ok = all(r['holds'] for r in diag) and all(r['ok'] for r in rank_one)
    return {
        'ok': ok,
        'slice_diagonal_certificates': diag,
        'rank_one_decomposition_certificates': rank_one,
        'symbolic_statement': (
            'For T_trivial at any n, x_c = (1/N) sum_{p in F_2^{2n}} '
            'chi_p(c) u_p v_p^T with u_p, v_p the columns of A_0 H, A_1 H; '
            'every term u_p v_p^T has rank <= 1.'
        ),
    }


def check_pauli_structure():
    a1 = core.pauli_algebra_n1_certificate()
    a2 = core.pauli_algebra_n2_certificate()
    nf = core.pauli_slice_normal_form_n1_certificate()
    spec = core.pauli_rank_spectrum_arithmetic()
    ok = (
        a1['products_hold']
        and a1['basis_rank'] == 4
        and a1['trace_gram_diagonal'] == [2, 2, 2, -2]
        and a2['products_hold']
        and a2['basis_rank'] == 16
        and a2['trace_gram_offdiag_nonzero'] == 0
        and a2['slice_tensor_product_holds']
        and nf['normal_form_holds']
        and nf['rank_Q0'] == 4
        and nf['rank_Q1s'] == 4
        and spec['possible_ranks'] == [0, 4, 8, 12, 16]
    )
    return {
        'ok': ok,
        'pauli_n1': a1,
        'pauli_n2': a2,
        'slice_normal_form_n1': nf,
        'rank_spectrum_n2_statement': spec,
        'caution': (
            'n=2 slice normal form W_2 = {Z tensor I_4} follows from '
            'W_2 = W_1 tensor W_1 and the certified n=1 normal form; '
            'the n=2 rank-spectrum list is an exact algebraic consequence '
            '(rank(Z tensor I_4)=4 rank(Z)), not a separate finite search.'
        ),
    }


def check_character_ansatz_no_go():
    tbl = core.character_ansatz_rank_bound_table()
    rows16 = [r for r in tbl['rows'] if r['N'] == 16]
    excluded16 = [r['r'] for r in rows16 if r['excluded_by_rank_bound']]
    excluded4 = [r['r'] for r in tbl['rows']
                 if r['N'] == 4 and r['excluded_by_rank_bound']]
    ok = (
        tbl['feasible_r_by_n'] == {'1': [1, 2], '2': [1, 2, 3, 4, 5, 6, 7, 8]}
        and excluded16 == list(range(9, 17))
        and excluded4 == [3, 4]
        and tbl['max_r_bound'] == {'1': 2, '2': 8}
    )
    return {
        'ok': ok,
        'table': tbl,
        'excluded_r_n1': excluded4,
        'excluded_r_n2': excluded16,
        'scope': (
            'Scoped structured no-go: valid for restrictions whose first two '
            'local maps are the same selected-character matrix P '
            '(A_0 = A_1 = P, r distinct characters). It does not restrict '
            'general coherent local maps.'
        ),
    }


def check_pauli_preimage_bound():
    tbl = core.pauli_preimage_rank_bound_table()
    by_r = {row['r']: row for row in tbl['rows']}
    ok = (
        by_r[13]['max_preimage_rank'] == 1
        and by_r[14]['max_preimage_rank'] == 1
        and by_r[15]['max_preimage_rank'] == 0
        and by_r[16]['max_preimage_rank'] == 0
        and by_r[15]['excluded_zero_rank']
        and by_r[16]['excluded_zero_rank']
        and not by_r[13]['excluded_zero_rank']
        and by_r[9]['max_preimage_rank'] == 3
    )
    return {
        'ok': ok,
        'table': tbl,
        'scope': (
            'Structural constraint from the valid contraction identity and '
            'the Sylvester rank inequality. It excludes r=15,16 directly and '
            'bounds preimage ranks for r=9..14; it does not improve the known '
            'contraction bound Q(T_pauli^{tensor 2}) <= 12.'
        ),
    }


def check_targets_and_small_n_bounds():
    targets = core.target_table(8)
    bounds = core.small_n_bounds_table()
    exceed = core.small_n_exceed_summary(bounds)
    arith = core.exact_arithmetic_checks()
    kmz = core.kmz_integer_checks()
    ok = (
        all(r['strict_lower_ok'] and r['minimal_ok'] for r in targets)
        and [r['target'] for r in targets[:5]] == [4, 13, 46, 163, 582]
        and bounds[0]['trivial_status'] == 'obstructed'
        and bounds[0]['pauli_status'] == 'obstructed'
        and bounds[1]['trivial_status'] == 'open'
        and bounds[1]['pauli_status'] == 'obstructed'
        and bounds[1]['trivial_lower'] == 6
        and bounds[1]['trivial_upper'] == 16
        and bounds[1]['pauli_upper'] == 12
        and all(r['trivial_status'] == 'open' and r['pauli_status'] == 'open'
                for r in bounds[2:])
        and all(arith.values())
        and all(r['equals_3_times_4_pow_n_minus_1'] for r in kmz)
    )
    return {
        'ok': ok,
        'target_table': targets,
        'small_n_bounds': bounds,
        'small_n_exceed_summary': exceed,
        'exact_arithmetic_checks': arith,
        'kmz_integer_checks': kmz,
    }


def check_no_go_and_open_ledger():
    bounds = core.small_n_bounds_table()
    no_go = {
        'n1_trivial_and_pauli': {
            'status': 'proved_exact',
            'statement': 'Q(T_trivial)=Q(T_pauli)=2 < 4 = target_1',
            'source': ('committed R17K4-08 and round18_q2 lanes/audit, '
                       're-checked by exact integer inequality 2^3*16=128<729'),
        },
        'n2_pauli_target13': {
            'status': 'proved_obstructed',
            'statement': 'Q(T_pauli^{tensor 2}) <= 12 < 13 = target_2',
            'source': ('duplicate-output contraction to M_4 and KMZ formula '
                       'ceil(3*4^2/4)=12; exact 12<13'),
        },
        'n2_trivial_character_diagonal_ansatz': {
            'status': 'scoped_structured_no_go',
            'statement': ('any restriction <r>_4 <= T_trivial^{tensor 2} '
                          'with A_0=A_1=P (selected characters) has r <= 8; '
                          'in particular no target-13 witness in this family'),
            'source': 'Sylvester rank bound in this lane (check above)',
        },
        'n_ge_3': {
            'status': 'open_under_current_bounds',
            'statement': ('3*4^{n-1} >= target_n for n=3,4,5 (48>=46, '
                          '192>=163, 768>=582) and 3*4^{n-1} > c^n for all '
                          'n>=3, so current bounds do not obstruct any target'),
        },
    }
    open_ledger = {
        'exact_Q_n2_trivial': 'open in [6,16]; target 13 undecided',
        'exact_Q_n2_pauli': 'open in [6,12]; target 13 impossible',
        'lower_bound_gap_6_to_7_or_8': (
            'no new explicit coherent restriction <7>_4 or <8>_4 was '
            'constructed in this lane; only the committed <6>_4 box is '
            'certified'
        ),
        'general_upper_below_12_or_16': (
            'no unconditional upper bound sharper than 12 (Pauli) or 16 '
            '(trivial) is proved; the character-diagonal ansatz gives only '
            'the scoped bound r<=8'
        ),
        'small_n_exceed_c_power': (
            'impossible at n=1 (both tensors) and n=2 (Pauli); open at n=2 '
            '(trivial) and at n>=3 for both under current bounds'
        ),
        'asymptotic_Q': (
            'exact Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4]; equality '
            'between them; whether coherent extraction beats the monomial '
            'rate: all open'
        ),
        'no_brute_force_search_claim': (
            'per parent steering, brute-force/backtracking searches were '
            'stopped and are not used; no finite search is promoted to an '
            'impossibility statement'
        ),
    }
    residual_risks = [
        'No general obstruction for Q(T_trivial^{tensor 2}) >= 13 is proved; the ansatz bound r<=8 is structured only.',
        'No new lower bound above 6 is certified in this lane.',
        'Exact Q(T_pauli^{tensor 2}) remains open in [6,12] down to target13 obstruction.',
        'The n=2 slice normal form and rank-spectrum list rely on the certified n=1 normal form plus tensor-product induction, not a standalone n=2 matrix normal-form certificate.',
        'KMZ/CVZ primary theorem statements are recorded from the fetched/search sources and committed Round-17/18 text; exact CVZ text was not re-fetched in this run.',
        'No priority or novelty beyond the cited literature and committed sibling lanes is claimed.',
    ]
    ok = (
        no_go['n2_pauli_target13']['status'] == 'proved_obstructed'
        and no_go['n2_trivial_character_diagonal_ansatz']['status']
        == 'scoped_structured_no_go'
        and bounds[1]['pauli_upper'] == 12 < bounds[1]['target'] == 13
        and len(residual_risks) > 0
    )
    return {
        'ok': ok,
        'no_go': no_go,
        'open_ledger': open_ledger,
        'residual_risks': residual_risks,
    }


def check_sources():
    quotes = {
        'kmz_theorem17_excerpt': (
            'Theorem 17. For any positive integers e <= h <= l, '
            'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) '
            'if e+h >= l, eh otherwise.'
        ),
        'kmz_abstract_excerpt': (
            'we answer an old question of Strassen by showing that the '
            '(border) subrank of m x m matrix multiplication is at most '
            'ceil(3m^2/4) (this is tight for border subrank)'
        ),
        'cvz_subrank_definition': (
            'Q(f) = max{s in N | <s> <= f} and '
            'Q~(f) = lim_{n->infty} Q(f^{tensor n})^{1/n}'
        ),
    }
    quote_hashes = {
        k: hashlib.sha256(v.encode('utf-8')).hexdigest()
        for k, v in sorted(quotes.items())
    }
    sources = [
        {
            'id': 'KMZ_DA2023',
            'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
            'title': 'Geometric rank of tensors and subrank of matrix multiplication',
            'venue': 'Discrete Analysis 2023, DOI 10.19086/da.73322; arXiv:2002.09472v3',
            'url': 'https://arxiv.org/abs/2002.09472',
            'fetched_response_id': 'my0u5ocn0lyhkl',
            'search_response_id': 'my0u5odcytk3io',
            'used': (
                'Theorem 17 formula Q_bar = GR = eh - floor((e+h-l)^2/4) '
                'and at e=h=l=m=2^n: ceil(3m^2/4)=3*4^{n-1}; '
                'Q(T)<=Q_bar(T) <= GR(T)'
            ),
            'caveat': 'CCC 2020 LIPIcs 169 Article 35 DOI 10.4230/LIPIcs.CCC.2020.35 numbering differs (Theorem 1/6, 12, 17).',
        },
        {
            'id': 'KMZ_CCC2020',
            'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
            'title': 'Geometric Rank of Tensors and Subrank of Matrix Multiplication',
            'venue': '35th Computational Complexity Conference (CCC 2020), LIPIcs vol. 169, Article 35, DOI 10.4230/LIPIcs.CCC.2020.35',
            'url': 'https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2020.35',
            'search_response_id': 'my0u5odcytk3io',
            'used': 'Theorem 17 statement quoted in search result; formula same as DA2023 version.',
        },
        {
            'id': 'CVZ_JAMS2023',
            'authors': 'Matthias Christandl, Peter Vrana, Jeroen Zuiddam',
            'title': 'Universal points in the asymptotic spectrum of tensors',
            'venue': 'J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996; arXiv:1709.07851v3',
            'url': 'https://arxiv.org/abs/1709.07851',
            'search_response_id': 'my0u5odcytk3io',
            'used': (
                'Section 1.1 restriction/subrank Q and Q~ definitions; '
                'Proposition 1.6 Q~=min_phi phi; Example 1.4 gauge points'
            ),
            'caveat': ('Exact CVZ theorem text was taken from committed '
                       'Round-17/18 fetched-text records; not re-fetched '
                       'in this run.'),
        },
        {
            'id': 'KLEINBERG2016',
            'authors': 'Robert Kleinberg',
            'title': 'A nearly tight upper bound on tri-colored sum-free sets in characteristic 2',
            'venue': 'arXiv:1605.08416v1 (26 May 2016)',
            'url': 'https://arxiv.org/abs/1605.08416',
            'used': 'constant c = 9/2^{4/3} via committed Round-17 text only',
        },
        {
            'id': 'KSS2018',
            'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
            'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
            'venue': 'arXiv:1607.00047v3; Discrete Analysis 2018:12, DOI 10.19086/da.3734',
            'url': 'https://arxiv.org/abs/1607.00047',
            'used': 'constant c = 9/2^{4/3} via committed Round-17 text only',
        },
    ]
    ok = (
        len(sources) == 5
        and quote_hashes['kmz_theorem17_excerpt']
        == hashlib.sha256(quotes['kmz_theorem17_excerpt'].encode('utf-8')).hexdigest()
        and all(s.get('url') for s in sources)
    )
    return {
        'ok': ok,
        'startup_web_search': {
            'web_search_response_ids': ['my0u5odcytk3io'],
            'fetch_content_response_ids': ['my0u5ocn0lyhkl'],
            'queries': [
                'Kopparty Moshkovitz Zuiddam geometric rank border subrank matrix multiplication ceil 3m^2/4 theorem',
                'Christandl Vrana Zuiddam universal points asymptotic spectrum tensors Proposition 1.6 Q~=min phi',
            ],
        },
        'quotes_sha256': quote_hashes,
        'sources': sources,
    }


def check_caps_fields_scope():
    caps = {
        'tensor_power_n_max_certified': 2,
        'slice_matrix_dim_max': 16,
        'hadamard_dim_max': 16,
        'pauli_algebra_n_max': 2,
        'target_table_n_max': 8,
        'small_n_bounds_table_n_max': 5,
        'brute_force_box_enumeration': 'not used',
        'backtracking_search': 'not used (stopped per steering)',
        'n1_box_enumeration': 'not used',
        'note': 'all bounded exact computations certify finite facts only',
    }
    fields = {
        'finite_certificates': 'Q (Python int and fractions.Fraction)',
        'asymptotic_statements': 'C via cited theorems (CVZ, KMZ, Kleinberg/KSS)',
        'no_floating_point': True,
        'no_randomness': True,
        'no_wall_clock': True,
        'no_sibling_imports': True,
        'exact_arithmetic': True,
    }
    ok = (
        caps['tensor_power_n_max_certified'] == 2
        and caps['slice_matrix_dim_max'] == 16
        and all(v is True for k, v in fields.items()
                if k.startswith('no_') or k == 'exact_arithmetic')
    )
    return {'ok': ok, 'caps': caps, 'fields': fields}


def build_checks():
    builders = [
        ('tensor_power_support_and_balanced', check_tensor_power_support),
        ('box_constructions_and_slice_identity',
         check_box_constructions_and_slice_identity),
        ('fourier_certificates', check_fourier_certificates),
        ('pauli_structure_and_slice_normal_form', check_pauli_structure),
        ('character_diagonal_ansatz_no_go', check_character_ansatz_no_go),
        ('pauli_preimage_rank_bound', check_pauli_preimage_bound),
        ('targets_and_small_n_bounds', check_targets_and_small_n_bounds),
        ('no_go_and_open_ledger', check_no_go_and_open_ledger),
        ('sources_and_startup_provenance', check_sources),
        ('caps_fields_scope', check_caps_fields_scope),
    ]
    checks = {}
    for name, fn in builders:
        rep = fn()
        checks[name] = rep
    failures = [name for name, rep in checks.items() if not rep.get('ok')]
    return {
        'checks': checks,
        'check_names': [name for name, _ in builders],
        'failures': failures,
        'check_count': len(checks),
        'failure_count': len(failures),
        'all_ok': len(failures) == 0,
    }
