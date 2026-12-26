#!/usr/bin/env python3
"""Standalone verifier for Round-29 self-contained cover lower-bound certificate.
Reads experiments/round26_round29/data/results.json certificate_data only and
recomputes all candidate-family exclusions up to size 6."""
import json,sys
from itertools import combinations
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'experiments/round26_round29/data/results.json').read_text())
C=d['checks']['six_event_cover_lower_bound']['components']
for comp in ['0','1']:
    cd=C[comp]['certificate_data']; masks=cd['candidate_masks']; allm=cd['all_mask']; init=cd['initial_mask']
    acts=cd['participating_actions']; steps=cd['step_targets']
    assert len(masks)==C[comp]['candidate_subsets']==26
    # Re-derive all candidate I-closed output/private-readiness-consistent subsets from spec data.
    sd=cd['spec_data']; R=cd['R']; maskss=sd['masks']; nxt=sd['nxt']; outputs=sd['outputs']; parts=[set(p) for p in sd['parts']]
    ci=int(comp)
    derived=[]
    for m in range(1,1<<R):
        qs=[q for q in range(R) if (m>>q)&1]
        ok=True
        for q in qs:
            for a in range(len(parts)):
                if ci not in parts[a] and ((maskss[q]>>a)&1) and nxt[q][a] not in qs:
                    ok=False; break
            if not ok: break
        if not ok: continue
        if len({outputs[q] for q in qs})>1: continue
        for a in range(len(parts)):
            if ci in parts[a] and len(parts[a])==1 and len({((maskss[q]>>a)&1) for q in qs})>1:
                ok=False; break
        if ok: derived.append(m)
    assert sorted(derived)==sorted(masks)
    valid_counts={}
    for m in range(1,7):
        valid=0; cnt=0
        for comb in combinations(range(len(masks)),m):
            cnt+=1
            union=0
            for idx in comb: union|=masks[idx]
            if union!=allm: continue
            if not any((init & ~masks[idx])==0 for idx in comb): continue
            ok=True
            for idx in comb:
                for a in acts:
                    need=steps[idx][str(a)]
                    if need and not any((need & ~masks[jdx])==0 for jdx in comb):
                        ok=False; break
                if not ok: break
            if ok: valid+=1
        assert cnt==C[comp]['families_checked_by_size'][str(m)]
        assert valid==C[comp]['valid_families_by_size'][str(m)]
        if m<=5: assert valid==0
        valid_counts[m]=valid
    assert valid_counts[6]>0
    print('component',comp,'PASS families checked through size6; valid:',valid_counts)
print('ROUND29 COVER CERTIFICATE PASS')
