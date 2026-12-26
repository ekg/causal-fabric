"""Independent verifier for Round-34 exact lossless-memory synthesis."""
from __future__ import annotations
import copy
from itertools import product
from experiments.round26_round28.core import network_to_json
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.round34 import core

def _rs():
    return v30.residual_from_spec(core.RS.orig, core.RS.parts)

def _ready_vec(RS, X):
    v = 0
    enmasks = [sum(1 << q for q in range(RS['R']) if ((RS['masks'][q] >> a) & 1)) for a in range(RS['A'])]
    for a, en in enumerate(enmasks):
        if X & en: v |= 1 << a
    return v

_READY_CACHE={}
_FILTER_CACHE={}
def _rvec(RS,X):
    v=_READY_CACHE.get(X)
    if v is None:
        v=_ready_vec(RS,X); _READY_CACHE[X]=v
    return v
def independent_filtered_count(profile):
    key=tuple(profile)
    if key in _FILTER_CACHE: return _FILTER_CACHE[key]
    RS = _rs()
    opts = [v30.independent_local_options(RS, i, profile[i], distinct_only=True) for i in range(2)]
    if any(not o for o in opts):
        _FILTER_CACHE[key]=([len(o) for o in opts],0); return _FILTER_CACHE[key]
    # v30 independent_local_options returns [(assign, supports_tuple)]
    total = len(opts[0]) * len(opts[1]); filt = 0
    for _, F0 in opts[0]:
        for _, F1 in opts[1]:
            if (F0[0] & F1[0]) != (1 << RS['q0']): continue
            ok = True
            rv0=[_rvec(RS,X) for X in F0]
            rv1=[_rvec(RS,Y) for Y in F1]
            for ii,X in enumerate(F0):
                rx=rv0[ii]
                for jj,Y in enumerate(F1):
                    I = X & Y
                    if I:
                        if I.bit_count() != 1: ok = False; break
                        q = (I & -I).bit_length() - 1
                        if (rx & rv1[jj]) != RS['masks'][q]: ok = False; break
                if not ok: break
            if ok: filt += 1
    _FILTER_CACHE[key]=([len(o) for o in opts],filt)
    return _FILTER_CACHE[key]

def independent_cost(RS, profile):
    # recompute state count/bits/table/interface conventions independently
    A = RS['A']; k = RS['k']; per=[]; out_bits=0
    def clog2(n):
        b=0; x=1
        while x<n: x<<=1; b+=1
        return b
    for i in range(k):
        n=int(profile[i]); d=sum(1 for a in range(A) if i in RS['parts'][a])
        vals={RS['outputs'][q][i] for q in range(RS['R'])}
        ob=clog2(max(2,len(vals))); out_bits+=ob
        per.append({'component':i,'state_count':n,'state_bits':clog2(max(1,n)),
                    'participating_actions':d,'table_entries':n*d,
                    'table_entry_code_bits':clog2(n+1),'table_bits':n*d*clog2(n+1),
                    'output_bits_per_step':ob})
    totals={'state_count':sum(x['state_count'] for x in per),'state_bits':sum(x['state_bits'] for x in per),
            'table_entries':sum(x['table_entries'] for x in per),'table_bits':sum(x['table_bits'] for x in per),
            'output_bits_per_step':out_bits,'external_interface_bits_per_step':clog2(A+1)+out_bits,
            'internal_channel_bits_per_step':0,'synchronization_clock_bits':0}
    return per,totals

def verify_witness(RS, w, expected_lossless):
    profile = tuple(w.get('profile', []))
    if len(profile)!=2: return False, {'error':'profile_arity'}
    ok, info = v30.verify_network_realization(RS, w.get('network'), expected_profile=list(profile))
    if not ok: return False, {'error':'network_failed','detail':info}
    fib={q:set() for q in range(RS['R'])}
    for st,q in info.get('state_to_q',[]): fib[int(q)].add(tuple(int(x) for x in st))
    lossless=True
    for q,E in fib.items():
        box={(s,t) for s in range(profile[0]) for t in range(profile[1])
             if any(st[0]==s for st in E) and any(st[1]==t for st in E)}
        if box!=E: lossless=False; break
    if lossless != bool(expected_lossless): return False, {'error':'lossless_mismatch','actual':lossless}
    return True, {'profile':list(profile),'lossless':lossless,'reachable':len(info.get('state_to_q',[]))}

def verify_package(pkg):
    errs=[]; RS=_rs()
    # local small exclusions
    for i in range(2):
        for n in (1,2):
            if v30.independent_local_options(RS,i,n,distinct_only=True): errs.append('small_option_not_empty')
    # excluded profiles filter
    ex=pkg.get('excluded_lossless_certificate',{})
    if ex.get('ok') is not True: errs.append('excluded_ok')
    profs=ex.get('profiles',[])
    if len(profs)!=9 or {tuple(r.get('profile',[])) for r in profs} != {(a,b) for a in (3,4,5) for b in (3,4,5)}: errs.append('excluded_profile_count')
    for r in profs:
        p=tuple(r.get('profile',[]))
        if len(p)!=2: errs.append('excluded_profile_arity'); continue
        counts,filt=independent_filtered_count(p)
        if r.get('filtered_count')!=filt or filt!=0 or r.get('local_option_counts')!=counts:
            errs.append('excluded_profile_mismatch:'+str(list(p)))
        # total layouts count check
        if r.get('total_layouts')!=counts[0]*counts[1]: errs.append('excluded_total_mismatch')
    # witness replay
    un=pkg.get('unrestricted',{}); ls=pkg.get('lossless',{})
    for key,w,lossless in [('unrestricted_witness',un.get('witness'),False),
                           ('lossless_6_3',ls.get('witness_6_3'),True),
                           ('lossless_3_6',ls.get('witness_3_6'),True),
                           ('lossless_7_7',ls.get('witness_7_7'),True)]:
        if not w: errs.append('missing_'+key); continue
        ok,info=verify_witness(RS,w,lossless)
        if not ok: errs.append(key+':'+info.get('error','bad'))
    # budget rows
    rows=pkg.get('budget_rows',[])
    if len(rows)!=91: errs.append('row_count')
    seen=set()
    for row in rows:
        b=tuple(row.get('budget',[])); seen.add(b)
        s=b[0]+b[1]
        if s>14 or min(b)<1: errs.append('bad_budget')
        u=bool(b[0]>=3 and b[1]>=3); l=bool((b[0]>=6 and b[1]>=3) or (b[0]>=3 and b[1]>=6))
        if row.get('unrestricted_feasible')!=u or row.get('lossless_feasible')!=l: errs.append('row_class:'+str(b))
        if not u and not row.get('unrestricted_certificate'): errs.append('missing_u_cert')
        if u and row.get('unrestricted_witness_profile')!=[3,3]: errs.append('u_witness_bad')
        if not l:
            c=row.get('lossless_certificate') or {}
            if not c: errs.append('missing_l_cert')
            elif b[0]>=3 and b[1]>=3:
                cov=c.get('profiles_covered',[])
                want={(a,d) for a in (3,4,5) for d in (3,4,5) if a<=b[0] and d<=b[1]}
                got={tuple(r.get('profile',[])) for r in cov}
                if got!=want or any(r.get('filtered_count')!=0 for r in cov): errs.append('l_cert_cover_bad:'+str(b))
        else:
            lp=row.get('lossless_witness_profile')
            if lp not in ([6,3],[3,6]) or not all(a<=bb for a,bb in zip(lp,b)): errs.append('l_witness_bad')
            up=row.get('unrestricted_witness_profile')
            if up != [3,3] or not all(a<=bb for a,bb in zip(up,b)): errs.append('u_witness_bad')
    if len(seen)!=91: errs.append('budget_pairs_missing')
    # minima/premia/cost
    if un.get('componentwise_minimal_budgets')!=[[3,3]] or ls.get('componentwise_minimal_budgets')!=[[6,3],[3,6]]: errs.append('minimal_budgets')
    if un.get('min_peak')!=3 or un.get('min_total')!=6 or ls.get('min_peak')!=6 or ls.get('min_total')!=9: errs.append('scalar_optima')
    prem=pkg.get('correlation_elimination_premium',{})
    if prem.get('peak_states')!=3 or prem.get('total_states')!=3: errs.append('premium')
    costs=pkg.get('separated_cost_reports',{})
    for key,p in [('unrestricted_3_3',(3,3)),('lossless_6_3',(6,3)),('lossless_3_6',(3,6)),('replicated_7_7',(7,7))]:
        _,tot=independent_cost(RS,p)
        if costs.get(key,{}).get('totals')!=tot: errs.append('cost_'+key)
    reg=pkg.get('complete_search_regression',{})
    if not (reg.get('ok') is True and reg.get('filter_passed') is True and reg.get('complete_search_found_lossless') is True and reg.get('network_verified') is True and reg.get('found_seen')==6):
        errs.append('complete_search_regression')
    return not errs, {'errors':errs}

def verify_tamper_set(pkg):
    tests=[]
    for key,val in [('unrestricted.min_peak',4),('lossless.min_peak',5),('lossless.min_total',8),
                    ('correlation_elimination_premium.peak_states',0),
                    ('separated_cost_reports.lossless_6_3.totals.table_bits',0),
                    ('excluded_lossless_certificate.ok',False),
                    ('lossless.componentwise_minimal_budgets',[[5,5]])]:
        bad=copy.deepcopy(pkg); cur=bad
        parts=key.split('.')
        for q in parts[:-1]: cur=cur[q]
        cur[parts[-1]]=val
        ok,_=verify_package(bad); tests.append({'field':key,'rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); bad['budget_rows'][0]['lossless_feasible']=not bad['budget_rows'][0]['lossless_feasible']
    ok,_=verify_package(bad); tests.append({'field':'budget_rows[0].lossless_feasible','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); idx=next(i for i,r in enumerate(bad['budget_rows']) if r['unrestricted_feasible']); bad['budget_rows'][idx]['unrestricted_feasible']=False
    ok,_=verify_package(bad); tests.append({'field':'budget_rows.feasible_unrestricted_flip','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); bad['excluded_lossless_certificate']['profiles'][0]['filtered_count']=1
    ok,_=verify_package(bad); tests.append({'field':'excluded_profile.filtered_count','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); bad['lossless']['witness_6_3']['profile']=[5,5]
    ok,_=verify_package(bad); tests.append({'field':'lossless_witness.profile','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg)
    row=next(r for r in bad['budget_rows'] if r['budget']==[6,3]); row['lossless_witness_profile']=[3,6]
    ok,_=verify_package(bad); tests.append({'field':'budget_row.witness_outside_budget','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg)
    row=next(r for r in bad['budget_rows'] if r['budget']==[5,5]); row['lossless_certificate']['profiles_covered']=row['lossless_certificate']['profiles_covered'][:1]
    ok,_=verify_package(bad); tests.append({'field':'budget_row.incomplete_profile_coverage','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); bad['lossless']['witness_6_3']['network']=None
    ok,_=verify_package(bad); tests.append({'field':'lossless_witness.network','rejected':bool(not ok)})
    bad=copy.deepcopy(pkg); bad['budget_rows']=bad['budget_rows'][:-1]
    ok,_=verify_package(bad); tests.append({'field':'budget_rows.length','rejected':bool(not ok)})
    return {'all_rejected':all(t['rejected'] for t in tests),'count':len(tests),'tests':tests}
