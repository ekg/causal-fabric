"""Contract tests for Necessary Fabric Stage 5."""
from __future__ import annotations
import ast, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import infinite_horizon_pomdp, shortcut_response_formula, infinite_site_limit, verifier, visualize  # noqa: E402

DATA = HERE / "data"
def _raw(): return json.loads((DATA / "raw.json").read_text())
def _results(): return json.loads((DATA / "results.json").read_text())


def test_infinite_horizon_pomdp_plateau_and_majority():
    raw = _raw(); out = infinite_horizon_pomdp.build_study()
    assert out == raw["infinite_horizon_pomdp"]
    pe = out["plateau_explanation"]
    assert pe["one_probe_then_repair_success"] == "3/4"
    assert pe["two_probe_bayes_then_repair_success"] == "3/4"
    assert pe["three_probe_majority_then_repair_success"] == "27/32"
    rows = out["majority_probe_values_p1_4"]
    assert [r["probe_count"] for r in rows] == [1, 3, 5, 7, 9, 11, 15]
    assert rows[0]["success_probability"] == "3/4"
    assert rows[1]["success_probability"] == "27/32"
    assert rows[-1]["success_probability"] == "131895783/134217728"
    assert out["majority_limit"]["infinite_horizon_supremum"] == {"p1_4": "1", "p1_2": "1/2", "p3_4": "1", "p0": "1"}
    assert out["pre_memory_infinite"]["with_pre_memory"] == {"p1_4": "1", "p1_2": "1"}
    assert out["pre_memory_infinite"]["without_pre_memory_limit"] == {"p1_4": "1", "p1_2": "1/2"}


def test_shortcut_formula_and_infinite_site_limit():
    raw = _raw()
    sf = shortcut_response_formula.build_study()
    assert sf == raw["shortcut_response_formula"]
    ex = sf["exhaustive_checks"]
    assert ex["source_target_checks"] == 49544
    assert ex["vertex_distance_checks"] == 197776
    assert ex["violation_count"] == 0 and ex["violations"] == []
    assert ex["max_delta_n_le_4"] == 2
    st = sf["structured_families"]
    assert st["ring6_0_3"]["delta"] == 6 and st["ring8_0_4"]["delta"] == 12
    assert st["path6_0_5"]["delta"] == 4 and st["star6_1_2"]["delta"] == 1
    assert all(st[k]["formula_matches"] is True for k in st)
    isl = infinite_site_limit.build_study()
    assert isl == raw["infinite_site_limit"]
    rows = isl["finite_line_rows"]
    assert [r["n"] for r in rows] == list(range(1, 15))
    assert all(r["min_events_to_far_role"] == r["n"] - 1 and r["formula"] for r in rows)
    sym = isl["infinite_limit"]["symbolic_properties"]
    assert "For every k" in sym["each_target_reachable"]
    assert "no finite word" in sym["no_single_finite_word_activates_all"].lower()
    assert "every B" in sym["no_uniform_finite_budget"]


def test_verifier_and_tamper_contract():
    raw = _raw(); res = _results()
    assert verifier.validate(raw, res, DATA) == []
    probes, cats, failures = verifier.tamper_test(raw, res, DATA)
    assert probes >= 20 and failures == [] and len(cats) >= 4
    assert set(cats) == {"pomdp_infinite", "shortcut_formula", "infinite_site", "results"}
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): imports.extend(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module: imports.append(n.module)
    assert not (set(imports) & {"infinite_horizon_pomdp", "shortcut_response_formula", "infinite_site_limit", "run_all"})


def test_visualizations():
    raw = _raw()
    out_dir = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "stage4" / "stage5" / "visualizations"
    res = visualize.check(DATA / "raw.json", out_dir)
    assert res["ok"] is True and res["errors"] == [] and res["svg_count"] == 3
    meta = json.loads((out_dir / "metadata.json").read_text())
    sv = meta["semantic_values"]
    assert sv["pomdp_plateau"] == raw["infinite_horizon_pomdp"]["plateau_explanation"]
    assert sv["pomdp_majority"] == raw["infinite_horizon_pomdp"]["majority_probe_values_p1_4"]
    assert sv["shortcut_formula_exhaustive"] == raw["shortcut_response_formula"]["exhaustive_checks"]
    assert sv["infinite_site_rows"] == raw["infinite_site_limit"]["finite_line_rows"]
    for p in out_dir.glob("*.svg"):
        t = p.read_text()
        assert 'role="img"' in t and "<title>" in t and "<desc>" in t and "aria-label" in t
