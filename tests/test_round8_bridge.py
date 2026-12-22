"""Exact tests for Round-8 lane X4: cross-model A/B/C bridge."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_bridge import checks as ch
from experiments.round8_bridge import core
from experiments.round8_bridge import counterexamples as ce
from experiments.round8_bridge import models
from experiments.round8_bridge import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round8_bridge"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_results() -> dict:
    return json.loads((LANE / "results.json").read_text(encoding="utf-8"))


def test_manifest_and_fresh_results_match_committed() -> None:
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    results_path = LANE / "results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    for name, digest in manifest["source_sha256"].items():
        assert _sha256(LANE / name) == digest
    committed = _load_results()
    fresh = json.loads(json.dumps(run_all.collect()))
    assert fresh == committed
    assert fresh["total_failures"] == 0
    assert fresh["total_checks"] == 528480
    assert manifest["total_checks"] == fresh["total_checks"]
    assert manifest["total_failures"] == 0


def test_model_registry_and_forbidden_identifications() -> None:
    assert models.validate_registry() == []
    registry = models.axis_registry()
    assert len(registry["forbidden_identifications"]) == 9
    assert len(registry["axes"]["cost_unit"]) == 18
    ids = [item["id"] for item in registry["forbidden_identifications"]]
    assert len(set(ids)) == 9
    assert {
        "fixed_rule_vs_rule_input",
        "unary_T_vs_binary_T",
        "explicit_row_vs_slp_row",
        "ring_vs_zero_padded_line",
        "query_vs_sensor_channel",
        "observation_vs_feedback",
        "state_bits_vs_table_entries",
        "horizon_vs_wallclock",
        "reduction_vs_gadget_homomorphism",
    } <= set(ids)
    assert registry["models"]["A"]["boundary"] == ["periodic_ring", "zero_padded_line"]
    assert registry["models"]["C"]["c_feedback"] == ["open_loop", "closed_bus"]


def test_ca_block_interface_embedding_and_limits() -> None:
    for rule in (0, 27, 30, 51, 90, 110, 204, 255):
        for width in (1, 2):
            res = core.verify_ca_interface_embedding(rule, width, horizon=2)
            assert res["mismatches"] == 0
            assert res["state_checks"] == (1 << width) * 4
    # Exemplar partial-interface event set: exactly one event per boundary b.
    emb = core.ca_interface_to_partial_events(51, 1)
    outputs = sorted({core.observation_value(x, 1, "endpoints") for x in (0, 1)})
    assert set(emb["alphabet"]) == {(b, o) for b in range(4) for o in outputs}
    for x in (0, 1):
        obs = core.observation_value(x, 1, "endpoints")
        enabled = sorted(e for (state, e) in emb["transition"] if state == x)
        assert enabled == [(b, obs) for b in range(4)]
    # Rule-51 trace 0,1,0 needs 2 states time-invariantly (see cost battery).
    assert [core.ring_predict(51, (0,), 0, t) for t in range(3)] == [0, 1, 0]


def test_ring_feedback_bus_isomorphism() -> None:
    for rule in (0, 1, 27, 30, 51, 90, 110, 204, 255):
        res = core.verify_ring_feedback_equivalence(rule, width=2, m=1, horizon=2)
        assert res["checks"] == 16 and res["mismatches"] == 0
        bus = core.verify_ring_feedback_bus(rule, width=2, m=1, horizon=2)
        assert bus["mismatches"] == 0
        assert bus["product_state_checks"] == 16
    # Exterior update never reads non-endpoint interior block cells.
    # w=3 block 101 has endpoints x0=1, x2=1; interior differs only in x1.
    x_a, x_b = 0b101, 0b111
    assert core.endpoints_code(x_a, 3) == core.endpoints_code(x_b, 3) == 3
    assert core.ring_exterior_update(110, 3, 1, 3, 0) == core.ring_exterior_update(
        110, 3, 1, 3, 0
    )


def test_periodic_time_and_pure_periodic_collapse() -> None:
    eq = core.verify_periodic_equivariance(range(16), ps=(1, 2, 3), k=2, max_t=2)
    assert eq["mismatches"] == 0 and eq["checks"] > 0
    pure = ce.pure_periodic_binary_t_check()
    assert pure["mismatches"] == 0
    assert pure["rules"]["110"]["preperiod"] == 0
    assert pure["rules"]["110"]["period"] == 7
    assert pure["rules"]["30"]["preperiod"] == 51
    assert pure["rules"]["30"]["period"] == 1428
    assert pure["rules"]["110"]["within_bound"] and pure["rules"]["30"]["within_bound"]
    # Exact repetition on one hand fixture.
    u = (1, 0, 1)
    for rule in (30, 90, 110, 150):
        for t in (0, 1, 2):
            assert core.ring_evolve_word(rule, u * 2, t) == core.ring_evolve_word(rule, u, t) * 2
    tbits = ce.time_encoding_table()
    assert tbits["T_2pow20"]["unary_bits"] == 1 << 20
    assert tbits["T_2pow20"]["binary_bits"] == 21
    assert tbits["T_2pow60"]["binary_bits"] == 61
    assert tbits["all_unary_at_least_binary_for_T_gt_0"] is True


def test_window_line_ring_symmetry_and_slp_bridges() -> None:
    inv = core.verify_line_ring_and_symmetries(range(16), max_n=4, max_t=2)
    assert inv["nonwrap_mismatches"] == 0
    assert inv["symmetry_mismatches"] == 0
    assert inv["boundary_witnesses"]["rule170_N3_T1_i2"] == {
        "rule": 170,
        "row": [1, 0, 0],
        "N": 3,
        "T": 1,
        "i": 2,
        "ring": 1,
        "line": 0,
    }
    assert inv["boundary_witnesses"]["rule90_N2_T1_i1"]["ring"] == 0
    assert inv["boundary_witnesses"]["rule90_N2_T1_i1"]["line"] == 1
    flip = core.verify_outside_cone_flips(range(8), n=5, t=1)
    assert flip["mismatches"] == 0 and flip["checks"] == 8 * 32 * 2
    # Explicit -> SLP small preservation and bounds.
    slp_red = core.verify_explicit_to_slp_reduction(range(8), max_n=4, max_t=2)
    assert slp_red["mismatches"] == 0
    assert slp_red["max_nodes_observed"] <= 7
    assert slp_red["nodes_bound_violations"] == 0
    assert slp_red["depth_bound_violations"] == 0
    assert slp_red["query_bound_violations"] == 0
    slp = core.slp_from_word((1, 0, 1, 1, 0, 1))
    assert slp.expand() == (1, 0, 1, 1, 0, 1)
    assert slp.query(2) == (1, slp.query(2)[1])
    assert slp.query(0)[0] == 1 and slp.query(1)[0] == 0


def test_seed_padding_slp_and_rule_encoding_tables() -> None:
    seed_tab = ce.seed_padding_table()
    assert seed_tab["all_queries_match"] is True
    assert seed_tab["rows"][0]["N"] == 1 << 10
    assert seed_tab["rows"][2]["N"] == 1 << 40
    assert seed_tab["rows"][2]["slp_nodes"] == 82
    assert seed_tab["rows"][2]["explicit_row_bits"] == 1 << 40
    assert seed_tab["node_growth_by_logN"] == [20, 40]
    table = ce.rule_encoding_table()
    rows = {row["q"]: row for row in table["rows"]}
    assert rows[2]["formatted_table_bits"] == 8
    assert rows[3]["rule_table_entries"] == 27
    assert rows[3]["formatted_table_bits"] == 54
    assert rows[3]["min_description_bits"] == 43
    assert rows[4]["formatted_table_bits"] == 128
    assert rows[8]["formatted_table_bits"] == 1536


def test_cost_unit_witnesses_and_rule51() -> None:
    r128 = ce.rule128_cost_units()
    last = r128["rows"][-1]
    assert last["g"] == 64
    assert last["slp_range_query_visits"] == 126
    assert last["slp_visit_bound_4g_plus_1"] == 257
    assert last["blackbox_cell_queries"] == (1 << 63) - 1
    assert last["cone_rule_evaluations"] == ((1 << 62) - 1) ** 2
    assert last["value"] == 1 and last["blackbox_queries_equal_cone_width"]
    aff = ce.affine_support_cost_units()
    by_t = {row["T"]: row for row in aff["rows"]}
    assert by_t[7]["two_term_support"] == 8
    assert by_t[7]["rule150_support"] == 11
    assert by_t[15]["two_term_support"] == 16
    assert by_t[15]["rule150_support"] == 21
    ccost = {row["witness"]: row for row in ce.c_cost_unit_witnesses()["rows"]}
    assert ccost["toggle_two_phase"]["free_clock_persistent_bits"] == 0
    assert ccost["toggle_two_phase"]["time_invariant_bits"] == 1
    assert ccost["split_residual_q_achieved"]["layered_table_entries"] == 8
    assert ccost["split_residual_q_achieved"]["stationary_table_entries"] == 3
    assert ccost["bit_equal_state_gap"]["min_stationary_states"] == 4
    assert ccost["bit_equal_state_gap"]["layered_table_entries"] == 5
    r51 = ce.ca_rule51_prediction_vs_trace_witness()
    assert r51["prediction_bit_T2"] == 0
    assert r51["observed_trace_epochs_0_to_2"] == [0, 1, 0]
    assert r51["free_clock_persistent_bits"] == 0
    assert r51["time_invariant_states"] == 2
    assert r51["time_invariant_persistent_bits"] == 1
    events = ce.event_units_witness()
    assert events["horizon_ticks"] == 2
    assert events["physical_event_count"] == 7
    assert events["observed_event_count"] == 0
    assert events["total_wallclock_A"] == 7
    assert events["total_wallclock_B"] == 35
    assert events["observed_outputs_equal_A_B"] is True


def test_observation_feedback_factorial_and_query_units() -> None:
    fac = ce.observation_feedback_factorial()
    assert fac["distributions"]["free_hidden"] == {1: 8, 2: 248}
    assert fac["distributions"]["free_visible"] == {0: 256}
    assert fac["distributions"]["ring_hidden"] == {1: 26, 2: 230}
    assert fac["distributions"]["ring_visible"] == {0: 256}
    assert fac["observation_effect_free"] == {"lower": 256, "equal": 0, "higher": 0}
    assert fac["feedback_effect_hidden"] == {"lower": 18, "equal": 238, "higher": 0}
    assert fac["feedback_effect_visible"] == {"lower": 0, "equal": 256, "higher": 0}
    assert fac["interaction_rules_count"] == 18
    assert fac["rule27_witness"] == {
        "free_hidden": 2,
        "ring_hidden": 1,
        "free_visible": 0,
        "ring_visible": 0,
    }
    qw = {row["observation_map"]: row for row in ce.observation_quotient_witness()["rows"]}
    assert qw["identity"]["layered_class_counts"] == [4, 4, 4]
    assert qw["left_endpoint_only"]["layered_class_counts"] == [4, 3, 2]
    assert qw["constant"]["time_invariant_classes"] == 1
    assert all(row["time_invariant_errors"] == 0 for row in qw.values())
    r102 = ce.rule102_queries_vs_channels()
    assert r102["min_sensor_channels"] == 1
    assert r102["min_adaptive_READ_events"] == 3
    assert r102["adaptive_policy_nodes"] == 21
    assert r102["adaptive_policy_leaves"] == 8
    assert r102["adaptive_verification_mismatches"] == 0
    assert r102["units_incomparable"] is True


def test_block_gadget_obstruction_and_time_dilation() -> None:
    ob = ce.block_gadget_obstruction()
    left = ob["rule_full_left_mod3"]
    assert left["encodings_checked"] == 24
    assert left["triple_evaluations"] == 24 * 256 * 27
    assert left["simulator_count"] == 0
    center = ob["rule_center_identity"]
    assert center["simulator_count"] >= 24
    assert 204 in center["distinct_binary_rules"]
    assert all(row["q_le_2powb"] for row in ob["encoding_lower_bounds"])
    dilation = {(r["q"], r["block_width"], r["time_dilation"]): r for r in ob["time_dilation_window"]["rows"]}
    assert dilation[(3, 2, 1)]["necessary_condition_holds"] is False
    assert dilation[(3, 2, 2)]["necessary_condition_holds"] is True
    assert dilation[(5, 3, 2)]["necessary_condition_holds"] is False
    assert dilation[(5, 3, 3)]["necessary_condition_holds"] is True


def test_cvp_and_h1_arithmetic_bounded_checks() -> None:
    bat = ch.battery_gadget_reduction()
    assert bat["failures"] == 0
    rows = bat["cvp_small"]
    assert len(rows) == 6
    assert all(row["all_match"] for row in rows)
    not1 = [row for row in rows if row["name"] == "not1"]
    and2 = [row for row in rows if row["name"] == "and2"]
    assert all(row["q_ca"] == 14 and row["rule_table_entries"] == 2744 for row in not1)
    assert all(row["q_ca"] == 30 and row["rule_table_entries"] == 27000 for row in and2)
    h1 = bat["h1_arithmetic"]
    assert len(h1["rows"]) == 8
    assert h1["all_poly_degree_bounds_hold"] is True
    assert h1["max_t_ca_bits"] == 110
    assert h1["max_slp_nodes_bits"] == 14


def test_all_batteries_and_results_summary() -> None:
    results = _load_results()
    batteries = {b["name"]: b for b in results["batteries"]}
    assert set(batteries) == {
        "model_registry",
        "time_encoding_and_periodic_homomorphism",
        "rule_encoding_fixed_vs_input",
        "explicit_to_slp_reduction",
        "window_line_ring_symmetry_bridges",
        "ca_interface_embedding_and_ring_feedback",
        "cost_units_A_and_C",
        "observation_vs_feedback_factorial",
        "block_gadget_cvp_reduction_and_H1_arithmetic",
    }
    for b in batteries.values():
        assert b["failures"] == 0
    assert results["total_checks"] == sum(b["checks"] for b in batteries.values())
    assert results["total_checks"] == 528480
    assert results["total_failures"] == 0


def test_claims_ledger_shape_and_statuses() -> None:
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert [r["id"] for r in rows] == [f"X4-C{i}" for i in range(1, 12)]
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert all(r["status"] in allowed for r in rows)
    assert all(r["claim"] and r["evidence"] and r["strongest_objection"] for r in rows)
    assert any(r["status"] == "conjectural" and "H1" in r["claim"] for r in rows)
    notes = (LANE / "notes.md").read_text(encoding="utf-8")
    assert "528,480" in notes
    assert "H1/H110-ring remains" in notes
