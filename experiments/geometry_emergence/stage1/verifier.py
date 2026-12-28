"""Independent verifier for Geometry Emergence Stage 1."""
from __future__ import annotations
from collections import deque, Counter
from fractions import Fraction
from itertools import product
import copy, json, re

BASELINE='a60a979'
GOOD_AX=set()

def _adj_1d(n,ring=False):
    return [sorted(set(([(i-1)%n,(i+1)%n] if ring else [j for j in (i-1,i+1) if 0<=j<n]) ) - {i}) for i in range(n)]
def _adj_2d(r,c,torus=False,grid_filter=True):
    out=[]
    for i in range(r):
        for j in range(c):
            nb=[]
            for a,b in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
                if torus: a%=r; b%=c
                if 0<=a<r and 0<=b<c and (a,b)!=(i,j): nb.append(a*c+b)
            out.append(sorted(set(nb)))
    return out
def _host(dims,shape):
    if len(dims)==1:
        n=dims[0]
        return _adj_1d(n,shape=='ring')
    r,c=dims; return _adj_2d(r,c,shape=='torus')

def _dist_diam(adj):
    n=len(adj); best=0
    for s in range(n):
        d=[-1]*n; d[s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if d[v]<0: d[v]=d[u]+1; q.append(v)
        assert all(x>=0 for x in d); best=max(best,max(d))
    return best

def _floyd_reach(adj):
    n=len(adj); R=[]
    for s in range(n):
        d=[float('inf')]*n; d[s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if d[v]==float('inf'): d[v]=d[u]+1; q.append(v)
        R.append(d)
    return R

def _poset(dims,shape,rad,T,seed=None):
    S=len(_host(dims,shape)); adj=_host(dims,shape)
    dist=[[None]*S for _ in range(S)]
    for s in range(S):
        d=[-1]*S; d[s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if d[v]<0: d[v]=d[u]+1; q.append(v)
        dist[s]=d
    N=S*(T+1); masks=[0]*N
    def ix(t,s): return t*S+s
    for t in range(1,T+1):
        for q in range(S):
            j=ix(t,q)
            for s in range(S):
                if dist[s][q]<=rad:
                    i=ix(t-1,s)
                    # all predecessors of i plus i reach j
                    for a in range(N):
                        if a==i or (masks[a]>>i)&1: masks[a]|=1<<j
    # Note: masks may need closure across earlier layers; above loop accumulates predecessors already transitively
    return N,masks

def _invariants(N,masks):
    rel=lambda i,j: bool((masks[i]>>j)&1)
    indeg=[sum(1 for i in range(N) if rel(i,j)) for j in range(N)]
    out=[sum(1 for j in range(N) if rel(i,j)) for i in range(N)]
    # Kahn topological longest chain
    rem=indeg[:]; q=deque([j for j in range(N) if rem[j]==0]); topo=[]
    while q:
        u=q.popleft(); topo.append(u)
        for v in range(N):
            if rel(u,v):
                rem[v]-=1
                if rem[v]==0: q.append(v)
    assert len(topo)==N
    h=[1]*N
    for u in topo:
        for v in range(N):
            if rel(u,v): h[v]=max(h[v],h[u]+1)
    mins=sum(1 for x in indeg if x==0); maxs=sum(1 for x in out if x==0)
    comps=sum(out)
    covers_in=[[] for _ in range(N)]; covers_out=[[] for _ in range(N)]
    for i in range(N):
        for j in range(N):
            if not rel(i,j): continue
            if any(rel(i,k) and rel(k,j) for k in range(N)): continue
            covers_in[j].append(i); covers_out[i].append(j)
    prof=Counter(len(covers_in[j]) for j in range(N))
    inter=Counter()
    for j in range(N):
        for l in range(j+1,N):
            if covers_in[j] or covers_in[l]:
                inter[len(set(covers_in[j])&set(covers_in[l]))]+=1
    # max antichain by Dilworth: n - max matching
    match=[-1]*N
    def aug(u,vis):
        for v in range(N):
            if rel(u,v) and not vis[v]:
                vis[v]=True
                if match[v]<0 or aug(match[v],vis): match[v]=u; return True
        return False
    mm=sum(1 for u in range(N) if aug(u,[False]*N))
    return {'n_events':N,'height':max(h),'minimal_count':mins,'maximal_count':maxs,
            'comparable_pairs':comps,'comparable_fraction':str(Fraction(comps,N*(N-1)//2)) if N>1 else '0',
            'max_antichain_width':N-mm,'max_cover_in_degree':max(prof) if prof else 0,
            'max_cover_out_degree':max((len(covers_out[i]) for i in range(N)),default=0),
            'cover_in_degree_profile':sorted(prof.elements()),
            'cover_out_degree_profile':sorted(len(covers_out[i]) for i in range(N)),
            'cover_pred_intersection_profile':{str(k):inter[k] for k in sorted(inter)}}

def _expected_summary():
    # resource rows n=2..6 independent diameter/OR support
    rows=[]
    for n in range(2,7):
        N=n*n
        ag=_host((n,n),'grid'); ap=_adj_1d(N,False); ar=_adj_1d(N,True)
        dg=_dist_diam(ag); dp=_dist_diam(ap); dr=_dist_diam(ar)
        # OR propagation support: bitset expansion until all sources seen
        def orbit(adj):
            sup=[1<<i for i in range(N)]; t=0; full=(1<<N)-1
            while any(x!=full for x in sup):
                sup=[(1<<v)|sum_or(sup[w] for w in adj[v]) for v in range(N)]; t+=1
            return t
        rows.append({'n':n,'sites':N,'grid_diameter':dg,'orbit_grid':orbit(ag),
                     'path_diameter':dp,'orbit_path':orbit(ap),'ring_diameter':dr,'orbit_ring':orbit(ar),
                     'path_vs_grid_ratio':str(Fraction(dp,dg)),'ring_vs_grid_ratio':str(Fraction(dr,dg)),
                     'path_strictly_larger':dp>dg,'ring_strictly_larger':dr>dg})
    return rows

def sum_or(vals):
    x=0
    for v in vals: x|=v
    return x

def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=1 or pkg.get('baseline')!=BASELINE: errs.append('header')
    s=pkg.get('summary',{})
    exp={'blinded_cases':16,'blinded_scored':14,'blinded_correct':14,'relabel_invariant_all':True,
         'resource_rows':5,'first_path_gap_n':2,'first_ring_gap_n':4,
         'max_cover_1d_r2':5,'max_cover_2d_r1':5,'local_trace_same':True,
         'local_trace_active_1d':7,'local_trace_active_2d':25,
         'trace_sequential_states':5,'trace_prefix_closed':True,
         'observer_local_classes':1,'observer_cover_classes':2,'observer_full_classes':5}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    # independent resource rows
    rows=_expected_summary(); rr=pkg.get('resource_separation',{}).get('rows',[])
    if rr!=rows: errs.append('resource_rows_mismatch')
    if pkg.get('resource_separation',{}).get('centralized_degeneracy',{}).get('communication_rounds_to_compute_or_all')!=0: errs.append('centralized')
    # independent local indistinguishability
    T=3
    def trace(adj,N,obs):
        st=[False]*N; st[obs]=True; tr=[st[obs]]
        for _ in range(T):
            st=[st[v] or any(st[w] for w in adj[v]) for v in range(N)]; tr.append(st[obs])
        return tr,sum(st)
    tr1,a1=trace(_adj_1d(9,False),9,4); tr2,a2=trace(_host((9,9),'grid'),81,40)
    if not (tr1==tr2 and a1!=a2): errs.append('local_trace_not_identical')
    lio=pkg.get('local_indistinguishability',{})
    if lio.get('1d_path_9',{}).get('trace')!=[True]*4 or lio.get('2d_grid_9x9',{}).get('trace')!=[True]*4: errs.append('local_trace_data')
    if lio.get('1d_path_9',{}).get('final_active_sites')!=a1 or lio.get('2d_grid_9x9',{}).get('final_active_sites')!=a2: errs.append('local_active_counts')
    # trace sequentialization
    ts=pkg.get('trace_sequentialization',{})
    if ts.get('sequential_states')!=5 or ts.get('prefix_closed') is not True or ts.get('sequential_active_width')!=1 or ts.get('concurrent_pomset_width')!=2: errs.append('trace_seq')
    # independent dimension invariants recomputation for all 6 cases
    specs=[('path9_r1',(9,),'path',1,2),('ring9_r1',(9,),'ring',1,2),('grid3x3_r1',(3,3),'grid',1,2),('torus3x3_r1',(3,3),'torus',1,2),('ring9_r2',(9,),'ring',2,2),('path9_r2',(9,),'path',2,2)]
    dimrows={x['case']:x for x in pkg.get('dimension_invariants',{}).get('rows',[])}
    for name,dims,shape,rad,T0 in specs:
        N,masks=_poset(dims,shape,rad,T0); inv=_invariants(N,masks); got=dimrows.get(name,{})
        for k in ('height','minimal_count','maximal_count','max_antichain_width','max_cover_in_degree','comparable_pairs','comparable_fraction'):
            if got.get(k)!=inv[k]: errs.append('dim:%s:%s'%(name,k))
    # blinded records: public must not leak geometry; predictions recomputed from public invariants
    br=pkg.get('blinded_reconstruction',{})
    recs=br.get('records',[]); preds=br.get('predictions',{})
    if len(recs)!=16: errs.append('blind_count')
    for rec in recs:
        cid=rec.get('case_id','')
        if set(rec.keys())!={'case_id','public'}: errs.append('record_schema:'+str(cid))
        if not (isinstance(cid,str) and re.fullmatch(r'case_\d{2}', cid)): errs.append('leak_case_id:'+str(cid))
        pub=rec.get('public',{})
        if set(pub.keys())!={'n','succ_masks'}: errs.append('leak:'+str(cid))
        N=pub['n']; masks=pub['succ_masks']
        if len(masks)!=N: errs.append('relation_len:'+rec.get('case_id','?'))
        inv=_invariants(N,masks)
        pr=1 if inv['max_cover_in_degree']<=3 else 2
        if preds.get(rec['case_id'],{}).get('predicted_dimension')!=pr: errs.append('prediction:'+rec['case_id'])
        if preds.get(rec['case_id'],{}).get('max_cover_in_degree')!=inv['max_cover_in_degree']: errs.append('pred_inv:'+rec['case_id'])
        if br.get('invariants',{}).get(rec['case_id'])!=inv: errs.append('record_invariant:'+rec['case_id'])
    # scored count/correct
    if br.get('correct_scored')!=14 or br.get('scored_cases')!=14: errs.append('blind_score')
    # specific ambiguity witness: 1D ring9 radius2 and 2D torus3x3 radius1 share max cover 5 yet distinct invariant profile
    r2=dimrows.get('ring9_r2',{}); t3=dimrows.get('torus3x3_r1',{})
    if not (r2.get('max_cover_in_degree')==5 and t3.get('max_cover_in_degree')==5): errs.append('ambig_cover')
    # observer equivalence independent counts
    obs_specs=[('path9_r1',(9,),'path',1,2),('ring9_r1',(9,),'ring',1,2),('grid3x3_r1',(3,3),'grid',1,2),('torus3x3_r1',(3,3),'torus',1,2),('ring9_r2',(9,),'ring',2,2)]
    sigs={'local':set(),'cover':set(),'full':set()}
    for name,dims,shape,rad,T0 in obs_specs:
        adj=_host(dims,shape); N=len(adj); Np,masks=_poset(dims,shape,rad,T0)
        inv=_invariants(Np,masks)
        # central observer OR-flood trace
        obs=len(adj)//2; st=[False]*N; st[obs]=True; tr=[st[obs]]
        for _ in range(T0):
            st=[st[v] or any(st[w] for w in adj[v]) for v in range(N)]; tr.append(st[obs])
        sigs['local'].add(tuple(tr)); sigs['cover'].add(inv['max_cover_in_degree']); sigs['full'].add(json.dumps(inv,sort_keys=True))
    if len(sigs['local'])!=1 or len(sigs['cover'])!=2 or len(sigs['full'])!=5: errs.append('observer_classes')
    # tool invariant
    if pkg.get('baseline')!=BASELINE: errs.append('baseline')
    return not errs, {'errors':errs}

def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False))
    add('baseline',lambda p:p.__setitem__('baseline','deadbeef'))
    add('summary_blind',lambda p:p['summary'].__setitem__('blinded_correct',0))
    add('summary_resource',lambda p:p['summary'].__setitem__('first_path_gap_n',3))
    add('summary_trace',lambda p:p['summary'].__setitem__('trace_sequential_states',4))
    add('summary_observer',lambda p:p['summary'].__setitem__('observer_full_classes',4))
    add('resource_row',lambda p:p['resource_separation']['rows'][0].__setitem__('grid_diameter',99))
    add('local_trace_data',lambda p:p['local_indistinguishability']['1d_path_9'].__setitem__('final_active_sites',99))
    add('dim_invariant',lambda p:next(x for x in p['dimension_invariants']['rows'] if x['case']=='ring9_r2').__setitem__('max_cover_in_degree',3))
    add('blinded_leak',lambda p:p['blinded_reconstruction']['records'][0]['public'].__setitem__('dims',[5]))
    add('blinded_case_id_leak',lambda p:p['blinded_reconstruction']['records'][0].__setitem__('case_id','1d_path_5'))
    add('blinded_prediction',lambda p:p['blinded_reconstruction']['predictions']['case_00'].__setitem__('predicted_dimension',2))
    add('relation_mask_corrupt',lambda p:p['blinded_reconstruction']['records'][0]['public']['succ_masks'].__setitem__(0,0))
    add('trace_prefix',lambda p:p['trace_sequentialization'].__setitem__('prefix_closed',False))
    add('centralized',lambda p:p['resource_separation']['centralized_degeneracy'].__setitem__('communication_rounds_to_compute_or_all',3))
    return {'count':len(tests),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
