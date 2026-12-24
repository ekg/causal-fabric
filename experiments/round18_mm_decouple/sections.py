"""Exact theorem/check assembly for Round-18 lane `round18_mm_decouple`."""

from __future__ import annotations

from fractions import Fraction
from typing import Any, Dict, List

from . import core


def _check(checks: List[Dict[str, Any]], name: str, ok: bool, detail: Any) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def group_family_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    rows = []
    # V4 twisted cocycle family
    v4mul = core.v4_table()
    v4_cocycles = [
        ("V4_trivial", v4mul, lambda a, b: 1),
        ("V4_pauli", v4mul, core.pauli_sign),
        ("V4_alternating", v4mul, core.alternating_sign),
    ]
    entries = []
    for name, mul, alpha in v4_cocycles:
        d = len(mul)
        gax = core.group_axioms(mul)
        cax = core.cocycle_axioms(mul, alpha, d)
        A, dims = core.group_cocycle_tensor(mul, alpha, d)
        Delta, ddims = core.delta_tensor(d)
        pA = core.profile_report(A, dims, name)
        pD = core.profile_report(Delta, ddims, "Delta_%d" % d)
        matched = (pA["ranks"] == pD["ranks"] == [d, d, d] and pA["all_flat"] and pD["all_flat"])
        entries.append({
            "name": name, "order": d, "group_axioms": gax, "cocycle_axioms": cax,
            "A_support": len(A), "Delta_support": len(Delta),
            "A_ranks": pA["ranks"], "Delta_ranks": pD["ranks"],
            "A_all_flat": pA["all_flat"], "Delta_all_flat": pD["all_flat"],
            "matched_flat_profile": bool(matched),
        })
    _check(checks, "v4_cocycle_family_matched_flat_profiles",
           all(e["group_axioms"]["group"] and e["cocycle_axioms"]["valid"]
               and e["matched_flat_profile"] for e in entries), entries)

    # Wedderburn certificates
    w_triv = core.wedderburn_v4("trivial")
    w_pauli = core.wedderburn_v4("pauli")
    # alternating sign gauge to trivial
    A_alt, dims_alt = core.group_cocycle_tensor(v4mul, core.alternating_sign, 4)
    A_triv, _ = core.group_cocycle_tensor(v4mul, lambda a, b: 1, 4)
    D = [[Fraction(1) if i == j else Fraction(0) for j in range(4)] for i in range(4)]
    for a in range(4):
        a1, a2 = (a >> 1) & 1, a & 1
        D[a][a] = Fraction(-1 if (a1 * a2) % 2 else 1)
    gauge_img, _ = core.apply_local_maps(A_alt, dims_alt, [D, D, D])
    alt_gauge_ok = (gauge_img == A_triv and core.det_matrix(D) != 0)

    ws3 = core.wedderburn_s3()
    wd4 = core.wedderburn_d4()
    wz = core.wedderburn_z2_3_pauli()

    wed = {
        "V4_trivial": w_triv["certificate"],
        "V4_pauli": w_pauli["certificate"],
        "V4_alternating_sign_gauge_to_trivial": bool(alt_gauge_ok),
        "S3_trivial": ws3["certificate"],
        "S3_rep_hom": ws3["rep_hom_ok"],
        "D4_trivial": wd4["certificate"],
        "D4_rep_hom": wd4["rep_hom_ok"],
        "Z2_3_pauli": wz["certificate"],
        "Z2_3_pauli_rep_hom": wz["rep_hom_ok"],
    }
    wed_ok = (
        w_triv["certificate"]["algebra_mult_equals_A"]
        and w_pauli["certificate"]["algebra_mult_equals_A"]
        and alt_gauge_ok
        and ws3["certificate"]["algebra_mult_equals_A"] and ws3["rep_hom_ok"]
        and wd4["certificate"]["algebra_mult_equals_A"] and wd4["rep_hom_ok"]
        and wz["certificate"]["algebra_mult_equals_A"] and wz["rep_hom_ok"]
    )
    _check(checks, "wedderburn_maps_exact", bool(wed_ok), wed)

    # Additional groups: Z3, Z4, S3, D4, Q8, Z2^3_pauli profiles
    group_specs = [
        ("Z3_trivial", core.cyclic_table(3), lambda a, b: 1),
        ("Z4_trivial", core.cyclic_table(4), lambda a, b: 1),
        ("S3_trivial", core.s3_table_and_perms()[2], lambda a, b: 1),
        ("D4_trivial", core.d4_table(), lambda a, b: 1),
        ("Q8_trivial", core.q8_table(), lambda a, b: 1),
        ("Z2_3_pauli", core.z2_3_table(), core.z2_3_pauli),
    ]
    for name, mul, alpha in group_specs:
        d = len(mul)
        gax = core.group_axioms(mul)
        cax = core.cocycle_axioms(mul, alpha, d)
        A, dims = core.group_cocycle_tensor(mul, alpha, d)
        Delta, ddims = core.delta_tensor(d)
        pA = core.profile_report(A, dims, name)
        pD = core.profile_report(Delta, ddims, "Delta_%d" % d)
        matched = (pA["ranks"] == pD["ranks"] == [d, d, d] and pA["all_flat"] and pD["all_flat"])
        rows.append({
            "name": name, "order": d, "group_axioms": gax, "cocycle_axioms": cax,
            "A_support": len(A), "A_ranks": pA["ranks"], "Delta_ranks": pD["ranks"],
            "A_all_flat": pA["all_flat"], "Delta_all_flat": pD["all_flat"],
            "matched_flat_profile": bool(matched),
        })
    _check(checks, "group_cocycle_profiles_all_matched_flat",
           all(r["group_axioms"]["group"] and r["cocycle_axioms"]["valid"]
               and r["matched_flat_profile"] for r in rows), rows)

    # Degree / sum-of-squares / threshold data
    degree_rows = [
        {"name": "V4_trivial", "degrees": [1, 1, 1, 1]},
        {"name": "V4_pauli", "degrees": [2]},
        {"name": "V4_alternating", "degrees": [1, 1, 1, 1]},
        {"name": "S3_trivial", "degrees": [1, 1, 2]},
        {"name": "D4_trivial", "degrees": [1, 1, 1, 1, 2]},
        {"name": "Q8_trivial_cited_split_over_C", "degrees": [1, 1, 1, 1, 2]},
        {"name": "Z2_3_pauli", "degrees": [2, 2]},
    ]
    for r in degree_rows:
        r["sum_squares"] = sum(n * n for n in r["degrees"])
        r["N"] = max(r["degrees"])
        r["t1_count"] = sum(1 for n in r["degrees"] if n == 1)
        r["noncommutative"] = bool(r["N"] >= 2)
    _check(checks, "degree_sum_of_squares_and_types",
           all(r["sum_squares"] == (4 if r["name"].startswith("V4") else
                                    6 if r["name"].startswith("S3") else 8)
               for r in degree_rows)
           and all((r["N"] >= 2) == (r["t1_count"] < r["sum_squares"]) for r in degree_rows),
           degree_rows)

    return {
        "v4_cocycle_rows": entries,
        "group_rows": rows,
        "wedderburn": wed,
        "degree_rows": degree_rows,
        "theorem_D1": (
            "For every finite group G of order d and every normalised unit-modulus "
            "2-cocycle alpha, the twisted group algebra C^alpha[G] is semisimple "
            "and Wedderburn-decomposes as a direct sum of matrix algebras of "
            "degrees n_r with sum n_r^2 = d. Under the resulting invertible "
            "linear map Q on each of the three parties (Q^T x Q^T x Q^{-1}) "
            "A_{G,alpha} equals the direct sum of matrix-algebra multiplication "
            "tensors of block sizes n_r; exact certificates: V4 trivial/Pauli/"
            "alternating, S3, D4, Z2^3_Pauli."
        ),
    }


def slice_space_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    patterns = [
        ("Delta_4", [1, 1, 1, 1]),
        ("M_2_block", [2]),
        ("S3_block", [1, 1, 2]),
        ("D4_block", [1, 1, 1, 1, 2]),
        ("Z2_3_pauli_block", [2, 2]),
    ]
    rows = []
    for name, degs in patterns:
        cert = core.slice_space_block_certificate(degs)
        d = cert["local_dim"]
        t1 = cert["rank_one_span_dim"]
        noncomm = cert["rank_one_span_dim_equals_noncommutative_defect"]
        cert["name"] = name
        cert["Q_upper_bound"] = d - 1 if noncomm else d
        cert["R_lower_bound"] = d + 1 if noncomm else d
        cert["Q_lt_d"] = bool(noncomm)
        cert["R_gt_d"] = bool(noncomm)
        rows.append(cert)
    ok = all(
        r["slice_space_dim"] == r["local_dim"]
        and r["identity_rank"] == r["local_dim"]
        and r["maxrank"] == r["local_dim"]
        and r["basis_slice_ranks_multiples_ok"]
        and ((r["local_dim"] > r["rank_one_span_dim"]) == r["rank_one_span_dim_equals_noncommutative_defect"])
        for r in rows
    )
    _check(checks, "slice_space_rank_one_span_constraints", bool(ok), rows)
    return {
        "rows": rows,
        "theorem_D4": (
            "Let A be GL-equivalent to direct sum_{r=1}^t M_{n_r} with d=sum n_r^2 "
            "and let rho_1(W) be the dimension of the linear span of rank-one "
            "matrices in the A-slice space W(A). Then dim W(A)=d, "
            "rho_1(W(A))=#{r: n_r=1}=:t_1, and maxrank(W(A))=d. If some n_r>=2 "
            "then t_1<d, so (i) Q(A)<=d-1<d=Q(Delta_d), (ii) R(A)>=d+1>d=R(Delta_d), "
            "and (iii) A and Delta_d are concise balanced, non-GL, and "
            "restriction-incomparable. The class-K gauge value dim W and maxrank "
            "are both d on A and Delta_d (blind)."
        ),
    }


def alt3_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    alt, dims = core.alternating_tensor(3)
    prof = core.profile_report(alt, dims, "Alt_3")
    T5, terms = core.det3_five_term_decomposition()
    sl = core.alt_slice_rank_certificate()
    ok = (
        prof["ranks"] == [3, 3, 3] and prof["all_flat"]
        and T5 == alt
        and sl["slice_space_dim"] == 3
        and sl["basis_slice_ranks"] == [2, 2, 2]
        and sl["all_basis_slices_skew"]
        and sl["maxrank"] == 2
        and sl["no_rank3_slice"]
        and sl["monomial_box_r2"]["certified"]
        and sl["monomial_box_r2"]["r"] == 2
        and sl["monomial_box_search"]["exhaustive"]
        and sl["monomial_box_search"]["best_r"] == 2
    )
    _check(checks, "alt3_profile_rank5decomp_box_and_slice", bool(ok),
           {"profile": prof, "five_term_equals_Alt3": bool(T5 == alt),
            "five_term_count": len(terms), "slice": sl})
    return {
        "profile": prof,
        "five_term_decomposition_matches": bool(T5 == alt),
        "five_term_count": len(terms),
        "slice_certificate": sl,
        "Q_exact_2_derivation": (
            "monomial box <2>_3 <= Alt_3 gives Q>=2; if <3>_3 <= Alt_3 then "
            "the diagonal target slice space D_3 (rank-3 element I_3) would be "
            "contained in B W C^T with dim W=3, forcing B,C invertible and "
            "B W C^T left-right equivalent to the skew space W, impossible since "
            "every element of W has rank <=2; hence Q(Alt_3)=2"
        ),
        "R_exact_5": {"rank": 5, "border_rank_over_char_not_2": 5,
                      "sources": ["Ilten-Teitler Theorem 3.1 (rank 5 char 0)",
                                  "Krishna-Makam Theorem 1.3 (rank 5 all fields); Proposition 3.5 (border rank 5 char != 2)"]},
        "Q_tilde_prior_value": "3 (GZ25 arXiv:2307.06115v2 Lemma 2.5 for D=e1∧e2∧e3; unrefereed v2, attributed CW90/CGLV22)",
        "R_tilde_open_interval": "[3,5]",
        "matched_to_Delta_3": bool(prof["ranks"] == [3, 3, 3] and prof["all_flat"]),
        "theorem_D5": (
            "Alt_3 = det_3 (Levi-Civita / so(3) structure tensor) has flat "
            "profile [3,3,3] matching Delta_3, Q=2<3=Q(Delta_3), Q~(Alt_3)=3 prior (GZ25 Lemma 2.5), "
            "R=R_bar=5 (char 0; char != 2 for border rank) > 3=R(Delta_3), "
            "R~ in [3,5], maxrank(W)=2<3=maxrank(W(Delta_3)), and rank-one-free "
            "skew slice space with rho_1=0. It is separated from Delta_3 "
            "unconditionally by single-copy Q (2<3), single-copy R (5>3) and "
            "the restriction-monotone invariant maxrank (2<3), while a universal "
            "spectral separator exists iff R~(Alt_3)>3 since Q~(Alt_3)=3 prior; R~ in [3,5]; no "
            "equivalence to omega>2 is known. This is an omega-independent "
            "matched-spectrum decoupling template."
        ),
    }


def oa_twisted_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    rows = []
    specs = [
        ("T_trivial", core.twisted_4party_tensor("trivial")),
        ("T_pauli", core.twisted_4party_tensor("pauli")),
        ("OA_plus", core.oa_tensor(False)),
        ("OA_minus", core.oa_tensor(True)),
    ]
    for name, (T, dims) in specs:
        prof = core.profile_report(T, dims, name)
        rows.append({
            "name": name, "dims": list(dims), "support": len(T),
            "ranks": prof["ranks"], "all_flat": prof["all_flat"],
            "max_rank": max(prof["ranks"]),
            "R_tilde_exact": max(prof["ranks"]) if max(prof["ranks"]) == len(T) else None,
            "balanced": bool(prof["all_flat"] and prof["ranks"][0] == dims[0] and len(T) == dims[0] ** 2),
        })
    # exact equality of duplicated-output construction with twisted_4party
    mul = core.v4_table()
    dup_triv, dd = core.duplicated_output_tensor(mul, lambda a, b: 1, 4)
    dup_pauli, _ = core.duplicated_output_tensor(mul, core.pauli_sign, 4)
    equality_ok = (
        dup_triv == core.twisted_4party_tensor("trivial")[0]
        and dup_pauli == core.twisted_4party_tensor("pauli")[0]
    )
    matched_tw = rows[0]["ranks"] == rows[1]["ranks"] and rows[0]["all_flat"] and rows[1]["all_flat"]
    matched_oa = rows[2]["ranks"] == rows[3]["ranks"] and rows[2]["all_flat"] and rows[3]["all_flat"]
    ok = (matched_tw and matched_oa and equality_ok
          and all(r["R_tilde_exact"] == 16 for r in rows)
          and all(r["balanced"] for r in rows))
    _check(checks, "oa_and_twisted_matched_profiles_Rtilde16", bool(ok),
           {"rows": rows, "duplicated_equals_twisted": bool(equality_ok),
            "matched_pairs": {"T_trivial_T_pauli": bool(matched_tw),
                              "OA_plus_OA_minus": bool(matched_oa)}})
    return {
        "rows": rows,
        "matched_pairs": {"T_trivial_T_pauli": bool(matched_tw),
                          "OA_plus_OA_minus": bool(matched_oa)},
        "Q_tilde_open_intervals": {
            "T_trivial_T_pauli": "[sqrt(5),4] (committed sibling text; conditional Kleinberg sharpening [(729/16)^(1/3),4])",
            "OA_plus_OA_minus": "[3,4] (committed sibling text)",
        },
        "theorem_D6": (
            "On the 4-party matched flat pairs T_trivial/T_pauli (profile "
            "[4,4,16,4,16,4,4]) and OA_+/OA_- (profile [4,16,16,4,16,4,4]), "
            "both tensors in each pair are balanced, R~=16 exactly (max cut "
            "rank = support = 16), all gauge/CVZ values agree, and no spectral "
            "separator is known; Q~ is open in [sqrt(5),4] (twisted) and [3,4] "
            "(OA). No implication to/from omega>2 is established: genuine open "
            "decoupling routes, not evidence of decoupling."
        ),
    }


def single_copy_and_resource_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    # no-decouple under aditive/multiplicative/power resource operations
    pairs = [(Fraction(2), Fraction(3)), (Fraction(5, 2), Fraction(4)),
             (Fraction(4), Fraction(4))]
    xs = [Fraction(1), Fraction(2), Fraction(7, 3)]
    rows = []
    for a, b in pairs:
        for x in xs:
            for m in (2, 3):
                rows.append({
                    "a": core.qstr(a), "b": core.qstr(b), "x": core.qstr(x), "m": m,
                    "diff": bool(a != b),
                    "tensor_product_diff": bool(a * x != b * x),
                    "direct_sum_diff": bool(a + x != b + x),
                    "power_diff": bool(a ** m != b ** m),
                })
    ok = all(r["diff"] == r["tensor_product_diff"] == r["direct_sum_diff"] == r["power_diff"]
             for r in rows)
    _check(checks, "resource_model_no_decouple_algebra", bool(ok), rows)

    # threshold positive rational witness: N=2, w=5/2 > 2 gives 2^w>4
    threshold = {
        "N_values": [2, 3, 4],
        "comparison_N_pow_5_over_2_gt_N_squared": {
            str(N): bool(N ** 5 > N ** 4) for N in (2, 3, 4)},
        "exact_condition": "for integer N>=2 and real omega: N^omega > N^2 iff omega>2",
        "rational_witness": "N=2, omega=5/2: 2^5=32 > 16=4^2 certifies 2^(5/2)>2^2",
    }
    _check(checks, "omega_threshold_arithmetic",
           all(threshold["comparison_N_pow_5_over_2_gt_N_squared"].values()),
           threshold)

    omega = core.omega_bracket_exact()
    _check(checks, "omega_bracket_exact", bool(omega["reduction_exact"]
           and omega["upper_lt_3"] and omega["comparison_exact"]), omega)

    return {
        "resource_no_decouple_rows": rows,
        "threshold": threshold,
        "omega_bracket": omega,
        "theorem_D3": (
            "For every finite group G of order d and normalised unit-modulus "
            "2-cocycle alpha with twisted Wedderburn degrees n_r, "
            "Q~(A_{G,alpha})=d=Q~(Delta_d), d<=phi(A)<=sum n_r^omega for every "
            "universal spectral point phi, and R~ in "
            "[d + (N^omega - N^2), sum n_r^omega] when N=max n_r. Hence: "
            "(i) if omega=2, phi(A)=d for every phi and every pair (G,alpha); "
            "(ii) if some N>=2, a universal spectral point separates A from "
            "Delta_d iff omega>2 (gap at least N^omega + d - N^2 - d > 0); "
            "(iii) if N=1 all blocks are 1x1 and A is GL-equivalent to Delta_d. "
            "Changing the group/cocycle family therefore does not decouple "
            "spectral separation from omega>2. No proof of omega>2 is given or claimed."
        ),
        "theorem_D7_no_decouple_operations": (
            "Let T,S be nonzero k-party tensors and X a nonzero k-party tensor. "
            "For universal spectral points phi: phi(X)>=phi(<1>_k)=1>0. "
            "Therefore exists phi with phi(T)!=phi(S) iff exists phi with "
            "phi(T tensor X)!=phi(S tensor X) (tensor product), iff exists phi "
            "with phi(T direct_sum X)!=phi(S direct_sum X) (direct sum), and "
            "iff exists phi with phi(T^{tensor m})!=phi(S^{tensor m}) for any "
            "m>=1. Padding by unit tensors is a bijection of spectral-point "
            "separability between k and k+l parties via grouping/restriction. "
            "Common multiplicative/aditive resources and tensor powers cannot "
            "create or destroy spectral separation."
        ),
    }


def geometry_decoupling_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    p4 = core.p4_weighted_marginals()
    target = [["1/2", "1/2", "0", "0"],
              ["1/3", "1/3", "1/3", "0"],
              ["1/4", "1/4", "1/4", "1/4"]]
    ok = (p4["weights_sum"] == "1" and p4["unique_rest_fibres"]
          and p4["marginals"] == target)
    _check(checks, "p4_rational_squared_weight_certificate", bool(ok), p4)
    return {
        "p4": p4,
        "external_premiss": {
            "p4_notin_Delta_M2": "VBCLNWZ25 arXiv:2503.22633v1 Theorem 1.4 (n=2, c=4): p_4 not in Delta(M_2)",
            "Delta_U4_equals_full_polytope": "VBCLNWZ25 arXiv:2503.22633v1 Section 1 (Delta(U_4)=Delta(C^4 x C^4 x C^4))",
            "status": "conditional on unrefereed 2025 preprint; exact membership certificate for the full polytope computed in-lane",
        },
        "geometry_decoupling": {
            "orbit_supremum_M": "M(Delta_4) != M(M_2) conditional on Theorem 1.4 (since pi(M)=Delta and p4 is in Delta(Delta_4) minus Delta(M_2)); hence a continuous orbit-supremum monotone F_psi(T)=sup_{g in GL} psi(B(gT)) separates the pair without any omega>2 assumption, conditional only on Theorem 1.4",
            "multiplicative_spectral": "no universal spectral point separates Delta_4/M_2 unless omega>2; every CVZ lower/singleton quantum functional equals 4 on both",
            "GP1_GP7": "3-party GP1-GP7 price separator iff universal spectral separator iff omega>2 (committed round17_realize Theorem 3/4); GP8 remains open with the perimeter identity e01+e02+e12=2",
        },
        "theorem_D8": (
            "Geometric/orbit-supremum separation (moment polytope M/Delta) "
            "decouples from omega>2 conditionally on VBCLNWZ25 Theorem 1.4, "
            "while multiplicative universal-spectral and 3-party GP1-GP7 "
            "separation do not. The exact p_4 rational squared-weight certificate "
            "lies in Delta(Delta_4); p_4 notin Delta(M_2) is the external "
            "premiss. No unconditional orbit-supremum separator is claimed."
        ),
    }


def graph_certificate(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    specs = [
        ("C3", [(0, 1), (1, 2), (2, 0)]),
        ("C4", [(0, 1), (1, 2), (2, 3), (3, 0)]),
        ("P4", [(0, 1), (1, 2), (2, 3)]),
        ("K13", [(0, 1), (0, 2), (0, 3)]),
    ]
    rows = []
    for name, edges in specs:
        T, dims, verts, elist, inc = core.graph_tensor(edges)
        prof = core.profile_report(T, dims, name)
        n = len(verts)
        cut_ok = True
        cut_sizes = []
        for cut in prof["cuts"]:
            cs = core.cut_sizes_from_edges(n, elist, cut["mask"])
            cut_sizes.append(cs)
            if cut["rank"] != 2 ** cs:
                cut_ok = False
        # mincut and maxcut over nontrivial cuts (canonical masks cover all cuts up to complement)
        g = min(cut_sizes) if cut_sizes else 0
        f = max(cut_sizes) if cut_sizes else 0
        rows.append({
            "name": name, "dims": list(dims), "support": len(T),
            "cut_sizes": cut_sizes, "ranks": prof["ranks"],
            "cut_rank_formula_ok": bool(cut_ok), "all_flat": prof["all_flat"],
            "mincut_g": g, "maxcut_f": f,
            "Q_tilde_gauge": 2 ** g,
            "R_tilde_gauge": 2 ** f,
            "bipartite": name in ("C4", "P4", "K13"),
            "R_tilde_exact": (2 ** f if name in ("C4", "P4", "K13") else None),
            "note": ("C3=T_2(C_3)=M_2: R~=2^omega open; strictness beyond gauge 4 iff omega>2"
                     if name == "C3" else
                     ("bipartite: R~=2^{maxcut} exact (CVZ_GRAPH Theorem 1.1.37/Question 1.3.2)"
                      if name in ("C4", "P4", "K13") else "")),
        })
    ok = all(r["cut_rank_formula_ok"] and r["all_flat"] for r in rows)
    _check(checks, "small_graph_cut_rank_formula_and_flatness", bool(ok), rows)
    return {
        "rows": rows,
        "matched_graph_pair_search": "not performed in this lane (bounded search left open per timebox; no matched graph pair claimed)",
        "theorem_D9": (
            "For the declared small graph tensors T_2(G) (C3,C4,P4,K13), every "
            "canonical cut has flat rank 2^{#crossing edges}; bipartite graphs "
            "C4,P4,K13 have exact Q~=2^{g}, R~=2^{f} (VC17/CVZ_GRAPH Theorem "
            "1.1.37 and bipartite max-cut equality). C3=T_2(C_3)=M_2 has "
            "Q~=4 and R~=2^omega, so strictness beyond the max-cut gauge 4 is "
            "exactly omega>2. Non-bipartite graphs C5 and complete K4 and "
            "matched graph-pair searches remain open; no relation to omega>2 "
            "is claimed for them."
        ),
    }


def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    group = group_family_certificate(checks)
    slice_cert = slice_space_certificate(checks)
    alt = alt3_certificate(checks)
    oa = oa_twisted_certificate(checks)
    single = single_copy_and_resource_certificate(checks)
    geom = geometry_decoupling_certificate(checks)
    graph = graph_certificate(checks)

    failures = [c for c in checks if not c["ok"]]
    results = {
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": len(checks) - len(failures),
            "check_failures": len(failures),
            "all_checks_passed": len(failures) == 0,
        },
        "group_cocycle_family": {
            "v4_cocycle_rows": group["v4_cocycle_rows"],
            "group_rows": group["group_rows"],
            "wedderburn": group["wedderburn"],
            "degree_rows": group["degree_rows"],
        },
        "slice_space_constraints": slice_cert,
        "alternating_det3": alt,
        "oa_twisted": oa,
        "single_copy_and_resource": single,
        "geometry_decoupling": geom,
        "graph_tensors": graph,
        "theorems": {
            "D1_wedderburn_group_cocycle": group["theorem_D1"],
            "D2_matched_flat_profiles": (
                "For every finite group G of order d and unit-modulus normalised "
                "2-cocycle alpha, A_{G,alpha}=sum alpha(a,b)|a,b,ab> and "
                "Delta_d=<d>_3 both have complete labelled bipartite profile "
                "[d,d,d] flat (unique support projections, balanced marginals "
                "I_d/d), so they are a matched complete-bipartite-spectrum pair "
                "for every (G,alpha) with d>=2."
            ),
            "D3_asymptotic_separation_iff_omega": single["theorem_D3"],
            "D4_single_copy_and_monotone": slice_cert["theorem_D4"],
            "D5_alternating_determinant_decoupling_template": alt["theorem_D5"],
            "D6_k4_matched_pairs_open": oa["theorem_D6"],
            "D7_resource_no_decouple_operations": single["theorem_D7_no_decouple_operations"],
            "D8_geometry_decoupling_conditional": geom["theorem_D8"],
            "D9_graph_tensors": graph["theorem_D9"],
        },
        "definitions": {
            "A_G_alpha": "A_{G,alpha}=sum_{a,b in G} alpha(a,b)|a,b,ab> in (C^d)^{x3}",
            "Delta_d": "unit/diagonal tensor <d>_3=sum_{j=0}^{d-1} |j,j,j>",
            "M_n": "CVZ matrix multiplication tensor T_n(C_3) with labels (i,j),(j,k),(k,i)",
            "algebra_mult": "direct sum over blocks n_r of standard matrix multiplication ((i,j),(j,k),(i,k)); GL-equivalent to direct sum of M_{n_r} by transposing third-party labels",
            "matched_flat_pair": "equal complete labelled bipartite spectra with all cuts flat",
            "universal_spectral_point": "normalised, restriction-monotone, tensor-multiplicative, direct-sum-additive map phi (CVZ arXiv:1709.07851v3 Section 1.1)",
            "status_labels": ["proved", "independently reproduced", "conditional", "open", "refuted/negative"],
            "field_and_quantifiers": "finite exact certificates over Q; asymptotic/spectral statements over C conditional on cited theorems; no claim of omega>2",
            "caps": {
                "monomial_box_cap": 8000,
                "max_gram_side": 16,
                "small_graph_count": 4,
                "graph_vertices_max": 4,
                "group_orders_max": 8,
                "note": "bounded exact computations certify finite facts only; heavy exhaustive graph pair search and 5-vertex profiles were not run (timebox)",
            },
        },
        "open_ledger": [
            "omega>2 remains open; no proof is claimed and no spectral separator for Delta_4/M_2 is constructed.",
            "Exact Q~ on the 4-party matched pairs T_trivial/T_pauli and OA_+/OA_- remains open in [sqrt(5),4] and [3,4]; no spectral separator known.",
            "Q~(Alt_3)=3 by prior GZ25 Lemma 2.5; R~(Alt_3) remains open in [3,5]. If R~(Alt_3)=3 all universal spectral points are blind on Alt_3/Delta_3 while single-copy Q=2, R=5 and maxrank=2 separate them; if R~>3 a spectral separator exists; no relation to omega>2 is known.",
            "GP8 Euclidean perimeter identity e01+e02+e12=2 for a separating spectral point on Delta_4/M_2 remains open.",
            "Non-bipartite graph tensors C5 and complete K4: strictness of R~ beyond maxcut gauge; matched graph-pair search not performed.",
            "Exact Q~/R~ for general group/cocycle tensors via the Wedderburn reduction beyond Q~=d and the omega threshold: R~ depends on simultaneous maximization across blocks and no closed form is claimed.",
            "Whether M/Delta equality is necessary/sufficient for asymptotic restriction on balanced matched pairs remains open.",
        ],
        "residual_risks": [
            "Wedderburn decomposition and representation-theoretic block degrees are standard algebra over C; explicit exact map certificates are computed for V4, S3, D4, Z2^3_Pauli; Q8 and general groups rely on the cited/standard Wedderburn theorem, not an in-lane map.",
            "Asymptotic statements use Q~(M_n)=n^2 (VC17 / CVZ_GRAPH Theorem 1.1.37), R~(M_n)=n^omega (CVZ_GRAPH Definition 1.1.22 / Proposition 1.1.16), spectral duality Q~=min phi, R~=max phi (CVZ Proposition 1.6), and additivity of spectral points under direct sum.",
            "VBCLNWZ25 arXiv:2503.22633v1 is an unrefereed 2025 preprint; the geometric decoupling statement is conditional on its Theorem 1.4. Only the p_4 membership certificate is computed in-lane.",
            "R(Alt_3)=5 and R_bar(Alt_3)=5 rely on primary literature (Ilten-Teitler 2016; Krishna-Makam 2021); the 5-term decomposition is verified exactly in-lane over Q.",
            "Finite exact checks certify only declared finite tensors/cuts; no finite scan is promoted to an asymptotic theorem; omega>2 is never claimed.",
        ],
        "sources": [
            {"id": "CVZ17", "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI 10.1090/jams/996", "url": "https://arxiv.org/abs/1709.07851", "used": "Section 1.1 spectral axioms; Example 1.4 gauge points; Proposition 1.6 Q~=min phi, R~=max phi; Remark 1.7 non-multiplicativity; Theorem 3.30/Corollary 3.31 singleton quantum functionals"},
            {"id": "CVZ_GRAPH", "citation": "M. Christandl, P. Vrana, J. Zuiddam, Asymptotic tensor rank of graph tensors: beyond matrix multiplication, arXiv:1609.07476v2 (10 Sep 2019); J. comput. complex. 28 (2019) 57-111; DOI 10.1007/s00037-018-0172-8", "url": "https://arxiv.org/abs/1609.07476", "used": "Definition 1.1.1 T_n(G); Example 1.1.2 T_n(C_3)=<n,n,n>; Definition 1.1.22 omega=omega(T(C_3)); Proposition 1.1.16; Theorem 1.1.37 Q~(T_n(G))=n^{mincut}; Question 1.3.2 bipartite max-cut equality and C_3 specialization"},
            {"id": "VC17", "citation": "P. Vrana, M. Christandl, Entanglement distillation from GHZ shares, arXiv:1603.03964v2; Commun. Math. Phys. 352 (2017) 621-627; DOI 10.1007/s00220-017-2861-6", "url": "https://arxiv.org/abs/1603.03964", "used": "Theorem 1 asymptotic SLOCC rate = minimum hypergraph cut; restated as CVZ_GRAPH Theorem 1.1.37"},
            {"id": "ILTEEN16", "citation": "N. Ilten, Z. Teitler, Product ranks of the 3x3 determinant and permanent, arXiv:1503.00822v2 (17 Mar 2015); Canad. Math. Bull. 59(2) (2016) 311-319; DOI 10.4153/CMB-2015-076-1", "url": "https://arxiv.org/abs/1503.00822", "used": "Theorem 3.1: tr(det_3)=pr(det_3)=5 over characteristic zero"},
            {"id": "KRISHNA_MAKAM21", "citation": "S. Krishna, V. Makam, On the tensor rank of the 3x3 permanent and determinant, Electron. J. Linear Algebra 37 (2021) 425-433; DOI 10.13001/ela.2021.5107", "url": "https://www.ias.edu/sites/default/files/KrishnaMakam_On.pdf", "used": "Theorem 1.3 rank(det_3)=5 all fields; Proposition 3.5 rank=border rank=5 char != 2; explicit 5-term decomposition verified exactly in-lane"},
            {"id": "COHN_UMANS03", "citation": "H. Cohn, C. Umans, A group-theoretic approach to fast matrix multiplication, arXiv:math/0307321v2 (31 Oct 2003); FOCS 2003 pp. 438-449; DOI 10.1109/SFCS.2003.1238217", "url": "https://arxiv.org/abs/math/0307321", "used": "Section 1.3 basic representation-theory fact C[G] = direct product of matrix algebras C^{d_i x d_i}, |G|=sum d_i^2"},
            {"id": "VBCLNWZ25", "citation": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam, The moment polytope of matrix multiplication is not maximal, arXiv:2503.22633v1 (28 Mar 2025); DOI 10.48550/arXiv.2503.22633", "url": "https://arxiv.org/abs/2503.22633", "used": "Theorem 1.4 p_4 notin Delta(M_2) (n=2,c=4); Section 1 Delta(U_4)=Delta(full polytope); Proposition 2.7; Theorem 1.9; Example 4.4; unrefereed v1 preprint"},
            {"id": "VVWXZ24", "citation": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, New Bounds for Matrix Multiplication: from Alpha to Omega, arXiv:2307.07970v2 (4 Nov 2023); SODA 2024; DOI 10.1137/1.9781611977912.134", "url": "https://arxiv.org/abs/2307.07970", "used": "abstract omega <= 2.371552 = 2371552/1000000 (used only to certify 2^omega<8; not a proof of omega>2)"},
            {"id": "ROUND17_REALIZE_SIBLING_TEXT", "citation": "committed sibling text experiments/round17_realize/notes.md Theorems 1-5", "url": "local committed text only (not imported)", "used": "3-party GP1-GP7 price realization/converse and Delta_4/M_2 equivalence to omega>2; GP8 perimeter identity; read as text only"},
            {"id": "ROUND18_MM_CONNECTION_SIBLING_TEXT", "citation": "committed sibling text experiments/round18_mm_connection/notes.md Theorems 1-9", "url": "local committed text only (not imported)", "used": "single-copy Q/R separation Delta_4/M_2; non-multiplicativity; party padding; k=4 open intervals; read as text only"},
            {"id": "ROUND17_BALANCED_ADV_SIBLING_TEXT", "citation": "committed sibling text experiments/round17_balanced_adv/notes.md Theorems 1-5", "url": "local committed text only (not imported)", "used": "class-K blindness; Bell-lifting family (T1_m,T2_m) and omega=2 blindness; read as text only"},
        ],
    }
    return results
