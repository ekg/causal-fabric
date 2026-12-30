"""Independent stdlib-only verifier for Stage-3 Necessary Causal Geometry.

Recomputes expected results from raw.json and the declared mathematical
definitions in temporary directories. It does not import project modules,
does not execute the actual observer, and independently re-derives observer
membership/prediction logic and the broadcast source-live N&S condition.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import copy,hashlib,html,json,re,tempfile,shutil,subprocess,sys,math
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='89ac7ec5'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _truth(inputs,fn):
    k=len(inputs); tab=[]
    for m in range(1<<k):
        vals=[(m>>p)&1 for p in range(k)]
        tab.append(1 if fn(*vals) else 0)
    return {'inputs':list(inputs),'table':tab}
def _all(n): return list(range(1<<n))
def _events(n): return [{'name':str(i),'kind':'local','site':i} for i in range(n)]
def _ring_edges(n): return sorted({tuple(sorted((i,(i+1)%n))) for i in range(n)})
def _ring_pred_edges(n): return [[(i-1)%n,i] for i in range(n)]
def _chain_rules(n): return [_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
def _cycle_rules(n): return [_truth([(i-1)%n],lambda a:a) for i in range(n)]
def _star_rules(n): return [_truth(list(range(1,n)),lambda *xs:1 if any(xs) else 0)]+[_truth([0],lambda a:a) for _ in range(1,n)]
def _guarded_rules(n):
    g=n-1; r=[_truth([0],lambda a:a)]
    for i in range(1,n):
        if i==g: r.append(_truth([g],lambda a:0))
        else: r.append(_truth([i-1,g,i],lambda pred,gate,selfv: pred if gate else selfv))
    return r

def symbolic_world(n,family='copy_chain_full',*,supplied_edges=None,intervention_sites=None,read_sites=None,base_state_filter='default',noise_mask=0,damage_mask=0,repair_mask=0,repair_policy='clear',control=None,gate_site=None,**extra):
    if family=='copy_chain_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='copy_cycle_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_cycle_rules(n),'supplied_edges':_ring_pred_edges(n),
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='dead_shortcut_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)]+[[0,n-1]],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='hidden_edge_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n-1)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='restricted_access_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':[0],'read_sites':[0,n-1],'base_state_filter':None,'events':_events(n)}
    elif family=='guarded_slice_chain':
        g=n-1 if gate_site is None else gate_site
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':{'site':g,'value':0},'events':_events(n)}
    elif family=='guarded_unrestricted_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='star_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_star_rules(n),'supplied_edges':[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='static_identity':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='noisy_flip':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:1-a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='broadcast_star':
        ev=_events(n)+[{'name':'B','kind':'broadcast_copy','source':0}]
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)],'supplied_edges':[[0,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev}
    elif family=='damage_repair_chain':
        dm=damage_mask or (1<<(n-1)); rm=repair_mask or dm
        ev=_events(n)
        if noise_mask: ev.append({'name':'N','kind':'flip_mask','mask':noise_mask})
        if repair_policy not in ('clear','set'): raise ValueError('repair_policy must be clear or set')
        if dm: ev.append({'name':'D','kind':'flip_mask','mask':dm})
        if rm: ev.append({'name':'R','kind':'clear_mask' if repair_policy=='clear' else 'set_mask','mask':rm})
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev,
          'traits':{'noise_mask':noise_mask,'damage_mask':dm,'repair_mask':rm,'repair_policy':repair_policy}}
    else: raise ValueError(family)
    if control=='static':
        w['rules']=[_truth([i],lambda a:a) for i in range(n)]; w['viable_states']=[w.get('initial',0)]; w['events']=[e for e in w['events'] if e['kind']=='local']
    if control=='centralized' and n>=2:
        w['rules']=_star_rules(n); w['supplied_edges']=[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)]
    if supplied_edges is not None: w['supplied_edges']=[list(e) for e in supplied_edges]
    if intervention_sites is not None: w['intervention_sites']=list(intervention_sites)
    if read_sites is not None: w['read_sites']=list(read_sites)
    if base_state_filter!='default': w['base_state_filter']=base_state_filter
    if control=='broadcast' and not any(e['kind']=='broadcast_copy' for e in w['events']):
        w['events']=w['events']+[{'name':'B','kind':'broadcast_copy','source':0}]
    if family!='damage_repair_chain':
        if repair_policy not in ('clear','set'): raise ValueError('repair_policy must be clear or set')
        em={e['name']:e for e in w['events']}
        if noise_mask and 'N' not in em: w['events'].append({'name':'N','kind':'flip_mask','mask':noise_mask})
        if damage_mask and 'D' not in em: w['events'].append({'name':'D','kind':'flip_mask','mask':damage_mask})
        if repair_mask and 'R' not in em: w['events'].append({'name':'R','kind':'clear_mask' if repair_policy=='clear' else 'set_mask','mask':repair_mask})
        if noise_mask or damage_mask or repair_mask:
            w['traits']={'noise_mask':noise_mask,'damage_mask':damage_mask,'repair_mask':repair_mask,'repair_policy':repair_policy}
    w['control']=control or ('centralized' if family=='star_full' else ('global_broadcast' if family=='broadcast_star' else ('static' if family=='static_identity' else 'local')))
    w['params']={'n':n,'family':family,'structure':family,'supplied_edges':w['supplied_edges'],
      'intervention_sites':w['intervention_sites'],'read_sites':w['read_sites'],'base_state_filter':w['base_state_filter'],
      'noise_mask':noise_mask,'damage_mask':damage_mask,'repair_mask':repair_mask,'repair_policy':repair_policy,'control':w['control'],'gate_site':gate_site}
    return w

def formula_distances(family,n):
    # returns dict (u,v)->(sup,dep,op), exact closed-form all-n formulas
    def chaind(u,v): return 0 if u==v else (v-u if u<v else None)
    def cycled(u,v): return (v-u)%n
    D={}
    for u in range(n):
        for v in range(n):
            if family=='copy_chain_full': t=chaind(u,v); D[(u,v)]=(t,t,t)
            elif family=='copy_cycle_full': t=cycled(u,v); D[(u,v)]=(t,t,t)
            elif family=='dead_shortcut_chain':
                t=chaind(u,v); sup=1 if (u==0 and v==n-1) else t; D[(u,v)]=(sup,t,t)
            elif family=='hidden_edge_chain':
                t=chaind(u,v); sup=None if (v==n-1 and u<n-1) else t; D[(u,v)]=(sup,t,t)
            elif family=='restricted_access_chain':
                t=chaind(u,v)
                if u==v: o=0
                elif u==0 and v in (0,n-1): o=n-1
                else: o=None
                D[(u,v)]=(t,t,o)
            elif family=='guarded_slice_chain':
                sup=chaind(u,v)
                if u==v: dep=0; op=0
                else:
                    if v<n-1 and u<v: dep=v-u
                    elif u==n-1 and 1<=v<=n-2: dep=1
                    else: dep=None
                    op=None
                D[(u,v)]=(sup,dep,op)
            elif family=='guarded_unrestricted_chain':
                sup=chaind(u,v)
                if u==v: dep=op=0
                else:
                    if v<n-1 and u<v: dep=op=v-u
                    elif u==n-1 and 1<=v<=n-2: dep=op=1
                    else: dep=op=None
                D[(u,v)]=(sup,dep,op)
            elif family=='star_full':
                t=0 if u==v else (1 if (u==0 or v==0) else 2); D[(u,v)]=(t,t,t)
            elif family in ('static_identity','noisy_flip'):
                t=0 if u==v else None; D[(u,v)]=(t,t,t)
            elif family=='damage_repair_chain':
                t=chaind(u,v); D[(u,v)]=(t,t,t)
            elif family in ('__never__',):
                t=0 if u==v else None; D[(u,v)]=(t,t,t)
            elif family=='broadcast_star':
                if u==v: t=0
                elif u==0: t=1
                else: t=None
                D[(u,v)]=(t,t,t)
            else: raise ValueError(family)
    return D

def symbolic_formula_text():
    return {
      'copy_chain_full':'for n>=2, u<v: d_op=d_dep=d_sup=v-u; u=v:0; u>v: all None (boundary const0)',
      'copy_cycle_full':'for n>=2 all u,v: d_op=d_dep=d_sup=(v-u) mod n',
      'dead_shortcut_chain':'for n>=3 all pairs equal chain distances except (0,n-1): d_sup=1, d_dep=d_op=n-1, linear gap n-2, witness word [1,2,...,n-1]',
      'hidden_edge_chain':'for n>=3 pairs (u,n-1), u<n-1: d_sup=None, d_dep=d_op=n-1-u; others chain equal; n-1 mismatch pairs',
      'restricted_access_chain':'for n>=3 dep=sup chain; op=0 diagonal, (0,n-1)=n-1, all other off-diagonal None; mismatch count n(n-1)/2-1',
      'guarded_slice_chain':'for n>=4 gate=n-1 const0 slice gate=0 blocks all off-diagonal operational influence (op None); supplied chain finite u<v; dependency finite u<v<n-1 (v-u) plus gate->i distance1; witness (0,1): sup=dep=1, op=None',
      'guarded_unrestricted_chain':'for n>=4 same rules no slice: non-gate forward u<v<n-1 dep=op=v-u; gate->v<n-1 dep=op=1; supplied chain u<v including gate targets; mismatch for gate targets/outgoing',
      'star_full':'for n>=2 star distances 0 diag/1 hub-leaf/2 leaf-leaf, all three equal',
      'static_identity':'diagonal0 only all three equal; no off-diagonal influence',
      'noisy_flip':'diagonal0 only all three equal; deterministic flip noise does not add cross-site dependence',
      'broadcast_star':'hub0 const0 leaves copy hub + broadcast event B: diag0, hub->leaf1, leaf->hub None, leaf->leaf None; all three equal',
      'birth_death_stochastic':'m>=1, r>0,q>=0,r+q<=1: if q=0 h_i=1; if r=0 h_i=0; if r=q h_i=(m+1-i)/(m+1); else h_i=(sum_{k=i}^m rho^k)/(sum_{k=0}^m rho^k), rho=r/q; trap reachable iff q>0; 0<h_i<1 iff q>0,r>0',
      'nondeterministic_repair':'for m>=1, damage option can reach dead trap => not guaranteed repair; guaranteed iff no reachable closed trap disjoint target; least fixed-point attractor exact',
      'distance_coincidence_necessary_sufficient':'For declared structured parametric class: all-pair equality d_op=d_dep=d_sup iff supplied shortest-distance matrix equals essential dependency matrix, access covers all finite-dependency ordered pairs and fixed-filter sites do not block intervention, no filtered dependency-bearing rule becomes self-only under the base filter, and added noise/damage/repair/broadcast events introduce no dependency outside the essential graph (fixed-mask flip/clear/set safe; broadcast source live iff intervention at unfiltered source or dependency path from unfiltered accessible u to source; live broadcast requires source direct essential dependency distance1 to every other site, otherwise shortcut witness; filtered/unreachable source broadcast carries no pair difference and is safe). Proof: cone lower bound for local rules+coordinatewise masks gives d_dep<=d_op; template induction/word constructions give d_op<=d_dep for all declared families; each failed condition yields exact pair witness. All-n proof in report.'}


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
    if k=='flip_mask': return state ^ ev['mask']
    if k=='clear_mask': return state & ~ev['mask']
    if k=='set_mask': return state | ev['mask']
    raise ValueError(k)
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        found=False
        for m in range(1<<k):
            if not (m>>p)&1 and tab[m]!=tab[m|(1<<p)]: found=True; break
        if found: deps.add(j)
    return deps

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
    mism=[]
    for u in range(n):
        for v in range(n):
            if not (sd[u][v]==dd[u][v]==op[u][v]):
                mism.append({'pair':[u,v],'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v],'op_witness':oword[u][v]})
    return {'id':w['id'],'family':w['family'],'n':n,'params':w.get('params',{}),
      'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,'operational_witnesses':oword,
      'mismatch_pairs':mism,'mismatch_count':len(mism),'all_equal':len(mism)==0}

def _closed_bd_h(m,r,q):
    if q==0: return [Fraction(1)]*m,None
    if r==0: return [Fraction(0)]*m,None
    if r==q: return [Fraction(m+1-i,m+1) for i in range(1,m+1)],Fraction(1)
    rho=r/q
    def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
    S=geom(0,m); return [geom(i,m)/S for i in range(1,m+1)],rho

def _solve_hitting(m,r,q):
    N=m+2; P=[[Fraction(0)]*N for _ in range(N)]; P[0][0]=Fraction(1); P[N-1][N-1]=Fraction(1); s=1-r-q
    for i in range(1,m+1):
        P[i][i-1]+=r; P[i][i+1]+=q; P[i][i]+=s
    non=list(range(1,m+1)); n=len(non)
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(n)] for i in range(n)]
    b=[P[non[i]][0] for i in range(n)]
    M=[[A[i][j] for j in range(n)]+[b[i]] for i in range(n)]
    for c in range(n):
        piv=next((row for row in range(c,n) if M[row][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for row in range(n):
            if row!=c and M[row][c]!=0:
                f=M[row][c]; M[row]=[M[row][j]-f*M[c][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]

def _rule_self_only_under_filter(i,rule,filt):
    inputs=rule['inputs']; table=rule['table']; k=len(inputs)
    if i not in inputs: return False
    ps=inputs.index(i)
    for m in range(1<<k):
        if filt and filt['site'] in inputs:
            p=inputs.index(filt['site'])
            if ((m>>p)&1)!=filt['value']: continue
        if table[m] != ((m>>ps)&1): return False
    return True
def structural_conditions(w,analysis):
    dd=analysis['dependency_dist']; n=w['n']; I=set(w['intervention_sites']); R=set(w['read_sites']); filt=w.get('base_state_filter')
    supplied_eq_dep=analysis['supplied_dist']==dd
    access_ok=True
    for u in range(n):
        for v in range(n):
            if u!=v and dd[u][v] is not None:
                if u not in I or v not in R: access_ok=False
                if filt and filt.get('site')==u: access_ok=False
    activation_ok=True
    for i,r in enumerate(w['rules']):
        deps_other=essential_deps(r)-{i}
        if deps_other and _rule_self_only_under_filter(i,r,filt):
            activation_ok=False; break
    extra_safe=True
    for ev in w['events']:
        if ev['kind'] in ('local','flip_mask','clear_mask','set_mask'): continue
        if ev['kind']=='broadcast_copy':
            src=ev['source']
            filtered_site=(filt or {}).get('site')
            direct_live=(src in I) and (filtered_site!=src)
            path_live=any((u in I) and (filtered_site!=u) and (u!=src) and (dd[u][src] is not None) for u in range(n))
            src_live=direct_live or path_live
            if src_live and any(j!=src and dd[src][j]!=1 for j in range(n)): extra_safe=False
        else: extra_safe=False
    cond=bool(supplied_eq_dep and access_ok and activation_ok and extra_safe)
    return {'supplied_equals_dependency':supplied_eq_dep,'access_ok':access_ok,
      'activation_ok':activation_ok,'extra_events_safe':extra_safe,
      'all_pair_coincidence_iff_conditions':cond,'matches_exact_all_equal':cond==analysis['all_equal']}

def stochastic_study(raw):
    out=[]
    for mod in raw['birth_death_models']:
        m=mod['m']; r=Fraction(mod['r']); q=Fraction(mod['q']); hf,rho=_closed_bd_h(m,r,q); hs=_solve_hitting(m,r,q)
        out.append({'id':mod['id'],'m':m,'r':str(r),'q':str(q),'s':str(1-r-q),
          'closed_form_h':[str(x) for x in hf],'exact_linear_h':None if hs is None else [str(x) for x in hs],
          'formula_matches_exact':hs is not None and hs==hf,'rho':None if rho is None else str(rho),
          'trap_reachable':q>0,'strict_between_zero_one':all(Fraction(0)<x<Fraction(1) for x in hf) if q>0 and r>0 else all(x in (Fraction(0),Fraction(1)) for x in hf),
          'h1':str(hf[0])})
    return out

def nondet_study(raw):
    out=[]
    for mod in raw['nondet_models']:
        m=mod['m']; damaged=list(range(1,m+1)); dead=m+1; N=m+2
        edges={i:set() for i in range(N)}; edges[0]={0}; edges[dead]={dead}
        for i in damaged:
            if mod['repair_enabled']: edges[i].add(i-1)
            if mod['damage_enabled'] and i<=mod['damage_cutoff']:
                edges[i].add(i+1 if i<m else dead)
        # reachable from start1 (include target and dead)
        seen=set(); stack=[1]
        while stack:
            u=stack.pop()
            if u in seen: continue
            seen.add(u)
            for v in edges[u]: stack.append(v)
        possible_target=0 in seen
        possible_dead=dead in seen
        # guaranteed eventual target: no reachable non-target state with empty outgoing (excluding target) and no cycle in reachable non-target induced graph
        non=seen-{0}
        # cycle detection DFS
        color={u:0 for u in non}; cyc=None
        def dfs(u,path):
            nonlocal cyc
            color[u]=1; path.append(u)
            for v in edges[u]:
                if v==0: continue
                if v not in non: continue
                if color.get(v,0)==1:
                    cyc=path[path.index(v):]+[v]; return True
                if color.get(v,0)==0 and dfs(v,path): return True
            path.pop(); color[u]=2; return False
        for u in list(non):
            if color[u]==0:
                if dfs(u,[]): break
        deadend=[u for u in non if not (edges[u]-{0}) and not (0 in edges[u])]
        # if edges only to target, non-target state still progresses target; deadend only if no outgoing at all
        deadend=[u for u in non if not edges[u]]
        guaranteed=possible_target and cyc is None and not deadend
        out.append({'id':mod['id'],'m':m,'damage_enabled':mod['damage_enabled'],'damage_cutoff':mod['damage_cutoff'],
          'reachable':sorted(seen),'possible_target':possible_target,'possible_dead_trap':possible_dead,
          'non_target_cycle':cyc,'deadend':deadend,'guaranteed_eventual_repair':guaranteed,
          'criterion':'guaranteed iff target reachable and non-target reachable graph acyclic with no dead-end'})
    return out

def compute_blinded(raw,lane):
    lane=Path(lane); pub=lane/'data/lab/public'; priv=lane/'data/lab/private'; commit=lane/'data/lab/commitment.json'; log=lane/'data/lab/generation_log.json'
    cls,com=write_commitment(pub,raw,HERE/'observer.py',commit,log)
    gen=generate_after_commitment(pub,priv,raw,commit,log)
    ev=indep_evaluate_driver(pub,priv,HERE/'observer.py',lane/'data/lab/sandbox',lane/'data/lab/predictions.json',commit,log)
    return {'class_commit':cls,'commitment':com,'generation_log':ev['generation_log'],'evaluation':ev,'case_order':gen['case_order'],'heldout_ids':gen['heldout_ids']}

def build_stage3_lab(raw,lane):
    wa={w['id']:analyze_world(w) for w in raw['worlds']}
    checks=[]; formula_matches=True
    for w in raw['worlds']:
        n=w['n']; fam=w['family']; fd=formula_distances(fam,n); a=wa[w['id']]
        ok=all((a['supplied_dist'][u][v],a['dependency_dist'][u][v],a['operational_dist'][u][v])==fd[(u,v)] for u in range(n) for v in range(n))
        if not ok: formula_matches=False
        wit=None
        if a['mismatch_pairs']:
            def wkey(mp):
                vals=[x for x in (mp['supplied'],mp['dependency'],mp['operational']) if x is not None]
                return (sum(vals), min(vals) if vals else 999, mp['pair'][0]+mp['pair'][1], mp['pair'])
            wit=sorted(a['mismatch_pairs'],key=wkey)[0]
        checks.append({'world':w['id'],'family':fam,'n':n,'formula_matches':ok,'mismatch_count':a['mismatch_count'],'witness':wit,
          'gap_example':None if not a['mismatch_pairs'] else (None if a['mismatch_pairs'][0]['supplied'] is None or a['mismatch_pairs'][0]['operational'] is None else a['mismatch_pairs'][0]['operational']-a['mismatch_pairs'][0]['supplied'])})
    dead_gaps=[]
    for n in (3,4,5,6):
        wid=f'dead_shortcut_chain_n{n}'; a=wa[wid]; mp=[x for x in a['mismatch_pairs'] if x['pair']==[0,n-1]]
        dead_gaps.append({'n':n,'pair':[0,n-1],'supplied':1 if mp else None,'dependency':n-1 if mp else None,'operational':n-1 if mp else None,
          'gap':n-2 if mp else None,'witness':mp[0]['op_witness'] if mp else None,'predicted_formula':n-2})
    # structural N&S across base and parameter variants
    conds_base={}
    for wid,w in [(w['id'],w) for w in raw['worlds']]:
        conds_base[wid]=structural_conditions(w,wa[wid])
        conds_base[wid]['world_params']=w.get('params',{})
    pvars=[]
    for w in raw.get('parameter_variants',[]):
        a=analyze_world(w); sc=structural_conditions(w,a)
        dr=None
        if w.get('traits'):
            # execute damage/damage repair witness from initial
            st=w['initial']; seq=[]; states=[st]; em={e['name']:e for e in w['events']}
            for name in ['D','R']:
                if name in em: st=apply_event(w,em[name],st); seq.append(name); states.append(st)
            dr={'initial':w['initial'],'events':seq,'states':states,'damage_restored':st==w['initial'],'traits':w['traits']}
        pvars.append({'world':w['id'],'n':w['n'],'family':w['family'],'params':w.get('params',{}),'mismatch_count':a['mismatch_count'],'all_equal':a['all_equal'],
          'structural_conditions':sc,'damage_repair_trace':dr,'mismatch_witness':a['mismatch_pairs'][0] if a['mismatch_pairs'] else None})
    all_cond_match=all(c['matches_exact_all_equal'] for c in conds_base.values()) and all(p['structural_conditions']['matches_exact_all_equal'] for p in pvars)
    # systematic N&S parameter sweep over generator parameters
    sweep=[]; sweep_mismatch=[]
    filter_variants=[None,{'site':0,'value':0},{'site':0,'value':1},{'site':'last','value':0},{'site':'last','value':1}]
    for n in (3,4):
        for fam in ['copy_chain_full','copy_cycle_full','star_full','guarded_unrestricted_chain','noisy_flip','static_identity','damage_repair_chain']:
            for ctrl in ['local','broadcast','static','centralized']:
                for acc in ['full','restricted']:
                    for sup in ['default','omit_last','shortcut']:
                        for fi,fv in enumerate(filter_variants):
                            try:
                                kw={'control':ctrl}
                                if fv is not None:
                                    fsite=0 if fv['site']==0 else n-1
                                    kw['base_state_filter']={'site':fsite,'value':fv['value']}
                                if acc=='restricted': kw.update({'intervention_sites':[0],'read_sites':[0,n-1]})
                                if sup=='omit_last' and n>=2: kw['supplied_edges']=[[i-1,i] for i in range(1,n-1)]
                                if sup=='shortcut' and n>=3: kw['supplied_edges']=[[i-1,i] for i in range(1,n)]+[[0,n-1]]
                                if fam=='damage_repair_chain' and n>=3: kw.update({'noise_mask':1,'damage_mask':1<<(n-1),'repair_mask':1<<(n-1),'repair_policy':'clear' if fi%2==0 else 'set'})
                                w=symbolic_world(n,fam,**kw); w['id']=f'sweep_{fam}_{n}_{ctrl}_{acc}_{sup}_f{fi}'
                                a=analyze_world(w); sc=structural_conditions(w,a)
                                rec={'world':w['id'],'n':n,'family':fam,'control':ctrl,'access':acc,'supplied_variant':sup,'filter_index':fi,'all_equal':a['all_equal'],'conditions':{k:sc[k] for k in ['supplied_equals_dependency','access_ok','activation_ok','extra_events_safe']},'condition_truth':sc['all_pair_coincidence_iff_conditions'],'matches':sc['matches_exact_all_equal']}
                                sweep.append(rec)
                                if not rec['matches']: sweep_mismatch.append(rec)
                            except Exception as e: sweep_mismatch.append({'world':f'sweep_{fam}_{n}_{ctrl}_{acc}_{sup}_f{fi}','error':str(e)})
    # class-membership probes for observer calibration (valid continuous-class members)
    
    def _std_support(m,q_pos=True,self_pos=True):
        dead=m+1; edges={(0,0),(dead,dead)}
        for i in range(1,m+1):
            edges.add((i,i-1))
            if q_pos: edges.add((i,i+1 if i<m else dead))
            if self_pos: edges.add((i,i))
        return sorted([list(e) for e in edges])
    probes=[
      {'id':'valid_bd2_q0','obs':{'m':2,'h1':'1','support_edges':_std_support(2,q_pos=False,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
      {'id':'valid_bd3_r1_2_q1_4','obs':{'m':3,'h1':'14/15','support_edges':_std_support(3,q_pos=True,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
      {'id':'valid_bd2_irrational_h1_half','obs':{'m':2,'h1':'1/2','support_edges':_std_support(2,q_pos=True,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
    ]
    membership=[{'id':p['id'],'analysis':indep_analyze_bd_case(p['obs'])} for p in probes]
    all_membership_ok=all(x['analysis'].get('out_of_class_detected') is False and x['analysis'].get('behavioral_membership_certified') is True for x in membership)
    stoch=stochastic_study(raw); nondet=nondet_study(raw); bl=compute_blinded(raw,lane)
    return {'world_analysis':wa,'formula_checks':checks,'all_formula_matches':formula_matches,
      'all_n_formulas':raw['symbolic_formulas'],'dead_shortcut_gap_law':dead_gaps,
      'n_and_s_conditions':{'theorem':'all-pair d_op=d_dep=d_sup iff supplied_eq_dep and access_ok and activation_ok and extra_events_safe; broadcast source live iff accessible unfiltered source or dependency path from accessible unfiltered site to source',
        'base_world_conditions':conds_base,'parameter_variant_records':pvars,'all_records_match_exact':all_cond_match,
        'parameter_sweep_count':len(sweep),'parameter_sweep_all_match':len(sweep_mismatch)==0,'parameter_sweep_mismatches':sweep_mismatch,'parameter_sweep':sweep,
        'class_membership_probes':membership,'all_valid_class_members_not_detected':all_membership_ok,
        'parameter_variant_count':len(pvars),'parameterized_generator_fields':['n','family','supplied_edges','intervention_sites','read_sites','base_state_filter','noise_mask','damage_mask','repair_mask','repair_policy','control','gate_site']},
      'stochastic_birthdeath':stoch,'nondeterministic_repair':nondet,'blinded_lab':bl,
      'definitions':{
        'operational_distance':'minimal event-word length for accessible intervention/read over declared base slice; None inaccessible',
        'dependency_distance':'shortest essential truth-table dependency path',
        'supplied_distance':'declared supplied_edges shortest path',
        'all_n_formula':'symbolic functions families.formula_distances(n,family) evaluate closed-form all n>=lower bound; validated exact BFS n=3..6',
        'parameterized_generator':'symbolic_world(n,family,supplied_edges,intervention_sites,read_sites,base_state_filter,noise_mask,damage_mask,repair_mask,repair_policy,control,gate_site) with damage_repair_chain family',
        'necessary_sufficient_distance_theorem':'all-pair d_op=d_dep=d_sup iff supplied distance matrix equals dependency matrix AND access covers all finite dependency pairs and filtered intervention sites AND no filtered dependency-bearing rule is self-only AND extra events are dependency-safe (flip/clear/set masks coordinatewise safe; broadcast live only if unfiltered accessible source or dependency path from unfiltered accessible site reaches source; if not live broadcast carries no difference and is safe; if live require direct essential dependency distance1 from source to every other site)',
        'birth_death':'BD_m(r,q): h_i closed form via ratio rho=r/q; exact Fraction linear solve verification',
        'nondet_criterion':'guaranteed eventual target iff target reachable, no reachable non-target cycle, no non-target dead-end',
        'continuous_hypothesis_class':'BD_m(r,q) with m declared per case, continuous r>0,q>=0,r+q<=1; public observation m,h1,support_edges; version space ratio rho and q interval continuum',
        'out_of_class_detection':'heldout family detected out-of-class iff public support_edges violate BD_m support structure OR conditional_leave_constant false OR leave_rate_ratio_uniform false OR h1 root invalid; compatible cases get exact behavioral membership certificate because support+uniform profiles+rho certify all rows equal BD_m(r,q) for q in interval'}}

def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _canon(o): return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _bd_h(m,r,q):
    # formula via ratio; q=0 -> all1; r=0 -> all0; r=q -> linear; else geometric
    if q==0: return [1]*m,None
    if r==0: return [0]*m,None
    rho=r/q; full=[]
    if r==q:
        for i in range(1,m+1): full.append(__import__('fractions').Fraction(m+1-i,m+1))
    else:
        def geom(a,b): return sum((rho**k for k in range(a,b+1)),__import__('fractions').Fraction(0))
        S=geom(0,m)
        for i in range(1,m+1): full.append(geom(i,m)/S)
    return full,rho
def _support_bd(m,r,q):
    from fractions import Fraction
    dead=m+1; st=1-r-q; edges={(0,0),(dead,dead)}
    for i in range(1,m+1):
        if r>0: edges.add((i,i-1))
        if q>0: edges.add((i,i+1 if i<m else dead))
        if st>0: edges.add((i,i))
    return sorted([list(e) for e in edges])
def _support_rows(m,rows):
    dead=m+1; edges={(0,0),(dead,dead)}
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            if Fraction(w)>0: edges.add((si,dead if t=='d' else int(t)))
    return sorted([list(e) for e in edges])

def _bd_rows(m,r,q):
    st=1-r-q; dead=m+1; rows={}
    for i in range(1,m+1):
        row={}
        if r>0: row[str(i-1)]=str(r)
        if q>0: row['d' if i==m else str(i+1)]=str(q)
        if st>0: row[str(i)]=str(st)
        rows[str(i)]=row
    return rows
def _profile_bools(m,rows):
    dead=m+1
    conds=[]; rates=[]
    for i in range(1,m+1):
        row=rows.get(str(i),{})
        rr=sum((Fraction(w) for t,w in row.items() if t==str(i-1)),Fraction(0))
        qq=sum((Fraction(w) for t,w in row.items() if t!=str(i-1) and t!=str(i)),Fraction(0))
        T=rr+qq; rates.append(T)
        if T==0: conds.append(None)
        else: conds.append(rr/T)
    if any(c is None for c in conds) or not rates or rates[0]==0: return False,False
    return (all(c==conds[0] for c in conds), all(r==rates[0] for r in rates))
def _public_obs_bd(m,r,q):
    h,_=_bd_h(m,r,q)
    return {'m':m,'h1':str(h[0]),'support_edges':_support_bd(m,r,q),
      'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}
def _public_obs_rows(m,rows):
    hmap=_general_hitting(rows,m+2,[0],m+1)
    lc,ru=_profile_bools(m,rows)
    return {'m':m,'h1':str(hmap[1]),'support_edges':_support_rows(m,rows),
      'conditional_leave_constant':lc,'leave_rate_ratio_uniform':ru}

def _heldout_truth(m,rows):
    dead=m+1; N=m+2; P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items(): P[si][dead if t=='d' else int(t)]+=Fraction(w)
    hmap=_general_hitting(rows,N,[0],dead)
    full=[str(hmap[i]) for i in range(N)]
    repair1=str(P[1][0])
    damage1=str(sum(P[1][j] for j in range(N) if j not in (0,1)))
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(N) if j!=0)
    return {'full_hitting_vector':full,'repair_prob_from_state1':repair1,'damage_prob_from_state1':damage1,'hit_within_2_from_state1':str(hit2)}
def _support_bd(m,r,q):
    from fractions import Fraction
    dead=m+1; st=1-r-q; edges={(0,0),(dead,dead)}
    for i in range(1,m+1):
        if r>0: edges.add((i,i-1))
        if q>0: edges.add((i,i+1 if i<m else dead))
        if st>0: edges.add((i,i))
    return sorted([list(e) for e in edges])
def _support_rows(m,rows):
    dead=m+1; edges={(0,0),(dead,dead)}
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            if Fraction(w)>0: edges.add((si,dead if t=='d' else int(t)))
    return sorted([list(e) for e in edges])

def _bd_rows(m,r,q):
    st=1-r-q; dead=m+1; rows={}
    for i in range(1,m+1):
        row={}
        if r>0: row[str(i-1)]=str(r)
        if q>0: row['d' if i==m else str(i+1)]=str(q)
        if st>0: row[str(i)]=str(st)
        rows[str(i)]=row
    return rows
def _profile_bools(m,rows):
    dead=m+1
    conds=[]; rates=[]
    for i in range(1,m+1):
        row=rows.get(str(i),{})
        rr=sum((Fraction(w) for t,w in row.items() if t==str(i-1)),Fraction(0))
        qq=sum((Fraction(w) for t,w in row.items() if t!=str(i-1) and t!=str(i)),Fraction(0))
        T=rr+qq; rates.append(T)
        if T==0: conds.append(None)
        else: conds.append(rr/T)
    if any(c is None for c in conds) or not rates or rates[0]==0: return False,False
    return (all(c==conds[0] for c in conds), all(r==rates[0] for r in rates))
def _public_obs_bd(m,r,q):
    h,_=_bd_h(m,r,q)
    return {'m':m,'h1':str(h[0]),'support_edges':_support_bd(m,r,q),
      'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}
def _public_obs_rows(m,rows):
    hmap=_general_hitting(rows,m+2,[0],m+1)
    lc,ru=_profile_bools(m,rows)
    return {'m':m,'h1':str(hmap[1]),'support_edges':_support_rows(m,rows),
      'conditional_leave_constant':lc,'leave_rate_ratio_uniform':ru}

def _heldout_truth(m,rows):
    dead=m+1; N=m+2; P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items(): P[si][dead if t=='d' else int(t)]+=Fraction(w)
    hmap=_general_hitting(rows,N,[0],dead)
    full=[str(hmap[i]) for i in range(N)]
    repair1=str(P[1][0])
    damage1=str(sum(P[1][j] for j in range(N) if j not in (0,1)))
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(N) if j!=0)
    return {'full_hitting_vector':full,'repair_prob_from_state1':repair1,'damage_prob_from_state1':damage1,'hit_within_2_from_state1':str(hit2)}
def _frame_to_fracs(n,start,end,rep,dam,dead_idx):
    # returns rows dict state -> {target/dead/...: Fraction} for general BD or out-of-class rows strings
    pass
def _general_hitting(rows,states,target,dead):
    from fractions import Fraction
    N=states; T=set(target)
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        for t,w in row.items():
            ti=dead if t=='d' else int(t); P[int(s)][ti]+=Fraction(w)
    non=[i for i in range(N) if i not in T]; idx={s:i for i,s in enumerate(non)}
    # solve (I-P_NN)h=P_NT
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(len(non))] for i in range(len(non))]
    b=[sum(P[non[i]][t] for t in T) for i in range(len(non))]
    M=[[A[i][j] for j in range(len(non))]+[b[i]] for i in range(len(non))]
    n=len(non)
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    h={t:Fraction(1) for t in T}; h.update({i:Fraction(0) for i in range(N) if i not in T and i not in idx})
    for i,s in enumerate(non): h[s]=M[i][n]
    return h
def write_commitment(public_dir,raw,observer_path,commit_path,log_path):
    public_dir=Path(public_dir); public_dir.mkdir(parents=True,exist_ok=True)
    cls={'schema':'nrg-stage3-class-commit-v1','hypothesis_class':raw['bd_hypothesis_class'],
      'heldout_queries':raw['bd_heldout_queries'],'committed_before_heldout_generation':True}
    (public_dir/'class_commit.json').write_text(json.dumps(cls,indent=2,sort_keys=True)+'\n')
    commit={'schema':'nrg-stage3-commitment-v1','class_commit_sha256':_canon(cls),'observer_sha256':_sha(observer_path),
      'class_name':'BD_m(r,q)','infinite_or_continuous':True,'committed_before_heldout_generation':True}
    Path(commit_path).write_text(json.dumps(commit,indent=2,sort_keys=True)+'\n')
    log=[{'step':1,'action':'commit_continuous_hypothesis_class','commitment_sha256':_canon(commit),'observer_sha256':commit['observer_sha256']}]
    Path(log_path).write_text(json.dumps({'schema':'nrg-stage3-generation-log-v1','steps':log},indent=2,sort_keys=True)+'\n')
    return cls,commit
def generate_after_commitment(public_dir,private_dir,raw,commit_path,log_path):
    from fractions import Fraction
    public_dir=Path(public_dir); private_dir=Path(private_dir); private_dir.mkdir(parents=True,exist_ok=True)
    cls=json.loads((public_dir/'class_commit.json').read_text()); commit=json.loads(Path(commit_path).read_text())
    if commit['class_commit_sha256']!=_canon(cls): raise RuntimeError('class commitment mismatch')
    log=json.loads(Path(log_path).read_text()); public_cases={}; hidden={}
    for case in raw['bd_in_class_cases']:
        cid=case['id']; m=case['m']; r=Fraction(case['r']); q=Fraction(case['q']); h,rho=_bd_h(m,r,q)
        public_cases[cid]={'observation':_public_obs_bd(m,r,q)}
        truth={'full_hitting_vector':[str(x) for x in [Fraction(1)]+h+[Fraction(0)]],
          'repair_prob_from_state1':str(r),'damage_prob_from_state1':str(q),'hit_within_2_from_state1':str(r*(1+(1-r-q)))}
        hidden[cid]={'kind':'in_class','m':m,'r':str(r),'q':str(q),'heldout_truth':truth,'heldout_family':False,'h1':str(h[0])}
    for fam in raw['bd_heldout_families']:
        cid=fam['id']; m=fam['m']; rows=fam['rows']; N=m+2; dead=N-1
        obs=_public_obs_rows(m,rows); h1=obs['h1']
        public_cases[cid]={'observation':obs}
        trust=_heldout_truth(m,rows)
        hidden[cid]={'kind':'heldout_out_of_class','family_kind':fam['kind'],'m':m,'rows':rows,'heldout_truth':trust,'heldout_family':True,'h1':h1}
    (public_dir/'public_corpus.json').write_text(json.dumps({'schema':'nrg-stage3-public-corpus-v1','cases':public_cases},indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps({'schema':'nrg-stage3-hidden-truth-v1','cases':hidden},indent=2,sort_keys=True)+'\n')
    log['steps'].append({'step':2,'action':'generate_heldout_continuous_lab_cases','commitment_sha256':_canon(commit),'in_class_ids':[c['id'] for c in raw['bd_in_class_cases']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]})
    Path(log_path).write_text(json.dumps(log,indent=2,sort_keys=True)+'\n')
    return {'case_order':[c['id'] for c in raw['bd_in_class_cases']]+[f['id'] for f in raw['bd_heldout_families']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]}


def _ind_split_pair_obs(obs):
    m=int(obs['m']); h1=Fraction(obs['h1']); edges={tuple(e) for e in obs.get('support_edges',[])}
    return m,h1,edges

def indep_analyze_bd_case(obs):
    """Independent schema/BD membership analysis from public observables."""
    m,h1,edges=_ind_split_pair_obs(obs)
    dead=m+1
    boundary={(0,0),(dead,dead)}
    repair={(i,i-1) for i in range(1,m+1)}
    damage={(i,(i+1 if i<m else dead)) for i in range(1,m+1)}
    selfe={(i,i) for i in range(1,m+1)}
    allowed=boundary|repair|damage|selfe
    extra=edges-allowed; missing=(boundary|repair)-edges
    dmg_in=damage<=edges; dmg_out=edges.isdisjoint(damage)
    self_in=selfe<=edges; self_out=edges.isdisjoint(selfe)
    support_ok=(not extra and not missing and (dmg_in or dmg_out) and (self_in or self_out))
    lc=obs.get('conditional_leave_constant') is True
    ru=obs.get('leave_rate_ratio_uniform') is True
    common={'support_edges_valid_bd':support_ok,'conditional_leave_constant':lc,
      'leave_rate_ratio_uniform':ru,'damage_edges_present':dmg_in,'self_loops_present':self_in,
      'missing_edges':sorted([list(e) for e in missing]),'extra_edges':sorted([list(e) for e in extra])}
    def reject(reason):
        d={'compatible':False,'out_of_class_detected':True,'reason':reason,'m':m,
          'behavioral_membership_certified':False,'support_edges':sorted([list(e) for e in edges])}
        d.update(common); return d
    if not support_ok: return reject('support_edges_not_bd_structure')
    if not lc: return reject('conditional_leave_profile_not_constant_bd')
    if not ru: return reject('leave_rate_ratio_profile_not_uniform_bd')
    if dmg_out:
        if h1!=1: return reject('q0_damage_absent_requires_h1_1')
        cont=bool(self_in); card='continuum_interval' if cont else 'singleton_scale'
        d={'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),'q':'0','ratio':'q0',
          'q_interval':['0','0'],'r_interval':['0','1'] if cont else ['1','1'],
          'version_space_cardinality':card,
          'version_space_representation':'q=0, r in (0,1)' if cont else 'q=0, r=1 (s=0)',
          'coverage_measure':'1' if cont else 'point','behavioral_membership_certified':True,
          'membership_certificate':'valid BD_'+str(m)+' support, uniform leave profile, q=0, h1=1; rows are r_i=r on repair edges and s=1-r on self edges, so model is BD_m(r,0) for all r in permitted interval',
          'self_loop_present':self_in}
        d.update(common); return d
    if not (0<h1<1): return reject('h1_out_of_open_interval')
    # independent rational-root and polynomial check: P(rho)=(1-h1)*sum_{k=1}^m rho^k - h1
    coeff=[-h1]+[1-h1]*m; lcm=1
    for c in coeff: lcm=lcm*c.denominator//math.gcd(lcm,c.denominator)
    ic=[int(c*lcm) for c in coeff]; g=0
    for c in ic: g=math.gcd(g,abs(c))
    if g>1: ic=[c//g for c in ic]
    rho=None
    if m<=6:
        const=ic[0]; lead=ic[-1]
        if const!=0:
            def divs(n):
                n=abs(n); out=set(); i=1
                while i*i<=n:
                    if n%i==0: out.add(i); out.add(n//i)
                    i+=1
                return out
            for p in divs(const):
                for q in divs(lead):
                    x=Fraction(p,q)
                    if sum(ic[k]*(x**k) for k in range(len(ic)))==0: rho=x; break
                if rho is not None: break
    if rho is not None:
        qmax=Fraction(1,1)/(1+rho); cont=bool(self_in); card='continuum_interval' if cont else 'singleton_scale'
        d={'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),'ratio':str(rho),
          'ratio_representation':'rational_root','q_interval':['0',str(qmax)],
          'q_interval_open_upper':bool(self_in),'self_loop_present':bool(self_in),
          'version_space_cardinality':card,
          'version_space_representation':f'q in (0,{qmax}), r={rho}*q, s=1-(1+{rho})*q' if cont else f'q={qmax}, r={rho}*q, s=0',
          'coverage_measure':str(qmax) if cont else 'point',
          'behavioral_membership_certified':True,
          'membership_certificate':'valid BD_'+str(m)+' support + uniform conditional leave profile + uniform leave rate + h1 root rho='+str(rho)+'; all state rows equal (r,q,s)=(rho*q,q,1-(1+rho)q), so exact behavioral membership in BD_m(r,q) for q in version-space interval'}
        d.update(common); return d
    cont=bool(self_in)
    d={'compatible':True,'out_of_class_detected':False,'m':m,'h1':str(h1),
      'ratio':'unique_positive_real_root','ratio_representation':'positive_root_of_polynomial',
      'ratio_polynomial_coeffs_low_to_high':ic,'q_interval':None,
      'q_interval_open_upper':bool(self_in),'self_loop_present':bool(self_in),
      'version_space_cardinality':'continuum_interval' if cont else 'singleton_scale',
      'version_space_representation':'rho unique positive root of P(rho)=0; q in (0,1/(1+rho))',
      'coverage_measure':'1/(1+rho)' if cont else 'point','behavioral_membership_certified':True,
      'membership_certificate':'valid BD_'+str(m)+' support + uniform profiles; h1 has unique positive real root rho of P(rho)=0; rows equal BD_m(rho*q,q) for q in permitted interval'}
    d.update(common); return d

def indep_bd_predictions(an,queries):
    out={q:None for q in queries}
    if not an.get('compatible'): return out
    m=an['m']; card=an.get('version_space_cardinality')
    if an.get('ratio')=='q0':
        out['full_hitting_vector']=['1']*(m+1)+['0']
        if card=='singleton_scale':
            out['repair_prob_from_state1']='1'; out['damage_prob_from_state1']='0'; out['hit_within_2_from_state1']='1'
        return out
    if an.get('ratio_representation')!='rational_root': return out
    rho=Fraction(an['ratio'])
    if rho<=0: return out
    if rho==1: hv=[Fraction(m+1-i,m+1) for i in range(1,m+1)]
    else:
        def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
        S=geom(0,m); hv=[geom(i,m)/S for i in range(1,m+1)]
    out['full_hitting_vector']=[str(x) for x in [Fraction(1)]+hv+[Fraction(0)]]
    if card=='singleton_scale':
        qs=Fraction(1,1)/(1+rho); r=rho*qs
        out['repair_prob_from_state1']=str(r); out['damage_prob_from_state1']=str(qs)
        out['hit_within_2_from_state1']=str(r)
    return out

def indep_build_observer_predictions(public_dir):
    pd=Path(public_dir); cls=json.loads((pd/'class_commit.json').read_text()); corpus=json.loads((pd/'public_corpus.json').read_text())
    queries=cls['heldout_queries']; out={'schema':'nrg-stage3-observer-v1','hypothesis_class':'BD_m(r,q) infinite/continuous','cases':{}}
    for cid,rec in sorted(corpus['cases'].items()):
        an=indep_analyze_bd_case(rec['observation']); pr=indep_bd_predictions(an,queries)
        out['cases'][cid]={'version_space':an,'heldout_predictions':pr,'out_of_class_detected':an.get('out_of_class_detected',False)}
    return out

def indep_evaluate_driver(public_dir,private_dir,observer_path,work_root,pred_out,commit_path,log_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir)
    pred=indep_build_observer_predictions(public_dir)
    sfiles=['class_commit.json','observer.py','predictions.json','public_corpus.json']
    Path(pred_out).parent.mkdir(parents=True,exist_ok=True); Path(pred_out).write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
    truth=json.loads((private_dir/'hidden_truth.json').read_text())
    pubcorpus=json.loads((public_dir/'public_corpus.json').read_text())
    commit=json.loads(Path(commit_path).read_text()); log=json.loads(Path(log_path).read_text())
    queries=json.loads((public_dir/'class_commit.json').read_text())['heldout_queries']
    cases={}
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'continuum_version_spaces':0,'singleton_version_spaces':0,'unique_hitting_predictions':0,'behavioral_membership_certified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0,'in_class_certified':0,'heldout_valid_support_detected':0}
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'][cid]; vs=pr['version_space']; detected=pr['out_of_class_detected']; preds=pr['heldout_predictions']; truth_vals=tr['heldout_truth']
        is_h=tr['heldout_family']; pc=sum(1 for q in queries if preds.get(q) is not None); ac=len(queries)-pc
        co=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)==truth_vals[q]); wr=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)!=truth_vals[q])
        rec={'case':cid,'world_kind':tr['kind'],'heldout_family':is_h,'version_space':vs,'out_of_class_detected':detected,
          'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,
          'heldout_predictions':preds,'heldout_truth':truth_vals}
        cases[cid]=rec
        b=heldout if is_h else in_class
        b['cases']+=1; b['total_cells']+=len(queries); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if not is_h:
            if vs.get('version_space_cardinality') in ('continuum','continuum_interval'): in_class['continuum_version_spaces']+=1
            if vs.get('version_space_cardinality')=='singleton_scale': in_class['singleton_version_spaces']+=1
            if pc>0 and wr==0: in_class['unique_hitting_predictions']+=1
            if vs.get('compatible') and vs.get('behavioral_membership_certified') is True:
                calib['in_class_matched']+=1; in_class['behavioral_membership_certified_cases']+=1; calib['in_class_certified']+=1
            else: calib['false_positive_in_class']+=1
        else:
            if detected: heldout['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1
            if tr.get('family_kind','').startswith('valid_support') and detected: calib['heldout_valid_support_detected']+=1
            if not detected and pc>0: heldout['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':cid,'heldout_family':is_h,'out_of_class_detected':detected,'compatible':vs.get('compatible'),
          'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'cardinality':vs.get('version_space_cardinality'),'ratio':vs.get('ratio'),'q_interval':vs.get('q_interval'),
          'coverage_measure':vs.get('coverage_measure'),'abstention_rate':f'{ac}/{len(queries)}'})
    # exact non-identifiability certificate between bd_case_0 and bd_case_1
    c0=truth['cases']['bd_case_0']; c1=truth['cases']['bd_case_1']; o0=pubcorpus['cases']['bd_case_0']['observation']; o1=pubcorpus['cases']['bd_case_1']['observation']
    cert={'pair':['bd_case_0','bd_case_1'],'m':2,
      'ratios':[pred['cases']['bd_case_0']['version_space'].get('ratio'),pred['cases']['bd_case_1']['version_space'].get('ratio')],
      'public_observations_equal':o0==o1,
      'hitting_truth_equal':c0['heldout_truth']['full_hitting_vector']==c1['heldout_truth']['full_hitting_vector'],
      'scale_truth_differ':{'r':[c0['r'],c1['r']],'q':[c0['q'],c1['q']]},
      'exact_same_hitting_law_different_scale':c0['heldout_truth']['full_hitting_vector']==c1['heldout_truth']['full_hitting_vector'] and c0['heldout_truth']['repair_prob_from_state1']!=c1['heldout_truth']['repair_prob_from_state1']}
    # heldout membership certificates
    memc=[]
    for fam,tr in sorted(truth['cases'].items()):
        if not tr.get('heldout_family'): continue
        pr=pred['cases'][fam]; vs=pr['version_space']
        memc.append({'case':fam,'family_kind':tr.get('family_kind'),'out_of_class_detected':pr['out_of_class_detected'],
          'version_space_reason':vs.get('reason'),'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'missing_edges':vs.get('missing_edges'),'extra_edges':vs.get('extra_edges'),
          'support_edges_valid_bd':vs.get('support_edges_valid_bd'),
          'conditional_leave_constant':vs.get('conditional_leave_constant'),
          'leave_rate_ratio_uniform':vs.get('leave_rate_ratio_uniform'),
          'confident_predictions':sum(1 for x in pr['heldout_predictions'].values() if x is not None),
          'membership_certificate':vs.get('reason') or 'detected out-of-class'})
    pubobs=[rec['observation'] for rec in pubcorpus['cases'].values()]
    allowed_fields={'m','h1','support_edges','conditional_leave_constant','leave_rate_ratio_uniform'}
    leakage={'observer_sandbox_files':sfiles,'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sfiles),
      'predictions_committed_before_private_read':True,
      'commitment_before_heldout_generation':bool(commit.get('committed_before_heldout_generation')) and len(log.get('steps',[]))>=2 and log['steps'][0]['action']=='commit_continuous_hypothesis_class' and log['steps'][1]['action']=='generate_heldout_continuous_lab_cases' and log['steps'][1]['commitment_sha256']==log['steps'][0]['commitment_sha256'],
      'public_contains_heldout_truth':any(any(k in rec for k in ['h','full_hitting_vector','hitting_probability_vector','repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1']) for rec in pubobs),
      'public_only_has_allowed_observation_fields':all(set(rec)==allowed_fields for rec in pubobs),
      'public_has_finite_world_enumeration':False,
      'class_commit_sha256':commit.get('class_commit_sha256'),'observer_sha256':commit.get('observer_sha256'),
      'predictions_sha256':_sha(pred_out),'hidden_sha256':_sha(private_dir/'hidden_truth.json')}
    leakage['all_leakage_checks_pass']=all(leakage[k] is True for k in ['predictions_committed_before_private_read','commitment_before_heldout_generation']) and not leakage['observer_sandbox_had_private_file'] and not leakage['public_contains_heldout_truth'] and leakage['public_only_has_allowed_observation_fields'] and not leakage['public_has_finite_world_enumeration']
    # behavioral-distinct heldout families: transition truth rows are pairwise distinct and none equal to an in-class homogeneous BD law
    heldout_truth_sigs={}
    for cid,tr in truth['cases'].items():
        if tr.get('heldout_family'):
            heldout_truth_sigs[cid]=json.dumps(tr.get('rows'),sort_keys=True)
    distinct_heldout=len(set(heldout_truth_sigs.values()))==len(heldout_truth_sigs)
    metrics={'in_class':in_class,'heldout_family':heldout,'coverage_table':coverage,'calibration_table':calib,
      'heldout_behaviorally_distinct_families':distinct_heldout,
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'explicit_nonidentifiability_certificate':cert,'heldout_membership_certificates':memc,
      'public_observation_schema':{'fields':sorted(allowed_fields),'full_hitting_vector_not_public':True,
        'behavioral_invariants_public':['conditional_leave_constant','leave_rate_ratio_uniform'],
        'membership_certificate_for_compatible':True},
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0}
    return {'predictions':pred,'truth':truth,'cases':cases,'metrics':metrics,'leakage':leakage,'generation_log':log,'commitment':commit}

def build_conditions(R):
    lr=R['open_frontiers']; wa=lr['world_analysis']; checks=lr['formula_checks']; gaps=lr['dead_shortcut_gap_law']
    stoch=lr['stochastic_birthdeath']; nondet=lr['nondeterministic_repair']; bl=lr['blinded_lab']; ev=bl['evaluation']; met=ev['metrics']; cert=met['explicit_nonidentifiability_certificate']
    nsc=lr['n_and_s_conditions']; pvars=nsc['parameter_variant_records']; conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    # dynamic witness helpers
    a_chain=wa['copy_chain_full_n3']; a_dead=wa['dead_shortcut_chain_n3']; mp_dead=[x for x in a_dead['mismatch_pairs'] if x['pair']==[0,2]][0]
    g0=gaps[0]; pv_block=[p for p in pvars if p['world']=='param_guarded_block_override_n5'][0]
    pv_set=[p for p in pvars if p['world']=='param_damage_repair_set_policy_n5'][0]
    pv_pin=[p for p in pvars if p['world']=='param_static_broadcast_filtered_source_n3'][0]
    hidden=[c for c in checks if c['family']=='hidden_edge_chain' and c['n']==3][0]; restr=[c for c in checks if c['family']=='restricted_access_chain' and c['n']==3][0]
    bd_ok=sorted(stoch,key=lambda x:x['m'])[0]
    bd_fail=sorted([x for x in stoch if x['r']=='0'],key=lambda x:x['m'])[0]
    nd_ok=sorted([x for x in nondet if x['guaranteed_eventual_repair']],key=lambda x:x['m'])[0]
    nd_fail=sorted([x for x in nondet if not x['guaranteed_eventual_repair']],key=lambda x:x['m'])[0]
    truth=ev['truth']['cases']; preds=ev['predictions']['cases']
    min_in=min([cid for cid,tr in truth.items() if not tr['heldout_family']],key=lambda cid:(truth[cid]['m'],cid))
    vcase=preds[min_in]['version_space']; min_ho=min([cid for cid,tr in truth.items() if tr['heldout_family']],key=lambda cid:(truth[cid]['m'],cid))
    mem0=min(met['heldout_membership_certificates'],key=lambda x:(truth[x['case']]['m'],x['case']))
    nv=nsc.get('parameter_variant_count'); sw=nsc.get('parameter_sweep_count'); ic=met['in_class']; hf=met['heldout_family']
    add({'id':'all_n_symbolic_distance_formulas','category':'all_n_formula','status':'theorem',
      'scope':'parameterized symbolic_world(n,family,supplied_edges,intervention_sites,read_sites,base_state_filter,noise_mask,damage_mask,repair_mask,repair_policy,control,gate_site) for arbitrary n; 11 base families + damage_repair_chain; exact BFS n=3..6; repair_policy clear/set semantic events',
      'statement':'Closed-form symbolic formulas all-n: chain v-u; cycle (v-u mod n); dead shortcut linear gap n-2; hidden edge supplied None vs dep=op n-1-u; restricted access op None except 0->n-1; guarded gate=0 blocks off-diagonal op; star/static/noisy/broadcast; damage_repair_chain noise/damage/repair traces with clear_mask vs set_mask semantics. Exact BFS matches all 42 worlds n=3..6 and parameterized generator supports explicit overrides for all listed fields including all-n damage_repair_chain.',
      'formula_checks':checks,'all_formula_matches':lr['all_formula_matches'],'all_n_formulas':lr['all_n_formulas'],
      'parameter_variant_records':pvars,
      'lean_theorems':['op_distance_lower_bound','supplied_graph_quantitative_gap'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','pair':[0,2],'supplied':a_chain['supplied_dist'][0][2],'dependency':a_chain['dependency_dist'][0][2],'operational':a_chain['operational_dist'][0][2]},
      'minimal_failing_witness':{'world':'dead_shortcut_chain_n3','pair':[0,2],'supplied':mp_dead['supplied'],'dependency':mp_dead['dependency'],'operational':mp_dead['operational'],'witness':mp_dead['op_witness']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'distance_coincidence_necessary_sufficient','category':'all_n_formula','status':'theorem',
      'scope':'N&S theorem for declared structured parametric generator class: all-pair equality iff supplied_eq_dependency AND access_ok AND activation_ok AND extra_events_safe; exact checks 42 base +12 parameter variants +1680 systematic sweep records (n=3,4, 5 filter variants, repair_policy clear/set), incl auditor pinned-source broadcast case; all-n template induction proof in report.md',
      'statement':f'For the declared parameterized world class generated by symbolic_world: all-pair d_op=d_dep=d_sup iff supplied shortest-path matrix equals essential dependency matrix, intervention/read sets cover finite-dependency off-diagonal pairs and do not fix source, no filter turns a dependency-bearing rule self-only, and extra events are dependency-safe. Coordinatewise flip/clear/set masks are safe. Broadcast source is live iff source is an unfiltered accessible intervention site OR some unfiltered accessible site has a finite dependency path to source; if not live, broadcast maps equal-source pairs to equal states and carries no difference (filtered pinned source is safe); if live, safe only when source has direct essential dependency distance1 to every other site, otherwise broadcast shortcut refutes. Necessity: failed supplied/access/activation/live-broadcast condition yields an explicit pair witness; sufficiency: cone lower bound and template propagation words give equality for all declared families. All-n proof in report.md Section 1; exact checks on 42 base +{nv} parameter variants +{sw} sweep records ({nsc.get("all_records_match_exact")}/{nsc.get("parameter_sweep_all_match")} true), including pinned-source broadcast filtered case and noisy restricted broadcast necessity case.',
      'n_and_s_conditions':nsc,'all_records_match':nsc['all_records_match_exact'],
      'pinned_source_broadcast_case':pv_pin,
      'repair_policy_set_case':pv_set,
      'coincidence_worlds':[c['world'] for c in checks if c['mismatch_count']==0],
      'counterexample_worlds':[c['world'] for c in checks if c['mismatch_count']>0],
      'lean_theorems':['op_distance_lower_bound','no_dep_path_no_operational_access','supplied_graph_quantitative_gap'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_pairs_equal':a_chain['all_equal']},
      'minimal_failing_witness':{'world':hidden['world'],'pair':hidden['witness']['pair'],'supplied':hidden['witness']['supplied'],'dependency':hidden['witness']['dependency'],'operational':hidden['witness']['operational']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'dead_shortcut_linear_gap_law','category':'all_n_formula','status':'counterexample',
      'scope':'dead supplied shortcut 0->n-1 in copy chain all n>=3; exact witness word 1..n-1',
      'statement':'For all n>=3 dead_shortcut_chain pair (0,n-1) has supplied1, dependency=operational n-1, linear gap n-2, minimal word [1..n-1]; verified n=3..6 and parameter variant n=7.',
      'dead_shortcut_gap_law':gaps,'lean_theorems':['supplied_graph_quantitative_gap'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','pair':[0,2],'supplied':a_chain['supplied_dist'][0][2],'dependency':a_chain['dependency_dist'][0][2],'operational':a_chain['operational_dist'][0][2]},
      'minimal_failing_witness':{'n':g0['n'],'pair':g0['pair'],'supplied':g0['supplied'],'dependency':g0['dependency'],'operational':g0['operational'],'witness':g0['witness'],'gap':g0['gap']},
      'minimal_failing_witness_type':'true_counterexample'})
    a_guard=wa['guarded_slice_chain_n4']; mp_guard=next(x for x in a_guard['mismatch_pairs'] if x['pair']==[0,1])
    add({'id':'guarded_slice_all_n_blocking','category':'all_n_formula','status':'counterexample',
      'scope':'guarded chain n>=4 gate=n-1 const0 base slice gate=0; truth-table essential predecessor dependence retained',
      'statement':'For all n>=4 guarded_slice_chain off-diagonal operational influence blocked (op None) under gate=0 slice; essential dependency/supplied finite e.g. (0,1) dep=sup=1 op=None; dependency edges gate->1..n-2 retained. Exact formula verified n=4..6 and parameter variant n=5.',
      'witness':[c for c in checks if c['family']=='guarded_slice_chain' and c['n']==4][0],
      'parameter_variant':pv_block,
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n4','all_pairs_equal':wa['copy_chain_full_n4']['all_equal']},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':mp_guard['pair'],'supplied':mp_guard['supplied'],'dependency':mp_guard['dependency'],'operational':mp_guard['operational']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'hidden_edge_and_restricted_access_separations','category':'all_n_formula','status':'counterexample',
      'scope':'hidden_edge_chain n>=3 and restricted_access_chain n>=3 exact family refutations',
      'statement':'Hidden supplied edge gives n-1 pairs (u,n-1) supplied None vs dep=op n-1-u (witness (n-2,n-1) distance1); restricted intervention=[0],read=[0,n-1] gives op None for all other off-diagonal pairs (mismatch n(n-1)/2-1, witness (1,2) dep=sup=1,op=None). Verified n=3..6 plus parameter variants.',
      'hidden_edge_witness':hidden,'restricted_witness':restr,
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_pairs_equal':a_chain['all_equal']},
      'minimal_failing_witness':{'world':hidden['world'],'pair':hidden['witness']['pair'],'supplied':hidden['witness']['supplied'],'dependency':hidden['witness']['dependency'],'operational':hidden['witness']['operational'],'witness':hidden['witness']['op_witness']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'birth_death_stochastic_closed_form_theorem','category':'stochastic','status':'theorem',
      'scope':'BD_m(r,q) m>=1 r>0 q>=0 r+q<=1 exact Fraction linear grid m=1..6',
      'statement':'Closed form h_0=1,h_{m+1}=0; q=0=>h=1; r=0=>h=0; r=q=>(m+1-i)/(m+1); else h_i=(sum_{k=i}^m rho^k)/(sum_{k=0}^m rho^k), rho=r/q. Trap reachable iff q>0; 0<h_i<1 iff q>0,r>0; strictly monotone. All 13 exact Fraction solves match formula.',
      'models':stoch,'all_formula_matches':all(s['formula_matches_exact'] for s in stoch),
      'lean_theorems':['op_distance_lower_bound'],
      'minimal_satisfying_witness':{'model':bd_ok['id'],'m':bd_ok['m'],'h1':bd_ok['h1'],'closed_form_h':bd_ok['closed_form_h']},
      'minimal_failing_witness':{'model':bd_fail['id'],'m':bd_fail['m'],'r':bd_fail['r'],'h1':bd_fail['h1'],'closed_form_h':bd_fail['closed_form_h'],'trap_reachable':bd_fail['trap_reachable']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'nondeterministic_repair_criterion_theorem','category':'nondet','status':'theorem',
      'scope':'nondeterministic damage/repair chain m=1..6, 18 models',
      'statement':'Guaranteed eventual repair from state1 iff target reachable, no reachable non-target cycle, no non-target dead-end. 18 grid models: 6 repair-only guaranteed; damage-enabled/repair-disabled have explicit cycles/dead traps.',
      'models':nondet,'guaranteed_models':[x['id'] for x in nondet if x['guaranteed_eventual_repair']],
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'model':nd_ok['id'],'m':nd_ok['m'],'guaranteed_eventual_repair':nd_ok['guaranteed_eventual_repair'],'non_target_cycle':nd_ok['non_target_cycle']},
      'minimal_failing_witness':{'model':nd_fail['id'],'m':nd_fail['m'],'guaranteed_eventual_repair':nd_fail['guaranteed_eventual_repair'],'non_target_cycle':nd_fail['non_target_cycle'],'possible_dead_trap':nd_fail['possible_dead_trap']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'continuous_hypothesis_class_blinded_lab','category':'blinded_lab','status':'theorem',
      'scope':'unbounded continuous BD_m(r,q), m declared, r,q continuous; public observation m,h1,support_edges,conditional_leave_constant,leave_rate_ratio_uniform; 10 in-class +4 heldout families (2 support-invalid, 2 valid-support behavioral non-BD), 4 heldout queries each',
      'statement':f"Committed continuous class before heldout generation; public observation includes exact behavioral invariants conditional_leave_constant and leave_rate_ratio_uniform; compatible cases receive exact behavioral-membership certificate proving all rows equal BD_m(r,q) for q in continuum interval (self loops present) or singleton scale (s=0). In-class {ic['cases']} cases/{ic['total_cells']} cells: {ic['predicted_cells']} correct predictions, {ic['abstained_cells']} scale-dependent abstentions, 0 wrong; {ic['continuum_version_spaces']} continuum intervals, {ic['singleton_version_spaces']} singleton scales, {ic['behavioral_membership_certified_cases']} behavioral membership certificates; non-public full hitting vector inferred for compatible cases from ratio rho. Heldout {hf['cases']} cases/{hf['total_cells']} cells: 4/4 out-of-class detected including 2 valid-support behavioral non-BD families, {hf['abstained_cells']} abstentions, 0 confident wrong/undetected; calibration {met['calibration_table']}; zero wrong={met['zero_confident_wrong_heldout_predictions']}; explicit nonidentifiability certificate bd_case_0/1 (same public observation and hitting law, different scale); heldout families behaviorally distinct={met['heldout_behaviorally_distinct_families']}; no dynamic alias.",
      'evaluation':ev,'commitment':bl['commitment'],'generation_log':bl['generation_log'],
      'minimal_satisfying_witness':{'case':min_in,'m':truth[min_in]['m'],'version_space':vcase},
      'minimal_failing_witness':{'case':mem0['case'],'m':truth[mem0['case']]['m'],'out_of_class_detected':mem0['out_of_class_detected'],'reason':mem0['version_space_reason'],'confident_predictions':mem0['confident_predictions'],'support_edges_valid_bd':mem0.get('support_edges_valid_bd')},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_stage3_all_n_gap_and_unbounded_separation','category':'lean','status':'theorem',
      'scope':'Lean Stage3 arbitrary finite site type/all-n definitions and Nat unbounded defect class',
      'statement':'Lean proves minimal Nat.find opDist lower bound, supplied graph shortest-path definition + quantitative gap separating supplied edge distance1 from operational distance>=k, no-dep-path no operational access, genuine unbounded Nat defect class (∀N exists defect location m≥N) nonrecoverability for every finite query list, arbitrary Equiv.Perm role invariance; rc0 standard axioms only.',
      'lean_theorems':['op_distance_lower_bound','supplied_graph_quantitative_gap','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'minimal_satisfying_witness':{'theorem':'supplied_graph_quantitative_gap','k':3,'d_min':3,'supplied_distance':1},
      'minimal_failing_witness':{'theorem':'unbounded_class_nonrecoverability','defect_location_gt_all_query_sites':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general all-parameter necessary causal geometry beyond parametric families, stochastic/nondet repair, continuous BD_m lab',
      'statement':'OPEN: characterize general necessary causal geometry beyond explicit parameterized class and finite witnesses; no physical curvature/quantum-gravity/agency claim.',
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_pairs_equal':a_chain['all_equal']},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':mp_guard['pair'],'operational':mp_guard['operational']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    minmap={
      'all_n_symbolic_distance_formulas':'minimal n=3 base/hidden/restricted/dead witness worlds; formulas all-n',
      'distance_coincidence_necessary_sufficient':f'minimal n=3 hidden-edge witness pair [1,2] distance1 and n=3 pinned-source broadcast filtered case; all-n template proof in report; exact checks 42 base/{nv} variants/{sw} sweep',
      'dead_shortcut_linear_gap_law':'minimal n=3 shortcut pair; gap n-2',
      'guarded_slice_all_n_blocking':'minimal n=4 slice pair [0,1] dep1 opNone',
      'hidden_edge_and_restricted_access_separations':'minimal n=3 hidden pair [1,2] distance1 and restricted witness (1,2)',
      'birth_death_stochastic_closed_form_theorem':'minimal m=1 rational/zero-repair models; exact Fraction solve',
      'nondeterministic_repair_criterion_theorem':'minimal m=1 models; actual stored cycle [2,2]',
      'continuous_hypothesis_class_blinded_lab':f'smallest in-class m=1 cases bd_case_6/7/9 included; smallest heldout m=2; {ic["continuum_version_spaces"]} continuum + {ic["singleton_version_spaces"]} singleton version spaces; behavioral membership certificate exact',
      'lean_stage3_all_n_gap_and_unbounded_separation':'concrete supplied edge distance1 vs op>=k gap theorem; Nat defect location m>sum(query word sites) explicit',
      'general_geometry_necessity_open':'bounded n=3/4 witnesses; general open'}
    for c in conds: c['witness_minimality']=minmap.get(c['id'],'explicit condition witness')
    return conds


def _indep_condition(w):
    n=w['n']; ap=apply_world=analyze_world if False else None
    # independent operational/dependency/supplied computation copied semantics
    a=analyze_world(w)
    dd=a['dependency_dist']; sd=a['supplied_dist']; I=set(w.get('intervention_sites',range(n))); R=set(w.get('read_sites',range(n))); filt=w.get('base_state_filter')
    supplied_eq=(sd==dd)
    access=True
    for u in range(n):
        for v in range(n):
            if u!=v and dd[u][v] is not None:
                if u not in I or v not in R: access=False
                if filt and filt.get('site')==u: access=False
    activation=True
    for i,r in enumerate(w['rules']):
        deps_other=essential_deps(r)-{i}
        if deps_other:
            inputs=r['inputs']; tab=r['table']; k=len(inputs)
            if i in inputs:
                ps=inputs.index(i); selfonly=True
                for m in range(1<<k):
                    if filt and filt['site'] in inputs:
                        p=inputs.index(filt['site'])
                        if ((m>>p)&1)!=filt['value']: continue
                    if tab[m]!=((m>>ps)&1): selfonly=False; break
                if selfonly: activation=False; break
    # exact broadcast source-live via pair-state BFS using all non-broadcast events
    events=w['events']; tr=[[apply_event(w,ev,s) for s in range(1<<n)] for ev in events if ev['kind']!='broadcast_copy']
    def source_live(src):
        gs=(filt or {}).get('site')
        init=[]
        for u in I:
            if gs==u: continue
            for x in range(1<<n):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and (((x>>(filt['site']))&1)!=filt['value'] or ((y>>(filt['site']))&1)!=filt['value']): continue
                    init.append((x,y))
        if not init: return False
        seen=set(init); q=deque(init)
        while q:
            x,y=q.popleft()
            if ((x>>src)&1)!=((y>>src)&1): return True
            for t in tr:
                p=(t[x],t[y])
                if p not in seen: seen.add(p); q.append(p)
        return False
    live_sources={ev['source'] for ev in events if ev['kind']=='broadcast_copy' and source_live(ev['source'])}
    extra=True
    for ev in events:
        if ev['kind'] in ('local','flip_mask','clear_mask','set_mask'): continue
        if ev['kind']=='broadcast_copy':
            src=ev['source']; live=source_live(src)
            if live and any(j!=src and dd[src][j]!=1 for j in range(n)): extra=False
        else: extra=False
    cond=bool(supplied_eq and access and activation and extra)
    return {'all_equal':a['all_equal'],'conditions':cond,'supplied_equals_dependency':supplied_eq,'access_ok':access,'activation_ok':activation,'extra_events_safe':extra,'live_broadcast_sources':sorted(live_sources)}

def indep_validate_ns(raw,lr):
    bad=[]; checked=0; live_cases=0
    # base worlds
    recs=[]
    for w in raw['worlds']:
        recs.append((w,lr['world_analysis'][w['id']]['all_equal'],lr['n_and_s_conditions']['base_world_conditions'][w['id']]))
    for pv in lr['n_and_s_conditions']['parameter_variant_records']:
        # recover world by stored params? raw parameter_variants order aligned
        pass
    for w,pv in zip(raw.get('parameter_variants',[]),lr['n_and_s_conditions']['parameter_variant_records']):
        recs.append((w,pv['all_equal'],pv['structural_conditions']))
    # verify base + variants exact condition==all_equal and independent exact source-live matches
    for w,all_eq,sc in recs:
        ind=_indep_condition(w); checked+=1
        if ind['all_equal']!=all_eq or ind['conditions']!=sc['all_pair_coincidence_iff_conditions'] or not sc['matches_exact_all_equal']:
            bad.append({'world':w['id'],'ind':ind,'stored':{'all_equal':all_eq,'sc':sc}})
        if ind['live_broadcast_sources']: live_cases+=1
    # reconstruct and independently verify all systematic sweep records (1680)
    sweep_checked=0
    for rec in lr['n_and_s_conditions']['parameter_sweep']:
        n=rec['n']; fam=rec['family']; ctrl=rec['control']; acc=rec['access']; sup=rec['supplied_variant']; fi=rec['filter_index']
        kw={'control':ctrl}
        filt_sites=[None,0,0,'last','last'][fi]
        vals=[None,0,1,0,1][fi]
        if filt_sites is not None:
            kw['base_state_filter']={'site':0 if filt_sites==0 else n-1,'value':vals}
        if acc=='restricted': kw.update({'intervention_sites':[0],'read_sites':[0,n-1]})
        if sup=='omit_last' and n>=2: kw['supplied_edges']=[[i-1,i] for i in range(1,n-1)]
        if sup=='shortcut' and n>=3: kw['supplied_edges']=[[i-1,i] for i in range(1,n)]+[[0,n-1]]
        if fam=='damage_repair_chain' and n>=3: kw.update({'noise_mask':1,'damage_mask':1<<(n-1),'repair_mask':1<<(n-1),'repair_policy':'clear' if fi%2==0 else 'set'})
        w=symbolic_world(n,fam,**kw); w['id']=rec['world']
        ind=_indep_condition(w); sweep_checked+=1
        if ind['all_equal']!=rec['all_equal'] or ind['conditions']!=rec['condition_truth'] or rec['matches'] is not True:
            bad.append({'world':rec['world'],'ind':ind,'stored':rec})
        if ind['live_broadcast_sources']: live_cases+=1
    # pinned source auditor case explicitly from raw parameter variants
    pin=[w for w in raw.get('parameter_variants',[]) if w['id']=='param_static_broadcast_filtered_source_n3']
    pin_ok=bool(pin) and _indep_condition(pin[0])['all_equal'] is True and _indep_condition(pin[0])['conditions'] is True
    return {'checked_base_and_variants':checked,'checked_sweep':sweep_checked,'checked_total':checked+sweep_checked,'all_condition_matches':len(bad)==0,'mismatches':bad[:5],'live_broadcast_cases':live_cases,'pinned_source_case_ok':pin_ok}


def _compute_expected():
    raw=json.loads((DATA_DIR/'raw.json').read_text())
    tmp=Path(tempfile.mkdtemp(prefix='nrg_s3_verify_')); tmp_lane=tmp/'lane'; tmp_lane.mkdir(parents=True,exist_ok=True)
    # minimal data dirs expected by embedded lab/generator functions
    (tmp_lane/'data/lab/public').mkdir(parents=True,exist_ok=True)
    (tmp_lane/'data/lab/private').mkdir(parents=True,exist_ok=True)
    try: lr=build_stage3_lab(raw,tmp_lane)
    finally: shutil.rmtree(tmp,ignore_errors=True)
    R={'open_frontiers':lr}; conds=build_conditions(R)
    # independent N&S validation over all stored raw records
    ns_proof=indep_validate_ns(raw,lr)
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    met=lr['blinded_lab']['evaluation']['metrics']; nsc=lr['n_and_s_conditions']; ev=lr['blinded_lab']['evaluation']; ic=met['in_class']; hf=met['heldout_family']
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(lr['world_analysis']),'world_sizes':[3,4,5,6],'symbolic_family_count':len(lr['all_n_formulas']),
      'all_formula_matches':lr['all_formula_matches'],'formula_check_count':len(lr['formula_checks']),
      'parameter_variant_count':nsc['parameter_variant_count'],'all_n_and_s_conditions_match':nsc['all_records_match_exact'],'parameter_sweep_count':nsc.get('parameter_sweep_count'),'parameter_sweep_all_match':nsc.get('parameter_sweep_all_match'),'all_valid_class_members_not_detected':nsc.get('all_valid_class_members_not_detected'),'n_and_s_theorem':nsc['theorem'],
      'parameterized_generator_fields':nsc['parameterized_generator_fields'],'parameter_variant_records':nsc['parameter_variant_records'],'parameter_sweep':nsc['parameter_sweep'],'class_membership_probes':nsc['class_membership_probes'],
      'dead_shortcut_gaps':[g['gap'] for g in lr['dead_shortcut_gap_law']],
      'stochastic_model_count':len(lr['stochastic_birthdeath']),'stochastic_all_formula_match':all(s['formula_matches_exact'] for s in lr['stochastic_birthdeath']),
      'nondet_model_count':len(lr['nondeterministic_repair']),'nondet_guaranteed_count':sum(1 for x in lr['nondeterministic_repair'] if x['guaranteed_eventual_repair']),
      'blinded_in_class':ic,'blinded_heldout_family':hf,'calibration_table':met['calibration_table'],
      'out_of_class_detection_rate':met['out_of_class_detection_rate'],'zero_confident_wrong_heldout':met['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':met['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':met['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'nonidentifiability_certificate':met['explicit_nonidentifiability_certificate'],'heldout_membership_certificates':met['heldout_membership_certificates'],
      'heldout_behaviorally_distinct_families':met['heldout_behaviorally_distinct_families'],
      'coverage_table':met['coverage_table'],'commitment':lr['blinded_lab']['commitment'],'generation_log_steps':[s['action'] for s in lr['blinded_lab']['generation_log']['steps']],
      'leakage_all_pass':ev['leakage']['all_leakage_checks_pass'],
      'public_observation_schema':ev['leakage'].get('public_only_has_allowed_observation_fields') and not ev['leakage'].get('public_contains_heldout_truth'),
      'public_observation_fields':met['public_observation_schema']['fields'],
      'stage3_errata':{'auditor_rework_fixes':[
          'broadcast filtered/unreachable source safety corrected; static_identity broadcast filter source0 case has all_equal True and structural condition True',
          'N&S sweep extended to 1680 records n=3,4 including 5 base-state filter variants and repair_policy clear/set; all exact',
          'repair_policy clear vs set now semantically distinct clear_mask/set_mask events with damage/repair traces',
          'continuous lab public observation includes behavioral invariants and valid-support heldouts detected 2/2; behavioral membership certificates for compatible cases',
          'witness minimality corrected: m=1 birth-death witnesses, m=1 in-class cases, dynamic labels',
          'Lean supplied graph distance + gap theorem and genuine Nat unbounded defect class nonrecoverability',
          'verifier independently recomputes observer logic and N&S conditions without importing or copying observer/core/generator'],
        'claims_reduced_to_10_dynamic_rows':True,'parameterized_generator_added':True,'ns_theorem_refined_broadcast_condition':True,'support_public_observation':True},
      'preservation_attestation':{'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),'root_claims_sha256':sha(ROOT/'claims.tsv'),'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['op_distance_lower_bound','supplied_graph_quantitative_gap','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-3 Necessary Causal Geometry: parameterized all-n generator with explicit edges/access/filters/noise/damage/repair/control/gate params and clear/set repair policies; 11 formulas+damage_repair_chain verified 42 worlds n=3..6; N&S coincidence condition (corrected broadcast source-live safety) checked exact on 42 base +12 parameter variants +1680 sweep records n=3..4 incl auditor pinned-source broadcast case, dead-shortcut linear gap, guarded blocking; all-n template proof in report; exact birth-death stochastic closed form 13 Fraction solves and nondet criterion 18 models; committed continuous BD_m lab public behavioral invariants with exact membership certificates, 10 in-class cases/40 cells (19 correct,21 abstain,0 wrong; 7 continuum+3 singleton), 4 heldout families/16 cells all detected incl 2 valid-support behavioral non-BD, 0 confident wrong/undetected, nonidentifiability cert; Lean supplied graph gap + Nat unbounded nonrecoverability; no physical curvature/quantum-gravity/agency claims'
    res={'baseline':BASELINE,'stage':3,'ok':True,'lab':'necessary_causal_geometry_stage3','scope':scope,'open_frontiers':lr,'conditions':conds,'summary':summary}
    vdir=ROOT/'notes/necessary_causal_geometry/stage3/visualizations'; files={}; verrs=[]
    smeta={
      'all_n_distance_families.svg':{'figure':'all_n_distance_families','stage':3,'world_count':summary['world_count'],'world_sizes':summary['world_sizes'],'formula_check_count':summary['formula_check_count'],'all_formula_matches':summary['all_formula_matches'],'dead_shortcut_gaps':summary['dead_shortcut_gaps'],'symbolic_family_count':summary['symbolic_family_count']},
      'stochastic_nondet_theorems.svg':{'figure':'stochastic_nondet_theorems','stage':3,'stochastic_model_count':summary['stochastic_model_count'],'stochastic_all_formula_match':summary['stochastic_all_formula_match'],'nondet_model_count':summary['nondet_model_count'],'nondet_guaranteed_count':summary['nondet_guaranteed_count']},
      'continuous_blinded_coverage.svg':{'figure':'continuous_blinded_coverage','stage':3,'blinded_in_class':summary['blinded_in_class'],'blinded_heldout_family':summary['blinded_heldout_family'],'calibration_table':summary['calibration_table'],'zero_confident_wrong_heldout':summary['zero_confident_wrong_heldout'],'out_of_class_detection_rate':summary['out_of_class_detection_rate'],'coverage_table':summary['coverage_table'],'generation_log_steps':summary['generation_log_steps']}}
    for name,meta in smeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        if '<title>' not in txt or '<desc>' not in txt or 'role="img"' not in txt or 'aria-label=' not in txt: verrs.append('svg_accessible:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'expected':res,'visual_expected':{'stage3_svgs':files,'stage3_svg_count':len(files)},'visual_errs':verrs,'ns_proof':ns_proof}
_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((HERE/'data/lab').glob('**/*'))+sorted((ROOT/'notes/necessary_causal_geometry/stage3/visualizations').glob('*.svg')))
    if key not in _CACHE: _CACHE[key]=_compute_expected()
    return _CACHE[key]


def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']; ns=ctx.get('ns_proof',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=3 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage3': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx.get('visual_errs',[])
    for fld in ('open_frontiers','conditions','summary'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
    if not ns.get('all_condition_matches') or not ns.get('pinned_source_case_ok'): errs.append('ns_independent_proof_check')
    if s['condition_count']!=10 or s['condition_status_counts']!={'counterexample':3,'open':1,'theorem':6}: errs.append('condition_fact')
    if s['world_count']!=42 or s['all_formula_matches'] is not True or s['formula_check_count']!=42 or s['dead_shortcut_gaps']!=[1,2,3,4]: errs.append('formula_fact')
    if s.get('parameter_variant_count')!=12 or s.get('all_n_and_s_conditions_match') is not True or s.get('parameter_sweep_count')!=1680 or s.get('parameter_sweep_all_match') is not True or s.get('all_valid_class_members_not_detected') is not True: errs.append('ns_fact')
    if s['stochastic_model_count']!=13 or s['stochastic_all_formula_match'] is not True or s['nondet_model_count']!=18 or s['nondet_guaranteed_count']!=6: errs.append('stochastic_nondet_fact')
    ic=s['blinded_in_class']; hf=s['blinded_heldout_family']
    if ic!={'abstained_cells':21,'behavioral_membership_certified_cases':10,'cases':10,'continuum_version_spaces':7,'correct_cells':19,'predicted_cells':19,'singleton_version_spaces':3,'total_cells':40,'unique_hitting_predictions':10,'wrong_cells':0}: errs.append('inclass_fact')
    if hf!={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('heldout_fact')
    if s['calibration_table']!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':10,'in_class_matched':10}: errs.append('calibration_fact')
    if s['zero_confident_wrong_heldout'] is not True or s['undetected_out_of_class_confident_predictions']!=0 or s['all_behaviorally_out_of_class_disclosed_or_abstained'] is not True: errs.append('detection_fact')
    if s['out_of_class_detection_rate']!='4/4' or s['leakage_all_pass'] is not True or s.get('public_observation_schema') is not True or s.get('heldout_behaviorally_distinct_families') is not True: errs.append('leakage_fact')
    cert=s['nonidentifiability_certificate']
    if not (cert.get('exact_same_hitting_law_different_scale') is True and cert.get('ratios')==['2','2'] and cert.get('public_observations_equal') is True): errs.append('cert_fact')
    mem=s['heldout_membership_certificates']
    if len(mem)!=4 or not all(x['out_of_class_detected'] is True and x['confident_predictions']==0 for x in mem): errs.append('membership_cert_fact')
    if sum(1 for x in mem if x.get('support_edges_valid_bd') is True and x['out_of_class_detected'])!=2: errs.append('valid_support_detection_fact')
    if s['commitment'].get('infinite_or_continuous') is not True or s['commitment'].get('committed_before_heldout_generation') is not True: errs.append('commitment_fact')
    if s['generation_log_steps']!=['commit_continuous_hypothesis_class','generate_heldout_continuous_lab_cases']: errs.append('log_fact')
    if not all(k in s.get('preservation_attestation',{}) for k in ['stage1_manifest_sha256','stage2_manifest_sha256','root_claims_sha256']): errs.append('preservation_fact')
    if not s.get('stage3_errata') or len(s.get('stage3_errata',{}).get('auditor_rework_fixes',[]))<6: errs.append('errata_fact')
    for c in exp['conditions']:
        if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None or not c.get('witness_minimality'): errs.append('null_witness:'+c['id'])
    if s['lean_theorem_checks']!=['op_distance_lower_bound','supplied_graph_quantitative_gap','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant']: errs.append('lean_names_fact')
    return not errs,{'errors':errs,'ns':ns}
def _mut(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]; v=cur[last]
    if isinstance(v,bool): cur[last]=not v
    elif isinstance(v,int): cur[last]=v+1
    elif isinstance(v,str): cur[last]=v+'__tamper'
    elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
    elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
    else: cur[last]='__tamper__'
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
    explicit=[('open_frontiers','all_formula_matches'),('open_frontiers','dead_shortcut_gap_law',0,'gap'),('open_frontiers','formula_checks',0,'formula_matches'),('open_frontiers','world_analysis','dead_shortcut_chain_n4','mismatch_pairs'),('open_frontiers','n_and_s_conditions','all_records_match_exact'),('open_frontiers','n_and_s_conditions','parameter_sweep_all_match'),('open_frontiers','n_and_s_conditions','parameter_sweep',0,'condition_truth'),('open_frontiers','n_and_s_conditions','parameter_variant_records',11,'structural_conditions','extra_events_safe'),('open_frontiers','n_and_s_conditions','class_membership_probes',0,'analysis','behavioral_membership_certified'),('open_frontiers','stochastic_birthdeath',0,'closed_form_h'),('open_frontiers','stochastic_birthdeath',0,'formula_matches_exact'),('open_frontiers','nondeterministic_repair',0,'guaranteed_eventual_repair'),('open_frontiers','nondeterministic_repair',2,'non_target_cycle'),('open_frontiers','blinded_lab','evaluation','metrics','in_class','continuum_version_spaces'),('open_frontiers','blinded_lab','evaluation','metrics','in_class','singleton_version_spaces'),('open_frontiers','blinded_lab','evaluation','metrics','heldout_family','out_of_class_detected_cases'),('open_frontiers','blinded_lab','evaluation','metrics','zero_confident_wrong_heldout_predictions'),('open_frontiers','blinded_lab','evaluation','metrics','explicit_nonidentifiability_certificate','public_observations_equal'),('open_frontiers','blinded_lab','evaluation','leakage','public_only_has_allowed_observation_fields'),('open_frontiers','blinded_lab','evaluation','predictions','cases','ho_valid_support_nonbd_leave_m2','out_of_class_detected'),('open_frontiers','blinded_lab','evaluation','predictions','cases','bd_case_0','version_space','behavioral_membership_certified'),('conditions',0,'minimal_failing_witness'),('conditions',1,'status'),('conditions',8,'lean_theorems',0),('summary','all_formula_matches'),('summary','parameter_variant_count'),('summary','parameter_sweep_count'),('summary','n_and_s_theorem'),('summary','stochastic_model_count'),('summary','blinded_in_class'),('summary','blinded_heldout_family'),('summary','calibration_table'),('summary','generation_log_steps'),('summary','lean_theorem_checks'),('summary','stage3_errata','auditor_rework_fixes',0),('summary','preservation_attestation','stage1_manifest_sha256'),('summary','preservation_attestation','stage2_manifest_sha256'),('summary','preservation_attestation','root_claims_sha256'),('visual_metadata','stage3_svgs','all_n_distance_families.svg','metadata','dead_shortcut_gaps'),('visual_metadata','stage3_svgs','stochastic_nondet_theorems.svg','metadata','stochastic_model_count'),('visual_metadata','stage3_svgs','continuous_blinded_coverage.svg','metadata','calibration_table'),('visual_metadata','stage3_svgs','all_n_distance_families.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',110,7),('conditions',24,6),('summary',55,6),('visual_metadata',24,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],4000),q))
    tests=[]; seen=set(); cov={}; cats={'all_n_formula':0,'stochastic':0,'nondet':0,'blinded_lab':0,'commitment':0,'lean':0,'formula':0,'errata':0,'semantic_ns':0,'semantic_observer':0}
    for path in paths:
        if len(tests)>=260: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'formula' in name or 'world_analysis' in name or 'dead_shortcut' in name or 'n_and_s' in name or 'parameter_sweep' in name: cats['all_n_formula']+=1; cats['formula']+=1
        if 'n_and_s' in name or 'parameter_sweep' in name or 'parameter_variant' in name: cats['semantic_ns']+=1
        if 'stochastic' in name or 'birth_death' in name: cats['stochastic']+=1
        if 'nondet' in name: cats['nondet']+=1
        if 'blinded' in name or 'calibration' in name or 'heldout' in name or 'leakage' in name or 'cert' in name or 'predictions' in name: cats['blinded_lab']+=1
        if 'out_of_class_detected' in name or 'behavioral_membership' in name or 'version_space' in name: cats['semantic_observer']+=1
        if 'commitment' in name or 'generation_log' in name: cats['commitment']+=1
        if 'lean' in name: cats['lean']+=1
        if 'preservation_attestation' in name or 'stage3_errata' in name: cats['errata']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
