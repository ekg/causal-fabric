"""Tests for Round-14 lane A4 (`bench`): deterministic exact organizational-closure benchmark."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round14_bench import closure, constructs, core, eca

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_bench"

ALL_RULES = (110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204)
CENSUS_COUNTS = {
    "0": 1, "8": 1, "22": 7, "30": 5, "45": 5, "54": 6, "90": 14,
    "110": 5, "170": 2538, "184": 353, "204": 2538, "255": 1,
}
MOLECULE_COUNTS = {
    "0": 0, "8": 0, "22": 0, "30": 0, "45": 0, "54": 5, "90": 0,
    "110": 4, "170": 24, "184": 24, "204": 24, "255": 0,
}
INTERFACE_COUNTS = {
    "0": 0, "8": 0, "22": 0, "30": 0, "45": 0, "54": 2, "90": 0,
    "110": 3, "170": 7, "184": 7, "204": 7, "255": 0,
}


@lru_cache(maxsize=None)
def _results():
    return core.collect()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_conventions_and_primitives():
    assert eca.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255)
    assert eca.CONTROLS == (8, 170, 204)
    assert eca.ALL_RULES == ALL_RULES
    table110 = [
        eca.rule_output(110, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)
    ]
    assert table110 == [0, 1, 1, 1, 0, 1, 1, 0]
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert eca.rule_output(90, l, c, h) == (l ^ h)
                assert eca.rule_output(0, l, c, h) == 0
                assert eca.rule_output(255, l, c, h) == 1
    # shift_s moves right by s.
    assert eca.int_to_word(eca.shift_int(eca.word_to_int("001"), 1, 3), 3) == "100"
    assert eca.int_to_word(eca.shift_int(eca.word_to_int("100"), -1, 3), 3) == "001"
    # Bitwise ring and line updates match independent tuple implementations.
    for rule in ALL_RULES:
        for n in (1, 4, 5, 7):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                assert eca.ring_step_int(x, rule, n) == exp_int
        for w in (3, 5):
            for x in range(1 << w):
                row = [(x >> i) & 1 for i in range(w)]
                for lb, rb in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    expected = core._tuple_line_step(row, rule, lb, rb)
                    exp_int = sum(b << i for i, b in enumerate(expected))
                    assert eca.line_step_int(x, rule, w, lb, rb) == exp_int
    # Comoving map fixes every selected pure-shift background word.
    res = _results()
    for rkey, sel in res["background_selection"].items():
        bg = sel["selected"]
        n = bg["p"] * 8
        wring = eca.periodic_word_int(bg["word"], n)
        assert eca.comoving_step_int(wring, int(rkey), bg["s"], n) == wring
    # Temporal period L = p / gcd(p,s), including L=1 for s=0.
    cen204 = eca.pure_shift_census(204, 4)
    cand = next(c for c in cen204["candidates"] if c["p"] == 4)
    assert cand["s"] == 0 and cand["temporal_period"] == 1
    # Small census on Rule 0 and Rule 110 p<=4.
    c0 = eca.pure_shift_census(0, 4)
    assert c0["candidate_count"] == 1 and c0["candidates"][0]["word"] == "0"
    c110 = eca.pure_shift_census(110, 4)
    words110 = [c["word"] for c in c110["candidates"]]
    assert words110 == ["0", "0111"]
    assert next(c for c in c110["candidates"] if c["word"] == "0111")[
        "temporal_period"
    ] == 2
    # Canonical cyclic-rotation check: crossing a cycle boundary adds e.
    hist = [
        eca.shift_int(13, 362, 700),
        eca.shift_int(19, 351, 700),
        eca.shift_int(87, 340, 700),
        eca.shift_int(13, 334, 700),
        eca.shift_int(19, 323, 700),
        eca.shift_int(87, 312, 700),
    ]
    bg = {"word": constructs.ETHER_WORD, "p": 14, "s": 10,
          "background_id": "r110_p14_00010011011111_s10"}
    spec = closure.canonical_molecule(110, bg, hist, 0, 3, -28, 700)
    assert spec["phase_masks"] == [19, 87, 13]
    assert spec["phase_offsets"] == [0, -11, -17]
    assert spec["anchor_residue"] == 1
    # A time-origin rotation of the same cycle produces the same canonical id.
    spec_rot = closure.canonical_molecule(110, bg, hist, 1, 3, -28, 700)
    assert spec_rot["id"] == spec["id"]
    assert spec_rot["phase_masks"] == spec["phase_masks"]


def test_census_and_selection():
    res = _results()
    for rule in ALL_RULES:
        row = res["background_census"][str(rule)]
        assert row["candidate_count"] == CENSUS_COUNTS[str(rule)]
        assert row["phase_failures"] == 0
        assert row["phase_checks"] > 0
    assert res["counts"]["census_candidates_total"] == 5474
    assert res["counts"]["census_words_tested_total"] == 389712
    assert res["counts"]["census_phase_checks_total"] == 69513
    assert res["counts"]["census_phase_failures_total"] == 0
    expected = {
        "110": ["00010011011111", 14, 10, 7],
        "54": ["00010111", 8, 5, 8],
        "184": ["00000001", 8, 1, 8],
        "30": ["00111", 5, 3, 5],
        "45": ["00010111", 8, 6, 4],
        "22": ["0001011", 7, 4, 7],
        "90": ["0010111", 7, 2, 7],
        "0": ["0", 1, 0, 1],
        "255": ["1", 1, 0, 1],
        "8": ["0", 1, 0, 1],
        "170": ["00000001", 8, 7, 8],
        "204": ["00000001", 8, 0, 1],
    }
    for rkey, want in expected.items():
        sel = res["background_selection"][rkey]["selected"]
        got = [sel["word"], sel["p"], sel["s"], sel["temporal_period"]]
        assert got == want, rkey
        assert sel["background_id"] == f"r{rkey}_p{sel['p']}_{sel['word']}_s{sel['s']}"
    # Required 9-rule panel candidate total matches Round-13 bench (397).
    assert sum(CENSUS_COUNTS[str(r)] for r in eca.PANEL) == 397
    assert res["external_data_comparison"]["failures"] == 0


def test_discovery_and_interfaces():
    res = _results()
    for rkey in res["panel_results"]:
        rec = res["panel_results"][rkey]
        assert rec["molecule_count"] == MOLECULE_COUNTS[rkey]
        assert rec["interface_count"] == INTERFACE_COUNTS[rkey]
    assert res["counts"]["molecule_species_total"] == 81
    assert res["counts"]["interface_species_total"] == 26
    assert res["counts"]["discovery_seeds_tested_total"] == 3441
    assert res["counts"]["discovery_accepted_trajectories_total"] == 284
    assert res["counts"]["discovery_seed_aliases_total"] == 200
    # Rule-110 recovered molecule kinematics.
    specs110 = res["panel_results"]["110"]["molecule_species"]
    shapes110 = {(sp["q"], sp["d_lab"], int(sp["max_span"])) for sp in specs110}
    assert shapes110 == {(3, 2, 7), (3, 2, 12), (7, 0, 14)}
    glider = next(sp for sp in specs110 if (sp["q"], sp["d_lab"], sp["max_span"]) == (3, 2, 7))
    assert glider["ether_velocity"] == "-28/3"
    assert glider["phase_spans"] == [5, 7, 4]
    # Rule-184 natural unique count at cap 200.
    cap200 = next(
        row for row in res["cap_sensitivity"]["rule184_species_cap_sweep"]
        if row["max_discovered_species"] == 200
    )
    assert cap200["species_count"] == 98 and cap200["discovery_truncated"] is False
    # Rule-110 sharp-interface kinematics and charges.
    ints110 = res["panel_results"]["110"]["interface_species"]
    assert {(sp["charge"], sp["q"], sp["d_lab"]) for sp in ints110} == {
        (8, 4, -2), (6, 3, 2), (12, 3, 2)
    }
    left = next(sp for sp in ints110 if sp["charge"] == 8)
    right = next(sp for sp in ints110 if sp["charge"] == 6)
    assert left["lab_velocity"] == "-1/2" and right["lab_velocity"] == "2/3"
    assert all(sp["residue_compatible"] for sp in ints110)
    # Every interface species over every rule satisfies d_lab = s*q (mod p).
    total_interfaces = 0
    for rkey, rec in res["panel_results"].items():
        bg = rec["background"]
        for sp in rec["interface_species"]:
            total_interfaces += 1
            assert (int(sp["d_lab"]) - int(bg["s"]) * int(sp["q"])) % int(bg["p"]) == 0
    assert total_interfaces == 26
    # Seed-level tallies are additive.
    assert (
        res["failure_and_aliasing"]["seed_aliasing_totals"]["accepted_trajectories"]
        + res["failure_and_aliasing"]["seed_aliasing_totals"]["rejected_nonrigid"]
        + res["failure_and_aliasing"]["seed_aliasing_totals"]["rejected_span"]
        == 3441
    )
    # Discovery truncation flags.
    assert sorted(
        int(r["rule"])
        for r in res["failure_and_aliasing"]["seed_aliasing"]
        if r["discovery_truncated"]
    ) == [170, 184, 204]


def test_reaction_probes_closure_and_core():
    res = _results()
    assert res["counts"]["reaction_probes_total"] == 925
    assert res["counts"]["reaction_status_totals"] == {
        "free": 923,
        "annihilation": 0,
        "emergent_known": 1,
        "emergent_new": 0,
        "foreign": 0,
        "unresolved": 1,
    }
    rec110 = res["panel_results"]["110"]
    assert rec110["reaction"]["probes"] == 10
    assert rec110["reaction"]["status_counts"] == {
        "free": 8,
        "annihilation": 0,
        "emergent_known": 1,
        "emergent_new": 0,
        "foreign": 0,
        "unresolved": 1,
    }
    nonfree = [e for e in rec110["reaction"]["results"] if e["status"] != "free"]
    assert len(nonfree) == 2
    unresolved = next(e for e in nonfree if e["status"] == "unresolved")
    assert unresolved["pair"] == ["R110-M-19e9ec164110", "R110-M-465dd2afcae4"]
    assert unresolved["first_interaction_time"] == 19
    assert unresolved["final_defect_count"] == 15
    assert unresolved["final_span"] == 20
    assert unresolved["final_component_count"] == 1
    emergent = next(e for e in nonfree if e["status"] == "emergent_known")
    assert emergent["products"] == {
        "R110-M-7cbe62fc58d3": 1,
        "R110-M-465dd2afcae4": 1,
    }
    # Unresolved witness is preserved in failure_and_aliasing.
    assert res["failure_and_aliasing"]["unresolved_probe_total"] == 1
    w = res["failure_and_aliasing"]["unresolved_probe_witnesses"][0]
    assert w["rule"] == 110 and w["status"] == "unresolved"
    # Algebraic closure over the molecule reaction relation.
    assert res["counts"]["closure_rounds_total"] == 5
    assert res["counts"]["closure_new_species_total"] == 0
    for rkey, rec in res["panel_results"].items():
        alg = rec["algebraic_closure"]
        assert alg["fixed_point_reached"] is True
        assert alg["new_per_round"] == []
        if rec["molecule_count"] > 0:
            assert alg["rounds_run"] == 1
            assert alg["history_sizes"] == [rec["molecule_count"]]
        else:
            assert alg["rounds_run"] == 0
        # No non-empty self-sustaining molecule core within caps.
        assert rec["core"]["core_size"] == 0
        assert rec["core"]["fixed_point_product_closed"] is True
        assert rec["core"]["product_leaks"] == 0
    assert res["panel_results"]["110"]["core"]["history_sizes"] == [4, 2, 0]
    assert res["panel_results"]["110"]["core"]["pruning_rounds"] == 2


def test_abstract_constructs_and_interface_charge_closure():
    res = _results()
    ab = res["abstract_constructs"]
    g = ab["ground_table"]
    assert g["closure"] == ["a", "b", "c"]
    assert g["closure_size"] == 3 and g["strict_growth_rounds"] == 1
    assert g["fixed_point_reached"] is True and g["generating_grammar_size"] == 5
    u = ab["unary_concatenation"]
    assert u["history_sizes"] == [1, 2, 4, 8, 16, 32, 64]
    assert u["strict_growth_rounds"] == 6 and u["fixed_point_reached"] is False
    assert u["generating_grammar_size"] == 2
    capv = u["width_cap_variant"]
    assert capv["closure_size"] == 2 and capv["fixed_point_reached"] is True
    assert capv["width_truncated"] is True
    assert capv["next_untruncated_products"] == [3, 4]
    assert capv["truncated_fixed_point_not_global"] is True
    c4 = ab["chain_grammar_n4"]
    c8 = ab["chain_grammar_n8"]
    assert c4["strict_growth_rounds"] == 3 and c4["tightness_rounds_expected"] == 3
    assert c8["strict_growth_rounds"] == 7 and c8["tightness_rounds_expected"] == 7
    assert c4["fixed_point_reached"] and c8["fixed_point_reached"]
    core_ab = ab["core_pruning_abstract"]["core"]
    assert core_ab["core_species"] == ["p", "q"] and core_ab["core_size"] == 2
    assert core_ab["history_sizes"] == [4, 3, 2]
    assert core_ab["changed_rounds"] == 2 and core_ab["sweeps_run"] == 3
    assert core_ab["internal_rules"] == 2 and core_ab["product_leaks"] == 0
    # Interface charge closures.
    cc110 = res["panel_results"]["110"]["interface_charge_closure"]
    assert cc110["base_charges"] == [6, 8, 12]
    assert cc110["closure"] == [0, 2, 4, 6, 8, 10, 12]
    assert cc110["closure_size"] == 7
    assert cc110["strict_growth_rounds"] == 1 and cc110["new_per_round"] == [4]
    assert cc110["subgroup_size_formula"] == 7
    assert cc110["subgroup_formula_verified"] is True
    for rkey in ("54", "170", "184", "204"):
        cc = res["panel_results"][rkey]["interface_charge_closure"]
        assert cc["closure_size"] == 8 and cc["subgroup_formula_verified"] is True
    for rkey in ("0", "8", "22", "30", "45", "90", "255"):
        cc = res["panel_results"][rkey]["interface_charge_closure"]
        assert cc["closure_size"] == 0 and cc["base_charges"] == []


def test_realization_and_separation():
    res = _results()
    assert res["counts"]["realization_attempts_total"] == 3633
    assert res["counts"]["realization_verified_species_total"] == 107
    assert res["counts"]["realization_failed_attempts_total"] == 3299
    rs = res["realization_search"]
    assert rs["ground_table_totals"] == {"attempts": 36516, "verified": 0}
    assert rs["chain4_totals"]["start_species_examined"] == 81
    assert rs["chain4_totals"]["attempts"] == 0
    assert rs["chain4_totals"]["verified"] == 0
    for rkey in ("170", "184", "204"):
        assert rs["per_rule"][rkey]["ground_table"]["attempts"] == 12144
        assert rs["per_rule"][rkey]["ground_table"]["verified_count"] == 0
        assert rs["per_rule"][rkey]["self_reaction_edges"] == 0
    obs = rs["abstract_unary_concatenation"]
    assert obs["status"] == "obstructed_by_width_cap"
    assert obs["width_cap"] == 24 and obs["first_round_exceeding_cap"] == 5
    # Per-rule realization bookkeeping matches accepted witnesses.
    for rkey, rec in res["panel_results"].items():
        real = rec["realization"]
        assert real["realization_verified_species"] == (
            rec["molecule_count"] + rec["interface_count"]
        )
        assert real["accepted_witness_trajectories"] == (
            rec["discovery"]["accepted_trajectories"]
            + rec["interface_discovery"]["accepted_trajectories"]
        )
        assert real["realization_attempts"] == (
            rec["discovery"]["seeds_tested"]
            + rec["interface_discovery"]["seeds_tested"]
        )
        assert real["realization_attempts"] == (
            real["accepted_witness_trajectories"]
            + real["realization_failed_attempts"]
        )


def test_proxies():
    res = _results()
    assert res["counts"]["proxy_species_tested_total"] == 27
    assert res["counts"]["proxy_maintenance_checks_total"] == 702
    assert res["counts"]["proxy_maintenance_failures_total"] == 0
    assert res["counts"]["proxy_perturbation_tests_total"] == 74
    assert res["counts"]["proxy_perturbation_outcomes_total"] == {
        "restored": 6,
        "decayed": 5,
        "spreading": 14,
        "other_persistent": 42,
        "unresolved": 7,
    }
    assert res["counts"]["proxy_region_damage_tests_total"] == 27
    assert res["counts"]["proxy_region_damage_outcomes_total"] == {
        "restored": 0,
        "decayed": 11,
        "spreading": 4,
        "other_persistent": 11,
        "unresolved": 1,
    }
    assert res["counts"]["proxy_neighbor_repair_tests_total"] == 27
    assert res["counts"]["proxy_neighbor_repair_outcomes_total"] == {
        "regenerated_pair": 2,
        "single_survivor": 20,
        "lost": 0,
        "other": 5,
    }
    assert res["counts"]["proxy_recruitment_tests_total"] == 27
    assert res["counts"]["proxy_recruitment_outcomes_total"] == {
        "independent": 21,
        "resource_absorbed_same_object": 0,
        "transformed_to_known": 0,
        "co_present": 1,
        "annihilated": 1,
        "unresolved": 4,
    }
    assert res["counts"]["proxy_reproduction_checks_total"] == 27
    assert res["counts"]["proxy_duplication_total"] == 0
    assert res["counts"]["proxy_amplification_rules_total"] == 0
    assert res["counts"]["proxy_synthesis_rules_total"] == 1
    # Exact per-rule Rule-110 and Rule-54 perturbation outcomes.
    p110 = res["panel_results"]["110"]["proxies"]["perturbation_outcomes"]
    assert p110 == {
        "restored": 1,
        "decayed": 2,
        "spreading": 9,
        "other_persistent": 2,
        "unresolved": 6,
    }
    p54 = res["panel_results"]["54"]["proxies"]["perturbation_outcomes"]
    assert p54 == {
        "restored": 5,
        "decayed": 0,
        "spreading": 5,
        "other_persistent": 5,
        "unresolved": 1,
    }
    p184 = res["panel_results"]["184"]["proxies"]["perturbation_outcomes"]
    assert p184 == {
        "restored": 0,
        "decayed": 0,
        "spreading": 0,
        "other_persistent": 17,
        "unresolved": 0,
    }
    # Every maintenance check is recorded and no truncation contradicts the cap.
    for rec in res["panel_results"].values():
        prox = rec["proxies"]
        assert prox["maintenance_checks"] == len(prox["species_tested"]) * 26
        assert prox["maintenance_failures"] == 0
        assert prox["perturbation_tests"] == sum(
            prox["perturbation_outcomes"].values()
        )
        assert prox["region_damage_tests"] == sum(
            prox["region_damage_outcomes"].values()
        )
        assert prox["neighbor_repair_tests"] == sum(
            prox["neighbor_repair_outcomes"].values()
        )
        assert prox["recruitment_tests"] == sum(
            prox["recruitment_outcomes"].values()
        )
    # Organizational status labels are exact declared combinations.
    status = res["counts"]["organizational_status_by_rule"]
    assert status["110"] == "realized_open_with_unresolved"
    assert status["54"] == "realized_closure_resolved_with_proxy_positive"
    assert status["184"] == "realized_closure_resolved_with_proxy_negative"
    for rkey in ("0", "8", "22", "30", "45", "90", "255"):
        assert status[rkey] == "vacuous_no_species"


def test_named_constructs():
    res = _results()
    con = res["constructs"]
    g = con["rule110_glider"]
    assert g["background_word"] == "00010011011111"
    assert g["ring_width"] == 602
    ind = g["induction_certificate"]
    assert (ind["q"], ind["d"]) == (3, 2)
    assert ind["block_times"] == 31
    assert ind["cell_comparisons"] == 18662
    assert ind["mismatches"] == 0 and ind["verified"] is True
    assert g["spans_first_cycle"] == [4, 5, 7, 4, 5, 7]
    assert g["perturbation_scan"]["outcome_counts"] == {
        "spreading": 7,
        "annihilates": 1,
    }
    assert g["perturbation_scan"]["restored_identical_count"] == 0
    w = con["rule110_shifted_ether_pair"]
    assert w["ring_width"] == 1120
    assert w["interval"] == [281, 302]
    assert w["inserted_phase_delta"] == 8
    assert w["sample_times"] == [0, 84, 168, 252, 336, 420]
    assert w["diff_counts_at_sample_times"] == [11, 67, 123, 179, 235, 291]
    assert w["piecewise_checks"] == 421 and w["piecewise_failures"] == 0
    assert w["two_domain_persists_all_t"] is True
    lb, rb = w["left_boundary"], w["right_boundary"]
    assert (lb["q"], lb["d"], lb["checks"], lb["failures"], lb["velocity"], lb["charge"]) == (
        4, -2, 417, 0, "-1/2", 8
    )
    assert (rb["q"], rb["d"], rb["checks"], rb["failures"], rb["velocity"], rb["charge"]) == (
        3, 2, 418, 0, "2/3", 6
    )
    assert w["charge_sum_mod_p"] == 0
    assert w["cut_interval_width_max"] == 4
    c = con["rule184_car"]
    assert c["maintenance"]["mismatches"] == 0
    assert c["maintenance"]["steps_checked"] == 61
    assert c["maintenance"]["cell_comparisons"] == 9760
    assert c["perturbation_scan"]["outcome_counts"] == {
        "bounded_two_particle": 6,
        "annihilates": 1,
    }
    cons = c["particle_number_conservation"]
    assert cons["local_identity_checks"] == 8 and cons["local_identity_failures"] == 0
    assert cons["ring_states_checked"] == 510 and cons["ring_identity_failures"] == 0
    assert cons["single_particle_states_checked"] == 36
    assert cons["single_particle_preservation_failures"] == 0
    assert cons["single_to_two_particle_possible"] is False
    du = con["rule90_duplication"]
    assert du["scan"]["rules_checked"] == 256
    assert du["scan"]["duplicating_count"] == 16
    assert du["scan"]["duplicating_rules"] == [
        18, 26, 50, 58, 82, 90, 114, 122, 146, 154, 178, 186, 210, 218, 242, 250
    ]
    assert du["scan"]["bit_conditions_verified"] is True
    assert du["scan"]["example_rows"] == ["000010000", "000101000"]
    assert du["construction"]["lucas_cell_comparisons"] == 2970
    assert du["construction"]["lucas_mismatches"] == 0
    assert du["construction"]["lucas_verified"] is True
    assert du["construction"]["heritable_copy_proxy"] is True
    r30 = con["rule30_spread"]
    assert r30["spans_match_2t_plus_1"] is True
    assert r30["final_span"] == 61
    assert r30["rigid_scan"]["checks"] == 234
    assert r30["rigid_scan"]["candidates"] == 0
    assert r30["localized_rigid_mode_found"] is False
    alt = con["rule184_alternating_domain_wall"]
    assert alt["piecewise_verified"] is True
    assert alt["particle_count_values"] == [40]
    assert alt["eventual_cycle"] == {
        "transient_length": 35,
        "cycle_length": 2,
        "first_repeat_time": 37,
    }


def test_cap_sensitivity_and_background_sensitivity():
    res = _results()
    cs = res["cap_sensitivity"]
    assert [r["species_count"] for r in cs["rule110_q_max_sweep"]] == [0, 3, 4]
    assert [r["q_max"] for r in cs["rule110_q_max_sweep"]] == [2, 3, 8]
    assert [r["species_count"] for r in cs["rule110_span_cap_sweep"]] == [1, 3, 4]
    assert [r["molecule_span_max"] for r in cs["rule110_span_cap_sweep"]] == [7, 12, 24]
    assert [r["species_count"] for r in cs["rule184_species_cap_sweep"]] == [8, 24, 98]
    assert [r["discovery_truncated"] for r in cs["rule184_species_cap_sweep"]] == [
        True, True, False
    ]
    hrows = cs["rule110_reaction_horizon_sweep"]
    assert hrows[0]["reaction_horizon"] == 12
    assert hrows[0]["status_counts"] == {
        "free": 10, "annihilation": 0, "emergent_known": 0,
        "emergent_new": 0, "foreign": 0, "unresolved": 0,
    }
    assert hrows[1]["reaction_horizon"] == 24
    assert hrows[1]["status_counts"] == {
        "free": 8, "annihilation": 0, "emergent_known": 1,
        "emergent_new": 0, "foreign": 0, "unresolved": 1,
    }
    assert [r["closure_size"] for r in cs["abstract_unary_max_rounds_sweep"]] == [8, 64]
    bg = res["background_sensitivity"]
    assert bg["110"]["alt_background"]["word"] == "0111"
    assert bg["110"]["alt_molecule_count"] == 4
    assert bg["110"]["alt_interface_count"] == 0
    assert bg["110"]["alt_organizational_status"] == "realized_closure_resolved_with_proxy_positive"
    assert bg["110"]["primary_organizational_status"] == "realized_open_with_unresolved"
    assert bg["110"]["classification_changed"] is True
    assert bg["54"]["alt_background"]["word"] == "0011"
    assert bg["54"]["alt_molecule_count"] == 0
    assert bg["54"]["alt_organizational_status"] == "vacuous_no_species"
    assert bg["54"]["classification_changed"] is True
    assert bg["184"]["alt_background"]["word"] == "01"
    assert bg["184"]["alt_molecule_count"] == 16
    assert bg["184"]["alt_interface_count"] == 2
    assert bg["184"]["alt_reaction_status_counts"] == {
        "free": 72, "annihilation": 26, "emergent_known": 38,
        "emergent_new": 0, "foreign": 0, "unresolved": 0,
    }
    assert bg["184"]["primary_reaction_status_counts"]["free"] == 300
    assert bg["184"]["classification_changed"] is True


def test_failure_aliasing_and_truncation():
    res = _results()
    fa = res["failure_and_aliasing"]
    tot = fa["seed_aliasing_totals"]
    assert tot["seeds_tested"] == 3441
    assert tot["accepted_trajectories"] == 284
    assert tot["species_total"] == 81
    assert tot["seed_aliases"] == 200
    assert tot["rejected_nonrigid"] == 883
    assert tot["rejected_span"] == 2274
    assert tot["truncated_rules"] == [170, 184, 204]
    inter = fa["interface_discovery_aliasing"]
    assert sum(r["seeds_tested"] for r in inter) == 192
    assert sum(r["accepted_trajectories"] for r in inter) == 50
    assert sum(r["species_count"] for r in inter) == 26
    assert sum(r["unresolved_seed_trajectories"] for r in inter) == 142
    assert sum(r["non_sharp_rows"] for r in inter) == 2191
    block = fa["rule54_block_shift_cycle"]
    assert block["cycle_words"] == ["0001", "1011", "0100", "1110"]
    assert block["f4_equals_w0"] is True
    assert block["f2_equals_shift2_w0"] is True
    assert block["pure_shift_at_q1"] is False
    assert block["in_pure_shift_census"] is False
    assert fa["no_interface_rules_p1"] == [0, 8, 255]
    assert fa["unresolved_probe_total"] == 1


def test_heldout_external_determinism_and_manifest():
    res = _results()
    ho = res["heldout_checks"]
    assert ho["eca_primitives"]["ring_checks"] == 744
    assert ho["eca_primitives"]["ring_failures"] == 0
    assert ho["eca_primitives"]["line_checks"] == 1344
    assert ho["eca_primitives"]["line_failures"] == 0
    assert ho["discovery_alternate_width"]["checks"] == 15
    assert ho["discovery_alternate_width"]["failures"] == 0
    assert ho["probe_tuple_resimulation"]["checks"] == 90
    assert ho["probe_tuple_resimulation"]["failures"] == 0
    assert ho["interface_residue"] == {"checks": 26, "failures": 0}
    assert ho["synthetic_closure"] == {"checks": 6, "failures": 0}
    assert res["counts"]["heldout_checks_total"] == 2225
    assert res["counts"]["heldout_failures_total"] == 0
    assert res["counts"]["invariant_failures_total"] == 0
    assert all(v["failures"] == 0 for v in res["checks_summary"].values())
    ext = res["external_data_comparison"]
    assert ext["checks"] == 34 and ext["failures"] == 0
    assert all(c["ok"] for c in ext["comparisons"])
    assert len(ext["provenance"]) == 5
    for rel, meta in ext["provenance"].items():
        assert meta["present"] is True
        assert len(meta["sha256"]) == 64 and meta["bytes"] > 0
    assert ext["provenance"]["experiments/round13_bench/data/results.json"]["sha256"] == (
        "6fadab34c1fe3b327e560a7a27856e1cf6f96605299ecbfa22827f6ce4c10f9b"
    )
    # Determinism: stored JSON equals fresh in-memory collection.
    data_path = LANE / "data/results.json"
    assert data_path.exists()
    stored = json.loads(data_path.read_text())
    fresh = json.loads(json.dumps(res, sort_keys=True))
    assert stored == fresh
    # Manifest schema and hashes.
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round14_bench"
    assert manifest["owner"] == "round14-bench"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_bench.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round14_bench.py"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(data_path)
    assert manifest["results_bytes"] == data_path.stat().st_size
    assert manifest["missing_source_files"] == []
    expected_sources = {
        "experiments/round14_bench/__init__.py",
        "experiments/round14_bench/eca.py",
        "experiments/round14_bench/closure.py",
        "experiments/round14_bench/constructs.py",
        "experiments/round14_bench/core.py",
        "experiments/round14_bench/run_all.py",
        "experiments/round14_bench/notes.md",
        "experiments/round14_bench/claims.tsv",
        "tests/test_round14_bench.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, sha in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == sha, rel
    assert manifest["parameters"] == res["caps"]
    assert manifest["counts"] == res["counts"]
    # claims.tsv exact 9-column schema, 12 claims, unique ids.
    with (LANE / "claims.tsv").open(newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(rows) == 13
    ids = set()
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows[1:]:
        assert len(row) == 9
        assert row[7] == "round14-bench"
        assert row[8] == "14"
        assert row[2] in allowed
        assert row[0] not in ids
        assert not row[0].startswith("R14")
        ids.add(row[0])


def test_scope_and_bounded_caps():
    res = _results()
    assert res["lane"] == "round14_bench"
    assert res["owner"] == "round14-bench"
    assert res["round"] == 14
    assert "bounded" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    caps = res["caps"]
    assert caps["background_census_p_max"] == 14
    assert caps["rule110_background_p_max"] == 14
    assert caps["other_background_p_max"] == 8
    assert caps["discovery_horizon"] == 28
    assert caps["molecule_seed_len_max"] == 6
    assert caps["q_max"] == 8
    assert caps["molecule_span_max"] == 24
    assert caps["max_discovered_species"] == 24
    assert caps["reaction_horizon"] == 24
    assert caps["proxy_horizon"] == 24
    assert caps["witness_ring_width"] == 1120
    assert caps["witness_horizon"] == 420
    # Cost vectors keep coordinates separate and include output sizes.
    for rkey, cv in res["cost_vectors"].items():
        assert set(cv) == {
            "discovery", "interface_discovery", "reaction", "closure",
            "realization", "proxies", "output_sizes",
        }
        assert "scalar_score" not in cv
        assert cv["output_sizes"]["canonical_hash_bits"] == 256
        assert cv["output_sizes"]["record_json_bytes"] > 0
        assert cv["output_sizes"]["species_id_strings_bytes"] == (
            sum(len(s["id"]) for s in res["panel_results"][rkey]["molecule_species"])
            + sum(len(s["id"]) for s in res["panel_results"][rkey]["interface_species"])
        )
    # Conventions mention labels/no overclaim.
    assert "not a combined score" in res["conventions"]["labels"]
    assert res["panel"]["required"] == list(eca.PANEL)
    assert res["panel"]["controls"] == list(eca.CONTROLS)
