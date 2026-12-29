"""Independent verifier for Sustained Organization Stage 4 (no generator/observer imports)."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import copy,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
DIMS=['components','memory_bits','communication_degree','causal_depth','shared_organization']
DIMS_BW=DIMS+['communication_bandwidth_bits','shared_memory_bandwidth_bits']
DIMS_ST=DIMS+['stochastic_noise_level']
DATA_DIR=Path(__file__).resolve().parent/'data'
TARGETS=['00'+''.join(map(str,w)) for w in product((0,1),repeat=4)]
INTERVENTION_QUERY='edge_redirect_unreachable_probe'
POLICIES={
 'passive':{'depths':(),'budget':0,'randomized':False,'interventional':False},
 'deterministic_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'interventional':False,'early_stop':True},
 'randomized_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202731,'early_stop':False,'interventional':False},
 'randomized_top2_budget5':{'depths':(3,4,5),'budget':5,'randomized':True,'top_k':2,'seed':202732,'early_stop':False,'interventional':False},
 'interventional_budget1':{'depths':(),'budget':0,'randomized':False,'interventional':True,'intervention_budget':1,'early_stop':False},
}
RULES=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
def _nb(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    if topo=='chain':
        if k==2: return [1-i]
        return ([i-1] if i>0 else [])+([i+1] if i+1<k else [])
    return [j for j in range(k) if j!=i]
def _autos(k,topo):
    base=[_nb(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def _micro(k,topo,rules):
    N=1<<k; F=[0]*N; nb=[_nb(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            par=0
            for j in nb[i]: par^=(s>>j)&1
            if RULES[rules[i]][((s>>i)&1)*2+par]: ns|=1<<i
        F[s]=ns
    return F
def _map(k,topo,rules,depth=1):
    F=_micro(k,topo,rules)
    for _ in range(1,depth): F=[F[F[s]] for s in range(len(F))]
    return F
def _cycles(F):
    N=len(F); seen=set(); out=[]
    for s in range(N):
        if s in seen: continue
        p=[]; pos={}; x=s
        while x not in pos and x not in seen: pos[x]=len(p); p.append(x); x=F[x]
        if x in pos:
            c=p[pos[x]:]; mn=min(range(len(c)),key=lambda i:c[i:]+c[:i]); out.append(c[mn:]+c[:mn])
        seen.update(p)
    return out
def _reach(F,V,x):
    if x in V: return True
    for _ in range(len(F)):
        x=F[x]
        if x in V: return True
    return False
def _V(k): return set(range(1,(1<<k)-1))
def _props_map(F,k,autos):
    V=_V(k); fixed=[s for s in range(len(F)) if F[s]==s]; cs=_cycles(F)
    closed=all(F[s] in V for s in V); static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(_reach(F,V,s^(1<<i)) for s in V for i in range(k))
    gen=False; gw=None
    for seed in V:
        seen=set(); x=F[seed]
        for step in range(1,len(F)+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(_reach(F,V,x^(1<<i)) for i in range(k)):
                gen=True; gw={'seed':seed,'new':x,'steps':step}; break
            x=F[x]
        if gen: break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':len(autos)>1},gw
def _map_autos(F,k,topo):
    out=[]
    for p in _autos(k,topo):
        ok=True
        for s in range(len(F)):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            fs=F[s]; fps=0
            for i in range(k):
                if (fs>>i)&1: fps|=1<<p[i]
            if F[ps]!=fps: ok=False; break
        if ok: out.append(p)
    return out
def _class_arb(F,V,bits):
    V=set(V); N=len(F); cs=_cycles(F); fixed=[s for s in range(N) if F[s]==s]
    closed=all(F[s] in V for s in V); static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(_reach(F,V,s^(1<<i)) for s in V for i in range(bits))
    gen=False
    for seed in V:
        seen=set(); x=F[seed]
        for _ in range(1,N+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(_reach(F,V,x^(1<<i)) for i in range(bits)):
                gen=True; break
            x=F[x]
        if gen: break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':False}
def _extras():
    out=[]
    F=[1,1,1,1]; out.append(('centralized_1site_2bit',{'components':1,'memory_bits':2,'communication_degree':0,'causal_depth':1,'shared_organization':1},F,[1,2],2))
    F2=[1]*16; out.append(('centralized_1site_4bit',{'components':1,'memory_bits':4,'communication_degree':0,'causal_depth':1,'shared_organization':1},F2,list(range(1,15)),4))
    return [{'class':c,'resource':r,'F':F,'viable':V,'props':_class_arb(F,V,b),'witness':{'F':F,'rules':None,'class':c}} for c,r,F,V,b in out]
def _vec(r,dims=DIMS): return tuple(r[d] for d in dims)
def _le(a,b): return all(x<=y for x,y in zip(a,b))
def _failure_set(points,prop,dims=DIMS):
    ids=sorted(points); pairs=[]
    for r in ids:
        pr=points[r]['props'][prop]; cr=points[r]['count']
        if pr<=0: continue
        for s in ids:
            ps=points[s]['props'][prop]; cs=points[s]['count']
            if cs-ps<=0: continue
            if _le(_vec(points[r]['resource'],dims),_vec(points[s]['resource'],dims)):
                pairs.append({'lower':r,'upper':s,'lower_satisfy':pr,'lower_count':cr,'upper_satisfy':ps,'upper_fail':cs-ps,
                              'lower_witness':points[r]['sat_w'][prop],'upper_witness':points[s]['fail_w'][prop]})
    return pairs
def _restricted(points,clauses):
    out={}
    for cid,d in points.items():
        ok=True
        for k,op,val in clauses:
            if k=='class_type': x=d['meta'].get('class_type')
            elif k=='topology': x=d['meta'].get('topology')
            else: x=d['resource'].get(k,d.get(k))
            if op=='in':
                if x not in val: ok=False
            elif op=='le':
                if not (x<=val): ok=False
            elif op=='eq':
                if x!=val: ok=False
        if ok: out[cid]=d
    return out
def _analyze(points,restrictions,dims=DIMS):
    base_fail={p:_failure_set(points,p,dims) for p in PROPS}
    res={}
    for R in restrictions:
        rid=R['id']; clauses=R['clauses']; rp=_restricted(points,clauses)
        entry={'id':rid,'clauses':clauses,'point_count':len(rp),'points':sorted(rp),'properties':{}}
        for p in PROPS:
            fails=_failure_set(rp,p,dims); restores=(len(fails)==0)
            minimal=True; drop={}
            if restores and clauses:
                for i in range(len(clauses)):
                    sub=_restricted(points,clauses[:i]+clauses[i+1:]); sf=_failure_set(sub,p,dims)
                    drop[i]=len(sf)==0
                    if len(sf)==0: minimal=False
            sat_pts=sorted([c for c,d in rp.items() if d['props'][p]>0],key=lambda c:_vec(rp[c]['resource'],dims))
            fail_pts=sorted([c for c,d in rp.items() if d['props'][p]<d['count']],key=lambda c:_vec(rp[c]['resource'],dims))
            sat_w=rp[sat_pts[0]]['sat_w'][p] if sat_pts else None
            fail_w=rp[fail_pts[0]]['fail_w'][p] if fail_pts else None
            status=('necessary' if minimal else 'sufficient') if restores else 'open'
            entry['properties'][p]={'failure_pairs':fails,'failure_count':len(fails),
              'restores_monotone_sufficiency':restores,'minimal_restoration':bool(restores and minimal),
              'prevents_monotone_sufficiency':not restores,'status':status,
              'vacuous_restoration':bool(restores and not sat_pts),'drop_clause_restores':drop,
              'minimal_satisfying_witness':sat_w,'minimal_failing_witness':fail_w,
              'witness_pair':({'lower':fails[0]['lower'],'upper':fails[0]['upper'],'lower_witness':fails[0]['lower_witness'],'upper_witness':fails[0]['upper_witness']} if fails else None)}
        res[rid]=entry
    return {'failed_order':dims,'base_universe_point_count':len(points),'base_failure_sets':base_fail,'restrictions':res}
BASE_RESTRICTIONS=[
 {'id':'ring_only','clauses':[['topology','in',['ring']]]},{'id':'chain_only','clauses':[['topology','in',['chain']]]},
 {'id':'ring_or_chain','clauses':[['topology','in',['ring','chain']]]},{'id':'depth_le_1','clauses':[['causal_depth','le',1]]},
 {'id':'shared_org_le_0','clauses':[['shared_organization','le',0]]},{'id':'depth_le_1_and_shared_le_0','clauses':[['causal_depth','le',1],['shared_organization','le',0]]},
 {'id':'components_le_2','clauses':[['components','le',2]]},{'id':'ring_depth_le_1','clauses':[['topology','in',['ring']],['causal_depth','le',1]]},
 {'id':'chain_depth_le_1','clauses':[['topology','in',['chain']],['causal_depth','le',1]]},{'id':'ring_k2_only','clauses':[['topology','in',['ring']],['components','le',2]]},
 {'id':'centralized_only','clauses':[['class_type','in',['centralized']]]}]
BW_RESTRICTIONS=[{'id':'comm_only','clauses':[['shared_memory_bandwidth_bits','le',0]]},{'id':'shared_only','clauses':[['communication_bandwidth_bits','le',0]]},
 {'id':'comm_bw_le_1','clauses':[['communication_bandwidth_bits','le',1]]},{'id':'shared_bw_le_2','clauses':[['shared_memory_bandwidth_bits','le',2]]},
 {'id':'components_le_2','clauses':[['components','le',2]]},{'id':'comm_only_components_le_2','clauses':[['shared_memory_bandwidth_bits','le',0],['components','le',2]]},
 {'id':'shared_only_components_le_2','clauses':[['communication_bandwidth_bits','le',0],['components','le',2]]}]
ST_RESTRICTIONS=[{'id':'deterministic_only','clauses':[['stochastic_noise_level','le',0]]},{'id':'lazy_only','clauses':[['stochastic_noise_level','le',1]]}]
ASYNC_RESTRICTIONS=[{'id':'async_ring_only','clauses':[['topology','in',['ring']]]},{'id':'async_complete_only','clauses':[['topology','in',['complete']]]},
 {'id':'async_components_le_2','clauses':[['components','le',2]]},{'id':'async_ring_k2_only','clauses':[['topology','in',['ring']],['components','le',2]]}]
def _mk_point(points,cid,res,meta,props,wid):
    d=points.setdefault(cid,{'class':cid,'resource':res,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
    d['count']+=1
    for p in PROPS:
        if props[p]:
            d['props'][p]+=1
            if p not in d['sat_w']: d['sat_w'][p]=wid
        elif p not in d['fail_w']: d['fail_w'][p]=wid
def _base_points():
    worlds,orbits,inv,counts,cc=v2._recompute(); points={}
    for w in worlds:
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"; r=v2._rt(w['k'],w['topo'],w['depth'])
        meta={'topology':w['topo'],'components':w['k'],'depth':w['depth'],'class_type':'local'}
        wid={'class':cid,'rules':list(w['rules']),'k':w['k'],'topology':w['topo'],'depth':w['depth']}
        _mk_point(points,cid,r,meta,w['props'],wid)
    for k in (2,3,4):
        aa=_autos(k,'chain')
        for depth in (1,2):
            cid=f'chain_k{k}_d{depth}'
            for rules in product(range(8),repeat=k):
                F=_map(k,'chain',rules,depth); props,_=_props_map(F,k,_map_autos(F,k,'chain'))
                r={'components':k,'memory_bits':k,'communication_degree':max(len(_nb(k,'chain',i)) for i in range(k)),'causal_depth':depth,'shared_organization':0}
                meta={'topology':'chain','components':k,'depth':depth,'class_type':'local'}
                wid={'class':cid,'rules':list(rules),'k':k,'topology':'chain','depth':depth}
                _mk_point(points,cid,r,meta,props,wid)
    for ex in _extras():
        r=ex['resource']; meta={'topology':'centralized','components':r['components'],'depth':r['causal_depth'],'class_type':'centralized'}
        wid={'class':ex['class'],'F':ex['F'],'rules':None,'topology':'centralized','k':r['components'],'depth':r['causal_depth']}
        points[ex['class']]={'class':ex['class'],'resource':r,'meta':meta,'count':1,'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},
          'sat_w':{p:wid for p in PROPS if ex['props'][p]},'fail_w':{p:wid for p in PROPS if not ex['props'][p]}}
    return points
def _bandwidth_points(base_points):
    points={}
    for cid,d in base_points.items():
        m=d['meta']
        if m['topology'] in ('ring','complete') and m['components'] in (2,3):
            r=dict(d['resource']); r['communication_bandwidth_bits']=r['communication_degree']; r['shared_memory_bandwidth_bits']=0
            points['comm_'+cid]={'class':'comm_'+cid,'resource':r,'meta':{'semantics':'comm_only','topology':m['topology'],'components':m['components'],'depth':m['depth'],'class_type':'local'},'count':d['count'],'props':dict(d['props']),'sat_w':d['sat_w'],'fail_w':d['fail_w']}
    for k in (2,3,4):
        for rules in product(range(8),repeat=k):
            F=_map(k,'complete',rules,1); autos=_map_autos(F,k,'complete'); props,_=_props_map(F,k,autos)
            cid=f'sep_shared_k{k}'
            r={'components':k,'memory_bits':k,'communication_degree':0,'causal_depth':1,'shared_organization':1,'communication_bandwidth_bits':0,'shared_memory_bandwidth_bits':k}
            meta={'semantics':'shared_only','topology':'shared','components':k,'depth':1,'class_type':'local'}
            wid={'class':cid,'rules':list(rules),'k':k,'topology':'complete','depth':1,'shared_only':True}
            d=points.setdefault(cid,{'class':cid,'resource':r,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
            d['count']+=1
            for p in PROPS:
                if props[p]:
                    d['props'][p]+=1
                    if p not in d['sat_w']: d['sat_w'][p]=wid
                elif p not in d['fail_w']: d['fail_w'][p]=wid
    for ex in _extras():
        r=dict(ex['resource']); r['communication_bandwidth_bits']=0; r['shared_memory_bandwidth_bits']=r['memory_bits']
        cid='sep_'+ex['class']; wid={'class':cid,'F':ex['F'],'rules':None,'topology':'centralized','k':r['components'],'depth':1,'shared_only':True}
        points[cid]={'class':cid,'resource':r,'meta':{'semantics':'shared_only','topology':'centralized','components':r['components'],'depth':1,'class_type':'centralized'},'count':1,
          'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},'sat_w':{p:wid for p in PROPS if ex['props'][p]},'fail_w':{p:wid for p in PROPS if not ex['props'][p]}}
    return points
def _stoch_props(rules,mix):
    F=_micro(2,'ring',rules); N=4; P=[[Fraction(0) for _ in range(N)] for _ in range(N)]
    for s in range(N):
        if mix=='det': P[s][F[s]]+=1
        else: P[s][F[s]]+=Fraction(1,2); P[s][s]+=Fraction(1,2)
    V={1,2}; closed=all(all(P[s][t]==0 for t in range(N) if t not in V) for s in V); static=any(P[s][s]==1 for s in V)
    adj=[{t for t in range(N) if P[s][t]>0} for s in range(N)]
    reach=[[False]*N for _ in range(N)]
    for st in range(N):
        reach[st][st]=True; stack=[st]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if not reach[st][v]: reach[st][v]=True; stack.append(v)
    comps=[]; used=set()
    for u in range(N):
        if u in used: continue
        C={v for v in range(N) if reach[u][v] and reach[v][u]}; used|=C; comps.append(C)
    periodic=any(len(C)>=2 and C<=V and all(v in C for u in C for v in adj[u]) for C in comps)
    def can(s):
        if s in V: return True
        seen={s}; stack=[s]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if v in V: return True
                if v not in seen: seen.add(v); stack.append(v)
        return False
    repair=all(can(s^(1<<i)) for s in V for i in range(2)); gen=False
    for seed in V:
        seen={seed}; stack=[seed]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    if v in V and v!=seed and P[v][v]==1 and all(can(v^(1<<i)) for i in range(2)): gen=True; break
                    stack.append(v)
            if gen: break
        if gen: break
    swap=lambda s: ((s&1)<<1)|((s>>1)&1)
    repl=all(P[swap(s)][swap(t)]==P[s][t] for s in range(N) for t in range(N))
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':repl}
def _stoch_points():
    points={}
    for mix,noise,cid in [('det',0,'stoch_ring_k2_det'),('lazy_half',1,'stoch_ring_k2_lazy_half')]:
        for rules in product(range(8),repeat=2):
            props=_stoch_props(rules,mix); r={'components':2,'memory_bits':2,'communication_degree':1,'causal_depth':1,'shared_organization':0,'stochastic_noise_level':noise}
            meta={'semantics':'stochastic','mix':mix,'noise':noise,'components':2,'depth':1,'class_type':'stochastic'}
            wid={'class':cid,'rules':list(rules),'mix':mix,'k':2,'topology':'ring','noise_level':noise}
            d=points.setdefault(cid,{'class':cid,'resource':r,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
            d['count']+=1
            for p in PROPS:
                if props[p]:
                    d['props'][p]+=1
                    if p not in d['sat_w']: d['sat_w'][p]=wid
                elif p not in d['fail_w']: d['fail_w'][p]=wid
    return points
def _async_props(rules,k,topo):
    N=1<<k; V=_V(k); nbs=[_nb(k,topo,i) for i in range(k)]
    def edges(s):
        out=set()
        for i in range(k):
            sb=(s>>i)&1; par=0
            for j in nbs[i]: par^=(s>>j)&1
            nb=1 if RULES[rules[i]][sb*2+par] else 0
            out.add((s & ~(1<<i))|(nb<<i))
        return out
    ed={s:edges(s) for s in range(N)}
    closed=all(all(t in V for t in ed[s]) for s in V); static=any(all(t==s for t in ed[s]) for s in V)
    periodic=False
    Vl=sorted(V); rvmap={s:{s} for s in Vl}
    for s in Vl:
        stack=[t for t in ed[s] if t in V]
        while stack:
            u=stack.pop()
            if u not in rvmap[s]: rvmap[s].add(u); stack += [t for t in ed[u] if t in V and t not in rvmap[s]]
    for s in Vl:
        C={u for u in Vl if u in rvmap[s] and s in rvmap[u]}
        if len(C)>=2: periodic=True; break
    def rv(s):
        if s in V: return True
        seen={s}; st=[s]
        while st:
            u=st.pop()
            for v in ed[u]:
                if v in V: return True
                if v not in seen: seen.add(v); st.append(v)
        return False
    repair=all(rv(s^(1<<i)) for s in V for i in range(k)); gen=False
    for seed in V:
        seen={seed}; st=[seed]
        while st:
            u=st.pop()
            for v in ed[u]:
                if v in seen: continue
                seen.add(v)
                if v in V and v!=seed and all(t==v for t in ed[v]) and all(rv(v^(1<<i)) for i in range(k)): gen=True; break
                st.append(v)
            if gen: break
        if gen: break
    repl=False
    for p in _autos(k,topo):
        if p==tuple(range(k)): continue
        ok=True
        for s in range(N):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            mapped=set()
            for t in ed[s]:
                pt=0
                for i in range(k):
                    if (t>>i)&1: pt|=1<<p[i]
                mapped.add(pt)
            if mapped!=ed[ps]: ok=False; break
        if ok: repl=True; break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':repl}
def _async_points():
    points={}
    for k in (2,3):
        for topo in ('ring','complete'):
            cid=f'async_{topo}_k{k}'; r={'components':k,'memory_bits':k,'communication_degree':max(len(_nb(k,topo,i)) for i in range(k)),'causal_depth':1,'shared_organization':1 if topo=='complete' else 0}
            meta={'semantics':'async_clock_free','topology':topo,'components':k,'depth':1,'class_type':'async'}
            for rules in product(range(8),repeat=k):
                props=_async_props(rules,k,topo); wid={'class':cid,'rules':list(rules),'k':k,'topology':topo,'depth':1}
                d=points.setdefault(cid,{'class':cid,'resource':r,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
                d['count']+=1
                for p in PROPS:
                    if props[p]:
                        d['props'][p]+=1
                        if p not in d['sat_w']: d['sat_w'][p]=wid
                    elif p not in d['fail_w']: d['fail_w'][p]=wid
    return points
def _bridge(s2_only):
    classes=[]
    for cid in sorted(s2_only):
        d=s2_only[cid]
        classes.append({'class':cid,'topology':d['meta']['topology'],'k':d['meta']['components'],'depth':d['meta']['depth'],'world_count':d['count'],'resource':d['resource']})
    classes=sorted(classes,key=lambda x:(x['topology'],x['k'],x['depth']))
    total=sum(c['world_count'] for c in classes)
    return {'stage2_class_count':len(classes),'stage2_world_total':total,'classes':classes,
      'class_worlds_formula':{str(k):8**k for k in (2,3,4)},'formula_ok':all(c['world_count']==8**c['k'] for c in classes),
      'coverage_ok':((len(classes)==12) and all(any(c['topology']==t and c['k']==k and c['depth']==d for c in classes) for t in ('ring','complete') for k in (2,3,4) for d in (1,2))),
      'stage3_atlas_point_count':14,'stage3_atlas_worlds_plus_centralized':18690,
      'concrete_witness_state_bounds':[{'machine':'w1','states':2,'bound_bits':1,'states_le_2_pow':True},{'machine':'w2','states':3,'bound_bits':2,'states_le_2_pow':True}],
      'lean_bridge_theorems':['stage2_bridge_classes_length','stage2_bridge_world_total','stage2_bridge_formula','stage2_bridge_coverage','concrete_bridge_state_bounds']}
_MONO_CACHE={}
def recompute_monotonicity():
    if 'res' in _MONO_CACHE: return _MONO_CACHE['res']
    base=_base_points(); s2={c:d for c,d in base.items() if d['meta']['class_type']=='local' and d['meta']['topology'] in ('ring','complete')}
    bw=_bandwidth_points(base); st=_stoch_points(); asy=_async_points()
    res={'base':_analyze(base,BASE_RESTRICTIONS,DIMS),'bandwidth':_analyze(bw,BW_RESTRICTIONS,DIMS_BW),'stochastic':_analyze(st,ST_RESTRICTIONS,DIMS_ST),'async':_analyze(asy,ASYNC_RESTRICTIONS,DIMS),
         'bridge':_bridge(s2),
         'point_tables':{'base':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in base.items()},
                         'bandwidth':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in bw.items()},
                         'stochastic':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in st.items()},
                         'async':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in asy.items()}},
         'raw_definitions':{'rule_count':8,'rule_names':['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity'],
           'base_dims':DIMS,'bandwidth_dims':DIMS_BW,'stochastic_dims':DIMS_ST,
           'restrictions':{'base':BASE_RESTRICTIONS,'bandwidth':BW_RESTRICTIONS,'stochastic':ST_RESTRICTIONS,'async':ASYNC_RESTRICTIONS}}}
    _MONO_CACHE['res']=res
    return res
# ---------------- adaptive4 independent recomputation ----------------
def _indep_trace_table(delta,out,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for w in product((0,1),repeat=L):
            st=0; seq=[str(out[st])]
            for a in w: st=delta[st][int(a)]; seq.append(str(out[st]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr
def _indep_reach(delta,start=0):
    seen={start}; st=[start]
    while st:
        u=st.pop()
        for a in range(2):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def _indep_scc(delta):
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
def _indep_struct(delta):
    n=len(delta); reach=_indep_reach(delta); full=(len(reach)==n); ts=_indep_scc(delta)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'
def _recompute_hidden4(hid):
    errs=[]; cases={}
    if not isinstance(hid,dict) or not isinstance(hid.get('cases'),dict): return None,['hidden_top']
    for cid,c in hid['cases'].items():
        if not isinstance(c,dict) or 'delta' not in c or 'output' not in c: errs.append('hidden_schema:'+str(cid)); continue
        delta=c['delta']; out=c['output']
        if not isinstance(delta,list) or not delta or not isinstance(out,list) or len(out)!=len(delta): errs.append('hidden_shape:'+str(cid)); continue
        n=len(delta)
        if any(not (isinstance(row,list) and len(row)==2 and all(isinstance(v,int) and not isinstance(v,bool) and 0<=v<n for v in row)) for row in delta): errs.append('hidden_delta:'+str(cid)); continue
        if any(v not in (0,1) or isinstance(v,bool) for v in out): errs.append('hidden_output:'+str(cid)); continue
        table=_indep_trace_table(delta,out,6); qout={q:table[q][-1] for q in TARGETS}
        reach=_indep_reach(delta); unr=sorted(set(range(n))-set(reach)); ts=_indep_scc(delta); sc=_indep_struct(delta)
        rec={'n_states':n,'delta':delta,'output':out,'query_outputs':qout,'full_traces_up_to_6':table,
             'terminal_scc_count':ts,'reachable_states':reach,'unreachable_states':unr,'structural_class':sc,'has_unreachable_state':bool(unr)}
        for k,v in [('n_states',n),('query_outputs',qout),('full_traces_up_to_6',table),('terminal_scc_count',ts),('reachable_states',reach),('unreachable_states',unr),('structural_class',sc),('has_unreachable_state',bool(unr))]:
            if c.get(k)!=v: errs.append('hidden_derived:%s:%s'%(cid,k))
        cases[cid]=rec
    return {'cases':cases},errs
def _validate_public4(pub,hid,main_pub,adv_pub,main_hid,adv_hid):
    errs=[]
    if len(main_pub['cases'])!=18: errs.append('main_public_count')
    if len(adv_pub['cases'])!=18: errs.append('adv_public_count')
    if pub['cases']!=main_pub['cases']+adv_pub['cases']: errs.append('combined_public_not_merge')
    if set(hid['cases'])!={c['case_id'] for c in pub['cases']}: errs.append('public_hidden_ids')
    if hid['cases']!={**main_hid['cases'],**adv_hid['cases']}: errs.append('combined_hidden_not_merge')
    init={''.join(map(str,w)) for L in range(3) for w in product((0,1),repeat=L)}
    for rec in pub['cases']:
        cid=rec.get('case_id')
        if set(rec.keys())!={'case_id','max_initial_depth','queries','initial_traces'}: errs.append('public_schema:'+str(cid))
        if rec.get('max_initial_depth')!=2: errs.append('public_depth:'+str(cid))
        if rec.get('queries')!=TARGETS: errs.append('public_queries:'+str(cid))
        if set(rec.get('initial_traces',{}).keys())!=init: errs.append('initial_trace_keys:'+str(cid))
        t=hid['cases'].get(cid)
        if t is None: continue
        exp={w:t['full_traces_up_to_6'][w] for w in init}
        if rec.get('initial_traces')!=exp: errs.append('public_initial_transcripts:'+str(cid))
    return errs
def _models4(traces):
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
def _sim4(m,w,full=False):
    n,delta,out=m; st=0; vals=[str(out[st])]
    for ch in w: st=delta[st][int(ch)]; vals.append(str(out[st]))
    return ''.join(vals) if full else str(out[st])
def _model_unreach(m):
    n,delta,out=m; return len(_indep_reach(delta))<n
def _select4(models,queries,pool,spec,cid,step):
    tvecs=[tuple(_sim4(m,q) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[_sim4(m,w,True) for m in models]; groups={}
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
def _pred4(models,queries):
    qp={}
    for q in queries:
        vals=sorted({_sim4(m,q) for m in models})
        if not models: qp[q]={'status':'abstain','values':[]}
        elif len(vals)==1: qp[q]={'status':'unique','values':vals}
        else: qp[q]={'status':'compatible_set','values':vals}
    return qp
_RUN4_CACHE={}
def _expected_run4(pub,hid,policy):
    key=(policy,hashlib.sha256(json.dumps([pub,hid],sort_keys=True).encode()).hexdigest())
    if key in _RUN4_CACHE: return copy.deepcopy(_RUN4_CACHE[key])
    spec=POLICIES[policy]; pool=[''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)]
    preds={}; trans=[]; ints=[]
    for rec in pub['cases']:
        cid=rec['case_id']; t=hid['cases'][cid]; models=_models4(rec['initial_traces']); used=[]
        if spec.get('interventional'):
            unr=t['unreachable_states']; resp=bool(unr)
            ints.append({'case_id':cid,'query_type':INTERVENTION_QUERY,'response':resp,'unreachable_states':unr})
            models=[m for m in models if _model_unreach(m)==resp]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=_select4(models,rec['queries'],pool,spec,cid,step)
                if w is None: break
                trans.append({'case_id':cid,'word':w}); used.append(w)
                tr=t['full_traces_up_to_6'][w]; models=[m for m in models if _sim4(m,w,True)==tr]
                if not models: break
        preds[cid]={'query_predictions':_pred4(models,rec['queries']),'compatible_models':len(models),'queries_used':used}
    _RUN4_CACHE[key]=(preds,trans,ints)
    return copy.deepcopy((preds,trans,ints))
def _eval4(pub,hid,preds,trans,ints,policy):
    spec=POLICIES[policy]; pool={''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)}
    by={}
    for x in trans: by.setdefault(x['case_id'],[]).append(x['word'])
    byi={}
    for x in ints: byi.setdefault(x['case_id'],[]).append(x)
    cases={}; uc=ac=ab=wc=wcase=inw=outw=cu=cc=ca=0; class_counts={}
    for rec in pub['cases']:
        cid=rec['case_id']; truth=hid['cases'][cid]; pr=preds[cid]; used=by.get(cid,[]); il=byi.get(cid,[])
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or used!=pr.get('queries_used',[]): raise ValueError('policy_violation')
        if spec.get('interventional'):
            if len(il)!=spec.get('intervention_budget',0) or any(x['query_type']!=INTERVENTION_QUERY for x in il): raise ValueError('intervention_violation')
        elif il: raise ValueError('unexpected_intervention')
        qp=pr['query_predictions']; u=c=a=w=0; failed=False; abst=[]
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
            else: ca+=1; a+=1; abst.append(q)
        wc+=w; inclass=truth['n_states']<=3
        if failed:
            wcase+=1; status='wrong'
            if inclass: inw+=w
            else: outw+=w
        elif a>0: ab+=1; status='abstention'
        elif c>0: ac+=1; status='compatible_set_ambiguity'
        else: uc+=1; status='unique_recovery'
        class_counts[truth['structural_class']]=class_counts.get(truth['structural_class'],0)+1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
          'compatible_models':pr['compatible_models'],'queries_used':used,'in_class':inclass,
          'structural_class':truth['structural_class'],'intervention_queries_used':len(il),'abstention_cells':abst}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(pub['cases']),'unique_recovery_cases':uc,'compatible_set_ambiguity_cases':ac,'abstention_cases':ab,
      'wrong_cases':wcase,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,'cell_unique':cu,'cell_compatible_set':cc,
      'cell_abstain':ca,'wrong_cells':wc,'total_queries_used':len(trans),'total_intervention_queries_used':len(ints),
      'structural_class_case_counts':class_counts,
      'compatible_model_counts':{cid:preds[cid]['compatible_models'] for cid in preds}}}
def _pair_certs4(hid):
    certs=[]; icerts=[]
    for n in (2,3,4,5):
        a=hid['cases'][f's4pair_{n}_{n+1}_a']; b=hid['cases'][f's4pair_{n}_{n+1}_b']
        same_reach=all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n))
        same_traces=(a['full_traces_up_to_6']==b['full_traces_up_to_6'])
        certs.append({'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':bool(same_reach),'same_full_traces_up_to_6':bool(same_traces),
          'unreachable_states_b':b['unreachable_states'],'terminal_scc_counts':[a['terminal_scc_count'],b['terminal_scc_count']],
          'structural_classes':[a['structural_class'],b['structural_class']],
          'no_bounded_query_resolves_class':bool(same_reach and same_traces and b['unreachable_states']==[n] and a['terminal_scc_count']!=b['terminal_scc_count'])})
        ta=len(a['delta']); tb=len(b['delta']); base_a=a['reachable_states']; base_b=b['reachable_states']
        def redir(m,to):
            if to>=len(m['delta']): return False
            d=[list(row) for row in m['delta']]; d[0][0]=to
            seen={0}; st=[0]
            while st:
                u=st.pop()
                for act in range(2):
                    v=d[u][act]
                    if v==to: return True
                    if v not in seen: seen.add(v); st.append(v)
            return False
        reset_a=(n<ta); reset_b=(n<tb); red_a=redir(a,n); red_b=redir(b,n)
        icerts.append({'pair':f'n{n}_vs_n{n+1}','is_2_vs_3_witness':bool(n==2),'target_state_index':n,
          'machine_a_n_states':ta,'machine_b_n_states':tb,'baseline_a_reachable':base_a,'baseline_b_reachable':base_b,
          'baseline_a_target_exists':bool(n<ta),'baseline_b_target_exists':bool(n<tb),
          'baseline_a_target_reached':bool(n in base_a),'baseline_b_target_reached':bool(n in base_b),
          'baseline_full_traces_equal_up_to_6':bool(same_traces),
          'reset_intervention':{'a_reaches_target':bool(reset_a),'b_reaches_target':bool(reset_b),
            'witness':{'machine':'b','operation':'reset_start','start_state':n} if reset_b else None},
          'redirect_edge_intervention':{'a_reaches_target':bool(red_a),'b_reaches_target':bool(red_b),
            'witness':{'machine':'b','operation':'redirect_edge','from_state':0,'action':0,'to_state':n,'word':'0','end_state':n} if red_b else None},
          'intervention_separates_machines':bool((not reset_a and reset_b) and (not red_a and red_b)),
          'baseline_does_not_separate':bool(same_traces and n not in base_b)})
    return certs,icerts
def _visual_metadata4():
    out={}
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    m=re.search(r'<metadata>(.*?)</metadata>',bs); ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    out['boundary_table']={'metadata':json.loads(m.group(1)) if m else None,'max_bar_width':max(ws) if ws else None,
      'sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),'has_all_six_properties':all(k in bs for k in PROPS)}
    files={}
    for name in ['monotonicity_failures.svg','restriction_status.svg','adaptive4_classes_interventions.svg']:
        fp=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),
          'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage4_svgs']=files; out['stage4_svg_count']=len(files)
    return out
def _check_manifest4(base,man):
    errs=[]
    exp_files={}
    for pol in POLICIES:
        exp_files[pol]={k:f'adaptive4_{pol}_{k}.json' for k in ['predictions','transcript','intervention_transcript','eval','budgets','abstention_sets']}
    if man.get('files')!=exp_files: errs.append('manifest_files')
    for pol,names in exp_files.items():
        for kind,fn in names.items():
            if not (base/fn).exists(): errs.append('missing_raw:'+fn)
    evh=man.get('evaluations_sha256',{})
    if set(evh)!=set(POLICIES): errs.append('manifest_eval_keys')
    else:
        for pol,h in evh.items():
            fn=exp_files[pol]['eval']
            if not (base/fn).exists() or hashlib.sha256((base/fn).read_bytes()).hexdigest()!=h: errs.append('manifest_eval_hash:'+pol)
    raw_expected={'adaptive4_main_public.json','adaptive4_main_hidden.json','adaptive4_adv_public.json','adaptive4_adv_hidden.json','adaptive4_combined_public.json','adaptive4_combined_hidden.json'}|{fn for names in exp_files.values() for fn in names.values()}
    rawh=man.get('raw_file_sha256')
    if not isinstance(rawh,dict) or set(rawh)!=raw_expected: errs.append('manifest_raw_keys')
    else:
        for fn,h in rawh.items():
            if not (base/fn).exists() or hashlib.sha256((base/fn).read_bytes()).hexdigest()!=h: errs.append('manifest_raw_hash:'+fn)
    if man.get('main_cases')!=18 or man.get('adversarial_cases')!=18 or man.get('combined_cases')!=36: errs.append('manifest_counts')
    if not isinstance(man.get('protocol'),str) or 'length3/4/5' not in man['protocol'] or 'length6' not in man['protocol']: errs.append('manifest_protocol')
    aud=man.get('observer_static_audits',{}).get('adaptive4_observer.py',{})
    if aud.get('no_secret_access') is not True or aud.get('no_local_imports') is not True: errs.append('observer_audit')
    return errs
def _expected_summary4(rm,ad,evals,certs,icerts):
    pol={p:evals[p]['summary'] for p in POLICIES}; bs=rm['bridge']
    from collections import Counter
    def sc(block):
        c={'necessary':0,'sufficient':0,'open':0}
        for r in block['restrictions'].values():
            for p,d in r['properties'].items(): c[d['status']]=c.get(d['status'],0)+1
        return c
    return {
      'stage2_world_total':bs['stage2_world_total'],'stage2_class_count':bs['stage2_class_count'],
      'bridge_formula_ok':bs['formula_ok'],'bridge_coverage_ok':bs['coverage_ok'],
      'base_point_count':len(rm['point_tables']['base']),'bandwidth_point_count':len(rm['point_tables']['bandwidth']),
      'stochastic_point_count':len(rm['point_tables']['stochastic']),'async_point_count':len(rm['point_tables']['async']),
      'base_restriction_count':len(rm['base']['restrictions']),'bandwidth_restriction_count':len(rm['bandwidth']['restrictions']),
      'stochastic_restriction_count':len(rm['stochastic']['restrictions']),'async_restriction_count':len(rm['async']['restrictions']),
      'base_failure_pair_counts':{p:len(rm['base']['base_failure_sets'][p]) for p in PROPS},
      'bandwidth_failure_pair_counts':{p:len(rm['bandwidth']['base_failure_sets'][p]) for p in PROPS},
      'stochastic_failure_pair_counts':{p:len(rm['stochastic']['base_failure_sets'][p]) for p in PROPS},
      'async_failure_pair_counts':{p:len(rm['async']['base_failure_sets'][p]) for p in PROPS},
      'base_restriction_status_counts':sc(rm['base']),
      'bandwidth_restriction_status_counts':sc(rm['bandwidth']),
      'stochastic_restriction_status_counts':sc(rm['stochastic']),
      'async_restriction_status_counts':sc(rm['async']),
      'adaptive_case_count':pol['passive']['total_cases'],
      'adaptive_structural_class_counts':pol['passive']['structural_class_case_counts'],
      'adaptive_structural_class_count':len(pol['passive']['structural_class_case_counts']),
      'adaptive_n7_n8_case_ids':sorted([cid for cid,c in ad['cases'].items() if c['n_states'] in (7,8)]),
      'randomized_policy_count':len([p for p,s in POLICIES.items() if s.get('randomized')]),
      'interventional_policy_count':len([p for p,s in POLICIES.items() if s.get('interventional')]),
      'adaptive_zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in POLICIES),
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in POLICIES},
      'nonidentifiability_pairs_certified':sum(1 for c in certs if c['no_bounded_query_resolves_class']),
      'intervention_certificates_separating':sum(1 for c in icerts if c['intervention_separates_machines']),
      'intervention_2v3_witness':bool(any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in icerts))
    }
def verify_package(pkg):
    errs=[]; norm=lambda o: json.loads(json.dumps(o,sort_keys=True))
    if pkg.get('ok') is not True or pkg.get('stage')!=4 or pkg.get('baseline')!='f6f20da5': errs.append('header')
    if not isinstance(pkg.get('scope'),str) or '18,688' not in pkg.get('scope',''): errs.append('scope')
    rm=norm(recompute_monotonicity())
    if norm(pkg.get('monotonicity'))!=rm: errs.append('monotonicity_mismatch')
    if norm(pkg.get('bridge'))!=norm(rm['bridge']): errs.append('bridge_mismatch')
    if rm['bridge']['stage2_world_total']!=18688 or rm['bridge']['stage2_class_count']!=12 or not rm['bridge']['formula_ok'] or not rm['bridge']['coverage_ok']: errs.append('bridge_facts')
    try:
        vm=norm(_visual_metadata4()); pvm=pkg.get('visual_metadata',{})
        if vm!=norm(pvm): errs.append('visual_metadata')
        bt=vm['boundary_table']
        if not bt['metadata'] or bt['metadata'].get('denominator')!=18688 or bt['metadata'].get('corrected') is not True or bt['max_bar_width'] is None or bt['max_bar_width']>560 or not bt['has_all_six_properties']: errs.append('boundary_table_metadata')
        if vm['stage4_svg_count']<3 or any(not f.get('bytes',0) or not f.get('metadata') for f in vm['stage4_svgs'].values()): errs.append('stage4_visualizations')
    except Exception as e: errs.append('visual_read:'+str(e))
    base=DATA_DIR
    try:
        pub=json.loads((base/'adaptive4_combined_public.json').read_text()); raw_hid=json.loads((base/'adaptive4_combined_hidden.json').read_text())
        main_pub=json.loads((base/'adaptive4_main_public.json').read_text()); adv_pub=json.loads((base/'adaptive4_adv_public.json').read_text())
        main_raw=json.loads((base/'adaptive4_main_hidden.json').read_text()); adv_raw=json.loads((base/'adaptive4_adv_hidden.json').read_text())
        ad_file=json.loads((base/'adaptive4_summary.json').read_text())
    except Exception as e: return False,{'errors':errs+['load:'+str(e)]}
    clean_hid,herr=_recompute_hidden4(raw_hid); main_clean,mherr=_recompute_hidden4(main_raw); adv_clean,aherr=_recompute_hidden4(adv_raw)
    errs+=herr+mherr+aherr
    if clean_hid is not None and main_clean is not None and adv_clean is not None:
        errs+=_validate_public4(pub,clean_hid,main_pub,adv_pub,main_clean,adv_clean)
    man=ad_file.get('manifest',{}); errs+=_check_manifest4(base,man)
    if norm(pkg.get('adaptive_lab',{}).get('manifest'))!=norm(man): errs.append('pkg_manifest')
    evals={}; evfiles={}; trans_files={}; int_files={}; preds_files={}; budget_files={}; abst_files={}
    if clean_hid is not None:
        for pol,spec in POLICIES.items():
            try:
                preds=json.loads((base/f'adaptive4_{pol}_predictions.json').read_text())['predictions']
                trans=json.loads((base/f'adaptive4_{pol}_transcript.json').read_text())['transcript']
                ints=json.loads((base/f'adaptive4_{pol}_intervention_transcript.json').read_text())['transcript']
                budgets=json.loads((base/f'adaptive4_{pol}_budgets.json').read_text())
                evfile=json.loads((base/f'adaptive4_{pol}_eval.json').read_text())
                abst=json.loads((base/f'adaptive4_{pol}_abstention_sets.json').read_text())
            except Exception as e: errs.append('policy_file:'+pol); continue
            epreds,etrans,eints=_expected_run4(pub,clean_hid,pol)
            if norm(preds)!=norm(epreds): errs.append('predictions:'+pol)
            if norm(trans)!=norm(etrans): errs.append('transcript:'+pol)
            if norm(ints)!=norm(eints): errs.append('intervention_transcript:'+pol)
            try: comp=_eval4(pub,clean_hid,preds,trans,ints,pol)
            except Exception as e: errs.append('eval_recalc:'+pol+':'+str(e)); continue
            evals[pol]=comp
            if norm(evfile)!=norm(comp): errs.append('eval_file:'+pol)
            if norm(pkg.get('adaptive_lab',{}).get('summary',{}).get('policies',{}).get(pol))!=norm(comp['summary']): errs.append('pkg_policy_eval:'+pol)
            if norm(budgets.get('config'))!=norm(spec): errs.append('budget_cfg:'+pol)
            bi={cid:sum(1 for t in trans if t['case_id']==cid) for cid in clean_hid['cases']}
            bint={cid:sum(1 for t in ints if t['case_id']==cid) for cid in clean_hid['cases']}
            if budgets.get('budgets')!=bi or budgets.get('intervention_budgets')!=bint: errs.append('budgets:'+pol)
            expabst={'abstention_cases':[cid for rec in pub['cases'] for cid in [rec['case_id']] if comp['cases'][cid]['status']=='abstention'],
                     'abstention_cells':[{'case_id':rec['case_id'],'query':q} for rec in pub['cases'] for q in comp['cases'][rec['case_id']]['abstention_cells']]}
            if norm(abst)!=norm(expabst): errs.append('abstention_sets:'+pol)
    certs,icerts=_pair_certs4(clean_hid) if clean_hid is not None else ([],[])
    if clean_hid is not None:
        if not all(c['no_bounded_query_resolves_class'] for c in certs): errs.append('pairs')
        if not all(c['intervention_separates_machines'] for c in icerts): errs.append('intervention_certs')
        if not any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in icerts): errs.append('intervention_2v3')
        if norm(ad_file.get('nonidentifiability_pairs'))!=norm(certs): errs.append('ad_pairs_file')
        if norm(ad_file.get('intervention_certificates'))!=norm(icerts): errs.append('ad_int_file')
        if norm(pkg.get('adaptive_lab',{}).get('nonidentifiability_pairs'))!=norm(certs): errs.append('pkg_pairs')
        if norm(pkg.get('adaptive_lab',{}).get('intervention_certificates'))!=norm(icerts): errs.append('pkg_int')
        if norm(pkg.get('adaptive_lab'))!=norm(ad_file): errs.append('pkg_ad_full')
    if len(evals)==len(POLICIES):
        exp_sum=_expected_summary4(rm,clean_hid,evals,certs,icerts)
        if norm(pkg.get('summary'))!=norm(exp_sum): errs.append('summary_mismatch')
        # structural classes and n7/8
        if len(exp_sum['adaptive_structural_class_counts'])<3: errs.append('few_structural_classes')
        if not exp_sum['adaptive_n7_n8_case_ids']: errs.append('no_n7_n8')
        if exp_sum['randomized_policy_count']<1 or exp_sum['interventional_policy_count']<1: errs.append('missing_policy_type')
        if exp_sum['adaptive_zero_in_class_wrong_all'] is not True: errs.append('in_class_wrong')
        if exp_sum['nonidentifiability_pairs_certified']!=4 or exp_sum['intervention_certificates_separating']!=4 or exp_sum['intervention_2v3_witness'] is not True: errs.append('cert_summary')
        exp_ad_sum={'policies':{p:evals[p]['summary'] for p in POLICIES},'nonidentifiability_pairs':certs,'intervention_certificates':icerts,
          'case_structural_class_counts':evals['passive']['summary']['structural_class_case_counts'],
          'randomized_policies':[p for p,s in POLICIES.items() if s.get('randomized')],
          'interventional_policies':[p for p,s in POLICIES.items() if s.get('interventional')],
          'zero_in_class_wrong_all':exp_sum['adaptive_zero_in_class_wrong_all'],
          'n7_n8_case_ids':exp_sum['adaptive_n7_n8_case_ids']}
        if norm(ad_file.get('summary'))!=norm(exp_ad_sum): errs.append('ad_summary_mismatch')
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('baseline',lambda p:p.__setitem__('baseline','x')); add('scope',lambda p:p.__setitem__('scope','nonsense'))
    add('bridge_total',lambda p:p['bridge'].__setitem__('stage2_world_total',0)); add('bridge_count',lambda p:p['bridge'].__setitem__('stage2_class_count',0))
    add('bridge_formula',lambda p:p['bridge'].__setitem__('formula_ok',False)); add('bridge_coverage',lambda p:p['bridge'].__setitem__('coverage_ok',False))
    add('bridge_classes',lambda p:p['bridge']['classes'].pop()); add('bridge_bounds',lambda p:p['bridge']['concrete_witness_state_bounds'][0].__setitem__('states',99))
    add('mono_base_count',lambda p:p['monotonicity']['point_tables']['base']['ring_k2_d1'].__setitem__('count',0))
    add('mono_bw_count',lambda p:p['monotonicity']['point_tables']['bandwidth']['sep_shared_k2'].__setitem__('count',0))
    add('mono_st_count',lambda p:p['monotonicity']['point_tables']['stochastic']['stoch_ring_k2_det'].__setitem__('count',0))
    add('mono_async_count',lambda p:p['monotonicity']['point_tables']['async']['async_ring_k2'].__setitem__('count',0))
    add('mono_base_fail',lambda p:p['monotonicity']['base']['base_failure_sets']['repairable'].pop())
    add('mono_bw_fail',lambda p:p['monotonicity']['bandwidth']['base_failure_sets']['distinction_closed'].pop())
    add('mono_st_fail',lambda p:p['monotonicity']['stochastic']['base_failure_sets']['generative'].pop())
    add('mono_async_fail',lambda p:p['monotonicity']['async']['base_failure_sets']['periodic_viable'].pop())
    add('mono_rest_status',lambda p:p['monotonicity']['base']['restrictions']['ring_only']['properties']['repairable'].__setitem__('status','sufficient'))
    add('mono_rest_restores',lambda p:p['monotonicity']['base']['restrictions']['depth_le_1']['properties']['static_viable'].__setitem__('restores_monotone_sufficiency',True))
    add('mono_rest_failcount',lambda p:p['monotonicity']['base']['restrictions']['chain_only']['properties']['periodic_viable'].__setitem__('failure_count',0))
    add('mono_rest_witness',lambda p:p['monotonicity']['base']['restrictions']['centralized_only']['properties']['distinction_closed'].__setitem__('minimal_satisfying_witness',None))
    add('mono_rest_drop',lambda p:p['monotonicity']['base']['restrictions']['centralized_only']['properties']['distinction_closed'].__setitem__('minimal_restoration',False))
    add('mono_bw_status',lambda p:p['monotonicity']['bandwidth']['restrictions']['comm_only']['properties']['generative'].__setitem__('status','sufficient'))
    add('mono_st_status',lambda p:p['monotonicity']['stochastic']['restrictions']['deterministic_only']['properties']['repairable'].__setitem__('status','sufficient'))
    add('mono_async_status',lambda p:p['monotonicity']['async']['restrictions']['async_ring_only']['properties']['periodic_viable'].__setitem__('status','sufficient'))
    add('summary_fail',lambda p:p['summary']['base_failure_pair_counts'].__setitem__('repairable',0))
    add('summary_metrics',lambda p:p['summary']['adaptive_policy_metrics']['passive'].__setitem__('unique_recovery_cases',0))
    add('summary_class_count',lambda p:p['summary'].__setitem__('adaptive_structural_class_count',1))
    add('summary_classes',lambda p:p['summary']['adaptive_structural_class_counts'].__setitem__('unique-terminal-scc',0))
    add('summary_zero',lambda p:p['summary'].__setitem__('adaptive_zero_in_class_wrong_all',False))
    add('summary_rand',lambda p:p['summary'].__setitem__('randomized_policy_count',0))
    add('summary_inter',lambda p:p['summary'].__setitem__('interventional_policy_count',0))
    add('summary_pairs',lambda p:p['summary'].__setitem__('nonidentifiability_pairs_certified',0))
    add('summary_intcert',lambda p:p['summary'].__setitem__('intervention_certificates_separating',0))
    add('summary_2v3',lambda p:p['summary'].__setitem__('intervention_2v3_witness',False))
    add('ad_policy_unique',lambda p:p['adaptive_lab']['summary']['policies']['deterministic_budget4'].__setitem__('unique_recovery_cases',0))
    add('ad_policy_outwrong',lambda p:p['adaptive_lab']['summary']['policies']['randomized_top2_budget5'].__setitem__('out_of_class_wrong_cells',0))
    add('ad_policy_queries',lambda p:p['adaptive_lab']['summary']['policies']['passive'].__setitem__('total_queries_used',1))
    add('ad_policy_int',lambda p:p['adaptive_lab']['summary']['policies']['interventional_budget1'].__setitem__('total_intervention_queries_used',0))
    add('ad_zero_flag',lambda p:p['adaptive_lab']['summary'].__setitem__('zero_in_class_wrong_all',False))
    add('ad_rand_list',lambda p:p['adaptive_lab']['summary'].__setitem__('randomized_policies',[]))
    add('ad_int_list',lambda p:p['adaptive_lab']['summary'].__setitem__('interventional_policies',[]))
    add('ad_n78',lambda p:p['adaptive_lab']['summary'].__setitem__('n7_n8_case_ids',[]))
    add('ad_class_counts',lambda p:p['adaptive_lab']['summary']['case_structural_class_counts'].__setitem__('unique-terminal-scc',0))
    add('ad_pair_cert',lambda p:p['adaptive_lab']['nonidentifiability_pairs'][0].__setitem__('no_bounded_query_resolves_class',False))
    add('ad_pair_tscc',lambda p:p['adaptive_lab']['nonidentifiability_pairs'][0]['terminal_scc_counts'].__setitem__(1,9))
    add('ad_int_cert',lambda p:p['adaptive_lab']['intervention_certificates'][0].__setitem__('intervention_separates_machines',False))
    add('ad_int_reset',lambda p:p['adaptive_lab']['intervention_certificates'][0]['reset_intervention'].__setitem__('b_reaches_target',False))
    add('ad_int_redirect',lambda p:p['adaptive_lab']['intervention_certificates'][0]['redirect_edge_intervention'].__setitem__('b_reaches_target',False))
    add('ad_manifest_cases',lambda p:p['adaptive_lab']['manifest'].__setitem__('combined_cases',0))
    add('ad_manifest_protocol',lambda p:p['adaptive_lab']['manifest'].__setitem__('protocol','x'))
    add('ad_manifest_files',lambda p:p['adaptive_lab']['manifest']['files']['passive'].__setitem__('eval','x.json'))
    add('ad_manifest_evalhash',lambda p:p['adaptive_lab']['manifest']['evaluations_sha256'].__setitem__('passive','0'*64))
    add('ad_manifest_rawhash',lambda p:p['adaptive_lab']['manifest']['raw_file_sha256'].__setitem__('adaptive4_combined_hidden.json','0'*64))
    add('ad_observer_audit',lambda p:p['adaptive_lab']['manifest']['observer_static_audits']['adaptive4_observer.py'].__setitem__('no_secret_access',False))
    add('visual_boundary_den',lambda p:p['visual_metadata']['boundary_table']['metadata'].__setitem__('denominator',5606))
    add('visual_boundary_w',lambda p:p['visual_metadata']['boundary_table'].__setitem__('max_bar_width',999))
    add('visual_stage4_svg',lambda p:p['visual_metadata']['stage4_svgs']['monotonicity_failures.svg'].__setitem__('bytes',0))
    names=[t['mutation'] for t in tests]
    return {'count':len(tests),'unique_count':len(set(names)),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
