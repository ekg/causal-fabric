from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
from experiments.round21_ca_resource import core, run_all, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round21_ca_resource"
RESULTS=LANE/"data"/"results.json"; MANIFEST=LANE/"manifest.json"
def _load(): return json.loads(RESULTS.read_text(encoding="utf-8"))
def test_manifest_and_determinism():
 r=_load(); m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 assert r["lane"]=="round21_ca_resource" and r["round"]==21 and r["baseline_commit"]=="d5e9a35"
 assert r["summary"]["all_checks_passed"] is True and r["summary"]["check_count"]==5
 assert m["results_sha256"]==hashlib.sha256(RESULTS.read_bytes()).hexdigest()
 assert m["results_bytes"]==RESULTS.stat().st_size and m["claim_count"]==4
 for rel,want in m["source_sha256"].items():
  p=ROOT/rel; assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==want
 before=RESULTS.read_bytes()
 proc=subprocess.run([sys.executable,"-m","experiments.round21_ca_resource.run_all"],cwd=str(ROOT),capture_output=True,text=True,check=True)
 assert "results_sha256" in proc.stdout and RESULTS.read_bytes()==before
def test_checks_and_core():
 c={x["name"]:x for x in _load()["checks"]}
 assert c["rule150_ring_inverse_and_orders"]["passed"]
 assert c["rule150_word_metric_endpoints_and_gap"]["passed"]
 assert c["layout_defect_and_resource_interface_tradeoff"]["passed"]
 assert c["open_and_scope_preserved"]["passed"]
 rows={r["n"]:r for r in c["rule150_word_metric_endpoints_and_gap"]["rows"]}
 assert rows[7]["gaps"] == [0,5,3,1,-1,-3,-5]
 assert rows[11]["gaps"][:3] == [0,29,27]
 assert core.ring_mul(core.P_mask(7), core.closed_Q_mask(7), 7) == 1
 assert core.layout_monomial_defect_certificate()[0]["ok"]
