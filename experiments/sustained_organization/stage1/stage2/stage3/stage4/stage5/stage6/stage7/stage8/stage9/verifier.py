from __future__ import annotations
import copy, hashlib, json, re
from pathlib import Path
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

ROOT=Path(__file__).resolve().parents[11]
DATA_DIR=Path(__file__).resolve().parent/'data'
BASELINE='51d35a5f'
_EXPECTED_SCOPE9='Stage-9 closure: ring-topology arbitrary-k local characterization and complete-topology relation invariant independent of flip definitions; corrected multi-symbol stochastic simulator and derived traces/TV/threshold/repair costs; generalized rational restricted-reachability linear criterion with singular naive counterexample; arbitrary-n nondeterministic subset-product bound with n3 first separating instance; general 0/1 repair path potential criterion; policy-tree attainment for arbitrary finite-horizon scalar loss; bounded full-trace Pareto and non-candidate query formulations; Stage8 conditions scope-typing audit; no physics/agency claims'
def build_conditions(r):
    fl=r['fixed_library']; rn=r['rational']; st=r['stochastic']; nd=r['nondeterministic']; rp=r['repair_paths']; sg=r['strategy']; au=r['conditions_audit']
    sep=fl['separator']; fam=fl['infinite_family']; trap=rn['trap_chain']; corr=st['corrected_vs_absorbing']; thr=st['threshold_certificate']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'complete_topology_invariant_characterization','category':'fixed_library_async','status':'theorem',
      'scope':'arbitrary finite k, complete topology fixed 8-rule library; relation-level parity/local-table invariant independent of raw flip definitions',
      'statement':'Complete-topology generated relations are exactly relations admitting a nonempty schedule and permitted local flip functions F_i(s_i,totalParity) from the 8-function table with all edges self/single-bit and self-loop iff an enabled site holds; Lean proves iff for arbitrary k (stage9_complete_topology_invariant_characterization).',
      'lean_theorems':['stage9_complete_topology_invariant_characterization'],
      'minimal_satisfying_witness':{'k':2,'rules':[0,0],'schedule':[1,0],'relation':list(async_rows('complete',2,[0,0],[1,0]))},
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'ring topology','witness':sep['ring_rows'],'reason':'k4 ring separator violates complete parity invariant'}})
    add({'id':'ring_topology_local_characterization','category':'fixed_library_async','status':'theorem',
      'scope':'arbitrary finite k>=3 in Lean; k2 checked by exhaustive finite list; fixed 8-rule ring library all nonempty schedules',
      'statement':'Ring-topology generated relations are characterized for arbitrary k>=3 by local 3-cell neighborhood invariance: Stage-2 ring semantics applies ruleEval(r_i,x_i,neighborParity) directly (neighborParity=x_{i-1} xor x_{i+1}); flip edge at site i depends only on (x_i,neighborParity) and its truth table belongs to the ring-permitted 8-function table (including r6=s&&!p truth table [0,0,1,0], not the complete-topology self&&p table), with self-loop/schedule consistency; equivalently local parity-class constancy plus ring allowed table (Lean stage9_ring_topology_local_characterization and stage9_ring_local_parity_invariance). Witness k3 rules[6,0,0] schedule[1,0,0] rows [1,1,4,8,16,32,64,64] has flip table [0,0,1,0], allowed_ring=true, allowed_complete=false.',
      'lean_theorems':['stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance'],
      'counts':fl['relation_counts'],'all_ring_local_parity_invariant':fl['all_ring_local_parity_invariant'],
      'ring_allowed_tables':fl['ring_allowed_tables'],'complete_allowed_tables':fl['complete_allowed_tables'],
      'ring_rule6_k3_rows':fl['ring_rule6_k3_rows'],'ring_rule6_flip_table':fl['ring_rule6_flip_table'],
      'ring_rule6_allowed_ring':fl['ring_rule6_allowed_ring'],'ring_rule6_allowed_complete':fl['ring_rule6_allowed_complete'],
      'k5_sample_checked':fl['k5_sample_checked'],'k5_sample_parity_invariant':fl['k5_sample_parity_invariant'],
      'minimal_satisfying_witness':{'k':3,'rules':[2,2,2],'schedule':[1,1,1],'rows':list(async_rows('ring',3,[2,2,2],[1,1,1]))},
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'k=2 special-neighbor convention outside k>=3 local xor theorem','witness':list(async_rows('ring',2,[2,2],[1,1]))}})
    add({'id':'fixed_library_minimal_separator_and_infinite_witnesses','category':'fixed_library_async','status':'counterexample',
      'scope':'k4 ring-only separator; all-self/const0 family k2..5',
      'statement':'Minimal ring/complete separation is k=4 (k2/k3 equal), separator rules[7,6,0,0] schedule[1,1,0,0] rows derived; complete parity invariant false, ring local invariant true; infinite self/const0 families have actual rows k2..5 with nonloop const0 edges 4/12/32/80.',
      'separator':sep,'infinite_family':fam,
      'minimal_satisfying_witness':{'separator':sep['ring_rows'],'k2_self':fam[0]['self_rows']},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','separator_rows':sep['ring_rows'],'reason':'ring-only relation is not complete-generated'}})
    add({'id':'absorbing_simulator_refutation_word10','category':'corrected_stochastic','status':'counterexample',
      'scope':'corrected raw multi-symbol A/B stochastic gadget; word 10 under enabled_edge_repair; old Stage8 absorbing simulator comparison',
      'statement':'Old absorbing simulator entered stage9 auditor scope limitation; corrected simulator reproduces raw delta for state2 B action0->1. Word10 repair distributions: A {000:1/2,011:1/2}, corrected B {000:3/4,010:1/4} TV1/2; old B {000:3/4,011:1/4} TV1/4.',
      'corrected_vs_absorbing':corr,'lean_theorems':['stage9_corrected_multisymbol_word10_distribution'],
      'minimal_satisfying_witness':{'word':'10','corrected':corr},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','old_B':corr['B_old_absorbing'],'corrected_B':corr['B_corrected'],'reason':'old absorbing model misses raw transition B state2 action0->1'}})
    add({'id':'corrected_multisymbol_stochastic_certificates','category':'corrected_stochastic','status':'theorem',
      'scope':'all words length1..2 over actions {0,1,2} (12 words), three availability policies, A/B; exact Fraction distributions, TV, hitting threshold, support words, repair costs',
      'statement':'Corrected multi-symbol simulator derives all 36 policy/word exact rational trace distributions, TV values, target hitting probabilities, support trace sets and repair costs; word1 repair support same {00,01} hits1/2 vs1/4 support-only fails threshold1/3; words10/20/21/22 corrected B dynamics generate TV1/2/1 etc from raw transitions.',
      'corrected_summary':{'word1_tv':st['certificates']['enabled_edge_repair|1']['tv'],'word1_supports_equal':st['certificates']['enabled_edge_repair|1']['supports_equal'],
        'word1_hitting':{'A':st['certificates']['enabled_edge_repair|1']['hitting_A'],'B':st['certificates']['enabled_edge_repair|1']['hitting_B']},
        'word10':corr,'threshold_certificate':thr,'repair_costs_by_policy_machine':st['repair_costs_by_policy_machine'],
        'policy_missing_action_costs':st['policy_missing_action_costs'],'word_count':len(st['words'])},
      'lean_theorems':['stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs'],
      'minimal_satisfying_witness':st['certificates']['enabled_edge_repair|1'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'partial policy blocked trace cannot reach threshold target in word1/word2','witness':st['certificates']['partial|1']}})
    add({'id':'generalized_stochastic_repair_linear_criterion','category':'generalized_criteria','status':'theorem',
      'scope':'finite rational kernels with target reachability; restricted backward-reachable B linear system; exact harmonic + path certificates',
      'statement':'For finite rational P, let B be states with positive-probability support path to target T; hitting probability is 0 outside B and unique solution of (I-Q_BB)h=b on B\\T with h=1 on T. Trap chain base h0=1/3, h1=0,h2=2/3,h3=1; repaired edge1->3 gives h0=1; threshold2/3 separates; support-only p=1 fails despite support reach.',
      'rational_certificate':trap,'repair_clearing':rn['rational_clearing'],
      'lean_theorems':['stage9_trap_chain_harmonic_certificate'],
      'minimal_satisfying_witness':trap['repaired'],'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','support_only_p1_failure':trap['support_only_threshold_refutation']}})
    add({'id':'naive_full_linear_system_counterexample','category':'generalized_criteria','status':'counterexample',
      'scope':'trap chain 4-state rational kernel; naive solve on all non-target states ignoring support B',
      'statement':'Naive full non-target matrix I-Q is singular with exact determinant 0 (state1 closed trap row zero), so unrestricted linear solve fails despite unique hitting probabilities on reachable-to-target component B={0,2,3}.',
      'naive_full_matrix':trap['naive_full_matrix'],'naive_full_determinant':trap['naive_full_determinant'],'naive_singular':trap['naive_full_singular'],
      'minimal_satisfying_witness':trap['base'],'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','matrix':trap['naive_full_matrix'],'determinant':trap['naive_full_determinant'],'reason':'singular when closed trap state included'}})
    add({'id':'general_nondeterministic_product_bound','category':'generalized_criteria','status':'theorem',
      'scope':'arbitrary n1,n2 finite nondeterministic output machines and arbitrary output type γ (including 2-bit masks/Nat); subset product states <=2^(n1+n2); shortest witness <=2^(n1+n2)-1',
      'statement':'For two n1,n2-state NFAs under union subset transitions and arbitrary decidable-equality-free output type γ (covers 2-bit masks/Nat), trace-inequivalent pairs admit a distinguishing word of length at most 2^(n1+n2)-1; Lean proves finite-type prefix pigeonhole theorem and subset corollary; n=2 exhaustive 324 machines/52,326 pairs max2<15; n=3 pair length4<63.',
      'lean_theorems':['stage9_nondeterministic_product_bound'],
      'n2_study':nd['n2_study'],'n3_first_separating':nd['n3_first_separating'],'formula':nd['general_bound_formula'],
      'minimal_satisfying_witness':nd['n2_study']['max_witness'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'n=1 pairs covered by theorem bound; not enumerated here','witness':{'word':[0,1,0,1],'traces':nd['n3_first_separating']['witness_traces']}}})
    add({'id':'nondeterministic_first_separating_instance_n3','category':'generalized_criteria','status':'counterexample',
      'scope':'explicit n=3 DFA-encoded-as-NFA pair; all shorter words checked',
      'statement':'First state-count separating instance: n=3 pair shortest distinguishing word length4, whereas exhaustive n=2 max is2; witness word [0,1,0,1] traces 00100 vs00101; bound 2^6-1=63.',
      'instance':nd['n3_first_separating'],
      'minimal_satisfying_witness':nd['n3_first_separating']['witness_traces'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':nd['n3_first_separating']['witness_traces'],'reason':'distinguishes at length4>n2 max2'}})
    add({'id':'general_zero_one_repair_path_criterion','category':'generalized_criteria','status':'theorem',
      'scope':'finite directed availability graphs with 0/1 unavailable-edge costs; Dijkstra/dual potential certificate; corrected gadget and greedy counterexample',
      'statement':'Minimum unavailable-edge repair cost equals shortest 0/1 path cost. Lean proves potential lower bound (pot(u)<=c+pot(v), pot(target)=0 => any valid path cost>=pot(start)) and exact optimum theorem stage9_potential_path_exact_optimum: any valid path attaining pot(start) is optimal. Greedy edge-count counterexample minimal3 states direct unavailable cost1 vs length2 cost0; corrected gadget A/B partial min repairs1; pair missing-action costs 1/2/1.',
      'repair_graphs':rp,'lean_theorems':['stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness'],
      'minimal_satisfying_witness':rp['greedy_counterexample'],
      'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','greedy_shortest_edge_path':'direct action0 cost1 vs path [1,0] cost0','witness':rp['greedy_counterexample']}})
    add({'id':'policy_attainment_arbitrary_loss','category':'strategy_policy','status':'theorem',
      'scope':'arbitrary finite horizon H, Nat state actions list, terminal stopCost, branch-weight denominator D; labeled DAG policy tree evaluator',
      'statement':'Lean defines finite policy tree evaluator and proves every Bellman optimum is attained by a valid policy tree (stage9_policy_tree_attained) and every valid tree cost >= BellmanV8; thus arbitrary finite-horizon scalar loss weights have an exact optimal policy object. Python full-trace H1 loss(10,5) policy tree value 7/2 with q1,e1/4,a0 verified equal DP.',
      'policy_attainment_object':sg['policy_attainment_object'],'scalar_dp':sg['scalar_dp'],'loss_sweep':sg['loss_sweep'],
      'lean_theorems':['stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal'],
      'minimal_satisfying_witness':sg['policy_attainment_object'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','suboptimal_policy':'abstain H1 scalar5 > optimal7/2','witness':{'scalar_cost':'5','optimal':'7/2'}}})
    add({'id':'full_trace_pareto_bounded_open','category':'strategy_policy','status':'open',
      'scope':'exact finite two-outcome BSC H2 Pareto frontier and final-output final-blind H2 frontier; arbitrary horizon/policy full-trace Pareto open',
      'statement':'Exact two-outcome full-trace BSC H2 Pareto frontier has 7 unique points and final-output final-blind H2 frontier 23 points; arbitrary-horizon arbitrary-loss full-trace Pareto characterization remains open (policy-attainment theorem gives scalarized existence but not all Pareto extreme points).',
      'pareto_frontier_full_trace_two_outcome_H2':sg['pareto_frontier_full_trace_two_outcome_H2'],
      'pareto_frontier_final_output_final_blind_H2':sg['pareto_frontier_final_output_final_blind_H2'],
      'open_formulation':sg['pareto_open_formulation'],
      'minimal_satisfying_witness':sg['pareto_frontier_full_trace_two_outcome_H2'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'infinite-horizon arbitrary-loss frontier beyond finite H2 instances','witness':sg['pareto_frontier_full_trace_two_outcome_H2'][-1]}})
    add({'id':'noncandidate_query_bounded_open','category':'strategy_policy','status':'open',
      'scope':'repeating word family w_t=100(00111)^t; caps odd t=1..13 exact Bayes errors; no finite minimizer at infimum0',
      'statement':'Bound cap formulation: for cap odd t in 1..13, exact Bayes error decreases strictly to 407521/16777216 at t=13; no finite word attains infimum0 (Stage8 family) and general non-candidate optimizer remains open. Minimal witnesses t=1 error1/4 and t=13 error407521/16777216.',
      'caps':sg['noncandidate_caps'],'open_formulation':sg['noncandidate_open_formulation'],
      'minimal_satisfying_witness':sg['noncandidate_caps'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','t1':sg['noncandidate_caps'][0],'t13':sg['noncandidate_caps'][-1]}})
    add({'id':'conditions_table_scope_audit','category':'audit','status':'theorem',
      'scope':'all 16 Stage8 conditions audited; every minimal_failing_witness typed true_counterexample or scope_demarcation_boundary',
      'statement':f'All 16 Stage8 conditions have an audited minimal_failing_witness type and witness: {au["true_counterexample_count"]} true_counterexample and {au["scope_demarcation_boundary_count"]} scope_demarcation_boundary, {au["untyped_count"]} untyped; theorem-scope boundary comparisons (e.g. suboptimal abstention scalar) are typed boundary, not counterexample; typings and witnesses recomputed/verified and covered by tamper probes.',
      'audit':au,
      'lean_theorems':['stage9_conditions_audit_witness'],
      'minimal_satisfying_witness':au['audit_rows'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':[r for r in au['audit_rows'] if r['minimal_failing_witness_type']=='true_counterexample'][0]}})
    return conds


def build_results9():
    raw=raw_stage9(); R={'fixed_library':fixed_library_closure(raw),'rational':rational_closure(raw),
      'stochastic':stochastic_closure(raw),'nondeterministic':nondet_closure(raw),
      'repair_paths':repair_graph_closure(raw),'strategy':strategy_closure(raw)}
    R['conditions_audit']=conditions_audit_closure(raw,R)
    conds=build_conditions(R); cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    fl=R['fixed_library']; rn=R['rational']; st=R['stochastic']; nd=R['nondeterministic']; rp=R['repair_paths']; sg=R['strategy']; au=R['conditions_audit']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'fixed_library_relation_counts':fl['relation_counts'],'fixed_library_ring_only_k4':fl['ring_only_k4'],
      'fixed_library_k4_intersection':fl['k4_intersection'],'fixed_library_separator_rows':fl['separator']['ring_rows'],
      'fixed_library_separator_complete_invariant_holds':fl['separator']['complete_parity_invariant_holds'],
      'fixed_library_separator_ring_invariant_holds':fl['separator']['ring_local_invariant_holds'],
      'fixed_library_all_ring_invariant':fl['all_ring_local_parity_invariant'],'fixed_library_all_complete_invariant':fl['all_complete_parity_invariant'],
      'fixed_library_infinite_family_edges':{str(x['k']):x['const0_nonloop_edges'] for x in fl['infinite_family']},
      'fixed_library_k5_sample_checked':fl['k5_sample_checked'],'fixed_library_k5_parity_ok':fl['k5_sample_parity_invariant'],
      'fixed_library_ring_allowed_tables':fl['ring_allowed_tables'],'fixed_library_complete_allowed_tables':fl['complete_allowed_tables'],
      'fixed_library_ring_rule6_k3_rows':fl['ring_rule6_k3_rows'],'fixed_library_ring_rule6_flip_table':fl['ring_rule6_flip_table'],
      'fixed_library_ring_rule6_allowed_ring':fl['ring_rule6_allowed_ring'],'fixed_library_ring_rule6_allowed_complete':fl['ring_rule6_allowed_complete'],
      'rational_clearing_D':rn['rational_clearing']['D'],'rational_clearing_L':rn['rational_clearing']['L'],
      'rational_clearing_cleared':rn['rational_clearing']['cleared'],'rational_clearing_normalized':rn['rational_clearing']['normalized'],
      'rational_trap_h':rn['trap_chain']['base']['h'],'rational_trap_repaired_h':rn['trap_chain']['repaired']['h'],
      'rational_naive_det':rn['trap_chain']['naive_full_determinant'],'rational_naive_singular':rn['trap_chain']['naive_full_singular'],
      'rational_repair_threshold_certificate':rn['trap_chain']['repair_threshold_certificate'],
      'rational_support_only_p1_failure':rn['trap_chain']['support_only_threshold_refutation'],
      'corrected_word10':st['corrected_vs_absorbing'],
      'corrected_threshold_certificate':st['threshold_certificate'],
      'corrected_policy_missing_action_costs':st['policy_missing_action_costs'],
      'corrected_repair_cost_summary':{pol:{m:st['repair_costs_by_policy_machine'][pol][m]['min_repairs'] for m in ('A','B')} for pol in st['repair_costs_by_policy_machine']},
      'corrected_trace_certificate_count':len(st['certificates']),
      'nd_n2':nd['n2_study'],'nd_n3_shortest_length':nd['n3_first_separating']['shortest_length'],
      'nd_n3_witness_word':nd['n3_first_separating']['witness_word'],'nd_n3_witness_traces':nd['n3_first_separating']['witness_traces'],
      'nd_n3_bound':nd['n3_first_separating']['subset_product_bound'],'nd_n3_partition_bound':nd['n3_first_separating']['witness_length_bound'],
      'repair_greedy':rp['greedy_counterexample'],'repair_gadget_A_partial':rp['gadget_A_partial'],'repair_gadget_B_partial':rp['gadget_B_partial'],
      'policy_attainment':sg['policy_attainment_object'],'strategy_scalar_dp_count':len(sg['scalar_dp']),
      'strategy_scalar_dp_all_verified':all(x['policy_verified_equal_dp'] for x in sg['scalar_dp']),
      'strategy_loss_sweep_all_verified':all(x['policy_verified_equal_dp'] for x in sg['loss_sweep']),
      'pareto_full_trace_two_outcome_H2':sg['pareto_frontier_full_trace_two_outcome_H2'],
      'pareto_final_output_H2_count':len(sg['pareto_frontier_final_output_final_blind_H2']),
      'noncandidate_caps':sg['noncandidate_caps'],
      'conditions_audit_summary':{k:au[k] for k in ('condition_count','true_counterexample_count','scope_demarcation_boundary_count','untyped_count','all_typed')},
      'conditions_audit_types':{row['stage8_id']:row['minimal_failing_witness_type'] for row in au['audit_rows']},
      'lean_theorem_checks':['stage9_complete_topology_invariant_characterization','stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance','stage9_separator_invariant_witness','stage9_infinite_family_witness','stage9_ring_rule6_semantics_witness','stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs','stage9_trap_chain_harmonic_certificate','stage9_nondeterministic_product_bound','stage9_nondeterministic_n3_separating_witness','stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness','stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal','stage9_conditions_audit_witness'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    return {'baseline':BASELINE,'stage':9,'ok':True,'lab':'sustained_organization_stage9',
      'scope':'Stage-9 closure: ring-topology arbitrary-k local characterization and complete-topology relation invariant independent of flip definitions; corrected multi-symbol stochastic simulator and derived traces/TV/threshold/repair costs; generalized rational restricted-reachability linear criterion with singular naive counterexample; arbitrary-n nondeterministic subset-product bound with n3 first separating instance; general 0/1 repair path potential criterion; policy-tree attainment for arbitrary finite-horizon scalar loss; bounded full-trace Pareto and non-candidate query formulations; Stage8 conditions scope-typing audit; no physics/agency claims',
      'open_frontiers':R,'conditions':conds,'summary':summary}

# ================= independent package verification =================
_CACHE9={}
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _raw_key9():
    files=[DATA_DIR/'stage9_raw.json']
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/visualizations'
    svgs=sorted(vdir.glob('*.svg'))
    return (str(DATA_DIR),)+tuple((f.name,_sha(f) if f.exists() else None) for f in files+svgs)
def _expected_svg_meta9(s):
    pa=s['policy_attainment']
    return {
      'fixed_ring_invariants.svg':{'figure':'fixed_ring_invariants','stage':9,'fixed_library_relation_counts':s['fixed_library_relation_counts'],
        'fixed_library_ring_only_k4':s['fixed_library_ring_only_k4'],'fixed_library_k4_intersection':s['fixed_library_k4_intersection'],
        'fixed_library_separator_rows':s['fixed_library_separator_rows'],
        'fixed_library_separator_complete_invariant_holds':s['fixed_library_separator_complete_invariant_holds'],
        'fixed_library_separator_ring_invariant_holds':s['fixed_library_separator_ring_invariant_holds'],
        'fixed_library_all_ring_invariant':s['fixed_library_all_ring_invariant'],
        'fixed_library_all_complete_invariant':s['fixed_library_all_complete_invariant'],
        'fixed_library_infinite_family_edges':s['fixed_library_infinite_family_edges'],
        'fixed_library_k5_sample_checked':s['fixed_library_k5_sample_checked'],
        'fixed_library_k5_parity_ok':s['fixed_library_k5_parity_ok'],
        'fixed_library_ring_rule6_k3_rows':s['fixed_library_ring_rule6_k3_rows'],
        'fixed_library_ring_rule6_flip_table':s['fixed_library_ring_rule6_flip_table'],
        'fixed_library_ring_rule6_allowed_ring':s['fixed_library_ring_rule6_allowed_ring'],
        'fixed_library_ring_rule6_allowed_complete':s['fixed_library_ring_rule6_allowed_complete'],
        'fixed_library_ring_allowed_tables':s['fixed_library_ring_allowed_tables'],
        'fixed_library_complete_allowed_tables':s['fixed_library_complete_allowed_tables']},
      'corrected_simulator_multisymbol.svg':{'figure':'corrected_simulator_multisymbol','stage':9,
        'corrected_word10':s['corrected_word10'],'corrected_threshold_certificate':s['corrected_threshold_certificate'],
        'corrected_policy_missing_action_costs':s['corrected_policy_missing_action_costs'],
        'corrected_repair_cost_summary':s['corrected_repair_cost_summary'],
        'corrected_trace_certificate_count':s['corrected_trace_certificate_count']},
      'generalized_criteria_certificates.svg':{'figure':'generalized_criteria_certificates','stage':9,
        'rational_trap_h':s['rational_trap_h'],'rational_trap_repaired_h':s['rational_trap_repaired_h'],
        'rational_naive_det':s['rational_naive_det'],'rational_naive_singular':s['rational_naive_singular'],
        'rational_repair_threshold_certificate':s['rational_repair_threshold_certificate'],
        'rational_support_only_p1_failure':s['rational_support_only_p1_failure'],
        'nd_n2':s['nd_n2'],'nd_n3_shortest_length':s['nd_n3_shortest_length'],
        'nd_n3_witness_word':s['nd_n3_witness_word'],'nd_n3_witness_traces':s['nd_n3_witness_traces'],
        'nd_n3_bound':s['nd_n3_bound'],'nd_n3_partition_bound':s['nd_n3_partition_bound'],
        'repair_greedy':s['repair_greedy'],'repair_gadget_A_partial':s['repair_gadget_A_partial'],'repair_gadget_B_partial':s['repair_gadget_B_partial']},
      'policy_attainment_pareto_caps.svg':{'figure':'policy_attainment_pareto_caps','stage':9,
        'policy_attainment':pa,'strategy_scalar_dp_count':s['strategy_scalar_dp_count'],
        'strategy_scalar_dp_all_verified':s['strategy_scalar_dp_all_verified'],
        'strategy_loss_sweep_all_verified':s['strategy_loss_sweep_all_verified'],
        'pareto_full_trace_two_outcome_H2':s['pareto_full_trace_two_outcome_H2'],
        'pareto_final_output_H2_count':s['pareto_final_output_H2_count'],
        'noncandidate_caps':s['noncandidate_caps'],'conditions_audit_summary':s['conditions_audit_summary'],
        'conditions_audit_types':s['conditions_audit_types']}}
def _compute_context9():
    ctx={'raw_errs':[]}
    try: rawn=json.loads((DATA_DIR/'stage9_raw.json').read_text())
    except Exception as e: ctx['raw_errs'].append('raw_load:'+str(e)); return ctx
    exp_raw=raw_stage9()
    if json.loads(json.dumps(rawn,sort_keys=True))!=json.loads(json.dumps(exp_raw,sort_keys=True)):
        ctx['raw_errs'].append('raw_mismatch')
    raw=json.loads(json.dumps(exp_raw)) # use canonical raw values
    try:
        R={'fixed_library':fixed_library_closure(raw),'rational':rational_closure(raw),
           'stochastic':stochastic_closure(raw),'nondeterministic':nondet_closure(raw),
           'repair_paths':repair_graph_closure(raw),'strategy':strategy_closure(raw)}
        R['conditions_audit']=conditions_audit_closure(raw,R)
        res=build_results9()
        res=json.loads(json.dumps(res,sort_keys=True))
    except Exception as e:
        ctx['raw_errs'].append('recompute:'+str(e)); return ctx
    ctx['expected']=res
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/visualizations'
    exp_meta=_expected_svg_meta9(res['summary']); files={}; verrs=[]
    for name in ['fixed_ring_invariants.svg','corrected_simulator_multisymbol.svg','generalized_criteria_certificates.svg','policy_attainment_pareto_caps.svg']:
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(mm.group(1)) if mm else None
        if md!=exp_meta[name]: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':_sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    ctx['visual_expected']={'stage9_svgs':files,'stage9_svg_count':len(files)}; ctx['visual_errs']=verrs
    return ctx
def _get_context9():
    key=_raw_key9()
    if key not in _CACHE9: _CACHE9[key]=_compute_context9()
    return _CACHE9[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=9 or pkg.get('baseline')!='51d35a5f': errs.append('header')
    if pkg.get('lab')!='sustained_organization_stage9': errs.append('lab')
    if pkg.get('scope')!=_EXPECTED_SCOPE9: errs.append('scope')
    ctx=_get_context9(); errs+=list(ctx.get('raw_errs',[]))+list(ctx.get('visual_errs',[]))
    if 'expected' in ctx:
        exp=ctx['expected']
        for fld in ('open_frontiers','conditions','summary'):
            if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
        if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
        s=exp['summary']; of=exp['open_frontiers']
        if s['condition_count']!=14 or s['condition_status_counts']!={'counterexample':4,'open':2,'theorem':8}: errs.append('condition_fact')
        if s['fixed_library_relation_counts']!={'k2_ring':78,'k2_complete':78,'k3_ring':680,'k3_complete':680,'k4_ring':5542,'k4_complete':5790}: errs.append('fixed_count_fact')
        if s['fixed_library_ring_only_k4']!=5112 or s['fixed_library_k4_intersection']!=430: errs.append('fixed_sep_fact')
        if s['fixed_library_separator_complete_invariant_holds'] is not False or s['fixed_library_separator_ring_invariant_holds'] is not True: errs.append('invariant_fact')
        if s.get('fixed_library_ring_rule6_k3_rows')!=[1,1,4,8,16,32,64,64] or s.get('fixed_library_ring_rule6_flip_table')!=[0,0,1,0] or s.get('fixed_library_ring_rule6_allowed_ring') is not True or s.get('fixed_library_ring_rule6_allowed_complete') is not False: errs.append('ring_rule6_fact')
        if s['corrected_word10']['tv_corrected']!='1/2' or s['corrected_word10']['tv_old']!='1/4' or s['corrected_word10']['old_model_wrong'] is not True: errs.append('corrected_sim_fact')
        if s['corrected_threshold_certificate']['support_only_cannot_separate_word1'] is not True or s['corrected_threshold_certificate']['probability_threshold_separates_word1'] is not True: errs.append('corrected_threshold_fact')
        if s['corrected_policy_missing_action_costs']['partial_to_full']['min_repairs']!=2: errs.append('repair_cost_fact')
        if s['nd_n2']['machines']!=324 or s['nd_n2']['pairs']!=52326 or s['nd_n2']['max_shortest_distinguishing_length']!=2: errs.append('nd_n2_fact')
        if s['nd_n3_shortest_length']!=4 or s['nd_n3_witness_word']!=[0,1,0,1] or s['nd_n3_bound']!=64: errs.append('nd_n3_fact')
        if s['repair_greedy']['min_cost']!=0 or s['repair_gadget_A_partial']['min_cost']!=1: errs.append('repair_path_fact')
        if s['conditions_audit_summary']['condition_count']!=16 or s['conditions_audit_summary']['true_counterexample_count']!=8 or s['conditions_audit_summary']['scope_demarcation_boundary_count']!=8 or s['conditions_audit_summary']['untyped_count']!=0 or s['conditions_audit_summary']['all_typed'] is not True: errs.append('audit_fact')
        if len(s['lean_theorem_checks'])!=18: errs.append('lean_names_fact')
        for c in exp['conditions']:
            if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
        if not of['conditions_audit']['all_typed']: errs.append('audit_untyped')
    return not errs,{'errors':errs}
def _mutate_path9(obj,path):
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
def _collect_paths9(obj,prefix,maxdepth=5,out=None,limit=300):
    if out is None: out=[]
    if len(out)>=limit: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=limit: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths9(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=limit: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths9(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    return out
def _has_path9(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample9(paths,n):
    if len(paths)<=n: return list(paths)
    return [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[
      ('open_frontiers','stochastic','corrected_vs_absorbing','tv_corrected'),
      ('open_frontiers','stochastic','corrected_vs_absorbing','B_old_absorbing'),
      ('open_frontiers','stochastic','threshold_certificate','support_only_cannot_separate_word1'),
      ('open_frontiers','stochastic','policy_missing_action_costs','partial_to_full','min_repairs'),
      ('open_frontiers','stochastic','repair_costs_by_policy_machine','partial','A','min_repairs'),
      ('open_frontiers','conditions_audit','audit_rows',0,'minimal_failing_witness_type'),
      ('open_frontiers','conditions_audit','true_counterexample_count'),
      ('conditions',0,'minimal_failing_witness_type'),
      ('conditions',0,'minimal_failing_witness'),
      ('summary','conditions_audit_types','complete_topology_flip_function_characterization'),
      ('summary','conditions_audit_summary','untyped_count'),
      ('summary','corrected_word10','tv_corrected'),
      ('summary','rational_trap_h','0'),
      ('summary','nd_n3_shortest_length'),
      ('summary','repair_greedy','min_cost'),
      ('visual_metadata','stage9_svgs','fixed_ring_invariants.svg','metadata','fixed_library_separator_complete_invariant_holds'),
      ('visual_metadata','stage9_svgs','corrected_simulator_multisymbol.svg','metadata','corrected_word10','tv_corrected'),
      ('visual_metadata','stage9_svgs','generalized_criteria_certificates.svg','metadata','nd_n3_shortest_length'),
      ('visual_metadata','stage9_svgs','policy_attainment_pareto_caps.svg','metadata','conditions_audit_summary','untyped_count'),
      ('visual_metadata','stage9_svgs','policy_attainment_pareto_caps.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has_path9(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',80,8),('conditions',30,8),('summary',55,8),('visual_metadata',40,8)]:
        if root in pkg:
            leaves=_collect_paths9(pkg[root],(root,),d,[],3000)
            paths.extend(_sample9(leaves,q))
    # include audit rows explicitly sampled
    if 'open_frontiers' in pkg and 'conditions_audit' in pkg['open_frontiers']:
        leaves=_collect_paths9(pkg['open_frontiers']['conditions_audit'],('open_frontiers','conditions_audit'),8,[],3000)
        paths.extend(_sample9(leaves,45))
    tests=[]; seen=set(); coverage={}; cats={'corrected_simulator':0,'scope_typing':0}
    for path in paths:
        if len(tests)>=250: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mutate_path9(bad,path)
        except Exception: continue
        ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
        if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata'): top=path[0]
        else: top='header'
        coverage[top]=coverage.get(top,0)+1
        if 'stochastic' in name or 'corrected' in name: cats['corrected_simulator']+=1
        if 'audit' in name or 'conditions_audit' in name or 'minimal_failing_witness_type' in name: cats['scope_typing']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),
      'coverage':coverage,'categories':cats,'tests':tests}
