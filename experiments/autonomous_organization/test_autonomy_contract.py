"""Contract tests for the autonomous-organization refocus study."""
from __future__ import annotations
import ast, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import autonomy_worlds, verifier, visualize  # noqa: E402

DATA = HERE / "data"
def _raw(): return json.loads((DATA / "raw.json").read_text())
def _results(): return json.loads((DATA / "results.json").read_text())


def test_autonomous_formation_and_cumulative_growth():
    raw = _raw(); out = autonomy_worlds.build_study()
    assert out == raw["study"]
    inv = out["topology_comparison"]["invariance_summary"]
    for key in ("all_intact_optimal_cost_5", "all_prevented_goal_unreachable",
                "all_removed_post_equals_initial", "all_removed_total_min_7",
                "all_at_budget5_intact_goal_true", "all_at_budget5_prevented_goal_false",
                "all_at_budget5_removed_goal_false", "all_first_role_intact_equal",
                "all_prevented_role_unreachable", "all_removed_first_role_total_equal",
                "all_single_site_goal_damages_recoverable_cost_1"):
        assert inv[key] is True, key
    assert inv["first_role_intact_value"] == 2
    assert inv["removed_first_role_total_value"] == 4
    p = out["topology_comparison"]["by_topology"]["path"]
    assert p["intact"]["optimal"]["min_events"] == 5
    assert p["intact"]["growth_trace"]["strictly_cumulative"] is True
    counts_seq = [s["scaffold"] + s["role"] for s in p["intact"]["growth_trace"]["steps"]]
    assert counts_seq == [0, 1, 2, 3, 4, 5]
    assert p["intact"]["all_single_site_goal_damages_recoverable"] is True
    assert p["intact"]["max_repair_cost"] == 1
    assert p["prevented"]["optimal"]["reachable"] is False
    assert p["removed"]["post_equals_intact_initial"] is True
    assert p["removed"]["total_min_events_from_start"] == 7
    assert p["removed"]["at_matched_budget_remaining"]["goal_reached"] is False
    for topo in ("path", "cycle", "star", "grid2x3"):
        t = out["topology_comparison"]["by_topology"][topo]
        assert t["intact"]["optimal"]["min_events"] == 5
        assert t["prevented"]["optimal"]["reachable"] is False
        assert t["removed"]["total_min_events_from_start"] == 7
        assert t["causal_enablement"]["first_role_intact"]["min_events"] == 2
        assert t["causal_enablement"]["first_role_prevented"]["reachable"] is False
        assert t["causal_enablement"]["first_role_removed_total_min"] == 4


def test_rule_variants_representation_and_scale():
    raw = _raw(); out = raw["study"]
    rv = out["rule_variants_path6_and_grid"]
    assert rv["path_threshold1_prevented"]["goal_reachable"] is True
    assert rv["path_threshold1_prevented"]["goal_min_events"] == 5
    assert rv["path_threshold3_intact"]["goal_reachable"] is False
    assert rv["grid_threshold3_intact_three_raw"]["goal_reachable"] is True
    assert rv["grid_threshold3_intact_three_raw"]["goal_min_events"] == 5
    assert rv["grid_threshold3_prevented"]["goal_reachable"] is False
    assert rv["path_no_grow_intact"]["goal_reachable"] is False
    assert rv["path_no_grow_intact"]["max_scaffold"] == 1
    assert rv["path_role_scaffold_only_intact"]["goal_reachable"] is True
    assert rv["path_role_scaffold_only_intact"]["goal_min_events"] == 6
    assert rv["path_role_direct_raw_prevented"]["first_role"]["min_events"] == 1
    assert rv["path_role_direct_raw_prevented"]["max_profile"]["goal_reachable"] is False
    rep = out["representation_variant"]
    assert rep["canonical_min_events"] == rep["symbolic_min_events"] == 5
    assert rep["witnesses_equal"] is True
    assert rep["representation_invariant_min_cost"] is True
    sc = out["scale_study"]
    assert sc["checks_total"] == 189 and sc["all_schedules_optimal"] is True
    assert sc["exact_n6_all_match"] is True
    assert sc["exact_n6_bfs_checks"][-1]["min_events"] == 5


def test_autonomy_verifier_and_visualizations():
    raw = _raw(); res = _results()
    assert verifier.validate(raw, res, DATA) == []
    probes, cats, failures = verifier.tamper_test(raw, res, DATA)
    assert probes >= 25 and len(cats) >= 5 and failures == []
    assert set(cats) == {"autonomy_topology", "autonomy_rules", "autonomy_representation", "autonomy_scale", "results"}
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): imports.extend(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module: imports.append(n.module)
    assert not (set(imports) & {"autonomy_core", "autonomy_worlds", "run_all"})
    out_dir = ROOT / "notes" / "autonomous_organization" / "visualizations"
    vr = visualize.check(DATA / "raw.json", out_dir)
    assert vr["ok"] is True and vr["errors"] == [] and vr["svg_count"] == 3
    meta = json.loads((out_dir / "metadata.json").read_text())
    sv = meta["semantic_values"]
    assert sv["topology_invariance"] == raw["study"]["topology_comparison"]["invariance_summary"]
    assert sv["representation_variant"] == raw["study"]["representation_variant"]
    assert sv["scale_summary"] == {
        "checks_total": raw["study"]["scale_study"]["checks_total"],
        "all_schedules_optimal": raw["study"]["scale_study"]["all_schedules_optimal"],
        "exact_n6_all_match": raw["study"]["scale_study"]["exact_n6_all_match"],
    }
    for p in out_dir.glob("*.svg"):
        t = p.read_text()
        assert 'role="img"' in t and "<title>" in t and "<desc>" in t and "aria-label" in t
