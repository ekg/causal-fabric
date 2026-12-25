#!/usr/bin/env python3
"""Verify Round-24 lane manifests, claims union, Lean metadata and historical prefix."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=["round24_reconcile","round24_foundations","round24_flagship","round24_graphs","round24_higher_order","round24_memory_rigidity","round24_spatial_geometry","round24_regularization_deadlines","round24_cadence_bridge","round24_nonshannon","round24_causal_lab","round24_sources","round24_adversarial_audit"]
def sh(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 errs=[]; total_hashes=0; total_claims=0
 for lane in LANES:
  d=ROOT/"experiments"/lane; mp=d/"manifest.json"
  if not mp.exists(): errs.append(f"{lane}:no_manifest"); continue
  m=json.loads(mp.read_text()); rp=d/m["results_file"]
  if not rp.exists() or sh(rp)!=m["results_sha256"] or rp.stat().st_size!=m["results_bytes"]: errs.append(f"{lane}:results_hash")
  total_hashes+=1
  for rel,want in m.get("source_sha256",{}).items():
   p=ROOT/rel
   if not p.exists() or sh(p)!=want: errs.append(f"{lane}:source:{rel}")
   total_hashes+=1
  rows=list(csv.DictReader((d/"claims.tsv").open(newline="",encoding="utf-8"),delimiter="\t"))
  if len(rows)!=m.get("claim_count"): errs.append(f"{lane}:claim_count")
  total_claims+=len(rows)
  res=json.loads(rp.read_text())
  if res.get("summary",{}).get("failed_checks"): errs.append(f"{lane}:failed_checks")
 # union
 merged=[]
 for lane in LANES: merged.extend(list(csv.DictReader((ROOT/"experiments"/lane/"claims.tsv").open(newline="",encoding="utf-8"),delimiter="\t")))
 committed=list(csv.DictReader((ROOT/"claims_round24.tsv").open(newline="",encoding="utf-8"),delimiter="\t"))
 norm=lambda rows:[{k:(r.get(k) or "").strip() for k in ["id","claim","status","evidence","source","assumptions","strongest_objection","owner","round"]} for r in rows]
 if norm(merged)!=norm(committed): errs.append("claims_round24_union")
 root_rows=max(0,len((ROOT/"claims.tsv").read_text().splitlines())-1)
 if root_rows!=5734: errs.append(f"root_rows:{root_rows}")
 # lean modules
 mods=["CausalEvent","CausalDelay","CausalGraph","CausalMemory","CausalSpatial","CausalRegularization","CausalCommitment","CausalCadenceBridge","CausalBinaryCode"]
 if not all((ROOT/"proofs/lean_mathlib/NecessaryOrganizationMathlib"/f"{m}.lean").exists() for m in mods): errs.append("lean_modules")
 docs=all((ROOT/f).exists() for f in ["manuscript_round24.md","report_round24.md","notes/coordinator_round24.md","claims_round24.tsv"])
 return {"overall":"PASS" if not errs else "FAIL","lanes":LANES,"hashes":total_hashes,"claims":total_claims,"root_rows":root_rows,"docs":docs,"errors":errs}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--json",action="store_true"); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else ("PASS" if out["overall"]=="PASS" else "FAIL "+"; ".join(out["errors"][:12])))
 return 0 if out["overall"]=="PASS" else 1
if __name__=="__main__": sys.exit(main())
