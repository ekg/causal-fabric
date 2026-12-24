"""Assemble deterministic results and checks for ``round18_coherent_algebra``."""

from __future__ import annotations

from fractions import Fraction

from . import core

LANE = "round18_coherent_algebra"
OWNER = "round18-coherent-algebra"
ROUND = 18
PREFIX = "R18CALG-"
COMMAND = "python3 -m experiments.round18_coherent_algebra.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_coherent_algebra.py"

STARTUP_WEB_SEARCH = {
    "note": (
        "web_search and fetch_content were executed before any lane file was "
        "created or edited; direct hexagonmath.org DNS resolution failed in "
        "this environment, so the Hexagon page/PDF text was retrieved through "
        "r.jina.ai.  Response ids are recorded verbatim."
    ),
    "web_search_response_ids": [
        "my0sqp5heshvhh",
        "my0suu8oc1pq9x",
        "my0sv2jc1gxv2r",
        "my0swfkw1lrnjq",
        "my0t3ktdyvlpjb",
    ],
    "fetch_content_response_ids": [
        "my0srcra3u0kkd",
        "my0sraob3k7jqa",
        "my0swextrbpa30",
        "my0swkygiofi9x",
        "my0sv1xsptfuxp",
        "my0sv1u9tgi103",
        "my0sxjfsmcj2tx",
        "my0sx87xlrlhuj",
        "my0t3ksypw2pon",
        "my0t3mld25jxqz",
        "my0t3kmc9bc61e",
    ],
    "failed_fetches": [
        "https://hexagonmath.org/pdf/2612.04515v1 (DNS EAI_AGAIN)",
        "https://hexagonmath.org/2612.04515v1 (DNS EAI_AGAIN)",
    ],
}

SOURCES = [
    {
        "key": "CVZ18",
        "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched_url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
        "response_ids": ["my0srcra3u0kkd"],
        "used": (
            "Section 1.1 definitions of restriction, unit tensor, subrank Q, "
            "asymptotic subrank Q~; Theorem 1.1 spectral theorem; Example 1.4 "
            "gauge points; Proposition 1.6 Q~=min_phi, R~=max_phi; "
            "Definitions 2.1-2.3 and Theorem 2.4 upper support functional "
            "zeta^theta (monotone, normalized, submultiplicative, dimension "
            "bound); Proposition 2.6 filtration form; Theorem 3.30 and "
            "Corollary 3.31 (quantum functionals F_theta=F^theta are universal "
            "spectral points for theta in P_s(B), i.e. particle weights on "
            "[k]); Section 4.1 Definition 4.1 tight tensors; Corollary 5.7 "
            "asymptotic slice rank min_theta 2^{E_theta}."
        ),
        "caveat": "Preprint/version theorem numbering recorded; published JAMS version cited.",
    },
    {
        "key": "KMZ20",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "version": (
            "arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1; "
            "CCC 2020 LIPIcs 169 Article 35 DOI 10.4230/LIPIcs.CCC.2020.35"
        ),
        "doi": "10.19086/da.73322",
        "url": "https://arxiv.org/abs/2002.09472",
        "fetched_url": "https://ar5iv.labs.arxiv.org/html/2002.09472",
        "response_ids": ["my0t3ksypw2pon", "my0t3mld25jxqz"],
        "used": (
            "Theorem 1 Q(T) <= GR(T) <= SR(T); Theorem 2 border subrank <= GR; "
            "Theorem 3 Qbar(<e,h,l>) = GR(<e,h,l>) formula and consequence "
            "Q(<m,m,m>) <= Qbar(<m,m,m>) = GR = ceil(3 m^2/4).  Introduction "
            "records the prior bound Q(<m,m,m>) <= m^2 - m of Christandl-Lucia-"
            "Vrana-Werner."
        ),
        "caveat": "Theorem numbering in arXiv v3; GR is used only as context for prior upper bounds.",
    },
    {
        "key": "KLEINBERG16",
        "authors": "Robert Kleinberg",
        "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
        "version": "arXiv:1605.08416v1 (26 May 2016)",
        "doi": "10.48550/arXiv.1605.08416",
        "url": "https://arxiv.org/abs/1605.08416",
        "fetched_url": "https://arxiv.org/abs/1605.08416",
        "response_ids": ["my0t3kmc9bc61e"],
        "used": (
            "Abstract and Definition 1/Theorem 1/Section 3 as recorded in "
            "committed round17_tcsf/round17_coherent: tri-colored sum-free "
            "upper 6*C(m,floor(m/3)) and lower C(m,floor(m/3))*2^{-sqrt(16m/3)} "
            "for large m, giving asymptotic monomial constant c=2^{2H_2(1/3)}"
            "=(729/16)^{1/3} for both twisted tensors.  Used only as conditional "
            "asymptotic context; no finite lower bound in this lane relies on it."
        ),
        "caveat": "Asymptotic external premiss; finite box bounds here are exact and separate.",
    },
    {
        "key": "HEXAGON2612_04515",
        "authors": "George Vengrovski (submitting contributor; AI-generated work)",
        "title": "A quadratic bound for the exact subrank of matrix multiplication",
        "version": "hexagon:2612.04515v1, Version 1, 20 Dec 2026 (7 pages)",
        "doi": "none assigned; hexagon identifier 2612.04515v1",
        "url": "https://hexagonmath.org/2612.04515v1",
        "fetched_url": (
            "https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1 and "
            "https://r.jina.ai/https://hexagonmath.org/2612.04515v1"
        ),
        "response_ids": ["my0sxjfsmcj2tx", "my0sx87xlrlhuj"],
        "used": (
            "Same statement as our Theorem CALG-1 (quadratic bound "
            "Q(b,a,c) <= (a+1)bc/(b+c), strict even square bound, small exact "
            "values Q_2=2,Q_3=6,Q_4=9).  We independently audited and "
            "reproved the elementary dimension-counting argument from Sections "
            "2-3 in notes.md; our lane does not rely on the source's Lean "
            "archive or on its odd-side exclusion."
        ),
        "caveat": (
            "UNREFEREED AI-GENERATED PREPRINT, no human verification reported. "
            "Direct DNS fetch failed; text obtained through r.jina.ai.  Treated "
            "as a provenance pointer only; the result used here is the "
            "self-contained proof in notes.md, plus exact finite certificates."
        ),
    },
    {
        "key": "CGS23",
        "authors": "Matthias Christandl, Fulvio Gesmundo, Jeroen Zuiddam",
        "title": "A Gap in the Subrank of Tensors",
        "version": "arXiv:2212.01668v2 (24 Nov 2023); SIAM J. Applied Alg. Geom. 7(4) 742-767 (2023)",
        "doi": "10.1137/22M1543276",
        "url": "https://arxiv.org/abs/2212.01668",
        "fetched_url": "https://arxiv.org/html/2212.01668v2",
        "response_ids": ["my0swextrbpa30", "my0swkygiofi9x"],
        "used": (
            "Context only: subrank gap constants c_k=k/(k-1)^{(k-1)/k} for "
            "order k and the statement that balanced tensors satisfy "
            "Strassen's stronger lower bound (Strassen 1988 Proposition 3.6).  "
            "Not used for any upper bound or obstruction in this lane."
        ),
        "caveat": "Context only.",
    },
    {
        "key": "COMMITTED_SIBLINGS",
        "authors": "committed Round-17/18 sibling lanes (read as committed text only, never imported)",
        "title": "round18_coherent_obstruction; round18_algebraic_sep; round18_q2_proof; round18_q2_adv; round17_tcsf; round17_coherent; round17_pauli",
        "version": "committed repository artifacts at base a4a3a61",
        "doi": "n/a",
        "url": "local committed text/TSV/JSON only",
        "response_ids": [],
        "used": (
            "Definitions, target equivalence, contraction lemma statement, "
            "Kleinberg constant context, n=1/n=2 box witnesses, and prior "
            "class-K scope.  This lane recomputes the critical finite "
            "certificates independently and records one correction: at n=1, "
            "D=4 equals target_1=4 (not strictly greater)."
        ),
        "caveat": "Text/data read only; no imports or edits.",
    },
]

DEFINITIONS = {
    "field_and_arithmetic": (
        "Exact finite certificates over Q (Python int, fractions.Fraction) and "
        "GF(2) bitwise XOR labels; the quadratic bound argument is symbolic over "
        "an arbitrary field via extension to F(T).  No floating point, randomness, "
        "clock or sibling-lane import."
    ),
    "tensors": (
        "G=F_2^2 labels 0..3 with a=(a_1,a_2)=((a>>1)&1,a&1), XOR addition.  "
        "T_trivial=sum_{a,b}|a,b,a^b,a^b>; "
        "T_pauli=sum_{a,b}(-1)^{a_1 b_2}|a,b,a^b,a^b>.  "
        "T^{tensor n} lives on G_n=(F_2^2)^n=F_2^{2n}, local dim D=4^n, "
        "support {(A,B,A^B,A^B)} of size D^2=16^n."
    ),
    "restriction_and_subrank": (
        "S <= T iff S=(A_0 tensor A_1 tensor A_2 tensor A_3)T for linear maps; "
        "<r>_4=sum_{j=1}^r e_j^{tensor 4}; Q(T)=max{r:<r>_4<=T}; "
        "Q~(T)=lim_n Q(T^{tensor n})^{1/n} (sup exists by supermultiplicativity)."
    ),
    "matrix_multiplication_tensor": (
        "M_m=<m,m,m>=sum_{i,j,k=1}^m E_{ij} tensor E_{jk} tensor E_{ki}, local "
        "dimension m^2.  Rectangular Q(b,a,c) is the max n with linear maps "
        "X:F^n->F^{b x a}, Y:F^n->F^{a x c}, L:F^{b x c}->F^n satisfying "
        "L(X(x)Y(y))=(x_i y_i)_{i=1}^n for all x,y; Q_r=Q(r,r,r)."
    ),
    "target_equivalence": (
        "c=2^{2 H_2(1/3)}=(729/16)^{1/3}; target_n=min{r in Z_{>0}: 16^n r^3 > "
        "729^n}.  Q~(T) >= c by the committed tri-colored/monomial bound; "
        "Q~(T)>c iff Q(T^{tensor n}) >= target_n for some n>=1."
    ),
    "class_k_scope": (
        "Class K here means all particle-weight Strassen upper support "
        "functionals zeta^theta (theta in P([4])) and all particle-weight CVZ "
        "quantum functionals F_theta (theta in P([4]), universal spectral points "
        "by CVZ Theorem 3.30/Corollary 3.31), together with cut/gauge points.  "
        "Crossing bipartition distributions theta in P(B) are not claimed spectral "
        "here and are outside this lane's class-K statement."
    ),
    "status_labels": (
        "proved (self-contained symbolic argument here plus exact finite "
        "certificates), independently reproduced (named external statement with "
        "exact version and independent finite certificate), conjectural/open, "
        "refuted."
    ),
    "declared_caps": dict(core.DECLARED_CAPS),
    "cap_note": (
        "Bounded exact computations certify finite facts only; no finite cap is "
        "promoted to an unbounded or asymptotic theorem."
    ),
}


def _check(name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:  # keep deterministic failure record
        ok = False
        detail = "exception: %r" % (exc,)
    return {"name": name, "ok": bool(ok), "detail": detail}


def check_targets():
    rows = core.target_table(8)
    vals = [r["target"] for r in rows]
    expected = [4, 13, 46, 163, 582, 2076, 7415, 26483]
    ok = (
        vals == expected
        and all(r["strict_upper_inequality_ok"] for r in rows)
        and all(r["previous_integer_inequality_ok"] for r in rows)
        and rows[0]["D_equals_target"]
        and all(r["D_strictly_above_target"] for r in rows[1:])
    )
    return ok, "targets=%s; D=target only at n=1; D>target for n>=2" % vals


def check_quadratic_bound():
    matches = core.mm_bound_table([2, 3, 4, 8, 16, 32, 64])
    by_r = {r["r"]: r for r in matches}
    exact_small = (
        by_r[2]["effective_upper"] == 2 and by_r[2]["constructive_lower"] == 2
        and by_r[3]["effective_upper"] == 6 and by_r[3]["constructive_lower"] == 6
        and by_r[4]["effective_upper"] == 9 and by_r[4]["constructive_lower"] == 9
    )
    refine = core.quadratic_refinement_table([2, 4, 8, 16, 32, 64])
    refine_ok = all(r["integer_refinement_matches_strict_even"] for r in refine)
    match_ok = all(core.verify_mm_witness_matching(r)["is_matching"]
                   for r in (2, 3, 4, 8, 16, 32))
    sparse_ok = all(
        core.verify_mm_witness_sparse_restriction(r)["restricts_to_diagonal_exactly"]
        for r in (2, 3, 4, 8)
    )
    ok = exact_small and refine_ok and match_ok and sparse_ok
    return ok, "Q(M2)=2,Q(M3)=6,Q(M4)=9 exact; refinement table matches strict even; witness matchings and sparse restrictions verified"


def check_contraction_and_algebra():
    c1 = core.pauli_algebra_certificate(1)
    c2 = core.pauli_algebra_certificate(2)
    gl = core.structure_tensor_gl_certificate_n1()
    ok = (
        c1["is_algebra_isomorphism_to_M_m"] and c2["is_algebra_isomorphism_to_M_m"]
        and c1["products_checked"] == 16 and c2["products_checked"] == 256
        and c1["linear_independence_rank"] == 4
        and c2["linear_independence_rank"] == 16
        and gl["gl_equivalent_to_M2"]
    )
    return ok, "Pauli algebra C^{chi_1}[F2^2]=M2 and C^{chi_2}[F2^4]=M4 explicit; S_1 GL^3-equivalent to M_2; contraction Q_4(T_pauli^tensor n)<=Q(M_{2^n})"


def check_target_verdicts():
    rows = core.verdict_table(8)
    pauli_obstructed = [r["n"] for r in rows if r["pauli_target_obstructed"]]
    trivial_obstructed = [r["n"] for r in rows if r["trivial_target_obstructed"]]
    ok = (
        pauli_obstructed == [1, 2, 3, 4, 5]
        and trivial_obstructed == [1]
        and all(r["certified_lower_from_boxes"] < r["target"] for r in rows)
        and [r["pauli_upper"] for r in rows[:5]] == [2, 9, 35, 135, 527]
        and [r["trivial_upper"] for r in rows[:5]] == [3, 15, 63, 255, 1023]
    )
    return ok, "Pauli obstructed n=%s; trivial obstructed n=%s" % (
        pauli_obstructed, trivial_obstructed
    )


def check_trivial_upper_and_flat():
    certs = [core.flattening_structural_certificate(k, n)
             for k in ("trivial", "pauli") for n in (1, 2, 3)]
    ok_flat = all(
        c["singleton_rank"] == c["D"]
        and c["crossing_02_13_rank"] == c["D"] * c["D"]
        and c["crossing_02_13_weighted_permutation_ok"]
        and c["cut_01_23_rank"] == c["D"]
        and all(s["ok"] for s in c["singleton_checks"])
        and c["cut_01_23_deterministic_column_ok"]
        for c in certs
    )
    rows = core.target_table(8)
    ok_upper = all(
        (r["local_dim_D"] - 1 < r["target"]) if r["n"] == 1
        else (r["local_dim_D"] - 1 >= r["target"])
        for r in rows
    )
    return (ok_flat and ok_upper), "flattening ranks D and D^2 verified for n=1,2,3; D-1<target only at n=1"


def check_boxes_and_support():
    boxes = core.box_certificates()
    ok_boxes = all(v["restricts_to_unit_r"] for v in boxes.values())
    ok_boxes = ok_boxes and boxes["n1_trivial"]["inside_count"] == 2
    ok_boxes = ok_boxes and boxes["n2_pauli"]["inside_count"] == 6
    sup = [core.support_certificate(k, n) for k in ("trivial", "pauli") for n in (1, 2, 3)]
    ok_sup = all(
        s["support_size_ok"] and s["third_equals_fourth"]
        and s["each_coordinate_uniform_count_D"] and s["all_coefficients_nonzero"]
        for s in sup
    )
    marg = [core.marginal_certificate(k, n) for k in ("trivial", "pauli") for n in (1, 2)]
    ok_marg = all(m["all_marginals_over_D_equal_D"] for m in marg)
    return (ok_boxes and ok_sup and ok_marg), "n=1 <2>_4 and n=2 <6>_4 boxes certified; support/marginal certificates n<=3"


def check_structured_bases():
    fr = core.fourier_report()
    ok_fr = fr["H4_squared_equals_4I"]
    ok_fr = ok_fr and fr["n1"]["trivial"]["support_size"] == 16
    ok_fr = ok_fr and fr["n1"]["pauli"]["support_size"] == 64
    ok_fr = ok_fr and fr["n1"]["pauli"]["coefficient_distribution"] == {"-8": 16, "8": 48}
    ok_fr = ok_fr and fr["n2"]["trivial"]["support_size"] == 256
    ok_fr = ok_fr and fr["n2"]["pauli"]["support_size"] == 4096
    ok_fr = ok_fr and fr["n2"]["pauli"]["coefficient_distribution"] == {"-64": 1536, "64": 2560}
    bm = {}
    for kind in ("trivial", "pauli"):
        for basis in ("standard", "fourier"):
            bm["%s_%s" % (kind, basis)] = core.box_max_n1(kind, basis)
    ok_bm = (
        bm["trivial_standard"]["max_matching_size"] == 2
        and bm["pauli_standard"]["max_matching_size"] == 2
        and bm["trivial_fourier"]["max_matching_size"] == 2
        and bm["pauli_fourier"]["max_matching_size"] == 1
        and bm["trivial_standard"]["reduced_optimal_box_count"] == 48
        and bm["pauli_fourier"]["reduced_optimal_box_count"] == 64
        and bm["pauli_fourier"]["raw_optimal_box_count"] == 4992
    )
    pb = core.pauli_basis_four_party_n1()
    ok_pb = all(
        all(s == 4 for s in pb[k]["projection_sizes"])
        for k in ("trivial", "pauli")
    )
    return (ok_fr and ok_bm and ok_pb), "Fourier supports 16/64 (n=1) and 256/4096 (n=2); n=1 box max 2 standard, 2/1 Fourier trivial/Pauli; Pauli-basis projections all 4"


def check_class_k():
    ck = core.class_k_certificate()
    ok = True
    for nkey in ("n1", "n2"):
        for kind in ("trivial", "pauli"):
            rec = ck["balanced_marginals"][nkey][kind]["marginal_certificate"]
            ok = ok and rec["all_marginals_over_D_equal_D"]
    for rec in ck["projection_sizes_by_basis_n1"].values():
        ok = ok and rec["all_projection_sizes_equal_D4"]
    for ex in ck["theta_examples"]:
        ok = ok and ex["equals_log2_D"]
    # finite check that D >= target_n with equality only n=1
    rows = core.target_table(8)
    ok = ok and all(r["local_dim_D"] >= r["target"] for r in rows)
    return ok, "balanced marginals D I_D verified n=1,2; support projection sizes 4 in all tested bases; all theta weights sum to 1; class-K zeta^theta and F_theta = D"


def build_body():
    targets = core.target_table(8)
    quadratic = {
        "theorem": (
            "For every field F and positive integers a,b,c, "
            "Q(b,a,c) <= (a+1)bc/(b+c); for square r, Q_r <= r(r+1)/2, and "
            "strictly Q_r <= r(r+1)/2 - 1 for even r."
        ),
        "proof_location": "notes.md Section 3 (self-contained symbol audit of the dimension-counting argument)",
        "provenance": (
            "Same statement appears in unrefereed AI-generated hexagon:2612.04515v1; "
            "independently audited and reproved here; no reliance on its Lean archive or odd-side exclusion."
        ),
        "refinement_table": core.quadratic_refinement_table([2, 3, 4, 8, 16, 32, 64]),
        "mm_bound_table": core.mm_bound_table([2, 3, 4, 8, 16, 32, 64]),
        "witness_matchings": [
            core.verify_mm_witness_matching(r) for r in (2, 3, 4, 8, 16, 32)
        ],
        "witness_sparse_restrictions": [
            core.verify_mm_witness_sparse_restriction(r) for r in (2, 3, 4, 8)
        ],
        "scope": (
            "The upper bound is exact arithmetic for all a,b,c; finite witness "
            "checks certify the stated small r only.  Odd-side equality "
            "classification and exact Q_r for r>=5 are not used or claimed."
        ),
    }
    contraction = {
        "lemma": (
            "For T_pauli^{tensor n} with duplicate output coordinates C=A^B, "
            "contracting party 3 by the all-ones covector yields "
            "Q_4(T_pauli^{tensor n}) <= Q_3(S_n), where S_n is the structure "
            "tensor of the twisted group algebra C^{chi_n}[F_2^{2n}]; for the "
            "Pauli cocycle S_n is GL^3-equivalent to M_{2^n}, hence "
            "Q(T_pauli^{tensor n}) <= Q(M_{2^n}).  For trivial cocycle S_n is "
            "GL^3-equivalent to <D>_3 with D=4^n, giving Q<=D."
        ),
        "pauli_algebra_n1": core.pauli_algebra_certificate(1),
        "pauli_algebra_n2": core.pauli_algebra_certificate(2),
        "structure_tensor_gl_n1": core.structure_tensor_gl_certificate_n1(),
        "field_scope": (
            "The contraction bound uses the C-algebra isomorphism "
            "C^{chi_n}[F_2^{2n}] = M_{2^n}(C) (char != 2, over Q/C); the "
            "quadratic bound itself holds over every field."
        ),
    }
    verdicts = core.verdict_table(8)
    trivial_upper = {
        "theorem": (
            "Q(T_trivial^{tensor n}) <= D-1 with D=4^n for all n>=1.  If "
            "<D>_4 <= T_n, all four local maps C^D->C^D have rank D and are "
            "invertible, so T_n is locally GL-equivalent to <D>_4 whose every "
            "cut rank is D; but the crossing {0,2}|{1,3} flattening rank of T_n "
            "is D^2 > D for D>=4, contradiction."
        ),
        "flattening_certificates": [
            core.flattening_structural_certificate(k, n)
            for k in ("trivial", "pauli") for n in (1, 2, 3)
        ],
        "verdict_note": (
            "D-1 = 3,15,63,255,1023 for n=1..5; target_1=4 is obstructed "
            "(3<4) while targets n=2..5 stay open for T_trivial.  The committed "
            "exact Q(T_trivial)=2 at n=1 is strictly stronger at n=1 and is "
            "cited as committed text, not re-proved here."
        ),
    }
    lower = {
        "box_certificates": core.box_certificates(),
        "support_certificates": [
            core.support_certificate(k, n) for k in ("trivial", "pauli") for n in (1, 2, 3)
        ],
        "certified_lower_from_boxes": [
            {"n": n, "lower": 2 if n == 1 else core.certified_lower_from_boxes(n)}
            for n in range(1, 9)
        ],
        "note": (
            "Lower bounds are exact restrictions from tensor products of the "
            "certified <2>_4 (n=1) and <6>_4 (n=2) boxes; no larger finite "
            "coherent restriction was constructed.  Conditional monomial "
            "asymptotic lower c^n is cited from committed Kleinberg-dependent "
            "round17_tcsf/round17_coherent text and is not a finite certificate."
        ),
    }
    structured = {
        "fourier_report": core.fourier_report(),
        "box_max_n1": {
            "trivial_standard": core.box_max_n1("trivial", "standard"),
            "pauli_standard": core.box_max_n1("pauli", "standard"),
            "trivial_fourier": core.box_max_n1("trivial", "fourier"),
            "pauli_fourier": core.box_max_n1("pauli", "fourier"),
        },
        "pauli_representation_basis_n1": core.pauli_basis_four_party_n1(),
        "note": (
            "The Fourier/Pauli local basis changes are exact invertible changes "
            "of basis; support sizes and monomial box maxima are basis-dependent "
            "diagnostics, not GL invariants.  In particular Fourier maps "
            "T_pauli at n=1 to support 64 while reducing the coordinate-box "
            "maximum from 2 to 1, while Q(T_pauli)=2 remains unchanged."
        ),
    }
    class_k = core.class_k_certificate()
    class_k["n1_target_equality_correction"] = (
        "At n=1, D=4 equals target_1=4, so class-K value D=4 alone does not "
        "obstruct target_1.  For n>=2, exact arithmetic gives D>target_n, so "
        "class-K values D cannot obstruct any target_n for n>=2.  This corrects "
        "a loose strict-inequality phrasing in committed obstruction notes."
    )
    degeneration_and_slice = {
        "balanced_polystable": (
            "T_trivial^{tensor n} and T_pauli^{tensor n} have unnormalised "
            "singleton marginals D I_D, hence are balanced.  By Kempf-Ness "
            "(committed round17_k4_subrank / round18_coherent_obstruction "
            "result, cited as text) balanced tensors are polystable for SL, "
            "their local-GL orbit is closed up to scalars, so there is no "
            "strict nonzero local-GL degeneration and border subrank equals "
            "ordinary subrank: Q_bar(T_n)=Q(T_n).  Degeneration methods "
            "therefore cannot produce a larger subrank or evade the upper "
            "bounds here."
        ),
        "partition_rank": (
            "The minimum flattening rank over all bipartitions of T_n is "
            "D=4^n (singleton and {01}|{23} cuts rank D; crossing cuts rank "
            "D^2).  Partition rank is D; slice rank is at least partition rank "
            "and at most D by slicing party 0 into D terms, so slice rank = D.  "
            "For n>=2, D>target_n, so neither gives a target obstruction; at "
            "n=1, D=target_1=4 does not obstruct on its own."
        ),
        "asymptotic_slice_rank_root": (
            "The particle-weight quantum functionals equal D for all theta in "
            "P([4]); by CVZ Corollary 5.7 the asymptotic slice rank root is 4 "
            "for both tensors, matching the trivial upper endpoint and giving "
            "no finite obstruction below D."
        ),
        "scope": (
            "Exact finite certificates support the marginal/flattening ranks "
            "n=1,2,3; the polystability and slice-rank statements use cited "
            "committed results and standard definitions.  No graph/quantum "
            "physics interpretation is claimed."
        ),
    }
    open_ledger = [
        "Exact Q~(T_trivial), Q~(T_pauli) in [c,4] and equality/separation remain open.",
        "T_pauli finite witness targets 4,13,46,163,582 at n=1..5 are impossible (obstructed by Q(T_pauli^tensor n) <= Q(M_{2^n}) <= strict even quadratic bound); Q~(T_pauli)>c would require target_n at some n>=6.",
        "At n=6 the Pauli upper bound is 2079 and target_6=2076 (gap 3); for n>=7 the strict quadratic bound exceeds target_n.  Targets n>=6 are open.",
        "T_trivial target_1=4 is obstructed (upper D-1=3, committed exact Q=2); targets 13,46,163,582 at n=2..5 remain open with upper bounds 15,63,255,1023.",
        "Exact Q(T_trivial^tensor 2) in [6,15]; exact Q(T_pauli^tensor 2) in [6,9] (improved from [6,12] via Q(M_4)=9).",
        "Exact Q(M_2)=2, Q(M_3)=6, Q(M_4)=9; Q(M_8) in [21,35], Q(M_16) in [45,135], Q(M_32) in [93,527], Q(M_64) in [189,2079] open.",
        "No larger finite coherent restriction or monomial box beyond <2>_4 (n=1) and <6>_4 (n=2) was constructed.",
        "Exact Q(T_pauli)=2 over Q/C is independently reproved here via contraction and Q(M_2)=2; committed Q(T_trivial)=2 is cited as text; this lane alone gives Q(T_trivial) in [2,3].",
        "Class-K support and quantum functionals for all particle-weight theta in P([4]) equal D=4^n; crossing bipartition theta in P(B), exotic spectral points and non-K monotones remain open.",
        "The quadratic bound proof rests on a self-contained dimension-counting argument audited here; the unrefereed AI-generated source has no human verification and its Lean archive/odd-side classification are not relied on.",
        "No source gives a finite n>=3 witness; no numerical optimization or unbounded scan was run.",
    ]
    residual_risks = [
        "Unrefereed AI-generated preprint provenance: the quadratic bound theorem is stated in hexagon:2612.04515v1 without human review; we audited and reproved it symbolically here, but independent human/formal audit is still recommended.",
        "The generic-basis step in the quadratic bound proof uses standard Zariski-density/nonzero-polynomial reasoning over an infinite extension field F(T); it is written explicitly in notes but not machine-formalized.",
        "Finite caps certify finite facts only; no finite search is promoted to an asymptotic claim.",
        "Exact Q~ values, equality of the two tensors, targets n>=6 for T_pauli, and targets n>=2 for T_trivial remain open.",
        "Contraction to M_{2^n} is over Q/C (char != 2); no characteristic-2 Pauli-algebra claim is made.",
        "Fourier/Pauli basis support sizes are basis-dependent and are never used as GL invariants or obstruction certificates.",
    ]
    checks = [
        _check("targets_and_equivalence", check_targets),
        _check("quadratic_bound_arithmetic", check_quadratic_bound),
        _check("contraction_and_pauli_algebra", check_contraction_and_algebra),
        _check("target_verdicts", check_target_verdicts),
        _check("trivial_upper_and_flattenings", check_trivial_upper_and_flat),
        _check("boxes_and_support_certificates", check_boxes_and_support),
        _check("structured_bases_and_fourier", check_structured_bases),
        _check("class_k_blindness", check_class_k),
        _check(
            "open_ledger_and_scope",
            lambda: (len(open_ledger) >= 8 and len(residual_risks) >= 4,
                     "open ledger entries=%d; residual risks=%d"
                     % (len(open_ledger), len(residual_risks))),
        ),
    ]
    body = {
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "definitions": DEFINITIONS,
        "targets": targets,
        "quadratic_subrank_bound": quadratic,
        "contraction_and_algebra": contraction,
        "target_verdicts": verdicts,
        "trivial_upper_bound": trivial_upper,
        "lower_bound_certificates": lower,
        "structured_basis_diagnostics": structured,
        "class_k_blindness": class_k,
        "degeneration_and_slice_scope": degeneration_and_slice,
        "open_ledger": open_ledger,
        "residual_risks": residual_risks,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "all_checks_passed": all(c["ok"] for c in checks),
            "failed_checks": [c["name"] for c in checks if not c["ok"]],
        },
    }
    return body


def build_all():
    return build_body()
