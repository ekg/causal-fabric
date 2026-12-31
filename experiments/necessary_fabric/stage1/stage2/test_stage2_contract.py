"""Contract tests for Necessary Fabric Stage 2 (policy classes + scaling)."""
from __future__ import annotations
import ast
import copy
import json
import sys
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import policy_classes  # noqa: E402
import fabric_scaling  # noqa: E402
import verifier  # noqa: E402
import visualize  # noqa: E402

DATA = HERE / "data"


def _raw():
    return json.loads((DATA / "raw.json").read_text())


def _results():
    return json.loads((DATA / "results.json").read_text())


def test_policy_classes_exact():
    raw = _raw()
    out = policy_classes.build_study()
    assert out == raw["policy_classes"]
    summary = out["policy_class_summary"]
    assert summary["common_repair"]["common_word_possible"] is True
    assert summary["noncollapsing"] == {
        "common_word_possible": False,
        "state_feedback_possible": True,
        "observer_full_possible": True,
        "observer_site0_possible": True,
        "observer_coarse_possible": False,
        "hidden_label_possible": True,
    }
    assert summary["collapsing"] == {
        "common_word_possible": False,
        "state_feedback_possible": False,
        "observer_full_possible": False,
        "observer_site0_possible": False,
        "observer_coarse_possible": False,
        "hidden_label_possible": True,
    }
    assert out["worlds"]["common_repair"]["common_open_loop"]["repair_word"] == ["clear1"]
    assert out["worlds"]["noncollapsing"]["common_open_loop"]["repair_word"] is None
    assert out["lean_theorem"] == "state_feedback_policy_retains_distinction"


def test_fabric_scaling_formula_bfs_and_interface_ladder():
    raw = _raw()
    out = fabric_scaling.build_study()
    assert out == raw["fabric_scaling"]
    ring = {r["n"]: r for r in out["ring_scaling"]}
    assert ring[8]["source_sum_base"] == 28
    assert ring[8]["source_sum_shortcut"] == 16
    assert ring[8]["source_sum_delta"] == 12
    assert ring[8]["all_pairs_sum_base"] == 224
    assert ring[8]["all_pairs_sum_shortcut"] == 194
    assert ring[8]["all_pairs_sum_delta"] == 30
    assert ring[8]["bfs_source0_matches_formula"] is True
    assert ring[8]["bfs_all_pairs_matches_formula"] is True
    assert ring[64]["source_sum_delta"] == 992
    assert ring[64]["pair_0_target_delta"] == 31
    assert all(ring[n].get("bfs_source0_matches_formula") is True for n in (4, 6, 8, 10))
    star = {r["n"]: r for r in out["star_scaling"]}
    assert star[8]["hub_source_sum_delta"] == 0
    assert star[8]["leaf1_source_sum_delta"] == 1
    assert star[8]["diameter_shortcut"] == 2
    assert all(star[n]["bfs_matches_formula"] is True for n in (4, 6, 8, 10))
    iface = {r["n"]: r for r in out["interface_ladder"]}
    i8 = iface[8]
    assert i8["restricted_interface"]["equivalent"] is True
    assert i8["restricted_interface"]["relation_size"] == 24
    assert i8["full_interface"]["equivalent"] is False
    assert i8["full_interface"]["relation_size"] == 4
    assert i8["full_interface"]["witness_word"] == ["short_forward"]
    assert i8["flag_reading_interface"]["equivalent"] is False
    assert i8["flag_reading_interface"]["witness_word"] == []
    assert i8["min_actions_to_separate"] == {
        "restricted_signals_only": None,
        "full_actions": 1,
        "flag_reading": 0,
    }
    scope = out["asymptotic_scope"]
    assert "partial" in scope["disposition"].lower()
    assert "scoped" in scope["disposition"].lower()
    assert "all n" in scope["all_n_resource_lower_bound"]
    assert "open" in scope["infinite_state_or_history"].lower()


def test_stage2_verifier_and_tamper_contract():
    raw = _raw()
    results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, categories, failures = verifier.tamper_test(raw, results, DATA)
    assert probes >= 25
    assert len(categories) >= 5
    assert failures == []
    assert set(categories) == {
        "policy_classes",
        "policy_ring_scaling",
        "policy_star_scaling",
        "policy_interface",
        "policy_asymptotic",
        "policy_results",
    }
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    forbidden = {"core", "lane_d", "policy_classes", "fabric_scaling", "run_all"}
    assert not (set(imports) & forbidden)


def test_stage2_visualizations_accessibility_and_metadata():
    raw = _raw()
    out_dir = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "visualizations"
    res = visualize.check(DATA / "raw.json", out_dir)
    assert res["ok"] is True and res["errors"] == []
    assert res["svg_count"] == 3
    meta = json.loads((out_dir / "metadata.json").read_text())
    assert meta["semantic_values"]["policy_class_summary"] == raw["policy_classes"]["policy_class_summary"]
    assert meta["semantic_values"]["ring_scaling"] == raw["fabric_scaling"]["ring_scaling"]
    assert meta["semantic_values"]["star_scaling"] == raw["fabric_scaling"]["star_scaling"]
    assert meta["semantic_values"]["interface_ladder"] == raw["fabric_scaling"]["interface_ladder"]
    for p in out_dir.glob("*.svg"):
        txt = p.read_text()
        assert 'role="img"' in txt and "<title>" in txt and "<desc>" in txt and "aria-label" in txt
