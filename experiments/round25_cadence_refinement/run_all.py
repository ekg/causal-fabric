import hashlib,json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent; REL=LANE_DIR.relative_to(ROOT)
SRC=["__init__.py","core.py","sections.py","run_all.py","notes.md","claims.tsv"]
def bh(x): return hashlib.sha256(x).hexdigest()
def main():
 res=sections.build_results(); d=LANE_DIR/"data"; d.mkdir(exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2,default=str)+"\n").encode(); (d/"results.json").write_bytes(blob)
 src={str((REL/n).as_posix()):bh((LANE_DIR/n).read_bytes()) for n in SRC if (LANE_DIR/n).exists()}
 man={"lane":LANE_DIR.name,"owner":"round25-cadence-refinement","round":25,"prefix":"R25CAD-","command":"python3 -m experiments.round25_cadence_refinement.run_all","test_command":"python3 -m pytest -q round25_tests/test_round25_cadence_refinement.py","results_file":"data/results.json","results_sha256":bh(blob),"results_bytes":len(blob),"source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":len((LANE_DIR/"claims.tsv").read_text().splitlines())-1,"parameters":sections.CAPS}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
 print(json.dumps({"lane":LANE_DIR.name,"checks_passed":res["summary"]["checks_passed"],"failed_checks":res["summary"]["failed_checks"]},sort_keys=True))
if __name__=="__main__": main()
