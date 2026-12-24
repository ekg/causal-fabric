"""Exact check assembly for Round-18 lane round18_coherent_n2_exact."""

from __future__ import annotations

import hashlib

from . import core

BOX_N1 = ([0, 1], [0, 2], [0, 3], [0, 3])
BOX_N2_CONSTRUCTION = (
    [0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
    [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11],
)
BOX_N2_OBSTRUCTION = (
    [0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
    [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13],
)
CERT_BOXES = {
    'n1': (1, BOX_N1),
    'n2_construction': (2, BOX_N2_CONSTRUCTION),
    'n2_obstruction': (2, BOX_N2_OBSTRUCTION),
}


def check_support_balanced_and_boxes():
    support = []
    ok = True
    for kind in ('trivial', 'pauli'):
        for n in (1, 2):
            rep = core.support_report(kind, n)
            good = (
                rep['support_size'] == rep['expected_support_size']
                and rep['plus_count'] + rep['minus_count'] == rep['support_size']
                and rep['all_third_equals_fourth']
                and rep['all_c_equals_a_xor_b']
                and rep['balanced']
            )
            rep['ok'] = good
            ok = ok and good
            support.append(rep)
    certs = []
    for name, (n, box) in CERT_BOXES.items():
        for kind in ('trivial', 'pauli'):
            matching, maps = core.box_matching_report(kind, n, box)
            r = matching['r']
            direct = core.direct_contraction_check(kind, n, maps, r)
            ident = core.slice_identity_report(kind, n, maps, r)
            drep = core.diagonal_slice_report(kind, n, maps, r)
            good = (
                matching['is_matching']
                and direct['equals_unit_tensor']
                and direct['nonzero_entry_count'] == r
                and ident['star_holds']
                and ident['all_map_ranks_equal_r']
                and ident['all_w_rank_le_one']
                and drep['diagonal_slice']
                and drep['ok']
                and drep['theorem_bound_holds']
            )
            cert = {
                'box_name': name,
                'kind': kind,
                'n': n,
                'r': r,
                'matching': matching,
                'direct_contraction': direct,
                'slice_identity': {
                    'star_holds': ident['star_holds'],
                    'all_map_ranks_equal_r': ident['all_map_ranks_equal_r'],
                    'map_ranks': ident['map_ranks'],
                    'all_w_rank_le_one': ident['all_w_rank_le_one'],
                },
                'diagonal_slice_report': {
                    'diagonal_slice': drep['diagonal_slice'],
                    'block_sizes': drep['block_sizes'],
                    'block_sizes_sorted': sorted(drep['block_sizes']),
                    'preimage_ranks': drep['preimage_ranks'],
                    'sylvester_bound_raw': drep['sylvester_bound_raw'],
                    'rank_bound': drep['rank_bound'],
                    'theorem_case': drep['theorem_case'],
                    'theorem_bound_holds': drep['theorem_bound_holds'],
                },
                'ok': good,
            }
            ok = ok and good
            certs.append(cert)
    return {'ok': ok, 'support_reports': support, 'box_certificates': certs}


def check_fourier_and_pauli_normal_form():
    fourier_diag = [core.fourier_diagonal_certificate(4),
                    core.fourier_diagonal_certificate(16)]
    slice_formula = []
    for name in ('n2_construction', 'n2_obstruction'):
        n, box = CERT_BOXES[name]
        terms, maps = core.maps_from_box('trivial', n, box)
        rep = core.fourier_slice_formula_check('trivial', n, maps, len(terms))
        rep['box_name'] = name
        rep['ok'] = rep.get('holds', False)
        slice_formula.append(rep)
    p_algebra = core.pauli_n1_algebra_certificate()
    p_normal = core.pauli_normal_form_n1_certificate()
    p_n2 = core.pauli_n2_certificate()
    p_n2_products = core.pauli_n2_products_check()
    pauli_box_certs = []
    for name in ('n1', 'n2_construction', 'n2_obstruction'):
        n, box = CERT_BOXES[name]
        terms, maps = core.maps_from_box('pauli', n, box)
        rep = core.diagonal_slice_report('pauli', n, maps, len(terms))
        pauli_box_certs.append({
            'box_name': name,
            'n': n,
            'r': len(terms),
            'diagonal_slice': rep['diagonal_slice'],
            'preimage_ranks_Z': rep['preimage_ranks'],
            'rank_bound': rep['rank_bound'],
            'rank_bound_holds': rep['rank_bound_holds'],
        })
    ok = (
        all(x['holds'] for x in fourier_diag)
        and all(x['ok'] for x in slice_formula)
        and p_algebra['products_hold']
        and p_algebra['basis_rank'] == 4
        and p_algebra['trace_gram_offdiag_zero']
        and p_normal['holds']
        and p_normal['block_basis_rank'] == 4
        and all(x == 2 for x in p_normal['block_ranks'])
        and p_n2['slice_tensor_product_holds']
        and p_n2['block_basis_rank'] == 16
        and p_n2['all_blocks_full_rank']
        and p_n2_products['products_hold']
        and all(x['diagonal_slice'] and x['rank_bound_holds']
                for x in pauli_box_certs)
    )
    return {
        'ok': ok,
        'fourier_diagonal': fourier_diag,
        'fourier_slice_formula': slice_formula,
        'pauli_n1_algebra': p_algebra,
        'pauli_normal_form_n1': p_normal,
        'pauli_n2': p_n2,
        'pauli_n2_products': p_n2_products,
        'pauli_box_preimage_certificates': pauli_box_certs,
    }


def check_diagonal_slice_no_go():
    bound_table = core.diagonal_slice_bound_table()
    target_table = core.diagonal_slice_target_table()
    n8 = core.n8_saturation_certificate()
    n16 = next(row for row in bound_table if row['N'] == 16)
    boxes = core.box_diagonal_slice_certificates()
    ok = (
        n16['excluded_r'] == list(range(9, 17))
        and n16['max_r_allowed'] == 8
        and all(row['max_r_allowed'] == row['N'] // 2 for row in bound_table)
        and all(row['N_even'] for row in bound_table)
        and n8['ok']
        and n8['attains_N_over_2']
        and all(row['obstructed_in_family'] for row in target_table
                if row['n'] <= 6)
        and not next(row for row in target_table if row['n'] == 7)['obstructed_in_family']
        and all(rep['diagonal_slice'] and rep['ok'] for rep in boxes)
    )
    return {
        'ok': ok,
        'theorem_statement': (
            'If <r>_4 <= T_omega^{tensor n} (omega trivial or Pauli, G=F_2^{2n}, '
            'N=4^n) and every output slice w_c = A_2 E_cc A_3^T is diagonal, '
            'then r <= N/2. At N=16 this excludes r=9..16. The K=0 case '
            '(dim span{x_c}=N, i.e. injective slice compression) implies the '
            'diagonal-slice condition, hence r<=N/2 as well.'
        ),
        'bound_table': bound_table,
        'n16_excluded_r': n16['excluded_r'],
        'n16_max_r_allowed': n16['max_r_allowed'],
        'target_obstruction_table': target_table,
        'n8_saturation_certificate': n8,
        'box_certificates': [
            {
                'box_name': rep['box_name'],
                'kind': rep['kind'],
                'n': rep['n'],
                'r': rep['r'],
                'diagonal_slice': rep['diagonal_slice'],
                'block_sizes': rep['block_sizes'],
                'preimage_ranks': rep['preimage_ranks'],
                'theorem_case': rep['theorem_case'],
                'theorem_bound_holds': rep['theorem_bound_holds'],
                'ok': rep['ok'],
            }
            for rep in boxes
        ],
        'k0_consequence': (
            'If dim span{x_c} = N then the off-diagonal coefficient vectors '
            '(w_c)_{ij} (i != j) satisfy sum_c (w_c)_{ij} x_c = 0, so they '
            'vanish and every w_c is diagonal; the theorem applies.'
        ),
    }


def check_general_preimage_and_kernel_bounds():
    tables = core.preimage_bound_tables(16)
    spot = core.uncertainty_spot_checks()
    boxes = core.box_diagonal_slice_certificates()
    n16_triv = {row['r']: row for row in tables['trivial_preimage_rows']}
    n16_pauli = {row['r']: row for row in tables['pauli_preimage_rows']}
    ok = (
        tables['reproduces_R18CTN2_05']
        and n16_triv[13]['capped_rank_bound'] == 7
        and n16_triv[16]['capped_rank_bound'] == 1
        and n16_pauli[13]['max_Z_rank'] == 1
        and n16_pauli[15]['max_Z_rank'] == 0
        and n16_pauli[16]['max_Z_rank'] == 0
        and all(c['holds'] for c in spot)
        and all(rep['rank_bound_holds'] for rep in boxes)
    )
    return {
        'ok': ok,
        'N': 16,
        'trivial_preimage_rows': tables['trivial_preimage_rows'],
        'pauli_preimage_rows': tables['pauli_preimage_rows'],
        'kernel_locality_rows': tables['kernel_locality_rows'],
        'reproduces_R18CTN2_05': tables['reproduces_R18CTN2_05'],
        'uncertainty_spot_checks': spot,
        'theorem_statements': {
            'coefficient_identity': (
                'For any <r>_4 <= T_omega^{tensor n}: '
                'sum_c (w_c)_{ij} x_c = delta_{ij} E_ii for all i,j, '
                'with w_c = (A_2 e_c)(A_3 e_c)^T.'
            ),
            'trivial_preimage_bound': (
                'In the Fourier basis x_c = (1/N) B_0 Delta_c B_1^T with '
                'B_0=A_0 H, B_1=A_1 H, each E_jj has a diagonal preimage '
                'Lambda_j with rank(Lambda_j) <= 2N - 2r + 1.'
            ),
            'pauli_preimage_bound': (
                'In the normal form x_c = A_0 (P_c tensor I_m) A_1^T '
                '(m=2^n), each E_jj has a preimage Z_j in M_m with '
                'm*rank(Z_j) <= 2N - 2r + 1.'
            ),
            'kernel_locality': (
                'For a in ker(psi) (psi(a)=sum_c a_c x_c), rank(T(a)) <= '
                '2(N-r); hence ker(psi) is contained in a fixed Fourier '
                'coordinate subspace P_0 with |P_0| <= min(N, 2(N-r)), and '
                'dim ker(psi) <= N-r (since dim span{x_c} >= r).'
            ),
            'diagonal_support_bound': (
                'By the Donoho-Stark uncertainty inequality on G=F_2^{2n}, '
                '|supp(w^(i))| * rank(Lambda_i) >= N, so every diagonal '
                'Hadamard product w^(i) = row_i(A_2) Hadamard row_i(A_3) '
                'has support at least ceil(N/(2N-2r+1)).'
            ),
        },
    }


def check_trivial_D_minus_1_upper_bound():
    structures = [core.trivial_flattening_structure(n) for n in (1, 2)]
    rows = []
    for row in core.small_n_bounds_table(8):
        rows.append({
            'n': row['n'],
            'D': row['N'],
            'Dminus1': row['trivial_upper_Dminus1'],
            'target': row['target'],
            'status': row['trivial_status'],
        })
    ok = (
        all(s['singleton_flattening_rank'] == s['N'] for s in structures)
        and all(s['crossing_flattening_rank'] == s['N'] * s['N'] for s in structures)
        and all(s['crossing_block_ok'] for s in structures)
        and all(s['strict_gap_N2_gt_N'] for s in structures)
        and all(s['unit_tensor_crossing_rank'] == s['N'] for s in structures)
        and all(row['Dminus1'] % 4 == 3 for row in rows)
    )
    return {
        'ok': ok,
        'theorem_statement': (
            'For every n >= 1, Q(T_trivial^{tensor n}) <= 4^n - 1. '
            'Proof: if <D>_4 <= T with D=4^n then all four local maps are '
            'invertible (singleton flattening rank D), so T is GL^4-equivalent '
            'to <D>_4 and every cut has rank D; but the {0,2}|{1,3} cut of '
            'T_trivial^{tensor n} has rank D^2 > D.'
        ),
        'flattening_structures': structures,
        'table': rows,
    }


def check_quadratic_bound_M4_and_witness():
    data = core.quadratic_bound_tables(8)
    ok = (
        data['M4_witness']['restricts_to_unit_3_exactly']
        and data['M4_witness']['inside_count'] == 9
        and data['M4_witness']['triple_count'] == 9
        and all(data['M4_witness']['legs_distinct'])
        and data['M4_exact']['exact']
        and data['M4_exact']['upper_from_even_strict'] == 9
        and all(row['matches_strict_even'] for row in data['refinement_table'])
        and [row['pauli_quadratic_upper'] for row in data['pauli_upper_rows']][:5]
        == [2, 9, 35, 135, 527]
        and [row['pauli_kmz_upper'] for row in data['pauli_upper_rows']][:5]
        == [3, 12, 48, 192, 768]
    )
    return {
        'ok': ok,
        'M4_witness': data['M4_witness'],
        'M4_exact': data['M4_exact'],
        'refinement_table': data['refinement_table'],
        'pauli_upper_rows': data['pauli_upper_rows'],
        'caveat': data['caveat'],
    }


def check_targets_and_small_n_bounds():
    targets = core.target_table(8)
    lower = core.tensor_product_lower_bounds()
    bounds = core.small_n_bounds_table(8)
    cchecks = core.exact_c_arithmetic_checks()
    ok = (
        [row['target'] for row in targets] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(row['strict_above_c_power'] and row['previous_at_or_below']
                for row in targets)
        and all(v is True or isinstance(v, int) for v in cchecks.values())
        and cchecks['c_gt_3'] and cchecks['c_lt_4']
        and cchecks['c_squared_gt_12'] and cchecks['c_squared_lt_13']
        and cchecks['kmz_exceeds_c_n3']
        and lower['trivial_lower_n1_to_8'][:5] == [2, 6, 16, 36, 96]
        and lower['pauli_lower_n1_to_8'][:5] == [2, 6, 12, 36, 72]
        and bounds[0]['trivial_status'] == 'obstructed'
        and bounds[0]['pauli_status_quadratic'] == 'obstructed'
        and bounds[1]['trivial_status'] == 'open'
        and bounds[1]['pauli_status_quadratic'] == 'obstructed'
        and bounds[1]['pauli_status_kmz_only'] == 'obstructed'
        and all(bounds[n - 1]['trivial_status'] == 'open' for n in (2, 3, 4, 5))
        and all(bounds[n - 1]['pauli_status_quadratic'] == 'obstructed'
                for n in (2, 3, 4, 5))
        and all(bounds[n - 1]['pauli_status_kmz_only'] == 'open'
                for n in (3, 4, 5))
        and bounds[5]['pauli_status_quadratic'] == 'open'
        and bounds[5]['pauli_upper_quadratic'] == 2079
        and bounds[5]['pauli_upper_quadratic'] - bounds[5]['target'] == 3
    )
    return {
        'ok': ok,
        'targets': targets,
        'exact_c_arithmetic_checks': cchecks,
        'lower_bound_dp': lower,
        'small_n_bounds': bounds,
        'status_notes': {
            'trivial_n2': 'open in [6, 15]; target 13 undecided',
            'pauli_n2': 'obstructed: Q <= 9 < 13 (also Q <= 12 < 13 via KMZ)',
            'pauli_n3_to_n5_quadratic': (
                'obstructed using committed quadratic bound (35,135,527 < '
                '46,163,582); under KMZ-only (48,192,768) they remain open'
            ),
            'trivial_n3_to_n5': 'open (upper D-1 = 63,255,1023 >= targets)',
            'n6': 'pauli open with quadratic margin 2079 vs 2076 (gap 3)',
        },
    }


def check_sources_and_provenance():
    startup = {
        'web_search_response_ids': [
            'my0yaflo0l3e94', 'my0yamh8bbfrgh', 'my0ydzxn05ykjo',
            'my0yp7qnrw4408',
        ],
        'fetch_content_response_ids': ['my0yaly0pk5kz6', 'my0ypcgf9031bf'],
        'web_search_queries': [
            'subrank of group algebra multiplication tensor finite abelian group',
            'Christandl Vrana Zuiddam asymptotic subrank group tensor T(G)',
            'subrank matrix multiplication tensor Q(M_4) exact value',
            'Kopparty Moshkovitz Zuiddam geometric rank subrank matrix multiplication theorem',
            'border subrank higher order structure tensors algebras truncated polynomial Chang',
            'higher order group algebra tensor subrank duplicate output',
            'Derksen G-stable rank tensors upper bound border subrank definition',
            'socle degree subrank border algebra Chang Gesmundo Zuiddam',
            'Donoho Stark uncertainty principle finite abelian group support size Fourier transform proof',
        ],
        'fetched_urls': [
            'https://arxiv.org/html/2604.19872',
            'https://arxiv.org/html/2006.11206v3',
        ],
    }
    sources = [
        {
            'id': 'CGZ2026',
            'citation': (
                'Chia-Yu Chang, Fulvio Gesmundo, Jeroen Zuiddam, '
                '"Border subrank of higher order tensors and algebras", '
                'arXiv:2604.19872 (21 Apr 2026)'
            ),
            'url': 'https://arxiv.org/html/2604.19872',
            'version': 'arXiv:2604.19872 (21 Apr 2026)',
            'theorems': (
                'Theorem 2.1 (flattening/GRASSMANNIAN degeneration), '
                'Theorem 2.6 (propagation of higher-order degeneration), '
                'Proposition 3.1 (socle-degree bound)'
            ),
            'used': (
                'Context only: our duplicated-output tensor T_omega is NOT one '
                'of their k-fold algebra structure tensors T_A^{(k)} (which '
                'have one output party); no numerical bound from this paper is '
                'transplanted. Recorded to document the scope boundary and '
                'that higher-order border-subrank methods were consulted.'
            ),
            'fetched_response_id': 'my0yaly0pk5kz6',
        },
        {
            'id': 'WW2021',
            'citation': (
                'Avi Wigderson, Yuval Wigderson, "The uncertainty principle: '
                'variations on a theme", Bull. Amer. Math. Soc. (N.S.) 58 '
                '(2021), no. 2; arXiv:2006.11206v3 (11 Sep 2020)'
            ),
            'url': 'https://arxiv.org/html/2006.11206v3',
            'journal_url': (
                'https://www.ams.org/journals/bull/2021-58-02/'
                'S0273-0979-2021-01715-0/viewer/'
            ),
            'version': 'arXiv:2006.11206v3',
            'theorems': (
                'Theorem 2.1 (Primary uncertainty principle), Theorem 2.3 '
                '(rephrased k-Hadamard form), Section 3.1 (Donoho-Stark)'
            ),
            'used': (
                'Provenance for the support uncertainty inequality '
                '|supp f|*|supp Ff| >= N used in the general preimage/support '
                'bound; we also give the 3-line proof in-lane using entries <=1.'
            ),
            'fetched_response_id': 'my0ypcgf9031bf',
        },
        {
            'id': 'DONOHO_STARK1989',
            'citation': (
                'David L. Donoho, Philip B. Stark, "Uncertainty principles and '
                'signal recovery", SIAM J. Appl. Math. 49 (1989), no. 3, '
                '906-931'
            ),
            'url': 'https://doi.org/10.1137/0149053',
            'version': 'SIAM J. Appl. Math. 49(3) (1989) 906-931',
            'theorems': (
                'Original finite-group support uncertainty principle '
                '(cyclic groups; extended to all finite abelian groups as '
                'stated in WW2021 Section 3.1)'
            ),
            'used': 'Original source for the support uncertainty inequality.',
        },
        {
            'id': 'KMZ2023',
            'citation': (
                'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam, "Geometric '
                'rank of tensors and subrank of matrix multiplication", '
                'Discrete Analysis 2023, DOI 10.19086/da.73322; '
                'arXiv:2002.09472v3 (26 Apr 2023)'
            ),
            'url': 'https://arxiv.org/abs/2002.09472',
            'doi': '10.19086/da.73322',
            'ccc_version': (
                'CCC 2020, LIPIcs vol. 169, Article 35, '
                'DOI 10.4230/LIPIcs.CCC.2020.35'
            ),
            'version': 'arXiv:2002.09472v3',
            'theorems': (
                'Theorem 17: Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - '
                'floor((e+h-l)^2/4) if e+h >= l, else eh; at e=h=l=m=2^n '
                'gives ceil(3m^2/4)=3*4^{n-1}'
            ),
            'used': (
                'Conservative unconditional upper bound Q(T_pauli^{tensor n}) '
                '<= Q(M_{2^n}) <= 3*4^{n-1}; at n=2 gives 12 < 13.'
            ),
        },
        {
            'id': 'CVZ2023',
            'citation': (
                'Matthias Christandl, Peter Vrana, Jeroen Zuiddam, "Universal '
                'points in the asymptotic spectrum of tensors", J. Amer. Math. '
                'Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996; '
                'arXiv:1709.07851v3 (26 May 2018)'
            ),
            'url': 'https://arxiv.org/abs/1709.07851',
            'doi': '10.1090/jams/996',
            'version': 'arXiv:1709.07851v3',
            'theorems': (
                'Section 1.1 definitions of restriction, Q, Q~; '
                'Proposition 1.6 Q~ = min_phi phi'
            ),
            'used': (
                'Definitions and finite-witness equivalence context; taken '
                'from committed Round-17/18 text and not re-fetched this run.'
            ),
        },
        {
            'id': 'VENG2026',
            'citation': (
                'George Vengrovski (AI-generated, unrefereed), "A quadratic '
                'bound for the exact subrank of matrix multiplication", '
                'Hexagon 2612.04515v1 (20 Dec 2026)'
            ),
            'url': 'https://hexagonmath.org/2612.04515v1',
            'version': 'Hexagon 2612.04515v1',
            'theorems': (
                'Main claim Q_r <= r(r+1)/2 and strict <= r(r+1)/2 - 1 for '
                'even r (reproved self-containedly in committed '
                'R18CALG-03/04; integer refinement audited in R18W3AUD-13)'
            ),
            'used': (
                'Only via committed self-contained reproof R18CALG-03/04 '
                'and independent audit R18W3AUD-13; no Lean archive or '
                'odd-side classification relied on. Unrefereed caveat '
                'recorded.'
            ),
        },
        {
            'id': 'COMMITTED_SIBLINGS',
            'citation': (
                'Committed sibling lane text (read only, never imported): '
                'round18_coherent_algebra (R18CALG-03/04/06/07/08), '
                'round18_coherent_trivial_n2 (R18CTN2-01/03/05), '
                'round18_coherent_obstruction (R18COBS-03/04), '
                'round18_coherent_audit (R18COHAUD-03/07/08), '
                'round18_wave3_audit (R18W3AUD-13), '
                'round17_k4_subrank (R17K4-08)'
            ),
            'used': (
                'Prior results cited as committed text; exact certificates '
                'were independently rebuilt in this lane.'
            ),
        },
    ]
    quotes = {
        'kmz_theorem17_excerpt': (
            'Theorem 17. For any positive integers e <= h <= l, '
            'Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) '
            'if e+h >= l, eh otherwise.'
        ),
        'ww_primary_uncertainty': (
            'Theorem 2.3 (Primary uncertainty principle, rephrased). '
            'Let A in C^{m x n} be k-Hadamard. Then for any v in C^n, '
            '||v||_1 ||A v||_1 >= k ||v||_inf ||A v||_inf.'
        ),
        'donoho_stark_statement': (
            'If G is a finite abelian group, f: G -> C is a non-zero '
            'function and f_hat is its Fourier transform, then '
            '|supp(f)| |supp(f_hat)| >= |G|.'
        ),
        'cgz_scope_excerpt': (
            'We determine the border subrank of higher order structure '
            'tensors of several families of algebras'
        ),
    }
    quotes_sha = {
        k: hashlib.sha256(v.encode('utf-8')).hexdigest()
        for k, v in quotes.items()
    }
    ok = (
        startup['web_search_response_ids'][0] == 'my0yaflo0l3e94'
        and startup['fetch_content_response_ids'][0] == 'my0yaly0pk5kz6'
        and len(sources) == 7
        and all('id' in s and 'citation' in s for s in sources)
    )
    return {
        'ok': ok,
        'startup_web_search': startup,
        'sources': sources,
        'quotes': quotes,
        'quotes_sha256': quotes_sha,
    }


def check_caps_fields_scope():
    caps = {
        'tensor_power_n_max_certified': 2,
        'tensor_power_n_max_target_table': 8,
        'slice_matrix_dim_max': 16,
        'hadamard_dim_max': 16,
        'pauli_algebra_n_max': 2,
        'n8_illustration_N': 8,
        'quadratic_integer_refinement_r_max': 64,
        'diagonal_slice_table_N_max': 256,
        'brute_force_box_enumeration': 'not used',
        'backtracking_search': 'not used',
        'black_box_optimization': 'not used',
        'unbounded_scan': 'not used',
        'note': (
            'Bounded exact computations certify finite facts only; asymptotics '
            'and upper bounds rest on symbolic proofs or cited theorems.'
        ),
    }
    fields = {
        'exact_arithmetic': (
            'Python int and fractions.Fraction; integer Hadamard/Pauli '
            'matrices; no floats, RNG, clock or sibling imports'
        ),
        'field': (
            'Q for all finite certificates; upper bounds/asymptotic statements '
            'over C via symbolic proofs or cited theorems'
        ),
        'no_floating_point': True,
        'no_randomness': True,
        'no_sibling_imports': True,
        'finite_facts_only': True,
    }
    return {'ok': True, 'caps': caps, 'fields': fields}


def check_no_go_and_open_ledger():
    return {
        'ok': True,
        'proved_results': {
            'trivial_square_bracket': '[6, 15] (upper 15 from trivial D-1 theorem)',
            'pauli_square_bracket': (
                '[6, 9] (upper 9 from contraction + committed quadratic bound '
                'Q(M_4)=9; conservative KMZ upper 12)'
            ),
            'target13_n2': {
                'trivial': 'open (13 <= 15)',
                'pauli': 'obstructed (9 < 13, also 12 < 13)',
            },
            'diagonal_slice_no_go': (
                'r <= N/2 for restrictions whose output slices w_c are all '
                'diagonal; at N=16 excludes r=9..16; sharp at N=8 (r=4)'
            ),
            'trivial_D_minus_1': 'Q(T_trivial^{tensor n}) <= 4^n - 1 for all n',
            'pauli_small_n_targets': (
                'n=1..5 obstructed under committed quadratic bound '
                '(upper 2,9,35,135,527); n=2 unconditional via KMZ 12<13'
            ),
        },
        'scoped_structured_no_gos': [
            'diagonal output-slice family: r <= N/2 (proved here); '
            'K=0 (dim span{x_c}=N) is a special case',
            'character-diagonal ansatz (committed R18CTN2-04): r <= 8 at N=16',
        ],
        'negative_findings': [
            'No explicit coherent restriction <7>_4, <8>_4, ... above 6 was '
            'constructed for either square; lower bound stays 6.',
            'No new upper bound below 9 (Pauli) or 15 (trivial) at n=2 was '
            'proved outside the diagonal-slice family.',
            'No limit/obstruction for target_n at n>=3 for T_trivial or at '
            'n>=6 for T_pauli is proved.',
        ],
        'open_ledger': [
            'exact Q(T_trivial^{tensor 2}) in [6,15] (target 13 open)',
            'exact Q(T_pauli^{tensor 2}) in [6,9]',
            'trivial targets n=2..5 (13,46,163,582) and all n>=6 open',
            'pauli targets n>=6: n=6 gap 2079 vs 2076 (open); n>=7 upper '
            'exceeds target',
            'whether r>=9 diagonal-slice-violating restrictions exist',
            'exact Q(M_m) for m>=5; exact Q~(T_trivial), Q~(T_pauli) in '
            '[9/2^{4/3}, 4] and their equality',
        ],
        'residual_risks': [
            'The sharper Pauli bracket [6,9] and the n=3..5 Pauli target '
            'obstructions rely on the committed quadratic subrank bound '
            'R18CALG-03/04, whose source note is an unrefereed AI-generated '
            'preprint (self-contained reproof and audit R18W3AUD-13 recorded; '
            'human/formal audit recommended). The unconditional KMZ route '
            'only gives 12 at n=2 and leaves n=3..5 open.',
            'All finite certificates are bounded exact checks over Q and '
            'certify finite facts only; no finite check is promoted to an '
            'asymptotic theorem.',
            'The diagonal-slice no-go is conditional on the declared family '
            '(all w_c diagonal); general restrictions are not covered.',
            'Committed sibling certificates (boxes, N=8 character certificate, '
            'quadratic bound) are cited as committed text and rebuilt here; '
            'they are not independent external theorems.',
            'CVZ exact text was not re-fetched in this run (cited via '
            'committed text); CGZ2026 is context-only and not used for bounds.',
        ],
    }


def build_checks():
    checks = {
        'support_balanced_and_boxes': check_support_balanced_and_boxes(),
        'fourier_and_pauli_normal_form': check_fourier_and_pauli_normal_form(),
        'diagonal_slice_no_go': check_diagonal_slice_no_go(),
        'general_preimage_and_kernel_bounds': check_general_preimage_and_kernel_bounds(),
        'trivial_D_minus_1_upper_bound': check_trivial_D_minus_1_upper_bound(),
        'quadratic_bound_M4_and_witness': check_quadratic_bound_M4_and_witness(),
        'targets_and_small_n_bounds': check_targets_and_small_n_bounds(),
        'sources_and_provenance': check_sources_and_provenance(),
        'caps_fields_scope': check_caps_fields_scope(),
        'no_go_and_open_ledger': check_no_go_and_open_ledger(),
    }
    names = list(checks.keys())
    failures = [name for name in names if not checks[name].get('ok')]
    return {
        'check_names': names,
        'check_count': len(names),
        'failure_count': len(failures),
        'failed_checks': failures,
        'all_ok': len(failures) == 0,
        'checks': checks,
    }
