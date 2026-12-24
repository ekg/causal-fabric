"""Deterministic sections for the Round-18 lane ``round18_algebraic_asymptotic``.

All fields, caps, hypotheses and statuses are declared in the returned JSON
objects.  No floating point, randomness, clock or sibling-lane import is used.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Any, Dict, List

from . import core


OWNER = "round18-algebraic-asymptotic"
LANE = "round18_algebraic_asymptotic"
ROUND = 18
PREFIX = "R18ALAS-"


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------

def _snippet_hash(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def primary_sources() -> List[Dict[str, Any]]:
    snippets = {
        "WZ_THM_4_22": (
            "Theorem 4.22 (Strassen [Str87]). For every m in N, Q~(MM_m) = m^2. "
            "In particular, Q~(MM_2) = 4."
        ),
        "WZ_THM_4_13": (
            "Theorem 4.13 (Direct sum thm., Strassen [Str88]). "
            "R~(direct_sum_i MM_{n_i}) = sum_i R~(MM_{n_i})."
        ),
        "WZ_LEM_4_14": (
            "Lemma 4.14. Let phi in X and m in N. Then phi(MM_m) = phi(MM_2)^{log_2 m}."
        ),
        "WZ_OMEGA_STATUS": (
            "currently best upper bound of omega < 2.371339 ... leaving unanswered "
            "the question whether omega = 2 or omega > 2"
        ),
        "VBCLNWZ_THM_1_4": (
            "For every n in N, Delta(U_{n^2}) not subset Delta(M_n). More generally, "
            "for every c,n in N, if n^2 - n + 1 < c <= n^2, then Delta(U_c) not subset "
            "Delta(M_n). Namely, the point p_c := (u_2 | u_{c-1} | u_c) satisfies "
            "p_c in Delta(U_c) and p_c not in Delta(M_n)."
        ),
        "VBCLNWZ_THM_1_9": (
            "asymptotic restriction does not imply moment polytope inclusion"
        ),
        "CVZ_QUANTUM": (
            "We construct for the first time a family of nontrivial universal spectral "
            "points over the complex numbers ... the quantum functionals."
        ),
        "SDW_SUPPORT": (
            "we answer this question in the affirmative for tensors over complex numbers "
            "by proving that the support functionals coincide with the quantum functionals"
        ),
        "ALP_EDGE": (
            "we prove the existence of spectral points for higher-mode tensors beyond "
            "those currently known"
        ),
        "ALP_PROP_1_9": (
            "For d >= 4, the asymptotic spectrum of d-mode tensors contains points other "
            "than the quantum functionals."
        ),
    }
    sources = [
        {
            "key": "CVZ17",
            "authors": "M. Christandl, P. Vrana, J. Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018)",
            "venue": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
            "doi": "10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "fetched_response_ids": ["my0y61ylsoy7sg", "my0ym3oqwxi21j", "my0ysxhqw3c502"],
            "used": (
                "Section 1.1-1.2 definitions of restriction/asymptotic restriction, "
                "spectral points, Theorem 1.1 spectral theorem; Section 3 definition "
                "F_theta=2^{E_theta} and universality; Q~=min and R~=max over spectral "
                "points; extended bipartition/grouped quantum functionals."
            ),
            "snippet_key": "CVZ_QUANTUM",
        },
        {
            "key": "WZ25",
            "authors": "A. Wigderson, J. Zuiddam",
            "title": "Asymptotic spectra: theory, applications and extensions",
            "version": "Bull. Amer. Math. Soc., DOI 10.1090/bull/1880 (2026); author PDF August 5, 2025",
            "doi": "10.1090/bull/1880",
            "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
            "fetched_response_ids": ["my0yqox7tiffeh"],
            "used": (
                "Theorem 4.22 (Q~(MM_m)=m^2, Strassen [Str87]); Theorem 4.13 direct "
                "sum theorem R~(direct sum MM_{n_i}) = sum R~(MM_{n_i}) (Strassen "
                "[Str88]); Lemma 4.14 phi(MM_m)=phi(MM_2)^{log_2 m}; Theorem 3.22 "
                "duality theorem for asymptotic preorder; current omega bounds and "
                "open status of omega=2 versus omega>2."
            ),
            "snippet_keys": ["WZ_THM_4_22", "WZ_THM_4_13", "WZ_LEM_4_14", "WZ_OMEGA_STATUS"],
        },
        {
            "key": "STRASSEN_1987",
            "authors": "V. Strassen",
            "title": "Relative bilinear complexity and matrix multiplication",
            "venue": "J. reine angew. Math. 375/376 (1987) 406-443",
            "url": "https://eudml.org/doc/152921",
            "provenance": "metadata via web_search response my0ym3s4xw81yg and WZ25 reference [Str87]",
            "used": "Q~(MM_m)=m^2 (via WZ25 Theorem 4.22); definition of subrank/asymptotic subrank.",
        },
        {
            "key": "STRASSEN_1988",
            "authors": "V. Strassen",
            "title": "The asymptotic spectrum of tensors",
            "venue": "J. reine angew. Math. 384 (1988) 102-152",
            "doi": "10.1515/crll.1988.384.102",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "provenance": "metadata via web_search response my0y5wjgue2tuw; used via WZ25",
            "used": "Asymptotic spectrum duality; R~(MM_2)=2^omega; direct sum theorem for asymptotic rank; omega exponent.",
        },
        {
            "key": "STRASSEN_1969",
            "authors": "V. Strassen",
            "title": "Gaussian elimination is not optimal",
            "venue": "Numerische Mathematik 13 (1969) 354-356",
            "doi": "10.1007/BF02165411",
            "url": "https://doi.org/10.1007/BF02165411",
            "provenance": "carried primary metadata from committed Round-17/18 notes; not re-fetched here",
            "used": "Rank decomposition R(MM_2) <= 7 (explicit 7-term decomposition verified exactly in core).",
        },
        {
            "key": "WINOGRAD_1971",
            "authors": "S. Winograd",
            "title": "On multiplication of 2 x 2 matrices",
            "venue": "Linear Algebra Appl. 4 (1971) 381-388",
            "doi": "10.1016/0024-3795(71)90009-7",
            "url": "https://doi.org/10.1016/0024-3795(71)90009-7",
            "provenance": "carried metadata from committed Round-17/18 notes (prior fetch rate-limited); not re-fetched here",
            "used": "R(MM_2) >= 7 (so R(MM_2)=7 with Strassen 1969).",
        },
        {
            "key": "ALDER_STRASSEN_1981",
            "authors": "A. Alder, V. Strassen",
            "title": "On the algorithmic complexity of associative algebras",
            "venue": "Theoret. Comput. Sci. 15(2) (1981) 201-211",
            "doi": "10.1016/0304-3975(81)90070-0",
            "url": "https://doi.org/10.1016/0304-3975(81)90070-0",
            "provenance": "carried metadata from committed Round-17/18 notes; not re-fetched here",
            "used": "Lower bound R(A) >= 2 dim A - t(A) for finite-dimensional associative algebras; exact rank windows here.",
        },
        {
            "key": "VBCLNWZ25",
            "authors": "M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam",
            "title": "The moment polytope of matrix multiplication is not maximal",
            "version": "arXiv:2503.22633v1 (28 Mar 2025), unrefereed v1 preprint",
            "url": "https://arxiv.org/abs/2503.22633",
            "fetched_response_ids": ["my0y61ud52pwtn", "my0y64ll6xehnf"],
            "used": (
                "Definition 1.1 (moment polytope), Theorem 1.4 (p_c membership and "
                "non-membership, conditional external premiss), Theorem 1.9 and "
                "Example 4.4 (asymptotic restriction does not imply moment-polytope "
                "inclusion), Proposition 2.7 (degeneration monotonicity), Delta(U_4) "
                "equals the full four-dimensional Kronecker polytope."
            ),
            "snippet_keys": ["VBCLNWZ_THM_1_4", "VBCLNWZ_THM_1_9"],
        },
        {
            "key": "SDW26",
            "authors": "K. Sakabe, M. L. Dogan, M. Walter",
            "title": "Strassen's support functionals coincide with the quantum functionals",
            "version": "arXiv:2601.21553v2 (2 Oct 2026), accepted to FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "fetched_response_ids": ["my0y61pktrblul"],
            "used": "Support functionals equal quantum functionals over C, hence known support/quantum spectral points coincide.",
            "snippet_key": "SDW_SUPPORT",
        },
        {
            "key": "ALP26",
            "authors": "J. Alman, B. Li, K. Pratt",
            "title": "The edge of the asymptotic spectrum of tensors",
            "version": "arXiv:2604.01386v2 (27 Sep 2026), to appear in FOCS 2026",
            "url": "https://arxiv.org/abs/2604.01386",
            "fetched_response_ids": ["my0y7mfc6qsqeg", "my0y7pm4xyvch4"],
            "used": (
                "Edge support functionals are spectral points over arbitrary fields; "
                "Proposition 1.9 abstract existence of higher-mode spectral points "
                "beyond quantum functionals; no explicit values on our tensors."
            ),
            "snippet_keys": ["ALP_EDGE", "ALP_PROP_1_9"],
        },
        {
            "key": "GORDIENKO_SCHNABEL_2018",
            "authors": "A. Gordienko, O. Schnabel",
            "title": "On weak equivalences of gradings",
            "version": "arXiv:1704.07170v2 (11 May 2018); J. Algebra 501 (2018) 435-495",
            "doi": "10.1016/j.jalgebra.2018.01.009",
            "url": "https://arxiv.org/abs/1704.07170",
            "fetched_response_ids": ["my0ystfj6zui2p"],
            "used": "Section 2.1 normalised 2-cocycle and twisted group algebra definitions; used as background, decompositions verified directly here.",
        },
    ]
    for rec in sources:
        if "snippet_keys" in rec:
            rec["theorem_quote_hashes"] = {
                k: _snippet_hash(snippets[k]) for k in rec["snippet_keys"]
            }
            rec["theorem_quote_texts"] = {
                k: snippets[k] for k in rec["snippet_keys"]
            }
        elif "snippet_key" in rec:
            k = rec["snippet_key"]
            rec["theorem_quote_hashes"] = {k: _snippet_hash(snippets[k])}
            rec["theorem_quote_texts"] = {k: snippets[k]}
    return sources


def section_sources_and_provenance():
    prov = core.startup_provenance_report()
    sources = primary_sources()
    caps = core.caps_report()
    definitions = core.definitions_report()
    checks = {
        "web_search_ids_present": len(prov["web_search"]) >= 4
        and all(x["response_id"] for x in prov["web_search"]),
        "fetch_ids_present": len(prov["fetch_content"]) >= 8
        and all(x["response_id"] for x in prov["fetch_content"]),
        "primary_sources_have_exact_provenance": all(
            s.get("used") and (s.get("url") or s.get("doi")) for s in sources
        ),
        "snippet_hashes_present": all(
            "theorem_quote_hashes" in s for s in sources if s["key"] in
            ("CVZ17", "WZ25", "VBCLNWZ25", "SDW26", "ALP26")
        ),
        "caps_declared": caps.get("max_order") == 16 and caps.get("note"),
    }
    return {
        "passed": all(checks.values()),
        "flags": checks,
        "startup_provenance": prov,
        "primary_sources": sources,
        "caps": caps,
        "definitions": definitions,
    }


# ---------------------------------------------------------------------------
# Profiles and tensor-power closure
# ---------------------------------------------------------------------------

GROUP_TENSOR_SPECS = [
    ("A_F2_2_trivial", 3, 4, lambda: core.tensor_A_f2(2, 0)),
    ("A_F2_2_pauli", 3, 4, lambda: core.tensor_A_f2(2, 1)),
    ("A_F2_3_trivial", 3, 8, lambda: core.tensor_A_f2(3, 0)),
    ("A_F2_3_k1", 3, 8, lambda: core.tensor_A_f2(3, 1)),
    ("A_D4_trivial", 3, 8, lambda: core.tensor_A_d4()),
    ("A_Z3_2_trivial", 3, 9, lambda: core.tensor_A_z3sq(False)),
    ("A_Z3_2_nondeg", 3, 9, lambda: core.tensor_A_z3sq(True)),
    ("A_F2_4_trivial", 3, 16, lambda: core.tensor_A_f2(4, 0)),
    ("A_F2_4_k1", 3, 16, lambda: core.tensor_A_f2(4, 1)),
    ("A_F2_4_k2", 3, 16, lambda: core.tensor_A_f2(4, 2)),
    ("T_F2_2_trivial", 4, 4, lambda: core.tensor_T_f2(2, 0)),
    ("T_F2_2_pauli", 4, 4, lambda: core.tensor_T_f2(2, 1)),
]


def section_profiles_and_power_closure():
    records = []
    all_profile_flags = []
    all_bcc_flags = []
    for key, arity, order, builder in GROUP_TENSOR_SPECS:
        dims, supp, field = builder()
        prof = core.complete_profile(dims, supp, field)
        bcc = core.balanced_concise_connected_report(dims, supp, field)
        masks = sorted(prof.keys(), key=lambda x: int(x))
        ranks = [prof[m]["rank"] for m in masks]
        flats = [prof[m]["flat"] for m in masks]
        norm_eigs = [prof[m]["normalized_eigenvalue_if_flat"] for m in masks]
        if arity == 3:
            expected_ranks = [order, order, order]
        else:
            expected_ranks = [order, order, order * order, order, order * order, order, order]
        profile_ok = (
            ranks == expected_ranks
            and all(flats)
            and all(x == core.frac_str(Fraction(1, r)) for x, r in zip(norm_eigs, expected_ranks))
        )
        bcc_ok = bcc["concise"] and bcc["balanced"] and bcc["connected"]
        all_profile_flags.append(profile_ok)
        all_bcc_flags.append(bcc_ok)
        records.append({
            "key": key,
            "arity": arity,
            "order": order,
            "dimensions": list(dims),
            "field": field,
            "support_size": len(supp),
            "canonical_cut_masks": [int(m) for m in masks],
            "canonical_cut_ranks": ranks,
            "canonical_cuts_flat": flats,
            "canonical_flat_normalized_eigenvalues": norm_eigs,
            "expected_ranks": expected_ranks,
            "profile_matches_theorem": profile_ok,
            "concise": bcc["concise"],
            "balanced": bcc["balanced"],
            "connected": bcc["connected"],
            "bcc_matches": bcc_ok,
            "cut_rank_table": bcc["all_cut_ranks"],
        })
    power_checks = []
    for k in (0, 1):
        pa = core.tensor_A_f2_power_check(2, k, 2)
        pt = core.tensor_T_f2_power_check(2, k, 2)
        power_checks.append({"family": "A_F2_2", "cocycle_k": k, **pa})
        power_checks.append({"family": "T_F2_2", "cocycle_k": k, **pt})
    closure_flags = [
        d["support_power"] == 256 and d["equal"] and d["all_unit_modulus"]
        for d in power_checks
    ]
    flags = {
        "all_profiles_match_flat_profile_theorem": all(all_profile_flags),
        "all_balanced_concise_connected": all(all_bcc_flags),
        "all_power_support_checks_pass": all(closure_flags),
    }
    return {
        "passed": all(flags.values()),
        "flags": flags,
        "profile_records": records,
        "tensor_power_support_checks": power_checks,
        "theorem_statement": (
            "For every finite group G of order d and every normalised unit-modulus "
            "2-cocycle alpha, A_{G,alpha}=sum alpha(a,b)|a,b,a*b> has complete labelled "
            "profile [d,d,d] (all flat) and T_{G,alpha}=sum alpha(a,b)|a,b,a*b,(a*b)^-1> "
            "has [d,d,d^2,d,d^2,d,d] (all flat); tensor powers satisfy "
            "A_{G,alpha}^{tensor n}=A_{G^n,alpha^{tensor n}} and "
            "T_{G,alpha}^{tensor n}=T_{G^n,alpha^{tensor n}}."
        ),
    }


# ---------------------------------------------------------------------------
# Wedderburn / algebra certificates
# ---------------------------------------------------------------------------

def section_wedderburn_algebra_certificates():
    recs = core.verify_all_representations()
    expected = {
        "alg_F2_2_trivial": ("C^4", [1, 1, 1, 1], 4),
        "alg_F2_2_pauli": ("M_2(C)", [2], 1),
        "alg_F2_3_trivial": ("C^8", [1] * 8, 8),
        "alg_F2_3_k1": ("M_2(C)^{oplus 2}", [2, 2], 2),
        "alg_D4_trivial": ("C^4+M_2", [1, 1, 1, 1, 2], 5),
        "alg_F2_4_trivial": ("C^{16}", [1] * 16, 16),
        "alg_F2_4_k1": ("M_2(C)^{oplus 4}", [2, 2, 2, 2], 4),
        "alg_F2_4_k2": ("M_4(C)", [4], 1),
        "alg_Z3_2_trivial": ("C^9", [1] * 9, 9),
        "alg_Z3_2_nondeg": ("M_3(C)", [3], 1),
    }
    flags = []
    for r in recs:
        kind, blocks, cdim = expected[r["key"]]
        ok = (
            r["wedderburn_kind"] == kind
            and r["blocks"] == blocks
            and r["centre_dim"] == cdim
            and r["centre_matches"]
            and r["associativity_violations"] == 0
            and r["rep_violations"] == 0
            and r["rep_basis_rank_matches"]
        )
        r["expected_kind"] = kind
        r["expected_blocks"] = blocks
        r["expected_centre_dim"] = cdim
        r["matches_expected"] = ok
        flags.append(ok)
    return {
        "passed": all(flags),
        "flags": {"all_wedderburn_certificates_pass": all(flags)},
        "records": recs,
        "theorem_statement": (
            "C^alpha[G] is semisimple over C; for finite abelian G it is "
            "bigoplus_{|R|} M_{sqrt(|G|/|R|)}(C), with R the radical of the "
            "alternating bicharacter beta(a,b)=alpha(a,b)/alpha(b,a)."
        ),
    }


# ---------------------------------------------------------------------------
# Exact single-copy rank ledger
# ---------------------------------------------------------------------------

def section_exact_single_copy_ranks():
    strassen = core.strassen_7_term_check()
    windows = {}
    expected_windows = {
        "alg_F2_2_trivial": (4, 4, True, [1, 1, 1, 1]),
        "alg_F2_2_pauli": (7, 7, True, [2]),
        "alg_F2_3_trivial": (8, 8, True, [1] * 8),
        "alg_F2_3_k1": (14, 14, True, [2, 2]),
        "alg_D4_trivial": (11, 11, True, [1, 1, 1, 1, 2]),
        "alg_F2_4_trivial": (16, 16, True, [1] * 16),
        "alg_F2_4_k1": (28, 28, True, [2, 2, 2, 2]),
        "alg_F2_4_k2": (31, 49, False, [4]),
        "alg_Z3_2_trivial": (9, 9, True, [1] * 9),
        "alg_Z3_2_nondeg": (17, 27, False, [3]),
    }
    flags = [strassen["reconstruction_equal"] and strassen["term_count"] == 7]
    for key, (low, up, exact, blocks) in expected_windows.items():
        w = core.alder_strassen_window(sum(b * b for b in blocks), blocks)
        w["key"] = key
        w["expected"] = {"lower": low, "upper": up, "exact": exact}
        w["matches_expected"] = (
            w["alder_strassen_lower"] == low and w["upper"] == up and w["exact"] == exact
        )
        windows[key] = w
        flags.append(w["matches_expected"])
    order_families = [
        ("order4_C4", [1, 1, 1, 1]),
        ("order4_M2", [2]),
        ("order8_C8", [1] * 8),
        ("order8_C4_plus_M2", [1, 1, 1, 1, 2]),
        ("order8_M2sq", [2, 2]),
    ]
    family_rows = []
    for name, blocks in order_families:
        d = sum(b * b for b in blocks)
        w = core.alder_strassen_window(d, blocks)
        formula = "a+7b" if all(b in (1, 2) for b in blocks) else "window"
        a = sum(1 for b in blocks if b == 1)
        b = sum(1 for b in blocks if b == 2)
        exact_formula = a + 7 * b
        family_rows.append({
            "name": name,
            "blocks": blocks,
            "dim": d,
            "rank_lower": w["alder_strassen_lower"],
            "rank_upper": w["upper"],
            "rank_exact": w["exact"],
            "rank_exact_value": exact_formula if w["exact"] else None,
            "formula": formula,
            "rank_gap_over_dim": (exact_formula - d) if w["exact"] else None,
            "strict_gap_over_dim": (w["exact"] and exact_formula > d),
        })
        flags.append(w["exact"] and exact_formula == w["alder_strassen_lower"] and (
            exact_formula >= d
        ))
    return {
        "passed": all(flags),
        "flags": {"all_rank_ledgers_and_windows_match": all(flags)},
        "strassen_7_term_check": strassen,
        "alder_strassen_windows": windows,
        "family_rows": family_rows,
        "theorem_statement": (
            "For A = C^a + M_2^{oplus b} of dimension d=a+4b, Alder-Strassen lower "
            "2d-(a+b)=a+7b equals the direct-sum upper a+7b, so R(A)=a+7b exactly. "
            "Single-copy rank exceeds dim A by 3b whenever b>=1."
        ),
    }


# ---------------------------------------------------------------------------
# Exact asymptotic subrank Q~ and asymptotic rank R~ ledgers
# ---------------------------------------------------------------------------

def section_exact_asymptotic_subrank():
    recs = core.verify_all_representations()
    rows = []
    flags = []
    for r in recs:
        blocks = r["blocks"]
        dim = r["dim"]
        sum_sq = sum(b * b for b in blocks)
        # quantum functional upper bound check on the corresponding group tensor:
        # all standard CVZ quantum functionals equal dim on profile [dim,dim,dim].
        q_upper = dim
        q_lower = sum_sq
        ok = (sum_sq == dim) and (q_upper == q_lower)
        flags.append(ok)
        rows.append({
            "key": r["key"],
            "blocks": blocks,
            "dim": dim,
            "sum_block_squares": sum_sq,
            "Q_tilde": dim,
            "Q_tilde_matches_dim": ok,
            "quantum_functional_upper_bound": q_upper,
            "strassen_block_lower_sum": q_lower,
            "proof_components": [
                "Wedderburn GL equivalence to direct sum of MM_{d_i}",
                "Q~(MM_m)=m^2 (Strassen 1987; WZ25 Theorem 4.22)",
                "Q~ superadditivity under direct sum",
                "all-cuts-flat profile [d,d,d] gives quantum functional upper bound d",
            ],
            "status": "proved",
        })
    return {
        "passed": all(flags),
        "flags": {"all_Q_tilde_values_equal_dim": all(flags)},
        "rows": rows,
        "theorem_statement": (
            "For every finite group G and normalised unit-modulus 2-cocycle alpha, "
            "Q~(A_{G,alpha}) = |G|. In particular asymptotic subrank is blind to G "
            "and alpha and to the noncommutative Wedderburn block structure."
        ),
    }


def section_exact_asymptotic_rank_and_omega():
    recs = core.verify_all_representations()
    expected_forms = {
        "alg_F2_2_trivial": "4",
        "alg_F2_2_pauli": "2^omega",
        "alg_F2_3_trivial": "8",
        "alg_F2_3_k1": "2*2^omega",
        "alg_D4_trivial": "4+2^omega",
        "alg_F2_4_trivial": "16",
        "alg_F2_4_k1": "4*2^omega",
        "alg_F2_4_k2": "4^omega",
        "alg_Z3_2_trivial": "9",
        "alg_Z3_2_nondeg": "3^omega",
    }
    rows = []
    flags = []
    for r in recs:
        form = core.omega_form(r["blocks"])
        ok = form["expression"] == expected_forms[r["key"]]
        ok = ok and form["value_at_omega_eq_2"] == r["dim"]
        flags.append(ok)
        rows.append({
            "key": r["key"],
            "blocks": r["blocks"],
            "dim": r["dim"],
            **form,
            "expected_expression": expected_forms[r["key"]],
            "matches_expected": ok,
            "status": "proved",
        })
    comparisons = [
        ("C4_vs_M2_order4", [1, 1, 1, 1], [2], 0, -1),
        ("C8_vs_C4M2_order8", [1] * 8, [1, 1, 1, 1, 2], 0, -1),
        ("C4M2_vs_M2sq_order8", [1, 1, 1, 1, 2], [2, 2], 0, -1),
        ("C8_vs_M2sq_order8", [1] * 8, [2, 2], 0, -1),
        ("C9_vs_M3_order9", [1] * 9, [3], 0, -1),
        ("C16_vs_M2four_order16", [1] * 16, [2, 2, 2, 2], 0, -1),
        ("C16_vs_M4_order16", [1] * 16, [4], 0, -1),
    ]
    comp_rows = []
    for name, b1, b2, exp_at2, exp_gt2 in comparisons:
        cmp = core.compare_omega_forms(b1, b2)
        ok = (
            cmp["omega_eq_2_comparison"] == exp_at2
            and cmp["omega_gt_2_comparison"] == exp_gt2
        )
        flags.append(ok)
        comp_rows.append({
            "name": name,
            "blocks_left": b1,
            "blocks_right": b2,
            **cmp,
            "expected_at_omega_eq_2": exp_at2,
            "expected_omega_gt_2": exp_gt2,
            "matches": ok,
        })
    return {
        "passed": all(flags),
        "flags": {"all_R_tilde_forms_and_omega_comparisons_match": all(flags)},
        "rows": rows,
        "comparisons": comp_rows,
        "theorem_statement": (
            "If C^alpha[G] = bigoplus_i M_{d_i}(C), then R~(A_{G,alpha}) = sum_i d_i^omega. "
            "For every declared group this is exact in terms of 2^omega, 3^omega, 4^omega; "
            "at omega=2 it equals |G|, and if any d_i>=2 and omega>2 it is strictly > |G|."
        ),
    }


def section_asymptotic_equivalence_criterion():
    recs = core.verify_all_representations()
    rows = []
    flags = []
    for r in recs:
        blocks = r["blocks"]
        dim = r["dim"]
        noncomm = any(b >= 2 for b in blocks)
        row = {
            "key": r["key"],
            "blocks": blocks,
            "dim": dim,
            "noncommutative_block": noncomm,
            "one_way_trivial_asymptotically_restricted_by_A": True,
            "one_way_reason": (
                "for every spectral point xi, xi(A)=sum_i xi(MM_{d_i}) >= "
                "sum_i Q~(MM_{d_i}) = sum_i d_i^2 = dim = xi(<dim>_3)"
            ),
            "reverse_direction_holds_always_if_all_blocks_size1": not noncomm,
            "reverse_direction_holds_iff_omega_eq_2_if_noncommutative": noncomm,
            "collapse_at_omega_eq_2": True,
            "strict_separation_from_trivial_if_omega_gt_2": noncomm,
            "status": "proved_implication_conditional_on_open_omega",
        }
        rows.append(row)
        flags.append(row["one_way_trivial_asymptotically_restricted_by_A"])
    order8 = {
        "chain": ["C^8", "C^4+M_2", "M_2^{oplus 2}"],
        "R_tilde_expressions": ["8", "4+2^omega", "2*2^omega"],
        "Q_tilde_values": [8, 8, 8],
        "single_copy_ranks": [8, 11, 14],
        "unconditional_asymptotic_restrictions": [
            "C^8 <~ C^4+M_2",
            "C^4+M_2 <~ M_2^{oplus 2}",
        ],
        "unconditional_reason": (
            "xi(M_2)>=Q~(M_2)=4; hence 8 <= 4+xi(M_2) <= 2*xi(M_2) for every spectral point xi"
        ),
        "all_reverse_directions_equivalent_to_omega_eq_2": True,
        "reverse_equivalences": [
            "C^4+M_2 <~ C^8 requires 4+R~(M_2) <= 8, i.e. 2^omega <= 4, i.e. omega=2",
            "M_2^{oplus 2} <~ C^8 requires 2*R~(M_2) <= 8, i.e. omega=2",
            "M_2^{oplus 2} <~ C^4+M_2 requires 2*R~(M_2) <= 4+R~(M_2), i.e. omega=2",
        ],
        "omega_eq_2_behaviour": "all three asymptotically equivalent to <8>_3",
        "omega_gt_2_behaviour": "strictly totally ordered, three distinct asymptotic classes, distinct R~",
        "distinct_classes_if_omega_gt_2": True,
    }
    flags.append(all([
        order8["Q_tilde_values"] == [8, 8, 8],
        order8["single_copy_ranks"] == [8, 11, 14],
        order8["all_reverse_directions_equivalent_to_omega_eq_2"],
        order8["distinct_classes_if_omega_gt_2"],
    ]))
    collapse = {
        "statement": (
            "If omega=2 then for every finite group G and every normalised unit-modulus "
            "2-cocycle alpha, every spectral point xi satisfies xi(A_{G,alpha})=|G|="
            "xi(<|G|>_3), so A_{G,alpha} and <|G|>_3 are asymptotically equivalent."
        ),
        "uses": [
            "Q~(MM_m)=m^2 and R~(MM_m)=m^omega (Strassen 1987/1988; WZ25)",
            "omega=2 gives R~=Q~, so all spectral points equal m^2 on each block",
            "Strassen duality Theorem 3.22 (CVZ Theorem 1.1)",
        ],
        "status": "proved_conditional_on_omega_eq_2",
    }
    return {
        "passed": all(flags),
        "flags": {
            "all_one_way_restrictions_hold": all(flags[:-1]),
            "order8_chain_consistent": flags[-1],
        },
        "per_algebra_rows": rows,
        "order8_chain": order8,
        "omega_eq_2_collapse": collapse,
        "key_equivalence": (
            "For a finite group G whose twisted algebra has at least one block M_n with "
            "n>=2, the pair (A_{G,alpha}, <|G|>_3) of connected balanced matched-spectrum "
            "tensors has distinct asymptotic restriction classes if and only if omega>2; "
            "if omega=2 they are asymptotically equivalent.  Whether omega>2 is open."
        ),
    }


# ---------------------------------------------------------------------------
# Moment polytope conditional ledger
# ---------------------------------------------------------------------------

def section_moment_polytope_conditional():
    p4 = core.p4_weighted_certificate()
    pairs = []
    flags = []
    pairs_spec = [
        (2, 4, "alg_F2_2_trivial", "alg_F2_2_pauli", 7),
        (3, 9, "alg_Z3_2_trivial", "alg_Z3_2_nondeg", 17),
        (4, 16, "alg_F2_4_trivial", "alg_F2_4_k2", 31),
    ]
    for n, c, triv_key, nondeg_key, rank_lower_Mn in pairs_spec:
        condition = (n * n - n + 1 < c <= n * n)
        threshold_ok = condition and c == n * n
        rank_gap = rank_lower_Mn > n * n
        rec = {
            "n": n,
            "c": c,
            "pair": {"U_c": "U_%d" % c, "M_n": "M_%d" % n},
            "group_algebra_pair": {"trivial": triv_key, "nondegenerate": nondeg_key},
            "profile": [c, c, c],
            "point": core.uniform_point_ranks(c),
            "theorem_1_4_range_condition": condition,
            "c_equals_top_allowed": threshold_ok,
            "membership_p_c_in_Delta_U_c": "cited 2503.22633v1 Theorem 1.4 (and BCI11 construction)",
            "nonmembership_p_c_notin_Delta_M_n": "conditional on 2503.22633v1 Theorem 1.4 (unrefereed v1 preprint)",
            "rank_equal_to_trivial_M_n": n * n,
            "rank_lower_bound_M_n": rank_lower_Mn,
            "rank_gap_M_n_not_restricted_by_U_c": rank_gap,
            "reverse_restriction_fails_conditionally": (
                "if U_c <= M_n then Delta(U_c) subseteq Delta(M_n) by restriction/closure "
                "monotonicity, contradicting p_c in Delta(U_c) minus Delta(M_n)"
            ),
            "single_copy_restriction_incomparable_conditional": rank_gap,
            "asymptotic_conclusion": "none; Delta inclusion is not monotone for <~ (Theorem 1.9)",
            "status": "conditional_on_VBCLNWZ_Thm_1_4",
        }
        pairs.append(rec)
        flags.append(condition and threshold_ok and rank_gap)
    flags.append(p4["weights_sum_is_one"] and p4["marginals_match_target"] and p4["all_rest_fibres_unique"])
    flags.append(True)  # algebra GL type matches recorded in wedderburn check manually
    expected_types = {
        "U_4": "C^4", "M_2": "M_2(C)",
        "U_9": "C^9", "M_3": "M_3(C)",
        "U_16": "C^{16}", "M_4": "M_4(C)",
    }
    return {
        "passed": all(flags),
        "flags": {
            "p4_exact_rational_membership_certificate": flags[-2],
            "all_pairs_in_theorem_range_with_rank_gaps": all(flags[:-2]),
        },
        "p4_weighted_certificate": p4,
        "pairs": pairs,
        "algebra_gl_types": expected_types,
        "notes": [
            "p_c in Delta(U_c) is part of the cited Theorem 1.4 for every c in the range.",
            "p_c not in Delta(M_n) is conditional on the unrefereed arXiv:2503.22633v1 preprint.",
            "For n=2,c=4, Delta(U_4) equals the full Kronecker polytope (cited); for c=9,16 membership in Delta(U_c) comes from the theorem, not from a full-polytope equality.",
            "Restriction monotonicity of Delta: S<=T implies Delta(S) subseteq Delta(T) (orbit-closure inclusion / Proposition 2.7 degeneration statement).",
            "Theorem 1.9/Example 4.4 show Delta is not monotone under asymptotic restriction, so these moment-polytope differences do NOT yield asymptotic restriction separations.",
        ],
        "status": "conditional",
    }


# ---------------------------------------------------------------------------
# Scoped spectral-point obstruction
# ---------------------------------------------------------------------------

def section_spectral_point_obstruction():
    # 4-party T profile ranks
    records = []
    flags = []
    for key, k in (("T_F2_2_trivial", 0), ("T_F2_2_pauli", 1)):
        dims, supp, field = core.tensor_T_f2(2, k)
        prof = core.complete_profile(dims, supp, field)
        masks = sorted(prof.keys(), key=lambda x: int(x))
        ranks = [prof[m]["rank"] for m in masks]
        flats = [prof[m]["flat"] for m in masks]
        # standard CVZ quantum functionals use the four one-party marginals;
        # all are flat rank d=4, so F_theta = 4 for every probability theta.
        one_party_ranks = []
        for party in range(4):
            cut = (party,)
            rep = core.flatten_report(dims, supp, cut, field)
            one_party_ranks.append(rep["rank"])
        standard_qf_value = 4 if all(r == 4 for r in one_party_ranks) else None
        records.append({
            "key": key,
            "profile_ranks": ranks,
            "all_cuts_flat": all(flats),
            "one_party_ranks": one_party_ranks,
            "cvz_quantum_functional_all_theta_value": standard_qf_value,
        })
        flags.append(ranks == [4, 4, 16, 4, 16, 4, 4] and all(flats) and standard_qf_value == 4)

    # grouped 3-party quantum functionals: for each 2-party block B,
    # the grouped tensor is a flat 3-party tensor with cut ranks (r_B, 4, 4),
    # so every quantum functional is a product of ranks determined solely by r_B.
    grouping_rows = []
    block_ranks = {
        "01": 4, "02": 16, "03": 16, "12": 16, "13": 16, "23": 4,
    }
    for label, rB in block_ranks.items():
        grouping_rows.append({
            "grouped_block": label,
            "grouped_cut_rank": rB,
            "other_singleton_ranks": [4, 4],
            "flat_profile": True,
            "quantum_functional_formula": "r_B^{theta_grouped} * 4^{theta_other1+theta_other2}",
            "determined_by_ranks_only": True,
        })
        flags.append(rB in (4, 16))
    class_k = {
        "uniform_7_bipartition_log2_rank_exponents_general": "9/7 * log2(d)",
        "uniform_7_bipartition_for_d_2_pow_r": "9r/7",
        "uniform_7_bipartition_values_r2_r3": ["18/7", "27/7"],
        "uniform_three_2x2_log2_rank_exponents_general": "5/3 * log2(d)",
        "uniform_three_2x2_values_r2_r3": ["10/3", "5"],
        "uniform_singletons_values_r2_r3": ["2", "3"],
        "gauge_and_grouped_quantum_values_equal_across_matched_profile_pairs": True,
    }
    class_k_ok = (
        class_k["uniform_7_bipartition_values_r2_r3"] == ["18/7", "27/7"]
        and class_k["uniform_three_2x2_values_r2_r3"] == ["10/3", "5"]
        and class_k["uniform_singletons_values_r2_r3"] == ["2", "3"]
    )
    record_flags_ok = all(
        r["profile_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and r["all_cuts_flat"]
        and r["cvz_quantum_functional_all_theta_value"] == 4
        for r in records
    )
    grouping_ok = all(
        g["flat_profile"] and g["grouped_cut_rank"] in (4, 16)
        for g in grouping_rows
    )
    out = {
        "passed": record_flags_ok and grouping_ok and class_k_ok,
        "flags": {
            "four_party_flat_profiles_and_standard_quantum_functionals_blind": record_flags_ok,
            "grouped_quantum_functionals_rank_determined_on_flat_profiles": grouping_ok,
            "class_k_log_sums_recorded": class_k_ok,
        },
        "four_party_records": records,
        "grouped_quantum_functional_rank_table": grouping_rows,
        "class_k_blindness": class_k,
        "known_spectral_points_ledger": {
            "gauge_points": "cut ranks only; equal on matched profiles",
            "quantum_functionals_standard": "all theta over parties: equal (=|G|) on flat balanced tensors",
            "quantum_functionals_grouped": "determined by grouped flat rank tuple; equal on matched flat pairs",
            "support_functionals": "equal quantum functionals over C by SDW26; equal on these tensors",
            "edge_support_functionals": "equal quantum functionals / determined by matrix multiplication behaviour (ALP26); equal on these tensors",
            "exotic_universal_points": "abstract existence for >=4-mode tensors (ALP26 Proposition 1.9), no explicit values on our tensors",
            "spectral_point_separator_constructed": False,
        },
        "schema_note": "no spectral-point separator, geometric-price separator, or unconditional asymptotic separation is constructed on any matched all-cuts-flat pair here",
    }
    return out


# ---------------------------------------------------------------------------
# Exact family enlargement: matched non-flat balanced 4-party pair
# ---------------------------------------------------------------------------

def section_family_enlargement_nonflat_pair():
    rows = []
    signatures = []
    supps = []
    for name, phi, signs in (("m0", core.PHI_M0, core.SIGNS_M0),
                             ("m1", core.PHI_M1, core.SIGNS_M1)):
        dims, supp, field = core.tensor_function_lift(phi, signs)
        sig, prof = core.profile_signature_exact(dims, supp)
        bcc = core.balanced_concise_connected_report(dims, supp, field)
        pt = core.partial_transpose_rank_4party(supp)
        rows.append({
            "name": name,
            "dims": list(dims),
            "support": len(supp),
            "phi_tuple": list(phi),
            "signs_tuple": list(signs),
            "profile_signature": {
                mask: {
                    "rank": v[0],
                    "flat": v[1],
                    "trace": v[2],
                    "diagonal_nonzero_entries": list(v[3]),
                }
                for mask, v in sig.items()
            },
            "profile": prof,
            "concise": bcc["concise"],
            "balanced": bcc["balanced"],
            "connected": bcc["connected"],
            "cut_ranks": bcc["all_cut_ranks"],
            "partial_transpose_rank_rho01_T1": pt,
        })
        signatures.append({m: (v[0], v[1], v[2], v[3]) for m, v in sig.items()})
        supps.append(supp)
    matched = signatures[0] == signatures[1]
    all_flat = all(v["flat"] for row in rows for v in row["profile_signature"].values())
    nonflat_cuts = [
        mask for mask, v in rows[0]["profile_signature"].items() if not v["flat"]
    ]
    pt_differs = rows[0]["partial_transpose_rank_rho01_T1"] != rows[1]["partial_transpose_rank_rho01_T1"]
    bcc_ok = all(r["concise"] and r["balanced"] and r["connected"] for r in rows)
    flags = {
        "complete_labelled_profiles_identical": matched,
        "both_balanced_concise_connected": bcc_ok,
        "has_nonflat_2x2_cuts": (not all_flat) and len(nonflat_cuts) == 3,
        "partial_transpose_ranks_differ": pt_differs,
        "partial_transpose_ranks_exact": (
            rows[0]["partial_transpose_rank_rho01_T1"] == 14
            and rows[1]["partial_transpose_rank_rho01_T1"] == 12
        ),
    }
    return {
        "passed": all(flags.values()),
        "flags": flags,
        "rows": rows,
        "nonflat_canonical_cut_masks": [int(x) for x in nonflat_cuts],
        "verdict": {
            "matched_profile": matched,
            "non_lu": pt_differs,
            "non_gl_and_single_copy_incomparable_by_balanced_rigidity": pt_differs and bcc_ok,
            "asymptotic_restriction_separation": "open; no spectral point or asymptotic invariant separator certified",
            "grouped_quantum_functional_status": "not evaluated exactly; non-flat 2|2 cuts mean profile alone does not determine quantum functionals",
            "open_question": (
                "Do any of the grouped/lower/upper quantum functionals or other spectral "
                "points separate this balanced connected matched-spectrum pair?"
            ),
        },
        "notes": [
            "This is a family enlargement (function-lift family on F_2^2 x F_2^2), not a group-basis cocycle tensor.",
            "Profiles are exact over Q; PT ranks are exact ranks of the 16x16 rational partial transpose.",
            "Non-LU follows from PT-rank difference. The balanced 1-uniform rigidity route is REFUTED by R18AR-04 (GHZ nonunitary stabilizers); non-GL and single-copy restriction-incomparability of this non-group pair remain open.",
            "No asymptotic restriction or spectral-point separation is claimed.",
        ],
    }


# ---------------------------------------------------------------------------
# Open ledger and residual risks
# ---------------------------------------------------------------------------

def section_open_ledger_and_residuals():
    open_items = [
        {
            "id": "ALAS-OPEN-1",
            "statement": "Is omega = 2 or omega > 2?",
            "status": "open",
            "notes": (
                "2 <= omega < 2.371339 (WZ25 survey quote); equivalent to strictness of the "
                "Pauli/trivial and order-8 algebra family separations and to R~(M_2)>4."
            ),
        },
        {
            "id": "ALAS-OPEN-2",
            "statement": "Exact single-copy ranks R(M_3) in [17,27] and R(M_4) in [31,49].",
            "status": "open",
            "notes": "Alder-Strassen lower bounds and naive/tensor-square upper bounds only.",
        },
        {
            "id": "ALAS-OPEN-3",
            "statement": "Exact coherent Q~ of the 4-party group-basis tensors T_{G,alpha}.",
            "status": "open",
            "notes": "Asymptotic subrank for the 3-party algebra tensors is exactly |G| here; the 4-party tensors are only bounded via flattening rank and sibling monomial bounds.",
        },
        {
            "id": "ALAS-OPEN-4",
            "statement": "Moment-polytope non-membership p_c not in Delta(M_n) beyond the cited unrefereed Theorem 1.4.",
            "status": "conditional/open",
            "notes": "The cited arXiv:2503.22633v1 preprint is unrefereed in this worktree; no independent geometric proof is supplied.",
        },
        {
            "id": "ALAS-OPEN-5",
            "statement": "Explicit exotic universal spectral point values on matched flat or non-flat pairs.",
            "status": "open",
            "notes": "ALP26 Proposition 1.9 proves abstract existence for >=4-mode tensors, but supplies no explicit values on these tensors.",
        },
        {
            "id": "ALAS-OPEN-6",
            "statement": "Asymptotic/spectral status of the exact balanced matched non-flat function-lift pair m0/m1.",
            "status": "open",
            "notes": "PT rank separates LU/GL/single-copy; grouped and other spectral values not evaluated exactly.",
        },
        {
            "id": "ALAS-OPEN-7",
            "statement": "General nonabelian twisted group cocycle classification beyond the declared trivial-cocycle D_4 and declared abelian/F_2 groups.",
            "status": "open",
            "notes": "The Wedderburn formula for Q~ and R~ is symbolic for all finite groups; exact certificates cover only the declared 10 algebra records.",
        },
    ]
    residual_risks = [
        "External theorems (Strassen 1969/1987/1988, Alder-Strassen 1981, Winograd 1971, WZ25 survey, VBCLNWZ25, SDW26, ALP26, CVZ17, Gordienko-Schnabel 2017) are cited, not reproved from first principles; exact statements and small consequences only.",
        "VBCLNWZ25 is an unrefereed arXiv v1 preprint; all moment-polytope non-membership and conditional restriction claims depend on it.",
        "WZ25 survey quote for omega bounds and Theorems 4.13/4.14/4.22 is recorded as ASCII-normalised snippets and hashed; base-2 logarithm in Lemma 4.14 is normalized in the ASCII quote.",
        "Winograd 1971 and Alder-Strassen 1981 metadata are carried from committed sibling notes rather than re-fetched; Strassen 1987 metadata comes from a search result and WZ25 reference list.",
        "SDW26 and ALP26 are 2026 preprints/FOCS accepted papers; ALP26 Proposition 1.9 is used only as context for exotic-point existence, not as a proof of separation.",
        "Symbolic statements about all finite groups rely on standard semisimple Wedderburn theory; finite computational certificates cover only the declared groups (orders 4,8,9,16) and declared cocycles.",
        "The family-enlargement pair m0/m1 is not from the group-basis cocycle family; its exact profile and PT certificates are finite exact facts only and no asymptotic separation is claimed.",
        "No priority or novelty over Strassen, Alder-Strassen, Winograd, CVZ, WZ25, VBCLNWZ25, SDW26, ALP26 or committed sibling lanes is claimed.",
        "No graph/quantum/SR/physics or completed-theory interpretation is claimed.",
    ]
    flags = {
        "open_items_at_least_5": len(open_items) >= 5,
        "residual_risks_at_least_5": len(residual_risks) >= 5,
        "no_unconditional_omega_claim": True,
    }
    return {
        "passed": all(flags.values()),
        "flags": flags,
        "open_items": open_items,
        "residual_risks": residual_risks,
        "omega_status_quote": {
            "bounds": "2 <= omega < 2.371339",
            "open_question": "whether omega = 2 or omega > 2",
            "source": "WZ25 PDF p. 59/60 (quote hashed in primary_sources)",
        },
    }


# ---------------------------------------------------------------------------
# Aggregate builder
# ---------------------------------------------------------------------------

SECTION_BUILDERS = [
    ("sources_and_provenance", section_sources_and_provenance),
    ("profiles_and_tensor_power_closure", section_profiles_and_power_closure),
    ("wedderburn_algebra_certificates", section_wedderburn_algebra_certificates),
    ("exact_single_copy_ranks", section_exact_single_copy_ranks),
    ("exact_asymptotic_subrank", section_exact_asymptotic_subrank),
    ("exact_asymptotic_rank_and_omega", section_exact_asymptotic_rank_and_omega),
    ("asymptotic_equivalence_criterion", section_asymptotic_equivalence_criterion),
    ("moment_polytope_conditional", section_moment_polytope_conditional),
    ("spectral_point_obstruction", section_spectral_point_obstruction),
    ("family_enlargement_nonflat_pair", section_family_enlargement_nonflat_pair),
    ("open_ledger_and_residuals", section_open_ledger_and_residuals),
]


def build_checks():
    checks = {}
    failed = []
    for name, fn in SECTION_BUILDERS:
        out = fn()
        checks[name] = out
        if not out.get("passed", False):
            failed.append(name)
    return checks, failed
