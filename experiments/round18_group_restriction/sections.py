"""Checks and result assembly for Round-18 lane ``round18_group_restriction``."""

from __future__ import annotations

import hashlib

from . import core

LANE = "round18_group_restriction"
OWNER = "round18-group-restriction"
ROUND = 18
PREFIX = "R18GR-"
COMMAND = "python3 -m experiments.round18_group_restriction.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_group_restriction.py"

STARTUP_WEB_SEARCH_IDS = [
    "my122timh1ntt1",  # CVZ / Yamaguchi / Waldron queries
    "my122yq6fc8sxe",  # Hall-Paige / four-qubit invariants / relative invariants
]

FETCH_RESPONSE_IDS = [
    "my1235z1d5knql",  # CVZ abstract + v3 HTML; Yamaguchi abstract + v1 HTML
    "my1238k8uq8nzj",  # Waldron abstract + v1 HTML; Bray et al. arXiv:1811.12671v2 PDF
]

CAPS = {
    "records": 19,
    "orders": [4, 6, 8, 9, 12, 16],
    "max_group_order": 16,
    "support_size_formula": "d^2 per T_{G,alpha} (d = |G|)",
    "groups": [
        "C_4", "F_2^2", "C_6", "S_3", "Z_2 x Z_4", "D_4", "Q_8",
        "Z_3^2", "A_4", "Z_2 x Z_6", "Z_4^2",
    ],
    "determinant_inclusion_exclusion_max_d": 12,
    "determinant_subsets_max": 4096,
    "modular_prime": core.MOD_PRIME,
    "determinant_coefficient_bound": "|coeff| <= d! < MOD_PRIME/2 for d <= 12",
    "lp_pairs_max": 120,
    "direct_I4_check_support_terms": 16,
    "direct_I4_quadruples_max": 65536,
    "note": (
        "bounded exact computations certify finite facts only; no finite cap "
        "is promoted to an unbounded or asymptotic theorem"
    ),
}


def _sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sources():
    defs = [
        {
            "id": "CVZ17",
            "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "venue": (
                "arXiv:1709.07851v3 [math.CO] (26 May 2018); J. Amer. Math. Soc. "
                "36(1) (2023) 31-79; DOI 10.1090/jams/996"
            ),
            "url": "https://arxiv.org/abs/1709.07851",
            "html_url": "https://arxiv.org/html/1709.07851v3",
            "fetch_response_ids": ["my1235z1d5knql"],
            "used_labels": [
                "Section 1.1 (restriction preorder and n+o(n) asymptotic restriction)",
                "Theorem 1.1 (Spectral theorem)",
                "Example 1.4 (Gauge points)",
                "Proposition 1.6 (Q~ = min xi, R~ = max xi)",
            ],
            "ascii_snippet": (
                "Theorem 1.1 (Spectral theorem). For any semiring X subset T there are "
                "a compact space Delta and a semiring homomorphism phi such that a <~ b "
                "if and only if phi(a) <= phi(b)."
            ),
            "note": "Used for the asymptotic restriction preorder, spectral point axioms and Q~/R~ duality.",
        },
        {
            "id": "YAMAGUCHI14",
            "authors": "Naoya Yamaguchi",
            "title": "Factorization of group determinant in some group algebras",
            "venue": "arXiv:1405.1900v1 [math.RT], 8 May 2014, 22 pp. (preprint)",
            "url": "https://arxiv.org/abs/1405.1900",
            "html_url": "https://arxiv.org/html/1405.1900v1",
            "fetch_response_ids": ["my1235z1d5knql"],
            "used_labels": [
                "Theorem 1 / Theorem 8 (Frobenius group determinant)",
                "Theorem 12 (abelian group algebra factorization)",
                "Theorem 20 / Theorem 23 (D_m and Q_m group determinant)",
            ],
            "ascii_snippet": (
                "Theorem 8 (Frobenius). Let G^ be a complete set of irreducible "
                "representations of G. Then Theta(G) = prod_{phi in G^} "
                "det(sum_{g in G} phi(g) x_g)^{deg phi}."
            ),
            "note": "Used as context for the trivial-cocycle slice determinant; lane never relies on it for the new invariants.",
        },
        {
            "id": "WALDRON18",
            "authors": "Shayne Waldron",
            "title": "The Fourier transform of a projective group frame",
            "venue": "arXiv:1806.06067v1 [math.RT], 14 Jun 2018, 26 pp. (preprint)",
            "url": "https://arxiv.org/abs/1806.06067",
            "html_url": "https://arxiv.org/html/1806.06067v1",
            "fetch_response_ids": ["my1238k8uq8nzj"],
            "used_labels": [
                "Theorem 4.1 eq. (4.15)/(4.16) (orthogonality of projective representation coordinates)",
                "Example 7.2 (determinant factorization of (G,alpha)-matrices)",
            ],
            "ascii_snippet": (
                "Example 7.2: det(M_alpha(nu)) = prod_rho det(B_rho)^{d_rho} "
                "= prod_{rho in R} det((F_alpha nu)_rho)^{d_rho}."
            ),
            "note": "Used as context for twisted group algebra determinant factorisation; lane invariants are computed directly.",
        },
        {
            "id": "HALL_PAIGE_BRAY19",
            "authors": "John N. Bray, Qi Cai, Peter J. Cameron, Pablo Spiga, Hua Zhang",
            "title": "The Hall-Paige conjecture, and synchronization for affine and diagonal groups",
            "venue": "arXiv:1811.12671v2 [math.GR], 26 Feb 2019, 14 pp. (preprint)",
            "url": "https://arxiv.org/pdf/1811.12671",
            "fetch_response_ids": ["my1238k8uq8nzj"],
            "used_labels": [
                "Section 2.1 definition of complete mapping",
                "Theorem 2.1 (finite group has complete mapping iff Sylow 2-subgroups are not cyclic)",
            ],
            "ascii_snippet": (
                "Theorem 2.1 A finite group G has a complete mapping if and only if "
                "its Sylow 2-subgroups are not cyclic."
            ),
            "note": (
                "Context for vanishing of the degree-d alternating contraction on "
                "C4, C6, S3 (cyclic Sylow 2) and for the existence of complete mappings "
                "otherwise; vanishing on A4 records is signed cancellation, not absence."
            ),
        },
    ]
    for s in defs:
        s["ascii_snippet_sha256"] = _sha256_text(s["ascii_snippet"])
    return defs


def _record_meta(rec):
    return {
        "key": rec["key"],
        "group": rec["G"].name,
        "order": rec["d"],
        "field_n": rec["field_n"],
        "fraction_field": {
            1: "Q", 3: "Q(zeta_3)", 4: "Q(i)", 6: "Q(zeta_6)",
            8: "Q(zeta_8)", 12: "Q(zeta_12)",
        }[rec["field_n"]],
        "cocycle_kind": (
            "trivial" if all(v % rec["field_n"] == 0 for v in rec["alpha_exp"].values())
            else "nontrivial_roots_of_unity"
        ),
        "note": rec["note"],
    }


def build_all():
    records = core.make_records()
    rb = {r["key"]: r for r in records}
    checks = []

    # C01: lane contract, exact arithmetic, catalogue and cocycle verification
    cat = []
    verify_bad = 0
    for r in records:
        G = r["G"]
        assoc, inv, ident = G.verify()
        bad = core.verify_cocycle_exp(G, r["alpha_exp"], r["field_n"])
        verify_bad += assoc + inv + ident + bad
        cat.append({
            "key": r["key"],
            "order": r["d"],
            "field_n": r["field_n"],
            "group_name": G.name,
            "alpha_exp_values": sorted(set(r["alpha_exp"].values())),
            "associativity_violations": assoc,
            "inverse_violations": inv,
            "identity_violations": ident,
            "cocycle_violations": bad,
        })
    checks.append({
        "name": "C01_lane_contract_and_catalogue",
        "ok": verify_bad == 0 and len(records) == 19,
        "result": {
            "records": [_record_meta(r) for r in records],
            "record_count": len(records),
            "total_verification_violations": verify_bad,
            "exact_arithmetic": (
                "int/Fraction; Q(zeta_n) n in {1,3,4,6,8,12}; modular exact "
                "evaluation modulo %d with coefficient bound |coeff|<=d!<p/2"
                % core.MOD_PRIME
            ),
            "startup_web_search_ids": list(STARTUP_WEB_SEARCH_IDS),
            "fetch_response_ids": list(FETCH_RESPONSE_IDS),
            "caps": CAPS,
            "catalogue": cat,
        },
    })

    # C02: support/concise/ranks/detX and profiles
    profile_rows = []
    profile_ok = True
    detX_map = {}
    for r in records:
        info = core.support_and_cut_ranks(r)
        dx = core.det_X02(r)
        detX_map[r["key"]] = dx
        ok = (info["support_size"] == r["d"] ** 2 and info["concise"]
              and info["connected"]
              and info["canonical_cut_ranks"] == [r["d"], r["d"], r["d"] ** 2, r["d"],
                                                  r["d"] ** 2, r["d"], r["d"]])
        if not ok:
            profile_ok = False
        row = {
            "key": r["key"],
            "support_size": info["support_size"],
            "singleton_ranks": info["singleton_ranks"],
            "concise": info["concise"],
            "connected": info["connected"],
            "canonical_cut_ranks": info["canonical_cut_ranks"],
            "cut_01_23_rank": info["cut_01_23_rank"],
            "cut_02_13_rank": info["cut_02_13_rank"],
            "cut_03_12_rank": info["cut_03_12_rank"],
            "rank_one_lines_support_subspace": info["rank_one_lines_support_subspace"],
            "cut_02_13_perm_sign": info["cut_02_13_perm_sign"],
            "cut_03_12_perm_sign": info["cut_03_12_perm_sign"],
            "det_X02": dx.to_str(),
        }
        profile_rows.append(row)
    checks.append({
        "name": "C02_support_concise_ranks_and_detX",
        "ok": profile_ok,
        "result": {
            "note": (
                "Exact support projection/rank certificates in the declared inverse-output "
                "convention T = sum alpha(a,b)|a,b,ab,(ab)^{-1}>.  Balanced/matched complete "
                "flat profiles [d,d,d^2,d,d^2,d,d] are cited from committed sibling R18ALSEP/"
                "R18GC2 (not recomputed here); concise singleton ranks d and canonical cut "
                "ranks are certified in-lane."
            ),
            "all_concise_connected_matched_ranks": profile_ok,
            "records": profile_rows,
        },
    })

    # C03: alternating contraction I_d exact
    I_rows = []
    I_map = {}
    I_ok = True
    for r in records:
        status, Ival, tc = core.alternating_contraction_I(r)
        if status == "ok":
            zero = Ival.is_zero()
            I_map[r["key"]] = (status, Ival, tc)
            row = {
                "key": r["key"], "d": r["d"], "status": status,
                "top_coefficient": tc.to_str(),
                "I_d": Ival.to_str(),
                "I_d_zero": zero,
                "inversion_sign": r["G"].inversion_sign(),
            }
        else:
            I_map[r["key"]] = (status, None, None)
            row = {
                "key": r["key"], "d": r["d"], "status": status,
                "top_coefficient": None, "I_d": None, "I_d_zero": None,
                "inversion_sign": r["G"].inversion_sign(),
            }
        I_rows.append(row)
    # exact direct I_4 checks for the three order-4 records
    direct4 = {}
    for key in ("C4_triv", "F2_2_triv", "F2_2_pauli"):
        r = rb[key]
        terms = core.tensor_product_terms_basis(r)
        val = core.direct_I4_product_terms(terms)
        direct4[key] = val
        if I_map[key][0] == "ok":
            if val != I_map[key][1].scalar_rational():
                I_ok = False
    if direct4.get("F2_2_triv") != 192 or direct4.get("C4_triv") != 0:
        I_ok = False
    # consistency checks on target values
    def _rational_I(key):
        st, val, _ = I_map[key]
        return None if st != "ok" else val.scalar_rational()
    if not (_rational_I("C4_triv") == 0 and _rational_I("F2_2_triv") == 192):
        I_ok = False
    if not (_rational_I("D4_triv") == 5160960 and _rational_I("Q8_triv") == -15482880):
        I_ok = False
    if not (_rational_I("Z2Z4_nontriv") == -5160960 and _rational_I("D4_nontriv") == 0):
        I_ok = False
    cov = core.covariance_check_I4_R4()
    if not (cov["I4_scales_by_chi"] and cov["R4_invariant"]):
        I_ok = False
    checks.append({
        "name": "C03_alternating_contraction_I",
        "ok": I_ok,
        "result": {
            "definition": (
                "I_d(T) = sum_{d copies} prod_{p=0}^3 eps_d(indices_p) T_{x_1}...T_{x_d}; "
                "for T_{G,alpha} in inverse-output convention I_d = d! * sgn(inv) * "
                "[prod_g lambda_g] D_T(lambda), where D_T(lambda)=det(M_lambda), "
                "M_lambda[a,b]=lambda_{ab} alpha(a,b)."
            ),
            "model": "no floats; inclusion-exclusion over 2^d 0/1 lambda values with exact determinant evaluation at all primitive field roots modulo %d" % core.MOD_PRIME,
            "cap": "d <= 12 (order 16 records not evaluated here)",
            "rows": I_rows,
            "direct_I4_product_term_checks": direct4,
            "covariance_check_I4_R4": cov,
        },
    })

    # C04: absolute invariant R_d = det(X02)/I_d^d
    R_rows = []
    R_map = {}
    R_values_ok = True
    for r in records:
        st, Ival, tc = I_map[r["key"]]
        if st == "ok":
            stR, Rval = core.absolute_invariant_R(r, Ival, detX_map[r["key"]])
            if stR == "ok":
                R_str = Rval.to_str()
                R_map[r["key"]] = (stR, Rval, R_str)
                R_rows.append({
                    "key": r["key"], "d": r["d"], "status": stR,
                    "det_X02": detX_map[r["key"]].to_str(),
                    "I_d": Ival.to_str(), "R_d": R_str,
                })
            else:
                R_map[r["key"]] = (stR, None, None)
                R_rows.append({
                    "key": r["key"], "d": r["d"], "status": stR,
                    "det_X02": detX_map[r["key"]].to_str(),
                    "I_d": Ival.to_str(), "R_d": None,
                })
        else:
            R_map[r["key"]] = ("cap_d_gt_12", None, None)
            R_rows.append({
                "key": r["key"], "d": r["d"], "status": "cap_d_gt_12",
                "det_X02": detX_map[r["key"]].to_str(), "I_d": None, "R_d": None,
            })
    # ratio of D4_triv vs Q8_triv R values
    stA, RA, strA = R_map["D4_triv"]
    stB, RB, strB = R_map["Q8_triv"]
    ratio = None
    if stA == "ok" and stB == "ok":
        qa = RA.scalar_rational()
        qb = RB.scalar_rational()
        if qa is not None and qb is not None:
            ratio = qa / qb
    # verify ratio = 3^8 = 6561
    if ratio is None or ratio != core.Fraction(6561, 1):
        R_values_ok = False
    if not (R_map["Z2Z4_nontriv"][0] == "ok" and R_map["D4_nontriv"][0] == "I_d_zero"):
        R_values_ok = False
    checks.append({
        "name": "C04_absolute_invariant_R",
        "ok": R_values_ok,
        "result": {
            "definition": (
                "For d <= 12, d even or odd, I_d != 0 and full-rank X_{02|13}: "
                "R_d(T) = det(X_{02|13}) / I_d(T)^d.  Under local GL maps A_p, "
                "det(X_{02|13}) scales by (prod det A_p)^d and I_d by prod det A_p, "
                "so R_d is an absolute GL^4 invariant."
            ),
            "rows": R_rows,
            "D4_triv_over_Q8_triv_R_ratio": str(ratio) if ratio is not None else None,
            "expected_ratio": "6561 = 3^8",
            "note": "No R value is compared across different formats; all values are exact Q or Q(zeta_n).",
        },
    })

    # C05: rank-1 line-pencil invariant LP
    lp_rows = []
    computed = {}
    lp_ok = True
    for r in records:
        lp = core.lp_invariant(r)
        if not lp["usable"]:
            lp_ok = False
        st, Ival, tc = I_map[r["key"]]
        stR, Rval, Rstr = R_map[r["key"]]
        computed[r["key"]] = {
            "I_status": st,
            "I_zero": (Ival.is_zero() if st == "ok" else None),
            "I_str": (Ival.to_str() if st == "ok" else None),
            "R_status": stR,
            "R_str": Rstr,
            "lp": lp,
        }
        lp_rows.append({
            "key": r["key"],
            "order": r["d"],
            "usable": lp["usable"],
            "num_pairs": lp["num_pairs"],
            "cycle_length_histogram": lp["cycle_length_histogram"],
            "distinct_pattern_count": lp["distinct_pattern_count"],
            "pattern_counts": lp["pattern_counts"],
        })
    checks.append({
        "name": "C05_line_pencil_invariant_LP",
        "ok": lp_ok,
        "result": {
            "definition": (
                "For T with support subspace S = (ker Phi_T)^perp of dimension d and "
                "exactly d rank-1 lines L_i=[w_i] (slice matrices M_i=Phi_T(w_i) invertible), "
                "define for each unordered pair {i,j} the projective similarity class of "
                "M_i^{-1}M_j (equivalently the projective pencil span{M_i,M_j}).  The "
                "multiset over unordered pairs is a GL^4 invariant.  For T_{G,alpha}, "
                "the permutation part of M_g^{-1}M_h is b -> b h^{-1} g; all cycles have "
                "length ord(h^{-1}g).  Cycle products are projective up to a common scalar "
                "c^L; exact ratios are recorded (all equal in this catalogue), so the "
                "cycle-length multiplicity histogram and pattern counts are the effective "
                "separating data."
            ),
            "rows": lp_rows,
        },
    })

    # C06: target pair separations
    target = core.target_pair_summary(records, computed)
    target_ok = all(x["separated_by_own_invariants"] for x in target)
    checks.append({
        "name": "C06_target_pair_separations",
        "ok": target_ok,
        "result": {
            "target_pairs": target,
            "separated_count": sum(1 for x in target if x["separated_by_own_invariants"]),
            "note": (
                "All four target pairs (including the three pairs previously unseparated by "
                "committed sibling invariants) are separated at n=1 by at least one exact "
                "GL^4 invariant computed in-lane."
            ),
        },
    })

    # C07: full same-order separation ledger
    sep = core.build_separation_ledger(records, computed)
    unseparated = [e["pair"] for e in sep["entries"] if not e["own_invariants_separate"]]
    checks.append({
        "name": "C07_same_order_separation_ledger",
        "ok": sep["same_order_pair_count"] == 24,
        "result": {
            "same_order_pair_count": sep["same_order_pair_count"],
            "own_invariant_separated_pair_count": sep["own_invariant_separated_pair_count"],
            "own_invariants_blind_pairs": unseparated,
            "note": (
                "Pairs in own_invariants_blind_pairs are not claimed equivalent; they are "
                "already separated by committed sibling determinant factor pattern or PT "
                "rank (R18GC2/R18AR/R18OD4, read as text and not recomputed here).  All "
                "three previously unseparated same-order pairs are resolved in-lane by LP."
            ),
            "entries": sep["entries"],
        },
    })

    # C08: all-n equal-copy ledger and tensor-power closure certificate
    eq = core.all_n_equal_copy_ledger(records)
    eq_ok = all(x["n1_formula_matches_first"] and x["n1_formula_matches_second"]
                and x["all_n_separation_proved"] for x in eq)
    # tensor power support closure certificate for C4_triv and F2_2_triv (n=2)
    closure_rows = []
    for key in ("C4_triv", "F2_2_triv"):
        r = rb[key]
        G = r["G"]
        d = G.d
        supp_keys = set()
        for a in G.elements:
            for b in G.elements:
                c = G.mul(a, b)
                supp_keys.add((a, b, c, G.inv(c)))
        keys2 = set()
        for k1 in supp_keys:
            for k2 in supp_keys:
                keys2.add((k1, k2))
        closure_rows.append({
            "key": key, "d": d,
            "support_size_n1": len(supp_keys),
            "support_size_n2": len(keys2),
            "expected_d_pow_4": d ** 4,
            "power_support_keys_distinct": len(keys2) == d ** 4,
            "power_singleton_rank_expected": d * d,
            "note": (
                "T_{G,alpha}^{tensor 2} = T_{G^2, alpha^{tensor 2}} has support keys "
                "indexed for each party by pairs of group elements, so singleton ranks "
                "are d^2 and the coefficient of each key is alpha(a1,b1)alpha(a2,b2)."
            ),
        })
    for row in closure_rows:
        if not row["power_support_keys_distinct"]:
            eq_ok = False
    checks.append({
        "name": "C08_all_n_equal_copy_ledger",
        "ok": eq_ok,
        "result": {
            "formula": "for prime p, #unordered line pairs with cycle length p at power n = d^n (|G[p]|^n - 1)/2",
            "pairs": eq,
            "tensor_power_closure_checks": closure_rows,
            "note": (
                "By full-rank singleton rigidity (restated in notes), S^{tensor n} <= "
                "T^{tensor n} implies GL equivalence at format d^n; the displayed "
                "cycle-length counts differ for every n for all four listed pairs, so "
                "no equal-copy restriction exists in either direction for any n.  "
                "Standard asymptotic restriction with n+o(n) copies remains open."
            ),
        },
    })

    # C09: scope correction R17REG and covariance / support counts
    r17_rows = []
    for G in (core.cyclic(4), core.d4()):
        d = G.d
        four_leg_support = set()
        two_index_support = set()
        for a in G.elements:
            for b in G.elements:
                two_index_support.add((a, b, G.mul(a, b), G.inv(G.mul(a, b))))
                for c in G.elements:
                    four_leg_support.add((a, b, c, G.inv(G.mul(G.mul(a, b), c))))
        r17_rows.append({
            "group": G.name, "order": d,
            "our_T_support_size_d_squared": len(two_index_support),
            "R17REG_T_G_support_size_d_cubed": len(four_leg_support),
            "different_tensors": len(two_index_support) != len(four_leg_support),
            "ratio": len(four_leg_support) // len(two_index_support),
        })
    checks.append({
        "name": "C09_scope_correction_R17REG_and_covariance",
        "ok": all(x["different_tensors"] for x in r17_rows),
        "result": {
            "scope_correction": {
                "committed_sibling_claim": (
                    "Committed sibling text cites R17REG-07 (round17_regular) as giving "
                    "an explicit local-unitary equivalence D4 -> Q8 over Q(sqrt(2),i)."
                ),
                "dimension_check": r17_rows,
                "conclusion": (
                    "R17REG-07 concerns the four-leg tensor T_G = sum_{a,b,c} "
                    "|a,b,c,(abc)^{-1}> with d^3 support entries, whereas the lane "
                    "tensor is T_{G,alpha} = sum_{a,b} alpha(a,b)|a,b,ab,(ab)^{-1}> "
                    "with d^2 support entries.  The two tensors have different support "
                    "sizes (d^3 vs d^2) and the cited LU equivalence does not apply; "
                    "in-lane exact GL^4 invariants separate D4_triv from Q8_triv."
                ),
                "references": ["round17_regular R17REG-07 (committed text only, not imported)"],
            },
            "covariance_check_I4_R4": core.covariance_check_I4_R4(),
        },
    })

    # C10: class-K blindness, no-go ledger, open problems
    ck = core.class_k_blindness_ledger(records)
    checks.append({
        "name": "C10_class_K_blindness_and_open_ledger",
        "ok": len(ck) == 4 and all(x["class_K_blind"] for x in ck),
        "result": {
            "class_K_ledger": ck,
            "no_go_and_scope": {
                "spectral_points": (
                    "No universal spectral point or normalized additive multiplicative "
                    "invariant is constructed.  I_d, R_d and LP are fixed-format GL-orbit "
                    "invariants; I_d is format-specific and normalized only up to the "
                    "character prod det(A_p); R_d is defined only when I_d != 0 and "
                    "X_{02|13} is invertible; LP is a multiset invariant defined on the "
                    "locus of tensors with invertible rank-1 line slices.  None is "
                    "promoted to a restriction-monotone or spectral point."
                ),
                "blindness": (
                    "On the matched flat profile [d,d,d^2,d,d^2,d,d], all gauge points "
                    "equal d, R~ = d^2, all standard CVZ quantum functionals are "
                    "rank-determined and equal, and the uniform log-rank sums listed "
                    "in class_K_ledger coincide between each matched pair."
                ),
                "asymptotic_restriction": (
                    "Standard asymptotic restriction (n+o(n) copies, rectangular local "
                    "maps) is open in both directions for every target pair."
                ),
                "open_problems": [
                    "Exact Q~ of the four-party tensors T_{G,alpha} and T pairs (open; R~=d^2 exact, Q~ in [1,d]).",
                    "Existence of a universal spectral point separating any matched pair (none constructed).",
                    "Extension of the alternating contraction I_d to rectangular local maps or higher-degree GL^4 invariants beyond d=12 cap.",
                    "Exact I_16 and R_16 for order-16 records (excluded by d<=12 determinant cap).",
                    "Whether any stronger polynomial GL^4 invariant separates pairs where LP and I_d are blind (e.g., trivial vs nontrivial cocycle on Z2 x Z4 with same group/block order).",
                    "Standard asymptotic restriction and priority/novelty claims: none asserted.",
                ],
                "residual_risks": [
                    "Exact finite certificates cover the 19 declared records only; no bounded computation is promoted to an unbounded theorem.",
                    "The modular inclusion-exclusion bound |coeff|<=d! rests on the permutation expansion of det(M_lambda) with unit-modulus entries; d=12 satisfies 2*12! < MOD_PRIME.",
                    "LP invariance is proved for tensors whose support subspace has finitely many rank-1 lines and invertible line slices; all declared records satisfy this, but projections onto other tensors are not implied.",
                    "All-n equal-copy separation uses the exact tensor-power closure T_{G,alpha}^{tensor n}=T_{G^n, alpha^{tensor n}} and the cycle-length formula; it does not constrain n+o(n) rectangular maps.",
                    "External theorems (CVZ17, Yamaguchi14, Waldron18, Hall-Paige/Bray19) are cited and not reproved; finite certificates are in-lane.",
                    "No omega>2, priority, novelty, physics/quantum or completed-theory claim.",
                ],
                "all_class_K_blind": all(x["class_K_blind"] for x in ck),
            },
        },
    })

    # C11: primary sources and provenance
    sources = _sources()
    checks.append({
        "name": "C11_sources_and_provenance",
        "ok": all(s["ascii_snippet_sha256"] for s in sources),
        "result": {
            "primary_sources": sources,
            "startup_web_search_ids": list(STARTUP_WEB_SEARCH_IDS),
            "fetch_response_ids": list(FETCH_RESPONSE_IDS),
            "committed_siblings_read_as_text_only": [
                "round18_algebraic_restriction",
                "round18_operator_algebra3",
                "round18_operator_dual4",
                "round18_group_cocycle2",
                "round18_algebraic_asymptotic_sep",
                "round18_algebraic_asymptotic",
                "round17_regular",
            ],
            "note": "Snippets are declared ASCII transcriptions; sha256 covers the declared ASCII string, not remote bytes.",
        },
    })

    failed = [c["name"] for c in checks if not c["ok"]]
    body = {
        "definitions": {
            "T_{G,alpha}": (
                "sum_{a,b in G} alpha(a,b) |a>_0 |b>_1 |ab>_2 |(ab)^{-1}>_3 "
                "(four-party, support d^2; inverse-output convention)"
            ),
            "alpha": "normalised unit-modulus 2-cocycle, checked over all d^3 triples",
            "GL^4_equivalence": "S=(A_0 tensor A_1 tensor A_2 tensor A_3)T with all A_p invertible",
            "restriction": "S <= T iff S=(A_0 tensor ... tensor A_3)T with linear A_p",
            "asymptotic_restriction": "S <~ T iff S^{tensor n} <= T^{tensor (n+o(n))} for a sequence o(n)",
            "I_d": (
                "degree-d alternating contraction: sum over d support copies of "
                "prod_p eps_d(indices of party p) times product of T entries; "
                "for T_{G,alpha}, I_d = d! * sgn(g->g^{-1}) * [prod_g lambda_g]D_T(lambda)"
            ),
            "R_d": "det(X_{02|13})/I_d^d, absolute GL^4 invariant where I_d != 0 and X_{02|13} invertible",
            "LP": (
                "rank-1 line-pencil multiset: for each unordered pair of contractible "
                "rank-1 lines of the support subspace S, the projective similarity "
                "class of the pair of slice matrices; exact cycle-length histogram"
            ),
            "full_rank_singleton_rigidity": (
                "same-format concise tensors (singleton flattening rank equal to local "
                "dimension d) admit only invertible local maps in any restriction, so "
                "a GL^4 invariant difference proves non-GL and single-copy incomparability"
            ),
            "fields": "Q, Q(i), Q(zeta_3), Q(zeta_6), Q(zeta_8), Q(zeta_12); asymptotic statements over C via cited theorems",
        },
        "checks": checks,
        "summary": {
            "all_checks_passed": len(failed) == 0,
            "check_count": len(checks),
            "passed": len(checks) - len(failed),
            "failed": len(failed),
            "failed_checks": failed,
        },
    }
    return body
