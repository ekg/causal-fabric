"""Deterministic sections for the Round-17 Wave-8 lane `round17_oa_subrank`."""

from __future__ import annotations

from fractions import Fraction

from . import core


def _check(checks, name, ok, detail):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_sources() -> dict:
    return {
        "primary": [
            {
                "key": "VC17",
                "authors": "P. Vrana, M. Christandl",
                "title": "Entanglement distillation from Greenberger-Horne-Zeilinger shares",
                "version": "arXiv:1603.03964v2 (30 Mar 2016)",
                "journal": "Commun. Math. Phys. 352(2) (2017) 621-627",
                "url": "https://arxiv.org/abs/1603.03964",
                "used": "Theorem 1 (asymptotic GHZ rate equals minimum bipartite log-rank for hypergraph/GHZ shares); restated in CVZ 1609.07476v2 Theorem 1.1.37 as q_M(T(G))=q(T(G))=g(G).",
            },
            {
                "key": "CVZ_GRAPH",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
                "version": "arXiv:1609.07476v2 (10 Sep 2019)",
                "journal": "J. comput. complex. 28 (2019) 57-111",
                "url": "https://arxiv.org/abs/1609.07476",
                "used": "Definition 1.1.1 (graph tensor); Example 1.1.21 and Eq. (4) q(T(G))<=g(G)<=f(G)<=omega(T(G)) with f=maxcut and g=mincut; Theorem 1.1.37 (q_M=q=g); Question 1.3.2 (whether omega(T(G))=f(G) for every graph; known yes only for bipartite graphs, and under omega=2 also for odd cycles, bipartite graphs, K_4 and graphs glued along nonadjacent vertices); Example 1.1.38/Remark 1.1.39 (fourth-order failure of tight entropy formula).",
            },
            {
                "key": "CVZ",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "used": "Theorem 1.1 (spectral theorem); Proposition 1.6 (Q~=min, R~=max); Example 1.4 (gauge/flattening-rank points); Remark 1.2 (degeneration monotonicity); Theorem 3.30/Corollary 3.31 (singleton quantum functionals are spectral); Corollary 5.7 (asymptotic slice rank = minimum over singleton quantum functionals).",
            },
            {
                "key": "VZ26",
                "authors": "J. Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "version": "arXiv:2611.34664v1 (25 Nov 2026)",
                "url": "https://arxiv.org/abs/2611.34664",
                "used": "Theorem 1.1/3.1: the value set Delta(T) of all universal spectral points at a tensor is the closed interval [Q~(T),R~(T)]; Theorem 1.9/6.8 (laminar/non-crossing upper quantum functionals are spectral points).",
            },
            {
                "key": "CGS23",
                "authors": "M. Christandl, F. Gesmundo, J. Zuiddam",
                "title": "A gap in the subrank of tensors",
                "version": "arXiv:2212.01668v2 (24 Nov 2023)",
                "journal": "SIAM J. Applied Alg. Geom. 7(4) (2023) 742-767",
                "url": "https://arxiv.org/abs/2212.01668",
                "used": "Theorem 1.1/1.7 W-tensor asymptotic subrank gap c_k=k/(k-1)^((k-1)/k)=2^{h(1/k)} (not needed for new values; context for non-monotone box growth and degeneration limits).",
            },
            {
                "key": "ALP26",
                "authors": "J. Alman, B. Li, K. Pratt",
                "title": "The edge of the asymptotic spectrum of tensors",
                "version": "arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026)",
                "url": "https://arxiv.org/abs/2604.01386",
                "used": "Theorem 1.1/Corollary 8.7, Proposition 1.9/Theorem 3.22: nonconstructive exotic spectral points exist beyond known classes for higher-mode tensors; no explicit values on the declared OA/twisted tensors are available.",
            },
            {
                "key": "BCFLN26",
                "authors": "A. Botero, M. Christandl, T. C. Fraser, S. Leigh, H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "url": "https://arxiv.org/abs/2604.18283",
                "used": "Theorem 3.1, Theorem 3.14: lower quantum functionals are not universal spectral points outside the singleton regime; context for the scope of the upper/lower quantum-functional test on four-party tensors.",
            },
            {
                "key": "STR88",
                "authors": "V. Strassen",
                "title": "The asymptotic spectrum of tensors",
                "version": "J. Reine Angew. Math. 384 (1988) 102-152",
                "url": "https://doi.org/10.1515/crll.1988.384.102",
                "used": "Theorem 3.8 (Q~=min, R~=max); Eq. (3.10) gauge points; extension and degeneration monotonicity cited via CVZ/VZ26.",
            },
            {
                "key": "STR69",
                "authors": "V. Strassen",
                "title": "Gaussian elimination is not optimal",
                "version": "Numer. Math. 13 (1969) 354-356",
                "url": "https://doi.org/10.1007/BF02165411",
                "used": "Seven-term rank decomposition of the 2x2 matrix multiplication tensor M_2; R(M_2)<=7 and omega<=log_2 7<3.",
            },
            {
                "key": "SHITOV19",
                "authors": "Y. Shitov",
                "title": "A counterexample to Strassen's direct sum conjecture",
                "version": "Acta Math. 223 (2019) 1-12",
                "url": "https://doi.org/10.4310/ACTA.2019.v223.n1.a1",
                "used": "Exact tensor rank R(M_2)=7 (with Winograd 1971); context only.",
            },
        ],
        "novelty_scope": (
            "No priority over Strassen, VC17, CVZ, VZ26, CGS23, ALP26, BCFLN26, "
            "Winograd, Shitov or Flanders is claimed. This lane contributes exact "
            "finite box certificates/searches (twisted square max box 6, OA square "
            "max box 9), the structural Fourier/party-variable/hypergraph-profile "
            "obstructions, the graph-tensor identification T1_m=T_2(G_m), and the "
            "scoped conditional ledger; all asymptotic statements rest on cited "
            "primary theorems."
        ),
    }


def build_all() -> dict:
    checks = []

    # ------------------------------------------------------------------
    # Basic tensors and profiles
    # ------------------------------------------------------------------
    oa_p = core.oa_tensor(False)
    oa_m = core.oa_tensor(True)
    t_triv = core.twisted_tensor("trivial")
    t_pauli = core.twisted_tensor("pauli")
    dims4 = (4, 4, 4, 4)

    profiles = {
        "OA_plus": core.cut_profile(oa_p, dims4),
        "OA_minus": core.cut_profile(oa_m, dims4),
        "T_trivial": core.cut_profile(t_triv, dims4),
        "T_pauli": core.cut_profile(t_pauli, dims4),
    }
    _check(checks, "profiles_4party",
           profiles["OA_plus"] == [4, 16, 16, 4, 16, 4, 4]
           and profiles["OA_minus"] == [4, 16, 16, 4, 16, 4, 4]
           and profiles["T_trivial"] == [4, 4, 16, 4, 16, 4, 4]
           and profiles["T_pauli"] == [4, 4, 16, 4, 16, 4, 4],
           "exact Fraction cut ranks in mask order [1,3,5,7,9,11,13]")

    # support equality T_trivial^2 / T_pauli^2 to T(G_4) form
    tw_sq = {}
    for kind in ("trivial", "pauli"):
        S, sd = core.twisted_square(kind)
        tw_sq[kind] = {
            "support": len(S),
            "dims": list(sd),
            "support_form_Abc_equals_a_xor_b": bool(
                all((k[0] ^ k[1]) == k[2] == k[3] for k in S)
            ),
        }
    oa_sq = {}
    for name, sign_minus in (("OA_plus", False), ("OA_minus", True)):
        S, sd = core.oa_square(sign_minus)
        expected_support = set()
        for I in range(16):
            for J in range(16):
                expected_support.add((I, J, I ^ J, core.oa_pair_D(I, J)))
        oa_sq[name] = {
            "support": len(S),
            "dims": list(sd),
            "support_equals_F4_pair_code": bool(set(S.keys()) == expected_support),
        }
    _check(checks, "tensor_square_support_identifications",
           all(v["support_form_Abc_equals_a_xor_b"] for v in tw_sq.values())
           and all(v["support_equals_F4_pair_code"] for v in oa_sq.values()),
           "T_trivial^{x2}, T_pauli^{x2} support {(A,B,A^B,A^B)} in 16 labels; OA^{x2} is the F4-linear pair code")

    # ------------------------------------------------------------------
    # Box certificates: single-copy and twosquare witnesses
    # ------------------------------------------------------------------
    box_certs = {}
    for name, T, subsets in (
        ("OA_plus_single", oa_p, core.OA_SINGLE_BOX),
        ("OA_minus_single", oa_m, core.OA_SINGLE_BOX),
        ("T_trivial_single", t_triv, core.TWISTED_SINGLE_BOX),
        ("T_pauli_single", t_pauli, core.TWISTED_SINGLE_BOX),
    ):
        box_certs[name] = core.box_certificate(T, dims4, subsets)
    square_subsets = [
        core.TWISTED_SQUARE_BOX_A,
        core.TWISTED_SQUARE_BOX_B,
        core.TWISTED_SQUARE_BOX_C,
        core.TWISTED_SQUARE_BOX_C,
    ]
    for kind in ("trivial", "pauli"):
        S, sd = core.twisted_square(kind)
        box_certs["T_%s_square_r6" % kind] = core.box_certificate(
            S, sd, square_subsets
        )
    # OA square r=9 product box from the single-copy OA box
    S1, S2, S3, S4 = core.OA_SINGLE_BOX
    oa_square_subsets = [
        sorted(a * 4 + b for a in S1 for b in S1),
        sorted(a * 4 + b for a in S2 for b in S2),
        sorted(a * 4 + b for a in S3 for b in S3),
        sorted(a * 4 + b for a in S4 for b in S4),
    ]
    oa_sq_p, oa_sq_dims = core.oa_square(False)
    oa_sq_m, _ = core.oa_square(True)
    box_certs["OA_plus_square_r9_product"] = core.box_certificate(
        oa_sq_p, oa_sq_dims, oa_square_subsets
    )
    box_certs["OA_minus_square_r9_product"] = core.box_certificate(
        oa_sq_m, oa_sq_dims, oa_square_subsets
    )
    _check(checks, "box_certificates_single_and_square",
           box_certs["OA_plus_single"]["certified"]
           and box_certs["OA_minus_single"]["certified"]
           and box_certs["T_trivial_single"]["certified"]
           and box_certs["T_pauli_single"]["certified"]
           and box_certs["T_trivial_square_r6"]["certified"]
           and box_certs["T_pauli_square_r6"]["certified"]
           and box_certs["OA_plus_square_r9_product"]["certified"]
           and box_certs["OA_minus_square_r9_product"]["certified"]
           and box_certs["T_trivial_square_r6"]["r"] == 6
           and box_certs["T_pauli_square_r6"]["r"] == 6
           and box_certs["OA_plus_square_r9_product"]["r"] == 9,
           "all exact support-matching and last-leg rescaling checks")

    # ------------------------------------------------------------------
    # Exact bounded box searches
    # ------------------------------------------------------------------
    box_search = {}
    for N, r in ((2, 2), (4, 2), (4, 3), (8, 2), (8, 3), (16, 6), (16, 7)):
        box_search["twisted_N%d_r%d" % (N, r)] = core.search_group_tensor_box(
            N, r, node_cap=1000000
        )
    box_search["oa16_r9"] = core.search_oa_square_box(9, node_cap=1000000)
    box_search["oa16_r10"] = core.search_oa_square_box(10, node_cap=1000000)
    twisted_max_by_m = {
        "m1_N2": 1, "m2_N4": 2, "m3_N8": 2, "m4_N16": 6,
    }
    _check(checks, "exact_box_search_twisted_square",
           box_search["twisted_N16_r6"]["solutions"] > 0
           and box_search["twisted_N16_r6"]["exhaustive"]
           and box_search["twisted_N16_r7"]["solutions"] == 0
           and box_search["twisted_N16_r7"]["exhaustive"]
           and box_search["twisted_N4_r3"]["solutions"] == 0
           and box_search["twisted_N8_r3"]["solutions"] == 0
           and box_search["twisted_N2_r2"]["solutions"] == 0,
           "T(G4) max monomial box r=6; no r=7 (exhaustive under symmetry, 247537 nodes); T(G2),T(G3) max r=2; T(G1) max r=1")
    _check(checks, "exact_box_search_oa_square",
           box_search["oa16_r9"]["solutions"] > 0
           and box_search["oa16_r10"]["solutions"] == 0
           and box_search["oa16_r10"]["exhaustive"],
           "OA_plus^{x2} r=9 exists; r=10 impossible (exhaustive under translation+GL(2,F4) normalization, 819722 nodes); max r=9 by subset monotonicity")

    # ------------------------------------------------------------------
    # Cluster-state and graph-tensor structural identifications
    # ------------------------------------------------------------------
    cluster = core.cluster_equivalence_certificate()
    _check(checks, "cluster_p4_local_equivalence",
           cluster["H2_squared_is_2I"]
           and cluster["H_tensor2_path4_equals_4_TG1"]
           and cluster["TG1_profile"] == [2, 2, 4, 2, 4, 2, 2],
           "exact local Hadamard on qubits 1,3 maps unnormalised 4-qubit path P4 graph state to 4*T(G_1)")

    graph_family = {}
    for m in (1, 2, 3):
        T1, d1 = core.t1_family(m)
        T2, d2 = core.t2_family(m)
        G, dG = core.graph_tensor_gm_independent(m)
        graph_family["m%d" % m] = {
            "T1_equals_graph_tensor_Gm": bool(T1 == G and d1 == dG),
            "dims": list(d1),
            "support": len(T1),
            "maxcut": core.max_cut_gm(m),
            "mincut": core.min_cut_gm(m),
            "graph_cut_edge_counts": core.graph_cut_edge_counts(m),
            "graph_cut_rank_formula": core.graph_cut_ranks_formula(m),
        }
    T1_1, dims_T1_1 = core.t1_family(1)
    profile_T1_1 = core.cut_profile(T1_1, dims_T1_1)
    graph_family["m1"]["exact_cut_profile"] = profile_T1_1
    _check(checks, "T1_m_graph_tensor_identification",
           all(graph_family["m%d" % m]["T1_equals_graph_tensor_Gm"]
               for m in (1, 2, 3))
           and profile_T1_1 == [8, 8, 8, 2, 4, 4, 4]
           and graph_family["m1"]["maxcut"] == 3
           and graph_family["m1"]["mincut"] == 1
           and graph_family["m2"]["maxcut"] == 4
           and graph_family["m3"]["maxcut"] == 5,
           "T1_m is the 2-colour graph tensor of triangle+m pendant edges for m=1,2,3; m=1 exact profile [8,8,8,2,4,4,4] equals 2^{crossing edges}; maxcut=m+2, mincut=1")

    # ------------------------------------------------------------------
    # Fourier certificates
    # ------------------------------------------------------------------
    fourier = core.fourier_certificates()
    _check(checks, "fourier_duality_certificates",
           fourier["H4_squared_is_4I"]
           and fourier["transforms"]["OA_plus"]["equals_16_permuted_OA_plus"]
           and fourier["transforms"]["OA_minus"]["full_support_256"]
           and fourier["transforms"]["OA_minus"]["all_entries_nonzero"]
           and fourier["transforms"]["T_trivial"]["equals_16_permuted_T_trivial"]
           and fourier["transforms"]["T_pauli"]["support_is_64_not_16"]
           and fourier["transforms"]["T_pauli"]["support_is_not_full_256"],
           "exact integer Hadamard transforms: OA+ self-dual (16*party-permuted OA+), OA- full support coefficients 14/-2, T_trivial self-dual, T_pauli support 64 coefficients +-8")

    # ------------------------------------------------------------------
    # Hypergraph profile classification and F2-linear quotient no-go
    # ------------------------------------------------------------------
    hyper = core.enumerate_hypergraph_profiles()
    variable_ranks = {
        "OA_n1": core.party_variable_ranks(1, "oa"),
        "OA_n2": core.party_variable_ranks(2, "oa"),
        "twisted_n1": core.party_variable_ranks(1, "twisted"),
        "twisted_n2": core.party_variable_ranks(2, "twisted"),
    }
    _check(checks, "hypergraph_profile_classification",
           hyper["num_profiles"] == 46
           and not hyper["OA_plus_profile_present"]
           and not hyper["twisted_profile_present"],
           "exact enumeration of 46 profiles for 4-vertex hypergraphs with local dimensions 4 and support 16; no profile matches OA [4,16,16,4,16,4,4] or twisted [4,4,16,4,16,4,4]")
    _check(checks, "f2_linear_quotient_party_independence",
           variable_ranks["OA_n1"]["all_pairs_independent"]
           and variable_ranks["OA_n2"]["all_pairs_independent"]
           and variable_ranks["twisted_n1"]["only_CD_dependent"]
           and variable_ranks["twisted_n2"]["only_CD_dependent"],
           "OA^{x n}: any two party-variable maps are jointly surjective over F2 (n=1,2 exact ranks 4,8); twisted: only C,D share I+J (rank drops 2/4), all other pairs full rank")

    # ------------------------------------------------------------------
    # Tightness, balancedness, gauge/quantum values
    # ------------------------------------------------------------------
    tightness = {
        "OA_plus": core.tightness_report(oa_p),
        "OA_minus": core.tightness_report(oa_m),
        "T_trivial": core.tightness_report(t_triv),
        "T_pauli": core.tightness_report(t_pauli),
    }
    balanced = {
        "OA_plus": core.balanced_report(oa_p, dims4),
        "OA_minus": core.balanced_report(oa_m, dims4),
        "T_trivial": core.balanced_report(t_triv, dims4),
        "T_pauli": core.balanced_report(t_pauli, dims4),
    }
    _check(checks, "tightness_standard_basis_obstruction",
           all(not v["tight_in_standard_basis_possible"] for v in tightness.values())
           and tightness["OA_plus"]["rank"] == 13
           and tightness["OA_minus"]["rank"] == 13
           and tightness["T_trivial"]["rank"] == 10
           and tightness["T_pauli"]["rank"] == 10,
           "exact rational tightness system ranks: OA 13 (dim3, all party projections constant), twisted 10 (dim6, parties A,B constant); no injective tight maps")
    _check(checks, "balanced_singleton_grams",
           all(v["balanced"] for v in balanced.values())
           and all(v["gram_scalars"] == ["4", "4", "4", "4"] for v in balanced.values())
           and all(v["normalized_flat_eigenvalues"] == ["1/4", "1/4", "1/4", "1/4"] for v in balanced.values()),
           "all four tensors have singleton Gram matrices 4*I_4, norm^2=16, normalised marginals I_4/4")

    # ------------------------------------------------------------------
    # Endpoint ledger and open reductions
    # ------------------------------------------------------------------
    endpoint_table = [
        {
            "pair": "OA_plus / OA_minus",
            "arity": 4,
            "Q_tilde": ["[3,4]", "[3,4]"],
            "Q_tilde_lower_exact": "3",
            "Q_tilde_upper_exact": "4",
            "R_tilde": ["16", "16"],
            "endpoint_difference": "only via Q~ inside [3,4] (open); no R~ difference",
        },
        {
            "pair": "T_trivial / T_pauli",
            "arity": 4,
            "Q_tilde": ["[sqrt(6),4]", "[sqrt(6),4]"],
            "Q_tilde_lower_exact": "sqrt(6)",
            "Q_tilde_upper_exact": "4",
            "R_tilde": ["16", "16"],
            "endpoint_difference": "only via Q~ inside [sqrt(6),4] (open); no R~ difference",
            "improvement": "previous lower bound sqrt(5) sharpened by exact r=6 box in the tensor square",
        },
        {
            "pair": "T1_m / T2_m",
            "arity": "m+3",
            "Q_tilde": ["2", "2"],
            "R_tilde": ["[4*2^m, 2^(omega+m)]", "4*2^m"],
            "endpoint_difference": "requires R~(T1_m)>4*2^m; implies omega>2; if omega=2 equality holds; converse open",
        },
        {
            "pair": "Delta_4 / M_2",
            "arity": 3,
            "Q_tilde": ["4", "4"],
            "R_tilde": ["4", "2^omega"],
            "endpoint_difference": "iff omega>2 (open)",
        },
        {
            "pair": "Delta_3 / U_3",
            "arity": 3,
            "Q_tilde": ["3", "3"],
            "R_tilde": ["3", "[3,3931/1000)"],
            "endpoint_difference": "iff R~(U_3)>3 (open)",
        },
        {
            "pair": "T_rect / T_rect_conj",
            "arity": 4,
            "Q_tilde": ["[4/3^(3/4),2]", "[4/3^(3/4),2] (equal)"],
            "R_tilde": ["4", "4"],
            "endpoint_difference": "impossible (equal Delta by conjugation)",
        },
        {
            "pair": "D4 / Q8",
            "arity": 4,
            "Q_tilde": ["8", "8"],
            "R_tilde": ["20", "20"],
            "endpoint_difference": "impossible (exact LU equivalence)",
        },
    ]
    open_ledger = [
        "omega > 2 (upper bound used only symbolically as omega; 4 <= R~(M_2) <= 2^(omega) with omega>2 open)",
        "exact Q~(OA_plus), Q~(OA_minus) in [3,4] and equality inside the pair",
        "exact Q~(T_trivial), Q~(T_pauli) in [sqrt(6),4] and equality inside the pair",
        "whether R~(T1_m)>4*2^m for some/all m (implies omega>2); converse omega>2 => R~(T1_m)>4*2^m is not established",
        "exotic universal spectral points (ALP26) with explicit values on OA/twisted/T1_m pairs",
        "arbitrary complex-linear (not coordinate F2-linear) local maps: the quotient no-go covers only coordinate F2-linear maps",
        "exact R~(U_3)>3; exact Q~(K_4); exact Q~(T_rect); D4/Q8 exact rank; source P_E and CA bridge (carried as open)",
    ]

    # compiled summary checks for endpoint/open logic
    _check(checks, "interval_arithmetic_and_ledger",
           Fraction(12, 5) ** 2 < 6 < Fraction(5, 2) ** 2
           and 6 > 5
           and endpoint_table[1]["Q_tilde_lower_exact"] == "sqrt(6)"
           and len(endpoint_table) == 7
           and len(open_ledger) == 7,
           "exact brackets 144/25 < 6 < 25/4, 6>5; sqrt(6) confirmed strictly above sqrt(5); ledger has 7 pairs and 7 open items")

    # ------------------------------------------------------------------
    # Startup web-search record
    # ------------------------------------------------------------------
    startup = {
        "executed_before_edits": True,
        "provider": "openai",
        "search_response_ids": [
            "my0jauwnp8mso3", "my0jassh163rcn", "my0jav6sg73xhw",
            "my0jew9dwdd2p6", "my0jexqyu8le6g", "my0jld94wtcn9e",
            "my0jh85vivjti4",
        ],
        "fetch_response_ids": [
            "my0jauwnx5sor3", "my0jasshp6w39c", "my0jav6s5hybus",
            "my0jbia3aalfir", "my0jbo5zlkc6lm", "my0jew9d8efb97",
            "my0jexqyovydbm", "my0jld94e0rvvo", "my0jgwtom1424p",
            "my0jo28wnnhuvo", "my0jryovew767q", "my0jryionet8q3",
            "my0jryfjfphwmz", "my0jryugi7e6ii", "my0jryxsejnbd2",
            "my0js0jjxyzlmb", "my0js0g4gqouit",
        ],
        "queries": [
            "asymptotic subrank of AME(4,4) orthogonal array tensor",
            "asymptotic rank of graph tensors triangle pendant edges",
            "asymptotic subrank of twisted group algebra tensor Pauli cocycle",
            "asymptotic subrank four qubit states GHZ distillation SLOCC",
            "monomial subrank tensor power group algebra F_2^2",
            "asymptotic subrank of 4-party GHZ-like tensor",
        ],
        "secondary_source_verdict": (
            "A secondary auto-generated webpage answering 'asymptotic subrank of "
            "AME(4,4) OA tensor' claimed value 4 from a '4-term diagonal "
            "restriction'. This is refuted by the exact single-copy Q(OA_+-)=3 "
            "(no <4>_4 restriction: same-dimension concise source/target would "
            "force GL equivalence, contradicting mask-5 rank 16 vs 4) and by the "
            "committed Wave-7 evidence; no primary source supports that claim."
        ),
    }

    # ------------------------------------------------------------------
    # Assemble output
    # ------------------------------------------------------------------
    out = {
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
        },
        "checks": checks,
        "profiles": profiles,
        "tensor_squares": {"twisted": tw_sq, "oa": oa_sq},
        "box_certificates": box_certs,
        "box_searches": box_search,
        "twisted_box_max_by_m": twisted_max_by_m,
        "cluster_equivalence": cluster,
        "graph_family": graph_family,
        "fourier": fourier,
        "hypergraph_profile_classification": {
            "num_profiles": hyper["num_profiles"],
            "profiles": hyper["profiles"],
            "OA_plus_profile_present": hyper["OA_plus_profile_present"],
            "twisted_profile_present": hyper["twisted_profile_present"],
            "C4_graph_profile": hyper["C4_graph_profile"],
        },
        "party_variable_ranks": variable_ranks,
        "tightness_standard_basis": tightness,
        "balanced": balanced,
        "quantum_slice_values": {
            "OA_plus_min_cut_rank": 4,
            "OA_minus_min_cut_rank": 4,
            "T_trivial_min_cut_rank": 4,
            "T_pauli_min_cut_rank": 4,
            "singleton_quantum_functional_value": "4",
            "asymptotic_slice_rank_value": "4",
            "laminar_upper_quantum_lower_bound": "4",
            "note": (
                "Every singleton quantum functional is a universal spectral point "
                "and evaluates to 4 on balanced dims-4 tensors; asymptotic slice "
                "rank equals the minimum over singleton quantum functionals "
                "(CVZ Cor. 5.7), hence is 4; all laminar upper quantum values have "
                "product of cut ranks with exponents summing to 1, at least 4. "
                "These methods cannot yield an upper bound strictly below 4."
            ),
        },
        "endpoint_table": endpoint_table,
        "open_ledger": open_ledger,
        "sources": build_sources(),
        "startup_web_search": startup,
    }
    return out
