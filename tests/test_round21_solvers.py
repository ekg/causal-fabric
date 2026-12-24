from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
from fractions import Fraction
from experiments.round21_solvers import core, run_all, sections
ROOT=Path(__file__).resolve().parents[1]; LD=ROOT/"experiments"/"round21_solvers"
RESULTS=LD/"data"/"results.json"; MANIFEST=LD/"manifest.json"
def _load(): return json.loads(RESULTS.read_text(encoding="utf-8"))
def test_manifest_determinism_and_checks():
 r=_load(); m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 assert r["lane"]=="round21_solvers" and r["round"]==21 and r["baseline_commit"]=="d5e9a35"
 assert r["summary"]["all_checks_passed"] is True and r["summary"]["check_count"]==5
 assert m["results_sha256"]==hashlib.sha256(RESULTS.read_bytes()).hexdigest()
 assert m["results_bytes"]==RESULTS.stat().st_size and m["claim_count"]==4
 for rel,want in m["source_sha256"].items():
  p=ROOT/rel; assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==want
 c={x["name"]:x for x in r["checks"]}
 assert c["differential_solvers_witnesses_and_negative_certificates"]["passed"]
 assert c["differential_solvers_witnesses_and_negative_certificates"]["cases"]==218
 assert c["metamorphic_invariance_and_monotonicity"]["passed"]
 assert c["explicit_checkable_negative_certificate"]["passed"]
 before=RESULTS.read_bytes()
 proc=subprocess.run([sys.executable,"-m","experiments.round21_solvers.run_all"],cwd=str(ROOT),capture_output=True,text=True,check=True)
 assert "results_sha256" in proc.stdout and RESULTS.read_bytes()==before
 assert core.solve_vertex_solver(4,tuple((u,v) for u in range(4) for v in range(u+1,4)),[1,1,1,1])["primal"]==2
 assert core.half_integral_primal(2,((0,1),),[1,1])[0]==1
