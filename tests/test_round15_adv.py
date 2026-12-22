"""Tests for Round-15 Stage-C adversarial replication lane (``round15_adv``)."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round15_adv import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round15_adv"


@pytest.fixture(scope="session")
def results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_hashes(manifest, results):
    rp = LANE_DIR / "data" / "results.json"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha(rp)
    assert manifest["results_bytes"] == rp.stat().st_size
    assert manifest["lane"] == "round15_adv"
    assert manifest["command"] == "python3 -m experiments.round15_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round15_adv.py"
    required = {
        "experiments/round15_adv/__init__.py",
        "experiments/round15_adv/core.py",
        "experiments/round15_adv/run_all.py",
        "experiments/round15_adv/notes.md",
        "experiments/round15_adv/claims.tsv",
        "tests/test_round15_adv.py",
    }
    assert required <= set(manifest["source_sha256"])
    for rel, sha in manifest["source_sha256"].items():
        assert _sha(ROOT / rel) == sha, rel
    assert results["lane"] == "round15_adv"
    assert results["owner"] == "round15-homeostasis-adv"
    assert results["round"] == 15


def test_claims_tsv_schema():
    path = LANE_DIR / "claims.tsv"
    rows = list(csv.reader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t"))
    assert rows[0] == ["id", "claim", "status", "evidence", "source", "assumptions",
                       "strongest_objection", "owner", "round"]
    data = rows[1:]
    assert 12 <= len(data) <= 18
    canonical = {"proved", "independently reproduced", "numerically supported",
                 "conjectural", "refuted"}
    for r in data:
        assert len(r) == 9, r[0]
        assert r[2] in canonical, (r[0], r[2])
        assert r[7] == "round15-homeostasis-adv"
        assert r[8] == "15"


def test_ast_import_audit():
    audit = run_all._ast_import_audit()
    assert audit["passed"] is True
    assert audit["target_lane_imports"] == []
    assert audit["violations"] == []
    modules = {i["module"] for i in audit["imports"]}
    assert not any(m.startswith("experiments.round15_") and m != "experiments.round15_adv"
                   for m in modules)


def test_results_summary(results):
    s = results["summary"]
    assert s["total_mismatches"] == 0
    assert s["total_field_checks"] == s["total_matches"]
    assert s["total_field_checks"] >= 1700
    assert s["lanes_replicated"] + s["lanes_replicated_with_qualification"] == 12
    assert s["lanes_refuted"] == 0
    rep = results["replications"]
    a1 = rep["homeo_formalism"]
    assert a1["truth_table"]["admissible_models"] == 142
    assert a1["truth_table"]["implication_count"] == 21
    assert a1["truth_table"]["non_implication_count"] == 135
    assert a1["headline"]["invalid_covered"] == 32
    a2 = rep["rule54_thermostat"]
    assert a2["uptake"]["trials"] == 1040 and a2["uptake"]["raw_target"] == 1040
    assert a2["growth"]["checks"] == 255 and a2["growth"]["success"] == 255
    assert a2["component_deletion"]["deletions"] == 308
    assert a2["component_deletion"]["framed"] == 108
    assert a2["component_deletion"]["interior"] == 108
    assert a2["component_deletion"]["boundary"] == 0
    assert [r["final_order"] for r in a2["repeated_supply"]] == [32, 33, 32]
    a6 = rep["competitive_thermostat"]
    assert a6["uptake"] == {"trials": 1122, "success": 1122}
    assert a6["localized_refusal"]["safe_injections"] == 2541
    assert a6["localized_refusal"]["GROWTH"] == 2485
    assert a6["localized_refusal"]["REFUSAL_SAME"] == 0
    assert a6["localized_refusal"]["CAP"] == 0
    assert rep["panel_homeostasis"]["category_counts"] == {
        "non_regulating": 9, "persistent_only": 5, "unresolved/non_closure": 1}
    mc = rep["minimal_conditions"]
    assert mc["requisite_variety_totals"]["tables"] == 5050
    assert mc["requisite_variety_totals"]["regulator_tables"] == 2924
    assert mc["tau_histogram"] == {"1": 994, "2": 1792, "3": 138}
    assert mc["thermostat"]["valid_total"] == 4
    assert mc["thermostat"]["min_sensor"] == 2 and mc["thermostat"]["min_actions"] == 2
    assert mc["memory_necessity"]["memory2_valid"] == 8
    cyb = rep["cybernetic"]
    assert cyb["truth_table"] == {"admissible": 1020, "valid_implications": 36,
                                  "non_implications": 270}
    assert cyb["headline"] == {"entries": 44, "valid": 23, "invalid": 21, "covered": 21}
    assert cyb["rule54"]["uptake_trials"] == 286
    assert cyb["rule54"]["deletion_restored"] == 5
    be = rep["bench"]
    assert be["primitive_checks"] == 600 and be["conservation_checks"] == 1530
    assert be["fsm_two_step_checks"] == 216 and be["ring_replay_checks"] == 40
    assert be["panel_alt_checks"] == 11
    b1 = rep["regulatory_mechanisms"]
    assert b1["event_sparse_T2000"]["sparse"] == 31001
    assert b1["event_sparse_T2000"]["direct"] == 48000
    assert b1["event_sparse_T2000"]["injections"] == 1167
    b2 = rep["sustained_homeostasis"]
    assert b2["main"]["rows"] == 100001
    assert b2["main"]["recurrence_checks"] == 99951
    assert b2["main"]["mismatches"] == 0
    assert b2["main"]["target_rows"] == 34000
    assert b2["excess"]["intact_rows"] == 100001
    assert b2["excess"]["max_run"] == 3
    assert b2["excess"]["final_resources"] == 12
    for lane, by in results["field_crosscheck"]["by_lane"].items():
        assert by["mismatches"] == 0, lane
    assert results["field_crosscheck"]["total"] == s["total_field_checks"]
    assert results["checks"]["failed"] == 0


def test_construct_table_sha():
    info = core.construct_rule_table_info()
    assert info["entries"] == 16384
    assert info["rule_table_sha256"] == (
        "3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c"
    )
    assert info["output_counts"] == {"0": 8015, "1": 4785, "2": 1792, "3": 1792}


def test_requisite_variety_counts():
    scan = core.requisite_variety_and_good_regulator_scan()
    t = scan["totals"]
    assert t["tables"] == 5050
    assert t["empty_admissible"] == 2126
    assert t["regulator_tables"] == 2924
    assert t["good_partitions_total"] == 25185
    assert t["faithful_partitions_total"] == 5773
    assert t["good_but_not_faithful_partitions"] == 19412
    assert t["pairwise_compatible_but_joint_empty"] == 66
    assert scan["tau_histogram"] == {"1": 994, "2": 1792, "3": 138}


def test_lean_file_level(results):
    lean = results["replications"]["lean"]
    assert lean["imports"] == ["Contextual"]
    assert lean["public_theorems"] == 44
    assert lean["private_theorems"] == 12
    assert lean["private_defs"] == 2
    assert lean["sorry_ax_hits"] == 0
    assert results["field_crosscheck"]["by_lane"]["lean"]["mismatches"] == 0


def test_discrepancy_witness(results):
    d1 = next(d for d in results["discrepancies"] if d["id"] == "D1")
    w = d1["witness"]
    assert w["raw_cycle_keys_equal"] is True
    a2 = w["domain_seed_extended(A2)"]
    b3 = w["safe_M_catalog(B3)"]
    assert a2["framed_aligned_restored"] is True
    assert b3["framed_aligned_restored"] is False
    assert a2["component_index"] == 2 and b3["component_index"] == 2
    assert a2["component_cells"] == b3["component_cells"] == [4]
    assert a2["start_t"] != b3["start_t"]
    ids = [d["id"] for d in results["discrepancies"]]
    assert ids == ["D1", "D2", "D3", "D4"]


def test_claims_audit(results):
    audit = results["claims_audit"]
    assert audit["header_mismatches"] == []
    assert audit["column_mismatches"] == []
    assert audit["owner_mismatches"] == []
    assert audit["round_mismatches"] == []
    assert audit["total_rows"] == 179
    assert len(audit["files"]) == 11
    assert len(audit["noncanonical_statuses"]) == 8
    assert len(audit["unqualified_prohibited"]) == 1
    assert audit["universal_word_flags"] == []


def test_determinism_rerun(results):
    rerun = run_all.compute()
    assert rerun["summary"] == results["summary"]
    assert rerun["determinism"] == results["determinism"]
    assert rerun["verdict_ledger"] == results["verdict_ledger"]
