"""Tests for Round-24 non-Shannon frontier lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_nonshannon import core, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_nonshannon"
def test_results_manifest_and_source():
    res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
    assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==6
    data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
    assert res["checks"]["source_record_and_pdf_hash"]["ok"]
    for rel,want in man["source_sha256"].items(): assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want
def test_binary_code_and_table6():
    res=json.loads((LANE/"data"/"results.json").read_text())
    code=res["checks"]["binary_13_over_5_code"]; assert code["ok"] and code["receivers_checked"]==11
    assert code["all_55_message_bits_have_broadcast_position"] and code["all_13_broadcast_positions_used"]
    cert=res["checks"]["table6_759_over_298_certificate_algebra"]
    assert cert["ok"] and cert["remaining_g_coeffs"]=={"63":"4172"} and cert["u_constant"]=="-10626"
    fr=res["checks"]["updated_frontier"]; assert fr["ok"]
    cp=res["checks"]["copy_lemma_certificates_appendix_C"]; assert cp["ok"]
    nl=res["checks"]["systematic_bounded_nonlinear_frontier"]; assert nl["ok"] and nl["rows"][0]["lower_bits"]==3
