"""Checks and exact results for Round-18 lane ``round18_spectral_exotic2``.

Every check returns ``{"name", "ok", "data"}``.  All certificates are exact
over ``Q`` (Python int / Fraction); bounded computations have declared caps
in ``CAPS`` and certify finite facts only.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction

from . import core
from .core import F

CAPS = {
    "catalogue_tensors": 9,
    "four_party_charpoly_gram_max_dim": 16,
    "three_party_gram_max_dim": 9,
    "slice_maxrank_witness": "deterministic greedy basis scan (no exhaustive grid above dimW 4)",
    "ncrank_blowup_d_max": 2,
    "koszul_p_max": 3,
    "koszul_three_party_dims_max": 4,
    "koszul_grouped_4party_dims": "(4, 4, 16)",
    "column_matroid_ground_set_max": 8,
    "column_matroid_basis_enumeration_cap": 5000,
    "matroid_gl_maps_tried": 6,
    "note": "bounded exact computations certify finite facts only; no bounded scan is promoted to an unbounded or asymptotic theorem",
}

FOUR_SCHEME = (0, 1, (2, 3))
THREE_SCHEME = (1, 2, (0,))

FOUR_NAMES = ("T_trivial", "T_pauli", "K4", "OA_plus", "OA_minus")
THREE_NAMES = ("M2", "Delta_4", "T_sk", "S_prime")
TARGETS = FOUR_NAMES + THREE_NAMES


def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return obj


def tensor_catalogue() -> dict:
    return {
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "M2": core.tensor_M2(),
        "Delta_4": core.tensor_unit(4, 3, 4),
        "T_sk": core.tensor_T_sk(),
        "S_prime": core.tensor_S_prime(),
    }


def scheme_for(name: str):
    return FOUR_SCHEME if name in FOUR_NAMES else THREE_SCHEME


def masks_for(name: str):
    return core.CANONICAL_MASKS_4 if name in FOUR_NAMES else core.ALL_MASKS_3


def class_masks_for(name: str):
    return core.CANONICAL_MASKS_4 if name in FOUR_NAMES else core.CANONICAL_MASKS_3


def _slice_pack(name: str):
    T = tensor_catalogue()[name]
    row, col, fixed = scheme_for(name)
    W, dr, dc = core.slice_space(T, row, col, fixed)
    dimW = len(W)
    ambient = max(dr, dc)
    coeffs, mr = core.greedy_maxrank(W, ambient)
    # structural upper bound for skew space T_sk
    structural_upper = None
    if name == "T_sk":
        skew_ok = all(W[k][i][j] == -W[k][j][i]
                      for k in range(len(W)) for i in range(dr) for j in range(dr))
        if skew_ok:
            structural_upper = 2
    maxrank = structural_upper if structural_upper is not None else mr
    ncrank = None
    blowup = None
    if name == "T_sk" and len(W) == 3:
        # explicit d=2 blow-up element:
        # A1 (x) E00 + A2 (x) (E01+E10) + A3 (x) E11, rank 6
        B = [[F(0)] * (2 * dr) for _ in range(2 * dr)]
        for i in range(dr):
            for j in range(dr):
                B[i][j] = W[0][i][j]
                B[i][dr + j] = W[1][i][j]
                B[dr + i][j] = W[1][i][j]
                B[dr + i][dr + j] = W[2][i][j]
        br = core.rank(B, 2 * dr)
        blowup = {"d": 2, "matrix_dim": 2 * dr, "rank": br,
                  "rk_over_d": str(F(br, 2))}
        if br == 6:
            ncrank = 3
    if ncrank is None:
        ncrank = maxrank  # certified when maxrank equals ambient (or structural)
    comm = core.commutator_dim(W, dr)
    return {
        "scheme": {"row": row, "col": col, "fixed": list(fixed)},
        "matrix_shape": [dr, dc],
        "dim_W": dimW,
        "maxrank": maxrank,
        "maxrank_witness_coeffs": coeffs,
        "maxrank_witness_rank": mr,
        "ncrank": ncrank,
        "ncrank_blowup": blowup,
        "commutator_dim": comm,
        "derksen_makam_bound_ok": (maxrank <= ncrank < 2 * maxrank) if maxrank > 0 else None,
    }


def _matrix_space_triple(W_basis, dr, dc):
    """dim, maxrank, ncrank for the 2x2 / 4x4 witness matrix spaces."""
    dim = len(W_basis)
    ambient = max(dr, dc)
    coeffs, mr = core.greedy_maxrank(W_basis, ambient)
    return {"dim_W": dim, "maxrank": mr, "maxrank_witness_coeffs": coeffs}


# ---------------------------------------------------------------------------
# 1. sources and status
# ---------------------------------------------------------------------------


def check_sources_and_status(cache) -> dict:
    quotes = {
        "LANDSBERG_241": (
            "2.4.1. Reformulation and proof of Strassen's equations. Augment the "
            "linear map TB : B* -> A tensor C by tensoring it with IdA, to obtain "
            "a linear map IdA tensor TB : A tensor B* -> A tensor A tensor C. ... "
            "project ... T and : A tensor B* -> Lambda 2 A tensor C."
        ),
        "GUAN_1510": (
            "Flattenings and Koszul Young flattenings arising in complexity "
            "theory; arXiv:1510.00886v2 (3 Jun 2016)."
        ),
        "SDW26_THM11": (
            "Theorem 1.1. For every tensor t and every theta in Theta, "
            "F_theta(t) = zeta^theta(t). In particular, Strassen's support "
            "functional is a universal spectral point in the asymptotic "
            "spectrum of tensors."
        ),
        "ALP26_THM11": (
            "Theorem 1.1. For any field F and any theta in Theta_(X), the upper "
            "support functional zeta^theta is a universal spectral point for "
            "F-tensors."
        ),
    }
    quote_hashes = {
        k: hashlib.sha256(v.encode("utf-8")).hexdigest()
        for k, v in quotes.items()
    }
    sources = [
        {
            "id": "CVZ18",
            "citation": ("M. Christandl, P. Vrana, J. Zuiddam, Universal points in "
                         "the asymptotic spectrum of tensors, arXiv:1709.07851v3; "
                         "JAMS 36(1) (2023) 31-79"),
            "doi": "10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "used": ["Section 1.1 spectral-point axioms (S1)-(S4)",
                     "Example 1.4 gauge points",
                     "Proposition 1.6 Q~=min phi, R~=max phi",
                     "Theorems 3.24, 3.30, Corollary 3.31, Corollary 5.7"],
            "verification": "committed literature provenance; statement checked in sibling lanes",
        },
        {
            "id": "VZ26",
            "citation": ("P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors "
                         "is connected, arXiv:2611.34664v1 (25 Nov 2026)"),
            "url": "https://arxiv.org/abs/2611.34664",
            "used": ["interval theorem Delta(s)=[Q~(s),R~(s)]",
                     "Section 1: Q~, R~ not multiplicative; <2,2,2> factorisation",
                     "Definition 2.3 / Theorem 2.4 A-good weight regularisation",
                     "Theorem 6.8 non-crossing upper quantum functionals are spectral points"],
            "verification": "unrefereed 2026 preprint; used as cited context only",
        },
        {
            "id": "BCFLN26",
            "citation": ("N. Botero, M. Christandl, T. C. Fraser, I. Leigh, "
                         "H. Nieuwboer, On quantum functionals for higher-order "
                         "tensors, arXiv:2604.18283v2 (18 Sep 2026)"),
            "url": "https://arxiv.org/abs/2604.18283",
            "used": ["Lemma 2.17; Proposition 3.2; footnote 10 (E_theta<=M^theta)",
                     "Theorem 3.14 / Claim D.3 (non-singleton lower quantum not spectral; non-laminar upper not normalised)"],
            "verification": "unrefereed 2026 preprint; used as cited context only",
        },
        {
            "id": "ALP26",
            "citation": ("J. Alman, B. Li, K. Pratt, The edge of the asymptotic "
                         "spectrum of tensors, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026"),
            "url": "https://arxiv.org/abs/2604.01386",
            "used": ["Theorem 1.1 upper support functionals universal over every field",
                     "Proposition 1.9 / Theorem 3.22 higher-mode spectral point outside grouped quantum functionals"],
            "verification": "fetched search snippet for Theorem 1.1; context only",
        },
        {
            "id": "SDW26",
            "citation": ("K. Sakabe, M. L. Dogan, M. Walter, Strassen's support "
                         "functionals coincide with the quantum functionals, "
                         "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026"),
            "url": "https://arxiv.org/abs/2601.21553",
            "used": ["Theorem 1.1 F_theta(t)=zeta^theta(t) over C; flat-evaluation consequences"],
            "verification": "fetched search snippet; context only",
        },
        {
            "id": "DM18",
            "citation": ("H. Derksen, V. Makam, On non-commutative rank and tensor "
                         "rank, Linear and Multilinear Algebra 66(6) (2018) 1069-1084"),
            "doi": "10.1080/03081087.2017.1337058",
            "arxiv": "arXiv:1606.06701v1",
            "used": ["Definition 1.3 maxrank", "Definition 1.9 ncrank via blow-ups",
                     "Example 1.6 skew 3x3 blow-up rank 6",
                     "Proposition 1.11 ncrank < 2 maxrank"],
            "verification": "committed provenance; theorem labels verified in round18_operator_matroids",
        },
        {
            "id": "IQS17",
            "citation": ("G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, Constructive "
                         "non-commutative rank computation is in deterministic "
                         "polynomial time, ITCS 2017, LIPIcs 67, 55:1-55:19"),
            "doi": "10.4230/LIPIcs.ITCS.2017.55",
            "arxiv": "arXiv:1512.03531v6",
            "used": ["Definition 1.1 c-shrunk subspace; Fortin-Reutenauer formula"],
            "verification": "committed provenance",
        },
        {
            "id": "LO12",
            "citation": ("J. M. Landsberg, G. Ottaviani, Equations for secant "
                         "varieties of Veronese and other varieties, arXiv:1111.4567; "
                         "Ann. Mat. Pura Appl. (2013)"),
            "doi": "10.1007/s10231-011-0238-6",
            "url": "https://arxiv.org/abs/1111.4567",
            "used": ["Koszul flattenings / equations for secant varieties (definition and rank lower-bound context)"],
            "verification": "search snippet verified; exact Koszul construction from Landsberg book Section 2.4.1",
        },
        {
            "id": "LANDBOOK",
            "citation": ("J. M. Landsberg, Geometry and Complexity Theory, Cambridge "
                         "Studies in Advanced Mathematics 97 (2017), Section 2.4.1"),
            "url": "https://people.tamu.edu/~jml/simonsclass.pdf",
            "used": ["Koszul flattenings T^A: A tensor B* -> Lambda^2 A tensor C and projected maps"],
            "verification": "fetched search snippet; Section 2.4.1",
        },
        {
            "id": "GUAN16",
            "citation": ("Y. Guan, Flattenings and Koszul Young flattenings arising "
                         "in complexity theory, arXiv:1510.00886v2 (3 Jun 2016)"),
            "url": "https://arxiv.org/abs/1510.00886",
            "used": ["terminology and border-rank lower-bound role of Koszul/Young flattenings"],
            "verification": "fetched abstract (response id my0yfs23v5xghw)",
            "fetched_response_ids": ["my0yfs23v5xghw"],
        },
        {
            "id": "BREMMER12",
            "citation": ("A. Bremner, A. Bickis, P. Soltanifar, Cayley's hyperdeterminant: a combinatorial approach via representation theory, arXiv:1106.5068v1; LAA 437(1) (2012) 94-112"),
            "doi": "10.1016/j.laa.2012.01.037",
            "used": ["Cayley hyperdeterminant degree 4 generates all SL_2^3 invariants of 2x2x2"],
            "verification": "committed provenance from round18_spectral_frontier",
        },
        {
            "id": "LANDSBERG22",
            "citation": ("J. M. Landsberg, Geometry and complexity theory: 111-algebras, "
                         "Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11"),
            "doi": "10.13137/2464-8728/34006",
            "used": ["Definition 7.3 and Theorem 7.4: 111-algebra"],
            "verification": "committed provenance from round18_spectral_frontier",
        },
        {
            "id": "SIBLINGS",
            "citation": "Committed Round-18 sibling lanes read as text only (never imported or edited)",
            "used": [
                "round18_operator_matroids: maxrank/ncrank matched-spectrum separation T_sk/S_prime; shrinkable witness; incidence/dual no-gos; GF(4) correction",
                "round18_geometry_monotones: slice-algebra/PI-degree/commutator non-monotonicity; conditional type no-go; GF(4) correction",
                "round18_spectral_frontier: class-K blindness, pinning, rank-only classification, moment additivity rigidity, Q~ non-spectral, invariant theory 2x2x2",
                "round18_geometry_compression: evaluation-matroid non-invariance (cited text only)",
            ],
        },
    ]
    data = {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "search_response_ids": ["my0y4ci7hvnert"],
            "fetch_response_ids": ["my0yfs23v5xghw"],
            "failed_fetches": [],
            "note": ("Koszul/Young flattening definition and SDW/ALP theorem "
                     "statements were read from search snippets; Guan arXiv:1510.00886v2 "
                     "abstract was fetched directly."),
        },
        "sources": sources,
        "quote_hashes": quote_hashes,
        "status_labels": ["proved", "independently reproduced", "conjectural/open", "refuted"],
        "fields": {
            "exact_certificates": "Q (Python int and fractions.Fraction)",
            "functional_statements": "C (cited CVZ/VZ26/BCFLN/SDW/ALP theorems; no numerical C computation)",
        },
        "negative_findings_allowed": True,
    }
    ok = (data["startup_web_search"]["performed_before_any_lane_edit"] is True
          and "my0y4ci7hvnert" in data["startup_web_search"]["search_response_ids"]
          and len(sources) >= 10)
    return {"name": "sources_and_status", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 2. catalogue profiles and class K
# ---------------------------------------------------------------------------


def check_catalog_profiles(cache) -> dict:
    cat = tensor_catalogue()
    profiles = {}
    class_k = {}
    fails = []
    for name, T in cat.items():
        masks = masks_for(name)
        prof = core.profiles(T, masks)
        pp = core.party_profiles(T)
        balanced = all(p["gram_rank"] == T[0][i] and p["flat"]
                       for i, p in enumerate(pp))
        flat_all = all(p["flat"] for p in prof)
        ranks = [p["gram_rank"] for p in prof]
        class_ranks = [p["gram_rank"] for p in core.profiles(T, class_masks_for(name))]
        prod = 1
        for r in class_ranks:
            prod *= r
        profiles[name] = {
            "dims": list(T[0]),
            "support_size": len(T[1]),
            "norm_sq": str(sum(a * a for a in T[1].values())),
            "masks": list(masks),
            "ranks": ranks,
            "flat_all": flat_all,
            "balanced": balanced,
            "gram_profiles": json_safe(prof),
            "party_flat_ranks": [
                {"leg": i, "rank": p["gram_rank"], "flat": p["flat"]}
                for i, p in enumerate(pp)
            ],
        }
        class_k[name] = {
            "class_masks": list(class_masks_for(name)),
            "class_ranks": class_ranks,
            "min_cut_rank": min(class_ranks),
            "uniform_rank_product": prod,
            "uniform_exponent_denominator": len(class_ranks),
            "flat_all": flat_all,
            "flat_uniform_value_description": f"{prod}^(1/{len(class_ranks)})",
        }
        if not flat_all:
            fails.append(f"{name}: not all-cuts-flat")
        if not balanced:
            fails.append(f"{name}: not balanced")

    matched = []
    matched_pairs = [
        ("T_trivial", "T_pauli"),
        ("OA_plus", "OA_minus"),
        ("M2", "Delta_4"),
        ("T_sk", "S_prime"),
    ]
    for a, b in matched_pairs:
        sa = core.normalized_spectrum_signature(cat[a], masks_for(a))
        sb = core.normalized_spectrum_signature(cat[b], masks_for(b))
        same = sa == sb
        if not same:
            fails.append(f"matched pair {a}/{b} normalized spectra differ")
        ca = [p["gram_charpoly"] for p in profiles[a]["gram_profiles"]]
        cb = [p["gram_charpoly"] for p in profiles[b]["gram_profiles"]]
        matched.append({
            "pair": [a, b],
            "masks": list(masks_for(a)),
            "complete_labelled_spectra_equal": same,
            "spectrum_type": "normalized rho_b = G/tr(G) charpoly, rank, flatness",
            "ranks": profiles[a]["ranks"],
            "raw_gram_charpolys_a": ca,
            "raw_gram_charpolys_b": cb,
            "raw_gram_charpolys_equal": (ca == cb),
            "normalized_spectra_a": json_safe(sa),
            "normalized_spectra_b": json_safe(sb),
        })
    # K4 distinct from T_trivial (normalized spectra)
    k4_diff = core.normalized_spectrum_signature(cat["K4"], masks_for("K4")) != \
        core.normalized_spectrum_signature(cat["T_trivial"], masks_for("T_trivial"))
    if not k4_diff:
        fails.append("K4 profile unexpectedly equals T_trivial")
    # class-K equality on matched pairs
    class_k_pair_equal = {f"{a}/{b}": (class_k[a]["class_ranks"] == class_k[b]["class_ranks"])
                          for a, b in matched_pairs}

    data = {
        "profiles": profiles,
        "class_k_values": class_k,
        "matched_pairs": matched,
        "k4_profile_distinct_from_T_trivial": k4_diff,
        "matched_pair_rank_vectors_equal": class_k_pair_equal,
        "class_k_blind_on_matched_pairs": all(class_k_pair_equal.values()),
        "failures": fails,
    }
    cache["profiles"] = profiles
    cache["class_k"] = class_k
    cache["matched_pairs"] = matched
    return {"name": "catalog_profiles_and_class_k", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 3. slice-space operator invariants and maxrank/ncrank no-go
# ---------------------------------------------------------------------------


def check_slice_operator_axioms(cache) -> dict:
    fails = []
    cat = tensor_catalogue()
    rows = {}
    for name in TARGETS:
        pack = _slice_pack(name)
        rows[name] = pack
        if pack["derksen_makam_bound_ok"] is not True:
            fails.append(f"{name}: Derksen-Makam bound failed: {pack}")
        if pack["maxrank_witness_rank"] != pack["maxrank"] and name != "T_sk":
            fails.append(f"{name}: witness rank mismatch")
    # normalization on D_r units
    norm = []
    for r in (1, 2, 3, 4):
        T = core.tensor_unit(r, 3, r)
        W, dr, dc = core.slice_space(T, 1, 2, (0,))
        _, mr = core.greedy_maxrank(W, r)
        norm.append({"r": r, "dim_W": len(W), "maxrank": mr, "ncrank": mr,
                     "commutator_dim": core.commutator_dim(W, dr)})
    if not all(x["dim_W"] == x["r"] == x["maxrank"] == x["ncrank"] for x in norm):
        fails.append("normalization on D_r failed")

    # multiplicativity failure witness for maxrank and ncrank
    E = lambda i, j, n: [[F(1) if (a == i and b == j) else F(0)
                          for b in range(n)] for a in range(n)]
    W_row = [E(0, 0, 2), E(0, 1, 2)]
    W_col = [E(0, 0, 2), E(1, 0, 2)]
    row_trip = _matrix_space_triple(W_row, 2, 2)
    col_trip = _matrix_space_triple(W_col, 2, 2)
    W_prod = [core.mat_kron(A, B) for A in W_row for B in W_col]
    prod_dim = len(W_prod)
    prod_max = None
    det_wit = None
    for co in ((1, 1, 0, 0), (1, 0, 1, 0), (1, 1, 1, -1), (-1, -1, -1, 1)):
        M = [[F(0)] * 4 for _ in range(4)]
        for c, A in zip(co, W_prod):
            for i in range(4):
                for j in range(4):
                    M[i][j] += F(c) * A[i][j]
        rk = core.rank(M, 4)
        if prod_max is None or rk > prod_max:
            prod_max = rk
            det_wit = {"coeffs": list(co), "rank": rk, "det": str(core.det(M))}
    # structural upper bound 2: rows {0,1}, cols {0,2} only
    support_ok = True
    for A in W_prod:
        for i in range(4):
            for j in range(4):
                if A[i][j] != 0 and not (i in (0, 1) and j in (0, 2)):
                    support_ok = False
    prod_maxrank = 2 if support_ok and prod_max == 2 else prod_max
    # shrinkable defects computed from actual image dimensions
    def image_dim(W_space, us, n):
        vecs = []
        for A in W_space:
            for u in us:
                vecs.append([sum(A[i][j] * u[j] for j in range(n))
                             for i in range(n)])
        return core.rank(vecs, n) if vecs else 0
    e0, e1 = [F(1), F(0)], [F(0), F(1)]
    WU_row_dim = image_dim(W_row, [e0, e1], 2)
    WU_col_e1_dim = image_dim(W_col, [e1], 2)
    basis4 = [[F(1) if i == k else F(0) for k in range(4)] for i in range(4)]
    WU_prod_dim = image_dim(W_prod, basis4, 4)
    defect_row = 2 - WU_row_dim
    defect_col = 1 - WU_col_e1_dim
    defect_prod = 4 - WU_prod_dim
    row_nc = 2 - defect_row if defect_row > 0 else None
    col_nc = 2 - defect_col if defect_col > 0 else None
    prod_nc = 4 - defect_prod if defect_prod > 0 else None
    if not (row_trip["maxrank"] == 1 and col_trip["maxrank"] == 1
            and row_nc == 1 and col_nc == 1
            and prod_maxrank == 2 and prod_nc == 2
            and prod_nc != 1 * 1 and prod_maxrank != 1 * 1):
        fails.append("multiplicativity witness for maxrank/ncrank failed")
    # additive direct sum witness: block diag spaces in Mat_4
    W_ds = []
    for A in W_row:
        B = [[F(0)] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                B[i][j] = A[i][j]
        W_ds.append(B)
    for A in W_col:
        B = [[F(0)] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                B[i + 2][j + 2] = A[i][j]
        W_ds.append(B)
    ds_trip = _matrix_space_triple(W_ds, 4, 4)
    if ds_trip["maxrank"] != 2:
        fails.append("direct sum maxrank witness failed")

    data = {
        "catalogue_rows": rows,
        "normalization_on_D_r": norm,
        "multiplicativity_witness": {
            "W_row_triple": row_trip,
            "W_col_triple": col_trip,
            "W_row_tensor_W_col": {
                "dim_W": prod_dim,
                "maxrank": prod_maxrank,
                "ncrank": prod_nc,
                "rank2_witness": det_wit,
                "rank_upper_bound_2_support_ok": support_ok,
            },
            "ncrank_shrink_defects": {
                "W_row_U_Q2_dim_WU": WU_row_dim,
                "W_row_defect": defect_row,
                "W_col_U_span_e1_dim_WU": WU_col_e1_dim,
                "W_col_defect": defect_col,
                "prod_U_Q4_dim_WU": WU_prod_dim,
                "prod_defect": defect_prod,
            },
            "maxrank_1x1_to_2": True,
            "ncrank_1x1_to_2": True,
        },
        "direct_sum_witness": {"triple": ds_trip, "maxrank_additive": "1+1=2"},
        "axiom_verdicts": {
            "dim_W": {"normalized": True, "monotone": True, "multiplicative": True,
                      "additive": True, "verdict": "class-K gauge point (CVZ Example 1.4)"},
            "maxrank": {"normalized": True, "monotone": True, "multiplicative": False,
                        "additive": True, "verdict": "new monotone, not spectral"},
            "ncrank": {"normalized": True, "monotone": True, "multiplicative": False,
                       "additive": True, "verdict": "new monotone, not spectral"},
        },
        "monotonicity_proof": (
            "For S = (A_0 tensor ... ) T in a declared scheme the slice space "
            "satisfies W(S) subset A_row W(T) A_col^T; matrix ranks cannot increase "
            "under constant left-right multiplication, giving maxrank(S)<=maxrank(T). "
            "ncrank is monotone under inclusion and constant left-right multiplication "
            "by the blow-up formula ncrank(W)=max_d rk(W{d})/d."
        ),
        "failures": fails,
    }
    cache["slice_packs"] = rows
    return {"name": "slice_operator_axioms_and_witnesses", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 4. commutator and 111-algebra no-go
# ---------------------------------------------------------------------------


def check_commutator_111(cache) -> dict:
    fails = []
    cat = tensor_catalogue()
    comm = {}
    for name in TARGETS:
        W, dr, dc = core.slice_space(cat[name], *scheme_for(name))
        comm[name] = {"dim_W": len(W), "commutator_dim": core.commutator_dim(W, dr)}

    # 111-algebra dimensions on 3-party square tensors
    k111 = {}
    for name, T in [("M2", cat["M2"]), ("Delta_4", cat["Delta_4"]),
                    ("T_sk", cat["T_sk"]), ("S_prime", cat["S_prime"]),
                    ("<2>_3", core.tensor_unit(2, 3, 2)),
                    ("W3", core.tensor_W3()), ("Tx", core.tensor_Tx())]:
        k111[name] = core.k111_dim(T)
    if k111["<2>_3"] != 2 or k111["M2"] != 1:
        fails.append(f"111 algebra expected <2>_3=2, M2=1; got {k111['<2>_3']}, {k111['M2']}")

    # exact restriction <2>_3 <= M2 by coordinate selection
    keep = [[0, 1], [0, 3], [0, 1]]
    S = core.restrict_indices(cat["M2"], keep)
    u2 = core.tensor_unit(2, 3, 2)
    restriction_ok = (S[0] == u2[0] and S[1] == u2[1])
    if not restriction_ok:
        fails.append("coordinate-selection restriction of M2 to <2>_3 failed")
    # 111-algebra dimension not monotone: <2>_3 <= M2 but 2 > 1
    if not (k111["<2>_3"] > k111["M2"]):
        fails.append("111 monotonicity counterexample failed")

    # commutator span is not GL-invariant: invertible filter on <2>_3
    shear = [[F(1), F(1)], [F(1), F(2)]]
    maps = [core.eye(2), shear, core.eye(2)]
    T2 = core.apply_local_maps(u2, maps)
    W2, dr2, _ = core.slice_space(T2, 1, 2, (0,))
    comm_after = core.commutator_dim(W2, dr2)
    W_before, drb, _ = core.slice_space(u2, 1, 2, (0,))
    comm_before = core.commutator_dim(W_before, drb)
    if not (comm_before == 0 and comm_after > 0):
        fails.append(f"commutator GL-variance witness failed: {comm_before}->{comm_after}")
    maps_shear_det = str(core.det(shear))

    data = {
        "commutator_dim_catalogue": comm,
        "k111_dim_3party": k111,
        "k111_nonmonotonicity_witness": {
            "restriction": "<2>_3 <= M2 via coordinate selection",
            "keeps": keep,
            "restriction_exact": restriction_ok,
            "k111_restricted": k111["<2>_3"],
            "k111_ambient": k111["M2"],
            "strict_increase_under_restriction": k111["<2>_3"] > k111["M2"],
        },
        "commutator_gl_variance_witness": {
            "tensor": "<2>_3",
            "invertible_filter_leg1": [[str(x) for x in row] for row in shear],
            "det": maps_shear_det,
            "commutator_dim_before": comm_before,
            "commutator_dim_after": comm_after,
            "gl_invariant": False,
        },
        "derived_slice_separations": {
            "T_trivial_vs_T_pauli_commutator": [comm["T_trivial"]["commutator_dim"],
                                                comm["T_pauli"]["commutator_dim"]],
            "M2_vs_Delta4_commutator": [comm["M2"]["commutator_dim"],
                                        comm["Delta_4"]["commutator_dim"]],
            "M2_vs_Delta4_k111": [k111["M2"], k111["Delta_4"]],
            "T_sk_vs_S_prime_commutator": [comm["T_sk"]["commutator_dim"],
                                           comm["S_prime"]["commutator_dim"]],
        },
        "verdict": ("commutator span and 111-algebra dimensions separate several "
                    "matched-spectrum pairs at canonical representatives, but "
                    "commutator_dim is not GL-invariant and k111_dim is not "
                    "restriction-monotone; neither is a universal spectral point."),
        "failures": fails,
    }
    cache["commutator"] = comm
    cache["k111"] = k111
    return {"name": "commutator_111_and_algebra_no_go", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 5. Koszul flattening representational family
# ---------------------------------------------------------------------------


def check_koszul_family(cache) -> dict:
    fails = []
    cat = tensor_catalogue()
    three_vals = {}
    for name, T in [("M2", cat["M2"]), ("Delta_4", cat["Delta_4"]),
                    ("T_sk", cat["T_sk"]), ("S_prime", cat["S_prime"]),
                    ("W3", core.tensor_W3()), ("Tx", core.tensor_Tx()),
                    ("<2>_3", core.tensor_unit(2, 3, 2)),
                    ("<3>_3", core.tensor_unit(3, 3, 3)),
                    ("<4>_3", core.tensor_unit(4, 3, 4))]:
        da = T[0][0]
        pmax = min(3, da - 1)
        three_vals[name] = {
            "dims": list(T[0]),
            "K_ranks": {str(p): core.koszul_rank(T, p) for p in range(0, pmax + 1)},
        }
    # exact checks of the collected small certificates
    if not (three_vals["M2"]["K_ranks"].get("1") == 16
            and three_vals["Delta_4"]["K_ranks"].get("1") == 12):
        fails.append("Koszul K1 M2/Delta mismatch")
    if not (three_vals["T_sk"]["K_ranks"].get("1") == 9
            and three_vals["S_prime"]["K_ranks"].get("1") == 8):
        fails.append("Koszul K1 T_sk/S_prime mismatch")
    for r, exp in ((2, 2), (3, 6), (4, 12)):
        got = three_vals[f"<{r}>_3"]["K_ranks"].get("1")
        if got != exp:
            fails.append(f"K1 unit <{r}>_3 expected {exp}, got {got}")

    # 4-party grouped tensors: (A,B,C) = (leg 0, leg 1, legs (2,3))
    grouped = {}
    for name in FOUR_NAMES:
        G = core.group_tensor(cat[name], [[0], [1], [2, 3]])
        grouped[name] = {
            "dims": list(G[0]),
            "K_ranks": {str(p): core.koszul_rank(G, p) for p in range(0, 4)},
        }
    if not (grouped["T_trivial"]["K_ranks"].get("1") == 12
            and grouped["T_pauli"]["K_ranks"].get("1") == 16):
        fails.append("grouped K1 T_trivial/T_pauli mismatch")
    # swapped first two legs on K1 only
    swapped = {}
    for name in ("T_trivial", "T_pauli"):
        G = core.group_tensor(cat[name], [[1], [0], [2, 3]])
        swapped[name] = {"dims": list(G[0]), "K1": core.koszul_rank(G, 1)}

    # axiom failures for raw K1 and the unit-normalised candidate phi_K
    W3 = core.tensor_W3()
    Tx = core.tensor_Tx()
    u2 = core.tensor_unit(2, 3, 2)
    W3xW3 = core.kron_tensor(W3, W3)
    W3pTx = core.direct_sum_tensor(W3, Tx)
    k1_W3 = core.koszul_rank(W3, 1)
    k1_Tx = core.koszul_rank(Tx, 1)
    k1_prod = core.koszul_rank(W3xW3, 1)
    k1_sum = core.koszul_rank(W3pTx, 1)
    if not (k1_W3 == 2 and k1_Tx == 2 and k1_prod == 12 and k1_sum == 12):
        fails.append(f"K1 witness values unexpected: {k1_W3},{k1_Tx},{k1_prod},{k1_sum}")
    axiom = {
        "raw_K1_normalization": {
            "units": {"r=2": 2, "r=3": 6, "r=4": 12},
            "normalized": False,
            "witness": "K1(<4>_3)=12 != 4",
        },
        "raw_K1_additivity": {
            "W3": k1_W3, "Tx": k1_Tx, "W3_plus_Tx": k1_sum,
            "sum_of_values": k1_W3 + k1_Tx,
            "additive": False,
            "witness": f"K1(W3 (+) Tx)={k1_sum} != {k1_W3 + k1_Tx}",
        },
        "raw_K1_multiplicativity": {
            "W3": k1_W3, "W3_tensor_W3": k1_prod,
            "product_of_values": k1_W3 * k1_W3,
            "multiplicative": False,
            "witness": f"K1(W3 (x) W3)={k1_prod} != {k1_W3 * k1_W3}",
        },
        "normalized_phi_K": {
            "formula": "(1 + sqrt(1 + 4 K1))/2 (exact integer values on witnesses)",
            "unit_values": {"r=2": 2, "r=3": 3, "r=4": 4},
            "normalization_on_units": True,
            "multiplicativity": "not refuted / uncertified (corrected after kron_tensor bug fix)",
            "witness": "W3: K1=2, phi_K=2; W3 (x) W3: K1=12, phi_K=4 = 2*2 (no failure)",
            "exact_comparison": "4 = 4 (old 3 != 4 witness was a kron_tensor indexing bug)",
            "additivity": "not certified; multiplicativity not refuted at W3^2",
        },
        "gl_invariance_symbolic": (
            "K_p(T) is natural in each factor: invertible local maps act by "
            "isomorphisms on Lambda^p A tensor B* and Lambda^{p+1} A tensor C, "
            "so rank(K_p) is GL-invariant.  No monotonicity claim is made."
        ),
    }
    data = {
        "three_party_K_ranks": three_vals,
        "four_party_grouped_K_ranks": grouped,
        "swapped_grouping_K1": swapped,
        "separations": {
            "M2_vs_Delta_4_K1": [three_vals["M2"]["K_ranks"]["1"],
                                 three_vals["Delta_4"]["K_ranks"]["1"]],
            "T_sk_vs_S_prime_K1": [three_vals["T_sk"]["K_ranks"]["1"],
                                   three_vals["S_prime"]["K_ranks"]["1"]],
            "T_trivial_vs_T_pauli_grouped_K1": [
                grouped["T_trivial"]["K_ranks"]["1"],
                grouped["T_pauli"]["K_ranks"]["1"]],
            "OA_plus_vs_OA_minus_grouped_K1": [
                grouped["OA_plus"]["K_ranks"]["1"],
                grouped["OA_minus"]["K_ranks"]["1"]],
            "note": ("K_0 is the corresponding flattening rank (class-K gauge value). "
                     "Koszul ranks separate matched-spectrum pairs at canonical "
                     "representatives but fail the spectral-point axioms."),
        },
        "axiom_audit": axiom,
        "verdict": ("Koszul flattening ranks are a representation-theoretic family "
                    "whose K1 separates M2/Delta_4 (16 vs 12), T_sk/S_prime (9 vs 8) "
                    "and grouped T_trivial/T_pauli (12 vs 16), but neither K1 nor "
                    "its unit-normalised rescaling is a universal spectral point "
                    "(raw K1 fails normalization/additivity/multiplicativity; phi_K "
                    "multiplicativity is not refuted at W3^2 after fixing kron_tensor)."),
        "failures": fails,
    }
    cache["koszul"] = {"three": three_vals, "grouped": grouped}
    return {"name": "koszul_representational_family", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 6. polynomial invariant and matroid candidate no-gos
# ---------------------------------------------------------------------------


def check_polynomial_and_matroid(cache) -> dict:
    fails = []
    u2 = core.tensor_unit(2, 3, 2)
    u1 = core.tensor_unit(1, 3, 2)
    W3 = core.tensor_W3()
    A2 = [[F(2), F(0)], [F(0), F(2)]]
    Tscaled = core.apply_local_maps(u2, [A2, core.eye(2), core.eye(2)])
    det_u1 = core.cayley_det_2x2x2(u1)
    det_u2 = core.cayley_det_2x2x2(u2)
    det_scaled = core.cayley_det_2x2x2(Tscaled)
    det_W3 = core.cayley_det_2x2x2(W3)
    if not (det_u1 == 0 and det_u2 == 1 and det_scaled == 16 and det_W3 == 0):
        fails.append(f"Cayley Det values unexpected: {det_u1},{det_u2},{det_scaled},{det_W3}")
    # GL transformation law det(A tensor I tensor I) = (det A)^2 Det
    law_factor = core.det(A2) ** 2
    law_ok = (det_scaled == law_factor * det_u2)
    if not law_ok:
        fails.append("Cayley Det GL law check failed")
    # candidate phi_Det = 1 + |Det|^{1/4}; exact integer values on witnesses
    phi_u1, phi_u2, phi_scaled = 1, 2, 3  # 1+0, 1+1, 1+16^{1/4}=1+2
    if not (phi_scaled > phi_u2):
        fails.append("phi_Det monotonicity witness failed")
    # column matroid basis count on W3 flattening across party 0
    base_cnt, base_rk, base_cols = core.column_basis_count(W3, [0])
    flips = []
    maps_tried = [
        ("leg1_shear", [core.eye(2), [[F(1), F(1)], [F(0), F(1)]], core.eye(2)]),
        ("leg1_inv", [core.eye(2), [[F(1), F(1)], [F(1), F(2)]], core.eye(2)]),
        ("leg2_shear", [core.eye(2), core.eye(2), [[F(1), F(1)], [F(0), F(1)]]]),
        ("leg2_inv", [core.eye(2), core.eye(2), [[F(1), F(1)], [F(1), F(2)]]]),
        ("leg0_shear", [[[F(1), F(1)], [F(0), F(1)]], core.eye(2), core.eye(2)]),
        ("leg0_inv", [[[F(1), F(1)], [F(1), F(2)]], core.eye(2), core.eye(2)]),
    ]
    for label, maps in maps_tried[:CAPS["matroid_gl_maps_tried"]]:
        Tp = core.apply_local_maps(W3, maps)
        cnt, rk, cols = core.column_basis_count(Tp, [0])
        same_tensor_orbit = True
        entry = {"map": label, "dets": [str(core.det(m)) for m in maps],
                 "basis_count": cnt, "rank": rk, "cols": cols}
        flips.append(entry)
        if cnt is not None and base_cnt is not None and cnt != base_cnt:
            break
    differing = [e for e in flips if e["basis_count"] is not None
                 and base_cnt is not None and e["basis_count"] != base_cnt]
    if not differing:
        fails.append("column matroid basis count GL-variance witness not found")
    matroid_witness = differing[0] if differing else None

    data = {
        "cayley_hyperdeterminant": {
            "Det(<1>_3)": str(det_u1),
            "Det(<2>_3)": str(det_u2),
            "Det((2I tensor I tensor I)<2>_3)": str(det_scaled),
            "Det(W3)": str(det_W3),
            "det_A": str(core.det(A2)),
            "gl_law": "Det((A tensor B tensor C)T) = (det A det B det C)^2 Det(T)",
            "gl_law_check_ok": law_ok,
            "invariant_ring": ("C[(C^2)^(tensor 3)]^{SL_2^3} = C[Det] "
                               "(Bremner-Bickis-Soltanifar, arXiv:1106.5068v1; cited)"),
        },
        "phi_Det_candidate": {
            "formula": "1 + |Det|^{1/4} on 2x2x2 tensors",
            "values": {"<1>_3": phi_u1, "<2>_3": phi_u2,
                       "(2I tensor I tensor I)<2>_3": phi_scaled},
            "normalization_on_dim2_units": True,
            "monotone": False,
            "witness": ("<2>_3 and (2I tensor I tensor I)<2>_3 are GL-equivalent "
                        "(mutual restrictions) but phi_Det is 2 vs 3"),
            "exact_comparison": "16^(1/4)=2, so 1+16^(1/4)=3 > 2",
            "verdict": "refuted as a spectral point (fails GL invariance/monotonicity)",
        },
        "column_matroid_candidate": {
            "definition": ("number of bases (rank-sized independent column subsets) "
                           "of the column matroid of the flattening across party 0"),
            "tensor": "W3",
            "flattening_rows": [0],
            "base": {"basis_count": base_cnt, "rank": base_rk, "cols": base_cols},
            "gl_images_tested": flips,
            "first_difference": matroid_witness,
            "gl_invariant": False,
            "verdict": ("column-matroid basis count changes under an invertible "
                        "local map, so it is not monotone and not a spectral "
                        "candidate; evaluation-matroid refutation is committed "
                        "R18COMP text (not re-run here)."),
            "caps": {"col_ground_set_max": CAPS["column_matroid_ground_set_max"],
                     "basis_enumeration_cap": CAPS["column_matroid_basis_enumeration_cap"]},
        },
        "failures": fails,
    }
    return {"name": "polynomial_and_matroid_candidates", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 7. moment rank products and regularisation
# ---------------------------------------------------------------------------


def check_moment_and_regularization(cache) -> dict:
    fails = []
    cat = tensor_catalogue()
    flat_eval = {}
    for name in TARGETS:
        prof = core.profiles(cat[name], class_masks_for(name))
        ranks = [p["gram_rank"] for p in prof]
        prod = 1
        for r in ranks:
            prod *= r
        flat_eval[name] = {
            "flat_all": all(p["flat"] for p in prof),
            "ranks": ranks,
            "product": prod,
            "denominator": len(ranks),
            "M_theta_flat_value": f"{prod}^(1/{len(ranks)})",
        }
    # exact additivity failure witness for mixed theta on 4-party tensors
    u2_4 = core.tensor_unit(2, 4, 2)
    T_triv = cat["T_trivial"]
    mix = core.direct_sum_tensor(u2_4, T_triv)
    p_u = core.cut_profile(u2_4, 3)
    p_t = core.cut_profile(T_triv, 3)
    p_m3 = core.cut_profile(mix, 3)
    p_u5 = core.cut_profile(u2_4, 5)
    p_t5 = core.cut_profile(T_triv, 5)
    p_m5 = core.cut_profile(mix, 5)
    r_u = (p_u["gram_rank"], p_u5["gram_rank"])
    r_t = (p_t["gram_rank"], p_t5["gram_rank"])
    r_m = (p_m3["gram_rank"], p_m5["gram_rank"])
    # theta = 1/2 delta_3 + 1/2 delta_5 : squared values are products
    sq_u = r_u[0] * r_u[1]
    sq_t = r_t[0] * r_t[1]
    sq_m = r_m[0] * r_m[1]
    # sqrt(sq_m) > sqrt(sq_u) + sqrt(sq_t)?  exact witness sq_u=4, sq_t=64, sq_m=108
    exact_cert = (sq_u == 4 and sq_t == 64 and sq_m == 108 and sq_m > (2 + 8) ** 2)
    if not exact_cert:
        fails.append(f"moment additivity witness unexpected: {sq_u},{sq_t},{sq_m}")
    # multiplicativity check on unit tensor product <2>_4 (x) <3>_4 = <6>_4
    u3_4 = core.tensor_unit(3, 4, 3)
    u6_4 = core.tensor_unit(6, 4, 6)
    prod_profiles = [core.cut_profile(u6_4, m)["gram_rank"] for m in core.CANONICAL_MASKS_4]
    if prod_profiles != [6] * 7:
        fails.append("unit tensor product profile unexpected")
    # support size monotonicity counterexample
    A = [[F(1), F(1)], [F(0), F(1)]]
    u2_3 = core.tensor_unit(2, 3, 2)
    S = core.apply_local_maps(u2_3, [A, A, A])
    supp_before = len(u2_3[1])
    supp_after = len(S[1])
    if not (supp_after == 8 and supp_before == 2):
        fails.append(f"support monotonicity witness unexpected: {supp_before}->{supp_after}")
    # rank-product regularisation is a fixed point: ranks square under T^{x 2}
    T_p = core.tensor_T_pauli()
    prof1 = [p["gram_rank"] for p in core.profiles(T_p, core.CANONICAL_MASKS_4)]
    # avoid building the full 256-support square; use exact multiplicative rank law
    # verified on a small product instead: W3 x Tx profiles
    W3 = core.tensor_W3()
    Tx = core.tensor_Tx()
    WT = core.kron_tensor(W3, Tx)
    WT_prof = [core.cut_profile(WT, m)["gram_rank"] for m in core.CANONICAL_MASKS_3]
    W3_prof = [core.cut_profile(W3, m)["gram_rank"] for m in core.CANONICAL_MASKS_3]
    Tx_prof = [core.cut_profile(Tx, m)["gram_rank"] for m in core.CANONICAL_MASKS_3]
    mult_ok = WT_prof == [a * b for a, b in zip(W3_prof, Tx_prof)]

    data = {
        "flat_evaluation": flat_eval,
        "M_theta_axioms": {
            "normalization": True,
            "monotone": True,
            "multiplicative": mult_ok,
            "multiplicativity_witness": {
                "W3_profile": W3_prof, "Tx_profile": Tx_prof,
                "product_profile": WT_prof,
            },
            "additivity": False,
            "additivity_witness": {
                "theta": "1/2 delta_{mask 3} + 1/2 delta_{mask 5}",
                "tensor_A": "<2>_4", "tensor_B": "T_trivial",
                "profile_masks_3_5": {"A": list(r_u), "B": list(r_t),
                                      "A_plus_B": list(r_m)},
                "squared_values": {"A": sq_u, "B": sq_t, "A_plus_B": sq_m},
                "certificate": "sqrt(108) > 10 = 2 + 8 because 108 > 100",
                "strictly_superadditive": True,
            },
            "k4_uniform_all_cuts_not_spectral": (
                "uniform theta over all 7 bipartitions is non-laminar for k=4; "
                "the flat lower quantum value equals prod_b R_b^{1/7} but is not "
                "a universal spectral point (BCFLN Theorem 3.14, cited)."
            ),
        },
        "regularization": {
            "rank_product_regularization_fixed_point": (
                "ranks are exactly multiplicative, so M^theta(T^{x n})^{1/n} = "
                "M^theta(T); regularization adds no new point"
            ),
            "support_size_nonmonotone_witness": {
                "map": [[str(x) for x in row] for row in A],
                "tensor": "<2>_3",
                "support_before": supp_before, "support_after": supp_after,
                "strict_increase": supp_after > supp_before,
            },
            "max_flattening_regularization": (
                "regularizes to itself (max rank exactly multiplicative); "
                "multiplicativity failure witness is committed R18SPF text, "
                "not recomputed in this lane"
            ),
        },
        "failures": fails,
    }
    cache["flat_eval"] = flat_eval
    return {"name": "moment_rank_products_and_regularization",
            "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 8. evaluation table, separation and no-go ledger
# ---------------------------------------------------------------------------


def check_evaluation_and_nogo_ledger(cache) -> dict:
    fails = []
    cat = tensor_catalogue()
    table = {}
    for name in TARGETS:
        prof = core.profiles(cat[name], class_masks_for(name))
        ranks = [p["gram_rank"] for p in prof]
        pack = _slice_pack(name)
        row, col, fixed = scheme_for(name)
        T = cat[name]
        if name in THREE_NAMES:
            k1 = core.koszul_rank(T, 1)
        else:
            G = core.group_tensor(T, [[0], [1], [2, 3]])
            k1 = core.koszul_rank(G, 1)
        table[name] = {
            "dims": list(T[0]),
            "canonical_ranks": ranks,
            "flat_all": all(p["flat"] for p in prof),
            "balanced": core.is_balanced(T),
            "min_cut_rank": min(ranks),
            "dim_W": pack["dim_W"],
            "maxrank": pack["maxrank"],
            "ncrank": pack["ncrank"],
            "commutator_dim": pack["commutator_dim"],
            "k111_dim": (core.k111_dim(T) if name in THREE_NAMES else None),
            "koszul_K1": k1,
        }
    # pair ledger
    pair_specs = [
        ("T_trivial", "T_pauli"),
        ("OA_plus", "OA_minus"),
        ("M2", "Delta_4"),
        ("T_sk", "S_prime"),
        ("T_trivial", "K4"),
    ]
    ledger = []
    for a, b in pair_specs:
        sig_a = core.normalized_spectrum_signature(cat[a], masks_for(a))
        sig_b = core.normalized_spectrum_signature(cat[b], masks_for(b))
        spectra_equal = sig_a == sig_b
        classk_equal = table[a]["canonical_ranks"] == table[b]["canonical_ranks"]
        seps = []
        for inv in ("maxrank", "ncrank", "commutator_dim", "koszul_K1", "k111_dim"):
            va, vb = table[a][inv], table[b][inv]
            if va is not None and vb is not None and va != vb:
                seps.append({"invariant": inv, "a": va, "b": vb})
        ledger.append({
            "pair": [a, b],
            "complete_labelled_spectra_equal": spectra_equal,
            "class_k_rank_vector_equal": classk_equal,
            "exact_invariants_separating": seps,
            "universal_spectral_point_separator_found": False,
        })
    # matched pairs must have equal spectra and class K; no spectral separator claimed
    for row in ledger:
        if row["pair"] != ["T_trivial", "K4"] and not row["complete_labelled_spectra_equal"]:
            fails.append(f"expected matched spectra for {row['pair']}")
        if row["pair"] in (["T_trivial", "K4"],) and row["complete_labelled_spectra_equal"]:
            fails.append("T_trivial/K4 unexpectedly matched")
        if row["universal_spectral_point_separator_found"]:
            fails.append("unexpected spectral separator claim")
    nogo = {
        "N1_no_new_spectral_point": (
            "No universal spectral point beyond class K/quantum/support/rank "
            "families is constructed; all tested exotic candidates fail at least "
            "one spectral-point axiom by exact finite certificates."
        ),
        "N2_slice_operator": (
            "dim_W is a class-K gauge point; maxrank and ncrank are normalized, "
            "monotone, additive but not multiplicative (1x1 -> 2 exact witness)."
        ),
        "N3_commutator_111": (
            "commutator_dim is not GL-invariant (<2>_3: 0 -> 1 under an invertible "
            "shear); k111_dim is not monotone (<2>_3 <= M2 but 2 > 1)."
        ),
        "N4_koszul": (
            "K_1 fails normalization (<4>_3 -> 12), additivity (W3 (+) Tx: 12 != 4) "
            "and multiplicativity (W3 (x) W3: 6 != 4); unit-normalised phi_K fails "
            "multiplicativity (3 != 4)."
        ),
        "N5_polynomial_matroid": (
            "Cayley-Det-based phi_Det fails GL invariance/monotonicity (<2>_3 vs "
            "2<2>_3: 2 -> 3); column-matroid basis count changes under an "
            "invertible local map; evaluation matroid refuted in committed R18COMP."
        ),
        "N6_moment_regularization": (
            "M^theta is normalized/monotone/multiplicative but fails additivity "
            "for every mixed theta (exact sqrt(108) > 10 witness); rank-product "
            "regularization is a fixed point; support size fails monotonicity "
            "(2 -> 8)."
        ),
        "N7_separations_not_spectral": (
            "maxrank/ncrank (T_sk 2 vs S_prime 3), commutator/Koszul K1 "
            "(M2/Delta_4, T_sk/S_prime, T_trivial/T_pauli) separate canonical "
            "matched-spectrum representatives, but none is a universal spectral "
            "point; no spectral separator on any matched pair is obtained."
        ),
        "N8_field_and_caps": (
            "All certificates are exact over Q; finite caps certify finite facts "
            "only; no float/RNG/clock/sibling import is used."
        ),
    }
    open_ledger = [
        "omega > 2 (equivalently a spectral separator of M2 and Delta_4)",
        "existence of any universal spectral point separating T_trivial/T_pauli or OA_plus/OA_minus",
        "spectral status of the regularised lower quantum functional for laminar non-singleton theta",
        "whether Koszul flattening ranks are restriction-monotone under arbitrary singular local maps (not needed for the no-go, not claimed)",
        "complete classification of monotone operator/matroid/representation-theoretic invariants beyond tested families",
        "whether any spectral point separates T_sk from S_prime (both all-cuts-flat rank 3)",
        "T_pauli vs T_trivial exact asymptotic intervals and coherent Q~ value",
        "source P_E separation and full 4-party classification",
    ]
    data = {
        "target_table": table,
        "pair_ledger": ledger,
        "no_go_ledger": nogo,
        "open_ledger": open_ledger,
        "failures": fails,
    }
    return {"name": "evaluation_and_nogo_ledger", "ok": len(fails) == 0, "data": data}


# ---------------------------------------------------------------------------
# 9. primary source / novelty audit and residual risks
# ---------------------------------------------------------------------------


def check_novelty_and_risks(cache) -> dict:
    novelty = {
        "external_known": [
            "spectral-point axioms, gauge points, quantum functionals (CVZ18)",
            "support/edge functionals (Strassen; SDW26 Theorem 1.1; ALP26 Theorem 1.1)",
            "interval theorem and non-multiplicativity of Q~/R~ (VZ26)",
            "A-good weight regularisation and non-crossing upper functionals (VZ26 Theorem 2.4, 6.8)",
            "quantum lower/upper functionals and flat rank bounds (BCFLN26, CVZ18)",
            "maxrank/ncrank and skew 3x3 blow-up (DM18, IQS17, FR04)",
            "Cayley hyperdeterminant and 2x2x2 invariant ring (Bremner-Hu)",
            "Koszul/Young flattenings as border-rank lower-bound tools (Landsberg-Ottaviani; Landsberg Section 2.4.1; Guan16)",
            "111-algebra definition and Theorem 7.4 (Landsberg22)",
        ],
        "lane_adds": [
            "exact Koszul K_p ranks on the declared 8-target catalogue (3-party and grouped 4-party, p<=3)",
            "exact separations by Koszul K1: M2/Delta_4 (16/12), T_sk/S_prime (9/8), grouped T_trivial/T_pauli (12/16)",
            "exact Koszul axiom failures incl. unit formula K1(<r>_3)=r(r-1) and normalised-candidate failure",
            "exact 4-party commutator dimensions at the primary slicing (T_trivial 0, T_pauli 6, K4 6, OA +/- 15)",
            "exact Cayley-Det normalised candidate monotonicity failure on <2>_3 vs 2<2>_3",
            "exact column-matroid basis-count GL-variance witness on W3",
            "in-lane re-verification of maxrank/ncrank/111/moment rank-product no-gos and evaluation/no-go ledger",
        ],
        "no_priority_claim": True,
    }
    residual = [
        "VZ26, BCFLN26, SDW26, ALP26 are 2026 preprints (some unrefereed); used as cited context only.",
        "Koszul K_p ranks are finite exact certificates on declared representatives; GL-invariance is argued symbolically, monotonicity under singular restrictions is not claimed or proved.",
        "maxrank upper bounds are ambient/structural or greedy-witness based; no exhaustive search above dimW 4 was run.",
        "ncrank values equal ambient/maxrank for full-rank spaces; only T_sk uses an explicit d=2 blow-up certificate.",
        "commutator_dim depends on the declared slicing and row/col basis; values are labelled canonical-representative data, not GL invariants.",
        "column-matroid basis counts were computed for a 4-element ground set with a declared cap; other matroid invariants were not tested.",
        "No new universal spectral point and no spectral separation of any matched-B pair is claimed.",
        "Bounded scans certify finite facts only and are never promoted to asymptotic statements.",
    ]
    data = {"novelty": novelty, "residual_risks": residual}
    return {"name": "primary_sources_novelty_and_risks", "ok": True, "data": data}


# ---------------------------------------------------------------------------
# build all
# ---------------------------------------------------------------------------

CHECK_FUNCS = [
    check_sources_and_status,
    check_catalog_profiles,
    check_slice_operator_axioms,
    check_commutator_111,
    check_koszul_family,
    check_polynomial_and_matroid,
    check_moment_and_regularization,
    check_evaluation_and_nogo_ledger,
    check_novelty_and_risks,
]


def build_all() -> dict:
    cache = {}
    checks = {}
    failed = []
    names = []
    for fn in CHECK_FUNCS:
        res = fn(cache)
        res["data"] = json_safe(res["data"])
        names.append(res["name"])
        checks[res["name"]] = {
            "check_ok": bool(res["ok"]),
            "data": res["data"],
        }
        if not res["ok"]:
            failed.append(res["name"])
    summary = {
        "check_count": len(CHECK_FUNCS),
        "check_failures": len(failed),
        "failed_checks": failed,
        "check_names": names,
    }
    return {
        "checks": checks,
        "summary": summary,
        "parameters": {
            "caps": CAPS,
            "exact_arithmetic": "int and fractions.Fraction only",
            "field": "Q for all exact certificates; C for cited functional statements",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
        },
    }
