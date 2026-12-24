from __future__ import annotations
import hashlib, json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LD=Path(__file__).resolve().parent; REL=LD.relative_to(ROOT)
LANE="round21_sources"; OWNER="round21-sources"; ROUND=21; PREFIX="R21SRC-"
CMD="python3 -m experiments.round21_sources.run_all"; TEST="python3 -m pytest -q tests/test_round21_sources.py"
SRC=["__init__.py","core.py","sections.py","run_all.py","notes.md","claims.tsv"]
def sh(b): return hashlib.sha256(b).hexdigest()
def cc():
 p=LD/"claims.tsv"; return 0 if not p.exists() else max(0,len([l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()])-1)
def build_results():
 body=sections.build_results(); return {"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,**body}
def main():
 res=build_results(); dd=LD/"data"; dd.mkdir(parents=True,exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2)+"\n").encode(); (dd/"results.json").write_bytes(blob)
 src={}
 for n in SRC:
  p=LD/n
  if p.exists(): src[str((REL/n).as_posix())]=sh(p.read_bytes())
 tp=ROOT/"tests"/"test_round21_sources.py"
 if tp.exists(): src["tests/test_round21_sources.py"]=sh(tp.read_bytes())
 man={"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":CMD,"test_command":TEST,
      "results_file":"data/results.json","results_sha256":sh(blob),"results_bytes":len(blob),
      "source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":cc(),"notes_file":"notes.md",
      "parameters":{"source_count":len(res["sources"]),"fetched_file_count":len(res["fetched_files"])},
      "notes":"Round-21 primary-source ledger: Nemhauser-Trotter/Bush/Stinson/Betten/Manganiello/Gorla-Ravagnani/Meagher records with exact quote hashes and caveats; conservative novelty verdicts."}
 (LD/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"lane":LANE,"checks":man["check_count"],"sources":len(res["sources"]),"failures":res["summary"]["failed_checks"],"results_sha256":man["results_sha256"]},sort_keys=True))
if __name__=="__main__": main()
