"""Tests for the Round-18 Wave-7 independent source/novelty audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round18_source_novelty2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_source_novelty2"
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
    assert RESULTS["lane"] == "round18_source_novelty2"
    assert RESULTS["owner"] == "round18-source-novelty2"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18SRC2-"
    assert RESULTS["command"] == "python3 -m experiments.round18_source_novelty2.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_source_novelty2.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round18_source_novelty2.py" in MANIFEST["source_sha256"]
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 14
    assert MANIFEST["claim_count"] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18SRC2-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round18-source-novelty2"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced", "qualified",
                        "conjectural", "refuted", "open"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    for rel in ["experiments/round18_source_novelty2/core.py",
                "experiments/round18_source_novelty2/sections.py",
                "experiments/round18_source_novelty2/run_all.py"]:
        text = (ROOT / rel).read_text()
        for tok in banned:
            assert tok not in text, (rel, tok)
    for rel in ["experiments/round18_source_novelty2/core.py",
                "experiments/round18_source_novelty2/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "from " + "experiments" not in text
        assert "import " + "experiments" not in text
        assert "import " + "round18_" not in text
    blob = json.dumps(RESULTS)
    assert "Fraction(" not in blob
    assert "float(" not in blob


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 14
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == 14


def test_source_ledger_and_response_ids():
    sources = {s["id"]: s for s in RESULTS["sources"]}
    assert len(sources) == 30
    for sid, s in sources.items():
        for q in s["quotes"]:
            assert q["sha256"] == core.sha256_text(q["text"]), (sid, q["key"])
        payload = {k: v for k, v in s.items() if k != "record_sha256"}
        assert s["record_sha256"] == core.sha256_text(
            json.dumps(payload, sort_keys=True, separators=(",", ":"))), sid
        for key in ("authors", "title", "version", "url", "doi", "response_ids",
                    "fetch_status", "theorem_labels"):
            assert s[key] not in (None, "", []), (sid, key)
    assert sources["VZ26"]["authors"] == ["Peter Vrana", "Jeroen Zuiddam"]
    assert len(sources["VBCLNWZ25"]["authors"]) == 6
    assert "Matthias Christandl" in sources["VBCLNWZ25"]["authors"]
    assert sources["GESMUNDO_ZUIDDAM25"]["theorem_labels"] == [
        "Lemma 2.5", "Theorem 2.6", "Lemma 2.4", "Theorem 2.3", "Lemma 4.3"]
    assert "Q~(D) = 3" in " ".join(q["text"] for q in sources["GESMUNDO_ZUIDDAM25"]["quotes"])
    assert sources["BREMMER12"]["authors"] == [
        "Murray R. Bremner", "Mikelis G. Bickis", "Mohsen Soltanifar"]
    assert "AI-generated" in " ".join(sources["HEXAGON2612"]["authors"])
    assert len(RESULTS["startup_searches"]) == 12
    assert all(x["response_id"].startswith("my0z") for x in RESULTS["startup_searches"])
    fr = RESULTS["fetch_records"]
    assert len(fr) == 23
    assert sum(1 for x in fr if x["status"] == "fetched") >= 15
    assert any(x["status"] == "fetched_via_mirror" for x in fr)
    assert any(x["status"] == "fetch_failed" for x in fr)


def test_core_exact_checks_rerun():
    assert core.target_and_rmax_report()["all_ok"]
    tr = core.target_and_rmax_report()
    assert tr["targets"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert tr["rmax"] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert core.crossing_flattening_report()["all_ok"]
    assert core.box_contraction_report()["all_ok"]
    assert core.class_structured_report()["all_ok"]
    cg = core.cga_and_fourier_report()
    assert cg["all_ok"]
    assert cg["hist"]["pauli"] == {"-8": 16, "8": 48}
    assert cg["hist"]["mixed"] == {"-4": 6, "4": 10}
    assert core.moment_asymptotic_report()["all_ok"]
    mm = core.mm_sandwich_report()
    assert mm["all_ok"]
    assert mm["matchings"]["4"]["size"] == 9
    assert mm["square"]["64"]["odd_even_strict_upper"] == 2079
    md = core.mm_decouple_report()
    assert md["all_ok"]
    sp = core.spectral_candidates_report()
    assert sp["all_ok"]
    assert sp["K1"] == {"M2": 16, "Delta4": 12, "T_sk": 9, "S_prime": 8,
                        "T_trivial_grouped": 12, "T_pauli_grouped": 16}
    ca = core.ca_general_report()
    assert ca["all_ok"]
    assert ca["census_totals"] == {"units": 13824, "fixed": 538, "pairs": 6643}
    assert ca["frobenius"]["regime_checks"] == 2611
    assert ca["frobenius"]["strict_reductions"] == 183
    assert len(ca["rule150_rows"]) == 38


def test_reconciliation_findings_and_clash_register():
    recon = RESULTS["reconciliation"]
    assert recon["all_ok"]
    assert recon["manuscript_audit"]["all_checks_passed"] is False
    assert recon["manuscript_audit"]["failed_checks"] == [
        "artifact_counts_consistency", "manifest_hash_verification",
        "manuscript_structure_and_bibliography"]
    assert recon["manuscript_audit"]["source_hash_bad"] == 16
    assert recon["current"]["claims_total"] == 4557
    assert recon["current"]["claims_round18"] == 547
    assert recon["current"]["test_files"] == 294
    assert recon["current"]["def_test_count"] == 3602
    assert recon["current"]["round18_dirs"] == 39
    clashes = RESULTS["clash_register"]
    assert len(clashes) == 16
    assert [c["id"] for c in clashes] == ["R18SRC2-C%02d" % i for i in range(1, 17)]
    major = [c for c in clashes if c["severity"] == "major"]
    assert len(major) == 2
    assert "Q~(Alt_3)=3" in major[0]["summary"]
    assert "majorization" in major[1]["summary"]
    nov = RESULTS["novelty_verdicts"]
    assert len(nov) == 21
    counts = {}
    for n in nov:
        counts[n["verdict"]] = counts.get(n["verdict"], 0) + 1
    assert counts == {"collision_refutes_claim": 1, "no_prior_match_bounded": 7,
                      "prior": 6, "prior_or_concurrent_unrefereed": 1,
                      "qualified": 5, "unrefereed_ai_generated_claim": 1}
    assert RESULTS["summary"]["novelty_verdict_counts"] == counts
    assert len(RESULTS["open_ledger"]) == 8
    assert len(RESULTS["residual_risks"]) == 10


def test_committed_evidence_hashes_and_rect_table():
    ev = sections.committed_evidence()
    for key, rec in ev["files"].items():
        p = ROOT / rec["path"]
        assert p.exists(), rec["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == rec["sha256"], key
    rows = json.loads(
        (ROOT / "experiments/round18_mm_rank_sandwich/data/results.json").read_text()
    )["subrank_sandwiches"]["rectangular"]["rows"]
    computed = core.mm_sandwich_report()["table"]
    assert len(rows) == 64
    for row in rows:
        b, a, c = row["dims"]
        rec = computed[f"{b},{a},{c}"]
        assert rec["simple_cyclic"] == row["upper_simple_cyclic"]
        assert rec["integer_refinement"] == row["upper_integer_refinement"]
    md = json.loads(
        (ROOT / "experiments/round18_mm_decouple/data/results.json").read_text())
    assert "open" in json.dumps(md).lower()
