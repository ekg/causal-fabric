#!/usr/bin/env python3
"""Build top-level claims_round24.tsv from 14 lane ledgers + Lean MM metadata; leave historical claims.tsv untouched."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=['round24_reconcile','round24_foundations','round24_flagship','round24_graphs','round24_higher_order','round24_memory_rigidity','round24_spatial_geometry','round24_regularization_deadlines','round24_cadence_bridge','round24_nonshannon','round24_causal_lab','round24_sources','round24_adversarial_audit','round24_priority_time']
COLS=['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']
def main():
 rows=[]
 for rel in [f'experiments/{l}/claims.tsv' for l in LANES]+['proofs/lean_mathlib/causal_organization_metadata/claims.tsv']:
  with (ROOT/rel).open(newline='',encoding='utf-8') as f:
   for r in csv.DictReader(f,delimiter='\t'):
    rows.append({c:(r.get(c) or '').strip() for c in COLS})
 out=ROOT/'claims_round24.tsv'
 with out.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=COLS,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
 print(f'wrote {out.name} with {len(rows)} claims (historical claims.tsv untouched)')
if __name__=='__main__': main()
