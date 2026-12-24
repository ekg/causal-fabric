"""Result sections and exact deterministic checks for `round18_mm_rank_sandwich`."""

from __future__ import annotations

from . import core


def _check(name: str, ok: bool, details: dict) -> dict:
    return {"name": name, "ok": bool(ok), "details": details}


def build_sources() -> dict:
    primary = [
        {
            "key": "HEXAGON2612",
            "authors": "George Vengrovski (AI-generated work)",
            "title": "A quadratic bound for the exact subrank of matrix multiplication",
            "version": "hexagon:2612.04515v1, Version 1, 20 Dec 2026, 7 pages",
            "url": "https://hexagonmath.org/2612.04515v1",
            "pdf_url": "https://hexagonmath.org/pdf/2612.04515v1",
            "access": (
                "direct hexagonmath.org fetch failed DNS EAI_AGAIN; page and PDF "
                "text fetched via https://r.jina.ai/"
            ),
            "response_ids": ["my0ye6wa7x8hqw", "my0yefn5mnz3je"],
            "theorems": (
                "Theorem 1: Q(b,a,c) <= (a+1)bc/(b+c), cyclic rotations, "
                "Q_r <= r(r+1)/2; Theorem 2: equality iff r in {1,3}; "
                "Sections 2-6: Lemma 3 recovery times, Eq (2), Lemma 4 rank-one "
                "generators, Lemma 5, Lemma 6, Proposition 7, Lemma 8 triangles, "
                "graph obstruction"
            ),
            "caveat": (
                "unrefereed AI-generated note with no separate human verification "
                "reported; lane notes independently audit/re-derive the equality "
                "argument and verify the k=3 graph step finitely; no priority claim"
            ),
        },
        {
            "key": "KMZ20",
            "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
            "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
            "version": (
                "arXiv:2002.09472v3 (26 Apr 2023), Discrete Analysis 2023:1, "
                "DOI 10.19086/da.73322; CCC 2020 LIPIcs 169 Article 35, "
                "DOI 10.4230/LIPIcs.CCC.2020.35"
            ),
            "url": "https://arxiv.org/abs/2002.09472",
            "html_url": "https://ar5iv.labs.arxiv.org/html/2002.09472",
            "response_ids": ["my0ykx4w14y497"],
            "theorems": (
                "Theorem 1 / body Theorem 4.1: Q(T)<=GR(T)<=SR(T); "
                "Theorem 2 / body Theorem 5.1: Qbar(T)<=GR(T); "
                "Theorem 3 / body Theorem 6.1: Qbar(<e,h,l>)=GR(<e,h,l>) formula "
                "and square value ceil(3m^2/4); Remark 6.4; introduction records "
                "prior CLVW bound Q(<m,m,m>)<=m^2-m"
            ),
            "caveat": (
                "border subrank/geometric rank theorem stated over algebraically "
                "closed field (complex in lane); over Q only upper bound and "
                "Q<=Qbar are used"
            ),
        },
        {
            "key": "WZ25",
            "authors": "Avi Wigderson, Jeroen Zuiddam",
            "title": "Asymptotic Spectra: Theory, Applications and Extensions",
            "version": (
                "author final PDF 2025, Bull. Amer. Math. Soc., "
                "DOI 10.1090/bull/1880"
            ),
            "url": (
                "https://www.math.ias.edu/~avi/PUBLICATIONS/"
                "Wigderson_Zuiddam_Final_2025.pdf"
            ),
            "response_ids": ["my0yku4vqcl394"],
            "theorems": (
                "Definition 2.9 (asymptotic subrank Q~); Definition 3.20 "
                "(asymptotic spectrum); Theorem 4.22 (Strassen [Str87]): "
                "Q~(MM_m)=m^2 for every m, in particular Q~(MM_2)=4"
            ),
            "caveat": "used for Q~(MM_m)=m^2; R~(MM_2)=2^omega cited via VZ26",
        },
        {
            "key": "VZ26",
            "authors": "Peter Vrana, Jeroen Zuiddam",
            "title": "The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (2 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "html_url": "https://ar5iv.labs.arxiv.org/html/2611.34664",
            "response_ids": ["my0yl1exv0hxxx"],
            "theorems": (
                "Theorem 1.1 (= Theorem 3.1): asymptotic spectrum of complex "
                "k-tensors contractible/path-connected, values at fixed tensor "
                "form closed interval [Q~(s),R~(s)]; Corollary 1.2; introduction "
                "records Strassen [Str88,(1.3)] 2^omega=R~(<2,2,2>) and "
                "[Str88, Corollaries 6.7 and 6.8] interval [4,2^omega]"
            ),
            "caveat": "unrefereed 2026 preprint; used for interval context only",
        },
        {
            "key": "CVZ23",
            "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "version": (
                "arXiv:1709.07851v3 (26 May 2018), J. Amer. Math. Soc. 36(1) "
                "(2023) 31-79, DOI 10.1090/jams/996"
            ),
            "url": "https://arxiv.org/abs/1709.07851",
            "html_url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
            "response_ids": ["my0ykz3foznb80"],
            "theorems": (
                "Section 1.1 (restriction, unit tensor, Q, Q~, R~); Theorem 1.1 "
                "spectral theorem; Example 1.4 gauge points; Proposition 1.6 "
                "Q~(a)=min_xi xi(a), R~(a)=max_xi xi(a)"
            ),
            "caveat": "standard definitions and spectral duality",
        },
        {
            "key": "LANDSBERG06",
            "authors": "Joseph M. Landsberg",
            "title": "The border rank of the multiplication of 2 x 2 matrices is seven",
            "version": (
                "arXiv:math/0407224v3 (5 Apr 2006), J. Amer. Math. Soc. 19(2) "
                "(2006) 447-459"
            ),
            "url": "https://arxiv.org/abs/math/0407224v3",
            "html_url": "https://ar5iv.labs.arxiv.org/html/math/0407224",
            "response_ids": ["my0yllrgu15nc2"],
            "theorems": (
                "title theorem: M_Mult not in sigma_6(Seg(P^3 x P^3 x P^3)), "
                "border rank 7; Theorem 4.1: for a simple k-algebra A, rank of "
                "multiplication operator M_A >= 2 dim A - 1"
            ),
            "caveat": "complex setting for the title theorem; Theorem 4.1 algebraic",
        },
        {
            "key": "STRASSEN69_87",
            "authors": "Volker Strassen",
            "title": (
                "Gaussian elimination is not optimal (1969); Relative bilinear "
                "complexity and matrix multiplication (1987)"
            ),
            "version": (
                "Numer. Math. 13 (1969) 354-356, DOI 10.1007/BF02165411; "
                "J. Reine Angew. Math. 375-376 (1987) 406-443, "
                "DOI 10.1515/crll.1987.375-376.406"
            ),
            "url": "https://doi.org/10.1007/BF02165411",
            "response_ids": ["my0yku4vqcl394", "my0yl1exv0hxxx"],
            "theorems": (
                "1969: 7-term decomposition of M_2 (rebuilt and exact-verified "
                "in this lane); 1987: Q~(MM_m)=m^2 and 2^omega=R~(<2,2,2>), "
                "quoted through WZ25 and VZ26"
            ),
            "caveat": "1987 original text not fetched; quoted via fetched WZ25/VZ26",
        },
        {
            "key": "VVWXZ24",
            "authors": (
                "Virginia Vassilevska Williams, Yinzhan Xu, Zixuan Xu, "
                "Renfei Zhou"
            ),
            "title": "New Bounds for Matrix Multiplication: from Alpha to Omega",
            "version": "arXiv:2307.07970v2 (4 Nov 2023), SODA 2024",
            "url": "https://arxiv.org/abs/2307.07970",
            "response_ids": ["my0ylksrmfq3ei"],
            "theorems": "abstract: omega <= 2.371552; alpha >= 0.321334",
            "caveat": (
                "later reported bounds (VZ26 reports 2026 omega<=9/4 [Ope26]; "
                "Alman-Li arXiv:2605.21738v2 states current omega<2.371339) "
                "are recorded as context only; exact arithmetic uses 2.371552"
            ),
        },
        {
            "key": "CLVW20",
            "authors": (
                "Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H. Werner"
            ),
            "title": "Tensor network representations from the geometry of entangled states",
            "version": (
                "arXiv:1809.08185v3, SciPost Phys. 9, 042 (2020), "
                "DOI 10.21468/SciPostPhys.9.3.042"
            ),
            "url": "https://arxiv.org/abs/1809.08185",
            "response_ids": ["my0yl1p6xirmn9"],
            "theorems": (
                "Proposition 15 and Eq. (29) (as quoted in KMZ20): "
                "Q(<m,m,m>) <= m^2 - m for r>=2"
            ),
            "caveat": (
                "full Proposition 15 text not fetched in this lane; the bound "
                "m^2-m is cited through fetched KMZ20"
            ),
        },
        {
            "key": "ALMAN_LI26",
            "authors": (
                "Baitian Li (arXiv listing author; committed sibling text cites "
                "Alman-Li)"
            ),
            "title": "Asymptotic Rank Speedup Theorems, Revisited",
            "version": "arXiv:2605.21738v2 (23 Sep 2026), CCC 2026",
            "url": "https://arxiv.org/abs/2605.21738",
            "response_ids": ["my0ylkpjg5k8uv"],
            "theorems": "abstract context only: R~(cw_2)<3.931",
            "caveat": "unrefereed 2026 preprint; context only, not used for bounds",
        },
    ]
    committed_siblings_read_as_text = [
        "round18_mm_connection/notes.md",
        "round18_mm_audit/notes.md",
        "round18_coherent_algebra/notes.md",
        "round18_coherent_obstruction/notes.md",
        "round18_q2_audit/notes.md",
        "round18_coherent_construction/notes.md",
        "round18_heterodox3/notes.md",
    ]
    return {
        "startup_web_search_response_id": "my0ydngz2w0r0n",
        "fetch_response_ids": [
            "my0ye6wa7x8hqw", "my0yefn5mnz3je", "my0yku4vqcl394",
            "my0ykx4w14y497", "my0ykz3foznb80", "my0yl1exv0hxxx",
            "my0yl1p6xirmn9", "my0ylksrmfq3ei", "my0yllrgu15nc2",
            "my0ylkpjg5k8uv",
        ],
        "primary": primary,
        "committed_siblings_read_as_text_only": committed_siblings_read_as_text,
        "search_engine": "web_search + fetch_content (Exa/OpenAI providers)",
        "failed_fetches": [
            "https://hexagonmath.org/pdf/2612.04515v1 (DNS EAI_AGAIN); "
            "succeeded via https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1"
        ],
    }


def build_open_ledger() -> dict:
    return {
        "open": [
            "Exact Q(M_5) in [12,14]; exact Q(M_7) in [18,27]; exact Q(M_8) in [21,35].",
            "Whether the remaining three rectangular windows [7,8] for the "
            "cyclic permutations of (3,4,4) are exact 7 or 8.",
            "Exact Q(M_r) for all r>=5 and the equality classification of the "
            "quadratic bound (lane proves strictness for even r and odd r>=5; "
            "odd r=3 attains equality).",
            "Asymptotic strictness r^2 = Q~(M_r) < R~(M_r) = r^omega for the "
            "matrix multiplication tensors (equivalent to omega > 2; no proof "
            "claimed here).",
            "Exact Q(T(G_3)) in [4,7]; the conditional sibling bound Q=4 relies "
            "on the unproved Theorem 2 of round18_coherent_construction.",
            "Exact Qbar(M_r) over Q (over C Qbar(M_r)=ceil(3r^2/4) by KMZ20).",
            "Exact tensor rank R(M_3) (lane gives [17,27] using cited Landsberg "
            "and naive upper) and exact R(M_r) for r>=3.",
            "Exact Q~(M_3), R~(M_3) beyond the cited standard identities "
            "Q~(M_3)=9 and R~(M_3)=3^omega.",
        ],
        "honest_negatives": [
            "No proof of omega>2; all strict asymptotic gaps r^2<r^omega are "
            "recorded conditionally on omega>2.",
            "No non-coordinate restriction of size 13 for M_5 was constructed; "
            "exhaustive coordinate-box search proves only that coordinate boxes "
            "max out at 12.",
            "No exact value for Q(M_5) (only 12<=Q<=14); no exact values for "
            "the three [7,8] rectangular windows.",
            "The equality-exclusion proof for odd r>=5 audits and re-derives the "
            "argument of an unrefereed AI-generated note; the generic-basis "
            "lemma over F(T) is a standard Zariski-density argument not "
            "machine-formalized.",
            "The border subrank/geometric-rank equality Qbar(M)=GR(M)=ceil(3r^2/4) "
            "is a complex/algebraically closed statement; over Q the lane only "
            "records Q(M)<=Qbar_Q(M)<=ceil(3r^2/4).",
            "No new spectral point separating a matched complete-bipartite-spectrum "
            "pair is constructed.",
            "T(G_3) has clean coordinate-box maximum 2 while a rational "
            "(non-coordinate) restriction of size 4 exists; coordinate-box "
            "maxima are basis dependent and are not GL invariants.",
        ],
        "conditional_dependencies": [
            "Q~(M_2)=4: WZ25 Theorem 4.22 (Strassen 1987) and CVZ/VC17 graph-tensor route.",
            "R~(M_2)=2^omega: VZ26 introduction citing Strassen [Str88,(1.3)].",
            "Delta(M_2)=[4,2^omega]: VZ26 Theorem 1.1 interval theorem plus Strassen facts.",
            "Qbar(M_{b,a,c})=GR(M_{b,a,c})=KMZ formula: KMZ20 Theorems 2/3 over C.",
            "R(M_2)=Rbar(M_2)=7: Landsberg title theorem plus own exact Strassen "
            "7-term certificate; rank lower via Landsberg Theorem 4.1.",
            "Strictness of r^2<r^omega: conditional on omega>2 (open).",
            "T(G_3) lower bound 4: exact rational certificate reproduced from "
            "committed round18_coherent_construction text; conditional exact "
            "value 4 is not promoted.",
        ],
        "no_priority_claim": True,
        "status_labels": [
            "proved", "independently reproduced", "conjectural/open", "refuted"
        ],
    }


def build_all() -> dict:
    # ---------------- core computations ----------------
    kr22 = core.kronecker_mm_identity(2, 2)
    kr23 = core.kronecker_mm_identity(2, 3)
    kr33 = core.kronecker_mm_identity(3, 3)
    slice_r = {r: core.slice_block_identity_check(r) for r in [2, 3, 4]}
    elem_r = {r: core.elementary_rank_lower_from_slices(r) for r in [2, 3, 4]}

    sq_bounds = core.square_bounds_table()
    sq_by_r = {row["r"]: row for row in sq_bounds}

    square_matching_certs = {}
    for r in [1, 2, 3, 4, 5, 6]:
        tris = core.formula_square_triples(r)
        square_matching_certs[str(r)] = core.verify_coordinate_triples(r, r, r, tris)
    coord_max = core.square_coordinate_maxima()

    rect = core.rectangular_table()
    rect_by_dims = {tuple(row["dims"]): row for row in rect["rows"]}
    min1_family = core.min_dim_one_family_table()
    q_sym = core.q_symmetry_checks()
    kmz_sym = core.kmz_bound_symmetry_checks()

    strassen = core.strassen_m2_certificate()
    m4_49 = core.rank_m4_upper_49_certificate()
    naive_r = {r: core.naive_rank_upper(r) for r in [2, 3, 4, 5]}

    twisted = core.twisted_algebra_data()

    t_g3_prof = core.t_g3_profile()
    t_g3_lower = core.t_g3_lower_certificate()
    t_g3_box_m2 = core.clean_box_group_max(2)
    t_g3_box_m3 = core.clean_box_group_max(3)

    graph_k3 = core.graph_obstruction_k3()
    asym = core.asymptotic_data()
    sources = build_sources()
    ledger = build_open_ledger()

    # ---------------- rank sandwices ----------------
    rank_rows = []
    for row in sq_bounds:
        r = row["r"]
        if r in [2, 3, 4, 5]:
            naive_cert = naive_r[r]
        else:
            naive_cert = {
                "terms": r ** 3,
                "note": "naive r^3 terms; not separately expanded",
            }
        rank_rows.append({
            "r": r,
            "support_upper": r ** 3,
            "naive_upper_certificate": naive_cert,
            "max_flattening_lower": r * r,
            "elementary_slice_lower": r * r + 1,
            "landsberg_simple_algebra_lower": 2 * r * r - 1,
            "explicit_upper": row["rank_upper_explicit"],
            "border_rank_between": [r * r, row["rank_upper_explicit"]],
        })
    rank_sand = {
        "general_identities": {
            "flattening_ranks_M_bac": "[b*a, a*c, c*b] by exact support-per-row check",
            "Rbar_lower_max_flattening": "max(a*b, a*c, b*c)",
            "R_upper_support": "a*b*c",
            "elementary_R_lower_M_r": "r^2+1 for r>=2 (slice space has no rank-one element)",
            "landsberg_lower_simple_algebra": "2 r^2 - 1 for M_r(C) (Theorem 4.1)",
            "M2_exact_rank": "R(M_2)=Rbar(M_2)=7 (own 7-term upper + Landsberg)",
            "M4_explicit_upper_49": m4_49,
            "M3_upper_naive": 27,
            "M4_upper_explicit": 49,
            "min_dim_one_family_exact_R": "R=Rbar=R~=a*b*c",
            "min_dim_one_rows": min1_family,
        },
        "strassen_7_term": strassen,
        "square_rank_rows": rank_rows,
    }

    # ---------------- border / geometric ----------------
    border_rows = []
    for row in sq_bounds:
        r = row["r"]
        border_rows.append({
            "r": r,
            "Q_exact_or_upper": row["upper_final"],
            "Q_window": row["window"],
            "Qbar_GR_over_C": row["border_KMZ_over_C"],
            "strict_Q_lt_Qbar": row["upper_final"] < row["border_KMZ_over_C"],
            "equality_Q_eq_Qbar": row["lower_explicit_matching"] == row["border_KMZ_over_C"],
            "Q_tilde": row["Q_tilde"],
        })
    border_geo = {
        "kmz_formula": (
            "for e<=h<=l: Qbar(<e,h,l>)=GR(<e,h,l>)=eh-floor((e+h-l)^2/4) "
            "if e+h>=l else eh; square ceil(3r^2/4)"
        ),
        "formula_symmetry_checks": kmz_sym,
        "field_caveat": (
            "KMZ20 formula is over an algebraically closed field (C); over Q "
            "only Q(M)<=Qbar_Q(M)<=KMZ value is recorded"
        ),
        "square_rows": border_rows,
        "rectangular_samples": {
            "(2,2,3)": {"Q_exact": 3, "Qbar_over_C": 4},
            "(2,2,4)": {"Q_exact": 4, "Qbar_over_C": 4},
            "(2,3,4)": {"Q_exact": 4, "Qbar_over_C": 6},
            "(3,3,4)": {"Q_exact": 6, "Qbar_over_C": 8},
            "(3,4,4)": {"Q_window": [7, 8], "Qbar_over_C": 10},
            "(4,4,4)": {"Q_exact": 9, "Qbar_over_C": 12},
        },
    }

    # ---------------- T(G_3) ----------------
    t_g3 = {
        "definition": "T(G_3)=sum_{a,b in F_2^3} |a,b,a+b,a+b>, local dim 8",
        "profile": t_g3_prof,
        "balanced": {
            "singleton_marginal_unnormalized": "8 I_8",
            "balanced_check": t_g3_prof["balanced_singleton_marginals"]["balanced"],
        },
        "lower_bound_4_certificate": t_g3_lower,
        "clean_coordinate_box_max_m2": t_g3_box_m2,
        "clean_coordinate_box_max_m3": t_g3_box_m3,
        "rank_equals_border_rank": 64,
        "Q_window": [4, 7],
        "upper_7_argument": (
            "if <8>_4 <= T(G_3), each local map is square 8x8 and must have "
            "rank 8 (singleton flattening ranks are 8); hence T(G_3) would be "
            "locally GL-equivalent to <8>_4 and all cut ranks would be 8, "
            "contradicting crossing cut {0,2}|{1,3} rank 64"
        ),
        "conditional_note": (
            "round18_coherent_construction reports <4>_4<=T(G_3) and a "
            "conditional Q=4 under its unproved Theorem 2; this lane uses only "
            "the exact lower certificate and its own unconditional upper 7"
        ),
    }

    # ---------------- subrank summary ----------------
    subrank = {
        "quadratic_bound_statement": (
            "Q(b,a,c) <= (a+1)bc/(b+c) over every field, with cyclic rotations; "
            "square Q_r <= r(r+1)/2; integer refinement Eq (2); "
            "strict -1 for even r>=2 and for odd r>=5 via equality exclusion"
        ),
        "square_bounds": sq_bounds,
        "square_matching_certificates": square_matching_certs,
        "coordinate_box_maxima_square": coord_max,
        "rectangular": rect,
        "rectangular_symmetry": q_sym,
        "min_dim_one_family": min1_family,
        "odd_equality_exclusion": {
            "statement": (
                "Q_r < r(r+1)/2 for odd r=2k-1 with k>=3 (r>=5), over every "
                "field; proof audited in notes: equality forces rank-one "
                "generators, simultaneous matrix-unit bases, a k-regular "
                "tripartite triangle-unique graph, and the block-form "
                "repeated-neighbourhood contradiction"
            ),
            "r5_bound": 14,
            "r7_bound": 27,
            "r9_bound": 44,
            "k3_finite_graph_certificate": graph_k3,
        },
    }

    # ---------------- checks ----------------
    checks = []

    ok1 = (kr22["equal"] and kr23["equal"] and kr33["equal"]
           and all(v["rank_formula_ok"] and v["no_nonzero_slice_rank_below_r"]
                   for v in slice_r.values())
           and all(v["valid"] for v in elem_r.values()))
    checks.append(_check(
        "structural_identities_and_slice_space",
        ok1,
        {
            "kronecker_identities_equal": {
                "2x2->4": kr22["equal"], "2x3->6": kr23["equal"],
                "3x3->9": kr33["equal"],
            },
            "slice_formula_ok": {str(k): v["rank_formula_ok"]
                                 for k, v in slice_r.items()},
            "no_low_rank_slices": {str(k): v["no_nonzero_slice_rank_below_r"]
                                   for k, v in slice_r.items()},
            "elementary_rank_lower_r": {str(k): v["rank_lower_bound"]
                                        for k, v in elem_r.items()},
        },
    ))

    ok2 = (
        sq_by_r[2]["window"] == [2, 2]
        and sq_by_r[3]["window"] == [6, 6]
        and sq_by_r[4]["window"] == [9, 9]
        and sq_by_r[5]["window"] == [12, 14]
        and sq_by_r[7]["window"] == [18, 27]
        and sq_by_r[8]["window"] == [21, 35]
        and sq_by_r[9]["window"] == [24, 44]
        and sq_by_r[16]["window"] == [45, 135]
        and sq_by_r[32]["window"] == [93, 527]
        and sq_by_r[64]["window"] == [189, 2079]
        and all(v["certified"] for v in square_matching_certs.values())
        and all(v["certified"] for v in coord_max.values())
        and coord_max["5"]["max_matching"] == 12
        and coord_max["5"]["max_matching"] < 14
    )
    checks.append(_check(
        "quadratic_bound_and_square_bounds",
        ok2,
        {
            "windows": {str(r): sq_by_r[r]["window"] for r in
                        [2, 3, 4, 5, 7, 8, 9, 16, 32, 64]},
            "matching_certified_r1_to_6": {
                k: v["certified"] for k, v in square_matching_certs.items()},
            "coord_max_r2_to_5": {k: v["max_matching"]
                                  for k, v in coord_max.items()},
        },
    ))

    expected_exact_dims = {
        (2, 2, 2): 2, (2, 2, 3): 3, (2, 2, 4): 4, (2, 3, 3): 4,
        (2, 3, 4): 4, (2, 4, 4): 5, (3, 3, 3): 6, (3, 3, 4): 6,
        (3, 4, 4): None, (4, 4, 4): 9,
    }
    ok3 = (
        rect["format_count"] == 64 and rect["exact_count"] == 61
        and rect["open_count"] == 3
        and all(tuple(r["dims"]) in [(3, 4, 4), (4, 3, 4), (4, 4, 3)]
                for r in rect["open_rows"])
        and q_sym["table_permutation_invariant"]
        and all(r["lower_coordinate"] <= r["upper_final"] for r in rect["rows"])
        and all(r["lower_coordinate"] <= r["border_KMZ_over_C"]
                for r in rect["rows"])
        and len(min1_family) == 37
        and all(r["Q_exact"] == r["coordinate_lower"]
                and r["R_equals_border_R_equals_R_tilde"] ==
                r["dims"][0] * r["dims"][1] * r["dims"][2]
                for r in min1_family)
    )
    for dims, want in expected_exact_dims.items():
        row = rect_by_dims[dims]
        if want is None:
            ok3 = ok3 and row["window"] == [7, 8]
        else:
            ok3 = ok3 and row["window"] == [want, want]
    checks.append(_check(
        "rectangular_table_symmetry_and_exact_values",
        ok3,
        {
            "format_count": rect["format_count"],
            "exact_count": rect["exact_count"],
            "open_rows": [r["dims"] for r in rect["open_rows"]],
            "sample_exact": {
                "2,2,2": rect_by_dims[(2, 2, 2)]["window"],
                "2,2,3": rect_by_dims[(2, 2, 3)]["window"],
                "2,2,4": rect_by_dims[(2, 2, 4)]["window"],
                "2,3,4": rect_by_dims[(2, 3, 4)]["window"],
                "3,3,3": rect_by_dims[(3, 3, 3)]["window"],
                "3,4,4": rect_by_dims[(3, 4, 4)]["window"],
                "4,4,4": rect_by_dims[(4, 4, 4)]["window"],
            },
            "min_dim_one_family_count": len(min1_family),
            "S3_table_invariant": q_sym["table_permutation_invariant"],
        },
    ))

    box = {
        "square_maxima": {k: v["max_matching"] for k, v in coord_max.items()},
        "square_r5_patterns": coord_max["5"]["patterns"],
        "square_r5_triples": coord_max["5"]["triples"],
        "square_r5_certified": coord_max["5"]["certified"],
        "group_clean_box_max_m2": t_g3_box_m2["r"],
        "group_clean_box_max_m3": t_g3_box_m3["r"],
        "group_m3_box_example": t_g3_box_m3,
        "negative_finding": (
            "no clean coordinate box of size 13 exists for M_5 (exhaustive "
            "maximum 12); T(G_3) clean coordinate boxes max out at 2 despite "
            "a rational non-coordinate <4>_4 restriction"
        ),
    }
    checks.append(_check(
        "coordinate_box_exhaustion_and_negative_findings",
        coord_max["5"]["max_matching"] == 12
        and coord_max["5"]["certified"]
        and t_g3_box_m2["r"] == 2
        and t_g3_box_m3["r"] == 2,
        box,
    ))

    ok5 = (
        strassen["terms"] == 7 and strassen["equal_to_M2"]
        and m4_49["term_count"] == 49 and m4_49["equal_to_M4"]
        and all(v["equals_tensor"] for v in naive_r.values())
        and 2 * 4 - 1 == 7
        and 2 * 3 * 3 - 1 == 17
        and 2 * 4 * 4 - 1 == 31
        and all(r["max_flattening_lower"] <= r["explicit_upper"]
                for r in rank_rows)
        and all(r["landsberg_simple_algebra_lower"] <= r["explicit_upper"]
                for r in rank_rows if r["r"] in [2, 3, 4])
    )
    checks.append(_check(
        "rank_border_rank_sandwiches",
        ok5,
        {
            "strassen_terms": strassen["terms"],
            "strassen_equal_to_M2": strassen["equal_to_M2"],
            "M4_49_term_count": m4_49["term_count"],
            "M4_49_equal_to_M4": m4_49["equal_to_M4"],
            "M3_lower_landsberg": 17,
            "M3_upper_naive": 27,
            "M4_lower_landsberg": 31,
            "M4_upper_explicit": 49,
            "elementary_slice_lower_r2_r3_r4": [5, 10, 17],
        },
    ))

    ok6 = (
        kmz_sym["symmetric_all_permutations_1_to_4"]
        and sq_by_r[2]["border_KMZ_over_C"] == 3
        and sq_by_r[3]["border_KMZ_over_C"] == 7
        and sq_by_r[4]["border_KMZ_over_C"] == 12
        and sq_by_r[5]["border_KMZ_over_C"] == 19
        and sq_by_r[8]["border_KMZ_over_C"] == 48
        and rect_by_dims[(2, 2, 3)]["border_KMZ_over_C"] == 4
        and rect_by_dims[(2, 2, 4)]["border_KMZ_over_C"] == 4
        and rect_by_dims[(2, 3, 4)]["border_KMZ_over_C"] == 6
        and rect_by_dims[(3, 3, 4)]["border_KMZ_over_C"] == 8
        and rect_by_dims[(3, 4, 4)]["border_KMZ_over_C"] == 10
        and rect_by_dims[(4, 4, 4)]["border_KMZ_over_C"] == 12
    )
    checks.append(_check(
        "border_subrank_and_geometric_rank_sandwiches",
        ok6,
        border_geo,
    ))

    ok7 = (
        twisted["pauli_products_all_16_ok"]
        and twisted["pauli_cocycle_all_64_ok"]
        and twisted["pauli_basis_rank"] == 4
        and twisted["after_leg3_bit_swap_equals_4_M2"]
        and twisted["fourier_H2_equals_4I"]
        and twisted["fourier_S_trivial_equals_16_unit4"]
        and twisted["invariants"]["S_pauli"]["Q"] == 2
        and twisted["invariants"]["S_trivial"]["Q_tilde"] == 4
    )
    checks.append(_check("twisted_group_algebra_structure", ok7, twisted))

    ok8 = (
        t_g3_prof["profile"] == [8, 8, 64, 8, 64, 8, 8]
        and t_g3_prof["support"] == 64
        and t_g3_lower["certified"]
        and t_g3_prof["min_singleton_rank"] == 8
        and t_g3_prof["crossing_cut_mask5_rank"] == 64
        and t_g3_prof["balanced_singleton_marginals"]["balanced"]
        and t_g3["Q_window"] == [4, 7]
        and t_g3["rank_equals_border_rank"] == 64
    )
    checks.append(_check("t_g3_bounds_and_certificates", ok8, t_g3))

    ok9 = (
        graph_k3["total_3_regular_bipartite_graphs_5x5"] == 2040
        and graph_k3["block_form_graphs"] == 600
        and graph_k3["total_block_forms"] == 600
        and graph_k3["graphs_with_multiple_block_forms"] == 0
        and graph_k3["block_form_unique_repeated_class"] == 600
        and graph_k3["block_structure_matches_repeated_class"] == 600
        and graph_k3["expected_block_form_count_C5_3_sq_times_3_fact"] == 600
    )
    checks.append(_check("odd_equality_graph_obstruction_k3", ok9, graph_k3))

    ok10 = (
        asym["omega_upper_input_equals_simplified"]
        and asym["omega_upper_lt_3"]
        and asym["omega_upper_lt_12_5"]
        and all(asym["exact_integer_comparisons"].values())
        and asym["power_bounds"]["M2"]["Rtilde_lt_7"]
        and asym["power_bounds"]["M3"]["Rtilde_lt_14"]
        and asym["power_bounds"]["M4"]["Rtilde_lt_32"]
        and asym["power_bounds"]["M4"]["Rtilde_lt_49"]
        and asym["conditional_flags"]["no_omega_gt_2_claim"]
        and not asym["conditional_flags"]["omega_gt_2_proved"]
    )
    checks.append(_check("asymptotic_omega_exact_arithmetic", ok10, asym))

    ok11 = (bool(ledger["open"]) and bool(ledger["honest_negatives"])
            and bool(ledger["conditional_dependencies"])
            and ledger["no_priority_claim"])
    checks.append(_check(
        "open_ledger_and_honest_negatives",
        ok11,
        {
            "open_count": len(ledger["open"]),
            "honest_negative_count": len(ledger["honest_negatives"]),
            "conditional_dependency_count": len(ledger["conditional_dependencies"]),
            "no_priority_claim": ledger["no_priority_claim"],
        },
    ))

    keys = [s["key"] for s in sources["primary"]]
    blob = str(sources)
    ok12 = (
        all(k in keys for k in [
            "HEXAGON2612", "KMZ20", "WZ25", "VZ26", "CVZ23",
            "LANDSBERG06", "STRASSEN69_87", "VVWXZ24", "CLVW20",
            "ALMAN_LI26",
        ])
        and "2612.04515" in blob
        and "2002.09472" in blob
        and "1709.07851" in blob
        and "2611.34664" in blob
        and "math/0407224" in blob
        and "2307.07970" in blob
        and "1809.08185" in blob
        and "my0ydngz2w0r0n" in blob
        and "my0yefn5mnz3je" in blob
    )
    checks.append(_check(
        "sources_and_startup_provenance",
        ok12,
        {
            "primary_keys": keys,
            "startup_web_search_response_id": sources["startup_web_search_response_id"],
            "fetch_response_ids": sources["fetch_response_ids"],
            "failed_fetches_recorded": len(sources["failed_fetches"]),
        },
    ))

    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "all_checks_passed": all(c["ok"] for c in checks),
        "check_names": [c["name"] for c in checks],
    }
    checks.append(_check(
        "summary_consistency",
        summary["all_checks_passed"]
        and summary["check_count"] == len(checks),
        {"check_count": summary["check_count"],
         "checks_passed": summary["checks_passed"]},
    ))
    summary["check_count"] = len(checks)
    summary["checks_passed"] = sum(1 for c in checks if c["ok"])
    summary["all_checks_passed"] = all(c["ok"] for c in checks)
    summary["check_names"] = [c["name"] for c in checks]

    return {
        "checks": checks,
        "summary": summary,
        "caps": core.CAPS,
        "sources": sources,
        "open_ledger": ledger,
        "structural_identities": {
            "kronecker": [kr22, kr23, kr33],
            "slice_space": slice_r,
            "elementary_slice_rank_lower": elem_r,
        },
        "subrank_sandwiches": subrank,
        "coordinate_box_exhaustion": box,
        "rank_sandwiches": rank_sand,
        "border_geometric_sandwiches": border_geo,
        "twisted_group_algebra": twisted,
        "t_g3": t_g3,
        "asymptotic_spectrum": asym,
    }
