"""Stage-1 exact laboratory for intrinsic computational geometry (Dialectic II).

All certificates use integers and Fraction. The only clocked objects are explicitly
declared synchronous-round presentations used to state causal-depth lower bounds;
the foundational observation objects are unlabeled finite causal relations and local
observer trace interfaces.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from itertools import product
import json, random

BASELINE='a60a979'
ALPHABET=(0,1)

# ---------------------------------------------------------------------------
# Host graphs used as declared ground-truth geometric presentations.
# ---------------------------------------------------------------------------
def sites_of(dims, shape):
    if len(dims)==1:
        n=dims[0]
        return [(i,) for i in range(n)]
    assert len(dims)==2
    r,c=dims
    return [(i,j) for i in range(r) for j in range(c)]

def adjacency(dims, shape):
    S=sites_of(dims,shape); idx={s:i for i,s in enumerate(S)}; adj=[set() for _ in S]
    if len(dims)==1:
        n=dims[0]
        for s,(i,) in enumerate(S):
            nb=[i-1,i+1]
            if shape=='ring':
                nb=[(i-1)%n,(i+1)%n]
            for j in nb:
                if 0<=j<n and j!=i:
                    adj[s].add(idx[(j,)])
    else:
        r,c=dims
        for s,(i,j) in enumerate(S):
            nb=[(i-1,j),(i+1,j),(i,j-1),(i,j+1)]
            for (a,b) in nb:
                if shape=='torus': a%=r; b%=c
                if 0<=a<r and 0<=b<c and (a,b)!=(i,j):
                    adj[s].add(idx[(a,b)])
    return S, [sorted(x) for x in adj]

def all_pairs_distances(dims, shape):
    S,adj=adjacency(dims,shape); n=len(S); D=[]
    for s in range(n):
        d=[None]*n; d[s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if d[v] is None: d[v]=d[u]+1; q.append(v)
        assert all(x is not None for x in d); D.append(d)
    return D,adj

def diameter(dims,shape):
    D,_=all_pairs_distances(dims,shape)
    return max(max(row) for row in D)

def closed_neighborhoods(dims,shape):
    S,adj=adjacency(dims,shape)
    return [sorted(set(adj[i])|{i}) for i in range(len(S))]

# ---------------------------------------------------------------------------
# Unlabeled causal posets from declared synchronous grid-CA presentations.
# Event (t, site). Causal edge from layer t-1 site s to layer t site q iff
# s in radius-radius closed neighbourhood of q. Coordinates/names are erased
# in public_record; hidden ground truth is kept separately.
# ---------------------------------------------------------------------------
def causal_poset(dims, shape, radius, T, relabel_seed=None):
    S,adj=adjacency(dims,shape); N=len(S); D,_=all_pairs_distances(dims,shape)
    n=N*(T+1)
    def eid(t,s): return t*N+s
    base=set()
    for t in range(1,T+1):
        for q in range(N):
            for s in range(N):
                if D[s][q] <= radius:
                    base.add((eid(t-1,s),eid(t,q)))
    # transitive closure over layered DAG
    reach=[[False]*n for _ in range(n)]
    for t in range(1,T+1):
        for q in range(N):
            j=eid(t,q)
            preds=[s for s in range(N) if D[s][q]<=radius]
            for s in preds:
                i=eid(t-1,s); reach[i][j]=True
            # compose with earlier reachability
            for i in range(n):
                if any(reach[i][eid(t-1,s)] for s in preds):
                    reach[i][j]=True
    # relation bitmasks per source event (including irreflexive only)
    masks=[0]*n
    for i in range(n):
        m=0
        for j in range(n):
            if reach[i][j]: m|=1<<j
        masks[i]=m
    # relabeling for blinded public projection
    perm=list(range(n))
    if relabel_seed is not None:
        rng=random.Random(relabel_seed); rng.shuffle(perm)
    # new label of old event i is perm[i]; public relation in new labels
    pub_masks=[0]*n
    for i in range(n):
        for j in range(n):
            if reach[i][j]: pub_masks[perm[i]] |= 1<<perm[j]
    public={'n':n,'succ_masks':pub_masks}
    hidden={'dims':list(dims),'shape':shape,'radius':radius,'T':T,'sites':N,
            'dimension':len(dims),'base_edges':sorted([list(x) for x in base]),
            'closed_neighborhood_sizes':sorted(set(len(x) for x in closed_neighborhoods(dims,shape)))}
    return {'public':public,'hidden':hidden}

def poset_from_public(pub):
    n=pub['n']; masks=pub['succ_masks']
    rel=[[bool((masks[i]>>j)&1) for j in range(n)] for i in range(n)]
    return rel

# ---------------------------------------------------------------------------
# Label-free order invariants and exact Dilworth width.
# ---------------------------------------------------------------------------
def poset_invariants(pub):
    n=pub['n']; rel=poset_from_public(pub)
    # transitive relation sanity
    for i in range(n):
        assert not rel[i][i]
    # height (longest chain in event count)
    # topological order by layer not known; compute DP over DAG via Kosaraju-free Kahn on predecessors
    indeg=[sum(1 for i in range(n) if rel[i][j]) for j in range(n)]
    q=deque([j for j in range(n) if indeg[j]==0]); topo=[]
    rem=indeg[:]
    while q:
        u=q.popleft(); topo.append(u)
        for v in range(n):
            if rel[u][v]:
                rem[v]-=1
                if rem[v]==0: q.append(v)
    assert len(topo)==n
    h=[1]*n
    for u in topo:
        for v in range(n):
            if rel[u][v] and h[u]+1>h[v]: h[v]=h[u]+1
    height=max(h)
    mins=[j for j in range(n) if not any(rel[i][j] for i in range(n))]
    maxs=[i for i in range(n) if not any(rel[i][j] for j in range(n))]
    comp=sum(1 for i in range(n) for j in range(n) if rel[i][j])
    # covers = transitive reduction
    covers={}
    indeg_covers=[0]*n
    for i in range(n):
        for j in range(n):
            if not rel[i][j]: continue
            if any(rel[i][k] and rel[k][j] for k in range(n)): continue
            covers.setdefault(j,[]).append(i); indeg_covers[j]+=1
    max_cover_in=max(indeg_covers) if indeg_covers else 0
    # exact pairwise cover-intersection intersection profile (label-free invariant)
    pred_sets=[set(covers.get(j,[])) for j in range(n)]
    from collections import Counter
    inter=Counter()
    for j in range(n):
        for l in range(j+1,n):
            if pred_sets[j] or pred_sets[l]:
                inter[len(pred_sets[j]&pred_sets[l])]+=1
    pred_inter={str(k):inter[k] for k in sorted(inter)}
    # width via Dilworth: max antichain = n - max matching in bipartite reachability graph
    matchR=[-1]*n
    def augment(u,seen):
        for v in range(n):
            if rel[u][v] and not seen[v]:
                seen[v]=True
                if matchR[v]==-1 or augment(matchR[v],seen):
                    matchR[v]=u; return True
        return False
    mm=0
    for u in range(n):
        if augment(u,[False]*n): mm+=1
    width=n-mm
    total_pairs=n*(n-1)//2
    return {'n_events':n,'height':height,'minimal_count':len(mins),'maximal_count':len(maxs),
            'comparable_pairs':comp,'comparable_fraction':str(Fraction(comp,total_pairs)) if total_pairs else '0',
            'max_antichain_width':width,'max_cover_in_degree':max_cover_in,
            'cover_in_degree_profile':sorted(indeg_covers),'cover_out_degree_profile':sorted(len(covers.get(i,[])) for i in range(n)),
            'cover_pred_intersection_profile':pred_inter,
            'max_cover_out_degree':max((len(covers.get(i,[])) for i in range(n)),default=0)}

def reconstruct_dimension_radius1_family(pub):
    inv=poset_invariants(pub)
    if inv['max_cover_in_degree']<=3: return 1, inv
    return 2, inv

# ---------------------------------------------------------------------------
# Blinded generator / observer / evaluator corpus.
# ---------------------------------------------------------------------------
def build_blinded_corpus():
    cases=[]
    for N in (5,6,7,8):
        for shape in ('path','ring'):
            cases.append((f'1d_{shape}_{N}',(N,),shape,1,2))
    for dims in ((3,3),(3,4),(4,4)):
        for shape in ('grid','torus'):
            cases.append((f'2d_{shape}_{dims[0]}x{dims[1]}',dims,shape,1,2))
    # ambiguity controls: 1D radius 2 matches 2D radius-1 cover degree
    cases.append(('ambiguity_1d_ring9_r2',(9,),'ring',2,2))
    cases.append(('ambiguity_1d_path9_r2',(9,),'path',2,2))
    public_records=[]; hidden={}; predictions={}; invariants={}
    opaque_ids=[f'case_{i:02d}' for i in range(len(cases))]
    for i,(name,dims,shape,radius,T) in enumerate(cases):
        cid=opaque_ids[i]
        cp=causal_poset(dims,shape,radius,T,relabel_seed=1000+i)
        public_records.append({'case_id':cid,'public':cp['public']})
        hidden[cid]={'name':name,'dims':list(dims),'shape':shape,'radius':radius,'T':T,'dimension':len(dims),'ambiguous_control':name.startswith('ambiguity_')}
    # predictions BEFORE reveal: observer sees only opaque public records
    for rec in public_records:
        pred,inv=reconstruct_dimension_radius1_family(rec['public'])
        predictions[rec['case_id']]={'predicted_dimension':pred,'max_cover_in_degree':inv['max_cover_in_degree']}
        invariants[rec['case_id']]=inv
    # score after reveal
    score=[]
    for cid,h in hidden.items():
        if h['ambiguous_control']:
            score.append({'case_id':cid,'ground_truth_dimension':h['dimension'],'predicted_dimension':predictions[cid]['predicted_dimension'],'scored':False,'note':'restricted one-feature classifier ambiguous'})
        else:
            ok=predictions[cid]['predicted_dimension']==h['dimension']
            score.append({'case_id':cid,'ground_truth_dimension':h['dimension'],'predicted_dimension':predictions[cid]['predicted_dimension'],'scored':True,'correct':ok})
    # relabeling invariance test: observer signature invariant under public relabeling
    inv_relabel=[]
    for i,(name,dims,shape,radius,T) in enumerate(cases):
        cid=opaque_ids[i]
        cp2=causal_poset(dims,shape,radius,T,relabel_seed=5000+i)
        inv2=poset_invariants(cp2['public']); inv1=invariants[cid]
        inv_relabel.append({'case_id':cid,'invariant_under_relabel':inv1==inv2})
    return {'cases':len(cases),'scored_cases':sum(1 for x in score if x['scored']),'correct_scored':sum(1 for x in score if x.get('correct')),
            'records':public_records,'predictions':predictions,'hidden':hidden,'score':score,'invariants':invariants,'relabel_tests':inv_relabel}

# ---------------------------------------------------------------------------
# Resource-bounded geometric separation: synchronous OR-all local protocol.
# One input and one output per site, radius-1 local updates, 1-bit state/message.
# Exact causal depth = host graph diameter for OR-all (sensitivity all pairs).
# ---------------------------------------------------------------------------
def or_flood_support(n_sites,adj,T):
    # support[t][v] bitmask of input sites influencing v within t local rounds
    sup=[1<<v for v in range(n_sites)]
    hist=[sup[:]]
    for _ in range(T):
        nxt=[]
        for v in range(n_sites):
            m=1<<v
            for w in adj[v]: m|=sup[w]
            nxt.append(m)
        sup=nxt; hist.append(sup[:])
    return hist

def resource_separation_table(maxn=7):
    rows=[]
    for n in range(2,maxn+1):
        N=n*n
        Dg,_=all_pairs_distances((n,n),'grid'); dg=max(max(r) for r in Dg)
        Dp,adjp=all_pairs_distances((N,),'path'); dp=max(max(r) for r in Dp)
        Dr,adjr=all_pairs_distances((N,),'ring'); dr=max(max(r) for r in Dr)
        # exact OR propagation support: earliest t where every site sees all N sources
        # linear-time compute by simulation of bitmasks for reachability radius
        def earliest(adj):
            sup=[1<<v for v in range(N)]; full=(1<<N)-1; t=0
            while not all(m==full for m in sup):
                nxt=[]
                for v in range(N):
                    m=1<<v
                    for w in adj[v]: m|=sup[w]
                    nxt.append(m)
                sup=nxt; t+=1
                assert t<=N+1
            return t
        tg=earliest(adjacency((n,n),'grid')[1]); tp=earliest(adjp); tr=earliest(adjr)
        rows.append({'n':n,'sites':N,'grid_diameter':dg,'orbit_grid':tg,
                     'path_diameter':dp,'orbit_path':tp,'ring_diameter':dr,'orbit_ring':tr,
                     'path_vs_grid_ratio':str(Fraction(dp,dg)),'ring_vs_grid_ratio':str(Fraction(dr,dg)),
                     'path_strictly_larger':dp>dg,'ring_strictly_larger':dr>dg})
    central={'architecture':'single-site co-located ports with N-bit local memory',
             'sites':1,'local_memory_bits':'N','communication_rounds_to_compute_or_all':0,
             'note':'geometric separation disappears when ports are co-located and memory is unconstrained'}
    return {'rows':rows,'max_degree':{'grid':4,'path':2,'ring':2},'local_state_bits':1,'message_bits_per_edge_per_round':1,
            'centralized_degeneracy':central,
            'first_path_gap_n':next(x['n'] for x in rows if x['path_strictly_larger']),
            'first_ring_gap_n':next((x['n'] for x in rows if x['ring_strictly_larger']),None)}

# ---------------------------------------------------------------------------
# Local-observer indistinguishability (OR-flooding CA, observer sees own bit).
# ---------------------------------------------------------------------------
def local_observer_trace(dims,shape,observer_site,T):
    S,adj=adjacency(dims,shape); N=len(S)
    st=[False]*N; st[observer_site]=True; trace=[st[observer_site]]
    for _ in range(T):
        nxt=[bool(st[v] or any(st[w] for w in adj[v])) for v in range(N)]
        st=nxt; trace.append(st[observer_site])
    return {'trace':[bool(x) for x in trace],'final_active_sites':sum(st),'final_state':st}
def local_indistinguishability():
    T=3
    one=local_observer_trace((9,),'path',4,T)
    two=local_observer_trace((9,9),'grid',4*9+4,T)
    # grid observer index for (4,4)=4*9+4
    return {'T':T,'1d_path_9':one,'2d_grid_9x9':two,
            'same_observer_trace':one['trace']==two['trace'],
            'different_global_active_counts':one['final_active_sites']!=two['final_active_sites'],
            'different_ground_truth_dimensions':True,
            'observer_class':'single-site passive OR-flood trace for T=3'}

# ---------------------------------------------------------------------------
# Trace-language sequentialization counterexample.
# ---------------------------------------------------------------------------
def trace_sequentialization_example():
    # prefix-closed language generated by two traces [0,1] and [1,0]
    traces=[(),(0,),(1,),(0,1),(1,0)]
    # prefix-tree sequential machine: states = traces, transitions append
    transitions={}
    for tr in traces:
        for a in ALPHABET:
            transitions[(tr,a)] = tr+(a,) if (tr+(a,)) in traces else None
    # verify prefix closure
    prefix_closed=all(tr[:k] in traces for tr in traces for k in range(len(tr)+1))
    return {'alphabet':list(ALPHABET),'traces':[list(t) for t in traces],'prefix_closed':prefix_closed,
            'sequential_states':len(traces),'sequential_active_width':1,
            'concurrent_pomset_width':2,'trace_language_equivalence_classes':1,
            'note':'the same trace language is realized by a width-1 prefix machine though its two generator events can be concurrent with width 2'}

# ---------------------------------------------------------------------------
# Dimension invariant comparison corpus.
# ---------------------------------------------------------------------------
def dimension_invariant_corpus():
    specs=[('path9_r1',(9,),'path',1,2),('ring9_r1',(9,),'ring',1,2),
           ('grid3x3_r1',(3,3),'grid',1,2),('torus3x3_r1',(3,3),'torus',1,2),
           ('ring9_r2',(9,),'ring',2,2),('path9_r2',(9,),'path',2,2)]
    rows=[]
    for name,dims,shape,rad,T in specs:
        cp=causal_poset(dims,shape,rad,T,relabel_seed=7)
        inv=poset_invariants(cp['public'])
        rows.append({'case':name,'dimension':len(dims),'radius':rad,
                     'height':inv['height'],'minimal_count':inv['minimal_count'],'maximal_count':inv['maximal_count'],
                     'max_antichain_width':inv['max_antichain_width'],'max_cover_in_degree':inv['max_cover_in_degree'],
                     'comparable_fraction':inv['comparable_fraction'],'comparable_pairs':inv['comparable_pairs']})
    return {'rows':rows}

# ---------------------------------------------------------------------------
# Observer-power hierarchy on the same small corpus.
# ---------------------------------------------------------------------------
def observer_equivalence_corpus():
    specs=[('path9_r1',(9,),'path',1,2),('ring9_r1',(9,),'ring',1,2),
           ('grid3x3_r1',(3,3),'grid',1,2),('torus3x3_r1',(3,3),'torus',1,2),
           ('ring9_r2',(9,),'ring',2,2)]
    records=[]
    for name,dims,shape,rad,T in specs:
        cp=causal_poset(dims,shape,rad,T,relabel_seed=11)
        inv=poset_invariants(cp['public'])
        # local trace at a declared central observer under OR flood (same for all)
        S,adj=adjacency(dims,shape); obs=len(S)//2
        lt=local_observer_trace(dims,shape,obs,T)['trace']
        records.append({'case':name,'local_trace':lt,'max_cover_in_degree':inv['max_cover_in_degree'],
                        'full_signature':json.dumps(inv,sort_keys=True)})
    def classes(key):
        groups={}
        for r in records: groups.setdefault(str(r[key]),[]).append(r['case'])
        return {'count':len(groups),'groups':groups}
    return {'records':[{k:r[k] for k in ('case','max_cover_in_degree')} for r in records],
            'local_trace_classes':classes('local_trace'),
            'cover_degree_classes':classes('max_cover_in_degree'),
            'full_order_signature_classes':classes('full_signature')}

# ---------------------------------------------------------------------------
# Build all stage-1 results.
# ---------------------------------------------------------------------------
def build_results():
    blind=build_blinded_corpus()
    res=resource_separation_table(6)
    lio=local_indistinguishability()
    trace=trace_sequentialization_example()
    dims=dimension_invariant_corpus()
    eq=observer_equivalence_corpus()
    # count "ambiguity" witnesses where 1D radius2 and 2D radius1 share max cover degree
    amb=[r for r in dims['rows'] if r['case']=='ring9_r2'][0]
    amb2=[r for r in dims['rows'] if r['case']=='grid3x3_r1'][0]
    summary={
      'blinded_cases':blind['cases'],'blinded_scored':blind['scored_cases'],'blinded_correct':blind['correct_scored'],
      'relabel_invariant_all':all(x['invariant_under_relabel'] for x in blind['relabel_tests']),
      'resource_rows':len(res['rows']),'first_path_gap_n':res['first_path_gap_n'],'first_ring_gap_n':res['first_ring_gap_n'],
      'max_cover_1d_r2':amb['max_cover_in_degree'],'max_cover_2d_r1':amb2['max_cover_in_degree'],
      'local_trace_same':lio['same_observer_trace'],'local_trace_active_1d':lio['1d_path_9']['final_active_sites'],
      'local_trace_active_2d':lio['2d_grid_9x9']['final_active_sites'],
      'trace_sequential_states':trace['sequential_states'],'trace_prefix_closed':trace['prefix_closed'],
      'observer_local_classes':eq['local_trace_classes']['count'],
      'observer_cover_classes':eq['cover_degree_classes']['count'],
      'observer_full_classes':eq['full_order_signature_classes']['count'],
    }
    return {'baseline':BASELINE,'stage':1,'ok':True,'lab':'geometry_emergence_stage1',
      'model_scope':'declared synchronous-round presentations for causal-depth/CA experiments; unlabeled causal posets and local trace observers for reconstruction; no primitive clock assumed in foundational observation layer; all numbers exact integers/Fractions',
      'blinded_reconstruction':blind,'resource_separation':res,'local_indistinguishability':lio,
      'trace_sequentialization':trace,'dimension_invariants':dims,'observer_equivalence':eq,'summary':summary}
