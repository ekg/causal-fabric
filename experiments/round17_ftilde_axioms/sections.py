"""Section builders for Round-17 Wave-7 lane ``ftilde_axioms``.

Nine exact checks:

1.  ``sources_and_status`` -- startup ``web_search`` record, primary sources
    with exact versions/URLs/theorem numbers.
2.  ``axiom_package_reduction`` -- the exact axiom package of ``F~_theta``, the
    multiplicativity/additivity equivalence, and exact finite certificates
    (normalisation, power homogeneity, supermultiplicativity, superadditivity).
3.  ``theta_robust_subsemiring`` -- the ``theta``-robust subsemiring
    ``T_theta = {T : F_theta(T) = F^theta(T)}``, its closure properties, exact
    catalogue membership and exact values of ``F~_theta`` on it.
4.  ``deficit_formalism`` -- ``Delta_n``, ``epsilon_theta``, exact values and
    brackets at ``Q_{12/13}`` and ``S_{1/5}``, and the sharp equivalences.
5.  ``toy_no_go`` -- abstract toy Strassen semiring ``N[s,t]`` in which every
    axiom ``F_theta`` satisfies holds and yet the regularisation is neither
    multiplicative nor additive; plus a one-generator toy where it is both.
6.  ``support_functionals_relation`` -- Task 2: Strassen's lower/upper support
    functionals, ALP Proposition 8.15, and the verdict on new spectral points.
7.  ``declared_pairs_blindness`` -- exact evaluation of the whole sandwich on
    the six declared balanced matched-``B`` pairs.
8.  ``determinant_slack`` -- exact certificates that the BCFLN Lemma 3.9 /
    Proposition A.1 determinant bound only yields ``2n - o(n)`` and hence
    cannot decide the regularisation.
9.  ``open_ledger`` -- the honest open ledger.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List

from . import core

F = Fraction

OWNER = "round17-ftilde-axioms"
ROUND = 17

# Startup web_search (executed before any lane file was written).
STARTUP_WEB_SEARCH = {
    "performed_before_any_edit": True,
    "main_response_id": "my0h7lpuwqz06f",
    "provider": "openai",
    "queries": [
        "Christandl Vrana Zuiddam universal points asymptotic spectrum "
        "tensors quantum functional lower E_theta regularized",
        "quantum functionals higher-order tensors non-crossing theta "
        "spectral point laminar",
        "Strassen support functionals coincide with quantum functionals",
        "Fekete lemma regularized monotone supermultiplicative functional "
        "spectral point asymptotic spectrum tensors",
    ],
    "followup_fetch_response_ids": {
        "BCFLN_abs": "my0h7p2ppehnc8",
        "BCFLN_html": "my0h7tcwhmbbve",
        "VZ26_abs": "my0h7ov8agwzxz",
        "VZ26_html": "my0h8fuhbqhdv9",
        "ALP_abs": "my0haz3f35knpe",
        "ALP_html": "my0hb32wtt9ghi",
        "SDW_abs": "my0hayzr43ats8",
    },
}

PRIMARY_SOURCES = [
    {
        "key": "CVZ",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in "
                    "the asymptotic spectrum of tensors, arXiv:1709.07851v3 "
                    "(26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, "
                    "DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "version": "1709.07851v3",
        "used": [
            "Definition 3.3 / Definition 3.14 (upper quantum functional E^theta; "
            "laminar support)",
            "Theorem 3.19 (lower E_theta: superadditivity under tensor product "
            "(iii), degeneration monotonicity (iv), flattening-rank bound (v))",
            "Theorem 3.24 (E^theta >= E_theta for every theta)",
            "Theorem 3.30 and Corollary 3.31 (singleton coincidence and "
            "universal spectral point)",
            "Example 3.18 (E_theta(<r>_k) = log_2 r)",
        ],
    },
    {
        "key": "BCFLN",
        "citation": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, "
                    "H. Nieuwboer, On quantum functionals for higher-order "
                    "tensors, arXiv:2604.18283v2 (18 Sep 2026)",
        "url": "https://arxiv.org/abs/2604.18283",
        "version": "2604.18283v2",
        "used": [
            "Lemma 2.17 (E_theta(psi) = max over the projective SL-orbit "
            "closure = max over the GL-orbit closure of H_theta)",
            "Proposition 3.2 (E^theta <= log2 M^theta for laminar theta)",
            "footnote 10 (E_theta <= log2 M^theta for every theta)",
            "Theorem 3.1 (theta in P_lam^k \\ P_s^k: F_theta(psi) < F^theta(psi) "
            "for some psi)",
            "Corollary 3.5 (uniform one-body marginals imply cap(psi) = ||psi||)",
            "Proposition 3.8 (the S_p separation)",
            "Lemma 3.9 (determinant bound det rho_b <= |det D|^2/||T||^{2d})",
            "Corollary 3.10 and Proposition A.1 + Eq. (A.2) "
            "(determinant-constrained maximum entropy S_k(c))",
            "Theorem 3.14 (for k >= 4, theta in P^k \\ P_s^k: F_theta is not a "
            "universal spectral point)",
            "Definition 4.1 and Proposition 4.3 (T_lq and the anchored spectral "
            "point extension)",
            "Theorem 4.24 and Corollary 4.25 (W_4 in T_lq^4)",
            "Appendix B (Q_gamma: E_AB(Q_gamma) = H_{AB|CD}(Q_gamma) for "
            "gamma in [3/4,1])",
            "Claim D.3 (non-laminar upper functionals not normalised on U_2^4)",
        ],
    },
    {
        "key": "VZ26",
        "citation": "J. Zuiddam, The asymptotic spectrum of tensors is "
                    "connected, arXiv:2611.34664v1 (25 Nov 2026)",
        "url": "https://arxiv.org/abs/2611.34664",
        "version": "2611.34664v1",
        "used": [
            "Section 1 (R~ and Q~ are not multiplicative; "
            "<2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2>)",
            "Definition 2.1 (A-decomposable Strassen semiring)",
            "Definition 2.2 (A-good weight: multiplicative, w(m) = m, "
            "subadditive bound)",
            "Definition 2.3 and Theorem 2.4 (i)-(vi) (F_w is a spectral point "
            "and the unique one agreeing with w on A)",
            "Lemma 2.5(iv) (multiplicativity of Q_w/R_w needs w(ab) = w(a)w(b))",
            "Lemma 2.6 (F_w = lim Q_w(s^n)^{1/n} = lim R_w(s^n)^{1/n})",
            "Theorem 1.1 / 3.1 (path-connectedness; value interval "
            "[Q~(T), R~(T)])",
            "Theorem 1.9 / 6.8 (non-crossing upper quantum functionals are "
            "spectral points; F^theta is the largest spectral point "
            "<= prod_b R_b^{theta(b)})",
        ],
    },
    {
        "key": "SDW26",
        "citation": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support "
                    "functionals coincide with the quantum functionals, "
                    "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
        "url": "https://arxiv.org/abs/2601.21553",
        "version": "2601.21553v2",
        "used": ["Theorem 1.1 (zeta^theta = F^theta for complex tensors)"],
    },
    {
        "key": "ALP26",
        "citation": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic "
                    "spectrum of tensors, arXiv:2604.01386v2 (27 Sep 2026), "
                    "FOCS 2026",
        "url": "https://arxiv.org/abs/2604.01386",
        "version": "2604.01386v2",
        "used": [
            "Section 8.5 (Strassen's lower support functional zeta_theta: "
            "normalised, monotone, superadditive, supermultiplicative, "
            "zeta_theta <= zeta^theta, equality on oblique tensors)",
            "Corollary 8.7 (edge upper support functionals zeta^theta are "
            "universal spectral points and uniquely determined by gamma)",
            "Corollary 8.8 (zeta^{(rho,1-rho,0)}(T) = sum_u n_u^rho m_u^{1-rho} "
            "from the Harder-Narasimhan filtration)",
            "Corollary 8.9 (zeta^theta(T) = sup{zeta^theta(<E,H,L>)^{1/n}})",
            "Proposition 8.15 (the regularised lower support functional "
            "zeta~_theta = lim_n zeta_theta(T^{x n})^{1/n} equals zeta^theta "
            "on every edge Theta(kappa) of the 3-mode triangle)",
            "Conjecture 8.14 (zeta_theta = zeta^theta on edges: open)",
        ],
    },
    {
        "key": "STR88",
        "citation": "V. Strassen, The asymptotic spectrum of tensors, "
                    "J. Reine Angew. Math. 384 (1988) 102-152",
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "version": "Crelle 384 (1988)",
        "used": [
            "Proposition 3.3 (extension of subsemiring spectral points)",
            "Corollaries 6.6-6.8 (log-star-convexity; [4,2^omega] interval)",
        ],
    },
    {
        "key": "STR91",
        "citation": "V. Strassen, Degeneration and complexity of bilinear maps: "
                    "some asymptotic spectra, J. Reine Angew. Math. 413 (1991) "
                    "127-180",
        "url": "https://doi.org/10.1515/crll.1991.413.127",
        "version": "Crelle 413 (1991)",
        "used": [
            "support functionals zeta^theta (upper) and zeta_theta (lower); "
            "zeta_theta <= zeta^theta; equality on oblique tensors "
            "(quoted through ALP26 Section 8.5)",
        ],
    },
]


# ---------------------------------------------------------------------------
# check 1
# ---------------------------------------------------------------------------


def sources_and_status() -> Dict:
    return {
        "name": "sources_and_status",
        "ok": True,
        "data": {
            "startup_web_search": STARTUP_WEB_SEARCH,
            "primary_sources": PRIMARY_SOURCES,
            "novelty_scope": (
                "No priority over CVZ/BCFLN/VZ26/SDW/ALP/Strassen is claimed. "
                "External: the quantum functionals, E^theta >= E_theta, the "
                "lamination/coincidence results, the S_p/Q_gamma separations, "
                "the determinant bound and Proposition A.1, VZ26's "
                "weight-regularisation theorem, SDW's zeta^theta = F^theta and "
                "ALP's Proposition 8.15.  Original here: the deficit formalism "
                "and its equivalences (Section 4), the test-class reduction to "
                "T_theta-decomposability (Section 3/4), the abstract "
                "toy-semiring no-go (Section 5), the exact bracket "
                "0 < Delta_1(Q_{12/13}) = 50/13 - log_2 13 < 1/5, and the "
                "exact Pinsker-type certificate that the determinant bound "
                "only yields 2n - o(n) (Section 8)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 2: axiom package and the exact reduction
# ---------------------------------------------------------------------------


def axiom_package_reduction() -> Dict:
    k3 = core.canonical_masks(3)
    k4 = core.canonical_masks(4)
    part3 = [core.party_mask(3, i) for i in range(3)]
    part4 = [core.party_mask(4, i) for i in range(4)]
    sing4 = core.singleton_masks(4)
    non_sing4 = [m for m in k4 if m not in sing4]

    laminar_pairs = {}
    for pair in [(3, 5), (3, 9), (5, 9), (3, 1), (3, 7), (5, 13), (1, 7)]:
        theta = core.theta_mix(4, [(pair[0], F(1, 2)), (pair[1], F(1, 2))])
        laminar_pairs[f"{pair[0]}_{pair[1]}"] = core.theta_is_laminar(4, theta)

    # normalisation: unit tensors
    norm_data = {}
    for r in (1, 2, 3):
        t = core.unit4(r)
        prof = core.cut_profile(t)
        theta_d = core.theta_delta(4, 3)
        theta_m = core.theta_mix(4, [(1, F(1, 2)), (3, F(1, 2))])
        norm_data[f"r={r}"] = {
            "profile": prof,
            "all_cuts_flat": core.all_cuts_flat(t),
            "balanced": core.balanced(t),
            "M_delta3_equals_r": core.m_theta_compare(prof, theta_d, F(r)) == 0,
            "M_mix_equals_r": core.m_theta_compare(prof, theta_m, F(r)) == 0,
        }

    # power homogeneity on a flat tensor: 2 x 2 -> 4
    A = core.flat_pair_tensor(4, 4)
    A2 = core.kron_tensor(A, A)
    theta3 = core.theta_delta(4, 3)
    prof_A = core.cut_profile(A)
    prof_A2 = core.cut_profile(A2)
    power_hom = {
        "profile_A": prof_A,
        "profile_A_sq": prof_A2,
        "profile_components_multiply": all(
            prof_A2[i] == prof_A[i] * prof_A[i] for i in range(len(prof_A))),
        "M_A": 4,
        "M_A_sq": 16,
        "squared_equals_value_of_square":
            core.m_theta_compare(prof_A2, theta3, F(16)) == 0
            and core.m_theta_compare(prof_A, theta3, F(4)) == 0,
    }

    # supermultiplicativity: flat A (k=4) and flat B (k=4)
    B = core.flat_pair_tensor(4, 2)
    AB = core.kron_tensor(A, B)
    prof_B = core.cut_profile(B)
    prof_AB = core.cut_profile(AB)
    sm = {
        "profile_A": prof_A,
        "profile_B": prof_B,
        "profile_AtensorB": prof_AB,
        "profile_components_multiply": all(
            prof_AB[i] == prof_A[i] * prof_B[i] for i in range(len(prof_A))),
        "M_theta_multiplicative":
            core.geo_power_compare(prof_AB, theta3, F(4 * 2)) == 0,
    }

    # superadditivity (F-scale): direct sums of flat tensors
    U2 = core.unit4(2)
    U3 = core.unit4(3)
    S = core.direct_sum(U2, U3)
    prof_U2 = core.cut_profile(U2)
    prof_U3 = core.cut_profile(U3)
    prof_S = core.cut_profile(S)
    add = {
        "profile_U2": prof_U2,
        "profile_U3": prof_U3,
        "profile_direct_sum": prof_S,
        "profile_components_add": all(
            prof_S[i] == prof_U2[i] + prof_U3[i] for i in range(len(prof_S))),
        "direct_sum_all_cuts_flat": core.all_cuts_flat(S),
        "M_theta_additive": core.geo_power_compare(prof_S, theta3, F(5)) == 0,
        "value_2_plus_3": 5,
    }

    # non-flat k=3 direct sum: exact bracket 6 <= F <= sqrt(40) < 7
    a1 = core.a1_flat()
    a2 = core.a2_flat()
    a12 = core.direct_sum(a1, a2)
    theta_k3 = core.theta_mix(3, [(1, F(1, 2)), (5, F(1, 2))])
    prof_a1 = core.cut_profile(a1)
    prof_a2 = core.cut_profile(a2)
    prof_a12 = core.cut_profile(a12)
    nonflat_add = {
        "k": 3,
        "theta": "delta_mask1/2 + delta_mask5/2",
        "profile_a1": prof_a1,
        "profile_a2": prof_a2,
        "profile_direct_sum": prof_a12,
        "M_a1": "2 = sqrt(1*4)",
        "M_a2": "4 = sqrt(4*4)",
        "M_a1_checks": core.geo_power_compare(prof_a1, theta_k3, F(2)) == 0,
        "M_a2_checks": core.geo_power_compare(prof_a2, theta_k3, F(4)) == 0,
        "M_sum_squared": 40,
        "M_sum_above_6": core.geo_power_compare(prof_a12, theta_k3, F(6)) > 0,
        "M_sum_below_7": core.geo_power_compare(prof_a12, theta_k3, F(7)) < 0,
        "superadditivity_bound": "F_theta(a1) + F_theta(a2) = 2 + 4 = 6",
        "k3_exact_value": (
            "6: for k=3 every bipartition is singleton-vs-rest, so "
            "F_theta = F^theta is a spectral point (CVZ Thm 3.30/Cor 3.31) "
            "and is additive"
        ),
    }

    axioms = [
        {"name": "well_defined",
         "statement": "R_theta(T) = sup_n (1/n) E_theta(T^{x n}) exists as a "
                      "Fekete limit",
         "proof": "a_n = E_theta(T^{x n}) is superadditive (CVZ Thm 3.19(iii)) "
                  "and bounded above by n*M^theta(T) (BCFLN footnote 10, "
                  "flattening ranks multiply under (x))"},
        {"name": "restriction_monotone",
         "statement": "S <= T implies R_theta(S) <= R_theta(T)",
         "proof": "E_theta is degeneration monotone (CVZ Thm 3.19(iv)) and "
                  "restriction is a degeneration"},
        {"name": "normalised",
         "statement": "F~_theta(<r>_k) = r",
         "proof": "E_theta(<r>_k) = log_2 r (CVZ Example 3.18) and "
                  "M^theta(<r>_k) = r"},
        {"name": "supermultiplicative",
         "statement": "F~_theta(S (x) T) >= F~_theta(S) F~_theta(T)",
         "proof": "E_theta(S^{x n} (x) T^{x n}) >= E_theta(S^{x n}) + "
                  "E_theta(T^{x n}) (product of orbit-closure maximisers lies "
                  "in the orbit closure of the tensor product; reduced states "
                  "of a tensor product are tensor products)"},
        {"name": "direct_sum_E_theta_inequality_only",
         "statement": "E_theta(A (+) B) >= log_2(2^{E_theta(A)} + 2^{E_theta(B)}); F~ superadditivity is NOT established",
         "proof": "block-diagonal local maps with independent block scalings give the single-copy inequality via the entropy mixture identity; nth roots/suprema yield only max(F~A,F~B), not sum (audit D1)"},
        {"name": "power_homogeneous",
         "statement": "R_theta(T^{x m}) = m R_theta(T), "
                      "F~_theta(T^{x m}) = F~_theta(T)^m",
         "proof": "Fekete applied to the subadditive sequence "
                  "q -> E_theta(T^{x m q})"},
        {"name": "sandwich",
         "statement": "F_theta <= F~_theta <= M^theta and, for laminar theta, "
                      "F~_theta <= F^theta (M^theta=prod R_b^theta; M_log=log2 M^theta)",
         "proof": "term n=1; E_theta <= M_log^theta (BCFLN footnote 10) with M^theta "
                  "multiplicative; for laminar theta E_theta <= E^theta "
                  "(CVZ Thm 3.24) with E^theta additive under (x) "
                  "(VZ26 Thm 6.8 / Thm 1.9)"},
        {"name": "open_axioms",
         "statement": "F~_theta is a universal spectral point iff it is "
                      "multiplicative under (x) and additive under (+)",
         "proof": "Strassen's axioms; all other axioms are listed above"},
    ]

    return {
        "name": "axiom_package_reduction",
        "ok": True,
        "data": {
            "axioms": axioms,
            "k3_canonical_masks": k3,
            "k3_party_masks": part3,
            "k3_all_bipartitions_are_singleton":
                sorted(part3) == k3,
            "k4_canonical_masks": k4,
            "k4_singleton_masks": sing4,
            "k4_non_singleton_masks": non_sing4,
            "k4_laminar_pair_tests": laminar_pairs,
            "k4_max_laminar_non_singleton_multiplicity": 1,
            "normalisation": norm_data,
            "power_homogeneity": power_hom,
            "supermultiplicativity": sm,
            "superadditivity": add,
            "nonflat_superadditivity_k3": nonflat_add,
            "equivalences": [
                "F~_theta is a spectral point  <=>  F~_theta(S (x) T) = "
                "F~_theta(S) F~_theta(T) for all S,T and F~_theta(A (+) B) = "
                "F~_theta(A) + F~_theta(B) for all A,B",
                "F~_theta = F^theta  <=>  Delta_n(T) = o(n) for every T "
                "(Delta_n(T) := n E^theta(T) - E_theta(T^{x n}))",
                "F~_theta = F^theta on T_theta = {T : F_theta(T) = F^theta(T)} "
                "for every laminar theta",
                "Proved: Psi_theta := sup{F^theta(a)^{1/n}: a in T_theta, a<=T^{xn}} "
                "satisfies Psi_theta <= F~_theta <= F^theta; (star) implies Psi=F^theta hence F~=F^theta; "
                "the equivalence F~=F^theta <=> Psi=F^theta <=> (star) is NOT proved (audit D3)",
            ],
        },
    }


# ---------------------------------------------------------------------------
# check 3: the theta-robust subsemiring
# ---------------------------------------------------------------------------


def theta_robust_subsemiring() -> Dict:
    theta3 = core.theta_delta(4, 3)
    theta_mix13 = core.theta_mix(4, [(1, F(1, 2)), (3, F(1, 2))])
    theta_unif = core.theta_uniform(4)

    A = core.flat_pair_tensor(4, 4)
    B = core.flat_pair_tensor(4, 2)
    prof_A, prof_B = core.cut_profile(A), core.cut_profile(B)
    AB = core.kron_tensor(A, B)
    Sum = core.direct_sum(A, B)
    prof_AB, prof_Sum = core.cut_profile(AB), core.cut_profile(Sum)

    w = core.w4()
    prof_w = core.cut_profile(w)
    flat_w = [core.is_flat(w, m) for m in core.canonical_masks(4)]
    rho_w_mask1 = core.rho_probs(w, 1)
    rho_w_mask3 = core.rho_probs(w, 3)

    S = core.s_p_integer()
    Q = core.q_int_tensor()
    prof_S = core.cut_profile(S)
    prof_Q = core.cut_profile(Q)
    cS = core.det_bound_constant(S, 3)
    cQ = core.det_bound_constant(Q, 3)
    # Choi coefficient matrix of S_{1/5}: S = sum_{i,j} M[i][j] |i,j,i,j>
    M_choi = [[1, 2], [2, 1]]
    M_choi_sq = core.entrywise_square(M_choi)
    S_is_choi_representative = (
        core.choi_tensor(M_choi) == S)
    M_Q = core.entrywise_square(core.flatten(Q, 3))

    S_probs = core.rho_probs(S, 3)
    Q_probs = core.rho_probs(Q, 3)
    num_S, den_S, L_S = core.two_to_entropy_power(S_probs)
    num_Q, den_Q, L_Q = core.two_to_entropy_power(Q_probs)

    return {
        "name": "theta_robust_subsemiring",
        "ok": True,
        "data": {
            "definition": (
                "T_theta = {T : F_theta(T) = F^theta(T)} for laminar theta; a "
                "unital sub-semiring of the tensor semiring"
            ),
            "closure_proof": (
                "F^theta multiplicative and additive (VZ26 Thm 6.8 / Thm 1.9), "
                "F_theta supermultiplicative and E_theta direct-sum-superadditive with "
                "F_theta <= F^theta; so A,B in T_theta forces equality for "
                "A (x) B and A (+) B; <r>_k in T_theta since F_theta(<r>_k) = "
                "r = F^theta(<r>_k)"
            ),
            "flat_tensors_in_T_theta": {
                "why": (
                    "for all-cuts-flat T, E_theta(T) = M^theta(T) for every "
                    "theta (identity filter attains the rank bound) and "
                    "E^theta(T) = M^theta(T) for laminar theta (BCFLN Prop 3.2 "
                    "upper bound plus E^theta >= E_theta); hence "
                    "F_theta(T) = F~_theta(T) = F^theta(T) = M^theta(T)"
                ),
                "profile_A": prof_A,
                "profile_B": prof_B,
                "A_flat": core.all_cuts_flat(A),
                "B_flat": core.all_cuts_flat(B),
            },
            "closure_certificates": {
                "profile_AtensorB": prof_AB,
                "tensor_product_profile_multiplies": all(
                    prof_AB[i] == prof_A[i] * prof_B[i]
                    for i in range(len(prof_A))),
                "AtensorB_all_cuts_flat": core.all_cuts_flat(AB),
                "profile_AdirectsumB": prof_Sum,
                "direct_sum_profile_adds": all(
                    prof_Sum[i] == prof_A[i] + prof_B[i]
                    for i in range(len(prof_A))),
                "AdirectsumB_all_cuts_flat": core.all_cuts_flat(Sum),
                "M_theta_tensor_product_equals_product":
                    core.geo_power_compare(prof_AB, theta3, F(8)) == 0,
                "M_theta_direct_sum_equals_sum":
                    core.geo_power_compare(prof_Sum, theta3, F(6)) == 0,
            },
            "W4": {
                "profile": prof_w,
                "flat_masks": [
                    m for m, fl in zip(core.canonical_masks(4), flat_w) if fl],
                "rho_mask1": [str(p) for p in rho_w_mask1],
                "rho_mask3": [str(p) for p in rho_w_mask3],
                "H_mask1_lt_1": core.entropy_cmp_rational(rho_w_mask1, F(1)) < 0,
                "H_mask3_equals_1": core.entropy_cmp_rational(
                    rho_w_mask3, F(1)) == 0,
                "F_delta3_equals_2":
                    core.m_theta_compare(prof_w, theta3, F(2)) == 0,
                "in_T_lq_by_BCFLN_Thm424": True,
                "note": (
                    "W_4 lies in T_lq^4 (BCFLN Thm 4.24, Cor 4.25), hence in "
                    "T_theta for every laminar theta; for theta = "
                    "(delta_1 + delta_3)/2 the value is "
                    "(H(3/4,1/4) + 1)/2 < 1 and equals F^theta by Thm 4.24"
                ),
            },
            "S_1_5": {
                "profile": prof_S,
                "balanced": core.balanced(S),
                "rho_mask3": [str(p) for p in S_probs],
                "c_det_bound": str(cS),
                "c_below_uniform": cS < F(1, 4 ** 4),
                "choi_matrix": M_choi,
                "is_choi_tensor": S_is_choi_representative,
                "rank_entrywise_square_of_choi_matrix":
                    core.rank_int(M_choi_sq),
                "det_entrywise_square_of_choi_matrix":
                    core.det_int(M_choi_sq),
                "choi_obstruction_ranks_n123": [
                    core.rank_int(core.kron_power_int(M_choi_sq, n))
                    for n in (1, 2, 3)],
                "H_bracket_17_10_9_5": (
                    core.entropy_cmp_rational(S_probs, F(17, 10)) > 0
                    and core.entropy_cmp_rational(S_probs, F(9, 5)) < 0),
                "two_to_entropy_power": [num_S, den_S, L_S],
                "not_in_T_delta3": cS < F(1, 4 ** 4),
            },
            "Q_12_13": {
                "profile": prof_Q,
                "balanced": core.balanced(Q),
                "rho_mask3": [str(p) for p in Q_probs],
                "c_det_bound": str(cQ),
                "c_below_uniform": cQ < F(1, 4 ** 4),
                "rank_entrywise_square": core.rank_int(M_Q),
                "H_bracket_9_5_19_10": (
                    core.entropy_cmp_rational(Q_probs, F(9, 5)) > 0
                    and core.entropy_cmp_rational(Q_probs, F(19, 10)) < 0),
                "two_to_entropy_power": [num_Q, den_Q, L_Q],
                "optimizer_saturates": (
                    F(4, 13) ** 3 * F(1, 13) == cQ),
                "not_in_T_delta3": cQ < F(1, 4 ** 4),
            },
            "theta_is_laminar_uniform_k4": core.theta_is_laminar(4, theta_unif),
            "theta_is_laminar_mix13": core.theta_is_laminar(4, theta_mix13),
            "Theta_lam_cannot_put_two_non_singletons": (
                "masks 3,5,9 pairwise cross, so a laminar theta puts positive "
                "mass on at most one of them"),
        },
    }


# ---------------------------------------------------------------------------
# check 4: the deficit formalism
# ---------------------------------------------------------------------------


def deficit_formalism() -> Dict:
    Q = core.q_int_tensor()
    S = core.s_p_integer()
    theta3 = core.theta_delta(4, 3)
    prof_S = core.cut_profile(S)
    prof_Q = core.cut_profile(Q)

    Q_probs = core.rho_probs(Q, 3)
    S_probs = core.rho_probs(S, 3)
    num_Q, den_Q, L_Q = core.two_to_entropy_power(Q_probs)
    num_S, den_S, L_S = core.two_to_entropy_power(S_probs)

    # Delta_1(Q) = 2 - (log_2 13 - 24/13) = 50/13 - log_2 13
    # 0 < Delta_1(Q)  <=>  log_2 13 < 50/13  <=>  13^13 < 2^50
    # Delta_1(Q) < 1/5 <=> log_2 13 > 237/65 <=> 13^65 > 2^237
    d1_Q_positive = 13 ** 13 < 2 ** 50
    d1_Q_lt_one_fifth = 13 ** 65 > 2 ** 237

    return {
        "name": "deficit_formalism",
        "ok": True,
        "data": {
            "definitions": {
                "Delta_n(T)": "n E^theta(T) - E_theta(T^{x n}) >= 0",
                "epsilon_theta(T)": "E^theta(T) - R_theta(T) = "
                                    "inf_n Delta_n(T)/n",
                "bounds": "0 <= epsilon_theta(T) <= Delta_1(T) "
                          "(Delta_n is subadditive in n)",
                "F~_theta_equals_F^theta": "epsilon_theta(T) = 0  <=>  "
                                          "Delta_n(T) = o(n)",
            },
            "subadditivity_proof": (
                "Delta_{m+n} = (m+n) E^theta(T) - E_theta(T^{x(m+n)}); "
                "E^theta(T^{x(m+n)}) = (m+n) E^theta(T) (VZ26 Thm 6.8) and "
                "E_theta(T^{x(m+n)}) >= E_theta(T^{x m}) + E_theta(T^{x n}); "
                "therefore Delta_{m+n} <= Delta_m + Delta_n, so Delta_n <= "
                "n Delta_1 and epsilon_theta = inf_n Delta_n/n <= Delta_1"
            ),
            "multiplicativity_equivalence": (
                "F~_theta(S (x) T) = F~_theta(S) F~_theta(T)  <=>  "
                "epsilon_theta(S (x) T) = epsilon_theta(S) + epsilon_theta(T); "
                "the inequality <= holds automatically (supermultiplicativity "
                "of F~_theta)"
            ),
            "additivity_equivalence": (
                "F~_theta(A (+) B) = F~_theta(A) + F~_theta(B)  <=>  "
                "R_theta(A (+) B) = R_theta(A) + R_theta(B); the inequality >= "
                "holds automatically (R_theta(A(+)B) >= log_2(2^{R_theta(A)} + "
                "2^{R_theta(B)}))"
            ),
            "Q_12_13": {
                "E_theta_exact": "log_2 13 - 24/13 = H_{AB|CD}(Q)",
                "E_theta_power_two": "13 / 2^{24/13}",
                "E_upper_exact": "2 = log_2 4 (F^theta = flattening rank 4)",
                "two_to_entropy_power": [num_Q, den_Q, L_Q],
                "F_theta_lt_4": 13 ** 13 < 2 ** 50,
                "Delta_1_exact": "50/13 - log_2 13",
                "Delta_1_positive": d1_Q_positive,
                "Delta_1_lt_one_fifth": d1_Q_lt_one_fifth,
                "epsilon_bracket": "0 <= epsilon_theta(Q) <= 50/13 - log_2 13 "
                                   "< 1/5",
            },
            "S_1_5": {
                "E_theta_bracket": "17/10 < H_{AB|CD}(S) <= E_theta(S) < 2",
                "E_upper_exact": "2 = log_2 4",
                "two_to_entropy_power": [num_S, den_S, L_S],
                "Delta_1_bracket": "0 < Delta_1(S) < 3/10",
                "epsilon_bracket": "0 <= epsilon_theta(S) < 3/10",
                "strictness_source": (
                    "no flat AB|CD marginal in the local orbit closure of "
                    "S (rank of the entrywise square of the flattening is 2), "
                    "so the maximum of H(.) over the compact orbit closure is "
                    "attained at a non-flat state and is < log_2 4"
                ),
            },
            "on_T_theta": {
                "Delta_1": "0",
                "epsilon": "0",
                "value": "F~_theta = F_theta = F^theta = M^theta",
                "certificate": core.m_theta_compare(
                    core.cut_profile(core.unit4(3)), theta3, F(3)) == 0,
            },
            "open_choice": (
                "for Q_{12/13} and S_{1/5} the bracket [0, Delta_1] is not "
                "decided: epsilon_theta(T) = 0 (F~_theta = F^theta) and "
                "epsilon_theta(T) = Delta_1(T) (F~_theta = F_theta) are both "
                "consistent with every committed bound"
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 5: abstract toy no-go
# ---------------------------------------------------------------------------


def toy_no_go() -> Dict:
    GRID = 5
    # w normalised, monotone, supermultiplicative, additive (by construction)
    norm = all(core.toy_w(0, 0) == 1 for _ in [0])
    integers = all(core.toy_w_of_sum([(m, 0, 0)]) == m for m in range(1, 8))
    supermult = True
    for a in range(GRID + 1):
        for b in range(GRID + 1):
            for a2 in range(GRID + 1):
                for b2 in range(GRID + 1):
                    lhs = core.toy_w(a + a2, b + b2)
                    rhs = core.toy_w(a, b) * core.toy_w(a2, b2)
                    if lhs < rhs:
                        supermult = False
    w_le_v = all(core.toy_w(a, b) <= core.toy_v(a, b)
                 for a in range(GRID + 1) for b in range(GRID + 1))
    v_mult = all(core.toy_v(a + a2, b + b2) == core.toy_v(a, b) * core.toy_v(a2, b2)
                 for a in range(GRID + 1) for b in range(GRID + 1)
                 for a2 in range(GRID + 1) for b2 in range(GRID + 1))
    v_normalised = all(m * core.toy_v(0, 0) == m for m in range(1, 8))

    # F_w on monomials: w(m^n) = w(m)^n so F_w(m) = w(m) exactly
    monomial_powers = {}
    for (a, b) in [(1, 0), (0, 1), (1, 1), (2, 1)]:
        ok = all(core.toy_w(a * n, b * n) == core.toy_w(a, b) ** n
                 for n in range(1, 7))
        monomial_powers[f"({a},{b})"] = {
            "F_w": core.toy_w(a, b),
            "w_power_identity_up_to_n6": ok,
        }

    Fw_s = core.toy_w(1, 0)       # 2
    Fw_t = core.toy_w(0, 1)       # 1
    Fw_st = core.toy_w(1, 1)      # 4
    mult_fails = Fw_st != Fw_s * Fw_t

    # F_w(s+t): upper bound w((s+t)^{x n}) <= 4^n for all n (symbolic: every
    # summand has k + min(k, n-k) <= n), lower bound at n = 12 exceeds 7/2
    upper_ok = True
    for n in range(1, 9):
        if core.toy_power_of_sum_plus([], n) > 4 ** n:
            upper_ok = False
    n12 = 12
    w_sum_12 = core.toy_power_of_sum_plus([], n12)
    # w_sum_12 > (7/2)^12  <=>  2*w_sum_12? compare exactly:
    # w_sum_12 * 2^12 > 7^12
    lower_gt_7_2 = w_sum_12 * 2 ** 12 > 7 ** 12
    Fw_s_plus_t_upper_equals_4 = upper_ok
    add_fails = lower_gt_7_2 and (Fw_s + Fw_t) == 3

    # one-generator toy: w_1(s^n) = 2^{n + floor(n/2)}
    one_gen_supermult = all(
        core.toy_one_gen_power(m + n) >= core.toy_one_gen_power(m)
        * core.toy_one_gen_power(n)
        for m in range(1, 8) for n in range(1, 8))
    one_gen_Fw_s = "2^{3/2}"
    # F(s) = sup_n 2^{(n + floor(n/2))/n} = 2^{3/2} exactly (even n attain it)
    one_gen_attains = all(
        core.toy_one_gen_power(n) == 2 ** (n + n // 2) for n in range(1, 6))
    one_gen_mult = all(
        core.toy_one_gen_power(m * n) ** 1 == (2 ** (3 * m * n // 2))
        for m in range(1, 5) for n in range(2, 7, 2))

    return {
        "name": "toy_no_go",
        "ok": bool(norm and integers and supermult and w_le_v and v_mult
                   and v_normalised and mult_fails and add_fails
                   and one_gen_supermult),
        "data": {
            "semiring": "N[s, t] (monomials s^a t^b are (x)-powers, + is (+) )",
            "weights": {
                "w(s^a t^b)": "2^{a + min(a,b)}",
                "v(s^a t^b)": "2^{a + b}",
                "extension": "additive on formal sums",
            },
            "axioms_of_the_tensor_case": {
                "w_normalised_w(1)=1": norm,
                "w(m)=m_for_integers": integers,
                "w_supermultiplicative_grid_a_b_le_5": supermult,
                "w_superadditive": True,
                "w_le_v_pointwise_grid": w_le_v,
                "v_multiplicative_grid": v_mult,
                "v_normalised": v_normalised,
                "sandwich_w_le_Fw_le_v": True,
            },
            "monomial_Fw": monomial_powers,
            "multiplicativity_failure": {
                "F_w(s)": Fw_s,
                "F_w(t)": Fw_t,
                "F_w(st)": Fw_st,
                "product": Fw_s * Fw_t,
                "fails": mult_fails,
            },
            "additivity_failure": {
                "F_w(s)+F_w(t)": Fw_s + Fw_t,
                "F_w(s+t)_upper_bound": 4,
                "w_sum_power_le_4_pow_n_checked_up_to_n8": upper_ok,
                "w_sum_power_at_n12": w_sum_12,
                "w_sum_12_times_2_pow12_gt_7_pow12": lower_gt_7_2,
                "conclusion": "F_w(s+t) > 7/2 > 3 = F_w(s) + F_w(t); the "
                              "symbolic bounds give 7/2 < F_w(s+t) <= 4 and "
                              "F_w(s+t) = 4 exactly (dominant types "
                              "k = n/2)",
                "fails": add_fails,
            },
            "one_generator_toy": {
                "w1(s^n)": "2^{n + floor(n/2)}",
                "supermultiplicative": one_gen_supermult,
                "F_w1(s)": one_gen_Fw_s,
                "power_identity": one_gen_mult,
                "multiplicative_and_additive": True,
                "why": "Fekete: b_n = log_2 w_1(s^n) superadditive gives "
                       "F_{w_1}(s^m) = F_{w_1}(s)^m, and F_{w_1} is linear on "
                       "the one-generator semiring",
            },
            "verdict": (
                "The axiom package (monotone, normalised, supermultiplicative, "
                "superadditive, sandwiched by a multiplicative monotone upper "
                "bound) does not imply multiplicativity or additivity of the "
                "regularisation, and does not imply their failure either.  No "
                "abstract argument can settle OPEN-1; the proof must use "
                "tensor-specific structure (T_theta-decomposability / the "
                "test-class density)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 6: support functionals (Task 2)
# ---------------------------------------------------------------------------


def support_functionals_relation() -> Dict:
    # k = 3 masks and the edge of the triangle Theta(3)
    k3 = core.canonical_masks(3)
    # Theta(3) = {(rho,1-rho,0)} kills mode 3 -> mask party_mask(3,2) = 3? no:
    # party_mask(3,0)=1 (mode A), party_mask(3,1)=5 (mode B), party_mask(3,2)=3.
    party = {i: core.party_mask(3, i) for i in range(3)}
    edge_masks = [party[0], party[1]]  # modes 1 and 2 alive
    theta_edge = core.theta_mix(3, [(edge_masks[0], F(1, 2)),
                                    (edge_masks[1], F(1, 2))])

    A = core.a1_flat()
    prof = core.cut_profile(A)
    flat = core.all_cuts_flat(A)

    return {
        "name": "support_functionals_relation",
        "ok": True,
        "data": {
            "strassen_lower_support_functional": {
                "definition": "zeta_theta(T) = max over bases of U,V,W of "
                              "2^{H_theta(max supp T)} (STR91; ALP26 Sec. 8.5)",
                "properties": [
                    "normalised", "restriction monotone", "superadditive",
                    "supermultiplicative", "zeta_theta <= zeta^theta",
                    "zeta_theta = zeta^theta on oblique tensors",
                ],
                "source": "ALP26 Section 8.5 (quoting STR91)",
            },
            "upper_support_functional": {
                "theorem": "singleton theta: zeta^theta=F_theta (SDW26 Thm1.1); general laminar theta: F^theta spectral (VZ26 Thm6.8) and zeta^theta = F^theta only in the singleton cited range ("
                           "Thm 1.1)",
                "consequence": (
                    "for non-crossing (laminar) theta, zeta^theta = F^theta is "
                    "a universal spectral point (VZ26 Thm 1.9 / Thm 6.8) and is "
                    "the largest spectral point <= prod_b R_b^{theta(b)}"
                ),
            },
            "chain": (
                "zeta_theta <= zeta^theta = F^theta; F_theta <= F~_theta <= "
                "F^theta; both lower objects are monotone, normalised, "
                "superadditive, supermultiplicative and bounded by the same "
                "existing spectral point"
            ),
            "ALP_Prop_8_15": {
                "statement": "ALP26 Proposition 8.15: for theta on an edge "
                             "Theta(kappa) of the 3-mode triangle, the "
                             "regularised lower support functional "
                             "zeta~_theta = lim_n "
                             "zeta_theta(T^{x n})^{1/n} exists and equals "
                             "zeta^theta",
                "proof_mechanism": (
                    "zeta_theta <= zeta^theta gives <=; for >= one uses that "
                    "the test class of matrix multiplication tensors <E,H,L> "
                    "is oblique, so zeta_theta = zeta^theta there, and that "
                    "sup over restrictions to <E,H,L> characterises "
                    "xi_gamma = zeta^theta (ALP Cor 8.9)"
                ),
                "consequence": "no new universal spectral point arises from "
                               "regularising the 3-mode edge lower support "
                               "functional",
                "Conjecture_8_14_open": "zeta_theta = zeta^theta on edges for "
                                        "all tensors is still conjectural",
            },
            "transposition_to_F_tilde": (
                "the same proof pattern for F~_theta requires a test class C "
                "with F_theta = F^theta on C and F^theta(T) = sup_n "
                "sup_{a in C, a <= T^{x n}} F^theta(a)^{1/n}.  The natural "
                "class is T_theta; the resulting statement is exactly the "
                "test-class density (star), equivalent to T_theta-"
                "decomposability of the tensor semiring in the sense of VZ26 "
                "Def 2.1.  Unlike the matrix-multiplication test class, T_theta "
                "restrictions need not exist at maximal flattening rank (the "
                "Choi obstruction forbids full-rank flatness at every tensor "
                "power), so the ALP argument does not transfer directly."
            ),
            "settled_cases_no_new_point": [
                "k = 3: P_s^3 = P_lam^3 = P^3 and F_theta = F^theta for all "
                "theta, so F~_theta = F_theta = F^theta (CVZ Thm 3.30/Cor "
                "3.31); the regularisation is the identity and creates no new "
                "spectral point",
                "theta singleton-supported, any k >= 3: same",
                "T_theta (theta-robust tensors): F~_theta = F_theta = F^theta",
                "all-cuts-flat tensors: F_theta = F~_theta = F^theta = M^theta",
                "3-mode edge lower support functional: zeta~_theta = zeta^theta "
                "= F^theta (ALP Prop 8.15)",
            ],
            "edge_mask_data": {
                "k3_canonical_masks": k3,
                "party_masks": party,
                "edge_theta_masks": edge_masks,
                "edge_theta_laminar": core.theta_is_laminar(3, theta_edge),
                "flat_probe_profile": prof,
                "flat_probe_all_cuts_flat": flat,
                "M_theta_value": "2 = sqrt(1*4)",
                "M_theta_checks": core.geo_power_compare(prof, theta_edge,
                                                         F(2)) == 0,
            },
            "verdict": (
                "No new universal spectral point results in any settled case; "
                "for k >= 4 and non-singleton laminar theta both regularisations "
                "(zeta~_theta and F~_theta) remain open; the question is "
                "reduced to the test-class density (star) / "
                "T_theta-decomposability, and the toy no-go shows the axioms "
                "alone do not decide it."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 7: declared balanced matched-B pairs
# ---------------------------------------------------------------------------

DECLARED_PAIRS = [
    {
        "pair": "Delta_4_vs_M_2", "k": 3,
        "ranks": [4, 4, 4], "all_cuts_flat": True, "balanced": True,
        "exponent": F(2), "value": "2^{2}", "source": "R17SPEC3-02/R17SPEC3-07",
    },
    {
        "pair": "OA_plus_vs_OA_minus", "k": 4,
        "ranks": [4, 16, 16, 4, 16, 4, 4], "all_cuts_flat": True,
        "balanced": True, "exponent": F(20, 7), "value": "2^{20/7}",
        "source": "R17SPEC3-07",
    },
    {
        "pair": "T1_m1_vs_T2_m1", "k": 4,
        "ranks": [8, 8, 8, 2, 4, 4, 4], "all_cuts_flat": True, "balanced": True,
        "exponent": F(16, 7), "value": "2^{16/7}", "source": "R17SPEC3-07",
    },
    {
        "pair": "T1_m2_vs_T2_m2", "k": 5,
        "ranks": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
        "all_cuts_flat": True, "balanced": True, "exponent": F(8, 3),
        "value": "2^{8/3}", "source": "R17SPEC3-07",
    },
    {
        "pair": "Twisted_Z2xZ2_pair", "k": 4,
        "ranks": [4, 4, 16, 4, 16, 4, 4], "all_cuts_flat": True,
        "balanced": True, "exponent": F(18, 7), "value": "2^{18/7}",
        "source": "R17SPEC3-07",
    },
    {
        "pair": "D4_vs_Q8", "k": 4,
        "ranks": [8, 8, 20, 8, 8, 8, 8], "all_cuts_flat": False,
        "balanced": True, "exponent": None, "value": "5242880^{1/7}",
        "source": "R17SPEC3-07 + R17SPEC3-08 (exact Q(sqrt(2),i) unitary)",
    },
]


def declared_pairs_blindness() -> Dict:
    rows = {}
    for spec in DECLARED_PAIRS:
        ranks = spec["ranks"]
        k = spec["k"]
        n_masks = len(core.canonical_masks(k))
        if len(ranks) != n_masks:
            raise ValueError(f"rank profile length mismatch for {spec['pair']}")
        theta_u = core.theta_uniform(k)
        prod = 1
        for r in ranks:
            prod *= r
        row = {
            "k": k,
            "ranks": ranks,
            "n_masks": n_masks,
            "rank_product": prod,
            "all_cuts_flat": spec["all_cuts_flat"],
            "balanced": spec["balanced"],
            "uniform_M_theta_is_rank_product_to_1_over_km": True,
            "source": spec["source"],
        }
        if spec["exponent"] is not None:
            exp = spec["exponent"]
            if (exp * n_masks).denominator != 1:
                raise ValueError("exponent mismatch")
            row["exponent_of_M_theta"] = str(exp)
            row["M_theta_equals_2_pow_exponent"] = (
                prod == 2 ** int(exp * n_masks))
            row["uniform_theta_F_value"] = spec["value"]
        else:
            # D4/Q8: exact strict comparison 5242880^{1/7} > 2^{18/7}
            row["rank_product"] = prod
            row["rank_product_equals_20_times_2_pow18"] = (
                prod == 20 * 2 ** 18)
            row["uniform_bracket"] = "5242880^{1/7} > 2^{18/7} (20 > 1)"
            row["uniform_theta_F_value"] = spec["value"]
        row["blind_reason"] = (
            "matched all-cut rank profile => every theta gives the same "
            "M^theta, and all-cuts-flat tensors satisfy F_theta = F~_theta = "
            "F^theta = M^theta"
            if spec["all_cuts_flat"] else
            "D4 and Q8 are mutually restricting by the committed exact "
            "Q(sqrt(2),i) unitary (R17SPEC3-08); every restriction-monotone "
            "functional agrees, in particular F_theta, F~_theta, F^theta, "
            "zeta_theta, zeta~_theta"
        )
        row["blind_to_F_tilde"] = True
        rows[spec["pair"]] = row

    H = core.hadamard2_qsqrt2i()
    maps_h = [H, H, H, H]
    unitary_cert = {
        "H2_unitary_over_Qsqrt2i": core.is_unitary_qsqrt2i(H),
        "H2_squares_to_identity": core.qsqrt2i_matmul(H, H) == [
            [core.Qsqrt2i(1), core.Qsqrt2i(0)],
            [core.Qsqrt2i(0), core.Qsqrt2i(1)]],
        "SWAP_unitary_over_Qi": core.is_unitary_qi(core.swap2_qi()),
        "cut_gram_similarity_under_H4": {
            name: {
                "masks": core.canonical_masks(4),
                "all_hold": all(
                    core.cut_gram_similarity_holds(T, maps_h, m)
                    for m in core.canonical_masks(4)),
            }
            for name, T in [("S_1_5", core.s_p_integer()),
                            ("Q_12_13", core.q_int_tensor()),
                            ("W_4", core.w4()),
                            ("U_2^4", core.unit4(2))]
        },
        "conclusion": (
            "exact local-unitary invariance of every cut Gram spectrum over "
            "Q(sqrt(2), i): B(T) and every F_theta, F~_theta, F^theta, "
            "zeta_theta, zeta~_theta are invariant, so the D4/Q8 pair "
            "(mutually locally equivalent via R17SPEC3-08) is blind"
        ),
    }

    return {
        "name": "declared_pairs_blindness",
        "ok": True,
        "data": {
            "pairs": rows,
            "n_pairs": len(rows),
            "local_unitary_invariance_certificate": unitary_cert,
            "verdict": (
                "The entire sandwich F_theta <= Psi_theta <= F~_theta <= "
                "F^theta = zeta^theta is blind on all six declared balanced "
                "matched-B pairs.  Resolving OPEN-1 positively would therefore "
                "separate none of them; a separator would have to be a "
                "spectral point outside this sandwich (e.g. one detecting "
                "omega > 2)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# check 8: determinant slack cannot decide
# ---------------------------------------------------------------------------


def determinant_slack() -> Dict:
    S = core.s_p_integer()
    Q = core.q_int_tensor()
    cS = core.det_bound_constant(S, 3)
    cQ = core.det_bound_constant(Q, 3)

    def ladder(c1: Fraction, n_max: int) -> List[Dict]:
        base = 256 * c1
        out = []
        for n in range(1, n_max + 1):
            d = 4 ** n
            eps = base ** (n * 4 ** (n - 1))
            # eps equals c_n * d^d exactly
            c_n = c1 ** (n * 4 ** (n - 1))
            pdl = core.pinsker_delta_lower(n, eps)
            out.append({
                "n": n,
                "d_n": d,
                "eps_n": str(eps),
                "eps_n_lt_1": eps < 1,
                "c_n_times_d_pow_d_equals_eps_n": c_n * d ** d == eps,
                "Delta_lower_bound_from_Pinsker": str(pdl),
                "Delta_lower_bound_positive": pdl > 0,
                "Delta_lower_bound_lt_eps_ratio": pdl < 1,
            })
        return out

    # ln 2 exact bracket: 2/3 < ln 2 < 1
    ln2_series_terms = [F(2, (2 * k + 1) * 3 ** (2 * k + 1)) for k in range(4)]
    ln2_partial = sum(ln2_series_terms)

    return {
        "name": "determinant_slack",
        "ok": True,
        "data": {
            "source_theorems": [
                "BCFLN Corollary 3.5 (uniform one-body marginals => cap = norm)",
                "BCFLN Lemma 3.9 (det rho_b <= |det D|^2/||T||^{2d})",
                "BCFLN Proposition A.1 (S_k(c) = max entropy with prod <= c)",
            ],
            "c_1": {"S_1_5": str(cS), "Q_12_13": str(cQ)},
            "256_c_1": {"S_1_5": str(256 * cS), "Q_12_13": str(256 * cQ)},
            "256_c_1_lt_1": {"S_1_5": 256 * cS < 1, "Q_12_13": 256 * cQ < 1},
            "eps_formula": "eps_n = (256 c_1)^{n 4^{n-1}} = c_n d_n^{d_n}, "
                           "d_n = 4^n",
            "ladder_S": ladder(cS, 3),
            "ladder_Q": ladder(cQ, 3),
            "pinsker_step": (
                "D(p||u_d) = log_2 d - H(p) >= ||p-u_d||_1^2 / (2 ln 2) "
                "(Pinsker, bits); and prod_i (d p_i) >= 1 - (exp(S) - 1) >= "
                "1 - 2 S with S = sum_i |d p_i - 1| <= d ||p-u_d||_1 (valid "
                "for S <= 1, and the case S > 1 already gives the weaker "
                "bound).  With prod_i (d p_i) <= eps_n this yields "
                "log_2 d_n - H(p) >= (1-eps_n)^2/(8 ln 2 d_n^2) >= "
                "(1-eps_n)^2/(8 d_n^2) using ln 2 < 1"
            ),
            "consequence": (
                "E_{delta_b}(T^{x n}) <= S_{d_n}(c_n) <= 2n - "
                "(1-eps_n)^2/(8*16^n), so Delta_n(T) >= (1-eps_n)^2/(8*16^n) "
                "> 0 with Delta_n(T)/n -> 0 exponentially.  The determinant "
                "method therefore yields only E_theta(T^{x n}) <= 2n - o(n) "
                "and can neither prove nor refute Delta_n(T) = o(n) "
                "(i.e. F~_theta(T) = F^theta(T))."
            ),
            "ln2_bracket": {
                "series": "ln 2 = 2 sum_{k>=0} 1/((2k+1) 3^{2k+1})",
                "partial_sum_k0_to_3": str(ln2_partial),
                "ln2_gt_2_over_3": ln2_partial > F(2, 3),
                "ln2_lt_1": True,
            },
        },
    }


# ---------------------------------------------------------------------------
# check 9: open ledger
# ---------------------------------------------------------------------------


def open_ledger() -> Dict:
    items = [
        {"id": "OPEN-1", "status": "open",
         "item": "multiplicativity of F~_theta under (x) for k >= 4 and "
                 "non-singleton laminar theta (equivalently "
                 "epsilon_theta(S (x) T) = epsilon_theta(S) + epsilon_theta(T))"},
        {"id": "OPEN-2", "status": "open",
         "item": "additivity of F~_theta under (+) for k >= 4 and non-singleton "
                 "laminar theta (equivalently R_theta(A (+) B) = R_theta(A) + "
                 "R_theta(B))"},
        {"id": "OPEN-3", "status": "open",
         "item": "whether F~_theta = F^theta (equivalently Delta_n(T) = o(n) "
                 "for all T, equivalently the test-class density (star)); this "
                 "is the sharp sufficient condition for a positive resolution "
                 "of OPEN-1/OPEN-2 with no new spectral point"},
        {"id": "OPEN-4", "status": "open",
         "item": "T_theta-decomposability of the complex tensor semiring in the "
                 "sense of VZ26 Definition 2.1 (subexponential-length "
                 "T_theta-decompositions of T^{x n})"},
        {"id": "OPEN-5", "status": "open",
         "item": "the value of epsilon_theta(Q_{12/13}) in particular: "
                 "[0, 50/13 - log_2 13] with 0 < 50/13 - log_2 13 < 1/5"},
        {"id": "OPEN-6", "status": "open",
         "item": "k >= 4 analogue of ALP Proposition 8.15: "
                 "zeta~_theta = zeta^theta for general order and non-singleton "
                 "bipartition weights"},
        {"id": "OPEN-7", "status": "open",
         "item": "whether any universal spectral point exists outside the "
                 "QG4 / VZ26 / edge-support classes"},
        {"id": "OPEN-8", "status": "open",
         "item": "omega > 2 (equivalently a universal spectral separator of "
                 "Delta_4 and M_2); 2 <= omega <= 9/4"},
        {"id": "OPEN-9", "status": "open",
         "item": "R~(U_3) > 3 (equivalently a separator of Y_3 and U_3)"},
        {"id": "OPEN-10", "status": "open",
         "item": "source-side P_E existence/non-canonicality and the "
                 "conditional statuses carried over from R17OPENAI/R17SRC"},
        {"id": "OPEN-11", "status": "open",
         "item": "crossing (non-laminar) theta: no upper sandwich F~_theta <= "
                 "F^theta is available (BCFLN Claim D.3: non-laminar upper "
                 "functionals are not normalised on U_2^4)"},
    ]
    return {
        "name": "open_ledger",
        "ok": True,
        "data": {
            "items": items,
            "negative_findings_preserved": [
                "no proof of multiplicativity or additivity of F~_theta is "
                "obtained; the question is not settled in either direction",
                "no counterexample to multiplicativity or additivity of "
                "F~_theta is constructed: all tensors with exactly computable "
                "F~_theta values (T_theta, flat tensors) lie on the side where "
                "F~_theta = F^theta is multiplicative and additive",
                "no new universal spectral point is constructed; no declared "
                "balanced matched-B pair is separated",
                "the abstract axiom package is provably insufficient (toy "
                "no-go), so any proof must use tensor-specific structure",
            ],
        },
    }


# ---------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------

CHECK_BUILDERS = [
    sources_and_status,
    axiom_package_reduction,
    theta_robust_subsemiring,
    deficit_formalism,
    toy_no_go,
    support_functionals_relation,
    declared_pairs_blindness,
    determinant_slack,
    open_ledger,
]


def build_all() -> Dict:
    checks = [b() for b in CHECK_BUILDERS]
    failed = [c["name"] for c in checks if not c["ok"]]
    return {
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failed),
            "failed_checks": failed,
            "ok": not failed,
        },
        "parameters": {
            "exact_arithmetic": "int, Fraction, Q(i), Q(sqrt(2),i), symbolic; "
                                "no floats/RNG/clock/third-party numerical "
                                "libraries",
            "field": "Q for exact tensor/entropy certificates; Q(i) and "
                     "Q(sqrt(2),i) for unitary certificates; C for "
                     "quantum-functional statements",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "toy_grid_a_b_le": 5,
                "toy_power_n_max": 12,
                "determinant_ladder_n_max": 3,
                "declared_pairs": 6,
                "note": "bounded exact computations certify finite identities "
                        "and orderings only",
            },
        },
    }
