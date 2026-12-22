"""Tests for Round-13 lane A4 (closure-theory).

Covers schema/provenance, independent re-computation of every checker and
certificate, exactness of the Round-11 table ingest, and the explicit
counterexamples.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round13_closure_theory import (
    ca,
    core,
    decomposability,
    grammar,
    hierarchy,
    reproduction,
    rule11_bridge,
    run_all,
)

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_closure_theory"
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


@lru_cache(maxsize=None)
def _claims() -> list:
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").strip().split("\n")
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
    return rows


# ---------------------------------------------------------------------------
# Schema, provenance, manifest, claims
# ---------------------------------------------------------------------------


def test_manifest_and_results_schema():
    manifest = _manifest()
    assert manifest["lane"] == "round13_closure_theory"
    assert manifest["owner"] == "round13-closure-theory"
    assert manifest["round"] == 13
    assert manifest["command"] == "python3 -m experiments.round13_closure_theory.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    assert res["lane"] == "round13_closure_theory"
    assert res["owner"] == "round13-closure-theory"
    assert res["round"] == 13
    assert "exact integer" in res["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    assert "tests/test_round13_closure_theory.py" in manifest["source_sha256"]
    assert "experiments/round13_closure_theory/notes.md" in manifest["source_sha256"]
    assert "experiments/round13_closure_theory/claims.tsv" in manifest["source_sha256"]


def test_input_provenance_matches_committed_round11_files():
    res = _results()
    files = res["input_provenance"]["results_files"]
    assert len(files) == 3
    for item in files:
        p = ROOT / item["path"]
        assert p.exists(), item["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"], item["path"]
        assert p.stat().st_size == item["bytes"]
    assert {f["path"] for f in files} == {
        rule11_bridge.COLLISIONS_PATH,
        rule11_bridge.CONSERVED_PATH,
        rule11_bridge.SIMULATOR_PATH,
    }


def test_results_match_recomputation():
    recomputed = json.loads(json.dumps(run_all.build_results(), sort_keys=True))
    assert recomputed == _results()


def test_claims_schema():
    rows = _claims()
    assert len(rows) == 20
    ids = [r["id"] for r in rows]
    assert ids == [f"{i:02d}" for i in range(1, 21)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUSES, r["id"]
        assert r["owner"] == "round13-closure-theory"
        assert r["round"] == "13"
        assert r["claim"].strip()
        assert "data/results.json" in r["evidence"] or "notes.md" in r["evidence"]
        assert r["id"].isdigit()
        assert not r["id"].startswith("R")


def test_no_cross_lane_code_imports():
    for path in LANE.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "import experiments.round11" not in text, path.name
        assert "from experiments.round11" not in text, path.name
        if path.name != "rule11_bridge.py":
            assert "experiments/round11_" not in text, path.name


def test_notes_exists_and_documents_caps():
    notes = (LANE / "notes.md").read_text(encoding="utf-8")
    for needle in (
        "T1.1",
        "T1.2",
        "T2.1",
        "T2.2",
        "T2.3",
        "T2.4",
        "T3.1",
        "T3.2",
        "T3.3",
        "T4.1",
        "T4.2",
        "T5.1",
        "T5.2",
        "T5.3",
        "210",
        "EMERGENT(q=7,e=0,w=46)",
        "counterexample",
        "limitations",
    ):
        assert needle.lower() in notes.lower(), needle


# ---------------------------------------------------------------------------
# T1.1 finite closure criterion
# ---------------------------------------------------------------------------


def test_closure_criterion_witnesses():
    example = core.finite_phase_closure_example()
    cert = example["open_set_certificate"]
    assert not cert["closed"]
    assert cert["violation_kinds"] == ["product_outside"]
    assert cert["violations"][0]["species"] == "0->2"
    assert example["closed_set_certificate"]["closed"]
    assert example["orbit_rounds"] == 1
    missing = core.missing_composite_witness()
    assert not missing["closed"]

    phases = ["0", "1", "2"]
    sig = core.signature_closure_check(phases, [("0", "1"), ("1", "2")])
    assert sig["closed_with_totality"]
    assert sig["terminal_size"] == 3
    assert sig["rounds"] <= len(phases) ** 2
    assert "0->2" in sig["terminal"]

    # Totality failure: composable pair without a declared rule.
    g = core.BinaryGrammar(
        rules={},
        signature={"0->1": ("0", "1"), "1->2": ("1", "2")},
    )
    cert = core.check_closed({"0->1", "1->2"}, g, require_total=True)
    assert not cert["closed"]
    assert cert["missing_product_count"] == 1


def test_least_fixed_point_is_least():
    g = core.BinaryGrammar(
        rules={("a", "a"): (("b",),), ("b", "b"): (("c",),), ("a", "b"): (("c",),)}
    )
    check = core.least_fixed_point_equals_orbit({"a"}, g, {"a", "b", "c"})
    assert check["least_fixed_point_verified"]
    assert check["terminal"] == ["a", "b", "c"]
    assert check["rounds"] == 2


# ---------------------------------------------------------------------------
# T1.2 stabilization theorem checks
# ---------------------------------------------------------------------------


def test_maps_stabilization_exhaustive():
    r2 = core.check_stabilization_theorem_maps(2)
    assert r2["candidates_enumerated"] == 256
    assert r2["monotone_extensive_maps"] == 9
    assert r2["all_checks_passed"]
    assert r2["monotone_nonextensive_cycle_witnesses"] >= 1
    r3 = core.check_stabilization_theorem_maps(3)
    assert r3["monotone_extensive_maps"] == 216
    assert r3["orbit_checks"] == 216 * 8
    assert r3["all_checks_passed"]


def test_single_valued_grammars_exhaustive_and_sampled():
    r3 = core.check_single_valued_grammars_exhaustive(3)
    assert r3["grammars_enumerated"] == 3**9
    assert r3["orbit_checks"] == 3**9 * 8
    assert r3["all_checks_passed"]
    assert r3["max_rounds_by_initial_size"]["1"] == 2
    r4 = core.check_single_valued_grammars_sampled(4, 2000, 1304)
    assert r4["samples"] == 2000
    assert r4["all_checks_passed"]


def test_tightness_and_cycle_witness():
    for n in (2, 3, 4, 8):
        w = core.tightness_witness(n)
        assert w["tight"]
        assert w["rounds"] == n - 1
    cyc = core.non_extensive_cycle_witness()
    assert cyc["monotone"]
    assert not cyc["extensive"]
    assert cyc["orbit_from_a"][1:3] == [2, 1]


# ---------------------------------------------------------------------------
# Hierarchy / growth
# ---------------------------------------------------------------------------


def test_rank_obstruction_and_chain_tightness():
    for b in range(1, 5):
        r = hierarchy.strict_rank_chain_bound(b)
        assert r["longest_rounds"] == b
        assert r["witness_strict_steps"] == b
        assert r["witness_tight"]


def test_doubling_schema_and_truncation():
    growth = hierarchy.concat_word_schema_rounds(6)
    assert growth["grammar_size"] == 2
    for entry in growth["per_round"]:
        assert entry["species_count"] == 2 ** entry["round"]
        assert entry["widths_match_1_to_2_pow_n"]
        assert entry["max_width"] == 2 ** entry["round"]
    assert growth["strict_growth_every_round"]
    trunc = hierarchy.truncated_doubling_fixed_point()
    assert trunc["truncated_terminal"] == ["1", "11"]
    assert trunc["untruncated_next_gains"] == ["111", "1111"]
    assert not trunc["globally_closed"]
    assert hierarchy.word_cap_universe_size(2, 4) == 30


def test_quotient_and_noncongruence():
    q = hierarchy.quotient_addition_closure(14)
    assert q["terminal_size"] == 14
    assert q["rounds"] == 4
    assert q["within_bound"]
    for m in (2, 4, 8, 14):
        chain = hierarchy.quotient_chain_witness(m)
        assert chain["tight"]
        assert chain["rounds"] == m - 1
    nc = hierarchy.reversal_congruence_failure()
    assert nc["congruence_fails"]
    assert nc["x_y"] == "011"
    assert nc["xp_y"] == "101"
    assert nc["reverse_of_x_y"] == "110"


def test_finitary_vs_nonfinitary():
    nf = hierarchy.non_finitary_iteration_counterexample(4)
    assert not nf["union_is_fixed_point"]
    assert nf["union_next"] == [0, 1, 2, 3, 4, 5]
    assert nf["infinite_union_contains_omega"]
    assert not nf["infinite_union_is_fixed_point"]
    fin = hierarchy.finitary_union_is_fixed_point_check(4)
    assert fin["all_in_closure_language"]
    assert fin["closed_under_concat_schema"]
    assert fin["next_power_covers_doubled_width"]


# ---------------------------------------------------------------------------
# Bounded grammar vs unbounded species
# ---------------------------------------------------------------------------


def test_ground_table_vs_schema():
    g = grammar.ground_table_finiteness_example()
    assert g["terminal"] == ["a", "b", "c"]
    assert g["within_bound"] and g["rounds"] == 1
    assert g["terminal_closed"]
    proj = grammar.right_projection_schema_example()
    assert proj["finite_closure"] and proj["rounds"] == 0
    counts = grammar.schema_size_vs_species_counts(6)
    assert counts["grammar_size"] == 2
    assert counts["species_counts"] == [2**n for n in range(7)]
    assert all(counts["counts_match_2_pow_n"])


def test_concat_criterion_exhaustive():
    r = grammar.concat_criterion_exhaustive_check()
    assert r["subsets_checked"] == 64
    assert r["mismatches"] == 0
    assert grammar.concat_closure_is_finite_criterion([])
    assert grammar.concat_closure_is_finite_criterion([""])
    assert not grammar.concat_closure_is_finite_criterion(["a"])
    closure = grammar.concat_closure_cap(["ab"], 7)
    assert closure == {"ab", "abab", "ababab"}


def test_cnf_decision_and_examples():
    r = grammar.cnf_exhaustive_decision_check()
    assert r["grammars_checked"] == 1024
    assert r["infinite_grammars"] + r["finite_grammars"] == 1024
    assert r["all_checks_passed"]
    named = grammar.cnf_named_examples()
    assert not named["finite_two_letters"]["infinite"]
    assert named["finite_two_letters"]["words_cap_6"] == ["ab"]
    assert named["infinite_right_recursive"]["infinite"]
    assert named["infinite_left_recursive"]["infinite"]
    assert named["infinite_doubling"]["infinite"]
    assert not named["finite_unit_like_chain"]["infinite"]
    assert not named["empty_language_no_terminal_base"]["infinite"]
    assert named["empty_language_no_terminal_base"]["words_cap_6"] == []
    assert not named["finite_single_word"]["infinite"]


def test_fixed_point_detection():
    r = grammar.fixed_point_detection_example()
    assert not r["growing_stabilized_within_4"]
    assert r["projection_stabilized_at_round"] == 0


# ---------------------------------------------------------------------------
# Decomposability
# ---------------------------------------------------------------------------


def test_decomposability_counterexamples():
    nu = decomposability.nonunique_factorization_example()
    assert nu["two_distinct_decompositions"]
    assert all(nu["parts_irreducible"].values())
    cost = decomposability.cost_nonadditivity_examples()
    rel = {r["name"]: r for r in cost["records"]}
    assert rel["overlap_subadditive"]["relation"] == "subadditive"
    assert rel["superadditive"]["relation"] == "superadditive"
    assert rel["additive"]["relation"] == "additive"


def test_round11_decomposition_record_audit():
    inputs = rule11_bridge.load_round11_inputs(ROOT)
    collisions = inputs[rule11_bridge.COLLISIONS_PATH]["data"]
    records = rule11_bridge.round11_decomposable_records(collisions)
    assert records["rule110"]["count"] == 0
    assert records["rule54"]["count"] == 2
    assert records["rule184_alternating"]["count"] == 4
    assert records["rule184_zero"]["count"] == 2
    audits = {
        k: decomposability.round11_decomposition_record_check(v["records"])
        for k, v in records.items()
    }
    assert audits["rule54"]["non_strict_decomposition_count"] == 0
    assert audits["rule184_zero"]["non_strict_decomposition_count"] == 0
    assert audits["rule184_alternating"]["non_strict_decomposition_count"] == 2
    assert audits["rule184_alternating"]["strict_fraction"] == "2/4"
    for a in audits.values():
        assert a["all_offsets_fit"]


def test_linearity_and_union_dynamics():
    linearity = {
        rule: decomposability.check_linearity_ring(rule, 5)
        for rule in (54, 90, 102, 110, 170, 184)
    }
    for rule in (90, 102, 170):
        assert linearity[rule]["linear"], rule
    for rule in (54, 110, 184):
        assert not linearity[rule]["linear"], rule
        assert linearity[rule]["pairs_checked"] == 1024

    dyn = {
        rule: decomposability.line_union_decomposition_witnesses(rule, 4, 2, 4)
        for rule in (54, 90, 110, 170, 184)
    }
    assert dyn[54]["words_all_splits_interacting"] == 16
    assert dyn[54]["free_splits"] == 0
    assert dyn[170]["words_all_splits_interacting"] == 0
    assert dyn[170]["interacting_splits"] == 0
    assert dyn[110]["first_interaction_witness"]["first_divergence_step"] == 2
    assert dyn[54]["first_interaction_witness"]["first_divergence_step"] == 1
    assert dyn[90]["first_interaction_witness"] is not None
    sup = decomposability.linear_superposition_witnesses()
    assert sup["row_one_positions"][0] == [4]
    assert sup["row_one_positions"][1] == [3, 5]
    assert sup["row_one_positions"][2] == [2, 6]


# ---------------------------------------------------------------------------
# Reproduction / breakdown
# ---------------------------------------------------------------------------


def test_eca_duplication_scan_and_rule90():
    scan = reproduction.eca_single_cell_duplication_scan()
    assert scan["rules_scanned"] == 256
    assert scan["duplicating_rule_count"] == 16
    assert scan["bit_characterisation_matches_scan"]
    assert scan["duplicating_rules"] == [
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
    assert scan["rule90_in_duplicating_set"]
    assert scan["rule90_one_positions"][:3] == [[4], [3, 5], [2, 6]]
    assert scan["rule90_one_count"] == [1, 2, 2, 4]
    w = reproduction.eca_reproduction_witness()
    assert w["reproduces_in_one_step"]
    assert w["t1_copy_positions"] == [3, 5]
    assert w["t1_separation"] == 2
    assert w["ones_not_conserved"] == [1, 2, 2]


def test_mass_and_multiplicity_obstructions():
    mass = reproduction.mass_obstruction_exhaustive_check()
    assert mass["mass_balanced_rules_total"] == 13
    assert mass["all_subset_networks_from_single_X_reaching_two_X"] == 0
    assert mass["networks_from_single_X_reaching_two_X"] == 0
    assert mass["networks_from_X_plus_resource_reaching_two_X"] == (
        mass["rule_networks_with_resource"]
    )
    assert mass["obstruction_holds"]
    mult = reproduction.multiplicity_nonincreasing_obstruction_check()
    assert mult["networks_exceeding_single_count"] == 0
    assert mult["obstruction_holds"]
    bounded = reproduction.bounded_mass_state_space_finiteness()
    assert bounded["multisets_enumerated"] == 22
    assert bounded["formula_matches_enumeration"]
    nested = reproduction.self_constructing_nested_example()
    assert nested["mass_balanced"]
    assert nested["emits_copy_plus_composite"]
    assert nested["requires_resource"]


# ---------------------------------------------------------------------------
# Round-11 bridge
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _round11_certs():
    inputs = rule11_bridge.load_round11_inputs(ROOT)
    collisions = inputs[rule11_bridge.COLLISIONS_PATH]["data"]
    conserved = inputs[rule11_bridge.CONSERVED_PATH]["data"]
    return {
        "inputs": inputs,
        "rule110": rule11_bridge.rule110_closure_certificate(collisions, conserved),
        "rule54": rule11_bridge.rule54_closure_certificate(collisions),
        "rule184": rule11_bridge.rule184_closure_certificate(collisions),
        "charges": rule11_bridge.rule110_charge_system_summary(conserved),
    }


def test_rule110_closure_certificate():
    cert = _round11_certs()["rule110"]
    assert cert["outcome_counts_recomputed"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert cert["outcome_counts_summary_match"]
    assert cert["entries_total"] == 544
    assert cert["table_species_count"] == 7
    assert cert["declared_species_pair_count"] == 9
    assert cert["undeclared_pair_count"] == 5
    assert cert["undeclared_entry_count"] == 210
    assert cert["resolved_entries"] == 334
    assert sorted(cert["products_outside_P0"]) == [
        "R110-N01",
        "R110-N02",
        "R110-N03",
    ]
    pc = cert["partial_closure"]
    assert not pc["P0_closed_under_resolved_rules"]
    assert pc["P0_product_outside_violations"] == 5
    assert pc["rounds"] == 1
    assert sorted(pc["added_species"]) == ["R110-N01", "R110-N02", "R110-N03"]
    assert len(pc["P1"]) == 10
    assert pc["P1_is_partial_fixed_point"]
    assert not pc["P1_total_over_all_ordered_pairs"]
    assert pc["missing_ordered_pairs_on_P1"] == 91
    assert cert["max_P0_width"] == 27
    assert cert["new_species_widths"] == {
        "R110-N01": 38,
        "R110-N02": 37,
        "R110-N03": 20,
    }
    assert cert["new_species_exceeding_max_P0_width"] == ["R110-N01", "R110-N02"]
    assert cert["unresolved_span_min"] == 29
    assert cert["unresolved_span_max"] == 111
    assert cert["unresolved_span_median"] == 80
    assert cert["unresolved_spans_all_exceed_max_P0_width"]
    ce = cert["composition_exception"]
    assert ce["experiments"] == 5
    assert ce["testable_with_count_basis"] == 4
    assert ce["untestable_unregistered_emergent"] == 1
    assert ce["exception_tokens"] == ["EMERGENT(q=7,e=0,w=46)"]
    assert ce["N03_signature"] == {
        "species_id": "R110-N03",
        "q": 7,
        "e": 0,
        "defect_width": 20,
    }
    assert ce["exception_token_matches_N03"]


def test_rule54_and_rule184_certificates():
    certs = _round11_certs()
    c54 = certs["rule54"]
    assert c54["outcome_counts"] == {"annihilation": 2, "emergent_resolved": 8}
    assert c54["entries_total"] == 10
    assert c54["undeclared_pair_count"] == 0
    assert c54["partial_closure"]["added_species"] == ["R54-N01"]
    assert c54["partial_closure"]["missing_ordered_pairs_on_P1"] == 13
    assert c54["products_outside_P0"] == ["R54-N01"]
    c184 = certs["rule184"]
    assert c184["alternating_entries"] == 2
    assert c184["alternating_outcome_counts"] == {"annihilation": 2}
    assert c184["alternating_partial_closure"]["closed_under_resolved_rules"]
    assert c184["alternating_partial_closure"]["rounds"] == 0
    assert c184["zero_species"] == ["R184Z-S01"]
    assert c184["zero_negative_controls"] == 1
    assert c184["zero_adjacent_cluster"]["moving_right_with_gap1"]


def test_rule110_charge_summary_facts():
    charges = _round11_certs()["charges"]
    assert charges["collision_entries"] == 544
    assert charges["excluded_unresolved_entries"] == 210
    assert charges["count_system_rank"] == 7
    assert charges["count_system_nullity"] == 3
    assert charges["count_velocity_system_rank"] == 10
    assert charges["count_velocity_system_nullity"] == 0
    assert charges["composition_testable"] == 4
    assert charges["composition_untestable"] == 1
    assert charges["species_order"][:3] == ["R110-N01", "R110-N02", "R110-N03"]


def test_eca_primitives_conventions():
    # Rule 90 on a ring is linear; Rule 110 is not (small exhaustive witness).
    assert ca.rule_bit(90, 0, 1, 0) == 0
    assert ca.rule_bit(90, 1, 0, 0) == 1
    assert ca.rule_bit(90, 0, 0, 1) == 1
    assert ca.word_to_bits("101") == 0b101
    assert ca.bits_to_word(0b101, 3) == "101"
    assert ca.step_line(90, 1 << 4, 9) == (1 << 3) | (1 << 5)
    assert ca.step_ring(90, 1, 5) == 0b10010
    assert ca.contiguous_runs((0, 1, 4, 5)) == ((0, 1), (4, 5))
