#!/usr/bin/env python3
"""Public-only observer over continuous BD_m(r,q) class.

Public observation schema: m, h1, support_edges, conditional_leave_constant,
leave_rate_ratio_uniform. The two booleans are exact behavioral invariants of
the observed transition law: all states' conditional leave-repair probability
r_i/(r_i+q_i) equal, and all states' total leave rates r_i+q_i equal. For a
valid BD support shape, both true imply the rows are homogeneous up to the
unknown global scale q, giving an exact behavioral-membership certificate.
"""
import argparse,json,math
from fractions import Fraction
from pathlib import Path

def _frac_sqrt(x):
    if x<0: return None
    num=x.numerator; den=x.denominator
    sn=math.isqrt(num); sd=math.isqrt(den)
    if sn*sn!=num or sd*sd!=den: return None
    return Fraction(sn,sd)

def _support_damage_edges(m): return {(i,(i+1 if i<m else m+1)) for i in range(1,m+1)}
def _support_repair_edges(m): return {(i,i-1) for i in range(1,m+1)}
def _support_self_edges(m): return {(i,i) for i in range(1,m+1)}

def _positive_ratio_poly(m,h):
    # P(rho)= (1-h)*(rho+...+rho^m) - h = 0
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
    for p in _divisors(const):
        for q in _divisors(lead):
            rho=Fraction(p,q)
            val=sum(ic[k]*(rho**k) for k in range(len(ic)))
            if val==0: return rho
    return None

def _out(obs,m,edges,reason,**extra):
    d={'compatible':False,'out_of_class_detected':True,'reason':reason,'m':m,
       'behavioral_membership_certified':False,'support_edges':sorted([list(e) for e in edges])}
    d.update(extra); return d

def analyze_bd_case(obs):
    m=int(obs['m']); h1=Fraction(obs['h1']); edges={tuple(e) for e in obs.get('support_edges',[])}
    dead=m+1
    req={(0,0),(dead,dead)}|_support_repair_edges(m)
    dmg=_support_damage_edges(m); selfe=_support_self_edges(m)
    allowed=req|dmg|selfe
    extra=edges-allowed; missing_req=req-edges
    dmg_present=dmg.issubset(edges); dmg_absent=edges.isdisjoint(dmg)
    self_present=selfe.issubset(edges); self_absent=edges.isdisjoint(selfe)
    support_valid_bd=not extra and not missing_req and (dmg_present or dmg_absent) and (self_present or self_absent)
    leave_const=obs.get('conditional_leave_constant') is True
    rate_uniform=obs.get('leave_rate_ratio_uniform') is True
    common={'support_edges_valid_bd':support_valid_bd,'conditional_leave_constant':leave_const,
            'leave_rate_ratio_uniform':rate_uniform,'damage_edges_present':dmg_present,
            'self_loops_present':self_present,'missing_edges':sorted([list(e) for e in missing_req]),
            'extra_edges':sorted([list(e) for e in extra])}
    if not support_valid_bd:
        return _out(obs,m,edges,'support_edges_not_bd_structure',**common)
    if not leave_const:
        return _out(obs,m,edges,'conditional_leave_profile_not_constant_bd',**common)
    if not rate_uniform:
        return _out(obs,m,edges,'leave_rate_ratio_profile_not_uniform_bd',**common)
    if not dmg_present:
        if h1!=1:
            return _out(obs,m,edges,'q0_damage_absent_requires_h1_1',**common)
        continuum=bool(self_present)
        card='continuum_interval' if continuum else 'singleton_scale'
        r_iv=['0','1'] if continuum else ['1','1']
        return {'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),'q':'0',
          'ratio':'q0','q_interval':['0','0'],'r_interval':r_iv,
          'version_space_cardinality':card,
          'version_space_representation':'q=0, r in (0,1)' if continuum else 'q=0, r=1 (s=0)',
          'coverage_measure':'1' if continuum else 'point',
          'behavioral_membership_certified':True,
          'membership_certificate':'valid BD_'+str(m)+' support, uniform leave profile, q=0, h1=1; rows are r_i=r on repair edges and s=1-r on self edges, so model is BD_m(r,0) for all r in permitted interval',
          'self_loop_present':self_present,**common}
    if not (0<h1<1):
        return _out(obs,m,edges,'h1_out_of_open_interval',**common)
    rho=_rational_positive_root(m,h1)
    if rho is not None:
        qmax=Fraction(1,1)/(1+rho)
        continuum=bool(self_present)
        card='continuum_interval' if continuum else 'singleton_scale'
        return {'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),'ratio':str(rho),
          'ratio_representation':'rational_root','q_interval':['0',str(qmax)],
          'q_interval_open_upper':bool(self_present),'self_loop_present':bool(self_present),
          'version_space_cardinality':card,
          'version_space_representation':f'q in (0,{qmax}), r={rho}*q, s=1-(1+{rho})*q' if continuum else f'q={qmax}, r={rho}*q, s=0',
          'coverage_measure':str(qmax) if continuum else 'point',
          'behavioral_membership_certified':True,
          'membership_certificate':'valid BD_'+str(m)+' support + uniform conditional leave profile + uniform leave rate + h1 root rho='+str(rho)+'; all state rows equal (r,q,s)=(rho*q,q,1-(1+rho)q), so exact behavioral membership in BD_m(r,q) for q in version-space interval',
          **common}
    ic=_positive_ratio_poly(m,h1)
    continuum=bool(self_present)
    return {'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),
      'ratio':'unique_positive_real_root','ratio_representation':'positive_root_of_polynomial',
      'ratio_polynomial_coeffs_low_to_high':ic,'q_interval':None,
      'q_interval_open_upper':bool(self_present),'self_loop_present':bool(self_present),
      'version_space_cardinality':'continuum_interval' if continuum else 'singleton_scale',
      'version_space_representation':'rho unique positive root of P(rho)=0; q in (0,1/(1+rho))',
      'coverage_measure':'1/(1+rho)' if continuum else 'point',
      'behavioral_membership_certified':True,
      'membership_certificate':'valid BD_'+str(m)+' support + uniform profiles; h1 has unique positive real root rho of P(rho)=0; rows equal BD_m(rho*q,q) for q in permitted interval',
      **common}

def _bd_h_vector_from_ratio(m,rho):
    if rho<=0: return None
    if rho==1: return [Fraction(m+1-i,m+1) for i in range(1,m+1)]
    def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
    S=geom(0,m); return [geom(i,m)/S for i in range(1,m+1)]

def bd_predictions(analysis,heldout_queries):
    out={q:None for q in heldout_queries}
    if not analysis.get('compatible'): return out
    m=analysis['m']; card=analysis.get('version_space_cardinality')
    if analysis.get('ratio')=='q0':
        out['full_hitting_vector']=['1']*(m+1)+['0']
        if card=='singleton_scale':
            out['repair_prob_from_state1']='1'; out['damage_prob_from_state1']='0'
            out['hit_within_2_from_state1']='1'
        return out
    if analysis.get('ratio_representation')!='rational_root': return out
    rho=Fraction(analysis['ratio']); hv=_bd_h_vector_from_ratio(m,rho)
    if hv is not None: out['full_hitting_vector']=[str(x) for x in [Fraction(1)]+hv+[Fraction(0)]]
    if card=='singleton_scale':
        qscale=Fraction(1,1)/(1+rho); r=rho*qscale; s=Fraction(0)
        out['repair_prob_from_state1']=str(r); out['damage_prob_from_state1']=str(qscale)
        out['hit_within_2_from_state1']=str(r*(1+s))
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
