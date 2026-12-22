"""Tests for Round-14 lane C1 (``org-adv``) fresh replication and attack."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round14_adv import core, run_all, targets

REPO_ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = REPO_ROOT / "experiments" / "round14_adv"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
NOTES_PATH = LANE_DIR / "notes.md"


def _load_results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def test_core_primitives_and_conventions():
    rules = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 60, 102, 232]
    bad = 0
    checks = 0
    for rule in rules:
        for n in range(1, 7):
            for x in range(1 << n):
                checks += 1
                if core.ring_step(x, rule, n) != core.naive_ring_step(x, rule, n):
                    bad += 1
                lp, rp = x & 1, (x >> (n - 1)) & 1
                if core.line_step(x, rule, n, lp, rp) != core.naive_line_step(x, rule, n, lp, rp):
                    bad += 1
    assert checks == 1890
    assert bad == 0
    cert = core.pure_shift_certificate(110, "00010011011111")
    assert cert["pure_shift"] is True
    assert (cert["s"], cert["signed_s"], cert["L"]) == (10, -4, 7)
    cert54 = core.pure_shift_certificate(54, "00010111")
    assert (cert54["s"], cert54["signed_s"], cert54["L"]) == (5, -3, 8)
    assert core.pure_shift_certificate(54, "0001")["pure_shift"] is False
    assert core.shift_int(0b1100, 1, 4) == 0b1001


def test_ast_audit_no_target_imports():
    audit = targets.ast_audit(LANE_DIR)
    assert audit["only_stdlib_and_self"] is True
    assert audit["violations"] == []
    assert audit["files_audited"]
    # every recorded import is stdlib or this lane itself
    for entry in audit["imports"]:
        mod = entry["module"]
        assert mod == "experiments" or mod.startswith("experiments.round14_adv") or entry["allowed"]


def test_results_schema_verdicts_and_key_replications():
    res = _load_results()
    assert res["lane"] == "round14_adv"
    assert res["owner"] == "round14-org-adv"
    assert res["round"] == 14
    assert res["target_ast_audit"]["only_stdlib_and_self"] is True
    assert res["counts"]["ast_import_violations"] == 0
    counts = res["counts"]
    assert counts["target_lanes_parsed"] == 10
    assert counts["checks_total"] == 1086
    assert counts["matched_total"] == 1083
    assert counts["mismatched_total"] == 3
    assert counts["verdict_totals"] == {
        "replicated": 1065,
        "replicated_with_qualification": 19,
        "refuted": 0,
        "underdetermined": 2,
    }
    checks = {c["id"]: c for c in res["field_checks"]}
    mismatched = [c for c in res["field_checks"] if not c["match"]]
    assert len(mismatched) == 3
    assert all(c["verdict"] in ("underdetermined", "replicated_with_qualification") for c in mismatched)
    assert {c["id"] for c in mismatched if c["verdict"] == "underdetermined"} == {
        "A1.R90.TRAJECTORY_SHA",
        "A1.R184.TRAJECTORY_SHA",
    }
    assert all(c["verdict"] != "refuted" for c in res["field_checks"])
    # spot key replications
    assert checks["A1.TT.MODELS_TOTAL"]["computed"] == 128
    assert checks["A1.TT.IMPLICATION_COUNT"]["computed"] == 8
    assert checks["A2.ORG.COMMITTED.CLOSED_SETS"]["computed"] == 1879
    assert checks["A2.ORG.COMMITTED.MIN_CORE_SIZES"]["computed"] == [9, 17]
    assert checks["A3.CENSUS.TOTAL_ORBITS"]["computed"] == 5481
    assert checks["A3.SPECIES.ALL_REPLAYED"]["computed"] == 28
    assert checks["A4.CENSUS.TOTAL_WORDS"]["computed"] == 389712
    assert checks["A4.CENSUS.TOTAL_CANDIDATES"]["computed"] == 5474
    assert checks["A4.SPECIES.MOLECULE_REPLAY_OK"]["computed"] == 81
    assert checks["B1.R54.SCAN_RESTORED_CELLS"]["computed"] == [39, 41, 43]
    assert checks["B1.GLIDER.BASELINE_COUNTS"]["computed"] == {"spreading": 7, "annihilates": 1}
    assert checks["B2.CONSTRUCT.BASE_HASH"]["computed"] == checks["B2.CONSTRUCT.BASE_HASH"]["reported"]
    assert checks["B2.ALL256.ONE_STEP_RULES"]["computed"] == [
        18, 26, 50, 58, 82, 90, 114, 122, 146, 154, 178, 186, 210, 218, 242, 250
    ]
    assert checks["B3.SUS.PCELL.DIGEST"]["computed"] == checks["B3.SUS.PCELL.DIGEST"]["reported"]
    assert checks["B3.HUNT.GROWTH.SUCCESS"]["computed"] == 255
    assert checks["B4.TT.MODELS_AFTER_AXIOMS"]["computed"] == 1728
    assert checks["B4.TT.IMPLICATION_COUNT"]["computed"] == 54
    assert checks["B4.PANEL.CAT_COUNTS"]["computed"] == {
        "vacuous": 2, "algebraic_only": 9, "dynamically_closed_no_maintenance": 3
    }
    assert checks["ATTACK.RINGVSOPEN.R90"]["computed"]["ring"][7:] == [0] * 7
    # reconciliation details
    claims_detail = res["lane_details"]["C1_claims_provenance"]
    assert {d["rule"] for d in claims_detail["panel_category_differences"]} == {54, 110}
    assert claims_detail["overclaim_findings"]
    assert all(f["negated_context"] for f in claims_detail["overclaim_findings"])
    assert claims_detail["schema_issues"][0]["lane"] == "bench"
    assert any("test_command" in i["issue"] for i in claims_detail["manifest_issues"])
    assert any("owner" in i["issue"] for i in claims_detail["manifest_issues"])


def test_claims_schema():
    rows = list(csv.reader(CLAIMS_PATH.open(encoding="utf-8"), delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    assert 12 <= len(rows) - 1 <= 18
    assert all(len(r) == 9 for r in rows)
    ids = [r[0] for r in rows[1:]]
    assert len(set(ids)) == len(ids)
    assert all(r[7] == "round14-org-adv" for r in rows[1:])
    assert all(r[8] == "14" for r in rows[1:])
    assert all(r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"} for r in rows[1:])


def test_manifest_hashes():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round14_adv"
    assert manifest["owner"] == "round14-org-adv"
    assert manifest["results_file"] == "data/results.json"
    raw = RESULTS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert len(raw) == manifest["results_bytes"]
    assert manifest["command"] == "python3 -m experiments.round14_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round14_adv.py"
    assert not manifest["missing_source_files"]
    for rel, h in manifest["source_sha256"].items():
        p = REPO_ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h, rel
    assert manifest["parameters"]["evidence_type"].startswith("exact finite")


def test_deterministic_rerun_and_notes():
    assert NOTES_PATH.exists()
    notes = NOTES_PATH.read_text(encoding="utf-8")
    for token in ("Verdict ledger", "Cross-lane disagreements", "Limitations", "Next step"):
        assert token in notes
    committed = _load_results()
    regenerated = run_all.build_results(REPO_ROOT)
    text = json.dumps(regenerated, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == hashlib.sha256(RESULTS_PATH.read_bytes()).hexdigest()
    assert regenerated["counts"] == committed["counts"]
    assert regenerated["verdict_summary"] == committed["verdict_summary"]
