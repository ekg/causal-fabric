"""Tests for Round-17 lane `higherdim`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_higherdim import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_higherdim"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_higherdim"
    assert RESULTS["owner"] == "round17-higherdim"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17HDIM-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    assert MANIFEST["results_file"] == "data/results.json"
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "experiments/round17_higherdim/core.py" in MANIFEST["source_sha256"]
    assert "experiments/round17_higherdim/notes.md" in MANIFEST["source_sha256"]
    assert "experiments/round17_higherdim/claims.tsv" in MANIFEST["source_sha256"]
    assert "tests/test_round17_higherdim.py" in MANIFEST["source_sha256"]
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_count():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    assert 8 <= len(rows) - 1 <= 15
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] == "round17-higherdim"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def test_finite_certificate_summary():
    s = RESULTS["summary"]
    assert s["check_count"] == 7
    assert s["check_failures"] == 0
    assert s["all_ok"] is True
    assert s["gegenbauer_rows"] == 36
    assert s["n2_frequency_rows"] == 20
    assert s["odd_rows"] == 20
    assert all(c["ok"] for c in RESULTS["finite_checks"])


def test_gegenbauer_formula_and_direct_integration():
    for m in range(0, 9):
        row = core._cosine_coefficient_nu(2 * m, 3)
        assert row["nonzero"] is True
        assert row["denominator_factored_ok"] is True
    direct = [c for c in RESULTS["finite_checks"]
              if c["name"] == "n3_direct_abs_integral_matches_closed_form"][0]
    assert all(r["ok"] for r in direct["detail"])
    # exact known values from the Sturm-Liouville derivation
    assert direct["detail"][0]["direct"] == "1"
    assert direct["detail"][1]["direct"] == "1/4"
    assert direct["detail"][2]["direct"] == "-1/24"


def test_odd_measure_witness_and_triangle_failure():
    row = [c for c in RESULTS["finite_checks"]
           if c["name"] == "odd_zero_barycentre_segment_law_but_triangle_failure"][0]
    assert row["ok"] is True
    d = row["detail"]
    assert d["weights"] == ["3", "4", "5"]
    assert d["barycentre"] == ["0", "0", "0"]
    assert all(s["nu_segment"] == "0" for s in d["segment_rows"])
    assert d["triangle_support_nu"] == "3"


def test_theorem_statement_and_scope():
    t = RESULTS["theorem"]
    assert "HL or A6" in t["assumptions"]
    assert "W_2" in t["conclusion"]
    assert len(t["proof_steps"]) == 7
    assert "bare A3" in t["scope"].lower() or "A3" in t["scope"]
    assert "does not construct a tensor spectral point" in t["scope"].lower()
