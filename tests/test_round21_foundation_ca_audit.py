from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
from experiments.round21_foundation_ca_audit import core, run_all, sections
ROOT=Path(__file__).resolve().parents[1]; LD=ROOT/"experiments"/"round21_foundation_ca_audit"
RESULTS=LD/"data"/"results.json"; MANIFEST=LD/"manifest.json"
def _load(): return json.loads(RESULTS.read_text(encoding="utf-8"))
def test_manifest_checks_and_determinism():
 r=_load(); m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 assert r["lane"]=="round21_foundation_ca_audit" and r["round"]==21
 assert r["summary"]["all_checks_passed"] is True and r["summary"]["check_count"]==4
 assert m["results_sha256"]==hashlib.sha256(RESULTS.read_bytes()).hexdigest()
 assert m["results_bytes"]==RESULTS.stat().st_size and m["claim_count"]==2
 for rel,want in m["source_sha256"].items():
  p=ROOT/rel; assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==want
 c={x["name"]:x for x in r["checks"]}
 assert c["target_integrity_and_claims"]["passed"]
 assert c["independent_local_gate_and_gluing_audit"]["passed"]
 assert c["independent_rule150_layout_star_audit"]["passed"]
 assert c["audit_verdict"]["passed"]
 before=RESULTS.read_bytes()
 proc=subprocess.run([sys.executable,"-m","experiments.round21_foundation_ca_audit.run_all"],cwd=str(ROOT),capture_output=True,text=True,check=True)
 assert "results_sha256" in proc.stdout and RESULTS.read_bytes()==before
 assert len(core.P4)==15
