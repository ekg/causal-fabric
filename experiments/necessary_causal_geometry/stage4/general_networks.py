"""Stage-4 general finite Boolean networks: arbitrary-rule cone bound and structural-N&S refutation."""
from __future__ import annotations
from collections import deque

def _truth(inputs,fn):
    k=len(inputs); return {'inputs':list(inputs),'table':[1 if fn(*[(m>>p)&1 for p in range(k)]) else 0 for m in range(1<<k)]}
def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        if any(not ((m>>p)&1) and tab[m]!=tab[m|(1<<p)] for m in range(1<<k)): deps.add(j)
    return deps

def conflict_network(n):
    if n<4: raise ValueError('n>=4')
    rules=[
        _truth([0],lambda a:0),
        _truth([0],lambda a:a),
        _truth([1,3],lambda a,b:a and b),
        _truth([2,3],lambda a,b:a and (not b)),
    ]+[_truth([i-1],lambda a:a) for i in range(4,n)]
    deps=[]
    for i,r in enumerate(rules):
        for j in sorted(essential_deps(r)):
            if j!=i: deps.append([j,i])
    deps=sorted({tuple(e) for e in deps})
    return {'id':f'conflict_gate_network_n{n}','kind':'arbitrary_boolean_conflict','n':n,'rules':rules,
            'supplied_edges':[list(e) for e in deps],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
            'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)],'base_state_filter':None}

def copy_chain_network(n):
    rules=[_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
    return {'id':f'general_copy_chain_n{n}','kind':'positive_control','n':n,'rules':rules,
            'supplied_edges':[[i-1,i] for i in range(1,n)],'intervention_sites':list(range(n)),
            'read_sites':list(range(n)),'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)],'base_state_filter':None}

def masked_cycle_network(n):
    rules=[_truth([(i-1)%n],lambda a:a) for i in range(n)]
    return {'id':f'general_masked_cycle_n{n}','kind':'positive_mask_control','n':n,'rules':rules,
            'supplied_edges':[[(i-1)%n,i] for i in range(n)],'intervention_sites':list(range(n)),
            'read_sites':list(range(n)),'base_state_filter':None,
            'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)]+[{'name':'M','kind':'flip_mask','mask':1}]}

def apply_event(w,ev,state):
    k=ev['kind']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='flip_mask': return state^ev['mask']
    if k=='clear_mask': return state&~ev['mask']
    if k=='set_mask': return state|ev['mask']
    raise ValueError(k)

def analyze(w):
    n=w['n']; N=1<<n; evs=w['events']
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
    for s in range(n):
        dd[s][s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[s][v] is None: dd[s][v]=dd[s][u]+1; q.append(v)
    uI=set(w['intervention_sites']); vR=set(w['read_sites']); filt=w.get('base_state_filter')
    op=[[None]*n for _ in range(n)]; wit=[[None]*n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; wit[u][v]=[]; continue
            if u not in uI or v not in vR: continue
            init=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and (((x>>(filt['site']))&1)!=filt['value'] or ((y>>(filt['site']))&1)!=filt['value']): continue
                    init.append((x,y))
            seen=set(init); q=deque((a,b,0,[]) for a,b in init); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei in range(len(evs)):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found: op[u][v]=found[0]; wit[u][v]=found[1]
    mism=[]; cone_ok=True; cone_viol=[]
    for u in range(n):
        for v in range(n):
            if op[u][v] is not None:
                if dd[u][v] is None or dd[u][v]>op[u][v]: cone_ok=False; cone_viol.append([u,v,dd[u][v],op[u][v]])
            if not (sd[u][v]==dd[u][v]==op[u][v]):
                mism.append({'pair':[u,v],'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v],'witness':wit[u][v]})
    return {'id':w['id'],'n':n,'kind':w['kind'],'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,
            'operational_witnesses':wit,'mismatch_pairs':mism,'mismatch_count':len(mism),'all_equal':len(mism)==0,
            'supplied_equals_dependency':sd==dd,'access_all':set(w['intervention_sites'])==set(range(n)) and set(w['read_sites'])==set(range(n)),
            'cone_lower_bound_holds':cone_ok,'cone_violations':cone_viol}

def build_general_study():
    worlds=[]
    for n in (3,4,5,6):
        worlds.append(copy_chain_network(n))
    for n in (3,4,5):
        worlds.append(masked_cycle_network(n))
    for n in (4,5,6):
        worlds.append(conflict_network(n))
    analyses={w['id']:analyze(w) for w in worlds}
    conflict=[]
    for n in (4,5,6):
        a=analyses[f'conflict_gate_network_n{n}']
        pair=next((m for m in a['mismatch_pairs'] if m['pair']==[0,3]),None)
        conflict.append({'n':n,'pair':[0,3],'supplied':pair['supplied'] if pair else None,
          'dependency':pair['dependency'] if pair else None,'operational':pair['operational'] if pair else None,'witness':pair['witness'] if pair else None,
          'all_equal':a['all_equal'],'supplied_eq_dep':a['supplied_equals_dependency'],
          'access_all':a['access_all'],'cone_lower_bound_holds':a['cone_lower_bound_holds'],
          'no_filter_no_broadcast_no_masks':True})
    positive=[{'world':w['id'],'all_equal':analyses[w['id']]['all_equal'],
               'cone_lower_bound_holds':analyses[w['id']]['cone_lower_bound_holds']} for w in worlds if not w['id'].startswith('conflict')]
    return {'worlds':worlds,'analysis':analyses,'conflict_refutations':conflict,'positive_controls':positive,
      'general_cone_all_hold':all(a['cone_lower_bound_holds'] for a in analyses.values()),
      'general_structural_ns_refuted':all((c['all_equal'] is False and c['supplied_eq_dep'] and c['access_all'] and c['dependency']==3 and c['operational'] is not None and c['operational']>3 and c['cone_lower_bound_holds']) for c in conflict),
      'claimed_all_n_family':'for every n>=4, sites 0..3 have rules const0, copy0, x1 AND x3, x2 AND NOT x3; sites >=4 copy predecessor; supplied=essential-dependency edges; all sites accessible/read; d_dep(0,3)=d_sup(0,3)=3 but d_op(0,3)=4 with witness [1,2,3,3] (gate conflict at length3); exact table n=4..6 and sites>=4 inert for pair 0,3; minimal conflict witness is the gate rule at site3'}
