"""Contract tests for Necessary Fabric Stage 3."""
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

import adaptive_policy_synthesis  # noqa: E402
import stochastic_local  # noqa: E402
import infinite_boundary  # noqa: E402
import fabric_families  # noqa: E402
import verifier  # noqa: E402
import visualize  # noqa: E402

DATA = HERE / "data"


def _raw(): return json.loads((DATA / "raw.json").read_text())
def _results(): return json.loads((DATA / "results.json").read_text())


def test_adaptive_policy_synthesis_exact():
    raw = _raw()
    out = adaptive_policy_synthesis.build_study()
    assert out == raw["adaptive_policy_synthesis"]
    s = out["summary"]
    assert s["common_repair"]["common_word_possible"] is True
    assert s["noncollapsing"]["common_word_possible"] is False
    assert s["noncollapsing"]["adaptive_post_full_history_possible"] is True
    assert s["noncollapsing"]["adaptive_post_coarse_history_possible"] is False
    assert s["collapsing"]["adaptive_post_full_history_possible"] is False
    assert s["collapsing"]["adaptive_pre_and_post_full_history_possible"] is True
    assert s["collapsing"]["adaptive_pre_and_post_coarse_history_possible"] is False
    assert s["active_probe"]["common_word_possible"] is False
    assert s["active_probe"]["one_step_sensor_policy_possible"] is False
    assert s["active_probe"]["one_step_full_state_feedback_possible"] is True
    assert s["active_probe"]["adaptive_post_sensor_history_possible"] is True
    assert s["active_probe"]["adaptive_post_full_history_possible"] is True
    assert s["active_probe"]["adaptive_pre_and_post_sensor_history_possible"] is True


def test_stochastic_local_exact_probabilities():
    raw = _raw()
    out = stochastic_local.build_study()
    assert out == raw["stochastic_local"]
    w = out["worlds"]
    assert w["deterministic_repair"]["eventual_hitting_probability"] == "1"
    assert w["retry_repair"]["step_probabilities"] == {"1": "1/2", "2": "3/4", "4": "15/16"}
    assert w["retry_repair"]["eventual_hitting_probability"] == "1"
    assert w["risky_repair"]["eventual_hitting_probability"] == "1/2"
    assert w["risky_repair"]["positive_probability_recovery"] is True
    assert w["risky_repair"]["almost_sure_recovery"] is False
    n = w["noisy_decay"]
    assert n["failure_step_probabilities"] == {"1": "1/2", "2": "3/4", "4": "15/16"}
    assert n["active_survival_step_probabilities"] == {"1": "1/2", "2": "1/4", "4": "1/16"}
    assert n["eventual_failure_probability"] == "1"
    assert n["eventual_active_persistence_probability"] == "0"
    g = out["stochastic_growth"]
    assert g["prob_within_1_step"] == "0"
    assert g["word_probabilities"]["step1_then_step2"] == "1/4"
    assert g["word_probabilities"]["step1_twice"] == "0"
    assert g["pathwise_event_lower_bound"] == 2


def test_infinite_boundary_and_fabric_families():
    raw = _raw()
    ib = infinite_boundary.build_study()
    assert ib == raw["infinite_boundary"]
    assert len(ib["pairs"]) == 8
    for p in ib["pairs"]:
        B = p["observer_depth_bound_B"]
        assert p["m"] == B + 1
        assert p["traces_equal_up_to_B"] is True
        assert p["minimal_separating_word_length"] == B + 1
        assert p["witness_word"] == ["inc"] * (B + 1)
    assert "no uniform finite observation depth" in ib["for_all_B_statement"]
    ff = fabric_families.build_study()
    assert ff == raw["fabric_families"]
    fs = ff["family_summary"]
    assert fs["ring6"]["response"]["source0_delta"] == 6
    assert fs["path6"]["response"]["source0_delta"] == 4
    assert fs["grid2x3_bidir"]["response"]["source0_delta"] == 2
    assert fs["star6"]["response"]["hub_source_delta"] == 0
    assert fs["star6"]["response"]["leaf1_source_delta"] == 1
    assert fs["complete6"]["response"]["source0_delta"] == 0
    rows = ff["interface_scaling"]["rows"]
    assert [r["n"] for r in rows] == list(range(4, 11))
    assert all(r["restricted_equivalent"] and r["restricted_relation_size"] == 3 * r["n"] and r["restricted_formula_3n"] for r in rows)
    assert all((not r["full_equivalent"]) and r["full_relation_size"] == 4 and r["full_witness_word"] == ["short_forward"] for r in rows)
    assert all((not r["flag_equivalent"]) and r["flag_relation_size"] == 1 and r["flag_witness_word"] == [] for r in rows)
    assert all(r["min_actions"] == {"restricted_signals_only": None, "full_actions": 1, "flag_reading": 0} for r in rows)


def test_stage3_verifier_and_tamper_contract():
    raw = _raw(); results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, cats, failures = verifier.tamper_test(raw, results, DATA)
    assert probes >= 25 and len(cats) >= 6 and failures == []
    assert set(cats) == {"adaptive", "stochastic", "infinite", "fabric", "interface", "results"}
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    forbidden = {"core", "adaptive_policy_synthesis", "stochastic_local", "infinite_boundary", "fabric_families", "fabric_scaling", "run_all"}
    assert not (set(imports) & forbidden)


def test_stage3_visualizations():
    raw = _raw()
    out_dir = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "visualizations"
    res = visualize.check(DATA / "raw.json", out_dir)
    assert res["ok"] is True and res["errors"] == [] and res["svg_count"] == 3
    meta = json.loads((out_dir / "metadata.json").read_text())
    sv = meta["semantic_values"]
    assert sv["adaptive_policy_summary"] == raw["adaptive_policy_synthesis"]["summary"]
    assert sv["stochastic_worlds"] == raw["stochastic_local"]["worlds"]
    assert sv["infinite_boundary_pairs"] == raw["infinite_boundary"]["pairs"]
    assert sv["fabric_family_summary"] == raw["fabric_families"]["family_summary"]
    for p in out_dir.glob("*.svg"):
        txt = p.read_text()
        assert 'role="img"' in txt and "<title>" in txt and "<desc>" in txt and "aria-label" in txt
