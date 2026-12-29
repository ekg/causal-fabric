"""Resource-indexed exact worlds for Sustained Organization Stage 2 (with causal depth)."""
from __future__ import annotations
from itertools import product, permutations

RULES = [
    lambda s,p: False, lambda s,p: True, lambda s,p: s, lambda s,p: not s,
    lambda s,p: p, lambda s,p: s ^ p, lambda s,p: s and p, lambda s,p: s or p,
]
RULE_NAMES=['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity']

def neighbours(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k} - {i})
    return [j for j in range(k) if j!=i]

def topology_auto(k,topo):
    base=[neighbours(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out

def _micro_map(k,topo,rules):
    N=1<<k; F=[0]*N; nbs=[neighbours(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            sb=(s>>i)&1; par=0
            for j in nbs[i]: par ^= (s>>j)&1
            if RULES[rules[i]](bool(sb),bool(par)): ns |= 1<<i
        F[s]=ns
    return F

def build_map(k,topo,rules,depth=1):
    F=_micro_map(k,topo,rules)
    for _ in range(1,depth):
        F=[F[F[s]] for s in range(len(F))]
    return F

def _V(k): return set(range(1,(1<<k)-1))
def cycles(F):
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
def reach_V(F,V,start):
    if start in V: return 0
    x=start
    for k in range(1,len(F)+1):
        x=F[x]
        if x in V: return k
    return None
def role_automorphisms(F,k,topo):
    N=1<<k; autos=[]
    for p in topology_auto(k,topo):
        ok=True
        for s in range(N):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps |= 1<<p[i]
            fs=F[s]; fps=0
            for i in range(k):
                if (fs>>i)&1: fps |= 1<<p[i]
            if F[ps]!=fps: ok=False; break
        if ok: autos.append(p)
    return autos
def role_orbits(k,autos):
    parent=list(range(k))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for p in autos:
        for i in range(k):
            a,b=find(i),find(p[i])
            if a!=b: parent[b]=a
    return len({find(i) for i in range(k)})
def classify_map(F,k,topo):
    V=_V(k); fixed=[s for s in range(len(F)) if F[s]==s]; cy=cycles(F)
    closed=all(F[s] in V for s in V)
    static=bool([s for s in fixed if s in V])
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cy)
    repair=all(reach_V(F,V,s^(1<<i)) is not None for s in V for i in range(k))
    generative=False; gw=None
    for seed in V:
        seen=set(); x=F[seed]
        for step in range(1,len(F)+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(reach_V(F,V,x^(1<<i)) is not None for i in range(k)):
                generative=True; gw={'seed':seed,'new':x,'steps':step}; break
            x=F[x]
        if generative: break
    autos=role_automorphisms(F,k,topo); repl=len(autos)>1
    return {'k':k,'topology':topo,'F':F,'N':1<<k,'viable':sorted(V),
      'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,
      'generative':generative,'generative_witness':gw,'role_replaceability':repl,
      'automorphism_count':len(autos),'role_orbits':role_orbits(k,autos),'fixed_points':fixed,'cycles':[list(c) for c in cy]}

def classify(k,topo,rules,depth=1):
    F=build_map(k,topo,rules,depth); r=classify_map(F,k,topo); r.update({'rules':list(rules),'causal_depth':depth})
    return r
def resource_tuple(k,topo,depth=1):
    return {'components':k,'memory_bits':k,'communication_degree':len(neighbours(k,topo,0)),
            'causal_depth':depth,'shared_organization':1 if topo=='complete' else 0}
def canonical_orbit(F,k,topo,autos):
    N=1<<k; best=None
    for p in autos:
        G=[0]*N
        for s in range(N):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps |= 1<<p[i]
            fs=F[s]; fps=0
            for i in range(k):
                if (fs>>i)&1: fps |= 1<<p[i]
            G[ps]=fps
        t=tuple(G)
        if best is None or t<best: best=t
    return best
def enumerate_family():
    worlds=[]; orbits={}
    props=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
    for k in (2,3,4):
        for topo in ('ring','complete'):
            autos=topology_auto(k,topo)
            for depth in (1,2):
                for rules in product(range(len(RULES)),repeat=k):
                    w=classify(k,topo,rules,depth)
                    key=(k,topo,depth,canonical_orbit(w['F'],k,topo,autos))
                    w['orbit']=key; orbits.setdefault(key,[]).append((k,topo,depth,rules))
                    worlds.append(w)
    inv=True
    for key,members in orbits.items():
        vals={tuple(classify(k,topo,rules,depth)[p] for p in props) for k,topo,depth,rules in members}
        if len(vals)>1: inv=False
    return worlds,orbits,inv

def boundary_table(worlds,orbits):
    props=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
    classes={}
    for w in worlds:
        cid=f"{w['topology']}_k{w['k']}_d{w['causal_depth']}"; r=resource_tuple(w['k'],w['topology'],w['causal_depth'])
        d=classes.setdefault(cid,{'class_id':cid,'resource':r,'count':0,'props':{p:0 for p in props},'witness':{}})
        d['count']+=1
        for p in props:
            if w[p]:
                d['props'][p]+=1
                if p not in d['witness']: d['witness'][p]={'rules':w['rules'],'F':w['F']}
    table={}
    for p in props:
        satisfying=[w for w in worlds if w[p]]
        thresholds={}
        for dim in ('components','memory_bits','communication_degree','causal_depth','shared_organization'):
            vals=[resource_tuple(w['k'],w['topology'],w['causal_depth'])[dim] for w in satisfying]
            minv=min(vals) if vals else None
            thr={'min_value':minv,
                 'classes_at_min':sorted({f"{w['topology']}_k{w['k']}_d{w['causal_depth']}" for w in satisfying if resource_tuple(w['k'],w['topology'],w['causal_depth'])[dim]==minv}) if vals else [],
                 'witness':None};
            for w in satisfying:
                if resource_tuple(w['k'],w['topology'],w['causal_depth'])[dim]==minv:
                    thr['witness']={'class':f"{w['topology']}_k{w['k']}_d{w['causal_depth']}",'rules':w['rules'],'topology':w['topology'],'k':w['k'],'depth':w['causal_depth']}; break
            thresholds[dim]=thr
        low=next((w for w in worlds if w[p] and w['k']==2),None)
        high_fail=next((w for w in worlds if (not w[p]) and w['k']==4 and w['topology']=='complete'),None)
        high_ok=next((w for w in worlds if w[p] and w['k']==4 and w['topology']=='complete'),None)
        table[p]={'count':len(satisfying),'classes':sorted({f"{w['topology']}_k{w['k']}_d{w['causal_depth']}" for w in satisfying}),
                  'thresholds':thresholds,
                  'classification':{
                    'necessary_lower_bound':min((resource_tuple(w['k'],w['topology'],w['causal_depth'])[d] for w in satisfying for d in ('components','memory_bits','communication_degree','causal_depth','shared_organization')), default=None),
                    'resource_sufficient': bool(high_fail is None),
                    'implementation_contingent': bool(low is not None and high_fail is not None),
                    'low_resource_satisfying':({'class':f"{low['topology']}_k{low['k']}_d{low['causal_depth']}",'rules':low['rules'],'k':low['k'],'topology':low['topology'],'depth':low['causal_depth']} if low else None),
                    'high_resource_failing':({'class':f"{high_fail['topology']}_k{high_fail['k']}_d{high_fail['causal_depth']}",'rules':high_fail['rules'],'k':high_fail['k'],'topology':high_fail['topology'],'depth':high_fail['causal_depth']} if high_fail else None),
                    'high_resource_satisfying':({'class':f"{high_ok['topology']}_k{high_ok['k']}_d{high_ok['causal_depth']}",'rules':high_ok['rules'],'k':high_ok['k'],'topology':high_ok['topology'],'depth':high_ok['causal_depth']} if high_ok else None)},
                  'necessity_failure_witness':(low['rules'] if low else None)}
    return {'classes':classes,'boundary_table':table}

def controls():
    out={}
    for name,F,k,topo in [
      ('non_generative_identity',[0,1,2,3],2,'complete'),
      ('static_nonrepairable',[0,1,3,3],2,'complete'),
      ('noise_full_cycle',[1,2,3,0],2,'complete')]:
        c=classify_map(F,k,topo); c['F']=F; c['resource']=resource_tuple(k,topo,1); c['name']=name; out[name]=c
    F=[1,1,1,1]; c=classify_map(F,2,'complete')
    out['centralized_control']={'components':1,'memory_bits':2,'communication_degree':0,'causal_depth':1,'shared_organization':1,
       'F':F,'viable':sorted(_V(2)),'all_damaged_states_to_V':all(F[s] in _V(2) for s in range(4)),
       'properties':{p:c[p] for p in ['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']},
       'note':'single-site global repair control; resource tuple overrides k=1 but F is 2-bit map'}
    return out
