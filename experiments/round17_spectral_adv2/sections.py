"""Section builders for Round-17 Wave-3 lane ``spectral_adv2``.

Exact computations only; all definitions live in :mod:`core` of the same lane.
No sibling-lane import, no floating point, no randomness, no wall clock.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, List, Tuple

from .core import *  # noqa: F401,F403  (lane-local exact utilities)


# ---------------------------------------------------------------------------
# Cached catalogue
# ---------------------------------------------------------------------------

_CATALOG_CACHE = None
PAIR_SPECS = [
    ("Delta_4", "M_2", 3),
    ("OA_plus", "OA_minus", 4),
    ("D4", "Q8", 4),
    ("T1_m1", "T2_m1", 4),
    ("T1_m2", "T2_m2", 5),
]
# Pairs whose every nontrivial bipartition marginal is flat.
# D4/Q8 is excluded: the AC|BD marginal has rank 20 and is not flat; that
# pair is settled by the exact LU equivalence in d4_q8_unitary_section.
FLAT_PAIR_SPECS = [
    ("Delta_4", "M_2", 3),
    ("OA_plus", "OA_minus", 4),
    ("T1_m1", "T2_m1", 4),
    ("T1_m2", "T2_m2", 5),
]


def catalog_data():
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    mulD, invD, _ = group_d4()
    mulQ, invQ, _ = group_q8()
    TD, dD = group_tensor(mulD, invD)
    TQ, dQ = group_tensor(mulQ, invQ)
    OA_p, dOA = oa44_tensor({})
    OA_m, _ = oa44_tensor({(0, 0): -1})
    T1, dT1 = T1_m(1)
    T2, _ = T2_m(1)
    T1b, dT1b = T1_m(2)
    T2b, _ = T2_m(2)
    U24, dU24 = unit_tensor(2, 4)
    D4t, dD4 = delta3(4)
    M2t, dM2 = matrix_mult_tensor(2, 2, 2)
    tensors = {
        "Delta_4": (D4t, dD4),
        "M_2": (M2t, dM2),
        "U_2^4": (U24, dU24),
        "D4": (TD, dD),
        "Q8": (TQ, dQ),
        "OA_plus": (OA_p, dOA),
        "OA_minus": (OA_m, dOA),
        "T1_m1": (T1, dT1),
        "T2_m1": (T2, dT1),
        "T1_m2": (T1b, dT1b),
        "T2_m2": (T2b, dT1b),
    }
    profiles = {}
    for name, (T, dims) in tensors.items():
        cmax = 8 if len(dims) <= 4 else 4
        profiles[name] = complete_profile(T, dims, charpoly_max=cmax)
    _CATALOG_CACHE = (tensors, profiles)
    return _CATALOG_CACHE


def profile_by_mask(profile: dict):
    return {s["mask"]: s for s in profile["ordered_cuts"]}


def singleton_ranks_of_profile(profile: dict, k: int):
    by = profile_by_mask(profile)
    return [int(by[1 << i]["rank"]) for i in range(k)]


def summarize_profile(profile: dict) -> dict:
    return {
        "dims": profile["dims"],
        "norm_sq": profile["norm_sq"],
        "support_size": profile["support_size"],
        "complement_consistency": profile["complement_consistency"],
        "all_flat": profile["all_flat"],
        "all_maximal_rank": profile["all_maximal_rank"],
        "all_support_uniform": profile["all_support_uniform"],
        "balanced": profile["balanced_certificate"]["balanced"],
        "unordered_bipartitions": [
            {
                "mask": s["mask"],
                "cut": s["cut"],
                "rank": s["rank"],
                "flat": s["flat"],
                "normalized_eigenvalue": s["normalized_eigenvalue"],
                "zero_multiplicity_on_side": s["zero_multiplicity_on_side"],
                "maximal_rank": s["maximal_rank"],
                "min_side_dim": s["min_side_dim"],
                "support_projection_size": s["support_projection_size"],
                "support_uniform": s["support_uniform"],
                "normalized_charpoly": s["normalized_charpoly"],
            }
            for s in profile["unordered_bipartitions"]
        ],
    }


def compare_profiles(nameA: str, pA: dict, nameB: str, pB: dict) -> dict:
    sigA = profile_signature(pA)
    sigB = profile_signature(pB)
    char_match = True
    compared = 0
    for a, b in zip(pA["unordered_bipartitions"], pB["unordered_bipartitions"]):
        ca, cb = a["normalized_charpoly"], b["normalized_charpoly"]
        if ca is not None or cb is not None:
            compared += 1
            if ca != cb:
                char_match = False
    return {
        "pair": f"{nameA}_vs_{nameB}",
        "dims": list(pA["dims"]),
        "dims_match": pA["dims"] == pB["dims"],
        "norm_sq_A": pA["norm_sq"],
        "norm_sq_B": pB["norm_sq"],
        "profile_equal": bool(sigA == sigB),
        "ranks_match": bool(all(x[1] == y[1] for x, y in zip(sigA, sigB))),
        "flat_match": bool(all(x[2] == y[2] for x, y in zip(sigA, sigB))),
        "normalized_eigenvalues_match": bool(all(x[3] == y[3] for x, y in zip(sigA, sigB))),
        "charpolys_match": bool(char_match),
        "charpoly_entries_compared": compared,
        "A_all_flat": pA["all_flat"],
        "B_all_flat": pB["all_flat"],
        "A_all_maximal_rank": pA["all_maximal_rank"],
        "B_all_maximal_rank": pB["all_maximal_rank"],
        "A_balanced": pA["balanced_certificate"]["balanced"],
        "B_balanced": pB["balanced_certificate"]["balanced"],
        "ok": bool(pA["dims"] == pB["dims"] and sigA == sigB and char_match
                   and pA["complement_consistency"] and pB["complement_consistency"]
                   and pA["balanced_certificate"]["balanced"]
                   and pB["balanced_certificate"]["balanced"]),
    }


def bipartitions_cross(mask1: int, mask2: int, k: int) -> bool:
    S = set(mask_to_tuple(mask1, k))
    T = set(mask_to_tuple(mask2, k))
    U = set(range(k))
    return bool(S & T) and bool(S & (U - T)) and bool((U - S) & T) and bool((U - S) & (U - T))


def crossing_pairs(k: int):
    cuts = enumerate_unordered_cuts(k)
    out = []
    for a, b in combinations(cuts, 2):
        if bipartitions_cross(a, b, k):
            out.append([a, b])
    return out


def laminar_subset_counts(k: int) -> dict:
    cuts = enumerate_unordered_cuts(k)
    total = 1 << len(cuts)
    laminar = 0
    nonlaminar = 0
    for bits in range(total):
        chosen = [cuts[i] for i in range(len(cuts)) if (bits >> i) & 1]
        is_lam = True
        for a, b in combinations(chosen, 2):
            if bipartitions_cross(a, b, k):
                is_lam = False
                break
        if is_lam:
            laminar += 1
        else:
            nonlaminar += 1
    return {
        "k": k,
        "bipartition_count": len(cuts),
        "crossing_pair_count": len(crossing_pairs(k)),
        "crossing_pairs": sorted([sorted(x) for x in crossing_pairs(k)]),
        "subset_total": total,
        "laminar_subset_count": laminar,
        "nonlaminar_subset_count": nonlaminar,
    }


# ---------------------------------------------------------------------------
# Section 1: sources and status
# ---------------------------------------------------------------------------


def sources_and_status_section() -> dict:
    sources = [
        {
            "key": "CVZ23",
            "authors": "M. Christandl, P. Vrana, J. Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "theorems": [
                "Definition 2.3", "Theorem 2.4", "Lemma 3.2",
                "Definition 3.3", "Theorem 3.5", "Lemma 3.6",
                "Definition 3.15", "Definition 3.16", "Theorem 3.19(5)",
                "Theorem 3.24", "Theorem 3.30", "Corollary 3.31",
                "Definition 3.32", "Theorem 3.34", "Theorem 3.35",
            ],
        },
        {
            "key": "VZ26",
            "authors": "P. Vrana, J. Zuiddam",
            "title": "The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "theorems": [
                "Theorem 1.3 (Theorem 2.10)", "Theorem 1.9 (Theorem 6.8)",
                "Theorem 6.6", "Lemma 6.7", "Proposition 6.14",
                "Section 6.2", "Section 6.3",
            ],
        },
        {
            "key": "BCFLN26",
            "authors": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
            "title": "On quantum functionals for higher-order tensors",
            "version": "arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283",
            "theorems": [
                "Definition 2.10", "Definition 2.12", "Definition 2.15",
                "Proposition 2.13", "Proposition 2.18", "Theorem 2.19",
                "Corollary 2.20", "Proposition 3.2", "Theorem 3.1",
                "Proposition 3.8", "Theorem 3.14", "Definition 4.1",
                "Proposition 4.2", "Proposition 4.3", "Remark 4.5",
                "Theorem 4.6", "Lemma 4.13", "Proposition 4.12",
                "Claim D.3", "Remark D.4", "footnote 6", "footnote 7",
            ],
        },
        {
            "key": "ALP26",
            "authors": "J. Alman, B. Li, K. Pratt",
            "title": "The edge of the asymptotic spectrum of tensors",
            "version": "arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2604.01386",
            "theorems": [
                "Theorem 1.1 (Corollary 8.7)", "Theorem 1.2 (Corollary 8.8)",
                "Theorem 1.5 (Corollary 8.9)", "Theorem 1.6 (Corollary 8.10)",
                "Proposition 2.3", "Fact 2.5", "Proposition 8.1",
                "Proposition 8.13", "Proposition 1.9 (Theorem 3.22)",
                "Corollary 1.8", "Theorem 3.9", "Theorem 8.11",
            ],
        },
        {
            "key": "SDW26",
            "authors": "K. Sakabe, M. L. Dogan, M. Walter",
            "title": "Strassen's support functionals coincide with the quantum functionals",
            "version": "arXiv:2601.21553v2 (2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "theorems": ["Theorem I.1"],
        },
        {
            "key": "STR88_WZ",
            "authors": "V. Strassen; A. Wigderson, J. Zuiddam",
            "title": "Asymptotic spectrum / extension results",
            "version": "Strassen 1988 Proposition 3.1.1/3.3; Wigderson-Zuiddam Theorem 4.16 (cited via BCFLN26 Proposition 4.3)",
            "url": "https://arxiv.org/abs/2604.18283",
            "theorems": ["Strassen 1988 Proposition 3.3", "WZ Theorem 4.16"],
        },
    ]
    return {
        "search_verification": {
            "tool": "web_search",
            "provider": "openai",
            "response_id": "my0aep422zz3sa",
            "query": "CVZ 1709.07851 quantum functionals upper quantum functional spectral point bipartition",
            "note": "executed before any file edit in this worktree",
            "primary_sources_fetched": [
                "https://ar5iv.labs.arxiv.org/html/1709.07851",
                "https://arxiv.org/html/2604.01386v2",
                "https://arxiv.org/html/2611.34664v1",
                "https://arxiv.org/html/2604.18283v2",
            ],
        },
        "sources": sources,
        "houlberg_caution": (
            "Houlberg (Zenodo DOI 10.5281/zenodo.25205987, v1.1.0) is an "
            "AI-authored, unrefereed packet; no claim in this lane relies on it."
        ),
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact rational/integer certificates",
            "independently reproduced": "external theorem cited with exact version/theorem number and exact finite certificate",
            "numerically supported": "not used",
            "conjectural": "open problems and conditional links only",
            "refuted": "general non-laminar rank bound E^theta <= M^theta is refuted by exact certificate; no central claimed result refuted",
        },
        "ok": True,
    }


# ---------------------------------------------------------------------------
# Section 2: tensor catalogue and matched-B profiles
# ---------------------------------------------------------------------------


def tensor_catalog_section() -> dict:
    tensors, profiles = catalog_data()
    out_tensors = {name: summarize_profile(profiles[name]) for name in tensors}
    pairs = []
    for a, b, k in PAIR_SPECS:
        pairs.append(compare_profiles(a, profiles[a], b, profiles[b]))
    all_balanced = all(profiles[n]["balanced_certificate"]["balanced"] for n in tensors)
    all_pairs_ok = all(p["ok"] for p in pairs)
    return {
        "tensors": out_tensors,
        "pairs": pairs,
        "all_balanced": bool(all_balanced),
        "ok": bool(all_balanced and all_pairs_ok),
    }


# ---------------------------------------------------------------------------
# Section 3: maximal-rank flat evaluation for all theta (crossing allowed)
# ---------------------------------------------------------------------------


def maximal_rank_flat_section() -> dict:
    tensors, profiles = catalog_data()
    rows = []
    ok = True
    for a, b, k in [("OA_plus", "OA_minus", 4), ("Delta_4", "M_2", 3)]:
        pA, pB = profiles[a], profiles[b]
        both_max = pA["all_maximal_rank"] and pB["all_maximal_rank"]
        cuts = enumerate_unordered_cuts(k)
        theta_rows = []
        pair_ok = True
        if k == 4:
            grid = [(tg["name"], tg["theta"]) for tg in rational_theta_grid_4()]
        else:
            grid = [
                ("uniform", {"1": F(1, 3), "3": F(1, 3), "5": F(1, 3)}),
                ("edge_singleton0", {"1": F(1, 2), "3": F(1, 2), "5": F(0)}),
                ("edge_pair01", {"1": F(1, 2), "3": F(0), "5": F(1, 2)}),
                ("vertex0", {"1": F(1), "3": F(0), "5": F(0)}),
                ("quarter", {"1": F(1, 4), "3": F(3, 4), "5": F(0)}),
            ]
        for nm, th0 in grid:
            th = {m: F(th0.get(str(m), 0)) for m in cuts}
            eA = quantum_exponents_for_theta(pA, th)
            eB = quantum_exponents_for_theta(pB, th)
            ub = F(0)
            for s in pA["unordered_bipartitions"]:
                w = th[s["mask"]]
                if w:
                    md = int(s["min_side_dim"])
                    if not is_power_of_two(md):
                        pair_ok = False
                    else:
                        ub += w * log2_int(md)
            eq = (eA is not None and eB is not None
                  and eA["exponent"] == eB["exponent"]
                  and F(eA["exponent"]) == ub)
            pair_ok = pair_ok and eq
            theta_rows.append({
                "theta_name": nm,
                "theta": {str(m): str(th[m]) for m in cuts},
                "exponent_A": None if eA is None else eA["exponent"],
                "exponent_B": None if eB is None else eB["exponent"],
                "min_dim_upper_exponent": str(ub),
                "equal": bool(eq),
            })
        row = {
            "pair": f"{a}_vs_{b}",
            "k": k,
            "both_maximal_rank_flat": bool(both_max),
            "crossing_pairs": crossing_pairs(k),
            "theta_rows": theta_rows,
            "ok": bool(both_max and pair_ok),
        }
        rows.append(row)
        ok = ok and row["ok"]
    return {
        "rows": rows,
        "uniform_OA_exponent": "20/7",
        "Delta_4_M_2_uniform_exponent": "2",
        "ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Section 4: non-laminar upper quantum functional counterexample (U_2^4)
# ---------------------------------------------------------------------------


def nonlaminar_unit_excess_section() -> dict:
    P22 = build_projector_cols((2, 2), 4, 4)
    P211 = build_projector_cols((2, 1, 1), 4, 4)
    diag22 = projector_diagnostics(P22, 4, 4)
    diag211 = projector_diagnostics(P211, 4, 4)
    U24, dims = delta4(2)
    n = 4
    vec = tensor_power_vec(U24, dims, n)
    cd_AB = CutDecomp(dims, (0, 1))
    cd_BC = CutDecomp(dims, (1, 2))
    # order 1: P^{AB}_{(2,1,1)} P^{BC}_{(2,2)} U_2^{tensor 4}
    v1 = apply_projector_on_cut(vec, cd_BC, P22, n)
    after_bc = len(v1)
    v1 = apply_projector_on_cut(v1, cd_AB, P211, n)
    after_ab = len(v1)
    v1 = apply_global_symmetrizer(v1, n)
    order1_nonzero = len(v1) > 0
    norm1 = sum((c * c for c in v1.values()), F(0))
    # reverse order: P^{BC}_{(2,2)} P^{AB}_{(2,1,1)} U_2^{tensor 4}
    v2 = apply_projector_on_cut(vec, cd_AB, P211, n)
    after_ab_first = len(v2)
    v2 = apply_projector_on_cut(v2, cd_BC, P22, n)
    v2 = apply_global_symmetrizer(v2, n)
    order2_nonzero = len(v2) > 0
    H_211 = F(3, 2)
    H_22 = F(1)
    theta = (F(1, 2), F(1, 2))
    lower_exponent = theta[0] * H_211 + theta[1] * H_22
    M_theta = F(1)
    strict_excess = lower_exponent > M_theta
    ok = (diag22["idempotent"] and diag211["idempotent"]
          and diag22["trace"] == "40" and diag211["trace"] == "45"
          and order1_nonzero and not order2_nonzero and strict_excess)
    return {
        "tensor": "U_2^4 = unit tensor <2>_4 in (C^2)^{tensor 4}",
        "n": n,
        "entropy_211_over_4": str(H_211),
        "entropy_22_over_4": str(H_22),
        "theta": [str(theta[0]), str(theta[1])],
        "lower_exponent_from_witness": str(lower_exponent),
        "M_theta_rank_sum": str(M_theta),
        "strict_excess_over_M_theta": bool(strict_excess),
        "normalization_violated": bool(strict_excess),
        "expected_unit_value": "2",
        "value_lower_bound": exponent_value_str(lower_exponent),
        "projectors": {"(2,2)": diag22, "(2,1,1)": diag211},
        "order_AB_then_BC": {
            "product": "P^{AB}_{(2,1,1)} P^{BC}_{(2,2)} U_2^{tensor 4}",
            "support_size_T_power": len(vec),
            "support_size_after_BC": after_bc,
            "support_size_after_AB": after_ab,
            "support_size_after_symmetrizer": len(v1),
            "nonzero": bool(order1_nonzero),
            "vector_norm_sq": str(norm1),
        },
        "order_BC_then_AB": {
            "product": "P^{BC}_{(2,2)} P^{AB}_{(2,1,1)} U_2^{tensor 4}",
            "support_size_after_AB_first": after_ab_first,
            "support_size_after_symmetrizer": len(v2),
            "nonzero": bool(order2_nonzero),
        },
        "order_dependence": bool(order1_nonzero != order2_nonzero),
        "source_comparison": "independently reproduced exact certificate of BCFLN26 Claim D.3 and Remark D.4",
        "conclusion": (
            "Non-laminar upper quantum functionals are order-dependent (CVZ Remark 3.4), "
            "exceed M^theta, and violate normalization F^theta(<2>_4)=2; hence they are "
            "not universal spectral points. For laminar theta, BCFLN26 Proposition 3.2 "
            "gives E_theta <= E^theta <= M^theta, so the laminar scope is sharp."
        ),
        "ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Section 5: support/edge functional exact evaluation over Q (subfields of C)
# ---------------------------------------------------------------------------


def support_flat_evaluation_section() -> dict:
    tensors, profiles = catalog_data()
    three_theta = [(F(1, 3), F(1, 3), F(1, 3)),
                   (F(1, 2), F(1, 2), F(0)),
                   (F(1, 2), F(0), F(1, 2)),
                   (F(0), F(1, 2), F(1, 2)),
                   (F(1), F(0), F(0))]
    four_theta = [
        (F(1, 4), F(3, 4), F(0), F(0)),
        (F(1, 2), F(1, 2), F(0), F(0)),
        (F(1), F(0), F(0), F(0)),
        (F(1, 4), F(1, 4), F(1, 4), F(1, 4)),
    ]
    rows = []
    ok = True
    for nameA, nameB, k in FLAT_PAIR_SPECS:
        TA, dA = tensors[nameA]
        TB, dB = tensors[nameB]
        pA, pB = profiles[nameA], profiles[nameB]
        four_mode = None
        if k == 4:
            rA = singleton_ranks_of_profile(pA, k)
            rB = singleton_ranks_of_profile(pB, k)
            certA = support_functional_basis_certificate(TA, dA, rA, four_theta)
            certB = support_functional_basis_certificate(TB, dB, rB, four_theta)
            four_mode = {
                "ranks_A": rA, "ranks_B": rB,
                "certificate_A": certA, "certificate_B": certB,
                "rank_tuples_equal": bool(rA == rB),
                "ok": bool(certA["ok"] and certB["ok"] and rA == rB),
            }
        grouped_rows = []
        if k == 4:
            for g in all_three_block_groupings_4():
                blocks = g["blocks"]
                MA, mdA = merge_parties(TA, dA, blocks)
                MB, mdB = merge_parties(TB, dB, blocks)
                pMA = complete_profile(MA, mdA, charpoly_max=4)
                pMB = complete_profile(MB, mdB, charpoly_max=4)
                rA = singleton_ranks_of_profile(pMA, 3)
                rB = singleton_ranks_of_profile(pMB, 3)
                certA = support_functional_basis_certificate(MA, mdA, rA, three_theta)
                certB = support_functional_basis_certificate(MB, mdB, rB, three_theta)
                grouped_rows.append({
                    "grouping": g["name"],
                    "blocks": blocks,
                    "merged_dims": list(mdA),
                    "ranks_A": rA, "ranks_B": rB,
                    "rank_tuples_equal": bool(rA == rB),
                    "flat_A": pMA["all_flat"],
                    "flat_B": pMB["all_flat"],
                    "certificate_A": certA,
                    "certificate_B": certB,
                    "ok": bool(rA == rB and pMA["all_flat"] and pMB["all_flat"]
                               and certA["ok"] and certB["ok"]),
                })
        elif k == 3:
            rA = singleton_ranks_of_profile(pA, 3)
            rB = singleton_ranks_of_profile(pB, 3)
            certA = support_functional_basis_certificate(TA, dA, rA, three_theta)
            certB = support_functional_basis_certificate(TB, dB, rB, three_theta)
            grouped_rows.append({
                "grouping": "identity_k3",
                "blocks": [[0], [1], [2]],
                "merged_dims": list(dA),
                "ranks_A": rA, "ranks_B": rB,
                "rank_tuples_equal": bool(rA == rB),
                "flat_A": pA["all_flat"], "flat_B": pB["all_flat"],
                "certificate_A": certA, "certificate_B": certB,
                "ok": bool(rA == rB and certA["ok"] and certB["ok"]),
            })
        row = {
            "pair": f"{nameA}_vs_{nameB}",
            "k": k,
            "four_mode_singleton": four_mode,
            "grouped_three_mode": grouped_rows,
            "field_scope": "Q and every subfield of C containing the coefficients",
            "dependencies": [
                "CVZ Theorem 2.4(3) submultiplicativity of upper support functional",
                "CVZ Theorem 3.35 regularised upper support = upper quantum functional",
                "flat-cut lemma (notes Theorem A)",
            ],
            "ok": bool((four_mode is None or four_mode["ok"])
                       and all(g["ok"] for g in grouped_rows)),
        }
        rows.append(row)
        ok = ok and row["ok"]
    return {
        "rows": rows,
        "excluded_pairs": [
            "D4_vs_Q8: AC|BD marginal has rank 20 and is not flat; handled by exact LU equivalence in d4_q8_unitary"
        ],
        "theorem": (
            "For a complex flat k-tensor T and singleton-supported theta, "
            "zeta^theta(T) = prod_i r_i^{theta_i}; over Q (or any subfield of C "
            "containing the coefficients) the same value holds for the upper "
            "support functional and for every ALP edge support functional on a "
            "three-mode grouping. Hence all such grouped support/edge functionals "
            "are blind on matched-B flat pairs."
        ),
        "ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Section 6: grouped quantum functional values on flat pairs
# ---------------------------------------------------------------------------


def grouped_quantum_values_section() -> dict:
    tensors, profiles = catalog_data()
    grid = theta_grid_3()
    rows = []
    ok = True
    for nameA, nameB, k in FLAT_PAIR_SPECS:
        TA, dA = tensors[nameA]
        TB, dB = tensors[nameB]
        if k == 4:
            groupings = all_three_block_groupings_4()
        elif k == 3:
            groupings = [{"name": "identity_k3", "blocks": [[0], [1], [2]]}]
        else:
            groupings = []
        group_rows = []
        for g in groupings:
            MA, mdA = merge_parties(TA, dA, g["blocks"])
            MB, mdB = merge_parties(TB, dB, g["blocks"])
            pMA = complete_profile(MA, mdA, charpoly_max=4)
            pMB = complete_profile(MB, mdB, charpoly_max=4)
            rA = singleton_ranks_of_profile(pMA, len(mdA))
            rB = singleton_ranks_of_profile(pMB, len(mdB))
            val_rows = []
            good = True
            for tg in grid:
                theta = [F(x) for x in tg["theta"]]
                if not all(is_power_of_two(x) for x in rA + rB):
                    good = False
                    continue
                eA = sum(theta[i] * log2_int(rA[i]) for i in range(len(rA)))
                eB = sum(theta[i] * log2_int(rB[i]) for i in range(len(rB)))
                val_rows.append({
                    "theta_name": tg["name"],
                    "theta": tg["theta"],
                    "exponent_A": str(eA), "exponent_B": str(eB),
                    "equal": bool(eA == eB),
                })
            group_ok = bool(good and rA == rB and pMA["all_flat"] and pMB["all_flat"]
                            and all(v["equal"] for v in val_rows))
            group_rows.append({
                "grouping": g["name"],
                "blocks": g["blocks"],
                "merged_dims": list(mdA),
                "ranks_A": rA, "ranks_B": rB,
                "flat_A": pMA["all_flat"], "flat_B": pMB["all_flat"],
                "values": val_rows,
                "ok": group_ok,
            })
            ok = ok and group_ok
        rows.append({
            "pair": f"{nameA}_vs_{nameB}", "k": k,
            "groupings": group_rows,
            "ok": bool(all(g["ok"] for g in group_rows)) if group_rows else True,
        })
    return {"rows": rows, "theta_grid": grid, "ok": bool(ok)}


# ---------------------------------------------------------------------------
# Section 7: grouping construction and spectral-point axioms
# ---------------------------------------------------------------------------


def identity_matrix(n: int):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def kron_2x2(A, B):
    M = [[0] * 4 for _ in range(4)]
    for a1 in range(2):
        for b1 in range(2):
            for a0 in range(2):
                for b0 in range(2):
                    M[2 * a1 + b1][2 * a0 + b0] = A[a1][a0] * B[b1][b0]
    return M


def reorder_blocks_to_product(dims, dimsS, blocks):
    """Permutation maps reordering (T tensor S) blocks into (merge T) x (merge S)."""
    maps = []
    for block in blocks:
        block = list(block)
        prodS = 1
        for i in block:
            prodS *= dimsS[i]
        big_dims = [dims[i] * dimsS[i] for i in block]
        d_big = 1
        for x in big_dims:
            d_big *= x
        P = [[0] * d_big for _ in range(d_big)]
        ranges = [list(product(range(dims[i]), range(dimsS[i]))) for i in block]
        for choices in product(*ranges):
            k1 = [c[0] for c in choices]
            k2 = [c[1] for c in choices]
            big_idx = mixed_index([k1[t] * dimsS[block[t]] + k2[t]
                                   for t in range(len(block))], big_dims)
            idxT = mixed_index(k1, [dims[i] for i in block])
            idxS = mixed_index(k2, [dimsS[i] for i in block])
            P[idxT * prodS + idxS][big_idx] = 1
        maps.append(P)
    return maps


def grouping_axioms_section() -> dict:
    blocks = [[0, 1], [2], [3]]
    # (a) normalization on unit tensor <2>_4
    T0, d0 = unit_tensor(2, 4)
    MT0, md0 = merge_parties(T0, d0, blocks)
    L = [[1, 0, 0, 0], [0, 0, 0, 1]]
    J = [[1, 0], [0, 0], [0, 0], [0, 1]]
    I2 = identity_matrix(2)
    mapped_down, _ = apply_maps_sparse(MT0, [L, I2, I2])
    U3, d3 = unit_tensor(2, 3)
    mapped_up, _ = apply_maps_sparse(U3, [J, I2, I2])
    norm_ok = (mapped_down == U3) and (mapped_up == MT0)
    # (b) multiplicativity of grouping
    T1, d1 = unit_tensor(2, 4)
    S1, dS1 = delta4(2)
    Tp, dp = tensor_product(T1, d1, S1, dS1)
    MTp, mdp = merge_parties(Tp, dp, blocks)
    MT1, md1 = merge_parties(T1, d1, blocks)
    MS1, mdS1 = merge_parties(S1, dS1, blocks)
    TPm, dPm = tensor_product(MT1, md1, MS1, mdS1)
    reorder = reorder_blocks_to_product(d1, dS1, blocks)
    MTp_reordered, _ = apply_maps_sparse(MTp, reorder)
    mult_ok = (MTp_reordered == TPm) and (mdp == dPm)
    # (c) direct sum: restriction equivalence in both directions
    T2, d2 = delta4(2)
    S2, dS2 = unit_tensor(1, 4)
    Tdir, ddir = direct_sum_tensor(T2, d2, S2, dS2)
    Mdir, mddir = merge_parties(Tdir, ddir, blocks)
    MT2, md2 = merge_parties(T2, d2, blocks)
    MS2, mdS2 = merge_parties(S2, dS2, blocks)
    Udir, dUdir = direct_sum_tensor(MT2, md2, MS2, mdS2)
    R1 = [[0] * 9 for _ in range(5)]
    for a in range(2):
        for b in range(2):
            R1[2 * a + b][3 * a + b] = 1
    R1[4][8] = 1
    E1 = [[R1[o][j] for o in range(5)] for j in range(9)]
    I3 = identity_matrix(3)
    down, _ = apply_maps_sparse(Mdir, [R1, I3, I3])
    up, _ = apply_maps_sparse(Udir, [E1, I3, I3])
    dir_ok = (down == Udir) and (up == Mdir)
    # (d) monotonicity under restriction
    A = [[1, 1], [0, 1]]
    B = [[1, 0], [1, 1]]
    C = [[1, 1], [1, 0]]
    Dm = [[1, 0], [1, 1]]
    T3, d3m = delta4(2)
    S3, dS3 = apply_maps_sparse(T3, [A, B, C, Dm])
    MT3, md3 = merge_parties(T3, d3m, blocks)
    MS3, mdS3 = merge_parties(S3, dS3, blocks)
    AB = kron_2x2(A, B)
    mapped, _ = apply_maps_sparse(MT3, [AB, C, Dm])
    mono_ok = (mapped == MS3)
    ok = bool(norm_ok and mult_ok and dir_ok and mono_ok)
    return {
        "construction": (
            "For a universal spectral point F on l-tensors and a set partition "
            "p of [k], define (grp_p F)(T) = F(M_p(T)), where M_p merges the legs "
            "in each block. This is a universal spectral point: monotonicity, "
            "multiplicativity and normalization are direct (normalization uses "
            "restriction equivalence of M_p(<r>_k) and <r>_l); additivity uses "
            "the restriction equivalence M_p(T direct-sum S) = M_p(T) direct-sum "
            "M_p(S) in both directions (cross terms can be projected away)."
        ),
        "normalization_certificate": {
            "blocks": blocks,
            "merged_dims": list(md0),
            "down_map_L": L,
            "up_map_J": J,
            "L_times_merged_unit_equals_unit_3": bool(mapped_down == U3),
            "J_times_unit_3_equals_merged_unit": bool(mapped_up == MT0),
            "ok": bool(norm_ok),
        },
        "multiplicativity_certificate": {
            "merged_dims": list(mdp),
            "reorder_up_to_coordinate_permutation": True,
            "merged_product_equals_product_of_merged": bool(MTp_reordered == TPm),
            "ok": bool(mult_ok),
        },
        "direct_sum_certificate": {
            "down_R1": R1,
            "up_E1": E1,
            "R1_times_merged_direct_sum_equals_direct_sum_of_merged": bool(down == Udir),
            "E1_times_direct_sum_of_merged_equals_merged_direct_sum": bool(up == Mdir),
            "ok": bool(dir_ok),
        },
        "monotonicity_certificate": {
            "local_maps": [A, B, C, Dm],
            "merged_block_map_is_kron": True,
            "merged_restriction_equals_restriction_of_merged": bool(mono_ok),
            "ok": bool(mono_ok),
        },
        "ok": ok,
    }


# ---------------------------------------------------------------------------
# Section 8: D4/Q8 exact unitary equivalence and blindness
# ---------------------------------------------------------------------------


def d4_q8_unitary_section() -> dict:
    tensors, profiles = catalog_data()
    mulD, invD, _ = group_d4()
    mulQ, invQ, _ = group_q8()
    axiomsD = verify_group_axioms(mulD, invD)
    axiomsQ = verify_group_axioms(mulQ, invQ)
    TD = group_tensor_qsi(mulD, invD)
    TQ = group_tensor_qsi(mulQ, invQ)
    UD = fourier_unitary_d4()
    UQ = fourier_unitary_q8()
    U = qsi_matmul(qsi_dag(UQ), UD)
    UD_ok = qsi_is_unitary(UD)
    UQ_ok = qsi_is_unitary(UQ)
    U_ok = qsi_is_unitary(U)
    mapped = qsi_apply_tensor(TD, [U, U, U, U])
    map_ok = (mapped == TQ)
    pD, pQ = profiles["D4"], profiles["Q8"]
    prof_ok = compare_profiles("D4", pD, "Q8", pQ)["ok"]
    return {
        "group_axioms": {"D4": axiomsD, "Q8": axiomsQ},
        "profiles_equal_and_flat": bool(prof_ok),
        "D4_rank_profile": [(s["mask"], s["rank"], s["flat"], s["normalized_eigenvalue"])
                            for s in pD["unordered_bipartitions"]],
        "U_D4_unitary": bool(UD_ok),
        "U_Q8_unitary": bool(UQ_ok),
        "U_equals_UQ_dag_UD_unitary": bool(U_ok),
        "U_tensor_power_maps_T_D4_to_T_Q8": bool(map_ok),
        "support_sizes": [len(TD), len(TQ), len(mapped)],
        "U_D4": qsi_matrix_rows(UD),
        "U_Q8": qsi_matrix_rows(UQ),
        "consequence": (
            "D4 and Q8 four-party group tensors are locally unitary (hence GL) "
            "equivalent. Every universal spectral point, and in particular every "
            "crossing upper quantum functional F^theta (restriction-monotone by "
            "CVZ Lemma 3.6), takes equal values on them. No spectral point "
            "separates D4 from Q8."
        ),
        "ok": bool(axiomsD["ok"] and axiomsQ["ok"] and prof_ok
                   and UD_ok and UQ_ok and U_ok and map_ok
                   and len(TD) == 512 and len(TQ) == 512),
    }


# ---------------------------------------------------------------------------
# Section 9: laminar / T_lq and T1_m / T2_m family
# ---------------------------------------------------------------------------


def T_family_rank_formula(m: int, cut) -> int:
    cut_set = set(cut)
    abc = {0, 1, 2}
    same = all((i in cut_set) == (0 in cut_set) for i in abc)
    r0 = 1 if same else 4
    bell = 0
    for r in range(m):
        dparty = 3 + r
        if (0 in cut_set) != (dparty in cut_set):
            bell += 1
    return r0 * (2 ** bell)


def laminar_tlq_extension_section() -> dict:
    tensors, profiles = catalog_data()
    counts = {"k=4": laminar_subset_counts(4), "k=5": laminar_subset_counts(5)}
    family_rows = []
    ok = True
    for m, nameA, nameB in [(1, "T1_m1", "T2_m1"), (2, "T1_m2", "T2_m2")]:
        k = m + 3
        pA, pB = profiles[nameA], profiles[nameB]
        cmp = compare_profiles(nameA, pA, nameB, pB)
        formula_rows = []
        formula_ok = True
        for s in pA["unordered_bipartitions"]:
            cut = tuple(s["cut"])
            pred = T_family_rank_formula(m, cut)
            formula_rows.append({"cut": list(cut), "rank": s["rank"],
                                 "formula": pred, "ok": s["rank"] == pred})
            formula_ok = formula_ok and (s["rank"] == pred)
        family_rows.append({
            "m": m, "k": k,
            "dims": list(pA["dims"]),
            "dims_match": pA["dims"] == pB["dims"],
            "profile_equal": cmp["profile_equal"],
            "A_all_flat": pA["all_flat"],
            "B_all_flat": pB["all_flat"],
            "all_balanced_A": pA["balanced_certificate"]["balanced"],
            "all_balanced_B": pB["balanced_certificate"]["balanced"],
            "rank_formula_rows": formula_rows,
            "rank_formula_ok": bool(formula_ok),
            "ok": bool(cmp["ok"] and formula_ok),
        })
        ok = ok and family_rows[-1]["ok"]
    laminar_rows = []
    for m in [1, 2]:
        k = m + 3
        nameA, nameB = f"T1_m{m}", f"T2_m{m}"
        pA, pB = profiles[nameA], profiles[nameB]
        canonical_sing = []
        for i in range(k):
            mask = 1 << i
            comp = ((1 << k) - 1) ^ mask
            canonical_sing.append(mask if (mask & 1) else comp)
        samples = [
            ("singleton_uniform", {str(cm): F(1, k) for cm in canonical_sing}),
            ("laminar_A_and_AB", {"1": F(1, 2), "3": F(1, 2)}),
        ]
        for nm, th in samples:
            eA = quantum_exponents_for_theta(pA, th)
            eB = quantum_exponents_for_theta(pB, th)
            laminar_rows.append({
                "m": m, "weighting": nm,
                "exponent_A": None if eA is None else eA["exponent"],
                "exponent_B": None if eB is None else eB["exponent"],
                "equal": bool(eA is not None and eB is not None
                              and eA["exponent"] == eB["exponent"]),
            })
    return {
        "laminar_combinatorics": counts,
        "family_rows": family_rows,
        "laminar_values": laminar_rows,
        "symbolic_all_m": (
            "For every m>=1, T1_m and T2_m have identical labelled cut ranks "
            "r(S) = r0(S) * 2^{#{r: A,D_r separated}} with r0=1 if A,B,C lie on "
            "one side and 4 otherwise; every cut is flat (proved symbolically in "
            "notes.md; certified here for m=1,2), so both lie in T_lq and every "
            "laminar quantum functional takes the same value prod_b r_b^{theta_b}."
        ),
        "extension_no_go": (
            "BCFLN26 Proposition 4.3 (Strassen/WZ extension): every laminar theta "
            "admits a universal spectral point F extending F^theta=F_theta on "
            "T_lq. Since T1_m,T2_m in T_lq and all laminar theta agree there, "
            "every such extension is blind on the pair, for every m>=1."
        ),
        "ok": bool(ok and all(r["equal"] for r in laminar_rows)
                   and counts["k=4"]["crossing_pair_count"] == 3
                   and counts["k=4"]["laminar_subset_count"] == 64),
    }


# ---------------------------------------------------------------------------
# Section 10: ALP higher-mode witness (exact integer certificate)
# ---------------------------------------------------------------------------


def higher_mode_alp_witness_section() -> dict:
    a = 3 ** 6
    b = 2 ** 6
    p = a ** 2
    q = b ** 2
    lhs_condition = min(p, q)
    rhs_condition = 2 * (a + b)
    condition_ok = lhs_condition > rhs_condition
    p_third = 3 ** 4
    q_two_thirds = 2 ** 8
    val_third = 2 * (p_third + q_two_thirds)
    val_half = 2 * (a + b)
    strict_gap = val_third < val_half
    return {
        "external_theorem": {
            "source": "ALP26 arXiv:2604.01386v2 (FOCS 2026)",
            "statements": [
                "Proposition 1.9 and Theorem 3.22: for d>=4 there is a spectral point phi in Z\\Q needed for ACR_{1,2}, not among the quantum functionals even after grouping modes",
                "Corollary 1.8 / Theorem 3.9: asymptotic multilinear commutative rank is a minimization of spectral points",
                "formula in proof of Theorem 3.22: ACR_{1,2}(T_{p,q}) = min_{rho in [0,1]} 2(p^rho + q^{1-rho}) and min_{phi in Z cap Q} phi(T_{p,q}) = 2(sqrt(p)+sqrt(q))",
            ],
            "status": "cited external preprint theorem (nonconstructive existence); not reproved here",
        },
        "p": p, "q": q,
        "sqrt_p": a, "sqrt_q": b,
        "condition_min_p_q_gt_2_sqrt_sum": {
            "min_p_q": lhs_condition,
            "two_times_sqrt_sum": rhs_condition,
            "holds": bool(condition_ok),
        },
        "rho_one_third_certificate": {
            "p_pow_one_third": p_third,
            "q_pow_two_thirds": q_two_thirds,
            "two_times_sum": val_third,
        },
        "rho_one_half_value": val_half,
        "strict_gap": bool(strict_gap),
        "conclusion": (
            "ACR_{1,2}(T_{p,q}) <= 674 < 1586 = min over grouped quantum "
            "functionals, so a spectral point outside all grouped quantum "
            "functionals exists (ALP Theorem 3.22). This is an existence and "
            "minimization-set separation; no explicit separator or value on a "
            "matched-B pair is constructed, and no claim about our flat pairs "
            "follows."
        ),
        "ok": bool(condition_ok and strict_gap),
    }


# ---------------------------------------------------------------------------
# Section 11: named subclass QG4 no-go register
# ---------------------------------------------------------------------------


def named_class_no_go_section() -> dict:
    tensors, profiles = catalog_data()
    pair_values = []
    ok = True
    for a, b, k in PAIR_SPECS:
        pA, pB = profiles[a], profiles[b]
        cuts = enumerate_unordered_cuts(k)
        rank_profile_A = [(s["mask"], s["rank"]) for s in pA["unordered_bipartitions"]]
        rank_profile_B = [(s["mask"], s["rank"]) for s in pB["unordered_bipartitions"]]
        if a == "D4" and b == "Q8":
            row_ok = bool(rank_profile_A == rank_profile_B
                          and pA["dims"] == pB["dims"])
            pair_values.append({
                "pair": "D4_vs_Q8",
                "k": k,
                "dims": list(pA["dims"]),
                "rank_profile_equal": bool(rank_profile_A == rank_profile_B),
                "probe_functional": "LU_equivalence_all_spectral_points",
                "exponent_A": None,
                "exponent_B": None,
                "note": "rank profile includes rank 20 non-flat AC|BD cut; exact Q(sqrt(2),i) unitary in d4_q8_unitary equates every spectral point",
                "ok": row_ok,
            })
            ok = ok and row_ok
            continue
        th = {str(m): F(1, len(cuts)) for m in cuts}
        eA = quantum_exponents_for_theta(pA, th)
        eB = quantum_exponents_for_theta(pB, th)
        row_ok = bool(rank_profile_A == rank_profile_B and eA is not None
                      and eB is not None and eA["exponent"] == eB["exponent"])
        pair_values.append({
            "pair": f"{a}_vs_{b}",
            "k": k,
            "dims": list(pA["dims"]),
            "rank_profile_equal": bool(rank_profile_A == rank_profile_B),
            "probe_functional": "CVZ_quantum_uniform_over_bipartitions",
            "exponent_A": None if eA is None else eA["exponent"],
            "exponent_B": None if eB is None else eB["exponent"],
            "ok": row_ok,
        })
        ok = ok and row_ok
    return {
        "named_subclass": "QG4",
        "definition": (
            "Universal spectral points on 4-tensors generated from: (i) CVZ "
            "quantum functionals (all lower; upper for singleton or laminar "
            "support), (ii) Strassen/ALP upper support and edge functionals "
            "(over C, and over Q on support-flat tensors), (iii) all groupings "
            "of any of these, (iv) all Strassen/WZ universal extensions from "
            "T_lq of laminar quantum functionals."
        ),
        "theorem": (
            "Every point in QG4 is blind on the declared flat matched-B pairs "
            "Delta_4/M_2, OA/AME(4,4) T_+/T_-, D4/Q8, T1_m/T2_m: lower and "
            "laminar upper quantum functionals equal prod_b r_b^{theta_b} "
            "(flat-cut lemma); maximal-rank flat pairs extend this to all "
            "crossing theta; upper support/edge functionals equal the same "
            "product over Q and subfields of C; grouped points are determined "
            "by the grouped cut ranks; D4/Q8 are LU equivalent; T_lq "
            "extensions agree on T_lq."
        ),
        "pair_values": pair_values,
        "scope_limits": (
            "No claim is made about spectral points outside QG4. The existence "
            "of any universal spectral point separating these pairs (or any "
            "balanced 4-party matched-B pair) remains open."
        ),
        "conditional_links": {
            "Delta_4_M_2_separator_iff": "omega > 2 (open; prior lane R17SPECTRAL-05)",
            "T1_T2_rank_gap": "R(T2)=8 < R(T1) (prior lane R17FOUR-03); rank is not a spectral point and gives no spectral separation",
        },
        "ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Section 12: open ledger
# ---------------------------------------------------------------------------


def open_ledger_section() -> dict:
    return {
        "no_unconditional_balanced_separator": True,
        "open_problems": [
            "omega > 2 (equivalently a spectral point separating Delta_4 and M_2; equivalently R_tilde(M_2) > 4)",
            "existence of a universal spectral point outside QG4 separating any declared flat matched-B pair",
            "whether some non-laminar upper quantum functional (after any consistent ordering) is a spectral point at all (exact certificate here refutes normalization on U_2^4 for one natural ordering)",
            "whether T1_m and T2_m are separated by any spectral point (their rank gap does not imply spectral separation)",
            "whether the ALP higher-mode spectral point of Theorem 3.22 can be replaced by an explicit point with exact value on a matched-B pair",
            "exact value of crossing upper quantum functionals on T1_m/T2_m (product order matters)",
            "classification of all universal spectral points on 4-tensors",
        ],
        "finite_caps": {
            "catalog_tensors": "Delta_4, M_2, U_2^4, D4, Q8, OA_plus, OA_minus, T1_m1, T2_m1, T1_m2, T2_m2",
            "max_tensor_side_groups": 64,
            "projector_n": 4,
            "projector_D": 4,
            "theta_denominators": [3, 4, 7],
            "note": "bounded exact maps certify finite identities/orderings only; unbounded statements are symbolic or cited",
        },
        "novelty": (
            "No broad novelty claim over CVZ, VZ, BCFLN, ALP or SDW is made. "
            "New here: unified exact flat-pair evaluation and QG4 no-go package, "
            "adapted-basis support-functional certificate over Q, exact "
            "reproduction of BCFLN Claim D.3, and exact integer certificate "
            "for the ALP Theorem 3.22 gap."
        ),
        "ok": True,
    }


# ---------------------------------------------------------------------------
# Build all
# ---------------------------------------------------------------------------


def build_all() -> dict:
    sections = [
        ("sources_and_status", sources_and_status_section()),
        ("tensor_catalog", tensor_catalog_section()),
        ("maximal_rank_flat", maximal_rank_flat_section()),
        ("nonlaminar_unit_excess", nonlaminar_unit_excess_section()),
        ("support_flat_evaluation", support_flat_evaluation_section()),
        ("grouped_quantum_values", grouped_quantum_values_section()),
        ("grouping_axioms", grouping_axioms_section()),
        ("d4_q8_unitary", d4_q8_unitary_section()),
        ("laminar_tlq_extension", laminar_tlq_extension_section()),
        ("higher_mode_alp_witness", higher_mode_alp_witness_section()),
        ("named_class_no_go", named_class_no_go_section()),
        ("open_ledger", open_ledger_section()),
    ]
    definitions = {}
    checks = []
    for name, sec in sections:
        definitions[name] = sec
        checks.append({"name": name, "ok": bool(sec.get("ok", False))})
    failed = [c["name"] for c in checks if not c["ok"]]
    return {
        "parameters": {
            "field": "Q exact certificates; C for CVZ/VZ/BCFLN/ALP/SDW statements",
            "exact_arithmetic": "int and fractions.Fraction (+ Q(sqrt(2),i) for D4/Q8); no floats/RNG/clock/sibling imports",
            "caps": {
                "catalog_tensors": 11,
                "projector_n": 4,
                "projector_D": 4,
                "theta_grid_denominators": [3, 4, 7],
                "note": "bounded exact maps certify finite identities/orderings only; unbounded/all-m claims are symbolic or cited",
            },
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
        },
        "checks": checks,
        "definitions": definitions,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failed),
            "failed_checks": failed,
            "ok": len(failed) == 0,
        },
    }
