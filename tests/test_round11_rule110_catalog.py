"""Tests for Round-11 lane A3 (Rule-110 ether glider catalogue and interfaces)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_rule110_catalog import ether
from experiments.round11_rule110_catalog import interfaces
from experiments.round11_rule110_catalog import rules

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_rule110_catalog"
RESULTS_PATH = LANE / "data/results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
TEST_PATH = ROOT / "tests/test_round11_rule110_catalog.py"


@lru_cache(maxsize=None)
def _results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def test_rule_conventions_and_window_updates():
    table = [
        rules.rule_output(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    assert rules.reflected_rule(110) == 124
    for n in (1, 3, 6):
        for x in range(1 << n):
            row = [(x >> i) & 1 for i in range(n)]
            direct = sum(
                rules.rule_output(
                    110, row[(i - 1) % n], row[i], row[(i + 1) % n]
                )
                << i
                for i in range(n)
            )
            assert rules.ring_step_int(x, 110, n, 1) == direct
    # shift_s moves patterns right by s.
    word = "100"
    x = rules.word_to_int(word)
    assert rules.int_to_word(rules.shift_int(x, 1, 3), 3) == "010"
    # step_bits is the exact interior of shrink_row.
    for w in (1, 2, 5, 7):
        for x in (0, 1, (1 << w) - 1, 0b101011 & ((1 << w) - 1)):
            for n_l, n_r in ((1, 1), (0, 2), (2, 0)):
                for u in range(1 << (n_l + n_r)):
                    row = [(u >> j) & 1 for j in range(n_l)]
                    row += [(x >> j) & 1 for j in range(w)]
                    row += [(u >> (n_l + j)) & 1 for j in range(n_r)]
                    expected = rules.shrink_row(row, 110, 1)
                    got = rules.step_bits(x, w, u, n_l, n_r, 110)
                    assert rules.int_to_word(got, w) == "".join(
                        str(b) for b in expected
                    )


def test_ether_discovery_selects_rule_derived_word():
    res = _results()
    bg = res["ether"]["background"]
    assert bg["word"] == "00010011011111"
    assert (bg["p"], bg["s"], bg["s_signed"], bg["temporal_period"]) == (
        14,
        10,
        -4,
        7,
    )
    census = res["ether"]["census"]
    assert census["failures"] == 0 and census["basin_failures"] == 0
    words = sorted(c["word"] for c in census["candidates"])
    assert words == ["00010011011111", "00101111", "001111011", "0111"]
    fit = res["ether"]["observation_selection"]
    assert fit["selected_word"] == "00010011011111"
    scores = {s["word"]: s for s in fit["scores"]}
    assert scores["00010011011111"]["agreement_fraction"] == "16251/28000"
    assert scores["0111"]["agreement_fraction"] == "4407/8000"
    ver = res["ether"]["verification"]
    assert ver["F_word_equals_shift_s_word"]
    assert ver["F_temporal_period_equals_word"]
    assert ver["minimal_spatial_period"] == 14
    assert ver["phase_formula_failures"] == 0
    assert ver["phase_formula_checks"] == 98
    # Re-run the rule-derived discovery directly and verify the phase formula.
    direct = ether.discover_ether()
    assert direct["background"]["word"] == "00010011011111"
    assert direct["census"]["failures"] == 0
    w_int = direct["background"]["word_int"]
    assert rules.ring_step_int(w_int, 110, 14, 1) == rules.shift_int(
        w_int, 10, 14
    )
    assert rules.ring_step_int(w_int, 110, 14, 7) == w_int
    for t in range(7):
        row = rules.ring_step_int(w_int, 110, 14, t)
        for i in range(14):
            assert ((row >> i) & 1) == int(
                direct["background"]["word"][(i - 10 * t) % 14]
            )


def test_scan_counts_and_species_table():
    res = _results()
    scan = res["scan"]
    assert scan["seeds_tested"] == 7028
    assert scan["seeds_accepted"] == 194
    assert scan["seeds_rejected"] == 6834
    assert scan["full_shift_failures"] == 0
    assert scan["species_count"] == 12
    assert sum(v["tested"] for v in scan["by_seed_len"].values()) == 7028
    assert sum(v["accepted"] for v in scan["by_seed_len"].values()) == 194
    assert sum(v["rejected"] for v in scan["by_seed_len"].values()) == 6834
    cats = res["catalogue"]
    assert [e["id"] for e in cats] == [f"S{i:02d}" for i in range(1, 13)]
    assert sum(e["occurrences"] for e in cats) == 194
    assert sum(1 for e in cats if e["q"] == 3 and e["d"] == 2) == 10
    assert sum(1 for e in cats if e["q"] == 7 and e["d"] == 0) == 2
    for e in cats:
        shapes = e["canonical_shape_cycle"]
        assert len(shapes) == e["q"]
        for shape in shapes:
            assert shape == sorted(shape)
            assert shape[0] == 0
        sizes = [len(shape) for shape in shapes]
        spans = [shape[-1] + 1 for shape in shapes]
        assert sizes == e["defect_sizes_by_phase"]
        assert spans == e["defect_spans_by_phase"]
        assert e["min_window_width_periodic"] == max(spans)
        assert e["min_window_width_balanced"] >= e["min_window_width_periodic"]
        assert e["block_time_min_window_width"] == min(spans)
        rotations = [
            tuple(tuple(s) for s in shapes[r:] + shapes[:r])
            for r in range(e["q"])
        ]
        assert tuple(tuple(s) for s in shapes) == min(rotations)
        assert sum(e["balanced_schedule_increments"]) == e["d"]
        assert e["witness_checks"]["translation_failures"] == 0
        assert e["witness_checks"]["natural_transition_failures"] == 0


def test_species_catalog_hashes_and_canonical_keys():
    res = _results()
    for e in res["catalogue"]:
        assert e["phase_locked"] is True
        assert e["ether_frame"]["residue_mod_p"] == 0
        assert e["ether_frame"]["phase_locked"] is True
        assert e["lab_velocity"]["exact"] == (
            "0"
            if e["d"] == 0
            else f"{e['d']}/{e['q']}"
        )
        for key in (
            "canonical_shape_cycle_sha256",
            "window_word_cycle_sha256",
            "defect_support_in_window_cycle_sha256",
            "natural_boundary_cycle_sha256",
            "spacetime_sha256",
            "initial_ring_row_sha256",
        ):
            value = e["hashes"][key]
            assert len(value) == 64
            int(value, 16)
        assert e["reflection"]["reflected_rule"] == 124
        assert e["reflection"]["partner_id"] is None
        assert e["reflection"]["self_reflection"] is False
        assert len(e["window_words_cycle"]) == e["q"]
    s01 = res["catalogue"][0]
    assert (s01["q"], s01["d"]) == (3, 2)
    assert s01["min_window_width_periodic"] == 7
    assert s01["canonical_phase_shift_rotations"] == 2
    assert s01["window_words_cycle"] == ["1101110", "1110111", "1011101"]
    assert (
        s01["hashes"]["spacetime_sha256"]
        == "710dd9d8aaef8d9584b371e025de521208669ab41a94cb6c1ecae1bd8b21d3b8"
    )
    assert (
        s01["hashes"]["initial_ring_row_sha256"]
        == "0dc4fee9133e74548e8a2123325bb72891d52618f8e7140257e562d4f14d83d6"
    )


def test_minimal_window_width_theorem_and_leakage():
    res = _results()
    for e in res["catalogue"]:
        spans = e["defect_spans_by_phase"]
        theorem = e["periodic_width_theorem"]
        assert theorem["min_width"] == max(spans)
        assert theorem["min_phase_span"] == min(spans)
        assert theorem["phase_spans"] == spans
        assert e["min_window_width_periodic"] == max(spans)
        leak = e["narrow_window_leakage"]
        table = {row["width"]: row["min_exterior_defect_cells"] for row in leak["table"]}
        assert table[e["min_window_width_periodic"]] == 0
        assert all(
            cells > 0
            for width, cells in table.items()
            if width < e["min_window_width_periodic"]
        )
        assert leak["positive_below_periodic_min"] is True
        assert leak["zero_at_periodic_min"] is True
        # Independent check of the exact width formula from canonical shapes.
        assert e["min_window_width_periodic"] == max(
            shape[-1] + 1 for shape in e["canonical_shape_cycle"]
        )
    s01_leak = {
        row["width"]: row["min_exterior_defect_cells"]
        for row in res["catalogue"][0]["narrow_window_leakage"]["table"]
    }
    assert s01_leak == {1: 8, 2: 5, 3: 4, 4: 3, 5: 1, 6: 1, 7: 0, 8: 0}
    s08 = next(e for e in res["catalogue"] if e["id"] == "S08")
    assert (s08["min_window_width_periodic"], s08["min_window_width_balanced"]) == (
        14,
        15,
    )


def test_per_step_interface_and_quotient_exactness():
    res = _results()
    by_id = {e["id"]: e for e in res["catalogue"]}
    ifaces = res["interfaces"]
    for e in res["catalogue"]:
        iface = ifaces[e["id"]]
        assert iface["frame"]["input_bits_per_step"] == 2
        assert iface["frame"]["input_alphabet_size"] == 4
        assert iface["reachable_states_from_object_orbit"] <= iface[
            "state_space_total"
        ]
        assert iface["reachable_within_declared_cap"] is True
        assert iface["reachable_states_from_object_orbit"] <= 250000
        qw = iface["quotients"]["window_word"]
        qe = iface["quotients"]["edge_ports"]
        assert qw["quotient_states"] <= iface["reachable_states_from_object_orbit"]
        assert qe["quotient_states"] <= iface["reachable_states_from_object_orbit"]
        assert qw["output_bits"] == e["min_window_width_balanced"]
        assert qe["output_bits"] == 2
        assert qw["object_phase_classes_distinct"] <= e["q"]
    # Direct recomputation for the minimal species S01.
    s01 = by_id["S01"]
    phase_states = s01["object_phase_states"]
    w = s01["min_window_width_balanced"]
    inc = tuple(s01["balanced_schedule_increments"])
    q = s01["q"]
    for r in range(q):
        nxt = rules.step_bits(
            phase_states[r]["window_word_int"],
            w,
            phase_states[r]["natural_input_int"],
            phase_states[r]["n_left"],
            phase_states[r]["n_right"],
            rules.RULE110,
        )
        assert nxt == phase_states[(r + 1) % q]["window_word_int"]
    graph = interfaces.PerStepGraph(rules.RULE110, q, s01["d"], w, inc)
    size = graph.size
    starts = [
        r * size + phase_states[r]["window_word_int"] for r in range(q)
    ]
    reachable = graph.reachable(starts, 250000)
    assert len(reachable) == ifaces["S01"]["reachable_states_from_object_orbit"] == 336
    q_word = interfaces.moore_refine(
        reachable, graph.row, lambda sid: sid % size
    )
    q_edge = interfaces.moore_refine(
        reachable, graph.row, lambda sid: interfaces.edge_output_int(sid % size, w)
    )
    assert q_word["quotient_states"] == ifaces["S01"]["quotients"]["window_word"]["quotient_states"] == 336
    assert q_edge["quotient_states"] == ifaces["S01"]["quotients"]["edge_ports"]["quotient_states"] == 295
    block = res["block_step_reference"]
    assert block["all_states_quotient"]["quotient_states"] == 128
    assert block["reachable_states_from_object"] == 112
    assert block["reachable_quotient"]["quotient_states"] == 112
    assert block["natural_orbit_quotient_states"] == 1
    assert block["functional_input_bit_influence"] == [
        False, True, True, True, True, True
    ]
    assert block["functional_input_interface_bits"] == 5
    assert block["fixed_points_count"] == 9
    assert (
        block["all_states_quotient"]["fingerprint_sha256"]
        == "b8c60e20e3cd72bad66473744770663990436e97ab48073f10b55f834bed1186"
    )


def test_cybernetic_summaries():
    res = _results()
    by_id = {res["catalogue"][i]["id"]: res["catalogue"][i] for i in range(12)}
    for sid in by_id:
        iface = res["interfaces"][sid]
        sensors = iface["sensors"]
        counts = sensors["input_bit_future_edge_channel_counts"]
        influence = sensors["input_bit_influences_future_edge_output"]
        assert len(counts) == 2 and len(influence) == 2
        assert [c > 0 for c in counts] == influence
        assert len(sensors["natural_input_cycle"]) == by_id[sid]["q"]
        actuators = iface["actuators"]
        assert actuators["edge_bit_state_controlled"] == [True, True]
        assert actuators["edge_words_realized_count"] == 4
        assert len(actuators["single_window_bit_flip_channel_counts"]) == by_id[sid][
            "min_window_width_balanced"
        ]
        env = iface["environment"]
        assert env["constant_inputs_preserving_object_orbit"] == []
        assert env["object_window_is_natural_fixed_point"] is True
        assert env["object_window_basin_size_within_reachable"] >= 1
        assert env["first_step_recovered_count"] in (1, 2)
    assert res["interfaces"]["S01"]["sensors"][
        "input_bit_future_edge_channel_counts"
    ] == [11, 10]
    assert res["interfaces"]["S01"]["actuators"][
        "single_window_bit_flip_channel_counts"
    ] == [0, 6, 5, 3, 4, 1, 10]
    s08 = res["interfaces"]["S08"]["sensors"]
    assert s08["input_bit_future_edge_channel_counts"] == [0, 21]
    assert s08["input_bit_influences_future_edge_output"] == [False, True]


def test_frame_and_block_pair_alternatives():
    res = _results()
    for e in res["catalogue"]:
        pairs = {(row["q"], row["d"]) for row in e["valid_block_pairs"]["valid_pairs"]}
        if e["q"] == 3:
            assert pairs == {(3, 2), (6, 4), (9, 6)}
        else:
            assert pairs == {(7, 0)}
        assert e["valid_block_pairs"]["minimal_pair"] == {
            "q": e["q"],
            "d": e["d"],
        }
        assert e["frame_width_table"][
            "own_velocity_width_consistent_for_horizons_ge_q"
        ] is True
    s01 = res["catalogue"][0]
    assert s01["valid_block_pairs"]["checks"] == 387
    table = s01["frame_width_table"]["width_by_velocity_and_horizon"]
    assert table["2/3"] == {"3": 7, "6": 7, "9": 7, "12": 7}
    assert table["0"] == {"3": 9, "6": 11, "9": 13, "12": 15}
    assert table["1"] == {"3": 8, "6": 9, "9": 10, "12": 11}
    bad = res["alternatives"]["inadmissible_ether_frame_velocities"]
    assert sorted(entry["velocity_raw_residue"] for entry in bad) == [10]
    assert sorted(entry["velocity_signed"] for entry in bad) == [-4]
    growth = res["alternatives"]["window_growth_scan"]["rows"]
    assert [row["window_width"] for row in growth] == [7, 8, 9, 10]
    assert [row["reachable_states"] for row in growth] == [336, 639, 1215, 2304]
    assert [row["quotient_states_edge_readout"] for row in growth] == [
        295, 542, 994, 1824
    ]


def test_negative_controls_and_reflection():
    res = _results()
    controls = res["negative_controls"]
    r30 = controls["rule30_scan"]
    assert r30["seeds_tested"] == 502
    assert r30["seeds_accepted"] == 0
    assert r30["species_count"] == 0
    nonselected = {
        row["word"]: row for row in controls["nonselected_background_scans"]["scans"]
    }
    assert nonselected["0111"]["seeds_accepted"] == 738
    assert nonselected["0111"]["species_count"] == 6
    assert nonselected["0111"]["seeds_tested"] == 2008
    assert nonselected["00101111"]["seeds_accepted"] == 0
    assert nonselected["00101111"]["seeds_tested"] == 4016
    assert nonselected["001111011"]["seeds_accepted"] == 0
    assert nonselected["001111011"]["seeds_tested"] == 4518
    rr = controls["random_rows"]
    assert rr["trials"] == 32
    assert rr["rows_with_localized_defect_at_t0"] == 0
    assert rr["rows_with_valid_block_pair"] == 0
    fixed = controls["fixed_point_windows"]
    assert fixed["fixed_points_count"] == 9
    assert fixed["hits"] == 3
    refl = controls["reflection_rule"]
    assert refl["reflected_rule"] == 124
    assert refl["is_reflection_symmetric"] is False
    assert res["alternatives"]["reflection_matches_in_catalogue"] == 0
    assert res["checks_summary"]["total_failures"] == 0


def test_ether_phase_robustness_and_checks_summary():
    res = _results()
    for e in res["catalogue"]:
        rob = e["ether_phase_robustness"]
        assert rob["rotations_checked"] == 14
        assert rob["checks"] == 28
        assert rob["failures"] == 0
    summary = res["checks_summary"]
    assert summary["phase_robustness_checks"] == 336
    assert summary["phase_robustness_failures"] == 0
    assert summary["witness_translation_failures"] == 0
    assert summary["window_containment_failures"] == 0
    assert summary["natural_transition_failures"] == 0
    assert summary["scan_full_shift_failures"] == 0
    assert summary["ether_phase_formula_failures"] == 0
    assert summary["total_failures"] == 0


def test_claims_schema_and_manifest_hashes():
    header_expected = [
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
    lines = CLAIMS_PATH.read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == header_expected
    assert len(lines) == 16
    statuses = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    ids = []
    for line in lines[1:]:
        parts = line.split("\t")
        assert len(parts) == 9, parts[0]
        assert parts[0].isdigit()
        ids.append(parts[0])
        assert parts[2] in statuses
        assert parts[7] == "round11-rule110-catalog"
        assert parts[8] == "11"
        assert all(field.strip() for field in parts)
    assert ids == [f"{i:02d}" for i in range(1, 16)]
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round11-rule110-catalog"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round11_rule110_catalog.run_all"
    assert manifest["results_sha256"] == _sha256_file(RESULTS_PATH)
    hashes = manifest["source_sha256"]
    required = {
        "experiments/round11_rule110_catalog/__init__.py",
        "experiments/round11_rule110_catalog/rules.py",
        "experiments/round11_rule110_catalog/ether.py",
        "experiments/round11_rule110_catalog/species.py",
        "experiments/round11_rule110_catalog/interfaces.py",
        "experiments/round11_rule110_catalog/controls.py",
        "experiments/round11_rule110_catalog/run_all.py",
        "experiments/round11_rule110_catalog/notes.md",
        "experiments/round11_rule110_catalog/claims.tsv",
        "tests/test_round11_rule110_catalog.py",
    }
    assert required.issubset(set(hashes))
    for rel, expected in hashes.items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256_file(path) == expected, rel
    assert _sha256_file(TEST_PATH) == hashes[
        "tests/test_round11_rule110_catalog.py"
    ]
