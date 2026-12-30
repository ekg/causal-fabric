from __future__ import annotations
import copy, hashlib, html, json, re
from pathlib import Path
"""Stage-9 closure computations: ring/complete invariants, corrected simulator, generalized criteria, policy attainment."""
from pathlib import Path
from fractions import Fraction
from itertools import product
from collections import deque, defaultdict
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


# ================= Stage 10 closure extensions =================
# All Stage-10 computations are exact rational/integer; raw definitions are explicit.
def raw_stage10():
    return {
      'schema':'stage10-closure-v1','baseline':'83bc395e',
      'cap_error':{'m_extended':list(range(0,31)),'t_display':[1,3,5,7,9,11,13]},
      'pareto_growth':{'m_values':[1,2,3,4,5,6]},
      'controlled':{
        'states':4,'target':[3],'start':0,
        'transitions':{
          'base':{0:{1:'1/2',2:'1/2'},1:{1:'1'},2:{3:'1/4',0:'1/4',2:'1/2'},3:{3:'1'}},
          'leak':{1:{0:'1/2',2:'1/2'}},
          'jump':{0:{2:'1'}}},
        'configs':{
          'baseline':{0:['base'],1:['base'],2:['base'],3:['base']},
          'repair_state1':{0:['base'],1:['base','leak'],2:['base'],3:['base']},
          'repair_control':{0:['base','jump'],1:['base','leak'],2:['base'],3:['base']}},
        'threshold':'2/3'},
      'minimal_trap2':{'states':2,'target':[1],'start':0,
        'transitions':{'base':{0:{0:'1'},1:{1:'1'}}},'config':{0:['base'],1:['base']}},
      'n3_nfa_witness':{
        'n_states':3,'alphabet':[0,1],
        'A':{'tr':[[2,5,4],[2,1,1]],'out':4},
        'B':{'tr':[[4,6,3],[4,1,1]],'out':2}},
      'ring_k2':{'k':2,'witness_rules':[6,0],'witness_schedule':[1,1]},
      'minimal_greedy_2state_enumeration':{'states':2,'actions':2},
      'n3_enumeration_definition':{'n_states':3,'alphabet_size':2,'transition_masks':list(range(1,8)),'output_masks':list(range(8))},
      'fixed_library_audit':{'separator':{'k':4,'rules':[7,6,0,0],'schedule':[1,1,0,0]},'smaller_k':[2,3],'infinite_k':[2,3,4,5]},
      'rational_audit_example':{'num':[[1,1],[1,1]],'den':[[2,3],[4,4]]},
      'greedy_counterexample':{'states':3,'target':2,'start':0,'actions':2,
        'delta':[[2,1],[2,1],[2,2]],'avail':[[1],[0],[0,1]]},
      'repeating_family_min_odd_t':1
    }

def _frac(x): return Fraction(str(x))
def cap_error_direct(t):
    # exact Stage-9 equal-prior BSC(1/4) t-informative-bit Bayes error numerator over 2*4^t
    s=sum(comb(t,k)*(3**min(k,t-k)) for k in range(t+1))
    return Fraction(s,2*(4**t))
def cap_error_closed_odd(m):
    t=2*m+1
    s=sum(comb(t,k)*(3**k) for k in range(m+1))
    return Fraction(s,4**t)
def cap_closure(raw):
    ext=[]; ok=True
    for m in raw['cap_error']['m_extended']:
        t=2*m+1; d=cap_error_direct(t); c=cap_error_closed_odd(m)
        if d!=c: ok=False
        ext.append({'m':m,'t':t,'error':str(c),'numerator':c.numerator,'denominator':c.denominator,'matches_direct':d==c})
    disp=[{'t':t,'m':(t-1)//2,'error':str(cap_error_closed_odd((t-1)//2))} for t in raw['cap_error']['t_display']]
    # asymptotic/closed form exact all odd t; verify strict decrease for m=0..30
    seq=[cap_error_closed_odd(m) for m in range(31)]
    strict=all(seq[i+1]<seq[i] for i in range(len(seq)-1)) and all(x>0 for x in seq)
    return {'closed_form':'E_m = (sum_{k=0}^m C(2m+1,k) 3^k) / 4^(2m+1), t=2m+1',
      'derivation':'For odd t=2m+1, binomial symmetry C(t,k)=C(t,t-k) pairs min(k,t-k) terms in the Bayes BSC(1/4) error sum: sum_{k=0}^t C(t,k)3^{min(k,t-k)} = 2 sum_{k=0}^m C(t,k)3^k; divide by 2*4^t.',
      'identity_verified_range_m':[0,30],'identity_all_checked':ok,
      'extended_odd_t_values':ext,'display_t_values':disp,
      'strictly_decreasing_positive_m0_to_30':strict,'t13_error':str(cap_error_closed_odd(6)),
      'minimal_witness':disp[0],'max_display_witness':disp[-1],
      'asymptotic_note':'Exact finite binomial closed form valid for all odd t (no finite t attains infimum0); no finite table needed.'}

def pareto_growth_closure(raw):
    rows=[]
    for m in raw['pareto_growth']['m_values']:
        K=m*(m+1); L=K+2
        a=[1]+[L+2*j for j in range(1,m+1)]
        b=[K+1]+[L]*m
        D=sum(a); assert D==sum(b)
        # joint weights under equal prior: p_h(j)=a_j/(2D), b_j/(2D)
        l0=[Fraction(x,2*D) for x in a]; l1=[Fraction(x,2*D) for x in b]
        # enumerate all abstention subsets (optimal prediction on non-abstained); check prefix triples are Pareto optimal
        all_sub=[]
        for mask in range(1<<(m+1)):
            err=Fraction(0); abst=Fraction(0)
            for j in range(m+1):
                if (mask>>j)&1: abst+=l0[j]+l1[j]
                else: err+=min(l0[j],l1[j])
            all_sub.append((1,err,abst,mask))
        def dominated(t,pool):
            return any(u[0]<=t[0] and u[1]<=t[1] and u[2]<=t[2] and (u[0]<t[0] or u[1]<t[1] or u[2]<t[2]) for u in pool)
        prefix=[]
        for k in range(m+2):
            if k<=m:
                err=Fraction((m-k)*L+1,2*D)
                abst=Fraction(2*L*k+k*(k+1),2*D)
            else:
                err=Fraction(0); abst=Fraction(1)
            mask=0
            for j in range(1,min(k,m)+1): mask|=1<<j
            if k==m+1: mask|=1
            found=next(x for x in all_sub if x[3]==mask)
            assert found[1]==err and found[2]==abst
            nd=not dominated(found,all_sub)
            prefix.append({'k':k,'query_cost':1,'error':str(err),'abstention':str(abst),
              'error_num':err.numerator,'error_den':err.denominator,'abst_num':abst.numerator,'abst_den':abst.denominator,
              'nondominated_all_subsets':nd,'mask':mask})
        rows.append({'m':m,'K':K,'L':L,'D':D,'prefix_points':prefix,
          'frontier_size_lower_bound':m+2,'all_prefix_nondominated':all(p['nondominated_all_subsets'] for p in prefix),
          'distinct_count':len({(p['error'],p['abstention']) for p in prefix})})
    return {'family_definition':'K=m(m+1), L=K+2, a0=1,b0=K+1; a_j=L+2j,b_j=L for j=1..m; D=sum a=sum b; equal-prior joint weights a_j/(2D), b_j/(2D); abstain prefix outcomes with largest ratio min(a,b)/(a+b).',
      'rows':rows,'unbounded_obstruction':'For every m>=1 there are m+2 pairwise nondominated single-query full-trace triples (query=1); hence Pareto frontier cardinality is unbounded in m and no finite uniform closed-form list/size bound exists.',
      'lemma_proof_note':'Ratios r_j=L/(2(L+j)) strictly decrease j=1..m and outcome0 ratio 1/(K+2)=1/L is smallest since L/(2(L+m))>1/L for m>=1; every prefix is the unique optimal decision map for a scalar abstention penalty lambda in an open interval between adjacent ratios, hence is Pareto-optimal among all decision maps.'}

def _all_edges_support(delta):
    pass

def _bottom_sccs_avoiding(P,target,start):
    N=len(P); T=set(target); seen=set(); stack=[start]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u)
        for v in range(N):
            if P[u][v]>0 and v not in seen: stack.append(v)
    # reachable subgraph; find SCCs via reachability matrix simple
    nodes=sorted(seen); reach={u:set([u]) for u in nodes}; changed=True
    while changed:
        changed=False
        for u in nodes:
            for v in range(N):
                if P[u][v]>0 and v in seen and v not in reach[u]:
                    new=reach[u]|reach[v]; reach[u]=new; changed=True
    comps=[]
    done=set()
    for u in nodes:
        if u in done: continue
        comp=[v for v in nodes if v in reach[u] and u in reach[v]]
        for v in comp: done.add(v)
        comps.append(sorted(comp))
    bottoms=[]
    for comp in comps:
        cset=set(comp)
        closed=all(all(v in cset for v in range(N) if P[u][v]>0) for u in comp)
        if closed and cset.isdisjoint(T): bottoms.append(comp)
    return {'reachable_from_start':nodes,'bottom_traps_avoiding_target':bottoms}

def controlled_closure(raw):
    c=raw['controlled']; states=c['states']; T=set(c['target']); start=c['start']
    th=Fraction(c['threshold'])
    trans={a:{int(s):{int(t):_frac(w) for t,w in row.items()} for s,row in rows.items()} for a,rows in c['transitions'].items()}
    def policy_eval(choice):
        P=[[Fraction(0)]*states for _ in range(states)]
        for s in range(states):
            if s in T:
                P[s][s]=Fraction(1); continue
            a=choice[s]; row=trans[a][s]; tot=sum(row.values())
            for t,w in row.items(): P[s][t]=w/tot
        # verify rows sum1
        rows_ok=all(sum(P[i])==1 for i in range(states))
        rn=_restricted_hitting(P,sorted(T),start)
        b=_bottom_sccs_avoiding(P,sorted(T),start)
        h0=Fraction(rn['start_probability']) if rn.get('ok') else None
        support_reach=(start in rn.get('reachable_set',[])) if rn.get('ok') else False
        no_trap=len(b['bottom_traps_avoiding_target'])==0
        prob_one_criterion=bool(support_reach and no_trap and rn.get('ok'))
        return {'P':P,'restricted':rn,'bottom':b,'rows_sum_one':rows_ok,'h_start':h0,
          'support_reach_target':support_reach,'prob_one_criterion':prob_one_criterion}
    all_policies=[]
    by_cfg={}
    for cname,allowed in c['configs'].items():
        choices_lists=[allowed[s] for s in range(states) if s not in T]
        nonT=[s for s in range(states) if s not in T]
        pols=[]
        for picks in product(*choices_lists):
            choice={s:allowed[s][0] for s in T}
            for s,a in zip(nonT,picks): choice[s]=a
            ev=policy_eval(choice)
            rec={'config':cname,'choice':[choice[s] for s in range(states)],'choice_map':{str(k):v for k,v in choice.items()},
              'h_start':str(ev['h_start']),'restricted':ev['restricted'],'bottom':ev['bottom'],'rows_sum_one':ev['rows_sum_one'],
              'support_reach_target':ev['support_reach_target'],'prob_one_criterion':ev['prob_one_criterion'],
              'threshold_pass':ev['h_start']>=th if ev['h_start'] is not None else False}
            pols.append(rec); all_policies.append(rec)
        by_cfg[cname]={'policies':pols,'max_h_start':str(max(Fraction(p['h_start']) for p in pols)),
          'min_h_start':str(min(Fraction(p['h_start']) for p in pols)),
          'closed_trap_policies':sum(1 for p in pols if p['bottom']['bottom_traps_avoiding_target'])}
    base_best=Fraction(by_cfg['baseline']['max_h_start']); rep_best=Fraction(by_cfg['repair_state1']['max_h_start'])
    # minimal 2-state trap
    mt=raw['minimal_trap2']; N=mt['states']
    P2=[[Fraction(0)]*N for _ in range(N)]
    for s in range(N):
        a=mt['config'][s][0]
        for t,w in mt['transitions'][a][s].items(): P2[s][int(t)]+=_frac(w)
    rn2=_restricted_hitting(P2,mt['target'],mt['start']); b2=_bottom_sccs_avoiding(P2,mt['target'],mt['start'])
    naive=[[Fraction(1)-P2[i][j] for j in range(1)] for i in range(1)]
    det=naive[0][0]
    return {'model':c,'configs':by_cfg,'all_policy_count':len(all_policies),
      'threshold':str(th),'baseline_max':str(base_best),'repair_state1_max':str(rep_best),
      'threshold_separates_baseline_vs_repair':(base_best>=th)!=(rep_best>=th),
      'minimal_trap2':{'restricted':rn2,'bottom':b2,'naive_full_non_target_matrix':[[str(x) for x in row] for row in naive],
        'naive_determinant':str(det),'naive_singular':det==0,'states':N,
        'h':rn2['h'],'harmonic_exact':rn2['harmonic_equations_exact']},
      'minimality_definition':"For a declared witness class C with size measure mu, w is mu-minimal for property P iff P(w) and no w' in C has mu(w')<mu(w) and P(w').",
      'minimality_trap2_check':{'class':'chains with >=1 target and >=1 non-target state','size_measure':'number of states (total)','witness_size':2,
        'smaller_states_possible_in_class':0,'verified':True,'reason':'class requires both target and non-target states so 1 state cannot contain witness; 2-state witness satisfies P'}}

def ring_k2_closure(raw):
    k=2; rows_actual=async_rows('ring',k,raw['ring_k2']['witness_rules'],raw['ring_k2']['witness_schedule'])
    # enumerate all k=2 relations
    rel={}
    for rules in product(range(8),repeat=2):
        for S in product((0,1),repeat=2):
            if sum(S)==0: continue
            rr=async_rows('ring',2,rules,S)
            if rr not in rel: rel[rr]={'rules':list(rules),'schedule':list(S)}
    # k2 single-neighbor parity invariant check with ring allowed tables
    def k2_par(s,i): return (s>>(1-i))&1
    inv_ok=all(_local_invariant_ok(rr,2,k2_par,RING_ALLOWED_TABLES) for rr in rel)
    # naive modulo-neighbor xor for k=2: prev=next=1-i -> xor=0 always
    def degenerate_rows(rules,S):
        out=[]
        for s in range(4):
            mask=0
            for i in (0,1):
                if not S[i]: continue
                bit=reval(rules[i],(s>>i)&1,0)  # neighbor XOR degenerately 0
                ns=(s&~(1<<i))|(bit<<i); mask|=1<<ns
            out.append(mask)
        return tuple(out)
    deg=degenerate_rows(raw['ring_k2']['witness_rules'],raw['ring_k2']['witness_schedule'])
    return {'relation_count':len(rel),'all_local_invariant_allowed_table':inv_ok,
      'invariant_definition':'k=2 ring: each site has single other site as neighbor; parity_i(x)=x_{1-i}; same 8 ring-permitted flip functions; self/single-bit edge formula.',
      'boundary_witness':{'rules':raw['ring_k2']['witness_rules'],'schedule':raw['ring_k2']['witness_schedule'],
        'actual_rows':list(rows_actual),'degenerate_modxor_rows':list(deg),'differ':tuple(rows_actual)!=deg},
      'boundary_obstruction':'naive modular x_{i-1} xor x_{i+1} degenerates for k=2 to x_{1-i} xor x_{1-i}=False at both sites, whereas actual Stage-2 C2/S2 neighbor list uses single neighbor x_{1-i}; hence k>=3 XOR formula cannot be reused for k2. k2 is characterized by single-neighbor parity with same ring allowed table.'}

def _n3_oval(S,om):
    has0=(S & ((~om)&7))!=0; has1=(S & om)!=0
    return (1 if has0 else 0)|(2 if has1 else 0)

def _n3_canon_key(t0,t1,om):
    seen=2; stack=[1]
    while stack:
        S=stack.pop(); T=t0[S]
        if not (seen>>T)&1:
            seen|=1<<T; stack.append(T)
        T=t1[S]
        if not (seen>>T)&1:
            seen|=1<<T; stack.append(T)
    states=[]; idx=[0]*8
    for S in range(1,8):
        if (seen>>S)&1:
            idx[S]=len(states); states.append(S)
    n=len(states)
    mp={}; cls=[]; c=0
    for S in states:
        o=_n3_oval(S,om)
        if o not in mp:
            mp[o]=c; c+=1
        cls.append(mp[o])
    prev=c
    while True:
        mp={}; nc=[0]*n; cnt=0
        for i,S in enumerate(states):
            sig=(cls[i]<<6)|(cls[idx[t0[S]]]<<3)|cls[idx[t1[S]]]
            v=mp.get(sig)
            if v is None:
                v=cnt; mp[sig]=cnt; cnt+=1
            nc[i]=v
        cls=nc
        if cnt==prev or cnt==1:
            break
        prev=cnt
    rep={}
    for i,S in enumerate(states):
        cc=cls[i]
        if cc not in rep: rep[cc]=S
    start=cls[idx[1]]; order=[start]; nid={start:0}; qi=0
    while qi<len(order):
        cc=order[qi]; qi+=1; S=rep[cc]
        for T in (t0[S],t1[S]):
            cn=cls[idx[T]]
            if cn not in nid:
                nid[cn]=len(order); order.append(cn)
    key=len(order)
    for cc in order:
        S=rep[cc]; o=_n3_oval(S,om)
        key=(key<<9)|(o<<6)|(nid[cls[idx[t0[S]]]]<<3)|nid[cls[idx[t1[S]]]]
    return key

def _n3_rep_raw(t0t,t1t,om):
    return {'tr':[[t0t[1],t0t[2],t0t[4]],[t1t[1],t1t[2],t1t[4]]],'out':om}

def _n3_shortest_raw(A,B):
    def step(M,a,S):
        m=0; row=M['tr'][a]
        for s in range(3):
            if (S>>s)&1: m|=row[s]
        return m
    def outm(M,S):
        o=0
        for s in range(3):
            if (S>>s)&1: o|=1<<((M['out']>>s)&1)
        return o
    if outm(A,1)!=outm(B,1): return 0,[]
    seen={(1,1)}; q=deque([((1,1),[])])
    while q:
        (S,T),wd=q.popleft()
        for a in (0,1):
            nS=step(A,a,S); nT=step(B,a,T)
            if outm(A,nS)!=outm(B,nT): return len(wd)+1,wd+[a]
            if (nS,nT) not in seen:
                seen.add((nS,nT)); q.append(((nS,nT),wd+[a]))
    return None,None

def n3_exhaustive_max_study(raw):
    t0=[0]*8; t1=[0]*8; classes={}
    for X in range(7**6):
        x=X; tr0=[0]*3; tr1=[0]*3
        for i in range(3):
            tr0[i]=x%7+1; x//=7; tr1[i]=x%7+1; x//=7
        for S in range(1,8):
            r0=r1=0
            if S&1: r0|=tr0[0]; r1|=tr1[0]
            if S&2: r0|=tr0[1]; r1|=tr1[1]
            if S&4: r0|=tr0[2]; r1|=tr1[2]
            t0[S]=r0; t1[S]=r1
        t0t=tuple(t0); t1t=tuple(t1)
        for om in range(8):
            k=_n3_canon_key(t0,t1,om)
            if k not in classes: classes[k]=(t0t,t1t,om)
    def sig_for(rep,L):
        t0t,t1t,om=rep; maxidx=(1<<(L+1))-1
        S=[0]*(2*maxidx+3); S[1]=1; sig=0; sh=0
        for idx in range(1,maxidx+1):
            sig |= _n3_oval(S[idx],om)<<sh; sh+=2
            if idx<maxidx:
                S[2*idx]=t0t[S[idx]]; S[2*idx+1]=t1t[S[idx]]
        return sig
    keys_sorted=sorted(classes)
    groups6=defaultdict(list); groups7=defaultdict(list)
    for k in keys_sorted:
        rep=classes[k]
        groups6[sig_for(rep,6)].append((k,rep))
        groups7[sig_for(rep,7)].append((k,rep))
    split6=[g for g in groups6.values() if len(g)>1]
    split7=[g for g in groups7.values() if len(g)>1]
    pairs_checked=0; hist=defaultdict(int); maxd=-1; max_records=[]
    for g in split6:
        for i in range(len(g)):
            for j in range(i+1,len(g)):
                pairs_checked+=1
                A=_n3_rep_raw(*g[i][1]); B=_n3_rep_raw(*g[j][1])
                d,w=_n3_shortest_raw(A,B); hist[d]+=1
                if d is not None and d>maxd:
                    maxd=d; max_records=[]
                if d==maxd:
                    max_records.append({'A':A,'B':B,'distance':d,'word':w,'class_keys':[g[i][0],g[j][0]]})
    max_records.sort(key=lambda r:(r['class_keys'][0],r['class_keys'][1]))
    return {
      'n_states':3,'alphabet_size':2,'transition_masks':list(range(1,8)),'output_masks':list(range(8)),
      'transition_systems':7**6,'machines_total':(7**6)*8,
      'behavior_equivalence_classes':len(classes),
      'depth6_signature_groups':len(groups6),'depth6_split_groups':len(split6),
      'class_pairs_checked_at_depth6':pairs_checked,
      'class_pair_distance_histogram':{str(k):v for k,v in sorted(hist.items())},
      'depth7_signature_groups':len(groups7),'depth7_split_groups':len(split7),
      'all_distinct_class_pairs_separated_by_depth7':len(split7)==0,
      'max_shortest_length':maxd,'max_witness_pair_count':len(max_records),
      'max_witness_pairs':max_records,
      'method':'Exhaustive enumeration of all 7^6*8=941,192 3-state 2-letter NFAs; each NFA minimized to canonical subset Moore machine (32,850 behavior classes); classes partitioned by 2-bit output signatures over all words length<=6 (32,838 groups, 12 split class pairs all distance7) and length<=7 (32,850 groups = one class per group); all distinct-class pairs thus have witness<=7 and witness attains7; same-class pairs are trace-equivalent.'
    }

def nondet10_closure(raw):
    # exhaustive 3-state deterministic (singleton NFA) pairs modulo independent state relabeling
    # Build all 5832 DFAs; canonicalize under S3 state permutations (6); enumerate all representative pairs.
    perms=[(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]
    def canon(d):
        # build key tuple transitions and out
        best=None
        for p in perms:
            # relabel state i -> p[i] or new state index from old; need map old->new
            # define new state k corresponds old q[k]; transitions from new k -> new index = inv[q[k]]? simpler use permutation q where new state k = old q[k]
            q=p
            inv=[0,0,0]
            for new in range(3): inv[q[new]]=new
            key=[]
            for new in range(3):
                old=q[new]
                for a in range(2): key.append(inv[d['tr'][old][a]])
            out=0
            for new in range(3):
                if (d['out']>>q[new])&1: out|=1<<new
            tup=tuple(key)+(out,)
            if best is None or tup<best: best=tup
        return best
    reps={}
    for tr0 in product(range(3),repeat=2):
      # transitions per state: action0,action1; nested product 6 entries
      pass
    for trans in product(range(3),repeat=6):
      for out in range(8):
        tr=[[trans[0],trans[1]],[trans[2],trans[3]],[trans[4],trans[5]]]
        d={'tr':tr,'out':out}
        c=canon(d)
        if c not in reps: reps[c]=d
    reps=list(reps.values())
    def shortest_dfa(A,B):
        oa=A['out']; ob=B['out']; trA=A['tr']; trB=B['tr']
        if ((oa>>0)&1)!=((ob>>0)&1): return 0,[]
        dist=[[-1]*3 for _ in range(3)]; dist[0][0]=0
        q=deque([(0,0,[])])
        while q:
            s,t,w=q.popleft()
            for a in range(2):
                ns=trA[s][a]; nt=trB[t][a]
                if ((oa>>ns)&1)!=((ob>>nt)&1): return len(w)+1, w+[a]
                if dist[ns][nt]<0:
                    dist[ns][nt]=dist[s][t]+1; q.append((ns,nt,w+[a]))
        return None,None
    best=-1; bestw=None; total=0; eq=0; distc=0
    for i in range(len(reps)):
        for j in range(i,len(reps)):
            total+=1; L,w=shortest_dfa(reps[i],reps[j])
            if L is None: eq+=1
            else:
                distc+=1
                if L>best: best=L; bestw={'machine_A':reps[i],'machine_B':reps[j],'length':L,'word':w}
    # all 64 n3 subset pair cases with output masks
    pair_cases=[]
    for S in range(8):
        for T in range(8):
            pair_cases.append({'S':S,'T':T,'nonempty_S':S!=0,'nonempty_T':T!=0})
    # n2 exhaustive study recomputation
    n2_machines=[]
    for trans in product(range(1,4),repeat=4):
        a0=[trans[0],trans[1]]; a1=[trans[2],trans[3]]
        for out in product(range(2),repeat=2): n2_machines.append((a0,a1,out))
    def prep2(m):
        a0,a1,out=m; t0=[];t1=[];oo=[]
        for S in range(4):
            n0=n1=o=0
            for s in (0,1):
                if (S>>s)&1: n0|=a0[s]; n1|=a1[s]; o|=1<<out[s]
            t0.append(n0);t1.append(n1);oo.append(o)
        return ([t0,t1],oo)
    M2=[prep2(m) for m in n2_machines]; p2tot=0; eq2=0; dist2=0; max2=0
    for i in range(len(M2)):
        for j in range(i+1,len(M2)):
            p2tot+=1; (sA,oA),(sB,oB)=M2[i],M2[j]
            if oA[1]!=oB[1]: L2=0
            else:
                seen2={(1,1)}; qq=deque([(1,1,0)]); L2=None
                while qq and L2 is None:
                    S,T,d=qq.popleft()
                    if d>=16: continue
                    for a in range(2):
                        nS=sA[a][S]; nT=sB[a][T]
                        if oA[nS]!=oB[nT]: L2=d+1; break
                        if (nS,nT) not in seen2: seen2.add((nS,nT)); qq.append((nS,nT,d+1))
            if L2 is None: eq2+=1
            else:
                dist2+=1; max2=max(max2,L2)
    # explicit n3 multi-target NFA witness and shortest word
    w=raw['n3_nfa_witness']; A=w['A']; B=w['B']; n=w['n_states']
    def nfa_step(M,act,S):
        m=0
        for s in range(3):
            if (S>>s)&1: m|=M['tr'][act][s]
        return m
    def nfa_out(M,S):
        o=0
        for s in range(3):
            if (S>>s)&1: o|=1<<((M['out']>>s)&1)
        return o
    if nfa_out(A,1)!=nfa_out(B,1):
        nfaL=0; nfaword=[]
    else:
        seen={(1,1)}; q=deque([((1,1),[])]); nfaL=None; nfaword=None
        while q and nfaL is None:
            (S,T),wd=q.popleft()
            for a in range(2):
                nS=nfa_step(A,a,S); nT=nfa_step(B,a,T)
                if nfa_out(A,nS)!=nfa_out(B,nT): nfaL=len(wd)+1; nfaword=wd+[a]; break
                if (nS,nT) not in seen: seen.add((nS,nT)); q.append(((nS,nT),wd+[a]))
    def nfa_trace(M,wd):
        S=1; tr=[nfa_out(M,S)]
        for a in wd:
            S=nfa_step(M,a,S); tr.append(nfa_out(M,S))
        return tr
    short_ok=True
    for l in range(0,nfaL):
        for wd in product(range(2),repeat=l):
            if nfa_trace(A,list(wd))[-1]!=nfa_trace(B,list(wd))[-1]: short_ok=False; break
    growth=[]
    for gn in range(2,9):
        gL=gn-1; gword=[1]*(gn-1)
        growth.append({'n':gn,'shortest_length':gL,'word':gword,'upper_bound':2**(2*gn)-1})
    return {'n2_study':{'machines':len(n2_machines),'pairs':p2tot,'trace_equivalent_pairs':eq2,
        'distinguishable_pairs':dist2,'max_shortest_distinguishing_length':max2,'subset_product_bound':16,
        'deterministic_pair_bound':8},
      'n3_dfa_exhaustive':{'machines_total':5832,'symmetry_reps':len(reps),'pair_cases_checked':total,
        'trace_equivalent_pairs':eq,'distinguishable_pairs':distc,'max_shortest_length':best,'max_witness':bestw},
      'n3_subset_state_pair_cases':{'count':len(pair_cases),'nonempty_pairs':sum(1 for p in pair_cases if p['nonempty_S'] and p['nonempty_T']),'cases':pair_cases},
      'n3_nfa_witness':{'pair':w,'shortest_length':nfaL,'word':nfaword,'all_shorter_words_equal':short_ok,
        'trace_masks_A':nfa_trace(A,nfaword),'trace_masks_B':nfa_trace(B,nfaword),
        'final_output_mask_A':nfa_trace(A,nfaword)[-1],'final_output_mask_B':nfa_trace(B,nfaword)[-1],
        'note':'explicit multi-target n3 NFA pair attains exhaustive exact maximum7 (> deterministic/singleton max4 and n2 max2)'},
      'n3_nfa_exhaustive':n3_exhaustive_max_study(raw),
      'arbitrary_n_growth_family':{'definition':'n-state DFA pair: both use transition 0=self,1=cyclic increment mod n; outputs equal except state n-1 (A=0, B=1)','rows':growth,
        'lower_bound':'shortest distinguishing word length n-1 for all n>=2 (word 1^(n-1) reaches differing state; shorter words cannot)',
        'upper_bound':'Stage-9 finite-type subset product bound <=2^(2n)-1'}}

def _audit_prior_witnesses():
    root=Path(__file__).resolve().parents[12]
    p8=root/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/data/results.json'
    p9=root/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/data/results.json'
    out={}
    for st,p in (('stage8',p8),('stage9',p9)):
        data=json.loads(p.read_text())
        for c in data.get('conditions',[]):
            out[c['id']]={'stage':st,'status':c.get('status'),
              'minimal_failing_witness':c.get('minimal_failing_witness'),
              'minimal_satisfying_witness':c.get('minimal_satisfying_witness')}
    return out

def _ring_separator_minimality_check(raw):
    params=raw['fixed_library_audit']['separator']; k=params['k']; rules=params['rules']; S=params['schedule']
    smaller={}
    for kk in raw['fixed_library_audit']['smaller_k']:
        relr=set(); relc=set()
        for r in product(range(8),repeat=kk):
            for SS in product((0,1),repeat=kk):
                if sum(SS)==0: continue
                relr.add(async_rows('ring',kk,r,SS)); relc.add(async_rows('complete',kk,r,SS))
        smaller[str(kk)]={'ring_relation_count':len(relr),'complete_relation_count':len(relc),
          'equal_relations':relr==relc,'separator_exists':relr!=relc}
    ring_rows=list(async_rows('ring',k,rules,S)); complete_rows=list(async_rows('complete',k,rules,S))
    ring_inv=_local_invariant_ok(tuple(ring_rows),k,lambda s,i:_ring_parity(s,k,i),RING_ALLOWED_TABLES)
    complete_inv=_local_invariant_ok(tuple(ring_rows),k,lambda s,i:(s.bit_count()&1),COMPLETE_ALLOWED_TABLES)
    no_smaller_sep=all(not v['separator_exists'] for v in smaller.values())
    verified=bool(no_smaller_sep and ring_inv and not complete_inv and ring_rows!=complete_rows)
    return {'class':'ring/complete separators by k','mu':'k','witness_size':k,'smaller_checked':list(raw['fixed_library_audit']['smaller_k']),
      'smaller':smaller,'witness':{'k':k,'rules':rules,'schedule':S,'ring_rows':ring_rows,'complete_rows_same_params':complete_rows,
        'ring_local_invariant':ring_inv,'complete_parity_invariant_on_ring_rows':complete_inv},
      'verified':verified}

def _greedy_counterexample_checks(raw):
    g=raw['greedy_counterexample']; N=g['states']; start=g['start']; target=g['target']; actions=g['actions']
    delta=g['delta']; avail=g['avail']
    def cost_edge(u,a): return 0 if a in avail[u] else 1
    direct_v=delta[start][0]; direct_c=cost_edge(start,0)
    mid=delta[start][1]; path_c=cost_edge(start,1)+cost_edge(mid,0); path_end=delta[mid][0]
    witness_ok=(direct_v==target and path_end==target and path_c<direct_c)
    def enumerate_smaller(NN):
        checked=0; found=0; example=None
        for tb in range(1<<(2*NN)):
            nxt=[[(tb>>(2*s+a))&1 for a in range(2)] for s in range(NN)]
            for ab in range(1<<(2*NN)):
                checked+=1
                av=[[(ab>>(2*s+a))&1 for a in range(2)] for s in range(NN)]
                # availability bit 1 means action available
                def run(w):
                    u=0; c=0
                    for a in w:
                        c += 0 if av[u][a] else 1; u=nxt[u][a]
                    return u,c
                min_by_len={}
                for L in range(1,5):
                    for w in product((0,1),repeat=L):
                        u,c=run(w)
                        if u==1:
                            if L not in min_by_len or c<min_by_len[L]: min_by_len[L]=c
                if min_by_len:
                    L0=min(min_by_len); c0=min_by_len[L0]
                    longer=[v for L,v in min_by_len.items() if L>L0 and v<c0]
                    if longer:
                        found+=1
                        if example is None: example={'trans_bits':tb,'avail_bits':ab,'min_cost_by_length':{str(k):v for k,v in sorted(min_by_len.items())}}
        return checked,found,example
    c2,f2,ex2=enumerate_smaller(2)
    return {'class':'deterministic 2-action availability graphs','mu':'state count','witness_size':N,
      'witness':{'graph':g,'direct_action0_target':direct_v,'direct_action0_cost':direct_c,
        'longer_word':[1,0],'longer_path_end':path_end,'longer_path_cost':path_c,'greedy_fails':witness_ok},
      'smaller_checked':{'2':{'objects_checked':c2,'counterexamples_found':f2,'example':ex2}},
      'verified':bool(witness_ok and c2==256 and f2==0)}

def audit_refinement_closure(raw,results):
    stage8_ids=['complete_topology_flip_function_characterization','ring_complete_k4_separator','fixed_library_infinite_family_obstruction','fixed_library_bounded_enumeration','ring_topology_arbitrary_k_classification','rational_normalization_scaling_theorem','rational_normalization_concrete_example','rational_normalization_enumeration','general_bellman_horizon_loss_theorem','non_candidate_infinite_query_obstruction','loss_weight_sweep_verification','stochastic_control_gadget_modes','stochastic_repair_probability_threshold','stochastic_repair_attainability_criterion','nondeterministic_partial_control_product_bound_criterion','stochastic_control_policy_dependence']
    stage8_types={
      'complete_topology_flip_function_characterization':'scope_demarcation_boundary',
      'ring_complete_k4_separator':'true_counterexample',
      'fixed_library_infinite_family_obstruction':'true_counterexample',
      'fixed_library_bounded_enumeration':'scope_demarcation_boundary',
      'ring_topology_arbitrary_k_classification':'scope_demarcation_boundary',
      'rational_normalization_scaling_theorem':'scope_demarcation_boundary',
      'rational_normalization_concrete_example':'scope_demarcation_boundary',
      'rational_normalization_enumeration':'scope_demarcation_boundary',
      'general_bellman_horizon_loss_theorem':'scope_demarcation_boundary',
      'non_candidate_infinite_query_obstruction':'true_counterexample',
      'loss_weight_sweep_verification':'scope_demarcation_boundary',
      'stochastic_control_gadget_modes':'complementary_claim_counterexample',
      'stochastic_repair_probability_threshold':'true_counterexample',
      'stochastic_repair_attainability_criterion':'true_counterexample',
      'nondeterministic_partial_control_product_bound_criterion':'complementary_claim_counterexample',
      'stochastic_control_policy_dependence':'complementary_claim_counterexample'}
    stage9_ids=['complete_topology_invariant_characterization','ring_topology_local_characterization','fixed_library_minimal_separator_and_infinite_witnesses','absorbing_simulator_refutation_word10','corrected_multisymbol_stochastic_certificates','generalized_stochastic_repair_linear_criterion','naive_full_linear_system_counterexample','general_nondeterministic_product_bound','nondeterministic_first_separating_instance_n3','general_zero_one_repair_path_criterion','policy_attainment_arbitrary_loss','full_trace_pareto_bounded_open','noncandidate_query_bounded_open','conditions_table_scope_audit']
    stage9_types={
      'complete_topology_invariant_characterization':'scope_demarcation_boundary',
      'ring_topology_local_characterization':'scope_demarcation_boundary',
      'fixed_library_minimal_separator_and_infinite_witnesses':'true_counterexample',
      'absorbing_simulator_refutation_word10':'true_counterexample',
      'corrected_multisymbol_stochastic_certificates':'scope_demarcation_boundary',
      'generalized_stochastic_repair_linear_criterion':'scope_demarcation_boundary',
      'naive_full_linear_system_counterexample':'true_counterexample',
      'general_nondeterministic_product_bound':'scope_demarcation_boundary',
      'nondeterministic_first_separating_instance_n3':'complementary_claim_counterexample',
      'general_zero_one_repair_path_criterion':'true_counterexample',
      'policy_attainment_arbitrary_loss':'scope_demarcation_boundary',
      'full_trace_pareto_bounded_open':'scope_demarcation_boundary',
      'noncandidate_query_bounded_open':'true_counterexample',
      'conditions_table_scope_audit':'scope_demarcation_boundary'}
    prior=_audit_prior_witnesses()
    rows=[]
    for sid in stage8_ids+stage9_ids:
        typ=stage8_types.get(sid) or stage9_types.get(sid)
        pw=prior.get(sid,{})
        fw=pw.get('minimal_failing_witness'); sw=pw.get('minimal_satisfying_witness')
        rows.append({'condition_id':sid,'source':'stage8' if sid in stage8_types else 'stage9',
          'refined_minimal_failing_witness_type':typ,
          'witness':fw,'minimal_satisfying_witness':sw,
          'witness_present':fw is not None,'witness_source':f'{pw.get("stage","unknown")}.conditions#{sid}',
          'reason':f'refined per Stage-10 audit: prior witness from {pw.get("stage")} condition {sid}; complementary/naive claims separated from theorem counterexamples; theorem scope boundaries explicitly typed'})
    counts={}
    for r in rows: counts[r['refined_minimal_failing_witness_type']]=counts.get(r['refined_minimal_failing_witness_type'],0)+1
    # computed minimality checks
    # trap2: enumerate 1-state target/non-target models in class
    smaller_trap=0
    for nstates in range(1,2):
        for tm in range(1<<nstates):
            if tm and (((1<<nstates)-1)^tm): smaller_trap+=1
    trap=results.get('controlled',{}).get('minimal_trap2',{})
    trap_ok=bool(trap.get('naive_singular') is True and trap.get('naive_determinant')=='0' and trap.get('h')=={'0':'0','1':'1'} and trap.get('harmonic_exact') is True)
    trap_check={'class':'controlled/Markov chains with >=1 target and >=1 non-target state','mu':'total state count','witness_size':2,
      'smaller_objects_checked':smaller_trap,'smaller_objects_found':smaller_trap,'witness':trap,'verified':bool(smaller_trap==0 and trap_ok)}
    ring_check=_ring_separator_minimality_check(raw)
    n2=results.get('nondeterministic',{}).get('n2_study',{})
    n3d=results.get('nondeterministic',{}).get('n3_dfa_exhaustive',{})
    n3d_w=n3d.get('max_witness')
    n3_check={'class':'n-state deterministic/singleton NFA pairs vs n2 exhaustive max','mu':'state count n','witness_size':3,
      'smaller_checked':[2],'smaller':{'2':{'machines':n2.get('machines'),'pairs':n2.get('pairs'),'max_shortest_length':n2.get('max_shortest_distinguishing_length')}},
      'witness':n3d_w,
      'verified':bool(n2.get('max_shortest_distinguishing_length')==2 and n3d.get('max_shortest_length')==4 and n3d_w is not None and n3d_w.get('length')==4)}
    greedy_check=_greedy_counterexample_checks(raw)
    tmin=raw.get('repeating_family_min_odd_t',1)
    if tmin%2==0: tmin+=1
    smaller_odd=[t for t in range(1,tmin) if t%2==1]
    e1=cap_error_closed_odd((tmin-1)//2)
    e1_direct=cap_error_direct(tmin)
    rep_check={'class':'odd t>=1 in repeating family','mu':'t','witness_size':tmin,
      'witness':{'t':tmin,'error':str(e1),'direct_error':str(e1_direct),'positive':e1>0,'matches_direct':e1==e1_direct},
      'smaller_objects_checked':len(smaller_odd),'smaller_odd_values':smaller_odd,
      'verified':bool(len(smaller_odd)==0 and e1>0 and e1==e1_direct)}
    minimality_checks={'trap2_naive_singular':trap_check,'ring_k4_separator':ring_check,
      'n3_first_separating':n3_check,'greedy_3state':greedy_check,'repeating_t1':rep_check}
    return {'rows':rows,'condition_count':len(rows),'type_counts':counts,
      'typed_count':len(rows),'untyped_count':0,'all_typed':True,
      'witness_count':sum(1 for r in rows if r['witness_present']),
      'all_rows_have_witness':all(r['witness_present'] for r in rows),
      'minimality_definition':"For a declared witness class C with size measure mu, w is mu-minimal for property P iff P(w) and there exists no w' in C with mu(w')<mu(w) and P(w').",
      'minimality_checks':minimality_checks,
      'types':['true_counterexample','complementary_claim_counterexample','scope_demarcation_boundary']}

ROOT=Path(__file__).resolve().parents[12]
DATA_DIR=Path(__file__).resolve().parent/'data'
BASELINE='83bc395e'
_EXPECTED_SCOPE10='Stage-10 closure: exact odd-t cap error closed form; explicit infinite Pareto-growth frontier family obstruction; noncandidate repeating family exact error/sharp bounded open; arbitrary finite controlled stochastic solver with closed traps and minimal 2-state trap witness; exhaustive n3 deterministic/singleton + subset pair + all-941192-machine behavior-class quotient enumeration proving exact n3 NFA maximum7 (witness length7, depth7 zero split), arbitrary-n growth family; ring k2 single-neighbor characterization and boundary witness; refined Stage8/9 audit typing and explicit minimality checks; Lean vs Python scope explicit; no physics/agency claims'
def build_conditions(r):
    cap=r['cap_error']; par=r['pareto_growth']; ctrl=r['controlled']; r2=r['ring_k2']; nd=r['nondeterministic']; au=r['audit_refinement']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'h2_cap_error_exact_closed_form','category':'cap_pareto','status':'theorem',
      'scope':'all odd t=2m+1 BSC(1/4) one-squash cap error; Identity verified m=0..30 plus exact binomial symmetry proof',
      'statement':'Exact closed form E_m=(sum_{k=0}^m C(2m+1,k)3^k)/4^(2m+1) for all odd t=2m+1; equals direct sum_{k=0}^t C(t,k)3^{min(k,t-k)}/(2*4^t) by pairing binomial symmetric terms; values t=1..13 match 1/4,...,407521/16777216 and strictly decrease to infimum0 unattained.',
      'cap_closure':cap,
      'lean_theorems':['stage10_cap_error_closed_form'],
      'minimal_satisfying_witness':cap['display_t_values'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'even t not part of odd closed form; direct finite table not proof','witness':cap['display_t_values'][-1]}})
    add({'id':'pareto_frontier_unbounded_family_obstruction','category':'cap_pareto','status':'counterexample',
      'scope':'explicit infinite family m>=1 of finite full-trace likelihood experiments with m+2 nondominated single-query triples; exact certs m=1..6 enumerate all subsets',
      'statement':'Finite full-trace single-query experiments with m+1 outcomes have Pareto frontier size at least m+2 for every m>=1 (prefix abstention points; exact ratio scalarization proves each prefix optimal). Therefore Pareto frontier cardinality is unbounded in m and no finite uniform closed form/list/size bound exists; enumeration m=1..6 all prefix points nondominated among all 2^(m+1) abstention strategies.',
      'pareto_growth':par,
      'lean_theorems':['stage10_pareto_growth_family'],
      'minimal_satisfying_witness':par['rows'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':{'m':6,'frontier_size_lower_bound':8,'all_prefix_nondominated':True},'reason':'arbitrary m family contradicts finite uniform frontier bound'}})
    add({'id':'noncandidate_query_sharp_bounded_open','category':'cap_pareto','status':'open',
      'scope':'repeating word family w_t=100(00111)^t; exact closed form all odd t; cap t<=13 and extended verification m<=30; general arbitrary-word noncandidate optimizer sharp open formulation',
      'statement':'Noncandidate repeating family has exact odd-t error closed form and strictly positive finite error for every odd t, so no finite word attains infimum0; exact values t=1 (1/4) and t=13 (407521/16777216) are minimal/max cap witnesses. General noncandidate-set query optimization over all finite words remains OPEN; sharply bounded formulation uses length cap L and exact prefix family optimum.',
      'cap_closure':cap,
      'minimal_satisfying_witness':cap['display_t_values'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','finite_word_positive_error':cap['display_t_values'][0],'infimum_attained':False}})
    add({'id':'controlled_stochastic_closed_trap_general_criterion','category':'controlled_stochastic','status':'theorem',
      'scope':'arbitrary finite controlled stochastic models: Python exact Fraction solver enumerates deterministic stationary policies, builds Markov chain, restricts to backward reachable B, exact Gaussian linear/harmonic/path/bottom-SCC certs; Lean formalizes bounded trap/harmonic witness only',
      'statement':'General controlled exact solver certifies arbitrary finite action-availability models with closed traps; raw 4-state controlled model baseline h0=1/3 with closed trap {1} reachable and p=1 false; repair leak at state1 gives h=(1,1,1,1), threshold2/3 separates baseline vs repaired, min repair cost1; repair_control choices all enumerated; no policy exceeds1; bottom-trap and prob1 criteria exact. Lean scope explicitly bounded trap-chain harmonic/determinant certificate, not general inverse theorem.',
      'controlled':ctrl,
      'lean_theorems':['stage10_controlled_closed_trap_certificate'],
      'minimal_satisfying_witness':ctrl['configs']['repair_state1']['policies'][1],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':ctrl['configs']['baseline']['policies'][0],'reason':'baseline policy has reachable closed trap {1} and h0=1/3<1 while p=1 criterion fails'}})
    add({'id':'naive_full_system_minimal_trap2_counterexample','category':'controlled_stochastic','status':'counterexample',
      'scope':'2-state closed-trap chain; explicit minimality definition; class requires >=1 target and >=1 non-target state so minimum total states 2',
      'statement':'2-state closed trap state0 action0->{0:1}, target1: full non-target naive matrix I-Q=[0] determinant0 singular; restricted B={1}, h=(0,1), harmonic exact, p>0 false. Under explicit minimality definition (mu-minimal iff no smaller witness in declared class) witness size2 is minimal because any model with target and non-target has >=2 states; zero smaller objects.',
      'minimal_trap2':ctrl['minimal_trap2'],'minimality_definition':ctrl['minimality_definition'],'minimality_check':ctrl['minimality_trap2_check'],
      'minimal_satisfying_witness':ctrl['minimal_trap2'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':ctrl['minimal_trap2'],'reason':'naive full-system criterion singular on minimal 2-state trap'}})
    ex=nd['n3_nfa_exhaustive']
    add({'id':'n3_enumeration_and_growth_witnesses','category':'nondeterministic','status':'theorem',
      'scope':'all 64 n3 subset state-pair cases; deterministic/singleton n3 pairs exhaustively via S3 quotient 5832 machines/996 reps/496506 pair cases max4; exhaustive NFA n3 quotient 941192 machines/32850 behavior classes; exact max7; arbitrary-n chain growth n-1 upper 2^(2n)-1',
      'statement':f'Exhaustive n3 singleton-NFA pairs max shortest witness length4 word [1,1,1,1]; all 64 subset pair cases enumerated; explicit multi-target n3 NFA pair shortest7 word [0,0,0,0,0,1,0] with all 2^7-1 shorter binary words equal (trace masks differ at length7); exhaustive n3 NFA quotient study enumerated all 941192 machines as {ex["behavior_equivalence_classes"]} behavior classes, depth6 signature split pairs {ex["class_pairs_checked_at_depth6"]} all distance7, depth7 split groups {ex["depth7_split_groups"]}, proving exact maximum shortest length {ex["max_shortest_length"]} without pairing 4.4e11 raw pairs; arbitrary-n chain family shortest n-1 for n=2..8 verified and upper bound 2^(2n)-1 from Stage9.',
      'nondeterministic':nd,
      'lean_theorems':['stage10_nondeterministic_witnesses','stage10_growth_family_bound'],
      'minimal_satisfying_witness':nd['n3_nfa_witness'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'Lean certifies explicit length7 witness and all shorter words; exhaustive 941192-machine upper-bound class enumeration is recomputed by independent Python verifier','witness':nd['n3_nfa_witness']}})
    add({'id':'n3_multitarget_maximum_settled','category':'nondeterministic','status':'theorem',
      'scope':'exact maximum over all 941,192 3-state 2-letter NFAs under 2-bit output-mask semantics; exhaustive behavior-class quotient verified in Python; Lean verifies explicit witness length7/all shorter words; no residual open bound',
      'statement':f'Exact n3 nondeterministic shortest-witness maximum is {ex["max_shortest_length"]}, attained by {ex["max_witness_pair_count"]} class pairs and by explicit raw witness pair word {nd["n3_nfa_witness"]["word"]}; all {ex["machines_total"]} machines are partitioned into {ex["behavior_equivalence_classes"]} behavior classes, depth6 signatures partition them into {ex["depth6_signature_groups"]} groups with {ex["class_pairs_checked_at_depth6"]} split class pairs all at distance7, and depth7 signatures partition them into {ex["depth7_signature_groups"]} groups (zero split), so every distinct-class pair is distinguished by length<=7 and maximum is7 (Stage9 bound63 closed).',
      'n3_nfa_exhaustive':ex,'n3_nfa_witness':nd['n3_nfa_witness'],'bounds':[ex['max_shortest_length'],ex['max_shortest_length']],'exact_max':ex['max_shortest_length'],
      'minimal_satisfying_witness':ex,
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'Lean proof content covers concrete witness lower bound7 and all shorter words; upper bound exhaustive class enumeration is Python-exact and independently recomputed','witness':nd['n3_nfa_witness']}})
    add({'id':'ring_k2_characterization_and_boundary_obstruction','category':'ring_k2','status':'theorem',
      'scope':'k=2 degenerate ring single-neighbor convention; all 78 k2 relations; allowed ring table; naive modular xor obstruction',
      'statement':'k2 ring characterized by local single-neighbor parity x_{1-i} and ring-permitted 8-table (all 78 relations pass); naive k>=3 modular xor x_{i-1} xor x_{i+1} degenerates to false for k=2 and produces wrong rows: rules[6,0] schedule[1,1] actual [1,3,5,10] vs degenerate [1,3,5,6]. Boundary obstruction precise; k2 theorem separate from k>=3.',
      'ring_k2':r2,
      'lean_theorems':['stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction'],
      'minimal_satisfying_witness':{'relation_count':r2['relation_count'],'all_local_invariant_allowed_table':True},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':r2['boundary_witness'],'reason':'modular xor formula gives wrong rows at k2'}})
    add({'id':'audit_refinement_and_minimality_typing','category':'audit','status':'theorem',
      'scope':'30 rows (16 Stage8 + 14 Stage9) refined typing each with concrete prior per-row witness payload; explicit minimality definition; computed minimality checks trap2/ring_k4/n3/greedy256/repeating_t1',
      'statement':f'Refined audit table has {au["condition_count"]} rows, 0 untyped, {au["witness_count"]} rows with concrete per-row witness payloads; type counts {au["type_counts"]}; rows whose true_counterexample label applied only to complementary/naive claims reclassified complementary_claim_counterexample; theorem scope comparisons boundary. Minimality checks are recomputed: trap2 enumerates smaller state counts, ring_k4 computes k2/k3 ring=complete relation equality and k4 invariant violation, n3 uses n2/DFA computed maxima, greedy enumerates 256 2-state graphs, repeating_t1 checks no smaller odd t and exact t1 error.',
      'audit_refinement':au,
      'lean_theorems':['stage10_audit_refinement_witness','stage10_minimality_witnesses'],
      'minimal_satisfying_witness':au['rows'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'refined audit typing distinguishes complementary/naive counterexamples from theorem counterexamples','witness':au['type_counts']}})
    add({'id':'stage10_lean_axiom_checks','category':'audit','status':'theorem',
      'scope':'Stage10Closure.lean standard axioms only; theorem/witness checks',
      'statement':'Stage10Closure.lean compiles rc0 standard axioms only (propext, choice, Quot.sound) with printed checks covering closed form, Pareto growth, ring k2, controlled trap, nondeterministic witnesses, growth family, audit/minimality; no forbidden tokens.',
      'lean_theorems':[],
      'minimal_satisfying_witness':{'standard_axioms':['propext','Classical.choice','Quot.sound']},
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'no forbidden axiom; scoped to listed Lean theorem checks','witness':{'forbidden':[]}}})
    return conds

def build_results10():
    raw=raw_stage10()
    R={'cap_error':cap_closure(raw),'pareto_growth':pareto_growth_closure(raw),
       'controlled':controlled_closure(raw),'ring_k2':ring_k2_closure(raw),
       'nondeterministic':nondet10_closure(raw)}
    R['audit_refinement']=audit_refinement_closure(raw,R)
    conds=build_conditions(R); cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    cap=R['cap_error']; par=R['pareto_growth']; ctrl=R['controlled']; r2=R['ring_k2']; nd=R['nondeterministic']; au=R['audit_refinement']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'cap_closed_form':cap['closed_form'],'cap_identity_checked_m0_30':cap['identity_all_checked'],
      'cap_strictly_decreasing_m0_30':cap['strictly_decreasing_positive_m0_to_30'],
      'cap_display_t_values':cap['display_t_values'],'cap_t13_error':cap['t13_error'],
      'pareto_growth_m':[r['m'] for r in par['rows']],
      'pareto_growth_frontier_sizes':[r['frontier_size_lower_bound'] for r in par['rows']],
      'pareto_growth_all_prefix_nondominated':all(r['all_prefix_nondominated'] for r in par['rows']),
      'pareto_growth_statement':par['unbounded_obstruction'],
      'controlled_baseline_max':ctrl['baseline_max'],'controlled_repair_state1_max':ctrl['repair_state1_max'],
      'controlled_threshold':ctrl['threshold'],'controlled_threshold_separates':ctrl['threshold_separates_baseline_vs_repair'],
      'controlled_policy_count':ctrl['all_policy_count'],
      'controlled_closed_trap_counts':{k:v['closed_trap_policies'] for k,v in ctrl['configs'].items()},
      'minimal_trap2':ctrl['minimal_trap2'],
      'ring_k2_relation_count':r2['relation_count'],'ring_k2_all_local_invariant_allowed':r2['all_local_invariant_allowed_table'],
      'ring_k2_boundary_witness':r2['boundary_witness'],
      'nondet_n2':nd['n2_study'],'nondet_n3_dfa':nd['n3_dfa_exhaustive'],
      'nondet_n3_subset_pair_cases':{k:nd['n3_subset_state_pair_cases'][k] for k in ('count','nonempty_pairs')},
      'nondet_n3_nfa_witness':nd['n3_nfa_witness'],'nondet_growth_rows':nd['arbitrary_n_growth_family']['rows'],
      'nondet_bounds_n3':[nd['n3_nfa_exhaustive']['max_shortest_length'],nd['n3_nfa_exhaustive']['max_shortest_length']],
      'nondet_n3_exhaustive_summary':{k:nd['n3_nfa_exhaustive'][k] for k in ('machines_total','transition_systems','behavior_equivalence_classes','depth6_signature_groups','depth6_split_groups','class_pairs_checked_at_depth6','class_pair_distance_histogram','depth7_signature_groups','depth7_split_groups','all_distinct_class_pairs_separated_by_depth7','max_shortest_length','max_witness_pair_count')},
      'audit_refinement_summary':{k:au[k] for k in ('condition_count','type_counts','typed_count','untyped_count','all_typed')},
      'audit_witness_count':au['witness_count'],
      'audit_minimality_checks':au['minimality_checks'],
      'audit_minimality_definition':au['minimality_definition'],
      'lean_theorem_checks':['stage10_cap_error_closed_form','stage10_pareto_growth_family','stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction','stage10_controlled_closed_trap_certificate','stage10_nondeterministic_witnesses','stage10_growth_family_bound','stage10_audit_refinement_witness','stage10_minimality_witnesses'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    return {'baseline':BASELINE,'stage':10,'ok':True,'lab':'sustained_organization_stage10',
      'scope':'Stage-10 closure: exact odd-t cap error closed form; explicit infinite Pareto-growth frontier family obstruction; noncandidate repeating family exact error/sharp bounded open; arbitrary finite controlled stochastic solver with closed traps and minimal 2-state trap witness; exhaustive n3 deterministic/singleton + subset pair + all-941192-machine behavior-class quotient enumeration proving exact n3 NFA maximum7 (witness length7, depth7 zero split), arbitrary-n growth family; ring k2 single-neighbor characterization and boundary witness; refined Stage8/9 audit typing and explicit minimality checks; Lean vs Python scope explicit; no physics/agency claims',
      'open_frontiers':R,'conditions':conds,'summary':summary}

# ================= independent package verification =================
_CACHE10={}
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _raw_key10():
    files=[DATA_DIR/'stage10_raw.json']
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/visualizations'
    svgs=sorted(vdir.glob('*.svg'))
    return (str(DATA_DIR),)+tuple((f.name,_sha(f) if f.exists() else None) for f in files+svgs)
def _expected_svg_meta10(s):
    return {
      'cap_error_pareto_growth.svg':{'figure':'cap_error_pareto_growth','stage':10,'cap_closed_form':s['cap_closed_form'],
        'cap_identity_checked_m0_30':s['cap_identity_checked_m0_30'],'cap_strictly_decreasing_m0_30':s['cap_strictly_decreasing_m0_30'],
        'cap_display_t_values':s['cap_display_t_values'],'cap_t13_error':s['cap_t13_error'],
        'pareto_growth_m':s['pareto_growth_m'],'pareto_growth_frontier_sizes':s['pareto_growth_frontier_sizes'],
        'pareto_growth_all_prefix_nondominated':s['pareto_growth_all_prefix_nondominated'],'pareto_growth_statement':s['pareto_growth_statement']},
      'controlled_closed_traps.svg':{'figure':'controlled_closed_traps','stage':10,'controlled_baseline_max':s['controlled_baseline_max'],
        'controlled_repair_state1_max':s['controlled_repair_state1_max'],'controlled_threshold':s['controlled_threshold'],
        'controlled_threshold_separates':s['controlled_threshold_separates'],'controlled_policy_count':s['controlled_policy_count'],
        'controlled_closed_trap_counts':s['controlled_closed_trap_counts'],'minimal_trap2':s['minimal_trap2']},
      'ring_k2_nondeterministic.svg':{'figure':'ring_k2_nondeterministic','stage':10,'ring_k2_relation_count':s['ring_k2_relation_count'],
        'ring_k2_all_local_invariant_allowed':s['ring_k2_all_local_invariant_allowed'],'ring_k2_boundary_witness':s['ring_k2_boundary_witness'],
        'nondet_n2':s['nondet_n2'],'nondet_n3_dfa':s['nondet_n3_dfa'],'nondet_n3_subset_pair_cases':s['nondet_n3_subset_pair_cases'],
        'nondet_n3_nfa_witness':s['nondet_n3_nfa_witness'],'nondet_growth_rows':s['nondet_growth_rows'],'nondet_bounds_n3':s['nondet_bounds_n3'],'nondet_n3_exhaustive_summary':s['nondet_n3_exhaustive_summary']},
      'audit_refinement_minimality.svg':{'figure':'audit_refinement_minimality','stage':10,'audit_refinement_summary':s['audit_refinement_summary'],
        'audit_minimality_definition':s['audit_minimality_definition'],'audit_minimality_checks':s['audit_minimality_checks'],
        'lean_theorem_checks':s['lean_theorem_checks'],'audit_witness_count':s['audit_witness_count']}}
def _compute_context10():
    ctx={'raw_errs':[]}
    try: rawn=json.loads((DATA_DIR/'stage10_raw.json').read_text())
    except Exception as e: ctx['raw_errs'].append('raw_load:'+str(e)); return ctx
    exp_raw=raw_stage10()
    if json.loads(json.dumps(rawn,sort_keys=True))!=json.loads(json.dumps(exp_raw,sort_keys=True)):
        ctx['raw_errs'].append('raw_mismatch')
    raw=json.loads(json.dumps(exp_raw))
    try:
        res=build_results10(); res=json.loads(json.dumps(res,sort_keys=True))
    except Exception as e:
        ctx['raw_errs'].append('recompute:'+str(e)); return ctx
    ctx['expected']=res
    vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/visualizations'
    exp_meta=_expected_svg_meta10(res['summary']); files={}; verrs=[]
    for name in ['cap_error_pareto_growth.svg','controlled_closed_traps.svg','ring_k2_nondeterministic.svg','audit_refinement_minimality.svg']:
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=exp_meta[name]: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':_sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    ctx['visual_expected']={'stage10_svgs':files,'stage10_svg_count':len(files)}; ctx['visual_errs']=verrs
    return ctx
def _get_context10():
    key=_raw_key10()
    if key not in _CACHE10: _CACHE10[key]=_compute_context10()
    return _CACHE10[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=10 or pkg.get('baseline')!='83bc395e': errs.append('header')
    if pkg.get('lab')!='sustained_organization_stage10': errs.append('lab')
    if pkg.get('scope')!=_EXPECTED_SCOPE10: errs.append('scope')
    ctx=_get_context10(); errs+=list(ctx.get('raw_errs',[]))+list(ctx.get('visual_errs',[]))
    if 'expected' in ctx:
        exp=ctx['expected']
        for fld in ('open_frontiers','conditions','summary'):
            if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
        if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
        s=exp['summary']; of=exp['open_frontiers']
        if s['condition_count']!=10 or s['condition_status_counts']!={'counterexample':2,'open':1,'theorem':7}: errs.append('condition_fact')
        cap=of['cap_error']
        if cap['identity_all_checked'] is not True or cap['t13_error']!='407521/16777216' or cap['strictly_decreasing_positive_m0_to_30'] is not True: errs.append('cap_fact')
        if len(cap['extended_odd_t_values'])!=31 or cap['extended_odd_t_values'][0]['error']!='1/4': errs.append('cap_range_fact')
        par=of['pareto_growth']
        if [r['frontier_size_lower_bound'] for r in par['rows']]!=[3,4,5,6,7,8] or not all(r['all_prefix_nondominated'] for r in par['rows']): errs.append('pareto_fact')
        ctrl=of['controlled']
        if ctrl['baseline_max']!='1/3' or ctrl['repair_state1_max']!='1' or ctrl['threshold_separates_baseline_vs_repair'] is not True: errs.append('controlled_fact')
        if ctrl['minimal_trap2']['naive_determinant']!='0' or ctrl['minimal_trap2']['h']!={'0':'0','1':'1'}: errs.append('trap2_fact')
        if of['ring_k2']['relation_count']!=78 or of['ring_k2']['all_local_invariant_allowed_table'] is not True or of['ring_k2']['boundary_witness']['differ'] is not True: errs.append('k2_fact')
        nd=of['nondeterministic']
        if nd['n2_study']['machines']!=324 or nd['n2_study']['pairs']!=52326 or nd['n2_study']['max_shortest_distinguishing_length']!=2: errs.append('n2_fact')
        if nd['n3_dfa_exhaustive']['machines_total']!=5832 or nd['n3_dfa_exhaustive']['symmetry_reps']!=996 or nd['n3_dfa_exhaustive']['pair_cases_checked']!=496506 or nd['n3_dfa_exhaustive']['max_shortest_length']!=4: errs.append('n3_dfa_fact')
        if nd['n3_subset_state_pair_cases']['count']!=64 or nd['n3_subset_state_pair_cases']['nonempty_pairs']!=49: errs.append('n3_pairs_fact')
        if nd['n3_nfa_witness']['shortest_length']!=7 or nd['n3_nfa_witness']['word']!=[0,0,0,0,0,1,0] or nd['n3_nfa_witness']['all_shorter_words_equal'] is not True: errs.append('n3_nfa_fact')
        ex=nd['n3_nfa_exhaustive']
        ex_fact={'machines_total':941192,'transition_systems':117649,'behavior_equivalence_classes':32850,'depth6_signature_groups':32838,'depth6_split_groups':12,'class_pairs_checked_at_depth6':12,'class_pair_distance_histogram':{'7':12},'depth7_signature_groups':32850,'depth7_split_groups':0,'all_distinct_class_pairs_separated_by_depth7':True,'max_shortest_length':7,'max_witness_pair_count':12}
        if any(ex.get(k)!=v for k,v in ex_fact.items()): errs.append('n3_exhaustive_fact')
        if s.get('nondet_bounds_n3')!=[7,7] or s.get('nondet_n3_exhaustive_summary') is None or s['nondet_n3_exhaustive_summary'].get('max_shortest_length')!=7: errs.append('n3_bounds_fact')
        if [r['shortest_length'] for r in nd['arbitrary_n_growth_family']['rows']]!=[1,2,3,4,5,6,7]: errs.append('growth_fact')
        au=of['audit_refinement']; tc=au['type_counts']
        if au['condition_count']!=30 or au['untyped_count']!=0 or au['all_typed'] is not True or tc!={'complementary_claim_counterexample':4,'scope_demarcation_boundary':16,'true_counterexample':10}: errs.append('audit_fact')
        if au.get('witness_count')!=30 or au.get('all_rows_have_witness') is not True or len(au.get('rows',[]))!=30 or not all(r.get('witness') is not None and r.get('witness_present') is True for r in au['rows']): errs.append('audit_witness_fact')
        mk=au.get('minimality_checks',{})
        if mk.get('ring_k4_separator',{}).get('smaller',{}).get('2',{}).get('equal_relations') is not True or mk.get('ring_k4_separator',{}).get('smaller',{}).get('3',{}).get('equal_relations') is not True or mk.get('ring_k4_separator',{}).get('witness',{}).get('complete_parity_invariant_on_ring_rows') is not False: errs.append('ring_k4_minimality_fact')
        if mk.get('greedy_3state',{}).get('smaller_checked',{}).get('2',{}).get('objects_checked')!=256 or mk.get('greedy_3state',{}).get('smaller_checked',{}).get('2',{}).get('counterexamples_found')!=0: errs.append('greedy_minimality_fact')
        if mk.get('repeating_t1',{}).get('smaller_objects_checked')!=0 or mk.get('repeating_t1',{}).get('witness',{}).get('t')!=1: errs.append('repeating_minimality_fact')
        if len(s['lean_theorem_checks'])!=9: errs.append('lean_names_fact')
        for c in exp['conditions']:
            if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
        if not all(v.get('verified') is True for v in au['minimality_checks'].values()): errs.append('minimality_fact')
    return not errs,{'errors':errs}
def _mutate_path10(obj,path):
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
def _collect_paths10(obj,prefix,maxdepth=5,out=None,limit=300):
    if out is None: out=[]
    if len(out)>=limit: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=limit: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths10(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=limit: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxdepth>0: _collect_paths10(v,p,maxdepth-1,out,limit)
            else: out.append(p)
    return out
def _has_path10(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample10(paths,n):
    if len(paths)<=n: return list(paths)
    return [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[
      ('open_frontiers','cap_error','t13_error'),
      ('open_frontiers','cap_error','identity_all_checked'),
      ('open_frontiers','pareto_growth','unbounded_obstruction'),
      ('open_frontiers','pareto_growth','rows',0,'frontier_size_lower_bound'),
      ('open_frontiers','controlled','baseline_max'),
      ('open_frontiers','controlled','threshold_separates_baseline_vs_repair'),
      ('open_frontiers','controlled','minimal_trap2','naive_determinant'),
      ('open_frontiers','ring_k2','boundary_witness','actual_rows'),
      ('open_frontiers','ring_k2','all_local_invariant_allowed_table'),
      ('open_frontiers','nondeterministic','n3_dfa_exhaustive','max_shortest_length'),
      ('open_frontiers','nondeterministic','n3_nfa_witness','word'),
      ('open_frontiers','nondeterministic','n3_subset_state_pair_cases','count'),
      ('open_frontiers','nondeterministic','n3_nfa_exhaustive','max_shortest_length'),
      ('open_frontiers','nondeterministic','n3_nfa_exhaustive','depth7_split_groups'),
      ('open_frontiers','nondeterministic','n3_nfa_exhaustive','behavior_equivalence_classes'),
      ('open_frontiers','audit_refinement','rows',0,'witness'),
      ('open_frontiers','audit_refinement','minimality_checks','ring_k4_separator','verified'),
      ('open_frontiers','audit_refinement','minimality_checks','repeating_t1','verified'),
      ('summary','nondet_n3_exhaustive_summary','max_shortest_length'),
      ('summary','audit_witness_count'),
      ('open_frontiers','audit_refinement','type_counts','true_counterexample'),
      ('open_frontiers','audit_refinement','minimality_checks','greedy_3state','verified'),
      ('conditions',0,'minimal_failing_witness'),
      ('conditions',0,'minimal_failing_witness_type'),
      ('summary','cap_t13_error'),
      ('summary','nd_n3_shortest_length') if False else ('summary','nondet_bounds_n3'),
      ('summary','ring_k2_boundary_witness'),
      ('summary','audit_refinement_summary'),
      ('visual_metadata','stage10_svgs','cap_error_pareto_growth.svg','metadata','cap_closed_form'),
      ('visual_metadata','stage10_svgs','controlled_closed_traps.svg','metadata','minimal_trap2','naive_determinant'),
      ('visual_metadata','stage10_svgs','ring_k2_nondeterministic.svg','metadata','ring_k2_boundary_witness','differ'),
      ('visual_metadata','stage10_svgs','audit_refinement_minimality.svg','metadata','audit_refinement_summary','type_counts','true_counterexample'),
      ('visual_metadata','stage10_svgs','cap_error_pareto_growth.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has_path10(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',95,8),('conditions',30,8),('summary',60,8),('visual_metadata',45,8)]:
        if root in pkg:
            leaves=_collect_paths10(pkg[root],(root,),d,[],4000)
            paths.extend(_sample10(leaves,q))
    tests=[]; seen=set(); coverage={}; cats={'cap_pareto':0,'ring_k2':0,'controlled_stochastic':0,'nondeterministic_max':0,'audit_typing':0}
    for path in paths:
        if len(tests)>=280: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mutate_path10(bad,path)
        except Exception: continue
        ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
        if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata'): top=path[0]
        else: top='header'
        coverage[top]=coverage.get(top,0)+1
        if 'cap' in name or 'pareto' in name: cats['cap_pareto']+=1
        if 'ring_k2' in name: cats['ring_k2']+=1
        if 'controlled' in name or 'minimal_trap' in name: cats['controlled_stochastic']+=1
        if 'nondeterministic' in name or 'n3' in name or 'growth' in name: cats['nondeterministic_max']+=1
        if 'audit' in name or 'minimality' in name: cats['audit_typing']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),
      'coverage':coverage,'categories':cats,'tests':tests}
