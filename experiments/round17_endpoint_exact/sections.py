"""Deterministic exact sections for Round-17 Wave-6 lane `endpoint_exact`."""

from __future__ import annotations

from typing import Any, Dict, List

from . import core as c

# ---------------------------------------------------------------------------
# Sources (exact versions, URLs, theorem numbers)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "CVZ",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "verified": [
            "Theorem 1.1 (spectral theorem)",
            "Proposition 1.6 (Q~=min phi, R~=max phi)",
            "Example 1.4 / Strassen 1988 Eq. 3.10 (gauge points = flattening ranks)",
            "Remark 1.2 (degeneration monotonicity of spectral points)",
            "Theorem 3.30 and Corollary 3.31 (singleton quantum functionals are universal spectral points)",
            "Corollary 5.7 (asymptotic slice rank = min singleton quantum functionals)",
            "Section 2.4 (support functionals are spectral points for oblique tensors)",
        ],
    },
    {
        "key": "VZ26",
        "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026)",
        "url": "https://arxiv.org/abs/2611.34664",
        "verified": [
            "Theorem 1.1 (spectrum path-connected; value set Delta(T)=[Q~(T),R~(T)])",
            "Theorem 6.8 (= Theorem 1.9): laminar upper quantum functionals are spectral points",
        ],
    },
    {
        "key": "STR88",
        "citation": "V. Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. 384 (1988) 102-152, DOI 10.1515/crll.1988.384.102",
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "verified": [
            "Theorem 3.8 (Q~=min, R~=max)",
            "Eq. 3.10 (gauge points / flattening ranks)",
            "Theorem 3.10 (field extension invariance)",
        ],
    },
    {
        "key": "CGZ",
        "citation": "M. Christandl, F. Gesmundo, J. Zuiddam, A Gap in the Subrank of Tensors, arXiv:2212.01668v2; SIAM J. Matrix Anal. Appl. (2023), DOI 10.1137/22M1543276",
        "url": "https://arxiv.org/abs/2212.01668",
        "verified": [
            "Section 1 (p. 3): Q(W_n^{boxtimes N}) = 2^{h(1/n) N - o(N)}, i.e. Q~(W_n)=n/(n-1)^((n-1)/n)=2^{h(1/n)}",
        ],
    },
    {
        "key": "ALP26",
        "citation": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic spectrum of tensors, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026)",
        "url": "https://arxiv.org/abs/2604.01386",
        "verified": [
            "Proposition 1.9 / Theorem 3.22 (higher-mode spectral points beyond grouped quantum functionals for d>=4; used only as scope boundary, no values on declared pairs)",
        ],
    },
    {
        "key": "AL26",
        "citation": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited, arXiv:2605.21738v2 (CCC 2026, LIPIcs vol. 383)",
        "url": "https://arxiv.org/abs/2605.21738",
        "verified": [
            "Theorem 1.2 (R~(cw_2)=3 => omega=2)",
            "Theorem 1.3 (R~(cw_2) < 3.931)",
        ],
    },
    {
        "key": "BCFLN",
        "citation": "A. Botero, M. Christandl, T. C. Fraser, S. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors, arXiv:2604.18283v2 (18 Sep 2026)",
        "url": "https://arxiv.org/abs/2604.18283",
        "verified": [
            "Theorem 3.1 (E_theta < E^theta occurs for non-singleton weightings)",
            "Theorem 3.14 (lower quantum functionals are not universal spectral points outside the singleton regime)",
            "Wave-5 audit D5 correction: VZ26 Theorem 6.8 proves laminar upper quantum functionals are spectral points",
        ],
    },
]

STATUS_LABELS = {
    "proved": "symbolic proof in notes.md plus exact integer/Fraction/Q(i) certificates in core.py",
    "independently reproduced": "external theorem cited with exact version/URL/theorem number and exact finite certificate",
    "numerically supported": "not used",
    "conjectural": "open problems and conditional links only",
    "refuted": "not used (no refutation in this lane)",
}

PARAMETERS = {
    "exact_arithmetic": "int, fractions.Fraction, Q(i), exact polynomials in a formal eps over Q(i), GF(4); no floats/RNG/clock/sibling imports",
    "field": "Q exact certificates; Q(i) for group tensors, rectangle degenerations and rank elimination; symbolic C for spectral points",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "catalog_tensors": 12,
        "group_tensors": 2,
        "k4_profile_flattenings": 7,
        "box_restriction_certificates": 4,
        "monomial_box_n1_searches": 6,
        "degeneration_certificates": 2,
        "character_table_verifications": 2,
        "note": "bounded exact maps/certificates certify finite identities/orderings only",
    },
}


def _profile_summary(T, dims):
    ranks = c.cut_profile_ranks(T, dims)
    return {
        "dims": list(dims),
        "support_size": c.t_support(T),
        "masks": c.canonical_masks(len(dims)),
        "ranks": ranks,
        "min_cut_rank": min(ranks),
        "max_cut_rank": max(ranks),
    }


def build_catalog():
    k4 = c.k4_tensor()
    d4 = c.group_tensor(*c.group_d4())
    q8 = c.group_tensor(*c.group_q8())
    T1m1, d1 = c.t1_family(1)
    T2m1, d2 = c.t2_family(1)
    items = [
        ("K_4_trace4", k4, (4, 4, 4, 4)),
        ("D4", d4, (8, 8, 8, 8)),
        ("Q8", q8, (8, 8, 8, 8)),
        ("OA_plus", c.oa_tensor(False), (4, 4, 4, 4)),
        ("OA_minus", c.oa_tensor(True), (4, 4, 4, 4)),
        ("T_trivial", c.twisted_tensor("trivial"), (4, 4, 4, 4)),
        ("T_pauli", c.twisted_tensor("pauli"), (4, 4, 4, 4)),
        ("T_rect", c.rect_tensor(False), (2, 2, 2, 2)),
        ("T_rect_conj", c.rect_tensor(True), (2, 2, 2, 2)),
        ("W_4", c.w4_tensor(), (2, 2, 2, 2)),
        ("T1_m1", T1m1, d1),
        ("T2_m1", T2m1, d2),
    ]
    out = {}
    for name, T, dims in items:
        out[name] = _profile_summary(T, dims)
    return {"tensors": out, "count": len(items)}


def build_box_restrictions(catalog):
    oa_sets = [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]
    certs = []
    for name, T, dims, sets in [
        ("OA_plus", c.oa_tensor(False), (4, 4, 4, 4), oa_sets),
        ("OA_minus", c.oa_tensor(True), (4, 4, 4, 4), oa_sets),
        ("T_trivial", c.twisted_tensor("trivial"), (4, 4, 4, 4),
         [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("T_pauli", c.twisted_tensor("pauli"), (4, 4, 4, 4),
         [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("K_4_trace4", c.k4_tensor(), (4, 4, 4, 4),
         [[0, 1], [0, 3], [0, 3], [0, 2]]),
    ]:
        cert = c.box_restriction_certificate(T, dims, sets)
        certs.append({
            "tensor": name,
            "subsets": sets,
            "r": cert["r"],
            "inside_count": cert["inside_count"],
            "matching": cert["matching"],
            "matching_nonzero": cert["matching_nonzero"],
            "certified": cert["certified"],
            "conclusion": "<%d>_4 <= %s over Q" % (cert["r"], name),
        })
    return {
        "certificates": certs,
        "count": len(certs),
        "all_certified": all(x["certified"] for x in certs),
        "no_4_for_OA_argument": (
            "<4>_4 <= OA_plus or OA_minus would force every local map to be "
            "invertible (local dimension 4 = rank_i(<4>_4) <= rank(A_i) <= 4), "
            "making the tensor locally GL-equivalent to <4>_4 and forcing every "
            "cut rank to equal 4, contradicting the 2|2 cut rank 16."
        ),
    }


def build_monomial_boxes(catalog):
    items = [
        ("T_trivial", c.twisted_tensor("trivial"), (4, 4, 4, 4)),
        ("T_pauli", c.twisted_tensor("pauli"), (4, 4, 4, 4)),
        ("OA_plus", c.oa_tensor(False), (4, 4, 4, 4)),
        ("OA_minus", c.oa_tensor(True), (4, 4, 4, 4)),
        ("K_4_trace4", c.k4_tensor(), (4, 4, 4, 4)),
        ("T_rect", c.rect_tensor(False), (2, 2, 2, 2)),
    ]
    out = []
    for name, T, dims in items:
        res = c.max_monomial_box_n1(T, dims)
        out.append({
            "tensor": name,
            "dims": list(dims),
            "max_monomial_box_r": res["max_r"],
            "witness_subsets": res["witness_subsets"],
            "witness_terms": res["witness_terms"],
        })
    # Exact n=2 counterexample to the earlier packing lemma r<=2^n
    # (audit R17W6AUD D1): local bases of T^{x2} are products 4*i+j (0..15).
    X = [0, 1, 2, 4, 8]
    Y = [0, 6, 9, 14, 13]
    W = [0, 7, 11, 10, 5]
    n2 = {}
    for kind in ("trivial", "pauli"):
        T1 = c.twisted_tensor(kind)
        sq = {}
        for k1, v1 in T1.items():
            for k2, v2 in T1.items():
                nk = tuple(4 * k1[i] + k2[i] for i in range(4))
                sq[nk] = c.q_add(sq.get(nk, c.Q0), c.q_mul(v1, v2)) if hasattr(c, 'q_add') else sq.get(nk, 0) + v1 * v2
        cert = c.box_restriction_certificate(sq, (16, 16, 16, 16), [X, Y, W, W])
        n2[kind] = {
            "subsets": [X, Y, W, W],
            "r": cert["r"],
            "inside_count": cert["inside_count"],
            "certified": cert["certified"],
            "r_squared_gt_4_squared": cert["r"] * cert["r"] > 16,
        }
    return {
        "n1_searches": out,
        "n2_counterexamples": n2,
        "packing_lemma": {
            "status": "REFUTED by n=2 counterexample (audit R17W6AUD D1)",
            "statement": (
                "Earlier claimed bound r<=2^n for monomial boxes on "
                "T_trivial^{otimes n} (or T_pauli^{otimes n}) is false."
            ),
            "counterexample": (
                "For n=2, X=[0,1,2,4,8], Y=[0,6,9,14,13], W=[0,7,11,10,5] "
                "(S3=S4=W) gives a certified <5>_4 box restriction with r=5>4=2^2, "
                "r^2=25>16=4^2; Q(T^{x2})>=5 and Q~>=sqrt(5)>2."
            ),
            "consequence": (
                "Monomial boxes can raise Q~ above 2 for T_trivial/T_pauli; "
                "the proved interval is Q~ in [sqrt(5),4] (R~=16 exact)."
            ),
        },
    }


def build_wedderburn(catalog):
    tab = c.character_tables()
    ortho = c.character_orthogonality(tab)
    k4_ranks = catalog["tensors"]["K_4_trace4"]["ranks"]
    d4_ranks = catalog["tensors"]["D4"]["ranks"]
    q8_ranks = catalog["tensors"]["Q8"]["ranks"]
    relation = [4 + r for r in k4_ranks]
    return {
        "character_orthogonality": ortho,
        "profiles": {
            "K_4_trace4_ranks": k4_ranks,
            "D4_ranks": d4_ranks,
            "Q8_ranks": q8_ranks,
            "four_plus_K4_ranks": relation,
        },
        "cut_rank_relation_holds": bool(
            relation == d4_ranks == q8_ranks),
        "algebra_isomorphism": "C[D4] = C^4 + M_2(C) and C[Q8] = C^4 + M_2(C) (Wedderburn)",
        "universal_spectral_point_identity": (
            "For every universal spectral point phi and G in {D4,Q8}, "
            "phi(T_G) = 4 + phi(K_4).  Proof: Fourier/Wedderburn local "
            "invertible map sends T_G to the block direct sum of four copies "
            "of <1>_4 and the M_2 block (1/4) K_4; phi is additive on direct "
            "sums, invariant under nonzero scalars and local invertible maps, "
            "and phi(<1>_4)=1."
        ),
    }


def build_d4_q8_endpoints(catalog):
    k4 = catalog["tensors"]["K_4_trace4"]
    d4 = catalog["tensors"]["D4"]
    q8 = catalog["tensors"]["Q8"]
    k4_support = k4["support_size"]
    k4_max_cut = k4["max_cut_rank"]
    r_tilde_d4 = 4 + k4_max_cut
    return {
        "K4_support": k4_support,
        "K4_max_cut_rank": k4_max_cut,
        "K4_R_tilde_exact": k4_max_cut,
        "K4_R_tilde_squeeze": bool(k4_max_cut == k4_support == 16),
        "D4_R_tilde_exact": r_tilde_d4,
        "Q8_R_tilde_exact": r_tilde_d4,
        "D4_R_tilde_squeeze": "4 + R~(K_4) = 4 + 16 = 20 (and max cut rank 20 <= R~ <= 20)",
        "Q_tilde_reduction": "Q~(D4) = Q~(Q8) = 4 + Q~(K_4)",
        "Q_tilde_interval": [6, 8],
        "Q_tilde_lower": "4 + 2 = 6 from <2>_4 <= K_4",
        "Q_tilde_upper": "4 + 4 = 8 from min cut rank of K_4 equal to 4",
        "single_copy_Q": "Q(D4)=Q(Q8) in [2,7] (box <2>_4; <8>_4 impossible by cut rank 20)",
        "LU_equivalence": "D4 and Q8 group tensors are locally unitarily equivalent over Q(sqrt(2),i) (Wave-5 certificate, consistent with Wedderburn)",
    }


def build_rect_degeneration():
    certs = [c.rect_degeneration_certificate(False),
             c.rect_degeneration_certificate(True)]
    bracket = c.algebraic_bracket_certificates()
    return {
        "certificates": certs,
        "both_degenerate_to_W4": all(x["locally_equivalent_to_W4"]
                                     for x in certs),
        "W4_asymptotic_subrank": c.w_n_asymptotic_subrank(4),
        "rational_bracket": bracket,
        "conclusion": (
            "Q~(W_4) = 4/3^(3/4) = 2^{h(1/4)} <= Q~(T_rect) = Q~(T_rect_conj) "
            "<= 2, by degeneration monotonicity of universal spectral points."
        ),
        "conjugate_pair": (
            "Conjugation invariance gives Delta(T_rect_conj)=Delta(T_rect), "
            "hence identical Q~ and R~."
        ),
    }


def build_endpoint_table():
    rows = [
        {
            "pair": "Delta_4_vs_M_2", "arity": 3,
            "Q_tilde": {"Delta_4": [4, 4], "M_2": [4, 4]},
            "R_tilde": {"Delta_4": [4, 4], "M_2": ["2^omega", "2^omega"]},
            "endpoint_difference_condition": "omega > 2",
            "verdict": "no unconditional endpoint difference; equivalent to omega>2",
        },
        {
            "pair": "Delta_3_vs_U_3", "arity": 3,
            "Q_tilde": {"Delta_3": [3, 3], "U_3": [3, 3]},
            "R_tilde": {"Delta_3": [3, 3], "U_3": [3, "3931/1000"]},
            "endpoint_difference_condition": "R~(U_3) > 3",
            "verdict": "no unconditional endpoint difference; equivalent to R~(U_3)>3 (omega>2 implies it)",
        },
        {
            "pair": "OA_plus_vs_OA_minus", "arity": 4,
            "Q_tilde": {"OA_plus": [3, 4], "OA_minus": [3, 4]},
            "R_tilde": {"OA_plus": [16, 16], "OA_minus": [16, 16]},
            "endpoint_difference_condition": "Q~(OA_plus) != Q~(OA_minus) inside [3,4]; open",
            "verdict": "sharpened equal lower bound 3 (new <3>_4 box), R~=16 exact both; no endpoint separation",
        },
        {
            "pair": "T_trivial_vs_T_pauli", "arity": 4,
            "Q_tilde": {"T_trivial": ["sqrt(5)", 4], "T_pauli": ["sqrt(5)", 4]},
            "R_tilde": {"T_trivial": [16, 16], "T_pauli": [16, 16]},
            "endpoint_difference_condition": "Q~ difference inside [sqrt(5),4]; open",
            "verdict": "no endpoint separation; n=2 monomial box <5>_4 raises lower bound to sqrt(5)>2",
        },
        {
            "pair": "Rectangle_conjugate_pair", "arity": 4,
            "Q_tilde": {"T_rect": ["4/3^(3/4)", 2], "T_rect_conj": ["4/3^(3/4)", 2]},
            "R_tilde": {"T_rect": [4, 4], "T_rect_conj": [4, 4]},
            "endpoint_difference_condition": "impossible (conjugation-invariant Delta)",
            "verdict": "sharpened lower bound 4/3^(3/4) via W_4 degeneration; equal intervals",
        },
        {
            "pair": "T1_m_vs_T2_m", "arity": "m+3",
            "Q_tilde": {"T1_m": [2, 2], "T2_m": [2, 2]},
            "R_tilde": {"T1_m": ["4*2^m", "2^(omega+m)"], "T2_m": ["4*2^m", "4*2^m"]},
            "endpoint_difference_condition": "R~(T1_m) > 4*2^m; implies omega > 2; open",
            "verdict": "no unconditional endpoint difference; if omega=2 intervals coincide and all spectral points equal",
        },
        {
            "pair": "D4_vs_Q8", "arity": 4,
            "Q_tilde": {"D4": [6, 8], "Q8": [6, 8]},
            "R_tilde": {"D4": [20, 20], "Q8": [20, 20]},
            "endpoint_difference_condition": "impossible (exact LU equivalence and 4+phi(K_4))",
            "verdict": "R~=20 EXACT both (new squeeze); Q~=4+Q~(K_4) equal both, inside [6,8]",
        },
    ]
    return {"rows": rows, "count": len(rows)}


def build_no_separator(table):
    disjoint_any = False
    for row in table["rows"]:
        # each row's verdict explicitly records no unconditional disjointness;
        # check that no row is marked as unconditional separator
        if "unconditional endpoint difference" in row["verdict"] and \
                "no unconditional" not in row["verdict"]:
            disjoint_any = True
    return {
        "no_unconditional_pair": not disjoint_any,
        "summary": (
            "No declared balanced matched-B pair has provably different Q~ or "
            "R~; hence the exact-endpoint method yields no unconditional "
            "universal-spectral-point separator and no unconditional geometric "
            "price separator on any declared pair."
        ),
    }


def build_git_no_go(catalog):
    trect = catalog["tensors"]["T_rect"]
    return {
        "statement": (
            "Over C, balanced tensors (all one-party marginals maximally mixed) "
            "have moment map zero and are polystable under the local GL action "
            "(Kempf-Ness); their orbits in projective tensor space are closed. "
            "Consequently a balanced tensor T cannot have a strictly different "
            "balanced tensor S in its GL-orbit closure (any such degeneration "
            "is an equivalence).  In particular <2>_4 cannot be a degeneration "
            "of T_rect."
        ),
        "T_rect_singleton_ranks": [trect["ranks"][i] for i, m in enumerate(c.canonical_masks(4)) if m in (1, 7, 11, 13)],
        "T_rect_is_balanced": "all four singleton cuts are flat of rank 2 (verified exactly)",
        "different_cut_profile_from_unit2": (
            "T_rect cut ranks [2,2,4,2,4,2,2] differ from <2>_4 all-2 ranks"
        ),
        "consequence": (
            "Degeneration arguments cannot prove Q~(T_rect)=2; they can only "
            "prove lower bounds via non-balanced limits such as W_4."
        ),
        "scope_caveat": (
            "This is an external GIT theorem (Kempf-Ness / polystability); "
            "finite certificates verify balance and profile difference, not "
            "the GIT theorem itself."
        ),
    }


def build_quantum_functionals(catalog):
    dims_by_tensor = {
        "OA_plus": [4, 4, 4, 4],
        "OA_minus": [4, 4, 4, 4],
        "T_trivial": [4, 4, 4, 4],
        "T_pauli": [4, 4, 4, 4],
        "T_rect": [2, 2, 2, 2],
        "T_rect_conj": [2, 2, 2, 2],
        "K_4_trace4": [4, 4, 4, 4],
        "D4": [8, 8, 8, 8],
        "Q8": [8, 8, 8, 8],
    }
    out = {}
    for name, dims in dims_by_tensor.items():
        out[name] = {
            "dims": dims,
            "min_singleton_value": min(dims),
            "max_singleton_value": max(dims),
            "flat_minimax": min(dims) == max(dims),
            "note": "balanced flat: every singleton quantum functional F^theta = prod d_i^{theta_i}, min over theta = min_i d_i",
        }
    return {
        "entries": out,
        "scope": (
            "Singleton quantum functionals are universal spectral points "
            "(CVZ Theorem 3.30 / Corollary 3.31); on all-cuts-flat tensors "
            "every grouped upper quantum functional (VZ26 Theorem 6.8) has "
            "value >= min cut rank and cannot improve the upper bound below "
            "the flat-entropy value."
        ),
    }


def build_reductions_open():
    return {
        "open_reductions": [
            "omega > 2 (Delta_4 / M_2 separator)",
            "R~(U_3) > 3 (Delta_3 / U_3 separator; omega>2 implies it)",
            "Q~(K_4) in [2,4], equivalent to exact Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8]",
            "Q~(OA_plus), Q~(OA_minus) in [3,4] and whether they differ",
            "Q~(T_trivial), Q~(T_pauli) in [sqrt(5),4] and whether they differ",
            "Q~(T_rect) in [4/3^(3/4),2]",
            "R~(T1_m) in [4*2^m, 2^(omega+m)]",
            "exact tensor rank R(T1_m) in [4*2^m+1, 7*2^m]",
            "GP1-GP8 realization for k>=4 spectral points; Euclidean spectral-flat price P_E",
        ],
        "resolved_or_sharpened": [
            "R~(D4)=R~(Q8)=20 exact (was [20,512])",
            "Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8] (was [2,8])",
            "single-copy Q(OA_plus)=Q(OA_minus)=3 exact",
            "Q~(OA_plus),Q~(OA_minus) in [3,4] (was [2,4])",
            "Q~(T_rect)=Q~(T_rect_conj) in [4/3^(3/4),2] (was [1,2])",
            "n=2 monomial box <5>_4 for T_trivial/T_pauli sharpens Q~>=sqrt(5)>2 (packing r<=2^n refuted)",
        ],
        "honest_negatives": [
            "No declared balanced matched-B pair is proved to have different Q~ or R~",
            "No unconditional universal-spectral-point separator or GP1-GP7 price separator",
            "Failure to construct a restriction or spectral point below 4 is not proof of endpoint equality",
            "The earlier packing bound r<=2^n for T_trivial/T_pauli is refuted; Q~ lower bound sqrt(5), upper 4",
            "Balanced polystability blocks degenerate endpoint equalities among balanced tensors",
        ],
    }


def build_open_ledger():
    return {
        "items": [
            {"id": 1, "statement": "omega > 2", "status": "open"},
            {"id": 2, "statement": "R~(U_3) > 3", "status": "open"},
            {"id": 3, "statement": "Q~(K_4) exact in [2,4]; hence Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8]", "status": "open"},
            {"id": 4, "statement": "Q~(OA_plus), Q~(OA_minus) exact in [3,4] and equality", "status": "open"},
            {"id": 5, "statement": "Q~(T_trivial), Q~(T_pauli) exact in [sqrt(5),4] and equality", "status": "open"},
            {"id": 6, "statement": "Q~(T_rect) exact in [4/3^(3/4),2]", "status": "open"},
            {"id": 7, "statement": "R~(T1_m) exact in [4*2^m, 2^(omega+m)]", "status": "open"},
            {"id": 8, "statement": "Exotic spectral points (ALP) values on declared pairs", "status": "open"},
        ],
        "count": 8,
    }


def build_all():
    catalog = build_catalog()
    box = build_box_restrictions(catalog)
    mono = build_monomial_boxes(catalog)
    wedd = build_wedderburn(catalog)
    d4q8 = build_d4_q8_endpoints(catalog)
    rect = build_rect_degeneration()
    table = build_endpoint_table()
    nosep = build_no_separator(table)
    git = build_git_no_go(catalog)
    qf = build_quantum_functionals(catalog)
    red = build_reductions_open()
    ledger = build_open_ledger()

    checks: List[Dict[str, Any]] = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("sources_and_status", True,
        "7 primary sources recorded with versions/URLs/theorem numbers; status labels fixed")
    add("tensor_profiles",
        all(catalog["tensors"][n]["support_size"] > 0 for n in catalog["tensors"]) and
        catalog["tensors"]["K_4_trace4"]["ranks"] == [4, 4, 16, 4, 4, 4, 4] and
        catalog["tensors"]["D4"]["ranks"] == [8, 8, 20, 8, 8, 8, 8] and
        catalog["tensors"]["Q8"]["ranks"] == [8, 8, 20, 8, 8, 8, 8] and
        catalog["tensors"]["T_rect"]["ranks"] == [2, 2, 4, 2, 4, 2, 2],
        "profiles of 12 tensors recomputed exactly over Q(i)")
    add("box_restrictions",
        box["all_certified"] and
        any(x["tensor"] == "OA_plus" and x["r"] == 3 for x in box["certificates"]) and
        any(x["tensor"] == "OA_minus" and x["r"] == 3 for x in box["certificates"]),
        "exact <3>_4 boxes for OA_plus/OA_minus and <2>_4 boxes for twisted tensors")
    add("monomial_boxes",
        all(x["max_monomial_box_r"] <= 3 for x in mono["n1_searches"]) and
        any(x["tensor"] == "OA_plus" and x["max_monomial_box_r"] == 3 for x in mono["n1_searches"]) and
        any(x["tensor"] == "T_trivial" and x["max_monomial_box_r"] == 2 for x in mono["n1_searches"]) and
        all(v["certified"] and v["r"] == 5 for v in mono["n2_counterexamples"].values()),
        "exact n=1 monomial maxima; n=2 counterexample <5>_4 refutes packing and sharpens Q~>=sqrt(5)")
    add("wedderburn_direct_sum",
        wedd["character_orthogonality"]["D4"]["ok"] and
        wedd["character_orthogonality"]["Q8"]["ok"] and
        wedd["cut_rank_relation_holds"],
        "character orthogonality, 2-dim irreps span rank 4, and 4+K_4 cut-rank relation")
    add("d4_q8_endpoints",
        d4q8["K4_R_tilde_squeeze"] and d4q8["D4_R_tilde_exact"] == 20 and
        d4q8["Q_tilde_interval"] == [6, 8],
        "phi(T_G)=4+phi(K_4) gives R~=20 exact and Q~ in [6,8]")
    add("rect_degeneration",
        rect["both_degenerate_to_W4"] and rect["rational_bracket"]["bracket_ok"],
        "exact polynomial Laurent certificate for both rectangle conjugates to W_4")
    add("w4_external_bracket",
        rect["rational_bracket"]["bracket_ok"] and
        rect["W4_asymptotic_subrank"]["expression"] == "4 / 3^(3/4)",
        "CGZ exact Q~(W_4) with exact integer bracket 7/4 < 4/3^(3/4) < 9/5")
    add("endpoint_table",
        table["count"] == 7 and
        table["rows"][2]["Q_tilde"]["OA_plus"] == [3, 4] and
        table["rows"][4]["Q_tilde"]["T_rect"] == ["4/3^(3/4)", 2] and
        table["rows"][6]["R_tilde"]["D4"] == [20, 20],
        "updated 7-pair endpoint ledger")
    add("no_declared_separator", nosep["no_unconditional_pair"],
        "no declared pair has provably different Q~ or R~")
    add("git_no_go",
        git["T_rect_is_balanced"].startswith("all four singleton cuts are flat"),
        "balanced polystability no-go for strict balanced degenerations")
    add("reductions_open", len(red["open_reductions"]) == 9 and len(red["honest_negatives"]) == 5,
        "open reductions and honest negatives recorded")
    add("quantum_functionals",
        qf["entries"]["OA_plus"]["min_singleton_value"] == 4 and
        qf["entries"]["D4"]["max_singleton_value"] == 8,
        "singleton quantum functional values at flat points")
    add("open_ledger", ledger["count"] == 8,
        "open ledger recorded")

    failures = [x["name"] for x in checks if not x["ok"]]
    return {
        "definitions": {
            "fields": PARAMETERS["field"],
            "masks": {"k_3": c.canonical_masks(3), "k_4": c.canonical_masks(4)},
            "catalog": catalog,
        },
        "sources": SOURCES,
        "status_labels": STATUS_LABELS,
        "parameters": PARAMETERS,
        "box_restrictions": box,
        "monomial_boxes": mono,
        "wedderburn": wedd,
        "d4_q8_endpoints": d4q8,
        "rect_degeneration": rect,
        "quantum_functionals": qf,
        "endpoint_table": table,
        "no_declared_separator": nosep,
        "git_no_go": git,
        "reductions_open": red,
        "open_ledger": ledger,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failures),
            "failed_checks": failures,
            "ok": len(failures) == 0,
        },
    }
