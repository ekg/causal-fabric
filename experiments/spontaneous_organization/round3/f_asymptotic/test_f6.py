"""Pytest tests for Round 3 F6 exact core."""
from fractions import Fraction

import f6_core as core


def test_finite_two_state_positive_recurrent_but_extinct():
    d = core.finite_two_state_chain(Fraction(1, 3))
    assert d["recurrent"] and d["positive_recurrent"] and d["finite_recurrence"]
    assert d["ct_stationary_pi1"] == "1/4"
    assert d["p_survive_forever_from1"] == "0"
    assert d["mean_first_hit0_from1"] == "1"
    # Jump chain alternates; return in exactly 2 events regardless of eps.
    assert d["jump_chain_stationary_pi0"] == "1/2"
    assert d["jump_chain_stationary_pi1"] == "1/2"
    assert d["jump_chain_mean_return_to0_events"] == "2"
    assert d["jump_chain_mean_return_to1_events"] == "2"
    # Holding-time mean return is 1/(pi_i * q_i), equal for both states.
    assert d["ct_mean_return_time_to0"] == "4"
    assert d["ct_mean_return_time_to1"] == "4"
    d2 = core.finite_two_state_chain(Fraction(1, 2))
    assert d2["jump_chain_mean_return_to0_events"] == "2"
    assert d2["jump_chain_mean_return_to1_events"] == "2"
    assert d2["ct_mean_return_time_to0"] == "3"
    assert d2["ct_mean_return_time_to1"] == "3"


def test_reflecting_cap_stationary_and_return_time():
    for M in range(1, 12):
        pis = core.reflecting_cap_stationary(M)
        assert sum(pis, Fraction(0)) == 1
        assert core.reflecting_cap_return_time(M) == 2 * M
        assert str(core.reflecting_cap_return_time(M)) == str(2 * M)


def test_critical_gw_infinite_mean_bounds():
    d = core.critical_binary_gw_data(10)
    assert d["bounds_1_over_n1_le_a_n_le_2_over_n2"]
    assert d["expected_extinction_time_infinite"]
    assert d["p_extinction"] == "1"
    assert d["p_survival"] == "0"
    # a_n recursion exact
    a = [Fraction(x) for x in d["a_n_equal_P_tau_gt_n"]]
    assert a[0] == 1
    assert a[1] == Fraction(1, 2)
    for i in range(1, len(a)):
        assert a[i] == a[i - 1] - a[i - 1] ** 2 / 2


def test_supercritical_gw_interior_survival():
    d = core.supercritical_binary_gw_data(Fraction(3, 4), 8)
    assert d["extinction_probability"] == "1/3"
    assert d["survival_probability"] == "2/3"
    assert d["p_survival_strictly_between_0_and_1"]


def test_interval_finite_lifetimes_formula_and_direct():
    for lam in [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]:
        for N in range(1, 8):
            assert core.interval_expected_time_finite(lam, N) == core.interval_finite_expected_time_direct(lam, N)
            assert core.interval_expected_events_finite(lam, N) == core.interval_finite_expected_events_direct(lam, N)
    assert core.interval_expected_time_finite(Fraction(2), 4) == 15
    assert core.interval_expected_events_finite(Fraction(2), 4) == 57
    assert core.interval_expected_time_finite(Fraction(1), 10) == 10
    assert core.interval_expected_events_finite(Fraction(1), 10) == 37


def test_interval_infinite_survival_threshold_and_harmonic():
    for lam in [Fraction(1, 2), Fraction(3, 4), Fraction(1)]:
        assert core.interval_survival_prob(lam) == 0
        assert core.interval_expected_time_infinite(lam) is None or lam < 1
    assert core.interval_survival_prob(Fraction(3, 2)) == Fraction(1, 2)
    assert core.interval_survival_prob(Fraction(2)) == Fraction(2, 3)
    assert core.interval_survival_prob_from(2, Fraction(2)) == Fraction(5, 6)
    assert core.interval_survival_prob_from(3, Fraction(2)) == Fraction(11, 12)
    assert core.interval_survival_harmonic_residual(Fraction(2), 12) == 0
    # subcritical exact mean lifetime/event count
    assert core.interval_expected_time_infinite(Fraction(1, 2)) == 2
    assert core.interval_expected_events_infinite(Fraction(1, 2)) == 5
    assert core.interval_expected_time_infinite(Fraction(1)) is None


def test_interval_infinite_lifetimes_general_initial_occupancy():
    lam = Fraction(1, 2)
    # Initial occupancy two is finite at lambda=1/2: first-step equations
    # give E_2[tau]=3 and E_2[events]=8 (not infinity).
    assert core.interval_expected_time_infinite(lam, 2) == 3
    assert core.interval_expected_events_infinite(lam, 2) == 8
    E1, E2, E3 = [core.interval_expected_time_infinite(lam, k) for k in (1, 2, 3)]
    N1, N2, N3 = [core.interval_expected_events_infinite(lam, k) for k in (1, 2, 3)]
    # first-step equations at k=2 for lambda=1/2 (b=1, d=2)
    assert (2 + 1) * E2 == 1 + 1 * E3 + 2 * E1
    assert N2 == 1 + Fraction(1, 3) * N3 + Fraction(2, 3) * N1
    # general formulas for lambda<1 and k>=1
    for lam_lo in [Fraction(1, 4), Fraction(3, 4)]:
        for k in range(1, 6):
            assert core.interval_expected_time_infinite(lam_lo, k) == Fraction(k + 1) / (2 * (1 - lam_lo))
            assert core.interval_expected_events_infinite(lam_lo, k) == (k * (1 + lam_lo) + 2 * lam_lo) / (1 - lam_lo)
    # critical/supercritical remain infinite for k=2
    for lam_hi in [Fraction(1), Fraction(2)]:
        assert core.interval_expected_time_infinite(lam_hi, 2) is None
        assert core.interval_expected_events_infinite(lam_hi, 2) is None


def test_max_occupancy_hitting_exact_distinct_from_ever_active_range():
    # hitting probabilities of max occupancy K solve harmonic equation
    for lam in [Fraction(1, 2), Fraction(1), Fraction(2)]:
        for m in [1, 2, 5, 10]:
            assert core.interval_hitting_equation_residual(lam, m) == 0
    assert core.interval_max_occupancy_tail(Fraction(1), 10) == Fraction(2, 11)
    assert core.interval_max_occupancy_tail(Fraction(1, 2), 1) == 1
    assert core.interval_max_occupancy_tail(Fraction(1, 2), 2) == Fraction(1, 2)
    assert core.interval_max_occupancy_tail(Fraction(1, 2), 3) == Fraction(1, 4)
    assert core.interval_expected_max_occupancy_exact_special(Fraction(1, 2)) == 2
    # tail-bound sandwich contains 2 for E[K] at lam=1/2
    part = core.interval_expected_max_occupancy_truncated(Fraction(1, 2), 10)
    tail = core.interval_max_occupancy_tail_bound(Fraction(1, 2), 10)
    assert part <= 2 <= part + tail
    # Ever-active range L is NOT max occupancy: moving interval
    # {0}->{0,1}->{1}->{1,2} has L=3>K=2; exact enumeration at lam=1/2.
    tails = core.interval_ever_active_tails(Fraction(1, 2), 5)
    assert tails == [Fraction(1), Fraction(1, 2), Fraction(3, 10),
                     Fraction(41, 230), Fraction(697, 6670)]
    assert sum(tails, Fraction(0)) == Fraction(302, 145) > 2
    assert core.interval_ever_active_tail(Fraction(1, 2), 3) == Fraction(3, 10)
    assert core.interval_ever_active_tail(Fraction(1, 2), 3) != core.interval_max_occupancy_tail(Fraction(1, 2), 3)
    bounds = core.interval_ever_active_expected_bounds(Fraction(1, 2), 8)
    lo = Fraction(bounds["certified_lower_bound"])
    hi = Fraction(bounds["certified_upper_bound"])
    assert lo <= hi
    assert lo > 2
    # supermartingale certificate value and tail bound positive
    assert bounds["supermartingale_base"] == "2"
    assert Fraction(bounds["supermartingale_tail_bound"]) > 0


def test_noncommutation_event_dp():
    lam = Fraction(2)
    inf = [Fraction(x) for x in core.event_survival_dp(lam, None, 8)["alive_probabilities"]]
    assert inf[0] == 1
    assert inf[1] == Fraction(4, 5)
    for h in range(9):
        assert core.event_survival_at_h(lam, h + 1, h) == inf[h]
    # finite capacity always absorbs a.s.
    for N in [1, 2, 3, 4]:
        aps = core.interval_finite_absorption_probabilities_direct(lam, N)
        assert all(x == 1 for x in aps)
    # cap-2 survival at horizon 4 differs from infinite
    assert core.event_survival_at_h(lam, 2, 4) != core.event_survival_at_h(lam, None, 4)
    # single-seed growing-horizon survival does NOT approach 1: at lam=2
    # first-event death is 1/5 for every capacity N>1 (1 for N=1).
    assert core.interval_first_event_death_probability(lam, 1) == 1
    for N in [2, 3, 4]:
        assert core.interval_first_event_death_probability(lam, N) == Fraction(1, 5)
    assert core.interval_first_event_death_probability(lam) == Fraction(1, 5)
    assert inf[1] == Fraction(4, 5)


def test_death_only_window_exact():
    assert core.death_only_window_probability(1, "log2") == Fraction(1, 2)
    assert core.death_only_window_probability(4, "log2") == Fraction(1, 16)
    # increases window -> smaller probability
    assert core.death_only_window_probability(8, "log2") < core.death_only_window_probability(4, "log2")


def test_death_only_infinite_full_occupancy_has_no_event_index():
    status = core.death_only_full_occupancy_status()
    # countably many rate-1 death clocks: total initial exit rate is infinite
    assert status["total_initial_exit_rate"] == "infinity"
    # no first jump -> no embedded jump chain / event-indexed survival
    assert status["event_indexed_jump_chain_defined"] is False
    assert status["event_indexed_extinction_time_T"] == "undefined"
    assert status["event_indexed_FT_ev"] == "undefined"
    assert status["continuous_time_only"] is True
    # no event-indexed survival table/entries are attached to the infinite system
    assert "event_indexed_survival" not in status
    assert "P_T_gt_h" not in status
    assert "E_T" not in status
    # only the continuous-time survival statements are recorded
    assert status["tau_infinity_a_s"] is True
    assert status["each_fixed_site_eventually_inactive_a_s"] is True


def test_death_only_finite_capacity_family_separately():
    for N in [1, 2, 4, 8]:
        cap = core.death_only_finite_capacity_status(N, "log2")
        assert cap["total_initial_exit_rate"] == str(N)
        assert cap["event_indexed_jump_chain_defined"] is True
        assert cap["event_indexed_extinction_time_T"] == str(N)
        assert cap["P_T_gt_h_lt_N"] == "1"
        assert cap["P_T_gt_N"] == "0"
        assert Fraction(cap["P_tau_gt_log2"]) == Fraction(1) - Fraction(1, 2 ** N)
        harmonic = sum((Fraction(1, k) for k in range(1, N + 1)), Fraction(0))
        assert Fraction(cap["E_tau_harmonic"]) == harmonic
        assert cap["tau_finite_a_s"] is True


def test_biased_walk_escape_counterexample():
    # p<q: absorption a.s. finite mean
    assert core.biased_walk_absorption_prob(Fraction(1, 3)) == 1
    assert core.biased_walk_expected_hit_time(Fraction(1, 3)) == Fraction(3)
    # p=q: absorption a.s., infinite mean (null-recurrent absorption)
    assert core.biased_walk_absorption_prob(Fraction(1, 2)) == 1
    assert core.biased_walk_expected_hit_time(Fraction(1, 2)) is None
    # p>q: positive escape probability even though 0 accessible from every state
    assert core.biased_walk_absorption_prob(Fraction(2, 3)) == Fraction(1, 2)
    assert core.biased_walk_survival_prob(Fraction(2, 3)) == Fraction(1, 2)
    assert core.biased_walk_expected_hit_time(Fraction(2, 3)) is None
    assert core.biased_walk_absorption_prob(Fraction(3, 4)) == Fraction(1, 3)
    assert core.biased_walk_survival_prob(Fraction(3, 4)) == Fraction(2, 3)


def test_persistence_definition_witnesses_L0_L1():
    # L0 interval finite-N absorption a.s.
    for lam in [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]:
        for N in range(1, 5):
            assert all(p == 1 for p in
                       core.interval_finite_absorption_probabilities_direct(lam, N))
    # L0 death-only finite-capacity T_N = N deterministically.
    for N in [1, 2, 4, 8, 16]:
        cap = core.death_only_finite_capacity_status(N, "log2")
        assert cap["event_indexed_extinction_time_T"] == str(N)
        assert cap["P_T_gt_h_lt_N"] == "1"
        assert cap["P_T_gt_N"] == "0"
    # L1 strong death-only fixed t=ln2: 1-2^{-N} -> 1.
    ps = [Fraction(1) - Fraction(1, 2 ** N) for N in [1, 2, 4, 8, 16]]
    assert ps == [Fraction(1, 2), Fraction(3, 4), Fraction(15, 16),
                  Fraction(255, 256), Fraction(65535, 65536)]
    assert all(ps[i] < ps[i + 1] < 1 for i in range(len(ps) - 1))
    # L1 interval single seed: fixed-horizon equality P_N=P_inf for N>=h+1
    # and positivity for every h>=1; h=0 is excluded as vacuous.
    lam = Fraction(2)
    for h in range(1, 11):
        p_inf = core.event_survival_at_h(lam, None, h)
        assert p_inf > 0
        for Ncap in (h + 1, h + 2, h + 3):
            assert core.event_survival_at_h(lam, Ncap, h) == p_inf
    assert core.event_survival_at_h(lam, None, 1) == Fraction(4, 5)


def test_persistence_definition_witness_L2_death_only_sequence():
    w = core.l2_death_only_full_occupancy_witness(list(range(2, 9)))
    assert w["sequence"] == "N_m=m^2, t_m=log m"
    assert w["L2_satisfied"] is True
    assert w["limit"] == "1"
    assert w["all_residual_le_2_to_minus_m"] is True
    assert w["probabilities_strictly_increasing"] is True
    probs = []
    for row in w["rows"]:
        m = row["m"]
        N = m * m
        residual = Fraction(m - 1, m) ** N
        assert core.death_only_full_capacity_log_horizon_probability(N, m) == Fraction(1) - residual
        assert row["N_m"] == N
        assert row["residual_all_dead_by_t_m"] == str(residual)
        assert row["P_tau_Nm_gt_t_m"] == str(Fraction(1) - residual)
        assert row["rigorous_residual_bound_2_to_minus_m"] == str(Fraction(1, 2 ** m))
        assert residual <= Fraction(1, 2 ** m)
        assert row["residual_le_bound"] is True
        probs.append(Fraction(row["P_tau_Nm_gt_t_m"]))
    assert all(probs[i] < probs[i + 1] for i in range(len(probs) - 1))
    assert probs[-1] > Fraction(99, 100)
    assert w["event_indexed_finite_T_N"].startswith("T_N=N")
    assert w["event_indexed_L2_satisfied"] is True
    assert "N-1" in w["event_indexed_witness_horizon"]
    assert "undefined" in w["event_indexed_infinite_limit"]


def test_persistence_definition_witness_L2_single_seed_refutation():
    r = core.l2_single_seed_interval_refutation()
    assert r["p1"] == "2/3"
    assert r["first_event_death_probability_N_gt_1"] == "1/5"
    assert r["first_event_survival_at_h1"] == "4/5"
    assert r["P_N_T_gt_h_upper_bound_for_h_ge_1_and_N_gt_1"] == "4/5"
    assert r["coupling_limsup_bound"] == "2/3"
    assert r["limsup_bound_strictly_below_1"] is True
    # Blocker-1 correction: limsup 2/3 is an upper bound, NOT convergence.
    assert r["limsup_bound_is_upper_bound_only"] is True
    assert r["limsup_bound_convergence_claimed"] is False
    assert r["universal_convergence_to_2_over_3"] is False
    assert "P_N(tau_N>t_N) <= P_inf(tau_inf>t_N)" in r["limsup_bound_statement"]
    assert "upper bound, NOT convergence to 2/3" in r["limsup_bound_statement"]
    assert "t_N=4^N" in r["zero_limit_scaling_counterexample"]
    assert "(2^N-1)/4^N" in r["zero_limit_scaling_counterexample"]
    assert r["diagonal_limit_existence_only"] is True
    assert "specially chosen diagonal sequence" in r["diagonal_limit_statement"]
    assert "not universal convergence" in r["diagonal_limit_statement"]
    assert r["strict_L2_to_1_fails"] is True
    assert r["diagonal_positive_probability_limit"] == "2/3"
    assert r["diagonal_limit_equals_1"] is False
    assert r["diagonal_is_L2"] is False
    assert r["L2_satisfied"] is False
    assert r["first_event_death_probability_by_capacity"] == {
        "1": "1", "2": "1/5", "3": "1/5", "4": "1/5"
    }
    lam = Fraction(2)
    assert core.interval_first_event_death_probability(lam) == Fraction(1, 5)
    # independent DP: P_N(T>h) <= 4/5 for every h>=1 and N>1.
    for N in range(2, 7):
        for h in range(1, 6):
            assert core.event_survival_at_h(lam, N, h) <= Fraction(4, 5)
    # Exact rational t_N=4^N Markov witness for N=1..8.
    w = r["markov_t_N_4_pow_N_witness"]
    assert w["t_N_formula"] == "4^N"
    assert w["E_tau_N_formula"] == "2^N - 1"
    assert w["limit"] == "0"
    assert w["strictly_decreasing"] is True
    assert w["bound_le_2_to_minus_N_all"] is True
    assert w["shows_not_universal_convergence_to_2_over_3"] is True
    assert [row["N"] for row in w["rows"]] == list(range(1, 9))
    prev = None
    for row in w["rows"]:
        N = row["N"]
        assert row["t_N"] == str(4 ** N)
        assert row["E_tau_N"] == str(2 ** N - 1)
        assert row["E_tau_N"] == str(core.interval_expected_time_finite(lam, N))
        bound = Fraction(2 ** N - 1, 4 ** N)
        assert row["markov_bound"] == str(bound)
        assert bound <= Fraction(1, 2 ** N)
        assert row["bound_le_2_to_minus_N"] is True
        if prev is not None:
            assert bound < prev
        prev = bound
    # Structured single-seed growing-horizon correction record.
    corr = core.single_seed_growing_horizon_correction()
    assert corr["limsup_bound_is_upper_bound_only"] is True
    assert corr["universal_convergence_to_2_over_3"] is False
    assert "upper bound, NOT convergence to 2/3" in corr["claim"]
    assert "t_N=4^N" in corr["claim"]
    assert "specially chosen diagonal sequence" in corr["claim"]
    assert "not universal convergence" in corr["claim"]
    assert "strict (L2)->1 fails" in corr["claim"]
    assert corr["markov_t_N_4_pow_N_witness"]["limit"] == "0"


def test_persistence_definition_witnesses_L3_L4a_L4b_L5():
    lam = Fraction(2)
    # L3 interval infinite-line event-indexed survival p1=2/3>0.
    assert core.interval_survival_prob(lam) == Fraction(2, 3)
    assert core.interval_survival_prob_from(1, lam) == Fraction(2, 3)
    # L3 death-only infinite system: continuous-time only, event index undefined.
    status = core.death_only_full_occupancy_status()
    assert status["event_indexed_jump_chain_defined"] is False
    assert status["event_indexed_FT_ev"] == "undefined"
    assert status["tau_infinity_a_s"] is True
    # L4a and L4b are separate, inequivalent notions; no unqualified L4.
    defs = core.PERSISTENCE_DEFINITIONS
    assert "L4" not in defs
    assert "positive asymptotic marginal" in defs["L4a"]
    assert "need not make activity at arbitrarily late times almost sure" in defs["L4a"]
    assert "need not make activity at infinitely many times almost sure" not in defs["L4a"]
    assert "pathwise local survival" in defs["L4b"]
    assert "arbitrarily late times" in defs["L4b"]
    assert "for every finite T there exists t>T" in defs["L4b"]
    assert "NOT equivalent" in defs["L4b"]
    assert "finitely often" not in defs["L4b"]
    assert "marginals tending to 0" in defs["L4b"]
    assert "neither L4a nor L4b implies the other" in defs["L4b"]
    # L4a each fixed site active probability e^{-t}->0 (1/2 at t=ln2): fails.
    assert core.death_only_site_active_probability_at_log(2) == Fraction(1, 2)
    for m in range(2, 9):
        assert core.death_only_site_active_probability_at_log(m) == Fraction(1, m)
    site = core.death_only_site_local_persistence_status()
    assert site["limsup_t_to_inf_P_active_marginal"] == "0"
    assert site["limit_t_to_inf_P_active_marginal"] == "0"
    assert site["L4a_positive_asymptotic_marginal_holds"] is False
    assert site["L4a_satisfied"] is False
    # L4b pathwise: bounded active-time set [0,D_i) contains infinitely
    # (uncountably) many times with probability 1, but has finite supremum
    # D_i<infinity a.s., so P(active at arbitrarily late times)=0, not 1.
    assert site["reactivates"] is False
    assert site["contains_infinitely_many_times"] is True
    assert site["P_active_at_infinitely_many_times"] == "1"
    assert site["P_active_at_infinitely_many_times_eq_1"] is True
    assert site["sup_active_time_finite_a_s"] is True
    assert site["P_active_at_arbitrarily_late_times"] == "0"
    assert site["P_active_at_arbitrarily_late_times_eq_1"] is False
    assert site["L4b_pathwise_local_survival_holds"] is False
    assert site["L4b_satisfied"] is False
    assert site["both_L4a_and_L4b_fail"] is True
    lw = core.persistence_local_definition_witnesses()
    assert set(lw.keys()) == {"L4a", "L4b"}
    assert lw["L4a"]["death_only_fixed_site"]["L4a_satisfied"] is False
    assert lw["L4b"]["death_only_fixed_site"]["L4b_satisfied"] is False
    note_l4b = lw["L4b"]["death_only_fixed_site"]["note"]
    assert "finitely often" not in note_l4b
    assert "arbitrarily late" in note_l4b
    assert "NOT equivalent" in note_l4b
    assert "inequivalent" in lw["L4a"]["inequivalence_note"]
    assert "neither L4a nor L4b implies the other" in lw["L4b"]["inequivalence_note"]
    # L5 noncommutation: outer limit 2/3>0, reverse finite-N limit 0.
    assert core.interval_survival_prob(lam) > 0
    assert core.interval_survival_prob(lam) == Fraction(2, 3)
    for N in range(1, 5):
        assert all(x == 1 for x in
                   core.interval_finite_absorption_probabilities_direct(lam, N))



def test_markov_4_pow_N_witness_independent():
    """Independent check of the exact t_N=4^N Markov upper-bound witness."""
    lam = Fraction(2)
    prev = None
    for N in range(1, 13):
        E_tau = core.interval_expected_time_finite(lam, N)
        assert E_tau == 2 ** N - 1
        bound = E_tau / (4 ** N)
        assert bound == Fraction(2 ** N - 1, 4 ** N)
        assert bound <= Fraction(1, 2 ** N)
        if prev is not None:
            assert bound < prev
        prev = bound
    w = core.single_seed_markov_scaling_witness()
    assert w["lam"] == "2" and w["t_N_formula"] == "4^N"
    assert w["limit"] == "0"
    assert w["strictly_decreasing"] is True
    assert w["bound_le_2_to_minus_N_all"] is True
    assert w["shows_not_universal_convergence_to_2_over_3"] is True
    assert [row["N"] for row in w["rows"]] == list(range(1, 9))
    assert w["rows"][-1]["markov_bound"] == str(Fraction(255, 65536))
    assert Fraction(w["rows"][-1]["markov_bound"]) < Fraction(1, 256)


def test_l4a_l4b_inequivalent_witnesses_and_conflation_guards():
    """L4a (marginal) and L4b (pathwise) are separate and both fail here."""
    defs = core.PERSISTENCE_DEFINITIONS
    assert "L4" not in defs
    assert "positive asymptotic marginal" in defs["L4a"]
    assert "pathwise local survival" in defs["L4b"]
    assert "neither L4a nor L4b implies the other" in defs["L4b"]
    assert "need not make activity at arbitrarily late times almost sure" in defs["L4a"]
    w = core.persistence_local_definition_witnesses()
    assert set(w.keys()) == {"L4a", "L4b"}
    assert w["L4a"] is not w["L4b"]
    a = w["L4a"]["death_only_fixed_site"]
    b = w["L4b"]["death_only_fixed_site"]
    # L4a marginal: finite-time 1/2 at log2 but limsup/limit 0 -> fails.
    assert a["P_site_active_at_log2"] == "1/2"
    assert a["limsup_t_to_inf_P_active_marginal"] == "0"
    assert a["positive_asymptotic_marginal_holds"] is False
    assert a["L4a_satisfied"] is False
    # L4b pathwise: bounded interval [0,D_i) has infinitely many times with
    # probability 1 but finite supremum; no reactivation, not arbitrarily late.
    assert b["reactivates"] is False
    assert b["contains_infinitely_many_times"] is True
    assert b["P_active_at_infinitely_many_times"] == "1"
    assert b["P_active_at_infinitely_many_times_eq_1"] is True
    assert b["sup_active_time_finite_a_s"] is True
    assert b["P_active_at_arbitrarily_late_times"] == "0"
    assert b["P_active_at_arbitrarily_late_times_eq_1"] is False
    assert b["pathwise_local_survival_holds"] is False
    assert b["L4b_satisfied"] is False
    assert "finitely often" not in b["note"]
    # Neither record is a single conflated "local persistence" verdict.
    assert "local_persistence_holds" not in a
    assert "local_persistence_holds" not in b


def test_l4b_arbitrarily_late_vs_infinitely_many_times():
    """Corrected L4b is arbitrarily-late activity, not a finitely-often claim.

    The death-only fixed site is active exactly on the bounded interval
    [0, D_i) with D_i ~ Exp(1) finite a.s.  That interval contains infinitely
    many (indeed uncountably many) times with probability 1, so
    P(active at infinitely many times)=1, but its supremum is finite and
    P(active at arbitrarily late times)=0; L4b therefore fails.
    """
    site = core.death_only_site_local_persistence_status()
    assert site["active_time_set"] == "[0, D_i) with D_i < infinity a.s."
    assert site["contains_infinitely_many_times"] is True
    assert site["P_active_at_infinitely_many_times"] == "1"
    assert site["P_active_at_infinitely_many_times_eq_1"] is True
    assert site["sup_active_time_finite_a_s"] is True
    assert site["P_active_at_arbitrarily_late_times"] == "0"
    assert site["P_active_at_arbitrarily_late_times_eq_1"] is False
    assert site["L4b_pathwise_local_survival_holds"] is False
    assert site["L4b_satisfied"] is False
    l4b_def = core.PERSISTENCE_DEFINITIONS["L4b"]
    assert "for every finite T there exists t>T" in l4b_def
    assert "arbitrarily late times" in l4b_def
    assert "NOT equivalent" in l4b_def
    assert "[0,D_i)" in l4b_def
    assert "finitely often" not in l4b_def
    lw = core.persistence_local_definition_witnesses()
    rec = lw["L4b"]["death_only_fixed_site"]
    assert rec["contains_infinitely_many_times"] is True
    assert rec["P_active_at_infinitely_many_times"] == "1"
    assert rec["P_active_at_arbitrarily_late_times"] == "0"
    assert rec["sup_active_time_finite_a_s"] is True
    assert "finitely often" not in rec["note"]
    assert "arbitrarily late" in rec["note"]
    assert "NOT equivalent" in rec["note"]
