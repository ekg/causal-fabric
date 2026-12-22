"""Exact verification and report assembly for Round 6 lane 9."""

from __future__ import annotations

from fractions import Fraction

from .analysis import (
    first_order_causal_analysis,
    generator_lower_bound,
    min_generator_bounds,
    pair_joint_matrix,
    reset_hmm_from_factorization,
    validate_stochastic_factorization,
)
from .exact import (
    ceil_log2,
    entropy_bits_rounded,
    entropy_cmp,
    matrix_multiply,
    nonzero_minor_2x2,
    rank,
    stationary_distribution,
    validate_distribution,
)
from .families import (
    expected_uniform_reset_P,
    round5b_reset_data,
    uniform_reset_family,
)
from .hmm import (
    EdgeHMM,
    causal_state_analysis,
    output_word_distribution,
    output_word_prob,
    processes_equal_all_horizons,
    reachable_beliefs,
    symbol_probabilities,
    validate_hmm,
)


def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    if isinstance(obj, float):
        return round(obj, 12)
    return obj


def _check(checks: dict, name: str, condition: bool) -> None:
    checks[name] = bool(condition)
    if not condition:
        raise AssertionError(f"check failed: {name}")


def verify_uniform_family(q: int) -> dict:
    fam = uniform_reset_family(q)
    checks: dict[str, bool] = {}
    validate_distribution(fam.m0, "m0")
    validate_distribution(fam.m1, "m1")
    for o in range(q):
        validate_distribution(fam.posteriors[o], f"posterior[{o}]")
    _check(checks, "emission_rows_stochastic", sum(fam.m0) == 1 and sum(fam.m1) == 1)
    _check(checks, "emission_rows_positive", all(x > 0 for x in fam.m0 + fam.m1))
    _check(
        checks,
        "posteriors_distinct_interior",
        all(0 < a < 1 for a, _ in fam.posteriors)
        and len(set(fam.posteriors)) == q,
    )
    _check(checks, "row_sums_one", all(sum(row) == 1 for row in fam.P))
    _check(checks, "col_sums_one", all(sum(fam.P[i][j] for i in range(q)) == 1 for j in range(q)))
    _check(checks, "P_positive", all(x > 0 for row in fam.P for x in row))
    _check(checks, "P_equals_closed_form", [list(r) for r in fam.P] == expected_uniform_reset_P(q))
    _check(
        checks,
        "P_equals_VM",
        matrix_multiply(fam.V, fam.M) == [list(row) for row in fam.P],
    )
    _check(checks, "validate_factorization_dim2", validate_stochastic_factorization(fam.P, fam.V, fam.M) == 2)
    _check(checks, "rank_V_2", rank(fam.V) == 2)
    _check(checks, "rank_M_2", rank(fam.M) == 2)
    _check(checks, "rank_P_2", rank(fam.P) == 2)
    _check(checks, "rank_pair_matrix_2", rank(pair_joint_matrix(fam.P, fam.stationary)) == 2)
    minor = nonzero_minor_2x2(fam.P)
    _check(checks, "nonzero_2x2_minor_present", minor is not None and minor[4] != 0)
    _check(checks, "distinct_rows_q", len({tuple(row) for row in fam.P}) == q)
    _check(
        checks,
        "uniform_stationary",
        all(
            sum(fam.stationary[i] * fam.P[i][j] for i in range(q)) == fam.stationary[j]
            for j in range(q)
        ),
    )
    _check(checks, "stationary_solver_matches", stationary_distribution(fam.P) == list(fam.stationary))

    hidden_Q = matrix_multiply(fam.M, fam.V)
    hidden_pi = stationary_distribution(hidden_Q)
    _check(checks, "hidden_stationary_half_half", hidden_pi == [Fraction(1, 2), Fraction(1, 2)])
    validate_hmm(fam.reset_hmm)
    validate_hmm(fam.observed_chain_hmm)
    _check(checks, "reset_hmm_validates", True)
    _check(
        checks,
        "reset_output_pair_matches_P",
        all(
            output_word_prob(fam.reset_hmm, (o, op)) == fam.stationary[o] * fam.P[o][op]
            for o in range(q)
            for op in range(q)
        ),
    )
    _check(
        checks,
        "observed_chain_output_pair_matches_P",
        all(
            output_word_prob(fam.observed_chain_hmm, (o, op))
            == fam.stationary[o] * fam.P[o][op]
            for o in range(q)
            for op in range(q)
        ),
    )
    causal = first_order_causal_analysis(fam.P, fam.stationary)
    _check(checks, "first_order_causal_count_q", causal["causal_state_count"] == q)
    _check(
        checks,
        "first_order_class_masses_uniform",
        causal["class_masses"] == tuple(Fraction(1, q) for _ in range(q)),
    )
    bounds = min_generator_bounds(fam.P, fam.stationary, factorization=(fam.V, fam.M))
    _check(checks, "rank_lower_bound_2", bounds["lower_bound_states"] == 2)
    _check(checks, "factor_upper_bound_2", bounds["upper_bound_states"] == 2)
    _check(checks, "exact_min_states_2", bounds["exact_min_states"] == 2)

    hidden_dist = (Fraction(1, 2), Fraction(1, 2))
    c_mu_dist = tuple(Fraction(1, q) for _ in range(q))
    cmp_cmu_hidden = entropy_cmp(c_mu_dist, hidden_dist)
    _check(checks, "c_mu_vs_hidden_ordering", cmp_cmu_hidden == (0 if q == 2 else 1))
    return {
        "q": q,
        "all_checks_pass": all(checks.values()),
        "checks": checks,
        "rank_V": rank(fam.V),
        "rank_M": rank(fam.M),
        "rank_P": rank(fam.P),
        "rank_pair_matrix": rank(pair_joint_matrix(fam.P, fam.stationary)),
        "nonzero_2x2_minor": {
            "rows": [minor[0], minor[1]],
            "cols": [minor[2], minor[3]],
            "det": minor[4],
        }
        if minor
        else None,
        "distinct_rows": len({tuple(row) for row in fam.P}),
        "causal_state_count": causal["causal_state_count"],
        "min_generator_states": bounds["exact_min_states"],
        "lower_bound_states": bounds["lower_bound_states"],
        "upper_bound_states": bounds["upper_bound_states"],
        "c_mu_distribution": c_mu_dist,
        "c_mu_bits_rounded": entropy_bits_rounded(c_mu_dist),
        "hidden_distribution": hidden_dist,
        "hidden_entropy_bits_rounded": entropy_bits_rounded(hidden_dist),
        "entropy_cmp_c_mu_vs_hidden_2state": cmp_cmu_hidden,
        "causal_persistent_bits": ceil_log2(q),
        "generator_persistent_bits": ceil_log2(2),
        "q_over_min_generator_states": Fraction(q, 2),
    }


def verify_beliefs(q: int) -> dict:
    fam = uniform_reset_family(q)
    analysis = causal_state_analysis(fam.reset_hmm)
    expected_reachable = q + (1 if q % 2 == 0 else 0)
    masses = sorted(analysis["class_masses"])
    uniform_masses = [Fraction(1, q)] * q
    prior = (Fraction(1, 2), Fraction(1, 2))
    reachable = analysis["reachable_beliefs"]
    weights = analysis["stationary_belief_weights"]
    prior_in_reachable = prior in reachable
    prior_weight = weights[reachable.index(prior)] if prior_in_reachable else Fraction(0)
    odd = q % 2 == 1
    checks = {
        "reachable_count": analysis["reachable_belief_count"] == expected_reachable,
        "recurrent_count_q": analysis["recurrent_belief_count"] == q,
        "causal_count_q": analysis["causal_state_count"] == q,
        "class_masses_uniform": masses == [Fraction(1, q)] * q,
        "prior_is_reachable_initial_belief": prior_in_reachable,
        "prior_recurrent_iff_odd": (prior_weight > 0) == odd,
        "prior_weight_expected": prior_weight
        == (Fraction(1, q) if odd else Fraction(0)),
    }
    if not all(checks.values()):
        raise AssertionError(f"belief checks failed for q={q}: {checks}")
    return {
        "q": q,
        "reachable_belief_count": analysis["reachable_belief_count"],
        "recurrent_belief_count": analysis["recurrent_belief_count"],
        "causal_state_count": analysis["causal_state_count"],
        "observable_span_dim": analysis["observable_span_dim"],
        "class_masses": masses,
        "initial_prior_is_reset_belief": prior_weight > 0,
        "initial_prior_stationary_weight": prior_weight,
        "all_checks_pass": True,
    }


def verify_equality(q: int, max_length: int = 3) -> dict:
    fam = uniform_reset_family(q)
    equal, span_dim = processes_equal_all_horizons(
        fam.reset_hmm,
        fam.reset_hmm.initial,
        fam.observed_chain_hmm,
        fam.stationary,
    )
    mismatches = 0
    for length in range(1, max_length + 1):
        d1 = output_word_distribution(fam.reset_hmm, length)
        d2 = output_word_distribution(fam.observed_chain_hmm, length)
        keys = set(d1) | set(d2)
        mismatches += sum(
            1 for w in keys if d1.get(w, Fraction(0)) != d2.get(w, Fraction(0))
        )
    if not equal or mismatches:
        raise AssertionError(f"equality check failed for q={q}")
    return {
        "q": q,
        "all_horizon_equal": equal,
        "observable_span_dim_disjoint_union": span_dim,
        "finite_prefix_lengths_checked": list(range(1, max_length + 1)),
        "finite_prefix_mismatches": mismatches,
    }


def verify_round5b_witness() -> dict:
    data = round5b_reset_data()
    P = [list(row) for row in data["P"]]
    pi = list(data["stationary"])
    hidden = list(data["hidden_stationary"])
    symbols = data["symbols"]
    checks: dict[str, bool] = {}
    _check(checks, "P_row_stochastic", all(sum(row) == 1 for row in P))
    _check(checks, "P_positive", all(x > 0 for row in P for x in row))
    _check(checks, "pi_stationary", stationary_distribution(P) == pi)
    _check(checks, "hidden_stationary_matches", hidden == [Fraction(21, 41), Fraction(20, 41)])
    causal = first_order_causal_analysis(P, pi)
    _check(checks, "causal_count_3", causal["causal_state_count"] == 3)
    _check(checks, "distinct_rows_3", causal["distinct_row_count"] == 3)
    _check(checks, "rank_P_2", rank(P) == 2)
    _check(checks, "rank_pair_matrix_2", rank(pair_joint_matrix(P, pi)) == 2)
    bounds = min_generator_bounds(P, pi, factorization=(data["V"], data["M"]))
    _check(checks, "min_generator_2", bounds["exact_min_states"] == 2)
    cmp_entropy = entropy_cmp(pi, hidden)
    _check(checks, "c_mu_less_than_hidden_entropy", cmp_entropy == -1)
    analysis = causal_state_analysis(data["reset_hmm"])
    _check(checks, "generic_causal_count_3", analysis["causal_state_count"] == 3)
    _check(checks, "generic_recurrent_3", analysis["recurrent_belief_count"] == 3)
    equal, span_dim = processes_equal_all_horizons(
        data["reset_hmm"],
        data["reset_hmm"].initial,
        data["observed_chain_hmm"],
        tuple(pi),
    )
    _check(checks, "all_horizon_equal", equal)
    a, b = symbols[0], symbols[1]
    p_ab = output_word_prob(data["reset_hmm"], (a, b))
    iid_product = output_word_prob(data["reset_hmm"], (a,)) * output_word_prob(
        data["reset_hmm"], (b,)
    )
    _check(checks, "length2_non_iid_witness", p_ab != iid_product)
    return {
        "all_checks_pass": all(checks.values()),
        "checks": checks,
        "transition_matrix": P,
        "stationary_distribution": pi,
        "hidden_stationary_distribution": hidden,
        "causal_state_count": causal["causal_state_count"],
        "min_generator_states": bounds["exact_min_states"],
        "pair_matrix_rank": rank(pair_joint_matrix(P, pi)),
        "c_mu_bits_rounded": entropy_bits_rounded(pi),
        "hidden_entropy_bits_rounded": entropy_bits_rounded(hidden),
        "entropy_cmp_c_mu_vs_hidden_2state": cmp_entropy,
        "generic_reachable_belief_count": analysis["reachable_belief_count"],
        "generic_recurrent_belief_count": analysis["recurrent_belief_count"],
        "all_horizon_equal": equal,
        "observable_span_dim_disjoint_union": span_dim,
        "non_iid_pair_witness": {
            "word": [a, b],
            "word_probability": p_ab,
            "marginal_product": iid_product,
        },
    }


def verify_caveats() -> dict:
    # 1. Initial hidden law delta_0 is not stationary and changes the finite
    #    prefix law and reachable belief count.
    delta_reports = []
    for q in (3, 4):
        fam = uniform_reset_family(q)
        delta0 = (Fraction(1), Fraction(0))
        o0 = symbol_probabilities(fam.reset_hmm, delta0)
        uniform = Fraction(1, q)
        beliefs = reachable_beliefs(fam.reset_hmm, initial=delta0)
        analysis = causal_state_analysis(fam.reset_hmm, initial=delta0)
        delta_reports.append(
            {
                "q": q,
                "o0_marginal_matches_uniform": all(o0[o] == uniform for o in o0),
                "o0_marginal": tuple(o0[o] for o in range(q)),
                "reachable_belief_count": len(beliefs),
                "recurrent_belief_count": analysis["recurrent_belief_count"],
                "causal_state_count": analysis["causal_state_count"],
            }
        )
    if any(r["o0_marginal_matches_uniform"] for r in delta_reports):
        raise AssertionError("delta_0 should not be stationary")

    # 2. A 1-state iid generator matches length-1 marginals but not the
    #    length-2 pair law of the stationary family.
    fam3 = uniform_reset_family(3)
    iid_hmm = EdgeHMM(
        name="iid_uniform_1state",
        n_states=1,
        symbols=fam3.symbols,
        kernels={o: ((Fraction(1, 3),),) for o in fam3.symbols},
        initial=(Fraction(1),),
    )
    validate_hmm(iid_hmm)
    length1_mismatches = sum(
        abs(
            output_word_prob(iid_hmm, (o,))
            - output_word_prob(fam3.reset_hmm, (o,))
        )
        for o in fam3.symbols
    )
    pair_mismatches = []
    for o in fam3.symbols:
        for op in fam3.symbols:
            p1 = output_word_prob(iid_hmm, (o, op))
            p2 = output_word_prob(fam3.reset_hmm, (o, op))
            if p1 != p2:
                pair_mismatches.append(
                    {"word": [o, op], "iid_probability": p1, "family_probability": p2}
                )
    if length1_mismatches != 0 or not pair_mismatches:
        raise AssertionError("iid length-1 vs length-2 caveat failed")

    # 3. State-labelled Markov chains with deterministic labels emit at most
    #    one symbol per state, so q symbols force at least q states.
    labelled = {
        "symbols_with_positive_mass": 3,
        "deterministic_label_state_lower_bound": 3,
        "observed_chain_state_count": fam3.observed_chain_hmm.n_states,
        "edge_hmm_hidden_state_count": fam3.reset_hmm.n_states,
    }

    # 4. Trivial q-state factorization P = I_q P is valid; inner dimension q.
    _check(
        {"factorization": True},
        "identity_factor_valid",
        validate_stochastic_factorization(
            fam3.P,
            tuple(
                tuple(Fraction(1) if i == j else Fraction(0) for j in range(3))
                for i in range(3)
            ),
            fam3.P,
        )
        == 3,
    )
    trivial_hmm = reset_hmm_from_factorization(
        "trivial_factor_q3",
        fam3.P,
        fam3.stationary,
        tuple(
            tuple(Fraction(1) if i == j else Fraction(0) for j in range(3))
            for i in range(3)
        ),
        fam3.P,
    )
    validate_hmm(trivial_hmm)
    trivial_pair_ok = all(
        output_word_prob(trivial_hmm, (o, op))
        == fam3.stationary[o] * fam3.P[o][op]
        for o in fam3.symbols
        for op in fam3.symbols
    )
    if not trivial_pair_ok:
        raise AssertionError("trivial q-state reset HMM does not generate pair law")

    return {
        "delta0_initial_reports": delta_reports,
        "iid_1state_vs_family_q3": {
            "length1_total_abs_mismatch": length1_mismatches,
            "length2_mismatch_count": len(pair_mismatches),
            "first_length2_mismatch": pair_mismatches[0],
        },
        "state_labelled_chain_caveat": labelled,
        "trivial_q_state_factorization_valid": True,
        "trivial_q_state_hmm_pair_ok": trivial_pair_ok,
    }


def build_report(
    max_q: int = 12,
    belief_q_max: int = 8,
    equality_q: tuple[int, ...] = (3, 4, 5),
    finite_prefix_length: int = 3,
) -> dict:
    family_rows = []
    for q in range(2, max_q + 1):
        row = verify_uniform_family(q)
        row["q_over_min_generator_states"] = str(row["q_over_min_generator_states"])
        row["c_mu_distribution"] = [str(x) for x in row["c_mu_distribution"]]
        row["hidden_distribution"] = [str(x) for x in row["hidden_distribution"]]
        if isinstance(row.get("nonzero_2x2_minor"), dict):
            row["nonzero_2x2_minor"]["det"] = str(row["nonzero_2x2_minor"]["det"])
        family_rows.append(row)

    belief_rows = []
    for q in range(2, min(belief_q_max, max_q) + 1):
        row = verify_beliefs(q)
        row["class_masses"] = [str(x) for x in row["class_masses"]]
        row["initial_prior_stationary_weight"] = str(row["initial_prior_stationary_weight"])
        belief_rows.append(row)

    equality_rows = [
        verify_equality(q, max_length=finite_prefix_length) for q in equality_q
    ]

    entropy_monotonicity = []
    for q in range(2, max_q):
        cmp_val = entropy_cmp(
            tuple(Fraction(1, q) for _ in range(q)),
            tuple(Fraction(1, q + 1) for _ in range(q + 1)),
        )
        if cmp_val != -1:
            raise AssertionError(f"C_mu monotonicity failed at q={q}")
        entropy_monotonicity.append(
            {"q": q, "cmp_c_mu_q_vs_q_plus_1": cmp_val}
        )

    round5b = verify_round5b_witness()
    round5b["transition_matrix"] = [
        [str(x) for x in row] for row in round5b["transition_matrix"]
    ]
    round5b["stationary_distribution"] = [str(x) for x in round5b["stationary_distribution"]]
    round5b["hidden_stationary_distribution"] = [
        str(x) for x in round5b["hidden_stationary_distribution"]
    ]
    if isinstance(round5b["non_iid_pair_witness"], dict):
        w = round5b["non_iid_pair_witness"]
        w["word_probability"] = str(w["word_probability"])
        w["marginal_product"] = str(w["marginal_product"])

    caveats = verify_caveats()
    for r in caveats["delta0_initial_reports"]:
        r["o0_marginal"] = [str(x) for x in r["o0_marginal"]]
    if isinstance(caveats["iid_1state_vs_family_q3"]["first_length2_mismatch"], dict):
        m = caveats["iid_1state_vs_family_q3"]["first_length2_mismatch"]
        m["iid_probability"] = str(m["iid_probability"])
        m["family_probability"] = str(m["family_probability"])

    return {
        "lane": "9-causal-generator",
        "round": 6,
        "arithmetic": (
            "all decisions exact fractions.Fraction; only fields ending in "
            "_rounded are display-only math.log2"
        ),
        "generator_class": (
            "edge-emitting HMM (probabilistic automaton) with stochastic "
            "emissions; rank lower bound also applies to state-emitting HMMs "
            "and state-labelled Markov chains"
        ),
        "family_definition": {
            "hidden_states": 2,
            "q_range": [2, max_q],
            "m0(o)": "2(o+1)/(q(q+1))",
            "m1(o)": "2(q-o)/(q(q+1))",
            "posterior_v_o": "((o+1)/(q+1), (q-o)/(q+1))",
            "K_o": "K[o][s][s'] = m_s(o) * v_o(s')",
            "initial_hidden": "(1/2, 1/2)",
            "P": "P = V M = 2[(o+1)(o'+1)+(q-o)(q-o')]/(q(q+1)^2)",
            "stationary": "(1/q, ..., 1/q)",
        },
        "family_rows": family_rows,
        "belief_rows": belief_rows,
        "equality_rows": equality_rows,
        "entropy_monotonicity": entropy_monotonicity,
        "round5b_2_vs_3_witness": round5b,
        "caveats": caveats,
        "summary": {
            "q_checked": max_q - 1,
            "all_family_checks_pass": all(r["all_checks_pass"] for r in family_rows),
            "all_belief_checks_pass": all(r["all_checks_pass"] for r in belief_rows),
            "all_equality_certificates_pass": all(
                r["all_horizon_equal"] and r["finite_prefix_mismatches"] == 0
                for r in equality_rows
            ),
            "all_entropy_monotonicity_exact_pass": all(
                r["cmp_c_mu_q_vs_q_plus_1"] == -1
                for r in entropy_monotonicity
            ),
            "round5b_checks_pass": round5b["all_checks_pass"],
            "unbounded_separation": (
                "For every q>=2 the constructed stationary first-order Markov "
                "process has a 2-hidden-state exact edge-HMM generator and "
                "exactly q causal states with C_mu=log2(q) bits; for q>=3, "
                "C_mu > 1 bit = hidden entropy of every 2-state generator."
            ),
        },
    }
