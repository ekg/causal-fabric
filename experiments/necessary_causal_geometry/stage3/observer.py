#!/usr/bin/env python3
"""Public-only observer over continuous BD_m(r,q) class using m,h1,support_edges."""
import argparse,json,math
from fractions import Fraction
from pathlib import Path

def _frac_sqrt(x):
    if x<0: return None
    num=x.numerator; den=x.denominator
    sn=math.isqrt(num); sd=math.isqrt(den)
    if sn*sn!=num or sd*sd!=den: return None
    return Fraction(sn,sd)

def _bd_support(m,r,q):
    dead=m+1; s=1-r-q; edges={(0,0),(dead,dead)}
    for i in range(1,m+1):
        if r>0: edges.add((i,i-1))
        if q>0: edges.add((i,i+1 if i<m else dead))
        if s>0: edges.add((i,i))
    return sorted([list(e) for e in edges])

def analyze_bd_case(obs):
    m=int(obs['m']); h1=Fraction(obs['h1']); edges={tuple(e) for e in obs.get('support_edges',[])}
    dead=m+1
    required={(0,0),(dead,dead)}
    optional=set()
    for i in range(1,m+1):
        required.add((i,i-1)); required.add((i,i+1 if i<m else dead)); optional.add((i,i))
    support_valid=required.issubset(edges) and edges.issubset(required|optional)
    self_present=all((i,i) in edges for i in range(1,m+1))
    self_absent=all((i,i) not in edges for i in range(1,m+1))
    if not support_valid or not (self_present or self_absent):
        missing=sorted([list(e) for e in required-edges]); extra=sorted([list(e) for e in edges-(required|optional)])
        return {'compatible':False,'reason':'support_edges_not_bd_structure','missing_edges':missing,'extra_edges':extra,'out_of_class_detected':True}
    if not (0<h1<1):
        return {'compatible':False,'reason':'h1_out_of_open_interval','out_of_class_detected':True}
    rho=None
    if m==1:
        rho=h1/(1-h1)
    elif m==2:
        # (1-h)rho^2 + (1-h)rho - h = 0
        a=1-h1; D=a*a+4*a*h1; sq=_frac_sqrt(D)
        if sq is None:
            return {'compatible':False,'reason':'h1_quadratic_nonrational_root','discriminant':str(D),'out_of_class_detected':True}
        rho=(-a+sq)/(2*a)
        if rho<=0:
            return {'compatible':False,'reason':'ratio_nonpositive','out_of_class_detected':True}
    else:
        return {'compatible':False,'reason':'m_outside_exact_root_solver_scope','out_of_class_detected':True}
    qmax=Fraction(1,1)/(1+rho)
    return {'compatible':True,'m':m,'h1':str(h1),'ratio':str(rho),'q_interval':['0',str(qmax)],
      'q_interval_open_upper':bool(self_present),'self_loop_present':bool(self_present),
      'version_space_cardinality':'continuum_interval' if self_present else 'singleton_scale',
      'version_space_representation':f'q in (0,{qmax}), r={rho}*q (self loops present => s>0)' if self_present else f'q={qmax}, r={rho}*q (s=0)',
      'coverage_measure':str(qmax),'support_edges':sorted([list(e) for e in edges]),'out_of_class_detected':False}

def _bd_h_vector_from_ratio(m,rho):
    if rho<=0: return None
    if rho==1: return [Fraction(m+1-i,m+1) for i in range(1,m+1)]
    def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
    S=geom(0,m); return [geom(i,m)/S for i in range(1,m+1)]

def bd_predictions(analysis,heldout_queries):
    out={}
    if not analysis.get('compatible'):
        return {q:None for q in heldout_queries}
    rho=Fraction(analysis['ratio']); m=analysis['m']; hv=_bd_h_vector_from_ratio(m,rho)
    full=[Fraction(1)]+hv+[Fraction(0)] if hv is not None else None
    for q in heldout_queries:
        if q=='full_hitting_vector': out[q]=None if full is None else [str(x) for x in full]
        else: out[q]=None  # scale-dependent queries vary across continuum q interval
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
