"""Tests for Round-24 Cadence bridge audit lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_cadence_bridge import core, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_cadence_bridge"
def test_results_manifest_and_bridge():
    res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
    assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==2
    data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
    lb=res["checks"]["lean_bridge_metadata_and_hygiene"]; assert lb["ok"] and all(lb["target_tokens"].values()) and lb["metadata_tokens_ok"]
    cs=res["checks"]["cadence_snapshot_contract"]; assert cs["ok"] and all(cs["flags"].values())
