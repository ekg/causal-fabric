from __future__ import annotations
import hashlib,json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent; REL=LANE_DIR.relative_to(ROOT)
SRC=["__init__.py","core.py","sections.py","run_all.py","notes.md","claims.tsv","data/fetched_sources.json"]
def bh(b): return hashlib.sha256(b).hexdigest()
def main():
 res=sections.build_results(); d=LANE_DIR/"data"; d.mkdir(exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2,default=str)+"\n").encode(); (d/"results.json").write_bytes(blob)
 src={str((REL/n).as_posix()):bh((LANE_DIR/n).read_bytes()) for n in SRC if (LANE_DIR/n).exists()}
 man={"lane":LANE_DIR.name,"owner":"round26-sources","round":26,"prefix":"R26SRC-","command":"python3 -m experiments.round26_sources.run_all","test_command":"python3 -m pytest -q round26_tests","results_file":"data/results.json","results_sha256":bh(blob),"results_bytes":len(blob),"source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":max(0,len((LANE_DIR/"claims.tsv").read_text().splitlines())-1),"parameters":sections.CAPS}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
 (LANE_DIR/"notes.md").write_text('''# Round-26 primary sources and novelty

Revalidates all 26 inherited Round-25 records and adds three fetched primary PDFs:
Curtis-Drew-Li-Pragel on central groupoids/zero-one A^2=J, Boykett's orderly
enumeration of central groupoids, and Oliveira on finite Markov-chain mixing and
hitting times.  The conservative eight-row Round-26 novelty matrix records
prior-art caveats and makes no priority claim.  Genesis of the exact transition
classification/prior art was explicitly checked before claiming Round-26
results as original.
''')
 print(json.dumps({"lane":LANE_DIR.name,"checks_passed":res["summary"]["checks_passed"],"failed_checks":res["summary"]["failed_checks"]},sort_keys=True))
if __name__=="__main__": main()
