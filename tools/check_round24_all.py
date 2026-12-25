#!/usr/bin/env python3
"""Verify Round-24 lane manifests, claims union, Lean metadata and historical prefix."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=["round24_reconcile","round24_foundations","round24_flagship","round24_graphs","round24_higher_order","round24_memory_rigidity","round24_spatial_geometry","round24_regularization_deadlines","round24_cadence_bridge","round24_nonshannon","round24_causal_lab","round24_sources","round24_adversarial_audit","round24_priority_time"]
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
 # union (lanes + MM metadata claims)
 merged=[]
 for lane in LANES: merged.extend(list(csv.DictReader((ROOT/"experiments"/lane/"claims.tsv").open(newline="",encoding="utf-8"),delimiter="\t")))
 mm=list(csv.DictReader((ROOT/"proofs/lean_mathlib/causal_organization_metadata/claims.tsv").open(newline="",encoding="utf-8"),delimiter="\t"))
 merged.extend(mm)
 committed=list(csv.DictReader((ROOT/"claims_round24.tsv").open(newline="",encoding="utf-8"),delimiter="\t"))
 norm=lambda rows:[{k:(r.get(k) or "").strip() for k in ["id","claim","status","evidence","source","assumptions","strongest_objection","owner","round"]} for r in rows]
 if norm(merged)!=norm(committed): errs.append("claims_round24_union")
 # root historical claims strictly preserved
 import subprocess
 base=subprocess.check_output(["git","show","f92944e:claims.tsv"],cwd=str(ROOT))
 cur=(ROOT/"claims.tsv").read_bytes()
 if cur!=base: errs.append("root_claims_not_byte_identical_f92944e")
 root_rows=max(0,len(cur.splitlines())-1)
 # lean modules nested
 mods=["CausalEvent","CausalDelay","CausalGraph","CausalMemory","CausalSpatial","CausalRegularization","CausalCommitment","CausalCadenceBridge","CausalBinaryCode","CausalPriority","CausalProjective","CausalGraphDefs","CausalHigherOrder"]
 if not all((ROOT/"proofs/lean_mathlib/NecessaryOrganizationMathlib/CausalOrganization"/f"{m}.lean").exists() for m in mods): errs.append("lean_modules")
 docs=all((ROOT/f).exists() for f in ["manuscript_round24.md","manuscript_necessary_organization_round24.md","report_round24.md","notes/coordinator_round24.md","claims_round24.tsv"])
 return {"overall":"PASS" if not errs else "FAIL","lanes":LANES,"hashes":total_hashes,"claims":total_claims,"root_rows":root_rows,"docs":docs,"errors":errs}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--json",action="store_true"); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else ("PASS" if out["overall"]=="PASS" else "FAIL "+"; ".join(out["errors"][:12])))
 return 0 if out["overall"]=="PASS" else 1
if __name__=="__main__": sys.exit(main())
