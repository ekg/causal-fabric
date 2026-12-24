from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
from experiments.round21_foundation import core, run_all, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round21_foundation"
RESULTS=LANE/"data"/"results.json"; MANIFEST=LANE/"manifest.json"
def _load(): return json.loads(RESULTS.read_text(encoding="utf-8"))
def test_manifest_schema_and_determinism():
 r=_load(); m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 assert r["lane"]=="round21_foundation" and r["round"]==21 and r["baseline_commit"]=="d5e9a35"
 assert r["summary"]["all_checks_passed"] is True and r["summary"]["check_count"]==6
 assert m["results_sha256"]==hashlib.sha256(RESULTS.read_bytes()).hexdigest()
 assert m["results_bytes"]==RESULTS.stat().st_size and m["claim_count"]==5
 for rel,want in m["source_sha256"].items():
  p=ROOT/rel; assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==want
 before=RESULTS.read_bytes()
 proc=subprocess.run([sys.executable,"-m","experiments.round21_foundation.run_all"],cwd=str(ROOT),capture_output=True,text=True,check=True)
 assert "results_sha256" in proc.stdout and RESULTS.read_bytes()==before
def test_checks_and_core():
 c={x["name"]:x for x in _load()["checks"]}
 assert c["local_gate_factorization_equivalence"]["passed"]
 assert c["local_gate_factorization_equivalence"]["empty_input_ok"]
 assert c["operational_dag_chain_equivalence"]["passed"]
 assert c["operational_dag_chain_equivalence"]["mismatches"]==0
 sg=c["shared_interface_gluing"]
 assert sg["passed"] and sg["witness"]["analysis"]["local_argmin_sets_disjoint"]
 assert all(x["matches"] for x in sg["certificates"])
 assert c["subadditivity_minplus_capacity_laws"]["passed"]
 assert c["open_scope_ledger"]["passed"]
 assert len(core.P4)==15
 assert core.local_table_exists([], (1,1,1))
 assert not core.local_table_exists([], (0,1,1))
