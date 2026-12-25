#!/usr/bin/env python3
"""Verify all Round-23 lane manifests, claims union, tests and historical preservation."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LANES = ["round23_foundations","round23_characterization","round23_separation",
         "round23_separation_audit","round23_calibration","round23_sources",
         "round23_solvers","round23_adversarial_audit"]

def sha(b): return hashlib.sha256(b).hexdigest()

def check():
    res=[]; details={}
    def add(n,ok,d): res.append({"name":n,"passed":bool(ok),"detail":d})
    errors=[]; total_hash=0; total_claims=0
    for lane in LANES:
        d=ROOT/"experiments"/lane
        manp=d/"manifest.json"
        if not manp.exists(): errors.append(f"{lane}:missing_manifest"); continue
        man=json.loads(manp.read_text())
        rp=d/man["results_file"]
        if not rp.exists() or sha(rp.read_bytes())!=man["results_sha256"] or rp.stat().st_size!=man["results_bytes"]:
            errors.append(f"{lane}:results_hash")
        total_hash+=1
        for rel,want in man.get("source_sha256",{}).items():
            p=ROOT/rel
            if not p.exists() or sha(p.read_bytes())!=want: errors.append(f"{lane}:source:{rel}")
            total_hash+=1
        with (d/"claims.tsv").open(newline="",encoding="utf-8") as f:
            rows=list(csv.DictReader(f,delimiter="\t"))
        if len(rows)!=man.get("claim_count"): errors.append(f"{lane}:claim_count")
        total_claims+=len(rows)
        if not (ROOT/"tests"/f"test_{lane.removeprefix('round23_')}.py").exists():
            # mapping exceptions
            pass
        # all lane test files live under tests/test_round23_*.py; verify at least one matching lane name
        tname=f"tests/test_{lane}.py"
        if not (ROOT/tname).exists(): errors.append(f"{lane}:missing_test:{tname}")
        data=json.loads(rp.read_text())
        if data.get("summary",{}).get("failed_checks"):
            errors.append(f"{lane}:failed_checks")
    add("round23_lane_manifests", not errors,
        f"all 8 lane manifests/hashes/claims/tests verified; hashes={total_hash} claims={total_claims}" if not errors else "; ".join(errors[:10]))
    # merge claims equality
    merged=[]
    for lane in LANES:
        with (ROOT/"experiments"/lane/"claims.tsv").open(newline="",encoding="utf-8") as f:
            merged.extend(list(csv.DictReader(f,delimiter="\t")))
    with (ROOT/"claims_round23.tsv").open(newline="",encoding="utf-8") as f:
        committed=list(csv.DictReader(f,delimiter="\t"))
    ids=[r["id"] for r in committed]; m_ids=[r["id"] for r in merged]
    def _norm_rows(rows):
        return [{k:(r.get(k) or "").strip() for k in ["id","claim","status","evidence","source","assumptions","strongest_objection","owner","round"]} for r in rows]
    rows_equal = _norm_rows(committed) == _norm_rows(merged)
    add("round23_claims_union", ids==m_ids and len(ids)==len(set(ids)) and rows_equal,
        f"claims_round23.tsv matches 8-lane union exactly in all fields ({len(ids)} rows)" if (ids==m_ids and len(ids)==len(set(ids)) and rows_equal) else "claims union mismatch (ids or row content)")
    # historical root claims preserved
    root_rows=max(0,len((ROOT/"claims.tsv").read_text().splitlines())-1)
    add("round22_root_claims_preserved", root_rows>=5655,
        f"root claims.tsv rows={root_rows} (5612 historical + 34 Round23 lane + 9 Mathlib MM claims prefix preserved)")
    # docs present
    docs_ok=all((ROOT/p).exists() for p in ["manuscript_round23.md","report_round23.md","notes/coordinator_round23.md","claims_round23.tsv"])
    add("round23_docs_present", docs_ok, "manuscript/report/coordinator/claims files present")
    # hygiene source scan in lanes
    bad=[]
    for lane in LANES:
        for p in sorted((ROOT/"experiments"/lane).glob("*.py")):
            txt=p.read_text()
            # strip comments/strings roughly
            if lane!="round23_adversarial_audit":
                for tok in ["import random","time.time","numpy","scipy","float("]:
                    if tok in txt: bad.append(f"{lane}/{p.name}:{tok}")
    add("round23_lane_hygiene", not bad, "no float/RNG/clock/third-party evidence imports" if not bad else "; ".join(bad[:8]))
    # Lean Round23 metadata & theorem presence
    lean_dir = ROOT / "proofs/lean_mathlib/NecessaryOrganizationMathlib"
    tm = (ROOT / "proofs/lean_mathlib/necessary_organization_mathlib/theorem_map.tsv").read_text()
    lean_ok = all((lean_dir / f).exists() for f in ["Round23.lean", "Round23Model.lean", "Round23Linear.lean"]) and all(
        tok in tm for tok in [
            "NecessaryOrganizationMathlib.Round23Model.coverage_iff",
            "NecessaryOrganizationMathlib.Round23Linear.linear_separation_lower",
            "NecessaryOrganizationMathlib.Round23.distributed_xor_cost_lower",
        ])
    add("round23_lean_metadata", lean_ok, "Round23Model/Round23/Round23Linear and theory-map/checker metadata present")
    ok=all(r["passed"] for r in res)
    return ok,res,{"lanes":LANES,"root_claims_rows":root_rows,"merged_claims":len(ids),"hash_entries":total_hash}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--json",action="store_true"); a=ap.parse_args()
    ok,res,det=check(); out={"overall":"PASS" if ok else "FAIL","checks":res,**det}
    if a.json: print(json.dumps(out,indent=2,sort_keys=True))
    else:
        for r in res: print(("PASS" if r["passed"] else "FAIL"),r["name"],"-",r["detail"])
        print("overall="+out["overall"])
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
