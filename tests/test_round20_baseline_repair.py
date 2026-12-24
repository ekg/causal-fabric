"""Tests for Round-20 lane ``round20_baseline_repair``."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_baseline_repair import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_baseline_repair"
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
    assert res["lane"] == "round20_baseline_repair"
    assert res["owner"] == "round20-baseline-repair"
    assert res["round"] == 20
    assert res["prefix"] == "R20BASE-"
    assert res["baseline_commit"] == "2fa96cc"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 4
    assert res["summary"]["claim_count"] == man["claim_count"] == 9
    assert man["claim_ids"] == ["R20BASE-%02d" % i for i in range(1, 10)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    statuses = set()
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header), ln[:80]
        assert cols[0].startswith("R20BASE-")
        assert cols[2].strip() != ""
        assert cols[7] == "round20-baseline-repair"
        assert cols[8] == "20"
        statuses.add(cols[2])
    assert "refuted" in statuses  # historical ledger row preserved


def test_manifest_hashes():
    man = _manifest()
    blob = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert man["results_bytes"] == len(blob)
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    assert str(TEST_PATH.relative_to(ROOT)) in man["source_sha256"]
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv", "historical_ledger.md"):
        assert (LANE_DIR / name).exists(), name


def test_runner_commands_and_hygiene():
    res = _load()
    assert res["command"] == "python3 -m experiments.round20_baseline_repair.run_all"
    assert res["test_command"] == "python3 -m pytest -q tests/test_round20_baseline_repair.py"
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
                        assert "round20_baseline_repair" in mod
                        assert "round19" not in mod


def test_witness_and_recorded_numbers():
    w = core.verify_witness(sections.WITNESS, n=4)
    assert w["product"] == 2048
    assert w["class_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert w["all_pairwise_injective"] is True
    assert all(v == 4 for v in w["pairwise_meet_class_counts"].values())
    assert w["self_injective"] == [False, False, False, True, True, True, True]
    c = _checks()
    assert c["witness_and_exhaustive_multiset_scan"]["multiset_scan"]["min_product"] == 2048
    assert c["witness_and_exhaustive_multiset_scan"]["multiset_scan"]["combinations_total"] == 116280
    assert c["witness_and_exhaustive_multiset_scan"]["distinct_only_scan"]["min_product"] == 2916
    cc = c["collision_r4_and_ceiling_bit_comparison"]
    assert cc["collision_min_table"]["min_collisions"] == {"1": 6, "2": 2, "3": 1, "4": 0}
    assert cc["collision_bound"]["prod_q_squared_lower_bound_exact"] == 2 ** 22
    assert cc["collision_bound"]["product_lower_bound"] == 2048
    assert cc["r4_star_q_1_to_4"]["min_product"] == 1458
    assert cc["r4_star_q_2_to_4"]["min_product"] == 1458
    assert cc["combined_bound_product"] == 2048
    assert cc["combined_delta_bits_zero"] is True
    assert cc["ceiling_bit_comparison"]["convention_B_fixed_length_ceiling_bits_per_edge"]["witness_ceiling_bit_sum"] == 11
    assert cc["ceiling_bit_comparison"]["convention_B_fixed_length_ceiling_bits_per_edge"]["r4_star_optimal_profile_ceiling_bit_sum"] == 13
    assert cc["ceiling_bit_comparison"]["convention_A_exact_log_product"]["exact_interval"]["interval_verified"] is True


def test_scan_inventory_and_historical_ledger():
    sc = _checks()["repo_reflexive_clique_qmin_scan_inventory"]
    assert sc["passed"] is True
    assert sc["baseline_commit"] == "2fa96cc"
    assert sc["inventory_count"] >= 20
    assert set(sections.ROOT_DOC_PATHS).issubset(set(sc["paths"]))
    assert set(sc["paths"]) == set(sc["baseline_file_sha256"])
    verdicts = sc["verdict_counts"]
    for key in ("stale_root_doc", "arithmetic_typo", "latent_unreachable_q_ge_2",
                "reviewed_distinct_only_stat", "repaired_ok"):
        assert verdicts.get(key, 0) >= 1, key
    hist = _checks()["historical_refuted_claims_ledger"]
    assert hist["passed"] is True
    assert hist["entries"][0]["status"] == "refuted_for_standard_message_model"
    assert (LANE_DIR / "historical_ledger.md").exists()
    text = (LANE_DIR / "historical_ledger.md").read_text(encoding="utf-8")
    assert "2048" in text and "2916" in text and "4·3^6" in text


def test_core_exact_arithmetic_helpers():
    assert core.ceil_log2_int(1) == 0
    assert core.ceil_log2_int(2) == 1
    assert core.ceil_log2_int(3) == 2
    assert core.ceil_log2_int(4) == 2
    assert core.ceiling_bit_sum(sections.WITNESS) == 11
    assert core.pairwise_injective((0, 0, 1, 1), (0, 1, 0, 1)) is True
    assert core.pairwise_injective((0, 0, 1, 1), (0, 0, 1, 1)) is False
    assert core.pairwise_injective((0, 1, 2, 3), (0, 1, 2, 3)) is True
