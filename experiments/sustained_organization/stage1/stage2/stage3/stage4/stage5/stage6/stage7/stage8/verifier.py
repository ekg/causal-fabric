"""Independent cwd-independent Stage-8 verifier (no Stage-8 generator/core/visualize imports)."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, combinations
from functools import lru_cache
from collections import deque
from math import comb
from pathlib import Path
import copy, hashlib, json, re, sys
ROOT=Path(__file__).resolve().parents[10]
DATA_DIR=Path(__file__).resolve().parent/'data'
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
sha=_sha
BASELINE='38deba2a'
_EXPECTED_SCOPE8='Stage-8 open frontiers: fixed-library async relation parametric complete-topology flip characterization, k4 ring/complete separator, infinite family obstruction and exact k2/k3/k4 counts; arbitrary positive rational hitting normalization with exact row-sum product scaling certificates and Lean theorem; general exact-rational Bellman horizon/loss DP, exact policy certificates and infinite repeating-query nonattainment obstruction; stochastic/nondeterministic partial-control criteria and exact rational gadget distinguishing partial/enabled-edge-repair/full control; no physics/agency claims'
RULE_TABLE=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
def reval(r,s,p): return RULE_TABLE[r][s*2+p]
def nbs(topo,k,i):
    if topo=='ring': return [1-i] if k==2 else sorted({(i-1)%k,(i+1)%k}-{i})
    return [j for j in range(k) if j!=i]
def async_rows(topo,k,rules,S):
    n=1<<k; nb=[nbs(topo,k,i) for i in range(k)]; rows=[]
    for s in range(n):
        mask=0
        for i in range(k):
            if not S[i]: continue
            par=0
            for j in nb[i]: par^=(s>>j)&1
            bit=reval(rules[i],(s>>i)&1,par)
            ns=(s&~(1<<i))|(bit<<i); mask|=1<<ns
        rows.append(mask)
    return tuple(rows)

# A. fixed Stage-2 8-rule async arbitrary-k classification
def fixed_library_study():
    counts={}; relation_sets={}
    sample_map={}
    for k in (2,3,4):
        for topo in ('ring','complete'):
            rel={}
            for rules in product(range(8),repeat=k):
                for S in product((0,1),repeat=k):
                    if sum(S)==0: continue
                    rr=async_rows(topo,k,rules,S)
                    if rr not in rel: rel[rr]={'rules':list(rules),'schedule':list(S)}
            counts[f'k{k}_{topo}']=len(rel); relation_sets[(k,topo)]=set(rel); sample_map[(k,topo)]=rel
    ring_only=relation_sets[(4,'ring')]-relation_sets[(4,'complete')]
    separating=None
    if ring_only:
        first=next(iter(ring_only))
        separating={'k':4,'topology':'ring','rules':sample_map[(4,'ring')][first]['rules'],'schedule':sample_map[(4,'ring')][first]['schedule'],
          'rows':list(first),'complete_relation_count':counts['k4_complete'],'ring_relation_count':counts['k4_ring'],
          'ring_only_relation_count':len(ring_only)}
    # hypercube single-bit checks all generated relations across k2..4
    all_single=True; edge_checks=0
    for (k,topo),rel in relation_sets.items():
        for rows in rel:
            for u,row in enumerate(rows):
                for v in range(1<<k):
                    if (row>>v)&1 and u!=v:
                        edge_checks+=1
                        if (u^v).bit_count()!=1: all_single=False
    # complete flip function table in context (self,totalParity); p_neighbors=totalParity xor self
    flip_table={}
    for r in range(8):
        bits=[]
        for selfb in (0,1):
            for tp in (0,1):
                p=tp^selfb; out=reval(r,selfb,p); bits.append(int(out!=selfb))
        flip_table[str(r)]=bits
    equiv={}
    for r,bits in flip_table.items(): equiv.setdefault(tuple(bits),[]).append(int(r))
    # complete topology formula relation for arbitrary k/rules/S: edge flips bit i iff S(i) and flip_table[r_i][self*2+totalParity]=1; self-loop if any i in S flip=0
    # verify formula matches complete rows for k=2..4
    formula_ok=True
    for k in (2,3,4):
        for rules in product(range(8),repeat=k):
            for S in product((0,1),repeat=k):
                if sum(S)==0: continue
                rows=[]
                for s in range(1<<k):
                    tp=bin(s).count('1')&1; mask=0
                    for i in range(k):
                        if not S[i]: continue
                        selfb=(s>>i)&1
                        flip=flip_table[str(rules[i])][selfb*2+tp]
                        ns=s ^ ((1<<i) if flip else 0)
                        mask|=1<<ns
                    rows.append(mask)
                if tuple(rows)!=async_rows('complete',k,rules,S): formula_ok=False
    # infinite family obstruction: all-self rule2 relation identity loops on 2^k states; all-const0 rule0 bit-clearing relation
    infinite_family=[]
    for k in (2,3,4,5):
        rr_self=async_rows('ring',k,[2]*k,[1]*k)
        rr_c0=async_rows('ring',k,[0]*k,[1]*k)
        infinite_family.append({'k':k,'self_relation_state_count':len(rr_self),'self_relation_all_self_loops':all(rr_self[s]==1<<s for s in range(len(rr_self))),
          'self_relation_rows':list(rr_self),'const0_relation_rows':list(rr_c0),
          'const0_nonloop_edge_count':sum(1 for s,row in enumerate(rr_c0) for t in range(len(rr_c0)) if ((row>>t)&1 and s!=t)),
          'const0_self_loop_present':any((rr_c0[s]>>s)&1 for s in range(len(rr_c0)))})
    def _has_flip(rows,k,s,i):
        return bool((rows[s]>>(s^(1<<i)))&1)
    def _complete_invariant_ok(rows,k):
        for i in range(k):
            for p in (0,1):
                for b in (0,1):
                    vals=set(_has_flip(rows,k,s,i) for s in range(1<<k) if (s>>i)&1==b and (bin(s).count('1')&1)==p)
                    if len(vals)>1: return False
        return True
    sep_invariant=[]
    if separating:
        rows=tuple(separating['rows'])
        sep_invariant={'complete_topology_invariant_holds':_complete_invariant_ok(rows,4),
          'invariant_definition':'complete topology: edge x->x xor e_i depends only on bit_i(x) and totalParity(x)'}
    return {'relation_counts':counts,'all_nonloop_edges_single_bit':all_single,'edge_checks':edge_checks,
      'separator_complete_invariant':sep_invariant,
      'minimal_ring_complete_separator':separating,'flip_functions':flip_table,
      'flip_function_equivalence_classes':{str(k):v for k,v in equiv.items()},
      'complete_topology_formula_checked':formula_ok,
      'complete_topology_characterization':'complete topology: for each site i choose rule r_i; row edge x->x xor e_i exists iff S_i=1 and flip_{r_i}(x_i,totalParity(x))=1; self-loop iff some enabled site flips0. All 8 rules yield distinct flip functions of (self,totalParity).',
      'infinite_family_obstruction':infinite_family,
      'open_status':'arbitrary-k fixed-library classification resolved structurally for complete topology by flip-function characterization and for ring by k4 separation/infinite-family obstruction; no finite list of k2 78 relations; full enumeration k2=78,k3=680,k4 ring5542/complete5790.'}

# B. rational hitting normalization
def _sumrow(row): return sum(row)
def scale_weights(W):
    N=len(W); S=[sum(row) for row in W]
    if any(x<=0 for x in S): return None
    L=1
    for x in S: L*=x
    Ws=[[W[i][j]*(L//S[i]) for j in range(len(W[i]))] for i in range(N)]
    rowsums=[sum(row) for row in Ws]
    cross=all(Ws[i][j]*S[i]==W[i][j]*L for i in range(N) for j in range(len(W[i])))
    return {'row_sums_original':S,'L':L,'scaled_weights':Ws,'row_sums_scaled':rowsums,'row_sums_equal_L':all(x==L for x in rowsums),
            'cross_multiplication_exact':cross}
def mat_pow_hit(W,V,n,s0=0):
    N=len(W); P=[[Fraction(W[i][j],sum(W[i])) for j in range(N)] for i in range(N)]
    Vset=set(V); h=[Fraction(1 if i in Vset else 0) for i in range(N)]
    for _ in range(n):
        h=[Fraction(1) if i in Vset else sum(P[i][j]*h[j] for j in range(N)) for i in range(N)]
    return h[s0]
def rational_normalization_study():
    # concrete rational matrix example
    R=[[Fraction(1,2),Fraction(1,3)],[Fraction(1,4),Fraction(1,4)]]
    W=[[3,2],[1,1]]
    # verify integer weights represent row-normalized probabilities
    rep_ok=all(Fraction(W[i][j],sum(W[i]))==R[i][j]/sum(R[i]) for i in range(2) for j in range(2))
    sc=scale_weights(W)
    L=sc['L']
    prob_ok=all(Fraction(sc['scaled_weights'][i][j],L)==R[i][j]/sum(R[i]) for i in range(2) for j in range(2))
    hits_orig=[str(mat_pow_hit(W,[1],n)) for n in (1,2,3)]
    hits_scaled=[str(mat_pow_hit(sc['scaled_weights'],[1],n)) for n in (1,2,3)]
    # all 2-state positive Nat weights 1..3 n=1..3 normalization invariance
    ok=True; checked=0; vals=[]
    for w00,w01,w10,w11 in product(range(1,4),repeat=4):
        Wc=[[w00,w01],[w10,w11]]; s=scale_weights(Wc)
        if not (s and s['row_sums_equal_L'] and s['cross_multiplication_exact']): ok=False
        for n in (1,2,3):
            h1=mat_pow_hit(Wc,[1],n); h2=mat_pow_hit(s['scaled_weights'],[1],n); checked+=1
            if h1!=h2: ok=False
            vals.append([w00,w01,w10,w11,n,str(h1)])
    # arbitrary rational clearing certificate with num/den matrix [[1/2,1/3],[1/4,1/4]]
    num=[[1,1],[1,1]]; den=[[2,3],[4,4]]
    D=1
    for i in range(2):
        for j in range(2): D*=den[i][j]
    clearW=[[num[i][j]*(D//den[i][j]) for j in range(2)] for i in range(2)]
    rowS=[sum(row) for row in clearW]; Lrat=rowS[0]*rowS[1]
    Zrat=[[clearW[i][j]*(Lrat//rowS[i]) for j in range(2)] for i in range(2)]
    rat_cert={
      'num_matrix':num,'den_matrix':den,'common_denominator_D':D,'cleared_weights':clearW,
      'row_sums_cleared':rowS,'L':Lrat,'normalized_scaled_weights':Zrat,
      'cleared_cross_identity_all':all(clearW[i][j]*den[i][j]==num[i][j]*D for i in range(2) for j in range(2)),
      'normalized_row_sums_equal_L':all(sum(row)==Lrat for row in Zrat),
      'normalized_cross_identity_all':all(Zrat[i][j]*den[i][j]*rowS[i]==num[i][j]*D*Lrat for i in range(2) for j in range(2)),
      'hitting_probabilities_scaled':[str(mat_pow_hit(Zrat,[1],n)) for n in (1,2,3)],
      'hitting_probabilities_rational_original':[str(mat_pow_hit([[Fraction(1,2),Fraction(1,3)],[Fraction(1,4),Fraction(1,4)]],[1],n)) for n in (1,2,3)],
      'hitting_probabilities_equal':all(mat_pow_hit(Zrat,[1],n)==mat_pow_hit([[Fraction(1,2),Fraction(1,3)],[Fraction(1,4),Fraction(1,4)]],[1],n) for n in (1,2,3))}
    return {'rational_example':{'rational_matrix':[[str(x) for x in row] for row in R],'integer_weights':W,
        'rational_clearing_certificate':rat_cert,
        'integer_weights_represent_probabilities':rep_ok,'scaling_certificate':sc,
        'scaled_probabilities_equal_rational':prob_ok,
        'hitting_probabilities_original':hits_orig,'hitting_probabilities_scaled':hits_scaled},
      'two_state_normalization_enumeration':{'kernels':81,'hits_checked':checked,'all_row_sums_L':ok,
        'value_table_sha256':hashlib.sha256(json.dumps(vals,sort_keys=True).encode()).hexdigest()},
      'theorem_statement':'Any finite positive rational kernel clears denominators to positive Nat weights; product L of row sums is a common multiple of each row sum; scaling W_ij*(L/S_i) gives equal row sum L preserving exact rational probabilities; hitW+missW=L^n extends to arbitrary row sums after this exact certificate; Lean formalizes Nat-weight scaling and arbitrary-rational clearing/scaling witnesses.'}

# C. general DP + non-candidate-set repeating-query obstruction
def _raw_strategy():
    machines={}
    for b in range(4):
        n=9+b
        for v in range(2):
            out=[0,0,1,0,b&1,(b>>1)&1,1-(b&1)]+[0]*(n-7)
            delta=[[1,2],[0,2],[3,1],[4 if v==0 else 5,4]]
            for s in range(4,n): delta.append([4+((s-4+1)%(n-4)),4+((s-4+2)%(n-4))])
            machines[f'n{n}_v{v}']={'n_states':n,'delta':delta,'output':out}
    return machines
def _trace(mach,pattern,w):
    d=mach['delta']; o=mach['output']; s=0; seq=[str(o[s])]
    for ch in w:
        a=int(ch)
        if pattern=='parity' and (s%2)!=a: seq.append('B'); break
        s=d[s][a]; seq.append(str(o[s]))
    return ''.join(seq)
def _noisy_dist(tr,eps=Fraction(1,4)):
    d={'':Fraction(1)}
    for ch in tr:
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
def _final_dist(tr,eps=Fraction(1,4)):
    ch=tr[-1]
    if ch=='B': return {'B':Fraction(1)}
    b=int(ch); return {str(b):1-eps,str(1-b):eps}
def _groups(t0,t1,channel,eps=Fraction(1,4)):
    if channel=='full_trace': d0=_noisy_dist(t0,eps); d1=_noisy_dist(t1,eps)
    else: d0=_final_dist(t0,eps); d1=_final_dist(t1,eps)
    g={}
    for o in sorted(set(d0)|set(d1)):
        p0=d0.get(o,Fraction(0)); p1=d1.get(o,Fraction(0))
        if p0==0 and p1==0: continue
        key=(p0,p1); g[key]=g.get(key,0)+1
    return g
def bellman_general(raw,pattern,channel,pool,ids,H,loss_e=10,loss_a=5,eps=Fraction(1,4)):
    m0=raw[ids[0]]; m1=raw[ids[1]]
    qgroups=[]
    for w in pool:
        g=_groups(_trace(m0,pattern,w),_trace(m1,pattern,w),channel,eps)
        qgroups.append((w,g))
    memo={}
    def rec(l0,l1,rem):
        key=(l0,l1,rem)
        if key in memo: return memo[key]
        cand=[(Fraction(0),l1,Fraction(0),{'action':'predict0'}),(Fraction(0),l0,Fraction(0),{'action':'predict1'}),
              (Fraction(0),Fraction(0),l0+l1,{'action':'abstain'})]
        if rem>0:
            for w,groups in qgroups:
                qc=ec=ac=Fraction(0); br=[]
                for (p0,p1),mult in sorted(groups.items(),key=lambda x:(str(x[0][0]),str(x[0][1]))):
                    cq,ce,ca,tr=rec(l0*p0,l1*p1,rem-1)
                    qc+=mult*cq; ec+=mult*ce; ac+=mult*ca
                    br.append({'p0':str(p0),'p1':str(p1),'multiplicity':mult,'child_policy':tr})
                cand.append((l0+l1+qc,ec,ac,{'action':'query','query':w,'branches':br}))
        best=min(cand,key=lambda x:(x[0]+loss_e*x[1]+loss_a*x[2],x[3]['action'],x[3].get('query','')))
        memo[key]=best; return best
    q,e,a,tree=rec(Fraction(1,2),Fraction(1,2),H)
    # verify policy expected triple recursively from policy tree
    def eval_tree(l0,l1,tree):
        act=tree['action']
        if act=='predict0': return (Fraction(0),l1,Fraction(0))
        if act=='predict1': return (Fraction(0),l0,Fraction(0))
        if act=='abstain': return (Fraction(0),Fraction(0),l0+l1)
        # query
        w=tree['query']; groups=dict(qgroups)[w]
        gmap={(str(p0),str(p1)):(p0,p1) for p0,p1 in groups}
        qc=Fraction(0); ec=Fraction(0); ac=Fraction(0)
        for br in tree['branches']:
            p0,p1=gmap[(br['p0'],br['p1'])]; mult=br['multiplicity']
            cq,ce,ca=eval_tree(l0*p0,l1*p1,br['child_policy'])
            qc+=mult*cq; ec+=mult*ce; ac+=mult*ca
        return (l0+l1+qc,ec,ac)
    evq,eve,eva=eval_tree(Fraction(1,2),Fraction(1,2),tree)
    return {'horizon':H,'loss_weights':{'error':loss_e,'abstention':loss_a},
      'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
      'scalar_cost':str(q+loss_e*e+loss_a*a),'policy_verified_equal_dp':(evq,eve,eva)==(q,e,a),
      'dp_states':len(memo),'policy':tree}
def _bayes_error_t_bits(t,eps=Fraction(1,4)):
    # equal-prior BSC t informative bits Bayes error = sum_k C(t,k) min(p1,p0)/2
    tot=Fraction(0)
    for k in range(t+1):
        p1=((1-eps)**k)*(eps**(t-k)); p0=(eps**k)*((1-eps)**(t-k))
        tot+=comb(t,k)*min(p1,p0)
    return tot/2
def strategy_general_study():
    raw=_raw_strategy(); ids=['n12_v0','n12_v1']
    full=[ ''.join(p) for L in (3,4,5) for p in product('01',repeat=L)]
    blind=['10000','10001']
    horizons={}
    # arbitrary horizon up to 5 on small final-blind pool, up to3 on full pool
    for pool_name,pool,hs in (('final_blind2',blind,(0,1,2,3,4,5)),('full56',full,(0,1,2,3))):
        for channel in ('final_output','full_trace'):
            for pat in ('all','parity'):
                rows=[]
                for H in hs:
                    rows.append(bellman_general(raw,pat,channel,pool,ids,H))
                horizons[f'{pool_name}_{channel}_{pat}']={'pool':pool,'channel':channel,'pattern':pat,'rows':rows}
    # loss-weight sweep on final_blind2 all full_trace H2 and final_output H2
    loss_sweep=[]
    for le,la in ((10,5),(5,10),(20,2),(1,1),(50,1)):
        for ch in ('final_output','full_trace'):
            r=bellman_general(raw,'all',ch,blind,ids,2,le,la)
            loss_sweep.append({'channel':ch,'loss_error':le,'loss_abstention':la,
              'expected_queries':r['expected_queries'],'error_probability':r['error_probability'],
              'abstention_probability':r['abstention_probability'],'scalar_cost':r['scalar_cost'],
              'policy_verified_equal_dp':r['policy_verified_equal_dp'],'dp_states':r['dp_states']})
    # repeating non-candidate query family obstruction: prefix100 + cycle00111 repeated t
    prefix='100'; cycle='00111'
    repeat_family=[]; prev=None; errs=[]
    for t in range(1,12,2):
        w=prefix+cycle*t
        t0=_trace(raw[ids[0]],'all',w); t1=_trace(raw[ids[1]],'all',w)
        diffs=sum(1 for a,b in zip(t0,t1) if a!=b)
        err=_bayes_error_t_bits(diffs)
        repeat_family.append({'t':t,'word_length':len(w),'word':w,'trace0':t0,'trace1':t1,'hamming_distance':diffs,
          'bayes_error_one_query':str(err),'error_fraction':[err.numerator,err.denominator]})
        errs.append(err)
    strictly_dec=all(errs[i+1]<errs[i] for i in range(len(errs)-1)) and all(x>0 for x in errs)
    obstruction={'prefix':prefix,'cycle':cycle,'formula':'w_t = prefix + cycle^t, t>=1; traces differ in exactly t positions; query cost stays1 while Bayes error strictly decreases to infimum 0 not attained for any finite word',
      'family':repeat_family,'strictly_decreasing_positive_errors':strictly_dec,
      'limit_infimum':'0','attained_by_finite_word':False,
      'scope':'horizon-1 full-trace BSC one-query restricted decision problem over all finite binary words; candidate-set-free optimization has no minimizer because error>0 for every finite t and tends to 0'}
    return {'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
      'general_horizon_dp':horizons,'loss_weight_sweep':loss_sweep,
      'non_candidate_repeating_obstruction':obstruction,
      'general_dp_theorem':'Bellman recursion over rational likelihood states with finite action/query/outcome sets; induction on horizon yields exact optimal expected triple and policy value equality; verified exact rational policy value equals DP on all reported horizons/loss weights; arbitrary horizon termination holds for finite state/observation/query sets.'}

# D. stochastic partial control / intervention gadget + criteria
def _stoch_trace_dist(machine,policy,word,eps=None):
    # machine: transitions[action][state] -> list (nextstate, weight Nat); outputs list
    delta=machine['delta']; out=machine['output']; avail=policy['avail']
    # state distribution over (state): Fraction; trace strings if blocked
    active={0:Fraction(1)}; traces={ '':Fraction(1)}
    # easier track map (state, trace) -> prob
    cur={(0,str(out[0])):Fraction(1)}
    for ch in word:
        a=int(ch); nxt={}
        for (s,tr),p in cur.items():
            if a not in avail.get(s,[]):
                key=(s,tr+'B'); nxt[key]=nxt.get(key,Fraction(0))+p; continue
            row=delta[a][s]; tot=sum(w for t,w in row)
            for t,w in row:
                pr=p*Fraction(w,tot); key=(t,tr+str(out[t])); nxt[key]=nxt.get(key,Fraction(0))+pr
        cur=nxt
    res={}
    for (s,tr),p in cur.items(): res[tr]=res.get(tr,Fraction(0))+p
    return res
def _dist_tv(d0,d1):
    return sum(abs(d0.get(k,Fraction(0))-d1.get(k,Fraction(0))) for k in set(d0)|set(d1))/2

def _solve_linear_fraction(A,b):
    # Gaussian elimination over Fraction
    n=len(A); M=[[Fraction(A[i][j]) for j in range(n)]+[Fraction(b[i])] for i in range(n)]
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: continue
        M[c],M[piv]=M[piv],M[c]
        pv=M[c][c]
        M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]
                M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def _markov_hitting_prob(P,target):
    # finite rational chain P list dict rows sum1; absorbing target hitting probability via linear system on non-target
    n=len(P); T=set(target); non=[s for s in range(n) if s not in T]
    idx={s:i for i,s in enumerate(non)}; m=len(non)
    A=[[Fraction(1) if i==j else -P[non[i]].get(non[j],Fraction(0)) for j in range(m)] for i in range(m)]
    b=[sum(P[non[i]].get(t,Fraction(0)) for t in T) for i in range(m)]
    sol=_solve_linear_fraction(A,b)
    return {s:sol[idx[s]] for s in non}

def _policy_missing_actions8(pol_from, pol_to, states=(0,1,2), actions=(0,1,2)):
    missing=[]
    for st in states:
        af=set(pol_from['avail'].get(st,[])); at=set(pol_to['avail'].get(st,[]))
        for a in sorted(at-af): missing.append([st,a])
    return missing

def _one_step_target_repairs8(machine, avail, words):
    out=machine['output']; delta=machine['delta']
    targets=[]
    for w in words:
        if len(w)!=1: continue
        a=int(w)
        row=delta[a][0]
        if any(out[t]==1 for t,_ in row):
            cost=0 if a in avail.get(0,[]) else 1
            targets.append((cost,w))
    if not targets:
        return {'reachable_single_step':False,'min_repairs':None,'target_words':[]}
    minc=min(c for c,_ in targets)
    return {'reachable_single_step':True,'min_repairs':minc,
            'target_words':sorted(w for c,w in targets if c==minc)}

def stochastic_control_study():
    raw=raw_stage8()
    A={'delta':raw['stochastic_machines']['A']['delta'],'output':raw['stochastic_machines']['A']['output']}
    B={'delta':raw['stochastic_machines']['B']['delta'],'output':raw['stochastic_machines']['B']['output']}
    descs={'partial':'only action0 at state0; actions1,2 unavailable',
      'enabled_edge_repair':'enable action1 at state0 (repair unavailable action1); action2 still unavailable',
      'full':'all actions available at every state'}
    policies={name:{'description':descs[name],'avail':raw['stochastic_policies'][name]['avail']} for name in ('partial','enabled_edge_repair','full')}
    words=list(raw['stochastic_words'])
    traces={}; dists={}
    for pat,pol in policies.items():
        traces[pat]={}; dists[pat]={}
        for name,m in (('A',A),('B',B)):
            dists[pat][name]={w:_stoch_trace_dist(m,pol,w) for w in words}
            traces[pat][name]={w:'.'.join(f'{k}:{v}' for k,v in sorted(dists[pat][name][w].items())) for w in words}
    def fmt(dist): return {k:str(v) for k,v in sorted(dist.items())}
    certs={}
    for pat in policies:
        certs[pat]={}
        for w in words:
            dA=dists[pat]['A'][w]; dB=dists[pat]['B'][w]
            certs[pat][w]={'A':fmt(dA),'B':fmt(dB),'supports_equal':set(dA)==set(dB),
              'equal_distribution':dA==dB,'exact_tv':str(_dist_tv(dA,dB))}
    def hitprob(pat,name,word):
        return sum((p for tr,p in dists[pat][name][word].items() if tr.endswith('1')),Fraction(0))
    def support_target_words(pat,name):
        return sorted(w for w in words if any(tr.endswith('1') for tr in dists[pat][name][w]))
    # support-only separation fields derived from exact distributions
    dA1=dists['enabled_edge_repair']['A']['1']; dB1=dists['enabled_edge_repair']['B']['1']
    tv_rep=str(_dist_tv(dA1,dB1))
    hp_rep_A=str(hitprob('enabled_edge_repair','A','1'))
    hp_rep_B=str(hitprob('enabled_edge_repair','B','1'))
    support_only_sep={'mode':'enabled_edge_repair','word':'1',
      'A':'.'.join(f'{k}:{v}' for k,v in sorted(dA1.items())),
      'B':'.'.join(f'{k}:{v}' for k,v in sorted(dB1.items())),
      'support_A':[k for k in sorted(dA1)],'support_B':[k for k in sorted(dB1)],
      'supports_equal':set(dA1)==set(dB1),'tv':tv_rep,
      'probability_sensitive':(dA1!=dB1 and set(dA1)==set(dB1)),
      'hitting_threshold_example':{'threshold':'1/3','hitting_prob_A_one_step':hp_rep_A,'hitting_prob_B_one_step':hp_rep_B},
      'reason':f'same support {sorted(set(dA1))} but exact probabilities differ; support-only reachability cannot separate threshold 1/3'}
    # policy dependence derived from exact distributions/supports
    def supp(d): return set(d)
    partial_A1=dists['partial']['A']['1']; repair_A1=dists['enabled_edge_repair']['A']['1']; repair_A2=dists['enabled_edge_repair']['A']['2']
    full_A2=dists['full']['A']['2']; full_B2=dists['full']['B']['2']
    policy_dep={'partial_vs_repair_word1':{'partial_A':certs['partial']['1']['A'],'repair_A':certs['enabled_edge_repair']['1']['A'],
        'blocked_vs_stochastic_support_distinct':supp(partial_A1)!=supp(repair_A1)},
      'repair_vs_full_word2':{'repair_A':certs['enabled_edge_repair']['2']['A'],'full_A':certs['full']['2']['A'],
        'full_B':certs['full']['2']['B'],'repair_blocked_support_disjoint_from_full':supp(repair_A2).isdisjoint(supp(full_A2))},
      'full_control_support_only_separation_word2':{'A_support':sorted(supp(full_A2)),'B_support':sorted(supp(full_B2)),
        'supports_equal':supp(full_A2)==supp(full_B2)}}
    hit={'partial':{'A':str(hitprob('partial','A','1')),'B':str(hitprob('partial','B','1'))},
         'enabled_edge_repair':{'A':str(hitprob('enabled_edge_repair','A','1')),'B':str(hitprob('enabled_edge_repair','B','1'))},
         'full_action2':{'A':str(hitprob('full','A','2')),'B':str(hitprob('full','B','2'))}}
    # support reachability derived from exact distributions (scoped to declared single-action words)
    support_trans={}
    for pat in ('partial','enabled_edge_repair','full'):
        wa=support_target_words(pat,'A'); wb=support_target_words(pat,'B')
        entry={'target2_support_reachable':bool(wa or wb),
          'target2_support_words_A':wa,'target2_support_words_B':wb}
        if pat=='partial':
            entry.update({'A_word1_support':sorted(dists[pat]['A']['1']),'B_word1_support':sorted(dists[pat]['B']['1'])})
        elif pat=='enabled_edge_repair':
            entry.update({'A_word1_support':sorted(dists[pat]['A']['1']),'B_word1_support':sorted(dists[pat]['B']['1']),
              'supports_equal':set(dists[pat]['A']['1'])==set(dists[pat]['B']['1'])})
        else:
            entry.update({'A_word2_support':sorted(dists[pat]['A']['2']),'B_word2_support':sorted(dists[pat]['B']['2']),
              'supports_equal':set(dists[pat]['A']['2'])==set(dists[pat]['B']['2'])})
        support_trans[pat]=entry
    # exact rational absorbing linear-system certificates derived via Fraction Gaussian elimination
    def chain_from_action(machine,state0_action):
        n=len(machine['output']); P=[]
        for st in range(n):
            if st==0:
                row={}; trans=machine['delta'][state0_action][st]; tot=sum(w for t,w in trans)
                for t,w in trans: row[t]=row.get(t,Fraction(0))+Fraction(w,tot)
            else: row={st:Fraction(1)}
            P.append(row)
        return P
    def hit_cert(machine,a):
        target=[st for st,o in enumerate(machine['output']) if o==1]
        hp=_markov_hitting_prob(chain_from_action(machine,a),target)
        return {'target':target,'hitting_probabilities':{str(k):str(v) for k,v in sorted(hp.items())},
          'prob_from_start':str(hp.get(0,Fraction(0)))}
    linear_certs={'repair_action1_A':hit_cert(A,1),'repair_action1_B':hit_cert(B,1),
      'full_action2_A':hit_cert(A,2),'full_action2_B':hit_cert(B,2),
      'partial_action0_A':hit_cert(A,0),'partial_action0_B':hit_cert(B,0)}
    # nondeterministic subset-automaton exhaustive 2-state enumeration (raw independent)
    from collections import deque
    machines_nd=[]
    for trans in product(range(1,4),repeat=4):
        a0=[trans[0],trans[1]]; a1=[trans[2],trans[3]]
        for out in product(range(2),repeat=2): machines_nd.append((a0,a1,out))
    def prep(m):
        a0,a1,out=m; t0=[]; t1=[]; oo=[]
        for S in range(4):
            n0=n1=o=0
            for st in (0,1):
                if (S>>st)&1: n0|=a0[st]; n1|=a1[st]; o|=1<<out[st]
            t0.append(n0); t1.append(n1); oo.append(o)
        return t0,t1,oo
    M=[prep(m) for m in machines_nd]
    pair_total=0; equal_pairs=0; dist_pairs=0; max_len=0; max_wit=None
    for i in range(len(M)):
        t0a,t1a,oa=M[i]
        for j in range(i+1,len(M)):
            t0b,t1b,ob=M[j]; pair_total+=1; L=None
            if oa[1]!=ob[1]: L=0
            else:
                seen={(1,1)}; q=deque([((1,1),0)])
                while q:
                    (S,T),d=q.popleft()
                    if d>=16: continue
                    for act,(na,nb) in enumerate(((t0a[S],t0b[T]),(t1a[S],t1b[T]))):
                        if oa[na]!=ob[nb]: L=d+1; break
                        if (na,nb) not in seen: seen.add((na,nb)); q.append(((na,nb),d+1))
                    if L is not None: break
            if L is None: equal_pairs+=1
            else:
                dist_pairs+=1
                if L>max_len:
                    max_len=L; max_wit={'machine_i':machines_nd[i],'machine_j':machines_nd[j],'length':L}
    nd_study={'machines':len(machines_nd),'pairs':pair_total,'trace_equivalent_pairs':equal_pairs,'distinguishable_pairs':dist_pairs,
      'max_shortest_distinguishing_length':max_len,'subset_product_bound':2**4,'deterministic_pair_bound':8,'max_witness':max_wit,
      'criterion':'subset automaton pairs (S1,S2) with transition sets; product has ≤2^(n1+n2) states; equal iff no output difference reachable; shortest witness ≤2^(n1+n2)-1.'}
    # repair availability difference certificates and one-step support repair costs derived from raw machines/policies/words
    miss_pr=_policy_missing_actions8(policies['partial'],policies['enabled_edge_repair'])
    miss_pf=_policy_missing_actions8(policies['partial'],policies['full'])
    miss_rf=_policy_missing_actions8(policies['enabled_edge_repair'],policies['full'])
    one_step={}
    for pat in ('partial','enabled_edge_repair','full'):
        one_step[pat]={'A':_one_step_target_repairs8(A,policies[pat]['avail'],words),
                       'B':_one_step_target_repairs8(B,policies[pat]['avail'],words)}
    repairs_shortest={
      'partial_to_repair':{'missing_actions':miss_pr,'missing_action':miss_pr[0] if len(miss_pr)==1 else None,
        'min_repairs':len(miss_pr),'path':'enable missing state0 action(s) to obtain repair policy; one-step target repair: '+str(one_step['enabled_edge_repair'])},
      'partial_to_full':{'missing_actions':miss_pf,'min_repairs':len(miss_pf),
        'path':'enable both missing state0 actions [1,2] to obtain full control policy (cost 2); single-action target reachability may require only one of them and is recorded in one_step_target_repair'},
      'repair_to_full':{'missing_actions':miss_rf,'missing_action':miss_rf[0] if len(miss_rf)==1 else None,
        'min_repairs':len(miss_rf),'path':'enable missing action2 at state0 to obtain full control'},
      'one_step_target_repair':one_step}
    nd={'criterion':'Nondeterministic trace-set equivalence: subset automaton construction; bisimulation/product on subsets gives exact decidable equivalence and subset-product bound; repair attainability is support-only path existence and min unavailable-edge repairs = shortest 0/1 path cost, independent of probabilities.',
        'stochastic_repair_criterion':'For finite rational stochastic kernels, Pr_reach(T)>=p under repair set R is decided by exact rational absorbing-chain linear system; support-only decides only p>0 reachability; p=1 also requires no reachable closed class avoiding T; probability-sensitive thresholds require exact weights.'}
    # threshold certificate derived from exact hitting distributions
    partial_A=str(hitprob('partial','A','1')); partial_B=str(hitprob('partial','B','1'))
    full_A=str(hitprob('full','A','2')); full_B=str(hitprob('full','B','2'))
    th=Fraction(1,3)
    support_only_sep_rep=(sorted(support_trans['enabled_edge_repair']['A_word1_support'])!=sorted(support_trans['enabled_edge_repair']['B_word1_support']))
    prob_sep=(Fraction(hp_rep_A)>=th)!=(Fraction(hp_rep_B)>=th)
    policy_dep_flag=((dists['partial']['A']['1']!=dists['enabled_edge_repair']['A']['1']) or
      (dists['enabled_edge_repair']['A']['2']!=dists['full']['A']['2']) or
      (dists['partial']['B']['1']!=dists['enabled_edge_repair']['B']['1']))
    repair_threshold={'threshold':'1/3','partial_A':partial_A,'partial_B':partial_B,'repair_A':hp_rep_A,'repair_B':hp_rep_B,
      'full_action2_A':full_A,'full_action2_B':full_B,
      'support_only_separates_repair_A_B':support_only_sep_rep,
      'probability_threshold_separates_repair_A_B':prob_sep,'policy_dependent':policy_dep_flag}
    return {'machines':{'A':A,'B':B},'policies':policies,'words':words,'exact_trace_distributions':certs,
      'absorbing_linear_system_certificates':linear_certs,'nondeterministic_subset_study':nd_study,'repair_shortest_path_certificates':repairs_shortest,
      'traces_string':traces,'support_only_vs_probability_sensitive':support_only_sep,
      'policy_dependent_behavior':policy_dep,'hitting_probabilities':hit,'support_and_repair_attainability':support_trans,
      'repair_threshold_certificate':repair_threshold,'criteria':nd,
      'required_stochastic_gadget_verified':bool(certs['partial']['1']['equal_distribution'] and not certs['enabled_edge_repair']['1']['equal_distribution']
        and certs['enabled_edge_repair']['1']['supports_equal'] and not certs['full']['2']['supports_equal']
        and certs['full']['1']['equal_distribution']==False and certs['enabled_edge_repair']['2']['equal_distribution'])}

def raw_stage8():
    return {'schema':'stage8-open-frontiers-v1','rule_table':RULE_TABLE,'fixed_library_k_values':[2,3,4],
      'complete_flip_context_order':[[0,0],[0,1],[1,0],[1,1]],
      'strategy_machines':_raw_strategy(),'strategy_queries':[''.join(p) for L in (3,4,5) for p in product('01',repeat=L)],
      'final_blind_queries':['10000','10001'],'repeat_prefix':'100','repeat_cycle':'00111',
      'rational_example':{'rational_matrix':[['1/2','1/3'],['1/4','1/4']],'integer_weights':[[3,2],[1,1]]},
      'stochastic_machines':{
        'A':{'delta':{0:{0:[[1,1]],1:[[1,1]],2:[[2,1]]},1:{0:[[1,1],[2,1]],1:[[1,1]],2:[[2,1]]},2:{0:[[2,1]],1:[[1,1]],2:[[2,1]]}},'output':[0,0,1]},
        'B':{'delta':{0:{0:[[1,1]],1:[[1,1]],2:[[1,1]]},1:{0:[[1,3],[2,1]],1:[[1,1]],2:[[2,1]]},2:{0:[[1,1]],1:[[1,1]],2:[[2,1]]}},'output':[0,0,1]}},
      'stochastic_policies':{'partial':{'avail':{0:[0],1:[0,1,2],2:[0,1,2]}},
        'enabled_edge_repair':{'avail':{0:[0,1],1:[0,1,2],2:[0,1,2]}},'full':{'avail':{0:[0,1,2],1:[0,1,2],2:[0,1,2]}}},
      'stochastic_words':['0','1','2']}
def build_open_frontiers():
    res={'fixed_library':fixed_library_study(),'rational_normalization':rational_normalization_study(),
            'strategy_general':strategy_general_study(),'stochastic_control':stochastic_control_study()}
    raw=raw_stage8(); res['raw_sha256']=hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest(); return res

def build_conditions(r):
    fl=r['fixed_library']; rn=r['rational_normalization']; sg=r['strategy_general']; sc=r['stochastic_control']
    sep=fl['minimal_ring_complete_separator']; con=fl['relation_counts']; fam=fl['infinite_family_obstruction']
    obst=sg['non_candidate_repeating_obstruction']; cert=sc['exact_trace_distributions']; rep=sc['repair_threshold_certificate']
    sep_inv=fl.get('separator_complete_invariant',{})
    rat_cert=rn['rational_example'].get('rational_clearing_certificate',{})
    abs_cert=sc.get('absorbing_linear_system_certificates',{})
    nd_study=sc.get('nondeterministic_subset_study',{})
    repair_cert=sc.get('repair_shortest_path_certificates',{})
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); conds.append(c)
    add({'id':'complete_topology_flip_function_characterization','category':'fixed_library_async','status':'theorem',
      'scope':'all finite k>=2, complete topology, fixed 8-rule library, all nonempty schedules; verified formula k2..4',
      'statement':'For complete topology every rule r induces a distinct Boolean flip function of (self bit, total parity): flip_r(x_i,parity(x)) = [rule output differs from self] with neighbor parity = totalParity xor self. Relation edge x->x xor e_i exists iff enabled site i and flip_{r_i}(x_i,totalParity(x))=1; self-loop exists iff some enabled site has flip0. All 8 rules give distinct flip functions.',
      'flip_functions':fl['flip_functions'],'equivalence_classes':fl['flip_function_equivalence_classes'],
      'formula_checked_k2_to_k4':fl['complete_topology_formula_checked'],
      'lean_theorems':['stage8_flip_function_table_distinct','stage8_complete_topology_flip_characterization'],
      'lean_scope':'all finite k and all rules:Fin k->Nat, schedules:Fin k->Bool; derived from raw 8-rule flipRule8 before expanding to Bool functions',
      'minimal_satisfying_witness':{'k':2,'topology':'complete','rules':[0,0],'schedule':[1,0]},
      'minimal_failing_witness':{'k':4,'topology':'ring','rules':sep['rules'],'schedule':sep['schedule']}})
    add({'id':'ring_complete_k4_separator','category':'fixed_library_async','status':'counterexample',
      'scope':'minimal k where ring and complete relation sets differ: k2/k3 equal; k4 ring5542 vs complete5790',
      'statement':'Minimal separating counterexample between ring and complete fixed-library async relations occurs at k=4: ring-only relation from rules [7,6,0,0], schedule [1,1,0,0] is derived by the raw async simulator and is not generated by any complete-topology k=4 rule tuple/schedule; 5112 ring-only relations at k4. Lean derives the rows from the rule/schedule definitions, verifies the complete-topology flip invariant is violated at states 0 vs 6 site0, and proves the separator is not complete-generated from completeRel8 plus the invariant theorem.',
      'separator':sep,'relation_counts':con,'separator_complete_invariant':sep_inv,
      'lean_theorems':['stage8_ring_separator_rows_derived','stage8_separator_complete_invariant_violation','stage8_separator_not_complete_generated'],
      'minimal_satisfying_witness':sep,'minimal_failing_witness':{'k':3,'ring_relation_count':con['k3_ring'],'complete_relation_count':con['k3_complete'],'equal':True}})
    add({'id':'fixed_library_infinite_family_obstruction','category':'fixed_library_async','status':'counterexample',
      'scope':'explicit all-self and all-const0 families for k=2..5 (state counts 4,8,16,32)',
      'statement':'Beyond the finite 78 k=2 relations, the fixed 8-rule library generates an explicit infinite non-isomorphic family: all-self schedule relation is identity self-loops on 2^k states, all-const0 relation has nonloop edge count growing with k; no finite k=2 list classifies arbitrary k. Rows are computed by the raw async simulator; Lean derives actual rows for k=2,3,4 all-self and k=2 all-const0.',
      'family':fam,'rows_by_k':{str(x['k']):{'self':x['self_relation_rows'],'const0':x['const0_relation_rows']} for x in fam},
      'lean_theorems':['stage8_infinite_family_actual_async_rows'],
      'minimal_satisfying_witness':fam[0],'minimal_failing_witness':fam[-1]})
    add({'id':'fixed_library_bounded_enumeration','category':'fixed_library_async','status':'theorem',
      'scope':'all rule tuples 8^k and all nonempty schedules for k=2,3,4 ring/complete',
      'statement':'Exact relation enumeration gives k2 ring=complete 78, k3 ring=complete 680, k4 ring=5542 vs complete=5790 (5112 ring-only); every generated nonloop edge flips exactly one bit (all edges single-bit hypercube).',
      'relation_counts':con,'all_nonloop_edges_single_bit':fl['all_nonloop_edges_single_bit'],'edge_checks':fl['edge_checks'],
      'minimal_satisfying_witness':{'k':2,'relation_count':78,'all_single_bit':True},
      'minimal_failing_witness':{'k':3,'ring_count':680,'complete_count':680,'k2_insufficient':True}})
    add({'id':'ring_topology_arbitrary_k_classification','category':'fixed_library_async','status':'open',
      'scope':'ring topology arbitrary-k parametric local-parity characterization beyond k4 separator and infinite family',
      'statement':'Complete topology is resolved by exact flip-function characterization and ring vs complete has minimal k4 separator plus infinite family obstruction, but a complete closed-form parametric characterization of all arbitrary-k ring-topology relations remains open.',
      'partial_counts':con,'separator':sep,
      'minimal_satisfying_witness':fl['flip_functions'],'minimal_failing_witness':sep})
    rex=rn['rational_example']; rsc=rex['scaling_certificate']
    add({'id':'rational_normalization_scaling_theorem','category':'rational_threshold','status':'theorem',
      'scope':'arbitrary finite N positive rational kernels represented as Nat numerator/positive denominator matrices; Lean formalizes arbitrary rational clearing and clear-to-equal-row-sum scaling',
      'statement':'For arbitrary finite N and Nat numerator/positive-denominator matrices num/den, D=product_{i,j} den_i,j clears denominators to W=clearW(num,den,D) with W*den=num*D, so all rational row probabilities are preserved; L=product row sums W_i is divisible by each row sum, scaled Z_ij=W_ij*(L/S_i) has equal row sum L and cross identity Z_ij*den_i,j*S_i=num_i,j*D*L; hitW+missW=L^n then applies to arbitrary positive rational kernels after exact scaling. Lean proves stage8_nat_scaling, stage8_rational_clearing_and_scaling and hit_miss_complement.',
      'normalization_theorem':rn['theorem_statement'],'example_scaling':rsc,'rational_clearing_certificate':rat_cert,
      'lean_theorems':['stage8_nat_scaling','stage8_rational_clearing_and_scaling','hit_miss_complement'],
      'minimal_satisfying_witness':rsc,'minimal_failing_witness':{'rows':[[1,2],[1,1]],'reason':'raw unequal row sums require scaling certificate before L^n complement theorem'}})
    add({'id':'rational_normalization_concrete_example','category':'rational_threshold','status':'theorem',
      'scope':'rational matrix [[1/2,1/3],[1/4,1/4]] cleared to W [[3,2],[1,1]], scaled L=10 to [[6,4],[5,5]]',
      'statement':'Exact scaling certificate: row sums 5 and2, L=10, scaled W\'=[[6,4],[5,5]] equal row sum10; rational num/den clearing certificate has common denominator D=96, cleared weights [[48,32],[24,24]], row sums80/48, product L=3840, normalized [[2304,1536],[1920,1920]]; exact probabilities and hitting probs n1..3 (2/5,16/25,98/125) identical before/after.',
      'example':rex,'rational_clearing_certificate':rat_cert,
      'minimal_satisfying_witness':rex,'minimal_failing_witness':{'unscaled_row_sums':[5,2],'reason':'unequal row sums'}})
    add({'id':'rational_normalization_enumeration','category':'rational_threshold','status':'theorem',
      'scope':'all 2-state positive Nat kernels weights 1..3 (81), n1..3 (243 hits) plus 2x2 rational example',
      'statement':'All 81 two-state kernels scale with product row-sum L preserving row sums and exact rational hitting probabilities n1..3 (243 checks, 0 mismatches); value table SHA locked. Arbitrary rational clearing certificate D=96, cleared weights [[48,32],[24,24]], row sums80/48, L=3840, normalized [[2304,1536],[1920,1920]] and scaled hitting probabilities equal original.',
      'enumeration':rn['two_state_normalization_enumeration'],'rational_clearing_certificate':rat_cert,
      'minimal_satisfying_witness':rsc,'minimal_failing_witness':{'unequal_raw_row_sums':[5,2]}})
    hd=sg['general_horizon_dp']; ls=sg['loss_weight_sweep']
    add({'id':'general_bellman_horizon_loss_theorem','category':'strategy_general','status':'theorem',
      'scope':'finite rational likelihood-state Bellman DP; horizons0..5 final-blind2 and0..3 full56, channels final/full-trace, patterns all/parity; 5 loss-weight pairs',
      'statement':'For arbitrary finite horizon, finite action/query/outcome lists, arbitrary terminal stop costs and integer-scaled scalar losses with branch-weight denominator D, Lean proves the scaled Bellman equation and option-minimum principle (stage8_bellman_general_optimality) and policy lower bound evalPol8_lower_bound: every valid finite policy choice tree has scaled cost at least BellmanV8. For the Stage-7 machines, exact rational Bellman recursion over posterior likelihood states gives exact optimal (queries,error,abstention) triples and policy value equality on horizons0..5 final-blind2 and0..3 full56, all channels/patterns, and five loss pairs.',
      'horizon_dp_keys':sorted(hd.keys()),'loss_sweep':ls,'lean_theorems':['stage8_bellman_general_optimality','evalPol8_lower_bound'],
      'lean_scope':'arbitrary horizon H, Nat state indices, finite action lists with query cost and weighted branch next-state lists, terminal stopCost function, denominator D; exact rational instance is numerator over D^H',
      'minimal_satisfying_witness':hd['final_blind2_full_trace_all']['rows'][1],
      'minimal_failing_witness':{'scope':'final_blind2_full_trace_all horizon1 loss(10,5)','suboptimal_policy':{'action':'abstain','expected_queries':0,'error_probability':0,'abstention_probability':1,'scalar_cost':'5'},'bellman_optimal_scalar':'7/2','reason':'immediate abstention is a valid policy with scalar cost 5 > Bellman optimum 7/2, so it is excluded by the minimum principle'}})
    add({'id':'non_candidate_infinite_query_obstruction','category':'strategy_general','status':'counterexample',
      'scope':'n=12 v0/v1 pair all control full-trace BSC; prefix100 + cycle00111 repeated odd t=1..11 (word lengths 8..58)',
      'statement':'Candidate-set-free noisy optimization can have no finite-string minimizer: words w_t=100(00111)^t have trace Hamming distance t but query cost1; exact Bayes error strictly decreases positively from1/4 to35995/1048576; infimum0 is not attained by any finite word. Lean derives machine traces/Hamming=1,3,5 from the raw n12 delta/output and computes the binomial error formula chain from the same machine definitions.',
      'obstruction':obst,'lean_theorems':['stage8_repeating_query_actual_trace_derivation','stage8_repeating_query_error_chain_derived'],
      'minimal_satisfying_witness':obst['family'][0],'minimal_failing_witness':obst['family'][-1]})
    add({'id':'loss_weight_sweep_verification','category':'strategy_general','status':'theorem',
      'scope':'final-blind2, horizon2, all pattern, loss weights (10,5),(5,10),(20,2),(1,1),(50,1)',
      'statement':'Exact rational Bellman optimum varies correctly with scalar loss weights across 10 channel/weight cases (all policies verified equal DP); final-output remains uninformative scalar min(5, loss_error/2+loss_abstain) while full-trace improves where error weight dominates or matches abstention.',
      'sweep':ls,'minimal_satisfying_witness':ls[1],
      'minimal_failing_witness':{'scope':'final_blind2_full_trace_all horizon2 loss(10,5)','suboptimal_policy':{'action':'abstain','scalar_cost':'5'},'bellman_optimal_scalar':'7/2','reason':'suboptimal abstention exceeds DP optimum on the dominating-error-weight sweep case'}})
    st=sc['support_only_vs_probability_sensitive']; pd=sc['policy_dependent_behavior']
    add({'id':'stochastic_control_gadget_modes','category':'stochastic_partial_control','status':'counterexample',
      'scope':'explicit rational 3-state A/B stochastic machines, policies partial/enabled_edge_repair/full, words 0,1,2',
      'statement':'Stochastic gadget exact rational trace distributions distinguish three modes: partial control blocks action1/2 (A=B 0B prob1 for words1,2); enabling unavailable action1 gives same support {00,01} with A probs 1/2 vs B 3/4 (TV1/4, probability-sensitive); full control also enables action2 giving disjoint supports A{01} vs B{00} (TV1); all 3 modes pairwise distinguishable by exact distributions.',
      'distributions':cert,'support_probability':st,'policy_dependence':pd,'verified':sc['required_stochastic_gadget_verified'],
      'lean_theorems':['stage8_stochastic_gadget_exact_trace_weights','stage8_stochastic_gadget_probability_and_support','stage8_repair_availability_witness'],
      'minimal_satisfying_witness':cert['enabled_edge_repair']['1'],'minimal_failing_witness':cert['partial']['1']})
    add({'id':'stochastic_repair_probability_threshold','category':'stochastic_partial_control','status':'counterexample',
      'scope':'same stochastic gadget target state2 output1, threshold p=1/3; partial/repair/full action2',
      'statement':'Support-only repair reachability cannot decide probability threshold p=1/3: repair A/B both reach target2 in support but one-step hitting probs 1/2 vs1/4; threshold separates A/B while partial both0 and full action2 separates support A1/B0; exact rational policy-dependent behavior.',
      'hitting_probabilities':sc['hitting_probabilities'],'repair_threshold_certificate':rep,'support_and_attainability':sc['support_and_repair_attainability'],
      'absorbing_linear_system_certificates':abs_cert,
      'minimal_satisfying_witness':rep,
      'minimal_failing_witness':{'support_only_failure':{'support_A':st['support_A'],'support_B':st['support_B'],'repair_hitting_A':rep['repair_A'],'repair_hitting_B':rep['repair_B'],'threshold':rep['threshold'],'support_only_separates_repair_A_B':rep['support_only_separates_repair_A_B'],'probability_threshold_separates_repair_A_B':rep['probability_threshold_separates_repair_A_B']}}})
    add({'id':'stochastic_repair_attainability_criterion','category':'stochastic_partial_control','status':'open',
      'scope':'general arbitrary rational stochastic repair N&S not Lean-formalized; finite gadget adjudicated by exact Fraction absorbing-chain linear system and Lean support/branch complement + rational clearing',
      'statement':'Finite rational Markov kernels under availability/repair are exactly adjudicated on the gadget by rational absorbing-chain linear equations (Gaussian elimination over Fraction): repair action1 target state2 hitting probs A=1/2, B=1/4; full action2 A=1, B=0; partial action0 A=B=0. Support-only decides only p>0 reachability; general p threshold/probability-sensitive repair criterion for arbitrary rational kernels remains open as a unified parametric theorem, with Lean scoped hitW+missW=L^n complement and rational clearing certificates.',
      'criterion':sc['criteria']['stochastic_repair_criterion'],'support_example':sc['support_and_repair_attainability'],'threshold_example':rep,
      'absorbing_linear_system_certificates':abs_cert,'repair_shortest_path_certificates':repair_cert,
      'minimal_satisfying_witness':rep,
      'minimal_failing_witness':{'support_only_failure':{'same_support_repair_A_B':st['supports_equal'],'repair_hitting_A':rep['repair_A'],'repair_hitting_B':rep['repair_B'],'support_only_separates_repair_A_B':rep['support_only_separates_repair_A_B']},'need_one_step_repair':{'partial':repair_cert['one_step_target_repair']['partial'],'repair':repair_cert['one_step_target_repair']['enabled_edge_repair']}}})
    add({'id':'nondeterministic_partial_control_product_bound_criterion','category':'stochastic_partial_control','status':'open',
      'scope':'general arbitrary-n subset-product bound theorem not Lean-formalized; Lean closed-invariant sound criterion + exhaustive 2-state 324-machine/52326-pair computation and concrete witnesses',
      'statement':'Any finite invariant set L of subset-machine pairs closed under actions and output-equal implies trace equivalence for all words (Lean stage8_closed_invariant_equivalence_sound; concrete 85/out0 vs85/out2 pair proved equivalent, codes101/out2 vs165/out2 distinguished at shortest length2). Exhaustive 2-state study: 324 machines, 52326 pairs, 8154 equivalent, 44172 distinguishable, max shortest distinguishing length2, subset-product bound16. General arbitrary-n product-bound proof and general 0/1 repair theorem remain open; stochastic gadget supports partial vs full support distinction.',
      'criterion':sc['criteria']['criterion'],'nondeterministic_subset_study':nd_study,'support_gadget':sc['support_and_repair_attainability'],
      'repair_shortest_path_certificates':repair_cert,
      'lean_theorems':['stage8_closed_invariant_equivalence_sound','stage8_nondeterministic_subset_equal_all_words','stage8_nondeterministic_subset_product_bound_witness','stage8_nondeterministic_subset_bound_witness'],
      'minimal_satisfying_witness':{'equivalent_pair':{'codes':[85,85],'output_codes':[0,2],'closed_pair':[1,1]}},
      'minimal_failing_witness':{'distinguishing_pair':{'codes':[101,165],'word':'11','length':2},'agreement_words_length_le_1':[[],[0],[1]]}})
    add({'id':'stochastic_control_policy_dependence','category':'stochastic_partial_control','status':'theorem',
      'scope':'exact availability policy map of stochastic gadget',
      'statement':'Exact rational trace distributions depend on availability policy: policy partial gives blocked identical distribution; policy enabled_edge_repair enables action1 giving probability-sensitive TV1/4; full additionally enables action2 giving support-disjoint TV1. Thus support-only, probability-sensitive and policy-dependent behaviors are separated.',
      'policy_dependent_behavior':pd,'threshold_certificate':rep,
      'minimal_satisfying_witness':cert['full']['2'],'minimal_failing_witness':cert['partial']['2']})
    return conds

def visual_metadata():
    base=Path(__file__).resolve().parents[10]/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/visualizations'
    out={}; files={}
    for name in ['fixed_library_async.svg','rational_normalization.svg','strategy_general_dp.svg','stochastic_gadget_modes.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(mm.group(1)) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage8_svgs']=files; out['stage8_svg_count']=len(files); return out

def build_results8():
    R=build_open_frontiers()
    conds=build_conditions(R); cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    fl=R['fixed_library']; rn=R['rational_normalization']; sg=R['strategy_general']; sc=R['stochastic_control']
    sep=fl['minimal_ring_complete_separator']; hd=sg['general_horizon_dp']; obst=sg['non_candidate_repeating_obstruction']
    sep_inv=fl.get('separator_complete_invariant',{}); rcert=rn['rational_example'].get('rational_clearing_certificate',{})
    nd=sc.get('nondeterministic_subset_study',{}); absc=sc.get('absorbing_linear_system_certificates',{})
    repairc=sc.get('repair_shortest_path_certificates',{})
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'fixed_library_relation_counts':fl['relation_counts'],'fixed_library_all_single_bit':fl['all_nonloop_edges_single_bit'],
      'fixed_library_edge_checks':fl['edge_checks'],'fixed_library_separator_k':sep['k'],
      'fixed_library_separator_rules':sep['rules'],'fixed_library_separator_schedule':sep['schedule'],
      'fixed_library_ring_only_k4':sep['ring_only_relation_count'],'fixed_library_complete_formula_checked':fl['complete_topology_formula_checked'],
      'fixed_library_flip_function_classes':len(fl['flip_function_equivalence_classes']),
      'fixed_library_infinite_family_k':[x['k'] for x in fl['infinite_family_obstruction']],
      'fixed_library_separator_complete_invariant_holds':sep_inv.get('complete_topology_invariant_holds'),
      'fixed_library_infinite_family_rows':{str(x['k']):{'self':x['self_relation_rows'],'const0':x['const0_relation_rows']} for x in fl['infinite_family_obstruction']},
      'rational_example_L':rn['rational_example']['scaling_certificate']['L'],
      'rational_example_scaled_weights':rn['rational_example']['scaling_certificate']['scaled_weights'],
      'rational_example_row_sums_equal':rn['rational_example']['scaling_certificate']['row_sums_equal_L'],
      'rational_example_cross_mul':rn['rational_example']['scaling_certificate']['cross_multiplication_exact'],
      'rational_example_hits':rn['rational_example']['hitting_probabilities_scaled'],
      'rational_enumeration_kernels':rn['two_state_normalization_enumeration']['kernels'],
      'rational_enumeration_checks':rn['two_state_normalization_enumeration']['hits_checked'],
      'rational_enumeration_hash':rn['two_state_normalization_enumeration']['value_table_sha256'],
      'rational_clearing_common_denominator_D':rcert.get('common_denominator_D'),
      'rational_clearing_cleared_weights':rcert.get('cleared_weights'),
      'rational_clearing_row_sums':rcert.get('row_sums_cleared'),
      'rational_clearing_L':rcert.get('L'),
      'rational_clearing_normalized_scaled_weights':rcert.get('normalized_scaled_weights'),
      'rational_clearing_identities':{'cleared_cross_identity_all':rcert.get('cleared_cross_identity_all'),
        'normalized_row_sums_equal_L':rcert.get('normalized_row_sums_equal_L'),
        'normalized_cross_identity_all':rcert.get('normalized_cross_identity_all'),
        'hitting_probabilities_equal':rcert.get('hitting_probabilities_equal')},
      'strategy_horizon_summary':{k:{'horizons':[row['horizon'] for row in v['rows']],
        'scalars':[row['scalar_cost'] for row in v['rows']],
        'errors':[row['error_probability'] for row in v['rows']],
        'all_policy_verified':all(row['policy_verified_equal_dp'] for row in v['rows'])} for k,v in hd.items()},
      'strategy_loss_sweep_cases':len(sg['loss_weight_sweep']),
      'strategy_loss_sweep_all_verified':all(x['policy_verified_equal_dp'] for x in sg['loss_weight_sweep']),
      'non_candidate_family_t':[x['t'] for x in obst['family']],
      'non_candidate_family_errors':[x['bayes_error_one_query'] for x in obst['family']],
      'non_candidate_strictly_decreasing':obst['strictly_decreasing_positive_errors'],
      'non_candidate_infimum':obst['limit_infimum'],
      'stochastic_gadget_verified':sc['required_stochastic_gadget_verified'],
      'stochastic_partial_word1_equal':sc['exact_trace_distributions']['partial']['1']['equal_distribution'],
      'stochastic_repair_word1_tv':sc['exact_trace_distributions']['enabled_edge_repair']['1']['exact_tv'],
      'stochastic_repair_word1_supports_equal':sc['exact_trace_distributions']['enabled_edge_repair']['1']['supports_equal'],
      'stochastic_full_word2_tv':sc['exact_trace_distributions']['full']['2']['exact_tv'],
      'stochastic_full_word2_supports_equal':sc['exact_trace_distributions']['full']['2']['supports_equal'],
      'stochastic_repair_threshold':sc['repair_threshold_certificate'],
      'stochastic_absorbing_linear_certificates':absc,
      'stochastic_nondeterministic_subset_study':nd,
      'stochastic_repair_shortest_path_certificates':repairc,
      'lean_theorem_checks':['stage8_nat_scaling','stage8_rational_clearing_and_scaling','hit_miss_complement',
        'stage8_flip_function_table_distinct','stage8_complete_topology_flip_characterization',
        'stage8_separator_not_complete_generated','stage8_ring_separator_rows_derived',
        'stage8_infinite_family_actual_async_rows','stage8_repeating_query_actual_trace_derivation',
        'stage8_repeating_query_error_chain_derived','stage8_stochastic_gadget_exact_trace_weights',
        'stage8_stochastic_gadget_probability_and_support','stage8_nondeterministic_subset_bound_witness',
        'stage8_closed_invariant_equivalence_sound','stage8_bellman_general_optimality',
        'stage8_nondeterministic_subset_equal_all_words','stage8_nondeterministic_subset_product_bound_witness',
        'stage8_repair_availability_witness','evalPol8_lower_bound'],
      'raw_sha256':R['raw_sha256']}
    return {'baseline':BASELINE,'stage':8,'ok':True,'lab':'sustained_organization_stage8',
      'scope':'Stage-8 open frontiers: fixed-library async relation parametric complete-topology flip characterization, k4 ring/complete separator, infinite family obstruction and exact k2/k3/k4 counts; arbitrary positive rational hitting normalization with exact row-sum product scaling certificates and Lean theorem; general exact-rational Bellman horizon/loss DP, exact policy certificates and infinite repeating-query nonattainment obstruction; stochastic/nondeterministic partial-control criteria and exact rational gadget distinguishing partial/enabled-edge-repair/full control; no physics/agency claims',
      'open_frontiers':R,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}


# ================= package verification =================
_CACHE8={}
def _raw_key8():
    files=[DATA_DIR/'stage8_raw.json']
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/visualizations'
    svgs=sorted(vdir.glob('*.svg'))
    return (str(DATA_DIR),)+tuple((f.name,_sha(f) if f.exists() else None) for f in files+svgs)
def _expected_svg_meta8(res):
    s=res['summary']
    return {
      'fixed_library_async.svg':{'figure':'fixed_library_async','stage':8,'fixed_library_relation_counts':s['fixed_library_relation_counts'],
        'fixed_library_separator_k':s['fixed_library_separator_k'],'fixed_library_separator_rules':s['fixed_library_separator_rules'],
        'fixed_library_separator_schedule':s['fixed_library_separator_schedule'],'fixed_library_ring_only_k4':s['fixed_library_ring_only_k4'],
        'fixed_library_complete_formula_checked':s['fixed_library_complete_formula_checked'],
        'fixed_library_flip_function_classes':s['fixed_library_flip_function_classes'],'fixed_library_infinite_family_k':s['fixed_library_infinite_family_k'],
        'fixed_library_separator_complete_invariant_holds':s['fixed_library_separator_complete_invariant_holds'],
        'fixed_library_separator_rows_derived_from_raw':True},
      'rational_normalization.svg':{'figure':'rational_normalization','stage':8,'rational_example_L':s['rational_example_L'],
        'rational_example_scaled_weights':s['rational_example_scaled_weights'],'rational_example_row_sums_equal':s['rational_example_row_sums_equal'],
        'rational_example_cross_mul':s['rational_example_cross_mul'],'rational_example_hits':s['rational_example_hits'],
        'rational_enumeration_kernels':s['rational_enumeration_kernels'],'rational_enumeration_checks':s['rational_enumeration_checks'],
        'rational_enumeration_hash':s['rational_enumeration_hash'],
        'rational_clearing_common_denominator_D':s['rational_clearing_common_denominator_D'],
        'rational_clearing_cleared_weights':s['rational_clearing_cleared_weights'],
        'rational_clearing_row_sums':s['rational_clearing_row_sums'],
        'rational_clearing_L':s['rational_clearing_L'],
        'rational_clearing_normalized_scaled_weights':s['rational_clearing_normalized_scaled_weights'],
        'rational_clearing_identities':s['rational_clearing_identities']},
      'strategy_general_dp.svg':{'figure':'strategy_general_dp','stage':8,'strategy_horizon_summary':s['strategy_horizon_summary'],
        'strategy_loss_sweep_cases':s['strategy_loss_sweep_cases'],'strategy_loss_sweep_all_verified':s['strategy_loss_sweep_all_verified'],
        'non_candidate_family_t':s['non_candidate_family_t'],'non_candidate_family_errors':s['non_candidate_family_errors'],
        'non_candidate_strictly_decreasing':s['non_candidate_strictly_decreasing'],'non_candidate_infimum':s['non_candidate_infimum'],
        'lean_bellman_theorem':'stage8_bellman_general_optimality',
        'lean_repeating_query_theorems':['stage8_repeating_query_actual_trace_derivation','stage8_repeating_query_error_chain_derived']},
      'stochastic_gadget_modes.svg':{'figure':'stochastic_gadget_modes','stage':8,'stochastic_gadget_verified':s['stochastic_gadget_verified'],
        'stochastic_partial_word1_equal':s['stochastic_partial_word1_equal'],'stochastic_repair_word1_tv':s['stochastic_repair_word1_tv'],
        'stochastic_repair_word1_supports_equal':s['stochastic_repair_word1_supports_equal'],'stochastic_full_word2_tv':s['stochastic_full_word2_tv'],
        'stochastic_full_word2_supports_equal':s['stochastic_full_word2_supports_equal'],'stochastic_repair_threshold':s['stochastic_repair_threshold'],
        'nondeterministic_subset_study':{k:s['stochastic_nondeterministic_subset_study'][k] for k in ('machines','pairs','trace_equivalent_pairs','distinguishable_pairs','max_shortest_distinguishing_length','subset_product_bound')},
        'absorbing_linear_system_certificates':s['stochastic_absorbing_linear_certificates'],
        'repair_shortest_path_certificates':s['stochastic_repair_shortest_path_certificates']}}
def _compute_context8():
    ctx={'raw_errs':[]}
    try:
        rawp=DATA_DIR/'stage8_raw.json'; raw=json.loads(rawp.read_text())
    except Exception as e:
        ctx['raw_errs'].append('raw_load:'+str(e)); return ctx
    exp_raw=raw_stage8()
    if json.loads(json.dumps(raw,sort_keys=True))!=json.loads(json.dumps(exp_raw,sort_keys=True)):
        ctx['raw_errs'].append('raw_mismatch')
    try: res=build_results8()
    except Exception as e: ctx['raw_errs'].append('recompute:'+str(e)); return ctx
    ctx['expected']=json.loads(json.dumps(res,sort_keys=True))
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/visualizations'
    exp_meta=_expected_svg_meta8(res); files={}; verrs=[]
    for name in ['fixed_library_async.svg','rational_normalization.svg','strategy_general_dp.svg','stochastic_gadget_modes.svg']:
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(mm.group(1)) if mm else None
        if md!=exp_meta[name]: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':_sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    ctx['visual_expected']={'stage8_svgs':files,'stage8_svg_count':len(files)}; ctx['visual_errs']=verrs
    return ctx
def _get_context8():
    key=_raw_key8()
    if key not in _CACHE8: _CACHE8[key]=_compute_context8()
    return _CACHE8[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=8 or pkg.get('baseline')!='38deba2a': errs.append('header')
    if pkg.get('lab')!='sustained_organization_stage8': errs.append('lab')
    if pkg.get('scope')!=_EXPECTED_SCOPE8: errs.append('scope')
    ctx=_get_context8(); errs+=list(ctx.get('raw_errs',[]))+list(ctx.get('visual_errs',[]))
    if 'expected' in ctx:
        exp=ctx['expected']
        for fld in ('open_frontiers','conditions','summary'):
            if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
        if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
        s=exp['summary']
        if s['condition_count']!=16 or s['condition_status_counts']!={'counterexample':5,'open':3,'theorem':8}: errs.append('condition_fact')
        if s['fixed_library_relation_counts']!={'k2_ring':78,'k2_complete':78,'k3_ring':680,'k3_complete':680,'k4_ring':5542,'k4_complete':5790}: errs.append('fixed_count_fact')
        if s['fixed_library_separator_rules']!=[7,6,0,0] or s['fixed_library_separator_schedule']!=[1,1,0,0]: errs.append('separator_fact')
        if s['rational_example_L']!=10 or s['rational_enumeration_kernels']!=81 or s['rational_enumeration_checks']!=243: errs.append('rational_fact')
        if s['rational_clearing_common_denominator_D']!=96 or s['rational_clearing_L']!=3840 or s['rational_clearing_cleared_weights']!=[[48,32],[24,24]]: errs.append('rational_clearing_fact')
        if s['fixed_library_separator_complete_invariant_holds'] is not False: errs.append('separator_invariant_fact')
        if s['stochastic_nondeterministic_subset_study'].get('machines')!=324 or s['stochastic_nondeterministic_subset_study'].get('pairs')!=52326: errs.append('nd_fact')
        if len(s['lean_theorem_checks'])!=19: errs.append('lean_theorem_checks_fact')
        rc=s.get('stochastic_repair_shortest_path_certificates',{})
        if rc.get('partial_to_full',{}).get('min_repairs')!=2 or rc.get('partial_to_repair',{}).get('min_repairs')!=1 or rc.get('repair_to_full',{}).get('min_repairs')!=1 or rc.get('one_step_target_repair',{}).get('partial',{}).get('A',{}).get('min_repairs')!=1 or rc.get('one_step_target_repair',{}).get('enabled_edge_repair',{}).get('A',{}).get('min_repairs')!=0: errs.append('repair_cert_fact')
        if s.get('stochastic_repair_threshold',{}).get('support_only_separates_repair_A_B') is not False or s.get('stochastic_repair_threshold',{}).get('probability_threshold_separates_repair_A_B') is not True: errs.append('threshold_fact')
        if s.get('stochastic_repair_threshold',{}).get('policy_dependent') is not True: errs.append('policy_dependent_fact')
        if s['non_candidate_strictly_decreasing'] is not True or s['non_candidate_infimum']!='0': errs.append('obstruction_fact')
        if s['stochastic_gadget_verified'] is not True or s['stochastic_repair_word1_tv']!='1/4' or s['stochastic_full_word2_tv']!='1': errs.append('stochastic_fact')
        for c in exp['conditions']:
            if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    return not errs,{'errors':errs}

def _mutate_path8(obj,path):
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
    else: raise TypeError('bad_target')
    return obj
def _collect_paths8(obj,prefix,maxdepth=5,out=None,limit=260):
    if out is None: out=[]
    if len(out)>=limit: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=limit: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths8(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=limit: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths8(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    return out
def _sample_paths8(paths,n):
    if len(paths)<=n: return list(paths)
    return [paths[(i*len(paths))//n] for i in range(n)]
def _has_path8(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception:
        return False
def verify_tamper_set(pkg):
    explicit=[
      ('conditions',0,'status'),
      ('conditions',0,'minimal_satisfying_witness'),
      ('summary','fixed_library_relation_counts'),
      ('summary','fixed_library_separator_complete_invariant_holds'),
      ('summary','fixed_library_infinite_family_rows','2','const0'),
      ('summary','rational_clearing_common_denominator_D'),
      ('summary','rational_clearing_normalized_scaled_weights'),
      ('summary','rational_clearing_identities','hitting_probabilities_equal'),
      ('summary','stochastic_absorbing_linear_certificates','repair_action1_A','prob_from_start'),
      ('summary','stochastic_nondeterministic_subset_study','pairs'),
      ('summary','stochastic_nondeterministic_subset_study','max_shortest_distinguishing_length'),
      ('summary','stochastic_repair_shortest_path_certificates','partial_to_full','min_repairs'),
      ('summary','stochastic_repair_threshold','probability_threshold_separates_repair_A_B'),
      ('visual_metadata','stage8_svgs','fixed_library_async.svg','metadata','fixed_library_separator_complete_invariant_holds'),
      ('visual_metadata','stage8_svgs','rational_normalization.svg','metadata','rational_clearing_L'),
      ('visual_metadata','stage8_svgs','rational_normalization.svg','metadata','rational_clearing_identities','normalized_cross_identity_all'),
      ('visual_metadata','stage8_svgs','strategy_general_dp.svg','metadata','lean_bellman_theorem'),
      ('visual_metadata','stage8_svgs','strategy_general_dp.svg','metadata','non_candidate_family_errors'),
      ('visual_metadata','stage8_svgs','stochastic_gadget_modes.svg','metadata','nondeterministic_subset_study','machines'),
      ('visual_metadata','stage8_svgs','stochastic_gadget_modes.svg','metadata','absorbing_linear_system_certificates','repair_action1_B','prob_from_start'),
      ('visual_metadata','stage8_svgs','stochastic_gadget_modes.svg','metadata','repair_shortest_path_certificates','partial_to_full','min_repairs'),
      ('visual_metadata','stage8_svgs','stochastic_gadget_modes.svg','sha256'),
      ('visual_metadata','stage8_svgs','stochastic_gadget_modes.svg','metadata','stochastic_repair_threshold','threshold')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for path in explicit:
        if _has_path8(pkg,path): paths.append(path)
    quotas=[('open_frontiers',95,8),('conditions',30,8),('summary',50,8),('visual_metadata',40,8)]
    for root,q,depth in quotas:
        if root in pkg:
            leaves=_collect_paths8(pkg[root],(root,),depth,[],3000)
            paths.extend(_sample_paths8(leaves,q))
    tests=[]; seen=set(); coverage={}
    for path in paths:
        if len(tests)>=230: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mutate_path8(bad,path)
        except Exception: continue
        ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
        top=path[0] if path and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        coverage[top]=coverage.get(top,0)+1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),
      'coverage':coverage,'tests':tests}
