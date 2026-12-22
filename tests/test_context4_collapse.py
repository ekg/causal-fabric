"""Tests for Round 4 lane 1: response-equality collapse and its failure boundaries."""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.context4_collapse import fixtures as F
from experiments.context4_collapse.checker import (
    distribution_report,
    full_interface_env,
    output_word_distribution,
    run_checks,
    total_variation,
)
from experiments.context4_collapse.collapse import (
    bounded_stationary_replacement_search,
    exact_min_cost_singleton,
    profiles_equal,
    quotient_cost_summary,
    response_profile,
)
from experiments.contextual_theory.model import (
    check_stationary_replacement,
    find_one_state_replacements,
    replacement_coupled_state_counts,
    replacement_from_singleton_state_quotient,
)


@pytest.fixture(scope="module")
def results():
    return run_checks()


def test_parity_pair_nontrivial_arbitrary_collapse_but_quotient_separation():
    env = F.parity_coarse_single_env()
    r2, r4 = F.parity2(), F.parity4()
    for horizon in (None, 1, 2, 3):
        assert profiles_equal(
            response_profile(r2, env, horizon),
            response_profile(r4, env, horizon),
        )
    for horizon in (None, 1, 2, 3):
        c2 = exact_min_cost_singleton(r2, env, horizon)
        c4 = exact_min_cost_singleton(r4, env, horizon)
        assert c2["bits"] == c4["bits"]
        if horizon is None:
            assert (c2["states"], c4["states"]) == (2, 2)
            assert c2["bits"] == 1
        else:
            assert c2["layer_counts"] == c4["layer_counts"]
    # Full interface behavior differs (full outputs 0,1 versus 0,1,2,3);
    # quotient of R requires all four states of R_parity4.
    full = full_interface_env(r2)
    assert not profiles_equal(
        response_profile(r2, full, None), response_profile(r4, full, None)
    )
    q2 = quotient_cost_summary(r2, env)
    q4 = quotient_cost_summary(r4, env)
    assert (q2["min_reachable_states"], q2["min_bits"]) == (2, 1)
    assert (q4["min_reachable_states"], q4["min_bits"]) == (4, 2)
    # Explicit singleton-context replacement attains the exact arbitrary cost.
    repl4, imap4 = replacement_from_singleton_state_quotient(r4, env)
    ok, cex = check_stationary_replacement(r4, env, repl4, imap4)
    assert ok and cex is None
    counts = replacement_coupled_state_counts(r4, env, repl4, imap4)
    assert (counts["replacement_states_reachable"], counts["persistent_bits"]) == (2, 1)


def test_unobserved_interface_port_preserves_arbitrary_collapse_not_quotient():
    env = F.empty_fixed0_env()
    r1, r2 = F.const0_1state(), F.toggle_unusedport()
    for horizon in (None, 1, 2):
        assert profiles_equal(
            response_profile(r1, env, horizon),
            response_profile(r2, env, horizon),
        )
        c1 = exact_min_cost_singleton(r1, env, horizon)
        c2 = exact_min_cost_singleton(r2, env, horizon)
        assert c1["bits"] == c2["bits"] == 0
    q1 = quotient_cost_summary(r1, env)
    q2 = quotient_cost_summary(r2, env)
    assert (q1["min_reachable_states"], q1["min_bits"]) == (1, 0)
    assert (q2["min_reachable_states"], q2["min_bits"]) == (2, 1)
    # Full interface response differs only on the unobserved port a=1/output.
    full = full_interface_env(r1)
    assert not profiles_equal(
        response_profile(r1, full, None), response_profile(r2, full, None)
    )
    # Intrinsic restricted class: feasible replacement tables of size <=2 match.
    s1 = bounded_stationary_replacement_search(r1, env, max_states=2)
    s2 = bounded_stationary_replacement_search(r2, env, max_states=2)
    assert s1["feasible_table_signatures"] == s2["feasible_table_signatures"]
    assert s1["min_reachable_states"] == s2["min_reachable_states"] == 1
    assert s1["min_persistent_bits"] == s2["min_persistent_bits"] == 0


def test_phase_masked_partial_observation_collapse_and_relative_quotient_failure():
    env = F.phase_mask_env()
    r1, r2 = F.const0_1state(), F.toggle_visible()
    for horizon in (None, 1, 2, 3):
        assert profiles_equal(
            response_profile(r1, env, horizon),
            response_profile(r2, env, horizon),
        )
    # Exact C_arb = 0 bits for both: one-state output map 0 is valid in both.
    one1 = find_one_state_replacements(r1, env, horizon=None)
    one2 = find_one_state_replacements(r2, env, horizon=None)
    assert one1["exact_zero_bits"] and one2["exact_zero_bits"]
    assert one1["valid_output_maps"] == one2["valid_output_maps"]
    # Relative class (quotients of R) differs; full-interface cost also differs.
    assert quotient_cost_summary(r1, env)["min_bits"] == 0
    assert quotient_cost_summary(r2, env)["min_bits"] == 1
    full = full_interface_env(r1)
    c1 = exact_min_cost_singleton(r1, full, None)
    c2 = exact_min_cost_singleton(r2, full, None)
    assert (c1["states"], c1["bits"]) == (1, 0)
    assert (c2["states"], c2["bits"]) == (2, 1)
    # Intrinsic <=2-state class feasible tables match exactly.
    s1 = bounded_stationary_replacement_search(r1, env, max_states=2)
    s2 = bounded_stationary_replacement_search(r2, env, max_states=2)
    assert s1["feasible_table_signatures"] == s2["feasible_table_signatures"]
    assert s1["feasible_table_count"] == s2["feasible_table_count"] == 47


def test_hidden_environment_initial_state_invalidates_response_comparison():
    env = F.multi_init_env()
    env_q0 = replace(env, name="E_multi_init_q0_only", initial=("q0",))
    r1, r2 = F.const0_1state(), F.delayed_switch()
    assert not profiles_equal(
        response_profile(r1, env, None), response_profile(r2, env, None)
    )
    assert profiles_equal(
        response_profile(r1, env_q0, None),
        response_profile(r2, env_q0, None),
    )
    one1 = find_one_state_replacements(r1, env, horizon=None)
    one2 = find_one_state_replacements(r2, env, horizon=None)
    assert one1["exact_zero_bits"] and not one2["exact_zero_bits"]
    ok, cex = check_stationary_replacement(
        r2, env, r2, {r2.initial[0]: r2.initial[0]}
    )
    assert ok and cex is None
    counts = replacement_coupled_state_counts(
        r2, env, r2, {r2.initial[0]: r2.initial[0]}
    )
    assert (counts["replacement_states_reachable"], counts["persistent_bits"]) == (2, 1)
    s1 = bounded_stationary_replacement_search(r1, env, max_states=2)
    s2 = bounded_stationary_replacement_search(r2, env, max_states=2)
    assert (s1["min_reachable_states"], s1["min_persistent_bits"]) == (1, 0)
    assert (s2["min_reachable_states"], s2["min_persistent_bits"]) == (2, 1)
    assert s1["per_state_table_count"][1]["feasible_tables"] == 1
    assert s2["per_state_table_count"][1]["feasible_tables"] == 0


def test_fixed_initial_set_collapse_versus_varying_initial_set_separation():
    env = F.full_env()
    r_const = F.const0_1state()
    r_two_fixed = F.two_consts()
    r_two_varying = F.with_initial(r_two_fixed, (0, 1), "varying_all_states")
    for horizon in (None, 1, 2):
        assert profiles_equal(
            response_profile(r_const, env, horizon),
            response_profile(r_two_fixed, env, horizon),
        )
        c1 = exact_min_cost_singleton(r_const, env, horizon)
        c2 = exact_min_cost_singleton(r_two_fixed, env, horizon)
        assert c1["bits"] == c2["bits"] == 0
    # Varying over all states exposes both constant output classes.
    p_var = response_profile(r_two_varying, env, None)
    p_const = response_profile(r_const, env, None)
    assert not profiles_equal(p_const, p_var)
    assert len(p_var["set"]) == 2 and len(p_const["set"]) == 1
    assert exact_min_cost_singleton(r_const, env, None)["bits"] == 0
    c_var = exact_min_cost_singleton(r_two_varying, env, None)
    assert (c_var["states"], c_var["bits"]) == (2, 1)
    t1_var = exact_min_cost_singleton(r_two_varying, env, 1)
    assert t1_var["layer_counts"] == [2, 1] and t1_var["bits"] == 1
    # Fixed-initial quotient counts only the E-reachable state; varying counts both.
    assert quotient_cost_summary(r_two_fixed, env)["min_bits"] == 0
    assert quotient_cost_summary(r_two_varying, env)["min_bits"] == 1


def test_finite_horizon_response_equality_does_not_determine_stationary_cost():
    env = F.full_env()
    r_const = F.const0_1state()
    r_delay = F.delay2_region()
    assert profiles_equal(
        response_profile(r_const, env, 1), response_profile(r_delay, env, 1)
    )
    assert profiles_equal(
        response_profile(r_const, env, 2), response_profile(r_delay, env, 2)
    )
    assert not profiles_equal(
        response_profile(r_const, env, 3), response_profile(r_delay, env, 3)
    )
    # Layered T=2 (free clock) cost is 0 bits for both.
    c_const_2 = exact_min_cost_singleton(r_const, env, 2)
    c_delay_2 = exact_min_cost_singleton(r_delay, env, 2)
    assert c_const_2["bits"] == c_delay_2["bits"] == 0
    assert c_const_2["layer_counts"] == c_delay_2["layer_counts"] == [1, 1, 1]
    # Stationary costs differ: 1 state/0 bits versus 3 states/2 bits.
    c_const_inf = exact_min_cost_singleton(r_const, env, None)
    c_delay_inf = exact_min_cost_singleton(r_delay, env, None)
    assert (c_const_inf["states"], c_const_inf["bits"]) == (1, 0)
    assert (c_delay_inf["states"], c_delay_inf["bits"]) == (3, 2)
    # Free-clock layered cost remains 0 for the delayed region at larger horizons.
    for horizon in (3, 4):
        c = exact_min_cost_singleton(r_delay, env, horizon)
        assert c["layer_counts"] == [1] * (horizon + 1)
        assert c["bits"] == 0


def test_distributional_equality_under_fixed_law_not_exact_pointwise_equality():
    env = F.full_env()
    r1, r2 = F.not_a_region(), F.parity_accumulate()
    for n in range(1, 5):
        d1 = output_word_distribution(r1, env, n)
        d2 = output_word_distribution(r2, env, n)
        assert sum(d1.values(), Fraction(0)) == 1
        assert sum(d2.values(), Fraction(0)) == 1
        assert d1 == d2
        assert len(d1) == 2 ** n
        assert all(v == Fraction(1, 2 ** n) for v in d1.values())
        assert all(v == Fraction(1, 2 ** n) for v in d2.values())
        assert total_variation(d1, d2) == 0
    assert not profiles_equal(
        response_profile(r1, env, None), response_profile(r2, env, None)
    )
    assert not profiles_equal(
        response_profile(r1, env, 3), response_profile(r2, env, 3)
    )
    c1 = exact_min_cost_singleton(r1, env, None)
    c2 = exact_min_cost_singleton(r2, env, None)
    assert (c1["states"], c1["bits"]) == (1, 0)
    assert (c2["states"], c2["bits"]) == (2, 1)


def test_exhaustive_two_state_scan_collapse_and_quotient_boundary(results):
    scan = results["exhaustive_scan"]
    assert scan["region_count"] == 768
    assert scan["total_collapse_violations"] == 0
    envs = scan["environments"]
    assert set(envs) == {"E_full", "E_fixed0_observe", "E_empty_fixed0"}
    assert envs["E_empty_fixed0"]["profile_groups_by_horizon"] == {
        "stationary": 1,
        "T1": 1,
        "T2": 1,
    }
    assert envs["E_fixed0_observe"]["profile_groups_by_horizon"] == {
        "stationary": 10,
        "T1": 3,
        "T2": 8,
    }
    assert envs["E_full"]["profile_groups_by_horizon"] == {
        "stationary": 244,
        "T1": 10,
        "T2": 136,
    }
    for e in envs.values():
        assert e["collapse_violation_count"] == 0
        assert e["collapse_violations"] == []
    # Full context reveals the full interface response, so quotient collapse holds.
    assert envs["E_full"]["quotient_violation_count"] == 0
    # Coarser/unobserving contexts leave response-equal pairs with different queries.
    assert envs["E_empty_fixed0"]["quotient_violation_count"] > 0
    assert envs["E_fixed0_observe"]["quotient_violation_count"] > 0
    ex = envs["E_empty_fixed0"]["quotient_violation_example"]
    assert ex is not None
    assert ex["quotient_a"]["min_bits"] != ex["quotient_b"]["min_bits"] or (
        ex["quotient_a"]["min_reachable_states"]
        != ex["quotient_b"]["min_reachable_states"]
    )


def test_distribution_report_and_results_artifact_consistent(results):
    dist = distribution_report()
    assert all(v["distributions_equal"] for v in dist["distributions"].values())
    path = ROOT / "experiments" / "context4_collapse" / "results.json"
    on_disk = json.loads(path.read_text(encoding="utf-8"))
    assert json.loads(json.dumps(results, sort_keys=True)) == on_disk
    assert len(results["results_content_sha256"]) == 64
    assert all(results["summary_checks"].values())


def test_claims_tsv_uses_canonical_columns_and_valid_statuses():
    path = ROOT / "experiments" / "context4_collapse" / "claims.tsv"
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    header = lines[0].split("\t")
    canonical = [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert header == canonical
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    seen = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == len(canonical)
        assert cols[0] not in seen
        seen.add(cols[0])
        assert cols[2] in allowed
        assert cols[8] == "4"
    assert len(seen) >= 6
