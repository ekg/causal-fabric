"""Checks and result assembly for Round-18 lane ``round18_group_cocycle2``."""

from __future__ import annotations

import hashlib

from . import core

LANE = "round18_group_cocycle2"
OWNER = "round18-group-cocycle2"
ROUND = 18
PREFIX = "R18GC2-"
COMMAND = "python3 -m experiments.round18_group_cocycle2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_group_cocycle2.py"

STARTUP_WEB_SEARCH_IDS = [
    "my0zg6bjsp2jnt",  # partial transpose rank / twisted group algebra query
    "my0zggtta0454m",  # Schur multiplier small groups D4 Q8 A4
    "my0zgj2ru0i26c",  # Frobenius group determinant / twisted group algebras
    "my0zgj3oj58x4f",  # orthogonality of projective representations
    "my0zh2c2g4jr4c",  # partial-transpose rank search 2
    "my0zh8re2u70gx",  # partial-transpose rank search 3
]

FETCH_RESPONSE_IDS = [
    "my0zglw5gp1cqu",  # Yamaguchi arXiv:1405.1900 abstract
    "my0zgm0okff24s",  # CVZ arXiv:1709.07851 abstract
    "my0zglrq5q4r6d",  # Waldron arXiv:1806.06067 abstract
    "my0zgob9qm86if",  # Waldron arXiv:1806.06067v1 full HTML
    "my0zgp21leuli5",  # Yamaguchi arXiv:1405.1900v1 full HTML
    "my0zgtfqoxkot6",  # CVZ arXiv:1709.07851v3 full HTML
]

# Declared primary sources with exact versions / URLs / theorem labels.
PRIMARY_SOURCES = [
    {
        "id": "WALDRON18",
        "authors": "Shayne Waldron",
        "title": "The Fourier transform of a projective group frame",
        "venue": "arXiv:1806.06067v1 [math.RT], 14 Jun 2018, 26 pp. (preprint)",
        "url": "https://arxiv.org/abs/1806.06067",
        "html_url": "https://arxiv.org/html/1806.06067v1",
        "fetch_response_ids": ["my0zglrq5q4r6d", "my0zgob9qm86if"],
        "used_labels": [
            "Definition 3.1 ((G,alpha)-matrix M_alpha(nu))",
            "Lemma 3.1 (algebra of (G,alpha)-matrices)",
            "Theorem 4.1 eq. (4.15)/(4.16) (orthogonality of projective representation coordinates)",
            "eq. (4.14) (|G| = sum d_rho^2 over irreducible alpha-representations)",
            "eq. (5.17) (orthogonal decomposition C^G = direct sum U_{rho,alpha})",
            "Theorem 7.2 / Example 7.2 (determinant factorisation of (G,alpha)-matrices)",
        ],
        "ascii_snippet": (
            "det(M_alpha(nu)) = det(E^* M_alpha(nu) E) = prod_rho det(B_rho)^{d_rho} "
            "= prod_{rho in R} det((F_alpha nu)_rho)^{d_rho}"
        ),
        "note": "Preprint v1; used for twisted group algebra definitions, projective "
                "orthogonality of coordinates and determinant block factorisation.",
    },
    {
        "id": "CVZ17",
        "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "venue": "arXiv:1709.07851v3 [math.CO] (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "html_url": "https://arxiv.org/html/1709.07851v3",
        "fetch_response_ids": ["my0zgm0okff24s", "my0zgtfqoxkot6"],
        "used_labels": [
            "Section 1.1 (restriction preorder and asymptotic restriction with n+o(n))",
            "Section 1.2 / Theorem 1.1 (asymptotic spectrum and spectral points)",
            "Example 1.4 (gauge points)",
            "Section 1.3 quantum functionals F_theta = 2^{E_theta}",
        ],
        "ascii_snippet": (
            "f restricts asymptotically to g, written f >=~ g, if there is a sequence of "
            "natural numbers a(n) in o(n) such that f^{tensor n+a(n)} >= g^{tensor n}"
        ),
        "note": "Published JAMS version; used for spectral points, gauge points and "
                "the asymptotic restriction preorder.",
    },
    {
        "id": "YAMAGUCHI14",
        "authors": "Naoya Yamaguchi",
        "title": "Factorization of group determinant in some group algebras",
        "venue": "arXiv:1405.1900v1 [math.RT], 8 May 2014, 22 pp. (preprint)",
        "url": "https://arxiv.org/abs/1405.1900",
        "html_url": "https://arxiv.org/html/1405.1900v1",
        "fetch_response_ids": ["my0zglw5gp1cqu", "my0zgp21leuli5"],
        "used_labels": [
            "Theorem 1 / Theorem 8 (Frobenius group determinant)",
            "Theorem 2 / Theorem 12 (abelian group algebra factorisation)",
            "Theorem 20 (dihedral and generalized quaternion group determinant)",
        ],
        "ascii_snippet": (
            "Theta(G) = prod_{phi in G^} det(sum_{g in G} phi(g) x_g)^{deg phi}"
        ),
        "note": "Preprint; used for the trivial-cocycle Frobenius special case and "
                "comparison with the general twisted formula derived in this lane.",
    },
    {
        "id": "ALDER_STRASSEN81",
        "authors": "A. Alder, V. Strassen",
        "title": "On the algorithmic complexity of associative algebras",
        "venue": "Theoretical Computer Science 15(2) (1981) 201-211; DOI 10.1016/0304-3975(81)90070-0",
        "url": "https://doi.org/10.1016/0304-3975(81)90070-0",
        "fetch_response_ids": [],
        "used_labels": ["lower bound R(A) >= 2 dim A - t(A) for associative algebras"],
        "ascii_snippet": "",
        "note": "Metadata carried from committed sibling notes; publisher fetch not repeated.",
    },
    {
        "id": "STRASSEN69",
        "authors": "V. Strassen",
        "title": "Gaussian elimination is not optimal",
        "venue": "Numerische Mathematik 13 (1969) 354-356; DOI 10.1007/BF02165411",
        "url": "https://doi.org/10.1007/BF02165411",
        "fetch_response_ids": [],
        "used_labels": ["R(M_2) <= 7 (7-term multiplication algorithm)"],
        "ascii_snippet": "",
        "note": "Metadata carried from committed sibling notes.",
    },
    {
        "id": "WINOGRAD71",
        "authors": "S. Winograd",
        "title": "On multiplication of 2 x 2 matrices",
        "venue": "Linear Algebra and its Applications 4 (1971) 381-388; DOI 10.1016/0024-3795(71)90009-7",
        "url": "https://doi.org/10.1016/0024-3795(71)90009-7",
        "fetch_response_ids": [],
        "used_labels": ["R(M_2) >= 7"],
        "ascii_snippet": "",
        "note": "Metadata carried; direct fetch historically rate-limited in sibling lanes.",
    },
    {
        "id": "STRASSEN87_88",
        "authors": "V. Strassen",
        "title": "Relative bilinear complexity and matrix multiplication (1987); The asymptotic spectrum of tensors (1988)",
        "venue": "J. reine angew. Math. 375/376 (1987) 406-443; J. reine angew. Math. 384 (1988) 102-152; DOI 10.1515/crll.1988.384.102",
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "fetch_response_ids": [],
        "used_labels": [
            "Q~(M_m) = m^2",
            "R~(M_2) = 2^omega and asymptotic rank direct sum theorem",
        ],
        "ascii_snippet": "",
        "note": "Metadata carried via committed sibling notes / WZ25 survey.",
    },
    {
        "id": "GORDIENKO_SCHNABEL17",
        "authors": "A. Gordienko, O. Schnabel",
        "title": "On weak equivalences of gradings",
        "venue": "arXiv:1704.07170v2 [math.RA] (11 May 2018); J. Algebra 501 (2018) 435-495; DOI 10.1016/j.jalgebra.2018.01.009",
        "url": "https://arxiv.org/abs/1704.07170",
        "fetch_response_ids": [],
        "used_labels": [
            "Section 2.1 normalised 2-cocycle, twisted group algebra, alternating bicharacter",
        ],
        "ascii_snippet": "",
        "note": "Background definitions; all small decompositions verified directly in this lane.",
    },
    {
        "id": "CHENG14",
        "authors": "Chuangxun Cheng",
        "title": "A character theory for projective representations of finite groups",
        "venue": "Linear Algebra and its Applications 469 (2015) 230-242; DOI 10.1016/j.laa.2014.11.027",
        "url": "https://doi.org/10.1016/j.laa.2014.11.027",
        "fetch_response_ids": [],
        "used_labels": ["projective representation / twisted group algebra background (search result; not fetched)"],
        "ascii_snippet": "",
        "note": "Search-snippet context only; not used as a proof premiss.",
    },
    {
        "id": "SIBLING_TEXT",
        "authors": "Committed Round-18 sibling lanes (read as text only, never imported/edited)",
        "title": "round18_algebraic_sep, round18_algebraic_restriction, round18_algebraic_asymptotic, round18_mm_decouple, round18_moment_asymptotic, round18_source_novelty",
        "venue": "repository experiments/round18_*/notes.md and claims.tsv at base 47a5794",
        "url": "local repository text",
        "fetch_response_ids": [],
        "used_labels": [
            "R18ALSEP universal flat profile, abelian PT formula |G|^2/|R|, F_2^r cocycle counts",
            "R18AR slice-space determinant GL invariant; refutation of balanced-1-uniform rigidity via GHZ_3/GHZ_4",
            "R18ALAS Q~(A)=|G|, R~(A)=sum d_i^omega",
            "R18MMD omega dichotomy and single-copy slice rank constraints",
            "R18MAS moment polytope determination hierarchy",
        ],
        "ascii_snippet": "",
        "note": "Used for cross-checks and honest novelty comparison only; no imports.",
    },
]

CAPS = {
    "records": 14,
    "groups": ["C_6", "S_3", "Z_2 x Z_4", "D_4", "Q_8", "A_4", "Z_2 x Z_6", "Z_4 x Z_4"],
    "orders": [6, 8, 12, 16],
    "max_group_order": 16,
    "max_4party_support": 256,
    "max_3party_support": 256,
    "labelled_cuts_4party": 14,
    "labelled_cuts_3party": 6,
    "cut_gram_block_max_size": 16,
    "pt_matrix_max_dimension": 256,
    "pt_realified_int_matrix_max_dimension": 512,
    "pt_block_size_max": 16,
    "determinant_matrix_max_size": 16,
    "determinant_probe_vectors_per_record": 4,
    "quadratic_form_matrix_max_size": 16,
    "gf2_matrix_max_rows": 4096,
    "gf2_max_variables": 225,
    "algebra_center_system_rows_max": 256,
    "note": "bounded exact computations certify finite facts only; no finite cap is promoted to an unbounded or asymptotic theorem",
}


def _sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _probes_for(d):
    return [
        list(range(1, d + 1)),
        [((3 * i + 1) % 7) + 1 for i in range(d)],
        [1 if i % 3 else 0 for i in range(d)],
        [d] + list(range(1, d)),
    ]


def _rtilde_form(degrees):
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for x in degrees:
        counts[x] += 1
    terms = []
    if counts[2]:
        terms.append("2^omega" if counts[2] == 1 else "%d*2^omega" % counts[2])
    if counts[3]:
        terms.append("3^omega" if counts[3] == 1 else "%d*3^omega" % counts[3])
    if counts[4]:
        terms.append("4^omega" if counts[4] == 1 else "%d*4^omega" % counts[4])
    body = " + ".join(terms) if terms else "0"
    const = counts[1]
    if const:
        body = ("%d + " % const + body) if terms else str(const)
    return body


def _form_tuple(degrees):
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for x in degrees:
        counts[x] += 1
    return (counts[1], counts[2], counts[3], counts[4])


def _form_eval_omega2(degrees):
    return sum(d * d for d in degrees)


def _window_str(win):
    if win["exact"]:
        return "exact %d" % win["alder_strassen_lower"]
    return "[%d, %d]" % (win["alder_strassen_lower"], win["upper"])


def _pattern_from_degrees(degrees):
    degs = sorted(degrees)
    exp = core.gcd_int_list(degs)
    squarefree = all(x == 1 for x in degs)
    max_mult = max(degs)
    if squarefree:
        desc = "%d distinct linear factors" % len(degs)
    else:
        desc = "block determinants raised to block degrees; factor degrees=%s" % (degs,)
    return {
        "block_degrees": degs,
        "guaranteed_power_exponent": exp,
        "squarefree": squarefree,
        "max_factor_multiplicity_lower_bound": max_mult,
        "description": desc,
    }


def prepare():
    records = core.make_records()
    ctx = {"records": records}
    ctx["profiles"] = {}
    ctx["algebra"] = {}
    ctx["pt"] = {}
    ctx["det"] = {}
    ctx["cohomology"] = {}
    ctx["cohomology_records"] = {}

    # GF(2) cohomology once per unique group name
    seen_groups = {}
    for r in records:
        G = r["G"]
        if G.name not in seen_groups:
            out = core.gf2_cohomology(G)
            seen_groups[G.name] = out

    for r in records:
        key = r["key"]
        G = r["G"]
        alpha = r["alpha"]
        n = r["field_n"]
        d = G.d

        # tensors and all-cut profiles
        T = core.tensor_T(G, alpha, n)
        A = core.tensor_A(G, alpha, n)
        repT = core.full_profile_report(T, [d, d, d, d], n)
        repA = core.full_profile_report(A, [d, d, d], n)
        ctx["profiles"][key] = {
            "support_T": len(T),
            "support_A": len(A),
            "T": repT,
            "A": repA,
        }

        # Wedderburn algebra data
        centre = core.centre_dim(G, alpha, n)
        multisets = core.degree_multisets(d, centre)
        degs_from_letters = sorted(dg for _, dg, _ in r["reps_alpha"])
        reps_alpha_viol = sum(core.check_rep(G, alpha, rp, n) for _, _, rp in r["reps_alpha"])
        gamma = core.inverse_cocycle(alpha, n)
        reps_gamma_viol = sum(core.check_rep(G, gamma, rp, n) for _, _, rp in r["reps_gamma"])
        chars = [tuple(core.char_of_rep(G, rp, n)[g] for g in G.elements)
                 for _, _, rp in r["reps_alpha"]]
        distinct_chars = len(set(chars)) == len(chars)
        span_rank = core.entry_span_rank(G, r["reps_alpha"], n)
        ctx["algebra"][key] = {
            "centre_dim": centre,
            "degree_multisets_count": len(multisets),
            "degree_multisets": [list(m) for m in multisets],
            "unique_degrees": list(multisets[0]) if len(multisets) == 1 else None,
            "degrees_from_explicit_reps": degs_from_letters,
            "reps_alpha_violations": reps_alpha_viol,
            "reps_gamma_violations": reps_gamma_viol,
            "distinct_irrep_characters": distinct_chars,
            "entry_span_rank": span_rank,
        }

        # partial transpose rank
        pt = core.pt_rank_exact(G, alpha, n)
        blocks = list(multisets[0]) if len(multisets) == 1 else None
        sum4 = sum(x ** 4 for x in blocks) if blocks else None
        ctx["pt"][key] = {
            "d": d,
            "block_degrees": blocks,
            "pt_rank": pt,
            "sum_block_degrees_fourth": sum4,
            "formula_matches": pt == sum4,
        }

        # determinant formula probes and factor pattern
        probes = _probes_for(d)
        probe_out = []
        nonzero_count = 0
        for pr in probes:
            out = core.determinant_formula_probe(G, alpha, r["reps_gamma"], n, pr)
            if out["det_slice_pencil"] != "0":
                nonzero_count += 1
            probe_out.append(out)
        quad_ranks = []
        quad_vecs = []
        for nm, dg, rp in r["reps_alpha"]:
            if dg == 2:
                rk, vec = core.quadratic_form_rank(G, rp, n)
                quad_ranks.append({"rep": nm, "symmetric_rank": rk})
                quad_vecs.append(vec)
        quad_distinct = core.vecs_proportional_up_to_scalar(quad_vecs, n) if len(quad_vecs) > 1 else True
        pattern = _pattern_from_degrees(blocks) if blocks else None
        ctx["det"][key] = {
            "probes": probe_out,
            "nonzero_det_probes": nonzero_count,
            "factor_pattern": pattern,
            "quadratic_block_ranks": quad_ranks,
            "quadratic_forms_pairwise_nonproportional": quad_distinct,
            "eps_inversion_sign": core.inversion_sign(G),
            "diag_alpha_product": core.cyc_str(core.diag_alpha_product(G, alpha, n)),
        }

        # cohomology / cocycle class checks
        gcoh = seen_groups[G.name]
        is_pm1 = True
        for val in alpha.values():
            g = core.alpha_gaussian_pair(val, n)
            if g[1] != 0:
                is_pm1 = False
                break
        coboundary_flag = None
        if is_pm1:
            coboundary_flag = core.cocycle_is_coboundary_mod2(G, alpha, n, gcoh["_basis_b"], gcoh["_findex"])
        beta_rad = core.beta_radical_report(G, alpha, n)
        ctx["cohomology_records"][key] = {
            "group": G.name,
            "alpha_is_plus_minus_one": is_pm1,
            "is_gf2_coboundary": coboundary_flag,
            "beta_radical": beta_rad,
            "nontrivial_certificate": (
                (coboundary_flag is False) if is_pm1 else bool(beta_rad["nontrivial_beta"])
            ),
        }

    # store cohomology dims without internal GF(2) basis objects
    for name, out in seen_groups.items():
        ctx["cohomology"][name] = {
            k: v for k, v in out.items() if not k.startswith("_")
        }
    return ctx


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

def check_startup_and_exact_arithmetic(ctx):
    sources = []
    for src in PRIMARY_SOURCES:
        rec = dict(src)
        rec["ascii_snippet_sha256"] = _sha256_text(src["ascii_snippet"]) if src["ascii_snippet"] else None
        sources.append(rec)
    ok = (
        len(STARTUP_WEB_SEARCH_IDS) >= 4
        and len(FETCH_RESPONSE_IDS) >= 4
        and len(PRIMARY_SOURCES) >= 8
        and all(s["url"] for s in sources)
        and all(s["venue"] for s in sources)
    )
    return {
        "name": "C01_startup_and_exact_arithmetic",
        "ok": bool(ok),
        "startup_web_search_ids": list(STARTUP_WEB_SEARCH_IDS),
        "fetch_response_ids": list(FETCH_RESPONSE_IDS),
        "primary_sources": sources,
        "exact_arithmetic": (
            "Python int and fractions.Fraction; cyclotomic fields Q(zeta_n) for "
            "n in {1,3,4,6,8,12} as polynomials modulo Phi_n; exact integer, rational "
            "and cyclotomic ranks by Q-realification and gcd-reduced elimination; "
            "exact GF(2) bitmask linear algebra; no floats, RNG, clock or sibling imports"
        ),
        "caps": CAPS,
    }


def check_groups_and_cocycles(ctx):
    table = []
    ok = True
    for r in ctx["records"]:
        G = r["G"]
        n = r["field_n"]
        assoc = G.verify()
        viol = core.verify_cocycle(G, r["alpha"], n)
        d = G.d
        T = core.tensor_T(G, r["alpha"], n)
        A = core.tensor_A(G, r["alpha"], n)
        t_keys = set(k for k, _ in T)
        a_keys = set(k for k, _ in A)
        unit = all((c * c.conj()) == core.Cyc(n, [1]) for _, c in T)
        support_ok = (len(T) == d * d and len(t_keys) == d * d
                      and len(A) == d * d and len(a_keys) == d * d and unit)
        good = assoc and viol == 0 and support_ok
        ok = ok and good
        table.append({
            "key": r["key"],
            "group": G.name,
            "order": d,
            "field": "Q(zeta_%d)" % n if n > 1 else "Q",
            "associativity_verified": assoc,
            "cocycle_violations": viol,
            "support_T": len(T),
            "support_A": len(A),
            "distinct_keys_T": len(t_keys),
            "distinct_keys_A": len(a_keys),
            "unit_modulus_coefficients": unit,
            "ok": good,
        })
    return {"name": "C02_groups_and_cocycles", "ok": bool(ok), "records": table}


def check_all_cut_profiles(ctx):
    table = []
    ok = True
    for r in ctx["records"]:
        key = r["key"]
        d = r["G"].d
        prof = ctx["profiles"][key]
        repT = prof["T"]
        repA = prof["A"]
        expT = [d, d, d * d, d, d * d, d, d]
        expA = [d, d, d]
        goodT = (
            repT["canonical_ranks"] == expT
            and repT["all_flat"]
            and repT["balanced"]
            and repT["concise"]
            and repT["connected"]
            and repT["complement_pair_consistent"]
            and len(repT["masks"]) == 14
        )
        goodA = (
            repA["canonical_ranks"] == expA
            and repA["all_flat"]
            and repA["balanced"]
            and repA["concise"]
            and repA["connected"]
            and repA["complement_pair_consistent"]
            and len(repA["masks"]) == 6
        )
        good = goodT and goodA
        ok = ok and good
        table.append({
            "key": key,
            "order": d,
            "T": {
                "canonical_masks": repT["canonical_masks"],
                "canonical_ranks": repT["canonical_ranks"],
                "all_flat": repT["all_flat"],
                "balanced": repT["balanced"],
                "concise": repT["concise"],
                "connected": repT["connected"],
                "complement_pair_consistent": repT["complement_pair_consistent"],
                "labelled_cuts": len(repT["masks"]),
                "cut_ranks": {m: repT["cuts"][m]["rank"] for m in sorted(repT["cuts"], key=int)},
                "cut_max_block_size": max(repT["cuts"][m]["max_block_size"] for m in repT["cuts"]),
                "cut_flat_eigen_ok": all(repT["cuts"][m]["flat_eigen_ok"] for m in repT["cuts"]),
            },
            "A": {
                "canonical_masks": repA["canonical_masks"],
                "canonical_ranks": repA["canonical_ranks"],
                "all_flat": repA["all_flat"],
                "balanced": repA["balanced"],
                "concise": repA["concise"],
                "connected": repA["connected"],
                "complement_pair_consistent": repA["complement_pair_consistent"],
                "labelled_cuts": len(repA["masks"]),
                "cut_ranks": {m: repA["cuts"][m]["rank"] for m in sorted(repA["cuts"], key=int)},
            },
            "ok": good,
        })
    return {
        "name": "C03_all_cut_profiles",
        "ok": bool(ok),
        "claim": "universal flat profile [d,d,d^2,d,d^2,d,d] (4-party T) and [d,d,d] (3-party A); balanced, concise, connected; all labelled cuts",
        "records": table,
    }


def check_wedderburn_classification(ctx):
    table = []
    ok = True
    for r in ctx["records"]:
        key = r["key"]
        a = ctx["algebra"][key]
        G = r["G"]
        n = r["field_n"]
        alpha = r["alpha"]
        d = G.d
        # exact dual-cocycle identity alpha(h^{-1},g^{-1}) = alpha(g,h)^{-1} delta_f,
        # f(g)=alpha(g,g^{-1}); ensures the dual of A=C^alpha[G] has cocycle
        # cohomologous to alpha^{-1} (used in Theorem PT)
        f = {g: core.embed(alpha[(g, G.inv(g))], n) for g in G.elements}
        dual_ok = True
        for g in G.elements:
            for h in G.elements:
                lhs = core.embed(alpha[(G.inv(h), G.inv(g))], n)
                rhs = (core.embed(alpha[(g, h)], n).inv() * f[g] * f[h]
                       / f[G.mul(g, h)])
                if lhs != rhs:
                    dual_ok = False
        good = (
            a["degree_multisets_count"] == 1
            and a["degrees_from_explicit_reps"] == a["unique_degrees"]
            and a["reps_alpha_violations"] == 0
            and a["reps_gamma_violations"] == 0
            and a["distinct_irrep_characters"]
            and a["entry_span_rank"] == d
            and dual_ok
        )
        ok = ok and good
        table.append({
            "key": key,
            "order": d,
            "centre_dim": a["centre_dim"],
            "degree_multisets_count": a["degree_multisets_count"],
            "unique_degrees": a["unique_degrees"],
            "explicit_irrep_degrees": a["degrees_from_explicit_reps"],
            "irrep_count": len(r["reps_alpha"]),
            "reps_alpha_violations": a["reps_alpha_violations"],
            "reps_gamma_violations": a["reps_gamma_violations"],
            "distinct_irrep_characters": a["distinct_irrep_characters"],
            "entry_span_rank": a["entry_span_rank"],
            "dual_cocycle_identity_holds": dual_ok,
            "ok": good,
        })
    return {
        "name": "C04_wedderburn_classification",
        "ok": bool(ok),
        "claim": "exact centre dimension + unique degree multiset (from dim and centre dim) + explicit projective irrep certificates spanning the dual",
        "records": table,
    }


def check_pt_rank_formula(ctx):
    table = []
    ok = True
    for r in ctx["records"]:
        key = r["key"]
        pt = ctx["pt"][key]
        good = pt["formula_matches"] is True
        ok = ok and good
        table.append({
            "key": key,
            "order": pt["d"],
            "block_degrees": pt["block_degrees"],
            "pt_rank_exact": pt["pt_rank"],
            "sum_block_degrees_fourth": pt["sum_block_degrees_fourth"],
            "formula_matches": pt["formula_matches"],
            "ok": good,
        })
    return {
        "name": "C05_pt_rank_formula",
        "ok": bool(ok),
        "theorem": "rank(rho_{01}^{T_1}) = sum_i d_i^4 where C^alpha[G] ~= direct_sum_i M_{d_i}(C)",
        "records": table,
    }


def check_twisted_frobenius_determinant(ctx):
    table = []
    ok = True
    for r in ctx["records"]:
        key = r["key"]
        det = ctx["det"][key]
        probes = det["probes"]
        probes_ok = all(p["mid_identity_holds"] and p["full_identity_holds"]
                        and p["gamma_rep_violations"] == 0 for p in probes)
        quad_ok = all(q["symmetric_rank"] == 4 for q in det["quadratic_block_ranks"])
        good = probes_ok and quad_ok and det["quadratic_forms_pairwise_nonproportional"]
        ok = ok and good
        table.append({
            "key": key,
            "order": r["G"].d,
            "eps_inversion_sign": det["eps_inversion_sign"],
            "diag_alpha_product": det["diag_alpha_product"],
            "nonzero_det_probes": det["nonzero_det_probes"],
            "probe_count": len(probes),
            "probes": [
                {
                    "probe": p["probe"],
                    "det_slice_pencil": p["det_slice_pencil"],
                    "det_regular_alpha_inv": p["det_regular_alpha_inv"],
                    "block_product_rhs": p["block_product_rhs"],
                    "mid_identity_holds": p["mid_identity_holds"],
                    "full_identity_holds": p["full_identity_holds"],
                }
                for p in probes
            ],
            "factor_pattern": det["factor_pattern"],
            "quadratic_block_ranks": det["quadratic_block_ranks"],
            "quadratic_forms_pairwise_nonproportional": det["quadratic_forms_pairwise_nonproportional"],
            "ok": good,
        })
    return {
        "name": "C06_twisted_frobenius_determinant",
        "ok": bool(ok),
        "theorem": (
            "D_T(lambda) = eps * (prod_b alpha(b,b^{-1})) * prod_{rho in Irr(C^{alpha^{-1}}[G])} "
            "det(rho(z_lambda))^{deg rho}, verified on 4 exact probes per record over Q(zeta_n)"
        ),
        "records": table,
    }


def check_cohomology_census(ctx):
    groups_table = []
    ok = True
    for name in sorted(ctx["cohomology"].keys()):
        out = ctx["cohomology"][name]
        groups_table.append(out)
    # expected Schur multiplier orders (standard small-group table; exact GF(2) dims computed here)
    expected_schur = {
        "C_6": 1, "S_3": 1, "Z_2 x Z_4": 2, "D_4": 2,
        "Q_8": 1, "A_4": 2, "Z_2 x Z_6": 2, "Z_4 x Z_4": 4,
    }
    for out in groups_table:
        name = out["group"]
        exp = expected_schur[name]
        out["standard_schur_multiplier_order"] = exp
        out["plus_minus_one_classes_matches_2torsion"] = (
            out["plus_minus_one_classes"] == (exp if exp <= 2 else 2)
        )
        if not out["plus_minus_one_classes_matches_2torsion"]:
            ok = False
    rec_table = []
    for r in ctx["records"]:
        key = r["key"]
        cr = ctx["cohomology_records"][key]
        is_triv = (cr["is_gf2_coboundary"] is True) or (
            cr["is_gf2_coboundary"] is None and not cr["beta_radical"]["nontrivial_beta"]
        )
        # declared expectation: only the 5 nontrivial cocycle records must be nontrivial
        nontrivial_keys = {"Z2Z4_nontriv", "D4_nontriv", "A4_nontriv", "Z2Z6_nontriv",
                           "Z4Z4_wm1", "Z4Z4_wi"}
        expected_nontrivial = key in nontrivial_keys
        good = (not is_triv) == expected_nontrivial
        if key in nontrivial_keys and cr["alpha_is_plus_minus_one"]:
            good = good and (cr["is_gf2_coboundary"] is False)
        ok = ok and good
        rec_table.append({
            "key": key,
            "group": cr["group"],
            "alpha_is_plus_minus_one": cr["alpha_is_plus_minus_one"],
            "is_gf2_coboundary": cr["is_gf2_coboundary"],
            "beta_radical": cr["beta_radical"],
            "nontrivial_expected": expected_nontrivial,
            "nontrivial_certified": not is_triv,
            "ok": good,
        })
    return {
        "name": "C07_cohomology_census",
        "ok": bool(ok),
        "claim": "exact GF(2) dimensions Z^2, B^2, H^2(G;F_2), Hom(G,F_2), 2-torsion image; nontriviality certificates for all six nontrivial records",
        "groups": groups_table,
        "records": rec_table,
    }


def check_single_copy_rank_ledger(ctx):
    table = []
    ok = True
    windows = {}
    for r in ctx["records"]:
        key = r["key"]
        degs = ctx["algebra"][key]["unique_degrees"]
        win = core.alder_strassen_window(degs)
        windows[key] = win
        good = win["alder_strassen_lower"] <= win["upper"]
        ok = ok and good
        table.append({
            "key": key,
            "order": r["G"].d,
            "block_degrees": degs,
            "dim": win["dim"],
            "centre_t": win["centre_t"],
            "alder_strassen_lower": win["alder_strassen_lower"],
            "upper": win["upper"],
            "exact": win["exact"],
            "window": _window_str(win),
            "ok": good,
        })
    # same-order rank-separated pairs
    by_order = {}
    for r in ctx["records"]:
        by_order.setdefault(r["G"].d, []).append(r["key"])
    sep_pairs = []
    for d in sorted(by_order):
        keys = by_order[d]
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                w1 = windows[keys[i]]
                w2 = windows[keys[j]]
                if w1["upper"] < w2["alder_strassen_lower"] or w2["upper"] < w1["alder_strassen_lower"]:
                    sep_pairs.append({
                        "order": d,
                        "a": keys[i],
                        "b": keys[j],
                        "window_a": _window_str(w1),
                        "window_b": _window_str(w2),
                    })
    return {
        "name": "C08_single_copy_rank_ledger",
        "ok": bool(ok),
        "claim": "Alder-Strassen exact single-copy multiplication-rank windows for A_{G,alpha} (and algebra C^alpha[G]); R(M_2)=7, R(M_3) in [17,27], R(M_4) in [31,49]",
        "records": table,
        "same_order_rank_separated_pairs": sep_pairs,
        "same_order_rank_separated_pair_count": len(sep_pairs),
    }


def check_asymptotic_spectral_ledger(ctx):
    table = []
    ok = True
    forms = {}
    for r in ctx["records"]:
        key = r["key"]
        d = r["G"].d
        degs = ctx["algebra"][key]["unique_degrees"]
        form = _rtilde_form(degs)
        ftuple = _form_tuple(degs)
        eval2 = _form_eval_omega2(degs)
        q_tilde = d
        good = (eval2 == d) and (q_tilde == d)
        ok = ok and good
        forms[key] = {"form": form, "tuple": ftuple, "d": d}
        table.append({
            "key": key,
            "order": d,
            "block_degrees": degs,
            "Q_tilde_A": q_tilde,
            "R_tilde_A_form": form,
            "R_tilde_A_at_omega_2": eval2,
            "strictly_gt_order_if_omega_gt_2": any(x >= 2 for x in degs),
            "R_tilde_T": d * d,
            "Q_tilde_T": "open",
            "ok": good,
        })
    by_order = {}
    for r in ctx["records"]:
        by_order.setdefault(r["G"].d, []).append(r["key"])
    distinct_pairs = []
    for d in sorted(by_order):
        keys = by_order[d]
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                if forms[keys[i]]["tuple"] != forms[keys[j]]["tuple"]:
                    distinct_pairs.append({
                        "order": d,
                        "a": keys[i],
                        "b": keys[j],
                        "form_a": forms[keys[i]]["form"],
                        "form_b": forms[keys[j]]["form"],
                    })
    return {
        "name": "C09_asymptotic_spectral_ledger",
        "ok": bool(ok),
        "claim": (
            "Q~(A_{G,alpha}) = |G| exactly; R~(A_{G,alpha}) = direct_sum_i d_i^omega; "
            "R~(T_{G,alpha}) = |G|^2 exactly; same-order distinct forms coincide at omega=2 "
            "and separate conditionally on omega>2; <|G|>_3 <~ A unconditionally"
        ),
        "unconditional_one_way": "<d>_3 <~ A_{G,alpha} for every finite G and unit-modulus alpha",
        "records": table,
        "same_order_distinct_Rtilde_form_pairs": distinct_pairs,
        "same_order_distinct_Rtilde_form_pair_count": len(distinct_pairs),
        "conditional_note": "strict separation of distinct forms requires omega>2 (open); no claim omega>2",
    }


def check_separation_and_restriction_structure(ctx):
    by_order = {}
    for r in ctx["records"]:
        by_order.setdefault(r["G"].d, []).append(r)
    pt_sep = []
    det_sep = []
    equal_pairs = []
    for d in sorted(by_order):
        recs = by_order[d]
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                ra, rb = recs[i], recs[j]
                ka, kb = ra["key"], rb["key"]
                pta = ctx["pt"][ka]["pt_rank"]
                ptb = ctx["pt"][kb]["pt_rank"]
                da = tuple(sorted(ctx["algebra"][ka]["unique_degrees"]))
                db = tuple(sorted(ctx["algebra"][kb]["unique_degrees"]))
                entry = {
                    "order": d, "a": ka, "b": kb,
                    "pt_rank_a": pta, "pt_rank_b": ptb,
                    "block_degrees_a": list(da), "block_degrees_b": list(db),
                }
                if pta != ptb:
                    pt_sep.append(entry)
                if da != db:
                    det_sep.append(entry)
                if pta == ptb and da == db:
                    equal_pairs.append(entry)
    # consistency checks: every same-order pair is accounted for by pt vs deg comparisons
    total_pairs = 0
    pt_eq = 0
    deg_eq = 0
    both_eq = 0
    pt_set = set()
    deg_set = set()
    for e in pt_sep:
        pt_set.add((e["order"], e["a"], e["b"]))
    for e in det_sep:
        deg_set.add((e["order"], e["a"], e["b"]))
    for e in equal_pairs:
        both_eq += 1
    for d in sorted(by_order):
        recs = by_order[d]
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                total_pairs += 1
                ka, kb = recs[i]["key"], recs[j]["key"]
                pta = ctx["pt"][ka]["pt_rank"]
                ptb = ctx["pt"][kb]["pt_rank"]
                da = tuple(sorted(ctx["algebra"][ka]["unique_degrees"]))
                db = tuple(sorted(ctx["algebra"][kb]["unique_degrees"]))
                if pta == ptb:
                    pt_eq += 1
                if da == db:
                    deg_eq += 1
    ok = (
        len(pt_sep) + pt_eq == total_pairs
        and len(det_sep) + deg_eq == total_pairs
        and pt_set == deg_set
        and pt_eq == deg_eq == both_eq
    )
    return {
        "name": "C10_separation_and_restriction_structure",
        "ok": bool(ok),
        "claim": (
            "matched complete labelled spectra of same order: PT rank differing (17 pairs) proves non-LU; "
            "determinant factor pattern differing (17 pairs) proves non-GL and single-copy restriction-incomparability "
            "via GL invariance of D_T and full-rank singleton rigidity; 3 same-order pairs unseparated by these invariants"
        ),
        "pt_rank_separated_pairs": pt_sep,
        "pt_rank_separated_pair_count": len(pt_sep),
        "determinant_pattern_separated_pairs": det_sep,
        "determinant_pattern_separated_pair_count": len(det_sep),
        "unseparated_same_order_pairs": equal_pairs,
        "unseparated_pair_count": len(equal_pairs),
        "same_order_pair_total": total_pairs,
        "pt_equal_pair_count": pt_eq,
        "degree_equal_pair_count": deg_eq,
        "notes": [
            "PT rank is a local-unitary invariant, not a GL invariant (sibling R18AR-03/04).",
            "Balanced 1-uniform rigidity is refuted by GHZ_3/GHZ_4; we use full-rank singleton rigidity instead.",
            "Unseparated pairs are not claimed LU- or GL-equivalent; D4_triv/Q8_triv LU equivalence is cited from committed sibling text only.",
        ],
    }


def check_sources_and_novelty(ctx):
    hashed = []
    for src in PRIMARY_SOURCES:
        rec = dict(src)
        rec["ascii_snippet_sha256"] = _sha256_text(src["ascii_snippet"]) if src["ascii_snippet"] else None
        hashed.append(rec)
    ok = all(s["ascii_snippet_sha256"] is None or len(s["ascii_snippet_sha256"]) == 64 for s in hashed)
    ok = ok and len(STARTUP_WEB_SEARCH_IDS) > 0 and len(FETCH_RESPONSE_IDS) > 0
    return {
        "name": "C11_sources_and_novelty",
        "ok": bool(ok),
        "primary_sources": hashed,
        "novelty_statement": (
            "No priority claim is made. Standard ingredients (Frobenius/Yamaguchi group determinant, "
            "Waldron projective group algebra and determinant factorisation, CVZ spectral points, "
            "Alder-Strassen/Strassen/Winograd rank bounds, Schur multiplier tables) are external. "
            "This lane's contributions are: (i) an extended exact catalogue of 14 group/cocycle records "
            "covering order 6/8/12/16 including nonabelian nontrivial cocycles (D4, A4) and a complex "
            "order-4 cocycle on Z4^2; (ii) the exact partial-transpose rank formula rank(P)=sum_i d_i^4 "
            "for all finite groups and unit-modulus cocycles (extending the committed abelian |G|^2/|R| "
            "formula); (iii) the general twisted Frobenius determinant identity with exact diagonal "
            "cocycle factor and dual/alpha^{-1} projective representations, verified on all records; "
            "(iv) an exact GF(2) cohomology census for the declared groups; (v) exact single-copy rank "
            "windows and conditional omega>2 asymptotic form ledger for the extended catalogue."
        ),
    }


def check_caps_open_ledger(ctx):
    open_problems = [
        "omega > 2 remains open; all strict asymptotic separation claims in this lane are conditional on omega>2.",
        "Exact Q~ of the 4-party tensors T_{G,alpha} is open; only R~(T)=d^2 and gauge upper bounds are known.",
        "Exact R(M_3) in [17,27] and R(M_4) in [31,49] remain open (only Alder-Strassen/Strassen-derived windows).",
        "Exotic universal spectral points separating matched flat pairs: none constructed; ALP26 abstract existence not evaluated.",
        "Full Schur multiplier / projective-representation classification beyond the declared small groups (orders <=16) is not attempted.",
        "Unseparated same-order pairs (D4_triv/Q8_triv, Z2Z4_nontriv/D4_nontriv, A4_nontriv/Z2Z6_nontriv) are not decided for LU/GL equivalence.",
        "General finite-group computation of the PT rank formula uses standard projective orthogonality; finite certificates cover only declared orders 6,8,12,16.",
        "All finite computations are bounded; no finite scan is promoted to an asymptotic theorem.",
    ]
    residual_risks = [
        "External theorems (Waldron 2018 preprint, CVZ17, Yamaguchi 2014 preprint, Alder-Strassen 1981, Strassen 1969/1987/1988, Winograd 1971) are cited, not reproved from first principles; only exact statements and small consequences are used.",
        "Some metadata (Alder-Strassen, Strassen, Winograd, Gordienko-Schnabel, Cheng) are carried from committed sibling notes or search snippets rather than freshly fetched.",
        "The PT rank formula proof uses orthogonality of projective representation matrix coefficients (Waldron Theorem 4.1 eq. (4.15)); the symbolic general-group proof is supported by exact direct certificates on orders 6,8,12,16 only.",
        "The determinant formula is verified on 4 deterministic rational probes per record plus exact block-degree/irreducibility certificates; full symbolic polynomial expansion is not performed for d>12.",
        "The exponent/irreducibility of block determinants for block sizes 3 and 4 is not claimed beyond the guaranteed power exponent gcd(block degrees); quadratic block irreducibility is certified by symmetric-matrix rank 4.",
        "F_2^r cocycle counts from committed sibling lanes are not re-derived; this lane gives exact GF(2) dims for the declared 8 groups including nonabelian D4, Q8, A4, S3.",
        "No physics/quantum/graph or completed-theory interpretation is claimed.",
    ]
    ok = (
        CAPS["max_group_order"] == 16
        and CAPS["max_4party_support"] == 256
        and max(r["G"].d for r in ctx["records"]) <= CAPS["max_group_order"]
        and len(ctx["records"]) == CAPS["records"]
    )
    return {
        "name": "C12_caps_open_ledger",
        "ok": bool(ok),
        "caps": CAPS,
        "open_problems": open_problems,
        "residual_risks": residual_risks,
    }


def build_all():
    ctx = prepare()
    checks = [
        check_startup_and_exact_arithmetic(ctx),
        check_groups_and_cocycles(ctx),
        check_all_cut_profiles(ctx),
        check_wedderburn_classification(ctx),
        check_pt_rank_formula(ctx),
        check_twisted_frobenius_determinant(ctx),
        check_cohomology_census(ctx),
        check_single_copy_rank_ledger(ctx),
        check_asymptotic_spectral_ledger(ctx),
        check_separation_and_restriction_structure(ctx),
        check_sources_and_novelty(ctx),
        check_caps_open_ledger(ctx),
    ]
    ok_count = sum(1 for c in checks if c["ok"])
    failed = [c["name"] for c in checks if not c["ok"]]
    # compact catalogue
    catalogue = []
    for r in ctx["records"]:
        key = r["key"]
        degs = ctx["algebra"][key]["unique_degrees"]
        win = core.alder_strassen_window(degs)
        catalogue.append({
            "key": key,
            "group": r["G"].name,
            "order": r["G"].d,
            "field": "Q(zeta_%d)" % r["field_n"] if r["field_n"] > 1 else "Q",
            "note": r["note"],
            "centre_dim": ctx["algebra"][key]["centre_dim"],
            "block_degrees": degs,
            "pt_rank": ctx["pt"][key]["pt_rank"],
            "sum_block_degrees_fourth": ctx["pt"][key]["sum_block_degrees_fourth"],
            "single_copy_rank_window": _window_str(win),
            "factor_pattern": ctx["det"][key]["factor_pattern"],
            "Q_tilde_A": r["G"].d,
            "R_tilde_A_form": _rtilde_form(degs),
            "R_tilde_T": r["G"].d * r["G"].d,
        })
    definitions = {
        "parties": "labelled cuts A | A^c for nonempty proper subsets of {0,...,n-1}; canonical masks contain party 0",
        "T_{G,alpha}": "sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}> (4-party, support d^2)",
        "A_{G,alpha}": "sum_{a,b in G} alpha(a,b) |a,b,ab> (3-party algebra multiplication tensor, support d^2)",
        "alpha": "normalised unit-modulus 2-cocycle: alpha(1,g)=alpha(g,1)=1, alpha(a,b)alpha(ab,c)=alpha(b,c)alpha(a,bc), |alpha|=1",
        "C^alpha[G]": "twisted group algebra with basis u_g and u_g u_h = alpha(g,h) u_{gh}; semisimple over C; blocks M_{d_i}, sum d_i^2 = |G|",
        "balanced": "every singleton reduced state is I_{d_i}/d_i; certified by flat singleton cuts of rank d_i",
        "concise": "every singleton flattening rank equals the local dimension d_i",
        "connected": "every proper nontrivial cut has flattening rank > 1",
        "flat": "Gram reduced state has a single nonzero eigenvalue tr/rank (normalised 1/rank); certified by K^2=(tr/rank)K and equal block eigenvalues",
        "PT": "P = rho_{01}^{T_1} partial transpose of the {0,1} reduction of T_{G,alpha}; rank is a local-unitary invariant",
        "D_T": "slice determinant det(sum_c lambda_c M_c), M_c[a,b]=alpha(a,b) if ab=c else 0; GL^4-invariant factor pattern",
        "zeros_of_D_T": "for trivial cocycle D_T is the classical Frobenius group determinant; for general alpha the twisted Frobenius identity of C06 holds",
        "single_copy_rank": "tensor rank R(A_{G,alpha}) of the algebra multiplication tensor; Alder-Strassen lower 2 dim - t and explicit upper",
        "asymptotic": "R~, Q~ over C via cited CVZ/Strassen theorems; omega = log_2 R~(M_2), 2 <= omega < 2.371339, open whether omega=2",
    }
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "definitions": definitions,
        "catalogue": catalogue,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "passed": ok_count,
            "failed": len(failed),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
        },
    }
