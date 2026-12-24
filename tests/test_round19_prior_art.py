"""Tests for the Round-19 R19AUD prior-art/adversarial audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round19_prior_art import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round19_prior_art"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_manifest_and_determinism():
    assert RESULTS["lane"] == "round19_prior_art"
    assert RESULTS["owner"] == "round19-prior-art"
    assert RESULTS["round"] == 19
    assert RESULTS["prefix"] == "R19AUD-"
    assert RESULTS["command"] == "python3 -m experiments.round19_prior_art.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round19_prior_art.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round19_prior_art.py" in MANIFEST["source_sha256"]
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 13
    assert MANIFEST["claim_count"] == 16
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    seen = set()
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R19AUD-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round19-prior-art"
        assert r[8] == "19"
        assert r[2] in {"proved", "independently reproduced", "qualified",
                        "conjectural", "refuted", "open"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    for rel in ["experiments/round19_prior_art/core.py",
                "experiments/round19_prior_art/sections.py",
                "experiments/round19_prior_art/run_all.py"]:
        text = (ROOT / rel).read_text()
        for tok in banned:
            assert tok not in text, (rel, tok)
    for rel in ["experiments/round19_prior_art/core.py",
                "experiments/round19_prior_art/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "from " + "experiments" not in text
        assert "import " + "experiments" not in text
        assert "import " + "round19_" not in text
    blob = json.dumps(RESULTS)
    assert "Fraction(" not in blob
    assert "fl" + "oat(" not in blob


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 13
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == 13


def test_exact_witness_values():
    by_name = {c["name"]: c for c in RESULTS["checks"]}
    assert by_name["partition_lattice_m3_n5"]["pi3_size"] == 5
    assert by_name["partition_lattice_m3_n5"]["pi4_size"] == 15
    assert by_name["partition_lattice_m3_n5"]["m3_diamond"] is True
    assert by_name["partition_lattice_m3_n5"]["n5_pentagon"] is True
    assert by_name["class_counts_not_sufficient"]["meet_pq_blocks"] == 4
    assert by_name["class_counts_not_sufficient"]["meet_pr_blocks"] == 2
    assert by_name["scalar_rank_relaxation_unsound"]["kernel_containment"] is False
    assert by_name["local_relaxation_gap"]["global_feasible_partitions"] == 0
    assert by_name["local_relaxation_gap"]["tail_feasible_partitions"] == 1
    assert by_name["local_relaxation_gap"]["head_feasible_partitions"] == 1
    assert by_name["empty_intersection_convention"]["top_convention_maps_to_binary"] == 2
    assert by_name["empty_intersection_convention"]["bottom_convention_maps_to_binary"] == 4
    assert by_name["bit_cost_integrality"]["non_power_of_two_class_counts_1_to_8"] == [3, 5, 6, 7]
    assert by_name["one_way_communication_rows"]["functions_checked"] == 16
    assert by_name["one_way_communication_rows"]["mismatches"] == 0
    assert by_name["partition_lattice_sizes"]["bell_sizes"] == [1, 2, 5, 15]


def test_source_ledger_response_ids_and_hashes():
    sources = {s["id"]: s for s in RESULTS["sources"]}
    assert len(sources) == 27
    for sid, s in sources.items():
        for q in s["quotes"]:
            assert q["sha256"] == core.sha256_text(q["text"]), (sid, q["key"])
        payload = {k: v for k, v in s.items() if k != "record_sha256"}
        assert s["record_sha256"] == core.sha256_text(
            json.dumps(payload, sort_keys=True, separators=(",", ":"))), sid
        for key in ("authors", "title", "version", "url", "doi", "response_ids",
                    "fetch_status", "theorem_labels"):
            assert s[key] not in (None, "", []), (sid, key)
    assert len(RESULTS["startup_searches"]) == 9
    assert len(RESULTS["fetch_records"]) == 31
    all_search_ids = {x["response_id"] for x in RESULTS["startup_searches"]}
    all_fetch_ids = {x["response_id"] for x in RESULTS["fetch_records"]}
    assert "my1izyejk70sn1" in all_search_ids
    assert "my1j1r4gvn97ki" in all_search_ids
    assert "my1j17frqea8ws" in all_fetch_ids
    assert "my1j16mc24va79" in all_fetch_ids
    assert "my1j176fox56ee" in all_fetch_ids
    for sid, s in sources.items():
        for rid in s["response_ids"]:
            assert rid in all_search_ids or rid in all_fetch_ids, (sid, rid)
    # exact metadata spot checks
    assert sources["ARMSTRONG74"]["theorem_labels"][:2] == [
        "Section 3 dependency definition", "Section 4 axioms (S1)-(S4)"]
    assert sources["NLAB_PARTITION"]["fetch_status"] == "fetched_primary_html"
    assert sources["WILLEMS07"]["doi"] == "10.1109/MCS.2007.906923"
    assert sources["APPUSWAMY11"]["doi"] == "10.1109/TIT.2010.2095070"
    assert "Theorem IV.7" in sources["APPUSWAMY11"]["theorem_labels"]
    assert sources["YANG17_CUTSET"]["version"].startswith("arXiv:1501.01084v3")
    assert sources["CVZ18"]["doi"] == "10.1090/jams/996"
    assert sources["HASTAD90"]["doi"] == "10.1016/0196-6774(90)90014-6"
    assert sources["FAGIN_KOLAITIS_POPA05"]["title"] == "Data Exchange: Getting to the Core"
    assert sources["GACS_KORNER73"]["fetch_status"] == "fetched_pdf_empty_text"
    assert sources["DOUGHERTY_FREILING_ZEGER05"]["fetch_status"] == "fetch_failed_404_search_only"


def test_critique_clash_novelty_and_recommendations():
    crit = RESULTS["critique"]
    for key in ("classical_or_trivial", "genuinely_nontrivial", "missing_literature",
                "counterexamples_and_hidden_assumptions", "improved_hypotheses_scope",
                "first_theorems"):
        assert len(crit[key]) >= 4, key
    assert any("quotient" in x for x in crit["classical_or_trivial"])
    assert any("empty" in x.lower() for x in crit["counterexamples_and_hidden_assumptions"])
    assert RESULTS["summary"]["clash_count"] == len(RESULTS["clash_register"]) == 13
    assert RESULTS["summary"]["novelty_verdict_count"] == len(RESULTS["novelty_verdicts"]) == 12
    assert RESULTS["summary"]["recommendation_count"] == len(RESULTS["recommendations"]) == 12
    ids = {c["id"] for c in RESULTS["clash_register"]}
    assert "R19AUD-C01" in ids and "R19AUD-C02" in ids
    verdicts = {v["id"]: v["verdict"] for v in RESULTS["novelty_verdicts"]}
    assert verdicts["NV-01"] == "classical_restatement"
    assert verdicts["NV-05"] == "prior_phenomenon"
    assert len(RESULTS["open_ledger"]) >= 5
    assert len(RESULTS["residual_risks"]) >= 5


def test_root_doc_readonly_reconciliation_and_markers():
    rec = RESULTS["reconciliation"]
    for entry in rec["root_files"]:
        p = ROOT / entry["path"]
        assert p.exists(), entry["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == entry["sha256"], entry["path"]
    assert rec["brief_has_prior_art_citations_in_marker_scan"] is False
    assert rec["brief_has_empty_intersection_rule"] is False
    assert rec["brief_marker_counts"]["Armstrong"] == 0
    assert rec["brief_marker_counts"]["Appuswamy"] == 0
