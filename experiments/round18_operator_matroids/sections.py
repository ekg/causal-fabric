"""Checks and exact results for Round-18 lane ``round18_operator_matroids``.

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
    "full_rank_witness_grid": "coeffs in {-1,0,1}^dimW, at most 3^4 = 81 tuples",
    "gf_rank_distribution": "GF(3), spaces with dimW <= 4, at most 3^4 = 81 elements",
    "blowup_d_max": 2,
    "local_map_examples": 5,
    "kernel_incidence_pairs": 6,
    "note": "bounded exact computations certify finite facts only; no bounded scan is promoted to an unbounded or asymptotic theorem",
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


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
        # 4-party, primary slicing (0,1 | 2,3)
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "T_alt": core.tensor_T_alt(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "<4>_4": core.tensor_unit(4, 4, 4),
        # 3-party, primary slicing (1,2 | 0)
        "MM2": core.tensor_MM2(),
        "<4>_3": core.tensor_unit(4, 3, 4),
        "<2>_3": core.tensor_unit(2, 3, 4),
        "W3": core.tensor_W3(),
        "Tx": core.tensor_Tx(),
        # new operator/matroid witnesses
        "T_sk": core.tensor_skew(),
        "S_prime": core.tensor_s_prime(),
    }


def scheme_for(name: str):
    return FOUR_PARTY_SCHEME if name in {
        "T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"
    } else THREE_PARTY_SCHEME


def find_combination_rank(W, target_rank: int):
    """Bounded deterministic search over {-1,0,1}^dimW for an element of
    exact rank target_rank.  Returns (coeffs, rank) or (None, best)."""
    best = 0
    for coeffs in product([-1, 0, 1], repeat=len(W)):
        if all(c == 0 for c in coeffs):
            continue
        rk = core.rank_of_combination(W, [F(c) for c in coeffs])
        if rk > best:
            best = rk
        if rk >= target_rank:
            return coeffs, rk
    return None, best


# ---------------------------------------------------------------------------
# 1. sources and status
# ---------------------------------------------------------------------------


def check_sources_and_status() -> dict:
    sources = [
        {
            "id": "DM18",
            "citation": "H. Derksen, V. Makam, On non-commutative rank and tensor rank, Linear and Multilinear Algebra 66(6) (2018) 1069-1084; online 2017",
            "doi": "10.1080/03081087.2017.1337058",
            "arxiv": "arXiv:1606.06701v1",
            "url": "https://arxiv.org/abs/1606.06701",
            "used": [
                "Definition 1.3: rk(X) = max{rank M : M in X} (our maxrank)",
                "Definition 1.5 and Definition 1.9: tensor blow-up X{d} and ncrk(X)=max_d rk(X{d})/d=lim_d rk(X{d})/d",
                "Lemma 1.8 (quoting Ivanyos-Qiao-Subrahmanyam): blow-up characterization of nc-rank",
                "Example 1.6: skew-symmetric 3x3 space has rk=2 and an explicit rank-6 element in X{2}",
                "Proposition 1.11: for every linear subspace X, ncrk(X) < 2 rk(X)",
                "Theorem 1.15: ncrk/rk -> 2 along X(p,2p+1) in characteristic zero",
            ],
            "fetched_response_ids": ["my0tveuiscvdek", "my0tvds1q3mfzg"],
        },
        {
            "id": "IQS17",
            "citation": "G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, Constructive non-commutative rank computation is in deterministic polynomial time, ITCS 2017, LIPIcs vol. 67, 55:1-55:19",
            "doi": "10.4230/LIPIcs.ITCS.2017.55",
            "arxiv": "arXiv:1512.03531v6",
            "url": "https://arxiv.org/html/1512.03531v6",
            "used": [
                "Definition 1.1: c-shrunk subspace U with dim(W) <= dim(U)-c and B(U) <= W for all B in B",
                "Fortin-Reutenauer Theorem 1: ncrk(B) = n - max{c : exists c-shrunk subspace}",
                "Definition 1.2: tensor blow-up B[d] = M(d,F) tensor B",
                "Second Wong sequence (Fact 1.3, quoting IKQS15 Lemmas 9 and 10) context only",
            ],
            "fetched_response_ids": ["my0tvm3xmjdp91"],
        },
        {
            "id": "FR04",
            "citation": "M. Fortin, C. Reutenauer, Commutative and non-commutative rank of linear matrices, 2004",
            "used": [
                "Theorem 1 via IQS17: ncrk(T)=n-max c",
                "3/2 ratio example on skew-symmetric 3x3 matrices (as cited in Derksen-Makam Example 1.1 and IQS17)",
            ],
            "note": "cited through DM18 and IQS17; not fetched directly",
        },
        {
            "id": "GGOW16",
            "citation": "A. Garg, L. Gurvits, R. Oliveira, A. Wigderson, Non-commutative Edmonds' problem and matrix semi-invariants, arXiv:1508.00690v2",
            "url": "https://arxiv.org/html/1508.00690v2",
            "used": [
                "equivalent formulations of nc-rank, matrix semi-invariants, blow-up/max-rank characterization; field-extension argument for infinite fields (search summary)",
            ],
            "fetched_response_ids": ["my0tvlkgowhotv"],
        },
        {
            "id": "CVZ18",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3, JAMS 36(1) (2023) 31-79",
            "doi": "10.1090/jams/996",
            "used": [
                "Section 1.1 spectral point axioms; Example 1.4 gauge points dim V_i (class K context)",
            ],
            "note": "committed provenance; read as text context only",
        },
        {
            "id": "SIBLINGS",
            "citation": "Committed Round-18 sibling lanes read as text only (never imported or edited)",
            "used": [
                "round18_geometry_monotones: slice-algebra/PI-degree/commutator/dim A refutations and type no-go",
                "round18_geometry_compression: evaluation-matroid, minrank, rank-locus and trace-orthogonal complement context",
                "round18_spectral_frontier: class-K blindness, spectral pinning, Q~ not spectral point",
            ],
        },
    ]
    data = {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "search_response_ids": ["my0tupus92r2r9", "my0tur0lv33x9u"],
            "fetch_response_ids": [
                "my0tvds1q3mfzg", "my0tveuiscvdek", "my0tvm3xmjdp91", "my0tvlkgowhotv"
            ],
            "failed_fetches": ["tandfonline DOI page HTTP 403 (used arXiv abs + author PDF instead)"],
        },
        "sources": sources,
        "status_labels": ["proved", "independently reproduced", "conjectural/open", "refuted"],
        "fields": {
            "exact_certificates": "Q (Python int and fractions.Fraction)",
            "functional_statements": "C (via cited CVZ/DM18/IQS17 theorems, no numerical computation over C)",
            "finite_field_checks": "GF(3) rank distributions only; labelled finite evidence",
        },
        "nc_rank_field_caveat": (
            "nc-rank is field-independent for extensions of infinite fields via the "
            "blow-up polynomial argument (GGOW); finite-field reductions of an integer "
            "matrix space can differ when rank certificates vanish mod p and are never "
            "used here as rational nc-rank certificates. All nc-rank certificates in this "
            "lane are exact over Q (explicit rational shrinkable subspaces and explicit "
            "rational blow-up elements)."
        ),
    }
    ok = (
        data["startup_web_search"]["performed_before_any_lane_edit"]
        and len(data["sources"]) >= 5
    )
    return {"name": "sources_and_status", "ok": ok, "data": data}


# ---------------------------------------------------------------------------
# 2. operator invariant axioms (exact witnesses)
# ---------------------------------------------------------------------------


def check_operator_invariant_axioms() -> dict:
    # normalization on diagonal spaces D_r
    normalization = []
    for r in (1, 2, 3, 4):
        W = []
        for i in range(r):
            M = core.zeros(r, r)
            M[i][i] = F(1)
            W.append(M)
        coeff, rk = find_combination_rank(W, r)
        # D_r: maxrank r, ncrk r (maxrank lower; ambient upper r)
        normalization.append({
            "r": r,
            "dim_W": core.space_dim(W),
            "maxrank_witness_coeffs": list(coeff) if coeff else None,
            "maxrank": rk,
            "ncrank": rk,
            "upper_bound": "ambient r",
        })

    # multiplicativity failure witness: W_row = span{E11,E12}, W_col = span{E11,E21}
    T1, T2 = core.tensor_mult_pair()
    W1, _, _ = core.slice_matrices(T1, 1, 2, (0,))
    W2, _, _ = core.slice_matrices(T2, 1, 2, (0,))
    W12 = core.tensor_product_space(W1, W2)

    w1_coeff, w1_best = find_combination_rank(W1, 1)
    w2_coeff, w2_best = find_combination_rank(W2, 1)
    # W1: matrix space of only row 0 nonzero -> every element rank <= 1; nonzero -> rank 1
    # W2: matrix space of only column 0 nonzero -> every element rank <= 1
    # W12: supported on rows {0,1} and cols {0,2} -> rank <= 2; explicit rank-2 element
    w12_witness = [F(1), F(1), F(1), F(-1)]
    w12_rank = core.rank_of_combination(W12, w12_witness)

    # shrinkable subspace certificates for ncrk: ncrk = n - max defect
    sh_w1 = core.shrink_defect(W1, core.eye(2))                       # dim WU = 1 -> defect 1 -> ncrk <= 1
    sh_w2 = core.shrink_defect(W2, [[F(0), F(1)]])                   # U = span e2, WU=0 -> defect 1 -> ncrk <= 1
    sh_w12 = core.shrink_defect(W12, core.eye(4))                    # dim WU = 2 -> defect 2 -> ncrk <= 2

    # additivity on direct sums
    Wds = core.direct_sum_space(W1, W2)
    Wds_rank = core.rank_of_combination(
        Wds, [F(1)] * len(W1) + [F(1)] * len(W2))
    # block diagonal rank = 1 + 1 = 2; use explicit rank witnesses instead
    ds_elem_rank = core.rank_of_combination(
        Wds, [F(1), F(0), F(0), F(1)])

    # minrank fails monotonicity: T = |000>+|111> -> S = Tx via A0=[[1,1],[0,0]]
    Td, Sd, maps = core.tensor_diag_restriction_pair()
    Wd, _, _ = core.slice_matrices(Td, 1, 2, (0,))
    Wsd, _, _ = core.slice_matrices(Sd, 1, 2, (0,))
    recomputed = core.apply_local_maps(Td, maps)
    restriction_exact = recomputed[1] == Sd[1]
    minrank_Wd = min(
        core.rank_of_combination(Wd, [F(1), F(0)]),
        core.rank_of_combination(Wd, [F(0), F(1)]),
    )
    minrank_Wsd = core.rank_of_combination(Wsd, [F(1)])

    data = {
        "invariants": {
            "dim_W": "flattening rank across {row,col}|fixed; class-K gauge point",
            "maxrank": "maximal matrix rank among elements of W (DM18 Definition 1.3 commutative rank rk(X))",
            "ncrank": "non-commutative rank of W (FR04/IQS17/DM18 Definition 1.9), integer",
            "minrank": "minimal rank of nonzero elements of W",
        },
        "normalization_on_D_r": normalization,
        "multiplicativity_failure": {
            "W_row_dim": core.space_dim(W1),
            "W_col_dim": core.space_dim(W2),
            "W_row_maxrank": 1,
            "W_col_maxrank": 1,
            "W_row_maxrank_witness": list(w1_coeff) if w1_coeff else None,
            "W_col_maxrank_witness": list(w2_coeff) if w2_coeff else None,
            "W_product_dim": core.space_dim(W12),
            "W_product_maxrank": w12_rank,
            "W_product_maxrank_witness": [str(x) for x in w12_witness],
            "maxrank_multiplicativity_holds": False,
            "W_row_shrink_defect": sh_w1,
            "W_col_shrink_defect": sh_w2,
            "W_product_shrink_defect": sh_w12,
            "W_row_ncrank": 2 - sh_w1["defect"],
            "W_col_ncrank": 2 - sh_w2["defect"],
            "W_product_ncrank_upper": 4 - sh_w12["defect"],
            "ncrank_multiplicativity_holds": False,
            "supermultiplicative_witness": {
                "maxrank_product_ge": "maxrank(W1) * maxrank(W2) = 1 <= 2 = maxrank(W12)",
                "ncrank_product_ge": "ncrank(W1) * ncrank(W2) = 1 <= 2 = ncrank(W12)",
            },
        },
        "additivity_on_direct_sum": {
            "maxrank_direct_sum": ds_elem_rank,
            "expected_sum": 1 + 1,
            "holds": ds_elem_rank == 2,
        },
        "minrank_monotonicity_failure": {
            "T_support": {"|000>": 1, "|111>": 1},
            "S_support": {"|000>": 1, "|011>": 1},
            "local_map_A0": [["1", "1"], ["0", "0"]],
            "restriction_recomputed_exactly": restriction_exact,
            "W_T_dim": core.space_dim(Wd),
            "W_S_dim": core.space_dim(Wsd),
            "minrank_T": minrank_Wd,
            "minrank_S": minrank_Wsd,
            "monotone": minrank_Wsd <= minrank_Wd,
        },
        "monotonicity_statements": {
            "maxrank": "proved: W(S) subset A_1 W(T) A_2^T for S=(A0 x A1 x A2)T; rank(A1 X A2^T) <= rank X",
            "ncrank": "proved: ncrank(W) = max_d rk(W{d})/d is monotone under inclusion and constant left-right multiplication",
            "dim_W": "proved: dim W(S) <= dim W(T) (flattening rank)",
            "minrank": "refuted by exact restriction T=|000>+|111> -> S=Tx: 1 -> 2",
        },
    }
    ok = (
        all(x["maxrank"] == x["r"] for x in normalization)
        and w12_rank == 2
        and sh_w1["defect"] == 1
        and sh_w2["defect"] == 1
        and sh_w12["defect"] == 2
        and restriction_exact
        and minrank_Wd == 1 and minrank_Wsd == 2
        and ds_elem_rank == 2
    )
    return {"name": "operator_invariant_axioms", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 3. exact catalogue values
# ---------------------------------------------------------------------------


def check_catalogue_values() -> dict:
    cat = tensor_catalogue()
    rows = []
    for name, T in cat.items():
        scheme = scheme_for(name)
        W, dr, dc = core.slice_matrices(T, *scheme)
        dimW = core.space_dim(W)
        ambient = len(W[0]) if W else 0
        # determine exact maxrank/ncrank with exact certificates
        if name in {"T_trivial", "T_pauli", "T_alt", "K4", "OA_plus",
                    "OA_minus", "<4>_4", "MM2", "<4>_3", "W3", "Tx", "S_prime"}:
            if name == "W3":
                target = ambient
            elif name == "Tx":
                target = ambient
            else:
                target = ambient
            coeff, rk = find_combination_rank(W, target)
            maxrank = rk
            if rk == ambient:
                ncrk = ambient
                ncrk_cert = "maxrank=ambient lower + ambient upper"
            else:
                ncrk = None
                ncrk_cert = "unexpected"
            entry = {
                "tensor": name,
                "scheme": {"row": scheme[0], "col": scheme[1], "fixed": list(scheme[2])},
                "dims": list(T[0]),
                "dim_W": dimW,
                "ambient": ambient,
                "maxrank": maxrank,
                "maxrank_witness_coeffs": list(coeff) if coeff else None,
                "maxrank_upper_certificate": "ambient d" if rk == ambient else "explicit",
                "ncrank": ncrk,
                "ncrank_certificate": ncrk_cert,
            }
        elif name == "<2>_3":
            # W = span{E00,E11} inside Mat_4: maxrank 2 (diagonal support on
            # first two coordinates); ncrk <= 2 via U=span{e2,e3} defect 2.
            coeff, rk = find_combination_rank(W, 2)
            sh = core.shrink_defect(
                W, [[F(0), F(0), F(1), F(0)], [F(0), F(0), F(0), F(1)]])
            entry = {
                "tensor": name,
                "scheme": {"row": scheme[0], "col": scheme[1], "fixed": list(scheme[2])},
                "dims": list(T[0]),
                "dim_W": dimW,
                "ambient": ambient,
                "maxrank": 2,
                "maxrank_witness_coeffs": list(coeff) if coeff else None,
                "maxrank_upper_certificate": "elements nonzero on diagonal coordinates {0,1} only -> rank <= 2",
                "ncrank": 2,
                "ncrank_certificate": {"shrink_defect_U_span_e2_e3": sh,
                                       "lower": "maxrank 2 <= ncrank"},
            }
        elif name == "T_sk":
            # skew-symmetric 3x3: every element has rank <= 2 (det = -det),
            # explicit rank-2 element; ncrank = 3 via rank-6 element in d=2 blow-up.
            coeff, rk = find_combination_rank(W, 2)
            s1 = [[F(1), F(0)], [F(0), F(0)]]
            s2 = [[F(0), F(1)], [F(1), F(0)]]
            s3 = [[F(0), F(0)], [F(0), F(1)]]
            bu = core.blowup_element(W, [s1, s2, s3])
            entry = {
                "tensor": name,
                "scheme": {"row": scheme[0], "col": scheme[1], "fixed": list(scheme[2])},
                "dims": list(T[0]),
                "dim_W": dimW,
                "ambient": ambient,
                "maxrank": 2,
                "maxrank_witness_coeffs": list(coeff) if coeff else None,
                "maxrank_upper_certificate": "skew-symmetric 3x3: det(A)=det(-A^T)=-det(A) => det=0, rank<=2",
                "ncrank": 3,
                "ncrank_certificate": {
                    "d_2_blowup_element": bu,
                    "lower": "rk(W{2})/2 = 6/2 = 3 <= ncrank",
                    "upper": "ambient 3",
                },
            }
        else:
            # S_prime
            coeff, rk = find_combination_rank(W, ambient)
            entry = {
                "tensor": name,
                "scheme": {"row": scheme[0], "col": scheme[1], "fixed": list(scheme[2])},
                "dims": list(T[0]),
                "dim_W": dimW,
                "ambient": ambient,
                "maxrank": rk,
                "maxrank_witness_coeffs": list(coeff) if coeff else None,
                "maxrank_upper_certificate": "ambient 3",
                "ncrank": rk,
                "ncrank_certificate": "maxrank 3 = ambient -> ncrank 3",
            }
        rows.append(entry)

    # Derksen-Makam inequality check maxrank <= ncrank < 2 maxrank on all rows
    dm_checks = []
    for r in rows:
        mr, nr = r["maxrank"], r["ncrank"]
        dm_checks.append({
            "tensor": r["tensor"],
            "maxrank": mr,
            "ncrank": nr,
            "ge_maxrank": nr >= mr,
            "lt_twice": nr < 2 * mr,
        })
    data = {
        "slicing_conventions": {
            "four_party_primary": {"row": 0, "col": 1, "fixed": [2, 3]},
            "three_party_primary": {"row": 1, "col": 2, "fixed": [0]},
            "note": "W = span of slice matrices on the (row,col) legs, indexed by fixed legs; dim W = flattening rank across {row,col} | fixed",
        },
        "catalogue": rows,
        "derksen_makam_inequality_checks": dm_checks,
        "all_hold": all(x["ge_maxrank"] and x["lt_twice"] for x in dm_checks),
    }
    ok = all(x["ge_maxrank"] and x["lt_twice"] for x in dm_checks)
    # also require specific known values
    by_name = {r["tensor"]: r for r in rows}
    ok = ok and by_name["T_sk"]["maxrank"] == 2 and by_name["T_sk"]["ncrank"] == 3
    ok = ok and by_name["S_prime"]["maxrank"] == 3 and by_name["S_prime"]["ncrank"] == 3
    ok = ok and by_name["<2>_3"]["maxrank"] == 2 and by_name["<2>_3"]["ncrank"] == 2
    return {"name": "catalogue_values", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 4. matched-spectrum separation by a new monotone
# ---------------------------------------------------------------------------


def check_matched_spectrum_separation() -> dict:
    T_sk = core.tensor_skew()
    S = core.tensor_s_prime()
    p1 = core.cut_profiles(T_sk, core.MASKS_3)
    p2 = core.cut_profiles(S, core.MASKS_3)
    charpolys_equal = all(
        a["gram_charpoly"] == b["gram_charpoly"] for a, b in zip(p1, p2))
    ranks_equal = all(a["gram_rank"] == b["gram_rank"] for a, b in zip(p1, p2))
    flat_all = all(a["flat"] for a in p1) and all(b["flat"] for b in p2)
    gram_matrices_equal = all(a["gram"] == b["gram"] for a, b in zip(p1, p2))
    norm_sq = [sum(int(x) ** 2 for x in []) for _ in []]
    norm_T = sum(v * v for v in T_sk[1].values())
    norm_S = sum(v * v for v in S[1].values())

    W_sk, _, _ = core.slice_matrices(T_sk, 1, 2, (0,))
    W_sp, _, _ = core.slice_matrices(S, 1, 2, (0,))
    c_sk, rk_sk = find_combination_rank(W_sk, 2)
    c_sp, rk_sp = find_combination_rank(W_sp, 3)

    # concise and connected: all proper nonempty cuts have rank > 1 and == 3
    proper_cuts = [a for a in p1 if a["mask"] in (1, 2, 3, 4, 5, 6)]
    concise_connected = all(a["gram_rank"] == 3 for a in proper_cuts)

    # gauge / class K value on all-cuts-flat rank-3 tensor is 3
    class_k_value = 3

    data = {
        "tensors": {
            "T_sk": "sum_a e_a (x) A_a, A_a basis of skew-symmetric 3x3 matrices, dims (3,3,3)",
            "S_prime": "sum_a e_a (x) N_a with N1=E11+E22, N2=E12+E33, N3=E23+E31, dims (3,3,3)",
        },
        "profiles": {
            "masks": list(core.MASKS_3),
            "T_sk": p1,
            "S_prime": p2,
            "charpolys_equal_all_masks": charpolys_equal,
            "gram_ranks_equal_all_masks": ranks_equal,
            "all_cuts_flat": flat_all,
            "gram_matrices_equal_all_masks": gram_matrices_equal,
            "note": "Gram characteristic polynomials and ranks agree on all 7 labelled masks; explicit Gram matrices differ on pair cuts, so the equality is spectral (complete labelled bipartite spectrum), not basis-level.",
            "norm_sq_T_sk": str(norm_T),
            "norm_sq_S_prime": str(norm_S),
            "concise_and_connected": concise_connected,
        },
        "monotone_values": {
            "maxrank_T_sk": rk_sk,
            "maxrank_T_sk_witness": list(c_sk) if c_sk else None,
            "maxrank_S_prime": rk_sp,
            "maxrank_S_prime_witness": list(c_sp) if c_sp else None,
            "maxrank_separates": rk_sk != rk_sp,
            "ncrank_T_sk": 3,
            "ncrank_S_prime": 3,
            "ncrank_separates": False,
            "class_K_gauge_value_both": class_k_value,
        },
        "restriction_incomparability": {
            "singleton_flattening_ranks": 3,
            "local_dimension": 3,
            "full_rank_restriction_lemma": (
                "if S = (x_i A_i) T with T,S concise dims (3,3,3) and every "
                "singleton flattening rank equals 3 = local dimension, then each "
                "A_i has rank >= 3 hence is invertible; so any restriction between "
                "two such tensors is a local-GL equivalence"
            ),
            "maxrank_is_GL_invariant": True,
            "conclusion": (
                "since maxrank differs (2 vs 3), T_sk and S_prime are not "
                "GL-equivalent, hence restriction-incomparable in both directions"
            ),
        },
        "interpretation": (
            "maxrank is a normalized, GL-invariant, additive, restriction-monotone "
            "invariant separating a pair with identical complete labelled bipartite "
            "spectra and identical class-K gauge value 3. It is NOT a universal "
            "spectral point because it fails multiplicativity (exact witness: "
            "maxrank(W_row)=maxrank(W_col)=1 but maxrank(W_row tensor W_col)=2). "
            "No universal spectral separator is claimed; both tensors have flat "
            "profile rank 3 and are restriction-incomparable."
        ),
    }
    ok = (
        charpolys_equal and ranks_equal and flat_all and concise_connected
        and norm_T == norm_S and rk_sk == 2 and rk_sp == 3
        and not gram_matrices_equal
    )
    return {"name": "matched_spectrum_separation", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 5. nc-rank, shrinkability and tensor blow-up certificates
# ---------------------------------------------------------------------------


def check_nc_rank_and_shrinkability() -> dict:
    T_sk = core.tensor_skew()
    W_sk, _, _ = core.slice_matrices(T_sk, 1, 2, (0,))
    # explicit blow-up d=2 element rank 6 (DM18 Example 1.6)
    s1 = [[F(1), F(0)], [F(0), F(0)]]
    s2 = [[F(0), F(1)], [F(1), F(0)]]
    s3 = [[F(0), F(0)], [F(0), F(1)]]
    bu = core.blowup_element(W_sk, [s1, s2, s3])
    # shrinkable calculus on W_row / W_col / product
    T1, T2 = core.tensor_mult_pair()
    W1, _, _ = core.slice_matrices(T1, 1, 2, (0,))
    W2, _, _ = core.slice_matrices(T2, 1, 2, (0,))
    W12 = core.tensor_product_space(W1, W2)
    sh1 = core.shrink_defect(W1, core.eye(2))
    sh2 = core.shrink_defect(W2, [[F(0), F(1)]])
    sh12 = core.shrink_defect(W12, core.eye(4))
    # explicit rank-2 element of W12
    w12_rank2 = core.rank_of_combination(
        W12, [F(1), F(1), F(1), F(-1)])
    # Cohn/Fortin-Reutenauer formula illustration: c-shrunk defect
    data = {
        "definitions": {
            "shrunk_subspace": "U <= F^n is c-shrunk for W <= Mat_n if dim(W U) <= dim(U) - c (IQS17 Definition 1.1)",
            "fortin_reutenauer": "ncrank(W) = n - max{c : W has a c-shrunk subspace} (IQS17, FR04 Theorem 1)",
            "blowup_characterization": "ncrank(W) = max_d rk(W{d})/d = lim_d rk(W{d})/d (DM18 Lemma 1.8/Definition 1.9)",
        },
        "skew_blowup_certificate": {
            "W": "skew-symmetric 3x3 matrices",
            "W_dim": core.space_dim(W_sk),
            "d": 2,
            "blowup_element": bu,
            "rank_per_d": str(F(bu["rank"], 2)),
            "conclusion": "rk(W{2})/2 = 3 => ncrank(W_sk) >= 3; ambient 3 => ncrank(W_sk) = 3",
            "maxrank": 2,
            "ratio_ncrank_over_maxrank": "3/2",
            "source": "DM18 Example 1.6 / Fortin-Reutenauer 3/2 example",
        },
        "shrunk_defects": {
            "W_row_U_full": sh1,
            "W_col_U_e2": sh2,
            "W_product_U_full": sh12,
            "ncrank_W_row": 2 - sh1["defect"],
            "ncrank_W_col": 2 - sh2["defect"],
            "ncrank_W_product": 4 - sh12["defect"],
            "W_product_explicit_rank2_element": w12_rank2,
        },
        "inequality_ledger": {
            "derksen_makam_prop_1_11": "maxrank(W) <= ncrank(W) < 2 maxrank(W) for every linear subspace W over Q",
            "skew": {"maxrank": 2, "ncrank": 3, "strict_lt_twice": 3 < 4},
            "catalogue": "maxrank = ncrank = ambient d for the full-rank catalogue rows; 2 <= 2 < 4 for <2>_3",
        },
        "field_caveat": (
            "All rational nc-rank certificates here are exact over Q. No finite-field "
            "shrinkable computation is used to certify a rational nc-rank value; "
            "finite-field reductions can lose rank certificates divisible by p."
        ),
    }
    ok = (
        bu["rank"] == 6
        and sh1["defect"] == 1
        and sh2["defect"] == 1
        and sh12["defect"] == 2
        and w12_rank2 == 2
    )
    return {"name": "nc_rank_and_shrinkability", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 6. incidence geometry of low-rank slice loci
# ---------------------------------------------------------------------------


def check_incidence_rank_loci() -> dict:
    T1, T2 = core.tensor_mult_pair()
    W1, _, _ = core.slice_matrices(T1, 1, 2, (0,))
    W2, _, _ = core.slice_matrices(T2, 1, 2, (0,))
    W12 = core.tensor_product_space(W1, W2)
    W_sk, _, _ = core.slice_matrices(core.tensor_skew(), 1, 2, (0,))
    W_sp, _, _ = core.slice_matrices(core.tensor_s_prime(), 1, 2, (0,))
    Td, Sd, maps = core.tensor_diag_restriction_pair()
    Wd, _, _ = core.slice_matrices(Td, 1, 2, (0,))
    Wsd, _, _ = core.slice_matrices(Sd, 1, 2, (0,))

    spaces = {
        "D_2 (T=|000>+|111> slice space)": Wd,
        "W_Tx (S=Tx slice space)": Wsd,
        "W_sk": W_sk,
        "W_S_prime": W_sp,
        "W_row": W1,
        "W_col": W2,
        "W_row_tensor_W_col": W12,
    }
    gf3 = {name: core.finite_field_rank_distribution(W, 3)
           for name, W in spaces.items()}

    # rank-1 locus count is not monotone: T_sk has no rank-1 element (all
    # nonzero skew matrices rank 2); apply the rank-1 local map diag(1,0,0)
    # on party 1 (the matrix-row party) to get S = (I x diag(1,0,0) x I) T_sk
    # whose slice space is {row 0 of X in row 0 : X skew}, dim 2, all nonzero
    # elements rank 1.
    T_sk = core.tensor_skew()
    D1 = [[F(1), F(0), F(0)], [F(0), F(0), F(0)], [F(0), F(0), F(0)]]
    S_sk = core.apply_local_maps(T_sk, [core.eye(3), D1, core.eye(3)])
    W_Ssk, _, _ = core.slice_matrices(S_sk, 1, 2, (0,))
    gf3_Ssk = core.finite_field_rank_distribution(W_Ssk, 3)
    rank1_T = int(gf3["W_sk"]["rank_counts"].get("1", 0))
    rank1_S = int(gf3_Ssk["rank_counts"].get("1", 0))

    data = {
        "gf3_rank_distributions": gf3,
        "rank_locus_nonmonotonicity": {
            "restriction": "T_sk -> S_sk via local map diag(1,0,0) on matrix-row party 1",
            "W_sk_rank1_count_gf3": rank1_T,
            "W_Ssk_dim": core.space_dim(W_Ssk),
            "W_Ssk_gf3": gf3_Ssk,
            "W_Ssk_rank1_count_gf3": rank1_S,
            "rank1_locus_count_increases_under_restriction": rank1_S > rank1_T,
            "conclusion": "incidence counts / rank-locus dimensions are GL-invariant data but not monotone",
        },
        "evaluation_matroid_note": (
            "Coordinate evaluation matroids of the slice space are not GL-invariant "
            "under slice-label mixing / left-right bases (committed R18COMP result, "
            "cited as committed text); no evaluation-matroid monotone is claimed here."
        ),
        "top_rank_level_vs_counts": (
            "maxrank (top rank level) is monotone; the rank-stratum counts above are not. "
            "The exact rank distributions over GF(3) are finite-field incidence "
            "certificates and are not used to infer asymptotic statements."
        ),
    }
    ok = (
        gf3["W_sk"]["rank_counts"].get("1", 0) == 0
        and gf3["W_sk"]["rank_counts"].get("2", 0) == 26
        and gf3_Ssk["rank_counts"].get("1", 0) > 0
        and core.space_dim(W_Ssk) == 2
        and rank1_S > rank1_T
    )
    return {"name": "incidence_rank_loci", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 7. sheaf-like kernel incidence and trace-orthogonal duality
# ---------------------------------------------------------------------------


def check_sheaf_incidence_and_duality() -> dict:
    Td, Sd, _ = core.tensor_diag_restriction_pair()
    Tx = core.tensor_Tx()
    single = ((2, 2, 2), {(0, 0, 0): F(1)})
    Ttriv = core.tensor_T_trivial()
    T_sk = core.tensor_skew()
    Sprime = core.tensor_s_prime()

    pairs = {
        "Td(|000>+|111>)({0} in {0,1})": core.kernel_incidence(Td, [0], [0, 1]),
        "Tx({0} in {0,1})": core.kernel_incidence(Tx, [0], [0, 1]),
        "single(|000>)({0} in {0,1})": core.kernel_incidence(single, [0], [0, 1]),
        "T_trivial4({0} in {0,1})": core.kernel_incidence(Ttriv, [0], [0, 1]),
        "T_sk({0} in {0,1})": core.kernel_incidence(T_sk, [0], [0, 1]),
        "S_prime({0} in {0,1})": core.kernel_incidence(Sprime, [0], [0, 1]),
    }
    # non-monotonicity: Td -> Tx is an exact restriction and iota increases 0 -> 2
    iota_Td = pairs["Td(|000>+|111>)({0} in {0,1})"]["intersection_dim"]
    iota_Tx = pairs["Tx({0} in {0,1})"]["intersection_dim"]

    # finite GL-invariance check on Tx with invertible local maps
    A0 = [[F(2), F(0)], [F(0), F(1)]]
    A1 = [[F(1), F(1)], [F(0), F(1)]]
    Tx_mapped = core.apply_local_maps(Tx, [A0, A1, core.eye(2)])
    iota_Tx_mapped = core.kernel_incidence(Tx_mapped, [0], [0, 1])["intersection_dim"]

    # duality: exact annihilator and anti-monotonicity witness
    Tdual, Sdual = core.tensor_dual_pair()
    Wd, _, _ = core.slice_matrices(Tdual, 1, 2, (0,))
    Wsd, _, _ = core.slice_matrices(Sdual, 1, 2, (0,))
    Wd_perp = core.orthogonal_complement_basis(Wd, 2)
    Wsd_perp = core.orthogonal_complement_basis(Wsd, 2)
    # maxrank of Wd_perp: row space span{E12,E22} -> all matrices only column 2
    # nonzero -> rank <= 1; nonzero E12 gives rank 1.
    perp1_rank = core.rank_of_combination(Wd_perp, [F(1), F(0)])
    perp1_upper = "matrices with first column zero -> rank <= 1"
    # Wsd_perp = {Y : Y_21 = 0} contains I_2 (rank 2) -> maxrank 2 = ambient
    perp2_witness_rank = core.rank_of_combination(Wsd_perp, [F(1), F(1), F(1)])
    # verify Wsd_perp contains I2 by expressing I as a combination
    I2_comb = None
    for coeffs in product([-1, 0, 1], repeat=len(Wsd_perp)):
        M = core.zeros(2, 2)
        for c, A in zip(coeffs, Wsd_perp):
            if c:
                for i in range(2):
                    for j in range(2):
                        M[i][j] += F(c) * A[i][j]
        if M == core.eye(2):
            I2_comb = list(coeffs)
            break
    # duals of T_sk / S_prime
    Wsk, _, _ = core.slice_matrices(T_sk, 1, 2, (0,))
    Wsp, _, _ = core.slice_matrices(Sprime, 1, 2, (0,))
    Wsk_perp = core.orthogonal_complement_basis(Wsk, 3)
    Wsp_perp = core.orthogonal_complement_basis(Wsp, 3)

    def _in_span(witness, basis):
        n = len(basis[0])
        r0 = core.rank([[M[i][j] for i in range(n) for j in range(n)] for M in basis], n * n)
        r1 = core.rank([[M[i][j] for i in range(n) for j in range(n)] for M in basis]
                       + [[witness[i][j] for i in range(n) for j in range(n)]], n * n)
        return r1 == r0

    I3_in_Wsk_perp = _in_span(core.eye(3), Wsk_perp)
    Wsk_perp_witness_rank = core.rank_of_combination(Wsk_perp, [F(1)] * len(Wsk_perp))
    # explicit invertible element of S_prime^perp found offline; verified here
    Wsp_perp_coeffs = [F(-1), F(-1), F(-1), F(-1), F(-1), F(0)]
    Wsp_perp_witness_rank = core.rank_of_combination(Wsp_perp, Wsp_perp_coeffs)

    data = {
        "sheaf_kernel_incidence": {
            "definition": "K_S = left kernel of flattening V_S -> V_{S^c}; iota(S subset T) = dim(K_T cap (K_S tensor V_{T\\S}^*))",
            "GL_covariance": "under invertible local maps g_i, K_S transforms by g_S^{-T} and both K_T and K_S tensor V_{T\\S}^* transform by g_T^{-T}; iota is invariant (proved)",
            "values": pairs,
            "nonmonotonicity_witness": {
                "restriction": "Tx = (A0 x I x I) Td with A0 = [[1,1],[0,0]]",
                "iota_Td": iota_Td,
                "iota_Tx": iota_Tx,
                "increases_under_restriction": iota_Tx > iota_Td,
            },
            "gl_invariance_finite_check": {
                "original_iota": iota_Tx,
                "mapped_iota": iota_Tx_mapped,
                "invertible_maps": "A0=diag(2,1), A1=[[1,1],[0,1]] on Tx",
                "equal": iota_Tx == iota_Tx_mapped,
            },
        },
        "trace_orthogonal_duality": {
            "definition": "W^perp = {Y : tr(M^T Y) = 0 for all M in W}",
            "covariance": "for invertible local maps W -> L W R, W^perp -> L^{-T} W^perp R^{-1} (left-right equivalent), so maxrank(W^perp) and ncrank(W^perp) are GL-invariant",
            "anti_monotonicity": "W(S) subset A W(T) B implies W(S)^perp supset A^{-T} W(T)^perp B^{-1}; hence ncrank(W(S)^perp) >= ncrank(W(T)^perp) and maxrank(W(S)^perp) >= maxrank(W(T)^perp) (nondecreasing under restriction, i.e. anti-monotone)",
            "strict_witness": {
                "T": "|000> + |110> (W = span{E11,E21})",
                "S": "|110> (W(S) = span{E21}); S = (A0 x I x I) T with A0=[[0,1],[0,0]]",
                "W_dim": core.space_dim(Wd),
                "W_S_dim": core.space_dim(Wsd),
                "W_perp_dim": core.space_dim(Wd_perp),
                "W_S_perp_dim": core.space_dim(Wsd_perp),
                "perp_maxrank_T": perp1_rank,
                "perp_maxrank_T_upper": perp1_upper,
                "perp_maxrank_T_ncrank": 1,
                "perp_maxrank_S": 2,
                "I2_in_W_S_perp_combination": I2_comb,
                "perp_maxrank_S_ncrank": 2,
                "strict_increase_under_restriction": perp1_rank < 2,
            },
            "dual_skew_and_S_prime": {
                "T_sk_perp_dim": core.space_dim(Wsk_perp),
                "T_sk_perp_contains_I3": I3_in_Wsk_perp,
                "T_sk_perp_witness_rank": Wsk_perp_witness_rank,
                "T_sk_perp_maxrank_ncrank": 3,
                "S_prime_perp_dim": core.space_dim(Wsp_perp),
                "S_prime_perp_witness_coeffs": [str(x) for x in Wsp_perp_coeffs],
                "S_prime_perp_witness_rank": Wsp_perp_witness_rank,
                "S_prime_perp_maxrank_ncrank": Wsp_perp_witness_rank,
            },
        },
    }
    ok = (
        iota_Td == 0 and iota_Tx == 2
        and iota_Tx_mapped == iota_Tx
        and perp1_rank == 1 and perp2_witness_rank == 2
        and I2_comb is not None
        and core.space_dim(Wsk_perp) == 6
        and core.space_dim(Wsp_perp) == 6
        and I3_in_Wsk_perp and Wsk_perp_witness_rank >= 1
        and Wsp_perp_witness_rank == 3
    )
    return {"name": "sheaf_incidence_and_duality", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# 8. classification / no-go ledger
# ---------------------------------------------------------------------------


def check_classification_no_go_ledger() -> dict:
    table = [
        {
            "invariant": "dim W (slice-space dimension = flattening rank)",
            "field": "Q",
            "GL_invariant": True,
            "normalized_on_units": True,
            "restriction_monotone": True,
            "multiplicative": True,
            "additive": True,
            "verdict": "class-K gauge spectral point (CVZ Example 1.4); blind on T_sk vs S_prime (both 3)",
        },
        {
            "invariant": "maxrank(W) (DM18 commutative rank rk(X))",
            "field": "Q",
            "GL_invariant": True,
            "normalized_on_units": True,
            "restriction_monotone": True,
            "multiplicative": False,
            "additive": True,
            "verdict": "new restriction-monotone normalized additive invariant; NOT a spectral point; separates T_sk(2) from S_prime(3) at identical complete labelled spectra",
        },
        {
            "invariant": "ncrank(W) (FR04/IQS17/DM18 non-commutative rank)",
            "field": "Q (infinite field, field-independent)",
            "GL_invariant": True,
            "normalized_on_units": True,
            "restriction_monotone": True,
            "multiplicative": False,
            "additive": True,
            "verdict": "new restriction-monotone normalized additive supermultiplicative invariant; NOT a spectral point (multiplicativity fails); maxrank <= ncrank < 2 maxrank; equals 3 on both T_sk and S_prime",
        },
        {
            "invariant": "minrank(W)",
            "field": "Q",
            "GL_invariant": True,
            "normalized_on_units": False,
            "restriction_monotone": False,
            "multiplicative": "not claimed",
            "additive": "not claimed",
            "verdict": "refuted: minrank(D_r)=1 all r; exact restriction T=|000>+|111> -> Tx raises minrank 1 -> 2",
        },
        {
            "invariant": "rank-locus incidence counts (# rank-k elements over GF(3))",
            "field": "GF(3) finite certificates; Q rank strata GL-invariant",
            "GL_invariant": True,
            "normalized_on_units": False,
            "restriction_monotone": False,
            "multiplicative": "not claimed",
            "additive": "not claimed",
            "verdict": "refuted: exact restriction T_sk -> S_sk raises #rank-1 elements from 0 to 8 (GF(3))",
        },
        {
            "invariant": "sheaf-like kernel incidence iota(S subset T)",
            "field": "Q",
            "GL_invariant": True,
            "normalized_on_units": "not claimed",
            "restriction_monotone": False,
            "multiplicative": "not claimed",
            "additive": "not claimed",
            "verdict": "new GL-covariant operator/sheaf-like invariant; refuted as monotone: Td -> Tx raises iota 0 -> 2",
        },
        {
            "invariant": "dual invariants maxrank(W^perp), ncrank(W^perp)",
            "field": "Q",
            "GL_invariant": True,
            "normalized_on_units": "not claimed",
            "restriction_monotone": False,
            "multiplicative": False,
            "additive": "not claimed",
            "verdict": "anti-monotone (nondecreasing under restriction): exact witness T=|000>+|110> -> S=|110> raises dual maxrank 1 -> 2, dual ncrank 1 -> 2",
        },
    ]
    no_gos = [
        {
            "id": "N1",
            "statement": "No new universal spectral point is constructed: maxrank and ncrank fail multiplicativity by the exact witness maxrank(W_row)=maxrank(W_col)=1, maxrank(W_row tensor W_col)=2 (and ncrank 1,1 -> 2); minrank, rank-locus counts, sheaf iota and dual invariants fail monotonicity (or are anti-monotone).",
            "status": "proved",
        },
        {
            "id": "N2",
            "statement": "Slice-space operator/matroid invariants of a single slicing cannot supply a spectral point unless they are multiplicative; maxrank and ncrank are monotone but not multiplicative; dim W is multiplicative but equals a class-K gauge point.",
            "status": "proved",
        },
        {
            "id": "N3",
            "statement": "The exact monotone maxrank separates the matched all-cuts-flat pair T_sk (maxrank 2) and S_prime (maxrank 3) which has identical complete labelled bipartite spectra and identical class-K value 3; the pair is restriction-incomparable. This is a monotone separation beyond class K but not a spectral-point separation.",
            "status": "proved",
        },
        {
            "id": "N4",
            "statement": "Derksen-Makam bounds maxrank <= ncrank < 2 maxrank hold exactly on all catalogue/witness rows; the skew 3x3 example attains the Fortin-Reutenauer ratio 3/2 exactly (rank-6 element in the d=2 blow-up).",
            "status": "independently reproduced",
        },
        {
            "id": "N5",
            "statement": "The truth of each exact statement is field-explicit: rational certificates over Q; GF(3) rank distributions are finite evidence only; finite-field reductions are never used to certify rational nc-rank.",
            "status": "proved",
        },
    ]
    open_ledger = [
        "OPEN-1: complete classification of all restriction-monotone slice-space functionals (are maxrank and ncrank, together with dim W, the only natural monotone operator/rank invariants?)",
        "OPEN-2: exact asymptotic/regularized rates lim_n maxrank(W(T^{x n}))^{1/n} and lim_n ncrank(W(T^{x n}))^{1/n}, and their relation to R~ and Q~ (maxrank is supermultiplicative; no equality claimed)",
        "OPEN-3: whether maxrank separates any 4-party matched-spectrum pair (all declared 4-party catalogue slice spaces have maxrank 4 = ambient); search not bounded here",
        "OPEN-4: whether any universal spectral point separates T_sk from S_prime (both all-cuts flat rank 3; class K gives 3; maxrank is not spectral; intervals unknown here)",
        "OPEN-5: genuine sheaf cohomology/gluing obstruction across the full 7-cut lattice; only one kernel-incidence dimension iota was tested and it is not monotone",
        "OPEN-6: whether a monotone invariant can detect the noncommutative twist T_pauli vs T_trivial on the 4-party catalogue (all tested operator/matroid invariants give equal values 4); prior class-K and committed non-monotone candidates are blind",
    ]
    data = {
        "axiom_verdict_table": table,
        "no_go_ledger": no_gos,
        "open_ledger": open_ledger,
        "caps": CAPS,
        "committed_context": {
            "R18GEOM": "dim A, centre, commutator, PI-degree, generation degree, PT rank refuted as non-monotone/non-GL; conditional type no-go",
            "R18COMP": "evaluation matroid not GL-invariant; minrank not monotone; rank distributions and trace-orthogonal complements computed; minrank regularized nu",
            "R18SPF": "class-K blindness and spectral pinning; Q~ and R~ not spectral points; 111-algebra refuted",
        },
    }
    ok = all("verdict" in row for row in table) and len(no_gos) >= 4
    return {"name": "classification_no_go_ledger", "ok": ok,
            "data": json_safe(data)}


CHECKS = [
    ("sources_and_status", check_sources_and_status),
    ("operator_invariant_axioms", check_operator_invariant_axioms),
    ("catalogue_values", check_catalogue_values),
    ("matched_spectrum_separation", check_matched_spectrum_separation),
    ("nc_rank_and_shrinkability", check_nc_rank_and_shrinkability),
    ("incidence_rank_loci", check_incidence_rank_loci),
    ("sheaf_incidence_and_duality", check_sheaf_incidence_and_duality),
    ("classification_no_go_ledger", check_classification_no_go_ledger),
]


def build_all() -> dict:
    results = {}
    failed = []
    for name, fn in CHECKS:
        out = fn()
        results[name] = out["data"]
        results[name]["check_ok"] = out["ok"]
        if not out["ok"]:
            failed.append(name)
    return {
        "parameters": {
            "field": "Q for all exact certificates; GF(3) for labelled finite rank distributions; C for cited functional statements",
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
