"""Contract tests for Necessary Fabric Stage 4."""
from __future__ import annotations
import ast, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import stochastic_pomdp, infinite_site_uniformity, fabric_response_law, verifier, visualize  # noqa: E402

DATA = HERE / "data"
def _raw(): return json.loads((DATA / "raw.json").read_text())
def _results(): return json.loads((DATA / "results.json").read_text())


def test_stochastic_pomdp_exact():
    raw = _raw()
    out = stochastic_pomdp.build_study()
    assert out == raw["stochastic_pomdp"]
    w = out["worlds"]
    assert [r["optimal_success_probability"] for r in w["deterministic_probe"]["horizon_values"]] == ["1/2", "1/2", "1", "1", "1"]
    assert [r["optimal_success_probability"] for r in w["noisy_probe_p1_4"]["horizon_values"]] == ["1/2", "1/2", "3/4", "3/4", "27/32"]
    assert [r["optimal_success_probability"] for r in w["noisy_probe_p1_2"]["horizon_values"]] == ["1/2", "1/2", "1/2", "1/2", "1/2"]
    pre = out["pre_memory_comparison_p1_4"]
    assert [(r["horizon"], r["no_pre_memory_success"], r["with_pre_memory_success"], r["pre_memory_strictly_better"]) for r in pre] == [
        (2, "3/4", "1", True), (3, "3/4", "1", True), (4, "27/32", "1", True)
    ]


def test_infinite_site_uniformity_and_fabric_response_law():
    raw = _raw()
    isu = infinite_site_uniformity.build_study()
    assert isu == raw["infinite_site_uniformity"]
    assert [r["n"] for r in isu["line_repair_rows"]] == list(range(2, 13))
    assert all(r["min_repair_events"] == r["n"] - 1 and r["formula_n_minus_1"] is True for r in isu["line_repair_rows"])
    assert all(r["min_repair_word"] == list(range(r["n"] - 1)) for r in isu["line_repair_rows"])
    assert "no single finite uniform repair budget" in isu["no_uniform_budget_statement"].lower()
    frl = fabric_response_law.build_study()
    assert frl == raw["fabric_response_law"]
    ex = frl["exhaustive_small_graphs"]
    assert ex["eccentricity_le_2_source_cases"] == 8292
    assert ex["source_target_checks"] == 24772
    assert ex["violations"] == [] and ex["violation_count"] == 0 and ex["max_observed_delta"] == 1
    assert ex["graphs_per_n"] == [{"n": 2, "directed_edges": 2, "graphs": 4}, {"n": 3, "directed_edges": 6, "graphs": 64}, {"n": 4, "directed_edges": 12, "graphs": 4096}]
    cx = frl["eccentricity_gt_2_counterexamples"]
    assert cx["ring6_shortcut_0_to_3"]["source_sum_delta"] == 6
    assert cx["ring8_shortcut_0_to_4"]["source_sum_delta"] == 12
    assert cx["path6_shortcut_0_to_5"]["source_sum_delta"] == 4
    assert cx["path6_shortcut_0_to_5"]["new_distances"] == [0, 1, 2, 3, 4, 1]


def test_stage4_verifier_and_tamper_contract():
    raw = _raw(); res = _results()
    assert verifier.validate(raw, res, DATA) == []
    probes, cats, failures = verifier.tamper_test(raw, res, DATA)
    assert probes >= 20 and failures == [] and len(cats) >= 4
    assert set(cats) == {"pomdp", "infinite_site", "fabric_law", "results"}
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): imports.extend(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module: imports.append(n.module)
    assert not (set(imports) & {"stochastic_pomdp", "infinite_site_uniformity", "fabric_response_law", "run_all"})


def test_stage4_visualizations():
    raw = _raw()
    out_dir = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "stage4" / "visualizations"
    res = visualize.check(DATA / "raw.json", out_dir)
    assert res["ok"] is True and res["errors"] == [] and res["svg_count"] == 3
    meta = json.loads((out_dir / "metadata.json").read_text())
    sv = meta["semantic_values"]
    assert sv["pomdp_worlds"] == raw["stochastic_pomdp"]["worlds"]
    assert sv["pomdp_pre_memory"] == raw["stochastic_pomdp"]["pre_memory_comparison_p1_4"]
    assert sv["infinite_site_rows"] == raw["infinite_site_uniformity"]["line_repair_rows"]
    assert sv["fabric_law_exhaustive"] == raw["fabric_response_law"]["exhaustive_small_graphs"]
    for p in out_dir.glob("*.svg"):
        t = p.read_text()
        assert 'role="img"' in t and "<title>" in t and "<desc>" in t and "aria-label" in t
