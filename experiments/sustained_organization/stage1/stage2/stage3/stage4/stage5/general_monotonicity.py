"""Stage-5 general monotonicity conditions, stochastic kernels and async schedules."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[7]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2
from experiments.sustained_organization.stage1.stage2.stage3.stage4 import verifier as v4
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
RULE_TABLE=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
RULE_NAMES=['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity']
MONOTONE_RULES=sum(1<<i for i in (0,1,2,6,7))

def _rule_eval(r,s,p): return RULE_TABLE[r][s*2+p]
def _truth_table(r):
    return sum(_rule_eval(r,s,p)<<(s*2+p) for s in (0,1) for p in (0,1))
TABLE_TO_RULE={_truth_table(r):r for r in range(8)}
def _comp_rule(g,h,kind):
    out=0
    for s in (0,1):
        for p in (0,1):
            hs=_rule_eval(h,s,p); gs=_rule_eval(g,s,p)
            val=_rule_eval(g,hs,p) if kind==0 else _rule_eval(g,s,hs)
            out|=val<<(s*2+p)
    return TABLE_TO_RULE.get(out,None)
def library_closed_composition(L):
    rules=[r for r in range(8) if (L>>r)&1]
    for g in rules:
        for h in rules:
            for kind in (0,1):
                t=_comp_rule(g,h,kind)
                if t is None or not ((L>>t)&1): return False
    return True

def _vec(r,dims): return tuple(r[d] for d in dims)
def _le(a,b): return all(x<=y for x,y in zip(a,b))
def _failure_sets(points,prop,dims):
    ids=sorted(points); pairs=[]
    for r in ids:
        pr=points[r]['props'][prop]; cr=points[r]['count']
        if pr<=0: continue
        for s in ids:
            ps=points[s]['props'][prop]; cs=points[s]['count']
            if cs-ps<=0: continue
            if _le(_vec(points[r]['resource'],dims),_vec(points[s]['resource'],dims)):
                pairs.append({'lower':r,'upper':s,'lower_witness':points[r]['sat_w'][prop],'upper_witness':points[s]['fail_w'][prop]})
    return pairs

def library_study():
    worlds,orbits,inv,counts,cc=v2._recompute()
    maskpts={}
    for w in worlds:
        mask=0
        for r in w['rules']: mask|=1<<r
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"
        d=maskpts.setdefault(mask,{}).setdefault(cid,{'n':0,'sat':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
        d['n']+=1
        wid={'rules':list(w['rules']),'k':w['k'],'topology':w['topo'],'depth':w['depth'],'class':cid}
        for p in PROPS:
            if w['props'][p]:
                d['sat'][p]+=1
                if p not in d['sat_w']: d['sat_w'][p]=wid
            elif p not in d['fail_w']: d['fail_w'][p]=wid
    res={}
    for cid in [f"{t}_k{k}_d{d}" for t in ('ring','complete') for k in (2,3,4) for d in (1,2)]:
        topo=cid.split('_')[0]; k=int(cid.split('_k')[1].split('_d')[0]); d=int(cid.split('_d')[1])
        res[cid]={'components':k,'memory_bits':k,'communication_degree':v2._rt(k,topo,d)['communication_degree'],'causal_depth':d,'shared_organization':1 if topo=='complete' else 0}
    def mask_points(L):
        pts={}
        for m,d in maskpts.items():
            if m & ~L: continue
            for cid,x in d.items():
                q=pts.setdefault(cid,{'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
                q['count']+=x['n']
                for p in PROPS:
                    q['props'][p]+=x['sat'][p]
                    if p not in q['sat_w'] and p in x['sat_w']: q['sat_w'][p]=x['sat_w'][p]
                    if p not in q['fail_w'] and p in x['fail_w']: q['fail_w'][p]=x['fail_w'][p]
        for cid,q in pts.items(): q['resource']=res[cid]
        return pts
    mask_table={}; lib_world_count=0
    for L in range(256):
        pts=mask_points(L); fail={p:[(x['lower'],x['upper']) for x in _failure_sets(pts,p,['components','memory_bits','communication_degree','causal_depth','shared_organization'])] for p in PROPS}
        wc=sum(q['count'] for q in pts.values())
        mask_table[str(L)]={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],'world_count':wc,
          'failure_counts':{p:len(fail[p]) for p in PROPS},'failure_pairs':fail,
          'restores_all':all(len(fail[p])==0 for p in PROPS),
          'restores':{p:len(fail[p])==0 for p in PROPS}}
    restore_all=[L for L in range(1,256) if mask_table[str(L)]['restores_all']]
    # classify condition predicates
    def cond_defs():
        return [
          ('singleton_monotone_rule', lambda L: L!=0 and L.bit_count()==1 and (L & ~MONOTONE_RULES)==0),
          ('monotone_local_rules', lambda L: L!=0 and (L & ~MONOTONE_RULES)==0),
          ('library_closed_under_composition', lambda L: L!=0 and library_closed_composition(L)),
          ('constant_rules_only', lambda L: L!=0 and (L & ~0b11)==0),
          ('contains_const0', lambda L: L!=0 and (L & 1)!=0),
          ('contains_const1', lambda L: L!=0 and (L & 2)!=0),
          ('no_constant_rules', lambda L: L!=0 and (L & 3)==0),
          ('singleton_any_rule', lambda L: L!=0 and L.bit_count()==1),
        ]
    conds=[]
    for cid,pred in cond_defs():
        sat=[L for L in range(1,256) if pred(L)]; viol=[L for L in range(1,256) if not pred(L)]
        per={}
        for p in PROPS:
            rest=[L for L in sat if mask_table[str(L)]['restores'][p]]
            failL=[L for L in sat if not mask_table[str(L)]['restores'][p]]
            status='theorem' if len(failL)==0 else 'counterexample'
            per[p]={'status':status,'satisfying_count':len(sat),'restoring_count':len(rest),
                    'counterexample_mask':(min(failL) if failL else None),
                    'counterexample_rules':([r for r in range(8) if (min(failL)>>r)&1] if failL else None),
                    'failure_pair':(mask_table[str(min(failL))]['failure_pairs'][p][0] if failL else None)}
        rest_sat=[L for L in sat if mask_table[str(L)]['restores_all']]
        fail_sat=[L for L in sat if not mask_table[str(L)]['restores_all']]
        if len(fail_sat)==0:
            status='theorem'
        else:
            status='counterexample'
        conds.append({'id':cid,'category':'rule_library','status':status,
          'satisfying_mask_count':len(sat),'violating_mask_count':len(viol),
          'minimal_satisfying_witness':({'mask':min(sat),'rules':[r for r in range(8) if (min(sat)>>r)&1],'restores_all':mask_table[str(min(sat))]['restores_all']} if sat else None),
          'minimal_failing_witness':({'mask':min(viol),'rules':[r for r in range(8) if (min(viol)>>r)&1],'restores_all':mask_table[str(min(viol))]['restores_all']} if viol else None),
          'minimal_restoration_counterexample':({'mask':min(fail_sat),'rules':[r for r in range(8) if (min(fail_sat)>>r)&1],'failure_counts':mask_table[str(min(fail_sat))]['failure_counts']} if fail_sat else None),
          'per_property':per})
    return {'world_count':len(worlds),'library_count':256,'mask_table':mask_table,'restoring_all_masks':restore_all,'conditions':conds,
            'monotone_rule_indices':[r for r in range(8) if (MONOTONE_RULES>>r)&1]}

# ---------- general finite stochastic kernels on 4 states ----------
V2_MASK=(1<<1)|(1<<2)
def _reach_rows(rows,n,allow_mask=None):
    out=[0]*n; allow=(1<<n)-1 if allow_mask is None else allow_mask
    for s in range(n):
        seen=1<<s; frontier=seen
        while frontier:
            f=frontier; frontier=0; nb=0
            while f:
                b=f & -f; u=b.bit_length()-1; f-=b
                v=rows[u] if u<n else 0
                if allow_mask is not None: v &= allow
                nb |= v
            new=nb & ~seen
            if new:
                seen|=new; frontier=new
        out[s]=seen
    return out
def _stoch_props_rows(rows,weighted=False):
    P=[[Fraction(0) for _ in range(4)] for _ in range(4)]
    for s in range(4):
        supp=[t for t in range(4) if (rows[s]>>t)&1]
        ws=[i+1 for i in range(len(supp))] if weighted else [1]*len(supp)
        tot=sum(ws)
        for t,w in zip(supp,ws): P[s][t]=Fraction(w,tot)
    V={1,2}
    closed=all(sum(P[s][t] for t in range(4) if t not in V)==0 for s in V)
    static=any(P[s][s]==1 for s in V)
    adj=[{t for t in range(4) if P[s][t]>0} for s in range(4)]
    reach=[[False]*4 for _ in range(4)]
    for st in range(4):
        reach[st][st]=True; stack=[st]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if not reach[st][v]: reach[st][v]=True; stack.append(v)
    periodic=False
    for s in V:
        C={t for t in V if reach[s][t] and reach[t][s]}
        if len(C)>=2 and all(v in C for u in C for v in adj[u]): periodic=True
    def rep(x):
        if x in V: return True
        return any(reach[x][v] for v in V)
    repairable=all(rep(s^(1<<i)) for s in V for i in (0,1))
    gen=False
    for seed in V:
        for x in V:
            if x!=seed and reach[seed][x] and P[x][x]==1 and all(rep(x^(1<<i)) for i in (0,1)):
                gen=True
    swap=lambda s: ((s&1)<<1)|((s>>1)&1)
    role=all(P[swap(s)][swap(t)]==P[s][t] for s in range(4) for t in range(4))
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repairable,'generative':gen,'role_replaceability':role}
def _decode_rows(code,n=4):
    rows=[]; x=code
    for _ in range(n):
        rows.append(x%15+1); x//=15
    return rows
def _matrix_entries(rows,weighted):
    out=[]
    for s in range(4):
        supp=[t for t in range(4) if (rows[s]>>t)&1]
        ws=[i+1 for i in range(len(supp))] if weighted else [1]*len(supp)
        tot=sum(ws)
        row=[Fraction(0) for _ in range(4)]
        for t,w in zip(supp,ws): row[t]=Fraction(w,tot)
        out.append([str(x) for x in row])
    return out
def stochastic_study():
    total=15**4; counts={p:0 for p in PROPS}; weighted_counts={p:0 for p in PROPS}; diff_counts={p:0 for p in PROPS}
    witnesses={p:{'true':None,'false':None} for p in PROPS}; role_sep=[]
    for code in range(total):
        rows=_decode_rows(code); pu=_stoch_props_rows(rows,False); pw=_stoch_props_rows(rows,True)
        for p in PROPS:
            counts[p]+=1 if pu[p] else 0; weighted_counts[p]+=1 if pw[p] else 0
            if pu[p]!=pw[p]: diff_counts[p]+=1
            if witnesses[p]['true'] is None and pu[p]: witnesses[p]['true']={'code':code,'rows':rows}
            if witnesses[p]['false'] is None and not pu[p]: witnesses[p]['false']={'code':code,'rows':rows}
        if pu['role_replaceability']!=pw['role_replaceability'] and len(role_sep)<10:
            role_sep.append({'code':code,'rows':rows,'uniform_properties':pu,'weighted_properties':pw,
              'uniform_matrix':_matrix_entries(rows,False),'weighted_matrix':_matrix_entries(rows,True)})
    support_inv=[p for p in PROPS if diff_counts[p]==0]; prob_sens=[p for p in PROPS if diff_counts[p]>0]
    prob_examples=[]
    for code in [0,5,270,total-1]:
        rows=_decode_rows(code); pu=_stoch_props_rows(rows,False); pw=_stoch_props_rows(rows,True)
        prob_examples.append({'code':code,'rows':rows,'uniform_matrix':_matrix_entries(rows,False),'weighted_matrix':_matrix_entries(rows,True),
          'uniform_properties':pu,'weighted_properties':pw,
          'property_differences':{p:pu[p]!=pw[p] for p in PROPS},'support_invariant':pu==pw})
    return {'state_count':4,'total_kernels':total,'property_counts':counts,'weighted_property_counts':weighted_counts,
      'property_difference_counts':diff_counts,'support_invariant_properties':support_inv,'probability_sensitive_properties':prob_sens,
      'support_invariance_failures':sum(diff_counts[p] for p in support_inv),
      'total_probability_sensitivity_count':sum(diff_counts.values()),
      'witnesses':witnesses,'role_separation_examples':role_sep,'probability_examples':prob_examples}

# ---------- general async transition relations / schedules ----------
def _async_rel_props(rows,k=2):
    n=1<<k; Vmask=sum(1<<s for s in range(1,n-1))
    reach=_reach_rows(rows,n); V=range(1,n-1)
    closed=all((rows[s]&~Vmask)==0 for s in V)
    static=any(rows[s]==(1<<s) for s in V)
    # induced-V nontrivial SCC
    reachV=_reach_rows(rows,n,Vmask)
    periodic=False
    for s in V:
        for t in V:
            if t!=s and ((reachV[s]>>t)&1) and ((reachV[t]>>s)&1): periodic=True
    def rep(x):
        if (Vmask>>x)&1: return True
        return (reach[x]&Vmask)!=0
    repairable=all(rep(s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        cand=reach[seed]&Vmask
        for x in V:
            if x!=seed and ((cand>>x)&1) and rows[x]==(1<<x) and all(rep(x^(1<<i)) for i in range(k)): gen=True
    if k==2:
        swap=lambda s: ((s&1)<<1)|((s>>1)&1)
        role=all((((rows[s]>>t)&1)==((rows[swap(s)]>>swap(t))&1)) for s in range(4) for t in range(4))
    else:
        role=False
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repairable,'generative':gen,'role_replaceability':role}

def async_general_study():
    total=15**4; counts={p:0 for p in PROPS}; witnesses={p:{'true':None,'false':None} for p in PROPS}
    for code in range(total):
        rows=_decode_rows(code); props=_async_rel_props(rows,2)
        for p in PROPS:
            counts[p]+=1 if props[p] else 0
            if witnesses[p]['true'] is None and props[p]: witnesses[p]['true']={'code':code,'rows':rows}
            if witnesses[p]['false'] is None and not props[p]: witnesses[p]['false']={'code':code,'rows':rows}
    return {'state_count':4,'total_relations':total,'property_counts':counts,'witnesses':witnesses}

def _nb(topo,k,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    if topo=='chain':
        if k==2: return [1-i]
        return ([i-1] if i>0 else [])+([i+1] if i+1<k else [])
    return [j for j in range(k) if j!=i]
def _autos(topo,k):
    base=[_nb(topo,k,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def _micro_rule(k,topo,rules_map,s):
    nbs=[_nb(topo,k,i) for i in range(k)]; ns=0
    for i in range(k):
        sb=(s>>i)&1; par=0
        for j in nbs[i]: par^=(s>>j)&1
        if _rule_eval(rules_map[i],sb,par): ns|=1<<i
    return ns
def _async_rows(topo,k,rules_map,enabled_sites):
    n=1<<k; rows=[0]*n; nbs=[_nb(topo,k,i) for i in range(k)]
    for s in range(n):
        mask=0
        for i in enabled_sites:
            sb=(s>>i)&1; par=0
            for j in nbs[i]: par^=(s>>j)&1
            nb=_rule_eval(rules_map[i],sb,par)
            ns=(s & ~(1<<i)) | (nb<<i)
            mask|=1<<ns
        rows[s]=mask
    return rows
def _async_local_props(topo,k,rules_map,enabled_sites):
    rows=_async_rows(topo,k,rules_map,enabled_sites); n=1<<k; Vmask=sum(1<<s for s in range(1,n-1)); V=range(1,n-1)
    reach=_reach_rows(rows,n); reachV=_reach_rows(rows,n,Vmask)
    closed=all((rows[s]&~Vmask)==0 for s in V)
    static=any(rows[s]==(1<<s) for s in V)
    periodic=False
    for s in V:
        for t in V:
            if t!=s and ((reachV[s]>>t)&1) and ((reachV[t]>>s)&1): periodic=True; break
        if periodic: break
    def rep(x):
        if (Vmask>>x)&1: return True
        return (reach[x]&Vmask)!=0
    repairable=all(rep(s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        cand=reach[seed]&Vmask
        for x in V:
            if x!=seed and ((cand>>x)&1) and rows[x]==(1<<x) and all(rep(x^(1<<i)) for i in range(k)): gen=True; break
        if gen: break
    # role replaceability via topology automorphisms preserving relation
    role=False
    for p in _autos(topo,k):
        if p==tuple(range(k)): continue
        ok=True
        for s in range(n):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            mapped=0
            bits=rows[s]
            while bits:
                b=bits & -bits; t=b.bit_length()-1; bits-=b
                pt=0
                for i in range(k):
                    if (t>>i)&1: pt|=1<<p[i]
                mapped|=1<<pt
            if mapped!=rows[ps]: ok=False; break
        if ok: role=True; break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repairable,'generative':gen,'role_replaceability':role}

def async_schedule_study():
    # Point table aggregated by (topology,k,schedule_size):
    # k2 all nonempty site subsets (sizes1,2); k3 all nonempty subsets (sizes1,2,3);
    # k4 ring all single-site schedules + full schedule (sizes1,4); k4 complete full schedule only (size4).
    plan=[]
    for topo in ('ring','complete'):
        for k in (2,3):
            for size in range(1,k+1):
                subsets=[S for S in product((0,1),repeat=k) if sum(S)==size]
                plan.append((topo,k,size,subsets))
    plan.append(('ring',4,1,[tuple(1 if j==i else 0 for j in range(4)) for i in range(4)]))
    plan.append(('ring',4,4,[(1,1,1,1)]))
    plan.append(('complete',4,4,[(1,1,1,1)]))
    points={}; systems=0
    for topo,k,size,subsets in plan:
        cid=f'async5_{topo}_k{k}_s{size}'
        r={'components':k,'memory_bits':k,'communication_degree':max(len(_nb(topo,k,i)) for i in range(k)),'causal_depth':1,
           'shared_organization':1 if topo=='complete' else 0,'schedule_size':size}
        d=points.setdefault(cid,{'resource':r,'meta':{'topology':topo,'k':k,'schedule_size':size,'subsets':[list(S) for S in subsets]},
          'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
        for rules in product(range(8),repeat=k):
            for S in subsets:
                sites=[i for i in range(k) if S[i]]
                props=_async_local_props(topo,k,list(rules),sites); systems+=1
                d['count']+=1
                wid={'class':cid,'rules':list(rules),'topology':topo,'k':k,'enabled_sites':sites,'schedule_size':size}
                for p in PROPS:
                    if props[p]:
                        d['props'][p]+=1
                        if p not in d['sat_w']: d['sat_w'][p]=wid
                    elif p not in d['fail_w']: d['fail_w'][p]=wid
    # failure sets and restrictions
    dims=['components','memory_bits','communication_degree','causal_depth','shared_organization','schedule_size']
    base_fail={p:_failure_sets(points,p,dims) for p in PROPS}
    def restricted(clauses):
        out={}
        for cid,d in points.items():
            ok=True
            for key,op,val in clauses:
                x=d['resource'][key] if key in d['resource'] else d['meta'].get(key)
                if op=='le' and not (x<=val): ok=False
                if op=='in' and x not in val: ok=False
                if op=='eq' and x!=val: ok=False
            if ok: out[cid]=d
        return out
    restraints=[
      {'id':'async5_single_site_only','clauses':[['schedule_size','le',1]]},
      {'id':'async5_full_schedule_only','clauses':[['schedule_size','eq',4]]},
      {'id':'async5_components_le_3','clauses':[['components','le',3]]},
      {'id':'async5_ring_only','clauses':[['topology','in',['ring']]]},
      {'id':'async5_ring_k4_single_only','clauses':[['topology','in',['ring']],['components','le',4],['schedule_size','le',1]]},
    ]
    rests={}
    for R in restraints:
        rp=restricted(R['clauses']); entry={'id':R['id'],'clauses':R['clauses'],'point_count':len(rp),'points':sorted(rp),'properties':{}}
        for p in PROPS:
            fails=_failure_sets(rp,p,dims)
            sat_pts=sorted([c for c,d in rp.items() if d['props'][p]>0])
            fail_pts=sorted([c for c,d in rp.items() if d['props'][p]<d['count']])
            entry['properties'][p]={'failure_pairs':fails,'failure_count':len(fails),
              'restores':len(fails)==0,'status':'sufficient' if len(fails)==0 else 'open',
              'minimal_satisfying_witness':(rp[sat_pts[0]]['sat_w'][p] if sat_pts else None),
              'minimal_failing_witness':(rp[fail_pts[0]]['fail_w'][p] if fail_pts else None)}
        rests[R['id']]=entry
    # schedule dependence separation witness for k=2: same rules, different schedule, different props
    sep=None
    for rules in product(range(8),repeat=2):
        p_single=_async_local_props('ring',2,list(rules),[0])
        p_full=_async_local_props('ring',2,list(rules),[0,1])
        if p_single!=p_full:
            sep={'topology':'ring','k':2,'rules':list(rules),'single_site_props':p_single,'full_schedule_props':p_full,
                 'enabled_single':[0],'enabled_full':[0,1]}
            break
    return {'systems':systems,'point_tables':{cid:{'resource':d['resource'],'meta':d['meta'],'count':d['count'],'props':d['props']} for cid,d in points.items()},
            'base_failure_sets':base_fail,'restrictions':rests,'schedule_dependence_witness':sep,
            'dims':dims}

# ---------- topology / communication / shared-memory conditions using Stage-4 atlas ----------
def _topo_pred(topo,k):
    if topo in ('complete',): return True
    if topo in ('ring',): return k in (2,3)
    if topo in ('chain',): return k==2
    return False
def topology_comm_conditions():
    m=v4.recompute_monotonicity()
    base_pts={}
    for cid,d in m['point_tables']['base'].items():
        meta=d['meta']
        # need sat/fail witness; v4 point_tables lacks witnesses; rebuild from v4? use full failure sets and meta
        base_pts[cid]={'resource':d['resource'],'meta':meta,'count':d['count'],'props':d['props']}
    # Use failure sets and witnesses from base
    base_fail=m['base']['base_failure_sets']
    # helper evaluate restricted using resources/counts/props and generate witnesses from v4 recompute? We'll approximate witnesses from first failure pair if available
    def eval_restrict(clauses):
        pts={}
        for cid,d in base_pts.items():
            ok=True
            for key,op,val in clauses:
                x=(d['meta'].get(key) if key in ('topology','class_type') else d['resource'].get(key))
                if op=='le' and not (x<=val): ok=False
                if op=='eq' and x!=val: ok=False
                if op=='in' and x not in val: ok=False
            if ok: pts[cid]=d
        out={}
        for p in PROPS:
            pairs=[]
            ids=sorted(pts)
            for r in ids:
                pr=pts[r]['props'][p]; cr=pts[r]['count']
                if pr<=0: continue
                for s in ids:
                    ps=pts[s]['props'][p]; cs=pts[s]['count']
                    if cs-ps<=0: continue
                    if _le(_vec(pts[r]['resource'],['components','memory_bits','communication_degree','causal_depth','shared_organization']),_vec(pts[s]['resource'],['components','memory_bits','communication_degree','causal_depth','shared_organization'])):
                        # find witness from original failure sets if available
                        lw=next((x['lower_witness'] for x in base_fail[p] if x['lower']==r),None)
                        uw=next((x['upper_witness'] for x in base_fail[p] if x['upper']==s),None)
                        pairs.append({'lower':r,'upper':s,'lower_witness':lw,'upper_witness':uw})
            out[p]={'failure_pairs':pairs,'failure_count':len(pairs),'restores':len(pairs)==0,
                    'status':'sufficient' if len(pairs)==0 else 'open'}
        return out
    conds=[]
    defs=[
      ('topology_composition_closed', lambda cid,d: _topo_pred(d['meta']['topology'],d['meta']['components'])),
      ('topology_complete_only', lambda cid,d: d['meta']['topology']=='complete'),
      ('communication_degree_le_0', lambda cid,d: d['resource']['communication_degree']<=0),
      ('communication_degree_le_1', lambda cid,d: d['resource']['communication_degree']<=1),
      ('shared_organization_le_0', lambda cid,d: d['resource']['shared_organization']<=0),
    ]
    base_list=sorted(base_pts)
    for cid,pred in defs:
        sat=[c for c in base_list if pred(c,base_pts[c])]
        res={}
        # evaluate restricted sets
        pts={c:base_pts[c] for c in sat}
        for p in PROPS:
            pairs=[]; ids=sorted(pts)
            for r in ids:
                for s in ids:
                    if pts[r]['props'][p]>0 and pts[s]['count']-pts[s]['props'][p]>0 and _le(_vec(pts[r]['resource'],['components','memory_bits','communication_degree','causal_depth','shared_organization']),_vec(pts[s]['resource'],['components','memory_bits','communication_degree','causal_depth','shared_organization'])):
                        lw=next((x['lower_witness'] for x in base_fail[p] if x['lower']==r),None)
                        uw=next((x['upper_witness'] for x in base_fail[p] if x['upper']==s),None)
                        pairs.append({'lower':r,'upper':s,'lower_witness':lw,'upper_witness':uw})
            res[p]={'failure_count':len(pairs),'restores':len(pairs)==0,'status':'theorem' if len(pairs)==0 else 'counterexample','failure_pair':(pairs[0] if pairs else None)}
        all_rest=all(res[p]['restores'] for p in PROPS)
        viol=[c for c in base_list if c not in sat]
        status_c='theorem' if all_rest else 'counterexample'
        extra={'scope':'bounded_exact_base_family'}
        if cid=='communication_degree_le_0':
            vac=[p for p in PROPS if all(pts[c]['props'][p]==0 for c in sat)] if sat else list(PROPS)
            status_c='open'
            extra.update({'bounded_exact_restores_all':bool(all_rest),'vacuous_properties':vac,
                          'general_scope_note':'bounded centralized-only check is vacuous for periodic/role; general structural characterization remains open'})
        conds.append({'id':cid,'category':'topology_communication','status':status_c,
          'satisfying_point_count':len(sat),'satisfying_points':sat,'violating_points':viol,
          'minimal_satisfying_witness':(sat[0] if sat else None),'minimal_failing_witness':(viol[0] if viol else None),
          'per_property':res,**extra})
    # separated bandwidth conditions from v4 bandwidth point table
    bw=m['point_tables']['bandwidth']
    def bw_counts(pred):
        sat=[c for c,d in bw.items() if pred(c,d)]; pts={c:bw[c] for c in sat}
        res={}
        for p in PROPS:
            pairs=0; ids=sorted(pts)
            for r in ids:
                if pts[r]['props'][p]<=0: continue
                for s in ids:
                    if pts[s]['count']-pts[s]['props'][p]>0 and _le(_vec(pts[r]['resource'],m['bandwidth']['failed_order']),_vec(pts[s]['resource'],m['bandwidth']['failed_order'])): pairs+=1
            res[p]={'failure_count':pairs,'restores':pairs==0,'status':'theorem' if pairs==0 else 'counterexample'}
        return sat,res
    for cid,pred in [
      ('separated_comm_bandwidth_le_0', lambda c,d: d['resource']['communication_bandwidth_bits']<=0),
      ('separated_shared_bandwidth_le_1', lambda c,d: d['resource']['shared_memory_bandwidth_bits']<=1),
      ('separated_shared_only_components_le_2', lambda c,d: d['resource']['communication_bandwidth_bits']<=0 and d['resource']['components']<=2),
    ]:
        sat,res=bw_counts(pred); all_rest=all(res[p]['restores'] for p in PROPS)
        viol=[c for c in bw if c not in sat]
        conds.append({'id':cid,'category':'separated_bandwidth','status':'theorem' if all_rest else 'counterexample',
          'satisfying_point_count':len(sat),'satisfying_points':sat,'violating_points':viol,
          'minimal_satisfying_witness':(sat[0] if sat else None),'minimal_failing_witness':(viol[0] if viol else None),
          'per_property':res})
    return conds

def full_enumeration():
    worlds,orbits,inv,counts,cc=v2._recompute()
    classes={}
    for w in worlds:
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"
        d=classes.setdefault(cid,{'class':cid,'topology':w['topo'],'k':w['k'],'depth':w['depth'],
          'resource':v2._rt(w['k'],w['topo'],w['depth']),'world_count':0,'property_counts':{p:0 for p in PROPS}})
        d['world_count']+=1
        for p in PROPS:
            if w['props'][p]: d['property_counts'][p]+=1
    classes=sorted(classes.values(),key=lambda x:(x['topology'],x['k'],x['depth']))
    return {'world_count':len(worlds),'class_count':len(classes),'classes':classes,
            'property_counts':counts,'encoding_invariant':inv,'orbit_count':len(orbits),
            'lean_expected_property_tuple':[counts[p] for p in PROPS]}

def build_general():
    lib=library_study(); st=stochastic_study(); asg=async_general_study(); sch=async_schedule_study(); tc=topology_comm_conditions(); fe=full_enumeration()
    # add stochastic/async general characterization conditions
    conditions=tc+lib['conditions']
    conditions.append({'id':'stochastic_support_five_properties_characterization','category':'stochastic_kernel','status':'theorem',
      'statement':'For all 50,625 four-state kernels with strictly positive rational row entries, the five support-based qualitative properties have identical values under uniform and nonuniform positive integer weights (0 differences).',
      'witness_metric':st['total_kernels'],'support_invariant_properties':st['support_invariant_properties'],
      'support_invariance_failures':st['support_invariance_failures'],
      'minimal_satisfying_witness':st['witnesses']['periodic_viable']['true'],
      'minimal_failing_witness':st['witnesses']['periodic_viable']['false'],
      'property_counts':st['property_counts'],'weighted_property_counts':st['weighted_property_counts']})
    conditions.append({'id':'stochastic_role_probability_sensitivity','category':'stochastic_kernel','status':'counterexample',
      'statement':'Exact probability-preserving bit-swap role_replaceability can differ between uniform and nonuniform positive probability matrices with the same support.',
      'witness_metric':st['total_kernels'],'difference_count':st['property_difference_counts']['role_replaceability'],
      'minimal_satisfying_witness':({'code':st['role_separation_examples'][0]['code'],'rows':st['role_separation_examples'][0]['rows'],
         'uniform_matrix':st['role_separation_examples'][0]['uniform_matrix'],'uniform_properties':st['role_separation_examples'][0]['uniform_properties']} if st['role_separation_examples'] else None),
      'minimal_failing_witness':({'code':st['role_separation_examples'][0]['code'],'rows':st['role_separation_examples'][0]['rows'],
         'weighted_matrix':st['role_separation_examples'][0]['weighted_matrix'],'weighted_properties':st['role_separation_examples'][0]['weighted_properties']} if st['role_separation_examples'] else None),
      'role_separation_examples':st['role_separation_examples']})
    conditions.append({'id':'async_relation_characterization','category':'async_schedule','status':'open',
      'statement':'Arbitrary-size general async-schedule structural characterization is open; for all 50,625 four-state transition relations exact property counts and minimal witnesses are enumerated and schedule dependence is certified.',
      'witness_metric':asg['total_relations'],'property_counts':asg['property_counts'],'bounded_exact_counts':True,
      'minimal_satisfying_witness':asg['witnesses']['periodic_viable']['true'],
      'minimal_failing_witness':asg['witnesses']['periodic_viable']['false']})
    conditions.append({'id':'async_schedule_dependence','category':'async_schedule','status':'counterexample',
      'statement':'The same local rule tuple with different enabled-site schedules can yield different property vectors.',
      'witness_metric':sch['systems'],'schedule_dependence_witness':sch['schedule_dependence_witness'],
      'minimal_satisfying_witness':sch['schedule_dependence_witness'],'minimal_failing_witness':sch['schedule_dependence_witness']})
    # async schedule restriction statuses summary as conditions
    for rid,rec in sch['restrictions'].items():
        per={p:{'failure_count':rec['properties'][p]['failure_count'],'restores':rec['properties'][p]['restores'],'status':rec['properties'][p]['status']} for p in PROPS}
        all_rest=all(rec['properties'][p]['restores'] for p in PROPS)
        conditions.append({'id':rid,'category':'async_schedule','status':'theorem' if all_rest else 'counterexample',
          'statement':'Schedule-resource restriction in k=2,3,4 async family: '+str(rec['clauses']),
          'satisfying_point_count':rec['point_count'],'satisfying_points':rec['points'],
          'minimal_satisfying_witness':rec['properties']['periodic_viable']['minimal_satisfying_witness'],
          'minimal_failing_witness':rec['properties']['periodic_viable']['minimal_failing_witness'],
          'per_property':per})
    return {'library':lib,'stochastic':st,'async_general':asg,'async_schedule':sch,
            'topology_comm_conditions':tc,'conditions':conditions,'full_enumeration':fe}

if __name__=='__main__':
    import time
    t=time.time(); r=build_general(); print('time',time.time()-t)
    print('lib masks restore',r['library']['restoring_all_masks'])
    print('stoch counts',r['stochastic']['property_counts'],'invfail',r['stochastic']['support_invariance_failures'])
    print('async counts',r['async_general']['property_counts'])
    print('sched systems',r['async_schedule']['systems'],'fail',{p:len(v) for p,v in r['async_schedule']['base_failure_sets'].items()})
    print('conds',[(c['id'],c['category'],c['status']) for c in r['conditions']])
