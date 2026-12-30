"""Exact computations for Stage-2 parametric causal geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import json,hashlib
from . import families,generator,evaluator

def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def apply_event(w,ev,state):
    k=ev['kind']; n=w['n']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<n)-1) if b else 0
    raise ValueError(k)
def query_value(w,q):
    init,u,b,word,v=q; x=(init&~(1<<u))|((1 if b else 0)<<u); em={e['name']:e for e in w['events']}
    for nm in word: x=apply_event(w,em[nm],x)
    return (x>>v)&1
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        found=False
        for m in range(1<<k):
            if not (m>>p)&1 and tab[m]!=tab[m|(1<<p)]: found=True; break
        if found: deps.add(j)
    return deps
def _perm_state(st,pi):
    out=0
    for i,x in enumerate(pi):
        if (st>>i)&1: out|=1<<x
    return out
def analyze_world(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    sd=[[None]*n for _ in range(n)]
    for i in range(n): sd[i][i]=0
    for a,b in w['supplied_edges']:
        if sd[a][b] is None or sd[a][b]>1: sd[a][b]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if sd[i][k] is not None and sd[k][j] is not None:
                    v=sd[i][k]+sd[k][j]
                    if sd[i][j] is None or v<sd[i][j]: sd[i][j]=v
    deps=set()
    for i,r in enumerate(w['rules']):
        for j in essential_deps(r):
            if j!=i: deps.add((j,i))
    dd=[[None]*n for _ in range(n)]
    for i in range(n):
        dd[i][i]=0; q=deque([i])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[i][v] is None: dd[i][v]=dd[i][u]+1; q.append(v)
    allowed_u=set(w.get('intervention_sites',range(n))); allowed_v=set(w.get('read_sites',range(n))); filt=w.get('base_state_filter')
    op=[[None]*n for _ in range(n)]; oword=[[None]*n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; oword[u][v]=[]; continue
            if u not in allowed_u or v not in allowed_v: continue
            initp=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and ((x>>filt['site'])&1)!=filt['value']: continue
                    if filt and ((y>>filt['site'])&1)!=filt['value']: continue
                    initp.append((x,y))
            seen=set(initp); q=deque((a,b,0,[]) for a,b in initp); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found: op[u][v]=found[0]; oword[u][v]=found[1]
    V=set(w['viable_states']); init=w['initial']
    def reach(st):
        seen={st}; q=deque([st])
        while q:
            x=q.popleft()
            for ei in range(E):
                y=tr[ei][x]
                if y not in seen: seen.add(y); q.append(y)
        return seen
    r0=reach(init); persistent=all(x in V for x in r0); generative=any(x in V and x!=init for x in r0)
    repairable=all(any(y in V for y in reach(init^(1<<i))) for i in range(n))
    # roles
    autos=[]
    for pi in permutations(range(n)):
        ok=True
        for ei,ev in enumerate(evs):
            if ev['kind']=='local':
                site=ev['site']; ti=next((ej for ej,e2 in enumerate(evs) if e2['kind']=='local' and e2['site']==pi[site]),None)
                if ti is None: ok=False; break
                for x in range(N):
                    if _perm_state(tr[ei][x],pi)!=tr[ti][_perm_state(x,pi)]: ok=False; break
            elif ev['kind']=='broadcast_copy':
                if pi[ev['source']]!=ev['source']: ok=False; break
                for x in range(N):
                    if _perm_state(tr[ei][x],pi)!=tr[ei][_perm_state(x,pi)]: ok=False; break
            if not ok: break
        if ok and {(pi[a],pi[b]) for a,b in w['supplied_edges']}!=set(map(tuple,w['supplied_edges'])): ok=False
        if ok and {_perm_state(x,pi) for x in V}!=V: ok=False
        if ok: autos.append(pi)
    seen=set(); roles=[]
    for i in range(n):
        if i in seen: continue
        orb=sorted({pi[i] for pi in autos}); seen|=set(orb); roles.append(orb)
    roles.sort(key=lambda c:c[0])
    mism=[]
    for u in range(n):
        for v in range(n):
            if not (sd[u][v]==dd[u][v]==op[u][v]):
                mism.append({'u':u,'v':v,'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v],'op_witness':oword[u][v]})
    return {'id':w['id'],'family':w['family'],'n':n,'params':w.get('params',{}),'traits':w.get('traits',{}),
      'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,'operational_witnesses':oword,
      'dependency_edges':[list(e) for e in sorted(deps)],'mismatch_pairs':mism,'mismatch_count':len(mism),
      'all_equal':len(mism)==0,'supplied_equals_dependency':sd==dd,'operational_equals_dependency':op==dd,
      'supplied_equals_operational':sd==op,
      'reachable_count':len(r0),'persistent':persistent,'generative':generative,'repairable':repairable,
      'role_classes':roles,'role_class_count':len(roles)}

def _solve_frac(A,b):
    n=len(A); M=[[Fraction(A[i][j]) for j in range(n)]+[Fraction(b[i])] for i in range(n)]
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def _backward(P,target):
    n=len(P); T=set(target); B=set(T); changed=True
    while changed:
        changed=False
        for i in range(n):
            if i not in B and any(P[i][j]>0 and j in B for j in range(n)): B.add(i); changed=True
    return B
def stochastic_repair_analysis(model):
    N=model['states']; T=set(model['target']); start=model['start']
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in model['rows'].items():
        for t,w in row.items(): P[int(s)][int(t)]+=Fraction(w)
    rows_ok=all(sum(P[i])==1 for i in range(N))
    B=_backward(P,T); non=[i for i in range(N) if i in B and i not in T]
    idx={s:i for i,s in enumerate(non)}; m=len(non); h={t:Fraction(1) for t in T}; h.update({i:Fraction(0) for i in range(N) if i not in B})
    if m:
        A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(m)] for i in range(m)]
        b=[sum(P[non[i]][t] for t in T) for i in range(m)]
        sol=_solve_frac(A,b)
        if sol is None: return {'ok':False,'reason':'singular','rows_sum_one':rows_ok}
        for i,s in enumerate(non): h[s]=sol[i]
    harmonic=all(i in T or h[i]==sum(P[i][j]*h.get(j,Fraction(0)) for j in range(N)) for i in range(N))
    # reachable bottom SCCs avoiding target
    seen=set(); stack=[start]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u)
        for v in range(N):
            if P[u][v]>0 and v not in seen: stack.append(v)
    nodes=sorted(seen); reach={u:{u} for u in nodes}; changed=True
    while changed:
        changed=False
        for u in nodes:
            for v in range(N):
                if P[u][v]>0 and v in seen and not reach[v].issubset(reach[u]): reach[u]|=reach[v]; changed=True
    comps=[]; done=set()
    for u in nodes:
        if u in done: continue
        comp=sorted(v for v in nodes if v in reach[u] and u in reach[v])
        done|=set(comp); comps.append(comp)
    traps=[c for c in comps if all(all(P[u][v]==0 or v in set(c) for v in range(N)) for u in c) and set(c).isdisjoint(T)]
    return {'ok':True,'model_id':model['id'],'params':model['params'],'rows_sum_one':rows_ok,'reachable_set':sorted(B),
      'h':{str(k):str(v) for k,v in sorted(h.items())},'start_probability':str(h[start]),'harmonic_exact':harmonic,
      'bottom_traps_avoiding_target':traps,'probs_exact':{f'{i}->{j}':str(P[i][j]) for i in range(N) for j in range(N) if P[i][j]>0}}

def compute_blinded_lab(raw,lane):
    lane=Path(lane); pub=lane/'data/lab/public'; priv=lane/'data/lab/private'; commit=lane/'data/lab/commitment.json'; log=lane/'data/lab/generation_log.json'
    cand,commit_obj=generator.write_commitment(pub,raw,lane/'observer.py',commit,log)
    geninfo=generator.generate_after_commitment(pub,priv,raw,commit,log)
    ev=evaluator.evaluate(pub,priv,lane/'observer.py',lane/'data/lab/sandbox',lane/'data/lab/predictions.json',commit,log)
    # non-identifiability certificates for fixed pairs across all query behavior
    wm={w['id']:w for w in raw['worlds']}
    for w in geninfo['heldout_worlds']: wm[w['id']]=w
    def sig(wid,qs): return [query_value(wm[wid],q) for q in qs]
    pairs=[('dead_shortcut_n4','clean_chain_n4'),('dead_cycle_n4','cycle_full_n4')]
    certs=[]
    for a,b in pairs:
        sa_p,sb_p=sig(a,raw['allowed_queries']),sig(b,raw['allowed_queries']); sa_h,sb_h=sig(a,raw['heldout_queries']),sig(b,raw['heldout_queries'])
        certs.append({'pair':[a,b],'public_signature_equal':sa_p==sb_p,'heldout_signature_equal':sa_h==sb_h,
          'all_query_behavior_equal':sa_p==sb_p and sa_h==sb_h,
          'supplied_edges_equal':sorted(map(tuple,wm[a]['supplied_edges']))==sorted(map(tuple,wm[b]['supplied_edges'])),
          'supplied_edges_A':wm[a]['supplied_edges'],'supplied_edges_B':wm[b]['supplied_edges'],
          'world_class':[raw['world_class'][a],raw['world_class'][b]]})
    return {'commitment':commit_obj,'generation_log':ev['generation_log'],'case_order':geninfo['case_order'],
      'heldout_ids':geninfo['heldout_ids'],'evaluation':ev,'nonidentifiability_certificates':certs}

def build_stage2_lab(raw,lane):
    ana={w['id']:analyze_world(w) for w in raw['worlds']}
    stoch=[stochastic_repair_analysis(m) for m in raw['stochastic_repair_models']]
    blinded=compute_blinded_lab(raw,lane)
    # classify coincidence classes and counterexamples
    coinc=[wid for wid,a in ana.items() if a['all_equal']]
    cex=[]
    for wid,a in ana.items():
        if a['mismatch_pairs']:
            m=a['mismatch_pairs'][0]
            cex.append({'world':wid,'family':a['family'],'n':a['n'],'params':a['params'],'mismatch':m,'all_mismatches':a['mismatch_pairs']})
    return {'world_analysis':ana,'stochastic_repair':stoch,'blinded_lab':blinded,
      'coincidence_worlds':coinc,'counterexample_worlds':cex,
      'distance_summary':{'world_count':len(ana),'coincidence_count':len(coinc),'counterexample_count':len(cex),
        'distance_equal_worlds':coinc,'distance_mismatch_worlds':[x['world'] for x in cex]},
      'parameter_summary':{'world_sizes':sorted({w['n'] for w in raw['worlds']}),
        'families':sorted({w['family'] for w in raw['worlds']}),
        'intervention_access_variants':sorted({str(w.get('params',{}).get('intervention_sites')) for w in raw['worlds']}),
        'base_slices':sorted({str(w.get('params',{}).get('base_state_filter')) for w in raw['worlds']}),
        'noise_modes':sorted({str(w.get('params',{}).get('noise')) for w in raw['worlds']}),
        'damage_modes':sorted({str(w.get('params',{}).get('damage')) for w in raw['worlds']}),
        'repair_modes':sorted({str(w.get('params',{}).get('repair')) for w in raw['worlds']}),
        'controls':sorted({str(w.get('params',{}).get('control')) for w in raw['worlds']})},
      'definitions':{
        'operational_distance':'minimal event-word length making an intervention at accessible site u change readable bit v over base states satisfying optional declared slice; None if inaccessible',
        'dependency_distance':'shortest path in essential Boolean dependency graph from truth-table essential variable dependence',
        'supplied_distance':'shortest path in declared supplied_edges directed graph',
        'coincidence':'all three distances equal for all ordered pairs',
        'out_of_class_detection':'observer marks case out-of-class iff public signature matches no candidate in committed H class',
        'commitment':'observer hypothesis class and observer code hashes committed before held-out parametric worlds are generated'}}
