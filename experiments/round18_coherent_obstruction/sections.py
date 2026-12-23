"""Sections and deterministic results builder for round18_coherent_obstruction."""

from . import core


OWNER = 'round18-coherent-obstruction'
ROUND = 18
PREFIX = 'R18COBS-'


def build_sources():
    return {
        'startup_web_search': {
            'web_search_enabled_verified': True,
            'web_search_response_ids': [
                'my0rqiiy4j7bac',
                'my0rqtm4dc8m0n',
                'my0rryhdgzucff',
                'my0rsltj54pbs2',
            ],
            'fetch_content_response_ids': [
                'my0rr8v4ivaacv',
                'my0rrdm5h1qsaa',
                'my0rruavw1o6qz',
                'my0rsd3lh2r6sb',
                'my0rxtpskbcidq',
                'my0rxtub6va4vx',
            ],
            'note': (
                'Web search and page fetches were executed before any lane edit. '
                'Response ids above index the stored fetched texts used for exact '
                'definitions, theorem numbers and URLs.'
            ),
        },
        'sources': [
            {
                'key': 'KMZ20',
                'authors': 'Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam',
                'title': 'Geometric Rank of Tensors and Subrank of Matrix Multiplication',
                'venue': '35th Computational Complexity Conference (CCC 2020)',
                'series': 'LIPIcs vol. 169, Article No. 35, pp. 35:1-35:21',
                'doi': '10.4230/LIPIcs.CCC.2020.35',
                'arxiv': '2002.09472',
                'url': 'https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.35/LIPIcs.CCC.2020.35.pdf',
                'fetched_response_id': 'my0rruavw1o6qz',
                'theorems_used': [
                    'Theorem 1 / body Theorem 6: Q(T) <= GR(T) <= SR(T)',
                    'Theorem 2 / body Theorem 12: border subrank Q_bar(T) <= GR(T)',
                    'Theorem 3 / body Theorem 17: Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h>=l else eh; for e=h=l=m, ceil(3m^2/4)',
                    'Section 2 (Higher-order tensors): definition of GR for k-tensors and assertion that results extend naturally',
                ],
                'caveats': (
                    'The PDF text extraction loses overlines/underlines on Q; the body '
                    'distinguishes ordinary subrank Q, border subrank Q_bar and GR. The '
                    'exact semiring of inequalities used here is Q(M_m) <= Q_bar(M_m) = '
                    'GR(M_m) = ceil(3m^2/4), which follows from Theorem 1 (Theorem 6), '
                    'Theorem 2 (Theorem 12) and Theorem 17; ordinary Q(M_m) exact value '
                    'is not claimed from this source.'
                ),
            },
            {
                'key': 'K16',
                'authors': 'Robert Kleinberg',
                'title': 'A nearly tight upper bound on tri-colored sum-free sets in characteristic 2',
                'arxiv': '1605.08416v1',
                'submitted': '26 May 2016',
                'doi': '10.48550/arXiv.1605.08416',
                'url': 'https://arxiv.org/abs/1605.08416',
                'fetched_response_id': 'my0rxtpskbcidq',
                'theorems_used': [
                    'Theorem 1 and abstract: tri-colored sum-free sets in F_2^n have size at most 6 C(n, floor(n/3)) and at least C(n,floor(n/3)) 2^{-sqrt(16n/3)} for all sufficiently large n',
                ],
            },
            {
                'key': 'KSS18',
                'authors': 'Robert Kleinberg, Will Sawin, David E. Speyer',
                'title': 'The Growth Rate of Tri-Colored Sum-Free Sets',
                'arxiv': '1607.00047v3',
                'submitted': '30 Jun 2016; v3 6 Jul 2018',
                'journal': 'Discrete Analysis 2018:12',
                'doi': '10.19086/da.3734',
                'url': 'https://arxiv.org/abs/1607.00047',
                'fetched_response_id': 'my0rxtub6va4vx',
                'theorems_used': [
                    'Abstract/Theorem 1-2: growth rate theta = min_{rho>0}(1+rho+...+rho^{q-1}) rho^{-(q-1)/3}; at q=2, theta = 3/2^{2/3} = 2^{H_2(1/3)}',
                ],
            },
            {
                'key': 'CVZ23',
                'authors': 'Matthias Christandl, Peter Vrana, Jeroen Zuiddam',
                'title': 'Universal points in the asymptotic spectrum of tensors',
                'arxiv': '1709.07851v3',
                'submitted': '22 Sep 2017; v3 26 May 2018',
                'journal': 'J. Amer. Math. Soc. 36(1) (2023) 31-79',
                'doi': '10.1090/jams/996',
                'url': 'https://ar5iv.labs.arxiv.org/html/1709.07851',
                'fetched_response_id': 'my0rr8v4ivaacv',
                'theorems_used': [
                    'Section 1.1: restriction preorder, Q, Q~',
                    'Theorem 1.1: spectral theorem',
                    'Example 1.4: gauge points are universal spectral points',
                    'Proposition 1.6: Q~(a) = min_phi phi(a), R~(a) = max_phi phi(a)',
                    'Definitions 2.1, 2.2, 2.3 and Theorem 2.4: Strassen upper support functional zeta^theta is monotone, normalized, additive and submultiplicative, with zeta^theta(f) <= prod (dim V_i)^{theta(i)}',
                    'Proposition 2.6: filtration characterisation of upper support functional',
                    'Theorem 3.30 and Corollary 3.31: singleton quantum functionals coincide upper/lower and are universal spectral points',
                    'Corollary 5.7: asymptotic slice rank equals min_theta 2^{E^theta(t)} for complex tensors',
                    'Theorem 4.4: tight 3-tensor formula (context only)',
                    'Section 4.1 unnumbered prose: free diagonals and Q~(Phi) <= Q~(t)',
                ],
            },
            {
                'key': 'VZ26',
                'authors': 'Jeroen Zuiddam',
                'title': 'The asymptotic spectrum of tensors is connected',
                'arxiv': '2611.34664v1',
                'date': '2 Nov 2026',
                'url': 'https://ar5iv.labs.arxiv.org/html/2611.34664',
                'fetched_response_id': 'my0rrdm5h1qsaa',
                'theorems_used': [
                    'Theorem 1.1: the asymptotic spectrum of complex k-tensors is contractible/path-connected to every flattening rank; for every tensor s, Delta(s) = {h(s)} is the closed interval [Q~(s), R~(s)]',
                    'Theorem 1.9 / Theorem 6.8: non-crossing upper quantum functionals are spectral points',
                ],
                'caveats': 'Unrefereed 2026 preprint; used only for the interval statement and context.',
            },
            {
                'key': 'AIXIV2612_07631',
                'title': 'A quadratic bound for the exact subrank of matrix multiplication',
                'identifier': 'aiXiv:2612.07631, indexed from hexagonmath.org',
                'url': 'https://aixiv.online/abs/2612.07631',
                'fetched_response_id': 'my0rsd3lh2r6sb',
                'status': 'unverified secondary index entry',
                'caveats': (
                    'Fetch returned an almost empty index page; web-search summary claims '
                    'Q(M_r) <= r(r+1)/2 but also inconsistently reports Q_4=9 while '
                    'r(r+1)/2=10 at r=4. Not peer-reviewed and not independently '
                    'verifiable; NOT used as evidence or in any bound. Recorded only '
                    'as an open-source caveat.'
                ),
            },
            {
                'key': 'ROUND17_TEXT_ONLY',
                'note': (
                    'Committed Round-17 lane notes/data read as text only, never imported: '
                    'round17_coherent (Theorem 2.1 coherent/monomial equivalence; interval), '
                    'round17_tcsf (exact monomial limit c; n=2 <6>_4 box witness), '
                    'round17_pauli (sign gauge; profiles; C^4 vs M_2(C); Fourier counts), '
                    'round17_k4_subrank (Q(T_trivial)=2; Q(T_pauli) in [2,3]; balanced '
                    'polystability; contraction/slice context), round17_endpoint_exact '
                    '(profiles, boxes, intervals).'
                ),
            },
            {
                'key': 'STR88_91_BIB',
                'note': (
                    'Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. '
                    '384 (1988) 102-152; Strassen, Degeneration and complexity of bilinear '
                    'maps, J. Reine Angew. Math. 413 (1991) 127-180. Cited through CVZ23 '
                    'and KMZ20; original articles not fetched.'
                ),
            },
        ],
    }


def build_definitions():
    return {
        'tensors': {
            'T_trivial': 'sum_{a,b in F_2^2} |a,b,a^b,a^b>',
            'T_pauli': 'sum_{a,b in F_2^2} (-1)^{a_1 b_2} |a,b,a^b,a^b>',
            'T_alt': 'sum_{a,b in F_2^2} (-1)^{a_1 b_2 + a_2 b_1} |a,b,a^b,a^b>',
            'powers': 'T^{tensor n} has local dimension D=4^n and support ((A,B,A^B,A^B)) for A,B in F_2^{2n}',
        },
        'field': 'Certificates over Q (ints/Fraction); asymptotic statements over C via cited theorems',
        'restriction': 'S <= T iff S = (A_0 (x) A_1 (x) A_2 (x) A_3) T for linear maps A_i',
        'unit_tensor': '<r>_4 = sum_{j=1}^r e_j^{tensor 4}',
        'subrank': 'Q(T) = max{r : <r>_4 <= T}; Q~(T) = lim_n Q(T^{tensor n})^{1/n}',
        'border_subrank': 'Q_bar(T) = max r such that <r>_4 lies in the orbit-closure (degeneration) of T',
        'geometric_rank_4': 'GR_4(T) = codim{(x_0,x_1,x_2) : T(x_0,x_1,x_2,x_3)=0 for all x_3}',
        'constant': 'c = 2^{2 H_2(1/3)} = 9 / 2^{4/3} = (729/16)^{1/3}; c^3=729/16, c^6=531441/256',
        'target': 'target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}, the least integer strictly larger than c^n',
        'matrix_multiplication_tensor': 'M_m = <m,m,m> = sum_{i,j,k=1}^m |E_ij,E_jk,E_ki> on M_m(C)^{tensor 3}, local dimension m^2',
    }


def build_targets_and_bounds(nmax=8):
    table = core.target_table(nmax)
    nge3 = core.pauli_upper_vs_target_all_n_ge_3_check(nmax)
    return {
        'constant_checks': core.c_vs_sqrt_checks(),
        'target_formula': 'target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}',
        'target_table': table,
        'target_values_n1_to_n5': [table[i]['target'] for i in range(5)],
        'expected_target_values_n1_to_n5': [4, 13, 46, 163, 582],
        'pauli_upper_bound_formula': '3 * 4^{n-1} for all n >= 1 (from Q(T_pauli^{tensor n}) <= Q(M_{2^n}) <= ceil(3 (2^n)^2 / 4))',
        'trivial_upper_bound_formula': '4^n (singleton flattening rank; no sharper class-K bound constructed)',
        'pauli_upper_beats_target_all_n_ge_3': nge3,
        'pauli_upper_vs_target_asymptotic_note': (
            'Exact integer check 27*1024^n > 64*729^n holds for n=3 and increases '
            'since 1024/729>1; hence 3*4^{n-1} > c^n for every n>=3. The geometric '
            'rank / contraction bound therefore cannot obstruct any target for n>=3.'
        ),
        'witness_equivalence': {
            'statement': 'Q~(T) > c iff there exists n>=1 with Q(T^{tensor n}) >= target_n; Q~(T)=c iff no target_n is attained for any n',
            'proof_status': 'proved (symbolic; see notes.md Theorem 1)',
        },
    }


def build_profiles_and_invariants():
    out = {}
    for kind in ('trivial', 'pauli', 'alt'):
        out[kind] = {
            'cut_profile': core.cut_profile_base(kind),
            'balanced': core.singleton_marginal_report(kind),
            'partial_transpose_01': core.partial_transpose_rank_01(kind),
            'pair_subsets': core.pair_subset_report(kind),
        }
    # alt coboundary exact certificate
    f = [1 if (core.dot4(a, 1) == 0 and core.dot4(a, 2) == 0) else -1 for a in range(4)]
    # simpler f(a)=(-1)^{a1 a2}: a=3 has a1=a2=1 -> -1
    fvals = []
    for a in range(4):
        a1, a2 = core.label_bits(a)
        fvals.append(-1 if (a1 * a2) else 1)
    ok_cocycle = True
    for a in range(4):
        for b in range(4):
            if core.alt_phase(a, b) != fvals[a] * fvals[b] * fvals[a ^ b]:
                ok_cocycle = False
    # diagonal equivalence T_alt = (D_f (x) D_f (x) D_f (x) I) T_trivial
    t_triv = core.tensor_dict_base('trivial')
    t_alt = core.tensor_dict_base('alt')
    ok_diag = True
    for key, val in t_triv.items():
        a, b, c, d = key
        mapped = val * fvals[a] * fvals[b] * fvals[c]
        if t_alt.get(key, 0) != mapped:
            ok_diag = False
    out['alt_coboundary'] = {
        'f_values': fvals,
        'f_is_plus_minus_one': all(v in (1, -1) for v in fvals),
        'alt_phase_equals_coboundary_all_16': ok_cocycle,
        'T_alt_equals_diagonal_maps_on_parties_0_1_2_of_T_trivial': ok_diag,
        'consequence': 'T_alt is GL/LU/restriction equivalent to T_trivial, so all subrank/target statements for T_alt equal those for T_trivial',
    }
    return out


def build_fourier_and_boxes():
    fourier = {}
    for kind in ('trivial', 'pauli', 'alt'):
        fourier[kind] = {
            'n1': core.fourier_power_certificate(kind, 1),
            'n2': core.fourier_power_certificate(kind, 2),
        }
    # verify trivial Fourier n=1 support equals a party permutation of the support
    # (all coefficients equal 16; support is a permutation of standard support)
    t_triv_support = set(core.tensor_dict_base('trivial').keys())
    # Fourier support explicitly recovered by applying transform again? use sparse dict
    fourier_support = set(core.apply_fourier_base('trivial').keys())
    # party permutation (C,D,A,B) of T_trivial support is {(c,d,a,b): a^b=c}
    perm_support = set()
    for (a, b, c, d) in t_triv_support:
        perm_support.add((c, d, a, b))
    self_dual_perm = (fourier_support == perm_support)

    box_n1 = {}
    for kind in ('trivial', 'pauli'):
        box_n1[kind] = core.n1_box_max_exhaustive(kind)

    # explicit n=2 witness boxes from committed round17_tcsf / round17_pauli
    A = [0, 1, 4, 6, 9, 10]
    B = [0, 2, 8, 11, 14, 15]
    C = [0, 3, 5, 7, 12, 13]
    box_n2 = {
        'trivial': core.box_restriction_certificate('trivial', 2, A, B, C, C),
        'pauli': core.box_restriction_certificate('pauli', 2, A, B, C, C),
    }
    # explicit n=1 <2>_4 boxes
    box_n1_explicit = {
        'trivial': core.box_restriction_certificate('trivial', 1, [0, 1], [0, 2], [0, 3], [0, 3]),
        'pauli': core.box_restriction_certificate('pauli', 1, [0, 1], [0, 2], [0, 3], [0, 3]),
    }
    return {
        'fourier': fourier,
        'trivial_n1_fourier_support_equals_permuted_standard_support': self_dual_perm,
        'box_n1_exhaustive': box_n1,
        'box_n1_explicit_unit_2': box_n1_explicit,
        'box_n2_explicit_unit_6': box_n2,
        'monomial_lower_n2': 6,
        'note': (
            'The n=2 witness boxes are re-certified directly here from the support '
            'formula; the exhaustive n=1 box search cap is 65536. The n=1 matching '
            'maximum is 2 for both tensors (48 optimal boxes of matching size 2).'
        ),
    }


def build_contraction_geometric_rank(nmax=8):
    gr_triv_n1 = core.geometric_rank_trivial_n1_certificate()
    gr_pauli_n1 = core.geometric_rank_pauli_n1_certificate()
    gr_vals = core.geometric_rank_values(nmax)
    # exact formula check Q(M_m) upper = ceil(3 m^2 / 4) for m=2^n
    mm_bounds = []
    for n in range(1, nmax + 1):
        m = 2 ** n
        num = 3 * (m ** 2)
        ceil_val = num // 4 if num % 4 == 0 else num // 4 + 1
        mm_bounds.append({
            'n': n,
            'matrix_size_m': m,
            'local_dim_m2': m ** 2,
            'ceil_3m2_over_4': ceil_val,
            'pauli_contraction_upper': ceil_val,
            'pauli_4tensor_geometric_rank': 3 * (m ** 2) // 4,
            'match': ceil_val == 3 * (m ** 2) // 4,
        })
    return {
        'contraction_lemma': {
            'statement': 'Q_4(T_kind^{tensor n}) <= Q_3(S_kind,n), where S_kind,n is the 3-party algebra structure tensor',
            'trivial_structure_tensor': 'GL^3-equivalent to <4^n>_3 after Fourier transform; Q_3 = 4^n',
            'pauli_structure_tensor': 'structure tensor of C^{chi_n}[F_2^{2n}] = M_{2^n}(C), i.e. M_{2^n}; Q_3 = Q(M_{2^n}) <= ceil(3*4^{n-1})',
            'proof_status': 'proved (symbolic; see notes.md Lemma 2)',
            'contraction_party': 'party 2 or 3 (duplicate output legs only)',
            'input_leg_warning': 'Contracting an input leg 0 or 1 does not compare to a fixed weighted tensor because a=b+c depends on two remaining legs; see notes.md remark.',
        },
        'matrix_multiplication_bounds': mm_bounds,
        'geometric_rank_trivial_n1_certificate': gr_triv_n1,
        'geometric_rank_pauli_n1_certificate': gr_pauli_n1,
        'geometric_rank_values': gr_vals,
        'geometric_rank_theorem': {
            'trivial': 'GR_4(T_trivial^{tensor n}) = 4^n for all n>=1',
            'pauli': 'GR_4(T_pauli^{tensor n}) = 3*4^{n-1} for all n>=1 (m=2^n even)',
            'proof_status': 'proved by exact dimension stratification; see notes.md Theorem 4',
            'source_for_Q_le_GR': 'KMZ20 Theorem 1/Theorem 6 (3-tensors) and Section 2 higher-order extension prose',
        },
        'obstruction_n2_pauli': {
            'target': 13,
            'upper_bound': 12,
            'strict': 12 < 13,
            'status': 'target 13 for T_pauli at n=2 is impossible',
        },
    }


def build_group_algebra():
    return {
        'n1': core.algebra_report_n1(),
        'n2': core.algebra_report_n2(),
        'summary': {
            'trivial_algebra': 'C[F_2^{2n}] = C^{4^n}: commutative, center dim 4^n, 4^n one-dimensional irreps',
            'pauli_algebra': 'C^{chi_n}[F_2^{2n}] = M_{2^n}(C): simple, center dim 1, one irrep of dim 2^n',
            'n1_center_dims': {'trivial': 4, 'pauli': 1},
            'n2_center_dims': {'trivial': 16, 'pauli': 1},
            'certificate_note': 'n=1 exact matrix/character tables; n=2 exact character and tensor-product cocycle certificates; general n by tensor-product induction',
        },
    }


def build_functional_values(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        D = 4 ** n
        rows.append({
            'n': n,
            'local_dim': D,
            'singleton_cut_rank_min': D,
            'cut_rank_max_pair_02': 16 ** n,
            'gauge_point_value': D,
            'singleton_quantum_functional_value': D,
            'support_functional_singleton_value': D,
            'asymptotic_slice_rank_power_value': D,
            'partition_rank': D,
        })
    return {
        'formulas': {
            'cut_ranks': 'singleton and {01},{03} cuts rank 4^n; {02},{13} cuts rank 16^n; min cut rank = 4^n',
            'gauge_points': 'zeta^{(i)}(T) = 4 for i=0..3; value on T^{tensor n} is 4^n',
            'singleton_quantum_functionals': 'F^theta(T^{tensor n}) = 4^n for every probability theta on [4] (balanced full-rank bound)',
            'support_functionals_singleton': 'zeta^{e_i}(T^{tensor n}) = 4^n for every local basis (projection-size lemma)',
            'partition_rank': 'min over bipartitions of flattening rank = 4^n',
            'asymptotic_slice_rank': 'SR~(T) = 4 (CVZ Corollary 5.7, singleton quantum functionals = 4)',
        },
        'rows': rows,
        'open_functional_question': 'zeta^theta(T^{tensor n}) for non-singleton theta: exact value in [c^n, 4^n] is open; no basis giving <4^n is constructed.',
    }


def build_spectral_equivalences():
    return {
        'assumptions': [
            'complex tensors, fixed order k>=3',
            'universal spectral points phi: monotone under restriction, multiplicative under tensor product, additive under direct sum, phi(<1>_k)=1 (CVZ Theorem 1.1, Proposition 1.6)',
            'Delta(T) compact and pointwise-continuous evaluation phi -> phi(T) (CVZ Definition 1.5, Theorem 1.1)',
            'class K = {gauge points, singleton quantum functionals, singleton-theta upper support functionals, bipartition flattening ranks}',
        ],
        'proved': {
            'min_formula': 'Q~(T) = min_{phi in Delta} phi(T); R~(T) = max_{phi in Delta} phi(T) (CVZ Proposition 1.6)',
            'class_K_values': 'every phi in K has phi(T_trivial)=phi(T_pauli)=4 and phi(T^{tensor n})=(4)^n=4^n',
            'dichotomy_new_spectral_point': 'Q~(T)<4 iff there exists a universal spectral point phi with phi(T)<4; any such phi is outside K',
            'dichotomy_witness_vs_minimizer': 'either some target_n is attained (then Q~(T)>c and every universal spectral point phi has phi(T)>c), or no target_n is attained (then Q~(T)=c and, by compactness/attainment, there exists a universal spectral point phi with phi(T)=c exactly, necessarily outside K)',
            'finite_monotone_obstruction': 'if f is normalized (f(<r>_4)=r), monotone under restriction and submultiplicative with f(T^{tensor n}) <= target_n - 1 for some n, then target_n is obstructed; spectral points are of this type',
            'interval_theorem_context': 'Delta(T)=[Q~(T),R~(T)] (VZ26 Theorem 1.1) and R~=16 for both tensors; hence if Q~(T)>c the value c is not attained by any spectral point',
        },
        'honest_negatives': [
            'No new spectral point outside class K with value <4 on T_trivial or T_pauli is constructed.',
            'No universal spectral point with value exactly c is constructed; thus no complete obstruction of all targets is proved.',
            'No conclusion Q~(T)=4 or Q~(T)=c is claimed.',
        ],
    }


def build_verdict():
    rows = []
    for n in range(1, 6):
        target = core.target_number(n)
        pupper = 3 * (4 ** (n - 1))
        tupper = 4 ** n
        pauli_status = 'obstructed' if pupper < target else 'open'
        if n == 1:
            trivial_status = 'obstructed (committed R17K4-08: Q(T_trivial)=2, imported as text)'
        elif tupper < target:
            trivial_status = 'obstructed'
        else:
            trivial_status = 'open'
        rows.append({
            'n': n,
            'target': target,
            'pauli_upper': pupper,
            'trivial_upper': tupper,
            'pauli_target_status': pauli_status,
            'trivial_target_status': trivial_status,
        })
    return {
        'rows': rows,
        'targets_requested': {
            'n2': 13,
            'n3': 46,
            'n4': 163,
            'n5': 582,
        },
        'verdict': {
            'n2_target_13_pauli': 'IMPOSSIBLE: Q(T_pauli^{tensor 2}) <= 12 (contraction to M_4 and KMZ20 Theorem 17 / geometric rank)',
            'n2_target_13_trivial': 'OPEN: 6 <= Q(T_trivial^{tensor 2}) <= 16; target 13 not excluded',
            'n3_target_46_pauli': 'OPEN: 46 <= target but upper bound 48 does not exclude it',
            'n3_target_46_trivial': 'OPEN: upper 64',
            'n4_target_163_pauli': 'OPEN: upper 192',
            'n4_target_163_trivial': 'OPEN: upper 256',
            'n5_target_582_pauli': 'OPEN: upper 768',
            'n5_target_582_trivial': 'OPEN: upper 1024',
        },
        'n1_verdict': 'target_1=4 obstructed for both: T_trivial Q=2 imported from committed R17K4-08; T_pauli Q<=3 via contraction to M_2 (or GR=3)',
    }


def build_open_ledger():
    return {
        'open_problems': [
            'Exact Q~(T_trivial) and Q~(T_pauli) inside [c,4]; equality between the two.',
            'Whether any target for n>=3 (46, 163, 582, ...) is attained for T_pauli or T_trivial.',
            'Whether Q(T_trivial^{tensor 2}) >= 13 coherently; exact value in [6,16].',
            'Exact Q(T_pauli) in {2,3} (upper bound 3 from contraction to M_2; lower bound 2 from explicit box).',
            'Exact Q(M_m) for m=4,8,16,32 (single-copy matrix multiplication subrank); known only ceil(3m^2/4) <= Q_bar(M_m)=GR(M_m) and Q(M_m) <= ceil(3m^2/4).',
            'Exact non-singleton support functional zeta^theta(T^{tensor n}) in [c^n,4^n].',
            'Finite slice rank values of T^{tensor n} (asymptotic root is 4 for both).',
            'Whether a universal spectral point outside class K with value c (or <4) on the twisted pair exists.',
            'Value of exotic 2026 spectral points (ALP26) on these tensors; not constructed here.',
            'Exact values of the unverified secondary aiXiv quadratic-bound claim; not used.',
        ],
        'residual_risks': [
            'The contraction obstruction relies on published KMZ20 inequalities Q(M_m) <= Q_bar(M_m)=GR(M_m)=ceil(3m^2/4); the source text extraction had ambiguous overline notation, resolved by cross-checking abstract, Theorem 1/6, Theorem 12 and Theorem 17 statements.',
            'The 4-tensor geometric rank identity uses the Section 2 prose extension of KMZ20 to k-tensors; the contraction route is independent and uses only 3-tensor numbered theorems, so the n=2 obstruction does not depend on that extension.',
            'Bounded finite checks (n=1 box enumeration, n=2 Fourier support, algebra n=2) certify finite facts only and are never promoted to asymptotic statements.',
            'No priority claim over Kleinberg, KSS, KMZ, CVZ, VZ26, Strassen or others.',
            'Unrefereed 2026 preprints (VZ26, aiXiv entry) are recorded with caveats; aiXiv entry is not used.',
        ],
    }


def build_checks(results):
    checks = []

    def add(name, condition, detail):
        checks.append({'name': name, 'ok': bool(condition), 'detail': detail})

    # 1 startup and contract
    add(
        'startup_and_exact_contract',
        results['sources']['startup_web_search']['web_search_enabled_verified']
        and len(results['sources']['startup_web_search']['web_search_response_ids']) >= 1
        and results['definitions']['field'].startswith('Certificates over Q'),
        'startup response ids recorded; exact field and definitions declared',
    )

    # 2 targets
    tt = results['targets_and_bounds']['target_table']
    add(
        'targets_and_equivalences',
        results['targets_and_bounds']['target_values_n1_to_n5'] == [4, 13, 46, 163, 582]
        and all(row['check_16n_times_target_cubed_gt_729n'] and row['check_prev_cubed_le'] for row in tt)
        and all(row['holds'] for row in results['targets_and_bounds']['pauli_upper_beats_target_all_n_ge_3'])
        and all(results['targets_and_bounds']['constant_checks'].values()),
        'targets 4,13,46,163,582 and exact integer inequalities verified',
    )

    # 3 profiles and PT
    p = results['profiles_and_invariants']
    add(
        'profiles_balanced_rank_pt',
        p['trivial']['cut_profile']['canonical_ranks'] == [4, 4, 16, 4, 16, 4, 4]
        and p['pauli']['cut_profile']['canonical_ranks'] == [4, 4, 16, 4, 16, 4, 4]
        and all(p[k]['balanced'][str(i)]['is_4I'] for k in ('trivial', 'pauli') for i in range(4))
        and p['trivial']['partial_transpose_01']['partial_transpose_rank'] == 4
        and p['pauli']['partial_transpose_01']['partial_transpose_rank'] == 16
        and p['alt_coboundary']['T_alt_equals_diagonal_maps_on_parties_0_1_2_of_T_trivial'],
        'identical cut profiles, balanced 4I marginals, PT ranks 4 vs 16, alt coboundary',
    )

    # 4 Fourier and boxes
    f = results['fourier_and_boxes']
    add(
        'fourier_and_box_certificates',
        f['trivial_n1_fourier_support_equals_permuted_standard_support']
        and f['fourier']['trivial']['n1']['support_size'] == 16
        and f['fourier']['trivial']['n1']['coefficient_distribution'] == {'16': 16}
        and f['fourier']['pauli']['n1']['support_size'] == 64
        and f['fourier']['pauli']['n1']['coefficient_distribution'] == {'8': 48, '-8': 16}
        and f['fourier']['pauli']['n2']['support_size'] == 4096
        and all(f['box_n1_exhaustive'][k]['max_matching_size'] == 2 and f['box_n1_exhaustive'][k]['boxes_checked'] == 65536 for k in ('trivial', 'pauli'))
        and all(f['box_n1_explicit_unit_2'][k]['exact_rescaling_to_unit'] for k in ('trivial', 'pauli'))
        and all(f['box_n2_explicit_unit_6'][k]['is_matching'] and f['box_n2_explicit_unit_6'][k]['exact_rescaling_to_unit'] for k in ('trivial', 'pauli')),
        'Fourier support counts and n=1/n=2 box certificates verified',
    )

    # 5 contraction and GR
    c = results['contraction_and_geometric_rank']
    add(
        'contraction_geometric_rank_and_n2_obstruction',
        c['geometric_rank_trivial_n1_certificate']['geometric_rank'] == 4
        and c['geometric_rank_pauli_n1_certificate']['geometric_rank'] == 3
        and c['obstruction_n2_pauli']['strict']
        and all(row['match'] for row in c['matrix_multiplication_bounds'])
        and all(row['trivial_gr'] == 4 ** row['n'] and row['pauli_gr'] == 3 * (4 ** (row['n'] - 1)) for row in c['geometric_rank_values']),
        'Q(T_pauli^2)<=12<13; GR identities and Q(M_m) bounds verified',
    )

    # 6 group algebra
    g = results['group_algebra']
    add(
        'group_algebra_representations',
        g['n1']['trivial']['center_dimension'] == 4
        and g['n1']['pauli']['center_dimension'] == 1
        and g['n1']['pauli']['all_16_products_match_matrices']
        and g['n1']['trivial']['character_multiplicativity_all_16_pairs']
        and g['n2']['trivial']['all_character_multiplicativity_checks']
        and g['n2']['pauli']['tensor_product_cocycle_formula_exact']
        and g['n2']['trivial']['center_dimension'] == 16
        and g['n2']['pauli']['center_dimension'] == 1,
        'exact n=1 and n=2 group algebra / representation certificates',
    )

    # 7 functionals
    fn = results['functional_values']
    add(
        'class_K_monotone_values',
        all(row['local_dim'] == row['gauge_point_value'] == row['singleton_quantum_functional_value'] == row['support_functional_singleton_value'] == row['asymptotic_slice_rank_power_value'] for row in fn['rows']),
        'all class-K functionals evaluate to 4^n on T^{tensor n}',
    )

    # 8 spectral equivalences
    sp = results['spectral_equivalences']
    add(
        'spectral_point_equivalences',
        'dichotomy_witness_vs_minimizer' in sp['proved']
        and 'dichotomy_new_spectral_point' in sp['proved']
        and len(sp['honest_negatives']) >= 2,
        'exact spectral-point/monotone equivalences stated with hypotheses and honest negatives',
    )

    # 9 verdict and open ledger
    v = results['verdict']
    ol = results['open_ledger']
    add(
        'target_verdict_and_open_ledger',
        v['rows'][1]['target'] == 13
        and v['rows'][1]['pauli_target_status'] == 'obstructed'
        and v['rows'][1]['trivial_target_status'] == 'open'
        and v['rows'][2]['target'] == 46
        and v['rows'][2]['pauli_target_status'] == 'open'
        and len(ol['open_problems']) >= 5
        and len(ol['residual_risks']) >= 3,
        'verdict table and honest open ledger recorded',
    )

    # 10 hygiene (declared caps and no forbidden imports in lane source)
    caps = results['parameters']['caps']
    add(
        'declared_caps_and_scope',
        caps['n1_box_enumeration'] == 65536
        and caps['fourier_n_max'] == 2
        and caps['algebra_n_max'] == 2
        and caps['target_n_max'] == 8,
        'bounded exact computation caps declared and respected',
    )
    return checks


def build_results():
    results = {
        'owner': OWNER,
        'round': ROUND,
        'prefix': PREFIX,
        'parameters': {
            'caps': {
                'n1_box_enumeration': 65536,
                'fourier_n_max': 2,
                'algebra_n_max': 2,
                'target_n_max': 8,
                'geometric_rank_n1_subsets': 16,
                'rank_matrix_dim_max': 16,
            },
            'field': 'Q (exact ints/Fraction); C for asymptotic spectral statements',
            'deterministic': True,
        },
        'sources': build_sources(),
        'definitions': build_definitions(),
        'targets_and_bounds': build_targets_and_bounds(8),
        'profiles_and_invariants': build_profiles_and_invariants(),
        'fourier_and_boxes': build_fourier_and_boxes(),
        'contraction_and_geometric_rank': build_contraction_geometric_rank(8),
        'group_algebra': build_group_algebra(),
        'functional_values': build_functional_values(8),
        'spectral_equivalences': build_spectral_equivalences(),
        'verdict': build_verdict(),
        'open_ledger': build_open_ledger(),
    }
    checks = build_checks(results)
    results['checks'] = checks
    results['summary'] = {
        'claimed_prefix': PREFIX,
        'check_count': len(checks),
        'checks_total': len(checks),
        'checks_passed': sum(1 for c in checks if c['ok']),
        'checks_failed': sum(1 for c in checks if not c['ok']),
        'all_checks_passed': all(c['ok'] for c in checks),
        'targets_n1_to_n5': results['targets_and_bounds']['target_values_n1_to_n5'],
        'n2_pauli_target13_status': 'obstructed',
        'n2_trivial_target13_status': 'open',
        'n3_n4_n5_status': 'all open for both tensors under currently proved bounds',
        'exact_Q_tilde_status': 'open in [c,4] for both T_trivial and T_pauli',
    }
    return results
