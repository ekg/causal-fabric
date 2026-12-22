"""Tests for Round-13 lane A6 (intrinsic identifiability and composition)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round13_intrinsic_id import core as C
from experiments.round13_intrinsic_id import criteria as K
from experiments.round13_intrinsic_id import segmentation as S
from experiments.round13_intrinsic_id import experiments as E

ROOT = Path(__file__).resolve().parents[1]
LANE = "round13_intrinsic_id"
BASE = ROOT / "experiments" / LANE


def _load_results() -> dict:
    return json.loads((BASE / "data" / "results.json").read_text())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Definitions and conventions
# ---------------------------------------------------------------------------


def test_definitions_and_conventions():
    assert C.rule_bit(110, 1, 0, 0) == (110 >> 4) & 1
    # ring_step agrees with the cell-loop reference on deterministic rows
    for rule in (110, 54, 184, 30, 90):
        for x in (0, 1, 5, 0b101101, 0b110011001):
            n = 12
            assert C.ring_step(rule, x, n) == C.ring_step_naive(rule, x, n)
    assert C.shift_word("0001001", 2) == "0100010"
    assert C.min_spatial_period("0101") == 2
    assert C.min_spatial_period("00010011011111") == 14
    assert C.temporal_period(14, 10) == 7
    assert C.ceil_log2(1) == 0 and C.ceil_log2(2) == 1 and C.ceil_log2(9) == 4


def test_rule_symmetry_library_and_boundaries():
    sym = {r: C.rule_reflection_symmetric(r) for r in range(256)}
    assert [r for r in range(256) if sym[r]]  # nonempty
    assert sym[54] and sym[90] and sym[204] and sym[0] and sym[255]
    assert not sym[110] and not sym[184] and not sym[30] and not sym[170]
    assert C.reflected_rule(110) != 110
    assert C.universal_zero_influence_cut_rules() == [0, 51, 204, 255]
    counts = {
        r: len(C.enumerate_background_orbits(r, 14, 14))
        for r in (110, 54, 184, 30)
    }
    assert counts == {110: 12, 54: 25, 184: 353, 30: 7}
    # circular run helper
    assert S.circular_runs(0b0000, 4) == []
    assert S.circular_runs(0b1111, 4) == [(0, 3, 4)]
    assert S.circular_runs(0b1011, 4) == [(3, 1, 3)]


def test_gauge_invariances():
    orb = [o for o in C.enumerate_background_orbits(110, 14, 14)
           if o["canonical_key"] == E.ETHER_110][0]
    check = K.translation_and_temporal_gauge_check(110, orb, 14)
    assert check["n_combinations"] == 98
    assert check["distinct_canonical_hashes"] == 1
    assert check["invariant"]
    x = C.word_to_int("00010011011111")
    for s in range(14):
        assert C.canonical_row_gauge(x, 14, 110) == C.canonical_row_gauge(
            C.shift_int(x, s, 14), 14, 110
        )
    # reflection is not a symmetry of Rule 110
    w = K.reflection_witness(110)
    assert not w["reflection_symmetric"]
    assert w["first_mismatch_witness"] is not None
    # but is a symmetry of Rule 54
    w54 = K.reflection_witness(54)
    assert w54["reflection_symmetric"]
    assert w54["first_mismatch_witness"] is None


# ---------------------------------------------------------------------------
# Reference-free shift-ether witness and kinematics
# ---------------------------------------------------------------------------


def test_shift_ether_witness_and_charges():
    r = _load_results()
    se = r["e2_reference_free_segmentation"]["shift_ether"]
    assert se["declared_phase_witness"]["defect_counts_vs_unshifted_ether"] == [
        11, 67, 123, 179, 235, 291
    ]
    assert se["declared_phase_witness"]["matches_expected"]
    s0 = se["slices"]["0"]
    assert len(s0["exclusive_regions"]) == 2
    assert s0["n_overlap_regions"] == 1
    assert s0["overlap_regions"][0]["length"] == 3
    assert s0["n_gap_regions"] == 0
    cc = s0["charge_closure"]
    assert cc["p"] == 14 and cc["sum_mod_p"] == 0
    assert sorted(cc["Q_values"]) == [6, 8]
    # horizon h=8: split shifts to two gaps but charges unchanged
    h8 = se["window_h8_segmentation"]["0"]
    assert sorted(g["length"] for g in h8["gap_regions"]) == [4, 4]
    assert sorted(h8["charge_closure"]["Q_values"]) == [6, 8]
    # t=420 domains
    s420 = se["slices"]["420"]
    lengths = sorted(x["length"] for x in s420["exclusive_regions"])
    assert lengths == [509, 608]
    assert s420["charge_closure"]["sum_mod_p"] == 0


def test_shift_ether_kinematics():
    r = _load_results()
    kin = r["e3_tracking_composition"]["shift_ether_kinematics"]
    assert kin["left_boundary_best_exact_recurrence"] == {
        "q": 4, "d": -2, "mismatches": 0
    }
    assert kin["right_boundary_best_exact_recurrence"] == {
        "q": 3, "d": 2, "mismatches": 0
    }
    assert kin["left_velocity"] == "-1/2"
    assert kin["right_velocity"] == "2/3"
    assert kin["gap_length_histogram"] == {"0": 429}
    assert kin["inner_domain_lengths_at_0_84_420"] == [19, 117, 509]
    assert sum(kin["overlap_length_histogram"].values()) == 429
    assert kin["charges"]["sum_mod_p"] == 0


# ---------------------------------------------------------------------------
# Panel segmentations, Round-11 comparison, composition
# ---------------------------------------------------------------------------


def test_panel_segmentation_and_round11_comparison():
    r = _load_results()
    e2 = r["e2_reference_free_segmentation"]
    # glider: one domain + gap widths 4,5,7
    sl0 = e2["r110_glider_a"]["slices"]["0"]
    assert len(sl0["exclusive_regions"]) == 1
    assert [g["length"] for g in sl0["gap_regions"]] == [4]
    # r54: two identical placement explanations
    r54 = e2["r54_glider"]["slices"]["0"]
    assert len(r54["exclusive_regions"]) == 1
    assert r54["exclusive_regions"][0]["n_explanations"] == 2
    assert [g["length"] for g in r54["gap_regions"]] == [2]
    # r30 spreading gap
    r30 = e2["r30_spread"]["slices"]
    assert r30["0"]["gap_regions"][0]["length"] == 1
    assert r30["24"]["gap_regions"][0]["length"] == 49
    # Round-11 comparison
    comp = r["e4_boundaries_round11"]["round11_reference"]["comparison"]
    for pid in (
        "r110_glider_a",
        "r110_stationary",
        "r54_glider",
        "r184_car",
        "r30_spread",
    ):
        assert comp[pid]["exact_match"], pid
    assert comp["r110_glider_a"]["match_times"] == 28
    assert comp["r110_stationary"]["match_times"] == 31
    assert comp["r54_glider"]["match_times"] == 21
    assert comp["r184_car"]["match_times"] == 10
    assert comp["r184_car"]["alias_times"] == [10, 11, 12]
    assert comp["r30_spread"]["match_times"] == 25
    assert r["e4_boundaries_round11"]["round11_reference"]["sha256"] == (
        "e59794a8ad3245ee50600638fadff20e40737819518ec5549b22570edf3bc936"
    )
    # rigid recurrences
    tr = r["e3_tracking_composition"]["gap_tracking"]
    assert (tr["r110_glider_a"]["rigid_recurrence"]["q"],
            tr["r110_glider_a"]["rigid_recurrence"]["d"]) == (3, 2)
    assert (tr["r110_stationary"]["rigid_recurrence"]["q"],
            tr["r110_stationary"]["rigid_recurrence"]["d"]) == (7, 0)
    assert (tr["r54_glider"]["rigid_recurrence"]["q"],
            tr["r54_glider"]["rigid_recurrence"]["d"]) == (1, 1)
    assert (tr["r184_car"]["rigid_recurrence"]["q"],
            tr["r184_car"]["rigid_recurrence"]["d"]) == (1, 1)
    assert tr["r30_spread"]["rigid_recurrence"] == {"rigid": False}


def test_composition_stability_and_descriptor_collisions():
    r = _load_results()
    e3 = r["e3_tracking_composition"]
    amb = e3["decomposition_ambiguity_r184"]
    assert amb["both_exact"]
    assert amb["decomposition_A"]["mismatches"] == 0
    assert amb["decomposition_B"]["mismatches"] == 0
    assert e3["additive_control_r90"]["linear"]
    assert e3["additive_control_r90"]["superposition_mismatches"] == 0
    ann = e3["shift6_annihilating_bubble"]
    assert ann["annihilation_time"] == 20
    assert ann["identical_to_ether_after_annihilation"]
    assert ann["diff_counts_vs_ether_t0_to_20"][0] == 14
    assert ann["diff_counts_vs_ether_t0_to_20"][-1] == 0
    dc = r["e4_boundaries_round11"]["descriptor_collisions"]
    assert dc["r184_cost_profile_collision"]
    assert dc["r54_leading_readout_collapses_width"]
    assert dc["r54_word_readout_separates_width"]


# ---------------------------------------------------------------------------
# Boundary criteria, identifiability no-go witnesses
# ---------------------------------------------------------------------------


def test_boundary_criteria_and_transfer():
    r = _load_results()
    e4 = r["e4_boundaries_round11"]
    assert e4["universal_center_only_rules"] == [0, 51, 204, 255]
    assert not e4["influence_cuts"]["r110_glider_a"][
        "universal_zero_influence_cut"
    ]
    assert e4["influence_cuts"]["r30_spread"]["zero_influence_pairs"] == 0
    pt = e4["partition_transfer"]
    for rule in ("110", "54", "184", "30"):
        assert pt[rule]["n_partitions"] == 16
        assert pt[rule]["partitions_with_zero_b1_mismatch"] == 16
        assert pt[rule]["max_b1_mismatch"] == 0
        assert pt[rule]["partitions_with_zero_b0_mismatch"] == 1
    # plain wall saturation
    walls = e4["plain_causal_walls"]
    assert walls["r110_glider_a"]["wall_counts"]["0"]["per_t"][0]["walls"] == 122
    assert walls["r54_glider"]["wall_counts"]["1"]["per_t"][0]["walls"] == 88
    for c in e4["checks"].values():
        assert c


def test_identifiability_witnesses():
    r = _load_results()
    e5 = r["e5_identifiability"]
    alt = e5["w1_alternative_background"]
    assert alt["r110_glider_a"]["selected_max_defect"] == 5
    assert alt["r110_glider_a"]["alternative_max_defect"] == 163
    assert alt["r184_car"]["selected_max_defect"] == 1
    assert alt["r184_car"]["alternative_max_defect"] == 23
    # template alias by horizon
    alias = e5["w2_template_alias_r184"]["by_horizon_h"]
    assert alias["0"]["gap_sites"] == 0
    assert alias["2"]["gap_sites"] == 1
    assert alias["3"]["gap_sites"] == 2
    # common substring witnesses
    common = e5["w3_indistinguishable_templates"]
    assert common["110"]["max_common_cyclic_substring_length"] == 12
    assert common["54"]["max_common_cyclic_substring_length"] == 13
    assert common["184"]["max_common_cyclic_substring_length"] == 13
    assert common["30"]["max_common_cyclic_substring_length"] == 7
    # boundary gauge
    w4 = e5["w4_boundary_overlap_gauge"]
    assert w4["h0"]["overlap_lengths"] == [3]
    assert sorted(w4["h8"]["gap_lengths"]) == [4, 4]
    assert sorted(w4["h0"]["charge_closure"]["Q_values"]) == [6, 8]
    assert sorted(w4["h8"]["charge_closure"]["Q_values"]) == [6, 8]
    # decomposition ambiguity + additive control
    assert e5["w5_decomposition_ambiguity"]["both_exact"]
    assert e5["additive_control"]["linear"]


# ---------------------------------------------------------------------------
# Pangenome representation and declared costs
# ---------------------------------------------------------------------------


def test_pangenome_costs_and_bias():
    r = _load_results()
    e6 = r["e6_pangenome"]
    tg = e6["template_graphs"]
    assert (tg["110"]["n_nodes"], tg["110"]["node_dictionary_bits"],
            tg["110"]["total_graph_bits"]) == (12, 758, 784)
    assert (tg["54"]["n_nodes"], tg["54"]["total_graph_bits"]) == (25, 1344)
    assert (tg["184"]["n_nodes"], tg["184"]["total_graph_bits"]) == (353, 8706)
    assert (tg["30"]["n_nodes"], tg["30"]["total_graph_bits"]) == (7, 151)
    cg = e6["recurrent_configuration_graphs"]
    assert cg["110"]["instance_plus_dictionary_bits"] < cg["110"]["raw_spacetime_bits"]
    assert cg["54"]["instance_plus_dictionary_bits"] < cg["54"]["raw_spacetime_bits"]
    assert cg["184"]["instance_plus_dictionary_bits"] < cg["184"]["raw_spacetime_bits"]
    # negative gains preserved honestly
    assert cg["30"]["instance_plus_dictionary_bits"] > cg["30"]["raw_spacetime_bits"]
    assert cg["90"]["instance_plus_dictionary_bits"] > cg["90"]["raw_spacetime_bits"]
    bias = e6["reference_free_bias"]
    assert bias["shift_ether_t0"]["full_library_instance_bits"] == 71
    assert bias["shift_ether_t0"]["privileged_reference_instance_bits"] == 56
    assert bias["shift_ether_t420"]["full_library_instance_bits"] == 71
    assert bias["shift_ether_t420"]["privileged_reference_instance_bits"] == 546
    assert bias["shift_ether_t420"]["preferred"] == "full_library"
    assert bias["r110_glider_t0"]["preferred"] == "tie"
    # node bit formula for the ether orbit: 14+4+3+1+4
    orb = [o for o in C.enumerate_background_orbits(110, 14, 14)
           if o["canonical_key"] == E.ETHER_110][0]
    assert K.orbit_node_bits(orb) == 26


# ---------------------------------------------------------------------------
# Manifest, artifacts and claims schema
# ---------------------------------------------------------------------------


def test_manifest_claims_and_artifact_hashes():
    manifest = json.loads((BASE / "manifest.json").read_text())
    results_path = BASE / "data" / "results.json"
    assert manifest["lane"] == LANE
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    assert f"tests/test_{LANE}.py" in manifest["source_sha256"]
    # claims schema
    lines = (BASE / "claims.tsv").read_text().splitlines()
    assert lines[0].split("\t") == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    ids = []
    for row in lines[1:]:
        cols = row.split("\t")
        assert len(cols) == 9, row
        assert cols[7] == "round13-intrinsic-identifiability"
        assert cols[8] == "13"
        ids.append(cols[0])
    assert len(ids) >= 12 and len(set(ids)) == len(ids)
    # results check summary must be clean and deterministic
    r = _load_results()
    assert r["check_summary"]["n_failed"] == 0
    assert r["check_summary"]["n_passed"] == len(r["checks"])
    assert r["lane"] == LANE


def test_synthesis_and_manifest():
    r = _load_results()
    e2 = r["e2_reference_free_segmentation"]
    # reference-free segmentation exposes the two-phase structure on the
    # witness where reference-biased defect detection grows monotonically
    defects = e2["shift_ether"]["declared_phase_witness"][
        "defect_counts_vs_unshifted_ether"
    ]
    assert defects[-1] == 291 and defects[0] == 11
    assert e2["shift_ether"]["slices"]["420"]["charge_closure"]["sum_mod_p"] == 0
    # all checks in results passed
    assert all(c["passed"] for c in r["checks"])
    # manifest source hash for run_all matches committed file
    manifest = json.loads((BASE / "manifest.json").read_text())
    assert _sha256(BASE / "run_all.py") == manifest["source_sha256"][
        f"experiments/{LANE}/run_all.py"
    ]
