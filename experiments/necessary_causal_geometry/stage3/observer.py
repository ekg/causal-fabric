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

def _support_damage_edges(m):
    dead=m+1; return {(i,(i+1 if i<m else dead)) for i in range(1,m+1)}
def _support_repair_edges(m): return {(i,i-1) for i in range(1,m+1)}
def _support_self_edges(m): return {(i,i) for i in range(1,m+1)}

def _positive_ratio_poly(m,h):
    # P(rho)= (1-h)*(rho+...+rho^m) - h = 0
    # return integer coefficients low->high and rational scalar removed
    coeff=[-h]+[1-h]*m
    lcm=1
    for c in coeff: lcm=lcm*c.denominator//math.gcd(lcm,c.denominator)
    ic=[int(c*lcm) for c in coeff]
    g=0
    for c in ic: g=math.gcd(g,abs(c))
    if g>1: ic=[c//g for c in ic]
    return ic

def _divisors(n):
    n=abs(n); out=set()
    if n==0: return {1}
    i=1
    while i*i<=n:
        if n%i==0: out.add(i); out.add(n//i)
        i+=1
    return out

def _rational_positive_root(m,h):
    ic=_positive_ratio_poly(m,h)
    if len(ic)-1>6: return None
    const=ic[0]; lead=ic[-1]
    if const==0: return None
    nums=_divisors(const); dens=_divisors(lead)
    for p in nums:
        for q in dens:
            rho=Fraction(p,q)
            val=sum(ic[k]*(rho**k) for k in range(len(ic)))
            if val==0: return rho
    return None

def analyze_bd_case(obs):
    m=int(obs['m']); h1=Fraction(obs['h1']); edges={tuple(e) for e in obs.get('support_edges',[])}
    dead=m+1
    req={(0,0),(dead,dead)}|_support_repair_edges(m)
    dmg=_support_damage_edges(m); selfe=_support_self_edges(m)
    allowed=req|dmg|selfe
    extra=edges-allowed; missing_req=req-edges
    dmg_present=dmg.issubset(edges); dmg_absent=edges.isdisjoint(dmg)
    self_present=selfe.issubset(edges); self_absent=edges.isdisjoint(selfe)
    if extra or missing_req or not (dmg_present or dmg_absent) or not (self_present or self_absent):
        return {'compatible':False,'reason':'support_edges_not_bd_structure','missing_edges':sorted([list(e) for e in missing_req]),
          'extra_edges':sorted([list(e) for e in extra]),'out_of_class_detected':True,
          'damage_edges_present':dmg_present,'self_loops_present':self_present}
    if not dmg_present:
        if h1!=1:
            return {'compatible':False,'reason':'q0_damage_absent_requires_h1_1','out_of_class_detected':True}
        r_iv=['0','1'] if self_present else ['1','1']
        return {'compatible':True,'m':m,'q': '0','r_interval':r_iv,'q_interval':['0','0'],
          'version_space_cardinality':'continuum_interval' if self_present else 'singleton_scale',
          'version_space_representation':'q=0, r in (0,1)' if self_present else 'q=0, r=1 (s=0)',
          'coverage_measure':'1' if self_present else '0','self_loop_present':self_present,
          'damage_edges_present':False,'support_edges':sorted([list(e) for e in edges]),'ratio':'q0','out_of_class_detected':False}
    if not (0<h1<1):
        return {'compatible':False,'reason':'h1_out_of_open_interval','out_of_class_detected':True}
    rho=_rational_positive_root(m,h1)
    if rho is not None:
        qmax=Fraction(1,1)/(1+rho)
        return {'compatible':True,'m':m,'h1':str(h1),'ratio':str(rho),'ratio_representation':'rational_root',
          'q_interval':['0',str(qmax)],'q_interval_open_upper':bool(self_present),'self_loop_present':bool(self_present),
          'version_space_cardinality':'continuum_interval' if self_present else 'singleton_scale',
          'version_space_representation':f'q in (0,{qmax}), r={rho}*q' if self_present else f'q={qmax}, r={rho}*q',
          'coverage_measure':str(qmax),'damage_edges_present':True,'support_edges':sorted([list(e) for e in edges]),'out_of_class_detected':False}
    # valid real positive root but irrational/algebraic not rational
    ic=_positive_ratio_poly(m,h1)
    return {'compatible':True,'m':m,'h1':str(h1),'ratio':'unique_positive_real_root','ratio_representation':'positive_root_of_polynomial',
      'ratio_polynomial_coeffs_low_to_high':ic,'q_interval':None,'q_interval_open_upper':bool(self_present),'self_loop_present':bool(self_present),
      'version_space_cardinality':'continuum_interval','version_space_representation':'rho unique positive root of P(rho)=0; q in (0,1/(1+rho))',
      'coverage_measure':'1/(1+rho)','damage_edges_present':True,'support_edges':sorted([list(e) for e in edges]),'out_of_class_detected':False}

def _bd_h_vector_from_ratio(m,rho):
    if rho<=0: return None
    if rho==1: return [Fraction(m+1-i,m+1) for i in range(1,m+1)]
    def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
    S=geom(0,m); return [geom(i,m)/S for i in range(1,m+1)]

def bd_predictions(analysis,heldout_queries):
    out={q:None for q in heldout_queries}
    if not analysis.get('compatible'): return out
    if analysis.get('ratio')=='q0':
        out['full_hitting_vector']=['1']*(analysis['m']+1)+['0']; return out
    if analysis.get('ratio_representation')!='rational_root': return out
    rho=Fraction(analysis['ratio']); m=analysis['m']; hv=_bd_h_vector_from_ratio(m,rho)
    if hv is not None: out['full_hitting_vector']=[str(x) for x in [Fraction(1)]+hv+[Fraction(0)]]
    return out

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--public-dir',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
    pd=Path(a.public_dir); cls=json.loads((pd/'class_commit.json').read_text()); corpus=json.loads((pd/'public_corpus.json').read_text())
    out={'schema':'nrg-stage3-observer-v1','hypothesis_class':'BD_m(r,q) infinite/continuous','cases':{}}
    for cid,rec in sorted(corpus['cases'].items()):
        an=analyze_bd_case(rec['observation']); pred=bd_predictions(an,cls['heldout_queries'])
        out['cases'][cid]={'version_space':an,'heldout_predictions':pred,'out_of_class_detected':an.get('out_of_class_detected',False)}
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__': main()
