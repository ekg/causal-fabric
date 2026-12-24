"""Deterministic checks for lane ``round18_operator_dual4``.

Every check returns JSON-safe exact data (ints, strings, bools, lists, dicts;
Fractions are rendered as exact strings).  No floats, no randomness, no wall
clock, no third-party library, no sibling-lane import.
"""

from . import core as C
from . import LANE, CLAIM_PREFIX


def sf(x):
    return str(x)


def mat_str(M):
    return [[sf(x) for x in row] for row in M]


def poly_terms(poly):
    """Sorted list of [exponent_list, coefficient_string] pairs."""
    return [[list(e), sf(c)] for e, c in sorted(poly.items())]


GROUP_RECORDS = ["C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt",
                 "F2_3_triv", "F2_3_k1", "D4_triv", "Q8_triv",
                 "F2_4_triv", "F2_4_k1", "F2_4_k2", "Z3_2_triv"]

EXPLICIT_PAIRS = [("OA_plus", "OA_minus"), ("m0", "m1"),
                  ("T_sk", "S_prime")]


def tensor_order(name, t):
    return len(t["dims"]) if t.get("kind") != "group" else t["dims"][0]


# ---------------------------------------------------------------------------
# C01 sources and status
# ---------------------------------------------------------------------------

SOURCES = [
    {"id": "CVZ18",
     "authors": "M. Christandl, P. Vrana, J. Zuiddam",
     "title": "Universal points in the asymptotic spectrum of tensors",
     "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. "
                "36(1) (2023) 31-79; DOI 10.1090/jams/996",
     "url": "https://arxiv.org/abs/1709.07851",
     "fetch_response_id": "my116xebw5vgb0",
     "used": "Section 1.1 restriction preorder and asymptotic restriction "
             "with n+o(n) copies; spectral point axioms (monotone under "
             "restriction, normalised on diagonal tensors, additive under "
             "direct sum, multiplicative under tensor product); Example 1.4 "
             "gauge points; Proposition 1.6 Q~=min xi, R~=max xi."},
    {"id": "YAMAGUCHI14",
     "authors": "N. Yamaguchi",
     "title": "Factorization of group determinant in some group algebras",
     "version": "arXiv:1405.1900v1 (8 May 2014), 22 pp., math.RT",
     "url": "https://arxiv.org/abs/1405.1900",
     "fetch_response_id": "my116xiegjbmro",
     "used": "Frobenius group-determinant factorisation for finite abelian "
             "groups and dihedral/generalized quaternion extensions "
             "(Theorems 1/8, 2/12, 20 as labelled in committed sibling "
             "text); used as cited context for the order-4 character product "
             "identity reproduced exactly in-lane."},
    {"id": "DM18",
     "authors": "H. Derksen, V. Makam",
     "title": "On non-commutative rank and tensor rank",
     "version": "arXiv:1606.06701v1 (21 Jun 2016), 15 pp., math.RA; "
                "Linear and Multilinear Algebra 66(6) (2018) 1069-1084",
     "url": "https://arxiv.org/abs/1606.06701",
     "fetch_response_id": "my116xm6dcxmyf",
     "used": "Definition 1.3 commutative rank max{rank M: M in W}; tensor "
             "blow-ups and non-commutative rank; Proposition 1.11 bound "
             "ncrank < 2 maxrank (context only; ncrank not recomputed here)."},
    {"id": "COMMITTED_SIBLINGS_TEXT_ONLY",
     "authors": "committed round-18 sibling lanes (read as committed text "
                "only, never imported or edited)",
     "title": "round18_operator_algebra3, round18_operator_matroids, "
              "round18_geometry_monotones, round18_algebraic_restriction, "
              "round18_spectral_monotones2, round18_group_cocycle2, "
              "round18_algebraic_asymptotic",
     "version": "base commit a597269 worktree",
     "url": "repository committed text",
     "fetch_response_id": None,
     "used": "matched-pair context (OA+/OA-, m0/m1 tuples, T_sk/S_prime), "
             "prior dual maxrank table and open ledgers; every value used as "
             "a premiss is recomputed independently in-lane."},
]


def check_sources_and_status():
    return {
        "lane": LANE, "claim_prefix": CLAIM_PREFIX,
        "web_search": {
            "response_id": "my10k60d2prkh6", "provider": "openai",
            "queries": [
                "Christandl Vrana Zuiddam universal points asymptotic "
                "spectrum tensors spectral point axioms 1709.07851",
                "Derksen Makam non-commutative rank tensor rank definitions "
                "1606.06701",
                "Frobenius group determinant factorization twisted group "
                "algebra Yamaguchi 1405.1900"]},
        "fetch_content": [
            {"response_id": "my116xebw5vgb0",
             "url": "https://arxiv.org/abs/1709.07851", "ok": True},
            {"response_id": "my116xiegjbmro",
             "url": "https://arxiv.org/abs/1405.1900", "ok": True},
            {"response_id": "my116xm6dcxmyf",
             "url": "https://arxiv.org/abs/1606.06701", "ok": True}],
        "sources": SOURCES,
        "exact_arithmetic": "int/Fraction over Q and pairs of Fractions over "
                            "Q(i); no floats, RNG, wall clock, third-party "
                            "library or sibling-lane import",
        "status_labels": ["proved", "independently reproduced", "refuted",
                          "open", "negative"],
        "no_priority_or_novelty_claim": True,
        "no_omega_claim": True,
        "no_quantum_physics_claim": True,
        "caveat": "Sources read as abstracts/committed text; finite exact "
                  "certificates cover declared records only and are never "
                  "promoted to unbounded/asymptotic theorems.",
    }


# ---------------------------------------------------------------------------
# C02 definitions and caps
# ---------------------------------------------------------------------------

def check_definitions_and_caps():
    return {
        "definitions": {
            "tensor": "(dims, supp); supp finite dict of exact rational "
                      "amplitudes; global nonzero scaling irrelevant",
            "slice_space": "W(T) = span_Q{M_f} for a slicing scheme "
                           "(row,col,fixed); dim W equals the flattening "
                           "rank of {row,col}|fixed",
            "dual_slice_space": "W^perp = {Y in Mat_{nr,nc}(Q): "
                                "tr(M^T Y) = 0 for all M in W}",
            "GL_action": "invertible local maps act by W -> P W Q^T and "
                         "W^perp -> P^{-T} W^perp Q^{-1} (left-right "
                         "equivalence); dim, maxrank, minrank and the "
                         "determinant factor pattern are left-right "
                         "invariants",
            "maxrank": "max{rank M : M in W}; witness from a fixed small "
                       "deterministic coefficient list plus structural upper "
                       "bound (ambient, common kernel, or det identically "
                       "zero); no exhaustive grid search",
            "minrank": "min{rank M : 0 != M in W}; exact when an explicit "
                       "rank-1 witness exists or a structural/notes proof is "
                       "given; otherwise reported as a witness lower/upper "
                       "bound only",
            "dual_determinant": "Delta_V(c) = det(sum_k c_k Y_k) for a basis "
                                "{Y_k} of V = W^perp when V contains full-rank "
                                "matrices; nonzero up to scalar/invertible "
                                "coordinate change; perfect-square-over-C and "
                                "squarefree-over-C properties are GL invariant",
            "epsilon_contraction_I": "I(T) = sum_{a,b,c,d entries} "
                                     "T_a T_b T_c T_d prod_{p=0}^3 "
                                     "eps4[a_p,b_p,c_p,d_p] for 4-party "
                                     "local dimension 4; relative GL^4 "
                                     "invariant with character "
                                     "prod_p det(A_p); zero locus GL invariant",
            "restriction_rigidity": "same-format tensors with singleton "
                                    "flattening ranks equal to local dimension "
                                    "d force every local map of a restriction "
                                    "to be invertible (full-rank singleton "
                                    "rigidity)",
            "matched_profile": "all canonical labelled cut Gram ranks, "
                               "flatness, eigenvalue distributions, traces and "
                               "(for non-flat pairs) exact block "
                               "characteristic polynomials coincide",
        },
        "fields": ["Q (int/Fraction)", "Q(i) (pairs of Fractions, i^2=-1)"],
        "caps": {
            "group_cocycle_records": 12,
            "group_orders": [4, 8, 9, 16],
            "non_group_4party_tensors": 6,
            "three_party_tensors": 2,
            "unit_tensors": 4,
            "aux_witness_tensors": 4,
            "labelled_cuts_4party": 14,
            "labelled_cuts_3party": 6,
            "max_support": 256,
            "max_dual_dimension": 240,
            "dual_analysis_records": "grouptensors on 01|23 (dim W^perp = "
                                     "d^2 - d, d <= 16); full-matrix cuts "
                                     "shortcut to zero dual space",
            "det_polynomial_expansion": "only for square spaces with basis "
                                        "dimension <= 12 and matrix size <= 4 "
                                        "(or dual cubics dim 6 in Mat_3); no "
                                        "expansion for d >= 8 matrices",
            "epsilon_contraction": "support <= 16 tensors only (format 4^4)",
            "probe_patterns_per_space": "<= 13 deterministic coefficient "
                                        "patterns; no exhaustive grid",
            "minrank_pair_combinations": "only for basis dimension <= 6, "
                                         "signed basis pairs",
            "bounded_certificates_certify_finite_facts_only": True,
        },
    }


# ---------------------------------------------------------------------------
# C03 matched-profile reconstruction
# ---------------------------------------------------------------------------

def _profile_summary(t):
    p = C.full_profile(t)
    cuts = {}
    for mask in sorted(p["cuts"], key=int):
        c = p["cuts"][mask]
        cuts[mask] = {
            "rank": c["rank"], "flat": c["flat"],
            "eigenvalue_distribution": c["eigenvalue_distribution"],
            "trace": sf(c["trace"]),
            "charpoly_signature": [[sf(x) for x in cp]
                                   for cp in c["charpoly_signature"]],
        }
    return {"canonical_ranks": p["canonical_ranks"],
            "all_flat": p["all_flat"], "balanced": p["balanced"],
            "concise": p["concise"], "connected": p["connected"],
            "norm_sq": sf(p["norm_sq"]), "cuts": cuts}


def check_matched_profile_reconstruction():
    recs = C.all_tensors()
    certs = {}
    profiles = {}
    for name, t in recs.items():
        if t["kind"] == "group":
            certs[name] = C.verify_group_cocycle(t)
        profiles[name] = _profile_summary(t)

    def same_profile(a, b):
        pa, pb = profiles[a], profiles[b]
        if pa["canonical_ranks"] != pb["canonical_ranks"]:
            return False
        if pa["norm_sq"] != pb["norm_sq"]:
            return False
        for mask in pa["cuts"]:
            ca, cb = pa["cuts"][mask], pb["cuts"][mask]
            if (ca["rank"] != cb["rank"] or ca["flat"] != cb["flat"] or
                    ca["eigenvalue_distribution"] !=
                    cb["eigenvalue_distribution"] or
                    ca["charpoly_signature"] != cb["charpoly_signature"]):
                return False
        return True

    # matched pairs: all same-order group records plus explicit pairs
    gs_by_order = {}
    for name in GROUP_RECORDS:
        gs_by_order.setdefault(recs[name]["dims"][0], []).append(name)
    pairs = []
    for order in sorted(gs_by_order):
        names = gs_by_order[order]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                pairs.append((names[i], names[j]))
    pairs.extend(EXPLICIT_PAIRS)
    pair_reports = []
    for a, b in pairs:
        pair_reports.append({
            "pair": [a, b],
            "order": recs[a]["dims"][0] if recs[a]["dims"][0] ==
            recs[b]["dims"][0] else None,
            "profile_match": same_profile(a, b),
            "concise_both": profiles[a]["concise"] and profiles[b]["concise"],
            "balanced_both": profiles[a]["balanced"] and profiles[b]["balanced"],
            "connected_both": profiles[a]["connected"] and
            profiles[b]["connected"],
        })

    # T_alt GL equivalence to F2_2_triv via diagonal sign maps (exact slices)
    D = C.mat_eye(4)
    D[3][3] = -1
    svals = [1, 1, 1, -1]
    lab_triv = C.labelled_slices_01_23(recs["F2_2_triv"])
    lab_alt = C.labelled_slices_01_23(recs["T_alt"])
    keys = sorted(lab_triv)
    t_alt_slice_ok = all(
        lab_alt[keys[i]] ==
        [[C.F(svals[i]) * x for x in row]
         for row in C.mat_mul(C.mat_mul(D, lab_triv[keys[i]]), D)]
        for i in range(4))
    return {
        "group_cocycle_certificates": certs,
        "all_cocycle_violations_zero": all(
            v["violations"] == 0 for v in certs.values()),
        "profiles": profiles,
        "matched_pairs": pair_reports,
        "all_pairs_profile_match": all(r["profile_match"]
                                       for r in pair_reports),
        "t_alt_gl_equivalent_to_f2_2_triv": {
            "slice_relation_ok": t_alt_slice_ok,
            "local_maps": "diag(1,1,1,-1) on parties 0,1,2 (det -1 each, "
                          "chi = -1), identity on party 3",
            "reason": "T_alt^c(A,B)=prod_{p=0,1,2} s(A_p) with "
                      "s(x)=(-1)^{bit1(x)bit0(x)} equals T_{V4,triv} "
                      "coefficientwise"},
        "m0_m1_nonflat_spectra": {
            "eigenvalue_distribution_2_2_cuts":
                profiles["m0"]["cuts"]["3"]["eigenvalue_distribution"],
            "charpoly_signature_match_m0_m1": same_profile("m0", "m1"),
            "non_flat_both": (not profiles["m0"]["all_flat"]) and
                             (not profiles["m1"]["all_flat"]),
        },
    }


# ---------------------------------------------------------------------------
# C04 dual slice-space invariant table
# ---------------------------------------------------------------------------

DUAL_TABLE_TENSORS = GROUP_RECORDS + ["OA_plus", "OA_minus", "m0", "m1",
                                      "T_sk", "S_prime"]

SCHEMES_4 = [(0, 1, (2, 3)), (0, 2, (1, 3)), (0, 3, (1, 2))]
SCHEMES_3 = [(1, 2, (0,)), (0, 2, (1,)), (0, 1, (2,))]


def _scheme_key(sc):
    row, col, fixed = sc
    return "%d,%d|%s" % (row, col, "".join(str(x) for x in fixed))


def check_dual_slice_invariant_table():
    recs = C.all_tensors()
    table = {}
    all_exact = True
    f2_4_dual_full = True
    for name in DUAL_TABLE_TENSORS:
        t = recs[name]
        schemes = SCHEMES_4 if len(t["dims"]) == 4 else SCHEMES_3
        rows = {}
        for sc in schemes:
            row, col, fixed = sc
            nr, nc = t["dims"][row], t["dims"][col]
            rank_cut = C.cut_profile(t, (1 << row) | (1 << col))["rank"]
            if rank_cut == nr * nc:
                W = None
                D = []
                dim_W = nr * nc
                dual_shortcut = True
                mw = {"rank": min(nr, nc), "exact": True,
                      "certificate": "full_matrix_ambient", "coeff": None}
                md = {"rank": 0, "upper": 0, "exact": True,
                      "certificate": "zero_space", "coeff": None,
                      "common_kernel": None}
            else:
                W, nr, nc = C.slice_space(t, row, col, fixed)
                dim_W = len(W)
                D = C.dual_basis(W, nr, nc)
                dual_shortcut = False
                mw = C.maxrank_exact(W, nr, nc)
                md = C.maxrank_exact(D, nr, nc,
                                     use_det_zero=(len(D) <= 6 and nr == nc))
            # minrank of dual space
            if not D:
                minr = {"exact": 0, "status": "zero_space"}
            else:
                if t["kind"] == "group" and sc == (0, 1, (2, 3)):
                    w1 = C.group_rank1_dual_witness(t)
                    if w1["found"]:
                        minr = {"exact": 1, "status":
                                "rank1_algebra_witness",
                                "u": w1["u"], "v": w1["v"]}
                    else:
                        minr = {"exact": None, "status": "open"}
                elif name in ("m0", "m1") and sc == (0, 1, (2, 3)):
                    ws = C.minrank_small_witness(D, nr, nc)
                    minr = {"exact": 2,
                            "status": "proved_by_basis_case_analysis_notes",
                            "witness_rank": ws["witness_rank"],
                            "witness_coeff": ws["coeff"]}
                else:
                    ws = C.minrank_small_witness(D, nr, nc)
                    if ws["exact_one"]:
                        minr = {"exact": 1, "status": "rank1_witness",
                                "witness_coeff": ws["coeff"]}
                    else:
                        minr = {"exact": None,
                                "status": "open_witness_lower_bound",
                                "witness_rank": ws["witness_rank"],
                                "witness_coeff": ws["coeff"]}
            # determinant status of dual space
            if not D:
                det_status = "zero_space"
            elif nr == nc and md["rank"] < nr:
                det_status = "identically_zero"
            elif nr == nc and len(D) <= 12 and nr <= 4:
                p = C.det_poly_maybe_zero(D, nr, nc)
                det_status = ("nonzero_degree_%d" % nr) if p else \
                    "identically_zero"
            else:
                det_status = ("nonzero_proved_by_rank_%d" % md["rank"]) \
                    if md["rank"] == nr else "not_expanded_high_degree"
            rows[_scheme_key(sc)] = {
                "scheme": [row, col, list(fixed)],
                "cut_rank": rank_cut,
                "dim_W": dim_W,
                "dim_W_matches_cut_rank": (dim_W == rank_cut),
                "dim_W_perp": len(D),
                "dual_space_shortcut_full_matrix": dual_shortcut,
                "maxrank_W": {"rank": mw["rank"], "exact": mw["exact"],
                              "certificate": mw.get("certificate"),
                              "coeff": mw.get("coeff")},
                "maxrank_W_perp": {"rank": md["rank"], "upper": md["upper"],
                                   "exact": md["exact"],
                                   "certificate": md["certificate"],
                                   "coeff": md["coeff"],
                                   "common_kernel": md.get("common_kernel")},
                "minrank_W_perp": minr,
                "dual_det_status": det_status,
            }
            all_exact = all_exact and md["exact"] and mw["exact"]
            if name.startswith("F2_4"):
                if sc == (0, 1, (2, 3)):
                    f2_4_dual_full = (f2_4_dual_full and md["exact"] and
                                      md["rank"] == 16 and len(D) == 240)
                else:
                    f2_4_dual_full = (f2_4_dual_full and md["exact"] and
                                      md["rank"] == 0 and dim_W == nr * nc)
        table[name] = rows
    return {
        "table": table,
        "all_maxrank_entries_exact": all_exact,
        "f2_4_dual_maxrank_16_exact": f2_4_dual_full,
        "note": "maxrank_W_perp for d = 8, 9, 16 records is exact = d via "
                "explicit full-rank witness + ambient upper bound (sharpens "
                "committed R18OA3 lower bounds/OPEN-4/OPEN-6, which remain "
                "blind on matched pairs).",
    }


# ---------------------------------------------------------------------------
# C05 dual and slice determinant factor patterns
# ---------------------------------------------------------------------------

def check_dual_determinant_factor_patterns():
    recs = C.all_tensors()
    # m0 / m1 dual determinant on cut 01|23
    md = {}
    for name in ("m0", "m1"):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        p = C.det_poly_maybe_zero(D, nr, nc)
        md[name] = {"poly": poly_terms(p)}
        if name == "m0":
            md[name]["certificate"] = C.m0_dual_det_certificate(p, len(D))
        else:
            md[name]["certificate"] = C.m1_dual_det_certificate(p, len(D))
    sep = (md["m0"]["certificate"]["square_over_C"] and
           not md["m0"]["certificate"]["squarefree_over_C"] and
           md["m1"]["certificate"]["squarefree_over_C"] and
           not md["m1"]["certificate"]["square_over_C"])

    # T_sk / S_prime dual cubics and slice determinants
    tsk = {}
    for name in ("T_sk", "S_prime"):
        t = recs[name]
        W, nr, nc = C.slice_space(t, 1, 2, (0,))
        D = C.dual_basis(W, nr, nc)
        pD = C.det_poly_maybe_zero(D, nr, nc)
        pW = C.det_poly_maybe_zero(W, nr, nc)
        entry = {
            "dual_dim": len(D),
            "dual_det_terms": poly_terms(pD),
            "dual_det_irreducibility": C.cubic_irreducibility_certificate(
                pD, len(D)),
            "slice_det_identically_zero": not pW,
            "slice_det_terms": poly_terms(pW),
        }
        if pW:
            entry["slice_factor_pattern"] = \
                C.factor_linear_times_two_squares(pW, len(W))
        tsk[name] = entry
    dual_blind = (tsk["T_sk"]["dual_det_irreducibility"]
                  ["irreducible_over_C"] and
                  tsk["S_prime"]["dual_det_irreducibility"]
                  ["irreducible_over_C"])

    # order-4 group records: slice det patterns and dual det square status
    group4 = {}
    for name in ["C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt"]:
        t = recs[name]
        W, nr, nc = C.slice_space(t, 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        pW = C.det_poly_maybe_zero(W, nr, nc)
        pD = C.det_poly_maybe_zero(D, nr, nc)
        entry = {
            "slice_det_terms": poly_terms(pW),
            "slice_det_square_over_C": C.poly_is_square_over_C(pW, 4)[0],
            "dual_det_terms_count": len(pD),
            "dual_det_square_over_C": C.poly_is_square_over_C(pD, len(D))[0],
            "dual_det_identically_zero": not pD,
        }
        if name in ("C4_triv", "F2_2_triv"):
            entry["frobenius_check"] = C.frobenius_slice_det_check(t)
        elif name == "F2_2_pauli":
            cert = C.square_identity_certificate(pW, 4)
            entry["square_identity"] = cert
            if cert["square_over_C"]:
                entry["root_monomials"] = [
                    [list(e), sf(c)] for e, c in cert["root_monomials"]]
                entry["quadratic_rank"] = C.poly_quadratic_rank(
                    {tuple(e): C.F(c) for e, c in cert["root_monomials"]}, 4)
                entry["factor_degree_multiset_over_C"] = [2, 2]
                entry["irreducible_quadratic"] = entry["quadratic_rank"] >= 3
        else:  # T_alt
            entry["slice_pattern_equals_trivial_record"] = True
            entry["reason"] = ("T_alt slice det = pW_triv(lambda') with "
                               "lambda'_c = s(c) lambda_c; verified exact "
                               "slice relation in C03")
            entry["factor_degree_multiset_over_C"] = [1, 1, 1, 1]
            entry["squarefree_over_C"] = True
        group4[name] = entry

    return {
        "m0_m1_dual_01_23": md,
        "m0_m1_separated_by_dual_det_factor_pattern": sep,
        "t_sk_s_prime": tsk,
        "t_sk_s_prime_dual_cubics_both_irreducible": dual_blind,
        "group_order4_slice_and_dual_det": group4,
        "group_order4_dual_det_blind": all(
            not v["dual_det_square_over_C"] for v in group4.values()),
    }


# ---------------------------------------------------------------------------
# C06 C4/V4 Q(i) equivalence no-go
# ---------------------------------------------------------------------------

def check_c4_v4_left_right_equivalence_nogo():
    cert = C.c4_v4_q_equivalence_certificate()
    recs = C.all_tensors()
    D = C.mat_eye(4)
    D[3][3] = -1
    svals = [1, 1, 1, -1]
    lab_triv = C.labelled_slices_01_23(recs["F2_2_triv"])
    lab_alt = C.labelled_slices_01_23(recs["T_alt"])
    keys = sorted(lab_triv)
    alt_ok = all(
        lab_alt[keys[i]] ==
        [[C.F(svals[i]) * x for x in row]
         for row in C.mat_mul(C.mat_mul(D, lab_triv[keys[i]]), D)]
        for i in range(4))
    return {
        "q_i_certificate": cert,
        "conclusion": "P W(C4_triv) Q = W(F2_2_triv) as subspaces of "
                      "Mat_4(Q(i)) for the explicit invertible matrices "
                      "P = H^{-1} F and Q = F^{-1} R H; therefore every "
                      "left-right invariant of W or W^perp (dimension, "
                      "maxrank, minrank, determinant factor pattern) "
                      "coincides for C4_triv and F2_2_triv on this cut.",
        "single_cut_invariants_blind_on_c4_v4": cert["span_equality"],
        "t_alt_gl_equivalent_to_v4_slice_relation_ok": alt_ok,
        "implication": "A separator for C4_triv vs F2_2_triv must use "
                       "multi-cut / full 4-party information (the epsilon "
                       "contraction I in C07 is such an invariant).",
    }


# ---------------------------------------------------------------------------
# C07 epsilon contraction invariant
# ---------------------------------------------------------------------------

def check_epsilon_contraction_invariant():
    recs = C.all_tensors()
    names = ["C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt", "K4",
             "OA_plus", "OA_minus", "m0", "m1",
             "<1>_4", "<2>_4", "<3>_4", "<4>_4"]
    values = {}
    for n in names:
        t = recs[n]
        values[n] = {"I": sf(C.contraction_I(t)),
                     "dims": list(t["dims"]),
                     "support_size": len(t["supp"])}

    # GL covariance certificates: chi = 4 map on three tensors
    A_diag2 = [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    A_shear = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    maps = {0: A_diag2, 1: A_shear, 2: A_diag2, 3: A_shear}
    cov = {}
    for n in ["F2_2_triv", "OA_minus", "K4"]:
        t = recs[n]
        i0 = C.contraction_I(t)
        t2 = C.apply_local_maps(t, maps)
        i1 = C.contraction_I(t2)
        cov[n] = {"I_before": sf(i0), "I_after": sf(i1), "chi": 4,
                  "ok": (i1 == 4 * i0)}

    # T_alt sign-map covariance / equivalence to V4_triv
    D = C.mat_eye(4)
    D[3][3] = -1
    i_talt = C.contraction_I(recs["T_alt"])
    i_v4 = C.contraction_I(recs["F2_2_triv"])
    sign_cov = {"I_T_alt": sf(i_talt), "I_V4": sf(i_v4),
                "chi": -1, "ok": (i_talt == -i_v4)}

    # normalization values <r>_4
    norm_vals = {r: sf(C.contraction_I(recs["<%d>_4" % r]))
                 for r in (1, 2, 3, 4)}
    norm_fails = any(C.contraction_I(recs["<%d>_4" % r]) != r
                     for r in (1, 2, 3, 4))

    # d = 5 naive 4-form non-invariance witness
    T5 = {"dims": (5, 5, 5, 5),
          "supp": {(i, i, i, i): C.ONE for i in range(4)},
          "kind": "aux", "name": "T5"}
    E5 = C.eps4_general(5)
    i5_0 = C.contraction_I(T5, eps=E5)
    A0x = [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0],
           [0, 0, 0, 1, 0], [1, 0, 0, 0, 1]]
    A1x = [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0],
           [0, 0, 0, 1, 0], [0, 1, 0, 0, 1]]
    T5b = C.apply_local_maps(T5, {0: A0x, 1: A1x})
    i5_1 = C.contraction_I(T5b, eps=E5)
    detA0 = C.det_q(A0x)
    detA1 = C.det_q(A1x)

    return {
        "values": values,
        "new_separation_C4_vs_F2_2_triv": {
            "I_C4_triv": values["C4_triv"]["I"],
            "I_F2_2_triv": values["F2_2_triv"]["I"],
            "separated": C.contraction_I(recs["C4_triv"]) == 0 and
                         C.contraction_I(recs["F2_2_triv"]) != 0,
            "reason": "I is a nonzero-character relative GL^4 invariant; its "
                      "zero locus is GL invariant. I(C4_triv)=0 because the "
                      "cyclic group C4 has no complete mapping (ordered 4-tuple "
                      "with a, b, a+b all distinct is impossible); "
                      "I(F2_2_triv)=192 != 0.",
        },
        "covariance_certificates": cov,
        "all_covariance_ok": all(v["ok"] for v in cov.values()),
        "t_alt_sign_covariance": sign_cov,
        "normalization": {
            "values_<r>_4": norm_vals,
            "required_phi_<r>_4": {"1": 1, "2": 2, "3": 3, "4": 4},
            "fails_normalization": norm_fails},
        "format_obstruction_d5": {
            "I_before": sf(i5_0), "I_after": sf(i5_1),
            "detA0": sf(detA0), "detA1": sf(detA1),
            "det_product": sf(detA0 * detA1),
            "invariant": (i5_1 == detA0 * detA1 * i5_0),
            "reason": "Lambda^4(C^d) is 1-dimensional only for d=4, so the "
                      "degree-4 epsilon contraction is a relative GL^4 "
                      "invariant only for format 4^4; for d=5 the same "
                      "contraction changes 24 -> 0 under det-1 local maps.",
        },
    }


# ---------------------------------------------------------------------------
# C08 candidate axiom audit
# ---------------------------------------------------------------------------

def _space_report(t, scheme):
    row, col, fixed = scheme
    W, nr, nc = C.slice_space(t, row, col, fixed)
    if len(W) == nr * nc:
        D = []
    else:
        D = C.dual_basis(W, nr, nc)
    md = C.maxrank_exact(D, nr, nc,
                         use_det_zero=(len(D) <= 6 and nr == nc))
    return {"dim_W": len(W), "dim_W_perp": len(D),
            "maxrank_W_perp": md["rank"], "exact": md["exact"],
            "upper": md["upper"], "certificate": md["certificate"],
            "coeff": md["coeff"]}


def check_candidate_axiom_audit():
    recs = C.all_tensors()
    aux = C.aux_tensors()
    # --- maxrank(W^perp) ---
    oa = _space_report(recs["OA_plus"], (0, 1, (2, 3)))
    sabs = _space_report(aux["S_abs"], (0, 1, (2, 3)))
    unit_rows = {}
    for r in (1, 2, 3, 4):
        rep = _space_report(recs["<%d>_4" % r], (0, 1, (2, 3)))
        unit_rows["<%d>_4" % r] = {
            "dim_W_perp": rep["dim_W_perp"],
            "maxrank_W_perp": rep["maxrank_W_perp"],
            "exact": rep["exact"]}
    # multiplicativity witness W_row, W_col, tensor product
    wr = _space_report(aux["W_row"], (0, 1, (2,)))
    wc = _space_report(aux["W_col"], (0, 1, (2,)))
    # tensor product W_row x W_col
    supp = {}
    for k1, v1 in aux["W_row"]["supp"].items():
        for k2, v2 in aux["W_col"]["supp"].items():
            idx = tuple(2 * k1[i] + k2[i] for i in range(3))
            supp[idx] = supp.get(idx, C.ZERO) + v1 * v2
    Wprod_t = {"dims": (4, 4, 4), "supp": {k: v for k, v in supp.items()
                                           if v != 0}, "kind": "aux"}
    prod = _space_report(Wprod_t, (0, 1, (2,)))
    # direct sum witness
    supp = {}
    for k1, v1 in aux["W_row"]["supp"].items():
        supp[k1] = supp.get(k1, C.ZERO) + v1
    for k2, v2 in aux["W_col"]["supp"].items():
        idx = tuple(2 + k2[i] for i in range(3))
        supp[idx] = supp.get(idx, C.ZERO) + v2
    Wsum_t = {"dims": (4, 4, 4), "supp": {k: v for k, v in supp.items()
                                          if v != 0}, "kind": "aux"}
    summ = _space_report(Wsum_t, (0, 1, (2,)))

    # --- minrank(W^perp) ---
    # normalization: <r>_4 dual contains E01 (or basis vector rank1)
    min_norm = {}
    for r in (1, 2, 3, 4):
        t = recs["<%d>_4" % r]
        W, nr, nc = C.slice_space(t, 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        ws = C.minrank_small_witness(D, nr, nc)
        # E01 explicit: check membership via orthogonality
        E01 = [C.ZERO] * 16
        E01[0 * 4 + 1] = C.ONE
        orth = all(sum(w[i] * E01[i] for i in range(16)) == 0 for w in W)
        min_norm["<%d>_4" % r] = {"witness_rank": 1 if orth else ws["witness_rank"],
                                  "rank1_explicit_E01_in_dual": orth,
                                  "exact_one": orth or ws["exact_one"]}
    # additivity witness: direct sum dual minrank 1 vs 1+1
    Wsum_W, nr, nc = C.slice_space(Wsum_t, 0, 1, (2,))
    Dsum = C.dual_basis(Wsum_W, nr, nc)
    ws_sum = C.minrank_small_witness(Dsum, nr, nc)
    # multiplicativity witness: T_aniso dual minrank 2, product minrank 2
    ta = aux["T_aniso"]
    Wta, nr2, nc2 = C.slice_space(ta, 0, 1, (2,))
    Dta = C.dual_basis(Wta, nr2, nc2)
    ws_ta = C.minrank_small_witness(Dta, nr2, nc2)
    # dual of T_aniso is span{I, J} with J=[[0,-1],[1,0]]: every nonzero
    # rational combination has det a^2+b^2 != 0 -> minrank 2 exact
    supp = {}
    for k1, v1 in ta["supp"].items():
        for k2, v2 in ta["supp"].items():
            idx = tuple(2 * k1[i] + k2[i] for i in range(3))
            supp[idx] = supp.get(idx, C.ZERO) + v1 * v2
    tap_T = {"dims": (4, 4, 4), "supp": {k: v for k, v in supp.items()
                                         if v != 0}, "kind": "aux"}
    Wtap, nr4, nc4 = C.slice_space(tap_T, 0, 1, (2,))
    Dtap = C.dual_basis(Wtap, nr4, nc4)
    # explicit rank-2 element: I_2 tensor E_00 (as a 4x4 matrix)
    M4 = C.mat_zeros(4, 4)
    M4[0][0] = C.ONE
    M4[1][1] = C.ONE
    vecM4 = C.mat_to_vec(M4, 4, 4)
    M4_in_dual = all(sum(w[i] * vecM4[i] for i in range(len(vecM4))) == 0
                     for w in Wtap)
    rank_M4 = C.mat_rank_q(M4)

    return {
        "dim_W_perp": {
            "gl_invariant": True,
            "monotone": False,
            "monotonicity_witness": {"T": "OA_plus", "dim_W_perp": oa["dim_W_perp"],
                                     "restriction": "S_abs=|0000>",
                                     "value_after": sabs["dim_W_perp"]},
            "normalization_values": {k: v["dim_W_perp"]
                                     for k, v in unit_rows.items()},
            "normalization_fails": any(
                unit_rows["<%d>_4" % r]["dim_W_perp"] != r
                for r in (1, 2, 3, 4)),
            "multiplicative": False,
            "multiplicativity_witness": {
                "W_row": wr["dim_W_perp"], "W_col": wc["dim_W_perp"],
                "product": prod["dim_W_perp"],
                "fails": prod["dim_W_perp"] !=
                wr["dim_W_perp"] * wc["dim_W_perp"]},
            "additive": False,
            "additivity_witness": {
                "W_row": wr["dim_W_perp"], "W_col": wc["dim_W_perp"],
                "direct_sum": summ["dim_W_perp"],
                "fails": summ["dim_W_perp"] !=
                wr["dim_W_perp"] + wc["dim_W_perp"]},
        },
        "maxrank_W_perp": {
            "gl_invariant": True,
            "monotone": False,
            "monotonicity_witness": {
                "T": "OA_plus", "value": oa["maxrank_W_perp"],
                "restriction": "S_abs=(E00 x E00 x I x I) OA_plus = |0000>",
                "value_after": sabs["maxrank_W_perp"],
                "starts_upper": [oa["upper"], sabs["upper"]],
                "strict_increase": sabs["maxrank_W_perp"] >
                                   oa["maxrank_W_perp"]},
            "normalization_values": {k: v["maxrank_W_perp"]
                                     for k, v in unit_rows.items()},
            "normalization_fails": any(
                unit_rows["<%d>_4" % r]["maxrank_W_perp"] != r
                for r in (1, 2, 3, 4)),
            "multiplicative": False,
            "multiplicativity_witness": {
                "W_row": wr["maxrank_W_perp"], "W_col": wc["maxrank_W_perp"],
                "product": prod["maxrank_W_perp"],
                "fails": prod["maxrank_W_perp"] !=
                wr["maxrank_W_perp"] * wc["maxrank_W_perp"]},
            "additive": False,
            "additivity_witness": {
                "W_row": wr["maxrank_W_perp"], "W_col": wc["maxrank_W_perp"],
                "direct_sum": summ["maxrank_W_perp"],
                "fails": summ["maxrank_W_perp"] !=
                wr["maxrank_W_perp"] + wc["maxrank_W_perp"]},
        },
        "minrank_W_perp": {
            "gl_invariant": True,
            "monotone": "not_refuted_no_witness_found",
            "normalization_values": {k: v["witness_rank"]
                                     for k, v in min_norm.items()},
            "normalization_fails": any(
                min_norm["<%d>_4" % r]["witness_rank"] != r
                for r in (1, 2, 3, 4)),
            "multiplicative": False,
            "multiplicativity_witness": {
                "T_aniso_dual_minrank": 2,
                "T_aniso_dual_witness": ws_ta["witness_rank"],
                "product_dual_witness_rank": rank_M4,
                "I2_tensor_E00_in_product_dual": M4_in_dual,
                "proof_no_rank1": "a rank-1 matrix u v^T is in "
                                  "(W1 (x) W1)^perp iff u1 v1^T in W1^perp "
                                  "or u2 v2^T in W1^perp; minrank(W1^perp)=2 "
                                  "for W1=span{diag(1,-1),swap}",
                "fails": 2 * 2 != rank_M4},
            "additive": False,
            "additivity_witness": {
                "W_row": wr["maxrank_W_perp"],
                "direct_sum_witness_rank": ws_sum["witness_rank"],
                "fails": ws_sum["witness_rank"] != 2},
        },
        "epsilon_I": {
            "gl_relative_invariant": True,
            "normalized_spectral_point": False,
            "normalization_fails": True,
            "defined_under_tensor_product": False,
            "defined_under_direct_sum": False,
            "reason": "format-specific degree-4 relative GL^4 invariant "
                      "(only format 4^4); tensor products / direct sums "
                      "leave the format, and normalization <r>_4 fails.",
        },
        "determinant_factor_pattern_invariants": {
            "numeric_spectral_point": False,
            "role": "GL-orbit invariants used only for non-GL / single-copy "
                    "restriction-incomparable separations; not claimed as "
                    "additive/multiplicative numeric functionals.",
        },
    }


# ---------------------------------------------------------------------------
# C09 separations and rigidity
# ---------------------------------------------------------------------------

def check_separations_and_rigidity():
    recs = C.all_tensors()
    I = {n: C.contraction_I(recs[n]) for n in recs
         if tuple(recs[n]["dims"]) == (4, 4, 4, 4) and
         len(recs[n]["supp"]) <= 16}

    # dual determinant pattern for m0/m1 (recompute exact certificate)
    md = {}
    for name in ("m0", "m1"):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        p = C.det_poly_maybe_zero(D, nr, nc)
        md[name] = C.m0_dual_det_certificate(p, len(D)) if name == "m0" \
            else C.m1_dual_det_certificate(p, len(D))

    # T_sk/S_prime maxrank W across all three slicings
    tsk_maxW = {}
    for name in ("T_sk", "S_prime"):
        vals = []
        for sc in SCHEMES_3:
            W, nr, nc = C.slice_space(recs[name], *sc)
            mw = C.maxrank_exact(W, nr, nc)
            vals.append(mw["rank"])
        tsk_maxW[name] = vals

    # slice det pattern F2_2_pauli square vs trivial linear
    def slice_det_square(name):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        p = C.det_poly_maybe_zero(W, nr, nc)
        return C.poly_is_square_over_C(p, 4)[0], C.frobenius_slice_det_check(
            recs[name])

    p_pauli_sq, _ = slice_det_square("F2_2_pauli")
    _, frob_c4 = slice_det_square("C4_triv")
    _, frob_v4 = slice_det_square("F2_2_triv")
    triv_sqfree = (frob_c4["squarefree_over_C"] and
                   frob_v4["squarefree_over_C"])
    pauli_sep = p_pauli_sq and triv_sqfree

    pairs = [
        {"pair": ["C4_triv", "F2_2_triv"],
         "invariant": "epsilon_contraction_I_zero_locus",
         "values": [sf(I["C4_triv"]), sf(I["F2_2_triv"])],
         "separated": I["C4_triv"] != I["F2_2_triv"],
         "profile_matched": True, "concise_both": True,
         "source": "new in this lane"},
        {"pair": ["C4_triv", "T_alt"],
         "invariant": "epsilon_contraction_I_zero_locus",
         "values": [sf(I["C4_triv"]), sf(I["T_alt"])],
         "separated": I["C4_triv"] != I["T_alt"],
         "profile_matched": True, "concise_both": True,
         "source": "new in this lane (T_alt GL-equivalent to F2_2_triv)"},
        {"pair": ["F2_2_triv", "F2_2_pauli"],
         "invariant": "slice_det_factor_pattern",
         "values": ["linear^4 squarefree", "irreducible_quadratic^2"],
         "separated": pauli_sep,
         "profile_matched": True, "concise_both": True,
         "source": "independently reproduced (Frobenius vs block square)"},
        {"pair": ["C4_triv", "F2_2_pauli"],
         "invariant": "slice_det_factor_pattern",
         "values": ["linear^4 squarefree", "irreducible_quadratic^2"],
         "separated": pauli_sep,
         "profile_matched": True, "concise_both": True,
         "source": "independently reproduced"},
        {"pair": ["T_alt", "F2_2_pauli"],
         "invariant": "slice_det_factor_pattern",
         "values": ["linear^4 squarefree", "irreducible_quadratic^2"],
         "separated": pauli_sep,
         "profile_matched": True, "concise_both": True,
         "source": "independently reproduced"},
        {"pair": ["OA_plus", "OA_minus"],
         "invariant": "epsilon_contraction_I",
         "values": [sf(I["OA_plus"]), sf(I["OA_minus"])],
         "separated": I["OA_plus"] != I["OA_minus"],
         "profile_matched": True, "concise_both": True,
         "source": "independently reproduced (R18OA3 96 vs 48)"},
        {"pair": ["m0", "m1"],
         "invariant": "dual_det_factor_pattern_cut_01_23",
         "values": ["square_over_C (multiplicities 2,2)",
                    "squarefree {2,2} irreducible quadratics"],
         "separated": (md["m0"]["square_over_C"] and
                       not md["m1"]["square_over_C"] and
                       md["m1"]["squarefree_over_C"]),
         "profile_matched": True, "concise_both": True,
         "source": "new invariant/cut in this lane; also reproduces "
                   "maxrank(W^perp) 3 vs 2 on cut 03|12"},
        {"pair": ["T_sk", "S_prime"],
         "invariant": "maxrank_W_all_slicings (+ slice det zero vs nonzero)",
         "values": [tsk_maxW["T_sk"], tsk_maxW["S_prime"]],
         "separated": tsk_maxW["T_sk"][0] != tsk_maxW["S_prime"][0],
         "profile_matched": True, "concise_both": True,
         "source": "independently reproduced (R18OPMAT); dual invariants "
                   "computed here are blind (dual maxrank 3=3, both dual "
                   "cubics irreducible)"},
    ]
    for p in pairs:
        p["non_GL"] = p["separated"] and p["profile_matched"]
        p["single_copy_restriction_incomparable_both_directions"] = \
            p["non_GL"] and p["concise_both"]
    return {
        "singleton_rigidity_lemma": {
            "statement": "If same-format S,T have singleton flattening ranks "
                         "equal to local dimension d and S=(A_0 x ... x "
                         "A_{k-1})T, then every A_i is invertible",
            "proof": "view the i-flattening of T as d x D full row rank "
                     "with right inverse R; M_S = A_i M_T C gives d = "
                     "rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d",
            "status": "proved (standard; re-proved in notes.md)",
        },
        "separations": pairs,
        "all_listed_separations_non_GL_and_incomparable": all(
            p["single_copy_restriction_incomparable_both_directions"]
            for p in pairs),
        "unseparated_pairs_by_this_lane": [
            {"pair": ["D4_triv", "Q8_triv"],
             "status": "open/negative",
             "reason": "equal profiles, dim W^perp 56, maxrank(W^perp)=8, "
                       "minrank=1; dual determinant degree 8 in 56 variables "
                       "not expanded; no separator claimed"},
            {"pair": ["F2_3_triv", "F2_3_k1"],
             "status": "open/negative", "reason": "dual maxrank 8=8"},
            {"pair": ["F2_4_triv", "F2_4_k1", "F2_4_k2"],
             "status": "open/negative", "reason": "dual maxrank 16 all"},
            {"pair": ["Z3_2_triv", "(Z3^2 nondeg omitted)"],
             "status": "open",
             "reason": "nondeg Z3^2 cocycle needs Q(zeta_3), outside the "
                       "declared Q/Q(i) arithmetic contract"},
        ],
        "negative_T_sk_S_prime_dual": {
            "dual_maxrank_both": 3,
            "dual_minrank_both": 1,
            "dual_det_both_irreducible_cubic": True,
            "note": "dual slice-space invariants do not separate "
                    "T_sk/S_prime; the known maxrank(W) 2 vs 3 and slice det "
                    "zero vs nonzero remain the separators",
        },
        "negative_group_order4_dual_det": (
            "all four order-4 records have dual determinant of 72 monomials "
            "and are not squares over C; the single-cut dual space is blind "
            "(C4 vs F2_2_triv even left-right equivalent over Q(i))"),
    }


# ---------------------------------------------------------------------------
# C10 no-go and open ledger
# ---------------------------------------------------------------------------

def check_no_go_and_open_ledger():
    return {
        "no_gos": [
            {"id": "N1",
             "statement": "No single-cut slice-space or dual-space left-right "
                          "invariant separates C4_triv from F2_2_triv",
             "status": "proved",
             "evidence": "explicit Q(i) left-right equivalence of W spaces "
                         "(C06); all left-right invariants of W and W^perp "
                         "coincide"},
            {"id": "N2",
             "statement": "maxrank(W^perp) is not restriction-monotone, not "
                          "normalized, not multiplicative and not additive",
             "status": "refuted",
             "evidence": "OA_plus 0 -> S_abs 4; <r>_4 values 4 vs r; "
                         "W_row x W_col 1*1 -> 4; W_row (+) W_col 1+1 -> 4"},
            {"id": "N3",
             "statement": "dim W^perp is not restriction-monotone, normalized, "
                          "multiplicative or additive",
             "status": "refuted",
             "evidence": "0 -> 15; 16-r vs r; 2*2 -> 12; 2+2 -> 12"},
            {"id": "N4",
             "statement": "minrank(W^perp) fails normalization, "
                          "multiplicativity and additivity; monotonicity "
                          "not refuted here",
             "status": "refuted (partial)",
             "evidence": "<r>_4 values 1 vs r; T_aniso x T_aniso 2*2 -> 2 "
                         "(no rank-1 element proof); direct sum 1 vs 2"},
            {"id": "N5",
             "statement": "epsilon contraction I is not a universal spectral "
                          "point: format-specific (4^4), fails normalization, "
                          "not defined under tensor product/direct sum",
             "status": "refuted as spectral point",
             "evidence": "<r>_4 values 0,0,0,24 vs r; d=5 non-invariance "
                         "24 -> 0 under det-1 maps"},
            {"id": "N6",
             "statement": "dual determinant factor pattern does not separate "
                          "T_sk/S_prime and is blind on order-4 group dual "
                          "spaces; it does separate m0/m1 on cut 01|23",
             "status": "proved/negative",
             "evidence": "both dual cubics irreducible over C; all order-4 "
                         "dual quartics not squares; m0 square vs m1 "
                         "squarefree"},
            {"id": "N7",
             "statement": "no new universal spectral point, no new "
                          "additive/multiplicative normalized scalar invariant "
                          "is constructed",
             "status": "negative",
             "evidence": "all tested candidates fail at least one CVZ axiom "
                         "or are GL-orbit invariants only"},
        ],
        "open_problems": [
            "OPEN-1 exact dual determinant factor pattern / left-right "
            "invariant for d >= 8 (degree 8 in 56 variables, degree 16 in "
            "240 variables) and separation of D4_triv vs Q8_triv, "
            "Z2Z4_nontriv vs D4_nontriv, A4_nontriv vs Z2Z6_nontriv.",
            "OPEN-2 exact minrank(W^perp) for m0/m1 on cuts 02|13 and "
            "03|12 (only rank-2 witness recorded there) and general m0/m1 "
            "dual minrank outside cut 01|23.",
            "OPEN-3 restriction monotonicity status of minrank(W^perp): no "
            "strict increase witness found; not asserted monotone.",
            "OPEN-4 standard asymptotic restriction (n+o(n) copies) between "
            "any matched-profile pair remains open in both directions "
            "(consistent with committed sibling ledgers).",
            "OPEN-5 nondeg Z3^2 cocycle (field Q(zeta_3)) excluded by the "
            "declared Q/Q(i) arithmetic contract; its dual/determinant "
            "invariants are not computed here.",
            "OPEN-6 exact Q~ of the matched 4-party tensors and any universal "
            "spectral-point separator; nothing in this lane bears on "
            "omega > 2.",
            "OPEN-7 multiplicativity failure witness for minrank(W^perp) "
            "uses an infinite-field rank-1 non-membership argument; exact "
            "minrank of T_aniso^{x 2} = 2 relies on the stated algebraic "
            "argument in notes.md.",
        ],
        "residual_risks": [
            "Finite exact certificates cover declared records only.",
            "maxrank/minrank certificates use deterministic finite coefficient "
            "probes plus structural upper bounds, never exhaustive grids; "
            "every exact value has a stated upper certificate.",
            "Determinant factor pattern over C is certified via exact "
            "square/quadratic-rank/cubic linearity criteria; full multivariate "
            "factorisation is not implemented and not claimed.",
            "Frobenius group-determinant theorem, CVZ axioms and Derksen-Makam "
            "definitions are cited/read from primary sources and committed "
            "text; only small consequences are recomputed.",
            "m0/m1 dual minrank = 2 on cut 01|23 is proved by a basis case "
            "analysis recorded in notes.md plus an explicit rank-2 witness; "
            "no automated Groebner certificate is claimed.",
            "No priority or novelty over cited authors and committed sibling "
            "lanes is claimed; absence of a literature hit for the C4/V4 "
            "epsilon separation is not a proof of novelty.",
        ],
    }


CHECKS = [
    ("C01", "sources_and_status", check_sources_and_status),
    ("C02", "definitions_and_caps", check_definitions_and_caps),
    ("C03", "matched_profile_reconstruction",
     check_matched_profile_reconstruction),
    ("C04", "dual_slice_invariant_table", check_dual_slice_invariant_table),
    ("C05", "dual_determinant_factor_patterns",
     check_dual_determinant_factor_patterns),
    ("C06", "c4_v4_left_right_equivalence_nogo",
     check_c4_v4_left_right_equivalence_nogo),
    ("C07", "epsilon_contraction_invariant",
     check_epsilon_contraction_invariant),
    ("C08", "candidate_axiom_audit", check_candidate_axiom_audit),
    ("C09", "separations_and_rigidity", check_separations_and_rigidity),
    ("C10", "no_go_and_open_ledger", check_no_go_and_open_ledger),
]
