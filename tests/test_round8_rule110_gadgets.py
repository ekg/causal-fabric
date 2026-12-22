"""Tests for Round-8 lane B2: bounded Rule-110 gadget / H1 component checks."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round8_rule110_gadgets import checks as c
from experiments.round8_rule110_gadgets import cts as cts_mod
from experiments.round8_rule110_gadgets import examples as ex
from experiments.round8_rule110_gadgets import r110
from experiments.round8_rule110_gadgets import run_all
from experiments.round8_rule110_gadgets import slp_blocks

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_rule110_gadgets"


def _load_results() -> dict:
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _load_results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    raw = (LANE / "data/results.json").read_bytes()
    assert manifest["command"] == "python3 -m experiments.round8_rule110_gadgets.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["parameters"]["background_census_p_max"] == 14
    assert manifest["parameters"]["glider_seed_len_max"] == 8
    assert committed["lane"] == "round8_rule110_gadgets"
    check_block = committed["checks"]
    assert check_block["total_failures"] == 0
    assert check_block["total_checks"] == 58519
    expected = {
        "bitstep_reference": 254,
        "background_census": 1355,
        "glider_census": 7093,
        "cone_and_window": 25089,
        "slp_encoding": 24100,
        "uniformity": 544,
        "cts": 84,
    }
    for name, count in expected.items():
        battery = check_block["batteries"][name]
        assert battery["checks"] == count
        assert battery["failures"] == 0


def test_no_floats_or_nonfinite_values_in_results():
    def walk(value):
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
        else:
            assert not isinstance(value, float), value

    walk(_load_results())


def test_background_census_and_ether():
    res = _load_results()["checks"]["batteries"]["background_census"]
    assert res["failures"] == 0
    census = res["census"]
    assert census["p_max"] == 14
    rows = {row["p"]: row for row in census["rows"]}
    assert list(rows) == list(range(1, 15))
    assert rows[1]["minimal_period_cycle_count"] == 1
    assert rows[1]["minimal_period_cycles"][0]["representative"] == "0"
    assert rows[2]["minimal_period_cycle_count"] == 0
    assert rows[14]["minimal_period_cycle_count"] == 13
    assert rows[14]["shift_orbit_rep_count"] == 6
    all_cycles = [
        cyc
        for row in census["rows"]
        for cyc in row["minimal_period_cycles"]
    ]
    assert len(all_cycles) == 67
    assert sum(1 for cyc in all_cycles if cyc["min_shift_q"] < cyc["cycle_length"]) == 36
    assert sum(1 for cyc in all_cycles if cyc["min_shift_q"] == cyc["cycle_length"]) == 31
    assert all(cyc["identity_ok"] for cyc in all_cycles)

    ether = res["ether"]
    assert ether["word"] == r110.ETHER_STRING
    assert ether["minimal_spatial_period"] == 14
    assert ether["F_equals_shift_10"] is True
    assert ether["F7_equals_ether"] is True
    assert ether["all_five_checks_ok"] is True
    assert ether["phase_formula_failures"] == 0
    assert ether["shift_phase_orbit_lengths"] == [7, 7]
    assert res["ether_cycle_summary"] == {
        "cycle_length": 7,
        "min_shift_q": 1,
        "shift_s": 10,
        "shift_orbit_cycle_count": 2,
        "two_phase_cycles_even_odd": True,
    }
    # Direct independent checks.
    e = r110.ETHER_BLOCK
    assert r110.evolve_row(e, 110, 1) == r110.shift_row(e, 10)
    assert r110.evolve_row(e, 110, 7) == e
    assert (
        r110.pattern_string(r110.evolve_row(e, 110, 1))
        == ether["phase_rows_t0_to_t7"][1]
    )


def test_glider_census_and_extension():
    res = _load_results()["checks"]["batteries"]["glider_census"]
    assert res["failures"] == 0
    census = res["census"]
    assert census["caps"]["seed_len_max"] == 8
    assert census["caps"]["horizon"] == 60
    assert census["seeds_tested"] == 7028
    assert census["glider_seeds"] == 211
    assert census["seeds_with_empty_defect_at_horizon"] == 1256
    assert census["species_count"] == 16
    assert census["all_phase_lock_ok"] is True
    assert census["by_seed_len"] == {
        "1": {"tested": 14, "glider_seeds": 0},
        "2": {"tested": 42, "glider_seeds": 0},
        "3": {"tested": 98, "glider_seeds": 0},
        "4": {"tested": 210, "glider_seeds": 2},
        "5": {"tested": 434, "glider_seeds": 11},
        "6": {"tested": 882, "glider_seeds": 24},
        "7": {"tested": 1778, "glider_seeds": 55},
        "8": {"tested": 3570, "glider_seeds": 119},
    }
    species = census["species"]
    assert sum(1 for s in species if (s["q"], s["shift_per_q"]) == (3, 2)) == 13
    assert sum(1 for s in species if (s["q"], s["shift_per_q"]) == (7, 0)) == 3
    for s in species:
        assert (s["shift_per_q"] - 10 * s["q"]) % 14 == 0
        assert abs(s["shift_per_q"]) <= s["q"]
        assert s["defect_span_at_t0"] <= 50
    extended = res["extended"]
    assert extended["species_checked"] == 16
    assert extended["species_extended_ok"] == 16
    assert extended["all_ok"] is True
    assert extended["ring_width"] == 448
    assert extended["extended_horizon"] == 120

    # Direct spot check: seed 0111 at offset 12 is the simplest (q=3,d=2) species.
    simplest = next(
        s
        for s in species
        if s["q"] == 3 and s["shift_per_q"] == 2 and s["seed_len"] == 4
    )
    assert simplest["seed_word"] == "0111"
    assert simplest["offset"] == 12
    n = 224
    base = r110.ether_int(n)
    seed_pos = 112 + 12
    bits = int(simplest["seed_word"][::-1], 2)
    initial = (base & ~(((1 << 4) - 1) << seed_pos)) | (bits << seed_pos)
    cur = initial
    base_cur = base
    defects = []
    bases = [base]
    for _ in range(9):
        bases.append(r110.rule110_bitstep(bases[-1], n))
    for t in range(9):
        defects.append(cur ^ bases[t])
        cur = r110.rule110_bitstep(cur, n)
    for t in range(6):
        assert r110.shift_int(defects[t], 2, n) == defects[t + 3]


def test_target_window_cone_and_phase():
    res = _load_results()["checks"]["batteries"]["cone_and_window"]
    assert res["failures"] == 0
    assert res["cone_pairs"] == 72
    assert res["window_predictions"] == 5690
    assert res["padding_predictions"] == 13640
    assert res["flip_predictions"] == 5440
    assert res["ether_window_checks"] == 112
    geo = res["geometry_rows"][3]
    assert geo["ring_width"] == 7
    assert geo["target"] == 3
    assert geo["any_wrap"] is False
    assert geo["evaluations_is_T_squared"] is True
    assert geo["initial_is_ring_width"] is True
    assert geo["evaluations_formula"] == 9

    phase = _load_results()["phase_arithmetic"]
    assert phase["gcd_5_14"] == 1
    assert phase["target_phase_is_permutation"] is True
    assert phase["max_adjustment"] == 13
    assert phase["ring_width_never_divisible_by_14"] is True
    assert phase["all_residues_odd"] is True
    assert set(phase["ring_width_residues_mod_14"].values()) == {
        1, 3, 5, 7, 9, 11, 13
    }
    # Direct small checks.
    row = (1, 0, 1, 1, 0, 1, 0)
    for steps in (0, 1, 2, 3):
        window = tuple(row[(3 - steps + k) % len(row)] for k in range(2 * steps + 1))
        assert r110.predict_ring(row, 110, 3, steps) == r110.predict_open_window(
            window, 110, steps
        )
    for steps in (1, 3, 5):
        work = r110.cone_work_exact(2 * steps + 1, steps, steps)
        assert work["evaluations"] == steps * steps
        assert work["initial_cell_count"] == 2 * steps + 1


def test_slp_encoding_and_truncation():
    res = _load_results()["checks"]["batteries"]["slp_encoding"]
    assert res["failures"] == 0
    assert res["small_cases"] == 2424
    assert res["small_queries"] == 14112
    assert res["huge_queries"] == 27
    assert res["repeat_checks"] == 49
    assert res["slp_cone_checks"] == 144
    huge = {row["name"]: row for row in res["huge_rows"]}
    assert huge["ether_window_T_2p20"]["n"] == str(2 * (1 << 20) + 1)
    assert huge["ether_window_T_2p20"]["accounting"]["nodes"] == 68
    assert huge["ether_window_T_2p20"]["max_query_visits"] == 10
    assert huge["ether_phase13_T_2p40"]["n"] == str((1 << 40) + 13)
    assert huge["ether_phase13_T_2p40"]["accounting"]["nodes"] == 112
    assert huge["block_0110_T_1e12"]["accounting"]["total_bits"] == 1077
    for row in huge.values():
        assert row["nodes_bound_ok"] is True
        assert row["accounting"]["depth"] >= row["max_query_visits"] - 1
    assert res["partial_block_residues"] == [1, 3, 5, 7, 9, 11, 13] * 4
    repeats = {row["k"]: row for row in res["repeat_rows"]}
    assert repeats["1099511627783"]["created_nodes"] == 43
    assert repeats["1099511627783"]["created_nodes_bound"] == 84
    assert repeats["1099511627783"]["root_length"] == str(14 * 1099511627783)

    # Direct builder and point-query checks.
    slp = slp_blocks.SLP()
    block = r110.ETHER_BLOCK
    phase = 5
    seed = (1, 0, 1, 1)
    seed_pos = 3
    n = 17
    root, meta = slp_blocks.periodic_block_seed_row_slp(
        slp, block, phase, seed, seed_pos, n
    )
    expected = slp_blocks.direct_periodic_block_seed_row(
        block, phase, seed, seed_pos, n
    )
    assert slp.expand(root) == expected
    assert meta["actual_length"] == n
    for idx in range(n):
        assert slp.query(root, idx)[0] == expected[idx]
    assert all((2 * t + 1) % 14 != 0 for t in range(14))
    huge_slp = slp_blocks.SLP()
    huge_root, _ = slp_blocks.periodic_block_seed_row_slp(
        huge_slp, block, 0, (0, 1, 1, 1), 1 << 20, 2 * (1 << 20) + 1
    )
    assert huge_slp.query(huge_root, (1 << 20) + 5)[0] == 1
    assert huge_slp.query(huge_root, 0)[0] == 0


def test_uniformity_arithmetic():
    res = _load_results()["checks"]["batteries"]["uniformity"]
    assert res["failures"] == 0
    assert res["parameters"] == {
        "degrees": [1, 2, 4, 6],
        "k_values": [8, 16, 24, 32],
        "machine_factors": [1, 2],
    }
    assert len(res["rows"]) == 32
    assert res["max_slp_nodes"] == 576
    assert res["max_declared_slp_bits"] == 12833
    assert res["max_query_visits"] == 196
    last = next(
        row
        for row in res["rows"]
        if row["k_log2_t"] == 32
        and row["degree"] == 6
        and row["machine_factor"] == 2
    )
    assert last["T_CA_bit_length"] == 188
    assert last["n_bit_length"] == 189
    assert last["slp_nodes"] == 576
    assert last["declared_slp_bits"] == 12833
    assert last["max_query_visits"] == 196
    assert last["expanded"] is False
    assert last["query_ok"] is True
    assert last["nodes_bound_ok"] is True
    for row in res["rows"]:
        assert row["expanded"] is False
        assert row["query_ok"] is True
        assert row["nodes_bound_ok"] is True
        assert row["n_bit_length"] == row["T_CA_bit_length"] + 1
        assert row["T_CA_bit_length"] == (
            (row["k_log2_t"] - 1) * row["degree"]
            + row["machine_factor"].bit_length()
        )


def test_cyclic_tag_system_component():
    res = _load_results()["checks"]["batteries"]["cts"]
    assert res["failures"] == 0
    assert res["trace_steps_checked"] == 33
    assert res["encode_roundtrips"] == 20
    assert res["slp_checks"] == 19
    trace = res["simple_trace"]["trace"]
    assert [(e["t"], e["data"], e["phase"], e["halted"]) for e in trace] == [
        (0, "1", 0, False),
        (1, "1", 1, False),
        (2, "0", 0, False),
        (3, "", 1, True),
    ]
    assert res["simple_trace"]["steps_executed"] == 3
    assert res["simple_trace"]["halted"] is True
    last_slp = res["program_slp_rows"][-1]
    assert last_slp["repeats"] == str(1 << 30)
    assert last_slp["total_len"] == str(20 * (1 << 30))
    assert last_slp["slp_nodes"] == 46
    assert last_slp["queries_ok"] is True
    # Direct CTS spot checks.
    run = cts_mod.run_cts(((1, 1), (1,)), (1,), 4)
    assert [entry["data"] for entry in run["trace"]] == ["1", "11", "11", "111", "111"]
    assert [entry["phase"] for entry in run["trace"]] == [0, 1, 0, 1, 0]
    assert run["steps_executed"] == 4
    # Program table roundtrip.
    app = ((1, 0, 1), (), (0, 1))
    table = cts_mod.program_table_block(app, 3)
    assert cts_mod.decode_program_table_block(table, len(app), 3) == (app,) * 3


def test_claims_ledger_and_obstruction_record():
    path = LANE / "claims.tsv"
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    assert len(rows) == 8
    assert [r["id"] for r in rows] == [f"R8B2-{i:02d}" for i in range(1, 9)]
    assert all(r["owner"] == "round8-b2-gadgets" for r in rows)
    assert all(r["round"] == "8" for r in rows)
    by_id = {r["id"]: r for r in rows}
    assert by_id["R8B2-07"]["status"] == "conjectural"
    assert by_id["R8B2-01"]["status"] == "proved"
    assert "H1" in by_id["R8B2-07"]["claim"]

    results = _load_results()
    coverage = {row["id"]: row for row in results["h1_coverage"]}
    assert coverage["H1-3-simulation-correctness"]["status"] == "not_verified"
    assert coverage["H110-ring-translation-invariant-simulation"]["status"] == "not_refuted_not_verified"
    assert coverage["H1-1-periodic-background"]["status"] == "bounded_component_verified"
    obstruction = results["obstruction_record"]
    assert obstruction["refutations_found"] == []
    assert len(obstruction["what_is_missing_for_H1"]) >= 5
    model = results["model"]
    assert len(model["not_implemented"]) >= 3
    assert model["ether"]["spatial_period"] == 14
    assert model["ether"]["temporal_period"] == 7
    assert ex.phase_arithmetic()["target_phase_is_permutation"] is True
