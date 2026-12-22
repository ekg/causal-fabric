"""Tests for Round-14 lane B2 (``reproduction``): bounded exact CA
self-reproduction with heritable variation criteria, constructions, obstructions,
negative controls, readout aliasing, cost accounting and provenance.
"""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round14_reproduction import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_reproduction"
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
ALLOWED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Conventions and exact primitives
# ---------------------------------------------------------------------------


def _naive_rule(rule: int, l: int, c: int, r: int) -> int:
    return (rule >> (4 * l + 2 * c + r)) & 1


def _naive_line(row, rule):
    n = len(row)
    out = []
    for i in range(n):
        l = row[i - 1] if i > 0 else 0
        c = row[i]
        r = row[i + 1] if i + 1 < n else 0
        out.append(_naive_rule(rule, l, c, r))
    return out


def _naive_ring(row, rule):
    n = len(row)
    out = []
    for i in range(n):
        l = row[(i - 1) % n]
        c = row[i]
        r = row[(i + 1) % n]
        out.append(_naive_rule(rule, l, c, r))
    return out


def test_conventions_and_exact_primitives():
    assert core.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)
    assert core.TEMPLATES == (
        "1",
        "11",
        "101",
        "111",
        "1001",
        "1011",
        "1101",
        "1111",
    )
    # Bit convention: cell i is bit i, cell 0 leftmost.
    assert core.word_to_int("100") == 1
    assert core.int_to_word(1, 3) == "100"
    assert core.rule_bit(90, 1, 0, 0) == 1
    assert core.rule_bit(90, 1, 1, 1) == 0
    assert core.rule_bit(0, 1, 1, 1) == 0
    assert core.rule_bit(255, 0, 0, 0) == 1
    # Bit-parallel line/ring steps equal independent tuple implementations.
    for rule in core.PANEL:
        for n in (1, 4, 5, 7):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                exp_ring = sum(b << i for i, b in enumerate(_naive_ring(row, rule)))
                assert core.ring_step(x, rule, n) == exp_ring
        for n in (3, 5):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                exp_line = sum(b << i for i, b in enumerate(_naive_line(row, rule)))
                assert core.line_step(x, rule, n) == exp_line
    # shift_s: output bit i = input bit (i-s) mod n; pattern moves right for s>0.
    assert core.int_to_word(core.rotate_int(core.word_to_int("001"), 1, 3), 3) == "100"
    assert core.int_to_word(core.rotate_int(core.word_to_int("100"), -1, 3), 3) == "001"
    # Canonical hashing helpers are deterministic.
    assert core.sha256_text("abc") == hashlib.sha256(b"abc").hexdigest()
    assert core.sha256_json({"b": 1, "a": 2}) == core.sha256_json({"a": 2, "b": 1})


def test_template_vocabulary_and_mutation_relation():
    assert len(core.TEMPLATES) == 8
    assert all(w[0] == "1" and w[-1] == "1" for w in core.TEMPLATES)
    assert [core.template_span(w) for w in core.TEMPLATES] == [1, 2, 3, 3, 4, 4, 4, 4]
    edges = core.allowed_mutation_edges()
    assert len(edges) == 24
    assert ("11", "111") in edges and ("11", "1") in edges
    assert ("101", "111") in edges
    assert ("1", "111") not in edges  # 2-cell change is not an allowed mutation
    assert core.single_cell_mutations("1") == ["11"]
    assert core.single_cell_mutations("11") == ["1", "111"]
    # Canonical support words trim leading/trailing zeros.
    assert core.canonical_support_word({3, 5}) == "101"
    assert core.canonical_support_word(set()) is None
    # Traits are exact readouts.
    assert core.trait_value("101", "word") == "101"
    assert core.trait_value("101", "span") == 3
    assert core.trait_value("101", "popcount") == 2


def test_occurrences_and_exact_decomposition():
    # '1111' contains 3 overlapping '11' substrings but 0 isolated copies.
    x = core.word_to_int("1111")
    assert len(core.overlapping_occurrences_line(x, 4, "11")) == 3
    assert core.isolated_occurrences_line(x, 4, "11") == []
    assert core.exact_decomposition_line(x, 4, "11") == (False, [])
    # Rule-90 t=2 row is exactly two isolated '11' copies.
    seed = core.template_from_anchor("11", 24)
    row = core.line_step(core.line_step(seed, 90, 48), 90, 48)
    ok, anchors = core.exact_decomposition_line(row, 48, "11")
    assert ok and [a - 24 for a in anchors] == [-2, 2]
    assert core.int_to_word(row, 48).strip("0") == "110011"
    # Exact decomposition rejects extra debris cells.
    debris = row | (1 << 30)
    assert core.exact_decomposition_line(debris, 48, "11")[0] is False
    # Ring decomposition: de Bruijn-style wrap copies on ring N=8.
    xr = core.word_to_int("1001")
    okr, anchors_r, _ = core.exact_decomposition_ring(xr, 8, "1")
    assert okr and sorted(anchors_r) == [0, 3]
    # all-ones has no isolated '1' occurrence on a ring either.
    assert core.isolated_occurrences_ring((1 << 8) - 1, 8, "1") == []
    assert core.exact_decomposition_ring(0, 8, "1")[0] is False


# ---------------------------------------------------------------------------
# ECA panel scans and obstructions
# ---------------------------------------------------------------------------


def test_eca_template_scan_counts_and_generations():
    res = _results()
    scan = res["eca_template_scan"]
    assert scan["totals"]["rules_scanned"] == 13
    assert scan["totals"]["templates_per_rule"] == 8
    assert scan["totals"]["line_runs"] == 104
    assert scan["totals"]["line_cell_steps"] == 104 * 14 * 48
    assert scan["totals"]["copy_competent_pairs"] == 29
    per_rule = scan["per_rule"]
    for rule in (90, 60, 102):
        assert per_rule[str(rule)]["copy_competent_count"] == 8
    for rule in (54, 22):
        assert per_rule[str(rule)]["copy_competent_templates"] == ["1", "111"]
    assert per_rule["30"]["copy_competent_templates"] == ["11"]
    for rule in (110, 184, 45, 0, 255, 170, 204):
        assert per_rule[str(rule)]["copy_competent_templates"] == []
    # All 104 pairs start from a single exact parent and stay inside window.
    for rule in core.PANEL:
        for w in core.TEMPLATES:
            rec = per_rule[str(rule)]["templates"][w]
            assert rec["single_parent_at_t0"] is True
            assert rec["light_cone_inside_window"] is True
            assert rec["gap_min"] == 1
    # Rule-90 exact record-maximum waves for 11 and 111.
    for w in ("11", "111"):
        rec = per_rule["90"]["templates"][w]
        assert [(e["t"], e["k"]) for e in rec["record_maxima"]] == [
            (2, 2),
            (6, 4),
            (14, 8),
        ]
        assert rec["record_maxima"][-1]["anchors_relative"] == [
            -14,
            -10,
            -6,
            -2,
            2,
            6,
            10,
            14,
        ]
        assert rec["max_copies"] == 8
        assert rec["generation_count"] == 3
        # Exact decomposition covers all ones (no debris).
        assert all(ev["row_popcount"] == ev["k"] * len(w) for ev in rec["exact_copy_events"])
    # Rule-90 t=14 trimmed row is 8 copies of 11 spaced by two zeros.
    assert res["eca_heritable_variation_witness"]["parent_rows_trimmed_t0_to_14"][
        14
    ] == "110011001100110011001100110011"
    # Rule-54 linear growth and Rule-22 wave pattern.
    a54 = per_rule["54"]["templates"]["1"]
    assert [(e["t"], e["k"]) for e in a54["record_maxima"]] == [
        (2, 2),
        (4, 3),
        (6, 4),
        (8, 5),
        (10, 6),
        (12, 7),
        (14, 8),
    ]
    a22 = per_rule["22"]["templates"]["1"]
    assert [(e["t"], e["k"]) for e in a22["record_maxima"]] == [
        (2, 2),
        (6, 4),
        (14, 8),
    ]
    # Rule 30 '11' has a single exact duplication wave at t=2.
    a30 = per_rule["30"]["templates"]["11"]
    assert [(e["t"], e["k"]) for e in a30["record_maxima"]] == [(2, 2)]
    # Viability-definition separation: Rule-90 '11' does not persist as isolated
    # copy at t=1, while '1' does.
    assert per_rule["90"]["templates"]["11"]["persists_isolated_p1"] is False
    assert per_rule["90"]["templates"]["1"]["persists_isolated_p1"] is True


def test_mutation_edge_scan():
    res = _results()
    ms = res["eca_mutation_scan"]
    assert ms["declared_edge_count"] == 24
    assert ms["totals"]["mutation_edge_evaluations"] == 312
    assert ms["totals"]["rules_scanned"] == 13
    assert ms["totals"]["reproduce_hv_edges"] == 50
    per = ms["per_rule"]
    assert per["90"]["both_copy_edge_count"] == 24
    assert per["90"]["heritable_edge_count"] == 24
    assert per["60"]["heritable_edge_count"] == 13
    assert per["102"]["heritable_edge_count"] == 13
    for rule in (110, 54, 30, 45, 22, 0, 255, 184, 170, 204):
        assert per[str(rule)]["heritable_edge_count"] == 0
    # A heritable edge must be both-copy-competent and have >= 2 variant waves.
    for rule in (90, 60, 102):
        for name, detail in per[str(rule)]["detail"].items():
            if detail["reproduce_hv"]:
                assert detail["parent_copy_competent"]
                assert detail["variant_copy_competent"]
                assert detail["variant_waves"] >= 2
                assert detail["variation_inherited"] is True
    # Non-copyable rules have no both-copy edges at all.
    for rule in (0, 255, 30, 45, 22, 54, 110, 184, 170, 204):
        assert per[str(rule)]["both_copy_edge_count"] == 0


def test_all256_single_cell_scan_and_prior_crosscheck():
    res = _results()
    all256 = res["eca_all256_single_cell_scan"]
    assert all256["rules_scanned"] == 256
    assert all256["one_step_count"] == 16
    assert all256["one_step_duplicating_rules"] == [
        18,
        26,
        50,
        58,
        82,
        90,
        114,
        122,
        146,
        154,
        178,
        186,
        210,
        218,
        242,
        250,
    ]
    assert 90 in all256["one_step_duplicating_rules"]
    assert all256["ever_exact_duplication_count"] == 56
    assert all256["multi_wave_count"] == 46
    assert 30 not in all256["ever_exact_duplication_rules"]
    assert 22 in all256["ever_exact_duplication_rules"]
    assert 54 in all256["ever_exact_duplication_rules"]
    assert all256["totals"]["line_cell_steps"] == 256 * 15 * 32
    prior = res["prior_provenance"]["round13_closure_theory"]
    assert prior["matches_lane_one_step_scan"] is True
    assert prior["one_step_count"] == 16


def test_conservation_obstructions_and_vacuity():
    res = _results()
    cons = res["eca_conservation"]
    for rule in ("170", "204", "184"):
        rec = cons[rule]
        assert rec["conserves_ones"] is True
        assert rec["states_checked"] == 2046
        assert rec["violations"] == 0
        assert rec["ring_n_max"] == 10
    assert cons["184"]["local_identity_184"] is True
    assert cons["170"]["local_identity_170"] is True
    assert cons["204"]["local_identity_204"] is True
    # Exact obstruction: conserved positive mass forbids >=2 copies of any
    # nonempty template (m>=1 ones) from a single copy, consistent with the
    # scan having no copy-competent templates for 170/184/204.
    for rule in (170, 184, 204):
        assert (
            res["eca_template_scan"]["per_rule"][str(rule)][
                "copy_competent_count"
            ]
            == 0
        )
    vac = res["eca_negative_controls"]["vacuity_controls"]
    assert vac["rule0"]["absorbed_by_t1"] is True
    assert vac["rule0"]["constant_word_t1"] == "0" * 16
    assert vac["rule0"]["vacuous_no_copy"] is True
    assert vac["rule255"]["absorbed_by_t1"] is True
    assert vac["rule255"]["constant_word_t1"] == "1" * 16
    assert vac["rule255"]["vacuous_no_copy"] is True
    assert vac["rule30"]["copy_competent_templates"] == ["11"]
    assert vac["rule90"]["no_mutation_COPY_ONLY"] is True
    assert vac["rule90"]["no_mutation_REPRODUCE_HV"] is False


def test_ring_scan_cap_sensitivity():
    res = _results()
    rs = res["eca_ring_scan"]
    assert rs["ring_n"] == 16
    assert rs["horizon"] == 14
    assert rs["totals"]["ring_runs"] == 13 * 8 * 16
    assert rs["totals"]["ring_cell_steps"] == 1664 * 14 * 16
    assert rs["totals"]["ring_copy_competent_pairs"] == 31
    for r in core.PANEL:
        for w in core.TEMPLATES:
            assert rs["per_rule"][str(r)]["templates"][w]["translation_invariant"]
    # Rule 90 and Rule 22 finish as all-zero rows on ring N=16 at t=8.
    assert 8 in rs["per_rule"]["90"]["templates"]["1"]["zero_row_times"]
    assert 8 in rs["per_rule"]["22"]["templates"]["1"]["zero_row_times"]
    # Rule 30 '1111' is a ring-only artifact: copy-competent on ring, not line.
    assert rs["per_rule"]["30"]["templates"]["1111"]["ring_copy_competent"] is True
    assert (
        res["eca_template_scan"]["per_rule"]["30"]["templates"]["1111"][
            "copy_competent"
        ]
        is False
    )
    assert rs["per_rule"]["110"]["ring_copy_competent_count"] == 0
    assert rs["per_rule"]["184"]["ring_copy_competent_count"] == 0
    assert rs["per_rule"]["0"]["ring_copy_competent_count"] == 0
    assert rs["per_rule"]["255"]["ring_copy_competent_count"] == 0


# ---------------------------------------------------------------------------
# Reproduction-with-heritable-variation criteria and constructions
# ---------------------------------------------------------------------------


def test_eca_heritable_variation_witness():
    res = _results()
    hv = res["eca_heritable_variation_witness"]
    crit = hv["criteria"]
    assert crit["SINGLE_PARENT"] is True
    assert crit["COPY"] is True
    assert crit["OFFSPRING_VIABLE"] is True
    assert crit["VARIATION_INTRODUCED"] is True
    assert crit["VARIATION_INHERITED"] is True
    assert crit["REPRODUCE_HV"] is True
    assert crit["COPY_ONLY"] is False
    assert crit["generation_count"] == 3
    assert crit["offspring_copies_checked"] == 14
    assert crit["classification"] == "reproduce_with_heritable_variation_copying_class"
    assert hv["parent_template"] == "11"
    assert hv["variant_template"] == "111"
    assert hv["parent_max_copies"] == 8 and hv["variant_max_copies"] == 8
    assert hv["no_mutation_control"]["COPY_ONLY"] is True
    assert hv["no_mutation_control"]["REPRODUCE_HV"] is False
    # trait aliasing: span readout misses 101->111; word/popcount detect it.
    assert hv["reference_to_standard_readout"]["trait_word"]["REPRODUCE_HV"] is True
    assert (
        hv["reference_to_standard_readout"]["trait_span"]["REPRODUCE_HV"] is False
    )
    assert (
        hv["reference_to_standard_readout"]["trait_span"]["trait_parent"]
        == hv["reference_to_standard_readout"]["trait_span"]["trait_variant"]
        == 3
    )
    # direct recomputation matches
    ev = core.evaluate_eca_reproduction(90, "11", "111")
    assert ev["REPRODUCE_HV"] is True
    assert ev["generation_count"] == 3
    assert ev["variant_analysis"]["record_maxima"] == hv["variant_generations"]
    assert ev["parent_analysis"]["hashes"]["rows_sha256"] == hv["parent_trajectory_sha256"]


def test_eca_negative_controls_and_readout_aliasing():
    res = _results()
    nc = res["eca_negative_controls"]
    assert nc["pure_duplication_no_variation_rule90"]["COPY_ONLY"] is True
    assert nc["pure_duplication_no_variation_rule90"]["REPRODUCE_HV"] is False
    assert nc["pure_duplication_no_variation_rule30"]["COPY_ONLY"] is True
    assert nc["nonviable_offspring_rule54_1_to_11"]["REPRODUCE_HV"] is False
    assert nc["nonviable_offspring_rule54_1_to_11"]["OFFSPRING_VIABLE"] is False
    assert nc["nonviable_offspring_rule30_11_to_1"]["REPRODUCE_HV"] is False
    assert nc["non_allowed_multi_cell_change_rule54_1_to_111"]["mutation_allowed"] is False
    assert nc["non_allowed_multi_cell_change_rule54_1_to_111"]["REPRODUCE_HV"] is False
    tt = nc["type_transduction_rule54_11_to_1"]
    assert tt["parent_type_copy_competent"] is False
    assert tt["t1_exact_offspring_copies"] == 2
    assert tt["t1_exact_offspring_template"] == "1"
    assert tt["variation_inherited"] is False
    assert tt["trimmed_rows_t0_to_t4"][:2] == ["11", "1001"]

    ra = res["readout_aliasing"]
    assert ra["rule255_coarse_vs_isolated"]["coarse_readout_counts_copies"] is True
    assert ra["rule255_coarse_vs_isolated"]["isolated_occurrences_of_1"] == 0
    assert ra["rule255_coarse_vs_isolated"]["exact_decomposition_of_1"] == [False, []]
    assert ra["rule90_overlapping_vs_isolated"]["t1_overlapping_occurrences"] == 3
    assert ra["rule90_overlapping_vs_isolated"]["t1_isolated_occurrences"] == 0
    assert ra["rule90_observation_window"]["full_window_t1_copies"] == 2
    assert ra["rule90_observation_window"]["truncated_t1_copies"] == 1
    cap = ra["ring_size_cap_sensitivity"]
    assert cap["line_copy_counts_t1_to_14"][7] == 2
    assert cap["ring16_copy_counts_t1_to_14"][7] == 0
    assert cap["ring16_zero_times"] == [8, 9, 10, 11, 12, 13, 14]
    alias = ra["eca_mutation_readout_aliasing"]
    assert alias["span"]["VARIATION_INTRODUCED"] is False
    assert alias["word"]["REPRODUCE_HV"] is True
    assert alias["popcount"]["REPRODUCE_HV"] is True
    inst = ra["eca_in_situ_mutation"]
    assert inst["t2_exact_decomposition_parent_type"] is True
    assert inst["mutated_decomposes_as_parent_type_t0"] is False
    assert inst["mutated_decomposes_as_parent_type_t2"] is False
    comm = ra["translation_commutation"]
    assert comm["translation_commutes"] is True
    assert comm["checks"] == 900 and comm["failures"] == 0


def test_declared_self_construction_construct():
    res = _results()
    c = res["construct"]
    assert c["construct"].startswith("declared 11-state")
    assert c["caps"] == {
        "n": 24,
        "horizon": 20,
        "mat_pairs": [6, 11, 16],
        "states": 11,
        "radius": 1,
    }
    b0 = c["base_program_0"]
    assert b0["COPY"] is True
    assert b0["MULTIPLE_VIABLE_COPIES"] is True
    assert b0["SELF_CONSTRUCTION_CLASS"] is True
    assert b0["OFFSPRING_VIABLE"] is True
    assert b0["VARIATION_INTRODUCED"] is False
    assert b0["VARIATION_INHERITED"] is False
    assert b0["REPRODUCE_HV"] is False
    assert b0["COPY_ONLY"] is True
    assert b0["generation_count"] == 3
    run0 = c["base_program_0_run"]
    assert run0["birth_times"] == [7, 13, 19]
    assert run0["birth_anchors"] == [6, 11, 16]
    assert run0["birth_programs"] == [0, 0, 0]
    assert run0["birth_shells"] == ["B_fresh", "B_fresh", "B_fresh"]
    assert run0["material_count_initial"] == 6
    assert run0["material_count_final"] == 0
    assert run0["material_consumed"] == 6
    assert run0["materials_per_offspring"] == 2
    assert run0["max_concurrent_fresh_objects"] == 3
    assert len(run0["rows_word"]) == 21
    prov = run0["provenance"]
    assert prov["projection_matches_base"] is True
    assert prov["offspring_cells_descend_from_material"] is True
    assert prov["offspring_core_tags"] == [1, 1, 1]
    assert prov["offspring_shell_tags"] == [1, 1, 1]
    assert prov["parent_residue_tags_final"] == [0, 0]
    hv = c["heritable_variation_program_1"]
    assert hv["COPY"] is True
    assert hv["MULTIPLE_VIABLE_COPIES"] is True
    assert hv["SELF_CONSTRUCTION_CLASS"] is True
    assert hv["OFFSPRING_VIABLE"] is True
    assert hv["VARIATION_INTRODUCED"] is True
    assert hv["VARIATION_INHERITED"] is True
    assert hv["REPRODUCE_HV"] is True
    assert hv["COPY_ONLY"] is False
    assert hv["generation_count"] == 3
    assert hv["trait_parent"] == 1
    assert hv["trait_offspring"] == [1, 1, 1]
    assert hv["classification"] == (
        "reproduce_with_heritable_variation_self_construction_class"
    )
    run1 = c["heritable_variation_run"]
    assert run1["birth_times"] == [7, 13, 19]
    assert run1["birth_anchors"] == [6, 11, 16]
    assert run1["birth_programs"] == [1, 1, 1]
    assert c["mutation"]["single_cell"] is True
    assert c["mutation"]["positions"] == [0]
    neg = c["negative_controls"]
    io = neg["inherit_off_program_1"]
    assert io["COPY"] is True
    assert io["VARIATION_INTRODUCED"] is True
    assert io["VARIATION_INHERITED"] is False
    assert io["REPRODUCE_HV"] is False
    assert neg["inherit_off_run_births"][0]["program"] == 0
    st = neg["sterile_child_program_1"]
    assert st["OFFSPRING_VIABLE"] is False
    assert st["REPRODUCE_HV"] is False
    assert st["MULTIPLE_VIABLE_COPIES"] is False
    assert neg["sterile_child_run_births"][0]["shell_state"] == "B0_spent"
    assert neg["no_material"]["birth_count"] == 0
    assert neg["no_material"]["max_concurrent_fresh_objects"] == 1
    assert neg["single_material"]["birth_count"] == 0
    assert neg["single_material"]["max_concurrent_fresh_objects"] == 1
    # Direct recomputation determinism.
    w1 = core.construct_witness(1)
    assert w1["rows_sha256"] == run1["rows_sha256"]
    assert core.construct_mutation_single_cell_check()["single_cell"] is True


def test_cost_accounting_and_caps():
    res = _results()
    cost = res["cost_accounting"]
    assert cost["construct_witness_runs"] == 6
    assert cost["construct_steps"] == 120
    assert cost["construct_cell_steps"] == 6 * 20 * 24
    assert cost["construct_material_monomers_consumed"] == 20
    assert cost["construct_provenance_colored_runs"] == 6
    assert cost["construct_colored_provenance_cell_steps"] == 6 * 20 * 24
    assert cost["conservation_ring_states_checked"] == 3 * 2046
    assert cost["eca_template_scan"]["line_cell_steps"] == 104 * 14 * 48
    assert cost["eca_mutation_scan"]["line_cell_steps"] == 104 * 14 * 48
    assert cost["eca_mutation_scan"]["mutation_edge_evaluations"] == 312
    assert cost["eca_ring_scan"]["ring_cell_steps"] == 1664 * 14 * 16
    assert cost["all256_single_cell_scan"]["line_cell_steps"] == 256 * 15 * 32
    assert cost["offspring_copy_checks"]["eca_central_witnesses"] == 28
    assert cost["offspring_copy_checks"]["construct_births"] == 10
    assert cost["template_occurrence_scans"]["line_isolated_and_exact_scans"] == (
        104 * 15 * 48 * 2
    )
    caps = res["caps"]
    assert caps["line_n"] == 48 and caps["line_horizon"] == 14
    assert caps["ring_n"] == 16 and caps["ring_horizon"] == 14
    assert caps["construct_n"] == 24 and caps["construct_horizon"] == 20
    assert caps["mutation_max_span"] == 4
    assert caps["gap_min"] == 1
    # Cost coordinates are separate, not a scalar ranking.
    for forbidden in ("complexity", "rank_order", "score"):
        assert forbidden not in cost


# ---------------------------------------------------------------------------
# Provenance, manifest, claims, determinism and scope
# ---------------------------------------------------------------------------


def test_stage_a_and_prior_provenance_hashes():
    res = _results()
    sa = res["stage_a_provenance"]
    assert set(sa["stage_a_files"]) == {
        "round14_org_formalism",
        "round14_org_discovery",
        "round14_panel_org",
        "round14_bench",
        "round14_competitive_org",
    }
    for lane, rec in sa["stage_a_files"].items():
        path = ROOT / rec["path"]
        assert path.exists()
        assert rec["bytes"] == path.stat().st_size
        assert rec["sha256"] == _sha256(path)
        assert len(rec["sha256"]) == 64
    cons = sa["consistency"]
    assert cons["panel_org_panel_matches_lane_panel"] is True
    assert cons["bench_required_panel_subset_of_lane_panel"] is True
    assert cons["formalism_reproduce_requires_heredity"] is True
    assert cons["competitive_org_self_produced_heritable_variation_found"] is False
    assert cons["competitive_org_two_copy_organization_found"] is False
    assert cons["panel_org_vacuous_rules"] == [0, 255]
    assert cons["panel_org_organizationally_self_maintaining_candidate_rules"] == []
    prior = res["prior_provenance"]
    for name, rec in prior["prior_files"].items():
        path = ROOT / rec["path"]
        assert rec["sha256"] == _sha256(path)
        assert rec["bytes"] == path.stat().st_size
    assert prior["round13_closure_theory"]["matches_lane_one_step_scan"] is True


def test_manifest_claims_and_schema():
    res = _results()
    manifest = _manifest()
    data_path = LANE / "data/results.json"
    assert manifest["lane"] == "round14_reproduction"
    assert manifest["owner"] == "round14-reproduction"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_reproduction.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round14_reproduction.py"
    )
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(data_path)
    assert manifest["results_bytes"] == data_path.stat().st_size
    assert manifest["missing_source_files"] == []
    expected_sources = {
        "experiments/round14_reproduction/__init__.py",
        "experiments/round14_reproduction/core.py",
        "experiments/round14_reproduction/run_all.py",
        "experiments/round14_reproduction/notes.md",
        "experiments/round14_reproduction/claims.tsv",
        "tests/test_round14_reproduction.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, sha in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == sha, rel
    assert manifest["parameters"] == res["caps"]
    assert manifest["counts"] == res["counts"]
    assert res["round"] == 14
    assert res["lane"] == "round14_reproduction"
    assert res["owner"] == "round14-reproduction"
    assert res["evidence_type"].startswith("exact integer/Boolean")
    assert res["checks"]["all_passed"] is True
    assert res["checks"]["failed"] == 0
    assert res["checks"]["total"] >= 80
    assert set(res["status_labels"]) == ALLOWED_STATUSES
    # claims.tsv: exact 9-column header, 10..15 rows, unique unprefixed ids,
    # owner/round, allowed statuses, required columns non-empty.
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == CLAIMS_HEADER
    data_rows = rows[1:]
    assert 10 <= len(data_rows) <= 15
    ids = [r[0] for r in data_rows]
    assert len(ids) == len(set(ids))
    assert all(r[0] and not r[0].startswith(("B2-", "R14-", "round14-")) for r in data_rows)
    for row in data_rows:
        assert len(row) == 9, row
        assert all(cell.strip() for cell in row), row
        assert row[2] in ALLOWED_STATUSES, row[2]
        assert row[7] == "round14-reproduction", row[7]
        assert row[8] == "14", row[8]


def test_deterministic_rerun_and_notes_requirements():
    res = _results()
    # Re-running the builder must reproduce the exact same canonical results.
    rebuilt = run_all.build_results()
    assert core.sha256_json(rebuilt) == core.sha256_json(res)
    manifest = _manifest()
    assert manifest["results_sha256"] == _sha256(LANE / "data/results.json")
    notes = (LANE / "notes.md").read_text(encoding="utf-8")
    for needle in (
        "canonical conventions",
        "operational criteria",
        "Rule 90",
        "Rule 54",
        "Rule 30",
        "conservation",
        "self-construction",
        "negative control",
        "aliasing",
        "cost",
        "caps",
        "limitations",
        "bounded",
    ):
        assert needle.lower() in notes.lower(), needle
    # No overclaim language: explicit operational disclaimer present and no
    # positive actual-life / biological-agency / completed-theory assertion.
    lower = (notes + json.dumps(_results())).lower()
    assert ("no biological-agency" in lower) or ("not an actual-life" in lower)
    for banned in (
        "is alive",
        "actually alive",
        "is a biological organism",
        "proves the origin of life",
        "completed theory of life",
    ):
        assert banned not in lower, banned


def test_readout_and_cap_sensitivity_arithmetic():
    # Independent exact arithmetic checks of key witness values.
    assert core.line_step(core.word_to_int("000010000"), 90, 9) == core.word_to_int(
        "000101000"
    )
    assert core.line_step(core.word_to_int("000010000"), 0, 9) == 0
    assert core.line_step(core.word_to_int("000010000"), 255, 9) == (1 << 9) - 1
    # Rule 184 count conservation algebraically on a sample cyclic word.
    x = core.word_to_int("1101001")
    y = core.ring_step(x, 184, 7)
    assert bin(x).count("1") == bin(y).count("1") == 4
    # Rule 90 doubling on the line for template '11' at t=2,6,14 (exact).
    seed = core.template_from_anchor("11", 24)
    rows, _ = core.evolve_line(90, seed, 48, 14)
    for t, k in ((2, 2), (6, 4), (14, 8)):
        ok, anchors = core.exact_decomposition_line(rows[t], 48, "11")
        assert ok and len(anchors) == k
        assert bin(rows[t]).count("1") == 2 * k
    # Rule 90 on ring N=16 at t=8 is all-zero (wrap cancellation).
    xr = 1
    for _ in range(8):
        xr = core.ring_step(xr, 90, 16)
    assert xr == 0
    # Construct material conversion: 6 MAT cells -> 3 births (2 each).
    w0 = core.construct_witness(0)
    assert w0["material_consumed"] == 2 * w0["birth_count"] == 6
    assert w0["max_concurrent_fresh_objects"] == 3
