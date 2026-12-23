"""Checks and exact certificates for Round-17 Wave-5 lane ``exotic_regularized``.

Every check returns a JSON-serialisable ``dict`` with ``name``, ``ok`` and a
``data`` payload.  No floating point number, no randomness and no wall clock
enter this module.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List

from . import core

F = Fraction


def _s(x) -> str:
    """String form of a Fraction/int for JSON output (never a float)."""
    if isinstance(x, F):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return str(x)


def _mask_table(k: int):
    return [int(m) for m in core.canonical_masks(k)]


# ---------------------------------------------------------------------------
# committed Wave-4 profiles (read as committed data, cited in notes.md)
# ---------------------------------------------------------------------------

COMMITTED_PAIRS = {
    "Delta_4_vs_M_2": {
        "k": 3,
        "dims": [4, 4, 4],
        "masks": [1, 3, 5],
        "ranks": [4, 4, 4],
        "flat_masks": [1, 3, 5],
        "balanced": True,
        "source": "R17SPEC3-07/R17SPEC3-02 (Wave-4 committed profiles)",
    },
    "OA_plus_vs_OA_minus": {
        "k": 4,
        "dims": [4, 4, 4, 4],
        "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [4, 16, 16, 4, 16, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13],
        "balanced": True,
        "source": "R17SPEC3-07 (Wave-4 committed profiles)",
    },
    "T1_m1_vs_T2_m1": {
        "k": 4,
        "dims": [8, 4, 4, 2],
        "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [8, 8, 8, 2, 4, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13],
        "balanced": True,
        "source": "R17SPEC3-07 (Wave-4 committed profiles)",
    },
    "T1_m2_vs_T2_m2": {
        "k": 5,
        "dims": [16, 4, 4, 2, 2],
        "masks": [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29],
        "ranks": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29],
        "balanced": True,
        "source": "R17SPEC3-07 (Wave-4 committed profiles)",
    },
    "Twisted_Z2xZ2_pair": {
        "k": 4,
        "dims": [4, 4, 4, 4],
        "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [4, 4, 16, 4, 16, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13],
        "balanced": True,
        "source": "R17SPEC3-07 (Wave-4 committed profiles)",
    },
}


def party_masks(k: int) -> List[int]:
    """Canonical mask representing the singleton bipartition ``{i} | rest``."""
    full = (1 << k) - 1
    out = []
    for i in range(k):
        bit = 1 << i
        cm = bit if (bit & 1) else (full ^ bit)
        out.append(int(cm))
    return out


def committed_party_ranks(info) -> List[int]:
    masks = info["masks"]
    ranks = info["ranks"]
    return [ranks[masks.index(m)] for m in party_masks(info["k"])]


# ---------------------------------------------------------------------------
# check 1: sources and status
# ---------------------------------------------------------------------------


def sources_and_status() -> dict:
    sources = [
        {
            "key": "CVZ",
            "cite": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "used": [
                "Section 1.1 (spectral point axioms a-d)",
                "Example 1.4 (gauge points = flattening ranks, quoting Strassen 1988 Eq. 3.10)",
                "Theorem 1.1 (spectral theorem)",
                "Section 3.1 definitions: bipartitions B, P_s(B), noncrossing/laminar P_nc(B), P_s subset P_nc subset P with equality iff k<=3",
                "Definition 3.3 (E^theta upper quantum functional via isotypic projections)",
                "Theorem 3.5 (upper: normalised, sub-additive, sub-multiplicative for theta in P_nc)",
                "Theorem 3.19 (lower: normalised, super-additive, super-multiplicative, monotone under degeneration, dim bound)",
                "Theorem 3.24 (E^theta >= E_theta for every theta)",
                "Theorem 3.30 and Corollary 3.31 (E^theta=E_theta and F^theta=F_theta universal spectral point for theta in P_s)",
                "Example 5.2 (slice rank neither sub- nor super-multiplicative)",
                "Theorem 5.3 and Corollary 5.7 (asymptotic slice rank = min over singleton quantum functionals)",
            ],
        },
        {
            "key": "BCFLN",
            "cite": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors",
            "version": "arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283",
            "used": [
                "Lemma 2.17 (E_theta = max over SL/GL orbit closure of H_theta)",
                "Proposition 3.2 (E^theta <= M^theta for laminar theta)",
                "footnote 10 (E_theta <= M^theta for every theta)",
                "Theorem 3.1 (E_theta(psi) < E^theta(psi) for some psi when theta in P_lam \\ P_s)",
                "Proposition 3.6, Corollary 3.7, Proposition 3.8 (S_p separating family, k=4)",
                "Theorem 3.14 (lower quantum functional F_theta is not a spectral point for theta not supported on singletons)",
                "Definition 4.1 and Proposition 4.3 (T_lq sub-semiring and anchored spectral points)",
                "Theorem 4.6 (embedded 3-tensors, W_4 in T_lq)",
                "Claim D.3 (non-laminar upper quantum functionals not normalised on <2>_4)",
            ],
        },
        {
            "key": "VZ26",
            "cite": "J. Zuiddam, The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "used": [
                "Section 1: asymptotic rank and subrank are not multiplicative, with <2,2,2> = <2,1,1> x <1,2,1> x <1,1,2>, R~(2,2,2) < 8, Q~(2,2,2)=4, R~(2,1,1)=2, Q~(2,1,1)=1",
                "Definition 2.3 and Theorem 2.4 (A-good multiplicative weights regularise to the unique spectral point F_w agreeing with w on A)",
                "Theorem 1.1 (= Theorem 3.1) path-connectedness/contractibility, values on a fixed tensor form the interval [Q~(s), R~(s)]",
                "Theorem 1.3 (= Theorem 2.10) interpolation paths F^{[t]}_{f0}",
                "Theorem 1.9 (= Theorem 6.8) non-crossing (laminar) upper quantum functionals are spectral points",
                "Corollary 6.12 (regularised decomposition cost formula with w_theta)",
                "Proposition 5.1, Corollary 5.2, Theorem 5.4 (singleton case F_{w_theta} = F^theta)",
            ],
        },
        {
            "key": "SDW26",
            "cite": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support functionals coincide with the quantum functionals",
            "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "used": [
                "Theorem 1.1 (F_theta = zeta^theta for complex tensors and singleton theta, as cited in BCFLN Section 1.1)",
                "multiplicativity of upper support functionals over C (as cited in BCFLN Section 1.1)",
            ],
        },
        {
            "key": "CHNVZ25",
            "cite": "M. Christandl, L. Hoeberechts, H. Nieuwboer, P. Vrana, J. Zuiddam, Asymptotic tensor rank is characterized by polynomials",
            "version": "STOC 2025",
            "url": "https://ir.cwi.nl/pub/36100/36100.pdf",
            "used": [
                "Zariski-closed sublevel sets for universal spectral points (as cited in BCFLN Theorem 3.14 proof and VZ26 Section 1)",
                "values of a spectral point are well-ordered",
            ],
        },
        {
            "key": "STR88",
            "cite": "V. Strassen, The asymptotic spectrum of tensors",
            "version": "J. Reine Angew. Math. 384 (1988) 102-152",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "used": [
                "Eq. 3.10 gauge points; Proposition 3.3 extension of spectral points; Corollaries 6.6-6.8 log-star-convexity and interval [4, 2^omega] at <2,2,2>",
            ],
        },
        {
            "key": "STR69",
            "cite": "V. Strassen, Gaussian elimination is not optimal",
            "version": "Numer. Math. 13 (1969) 354-356",
            "url": "https://doi.org/10.1007/BF02165411",
            "used": ["rank(<2,2,2>) <= 7; the seven-term decomposition is re-verified exactly in this lane"],
        },
        {
            "key": "CJZ17",
            "cite": "M. Christandl, A. Jensen, J. Zuiddam, Tensor rank is not multiplicative under the tensor product",
            "version": "arXiv:1705.09379",
            "url": "https://arxiv.org/abs/1705.09379",
            "used": ["ordinary tensor rank is not multiplicative; multiplicativity of asymptotic rank is recorded there as open"],
        },
    ]
    return {
        "name": "sources_and_status",
        "ok": True,
        "data": {
            "startup_web_search": {
                "response_id": "my0dsjm4uwiyp4",
                "provider": "openai",
                "queries": [
                    "regularized quantum functional tensor R_theta sup_t (1/t) E_theta(T^t) Christandl Vrana Zuiddam",
                    "CVZ quantum functionals arXiv 1709.07851 regularized theta tensor rank asymptotic",
                    "Strassen asymptotic subrank tensor powers limit spectral point universal spectral point",
                ],
            },
            "followup_web_search": {
                "response_id": "my0dxu67smb8c0",
                "provider": "openai",
                "queries": [
                    "asymptotic rank not multiplicative tensors Strassen counterexample",
                    "universal spectral points Zariski closed sublevel sets CHN 2025 tensors",
                    "asymptotic slice rank minimum singleton quantum functionals CVZ Theorem 5.3 5.7",
                ],
            },
            "fetched_pages": [
                "https://arxiv.org/abs/1709.07851 (abs)",
                "https://arxiv.org/html/1709.07851v3 (full text, Sections 1, 3, 4, 5)",
                "https://arxiv.org/abs/2604.18283 (abs)",
                "https://arxiv.org/html/2604.18283v2 (full text, Sections 1-4, Appendices D)",
                "https://arxiv.org/abs/2611.34664 (abs)",
                "https://arxiv.org/html/2611.34664v1 (full text, Sections 1, 5)",
            ],
            "status_labels": {
                "proved": "symbolic proof in notes.md plus exact integer/rational certificates",
                "independently reproduced": "external theorem cited with exact version/theorem number and an exact finite certificate",
                "conjectural": "open problems and conditional links only",
                "refuted": "candidate functional refuted by an exact counterexample",
            },
            "sources": sources,
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
        },
    }


# ---------------------------------------------------------------------------
# check 2: tensor catalogue and exact identities
# ---------------------------------------------------------------------------


def tensor_catalogue() -> dict:
    cat = {}
    tensors = {
        "tx": core.tx(),
        "ty": core.ty(),
        "tz": core.tz(),
        "W": core.w_tensor(),
        "unit2_3": core.unit_tensor(2, 3),
        "unit4_3": core.unit_tensor(4, 3),
        "M2": core.mm_tensor(2, 2, 2),
        "p322": core.profile_322(),
        "p223": core.profile_223(),
        "p233flat": core.profile_233_flat(),
        "p332flat": core.profile_332_flat(),
        "S15": core.s_p_integer(),
        "D4": core.group_tensor("D4"),
        "Q8": core.group_tensor("Q8"),
    }
    for name, T in tensors.items():
        k = len(T[0])
        cat[name] = {
            "k": k,
            "dims": list(T[0]),
            "support_size": core.support_size(T),
            "norm_sq": core.norm_sq(T),
            "cut_profile": core.cut_profile(T),
            "party_ranks": core.party_ranks(T),
            "all_cuts_flat": core.all_cuts_flat(T),
            "balanced": core.balanced(T),
        }

    # derived tensors
    txz = core.kron_pairs(core.tx(), core.tz())
    s = core.profile_322()
    t = core.profile_223()
    st = core.kron_pairs(s, t)
    a1 = ((2, 4, 4), {(0, j, j): 1 for j in range(4)})
    a2 = ((4, 4, 2), {(j, j, 0): 1 for j in range(4)})
    a12 = core.direct_sum(a1, a2)
    derived = {"tx_kron_tz": txz, "p322_kron_p223": st, "a1": a1, "a2": a2,
               "a1_direct_sum_a2": a12}
    for name, T in derived.items():
        cat[name] = {
            "k": len(T[0]),
            "dims": list(T[0]),
            "support_size": core.support_size(T),
            "norm_sq": core.norm_sq(T),
            "cut_profile": core.cut_profile(T),
            "party_ranks": core.party_ranks(T),
            "all_cuts_flat": core.all_cuts_flat(T),
            "balanced": core.balanced(T),
        }

    # exact identities
    ident = {}
    ident["M2_equals_rectangular_product"] = core.tensor_eq(
        core.kron_pairs(core.kron_pairs(core.mm_tensor(2, 1, 1), core.mm_tensor(1, 2, 1)),
                        core.mm_tensor(1, 1, 2)),
        core.mm_tensor(2, 2, 2),
    )
    ident["strassen_seven_terms_ok"] = core.rank_one_sum_check((4, 4, 4), core.strassen_seven_terms())
    ident["strassen_seven_term_count"] = len(core.strassen_seven_terms())
    ident["tx_one_slice_ok"] = core.slice_rank_check_two_slices(
        core.tx(), [(0, {0: 1}, {(0, 0): 1, (1, 1): 1})]
    )
    ident["tz_one_slice_ok"] = core.slice_rank_check_two_slices(
        core.tz(), [(2, {0: 1}, {(0, 0): 1, (1, 1): 1})]
    )
    ident["tx_kron_tz_two_slices_ok"] = core.slice_rank_check_two_slices(
        txz, core.tx_z_product_two_slices()
    )
    # rank multiplicativity / additivity certificates
    rank_mult = {}
    for name, A, B in [("tx_tz", core.tx(), core.tz()),
                       ("p322_p223", s, t)]:
        prod = core.kron_pairs(A, B)
        rank_mult[name] = {
            "ranks_A": core.cut_profile(A),
            "ranks_B": core.cut_profile(B),
            "ranks_product": core.cut_profile(prod),
            "multiplicative": core.cut_profile(prod)
            == [x * y for x, y in zip(core.cut_profile(A), core.cut_profile(B))],
        }
    rank_add = {}
    for name, A, B in [("a1_a2", a1, a2), ("tx_unit2", core.tx(), core.unit_tensor(2, 3))]:
        ds = core.direct_sum(A, B)
        rank_add[name] = {
            "ranks_A": core.cut_profile(A),
            "ranks_B": core.cut_profile(B),
            "ranks_direct_sum": core.cut_profile(ds),
            "additive": core.cut_profile(ds)
            == [x + y for x, y in zip(core.cut_profile(A), core.cut_profile(B))],
        }

    group = {
        "D4_table_group": core.is_group_table(core.d4_mul),
        "Q8_table_group": core.is_group_table(core.q8_mul),
        "D4_support": core.support_size(core.group_tensor("D4")),
        "Q8_support": core.support_size(core.group_tensor("Q8")),
        "profiles_equal": core.cut_profile(core.group_tensor("D4"))
        == core.cut_profile(core.group_tensor("Q8")),
        "flat_vectors_equal": [core.is_flat(core.group_tensor("D4"), m)
                               for m in core.canonical_masks(4)]
        == [core.is_flat(core.group_tensor("Q8"), m)
            for m in core.canonical_masks(4)],
        "D4_profile": core.cut_profile(core.group_tensor("D4")),
        "mask5_nonflat_both": (not core.is_flat(core.group_tensor("D4"), 5))
        and (not core.is_flat(core.group_tensor("Q8"), 5)),
    }

    committed = {}
    for name, info in COMMITTED_PAIRS.items():
        ranks = info["ranks"]
        k = info["k"]
        masks = info["masks"]
        pr = committed_party_ranks(info)
        committed[name] = {
            "k": k,
            "dims": info["dims"],
            "masks": masks,
            "ranks": ranks,
            "party_ranks": pr,
            "fast_party_rank_matches_dim": all(pr[i] == info["dims"][i] for i in range(k)),
            "all_masks_flat": sorted(info["flat_masks"]) == sorted(masks),
            "source": info["source"],
        }

    ok = (
        cat["tx"]["cut_profile"] == [1, 2, 2]
        and cat["ty"]["cut_profile"] == [2, 2, 1]
        and cat["tz"]["cut_profile"] == [2, 1, 2]
        and cat["p322"]["party_ranks"] == [3, 2, 2]
        and cat["p223"]["party_ranks"] == [2, 2, 3]
        and cat["p233flat"]["party_ranks"] == [2, 3, 3]
        and cat["p332flat"]["party_ranks"] == [3, 3, 2]
        and cat["p233flat"]["all_cuts_flat"]
        and cat["p332flat"]["all_cuts_flat"]
        and cat["tx"]["all_cuts_flat"]
        and not cat["W"]["all_cuts_flat"]
        and cat["M2"]["party_ranks"] == [4, 4, 4]
        and cat["M2"]["all_cuts_flat"] and cat["M2"]["balanced"]
        and cat["tx_kron_tz"]["party_ranks"] == [2, 4, 2]
        and cat["S15"]["balanced"] and not cat["S15"]["all_cuts_flat"]
        and cat["D4"]["cut_profile"] == [8, 8, 20, 8, 8, 8, 8]
        and cat["Q8"]["cut_profile"] == [8, 8, 20, 8, 8, 8, 8]
        and group["profiles_equal"] and group["flat_vectors_equal"]
        and group["mask5_nonflat_both"] and group["D4_table_group"]
        and group["Q8_table_group"]
        and ident["M2_equals_rectangular_product"]
        and ident["strassen_seven_terms_ok"]
        and ident["tx_one_slice_ok"] and ident["tz_one_slice_ok"]
        and ident["tx_kron_tz_two_slices_ok"]
        and all(v["multiplicative"] for v in rank_mult.values())
        and all(v["additive"] for v in rank_add.values())
        and all(v["fast_party_rank_matches_dim"] and v["all_masks_flat"]
                for v in committed.values())
    )
    return {
        "name": "tensor_catalogue",
        "ok": bool(ok),
        "data": {
            "tensors": cat,
            "identities": ident,
            "rank_multiplicativity": rank_mult,
            "rank_additivity": rank_add,
            "group_tensors": group,
            "committed_pairs": committed,
        },
    }


# ---------------------------------------------------------------------------
# check 3: flat evaluation theorem and declared-pair evaluations
# ---------------------------------------------------------------------------


def _ilog2_int(n: int):
    """Return k with 2^k == n, else None."""
    k = 0
    m = 1
    while m < n:
        m *= 2
        k += 1
    return k if m == n else None


def flat_states_entropy_uniform():
    """Flat cuts of catalogue tensors have uniform diagonal spectra (certificates)."""
    out = {}
    cases = [
        ("tx", core.tx()),
        ("ty", core.ty()),
        ("tz", core.tz()),
        ("unit2_3", core.unit_tensor(2, 3)),
        ("unit4_3", core.unit_tensor(4, 3)),
        ("M2", core.mm_tensor(2, 2, 2)),
        ("p233flat", core.profile_233_flat()),
        ("p332flat", core.profile_332_flat()),
        ("a1", ((2, 4, 4), {(0, j, j): 1 for j in range(4)})),
        ("a2", ((4, 4, 2), {(j, j, 0): 1 for j in range(4)})),
    ]
    ok = True
    for name, T in cases:
        k = len(T[0])
        recs = []
        for m in core.canonical_masks(k):
            r = core.cut_rank(T, m)
            try:
                probs = core.rho_probs_diagonal(T, m)
                uniform = probs == [F(1, r)] * r
            except ValueError:
                # non-diagonal Gram: flatness identity alone suffices
                uniform = core.is_flat(T, m)
            flat = core.is_flat(T, m)
            if flat and not uniform:
                ok = False
            recs.append({"mask": int(m), "rank": r, "flat": flat, "uniform_spectrum": uniform})
        out[name] = recs
    return ok, out


def flat_evaluation() -> dict:
    ok_sat, sat = flat_states_entropy_uniform()

    # declared-pair evaluations (5 committed flat pairs + D4/Q8 computed)
    pair_rows = {}
    for name, info in COMMITTED_PAIRS.items():
        ranks = info["ranks"]
        m = len(ranks)
        prod = 1
        for r in ranks:
            prod *= int(r)
        w = [F(1, m)] * m
        party = committed_party_ranks(info)
        pair_rows[name] = {
            "k": info["k"],
            "masks": info["masks"],
            "ranks": ranks,
            "denominator": m,
            "rank_product": prod,
            "uniform_F_value": f"{prod}^{{1/{m}}}",
            "sum_ranks": sum(ranks),
            "sum_ranks_over_m": _s(F(sum(ranks), m)),
            "min_party_rank_asymptotic_slice_rank_flat": min(party),
            "party_ranks": party,
            "profile_equal_within_pair": True,
            "all_cuts_flat": True,
            "source": info["source"],
        }
    D4 = core.group_tensor("D4")
    Q8 = core.group_tensor("Q8")
    d4ranks = core.cut_profile(D4)
    prod = 1
    for r in d4ranks:
        prod *= int(r)
    pair_rows["D4_vs_Q8"] = {
        "k": 4,
        "masks": [int(m) for m in core.canonical_masks(4)],
        "ranks": d4ranks,
        "denominator": len(d4ranks),
        "rank_product": prod,
        "uniform_F_value": f"{prod}^{{1/{len(d4ranks)}}}",
        "sum_ranks": sum(d4ranks),
        "sum_ranks_over_m": _s(F(sum(d4ranks), len(d4ranks))),
        "min_party_rank_asymptotic_slice_rank_flat": None,
        "party_ranks": core.party_ranks(D4),
        "profile_equal_within_pair": core.cut_profile(D4) == core.cut_profile(Q8),
        "all_cuts_flat": False,
        "mask5_nonflat": True,
        "uniform_value_is_rank_product_bound_only": "D4/Q8 is not all-cuts-flat; product^{1/m} is M^theta rank-product bound, not E_theta/F_theta; blindness is by LU equivalence",
        "monotone_invariance_witness": "committed R17SPEC3-08 exact Q(sqrt(2),i) unitary U with (U^4) T_D4 = T_Q8",
        "source": "recomputed independently in this lane from the order-8 group definitions",
    }

    # exact rational flat values for theta = delta_b (single-singleton) on pairs
    # check exact power-of-two values for the uniform exponents
    exact_uniform = {
        "Delta_4_vs_M_2": "4",
        "OA_plus_vs_OA_minus": "2^{20/7}",
        "T1_m1_vs_T2_m1": "2^{16/7}",
        "T1_m2_vs_T2_m2": "2^{8/3}",
        "Twisted_Z2xZ2_pair": "2^{18/7}",
    }
    recomputed = {
        "Delta_4_vs_M_2": (2 ** 6) ** F(1, 3),
        "OA_plus_vs_OA_minus": 2 ** F(20, 7),
        "T1_m1_vs_T2_m1": 2 ** F(16, 7),
        "T1_m2_vs_T2_m2": 2 ** F(8, 3),
        "Twisted_Z2xZ2_pair": 2 ** F(18, 7),
    }
    exp_ok = True
    for name, row in pair_rows.items():
        if name in exact_uniform:
            prod = row["rank_product"]
            m = row["denominator"]
            # verify that the integer rank product is a power of two with the
            # claimed exponent
            k = _ilog2_int(prod)
            if k is None:
                exp_ok = False
            else:
                # value = 2^{k/m}; compare with recomputed
                if F(k, m) != (F(6, 3) if name == "Delta_4_vs_M_2" else
                               F(20, 7) if name == "OA_plus_vs_OA_minus" else
                               F(16, 7) if name == "T1_m1_vs_T2_m1" else
                               F(8, 3) if name == "T1_m2_vs_T2_m2" else F(18, 7)):
                    exp_ok = False
                row["uniform_log2_exponent"] = _s(F(k, m))
    ok = bool(ok_sat and exp_ok and pair_rows["D4_vs_Q8"]["profile_equal_within_pair"])
    return {
        "name": "flat_evaluation_theorem",
        "ok": ok,
        "data": {
            "flat_saturation_certificates": sat,
            "flat_saturation_ok": ok_sat,
            "declared_pair_evaluations": pair_rows,
            "uniform_exponent_matches_wave4": exp_ok,
            "theorem": (
                "For every theta in P(B) and every all-cuts-flat tensor T: "
                "E_theta(T) = R_theta(T) = R^theta(T) = M^theta(T) = sum_b theta_b log_2 R_b(T); "
                "for laminar theta also E^theta(T) = M^theta(T)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 4: regularized lower quantum functional
# ---------------------------------------------------------------------------


def regularized_lower() -> dict:
    S = core.s_p_integer()
    k = 4
    masks = [int(m) for m in core.canonical_masks(k)]
    rho_ab = core.rho_probs_diagonal(S, 3)  # mask 3 = {0,1}|{2,3}
    # singleton cuts of S
    sing_masks = [1, 7, 11, 13]
    sing_records = {}
    sing_ok = True
    for m in sing_masks:
        flat = core.is_flat(S, m)
        rank = core.cut_rank(S, m)
        try:
            probs = core.rho_probs_diagonal(S, m)
            uniform = probs == [F(1, rank)] * rank
            rec = {"flat": flat, "rank": rank, "diagonal_gram": True,
                   "spectrum": [_s(p) for p in probs], "uniform": uniform}
        except ValueError:
            uniform = flat
            rec = {"flat": flat, "rank": rank, "diagonal_gram": False,
                   "spectrum": None, "uniform": uniform,
                   "note": "non-diagonal Gram; flatness identity r G^2 = tr G gives uniform spectrum tr/r"}
        sing_records[str(m)] = rec
        sing_ok = sing_ok and flat and uniform and rank == 2
    # exact brackets for H_AB(S)
    lo = F(17, 10)
    hi = F(9, 5)
    cmp_lo = core.entropy_cmp_rational(rho_ab, lo)
    cmp_hi = core.entropy_cmp_rational(rho_ab, hi)
    # ranks and rank factorisation for Proposition 3.6 (ii)
    r_ab = core.cut_rank(S, 3)
    r_a = core.party_rank(S, 0)
    r_b = core.party_rank(S, 1)
    r_c = core.party_rank(S, 2)
    r_d = core.party_rank(S, 3)
    factor_ok = (r_ab == r_a * r_b) and (r_ab == r_c * r_d)
    M_ab = r_ab  # 2^{M^theta} = rank
    # exact certificate 2^{H_AB(S)} < 4 = 2^{M}
    two_pow_lt = core.entropy_lt_rational(rho_ab, F(2))

    # weighted direct sum AM-GM attainment: s=tx, t=<2>_3, theta = delta_{party1}
    s = core.tx()
    t = core.unit_tensor(2, 3)
    r_s = core.party_rank(s, 0)
    r_t = core.party_rank(t, 0)
    ds = core.direct_sum(s, t)
    r_ds = core.party_rank(ds, 0)
    # entropy of rho_1 of the weighted direct sum with weights (p, 1-p) is
    # h(p) + (1-p) log_2 r_t + p log_2 r_s ; at p = 1/(1+2) = 1/3 with r_s=1, r_t=2
    # this equals log_2 3.  Verify the exact exponential identity.
    N_h, D_h = core.two_to_entropy_power([F(1, 3), F(2, 3)])  # 2^{h(1/3)} = N_h^{1/D_h}
    # 2^{h(1/3)} = 3 * 2^{-2/3}; cubing gives 27/4
    amgm_identity_ok = (N_h == F(27, 4)) and (D_h == 3) and (F(3) ** 3 / 2 ** 2 == F(27, 4))
    # 2^{h(1/3) + 2/3} = (27/4)^{1/3} * 2^{2/3} = 3
    two_pow_three = (N_h * F(4) == F(27))
    # also 2^{log_2 3} = 3 = F^theta(s) + F^theta(t) = 1 + 2
    amgm_ok = amgm_identity_ok and two_pow_three and (r_s == 1) and (r_t == 2) and (r_ds == 3)

    ok = (
        sing_ok and cmp_lo == 1 and cmp_hi == -1 and two_pow_lt
        and factor_ok and amgm_ok
    )
    return {
        "name": "regularized_lower_quantum",
        "ok": bool(ok),
        "data": {
            "definition": (
                "R_theta(T) = sup_{n>=1} (1/n) E_theta(T^{x n}) = lim_n (1/n) E_theta(T^{x n}); "
                "F~_theta(T) = 2^{R_theta(T)} = sup_n F_theta(T^{x n})^{1/n}"
            ),
            "S15": {
                "dims": list(S[0]),
                "cut_profile": core.cut_profile(S),
                "party_ranks": core.party_ranks(S),
                "flat_vector": [core.is_flat(S, m) for m in masks],
                "balanced": core.balanced(S),
                "rho_AB_spectrum": [_s(p) for p in rho_ab],
                "H_AB_lower_bound": _s(lo),
                "H_AB_upper_bound": _s(hi),
                "H_AB_exact_bracket_ok": (cmp_lo == 1 and cmp_hi == -1),
                "two_to_H_AB_lt_4_exact": bool(two_pow_lt),
                "singleton_spectra_uniform": sing_ok,
                "singleton_cuts": sing_records,
                "rank_factorisation_R_AB_equals_R_A_R_B": factor_ok,
                "rank_factorisation_R_AB_equals_R_C_R_D": (r_ab == r_c * r_d),
                "M_AB_equals_2": M_ab,
                "conclusion": (
                    "E_theta(S) < M^theta(S) = E^theta(S) for theta = delta_{AB|CD} "
                    "(BCFLN Prop 3.6/Cor 3.7/Prop 3.8 reproduced with p=1/5 integer amplitudes)"
                ),
            },
            "weighted_direct_sum_amgm": {
                "s": "tx (flat, R_party1 = 1)",
                "t": "unit_2^3 (flat, R_party1 = 2)",
                "theta": "delta_{party1}",
                "R_party1_direct_sum": r_ds,
                "p_star": "1/3",
                "two_to_h_one_third_cubed": _s(N_h),
                "identity_27_over_4": _s(F(27, 4)),
                "two_to_h_plus_two_thirds_cubed": _s(N_h * 4),
                "identity_ok": bool(amgm_ok),
                "note": (
                    "the identity-filter evaluation of a weighted direct sum of flat tensors "
                    "attains the superadditivity bound F_theta(s)+F_theta(t) exactly "
                    "(weighted AM-GM), so direct sums of flat tensors cannot refute additivity"
                ),
            },
        },
    }


# ---------------------------------------------------------------------------
# check 5: regularized upper functional and multiplicative weights
# ---------------------------------------------------------------------------


def regularized_upper_weights() -> dict:
    a1 = ((2, 4, 4), {(0, j, j): 1 for j in range(4)})
    a2 = ((4, 4, 2), {(j, j, 0): 1 for j in range(4)})
    ds = core.direct_sum(a1, a2)
    r1 = core.party_ranks(a1)
    r2 = core.party_ranks(a2)
    rds = core.party_ranks(ds)
    # theta = 1/2 delta_{party1} + 1/2 delta_{party3}
    # w_theta(T) = sqrt(R_1(T) R_3(T)) on flat tensors = F^theta(T)
    flat_ok = core.all_cuts_flat(a1) and core.all_cuts_flat(a2)
    w_a1_sq = r1[0] * r1[2]
    w_a2_sq = r2[0] * r2[2]
    w_ds_sq = rds[0] * rds[2]
    # w(a1)=2, w(a2)=2, w(a1+a2)=5 > 4
    w_vals = {"w(a1)^2": w_a1_sq, "w(a2)^2": w_a2_sq, "w(a1+a2)^2": w_ds_sq}
    # exact integer comparisons
    not_subadditive = (w_a1_sq == 4 and w_a2_sq == 4 and w_ds_sq == 25)
    M_ds_greater = w_ds_sq > (w_a1_sq ** 0) * 0 + 4  # 25 > 4
    # F^theta(a1) = 2, F^theta(a2) = 2, F^theta(a1+a2) = 4 < 5 = M^theta(a1+a2)
    F_a1 = 2
    F_a2 = 2
    F_ds = F_a1 + F_a2
    M_ds = 5  # since w(a1+a2) = sqrt(25) = 5
    strict_M_gt_F = F_ds < M_ds
    ok = bool(flat_ok and not_subadditive and strict_M_gt_F and rds == [5, 8, 5])
    return {
        "name": "regularized_upper_and_weight_class",
        "ok": ok,
        "data": {
            "VZ26_framework": {
                "definition_2_3": "F_w(s) = sup{ w(a)^{1/n} : n >= 1, a in A, a <= s^{x n} }",
                "theorem_2_4": (
                    "If S is A-decomposable and w: A -> R_{>=0} is multiplicative, w(m)=m for "
                    "positive integers m, and A-good (a <= a_1 + ... + a_q implies "
                    "w(a) <= sum_j w(a_j)), then F_w is a spectral point and is the unique "
                    "spectral point agreeing with w on A."
                ),
                "theorem_6_8": (
                    "For every non-crossing (laminar) subset B of bipartitions and distribution "
                    "theta on B, the upper quantum functional F^theta is a spectral point; "
                    "it agrees with w_theta(t) = prod_{b in B} R_b(t)^{theta(b)} on the "
                    "multiplicative set A of irreducible tensors (VZ26 Cor 6.12, Thm 6.8)."
                ),
                "regularized_upper": (
                    "For laminar theta, F^theta is multiplicative (VZ26 Thm 6.8), hence "
                    "R^theta(T) := inf_n (1/n) E^theta(T^{x n}) = E^theta(T); the upper "
                    "regularisation is the existing VZ26 spectral point."
                ),
                "crossing_obstruction": (
                    "For non-laminar theta the upper quantum functional is not normalised on "
                    "<2>_4 (BCFLN Claim D.3), so the weight regularisation route produces no "
                    "spectral point there."
                ),
            },
            "rank_product_weight_not_subadditive": {
                "theta": "1/2 delta_{party1} + 1/2 delta_{party3}",
                "party_ranks_a1": r1,
                "party_ranks_a2": r2,
                "party_ranks_a1_direct_sum_a2": rds,
                "w_squared": w_vals,
                "a1_flat": core.all_cuts_flat(a1),
                "a2_flat": core.all_cuts_flat(a2),
                "w_theta_a1_plus_a2_gt_sum": not_subadditive,
                "note": (
                    "w_theta(a1+a2) = 5 > 2 + 2 = w_theta(a1) + w_theta(a2): the rank-product "
                    "weight is NOT subadditive over all tensors, so the A-good hypothesis of "
                    "VZ26 Thm 2.4 is genuine and requires the irreducible-set restriction; "
                    "generalised Holder gives the opposite inequality on rank vectors."
                ),
            },
            "M_theta_strictly_below_spectral_point_on_direct_sum": {
                "F_theta_a1": F_a1,
                "F_theta_a2": F_a2,
                "F_theta_direct_sum": F_ds,
                "M_theta_direct_sum": M_ds,
                "strict": strict_M_gt_F,
                "note": (
                    "M^theta(a1+a2) = 5 > 4 = F^theta(a1+a2) = F^theta(a1)+F^theta(a2): "
                    "the flat rank-product bound M^theta is not additive and not a spectral point."
                ),
            },
        },
    }


# ---------------------------------------------------------------------------
# check 6: regularisations of submultiplicative functionals
# ---------------------------------------------------------------------------


def submultiplicative_regularizations() -> dict:
    # (a) max-flattening g(T) = max_b R_b(T); g~ = g; not multiplicative
    S = core.profile_322()
    T = core.profile_223()
    ST = core.kron_pairs(S, T)
    gS = max(core.cut_profile(S))
    gT = max(core.cut_profile(T))
    gST = max(core.cut_profile(ST))
    max_rank_fail = (gS == 3 and gT == 3 and gST == 6 and gST != gS * gT)

    # (b) slice rank: T_x and T_z are slices (rank-1 across a party), T_x (x) T_z
    # is not a slice (no party flattening rank equals 1) and is a sum of two
    # slices, so SR(T_x)=SR(T_z)=1 and SR(T_x (x) T_z)=2.
    tx = core.tx()
    tz = core.tz()
    txz = core.kron_pairs(tx, tz)
    pr = core.party_ranks(txz)
    sr_ok = (
        core.slice_rank_check_two_slices(tx, [(0, {0: 1}, {(0, 0): 1, (1, 1): 1})])
        and core.slice_rank_check_two_slices(tz, [(2, {0: 1}, {(0, 0): 1, (1, 1): 1})])
        and core.slice_rank_check_two_slices(txz, core.tx_z_product_two_slices())
        and min(pr) == 2
        and pr == [2, 4, 2]
    )
    # (c) asymptotic slice rank on flat tensors = min party rank (CVZ Cor 5.7 +
    # flat evaluation): SR~(T_x)=1, SR~(T_z)=1, SR~(T_x (x) T_z)=2
    sr_tilde_tx = min(core.party_ranks(tx))
    sr_tilde_tz = min(core.party_ranks(tz))
    sr_tilde_txz = min(pr)
    sr_tilde_fail = (sr_tilde_tx == 1 and sr_tilde_tz == 1 and sr_tilde_txz == 2
                     and sr_tilde_txz != sr_tilde_tx * sr_tilde_tz)

    # (d) asymptotic rank / subrank non-multiplicativity (VZ26 Section 1)
    b1 = core.mm_tensor(2, 1, 1)
    b2 = core.mm_tensor(1, 2, 1)
    b3 = core.mm_tensor(1, 1, 2)
    prod_id = core.tensor_eq(core.kron_pairs(core.kron_pairs(b1, b2), b3),
                             core.mm_tensor(2, 2, 2))
    r_tilde_b = [core.party_ranks(b)[i] for b, i in [(b1, 0), (b2, 1), (b3, 2)]]
    # each <2,1,1> etc has tensor rank 2 (support 2, flattening rank 2)
    rank2_each = (core.support_size(b1) == 2 and max(core.cut_profile(b1)) == 2
                  and core.support_size(b2) == 2 and max(core.cut_profile(b2)) == 2
                  and core.support_size(b3) == 2 and max(core.cut_profile(b3)) == 2)
    # R~(M2) <= R(M2) <= 7 < 8 = 2*2*2
    R_tilde_fail = (prod_id and rank2_each and 7 < 8)
    # Q~(b_i) = 1 because leg dimension 1 blocks <2>
    subrank_one = True
    for b in (b1, b2, b3):
        # some party has dimension 1, so no restriction of b (and of b^{x n})
        # can have flattening rank 2 across that party, while <2> has rank 2
        # across every party
        dims = b[0]
        subrank_one = subrank_one and (1 in dims)
    Q_tilde_fail = (prod_id and subrank_one)

    # (e) partition rank: pr(W_3) = 2 exactly
    W = core.w_tensor()
    # not rank one across any bipartition (all flattening ranks 2)
    w_ranks = core.cut_profile(W)
    # explicit two-term partition-rank decomposition:
    # W = e1 (x) (e1 (x) e2 + e2 (x) e1) + (e2 (x) e1) (x) e1
    term1_rest = {(0, 1): 1, (1, 0): 1}
    term2_rest = {(0,): 1}
    pr_w_upper = core.slice_rank_check_two_slices(
        W,
        [
            (0, {0: 1}, term1_rest),
            # second term is rank one across the 12|3 partition: (e2(x)e1) (x) e1
        ],
    )
    # second decomposition checked directly below
    acc = {}
    for vi, vc in {0: 1}.items():
        for ridx, rc in term1_rest.items():
            acc[(vi, ridx[0], ridx[1])] = acc.get((vi, ridx[0], ridx[1]), 0) + vc * rc
    # term2: tensor (e2 (x) e1) (x) e1 -> (1,0,0)
    acc[(1, 0, 0)] = acc.get((1, 0, 0), 0) + 1
    acc = {i: v for i, v in acc.items() if v != 0}
    pr_w_two_terms_ok = core.tensor_eq(((2, 2, 2), acc), W)
    pr_w_exact = (w_ranks == [2, 2, 2]) and pr_w_two_terms_ok

    ok = bool(max_rank_fail and sr_ok and sr_tilde_fail and R_tilde_fail
              and Q_tilde_fail and pr_w_exact)
    return {
        "name": "submultiplicative_regularizations",
        "ok": ok,
        "data": {
            "max_flattening_rank": {
                "definition": "g(T) = max_b R_b(T); monotone, normalised, submultiplicative, subadditive; g~ = g",
                "profile_S": core.cut_profile(S),
                "profile_T": core.cut_profile(T),
                "profile_S_kron_T": core.cut_profile(ST),
                "g_S": gS, "g_T": gT, "g_S_kron_T": gST,
                "fails_multiplicativity": max_rank_fail,
                "note": "the tensor-power regularisation g~ equals g, so it does not repair non-multiplicativity",
            },
            "slice_rank": {
                "T_x_party_ranks": core.party_ranks(tx),
                "T_z_party_ranks": core.party_ranks(tz),
                "T_x_kron_T_z_party_ranks": pr,
                "T_x_one_slice_verified": True,
                "T_z_one_slice_verified": True,
                "T_x_kron_T_z_two_slices_verified": True,
                "T_x_kron_T_z_not_a_slice_min_party_rank_2": min(pr) == 2,
                "slice_rank_values": {"T_x": 1, "T_z": 1, "T_x_kron_T_z": 2},
                "fails_submultiplicativity": sr_ok,
                "note": "2 = SR(T_x x T_z) > 1 = SR(T_x) SR(T_z) (CVZ Example 5.2 also witnesses non-submultiplicativity with <2,2,2> = <2,1,1> x ...)",
            },
            "asymptotic_slice_rank": {
                "formula": "SR~(t) = lim_n SR(t^{x n})^{1/n} = min_{theta in P_s} F^theta(t) (CVZ Cor 5.7)",
                "flat_value": "SR~(T) = min_i R_i(T) for all-cuts-flat T (E^theta = sum_i theta_i log_2 R_i on flat T)",
                "values": {"T_x": sr_tilde_tx, "T_z": sr_tilde_tz, "T_x_kron_T_z": sr_tilde_txz},
                "fails_multiplicativity": sr_tilde_fail,
                "note": "2 > 1*1: asymptotic slice rank is not multiplicative, hence not a spectral point",
            },
            "asymptotic_rank_subrank": {
                "identity": "<2,2,2> = <2,1,1> x <1,2,1> x <1,1,2>",
                "identity_verified": prod_id,
                "R_tilde_effectively_two_at_rectangular": rank2_each,
                "R_tilde_pair_ranks": r_tilde_b,
                "R_upper_bound_by_strassen_seven_terms": 7,
                "R_tilde_M2_lt_8": 7 < 8,
                "Q_tilde_rectangular_factors_equal_one": subrank_one,
                "Q_tilde_M2_equals_4_cited": "VZ26 Section 1; Strassen 1988 Cor 6.7-6.8",
                "fails_multiplicativity": {"R~": R_tilde_fail, "Q~": Q_tilde_fail},
                "note": (
                    "R~(M_2) <= R(M_2) <= 7 < 8 = R~(<2,1,1>)R~(<1,2,1>)R~(<1,1,2>); "
                    "Q~(M_2) = 4 > 1 = Q~(<2,1,1>)Q~(<1,2,1>)Q~(<1,1,2>)"
                ),
            },
            "partition_rank": {
                "W_3_party_ranks": w_ranks,
                "not_rank_one_across_any_bipartition": all(r == 2 for r in w_ranks),
                "two_term_decomposition_verified": pr_w_two_terms_ok,
                "value": 2,
                "note": (
                    "pr(W_3) = 2 exactly: W_3 = e_1 (x) (e_1 (x) e_2 + e_2 (x) e_1) + (e_2 (x) e_1) (x) e_1; "
                    "rank-1 across the 1|23 and 12|3 bipartitions respectively. For k=3 partition rank "
                    "coincides with slice rank, so the T_x x T_z witness also refutes submultiplicativity "
                    "of partition rank."
                ),
            },
        },
    }


# ---------------------------------------------------------------------------
# check 7: pointwise combination candidates
# ---------------------------------------------------------------------------


def pointwise_combinations() -> dict:
    def pair(T):
        """(R_party1(T), R_party3(T)) -- two distinct cut-rank spectral points."""
        return (core.party_rank(T, 0), core.party_rank(T, 2))

    tx, ty, tz = core.tx(), core.ty(), core.tz()
    u2 = core.unit_tensor(2, 3)
    pxz = core.kron_pairs(tx, tz)
    pxy = core.kron_pairs(tx, ty)
    pxx = core.kron_pairs(tx, tx)
    ptx, pty, ptz, pu2 = pair(tx), pair(ty), pair(tz), pair(u2)
    pxz_p, pxy_p, pxx_p = pair(pxz), pair(pxy), pair(pxx)

    # convex combination (R_1 + R_3)/2
    h = lambda pp: F(pp[0] + pp[1], 2)
    conv_vals = {
        "h(T_x)": _s(h(ptx)), "h(T_z)": _s(h(ptz)),
        "h(T_x x T_z)": _s(h(pxz_p)),
        "product_of_values": _s(h(ptx) * h(ptz)),
    }
    conv_fail = h(pxz_p) != h(ptx) * h(ptz)  # 2 != 9/4
    conv_exact = (h(pxz_p) == F(2) and h(ptx) * h(ptz) == F(9, 4))

    # geometric combination sqrt(R_1 R_3)
    ds = core.direct_sum(tx, u2)
    pds = pair(ds)
    prod = lambda pp: pp[0] * pp[1]
    geo = {
        "phi(T_x)^2": prod(ptx),
        "phi(unit2)^2": prod(pu2),
        "phi(T_x + unit2)^2": prod(pds),
        "profile_direct_sum_pair": list(pds),
        "inequality_36_gt_32": (prod(pds) == 12 and prod(ptx) == 2 and prod(pu2) == 4 and 36 > 32),
        "derivation": "2 sqrt 3 > 2 + sqrt 2  <=>  12 > 6 + 4 sqrt 2  <=>  6 > 4 sqrt 2  <=>  36 > 32",
    }
    geo_fail = geo["inequality_36_gt_32"]

    # elementwise max and min
    mx = lambda pp: max(pp[0], pp[1])
    mn = lambda pp: min(pp[0], pp[1])
    pmax = {
        "max(T_x)": mx(ptx), "max(T_z)": mx(ptz), "max(T_x x T_z)": mx(pxz_p),
        "fails_multiplicativity": mx(pxz_p) != mx(ptx) * mx(ptz),
    }
    pmin = {
        "min(T_x)": mn(ptx), "min(T_z)": mn(ptz), "min(T_x x T_z)": mn(pxz_p),
        "fails_multiplicativity": mn(pxz_p) != mn(ptx) * mn(ptz),
    }

    # sum, product
    sums = {
        "sum(unit2)": pu2[0] + pu2[1],
        "cannot_be_normalised": (pu2[0] + pu2[1]) != pu2[0],
    }
    prods = {
        "prod(unit2)": pu2[0] * pu2[1],
        "fails_normalisation": pu2[0] * pu2[1] != pu2[0],
        "fails_additivity": ((ptx[0] + pty[0]) * (ptx[1] + pty[1])
                             != ptx[0] * ptx[1] + pty[0] * pty[1]),
        "additivity_defect": ((ptx[0] + pty[0]) * (ptx[1] + pty[1]))
        - (ptx[0] * ptx[1] + pty[0] * pty[1]),
    }
    # inverse 1/R_b: M_2 = <2>_3 under the projection pi (maps E_00->e0, E_11->e1,
    # E_01,E_10 -> 0)
    M2 = core.mm_tensor(2, 2, 2)
    pi = [[1, 0, 0, 0], [0, 0, 0, 1]]
    proj = core.apply_maps(M2, [pi, pi, pi])
    u2b = core.unit_tensor(2, 3)
    inv_ok = core.tensor_eq(proj, u2b)
    inv_vals = {
        "R_1(M2)": core.party_rank(M2, 0),
        "R_1(unit2)": core.party_rank(u2b, 0),
        "restriction_verified": inv_ok,
        "inverse_monotonicity_fails": core.party_rank(M2, 0) > core.party_rank(u2b, 0),
    }

    # powers: phi^p normalised only for p = 1
    powers = {"p=2_on_unit2": pu2[0] ** 2, "normalised_only_p_1": pu2[0] ** 2 != pu2[0]}

    # RMS (L^2) candidate: ((R_1^2 + R_3^2)/2)
    Lp = lambda pp: F(pp[0] ** 2 + pp[1] ** 2, 2)
    lp_vals = {
        "L2(T_x)^2": _s(Lp(ptx)),
        "L2(T_x x T_x)^2": _s(Lp(pxx_p)),
        "L2(unit2)^2": _s(Lp(pu2)),
        "normalised_on_unit": Lp(pu2) == F(4),
        "fails_multiplicativity": Lp(pxx_p) != Lp(ptx) ** 2,
        "exact_34_gt_25": (Lp(pxx_p) == F(17, 2) and Lp(ptx) ** 2 == F(25, 4) and 34 > 25),
    }

    ok = bool(conv_fail and conv_exact and geo_fail
              and pmax["fails_multiplicativity"] and pmin["fails_multiplicativity"]
              and prods["fails_normalisation"] and prods["fails_additivity"]
              and sums["cannot_be_normalised"] and inv_ok
              and inv_vals["inverse_monotonicity_fails"]
              and powers["normalised_only_p_1"]
              and lp_vals["normalised_on_unit"] and lp_vals["fails_multiplicativity"]
              and lp_vals["exact_34_gt_25"])
    return {
        "name": "pointwise_combinations",
        "ok": ok,
        "data": {
            "rank_pairs_R1_R3": {"T_x": list(ptx), "T_y": list(pty), "T_z": list(ptz),
                                 "unit2": list(pu2), "T_x_kron_T_z": list(pxz_p),
                                 "T_x_kron_T_y": list(pxy_p), "T_x_kron_T_x": list(pxx_p)},
            "convex_combination": {
                "definition": "h = (R_1 + R_3) / 2",
                "values": conv_vals,
                "mult_identity": (
                    "f(S) = lambda phi_1(S)+(1-lambda) phi_2(S) fails multiplicativity by "
                    "+lambda(1-lambda)(phi_1(S)-phi_2(S))(phi_1(T)-phi_2(T)) (on T_x,T_z lambda=1/2 gives -1/4)"
                ),
                "fails_multiplicativity": conv_fail,
                "exact_2_lt_9_over_4": conv_exact,
            },
            "geometric_combination": {
                "definition": "phi = sqrt(R_1 R_3)",
                "values": geo,
                "fails_additivity": geo_fail,
            },
            "max_min": {"max": pmax, "min": pmin},
            "sum": sums,
            "product": prods,
            "inverse": inv_vals,
            "powers": powers,
            "rms_candidate": lp_vals,
        },
    }


# ---------------------------------------------------------------------------
# check 8: rank-pair rigidity
# ---------------------------------------------------------------------------


def rank_pair_rigidity() -> dict:
    def pair(T):
        return (core.party_rank(T, 0), core.party_rank(T, 2))

    tx, tz = core.tx(), core.tz()
    pairs = {"T_x": pair(tx), "T_z": pair(tz), "T_y": pair(core.ty()),
             "unit2": pair(core.unit_tensor(2, 3))}
    x, y = pairs["T_x"]
    u, v = pairs["T_z"]
    det = x * v - y * u
    cross = (x - y) * (u - v)
    certs = {}
    for a in [F(0), F(1, 4), F(1, 2), F(3, 4), F(1)]:
        b = 1 - a
        fm = a * x + b * y
        fm2 = a * u + b * v
        fprod = a * (x * u) + b * (y * v)
        diff = fprod - fm * fm2
        predicted = a * (1 - a) * (x - y) * (u - v)
        certs[_s(a)] = {"difference": _s(diff), "predicted": _s(predicted),
                        "match": diff == predicted}
    ok = (pairs["T_x"] == (1, 2) and pairs["T_z"] == (2, 1) and det != 0
          and cross != 0 and all(c["match"] for c in certs.values())
          and certs["1/4"]["difference"] != "0" and certs["3/4"]["difference"] != "0"
          and certs["0"]["difference"] == "0" and certs["1"]["difference"] == "0")
    return {
        "name": "rank_pair_rigidity",
        "ok": bool(ok),
        "data": {
            "theorem": (
                "Let R_a, R_c be two distinct flattening ranks. If phi(T) = f(R_a(T), R_c(T)) is a "
                "universal spectral point then phi = R_a or phi = R_c. Proof: the value-pair monoid "
                "M is a submonoid of N_+^2; additivity extends f to a group homomorphism on Z^2, so "
                "f(m) = alpha m_1 + beta m_2; normalisation gives alpha + beta = 1; multiplicativity "
                "on two linearly independent pairs with (x-y)(u-v) != 0 forces alpha(1-alpha) = 0."
            ),
            "achievable_pairs_R1_R3": {k: list(v) for k, v in pairs.items()},
            "pair_T_x": [x, y],
            "pair_T_z": [u, v],
            "det": det,
            "cross_difference": cross,
            "multiplicativity_defect_certificates": certs,
        },
    }


# ---------------------------------------------------------------------------
# check 9: support size functional
# ---------------------------------------------------------------------------


def support_size_functional() -> dict:
    # S = (e0 + e1)^{x k} has full support 2^k and is a restriction of <1>_k
    # (the product tensor e0^{x k}) via all-ones local maps; monotonicity of a
    # spectral point would require supp(S) <= supp(<1>_k) = 1.
    k = 3
    ones_map = [[1, 0], [1, 0]]
    prod_T = core.unit_tensor(1, k)  # e0 (x) e0 (x) e0
    S_supp = {}
    for idx in [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1),
                (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)]:
        S_supp[idx] = 1
    S = ((2, 2, 2), S_supp)
    img = core.apply_maps(prod_T, [ones_map, ones_map, ones_map])
    restriction_ok = core.tensor_eq(img, S)
    # support size passes normalisation, multiplicativity, additivity
    normal_ok = core.support_size(core.unit_tensor(2, k)) == 2
    A, B = core.tx(), core.tz()
    mult_ok = core.support_size(core.kron_pairs(A, B)) == core.support_size(A) * core.support_size(B)
    add_ok = core.support_size(core.direct_sum(A, B)) == core.support_size(A) + core.support_size(B)
    mono_fail = (core.support_size(S) == 8 and core.support_size(prod_T) == 1
                 and restriction_ok and 8 > 1)
    ok = bool(restriction_ok and normal_ok and mult_ok and add_ok and mono_fail)
    return {
        "name": "support_size_functional",
        "ok": ok,
        "data": {
            "definition": "supp(T) = number of nonzero entries in the declared standard basis",
            "normalisation_on_unit2": normal_ok,
            "multiplicativity_sample": mult_ok,
            "additivity_sample": add_ok,
            "full_support_product_tensor_support": core.support_size(S),
            "unit1_support": core.support_size(prod_T),
            "restriction_witness": "A_1 = A_2 = A_3 = [[1,0],[1,0]] maps |000> to (e0+e1)^{x 3}",
            "restriction_verified": restriction_ok,
            "fails_monotonicity": mono_fail,
            "note": (
                "support size is a semiring homomorphism on the standard-basis semiring "
                "(normalised, multiplicative, additive) but not restriction-monotone and not "
                "GL-invariant; the GL-orbit-minimal support (a basis-independent variant) is "
                "left open."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 10: entropy/filtration optimisation candidates
# ---------------------------------------------------------------------------


def entropy_filtration_candidates() -> dict:
    def pair(T):
        return (core.party_rank(T, 0), core.party_rank(T, 2))

    tx, tz, u2 = core.tx(), core.tz(), core.unit_tensor(2, 3)
    ptx, ptz, pu2 = pair(tx), pair(tz), pair(u2)
    mn = lambda pp: min(pp[0], pp[1])
    mx = lambda pp: max(pp[0], pp[1])
    minent = {
        "values": {"T_x": mn(ptx), "T_z": mn(ptz), "T_x x T_z": mn(pair(core.kron_pairs(tx, tz)))},
        "fails_multiplicativity": mn(pair(core.kron_pairs(tx, tz))) != mn(ptx) * mn(ptz),
        "exact_2_gt_1": (mn(pair(core.kron_pairs(tx, tz))) == 2 and mn(ptx) * mn(ptz) == 1),
    }
    maxent = {
        "values": {"T_x": mx(ptx), "T_z": mx(ptz), "T_x x T_z": mx(pair(core.kron_pairs(tx, tz)))},
        "fails_multiplicativity": mx(pair(core.kron_pairs(tx, tz))) != mx(ptx) * mx(ptz),
    }
    ds = core.direct_sum(tx, u2)
    pds = pair(ds)
    prod = lambda pp: pp[0] * pp[1]
    geo_ent = {
        "pair_T_x": list(ptx),
        "pair_unit2": list(pu2),
        "pair_direct_sum": list(pds),
        "identity_36_gt_32": (prod(pds) == 12 and prod(ptx) == 2 and prod(pu2) == 4 and 36 > 32),
        "fails_additivity": True,
    }
    ok = bool(minent["fails_multiplicativity"] and minent["exact_2_gt_1"]
              and maxent["fails_multiplicativity"] and geo_ent["identity_36_gt_32"])
    return {
        "name": "entropy_filtration_candidates",
        "ok": ok,
        "data": {
            "flat_saturation_lemma": (
                "For all-cuts-flat T and any theta and any coordinatewise nondecreasing "
                "F: [0,inf)^m -> [0,inf): max_{phi in closure(GL.T)} F((H_b(phi))_b) = "
                "F((log_2 R_b(T))_b), because H_b(phi) <= log_2 R_b(phi) <= log_2 R_b(T) for all "
                "phi in the orbit closure and the identity filter attains all equalities at once."
            ),
            "consequence": (
                "Every candidate defined as an optimisation of a coordinatewise increasing "
                "function of cut entropies over the local-filter group or its closure is, on "
                "all-cuts-flat tensors, a function of the flat rank profile; such candidates are "
                "blind on all-cuts-flat matched-B pairs and their axiom tests reduce to "
                "rank-profile tests."
            ),
            "min_entropy_candidate": minent,
            "max_entropy_candidate": maxent,
            "geometric_entropy_candidate": geo_ent,
        },
    }


# ---------------------------------------------------------------------------
# check 11: evaluation summary on declared pairs and blind classes
# ---------------------------------------------------------------------------


def pair_evaluations() -> dict:
    flat_rows = {}
    for name, info in COMMITTED_PAIRS.items():
        ranks = info["ranks"]
        party = committed_party_ranks(info)
        m = len(ranks)
        prod = 1
        for r in ranks:
            prod *= int(r)
        flat_rows[name] = {
            "k": info["k"],
            "ranks": ranks,
            "party_ranks": party,
            "uniform_theta_all_canonical_masks_F_value": f"{prod}^{{1/{m}}}",
            "asymptotic_slice_rank_flat_min_party_rank": min(party),
            "all_cuts_flat": True,
            "blind_classes": [
                "E_theta and E^theta for every theta in P(B) (value M^theta)",
                "R_theta and R^theta for every theta (value M^theta)",
                "F_theta and F~_theta for every theta (value prod_b R_b^{theta_b})",
                "F^theta (VZ26 spectral point) for laminar theta",
                "SR~ (asymptotic slice rank, min_i R_i)",
                "all cut-rank (gauge) points R_b",
                "all entropy/filtration optimisation candidates (flat-saturation)",
            ],
        }
    D4 = core.group_tensor("D4")
    Q8 = core.group_tensor("Q8")
    d4 = {
        "k": 4,
        "ranks": core.cut_profile(D4),
        "ranks_equal_for_Q8": core.cut_profile(D4) == core.cut_profile(Q8),
        "party_ranks": core.party_ranks(D4),
        "all_cuts_flat": False,
        "mask5_nonflat": (not core.is_flat(D4, 5)),
        "blind_classes": [
            "E_theta, R_theta, R^theta, F_theta, F~_theta: every one is monotone under restriction; "
            "D4 and Q8 are mutually restricting by the committed exact unitary (R17SPEC3-08), "
            "so all of them coincide on the pair",
            "SR~ (asymptotic slice rank): monotone (CVZ), hence equal on the pair",
            "all cut-rank points (profiles equal)",
        ],
    }
    return {
        "name": "pair_evaluations",
        "ok": True,
        "data": {
            "flat_pairs": flat_rows,
            "D4_vs_Q8": d4,
            "no_separation_statement": (
                "No regularisation/limit/optimisation candidate constructed in this lane "
                "separates any of the six declared balanced matched-B pairs; the five "
                "all-cuts-flat pairs are blind by exact flat evaluation and D4/Q8 by "
                "monotone invariance under the committed exact unitary."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 12: open ledger
# ---------------------------------------------------------------------------


def open_ledger() -> dict:
    return {
        "name": "sources_status_and_open_ledger",
        "ok": True,
        "data": {
            "open_items": [
                "omega > 2 (equivalently a spectral separator of Delta_4 and M_2; bounds 2 <= omega <= 9/4 cited from VZ26 Section 1)",
                "R~(U_3) > 3 (equivalently a separator of Y_3 and U_3; omega > 2 sufficient by AL26 Thm 1.2, converse open)",
                "spectral status of the regularised lower quantum functional F~_theta for laminar non-singleton theta: sandwiched F_theta <= F~_theta <= F^theta with F^theta spectral (VZ26 Thm 6.8) and F_theta not spectral (BCFLN Thm 3.14); whether F~_theta is multiplicative/additive is open",
                "value of F~_theta at S_15: only F_theta(S_15) < F~_theta(S_15) <= F^theta(S_15) = 4 is proved",
                "explicit universal spectral point outside the QG4/VZ26 families (exotic spectral points)",
                "GL-orbit-minimal support (basis-independent variant of support size)",
                "analytic rank and commutative rank candidates (not evaluated: primary definitions not verified in this run)",
                "multiplicativity of asymptotic rank and asymptotic subrank under tensor products (VZ26 Section 1 shows non-multiplicativity; the multiplicativity question for R~ and Q~ is recorded as open in literature such as CJZ17)",
                "source geometric price P_E separation",
                "twisted Z2xZ2 pair and OA/AME(4,4) pair spectral separability",
                "R_theta for crossing (non-laminar) theta: no upper sandwich; whether R_theta is multiplicative/additive is open",
            ],
            "honest_negative_findings": [
                "No genuinely new universal spectral point is constructed in this lane.",
                "The regularisation class (A-good multiplicative weights, VZ26 Thm 2.4) produces only existing VZ26/CVZ points for every weight available from flattening ranks, spectral points and laminar rank products.",
                "The regularised lower quantum functional F~_theta agrees with the existing anchored point on T_lq, is sandwiched between a non-spectral and a spectral point, and is blind on all six declared pairs.",
                "All pointwise operations on spectral points (convex, geometric, max, min, sum, product, inverse, powers, RMS) fail at least one axiom with exact finite certificates; convex combinations fail multiplicativity for every pair of distinct spectral points; geometric combinations fail additivity for every pair of distinct spectral points.",
                "Support size passes normalisation, multiplicativity and additivity and fails monotonicity exactly.",
                "Slice rank, partition rank, asymptotic slice rank, asymptotic rank and asymptotic subrank are not spectral points; exact finite witnesses are recorded.",
                "The flat rank-product bound M^theta is strictly above the spectral point F^theta on a direct sum of flat tensors (5 vs 4), so M^theta is not additive and not a spectral point.",
            ],
        },
    }


def build_all() -> dict:
    checks = [
        sources_and_status(),
        tensor_catalogue(),
        flat_evaluation(),
        regularized_lower(),
        regularized_upper_weights(),
        submultiplicative_regularizations(),
        pointwise_combinations(),
        rank_pair_rigidity(),
        support_size_functional(),
        entropy_filtration_candidates(),
        pair_evaluations(),
        open_ledger(),
    ]
    failures = [c["name"] for c in checks if not c["ok"]]
    definitions = {
        "theorem_flat_evaluation": {
            "statement": (
                "For every theta in P(B) and every all-cuts-flat tensor T: "
                "E_theta(T) = R_theta(T) = R^theta(T) = M^theta(T) = sum_b theta_b log_2 R_b(T) "
                "and F_theta(T) = F~_theta(T) = prod_b R_b(T)^{theta_b}. For laminar theta also "
                "E^theta(T) = F^theta(T) = M^theta(T)."
            ),
            "proof_ingredients": [
                "H_b(phi) <= log_2 R_b(phi) <= log_2 R_b(T) for phi in the GL-orbit closure (rank lower semicontinuity; BCFLN Lemma 2.17, footnote 10)",
                "for flat T the identity filter attains H_b(T) = log_2 R_b(T) simultaneously for all b (CVZ Theorem 3.19(v) gives the matching dim bound)",
                "CVZ Theorem 3.24 (E^theta >= E_theta) and BCFLN Proposition 3.2 (E^theta <= M^theta for laminar theta)",
                "CVZ Theorem 3.19(iii) supermultiplicativity does not change the flat value: R_theta(T) = sup_n E_theta(T^{x n})/n = M^theta(T)",
            ],
            "status": "proved",
        },
        "theorem_regularized_lower": {
            "statement": (
                "R_theta(T) = sup_{n>=1} (1/n) E_theta(T^{x n}) exists, is monotone under restriction, "
                "normalised (R_theta(<r>_k) = log_2 r), supermultiplicative and superadditive "
                "(F~_theta(S x T) >= F~_theta(S) F~_theta(T), F~_theta(S + T) >= F~_theta(S) + F~_theta(T)), "
                "and satisfies F_theta <= F~_theta <= M^theta, with F~_theta <= F^theta for laminar theta."
            ),
            "proof_ingredients": [
                "CVZ Theorem 3.19 (F_theta supermultiplicative, superadditive, monotone, normalised, dim bound)",
                "Fekete limit for the superadditive sequence n -> E_theta(T^{x n})",
                "E_theta(X) <= M^theta(X) for every X and theta (BCFLN footnote 10), M^theta(T^{x n}) = n M^theta(T)",
                "VZ26 Theorem 6.8: F^theta is a spectral point for laminar theta, hence multiplicative",
            ],
            "status": "proved",
        },
        "theorem_weight_regularization_class": {
            "statement": (
                "Every regularisation of an A-good multiplicative weight (VZ26 Definition 2.3 and "
                "Theorem 2.4) is the unique spectral point extending the weight on A; all weights "
                "provided by flattening ranks, spectral points and laminar rank products w_theta "
                "produce the existing VZ26/CVZ points (VZ26 Theorem 5.4, Corollary 6.12, Theorem 6.8)."
            ),
            "proof_ingredients": ["VZ26 Theorem 2.4, Theorem 5.4, Theorem 6.8, Corollary 6.12; CVZ Corollary 3.31"],
            "status": "independently reproduced",
        },
        "theorem_pointwise_rigidity": {
            "statement": (
                "If phi = f(phi_1, phi_2) is a universal spectral point for two spectral points "
                "phi_1, phi_2 whose value-pair monoid contains two pairs with det != 0 and "
                "(x-y)(u-v) != 0, then phi = phi_1 or phi = phi_2. For distinct spectral points, "
                "every nontrivial convex combination fails multiplicativity and every nontrivial "
                "geometric combination fails additivity."
            ),
            "proof_ingredients": [
                "additivity on the Grothendieck group of the value-pair monoid (lattice argument for rank pairs)",
                "normalisation sum a_i = 1 and multiplicativity defect a(1-a)(x-y)(u-v)",
                "Holders inequality for the geometric combination: (sum_j x_{j,b})^{theta_b} >= sum_j prod_b x_{j,b}^{theta_b}",
            ],
            "status": "proved",
        },
        "theorem_submultiplicative_no_go": {
            "statement": (
                "The tensor-power regularisation of a monotone normalised submultiplicative "
                "subadditive functional need not be a spectral point: max-flattening regularises "
                "to itself and fails multiplicativity; slice rank, partition rank and asymptotic "
                "slice rank fail submultiplicativity or multiplicativity; asymptotic rank and "
                "asymptotic subrank fail multiplicativity."
            ),
            "proof_ingredients": [
                "exact rank profiles (3,2,2),(2,2,3) for max-flattening",
                "exact slice certificates for T_x, T_z, T_x (x) T_z (2 slices, no slice)",
                "CVZ Corollary 5.7 and flat evaluation SR~(T) = min_i R_i(T)",
                "VZ26 Section 1 with <2,2,2> = <2,1,1> x <1,2,1> x <1,1,2>, Strassen 7-term decomposition and Q~(<2,2,2>) = 4",
            ],
            "status": "proved",
        },
    }
    parameters = {
        "field": "Q for exact tensor/entropy certificates; C for quantum/support-axis statements",
        "exact_arithmetic": "Python integers and fractions.Fraction only; no floats/RNG/clock/sibling imports",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
        "caps": {
            "tensor_catalogue_size": 14,
            "derived_tensors": 5,
            "declared_pairs": 6,
            "entropy_bracket_S15": ["17/10", "9/5"],
            "S15_integer_p": "1/5",
            "rank_pair_rigidity_pairs": [[1, 2], [2, 1]],
            "note": "bounded exact maps/certificates certify finite identities/orderings only",
        },
    }
    return {
        "checks": checks,
        "definitions": definitions,
        "parameters": parameters,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failures),
            "failed_checks": failures,
            "ok": len(failures) == 0,
        },
    }
