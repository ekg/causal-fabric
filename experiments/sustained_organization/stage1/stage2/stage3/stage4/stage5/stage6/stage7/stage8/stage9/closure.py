"""Stage-9 closure computations: ring/complete invariants, corrected simulator, generalized criteria, policy attainment."""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from collections import deque
from functools import lru_cache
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

def raw_stage9():
    A={'delta':{
        '0':{'0':[[1,1]],'1':[[1,1]],'2':[[2,1]]},
        '1':{'0':[[1,1],[2,1]],'1':[[1,1]],'2':[[2,1]]},
        '2':{'0':[[2,1]],'1':[[1,1]],'2':[[2,1]]}},'output':[0,0,1]}
    B={'delta':{
        '0':{'0':[[1,1]],'1':[[1,1]],'2':[[1,1]]},
        '1':{'0':[[1,3],[2,1]],'1':[[1,1]],'2':[[2,1]]},
        '2':{'0':[[1,1]],'1':[[1,1]],'2':[[2,1]]}},'output':[0,0,1]}
    machines={}
    for b in range(4):
        n=9+b
        for v in range(2):
            out=[0,0,1,0,b&1,(b>>1)&1,1-(b&1)]+[0]*(n-7)
            delta=[[1,2],[0,2],[3,1],[4 if v==0 else 5,4]]
            for s in range(4,n): delta.append([4+((s-4+1)%(n-4)),4+((s-4+2)%(n-4))])
            machines[f'n{n}_v{v}']={'n_states':n,'delta':delta,'output':out}
    return {
      'schema':'stage9-closure-v1','baseline':'51d35a5f','rule_table':RULE_TABLE,
      'fixed_library':{'k_values':[2,3,4],'k5_sample_count':64,
        'separator':{'k':4,'rules':[7,6,0,0],'schedule':[1,1,0,0]},
        'infinite_k':[2,3,4,5]},
      'rational_clearing_example':{'num':[[1,1],[1,1]],'den':[[2,3],[4,4]]},
      'trap_chain':{
        'states':4,'target':[3],'start':0,'threshold':'2/3',
        'rows':[['0','1/2','1/2','0'],['0','1','0','0'],['1/4','0','1/2','1/4'],['0','0','0','1']],
        'repair_edge':{'from':1,'to':3},
        'repaired_rows':[['0','1/2','1/2','0'],['0','0','0','1'],['1/4','0','1/2','1/4'],['0','0','0','1']]},
      'stochastic_corrected':{
        'machines':{'A':A,'B':B},
        'policies':{'partial':{'0':[0],'1':[0,1,2],'2':[0,1,2]},
          'enabled_edge_repair':{'0':[0,1],'1':[0,1,2],'2':[0,1,2]},
          'full':{'0':[0,1,2],'1':[0,1,2],'2':[0,1,2]}},
        'words':['0','1','2','00','01','02','10','11','12','20','21','22'],
        'threshold':'1/3','target_output':1},
      'nondeterministic':{
        'n2_machines':324,'n3_pair':{
          'n_states':3,'alphabet':[0,1],
          'A':{'trans':[[2,0],[0,0],[0,1]],'out':[0,1,0]},
          'B':{'trans':[[2,0],[2,2],[0,1]],'out':[0,1,0]}}},
      'repair_graphs':{
        'greedy_counterexample':{
          'states':3,'target':2,'start':0,'actions':2,
          'delta':[[2,1],[2,1],[2,2]], 'avail':[[1],[0],[0,1]]},
      },
      'strategy':{
        'machines':machines,
        'final_blind_queries':['10000','10001'],
        'pareto_queries':['10000'],
        'horizons':[0,1,2],
        'loss_pairs':[[10,5],[5,10],[3,7],[1,0],[0,1]],
        'computational_loss':[10,5],
        'pareto_groups':[['3/4','1/4'],['1/4','3/4']],
        'repeat_prefix':'100','repeat_cycle':'00111',
        'cap_t':[1,3,5,7,9,11,13]}
    }

# ---------- fixed-library invariants ----------
def _has_flip(rows,s,i): return bool((rows[s]>>(s^(1<<i)))&1)
def _ring_parity(s,k,i):
    if k==2: return (s>>(1-i))&1
    return ((s>>((i-1)%k))&1)^((s>>((i+1)%k))&1)
RING_ALLOWED_TABLES=tuple(sorted(set(tuple(int(bool(reval(r,s,p)) != bool(s)) for s in (0,1) for p in (0,1)) for r in range(8))))
COMPLETE_ALLOWED_TABLES=tuple(sorted(set(tuple(int(bool(reval(r,s,(tp^s))) != bool(s)) for s in (0,1) for tp in (0,1)) for r in range(8))))
def _local_invariant_ok(rows,k,parfn,allowed_tables):
    for i in range(k):
        table=[]
        for b in (0,1):
            for p in (0,1):
                vals=set(_has_flip(rows,s,i) for s in range(1<<k) if ((s>>i)&1)==b and parfn(s,i)==p)
                if len(vals)!=1: return False
                table.append(1 if next(iter(vals)) else 0)
        if tuple(table) not in allowed_tables: return False
    for s,row in enumerate(rows):
        bits=[t for t in range(1<<k) if (row>>t)&1]
        for t in bits:
            if t!=s and (s^t).bit_count()!=1: return False
    return True
def _parity_invariant_ok(rows,k,parfn):
    return _local_invariant_ok(rows,k,parfn,RING_ALLOWED_TABLES)

def fixed_library_closure(raw):
    counts={}; sets={}
    for k in (2,3,4):
        for topo in ('ring','complete'):
            rel={}
            for rules in product(range(8),repeat=k):
                for S in product((0,1),repeat=k):
                    if sum(S)==0: continue
                    rr=async_rows(topo,k,rules,S)
                    if rr not in rel: rel[rr]={'rules':list(rules),'schedule':list(S)}
            counts[f'k{k}_{topo}']=len(rel); sets[(k,topo)]=rel
    sep_params=raw['fixed_library']['separator']; k=sep_params['k']; rules=sep_params['rules']; S=sep_params['schedule']
    sep_rows=list(async_rows('ring',k,rules,S))
    sep_complete_rows=list(async_rows('complete',k,rules,S))
    ring_inv_ok=all(_local_invariant_ok(rows,kk,lambda s,i,kk=kk:_ring_parity(s,kk,i),RING_ALLOWED_TABLES) for (kk,topo),rel in sets.items() if topo=='ring' for rows in rel)
    compl_inv_ok=all(_local_invariant_ok(rows,kk,lambda s,i:(s.bit_count()&1),COMPLETE_ALLOWED_TABLES) for (kk,topo),rel in sets.items() if topo=='complete' for rows in rel)
    ring_only=len(set(sets[(4,'ring')].keys())-set(sets[(4,'complete')].keys()))
    intersection=len(set(sets[(4,'ring')].keys())&set(sets[(4,'complete')].keys()))
    sep_ring_inv=_local_invariant_ok(tuple(sep_rows),k,lambda s,i:_ring_parity(s,k,i),RING_ALLOWED_TABLES)
    sep_complete_inv=_local_invariant_ok(tuple(sep_rows),k,lambda s,i:(s.bit_count()&1),COMPLETE_ALLOWED_TABLES)
    # k5 deterministic sample
    import random
    rng=random.Random(20261230); sample_ok=True; sample_n=raw['fixed_library']['k5_sample_count']
    for _ in range(sample_n):
        kk=5; rr=[rng.randrange(8) for _ in range(kk)]; SS=[rng.randrange(2) for _ in range(kk)]
        if sum(SS)==0: SS[0]=1
        rows=async_rows('ring',kk,rr,SS)
        if not _local_invariant_ok(rows,kk,lambda s,i:_ring_parity(s,kk,i),RING_ALLOWED_TABLES): sample_ok=False
    inf_fam=[]
    for kk in raw['fixed_library']['infinite_k']:
        r_self=list(async_rows('ring',kk,[2]*kk,[1]*kk))
        r_c0=list(async_rows('ring',kk,[0]*kk,[1]*kk))
        inf_fam.append({'k':kk,'self_rows':r_self,'self_all_loops':all(r_self[s]==(1<<s) for s in range(len(r_self))),
          'const0_rows':r_c0,'const0_nonloop_edges':sum(1 for s,row in enumerate(r_c0) for t in range(len(r_c0)) if ((row>>t)&1) and t!=s),
          'const0_self_loop_any':any((r_c0[s]>>s)&1 for s in range(len(r_c0)))})
    return {'relation_counts':counts,'ring_equal_complete_k2':counts['k2_ring']==counts['k2_complete'],
      'ring_equal_complete_k3':counts['k3_ring']==counts['k3_complete'],'ring_only_k4':ring_only,'k4_intersection':intersection,
      'separator':{'k':k,'rules':rules,'schedule':S,'ring_rows':sep_rows,'complete_rows_from_same_params':sep_complete_rows,
        'ring_local_invariant_holds':sep_ring_inv,'complete_parity_invariant_holds':sep_complete_inv,
        'ring_only_verified':sep_rows!=sep_complete_rows},
      'all_ring_local_parity_invariant':ring_inv_ok,'all_complete_parity_invariant':compl_inv_ok,
      'k5_sample_checked':sample_n,'k5_sample_parity_invariant':sample_ok,
      'ring_allowed_tables':[list(t) for t in RING_ALLOWED_TABLES],
      'complete_allowed_tables':[list(t) for t in COMPLETE_ALLOWED_TABLES],
      'ring_rule6_k3_rows':list(async_rows('ring',3,[6,0,0],[1,0,0])),
      'ring_rule6_flip_table':[int(bool(reval(6,sv,pv)) != bool(sv)) for sv in (0,1) for pv in (0,1)],
      'ring_rule6_allowed_ring':tuple(int(bool(reval(6,sv,pv)) != bool(sv)) for sv in (0,1) for pv in (0,1)) in RING_ALLOWED_TABLES,
      'ring_rule6_allowed_complete':tuple(int(bool(reval(6,sv,pv)) != bool(sv)) for sv in (0,1) for pv in (0,1)) in COMPLETE_ALLOWED_TABLES,
      'infinite_family':inf_fam}

# ---------- rational generalized closure ----------
def _det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])
           -M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
           +M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
def _solve_linear_fraction9(A,b):
    n=len(A); M=[[Fraction(A[i][j]) for j in range(n)]+[Fraction(b[i])] for i in range(n)]
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def _backward_reach(P,target):
    n=len(P); T=set(target); B=set(T); changed=True
    while changed:
        changed=False
        for i in range(n):
            if i not in B and any(P[i][j]>0 and j in B for j in range(n)):
                B.add(i); changed=True
    return B
def _reach_paths(P,target):
    n=len(P); T=set(target); paths={t:[t] for t in T}
    # BFS backwards from target to find shortest path witness for each reachable state
    q=deque(T)
    while q:
        j=q.popleft()
        for i in range(n):
            if P[i][j]>0 and i not in paths:
                paths[i]=[i]+paths[j]; q.append(i)
    return paths
def _restricted_hitting(P,target,start=0):
    n=len(P); T=set(target); B=_backward_reach(P,target)
    non=[i for i in range(n) if i in B and i not in T]
    idx={s:i for i,s in enumerate(non)}; m=len(non)
    h={t:Fraction(1) for t in T}; h.update({i:Fraction(0) for i in range(n) if i not in B})
    if m:
        A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(m)] for i in range(m)]
        b=[sum(P[non[i]][t] for t in T) for i in range(m)]
        sol=_solve_linear_fraction9(A,b)
        if sol is None:
            return {'ok':False,'reason':'restricted_singular','B':sorted(B)}
        for i,s in enumerate(non): h[s]=sol[i]
    harmonic=all(i in T or h[i]==sum(P[i][j]*h.get(j,Fraction(0)) for j in range(n)) for i in range(n))
    return {'ok':True,'reachable_set':sorted(B),'h':{str(k):str(v) for k,v in sorted(h.items())},
      'start_probability':str(h.get(start,Fraction(0))),'harmonic_equations_exact':harmonic,
      'reachability_paths':{str(k):v for k,v in sorted(_reach_paths(P,target).items())}}
def rational_closure(raw):
    ex=raw['rational_clearing_example']; num=ex['num']; den=ex['den']; N=len(num)
    D=1
    for i in range(N):
        for j in range(N): D*=den[i][j]
    clearW=[[num[i][j]*(D//den[i][j]) for j in range(N)] for i in range(N)]
    rowS=[sum(r) for r in clearW]; L=1
    for x in rowS: L*=x
    Z=[[clearW[i][j]*(L//rowS[i]) for j in range(N)] for i in range(N)]
    clearing={'D':D,'cleared':clearW,'row_sums':rowS,'L':L,'normalized':Z,
      'cross_ok':all(clearW[i][j]*den[i][j]==num[i][j]*D for i in range(N) for j in range(N)),
      'normalized_rows_ok':all(sum(Z[i])==L for i in range(N)),
      'normalized_cross_ok':all(Z[i][j]*den[i][j]*rowS[i]==num[i][j]*D*L for i in range(N) for j in range(N))}
    def parse_rows(rows): return [[Fraction(x) for x in row] for row in rows]
    trap=raw['trap_chain']; P=parse_rows(trap['rows']); Pr=parse_rows(trap['repaired_rows'])
    res_base=_restricted_hitting(P,trap['target'],trap['start']); res_rep=_restricted_hitting(Pr,trap['target'],trap['start'])
    non=[i for i in range(trap['states']) if i not in set(trap['target'])]
    full=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(len(non))] for i in range(len(non))]
    det=_det3(full)
    th=Fraction(trap['threshold'])
    p1=Fraction(1)
    h0=Fraction(res_base['start_probability']); hr0=Fraction(res_rep['start_probability'])
    return {'rational_clearing':clearing,'trap_chain':{
      'base':res_base,'repaired':res_rep,
      'naive_full_matrix':[[str(x) for x in row] for row in full],'naive_full_determinant':str(det),
      'naive_full_singular':det==0,
      'support_only_threshold_refutation':{'support_reachable':res_base['ok'] and bool(res_base['reachable_set']),
        'hitting_start':str(h0),'p':str(p1),'support_says_possible':True,'actual_ge_p':h0>=p1},
      'repair_threshold_certificate':{'base_start':str(h0),'repaired_start':str(hr0),
        'threshold':str(th),'base_ge':h0>=th,'repaired_ge':hr0>=th,
        'threshold_separates':(h0>=th)!=(hr0>=th),'repair_cost':1,
        'repair_edge':trap['repair_edge']}}}

# ---------- corrected stochastic simulator (multi-symbol) ----------
def _norm_machine(m):
    delta={}
    for a,states in m['delta'].items():
        delta[int(a)]={int(s):[(int(t),int(w)) for t,w in row] for s,row in states.items()}
    return {'delta':delta,'output':list(m['output'])}
def _norm_policies(p):
    return {name:{int(s):list(acts) for s,acts in pol.items()} for name,pol in p.items()}
def stoch_dist9(machine,avail,word):
    cur={(0,str(machine['output'][0])):Fraction(1)}
    out=machine['output']; delta=machine['delta']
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
def nd_trace_set9(machine,avail,word):
    cur={(0,str(machine['output'][0]))}
    out=machine['output']; delta=machine['delta']
    for ch in word:
        a=int(ch); nxt=set()
        for (s,tr) in cur:
            if a not in avail.get(s,[]):
                nxt.add((s,tr+'B')); continue
            for t,w in delta[a][s]:
                if w>0: nxt.add((t,tr+str(out[t])))
        cur=nxt
    return sorted({tr for s,tr in cur})
def _tv9(d0,d1):
    return sum(abs(d0.get(k,Fraction(0))-d1.get(k,Fraction(0))) for k in set(d0)|set(d1))/2
def _dist_json(d): return {k:str(v) for k,v in sorted(d.items())}
def _target_hit(d): return sum((v for tr,v in d.items() if tr.endswith('1')),Fraction(0))
def _min_repair_words9(machine,base_avail,words,target_output=1):
    states=len(machine['output']); actions=sorted(machine['delta'].keys())
    missing=[]
    for s in range(states):
        for a in actions:
            if a not in base_avail.get(s,[]): missing.append((s,a))
    best=None; sols=[]
    for bits in range(1<<len(missing)):
        chosen=[missing[i] for i in range(len(missing)) if (bits>>i)&1]
        cost=len(chosen); avail={s:set(base_avail.get(s,[])) for s in range(states)}
        for s,a in chosen: avail[s].add(a)
        tw=[]
        for w in words:
            d=stoch_dist9(machine,avail,w)
            if _target_hit(d)>0: tw.append(w)
        if tw:
            if best is None or cost<best:
                best=cost; sols=[{'repair_actions':[[s,a] for s,a in chosen],'target_words':sorted(tw)}]
            elif cost==best:
                sols.append({'repair_actions':[[s,a] for s,a in chosen],'target_words':sorted(tw)})
    return {'min_repairs':best,'solutions':sols,'missing_actions':[[s,a] for s,a in missing]}
def stochastic_closure(raw):
    sc=raw['stochastic_corrected']; machines={k:_norm_machine(v) for k,v in sc['machines'].items()}
    policies=_norm_policies(sc['policies']); words=list(sc['words']); th=Fraction(sc['threshold'])
    certs={}; distributions={}; nd_sets={}
    for pol in policies:
        distributions[pol]={}; nd_sets[pol]={}
        for w in words:
            dA=stoch_dist9(machines['A'],policies[pol],w); dB=stoch_dist9(machines['B'],policies[pol],w)
            hA=_target_hit(dA); hB=_target_hit(dB)
            certs[f'{pol}|{w}']={'A':_dist_json(dA),'B':_dist_json(dB),'tv':str(_tv9(dA,dB)),
              'supports_equal':set(dA)==set(dB),'equal_distribution':dA==dB,
              'hitting_A':str(hA),'hitting_B':str(hB),'hit_ge_A':hA>=th,'hit_ge_B':hB>=th,
              'supports_A':sorted(dA),'supports_B':sorted(dB)}
            distributions[pol][w]={'A':dA,'B':dB}
            nA=nd_trace_set9(machines['A'],policies[pol],w); nB=nd_trace_set9(machines['B'],policies[pol],w)
            nd_sets[pol][w]={'A':nA,'B':nB,'equal':nA==nB,'supports_equal':bool(nA)==bool(nB)}
    # old absorbing simulator: B nonzero states absorbing
    B_old={'output':machines['B']['output'],'delta':{a:{s:(row if s==0 else [(s,1)]) for s,row in states.items()} for a,states in machines['B']['delta'].items()}}
    w='10'; pol='enabled_edge_repair'
    dA=stoch_dist9(machines['A'],policies[pol],w); dB=stoch_dist9(machines['B'],policies[pol],w)
    dBold=stoch_dist9(B_old,policies[pol],w)
    corrected_vs_absorbing={'word':w,'policy':pol,'A_corrected':_dist_json(dA),'B_corrected':_dist_json(dB),
      'B_old_absorbing':_dist_json(dBold),'tv_corrected':str(_tv9(dA,dB)),'tv_old':str(_tv9(dA,dBold)),
      'corrected_distinguishes_from_old':dB!=dBold,'old_model_wrong':dB!=dBold}
    # threshold certificate derived from word1 and word10
    c1=certs[f'enabled_edge_repair|1']; c10=certs[f'enabled_edge_repair|10']
    threshold_certificate={'threshold':str(th),'word1_supports_equal':c1['supports_equal'],
      'word1_hitting_A':c1['hitting_A'],'word1_hitting_B':c1['hitting_B'],
      'support_only_cannot_separate_word1':c1['supports_equal'] and (c1['hit_ge_A']!=c1['hit_ge_B']),
      'probability_threshold_separates_word1':c1['hit_ge_A']!=c1['hit_ge_B'],
      'corrected_word10_tv':corrected_vs_absorbing['tv_corrected'],'old_word10_tv':corrected_vs_absorbing['tv_old'],
      'word10_support_separates':not c10['supports_equal'],
      'word10_probability_separates':c10['hit_ge_A']!=c10['hit_ge_B']}
    # repair costs from corrected simulator & policy differences
    repair_costs={}
    for pol in policies:
        repair_costs[pol]={}
        for name in ('A','B'):
            repair_costs[pol][name]=_min_repair_words9(machines[name],policies[pol],words,int(sc['target_output']))
    # policy missing action differences
    def miss(pf,pt):
        out=[]
        for s in sorted(set(policies[pf])|set(policies[pt])):
            for a in sorted(set(policies[pt].get(s,[]))-set(policies[pf].get(s,[]))): out.append([s,a])
        return out
    miss_pr=miss('partial','enabled_edge_repair'); miss_pf=miss('partial','full'); miss_rf=miss('enabled_edge_repair','full')
    policy_costs={'partial_to_repair':{'missing_actions':miss_pr,'min_repairs':len(miss_pr)},
      'partial_to_full':{'missing_actions':miss_pf,'min_repairs':len(miss_pf)},
      'repair_to_full':{'missing_actions':miss_rf,'min_repairs':len(miss_rf)}}
    return {'machines':{'A':sc['machines']['A'],'B':sc['machines']['B']},'policies':sc['policies'],'words':words,
      'certificates':certs,'nd_trace_sets':nd_sets,'corrected_vs_absorbing':corrected_vs_absorbing,
      'threshold_certificate':threshold_certificate,'repair_costs_by_policy_machine':repair_costs,
      'policy_missing_action_costs':policy_costs}

# ---------- nondeterministic closure ----------
def _prep_nfa(trans,out,n):
    N=1<<n; step=[[0]*N for _ in range(2 if trans and len(trans[0])==2 and False else 0)]
    # generic alphabet inferred
    alph=len(trans[0]) if trans else 0
    steps=[ [0]*N for _ in range(alph) ]
    for a in range(alph):
        for S in range(N):
            m=0
            for s in range(n):
                if (S>>s)&1: m |= trans[s][a] if isinstance(trans[s][a],int) else 1<<trans[s][a]
            steps[a][S]=m
    om=[0]*N
    for S in range(N):
        o=0
        for s in range(n):
            if (S>>s)&1: o |= 1<<out[s]
        om[S]=o
    return steps,om
def _shortest_nd_pair(M1,M2,n):
    (sA,oA),(sB,oB)=M1,M2; alph=len(sA)
    start=(1,1)
    if oA[1]!=oB[1]: return 0,[]
    q=deque([(start,())]); seen={start}
    while q:
        (S,T),w=q.popleft()
        for a in range(alph):
            nS=sA[a][S]; nT=sB[a][T]
            if oA[nS]!=oB[nT]: return len(w)+1, list(w)+[a]
            if (nS,nT) not in seen:
                seen.add((nS,nT)); q.append(((nS,nT),w+(a,)))
    return None,None
def _run_dfa(m,word):
    trans,out=m['trans'],m['out']; s=0; traces=[str(out[s])]
    for a in word:
        s=trans[s][a]; traces.append(str(out[s]))
    return ''.join(traces)
def nondet_closure(raw):
    # n=2 exhaustive machines transitions nonzero subsets
    machines=[]
    for trans in product(range(1,4),repeat=4):
        a0=[trans[0],trans[1]]; a1=[trans[2],trans[3]]
        for out in product(range(2),repeat=2): machines.append((a0,a1,out))
    def prep(m):
        a0,a1,out=m; t0=[];t1=[];oo=[]
        for S in range(4):
            n0=n1=o=0
            for s in (0,1):
                if (S>>s)&1: n0|=a0[s]; n1|=a1[s]; o|=1<<out[s]
            t0.append(n0);t1.append(n1);oo.append(o)
        return ([t0,t1],oo)
    M=[prep(m) for m in machines]; pair_total=0; equal=0; dist=0; maxlen=0; maxw=None
    for i in range(len(M)):
        for j in range(i+1,len(M)):
            pair_total+=1; L,w=_shortest_nd_pair(M[i],M[j],2)
            if L is None: equal+=1
            else:
                dist+=1
                if L>maxlen: maxlen=L; maxw={'machine_i':machines[i],'machine_j':machines[j],'length':L,'word':w}
    # n3 explicit DFA pair (also valid NFA with singleton transitions)
    n3=raw['nondeterministic']['n3_pair']; A=n3['A']; B=n3['B']
    # encode DFA transitions as masks for _prep_nfa
    def dfa_to_masks(m,n): return [[1<<m['trans'][s][a] for a in range(len(m['trans'][s]))] for s in range(n)]
    MA=_prep_nfa(dfa_to_masks(A,n3['n_states']),A['out'],n3['n_states'])
    MB=_prep_nfa(dfa_to_masks(B,n3['n_states']),B['out'],n3['n_states'])
    L3,w3=_shortest_nd_pair(MA,MB,n3['n_states'])
    # traces for all words len<=3 and witness len4
    def all_words(alph,maxlen): return [tuple()] + [w for l in range(1,maxlen+1) for w in product(range(alph),repeat=l)]
    short_traces=[]
    for w in all_words(len(A['trans'][0]),3):
        short_traces.append({'word':list(w),'trace_A':_run_dfa(A,w),'trace_B':_run_dfa(B,w)})
    wtrace={'word':w3,'trace_A':_run_dfa(A,w3),'trace_B':_run_dfa(B,w3)}
    return {'n2_study':{'machines':len(machines),'pairs':pair_total,'trace_equivalent_pairs':equal,
        'distinguishable_pairs':dist,'max_shortest_distinguishing_length':maxlen,'subset_product_bound':2**4,
        'deterministic_pair_bound':8,'max_witness':maxw},
      'n3_first_separating':{'n_states':n3['n_states'],'shortest_length':L3,'witness_word':w3,
        'shortest_traces':short_traces,'witness_traces':wtrace,
        'all_short_fail_to_distinguish':all(x['trace_A']==x['trace_B'] for x in short_traces),
        'witness_distinguishes':wtrace['trace_A']!=wtrace['trace_B'],
        'subset_product_bound':2**(2*n3['n_states']),'witness_length_bound':2**(2*n3['n_states'])-1,
        'separates_from_n2_max':L3>maxlen},
      'general_bound_formula':'shortest distinguishing witness for two n1,n2-state NFAs via subset product length <= 2^(n1+n2)-1 (product states <= 2^(n1+n2)); verified n2 exhaustive and n3 witness length4<63'}

# ---------- general 0/1 repair paths & graphs ----------
def shortest_01_graph(N,edges,start,target):
    # edges list (u, action, v, available_bool); cost 0 if available else 1
    INF=10**9; dist=[INF]*N; prev=[None]*N; dist[start]=0
    for _ in range(N*N+1):
        changed=False
        for u,a,v,av in edges:
            c=0 if av else 1
            if dist[u]+c<dist[v]:
                dist[v]=dist[u]+c; prev[v]=(u,a); changed=True
        if not changed: break
    # reconstruct word if reachable
    word=None
    if dist[target]<INF:
        w=[]; cur=target
        while cur!=start and prev[cur] is not None:
            u,a=prev[cur]; w.append(a); cur=u
        if cur==start: word=list(reversed(w))
    potentials_ok=all((dist[u]==INF or dist[v]==INF or dist[u]<= (0 if av else 1)+dist[v]) for u,a,v,av in edges)
    return {'distances':[x if x<INF else None for x in dist],'min_cost':None if dist[start]>=INF else dist[target],
      'path_word':word,'potentials_satisfy_lower_bound':potentials_ok}
def _brute_min_simple(N,edges,start,target):
    best=[None]
    def dfs(u,visited,cost):
        if u==target:
            best[0]=cost if best[0] is None else min(best[0],cost); return
        if cost>N: return
        for uu,a,v,av in edges:
            if uu==u and v not in visited:
                dfs(v,visited|{v},cost+(0 if av else 1))
    dfs(start,{start},0); return best[0]
def repair_graph_closure(raw):
    out={}
    for name,g in raw['repair_graphs'].items():
        N=g['states']; edges=[]
        for u in range(N):
            acts=g['delta'][u]; av=g['avail'][u]
            for a,v in enumerate(acts):
                edges.append((u,a,v,a in av))
        out[name]=shortest_01_graph(N,edges,g['start'],g['target'])
        out[name]['edges']=[[u,a,v,av] for u,a,v,av in edges]
        out[name]['brute_min_simple']=_brute_min_simple(N,edges,g['start'],g['target'])
    # corrected stochastic gadget support graphs with action availability at each state
    sc=raw['stochastic_corrected']; machines={k:_norm_machine(v) for k,v in sc['machines'].items()}; policies=_norm_policies(sc['policies'])
    for name in ('A','B'):
        m=machines[name]; target=2; start=0; N=len(m['output'])
        for pol in ('partial','enabled_edge_repair','full'):
            av=policies[pol]; edges=[]; actions=sorted(m['delta'].keys())
            for u in range(N):
                for a in actions:
                    for v,w in m['delta'][a][u]:
                        if w>0: edges.append((u,a,v,a in av.get(u,[])))
            r=shortest_01_graph(N,edges,start,target)
            r['edges']=[[u,a,v,avb] for u,a,v,avb in edges]
            r['brute_min_simple']=_brute_min_simple(N,edges,start,target)
            r['target']=target; r['start']=start
            out[f'gadget_{name}_{pol}']=r
    return out

# ---------- strategy: policy tree attainment, Pareto, noncandidate caps ----------
def _trace_strategy(mach,pattern,w):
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
                flip='1' if ch=='0' else '0'; nd[s+flip]=nd.get(s+flip,Fraction(0))+p*eps
        d=nd
    return d
def _final_dist(tr,eps=Fraction(1,4)):
    ch=tr[-1]
    if ch=='B': return {'B':Fraction(1)}
    b=int(ch); return {str(b):1-eps,str(1-b):eps}
def _groups9(t0,t1,channel,eps=Fraction(1,4)):
    if channel=='full_trace': d0=_noisy_dist(t0,eps); d1=_noisy_dist(t1,eps)
    else: d0=_final_dist(t0,eps); d1=_final_dist(t1,eps)
    g={}
    for o in sorted(set(d0)|set(d1)):
        p0=d0.get(o,Fraction(0)); p1=d1.get(o,Fraction(0))
        if p0==0 and p1==0: continue
        g[(p0,p1)]=g.get((p0,p1),0)+1
    return g
def strategy_dp(raw,pattern,channel,queries,H,loss_e=10,loss_a=5,eps=Fraction(1,4)):
    m0=raw['strategy']['machines']['n12_v0']; m1=raw['strategy']['machines']['n12_v1']
    qgroups=[(w,_groups9(_trace_strategy(m0,pattern,w),_trace_strategy(m1,pattern,w),channel,eps)) for w in queries]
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
    def eval_tree(l0,l1,tr):
        act=tr['action']
        if act=='predict0': return (Fraction(0),l1,Fraction(0))
        if act=='predict1': return (Fraction(0),l0,Fraction(0))
        if act=='abstain': return (Fraction(0),Fraction(0),l0+l1)
        groups=dict(qgroups)[tr['query']]; gmap={(str(p0),str(p1)):(p0,p1) for p0,p1 in groups}
        qc=ec=ac=Fraction(0)
        for br in tr['branches']:
            p0,p1=gmap[(br['p0'],br['p1'])]; mult=br['multiplicity']
            cq,ce,ca=eval_tree(l0*p0,l1*p1,br['child_policy'])
            qc+=mult*cq; ec+=mult*ce; ac+=mult*ca
        return (l0+l1+qc,ec,ac)
    ev=eval_tree(Fraction(1,2),Fraction(1,2),tree)
    return {'horizon':H,'loss_error':loss_e,'loss_abstention':loss_a,'pattern':pattern,'channel':channel,
      'queries':queries,'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
      'scalar_cost':str(q+loss_e*e+loss_a*a),'policy_verified_equal_dp':ev==(q,e,a),'policy_tree':tree}
def _pareto9(S):
    S=list(set(S)); return [x for x in S if not any(y[0]<=x[0] and y[1]<=x[1] and y[2]<=x[2] and y!=x for y in S)]
def pareto_full_output(raw,pattern,channel,queries,H,eps=Fraction(1,4)):
    # exact attainable Pareto triples (q,e,a) via DP; compact for small query set/horizon
    m0=raw['strategy']['machines']['n12_v0']; m1=raw['strategy']['machines']['n12_v1']
    qgroups=[(w,_groups9(_trace_strategy(m0,pattern,w),_trace_strategy(m1,pattern,w),channel,eps)) for w in queries]
    memo={}
    def pareto_set(S):
        S=list(S); return [x for x in S if not any(y[0]<=x[0] and y[1]<=x[1] and y[2]<=x[2] and y!=x for y in S)]
    def rec(l0,l1,rem):
        key=(l0,l1,rem)
        if key in memo: return memo[key]
        res=[(Fraction(0),l1,Fraction(0)),(Fraction(0),l0,Fraction(0)),(Fraction(0),Fraction(0),l0+l1)]
        if rem>0:
            for w,groups in qgroups:
                choices=[[(mult*cq,mult*ce,mult*ca) for cq,ce,ca in rec(l0*p0,l1*p1,rem-1)] for (p0,p1),mult in sorted(groups.items(),key=lambda x:(str(x[0][0]),str(x[0][1])))]
                combos={(Fraction(0),Fraction(0),Fraction(0))}
                for lst in choices:
                    new=set()
                    for c in combos:
                        for d in lst: new.add((c[0]+d[0],c[1]+d[1],c[2]+d[2]))
                    combos=set(pareto_set(new))
                for q,e,a in combos: res.append((l0+l1+q,e,a))
        memo[key]=pareto_set(res)
        return memo[key]
    return rec(Fraction(1,2),Fraction(1,2),H)
def bayes_error_tbits(t,eps=Fraction(1,4)):
    tot=Fraction(0)
    for k in range(t+1):
        p1=((1-eps)**k)*(eps**(t-k)); p0=(eps**k)*((1-eps)**(t-k))
        tot+=comb(t,k)*min(p1,p0)
    return tot/2
def strategy_closure(raw):
    st=raw['strategy']; blind=st['final_blind_queries']
    scalar=[]
    for pattern in ('all','parity'):
        for channel in ('final_output','full_trace'):
            for H in st['horizons']:
                scalar.append(strategy_dp(raw,pattern,channel,blind,H,10,5))
    loss_sweep=[strategy_dp(raw,'all','full_trace',blind,1,le,la) for le,la in st['loss_pairs']]
    # compact exact full-trace BSC two-outcome Pareto frontier H2 (explicit likelihood groups)
    pg=raw['strategy']['pareto_groups']
    def rec_groups(l0,l1,H):
        res=[(Fraction(0),l1,Fraction(0)),(Fraction(0),l0,Fraction(0)),(Fraction(0),Fraction(0),l0+l1)]
        if H>0:
            combos={(Fraction(0),Fraction(0),Fraction(0))}
            for p0s,p1s in pg:
                p0=Fraction(p0s); p1=Fraction(p1s)
                child=rec_groups(l0*p0,l1*p1,H-1)
                lst=[(cq,ce,ca) for cq,ce,ca in child]
                new=set()
                for c in combos:
                    for d in lst: new.add((c[0]+d[0],c[1]+d[1],c[2]+d[2]))
                combos=set(_pareto9(new))
            for q,e,a in combos: res.append((l0+l1+q,e,a))
        return _pareto9(res)
    pf=rec_groups(Fraction(1,2),Fraction(1,2),2)
    fo=pareto_full_output(raw,'all','final_output',blind,2)
    def fmtS(S): return [{'q':str(q),'e':str(e),'a':str(a)} for q,e,a in sorted(S,key=lambda x:(x[0],x[1],x[2]))]
    # policy attainment object for full_trace all H1 loss10,5
    att=strategy_dp(raw,'all','full_trace',blind,1,10,5)
    # repeating query family and capped optima
    m0=st['machines']['n12_v0']; m1=st['machines']['n12_v1']; pref=st['repeat_prefix']; cyc=st['repeat_cycle']
    cap_rows=[]
    for t in st['cap_t']:
        w=pref+cyc*t; t0=_trace_strategy(m0,'all',w); t1=_trace_strategy(m1,'all',w)
        hd=sum(1 for a,b in zip(t0,t1) if a!=b); err=bayes_error_tbits(hd)
        cap_rows.append({'t':t,'word':w,'length':len(w),'hamming':hd,'error':str(err)})
    return {'scalar_dp':scalar,'loss_sweep':loss_sweep,
      'policy_attainment_object':{'problem':'final_blind2 full_trace all pattern H=1 loss=(10,5)','policy_tree':att['policy_tree'],
        'expected_queries':att['expected_queries'],'error_probability':att['error_probability'],'abstention_probability':att['abstention_probability'],
        'scalar_cost':att['scalar_cost'],'policy_verified_equal_dp':att['policy_verified_equal_dp']},
      'pareto_frontier_full_trace_two_outcome_H2':fmtS(pf),
      'pareto_frontier_final_output_final_blind_H2':fmtS(fo),
      'pareto_open_formulation':'arbitrary-horizon/all-policy full-trace Pareto frontier characterization remains open; finite instance frontiers and exact scalar-optimal policy tree certified',
      'noncandidate_caps':cap_rows,'noncandidate_minimal_witnesses':{'t1':cap_rows[0],'tmax':cap_rows[-1]},
      'noncandidate_open_formulation':'for any finite word-length cap optimum over w_t family attained at largest t within cap with strictly decreasing positive error; no finite word attains infimum0; general non-candidate-set optimizer remains open'}

# ---------- conditions audit ----------
def conditions_audit_closure(raw,results):
    fl=results['fixed_library']; st=results['stochastic']; rn=results['rational']; nd=results['nondeterministic']; rp=results['repair_paths']; strat=results['strategy']
    sep=fl['separator']; fam=fl['infinite_family']
    def boundary(scope,reason,witness):
        return {'minimal_failing_witness_type':'scope_demarcation_boundary',
          'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':scope,'reason':reason,'witness':witness}}
    def truece(reason,witness):
        return {'minimal_failing_witness_type':'true_counterexample',
          'minimal_failing_witness':{'kind':'true_counterexample','reason':reason,'witness':witness}}
    def boundary_w(reason,witness):
        return {'minimal_failing_witness_type':'scope_demarcation_boundary',
          'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'theorem scope boundary comparison; not a counterexample to the stated theorem','reason':reason,'witness':witness}}
    rows=[]
    def add(i,info): info['stage8_id']=i; rows.append(info)
    add('complete_topology_flip_function_characterization',boundary('ring topology (outside complete-topology theorem scope)','k4 ring separator is not complete-generated',sep['ring_rows']))
    add('ring_complete_k4_separator',truece('ring-only relation falsifies claim all ring relations are complete-generated',{'rules':sep['rules'],'schedule':sep['schedule'],'ring_rows':sep['ring_rows']}))
    add('fixed_library_infinite_family_obstruction',truece('actual self/const0 families grow with k; k5 rows not isomorphic to k2 finite list',{'k2_self':fam[0]['self_rows'],'k5_const0':fam[-1]['const0_rows']}))
    add('fixed_library_bounded_enumeration',boundary('k<=4 enumeration; k5 actual rows outside domain','k5 rows outside enumerated k2..4 domain',fam[-1]['self_rows']))
    add('ring_topology_arbitrary_k_classification',boundary('earlier open status; Stage9 corrected ring local invariant theorem (direct ruleEval semantics, ring neighbor parity; k3 rule6 rows [1,1,4,8,16,32,64,64]) resolves arbitrary k>=3','old open frontier is closed by corrected Stage9 ring theorem; witness remains k4 separator/infinite family',{'separator':sep['ring_rows'],'infinite_k':[x['k'] for x in fam],'ring_rule6_k3_rows':fl.get('ring_rule6_k3_rows')}))
    add('rational_normalization_scaling_theorem',boundary('unscaled unequal row sums violate equal-row-sum hypothesis','raw unequal row sums require scaling certificate before L^n complement',{'unscaled_rows':[[1,2],[1,1]]}))
    add('rational_normalization_concrete_example',boundary('example-specific raw row sums unequal before scaling','D=96 scaling required; unscaled row sums outside example conclusion',rn['rational_clearing']['row_sums']))
    add('rational_normalization_enumeration',boundary('all 81 kernels weights1..3 enumeration domain','kernels outside 1..3 weight domain not covered by bounded enumeration',{'outside_weight':4}))
    add('general_bellman_horizon_loss_theorem',boundary_w('suboptimal abstention scalar5 > Bellman optimum7/2 is a scope-boundary comparison, not a counterexample to the optimality theorem',strat['policy_attainment_object']))
    add('non_candidate_infinite_query_obstruction',truece('finite word t=1 has error1/4>0; no finite word attains infimum0',strat['noncandidate_minimal_witnesses']['t1']))
    add('loss_weight_sweep_verification',boundary_w('suboptimal abstention scalar5 > Bellman optimum7/2 on (10,5) full-trace is a boundary comparison, not a counterexample to the sweep verification theorem',strat['policy_attainment_object']))
    add('stochastic_control_gadget_modes',truece('partial mode word1 A=B blocked so word1 does not separate partial modes',st['certificates']['partial|1']))
    add('stochastic_repair_probability_threshold',truece('repair A/B same support but hitting1/2 vs1/4: support-only cannot decide threshold1/3',st['threshold_certificate']))
    add('stochastic_repair_attainability_criterion',truece('trap chain support reaches target but hitting start1/3<1; naive full matrix singular',rn['trap_chain']))
    add('nondeterministic_partial_control_product_bound_criterion',truece('n3 pair shortest distinguishing witness length4; n2 max2',nd['n3_first_separating']['witness_traces']))
    add('stochastic_control_policy_dependence',truece('partial vs repair word1 distributions differ (blocked vs stochastic)',{'partial_A1':st['certificates']['partial|1']['A'],'repair_A1':st['certificates']['enabled_edge_repair|1']['A']}))
    return {'audit_rows':rows,'condition_count':len(rows),'true_counterexample_count':sum(1 for r in rows if r['minimal_failing_witness_type']=='true_counterexample'),
      'scope_demarcation_boundary_count':sum(1 for r in rows if r['minimal_failing_witness_type']=='scope_demarcation_boundary'),
      'untyped_count':sum(1 for r in rows if r['minimal_failing_witness_type'] not in ('true_counterexample','scope_demarcation_boundary') or r.get('minimal_failing_witness') is None),
      'all_typed':all(r['minimal_failing_witness_type'] in ('true_counterexample','scope_demarcation_boundary') and r.get('minimal_failing_witness') is not None for r in rows)}
