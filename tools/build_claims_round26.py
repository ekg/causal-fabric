#!/usr/bin/env python3
"""Build top-level claims_round26.tsv; leave Round 1-25 ledgers untouched."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=['round26_reconcile','round26_lab','round26_sources','round26_adversarial_audit']
COLS=['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']
def main():
 rows=[]
 for rel in [f'experiments/{l}/claims.tsv' for l in LANES]+['proofs/lean_mathlib/round26_metadata/claims.tsv']:
  with (ROOT/rel).open(newline='',encoding='utf-8') as f:
   for r in csv.DictReader(f,delimiter='\t'): rows.append({c:(r.get(c) or '').strip() for c in COLS})
 out=ROOT/'claims_round26.tsv'
 with out.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=COLS,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
 print(f'wrote {out.name} with {len(rows)} claims (historical Round 1-25 ledgers untouched)')
if __name__=='__main__': main()
