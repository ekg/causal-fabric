"""Runner for Round-23 foundations lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from . import sections
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round23_foundations"; OWNER = "round23-foundations"; ROUND = 23; PREFIX = "R23FND-"
COMMAND = "python3 -m experiments.round23_foundations.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round23_foundations.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]
def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def sha256_file(p): return sha256_bytes(p.read_bytes())
def claim_count():
    p=LANE_DIR/"claims.tsv"
    if not p.exists(): return 0
    lines=[x for x in p.read_text().splitlines() if x.strip()]
    return max(0,len(lines)-1)
def main():
    body=sections.build_results()
    results={"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,**body}
    d=LANE_DIR/"data"; d.mkdir(parents=True,exist_ok=True)
    blob=(json.dumps(results,sort_keys=True,indent=2,default=str)+"\n").encode()
    (d/"results.json").write_bytes(blob)
    src={str((REL_DIR/n).as_posix()):sha256_file(LANE_DIR/n) for n in SOURCE_NAMES if (LANE_DIR/n).exists()}
    tp=ROOT/"tests"/"test_round23_foundations.py"
    if tp.exists(): src["tests/test_round23_foundations.py"]=sha256_file(tp)
    man={"lane":LANE,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":COMMAND,
         "test_command":TEST_COMMAND,"results_file":"data/results.json",
         "results_sha256":sha256_bytes(blob),"results_bytes":len(blob),
         "source_sha256":src,"check_count":results["summary"]["check_count"],
         "claim_count":claim_count(),"notes_file":"notes.md","parameters":sections.CAPS}
    (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
    print(json.dumps({"lane":LANE,"checks_passed":results["summary"]["checks_passed"],
                      "failed_checks":results["summary"]["failed_checks"],
                      "results_sha256":man["results_sha256"]},sort_keys=True))
if __name__=="__main__": main()
