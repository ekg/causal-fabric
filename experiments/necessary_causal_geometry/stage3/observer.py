#!/usr/bin/env python3
"""Public-only observer over continuous birth-death hypothesis class BD_m(r,q)."""
import argparse,json
from fractions import Fraction
from pathlib import Path

def analyze_bd_case(obs):
    m=int(obs['m']); h=[Fraction(x) for x in obs['h']]
    if len(h)!=m: return {'compatible':False,'reason':'h_length_mismatch','out_of_class_detected':True}
    # BD_m hitting vector has h0=1, h_{m+1}=0, strictly decreasing and constant difference ratio rho=r/q>0
    full=[Fraction(1)]+h+[Fraction(0)]
    deltas=[full[i+1]-full[i] for i in range(m+1)]
    if all(x==1 for x in h):
        # q=0 boundary family (r>0,q=0) excluded by strict ratio but is a limiting class member; treat as compatible q=0 with continuum r in (0,1]
        return {'compatible':True,'m':m,'ratio':'infinity','q_interval':['0','0'],'r_interval':['0','1'],'version_space_cardinality':'continuum','version_space_representation':'q=0, r in (0,1]','coverage_measure':'1','out_of_class_detected':False,'h':[str(x) for x in h]}
    if any(d==0 for d in deltas): return {'compatible':False,'reason':'zero_delta_not_bd_positive_ratio','out_of_class_detected':True}
    ratios=[]
    ok=True
    for i in range(m):
        if deltas[i]==0: ok=False; break
        rho=deltas[i+1]/deltas[i]
        if rho<=0: ok=False; break
        ratios.append(rho)
    if not ok or any(r!=ratios[0] for r in ratios) or any(not (0 < h[i] < 1) for i in range(m)) or any(h[i+1]>=h[i] for i in range(m-1)):
        return {'compatible':False,'reason':'ratio_invariant_failure','deltas':[str(d) for d in deltas],'ratios':[str(r) for r in ratios],'out_of_class_detected':True}
    rho=ratios[0]; qmax=Fraction(1,1)/(1+rho)
    return {'compatible':True,'m':m,'ratio':str(rho),'q_interval':['0',str(qmax)],'r_interval':['0',str(rho*qmax)],'version_space_cardinality':'continuum','version_space_representation':f'q in (0,{qmax}], r={rho}*q','coverage_measure':str(qmax),'out_of_class_detected':False,'h':[str(x) for x in h]}

def bd_predictions(analysis,heldout_queries):
    out={}
    if not analysis.get('compatible'):
        for q in heldout_queries: out[q]=None
        return out
    m=analysis['m']; h=[Fraction(x) for x in analysis['h']]
    rho=analysis['ratio']; qmax=Fraction(analysis['q_interval'][1])
    for qname in heldout_queries:
        if qname=='hitting_probability_vector':
            out[qname]=[str(x) for x in [Fraction(1)]+h+[Fraction(0)]]
        elif qname in ('repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1'):
            if rho=='infinity':
                # q=0 scale interval r in (0,1]; repair varies, damage0 fixed, hitwithin2 depends r
                if qname=='damage_prob_from_state1': out[qname]='0'
                else: out[qname]=None
            else:
                # scales vary over continuum q in (0,qmax], so abstain
                out[qname]=None
        else: out[qname]=None
    return out

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--public-dir',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
    pd=Path(a.public_dir); cls=json.loads((pd/'class_commit.json').read_text()); corpus=json.loads((pd/'public_corpus.json').read_text())
    out={'schema':'nrg-stage3-observer-v1','hypothesis_class':'BD_m(r,q) infinite/continuous','cases':{}}
    for cid,rec in sorted(corpus['cases'].items()):
        an=analyze_bd_case(rec['observation'])
        pred=bd_predictions(an,cls['heldout_queries'])
        out['cases'][cid]={'version_space':an,'heldout_predictions':pred,'out_of_class_detected':an.get('out_of_class_detected',False)}
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__': main()
