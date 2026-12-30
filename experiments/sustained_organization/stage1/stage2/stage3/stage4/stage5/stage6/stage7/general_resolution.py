"""Stage-7 general resolution generator: rule general-k, async realizability, finite-state thresholds, partial-control criteria."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from collections import deque
import hashlib, json
RULE_TABLE=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def _rule_eval(r,s,p): return RULE_TABLE[r][s*2+p]
def _truth_table(r): return sum(_rule_eval(r,s,p)<<(s*2+p) for s in (0,1) for p in (0,1))
TABLE_TO_RULE={_truth_table(r):r for r in range(8)}
def _comp_rule(g,h,kind):
    out=0
    for s in (0,1):
        for p in (0,1):
            hs=_rule_eval(h,s,p)
            val=_rule_eval(g,hs,p) if kind==0 else _rule_eval(g,s,hs)
            out|=val<<(s*2+p)
    return TABLE_TO_RULE.get(out,None)
def library_closed_composition(L):
    rules=[r for r in range(8) if (L>>r)&1]
    for g in rules:
        for h in rules:
            for kind in (0,1):
                t=_comp_rule(g,h,kind)
                if t is None or not ((L>>t)&1): return False
    return True
def rule_closure(r):
    S={r}; changed=True
    while changed:
        changed=False
        for a in list(S):
            for b in list(S):
                for kind in (0,1):
                    t=_comp_rule(a,b,kind)
                    if t is not None and t not in S: S.add(t); changed=True
    return sorted(S)

# ---------- general-k rule-library study ----------
def _nb(topo,k,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    return [j for j in range(k) if j!=i]
_AUTOS={}
def _autos(topo,k):
    key=(topo,k)
    if key in _AUTOS: return _AUTOS[key]
    base=[_nb(topo,k,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    _AUTOS[key]=out; return out
def _micro(k,topo,rules):
    nbs=[_nb(topo,k,i) for i in range(k)]; N=1<<k; F=[0]*N
    for s in range(N):
        y=0
        for i in range(k):
            par=0
            for j in nbs[i]: par^=(s>>j)&1
            if _rule_eval(rules[i],(s>>i)&1,par): y|=1<<i
        F[s]=y
    return F
def _map_depth(k,topo,rules,depth):
    F=_micro(k,topo,rules)
    for _ in range(1,depth): F=[F[s] for s in F]
    return F
def _classify_general(F,k,topo):
    N=len(F); V=set(range(1,N-1))
    closed=all(F[s] in V for s in V)
    static=any(s in V and F[s]==s for s in V)
    seen=set(); periodic=False
    for s in range(N):
        if s in seen: continue
        path=[]; pos={}; x=s
        while x not in pos and x not in seen:
            pos[x]=len(path); path.append(x); x=F[x]
        if x in pos:
            c=path[pos[x]:]
            if len(c)>=2 and all(y in V for y in c): periodic=True
        seen.update(path)
    def reachV(x):
        if x in V: return True
        for _ in range(N):
            x=F[x]
            if x in V: return True
        return False
    repair=all(reachV(s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        seenx=set(); x=F[seed]
        for _ in range(N):
            if x in seenx: break
            seenx.add(x)
            if x in V and x!=seed and F[x]==x and all(reachV(x^(1<<i)) for i in range(k)):
                gen=True; break
            x=F[x]
        if gen: break
    role=False
    def act(s,p):
        o=0
        for i in range(k):
            if (s>>i)&1: o|=1<<p[i]
        return o
    for p in _autos(topo,k):
        if all(p[i]==i for i in range(k)): continue
        if all(F[act(s,p)]==act(F[s],p) for s in range(N)): role=True; break
    return {'distinction_closed':bool(closed),'static_viable':bool(static),'periodic_viable':bool(periodic),
            'repairable':bool(repair),'generative':bool(gen),'role_replaceability':bool(role)}
def _res_row(k,topo,depth):
    comm=(1 if k==2 else 2) if topo=='ring' else (1 if k==2 else (2 if k==3 else 3))
    return (k,k,comm,depth,1 if topo=='complete' else 0)
def _res_le(a,b): return all(x<=y for x,y in zip(a,b))
def rule_general_k_study():
    kvals=[2,3,4,5,6]; profiles={}; rows={}
    for k in kvals:
        for topo in ('ring','complete'):
            for depth in (1,2):
                for r in range(8):
                    F=_map_depth(k,topo,[r]*k,depth); p=_classify_general(F,k,topo)
                    key=f'k{k}_{topo}_d{depth}_r{r}'; profiles[key]=p
                    rows[(k,topo,depth,r)]=p
    # minimal failure witness for rules 3..7
    bad={}
    for r in range(3,8):
        best=None
        for k in kvals:
            cls=[(topo,d) for topo in ('ring','complete') for d in (1,2)]
            for c1 in cls:
                for c2 in cls:
                    if not _res_le(_res_row(k,*c1),_res_row(k,*c2)): continue
                    for p in PROPS:
                        # prefer lower/upper with different k? minimal k first, lower depth small
                        if rows[(k,c1[0],c1[1],r)][p] and not rows[(k,c2[0],c2[1],r)][p]:
                            key=(k,c1[0],c1[1],c2[0],c2[1],PROPS.index(p))
                            if best is None or key<best[0]: best=(key,p,c1,c2)
            if best is not None and best[0][0]==k: break
        (kk,topo1,d1,topo2,d2,pi),prop,c1,c2=best
        bad[str(r)]={'rule':r,'minimal_k':kk,'property':prop,
          'lower':{'k':kk,'topology':c1[0],'depth':c1[1],'rules':[r]*kk,'properties':rows[(kk,c1[0],c1[1],r)]},
          'upper':{'k':kk,'topology':c2[0],'depth':c2[1],'rules':[r]*kk,'properties':rows[(kk,c2[0],c2[1],r)]},
          'resource_le':True}
    # multi-rule masks subset {0,1,2} size>=2 at k2
    multi={}
    for L in (3,5,6,7):
        rules=[i for i in range(3) if (L>>i)&1]
        cells=[]
        for topo in ('ring','complete'):
            for depth in (1,2):
                for tup in product(rules,repeat=2):
                    p=_classify_general(_map_depth(2,topo,list(tup),depth),2,topo)
                    cells.append((topo,depth,list(tup),p))
        best=None
        for a in cells:
            for b in cells:
                if not _res_le(_res_row(2,a[0],a[1]),_res_row(2,b[0],b[1])): continue
                for p in PROPS:
                    if a[3][p] and not b[3][p]:
                        key=(a[0],a[1],b[0],b[1],tuple(a[2]),tuple(b[2]),PROPS.index(p))
                        if best is None or key<best[0]: best=(key,p,a,b)
        _,prop,a,b=best
        multi[str(L)]={'mask':L,'rules':rules,'minimal_k':2,'property':prop,
          'lower':{'k':2,'topology':a[0],'depth':a[1],'rules':a[2],'properties':a[3]},
          'upper':{'k':2,'topology':b[0],'depth':b[1],'rules':b[2],'properties':b[3]},
          'resource_le':True}
    # general-k classification of all 256 masks using parametric const/id visits + finite witnesses
    mask_table={}
    for L in range(256):
        if L in (0,1,2,4):
            mask_table[str(L)]={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],'restores_all_finite_k':True,
              'reason':'empty vacuous' if L==0 else 'singleton const0/const1/self parametric all k>=2'}
        else:
            wit=None; reason=None
            for r in range(3,8):
                if (L>>r)&1:
                    wit=bad[str(r)]; reason=f'inherited singleton rule {r} failure at k={bad[str(r)]["minimal_k"]}'; break
            if wit is None:
                # subset of {0,1,2} with >=2 rules -> one of 3,5,6,7
                wit=multi[str(L)]; reason='multi-rule library of const0/const1/self fails at k=2'
            mask_table[str(L)]={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],'restores_all_finite_k':False,
              'reason':reason,'witness':wit}
    restore_all=[L for L in range(256) if mask_table[str(L)]['restores_all_finite_k']]
    closures={str(r):rule_closure(r) for r in range(8)}
    # check monotone generator closures
    mono=[0,1,2,6,7]
    closure_classification={}
    for r in mono:
        cl=closures[str(r)]; mask=sum(1<<x for x in cl)
        closure_classification[str(r)]={'closure_rule_indices':cl,'closure_mask':mask,
          'restores_all_finite_k':mask in (0,1,2,4)}
    comp_closed_masks=[L for L in range(1,256) if library_closed_composition(L)]
    comp_closed_general_restore=[L for L in comp_closed_masks if L in (0,1,2,4)]
    return {'k_values':kvals,'singleton_profiles':profiles,'bad_rule_minimal_failures':bad,
      'multi_monotone_k2_failures':multi,'mask_general_k_table':mask_table,
      'restoring_all_finite_k_masks':restore_all,'nonempty_restoring_all_finite_k_masks':[L for L in restore_all if L],
      'rule_closures':closures,'monotone_generator_closure_classification':closure_classification,
      'composition_closed_masks':comp_closed_masks,'composition_closed_general_restore_masks':comp_closed_general_restore}

# ---------- async local-rule realizability / hypercube embedding ----------
def _hamming(x,y): return sum(1 for a,b in zip(x,y) if a!=b)
def _bits(n,k): return tuple((n>>(k-1-i))&1 for i in range(k))
def _bipartite_loopless(rows,n):
    adj={i:set() for i in range(n)}
    for u,row in enumerate(rows):
        for v in range(n):
            if u!=v and ((row>>v)&1): adj[u].add(v); adj[v].add(u)
    color={}
    for s in range(n):
        if s in color: continue
        color[s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if v in color and color[v]==color[u]: return False
                if v not in color: color[v]=1-color[u]; q.append(v)
    return True
def async_realizability_study():
    # explicit raw relations rows masks
    raw={
      'C3':{'n':3,'rows':[2,4,1]},
      'K23':{'n':5,'rows':[(1<<2)|(1<<3)|(1<<4),(1<<2)|(1<<3)|(1<<4),0,0,0]},
      'C4':{'n':4,'rows':[2,4,8,1]},
      'C6':{'n':6,'rows':[2,4,8,16,32,1]},
      'loops_only_3':{'n':3,'rows':[1,2,4]}}
    emb={
      'C4':{'k':2,'encoding':[(0,0),(0,1),(1,1),(1,0)]},
      'C6':{'k':3,'encoding':[(0,0,0),(0,0,1),(0,1,1),(1,1,1),(1,1,0),(1,0,0)]},
      'loops_only_3':{'k':2,'encoding':[(0,0),(0,1),(1,0)]}}
    # verify embeddings
    emb_checks={}
    for name,e in emb.items():
        rows=raw[name]['rows']; n=raw[name]['n']; k=e['k']; enc=e['encoding']
        distinct=len(set(enc))==n
        all_edges_ok=True; edge_count=0
        for u,row in enumerate(rows):
            for v in range(n):
                if (row>>v)&1 and u!=v:
                    edge_count+=1
                    if _hamming(enc[u],enc[v])!=1: all_edges_ok=False
        emb_checks[name]={'k':k,'encoding':[list(x) for x in enc],'injective':distinct,
          'nonloop_edge_count':edge_count,'all_nonloop_edges_hamming1':all_edges_ok}
    # exhaustive n=3 all nonempty-row relations
    total=0; bipart=0; nonreal=[]; loop_counts={}
    for rows in product(range(1,8),repeat=3):
        total+=1
        ok=_bipartite_loopless(rows,3)
        if ok: bipart+=1
        else: nonreal.append(list(rows))
        lc=sum(1 for u in range(3) if (rows[u]>>u)&1); loop_counts[str(lc)]=loop_counts.get(str(lc),0)+1
    c3_check={'rows':[2,4,1],'bipartite_loopless':_bipartite_loopless([2,4,1],3),'odd_cycle':[0,1,2,0]}
    k23={'left_vertices':[0,1],'right_vertices':[2,3,4],'common_neighbors':[2,3,4],
         'common_neighbor_count':3,'hypercube_bound':2,'bipartite_loopless':_bipartite_loopless(raw['K23']['rows'],5)}
    # fixed Stage2 8-rule k=2 all schedules: unique relations and hypercube check
    relations=set()
    for topo in ('ring','complete'):
        nbs=[_nb(topo,2,i) for i in range(2)]
        for rules in product(range(8),repeat=2):
            for S in product((0,1),repeat=2):
                if sum(S)==0: continue
                rows=[]
                for s in range(4):
                    mask=0
                    for i in range(2):
                        if S[i]:
                            par=0
                            for j in nbs[i]: par^=(s>>j)&1
                            nb=_rule_eval(rules[i],(s>>i)&1,par)
                            ns=(s&~(1<<i))|(nb<<i); mask|=1<<ns
                    rows.append(mask)
                relations.add(tuple(rows))
    # check hypercube embeddability of realized 4-state relations via exhaustive k<=? use k=2..4 encodings? Instead check each edge changes <=1 bit in standard encoding of states 0..3 (actual bit representation used by local rules)
    all_single_bit=True; nonloop_edges=0
    for rows in relations:
        for u,row in enumerate(rows):
            for v in range(4):
                if (row>>v)&1 and u!=v:
                    nonloop_edges+=1
                    if _hamming(_bits(u,2),_bits(v,2))!=1: all_single_bit=False
    return {'raw_relations':raw,'explicit_embeddings':emb,'embedding_checks':emb_checks,
      'c3_nonrealizable_certificate':c3_check,'k23_nonrealizable_certificate':k23,
      'n3_exhaustive':{'total_relations':total,'bipartite_loopless_realizable':bipart,'nonrealizable_triangle_containing':len(nonreal),
        'loop_count_distribution':loop_counts,'c3_rows':[2,4,1],
        'equivalence_basis':'for 3 vertices every loopless bipartite graph is a subgraph of the 2-cube, so relation hypercube-embeddable iff loopless underlying graph bipartite (no triangle)'},
      'stage2_k2_rule_schedule_relations':{'unique_relation_count':len(relations),'all_edges_single_bit_standard_encoding':all_single_bit,'nonloop_edge_checks':nonloop_edges},
      'general_theorem':'finite relation is realizable by state-dependent site-local updates on bit states iff injective hypercube embedding with nonloop edges Hamming distance 1; bounded witness dimension k<=2^n (distinct coordinate cuts); odd-cycle and >2 common-neighbor obstructions'}

# ---------- general finite-state hitting threshold study ----------
def _mat_mul(A,B):
    n=len(A); m=len(B[0]); k=len(B)
    return [[sum(A[i][t]*B[t][j] for t in range(k)) for j in range(m)] for i in range(n)]
def _mat_pow(A,n):
    N=len(A); R=[[Fraction(1 if i==j else 0) for j in range(N)] for i in range(N)]
    for _ in range(n): R=_mat_mul(R,A)
    return R
def _prob_matrix(W):
    N=len(W); den=[sum(row) for row in W]
    return [[Fraction(W[i][j],den[i]) for j in range(N)] for i in range(N)],den
def _hit_recurrence(W,V,n,s0=0):
    N=len(W); P,den=_prob_matrix(W)
    h=[Fraction(1 if V[s] else 0) for s in range(N)]
    for _ in range(n):
        h=[Fraction(1) if V[s] else sum(P[s][t]*h[t] for t in range(N)) for s in range(N)]
    return h[s0]
def _hit_formula(W,V,n,s0=0):
    N=len(W); P,den=_prob_matrix(W)
    T=[i for i in range(N) if not V[i]]
    if V[s0]: return Fraction(1)
    if not T: return Fraction(0)
    Q=[[P[i][j] for j in T] for i in T]
    Qn=_mat_pow(Q,n); idx=T.index(s0)
    return Fraction(1)-sum(Qn[idx],Fraction(0))
def finite_threshold_study():
    thresholds=[Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(1)]
    # all 2-state kernels weights 1..3, n=1..4, V={1}
    counts2={str(n):{str(p):0 for p in thresholds} for n in (1,2,3,4)}
    vals=[]; ok=True; checked=0
    for w00,w01,w10,w11 in product(range(1,4),repeat=4):
        W=[[w00,w01],[w10,w11]]; V=[False,True]
        for n in (1,2,3,4):
            hr=_hit_recurrence(W,V,n); hf=_hit_formula(W,V,n); checked+=1
            if hr!=hf: ok=False
            vals.append([w00,w01,w10,w11,n,str(hf)])
            for p in thresholds:
                if hf>=p: counts2[str(n)][str(p)]+=1
    # all 3-state uniform-support kernels (nonempty rows), n=1..3, V={1,2}
    counts3={str(n):{str(p):0 for p in thresholds} for n in (1,2,3)}; checked3=0
    for rows in product(range(1,8),repeat=3):
        W=[[1 if (rows[i]>>j)&1 else 0 for j in range(3)] for i in range(3)]
        V=[False,True,True]
        for n in (1,2,3):
            hr=_hit_recurrence(W,V,n); hf=_hit_formula(W,V,n); checked3+=1
            if hr!=hf: ok=False
            for p in thresholds:
                if hf>=p: counts3[str(n)][str(p)]+=1
    # support separation witness 2-state same support row0 weights (1,2) vs (2,1), row1(1,1)
    W1=[[1,2],[1,1]]; W2=[[2,1],[1,1]]; V2=[False,True]
    hsep1=_hit_formula(W1,V2,1); hsep2=_hit_formula(W2,V2,1)
    # rational normalization example: rational kernel row0 [1/2,1/3], row1[1/4,1/4] normalized rows; clear denominators
    rats=[[Fraction(1,2),Fraction(1,3)],[Fraction(1,4),Fraction(1,4)]]
    # derive integer weights preserving row proportions: common lcm 6: row0 [3,2], row1 [1,1] (row sum ratios same)
    Wint=[[3,2],[1,1]]
    Pr=[[rats[i][j]/sum(rats[i]) for j in range(2)] for i in range(2)]
    Pi,_=_prob_matrix(Wint)
    norm_ok=all(Pr[i][j]==Pi[i][j] for i in range(2) for j in range(2))
    hrat_ok=(sum(Pr[0][t]* (1 if V2[t] else 0) for t in range(2))==_hit_formula(Wint,V2,1))
    return {'thresholds':[str(p) for p in thresholds],'two_state':{'kernel_count':81,'n_values':[1,2,3,4],'checked_values':checked,
        'counts':counts2,'recurrence_equals_absorbing_formula':ok,'value_table_sha256':hashlib.sha256(json.dumps(vals,sort_keys=True).encode()).hexdigest()},
      'three_state_uniform':{'kernel_count':343,'n_values':[1,2,3],'checked_values':checked3,'counts':counts3},
      'support_separation_witness':{'rows_a':[[1,2],[1,1]],'rows_b':[[2,1],[1,1]],'target':[1],'n':1,'threshold':'1/2',
        'hit_a':str(hsep1),'hit_b':str(hsep2),'meets_a':hsep1>=Fraction(1,2),'meets_b':hsep2>=Fraction(1,2)},
      'rational_normalization_example':{'rational_matrix':[[str(x) for x in row] for row in rats],
        'normalized_probabilities':[[str(Pr[i][j]) for j in range(2)] for i in range(2)],
        'integer_weights':Wint,'same_probabilities':norm_ok,'same_hit_n1':bool(hrat_ok)},
      'formula':'for finite row-stochastic P on S, target V, start s, h_n(s)=1 if s in V else 1 - sum_{t notin V} (Q^n)_{s,t} where Q is sub-stochastic restriction to S\\V; equivalent recurrence h_0=1_V, h_{t+1}(u)=1 if u in V else sum_v P(u,v) h_t(v)',
      'normalization_scope':'Every positive rational kernel can be row-scaled to positive integer weights preserving support and normalized probabilities; Lean formalizes positive Nat row-equal integer-weight complement identity for arbitrary finite N; arbitrary-rational normalization argument in report/ASSUMPTIONS.'}

# ---------- state-dependent partial control and intervention general criteria ----------
def _avail_asym(s,a): return (s,a) in {(0,0),(1,0),(1,1),(2,0),(3,1)}
def _avail_all(s,a): return True
def _trace_machine(delta,out,avail,w):
    s=0; seq=[str(out[s])]
    for ch in w:
        a=int(ch)
        if not avail(s,a): seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def _shortest_distinguishing(d1,o1,a1,d2,o2,a2,max_len=100):
    # product BFS over states plus blocked sink index n
    n1=len(d1); n2=len(d2)
    def step(delta,out,avail,n,s,a):
        if s==n: return (n,'B')
        if not avail(s,a): return (n,'B')
        ns=delta[s][a]; return (ns,str(out[ns]))
    start=(0,0)
    if str(o1[0])!=str(o2[0]): return {'distinguishable':True,'word':'','length':0,'state_pair':[0,0]}
    q=deque([(start,'')]); seen={start}
    while q:
        (s1,s2),w=q.popleft()
        if len(w)>=max_len: continue
        for a in (0,1):
            ns1,ch1=step(d1,o1,a1,n1,s1,a); ns2,ch2=step(d2,o2,a2,n2,s2,a)
            nw=w+str(a)
            if ch1!=ch2:
                return {'distinguishable':True,'word':nw,'length':len(nw),'state_pair':[s1,s2],'outputs':[ch1,ch2]}
            if (ns1,ns2) not in seen:
                seen.add((ns1,ns2)); q.append(((ns1,ns2),nw))
    return {'distinguishable':False,'word':None,'length':None,'explored_pairs':len(seen)}
def _product_equiv_check(d1,o1,a1,d2,o2,a2):
    n1=len(d1); n2=len(d2)
    def step(delta,out,avail,n,s,a):
        if s==n: return (n,'B')
        if not avail(s,a): return (n,'B')
        ns=delta[s][a]; return (ns,str(out[ns]))
    start=(0,0)
    if str(o1[0])!=str(o2[0]): return True,0
    q=deque([(start,0)]); seen={start}; maxd=0
    while q:
        (s1,s2),wlen=q.popleft(); maxd=max(maxd,wlen)
        for a in (0,1):
            ns1,ch1=step(d1,o1,a1,n1,s1,a); ns2,ch2=step(d2,o2,a2,n2,s2,a)
            if ch1!=ch2: return True,wlen+1
            if (ns1,ns2) not in seen:
                seen.add((ns1,ns2)); q.append(((ns1,ns2),wlen+1))
    return False,maxd
def _min_repair_shortest_path(delta,avail,target_set):
    n=len(delta); # directed edge u->v via action a
    edges=[]
    for u in range(n):
        for a in (0,1):
            v=delta[u][a]; cost=0 if avail(u,a) else 1
            edges.append((u,v,a,cost))
    INF=10**9; dist=[INF]*n; prev=[None]*n; dist[0]=0
    # 0-1 BFS
    dq=deque([0])
    while dq:
        u=dq.popleft()
        for (x,y,a,cost) in edges:
            if x!=u: continue
            nd=dist[u]+cost
            if nd<dist[y]:
                dist[y]=nd; prev[y]=(u,a,cost)
                if cost==0: dq.appendleft(y)
                else: dq.append(y)
    best=min(dist[t] for t in target_set)
    t=min((t for t in target_set if dist[t]==best), default=None)
    path=[]; cur=t
    if t is not None and dist[t]<INF:
        while cur!=0:
            u,a,cost=prev[cur]; path.append({'from':u,'to':cur,'action':a,'cost':cost}); cur=u
        path=list(reversed(path))
    # dual potential certificate dist
    dual_ok=True
    for u in range(n):
        for (x,y,a,cost) in edges:
            if x==u and dist[u]<INF and dist[y]>dist[u]+cost: dual_ok=False
    return {'min_cost':None if best>=INF else best,'target':t,'path':path,'word':''.join(str(e['action']) for e in path),
            'unavailable_edges_used':[[e['from'],e['action']] for e in path if e['cost']==1],
            'potential_labels':[None if d>=INF else d for d in dist],'potential_inequality_holds':dual_ok}
def _brute_min_repairs(delta,avail,target_set):
    n=len(delta); un=[(u,a) for u in range(n) for a in (0,1) if not avail(u,a)]
    # subset of unavailable edges to enable
    for r in range(len(un)+1):
        from itertools import combinations
        for sub in combinations(un,r):
            S=set(sub); seen={0}; st=[0]
            while st:
                u=st.pop()
                for a in (0,1):
                    if not avail(u,a) and (u,a) not in S: continue
                    v=delta[u][a]
                    if v not in seen: seen.add(v); st.append(v)
            if any(t in seen for t in target_set): return r, [list(e) for e in sub]
    return None,None
def partial_control_study():
    # new asymmetric gadget (not parity): state1 allows both actions; state2 blocks (2,1)
    A={'delta':[[1,2],[0,2],[0,2],[3,3]],'output':[0,1,0,1]}
    B={'delta':[[1,2],[0,2],[0,3],[3,3]],'output':[0,1,0,1]}
    av_asym=lambda s,a: (s,a) in {(0,0),(1,0),(1,1),(2,0),(3,1)}
    av_all=lambda s,a: True
    def traces_up_to(delta,out,av,L):
        tr={}
        for l in range(L+1):
            for bits in product((0,1),repeat=l):
                w=''.join(map(str,bits)); tr[w]=_trace_machine(delta,out,av,w)
        return tr
    # product bound under asym and all
    eq_asym,maxdepth=_product_equiv_check(A['delta'],A['output'],av_asym,B['delta'],B['output'],av_asym)
    eq_all,maxdepth_all=_product_equiv_check(A['delta'],A['output'],av_all,B['delta'],B['output'],av_all)
    dist_all=_shortest_distinguishing(A['delta'],A['output'],av_all,B['delta'],B['output'],av_all)
    dist_asym=_shortest_distinguishing(A['delta'],A['output'],av_asym,B['delta'],B['output'],av_asym)
    # enable unavailable edge (2,1) intervention
    av_enabled=lambda s,a: av_asym(s,a) or (s,a)==(2,1)
    dist_enabled=_shortest_distinguishing(A['delta'],A['output'],av_enabled,B['delta'],B['output'],av_enabled)
    # exhaustive 2-state full availability pairs: all delta 2^4, outputs 2^2; verify product bound n1*n2-1=3
    machines=[]
    for dcode in range(16):
        d=[[(dcode>>(2*u+a))&1 for a in range(2)] for u in range(2)]
        for ocode in range(4):
            o=[(ocode>>u)&1 for u in range(2)]
            machines.append((d,o))
    pairs=0; max_len=0; max_witness=None; bound_violations=0; diff_in_01=0
    for m1 in machines:
        for m2 in machines:
            pairs+=1
            eq,md=_product_equiv_check(m1[0],m1[1],av_all,m2[0],m2[1],av_all)
            if eq:
                if md>3: bound_violations+=1
                if md>max_len:
                    max_len=md; max_witness={'machine_a':{'delta':m1[0],'output':m1[1]},'machine_b':{'delta':m2[0],'output':m2[1]},'max_equal_depth':md}
            else:
                diff_in_01+=1
    # 0-1 shortest path min repairs vs brute force over all
    graph_cases=[]; mismatch=0; case_count=0
    # deterministic systems on 2 states: all delta 2^4, all availability tables 2^4, all nonempty target sets
    for dcode in range(16):
        delta=[[(dcode>>(2*u+a))&1 for a in range(2)] for u in range(2)]
        for acode in range(16):
            avail=lambda s,a,ac=acode: bool((ac>>(2*s+a))&1)
            for tmask in range(1,4):
                targets=[t for t in range(2) if (tmask>>t)&1]
                sp=_min_repair_shortest_path(delta,avail,targets)
                br,bset=_brute_min_repairs(delta,avail,targets)
                case_count+=1
                if sp['min_cost']!=br: mismatch+=1
                if len(graph_cases)<12 and br is not None and br>=1: graph_cases.append({'delta':delta,'avail_bits':acode,'targets':targets,'min_cost':br,'word':sp['word'],'path':sp['path'],'potential_labels':sp['potential_labels'],'potential_ok':sp['potential_inequality_holds']})
    return {'asymmetric_gadget':{'machines':{'A':A,'B':B},'availability_bits':{'state0':[0],'state1':[0,1],'state2':[0],'state3':[1]},
        'not_parity_pattern':True,'full_control_traces':traces_up_to(A['delta'],A['output'],av_all,3),
        'asymmetric_traces':traces_up_to(A['delta'],A['output'],av_asym,3),
        'asym_identical_forever':not eq_asym,'product_max_depth_asym':maxdepth,
        'full_distinguishing':dist_all,'asym_shortest':dist_asym,'enabled_edge_shortest':dist_enabled,
        'asym_all_words_up_to_4_equal':all(_trace_machine(A['delta'],A['output'],av_asym,''.join(map(str,b)))==_trace_machine(B['delta'],B['output'],av_asym,''.join(map(str,b))) for L in range(5) for b in product((0,1),repeat=L)),
        'min_repairs_reveal_certificate':{'unavailable_edge':[2,1],'cost':1,'distinguishing_word_after_enable':dist_enabled['word']},
        'intervention_reset_reaches_state3':{'state3_in_A':[3,3]}},
      'product_bound_exhaustive':{'machines_2state_full_availability':len(machines),'pairs':pairs,'max_observed_distinguishing_word_length':max_len,
        'proven_bound_n1n2_minus_1':3,'bound_violations':bound_violations,'indistinguishable_pairs':pairs-diff_in_01,'distinguishable_pairs':diff_in_01,'max_observed_witness':max_witness},
      'min_repair_criterion':{'cases_checked':case_count,'mismatches':mismatch,'all_match':mismatch==0,'sample_cases':graph_cases,
        'criterion':'minimum unavailable-edge repairs to reach target = shortest path cost in graph with available edge cost0, unavailable edge cost1; 0-1 BFS distance labels are dual lower-bound certificate'}
    }


def raw_general_resolution():
    return {'rule_k_values':[2,3,4,5,6],'bad_rule_candidates':[3,4,5,6,7],
      'async_relations':{'C3':{'n':3,'rows':[2,4,1]},'K23':{'n':5,'rows':[28,28,0,0,0]},
        'C4':{'n':4,'rows':[2,4,8,1]},'C6':{'n':6,'rows':[2,4,8,16,32,1]},'loops_only_3':{'n':3,'rows':[1,2,4]}},
      'async_embeddings':{'C4':{'k':2,'encoding':[[0,0],[0,1],[1,1],[1,0]]},
        'C6':{'k':3,'encoding':[[0,0,0],[0,0,1],[0,1,1],[1,1,1],[1,1,0],[1,0,0]]},
        'loops_only_3':{'k':2,'encoding':[[0,0],[0,1],[1,0]]}},
      'threshold_enum':{'two_state_weights':[1,2,3],'two_state_n':[1,2,3,4],'three_state_n':[1,2,3],
        'thresholds':['1/4','1/2','3/4','1']},
      'gadget':{'A':{'delta':[[1,2],[0,2],[0,2],[3,3]],'output':[0,1,0,1]},
        'B':{'delta':[[1,2],[0,2],[0,3],[3,3]],'output':[0,1,0,1]},
        'availability_bits':{'state0':[0],'state1':[0,1],'state2':[0],'state3':[1]},
        'enabled_edge':[2,1]},
      'partial_enum':{'states':2,'actions':2}}
def build_general_resolution(raw=None):
    if raw is None: raw=raw_general_resolution()
    res={'rule_general_k':rule_general_k_study(),
            'async_realizability':async_realizability_study(),
            'finite_threshold':finite_threshold_study(),
            'partial_control':partial_control_study(),
            'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    return res
if __name__=='__main__':
    import time
    t=time.time(); r=build_general_resolution(); print('time',time.time()-t)
    print('restoring all k',r['rule_general_k']['restoring_all_finite_k_masks'])
    print('bad rules',{k:(v['minimal_k'],v['property']) for k,v in r['rule_general_k']['bad_rule_minimal_failures'].items()})
    print('async n3',r['async_realizability']['n3_exhaustive'])
    print('threshold',r['finite_threshold']['two_state']['checked_values'],r['finite_threshold']['three_state_uniform']['checked_values'])
    print('partial',r['partial_control']['product_bound_exhaustive'],r['partial_control']['min_repair_criterion']['cases_checked'],r['partial_control']['min_repair_criterion']['mismatches'])
    print('gadget',r['partial_control']['asymmetric_gadget']['asym_identical_forever'],r['partial_control']['asymmetric_gadget']['full_distinguishing'],r['partial_control']['asymmetric_gadget']['enabled_edge_shortest'])
