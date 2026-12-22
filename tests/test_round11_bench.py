"""Tests for Round-11 lane `bench` (deterministic exact ECA benchmark)."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_bench import bench
from experiments.round11_bench import rules

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_bench"


@lru_cache(maxsize=None)
def _results():
    return bench.collect()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find_cert(results, background_id, species_sha):
    for cert in results["species_certificates"]:
        if cert["background_id"] == background_id and cert["species_sha256"] == species_sha:
            return cert
    raise AssertionError("certificate not found")


def test_rule_conventions_and_independent_simulator():
    assert rules.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255)
    # Truth tables from the rule bit formula.
    table110 = [
        rules.rule_output(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table110 == [0, 1, 1, 1, 0, 1, 1, 0]
    table184 = [
        rules.rule_output(184, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table184 == [0, 0, 0, 1, 1, 1, 0, 1]
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert rules.rule_output(54, l, c, h) == ((l | h) ^ c)
                assert rules.rule_output(90, l, c, h) == (l ^ h)
                assert rules.rule_output(0, l, c, h) == 0
                assert rules.rule_output(255, l, c, h) == 1
    # Bitwise ring/padded-line fast paths agree with independent tuple simulation.
    for rule in rules.PANEL:
        for n in (1, 4, 5):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = rules.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                assert rules.ring_step_int(x, rule, n, 1) == exp_int
        for row in ([1, 0, 1, 1, 0, 0, 1], [0, 1, 1, 0, 1, 0, 0, 1]):
            x = sum(b << i for i, b in enumerate(row))
            exp = rules.tuple_padded_line_step(row, rule)
            exp_int = sum(b << i for i, b in enumerate(exp))
            assert rules.padded_line_step_int(x, rule, len(row), 1) == exp_int
    # shift_s moves a pattern right by s.
    assert rules.int_to_word(rules.shift_int(rules.word_to_int("001"), 1, 3), 3) == "100"
    assert rules.int_to_word(rules.shift_int(rules.word_to_int("100"), -1, 3), 3) == "001"
    # Tuple ring simulation is self-consistent.
    rows = rules.tuple_ring_sim([1, 0, 1, 0], 90, 3)
    assert rows[0] == [1, 0, 1, 0]
    assert rows[1] == [0, 0, 0, 0]


def test_background_census_and_phase_formulas():
    res = _results()
    bc = res["background_census"]
    assert bc["total_candidates"] == 397
    assert bc["total_checks"] == 61166
    assert bc["total_failures"] == 0
    per_rule = {row["rule"]: row["candidate_count"] for row in bc["rows"]}
    assert per_rule == {110: 5, 54: 6, 184: 353, 30: 5, 45: 5, 22: 7, 90: 14, 0: 1, 255: 1}
    c110 = rules.census_backgrounds(110, 14)
    assert c110["failures"] == 0
    ether = next(c for c in c110["candidates"] if c["word"] == "00010011011111")
    assert (ether["p"], ether["s"], ether["signed_s"], ether["temporal_period"]) == (14, 10, -4, 7)
    # Direct phase-formula verification with tuple simulation.
    x = rules.word_to_int(ether["word"])
    row = [(x >> i) & 1 for i in range(14)]
    rows = rules.tuple_ring_sim(row, 110, ether["temporal_period"])
    for t in range(ether["temporal_period"]):
        for i in range(14):
            assert rows[t][i] == int(ether["word"][(i - ether["s"] * t) % 14])
        if t + 1 < len(rows):
            assert rows[t + 1] == rules.tuple_ring_step(rows[t], 110)
    # Rule-184 background 01 and minimal-period filtering.
    c184 = rules.census_backgrounds(184, 4)
    cand01 = next(c for c in c184["candidates"] if c["word"] == "01")
    assert (cand01["p"], cand01["s"], cand01["temporal_period"]) == (2, 1, 2)
    assert rules.ring_step_int(rules.word_to_int("01"), 184, 2, 1) == rules.shift_int(
        rules.word_to_int("01"), 1, 2
    )
    alias = bench.minimal_period_aliasing_check()
    assert alias["minimal_period_p4"] == 2
    assert alias["census_p4_excludes_alias"] is True
    assert alias["failures"] == 0
    # Rule 0 has exactly the fixed point 0; rule 255 exactly the fixed point 1.
    assert [c["word"] for c in rules.census_backgrounds(0, 6)["candidates"]] == ["0"]
    assert [c["word"] for c in rules.census_backgrounds(255, 6)["candidates"]] == ["1"]


def test_block_shift_census_and_rule54_0001_anomaly():
    res = _results()
    bs = res["block_shift_census"]
    assert bs["total_checks"] == 232
    assert bs["total_failures"] == 0
    c54 = bench.block_shift_census(54, 4)
    assert c54["failures"] == 0
    cand = next(c for c in c54["candidates"] if c["word"] == "0001")
    assert (cand["p"], cand["temporal_period"], cand["block_q"], cand["block_d"]) == (4, 4, 2, 2)
    assert cand["kind"] == "block_shift"
    assert cand["cycle_words"] == ["0001", "1011", "0100", "1110"]
    # Direct block-shift relation.
    w = rules.word_to_int("0001")
    assert rules.ring_step_int(w, 54, 4, 2) == rules.shift_int(w, 2, 4)
    assert rules.ring_step_int(w, 54, 4, 4) == w
    assert not any(
        rules.shift_int(w, s, 4) == rules.ring_step_int(w, 54, 4, 1) for s in range(4)
    )
    anomaly = res["failure_cases_and_controls"]["rule54_0001_convention_anomaly"]
    assert anomaly["pure_shift_at_q1"] is False
    assert anomaly["block_shift_census"]["block_q"] == 2
    # Pure-shift Rule-54 background 0011.
    cand11 = next(c for c in c54["candidates"] if c["word"] == "0011")
    assert (cand11["block_q"], cand11["block_d"], cand11["kind"]) == (1, 2, "pure_shift")


def test_observation_selection_deterministic_and_weak_margins():
    res = _results()
    rows = {row["rule"]: row for row in res["observation_selection"]["rows"]}
    expected = {
        110: "00010011011111",
        54: "00010111",
        184: "01",
        30: "00001111010011",
        45: "00010111",
        22: "0",
        90: "00011010110111",
        0: "0",
        255: "1",
    }
    for rule, word in expected.items():
        assert rows[rule]["selected"]["word"] == word
    assert res["observation_selection"]["weak_margin_rules"] == [54, 30, 90]
    for rule in (54, 30, 90):
        assert rows[rule]["weak_margin"] is True
    # Determinism: recompute one rule selection and compare.
    c110 = rules.census_backgrounds(110, 14)
    sel_again = bench.select_primary_background(110, c110, bench.OBSERVATION_CAPS)
    assert sel_again["selected"] == rows[110]["selected"]
    assert sel_again["margin_fraction"] == rows[110]["margin_fraction"]


def test_defect_scans_and_negative_rules():
    res = _results()
    cs = res["counts"]
    assert cs["scan_backgrounds_total"] == 33
    assert cs["scan_seeds_tested_total"] == 15120
    assert cs["scan_seeds_accepted_total"] == 2802
    assert cs["scan_species_total"] == 204
    assert cs["scan_failures_total"] == 0
    assert cs["scan_seeds_empty_defect_at_horizon_total"] == 697
    fc = res["failure_cases_and_controls"]
    assert fc["rules_without_species_under_caps"] == [0, 22, 30, 90, 255]
    assert 184 in fc["rules_with_species_under_caps"]
    # Rule-110 ether species.
    scan110 = next(
        s
        for s in res["defect_scans"]
        if s["rule"] == 110 and s["background"]["word"] == "00010011011111"
    )
    assert scan110["species_count"] == 5
    assert scan110["background_phase_failures"] == 0
    assert any(
        sp["q"] == 3
        and sp["d"] == 2
        and sp["velocity_lab"] == "2/3"
        and sp["phase_locked"] is True
        and sp["spacetime_rigid"] is True
        for sp in scan110["species"]
    )
    # Rule-54 0001 has background-relative ±1 movers.
    scan54 = next(
        s
        for s in res["defect_scans"]
        if s["rule"] == 54 and s["background"]["word"] == "0001"
    )
    assert scan54["species_count"] == 10
    velocities = {sp["velocity_lab"] for sp in scan54["species"]}
    assert {"-1", "1", "0"}.issubset(velocities)
    assert any(sp["spacetime_rigid"] is False for sp in scan54["species"])
    # Every scan passed its background phase checks.
    for scan in res["defect_scans"]:
        assert scan["background_phase_failures"] == 0
        assert scan["species_count"] == len(scan["species"])


def test_species_certificates_exact():
    res = _results()
    cs = res["counts"]
    assert cs["certificates_total"] == 204
    assert cs["certificate_failures_total"] == 0
    assert cs["certificates_non_spacetime_rigid_total"] == 18
    assert cs["certificate_ring_shift_expected_mismatches_total"] == 463
    for cert in res["species_certificates"]:
        assert cert["exterior_defect_cells"] == 0
        assert cert["defect_containment_failures"] == 0
        assert cert["window_minimal_period_failures"] == 0
        assert cert["background_phase_failures"] == 0
        assert cert["window_word_period_bounded"] is not None
        assert cert["window_word_period_bounded"] <= bench.OBJECT_SCAN_CAPS["horizon"]
        if cert["spacetime_rigid"]:
            assert cert["spacetime_shift_failures"] == 0
        if cert["width_method"] in ("single_phase_exact", "exhaustive_offset_scan"):
            assert cert["width_is_exact_minimum"] is True
            assert cert["minimal_width"] == cert["window_width"]
    # Rule-110 primary glider certificate.
    scan110 = next(
        s
        for s in res["defect_scans"]
        if s["rule"] == 110 and s["background"]["word"] == "00010011011111"
    )
    glider = next(sp for sp in scan110["species"] if sp["q"] == 3 and sp["d"] == 2)
    cert = _find_cert(
        res, scan110["background"]["background_id"], glider["species_sha256"]
    )
    assert cert["window_width"] == 7
    assert cert["width_is_exact_minimum"] is True
    assert cert["window_word_period_bounded"] == 3
    assert len(cert["window_cycle_words"]) == 3
    assert all(len(w) == 7 for w in cert["window_cycle_words"])
    # Narrow-window leakage: every holdout species leaks at every smaller width.
    leakage = res["failure_cases_and_controls"]["narrow_window_leakage"]
    assert len(leakage) == 13
    for row in leakage:
        assert row["all_narrower_leak"] is True
        assert all(entry["exterior_defect_cells"] > 0 for entry in row["leaks"])


def test_transducers_and_quotients():
    res = _results()
    cs = res["counts"]
    assert cs["transducers_built_total"] == 147
    assert cs["transducer_quotient_checks_total"] == 86180
    assert cs["transducer_quotient_failures_total"] == 0
    assert cs["transducer_trajectory_checks_total"] == 8488
    assert cs["transducer_trajectory_failures_total"] == 0
    assert cs["transducer_independent_checks_total"] == 58704
    assert cs["transducer_independent_failures_total"] == 0
    assert cs["transducer_quotient_holdout_checks_total"] == 142
    assert cs["transducer_quotient_holdout_failures_total"] == 0
    for row in res["transducers"]:
        if not row.get("built"):
            assert row.get("skip_reason")
            continue
        q, w = row["q"], row["w"]
        assert row["input_bits_per_block"] == 2 * q
        assert row["transition_table_entries"] == (1 << w) * (1 << (2 * q))
        assert row["state_count"] == 1 << w
        assert row["quotient_states"] <= row["state_count"]
        assert row["state_bits"] == rules.ceil_log2(row["quotient_states"])
        assert row["quotient_failures"] == 0
        if w >= 2 * q:
            assert row["output_mode"] == "layers"
        else:
            assert row["output_mode"] == "edges"
    # Direct small transducer check against independent tuple shrink.
    tr = bench.build_block_transducer(184, 1, 1, 2)
    assert tr["output_mode"] == "layers"
    assert tr["quotient_failures"] == 0
    for x in range(1 << tr["w"]):
        xb = [(x >> j) & 1 for j in range(tr["w"])]
        for u in range(tr["input_alphabet_size"]):
            uL = [(u >> j) & 1 for j in range(tr["n_L"])]
            uR = [(u >> (tr["n_L"] + j)) & 1 for j in range(tr["n_R"])]
            cur = list(uL + xb + uR)
            for _ in range(tr["q"]):
                cur = [
                    rules.rule_output(184, cur[j - 1], cur[j], cur[j + 1])
                    for j in range(1, len(cur) - 1)
                ]
            expected = sum(b << j for j, b in enumerate(cur))
            assert tr["_transitions"][x][u] == expected
    # Quotient holdout rows include all rules with built transducers.
    holdout_rules = {row["rule"] for row in res["transducer_quotient_holdout"]}
    assert holdout_rules == {54, 110, 184}
    assert all(row["failures"] == 0 for row in res["transducer_quotient_holdout"])


def test_heldout_independent_simulation():
    res = _results()
    cs = res["counts"]
    assert cs["holdout_species_checks_total"] == 3491
    assert cs["holdout_species_failures_total"] == 0
    assert cs["external_vector_checks_total"] == 138
    assert cs["external_vector_failures_total"] == 0
    ev = res["held_out_checks"]["external_vectors"]
    assert ev["rule110_ether"]["matches_round9_values"] is True
    assert ev["rule110_ether"]["failures"] == 0
    assert ev["rule110_ether"]["word_sha256"] == (
        "3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479"
    )
    assert ev["rule54_0001_temporal_cycle"]["cycle_words"] == [
        "0001",
        "1011",
        "0100",
        "1110",
    ]
    assert ev["rule54_0001_temporal_cycle"]["F2_equals_shift2"] is True
    assert ev["rule54_0001_temporal_cycle"]["pure_shift_q1"] is False
    assert ev["rule184_background_10"]["s"] == 1
    assert ev["rule184_background_10"]["temporal_period"] == 2
    random_control = res["failure_cases_and_controls"]["random_row_census_control"]
    assert random_control["rows_tested"] == 216
    assert random_control["checks"] == 459
    assert random_control["failures"] == 0
    for row in res["held_out_checks"]["species_direct_simulation"]:
        assert row["failures"] == 0
        assert row["checks"] > 0


def test_failure_cases_and_padding():
    res = _results()
    fc = res["failure_cases_and_controls"]
    r90 = fc["rule90_light_cone_control"]
    assert r90["spans"] == [2 * t + 1 for t in range(r90["horizon"] + 1)]
    assert r90["expected_light_cone_failures"] == 0
    assert r90["tuple_failures"] == 0
    assert r90["first_span_exceeds_cap_time"] == 7
    assert r90["localization_certificate_found"] is False
    wrapped = fc["ring_vs_padded_line"]["rule90_ring_vs_zero_padded_line"]
    assert wrapped["first_difference"] == {"t": 8, "ring_cell": 0, "distance_to_seam": 0}
    assert wrapped["causal_interior_checks"] == 56
    assert wrapped["causal_interior_failures"] == 0
    padding_rows = fc["ring_vs_padded_line"]["window_padding_threshold"]
    assert len(padding_rows) == 13
    for row in padding_rows:
        assert row["status"] == "ok"
        assert row["sufficient_failures"] == 0
        assert row["sufficient_window_matches_ring"] is True
        assert row["insufficient_differs"] is True
        assert row["failures"] == 0
    assert res["counts"]["padding_threshold_failures_total"] == 0


def test_naive_rigidity_and_cap_sensitivity():
    res = _results()
    weight_fp = sum(
        scan["naive_controls"]["weight_periodic_false_positives"]
        for scan in res["defect_scans"]
    )
    weight_span_fp = sum(
        scan["naive_controls"]["weight_and_span_false_positives"]
        for scan in res["defect_scans"]
    )
    assert weight_fp == 15
    assert weight_span_fp == 0
    witness = next(
        scan["naive_controls"]["weight_periodic_witnesses"][0]
        for scan in res["defect_scans"]
        if scan["naive_controls"]["weight_periodic_witnesses"]
    )
    assert witness["naive_q"] == 1
    assert set(witness["weight_sequence_prefix"]) == {2}
    spans = witness["span_sequence_prefix"]
    assert spans == sorted(spans) and len(set(spans)) > 1
    cap = res["failure_cases_and_controls"]["caps_reduced_object_vanishes"][0]
    assert cap["permissive_short_cap"]["species_count"] == 2
    assert cap["strict_reduced_cap"]["species_count"] == 0
    assert cap["object_vanishes_under_reduced_caps"] is True
    assert cap["short_cap_false_positives"] is True


def test_collision_probes():
    res = _results()
    probes = res["collision_probes"]
    assert len(probes) == 56
    assert res["counts"]["collision_checks_total"] == 3248
    assert res["counts"]["collision_failures_total"] == 0
    assert res["counts"]["collision_detected_total"] == 8
    ok = [p for p in probes if p.get("status") == "ok"]
    assert len(ok) == 56
    for probe in ok:
        assert probe["failures"] == 0
        assert probe["seam_contact"] is False
        assert probe["ring_width"] >= 280
        if probe["outgoing_status"] == "annihilated":
            assert probe["final_component_count"] == 0
            assert probe["collision_detected"] is True
        if probe["outgoing_status"] == "classified":
            for comp in probe["outgoing"]:
                assert comp["classification"] in ("matched", "aliased", "unclassified")
    annihilated = [p for p in ok if p["outgoing_status"] == "annihilated"]
    assert len(annihilated) == 6
    assert all(p["collision_detected"] for p in annihilated)
    collided = [p for p in ok if p["collision_detected"]]
    assert len(collided) == 8
    assert any(p["background_id"].startswith("r54_") for p in collided)
    assert any(p["background_id"].startswith("r184_") for p in collided)
    assert any(p["background_id"].startswith("r110_") for p in collided)
    anomalies = res["failure_cases_and_controls"]["collision_anomalies"]
    assert anomalies["collisions_detected"] == 8
    assert len(anomalies["unclassified_component_probes"]) == 2


def test_aliasing_and_negative_controls():
    res = _results()
    fc = res["failure_cases_and_controls"]
    alias = fc["minimal_period_aliasing"]
    assert alias["checks"] == 2 and alias["failures"] == 0
    assert len(fc["velocities_with_multiple_species"]) == 4
    assert len(fc["temporal_period_aliases"]) == 14
    assert len(fc["cross_background_species_aliases"]) == 41
    assert fc["random_row_census_control"]["failures"] == 0
    anomaly = fc["rule54_0001_convention_anomaly"]
    assert anomaly["pure_shift_at_q1"] is False
    assert anomaly["block_shift_census"]["block_q"] == 2
    # Every alias entry is structurally complete.
    for group in fc["velocities_with_multiple_species"]:
        assert group["distinct_species_count"] > 1
        assert group["sample_entries"]
    for group in fc["cross_background_species_aliases"]:
        assert group["background_count"] > 1


def test_manifest_hashes_and_claims_schema():
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round11_bench"
    assert manifest["command"] == "python3 -m experiments.round11_bench.run_all"
    assert manifest["results_file"] == "data/results.json"
    results_path = LANE / "data/results.json"
    assert results_path.exists()
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["missing_source_files"] == []
    required_sources = {
        "experiments/round11_bench/__init__.py",
        "experiments/round11_bench/rules.py",
        "experiments/round11_bench/bench.py",
        "experiments/round11_bench/run_all.py",
        "experiments/round11_bench/notes.md",
        "experiments/round11_bench/claims.tsv",
        "tests/test_round11_bench.py",
    }
    assert required_sources.issubset(set(manifest["source_sha256"]))
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == want, rel
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == [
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
    assert len(rows) == 15
    allowed_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows[1:]:
        assert len(row) == 9
        assert row[0].startswith("BENCH-")
        assert row[2] in allowed_status
        assert row[7] == "round11-bench"
        assert row[8] == "11"
        assert all(cell.strip() for cell in row)


def test_scope_and_bounded_caps():
    res = _results()
    assert "exact integer/Boolean" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    caps = res["caps"]
    assert caps["census"]["p_max"] == 14
    assert caps["object_scan"]["seed_len_max"] == 6
    assert caps["object_scan"]["horizon"] == 30
    assert caps["collision"]["horizon"] == 48

    def assert_no_float(value, path="root"):
        if isinstance(value, float):
            raise AssertionError(f"unexpected float at {path}")
        if isinstance(value, dict):
            for k, v in value.items():
                assert_no_float(v, f"{path}.{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                assert_no_float(v, f"{path}[{i}]")

    assert_no_float(res)
    # No asymptotic/completeness wording claimed as a result field.
    text = json.dumps(res)
    assert "asymptotic" not in text.lower()
    assert "completeness" not in text.lower()
