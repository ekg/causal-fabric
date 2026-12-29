"""Stage-4 monotonicity-restoration atlas over bounded deterministic, bandwidth, stochastic and async semantics."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import family as fam2
from experiments.sustained_organization.stage1.stage2.stage3 import atlas as atlas3
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
DIMS=['components','memory_bits','communication_degree','causal_depth','shared_organization']
DIMS_BW=DIMS+['communication_bandwidth_bits','shared_memory_bandwidth_bits']
DIMS_ST=DIMS+['stochastic_noise_level']

def _cycles(F):
    N=len(F); seen=set(); cy=[]
    for s in range(N):
        if s in seen: continue
        path=[]; pos={}; x=s
        while x not in pos and x not in seen:
            pos[x]=len(path); path.append(x); x=F[x]
        if x in pos:
            c=path[pos[x]:]; mn=min(range(len(c)),key=lambda i:c[i:]+c[:i]); cy.append(c[mn:]+c[:mn])
        seen.update(path)
    return cy

def _reach(F,V,start):
    if start in V: return True
    x=start
    for _ in range(len(F)+1):
        x=F[x]
        if x in V: return True
    return False

def _V(k): return set(range(1,(1<<k)-1))

def _props_map(F,k,autos):
    V=_V(k); fixed=[s for s in range(len(F)) if F[s]==s]; cy=_cycles(F)
    closed=all(F[s] in V for s in V)
    static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cy)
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

def _neighbours(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    if topo=='chain':
        if k==2: return [1-i]
        out=[]
        if i>0: out.append(i-1)
        if i+1<k: out.append(i+1)
        return out
    return [j for j in range(k) if j!=i]

def _auto(k,topo):
    base=[_neighbours(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out

def _micro(k,topo,rules):
    N=1<<k; F=[0]*N; nbs=[_neighbours(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            sb=(s>>i)&1; par=0
            for j in nbs[i]: par ^= (s>>j)&1
            if fam2.RULES[rules[i]](bool(sb),bool(par)): ns|=1<<i
        F[s]=ns
    return F

def _build_map(k,topo,rules,depth=1):
    F=_micro(k,topo,rules)
    for _ in range(1,depth): F=[F[F[s]] for s in range(len(F))]
    return F

def _map_autos(F,k,topo):
    out=[]
    for p in _auto(k,topo):
        ok=True
        for s in range(len(F)):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            fps=0
            for i in range(k):
                if (F[s]>>i)&1: fps|=1<<p[i]
            if F[ps]!=fps: ok=False; break
        if ok: out.append(p)
    return out

def _point_classify(worlds,k,autos_fn,vid):
    """Aggregate a list of (world_id, props) into point summary."""
    return worlds

def build_base_points():
    worlds,orbits,inv=fam2.enumerate_family()
    points={}
    def add(cid,res,meta,props,wid,assign_id):
        d=points.setdefault(cid,{'class':cid,'resource':res,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
        d['count']+=1
        for p in PROPS:
            if props[p]:
                d['props'][p]+=1
                if p not in d['sat_w']: d['sat_w'][p]=wid
            elif p not in d['fail_w']: d['fail_w'][p]=wid
    for w in worlds:
        cid=f"{w['topology']}_k{w['k']}_d{w['causal_depth']}"
        r=fam2.resource_tuple(w['k'],w['topology'],w['causal_depth'])
        meta={'topology':w['topology'],'components':w['k'],'depth':w['causal_depth'],'class_type':'local'}
        wid={'class':cid,'rules':list(w['rules']),'k':w['k'],'topology':w['topology'],'depth':w['causal_depth']}
        add(cid,r,meta,w,wid,0)
    # chain topology k=2,3,4 depth 1,2
    for k in (2,3,4):
        autos=_auto(k,'chain')
        for depth in (1,2):
            cid=f'chain_k{k}_d{depth}'
            for rules in product(range(len(fam2.RULES)),repeat=k):
                F=_build_map(k,'chain',rules,depth)
                props,_=_props_map(F,k,_map_autos(F,k,'chain'))
                r={'components':k,'memory_bits':k,'communication_degree':max(len(_neighbours(k,'chain',i)) for i in range(k)),'causal_depth':depth,'shared_organization':0}
                meta={'topology':'chain','components':k,'depth':depth,'class_type':'local'}
                wid={'class':cid,'rules':list(rules),'k':k,'topology':'chain','depth':depth}
                add(cid,r,meta,props,wid,0)
    # centralized bounded classes from Stage3
    for ex in atlas3.extra_classes():
        r=ex['resource']; meta={'topology':'centralized','components':r['components'],'depth':r['causal_depth'],'class_type':'centralized'}
        wid={'class':ex['class'],'F':ex['F'],'rules':None,'topology':'centralized','k':r['components'],'depth':r['causal_depth']}
        d=points.setdefault(ex['class'],{'class':ex['class'],'resource':r,'meta':meta,'count':1,'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},'sat_w':{p:wid for p in PROPS if ex['props'][p]},'fail_w':{p:wid for p in PROPS if not ex['props'][p]}})
    return points

def _vec(r,dims=DIMS): return tuple(r[d] for d in dims)
def _le(a,b): return all(x<=y for x,y in zip(a,b))
def _failure_set(points,prop,dims=DIMS):
    ids=sorted(points)
    pairs=[]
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

def _restricted_points(points,clauses):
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

def analyze_restrictions(points,restrictions,dims=DIMS):
    base_fail={p:_failure_set(points,p,dims) for p in PROPS}
    res={}
    for R in restrictions:
        rid=R['id']; clauses=R['clauses']; rp=_restricted_points(points,clauses)
        entry={'id':rid,'clauses':clauses,'point_count':len(rp),'points':sorted(rp),'properties':{}}
        for p in PROPS:
            fails=_failure_set(rp,p,dims)
            restores=(len(fails)==0)
            # minimal restoration: dropping any single clause must fail to restore
            minimal=True; drop_results={}
            if restores:
                if len(clauses)==0:
                    minimal=True
                else:
                    for i in range(len(clauses)):
                        sub=_restricted_points(points,clauses[:i]+clauses[i+1:])
                        subf=_failure_set(sub,p,dims); drop_results[i]=len(subf)==0
                        if len(subf)==0: minimal=False
            # witnesses
            sat_pts=sorted([c for c,d in rp.items() if d['props'][p]>0],key=lambda c:_vec(rp[c]['resource'],dims))
            fail_pts=sorted([c for c,d in rp.items() if d['props'][p]<d['count']],key=lambda c:_vec(rp[c]['resource'],dims))
            sat_w=rp[sat_pts[0]]['sat_w'][p] if sat_pts else None
            fail_w=rp[fail_pts[0]]['fail_w'][p] if fail_pts else None
            if restores:
                status='necessary' if minimal else 'sufficient'
            else: status='open'
            entry['properties'][p]={'failure_pairs':fails,'failure_count':len(fails),
              'restores_monotone_sufficiency':restores,'minimal_restoration':bool(restores and minimal),
              'prevents_monotone_sufficiency':not restores,'status':status,
              'vacuous_restoration':bool(restores and not sat_pts),
              'drop_clause_restores':drop_results,
              'minimal_satisfying_witness':sat_w,'minimal_failing_witness':fail_w,
              'witness_pair':({'lower':fails[0]['lower'],'upper':fails[0]['upper'],'lower_witness':fails[0]['lower_witness'],'upper_witness':fails[0]['upper_witness']} if fails else None)}
        res[rid]=entry
    return {'failed_order':dims,'base_universe_point_count':len(points),'base_failure_sets':base_fail,'restrictions':res}

BASE_RESTRICTIONS=[
 {'id':'ring_only','clauses':[['topology','in',['ring']]]},
 {'id':'chain_only','clauses':[['topology','in',['chain']]]},
 {'id':'ring_or_chain','clauses':[['topology','in',['ring','chain']]]},
 {'id':'depth_le_1','clauses':[['causal_depth','le',1]]},
 {'id':'shared_org_le_0','clauses':[['shared_organization','le',0]]},
 {'id':'depth_le_1_and_shared_le_0','clauses':[['causal_depth','le',1],['shared_organization','le',0]]},
 {'id':'components_le_2','clauses':[['components','le',2]]},
 {'id':'ring_depth_le_1','clauses':[['topology','in',['ring']],['causal_depth','le',1]]},
 {'id':'chain_depth_le_1','clauses':[['topology','in',['chain']],['causal_depth','le',1]]},
 {'id':'ring_k2_only','clauses':[['topology','in',['ring']],['components','le',2]]},
 {'id':'centralized_only','clauses':[['class_type','in',['centralized']]]},
]

def build_bandwidth_points(stage2_points):
    points={}
    # comm-only classes from Stage2 ring/complete k=2,3 d=1,2, with separate bandwidth fields
    for cid,d in stage2_points.items():
        m=d['meta']
        if m['topology'] in ('ring','complete') and m['components'] in (2,3):
            r=dict(d['resource']); r['communication_bandwidth_bits']=r['communication_degree']; r['shared_memory_bandwidth_bits']=0
            points['comm_'+cid]={'class':'comm_'+cid,'resource':r,'meta':{'semantics':'comm_only','topology':m['topology'],'components':m['components'],'depth':m['depth'],'class_type':'local'},
              'count':d['count'],'props':dict(d['props']),'sat_w':d['sat_w'],'fail_w':d['fail_w']}
    # shared-memory-only classes using complete local-rule maps k=2,3,4 depth=1; zero comm degree/bandwidth, shared bandwidth=k
    for k in (2,3,4):
        for rules in product(range(len(fam2.RULES)),repeat=k):
            F=_build_map(k,'complete',rules,1); autos=_aux_autos(F,k,'complete')
            props,_=_props_map(F,k,autos)
            cid=f'sep_shared_k{k}'; r={'components':k,'memory_bits':k,'communication_degree':0,'causal_depth':1,'shared_organization':1,'communication_bandwidth_bits':0,'shared_memory_bandwidth_bits':k}
            meta={'semantics':'shared_only','topology':'shared','components':k,'depth':1,'class_type':'local'}
            wid={'class':cid,'rules':list(rules),'k':k,'topology':'complete','depth':1,'shared_only':True}
            d=points.setdefault(cid,{'class':cid,'resource':r,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
            d['count']+=1
            for p in PROPS:
                if props[p]:
                    d['props'][p]+=1
                    if p not in d['sat_w']: d['sat_w'][p]=wid
                elif p not in d['fail_w']: d['fail_w'][p]=wid
    # centralized bounded classes with explicit separate bandwidth fields
    for ex in atlas3.extra_classes():
        r=dict(ex['resource']); r['communication_bandwidth_bits']=0; r['shared_memory_bandwidth_bits']=r['memory_bits']
        cid='sep_'+ex['class']; wid={'class':cid,'F':ex['F'],'rules':None,'topology':'centralized','k':r['components'],'depth':1,'shared_only':True}
        points[cid]={'class':cid,'resource':r,'meta':{'semantics':'shared_only','topology':'centralized','components':r['components'],'depth':1,'class_type':'centralized'},'count':1,
          'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},'sat_w':{p:wid for p in PROPS if ex['props'][p]},'fail_w':{p:wid for p in PROPS if not ex['props'][p]}}
    return points
def _aux_autos(F,k,topo):
    return _map_autos(F,k,topo)

BW_RESTRICTIONS=[
 {'id':'comm_only','clauses':[['shared_memory_bandwidth_bits','le',0]]},
 {'id':'shared_only','clauses':[['communication_bandwidth_bits','le',0]]},
 {'id':'comm_bw_le_1','clauses':[['communication_bandwidth_bits','le',1]]},
 {'id':'shared_bw_le_2','clauses':[['shared_memory_bandwidth_bits','le',2]]},
 {'id':'components_le_2','clauses':[['components','le',2]]},
 {'id':'comm_only_components_le_2','clauses':[['shared_memory_bandwidth_bits','le',0],['components','le',2]]},
 {'id':'shared_only_components_le_2','clauses':[['communication_bandwidth_bits','le',0],['components','le',2]]},
]

def _stoch_props(rules,mix):
    F=_micro(2,'ring',rules); N=4; P=[[Fraction(0) for _ in range(N)] for _ in range(N)]
    for s in range(N):
        if mix=='det': P[s][F[s]]+=1
        else: P[s][F[s]]+=Fraction(1,2); P[s][s]+=Fraction(1,2)
    V={1,2}
    closed=all(all(P[s][t]==0 for t in range(N) if t not in V) for s in V)
    static=any(P[s][s]==1 for s in V)
    # support graph SCC/closed classes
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
    periodic=False
    for C in comps:
        if len(C)>=2 and C<=V and all(v in C for u in C for v in adj[u]): periodic=True
    def can_repair(s):
        if s in V: return True
        seen={s}; stack=[s]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if v in V: return True
                if v not in seen: seen.add(v); stack.append(v)
        return False
    repair=all(can_repair(s^(1<<i)) for s in V for i in range(2))
    gen=False
    for seed in V:
        seen={seed}; stack=[(seed,0)]
        while stack:
            u,dist=stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    if v in V and v!=seed and P[v][v]==1 and all(can_repair(v^(1<<i)) for i in range(2)):
                        gen=True; break
                    stack.append((v,dist+1))
            if gen: break
        if gen: break
    swap=lambda s: ((s&1)<<1)|((s>>1)&1)
    repl=all(P[swap(s)][swap(t)]==P[s][t] for s in range(N) for t in range(N))
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':repl}

def build_stochastic_points():
    points={}
    for mix,noise,cid in [('det',0,'stoch_ring_k2_det'),('lazy_half',1,'stoch_ring_k2_lazy_half')]:
        for rules in product(range(len(fam2.RULES)),repeat=2):
            props=_stoch_props(rules,mix)
            r={'components':2,'memory_bits':2,'communication_degree':1,'causal_depth':1,'shared_organization':0,'stochastic_noise_level':noise}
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
ST_RESTRICTIONS=[
 {'id':'deterministic_only','clauses':[['stochastic_noise_level','le',0]]},
 {'id':'lazy_only','clauses':[['stochastic_noise_level','le',1]]},
]

def _async_props(rules,k,topo):
    # local asynchronous one-site update relation; exact graph properties
    N=1<<k; V=_V(k); nbs=[_neighbours(k,topo,i) for i in range(k)]
    def next_state(s):
        out=set()
        for i in range(k):
            sb=(s>>i)&1; par=0
            for j in nbs[i]: par ^= (s>>j)&1
            nb=1 if fam2.RULES[rules[i]](bool(sb),bool(par)) else 0
            ns=(s & ~(1<<i)) | (nb<<i); out.add(ns)
        return out
    edges={s:next_state(s) for s in range(N)}
    adj=[list(edges[s]) for s in range(N)]
    closed=all(all(t in V for t in edges[s]) for s in V)
    static=any(all(t==s for t in edges[s]) for s in V)
    # cycle >=2 within induced subgraph on V: nontrivial SCC in V
    periodic=False
    Vlist=sorted(V)
    reachv={s:{s} for s in Vlist}
    for s in Vlist:
        stack=list(t for t in edges[s] if t in V)
        while stack:
            u=stack.pop()
            if u not in reachv[s]: reachv[s].add(u); stack += [t for t in edges[u] if t in V and t not in reachv[s]]
    for s in Vlist:
        C={u for u in Vlist if u in reachv[s] and s in reachv[u]}
        if len(C)>=2: periodic=True; break
    def reach_v(s):
        if s in V: return True
        seen={s}; stack=[s]
        while stack:
            u=stack.pop()
            for v in edges[u]:
                if v in V: return True
                if v not in seen: seen.add(v); stack.append(v)
        return False
    repair=all(reach_v(s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        seen={seed}; stack=[seed]
        while stack:
            u=stack.pop()
            for v in edges[u]:
                if v in seen: continue
                seen.add(v)
                if v in V and v!=seed and all(t==v for t in edges[v]) and all(reach_v(v^(1<<i)) for i in range(k)):
                    gen=True; break
                stack.append(v)
            if gen: break
        if gen: break
    # topology automorphism preserved async relation
    repl=False
    for p in _auto(k,topo):
        if p==tuple(range(k)): continue
        ok=True
        for s in range(N):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            mapped={0}
            mapped=set()
            for t in edges[s]:
                pt=0
                for i in range(k):
                    if (t>>i)&1: pt|=1<<p[i]
                mapped.add(pt)
            if mapped!=edges[ps]: ok=False; break
        if ok: repl=True; break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':repl}

def build_async_points():
    points={}
    for k in (2,3):
        for topo in ('ring','complete'):
            cid=f'async_{topo}_k{k}'; autos=_auto(k,topo)
            r={'components':k,'memory_bits':k,'communication_degree':len(_neighbours(k,topo,0)) if topo=='ring' or k==2 else len(_neighbours(k,topo,0)),'causal_depth':1,'shared_organization':1 if topo=='complete' else 0}
            # use uniform max degree for consistency with resources
            r['communication_degree']=max(len(_neighbours(k,topo,i)) for i in range(k))
            meta={'semantics':'async_clock_free','topology':topo,'components':k,'depth':1,'class_type':'async'}
            for rules in product(range(len(fam2.RULES)),repeat=k):
                props=_async_props(rules,k,topo)
                wid={'class':cid,'rules':list(rules),'k':k,'topology':topo,'depth':1}
                d=points.setdefault(cid,{'class':cid,'resource':r,'meta':meta,'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
                d['count']+=1
                for p in PROPS:
                    if props[p]:
                        d['props'][p]+=1
                        if p not in d['sat_w']: d['sat_w'][p]=wid
                    elif p not in d['fail_w']: d['fail_w'][p]=wid
    return points
ASYNC_RESTRICTIONS=[
 {'id':'async_ring_only','clauses':[['topology','in',['ring']]]},
 {'id':'async_complete_only','clauses':[['topology','in',['complete']]]},
 {'id':'async_components_le_2','clauses':[['components','le',2]]},
 {'id':'async_ring_k2_only','clauses':[['topology','in',['ring']],['components','le',2]]},
]

def build_bridge(stage2_points):
    # class coverage and exact counts from Stage2 18,688-world family (raw world enumeration)
    classes=[]
    for cid in sorted(stage2_points):
        d=stage2_points[cid]
        if d['meta']['class_type']=='local' and d['meta']['topology'] in ('ring','complete'):
            classes.append({'class':cid,'topology':d['meta']['topology'],'k':d['meta']['components'],'depth':d['meta']['depth'],
                            'world_count':d['count'],'resource':d['resource']})
    classes=sorted(classes,key=lambda x:(x['topology'],x['k'],x['depth']))
    total=sum(c['world_count'] for c in classes)
    formula_ok=all(c['world_count']==8**c['k'] for c in classes)
    return {'stage2_class_count':len(classes),'stage2_world_total':total,'classes':classes,
            'class_worlds_formula':{str(k):8**k for k in (2,3,4)},'formula_ok':formula_ok,
            'coverage_ok':((len(classes)==12) and all(any(c['topology']==t and c['k']==k and c['depth']==d for c in classes) for t in ('ring','complete') for k in (2,3,4) for d in (1,2))),
            'stage3_atlas_point_count':14,'stage3_atlas_worlds_plus_centralized':18690,
            'concrete_witness_state_bounds':[{'machine':'w1','states':2,'bound_bits':1,'states_le_2_pow':2<=2**1},{'machine':'w2','states':3,'bound_bits':2,'states_le_2_pow':3<=2**2}],
            'lean_bridge_theorems':['stage2_bridge_classes_length','stage2_bridge_world_total','stage2_bridge_formula','stage2_bridge_coverage','concrete_bridge_state_bounds']}

def build_monotonicity():
    stage2_points=build_base_points()
    # separate Stage2-only point view for bridge (exclude chain/central)
    s2_only={c:d for c,d in stage2_points.items() if d['meta']['class_type']=='local' and d['meta']['topology'] in ('ring','complete')}
    base=analyze_restrictions(stage2_points,BASE_RESTRICTIONS,DIMS)
    bw_points=build_bandwidth_points(stage2_points)
    bw=analyze_restrictions(bw_points,BW_RESTRICTIONS,DIMS_BW)
    st_points=build_stochastic_points(); st=analyze_restrictions(st_points,ST_RESTRICTIONS,DIMS_ST)
    async_points=build_async_points(); async_res=analyze_restrictions(async_points,ASYNC_RESTRICTIONS,DIMS)
    return {'base':base,'bandwidth':bw,'stochastic':st,'async':async_res,'bridge':build_bridge(s2_only),
            'point_tables':{'base':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in stage2_points.items()},
                            'bandwidth':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in bw_points.items()},
                            'stochastic':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in st_points.items()},
                            'async':{k:{'resource':v['resource'],'meta':v['meta'],'count':v['count'],'props':v['props']} for k,v in async_points.items()}},
            'raw_definitions':{'rule_count':8,'rule_names':list(fam2.RULE_NAMES),'base_dims':DIMS,'bandwidth_dims':DIMS_BW,'stochastic_dims':DIMS_ST,
                               'restrictions':{'base':BASE_RESTRICTIONS,'bandwidth':BW_RESTRICTIONS,'stochastic':ST_RESTRICTIONS,'async':ASYNC_RESTRICTIONS}}}
if __name__=='__main__':
    r=build_monotonicity()
    print(json.dumps({'bridge':r['bridge']['stage2_world_total'],'base_points':len(r['point_tables']['base']),'base_fail':{p:len(v) for p,v in r['base']['base_failure_sets'].items()},'bw_points':len(r['point_tables']['bandwidth']),'bw_fail':{p:len(v) for p,v in r['bandwidth']['base_failure_sets'].items()},'st_fail':{p:len(v) for p,v in r['stochastic']['base_failure_sets'].items()},'async_fail':{p:len(v) for p,v in r['async']['base_failure_sets'].items()}},indent=2))
