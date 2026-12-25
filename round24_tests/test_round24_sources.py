"""Tests for Round-24 sources/novelty lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_sources import core, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_sources"
def test_results_and_manifest():
    res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
    assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==4
    data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
    for rel,want in man["source_sha256"].items(): assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want
def test_sources_and_novelty():
    res=json.loads((LANE/"data"/"results.json").read_text())
    assert len(res["sources"])>=18 and len(res["novelty_matrix"])==10
    assert res["checks"]["source_ledger_schema"]["ok"] and res["checks"]["novelty_matrix_conservative"]["ok"]
    assert all("caveats" in s and s["quotes"] for s in res["sources"])
    assert all("fetched_primary" in s["fetch_status"] for s in res["sources"])
    assert not any(q.get("metadata_title_only") for s in res["sources"] for q in s["quotes"])
    assert res["checks"]["fetched_primary_file_hashes"]["checked_content_and_title"] >= 18
    g=[s for s in res["sources"] if s["id"]=="GURPINAR_ROMASHCHENKO_2019"][0]
    assert "Undiscovered Information Inequalities" in g["quotes"][0]["text"]
    assert "Bodyguard" not in g["quotes"][0]["text"]
