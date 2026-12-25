"""Tests for Round-24 causal laboratory."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_causal_lab import core, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_causal_lab"
def test_results_manifest_checks():
    res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
    assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==8
    data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
    for rel,want in man["source_sha256"].items(): assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want
def test_lab_witnesses():
    res=json.loads((LANE/"data"/"results.json").read_text())
    fw=res["checks"]["finite_window_residual_minimization"]; assert fw["ok"] and fw["delay2_minimal_states"]==4
    ml=res["checks"]["memoryless_partition_enumeration"]; assert ml["ok"] and ml["partition_classes"]==3
    c5=res["checks"]["c5_collision_profile"]; assert c5["ok"] and c5["fibers"]==[4]*8
    tm=res["checks"]["transfer_matrix_decoder_lab"]; assert tm["ok"]


def test_lab_claim_evidence_counts():
    res=json.loads((LANE/"data"/"results.json").read_text())
    mem=res["checks"]["memoryless_partition_enumeration"]
    assert mem["orthogonal_pairs"]==12 and mem["total_unordered_pairs"]==15
    assert mem["orthogonal_function_triples"]==8 and mem["ordered_function_triples"]==48
    tr=res["checks"]["transfer_matrix_decoder_lab"]
    assert tr["matrix"]==[[[1],[0,1]],[[0,1],[1,0,1]]]
    assert tr["adjugate"]==[[[1,0,1],[0,1]],[[0,1],[1]]]
    grid=res["checks"]["projective_decoder_grid"]["rows"]
    assert [(r["q"],r["D"],r["streams"],r["pairs"]) for r in grid]==[(2,0,3,3),(2,1,6,15),(2,2,12,66),(3,0,4,6),(3,1,12,66),(3,2,36,630)]
