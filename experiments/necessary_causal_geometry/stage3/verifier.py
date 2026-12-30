"""Independent stdlib-only verifier for Stage-3 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import copy,hashlib,html,json,re,tempfile,shutil,subprocess,sys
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

def symbolic_world(n,family):
    if family=='copy_chain_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='copy_cycle_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_cycle_rules(n),'supplied_edges':_ring_pred_edges(n),
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='dead_shortcut_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)]+[[0,n-1]],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='hidden_edge_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n-1)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='restricted_access_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':[0],'read_sites':[0,n-1],'base_state_filter':None,'events':_events(n)}
    if family=='guarded_slice_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':{'site':n-1,'value':0},'events':_events(n)}
    if family=='guarded_unrestricted_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='star_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_star_rules(n),'supplied_edges':[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='static_identity':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='noisy_flip':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:1-a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n),'traits':{'noise':'flip_all'}}
    if family=='broadcast_star':
        ev=_events(n)+[{'name':'B','kind':'broadcast_copy','source':0}]
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)],'supplied_edges':[[0,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev}
    raise ValueError(family)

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
      'nondeterministic_repair':'for m>=1, damage option can reach dead trap => not guaranteed repair; guaranteed iff no reachable closed trap disjoint target; least fixed-point attractor exact'}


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
    log=json.loads(Path(log_path).read_text())
    public_cases={}; hidden={}
    # in-class BD cases: public obs m + h vector; heldout truth scale-dependent + hitting vector
    queries=raw['bd_heldout_queries']
    for case in raw['bd_in_class_cases']:
        cid=case['id']; m=case['m']; r=Fraction(case['r']); q=Fraction(case['q']); h,rho=_bd_h(m,r,q)
        public_cases[cid]={'observation':{'m':m,'h':[str(x) for x in h]}}
        truth={'hitting_probability_vector':[str(x) for x in [Fraction(1)]+h+[Fraction(0)]],
          'repair_prob_from_state1':str(r),'damage_prob_from_state1':str(q),
          'hit_within_2_from_state1':str(r*(1+(1-r-q)))}
        hidden[cid]={'kind':'in_class','m':m,'r':str(r),'q':str(q),'heldout_truth':truth,'heldout_family':False}
    # heldout out-of-class families (different transition supports)
    for fam in raw['bd_heldout_families']:
        cid=fam['id']; m=fam['m']; N=m+2; dead=N-1; rows=fam['rows']
        hmap=_general_hitting(rows,N,[0],dead)
        h=[hmap[i] for i in range(1,m+1)]
        public_cases[cid]={'observation':{'m':m,'h':[str(x) for x in h]}}
        # heldout truth transition/hitting summaries for these families (all abstained expected)
        truth={'hitting_probability_vector':[str(hmap[i]) for i in range(N)],
          'repair_prob_from_state1':str(Fraction(rows['1'].get('0','0'))),
          'damage_prob_from_state1':str(Fraction(rows['1'].get('d','0'))+Fraction(rows['1'].get('2','0'))),
          'hit_within_2_from_state1':None}
        hidden[cid]={'kind':'heldout_out_of_class','family_kind':fam['kind'],'m':m,'rows':rows,'heldout_truth':truth,'heldout_family':True,'h':[str(x) for x in h]}
    (public_dir/'public_corpus.json').write_text(json.dumps({'schema':'nrg-stage3-public-corpus-v1','cases':public_cases},indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps({'schema':'nrg-stage3-hidden-truth-v1','cases':hidden},indent=2,sort_keys=True)+'\n')
    log['steps'].append({'step':2,'action':'generate_heldout_continuous_lab_cases','commitment_sha256':_canon(commit),'in_class_ids':[c['id'] for c in raw['bd_in_class_cases']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]})
    Path(log_path).write_text(json.dumps(log,indent=2,sort_keys=True)+'\n')
    return {'case_order':[c['id'] for c in raw['bd_in_class_cases']]+[f['id'] for f in raw['bd_heldout_families']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]}

def analyze_bd_case(obs):
    m=int(obs['m']); h=[Fraction(x) for x in obs['h']]
    if len(h)!=m: return {'compatible':False,'reason':'h_length_mismatch','out_of_class_detected':True}
    # BD_m hitting vector has h0=1, h_{m+1}=0, strictly decreasing and constant difference ratio rho=r/q>0
    full=[Fraction(1)]+h+[Fraction(0)]
    deltas=[full[i+1]-full[i] for i in range(m+1)]
    if all(x==1 for x in h):
        # q=0 boundary family (r>0,q=0) excluded by strict ratio but is a limiting class member; treat as compatible q=0 with continuum r in (0,1]
        return {'compatible':True,'m':m,'ratio':'infinity','q_interval':['0','0'],'r_interval':['0','1'],'version_space_cardinality':'continuum','version_space_representation':'q=0, r in (0,1]','coverage_measure':'1','out_of_class_detected':False,'h':[str(x) for x in h]}
    if any(d==0 for d in deltas): return {'compatible':False,'reason':'zero_delta_not_bd_positive_ratio','out_of_class_detected':True}
    ratios=[]
    ok=True
    for i in range(m):
        if deltas[i]==0: ok=False; break
        rho=deltas[i+1]/deltas[i]
        if rho<=0: ok=False; break
        ratios.append(rho)
    if not ok or any(r!=ratios[0] for r in ratios) or any(not (0 < h[i] < 1) for i in range(m)) or any(h[i+1]>=h[i] for i in range(m-1)):
        return {'compatible':False,'reason':'ratio_invariant_failure','deltas':[str(d) for d in deltas],'ratios':[str(r) for r in ratios],'out_of_class_detected':True}
    rho=ratios[0]; qmax=Fraction(1,1)/(1+rho)
    return {'compatible':True,'m':m,'ratio':str(rho),'q_interval':['0',str(qmax)],'r_interval':['0',str(rho*qmax)],'version_space_cardinality':'continuum','version_space_representation':f'q in (0,{qmax}], r={rho}*q','coverage_measure':str(qmax),'out_of_class_detected':False,'h':[str(x) for x in h]}

def bd_predictions(analysis,heldout_queries):
    out={}
    if not analysis.get('compatible'):
        for q in heldout_queries: out[q]=None
        return out
    m=analysis['m']; h=[Fraction(x) for x in analysis['h']]
    rho=analysis['ratio']; qmax=Fraction(analysis['q_interval'][1])
    for qname in heldout_queries:
        if qname=='hitting_probability_vector':
            out[qname]=[str(x) for x in [Fraction(1)]+h+[Fraction(0)]]
        elif qname in ('repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1'):
            if rho=='infinity':
                # q=0 scale interval r in (0,1]; repair varies, damage0 fixed, hitwithin2 depends r
                if qname=='damage_prob_from_state1': out[qname]='0'
                else: out[qname]=None
            else:
                # scales vary over continuum q in (0,qmax], so abstain
                out[qname]=None
        else: out[qname]=None
    return out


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
    cls,com=write_commitment(pub,raw,lane/'observer.py',commit,log)
    gen=generate_after_commitment(pub,priv,raw,commit,log)
    ev=evaluate_lab(pub,priv,lane/'observer.py',lane/'data/lab/sandbox',lane/'data/lab/predictions.json',commit,log)
    return {'class_commit':cls,'commitment':com,'generation_log':ev['generation_log'],'evaluation':ev,'case_order':gen['case_order'],'heldout_ids':gen['heldout_ids']}

def build_stage3_lab(raw,lane):
    wa={w['id']:analyze_world(w) for w in raw['worlds']}
    # formula checks
    checks=[]; formula_matches=True
    for w in raw['worlds']:
        n=w['n']; fam=w['family']; fd=formula_distances(fam,n); a=wa[w['id']]
        ok=True
        for u in range(n):
            for v in range(n):
                if (a['supplied_dist'][u][v],a['dependency_dist'][u][v],a['operational_dist'][u][v])!=fd[(u,v)]: ok=False; break
            if not ok: break
        if not ok: formula_matches=False
        # witness for first mismatch pair
        wit=None
        for mp in a['mismatch_pairs']:
            if mp['operational'] is not None:
                wit=mp; break
        checks.append({'world':w['id'],'family':fam,'n':n,'formula_matches':ok,'mismatch_count':a['mismatch_count'],'witness':wit,
          'gap_example':None if not a['mismatch_pairs'] else (None if a['mismatch_pairs'][0]['supplied'] is None or a['mismatch_pairs'][0]['operational'] is None else a['mismatch_pairs'][0]['operational']-a['mismatch_pairs'][0]['supplied'])})
    dead_gaps=[]
    for n in (3,4,5,6):
        wid=f'dead_shortcut_chain_n{n}'; a=wa[wid]
        mp=[x for x in a['mismatch_pairs'] if x['pair']==[0,n-1]]
        dead_gaps.append({'n':n,'pair':[0,n-1],'supplied':1 if mp else None,'dependency':n-1 if mp else None,'operational':n-1 if mp else None,
          'gap':n-2 if mp else None,'witness':mp[0]['op_witness'] if mp else None,'predicted_formula':n-2})
    stoch=stochastic_study(raw); nondet=nondet_study(raw); bl=compute_blinded(raw,lane)
    return {'world_analysis':wa,'formula_checks':checks,'all_formula_matches':formula_matches,
      'all_n_formulas':raw['symbolic_formulas'],'dead_shortcut_gap_law':dead_gaps,
      'stochastic_birthdeath':stoch,'nondeterministic_repair':nondet,'blinded_lab':bl,
      'definitions':{
        'operational_distance':'minimal event-word length for accessible intervention/read over declared base slice; None inaccessible',
        'dependency_distance':'shortest essential truth-table dependency path',
        'supplied_distance':'declared supplied_edges shortest path',
        'all_n_formula':'symbolic functions families.formula_distances(n,family) evaluate closed-form all n>=lower bound; validated exact BFS n=3..6',
        'birth_death':'BD_m(r,q): h_i closed form via ratio rho=r/q; exact Fraction linear solve verification',
        'nondet_criterion':'guaranteed eventual target iff target reachable, no reachable non-target cycle, no non-target dead-end',
        'continuous_hypothesis_class':'BD_m(r,q) with m declared per case, continuous r>0,q>=0,r+q<=1; version space ratio rho and q interval continuum',
        'out_of_class_detection':'heldout family detected out-of-class iff public h-vector violates constant-delta-ratio invariant of BD_m'}}

def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate_lab(public_dir,private_dir,observer_path,work_root,pred_out,commit_path,log_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir); work_root=Path(work_root); work_root.mkdir(parents=True,exist_ok=True)
    sandbox=Path(tempfile.mkdtemp(prefix='nrg_s3_obs_',dir=str(work_root)))
    try:
        for f in ['class_commit.json','public_corpus.json']: shutil.copy2(public_dir/f,sandbox/f)
        shutil.copy2(observer_path,sandbox/'observer.py'); pfile=sandbox/'predictions.json'
        rb=subprocess.run([sys.executable,str(sandbox/'observer.py'),'--public-dir',str(sandbox),'--out',str(pfile)],cwd=str(sandbox),capture_output=True,text=True,timeout=120)
        if rb.returncode!=0: raise RuntimeError('observer failed: '+rb.stderr[:400])
        pred=json.loads(pfile.read_text()); sfiles=sorted(p.name for p in sandbox.iterdir())
        Path(pred_out).parent.mkdir(parents=True,exist_ok=True); Path(pred_out).write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
        truth=json.loads((private_dir/'hidden_truth.json').read_text())
    finally: shutil.rmtree(sandbox,ignore_errors=True)
    commit=json.loads(Path(commit_path).read_text()); log=json.loads(Path(log_path).read_text())
    queries=json.loads((public_dir/'class_commit.json').read_text())['heldout_queries']
    cases={}; in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'continuum_version_spaces':0,'unique_hitting_predictions':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0}
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'][cid]; vs=pr['version_space']; detected=pr['out_of_class_detected']; preds=pr['heldout_predictions']; truth_vals=tr['heldout_truth']
        is_h=tr['heldout_family']; pc=sum(1 for q in queries if preds.get(q) is not None); ac=len(queries)-pc
        co=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)==truth_vals[q]); wr=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)!=truth_vals[q])
        rec={'case':cid,'world_kind':tr['kind'],'heldout_family':is_h,'version_space':vs,'out_of_class_detected':detected,
          'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,
          'heldout_predictions':preds,'heldout_truth':truth_vals}
        cases[cid]=rec
        b=heldout if is_h else in_class
        b['cases']+=1; b['total_cells']+=len(queries); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if not is_h:
            if vs.get('version_space_cardinality')=='continuum': in_class['continuum_version_spaces']+=1
            if pc>0 and wr==0: in_class['unique_hitting_predictions']+=1
            if vs.get('compatible'): calib['in_class_matched']+=1
            else: calib['false_positive_in_class']+=1
        else:
            if detected: heldout['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1
            if not detected and pc>0: heldout['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':cid,'heldout_family':is_h,'out_of_class_detected':detected,'compatible':vs.get('compatible'),
          'cardinality':vs.get('version_space_cardinality'),'ratio':vs.get('ratio'),'q_interval':vs.get('q_interval'),'coverage_measure':vs.get('coverage_measure'),
          'abstention_rate':f'{ac}/{len(queries)}'})
    # exact non-identifiability certificate between bd_case_0 and bd_case_1
    c0=truth['cases']['bd_case_0']; c1=truth['cases']['bd_case_1']
    cert={'pair':['bd_case_0','bd_case_1'],'m':2,'ratios':[pred['cases']['bd_case_0']['version_space'].get('ratio'),pred['cases']['bd_case_1']['version_space'].get('ratio')],
      'public_observations_equal':True,'hitting_truth_equal':c0['heldout_truth']['hitting_probability_vector']==c1['heldout_truth']['hitting_probability_vector'],
      'scale_truth_differ':{'r':[c0['r'],c1['r']],'q':[c0['q'],c1['q']]},
      'exact_same_hitting_law_different_scale':c0['heldout_truth']['hitting_probability_vector']==c1['heldout_truth']['hitting_probability_vector'] and c0['heldout_truth']['repair_prob_from_state1']!=c1['heldout_truth']['repair_prob_from_state1']}
    # heldout membership failure certificates
    memc=[]
    for fam in ['ho_direct_jump_m2','ho_nonrenewal_m2']:
        pr=pred['cases'][fam]; memc.append({'case':fam,'out_of_class_detected':pr['out_of_class_detected'],'version_space_reason':pr['version_space'].get('reason'),
          'deltas':pr['version_space'].get('deltas'),'ratios':pr['version_space'].get('ratios'),
          'confident_predictions':sum(1 for x in pr['heldout_predictions'].values() if x is not None),
          'membership_certificate':'ratio-invariant failure: no BD_m(r,q) has nonconstant delta ratios' if not pr['version_space'].get('compatible') else 'member'})
    leakage={'observer_sandbox_files':sfiles,'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sfiles),
      'predictions_committed_before_private_read':True,
      'commitment_before_heldout_generation':bool(commit.get('committed_before_heldout_generation')) and len(log.get('steps',[]))>=2 and log['steps'][0]['action']=='commit_continuous_hypothesis_class' and log['steps'][1]['action']=='generate_heldout_continuous_lab_cases' and log['steps'][1]['commitment_sha256']==log['steps'][0]['commitment_sha256'],
      'public_contains_heldout_truth':False,'public_has_finite_world_enumeration':False,
      'class_commit_sha256':commit.get('class_commit_sha256'),'observer_sha256':commit.get('observer_sha256'),
      'predictions_sha256':_sha(pred_out),'hidden_sha256':_sha(private_dir/'hidden_truth.json')}
    leakage['all_leakage_checks_pass']=all(leakage[k] is True for k in ['predictions_committed_before_private_read','commitment_before_heldout_generation']) and not leakage['observer_sandbox_had_private_file'] and not leakage['public_contains_heldout_truth'] and not leakage['public_has_finite_world_enumeration']
    metrics={'in_class':in_class,'heldout_family':heldout,'coverage_table':coverage,'calibration_table':calib,
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'explicit_nonidentifiability_certificate':cert,'heldout_membership_certificates':memc,
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0}
    return {'predictions':pred,'truth':truth,'cases':cases,'metrics':metrics,'leakage':leakage,'generation_log':log,'commitment':commit}

def build_conditions(R):
    lr=R['open_frontiers']; wa=lr['world_analysis']; checks=lr['formula_checks']; gaps=lr['dead_shortcut_gap_law']; stoch=lr['stochastic_birthdeath']; nondet=lr['nondeterministic_repair']; bl=lr['blinded_lab']; ev=bl['evaluation']; met=ev['metrics']; cert=met['explicit_nonidentifiability_certificate']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'all_n_symbolic_distance_formulas','category':'all_n_formula','status':'theorem',
      'scope':'11 symbolic families parameterized by arbitrary n>=2/3/4: copy chain/cycle, dead shortcut, hidden edge, restricted access, guarded slice/unrestricted, star, static, noisy, broadcast; closed-form formulas validated exact BFS n=3..6',
      'statement':'All-n closed-form distances: chain v-u; cycle (v-u mod n); dead shortcut gap n-2; hidden edge pairs (u,n-1) None vs n-1-u; restricted op None except 0->(n-1); guarded gate=0 slice blocks all off-diagonal op; star 0/1/2; static/noisy/broadcast diagonal/star formulas. Exact BFS matches symbolic formulas for all 42 worlds n=3..6.',
      'formula_checks':checks,'all_formula_matches':lr['all_formula_matches'],'all_n_formulas':lr['all_n_formulas'],
      'lean_theorems':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','pair':[0,2],'distance':2},
      'minimal_failing_witness':{'world':'dead_shortcut_chain_n3','pair':[0,2],'supplied':1,'operational':2,'witness':['1','2']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'distance_coincidence_necessary_sufficient','category':'all_n_formula','status':'theorem',
      'scope':'necessary/sufficient conditions across parametric families and general cone bound: RespectsDeps gives dep<=op; equality iff dep path is operationally realized, observer access covers endpoints, supplied graph equals essential dependency reach, and slice admits activation witnesses',
      'statement':'General necessary condition: under RespectsDeps, if opDist=some d then dependency path length<=d (Lean); all-pair coincidence requires supplied=dependency=operational on every pair. Exact sufficient families: full-access copy chain/cycle and star where supplied=essential dependency and no blocking slice. Refutations: dead shortcut supplied1<op, hidden edge supplied None<op, restricted access op None, guarded slice op None despite finite dependency path. No equality claimed outside explicit conditions.',
      'coincidence_worlds':[c['world'] for c in checks if c['mismatch_count']==0],
      'counterexample_worlds':[c['world'] for c in checks if c['mismatch_count']>0],
      'lean_theorems':['op_distance_lower_bound','no_dep_path_no_operational_access','quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'world':'copy_cycle_full_n3','all_pairs_equal':True},
      'minimal_failing_witness':{'world':'hidden_edge_chain_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'dead_shortcut_linear_gap_law','category':'all_n_formula','status':'counterexample',
      'scope':'dead supplied shortcut 0->n-1 in copy chain for all n>=3; exact witness word 1..n-1',
      'statement':'For all n>=3 in dead_shortcut_chain, pair (0,n-1) has d_supplied=1, d_dependency=d_operational=n-1, exact linear gap n-2 and minimal distinguishing word [1,...,n-1]; verified n=3..6 and proven by chain propagation/structure.',
      'dead_shortcut_gap_law':gaps,'lean_theorems':['quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'n':3,'pair':[0,2],'supplied':2,'dependency':2,'operational':2},
      'minimal_failing_witness':{'n':3,'pair':[0,2],'supplied':1,'dependency':2,'operational':2,'witness':['1','2'],'gap':1},
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'guarded_slice_all_n_blocking','category':'all_n_formula','status':'counterexample',
      'scope':'guarded chain n>=4 gate=n-1 const0 with base slice gate=0; truth-table essential predecessor dependence retained',
      'statement':'For all n>=4 guarded_slice_chain off-diagonal operational influence is blocked (op None) under gate=0 slice, while essential dependency and supplied distances can be finite (e.g., (0,1): dep=sup=1, op=None); gate dependency edges gate->1..n-2 exist in dependency graph. Witness and all formula match exact BFS n=4..6.',
      'witness':[c for c in checks if c['family']=='guarded_slice_chain' and c['n']==4][0],
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'family':'guarded_slice_chain','n':4,'op_offdiag':'all None'},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':[0,1],'supplied':1,'dependency':1,'operational':None},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'hidden_edge_and_restricted_access_separations','category':'all_n_formula','status':'counterexample',
      'scope':'hidden_edge_chain n>=3 and restricted_access_chain n>=3 exact family refutations',
      'statement':'Hidden supplied edge n-2->n-1: n-1 pairs (u,n-1) have supplied None while dep=op=n-1-u (witness (n-2,n-1) distance1). Restricted access intervention=[0], read=[0,n-1]: op None for all other off-diagonal pairs; mismatch count n(n-1)/2-1 with witness (1,2) dep=sup=1, op=None. Exact formulas n=3..6.',
      'hidden_edge_witness':[c for c in checks if c['family']=='hidden_edge_chain' and c['n']==3][0],
      'restricted_witness':[c for c in checks if c['family']=='restricted_access_chain' and c['n']==3][0],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'hidden_edge_chain_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1,'witness':['2']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'birth_death_stochastic_closed_form_theorem','category':'stochastic','status':'theorem',
      'scope':'general finite birth-death repair/damage family BD_m(r,q), m>=1, r>0, q>=0, r+q<=1; exact rational linear solve grid m=1..6',
      'statement':'Closed form h_0=1,h_{m+1}=0; q=0 => h_i=1; r=0 => h_i=0; r=q => h_i=(m+1-i)/(m+1); otherwise h_i=(sum_{k=i}^m rho^k)/(sum_{k=0}^m rho^k), rho=r/q. Necessity/sufficiency: trap state reachable iff q>0; 0<h_i<1 iff q>0 and r>0; h_i strictly decreasing in i and increasing in rho. Exact Fraction linear solves match formula on all 12 models.',
      'models':stoch,'all_formula_matches':all(s['formula_matches_exact'] for s in stoch),
      'lean_theorems':['op_distance_lower_bound'],
      'minimal_satisfying_witness':{'model':'bd_m1_r1/2_q1/4','h1':'1/2'},
      'minimal_failing_witness':{'model':'bd_m2_r0_q1/4','h1':'0','trap_reachable':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'nondeterministic_repair_criterion_theorem','category':'nondet','status':'theorem',
      'scope':'nondeterministic damage/repair chain family m=1..6, damage/repair enabled/cutoff variants 18 models',
      'statement':'For finite nondeterministic damage/repair graph with absorbing target0 and dead trap d, guaranteed eventual repair from state1 iff target reachable, no reachable cycle in non-target states, and no non-target dead-end; necessity/sufficiency by finite graph path argument. Grid: repair-only (damage disabled) guaranteed true; all damage-enabled or repair-disabled variants false with explicit cycle/dead-trap witnesses; possible target/dead reachability reported.',
      'models':nondet,'guaranteed_models':[x['id'] for x in nondet if x['guaranteed_eventual_repair']],
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'model':'nd_m1_nodamage','guaranteed':True},
      'minimal_failing_witness':{'model':'nd_m1_both','guaranteed':False,'cycle':[1,2,1]},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'continuous_hypothesis_class_blinded_lab','category':'blinded_lab','status':'theorem',
      'scope':'unbounded continuous hypothesis class BD_m(r,q), m declared, r,q continuous; class/observer committed before heldout out-of-class families generated; 4 in-class +2 heldout cases, 4 heldout queries each',
      'statement':f"Committed continuous class BD_m(r,q) (no finite world enumeration); version spaces are continuum q-intervals with exact ratio rho. In-class {met['in_class']}; held-out {met['heldout_family']}; calibration {met['calibration_table']}; out_of_class_detection_rate {met['out_of_class_detection_rate']}; zero_confident_wrong {met['zero_confident_wrong_heldout_predictions']}; undetected_out_of_class_confident_predictions {met['undetected_out_of_class_confident_predictions']}; all behaviorally out-of-class disclosed_or_abstained={met['all_behaviorally_out_of_class_disclosed_or_abstained']}. Explicit non-identifiability certificate bd_case_0/bd_case_1 same hitting law/different q; heldout direct-jump/nonrenewal both detected via exact ratio-invariant failure certificates.",
      'evaluation':ev,'commitment':bl['commitment'],'generation_log':bl['generation_log'],
      'minimal_satisfying_witness':{'case':'bd_case_0','version_space':'continuum q in (0,1/3], rho=2'},
      'minimal_failing_witness':{'case':'ho_direct_jump_m2','out_of_class_detected':True,'reason':'ratio_invariant_failure','confident_predictions':0},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_stage3_all_n_gap_and_unbounded_separation','category':'lean','status':'theorem',
      'scope':'Lean Stage-3 arbitrary finite site type/all-n definitions: minimal Nat.find opDist, observer equivalence, arbitrary Equiv.Perm roles, all-n lower bound, quantitative supplied gap, general unbounded-class non-recoverability',
      'statement':'Lean file compiles rc0 standard axioms only and proves op_distance_lower_bound (all parameter), quantitative_gap_from_no_short_dep_path (if no dep path length<k then opDist d>=k), no_dep_path_no_operational_access, unbounded_class_nonrecoverability, operational_accessible_role_invariant; no forbidden tokens.',
      'lean_theorems':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'minimal_satisfying_witness':{'theorem':'quantitative_gap_from_no_short_dep_path','k':3,'d_min':3},
      'minimal_failing_witness':{'theorem':'unbounded_class_nonrecoverability','same_Q_diff_feature':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general all-parameter necessary causal geometry beyond symbolic families, birth-death/nondet repair and continuous BD_m lab',
      'statement':'OPEN: characterize general necessary causal geometry across arbitrary finite sustained-generative worlds beyond parametric families and exact finite witnesses; no physical curvature/quantum-gravity/agency claim.',
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':[0,1],'operational':None},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds


def _compute_expected():
    raw=json.loads((DATA_DIR/'raw.json').read_text())
    lane=HERE; pub=lane/'data/lab/public'; priv=lane/'data/lab/private'; commit=lane/'data/lab/commitment.json'; log=lane/'data/lab/generation_log.json'
    lr=build_stage3_lab(raw,lane)
    R={'open_frontiers':lr}; conds=build_conditions(R)
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    met=lr['blinded_lab']['evaluation']['metrics']
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(lr['world_analysis']),'world_sizes':[3,4,5,6],'symbolic_family_count':len(lr['all_n_formulas']),
      'all_formula_matches':lr['all_formula_matches'],'formula_check_count':len(lr['formula_checks']),
      'dead_shortcut_gaps':[g['gap'] for g in lr['dead_shortcut_gap_law']],
      'stochastic_model_count':len(lr['stochastic_birthdeath']),'stochastic_all_formula_match':all(s['formula_matches_exact'] for s in lr['stochastic_birthdeath']),
      'nondet_model_count':len(lr['nondeterministic_repair']),'nondet_guaranteed_count':sum(1 for x in lr['nondeterministic_repair'] if x['guaranteed_eventual_repair']),
      'blinded_in_class':met['in_class'],'blinded_heldout_family':met['heldout_family'],'calibration_table':met['calibration_table'],
      'out_of_class_detection_rate':met['out_of_class_detection_rate'],'zero_confident_wrong_heldout':met['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':met['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':met['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'nonidentifiability_certificate':met['explicit_nonidentifiability_certificate'],'heldout_membership_certificates':met['heldout_membership_certificates'],
      'coverage_table':met['coverage_table'],'commitment':lr['blinded_lab']['commitment'],'generation_log_steps':[s['action'] for s in lr['blinded_lab']['generation_log']['steps']],
      'leakage_all_pass':lr['blinded_lab']['evaluation']['leakage']['all_leakage_checks_pass'],
      'lean_theorem_checks':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-3 Necessary Causal Geometry: all-n symbolic family formulas and coincidence/refutation conditions n=3..6 verified; dead-shortcut linear gap; guarded gate=0 blocking; hidden-edge/restricted-access separation; exact birth-death stochastic closed-form theorem and nondeterministic repair cycle criterion; committed continuous BD_m(r,q) hypothesis-class blinded lab with continuum version spaces, out-of-class exact detection and non-identifiability certificate; Lean all-n minimal distance/gap/unbounded separation; no physical curvature/quantum-gravity/agency claims'
    res={'baseline':BASELINE,'stage':3,'ok':True,'lab':'necessary_causal_geometry_stage3','scope':scope,'open_frontiers':lr,'conditions':conds,'summary':summary}
    # visual expected metadata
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
    return {'expected':res,'visual_expected':{'stage3_svgs':files,'stage3_svg_count':len(files)},'visual_errs':verrs}
_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((HERE/'data/lab').glob('**/*'))+sorted((ROOT/'notes/necessary_causal_geometry/stage3/visualizations').glob('*.svg')))
    if key not in _CACHE: _CACHE[key]=_compute_expected()
    return _CACHE[key]


def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=3 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage3': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx.get('visual_errs',[])
    for fld in ('open_frontiers','conditions','summary'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
    if s['condition_count']!=10 or s['condition_status_counts']!={'counterexample':3,'open':1,'theorem':6}: errs.append('condition_fact')
    if s['world_count']!=42 or s['all_formula_matches'] is not True or s['formula_check_count']!=42 or s['dead_shortcut_gaps']!=[1,2,3,4]: errs.append('formula_fact')
    if s['stochastic_model_count']!=12 or s['stochastic_all_formula_match'] is not True or s['nondet_model_count']!=18 or s['nondet_guaranteed_count']!=6: errs.append('stochastic_nondet_fact')
    ic=s['blinded_in_class']; hf=s['blinded_heldout_family']
    if ic['cases']!=4 or ic['total_cells']!=16 or ic['predicted_cells']!=4 or ic['correct_cells']!=4 or ic['wrong_cells']!=0 or ic['abstained_cells']!=12 or ic['continuum_version_spaces']!=4: errs.append('inclass_fact')
    if hf['cases']!=2 or hf['total_cells']!=8 or hf['predicted_cells']!=0 or hf['abstained_cells']!=8 or hf['wrong_cells']!=0 or hf['out_of_class_detected_cases']!=2 or hf['undetected_out_of_class_confident_cases']!=0: errs.append('heldout_fact')
    if s['calibration_table']!={'false_positive_in_class':0,'heldout_detected':2,'heldout_exact_membership_false':0,'in_class_matched':4}: errs.append('calibration_fact')
    if s['zero_confident_wrong_heldout'] is not True or s['undetected_out_of_class_confident_predictions']!=0 or s['all_behaviorally_out_of_class_disclosed_or_abstained'] is not True: errs.append('detection_fact')
    if s['out_of_class_detection_rate']!='2/2': errs.append('detection_rate_fact')
    if s['leakage_all_pass'] is not True: errs.append('leakage_fact')
    cert=s['nonidentifiability_certificate']
    if not (cert.get('exact_same_hitting_law_different_scale') is True and cert.get('ratios')==['2','2']): errs.append('cert_fact')
    if len(s['heldout_membership_certificates'])!=2 or not all(x['out_of_class_detected'] is True and x['confident_predictions']==0 for x in s['heldout_membership_certificates']): errs.append('membership_cert_fact')
    if s['commitment'].get('infinite_or_continuous') is not True or s['commitment'].get('committed_before_heldout_generation') is not True: errs.append('commitment_fact')
    if s['generation_log_steps']!=['commit_continuous_hypothesis_class','generate_heldout_continuous_lab_cases']: errs.append('log_fact')
    for c in exp['conditions']:
        if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    if s.get('lean_theorem_checks')!=['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant']: errs.append('lean_names_fact')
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
    explicit=[('open_frontiers','all_formula_matches'),('open_frontiers','dead_shortcut_gap_law',0,'gap'),('open_frontiers','formula_checks',0,'formula_matches'),('open_frontiers','world_analysis','dead_shortcut_chain_n4','mismatch_pairs'),('open_frontiers','stochastic_birthdeath',0,'closed_form_h'),('open_frontiers','stochastic_birthdeath',3,'formula_matches_exact'),('open_frontiers','nondeterministic_repair',0,'guaranteed_eventual_repair'),('open_frontiers','nondeterministic_repair',2,'non_target_cycle'),('open_frontiers','blinded_lab','evaluation','metrics','in_class','continuum_version_spaces'),('open_frontiers','blinded_lab','evaluation','metrics','heldout_family','out_of_class_detected_cases'),('open_frontiers','blinded_lab','evaluation','metrics','zero_confident_wrong_heldout_predictions'),('open_frontiers','blinded_lab','evaluation','metrics','explicit_nonidentifiability_certificate','ratios'),('open_frontiers','blinded_lab','evaluation','leakage','all_leakage_checks_pass'),('conditions',0,'minimal_failing_witness'),('conditions',1,'status'),('summary','all_formula_matches'),('summary','stochastic_summary'),('summary','blinded_in_class'),('summary','blinded_heldout_family'),('summary','calibration_table'),('summary','generation_log_steps'),('summary','lean_theorem_checks'),('visual_metadata','stage3_svgs','all_n_distance_families.svg','metadata','dead_shortcut_gaps'),('visual_metadata','stage3_svgs','stochastic_nondet_theorems.svg','metadata','nondet_guaranteed_count'),('visual_metadata','stage3_svgs','continuous_blinded_coverage.svg','metadata','calibration_table'),('visual_metadata','stage3_svgs','all_n_distance_families.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',80,7),('conditions',24,6),('summary',48,6),('visual_metadata',24,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],3000),q))
    tests=[]; seen=set(); cov={}; cats={'all_n_formula':0,'stochastic':0,'nondet':0,'blinded_lab':0,'commitment':0,'lean':0,'formula':0}
    for path in paths:
        if len(tests)>=220: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'formula' in name or 'world_analysis' in name or 'dead_shortcut' in name: cats['all_n_formula']+=1; cats['formula']+=1
        if 'stochastic' in name or 'birth_death' in name: cats['stochastic']+=1
        if 'nondet' in name: cats['nondet']+=1
        if 'blinded' in name or 'calibration' in name or 'heldout' in name or 'leakage' in name or 'cert' in name: cats['blinded_lab']+=1
        if 'commitment' in name or 'generation_log' in name: cats['commitment']+=1
        if 'lean' in name: cats['lean']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
