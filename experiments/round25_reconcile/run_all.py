from __future__ import annotations
import hashlib,json
from pathlib import Path
from . import sections
ROOT=Path(__file__).resolve().parents[2]; LANE_DIR=Path(__file__).resolve().parent; REL=LANE_DIR.relative_to(ROOT)
PREFIX="R25REC-"; OWNER="round25-reconcile"; ROUND=25
SRC=["__init__.py","core.py","sections.py","run_all.py","notes.md","errata.md","claims.tsv"]
def bh(b): return hashlib.sha256(b).hexdigest()
def fh(p): return bh(p.read_bytes())
def main():
 res=sections.build_results(); d=LANE_DIR/"data"; d.mkdir(exist_ok=True)
 blob=(json.dumps(res,sort_keys=True,indent=2,default=str)+"\n").encode(); (d/"results.json").write_bytes(blob)
 src={str((REL/n).as_posix()):fh(LANE_DIR/n) for n in SRC if (LANE_DIR/n).exists()}
 from . import core as _core
 for _rel in _core.VENDOR_FILES:
  _local=str((Path(_core.VENDOR_ROOT)/(_rel[len("Cadence/"):] if _rel.startswith("Cadence/") else _rel)).as_posix())
  _p=ROOT/_local
  if _p.exists(): src[_local]=fh(_p)
 man={"lane":LANE_DIR.name,"owner":OWNER,"round":ROUND,"prefix":PREFIX,"command":"python3 -m experiments.round25_reconcile.run_all","test_command":"python3 -m pytest -q round25_tests/test_round25_reconcile.py","results_file":"data/results.json","results_sha256":bh(blob),"results_bytes":len(blob),"source_sha256":src,"check_count":res["summary"]["check_count"],"claim_count":max(0,len((LANE_DIR/"claims.tsv").read_text().splitlines())-1),"parameters":sections.CAPS}
 (LANE_DIR/"manifest.json").write_text(json.dumps(man,sort_keys=True,indent=2)+"\n")
 print(json.dumps({"lane":LANE_DIR.name,"checks_passed":res["summary"]["checks_passed"],"failed_checks":res["summary"]["failed_checks"]},sort_keys=True))
if __name__=="__main__": main()
