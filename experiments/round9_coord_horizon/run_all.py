from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round9_coord_horizon import core
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    res=core.run_all()
    data=BASE/"data"; data.mkdir(exist_ok=True)
    rp=data/"results.json"
    rp.write_text(json.dumps(res, indent=2, sort_keys=True)+"\n")
    srcs={}
    for rel in ["experiments/round9_coord_horizon/core.py","experiments/round9_coord_horizon/run_all.py","tests/test_round9_coord_horizon.py","experiments/round9_coord_horizon/notes.md"]:
        p=ROOT/rel
        if p.exists(): srcs[rel]=sha(p)
    manifest={"lane":"round9_coord_horizon","results_file":"data/results.json","results_sha256":sha(rp),"source_sha256":srcs,"command":"python3 -m experiments.round9_coord_horizon.run_all"}
    (BASE/"manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n")
    print("coord_horizon checks",res["rank_checks"],"failures",len(res["rank_failures"]),"strict_compression",res["strict_compression_cases"])
if __name__=="__main__": main()
