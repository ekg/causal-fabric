#!/usr/bin/env python3
"""Build top-level claims_round25.tsv from six Round-25 lanes + R25 MM metadata; leave historical claims.tsv untouched."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=['round25_reconcile','round25_memory','round25_networks','round25_cadence_refinement','round25_crossdomain','round25_sources','round25_adversarial_audit']
COLS=['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']
def main():
 rows=[]
 for rel in [f'experiments/{l}/claims.tsv' for l in LANES]+['proofs/lean_mathlib/round25_metadata/claims.tsv']:
  with (ROOT/rel).open(newline='',encoding='utf-8') as f:
   for r in csv.DictReader(f,delimiter='\t'): rows.append({c:(r.get(c) or '').strip() for c in COLS})
 out=ROOT/'claims_round25.tsv'
 with out.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=COLS,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
 print(f'wrote {out.name} with {len(rows)} claims (historical claims.tsv untouched)')
if __name__=='__main__': main()
