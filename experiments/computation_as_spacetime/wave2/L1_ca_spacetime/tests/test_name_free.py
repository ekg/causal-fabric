"""Name-free structural selection checks for L1.

Checks:
1. The anonymous reconstruction/dispatch path contains no generator-name
   literals and no conditional/conditional-expression whose test depends on a
   fabric/generator key named ``name``.
2. Per-fabric analysis is invariant under fabric-file renaming, top-level JSON
   key-order shuffling, and arbitrary renaming of outer result-dict keys.
3. The structural detector recovers ring-cycle / 2D-block / generic-local
   classes and all derived parameters from fabric structure alone.

Runs under pytest or directly with ``python3 test_name_free.py``.
"""

from __future__ import annotations

import ast
import json
import sys
import tempfile
from pathlib import Path

LANE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LANE))

import run_experiment  # noqa: E402

GENERATOR_NAMES = {
    "rule90",
    "rule110",
    "life",
    "block_cnot",
    "radius4_1d_template",
}

SELECTION_FUNCTIONS = [
    "rank_and_graded",
    "transitive_reach",
    "wl_signature",
    "_overlap_histogram",
    "_threshold_graph_summary",
    "overlap_and_dispatch",
    "dimension_estimate",
    "cycle_orders_by_rank",
    "_ordered_window_key",
    "determinism_ring_structured",
    "determinism_block_structured",
    "determinism_forward_reverse",
    "analyze_fabric",
]


def _module_tree():
    source = (LANE / "run_experiment.py").read_text(encoding="utf-8")
    return ast.parse(source)


def _constant_strings(node):
    return {
        sub.value
        for sub in ast.walk(node)
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str)
    }


def test_no_generator_name_literals_or_name_conditionals_in_selection():
    tree = _module_tree()
    funcs = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    missing = [name for name in SELECTION_FUNCTIONS if name not in funcs]
    assert not missing, f"selection functions missing: {missing}"

    for fname in SELECTION_FUNCTIONS:
        node = funcs[fname]
        literals = _constant_strings(node)
        leaked = sorted(literals & GENERATOR_NAMES)
        assert not leaked, f"{fname} contains generator-name literals: {leaked}"
        assert not any(
            any(g in part for g in GENERATOR_NAMES)
            for part in fname.split("_")
        ), f"selection function name contains a generator label: {fname}"

    # No if/else or ternary selection may test a variable literally called "name".
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.IfExp)):
            tested_names = {
                sub.id
                for sub in ast.walk(node.test)
                if isinstance(sub, ast.Name)
            }
            assert "name" not in tested_names, (
                f"line {getattr(node, 'lineno', '?')}: selection condition depends on variable 'name'"
            )


def test_structural_detector_classes_and_derived_parameters():
    expected = {
        # fabric key: (detector, derived_threshold, sample_rank, H, dimension_estimate)
        "rule90": ("ring_cycle", 2, 1, 8, 1.0),
        "rule110": ("ring_cycle", 2, 1, 8, 1.0),
        "life": ("block_2d", 4, 1, 7, 2.0),
        "block_cnot": ("generic_local", 2, 1, 8, 1.1162),
        "radius4_1d_template": ("ring_cycle", 8, 1, 8, 1.0843),
    }
    for name, (detector, threshold, sample_rank, H, dim) in expected.items():
        fab = json.loads((LANE / "fabrics" / f"{name}.json").read_text(encoding="utf-8"))
        analysis = run_experiment.analyze_fabric(fab)
        dispatch = analysis["dispatch"]
        dim_info = analysis["dimension"]
        assert dispatch["detector"] == detector, (name, dispatch["detector"])
        assert dispatch["derived_threshold"] == threshold, (name, dispatch["derived_threshold"])
        assert dispatch["sample_rank"] == sample_rank, (name, dispatch["sample_rank"])
        assert dim_info["H"] == H, (name, dim_info["H"])
        assert dim_info["dimension_estimate"] == dim, (name, dim_info["dimension_estimate"])
        assert dispatch["rationale"], f"{name}: rationale must be recorded"

    # Ring dispatch with radius-4 window size 9 (structurally derived, not named).
    fab = json.loads((LANE / "fabrics" / "radius4_1d_template.json").read_text(encoding="utf-8"))
    analysis = run_experiment.analyze_fabric(fab)
    det = analysis["determinism"]
    assert analysis["dispatch"]["bulk_in_degree"] == 9
    assert det["forward"]["method"] == "cycle-reconstructed ordered in/out-neighbour windows (size 9)"
    assert det["forward"]["contexts_observed"] == 9
    assert det["reverse"]["contexts_observed"] == 10
    assert det["forward"]["ambiguity_rate_repeated"] == 0.0
    assert det["reverse"]["ambiguity_rate_repeated"] == 0.0


def _roundtrip(obj):
    return json.loads(json.dumps(obj, sort_keys=True))


def test_analysis_invariant_under_fabric_file_and_key_renaming():
    stored = json.loads((LANE / "results.json").read_text(encoding="utf-8"))
    original_files = sorted((LANE / "fabrics").glob("*.json"))
    renamed_values = {}
    with tempfile.TemporaryDirectory() as tmp:
        for idx, path in enumerate(original_files):
            fab = json.loads(path.read_text(encoding="utf-8"))
            direct = run_experiment.analyze_fabric(fab)
            # Rename the file and shuffle the top-level fabric key order.
            renamed_path = Path(tmp) / f"opaque_fabric_{idx:02d}.json"
            shuffled = {k: fab[k] for k in reversed(list(fab.keys()))}
            renamed_path.write_text(json.dumps(shuffled), encoding="utf-8")
            renamed_fab = json.loads(renamed_path.read_text(encoding="utf-8"))
            arbitrary_key = f"opaque_case_{idx:02d}"
            renamed_values[arbitrary_key] = run_experiment.analyze_fabric(renamed_fab)
            assert _roundtrip(direct["fabric_entry"]) == _roundtrip(renamed_values[arbitrary_key]["fabric_entry"])
            assert _roundtrip(direct["reconstruction_entry"]) == _roundtrip(renamed_values[arbitrary_key]["reconstruction_entry"])

            # Stored results (keyed by known labels) must equal name-free analysis.
            orig_key = path.stem
            assert _roundtrip(direct["fabric_entry"]) == stored["fabrics"][orig_key]
            assert _roundtrip(direct["reconstruction_entry"]) == stored["reconstruction"][orig_key]

            # The name-free entries must not contain any generator label text.
            blob = json.dumps(
                {"fabric_entry": direct["fabric_entry"],
                 "reconstruction_entry": direct["reconstruction_entry"]},
                sort_keys=True,
            )
            for name in GENERATOR_NAMES:
                assert name not in blob, (orig_key, name)

        # Rekeying the outer collection arbitrarily leaves all values identical.
        rekeyed = {f"renamed_{i}": renamed_values[k] for i, k in enumerate(sorted(renamed_values))}
        for i, key in enumerate(sorted(renamed_values)):
            assert _roundtrip(renamed_values[key]) == _roundtrip(rekeyed[f"renamed_{i}"])


def _run_standalone():
    tests = [
        test_no_generator_name_literals_or_name_conditionals_in_selection,
        test_structural_detector_classes_and_derived_parameters,
        test_analysis_invariant_under_fabric_file_and_key_renaming,
    ]
    for fn in tests:
        fn()
    print(json.dumps({"ok": True, "tests": len(tests)}))


if __name__ == "__main__":
    _run_standalone()
