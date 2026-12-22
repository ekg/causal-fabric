"""Tests for Round-13 lane A2: reference-free multi-vacuum discovery."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round13_refdom_discovery import core
from experiments.round13_refdom_discovery import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_refdom_discovery"


def test_rule_convention_ring_step_rotation_and_expand():
    table = [
        core.rule_bit(110, left, center, right)
        for left in (0, 1)
        for center in (0, 1)
        for right in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    for rule in (0, 8, 22, 30, 45, 54, 90, 110, 170, 184, 204, 255):
        for n in (1, 2, 3, 5, 7, 8):
            for x in range(1 << n):
                assert core.ring_step_int(x, rule, n) == core.ring_step_naive(
                    x, rule, n
                )
    # shift_s(w)[i] = w[(i-s) mod p]
    for p in (1, 4, 7, 14):
        for x in range(min(1 << p, 1 << 8)):
            word = core.int_to_word(x, p)
            for s in range(p):
                expected = "".join(word[(i - s) % p] for i in range(p))
                assert core.int_to_word(core.rotate_int(x, s, p), p) == expected
    # period expansion agrees with cell indexing
    w = core.word_to_int("1001")
    expanded = core.expand_period_int(w, 4, 10)
    assert core.int_to_word(expanded, 10) == "1001100110"
    assert core.minimal_period_int(core.word_to_int("0101"), 4) == 2
    assert core.signed_shift(10, 14) == -4


def test_run_masks_and_maximal_runs():
    n = 8
    mask = core.word_to_int("01110110")
    assert core.maximal_match_runs(mask, n) == [(1, 3), (5, 2)]
    assert core.cyclic_has_run(mask, n, 3)
    assert not core.cyclic_has_run(mask, n, 4)
    # cyclic run across bit 0: positions 5,6,7,0,1
    wrap = core.word_to_int("11000111")
    assert core.maximal_match_runs(wrap, n) == [(5, 5)]
    assert core.cyclic_has_run(wrap, n, 5)
    assert not core.cyclic_has_run(wrap, n, 6)
    assert core.maximal_match_runs((1 << n) - 1, n) == [(0, n)]
    assert core.maximal_match_runs(0, n) == []


def test_orbit_discovery_rule110_and_trivial_controls():
    scan = core.enumerate_background_orbits(110, p_max=14, class_cap=400)
    assert not scan["truncated"]
    assert scan["checks"]["inconsistency_failures"] == 0
    ether = [o for o in scan["orbits"] if o["base_word"] == "00010011011111"]
    assert len(ether) == 1
    o = ether[0]
    assert (o["p"], o["L"], o["shift_s"], o["s_signed"]) == (14, 7, 10, -4)
    assert o["kind"] == "shift_ether"
    assert o["cycle_words"][0] == "00010011011111"
    # every cycle word has minimal period p and F maps to the next cycle word
    for k, w in enumerate(o["cycle_words"]):
        x = core.word_to_int(w)
        assert core.minimal_period_int(x, o["p"]) == o["p"]
        nxt = core.word_to_int(o["cycle_words"][(k + 1) % o["L"]])
        assert core.ring_step_int(x, 110, o["p"]) == nxt
    for rule in (0, 255, 8):
        sc = core.enumerate_background_orbits(rule, p_max=14, class_cap=400)
        assert sc["classes_total"] == 1
        assert sc["orbits"][0]["kind"] == "fixed_point"


def test_phase_multiplicity_and_shift_gauge():
    scan = core.enumerate_background_orbits(110, p_max=14, class_cap=400)
    ether = [o for o in scan["orbits"] if o["base_word"] == "00010011011111"][0]
    shift_phases = core.build_phase_candidates([ether], 128, 6000)["phases"]
    assert len(shift_phases) == ether["p"] == 14
    # Gauge redundancy: (tau,theta) with theta+ s*tau fixed gives same psi prediction.
    base = ether["base_int"]
    p = ether["p"]
    s = ether["shift_s"]
    theta = 5
    tau = 3
    psi = (theta + s * tau) % p
    for t in (0, 1, 5, 9):
        direct = core.rotate_int(
            ether["cycle_ints"][(t + tau) % ether["L"]], theta, p
        )
        psi_pred = core.rotate_int(base, (psi + s * t) % p, p)
        assert direct == psi_pred

    # General temporal cycle contributes p*L phases (Rule 54 ether 0001).
    scan54 = core.enumerate_background_orbits(54, p_max=14, class_cap=400)
    cyc = [o for o in scan54["orbits"] if o["base_word"] == "0001"][0]
    assert cyc["shift_s"] is None
    assert (cyc["p"], cyc["L"]) == (4, 4)
    phases54 = core.build_phase_candidates([cyc], 128, 6000)["phases"]
    assert len(phases54) == 16
    assert all(ph["psi"] is None for ph in phases54)


def test_synthetic_segmentation_rule184_blocks_and_full_domain():
    scan = core.enumerate_background_orbits(184, p_max=14, class_cap=400)
    f0 = [o for o in scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "0"][0]
    f1 = [o for o in scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "1"][0]
    orbits_by_id = {f0["orbit_id"]: f0, f1["orbit_id"]: f1}
    phases = core.build_phase_candidates([f0, f1])["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in phases]
    n = 8
    row = core.word_to_int("00001111")
    seg = core.segment_row(pwo, row, 0, n, 4)
    assert len(seg["domains"]) == 2
    assert sorted(d["length"] for d in seg["domains"]) == [4, 4]
    assert all(itf["gap_len"] == 0 for itf in seg["interfaces"])
    c, f = core.verify_segmentation_exact(phases_by_id, orbits_by_id, row, 0, n, seg)
    assert f == 0 and c > 0
    # no candidate -> single unresolved interface covering the ring
    seg_no = core.segment_row(pwo, core.word_to_int("01010101"), 0, n, 4)
    assert seg_no["domains"] == []
    assert seg_no["interfaces"][0]["gap_len"] == n
    # full-ring single domain for rule 0
    scan0 = core.enumerate_background_orbits(0, p_max=14, class_cap=400)
    o0 = scan0["orbits"][0]
    ph0 = core.build_phase_candidates([o0])["phases"]
    seg0 = core.segment_row([(ph0[0], o0)], 0, 0, n, 4)
    assert len(seg0["domains"]) == 1 and seg0["domains"][0]["length"] == n
    assert seg0["interfaces"] == []


def test_cyclic_scheduling_wrapping_and_tie_break():
    # wrapping interval + interval in its complement cover all 10 cells
    cands = [(8, 4, "A"), (2, 6, "B")]
    covered, count, segs = core.select_cyclic_segments(cands, 10)
    assert covered == 10 and count == 2
    assert set(segs) == set(cands)
    # overlap: prefer larger coverage
    cands2 = [(0, 4, "A"), (3, 4, "B"), (7, 3, "C")]
    covered2, count2, _ = core.select_cyclic_segments(cands2, 10)
    assert covered2 == 7 and count2 == 2
    # exact tie on (covered, count): lexicographically smaller tuple wins
    covered3, count3, segs3 = core.select_cyclic_segments(
        [(0, 5, "B"), (0, 4, "A"), (4, 6, "C")], 10
    )
    assert covered3 == 10 and count3 == 2
    assert (0, 4, "A") in segs3


def test_rule184_single_particle_bound_state_exact():
    w = run_all._witness_rule184_single_particle(core.DEFAULT_CAPS)
    assert w["segmentation_failures"] == 0
    assert w["all_rows_two_domains"]
    assert w["checks"]["two_morphic_interfaces_velocity_1"] is True
    assert w["checks"]["bound_state_inner_length_1_velocity_1"] is True
    assert w["checks"]["charge_undefined_cross_orbit"] is True
    assert w["graph"]["reconstruction_failures"] == 0
    assert w["species"]["species_count"] == 2
    assert w["bound_states"]["bound_state_count"] == 1
    for e in w["species"]["species"]:
        assert e["velocity_certificate"]["velocity"] == "1/1"
        assert e["charge"]["defined"] is False


def test_rule110_shift6_witness_full_certificate():
    w = run_all._witness_rule110_shift6(core.DEFAULT_CAPS)
    checks = w["checks"]
    assert w["ring_n"] == 1120 and w["horizon"] == 420
    assert w["orbital_phase_shift"] == 8
    assert w["orbit_parameters"] == {
        "p": 14,
        "L": 7,
        "shift_s_raw": 10,
        "shift_s_signed": -4,
    }
    assert checks["ether_orbit_discovered_from_rule"] is True
    assert checks["segmentation_failures"] == 0
    assert checks["all_rows_two_domains_two_sharp_interfaces"] is True
    assert checks["defect_counts_match_expected_at_sample_times"] is True
    assert [s["defect_count"] for s in w["reference_biased_detector"]["sampled"]] == [
        11,
        67,
        123,
        179,
        235,
        291,
    ]
    assert checks["graph_reconstruction_failures"] == 0
    assert checks["trajectory_reconstruction_failures"] == 0
    assert checks["charge_sum_mod_p"] == 0
    assert sorted(checks["charges"]) == [6, 8]
    assert checks["all_species_have_velocity_certificate"] is True
    velocities = sorted(
        e["velocity_certificate"]["velocity"]
        for e in w["interface_species"]["species"]
    )
    assert velocities == ["-1/2", "2/3"]
    assert w["compressed_graph"]["node_count"] == 2
    assert w["compressed_graph"]["edge_count"] == 2
    assert w["compressed_graph"]["cost"]["raw_rows_bits"] == 471520
    assert w["trajectory_certificate"]["encoding_cost"]["trajectory_bits_total"] == 215
    assert (
        w["trajectory_certificate"]["encoding_cost"]["ratio_raw_over_trajectory"]
        == "94304/43"
    )
    # local boundary ambiguity: one unique interface and one 4-placement interface
    amb0 = checks["local_boundary_ambiguity_samples"][0]["interfaces"]
    assert sorted(e["admissible_boundary_placements"] for e in amb0) == [1, 4]
    # missing-phase identifiability limit
    samples = w["missing_phase_identifiability_experiment"]["samples"]
    assert samples[0]["interface_gap_lengths"] == [19]
    assert samples[1]["interface_gap_lengths"] == [509]
    # bias growth exactly
    bm = w["bias_metrics"]
    assert bm["reference_defect_components_at_t0"] == 5
    assert bm["reference_defect_components_at_tmax"] == 110
    assert bm["reference_free_interfaces_always"] == 2
    assert bm["reference_free_trajectory_bits"] == 215


def test_static_bias_witnesses_exact():
    ws = run_all._bias_static_witnesses(core.DEFAULT_CAPS)
    assert len(ws) == 2
    w184, w90 = ws
    assert w184["reference_defect_count_series"] == [28] * 17
    assert w184["reference_defect_component_series"] == [28] * 17
    assert w184["reference_free_full_ring_single_domain_all_rows"] is True
    assert w184["reference_free_graph_nodes"] == 1
    assert w184["reference_free_graph_edges"] == 0
    assert w184["reference_free_combined_bits"] == 107
    assert w90["reference_defect_count_series"] == [8] * 17
    assert w90["reference_defect_component_series"] == [4] * 17
    assert w90["reference_free_full_ring_single_domain_all_rows"] is True
    assert w90["reference_free_combined_bits"] == 78


def test_admissible_graph_exact_reconstruction_small():
    scan = core.enumerate_background_orbits(184, p_max=14, class_cap=400)
    f0 = [o for o in scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "0"][0]
    f1 = [o for o in scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "1"][0]
    orbits_by_id = {f0["orbit_id"]: f0, f1["orbit_id"]: f1}
    phases = core.build_phase_candidates([f0, f1])["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in phases]
    n = 12
    rows = [core.word_to_int("000011110000"), core.word_to_int("000111100000")]
    records = []
    for t, row in enumerate(rows):
        seg = core.segment_row(pwo, row, t, n, 4)
        records.append({"t": t, "row_int": row, "segmentation": seg})
    g = core.build_admissible_graph(records, phases_by_id, orbits_by_id, n, 12)
    assert g["reconstruction_checks"] == 2
    assert g["reconstruction_failures"] == 0
    assert g["node_count"] == 2
    assert g["edge_count"] == 2
    c = g["cost"]
    assert c["graph_static_bits"] == (
        c["node_template_bits"]
        + c["node_metadata_bits"]
        + c["edge_metadata_bits"]
    )
    assert c["combined_bits"] == c["graph_static_bits"] + c["walk_bits_total"]
    assert c["raw_rows_bits"] == 2 * n


def test_panel_rule110_run_exact():
    entry = run_all.run_panel_rule(110, "test", run_all.CAPS)
    assert entry["segmentation"]["trivial_certificate_failures"] == 0
    assert entry["compressed_graph"]["reconstruction_failures"] == 0
    assert entry["segmentation"]["full_ring_row_count"] == 48
    assert entry["vocabulary"]["vocab_size"] == 12
    assert entry["background_census"]["classes_total"] == 20
    assert entry["segmentation"]["covered_fraction"] == "997/1008"
    assert entry["interface_species"]["species_count"] == 32
    sens = entry["segmentation"]["vocabulary_cap_sensitivity"]
    assert [s["vocab_cap"] for s in sens] == [4, 8, 12, 16, 24]
    assert all(s["full_ring_single_domain"] for s in sens)


def test_results_and_manifest_schema_and_hashes():
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    claims_path = LANE / "claims.tsv"
    notes_path = LANE / "notes.md"
    assert results_path.is_file()
    assert manifest_path.is_file()
    assert claims_path.is_file()
    assert notes_path.is_file()
    results_bytes = results_path.read_bytes()
    results = json.loads(results_bytes.decode("utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert results["lane"] == "round13_refdom_discovery"
    assert results["command"] == run_all.COMMAND
    assert manifest["lane"] == "round13_refdom_discovery"
    assert manifest["command"] == run_all.COMMAND
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    for rel in run_all.SOURCE_FILES:
        assert rel in manifest["source_sha256"]
        expected = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert manifest["source_sha256"][rel] == expected

    assert {p["rule"] for p in results["panel"]} == {110, 54, 184, 30, 45, 22, 90, 0, 255, 8}
    checks = results["checks_summary"]
    assert checks["panel_segmentation_failures"] == 0
    assert checks["panel_graph_reconstruction_failures"] == 0
    assert checks["witness110_checks"]["segmentation_failures"] == 0
    assert checks["witness110_checks"]["graph_reconstruction_failures"] == 0
    assert checks["witness184_checks"]["two_morphic_interfaces_velocity_1"] is True
    witnesses = results["witnesses"]
    names = [w["name"] for w in witnesses]
    assert "rule110_ring1120_shift6_domain_wall" in names
    assert "rule184_single_particle_bound_domain_wall_pair" in names
    assert "rule184_fixed0_vs_alternating01_reference" in names
    assert "rule90_fixed011_vs_zero_reference" in names
    neg = results["negative_controls"]
    assert len(neg["trivial_fixed_point_controls"]) == 3
    for e in neg["trivial_fixed_point_controls"]:
        assert e["full_ring_row_count"] == 72
        assert e["graph_nodes"] == 1 and e["graph_edges"] == 0
    assert len(neg["chaotic_controls_no_full_ring_vacuum"]) == 4
    for e in neg["chaotic_controls_no_full_ring_vacuum"]:
        assert e["full_ring_row_count"] == 0

    # claims.tsv exact 9-column header and owner/round conventions
    lines = claims_path.read_text(encoding="utf-8").strip("\n").split("\n")
    header = lines[0].split("\t")
    assert header == [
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
    allowed_status = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    ids = set()
    for line in lines[1:]:
        fields = line.split("\t")
        assert len(fields) == 9
        assert fields[0] not in ids
        ids.add(fields[0])
        assert fields[2] in allowed_status
        assert fields[7] == "round13-refdom-discovery"
        assert fields[8] == "13"
        assert fields[0].startswith("round13-") is False
    assert len(ids) >= 8

    notes = notes_path.read_text(encoding="utf-8")
    for token in ("caps", "witness", "gauge", "limitations", "Reproduction"):
        assert token.lower() in notes.lower()
    assert results["caps"]["vocab_cap"] == 12
    assert results["caps"]["p_max"] == 14
    assert results["caps"]["witness_ring_n"] == 1120


def test_segmentation_deterministic_and_no_fraction_objects_in_results():
    # Determinism: repeated discovery and segmentation produce identical output.
    scan1 = core.enumerate_background_orbits(54, p_max=10, class_cap=100)
    scan2 = core.enumerate_background_orbits(54, p_max=10, class_cap=100)
    assert scan1["orbits_sha256"] == scan2["orbits_sha256"]
    results = json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))
    # JSON already parsed; ensure no float appears where exact fractions matter
    w = results["witnesses"][0]
    assert w["bias_metrics"]["ratio_raw_over_trajectory"] == "94304/43"
    assert w["trajectory_certificate"]["encoding_cost"]["trajectory_bits_total"] == 215
    # velocity certification returns reduced fraction strings, not floats
    cert = core.certify_interface_velocity([0, 1, 2, 3, 4], 10, 10)
    assert cert["velocity"] == "1/1"
    assert Fraction(cert["velocity_numerator"], cert["velocity_denominator"]) == 1
