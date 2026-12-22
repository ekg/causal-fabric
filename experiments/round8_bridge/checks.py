"""Exact check batteries for the Round-8 X4 A/B/C model bridge.

Every battery is deterministic and exact; no floating point, sampling, wall
clock timing, or heuristic search is used as evidence.
"""

from __future__ import annotations

from typing import Any, Sequence

from . import core
from .counterexamples import (
    affine_support_cost_units,
    block_gadget_obstruction,
    c_cost_unit_witnesses,
    ca_rule51_prediction_vs_trace_witness,
    event_units_witness,
    observation_feedback_factorial,
    observation_quotient_witness,
    pure_periodic_binary_t_check,
    ring_feedback_sweep,
    rule102_queries_vs_channels,
    rule128_cost_units,
    rule_encoding_table,
    seed_padding_table,
    time_encoding_table,
)
from .models import axis_registry, validate_registry


def _battery(name: str, checks: int, failures: int, **extra: Any) -> dict[str, Any]:
    out = {"name": name, "checks": int(checks), "failures": int(failures)}
    out.update(extra)
    return out


# ---------------------------------------------------------------------------
# Model declaration and axis registry
# ---------------------------------------------------------------------------

def battery_model_registry() -> dict[str, Any]:
    errors = validate_registry()
    registry = axis_registry()
    ids = [item["id"] for item in registry["forbidden_identifications"]]
    checks = len(registry["axes"]) + len(registry["forbidden_identifications"]) + len(registry["models"])
    failures = len(errors)
    if len(set(ids)) != len(ids):
        failures += 1
    for key, values in registry["axes"].items():
        if not values:
            failures += 1
    return _battery(
        "model_registry",
        checks,
        failures,
        declaration_errors=errors,
        axis_count=len(registry["axes"]),
        forbidden_identification_count=len(registry["forbidden_identifications"]),
        registry=registry,
    )


# ---------------------------------------------------------------------------
# Unary vs binary T; periodic collapse with binary T
# ---------------------------------------------------------------------------

def battery_time_and_periodic() -> dict[str, Any]:
    time_tab = time_encoding_table()
    pure = pure_periodic_binary_t_check()
    eq = core.verify_periodic_equivariance(range(256), ps=(1, 2, 3), k=2, max_t=2)

    failures = 0
    checks = 0
    for row in time_tab["rows"]:
        checks += 1
        if not row["unary_ge_binary_for_T_gt_0"]:
            failures += 1
    checks += 1
    if not time_tab["all_unary_at_least_binary_for_T_gt_0"]:
        failures += 1
    checks += 1
    if time_tab["T_2pow20"]["binary_bits"] != 21:
        failures += 1
    checks += 1
    if time_tab["T_2pow20"]["cone_rule_evaluations_T2"] != 1 << 40:
        failures += 1
    # Pure periodic cycle predictions.
    checks += pure["checks"]
    failures += pure["mismatches"]
    checks += 4
    if pure["rules"]["110"]["preperiod"] != 0 or pure["rules"]["110"]["period"] != 7:
        failures += 1
    if pure["rules"]["30"]["preperiod"] != 51 or pure["rules"]["30"]["period"] != 1428:
        failures += 1
    if not pure["rules"]["110"]["within_bound"] or not pure["rules"]["30"]["within_bound"]:
        failures += 1
    checks += eq["checks"]
    failures += eq["mismatches"]
    return _battery(
        "time_encoding_and_periodic_homomorphism",
        checks,
        failures,
        time_encoding=time_tab,
        pure_periodic_binary_t=pure,
        periodic_repetition_equivariance=eq,
    )


# ---------------------------------------------------------------------------
# Fixed vs input rule encodings
# ---------------------------------------------------------------------------

def battery_rule_encodings() -> dict[str, Any]:
    table = rule_encoding_table()
    failures = 0
    checks = 0
    for row in table["rows"]:
        checks += 1
        if not row["description_fits_formatted_table"]:
            failures += 1
        checks += 1
        if row["formatted_table_bits"] != row["rule_table_entries"] * row["entry_bits"]:
            failures += 1
    checks += 2
    if table["eca_fixed_rule_count"] != 256 or table["eca_fixed_rule_bits"] != 8:
        failures += 1
    if table["qary_fixed_vs_input_separation"]["q3_min_description_bits"] != 43:
        failures += 1
    return _battery(
        "rule_encoding_fixed_vs_input",
        checks,
        failures,
        rule_encoding_table=table,
    )


# ---------------------------------------------------------------------------
# Explicit -> SLP reduction and seed+padding SLP accounting
# ---------------------------------------------------------------------------

def battery_slp_bridge() -> dict[str, Any]:
    reduction = core.verify_explicit_to_slp_reduction(range(256), max_n=4, max_t=2)
    seed_tab = seed_padding_table()
    failures = reduction["mismatches"] + reduction["nodes_bound_violations"] + reduction["depth_bound_violations"] + reduction["query_bound_violations"]
    checks = reduction["checks"]
    checks += 1
    if reduction["max_nodes_observed"] > 7:  # max over N<=4 is 2*4-1
        failures += 1
    for row in seed_tab["rows"]:
        checks += 1
        if not row["expected_query_values_match"]:
            failures += 1
    checks += 1
    if not seed_tab["all_queries_match"]:
        failures += 1
    return _battery(
        "explicit_to_slp_reduction",
        checks,
        failures,
        explicit_to_slp=reduction,
        seed_padding=seed_tab,
    )


# ---------------------------------------------------------------------------
# Exact invariant bridges: window/line-ring, symmetries, outside-cone flips
# ---------------------------------------------------------------------------

def battery_invariant_bridges() -> dict[str, Any]:
    inv = core.verify_line_ring_and_symmetries(range(256), max_n=4, max_t=2)
    flips = core.verify_outside_cone_flips(range(256), n=5, t=1)
    failures = inv["nonwrap_mismatches"] + inv["symmetry_mismatches"] + flips["mismatches"]
    checks = inv["predictions"] + inv["symmetry_checks"] + flips["checks"] + 2
    # Boundary witnesses: line and ring must differ in the declared witnesses.
    bw = inv["boundary_witnesses"]
    if bw["rule170_N3_T1_i2"]["ring"] == bw["rule170_N3_T1_i2"]["line"]:
        failures += 1
    if bw["rule90_N2_T1_i1"]["ring"] == bw["rule90_N2_T1_i1"]["line"]:
        failures += 1
    return _battery(
        "window_line_ring_symmetry_bridges",
        checks,
        failures,
        invariance=inv,
        outside_cone_flips=flips,
    )


# ---------------------------------------------------------------------------
# CA block interface embedding + ring feedback bus = ring CA
# ---------------------------------------------------------------------------

def _round7_bus_trace_check(rules: Sequence[int], width: int, m: int, horizon: int) -> dict[str, Any]:
    """Cross-check ring feedback traces with the Round-7 bus composition code."""
    from experiments.round7_clockfree_theory.core import (
        InterfaceProcess,
        compose,
        enabled_events,
        trace_language,
    )

    checks = 0
    mismatches = 0
    n = width + m
    bus = tuple((b, e) for b in range(4) for e in range(4))
    for rule in rules:
        # Region partial process: event (b,e) enabled at x iff e=endpoints(x).
        region_trans: dict[tuple[int, tuple[int, int]], int] = {}
        for x in range(1 << width):
            e = core.endpoints_code(x, width)
            for b in range(4):
                region_trans[(x, (b, e))] = core.block_step(rule, width, x, b)
        region = InterfaceProcess(
            name=f"region_r{rule}_w{width}",
            states=tuple(range(1 << width)),
            initial=(0,),
            alphabet=bus,
            transition=region_trans,
        )
        env_trans: dict[tuple[int, tuple[int, int]], int] = {}
        for q in range(1 << m):
            b = core.ring_boundary_pair(q, m)
            for e in range(4):
                env_trans[(q, (b, e))] = core.ring_exterior_update(rule, width, m, e, q)
        env = InterfaceProcess(
            name=f"ring_env_r{rule}_m{m}",
            states=tuple(range(1 << m)),
            initial=(0,),
            alphabet=bus,
            transition=env_trans,
        )
        projections = [{event: event for event in bus}, {event: event for event in bus}]
        product = compose([region, env], bus, projections, name=f"ring_bus_r{rule}")
        for g0 in range(1 << n):
            x0 = g0 & ((1 << width) - 1)
            q0 = g0 >> width
            trace = trace_language(product, horizon, initial=[(x0, q0)])
            expected_words = {()}
            x, q = x0, q0
            prefix: list[tuple[int, int]] = []
            for _ in range(horizon):
                e = core.endpoints_code(x, width)
                b = core.ring_boundary_pair(q, m)
                prefix.append((b, e))
                expected_words.add(tuple(prefix))
                x, q, _, _ = core.ring_event_round(rule, width, m, x, q)
            checks += 1
            if trace != expected_words:
                mismatches += 1
            # Verify the enabled-event formula at the initial product vector.
            enabled = enabled_events(product, (x0, q0))
            checks += 1
            if len(enabled) != 1:
                mismatches += 1
    return {
        "rules": list(rules),
        "checks": checks,
        "mismatches": mismatches,
    }


def battery_ca_interface_and_feedback() -> dict[str, Any]:
    checks = 0
    failures = 0
    interface_summary = []
    for rule in range(256):
        for width in (1, 2):
            res = core.verify_ca_interface_embedding(rule, width, horizon=2)
            checks += res["state_checks"] + res["trajectory_checks"]
            failures += res["mismatches"]
        if rule in (0, 1, 27, 30, 51, 90, 110, 204, 255):
            interface_summary.append({"rule": rule, "w1": core.verify_ca_interface_embedding(rule, 1, 1), "w2": core.verify_ca_interface_embedding(rule, 2, 1)})

    fb1 = ring_feedback_sweep(range(256), width=2, m=1, horizon=2)
    fb2 = ring_feedback_sweep(range(256), width=3, m=1, horizon=1)
    checks += fb1["checks"] + fb2["checks"]
    failures += fb1["mismatches"] + fb2["mismatches"]

    bus_summary = []
    for rule in range(256):
        res = core.verify_ring_feedback_bus(rule, width=2, m=1, horizon=2)
        checks += res["checks"]
        failures += res["mismatches"]
        if rule in (0, 1, 27, 30, 51, 90, 110, 204, 255):
            bus_summary.append(res)

    round7 = _round7_bus_trace_check((0, 1, 27, 30, 51, 90, 110, 204, 255), width=2, m=1, horizon=2)
    checks += round7["checks"]
    failures += round7["mismatches"]

    return _battery(
        "ca_interface_embedding_and_ring_feedback",
        checks,
        failures,
        interface_examples=interface_summary,
        ring_feedback_w2_m1_h2=fb1,
        ring_feedback_w3_m1_h1=fb2,
        ring_bus_examples=bus_summary,
        round7_bus_cross_check=round7,
    )


# ---------------------------------------------------------------------------
# Cost units in A and C + observation/feedback factorial
# ---------------------------------------------------------------------------

def battery_cost_units() -> dict[str, Any]:
    r128 = rule128_cost_units()
    affine = affine_support_cost_units()
    ccost = c_cost_unit_witnesses()
    r102 = rule102_queries_vs_channels()
    r51 = ca_rule51_prediction_vs_trace_witness()
    events = event_units_witness()

    checks = 0
    failures = 0
    for row in r128["rows"]:
        checks += 2
        if not row["blackbox_queries_equal_cone_width"]:
            failures += 1
        if not row["slp_visits_within_bound"]:
            failures += 1
    checks += affine["checks"]
    failures += affine["mismatches"]
    checks += ccost["checks"]
    failures += ccost["mismatches"]
    checks += 1
    if not r102["units_incomparable"] or r102["adaptive_verification_mismatches"] != 0:
        failures += 1
    checks += 2
    if r51["prediction_bit_T2"] != 0 or r51["observed_trace_epochs_0_to_2"] != [0, 1, 0]:
        failures += 1
    if not (
        r51["free_clock_persistent_bits"] == 0
        and r51["time_invariant_states"] == 2
        and r51["time_invariant_persistent_bits"] == 1
    ):
        failures += 1
    checks += 3
    if events["horizon_ticks"] != 2 or events["physical_event_count"] != 7:
        failures += 1
    if events["total_wallclock_A"] == events["total_wallclock_B"]:
        failures += 1
    if not events["observed_outputs_equal_A_B"]:
        failures += 1
    return _battery(
        "cost_units_A_and_C",
        checks,
        failures,
        rule128=r128,
        affine_support=affine,
        c_state_and_entry_witnesses=ccost,
        ca_rule51_prediction_vs_trace=r51,
        rule102_queries_vs_channels=r102,
        event_units=events,
    )


def battery_observation_feedback() -> dict[str, Any]:
    factorial = observation_feedback_factorial()
    quotient_witness = observation_quotient_witness()
    checks = 12
    failures = 0
    if factorial["observation_effect_free"] != {"lower": 256, "equal": 0, "higher": 0}:
        failures += 1
    if factorial["feedback_effect_hidden"] != {"lower": 18, "equal": 238, "higher": 0}:
        failures += 1
    if factorial["feedback_effect_visible"] != {"lower": 0, "equal": 256, "higher": 0}:
        failures += 1
    if factorial["feedback_wins_hidden_count"] != 18:
        failures += 1
    if factorial["interaction_rules_count"] != 18:
        failures += 1
    if factorial["rule27_witness"] != {
        "free_hidden": 2,
        "ring_hidden": 1,
        "free_visible": 0,
        "ring_visible": 0,
    }:
        failures += 1
    if factorial["distributions"]["free_hidden"] != {1: 8, 2: 248}:
        failures += 1
    if factorial["distributions"]["ring_hidden"] != {1: 26, 2: 230}:
        failures += 1
    by_obs = {row["observation_map"]: row for row in quotient_witness["rows"]}
    if by_obs["identity"]["layered_class_counts"] != [4, 4, 4]:
        failures += 1
    if by_obs["left_endpoint_only"]["layered_class_counts"] != [4, 3, 2]:
        failures += 1
    if by_obs["constant"]["time_invariant_classes"] != 1:
        failures += 1
    for row in quotient_witness["rows"]:
        if row["layered_transition_errors"] or row["layered_replay_mismatches"] or row["time_invariant_errors"]:
            failures += 1
    return _battery(
        "observation_vs_feedback_factorial",
        checks,
        failures,
        factorial=factorial,
        quotient_witness=quotient_witness,
    )


# ---------------------------------------------------------------------------
# Block-gadget obstructions, CVP reduction witness, H1 arithmetic
# ---------------------------------------------------------------------------

def battery_gadget_reduction() -> dict[str, Any]:
    gadget = block_gadget_obstruction()
    checks = 0
    failures = 0
    left = gadget["rule_full_left_mod3"]
    center = gadget["rule_center_identity"]
    checks += 3
    if left["encodings_checked"] != 24 or left["simulator_count"] != 0:
        failures += 1
    if center["simulator_count"] < 24 or 204 not in center["distinct_binary_rules"]:
        failures += 1
    if left["triple_evaluations"] != 24 * 256 * 27:
        failures += 1
    checks += len(gadget["encoding_lower_bounds"])
    if not all(row["q_le_2powb"] for row in gadget["encoding_lower_bounds"]):
        failures += 1
    rows = gadget["time_dilation_window"]["rows"]
    checks += len(rows)
    for row in rows:
        expected = (1 << min(row["block_width"], row["time_dilation"])) >= row["q"]
        if row["necessary_condition_holds"] != expected:
            failures += 1

    # Small CVP -> TM -> q-ary CA reduction instances (Round-7B compiler).
    from experiments.round7b_hardness.circuits import circuit_from_spec
    from experiments.round7b_hardness.reductions import cvp_reduction

    cvp_rows = []
    cvp_cases = [
        ("not1", 1, [("NOT", 0, None)], [(0,), (1,)]),
        ("and2", 2, [("AND", 0, 1)], [(0, 0), (0, 1), (1, 0), (1, 1)]),
    ]
    for name, n_inputs, specs, inputs in cvp_cases:
        circuit = circuit_from_spec(n_inputs, specs)
        for inp in inputs:
            res = cvp_reduction(circuit, inp)
            cvp_rows.append(
                {
                    "name": name,
                    "input": list(inp),
                    "expected": res["expected"],
                    "tm_output": res["tm_output"],
                    "ca_output": res["ca_output"],
                    "q_ca": res["q_ca"],
                    "rule_table_entries": res["rule_table_entries"],
                    "tm_steps": res["tm_steps"],
                    "target_cell": res["target_cell"],
                    "all_match": res["all_match"],
                }
            )
            checks += 1
            if not res["all_match"]:
                failures += 1

    # Hypothetical H1 succinct-lift arithmetic (same parameters as Round 7).
    from experiments.round7_hardness.core import lift_arithmetic

    lift_rows = []
    for n in range(1, 5):
        for degree in (4, 6):
            q_bits = (n + 2) ** 2
            arith = lift_arithmetic(
                n=n,
                machine_time_exponent_bits=n * n,
                overhead_degree=degree,
                q_bits=q_bits,
            )
            poly_ok = (
                arith["t_ca_bits"] <= 8 * n * n * degree
                and arith["explicit_row_len_bits"] <= 16 * n * n * degree
                and arith["slp_nodes_bits"] <= 16 * n * n + 8
            )
            arith["poly_degree_bound_holds"] = poly_ok
            lift_rows.append(arith)
            checks += 1
            if not poly_ok:
                failures += 1
    return _battery(
        "block_gadget_cvp_reduction_and_H1_arithmetic",
        checks,
        failures,
        block_gadget=gadget,
        cvp_small=cvp_rows,
        h1_arithmetic={
            "rows": lift_rows,
            "all_poly_degree_bounds_hold": all(r["poly_degree_bound_holds"] for r in lift_rows),
            "max_t_ca_bits": max(r["t_ca_bits"] for r in lift_rows),
            "max_slp_nodes_bits": max(r["slp_nodes_bits"] for r in lift_rows),
        },
    )


def run_all_checks() -> dict[str, Any]:
    batteries = [
        battery_model_registry(),
        battery_time_and_periodic(),
        battery_rule_encodings(),
        battery_slp_bridge(),
        battery_invariant_bridges(),
        battery_ca_interface_and_feedback(),
        battery_cost_units(),
        battery_observation_feedback(),
        battery_gadget_reduction(),
    ]
    total_checks = sum(b["checks"] for b in batteries)
    total_failures = sum(b["failures"] for b in batteries)
    return {
        "lane": "X4_model_bridge",
        "parameters": {
            "periodic_rules": 256,
            "periodic_p": [1, 2, 3],
            "periodic_k": 2,
            "periodic_max_t": 2,
            "explicit_to_slp_max_n": 4,
            "explicit_to_slp_max_t": 2,
            "window_line_ring_max_n": 4,
            "window_line_ring_max_t": 2,
            "outside_cone_n": 5,
            "outside_cone_t": 1,
            "interface_rules": 256,
            "interface_w": [1, 2],
            "interface_horizon": 2,
            "ring_feedback_w2_m1_h2_rules": 256,
            "ring_feedback_w3_m1_h1_rules": 256,
            "observation_factorial_w": 2,
            "observation_factorial_h": 2,
            "observation_factorial_rules": 256,
            "block_gadget_q": 3,
            "block_gadget_b": 2,
        },
        "batteries": batteries,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }
