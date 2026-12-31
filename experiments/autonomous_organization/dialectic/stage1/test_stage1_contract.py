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

import cross_family  # noqa: E402
import generational_organization  # noqa: E402
import resource_condensation  # noqa: E402
import run_all  # noqa: E402
import verifier  # noqa: E402
import visualize  # noqa: E402

DATA = HERE / "data"
VIZ = ROOT / "notes" / "autonomous_organization" / "dialectic" / "stage1" / "visualizations"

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
    assert len(categories) >= 5
    assert failures == []
    assert {
        "generational_topology",
        "generational_rule_scale",
        "condensation_topology",
        "condensation_rule_scale",
        "cross_family",
        "results",
        "results_hash",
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
    assert meta["key_values"]["generational_organization"]["path_intact_min_events"] == 5
    assert meta["key_values"]["resource_condensation"]["path_intact_min_events"] == 6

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
