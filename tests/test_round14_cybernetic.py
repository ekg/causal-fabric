"""Tests for Round-14 lane B4 (``cybernetic``).

Covers manifest/schema/claims, deterministic recomputation, exact closure-kind
semantics, truth table, concrete model suite and headline coverage, obstruction
certificates O1-O7, gauge flips, sufficient conditions, and the exact panel
classification plus Stage-A comparison.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round14_cybernetic import core, criteria, obstructions, panel, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_cybernetic"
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
    assert lines[0].split("\t") == CLAIMS_HEADER
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
    return rows


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_manifest_schema_and_hashes():
    manifest = _manifest()
    assert manifest["lane"] == "round14_cybernetic"
    assert manifest["owner"] == "round14-cybernetic"
    assert manifest["round"] == 14
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round14_cybernetic.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round14_cybernetic.py"
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    assert manifest["missing_source_files"] == []
    for rel, digest in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == digest, rel
    required_sources = {
        "experiments/round14_cybernetic/__init__.py",
        "experiments/round14_cybernetic/core.py",
        "experiments/round14_cybernetic/run_all.py",
        "experiments/round14_cybernetic/notes.md",
        "experiments/round14_cybernetic/claims.tsv",
        "tests/test_round14_cybernetic.py",
    }
    assert required_sources <= set(manifest["source_sha256"].keys())
    assert manifest["parameters"]["deterministic_seed"] == "none (no RNG used)"


def test_results_schema_and_determinism():
    results = _results()
    assert results["lane"] == "round14_cybernetic"
    assert results["owner"] == "round14-cybernetic"
    assert results["round"] == 14
    assert results["checks"]["all_passed"] is True
    assert results["checks"]["failures"] == 0
    assert results["checks"]["total"] >= 25
    assert not _has_float(results), "results.json must contain no floating-point values"
    rebuilt = run_all.build_results()
    rebuilt_text = json.dumps(rebuilt, indent=1, sort_keys=True, ensure_ascii=True) + "\n"
    committed_text = (LANE / "data/results.json").read_text(encoding="utf-8")
    assert rebuilt_text == committed_text
    assert hashlib.sha256(rebuilt_text.encode("utf-8")).hexdigest() == _manifest()[
        "results_sha256"
    ]


def test_claims_tsv():
    rows = _claims()
    assert 10 <= len(rows) <= 15
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row["owner"] == "round14-cybernetic"
        assert row["round"] == "14"
        assert row["status"] in ALLOWED_STATUSES
        assert not row["id"].startswith("round")
        assert row["claim"] and row["evidence"] and row["source"]
    statuses = {row["status"] for row in rows}
    assert {"proved", "independently reproduced", "conjectural"} <= statuses


def test_no_sibling_lane_imports():
    forbidden_prefixes = (
        "experiments.round14_org_formalism",
        "experiments.round14_org_discovery",
        "experiments.round14_panel_org",
        "experiments.round14_bench",
        "experiments.round14_competitive_org",
        "experiments.round13_",
        "experiments.round12_",
    )
    for name in ("core.py", "criteria.py", "obstructions.py", "panel.py", "run_all.py"):
        tree = ast.parse((LANE / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden_prefixes), (name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                assert not module.startswith(forbidden_prefixes), (name, module)
                if node.level == 0 and module.startswith("experiments"):
                    assert module == "experiments.round14_cybernetic" or module.startswith(
                        "experiments.round14_cybernetic."
                    ), (name, module)


def test_eca_primitives_and_backgrounds():
    assert core.rule_output(90, 1, 0, 0) == 1
    assert core.rule_output(184, 1, 0, 0) == 1
    assert core.rule_output(184, 0, 1, 0) == 0
    assert core.reflected_rule(110) == 124
    assert core.reflected_rule(184) == 226
    assert core.reflected_rule(232) == 232
    for rule in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 102, 60, 232):
        mirror = core.reflected_rule(rule)
        for x in range(256):
            assert core.reflect_state(core.ring_step(x, rule, 8), 8) == core.ring_step(
                core.reflect_state(x, 8), mirror, 8
            )
    cert110 = core.pure_shift_background(110, "00010011011111")
    assert cert110["pure_shift"] and cert110["shift_s_raw"] == 10
    assert cert110["shift_s_signed"] == -4
    assert cert110["temporal_period"] == 7
    cert54 = core.pure_shift_background(54, "00010111")
    assert cert54["pure_shift"] and cert54["shift_s_raw"] == 5
    assert cert54["shift_s_signed"] == -3
    assert cert54["temporal_period"] == 8
    cert184 = core.pure_shift_background(184, "01")
    assert cert184["pure_shift"] and cert184["shift_s_raw"] == 1
    assert cert184["temporal_period"] == 2
    cert45 = core.pure_shift_background(45, "001")
    assert cert45["pure_shift"] and cert45["shift_s_raw"] == 0
    assert core.pure_shift_background(45, "0")["pure_shift"] is False


def test_closure_semantics_fix_esc_fin():
    # Truncated fixed point: FIX and ESC both true, FIN false.
    trunc = core.grammar_closure(["1"], max_width=2, max_rounds=5, required_structures=["1"])
    assert trunc["flags"]["FIX"] is True
    assert trunc["flags"]["ESC"] is True
    assert trunc["flags"]["FIN"] is False
    assert trunc["final_species"] == ["1", "11"]
    assert trunc["escape_counts"]["width_cap_pairs"] == 3
    # Active-rule grammar matches the committed Stage-A counts for width 4.
    active = core.grammar_closure(
        ["1", "01", "10", "11"], max_width=4, max_rounds=2, required_structures=["1"]
    )
    assert active["final_count"] == 17
    assert active["escape_counts"]["width_cap_pairs"] == 265
    assert active["flags"]["FIX"] is True
    assert active["flags"]["FIN"] is False
    assert active["flags"]["ALG"] is True
    # Empty elementary vocabulary: FIN true but ALG false and NONEMPTY false.
    vacuous = core.grammar_closure([], max_width=4, max_rounds=2, required_structures=["1"])
    assert vacuous["flags"]["FIN"] is True
    assert vacuous["flags"]["NONEMPTY"] is False
    assert vacuous["flags"]["ALG"] is False
    # Species-cap escape.
    species_cap = core.grammar_closure(["1"], max_width=64, max_rounds=6, max_species=8)
    assert species_cap["flags"]["FIX"] is True
    assert species_cap["flags"]["ESC"] is True
    assert species_cap["flags"]["FIN"] is False
    assert species_cap["final_count"] == 8
    # Closure model: unresolved outcome blocks FIN but not FIX.
    record = core.closure_run(
        {
            "id": "unresolved_case",
            "registry": ["X", "Y"],
            "widths": {"X": 1, "Y": 1},
            "initial_species": ["X"],
            "required_structures": ["X"],
            "required_reactions": [{"id": "r", "reactants": ["X"], "products": ["X"]}],
            "reactions": [
                {"id": "r", "reactants": ["X"], "products": ["X"], "kind": "resolved"},
                {"id": "u", "reactants": ["X"], "kind": "unresolved"},
            ],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 2},
        }
    )
    assert record["flags"]["FIX"] is True
    assert record["flags"]["UNRESOLVED"] is True
    assert record["flags"]["FIN"] is False
    assert record["flags"]["ALG"] is True


def test_truth_table_and_axioms():
    truth = _results()["truth_table"]
    assert truth["models_total_unconstrained"] == 4096
    assert truth["models_after_axioms"] == 1728
    assert len(truth["atoms"]) == 21
    assert truth["ordered_pairs_checked"] == 420
    assert truth["implication_count"] == 54
    assert truth["non_implication_count"] == 366
    valid = {(i["lhs"], i["rhs"]) for i in truth["implications"]}
    invalid = {(i["lhs"], i["rhs"]) for i in truth["non_implications"]}
    assert ("FIN", "FIX") in valid
    assert ("ALG", "NONEMPTY") in valid
    assert ("MAINTAIN", "ALG") in valid
    assert ("ORG_CLOSURE", "FIN") in valid
    assert ("ALG", "REAL") in invalid
    assert ("REAL", "ALG") in invalid
    assert ("FIX", "FIN") in invalid
    assert ("MAINTAIN", "RECRUIT") in invalid
    assert _results()["concrete_axiom_failures"] == []
    truth_single = core.truth_table()
    assert truth_single["implication_count"] == truth["implication_count"]


def test_concrete_models_and_headline_coverage():
    results = _results()
    vectors = results["concrete_model_vectors"]
    assert len(vectors) == results["summary"]["concrete_models"] >= 20
    assert vectors["rule232_baseline_maintain"]["MAINTAIN"] is True
    assert vectors["rule232_baseline_maintain"]["RECRUIT"] is False
    assert vectors["rule232_baseline_maintain"]["REPRODUCE"] is False
    assert vectors["rule232_maintain_not_fin"]["MAINTAIN"] is True
    assert vectors["rule232_maintain_not_fin"]["FIN"] is False
    assert vectors["o1_rule0_alg_not_real"]["ALG"] is True
    assert vectors["o1_rule0_alg_not_real"]["REAL"] is False
    assert vectors["o2_rule90_real_not_alg"]["REAL"] is True
    assert vectors["o2_rule90_real_not_alg"]["ALG"] is False
    assert vectors["o3_rule184_org_unit_not_maintain"]["PERSIST"] is True
    assert vectors["o3_rule184_org_unit_not_maintain"]["PERTURB_RECOVER"] is False
    assert vectors["recruit_only_chemistry"]["RECRUIT"] is True
    assert vectors["recruit_only_chemistry"]["MAINTAIN"] is False
    assert vectors["reproduction_with_variation"]["REPRODUCE"] is True
    assert vectors["reproduction_with_variation"]["MAINTAIN"] is False
    coverage = results["headline_coverage"]
    assert coverage["invalid_entries"] == 36
    assert coverage["invalid_covered_by_concrete_model"] == 36
    assert coverage["invalid_uncovered"] == 0
    assert coverage["valid_entries_with_concrete_violations"] == 0
    recomputed = criteria.headline_coverage(vectors)
    assert recomputed["invalid_uncovered"] == 0


def test_recruitment_and_reproduction_negative_controls():
    base = {
        "requirements": [{"component": "X", "min_net_production": 1}],
        "uptake_reactions": [{"id": "u", "reactants": ["R", "X"], "products": ["X", "X"]}],
        "resources": ["R"],
        "internal_vocabulary": ["X"],
        "environment_vocabulary": ["R"],
    }
    assert core.multiset_recruitment_check(base)["passed"] is True
    no_consumption = dict(base)
    no_consumption["uptake_reactions"] = [
        {"id": "u", "reactants": ["X"], "products": ["X", "X"]}
    ]
    assert core.multiset_recruitment_check(no_consumption)["passed"] is False
    unknown_species = dict(base)
    unknown_species["uptake_reactions"] = [
        {"id": "u", "reactants": ["Q", "X"], "products": ["X", "X"]}
    ]
    assert core.multiset_recruitment_check(unknown_species)["passed"] is False
    empty_requirements = dict(base)
    empty_requirements["requirements"] = []
    assert core.multiset_recruitment_check(empty_requirements)["passed"] is False
    require_realization = dict(base)
    require_realization["require_realization"] = True
    require_realization["realization_ok"] = False
    assert core.multiset_recruitment_check(require_realization)["passed"] is False

    positive = core.reproduction_check(
        {
            "trace": [
                {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                {"t": 1, "id": "c1", "parent": "p0", "mark": "m1", "alive": True, "structures": ["X"]},
                {"t": 2, "id": "c1a", "parent": "c1", "mark": "m1", "alive": True, "structures": ["X"]},
            ],
            "required_structures": ["X"],
            "allowed_variation": {"m0": ["m1"], "m1": ["m1"]},
            "min_viable_copies": 2,
        }
    )
    assert positive["reproduce"] is True
    assert all(positive["conditions"].values())
    duplication = core.reproduction_check(
        {
            "trace": [
                {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                {"t": 1, "id": "c1", "parent": "p0", "mark": "m0", "alive": True, "structures": ["X"]},
                {"t": 1, "id": "c2", "parent": "p0", "mark": "m0", "alive": True, "structures": ["X"]},
            ],
            "required_structures": ["X"],
            "allowed_variation": {"m0": ["m1"]},
            "min_viable_copies": 2,
        }
    )
    assert duplication["reproduce"] is False
    assert duplication["conditions"]["min_viable_copies"] is True
    assert duplication["conditions"]["variation_introduced"] is False


def test_obstruction_alg_not_real():
    record = _results()["obstructions"][0]
    assert record["id"] == "O1_ALG_not_REAL"
    assert record["verification"]["all_checks_passed"] is True
    assert record["verification"]["closure_flags"]["ALG"] is True
    assert record["verification"]["closure_flags"]["FIN"] is True
    assert record["verification"]["rule0_line_step"]["next_word"] == "000000000"
    assert record["verification"]["predicates"]["REAL"] is False


def test_obstruction_real_not_alg():
    record = _results()["obstructions"][1]
    assert record["id"] == "O2_REAL_not_ALG"
    assert record["verification"]["all_checks_passed"] is True
    assert record["verification"]["predicates"]["REAL"] is True
    assert record["verification"]["predicates"]["ALG"] is False
    assert record["verification"]["closure_flags"]["FIN"] is True


def test_obstruction_org_unit_not_maintain():
    results = _results()
    record = results["obstructions"][2]
    assert record["id"] == "O3_ORG_UNIT_not_MAINTAIN"
    assert record["verification"]["all_checks_passed"] is True
    pred = record["verification"]["predicates"]
    assert pred["ALG"] and pred["REAL"] and pred["PERSIST"]
    assert not pred["PERTURB_RECOVER"] and not pred["REPAIR"]
    assert record["verification"]["cycle"]["closed"] is True
    assert record["verification"]["cycle"]["cycle_all_in_class"] is True
    assert record["verification"]["perturbation_recovery"]["recovered"] == 0
    assert record["verification"]["derived"]["ORG_UNIT"] is True
    assert record["verification"]["derived"]["MAINTAIN"] is False


def test_obstruction_finite_cap_growth():
    record = _results()["obstructions"][3]
    assert record["id"] == "O4_FINITE_CAP_GROWTH"
    verification = record["verification"]
    assert verification["all_checks_passed"] is True
    table = verification["unary_growth_table"]
    assert [row["species_count"] for row in table] == [1, 2, 4, 8, 16, 32, 64]
    assert [row["max_word_width"] for row in table] == [1, 2, 4, 8, 16, 32, 64]
    trunc = verification["width_truncated"]
    assert trunc["flags"]["FIX"] is True
    assert trunc["flags"]["ESC"] is True
    assert trunc["flags"]["FIN"] is False
    assert set(verification["width_truncated_untruncated_next_new"]) == {"111", "1111"}
    species = verification["species_truncated"]
    assert species["flags"]["FIN"] is False
    assert species["escape_counts"]["species_cap_rounds"] == 1
    uncapped = verification["uncapped_rounds_6"]
    assert uncapped["flags"]["FIX"] is False
    assert uncapped["final_count"] == 64
    assert all(
        row["single_cell_perturbations"] == row["ring_n"]
        for row in verification["perturbation_growth"]
    )


def test_obstruction_perturbation_universality():
    record = _results()["obstructions"][4]
    assert record["id"] == "O5_PERTURBATION_UNIVERSALITY"
    verification = record["verification"]
    assert verification["all_checks_passed"] is True
    assert verification["total_map_A_P_checks"] == 63002
    assert verification["mismatches"] == 0
    assert verification["total_map_A_checks"] == 4042
    ca = verification["ca_ring8_instances"]
    assert ca["184"]["universal_perturbation_recovery"] is False
    assert ca["184"]["trap_states"] > 0
    assert ca["255"]["universal_perturbation_recovery"] is True
    assert ca["255"]["criterion_cycles_all_in_A"] is True
    assert ca["0"]["universal_perturbation_recovery"] is False


def test_obstruction_conservation_monotonicity():
    record = _results()["obstructions"][5]
    assert record["id"] == "O6_CONSERVATION_MONOTONICITY"
    v = record["verification"]
    assert v["all_checks_passed"] is True
    assert v["rule184_local_identity_failures"] == 0
    assert v["rule184_ring_states_checked"] == 4606
    assert all(row["failures"] == 0 for row in v["rule184_ring_conservation"])
    assert v["weight_not_1_states_N12"] == 4084
    assert v["enter_class1_failures"] == 0
    assert sum(1 for r in v["single_cell_perturbation_scan"] if r["enters_weight1_class"]) == 0
    assert sum(1 for r in v["exogenous_particle_recruitment_scan"] if r["enters_weight1_class"]) == 0
    assert v["duplicating_rule_count"] == 16
    assert 90 in v["rule90_duplicating_rules_line9"]
    assert v["single_particle_ring_states_checked"] == 36
    assert v["single_particle_escape_violations"] == 0
    assert v["mass_multiset"]["multiset_count"] == 15
    assert v["mass_multiset"]["single_to_multi_mass_balanced"] == []
    charge_rows = {
        (r["modulus"], r["m"], r["n"]): r["allowed_charges"]
        for r in v["modular_charge_table"]
    }
    assert charge_rows[(14, 1, 2)] == [0]
    assert charge_rows[(14, 1, 3)] == [0, 7]
    assert v["monotone_witness"]["enters_accepting_class"] is False


def test_obstruction_compactness_identifiability():
    record = _results()["obstructions"][6]
    assert record["id"] == "O7_COMPACTNESS_IDENTIFIABILITY"
    v = record["verification"]
    assert v["all_checks_passed"] is True
    w1 = v["probe_partition_weight_le_1"]
    w2 = v["probe_partition_weight_le_2"]
    assert w1["equivalence_classes"] == 16
    assert w1["largest_class_size"] == 16
    assert w1["alias_witness"]["rules"] == [0, 8]
    assert w2["equivalence_classes"] == 128
    assert w2["largest_class_size"] == 2
    assert w2["alias_witness"]["rules"] == [0, 128]
    horizon = v["horizon_gap"]
    assert horizon["persist_horizon_7"] is True
    assert horizon["persist_horizon_8"] is False
    assert horizon["class_trace"] == [1] * 8 + [0] * 5
    cycle = v["cycle_certificate_contrast"]
    assert cycle["closed"] is True and cycle["cycle_all_weight_one"] is True
    noncong = v["non_congruent_quotient"]
    assert noncong["non_congruent_weights"] == [2, 3, 4]
    assert noncong["witness_pair"]["weight"] == 2
    assert noncong["witness_pair"]["next_weight_x"] != noncong["witness_pair"]["next_weight_y"]
    assert noncong["rule184_weight_congruent"] is True


def test_gauge_witnesses():
    gauges = _results()["gauges"]
    assert set(gauges.keys()) == {
        "background_flip",
        "cap_flip",
        "readout_flip",
        "objective_flip",
        "reflection_flip",
        "background_phase",
        "decomposition_flip",
    }
    for name in (
        "background_flip",
        "cap_flip",
        "readout_flip",
        "objective_flip",
        "reflection_flip",
        "decomposition_flip",
    ):
        assert gauges[name]["flip_observed"] is True, name
    assert gauges["background_phase"]["phase_relation_verified"] is True
    reflection = gauges["reflection_flip"]
    assert reflection["conjugacy_checks"] == 3840
    assert reflection["conjugacy_failures"] == 0
    assert reflection["mirror_map"]["110"] == 124
    assert reflection["mirror_map"]["184"] == 226
    assert reflection["oriented_readout_right_half_t3"]["184"] is True
    assert reflection["oriented_readout_right_half_t3"]["226"] is False
    background = gauges["background_flip"]
    assert background["backgrounds"][0]["persistence_under_defect_count_0"] is True
    assert background["backgrounds"][1]["persistence_under_defect_count_0"] is False
    readout = gauges["readout_flip"]
    assert readout["readouts"]["fine_exact_all_ones"]["persistent"] is False
    assert readout["readouts"]["coarse_defect_count_at_most_2"]["persistent"] is True


def test_sufficient_conditions():
    record = _results()["sufficient_conditions"]
    v = record["verification"]
    assert v["all_checks_passed"] is True
    assert v["single_step_checks"] == 3840
    assert v["single_step_failures"] == 0
    assert v["trajectory_checks"] == 3840
    assert v["trajectory_failures"] == 0
    assert v["closed_subset_closure_checks"] == 288
    assert v["closed_subset_closure_failures"] == 0
    assert v["organization_transfer_checks"] == 27
    assert v["organization_transfer_failures"] == 0
    family = v["trace_family_with_allowed_variation"]
    assert family["traces_total"] == 448
    assert family["reproduce_true"] == 14
    assert family["sufficiency_violations"] == 0
    assert family["necessity_violations"] == 0
    empty = v["trace_family_empty_variation"]
    assert empty["traces_total"] == 448
    assert empty["reproduce_true"] == 0
    assert v["reproduction_positive"]["reproduce"] is True
    assert all(not neg["reproduce"] for neg in v["reproduction_negatives"].values())
    assert v["organization_copy_vector_identical"] is True


def test_panel_classification():
    panel_data = _results()["panel"]
    records = {rec["rule"]: rec for rec in panel_data["records"]}
    assert len(records) == 14
    assert panel_data["category_counts"] == {
        "vacuous": 2,
        "algebraic_only": 9,
        "dynamically_closed_no_maintenance": 3,
    }
    for rec in records.values():
        assert rec["background"]["pure_shift"] is True
        pred = rec["predicates"]
        # All panel models satisfy the declared definitional axioms.
        for _name, fn in core.AXIOMS:
            assert fn({**pred, **rec["derived"]}) is True
    assert records[0]["classification"] == "vacuous"
    assert records[255]["classification"] == "vacuous"
    assert records[184]["classification"] == "dynamically_closed_no_maintenance"
    assert records[170]["classification"] == "dynamically_closed_no_maintenance"
    assert records[204]["classification"] == "dynamically_closed_no_maintenance"
    assert records[8]["classification"] == "algebraic_only"
    assert records[110]["classification"] == "algebraic_only"
    assert records[110]["cycle"]["transient"] == 2
    assert records[110]["cycle"]["period"] == 91
    assert records[54]["cycle"]["transient"] == 11
    assert records[54]["cycle"]["period"] == 40
    assert records[184]["cycle"]["transient"] == 0
    assert records[184]["cycle"]["period"] == 12
    assert records[184]["all_time_persistence_certified"] is True
    assert records[170]["all_time_persistence_certified"] is True
    assert records[204]["all_time_persistence_certified"] is True
    assert all(
        not rec["derived"]["MAINTAIN"] for rec in records.values()
    )
    assert all(not rec["predicates"]["REPRODUCE"] for rec in records.values())
    assert records[184]["algebraic_closure"]["final_count"] == 17
    assert records[184]["algebraic_closure"]["escape_counts"]["width_cap_pairs"] == 265
    assert records[0]["algebraic_closure"]["final_count"] == 0
    assert records[8]["algebraic_closure"]["final_count"] == 2
    assert records[8]["algebraic_closure"]["escape_counts"]["width_cap_pairs"] == 3
    # Recompute and compare a couple of records against a fresh build.
    fresh = panel.run_panel()
    fresh_records = {rec["rule"]: rec for rec in fresh["records"]}
    assert fresh_records[110]["predicates"] == records[110]["predicates"]
    assert fresh_records[184]["predicates"] == records[184]["predicates"]


def test_panel_stage_a_comparison():
    comparison = _results()["panel_stage_a_comparison"]
    assert comparison["rules_compared"] == 13
    assert comparison["our_rules_total"] == 14
    assert comparison["category_agreement_count"] == 11
    assert comparison["algebraic_counts_agreement_count"] == 13
    diff_rules = {row["rule"] for row in comparison["category_differences"]}
    assert diff_rules == {54, 110}
    for row in comparison["rows"]:
        if row["stage_a_present"]:
            assert row["our_algebraic_final_count"] == row["stage_a_algebraic_final_count"]
            assert row["our_algebraic_width_escapes"] == row["stage_a_algebraic_width_escapes"]


def test_provenance_hashes_present():
    entries = {e["path"]: e for e in _results()["provenance"]}
    assert entries["experiments/round14_org_formalism/data/results.json"]["sha256"] == (
        "edaf863b784c7882c29d16301b796f6dc95d8cca66166deea81d500d809b27ba"
    )
    assert entries["experiments/round14_panel_org/data/results.json"]["bytes"] == 251713
    for entry in entries.values():
        assert entry["exists"] is True
        assert entry["sha256"] and entry["bytes"] > 0
