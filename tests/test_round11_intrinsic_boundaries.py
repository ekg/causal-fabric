"""Tests for the Round-11 ``intrinsic-boundaries`` lane (A5).

Exact assertions only: no floating point, no randomness.  The committed
``data/results.json`` and ``manifest.json`` are checked against direct
recomputation for one small presentation and against the exact numbers quoted
in ``notes.md``.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round11_intrinsic_boundaries import core as C
from experiments.round11_intrinsic_boundaries import criteria as K
from experiments.round11_intrinsic_boundaries import experiments as E

BASE = Path(__file__).resolve().parents[1] / "experiments" / "round11_intrinsic_boundaries"
RESULTS = json.loads((BASE / "data" / "results.json").read_text())
MANIFEST = json.loads((BASE / "manifest.json").read_text())


# ---------------------------------------------------------------------------
# 1. Definitions and conventions
# ---------------------------------------------------------------------------


def test_eca_convention_and_calibration_rules():
    # calibration rules of context.md
    # rule 90: y_i = x_{i-1} XOR x_{i+1}
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert C.eca_bit(90, l, c, h) == (l ^ h)
                assert C.eca_bit(102, l, c, h) == (c ^ h)
                assert C.eca_bit(170, l, c, h) == h
    # rule 184 traffic formula
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert C.eca_bit(184, l, c, h) == ((l & (1 - c)) | (c & h) | (l & h))
    # rule 54 formula (l | h) ^ c
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert C.eca_bit(54, l, c, h) == ((l | h) ^ c)
    # rule 110 truth table
    assert [C.eca_bit(110, l, c, h) for l in (0,) for c in (0,) for h in (0, 1)] == [0, 1]
    assert [C.eca_bit(110, 1, c, h) for c in (0, 1) for h in (0, 1)] == [0, 1, 1, 0]


def test_ring_shift_and_period_conventions():
    # ring step of rule 170 is a pure left shift of the row (cell i <- cell i+1)
    x = C.word_to_int("1000")
    assert C.ring_word(C.ring_step(170, x, 4), 4) == "0001"
    # shift_s moves the pattern right by s
    w = "0001"
    assert C.shift_word(w, 1) == "1000"
    assert C.shift_word(w, -1) == "0010"
    assert C.min_spatial_period("0101") == 2
    assert C.min_spatial_period("0001") == 4
    assert C.canonical_rotation("1000") == "0001"


def test_rule54_ether_is_a_temporal_cycle_not_a_shift_orbit():
    w = "0001"
    orbit = [w]
    cur = C.word_to_int(w)
    for _ in range(3):
        cur = C.ring_step(54, cur, 4)
        orbit.append(C.ring_word(cur, 4))
    assert orbit == ["0001", "1011", "0100", "1110"]
    assert C.ring_step(54, C.word_to_int("1110"), 4) == C.word_to_int("0001")
    # no spatial shift maps 0001 to 1011
    assert not any(C.shift_word("0001", s) == "1011" for s in range(4))
    found = [
        o
        for o in C.enumerate_background_orbits(54, 14, 14)
        if o["p"] == 4 and C.canonical_rotation(o["base_word"]) == "0001"
    ]
    assert len(found) == 1 and found[0]["L"] == 4 and found[0]["shift_s"] is None


def test_rule110_ether_shift_background():
    eth = "00010011011111"
    x = C.word_to_int(eth)
    assert C.ring_word(C.ring_step(110, x, 14), 14) == C.shift_word(eth, 10)
    orbits = C.enumerate_background_orbits(110, 14, 14)
    found = [
        o
        for o in orbits
        if C.canonical_rotation(o["base_word"]) == eth
    ]
    assert len(found) == 1
    o = found[0]
    assert (o["p"], o["L"], o["shift_s"]) == (14, 7, 10)


def test_causal_interface_offsets_and_profiles():
    assert C.frame_external_offsets(2, 1, 1)["offsets"] == [2, 3]
    assert C.frame_external_offsets(2, 1, 0)["offsets"] == [-1, 2]
    assert C.frame_external_offsets(2, 1, -1)["offsets"] == [-2, -1]
    assert C.frame_external_offsets(1, 1, 1)["offsets"] == [1, 2]
    assert C.frame_external_offsets(3, 1, 1)["offsets"] == [3, 4]
    assert C.frame_external_offsets(2, 2, 2)["offsets"] == [2, 3, 4, 5]
    assert C.frame_external_offsets(2, 2, 2)["n_input_bits"] == 4
    # Rule-110 block frame (q=3, d=2): q-d = 1 left cell, q+d = 5 right cells
    ext = C.frame_external_offsets(7, 3, 2)
    assert ext["left_offsets"] == [-1]
    assert ext["right_offsets"] == [7, 8, 9, 10, 11]
    assert ext["n_input_bits"] == 6
    # Round-9 economy profile table reproduced exactly
    expected = {
        (184, 1, 1, 1, "edge"): (2, 1, 2, 1, 8, 10),
        (184, 2, 1, 1, "edge"): (4, 2, 2, 2, 16, 40),
        (184, 3, 1, 1, "edge"): (7, 3, 2, 2, 28, 98),
        (184, 1, 1, 0, "edge"): (2, 1, 2, 1, 8, 10),
        (54, 2, 1, 1, "word"): (4, 2, 2, 2, 16, 40),
    }
    for (rule, w, q, d, ro), want in expected.items():
        p = C.block_frame_transducer(rule, w, q, d, ro)["profile"]
        got = (
            p["q_states"],
            p["state_bits"],
            p["input_bits_per_step"],
            p["output_bits_per_step"],
            p["transition_entries"],
            p["program_bits"],
        )
        assert got == want, (rule, w, q, d, ro, got, want)


def test_shrink_block_is_the_exact_cone():
    # one step on a 3-bit block is the local rule
    for rule in (110, 54, 184, 30):
        for word in range(8):
            l, c, h = word & 1, (word >> 1) & 1, (word >> 2) & 1
            assert C.shrink_block(word, 3, rule, 1) == C.eca_bit(rule, l, c, h)
    # two steps on a 5-bit block equals the direct zero-padded 5-cell evolution
    for rule in (110, 54, 184, 30):
        for word in range(32):
            x = word
            for _ in range(2):
                out = 0
                for i in range(5):
                    def bitf(j, x=x):
                        return 0 if (j < 0 or j >= 5) else (x >> j) & 1

                    if C.eca_bit(rule, bitf(i - 1), bitf(i), bitf(i + 1)):
                        out |= 1 << i
                x = out
            assert C.shrink_block(word, 5, rule, 2) == (x >> 2) & 1


# ---------------------------------------------------------------------------
# 2. Background discovery and selection
# ---------------------------------------------------------------------------


def test_background_family_counts_and_selection():
    fam = RESULTS["background_family"]
    assert fam["110"]["n_orbits"] == 12 and fam["110"]["n_shift_orbits"] == 5
    assert fam["54"]["n_orbits"] == 25 and fam["54"]["n_shift_orbits"] == 6
    assert fam["184"]["n_orbits"] == 353 and fam["184"]["n_shift_orbits"] == 353
    assert fam["30"]["n_orbits"] == 7 and fam["30"]["n_shift_orbits"] == 5
    for rule in ("110", "54", "184", "30"):
        orbits = C.enumerate_background_orbits(int(rule), 14, 14)
        assert len(orbits) == fam[rule]["n_orbits"]
        assert E.sha256_json(
            [[o["p"], o["L"], o["shift_s"], o["word_cycle"]] for o in orbits]
        ) == fam[rule]["orbits_sha256"]

    pres = RESULTS["presentations"]
    best = pres["r110_glider_a"]["background_selection"]["best"]
    assert (best["p"], best["L"], best["shift_s"], best["max_defect"]) == (
        14,
        7,
        10,
        5,
    )
    assert best["n_phase_ties"] == 7
    assert pres["r110_glider_a"]["background_selection"]["ranking_top"][1][
        "max_defect"
    ] == 107
    best54 = pres["r54_glider"]["background_selection"]["best"]
    assert (best54["p"], best54["L"], best54["max_defect"]) == (4, 4, 2)
    best184 = pres["r184_car"]["background_selection"]["best"]
    assert (best184["p"], best184["base_word"], best184["max_defect"]) == (
        1,
        "0",
        1,
    )
    best30 = pres["r30_spread"]["background_selection"]["best"]
    assert (best30["p"], best30["base_word"], best30["max_defect"]) == (
        1,
        "0",
        28,
    )
    # exact basin cross-check with Round-9 on the Rule-110 ether
    assert pres["r110_glider_a"]["background_basin"] == {
        "p": 14,
        "ring_states": 16384,
        "basin_size": 8442,
        "basis": (
            "states of the p-ring whose forward orbit meets the shift closure "
            "of the temporal cycle"
        ),
    }
    assert pres["r54_glider"]["background_basin"]["basin_size"] == 8
    assert pres["r54_glider"]["background_basin"]["ring_states"] == 16


# ---------------------------------------------------------------------------
# 3. C1 symmetry-defect criterion
# ---------------------------------------------------------------------------


def test_c1_symmetry_defect_objects():
    c1 = RESULTS["c1_symmetry_defect"]
    # Rule 110 glider A
    comps = c1["r110_glider_a"]["components"]
    assert len(comps) == 2
    main = comps[-1]
    assert main["rigid"] == {"q": 3, "d": 2, "onset": 3, "checks": 25}
    assert main["localized"] is True
    pa = main["phase_aligned"]
    assert pa["phase_widths"] == {"0": 4, "1": 5, "2": 7}
    assert pa["phase_anchors"] == {"0": 152, "1": 151, "2": 150}
    assert pa["constant_window_width"] == 7
    assert main["frame_velocities"]["ether_frame_residue_mod_p"] == 0
    assert main["frame_velocities"]["phase_locked"] is True
    # Rule 110 stationary
    comp = c1["r110_stationary"]["components"][0]
    assert comp["rigid"] == {"q": 7, "d": 0, "onset": 2, "checks": 22}
    assert comp["phase_aligned"]["constant_window_width"] == 14
    # Rule 54 glider
    comp = c1["r54_glider"]["components"][0]
    assert comp["rigid"] == {"q": 1, "d": 1, "onset": 0, "checks": 20}
    assert comp["phase_aligned"]["phase_widths"] == {"0": 2}
    assert comp["phase_aligned"]["phase_anchors"] == {"0": 1}
    assert comp["frame_velocities"]["ether_frame_residue_mod_p"] == 1
    # Rule 184 car
    comp = c1["r184_car"]["components"][0]
    assert comp["rigid"] == {"q": 1, "d": 1, "onset": 0, "checks": 12}
    assert comp["phase_aligned"]["constant_window_width"] == 1
    assert comp["phase_aligned"]["phase_anchors"] == {"0": 0}
    # Rule 30 negative control
    comp30 = c1["r30_spread"]["components"][0]
    assert comp30["localized"] is False and comp30["rigid"] is None
    widths30 = [h["width"] for h in comp30["hull_widths"]]
    assert widths30[:10] == [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]


def test_c1_recompute_r184_presentation_matches_committed():
    orbit_cache = {}
    preset = [
        p for p in E.default_presets() if p["id"] == "r184_car"
    ][0]
    prep = E.prepare_presentation(preset, orbit_cache)
    c1 = E.c1_for_presentation(prep)
    committed = RESULTS["c1_symmetry_defect"]["r184_car"]
    assert c1["n_components"] == committed["n_components"]
    assert c1["defect_sizes_by_time"] == committed["defect_sizes_by_time"]
    assert c1["components"][0]["rigid"] == committed["components"][0]["rigid"]
    assert (
        c1["components"][0]["phase_aligned"]
        == committed["components"][0]["phase_aligned"]
    )
    # background selection reproduces the committed best
    assert prep["best"]["base_word"] == RESULTS["presentations"]["r184_car"][
        "background_selection"
    ]["best"]["base_word"]


# ---------------------------------------------------------------------------
# 4. C2 causal-state / domain-partition criterion
# ---------------------------------------------------------------------------


def test_c2_identities_and_domain_walls():
    agr = RESULTS["agreement"]
    c2 = RESULTS["c2_causal_state"]
    for pid in agr:
        assert agr[pid]["c2_dilation_identity_all_depths"] is True
        assert agr[pid]["c2_residual_walls_equal_defect_boundary_k0"] is True
        assert agr[pid]["c2_residual_walls_equal_defect_boundary_k1"] is False
    # exact saturation / residual-wall numbers quoted in notes.md
    assert agr["r110_glider_a"]["c2_plain_walls_background_t0"] == 120
    assert agr["r110_glider_a"]["c2_plain_walls_object_t0"] == 122
    assert agr["r54_glider"]["c2_plain_walls_background_t0"] == 44
    assert agr["r54_glider"]["c2_plain_walls_object_t0"] == 44
    assert agr["r184_car"]["c2_plain_walls_background_t0"] == 0
    assert agr["r184_car"]["c2_plain_walls_object_t0"] == 2
    flat = {
        (pid, k): c2[pid][k]["background_relative"][
            "residual_boundary_identity_mismatches"
        ]
        for pid in c2
        for k in ("1", "2")
    }
    assert flat[("r110_glider_a", "1")] == 30
    assert flat[("r110_glider_a", "2")] == 29
    assert flat[("r54_glider", "1")] == 20
    assert flat[("r54_glider", "2")] == 19
    assert flat[("r184_car", "1")] == 12
    assert flat[("r184_car", "2")] == 11
    assert flat[("r30_spread", "1")] == 24
    assert flat[("r30_spread", "2")] == 23
    # plain wall saturation at larger depth
    assert c2["r110_glider_a"]["2"]["wall_count_by_time"]["0"] == 280
    assert c2["r54_glider"]["1"]["wall_count_by_time"]["0"] == 88


def test_c2_quotient_fibres_and_dilation_directly():
    # rule 184, k=1: 32 past words -> 8 causal-state classes, max fibre 7
    rep = K.causal_state_report(184, [1 << t for t in range(6)], 24, 5, 1, None)
    q = rep["quotient"]
    assert (q["past_word_count"], q["n_classes"], q["max_fiber"]) == (32, 8, 7)
    committed = RESULTS["c2_causal_state"]["r184_car"]["1"]["quotient"]
    assert q["n_classes"] == committed["n_classes"]
    assert q["max_fiber"] == committed["max_fiber"]
    # the dilation identity on the r184 presentation
    prep = E.prepare_presentation(
        [p for p in E.default_presets() if p["id"] == "r184_car"][0], {}
    )
    rep1 = K.causal_state_report(
        184, prep["rows"], 24, 12, 1, prep["bg"]
    )
    br = rep1["background_relative"]
    assert br["dilation_identity_mismatches"] == 0
    assert br["residual_boundary_identity_mismatches"] > 0
    rep0 = K.causal_state_report(
        184, prep["rows"], 24, 12, 0, prep["bg"]
    )
    assert rep0["background_relative"]["residual_boundary_identity_mismatches"] == 0


# ---------------------------------------------------------------------------
# 5. C3 objective minimization
# ---------------------------------------------------------------------------


def test_c3_objective_thresholds_and_minimizers():
    # direct arithmetic on a synthetic candidate
    cand = {
        "profile": {"state_bits": 2, "input_bits_per_step": 6},
        "max_leak": 3,
    }
    assert K.objective_value(cand, Fraction(1, 2), Fraction(1)) == Fraction(2) + 6 + Fraction(3, 2)
    mms = K.objective_minimizers([cand], Fraction(1))
    assert mms["n_minimizers"] == 1 and mms["best_value"] == "5"

    # Rule 54 exact threshold at gamma = 1
    w3 = RESULTS["identifiability"]["w3_weight_dependence_r54"]["gamma_table"]
    assert w3["0"]["widths"] == [1]
    assert w3["1/2"]["widths"] == [1] and w3["1/2"]["leaks"] == [1]
    assert w3["1"]["widths"] == [1, 2]
    assert w3["3/2"]["widths"] == [2] and w3["3/2"]["leaks"] == [0]
    assert w3["2"]["widths"] == [2]

    # Rule 184: unique defect-support window w=1 (anchor 0) for gamma >= 1/2
    c3 = RESULTS["c3_objective"]["r184_car"]
    for key in ("beta=0,gamma=3", "beta=0,gamma=2", "beta=1,gamma=2"):
        mm = c3["minimizers_by_weight"][key]
        assert mm["n_minimizers"] == 1
        m = mm["minimizers"][0]
        assert (m["width"], m["anchor"], m["q"], m["d"], m["max_leak"]) == (
            1,
            0,
            1,
            1,
            0,
        )

    # Rule 110 glider: unique leak-0 minimiser at gamma=3 equals the C1 window
    c3a = RESULTS["c3_objective"]["r110_glider_a"]
    mm = c3a["minimizers_by_weight"]["beta=0,gamma=3"]
    assert mm["n_minimizers"] == 1
    m = mm["minimizers"][0]
    assert (m["width"], m["anchor"], m["q"], m["d"], m["max_leak"]) == (
        7,
        150,
        3,
        2,
        0,
    )
    assert m["width"] == RESULTS["agreement"]["r110_glider_a"][
        "c1_intrinsic_constant_window_width"
    ]
    # at gamma = 0 every minimiser has width 1
    mm0 = c3a["minimizers_by_weight"]["beta=0,gamma=0"]
    assert {m["width"] for m in mm0["minimizers"]} == {1}
    assert max(m["max_leak"] for m in mm0["minimizers"]) > 0
    # selected width grows with gamma: 1 -> 3 -> 7 (notes.md section 6.1)
    mms = c3a["minimizers_by_weight"]
    assert mms["beta=0,gamma=1/2"]["n_minimizers"] == 8
    assert {m["max_leak"] for m in mms["beta=0,gamma=1/2"]["minimizers"]} == {4}
    assert mms["beta=0,gamma=1"]["n_minimizers"] == 11
    assert {m["width"] for m in mms["beta=0,gamma=1"]["minimizers"]} == {1, 2, 3}
    assert mms["beta=0,gamma=3/2"]["n_minimizers"] == 1
    assert mms["beta=0,gamma=3/2"]["minimizers"][0]["width"] == 3
    assert {m["width"] for m in mms["beta=0,gamma=2"]["minimizers"]} == {3, 5, 7}
    # Rule 54 minimiser counts quoted in the notes table
    c3_54 = RESULTS["c3_objective"]["r54_glider"]["minimizers_by_weight"]
    assert c3_54["beta=0,gamma=1/2"]["n_minimizers"] == 3
    assert c3_54["beta=0,gamma=1"]["n_minimizers"] == 4
    assert c3_54["beta=0,gamma=3/2"]["n_minimizers"] == 1
    # Pareto frontier: the unique leak-0 point has state_bits 7
    pareto = c3a["pareto_word_readout"]
    leak0 = [p for p in pareto if p["max_leak"] == 0]
    assert len(leak0) == 1 and leak0[0]["state_bits"] == 7 and leak0[0]["width"] == 7
    assert c3a["n_gamma_breakpoints_beta0"] == 108


def test_static_partition_collapse():
    assert K.block_horizon_classes(110, 4, 3) == 16
    assert K.block_horizon_classes(54, 4, 3) == 16
    assert K.block_horizon_classes(30, 4, 3) == 16
    assert K.block_horizon_classes(184, 4, 3) == 15
    assert K.block_horizon_classes(184, 5, 3) == 27
    st = RESULTS["c3_static_partitions"]
    for rule in ("110", "54", "184", "30"):
        rep = st[rule]
        assert rep["n"] == 5 and rep["n_partitions"] == 16
        assert rep["subadditivity_failures"] == 0
        assert rep["minimizers_by_beta"]["0"]["n_minimizers"] == 16
        assert rep["minimizers_by_beta"]["0"]["n_nontrivial"] == 15
        for b in ("1/2", "1"):
            mm = rep["minimizers_by_beta"][b]
            assert mm["n_minimizers"] == 1
            assert mm["minimizers"] == [[5]]
            assert mm["n_nontrivial"] == 0


# ---------------------------------------------------------------------------
# 6. Gauge symmetries
# ---------------------------------------------------------------------------


def test_gauge_symmetries():
    g = RESULTS["gauge"]
    # translation gauge
    prof_hashes = {row["profile_sha256"] for row in g["translation"]}
    assert len(prof_hashes) == 1
    assert all(
        row["defect_supports_are_shifted"] and row["hull_widths_equal"]
        for row in g["translation"]
    )
    # background-phase gauge: 7 minimal placements, identical defect trajectories
    bp = g["background_phase"]
    assert bp["n_minimal_phases"] == 7
    assert bp["max_defect"] == 5
    assert bp["hull_width_sequences_cyclically_permuted"] is True
    seqs = {tuple(p["defect_sizes"]) for p in bp["phases"]}
    assert len(seqs) == 1
    # clock gauge: equal state_bits and leak, different table/interface cost
    clock = {(r["q"], r["d"], r["width"]): r["profile"] for r in g["clock"]}
    for w in (2, 3):
        a = clock[(3, 2, w)]
        b = clock[(6, 4, w)]
        assert a["state_bits"] == b["state_bits"]
        assert b["input_bits_per_step"] == 2 * a["input_bits_per_step"]
        assert b["transition_entries"] > a["transition_entries"]
        assert b["program_bits"] > a["program_bits"]
    # reflection gauge
    for row in g["reflection"]:
        if row["readout"] in ("word", "edge"):
            assert row["profiles_equal"] is True
        elif row["readout"] in ("leading", "trailing"):
            if row["rule"] == 90:
                assert row["profiles_equal"] is True
            else:
                assert row["profiles_equal"] is False


# ---------------------------------------------------------------------------
# 7. Identifiability witnesses
# ---------------------------------------------------------------------------


def test_identifiability_witnesses_w1_w2_w4():
    ident = RESULTS["identifiability"]
    w1 = ident["w1_width_anchor_ambiguity_r184"]
    assert w1["widths_with_zero_leak"] == [1, 2, 3, 4]
    for row in w1["rows"]:
        if row["width"] == 1 and row["anchor"] != 0:
            assert row["max_leak"] == 1
    w2_bundling = [
        r for r in w1["rows"] if r["width"] == 2 and r["anchor"] in (-1, 0)
    ]
    assert len(w2_bundling) == 2
    assert all(r["max_leak"] == 0 for r in w2_bundling)
    assert len({r["program_bits"] for r in w2_bundling}) == 1
    assert len({r["q_states"] for r in w2_bundling}) == 1

    w2 = ident["w2_background_dependence"]
    assert any(
        row["presentation"] == "r110_glider_a"
        and row["background_word"] == "0"
        and row["any_localized_rigid"] is False
        and row["max_defect"] == 163
        for row in w2
    )
    assert any(
        row["presentation"] == "r184_car"
        and row["background_word"] == "1"
        and row["any_localized_rigid"] is False
        for row in w2
    )

    w4 = ident["w4_profile_collision_r184"]
    assert w4["profiles_equal"] is True
    assert w4["moving_profile"]["program_bits"] == 10
    assert w4["moving_leak"] == 0 and w4["static_leak"] == 12


def test_identifiability_witnesses_w5_w7():
    w5 = RESULTS["identifiability"]["w5_hull_tie"]
    assert w5["hull"] == {"hull_width": 4, "arcs": [[0, 4], [3, 4]], "tie": True}
    assert w5["unique_witness"]["tie"] is False
    assert w5["unique_witness"]["hull_width"] == 3
    # direct check
    assert C.circular_hull([0, 3], 6)["tie"] is True
    assert C.circular_hull([0, 2], 6)["arcs"] == [[0, 3]]

    w7 = RESULTS["identifiability"]["w7_readout_encoding"]
    for row in w7:
        if row["rule"] in (54, 110, 184, 30):
            # leading-bit readout collapses state_bits to 1 for every width
            assert row["state_bits"]["leading"] == 1
        if row["rule"] == 54 and row["width"] in (1, 2, 3, 4):
            assert row["state_bits"]["word"] == row["width"]
    sweep54 = RESULTS["c3_readout_sweep"]["r54_glider"]
    mm = sweep54["minimizers_by_weight"]["beta=0,gamma=2"]
    assert mm["n_minimizers"] == 5
    assert {m["readout"] for m in mm["minimizers"]} == {"leading"}
    assert sorted({m["width"] for m in mm["minimizers"]}) == [2, 3, 4]
    sweep184 = RESULTS["c3_readout_sweep"]["r184_car"]
    mm184 = sweep184["minimizers_by_weight"]["beta=0,gamma=2"]
    assert mm184["n_minimizers"] == 7
    assert {m["width"] for m in mm184["minimizers"]} == {1, 2, 3, 4}


def test_identifiability_witnesses_w8():
    w8 = RESULTS["identifiability"]["w8_causal_state_blindness"]
    assert all(row["n_other_members"] > 0 for row in w8["rows"])
    # Rule 184, k=1: a car one site ahead of the centre is invisible
    row = [
        r
        for r in w8["rows"]
        if r["rule"] == 184 and r["k"] == 1 and r["background_past"] == "zero_past"
    ][0]
    assert row["example_other_member"] == 8
    assert C.shrink_block(8, 5, 184, 1) == C.shrink_block(0, 5, 184, 1) == 0
    # direct fibre computation matches the committed fibre size
    fut = C.shrink_block(0, 5, 184, 1)
    fibre = [w for w in range(32) if C.shrink_block(w, 5, 184, 1) == fut]
    assert len(fibre) == row["fiber_size"] == 3


# ---------------------------------------------------------------------------
# 8. Synthesis checks, committed results and manifest hashes
# ---------------------------------------------------------------------------


def test_synthesis_checks_and_manifest():
    checks = RESULTS["checks"]
    assert RESULTS["check_summary"]["n_passed"] == RESULTS["check_summary"]["n_checks"]
    assert RESULTS["check_summary"]["failures"] == []
    for name, value in checks.items():
        assert value is True, name
    # manifest integrity
    blob = (BASE / "data" / "results.json").read_bytes()
    assert MANIFEST["results_file"] == "data/results.json"
    assert MANIFEST["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert MANIFEST["lane"] == "round11_intrinsic_boundaries"
    root = BASE.parents[1]
    for rel, sha in MANIFEST["source_sha256"].items():
        path = root / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, rel
    assert f"experiments/{MANIFEST['lane']}/notes.md" in MANIFEST["source_sha256"]
    assert f"tests/test_{MANIFEST['lane']}.py" in MANIFEST["source_sha256"]
    # claims.tsv schema: exactly 9 tab-separated columns, unique ids
    lines = (BASE / "claims.tsv").read_text().splitlines()
    assert lines[0].split("\t") == [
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
    ids = []
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line[:80]
        assert cols[7] == "round11-intrinsic-boundaries"
        assert cols[8] == "11"
        ids.append(cols[0])
    assert len(ids) == len(set(ids)) == 16
    assert ids[0] == "IB-01" and ids[-1] == "IB-16"
