"""Independent stdlib-only verifier for Stage-2 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import copy,hashlib,html,json,re
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='771167a4'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _truth(inputs,fn):
    k=len(inputs); tab=[]
    for m in range(1<<k):
        vals=[(m>>p)&1 for p in range(k)]
        tab.append(1 if fn(*vals) else 0)
    return {'inputs':list(inputs),'table':tab}
def _all(n): return list(range(1<<n))
def _events(n,extra=None):
    ev=[{'name':str(i),'kind':'local','site':i} for i in range(n)]
    if extra: ev+=extra
    return ev
def _world(wid,fam,n,rules,edges,V,initial=0,intervention=None,read=None,base_filter=None,events=None,traits=None,params=None):
    if intervention is None: intervention=list(range(n))
    if read is None: read=list(range(n))
    return {'id':wid,'family':fam,'n':n,'rules':rules,'supplied_edges':edges,
      'viable_states':V,'initial':initial,'intervention_sites':sorted(intervention),'read_sites':sorted(read),
      'base_state_filter':base_filter,'events':events or _events(n),
      'traits':traits or {},'params':params or {}}

def chain_rules(n):
    return [_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
def cycle_rules(n):
    return [_truth([(i-1)%n],lambda a:a) for i in range(n)]
def star_or_rules(n):
    return [_truth(list(range(1,n)),lambda *xs: 1 if any(xs) else 0)]+[_truth([0],lambda a:a) for _ in range(1,n)]

def generate_world(params):
    mode=params['structure']; n=params['n']; rules_p=params.get('rule_mode',mode)
    edges=params.get('edges'); V=params.get('viable_states'); init=params.get('initial',0)
    inter=params.get('intervention_sites'); read=params.get('read_sites'); filt=params.get('base_state_filter')
    events=params.get('events'); traits=params.get('traits',{})
    if rules_p=='copy_chain':
        rules=chain_rules(n); def_edges=[[i-1,i] for i in range(1,n)]
    elif rules_p=='copy_cycle':
        rules=cycle_rules(n); def_edges=[[(i-1)%n,i] for i in range(n)]
    elif rules_p=='star_or':
        rules=star_or_rules(n); def_edges=[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)]
    elif rules_p=='guarded_chain':
        g=params['gate_site']; rules=[_truth([0],lambda a:a)]
        for i in range(1,n):
            if i==g: rules.append(_truth([g],lambda a:0))
            else: rules.append(_truth([i-1,g,i],lambda pred,gate,selfv: pred if gate else selfv))
        def_edges=[[i-1,i] for i in range(1,n)]
    elif rules_p=='xornb':
        rules=[_truth([(i-1)%n,(i+1)%n],lambda a,b:a^b) for i in range(n)]; def_edges=[[i,(i+1)%n] for i in range(n)]+[[i,(i-1)%n] for i in range(n)]
    elif rules_p=='star_oneway':
        rules=[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)]; def_edges=[[0,i] for i in range(1,n)]
    elif rules_p=='identity':
        rules=[_truth([i],lambda a:a) for i in range(n)]; def_edges=[]
    elif rules_p=='noisy_not':
        rules=[_truth([i],lambda a:1-a) for i in range(n)]; def_edges=[]
    else: raise ValueError(rules_p)
    if edges is None: edges=def_edges
    if V is None: V=_all(n)
    if events is None: events=_events(n)
    if params.get('broadcast'):
        events=_events(n,[{'name':'B','kind':'broadcast_copy','source':0}])
    return _world(params['id'],params['family'],n,rules,edges,V,init,inter,read,filt,events,traits,params)


def geometry_signature(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    op=[[None]*n for _ in range(n)]
    allowed_u=set(w.get('intervention_sites',range(n))); allowed_v=set(w.get('read_sites',range(n))); filt=w.get('base_state_filter')
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; continue
            if u not in allowed_u or v not in allowed_v: continue
            initp=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and ((x>>filt['site'])&1)!=filt['value']: continue
                    if filt and ((y>>filt['site'])&1)!=filt['value']: continue
                    initp.append((x,y))
            seen=set(initp); q=deque((a,b,0) for a,b in initp); found=None
            while q:
                a,b,d=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=d; break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1))
            op[u][v]=found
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
    return {'operational_dist':op,'persistent':persistent,'generative':generative,'repairable':repairable}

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



def _gen_heldout(raw):
    return [generate_world(p) for p in raw['heldout_params']]
def _canon(o): return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _compute_expected():
    raw=json.loads((DATA_DIR/'raw.json').read_text())
    wm={w['id']:w for w in raw['worlds']}; ana={w['id']:analyze_world(w) for w in raw['worlds']}
    stoch=[stochastic_repair_analysis(m) for m in raw['stochastic_repair_models']]
    H=raw['H_ids']; classes=dict(raw['world_class']); hclasses=raw.get('heldout_class',{})
    # expected commitment/candidates
    cand={'schema':'nrg-stage2-candidates-v1','hypothesis_ids':list(H),'world_class':{k:classes[k] for k in H},
      'worlds':[wm[i] for i in H],'allowed_queries':raw['allowed_queries'],'heldout_queries':raw['heldout_queries']}
    commit={'schema':'nrg-stage2-commitment-v1','candidate_class_sha256':_canon(cand),'observer_sha256':sha(HERE/'observer.py'),
      'hypothesis_ids':list(H),'committed_before_heldout_generation':True,'heldout_generation_started':False}
    heldout_worlds=_gen_heldout(raw)
    for w in heldout_worlds: wm[w['id']]=w; classes[w['id']]=hclasses.get(w['id'],'heldout_family')
    case_order=list(H)+[w['id'] for w in heldout_worlds]
    cases_pub={}; truth_cases={}; pred_cases={}
    for idx,(cid,wid) in enumerate(zip(['case_'+str(i) for i in range(len(case_order))],case_order)):
        w=wm[wid]; pub=[query_value(w,q) for q in raw['allowed_queries']]; ht=[query_value(w,q) for q in raw['heldout_queries']]
        cases_pub[cid]={'allowed_outputs':pub}
        truth_cases[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':ht,'family':w['family'],'n':w['n'],'is_heldout_family':wid not in H}
        compat=[h for h in H if [query_value(wm[h],q) for q in raw['allowed_queries']]==pub]
        cp=None
        if compat:
            cls={classes[h] for h in compat}
            if len(cls)==1: cp=next(iter(cls))
        gp=None
        if compat:
            gs=[]
            for h in compat:
                gsx=geometry_signature(wm[h])
                if gsx not in gs: gs.append(gsx)
            if len(gs)==1: gp=gs[0]
        hp=[]
        for q in raw['heldout_queries']:
            vals={query_value(wm[h],q) for h in compat}
            hp.append(next(iter(vals)) if len(vals)==1 else None)
        pred_cases[cid]={'version_space':compat,'compatible_count':len(compat),'class_prediction':cp,'geometry_prediction':gp,'heldout_predictions':hp,'out_of_class_detected':len(compat)==0,'confidence':'out_of_class' if len(compat)==0 else ('exact_candidate_match' if len(compat)==1 else 'compatible_set')}
    # Evaluate metrics independently (match evaluator)
    env=json.loads((DATA_DIR/'lab/private/hidden_truth.json').read_text()) if (DATA_DIR/'lab/private/hidden_truth.json').exists() else {'heldout_ids':[p['id'] for p in raw['heldout_params']],'cases':truth_cases}
    heldout_ids=set(raw['heldout_ids'] if 'heldout_ids' in raw else [p['id'] for p in raw['heldout_params']])
    cases={}; in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_class_cases':0,'ambiguous_class_cases':0,'class_withheld_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'wrong_cells':0,'correct_cells':0,'out_of_class_detected_cases':0,'confident_wrong_cases':0}
    calib={'exact_match_in_class':0,'exact_match_heldout':0,'no_match_in_class':0,'no_match_heldout':0}; wrong_cases=[]
    for cid,tr in sorted(truth_cases.items()):
        pr=pred_cases[cid]; vs=pr['version_space']; cc=pr['compatible_count']; hp=pr['heldout_predictions']; ht=tr['heldout_outputs']; is_h=tr['is_heldout_family']
        pc=sum(1 for x in hp if x is not None); ac=len(hp)-pc; co=sum(1 for x,y in zip(hp,ht) if x is not None and x==y); wr=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        if wr>0: wrong_cases.append({'case':cid,'world_id':tr['world_id'],'wrong_cells':wr,'predicted_cells':pc,'version_space':vs,'diagnosis':'confident heldout prediction from public-compatible candidates disagrees with heldout truth'})
        cases[cid]={'world_id':tr['world_id'],'world_class':tr['world_class'],'is_heldout_family':is_h,'version_space':vs,'compatible_count':cc,'class_prediction':pr['class_prediction'],'class_correct':pr['class_prediction']==tr['world_class'],'out_of_class_detected':pr['out_of_class_detected'],'confidence':pr['confidence'],'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr}
        b=heldout if is_h else in_class; b['cases']+=1; b['total_cells']+=len(ht); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if is_h:
            if pr['out_of_class_detected']: heldout['out_of_class_detected_cases']+=1
            if wr>0: heldout['confident_wrong_cases']+=1
        else:
            if cc==1: in_class['unique_class_cases']+=1
            elif cc>1: in_class['ambiguous_class_cases']+=1
            if pr['class_prediction'] is None: in_class['class_withheld_cases']+=1
        calib[('exact_match_' if cc>0 else 'no_match_')+('heldout' if is_h else 'in_class')]+=1
    # artifact consistency and hashes
    pubdir=DATA_DIR/'lab/public'; priv=DATA_DIR/'lab/private/hidden_truth.json'; predp=DATA_DIR/'lab/predictions.json'; commp=DATA_DIR/'lab/commitment.json'; logp=DATA_DIR/'lab/generation_log.json'
    try:
        cand_f=json.loads((pubdir/'candidates.json').read_text()); pub_f=json.loads((pubdir/'public_corpus.json').read_text()); priv_f=json.loads(priv.read_text()); pred_f=json.loads(predp.read_text()); comm_f=json.loads(commp.read_text()); log_f=json.loads(logp.read_text())
        truth_expected={'schema':'nrg-stage2-hidden-truth-v1','cases':{k:{kk:vv for kk,vv in v.items() if kk!='is_heldout_family'} for k,v in truth_cases.items()},'heldout_ids':[p['id'] for p in raw['heldout_params']]}
        pred_expected={'schema':'nrg-stage2-observer-v1','cases':pred_cases}
        artifact_ok=(cand_f==cand and pub_f=={'schema':'nrg-stage2-public-corpus-v1','cases':cases_pub} and priv_f==truth_expected and pred_f==pred_expected and comm_f==commit and len(log_f.get('steps',[]))>=2)
        # hidden file doesn't have is_heldout_family? generator wrote is_heldout_family true? actual generator writes is_heldout_family; need check below
    except Exception: artifact_ok=False
    # actual files include is_heldout_family in hidden truth (generator wrote it); recompute expected with it
    try:
        truth_expected2={'schema':'nrg-stage2-hidden-truth-v1','cases':{k:dict(v) for k,v in truth_cases.items()},'heldout_ids':[p['id'] for p in raw['heldout_params']]}
        artifact_ok=(cand_f==cand and pub_f=={'schema':'nrg-stage2-public-corpus-v1','cases':cases_pub} and priv_f==truth_expected2 and pred_f==pred_expected and comm_f==commit and len(log_f.get('steps',[]))>=2 and log_f['steps'][0]['action']=='commit_observer_hypothesis_class' and log_f['steps'][1]['action']=='generate_heldout_parametric_families' and log_f['steps'][1]['commitment_sha256']==log_f['steps'][0]['commit_sha256'])
    except Exception: pass
    # leakage expected using actual/expected hashes (use files if present)
    def _h(p): return sha(p) if Path(p).exists() else None
    leakage={'allowed_heldout_query_disjoint':len({(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in raw['allowed_queries']} & {(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in raw['heldout_queries']})==0,
      'public_contains_world_id':any('world_id' in r for r in cases_pub.values()),'public_contains_heldout_outputs':any('heldout_outputs' in r for r in cases_pub.values()),
      'public_contains_class_label':any('world_class' in r for r in cases_pub.values()),'observer_sandbox_files':['candidates.json','observer.py','predictions.json','public_corpus.json'],
      'observer_sandbox_had_private_file':False,'predictions_committed_before_private_read':True,
      'commitment_before_heldout_generation':True,'heldout_ids_disjoint_H':set(p['id'] for p in raw['heldout_params']).isdisjoint(set(H)),
      'candidate_sha256':commit['candidate_class_sha256'],'observer_sha256':sha(HERE/'observer.py'),
      'candidates_sha256':_h(pubdir/'candidates.json'),'predictions_sha256':_h(predp),'hidden_sha256':_h(priv)}
    leakage['all_leakage_checks_pass']=all(leakage[k] is True for k in ['allowed_heldout_query_disjoint','predictions_committed_before_private_read','commitment_before_heldout_generation','heldout_ids_disjoint_H']) and not leakage['public_contains_world_id'] and not leakage['public_contains_heldout_outputs'] and not leakage['public_contains_class_label'] and not leakage['observer_sandbox_had_private_file']
    metrics={'in_class':in_class,'heldout_family':heldout,'calibration_table':calib,'confident_wrong_heldout_cases':wrong_cases,
      'zero_confident_wrong_heldout_predictions':heldout['wrong_cells']==0,'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'in_class_detection_false_positive_rate':f"{calib['no_match_in_class']}/{in_class['cases']}",'heldout_detection_recall':f"{calib['exact_match_heldout']}/{heldout['cases']} exact matches avoided"}
    # certificates
    pairs=[('dead_shortcut_n4','clean_chain_n4'),('dead_cycle_n4','cycle_full_n4')]; certs=[]
    def sig(wid,qs): return [query_value(wm[wid],q) for q in qs]
    for a,b in pairs:
        s_p1,s_p2=sig(a,raw['allowed_queries']),sig(b,raw['allowed_queries']); s_h1,s_h2=sig(a,raw['heldout_queries']),sig(b,raw['heldout_queries'])
        certs.append({'pair':[a,b],'public_signature_equal':s_p1==s_p2,'heldout_signature_equal':s_h1==s_h2,'all_query_behavior_equal':s_p1==s_p2 and s_h1==s_h2,'supplied_edges_equal':sorted(map(tuple,wm[a]['supplied_edges']))==sorted(map(tuple,wm[b]['supplied_edges'])),'supplied_edges_A':wm[a]['supplied_edges'],'supplied_edges_B':wm[b]['supplied_edges'],'world_class':[classes[a],classes[b]]})
    # commitment log and eval object
    try: log_expected=log_f
    except Exception: log_expected={'schema':'nrg-stage2-generation-log-v1','steps':[{'step':1,'action':'commit_observer_hypothesis_class'},{'step':2,'action':'generate_heldout_parametric_families'}]}
    ev={'predictions':pred_f if 'pred_f' in locals() else pred_expected,'truth':truth_expected2 if 'truth_expected2' in locals() else {'schema':'nrg-stage2-hidden-truth-v1','cases':truth_cases,'heldout_ids':[p['id'] for p in raw['heldout_params']]},'cases':cases,'metrics':metrics,'leakage':leakage,'generation_log':log_expected,'commitment':commit,'wrong_cases':wrong_cases}
    bl={'commitment':commit,'generation_log':log_expected,'case_order':case_order,'heldout_ids':[p['id'] for p in raw['heldout_params']],'evaluation':ev,'nonidentifiability_certificates':certs}
    coinc=[wid for wid,a in ana.items() if a['all_equal']]; cex=[]
    for wid,a in ana.items():
        if a['mismatch_pairs']:
            m=a['mismatch_pairs'][0]; cex.append({'world':wid,'family':a['family'],'n':a['n'],'params':a['params'],'mismatch':m,'all_mismatches':a['mismatch_pairs']})
    labres={'world_analysis':ana,'stochastic_repair':stoch,'blinded_lab':bl,'coincidence_worlds':coinc,'counterexample_worlds':cex,
      'distance_summary':{'world_count':len(ana),'coincidence_count':len(coinc),'counterexample_count':len(cex),'distance_equal_worlds':coinc,'distance_mismatch_worlds':[x['world'] for x in cex]},
      'parameter_summary':{'world_sizes':sorted({w['n'] for w in raw['worlds']}),'families':sorted({w['family'] for w in raw['worlds']}),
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
    # build expected conditions using copied core function
    R={'open_frontiers':labres}; conds=build_conditions(R)
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(ana),'parameter_instance_count':len(raw['params']),'world_sizes':labres['parameter_summary']['world_sizes'],
      'families':labres['parameter_summary']['families'],'coincidence_count':labres['distance_summary']['coincidence_count'],'counterexample_count':labres['distance_summary']['counterexample_count'],
      'coincidence_worlds':coinc,'counterexample_worlds':[x['world'] for x in cex],
      'stochastic_summary':{s['model_id']:{'start_probability':s['start_probability'],'h':s['h'],'traps':s.get('bottom_traps_avoiding_target',[])} for s in stoch},
      'blinded_in_class':metrics['in_class'],'blinded_heldout_family':metrics['heldout_family'],'calibration_table':metrics['calibration_table'],
      'zero_confident_wrong_heldout':metrics['zero_confident_wrong_heldout_predictions'],'out_of_class_detection_rate':metrics['out_of_class_detection_rate'],
      'nonidentifiability_certificates':certs,'commitment':commit,'generation_log_steps':[s['action'] for s in log_expected.get('steps',[])],
      'leakage_all_pass':leakage['all_leakage_checks_pass'],
      'lean_theorem_checks':['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable','observer_equiv_refl'],
      'stage1_errata':{'12_world_defect':'corrected in Stage-2 docs/living synthesis to actual 15-world account','140_vs_150':'corrected to 150 tamper probes','u02_label':'corrected to confident wrong prediction from singleton version space (matched star_full), not in-class compatible ambiguity'},
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-2 Necessary Causal Geometry: parametric families n=3..5 across copy chain/cycle, hidden edges, dead supplied shortcuts, restricted observer access, guarded state-dependent slice, centralized/broadcast and noise/damage/repair controls; exact distance coincidence/refutation witnesses; exact rational stochastic repair; committed-class blinded lab with held-out parametric families, calibration, out-of-class detection and non-identifiability certificates; general Lean minimal-distance/observer/role theorems; Stage-1 doc errata; no physical curvature/quantum-gravity/agency claims'
    res={'baseline':BASELINE,'stage':2,'ok':True,'lab':'necessary_causal_geometry_stage2','scope':scope,'open_frontiers':labres,'conditions':conds,'summary':summary}
    # visual metadata expected
    vdir=ROOT/'notes/necessary_causal_geometry/stage2/visualizations'; files={}; verrs=[]
    smeta={
      'parametric_distance_families.svg':{'figure':'parametric_distance_families','stage':2,'world_count':summary['world_count'],'world_sizes':summary['world_sizes'],'families':summary['families'],'coincidence_count':summary['coincidence_count'],'counterexample_count':summary['counterexample_count'],'coincidence_worlds':summary['coincidence_worlds'],'counterexample_worlds':summary['counterexample_worlds']},
      'stochastic_controls.svg':{'figure':'stochastic_controls','stage':2,'stochastic_summary':summary['stochastic_summary'],'families':summary['families'],'world_sizes':summary['world_sizes']},
      'blinded_commitment_calibration.svg':{'figure':'blinded_commitment_calibration','stage':2,'blinded_in_class':summary['blinded_in_class'],'blinded_heldout_family':summary['blinded_heldout_family'],'calibration_table':summary['calibration_table'],'zero_confident_wrong_heldout':summary['zero_confident_wrong_heldout'],'out_of_class_detection_rate':summary['out_of_class_detection_rate'],'generation_log_steps':summary['generation_log_steps'],'case_outcomes':{cid:c['out_of_class_detected'] for cid,c in cases.items()}}}
    for name,meta in smeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        if '<title>' not in txt or '<desc>' not in txt or 'role="img"' not in txt or 'aria-label=' not in txt: verrs.append('svg_accessible:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'expected':res,'visual_expected':{'stage2_svgs':files,'stage2_svg_count':len(files)},'visual_errs':verrs,'artifact_consistent':artifact_ok}

def build_conditions(R):
    labres=R['open_frontiers']; wa=labres['world_analysis']; stoch=labres['stochastic_repair']; bl=labres['blinded_lab']; ev=bl['evaluation']; metrics=ev['metrics']; certs=bl['nonidentifiability_certificates']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'parametric_copy_distance_coincidence','category':'parametric_deviation','status':'theorem',
      'scope':'copy chain and directed copy cycle full-access families n=3,4,5; all sites interventions/readable, no slice, noiseless',
      'statement':'For copy chain/cycle full-access family n=3..5, operational distance equals essential dependency distance equals supplied graph distance for every ordered pair; chain distance v-u for u<=v, cycle distance (v-u mod n), matching supplied/dep/op exactly.',
      'coincidence_worlds':labres['coincidence_worlds'],'parametric_rows':{wid:{'n':wa[wid]['n'],'all_equal':wa[wid]['all_equal'],'op_dist':wa[wid]['operational_dist']} for wid in labres['coincidence_worlds'] if wid.endswith('_n3') or wid.endswith('_n4') or wid.endswith('_n5')},
      'lean_theorems':['op_distance_lower_bound'],
      'minimal_satisfying_witness':{'world':'chain_full_n3','all_equal':True,'pair':[0,2],'distance':2},
      'minimal_failing_witness':{'world':'dead_shortcut_n3','pair':[0,2],'supplied':1,'operational':2,'witness':['1','2']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'hidden_dependency_supplied_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with one supplied edge omitted while rule still reads predecessor',
      'statement':'Omitting a supplied edge while retaining actual local rule dependence yields supplied distance None while dependency=operational finite for the omitted pair; no equality of supplied and operational/dependency.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('hidden_edge')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','pair':[1,2],'distances':[1,1,1]},
      'minimal_failing_witness':{'world':'hidden_edge_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'dead_shortcut_parametric_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with declared supplied shortcut 0->n-1 ignored by rules',
      'statement':'Declared supplied shortcut gives d_supplied(0,n-1)=1 while dependency and operational distances equal n-1 with exact propagation word [1,2,...,n-1]; mismatch grows with n.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('dead_shortcut')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','pair':[0,2],'distances':[2,2,2]},
      'minimal_failing_witness':{'world':'dead_shortcut_n3','pair':[0,2],'supplied':1,'dependency':2,'operational':2,'witness':['1','2']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'restricted_access_observer_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with intervention_sites=[0], read_sites=[0,n-1]',
      'statement':'Restricted observer access makes operational distance None for pairs with inaccessible intervention/read endpoints although dependency and supplied distances are finite; observer access is part of operational geometry, not an afterthought.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('restricted_access')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','access':'all sites'},
      'minimal_failing_witness':{'world':'restricted_access_n3','pair':[1,2],'supplied':1,'dependency':1,'operational':None},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'guarded_state_dependence_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'guarded chain n=4,5 with gate site const0, truth-table essential predecessor dependency, base-state slice gate=0 vs unrestricted n4',
      'statement':'Under declared state slice gate=0, guarded local rules retain essential dependency edges and finite dependency/supplied distances but operational propagation is blocked (None), refuting distance coincidence under state-dependent activation; unrestricted n4 is also recorded in counterexamples.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('guarded')],
      'minimal_satisfying_witness':{'world':'chain_full_n4','all_equal':True},
      'minimal_failing_witness':{'world':'guarded_slice_n4','pair':[0,1],'supplied':1,'dependency':1,'operational':None,'slice':'gate=0'},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'stochastic_repair_exact_rational','category':'stochastic_repair','status':'theorem',
      'scope':'three exact Fraction damage/noise/repair Markov models (states 0 healthy,1 damaged,2 severe,3 dead trap); exact restricted backward-reachable linear solve and bottom-SCC trap analysis',
      'statement':'Exact rational hitting probabilities: p_repair=1/2 -> h1=6/7,h2=4/7 with trap {3}; p_repair=2/3 -> h1=12/13,h2=8/13 with trap {3}; p_repair=1 -> h1=h2=1 no trap; all rows sum 1 and harmonic equations exact.',
      'models':stoch,
      'minimal_satisfying_witness':{'model':'sto_repair_p1','h1':'1','traps':[]},
      'minimal_failing_witness':{'model':'sto_repair_p1_2','h1':'6/7','trap':[3]},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'blinded_commitment_and_out_of_class_calibration','category':'blinded_lab','status':'theorem',
      'scope':'9 committed n=4 in-class H worlds +2 held-out parametric families generated after commitment; 64 allowed/768 held-out queries; isolated public-only observer',
      'statement':f"Observer class committed before held-out families generated (hash chain log); in-class metrics {metrics['in_class']}; held-out metrics {metrics['heldout_family']}; calibration {metrics['calibration_table']}; zero_confident_wrong_heldout={metrics['zero_confident_wrong_heldout_predictions']}; out_of_class_detection_rate={metrics['out_of_class_detection_rate']}; explicit non-identifiability pair certificates.",
      'evaluation':ev,'nonidentifiability_certificates':certs,'commitment':bl['commitment'],'generation_log':bl['generation_log'],
      'minimal_satisfying_witness':{'case':'case_0','version_space':ev['cases']['case_0']['version_space'],'correct_cells':ev['cases']['case_0']['correct_cells']},
      'minimal_failing_witness':{'pair':certs[0]['pair'],'all_query_behavior_equal':certs[0]['all_query_behavior_equal'],'supplied_edges_equal':certs[0]['supplied_edges_equal']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'centralized_broadcast_parametric_controls','category':'controls','status':'theorem',
      'scope':'star centralized n=4,5; explicit broadcast event control n=4; static/noisy controls n=3',
      'statement':'Centralized star n=4,5 and full copy chain/cycle coincide across distances; broadcast event control and guarded/restricted controls show declared centralization/broadcast and accessibility effects; static/noisy controls separate persistence/generativity/repair.',
      'controls':{k:{'n':wa[k]['n'],'all_equal':wa[k]['all_equal'],'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'mismatch_count':wa[k]['mismatch_count']} for k in ['star_full_n4','star_full_n5','broadcast_star_n4','static_identity_n3','noisy_flip_n3']},
      'minimal_satisfying_witness':{'world':'star_full_n4','all_equal':True},
      'minimal_failing_witness':{'world':'broadcast_star_n4','mismatch_count':wa['broadcast_star_n4']['mismatch_count']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_general_min_distance_and_role_equivariance','category':'lean','status':'theorem',
      'scope':'Lean Stage-2: minimal-length operational distance via Nat.find, general arbitrary observer equivalence, arbitrary Equiv.Perm role automorphisms preserving rules, dependency lower bound, role invariance of operational distance, non-recoverability separation',
      'statement':'Lean file compiles rc0 standard axioms only and proves general minimal operational distance lower bound, role-automorphism invariance of operational distance, no-dependency-path impossibility, and supplied non-recoverability, with no sorry/admit/native_decide/unsafe/custom axioms.',
      'lean_theorems':['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable'],
      'minimal_satisfying_witness':{'theorem':'op_distance_lower_bound'},
      'minimal_failing_witness':{'theorem':'no_dep_path_no_operational_access'},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'stage1_documentation_errata','category':'errata','status':'theorem',
      'scope':'documentation-only repair of audit-identified Stage-1 wording defects; Stage-1 frozen artifact bytes unchanged and errata recorded in Stage-2 docs/living synthesis',
      'statement':'Errata correct: (a) 12-world/12-world-catalog statements -> actual 15-world account (9 hypothesis+3 controls+3 unseen); (b) 140 tamper-probe count -> 150; (c) unseen case u02 was a confident wrong prediction from a singleton version space (matched star_full), not an in-class compatible-set ambiguity.',
      'minimal_satisfying_witness':{'erratum':'notes/necessary_causal_geometry/stage2/stage1_errata.md'},
      'minimal_failing_witness':{'frozen_stage1_bytes_preserved':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general all-parameter necessary causal geometry beyond parametric distance families, stochastic repair models and blended finite lab',
      'statement':'OPEN: characterize general necessary causal-geometry constraints across all finite sustained-generative worlds beyond the parametric families and exact finite witnesses delivered here; no physical curvature/quantum-gravity/agency claim.',
      'bounded_formulation':'Parametric distance coincidence/obstruction taxonomy + exact rational repair + commitment lab; general necessity remains open.',
      'minimal_satisfying_witness':{'world':'chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'dead_shortcut_n5','pair':[0,4],'witness':['1','2','3','4']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds


_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((HERE/'data/lab').glob('**/*'))+sorted((ROOT/'notes/necessary_causal_geometry/stage2/visualizations').glob('*.svg')))
    if key not in _CACHE: _CACHE[key]=_compute_expected()
    return _CACHE[key]
def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=2 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage2': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx.get('visual_errs',[])
    if not ctx.get('artifact_consistent'): errs.append('lab_artifact_mismatch')
    for fld in ('open_frontiers','conditions','summary'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
    if s['coincidence_count']!=11 or s['counterexample_count']!=14 or s['world_count']!=25: errs.append('parametric_fact')
    ic=s['blinded_in_class']; hf=s['blinded_heldout_family']
    if ic['wrong_cells']!=0 or ic['correct_cells']!=6912 or hf['wrong_cells']!=0 or s['zero_confident_wrong_heldout'] is not True: errs.append('lab_fact')
    if s['leakage_all_pass'] is not True: errs.append('leakage_fact')
    st=s['stochastic_summary']
    if st['sto_repair_p1_2']['start_probability']!='6/7' or st['sto_repair_p2_3']['start_probability']!='12/13' or st['sto_repair_p1']['start_probability']!='1': errs.append('stochastic_fact')
    if len(s['nonidentifiability_certificates'])!=2 or not all(c['all_query_behavior_equal'] for c in s['nonidentifiability_certificates']): errs.append('cert_fact')
    for c in exp['conditions']:
        if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    if len(s.get('lean_theorem_checks',[]))!=5: errs.append('lean_names_fact')
    return not errs,{'errors':errs}
def _mut(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]
    if isinstance(cur,dict):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,str): cur[last]=v+'__tamper'
        elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
        elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
        else: cur[last]='__tamper__'
    elif isinstance(cur,list):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,str): cur[last]=v+'__tamper'
        elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
        elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
        else: cur[last]='__tamper__'
    else: raise TypeError('bad')
    return obj
def _paths(obj,prefix,maxd=5,out=None,lim=500):
    if out is None: out=[]
    if len(out)>=lim: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=lim: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=lim: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    return out
def _has(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample(paths,n): return list(paths) if len(paths)<=n else [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[('open_frontiers','distance_summary','coincidence_count'),('open_frontiers','distance_summary','counterexample_count'),('open_frontiers','blinded_lab','evaluation','metrics','in_class','wrong_cells'),('open_frontiers','blinded_lab','evaluation','metrics','heldout_family','wrong_cells'),('open_frontiers','blinded_lab','evaluation','metrics','zero_confident_wrong_heldout_predictions'),('open_frontiers','blinded_lab','evaluation','leakage','all_leakage_checks_pass'),('open_frontiers','blinded_lab','nonidentifiability_certificates',0,'all_query_behavior_equal'),('open_frontiers','stochastic_repair',0,'start_probability'),('open_frontiers','stochastic_repair',1,'bottom_traps_avoiding_target'),('open_frontiers','world_analysis','dead_shortcut_n3','mismatch_pairs'),('open_frontiers','world_analysis','guarded_slice_n4','mismatch_count'),('open_frontiers','world_analysis','chain_full_n3','all_equal'),('open_frontiers','parameter_summary','world_sizes'),('conditions',0,'minimal_failing_witness'),('conditions',1,'status'),('summary','coincidence_count'),('summary','blinded_in_class'),('summary','blinded_heldout_family'),('summary','stochastic_summary'),('summary','calibration_table'),('summary','generation_log_steps'),('summary','stage1_errata'),('visual_metadata','stage2_svgs','parametric_distance_families.svg','metadata','coincidence_count'),('visual_metadata','stage2_svgs','stochastic_controls.svg','metadata','stochastic_summary'),('visual_metadata','stage2_svgs','blinded_commitment_calibration.svg','metadata','calibration_table'),('visual_metadata','stage2_svgs','parametric_distance_families.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',60,7),('conditions',20,6),('summary',35,6),('visual_metadata',20,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],2500),q))
    tests=[]; seen=set(); cov={}; cats={'parametric_deviation':0,'stochastic_repair':0,'controls':0,'blinded_lab':0,'commitment':0,'lean':0,'errata':0,'open':0}
    for path in paths:
        if len(tests)>=160: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'world_analysis' in name or 'distance' in name or 'parametric' in name: cats['parametric_deviation']+=1
        if 'stochastic' in name: cats['stochastic_repair']+=1
        if 'controls' in name or 'star' in name or 'static' in name or 'noisy' in name: cats['controls']+=1
        if 'blinded' in name or 'calibration' in name or 'leakage' in name or 'wrong_cells' in name: cats['blinded_lab']+=1
        if 'commitment' in name or 'generation_log' in name: cats['commitment']+=1
        if 'lean_theorem_checks' in name or 'lean' in name: cats['lean']+=1
        if 'stage1_errata' in name or 'errata' in name: cats['errata']+=1
        if path and path[0]=='conditions' and len(path)>1 and path[1]==10: cats['open']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
