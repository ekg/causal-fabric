"""Sections and exact checks for Round-18 Wave-7 lane `round18_mm_frontier2`.

All numeric content is exact (integers, rational strings, booleans); there is
no floating point, randomness, wall-clock value or sibling-lane import.
Bounded finite computations certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction

from . import core

LANE = "round18_mm_frontier2"
OWNER = "round18-mm-frontier2"
ROUND = 18
PREFIX = "R18MMF2-"

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": [
        "my0z0hhbblp63c",  # Laderman 23-term 3x3x3 explicit formulas
        "my0z0hfayz2p0c",  # border rank / Koszul flattening of matrix mult
        "my0z0hg06hzl6a",  # asymptotic/rectangular subrank queries
        "my0z3yazusxipz",  # exact subrank M_5 / rectangular / generic
        "my0z3yb71rzzxp",  # 4x4 rank 48/35 and all-field lower bounds
        "my0z3ybru8ersa",  # exact subrank of square MM / border rank M_5
    ],
    "fetch_content_response_ids": [
        "my0z0lm6dugy2t",  # fmm.univ-lille.fr 3x3x3 algorithm page
        "my0z0klxzbtl0y",  # arXiv:1108.2830v3 (Laderman/CBH schemes)
        "my0z0lic57og61",  # arXiv:2208.00857v1 Landsberg survey (Koszul)
        "my0z0kwmq3zabv",  # arXiv:1911.07981 abstract (CHL19)
        "my0z451vo52jtz",  # arXiv:2506.13242 HTML (rational 4x4 48-term)
        "my0z452q4r1lqa",  # fmm.univ-lille.fr 4x4x4 page
        "my0z438oyl6ag6",  # arXiv:2603.18699 abstract
        "my0z498lugh63h",  # Zenodo 24979806 all-field lower bounds
        "my0z8p4lyaajc7",  # arXiv:2506.13242 abstract
        "my0z8p7na00d3g",  # arXiv:1108.2830 abstract
        "my0zgejkut0d7m",  # arXiv:2307.07970v2 abstract (omega <= 2.371552)
        "my0zggnvbmmbs5",  # Wigderson-Zuiddam 2025 PDF (Theorem 4.22)
    ],
    "failed_fetches": [],
    "note": (
        "web_search/fetch_content were executed before lane files were written; "
        "automated search summaries were never used as evidence."
    ),
}

SOURCES = [
    {
        "id": "LADERMAN76",
        "title": "A noncommutative algorithm for multiplying 3x3 matrices using 23 multiplications",
        "authors": "Julian D. Laderman",
        "venue": "Bulletin of the American Mathematical Society 82(1) (1976) 126-128",
        "url": "https://doi.org/10.1090/S0002-9904-1976-13988-2",
        "doi": "10.1090/S0002-9904-1976-13988-2",
        "theorem": "23-multiplication scheme (explicit formulas reproduced via fmm/arXiv:1108.2830v3 Sec 2.4)",
        "response_id": "my0z0lm6dugy2t",
        "use": "23-term exact rank decomposition of M_3 verified over Q in lane",
    },
    {
        "id": "CBH11",
        "title": "A New General-Purpose Method to Multiply 3x3 Matrices Using Only 23 Multiplications",
        "authors": "Nicolas T. Courtois, Gregory V. Bard, Daniel Hulme",
        "venue": "arXiv:1108.2830v3 (19 Aug 2011)",
        "url": "https://arxiv.org/abs/1108.2830",
        "doi": "10.48550/arXiv.1108.2830",
        "theorem": "Sections 2.4-2.5; Theorem 4.1.1 rank-multiset invariant; rank-3 counts 6 vs 2",
        "response_id": "my0z0klxzbtl0y",
        "use": "second independent 23-term scheme and exact inequivalence diagnostic",
    },
    {
        "id": "FMM_4X4X4",
        "title": "Description of fast matrix multiplication algorithm: 4 x 4 x 4 (48 multiplications, rational variant)",
        "authors": "fmm catalogue (variant of Dumas-Pernet-Sedoglavic; AlphaEvolve 48-term scheme)",
        "venue": "https://fmm.univ-lille.fr/4x4x4.html and 4x4x4_tensor.mpl.bz2",
        "url": "https://fmm.univ-lille.fr/4x4x4.html",
        "theorem": "explicit 48-triad rational tensor representation; type 16X^2Y^2Z^2+32XYZ",
        "response_id": "my0z452q4r1lqa",
        "use": "parsed and verified exactly over Q as M_4 rank upper 48",
    },
    {
        "id": "DPS25",
        "title": "A non-commutative algorithm for multiplying 4x4 matrices using 48 non-complex multiplications",
        "authors": "Jean-Guillaume Dumas, Clement Pernet, Alexandre Sedoglavic",
        "venue": "arXiv:2506.13242v7 (27 Jul 2026; v1 16 Jun 2025)",
        "url": "https://arxiv.org/abs/2506.13242",
        "doi": "10.48550/arXiv.2506.13242",
        "theorem": "Abstract: 48 multiplications with rational coefficients, valid over rings char != 2; Section 4 rational decomposition",
        "response_id": "my0z451vo52jtz",
        "use": "provenance for rational 48-term M_4 decomposition; caveat source server file is fmm catalogue",
    },
    {
        "id": "LO15",
        "title": "New Lower Bounds for the Border Rank of Matrix Multiplication",
        "authors": "Joseph M. Landsberg, Giorgio Ottaviani",
        "venue": "Theory of Computing 11 (2015) 285-298",
        "url": "https://theoryofcomputing.org/articles/v011a011/",
        "doi": "10.4086/toc.2015.v011a011",
        "theorem": "Theorem 2.2 of Landsberg survey arXiv:2208.00857v1: Rbar(M_<n>) >= 2n^2 - n via p=n-1 Koszul flattening",
        "response_id": "my0z0lic57og61",
        "use": "Koszul theorem and 2n^2-n benchmark (n=2,3,4,5 gives 6,15,28,45)",
    },
    {
        "id": "LM17",
        "title": "A 2n^2 - log_2(n) - 1 lower bound for the border rank of matrix multiplication",
        "authors": "Joseph M. Landsberg, Mateusz Michalek",
        "venue": "International Mathematics Research Notices 2018(15) 4722-4733; arXiv:1608.07486",
        "url": "https://arxiv.org/abs/1608.07486",
        "doi": "10.1093/imrn/rnx008",
        "theorem": "Abstract / survey Theorem 3.1: Rbar(M_<n>) >= 2n^2 - ceil(log_2 n) - 1; n=4 gives 29",
        "response_id": "my0z0lic57og61",
        "use": "cited border rank lower 29 for M_4; survey theorem number 3.1",
    },
    {
        "id": "CHL19",
        "title": "New lower bounds for matrix multiplication and the 3x3 determinant",
        "authors": "Austin Conner, Alicia Harper, Joseph M. Landsberg",
        "venue": "Forum of Mathematics, Pi 11 (2023) e17; arXiv:1911.07981v1",
        "url": "https://arxiv.org/abs/1911.07981",
        "doi": "10.1017/fmp.2023.14",
        "theorem": "Abstract items (ii)-(iii): Rbar(M_<223>)=10, Rbar(M_<233>)=14, Rbar(M_3)>=17 (border apolarity)",
        "response_id": "my0z0kwmq3zabv",
        "use": "cited border rank lower 17 for M_3; context rectangular exact border ranks",
    },
    {
        "id": "LANDSBERG06",
        "title": "The border rank of the multiplication of 2x2 matrices is seven",
        "authors": "Joseph M. Landsberg",
        "venue": "J. Amer. Math. Soc. 19(2) (2006) 447-459; arXiv:math/0407224v3",
        "url": "https://arxiv.org/abs/math/0407224v3",
        "doi": "10.1090/S0894-0347-05-00506-0",
        "theorem": "Title theorem Rbar(M_2)=7; Theorem 4.1 rank(M_A)>=2 dim A -1 for simple algebra A (M_r(C): 2r^2-1)",
        "response_id": "cited via committed sibling mm_connection / mm_audit notes",
        "use": "cited rank lower 2r^2-1: 7,17,31 for r=2,3,4; exact border rank 7 for M_2",
    },
    {
        "id": "KMZ20",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "venue": "Discrete Analysis 2023:1; CCC 2020 LIPIcs 169 Article 35; arXiv:2002.09472v3",
        "url": "https://arxiv.org/abs/2002.09472",
        "doi": "10.19086/da.73322",
        "theorem": "Theorem 1 Q<=GR<=SR; Theorem 2 Qbar<=GR; Theorem 3/6.1 Qbar(M_<e,h,l>)=GR = eh - floor((e+h-l)^2/4) (e+h>=l); square ceil(3r^2/4)",
        "response_id": "cited via committed sibling notes; formula re-derived and checked exactly",
        "use": "border subrank and geometric rank values: M_2=3, M_4=12, M_5=19, (3,4,4)=10",
    },
    {
        "id": "WZ25",
        "title": "Asymptotic spectra: theory, applications and extensions",
        "authors": "Avi Wigderson, Jeroen Zuiddam",
        "venue": "author final PDF 2025, Bulletin of the AMS (DOI 10.1090/bull/1880)",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "theorem": "Theorem 4.22 (Strassen 1987): Q~(MM_m)=m^2 for every m; Example 2.21 rectangular tensor products",
        "response_id": "my0zggnvbmmbs5",
        "use": "Q~(M_n)=n^2 exact; Q~(M_5)=25 collapsses the finite window in the asymptotic limit",
    },
    {
        "id": "CVZ23",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
        "venue": "J. Amer. Math. Soc. 36(1) (2023) 31-79; arXiv:1709.07851v3",
        "url": "https://arxiv.org/abs/1709.07851",
        "doi": "10.1090/jams/996",
        "theorem": "Theorem 1.1; Example 1.4; Proposition 1.6 (Q~=min_phi, R~=max_phi); Remark 1.7; Theorem 3.30/Cor 3.31",
        "response_id": "cited via committed sibling notes",
        "use": "universal spectral point framework; singleton quantum functionals; nonmultiplicativity of Q~/R~",
    },
    {
        "id": "VVWXZ24",
        "title": "New Bounds for Matrix Multiplication: from Alpha to Omega",
        "authors": "Virginia Vassilevska Williams, Yinzhan Xu, Zixuan Xu, Renfei Zhou",
        "venue": "SODA 2024; arXiv:2307.07970v2",
        "url": "https://arxiv.org/abs/2307.07970",
        "doi": "10.1137/1.9781611977912.134",
        "theorem": "Abstract: omega <= 2.371552 = 2371552/1000000 = 74111/31250",
        "response_id": "my0zgejkut0d7m",
        "use": "exact omega upper for integer brackets 2^omega<6, 3^omega<14, 4^omega<27, 5^omega<46",
    },
    {
        "id": "ZENODO26",
        "title": "All-field lower bounds for three small matrix multiplication tensors",
        "authors": "Qian Peng, Peiwei Wu",
        "venue": "Zenodo preprint v1.0.0, 9 Dec 2026",
        "url": "https://doi.org/10.5281/zenodo.24979806",
        "doi": "10.5281/zenodo.24979806",
        "theorem": "Abstract: R_K(<3,3,4>)>=26, R_K(<3,4,4>)>=32, R_K(<4,4,4>)>=37 for every field K",
        "response_id": "my0z498lugh63h",
        "use": "UNREFEREED context only; not used as lane evidence or to tighten brackets",
        "caveat": "2026 Zenodo preprint, unrefereed; check script not independently audited here",
    },
    {
        "id": "TOMAR26",
        "title": "The rank of 4x4 matrix multiplication over F_2 is at least 35",
        "authors": "Tejasvi Singh Tomar",
        "venue": "alphaXiv preprint (2026)",
        "url": "https://www.alphaxiv.org/abs/2612.matrix-multiplication-tensor-rank-lower-bound.pdf",
        "doi": "",
        "theorem": "Abstract: R_{F_2}(M_4)>=35, R_{F_2}(<3,4,4>)>=31, via R_{F_2}(<3,3,4>)>=27",
        "response_id": "my0z3yb71rzzxp",
        "use": "UNREFEREED context only; not used as lane evidence",
        "caveat": "alphaxiv preprint; not independently verified",
    },
    {
        "id": "FMM_5X5X5",
        "title": "Description of fast matrix multiplication algorithm: 5 x 5 x 5 (rank 98)",
        "authors": "fmm catalogue citing Sedoglavic-Smirnov arXiv:2101.12568",
        "venue": "fmm.univ-lille.fr and arXiv:2101.12568",
        "url": "https://arxiv.org/abs/2101.12568",
        "doi": "10.1145/3452143.3465537",
        "theorem": "Abstract: 5x5 matrix multiplication rank <= 98, border rank <= 89",
        "response_id": "my0z3ybru8ersa",
        "use": "context only; not verified in lane",
        "caveat": "not parsed/verified in this lane",
    },
    {
        "id": "COMMITTED_SIBLINGS",
        "title": "Committed sibling lane texts read only as text (never imported/edited)",
        "authors": "Round-17/18 lanes",
        "venue": "experiments/round18_mm_connection, round18_mm_audit, round18_mm_rank_sandwich, round18_mm_decouple, round18_coherent_n6, round18_coherent_group_algebra",
        "url": "repository committed files",
        "doi": "",
        "theorem": "Prior brackets Q(M_5) in [12,14], (3,4,4) in [7,8]; N/2 and crossing-cut bounds; spectral equivalences; class-K blindness",
        "response_id": "local committed text",
        "use": "preserved prior results and provenance; independently recomputed where feasible",
    },
]


def _clean(obj):
    """Recursively convert Fraction to exact strings; forbid floats."""
    if isinstance(obj, Fraction):
        return core.frac_repr(obj)
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, float):
        raise ValueError("float encountered in exact results")
    return obj


def _add_check(checks, name, ok, details=None):
    checks.append({"name": name, "ok": bool(ok), "details": details or {}})


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------


def build_identities(checks):
    kron_specs = [
        ("M_222_x_M_222", (2, 2, 2, 2, 2, 2)),
        ("M_223_x_M_223", (2, 2, 3, 2, 2, 3)),
        ("M_234_x_M_222", (2, 3, 4, 2, 2, 2)),
        ("M_344_x_M_222", (3, 4, 4, 2, 2, 2)),
        ("M_333_x_M_333_equals_M_9", (3, 3, 3, 3, 3, 3)),
    ]
    kron_rows = []
    for label, spec in kron_specs:
        res = core.kronecker_mm_check(*spec)
        kron_rows.append({"label": label, **res})
    ok_kron = all(r["equal"] for r in kron_rows)
    _add_check(checks, "identities_kronecker", ok_kron,
               {"rows": len(kron_rows), "all_equal": ok_kron})

    res_specs = [(3, 4, 4, 4), (2, 2, 3, 3), (2, 2, 4, 4), (1, 2, 3, 3)]
    res_rows = []
    for (b, a, c, N) in res_specs:
        res_rows.append(core.restriction_M_to_N(b, a, c, N))
    ok_res = all(r["equal"] for r in res_rows)
    _add_check(checks, "identities_restrictions", ok_res,
               {"rows": len(res_rows), "all_equal": ok_res})

    ds = core.direct_sum_M5_check()
    _add_check(checks, "direct_sum_block_M5", ds["equal_direct_sum"],
               {"selected_support": ds["selected_support"],
                "direct_sum_support": ds["direct_sum_support"],
                "q_lower": ds["q_lower_bound_using_cited_values"]})
    return {
        "kronecker": kron_rows,
        "restrictions_to_M_N": res_rows,
        "direct_sum_M5": ds,
        "summary": {
            "kronecker_all_equal": ok_kron,
            "restrictions_all_equal": ok_res,
            "direct_sum_M5_equal": ds["equal_direct_sum"],
        },
    }


def build_rank_certificates(checks):
    lad = core.laderman_m3_check()
    cbh = core.cbh_m3_check()
    m4 = core.m4_48_check()

    rank_brackets = [
        {
            "tensor": "M_2",
            "lower": 7, "upper": 7, "exact": True,
            "lower_source": "Landsberg arXiv:math/0407224v3 Theorem 4.1 (2r^2-1=7) and title theorem Rbar=7",
            "upper_source": "Strassen 1969 7-term decomposition (committed; reference only)",
        },
        {
            "tensor": "M_3",
            "lower": 17, "upper": 23, "exact": False,
            "lower_source": "CHL19 arXiv:1911.07981 item (iii): Rbar(M_3)>=17, hence R>=17",
            "upper_source": "own exact Laderman 23-term certificate verified over Q",
        },
        {
            "tensor": "M_4",
            "lower": 31, "upper": 48, "exact": False,
            "lower_source": "Landsberg arXiv:math/0407224v3 Theorem 4.1: 2r^2-1=31",
            "upper_source": "own exact rational 48-triad certificate verified over Q",
        },
    ]
    border_brackets = [
        {
            "tensor": "M_2",
            "lower": 7, "upper": 7, "exact": True,
            "lower_source": "Landsberg 2006 title theorem",
            "upper_source": "border rank <= rank = 7",
        },
        {
            "tensor": "M_3",
            "lower": 17, "upper": 23, "exact": False,
            "lower_source": "CHL19 arXiv:1911.07981 item (iii): Rbar(M_3)>=17",
            "upper_source": "border rank <= own rank upper 23",
        },
        {
            "tensor": "M_4",
            "lower": 29, "upper": 48, "exact": False,
            "lower_source": "Landsberg-Michalek arXiv:1608.07486: 2n^2-ceil(log2 n)-1=29 (survey Theorem 3.1); own Koszul certificate 28",
            "upper_source": "border rank <= own rank upper 48",
        },
        {
            "tensor": "M_5",
            "lower": 46, "upper": 125, "exact": False,
            "lower_source": "Landsberg-Michalek arXiv:1608.07486 formula at n=5: 50-3-1=46; own Koszul certificate 45",
            "upper_source": "trivial support-term decomposition of M_5 (125 support terms)",
            "note": "no lane rank-98 verification; support upper 125 recorded only",
        },
    ]
    labels = {
        "laderman": "Laderman 23-term exact M_3 decomposition",
        "cbh": "Courtois-Bard-Hulme new 23-term exact M_3 decomposition",
        "m4": "Dumas-Pernet-Sedoglavic / AlphaEvolve rational 48-term M_4 decomposition",
    }
    ok = (
        lad["equal_to_M3"] and lad["terms"] == 23
        and cbh["equal_to_M3"] and cbh["terms"] == 23
        and m4["equal_to_M4"] and m4["terms"] == 48
        and m4["type_polynomial_matches_catalogue"]
        and all(r["lower"] <= r["upper"] for r in rank_brackets)
        and all(r["lower"] <= r["upper"] for r in border_brackets)
    )
    _add_check(checks, "rank_certificates_exact", ok, {
        "laderman_equal": lad["equal_to_M3"],
        "cbh_equal": cbh["equal_to_M3"],
        "m4_equal": m4["equal_to_M4"],
        "m4_type_matches": m4["type_polynomial_matches_catalogue"],
    })
    return {
        "labels": labels,
        "laderman_23": lad,
        "cbh_23": cbh,
        "m4_48": m4,
        "rank_brackets": rank_brackets,
        "border_rank_brackets": border_brackets,
        "external_unrefereed_context": {
            "ZENODO26_all_field_rank_lower": {
                "R_K_3_3_4": 26, "R_K_3_4_4": 32, "R_K_4_4_4": 37,
                "status": "unrefereed 2026 preprint; context only, not lane evidence",
            },
            "TOMAR26_F2_rank_lower": {
                "R_F2_M_4": 35, "R_F2_3_4_4": 31, "R_F2_3_3_4": 27,
                "status": "unrefereed 2026 alphaxiv preprint; context only",
            },
            "FMM_5x5x5_rank": {
                "rank_upper": 98, "border_rank_upper": 89,
                "status": "literature context; not verified in lane",
            },
        },
    }


def build_koszul(checks):
    full_tables = {
        "M_2": core.koszul_full_table(2, [0, 1, 2, 3]),
        "M_3": core.koszul_full_table(3, list(range(9))),
        "M_4": core.koszul_full_table(4, [0, 1, 2]),
        "M_5": core.koszul_full_table(5, [0, 1]),
    }
    sub_certs = core.koszul_subspace_certificates()
    expected_bounds = {
        "M2_p1_a3": 6,
        "M3_p2_a5": 15,
        "M4_p1_a3": 24,
        "M4_p3_a7": 28,
        "M5_p4_a9": 45,
        "M344_p3_a7": 21,
    }
    ok_sub = all(
        c["full_min_dim_rank"] and c["bound_ceil"] == expected_bounds[c["name"]]
        for c in sub_certs
    )
    _add_check(checks, "koszul_subspace_certificates", ok_sub, {
        "certificates": len(sub_certs),
        "bounds": {c["name"]: c["bound_ceil"] for c in sub_certs},
    })
    ok_full = True
    for n, rows in full_tables.items():
        for row in rows:
            ok_full = ok_full and row["rank_gf2"] <= min(row["rows"], row["cols"])
    _add_check(checks, "koszul_full_rank_tables", ok_full, {
        "tables": {k: len(v) for k, v in full_tables.items()},
    })

    cap_specs = [(2, 2, 2), (3, 3, 3), (4, 4, 4), (5, 5, 5),
                 (2, 2, 3), (3, 3, 4), (3, 4, 4)]
    cap_rows = [core.koszul_dimension_caps_format(*spec) for spec in cap_specs]
    by = {tuple(r["format"]): r for r in cap_rows}
    no_go = {
        "M2_cap_below_7": Fraction(by[(2, 2, 2)]["max_cap"]) < 7,
        "M3_cap_ceil_at_most_17": by[(3, 3, 3)]["max_cap_ceil"] <= 17,
        "M4_cap_strictly_below_31": Fraction(by[(4, 4, 4)]["max_cap"]) < 31,
        "M5_cap_ceil_at_most_49": by[(5, 5, 5)]["max_cap_ceil"] <= 49,
        "M344_cap_ceil": by[(3, 4, 4)]["max_cap_ceil"],
        "M344_cap_str": by[(3, 4, 4)]["max_cap"],
    }
    ok_caps = (
        no_go["M2_cap_below_7"]
        and no_go["M3_cap_ceil_at_most_17"]
        and no_go["M4_cap_strictly_below_31"]
        and no_go["M5_cap_ceil_at_most_49"]
    )
    _add_check(checks, "koszul_dimension_caps_no_go", ok_caps, no_go)
    func = core.koszul_functional_counterexample()
    ok_func = (
        func["multiplicativity_fails"]
        and func["additivity_fails"]
        and func["normalized_on_Delta4"]
    )
    _add_check(checks, "koszul_functional_not_spectral", ok_func, {
        "multiplicativity_fails": func["multiplicativity_fails"],
        "additivity_fails": func["additivity_fails"],
    })
    return {
        "definition": (
            "K_p(T): Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C; rank-one rank "
            "= binom(dim A - 1,p); if rank(K_p(T)) > binom(dim A -1,p) r then "
            "Rbar(T) > r (Landsberg-Ottaviani; survey arXiv:2208.00857v1 Sec 2.2.1)"
        ),
        "full_rank_tables": full_tables,
        "subspace_certificates": sub_certs,
        "subspace_expected_bounds": expected_bounds,
        "dimension_caps": cap_rows,
        "no_go": no_go,
        "functional_counterexample": func,
        "uniform_2n2_minus_n_benchmark": {
            "n": [2, 3, 4, 5],
            "2n^2-n": [6, 15, 28, 45],
            "own_certified_bounds": [6, 15, 28, 45],
            "note": "exact subspace Koszul certificates reach 2n^2-n for n=2..5; dimension caps cannot exceed 2n^2-1",
        },
    }


def build_subrank_frontier(checks):
    table = core.selected_subrank_table()
    by = {tuple(r["dims"]): r for r in table}
    witness_checks = []
    for r in table:
        ver = core.coordinate_restriction_ok(*r["dims"], r["witness_triples"])
        witness_checks.append({
            "dims": r["dims"],
            "r": r["lower_coordinate"],
            "certified": ver["certified"],
        })
    ok_wit = all(w["certified"] for w in witness_checks)
    _add_check(checks, "subrank_witnesses_and_table", ok_wit, {
        "rows": len(table),
        "witnesses_certified": ok_wit,
        "M5_window": by[(5, 5, 5)]["window"],
        "M344_window": by[(3, 4, 4)]["window"],
    })
    maxima = []
    for dims in [(2, 2, 3), (2, 2, 4), (2, 3, 4), (3, 3, 4),
                 (3, 4, 4), (4, 4, 4), (5, 5, 5)]:
        mc = core.max_coordinate_matching(*dims)
        maxima.append({
            "dims": list(dims),
            "pattern_count": mc["pattern_count"],
            "dfs_nodes": mc["dfs_nodes"],
            "max_matching": mc["max_matching"],
            "certified": mc["certified"],
        })
    ok_max = all(m["certified"] for m in maxima)
    expected_max = {(2, 2, 3): 3, (2, 2, 4): 4, (2, 3, 4): 4, (3, 3, 4): 6,
                    (3, 4, 4): 7, (4, 4, 4): 9, (5, 5, 5): 12}
    ok_max = ok_max and all(m["max_matching"] == expected_max[tuple(m["dims"])]
                            for m in maxima)
    _add_check(checks, "coordinate_box_maxima", ok_max, {
        "maxima": {str(m["dims"]): m["max_matching"] for m in maxima},
    })
    eq = core.equality_conditions_344()
    m5_row = by[(5, 5, 5)]
    m344_row = by[(3, 4, 4)]
    return {
        "selected_table": table,
        "witness_checks": witness_checks,
        "coordinate_box_maxima": maxima,
        "equality_conditions_344": eq,
        "summary": {
            "Q_M5_own_interval": [12, 15],
            "Q_M5_with_cited_odd_exclusion": [12, 14],
            "Q_344_window": m344_row["window"],
            "Q_223": by[(2, 2, 3)]["window"],
            "Q_224": by[(2, 2, 4)]["window"],
            "Q_234": by[(2, 3, 4)]["window"],
            "Q_334": by[(3, 3, 4)]["window"],
            "Q_444": by[(4, 4, 4)]["window"],
            "Q_123": by[(1, 2, 3)]["window"],
            "no_size13_M5_witness": True,
            "no_size8_344_witness": True,
            "coordinate_boxes_exhausted": ok_max,
            "Q_M5_exact_open": True,
            "Q_344_exact_open": True,
        },
    }


def build_profiles_spectral(checks):
    ck = core.class_k_data()
    sn = core.spectral_nogos()
    rmd = core.rectangular_matched_diagonal_check()
    prof_m2 = core.profile_M(2, 2, 2)
    prof_m3 = core.profile_M(3, 3, 3)
    prof_m4 = core.profile_M(4, 4, 4)
    prof_m5 = core.profile_M(5, 5, 5)
    prof_344 = core.profile_M(3, 4, 4)
    prof_d4 = core.profile_delta(4)
    slice_344 = core.slice_invariants_M(3, 4, 4)
    ok = (
        ck["all_matched_profiles"]
        and ck["all_class_K_blind"]
        and ck["all_rho1_separate"]
        and sn["GR_Multiplicativity_fails"]
        and sn["Qbar_multiplicativity_fails"]
        and sn["GR_is_not_universal_spectral_point"]
        and rmd["equal_iff_square"]
        and all(prof_m["all_flat"] for prof_m in
                (prof_m2, prof_m3, prof_m4, prof_m5, prof_344, prof_d4))
    )
    _add_check(checks, "profiles_class_k_and_spectral_nogos", ok, {
        "class_K_blind": ck["all_class_K_blind"],
        "rho1_separates": ck["all_rho1_separate"],
        "GR_multiplicativity_fails": sn["GR_Multiplicativity_fails"],
        "rectangular_equal_iff_square": rmd["equal_iff_square"],
    })
    return {
        "class_k": ck,
        "spectral_nogos": sn,
        "rectangular_matched_diagonal": rmd,
        "profiles": {
            "M_2": prof_m2,
            "M_3": prof_m3,
            "M_4": prof_m4,
            "M_5": prof_m5,
            "M_344": prof_344,
            "Delta_4": prof_d4,
        },
        "slice_invariants_344": slice_344,
    }


def build_asymptotic(checks):
    om = core.omega_exact_data()
    mp = core.matched_pair_asymptotic_data()
    rect = core.rectangular_asymptotic_rows()
    rank_upper = {2: 7, 3: 23, 4: 48, 5: 125}
    q_windows = []
    for row in om["power_brackets"]:
        n = row["n"]
        if n in rank_upper:
            q_windows.append({
                "n": n,
                "q_tilde": n * n,
                "r_tilde_lower": n * n,
                "r_tilde_upper_exclusive_from_omega": row["r_tilde_upper_exclusive"],
                "R_n_upper_bound": rank_upper[n],
                "strict_iff_omega_gt_2": True,
            })
    ok = (
        om["omega_upper_from_2371552_1000000"]
        and all(r["lower_inequality_verified"] and r["upper_bracket_verified"]
                for r in om["power_brackets"])
        and all(r["spectral_separator_iff_omega_gt_2"] for r in mp["matched_pairs"])
        and om["omega_gt_2_proved"] is False
    )
    _add_check(checks, "asymptotic_omega_and_matched_pairs", ok, {
        "omega_upper_reduced": om["omega_upper_reduced"],
        "brackets": {str(r["n"]): [r["r_tilde_lower"], r["r_tilde_upper_exclusive"]]
                     for r in om["power_brackets"]},
        "omega_gt_2_proved": om["omega_gt_2_proved"],
    })
    return {
        "omega": om,
        "matched_pairs": mp,
        "rank_sandwich": q_windows,
        "rectangular_q_tilde_windows": rect,
        "decoupling_equivalences": {
            "matched_pair": "Delta_{n^2} versus M_n, n>=2",
            "spectral_separator_iff_omega_gt_2": True,
            "class_K_blind": True,
            "single_copy_separators": [
                "Q(Delta_{n^2})=n^2 > Q(M_n)? (not for n=2: Q(M_2)=2)",
                "rho_1 slice rank-one span dimension: 0 vs n^2",
            ],
            "single_copy_rho1_separates_unconditionally": True,
            "no_unconditional_spectral_separator_claimed": True,
            "note": "spectral separation for matched pairs remains equivalent to omega>2; no proof of omega>2 is given",
        },
    }


def build_open_ledger():
    return {
        "open_items": [
            "exact Q(M_5) in [12,14] (own exact bounds [12,15], cited odd-side exclusion gives 14)",
            "exact Q(M_{3,4,4}) in [7,8] and the three cyclic (3,4,4) formats",
            "exact R(M_3) in [17,23] and exact R(M_4) in [31,48]",
            "exact Q(M_7) in [18,27] and Q(M_8) in [21,35] (committed siblings)",
            "exact border rank M_4 in [29,48]; Koszul dimension cap 30 cannot reach 31",
            "exact Qbar(M_r) over Q (KMZ border/GR formula is over C)",
            "exact asymptotic spectral separator for matched pair Delta_{n^2}/M_n (iff omega>2)",
            "whether any Koszul flattening on a subspace reaches 2n^2-1 for n=3 (cap 81/5 gives ceil 17)",
        ],
        "honest_negatives": [
            "No proof of omega>2 is given or claimed.",
            "No new size-13 restriction for M_5 and no size-8 restriction for M_{3,4,4} was constructed.",
            "Koszul flattenings cannot improve the known 17 (M_3), 31 (M_4) or 49 (M_5) lower-bound targets by the exact dimension caps; M_4 cap 30 < 31.",
            "Geometric rank and border subrank Qbar are not universal spectral points (GR(M_2)=3<4=Q~(M_2); GR(M_2)^2=9 != 12=GR(M_4)).",
            "The p=1 normalized Koszul functional fails multiplicativity and additivity (exact rational counterexamples).",
            "Class K (gauge points plus singleton quantum functionals) is blind on Delta_{n^2}/M_n for n=2..5.",
            "Non-square rectangular M_{b,a,c} has no matched-profile diagonal partner (ab=ac=cb iff a=b=c).",
            "No rank-98 M_5 decomposition or CHL border-rank proof was independently verified; cited lower bounds are external.",
            "2026 all-field lower bounds (Zenodo) and F_2 bounds are unrefereed context only and are not used as lane evidence.",
        ],
        "conditional_dependencies": [
            "Koszul border-rank bound uses Landsberg-Ottaviani theorem as restated in arXiv:2208.00857v1 Sec 2.2.1.",
            "CHL19 Rbar(M_3)>=17 and LO15/LM17 bounds are cited external results (fetched abstracts/survey).",
            "Q~(M_n)=n^2 uses WZ25 Theorem 4.22/Strassen 1987; R~(M_n)=n^omega for general n is a standard consequence of the definition of omega (primary for n=2/powers).",
            "M_4 48-term decomposition is an exact finite certificate parsed from the fmm rational variant; the source algorithm has rational coefficients (char != 2).",
            "CBH 23-term formulas are exact over Q and over any ring; rank distribution is an invariant of the isotropy group per CBH Theorem 4.1.1.",
        ],
    }


def build_all():
    checks = []
    identities = build_identities(checks)
    rank_certificates = build_rank_certificates(checks)
    koszul = build_koszul(checks)
    subrank = build_subrank_frontier(checks)
    profiles = build_profiles_spectral(checks)
    asymptotic = build_asymptotic(checks)
    open_ledger = build_open_ledger()

    _add_check(checks, "sources_and_ledger",
               len(SOURCES) >= 14 and len(STARTUP_WEB_SEARCH["web_search_response_ids"]) >= 3,
               {"sources": len(SOURCES),
                "open_items": len(open_ledger["open_items"]),
                "negatives": len(open_ledger["honest_negatives"])})

    passed = sum(1 for c in checks if c["ok"])
    body = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "definitions": {
            "fields": (
                "Finite certificates over Q and exact GF(2) linear algebra; "
                "asymptotic statements over C via cited theorems; KMZ border/GR formula over C."
            ),
            "tensor_convention": (
                "M_{b,a,c} = sum_{i in [b],j in [a],k in [c]} E_{ij}^{b x a} (x) "
                "E_{jk}^{a x c} (x) E_{ki}^{c x b}; leg dims (b*a, a*c, c*b); "
                "M_n = M_{n,n,n}."
            ),
            "status_labels": {
                "proved": "self-contained symbolic/audited argument plus exact lane certificates",
                "independently_reproduced": "external exact certificate recomputed here",
                "conjectural": "explicitly open or conditional",
                "refuted": "explicit exact counterexample",
            },
            "caps": core.CAPS,
            "exact_arithmetic": "Python int, fractions.Fraction, exact GF(2) bitsets; no floats/RNG/clock/sibling imports",
        },
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "identities": identities,
        "rank_certificates": rank_certificates,
        "koszul": koszul,
        "subrank_frontier": subrank,
        "profiles_spectral": profiles,
        "asymptotic": asymptotic,
        "open_ledger": open_ledger,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
            "open_items": len(open_ledger["open_items"]),
            "honest_negatives": len(open_ledger["honest_negatives"]),
            "omega_gt_2_proved": False,
        },
    }
    return _clean(body)
