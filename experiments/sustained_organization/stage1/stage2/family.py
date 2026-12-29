"""Resource-indexed exact worlds for Sustained Organization Stage 2."""
from __future__ import annotations
from itertools import product, permutations
from collections import deque, Counter
from fractions import Fraction

# local rule library g(self, parity(neighbours)) -> Bool
RULES = [
    lambda s,p: False,
    lambda s,p: True,
    lambda s,p: s,
    lambda s,p: not s,
    lambda s,p: p,
    lambda s,p: s ^ p,
    lambda s,p: s and p,
    lambda s,p: s or p,
]
RULE_NAMES=['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity']

def neighbours(k,topo,i):
    if topo=='ring':
        if k<=2: return [1-i] if k==2 else []
        return sorted({(i-1)%k,(i+1)%k} - {i})
    return [j for j in range(k) if j!=i]

def topology_auto(k,topo):
    base=[neighbours(k,topo,i) for i in range(k)]
    out=[]
    for p in permutations(range(k)):
        ok=True
        for i in range(k):
            if sorted(p[j] for j in base[i])!=base[p[i]]: ok=False; break
        if ok: out.append(p)
    return out

def build_map(k,topo,rules):
    N=1<<k; F=[0]*N
    nbs=[neighbours(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            sb=(s>>i)&1
            par=0
            for j in nbs[i]: par ^= (s>>j)&1
            b=1 if RULES[rules[i]](bool(sb),bool(par)) else 0
            ns |= b<<i
        F[s]=ns
    return F

def viable_set(k):
    full=(1<<k)-1
    return {s for s in range(1<<k) if s!=0 and s!=full and s!=full} # all distinct bits (exclude 0/full)
def _V(k): return set(range(1,(1<<k)-1))
def cycles(F):
    N=len(F); seen=set(); cy=[]
    for s in range(N):
        if s in seen: continue
        path=[]; pos={}; x=s
        while x not in pos and x not in seen:
            pos[x]=len(path); path.append(x); x=F[x]
        if x in pos:
            c=path[pos[x]:]
            mn=min(range(len(c)),key=lambda i:c[i:]+c[:i]); cy.append(c[mn:]+c[:mn])
        seen.update(path)
    return cy

def reach_V(F,V,start,limit=None):
    if start in V: return 0
    x=start; N=len(F); lim=N if limit is None else limit
    for k in range(1,lim+1):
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
            fps=0; fs=F[s]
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

def classify(k,topo,rules):
    F=build_map(k,topo,rules); V=_V(k); N=1<<k
    fixed=[s for s in range(N) if F[s]==s]
    cy=cycles(F)
    closed=all(F[s] in V for s in V)
    static=bool([s for s in fixed if s in V])
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cy)
    repair=all(reach_V(F,V,s^(1<<i)) is not None for s in V for i in range(k))
    # clean Hamming-weight targets? Keep V nonuniform; exact.
    # generativity: reachable new viable stable fixed state from some viable seed, distinct, repair-stable post-damage
    generative=False; gw=None
    for seed in V:
        seen=set(); x=F[seed]
        for step in range(1,N+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(reach_V(F,V,x^(1<<i)) is not None for i in range(k)):
                generative=True; gw={'seed':seed,'new':x,'steps':step}; break
            x=F[x]
        if generative: break
    autos=role_automorphisms(F,k,topo)
    repl=len(autos)>1
    return {'k':k,'topology':topo,'rules':list(rules),'F':F,'N':N,'viable':sorted(V),
      'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,
      'generative':generative,'generative_witness':gw,'role_replaceability':repl,
      'automorphism_count':len(autos),'role_orbits':role_orbits(k,autos),
      'fixed_points':fixed,'cycles':[list(c) for c in cy]}

def resource_tuple(k,topo):
    deg=len(neighbours(k,topo,0))
    return {'components':k,'memory_bits':k,'communication_degree':deg,'causal_depth':1,
            'shared_organization':1 if topo=='complete' else 0}

def canonical_orbit(F,k,topo,autos):
    N=1<<k; best=None
    for p in autos:
        G=[0]*N
        for s in range(N):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            fsp=F[s]; fps=0
            for i in range(k):
                if (fsp>>i)&1: fps|=1<<p[i]
            G[ps]=fps
        t=tuple(G)
        if best is None or t<best: best=t
    return best

def enumerate_family():
    worlds=[]; orbits={}
    properties=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
    for k in (2,3,4):
        for topo in ('ring','complete'):
            autos=topology_auto(k,topo)
            for rules in product(range(len(RULES)),repeat=k):
                w=classify(k,topo,rules)
                # compute re-encoding canonical class (conjugation under topology automorphisms)
                key=(k,topo,canonical_orbit(w['F'],k,topo,autos))
                w['orbit']=key; orbits.setdefault(key,[]).append((k,topo,rules))
                worlds.append(w)
    prop_invariant=True
    for key,members in orbits.items():
        vals={tuple(classify(k,topo,rules)[p] for p in properties) for k,topo,rules in members}
        if len(vals)>1: prop_invariant=False
    return worlds,orbits,prop_invariant

def boundary_table(worlds,orbits):
    props=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
    classes={}
    for w in worlds:
        cid=f"{w['topology']}_k{w['k']}"
        r=resource_tuple(w['k'],w['topology'])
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
        for dim in ('components','memory_bits','communication_degree','shared_organization'):
            vals=[resource_tuple(w['k'],w['topology'])[dim] for w in satisfying]
            minv=min(vals) if vals else None
            thr={'min_value':minv,
                 'classes_at_min':sorted({f"{w['topology']}_k{w['k']}" for w in satisfying if resource_tuple(w['k'],w['topology'])[dim]==minv}) if vals else [],
                 'lower_resource_classes_with_zero':[],
                 'witness':None}
            for w in satisfying:
                if resource_tuple(w['k'],w['topology'])[dim]==minv:
                    thr['witness']={'class':f"{w['topology']}_k{w['k']}",'rules':w['rules'],'topology':w['topology'],'k':w['k']}
                    break
            # lower resource values present among all classes
            allvals=sorted({resource_tuple(w['k'],w['topology'])[dim] for w in worlds})
            for v in allvals:
                if v<minv:
                    cls=sorted({f"{w['topology']}_k{w['k']}" for w in worlds if resource_tuple(w['k'],w['topology'])[dim]==v})
                    if all(not any(w[p] and f"{w['topology']}_k{w['k']}"==c for w in worlds) for c in cls):
                        thr['lower_resource_classes_with_zero'] += cls
            thresholds[dim]=thr
        table[p]={'count':len(satisfying),'classes':sorted({f"{w['topology']}_k{w['k']}" for w in satisfying}),
                  'thresholds':thresholds,
                  'necessity_failure_witness':(satisfying[0]['rules'] if satisfying else None)}
    return {'classes':classes,'boundary_table':table}

def controls():
    # use Stage1 controls plus centralized control
    return {
      'static_nonrepairable':{'F':[0,1,3,3],'note':'fixed states 0,3 and distinction V={1,2} not repairable from damage to 0/3? explicit witness from Stage1'},
      'noise_full_cycle':{'F':[1,2,3,0],'note':'4-cycle traverses V and non-V states; no stable viable role'},
      'centralized_control':{'components':1,'memory_bits':2,'communication_degree':0,'causal_depth':1,'shared_organization':1,
        'repair_map':{'0':1,'1':1,'2':1,'3':1},'all_damaged_states_to_V':True,
        'note':'single-site global repair destroys distributed component/redundancy necessity'}
    }
