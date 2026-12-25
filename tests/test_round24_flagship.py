"""Tests for Round-24 flagship delayed compatibility lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_flagship import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_flagship"

def test_results_manifest_and_checks():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 4
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_construction_counts_and_pairs():
    res = json.loads((LANE / "data" / "results.json").read_text())
    c = res["checks"]["exact_projective_power_series_construction"]
    assert c["ok"]
    for row in c["cases"]:
        assert row["ok"]
        assert row["stream_count"] == row["expected_count"]
        assert row["pairs_tested"] == row["stream_count"] * (row["stream_count"] - 1) // 2
        assert all(int(k) <= row["D"] for k in row["valuation_histogram"])
    assert any(r["q"] == 4 and r["D"] == 2 for r in c["cases"])

def test_collision_and_composite_scope():
    res = json.loads((LANE / "data" / "results.json").read_text())
    cb = res["checks"]["finite_horizon_collision_recurrence_and_upper_bound"]
    assert cb["ok"] and len(cb["rows"]) == 35
    assert all(r["m"] == (r["q"] + 1) * (r["q"] ** r["D"]) for r in cb["rows"])
    comp = res["checks"]["composite_alphabet_scope"]
    q6 = next(r for r in comp["rows"] if r["q"] == 6)
    assert q6["actual"] == 3 and q6["upper_bound"] == 7
    emb = res["checks"]["endogenous_source_indexed_embedding"]
    assert emb["ok"] and emb["acyclic"] and emb["all_decoders_after_pair_deadline"]
