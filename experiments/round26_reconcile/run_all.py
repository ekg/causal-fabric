from __future__ import annotations
import hashlib,json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent; REL=LANE_DIR.relative_to(ROOT)
PREFIX="R26REC-"; OWNER="round26-reconcile"; ROUND=26
SRC=["__init__.py","core.py","sections.py","nonvacuity_audit.py","run_all.py","notes.md","claims.tsv","affected_claims.tsv"]
def bh(b): return hashlib.sha256(b).hexdigest()
def fh(p): return bh(p.read_bytes())
def main():
 res=sections.build_results(); d=LANE_DIR/"data"; d.mkdir(exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2,default=str)+"\n").encode(); (d/"results.json").write_bytes(blob)
 src={str((REL/n).as_posix()):fh(LANE_DIR/n) for n in SRC if (LANE_DIR/n).exists()}
 man={"lane":LANE_DIR.name,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":"python3 -m experiments.round26_reconcile.run_all","test_command":"python3 -m pytest -q round26_tests","results_file":"data/results.json","results_sha256":bh(blob),"results_bytes":len(blob),"source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":max(0,len((LANE_DIR/"claims.tsv").read_text().splitlines())-1),"parameters":sections.CAPS}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
 (LANE_DIR/"notes.md").write_text('''# Round-26 reconciliation and vacuity remediation

Baseline: clean approved Round-25 commit `d025a7b`; root `claims.tsv` remains
byte-identical.  The historical `Round25/CausalTimeVarying.lean` file is
preserved unchanged as a recorded counterexample.  Its `PhasedCausalEncoder`
combines a finite state space with a strictly increasing phase counter and is
formally shown empty for every nonempty source alphabet in
`Round26/CausalTimeVaryingRemediation.lean` (`phasedCausalEncoder_impossible`).
All Round-25 declarations depending on that empty structure are explicitly
listed as vacuous.  The replacement `ReachableSliceEncoder` has an unrestricted
state type, finite phase slices, derived phase advancing per step, an explicit
inhabited example, a saturated binary D=0 example, a lifted saturated projective
D=1 example, and the genuine phase-D slice lower bound
`reachableSlice_memory_lower_bound`.
''')
 print(json.dumps({"lane":LANE_DIR.name,"checks_passed":res["summary"]["checks_passed"],"failed_checks":res["summary"]["failed_checks"]},sort_keys=True))
if __name__=="__main__": main()
