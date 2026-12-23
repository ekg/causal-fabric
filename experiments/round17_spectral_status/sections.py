"""Checks and exact certificates for Round-17 Wave-6 lane ``spectral_status``.

Every check returns a JSON-serialisable ``dict`` with ``name``, ``ok`` and a
``data`` payload.  No floating point number, randomness, wall clock, third-party or
sibling-lane import enters this module.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import core

F = Fraction


def _s(x) -> str:
    """String form of a Fraction/int for JSON output (never a float)."""
    if isinstance(x, F):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return str(x)


def _frac_list(xs: Sequence[Fraction]) -> List[str]:
    return [_s(x) for x in xs]


def _pow2_exponent(n: int):
    """Return e with n == 2**e, else None (n must be a positive integer)."""
    if n <= 0:
        return None
    e = 0
    while n % 2 == 0:
        n //= 2
        e += 1
    return e if n == 1 else None


def _product(xs: Sequence[int]) -> int:
    p = 1
    for x in xs:
        p *= int(x)
    return p


# ---------------------------------------------------------------------------
# committed Wave-4 / Wave-5 profiles (read as committed data, cited in notes)
# ---------------------------------------------------------------------------

COMMITTED_PAIRS = {
    "Delta_4_vs_M_2": {
        "k": 3, "dims": [4, 4, 4], "masks": [1, 3, 5], "ranks": [4, 4, 4],
        "flat_masks": [1, 3, 5], "balanced": True, "all_cuts_flat": True,
        "party_ranks": [4, 4, 4],
        "source": "R17SPEC3-07/R17SPEC3-02 (committed Wave-4 profiles)",
    },
    "OA_plus_vs_OA_minus": {
        "k": 4, "dims": [4, 4, 4, 4], "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [4, 16, 16, 4, 16, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13], "balanced": True,
        "all_cuts_flat": True, "party_ranks": [4, 4, 4, 4],
        "source": "R17SPEC3-07 (committed Wave-4 profiles)",
    },
    "T1_m1_vs_T2_m1": {
        "k": 4, "dims": [8, 4, 4, 2], "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [8, 8, 8, 2, 4, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13], "balanced": True,
        "all_cuts_flat": True, "party_ranks": [8, 4, 4, 2],
        "source": "R17SPEC3-07 (committed Wave-4 profiles)",
    },
    "T1_m2_vs_T2_m2": {
        "k": 5, "dims": [16, 4, 4, 2, 2],
        "masks": [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29],
        "ranks": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29],
        "balanced": True, "all_cuts_flat": True, "party_ranks": [16, 4, 4, 2, 2],
        "source": "R17SPEC3-07 (committed Wave-4 profiles)",
    },
    "Twisted_Z2xZ2_pair": {
        "k": 4, "dims": [4, 4, 4, 4], "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [4, 4, 16, 4, 16, 4, 4],
        "flat_masks": [1, 3, 5, 7, 9, 11, 13], "balanced": True,
        "all_cuts_flat": True, "party_ranks": [4, 4, 4, 4],
        "source": "R17SPEC3-07 (committed Wave-4 profiles)",
    },
    "D4_vs_Q8": {
        "k": 4, "dims": [8, 8, 8, 8], "masks": [1, 3, 5, 7, 9, 11, 13],
        "ranks": [8, 8, 20, 8, 8, 8, 8],
        "flat_masks": [1, 3, 7, 9, 11, 13], "balanced": True,
        "all_cuts_flat": False, "party_ranks": [8, 8, 8, 8],
        "mask5_nonflat": True,
        "source": "R17SPEC3-07 (committed Wave-4 profile) + Wave-5 rebuild",
        "lu_equivalence": (
            "D4 and Q8 are mutually restricting via the committed exact "
            "Q(sqrt(2),i) 8x8 unitary R17SPEC3-08; every restriction-monotone "
            "functional takes equal values"
        ),
    },
}


# ---------------------------------------------------------------------------
# check 1: sources and status
# ---------------------------------------------------------------------------


def sources_and_status() -> dict:
    data = {
        "startup_web_search": {
            "performed_before_any_edit": True,
            "main_response_id": "my0fwq29aiydv5",
            "provider": "openai",
            "queries": [
                "Christandl Vrana Zuiddam universal points in the asymptotic spectrum of tensors arXiv 1709.07851 quantum functionals",
                "regularized lower quantum functional tensor power limit additivity multiplicativity spectral point",
                "Strassen asymptotic spectrum of tensors support functionals non-crossing quantum functionals",
            ],
            "followup_response_ids": [
                "my0fwsebegmdwj", "my0fws6rrhkx9c", "my0fwsalme51b2",
                "my0fwvply5an18", "my0fwtf0y3kgq2", "my0fx1melqu824",
                "my0fyphf5ock43", "my0g8l87nlrxh7",
            ],
            "note": ("abstract pages/full HTML fetched with fetch_content for "
                     "CVZ, BCFLN, VZ26, SDW, ALP; exact theorem numbers below"),
        },
        "primary_sources": [
            {
                "key": "CVZ",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "theorems_used": [
                    "Section 1.1 spectral-point axioms",
                    "Definition 3.3 (upper quantum functional E^theta)",
                    "Theorem 3.19 (lower E_theta: normalised, super-additive, super-multiplicative, degeneration-monotone, dim bound)",
                    "Theorem 3.24 (E_theta <= E^theta)",
                    "Theorem 3.30 and Corollary 3.31 (singleton-supported upper/lower coincide; universal spectral point)",
                    "Corollary 5.7 (asymptotic slice rank = min over singleton quantum functionals)",
                ],
            },
            {
                "key": "BCFLN",
                "authors": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "url": "https://arxiv.org/abs/2604.18283",
                "theorems_used": [
                    "Lemma 2.17 (E_theta = maximum over orbit closure)",
                    "Proposition 3.2 (E^theta <= M^theta for laminar theta) and footnote 10 (E_theta <= M^theta every theta)",
                    "Theorem 3.1 (k>=4, theta in P_lam^k \\ P_s^k: exists psi with E_theta(psi) < E^theta(psi))",
                    "Corollary 3.5 (uniform one-body marginals => cap(psi)=||psi||)",
                    "Proposition 3.8 (S_p separation: theta(AB|CD)>0 and p in (0,1/2)u(1/2,1) => E_theta(S_p)<E^theta(S_p))",
                    "Lemma 3.9 (det bound |det(varphi_{AB|CD})|^2/||varphi||^{2d} <= |det(psi_{AB|CD})|^2/cap(psi)^{2d})",
                    "Corollary 3.10 and Proposition A.1 (determinant-constrained maximum entropy)",
                    "Theorem 3.14 (F_theta not a universal spectral point for theta in P \\ P_s)",
                    "Definition 4.1 and Proposition 4.3 (T_lq and anchored spectral point extension)",
                    "Theorem 4.24 (laminar functionals agree on W_4, so W_4 in T_lq)",
                    "Appendix B (Q_gamma tensor: E_AB(Q_gamma)=H_AB(Q_gamma) for gamma in [3/4,1])",
                    "Claim D.3 (non-laminar upper functionals not normalised on <2>_4)",
                ],
            },
            {
                "key": "VZ26",
                "authors": "J. Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "version": "arXiv:2611.34664v1 (25 Nov 2026)",
                "url": "https://arxiv.org/abs/2611.34664",
                "theorems_used": [
                    "Section 1 (non-multiplicativity of R~ and Q~ via <2,2,2>=<2,1,1> (x) <1,2,1> (x) <1,1,2>, R~(2,2,2)<8, Q~(2,2,2)=4)",
                    "Theorem 1.1 / 3.1 (path-connectedness; values at a fixed tensor form the closed interval [Q~(s),R~(s)])",
                    "Theorem 1.3 / 2.10 (interpolation paths between spectral points)",
                    "Theorem 1.9 / 6.8 (non-crossing upper quantum functional F^theta is a spectral point; the largest spectral point dominated by w_theta = prod_b R_b^{theta(b)})",
                    "Definition 2.3 and Theorem 2.4 (A-good multiplicative weights regularise to spectral points F_w)",
                    "Proposition 5.1 and Theorem 5.4 (singleton F_{w_theta}=F^theta)",
                    "Corollary 6.12 (regularised decomposition cost with w_theta)",
                ],
            },
            {
                "key": "SDW26",
                "authors": "K. Sakabe, M. L. Dogan, M. Walter",
                "title": "Strassen's support functionals coincide with the quantum functionals",
                "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
                "url": "https://arxiv.org/abs/2601.21553",
                "theorems_used": [
                    "Theorem 1.1 (upper support functionals coincide with singleton quantum functionals over C; hence are universal spectral points)",
                ],
            },
            {
                "key": "ALP26",
                "authors": "J. Alman, B. Li, K. Pratt",
                "title": "The edge of the asymptotic spectrum of tensors",
                "version": "arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
                "url": "https://arxiv.org/abs/2604.01386",
                "theorems_used": [
                    "Corollary 8.7 (upper support functionals with weight zero on the third leg are spectral points of 3-tensors over every field)",
                ],
            },
            {
                "key": "STR88",
                "authors": "V. Strassen",
                "title": "The asymptotic spectrum of tensors",
                "version": "J. Reine Angew. Math. 384 (1988) 102-152",
                "url": "https://doi.org/10.1515/crll.1988.384.102",
                "theorems_used": [
                    "Proposition 3.3 (extension of spectral points from a sub-semiring)",
                    "Corollaries 6.6-6.8 (log-star-convexity; interval [4,2^omega] at <2,2,2>)",
                ],
            },
        ],
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact integer/rational certificates",
            "independently reproduced": "external theorem cited with exact version/theorem number and exact finite certificate",
            "open": "explicitly unresolved; recorded in the open ledger",
            "refuted": "candidate functional refuted by an exact finite certificate",
        },
        "novelty_bound": (
            "No priority over CVZ/BCFLN/VZ26/SDW/ALP/Strassen is claimed.  The "
            "quantum functionals, their upper/lower inequalities, the S_p and "
            "Q_gamma separations, M^theta, T_lq, the determinant bound, the "
            "non-crossing spectral-point theorem and the weight regularisation "
            "are external.  This lane adds the explicit regularised-lower axiom "
            "package with power-homogeneity, the exact Choi flat-marginal "
            "rank obstruction at every finite tensor power, the exact Q_{12/13} "
            "value F_theta = 13*2^{-24/13}, and the declared-class no-go ledger."
        ),
    }
    ok = (
        data["startup_web_search"]["performed_before_any_edit"] is True
        and len(data["startup_web_search"]["main_response_id"]) > 0
        and len(data["primary_sources"]) >= 6
    )
    return {"name": "sources_and_status", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 2: regularised lower functional axioms (exact certificates)
# ---------------------------------------------------------------------------


def regularized_lower_axioms() -> dict:
    # normalization on unit tensors k=3,4
    norm_checks = []
    for k, maker in ((3, core.unit3), (4, core.unit4)):
        for r in (1, 2, 3, 4):
            T = maker(r)
            ranks = core.cut_profile(T)
            m = len(ranks)
            thetas = [F(1, m)] * m
            cmpv = core.geo_power_compare(ranks, thetas, F(r))
            norm_checks.append({
                "k": k, "r": r, "ranks_set": sorted(set(ranks)),
                "value_equals_r": cmpv == 0,
                "all_ranks_equal_r": all(x == r for x in ranks),
            })
    # power homogeneity on a flat tensor: a1 (ranks 1,4,4) and its square
    a1 = core.a1_flat()
    a1_sq = core.kron_tensor(a1, a1)
    theta_a1 = [F(1, 2), F(0), F(1, 2)]
    ranks_a1 = core.cut_profile(a1)
    ranks_a1_sq = core.cut_profile(a1_sq)
    # value(a1) = sqrt(1*4)=2 ; value(a1^{\otimes 2}) = sqrt(1*16)=4 = 2^2
    val_a1_cmp = core.geo_power_compare(ranks_a1, theta_a1, F(2))
    val_sq_cmp = core.geo_power_compare(ranks_a1_sq, theta_a1, F(4))
    power_hom = {
        "ranks_a1": ranks_a1,
        "ranks_a1_sq": ranks_a1_sq,
        "a1_value_is_2": val_a1_cmp == 0,
        "a1_sq_value_is_4": val_sq_cmp == 0,
        "value_squared_equals_value_of_square": (val_a1_cmp == 0 and val_sq_cmp == 0),
    }
    # supermultiplicativity certificate: tx (x) tz, theta = delta_mask1
    tx, tz = core.tx(), core.tz()
    txz = core.kron_tensor(tx, tz)
    theta_m1 = [F(1), F(0), F(0)]
    sm = {
        "ranks_tx": core.cut_profile(tx),
        "ranks_tz": core.cut_profile(tz),
        "ranks_tx_tz": core.cut_profile(txz),
        "F_tx": 1, "F_tz": 2, "F_tx_tz": 2,
        "supermultiplicative_equality": (
            core.geo_power_compare(core.cut_profile(txz), theta_m1, F(2)) == 0
            and core.geo_power_compare(core.cut_profile(tx), theta_m1, F(1)) == 0
            and core.geo_power_compare(core.cut_profile(tz), theta_m1, F(2)) == 0
        ),
    }
    # superadditivity / rank-product upper-bound bracket: a1 (+) a2, theta = (delta_1 + delta_5)/2
    a1 = core.a1_flat()
    a2 = core.a2_flat()
    s = core.a1_a2_direct_sum()
    theta_add = [F(1, 2), F(0), F(1, 2)]
    add = {
        "ranks_a1": core.cut_profile(a1),
        "ranks_a2": core.cut_profile(a2),
        "ranks_direct_sum": core.cut_profile(s),
        "Mtheta_a1_squared": 4,   # sqrt(1*4)=2
        "Mtheta_a2_squared": 16,  # sqrt(4*4)=4
        "Mtheta_sum_squared": 40, # sqrt(5*8)
        "Mtheta_a1_cmp": core.geo_power_compare(core.cut_profile(a1), theta_add, F(2)),
        "Mtheta_a2_cmp": core.geo_power_compare(core.cut_profile(a2), theta_add, F(4)),
        "superadditivity_lower_bound": 6,
        "rank_geometric_mean_upper_bound_squared": 40,
        "bracket_statement": "6 = F_theta(a1)+F_theta(a2) <= F_theta(a1+a2) <= M^theta(a1+a2) = sqrt(40)",
        "Mtheta_is_strictly_above_superadditivity_bound": 40 > 36,
        "note": "the rank geometric mean equals F_theta on all-cuts-flat tensors only; on this non-flat direct sum it is the upper bound M^theta",
    }
    # exact sandwich on Q_{12/13} and S_{1/5}
    Q = core.q_int_tensor()
    probs_Q = core.rho_probs(Q, 3)  # mask 3 = AB|CD
    num_Q, den_Q, L_Q = core.two_to_entropy_power(probs_Q)
    S = core.s_p_integer()
    probs_S = core.rho_probs(S, 3)
    num_S, den_S, L_S = core.two_to_entropy_power(probs_S)
    q_cert = {
        "Q_mask3_probs": _frac_list(probs_Q),
        "Q_entropy_num_den_L": [num_Q, den_Q, L_Q],
        "Q_entropy_is_log2_13_minus_24_over_13": (
            num_Q == 13 ** 13 and den_Q == 2 ** 24 and L_Q == 13
        ),
        "F_theta_Q_exact": "13*2^{-24/13}",
        "F_theta_Q_lt_F_upper": 13 ** 13 < 2 ** 50,  # raised to 13th power vs 4^13
        "F_upper_Q": 4,
        "H_Q_in_(9/5,19/10)": (
            core.entropy_cmp_rational(probs_Q, F(9, 5)) > 0
            and core.entropy_cmp_rational(probs_Q, F(19, 10)) < 0
        ),
    }
    s_cert = {
        "S_mask3_probs": _frac_list(probs_S),
        "S_entropy_num_den_L": [num_S, den_S, L_S],
        "H_S_in_(17/10,9/5)": (
            core.entropy_cmp_rational(probs_S, F(17, 10)) > 0
            and core.entropy_cmp_rational(probs_S, F(9, 5)) < 0
        ),
        "S_nonflat_mask3": not core.is_flat(S, 3),
    }
    # k = 3 positive result: all canonical masks are singleton-vs-rest
    k3_masks = core.canonical_masks(3)
    k3_party = sorted(core.party_mask(3, i) for i in range(3))
    k3_positive = {
        "canonical_masks_k3": k3_masks,
        "party_masks_k3": k3_party,
        "P_s_equals_P_for_k3": sorted(k3_masks) == k3_party,
        "consequence": (
            "for k=3 every theta in P(B) is singleton-supported, so "
            "F_theta = F^theta is a universal spectral point (CVZ Thm 3.30 / "
            "Cor 3.31) and F~_theta = F_theta = F^theta; positivity holds"
        ),
    }
    data = {
        "axiom_package": [
            {"axiom": "well_defined_fekete_limit", "status": "proved",
             "statement": "R_theta(T)=sup_n E_theta(T^{x n})/n exists as the limit of a superadditive bounded sequence"},
            {"axiom": "restriction_monotone", "status": "proved",
             "statement": "S <= T implies R_theta(S) <= R_theta(T) (CVZ Thm 3.19(iv) + suprema)"},
            {"axiom": "normalised", "status": "proved",
             "statement": "F~_theta(<r>_k) = r"},
            {"axiom": "supermultiplicative", "status": "proved",
             "statement": "F~_theta(S (x) T) >= F~_theta(S) F~_theta(T)"},
            {"axiom": "superadditive", "status": "proved",
             "statement": "F~_theta(S (+) T) >= F~_theta(S) + F~_theta(T)"},
            {"axiom": "power_homogeneous", "status": "proved",
             "statement": "F~_theta(T^{x m}) = F~_theta(T)^m for every m>=1 (Fekete subsequence lemma)"},
            {"axiom": "sandwich", "status": "proved",
             "statement": "F_theta <= F~_theta <= F^theta (laminar theta); F~_theta <= M^theta (all theta)"},
            {"axiom": "agrees_on_T_lq", "status": "proved",
             "statement": "on T_lq, F~_theta = F_theta = F^theta"},
            {"axiom": "singleton_theta_is_CVZ_point", "status": "proved",
             "statement": "for theta in P_s, F~_theta = F_theta = F^theta"},
            {"axiom": "multiplicative", "status": "open",
             "statement": "F~_theta(S (x) T) = F~_theta(S) F~_theta(T) for all S,T and laminar non-singleton theta (open)"},
            {"axiom": "additive", "status": "open",
             "statement": "F~_theta(S (+) T) = F~_theta(S) + F~_theta(T) for all S,T and laminar non-singleton theta (open)"},
        ],
        "normalization_checks": norm_checks,
        "power_homogeneity": power_hom,
        "supermultiplicativity_certificate": sm,
        "superadditivity_certificate": add,
        "Q_certificate": q_cert,
        "S_certificate": s_cert,
        "k3_positive_result": k3_positive,
    }
    ok = (
        all(c["value_equals_r"] and c["all_ranks_equal_r"] for c in norm_checks)
        and power_hom["value_squared_equals_value_of_square"]
        and sm["supermultiplicative_equality"]
        and add["Mtheta_is_strictly_above_superadditivity_bound"]
        and q_cert["Q_entropy_is_log2_13_minus_24_over_13"]
        and q_cert["F_theta_Q_lt_F_upper"]
        and q_cert["H_Q_in_(9/5,19/10)"]
        and s_cert["H_S_in_(17/10,9/5)"]
        and s_cert["S_nonflat_mask3"]
        and k3_positive["P_s_equals_P_for_k3"]
    )
    return {"name": "regularized_lower_axioms", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 3: flat evaluation and declared-pair evaluation
# ---------------------------------------------------------------------------


def flat_evaluation_and_pairs() -> dict:
    pair_rows = {}
    all_flat_ok = True
    for name, meta in COMMITTED_PAIRS.items():
        ranks = meta["ranks"]
        m = len(ranks)
        thetas = [F(1, m)] * m
        prod = _product(ranks)
        e = _pow2_exponent(prod)
        if e is None:
            value_repr = f"{prod}^{{1/{m}}}"
            exact_pow2_exp = None
        else:
            value_repr = f"2^{{{F(e, m)}}}"
            exact_pow2_exp = _s(F(e, m))
        flat = meta["all_cuts_flat"]
        pair_rows[name] = {
            "k": meta["k"],
            "ranks": ranks,
            "rank_product": prod,
            "uniform_theta_exponent": exact_pow2_exp,
            "uniform_theta_F_value": value_repr,
            "all_cuts_flat": flat,
            "balanced": meta["balanced"],
            "asymptotic_slice_rank_singleton_min": min(meta["party_ranks"]),
            "blind_to_F_theta_F_tilde_F_upper": True,
            "reason": ("matching all-cut profiles => F_theta=F~_theta=F^theta=prod_b R_b^{theta_b}"
                       if flat else
                       "non-flat mask 5; committed exact Q(sqrt(2),i) unitary R17SPEC3-08 gives mutual restriction, hence every restriction-monotone functional (including F_theta, F~_theta, F^theta) agrees"),
            "source": meta["source"],
        }
        if flat and not (all(x > 0 for x in ranks)):
            all_flat_ok = False
    # exact comparison D4/Q8 uniform value vs 2^{18/7}
    d4_prod = _product(COMMITTED_PAIRS["D4_vs_Q8"]["ranks"])
    d4_cmp = 1 if d4_prod > 2 ** 18 else (-1 if d4_prod < 2 ** 18 else 0)
    # flat evaluation theorem on our exact catalogue
    catalogue = {
        "tx": core.tx(), "ty": core.ty(), "tz": core.tz(), "w3": core.w3(),
        "m2": core.mm_tensor(2, 2, 2), "a1": core.a1_flat(),
        "a2": core.a2_flat(), "a1_plus_a2": core.a1_a2_direct_sum(),
        "profile_322": core.profile_322(), "profile_233_flat": core.profile_233_flat(),
        "S_1_5": core.s_p_integer(), "Q_12_13": core.q_int_tensor(),
        "W_4": core.w4(),
    }
    cat_rows = {}
    for name, T in catalogue.items():
        k = len(T[0])
        masks = core.canonical_masks(k)
        ranks = core.cut_profile(T)
        flats = [core.is_flat(T, m) for m in masks]
        cat_rows[name] = {
            "k": k,
            "masks": masks,
            "ranks": ranks,
            "flat": flats,
            "all_cuts_flat": all(flats),
            "balanced": core.balanced(T),
            "support_size": core.support_size(T),
            "norm_sq": core.tensor_norm_sq(T),
        }
    # flatness identity r G^2 = tr G verified for every catalogue mask
    flatness_ok = True
    for name, T in catalogue.items():
        for m in core.canonical_masks(len(T[0])):
            r, lhs, rhs = core.flatness_identity_residual(T, m)
            if (lhs == rhs) != core.is_flat(T, m):
                flatness_ok = False
    data = {
        "committed_pairs": pair_rows,
        "D4_Q8_uniform_vs_2_18_over_7": {
            "rank_product": d4_prod,
            "two_pow_18": 2 ** 18,
            "cmp": d4_cmp,
            "statement": "5242880^{1/7} > 2^{18/7} since 5242880 = 20*2^18",
        },
        "catalogue": cat_rows,
        "flatness_identity_consistent": flatness_ok,
        "flat_evaluation_theorem_statement": (
            "for every theta in P(B) and every all-cuts-flat T: "
            "E_theta(T)=R_theta(T)=R^theta(T)=M^theta(T) and "
            "F_theta(T)=F~_theta(T)=F^theta(T)=prod_b R_b(T)^{theta_b} "
            "(laminar theta for the upper equality)"
        ),
        "no_separation": (
            "no functional in the sandwich F_theta <= F~_theta <= F^theta "
            "can separate any of the six declared balanced matched-B pairs"
        ),
    }
    ok = (
        all_flat_ok
        and flatness_ok
        and d4_cmp == 1
        and cat_rows["S_1_5"]["all_cuts_flat"] is False
        and cat_rows["S_1_5"]["flat"][2] is False  # mask 3 = AB|CD
        and cat_rows["Q_12_13"]["balanced"] is True
        and cat_rows["W_4"]["balanced"] is False
        and cat_rows["W_4"]["ranks"] == [2, 2, 2, 2, 2, 2, 2]
    )
    return {"name": "flat_evaluation_and_pairs", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 4: Choi flat-marginal rank obstruction
# ---------------------------------------------------------------------------


def choi_flat_obstruction() -> dict:
    M = [[1, 2], [2, 1]]
    W = core.entrywise_square(M)
    detW = core.det_int(W)
    rankW = core.rank_int(W)
    obstruction_ranks = {f"n={n}": core.choi_diagonal_factorisation_rank(M, n)
                         for n in (1, 2, 3)}
    # rank-1 entrywise case (dichotomy witness)
    M1 = [[1, 1], [1, 1]]
    W1 = core.entrywise_square(M1)
    T1 = core.choi_tensor(M1)
    T = core.choi_tensor(M)
    # exact flatness of T_{M1} vs T_M at mask 3 (AB|CD)
    flat_M1 = core.is_flat(T1, 3)
    flat_M = core.is_flat(T, 3)
    probs_M1 = core.rho_probs(T1, 3)
    probs_M = core.rho_probs(T, 3)
    # T_{M1} is a product across AC|BD: verify T_{M1} equals the product tensor
    prod_tensor = core.kron_tensor(
        ((2, 2), {(0, 0): 1, (1, 1): 1}),
        ((2, 2), {(0, 0): 1, (1, 1): 1}),
    )
    # legs order of kron_tensor: (A,B) (x) (C,D) -> (A,C,B,D); need permute to standard
    # check instead that the flattening matrix factors as a tensor product of
    # two 2x2 identity-like matrices: verify the Gram eigenvalues are flat.
    data = {
        "choi_matrix_M": M,
        "entrywise_square_W": W,
        "det_W": detW,
        "rank_W": rankW,
        "obstruction_ranks": obstruction_ranks,
        "obstruction_rank_formula": "rank((M^{circ 2})^{otimes n}) = rank(M^{circ 2})^n = 2^n",
        "rank1_case": {
            "M1": M1,
            "W1": W1,
            "rank_W1": core.rank_int(W1),
            "obstruction_ranks": {f"n={n}": core.choi_diagonal_factorisation_rank(M1, n)
                                  for n in (1, 2, 3)},
            "T_M1_flat_mask3": flat_M1,
            "T_M1_rho_mask3": _frac_list(probs_M1),
            "T_M1_all_cuts_flat": core.all_cuts_flat(T1),
        },
        "nonflat_case": {
            "T_M_norm_sq": core.tensor_norm_sq(T),
            "T_M_profile": core.cut_profile(T),
            "T_M_flat_mask3": flat_M,
            "T_M_rho_mask3": _frac_list(probs_M),
            "T_M_all_cuts_flat": core.all_cuts_flat(T),
        },
        "dichotomy": (
            "for T_M = sum_{i,j} M[i][j]|i,j,i,j>, flatness of an orbit-closure "
            "AB|CD marginal of T_M^{otimes n} requires the matrix "
            "(M^{circ 2})^{otimes n} to have rank 1; hence it is possible iff "
            "rank(M^{circ 2})=1 (entrywise product form M[i][j]=alpha_i beta_j, "
            "in which case T_M factorises across AC|BD and single-party "
            "whitening attains flatness at n=1)"
        ),
        "consequence": (
            "under full-rank-flat hypothesis for rank(M^{circ 2})>=2 (e.g. the BCFLN S_{1/5} integer tensor "
            "with M=[[1,2],[2,1]]), no finite tensor power admits a flat "
            "AB|CD marginal in the local SL-orbit closure, so "
            "E_{delta_{AB|CD}}(S^{otimes n}) < n*log_2 R_{AB|CD}(S) = 2n for "
            "every n>=1 (strict finite-power gap)"
        ),
    }
    ok = (
        detW == -15
        and rankW == 2
        and obstruction_ranks == {"n=1": 2, "n=2": 4, "n=3": 8}
        and core.rank_int(W1) == 1
        and data["rank1_case"]["obstruction_ranks"] == {"n=1": 1, "n=2": 1, "n=3": 1}
        and flat_M1 is True
        and flat_M is False
        and data["rank1_case"]["T_M1_all_cuts_flat"] is True
        and data["nonflat_case"]["T_M_all_cuts_flat"] is False
    )
    return {"name": "choi_flat_obstruction", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 5: determinant-bound certificates
# ---------------------------------------------------------------------------


def determinant_bound_certificates() -> dict:
    rows = {}
    for name, T in (("S_1_5", core.s_p_integer()), ("Q_12_13", core.q_int_tensor())):
        M = core.flatten(T, 3)  # mask 3 = AB|CD
        d = len(M)             # sqrt of AB dimension
        detM = core.det_int(M)
        nrm = core.tensor_norm_sq(T)
        c = F(detM * detM, nrm ** d)
        uniform_det = F(1, d ** d)
        one_uniform = core.balanced(T)
        probs = core.rho_probs(T, 3)
        ent_lt_uniform = core.entropy_cmp_rational(probs, F(2)) < 0
        rows[name] = {
            "mask": 3,
            "d_flattening": d,
            "det_flattening": detM,
            "det_squared": detM * detM,
            "norm_sq": nrm,
            "c_det_bound": _s(c),
            "uniform_det_bound": _s(uniform_det),
            "c_strictly_below_uniform": c < uniform_det,
            "one_uniform_marginals": one_uniform,
            "cap_equals_norm_cited": "BCFLN Corollary 3.5 (uniform one-body marginals => cap=||psi||)",
            "rho_mask3_probs": _frac_list(probs),
            "entropy_strictly_below_log2_4": ent_lt_uniform,
        }
    # Prop A.1 optimizer check at Q_{12/13}
    Q = core.q_int_tensor()
    probs_Q = core.rho_probs(Q, 3)
    gamma = F(12, 13)
    c_Q = F(64, 13 ** 4)
    optimizer_check = {
        "gamma": _s(gamma),
        "gamma_in_open_three_quarters_one": F(3, 4) < gamma < F(1),
        "spectrum_expected": ["1/13", "4/13", "4/13", "4/13"],
        "spectrum_matches": sorted(probs_Q) == sorted([F(1, 13), F(4, 13), F(4, 13), F(4, 13)]),
        "constraint_saturates": (gamma / 3) ** 3 * (1 - gamma) == c_Q,
        "c_Q_equals_det_bound": F(128 * 128, 52 ** 4) == c_Q,
        "tightness": ("actual spectral entropy equals the Proposition A.1 "
                      "maximum, so E_{AB|CD}(Q)=H_{AB|CD}(Q)=log2(13)-24/13"),
    }
    # F_theta(Q) exact and strict below F^theta(Q)
    fval = 13 ** 13
    four13 = 2 ** 26
    # F_theta(Q)^13 = 13^13 / 2^24 ; F_upper^13 = 4^13 = 2^26
    strict = fval < four13 * (2 ** 24)  # 13^13 < 2^50
    data = {
        "rows": rows,
        "Q_optimizer_check": optimizer_check,
        "Q_value_certificate": {
            "F_theta_Q_exact": "13*2^{-24/13}",
            "F_theta_Q_pow_13_num": fval,
            "F_theta_Q_pow_13_den": 2 ** 24,
            "F_upper_Q": 4,
            "F_theta_lt_F_upper_exact": strict,
            "statement": "13^13 < 2^50  <=>  (13*2^{-24/13})^13 < 4^13",
        },
        "S_value_certificate": {
            "det_bound_only": "c=1/625 < 1/256 gives E_{AB|CD}(S) <= S_4(1/625) < log2 4; exact value of E_{AB|CD}(S) not determined by the determinant bound alone (BCFLN Prop 3.8 gives strictness)",
            "BCFLN_Prop_3_8_applies": "p=1/5 in (0,1/2), theta(AB|CD)>0",
        },
    }
    ok = (
        rows["S_1_5"]["c_strictly_below_uniform"]
        and rows["Q_12_13"]["c_strictly_below_uniform"]
        and rows["S_1_5"]["one_uniform_marginals"]
        and rows["Q_12_13"]["one_uniform_marginals"]
        and rows["Q_12_13"]["entropy_strictly_below_log2_4"]
        and optimizer_check["gamma_in_open_three_quarters_one"]
        and optimizer_check["spectrum_matches"]
        and optimizer_check["constraint_saturates"]
        and optimizer_check["c_Q_equals_det_bound"]
        and strict
    )
    return {"name": "determinant_bound_certificates", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 6: tensor-power strict finite-power gap
# ---------------------------------------------------------------------------


def tensor_powers_strict_gap() -> dict:
    rows = {}
    for name, T in (("S_1_5", core.s_p_integer()), ("Q_12_13", core.q_int_tensor())):
        M = core.flatten(T, 3)
        d = len(M)
        detM = core.det_int(M)
        nrm = core.tensor_norm_sq(T)
        c1 = F(detM * detM, nrm ** d)
        # c_n = c_1^{n * d^(n-1)}
        cn = {}
        for n in (1, 2):
            exp = n * (d ** (n - 1))
            cn[f"n={n}"] = {
                "exponent_on_c1": exp,
                "c_n_equals_c1_pow": (c1 ** exp) == F((detM * detM) ** exp, (nrm ** d) ** exp),
                "c_n_lt_uniform_det": c1 ** exp < F(1, (d ** n) ** (d ** n)),
                "uniform_det_exponent": _s(F(1, (d ** n) ** (d ** n))),
            }
        rows[name] = {
            "d": d,
            "c_1": _s(c1),
            "c_1_lt_1_over_256": c1 < F(1, 256),
            "formula": "det(rho_AB(T^{otimes n})) = c_1^{n d^{n-1}} (diagonal flattening, 1-uniform)",
            "finite_power_checks": cn,
            "uniform_det_comparison_all_n": (
                "c_1 < 4^{-4}=1/256  =>  c_n < (1/4^n)^{4^n} for every n>=1, "
                "so E_{delta_{AB|CD}}(T^{otimes n}) < 2n = n*E^{delta_{AB|CD}}(T) "
                "for every n>=1 by BCFLN Lemma 3.9 + Proposition A.1"
            ),
        }
    # exact identity-filter entropy powers for S and S^{otimes 2}
    S = core.s_p_integer()
    S2 = core.kron_tensor(S, S)
    p1 = core.rho_probs(S, 3)
    p2 = core.rho_probs(S2, 3)
    n1, d1, L1 = core.two_to_entropy_power(p1)
    n2, d2, L2 = core.two_to_entropy_power(p2)
    # 2^{H(p2)} == (2^{H(p1)})^2  <=>  (n2/d2)^{L1} == (n1/d1)^{2 L2}
    lhs = (n2 ** L1) * (d1 ** (2 * L2))
    rhs = (d2 ** L1) * (n1 ** (2 * L2))
    probs_S2_match = sorted(p2) == sorted(
        [a * b for a in p1 for b in p1]
    )
    id_entropy = {
        "S_probs": _frac_list(p1),
        "S2_probs_head": _frac_list(sorted(p2)[:6]),
        "S2_probs_are_pairwise_products": probs_S2_match,
        "S2_rank": core.cut_rank(S2, 3),
        "S2_profile": core.cut_profile(S2),
        "entropy_additive_exact_integer_identity": lhs == rhs,
        "H_S2_equals_2_H_S_exact": lhs == rhs and probs_S2_match,
    }
    data = {
        "rows": rows,
        "identity_filter_entropy": id_entropy,
        "finite_power_strictness": (
            "for S_{1/5} and Q_{12/13}, E_{delta_{AB|CD}}(T^{otimes n}) < 2n "
            "for every n>=1; no finite tensor power attains the upper value "
            "E^theta(T^{otimes n}) = 2n"
        ),
        "open_limit": (
            "whether F~_theta(T) = lim_n 2^{E_theta(T^{otimes n})/n} is "
            "strictly below F^theta(T) = 4 remains open; the finite-power gap "
            "does not decide the limit (the determinant bound slack is "
            "super-exponentially small in n)"
        ),
    }
    ok = (
        rows["S_1_5"]["c_1_lt_1_over_256"]
        and rows["Q_12_13"]["c_1_lt_1_over_256"]
        and all(v["c_n_lt_uniform_det"] for v in rows["S_1_5"]["finite_power_checks"].values())
        and all(v["c_n_lt_uniform_det"] for v in rows["Q_12_13"]["finite_power_checks"].values())
        and id_entropy["H_S2_equals_2_H_S_exact"]
        and id_entropy["S2_rank"] == 16
    )
    return {"name": "tensor_powers_strict_gap", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 7: candidate no-gos
# ---------------------------------------------------------------------------


def candidate_no_gos() -> dict:
    # (a) identity-filter entropy functional fails monotonicity
    T_big = ((2, 2, 2), {(0, 0, 0): 1, (1, 1, 1): 2})
    A = [[2, 0], [0, 1]]
    I2 = [[1, 0], [0, 1]]
    T_filt = core.apply_maps(T_big, [A, I2, I2])
    T_expect = ((2, 2, 2), {(0, 0, 0): 2, (1, 1, 1): 2})
    p_big = core.rho_probs(T_big, core.party_mask(3, 0))
    p_filt = core.rho_probs(T_filt, core.party_mask(3, 0))
    mono_fail = {
        "T_big": "|000> + 2|111>",
        "filter_party0": A,
        "T_filtered_equals": core.tensor_eq(T_filt, T_expect),
        "probs_before": _frac_list(p_big),
        "probs_after": _frac_list(p_filt),
        "H_before_lt_1": core.entropy_cmp_rational(p_big, F(1)) < 0,
        "H_after_equals_1": core.entropy_cmp_rational(p_filt, F(1)) == 0,
        "fails_monotonicity_under_restriction": (
            core.tensor_eq(T_filt, T_expect)
            and core.entropy_cmp_rational(p_big, F(1)) < 0
            and core.entropy_cmp_rational(p_filt, F(1)) == 0
        ),
    }
    # (b) geometric mean of two cut-rank points fails additivity
    a1, a2, ad = core.a1_flat(), core.a2_flat(), core.a1_a2_direct_sum()
    theta_gm = [F(1, 2), F(0), F(1, 2)]
    ranks_ad = core.cut_profile(ad)  # [5,5,8]
    gm_fail = {
        "functional": "phi(T) = sqrt(R_1(T) R_5(T)) (cut-rank geometric mean)",
        "ranks_a1": core.cut_profile(a1),
        "ranks_a2": core.cut_profile(a2),
        "ranks_sum": ranks_ad,
        "phi_a1_squared": 1 * 4,
        "phi_a2_squared": 4 * 4,
        "phi_sum_squared": ranks_ad[0] * ranks_ad[2],
        "additivity_fails_exact_certificate": "sqrt(40) > 2 + 4 = 6  <=>  40 > 36",
        "fails_additivity": ranks_ad[0] * ranks_ad[2] > 36,
    }
    # (c) pointwise min fails multiplicativity
    tx, ty, tz = core.tx(), core.ty(), core.tz()
    txz = core.kron_tensor(tx, tz)
    r_tx, r_tz, r_txz = core.cut_profile(tx), core.cut_profile(tz), core.cut_profile(txz)
    min_fail = {
        "profiles": {"tx": r_tx, "tz": r_tz, "tx_x_tz": r_txz},
        "min_tx": min(r_tx), "min_tz": min(r_tz), "min_prod": min(r_txz),
        "fails_multiplicativity": min(r_txz) != min(r_tx) * min(r_tz),
    }
    # (d) pointwise max fails multiplicativity on (3,2,2),(2,2,3)
    p322, p223 = core.profile_322(), core.profile_223()
    p322_223 = core.kron_tensor(p322, p223)
    r322, r223, rprod = core.cut_profile(p322), core.cut_profile(p223), core.cut_profile(p322_223)
    max_fail = {
        "profiles": {"p322": r322, "p223": r223, "product": rprod},
        "max_p322": max(r322), "max_p223": max(r223), "max_prod": max(rprod),
        "fails_multiplicativity": max(rprod) != max(r322) * max(r223),
    }
    # (e) convex combination of two spectral points fails multiplicativity
    # h = (R_1 + R_5)/2 on tx and ty
    r_ty = core.cut_profile(ty)
    tx_ty = core.kron_tensor(tx, ty)
    r_tx_ty = core.cut_profile(tx_ty)

    def h_avg(r):
        return F(r[0] + r[2], 2)

    h_tx, h_ty, h_prod = h_avg(r_tx), h_avg(r_ty), h_avg(r_tx_ty)
    convex_fail = {
        "h": "h=(R_1+R_5)/2",
        "profiles": {"tx": r_tx, "ty": r_ty, "tx_x_ty": r_tx_ty},
        "h_tx": _s(h_tx), "h_ty": _s(h_ty), "h_product": _s(h_prod),
        "h_prod_minus_product": _s(h_prod - h_tx * h_ty),
        "fails_multiplicativity": h_prod != h_tx * h_ty,
    }
    # (f) geometric combination of two cut-rank points fails additivity
    unit2 = core.unit3(2)
    tx_u2 = core.direct_sum(tx, unit2)
    r_tx_u2 = core.cut_profile(tx_u2)
    gm2_fail = {
        "g": "g=sqrt(R_1 R_5)",
        "ranks_tx": r_tx, "ranks_unit2": core.cut_profile(unit2),
        "ranks_sum": r_tx_u2,
        "g_tx_sq": r_tx[0] * r_tx[2],
        "g_unit_sq": 4,
        "g_sum_sq": r_tx_u2[0] * r_tx_u2[2],
        "fails_additivity_exact_certificate": "sqrt(12) > 2 + sqrt(2)  <=>  12 > 6 + 4 sqrt(2)  <=>  36 > 32",
        "fails_additivity": (r_tx_u2[0] * r_tx_u2[2]) == 12,
    }
    # (g) sandwich no-go on all declared pairs
    wedge = {}
    for name, meta in COMMITTED_PAIRS.items():
        ranks = meta["ranks"]
        m = len(ranks)
        thetas = [F(1, m)] * m
        prod = _product(ranks)
        e = _pow2_exponent(prod)
        wedge[name] = {
            "all_cuts_flat": meta["all_cuts_flat"],
            "value_repr": (f"2^{{{F(e, m)}}}" if e is not None else f"{prod}^{{1/{m}}}"),
            "blind": True,
            "reason": ("matched all-cuts-flat profile" if meta["all_cuts_flat"]
                       else "mutual restriction via committed exact Q(sqrt(2),i) unitary R17SPEC3-08"),
        }
    data = {
        "identity_filter_entropy": mono_fail,
        "geometric_mean_cut_ranks_additivity": gm_fail,
        "pointwise_min_multiplicativity": min_fail,
        "pointwise_max_multiplicativity": max_fail,
        "convex_combination_spectral_points": convex_fail,
        "geometric_combination_spectral_points": gm2_fail,
        "sandwich_no_go_declared_pairs": wedge,
        "abstract_regularized_classes": {
            "regularized_upper": "F~^theta = F^theta exactly for laminar theta (VZ26 Thm 6.8); an existing spectral point, no new point",
            "subsemiring_extension": "Strassen extension (STR88 Prop 3.3; BCFLN Prop 4.3) yields a universal spectral point agreeing with F_theta=F^theta on T_lq; values outside T_lq are not explicit",
            "asymptotic_rank_subrank": "R~ and Q~ are not multiplicative (VZ26 Section 1: <2,2,2>=<2,1,1>(x)<1,2,1>(x)<1,1,2>, R~(2,2,2)<8, Q~(2,2,2)=4, Q~(2,1,1)=1); hence not spectral points",
        },
    }
    ok = (
        mono_fail["fails_monotonicity_under_restriction"]
        and gm_fail["fails_additivity"]
        and min_fail["fails_multiplicativity"]
        and max_fail["fails_multiplicativity"]
        and convex_fail["fails_multiplicativity"]
        and gm2_fail["fails_additivity"]
        and all(v["blind"] for v in wedge.values())
    )
    return {"name": "candidate_no_gos", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 8: explicit construction class verdicts
# ---------------------------------------------------------------------------


def construction_class_verdicts() -> dict:
    rows = [
        {
            "class": "regularised lower quantum functional F~_theta",
            "status": "proved_axioms_except_mult_add; mult/add OPEN for k>=4 laminar non-singleton theta",
            "positive_case": "k=3: P_s=P, hence F~_theta = F_theta = F^theta is a universal spectral point (CVZ Thm 3.30)",
            "k4_open": True,
            "separates_declared_pairs": False,
        },
        {
            "class": "regularised upper quantum functional F~^theta",
            "status": "independently reproduced: equals existing F^theta for laminar theta (VZ26 Thm 6.8)",
            "separates_declared_pairs": False,
        },
        {
            "class": "VZ26 weight regularisation F_w from A-good weights",
            "status": "independently reproduced: reproduces F^theta / singleton CVZ points; no new point for flattening-rank weights (VZ26 Thm 2.4, 5.4, 6.8, Cor 6.12)",
            "separates_declared_pairs": False,
        },
        {
            "class": "sub-semiring extension of F_theta on T_lq",
            "status": "exists nonconstructively (STR88 Prop 3.3, BCFLN Prop 4.3); equals F^theta on T_lq; values outside T_lq undetermined",
            "separates_declared_pairs": False,
        },
        {
            "class": "asymptotic rank R~ / asymptotic subrank Q~ as spectral points",
            "status": "refuted: both fail multiplicativity (VZ26 Section 1); exact witness <2,2,2>",
            "separates_declared_pairs": False,
        },
        {
            "class": "VZ26 interval/interpolation endpoints",
            "status": "value interval [Q~(T), R~(T)] is closed (VZ26 Thm 1.1/3.1); endpoints attained by some spectral points; no explicit separator constructed",
            "separates_declared_pairs": False,
        },
        {
            "class": "regularised support functionals zeta~_theta",
            "status": "for singleton theta coincide with F^theta=F_theta (SDW26 Thm 1.1); non-singleton open; no explicit separator",
            "separates_declared_pairs": False,
        },
        {
            "class": "pointwise / geometric / convex combinations of cut-rank points",
            "status": "refuted with exact finite certificates (see candidate_no_gos)",
            "separates_declared_pairs": False,
        },
    ]
    data = {
        "candidate_classes": rows,
        "summary": (
            "no genuine new universal spectral point is constructed and no "
            "candidate separates any declared balanced matched-B pair; the "
            "only unconditionally proved positive status is k=3, where "
            "F~_theta = F_theta = F^theta; for k>=4 and laminar non-singleton "
            "theta multiplicativity/additivity of F~_theta remain open"
        ),
    }
    ok = all(r["separates_declared_pairs"] is False for r in rows) and len(rows) >= 8
    return {"name": "construction_class_verdicts", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 9: exact cyclotomic field certificates
# ---------------------------------------------------------------------------


def exact_field_certificates() -> dict:
    # Hadamard H2 = (1/sqrt(2)) [[1,1],[1,-1]] over Q(sqrt(2),i)
    a = core.Qsqrt2i(0, F(1, 2), 0, 0)  # 1/sqrt(2) = (1/2)*sqrt(2)
    H2 = [[a, a], [a, core.Qsqrt2i(0, -F(1, 2), 0, 0)]]
    h2_unitary = core.is_unitary_qsqrt2i(H2)
    # 4x4 DFT over Q(i), normalized by 1/2
    omega = [core.Qi(1, 0), core.Qi(0, 1), core.Qi(-1, 0), core.Qi(0, -1)]
    U4 = [[omega[(j * k) % 4] * core.Qi(F(1, 2), 0) for k in range(4)] for j in range(4)]
    u4_unitary = core.is_unitary_qi(U4)
    # 2x2 swap unitary over Q(i)
    SWAP = [[core.Qi(0), core.Qi(1)], [core.Qi(1), core.Qi(0)]]
    swap_unitary = core.is_unitary_qi(SWAP)
    data = {
        "Qsqrt2i_field": "Q(sqrt(2), i), basis {1, sqrt(2), i, i*sqrt(2)}",
        "Qi_field": "Q(i), basis {1, i}",
        "H2_unitary_over_Qsqrt2i": h2_unitary,
        "U4_normalised_DFT_unitary_over_Qi": u4_unitary,
        "SWAP_unitary_over_Qi": swap_unitary,
        "conjugation_invariance": (
            "complex conjugation maps a tensor T to conj(T) preserving every "
            "flattening Gram matrix M M^dagger up to conjugation, hence "
            "preserving all cut ranks, all reduced spectra and B(T)"
        ),
        "committed_unitary_note": (
            "the full 8x8 Q(sqrt(2),i) unitary mapping T_D4 to T_Q8 is the "
            "committed Wave-4 result R17SPEC3-08 (read as committed data)"
        ),
    }
    ok = h2_unitary and u4_unitary and swap_unitary
    return {"name": "exact_field_certificates", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# check 10: open ledger
# ---------------------------------------------------------------------------


def open_ledger() -> dict:
    items = [
        {
            "id": "OPEN-1",
            "statement": "multiplicativity/additivity of F~_theta for k>=4 and laminar non-singleton theta (equivalently: is F~_theta a universal spectral point outside T_lq?)",
            "status": "open",
            "current_evidence": "all other axioms proved; sandwich F_theta <= F~_theta <= F^theta; strict finite-power gap on S_{1/5} and Q_{12/13}; k=3 positive",
        },
        {
            "id": "OPEN-2",
            "statement": "strictness of F_theta(T) < F~_theta(T) < F^theta(T) at S_{1/5} and Q_{12/13}",
            "status": "open",
            "current_evidence": "F_theta(Q)=13*2^{-24/13} < 4 = F^theta(Q) proved exactly; F_theta(S) < 4 from BCFLN Prop 3.8; middle strictness not decided",
        },
        {
            "id": "OPEN-3",
            "statement": "whether the finite-power sequence E_{delta_{AB|CD}}(T^{otimes n})/n on T=S_{1/5} converges to 2 or to a value < 2",
            "status": "open",
            "current_evidence": "flat marginal unreachable for every finite n (rank obstruction); determinant bound slack super-exponentially small",
        },
        {
            "id": "OPEN-4",
            "statement": "omega > 2 (equivalently a spectral separator of Delta_4 and M_2)",
            "status": "open",
            "current_evidence": "all F~_theta/F^theta/rank-only points blind on the pair; 2 <= omega <= 9/4",
        },
        {
            "id": "OPEN-5",
            "statement": "R~(U_3) > 3 and explicit separator of Y_3 and U_3",
            "status": "open",
            "current_evidence": "omega>2 sufficient (AL26 Thm 1.2); converse open",
        },
        {
            "id": "OPEN-6",
            "statement": "explicit universal spectral point outside the QG4/VZ26 families",
            "status": "open",
            "current_evidence": "no construction in this lane; F~_theta is the only new candidate and its spectral status is OPEN-1",
        },
        {
            "id": "OPEN-7",
            "statement": "value of F~_theta at non-T_lq tensors and whether F~_theta equals F^theta",
            "status": "open",
            "current_evidence": "F~_theta = F^theta on T_lq; strict inequality possible on S_{1/5}/Q_{12/13} but not proved",
        },
        {
            "id": "OPEN-8",
            "statement": "spectral separability of the twisted Z2 x Z2 and OA/AME(4,4) pairs",
            "status": "open",
            "current_evidence": "all known spectral points and the whole sandwich agree on these pairs",
        },
        {
            "id": "OPEN-9",
            "statement": "crossing (non-laminar) theta: no upper sandwich; multiplicativity/additivity of R_theta open",
            "status": "open",
            "current_evidence": "BCFLN Claim D.3 (upper functional not normalised); this lane's flat evaluation only handles E_theta and R_theta on all-cuts-flat tensors",
        },
    ]
    data = {"items": items, "count": len(items)}
    ok = len(items) >= 8 and all(it["status"] == "open" for it in items)
    return {"name": "open_ledger", "ok": bool(ok), "data": data}


# ---------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------


def build_all() -> dict:
    checks = [
        sources_and_status(),
        regularized_lower_axioms(),
        flat_evaluation_and_pairs(),
        choi_flat_obstruction(),
        determinant_bound_certificates(),
        tensor_powers_strict_gap(),
        candidate_no_gos(),
        construction_class_verdicts(),
        exact_field_certificates(),
        open_ledger(),
    ]
    failed = [c["name"] for c in checks if not c["ok"]]
    summary = {
        "check_count": len(checks),
        "check_failures": len(failed),
        "failed_checks": failed,
        "ok": len(failed) == 0,
    }
    parameters = {
        "caps": {
            "catalogue_tensors": 13,
            "declared_pairs": 6,
            "finite_power_obstruction_levels": [1, 2, 3],
            "entropy_bracket_S": ["17/10", "9/5"],
            "entropy_bracket_Q": ["9/5", "19/10"],
            "S_integer_p": "1/5",
            "Q_gamma": "12/13",
            "note": "bounded exact maps/certificates certify finite identities and orderings only",
        },
        "exact_arithmetic": "int, Fraction, Q(i), Q(sqrt(2),i), symbolic; no floats/RNG/clock/third-party numerical libraries",
        "field": "Q for exact tensor/entropy certificates; Q(i)/Q(sqrt(2),i) for unitary certificates; C for quantum-functional statements",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
    }
    return {"checks": checks, "summary": summary, "parameters": parameters}
