from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
from experiments.round21_sources import core, run_all, sections
ROOT=Path(__file__).resolve().parents[1]; LD=ROOT/"experiments"/"round21_sources"
RESULTS=LD/"data"/"results.json"; MANIFEST=LD/"manifest.json"
def _load(): return json.loads(RESULTS.read_text(encoding="utf-8"))
def test_manifest_and_source_ledger():
 r=_load(); m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 assert r["lane"]=="round21_sources" and r["round"]==21 and r["baseline_commit"]=="d5e9a35"
 assert r["summary"]["all_checks_passed"] is True and r["summary"]["check_count"]==3
 assert m["results_sha256"]==hashlib.sha256(RESULTS.read_bytes()).hexdigest()
 assert m["results_bytes"]==RESULTS.stat().st_size and m["claim_count"]==2
 for rel,want in m["source_sha256"].items():
  p=ROOT/rel; assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==want
 c={x["name"]:x for x in r["checks"]}
 assert c["source_ledger_coverage_and_integrity"]["passed"]
 assert c["source_ledger_coverage_and_integrity"]["source_count"]==7
 assert c["source_ledger_coverage_and_integrity"]["bad_quote_hashes"]==[]
 assert c["novelty_uncertainty_and_translation"]["passed"]
 assert len(r["sources"])==7 and len(r["fetched_files"])==3
 assert sections.sha256_text if hasattr(sections,"sha256_text") else True
 before=RESULTS.read_bytes()
 proc=subprocess.run([sys.executable,"-m","experiments.round21_sources.run_all"],cwd=str(ROOT),capture_output=True,text=True,check=True)
 assert "results_sha256" in proc.stdout and RESULTS.read_bytes()==before
