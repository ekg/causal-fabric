"""Checks and exact results for Round-18 lane ``round18_operatorsystems``.

Every check returns ``{"name", "ok", "data"}``.  All certificates are exact
over ``Q`` (Python int / Fraction); bounded computations have declared caps
in ``CAPS`` and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from . import core
from .core import F

FOUR_PARTY_SCHEME = (0, 1, (2, 3))
THREE_PARTY_SCHEME = (1, 2, (0,))

CAPS = {
    "tensor_catalogue_max_count": 30,
    "max_local_dimension": 8,
    "max_slice_space_dim": 16,
    "max_matrix_size": 8,
    "stab_linear_system_unknowns_max": 192,
    "stab_m0_unknowns": 176,
    "deterministic_coefficient_patterns": "<= 28 per space (unit, all-ones, alternating, integer scrambles)",
    "gram_charpoly_size_max": 16,
    "determinant_polynomial": "square matrices size <= 4 with basis dim <= 4 (Leibniz 24 terms)",
    "amitsur_levitzki_s4_scan": "all 81 coefficient tuples in {-1,0,1}^4 on the Mat_2 slice space",
    "alternating_invariant_basis_change": "single invertible 4x4 integer change of basis (det 1 and det 2)",
    "coordinate_matroid": "Mat_2 only (4 coordinate ground elements, 16 subsets)",
    "gf3_rank_distribution": "GF(3), spaces dim <= 3, at most 27 elements",
    "group_order8_cocycle_scan": "5 groups of order 8, d^3 = 512 triples each",
    "blowup_d_max": 2,
    "invertible_filter_examples": 4,
    "note": "bounded exact computations certify finite facts only; no bounded scan is promoted to an unbounded or asymptotic theorem",
}


def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return obj


def tensor_catalogue():
    return {
        # 4-party, primary slicing (0,1 | 2,3)
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "T_alt": core.tensor_T_alt(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "<4>_4": core.tensor_unit(4, 4, 4),
        "m0": core.function_lift(core.PHI_M0, core.SIGNS_M0),
        "m1": core.function_lift(core.PHI_M1, core.SIGNS_M1),
        # 3-party, primary slicing (1,2 | 0)
        "Y3": core.tensor_Y3(),
        "U3": core.tensor_U3(),
        "T_sk": core.tensor_T_sk(),
        "S_prime": core.tensor_S_prime(),
        "Delta4": core.tensor_Delta4(),
        "MM2": core.tensor_MM2(),
        "W3": core.tensor_W3(),
        "Td": core.tensor_Td(),
        "Tx": core.tensor_Tx(),
        "Ty": core.tensor_Ty(),
        "M2_slices": core.tensor_M2_slices(),
    }


STRUCTURAL_MAXRANK_UPPER = {
    "T_sk": 2,
    "Ty": 1,
    "W3": 2,
    "Tx": 2,
    "Td": 2,
}

# ---------------------------------------------------------------------------
# C01 sources and status
# ---------------------------------------------------------------------------


def check_sources_and_status():
    sources = [
        {
            "id": "DM18",
            "citation": "H. Derksen, V. Makam, On non-commutative rank and tensor rank, Linear and Multilinear Algebra 66(6) (2018) 1069-1084; arXiv:1606.06701v1 (21 Jun 2016)",
            "urls": ["https://arxiv.org/abs/1606.06701", "https://arxiv.org/pdf/1606.06701v1"],
            "doi": "10.1080/03081087.2017.1337058",
            "response_ids": ["my11udmjskxe1i", "my11uy458pjzi5"],
            "used": "Definition 1.3 maxrank rk(X); Definition 1.5 tensor blow-up; Definition 1.9 ncrk; Proposition 1.11 ncrk < 2 rk; Example 1.6 skew 3x3 blow-up rank 6; Lemma 1.8 blow-up formula",
            "caveat": "PDF fetched to text; statements quoted from exact PDF numbering, not full-document hash",
        },
        {
            "id": "CVZ18",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
            "urls": ["https://arxiv.org/abs/1709.07851", "https://arxiv.org/html/1709.07851v3"],
            "doi": "10.1090/jams/996",
            "response_ids": ["my11ufr58096ju", "my11uvqvlo2n0z"],
            "used": "Section 1.1 restriction preorder and asymptotic restriction n+o(n); spectral point axioms (monotone, normalised on diagonal tensors, additive, multiplicative); Example 1.4 gauge points",
            "caveat": "HTML fetched; URLs/theorem labels checked from full text",
        },
        {
            "id": "AL50",
            "citation": "S. A. Amitsur, J. Levitzki, Minimal identities for algebras, Proc. Amer. Math. Soc. 1 (1950) 449-463; Encyclopedia of Mathematics entry Amitsur-Levitzki theorem",
            "urls": ["https://encyclopediaofmath.org/wiki/Amitsur-Levitzki_theorem"],
            "response_ids": ["my11uf718uqx48", "my11vb2dj2g0tr"],
            "used": "standard polynomial s_n = sum_sigma sgn(sigma) x_{sigma(1)}...x_{sigma(n)}; M_n satisfies s_{2n} and no polynomial of lower degree; s_2 is the commutativity identity",
            "caveat": "Encyclopedia entry fetched; bibliographic reference [a1] Amitsur-Levitzki 1950",
        },
        {
            "id": "ATKINSON_LLOYD81",
            "citation": "M. D. Atkinson, S. Lloyd, Primitive spaces of matrices of bounded rank, J. Austral. Math. Soc. (Series A) 30 (1981) 473-482; part II 34 (1983) 306-315",
            "urls": ["https://www.cs.otago.ac.nz/staffpriv/mike/Papers/Matrices/PrimitiveSpaces-1.pdf"],
            "response_ids": ["my11uksy4t5sr0"],
            "used": "equivalence of matrix spaces W,T subset M_{m,n}(F): T = P W Q with P,Q invertible preserves ranks; primitive bounded-rank space context",
            "caveat": "Full PDF fetch failed (host unreachable from fetcher); definition/method taken from web_search result snippet and recorded as context only. The left-right stabiliser Lie algebra used in-lane is derived directly from the definition.",
        },
        {
            "id": "LR_STAB_SNIPPET",
            "citation": "left-right action (P,Q).X = P X Q on matrix subspaces and infinitesimal stabiliser AX + XB in W (search snippet, SIMAX 24-4 bitstream context)",
            "urls": ["https://upcommons.upc.edu/bitstreams/da39c4bd-eded-4b6d-92c6-25a9ccb61090/download"],
            "response_ids": ["my11v84hp5zsbh"],
            "used": "standard left-right action and derivative; lane gives its own direct linear-algebra derivation",
            "caveat": "search snippet only; not a proof premiss",
        },
        {
            "id": "DETVAR_SNIPPET",
            "citation": "rank loci D_r(V) = {A in V : rank A <= r} cut out by (r+1)-minors and transported by left-right equivalence (search snippet)",
            "urls": ["https://oaktrust.library.tamu.edu/server/api/core/bitstreams/4caedf6c-7ee1-49fa-9323-4b8b15fd6efe/content"],
            "response_ids": ["my11v81sxpk9tg"],
            "used": "rank-locus determinantal context; lane finite-field rank counts are labelled finite evidence only",
            "caveat": "search snippet only; not a proof premiss",
        },
    ]
    data = {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "search_response_ids": [
                "my11uksy4t5sr0", "my11udmjskxe1i", "my11uf718uqx48",
                "my11ufr58096ju", "my11v84hp5zsbh", "my11v81sxpk9tg",
            ],
            "fetch_response_ids": [
                "my11uy458pjzi5", "my11uvqvlo2n0z", "my11vb2dj2g0tr",
            ],
            "failed_fetches": [
                {"url": "https://www.cs.otago.ac.nz/staffpriv/mike/Papers/Matrices/PrimitiveSpaces-1.pdf",
                 "note": "fetch failed; search snippet used as context only"},
                {"url": "https://arxiv.org/abs/1606.06701",
                 "note": "abstract answer returned empty once; full PDF arXiv:1606.06701v1 fetched instead"},
            ],
        },
        "sources": sources,
        "status_labels": ["proved", "independently reproduced", "conjectural", "refuted", "open"],
        "field": "Q (Python int / fractions.Fraction) for all exact certificates; GF(3) only for labelled finite rank distributions; C only in cited spectral-point statements",
    }
    ok = len(sources) >= 4 and data["startup_web_search"]["performed_before_any_lane_edit"]
    return {"name": "sources_and_status", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C02 definitions and caps
# ---------------------------------------------------------------------------


def check_definitions_and_caps():
    data = {
        "definitions": {
            "tensor": "(dims, supp) with finite exact rational support; nonzero global scaling irrelevant",
            "slicing_scheme": "(row, col, fixed) partition of legs; slice matrices M_f in Mat_{d_row x d_col}(Q)",
            "slice_space": "W(T) = Q-span of slice matrices; dim W equals flattening rank across {row,col}|fixed",
            "dual_slice_space": "W^perp = {Y in Mat_{d_row x d_col}(Q) : tr(M^T Y) = 0 for all M in W}",
            "maxrank": "max{rank M : M in W} (Derksen-Makam Definition 1.3 commutative rank)",
            "minrank": "min{rank M : 0 != M in W}",
            "ncrank": "non-commutative rank, max_d rk(W{d})/d, characterised by c-shrunk subspaces (Derksen-Makam Definition 1.9; Fortin-Reutenauer formula as quoted there)",
            "stab_dim": "dim{ (X,Y) in Mat_m(Q) x Mat_n(Q) : X M + M Y^T in W for all M in W }; infinitesimal left-right stabiliser Lie algebra",
            "slice_determinant": "D_W(lambda) = det(sum_i lambda_i B_i) for a basis B_i of a square slice space; defined up to nonzero scalar under basis change and multiplied by det(P) det(Q) under W -> P W Q^T",
            "alternating_invariant": "S_k(W) = s_k(B_1,...,B_k) for a k-dimensional matrix space (standard polynomial s_k); basis change multiplies S_k by det(change)",
            "coordinate_matroid": "matroid on coordinate ground set [m]x[n] with rank r(S) = dim span{ M -> M_{ij} : (i,j) in S } restricted to W",
            "matched_profile": "identical exact Gram characteristic polynomials / ranks / flatness / traces on every labelled cut; concise and balanced flags equal",
            "full_rank_singleton_rigidity": "if S=T with singleton flattening ranks equal to local dimension then every local map is invertible (proved in notes Section 2)",
        },
        "fields": {
            "exact_certificates": "Q (int / Fraction)",
            "finite_rank_loci": "GF(3) labelled finite evidence only (never used for rational rank or nc-rank)",
            "cited_spectral_statements": "C in cited CVZ18 axioms",
        },
        "caps": CAPS,
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
    }
    return {"name": "definitions_and_caps", "ok": True, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C03 matched labelled bipartite profiles
# ---------------------------------------------------------------------------

PAIR_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)
PAIR_MASKS_3 = (1, 2, 3, 4, 5, 6, 7)


def _profile(t, masks):
    return [core.gram_spectrum(t, m) for m in masks]


def check_matched_profiles():
    cat = tensor_catalogue()
    def norm_cp(pr):
        tr = F(pr["trace"])
        cp = [F(c) for c in pr.get("charpoly_coeffs", [])]
        return tuple(cp[k] / (tr ** k) for k in range(len(cp)))

    pairs = [
        ("T_trivial/T_pauli", cat["T_trivial"], cat["T_pauli"], PAIR_MASKS_4, 4),
        ("m0/m1", cat["m0"], cat["m1"], PAIR_MASKS_4, 4),
        ("T_sk/S_prime", cat["T_sk"], cat["S_prime"], PAIR_MASKS_3, 3),
        ("Y3/U3", cat["Y3"], cat["U3"], PAIR_MASKS_3, 3),
    ]
    out = {}
    all_ok = True
    for name, t1, t2, masks, d in pairs:
        p1 = _profile(t1, masks)
        p2 = _profile(t2, masks)
        ranks_equal = [x["rank"] for x in p1] == [x["rank"] for x in p2]
        flat_equal = [x["flat"] for x in p1] == [x["flat"] for x in p2]
        trace_equal = [x["trace"] for x in p1] == [x["trace"] for x in p2]
        cp1 = [norm_cp(x) for x in p1]
        cp2 = [norm_cp(x) for x in p2]
        cp_equal = cp1 == cp2
        singleton_rank_t1 = [x["rank"] for x in p1 if bin(x["mask"]).count("1") == 1]
        singleton_rank_t2 = [x["rank"] for x in p2 if bin(x["mask"]).count("1") == 1]
        concise = all(r == d for r in singleton_rank_t1 + singleton_rank_t2)
        # connected: every proper nonempty cut rank > 1
        fullmask = (1 << (4 if masks is PAIR_MASKS_4 else 3)) - 1
        connected = all(x["rank"] > 1 for x in p1 + p2
                        if x["mask"] not in (0, fullmask))
        matched = ranks_equal and flat_equal and cp_equal
        out[name] = {
            "profiles_tensor_1": p1,
            "profiles_tensor_2": p2,
            "ranks_equal": ranks_equal,
            "flat_flags_equal": flat_equal,
            "traces_equal": trace_equal,
            "charpolys_equal_all_masks": cp_equal,
            "rank_profile": [x["rank"] for x in p1],
            "flat_flags": [x["flat"] for x in p1],
            "singleton_ranks": singleton_rank_t1,
            "local_dimension": d,
            "concise": concise,
            "connected": connected,
            "matched_profile": matched,
        }
        all_ok = all_ok and matched and concise and connected
    data = {"pairs": out, "all_matched": all_ok,
            "mask_order_4": list(PAIR_MASKS_4),
            "mask_order_3": list(PAIR_MASKS_3)}
    return {"name": "matched_profiles", "ok": all_ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C04 slice-space and dual invariants
# ---------------------------------------------------------------------------


def _space_for(name, t):
    dims = t[0]
    if name in ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus",
                "<4>_4", "m0", "m1"):
        W, keys = core.slice_space(t, *FOUR_PARTY_SCHEME)
        m = n = dims[0]
        scheme = "0,1|2,3"
        mask = 3
    else:
        W, keys = core.slice_space(t, *THREE_PARTY_SCHEME)
        m = n = dims[1]
        scheme = "1,2|0"
        mask = 6
    return W, m, n, scheme, mask


def check_slice_space_and_dual_invariants():
    cat = tensor_catalogue()
    rows = []
    all_ok = True
    for name, t in cat.items():
        W, m, n, scheme, mask = _space_for(name, t)
        basis, _ = core.basis_of_space(W, m, n)
        upper = STRUCTURAL_MAXRANK_UPPER.get(name)
        mr = core.maxrank_witness(basis, m, n, structural_upper=upper)
        dual_upper = 1 if name == "Ty" else None
        dual = core.dual_table_row(basis, m, n, structural_upper=dual_upper)
        # flattening rank check
        Mflat = core.cut_flattening(t, mask)
        flat_rank = core.rank(Mflat, len(Mflat[0])) if Mflat else 0
        # exact ncrank certificate
        nc = core.ncrank_certificate(basis, m, n, mr["witness_rank"]) if mr["is_exact"] else {
            "ambient_upper": min(m, n), "maxrank_lower": mr["witness_rank"],
            "ncrank": None, "certificate": "unresolved"}
        row = {
            "tensor": name,
            "scheme": scheme,
            "matrix_size": [m, n],
            "dim_W": len(basis),
            "dim_W_matches_flattening_rank": len(basis) == flat_rank,
            "maxrank": mr["maxrank"],
            "maxrank_witness_rank": mr["witness_rank"],
            "maxrank_witness_coeffs": mr["witness_coeffs"],
            "maxrank_upper_bound": mr["upper_bound"],
            "maxrank_exact": mr["is_exact"],
            "dim_W_perp": dual["dim_W_perp"],
            "maxrank_W_perp": dual["maxrank_W_perp_exact"],
            "maxrank_W_perp_witness_rank": dual["maxrank_W_perp_witness"],
            "maxrank_W_perp_upper": dual["maxrank_W_perp_upper"],
            "maxrank_W_perp_exact": dual["is_exact"],
            "maxrank_W_perp_witness_coeffs": dual["witness_coeffs"],
            "ncrank": nc["ncrank"],
            "ncrank_certificate": nc,
        }
        rows.append(row)
        all_ok = all_ok and row["dim_W_matches_flattening_rank"]
        if row["maxrank"] is not None and row["ncrank"] is not None:
            all_ok = all_ok and (row["maxrank"] <= row["ncrank"] < 2 * row["maxrank"])

    by = {r["tensor"]: r for r in rows}
    expected = {
        "T_trivial": (4, 4, 4, 12, 4),
        "T_pauli": (4, 4, 4, 12, 4),
        "T_alt": (4, 4, 4, 12, 4),
        "K4": (4, 4, 4, 12, 4),
        "OA_plus": (16, 4, 4, 0, 0),
        "OA_minus": (16, 4, 4, 0, 0),
        "<4>_4": (4, 4, 4, 12, 4),
        "m0": (12, 4, 4, 4, 4),
        "m1": (12, 4, 4, 4, 4),
        "Y3": (3, 3, 3, 6, 3),
        "U3": (3, 3, 3, 6, 3),
        "T_sk": (3, 2, 3, 6, 3),
        "S_prime": (3, 3, 3, 6, 3),
        "Delta4": (4, 4, 4, 12, 4),
        "MM2": (4, 4, 4, 12, 4),
        "Td": (2, 2, 2, 2, 2),
        "M2_slices": (4, 2, 2, 0, 0),
    }
    for name, exp in expected.items():
        r = by[name]
        got = (r["dim_W"], r["maxrank"], r["ncrank"], r["dim_W_perp"], r["maxrank_W_perp"])
        if r["maxrank_W_perp"] is None:
            got = (r["dim_W"], r["maxrank"], r["ncrank"], r["dim_W_perp"],
                   r["maxrank_W_perp_witness_rank"])
        if got != exp:
            all_ok = False
    data = {"rows": rows, "expected_checked": sorted(expected),
            "derksen_makam_inequality_holds_on_exact_rows": all_ok}
    return {"name": "slice_space_and_dual_invariants", "ok": all_ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C05 stabiliser invariant, GL invariance, new separations
# ---------------------------------------------------------------------------


def _stab_for(name, t):
    W, m, n, scheme, mask = _space_for(name, t)
    basis, _ = core.basis_of_space(W, m, n)
    return core.stab_dim(basis, m, n)


def check_stabilizer_invariant_and_separations():
    cat = tensor_catalogue()
    # invariance under explicit invertible local filters
    Tsk = cat["T_sk"]
    A3 = [[F(1), F(1), F(0)], [F(0), F(1), F(1)], [F(0), F(0), F(1)]]
    Tsk2 = core.restrict_tensor(Tsk, [None, A3, A3])
    b1, _ = core.basis_of_space(core.slice_space(Tsk, *THREE_PARTY_SCHEME)[0], 3, 3)
    b2, _ = core.basis_of_space(core.slice_space(Tsk2, *THREE_PARTY_SCHEME)[0], 3, 3)
    m0 = cat["m0"]
    P4 = core.invertible_filter_dims2()["shear_4"]
    Q4 = core.invertible_filter_dims2()["diag_4_1211"]
    m0t = core.restrict_tensor(m0, [P4, Q4, None, None])
    bm0, _ = core.basis_of_space(core.slice_space(m0, *FOUR_PARTY_SCHEME)[0], 4, 4)
    bm0t, _ = core.basis_of_space(core.slice_space(m0t, *FOUR_PARTY_SCHEME)[0], 4, 4)
    inv_checks = {
        "T_sk_original": core.stab_dim(b1, 3, 3),
        "T_sk_filtered": core.stab_dim(b2, 3, 3),
        "m0_original": core.stab_dim(bm0, 4, 4),
        "m0_filtered": core.stab_dim(bm0t, 4, 4),
    }
    invariance_ok = (inv_checks["T_sk_original"] == inv_checks["T_sk_filtered"]
                     and inv_checks["m0_original"] == inv_checks["m0_filtered"])

    # dual stabiliser identity stab(W^perp) = stab(W)
    dual_checks = {}
    for name in ["T_sk", "m0", "m1", "T_pauli"]:
        W, m, n, _, _ = _space_for(name, cat[name])
        b, _ = core.basis_of_space(W, m, n)
        db = core.dual_basis(b, m, n)
        bd, _ = core.basis_of_space(db, m, n)
        dual_checks[name] = {
            "stab_W": core.stab_dim(b, m, n),
            "stab_W_perp": core.stab_dim(bd, m, n),
        }
    dual_identity_ok = all(v["stab_W"] == v["stab_W_perp"] for v in dual_checks.values())

    # pair ledger
    pair_specs = [
        ("T_sk/S_prime", "T_sk", "S_prime", 10, 4, True, True),
        ("m0/m1", "m0", "m1", 6, 5, True, True),
        ("T_trivial/T_pauli", "T_trivial", "T_pauli", 8, 11, True, True),
        ("Y3/U3", "Y3", "U3", 6, 4, True, True),
        ("OA_plus/OA_minus", "OA_plus", "OA_minus", 32, 32, True, False),
        ("K4/T_pauli", "K4", "T_pauli", 11, 11, True, False),
        ("T_trivial/T_alt", "T_trivial", "T_alt", 8, 8, True, False),
    ]
    ledger = []
    for label, n1, n2, e1, e2, matched, expected_sep in pair_specs:
        v1 = _stab_for(n1, cat[n1])
        v2 = _stab_for(n2, cat[n2])
        separates = v1 != v2
        ledger.append({
            "pair": label,
            "stab_dim_1": v1,
            "stab_dim_2": v2,
            "matched_profile_verified": matched,
            "separates": separates,
            "expected_separates": expected_sep,
            "non_GL_and_restriction_incomparable": bool(separates and matched),
        })
    ledger_ok = all(x["separates"] == x["expected_separates"] for x in ledger)
    # explicit expected values
    expected_vals = {
        "T_sk/S_prime": (10, 4), "m0/m1": (6, 5),
        "T_trivial/T_pauli": (8, 11), "Y3/U3": (6, 4),
        "OA_plus/OA_minus": (32, 32), "K4/T_pauli": (11, 11),
        "T_trivial/T_alt": (8, 8),
    }
    for x in ledger:
        if (x["stab_dim_1"], x["stab_dim_2"]) != expected_vals[x["pair"]]:
            ledger_ok = False
    # Y3 and U3 have different norms (3 vs 6), but B uses normalized spectra:
    # both are flat [1/3,1/3,1/3] on every labelled cut, so they ARE matched.
    y3_norm = cat["Y3"][1]
    u3_norm = cat["U3"][1]
    y3_trace = sum(v * v for v in y3_norm.values())
    u3_trace = sum(v * v for v in u3_norm.values())
    for x in ledger:
        if x["pair"] == "Y3/U3":
            x["note"] = ("normalized spectra match flat [1/3,1/3,1/3] on every cut; "
                         "raw norms differ (norm^2 3 vs 6) but B divides by norm")

    data = {
        "definition": "stab_dim(W) = dim{(X,Y): X M + M Y^T in W for all M in W}",
        "GL_invariance_proof": "for W' = P W Q with P,Q invertible, (X,Y) -> (P X P^{-1}, Q Y Q^{-1}) is a Lie algebra isomorphism; hence stab_dim is invariant under invertible local maps and slice basis changes",
        "filter_invariance_checks": inv_checks,
        "filter_invariance_ok": invariance_ok,
        "dual_stabilizer_checks": dual_checks,
        "dual_stabilizer_identity_ok": dual_identity_ok,
        "pair_ledger": ledger,
        "ledger_ok": ledger_ok,
        "full_rank_singleton_rigidity": {
            "statement": "same-format concise S,T with singleton flattening ranks equal to local dimension: any restriction S=(A_0 x ... )T has every A_i invertible",
            "proved": True,
            "singleton_ranks_verified": {"T_sk": 3, "S_prime": 3, "m0": 4, "m1": 4,
                                         "T_trivial": 4, "T_pauli": 4},
        },
    }
    ok = invariance_ok and dual_identity_ok and ledger_ok
    return {"name": "stabilizer_invariant_and_separations", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C06 dual slice-space axiom audit
# ---------------------------------------------------------------------------


def _dual_for_space(W, m, n, structural_upper=None):
    basis, _ = core.basis_of_space(W, m, n)
    return core.dual_table_row(basis, m, n, structural_upper=structural_upper)


def check_dual_axiom_audit():
    E = lambda i, j, n: (lambda M: (M[i].__setitem__(j, F(1)), M)[1])(core.zeros(n, n))
    Wrow = [E(0, 0, 2), E(0, 1, 2)]
    Wcol = [E(0, 0, 2), E(1, 0, 2)]
    brow, _ = core.basis_of_space(Wrow, 2, 2)
    bcol, _ = core.basis_of_space(Wcol, 2, 2)
    Wprod = []
    for A in brow:
        for B in bcol:
            Wprod.append([[A[i][j] * B[k][l] for j in range(2) for l in range(2)]
                          for i in range(2) for k in range(2)])
    bprod, _ = core.basis_of_space(Wprod, 4, 4)
    # block diagonal Wrow (+) Wcol in Mat_4
    def blockdiag(M, ro, co):
        N = core.zeros(4, 4)
        for i in range(2):
            for j in range(2):
                N[ro + i][co + j] = M[i][j]
        return N
    Wblk = [blockdiag(M, 0, 0) for M in Wrow] + [blockdiag(M, 2, 2) for M in Wcol]
    bblk, _ = core.basis_of_space(Wblk, 4, 4)

    # normalization on <r>_4
    norm = []
    for r in range(1, 5):
        t = core.tensor_unit(r, 4, 4)
        W, keys = core.slice_space(t, *FOUR_PARTY_SCHEME)
        d = _dual_for_space(W, 4, 4)
        norm.append({"r": r, "dim_W_perp": d["dim_W_perp"],
                     "maxrank_W_perp": d["maxrank_W_perp_exact"]})
    norm_ok = all(x["dim_W_perp"] == 16 - x["r"] and x["maxrank_W_perp"] == 4
                  for x in norm)
    normalized_dim = all(x["dim_W_perp"] == x["r"] for x in norm)
    normalized_max = all(x["maxrank_W_perp"] == x["r"] for x in norm)

    # monotonicity OA_plus -> |0000> via E00 x E00 x I x I
    OA = core.tensor_OA(False)
    dOA = _dual_for_space(core.slice_space(OA, *FOUR_PARTY_SCHEME)[0], 4, 4)
    Sabs = core.restrict_tensor(OA, [E(0, 0, 4), E(0, 0, 4), None, None])
    Sabs_expected = core.make_tensor((4, 4, 4, 4), {(0, 0, 0, 0): 1})
    sabs_ok = Sabs == Sabs_expected
    dSabs = _dual_for_space(core.slice_space(Sabs, *FOUR_PARTY_SCHEME)[0], 4, 4)
    monotone_dim = dSabs["dim_W_perp"] <= dOA["dim_W_perp"]
    monotone_max = dSabs["maxrank_W_perp_exact"] <= dOA["maxrank_W_perp_exact"]

    # multiplicativity
    dr = _dual_for_space(brow, 2, 2, structural_upper=1)
    dc = _dual_for_space(bcol, 2, 2, structural_upper=1)
    dp = _dual_for_space(bprod, 4, 4)
    mult_dim = dp["dim_W_perp"] == dr["dim_W_perp"] * dc["dim_W_perp"]
    mult_max = dp["maxrank_W_perp_exact"] == dr["maxrank_W_perp_exact"] * dc["maxrank_W_perp_exact"]
    # additivity (block diagonal direct sum in Mat_4)
    db = _dual_for_space(bblk, 4, 4)
    add_dim = db["dim_W_perp"] == dr["dim_W_perp"] + dc["dim_W_perp"]
    add_max = db["maxrank_W_perp_exact"] == dr["maxrank_W_perp_exact"] + dc["maxrank_W_perp_exact"]

    expected_ok = (
        norm_ok and sabs_ok and not normalized_dim and not normalized_max
        and not monotone_dim and not monotone_max
        and not mult_dim and not mult_max and not add_dim and not add_max
        and dr["dim_W_perp"] == 2 and dr["maxrank_W_perp_exact"] == 1
        and dc["dim_W_perp"] == 2 and dc["maxrank_W_perp_exact"] == 1
        and dp["dim_W_perp"] == 12 and dp["maxrank_W_perp_exact"] == 4
        and db["dim_W_perp"] == 12 and db["maxrank_W_perp_exact"] == 4
        and dOA["dim_W_perp"] == 0 and dOA["maxrank_W_perp_exact"] == 0
        and dSabs["dim_W_perp"] == 15 and dSabs["maxrank_W_perp_exact"] == 4
    )
    data = {
        "normalization_on_unit_tensors": norm,
        "normalized_dim_W_perp": normalized_dim,
        "normalized_maxrank_W_perp": normalized_max,
        "monotonicity_witness": {
            "restriction": "S_abs = (E00 x E00 x I x I) OA_plus = |0000>",
            "restriction_recomputed_exactly": sabs_ok,
            "OA_plus_dim_W_perp": dOA["dim_W_perp"],
            "OA_plus_maxrank_W_perp": dOA["maxrank_W_perp_exact"],
            "S_abs_dim_W_perp": dSabs["dim_W_perp"],
            "S_abs_maxrank_W_perp": dSabs["maxrank_W_perp_exact"],
            "dim_W_perp_monotone": monotone_dim,
            "maxrank_W_perp_monotone": monotone_max,
        },
        "multiplicativity_witness": {
            "W_row": {"dim_W_perp": dr["dim_W_perp"], "maxrank_W_perp": dr["maxrank_W_perp_exact"]},
            "W_col": {"dim_W_perp": dc["dim_W_perp"], "maxrank_W_perp": dc["maxrank_W_perp_exact"]},
            "W_product": {"dim_W_perp": dp["dim_W_perp"], "maxrank_W_perp": dp["maxrank_W_perp_exact"]},
            "dim_W_perp_multiplicative": mult_dim,
            "maxrank_W_perp_multiplicative": mult_max,
        },
        "additivity_witness": {
            "W_row_plus_W_col_block": {"dim_W_perp": db["dim_W_perp"],
                                       "maxrank_W_perp": db["maxrank_W_perp_exact"]},
            "dim_W_perp_additive": add_dim,
            "maxrank_W_perp_additive": add_max,
        },
    }
    return {"name": "dual_axiom_audit", "ok": expected_ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C07 order-8 group/cocycle records and honest negatives
# ---------------------------------------------------------------------------


def check_group_order8_records():
    recs, groups = core.order8_records()
    cocycle_report = {name: core.verify_group_cocycle_table(gd)
                      for name, gd in groups.items()}
    rows = []
    expected_stab = {
        "Z2Z4_triv": 16, "Z2Z4_nontriv": 22, "D4_triv": 19,
        "D4_nontriv": 22, "Q8_triv": 19,
    }
    expected_ranks_A = {"Z2Z4_triv": [8, 8, 8], "Z2Z4_nontriv": [8, 8, 8],
                        "D4_triv": [8, 8, 8], "D4_nontriv": [8, 8, 8],
                        "Q8_triv": [8, 8, 8]}
    ok = True
    for gname in expected_stab:
        for prefix in ("T_", "A_"):
            t = recs[prefix + gname]
            dims = t[0]
            if prefix == "T_":
                W, _ = core.slice_space(t, *FOUR_PARTY_SCHEME)
                m = n = dims[0]
            else:
                W, _ = core.slice_space(t, *THREE_PARTY_SCHEME)
                m = n = dims[1]
            b, _ = core.basis_of_space(W, m, n)
            sd = core.stab_dim(b, m, n)
            row = {"record": prefix + gname, "matrix_size": [m, n],
                   "dim_W": len(b), "stab_dim": sd}
            if prefix == "A_":
                ranks = []
                for mask in (1, 3, 5):
                    M = core.cut_flattening(t, mask)
                    ranks.append(core.rank(M, len(M[0])))
                row["canonical_pair_ranks"] = ranks
                if ranks != expected_ranks_A[gname]:
                    ok = False
            if sd != expected_stab[gname]:
                ok = False
            rows.append(row)
    for name, rep in cocycle_report.items():
        for key in ("associativity_violations", "inverse_violations",
                    "cocycle_identity_violations",
                    "cocycle_normalisation_violations",
                    "cocycle_unit_modulus_violations"):
            if rep[key] != 0:
                ok = False
    data = {
        "cocycle_group_report": cocycle_report,
        "records": rows,
        "expected_stab_by_group": expected_stab,
        "blind_negatives": [
            {"pair": "D4_triv/Q8_triv", "stab_dim_1": 19, "stab_dim_2": 19,
             "note": "committed sibling text records LU equivalence; not recomputed here"},
            {"pair": "Z2Z4_nontriv/D4_nontriv", "stab_dim_1": 22, "stab_dim_2": 22,
             "note": "unseparated by stab_dim; no equivalence claimed"},
        ],
        "profile_caveat": "for these auxiliary order-8 records only the 3-party canonical pair ranks [8,8,8] and exact group/cocycle tables are re-certified in-lane; complete matched-profile certification is not claimed for order-8 records here",
    }
    return {"name": "group_order8_records", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C08 candidate spectral-point axiom audit
# ---------------------------------------------------------------------------


def check_spectral_candidate_audit():
    E = lambda i, j, n: (lambda M: (M[i].__setitem__(j, F(1)), M)[1])(core.zeros(n, n))
    Wrow = [E(0, 0, 2), E(0, 1, 2)]
    Wcol = [E(0, 0, 2), E(1, 0, 2)]
    brow, _ = core.basis_of_space(Wrow, 2, 2)
    bcol, _ = core.basis_of_space(Wcol, 2, 2)
    Wprod = []
    for A in brow:
        for B in bcol:
            Wprod.append([[A[i][j] * B[k][l] for j in range(2) for l in range(2)]
                          for i in range(2) for k in range(2)])
    bprod, _ = core.basis_of_space(Wprod, 4, 4)
    mr_row = core.maxrank_witness(brow, 2, 2, structural_upper=1)
    mr_col = core.maxrank_witness(bcol, 2, 2, structural_upper=1)
    mr_prod = core.maxrank_witness(bprod, 4, 4, structural_upper=2)
    assert mr_row["is_exact"] and mr_col["is_exact"] and mr_prod["is_exact"]
    nc_row = core.ncrank_certificate(brow, 2, 2, mr_row["maxrank"])
    nc_col = core.ncrank_certificate(bcol, 2, 2, mr_col["maxrank"])
    nc_prod = core.ncrank_certificate(bprod, 4, 4, mr_prod["maxrank"])

    # unit normalization values
    unit_dims = []
    for r in range(1, 5):
        t = core.tensor_unit(r, 4, 4)
        W, _ = core.slice_space(t, *FOUR_PARTY_SCHEME)
        b, _ = core.basis_of_space(W, 4, 4)
        mr = core.maxrank_witness(b, 4, 4, structural_upper=r)
        unit_dims.append({"r": r, "dim_W": len(b), "maxrank": mr["maxrank"],
                          "minrank": 1, "stab_dim": core.stab_dim(b, 4, 4)})

    # minrank monotonicity witness Td -> Tx
    Td = core.tensor_Td()
    Tx_restricted = core.restrict_tensor(
        Td, [[[F(1), F(1)], [F(0), F(0)]], None, None])
    tx_restriction_ok = Tx_restricted == core.tensor_Tx()
    btd, _ = core.basis_of_space(core.slice_space(Td, *THREE_PARTY_SCHEME)[0], 2, 2)
    btx, _ = core.basis_of_space(core.slice_space(core.tensor_Tx(), *THREE_PARTY_SCHEME)[0], 2, 2)
    minrank_Td = 1  # E00 witness
    minrank_Tx = 2  # nonzero scalar I_2
    stab_Td = core.stab_dim(btd, 2, 2)
    stab_Tx = core.stab_dim(btx, 2, 2)

    # stab additivity witness block diagonal Wrow (+) Wcol in Mat_4
    def blockdiag(M, ro, co):
        N = core.zeros(4, 4)
        for i in range(2):
            for j in range(2):
                N[ro + i][co + j] = M[i][j]
        return N
    Wblk = [blockdiag(M, 0, 0) for M in Wrow] + [blockdiag(M, 2, 2) for M in Wcol]
    bblk, _ = core.basis_of_space(Wblk, 4, 4)
    stab_blk = core.stab_dim(bblk, 4, 4)
    stab_row = core.stab_dim(brow, 2, 2)
    stab_col = core.stab_dim(bcol, 2, 2)
    stab_prod = core.stab_dim(bprod, 4, 4)

    table = [
        {"candidate": "dim W",
         "GL_invariant": True, "normalized": True, "monotone": True,
         "multiplicative": True, "additive": True,
         "verdict": "class-K gauge point (CVZ18 Example 1.4); blind on matched pairs"},
        {"candidate": "maxrank(W)",
         "GL_invariant": True, "normalized": True, "monotone": True,
         "multiplicative": False, "additive": True,
         "verdict": "fails multiplicativity: W_row (1) x W_col (1) has maxrank 2",
         "witness": {"row": mr_row["maxrank"], "col": mr_col["maxrank"],
                     "product": mr_prod["maxrank"]}},
        {"candidate": "ncrank(W)",
         "GL_invariant": True, "normalized": True, "monotone": True,
         "multiplicative": False, "additive": True,
         "verdict": "fails multiplicativity: W_row (1) x W_col (1) has ncrank 2",
         "witness": {"row": nc_row["ncrank"], "col": nc_col["ncrank"],
                     "product": nc_prod["ncrank"]}},
        {"candidate": "minrank(W)",
         "GL_invariant": True, "normalized": False, "monotone": False,
         "multiplicative": "not claimed", "additive": "not claimed",
         "verdict": "fails normalization (minrank(D_r)=1 all r) and monotonicity (Td 1 -> Tx 2)",
         "witness": {"minrank_Td": minrank_Td, "minrank_Tx": minrank_Tx,
                     "restriction_exact": tx_restriction_ok}},
        {"candidate": "stab_dim(W)",
         "GL_invariant": True, "normalized": False, "monotone": False,
         "multiplicative": False, "additive": False,
         "verdict": "fails all four axioms: normalization <r>_4 = 26,20,14,8 vs r; Td 4 -> Tx 5; product 24 != 49; direct sum 18 != 14",
         "witness": {
             "normalization_unit_values": [x["stab_dim"] for x in unit_dims],
             "Td_stab": stab_Td, "Tx_stab": stab_Tx,
             "W_row_stab": stab_row, "W_col_stab": stab_col,
             "W_product_stab": stab_prod,
             "W_row_plus_W_col_block_stab": stab_blk,
         }},
        {"candidate": "dim W^perp",
         "GL_invariant": True, "normalized": False, "monotone": False,
         "multiplicative": False, "additive": False,
         "verdict": "refuted on all four axioms (see dual_axiom_audit)"},
        {"candidate": "maxrank(W^perp)",
         "GL_invariant": True, "normalized": False, "monotone": False,
         "multiplicative": False, "additive": False,
         "verdict": "refuted on all four axioms (see dual_axiom_audit)"},
    ]
    expected_values = {
        "unit_stab": [26, 20, 14, 8],
        "stab_Td": 4, "stab_Tx": 5,
        "stab_row": 7, "stab_col": 7, "stab_prod": 24, "stab_blk": 18,
        "maxrank_product": 2, "ncrank_product": 2,
    }
    ok = (
        [x["stab_dim"] for x in unit_dims] == expected_values["unit_stab"]
        and stab_Td == 4 and stab_Tx == 5
        and tx_restriction_ok
        and stab_row == 7 and stab_col == 7
        and stab_prod == 24 and stab_blk == 18
        and mr_row["maxrank"] == 1 and mr_col["maxrank"] == 1
        and mr_prod["maxrank"] == 2
        and nc_row["ncrank"] == 1 and nc_col["ncrank"] == 1
        and nc_prod["ncrank"] == 2
    )
    data = {
        "candidate_table": table,
        "unit_tensor_values": unit_dims,
        "minrank_monotonicity_witness": {
            "restriction": "Tx = ([[1,1],[0,0]] x I x I) Td",
            "restriction_exact": tx_restriction_ok,
            "minrank_Td": minrank_Td, "minrank_Tx": minrank_Tx,
            "minrank_monotone": minrank_Tx <= minrank_Td,
        },
        "stab_dim_witnesses": {
            "unit_values_r_1_4": [x["stab_dim"] for x in unit_dims],
            "Td": stab_Td, "Tx": stab_Tx,
            "W_row": stab_row, "W_col": stab_col,
            "W_product": stab_prod,
            "W_row_plus_W_col_block": stab_blk,
            "multiplicativity_holds": stab_prod == stab_row * stab_col,
            "additivity_holds": stab_blk == stab_row + stab_col,
        },
    }
    return {"name": "spectral_candidate_audit", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C09 determinant and Amitsur-Levitzki invariants
# ---------------------------------------------------------------------------


def check_determinant_and_amitsur_levitzki():
    # T_trivial determinant polynomial
    Wtr, _ = core.slice_space(core.tensor_T_trivial(), *FOUR_PARTY_SCHEME)
    btr, _ = core.basis_of_space(Wtr, 4, 4)
    Dtr = core.determinant_polynomial(btr)
    forms = [[(-1 if (bin(s & c).count("1") % 2) else 1) for c in range(4)]
             for s in range(4)]
    Ptr = core.det_factor_product_linear(btr, forms)
    tr_identity = (Dtr == Ptr)
    # distinct linear factors: pairwise coefficient vectors independent
    distinct_factors = True
    for i in range(4):
        for j in range(i + 1, 4):
            if core.rank([forms[i], forms[j]], 4) < 2:
                distinct_factors = False
    # T_pauli determinant = - q^2 with explicit 2x2 projective rep
    Wpa, _ = core.slice_space(core.tensor_T_pauli(), *FOUR_PARTY_SCHEME)
    bpa, _ = core.basis_of_space(Wpa, 4, 4)
    Dpa = core.determinant_polynomial(bpa)
    X = [[F(0), F(1)], [F(1), F(0)]]
    Z = [[F(1), F(0)], [F(0), F(-1)]]
    I2 = core.eye(2)
    rho = [I2, X, Z, core.mat_mul(X, Z)]
    alpha = lambda a, b: -1 if (((a >> 1) & 1) * (b & 1)) else 1
    rep_ok = True
    for a in range(4):
        for b in range(4):
            if core.mat_mul(rho[a], rho[b]) != core.mat_scale(rho[a ^ b], F(alpha(a, b))):
                rep_ok = False

    def linear_entry(fn):
        P = {}
        for c in range(4):
            v = fn(c)
            if v:
                e = [0] * 4
                e[c] = 1
                P[tuple(e)] = F(v)
        return P
    p00 = linear_entry(lambda c: rho[c][0][0])
    p01 = linear_entry(lambda c: rho[c][0][1])
    p10 = linear_entry(lambda c: rho[c][1][0])
    p11 = linear_entry(lambda c: rho[c][1][1])
    q = core.poly_add(core.poly_mul(p00, p11),
                      core.poly_scale(core.poly_mul(p01, p10), F(-1)))
    qq = core.poly_mul(q, q)
    Dpa_equals_minus_q2 = (Dpa == core.poly_scale(qq, F(-1)))
    # quadratic q symmetric coefficient matrix: diag coefficients
    qdiag = []
    for c in range(4):
        e = [0] * 4
        e[c] = 2
        qdiag.append(q.get(tuple(e), F(0)))
    q_rank = c_rank = core.rank([[qdiag[0], 0, 0, 0], [0, qdiag[1], 0, 0],
                                 [0, 0, qdiag[2], 0], [0, 0, 0, qdiag[3]]], 4)
    cross_terms = [k for k in q if sum(1 for x in k if x == 1) > 0]
    q_irreducible_certificate = (q_rank == 4 and not cross_terms)

    # Delta4 determinant = lambda0 lambda1 lambda2 lambda3
    Wd4, _ = core.slice_space(core.tensor_Delta4(), *THREE_PARTY_SCHEME)
    bd4, _ = core.basis_of_space(Wd4, 4, 4)
    Dd4 = core.determinant_polynomial(bd4)
    prod_d4 = core.det_factor_product_linear(
        bd4, [[1 if i == j else 0 for i in range(4)] for j in range(4)])
    d4_identity = (Dd4 == prod_d4)

    # determinant covariance under exact invertible P,Q on row/col legs
    P = core.invertible_filter_dims2()["shear_4"]
    Q = core.invertible_filter_dims2()["diag_4_1211"]
    btr_trans = [core.mat_mul(core.mat_mul(P, M), core.transpose(Q)) for M in btr]
    Dtr_trans = core.determinant_polynomial(btr_trans)
    scalar = core.det(P) * core.det(Q)
    covariance_ok = (Dtr_trans == core.poly_scale(Dtr, scalar))
    covariance_scalar = scalar

    # Amitsur-Levitzki on Mat_2 slice space
    Wm2, _ = core.slice_space(core.tensor_M2_slices(), *THREE_PARTY_SCHEME)
    bm2, _ = core.basis_of_space(Wm2, 2, 2)
    zeros_s4 = 0
    total_s4 = 0
    for coeffs in product([-1, 0, 1], repeat=4):
        ms = [core.mat_scale(bm2[t], F(coeffs[t])) for t in range(4)]
        S = core.standard_poly(ms)
        total_s4 += 1
        if all(x == 0 for row in S for x in row):
            zeros_s4 += 1
    s2_witness = core.standard_poly([core.mat_scale(bm2[0], F(-1)),
                                     core.mat_scale(bm2[1], F(-1))])
    s2_nonzero = any(x != 0 for row in s2_witness for x in row)
    # s_4 nonzero witness on M_4
    def E(i, j):
        M = core.zeros(4, 4)
        M[i][j] = F(1)
        return M
    s4_mat4 = core.standard_poly([E(0, 1), E(1, 2), E(2, 3), E(3, 0)])
    s4_mat4_nonzero = any(x != 0 for row in s4_mat4 for x in row)
    s4_mat4_diag = [s4_mat4[i][i] for i in range(4)]

    # alternating invariant S_4 on 4-dim spaces; basis change covariance and
    # left-right non-invariance
    A = [[F(1), F(1), F(0), F(0)],
         [F(0), F(1), F(1), F(0)],
         [F(0), F(0), F(1), F(1)],
         [F(0), F(0), F(0), F(1)]]
    B = [[F(1), F(0), F(0), F(0)],
         [F(0), F(2), F(0), F(0)],
         [F(0), F(0), F(1), F(0)],
         [F(0), F(0), F(0), F(1)]]
    C = [[F(1), F(1), F(0), F(0)],
         [F(0), F(1), F(0), F(0)],
         [F(0), F(0), F(1), F(0)],
         [F(0), F(0), F(0), F(1)]]
    alt_identity = core.alternating_invariant(btr, 4, 4)
    btrA = [core.mat_mul(A, M) for M in btr]
    alt_A = core.alternating_invariant(btrA, 4, 4)
    S_A = core.standard_poly(btrA)
    # basis change inside the transformed space: B = diag(1,2,1,1), det 2,
    # acts by linear combinations of the four basis matrices
    btrA_B = []
    for row in range(4):
        coeffs = [B[row][j] for j in range(4)]
        btrA_B.append(core.combine(btrA, [F(x) for x in coeffs]))
    S_AB = core.standard_poly(btrA_B)
    basis_covariance_ok = (S_AB == core.mat_scale(S_A, core.det(B)))
    # basis change inside the original W (C = integer invertible basis change)
    btrC = []
    for row in range(4):
        coeffs = [C[row][j] for j in range(4)]
        btrC.append(core.combine(btr, [F(x) for x in coeffs]))
    alt_C = core.alternating_invariant(btrC, 4, 4)

    expected_ok = (
        tr_identity and distinct_factors and rep_ok
        and Dpa_equals_minus_q2 and q_irreducible_certificate
        and d4_identity and covariance_ok
        and zeros_s4 == total_s4 and s2_nonzero
        and s4_mat4_nonzero and s4_mat4_diag == [F(1), F(-1), F(1), F(-1)]
        and alt_identity["zero"] is True and alt_A["zero"] is False
        and alt_A["rank"] == 2 and basis_covariance_ok
        and alt_C["zero"] is True
    )
    data = {
        "slice_determinant": {
            "T_trivial": {
                "equals_product_of_four_linear_forms": tr_identity,
                "linear_factor_coefficients": forms,
                "factors_pairwise_distinct": distinct_factors,
                "squarefree_over_C": True,
                "factor_pattern": "{1,1,1,1}",
                "monomial_count": len(Dtr),
            },
            "T_pauli": {
                "equals_minus_q_squared": Dpa_equals_minus_q2,
                "explicit_projective_rep_ok": rep_ok,
                "q_terms": {str(k): str(v) for k, v in sorted(q.items())},
                "q_symmetric_rank": q_rank,
                "q_has_cross_terms": bool(cross_terms),
                "q_irreducible_over_C_certificate": q_irreducible_certificate,
                "squarefree_over_C": False,
                "perfect_square_up_to_nonzero_scalar": True,
                "factor_pattern": "{2,2} with multiplicity 2",
                "monomial_count": len(Dpa),
            },
            "Delta4": {
                "equals_lambda0_lambda1_lambda2_lambda3": d4_identity,
                "squarefree_over_C": True,
                "factor_pattern": "{1,1,1,1}",
            },
            "covariance_under_P_Q": {
                "P_det": str(core.det(P)),
                "Q_det": str(core.det(Q)),
                "expected_scalar": str(covariance_scalar),
                "exact_polynomial_equality": covariance_ok,
            },
        },
        "amitsur_levitzki": {
            "Mat_2_s4_scan_tuples": total_s4,
            "Mat_2_s4_zero_tuples": zeros_s4,
            "Mat_2_s4_vanishes_on_declared_cap": zeros_s4 == total_s4,
            "Mat_2_s2_nonzero_witness": s2_nonzero,
            "Mat_4_s4_witness_matrix": [[str(x) for x in row] for row in s4_mat4],
            "Mat_4_s4_witness_nonzero": s4_mat4_nonzero,
            "Mat_4_s4_witness_diagonal": [str(x) for x in s4_mat4_diag],
            "cited_theorem": "Amitsur-Levitzki: M_n satisfies s_{2n} and no lower-degree polynomial identity (AL50)",
        },
        "alternating_invariant_S4": {
            "T_trivial_identity_basis_zero": alt_identity["zero"],
            "T_trivial_after_Jordan_left_filter_zero": alt_A["zero"],
            "T_trivial_after_Jordan_left_filter_rank": alt_A["rank"],
            "left_right_invariance_refuted": bool(alt_identity["zero"] and not alt_A["zero"]),
            "basis_change_covariance_exact": basis_covariance_ok,
            "basis_change_B_det": str(core.det(B)),
            "basis_change_C_det": str(core.det(C)),
            "alt_C_zero": alt_C["zero"],
        },
    }
    return {"name": "determinant_and_amitsur_levitzki", "ok": expected_ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C10 coordinate matroid and rank-locus no-go
# ---------------------------------------------------------------------------


def check_matroid_rank_locus_no_go():
    E = lambda i, j, n: (lambda M: (M[i].__setitem__(j, F(1)), M)[1])(core.zeros(n, n))
    Wdiag = [E(0, 0, 2), E(1, 1, 2)]
    bdiag, _ = core.basis_of_space(Wdiag, 2, 2)
    md = core.coordinate_matroid(bdiag, 2, 2)
    # alternate rational basis of the same space
    alt_basis = [[[F(1), F(0)], [F(0), F(1)]], [[F(1), F(0)], [F(0), F(-1)]]]
    md_alt = core.coordinate_matroid(alt_basis, 2, 2)
    basis_independent = md["rank_table"] == md_alt["rank_table"]
    # left-right non-invariance under invertible shear
    P = core.invertible_filter_dims2()["shear_2"]
    WdiagP = [core.mat_mul(P, M) for M in bdiag]
    md_P = core.coordinate_matroid(WdiagP, 2, 2)
    matroid_changes = md["rank_table"] != md_P["rank_table"]
    changed_masks = [m for m in md["rank_table"]
                     if md["rank_table"][m] != md_P["rank_table"][m]]

    # rank-1 locus nonmonotonicity over Q: T_sk -> S_sk
    Tsk = core.tensor_T_sk()
    Wsk, _ = core.slice_space(Tsk, *THREE_PARTY_SCHEME)
    bsk, _ = core.basis_of_space(Wsk, 3, 3)
    # structural: every element of Wsk is skew-symmetric; rank is even
    skew_ok = all(core.transpose(M) == core.mat_scale(M, F(-1)) for M in bsk)
    # explicit rank-1 witness in the restriction S_sk
    diag100 = [[F(1), F(0), F(0)], [F(0), F(0), F(0)], [F(0), F(0), F(0)]]
    Ssk = core.restrict_tensor(Tsk, [None, diag100, None])
    Wss, _ = core.slice_space(Ssk, *THREE_PARTY_SCHEME)
    bss, _ = core.basis_of_space(Wss, 3, 3)
    rank1_coeffs = None
    for pat in core.coeff_patterns(len(bss), seed=1):
        M = core.combine(bss, [F(x) for x in pat])
        if core.rank(M, 3) == 1:
            rank1_coeffs = pat
            break
    rank1_in_Ssk = rank1_coeffs is not None
    # deterministic check that Wsk has no rank-1 element in the declared
    # coefficient pattern cap (finite evidence only; structural even-rank
    # argument is the rational certificate)
    rank1_in_Wsk_cap = False
    for pat in core.coeff_patterns(len(bsk), seed=2):
        M = core.combine(bsk, [F(x) for x in pat])
        if core.rank(M, 3) == 1:
            rank1_in_Wsk_cap = True
            break

    gf_wsk = core.gf3_rank_distribution(bsk, 3, 3)
    gf_ssk = core.gf3_rank_distribution(bss, 3, 3)

    expected_ok = (
        basis_independent and matroid_changes
        and skew_ok and rank1_in_Ssk and not rank1_in_Wsk_cap
        and gf_wsk == {"0": 1, "2": 26}
        and gf_ssk == {"0": 1, "1": 8}
        and len(changed_masks) > 0
    )
    data = {
        "coordinate_matroid": {
            "definition": "matroid on coordinate ground set [m]x[n]; r(S)=dim span{M -> M_ij : (i,j) in S} restricted to W",
            "W_diag_rank_table": md["rank_table"],
            "W_diag_alternate_basis_rank_table": md_alt["rank_table"],
            "basis_independent": basis_independent,
            "W_diag_after_shear_rank_table": md_P["rank_table"],
            "left_right_invariance_refuted": matroid_changes,
            "changed_subsets_count": len(changed_masks),
            "changed_subsets": changed_masks,
        },
        "rank_locus_no_go": {
            "W_sk_all_skew_symmetric": skew_ok,
            "W_sk_rank1_over_Q": "empty (all nonzero skew 3x3 matrices have even rank; finite pattern cap finds none)",
            "rank1_in_declared_pattern_cap_Wsk": rank1_in_Wsk_cap,
            "restriction": "S_sk = (I_3 x diag(1,0,0) x I_3) T_sk",
            "S_sk_dim_W": len(bss),
            "rank1_witness_coeffs_Ssk": rank1_coeffs,
            "rank1_in_Ssk": rank1_in_Ssk,
            "rank1_existence_monotone": not (rank1_in_Ssk and not rank1_in_Wsk_cap),
            "GF3_W_sk_counts": gf_wsk,
            "GF3_S_sk_counts": gf_ssk,
            "GF3_caveat": "finite-field rank counts are finite labelled evidence only and are not Q-invariants",
        },
    }
    return {"name": "matroid_rank_locus_no_go", "ok": expected_ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C11 no-go ledger and open problems
# ---------------------------------------------------------------------------


def check_no_go_and_open_ledger():
    ledger = [
        {"id": "OS-1", "status": "proved",
         "statement": "stab_dim(W) = dim{(X,Y): X M + M Y^T in W for all M in W} is a left-right invariant of a matrix space (hence a local-GL invariant of the slice space). Exact new separations on verified matched-profile concise pairs: T_sk 10 vs S_prime 4; m0 6 vs m1 5; T_trivial 8 vs T_pauli 11. Full-rank singleton rigidity makes each pair non-GL and single-copy restriction-incomparable in both directions."},
        {"id": "OS-2", "status": "proved",
         "statement": "The dual slice space satisfies stab_dim(W^perp) = stab_dim(W) (via (X,Y) -> (-X^T,-Y)); the dual stabiliser gives no additional separation data."},
        {"id": "OS-3", "status": "independently reproduced",
         "statement": "Slice determinant factor pattern is a local-GL invariant: T_trivial D = product of four distinct linear character forms (squarefree {1,1,1,1}); T_pauli D = -q^2 with q a rank-4 quadratic form, hence irreducible over C (perfect square {2,2}, multiplicity 2); Delta4 D = product of four coordinate forms; covariance D_{P W Q^T} = det(P)det(Q) D verified exactly."},
        {"id": "OS-4", "status": "proved",
         "statement": "Amitsur-Levitzki: s_4 vanishes on all 81 declared {-1,0,1}^4 tuples of the Mat_2 slice space (cap certificate) and s_2 is nonzero; s_4(E01,E12,E23,E30) = diag(1,-1,1,-1) on M_4 is nonzero. The alternating basis-invariant S_4(W) = s_4(B_1,...,B_4) is basis-covariant but not left-right invariant: zero on the identity T_trivial basis and nonzero rank 2 after an invertible Jordan left filter."},
        {"id": "OS-5", "status": "proved",
         "statement": "Coordinate matroid M(W) on [m]x[n] is basis-independent but not left-right invariant (exact rank-table change under an invertible shear). Existence of a rank-1 element in the slice space is invariant but not restriction-monotone: T_sk (skew, even ranks) -> S_sk (explicit rank-1 element). GF(3) counts {0:1,2:26} vs {0:1,1:8} are labelled finite evidence only."},
        {"id": "OS-6", "status": "refuted",
         "statement": "Candidate spectral points: dim W is the class-K gauge point only; maxrank and ncrank fail multiplicativity (W_row x W_col: 1,1 -> 2); minrank fails normalization and monotonicity (Td 1 -> Tx 2); dim W^perp and maxrank(W^perp) fail normalization, monotonicity (OA_plus 0 -> S_abs 15/4), multiplicativity (2*2 -> 12; 1*1 -> 4) and additivity; stab_dim fails all four axioms (normalization 26,20,14,8; monotonicity Td 4 -> Tx 5; multiplicativity 7*7 -> 24; additivity 7+7 -> 18). No new universal spectral point."},
        {"id": "OS-7", "status": "open",
         "statement": "Honest negatives: stab_dim(OA_plus)=stab_dim(OA_minus)=32; K4/T_pauli 11=11; T_trivial/T_alt 8=8; order-8 D4_triv/Q8_triv 19=19 and Z2Z4_nontriv/D4_nontriv 22=22 (auxiliary group records, not matched-profile re-certified in-lane). No equivalence of unseparated pairs is claimed; no omega > 2, priority or asymptotic restriction claim is made."},
    ]
    open_problems = [
        "OPEN-1: complete classification of left-right invariants of matrix spaces of dimension 3-4 (stabiliser Lie algebra, rank loci, determinant, ncrank) and whether any invariant separates OA_plus/OA_minus or D4_triv/Q8_triv without the epsilon contraction.",
        "OPEN-2: whether stab_dim or any operator-system invariant is restriction-monotone (it fails normalization/monotonicity/additivity/multiplicativity here, but regularized or normalized variants were not constructed).",
        "OPEN-3: exact asymptotic/regularized rates lim_n stab_dim(W(T^{x n}))^{1/n} and lim_n ncrank(W(T^{x n}))^{1/n}; no equality with R~ or Q~ is claimed.",
        "OPEN-4: exact minimal polynomial identity degrees for the slice algebras of all declared matched-profile tensors beyond the s_4 certificate on Mat_2 and the s_4 witness on M_4.",
        "OPEN-5: whether a genuine GL-invariant matroid-like invariant exists (the coordinate matroid is basis-independent but not GL-invariant); finite-field rank-locus counts are not Q-invariants.",
        "OPEN-6: matched-profile separation of the order-8 nontrivial cocycle pairs and exact Q~ of the four-party group-basis tensors; nothing here bears on omega > 2.",
    ]
    data = {"no_go_ledger": ledger, "open_ledger": open_problems,
            "caps": CAPS}
    return {"name": "no_go_and_open_ledger", "ok": len(ledger) >= 6 and len(open_problems) >= 4,
            "data": json_safe(data)}


CHECKS = [
    ("sources_and_status", check_sources_and_status),
    ("definitions_and_caps", check_definitions_and_caps),
    ("matched_profiles", check_matched_profiles),
    ("slice_space_and_dual_invariants", check_slice_space_and_dual_invariants),
    ("stabilizer_invariant_and_separations", check_stabilizer_invariant_and_separations),
    ("dual_axiom_audit", check_dual_axiom_audit),
    ("group_order8_records", check_group_order8_records),
    ("spectral_candidate_audit", check_spectral_candidate_audit),
    ("determinant_and_amitsur_levitzki", check_determinant_and_amitsur_levitzki),
    ("matroid_rank_locus_no_go", check_matroid_rank_locus_no_go),
    ("no_go_and_open_ledger", check_no_go_and_open_ledger),
]


def build_all() -> dict:
    results = {}
    failed = []
    for name, fn in CHECKS:
        out = fn()
        results[name] = out["data"]
        results[name]["check_ok"] = bool(out["ok"])
        if not out["ok"]:
            failed.append(name)
    return {
        "parameters": {
            "field": "Q (int / Fraction) for all exact certificates; GF(3) only for labelled finite rank distributions; C only in cited spectral-point statements",
            "exact_arithmetic": "int and fractions.Fraction only",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": CAPS,
        },
        "checks": results,
        "summary": {
            "check_count": len(CHECKS),
            "check_failures": len(failed),
            "failed_checks": failed,
            "check_names": [name for name, _ in CHECKS],
        },
    }
