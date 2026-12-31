"""Contract tests for Autonomous Organization Dialectic Stage 1."""
from __future__ import annotations

import ast
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import check_stage1  # noqa: E402
import cross_family  # noqa: E402
import generational_organization  # noqa: E402
import resource_condensation  # noqa: E402
import run_all  # noqa: E402
import verifier  # noqa: E402
import visualize  # noqa: E402

DATA = HERE / "data"
VIZ = ROOT / "notes" / "autonomous_organization" / "dialectic" / "stage1" / "visualizations"
EXPECTED_RAW_SHA256 = (
    "6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116"
)
GEN_RULE_SUMMARY = (
    "nucleate raw-pair-2 -> scaffold; grow scaffold neighbor -> scaffold; "
    "role scaffold/role neighbor -> role; catalyze role neighbor -> scaffold "
    "(new generation); disrupt -> vacant; one-site local writes only, no "
    "supplied structure."
)
CON_RULE_SUMMARY = (
    "gather 0 -> 2 if >=2 raw neighbors; condense 2 -> 3 if >=2 raw neighbors; "
    "grow_catalyst 0/1/2 -> 3 if adjacent catalyst; organize 0/1/2 -> 4 if "
    "adjacent catalyst or role (raw 1 permitted); disrupt -> 0; one-site local "
    "writes only."
)
CROSS_KEYS = {
    "study",
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "equal_cost_control",
    "shared_principles",
    "tensions_resolved_scoped",
    "scope",
}

GEN_COUNTEREXAMPLES = [
    "star_topology_blocks_alternating_chain",
    "no_catalyze_costs_extra_disrupt",
    "no_grow_substitutable_by_catalyze",
    "role_scaffold_only_still_reaches_goal",
    "L6_n8_refutes_L_plus_1",
    "L8_n9_refutes_L_plus_1_and_capacity",
    "L4_n5_refutes_n_ge_L_plus_2_capacity",
]
GEN_SCALE_COUNTEREXAMPLES = [
    "L6_n8_refutes_L_plus_1",
    "L8_n9_refutes_L_plus_1_and_capacity",
    "L4_n5_refutes_n_ge_L_plus_2_capacity",
]
CROSS_FA_KEYS = {
    "rule_family",
    "goal",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_role_intact",
    "first_role_removed_total",
    "star_alternating_goal_reachable",
    "star_count_only_min",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
    "representation_invariant",
}
CROSS_FB_KEYS = {
    "rule_family",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_catalyst_intact",
    "first_role_intact",
    "first_role_removed_total",
    "all_topologies_intact_cost6",
    "all_topologies_prevented_unreachable",
    "all_topologies_removed_total9",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
}


def _raw():
    return json.loads((DATA / "raw.json").read_text())


def _results():
    return json.loads((DATA / "results.json").read_text())


def test_module_exactness_and_schemas():
    raw = _raw()
    results = _results()
    assert raw["schema"] == "autonomous_dialectic_stage1_v1"
    assert results["schema"] == "autonomous_dialectic_stage1_results_v1"
    assert set(raw) == {
        "schema",
        "generational_organization",
        "resource_condensation",
        "cross_family",
    }
    assert set(results) == {"schema", "summary", "data_files"}
    assert set(results["summary"]) == {
        "study",
        "generational_organization",
        "resource_condensation",
        "cross_family",
        "lean_theorems",
        "scope",
    }

    # Exact aggregation of the three direct build_study() outputs, with no
    # compatibility wrapper: cross_family.build_study() is called directly.
    gen_direct = generational_organization.build_study()
    con_direct = resource_condensation.build_study()
    cross_direct = cross_family.build_study()
    assert raw["generational_organization"] == gen_direct
    assert raw["resource_condensation"] == con_direct
    assert raw["cross_family"] == cross_direct

    # Re-running the aggregator is deterministic and reuses those studies.
    fresh = run_all.build_raw()
    assert fresh == raw
    assert fresh["generational_organization"] == gen_direct
    assert fresh["resource_condensation"] == con_direct
    assert fresh["cross_family"] == cross_direct

    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    cross = raw["cross_family"]
    for graph in ("path", "cycle", "grid2x3"):
        assert gen["by_graph"][graph]["intact"]["optimal"]["min_events"] == 5
        assert gen["by_graph"][graph]["prevented"]["optimal"]["reachable"] is False
        assert gen["by_graph"][graph]["removed"]["total_min"] == 7
        assert gen["by_graph"][graph]["removed"]["post_equals_initial"] is True
        assert gen["by_graph"][graph]["causal_enablement"]["first_role_intact"]["min_events"] == 2
        assert gen["by_graph"][graph]["causal_enablement"]["first_role_removed_total"] == 4
    assert gen["by_graph"]["star"]["intact"]["optimal"]["reachable"] is False
    assert gen["by_graph"]["star"]["count_only_goal"]["optimal"]["min_events"] == 5
    assert gen["scale"]["checks_total"] == 24
    assert gen["scale"]["all_schedules_optimal"] is True
    assert gen["representation_variant"]["representation_invariant"] is True

    for graph in ("path", "cycle", "star", "grid2x3"):
        assert con["by_graph"][graph]["intact"]["optimal"]["min_events"] == 6
        assert con["by_graph"][graph]["prevented"]["optimal"]["reachable"] is False
        assert con["by_graph"][graph]["removed"]["total_min"] == 9
        assert con["by_graph"][graph]["causal_enablement"]["first_role_intact"]["min_events"] == 3
        assert con["by_graph"][graph]["all_single_site_recoverable"] is True
        assert con["by_graph"][graph]["max_repair_cost"] == 1
    assert con["scale"]["checks_total"] == 189
    assert con["scale"]["all_schedules_optimal"] is True
    assert con["scale"]["exact_n6_all_match"] is True
    assert con["scale"]["principle"]

    fa = cross["family_A_role_catalyzed_generations"]
    fb = cross["family_B_resource_condensation"]
    assert fa["path_intact_min_events"] == 5
    assert fa["path_removed_total_min"] == 7
    assert fa["path_prevented_reachable"] is False
    assert fa["first_role_intact"] == 2
    assert fa["first_role_removed_total"] == 4
    assert fa["star_alternating_goal_reachable"] is False
    assert fa["star_count_only_min"] == 5
    assert fb["all_topologies_intact_cost6"] is True
    assert fb["all_topologies_prevented_unreachable"] is True
    assert fb["all_topologies_removed_total9"] is True
    assert fa["scale_checks"] == 24 and fb["scale_checks"] == 189

    # Results summary and raw hash consistency.
    summary = results["summary"]
    assert summary["study"] == "autonomous_organization_dialectic_stage1"
    assert summary["generational_organization"]["by_graph"]["path"]["intact_min_events"] == 5
    assert summary["resource_condensation"]["by_graph"]["path"]["intact_min_events"] == 6
    assert summary["lean_theorems"] == run_all.LEAN_THEOREMS
    assert summary["scope"] == cross["scope"]
    assert results["data_files"]["raw.json"] == hashlib.sha256(
        (DATA / "raw.json").read_bytes()
    ).hexdigest()


def test_direct_cross_family_and_corrected_scale_values():
    gen = generational_organization.build_study()
    con = resource_condensation.build_study()
    cross = cross_family.build_study()

    fa = cross["family_A_role_catalyzed_generations"]
    fb = cross["family_B_resource_condensation"]
    assert set(fa) == CROSS_FA_KEYS
    assert set(fb) == CROSS_FB_KEYS
    # Cross-family synthesis reads the structured causal_enablement totals
    # directly from the two family studies (4 generational, 6 condensation).
    assert fa["first_role_removed_total"] == (
        gen["by_graph"]["path"]["causal_enablement"]["first_role_removed_total"]
    ) == 4
    assert fb["first_role_removed_total"] == (
        con["by_graph"]["path"]["causal_enablement"]["first_role_removed_total"]
    ) == 6
    assert fa["first_role_intact"] == 2
    assert fb["first_catalyst_intact"] == 2
    assert fb["first_role_intact"] == 3
    assert fa["scale_checks"] == gen["scale"]["checks_total"] == 24
    assert fb["scale_checks"] == con["scale"]["checks_total"] == 189
    assert fa["scale_all_optimal"] is True and fb["scale_all_optimal"] is True
    assert fa["representation_invariant"] is True
    assert len(cross["shared_principles"]) == 9
    assert sorted(cross["tensions_resolved_scoped"]) == [
        "autonomous_vs_supplied",
        "cumulative_not_isolated",
        "intact_prevented_removed",
        "physical_lifts",
        "rules_topology_representation_scale",
        "universal_necessity",
    ]

    scale = gen["scale"]
    assert scale["study"] == "generational_organization_scale_schedules"
    assert scale["min_events_formula"] == "max(L,5)"
    assert scale["capacity_formula"] == "n >= max(L,5)"
    assert scale["checks_total"] == 24
    assert len(scale["rows"]) == 24
    assert scale["all_schedules_optimal"] is True

    row_index = {
        (r["graph"], r["n"], r["chain_length"]): r for r in scale["rows"]
    }
    expected_keys = {
        (graph, n, L)
        for graph in ("path", "cycle")
        for n in (5, 6, 8, 10, 12)
        for L in (4, 6, 8)
        if n >= max(L, 5)
    }
    assert len(expected_keys) == 24
    assert set(row_index) == expected_keys
    for row in scale["rows"]:
        expected = max(row["chain_length"], 5)
        assert row["expected_min_events"] == expected
        assert row["event_count"] == expected
        assert row["capacity_n_ge_max_L_5"] is True
        assert row["n"] >= expected
        assert row["achieved"] is True
        assert row["schedule_optimal"] is True
        assert row["achieved_counts"]["scaffold"] >= 3
        assert row["achieved_counts"]["role"] >= 2
        assert row["chain"] is not None and len(row["chain"]) == row["chain_length"]
        assert len(row["final_state"]) == row["n"]

    # Corrected witnesses: L4 needs 5 events on n>=5, while even L>=6 needs L
    # events on n>=L (the chain itself supplies >=3 scaffolds and >=2 roles).
    l4_n5_path = row_index[("path", 5, 4)]
    assert l4_n5_path["event_count"] == 5
    assert l4_n5_path["events"] == [
        "nucleate_1",
        "role_2",
        "catalyze_3",
        "role_4",
        "grow_0",
    ]
    assert l4_n5_path["final_state"] == [2, 2, 3, 2, 3]
    assert l4_n5_path["chain"] == [1, 2, 3, 4]
    l4_n5_cycle = row_index[("cycle", 5, 4)]
    assert l4_n5_cycle["event_count"] == 5
    assert l4_n5_cycle["chain"] == [0, 4, 3, 2]

    l6_n6_path = row_index[("path", 6, 6)]
    assert l6_n6_path["event_count"] == 6
    assert l6_n6_path["events"] == [
        "nucleate_1",
        "role_0",
        "role_2",
        "catalyze_3",
        "role_4",
        "catalyze_5",
    ]
    assert l6_n6_path["achieved_counts"] == {"scaffold": 3, "role": 3}
    l8_n8_path = row_index[("path", 8, 8)]
    assert l8_n8_path["event_count"] == 8
    assert l8_n8_path["achieved_counts"] == {"scaffold": 4, "role": 4}
    assert l8_n8_path["chain"] == list(range(8))

    l4 = scale["exact_n6_L4_check"]
    assert l4["graph"] == "path" and l4["n"] == 6 and l4["chain_length"] == 4
    assert l4["reachable"] is True
    assert l4["min_events"] == 5
    assert l4["expected_min_events"] == 5
    assert l4["matches"] is True
    assert l4["witness"] == [
        "nucleate_1",
        "grow_0",
        "role_2",
        "catalyze_3",
        "role_4",
    ]
    l6 = scale["exact_n6_L6_check"]
    assert l6["graph"] == "path" and l6["n"] == 6 and l6["chain_length"] == 6
    assert l6["reachable"] is True
    assert l6["min_events"] == 6
    assert l6["expected_min_events"] == 6
    assert l6["matches"] is True
    assert l6["witness"] == [
        "nucleate_1",
        "role_0",
        "role_2",
        "catalyze_3",
        "role_4",
        "catalyze_5",
    ]

    sce = scale["counterexamples"]
    assert [c["name"] for c in sce] == GEN_SCALE_COUNTEREXAMPLES
    expected_ce = {
        "L6_n8_refutes_L_plus_1": (8, 6, 7, 6, True),
        "L8_n9_refutes_L_plus_1_and_capacity": (9, 8, 9, 8, False),
        "L4_n5_refutes_n_ge_L_plus_2_capacity": (5, 4, 5, 5, False),
    }
    for ce in sce:
        n, L, old_min, expected, old_cap = expected_ce[ce["name"]]
        assert ce["graphs"] == ["path", "cycle"]
        assert ce["n"] == n
        assert ce["chain_length"] == L
        assert ce["event_count"] == expected
        assert ce["expected_min_events"] == expected
        assert ce["old_formula_min_events"] == old_min
        assert ce["old_capacity_n_ge_L_plus_2"] is old_cap
        assert ce["achieved"] is True
        for graph in ("path", "cycle"):
            achieved = ce["achieved_by_graph"][graph]
            assert achieved["achieved"] is True
            assert achieved["achieved_counts"]["scaffold"] >= 3
            assert achieved["achieved_counts"]["role"] >= 2
            assert achieved["chain"] is not None
            assert len(achieved["chain"]) == L
        assert ce["lesson"].strip()

    assert [c["name"] for c in gen["counterexamples"]] == GEN_COUNTEREXAMPLES

    summary = _results()["summary"]
    gen_summary_scale = summary["generational_organization"]["scale"]
    assert gen_summary_scale["checks_total"] == 24
    assert gen_summary_scale["min_events_formula"] == "max(L,5)"
    assert gen_summary_scale["capacity_formula"] == "n >= max(L,5)"
    assert gen_summary_scale["exact_n6_L4_min_events"] == 5
    assert gen_summary_scale["exact_n6_L4_matches"] is True
    assert gen_summary_scale["exact_n6_L6_min_events"] == 6
    assert gen_summary_scale["exact_n6_L6_matches"] is True
    assert gen_summary_scale["principle"] == scale["principle"]
    assert summary["generational_organization"]["counterexample_names"] == GEN_COUNTEREXAMPLES
    assert summary["cross_family"]["family_A_invariants"]["first_role_removed_total"] == 4
    assert summary["cross_family"]["family_B_invariants"]["first_role_removed_total"] == 6
    assert summary["cross_family"]["family_A_invariants"]["scale_checks"] == 24
    assert summary["cross_family"]["family_B_invariants"]["scale_checks"] == 189


def test_verifier_and_tamper_contract():
    raw = _raw()
    results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, categories, failures = verifier.tamper_test(raw, results, DATA)
    assert probes >= 25
    assert len(categories) >= 6
    assert failures == []
    assert {
        "generational_topology",
        "generational_rule_scale",
        "condensation_topology",
        "condensation_rule_scale",
        "cross_family",
        "results",
        "results_hash",
        "auditor_rework",
    } <= set(categories)

    # verifier.py must be stdlib-only and import no project modules.
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(nm.name.split(".")[0] for nm in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module.split(".")[0])
    allowed_stdlib = {
        "__future__",
        "collections",
        "copy",
        "functools",
        "hashlib",
        "json",
        "sys",
        "pathlib",
        "typing",
    }
    assert set(imports) <= allowed_stdlib, set(imports) - allowed_stdlib
    project_modules = {
        "generational_organization",
        "resource_condensation",
        "cross_family",
        "run_all",
        "visualize",
        "autonomy_core",
        "autonomy_worlds",
    }
    assert not (set(imports) & project_modules)

    # Raw/summary mutations are rejected semantically (hash_check=False).
    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["family_A_role_catalyzed_generations"]["path_intact_min_events"] = 4
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["scale"]["exact_n6_L6_check"]["min_events"] = 7
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["scale"]["rows"][0]["expected_min_events"] = 6
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["scale"]["counterexamples"][0]["achieved_by_graph"]["path"]["achieved"] = False
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    # Auditor-rework semantic mutations are rejected without relying on hash.
    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["star_role_scaffold_adjacency_witness"][
        "role_adjacent_newly_catalyzed_scaffold"
    ] = False
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["star_role_scaffold_adjacency_witness"][
        "star_max_simple_path_vertices"
    ] = 4
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["intact_no_catalyze_grid"]["min_events"] = 6
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["by_graph"]["path"]["equal_cost_control"][
        "retained_total_min"
    ] = 5
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["by_graph"]["star"]["equal_cost_control"][
        "matched_equal_prefix_budget"
    ] = 6
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["resource_condensation"]["organize_allowed_old_states"] = [0, 2]
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["resource_condensation"]["rule_summary"] = "wrong rule summary"
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["equal_cost_control"][
        "family_B_resource_condensation"
    ]["removed_total_min"] = 8
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["generational_organization"]["scale"]["checks_total"] = 18
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    # Raw/file hash mismatch is rejected by the hash check.
    bad_results = json.loads(json.dumps(results))
    bad_results["data_files"]["raw.json"] = "0" * 64
    assert verifier.validate(raw, bad_results, DATA, hash_check=True) != []


def test_visualization_accessibility_and_semantics():
    raw = _raw()
    check = visualize.check(DATA / "raw.json", VIZ)
    assert check["ok"] is True
    assert check["errors"] == []
    assert check["checked_svg_count"] == 3
    meta = json.loads((VIZ / "metadata.json").read_text())
    assert meta["schema"] == "autonomous_dialectic_stage1_visual_metadata_v1"
    assert meta["svg_count"] == 3
    assert meta["raw_sha256"] == hashlib.sha256((DATA / "raw.json").read_bytes()).hexdigest()
    assert meta["checksums"]["raw.json"] == meta["raw_sha256"]
    sections = meta["semantic_values"]
    assert sections["generational_organization"] == raw["generational_organization"]
    assert sections["resource_condensation"] == raw["resource_condensation"]
    assert sections["cross_family"] == raw["cross_family"]
    gen_kv = meta["key_values"]["generational_organization"]
    con_kv = meta["key_values"]["resource_condensation"]
    cross_kv = meta["key_values"]["cross_family"]
    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    cross = raw["cross_family"]
    assert gen_kv["path_intact_min_events"] == 5
    assert con_kv["path_intact_min_events"] == 6
    assert gen_kv["star_role_scaffold_adjacency_witness"] == gen[
        "star_role_scaffold_adjacency_witness"
    ]
    assert gen_kv["star_max_simple_path_vertices"] == 3
    assert gen_kv["star_alternating_chain_length3"] == [1, 0, 3]
    assert gen_kv["star_alternating_chain_length4"] is None
    assert gen_kv["intact_no_catalyze_grid"] == gen["intact_no_catalyze_grid"]
    assert gen_kv["grid_no_catalyze_min_events"] == 5
    assert gen_kv["path_equal_cost_control"] == gen["by_graph"]["path"][
        "equal_cost_control"
    ]
    assert con_kv["organize_allowed_old_states"] == [0, 1, 2]
    assert con_kv["rule_summary"] == con["rule_summary"]
    assert con_kv["path_equal_cost_control"] == con["by_graph"]["path"][
        "equal_cost_control"
    ]
    assert cross_kv["equal_cost_control"] == cross["equal_cost_control"]
    assert meta["raw_sha256"] == EXPECTED_RAW_SHA256

    expected_svgs = {
        "generational_growth.svg",
        "family_comparison.svg",
        "rule_scale_boundaries.svg",
    }
    assert {p.name for p in VIZ.glob("*.svg")} == expected_svgs
    for name in sorted(expected_svgs):
        text = (VIZ / name).read_text()
        assert 'role="img"' in text
        assert "<title>" in text and "<desc>" in text
        assert "aria-label=" in text
        root = ET.fromstring(text.encode("utf-8"))
        assert root.tag.rsplit("}", 1)[-1] == "svg"
        assert root.attrib.get("role") == "img"
        assert root.attrib.get("aria-label", "").strip()
        titles = [el for el in root if el.tag.rsplit("}", 1)[-1] == "title"]
        descs = [el for el in root if el.tag.rsplit("}", 1)[-1] == "desc"]
        assert titles and "".join(titles[0].itertext()).strip()
        assert descs and "".join(descs[0].itertext()).strip()


def test_auditor_rework_new_fields():
    raw = _raw()
    results = _results()
    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    cross = raw["cross_family"]

    # Direct build_study() calls (no alias/monkeypatch) and exact aggregation.
    assert raw["generational_organization"] == generational_organization.build_study()
    assert raw["resource_condensation"] == resource_condensation.build_study()
    assert raw["cross_family"] == cross_family.build_study()
    assert "cross_family_module_note" not in cross
    assert "cross_family_module_note" not in raw
    assert set(cross) == CROSS_KEYS

    # --- star6 role-scaffold adjacency witness and 4-vertex path obstruction ---
    sw = gen["star_role_scaffold_adjacency_witness"]
    assert sw == generational_organization.star_role_scaffold_adjacency_witness()
    assert sw["word"] == [
        "nucleate_0",
        "grow_1",
        "disrupt_0",
        "role_0",
        "catalyze_3",
    ]
    assert sw["valid_word"] is True
    assert sw["all_events_enabled"] is True
    assert sw["final_state"] == [3, 2, 1, 2, 0, 0]
    assert sw["final_counts"] == {"raw": 1, "scaffold": 2, "role": 1, "vacant": 2}
    assert sw["role_sites"] == [0]
    assert sw["scaffold_sites"] == [1, 3]
    assert sw["newly_catalyzed_scaffold_sites"] == [3]
    assert sw["role_scaffold_adjacency"] == {"0": [1, 3]}
    assert sw["role_scaffold_adjacent"] is True
    assert sw["role_adjacent_newly_catalyzed_scaffold"] is True
    assert sw["alternating_chain_length3"] == [1, 0, 3]
    assert sw["alternating_chain_length4"] is None
    assert sw["alternating_goal_reached"] is False
    assert sw["star_max_simple_path_vertices"] == 3
    assert sw["star_has_4_vertex_simple_path"] is False
    assert [step["event"] for step in sw["steps"]] == [None, *sw["word"]]
    assert sw["steps"][-1]["state"] == [3, 2, 1, 2, 0, 0]
    assert sw["lesson"].strip()

    # Direct simulation of the legal star word via the module rule implementation.
    star_world = generational_organization.build_world(
        "star", tuple(gen["by_graph"]["star"]["initial"])
    )
    star_state = star_world.initial
    for act in sw["word"]:
        star_state = generational_organization.apply_event(star_world, star_state, act)
        assert star_state is not None
    assert list(star_state) == sw["final_state"]
    # role0 neighbors catalyzed scaffold3 in the final state.
    assert 3 in generational_organization.topology("star", 6)[2][0]
    assert star_state[0] == 3 and star_state[3] == 2

    # --- grid2x3 no-catalyze control ---
    gg = gen["intact_no_catalyze_grid"]
    assert gg == generational_organization.grid_no_catalyze_control()
    assert gg["allow_catalyze"] is False
    assert gg["goal_reachable"] is True
    assert gg["min_events"] == 5
    assert gg["witness"] == [
        "nucleate_1",
        "grow_0",
        "grow_3",
        "role_2",
        "role_4",
    ]
    assert gg["catalyze_events_in_witness"] == 0
    assert gg["events_all_enabled"] is True
    assert gg["final_state"] == [2, 2, 3, 2, 3, 0]
    assert gg["final_counts"] == {"raw": 0, "scaffold": 3, "role": 2, "vacant": 1}
    assert gg["final_alternating_chain"] == [2, 1, 4, 3]
    assert gg["final_goal"] is True
    assert gg["final_adjacency_without_catalysis"] is True
    assert gg["lesson"].strip()
    assert gen["rule_summary"] == GEN_RULE_SUMMARY

    # --- generational equal-cost controls ---
    for graph in ("path", "cycle", "grid2x3"):
        ec = gen["by_graph"][graph]["equal_cost_control"]
        assert ec["equal_prefix_cost"] is True
        assert ec["idle_site"] == 5 and ec["idle_site_initial_vacant"] is True
        assert ec["retained_post_goal_min"] == 4
        assert ec["removed_post_goal_min"] == 5
        assert ec["retained_total_min"] == 6
        assert ec["removed_total_min"] == 7
        assert ec["matched_equal_prefix_budget"] == 6
        assert ec["goal_success_at_matched_budget"] == {
            "retained": True,
            "removed": False,
        }
        assert ec["noop_total_min"] == 7
        assert ec["noop_equals_removed_total"] is True
        assert ec["retained"]["idle_disrupt_noop"] is True
        assert ec["retained"]["all_events_enabled"] is True
        assert ec["removed"]["post_equals_initial"] is True
        assert ec["removed"]["all_events_enabled"] is True
        assert ec["noop_initial_control"]["post_equals_initial"] is True
        assert ec["noop_initial_control"]["all_events_enabled"] is True
        assert ec["lesson"].strip()
    gen_path_ec = gen["by_graph"]["path"]["equal_cost_control"]
    assert gen_path_ec["retained"]["prefix"] == ["nucleate_1", "disrupt_5"]
    assert gen_path_ec["removed"]["prefix"] == ["nucleate_1", "disrupt_1"]
    assert gen_path_ec["noop_initial_control"]["prefix"] == [
        "disrupt_5",
        "disrupt_5",
    ]
    assert gen_path_ec["retained"]["post_state"] == [1, 2, 1, 0, 0, 0]
    assert gen_path_ec["removed"]["post_state"] == [1, 0, 1, 0, 0, 0]
    star_ec = gen["by_graph"]["star"]["equal_cost_control"]
    assert star_ec["retained_post_goal_min"] is None
    assert star_ec["removed_post_goal_min"] is None
    assert star_ec["retained_total_min"] is None
    assert star_ec["removed_total_min"] is None
    assert star_ec["matched_equal_prefix_budget"] is None
    assert star_ec["noop_total_min"] is None
    assert star_ec["noop_equals_removed_total"] is True
    assert star_ec["goal_success_at_matched_budget"] == {
        "retained": False,
        "removed": False,
    }
    assert star_ec["retained"]["idle_disrupt_noop"] is True
    assert star_ec["removed"]["post_equals_initial"] is True
    assert star_ec["lesson"].strip()

    # --- condensation organize-on-raw list, rule word and witness ---
    assert con["organize_allowed_old_states"] == [0, 1, 2]
    assert con["rule_summary"] == CON_RULE_SUMMARY
    assert (
        "organize 0/1/2 -> 4 if adjacent catalyst or role (raw 1 permitted)"
        in con["rule_summary"]
    )
    path_world = resource_condensation.build_world(
        "path", tuple(con["by_graph"]["path"]["initial"])
    )
    cstate = path_world.initial
    organize_old_states = []
    for act in ("gather_1", "condense_1", "organize_0"):
        if act.startswith("organize_"):
            organize_old_states.append(cstate[int(act.rsplit("_", 1)[1])])
        cstate = resource_condensation.apply_event(path_world, cstate, act)
        assert cstate is not None
    assert organize_old_states == [1]  # RAW accepted as organize old state
    assert list(cstate) == [4, 3, 1, 0, 0, 0]
    org = verifier.organize_raw_facts()
    assert org["allowed_old_states"] == [0, 1, 2]
    assert org["witness_word"] == ["gather_1", "condense_1", "organize_0"]
    assert org["witness_old_states_at_organize"] == [1]
    assert org["witness_enabled"] is True
    assert org["witness_final_state"] == [4, 3, 1, 0, 0, 0]
    assert org["witness_enabled_if_raw_forbidden"] is False
    assert org["scale_rows_total"] == 189
    assert org["scale_rows_using_organize_on_raw"] == 141

    # --- condensation equal-cost controls (all four graphs) ---
    for graph in ("path", "cycle", "star", "grid2x3"):
        ec = con["by_graph"][graph]["equal_cost_control"]
        assert ec["equal_prefix_cost"] is True
        assert ec["idle_site"] == 5 and ec["idle_site_initial_vacant"] is True
        assert ec["retained_post_goal_min"] == 4
        assert ec["removed_post_goal_min"] == 6
        assert ec["retained_total_min"] == 7
        assert ec["removed_total_min"] == 9
        assert ec["matched_equal_prefix_budget"] == 7
        assert ec["goal_success_at_matched_budget"] == {
            "retained": True,
            "removed": False,
        }
        assert ec["noop_total_min"] == 9
        assert ec["noop_equals_removed_total"] is True
        assert ec["retained"]["idle_disrupt_noop"] is True
        assert ec["retained"]["all_events_enabled"] is True
        assert ec["removed"]["post_equals_initial"] is True
        assert ec["noop_initial_control"]["post_equals_initial"] is True
        assert ec["lesson"].strip()
    con_path_ec = con["by_graph"]["path"]["equal_cost_control"]
    assert con_path_ec["retained"]["prefix"] == [
        "gather_1",
        "condense_1",
        "disrupt_5",
    ]
    assert con_path_ec["removed"]["prefix"] == [
        "gather_1",
        "condense_1",
        "disrupt_1",
    ]
    assert con_path_ec["noop_initial_control"]["prefix"] == [
        "disrupt_5",
        "disrupt_5",
        "disrupt_5",
    ]

    # --- cross-family equal-cost synthesis ---
    cec = cross["equal_cost_control"]
    assert cec["idle_site"] == 5
    assert cec["lesson"].strip()
    ca = cec["family_A_role_catalyzed_generations"]
    assert ca["prefix_cost"] == 2
    assert ca["retained_prefix"] == ["nucleate_1", "disrupt_5"]
    assert ca["removed_prefix"] == ["nucleate_1", "disrupt_1"]
    assert ca["retained_post_goal_min"] == 4
    assert ca["removed_post_goal_min"] == 5
    assert ca["retained_total_min"] == 6
    assert ca["removed_total_min"] == 7
    assert ca["matched_equal_prefix_budget"] == 6
    assert ca["retained_goal_success_at_matched_budget"] is True
    assert ca["removed_goal_success_at_matched_budget"] is False
    assert ca["noop_total_min"] == 7
    assert ca["noop_equals_removed_total"] is True
    assert ca["path_cycle_grid_consistent"] is True
    assert ca["star_matched_equal_prefix_budget"] is None
    assert ca["star_note"].strip()
    assert set(ca["per_graph"]) == {"path", "cycle", "star", "grid2x3"}
    assert ca["per_graph"]["path"]["retained_total_min"] == 6
    assert ca["per_graph"]["star"]["matched_equal_prefix_budget"] is None
    assert ca["per_graph"]["star"]["noop_total_min"] is None
    assert ca["per_graph"]["star"]["retained_post_goal_min"] is None
    cb = cec["family_B_resource_condensation"]
    assert cb["prefix_cost"] == 3
    assert cb["retained_prefix"] == ["gather_1", "condense_1", "disrupt_5"]
    assert cb["removed_prefix"] == ["gather_1", "condense_1", "disrupt_1"]
    assert cb["retained_post_goal_min"] == 4
    assert cb["removed_post_goal_min"] == 6
    assert cb["retained_total_min"] == 7
    assert cb["removed_total_min"] == 9
    assert cb["matched_equal_prefix_budget"] == 7
    assert cb["retained_goal_success_at_matched_budget"] is True
    assert cb["removed_goal_success_at_matched_budget"] is False
    assert cb["noop_total_min"] == 9
    assert cb["noop_equals_removed_total"] is True
    assert cb["all_four_graphs_consistent"] is True
    assert set(cb["per_graph"]) == {"path", "cycle", "star", "grid2x3"}
    for graph in ("path", "cycle", "star", "grid2x3"):
        raw_ec = con["by_graph"][graph]["equal_cost_control"]
        assert cb["per_graph"][graph]["retained_total_min"] == 7
        assert cb["per_graph"][graph]["removed_total_min"] == 9
        assert (
            cb["per_graph"][graph]["retained_post_goal_min"]
            == raw_ec["retained_post_goal_min"]
        )
        assert (
            cb["per_graph"][graph]["removed_post_goal_min"]
            == raw_ec["removed_post_goal_min"]
        )
    for graph in ("path", "cycle", "grid2x3"):
        assert ca["per_graph"][graph]["retained_total_min"] == 6
        assert ca["per_graph"][graph]["removed_total_min"] == 7

    # --- exact new raw hash and results summary new fields ---
    assert (
        hashlib.sha256((DATA / "raw.json").read_bytes()).hexdigest()
        == EXPECTED_RAW_SHA256
    )
    assert results["data_files"]["raw.json"] == EXPECTED_RAW_SHA256
    summary = results["summary"]
    assert summary["generational_organization"][
        "star_role_scaffold_adjacency_witness"
    ] == sw
    assert summary["generational_organization"]["intact_no_catalyze_grid"] == gg
    assert summary["resource_condensation"]["rule_summary"] == con["rule_summary"]
    assert summary["resource_condensation"]["organize_allowed_old_states"] == [
        0,
        1,
        2,
    ]
    assert summary["cross_family"]["equal_cost_control"] == cec
    gen_sum_ec = summary["generational_organization"]["by_graph"]["path"][
        "equal_cost_control"
    ]
    assert gen_sum_ec["prefix_cost"] == 2
    assert gen_sum_ec["retained_post_goal_min"] == 4
    assert gen_sum_ec["removed_post_goal_min"] == 5
    assert gen_sum_ec["retained_total_min"] == 6
    assert gen_sum_ec["removed_total_min"] == 7
    assert gen_sum_ec["matched_equal_prefix_budget"] == 6
    assert gen_sum_ec["retained_goal_success_at_matched_budget"] is True
    assert gen_sum_ec["removed_goal_success_at_matched_budget"] is False
    assert gen_sum_ec["noop_total_min"] == 7
    assert gen_sum_ec["noop_equals_removed_total"] is True
    con_sum_ec = summary["resource_condensation"]["by_graph"]["path"][
        "equal_cost_control"
    ]
    assert con_sum_ec["prefix_cost"] == 3
    assert con_sum_ec["retained_post_goal_min"] == 4
    assert con_sum_ec["removed_post_goal_min"] == 6
    assert con_sum_ec["retained_total_min"] == 7
    assert con_sum_ec["removed_total_min"] == 9
    assert con_sum_ec["matched_equal_prefix_budget"] == 7
    assert con_sum_ec["retained_goal_success_at_matched_budget"] is True
    assert con_sum_ec["removed_goal_success_at_matched_budget"] is False
    assert con_sum_ec["noop_total_min"] == 9
    assert con_sum_ec["noop_equals_removed_total"] is True


def test_checker_preservation_allows_discovery_note(monkeypatch):
    disc = check_stage1.DISCOVERY_REL
    assert disc == (
        ".pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md"
    )
    assert check_stage1._path_allowed(disc) is True
    assert check_stage1._path_allowed(
        "notes/autonomous_organization/dialectic/stage1/report.md"
    )
    # Only the exact discovery note is allowed under .pi; all other .pi paths
    # and prior tracked files outside the dialectic prefixes still fail.
    assert check_stage1._path_allowed(".pi/dialectic/state.json") is False
    assert (
        check_stage1._path_allowed(
            ".pi/dialectic/runs/other/discoveries/stage-1.md"
        )
        is False
    )
    assert (
        check_stage1._path_allowed(
            "experiments/autonomous_organization/autonomy_core.py"
        )
        is False
    )

    state = {"diff": "", "status": ""}

    class _Result:
        def __init__(self, stdout="", rc=0):
            self.returncode = rc
            self.stdout = stdout
            self.stderr = ""

    def fake_git(args):
        if args[0] == "rev-parse":
            return _Result("5277dc49\n")
        if args[0] == "diff":
            return _Result(state["diff"])
        if args[0] == "status":
            return _Result(state["status"])
        return _Result("")

    monkeypatch.setattr(check_stage1, "_git", fake_git)

    state["diff"] = (
        disc + "\nnotes/autonomous_organization/dialectic/stage1/report.md\n"
    )
    state["status"] = (
        f" M {disc}\n?? notes/autonomous_organization/dialectic/stage1/report.md\n"
    )
    errors = []
    check_stage1.check_preservation(errors)
    assert errors == []

    state["diff"] = ".pi/dialectic/state.json\n"
    state["status"] = " M .pi/dialectic/state.json\n"
    errors = []
    check_stage1.check_preservation(errors)
    assert "prior_tracked_changed:.pi/dialectic/state.json" in errors
    assert "unexpected_new_or_changed:.pi/dialectic/state.json" in errors

    state["diff"] = "experiments/autonomous_organization/autonomy_core.py\n"
    state["status"] = " M AGENTS.md\n"
    errors = []
    check_stage1.check_preservation(errors)
    assert (
        "prior_tracked_changed:experiments/autonomous_organization/autonomy_core.py"
        in errors
    )
    assert "unexpected_new_or_changed:AGENTS.md" in errors

    state["diff"] = ".pi/dialectic/runs/other/discoveries/stage-1.md\n"
    state["status"] = (
        "?? .pi/dialectic/runs/other/discoveries/stage-1.md\n"
    )
    errors = []
    check_stage1.check_preservation(errors)
    assert errors
