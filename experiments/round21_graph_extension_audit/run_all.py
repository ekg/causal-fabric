from __future__ import annotations
import hashlib, json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent
REL=LANE_DIR.relative_to(ROOT); LANE="round21_graph_extension_audit"; OWNER="round21-graph-extension-audit"
ROUND=21; PREFIX="R21GXA-"; CMD="python3 -m experiments.round21_graph_extension_audit.run_all"
TEST="python3 -m pytest -q tests/test_round21_graph_extension_audit.py"
SOURCE_NAMES=["__init__.py","core.py","sections.py","run_all.py","notes.md","claims.tsv"]
def sh(b): return hashlib.sha256(b).hexdigest()
def claim_count():
 p=LANE_DIR/"claims.tsv"
 return 0 if not p.exists() else max(0,len([l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()])-1)
def build_results():
 body=sections.build_results(); return {"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,**body}
def main():
 res=build_results(); dd=LANE_DIR/"data"; dd.mkdir(parents=True,exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2)+"\n").encode("utf-8"); (dd/"results.json").write_bytes(blob)
 src={}
 for name in SOURCE_NAMES:
  p=LANE_DIR/name
  if p.exists(): src[str((REL/name).as_posix())]=sh(p.read_bytes())
 tp=ROOT/"tests"/"test_round21_graph_extension_audit.py"
 if tp.exists(): src["tests/test_round21_graph_extension_audit.py"]=sh(tp.read_bytes())
 target_sha=sh((ROOT/"experiments"/"round21_graph_extension"/"data"/"results.json").read_bytes())
 man={"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":CMD,"test_command":TEST,
      "results_file":"data/results.json","results_sha256":sh(blob),"results_bytes":len(blob),
      "source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":claim_count(),
      "notes_file":"notes.md","parameters":{"audited_target_results_sha256":target_sha},
      "notes":"Independent audit of Round-21 graph/model extensions."}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"lane":LANE,"checks":man["check_count"],"failures":res["summary"]["failed_checks"],"results_sha256":man["results_sha256"]},sort_keys=True))
if __name__=="__main__": main()
