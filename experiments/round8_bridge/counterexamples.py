"""Exact axis-separation counterexamples for the A/B/C model bridge.

Every battery here computes exact integer/Boolean data only.  Bounded sweeps
have explicit caps recorded in their result dictionaries.
"""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import Any, Sequence

from .core import (
    MiniSLPBuilder,
    block_step,
    ceil_log2,
    endpoints_code,
    find_one_step_block_simulators,
    f_rule,
    ring_evolve_word,
    ring_predict,
    ring_step_word,
    time_dilation_window_table,
    verify_ring_feedback_equivalence,
)


# ---------------------------------------------------------------------------
# 1. Unary vs binary T: input-length arithmetic and periodic collapse
# ---------------------------------------------------------------------------

def time_encoding_table() -> dict[str, Any]:
    """Exact input-bit comparison for unary and binary time encodings."""
    values = [0, 1, 2, 3, 4, 7, 8, 15, 16, 255, 256, 1023, 1024, 1 << 20]
    rows = []
    for t in values:
        unary_bits = t  # convention: 1^T has length T; T=0 uses empty word
        binary_bits = max(1, t.bit_length())
        rows.append(
            {
                "T": t,
                "unary_bits": unary_bits,
                "binary_bits": binary_bits,
                "unary_ge_binary_for_T_gt_0": (t == 0) or unary_bits >= binary_bits,
            }
        )
    return {
        "rows": rows,
        "all_unary_at_least_binary_for_T_gt_0": all(
            r["unary_ge_binary_for_T_gt_0"] for r in rows
        ),
        "T_2pow20": {
            "T": 1 << 20,
            "unary_bits": 1 << 20,
            "binary_bits": 21,
            "cone_rule_evaluations_T2": (1 << 20) ** 2,
        },
        "T_2pow60": {
            "T": 1 << 60,
            "unary_bits": 1 << 60,
            "binary_bits": 61,
        },
    }


ETHER_14 = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)


def periodic_orbit(rule: int, block: Sequence[int], max_steps: int = 20000) -> dict[str, Any]:
    """Exact preperiod/period of a periodic row under a fixed binary rule."""
    start = tuple(int(v) for v in block)
    seen = {start: 0}
    states = [start]
    cur = start
    t = 0
    while True:
        cur = ring_step_word(rule, cur)
        t += 1
        if cur in seen:
            mu = seen[cur]
            lam = t - mu
            return {
                "rule": rule,
                "block_length": len(start),
                "preperiod": mu,
                "period": lam,
                "state_space_bound": 1 << len(start),
                "within_bound": mu + lam <= (1 << len(start)),
                "states": states,
            }
        if t > max_steps:
            raise RuntimeError("periodic orbit exceeded cap")
        seen[cur] = t
        states.append(cur)


def periodic_cycle_predict(orbit: dict[str, Any], index: int, t: int) -> int:
    mu = orbit["preperiod"]
    lam = orbit["period"]
    states = orbit["states"]
    if t < len(states):
        target = states[t]
    else:
        target = states[mu + (t - mu) % lam]
    return target[index % orbit["block_length"]]


def pure_periodic_binary_t_check() -> dict[str, Any]:
    """Exact cycle-jump predictions for Rule 110 and Rule 30 ether blocks."""
    h = 2
    results: dict[str, Any] = {}
    checks = 0
    mismatches = 0
    for rule in (110, 30):
        orbit = periodic_orbit(rule, ETHER_14)
        for t in list(range(min(orbit["preperiod"] + orbit["period"] + 2, 40))) + [1 << 20, (1 << 40) + 12345]:
            for i in range(14):
                pred = periodic_cycle_predict(orbit, i, t)
                # For small t cross-check direct simulation; for huge t the
                # cycle-jump is exact by verified orbit closure.
                if t < 64:
                    direct = ring_predict(rule, ETHER_14, i, t)
                    checks += 1
                    if direct != pred:
                        mismatches += 1
                # Also check the repeated wide ring at a small repeat count.
                if t < 5:
                    wide = tuple(ETHER_14) * 3
                    wide_pred = ring_predict(rule, wide, i + 14, t)
                    checks += 1
                    if wide_pred != pred:
                        mismatches += 1
        results[str(rule)] = {
            "preperiod": orbit["preperiod"],
            "period": orbit["period"],
            "state_space_bound": orbit["state_space_bound"],
            "within_bound": orbit["within_bound"],
            "T_2pow20_value_index5": periodic_cycle_predict(orbit, 5, 1 << 20),
            "T_2pow40_plus_12345_value_index5": periodic_cycle_predict(
                orbit, 5, (1 << 40) + 12345
            ),
        }
    return {"ether_block": list(ETHER_14), "rules": results, "checks": checks, "mismatches": mismatches}


# ---------------------------------------------------------------------------
# 2. Fixed rule vs rule-in-input: finite ECA collapse and q-ary table scaling
# ---------------------------------------------------------------------------

def rule_encoding_table() -> dict[str, Any]:
    """Exact table sizes and description lower bounds for q-ary radius-one rules."""
    rows = []
    for q in (2, 3, 4, 8):
        entries = q ** 3
        table_bits = entries * ceil_log2(q)
        rule_count = q ** entries
        info_bits = ceil_log2(rule_count)
        rows.append(
            {
                "q": q,
                "rule_table_entries": entries,
                "entry_bits": ceil_log2(q),
                "formatted_table_bits": table_bits,
                "number_of_rules": rule_count if rule_count.bit_length() <= 64 else None,
                "number_of_rules_bit_length": rule_count.bit_length(),
                "min_description_bits": info_bits,
                "description_fits_formatted_table": info_bits <= table_bits,
            }
        )
    return {
        "rows": rows,
        "eca_fixed_rule_count": 256,
        "eca_fixed_rule_bits": 8,
        "eca_fixed_input_class_collapse": {
            "reason": (
                "For 256 fixed rules, max_R p_R(n) is a polynomial whenever each "
                "p_R is; an 8-bit rule dispatch gives a single R-uniform algorithm."
            ),
            "finite_rule_count": 256,
            "finite_max_polynomial_exists": True,
        },
        "qary_fixed_vs_input_separation": {
            "q_ge_3_table_bits_exceed_eca_8bits": True,
            "q3_min_description_bits": ceil_log2(3 ** 27),
            "q3_formatted_table_bits": 27 * 2,
        },
    }


# ---------------------------------------------------------------------------
# 3. Explicit vs SLP row: balanced and seed+padding SLP accounting
# ---------------------------------------------------------------------------

def build_seed_padding_slp(seed: Sequence[int], n: int) -> tuple[MiniSLPBuilder, int]:
    """SLP for ``seed || 0^(n-|seed|)`` with O(|seed| + log n) nodes."""
    if len(seed) == 0 or n < len(seed):
        raise ValueError("need nonempty seed and n >= len(seed)")
    builder = MiniSLPBuilder()
    seed_root = builder.from_word(seed)
    remaining = n - len(seed)
    if remaining == 0:
        return builder, seed_root
    zero = builder.bit(0)
    powers = [zero]
    while (1 << len(powers)) <= remaining:
        powers.append(builder.cat(powers[-1], powers[-1]))
    root = seed_root
    bit = 0
    rem = remaining
    while rem:
        if rem & 1:
            root = builder.cat(root, powers[bit])
        rem >>= 1
        bit += 1
    return builder, root


def seed_padding_table() -> dict[str, Any]:
    seed = (1, 0, 1, 1, 0, 1)
    rows = []
    for n in (1 << 10, 1 << 20, 1 << 40):
        builder, root = build_seed_padding_slp(seed, n)
        # Build a MiniSLP view to query boundary positions.
        from .core import MiniSLP

        slp = MiniSLP(tuple(builder.nodes), root)
        v0, q0 = slp.query(0)
        vlast_seed, qlast_seed = slp.query(len(seed) - 1)
        vfirst_zero, qfirst_zero = slp.query(len(seed))
        vlast, qlast = slp.query(n - 1)
        rows.append(
            {
                "N": n,
                "seed": list(seed),
                "slp_nodes": slp.size,
                "slp_depth": slp.depth(),
                "explicit_row_bits": n,
                "queries": {
                    "pos0": {"value": v0, "visits": q0},
                    "pos_seed_end": {"value": vlast_seed, "visits": qlast_seed},
                    "pos_first_zero": {"value": vfirst_zero, "visits": qfirst_zero},
                    "pos_last": {"value": vlast, "visits": qlast},
                },
                "expected_query_values_match": (
                    v0 == seed[0]
                    and vlast_seed == seed[-1]
                    and vfirst_zero == 0
                    and vlast == 0
                ),
            }
        )
    return {
        "rows": rows,
        "node_growth_by_logN": [
            rows[i + 1]["slp_nodes"] - rows[i]["slp_nodes"] for i in range(len(rows) - 1)
        ],
        "all_queries_match": all(r["expected_query_values_match"] for r in rows),
    }


# ---------------------------------------------------------------------------
# 4. Cost units in A: black-box queries vs SLP visits vs cone evaluations
# ---------------------------------------------------------------------------

def rule128_cost_units() -> dict[str, Any]:
    """Rule 128 (AND3) on the all-ones doubling chain: exact unit separation."""
    from experiments.round7_compressed_theory.core import (
        cone_costs,
        doubling_slp,
        predict_and_or_cell,
        slp_stats,
    )

    rows = []
    for g in (10, 20, 64):
        slp = doubling_slp(1, g)
        n = slp_stats(slp)["length"][slp.root]
        t = (1 << (g - 2)) - 1
        i = n // 2
        val, visits = predict_and_or_cell(128, t, i, slp)
        costs = cone_costs(n, i, t)
        rows.append(
            {
                "g": g,
                "N": n,
                "T": t,
                "i": i,
                "value": val,
                "blackbox_cell_queries": 2 * t + 1,
                "slp_range_query_visits": visits,
                "slp_visit_bound_4g_plus_1": 4 * g + 1,
                "cone_rule_evaluations": costs["cone_rule_evaluations"],
                "cone_field_cells": costs["cone_field_cells"],
                "blackbox_queries_equal_cone_width": 2 * t + 1 == costs["initial_row_queries"],
                "slp_visits_within_bound": visits <= 4 * g + 1,
            }
        )
    return {
        "rule": 128,
        "rows": rows,
        "separation_statement": (
            "At g=64, N=2^63, T=2^62-1: black-box queries 2T+1 ~ 2^63, "
            "cone rule evaluations T^2 ~ 2^124, SLP range-query visits <= 257."
        ),
    }


def affine_support_cost_units() -> dict[str, Any]:
    """Exact binary-T-dependent black-box support sizes for affine rules."""
    from experiments.round7_compressed_theory.core import power_polynomial

    ts = [1, 2, 3, 4, 7, 8, 15, 16]
    rows = []
    checks = 0
    mismatches = 0
    for t in ts:
        two_term = 1 << t.bit_count()
        for rule in (90, 102, 60):
            poly = power_polynomial(rule, t)
            size = len(poly)
            checks += 1
            if size != two_term:
                mismatches += 1
        poly150 = power_polynomial(150, t)
        size150 = len(poly150)
        if t & (t + 1) == 0:  # T + 1 is a power of two => T = 2^k - 1
            k = (t + 1).bit_length() - 1
            expected150 = (4 * (1 << k) - (1 if k % 2 == 0 else -1)) // 3
        elif t & (t - 1) == 0:
            expected150 = 3
        else:
            expected150 = None
        if expected150 is not None:
            checks += 1
            if size150 != expected150:
                mismatches += 1
        rows.append(
            {
                "T": t,
                "popcount": t.bit_count(),
                "two_term_support": two_term,
                "rule150_support": size150,
                "rule150_closed_form_expected": expected150,
            }
        )
    return {"rows": rows, "checks": checks, "mismatches": mismatches}


# ---------------------------------------------------------------------------
# 5. Cost units in C: state bits vs entries, query events vs channels
# ---------------------------------------------------------------------------

def c_cost_unit_witnesses() -> dict[str, Any]:
    """Round-6 witnesses: bits, states and entries order differently."""
    from experiments.round6_invariant.core import layered_profile, minimum_stationary_states
    from experiments.round6_invariant.witnesses import (
        bit_equal_state_gap_witness,
        split_residual_q_achieved,
        toggle_two_phase,
    )

    specs = [
        ("toggle_two_phase", toggle_two_phase(), 2),
        ("split_residual_q_achieved", split_residual_q_achieved(), 3),
        ("bit_equal_state_gap", bit_equal_state_gap_witness(), 2),
    ]
    rows = []
    checks = 0
    mismatches = 0
    for name, machine, horizon in specs:
        prof = layered_profile(machine, horizon)
        r6 = minimum_stationary_states(machine, horizon, certificate=False)
        inputs = len(machine.inputs)
        layered_entries = sum(prof["class_counts"][t] * inputs for t in range(horizon))
        stationary_entries = r6["min_stationary_states"] * inputs
        rows.append(
            {
                "witness": name,
                "horizon": horizon,
                "input_alphabet_size": inputs,
                "layered_class_counts": prof["class_counts"],
                "free_clock_persistent_bits": prof["persistent_bits"],
                "layered_table_entries": layered_entries,
                "min_stationary_states": r6["min_stationary_states"],
                "time_invariant_bits": r6["stationary_bits"],
                "stationary_table_entries": stationary_entries,
            }
        )
    by_name = {row["witness"]: row for row in rows}
    checks += 3
    if not (by_name["toggle_two_phase"]["free_clock_persistent_bits"] == 0 < by_name["toggle_two_phase"]["time_invariant_bits"] == 1):
        mismatches += 1
    if not (by_name["split_residual_q_achieved"]["free_clock_persistent_bits"] == 2 and by_name["split_residual_q_achieved"]["layered_table_entries"] == 8 and by_name["split_residual_q_achieved"]["stationary_table_entries"] == 3):
        mismatches += 1
    if not (by_name["bit_equal_state_gap"]["free_clock_persistent_bits"] == 2 == by_name["bit_equal_state_gap"]["time_invariant_bits"] and by_name["bit_equal_state_gap"]["min_stationary_states"] == 4 and by_name["bit_equal_state_gap"]["layered_table_entries"] == 5 and by_name["bit_equal_state_gap"]["stationary_table_entries"] == 4):
        mismatches += 1
    return {"rows": rows, "checks": checks, "mismatches": mismatches}


def ca_rule51_prediction_vs_trace_witness() -> dict[str, Any]:
    """Rule 51 width-1: one-shot prediction bit vs clock-free trace realization.

    Model A asks for one bit at a specified horizon T (known to the algorithm).
    Model C without a free clock must produce the observed trace 0,1,0 under
    two TICK events, which needs two states (one persistent bit).  The same
    dynamics therefore has different costs because the task/observation differs.
    """
    from experiments.contextual_theory.model import MealyMachine
    from experiments.round6_invariant.core import layered_profile, minimum_stationary_states

    rule = 51
    width = 1
    row = (0,)
    horizon = 2
    pred = ring_predict(rule, row, 0, horizon)
    trace = [ring_predict(rule, row, 0, t) for t in range(horizon + 1)]
    machine = MealyMachine(
        name="ca_r51_w1_interface",
        states=(0, 1),
        inputs=(0, 1, 2, 3),
        outputs=(0, 1),
        transition={(x, b): 1 - x for x in (0, 1) for b in (0, 1, 2, 3)},
        output={(x, b): x for x in (0, 1) for b in (0, 1, 2, 3)},
        initial=(0,),
    )
    prof = layered_profile(machine, horizon)
    r6 = minimum_stationary_states(machine, horizon, certificate=False)
    return {
        "rule": rule,
        "width": width,
        "initial_state": 0,
        "horizon": horizon,
        "prediction_bit_T2": pred,
        "observed_trace_epochs_0_to_2": trace,
        "layered_class_counts": prof["class_counts"],
        "free_clock_persistent_bits": prof["persistent_bits"],
        "time_invariant_states": r6["min_stationary_states"],
        "time_invariant_persistent_bits": r6["stationary_bits"],
    }


def rule102_queries_vs_channels() -> dict[str, Any]:
    """One sensor channel vs three adaptive READ events (incomparable units)."""
    from experiments.round7b_observe.core import ObservationRestriction, free_trajectories
    from experiments.round7b_observe.observation import (
        min_fixed_sensors,
        solve_min_queries_adaptive,
    )

    w, h = 3, 2
    restriction = ObservationRestriction(visible_end=False)
    trajectories = free_trajectories(102, w, h)
    fixed = min_fixed_sensors(trajectories, w, h, restriction)
    adaptive = solve_min_queries_adaptive(
        trajectories, w, h, restriction, want_policy=True
    )
    return {
        "rule": 102,
        "w": w,
        "h": h,
        "restriction": "hidden_END",
        "trajectory_count": len(trajectories),
        "min_sensor_channels": fixed["min_sensor_count"],
        "optimal_masks": fixed["optimal_masks"],
        "min_adaptive_READ_events": adaptive.min_queries,
        "adaptive_policy_nodes": adaptive.policy_node_count,
        "adaptive_policy_leaves": adaptive.policy_leaf_count,
        "adaptive_max_queries_verified": adaptive.max_queries_verified,
        "adaptive_verified_trajectories": adaptive.verified_trajectories,
        "adaptive_verification_mismatches": adaptive.verification_mismatches,
        "units_incomparable": (
            fixed["min_sensor_count"] is not None
            and adaptive.min_queries is not None
            and fixed["min_sensor_count"] < adaptive.min_queries
        ),
    }


# ---------------------------------------------------------------------------
# 6. Observation vs feedback: exact 2x2 factorial over all 256 ECA rules
# ---------------------------------------------------------------------------

def observation_quotient_witness() -> dict[str, Any]:
    """Rule 30 w=2,h=2: observation coarsening changes layered/time-invariant tables."""
    from experiments.round7b_observe.quotients import layered_quotient, time_invariant_quotient

    maps = {
        "identity": (0, 1, 2, 3),
        "left_endpoint_only": (0, 0, 1, 1),
        "constant": (1, 1, 1, 1),
    }
    rows = []
    for name, end_map in maps.items():
        layered = layered_quotient(30, 2, 2, end_map=end_map)
        time_inv = time_invariant_quotient(30, 2, end_map=end_map, verification_horizon=2)
        rows.append(
            {
                "observation_map": name,
                "end_map": list(end_map),
                "layered_class_counts": layered["class_counts"],
                "layered_max_classes": layered["max_class_count"],
                "layered_persistent_bits": layered["persistent_bits_free_clock"],
                "layered_transition_entries": layered["transition_entries"],
                "layered_transition_errors": layered["transition_errors"],
                "layered_replay_mismatches": layered["replay_mismatches"],
                "time_invariant_classes": time_inv["class_count"],
                "time_invariant_persistent_bits": time_inv["persistent_bits"],
                "time_invariant_transition_entries": time_inv["transition_entries"],
                "time_invariant_errors": (
                    time_inv["transition_errors"]
                    + time_inv["output_errors"]
                    + time_inv["replay_mismatches"]
                    + time_inv["distinguish_failures"]
                ),
            }
        )
    return {"rule": 30, "w": 2, "h": 2, "rows": rows}


def observation_feedback_factorial() -> dict[str, Any]:
    """Min fixed sensor channels for (hidden/visible END) x (free/ring) w=2,h=2."""
    from experiments.round7b_observe.core import (
        ObservationRestriction,
        free_trajectories,
        ring_trajectories,
    )
    from experiments.round7b_observe.observation import min_fixed_sensors

    w, h = 2, 2
    restrictions = {
        "hidden": ObservationRestriction(visible_end=False),
        "visible": ObservationRestriction(visible_end=True),
    }
    outcomes: dict[str, dict[int, int]] = {
        "free_hidden": {},
        "free_visible": {},
        "ring_hidden": {},
        "ring_visible": {},
    }
    for rule in range(256):
        free = free_trajectories(rule, w, h)
        ring = ring_trajectories([rule] * (w + 1), w, h)
        for env_name, trajs in (("free", free), ("ring", ring)):
            for obs_name, restriction in restrictions.items():
                res = min_fixed_sensors(trajs, w, h, restriction)
                key = f"{env_name}_{obs_name}"
                outcomes[key][rule] = int(res["min_sensor_count"])
    distributions = {
        key: dict(sorted(Counter(values.values()).items()))
        for key, values in outcomes.items()
    }
    rules = range(256)
    obs_effect_free = {
        "lower": sum(1 for r in rules if outcomes["free_visible"][r] < outcomes["free_hidden"][r]),
        "equal": sum(1 for r in rules if outcomes["free_visible"][r] == outcomes["free_hidden"][r]),
        "higher": sum(1 for r in rules if outcomes["free_visible"][r] > outcomes["free_hidden"][r]),
    }
    obs_effect_ring = {
        "lower": sum(1 for r in rules if outcomes["ring_visible"][r] < outcomes["ring_hidden"][r]),
        "equal": sum(1 for r in rules if outcomes["ring_visible"][r] == outcomes["ring_hidden"][r]),
        "higher": sum(1 for r in rules if outcomes["ring_visible"][r] > outcomes["ring_hidden"][r]),
    }
    feedback_effect_hidden = {
        "lower": sum(1 for r in rules if outcomes["ring_hidden"][r] < outcomes["free_hidden"][r]),
        "equal": sum(1 for r in rules if outcomes["ring_hidden"][r] == outcomes["free_hidden"][r]),
        "higher": sum(1 for r in rules if outcomes["ring_hidden"][r] > outcomes["free_hidden"][r]),
    }
    feedback_effect_visible = {
        "lower": sum(1 for r in rules if outcomes["ring_visible"][r] < outcomes["free_visible"][r]),
        "equal": sum(1 for r in rules if outcomes["ring_visible"][r] == outcomes["free_visible"][r]),
        "higher": sum(1 for r in rules if outcomes["ring_visible"][r] > outcomes["free_visible"][r]),
    }
    feedback_wins_hidden = [
        r for r in rules if outcomes["ring_hidden"][r] < outcomes["free_hidden"][r]
    ]
    interaction_different_feedback_effect = [
        r
        for r in rules
        if (outcomes["ring_hidden"][r] - outcomes["free_hidden"][r])
        != (outcomes["ring_visible"][r] - outcomes["free_visible"][r])
    ]
    return {
        "w": w,
        "h": h,
        "ring_size": w + 1,
        "rule_count": 256,
        "distributions": distributions,
        "observation_effect_free": obs_effect_free,
        "observation_effect_ring": obs_effect_ring,
        "feedback_effect_hidden": feedback_effect_hidden,
        "feedback_effect_visible": feedback_effect_visible,
        "feedback_wins_hidden_rules": feedback_wins_hidden,
        "feedback_wins_hidden_count": len(feedback_wins_hidden),
        "interaction_rules_count": len(interaction_different_feedback_effect),
        "rule27_witness": {
            "free_hidden": outcomes["free_hidden"][27],
            "ring_hidden": outcomes["ring_hidden"][27],
            "free_visible": outcomes["free_visible"][27],
            "ring_visible": outcomes["ring_visible"][27],
        },
    }


# ---------------------------------------------------------------------------
# 7. Event units: horizon vs physical events vs wall-clock durations
# ---------------------------------------------------------------------------

def event_units_witness() -> dict[str, Any]:
    from experiments.round7b_observe.core import (
        ObservationRestriction,
        assign_wallclock_durations,
        simulate_event_protocol,
    )

    record = simulate_event_protocol(
        1,
        2,
        0,
        2,
        [[], []],
        (0, 0),
        restriction=ObservationRestriction(visible_end=False),
    )
    durations_a = [1] * record.physical_event_count
    durations_b = [5] * record.physical_event_count
    wc_a = assign_wallclock_durations(record, durations_a)
    wc_b = assign_wallclock_durations(record, durations_b)
    return {
        "rule": 1,
        "w": 2,
        "x0": 0,
        "horizon_ticks": record.horizon_ticks,
        "physical_event_count": record.physical_event_count,
        "observed_event_count": record.observed_event_count,
        "reads": record.reads,
        "writes": record.writes,
        "total_wallclock_A": wc_a["total_wallclock"],
        "total_wallclock_B": wc_b["total_wallclock"],
        "observed_outputs_equal_A_B": (
            wc_a["observed_output_events"] == wc_b["observed_output_events"]
        ),
        "horizon_lt_physical_event_count": record.horizon_ticks < record.physical_event_count,
        "duration_changes_behavior": False,
    }


# ---------------------------------------------------------------------------
# 8. q-ary -> binary gadget obstructions
# ---------------------------------------------------------------------------

def block_gadget_obstruction() -> dict[str, Any]:
    """Exhaustive 1-step block-simulation search for q=3, b=2."""
    full_left = lambda l, c, h: (l + 1) % 3
    center_rule = lambda l, c, h: c
    left_result = find_one_step_block_simulators(full_left, q=3, b=2)
    center_result = find_one_step_block_simulators(center_rule, q=3, b=2)
    encoding_bound = [
        {"q": q, "block_width": b, "q_le_2powb": q <= (1 << b)}
        for q, b in ((2, 1), (3, 2), (4, 2), (5, 3), (8, 3))
    ]
    return {
        "rule_full_left_mod3": left_result,
        "rule_center_identity": center_result,
        "encoding_lower_bounds": encoding_bound,
        "time_dilation_window": time_dilation_window_table(),
    }


# ---------------------------------------------------------------------------
# 9. Ring-feedback state equivalence summary
# ---------------------------------------------------------------------------

def ring_feedback_sweep(rules: Sequence[int], width: int, m: int, horizon: int) -> dict[str, Any]:
    checks = 0
    mismatches = 0
    for rule in rules:
        res = verify_ring_feedback_equivalence(rule, width, m, horizon)
        checks += res["checks"]
        mismatches += res["mismatches"]
    return {
        "rules": len(rules),
        "width": width,
        "exterior": m,
        "ring_size": width + m,
        "horizon": horizon,
        "checks": checks,
        "mismatches": mismatches,
    }
