"""Tests for Round-24 priority theorem lane."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from experiments.round24_priority_time import core,sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_priority_time"
def test_results_manifest():
 res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
 assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==4
 data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
 for rel,want in man["source_sha256"].items(): assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want
def test_tau_examples():
 res=json.loads((LANE/"data"/"results.json").read_text())
 a=res["checks"]["tau_atomic_vs_decomposed_noncollapse"]; assert a["ok"] and a["atomic"]["tau"]==1 and a["decomposed"]["tau"]==2
 c=res["checks"]["tau_composition_and_regularization"]; assert c["ok"] and c["tau_seq_composition"]==3 and c["tau_repeat_same_symbol_height"]==1
 r=res["checks"]["refinement_noninvariance_and_memory_distinction"]; assert r["ok"] and r["fixed_chain_height_silent_refinement"]==2 and r["tau_with_silent_label_universe"]==1


def test_tau_sentinel_matches_lean_convention():
    res=json.loads((LANE/"data"/"results.json").read_text())
    sc=res["checks"]["scope_and_open_frontier"]
    assert sc["empty_family_sentinel"]==0 and "sentinel value 0" in sc["definition"]
