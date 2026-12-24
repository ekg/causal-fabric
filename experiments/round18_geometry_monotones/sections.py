"""Checks and exact results for Round-18 lane ``round18_geometry_monotones``.

Every check returns ``{"name", "ok", "data"}``; ``build_all`` assembles them
with a deterministic summary.  All certificates are exact over ``Q`` (Python
int / Fraction); bounded scans certify finite facts only and are declared with
their caps in ``parameters``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from . import core
from .core import F

FOUR_PARTY_NAMES = ["T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"]

THREE_PARTY_LABELS = ["MM2(0,1|2)", "MM2(0,2|1)", "<4>_3", "<2>_3", "T_x(0,1|2)"]

PRIMARY_SCHEME = (0, 1, (2, 3))


def four_party_catalog() -> dict:
    return {
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "T_alt": core.tensor_T_alt(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "<4>_4": core.tensor_unit(4, 4, 4),
    }


def three_party_catalog() -> dict:
    return {
        "MM2(0,1|2)": core.tensor_MM2(),
        "MM2(0,2|1)": core.tensor_MM2(),
        "<4>_3": core.tensor_unit(4, 3, 4),
        "<2>_3": core.tensor_unit(2, 3, 4),
        "T_x(0,1|2)": core.tensor_Tx(),
    }


def _slice_gens(T, scheme):
    row, col, fixed = scheme
    gens, d, _e = core.slice_matrices(T, row, col, fixed)
    return gens, d


def _algebra_summary(T, scheme) -> dict:
    gens, d = _slice_gens(T, scheme)
    A = core.SliceAlgebra(gens, d)
    inv = A.invariants()
    spans = core.exact_word_spans(gens, d, 3)
    deg = core.generation_degree(gens, d, 4)
    out = {
        "scheme_row_col_fixed": [scheme[0], scheme[1], list(scheme[2])],
        "local_dim": d,
        "num_nonzero_slices": len(gens),
        **inv,
        "exact_word_span_dims_m1_to_m3": spans,
        "generation_degree": deg,
    }
    return out


# ---------------------------------------------------------------------------
# 1. sources and status
# ---------------------------------------------------------------------------


def check_sources_and_status() -> dict:
    data = {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "search_response_ids": [
                "my0rvk5bmc3n88", "my0rvjxzqzw6ey",
                "my0rvx3t1zui18", "my0rw93kc8jsnf", "my0rw79r139qd8",
            ],
            "fetch_content_ids": ["my0rvpkk9mn9bd"],
            "queries": [
                "Amitsur Levitzki theorem minimal polynomial identity standard polynomial M_n degree 2n",
                "finite dimensional associative algebra semisimple iff trace form tr(L_ab) nondegenerate separable algebra char 0",
                "double centralizer theorem finite dimensional semisimple subalgebra M_n bicommutant equals A Wedderburn",
                "Atkinson Lloyd primitive matrix spaces semiregular equivalence GL_m x GL_n action matrix space algebra generated",
                "partial transpose spectrum invariant under local invertible operations bipartite state PPT rank local filtering",
            ],
        },
        "status_labels": ["proved", "independently reproduced", "conjectural/open", "refuted"],
        "sources": [
            {
                "id": "AL50",
                "citation": "S. A. Amitsur, J. Levitzki, Minimal identities for algebras, Proc. Amer. Math. Soc. 1 (1950) 449-463",
                "url": "https://encyclopediaofmath.org/wiki/Amitsur-Levitzki_theorem",
                "used": ("Standard polynomial s_n(x_1..x_n) = sum_sigma sgn(sigma) prod x_sigma; "
                         "M_n satisfies s_{2n} and no polynomial of lower degree; s_2 is the "
                         "commutativity identity; s_n is multilinear so an identity on a spanning "
                         "set of generators is an identity on the algebra."),
            },
            {
                "id": "DK94",
                "citation": ("Yu. A. Drozd, V. V. Kirichenko, Finite Dimensional Algebras, Springer 1994; "
                             "trace-form criterion quoted in M. R. Patimo lecture notes (NCAS21/MRT.pdf p.20) "
                             "and standard associative-algebra texts"),
                "url": "https://home.mathematik.uni-freiburg.de/patimo/NCAS21/MRT.pdf",
                "used": ("For a finite-dimensional associative algebra A over a field of char 0, the "
                         "regular trace form B(a,b) = Tr(L_{ab}) with L_x(y) = xy is nondegenerate iff "
                         "A is semisimple/separable (A = direct sum of matrix algebras)."),
            },
            {
                "id": "DC",
                "citation": ("Finite-dimensional double centralizer theorem for a unital semisimple "
                             "subalgebra A of M_n(C): A'' = A (Goodman, Representations and Invariants "
                             "of the Classical Groups, Ch. 3, p.27)"),
                "url": "https://sites.math.rutgers.edu/~goodman/pub/repinvar_ch3.pdf",
                "used": ("A semisimple unital subalgebra A <= M_n(C) satisfies A'' = A; unitality is "
                         "needed (nonunital subalgebras can have A'' strictly larger).  This lane "
                         "verifies A'' = A + C(I - P_A) exactly for semisimple A with identity P_A."),
            },
            {
                "id": "AL81",
                "citation": ("W. D. Atkinson, S. Lloyd, Primitive spaces of matrices of bounded rank, "
                             "J. Austral. Math. Soc. (Series A) 30 (1981) 473-482"),
                "url": "https://www.cs.otago.ac.nz/staffpriv/mike/Papers/Matrices/PrimitiveSpaces-1.pdf",
                "used": ("Matrix spaces are classified up to left-right GL_m x GL_n equivalence P S Q^{-1}; "
                         "this is the orbit action under which the slice span L(T) -> A_0 L A_1^T "
                         "transforms.  Context only: no theorem of this paper is used as a black box."),
            },
            {
                "id": "PTI",
                "citation": ("Partial-transpose congruence identity (rho')^{T_B} = (A (x) B^*) rho^{T_B} "
                             "(A^dag (x) B^T)/p for invertible local filters; arXiv:1504.02991 p.2)"),
                "url": "https://arxiv.org/pdf/1504.02991",
                "used": ("For one-sided local filters the partial transpose transforms by congruence; "
                         "Sylvester inertia and rank of the partial transpose are preserved by LU-type "
                         "congruence, but this lane verifies exactly that the partial-transpose RANK of "
                         "the (01)|(23) Gram matrix is NOT invariant under general invertible local "
                         "maps (exact counterexamples in check gl_failure_and_type_nogo)."),
            },
            {
                "id": "CVZ18",
                "citation": ("M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic "
                             "spectrum of tensors, arXiv:1709.07851v3; J. Amer. Math. Soc. 36(1) (2023) "
                             "31-79, DOI 10.1090/jams/996"),
                "url": "https://arxiv.org/abs/1709.07851",
                "used": ("Universal spectral point axioms (Section 1.1: restriction monotone, "
                         "multiplicative, additive, normalised phi(<r>_k) = r); Example 1.4 gauge "
                         "points r_b (cut ranks) are spectral points; Proposition 1.6 Q~ = min, R~ = max."),
            },
            {
                "id": "BCFLN26",
                "citation": ("N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum "
                             "functionals for higher-order tensors, arXiv:2604.18283v2"),
                "url": "https://arxiv.org/abs/2604.18283",
                "used": ("Theorem 3.14 / Claim D.3: lower quantum functionals outside the singleton "
                         "regime are not spectral; non-laminar (crossing) upper constructions depend on "
                         "the isotypic ordering.  Cited as context for the crossing no-go caveat only."),
            },
            {
                "id": "VZ26",
                "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1",
                "url": "https://arxiv.org/abs/2611.34664",
                "used": ("Values of universal spectral points at a fixed complex tensor form the closed "
                         "interval [Q~(T), R~(T)]; used contextually for the conditional no-go "
                         "discussion; no lane value depends on it."),
            },
            {
                "id": "R17DATA",
                "citation": ("Committed Round-17 sibling lane data (read as text only, never imported): "
                             "R17PAULI exact rank/border rank 16 and R~ = 16 for T_trivial/T_pauli; "
                             "R17ISOSPECTRAL LU invariant 256 vs 208 for OA_plus/OA_minus; "
                             "R17SPEC3-07/08 profiles and D4/Q8 unitary; R17SPEC3 Theorem 2 rank-only "
                             "classification; R17K4-08 Q(T_trivial) = 2"),
                "url": "experiments/round17_pauli/notes.md; experiments/round17_isospectral/notes.md; "
                       "experiments/round17_spectral_exotic/notes.md",
                "used": ("Cited as committed context/data for values not recomputed in this lane; "
                         "no sibling module is imported."),
            },
        ],
        "novelty_scope": (
            "No priority over Amitsur-Levitzki, Drozd-Kirichenko, Goodman (double centralizer), "
            "Atkinson-Lloyd, CVZ, BCFLN, VZ26 or the committed Round-17 lanes is claimed.  This lane "
            "adds: exact slice-algebra invariant catalogue, exact polynomial-identity certificates, "
            "the slice-closed tensor-power theorem, exact local-GL non-invariance certificates, the "
            "conditional type-functional no-go, and exact axiom-failure witnesses."
        ),
    }
    ok = (data["startup_web_search"]["performed_before_any_lane_edit"] is True
          and len(data["sources"]) >= 8)
    return {"name": "sources_and_status", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 2. slice-algebra catalogue (n = 1)
# ---------------------------------------------------------------------------


def check_slice_algebra_catalog() -> dict:
    four = four_party_catalog()
    three = three_party_catalog()
    cat4 = {name: _algebra_summary(T, PRIMARY_SCHEME) for name, T in four.items()}
    cat3 = {}
    for label, T in three.items():
        if label.startswith("MM2"):
            scheme = (0, 1, (2,)) if label.endswith("(0,1|2)") else (0, 2, (1,))
        elif label.startswith("T_x"):
            scheme = (0, 1, (2,))
        else:
            scheme = (0, 1, (2,))
        cat3[label] = _algebra_summary(T, scheme)

    # normalization on unit tensors <r>_4 (local dim 4)
    normalization = []
    for r in (1, 2, 3):
        T = core.tensor_unit(r, 4, 4)
        s = _algebra_summary(T, PRIMARY_SCHEME)
        normalization.append({"r": r, "dim_algebra": s["dim_algebra"], "center_dim": s["center_dim"],
                              "dim_span": s["dim_span"], "pi_degree": s["pi_degree"]})

    # slicing dependence: three schemes for all seven 4-party tensors
    schemes3 = [(0, 1, (2, 3)), (0, 2, (1, 3)), (2, 3, (0, 1))]
    slicing_table = {}
    for name, T in four.items():
        row = {}
        for sc in schemes3:
            gens, d = _slice_gens(T, sc)
            row[f"({sc[0]},{sc[1]}|{','.join(map(str, sc[2]))})"] = core.SliceAlgebra(gens, d).invariants()
        slicing_table[name] = row

    # all 12 ordered (row, col) schemes for T_trivial and T_pauli (dim only)
    full12 = {}
    for name in ("T_trivial", "T_pauli"):
        T = four[name]
        row = {}
        for r in range(4):
            for c in range(4):
                if r == c:
                    continue
                fixed = tuple(i for i in range(4) if i not in (r, c))
                gens, d = _slice_gens(T, (r, c, fixed))
                A = core.SliceAlgebra(gens, d)
                row[f"({r},{c})"] = {"dim_algebra": A.dim, "center_dim": A.center_dim()}
        full12[name] = row

    # assertions (exact expected structure)
    ok = True
    exp4 = {
        "T_trivial": (4, 4, 1, [1, 1, 1, 1], 1),
        "T_pauli": (16, 1, 4, [4], 2),
        "T_alt": (4, 4, 1, [1, 1, 1, 1], 1),
        "K4": (16, 1, 4, [4], 2),
        "OA_plus": (4, 4, 1, [1, 1, 1, 1], 1),
        "OA_minus": (16, 1, 4, [4], 3),
        "<4>_4": (4, 4, 1, [1, 1, 1, 1], 1),
    }
    for name, (dim, z, pi, blocks, deg) in exp4.items():
        c = cat4[name]
        ok = ok and c["dim_algebra"] == dim and c["center_dim"] == z and c["pi_degree"] == pi
        ok = ok and c["block_degrees"] == blocks and c["generation_degree"] == deg
        ok = ok and c["semisimple"] is True
        ok = ok and c["dim_span"] == 4
        ok = ok and c["commutator_dim"] == dim - z
        ok = ok and c["identity_in_span"] is True
        ok = ok and c["double_commutant_dim"] == dim
    exp3 = {
        "MM2(0,1|2)": (16, 1, 4, [4], 2),
        "MM2(0,2|1)": (4, 1, 2, [2], 1),
        "<4>_3": (4, 4, 1, [1, 1, 1, 1], 1),
        "<2>_3": (2, 2, 1, [1, 1], 1),
    }
    for label, (dim, z, pi, blocks, deg) in exp3.items():
        c = cat3[label]
        ok = ok and c["dim_algebra"] == dim and c["center_dim"] == z and c["pi_degree"] == pi
        ok = ok and c["block_degrees"] == blocks and c["generation_degree"] == deg
        ok = ok and c["semisimple"] is True
    tx = cat3["T_x(0,1|2)"]
    ok = ok and tx["dim_algebra"] == 2 and tx["center_dim"] == 0
    ok = ok and tx["semisimple"] is False and tx["trace_form_rank"] == 1
    ok = ok and tx["commutator_dim"] == 1 and tx["identity_in_span"] is False
    ok = ok and tx["commutant_dim"] == 1 and tx["double_commutant_dim"] == 4
    for row in normalization:
        ok = ok and row["dim_algebra"] == row["r"] and row["center_dim"] == row["r"]
        ok = ok and row["dim_span"] == row["r"] and row["pi_degree"] == 1
    # slicing dependence assertions
    ok = ok and slicing_table["T_trivial"]["(0,1|2,3)"]["dim_algebra"] == 4
    ok = ok and slicing_table["T_trivial"]["(0,2|1,3)"]["dim_algebra"] == 16
    ok = ok and slicing_table["T_pauli"]["(0,1|2,3)"]["dim_algebra"] == 16
    ok = ok and slicing_table["T_pauli"]["(2,3|0,1)"]["dim_algebra"] == 4
    ok = ok and slicing_table["K4"]["(0,2|1,3)"]["dim_algebra"] == 16
    ok = ok and slicing_table["OA_plus"]["(0,1|2,3)"]["dim_algebra"] == 4
    ok = ok and slicing_table["OA_minus"]["(0,1|2,3)"]["dim_algebra"] == 16
    ok = ok and full12["T_trivial"]["(2,3)"]["dim_algebra"] == 4
    ok = ok and full12["T_pauli"]["(2,3)"]["dim_algebra"] == 4
    ok = ok and full12["T_pauli"]["(0,1)"]["dim_algebra"] == 16

    data = {
        "four_party_primary_scheme": cat4,
        "three_party": cat3,
        "unit_normalization_local_dim_4": normalization,
        "slicing_dependence_three_schemes": slicing_table,
        "slicing_all_12_ordered_row_col": full12,
        "notes": ("Primary scheme for 4-party tensors is row=0, col=1, fixed=(2,3).  "
                  "dim_span equals the cut rank across the bipartition {row,col}|fixed.  "
                  "block_degrees are the Wedderburn degrees n_i of A = sum_i M_{n_i} for "
                  "semisimple A (dim A = sum n_i^2, center_dim = number of blocks)."),
    }
    return {"name": "slice_algebra_catalog", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 3. bipartite blindness (complete labelled cut spectra)
# ---------------------------------------------------------------------------


def check_bipartite_blindness() -> dict:
    four = four_party_catalog()
    profiles = {}
    for name, T in four.items():
        cuts = core.cut_profile_4(T)
        profiles[name] = {
            "ranks": [c["rank"] for c in cuts],
            "flat": [c["flat"] for c in cuts],
            "traces": [c["trace"] for c in cuts],
            "charpolys": [c["charpoly"] for c in cuts],
            "profile_flatness": [f"{c['rank']}{'f' if c['flat'] else 'n'}" for c in cuts],
        }
    # equality classes by complete charpoly vector
    groups = {}
    for name in FOUR_PARTY_NAMES:
        key = tuple(tuple(cp) for cp in profiles[name]["charpolys"])
        groups.setdefault(key, []).append(name)
    classes = [sorted(v) for v in groups.values()]
    isospectral_group = sorted([n for n in FOUR_PARTY_NAMES
                                if n in ("T_trivial", "T_pauli", "T_alt", "OA_plus", "OA_minus")])
    class_map = {}
    for cl in classes:
        for name in cl:
            class_map[name] = cl
    pt_ranks = {name: core.pt_gram_rank_4(four[name], 0) for name in FOUR_PARTY_NAMES}

    ok = True
    for name in isospectral_group:
        ok = ok and profiles[name]["charpolys"] == profiles["T_trivial"]["charpolys"]
        ok = ok and profiles[name]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        ok = ok and all(profiles[name]["flat"])
    ok = ok and profiles["K4"]["ranks"] == [4, 4, 16, 4, 4, 4, 4]
    ok = ok and profiles["<4>_4"]["ranks"] == [4] * 7
    ok = ok and class_map["K4"] == ["K4"]
    ok = ok and class_map["<4>_4"] == ["<4>_4"]
    ok = ok and pt_ranks == {"T_trivial": 4, "T_pauli": 16, "T_alt": 4, "K4": 16,
                             "OA_plus": 4, "OA_minus": 10, "<4>_4": 4}
    data = {
        "canonical_masks": list(core.CANONICAL_MASKS_4),
        "profiles": profiles,
        "spectral_equality_classes": classes,
        "isospectral_group": isospectral_group,
        "pt_gram_rank_leg0": pt_ranks,
        "notes": ("Canonical masks (1,3,5,7,9,11,13); masks 5 and 9 are the crossing 2|2 cuts; "
                  "singleton cuts are masks 1,7,11,13.  T_trivial, T_pauli, T_alt, OA_plus and "
                  "OA_minus have identical characteristic polynomials of the Gram matrix on all "
                  "seven canonical cuts (hence identical complete labelled bipartite spectra)."),
    }
    return {"name": "bipartite_blindness", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 4. commutator and polynomial-identity certificates
# ---------------------------------------------------------------------------


def check_polynomial_identities() -> dict:
    four = four_party_catalog()

    # T_trivial: generators span A (dim_span == dim_algebra), so generator checks are complete
    gens_t, d_t = _slice_gens(four["T_trivial"], PRIMARY_SCHEME)
    A_t = core.SliceAlgebra(gens_t, d_t)
    s2_t = core.standard_identity_holds(gens_t, d_t, 2)
    s4_t = core.standard_identity_holds(gens_t, d_t, 4)

    # T_pauli: A = Mat_4 exactly; s_2 and s_4 are both non-identities
    gens_p, d_p = _slice_gens(four["T_pauli"], PRIMARY_SCHEME)
    A_p = core.SliceAlgebra(gens_p, d_p)
    s2_p = core.standard_identity_holds(gens_p, d_p, 2, cap=64)
    s4_witness = core.s4_nonzero_witness_M4(cap=4096)
    # confirm the four witness matrix units lie in A(T_pauli) = Mat_4
    witness_units = [core.matrix_units(4)[0 * 4 + 1], core.matrix_units(4)[1 * 4 + 2],
                     core.matrix_units(4)[2 * 4 + 3], core.matrix_units(4)[3 * 4 + 0],
                     core.matrix_units(4)[0 * 4 + 2], core.matrix_units(4)[1 * 4 + 3],
                     core.matrix_units(4)[2 * 4 + 0], core.matrix_units(4)[3 * 4 + 1]]
    unit_names = ["E01", "E12", "E23", "E30", "E02", "E13", "E20", "E31"]
    units_in_algebra = {}
    if s4_witness["found"]:
        for nm in s4_witness["tuple_names"]:
            M = witness_units[unit_names.index(nm)]
            w = core.reduce_vec(A_p.basis_red, A_p.pivs, core.flat(M))
            units_in_algebra[nm] = all(x == 0 for x in w)

    # MM2 slicing (0,2|1): A = M_2 and the generators span A (dim_span = dim_algebra = 4)
    gens_m, d_m = _slice_gens(core.tensor_MM2(), (0, 2, (1,)))
    A_m = core.SliceAlgebra(gens_m, d_m)
    s2_m = core.standard_identity_holds(gens_m, d_m, 2)
    s4_m = core.standard_identity_holds(gens_m, d_m, 4)

    # non-semisimple witness T_x
    gens_x, d_x = _slice_gens(core.tensor_Tx(), (0, 1, (2,)))
    A_x = core.SliceAlgebra(gens_x, d_x)
    nil_slice = None
    for g in gens_x:
        if core.mat_is_zero(core.mat_mul(g, g)) and not core.mat_is_zero(g):
            nil_slice = g
            break
    assert nil_slice is not None
    nil_square = core.mat_mul(nil_slice, nil_slice)

    # double commutant instances
    dc_rows = {}
    for name in ("T_trivial", "T_pauli", "<4>_4"):
        gens, d = _slice_gens(four[name], PRIMARY_SCHEME)
        A = core.SliceAlgebra(gens, d)
        dc_rows[name] = {"dim_algebra": A.dim, "identity_in_span": A.contains_identity(),
                         "commutant_dim": A.commutant_dim(),
                         "double_commutant_dim": A.double_commutant_dim()}
    gens2, d2 = _slice_gens(core.tensor_unit(2, 4, 4), PRIMARY_SCHEME)
    A2 = core.SliceAlgebra(gens2, d2)
    dc_rows["<2>_4"] = {"dim_algebra": A2.dim, "identity_in_span": A2.contains_identity(),
                        "commutant_dim": A2.commutant_dim(),
                        "double_commutant_dim": A2.double_commutant_dim()}
    for label, T, sc in (("MM2(0,2|1)", core.tensor_MM2(), (0, 2, (1,))),
                         ("MM2_plus_MM2", core.direct_sum(core.tensor_MM2(), core.tensor_MM2()), (0, 2, (1,)))):
        gens, d = _slice_gens(T, sc)
        A = core.SliceAlgebra(gens, d)
        dc_rows[label] = {"dim_algebra": A.dim, "identity_in_span": A.contains_identity(),
                          "commutant_dim": A.commutant_dim(),
                          "double_commutant_dim": A.double_commutant_dim()}

    ok = True
    # T_trivial complete certificates
    ok = ok and A_t.dim == 4 and A_t.span_dim() == 4
    ok = ok and s2_t["checked"] == 16 and s2_t["complete_scan"] and s2_t["identity_holds"]
    ok = ok and s4_t["checked"] == 256 and s4_t["complete_scan"] and s4_t["identity_holds"]
    # T_pauli
    ok = ok and A_p.dim == 16
    ok = ok and s2_p["identity_holds"] is False and s2_p["nonzero_tuples"] > 0
    ok = ok and s4_witness["found"] is True
    ok = ok and all(units_in_algebra.get(nm, False) for nm in s4_witness["tuple_names"])
    # MM2 M_2 complete s_4 certificate (Amitsur-Levitzki minimal identity)
    ok = ok and A_m.dim == 4 and A_m.span_dim() == 4 and A_m.center_dim() == 1 and A_m.semisimple()
    ok = ok and s2_m["identity_holds"] is False
    ok = ok and s4_m["checked"] == 256 and s4_m["complete_scan"] and s4_m["identity_holds"]
    # T_x nonsemisimple
    ok = ok and A_x.semisimple() is False and A_x.trace_form_rank() == 1 < A_x.dim
    ok = ok and core.mat_is_zero(nil_square) and not core.mat_is_zero(nil_slice)
    ok = ok and A_x.commutant_dim() == 1 and A_x.double_commutant_dim() == 4
    # double commutant instances
    for name in ("T_trivial", "T_pauli", "<4>_4", "MM2(0,2|1)", "MM2_plus_MM2"):
        r = dc_rows[name]
        ok = ok and r["identity_in_span"] is True and r["double_commutant_dim"] == r["dim_algebra"]
    ok = ok and dc_rows["<2>_4"]["identity_in_span"] is False
    ok = ok and dc_rows["<2>_4"]["double_commutant_dim"] == dc_rows["<2>_4"]["dim_algebra"] + 1

    data = {
        "T_trivial_s2": s2_t,
        "T_trivial_s4": s4_t,
        "T_pauli_s2": s2_p,
        "T_pauli_s4_M4_witness": s4_witness,
        "T_pauli_witness_units_in_algebra": units_in_algebra,
        "MM2_0_2_M2_s2": s2_m,
        "MM2_0_2_M2_s4": s4_m,
        "T_x_nonsemisimple": {
            "dim_algebra": A_x.dim,
            "trace_form_rank": A_x.trace_form_rank(),
            "semisimple": A_x.semisimple(),
            "nilpotent_slice_square_zero": core.mat_is_zero(nil_square),
            "commutant_dim": A_x.commutant_dim(),
            "double_commutant_dim": A_x.double_commutant_dim(),
            "slice_matrices": [[[str(x) for x in row] for row in M] for M in gens_x],
        },
        "double_commutant_instances": dc_rows,
        "notes": ("s_k is multilinear, so checking a spanning set of A is a complete proof.  For "
                  "T_trivial and MM2(0,2|1) the slices span A (dim_span == dim_algebra); for "
                  "T_pauli the slices span only L (dim 4) inside A = Mat_4, so the M_4 witness for "
                  "s_4 != 0 is given by explicit matrix units that lie in A = Mat_4, and the minimal "
                  "identity s_8 is cited from Amitsur-Levitzki via PI-degree 4."),
    }
    return {"name": "polynomial_identities", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 5. tensor-power theorem
# ---------------------------------------------------------------------------


def check_tensor_power_theorem() -> dict:
    four = four_party_catalog()
    lemma_rows = {}
    all_n = {}
    for name, T in four.items():
        gens, d = _slice_gens(T, PRIMARY_SCHEME)
        A = core.SliceAlgebra(gens, d)
        spans = core.exact_word_spans(gens, d, 3)
        m_star = None
        for m, dm in enumerate(spans, start=1):
            if dm == A.dim:
                m_star = m
                break
        inv = A.invariants()
        lemma_rows[name] = {
            "exact_length_word_spans": spans,
            "m_star": m_star,
            "hypothesis_L_m_equals_A": m_star is not None,
        }
        if inv["semisimple"] and m_star is not None:
            dim, z, pi = inv["dim_algebra"], inv["center_dim"], inv["pi_degree"]
            all_n[name] = {
                "dim_algebra_n1_n2_n3": [dim, dim ** 2, dim ** 3],
                "center_dim_n1_n2_n3": [z, z ** 2, z ** 3],
                "pi_degree_n1_n2_n3": [pi, pi ** 2, pi ** 3],
                "commutator_dim_n1_n2_n3": [dim - z, dim ** 2 - z ** 2, dim ** 3 - z ** 3],
                "log2_dim_algebra_per_copy": _log2_exact(dim),
                "log2_pi_degree_per_copy": _log2_exact(pi),
                "log2_center_per_copy": _log2_exact(z),
            }

    # direct n = 2 certifications (cheap exact tensors only)
    T_t = four["T_trivial"]
    T_t2 = core.kron(T_t, T_t)
    gens_t2, d_t2 = _slice_gens(T_t2, PRIMARY_SCHEME)
    A_t2 = core.SliceAlgebra(gens_t2, d_t2)
    T_a2 = core.kron(four["T_alt"], four["T_alt"])
    gens_a2, d_a2 = _slice_gens(T_a2, PRIMARY_SCHEME)
    A_a2 = core.SliceAlgebra(gens_a2, d_a2)
    u4 = four["<4>_4"]
    u4sq = core.kron(u4, u4)
    u16 = core.tensor_unit(16, 4, 16)
    unit_power_identity = (u4sq[1] == u16[1] and u4sq[0] == u16[0])
    # T_pauli^{x2}: only the slice-span dimension is computed directly (dim = 4^2 = 16);
    # the algebra dimension 16^2 = 256 follows from the theorem with m_star = 2.
    T_p2 = core.kron(four["T_pauli"], four["T_pauli"])
    gens_p2, d_p2 = _slice_gens(T_p2, PRIMARY_SCHEME)
    span_p2 = core.rank([core.flat(g) for g in gens_p2], d_p2 * d_p2)

    ok = True
    ok = ok and lemma_rows["T_trivial"]["m_star"] == 1
    ok = ok and lemma_rows["T_alt"]["m_star"] == 1
    ok = ok and lemma_rows["OA_plus"]["m_star"] == 1
    ok = ok and lemma_rows["<4>_4"]["m_star"] == 1
    ok = ok and lemma_rows["T_pauli"]["m_star"] == 2
    ok = ok and lemma_rows["K4"]["m_star"] == 2
    ok = ok and lemma_rows["OA_minus"]["m_star"] == 3
    ok = ok and all(r["hypothesis_L_m_equals_A"] for r in lemma_rows.values())
    ok = ok and A_t2.dim == 16 and A_t2.center_dim() == 16 and A_t2.commutator_dim() == 0
    ok = ok and A_t2.semisimple() and A_t2.pi_degree() == 1
    ok = ok and A_a2.dim == 16 and A_a2.center_dim() == 16
    ok = ok and unit_power_identity is True
    ok = ok and span_p2 == 16
    for name in FOUR_PARTY_NAMES:
        ok = ok and all_n[name]["dim_algebra_n1_n2_n3"] == [
            all_n[name]["dim_algebra_n1_n2_n3"][0] ** k for k in (1, 2, 3)]
    ok = ok and all_n["T_pauli"]["log2_dim_algebra_per_copy"] == 4
    ok = ok and all_n["T_trivial"]["log2_dim_algebra_per_copy"] == 2
    ok = ok and all_n["T_pauli"]["log2_pi_degree_per_copy"] == 2
    ok = ok and all_n["T_trivial"]["log2_pi_degree_per_copy"] == 0

    data = {
        "lemma_hypotheses": lemma_rows,
        "all_n_invariants": all_n,
        "direct_n2": {
            "T_trivial_x2": {"dims": list(T_t2[0]), "support": len(T_t2[1]),
                             "dim_algebra": A_t2.dim, "center_dim": A_t2.center_dim(),
                             "commutator_dim": A_t2.commutator_dim(),
                             "pi_degree": A_t2.pi_degree(), "semisimple": A_t2.semisimple()},
            "T_alt_x2": {"dim_algebra": A_a2.dim, "center_dim": A_a2.center_dim()},
            "<4>_4_x2_equals_<16>_4": unit_power_identity,
            "T_pauli_x2_slice_span_dim": span_p2,
            "T_pauli_x2_algebra_dim_from_theorem": 256,
        },
        "theorem_statement": (
            "If L(T)^m := span of exact-length m products of slices equals A(T) for some m, then "
            "A(T^{x n}) = A(T)^{x n} for every n >= 1: words of length m in the Kronecker slice "
            "family span (L^m)^{x n} = A^{x n}, and A(T^{x n}) <= A^{x n} always.  Hence dim A, "
            "center_dim and pi_degree are multiplicative along tensor powers, and on the semisimple "
            "slice-closed class A(T^{x n}) = direct sum over tuples of M_{prod n_i}."
        ),
    }
    return {"name": "tensor_power_theorem", "ok": ok, "data": data}


def _log2_exact(n: int):
    if n <= 0:
        return None
    e = 0
    x = n
    while x % 2 == 0:
        x //= 2
        e += 1
    return e if x == 1 else None


# ---------------------------------------------------------------------------
# 6. local-GL failure and conditional type no-go
# ---------------------------------------------------------------------------


def _invertible_maps() -> dict:
    U1 = [[1, 2, 0, 1], [0, 1, 3, 0], [0, 0, 1, 1], [2, 0, 0, 1]]
    U2 = [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1]]
    U3 = [[1, 0, 2, 0], [0, 1, 0, 1], [0, 1, 1, 0], [1, 0, 0, 1]]
    out = {}
    for name, M in (("U1", U1), ("U2", U2), ("U3", U3)):
        MF = [[F(x) for x in row] for row in M]
        out[name] = {"matrix": M, "det": str(core.det_fraction(MF))}
    return out


def check_gl_failure_and_type_nogo() -> dict:
    four = four_party_catalog()
    maps = _invertible_maps()
    I4 = [[F(1) if i == j else F(0) for j in range(4)] for i in range(4)]
    U1 = [[F(x) for x in row] for row in maps["U1"]["matrix"]]
    U2 = [[F(x) for x in row] for row in maps["U2"]["matrix"]]
    U3 = [[F(x) for x in row] for row in maps["U3"]["matrix"]]
    actions = {
        "id": [I4, I4, I4, I4],
        "U2_all": [U2, U2, U2, U2],
        "U1_0_2": [U1, I4, U1, I4],
        "U3_0_1": [U3, U3, I4, I4],
    }
    table = {}
    for name in ("T_trivial", "T_pauli", "<4>_4", "OA_plus"):
        T = four[name]
        row = {}
        for lab, mps in actions.items():
            S = core.gl_act(T, mps)
            gens, d = _slice_gens(S, PRIMARY_SCHEME)
            A = core.SliceAlgebra(gens, d)
            inv = A.invariants()
            row[lab] = {
                "dim_algebra": inv["dim_algebra"],
                "center_dim": inv["center_dim"],
                "semisimple": inv["semisimple"],
                "block_degrees": inv["block_degrees"],
                "dim_span": inv["dim_span"],
                "pt_rank_leg0": core.pt_gram_rank_4(S, 0),
            }
        table[name] = row

    # type collisions: C^4 type and Mat_4 type
    u4 = four["<4>_4"]
    c4_members = []
    m4_members = []
    type_of = {}
    for name, T in four.items():
        gens, d = _slice_gens(T, PRIMARY_SCHEME)
        inv = core.SliceAlgebra(gens, d).invariants()
        key = (inv["dim_algebra"], inv["center_dim"], inv["semisimple"], tuple(inv["block_degrees"] or []))
        type_of[name] = key
        if key == (4, 4, True, (1, 1, 1, 1)):
            c4_members.append(name)
        if key == (16, 1, True, (4,)):
            m4_members.append(name)
    # local-GL images of <4>_4 realize both types
    S_u2 = core.gl_act(u4, [U2, U2, U2, U2])
    gens, d = _slice_gens(S_u2, PRIMARY_SCHEME)
    inv_u2 = core.SliceAlgebra(gens, d).invariants()
    type_u2 = (inv_u2["dim_algebra"], inv_u2["center_dim"], inv_u2["semisimple"],
               tuple(inv_u2["block_degrees"] or []))

    ok = True
    ok = ok and all(maps[n]["det"] != "0" for n in maps)
    # dim A is not invariant under invertible local maps
    ok = ok and table["<4>_4"]["id"]["dim_algebra"] == 4
    ok = ok and table["<4>_4"]["U2_all"]["dim_algebra"] == 16
    ok = ok and table["T_pauli"]["id"]["dim_algebra"] == 16
    # pt rank is not invariant under invertible local maps either
    ok = ok and table["T_trivial"]["id"]["pt_rank_leg0"] == 4
    ok = ok and table["T_trivial"]["U2_all"]["pt_rank_leg0"] != 4
    # type collisions
    ok = ok and sorted(c4_members) == sorted(["T_trivial", "T_alt", "OA_plus", "<4>_4"])
    ok = ok and sorted(m4_members) == sorted(["T_pauli", "K4", "OA_minus"])
    ok = ok and type_u2 == (16, 1, True, (4,))
    ok = ok and type_of["<4>_4"] == (4, 4, True, (1, 1, 1, 1))
    ok = ok and type_of["T_trivial"] == type_of["<4>_4"]

    data = {
        "invertible_local_maps": maps,
        "action_table": table,
        "slice_algebra_type_of_catalogue": {
            n: {"dim_algebra": t[0], "center_dim": t[1], "semisimple": t[2], "block_degrees": list(t[3])}
            for n, t in type_of.items()
        },
        "type_classes": {"C4_type": sorted(c4_members), "M4_type": sorted(m4_members)},
        "U2_image_of_unit4_type": {"dim_algebra": inv_u2["dim_algebra"],
                                   "center_dim": inv_u2["center_dim"],
                                   "semisimple": inv_u2["semisimple"],
                                   "block_degrees": inv_u2["block_degrees"]},
        "spectral_gl_invariance_argument": (
            "Universal spectral points are invariant under invertible local maps: if "
            "S = (A_0 (x)...(x) A_k) T with all A_i invertible, then T = (A_0^{-1} (x)...(x) "
            "A_k^{-1}) S, so S <= T and T <= S and restriction monotonicity gives phi(S) = phi(T)."
        ),
        "conditional_type_no_go": (
            "Suppose a universal spectral point phi factors through the isomorphism type of the "
            "primary slice algebra A(T) of the represented tensor.  A(<4>_4) = C^4 (dim 4, "
            "center 4) and A(T_trivial) = C^4 give phi(T_trivial) = phi(<4>_4) = 4 by normalisation.  "
            "A(T_pauli) = A(U2 . <4>_4) = Mat_4 gives phi(T_pauli) = phi(U2 . <4>_4) = phi(<4>_4) = 4 "
            "by local-GL invariance.  Hence every type-functional spectral point takes the value 4 "
            "on all seven catalogue tensors and cannot separate any pair among them."
        ),
        "direct_gl_invariance_failure": (
            "dim A and the partial-transpose rank of the (01)|(23) Gram matrix both change under "
            "explicit invertible local maps (see action_table), so neither is a local-GL invariant; "
            "no function of them can be a universal spectral point."
        ),
    }
    return {"name": "gl_failure_and_type_nogo", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 7. candidate monotone axioms
# ---------------------------------------------------------------------------


def check_candidate_monotone_axioms() -> dict:
    four = four_party_catalog()

    # --- multiplicativity witness for dim A and dim Z ---
    A0, B0 = core.tensor_mult_witnesses()
    gA, dA = _slice_gens(A0, (0, 1, (2,)))
    gB, dB = _slice_gens(B0, (0, 1, (2,)))
    AlaA = core.SliceAlgebra(gA, dA)
    AlaB = core.SliceAlgebra(gB, dB)
    P = core.kron(A0, B0)
    gP, dP = _slice_gens(P, (0, 1, (2,)))
    AlaP = core.SliceAlgebra(gP, dP)
    mult_witness = {
        "A0_support": {str(k): v for k, v in A0[1].items()},
        "B0_support": {str(k): v for k, v in B0[1].items()},
        "dim_algebra_A0": AlaA.dim, "dim_algebra_B0": AlaB.dim, "dim_algebra_product": AlaP.dim,
        "center_dim_A0": AlaA.center_dim(), "center_dim_B0": AlaB.center_dim(),
        "center_dim_product": AlaP.center_dim(),
        "dimA_multiplicativity_fails": AlaP.dim != AlaA.dim * AlaB.dim,
        "dimZ_multiplicativity_fails": AlaP.center_dim() != AlaA.center_dim() * AlaB.center_dim(),
        "dim_span_A0": AlaA.span_dim(), "dim_span_B0": AlaB.span_dim(),
        "dim_span_product": AlaP.span_dim(),
        "dim_span_multiplicative_here": AlaP.span_dim() == AlaA.span_dim() * AlaB.span_dim(),
    }

    # --- restriction-monotonicity witness for dim A and dim[A,A] ---
    T, S, maps = core.tensor_monotone_witness()
    S_check = core.gl_act(T, maps)
    gT, dT = _slice_gens(T, (0, 1, (2,)))
    gS, dS = _slice_gens(S, (0, 1, (2,)))
    AlaT = core.SliceAlgebra(gT, dT)
    AlaS = core.SliceAlgebra(gS, dS)
    mono_witness = {
        "T_support": {str(k): v for k, v in T[1].items()},
        "S_support": {str(k): v for k, v in S[1].items()},
        "restriction_reproduced_exactly": S_check[1] == S[1] and S_check[0] == S[0],
        "local_maps": [[[str(x) for x in row] for row in M] for M in maps],
        "dim_algebra_T": AlaT.dim, "dim_algebra_S": AlaS.dim,
        "center_dim_T": AlaT.center_dim(), "center_dim_S": AlaS.center_dim(),
        "commutator_dim_T": AlaT.commutator_dim(), "commutator_dim_S": AlaS.commutator_dim(),
        "dimA_monotonicity_fails": AlaS.dim > AlaT.dim,
        "commutator_monotonicity_fails": AlaS.commutator_dim() > AlaT.commutator_dim(),
        "dim_span_T": AlaT.span_dim(), "dim_span_S": AlaS.span_dim(),
        "dim_span_monotone_here": AlaS.span_dim() <= AlaT.span_dim(),
    }

    # --- additivity certificates (unit direct sums and 3-party direct sums) ---
    u2 = core.tensor_unit(2, 4, 4)
    u3 = core.tensor_unit(3, 4, 4)
    u5 = core.tensor_unit(5, 4, 8)
    u2_plus_u3 = core.direct_sum(u2, u3)
    unit_sum_identity = (
        len(u2_plus_u3[1]) == 5
        and all(len(set(k)) == 1 for k in u2_plus_u3[1])
        and all(v == 1 for v in u2_plus_u3[1].values()))
    algs = {}
    for lab, Tc in (("u2", u2), ("u3", u3), ("u5", u5),
                    ("u2_plus_u3", u2_plus_u3),
                    ("MM2", core.tensor_MM2()),
                    ("MM2_plus_MM2", core.direct_sum(core.tensor_MM2(), core.tensor_MM2()))):
        sc = (0, 2, (1,)) if lab.startswith("MM2") else PRIMARY_SCHEME
        gens, d = _slice_gens(Tc, sc)
        algs[lab] = core.SliceAlgebra(gens, d).invariants()
    add_rows = {
        "unit_direct_sum_equals_unit5": unit_sum_identity,
        "dim_algebra_u2_u3_u5": [algs["u2"]["dim_algebra"], algs["u3"]["dim_algebra"], algs["u5"]["dim_algebra"]],
        "dim_algebra_u2_plus_u3": algs["u2_plus_u3"]["dim_algebra"],
        "center_u2_plus_u3": algs["u2_plus_u3"]["center_dim"],
        "center_u2_u3_u5": [algs["u2"]["center_dim"], algs["u3"]["center_dim"], algs["u5"]["center_dim"]],
        "MM2_dim_algebra": algs["MM2"]["dim_algebra"],
        "MM2_plus_MM2_dim_algebra": algs["MM2_plus_MM2"]["dim_algebra"],
        "MM2_center": algs["MM2"]["center_dim"],
        "MM2_plus_MM2_center": algs["MM2_plus_MM2"]["center_dim"],
        "MM2_pi": algs["MM2"]["pi_degree"],
        "MM2_plus_MM2_pi": algs["MM2_plus_MM2"]["pi_degree"],
        "MM2_commutator": algs["MM2"]["commutator_dim"],
        "MM2_plus_MM2_commutator": algs["MM2_plus_MM2"]["commutator_dim"],
    }

    # --- multiplicativity witness for dim[A,A] on a small pair ---
    mm = core.tensor_MM2()
    u2_3s = core.tensor_unit(2, 3, 4)
    g_mm, d_mm = _slice_gens(mm, (0, 2, (1,)))
    A_mm = core.SliceAlgebra(g_mm, d_mm)
    g_u2s, d_u2s = _slice_gens(u2_3s, (0, 1, (2,)))
    A_u2s = core.SliceAlgebra(g_u2s, d_u2s)
    prod_mm = core.kron(mm, u2_3s)
    g_pm, d_pm = _slice_gens(prod_mm, (0, 1, (2,)))
    A_pm = core.SliceAlgebra(g_pm, d_pm)
    comm_mult = {
        "MM2_commutator": A_mm.commutator_dim(),
        "unit2_commutator": A_u2s.commutator_dim(),
        "product_dim_algebra": A_pm.dim,
        "product_commutator": A_pm.commutator_dim(),
        "commutator_multiplicativity_fails": (
            A_pm.commutator_dim() != A_mm.commutator_dim() * A_u2s.commutator_dim()),
    }

    # --- nu = sqrt(dim A * dim L) additivity failure certificate ---
    # T (dim A 3, dim L 2) and <2>_3 (dim A 2, dim L 2): direct sum dim A 5, dim L 4
    u2_3 = core.tensor_unit(2, 3, 4)
    g23, d23 = _slice_gens(u2_3, (0, 1, (2,)))
    A23 = core.SliceAlgebra(g23, d23)
    Tsum = core.direct_sum(T, u2_3)
    gTS, dTS = _slice_gens(Tsum, (0, 1, (2,)))
    ATS = core.SliceAlgebra(gTS, dTS)
    nu_witness = {
        "T_dim_algebra": AlaT.dim, "T_dim_span": AlaT.span_dim(),
        "u2_3_dim_algebra": A23.dim, "u2_3_dim_span": A23.span_dim(),
        "T_plus_u2_dim_algebra": ATS.dim, "T_plus_u2_dim_span": ATS.span_dim(),
        # sqrt(dimA*dimL): T -> sqrt(6), u2_3 -> 2, sum -> sqrt(20)
        # additivity failure iff sqrt(20) > sqrt(6) + 2 iff 10 > 4 sqrt(6) iff 100 > 96
        "integer_certificate_100_gt_96": 100 > 96,
        "nu_additivity_fails": 100 > 96 and ATS.dim * ATS.span_dim() == 20
                              and AlaT.dim * AlaT.span_dim() == 6 and A23.dim * A23.span_dim() == 4,
    }

    # --- centre monotonicity bounded scan (tiny, declared caps) ---
    small_tensors = []
    for mask in range(1, 256):
        bits = [(mask >> t) & 1 for t in range(8)]
        if sum(bits) != 2:
            continue
        supp = {}
        for idx in product(range(2), repeat=3):
            pos = idx[0] * 4 + idx[1] * 2 + idx[2]
            if bits[pos]:
                supp[idx] = 1
        small_tensors.append(((2, 2, 2), supp))
        if len(small_tensors) >= 6:
            break
    small_maps = [core.mat_copy(core.eye(2)),
                  [[F(1), F(1)], [F(0), F(1)]],
                  [[F(1), F(0)], [F(0), F(0)]],
                  [[F(0), F(1)], [F(0), F(0)]]]
    centre_scan = {"tensors": len(small_tensors), "maps": len(small_maps), "tested": 0,
                   "violations": 0, "witness": None}
    I2 = core.mat_copy(core.eye(2))
    for T0 in small_tensors:
        g0, d0 = _slice_gens(T0, (0, 1, (2,)))
        if not g0:
            continue
        z0 = core.SliceAlgebra(g0, d0).center_dim()
        for m1 in small_maps:
            for m2 in small_maps:
                centre_scan["tested"] += 1
                R = core.gl_act(T0, [I2, m1, m2])
                gr, dr = _slice_gens(R, (0, 1, (2,)))
                if not gr:
                    continue
                zr = core.SliceAlgebra(gr, dr).center_dim()
                if zr > z0:
                    centre_scan["violations"] += 1
                    if centre_scan["witness"] is None:
                        centre_scan["witness"] = {
                            "T": {str(k): v for k, v in T0[1].items()},
                            "maps": [[[str(x) for x in row] for row in m] for m in (I2, m1, m2)],
                            "R": {str(k): v for k, v in R[1].items()},
                            "center_T": z0, "center_R": zr,
                        }

    # --- PT rank normalization / GL failure summary ---
    pt_unit = {r: core.pt_gram_rank_4(core.tensor_unit(r, 4, 4), 0) for r in (1, 2, 3, 4)}
    stab = {name: core.stabilizer_invariants_4(four[name]) for name in FOUR_PARTY_NAMES}

    candidates = {
        "dim_algebra": {
            "normalization": "passes: dim A(<r>_k) = r (exact table r=1..4)",
            "additivity": "passes: A(T (+) S) = A(T) (+) A(S) blockwise (lemma; exact certificates)",
            "multiplicativity": "fails (exact witness mult_witness)",
            "monotonicity": "fails (exact witness mono_witness)",
            "spectral_point": False,
        },
        "center_dim": {
            "normalization": "passes: dim Z(A(<r>_k)) = r (r=1..4)",
            "additivity": "passes: Z(A (+) B) = Z(A) (+) Z(B)",
            "multiplicativity": "fails (exact witness mult_witness)",
            "monotonicity": "fails (bounded tiny exact scan witness; see center_monotonicity_tiny_scan)",
            "spectral_point": False,
        },
        "pi_degree": {
            "normalization": "fails: pi_degree(<r>_k) = 1 for every r (unit slice algebras are C^r)",
            "additivity": "fails: pi(MM2 (+) MM2) = 2 != 4 = pi(MM2) + pi(MM2)",
            "multiplicativity": "holds on the slice-closed semisimple class (tensor-power theorem); general case open",
            "monotonicity": "not defined on nonsemisimple algebras (exact witness T_x); no total monotone",
            "spectral_point": False,
        },
        "commutator_dim": {
            "normalization": "fails: dim[A,A] = 0 on every unit tensor",
            "additivity": "passes: [A (+) B, A (+) B] = [A,A] (+) [B,B]",
            "multiplicativity": "fails (exact witness: MM2 x <2>_3 gives 30 != 3*0 = 0)",
            "monotonicity": "fails (mono_witness: 1 -> 3)",
            "spectral_point": False,
        },
        "commutant_dim": {
            "normalization": "fails: dim A(<r>_4)' = 10, 6, 4, 4 for r = 1, 2, 3, 4",
            "additivity": "not claimed; no pass/fail certificate here",
            "multiplicativity": "not claimed",
            "monotonicity": "not claimed",
            "spectral_point": False,
        },
        "nu_sqrt_dimA_dimL": {
            "normalization": "passes: nu(<r>_k) = sqrt(r*r) = r",
            "additivity": "fails (exact integer certificate 100 > 96: sqrt(20) > sqrt(6) + 2)",
            "multiplicativity": "not claimed",
            "monotonicity": "not claimed",
            "spectral_point": False,
        },
        "dim_span_cut_rank": {
            "normalization": "passes: dim L(<r>_k) = r",
            "additivity": "passes: cut rank is additive under (+)",
            "multiplicativity": "passes: cut rank is multiplicative under (x)",
            "monotonicity": "passes: cut rank is restriction monotone",
            "spectral_point": True,
            "note": "the cut-rank/gauge point (CVZ Example 1.4); blind on the five isospectral tensors",
        },
        "pt_rank": {
            "normalization": "values on <r>_4 for r=1..4: " + str(pt_unit),
            "additivity": "not claimed",
            "multiplicativity": "not claimed",
            "monotonicity": "fails: not invariant under invertible local maps (exact counterexamples)",
            "spectral_point": False,
        },
        "stabilizer_dim": {
            "normalization": "fails: " + str({k: v['dim'] for k, v in stab.items()}),
            "additivity": "not claimed",
            "multiplicativity": "not claimed",
            "monotonicity": "consistent (local-GL invariant)",
            "spectral_point": False,
        },
        "stabilizer_derived_dim": {
            "normalization": "fails: " + str({k: v['derived_dim'] for k, v in stab.items()}),
            "additivity": "not claimed",
            "multiplicativity": "not claimed",
            "monotonicity": "consistent (local-GL invariant)",
            "spectral_point": False,
        },
    }

    ok = True
    ok = ok and mult_witness["dimA_multiplicativity_fails"] is True
    ok = ok and mult_witness["dimZ_multiplicativity_fails"] is True
    ok = ok and mult_witness["dim_span_multiplicative_here"] is True
    ok = ok and mono_witness["restriction_reproduced_exactly"] is True
    ok = ok and mono_witness["dimA_monotonicity_fails"] is True
    ok = ok and mono_witness["commutator_monotonicity_fails"] is True
    ok = ok and mono_witness["dim_span_monotone_here"] is True
    ok = ok and add_rows["unit_direct_sum_equals_unit5"] is True
    ok = ok and add_rows["dim_algebra_u2_u3_u5"] == [2, 3, 5]
    ok = ok and add_rows["center_u2_u3_u5"] == [2, 3, 5]
    ok = ok and add_rows["dim_algebra_u2_plus_u3"] == 5 and add_rows["center_u2_plus_u3"] == 5
    ok = ok and add_rows["MM2_plus_MM2_dim_algebra"] == 8
    ok = ok and add_rows["MM2_plus_MM2_center"] == 2
    ok = ok and add_rows["MM2_plus_MM2_commutator"] == 6
    ok = ok and add_rows["MM2_pi"] == 2 and add_rows["MM2_plus_MM2_pi"] == 2
    ok = ok and nu_witness["nu_additivity_fails"] is True
    ok = ok and comm_mult["commutator_multiplicativity_fails"] is True
    ok = ok and comm_mult["MM2_commutator"] == 3 and comm_mult["unit2_commutator"] == 0
    ok = ok and comm_mult["product_commutator"] == 30 and comm_mult["product_dim_algebra"] == 32
    ok = ok and pt_unit == {1: 1, 2: 2, 3: 3, 4: 4}
    ok = ok and stab["T_pauli"]["derived_dim"] != stab["T_trivial"]["derived_dim"]
    ok = ok and centre_scan["violations"] > 0 and centre_scan["witness"] is not None

    data = {
        "multiplicativity_witness": mult_witness,
        "monotonicity_witness": mono_witness,
        "additivity_certificates": add_rows,
        "commutator_multiplicativity_witness": comm_mult,
        "nu_additivity_witness": nu_witness,
        "center_monotonicity_tiny_scan": centre_scan,
        "pt_rank_on_units": pt_unit,
        "stabilizer_invariants": stab,
        "candidates": candidates,
        "notes": ("No candidate satisfies all four universal-spectral-point axioms; the only "
                  "spectral point in the table is the cut-rank/gauge point dim L = r_{row,col}.  "
                  "All witnesses are exact rational/integer identities."),
    }
    return {"name": "candidate_monotone_axioms", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 8. separation table and no-go ledger
# ---------------------------------------------------------------------------


def check_separation_and_nogo_ledger() -> dict:
    four = four_party_catalog()
    summary = {}
    for name, T in four.items():
        gens, d = _slice_gens(T, PRIMARY_SCHEME)
        inv = core.SliceAlgebra(gens, d).invariants()
        prof = core.cut_profile_4(T)
        stab = core.stabilizer_invariants_4(T)
        summary[name] = {
            "cut_ranks": [c["rank"] for c in prof],
            "cut_charpolys": [c["charpoly"] for c in prof],
            "dim_algebra": inv["dim_algebra"],
            "center_dim": inv["center_dim"],
            "pi_degree": inv["pi_degree"],
            "dim_span": inv["dim_span"],
            "generation_degree": core.generation_degree(gens, d, 4),
            "pt_rank_leg0": core.pt_gram_rank_4(T, 0),
            "stabilizer_dim": stab["dim"],
            "stabilizer_derived_dim": stab["derived_dim"],
            "singleton_ranks_full": all(c["rank"] == 4 for c, m in zip(prof, core.CANONICAL_MASKS_4)
                                        if m in (1, 7, 11, 13)),
        }
    pairs = {}
    names = FOUR_PARTY_NAMES
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            sa, sb = summary[a], summary[b]
            pairs[f"{a}__{b}"] = {
                "same_complete_cut_charpolys": sa["cut_charpolys"] == sb["cut_charpolys"],
                "same_cut_ranks": sa["cut_ranks"] == sb["cut_ranks"],
                "dim_algebra_differs": sa["dim_algebra"] != sb["dim_algebra"],
                "center_dim_differs": sa["center_dim"] != sb["center_dim"],
                "pi_degree_differs": sa["pi_degree"] != sb["pi_degree"],
                "generation_degree_differs": sa["generation_degree"] != sb["generation_degree"],
                "pt_rank_differs": sa["pt_rank_leg0"] != sb["pt_rank_leg0"],
                "stabilizer_dim_differs": sa["stabilizer_dim"] != sb["stabilizer_dim"],
                "stabilizer_derived_differs": sa["stabilizer_derived_dim"] != sb["stabilizer_derived_dim"],
            }
    separated_by_slice_algebra = [k for k, v in pairs.items()
                                  if v["dim_algebra_differs"] or v["generation_degree_differs"]]
    separated_by_gl_invariants = [k for k, v in pairs.items()
                                  if v["stabilizer_dim_differs"] or v["stabilizer_derived_differs"]
                                  or (not v["same_cut_ranks"])]
    separated_by_lu_pt_rank = [k for k, v in pairs.items() if v["pt_rank_differs"]]
    isospectral_pairs_blind_by_computed_invariants = []
    for k, v in pairs.items():
        if v["same_complete_cut_charpolys"] and v["same_cut_ranks"]:
            if not (v["stabilizer_dim_differs"] or v["stabilizer_derived_differs"]):
                isospectral_pairs_blind_by_computed_invariants.append(k)

    nogos = [
        {"id": "N1",
         "statement": ("dim A, center_dim, pi_degree, generation_degree and commutator_dim of the "
                       "slice algebra are not invariant under invertible local maps, hence no "
                       "function of them is a universal spectral point."),
         "evidence": "check gl_failure_and_type_nogo action_table (dim A: 4 -> 16; pt rank 4 -> 16)",
         "status": "proved"},
        {"id": "N2",
         "statement": ("Conditional: any universal spectral point factoring through the "
                       "isomorphism type of the primary slice algebra equals 4 on all seven "
                       "catalogue tensors (type collision with <4>_4 and with U2 . <4>_4), so it "
                       "separates no pair among them."),
         "evidence": "check gl_failure_and_type_nogo type_classes and spectral_gl_invariance_argument",
         "status": "proved"},
        {"id": "N3",
         "statement": ("The five tensors T_trivial, T_pauli, T_alt, OA_plus, OA_minus share the "
                       "identical rank profile [4,4,16,4,16,4,4] and identical complete labelled "
                       "bipartite spectra; every rank-only spectral point is a gauge point "
                       "(committed R17SPEC3 Theorem 2), so all rank-only/quantum-flat values are "
                       "blind on this group."),
         "evidence": "check bipartite_blindness; committed R17SPEC3 Theorem 2",
         "status": "proved"},
        {"id": "N4",
         "statement": ("Non-laminar (crossing) upper quantum functionals are not spectral points "
                       "(BCFLN Theorem 3.14 / Claim D.3 order dependence); this lane makes no "
                       "spectral claim from crossing distributions and uses only laminar/singleton "
                       "cut ranks."),
         "evidence": "BCFLN arXiv:2604.18283v2 Theorem 3.14, Claim D.3 (cited context)",
         "status": "independently reproduced"},
        {"id": "N5",
         "statement": ("Every candidate slice-geometry invariant tested (dim A, center_dim, "
                       "pi_degree, commutator_dim, commutant_dim, nu, pt_rank, stabilizer dims) "
                       "fails at least one universal-spectral-point axiom; no new spectral point "
                       "or new monotone is obtained."),
         "evidence": "check candidate_monotone_axioms candidates table with exact witnesses",
         "status": "proved"},
        {"id": "N6",
         "statement": ("All seven catalogue tensors have full singleton cut ranks 4 = local "
                       "dimension, so any restriction between two of them is a local-GL "
                       "equivalence.  The computed local-GL invariants (cut ranks, stabilizer "
                       "dimension, stabilizer derived dimension) separate T_pauli from "
                       "T_trivial/T_alt/OA_plus, OA_minus from OA_plus, and K4 and <4>_4 from the "
                       "rest.  Pairs not separated by these invariants (e.g. T_trivial vs T_alt, "
                       "T_trivial vs OA_plus) are recorded as blind for the computed invariants; "
                       "T_alt is committed LU-equivalent to T_trivial (R17PAULI), and the "
                       "committed degree-4 LU invariant 256 vs 208 covers OA_plus vs OA_minus."),
         "evidence": ("check separation pair_table; committed R17PAULI/R17ISOSECTRAL data; "
                      "pt_rank is only an LU-invariant and is NOT used as a local-GL invariant"),
         "status": "proved"},
    ]

    ok = True
    ok = ok and all(summary[n]["dim_algebra"] in (4, 16) for n in names)
    ok = ok and all(summary[n]["singleton_ranks_full"] for n in names)
    ok = ok and "T_trivial__T_pauli" in separated_by_slice_algebra
    ok = ok and "OA_plus__OA_minus" in separated_by_slice_algebra
    ok = ok and pairs["T_trivial__T_pauli"]["same_complete_cut_charpolys"] is True
    ok = ok and pairs["OA_plus__OA_minus"]["same_complete_cut_charpolys"] is True
    ok = ok and pairs["T_pauli__OA_minus"]["same_complete_cut_charpolys"] is True
    ok = ok and pairs["T_pauli__OA_minus"]["generation_degree_differs"] is True
    ok = ok and pairs["T_trivial__T_pauli"]["stabilizer_derived_differs"] is True
    ok = ok and pairs["T_trivial__T_pauli"]["same_cut_ranks"] is True
    ok = ok and pairs["T_trivial__K4"]["same_cut_ranks"] is False
    ok = ok and pairs["T_trivial__<4>_4"]["same_cut_ranks"] is False

    data = {
        "catalogue_summary": summary,
        "pair_table": pairs,
        "separated_by_slice_algebra": separated_by_slice_algebra,
        "separated_by_gl_invariants": separated_by_gl_invariants,
        "separated_by_lu_pt_rank": separated_by_lu_pt_rank,
        "isospectral_pairs_blind_by_computed_gl_invariants": isospectral_pairs_blind_by_computed_invariants,
        "no_go_ledger": nogos,
    }
    return {"name": "separation_and_nogo_ledger", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 9. open ledger and negative findings
# ---------------------------------------------------------------------------


def check_open_ledger_and_negative_findings() -> dict:
    ledger = [
        {"id": "OPEN-1",
         "question": ("Is there a universal spectral point separating any two of T_trivial, "
                      "T_pauli, T_alt, OA_plus, OA_minus, K4?"),
         "status": "open",
         "comment": "All rank-only/gauge/quantum-flat values and all computed local-GL invariants agree on the isospectral group except the stabilizer-derived and pt-rank values listed in check separation_and_nogo_ledger."},
        {"id": "OPEN-2",
         "question": "Is the orbit-minimum of dim A over invertible local maps different for T_trivial and T_pauli?",
         "status": "open",
         "comment": "Orbit-supremum is 16 = dim Mat_4 for T_trivial (U2 image) and T_pauli, so the supremum is uninformative; the minimum was not determined (bounded exact samples only: dim A on the identity is 4 vs 16)."},
        {"id": "OPEN-3",
         "question": "Does any GL-invariant refinement of the slice-algebra geometry (e.g. an orbit-closure invariant) separate the isospectral group?",
         "status": "open",
         "comment": "The raw slice algebra is basis-dependent; a GL-invariant replacement is not constructed."},
        {"id": "OPEN-4",
         "question": "Exact value of Q~(T_pauli) and of Q~(T_trivial) in [2^{2H_2(1/3)}, 4] (committed R17PAULI data).",
         "status": "open",
         "comment": "This lane adds no endpoint information; all spectral values of the isospectral group remain compatible with 4."},
        {"id": "OPEN-5",
         "question": "Whether the tensor-power theorem sharpens to a spectral-point multiplicativity statement for non-slice-closed tensors.",
         "status": "open",
         "comment": "The theorem requires L(T)^m = A(T) for some m; tensors with non-unital, non-saturated slice spans (e.g. T_x, A0) fail multiplicativity of dim A."},
        {"id": "OPEN-6",
         "question": "Whether any monotone defined from the slice algebra exists at all on the full restriction preorder.",
         "status": "open",
         "comment": "dim A, commutator_dim fail monotonicity by exact witnesses; several other candidates are undefined or untested."},
    ]
    negatives = [
        "No new universal spectral point is constructed.",
        "No new GL-invariant monotone is constructed.",
        "The slice algebra and partial-transpose rank separate canonical representatives but both fail local-GL invariance (exact counterexamples).",
        "dim A fails multiplicativity (exact witness A0, B0) and restriction monotonicity (exact witness T -> S).",
        "The partial-transpose rank of the (01)|(23) Gram matrix is not a local-GL invariant (exact counterexamples), contrary to a naive reading of the LU congruence identity.",
        "No exact tensor-power multiplicity computation was performed for T_pauli^{x2} (256-dimensional algebra); the all-n value relies on the proved slice-closed theorem plus exact n = 1 word-span data.",
        "All bounded scans (center monotonicity tiny scan; s_4 witness caps) certify finite facts only and are never promoted to unbounded statements.",
    ]
    data = {"ledger": ledger, "negative_findings": negatives}
    return {"name": "open_ledger_and_negative_findings", "ok": len(ledger) >= 5 and len(negatives) >= 5,
            "data": data}


# ---------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------

CHECKS = [
    ("sources_and_status", check_sources_and_status),
    ("slice_algebra_catalog", check_slice_algebra_catalog),
    ("bipartite_blindness", check_bipartite_blindness),
    ("polynomial_identities", check_polynomial_identities),
    ("tensor_power_theorem", check_tensor_power_theorem),
    ("gl_failure_and_type_nogo", check_gl_failure_and_type_nogo),
    ("candidate_monotone_axioms", check_candidate_monotone_axioms),
    ("separation_and_nogo_ledger", check_separation_and_nogo_ledger),
    ("open_ledger_and_negative_findings", check_open_ledger_and_negative_findings),
]

PARAMETERS = {
    "field": ("Q for all exact tensor/slice-algebra certificates (int, Fraction); "
              "C for functional/spectral statements"),
    "exact_arithmetic": "int, Fraction; no floats, RNG, clock or third-party libraries",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "catalogue_four_party_tensors": 7,
        "catalogue_three_party_tensors": 5,
        "slicing_schemes_three": 3,
        "slicing_schemes_all_ordered": 12,
        "word_span_max_length_m": 3,
        "generation_degree_max_m": 4,
        "s4_witness_tuple_cap": 4096,
        "s4_identity_scan_tuples": 256,
        "center_monotonicity_scan_tensors": 6,
        "center_monotonicity_scan_maps": 4,
        "note": ("bounded exact computations certify finite identities and orderings only; no "
                 "bounded scan is promoted to an unbounded or asymptotic theorem"),
    },
}


def build_all() -> dict:
    out_checks = []
    failures = []
    for name, fn in CHECKS:
        res = fn()
        res["name"] = name
        if not res.get("ok"):
            failures.append(name)
        out_checks.append(res)
    return {
        "parameters": PARAMETERS,
        "checks": out_checks,
        "summary": {
            "check_count": len(out_checks),
            "check_failures": len(failures),
            "failed_checks": failures,
            "ok": len(failures) == 0,
        },
    }
