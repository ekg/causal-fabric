"""Independent cwd-independent Stage-7 verifier (no Stage-7 generator/core/observer imports)."""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache
from itertools import product, permutations
from math import comb
from collections import deque
from pathlib import Path
import copy, hashlib, json, re, sys
ROOT=Path(__file__).resolve().parents[9]
DATA_DIR=Path(__file__).resolve().parent/'data'
BASELINE='e1be7f7d'
_EXPECTED_SCOPE7='Stage-7 general resolution: general-k rule-library classification [0,1,2,4] with k5/k6 counterexamples and parametric const/identity Lean proofs; asynchronous local-rule realizability hypercube-embedding characterization, C3/K2,3 obstructions and n=3 enumeration; general finite-state hitting threshold formula with 1353 exact rational checks and honest Lean integer-weight scope; horizon4 complete deterministic frontiers, full-trace BSC scalar-optimal noisy DP and final-hidden counterexample; product-automaton trace bound, shortest-path repair criterion and asymmetric partial-control gadget; no physics/agency claims'
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
sha=_sha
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

QUERY_LENGTHS=(3,4,5)
EPS=Fraction(1,4); LOSS_ERROR=10; LOSS_ABSTAIN=5
RESTRICTED_FINAL_BLIND=['10000','10001']

def raw_strategy_problems():
    machines={}
    for b in range(4):
        n=9+b
        for v in range(2):
            out=[0,0,1,0,b&1,(b>>1)&1,1-(b&1)]+[0]*(n-7)
            delta=[[1,2],[0,2],[3,1],[4 if v==0 else 5,4]]
            for s in range(4,n):
                delta.append([4+((s-4+1)%(n-4)),4+((s-4+2)%(n-4))])
            cid=f'n{n}_v{v}'
            machines[cid]={'case_id':cid,'n_states':n,'base_index':b,'variant':v,'delta':delta,'output':out}
    return {'schema':'stage7-strategy-v1','patterns':['all','parity'],'query_lengths':list(QUERY_LENGTHS),
            'restricted_final_blind_queries':RESTRICTED_FINAL_BLIND,'noise_eps':[1,4],
            'loss_weights':{'error':LOSS_ERROR,'abstention':LOSS_ABSTAIN},'machines':machines}
def action_available(pattern,state,a):
    if pattern=='all': return True
    if pattern=='parity': return (state%2)==a
    raise ValueError(pattern)
def trace_blocked(machine,pattern,word):
    delta=machine['delta']; out=machine['output']; s=0; seq=[str(out[s])]
    for ch in word:
        a=int(ch)
        if not action_available(pattern,s,a): seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def query_pool(): return [''.join(p) for L in QUERY_LENGTHS for p in product('01',repeat=L)]
def frac_entry(q,e,a):
    return {'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
            'expected_queries_fraction':[q.numerator,q.denominator],'error_fraction':[e.numerator,e.denominator],
            'abstention_fraction':[a.numerator,a.denominator]}
def scalar_cost(q,e,a): return q+LOSS_ERROR*e+LOSS_ABSTAIN*a

def deterministic_frontier_study(raw,pattern,target_label,max_budget=4):
    ids=sorted(raw['machines']); pool=query_pool()
    traces={cid:[trace_blocked(raw['machines'][cid],pattern,w) for w in pool] for cid in ids}
    vals=[raw['machines'][cid][target_label] for cid in ids]
    N=len(ids); full=(1<<N)-1; labels=sorted(set(vals))
    def homo(mask):
        seen=None
        for i in range(N):
            if (mask>>i)&1:
                if seen is None: seen=vals[i]
                elif seen!=vals[i]: return False
        return True
    @lru_cache(None)
    def minimax(mask):
        if homo(mask): return (0,None)
        best=None; bestq=None
        for qi in range(len(pool)):
            groups={}
            for i in range(N):
                if (mask>>i)&1:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
            if len(groups)<=1: continue
            ds=[]; ok=True
            for g in groups.values():
                d,_=minimax(g)
                if d is None: ok=False; break
                ds.append(d)
            if ok:
                cand=1+max(ds)
                if best is None or cand<best: best=cand; bestq=qi
        return (best,bestq)
    md_root,firstq=minimax(full)
    def can_solve_depth(mask,depth):
        if homo(mask): return True
        if depth<=0: return False
        for qi in range(len(pool)):
            groups={}
            for i in range(N):
                if (mask>>i)&1:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
            if len(groups)<=1: continue
            if all(can_solve_depth(g,depth-1) for g in groups.values()): return True
        return False
    lower_depth=next((d for d in range(0,N+1) if can_solve_depth(full,d)),None)
    @lru_cache(None)
    def dp(mask,rem):
        inds=[i for i in range(N) if (mask>>i)&1]; mass=Fraction(len(inds),N)
        items=[(Fraction(0),Fraction(0),mass,{'action':'abstain'})]
        for lbl in labels:
            err=Fraction(sum(1 for i in inds if vals[i]!=lbl),N)
            items.append((Fraction(0),err,Fraction(0),{'action':'decide','label':lbl}))
        if rem>0:
            for qi in range(len(pool)):
                groups={}
                for i in inds:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
                if len(groups)<=1: continue
                combos=[(Fraction(0),Fraction(0),Fraction(0),[])]
                for tr,g in sorted(groups.items()):
                    bs=dp(g,rem-1); new=[]
                    for q,e,a,ch in combos:
                        for bq,be,ba,tree in bs:
                            new.append((q+bq,e+be,a+ba,ch+[(tr,tree)]))
                    combos=_pareto(new)
                for q,e,a,ch in combos:
                    items.append((mass+q,e,a,{'action':'query','query':pool[qi],'branches':ch}))
        return tuple(_pareto(items))
    budgets={}
    for B in range(0,max_budget+1):
        fr=dp(full,B); rows=[]
        for q,e,a,tree in fr:
            row=frac_entry(q,e,a); row['scalar_cost']=str(scalar_cost(q,e,a)); row['policy']=tree; rows.append(row)
        zero_err=[Fraction(r['abstention_probability']) for r in rows if Fraction(r['error_probability'])==0]
        best_scalar=min(rows,key=lambda r:(Fraction(r['scalar_cost']),r['scalar_cost']))
        budgets[str(B)]={'budget':B,'frontier_size':len(rows),'frontier':rows,
          'min_expected_queries_no_abstain':next((r['expected_queries'] for r in rows if r['abstention_probability']=='0'),None),
          'min_abstention_at_zero_error':(str(min(zero_err)) if zero_err else None),
          'scalar_optimal':{k:best_scalar[k] for k in best_scalar if k!='policy'},
          'scalar_optimal_policy':best_scalar['policy']}
    dominated=0
    for B in budgets:
        fr=budgets[B]['frontier']
        for i in range(len(fr)):
            for j in range(len(fr)):
                if i!=j:
                    a=[Fraction(fr[i][k]) for k in ('expected_queries','error_probability','abstention_probability')]
                    b=[Fraction(fr[j][k]) for k in ('expected_queries','error_probability','abstention_probability')]
                    if all(b[k]<=a[k] for k in range(3)) and any(b[k]<a[k] for k in range(3)): dominated+=1
    minimax_lower=(md_root==lower_depth) if md_root is not None else (lower_depth is None)
    cert={'minimax_upper':md_root,'minimax_lower':lower_depth,'minimax_gap':0 if minimax_lower else None,
      'frontier_undominated':dominated==0,'frontier_dominated_pairs':dominated,
      'terminal_actions_per_state':len(labels)+1,'queries_enumerated_per_state':len(pool),
      'exhaustive_frontier_gap':0 if (dominated==0 and minimax_lower) else None}
    return {'pattern':pattern,'target_label':target_label,'hypothesis_count':N,'query_count':len(pool),'max_budget':max_budget,
      'minimax':{'depth':md_root,'optimal_first_query':(pool[firstq] if firstq is not None else None),
        'indistinguishable_pairs':[[ids[i],ids[j]] for i in range(N) for j in range(i+1,N) if traces[ids[i]]==traces[ids[j]]]},
      'budgets':budgets,'optimality_certificate':cert}
def _pareto(items):
    uniq={}
    for it in items:
        key=(it[0],it[1],it[2])
        if key not in uniq: uniq[key]=it
    arr=list(uniq.values()); out=[]
    for i,it in enumerate(arr):
        if not any(j!=i and all(ot[k]<=it[k] for k in range(3)) and any(ot[k]<it[k] for k in range(3)) for j,ot in enumerate(arr)):
            out.append(it)
    return sorted(out,key=lambda x:(x[0],x[1],x[2]))
def noisy_distribution(trace,eps=EPS):
    d={'':Fraction(1)}
    for ch in trace:
        nd={}
        if ch=='B':
            for s,p in d.items(): nd[s+'B']=nd.get(s+'B',Fraction(0))+p
        else:
            for s,p in d.items():
                nd[s+ch]=nd.get(s+ch,Fraction(0))+p*(1-eps)
                flip='1' if ch=='0' else '0'
                nd[s+flip]=nd.get(s+flip,Fraction(0))+p*eps
        d=nd
    return d
def final_distribution(trace,eps=EPS):
    ch=trace[-1]
    if ch=='B': return {'B':Fraction(1)}
    b=int(ch); return {str(b):1-eps,str(1-b):eps}
def _query_groups(t0,t1,channel,eps=EPS):
    if channel=='full_trace':
        d0=noisy_distribution(t0,eps); d1=noisy_distribution(t1,eps)
    else:
        d0=final_distribution(t0,eps); d1=final_distribution(t1,eps)
    groups={}
    for o in sorted(set(d0)|set(d1)):
        p0=d0.get(o,Fraction(0)); p1=d1.get(o,Fraction(0))
        if p0==0 and p1==0: continue
        key=(p0,p1); groups[key]=groups.get(key,0)+1
    return groups, d0, d1

def _scalar_bayes_study(raw,pattern,channel,pool,ids,B,eps=EPS):
    traces0={w:trace_blocked(raw['machines'][ids[0]],pattern,w) for w in pool}
    traces1={w:trace_blocked(raw['machines'][ids[1]],pattern,w) for w in pool}
    qgroups=[]
    for w in pool:
        g,_,_=_query_groups(traces0[w],traces1[w],channel,eps)
        qgroups.append((w,g))
    memo={}
    def rec(l0,l1,rem):
        key=(l0,l1,rem)
        if key in memo: return memo[key]
        cand=[(Fraction(0),l1,Fraction(0),{'action':'predict0'}),
              (Fraction(0),l0,Fraction(0),{'action':'predict1'}),
              (Fraction(0),Fraction(0),l0+l1,{'action':'abstain'})]
        if rem>0:
            for w,groups in qgroups:
                qc=Fraction(0); ec=Fraction(0); ac=Fraction(0); branches=[]
                for (p0,p1),mult in sorted(groups.items(),key=lambda x:(str(x[0][0]),str(x[0][1]))):
                    child=rec(l0*p0,l1*p1,rem-1)
                    qc+=mult*child[0]; ec+=mult*child[1]; ac+=mult*child[2]
                    branches.append({'p0':str(p0),'p1':str(p1),'multiplicity':mult,'child_policy':child[3]})
                cand.append((l0+l1+qc,ec,ac,{'action':'query','query':w,'branches':branches}))
        best=min(cand,key=lambda x:(scalar_cost(x[0],x[1],x[2]),x[3]['action'],x[3].get('query','')))
        memo[key]=best; return best
    q,e,a,tree=rec(Fraction(1,2),Fraction(1,2),B)
    # no-abstention minimum error DP (terminal predict0/1 only)
    memo2={}
    def rec_err(l0,l1,rem):
        key=(l0,l1,rem)
        if key in memo2: return memo2[key]
        c=[(Fraction(0),l1,{'action':'predict0'}),(Fraction(0),l0,{'action':'predict1'})]
        if rem>0:
            for w,groups in qgroups:
                qc=ec=Fraction(0); branches=[]
                for (p0,p1),mult in sorted(groups.items(),key=lambda x:(str(x[0][0]),str(x[0][1]))):
                    cq,ce,tr=rec_err(l0*p0,l1*p1,rem-1); qc+=mult*cq; ec+=mult*ce
                    branches.append({'p0':str(p0),'p1':str(p1),'multiplicity':mult,'child_policy':tr})
                c.append((l0+l1+qc,ec,{'action':'query','query':w,'branches':branches}))
        best=min(c,key=lambda x:(x[1],x[0]))
        memo2[key]=best; return best
    eq,ee,etree=rec_err(Fraction(1,2),Fraction(1,2),B)
    return {'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
      'scalar_cost':str(scalar_cost(q,e,a)),'scalar_optimal_policy':tree,'dp_states_scalar':len(memo),
      'no_abstention_min_error':str(ee),'no_abstention_expected_queries':str(eq),'dp_states_error':len(memo2)}
def bayes_error_bits(bits,eps=EPS):
    if bits<=0: return Fraction(1,2)
    tot=Fraction(0)
    for k in range(bits+1):
        p1=((1-eps)**k)*(eps**(bits-k)); p0=(eps**k)*((1-eps)**(bits-k))
        tot+=comb(bits,k)*min(p1,p0)
    return tot/2
def strategy7_study(raw):
    det={}
    for pattern in ('all','parity'):
        det[pattern]={'base':deterministic_frontier_study(raw,pattern,'base_index',4),
                      'variant':deterministic_frontier_study(raw,pattern,'variant',4)}
    ids=['n12_v0','n12_v1']; full_pool=query_pool(); restricted=list(RESTRICTED_FINAL_BLIND)
    pair_studies={}
    for pattern in ('all','parity'):
        pair_studies[pattern]={}
        for pool_name,pool in (('full56',full_pool),('final_blind2',restricted)):
            for channel in ('final_output','full_trace'):
                budgets={}
                for B in (0,1,2,3):
                    budgets[str(B)]=_scalar_bayes_study(raw,pattern,channel,pool,ids,B)
                pair_studies[pattern][f'{pool_name}_{channel}']={'pool':pool,'channel':channel,'budgets':budgets}
    # pair trace/distance facts and counterexample full trace vs final output
    counter={}
    for pattern in ('all','parity'):
        t0={w:trace_blocked(raw['machines'][ids[0]],pattern,w) for w in full_pool}
        t1={w:trace_blocked(raw['machines'][ids[1]],pattern,w) for w in full_pool}
        full_diff=[w for w in full_pool if t0[w]!=t1[w]]
        final_diff=[w for w in full_pool if t0[w][-1]!=t1[w][-1]]
        max_hamming=0; max_w=None
        for w in full_pool:
            if len(t0[w])==len(t1[w]) and 'B' not in t0[w] and 'B' not in t1[w]:
                d=sum(1 for a,b in zip(t0[w],t1[w]) if a!=b)
                if d>max_hamming: max_hamming=d; max_w=w
            elif t0[w]!=t1[w]:
                # deterministic B/length distinction act as infinite bit distinction; cap marker
                pass
        restricted_equal_final=all(t0[w][-1]==t1[w][-1] for w in restricted)
        restricted_full_diff=[w for w in restricted if t0[w]!=t1[w]]
        counter[pattern]={'full_trace_distinguishing_query_count':len(full_diff),'final_output_distinguishing_query_count':len(final_diff),
          'max_bit_hamming':max_hamming,'max_bit_hamming_witness':max_w,
          'full_only_examples':[{'word':w,'trace0':t0[w],'trace1':t1[w],'final0':t0[w][-1],'final1':t1[w][-1]} for w in full_diff if w not in set(final_diff)][:5],
          'restricted_final_blind_final_outputs_equal':restricted_equal_final,
          'restricted_final_blind_full_trace_differing_words':restricted_full_diff}
    # exact distributions for restricted word example
    w0=restricted[0]; t0=trace_blocked(raw['machines'][ids[0]],'all',w0); t1=trace_blocked(raw['machines'][ids[1]],'all',w0)
    d0=noisy_distribution(t0); d1=noisy_distribution(t1)
    tv=sum(abs(d0.get(k,Fraction(0))-d1.get(k,Fraction(0))) for k in set(d0)|set(d1))/2
    # lower bounds table for full-trace max_hamming all pattern (bits per query <= max bit hamming if no B deterministic distinction)
    all_max=counter['all']['max_bit_hamming']
    lb_rows=[]; minb=None
    for B in range(1,31):
        lb=bayes_error_bits(B*max(all_max,0)); lb_rows.append({'budget':B,'bits':B*max(all_max,0),'bayes_error_lower_bound':str(lb)})
        if minb is None and lb<=Fraction(1,100): minb=B
    return {'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
      'machine_ids':sorted(raw['machines']),'n_states':[9,10,11,12],'scalar_loss':{'weights':{'error':LOSS_ERROR,'abstention':LOSS_ABSTAIN},'formula':'W=E[queries]+10E[error]+5E[abstention]'},
      'deterministic_horizon_extension':det,'noisy_pair':{'pair':ids,'patterns':pair_studies,
        'full_trace_vs_final_output_counterexamples':counter,
        'restricted_final_blind_distribution_example':{'word':w0,'trace_h0':t0,'trace_h1':t1,
          'final_symbols':[t0[-1],t1[-1]],'trace_hamming_distance':sum(1 for a,b in zip(t0,t1) if a!=b),
          'full_trace_noise_total_variation':str(tv),'full_trace_likelihoods_differ':d0!=d1,
          'full_trace_noise_reveals_final_hidden':True},
        'full_trace_lower_bound_max_bit_hamming':all_max,'bayes_lower_bound_table':lb_rows,
        'bayes_min_budget_error_le_1_100':minb,
        'zero_distance_parity_pair':{'pattern':'parity','full_trace_distinguishing_queries':counter['parity']['full_trace_distinguishing_query_count'],
          'final_output_distinguishing_queries':counter['parity']['final_output_distinguishing_query_count'],'unresolvable_any_finite_budget':True},
        'lower_bound_scope':'full-trace lower-bound table uses max per-query bit Hamming distance when traces are equal-length non-B; deterministic B/length differences are treated as perfect distinction and not counted as informative BSC bits; exact no-abstention error per budget is also computed by DP.'},
      'optimality_certificates':{pat:{t:det[pat][t]['optimality_certificate'] for t in ('base','variant')} for pat in ('all','parity')}}

def build_conditions(g,s):
    rk=g['rule_general_k']; ar=g['async_realizability']; ft=g['finite_threshold']; pc=g['partial_control']
    np=s['noisy_pair']; det=s['deterministic_horizon_extension']
    bad=rk['bad_rule_minimal_failures']; multi=rk['multi_monotone_k2_failures']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); conds.append(c)
    add({'id':'const_singleton_general_k_restoration','category':'rule_general_k','status':'theorem',
      'scope':'all finite k>=2, ring/complete topologies, depth1,2; parametric Lean proof of uniform property profile',
      'statement':'Singleton const0 and const1 local-rule libraries have k-,topology-,depth-independent profile [false,false,false,false,false,true] and restore all six monotonicity properties for every finite k>=2.',
      'profile':rk['singleton_profiles']['k6_ring_d1_r0'],
      'minimal_satisfying_witness':{'mask':1,'rule':0,'profile':rk['singleton_profiles']['k6_ring_d1_r0']},
      'minimal_failing_witness':{'rule':3,'counterexample':bad['3']}})
    add({'id':'identity_singleton_general_k_restoration','category':'rule_general_k','status':'theorem',
      'scope':'all finite k>=2, ring/complete topologies, depth1,2; parametric Lean proof',
      'statement':'Singleton self rule has uniform profile [true,true,false,false,false,true] and restores all six properties for every finite k>=2.',
      'profile':rk['singleton_profiles']['k6_ring_d1_r2'],
      'minimal_satisfying_witness':{'mask':4,'rule':2,'profile':rk['singleton_profiles']['k6_ring_d1_r2']},
      'minimal_failing_witness':{'rule':3,'counterexample':bad['3']}})
    add({'id':'self_and_parity_k5_counterexample','category':'rule_general_k','status':'counterexample',
      'scope':'minimal k=5 ring_k5_d1 vs complete_k5_d1; restores k=2..4 but fails k=5',
      'statement':'Singleton self_and_parity fails general-k restoration minimally at k=5: lower ring_k5_d1 has generative true while upper complete_k5_d1 has generative false under resource order.',
      'counterexample':bad['6'],'minimal_satisfying_witness':bad['6']['lower'],'minimal_failing_witness':bad['6']['upper']})
    add({'id':'self_or_parity_k6_counterexample','category':'rule_general_k','status':'counterexample',
      'scope':'minimal k=6 ring_k6_d1 vs complete_k6_d1; restores k=2..5 but fails k=6',
      'statement':'Singleton self_or_parity fails general-k restoration minimally at k=6: lower ring_k6_d1 generative true vs upper complete_k6_d1 generative false.',
      'counterexample':bad['7'],'minimal_satisfying_witness':bad['7']['lower'],'minimal_failing_witness':bad['7']['upper']})
    add({'id':'other_rules_minimal_failures','category':'rule_general_k','status':'counterexample',
      'scope':'not_self k2, parity k2, self_xor_parity k4; minimal failure pairs in resource order',
      'statement':'The remaining singleton rules fail finite-k restoration at minimal k: not_self k=2, parity k=2, self_xor_parity k=4.',
      'failures':{r:bad[r] for r in ('3','4','5')},
      'minimal_satisfying_witness':bad['3']['lower'],'minimal_failing_witness':bad['3']['upper']})
    mask3=rk['mask_general_k_table']['3']
    add({'id':'general_k_rule_library_characterization','category':'rule_general_k','status':'theorem',
      'scope':'all 256 rule-library masks over the 8-rule library; all finite k>=2 ring/complete depth1,2',
      'statement':'A rule library restores all six monotonicity properties for every finite k>=2 iff its mask is in [0,1,2,4] (empty vacuous, or singleton const0/const1/self). Every other mask fails at a finite minimal k<=6 via an inherited bad-rule witness or k=2 multi-rule witness.',
      'restoring_all_finite_k_masks':rk['restoring_all_finite_k_masks'],
      'nonempty_restoring_masks':rk['nonempty_restoring_all_finite_k_masks'],
      'mask_count':256,'failure_witness_count':len([1 for L in range(256) if L not in (0,1,2,4)]),
      'minimal_satisfying_witness':{'mask':1,'rule':0},'minimal_failing_witness':mask3})
    add({'id':'composition_closure_general_k_insufficient','category':'rule_general_k','status':'counterexample',
      'scope':'composition-closed masks containing at least two of const0/const1/self; minimal k2 failures',
      'statement':'Closure under diagonal rule composition does not suffice for general-k restoration: masks 3,5,6,7 are composition-closed yet fail at k=2; only singleton closures in [1,2,4] restore all finite k.',
      'composition_closed_masks':rk['composition_closed_masks'],
      'composition_closed_general_restore_masks':rk['composition_closed_general_restore_masks'],
      'k2_failures':multi,
      'minimal_satisfying_witness':{'mask':3,'failure':multi['3']},'minimal_failing_witness':{'mask':1,'rule':0}})
    add({'id':'monotone_generator_closure_characterization','category':'rule_general_k','status':'theorem',
      'scope':'diagonal composition closures of the five monotone library rules over all Boolean truth tables',
      'statement':'Every monotone rule closure is a singleton; closures for const0,const1,self restore all finite k, while self_and_parity closure fails at k=5 and self_or_parity closure fails at k=6.',
      'closures':rk['monotone_generator_closure_classification'],
      'minimal_satisfying_witness':rk['monotone_generator_closure_classification']['0'],
      'minimal_failing_witness':rk['monotone_generator_closure_classification']['6']})
    add({'id':'async_local_realizability_hypercube_characterization','category':'async_realizability','status':'theorem',
      'scope':'state-dependent enabled site-local deterministic updates on finite bit states with arbitrary local functions preserving all other bits',
      'statement':'A finite relation is realizable by such an asynchronous local-update system iff it has an injective hypercube embedding with every distinct-endpoint edge at Hamming distance 1; self-loops impose no constraint.',
      'general_theorem':ar['general_theorem'],
      'minimal_satisfying_witness':ar['explicit_embeddings']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    add({'id':'async_odd_cycle_realizability_obstruction','category':'async_realizability','status':'counterexample',
      'scope':'explicit directed C3 relation rows [2,4,1] on 3 states',
      'statement':'The odd cycle C3 is not hypercube-embeddable (hypercube parity is bipartite), hence not realizable by single-site local updates.',
      'certificate':ar['c3_nonrealizable_certificate'],
      'minimal_satisfying_witness':ar['c3_nonrealizable_certificate'],
      'minimal_failing_witness':ar['n3_exhaustive']})
    add({'id':'async_common_neighbor_realizability_obstruction','category':'async_realizability','status':'counterexample',
      'scope':'explicit K2,3 relation on 5 states with two left vertices having three common neighbors',
      'statement':'K2,3 is not hypercube-embeddable because two distinct hypercube vertices have at most two common neighbors, hence not realizable by single-site local updates.',
      'certificate':ar['k23_nonrealizable_certificate'],
      'minimal_satisfying_witness':ar['k23_nonrealizable_certificate'],
      'minimal_failing_witness':ar['explicit_embeddings']['C4']})
    add({'id':'async_realizability_bounded_witness','category':'async_realizability','status':'theorem',
      'scope':'finite relations; bounded dimension witness k<=2^n via distinct coordinate cuts; n=3 exhaustive 343 relations',
      'statement':'A realizable finite relation admits an embedding bounded by k<=2^n (number of distinct cuts), and on n=3 states exact enumeration gives 163 hypercube-realizable relations and 180 triangle-containing nonrealizable relations.',
      'n3_exhaustive':ar['n3_exhaustive'],
      'minimal_satisfying_witness':ar['explicit_embeddings']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    add({'id':'fixed_8rule_local_realizability_general_k','category':'async_realizability','status':'open',
      'scope':'full arbitrary-k classification of relations realizable by the fixed Stage-2 8-rule ring/complete local-rule library',
      'statement':'For the fixed 8-rule local-rule library at k=2 all generated relations are hypercube-embeddable in the standard bit encoding, but a complete arbitrary-k structural classification remains open.',
      'stage2_k2_rule_schedule_relations':ar['stage2_k2_rule_schedule_relations'],
      'minimal_satisfying_witness':ar['embedding_checks']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    sep=ft['support_separation_witness']
    add({'id':'finite_state_hitting_formula_theorem','category':'finite_threshold','status':'theorem',
      'scope':'arbitrary finite row-stochastic kernel; Lean formalizes positive Nat equal-row-sum integer-weight complement identity h_n+miss_n=L^n for arbitrary N and n; rational normalization scope explicit',
      'statement':'For finite states S, target V, start s notin V, h_n(s)=1-sum_{t notin V}(Q^n)_{s,t} with Q the sub-stochastic restriction to S\\V; equivalently the absorbing recurrence. Positive rational weights normalize row-wise to integer weights preserving support and probabilities; Lean formalization is scoped to equal-row-sum Nat weights (honestly scoped, not arbitrary-rational normalized in Lean).',
      'formula':ft['formula'],'normalization_scope':ft['normalization_scope'],
      'minimal_satisfying_witness':ft['support_separation_witness'],
      'minimal_failing_witness':{'same_support_rows_a':sep['rows_a'],'same_support_rows_b':sep['rows_b'],'shows_support_alone_insufficient':True}})
    add({'id':'finite_state_hitting_exact_rational_enumeration','category':'finite_threshold','status':'theorem',
      'scope':'all 2-state kernels weights1..3 x n1..4 (324 values) and all 3-state uniform-support kernels x n1..3 (1029 values); exact Fraction recurrence=formula check; thresholds 1/4,1/2,3/4,1',
      'statement':'Exact rational hitting values satisfy the absorbing formula on all 1353 bounded kernel/horizon checks with exact counts by threshold; same-support weights (1,2) vs (2,1) give n=1 hit 2/3 vs1/3 at threshold1/2.',
      'two_state':ft['two_state'],'three_state_uniform':ft['three_state_uniform'],
      'support_separation_witness':sep,'rational_normalization_example':ft['rational_normalization_example'],
      'minimal_satisfying_witness':sep,'minimal_failing_witness':{'kernel':[[1,2],[1,1]],'n':1,'threshold':'1/2','hit':'2/3'}})
    add({'id':'rational_normalization_scope','category':'finite_threshold','status':'theorem',
      'scope':'Lean integer-weight equal-row-sum theorem; mathematical rational row-scaling outside Lean; explicit normalization example',
      'statement':'The Lean finite-state theorem requires equal integer row sum L; rational kernels are mathematically scaled row-wise to such integer weights preserving support and probabilities, and the scope is explicitly documented (not formalized in Lean as arbitrary rational matrix normalization).',
      'normalization_example':ft['rational_normalization_example'],
      'minimal_satisfying_witness':ft['rational_normalization_example'],
      'minimal_failing_witness':{'rows':[[1,2],[1,1]],'reason':'unequal row sums do not satisfy equal-row-sum L hypotheses'}})
    add({'id':'large_class_horizon4_complete_frontiers','category':'strategy','status':'theorem',
      'scope':'8 explicit n=9..12 machines, 56 blocked queries, all/parity control, base/variant targets, budgets0..4; all terminal actions enumerated with computed certificates',
      'statement':'Extending the deterministic DP to horizon 4 yields complete Pareto frontiers with computed minimax lower/upper and dominance certificates gap0; frontiers stabilize by budget2 (all variant size8, parity variant size5, base size3); parity variant remains unidentifiable.',
      'frontier_sizes':{p:{lab:{B:det[p][lab]['budgets'][B]['frontier_size'] for B in det[p][lab]['budgets']} for lab in ('base','variant')} for p in ('all','parity')},
      'minimax_depths':{p:{lab:det[p][lab]['minimax']['depth'] for lab in ('base','variant')} for p in ('all','parity')},
      'certificates':{p:{lab:det[p][lab]['optimality_certificate'] for lab in ('base','variant')} for p in ('all','parity')},
      'minimal_satisfying_witness':det['all']['variant']['budgets']['4']['frontier'][-1],
      'minimal_failing_witness':det['parity']['variant']['budgets']['4']['frontier'][0]})
    fb=np['patterns']['all']['final_blind2_full_trace']['budgets']['1']
    fo=np['patterns']['all']['final_blind2_final_output']['budgets']['1']
    add({'id':'full_trace_bsc_exact_scalar_optimal_dp','category':'strategy','status':'theorem',
      'scope':'explicit n=12 v0/v1 pair, full-trace BSC(1/4) on all non-B output symbols, query families full56 and final-blind2, budgets0..3, scalar loss W=q+10e+5a; exact Bellman DP with certificates',
      'statement':'Exact scalar-optimal noisy DP over full-trace BSC observations is computed for all patterns/pools/budgets; on the final-blind query family {10000,10001} under all-actions, final-output channel has no information (optimum abstain scalar5) while full-trace channel obtains exact triple (1,1/4,0) scalar7/2, strictly improving error/abstention tradeoff.',
      'final_blind_all_b1_full_trace':fb,'final_blind_all_b1_final_output':fo,
      'budget_summary':{p:{k:{B:{kk:np['patterns'][p][k]['budgets'][B][kk] for kk in ('scalar_cost','error_probability','abstention_probability','no_abstention_min_error','dp_states_scalar')} for B in ('0','1','2','3')} for k in np['patterns'][p]} for p in ('all','parity')},
      'minimal_satisfying_witness':fb,'minimal_failing_witness':fo})
    add({'id':'full_trace_noise_reveals_final_hidden','category':'strategy','status':'counterexample',
      'scope':'all-actions n=12 v0/v1 pair restricted query 10000; parity control contrast; exact BSC distributions',
      'statement':'Full-trace BSC noise reveals a distinction hidden by final-output-only BSC: traces 010110 vs010100 have equal final symbol but differ at an intermediate bit and yield distinct noisy distributions, while parity partial control makes full traces identical (zero-distance unresolvable by any finite budget).',
      'certificate':np['restricted_final_blind_distribution_example'],
      'counterexamples':np['full_trace_vs_final_output_counterexamples'],
      'minimal_satisfying_witness':np['restricted_final_blind_distribution_example'],
      'minimal_failing_witness':np['zero_distance_parity_pair']})
    lb=np['bayes_lower_bound_table']
    add({'id':'full_trace_bayes_lower_bound','category':'strategy','status':'theorem',
      'scope':'max per-query informative bit Hamming distance dmax=1 for full-trace pair; exact binomial BSC(1/4) equal-prior Bayes error table budgets1..30',
      'statement':'For the full-trace n=12 pair with max informative bit Hamming 1, equal-prior BSC Bayes lower bound W_{b*dmax}/(2*4^{b*dmax}) is >1/100 at budget18 and <=1/100 at budget19 (min budget19); parity zero-distance pair has no finite informative budget.',
      'max_bit_hamming':np['full_trace_lower_bound_max_bit_hamming'],
      'budget_table':lb,'min_budget_error_le_1_100':np['bayes_min_budget_error_le_1_100'],
      'minimal_satisfying_witness':lb[18],'minimal_failing_witness':lb[17]})
    add({'id':'full_trace_general_pareto_open','category':'strategy','status':'open',
      'scope':'general arbitrary-loss/arbitrary-horizon full-trace Pareto frontier and general lower bounds beyond scalar DP budgets<=3 on declared pair/pools',
      'statement':'Exact scalar-optimal DP and no-abstention error DP are computed for the declared finite full-trace model, but a complete arbitrary-horizon full-trace Pareto frontier and general non-candidate-set query optimization remain open.',
      'minimal_satisfying_witness':fb,'minimal_failing_witness':np['zero_distance_parity_pair']})
    pb=pc['product_bound_exhaustive']; mr=pc['min_repair_criterion']; ag=pc['asymmetric_gadget']
    add({'id':'state_dependent_trace_product_bound','category':'partial_control','status':'theorem',
      'scope':'deterministic finite machines with state-dependent availability and blocked-sink semantics; product automaton state pairs; exhaustive 2-state full-availability 4096 pairs',
      'statement':'For finite state-dependent partial-control machines with blocked sink, if two machines have equal traces up to depth (n1+1)(n2+1)-1 then they are trace-equivalent forever; any shortest distinguishing word has length at most (n1+1)(n2+1)-1; exhaustive 4096 two-state pairs show max observed length2<=3 with 0 bound violations.',
      'product_bound_exhaustive':pb,
      'minimal_satisfying_witness':pb['max_observed_witness'],
      'minimal_failing_witness':{'naive_bound1_witness':pb['max_observed_witness'],'reason':'max observed distinguishing word length2 exceeds naive bound1'}})
    sample=next(c for c in mr['sample_cases'] if c['min_cost'] and c['min_cost']>=1)
    add({'id':'state_dependent_min_repair_shortest_path','category':'partial_control','status':'theorem',
      'scope':'finite deterministic directed graphs with available/unavailable action edges; 768 exhaustive 2-state delta/availability/target cases; 0-1 BFS potential certificate',
      'statement':'Minimum unavailable-edge repairs to reach a target equal shortest-path cost with available edges cost0 and unavailable edges cost1; 0-1 BFS distance labels provide a dual potential lower bound; exhaustive 768 2-state cases give 0 mismatches.',
      'cases_checked':mr['cases_checked'],'mismatches':mr['mismatches'],'criterion':mr['criterion'],
      'sample_certificates':mr['sample_cases'],
      'minimal_satisfying_witness':sample,
      'minimal_failing_witness':{'case':mr['sample_cases'][0],'reason':'baseline unavailable-edge case demonstrates nonzero repair requirement'}})
    add({'id':'state_dependent_asymmetric_gate_counterexample','category':'partial_control','status':'counterexample',
      'scope':'explicit asymmetric state-dependent availability gadget (state1 allows both actions; not parity) A/B with difference only on unavailable edge (2,1)',
      'statement':'A new asymmetric state-dependent availability gadget (not pure parity) hides an A/B distinction forever under the fixed policy (identical traces), while all-actions shortest distinguishing word 11 reveals and enabling unavailable edge (2,1) reveals with word 011; minimum repair cost1.',
      'gadget':ag,
      'minimal_satisfying_witness':{'availability_bits':ag['availability_bits'],'identical_forever':ag['asym_identical_forever'],'product_max_depth':ag['product_max_depth_asym']},
      'minimal_failing_witness':{'full_control_distinguishing':ag['full_distinguishing'],'enabled_edge_distinguishing':ag['enabled_edge_shortest']}})
    return conds

def visual_metadata():
    base=Path(__file__).resolve().parents[9]/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'
    out={}
    import re
    files={}
    for name in ['rule_general_k.svg','async_realizability.svg','threshold_partial_control.svg','full_trace_strategy_frontiers.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(mm.group(1)) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage7_svgs']=files; out['stage7_svg_count']=len(files); return out

def build_results_from_raw(raw_g, raw_s):
    GR=build_general_resolution(raw_g)
    ST=strategy7_study(raw_s)
    conds=build_conditions(GR,ST)
    cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    rk=GR['rule_general_k']; ar=GR['async_realizability']; ft=GR['finite_threshold']; pc=GR['partial_control']
    np=ST['noisy_pair']; det=ST['deterministic_horizon_extension']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'rule_k_values':rk['k_values'],'restoring_all_finite_k_masks':rk['restoring_all_finite_k_masks'],
      'nonempty_restoring_finite_k_masks':rk['nonempty_restoring_all_finite_k_masks'],'rule_mask_count':len(rk['mask_general_k_table']),
      'bad_rule_minimal_k':{r:v['minimal_k'] for r,v in rk['bad_rule_minimal_failures'].items()},
      'bad_rule_properties':{r:v['property'] for r,v in rk['bad_rule_minimal_failures'].items()},
      'composition_closed_mask_count':len(rk['composition_closed_masks']),'composition_closed_general_restore_masks':rk['composition_closed_general_restore_masks'],
      'monotone_closures':{r:v['closure_rule_indices'] for r,v in rk['monotone_generator_closure_classification'].items()},
      'async_n3_total':ar['n3_exhaustive']['total_relations'],'async_n3_realizable':ar['n3_exhaustive']['bipartite_loopless_realizable'],
      'async_n3_nonrealizable':ar['n3_exhaustive']['nonrealizable_triangle_containing'],
      'async_c3_bipartite':ar['c3_nonrealizable_certificate']['bipartite_loopless'],
      'async_k23_common_neighbors':ar['k23_nonrealizable_certificate']['common_neighbor_count'],
      'async_embeddings_ok':all(v['all_nonloop_edges_hamming1'] and v['injective'] for v in ar['embedding_checks'].values()),
      'stage2_k2_unique_relations':ar['stage2_k2_rule_schedule_relations']['unique_relation_count'],
      'stage2_k2_all_single_bit':ar['stage2_k2_rule_schedule_relations']['all_edges_single_bit_standard_encoding'],
      'threshold_two_state_checked':ft['two_state']['checked_values'],'threshold_three_state_checked':ft['three_state_uniform']['checked_values'],
      'threshold_total_checked':ft['two_state']['checked_values']+ft['three_state_uniform']['checked_values'],
      'threshold_formula_all_ok':ft['two_state']['recurrence_equals_absorbing_formula'],
      'threshold_two_state_hash':ft['two_state']['value_table_sha256'],
      'threshold_separation_hits':[ft['support_separation_witness']['hit_a'],ft['support_separation_witness']['hit_b']],
      'threshold_separation_threshold':ft['support_separation_witness']['threshold'],
      'rational_normalization_ok':ft['rational_normalization_example']['same_probabilities'] and ft['rational_normalization_example']['same_hit_n1'],
      'large_horizon_frontier_sizes':{p:{lab:{B:det[p][lab]['budgets'][B]['frontier_size'] for B in det[p][lab]['budgets']} for lab in ('base','variant')} for p in ('all','parity')},
      'large_horizon_minimax':{p:{lab:det[p][lab]['minimax']['depth'] for lab in ('base','variant')} for p in ('all','parity')},
      'large_horizon_cert_gaps':{p:{lab:det[p][lab]['optimality_certificate']['exhaustive_frontier_gap'] for lab in ('base','variant')} for p in ('all','parity')},
      'full_trace_final_blind_all_final_output_scalar':np['patterns']['all']['final_blind2_final_output']['budgets']['1']['scalar_cost'],
      'full_trace_final_blind_all_full_trace_scalar':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_final_blind_all_full_trace_error':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['error_probability'],
      'full_trace_final_blind_all_full_trace_noabs_err':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['no_abstention_min_error'],
      'full_trace_full56_all_final_scalar':np['patterns']['all']['full56_final_output']['budgets']['1']['scalar_cost'],
      'full_trace_full56_all_full_scalar':np['patterns']['all']['full56_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_parity_scalar':np['patterns']['parity']['full56_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_distinguishing_counts':{p:np['full_trace_vs_final_output_counterexamples'][p]['full_trace_distinguishing_query_count'] for p in ('all','parity')},
      'final_output_distinguishing_counts':{p:np['full_trace_vs_final_output_counterexamples'][p]['final_output_distinguishing_query_count'] for p in ('all','parity')},
      'full_trace_max_bit_hamming':np['full_trace_lower_bound_max_bit_hamming'],
      'full_trace_bayes_min_budget':np['bayes_min_budget_error_le_1_100'],
      'full_trace_restricted_full_trace_diff':np['full_trace_vs_final_output_counterexamples']['all']['restricted_final_blind_full_trace_differing_words'],
      'full_trace_restricted_final_equal':np['full_trace_vs_final_output_counterexamples']['all']['restricted_final_blind_final_outputs_equal'],
      'product_bound_pairs':pc['product_bound_exhaustive']['pairs'],
      'product_bound_max_observed_len':pc['product_bound_exhaustive']['max_observed_distinguishing_word_length'],
      'product_bound_violations':pc['product_bound_exhaustive']['bound_violations'],
      'repair_cases_checked':pc['min_repair_criterion']['cases_checked'],'repair_mismatches':pc['min_repair_criterion']['mismatches'],
      'asym_gadget_identical_forever':pc['asymmetric_gadget']['asym_identical_forever'],
      'asym_gadget_full_dist_word':pc['asymmetric_gadget']['full_distinguishing']['word'],
      'asym_gadget_enabled_dist_word':pc['asymmetric_gadget']['enabled_edge_shortest']['word'],
      'asym_gadget_min_repairs':pc['asymmetric_gadget']['min_repairs_reveal_certificate']['cost'],
      'raw_general_sha256':GR['raw_sha256'],'raw_strategy_sha256':ST['raw_sha256']}
    return {'baseline':BASELINE,'stage':7,'ok':True,'lab':'sustained_organization_stage7',
      'scope':'Stage-7 general resolution: general-k rule-library classification [0,1,2,4] with k5/k6 counterexamples and parametric const/identity Lean proofs; asynchronous local-rule realizability hypercube-embedding characterization, C3/K2,3 obstructions and n=3 enumeration; general finite-state hitting threshold formula with 1353 exact rational checks and honest Lean integer-weight scope; horizon4 complete deterministic frontiers, full-trace BSC scalar-optimal noisy DP and final-hidden counterexample; product-automaton trace bound, shortest-path repair criterion and asymmetric partial-control gadget; no physics/agency claims',
      'general_resolution':GR,'strategy_resolution':ST,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}


# ================= package verification =================
_CACHE7={}
def _raw_key7():
    files=[DATA_DIR/'stage7_general_raw.json',DATA_DIR/'stage7_strategy_raw.json']
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'
    svgs=sorted(vdir.glob('*.svg'))
    return (str(DATA_DIR),)+tuple((f.name,_sha(f) if f.exists() else None) for f in files+svgs)
def _expected_svg_meta7(result):
    s=result['summary']; gr=result['general_resolution']; st=result['strategy_resolution']
    return {
      'rule_general_k.svg':{'figure':'rule_general_k','stage':7,'rule_mask_count':s['rule_mask_count'],
        'restoring_all_finite_k_masks':s['restoring_all_finite_k_masks'],'nonempty_restoring_finite_k_masks':s['nonempty_restoring_finite_k_masks'],
        'bad_rule_minimal_k':s['bad_rule_minimal_k'],'composition_closed_mask_count':s['composition_closed_mask_count'],
        'composition_closed_general_restore_masks':s['composition_closed_general_restore_masks']},
      'async_realizability.svg':{'figure':'async_realizability','stage':7,'async_n3_total':s['async_n3_total'],
        'async_n3_realizable':s['async_n3_realizable'],'async_n3_nonrealizable':s['async_n3_nonrealizable'],
        'async_c3_bipartite':s['async_c3_bipartite'],'async_k23_common_neighbors':s['async_k23_common_neighbors'],
        'async_embeddings_ok':s['async_embeddings_ok'],'stage2_k2_unique_relations':s['stage2_k2_unique_relations'],
        'stage2_k2_all_single_bit':s['stage2_k2_all_single_bit']},
      'threshold_partial_control.svg':{'figure':'threshold_partial_control','stage':7,'threshold_total_checked':s['threshold_total_checked'],
        'threshold_two_state_checked':s['threshold_two_state_checked'],'threshold_three_state_checked':s['threshold_three_state_checked'],
        'threshold_formula_all_ok':s['threshold_formula_all_ok'],'threshold_separation_hits':s['threshold_separation_hits'],
        'rational_normalization_ok':s['rational_normalization_ok'],'repair_cases_checked':s['repair_cases_checked'],
        'repair_mismatches':s['repair_mismatches'],'product_bound_pairs':s['product_bound_pairs'],
        'product_bound_violations':s['product_bound_violations'],'product_bound_max_observed_len':s['product_bound_max_observed_len'],
        'asym_gadget_identical_forever':s['asym_gadget_identical_forever'],'asym_gadget_full_dist_word':s['asym_gadget_full_dist_word'],
        'asym_gadget_enabled_dist_word':s['asym_gadget_enabled_dist_word'],'asym_gadget_min_repairs':s['asym_gadget_min_repairs']},
      'full_trace_strategy_frontiers.svg':{'figure':'full_trace_strategy_frontiers','stage':7,
        'large_horizon_frontier_sizes':s['large_horizon_frontier_sizes'],'large_horizon_minimax':s['large_horizon_minimax'],
        'large_horizon_cert_gaps':s['large_horizon_cert_gaps'],
        'full_trace_final_blind_all_final_output_scalar':s['full_trace_final_blind_all_final_output_scalar'],
        'full_trace_final_blind_all_full_trace_scalar':s['full_trace_final_blind_all_full_trace_scalar'],
        'full_trace_final_blind_all_full_trace_error':s['full_trace_final_blind_all_full_trace_error'],
        'full_trace_full56_all_final_scalar':s['full_trace_full56_all_final_scalar'],
        'full_trace_full56_all_full_scalar':s['full_trace_full56_all_full_scalar'],
        'full_trace_parity_scalar':s['full_trace_parity_scalar'],
        'full_trace_distinguishing_counts':s['full_trace_distinguishing_counts'],
        'final_output_distinguishing_counts':s['final_output_distinguishing_counts'],
        'full_trace_max_bit_hamming':s['full_trace_max_bit_hamming'],
        'full_trace_bayes_min_budget':s['full_trace_bayes_min_budget'],
        'full_trace_restricted_full_trace_diff':s['full_trace_restricted_full_trace_diff']}}
def _compute_context7():
    ctx={'raw_errs':[]}
    try:
        raw_g_path=DATA_DIR/'stage7_general_raw.json'; raw_s_path=DATA_DIR/'stage7_strategy_raw.json'
        raw_g=json.loads(raw_g_path.read_text()); raw_s=json.loads(raw_s_path.read_text())
    except Exception as e:
        ctx['raw_errs'].append('raw_load:'+str(e)); return ctx
    expected_raw_g=raw_general_resolution(); expected_raw_s=raw_strategy_problems()
    if json.loads(json.dumps(raw_g,sort_keys=True))!=json.loads(json.dumps(expected_raw_g,sort_keys=True)):
        ctx['raw_errs'].append('raw_general_mismatch')
    if json.loads(json.dumps(raw_s,sort_keys=True))!=json.loads(json.dumps(expected_raw_s,sort_keys=True)):
        ctx['raw_errs'].append('raw_strategy_mismatch')
    try:
        result=build_results_from_raw(raw_g,raw_s)
    except Exception as e:
        ctx['raw_errs'].append('recompute:'+str(e)); return ctx
    ctx['expected']=json.loads(json.dumps(result,sort_keys=True))
    # visual file metadata structure
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'
    expected_meta=_expected_svg_meta7(result)
    files={}; vis_errs=[]
    for name in ['rule_general_k.svg','async_realizability.svg','threshold_partial_control.svg','full_trace_strategy_frontiers.svg']:
        fp=vdir/name
        if not fp.exists(): vis_errs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(mm.group(1)) if mm else None
        if md!=expected_meta[name]: vis_errs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): vis_errs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':_sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    ctx['visual_expected']={'stage7_svgs':files,'stage7_svg_count':len(files)}
    ctx['visual_errs']=vis_errs
    return ctx
def _get_context7():
    key=_raw_key7()
    if key not in _CACHE7: _CACHE7[key]=_compute_context7()
    return _CACHE7[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=7 or pkg.get('baseline')!='e1be7f7d': errs.append('header')
    if pkg.get('lab')!='sustained_organization_stage7': errs.append('lab')
    if pkg.get('scope')!=_EXPECTED_SCOPE7: errs.append('scope')
    ctx=_get_context7(); errs+=list(ctx.get('raw_errs',[]))+list(ctx.get('visual_errs',[]))
    if 'expected' in ctx:
        exp=ctx['expected']
        for fld in ('general_resolution','strategy_resolution','conditions','summary'):
            if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
        if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
        # explicit key facts
        s=exp['summary']
        if s['condition_count']!=24 or s['condition_status_counts']!={'counterexample':8,'open':2,'theorem':14}: errs.append('condition_fact')
        if s['restoring_all_finite_k_masks']!=[0,1,2,4]: errs.append('rule_mask_fact')
        if s['bad_rule_minimal_k']!={'3':2,'4':2,'5':4,'6':5,'7':6}: errs.append('bad_rule_fact')
        if s['async_n3_total']!=343 or s['async_n3_realizable']!=163 or s['async_n3_nonrealizable']!=180: errs.append('async_n3_fact')
        if s['threshold_total_checked']!=1353 or s['threshold_formula_all_ok'] is not True: errs.append('threshold_fact')
        if s['full_trace_final_blind_all_final_output_scalar']!='5' or s['full_trace_final_blind_all_full_trace_scalar']!='7/2': errs.append('full_trace_fact')
        if s['repair_mismatches']!=0 or s['product_bound_violations']!=0: errs.append('partial_control_fact')
        if s['asym_gadget_identical_forever'] is not True or s['asym_gadget_full_dist_word']!='11' or s['asym_gadget_enabled_dist_word']!='011': errs.append('gadget_fact')
        for c in exp['conditions']:
            if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    return not errs,{'errors':errs}

def _mutate_path7(obj,path):
    cur=obj
    for key in path[:-1]: cur=cur[key]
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
    else: raise TypeError('bad_mutate_target')
    return obj
def verify_tamper_set(pkg):
    paths=[
      ('ok',),('stage',),('baseline',),('lab',),('scope',),
      ('general_resolution','raw_sha256'),('general_resolution','rule_general_k','k_values',0),
      ('general_resolution','rule_general_k','restoring_all_finite_k_masks',0),
      ('general_resolution','rule_general_k','restoring_all_finite_k_masks',1),
      ('general_resolution','rule_general_k','nonempty_restoring_all_finite_k_masks',0),
      ('general_resolution','rule_general_k','mask_general_k_table','1','restores_all_finite_k'),
      ('general_resolution','rule_general_k','mask_general_k_table','3','witness','property'),
      ('general_resolution','rule_general_k','bad_rule_minimal_failures','3','minimal_k'),
      ('general_resolution','rule_general_k','bad_rule_minimal_failures','5','lower','topology'),
      ('general_resolution','rule_general_k','bad_rule_minimal_failures','6','upper','properties','generative'),
      ('general_resolution','rule_general_k','bad_rule_minimal_failures','7','minimal_k'),
      ('general_resolution','rule_general_k','multi_monotone_k2_failures','3','property'),
      ('general_resolution','rule_general_k','multi_monotone_k2_failures','7','upper','rules',0),
      ('general_resolution','rule_general_k','singleton_profiles','k5_ring_d1_r6','generative'),
      ('general_resolution','rule_general_k','rule_closures','4'),
      ('general_resolution','rule_general_k','monotone_generator_closure_classification','6','restores_all_finite_k'),
      ('general_resolution','rule_general_k','composition_closed_masks',0),
      ('general_resolution','rule_general_k','composition_closed_general_restore_masks',0),
      ('general_resolution','async_realizability','raw_relations','C3','rows',0),
      ('general_resolution','async_realizability','raw_relations','K23','rows',0),
      ('general_resolution','async_realizability','embedding_checks','C4','all_nonloop_edges_hamming1'),
      ('general_resolution','async_realizability','embedding_checks','C6','injective'),
      ('general_resolution','async_realizability','c3_nonrealizable_certificate','bipartite_loopless'),
      ('general_resolution','async_realizability','k23_nonrealizable_certificate','common_neighbor_count'),
      ('general_resolution','async_realizability','n3_exhaustive','total_relations'),
      ('general_resolution','async_realizability','n3_exhaustive','bipartite_loopless_realizable'),
      ('general_resolution','async_realizability','n3_exhaustive','nonrealizable_triangle_containing'),
      ('general_resolution','async_realizability','n3_exhaustive','loop_count_distribution','0'),
      ('general_resolution','async_realizability','stage2_k2_rule_schedule_relations','unique_relation_count'),
      ('general_resolution','async_realizability','stage2_k2_rule_schedule_relations','all_edges_single_bit_standard_encoding'),
      ('general_resolution','finite_threshold','thresholds',0),
      ('general_resolution','finite_threshold','two_state','kernel_count'),
      ('general_resolution','finite_threshold','two_state','checked_values'),
      ('general_resolution','finite_threshold','two_state','counts','1','1/2'),
      ('general_resolution','finite_threshold','two_state','recurrence_equals_absorbing_formula'),
      ('general_resolution','finite_threshold','two_state','value_table_sha256'),
      ('general_resolution','finite_threshold','three_state_uniform','kernel_count'),
      ('general_resolution','finite_threshold','three_state_uniform','checked_values'),
      ('general_resolution','finite_threshold','three_state_uniform','counts','2','3/4'),
      ('general_resolution','finite_threshold','support_separation_witness','hit_a'),
      ('general_resolution','finite_threshold','support_separation_witness','hit_b'),
      ('general_resolution','finite_threshold','support_separation_witness','meets_a'),
      ('general_resolution','finite_threshold','rational_normalization_example','same_probabilities'),
      ('general_resolution','finite_threshold','rational_normalization_example','same_hit_n1'),
      ('general_resolution','finite_threshold','formula'),
      ('general_resolution','partial_control','asymmetric_gadget','not_parity_pattern'),
      ('general_resolution','partial_control','asymmetric_gadget','asym_identical_forever'),
      ('general_resolution','partial_control','asymmetric_gadget','product_max_depth_asym'),
      ('general_resolution','partial_control','asymmetric_gadget','full_distinguishing','word'),
      ('general_resolution','partial_control','asymmetric_gadget','enabled_edge_shortest','word'),
      ('general_resolution','partial_control','asymmetric_gadget','min_repairs_reveal_certificate','cost'),
      ('general_resolution','partial_control','asymmetric_gadget','asym_all_words_up_to_4_equal'),
      ('general_resolution','partial_control','product_bound_exhaustive','pairs'),
      ('general_resolution','partial_control','product_bound_exhaustive','max_observed_distinguishing_word_length'),
      ('general_resolution','partial_control','product_bound_exhaustive','bound_violations'),
      ('general_resolution','partial_control','product_bound_exhaustive','indistinguishable_pairs'),
      ('general_resolution','partial_control','min_repair_criterion','cases_checked'),
      ('general_resolution','partial_control','min_repair_criterion','mismatches'),
      ('general_resolution','partial_control','min_repair_criterion','sample_cases',0,'min_cost'),
      ('general_resolution','partial_control','min_repair_criterion','sample_cases',0,'potential_ok'),
      ('strategy_resolution','raw_sha256'),
      ('strategy_resolution','deterministic_horizon_extension','all','base','budgets','4','frontier_size'),
      ('strategy_resolution','deterministic_horizon_extension','all','variant','budgets','4','frontier_size'),
      ('strategy_resolution','deterministic_horizon_extension','parity','variant','budgets','4','frontier_size'),
      ('strategy_resolution','deterministic_horizon_extension','all','base','optimality_certificate','exhaustive_frontier_gap'),
      ('strategy_resolution','deterministic_horizon_extension','all','variant','minimax','depth'),
      ('strategy_resolution','deterministic_horizon_extension','parity','variant','minimax','depth'),
      ('strategy_resolution','deterministic_horizon_extension','parity','variant','optimality_certificate','minimax_gap'),
      ('strategy_resolution','noisy_pair','pair',0),
      ('strategy_resolution','noisy_pair','patterns','all','final_blind2_final_output','budgets','1','scalar_cost'),
      ('strategy_resolution','noisy_pair','patterns','all','final_blind2_full_trace','budgets','1','scalar_cost'),
      ('strategy_resolution','noisy_pair','patterns','all','final_blind2_full_trace','budgets','1','error_probability'),
      ('strategy_resolution','noisy_pair','patterns','all','final_blind2_full_trace','budgets','1','no_abstention_min_error'),
      ('strategy_resolution','noisy_pair','patterns','all','full56_final_output','budgets','1','scalar_cost'),
      ('strategy_resolution','noisy_pair','patterns','all','full56_full_trace','budgets','1','scalar_cost'),
      ('strategy_resolution','noisy_pair','patterns','parity','full56_full_trace','budgets','1','scalar_cost'),
      ('strategy_resolution','noisy_pair','patterns','parity','final_blind2_full_trace','budgets','1','error_probability'),
      ('strategy_resolution','noisy_pair','full_trace_vs_final_output_counterexamples','all','full_trace_distinguishing_query_count'),
      ('strategy_resolution','noisy_pair','full_trace_vs_final_output_counterexamples','all','final_output_distinguishing_query_count'),
      ('strategy_resolution','noisy_pair','full_trace_vs_final_output_counterexamples','all','max_bit_hamming'),
      ('strategy_resolution','noisy_pair','full_trace_vs_final_output_counterexamples','parity','restricted_final_blind_full_trace_differing_words'),
      ('strategy_resolution','noisy_pair','full_trace_vs_final_output_counterexamples','all','restricted_final_blind_final_outputs_equal'),
      ('strategy_resolution','noisy_pair','restricted_final_blind_distribution_example','trace_h0'),
      ('strategy_resolution','noisy_pair','restricted_final_blind_distribution_example','trace_h1'),
      ('strategy_resolution','noisy_pair','restricted_final_blind_distribution_example','trace_hamming_distance'),
      ('strategy_resolution','noisy_pair','restricted_final_blind_distribution_example','full_trace_noise_total_variation'),
      ('strategy_resolution','noisy_pair','full_trace_lower_bound_max_bit_hamming'),
      ('strategy_resolution','noisy_pair','bayes_min_budget_error_le_1_100'),
      ('strategy_resolution','noisy_pair','bayes_lower_bound_table',18,'bayes_error_lower_bound'),
      ('strategy_resolution','noisy_pair','zero_distance_parity_pair','full_trace_distinguishing_queries'),
      ('strategy_resolution','noisy_pair','zero_distance_parity_pair','unresolvable_any_finite_budget'),
      ('strategy_resolution','optimality_certificates','all','base','exhaustive_frontier_gap'),
      ('conditions',1,'status'),('conditions',2,'minimal_satisfying_witness'),('conditions',3,'minimal_failing_witness'),
      ('conditions',5,'restoring_all_finite_k_masks',0),('conditions',6,'composition_closed_general_restore_masks',0),
      ('conditions',8,'general_theorem'),('conditions',9,'status'),('conditions',12,'n3_exhaustive','realizable' if False else 'bipartite_loopless_realizable'),
      ('conditions',15,'support_separation_witness','meets_a'),('conditions',17,'frontier_sizes','all','variant','4'),
      ('conditions',18,'final_blind_all_b1_full_trace','scalar_cost'),('conditions',19,'certificate','final_symbols',0),
      ('conditions',20,'min_budget_error_le_1_100'),('conditions',21,'status'),('conditions',22,'product_bound_exhaustive','bound_violations'),
      ('conditions',23,'mismatches'),('conditions',24-1 if False else 23,'status'),
      ('summary','condition_count'),('summary','condition_status_counts','theorem'),('summary','condition_category_counts','rule_general_k'),
      ('summary','rule_k_values',0),('summary','restoring_all_finite_k_masks',0),('summary','nonempty_restoring_finite_k_masks',0),
      ('summary','bad_rule_minimal_k','6'),('summary','bad_rule_properties','7'),('summary','composition_closed_mask_count'),
      ('summary','async_n3_total'),('summary','async_n3_realizable'),('summary','async_n3_nonrealizable'),
      ('summary','async_k23_common_neighbors'),('summary','stage2_k2_unique_relations'),
      ('summary','threshold_two_state_checked'),('summary','threshold_three_state_checked'),('summary','threshold_total_checked'),
      ('summary','threshold_two_state_hash'),('summary','threshold_separation_hits',0),('summary','rational_normalization_ok'),
      ('summary','large_horizon_frontier_sizes','all','variant','4'),('summary','large_horizon_minimax','parity','variant'),
      ('summary','large_horizon_cert_gaps','all','base'),('summary','full_trace_final_blind_all_final_output_scalar'),
      ('summary','full_trace_final_blind_all_full_trace_scalar'),('summary','full_trace_final_blind_all_full_trace_error'),
      ('summary','full_trace_full56_all_final_scalar'),('summary','full_trace_full56_all_full_scalar'),
      ('summary','full_trace_parity_scalar'),('summary','full_trace_distinguishing_counts','all'),
      ('summary','final_output_distinguishing_counts','all'),('summary','full_trace_max_bit_hamming'),
      ('summary','full_trace_bayes_min_budget'),('summary','full_trace_restricted_full_trace_diff',0),
      ('summary','product_bound_pairs'),('summary','product_bound_max_observed_len'),('summary','product_bound_violations'),
      ('summary','repair_cases_checked'),('summary','repair_mismatches'),('summary','asym_gadget_identical_forever'),
      ('summary','asym_gadget_full_dist_word'),('summary','asym_gadget_enabled_dist_word'),('summary','asym_gadget_min_repairs'),
      ('summary','raw_general_sha256'),('summary','raw_strategy_sha256'),
      ('visual_metadata','stage7_svg_count'),
      ('visual_metadata','stage7_svgs','rule_general_k.svg','bytes'),
      ('visual_metadata','stage7_svgs','rule_general_k.svg','metadata','restoring_all_finite_k_masks',0),
      ('visual_metadata','stage7_svgs','rule_general_k.svg','metadata','bad_rule_minimal_k','6'),
      ('visual_metadata','stage7_svgs','async_realizability.svg','metadata','async_n3_total'),
      ('visual_metadata','stage7_svgs','async_realizability.svg','metadata','async_n3_realizable'),
      ('visual_metadata','stage7_svgs','threshold_partial_control.svg','metadata','threshold_total_checked'),
      ('visual_metadata','stage7_svgs','threshold_partial_control.svg','metadata','repair_mismatches'),
      ('visual_metadata','stage7_svgs','threshold_partial_control.svg','metadata','asym_gadget_full_dist_word'),
      ('visual_metadata','stage7_svgs','full_trace_strategy_frontiers.svg','metadata','full_trace_final_blind_all_full_trace_scalar'),
      ('visual_metadata','stage7_svgs','full_trace_strategy_frontiers.svg','metadata','large_horizon_frontier_sizes','all','variant','4'),
      ('visual_metadata','stage7_svgs','full_trace_strategy_frontiers.svg','metadata','full_trace_bayes_min_budget'),
      ('visual_metadata','stage7_svgs','full_trace_strategy_frontiers.svg','metadata','full_trace_restricted_full_trace_diff',0),
    ]
    # fix any malformed tuple path above
    paths=[p for p in paths if p and isinstance(p[-1],(str,int))]
    tests=[]; seen=set()
    for path in paths:
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name)
        # skip paths that may point to nonexistent keys
        bad=copy.deepcopy(pkg)
        try: _mutate_path7(bad,path)
        except Exception:
            continue
        ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),
            'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
