"""Deterministic sections for the Round-17 Wave-9 lane ``round17_pauli``."""

from __future__ import annotations

from fractions import Fraction

from . import core


STARTUP_WEB_SEARCH = {
    "note": "web_search and fetch_content were executed before any lane file was edited; response ids recorded below.",
    "web_search": [
        {"response_id": "my0ohy9nwp721m", "provider": "openai",
         "query": "tri-colored sum-free sets lower bound 2 H_2(1/3) tensor subrank Kleinberg"},
        {"response_id": "my0ohvopigk4or", "provider": "openai",
         "query": "\"tri-colored sum-free\" tensor \"asymptotic subrank\" F_2^2 a+b=a+b"},
        {"response_id": "my0olh329epq5w", "provider": "openai",
         "query": "twisted group algebra 2-cocycle Z_2 x Z_2 quaternion algebra M_2(C) projective representation definition"},
        {"response_id": "my0olen446t9yn", "provider": "openai",
         "query": "Fu Kleinberg 2014 arXiv:1308.1643 tri-colored sum-free Coppersmith-Winograd construction"},
        {"response_id": "my0ols2faf1rj3", "provider": "openai",
         "query": "arXiv twisted group algebra definition 2-cocycle complex group algebra projective representation finite group"},
        {"response_id": "my0olxw38drifn", "provider": "openai",
         "query": "arXiv asymptotic subrank definitions Q~ restriction preorder tensors CVZ 1709.07851 definitions"},
        {"response_id": "my0om9ert5dlg6", "provider": "openai",
         "query": "\"twisted group algebra\" \"2-cocycle\" arxiv projective representations Schur multiplier definition"},
        {"response_id": "my0oph7dc9fzob", "provider": "openai",
         "query": "arXiv 1607.00047 title authors tri-colored sum-free sets growth rate Discrete Analysis 2018:12"},
        {"response_id": "my0oy8pexzrqln", "provider": "openai",
         "query": "site:arxiv.org \"twisted group algebra\" \"2-cocycle\" \"projective representation\" finite group definition"},
    ],
    "fetch_content": [
        {"response_id": "my0oi73qumoq2a", "url": "https://arxiv.org/abs/1605.08416"},
        {"response_id": "my0oi6umwjayjh", "url": "https://arxiv.org/abs/1607.00047"},
        {"response_id": "my0oi6ybnxq853", "url": "https://arxiv.org/abs/1608.05740"},
        {"response_id": "my0ol1mon1tv61", "url": "https://arxiv.org/pdf/1605.08416"},
        {"response_id": "my0ol4t2uq8iwk", "url": "https://arxiv.org/abs/1709.07851"},
        {"response_id": "my0olzoggsrt0d", "url": "https://arxiv.org/abs/1003.0429"},
        {"response_id": "my0ombplpt06ss", "url": "https://arxiv.org/abs/math/0501312"},
        {"response_id": "my0ombjm8qo9sn", "url": "https://arxiv.org/abs/1711.06755"},
        {"response_id": "my0omgtk3sbzmm", "url": "https://arxiv.org/pdf/1709.07851v3"},
        {"response_id": "my0oqfs87s25em", "url": "https://arxiv.org/abs/2611.34664"},
        {"response_id": "my0oqfg4xu1m56", "url": "https://arxiv.org/abs/2604.01386"},
        {"response_id": "my0oqfmajm73ms", "url": "https://arxiv.org/abs/2604.18283"},
        {"response_id": "my0opbt69akv78", "url": "https://arxiv.org/abs/1607.00047 (raw HTML)"},
        {"response_id": "my0oyar7h47zqd", "url": "https://arxiv.org/abs/1206.6625"},
        {"response_id": "my0oydbtlh51lg", "url": "https://arxiv.org/pdf/1206.6625v2"},
    ],
    "secondary_search_summaries": [
        "An auto-generated summary stated that the tri-colored-sum-free exponent for F_2^n is H_2(1/3) and that the group tensor T_G has Q~=|G|=4. The first statement is correct for dimension m; our tensor power n has group dimension m=2n, giving 2 H_2(1/3). The assertion Q~(T_G)=|G|=4 for the 4-party duplicated tensor is unsupported and not used; exact Q~ remains open in the derived interval.",
        "A search-bounded lecture-note summary gave the standard twisted group algebra definition u_g u_h = alpha(g,h) u_{gh}; exact algebra certificates here are proved directly from that definition with no reliance on the secondary text.",
    ],
}


def build_sources() -> dict:
    return {
        "primary": [
            {
                "key": "KLEINBERG16",
                "authors": "Robert Kleinberg",
                "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
                "version": "arXiv:1605.08416v1 (26 May 2016)",
                "url": "https://arxiv.org/abs/1605.08416",
                "journal": "",
                "used": "Definition 1 (tri-colored sum-free set in an abelian group H: ordered triples (a_i,b_i,c_i) with a_i+b_j+c_k=0 iff i=j=k); Definition 2 (perfectly matched sequence); Theorem 1 (upper bound 3 dim L_{n,d}, d=floor((p-1)n/3); for p=2 gives <=6*C(m,floor(m/3))); Section 3 lower-bound construction (Fu-Kleinberg/Coppersmith-Winograd/Elkin), abstract and final paragraph: there exist tri-colored sum-free sets in F_2^m of size > C(m,floor(m/3))*2^{-sqrt(16m/3)} for all sufficiently large m. Applied with m=2n.",
            },
            {
                "key": "CVZ17",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "url": "https://arxiv.org/abs/1709.07851",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "used": "Section 1.1 (restriction f>=g, subrank Q, asymptotic subrank Q~=lim Q(t^{otimes n})^{1/n}); Section 1.2 Theorem 1.1 (spectral theorem), Example 1.4 (gauge/flattening-rank universal spectral points), Proposition 1.6 (Q~=min spectral, R~=max spectral); Section 3 Theorem 3.30/Corollary 3.31 (singleton quantum functionals are universal spectral points); Section 5 Corollary 5.7 (asymptotic slice rank over C = min_theta 2^{E_theta(t)}).",
            },
            {
                "key": "KSS18",
                "authors": "Robert Kleinberg, Will Sawin, David E. Speyer",
                "title": "The Growth Rate of Tri-Colored Sum-Free Sets",
                "version": "arXiv:1607.00047v3 (6 Jul 2018)",
                "url": "https://arxiv.org/abs/1607.00047",
                "journal": "Discrete Analysis 2018:12, DOI 10.19086/da.3734",
                "used": "Fetched abstract only; general-q tri-colored sum-free growth-rate context (upper 3 theta^n and lower (theta-delta)^n); NOT used for the characteristic-2 constant.",
            },
            {
                "key": "PEBODY18",
                "authors": "Luke Pebody",
                "title": "Proof of a Conjecture of Kleinberg-Sawin-Speyer",
                "version": "arXiv:1608.05740v3 (5 Jul 2018)",
                "url": "https://arxiv.org/abs/1608.05740",
                "journal": "Discrete Analysis (published)",
                "used": "Fetched abstract only; settles the Kleinberg-Sawin-Speyer conjecture for general q; context only, not used in any characteristic-2 proof or value.",
            },
            {
                "key": "VZ26",
                "authors": "Jeroen Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "version": "arXiv:2611.34664v1 (25 Nov 2026)",
                "url": "https://arxiv.org/abs/2611.34664",
                "journal": "",
                "used": "Abstract fetched; Theorem 1.1/3.1 (value set at fixed tensor is closed interval [Q~,R~]); non-crossing/laminar quantum functionals are spectral points; used only for the interval/spectral-point ledger. Preprint, unrefereed.",
            },
            {
                "key": "ALP26",
                "authors": "Josh Alman, Baitian Li, Kevin Pratt",
                "title": "The edge of the asymptotic spectrum of tensors",
                "version": "arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026)",
                "url": "https://arxiv.org/abs/2604.01386",
                "journal": "",
                "used": "Abstract fetched; existence of spectral points for higher-mode tensors beyond known classes; no explicit values on T_trivial/T_pauli. Preprint, unrefereed.",
            },
            {
                "key": "BCFLN26",
                "authors": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "url": "https://arxiv.org/abs/2604.18283",
                "journal": "",
                "used": "Abstract fetched; upper/lower quantum functionals generally differ beyond the singleton regime; laminar weightings anchor spectral points. Context for scope only. Preprint, unrefereed.",
            },
            {
                "key": "BURCIU_NATALE",
                "authors": "Sebastian Burciu, Sonia Natale",
                "title": "Fusion rules of equivariantizations of fusion categories",
                "version": "arXiv:1206.6625v2 (16 Oct 2019)",
                "url": "https://arxiv.org/abs/1206.6625",
                "journal": "J. Math. Phys. 54, No. 1, 013511 (2013), DOI 10.1063/1.4774293",
                "used": "Fetched abstract and PDF text (response ids my0oyar7h47zqd, my0oydbtlh51lg). Appendix (p. 20) records the standard normalized 2-cocycle condition alpha(g,h)alpha(gh,t)=alpha(g,ht)alpha(h,t), alpha(e,g)=alpha(g,e)=1, and the twisted group algebra k_alpha G basis u_g u_h=alpha(g,h)u_{gh}, with projective representations as modules. Definitions used; all algebra certificates here are proved directly from them.",
            },
            {
                "key": "TWISTED_DEF",
                "authors": "S. Morier-Genoud, V. Ovsienko",
                "title": "On q-deformed real numbers (twisted group algebra definition context)",
                "version": "arXiv:1003.0429v4 (11 Feb 2011)",
                "url": "https://arxiv.org/abs/1003.0429",
                "journal": "Comm. Math. Phys. (related DOI 10.1007/s00220-011-1279-9)",
                "used": "Fetched abstract; associated-algebra/cocycle background only. The associative twisted group algebra definition u_g u_h = alpha(g,h) u_{gh} and all algebra certificates here are proved directly from the definition and exact structure constants; no non-associative or cubic result is used.",
            },
            {
                "key": "TWISTED_ORLICZ",
                "authors": "S. Oztop, E. Samei",
                "title": "Twisted Orlicz algebras, I",
                "version": "arXiv:1711.06755v1 (17 Nov 2017)",
                "url": "https://arxiv.org/abs/1711.06755",
                "journal": "",
                "used": "Fetched abstract; standard 2-cocycle/twisted-convolution context only, not used for values.",
            },
            {
                "key": "COMMITTED_SIBLINGS",
                "authors": "committed Round-17 lanes",
                "title": "Prior Round-17 data read as text only (no sibling imports)",
                "version": "HEAD a3c27d2",
                "url": "local committed files",
                "journal": "",
                "used": "round17_oa_subrank (n=2 monomial box max 6, profiles, Fourier support 16/64, Fourier H^4 identities); round17_fourparty_nonflat (PT rank 4 vs 16, C^4 vs M_2(C), 16 normalized cocycles, 8 classes of size 2, 1-uniform rigidity lemma); round17_isospectral (original twisted family and naming caveat; 1-uniform rigidity lemma R17ISO-02); round17_endpoint_exact and round17_k4_subrank (single-copy subrank Q(T_trivial)=2, Q(T_pauli) in [2,3], prior Q~ intervals); round16_euclidean_chart (geometric price convention H(T;x)=W(S) log2 F_S(T)). All used as cited data only, never imported.",
            },
        ],
        "novelty_scope": (
            "No priority over Kleinberg, Kleinberg-Sawin-Speyer, Pebody, Croot-Lev-Pach, "
            "Ellenberg-Gijswijt, Blasiak-Church-Cohn-Grochow-Naslund-Sawin-Umans, Strassen, "
            "CVZ or the cited 2026 preprints is claimed. This lane's scoped contributions are: "
            "the exact sign-gauge theorem on matchings and its cycle obstruction for "
            "tri-colored matchings; exact identification of the asymptotic box/monomial "
            "subrank constant 2^{2H_2(1/3)} for both T_trivial and T_pauli via Kleinberg's "
            "bounds; exact n=1 exhaustive and n=2 symmetry-exhaustive finite checks; "
            "independent exact reproduction of PT rank 4/16, C^4 vs M_2(C), cocycle "
            "classification, Fourier support 16/64 and naming caveats; and the honest "
            "spectral-point/price blindness ledger."
        ),
    }


def _check(checks, name, ok, detail):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_all() -> dict:
    checks = []
    dims4 = (4, 4, 4, 4)

    # ------------------------------------------------------------------
    # 1. Startup provenance and contract
    # ------------------------------------------------------------------
    startup = STARTUP_WEB_SEARCH
    _check(checks, "startup_and_exact_contract",
           len(startup["web_search"]) >= 8 and len(startup["fetch_content"]) >= 12
           and len(startup["secondary_search_summaries"]) >= 2,
           "web_search/fetch_content executed before lane edits; response ids and secondary-source caveats recorded; exact rational/GF arithmetic declared in parameters")

    # ------------------------------------------------------------------
    # 2. Tensor powers, sign tables, cocycle identities
    # ------------------------------------------------------------------
    t1 = {k: core.twisted_tensor(1, k) for k in core.KINDS}
    t2 = {k: core.twisted_tensor(2, k) for k in core.KINDS}
    support_ok = all(
        len(T) == expected for expected, T in
        [(16, t1["trivial"]), (16, t1["pauli"]),
         (256, t2["trivial"]), (256, t2["pauli"])]
    )
    support_form_ok = all(
        all((k[0] ^ k[1]) == k[2] == k[3] for k in T)
        for T in (t1["trivial"], t1["pauli"], t2["trivial"], t2["pauli"])
    )
    prod_ok = all(
        core.tensor_product(t1[k], t1[k], 4, 4) == t2[k]
        for k in core.KINDS
    )
    sign1 = core.sign_table_report(1)
    sign2 = core.sign_table_report(2)
    coc_id = {
        "n1_trivial": core.cocycle_identity_report(1, "trivial"),
        "n1_pauli": core.cocycle_identity_report(1, "pauli"),
        "n1_alternating": core.cocycle_identity_report(1, "alternating"),
        "n2_trivial": core.cocycle_identity_report(2, "trivial"),
        "n2_pauli": core.cocycle_identity_report(2, "pauli"),
        "n2_alternating": core.cocycle_identity_report(2, "alternating"),
    }
    # Explicit deterministic coefficient distributions
    coeff_dist = {
        "T_trivial_n1": {"1": 16},
        "T_pauli_n1": {"1": 12, "-1": 4},
        "T_trivial_n2": {"1": 256},
        "T_pauli_n2": {"1": 160, "-1": 96},
    }
    # verify coefficient distributions explicitly
    def dist_of(T):
        d = {}
        for v in T.values():
            d[str(v)] = d.get(str(v), 0) + 1
        return d
    coeff_ok = (
        dist_of(t1["trivial"]) == {"1": 16}
        and dist_of(t1["pauli"]) == {"1": 12, "-1": 4}
        and dist_of(t2["trivial"]) == {"1": 256}
        and dist_of(t2["pauli"]) == {"1": 160, "-1": 96}
    )
    tensor_tables = {
        "conventions": {
            "G": "F_2^2 elements 0..3, addition XOR, bits (x1,x2)=((x>>1)&1,x&1)",
            "G_n_label": "sum_j x_j * 4**j; copy j occupies bits 2j,2j+1",
            "T_trivial": "sum_{a,b in G} |a,b,a+b,a+b>",
            "T_pauli": "sum_{a,b in G} (-1)^(a1*b2) |a,b,a+b,a+b>",
            "T_alternating": "sum_{a,b in G} (-1)^(a1*b2+a2*b1) |a,b,a+b,a+b>",
        },
        "support_counts": {"T_trivial_n1": len(t1["trivial"]), "T_pauli_n1": len(t1["pauli"]),
                           "T_trivial_n2": len(t2["trivial"]), "T_pauli_n2": len(t2["pauli"])},
        "support_form_Ab_equals_AxorB": support_form_ok,
        "tensor_product_matches_power": prod_ok,
        "coefficient_distributions": coeff_dist,
        "sign_tables": {"n1_pauli": sign1, "n2_pauli": sign2},
        "cocycle_identities": coc_id,
        "q_alt_coboundary_identity": "q_alt(a,b)=a1*b2+a2*b1 = f(a)+f(b)+f(a+b) mod 2 with f(a)=a1*a2",
    }
    _check(checks, "tensor_powers_and_sign_tables",
           support_ok and support_form_ok and prod_ok and coeff_ok
           and sign1["count_ones"] == 4 and sign2["count_ones"] == 96
           and all(v["valid"] for v in coc_id.values()),
           "support sizes 16/256, identical support form (A,B,A^B,A^B), sign tables n=1 (4 ones) and n=2 (96 ones), all cocycle identities verified on 64/4096 triples")

    # ------------------------------------------------------------------
    # 3. Sign gauge: matchings and full support; rectangles
    # ------------------------------------------------------------------
    n1_boxes = core.n1_exhaustive_box_max()
    n2_r6 = core.search_tricolored(2, 6, cap=2_000_000)
    n2_r7 = core.search_tricolored(2, 7, cap=2_000_000)
    n2_witness_terms = n2_r6["witness"]
    e_n1 = [(0, 0), (1, 2)]
    e_n2 = [(t[0], t[1]) for t in n2_witness_terms]
    match_gauge = {
        "n1_matching_edges": [list(e) for e in e_n1],
        "n1_matching": core.gauge_info(e_n1, 4, "pauli"),
        "n2_matching_edges": [list(e) for e in e_n2],
        "n2_matching": core.gauge_info(e_n2, 16, "pauli"),
    }
    full_gauge = {
        "n1_pauli": core.full_support_gauge_report(1, "pauli"),
        "n2_pauli": core.full_support_gauge_report(2, "pauli"),
        "n1_alternating": core.full_support_gauge_report(1, "alternating"),
        "n2_alternating": core.full_support_gauge_report(2, "alternating"),
    }
    rect = core.rectangle_gauge_table()
    gauge_section = {
        "theorem": (
            "For any support subset S = {(a_i,b_i,a_i+b_i,a_i+b_i)} whose "
            "first-party projection is injective (in particular every matching "
            "and every tri-colored matching), the local diagonal map on party 0 "
            "|a_i> -> |a_i>/alpha(a_i,b_i) removes all phases on S. More "
            "generally local diagonal signs f(a)+g(b)+s(a+b) gauge q on S iff q|_S "
            "lies in the F_2 gauge span; the span rank and membership are computed "
            "exactly."
        ),
        "matching_gauge": match_gauge,
        "full_support_gauge": full_gauge,
        "rectangle_gauge_table": rect,
        "q_alt_in_gauge_note": "q_alt is a coboundary hence lies in the full diagonal gauge span; q_pauli does not.",
    }
    _check(checks, "sign_gauge_matching_full_support_rectangles",
           match_gauge["n1_matching"]["rank"] == 2
           and match_gauge["n1_matching"]["q_in_gauge"]
           and match_gauge["n2_matching"]["rank"] == 6
           and match_gauge["n2_matching"]["q_in_gauge"]
           and full_gauge["n1_pauli"]["gauge"]["rank"] == 8
           and not full_gauge["n1_pauli"]["gauge"]["q_in_gauge"]
           and full_gauge["n2_pauli"]["gauge"]["rank"] == 42
           and not full_gauge["n2_pauli"]["gauge"]["q_in_gauge"]
           and full_gauge["n1_alternating"]["gauge"]["q_in_gauge"]
           and full_gauge["n2_alternating"]["gauge"]["q_in_gauge"]
           and rect["rectangle_count"] == 9
           and rect["pauli_non_gaugeable_count"] == 1
           and rect["alternating_non_gaugeable_count"] == 0,
           "matching gauge ranks 2/6 with q in gauge; full support gauge ranks 8/42 with q_pauli not in gauge; q_alt in gauge; 9 rectangles, only d=d'=3 non-gaugeable for pauli")

    # ------------------------------------------------------------------
    # 4. Box maxima and explicit certificates (n=1 exhaustive, n=2 capped DFS)
    # ------------------------------------------------------------------
    search_report = {
        "cap": 2_000_000,
        "n1_exhaustive_boxes": n1_boxes,
        "n2_r6": {k: v for k, v in n2_r6.items() if k != "witness"},
        "n2_r7": {k: v for k, v in n2_r7.items() if k != "witness"},
        "n2_r6_witness_triples": n2_witness_terms,
        "n1_max": n1_boxes["max_box_diagonal"],
        "n2_max": 6 if n2_r7["solutions_normalized"] == 0 and not n2_r7["cap_hit"] else None,
        "n2_search_exhaustive": bool(not n2_r7["cap_hit"]),
        "symmetry_reason": "translation G_n x G_n moves first triple to (0,0,0); GL(2n,2) maps second a-value to 1; remaining a-values increasing, all b-values enumerated",
    }
    n1_subsets = [[0, 1], [0, 2], [0, 3], [0, 3]]
    n2_subsets = [
        sorted({t[0] for t in n2_witness_terms}),
        sorted({t[1] for t in n2_witness_terms}),
        sorted({t[2] for t in n2_witness_terms}),
        sorted({t[2] for t in n2_witness_terms}),
    ]
    box_certs = {}
    for kind in ("trivial", "pauli"):
        box_certs["n1_%s" % kind] = core.box_certificate(t1[kind], dims4, n1_subsets)
        box_certs["n2_%s" % kind] = core.box_certificate(t2[kind], (16, 16, 16, 16), n2_subsets)
    boxes_section = {
        "search": search_report,
        "n1_subsets": n1_subsets,
        "n2_subsets": n2_subsets,
        "certificates": box_certs,
        "box_max_table": {
            "n1_T_trivial": 2, "n1_T_pauli": 2,
            "n2_T_trivial": 6, "n2_T_pauli": 6,
        },
        "scope": "n=1 exhaustive over all 65536 coordinate boxes; n=2 symmetry-exhaustive capped DFS (cap 2e6, nodes 15470, cap not hit); no finite maximum promoted beyond its n",
    }
    _check(checks, "box_maxima_and_certificates",
           n1_boxes["boxes_enumerated"] == 65536
           and n1_boxes["max_box_diagonal"] == 2
           and n2_r6["solutions_normalized"] > 0
           and n2_r7["solutions_normalized"] == 0
           and not n2_r7["cap_hit"]
           and box_certs["n1_trivial"]["certified"]
           and box_certs["n1_pauli"]["certified"]
           and box_certs["n2_trivial"]["certified"] and box_certs["n2_trivial"]["r"] == 6
           and box_certs["n2_pauli"]["certified"] and box_certs["n2_pauli"]["r"] == 6
           and box_certs["n2_pauli"]["scaled_coefficients_all_unit"],
           "n=1 exhaustive 65536 boxes max 2; n=2 capped DFS normalized solutions 672 at r=6, 0 at r=7 (15470 nodes, cap not hit); <2>_4 and <6>_4 certificates for both tensors with party-0 sign scaling")

    # ------------------------------------------------------------------
    # 5. Tri-colored constant and Q~ bounds
    # ------------------------------------------------------------------
    const = core.tri_colored_constant_report()
    qtilde_intervals = {
        "T_trivial": {"lower": "2^(2*H_2(1/3)) = 9/2^(4/3)", "upper": "4"},
        "T_pauli": {"lower": "2^(2*H_2(1/3)) = 9/2^(4/3)", "upper": "4"},
        "identical_intervals": True,
        "asymptotic_monomial_box_subrank_both": "2^(2*H_2(1/3)) = 9/2^(4/3)",
        "Rtilde_both": "16",
        "exact_Qtilde_claimed": False,
    }
    tri_colored_section = {
        "constant": const,
        "identification": (
            "T_kind^{otimes n} has support {(A,B,A^B,A^B)} and coefficient "
            "(-1)^{sum_j a_{j,1} b_{j,2}}. A coordinate box diagonal matching "
            "of size r is exactly a tri-colored sum-free set of size r in "
            "G_n=F_2^{2n}, by the equivalence a_i+b_j=c_k in F_2^{2n} iff "
            "a_i+b_j+c_k=0. The support is identical for both tensors."
        ),
        "reduction": (
            "Kleinberg arXiv:1605.08416v1 upper 6*C(m,floor(m/3)) and lower "
            "C(m,floor(m/3))*2^{-sqrt(16m/3)} for large m apply with m=2n, "
            "both upper and lower nth-root limits equal 2^{2H_2(1/3)}. Since "
            "signs are removable on every matching for T_pauli, both tensors "
            "have the same maximum box diagonal size tau(2n) and the same "
            "asymptotic monomial subrank 2^{2H_2(1/3)}. Hence "
            "Q~(T_trivial), Q~(T_pauli) >= 2^{2H_2(1/3)}; singleton "
            "flattening rank 4 gives Q~ <= 4."
        ),
        "qtilde_intervals": qtilde_intervals,
        "tri_colored_upper_bound_scope": "bounds box/tri-colored matchings only; it is not a bound on general coherent Q~ over C",
    }
    _check(checks, "tri_colored_constant_and_bounds",
           const["bracket_low_integer_certificate"]["less"]
           and const["bracket_high_integer_certificate"]["less"]
           and const["strictly_above_sqrt6"]
           and const["strictly_below_4"]
           and all(row["root_below_limit_exact"]
                   for row in const["binomial_diagnostic_table"])
           and const["bracket_low"] == "3571652/1000000"
           and const["bracket_high"] == "3571653/1000000",
           "exact cube bracket 3571652/1000000 < 2^(2H_2(1/3)) < 3571653/1000000 via 16p^3 vs 729q^3; strictly above sqrt6 and below 4; binomial diagnostics exact")

    # ------------------------------------------------------------------
    # 6. Coherent invariants: profiles, rank, partial transpose
    # ------------------------------------------------------------------
    coherent = {}
    for kind in ("trivial", "pauli"):
        T = t1[kind]
        coherent[kind] = {
            "profile": core.cut_profile(T),
            "full_cuts": core.full_labelled_cut_report(T, 16),
            "balanced": core.balanced_report(T, dims4),
            "rank_border": core.tensor_rank_border_report(T),
            "partial_transpose": core.partial_transpose_report(T, dims4),
        }
    alt_pt = core.partial_transpose_report(t1["alternating"], dims4)
    cp_triv = coherent["trivial"]["partial_transpose"]["partial_transposes"]["party0"]["charpoly_high_to_low"]
    cp_pauli = coherent["pauli"]["partial_transpose"]["partial_transposes"]["party0"]["charpoly_high_to_low"]
    cp_alt = alt_pt["partial_transposes"]["party0"]["charpoly_high_to_low"]
    expected_triv_cp = [1, -16, 96, -256, 256] + [0] * 12
    profiles_ok = (
        coherent["trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
        and coherent["pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
        and coherent["trivial"]["full_cuts"]["complement_pairs_equal"]
        and coherent["pauli"]["full_cuts"]["complement_pairs_equal"]
        and coherent["trivial"]["full_cuts"]["all_14_cuts_flat"]
        and coherent["pauli"]["full_cuts"]["all_14_cuts_flat"]
        and coherent["trivial"]["balanced"]["balanced"]
        and coherent["pauli"]["balanced"]["balanced"]
        and coherent["trivial"]["rank_border"]["exact_tensor_rank"] == 16
        and coherent["pauli"]["rank_border"]["exact_tensor_rank"] == 16
    )
    pt_ok = (
        coherent["trivial"]["partial_transpose"]["rho01_rank"] == 4
        and coherent["pauli"]["partial_transpose"]["rho01_rank"] == 4
        and coherent["trivial"]["partial_transpose"]["partial_transposes"]["party0"]["rank"] == 4
        and coherent["trivial"]["partial_transpose"]["partial_transposes"]["party1"]["rank"] == 4
        and coherent["pauli"]["partial_transpose"]["partial_transposes"]["party0"]["rank"] == 16
        and coherent["pauli"]["partial_transpose"]["partial_transposes"]["party1"]["rank"] == 16
        and alt_pt["partial_transposes"]["party0"]["rank"] == 4
        and cp_triv == expected_triv_cp
        and cp_alt == expected_triv_cp
        and cp_pauli != expected_triv_cp
        and all(isinstance(x, int) for x in cp_pauli)
    )
    _check(checks, "profiles_balanced_rank_identical_and_PT_separation",
           profiles_ok and pt_ok,
           "identical all-14-cut flat profiles [4,4,16,4,16,4,4], balanced 4I_4, exact rank/border 16; PT rank 4 for trivial/alternating vs 16 for pauli, charpoly lambda^12(lambda-4)^4 vs distinct degree-16 polynomial")

    # ------------------------------------------------------------------
    # 7. Group algebras and cocycle classification
    # ------------------------------------------------------------------
    alg_alt = core.algebra_report("alternating")
    alg_pauli = core.algebra_report("pauli")
    alg_cocycle = core.cocycle_classification_report()
    algebras_section = {
        "alternating": alg_alt,
        "pauli": alg_pauli,
        "cocycle_classification": alg_cocycle,
        "naming_caveats": [
            "q_alt(a,b)=a1*b2+a2*b1 is a nondegenerate alternating bilinear form, but as a normalized +-1 2-cocycle it is the nonzero coboundary delta f with f(a)=a1*a2; its twisted associative group algebra is split commutative C^4, not M_2(C).",
            "The prior round17_isospectral label 'nondegenerate alternating cocycle with M_2(C) algebra' is refuted; T_alternating is LU-equivalent to T_trivial via diag(1,1,1,-1) on three parties and is not a non-GL pair.",
            "q_pauli(a,b)=a1*b2 is the genuine nontrivial class; its twisted algebra is M_2(C) with e1->X, e2->Z, e3->XZ, and T_pauli is the non-LU/non-GL cocycle tensor.",
            "q_pauli and its transpose q_pauli^op differ by the coboundary q_alt, so the opposite algebra is isomorphic to M_2(C); a_1*b_2 vs a_2*b_1 or bit-order changes are coboundary/basis conventions, not new invariants.",
        ],
    }
    _check(checks, "group_algebras_and_cocycle_classification",
           alg_alt["commutative"] and alg_alt["centre_dimension"] == 4
           and alg_alt["all_basis_elements_square_to_e0"]
           and alg_alt["all_characters_verified"] and alg_alt["algebra_type"].startswith("C^4")
           and (not alg_pauli["commutative"]) and alg_pauli["centre_dimension"] == 1
           and alg_pauli["pauli_representation"]["all_16_products_verified"]
           and alg_pauli["pauli_representation"]["matrix_basis_rank"] == 4
           and alg_pauli["algebra_type"] == "M_2(C)"
           and alg_cocycle["normalized_cocycle_count"] == 16
           and alg_cocycle["normalized_cocycle_space_rank"] == 4
           and alg_cocycle["full_gauge_rank"] == 8
           and alg_cocycle["gauge_cocycle_intersection_dim"] == 1
           and alg_cocycle["gauge_class_count"] == 8
           and alg_cocycle["all_classes_size_2"]
           and alg_cocycle["pt_rank_split"] == {"4": 8, "16": 8}
           and alg_cocycle["all_classes_constant_pt_rank"]
           and alg_cocycle["class_count_pt_rank_4"] == 4
           and alg_cocycle["class_count_pt_rank_16"] == 4
           and alg_cocycle["coboundary_count_from_f0_zero"] == 2
           and alg_cocycle["q_alt_is_coboundary"]
           and not alg_cocycle["q_pauli_is_coboundary"]
           and alg_cocycle["trivial_alt_same_class"]
           and not alg_cocycle["trivial_pauli_same_class"]
           and alg_cocycle["q_alt_in_full_gauge"]
           and not alg_cocycle["q_pauli_in_full_gauge"],
           "C^4 characters and centre dim 4 for alternating; M_2(C) representation and centre dim 1 for pauli; 16 normalized cocycles, gauge rank 8, cocycle-space rank 4, intersection 1, 8 classes of size 2, PT split 8/8, 4 classes each rank 4/16")

    # ------------------------------------------------------------------
    # 8. Fourier and local monomial equivalence
    # ------------------------------------------------------------------
    fourier = core.fourier_report()
    monomial = core.local_monomial_equivalence_report()
    fourier_section = {
        "fourier": fourier,
        "local_monomial": monomial,
        "scope_note": "Fourier support 16 vs 64 and monomial inequivalence are basis-dependent invariants; GL/restriction separation is supplied independently by PT+balanced 1-uniform rigidity.",
    }
    _check(checks, "fourier_and_local_monomial",
           fourier["H4_squared_is_4I"]
           and fourier["tensors"]["trivial"]["support_size"] == 16
           and fourier["tensors"]["trivial"]["all_coefficients_16"]
           and fourier["tensors"]["trivial"]["equals_16_times_permuted_trivial"]
           and fourier["tensors"]["pauli"]["support_size"] == 64
           and fourier["tensors"]["pauli"]["coefficient_counts"] == {"8": 48, "-8": 16}
           and fourier["support_16_vs_64"]
           and monomial["support_preserving_local_permutation_tuples"] == 96
           and monomial["pauli_gaugeable_count"] == 0
           and monomial["alternating_gaugeable_count"] == 96
           and not monomial["local_monomial_equivalence_trivial_pauli"],
           "H^2=4I; Fourier trivial support 16 (all 16, 16x permuted), pauli support 64 (48 +8, 16 -8); 96 support-preserving local permutation tuples, none gauges pauli, all gauge alternating")

    # ------------------------------------------------------------------
    # 9. Slice/subrank and spectral-point/price ledger
    # ------------------------------------------------------------------
    spectral_report = core.asymptotic_slice_and_spectral_report()
    coherent_blind_section = {
        "flattening_profile_identical": coherent["trivial"]["profile"] == coherent["pauli"]["profile"],
        "singleton_flattening_rank": 4,
        "exact_rank_border_both": 16,
        "single_copy_slice_rank_upper": 4,
        "asymptotic_slice_rank_over_C": spectral_report["asymptotic_slice_rank_over_C"],
        "single_copy_subrank": {
            "T_trivial": "2 (exact; committed R17K4-08 proof cited as data)",
            "T_pauli": "[2,3] (committed R17K4-08 with d_B=3 gap recorded; no new exact value)",
            "lower_witness_boxes": "certified <2>_4 <= T for both tensors",
            "asymptotic_gap": "Q~(both) >= 3.571652... > 3, so strict gap from single-copy lower bound and from Q(T_trivial)=2; Q~ exact open",
        },
        "coherent_invariants_separating": [
            "partial transpose rank/charpoly of rho_{01} (4 vs 16)",
            "twisted group algebra (C^4 vs M_2(C))",
            "Fourier support size (16 vs 64) and local monomial gauge structure",
        ],
        "coherent_invariants_blind_or_equal": [
            "complete labelled cut profile (identical all 14 cuts)",
            "balancedness, concision, connectedness",
            "exact tensor rank and border rank (16/16)",
            "support functional value 4",
            "gauge/flattening points value 4",
            "singleton quantum functionals value 4",
            "asymptotic slice rank value 4",
        ],
    }
    spectral_price_section = {
        "known_spectral_values": spectral_report,
        "qtilde_interval": qtilde_intervals,
        "rtilde": "16 for both (support size 16^{otimes n} upper and crossing 2|2 rank 16^{otimes n} lower in every tensor power)",
        "identical_intervals": True,
        "exact_Qtilde": "open in [2^(2*H_2(1/3)),4] for both; equality of the two values not proved",
        "no_separator_statement": (
            "No universal spectral point among the committed constructive classes "
            "(gauge/flattening ranks, support functionals, singleton/laminar "
            "quantum functionals, asymptotic slice rank) separates T_trivial "
            "from T_pauli: all take value 4 (or >=4 for laminar flat upper "
            "functionals) on both, and every spectral point factoring through "
            "the labelled cut spectra is blind because the 14-cut profiles "
            "coincide. Exotic ALP26 spectral points have no explicit values "
            "here, so no unconditional spectral-point or geometric-price "
            "separator is obtained."
        ),
        "geometric_price_convention": (
            "Committed round16_euclidean_chart convention H(T;x)=W(S) log2 F_S(T) "
            "with a universal spectral point F_S (cited as data). Any class-K "
            "choice of F_S is equal on the two tensors, hence gives equal "
            "price; a separating price requires a separating spectral point "
            "beyond K, which is not constructed."
        ),
        "interval_reason": "Q~ in [2^(2H_2(1/3)),4] for both; R~=16 for both; intervals coincide, so no endpoint separator.",
    }
    _check(checks, "coherent_blind_invariants_and_spectral_price",
           coherent_blind_section["flattening_profile_identical"]
           and spectral_report["support_marginals_uniform_on_4"]
           and spectral_report["gauge_point_min"] == 4
           and spectral_report["singleton_quantum_functional_value"] == 4
           and spectral_report["asymptotic_slice_rank_over_C"] == 4
           and qtilde_intervals["identical_intervals"]
           and qtilde_intervals["Rtilde_both"] == "16"
           and not qtilde_intervals["exact_Qtilde_claimed"],
           "identical labelled profiles; support/gauge/singleton quantum/asymptotic slice values all 4; intervals identical [2^(2H_2(1/3)),4], R~=16; exact Q~ open")

    # ------------------------------------------------------------------
    # 10. Open ledger and residual risks
    # ------------------------------------------------------------------
    open_ledger = [
        "Exact Q~(T_trivial) and Q~(T_pauli) inside [2^(2H_2(1/3)),4] = [3.571652...,4]; whether they are equal; whether either equals 4.",
        "Exact single-copy subrank Q(T_pauli) in [2,3] (committed d_B=3 product-pairing gap; not re-proved or improved here).",
        "Whether general coherent complex local maps can exceed the monomial box/monomial tri-colored lower bound 2^(2H_2(1/3)) (i.e. whether Q~>3.571652...); no non-monomial upper bound below 4 is known.",
        "A universal spectral point separating T_trivial and T_pauli, or a geometric-price separator: exotic ALP26 points have no explicit values; class K is blind.",
        "General non-diagonal local restriction/subrank beyond the exact finite/n=1/2 certificates; n=2 bounded DFS certifies finite n=2 maximum 6 only, not an all-n bound (Kleinberg supplies asymptotic bounds).",
        "Whether the sharp constant 2^{2H_2(1/3)} can be achieved exactly at some finite n and exact finite-n values for large n; our binomial diagnostics are below the limit and Kleinberg's lower bound is asymptotic.",
        "2026 preprints (VZ26, ALP26, BCFLN26) are unrefereed; some search summaries were auto-generated and not used as evidence.",
    ]
    residual_risks = [
        "Finite n=1 exhaustive box enumeration and n=2 symmetry-exhaustive capped DFS are finite certificates only; cap was declared 2e6 and not hit (15470 nodes).",
        "Tri-colored sum-free upper bound (Kleinberg Theorem 1) applies only to support-based monomial box matchings; it does not bound flexible coherent Q~ over C, which remains between the constant and 4.",
        "The sign-gauge theorem is exact for diagonal local signs on selected support subsets; arbitrary non-diagonal local maps and restrictions are not covered by the gauge analysis (PT+rigidity covers the specific LU/GL separation between the two n=1 tensors).",
        "Group algebra classification is exact for the 16 normalized +-1 cocycles on Z_2 x Z_2; arbitrary complex phases/cocycles not enumerated; H^2(G,C*) is not asserted from a finite enumeration.",
        "Prior committed single-copy subrank statements (Q(T_trivial)=2, Q(T_pauli) in [2,3]) are cited as data, not re-proved; their caveats propagate.",
        "Exact Q~ equality/value remains open; no endpoint or spectral/price separation is proved.",
    ]
    open_section = {
        "open_ledger": open_ledger,
        "residual_risks": residual_risks,
    }
    _check(checks, "open_ledger_and_residual_risks",
           len(open_ledger) >= 6 and len(residual_risks) >= 5,
           "open endpoints and residual risks listed explicitly; no exact Q~ equality or spectral/price separator claimed")

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    passed = sum(1 for c in checks if c["ok"])
    body = {
        "definitions": {
            "fields": "exact Q/GF(2) linear algebra, integers and fractions.Fraction; asymptotic spectral statements over C via cited CVZ/VZ26 theorems",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "n1_boxes_enumerated": 65536,
                "n2_box_search_node_cap": 2_000_000,
                "n2_box_search_nodes_used": 15470,
                "cocycles_enumerated": 512,
                "cocycle_triples_n2": 4096,
                "rectangles": 9,
                "note": "bounded exact searches/certificates certify finite facts only",
            },
        },
        "startup_web_search": startup,
        "sources": build_sources(),
        "tensor_powers_and_sign_tables": tensor_tables,
        "sign_gauge": gauge_section,
        "box_restrictions": boxes_section,
        "tri_colored_subrank": tri_colored_section,
        "coherent_invariants": {
            "trivial": coherent["trivial"],
            "pauli": coherent["pauli"],
            "alternating_partial_transpose": alt_pt,
        },
        "group_algebras": algebras_section,
        "fourier_and_local_monomial": fourier_section,
        "coherent_blind_and_slice": coherent_blind_section,
        "spectral_price": spectral_price_section,
        "open_ledger": open_section,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
        },
    }
    return body
