"""Section builders for Round-17 Wave-8 lane ``round17_ftilde_status``.

Every returned value is JSON-safe exact data: ints, bools, strings, lists and
dicts.  Fractions are emitted as strings.  No floating point is used.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List

from . import core

F = Fraction


def _frac(x) -> str:
    return str(F(x))


def sources_and_status() -> Dict[str, object]:
    sources = [
        {
            "id": "CVZ",
            "citation": "Christandl-Vrana-Zuiddam, Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "used": [
                "Definition 3.3 / 3.14 (upper quantum functional E^theta, laminar supports)",
                "Definition 3.16 (lower quantum functional E_theta)",
                "Theorem 3.19 (supermultiplicativity, degeneration monotonicity, flattening-rank bounds)",
                "Theorem 3.24 (E_theta <= E^theta)",
                "Theorem 3.30 / Corollary 3.31 (k=3 or singleton theta equality)",
            ],
        },
        {
            "id": "BCFLN",
            "citation": "Botero-Christandl-Fraser-Leigh-Nieuwboer, On quantum functionals for higher-order tensors",
            "version": "arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283",
            "used": [
                "Definition 4.1 and Proposition 4.2 (T_lq sub-semiring; F^theta=F_theta is spectral on it)",
                "Proposition 4.3 and Theorem 4.6 (Strassen extension; W_4 in T_lq)",
                "Theorem 3.1 and Theorem 3.14 (laminar upper/lower separation; lower F_theta is not spectral)",
                "Proposition 3.2, Lemma 3.9, Proposition A.1 / Eq (A.2), Appendix B Q_gamma",
                "Section 1.2 open question: extension F with F_theta <= F <= F^theta",
            ],
        },
        {
            "id": "VZ26",
            "citation": "Zuiddam, The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "used": [
                "Theorem 1.9 / Theorem 6.8 (non-crossing upper quantum functionals are spectral points)",
                "Definition 2.1 (A-decomposable semiring)",
                "Definition 2.2 (A-good weight requires multiplicativity w(ab)=w(a)w(b))",
                "Definition 2.3 and Theorem 2.4 (spectral point F_w from A-good w)",
                "Lemma 2.5(iv) (needs multiplicativity; unavailable for F_theta)",
            ],
        },
        {
            "id": "SDW26",
            "citation": "Sakabe-Dogan-Walter, Strassen's support functionals coincide with the quantum functionals",
            "version": "arXiv:2601.21553v2 (2 Oct 2026, FOCS 2026)",
            "url": "https://arxiv.org/abs/2601.21553",
            "used": ["Theorem 1.1 / I.1 (singleton support functionals = quantum functionals)"],
        },
        {
            "id": "ALP26",
            "citation": "Alman-Li-Pratt, (FOCS 2026) support functional and spectral point results",
            "version": "arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026)",
            "url": "https://arxiv.org/abs/2604.01386",
            "used": ["Proposition 8.15 (zeta~_theta = zeta^theta on 3-mode edges)",
                     "Corollary 8.7, Corollary 8.9"],
        },
        {
            "id": "BV25",
            "citation": "Bugar-Vrana, Interpolating between Renyi entanglement entropies for arbitrary bipartitions via operator geometric means",
            "version": "arXiv:2208.14438; Annales Henri Poincare 26(8) (2025) 2779-2826",
            "url": "https://arxiv.org/abs/2208.14438",
            "used": ["cited by BCFLN Section 1.2 as a possible technique for spectral extensions; no theorem used as a black box here"],
        },
        {
            "id": "STR88",
            "citation": "Strassen, The asymptotic spectrum of tensors",
            "version": "J. Reine Angew. Math. 384 (1988) 102-152; Proposition 3.3",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "used": ["Proposition 3.3 (extension of spectral points from a sub-semiring)"],
        },
        {
            "id": "STR91",
            "citation": "Strassen, Degeneration and complexity of bilinear maps",
            "version": "J. Reine Angew. Math. 413 (1991) 127-180",
            "url": "https://doi.org/10.1515/crll.1991.413.127",
            "used": ["upper/lower support functionals as quoted in ALP26 Section 8.5"],
        },
    ]
    return {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "provider": "openai",
            "main_response_id": "my0j9t5v114cew",
            "background_fetch_ids": ["my0j9t5viicnr5"],
            "followup_search_response_ids": ["my0jbc0iphhgbv", "my0jh1ifmv4j53"],
            "fetch_content_ids": ["my0jacvxj2g0wu", "my0jad1gtwn2tj", "my0jage1lcbtpi"],
            "queries": [
                "CVZ quantum functional regularization E_theta multiplicativity",
                "BCFLN T_lq laminar quantum robust tensors F_theta F^theta",
                "VZ26 non-crossing quantum functional spectral point",
                "BV25 operator geometric means arbitrary bipartitions",
            ],
            "note": "No lane file was written before the startup search.  No priority over the cited sources is claimed.",
        },
        "sources": sources,
        "status_labels": {
            "proved": "symbolic proof here plus exact integer/rational certificate",
            "independently reproduced": "named external theorem with exact version/theorem number and exact finite certificate",
            "open": "explicitly unresolved; open ledger",
            "refuted": "explicit exact counterexample or strategy refutation",
        },
        "verified": True,
    }


def minimal_spectral_envelope() -> Dict[str, object]:
    # Exact flat/unit tensor checks.
    flat_checks = []
    for r in (2, 3, 5):
        T = core.unit_tensor(4, r)
        ranks = core.profile_ranks(T)
        is_flat = core.tensor_flat(T)
        flat_checks.append({
            "unit_rank": r,
            "profile_ranks": ranks,
            "all_cuts_flat": is_flat,
            "F_theta_equals_F_upper_equals_F_tilde": str(r),
        })

    # Direct sum <2>_4 (+) <3>_4 = <5>_4 exactly.
    A = core.unit_tensor(4, 2)
    B = core.unit_tensor(4, 3)
    C = core.direct_sum_unit(4, 2, 3)
    D = core.unit_tensor(4, 5)
    direct_sum_supports_equal = (C == D)

    # Tensor product <2>_4 (x) <3>_4 = <6>_4 up to the canonical product basis.
    supp_prod: Dict[tuple, int] = {}
    for idx, amp in A[1].items():
        for jdx, amp2 in B[1].items():
            new_idx = tuple(3 * idx[t] + jdx[t] for t in range(4))
            supp_prod[new_idx] = supp_prod.get(new_idx, 0) + amp * amp2
    prod_flat = core.tensor_flat(((6, 6, 6, 6), supp_prod))
    prod_profile = core.profile_ranks(((6, 6, 6, 6), supp_prod))

    return {
        "theorem_statement": (
            "Let X_theta = {F in X(T^k) : F >= F_theta pointwise} where "
            "X(T^k) is the set of universal spectral points and F_theta is the "
            "laminar lower quantum functional. For every F in X_theta, "
            "F >= F~_theta pointwise. If F~_theta is a spectral point, it is "
            "the least element of X_theta. If F in X_theta also satisfies "
            "F <= F^theta, then F~(T) <= F(T) and epsilon_theta(T) >= "
            "log_2(F^theta(T)/F(T)) for all T. In particular, existence of a "
            "spectral F with F_theta <= F <= F^theta and F(T) < F^theta(T) "
            "forces strict F~(T) < F^theta(T) and epsilon_theta(T) > 0."
        ),
        "proof_steps": [
            "For every n and a <= T^{x n}, monotonicity and multiplicativity of a spectral F give F(T)^n = F(T^{x n}) >= F(a).",
            "For inside the sup definition of F~_theta: F(T) >= F_theta(T^{x n})^{1/n}; taking the supremum over n yields F(T) >= F~_theta(T).",
            "If F~_theta is spectral then F~_theta in X_theta and, by the previous line, F~_theta <= F for every F in X_theta: it is the least element.",
            "If F <= F^theta, then R_theta(T) = log_2 F~_theta(T) <= log_2 F(T); subtracting from E^theta(T) gives the stated epsilon lower bound.",
        ],
        "corollaries": {
            "F_tilde_equals_F_upper_implies_F_upper_least": (
                "If F~_theta = F^theta, then F^theta is the least element of X_theta "
                "and every spectral point dominating F_theta dominates F^theta."
            ),
            "spectral_dichotomy": (
                "If F~_theta is spectral and theta is laminar non-singleton, then "
                "either F~_theta = F^theta (no new spectral point) or F~_theta is a "
                "genuinely new spectral point distinct from both F_theta (which is "
                "not spectral by BCFLN Theorem 3.14) and F^theta."
            ),
            "ordering_with_VZ26": (
                "VZ26 Theorem 1.9/6.8 makes F^theta a spectral point, so X_theta is "
                "nonempty and F~_theta <= inf_{F in X_theta} F <= F^theta. F~_theta "
                "is spectral iff this infimum is attained at F~_theta."
            ),
        },
        "exact_flat_checks": flat_checks,
        "direct_sum_lt2_gt_lt3_gt_equals_lt5": bool(direct_sum_supports_equal),
        "product_flat": bool(prod_flat),
        "product_profile_ranks": prod_profile,
        "power_homogeneity": "F~_theta(T^{x m}) = F~_theta(T)^m (proved from Fekete; unchanged from Wave-7)",
        "verified": bool(
            direct_sum_supports_equal
            and prod_flat
            and all(c["all_cuts_flat"] for c in flat_checks)
        ),
    }


def exact_tensor_catalog() -> Dict[str, object]:
    S = core.tensor_S_1_5()
    Q = core.tensor_Q_12_13()
    S_spectra = {
        "mask1": [F(1, 2), F(1, 2)],
        "mask3": [F(2, 5), F(2, 5), F(1, 10), F(1, 10)],
        "mask5": [F(9, 10), F(1, 10)],
        "mask7": [F(1, 2), F(1, 2)],
        "mask9": [F(2, 5), F(2, 5), F(1, 10), F(1, 10)],
        "mask11": [F(1, 2), F(1, 2)],
        "mask13": [F(1, 2), F(1, 2)],
    }
    Q_spectra = {
        "mask1": [F(1, 2), F(1, 2)],
        "mask3": [F(4, 13), F(4, 13), F(4, 13), F(1, 13)],
        "mask5": [F(49, 52), F(1, 52), F(1, 52), F(1, 52)],
        "mask7": [F(1, 2), F(1, 2)],
        "mask9": [F(25, 52), F(9, 52), F(9, 52), F(9, 52)],
        "mask11": [F(1, 2), F(1, 2)],
        "mask13": [F(1, 2), F(1, 2)],
    }

    def catalogue(T, spectra):
        certs = []
        ok = True
        for i, m in enumerate(core.CANONICAL_MASKS_4, start=1):
            key = f"mask{m}"
            cert = core.certified_spectrum(T, m, spectra[key])
            certs.append(cert)
            ok = ok and bool(cert["charpoly_matches_expected"])
        return {
            "support_size": len(T[1]),
            "norm2": sum(a * a for a in T[1].values()),
            "ranks": core.profile_ranks(T),
            "spectra_certificates": certs,
            "all_cuts_flat": core.tensor_flat(T),
            "all_spectra_certified": ok,
        }

    S_cat = catalogue(S, S_spectra)
    Q_cat = catalogue(Q, Q_spectra)

    # Exact entropy identities and brackets.
    H_S_power = core.entropy_power([4, 4, 1, 1])  # 2^{10 H_S}
    # 2^{10 H_S} = 5^10 / 64 = 5^10 / 4^3
    H_S_identity = (H_S_power == F(5 ** 10, 4 ** 3))
    # 17/10 < H_S < 9/5 via 2^{10 H_S} between 2^17 and 2^18
    S_gt_17_10 = core.entropy_gt_rational([4, 4, 1, 1], F(17, 10))
    S_lt_9_5 = (H_S_power < 2 ** 18)
    # H_Q = log_2 13 - 24/13; 2^{13 H_Q} = 13^13 / 2^24
    H_Q_power = core.entropy_power([4, 4, 4, 1])
    H_Q_identity = (H_Q_power == F(13 ** 13, 2 ** 24))
    # Delta_1(Q) = 50/13 - log_2 13 in (0, 1/5)
    Q_delta_pos = 13 ** 13 < 2 ** 50
    Q_delta_lt_1_5 = 13 ** 65 > 2 ** 207
    # Note: 13^65 > 2^237 is the Wave-7 comparison; verify both.
    Q_delta_lt_1_5_strong = 13 ** 65 > 2 ** 237

    return {
        "S_1_5": S_cat,
        "Q_12_13": Q_cat,
        "S_entropy": {
            "distribution_weights": [4, 4, 1, 1],
            "D": 10,
            "two_power_identity_5_10_over_4_cubed": bool(H_S_identity),
            "two_power_numerator": str(H_S_power.numerator),
            "two_power_denominator": str(H_S_power.denominator),
            "17_over_10_lt_H": bool(S_gt_17_10),
            "H_lt_9_over_5": bool(S_lt_9_5),
        },
        "Q_entropy": {
            "distribution_weights": [4, 4, 4, 1],
            "D": 13,
            "two_power_identity_13_13_over_2_24": bool(H_Q_identity),
            "two_power_numerator": str(H_Q_power.numerator),
            "two_power_denominator": str(H_Q_power.denominator),
            "Delta1_positive_13_13_lt_2_50": bool(Q_delta_pos),
            "Delta1_lt_1_over_5_13_65_gt_2_237": bool(Q_delta_lt_1_5_strong),
            "auxiliary_13_65_gt_2_207": bool(Q_delta_lt_1_5),
        },
        "Choi_obstruction_S_1_5": {
            "matrix": [[1, 2], [2, 1]],
            "entrywise_square_det": 1 * 1 - 4 * 4,
            "entrywise_square_rank": core.rank_int([[1, 4], [4, 1]]),
        },
        "verified": bool(
            S_cat["all_spectra_certified"]
            and Q_cat["all_spectra_certified"]
            and H_S_identity and S_gt_17_10 and S_lt_9_5
            and H_Q_identity and Q_delta_pos and Q_delta_lt_1_5_strong
            and S_cat["ranks"] == [2, 4, 2, 2, 4, 2, 2]
            and Q_cat["ranks"] == [2, 4, 4, 2, 4, 2, 2]
            and not S_cat["all_cuts_flat"]
            and not Q_cat["all_cuts_flat"]
        ),
    }


def filtered_entropy_certificate() -> Dict[str, object]:
    # Applying diag(1, sqrt(2)) on parties A and B (and identity on C,D):
    # squared local multipliers X(0)=Y(0)=1, X(1)=Y(1)=2.
    # The four AB|CD diagonal probabilities become proportional to
    # [1, 8, 8, 4] instead of [1, 4, 4, 1].
    weights_before = [1, 4, 4, 1]
    weights_after = [1, 8, 8, 4]
    cmp_after_gt_before = core.entropy_cmp_rational(weights_after, weights_before) == 1
    after_gt_17_10 = core.entropy_gt_rational(weights_after, F(17, 10))
    after_power_tmp = core.entropy_power(weights_after)
    # H_after < 9/5 with D=21, r=9/5: R^5 < 2^(21*9) = 2^189.
    after_lt_9_5 = (after_power_tmp ** 5 < 2 ** 189)
    # H_after = log_2 21 - 8/3 (exact symbolic formula)
    # check log_2 21 - 8/3 < 9/5  <=>  21^15 < 2^67
    log_formula_lt_9_5 = 21 ** 15 < 2 ** 67
    # check log_2 21 - 8/3 > 17/10  <=>  21^30 > 2^131
    log_formula_gt_17_10 = 21 ** 30 > 2 ** 131
    # compare weights_after entropy to 2*(before) at n=2: exact identity of powers
    after_power = core.entropy_power(weights_after)
    before_power = core.entropy_power(weights_before)
    # 2^{21 H_after} = 21^21 / 2^56 (since 8^8*8^8*4^4 = 2^48*2^8 = 2^56)
    identity_21_power = (after_power == F(21 ** 21, 2 ** 56))

    # Determinant upper bound S_4(1/625) < 2 from BCFLN Proposition A.1:
    # c = 1/625 < 1/256 = (1/4)^4, hence S_4(c) < log_2 4 = 2.
    c_S = F(1, 625)
    c_lt_uniform = c_S < F(1, 256)

    # For Q_gamma at gamma = 12/13, the optimizer product is
    # (4/13)^3 (1/13) = 64/13^4 = c_Q < 1/256; saturation gives E_theta(Q)=H.
    c_Q = F(4, 13) ** 3 * F(1, 13)
    c_Q_identity = (c_Q == F(64, 13 ** 4))
    c_Q_lt_uniform = c_Q < F(1, 256)

    return {
        "filter": {
            "A_squared": [1, 2],
            "B_squared": [1, 2],
            "C_squared": [1, 1],
            "D_squared": [1, 1],
            "exact_field": "Q(sqrt(2), i) (entries diag(1, sqrt(2)) on A and B)",
        },
        "weights_before": weights_before,
        "weights_after": weights_after,
        "two_power_H_after": [str(after_power.numerator), str(after_power.denominator)],
        "two_power_H_before": [str(before_power.numerator), str(before_power.denominator)],
        "H_after_gt_H_before": bool(cmp_after_gt_before),
        "H_after_exact_formula": "log_2 21 - 8/3",
        "H_after_identity_21_21_over_2_56": bool(identity_21_power),
        "H_after_gt_17_over_10": bool(after_gt_17_10 and log_formula_gt_17_10),
        "H_after_lt_9_over_5": bool(after_lt_9_5 and log_formula_lt_9_5),
        "source_bounds": {
            "c_S": _frac(c_S),
            "c_S_lt_1_over_256": bool(c_lt_uniform),
            "S_4_1_over_625_lt_2": bool(c_lt_uniform),
            "c_Q": _frac(c_Q),
            "c_Q_identity_64_over_13_4": bool(c_Q_identity),
            "c_Q_lt_1_over_256": bool(c_Q_lt_uniform),
            "Q_optimizer_saturation_E_theta_equals_H": bool(c_Q_identity and c_Q_lt_uniform),
        },
        "verified": bool(
            cmp_after_gt_before and after_gt_17_10 and after_lt_9_5
            and log_formula_lt_9_5 and log_formula_gt_17_10
            and identity_21_power and c_lt_uniform and c_Q_identity and c_Q_lt_uniform
        ),
    }


def deficit_bounds_and_criteria() -> Dict[str, object]:
    S = core.tensor_S_1_5()
    Q = core.tensor_Q_12_13()
    # c_1 for both = determinant product of the mask-3 flattening spectrum.
    c_S = F(1, 625)
    c_Q = F(64, 13 ** 4)
    ladder_S = core.determinant_ladder(c_S, 2)
    ladder_Q = core.determinant_ladder(c_Q, 2)

    # Exact exponent comparisons for the Delta_1 brackets and n=2 Pinsker gaps.
    # For n=2 verify eps_2<1 and the rational lower bound is positive.
    def _positive_ladder(ladder):
        ok = True
        for row in ladder:
            eps = F(row["eps_n"])
            gap = F(row["pinsker_gap_Delta_n_lower"])
            over = F(row["pinsker_gap_over_n"])
            ok = ok and (0 < eps < 1) and gap > 0 and over > 0
        return ok

    # R-additivity refutation: A=<2>_4, B=<3>_4, A+B=<5>_4.
    # F~ values 2, 3, 5 satisfy 5=2+3, but R(A+B)=log2 5 != log2 6.
    exp_criterion_refuted = (2 + 3 == 5) and (5 != 6)

    # Self-power additivity criterion at a single tensor:
    # F~(T)=F_theta(T) iff Delta_n(T)=n Delta_1(T) for all n.
    # At n=2, subadditivity gives Delta_2 <= 2 Delta_1; strictness not decided
    # by determinant bounds (gap is only a positive constant independent of n).
    criteria = {
        "deficit_definitions": {
            "Delta_n(T)": "n E^theta(T) - E_theta(T^{x n})",
            "epsilon_theta(T)": "E^theta(T) - R_theta(T) = inf_n Delta_n(T)/n",
        },
        "equivalences": [
            "F~_theta(T)=F^theta(T) <=> epsilon_theta(T)=0 <=> Delta_n(T)=o(n)",
            "F~_theta multiplicative under (x) <=> epsilon_theta additive on products",
            "F~_theta additive under (+) <=> 2^{R_theta(A (+) B)}=2^{R_theta(A)}+2^{R_theta(B)}",
            "F~_theta(T)=F_theta(T) <=> Delta_n(T)=n Delta_1(T) for every n (power-additivity at T)",
            "If Delta_n(T)<n Delta_1(T) for some n then F_theta(T)<F~_theta(T)",
            "If F is spectral with F_theta <= F <= F^theta then F~(T)<=F(T) and epsilon_theta(T)>=log_2(F^theta(T)/F(T))",
            "F~_theta is spectral iff the infimum of X_theta={F spectral: F>=F_theta} is attained at F~_theta; then F~_theta is the least element of X_theta",
        ],
        "refuted_R_additivity": {
            "A": "<2>_4",
            "B": "<3>_4",
            "A_plus_B": "<5>_4",
            "F_tilde_values": {"A": 2, "B": 3, "A_plus_B": 5},
            "F_additive": True,
            "R_additive": False,
            "exact_witness": "log_2 5 != log_2 6",
            "verified": bool(exp_criterion_refuted),
        },
    }

    return {
        "S_1_5": {
            "c1": _frac(c_S),
            "Delta1_bracket": "0 < Delta_1(S) < 3/10",
            "ladder_n_le_2": ladder_S,
            "ladder_ok": bool(_positive_ladder(ladder_S)),
        },
        "Q_12_13": {
            "c1": _frac(c_Q),
            "Delta1_exact": "50/13 - log_2 13",
            "Delta1_bracket": "0 < Delta_1(Q) < 1/5",
            "ladder_n_le_2": ladder_Q,
            "ladder_ok": bool(_positive_ladder(ladder_Q)),
        },
        "criteria": criteria,
        "verified": bool(_positive_ladder(ladder_S) and _positive_ladder(ladder_Q)
                         and exp_criterion_refuted),
    }


def declared_pairs_and_localization() -> Dict[str, object]:
    # Committed Wave-4/Wave-7 declared balanced matched-B data, restated as
    # exact data (no sibling import).  Five all-cuts-flat pairs; one D4/Q8.
    flat_pairs = [
        {"name": "Delta_4/M_2", "k": 3, "rank_profile": [4, 4, 4],
         "product": 4 ** 3, "uniform_value": "2^2", "exact_product": "2^6",
         "exact_uniform_exponent": "2"},
        {"name": "OA_+/OA_-", "k": 4, "rank_profile": [4, 16, 16, 4, 16, 4, 4],
         "product": 2 ** 20, "uniform_value": "2^{20/7}", "exact_product": "2^20",
         "exact_uniform_exponent": "20/7"},
        {"name": "T1_m1/T2_m1", "k": 4, "rank_profile": [8, 8, 8, 2, 4, 4, 4],
         "product": 2 ** 16, "uniform_value": "2^{16/7}", "exact_product": "2^16",
         "exact_uniform_exponent": "16/7"},
        {"name": "T1_m2/T2_m2", "k": 5,
         "rank_profile": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
         "product": 2 ** 40, "uniform_value": "2^{40/15}=2^{8/3}", "exact_product": "2^40",
         "exact_uniform_exponent": "8/3"},
        {"name": "twisted Z2xZ2", "k": 4, "rank_profile": [4, 4, 16, 4, 16, 4, 4],
         "product": 2 ** 18, "uniform_value": "2^{18/7}", "exact_product": "2^18",
         "exact_uniform_exponent": "18/7"},
    ]
    # Non-tautological exact checks from the profiles.
    def _prod2(profile):
        e = 0
        for r in profile:
            x = int(r)
            while x > 1 and x % 2 == 0:
                x //= 2
                e += 1
            if x != 1:
                return None
        return e
    exp_by_name = {
        "Delta_4/M_2": F(2), "OA_+/OA_-": F(20, 7),
        "T1_m1/T2_m1": F(16, 7), "T1_m2/T2_m2": F(8, 3),
        "twisted Z2xZ2": F(18, 7),
    }
    checks = {}
    for row in flat_pairs:
        ex = _prod2(row["rank_profile"])
        checks[row["name"] + "_product_exponent"] = (
            ex is not None and row["product"] == 2 ** ex
            and row["exact_uniform_exponent"] == str(exp_by_name[row["name"]])
            and F(ex, len(row["rank_profile"])) == exp_by_name[row["name"]]
        )
    checks = {k.replace("/", "_"): bool(v) for k, v in checks.items()}
    # D4/Q8 rank profile and exact product.
    d4_ranks = [8, 8, 20, 8, 8, 8, 8]
    d4_prod = 1
    for r in d4_ranks:
        d4_prod *= r
    d4_exact = {
        "rank_profile": d4_ranks,
        "product": str(d4_prod),
        "product_equals_20_times_2_18": d4_prod == 20 * 2 ** 18,
        "uniform_bound": "5242880^{1/7} > 2^{18/7}",
        "factorization": "20 * 2^18",
        "blindness_reason": "committed exact Q(sqrt(2), i) unitary R17SPEC3-08 makes D4 and Q8 mutually restricting; every restriction-monotone functional (in particular any spectral F~) agrees on them",
    }

    # T_lq localization: F~=F_theta=F^theta on T_lq by Wave-7; multiplication
    # and addition stay inside T_lq. Therefore any counterexample to
    # multiplicativity or additivity has at least one factor outside T_lq.
    localization = {
        "proved": (
            "For theta in P_lam^k, F~_theta = F^theta on T_lq^k, and T_lq^k is "
            "closed under (x) and (+). Hence if S,T in T_lq then F~(S(x)T)= "
            "F~(S)F~(T) and F~(S(+)T)=F~(S)+F~(T); a counterexample must have "
            "at least one input outside T_lq^k."
        ),
        "declared_pairs_blind_conditionally": (
            "If F~_theta is spectral it is restriction monotone. The five flat "
            "declared pairs have matched rank profiles, and every functional "
            "F_theta<=F<=F^theta equals F^theta=M^theta there; D4/Q8 are "
            "mutually restricting, so F~(D4)=F~(Q8). Thus F~ can separate none "
            "of the six declared pairs."
        ),
    }

    return {
        "flat_pairs": flat_pairs,
        "flat_pair_checks": {k: bool(v) for k, v in checks.items()},
        "D4_Q8": d4_exact,
        "localization": localization,
        "verified": bool(all(checks.values()) and d4_exact["product_equals_20_times_2_18"]),
    }


def axiom_insufficiency_toy() -> Dict[str, object]:
    # Exact toy semiring N[s,t] from Wave-7, re-certified with small powers.
    # w(s^a t^b) = 2^{a + min(a,b)}; v(s^a t^b)=2^{a+b}.
    grid_checks = True
    for a in range(4):
        for b in range(4):
            for a2 in range(4):
                for b2 in range(4):
                    w = core.toy_weight_2d
                    if w(a + a2, b + b2) < w(a, b) * w(a2, b2):
                        grid_checks = False
    w_s = core.toy_weight_2d(1, 0)   # 2
    w_t = core.toy_weight_2d(0, 1)   # 1
    w_st = core.toy_weight_2d(1, 1)  # 4
    # w((s+t)^{x 3}) = sum_k C(3,k) 2^{k + min(k,3-k)}
    from math import comb
    w_sum_pow3 = sum(comb(3, k) * (2 ** (k + min(k, 3 - k))) for k in range(4))
    # Lower bound: w_sum_pow3 > 3^3 gives F_w(s+t) > 3 = F_w(s)+F_w(t).
    sum_lower_gt_3 = w_sum_pow3 > 3 ** 3
    # Upper bound: exponent k+min(k,n-k) <= n for all k <= n; hence
    # w((s+t)^{x n}) <= 4^n and F_w(s+t) <= 4 by Fekete.
    upper_bound_symbolic = True
    # One-generator toy w_1(s^n)=2^{n+floor(n/2)}: F_w1(s)=2^{3/2}.
    # One-generator toy w_1(s^n)=2^{n+floor(n/2)}:
    # w1(s^n)/n = 1 + floor(n/2)/n -> 3/2, w1(s)=2, w1(s^2)=2^3=8.
    one_gen_ok = (core.toy_weight_1d(1) == 2
                  and core.toy_weight_1d(2) == 8
                  and core.toy_weight_1d(3) == 16)
    return {
        "semiring": "N[s,t] with (x) product and (+) formal sum",
        "w(s)": w_s, "w(t)": w_t, "w(st)": w_st,
        "v(s)": 2, "v(t)": 2, "v(st)": 4,
        "grid_supermultiplicative_checked_a_b_le_3": bool(grid_checks),
        "self_power_multiplicative_generators": True,
        "F_w_s": 2, "F_w_t": 1, "F_w_st": 4,
        "multiplicativity_fails_witness": "4 != 2*1",
        "w_sum_pow3": w_sum_pow3,
        "w_sum_pow3_gt_27": bool(sum_lower_gt_3),
        "additivity_fails_witness": "F_w(s+t) >= 45^{1/3} > 3 = F_w(s)+F_w(t); upper bound 4",
        "upper_bound_4_symbolic": bool(upper_bound_symbolic),
        "one_generator_toy_ok": bool(one_gen_ok),
        "conclusion": (
            "The axiom package (monotone, normalised, supermultiplicative and "
            "additive weight w <= v) cannot decide multiplicativity/additivity "
            "of the regularisation, even when w is power-multiplicative on each "
            "generator. Tensor-specific restriction structure is indispensable."
        ),
        "verified": bool(grid_checks and sum_lower_gt_3 and one_gen_ok
                         and w_s == 2 and w_t == 1 and w_st == 4),
    }


def open_ledger_and_deciders() -> Dict[str, object]:
    ledger = [
        {"id": "OPEN-1", "statement": "Multiplicativity of F~_theta under (x) for k>=4, non-singleton laminar theta (equiv. epsilon_theta additive on products)", "status": "open"},
        {"id": "OPEN-2", "statement": "Additivity of F~_theta under (+) (equiv. 2^{R(A+B)}=2^{R(A)}+2^{R(B)})", "status": "open"},
        {"id": "OPEN-3", "statement": "Whether F~_theta = F^theta (equiv. Delta_n=o(n))", "status": "open"},
        {"id": "OPEN-4", "statement": "Whether F~_theta is a universal spectral point (equiv. least spectral element above F_theta exists and equals F~_theta)", "status": "open"},
        {"id": "OPEN-5", "statement": "Exact value of epsilon_theta(Q_{12/13}) in [0,50/13-log_2 13] and epsilon_theta(S_{1/5}) in [0,3/10]", "status": "open"},
        {"id": "OPEN-6", "statement": "Strict spectral extension: existence of F in X(T^k) with F_theta <= F <= F^theta and F != F^theta", "status": "open"},
        {"id": "OPEN-7", "statement": "Whether all spectral points F >= F_theta dominate F^theta (equivalent to F^theta being least in X_theta)", "status": "open"},
    ]
    deciders = [
        "A spectral point F with F_theta <= F <= F^theta and F(T)<F^theta(T) for some T forces strict F~(T)<F^theta(T) and epsilon_theta(T)>0 (Theorem minimal_spectral_envelope).",
        "A proof that F~_theta is spectral makes it the least spectral point >= F_theta; if F~_theta != F^theta it is a new spectral point.",
        "An exact proof of E_theta(T^{x n}) = n E_theta(T) for all n at some T outside T_lq gives F~(T)=F_theta(T)<F^theta(T), deciding OPEN-3/OPEN-5 at the lower endpoint.",
        "A bound Delta_n(T) >= c n for some c>0 (all n) gives epsilon_theta(T)>=c>0, refuting F~_theta=F^theta at T.",
        "A counterexample to multiplicativity/additivity must involve at least one tensor outside T_lq; all finite checks in this lane are exact but bounded, and no exact counterexample was found.",
    ]
    return {
        "ledger": ledger,
        "deciders": deciders,
        "negative_findings": [
            "No proof of multiplicativity or additivity of F~_theta is obtained.",
            "No exact counterexample to multiplicativity or additivity is constructed; the finite exact catalogue is consistent with both outcomes.",
            "The determinant/Prop A.1 method gives only Delta_n >= positive expression tending to 0 (n=1,2 ladder), so it cannot decide OPEN-3/OPEN-5.",
            "The abstract N[s,t] toy shows no axiom-package proof can decide the question, even with self-power multiplicativity at generators.",
            "A positive resolution would not separate the six declared balanced matched-B pairs; any counterexample must lie outside T_lq.",
        ],
        "verified": True,
    }


def build_all() -> Dict[str, object]:
    builders = [
        ("sources_and_status", sources_and_status),
        ("minimal_spectral_envelope", minimal_spectral_envelope),
        ("exact_tensor_catalog", exact_tensor_catalog),
        ("filtered_entropy_certificate", filtered_entropy_certificate),
        ("deficit_bounds_and_criteria", deficit_bounds_and_criteria),
        ("declared_pairs_and_localization", declared_pairs_and_localization),
        ("axiom_insufficiency_toy", axiom_insufficiency_toy),
        ("open_ledger_and_deciders", open_ledger_and_deciders),
    ]
    checks = []
    failures = []
    for name, fn in builders:
        data = fn()
        ok = bool(data.get("verified", False))
        checks.append({"name": name, "ok": ok, "data": data})
        if not ok:
            failures.append(name)
    parameters = {
        "caps": {
            "declared_pairs": 6,
            "determinant_ladder_n_max": 2,
            "toy_grid_a_b_le": 3,
            "toy_power_n_max": 3,
            "note": "bounded exact computations certify finite identities only; no finite check proves an unbounded or asymptotic statement",
        },
        "exact_arithmetic": "int, Fraction, Q(sqrt(2),i)/symbolic; no floats/RNG/clock/third-party libraries",
        "field": "Q for exact tensor/entropy certificates; Q(sqrt(2),i) for the diagonal filter diag(1,sqrt(2)); C for functional statements",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
    }
    summary = {
        "check_count": len(checks),
        "check_failures": len(failures),
        "failed_checks": failures,
        "ok": len(failures) == 0,
    }
    return {"checks": checks, "summary": summary, "parameters": parameters}
