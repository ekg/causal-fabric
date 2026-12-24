"""Sections, provenance and exact checks for Round-18 Wave-9 lane `round18_mm_higher`.

All numeric content is exact (integers, rational strings, booleans); there is
no floating point, randomness, wall-clock value or sibling-lane import.
Bounded finite computations certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction

from . import core

LANE = "round18_mm_higher"
OWNER = "round18-mm-higher"
ROUND = 18
PREFIX = "R18MMH-"

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": [
        "my0zt91faeeelo",  # Koszul/LO, WZ25 Thm 4.22, KMZ formula, omega 2.371552
        "my0zt9nzlyriuz",  # CLVW Prop 15, CHL19, quadratic exact subrank, DPS 48
    ],
    "fetch_content_response_ids": [
        "my0ztcqdnolmiy",  # arXiv:2002.09472 KMZ20 abstract (v3)
        "my0ztcwn6r4e0f",  # arXiv:1112.6007 Landsberg-Ottaviani abstract
        "my0ztcmpjm22in",  # arXiv:2307.07970v2 VVWXZ24 abstract (omega <= 2.371552)
        "my0ztd1ji8lzx7",  # arXiv:2506.13242v7 DPS rational 48-term abstract
        "my0zteuhj31ywe",  # arXiv:1911.07981v1 CHL19 abstract (Rbar(M_3)>=17)
        "my0ztepq6xbisk",  # arXiv:1809.08185v3 CLVW20 abstract
        "my0ztfdukgvja8",  # hexagon 2612.04515v1 via r.jina.ai proxy
        "my0zth7qghvrbe",  # Wigderson-Zuiddam 2025 final PDF (Theorem 4.22)
        "my0ztixprdtgm1",  # arXiv:2611.34664v1 VZ26 abstract (interval)
        "my0ztlcmhuq4bp",  # arXiv:math/0407224v3 Landsberg border rank M_2 = 7
    ],
    "failed_fetches": [
        "direct fetch https://hexagonmath.org/2612.04515v1 failed: "
        "getaddrinfo EAI_AGAIN hexagonmath.org (same failure as committed "
        "sibling audit); text retrieved via https://r.jina.ai/ proxy"
    ],
    "note": (
        "web_search/fetch_content executed before lane files were finalized; "
        "automated search summaries were never used as primary evidence."
    ),
}

SOURCES = [
    {
        "id": "VVWXZ24",
        "title": "New Bounds for Matrix Multiplication: from Alpha to Omega",
        "authors": "Virginia Vassilevska Williams, Yinzhan Xu, Zixuan Xu, Renfei Zhou",
        "venue": "SODA 2024; arXiv:2307.07970v2 (4 Nov 2023)",
        "url": "https://arxiv.org/abs/2307.07970",
        "doi": "10.1137/1.9781611977912.134",
        "theorem": "Abstract: omega <= 2.371552, alpha >= 0.321334",
        "response_id": "my0ztcmpjm22in",
        "use": "exact rational omega upper 2371552/1000000 = 74111/31250; only to certify 2^omega < 6,7 and n^omega brackets; no omega>2 claim",
    },
    {
        "id": "KMZ20",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "venue": "Discrete Analysis 2023:1, DOI 10.19086/da.73322; CCC 2020 LIPIcs 169 Art. 35; arXiv:2002.09472v3 (26 Apr 2023)",
        "url": "https://arxiv.org/abs/2002.09472",
        "doi": "10.19086/da.73322",
        "theorem": "Abstract; Theorems 1/2/3 (body 4.1/5.1/6.1): Qbar(<e,h,l>)=GR(<e,h,l>)=eh-floor((e+h-l)^2/4) (e+h>=l), square ceil(3m^2/4), over algebraically closed fields",
        "response_id": "my0ztcqdnolmiy",
        "use": "GR/Qbar values GR(M_2)=3, GR(M_4)=12 for spectral no-go; Qbar_C(M_2)=3; field caveat recorded",
    },
    {
        "id": "WZ25",
        "title": "Asymptotic spectra: theory, applications and extensions",
        "authors": "Avi Wigderson, Jeroen Zuiddam",
        "venue": "Bull. Amer. Math. Soc., author final PDF dated 5 Aug 2025; DOI 10.1090/bull/1880",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "doi": "10.1090/bull/1880",
        "theorem": "Theorem 4.22 (Strassen [Str87]): for every m in N, Q~(MM_m)=m^2, in particular Q~(MM_2)=4; direct-sum Theorem 4.13; Lemma 4.14; omega bounds 2 <= omega < 2.371339 and open omega=2 vs omega>2 (pp. 59-60)",
        "response_id": "my0zth7qghvrbe",
        "use": "Q~(M_n)=n^2 exact; asymptotic spectrum facts; matches committed sibling citations",
    },
    {
        "id": "LO15",
        "title": "New lower bounds for the border rank of matrix multiplication",
        "authors": "Joseph M. Landsberg, Giorgio Ottaviani",
        "venue": "Theory of Computing 11 (2015) 285-298, DOI 10.4086/toc.2015.v011a011; arXiv:1112.6007v3 (2 Jun 2013)",
        "url": "https://arxiv.org/abs/1112.6007",
        "doi": "10.4086/toc.2015.v011a011",
        "theorem": "Abstract/main theorem: border rank of n x n matrix multiplication >= 2n^2 - n via new equations for secant varieties (Koszul flattenings)",
        "response_id": "my0ztcwn6r4e0f",
        "use": "Koszul border-rank lower-bound framework; benchmark 2n^2-n against exact dimension caps",
    },
    {
        "id": "CHL19",
        "title": "New lower bounds for matrix multiplication and the 3x3 determinant",
        "authors": "Austin Conner, Alicia Harper, Joseph M. Landsberg",
        "venue": "Forum of Mathematics, Pi 11 (2023) e17, DOI 10.1017/fmp.2023.14; arXiv:1911.07981v1 (18 Nov 2019)",
        "url": "https://arxiv.org/abs/1911.07981",
        "doi": "10.1017/fmp.2023.14",
        "theorem": "Abstract: (ii) Rbar(M_<223>)=10, Rbar(M_<233>)=14; (iii) Rbar(M_3) >= 17; (i) hand-checkable proof Rbar(M_2)=7",
        "response_id": "my0zteuhj31ywe",
        "use": "cited lower Rbar(M_3)>=17; border-rank brackets unchanged",
    },
    {
        "id": "DPS25",
        "title": "A non-commutative algorithm for multiplying 4x4 matrices using 48 non-complex multiplications",
        "authors": "Jean-Guillaume Dumas, Clement Pernet, Alexandre Sedoglavic",
        "venue": "arXiv:2506.13242v7 (27 Jul 2026; v1 16 Jun 2025)",
        "url": "https://arxiv.org/abs/2506.13242",
        "doi": "10.48550/arXiv.2506.13242",
        "theorem": "Abstract: algorithm requiring 48 multiplications with rational coefficients, valid over any ring except characteristic 2; improves the 49 multiplications from two levels of Strassen",
        "response_id": "my0ztd1ji8lzx7",
        "use": "cited rank upper R(M_4)<=48; rank-product catalogue and omega candidate log_4(48)",
    },
    {
        "id": "CLVW20",
        "title": "Tensor network representations from the geometry of entangled states",
        "authors": "Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H. Werner",
        "venue": "SciPost Phys. 9, 042 (2020), DOI 10.21468/SciPostPhys.9.3.042; arXiv:1809.08185v3",
        "url": "https://arxiv.org/abs/1809.08185",
        "doi": "10.21468/SciPostPhys.9.3.042",
        "theorem": "Proposition 15 (quoted via committed audit sibling text): MaMu_n(3) does not restrict to GHZ_{n^2-n+1}(3); at n=2, Q(M_2)<=2 with strict gap to border subrank 3",
        "response_id": "my0ztepq6xbisk",
        "use": "provenance/context for Q(M_2)=2 (independent of our witness/int-refinement); no priority claim",
    },
    {
        "id": "HEXAGON26",
        "title": "A quadratic bound for the exact subrank of matrix multiplication",
        "authors": "George Vengrovski (submitting contributor; AI-generated, OpenAI Codex, no separate human verification reported)",
        "venue": "hexagon:2612.04515v1, 20 Dec 2026, 7 pages (unrefereed)",
        "url": "https://hexagonmath.org/2612.04515v1",
        "doi": "",
        "theorem": "Abstract: rectangular bound (a+1)bc/(b+c) over every field; square r(r+1)/2 with equality precisely at r=1,3; odd-side exclusion; Q_4=9 over every field; reproduces separation of exact and border subrank over C",
        "response_id": "my0ztfdukgvja8",
        "use": "cited source of quadratic/integer-refinement bound (audited in committed round18_mm_rank_sandwich); our lane re-verifies all arithmetic consequences; direct fetch DNS failed, proxy fetch used; unrefereed caveat",
    },
    {
        "id": "LANDSBERG06",
        "title": "The border rank of the multiplication of two by two matrices is seven",
        "authors": "Joseph M. Landsberg",
        "venue": "J. Amer. Math. Soc. 19(2) (2006) 447-459; arXiv:math/0407224v3 (5 Apr 2006)",
        "url": "https://arxiv.org/abs/math/0407224",
        "doi": "10.48550/arXiv.math/0407224",
        "theorem": "Title theorem: M_2 is not in the sixth secant variety (border rank 7); Theorem 4.1: rank M_A >= 2 dim A - 1 for a simple algebra A",
        "response_id": "my0ztlcmhuq4bp",
        "use": "cited Rbar(M_2)=R(M_2)=7 and elementary rank lower bound; used in the M_2 invariant chain",
    },
    {
        "id": "VZ26",
        "title": "The asymptotic spectrum of tensors is connected",
        "authors": "Peter Vrana, Jeroen Zuiddam (authors per committed sibling text; arXiv submitter J. Zuiddam)",
        "venue": "arXiv:2611.34664v1 (25 Nov 2026), unrefereed",
        "url": "https://arxiv.org/abs/2611.34664",
        "doi": "10.48550/arXiv.2611.34664",
        "theorem": "Abstract/Theorem 1.1: asymptotic spectrum evaluated at any fixed tensor of order k>=3 is a closed interval [Q~(T),R~(T)]",
        "response_id": "my0ztixprdtgm1",
        "use": "interval form of matched-pair spectral gap; unrefereed 2026 preprint caveat",
    },
    {
        "id": "STRASSEN69",
        "title": "Gaussian elimination is not optimal",
        "authors": "Volker Strassen",
        "venue": "Numerische Mathematik 13 (1969) 354-356",
        "url": "https://doi.org/10.1007/BF02165411",
        "doi": "10.1007/BF02165411",
        "theorem": "7-term decomposition of 2x2 matrix multiplication",
        "response_id": "",
        "use": "rebuilt and verified exactly coefficient-wise in core.strassen_m2_check; Kronecker square gives 49-term M_4 certificate",
    },
    {
        "id": "LADERMAN76",
        "title": "A noncommutative algorithm for multiplying 3x3 matrices using 23 multiplications",
        "authors": "Julian D. Laderman",
        "venue": "Bull. Amer. Math. Soc. 82(1) (1976) 126-128, DOI 10.1090/S0002-9904-1976-13988-2; explicit formulas transcribed in CBH arXiv:1108.2830v3 Sec. 2.4",
        "url": "https://doi.org/10.1090/S0002-9904-1976-13988-2",
        "doi": "10.1090/S0002-9904-1976-13988-2",
        "theorem": "23-multiplication scheme for 3x3 matrices (exact rank upper R(M_3)<=23)",
        "response_id": "",
        "use": "cited rank upper R(M_3)<=23 (verified inside committed round18_mm_frontier2; not re-fetched or re-verified here)",
    },
    {
        "id": "STRASSEN87",
        "title": "Relative bilinear complexity and matrix multiplication",
        "authors": "Volker Strassen",
        "venue": "J. Reine Angew. Math. 375/376 (1987) 406-443",
        "url": "https://eudml.org/doc/152921",
        "doi": "10.1515/crll.1987.375-376.406",
        "theorem": "Q~(MM_m)=m^2 for every m (quoted via WZ25 Theorem 4.22)",
        "response_id": "",
        "use": "asymptotic subrank endpoint, cited through WZ25; original 1987 text not fetched",
    },
    {
        "id": "SIBLINGS_READONLY",
        "title": "Committed Round-18 sibling texts read only as text/JSON/TSV (never imported or edited)",
        "authors": "committed lanes",
        "venue": "experiments/round18_mm_frontier2, round18_mm_rank_sandwich, round18_mm_decouple, round18_mm_connection, round18_mm_audit, round18_coherent_n6, round18_algebraic_asymptotic",
        "url": "local committed files",
        "doi": "",
        "theorem": "cited values: Q(M_5) in [12,14], Q(M_{3,4,4}) in [7,8], R(M_3) in [17,23], R(M_4) in [31,48], Koszul subspace certificates 6/15/28/45/21, rank-48/23 certificates, committed exhaustive coordinate maxima 2/6/9/12 and 7",
        "response_id": "",
        "use": "cited context and verification targets; lane independently recomputes all new finite certificates and bounds",
    },
]


def _clean(obj):
    if isinstance(obj, Fraction):
        return core.frac_str(obj)
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def _add_check(checks, name, ok, details):
    checks.append({"name": name, "ok": bool(ok), "details": _clean(details)})


# ---------------------------------------------------------------------------


def build_structural(checks):
    kr = [core.kronecker_mm_check(*spec)
          for spec in [(2, 2, 2, 2, 2, 2), (2, 2, 2, 3, 4, 4),
                       (3, 3, 3, 3, 3, 3)]]
    std = []
    for r in range(2, 9):
        w = core.standard_square_matching(r)
        cert = core.verify_coordinate_matching(r, r, r, w)
        std.append({
            "r": r,
            "size": len(w),
            "expected": 2 if r == 2 else 3 * (r - 1),
            "certified": cert["certified"],
            "surviving_terms": cert["surviving_terms"],
        })
    ok = all(x["equal"] for x in kr) and all(x["certified"] for x in std)
    _add_check(checks, "structural_identities_and_matchings", ok, {
        "kronecker": kr,
        "square_matchings": std,
    })
    return {"kronecker": kr, "square_matchings": std}


def build_rank(checks):
    stras = core.strassen_m2_check()
    m4sq = core.kronecker_square_m4_check()
    prod_rows = core.rank_product_upper_table()
    omega_cands = core.omega_rank_product_candidates()
    omega_red = core.omega_upper_reduction_check()
    chain = core.m2_invariant_chain()
    ok_product = all(r["improves_naive"] for r in prod_rows if r["product_upper"] is not None)
    ok_cands = all(r["lower_checked"] and r["upper_checked"] for r in omega_cands)
    ok = (stras["equal_to_M2"] and stras["terms"] == 7
          and m4sq["equal_to_M4"] and m4sq["terms"] == 49
          and ok_product and ok_cands and chain["asymptotic_rank_below_rank"])
    _add_check(checks, "strassen_square_rank_product_and_omega_candidates", ok, {
        "strassen": stras,
        "m4_square": m4sq,
        "omega_reduction": omega_red,
        "m2_chain": chain,
    })
    return {
        "strassen_M2": stras,
        "kronecker_square_M4": m4sq,
        "rank_product_upper_table": prod_rows,
        "omega_rank_product_candidates": omega_cands,
        "omega_reduction": omega_red,
        "m2_invariant_chain": chain,
    }


def build_koszul(checks):
    cap_sq = core.koszul_cap_square_verification(
        core.CAPS["square_koszul_cap_bruteforce_n"])
    cap_cat = core.koszul_cap_catalogue()
    m2cert = core.m2_certificate_search()
    ftab = core.koszul_functional_table()
    ok_cap = cap_sq["all_match"] and all(
        r["match"] for r in cap_sq["rows"]
    )
    ok_cert = (m2cert["certifies_Rbar_at_least"] == 6
               and m2cert["full_min_dim_rank"]
               and m2cert["min_matrix_dim"] == 12)
    ok_ftab = ftab["p0_is_gauge"] and ftab["p1_p2_not_spectral"]
    ok = ok_cap and ok_cert and ok_ftab
    _add_check(checks, "koszul_caps_closed_form_certificate_and_functionals", ok, {
        "square_cap_all_match": cap_sq["all_match"],
        "m2_certificate_bound": m2cert["certifies_Rbar_at_least"],
        "functional_p0_gauge": ftab["p0_is_gauge"],
        "functional_p1_p2_not_spectral": ftab["p1_p2_not_spectral"],
    })
    return {
        "square_cap_closed_form": cap_sq,
        "cap_catalogue": cap_cat,
        "m2_subspace_certificate_search": m2cert,
        "koszul_functional_table": ftab,
    }


def build_quadratic(checks):
    qa = core.quadratic_asymptotic_check()
    _add_check(checks, "quadratic_bound_asymptotic_equals_gauge", qa["all_ok"], {
        "formats": len(qa["rows"]),
        "all_ok": qa["all_ok"],
    })
    return qa


def build_subrank(checks):
    comp = core.composite_square_table()
    rect = core.rectangular_subrank_table()
    ok_comp = all(r["lower_improves_naive"] for r in comp
                  if r["n"] not in (2, 3, 4, 5, 6, 7, 8, 10))
    ok_rect = all(r["witness_certified"] for r in rect["direct"]) and \
        all(r["witness_certified"] for r in rect["products"])
    ok_new_exact = any(r["dims"] == [2, 3, 5] and r["exact"] for r in rect["direct"]) and \
        any(r["dims"] == [2, 4, 5] and r["exact"] for r in rect["direct"]) and \
        any(r["dims"] == [3, 3, 5] and r["window"] == [6, 7] for r in rect["direct"]) and \
        any(r["dims"] == [3, 4, 4] and r["window"] == [7, 8] for r in rect["direct"])
    _add_check(checks, "subrank_composite_and_rectangular_windows",
               ok_comp and ok_rect and ok_new_exact, {
                   "composite_rows": len(comp),
                   "rect_direct_rows": len(rect["direct"]),
                   "rect_product_rows": len(rect["products"]),
                   "new_exact_values_ok": ok_new_exact,
               })
    return {"composite_square_table": comp, "rectangular_subrank_table": rect}


def build_spectral(checks):
    prof = core.profile_table(core.CAPS["profile_n"])
    ck = core.class_k_table(core.CAPS["profile_n"])
    ng = core.spectral_nogo_table()
    ok = (all(r["profiles_match"] for r in prof)
          and all(r["class_K_blind"] and r["maxrank_separates"]
                  and r["rho1_separates"] and r["balanced_M"] for r in ck)
          and ng["GR_not_universal_spectral_point"]
          and not ng["maxrank_axioms"]["normalized"]
          and not ng["rho1_axioms"]["monotone"])
    _add_check(checks, "profiles_class_k_blindness_and_spectral_nogos", ok, {
        "profile_rows": len(prof),
        "class_k_rows": len(ck),
        "GR_nogo": ng["GR_not_universal_spectral_point"],
    })
    return {"profiles": prof, "class_k": ck, "spectral_nogos": ng}


def build_asymptotic(checks):
    arows = core.asymptotic_rank_rows([2, 3, 4, 5, 6, 8, 9, 16, 25, 64, 81])
    rect = core.rectangular_asymptotic_windows()
    ledger = core.conditional_equivalence_ledger()
    ok = (all(r["upper_checked"] and r["minimality_checked"] for r in arows)
          and all(r["window"][0] <= r["window"][1] for r in rect)
          and ledger["omega_gt_2_proved"] is False)
    _add_check(checks, "asymptotic_sandwiches_and_omega2_equivalence", ok, {
        "rank_rows": len(arows),
        "rect_windows": len(rect),
        "omega_gt_2_proved": ledger["omega_gt_2_proved"],
    })
    return {"asymptotic_rank_rows": arows,
            "rectangular_asymptotic_windows": rect,
            "conditional_equivalence": ledger}


def build_open_ledger():
    return {
        "target_sharpening_status": [
            {"target": "Q(M_5)", "committed_window": [12, 14],
             "lane_status": "unchanged; own exact lower witness 12 and own int-refinement upper 15; no size-13 witness found"},
            {"target": "Q(M_{3,4,4})", "committed_window": [7, 8],
             "lane_status": "unchanged; own clean matching of size 7 verified; bounded search found no size-8 coordinate witness"},
            {"target": "R(M_3)", "committed_window": [17, 23],
             "lane_status": "unchanged; Koszul cap ceil 17 cannot improve the cited 17; no new 23-term algorithm"},
            {"target": "R(M_4)", "committed_window": [31, 48],
             "lane_status": "unchanged; Koszul cap 30 < 31; no new 48-term algorithm"},
            {"target": "squared/composite formats", "committed_window": "mixed",
             "lane_status": "improved lower bounds via tensor-power supermultiplicativity (see subrank tables)"},
        ],
        "new_results": [
            "Closed-form Koszul dimension cap for square M_n: 2n^2-2 (n even), 2n^4/(n^2+1) (n odd); strictly below 2n^2-1 for even n and ceiling equal to 2n^2-1 for odd n",
            "Exact asymptotic identity: the quadratic/integer-refinement bound degenerates to the min-cut gauge point min(ab,ac,bc) = abc/max(a,b,c) as powers grow",
            "Exhaustively found 0/1 projection certifying Rbar(M_2) >= 12/2 = 6 (mask search over 4096 matrices, 2520 full-rank, max rank 12)",
            "Improved composite/squared subrank lower bounds: Q(M_9)>=36, Q(M_16)>=81, Q(M_25)>=144, Q(M_64)>=729, Q(M_32)>=189, etc.",
            "New exact side-5/6 rectangular values: Q(2,2,5)=4, Q(2,2,6)=4, Q(2,3,5)=5, Q(2,3,6)=6, Q(2,4,5)=6; new open window Q(3,3,5) in [6,7]",
            "New squared rectangular windows by product matchings: (4,4,9) [9,13], (4,9,16) [16,28], (9,9,16) [36,57], (9,16,16) [49,80], (6,8,8) [14,27], (8,8,12) [27,42], (9,12,16) [42,68]",
            "Candidate invariant no-gos: maxrank not normalized (maxrank(Delta_r)=1), rho_1 not monotone (Delta_2 <= M_2, 2>0), normalized Koszul ratios rho_p (p=1,2) fail multiplicativity/additivity, GR/Qbar not spectral",
            "Rank-product lower candidate refuted: R~(M_2)=2^omega < 7=R(M_2) (exact integer comparison), and R(M_4)<=48<49=R(M_2)^2 (cited 48)",
        ],
        "open_items": [
            "omega>2 (no proof given or claimed)",
            "exact Q(M_5) in [12,14] (own unconditional [12,15]); exact Q(M_{3,4,4}) in [7,8]",
            "exact R(M_3) in [17,23], R(M_4) in [31,48], border ranks Rbar(M_3) in [17,23], Rbar(M_4) in [29,48]",
            "exact Q(M_{3,3,5}) in [6,7]; exact Q of squared/composite formats in the listed windows",
            "exact Qbar(M_n) over Q (KMZ formula is over C)",
            "exact Q~(M_{b,a,c}) for non-square rectangular formats (windows only)",
            "existence of a universal spectral point separating any matched flat pair Delta_{n^2}/M_n (equivalent to omega>2 for n=2^k)",
            "any Koszul flattening on a subspace exceeding the exact dimension caps (the caps are upper bounds, not attained for n>=3 except small n)",
            "tightness of the quadratic bound equality classification for general odd r>=7 (cited odd-side exclusion is hand-audited in a sibling lane, unrefereed source)",
        ],
        "honest_negatives": [
            "No proof of omega>2; all asymptotic strict gaps Q~(M_n)<R~(M_n) are conditional on omega>2",
            "No sharpening of Q(M_5), Q(M_{3,4,4}), R(M_3) or R(M_4) beyond committed windows",
            "Koszul dimension cap for M_4 is 30 < 31, so single Koszul flattenings cannot prove the rank lower bound 31; M_3 ceiling 17, M_5 ceiling 49 cannot strictly improve those integer bounds",
            "The exact Koszul cap is an upper bound on what a single Koszul flattening can certify; it is not attained for n>=3 in our subspace searches",
            "Bounded coordinate DFS searches certify finite witnesses/maxima on declared small formats only; no finite search is promoted to an asymptotic theorem",
            "Quadratic/integer-refinement bounds are cited from committed sibling text tracing to the unrefereed AI-generated hexagon note; lane re-verifies arithmetic consequences only",
            "Rank upper bounds R(M_3)<=23 and R(M_4)<=48 are cited external certificates (Laderman/CBH, DPS), not re-derived here",
            "KMZ border-subrank/geometric-rank formula and Landsberg/CHL border-rank lower bounds are cited external theorems over C",
            "Unrefereed 2026 preprints (VZ26, Hexagon note, DPS) and search-index summaries are flagged; direct hexagon fetch failed (DNS EAI_AGAIN)",
        ],
        "conditional_dependencies": [
            "Quadratic bound (a+1)bc/(b+c) and integer refinement: committed round18_mm_rank_sandwich audit of hexagon:2612.04515v1; used for all Q upper bounds and exact Q values",
            "Q~(M_n)=n^2: WZ25 Theorem 4.22 / Strassen 1987 (fetched WZ25 PDF)",
            "R~(M_n)=n^omega for general n: standard consequence of the definition; exact only for n=2^k (tensor-power homogeneity)",
            "omega <= 74111/31250: VVWXZ24 abstract (fetched); later 2026 context bounds exist but are not used",
            "GR/Qbar formula over C: KMZ20 Theorem 3/6.1 (fetched abstract; formula quoted through committed sibling text)",
            "Rbar(M_3)>=17: CHL19 abstract (fetched); Landsberg rank/border bounds (fetched)",
            "Spectral interval [Q~(T),R~(T)]: VZ26 Theorem 1.1 (unrefereed 2026 preprint, fetched abstract)",
        ],
    }


def build_all():
    checks = []
    structural = build_structural(checks)
    rank = build_rank(checks)
    koszul = build_koszul(checks)
    quadratic = build_quadratic(checks)
    subrank = build_subrank(checks)
    spectral = build_spectral(checks)
    asymptotic = build_asymptotic(checks)
    open_ledger = build_open_ledger()

    _add_check(checks, "sources_and_ledger",
               len(SOURCES) >= 12
               and len(STARTUP_WEB_SEARCH["web_search_response_ids"]) >= 2
               and len(open_ledger["open_items"]) >= 6,
               {"sources": len(SOURCES),
                "open_items": len(open_ledger["open_items"]),
                "honest_negatives": len(open_ledger["honest_negatives"])})

    passed = sum(1 for c in checks if c["ok"])
    body = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "definitions": {
            "fields": (
                "Finite certificates over Q and exact GF(2) linear algebra; "
                "quadratic/asymptotic/spectral statements over C via cited theorems; "
                "KMZ border/GR formula over algebraically closed fields."
            ),
            "tensor_convention": (
                "M_{b,a,c} = sum_{i in [b],j in [a],k in [c]} E_{ij}^{b x a} (x) "
                "E_{jk}^{a x c} (x) E_{ki}^{c x b}; leg dims (b*a, a*c, c*b); "
                "M_n = M_{n,n,n}; Delta_r = <r>_3."
            ),
            "restriction": "S <= T iff S = (A_1 (x) ... (x) A_k) T; Q = max r with <r>_3 <= T; R = min rank; Q~, R~ asymptotic.",
            "koszul": (
                "K_p(T): Lambda^p A (x) B* -> Lambda^{p+1} A (x) C; a rank-one "
                "tensor has Koszul rank C(dimA-1,p); rank semicontinuity gives "
                "Rbar(T) >= rank K_p(T)/C(dimA-1,p) over C; leg-0 subspace of "
                "dimension d replaces dimA by d and divisor by C(d-1,p)."
            ),
            "status_labels": {
                "proved": "self-contained symbolic/audited argument plus exact lane certificates",
                "independently_reproduced": "external/committed exact value or certificate recomputed here",
                "conjectural": "explicitly open or conditional",
                "refuted": "explicit exact counterexample",
            },
            "caps": core.CAPS,
            "exact_arithmetic": "Python int, fractions.Fraction, exact GF(2) bitsets; no floats/RNG/clock/sibling imports",
        },
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "structural": structural,
        "rank_certificates": rank,
        "koszul": koszul,
        "quadratic_asymptotic": quadratic,
        "subrank": subrank,
        "profiles_spectral": spectral,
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
