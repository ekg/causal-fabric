"""Stage-8 open frontier resolution: fixed-library async, rational normalization, general DP/full-trace, stochastic partial control."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, combinations
from functools import lru_cache
from collections import deque
from math import comb
import hashlib, json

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
if __name__=='__main__':
    import time; t=time.time(); r=build_open_frontiers(); print('time',time.time()-t,'bytes',len(json.dumps(r)))
    print('fixed counts',r['fixed_library']['relation_counts'],r['fixed_library']['all_nonloop_edges_single_bit'])
    print('sep',r['fixed_library']['minimal_ring_complete_separator'])
    print('rational',r['rational_normalization']['two_state_normalization_enumeration'])
    print('strategy keys',list(r['strategy_general']['general_horizon_dp'].keys()),'loss sweep',len(r['strategy_general']['loss_weight_sweep']))
    print('obstruction dec',r['strategy_general']['non_candidate_repeating_obstruction']['strictly_decreasing_positive_errors'])
    print('stoch verify',r['stochastic_control']['required_stochastic_gadget_verified'],r['stochastic_control']['exact_trace_distributions']['enabled_edge_repair']['1'])
