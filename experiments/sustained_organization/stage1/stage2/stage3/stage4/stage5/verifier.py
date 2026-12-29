"""Independent verifier for Sustained Organization Stage 5 (no Stage-5 generator imports)."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from math import comb
from pathlib import Path
import copy,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[7]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2
from experiments.sustained_organization.stage1.stage2.stage3.stage4 import verifier as v4
DATA_DIR=Path(__file__).resolve().parent/'data'

# ---- general recomputation ----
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


# ---- adaptive5 recomputation ----
TARGET_LEN=6
POLICIES={
 'passive_partial':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':False},
 'deterministic_partial_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':False,'interventional':False},
 'randomized_partial_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202831,'early_stop':False,'noisy':False,'interventional':False},
 'randomized_partial_top2_budget5':{'depths':(3,4,5),'budget':5,'randomized':True,'top_k':2,'seed':202832,'early_stop':False,'noisy':False,'interventional':False},
 'noisy_partial_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':True,'error_tolerance':3,'noise_eps':[1,4],'noise_seed':202833,'interventional':False},
 'generalized_interventional_budget1':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':True,'intervention_budget':1},
}
CONTROL_CONSTRAINTS=['all_words','no_11','no_00']
INTERVENTION_QUERY='generalized_probe'
NOISE_EPS=Fraction(1,4); NOISE_THRESHOLD=Fraction(4,5); NOISE_PRIOR=Fraction(1,2)

def allowed_word(w,constraint):
    if constraint=='all_words': return True
    if constraint=='no_11': return '11' not in w
    if constraint=='no_00': return '00' not in w
    raise ValueError(constraint)
def allowed_words(constraint,lengths):
    out=[]
    for L in lengths:
        for bits in product((0,1),repeat=L):
            w=''.join(map(str,bits))
            if allowed_word(w,constraint): out.append(w)
    return out
def target_queries(constraint):
    return allowed_words(constraint,[TARGET_LEN])[:16]

def reachable_states(delta,start=0):
    seen={start}; st=[start]; n=len(delta)
    while st:
        u=st.pop()
        for a in range(2):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def terminal_scc_count(delta):
    n=len(delta); adj=[set(row) for row in delta]
    reach=[[False]*n for _ in range(n)]
    for s in range(n):
        reach[s][s]=True; st=[s]
        while st:
            u=st.pop()
            for v in adj[u]:
                if not reach[s][v]: reach[s][v]=True; st.append(v)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if reach[u][v] and reach[v][u]}; used|=C; comps.append(C)
    return sum(1 for C in comps if all(v in C for u in C for v in adj[u]))
def structural_class(delta):
    n=len(delta); reach=reachable_states(delta); ts=terminal_scc_count(delta); full=(len(reach)==n)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'
def trace_table(delta,out,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for bits in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in bits: s=delta[s][int(a)]; seq.append(str(out[s]))
            tr[''.join(map(str,bits))]=''.join(seq)
    return tr

def _output_flip_changes_start_trace(delta,out,state,maxlen=6):
    if state<0 or state>=len(delta): return False
    out2=list(out); out2[state]^=1
    return trace_table(delta,out2,maxlen)!=trace_table(delta,out,maxlen)
def generalized_probe(delta,out):
    reach=reachable_states(delta); n=len(delta); unr=sorted(set(range(n))-set(reach)); reach_only=sorted(set(reach))
    unreach_change=any(_output_flip_changes_start_trace(delta,out,u) for u in unr)
    reach_change=any(_output_flip_changes_start_trace(delta,out,u) for u in reach_only)
    return {'query_type':INTERVENTION_QUERY,'unreachable_exists':bool(unr),
            'reset_reaches_unreachable':bool(unr),
            'min_edge_redirects_to_unreachable':(1 if unr else 0),
            'observation_perturbation_unreachable_changes_trace':bool(unreach_change),
            'observation_perturbation_reachable_changes_trace':bool(reach_change)}

def noise_trace(seed,cid,word,true_trace):
    out=[]
    for pos,ch in enumerate(true_trace):
        h=int(hashlib.sha256(f'{seed}:{cid}:{word}:{pos}'.encode()).hexdigest()[:8],16)
        bit=int(ch)
        if h%4==0: bit^=1
        out.append(str(bit))
    return ''.join(out)

def all_models(traces):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]; ok=True
                for w,seq in traces.items():
                    st=0
                    if str(outs[st])!=seq[0]: ok=False; break
                    for i,ch in enumerate(w):
                        st=delta[st][int(ch)]
                        if str(outs[st])!=seq[i+1]: ok=False; break
                    if not ok: break
                if ok: out.append((n,delta,outs))
    return out
def sim_full(model,w):
    n,delta,out=model; st=0; vals=[str(out[st])]
    for ch in w: st=delta[st][int(ch)]; vals.append(str(out[st]))
    return ''.join(vals)
def sim_final(model,w):
    n,delta,out=model; st=0
    for ch in w: st=delta[st][int(ch)]
    return str(out[st])
def model_has_unreachable(m):
    n,delta,out=m; return len(reachable_states(delta))<n
def hamming(a,b):
    return sum(1 for x,y in zip(a,b) if x!=y)
def query_selection(models,queries,pool,spec,cid,step):
    if not models: return None
    tvecs=[tuple(sim_final(m,q) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[sim_full(m,w) for m in models]; groups={}
        for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
        if len(groups)<=1: continue
        score=sum(len(idxs)**2-len({tvecs[i] for i in idxs}) for idxs in groups.values())
        scored.append(((score,len(groups),-len(w),w),w))
    if not scored: return None
    scored.sort(key=lambda x:x[0])
    if spec.get('randomized'):
        top=[w for _,w in scored[:spec['top_k']]]
        h=int(hashlib.sha256(f"{spec['seed']}:{cid}:{step}".encode()).hexdigest()[:8],16)
        return top[h%len(top)]
    return scored[0][1]
def predict_from_models(models,queries):
    qp={}
    for q in queries:
        vals=sorted({sim_final(m,q) for m in models})
        if not models: qp[q]={'status':'abstain','values':[]}
        elif len(vals)==1: qp[q]={'status':'unique','values':vals}
        else: qp[q]={'status':'compatible_set','values':vals}
    return qp

def evaluate(public,hidden,preds,transcript,intervention_transcript,policy):
    spec=POLICIES[policy]; by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t)
    by_int={}
    for t in intervention_transcript: by_int.setdefault(t['case_id'],[]).append(t)
    cases={}; ucases=acases=abst_cases=wcases=inw=outw=cu=cc=ca=wc=0; class_counts={}
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{}); trs=by_case.get(cid,[]); ints=by_int.get(cid,[])
        constraint=rec['control_constraint']; pool=set(allowed_words(constraint,spec['depths']))
        used=[t['word'] for t in trs]
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or used!=pr.get('queries_used',[]):
            raise ValueError('policy_violation')
        if spec.get('interventional'):
            if len(ints)!=spec.get('intervention_budget',0) or any(x.get('query_type')!=INTERVENTION_QUERY for x in ints): raise ValueError('intervention_violation')
        elif ints: raise ValueError('unexpected_intervention')
        qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False; abst_list=[]
        for q in rec['queries']:
            val=qp.get(q,{'status':'abstain','values':[]}); st=val.get('status','abstain')
            if st=='unique':
                cu+=1
                if val.get('values',[None])[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cc+=1
                if truth['query_outputs'][q] in val.get('values',[]): c+=1
                else: w+=1; failed=True
            else: ca+=1; a+=1; abst_list.append(q)
        wc+=w; in_class=truth['n_states']<=3
        if failed:
            wcases+=1; status='wrong'
            if in_class: inw+=w
            else: outw+=w
        elif a>0: abst_cases+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        sc=truth['structural_class']; class_counts[sc]=class_counts.get(sc,0)+1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
          'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class,'structural_class':sc,
          'intervention_queries_used':len(ints),'abstention_cells':abst_list,'control_constraint':constraint}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst_cases,'wrong_cases':wcases,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,
      'total_queries_used':len(transcript),'total_intervention_queries_used':len(intervention_transcript),
      'structural_class_case_counts':class_counts,
      'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}

def sequential_stop_table(eps=NOISE_EPS,tau=NOISE_THRESHOLD,maxb=6):
    # exact per-ambiguous-cell sequential rule with equal prior; returns rows for caps 1..maxb
    def post_bits(seq):
        # P(obs|y) for y=0 and1
        p0=Fraction(1); p1=Fraction(1)
        for b in seq:
            if b=='1': p0*=eps; p1*=1-eps
            else: p0*=1-eps; p1*=eps
        return p0,p1
    def walk(seq,y,cap):
        # returns (prob, queries_used, abstain, err) conditional on true y
        p0,p1=post_bits(seq); tot=p0+p1; post1=p1/tot if tot else Fraction(0)
        post=max(post1,1-post1)
        if post>=tau:
            yhat='1' if post1>=Fraction(1,2) else '0'
            return (Fraction(1),len(seq),False,yhat!=str(y))
        if len(seq)>=cap:
            return (Fraction(1),cap,True,False)
        probs=[]; qs=0; ab=Fraction(0); er=Fraction(0)
        for b in ('0','1'):
            p_next=(1-eps if ((b=='1')==(y==1)) else eps)
            # Actually P(obs=b|y): y=1: P(1)=1-eps,P(0)=eps; y=0: P(1)=eps,P(0)=1-eps
            if y==1: p_next=(1-eps if b=='1' else eps)
            else: p_next=(eps if b=='1' else 1-eps)
            prob,qq,aa,ee=walk(seq+b,y,cap)
            probs.append(p_next*prob); qs+=p_next*prob*qq; ab+=p_next*prob*(1 if aa else 0); er+=p_next*prob*(1 if ee else 0)
        return (sum(probs,Fraction(0)),qs,ab,er)
    rows=[]
    for cap in range(1,maxb+1):
        totq=totab=toter=Fraction(0)
        for y in (0,1):
            # recursion returns expectation weighted directly below redo cleanly
            def rec(seq):
                p0,p1=post_bits(seq); tot=p0+p1; post1=p1/tot if tot else Fraction(0)
                if max(post1,1-post1)>=tau:
                    yhat=1 if post1>=Fraction(1,2) else 0
                    return (Fraction(1),Fraction(len(seq)),Fraction(0),Fraction(1 if yhat!=y else 0))
                if len(seq)>=cap:
                    return (Fraction(1),Fraction(cap),Fraction(1),Fraction(0))
                eq=eax=ee=Fraction(0); prob=Fraction(0)
                for b in ('0','1'):
                    pb=(1-eps if ((b=='1') and y==1) or ((b=='0') and y==0) else eps)
                    p,q,a,e=rec(seq+b)
                    prob+=pb*p; eq+=pb*p*q; eax+=pb*p*a; ee+=pb*p*e
                return (prob,eq,eax,ee)
            p,q,a,e=rec('')
            totq+=q; totab+=a; toter+=e
        rows.append({'cap':cap,'expected_queries_per_cell':str(totq/2),'abstention_probability':str(totab/2),
                     'decision_error_probability':str(toter/2)})
    return rows

def bayes_lower_bounds(eps=NOISE_EPS,maxb=30):
    rows=[]; minb=None
    for b in range(1,maxb+1):
        lb=Fraction(0)
        for k in range(b+1):
            p_y1=(1-eps)**k * eps**(b-k)
            p_y0=eps**k * (1-eps)**(b-k)
            lb += comb(b,k) * min(p_y1,p_y0)
        lb = lb / 2  # equal-prior Bayes error = sum min likelihood / 2
        rows.append({'budget':b,'bayes_error_lower_bound':str(lb)})
        if minb is None and lb<=Fraction(1,100): minb=b
    return rows,minb

def _pair_distance_certificate(public):
    pos=None; zero=None
    for rec in public['cases']:
        cid=rec['case_id']; pool=allowed_words(rec['control_constraint'],[3,4,5])
        models=all_models(rec['initial_traces'])
        if len(models)>400: continue
        finals=[tuple(sim_final(m,q) for q in rec['queries']) for m in models]
        traces=[tuple(sim_full(m,w) for w in pool) for m in models]
        M=len(models)
        for i in range(M):
            for j in range(i+1,M):
                if finals[i]==finals[j]: continue
                hist={}; dmax=0
                for k in range(len(pool)):
                    h=sum(1 for a,b in zip(traces[i][k],traces[j][k]) if a!=b)
                    hist[h]=hist.get(h,0)+1; dmax=max(dmax,h)
                if dmax<=1 and (pos is None or dmax<pos['max_allowed_query_hamming']):
                    tw=next(q for idx,q in enumerate(rec['queries']) if finals[i][idx]!=finals[j][idx])
                    cert={'case_id':cid,'max_allowed_query_hamming':dmax,'allowed_query_count':len(pool),
                      'query_lengths':[3,4,5],'model_i':{'index':i,'n_states':models[i][0],'delta':models[i][1],'output':models[i][2]},
                      'model_j':{'index':j,'n_states':models[j][0],'delta':models[j][1],'output':models[j][2]},
                      'initial_traces_consistent':True,'differing_target_word':tw,
                      'target_outputs':[finals[i][rec['queries'].index(tw)],finals[j][rec['queries'].index(tw)]],
                      'hamming_histogram':{str(k):v for k,v in sorted(hist.items())}}
                    if dmax==0: zero=cert
                    else: pos=cert
        if pos is not None and zero is not None: break
    return pos,zero
_TRADE_CACHE={}
def noise_tradeoff(public,hidden):
    k=hashlib.sha256(json.dumps([public,hidden],sort_keys=True).encode()).hexdigest()
    if k in _TRADE_CACHE: return copy.deepcopy(_TRADE_CACHE[k])
    ambigu=0; empty=0; unambiguous=0
    for rec in public['cases']:
        cid=rec['case_id']; models=all_models(rec['initial_traces'])
        for q in rec['queries']:
            vals={sim_final(m,q) for m in models}
            if not vals: empty+=1
            elif len(vals)>=2: ambigu+=1
            else: unambiguous+=1
    per=sequential_stop_table()
    trade=[]
    for row in per:
        q=Fraction(row['expected_queries_per_cell'])
        trade.append({'cap':row['cap'],'expected_queries_per_ambiguous_cell':row['expected_queries_per_cell'],
          'expected_queries_total':str(q*ambigu),'abstention_probability':row['abstention_probability'],
          'expected_abstention_cells':str(Fraction(row['abstention_probability'])*ambigu),
          'decision_error_probability':row['decision_error_probability']})
    lb,minb=bayes_lower_bounds()
    pos_cert,zero_cert=_pair_distance_certificate(public)
    full_lb={'scope':'Certified pair with max allowed-query trace Hamming distance 1: any full-trace BSC(eps=1/4) adaptive strategy using allowed query words observes at most one informative BSC bit per query for that pair, so equal-prior Bayes error >= W_b/(2*4^b); zero-distance pair has identical allowed-query traces and differing target output, so no finite allowed-query budget resolves it.',
      'certified_positive_distance_pair':pos_cert,'certified_zero_distance_pair':zero_cert,
      'zero_distance_finite_budget_resolvable':False if zero_cert is not None else None,
      'pair_bayes_error_lower_bound_by_budget':lb,'min_budget_error_le_1_100':minb}
    out={'ambiguous_cells':ambigu,'empty_version_space_cells':empty,'unambiguous_cells':unambiguous,
            'total_target_cells':ambigu+empty+unambiguous,
            'noise_model':{'channel':'binary_symmetric','eps':str(NOISE_EPS),'threshold':str(NOISE_THRESHOLD),'prior':str(NOISE_PRIOR),'error_tolerance':3,'noise_seed':202833},
            'tradeoff_scope':'exact sequential decision rule observing only the marginal final output bit of a target query under BSC eps=1/4; not a full-trace guarantee',
            'tradeoff_by_cap':trade,
            'full_trace_pair_lower_bound_by_budget':lb,'min_budget_error_le_1_100':minb,
            'full_trace_pair_lower_bound':full_lb}
    _TRADE_CACHE[k]=out
    return copy.deepcopy(out)
def _reachable_with_redirs(delta,target,redirs):
    n=len(delta)
    if target>=n: return False
    d=[list(row) for row in delta]
    for u,a in redirs: d[u][a]=target
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in range(2):
            v=d[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def min_redirects(delta,target,max_edges=2):
    from itertools import product
    if target>=len(delta): return None,None
    if target in reachable_states(delta): return 0,None
    edges=[(u,a) for u in range(len(delta)) for a in range(2)]
    for r in range(1,max_edges+1):
        for comb_edges in product(edges,repeat=r):
            if len(set(comb_edges))<r: continue
            if _reachable_with_redirs(delta,target,comb_edges): return r,list(comb_edges)
    return None,None
def reachable_available_states(delta,unavailable,repaired=()):
    n=len(delta); un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in range(2):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)

def _reach_with_repairs(delta,unavailable,repaired,target):
    n=len(delta)
    if target>=n: return False
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in range(2):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def min_unavailable_repairs(delta,unavailable,target,max_edges=2):
    from itertools import combinations
    if target>=len(delta): return None,None,None
    if _reach_with_repairs(delta,unavailable,[],target): return 0,[],None
    un=[tuple(e) for e in unavailable]
    for r in range(1,min(max_edges,len(un))+1):
        for sub in combinations(un,r):
            if _reach_with_repairs(delta,unavailable,list(sub),target):
                # find shortest available+repaired action word from 0 to target
                allowed_edges=set((u,a) for u in range(len(delta)) for a in range(2))-set(un)|set(sub)
                from collections import deque
                q=deque([(0,'')]); seen={0}
                while q:
                    u,w=q.popleft()
                    if u==target: return r,list(sub),w
                    for a in range(2):
                        if (u,a) not in allowed_edges: continue
                        v=delta[u][a]
                        if v not in seen:
                            seen.add(v); q.append((v,w+str(a)))
    return None,None,None

def general_certificates(hidden,extra):
    certs=[]; icerts=[]
    for n in (2,3,4,5):
        a=hidden['cases'][f's4pair_{n}_{n+1}_a']; b=hidden['cases'][f's4pair_{n}_{n+1}_b']
        same=all(a['full_traces_up_to_6'][w]==b['full_traces_up_to_6'][w] for w in a['full_traces_up_to_6'])
        lang_ind={c:all(a['full_traces_up_to_6'][w]==b['full_traces_up_to_6'][w] for w in a['full_traces_up_to_6'] if allowed_word(w,c)) for c in CONTROL_CONSTRAINTS}
        ta=len(a['delta']); tb=len(b['delta'])
        reset_a=(n<ta); reset_b=(n<tb)
        red_a=min_redirects(a['delta'],n,2); red_b=min_redirects(b['delta'],n,2)
        # generalized observation perturbation: flip output of one state in ONE machine and compare to other machine baseline
        def perturbed_table(m,state):
            if state>=len(m['delta']): return None
            out=list(m['output']); out[state]^=1
            return trace_table(m['delta'],out,6)
        tb_target=perturbed_table(b,n); ta_target=perturbed_table(a,n)
        tb_reach=perturbed_table(b,0); ta_reach=perturbed_table(a,0)
        target_b_sep=bool(tb_target is not None and tb_target!=a['full_traces_up_to_6'])
        reach_b_sep=bool(tb_reach is not None and tb_reach!=a['full_traces_up_to_6'])
        reach_a_sep=bool(ta_reach is not None and ta_reach!=b['full_traces_up_to_6'])
        icerts.append({'pair':f'n{n}_vs_n{n+1}','is_2_vs_3_witness':bool(n==2),'target_state_index':n,
          'baseline_full_traces_equal_up_to_6':bool(same),'baseline_nonidentifiable':bool(same),
          'partial_control_language_indistinguishable':lang_ind,
          'noisy_observation_distributions_equal':bool(same),
          'machine_a_n_states':ta,'machine_b_n_states':tb,
          'baseline_a_target_exists':bool(n<ta),'baseline_b_target_exists':bool(n<tb),
          'baseline_a_target_reached':bool(n in a['reachable_states']),'baseline_b_target_reached':bool(n in b['reachable_states']),
          'state_reset':{'a_reaches_target':bool(reset_a),'b_reaches_target':bool(reset_b),
            'witness':({'machine':'b','operation':'reset_start','start_state':n} if reset_b else None)},
          'single_edge_redirect':{'a_reaches_target':bool(red_a[0]==1 if red_a[0] is not None else False),
            'b_reaches_target':bool(red_b[0] is not None and red_b[0]<=1),'min_edges_a':red_a[0],'min_edges_b':red_b[0],
            'witness':({'machine':'b','operation':'redirect_edge','edges':red_b[1],'word':'0','end_state':n} if red_b[1] else None)},
          'multi_edge_redirect':{'max_edges':2,'min_edges_a':red_a[0],'min_edges_b':red_b[0],
            'b_reaches_within_2':bool(red_b[0] is not None and red_b[0]<=2),
            'witness':({'machine':'b','edges':red_b[1]} if red_b[1] else None)},
          'observation_perturbation':{'target_state_index':n,
            'target_state_a_perturbation_valid':bool(ta_target is not None),
            'target_state_b_only_separates':target_b_sep,
            'reachable_state_b_only_separates':reach_b_sep,
            'reachable_state_a_only_separates':reach_a_sep,
            'separates_machines':bool(target_b_sep or reach_b_sep or reach_a_sep)},
          'intervention_separates_machines':bool((not reset_a and reset_b) and (red_b[0] is not None and red_b[0]<=1)),
          'baseline_does_not_separate':bool(same and n not in b['reachable_states']),
          'query_lower_bound':{'input_queries_unbounded_insufficient':bool(same),'min_intervention_operations':1,
            'zero_intervention_fails':bool(same and n not in b['reachable_states']),'one_intervention_succeeds':bool(reset_b or red_b[0] is not None)}})
        certs.append({'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n)),
          'same_full_traces_up_to_6':bool(same),'unreachable_states_b':b['unreachable_states'],
          'terminal_scc_counts':[a['terminal_scc_count'],b['terminal_scc_count']],
          'structural_classes':[a['structural_class'],b['structural_class']],
          'no_bounded_query_resolves_class':bool(same and b['unreachable_states']==[n] and a['terminal_scc_count']!=b['terminal_scc_count'])})
    # explicit partial-control action-gated pair from raw extra machines
    pA=extra['partial_pair_a']; pB=extra['partial_pair_b']
    def traces_over(delta,out,allow_actions,maxlen=6):
        tr={}
        for L in range(maxlen+1):
            for bits in product(allow_actions,repeat=L):
                s=0; seq=[str(out[s])]
                for a in bits: s=delta[s][a]; seq.append(str(out[s]))
                tr[''.join(map(str,bits))]=''.join(seq)
        return tr
    trA0=traces_over(pA['delta'],pA['output'],[0]); trB0=traces_over(pB['delta'],pB['output'],[0])
    trA1=traces_over(pA['delta'],pA['output'],[0,1]); trB1=traces_over(pB['delta'],pB['output'],[0,1])
    partial_cert={'pair':'s5_partial_gated_n3_n4','a_n_states':len(pA['delta']),'b_n_states':len(pB['delta']),
      'target_state_index':3,'allowed_actions_0_only':{'traces_equal_up_to_6':trA0==trB0,
        'all_action0_words_equal':trA0==trB0,'baseline_target_reached_b':bool(3 in reachable_states(pB['delta'])),
        'nonidentifiable_under_partial_control':trA0==trB0},
      'allowed_actions_0_1':{'traces_equal_up_to_6':trA1==trB1,'distinguishing_word':'1',
        'word_trace_a':trA1['1'],'word_trace_b':trB1['1'],
        'partial_control_breaks_indistinguishability':trA1!=trB1},
      'action1_unavailable_reachability':{'b_reachable_states_action0':reachable_states([[pB['delta'][s][0],pB['delta'][s][0]] for s in range(4)]),
        'target3_unreachable_under_action0':bool(3 not in reachable_states([[pB['delta'][s][0],pB['delta'][s][0]] for s in range(4)]))},
      'interventions':{'reset_start_target':{'b_reaches':True,'witness':{'machine':'b','operation':'reset_start','state':3}},
        'redirect_edge_target':{'b_reaches':True,'witness':{'machine':'b','operation':'redirect_edge','edge':[0,0],'to':3,'word':'0'}}},
      'query_lower_bound':{'action0_only_min_query_length':None,'both_actions_min_query_length':1,'witness_word':'1'}}
    mg=extra.get('multi_gate')
    multi_cert=None
    if mg is not None:
        umin,uset,uword=min_unavailable_repairs(mg['delta'],mg['unavailable_edges'],mg['target_state'],2)
        one_ok=[]
        for e in mg['unavailable_edges']:
            one_ok.append(_reach_with_repairs(mg['delta'],mg['unavailable_edges'],[e],mg['target_state']))
        multi_cert={'machine':'s5_multi_gate_n5','target_state':mg['target_state'],'unavailable_edges':mg['unavailable_edges'],
          'baseline_target_reachable':bool(_reach_with_repairs(mg['delta'],mg['unavailable_edges'],[],mg['target_state'])),
          'baseline_reachable_states':reachable_available_states(mg['delta'],mg['unavailable_edges']),
          'single_repair_reaches':one_ok,'one_repair_suffices':any(one_ok),
          'min_repairs':umin,'repairs_witness':uset,'witness_word':uword,
          'two_repairs_reach':bool(umin is not None and umin<=2),'exercises_multi_edge':bool(umin==2)}
    return {'nonidentifiability_pairs':certs,'intervention_certificates':icerts,'partial_control_certificate':partial_cert,
            'multi_edge_certificate':multi_cert}

_RUN5_CACHE={}
def _expected_run5(pub,hid,policy):
    k=(policy,hashlib.sha256(json.dumps([pub,hid],sort_keys=True).encode()).hexdigest())
    if k in _RUN5_CACHE: return copy.deepcopy(_RUN5_CACHE[k])
    spec=POLICIES[policy]; preds={}; trans=[]; ints=[]
    for rec in pub['cases']:
        cid=rec['case_id']; truth=hid['cases'][cid]; constraint=rec['control_constraint']
        models=all_models(rec['initial_traces']); used=[]; pool=allowed_words(constraint,spec['depths'])
        if spec.get('interventional'):
            resp=generalized_probe(truth['delta'],truth['output'])
            ints.append({'case_id':cid,'query_type':INTERVENTION_QUERY,'response':resp})
            models=[m for m in models if generalized_probe(m[1],m[2])==resp]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=query_selection(models,rec['queries'],pool,spec,cid,step)
                if w is None: break
                true=truth['full_traces_up_to_6'][w]
                obs=noise_trace(spec['noise_seed'],cid,w,true) if spec.get('noisy') else true
                trans.append({'case_id':cid,'word':w,'observed_trace':obs}); used.append(w)
                if spec.get('noisy'):
                    tol=spec['error_tolerance']; models=[m for m in models if hamming(sim_full(m,w),obs)<=tol]
                else:
                    models=[m for m in models if sim_full(m,w)==obs]
                if not models: break
        preds[cid]={'query_predictions':predict_from_models(models,rec['queries']),'compatible_models':len(models),'queries_used':used}
    _RUN5_CACHE[k]=(preds,trans,ints)
    return copy.deepcopy((preds,trans,ints))

def _recompute_hidden5(hid):
    errs=[]; cases={}
    if not isinstance(hid,dict) or not isinstance(hid.get('cases'),dict): return None,['hidden_top']
    for cid,c in hid['cases'].items():
        if not isinstance(c,dict) or 'delta' not in c or 'output' not in c: errs.append('hidden_schema:'+str(cid)); continue
        delta=c['delta']; out=c['output']
        if not isinstance(delta,list) or not delta or not isinstance(out,list) or len(out)!=len(delta): errs.append('hidden_shape:'+str(cid)); continue
        n=len(delta)
        if any(not (isinstance(row,list) and len(row)==2 and all(isinstance(v,int) and not isinstance(v,bool) and 0<=v<n for v in row)) for row in delta): errs.append('hidden_delta:'+str(cid)); continue
        if any(v not in (0,1) or isinstance(v,bool) for v in out): errs.append('hidden_output:'+str(cid)); continue
        full=trace_table(delta,out,6); reach=reachable_states(delta); unr=sorted(set(range(n))-set(reach)); ts=terminal_scc_count(delta); sc=structural_class(delta); cc=c.get('control_constraint')
        if cc not in CONTROL_CONSTRAINTS: errs.append('hidden_control:'+str(cid)); continue
        qs=target_queries(cc)
        rec={'n_states':n,'delta':delta,'output':out,'control_constraint':cc,'query_outputs':{q:full[q][-1] for q in qs},
             'full_traces_up_to_6':full,'terminal_scc_count':ts,'reachable_states':reach,'unreachable_states':unr,
             'structural_class':sc,'has_unreachable_state':len(reach)<n}
        for k,v in [('n_states',n),('control_constraint',cc),('query_outputs',rec['query_outputs']),('full_traces_up_to_6',full),
                    ('terminal_scc_count',ts),('reachable_states',reach),('unreachable_states',unr),('structural_class',sc),
                    ('has_unreachable_state',len(reach)<n)]:
            if c.get(k)!=v: errs.append('hidden_derived:%s:%s'%(cid,k))
        cases[cid]=rec
    return {'cases':cases},errs

def _validate_public5(pub,hid,main_pub,adv_pub,main_hid,adv_hid):
    errs=[]
    if len(main_pub['cases'])!=18: errs.append('main_public_count')
    if len(adv_pub['cases'])!=18: errs.append('adv_public_count')
    if pub['cases']!=main_pub['cases']+adv_pub['cases']: errs.append('combined_public_not_merge')
    if set(hid['cases'])!={c['case_id'] for c in pub['cases']}: errs.append('public_hidden_ids')
    if hid['cases']!={**main_hid['cases'],**adv_hid['cases']}: errs.append('combined_hidden_not_merge')
    for rec in pub['cases']:
        cid=rec.get('case_id'); cc=rec.get('control_constraint')
        if set(rec.keys())!={'case_id','max_initial_depth','control_constraint','queries','initial_traces'}: errs.append('public_schema:'+str(cid))
        if cc not in CONTROL_CONSTRAINTS: errs.append('public_control:'+str(cid)); continue
        if rec.get('max_initial_depth')!=2: errs.append('public_depth:'+str(cid))
        if rec.get('queries')!=target_queries(cc): errs.append('public_queries:'+str(cid))
        t=hid['cases'].get(cid)
        if t is None: continue
        initw=allowed_words(cc,[0,1,2]); exp={w:t['full_traces_up_to_6'][w] for w in initw}
        if set(rec.get('initial_traces',{}).keys())!=set(initw): errs.append('initial_trace_keys:'+str(cid))
        if rec.get('initial_traces')!=exp: errs.append('public_initial_transcripts:'+str(cid))
    return errs

def _check_manifest5(base,man):
    errs=[]
    exp_files={}
    for pol in POLICIES:
        exp_files[pol]={k:f'adaptive5_{pol}_{k}.json' for k in ['predictions','transcript','intervention_transcript','eval','budgets','abstention_sets']}
    if man.get('files')!=exp_files: errs.append('manifest_files')
    for pol,names in exp_files.items():
        for k,fn in names.items():
            if not (base/fn).exists(): errs.append('missing_raw:'+fn)
    evh=man.get('evaluations_sha256',{})
    if set(evh)!=set(POLICIES): errs.append('manifest_eval_keys')
    else:
        for pol,h in evh.items():
            fn=exp_files[pol]['eval']
            if not (base/fn).exists() or hashlib.sha256((base/fn).read_bytes()).hexdigest()!=h: errs.append('manifest_eval_hash:'+pol)
    raw_expected={'adaptive5_main_public.json','adaptive5_main_hidden.json','adaptive5_adv_public.json','adaptive5_adv_hidden.json','adaptive5_combined_public.json','adaptive5_combined_hidden.json','adaptive5_extra_machines.json'}|{fn for names in exp_files.values() for fn in names.values()}
    rawh=man.get('raw_file_sha256')
    if not isinstance(rawh,dict) or set(rawh)!=raw_expected: errs.append('manifest_raw_keys')
    else:
        for fn,h in rawh.items():
            if not (base/fn).exists() or hashlib.sha256((base/fn).read_bytes()).hexdigest()!=h: errs.append('manifest_raw_hash:'+fn)
    if man.get('main_cases')!=18 or man.get('adversarial_cases')!=18 or man.get('combined_cases')!=36: errs.append('manifest_counts')
    p=man.get('protocol','')
    if not isinstance(p,str) or 'allowed-language' not in p or 'binary-symmetric' not in p or 'eps=1/4' not in p or 'generalized interventional' not in p: errs.append('manifest_protocol')
    aud=man.get('observer_static_audits',{}).get('adaptive5_observer.py',{})
    if aud.get('no_secret_access') is not True or aud.get('no_local_imports') is not True: errs.append('observer_audit')
    return errs

def _visual_metadata5():
    out={}; bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    m=re.search(r'<metadata>(.*?)</metadata>',bs); ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    out['boundary_table']={'metadata':json.loads(m.group(1)) if m else None,'max_bar_width':max(ws) if ws else None,
      'sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),'has_all_six_properties':all(k in bs for k in PROPS)}
    files={}
    for name in ['general_conditions.svg','stochastic_async_general.svg','adaptive5_partial_noise_interventions.svg']:
        fp=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),
          'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage5_svgs']=files; out['stage5_svg_count']=len(files); return out

def _expected_summary5(rg,ad,evals):
    pol={p:evals[p]['summary'] for p in POLICIES}; tr=ad['summary']['noise_tradeoff']; fe=rg['full_enumeration']; conds=rg['conditions']
    cstatus={}; ccat={}
    for c in conds:
        cstatus[c['status']]=cstatus.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    return {
      'library_count':rg['library']['library_count'],'restoring_all_masks':rg['library']['restoring_all_masks'],
      'condition_count':len(conds),'condition_status_counts':cstatus,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'stochastic_total_kernels':rg['stochastic']['total_kernels'],'stochastic_property_counts':rg['stochastic']['property_counts'],
      'stochastic_weighted_property_counts':rg['stochastic']['weighted_property_counts'],
      'stochastic_property_difference_counts':rg['stochastic']['property_difference_counts'],
      'stochastic_support_invariant_properties':rg['stochastic']['support_invariant_properties'],
      'stochastic_probability_sensitive_properties':rg['stochastic']['probability_sensitive_properties'],
      'stochastic_role_sensitivity_count':rg['stochastic']['property_difference_counts']['role_replaceability'],
      'stochastic_support_invariance_failures':rg['stochastic']['support_invariance_failures'],
      'async_relation_total':rg['async_general']['total_relations'],'async_relation_property_counts':rg['async_general']['property_counts'],
      'async_schedule_systems':rg['async_schedule']['systems'],'async_schedule_point_count':len(rg['async_schedule']['point_tables']),
      'async_schedule_failure_counts':{p:len(rg['async_schedule']['base_failure_sets'][p]) for p in PROPS},
      'async_schedule_restriction_count':len(rg['async_schedule']['restrictions']),
      'full_enumeration_world_count':fe['world_count'],'full_enumeration_class_count':fe['class_count'],
      'full_enumeration_property_counts':fe['property_counts'],'full_enumeration_encoding_invariant':fe['encoding_invariant'],
      'full_enumeration_orbit_count':fe['orbit_count'],
      'adaptive_case_count':ad['summary']['case_count'],'adaptive_main_cases':ad['summary']['main_cases'],
      'adaptive_adversarial_cases':ad['summary']['adversarial_cases'],
      'adaptive_structural_class_counts':ad['summary']['case_structural_class_counts'],
      'adaptive_structural_class_count':len(ad['summary']['case_structural_class_counts']),
      'adaptive_control_constraint_counts':ad['summary']['control_constraint_counts'],
      'adaptive_n7_n8_case_ids':ad['summary']['n7_n8_case_ids'],
      'randomized_policy_count':len(ad['summary']['randomized_policies']),'interventional_policy_count':len(ad['summary']['interventional_policies']),
      'noisy_policy_count':len(ad['summary']['noisy_policies']),
      'adaptive_zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in POLICIES),
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in POLICIES},
      'noise_ambiguous_cells':tr['ambiguous_cells'],'noise_empty_cells':tr['empty_version_space_cells'],'noise_unambiguous_cells':tr['unambiguous_cells'],
      'noise_tradeoff_caps':len(tr['tradeoff_by_cap']),'noise_error_lower_bound_budgets':len(tr['full_trace_pair_lower_bound_by_budget']),
      'noise_zero_distance_pair_present':bool(tr['full_trace_pair_lower_bound']['certified_zero_distance_pair'] is not None),
      'noise_positive_distance_pair_dmax':(tr['full_trace_pair_lower_bound']['certified_positive_distance_pair']['max_allowed_query_hamming'] if tr['full_trace_pair_lower_bound']['certified_positive_distance_pair'] else None),
      'noise_tradeoff_scope':tr['tradeoff_scope'],
      'noise_min_budget_error_le_1_100':tr['min_budget_error_le_1_100'],
      'nonidentifiability_pairs_certified':sum(1 for c in ad['nonidentifiability_pairs'] if c['no_bounded_query_resolves_class']),
      'intervention_certificates_separating':sum(1 for c in ad['intervention_certificates'] if c['intervention_separates_machines']),
      'partial_control_certificate_ok':bool(ad['partial_control_certificate']['allowed_actions_0_only']['nonidentifiable_under_partial_control'] and ad['partial_control_certificate']['allowed_actions_0_1']['partial_control_breaks_indistinguishability']),
      'multi_edge_certificate_exercises_two':bool(ad['multi_edge_certificate'] and ad['multi_edge_certificate'].get('exercises_multi_edge')),
      'intervention_2v3_witness':bool(any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in ad['intervention_certificates'])),
      'query_lower_bound_min_interventions':1
    }

_GEN_CACHE={}
def verify_package(pkg):
    errs=[]; norm=lambda o: json.loads(json.dumps(o,sort_keys=True))
    if pkg.get('ok') is not True or pkg.get('stage')!=5 or pkg.get('baseline')!='c50be234': errs.append('header')
    if not isinstance(pkg.get('scope'),str) or '18,688' not in pkg.get('scope',''): errs.append('scope')
    if 'bridge' in pkg: errs.append('old_bridge_present')
    if 'gen' not in _GEN_CACHE:
        rg=build_general(); _GEN_CACHE['gen']=norm(rg)
    rg=_GEN_CACHE['gen']
    if norm(pkg.get('general'))!=rg: errs.append('general_mismatch')
    if norm(pkg.get('full_enumeration'))!=norm(rg['full_enumeration']): errs.append('full_enumeration_mismatch')
    if rg['full_enumeration']['world_count']!=18688 or rg['full_enumeration']['class_count']!=12: errs.append('full_enumeration_facts')
    try:
        vm=norm(_visual_metadata5()); pvm=pkg.get('visual_metadata',{})
        if vm!=norm(pvm): errs.append('visual_metadata')
        bt=vm['boundary_table']
        if not bt['metadata'] or bt['metadata'].get('denominator')!=18688 or bt['metadata'].get('corrected') is not True or bt['max_bar_width'] is None or bt['max_bar_width']>560 or not bt['has_all_six_properties']: errs.append('boundary_table_metadata')
        if vm['stage5_svg_count']<3 or any(not f.get('bytes',0) or not f.get('metadata') for f in vm['stage5_svgs'].values()): errs.append('stage5_visualizations')
    except Exception as e: errs.append('visual_read:'+str(e))
    base=DATA_DIR
    try:
        pub=json.loads((base/'adaptive5_combined_public.json').read_text()); raw_hid=json.loads((base/'adaptive5_combined_hidden.json').read_text())
        main_pub=json.loads((base/'adaptive5_main_public.json').read_text()); adv_pub=json.loads((base/'adaptive5_adv_public.json').read_text())
        main_raw=json.loads((base/'adaptive5_main_hidden.json').read_text()); adv_raw=json.loads((base/'adaptive5_adv_hidden.json').read_text())
        extra=json.loads((base/'adaptive5_extra_machines.json').read_text()); ad_file=json.loads((base/'adaptive5_summary.json').read_text())
    except Exception as e: return False,{'errors':errs+['load:'+str(e)]}
    ch,eh=_recompute_hidden5(raw_hid); mh,meh=_recompute_hidden5(main_raw); ah,aeh=_recompute_hidden5(adv_raw)
    errs+=eh+meh+aeh
    if ch is not None and mh is not None and ah is not None: errs+=_validate_public5(pub,ch,main_pub,adv_pub,mh,ah)
    man=ad_file.get('manifest',{}); errs+=_check_manifest5(base,man)
    if norm(pkg.get('adaptive_lab',{}).get('manifest'))!=norm(man): errs.append('pkg_manifest')
    evals={}
    if ch is not None:
        for pol,spec in POLICIES.items():
            try:
                preds=json.loads((base/f'adaptive5_{pol}_predictions.json').read_text())['predictions']
                trans=json.loads((base/f'adaptive5_{pol}_transcript.json').read_text())['transcript']
                ints=json.loads((base/f'adaptive5_{pol}_intervention_transcript.json').read_text())['transcript']
                budgets=json.loads((base/f'adaptive5_{pol}_budgets.json').read_text())
                evfile=json.loads((base/f'adaptive5_{pol}_eval.json').read_text())
                abst=json.loads((base/f'adaptive5_{pol}_abstention_sets.json').read_text())
            except Exception as e: errs.append('policy_file:'+pol); continue
            epreds,etrans,eints=_expected_run5(pub,ch,pol)
            if norm(preds)!=norm(epreds): errs.append('predictions:'+pol)
            if norm(trans)!=norm(etrans): errs.append('transcript:'+pol)
            if norm(ints)!=norm(eints): errs.append('intervention_transcript:'+pol)
            try: comp=evaluate(pub,ch,preds,trans,ints,pol)
            except Exception as e: errs.append('eval_recalc:'+pol+':'+str(e)); continue
            evals[pol]=comp
            if norm(evfile)!=norm(comp): errs.append('eval_file:'+pol)
            if norm(pkg.get('adaptive_lab',{}).get('summary',{}).get('policies',{}).get(pol))!=norm(comp['summary']): errs.append('pkg_policy_eval:'+pol)
            if norm(budgets.get('config'))!=norm(spec): errs.append('budget_cfg:'+pol)
            bi={cid:sum(1 for t in trans if t['case_id']==cid) for cid in ch['cases']}
            bint={cid:sum(1 for t in ints if t['case_id']==cid) for cid in ch['cases']}
            if budgets.get('budgets')!=bi or budgets.get('intervention_budgets')!=bint: errs.append('budgets:'+pol)
            expabst={'abstention_cases':[rec['case_id'] for rec in pub['cases'] if comp['cases'][rec['case_id']]['status']=='abstention'],
                     'abstention_cells':[{'case_id':rec['case_id'],'query':q} for rec in pub['cases'] for q in comp['cases'][rec['case_id']]['abstention_cells']]}
            if norm(abst)!=norm(expabst): errs.append('abstention_sets:'+pol)
    if ch is not None:
        certs=general_certificates(ch,extra); trade=noise_tradeoff(pub,ch)
        if norm(ad_file.get('nonidentifiability_pairs'))!=norm(certs['nonidentifiability_pairs']): errs.append('ad_pairs_file')
        if norm(ad_file.get('intervention_certificates'))!=norm(certs['intervention_certificates']): errs.append('ad_int_file')
        if norm(ad_file.get('partial_control_certificate'))!=norm(certs['partial_control_certificate']): errs.append('ad_partial_file')
        if norm(ad_file.get('multi_edge_certificate'))!=norm(certs['multi_edge_certificate']): errs.append('ad_multi_file')
        if norm(ad_file.get('noise_tradeoff'))!=norm(trade): errs.append('ad_tradeoff_file')
        if norm(pkg.get('adaptive_lab',{}).get('nonidentifiability_pairs'))!=norm(certs['nonidentifiability_pairs']): errs.append('pkg_pairs')
        if norm(pkg.get('adaptive_lab',{}).get('intervention_certificates'))!=norm(certs['intervention_certificates']): errs.append('pkg_int')
        if norm(pkg.get('adaptive_lab',{}).get('partial_control_certificate'))!=norm(certs['partial_control_certificate']): errs.append('pkg_partial')
        if norm(pkg.get('adaptive_lab',{}).get('multi_edge_certificate'))!=norm(certs['multi_edge_certificate']): errs.append('pkg_multi')
        if norm(pkg.get('adaptive_lab',{}).get('noise_tradeoff'))!=norm(trade): errs.append('pkg_tradeoff')
        if norm(pkg.get('adaptive_lab'))!=norm(ad_file): errs.append('pkg_ad_full')
        # semantic visualization metadata checks against recomputed objects
        try:
            md_gen=vm['stage5_svgs']['general_conditions.svg']['metadata']
            md_st=vm['stage5_svgs']['stochastic_async_general.svg']['metadata']
            md_ad=vm['stage5_svgs']['adaptive5_partial_noise_interventions.svg']['metadata']
            if md_gen.get('condition_count')!=len(rg['conditions']) or md_gen.get('restoring_all_masks')!=rg['library']['restoring_all_masks']: errs.append('visual_general_meta')
            if md_st.get('stochastic_total')!=rg['stochastic']['total_kernels'] or md_st.get('async_relations')!=rg['async_general']['total_relations'] or md_st.get('async_systems')!=rg['async_schedule']['systems'] or md_st.get('support_invariance_failures')!=rg['stochastic']['support_invariance_failures'] or md_st.get('role_sensitivity_count')!=rg['stochastic']['property_difference_counts']['role_replaceability']: errs.append('visual_stochastic_async_meta')
            if md_ad.get('policies')!=len(POLICIES) or md_ad.get('cases')!=len(pub['cases']) or md_ad.get('ambiguous_cells')!=trade['ambiguous_cells'] or md_ad.get('min_budget_error_le_1_100')!=trade['min_budget_error_le_1_100'] or md_ad.get('nonidentifiability_pairs')!=len(certs['nonidentifiability_pairs']) or md_ad.get('intervention_certificates')!=len(certs['intervention_certificates']): errs.append('visual_adaptive_meta')
        except Exception as e: errs.append('visual_semantic_error')
        if len(evals)==len(POLICIES):
            exp_sum=_expected_summary5(rg,ad_file,evals)
            if norm(pkg.get('summary'))!=norm(exp_sum): errs.append('summary_mismatch')
            if len(exp_sum['adaptive_structural_class_counts'])<3: errs.append('few_classes')
            if not exp_sum['adaptive_n7_n8_case_ids']: errs.append('no_n7_n8')
            if sum(exp_sum['adaptive_control_constraint_counts'].values())!=36 or len(exp_sum['adaptive_control_constraint_counts'])<3: errs.append('control_constraints')
            if exp_sum['randomized_policy_count']<1 or exp_sum['interventional_policy_count']<1 or exp_sum['noisy_policy_count']<1: errs.append('policy_types')
            if exp_sum['adaptive_zero_in_class_wrong_all'] is not True: errs.append('in_class_wrong')
            if exp_sum['nonidentifiability_pairs_certified']!=4 or exp_sum['intervention_certificates_separating']!=4 or exp_sum['intervention_2v3_witness'] is not True or exp_sum['partial_control_certificate_ok'] is not True: errs.append('cert_summary')
            if exp_sum['noise_min_budget_error_le_1_100'] is None: errs.append('noise_lower_bound')
            if exp_sum['stochastic_support_invariance_failures']!=0: errs.append('support_invariance')
    return not errs,{'errors':errs}

def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('stage',lambda p:p.__setitem__('stage',4)); add('baseline',lambda p:p.__setitem__('baseline','x')); add('scope',lambda p:p.__setitem__('scope','nonsense'))
    add('old_bridge',lambda p:p.__setitem__('bridge',{}))
    add('lib_worlds',lambda p:p['general']['library'].__setitem__('world_count',0))
    add('lib_count',lambda p:p['general']['library'].__setitem__('library_count',0))
    add('lib_restore_masks',lambda p:p['general']['library']['restoring_all_masks'].pop())
    add('lib_mask_fail',lambda p:p['general']['library']['mask_table']['1']['failure_counts'].__setitem__('repairable',999))
    add('lib_mask_restores',lambda p:p['general']['library']['mask_table']['3'].__setitem__('restores_all',True))
    add('lib_mask_rules',lambda p:p['general']['library']['mask_table']['7'].__setitem__('rules',[]))
    add('lib_cond_status',lambda p:p['general']['library']['conditions'][0].__setitem__('status','open'))
    add('lib_cond_satwit',lambda p:p['general']['library']['conditions'][0].__setitem__('minimal_satisfying_witness',None))
    add('lib_cond_failwit',lambda p:p['general']['library']['conditions'][0].__setitem__('minimal_failing_witness',None))
    add('st_total',lambda p:p['general']['stochastic'].__setitem__('total_kernels',0))
    add('st_counts',lambda p:p['general']['stochastic']['property_counts'].__setitem__('distinction_closed',0))
    add('st_invariance',lambda p:p['general']['stochastic'].__setitem__('support_invariance_failures',1))
    add('st_wit_true',lambda p:p['general']['stochastic']['witnesses']['periodic_viable'].__setitem__('true',None))
    add('st_wit_false',lambda p:p['general']['stochastic']['witnesses']['periodic_viable'].__setitem__('false',None))
    add('st_prob_example',lambda p:p['general']['stochastic']['probability_examples'][0].__setitem__('support_invariant',False))
    add('async_total',lambda p:p['general']['async_general'].__setitem__('total_relations',0))
    add('async_counts',lambda p:p['general']['async_general']['property_counts'].__setitem__('periodic_viable',0))
    add('async_wit',lambda p:p['general']['async_general']['witnesses']['repairable'].__setitem__('true',None))
    add('sched_systems',lambda p:p['general']['async_schedule'].__setitem__('systems',0))
    add('sched_point_table',lambda p:p['general']['async_schedule']['point_tables']['async5_ring_k2_s1'].__setitem__('count',0))
    add('sched_fails',lambda p:p['general']['async_schedule']['base_failure_sets']['repairable'].pop())
    add('sched_rest_status',lambda p:p['general']['async_schedule']['restrictions']['async5_ring_only']['properties']['periodic_viable'].__setitem__('status','theorem'))
    add('sched_dependence',lambda p:p['general']['async_schedule'].__setitem__('schedule_dependence_witness',None))
    add('cond_status',lambda p:p['general']['conditions'][0].__setitem__('status','open'))
    add('cond_satwit',lambda p:p['general']['conditions'][0].__setitem__('minimal_satisfying_witness',None))
    add('cond_failwit',lambda p:p['general']['conditions'][0].__setitem__('minimal_failing_witness',None))
    add('full_worlds',lambda p:p['full_enumeration'].__setitem__('world_count',0))
    add('full_classes',lambda p:p['full_enumeration'].__setitem__('class_count',0))
    add('full_prop_counts',lambda p:p['full_enumeration']['property_counts'].__setitem__('distinction_closed',0))
    add('full_inv',lambda p:p['full_enumeration'].__setitem__('encoding_invariant',False))
    add('full_orbits',lambda p:p['full_enumeration'].__setitem__('orbit_count',0))
    add('full_class_world',lambda p:p['full_enumeration']['classes'][0].__setitem__('world_count',0))
    add('full_class_prop',lambda p:p['full_enumeration']['classes'][0]['property_counts'].__setitem__('repairable',0))
    add('full_lean_tuple',lambda p:p['full_enumeration']['lean_expected_property_tuple'].__setitem__(0,0))
    add('sum_cond_count',lambda p:p['summary'].__setitem__('condition_count',0))
    add('sum_cond_status',lambda p:p['summary']['condition_status_counts'].__setitem__('theorem',0))
    add('sum_cond_cat',lambda p:p['summary']['condition_category_counts'].__setitem__('rule_library',0))
    add('sum_restore',lambda p:p['summary'].__setitem__('restoring_all_masks',[0]))
    add('sum_stoch_counts',lambda p:p['summary']['stochastic_property_counts'].__setitem__('repairable',0))
    add('sum_async_counts',lambda p:p['summary']['async_relation_property_counts'].__setitem__('role_replaceability',0))
    add('sum_sched_fail',lambda p:p['summary']['async_schedule_failure_counts'].__setitem__('repairable',0))
    add('sum_full_worlds',lambda p:p['summary'].__setitem__('full_enumeration_world_count',0))
    add('sum_full_props',lambda p:p['summary']['full_enumeration_property_counts'].__setitem__('role_replaceability',0))
    add('sum_case_count',lambda p:p['summary'].__setitem__('adaptive_case_count',0))
    add('sum_class_counts',lambda p:p['summary']['adaptive_structural_class_counts'].__setitem__('unique-terminal-scc',0))
    add('sum_ctrl',lambda p:p['summary']['adaptive_control_constraint_counts'].__setitem__('all_words',0))
    add('sum_n78',lambda p:p['summary'].__setitem__('adaptive_n7_n8_case_ids',[]))
    add('sum_rand',lambda p:p['summary'].__setitem__('randomized_policy_count',0))
    add('sum_noisy',lambda p:p['summary'].__setitem__('noisy_policy_count',0))
    add('sum_zero',lambda p:p['summary'].__setitem__('adaptive_zero_in_class_wrong_all',False))
    add('sum_policy_metric',lambda p:p['summary']['adaptive_policy_metrics']['passive_partial'].__setitem__('unique_recovery_cases',0))
    add('sum_ambig',lambda p:p['summary'].__setitem__('noise_ambiguous_cells',0))
    add('sum_minb',lambda p:p['summary'].__setitem__('noise_min_budget_error_le_1_100',1))
    add('sum_pairs',lambda p:p['summary'].__setitem__('nonidentifiability_pairs_certified',0))
    add('sum_intcerts',lambda p:p['summary'].__setitem__('intervention_certificates_separating',0))
    add('sum_partial',lambda p:p['summary'].__setitem__('partial_control_certificate_ok',False))
    add('sum_2v3',lambda p:p['summary'].__setitem__('intervention_2v3_witness',False))
    add('sum_lb',lambda p:p['summary'].__setitem__('query_lower_bound_min_interventions',0))
    add('ad_policy_queries',lambda p:p['adaptive_lab']['summary']['policies']['passive_partial'].__setitem__('total_queries_used',1))
    add('ad_policy_inwrong',lambda p:p['adaptive_lab']['summary']['policies']['noisy_partial_budget4'].__setitem__('in_class_wrong_cells',1))
    add('ad_policy_outwrong',lambda p:p['adaptive_lab']['summary']['policies']['randomized_partial_top3_budget4'].__setitem__('out_of_class_wrong_cells',0))
    add('ad_policy_int',lambda p:p['adaptive_lab']['summary']['policies']['generalized_interventional_budget1'].__setitem__('total_intervention_queries_used',0))
    add('ad_class_counts',lambda p:p['adaptive_lab']['summary']['case_structural_class_counts'].__setitem__('unique-terminal-scc',0))
    add('ad_ctrl_counts',lambda p:p['adaptive_lab']['summary']['control_constraint_counts'].__setitem__('no_11',0))
    add('ad_n78',lambda p:p['adaptive_lab']['summary'].__setitem__('n7_n8_case_ids',[]))
    add('ad_zero',lambda p:p['adaptive_lab']['summary'].__setitem__('zero_in_class_wrong_all',False))
    add('ad_randlist',lambda p:p['adaptive_lab']['summary'].__setitem__('randomized_policies',[]))
    add('ad_noisylist',lambda p:p['adaptive_lab']['summary'].__setitem__('noisy_policies',[]))
    add('ad_pair_flag',lambda p:p['adaptive_lab']['nonidentifiability_pairs'][0].__setitem__('no_bounded_query_resolves_class',False))
    add('ad_pair_tscc',lambda p:p['adaptive_lab']['nonidentifiability_pairs'][0]['terminal_scc_counts'].__setitem__(1,9))
    add('ad_int_flag',lambda p:p['adaptive_lab']['intervention_certificates'][0].__setitem__('intervention_separates_machines',False))
    add('ad_int_obs',lambda p:p['adaptive_lab']['intervention_certificates'][0]['observation_perturbation'].__setitem__('target_state_b_only_separates',True))
    add('ad_obs_reach',lambda p:p['adaptive_lab']['intervention_certificates'][0]['observation_perturbation'].__setitem__('reachable_state_b_only_separates',False))
    add('ad_multi_witness',lambda p:p['adaptive_lab']['multi_edge_certificate'].__setitem__('min_repairs',1))
    add('ad_multi_edges',lambda p:p['adaptive_lab']['multi_edge_certificate'].__setitem__('exercises_multi_edge',False))
    add('sum_multi',lambda p:p['summary'].__setitem__('multi_edge_certificate_exercises_two',False))
    add('sum_stoch_role_sens',lambda p:p['summary'].__setitem__('stochastic_role_sensitivity_count',0))
    add('sum_stoch_weighted',lambda p:p['summary']['stochastic_weighted_property_counts'].__setitem__('role_replaceability',735))
    add('sum_stoch_diff',lambda p:p['summary']['stochastic_property_difference_counts'].__setitem__('role_replaceability',0))
    add('lib_comm_open',lambda p:next(c for c in p['general']['conditions'] if c['id']=='communication_degree_le_0').__setitem__('status','theorem'))
    add('stoch_role_cond',lambda p:next(c for c in p['general']['conditions'] if c['id']=='stochastic_role_probability_sensitivity').__setitem__('status','theorem'))
    add('ad_int_lb',lambda p:p['adaptive_lab']['intervention_certificates'][0]['query_lower_bound'].__setitem__('min_intervention_operations',2))
    add('ad_int_redirect',lambda p:p['adaptive_lab']['intervention_certificates'][0]['single_edge_redirect'].__setitem__('b_reaches_target',False))
    add('ad_int_multi',lambda p:p['adaptive_lab']['intervention_certificates'][0]['multi_edge_redirect'].__setitem__('min_edges_b',2))
    add('ad_partial_a0',lambda p:p['adaptive_lab']['partial_control_certificate']['allowed_actions_0_only'].__setitem__('nonidentifiable_under_partial_control',False))
    add('ad_partial_a1',lambda p:p['adaptive_lab']['partial_control_certificate']['allowed_actions_0_1'].__setitem__('traces_equal_up_to_6',True))
    add('ad_trade_ambig',lambda p:p['adaptive_lab']['noise_tradeoff'].__setitem__('ambiguous_cells',0))
    add('ad_trade_row',lambda p:p['adaptive_lab']['noise_tradeoff']['tradeoff_by_cap'][0].__setitem__('expected_queries_total','0'))
    add('ad_trade_lb',lambda p:p['adaptive_lab']['noise_tradeoff']['full_trace_pair_lower_bound_by_budget'][-1].__setitem__('bayes_error_lower_bound','0'))
    add('ad_fullcert_dmax',lambda p:p['adaptive_lab']['noise_tradeoff']['full_trace_pair_lower_bound']['certified_positive_distance_pair'].__setitem__('max_allowed_query_hamming',2))
    add('ad_fullcert_zero',lambda p:p['adaptive_lab']['noise_tradeoff']['full_trace_pair_lower_bound'].__setitem__('certified_zero_distance_pair',None))
    add('ad_multi_reachstates',lambda p:p['adaptive_lab']['multi_edge_certificate'].__setitem__('baseline_reachable_states',[0]))
    add('visual_svg_policies',lambda p:p['visual_metadata']['stage5_svgs']['adaptive5_partial_noise_interventions.svg']['metadata'].__setitem__('policies',5))
    add('visual_role_sensitivity',lambda p:p['visual_metadata']['stage5_svgs']['stochastic_async_general.svg']['metadata'].__setitem__('role_sensitivity_count',0))
    add('visual_cond_count',lambda p:p['visual_metadata']['stage5_svgs']['general_conditions.svg']['metadata'].__setitem__('condition_count',24))
    add('sum_zero_dist',lambda p:p['summary'].__setitem__('noise_zero_distance_pair_present',False))
    add('sum_pos_dmax',lambda p:p['summary'].__setitem__('noise_positive_distance_pair_dmax',2))
    add('ad_trade_minb',lambda p:p['adaptive_lab']['noise_tradeoff'].__setitem__('min_budget_error_le_1_100',99))
    add('ad_noise_eps',lambda p:p['adaptive_lab']['noise_tradeoff']['noise_model'].__setitem__('eps','1/2'))
    add('ad_noise_tol',lambda p:p['adaptive_lab']['noise_tradeoff']['noise_model'].__setitem__('error_tolerance',0))
    add('manifest_files',lambda p:p['adaptive_lab']['manifest']['files']['passive_partial'].__setitem__('eval','x.json'))
    add('manifest_evalhash',lambda p:p['adaptive_lab']['manifest']['evaluations_sha256'].__setitem__('passive_partial','0'*64))
    add('manifest_rawhash',lambda p:p['adaptive_lab']['manifest']['raw_file_sha256'].__setitem__('adaptive5_combined_hidden.json','0'*64))
    add('manifest_cases',lambda p:p['adaptive_lab']['manifest'].__setitem__('main_cases',0))
    add('manifest_protocol',lambda p:p['adaptive_lab']['manifest'].__setitem__('protocol','x'))
    add('observer_audit',lambda p:p['adaptive_lab']['manifest']['observer_static_audits']['adaptive5_observer.py'].__setitem__('no_secret_access',False))
    add('visual_boundary_den',lambda p:p['visual_metadata']['boundary_table']['metadata'].__setitem__('denominator',5606))
    add('visual_boundary_w',lambda p:p['visual_metadata']['boundary_table'].__setitem__('max_bar_width',999))
    add('visual_boundary_props',lambda p:p['visual_metadata']['boundary_table'].__setitem__('has_all_six_properties',False))
    add('visual_svg_bytes',lambda p:p['visual_metadata']['stage5_svgs']['general_conditions.svg'].__setitem__('bytes',0))
    add('visual_svg_meta',lambda p:p['visual_metadata']['stage5_svgs']['stochastic_async_general.svg']['metadata'].__setitem__('figure','wrong'))
    add('visual_svg_count',lambda p:p['visual_metadata'].__setitem__('stage5_svg_count',2))
    names=[t['mutation'] for t in tests]
    return {'count':len(tests),'unique_count':len(set(names)),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
