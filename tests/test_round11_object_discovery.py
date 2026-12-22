"""Tests for Round-11 lane A2 general object discovery."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round11_object_discovery import boundary, ca, discovery

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round11_object_discovery"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
CLAIMS_HEADER = [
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
PRIMARY = ["110", "54", "184", "106"]
NEGATIVE = ["30", "45", "22", "90"]


def load_results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def reconstruct_certificate_trajectory(rule: int, cert: dict):
    """Independently rebuild the exact certificate ring trajectory from seed."""
    bg = cert["background"]
    p = bg["p"]
    L = bg["L"]
    seq_ints = [ca.word_to_int(w) for w in bg["sequence_words"]]
    n = cert["seed"]["ring_width"]
    center = cert["seed"]["seed_center"]
    t0 = cert["seed"]["discovery_onset_t0"]
    length = cert["seed"]["seed_len"]
    offset = cert["seed"]["seed_offset"]
    bits = cert["seed"]["seed_bits_int"]
    T = 30
    base0 = ca.periodic_ring_int(seq_ints[0], p, n)
    pos = center + offset
    mask = ((1 << length) - 1) << pos
    init = (base0 & ~mask) | (bits << pos)
    xs_full = [init]
    for _ in range(t0 + T):
        xs_full.append(ca.ring_step_int(rule, n, xs_full[-1]))
    xs = xs_full[t0:]
    bases = [ca.periodic_ring_int(seq_ints[(t0 + t) % L], p, n) for t in range(T + 1)]
    defects = [xs[t] ^ bases[t] for t in range(T + 1)]
    return n, t0, T, xs, bases, defects


def test_rule_conventions_and_nonlinearity():
    expected_110 = {
        (0, 0, 0): 0, (0, 0, 1): 1, (0, 1, 0): 1, (0, 1, 1): 1,
        (1, 0, 0): 0, (1, 0, 1): 1, (1, 1, 0): 1, (1, 1, 1): 0,
    }
    for (l, c, h), val in expected_110.items():
        assert ca.rule_output(110, l, c, h) == val
    # Rule 90 is additive/linear (degree 1); the four primary rules are nonlinear.
    assert ca.rule_algebraic_degree(90) == 1
    assert not ca.is_nonlinear_rule(90)
    assert ca.rule_algebraic_degree(110) == 3
    assert ca.rule_algebraic_degree(54) == 2
    assert ca.rule_algebraic_degree(184) == 2
    assert ca.rule_algebraic_degree(106) == 2
    for rule in (110, 54, 184, 106):
        assert ca.is_nonlinear_rule(rule)
    # Explicit ring update matches bit-parallel implementation on a small ring.
    for rule in (110, 54, 184, 106, 90):
        for x in range(16):
            explicit = 0
            for i in range(4):
                l = (x >> ((i - 1) % 4)) & 1
                c = (x >> i) & 1
                h = (x >> ((i + 1) % 4)) & 1
                explicit |= ca.rule_output(rule, l, c, h) << i
            assert ca.ring_step_int(rule, 4, x) == explicit
    # shift convention and shrinking row convention.
    assert ca.shift_int(ca.word_to_int("1000"), 1, 4) == ca.word_to_int("0100")
    ext = [0, 1, 0, 1, 1, 0, 0, 1, 0]
    shrink = ca.shrink_row(ext, 110, 2)
    line = list(ext)
    for _ in range(2):
        line = [
            ca.rule_output(110, line[j - 1], line[j], line[j + 1])
            for j in range(1, len(line) - 1)
        ]
    assert list(shrink) == line


def test_background_discovery_selected():
    res = load_results()
    assert res["lane"] == "round11-object-discovery-general"
    expected = {
        "110": ("p=14", 14, 7, True, 10, -4, "00010011011111", 43606, 5964),
        "54": ("p=4", 4, 4, False, None, None, "0001", 38927, 368),
        "184": ("p=2", 2, 2, True, 1, 1, "01", 49680, 3220),
        "106": ("p=8", 8, 8, True, 7, -1, "00010101", 36015, 32),
    }
    for rule_key, (_, p, L, pure, s_raw, s_signed, first_word, agree, margin) in expected.items():
        rec = res["primary_rules"][rule_key]
        bg = rec["background"]
        assert rec["census"]["failures"] == 0
        assert rec["census"]["states_enumerated"] == 32766
        assert bg["p"] == p and bg["L"] == L
        assert bg["pure_shift"] is pure
        assert bg["s_raw"] == s_raw
        assert bg["s_signed"] == s_signed
        assert bg["sequence_words"][0] == first_word
        sel = rec["fit"]["selected_score"]
        assert sel["agree_cells"] == agree
        assert sel["total_cells"] == 67200
        assert rec["fit"]["dominance_margin_cells"] == margin
        # Verify temporal cycle words exactly under the local rule.
        words = [ca.word_to_int(w) for w in bg["sequence_words"]]
        for i, w in enumerate(words):
            assert ca.ring_step_int(int(rule_key), p, w) == words[(i + 1) % L]
        # Verify the pure-shift relation F(w)=shift_s(w) when claimed.
        if pure:
            w0 = words[0]
            assert ca.shift_int(w0, s_raw, p) == ca.ring_step_int(int(rule_key), p, w0)
    # 54 ether is a temporal cycle, not a pure shift.
    assert res["primary_rules"]["54"]["background"]["pure_shift"] is False
    # 110 ether agrees with the Round-9 canonical ether word and shift.
    assert res["primary_rules"]["110"]["background"]["sequence_words"][0] == "00010011011111"
    assert res["primary_rules"]["110"]["background"]["s_raw"] == 10
    assert res["primary_rules"]["110"]["background"]["s_signed"] == -4


def test_localized_discovery_and_certificates():
    res = load_results()
    expected_counts = {
        "110": (364, 1, 1),
        "54": (104, 20, 5),
        "184": (52, 34, 6),
        "106": (208, 74, 12),
    }
    for rule_key, (tested, accepted, species_count) in expected_counts.items():
        rec = res["primary_rules"][rule_key]
        od = rec["object_discovery"]
        assert od["seeds_tested"] == tested
        assert od["seeds_accepted"] == accepted
        assert od["species_count"] == species_count
        assert sum(od["rejection_reasons"].values()) == tested - accepted
        assert od["accepted_translation_failures"] == 0
        assert od["localization_certificate_failures"] == 0
        for sp in od["species"]:
            assert 1 <= sp["q"] <= 4
            assert abs(sp["d"]) <= sp["q"]
            assert sp["occurrence_count"] == len(sp["occurrences"])
            assert sp["exterior_defect_cells_over_horizon"] == 0
            assert sp["canonical_shape_cycle"]
        cert = rec["certificate"]
        assert cert is not None
        assert cert["object"]["exterior_defect_cells_over_horizon"] == 0
        assert cert["object"]["defect_translation_failures"] == 0
    failures = res["checks_summary"]["failures"]
    assert all(v == 0 for v in failures.values())
    checks = res["checks_summary"]["checks"]
    assert checks["object_discovery_accepted_translation_checks"] == 3846
    assert checks["object_discovery_localization_checks"] == 3995

    # Independently rebuild every certificate trajectory and verify exact
    # support, containment, window cycle and all recorded SHA-256 hashes.
    for rule_key in PRIMARY:
        rule = int(rule_key)
        cert = res["primary_rules"][rule_key]["certificate"]
        obj = cert["object"]
        q = obj["temporal_period_q"]
        d = obj["displacement_per_period_d"]
        w = obj["window_width_w"]
        a0 = obj["window_anchor_a0"]
        n, t0, T, xs, bases, defects = reconstruct_certificate_trajectory(rule, cert)
        assert t0 == 0
        assert T == 30
        support_cycle = [ca.support_offsets(defects[r]) for r in range(q)]
        assert [list(s) for s in support_cycle] == obj["defect_support_cycle"]
        for t in range(T - q + 1):
            assert ca.shift_int(defects[t], d, n) == defects[t + q]
        window_stream = []
        for t in range(T + 1):
            a_t = a0 + (d * t) // q
            for c in ca.support_offsets(defects[t]):
                assert a_t <= c <= a_t + w - 1
            window_stream.append(
                "".join(str((xs[t] >> ((a_t + j) % n)) & 1) for j in range(w))
            )
        q_win = obj["comoving_window_minimal_period"]
        assert window_stream[:q_win] == obj["comoving_window_cycle"]
        for t in range(T + 1):
            assert window_stream[t] == obj["comoving_window_cycle"][t % q_win]
        hashes = cert["hashes"]
        assert hashes["comoving_window_cycle_sha256"] == sha256_text(
            "\n".join(obj["comoving_window_cycle"])
        )
        assert hashes["window_word_stream_sha256"] == sha256_text(
            "\n".join(window_stream)
        )
        assert hashes["full_lab_spacetime_sha256"] == sha256_text(
            "\n".join(ca.int_to_word(row, n) for row in xs)
        )
        assert hashes["defect_support_cycle_sha256"] == sha256_text(
            ";".join(",".join(str(c) for c in sup) for sup in support_cycle)
        )
        assert hashes["initial_row_sha256"] == sha256_text(
            ca.int_to_word(xs[0], n)
        )


def test_rule110_certificate_and_transducer_recomputation():
    res = load_results()
    cert = res["primary_rules"]["110"]["certificate"]
    obj = cert["object"]
    assert obj["temporal_period_q"] == 3
    assert obj["displacement_per_period_d"] == 2
    assert obj["lab_velocity"] == "2/3"
    assert obj["window_width_w"] == 7
    assert obj["window_anchor_a0"] == 93
    assert obj["comoving_window_cycle"] == ["1110111", "1011101", "1101110"]
    assert obj["minimal_window_width"]["min_width"] == 7
    assert obj["minimal_window_width"]["method"] == "exhaustive_offset_scan"
    assert obj["minimal_window_width"]["witness_offsets"] == [0, -3, -2]
    ether = cert["ether_frame_velocity"]
    assert ether["applicable"] is True
    assert ether["background_shift_s_raw"] == 10
    assert ether["background_shift_s_signed"] == -4
    assert ether["ether_frame_residue_mod_p"] == 0
    assert ether["phase_locked"] is True
    tr = cert["boundary_transducer"]
    assert tr["external_offsets"] == [-1, 7, 8, 9, 10, 11]
    assert tr["left_offsets"] == [-1]
    assert tr["right_offsets"] == [7, 8, 9, 10, 11]
    s = tr["summary"]
    assert s["reachable_states"] == 112
    assert s["minimal_states"] == 112
    assert s["state_bits"] == 7
    assert s["refinement_rounds"] == 2
    assert s["profile"]["transition_entries"] == 7168
    assert s["profile"]["program_bits"] == 50960
    assert s["quotient_congruence_failures"] == 0
    assert s["minimal_machine_sha256"] == cert["hashes"]["minimal_machine_sha256"]
    assert tr["sensors"]["ext_-1"]["is_sensor"] is False
    for port in ("ext_7", "ext_8", "ext_9", "ext_10", "ext_11"):
        assert tr["sensors"][port]["is_sensor"] is True
    assert all(v["is_actuator"] for v in tr["actuators"].values())
    assert tr["memory"]["q_io_signature_classes"] == 112
    assert tr["memory"]["q_eventual"] == 112
    assert tr["memory"]["memory_beyond_io"] is False
    assert tr["environment"]["background_preserves_mode"] is True
    assert tr["environment"]["min_disrupting_hamming_distance"] == 1
    assert tr["natural_block_trajectory"]["natural_input_constant"] is True
    assert tr["natural_block_trajectory"]["natural_input_word_int"] == 36
    assert cert["translation_grids"]["full_state"]["minimal_pair"] == {"q": 3, "d": 2}
    assert cert["translation_grids"]["defect_relative"]["minimal_pair"] == {"q": 3, "d": 2}
    # Independent transducer recomputation from the window cycle initial word.
    init_word = ca.word_to_int(obj["comoving_window_cycle"][0])
    recomputed = boundary.block_machine_summary(
        110, 7, 3, 2, init_word, output_mode="window", max_inline_entries=0
    )
    assert recomputed["reachable_states"] == 112
    assert recomputed["minimal_states"] == 112
    assert recomputed["profile"]["transition_entries"] == 7168
    assert recomputed["profile"]["program_bits"] == 50960
    assert recomputed["quotient_congruence_failures"] == 0
    assert recomputed["minimal_machine_sha256"] == s["minimal_machine_sha256"]


def test_rule54_certificate_and_temporal_background():
    res = load_results()
    rec = res["primary_rules"]["54"]
    bg = rec["background"]
    assert bg["sequence_words"] == ["0001", "1011", "0100", "1110"]
    assert bg["pure_shift"] is False
    cert = rec["certificate"]
    obj = cert["object"]
    assert obj["temporal_period_q"] == 1
    assert obj["displacement_per_period_d"] == 1
    assert obj["lab_velocity"] == "1"
    assert obj["window_width_w"] == 2
    assert obj["comoving_window_cycle"] == ["11", "00"]
    assert obj["comoving_window_minimal_period"] == 2
    assert obj["minimal_window_width"]["min_width"] == 2
    ether = cert["ether_frame_velocity"]
    assert ether["applicable"] is False
    assert ether["reason"] == "background_cycle_is_not_a_pure_spatial_shift"
    tr = cert["boundary_transducer"]
    assert tr["external_offsets"] == [2, 3]
    assert tr["input_bits_per_block"] == 2
    s = tr["summary"]
    assert s["reachable_states"] == 4
    assert s["minimal_states"] == 4
    assert s["state_bits"] == 2
    assert s["profile"]["transition_entries"] == 16
    assert s["profile"]["program_bits"] == 40
    assert tr["natural_block_trajectory"]["natural_input_constant"] is True
    assert tr["natural_block_trajectory"]["natural_input_word_int"] == 1
    assert tr["natural_block_trajectory"]["block_window_words_string"][:4] == [
        "11",
        "00",
        "11",
        "00",
    ]
    assert tr["natural_block_trajectory"]["block_accepting_classes"] == [0, 3]
    assert all(v["is_sensor"] for v in tr["sensors"].values())
    assert tr["environment"]["background_preserves_mode"] is True
    assert tr["environment"]["min_disrupting_hamming_distance"] == 1
    assert cert["translation_grids"]["full_state"]["minimal_pair"] == {"q": 2, "d": 2}
    assert cert["translation_grids"]["defect_relative"]["minimal_pair"] == {"q": 1, "d": 1}
    # Species alternatives include both velocities and a static q=4 bounded defect.
    species = rec["object_discovery"]["species"]
    assert {(sp["q"], sp["d"]) for sp in species} >= {(1, 1), (1, -1), (4, 0)}
    # Independent transducer recomputation.
    recomputed = boundary.block_machine_summary(
        54, 2, 1, 1, ca.word_to_int("11"), output_mode="window", max_inline_entries=0
    )
    assert recomputed["minimal_states"] == 4
    assert recomputed["profile"]["transition_entries"] == 16
    assert recomputed["minimal_machine_sha256"] == s["minimal_machine_sha256"]


def test_rule184_certificate_and_species_alternatives():
    res = load_results()
    rec = res["primary_rules"]["184"]
    bg = rec["background"]
    assert bg["pure_shift"] is True
    assert bg["s_raw"] == 1 and bg["s_signed"] == 1
    cert = rec["certificate"]
    obj = cert["object"]
    assert obj["temporal_period_q"] == 1
    assert obj["displacement_per_period_d"] == 1
    assert obj["window_width_w"] == 1
    assert obj["comoving_window_cycle"] == ["0"]
    assert obj["minimal_window_width"]["min_width"] == 1
    ether = cert["ether_frame_velocity"]
    assert ether["applicable"] is True
    assert ether["ether_frame_residue_mod_p"] == 0
    assert ether["ether_velocity_signed"] == "0"
    assert ether["phase_locked"] is True
    tr = cert["boundary_transducer"]
    assert tr["external_offsets"] == [1, 2]
    s = tr["summary"]
    assert s["reachable_states"] == 2
    assert s["minimal_states"] == 2
    assert s["profile"]["transition_entries"] == 8
    assert tr["environment"]["single_port_essential_ports"] == ["ext_1"]
    assert tr["environment"]["min_disrupting_hamming_distance"] == 1
    assert cert["translation_grids"]["full_state"]["minimal_pair"] == {"q": 1, "d": 1}
    species = rec["object_discovery"]["species"]
    assert len(species) == 6
    by_d = {}
    for sp in species:
        by_d.setdefault(sp["d"], []).append(sp)
    assert 1 in by_d and -1 in by_d
    assert any(sp["canonical_window_word_cycle"] == ["0"] for sp in by_d[1])
    assert any(sp["canonical_window_word_cycle"] == ["1"] for sp in by_d[-1])
    assert all(sp["exterior_defect_cells_over_horizon"] == 0 for sp in species)
    recomputed = boundary.block_machine_summary(
        184, 1, 1, 1, ca.word_to_int("0"), output_mode="window", max_inline_entries=0
    )
    assert recomputed["minimal_states"] == 2
    assert recomputed["minimal_machine_sha256"] == s["minimal_machine_sha256"]


def test_rule106_nonlinear_certificate():
    res = load_results()
    assert res["model"]["rules"]["106"]["algebraic_degree"] == 2
    assert res["model"]["rules"]["106"]["nonlinear"] is True
    rec = res["primary_rules"]["106"]
    cert = rec["certificate"]
    obj = cert["object"]
    assert obj["temporal_period_q"] == 1
    assert obj["displacement_per_period_d"] == -1
    assert obj["lab_velocity"] == "-1"
    assert obj["window_width_w"] == 1
    assert obj["comoving_window_cycle"] == ["0"]
    ether = cert["ether_frame_velocity"]
    assert ether["applicable"] is True
    assert ether["background_shift_s_raw"] == 7
    assert ether["background_shift_s_signed"] == -1
    assert ether["ether_frame_residue_mod_p"] == 0
    assert ether["ether_velocity_signed"] == "0"
    assert ether["phase_locked"] is True
    tr = cert["boundary_transducer"]
    assert tr["external_offsets"] == [-2, -1]
    s = tr["summary"]
    assert s["reachable_states"] == 2
    assert s["minimal_states"] == 2
    assert s["profile"]["transition_entries"] == 8
    assert tr["natural_block_trajectory"]["natural_input_word_int"] == 0
    assert tr["environment"]["min_disrupting_hamming_distance"] == 2
    assert tr["environment"]["single_port_essential_ports"] == []
    assert all(v["is_sensor"] for v in tr["sensors"].values())
    assert cert["translation_grids"]["full_state"]["minimal_pair"] == {"q": 1, "d": -1}
    assert rec["object_discovery"]["species_count"] == 12
    recomputed = boundary.block_machine_summary(
        106, 1, 1, -1, ca.word_to_int("0"), output_mode="window", max_inline_entries=0
    )
    assert recomputed["minimal_states"] == 2
    assert recomputed["minimal_machine_sha256"] == s["minimal_machine_sha256"]


def test_exact_minimal_transducers_and_extraction():
    res = load_results()
    for rule_key in PRIMARY:
        cert = res["primary_rules"][rule_key]["certificate"]
        tr = cert["boundary_transducer"]
        s = tr["summary"]
        assert s["quotient_behaviorally_equivalent"] is True
        assert s["quotient_congruence_failures"] == 0
        assert s["minimal_states"] <= s["reachable_states"] <= s["full_state_space"]
        assert s["state_bits"] == ca.ceil_log2(s["minimal_states"])
        assert s["profile"]["q"] == s["minimal_states"]
        assert s["profile"]["transition_entries"] == s["minimal_states"] * (
            1 << tr["input_bits_per_block"]
        )
        assert set(tr["sensors"].keys()) == set(s["input_ports"])
        assert set(tr["actuators"].keys()) == set(s["output_ports"])
        assert tr["memory"]["q_eventual"] == s["minimal_states"]
        assert tr["memory"]["memory_beyond_io"] is False
        assert tr["environment_definition"] == (
            "round9_environment_dependency_report_constant_background_input"
        )
        assert tr["environment"]["background_preserves_mode"] is True
        assert tr["natural_block_trajectory"]["block_transition_failures"] == 0
        assert tr["natural_block_trajectory"]["observed_mode_transition_failures"] == 0
    # Output-convention/port-bundling sensitivity for Rule 110.
    adv110 = res["primary_rules"]["110"]["certificate"]["adversarial"]
    ro = adv110["readout_convention_alternatives"]
    assert ro["window"]["minimal_states"] == 112
    assert ro["edges"]["minimal_states"] == 84
    assert ro["window"]["program_bits"] == 50960
    assert ro["edges"]["program_bits"] == 37800


def test_adversarial_alternatives_and_frames():
    res = load_results()
    for rule_key in PRIMARY:
        cert = res["primary_rules"][rule_key]["certificate"]
        obj = cert["object"]
        q = obj["temporal_period_q"]
        d = obj["displacement_per_period_d"]
        w = obj["window_width_w"]
        adv = cert["adversarial"]
        widths = {a["width"]: a for a in adv["alternative_widths"]}
        assert w in widths
        assert widths[w]["contains_whole_defect"] is True
        assert widths[w]["exterior_defect_cells"] == 0
        assert widths[w]["is_canonical_width"] is True
        for w_small, a in widths.items():
            if w_small < w:
                assert a["exterior_defect_cells"] > 0
                assert a["contains_whole_defect"] is False
            if w_small > w and a["width"] <= w + 2:
                assert a["contains_whole_defect"] is True or a["exterior_defect_cells"] >= 0
                if a["contains_whole_defect"]:
                    assert a["minimal_states"] >= widths[w]["minimal_states"]
        anchors = adv["anchor_alternatives"]
        aligned = [a for a in anchors if a["anchor_shift"] == 0]
        assert len(aligned) == 1
        assert aligned[0]["contains_whole_defect"] is True
        assert aligned[0]["port_bundling_class"] == "same_cost"
        for a in anchors:
            if a["anchor_shift"] != 0:
                assert a["exterior_defect_cells"] > 0
        vel_alts = adv["velocity_alternatives_at_object_period"]
        assert [v for v in vel_alts if v["valid"]] == [
            v for v in vel_alts if v["d"] == d
        ]
        assert all(v["one_period_mismatches"] > 0 for v in vel_alts if v["d"] != d)
        frames = adv["frame_width_table"]
        vel_key = obj["lab_velocity"]
        row = frames["width_by_velocity_and_horizon"][vel_key]
        assert row["15"] == w and row["30"] == w
        static = frames["width_by_velocity_and_horizon"]["0"]
        assert static["30"] > static["15"]
        assert static["30"] > w
        ro = adv["readout_convention_alternatives"]
        assert ro["window"]["minimal_states"] == cert["boundary_transducer"]["summary"]["minimal_states"]
        # Deterministic exact minimum width check for q <= 3.
        if q <= 3:
            minw = discovery.exact_min_window_width(
                [tuple(sup) for sup in obj["defect_support_cycle"]],
                q,
                d,
                discovery.OBJECT_CAPS["schedule_offset_bound"],
            )
            assert minw["min_width"] == adv["exact_minimum_window_width"]["min_width"]


def test_rule90_light_cone_false_positives_are_rejected():
    res = load_results()
    ctrl = res["rule90_naive_window_control"]
    naive = ctrl["naive_window_rigidity_without_localization"]
    assert naive["windows_tested"] == 156
    assert naive["naive_accepted_count"] == 53
    assert naive["naive_accepted_with_localization"] == 0
    assert len(naive["accepted"]) == 53
    for entry in naive["accepted"]:
        assert entry["localized_support_containment_holds"] is False
        assert entry["exterior_defect_cells_total"] >= 72
        assert entry["max_defect_span"] == 41
        assert entry["max_defect_span"] > ctrl["localized_pipeline"]["caps"]["span_max"]
    assert any(
        e["width"] == 1
        and e["velocity"] == 1
        and e["window_word_cycle"] == ["1"]
        and e["exterior_defect_cells_total"] > 0
        for e in naive["accepted"]
    )
    assert any(
        e["width"] == 1
        and e["velocity"] == -1
        and e["window_word_cycle"] == ["1"]
        and e["exterior_defect_cells_total"] > 0
        for e in naive["accepted"]
    )
    loc = ctrl["localized_pipeline"]
    assert loc["seeds_tested"] == 26
    assert loc["seeds_accepted"] == 0
    assert loc["species_count"] == 0
    assert loc["rejection_reasons"] == {"localization_violation_span_or_boundary": 26}
    # Independent direct check of the Rule-90 light-cone edge ray on the ring.
    center = 84
    n = 168
    x = 1 << center
    for _ in range(20):
        x = ca.ring_step_int(90, n, x)
    assert ((x >> (center + 20)) & 1) == 1
    assert ((x >> (center - 20)) & 1) == 1


def test_bounded_negative_rules():
    res = load_results()
    expected_reasons = {
        "30": {"localization_violation_span_or_boundary": 182},
        "45": {"no_rigid_translation_within_caps": 70, "localization_violation_span_or_boundary": 8},
        "22": {"localization_violation_span_or_boundary": 26},
        "90": {"localization_violation_span_or_boundary": 182},
    }
    expected_tested = {"30": 182, "45": 78, "22": 26, "90": 182}
    for rule_key in NEGATIVE:
        rec = res["negative_rules"][rule_key]
        od = rec["object_discovery"]
        assert od["seeds_tested"] == expected_tested[rule_key]
        assert od["seeds_accepted"] == 0
        assert od["species_count"] == 0
        assert rec["certificate"] is None
        assert od["rejection_reasons"] == expected_reasons[rule_key]
        assert sum(od["rejection_reasons"].values()) == od["seeds_tested"]
        assert rec["census"]["failures"] == 0


def test_identifiability_and_bundling_limitations():
    res = load_results()
    # Rule 184 has two single-cell localized species with opposite signs and
    # distinct comoving window words on the same ether.
    species184 = res["primary_rules"]["184"]["object_discovery"]["species"]
    single = [
        sp for sp in species184 if sp["canonical_shape_cycle"] == [[0]]
    ]
    assert {(sp["d"], tuple(sp["canonical_window_word_cycle"])) for sp in single} >= {
        (1, ("0",)),
        (-1, ("1",)),
    }
    # Rule 54 selected background is a temporal cycle: no ether residue.
    ether54 = res["primary_rules"]["54"]["certificate"]["ether_frame_velocity"]
    assert ether54["applicable"] is False
    # Rule 110 inert trailing port and readout-dependent state count.
    tr110 = res["primary_rules"]["110"]["certificate"]["boundary_transducer"]
    assert tr110["sensors"]["ext_-1"]["is_sensor"] is False
    ro = res["primary_rules"]["110"]["certificate"]["adversarial"][
        "readout_convention_alternatives"
    ]
    assert ro["window"]["minimal_states"] != ro["edges"]["minimal_states"]
    # Wider windows and misaligned anchors are cost/port coordinates.
    adv184 = res["primary_rules"]["184"]["certificate"]["adversarial"]
    widths = {a["width"]: a for a in adv184["alternative_widths"]}
    assert widths[1]["minimal_states"] < widths[2]["minimal_states"]
    assert all(
        a["exterior_defect_cells"] > 0
        for a in adv184["anchor_alternatives"]
        if a["anchor_shift"] != 0
    )


def test_manifest_and_claims_schema():
    res = load_results()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round11-object-discovery-general"
    assert manifest["command"] == "python3 -m experiments.round11_object_discovery.run_all"
    assert manifest["results_file"] == "data/results.json"
    actual_sha = hashlib.sha256(RESULTS_PATH.read_bytes()).hexdigest()
    assert manifest["results_sha256"] == actual_sha
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    required_sources = {
        "experiments/round11_object_discovery/__init__.py",
        "experiments/round11_object_discovery/ca.py",
        "experiments/round11_object_discovery/discovery.py",
        "experiments/round11_object_discovery/boundary.py",
        "experiments/round11_object_discovery/run_all.py",
        "experiments/round11_object_discovery/notes.md",
        "experiments/round11_object_discovery/claims.tsv",
        "tests/test_round11_object_discovery.py",
    }
    assert required_sources <= set(manifest["source_sha256"])
    for rel, digest in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel

    with CLAIMS_PATH.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == CLAIMS_HEADER
    assert len(rows) >= 12
    ids = set()
    statuses = set()
    for row in rows[1:]:
        assert len(row) == 9
        assert row[0] and row[0] not in ids
        ids.add(row[0])
        assert row[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
        statuses.add(row[2])
        assert row[7] == "round11-object-discovery-general"
        assert row[8] == "11"
        assert all(cell.strip() for cell in row)
    assert "proved" in statuses and "conjectural" in statuses
    assert res["scope"]["caps"]["object_discovery"]["q_max"] == 4
    assert res["scope"]["caps"]["observation"]["ring_width"] == 168
