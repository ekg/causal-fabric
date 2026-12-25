from __future__ import annotations
import hashlib,json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent; REL=LANE_DIR.relative_to(ROOT)
PREFIX="R26LAB-"; OWNER="round26-lab"; ROUND=26
SRC=["__init__.py","core.py","deep.py","sections.py","run_all.py","notes.md","claims.tsv","data/machine_library.json"]
def bh(b): return hashlib.sha256(b).hexdigest()
def fh(p): return bh(p.read_bytes())
def main():
 res=sections.build_results(); d=LANE_DIR/"data"; d.mkdir(exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2,default=str)+"\n").encode(); (d/"results.json").write_bytes(blob)
 src={str((REL/n).as_posix()):fh(LANE_DIR/n) for n in SRC if (LANE_DIR/n).exists()}
 man={"lane":LANE_DIR.name,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":"python3 -m experiments.round26_lab.run_all","test_command":"python3 -m pytest -q round26_tests","results_file":"data/results.json","results_sha256":bh(blob),"results_bytes":len(blob),"source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":max(0,len((LANE_DIR/"claims.tsv").read_text().splitlines())-1),"parameters":sections.CAPS}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
 (LANE_DIR/"notes.md").write_text('''# Round-26 exact laboratory

All computations use exact integer/Fraction arithmetic.  Checks cover:
- transition adjacency matrices `A^D=J_N`, row/column sums, zero-one structure and exact rational mixing for canonical projective encoders;
- cumulative-input recoding operational pair decoding, state count, transition matrix and failure of fixed-input shift-register conjugacy;
- exact prefix collision law `K_r(u,v)=q^(D+1-r)` for the projective family;
- exhaustive binary matrix enumeration `A^2=J_N` for N=2,3,4;
- exact counterexample to `M_q(D,S) <= (q+1)sqrt(S)` from projective subsets;
- finite causal interval transfer composition, two-source boundary product and geometry profiles;
- inverse reconstruction hierarchy and Lean nonvacuity/semantic audit.
''')
 print(json.dumps({"lane":LANE_DIR.name,"checks_passed":res["summary"]["checks_passed"],"failed_checks":res["summary"]["failed_checks"]},sort_keys=True))
if __name__=="__main__": main()
