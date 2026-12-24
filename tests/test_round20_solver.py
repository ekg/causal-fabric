"""Tests for Round-20 lane ``round20_solver``."""

from __future__ import annotations

import ast
import copy
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_solver import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_solver"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = Path(__file__).resolve()


def _load():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


def test_schema_manifest_and_claim_ledger():
    res = _load()
    man = _manifest()
    assert res["lane"] == "round20_solver"
    assert res["owner"] == "round20-solver"
    assert res["round"] == 20
    assert res["prefix"] == "R20SOLV-"
    assert res["baseline_commit"] == "2fa96cc"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 5
    assert res["summary"]["claim_count"] == man["claim_count"] == 6
    assert man["claim_ids"] == ["R20SOLV-%02d" % i for i in range(1, 7)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0].startswith("R20SOLV-")
        assert cols[2].strip() != ""
        assert cols[7] == "round20-solver"
        assert cols[8] == "20"


def test_manifest_hashes_and_hygiene():
    man = _manifest()
    blob = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert man["results_bytes"] == len(blob)
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    assert str(TEST_PATH.relative_to(ROOT)) in man["source_sha256"]
    res = _load()
    assert res["command"] == "python3 -m experiments.round20_solver.run_all"
    assert res["test_command"] == "python3 -m pytest -q tests/test_round20_solver.py"
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "math",
                 "statistics", "decimal", "sympy", "networkx", "pandas"}
    for path in [LANE_DIR / "__init__.py", LANE_DIR / "core.py",
                 LANE_DIR / "sections.py", LANE_DIR / "run_all.py"]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail("float literal in %s" % path.name)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mod = ""
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                else:
                    mod = node.module or ""
                    names = [mod.split(".")[0]]
                for nm in names:
                    assert nm not in forbidden, (path.name, nm)
                    if nm == "experiments":
                        assert "round20_solver" in mod
                        assert "round19" not in mod
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        assert (LANE_DIR / name).exists(), name


def test_solver_small_cases_witnesses_and_negatives():
    infeasible = core.solve(sections.net_direct(3, [0, 1, 2], 2))
    assert infeasible["feasible"] is False
    nc = infeasible["negative_certificate"]
    assert nc["method"] == "exhaustive_normalized_message_function_enumeration"
    assert nc["independent_plain_check"]["executed"] is True
    assert nc["independent_plain_check"]["feasible_assignments"] == 0

    feasible = core.solve(sections.net_direct(3, [0, 1, 2], 3))
    assert feasible["feasible"] is True
    assert feasible["verification"]["passed"] is True
    assert feasible["min_cost"]["total_classes_root_edges"] == 3
    assert feasible["min_cost"]["total_communication_bit_ceiling"] == 2
    assert feasible["solution_count"] == 1
    assert feasible["all_edges_product"] == 3
    # Tampered witness is rejected by independent verifier.
    bad = copy.deepcopy(feasible["witness"])
    bad["edge_maps"]["e0"] = [0, 0, 0]
    assert core.verify_witness(sections.net_direct(3, [0, 1, 2], 3), bad)["passed"] is False


def test_metamorphic_helpers_directly():
    base = sections.net_broadcast(3, [0, 1, 1], [0, 0, 1], 2)
    assert core.solve(base)["feasible"] is False
    relaxed = core.relax_caps(base, {"e0": 3})
    assert core.solve(relaxed)["feasible"] is True
    r1 = core.solve(sections.net_direct(3, [0, 1, 2], 3))
    r2 = core.solve(core.relabel_network(sections.net_direct(3, [0, 1, 2], 3), [2, 0, 1]))
    assert r1["feasible"] == r2["feasible"]
    assert r1["min_cost"] == r2["min_cost"]
    assert r1["solution_count"] == r2["solution_count"]
    added = core.add_unused_edge(sections.net_direct(3, [0, 1, 2], 3), cap=2)
    r3 = core.solve(added)
    assert r3["feasible"] is True
    assert r3["root_product"] == r1["root_product"]
    assert r3["min_cost"]["total_classes_root_edges"] == r1["min_cost"]["total_classes_root_edges"] + 1
    assert r3["solution_count"] == r1["solution_count"] * 4


def test_comparison_and_unknown_caps():
    fc = _checks()["compare_round19_foundation_representative_instances"]
    assert fc["passed"] is True
    assert fc["cases_compared"] == 15
    assert fc["disagreements"] == []
    gc = _checks()["compare_round19_gap_declared_small_cases"]
    assert gc["passed"] is True
    assert gc["cases_compared"] == 6
    assert gc["disagreements"] == []
    assert len(gc["unknown_or_outside_independent_cap"]) >= 5
    assert gc["records"]["gap_minimal_structural_counterexample"]["our"]["solution_count_canonical"] == 1039
    assert gc["records"]["gap_minimal_structural_counterexample"]["our"]["min_product_all_edges"] == 8
    assert _checks()["explicit_witnesses_and_checkable_negatives"]["feasible_count"] == 8
    assert _checks()["explicit_witnesses_and_checkable_negatives"]["negative_count"] == 7


def test_metamorphic_and_special_semantics_recorded():
    mt = _checks()["metamorphic_tests"]
    assert mt["passed"] is True
    assert mt["results"]["all_ok"] is True
    for section in ("relabeling_invariance", "adding_unused_message_edge",
                    "cap_relaxation_monotonicity", "adding_optional_message_input",
                    "adding_constraint_monotonicity"):
        assert mt["results"][section]["all_ok"] is True, section
    assert mt["results"]["fanout_copy"]["ok"] is True
    sp = _checks()["identical_constants_repeated_labels_fanout"]
    assert sp["passed"] is True
    assert sp["pair_identical_non_discrete"]["solver_solution_count"] == 6
    assert sp["repeated_discrete_partitions"]["solution_count"] == 1
    assert sp["repeated_discrete_partitions"]["all_edges_product"] == 16
    assert sp["constants"]["solution_count"] == 1
    assert sp["repeated_labels"]["raw_to_canonical"]["canonical"] == [0, 0, 1, 1]
