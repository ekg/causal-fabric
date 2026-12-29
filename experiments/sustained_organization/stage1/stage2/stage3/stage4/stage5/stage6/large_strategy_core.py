"""Stage-6 large-hidden-class (n=9..12) exact adaptive strategy optimization and noisy partial-control tradeoffs."""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache
from itertools import product
import hashlib, json

TARGET_WORD='010000'
QUERY_LENGTHS=(3,4,5)

def raw_problems():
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
    return {'schema':'stage6-large-strategy-v1','patterns':['all','parity'],'query_lengths':list(QUERY_LENGTHS),
            'target_word':TARGET_WORD,'noise_eps':[1,4],'machines':machines}

def ls_action_available(pattern,state,a):
    if pattern=='all': return True
    if pattern=='parity': return (state%2)==a
    raise ValueError(pattern)
def ls_trace_blocked(machine,pattern,word):
    delta=machine['delta']; out=machine['output']; s=0; seq=[str(out[s])]
    for ch in word:
        a=int(ch)
        if not ls_action_available(pattern,s,a): seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def ls_query_pool():
    return [''.join(p) for L in QUERY_LENGTHS for p in product('01',repeat=L)]
def ls_pareto(items):
    uniq={}
    for it in items:
        key=(it[0],it[1],it[2])
        if key not in uniq: uniq[key]=it
    arr=list(uniq.values()); out=[]
    for i,it in enumerate(arr):
        if not any(j!=i and all(ot[k]<=it[k] for k in range(3)) and any(ot[k]<it[k] for k in range(3)) for j,ot in enumerate(arr)):
            out.append(it)
    return sorted(out,key=lambda x:(x[0],x[1],x[2]))
def ls_frac_entry(q,e,a):
    return {'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
            'expected_queries_fraction':[q.numerator,q.denominator],'error_fraction':[e.numerator,e.denominator],
            'abstention_fraction':[a.numerator,a.denominator]}
def deterministic_strategy_study(raw,pattern,target_label,max_budget=3):
    ids=sorted(raw['machines'])
    pool=ls_query_pool()
    traces={cid:[ls_trace_blocked(raw['machines'][cid],pattern,w) for w in pool] for cid in ids}
    vals=[raw['machines'][cid][target_label] for cid in ids]
    N=len(ids); full=(1<<N)-1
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
            vals_d=[]; ok=True
            for g in groups.values():
                d,q=minimax(g)
                if d is None: ok=False; break
                vals_d.append(d)
            if ok:
                cand=1+max(vals_d)
                if best is None or cand<best:
                    best=cand; bestq=qi
        return (best,bestq)
    md_root,firstq=minimax(full)
    mm={'minimax_depth':md_root,'optimal_first_query':(pool[firstq] if firstq is not None else None),
        'unidentifiable_pair_count':sum(1 for i in range(N) for j in range(i+1,N) if traces[ids[i]]==traces[ids[j]]),
        'indistinguishable_pairs':[[ids[i],ids[j]] for i in range(N) for j in range(i+1,N) if traces[ids[i]]==traces[ids[j]]]}
    labels=sorted(set(vals))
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
        inds=[i for i in range(N) if (mask>>i)&1]
        mass=Fraction(len(inds),N); items=[]
        items.append((Fraction(0),Fraction(0),mass,{'action':'abstain'}))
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
                    combos=ls_pareto(new)
                for q,e,a,ch in combos:
                    items.append((mass+q,e,a,{'action':'query','query':pool[qi],'branches':ch}))
        return tuple(ls_pareto(items))
    budgets={}
    for B in range(0,max_budget+1):
        fr=dp(full,B)
        rows=[]
        for q,e,a,tree in fr:
            row=ls_frac_entry(q,e,a); row['policy']=tree; rows.append(row)
        zero_err=[Fraction(r['abstention_probability']) for r in rows if Fraction(r['error_probability'])==0]
        budgets[str(B)]={'budget':B,'frontier_size':len(rows),'frontier':rows,
          'min_expected_queries_no_abstain':next((r['expected_queries'] for r in rows if r['abstention_probability']=='0'),None),
          'min_abstention_at_zero_error':(str(min(zero_err)) if zero_err else None)}
    dominated_pairs=0
    for B in budgets:
        fr=budgets[B]['frontier']
        for i in range(len(fr)):
            for j in range(len(fr)):
                if i!=j and all(Fraction(fr[j][k])<=Fraction(fr[i][k]) for k in ('expected_queries','error_probability','abstention_probability')) and any(Fraction(fr[j][k])<Fraction(fr[i][k]) for k in ('expected_queries','error_probability','abstention_probability')):
                    dominated_pairs+=1
    minimax_lower=(mm['minimax_depth']==lower_depth) if mm['minimax_depth'] is not None else (lower_depth is None)
    cert={'minimax_upper':mm['minimax_depth'],'minimax_lower':lower_depth,'minimax_gap':0 if minimax_lower else None,
      'frontier_undominated':dominated_pairs==0,'frontier_dominated_pairs':dominated_pairs,
      'terminal_actions_per_state':len(labels)+1,'queries_enumerated_per_state':len(pool),
      'all_predictions_and_queries_enumerated':True,
      'exhaustive_frontier_gap':0 if (dominated_pairs==0 and minimax_lower) else None}
    return {'pattern':pattern,'target_label':target_label,'hypothesis_count':N,'query_count':len(pool),
      'minimax':mm,'budgets':budgets,'dp_state_bound':int(2**N*(max_budget+1)),
      'optimality_certificate':cert,
      'optimality_scope':'exhaustive dynamic program over all hypothesis subsets and remaining budgets; terminal actions include abstain and prediction of every target label (including errorful predictions on non-homogeneous subsets); independent minimax lower-bound recursion checks no smaller-depth tree exists'}
def noisy_pair_study(raw,pattern,max_budget=2,eps=Fraction(1,4)):
    pool=ls_query_pool(); ids=['n12_v0','n12_v1']
    # final-output-symbol channel: trace ends B deterministically, else BSC(eps) on final output bit
    qs=[]
    for w in pool:
        t0=ls_trace_blocked(raw['machines'][ids[0]],pattern,w); t1=ls_trace_blocked(raw['machines'][ids[1]],pattern,w)
        def dist(tr):
            ch=tr[-1]
            if ch=='B': return {'B':Fraction(1)}
            b=int(ch); return {str(b):1-eps,str(1-b):eps}
        d0=dist(t0); d1=dist(t1); outs=sorted(set(d0)|set(d1))
        qs.append((w,d0,d1,outs,t0,t1))
    @lru_cache(None)
    def dp(l0,l1,rem):
        items=[(Fraction(0),l1,Fraction(0),{'action':'predict0'}),(Fraction(0),l0,Fraction(0),{'action':'predict1'}),(Fraction(0),Fraction(0),l0+l1,{'action':'abstain'})]
        if rem>0:
            for w,d0,d1,outs,t0,t1 in qs:
                branches=[]
                for o in outs:
                    p0=d0.get(o,Fraction(0)); p1=d1.get(o,Fraction(0))
                    if p0==0 and p1==0: continue
                    branches.append((o,dp(l0*p0,l1*p1,rem-1)))
                combos=[(Fraction(0),Fraction(0),Fraction(0),[])]
                for o,bs in branches:
                    new=[]
                    for q,e,a,ch in combos:
                        for bq,be,ba,tree in bs:
                            new.append((q+bq,e+be,a+ba,ch+[(o,tree)]))
                    combos=ls_pareto(new)
                mass=l0+l1
                for q,e,a,ch in combos:
                    items.append((mass+q,e,a,{'action':'query','query':w,'branches':ch}))
        return tuple(ls_pareto(items))
    budgets={}
    for B in range(0,max_budget+1):
        fr=dp(Fraction(1,2),Fraction(1,2),B)
        rows=[]
        for q,e,a,tree in fr:
            row=ls_frac_entry(q,e,a); row['policy']=tree; rows.append(row)
        budgets[str(B)]={'budget':B,'frontier_size':len(rows),'frontier':rows,
          'min_error_no_abstain':min((r['error_probability'] for r in rows if r['abstention_probability']=='0'),default=None)}
    # distances of final output / full trace across query pool
    details=[]
    for w in pool:
        t0=ls_trace_blocked(raw['machines'][ids[0]],pattern,w); t1=ls_trace_blocked(raw['machines'][ids[1]],pattern,w)
        details.append((w,t0,t1))
    diff_full=[w for w,t0,t1 in details if t0!=t1]
    diff_final=[w for w,t0,t1 in details if t0[-1]!=t1[-1]]
    dominated_pairs=0; lower_bound_ok=True
    for B in budgets:
        fr=budgets[B]['frontier']
        for i in range(len(fr)):
            q=Fraction(fr[i]['expected_queries']); e=Fraction(fr[i]['error_probability']); a=Fraction(fr[i]['abstention_probability'])
            if len(diff_final)==0 and e < (1-a)/2: lower_bound_ok=False
            for j in range(len(fr)):
                if i!=j:
                    qj=Fraction(fr[j]['expected_queries']); ej=Fraction(fr[j]['error_probability']); aj=Fraction(fr[j]['abstention_probability'])
                    if qj<=q and ej<=e and aj<=a and (qj<q or ej<e or aj<a): dominated_pairs+=1
    cert={'frontier_undominated':dominated_pairs==0,'frontier_dominated_pairs':dominated_pairs,
      'terminal_actions':['predict0','predict1','abstain'],'queries_enumerated_per_state':len(pool),
      'zero_distance_bayes_error_lower_bound_ok':lower_bound_ok,
      'exhaustive_frontier_gap':0 if (dominated_pairs==0 and lower_bound_ok) else None}
    return {'pattern':pattern,'pair':ids,'hypothesis_count':2,'query_count':len(pool),
      'channel':{'scope':'noisy final output symbol per query: blocked trace ending B deterministic; otherwise binary symmetric channel eps=1/4 on final output bit; full trace not claimed','eps':str(eps)},
      'full_trace_distinguishable_queries':len(diff_full),'final_output_distinguishable_queries':len(diff_final),
      'first_final_output_distinguishing_query':(diff_final[0] if diff_final else None),
      'zero_distance_pair_unresolvable_by_any_finite_budget':bool(len(diff_full)==0),
      'budgets':budgets,'optimality_certificate':cert,
      'optimality_scope':'exhaustive Pareto dynamic program over rational posterior likelihood states and remaining budgets; terminal actions all included; zero-distance parity lower bound error>=(1-abstention)/2 checked'}
def solve_large_strategy(raw):
    ids=sorted(raw['machines'])
    # validate raw machine definitions
    if len(ids)!=8 or sorted(int(c.split('_v')[0][1:]) for c in ids if c.endswith('_v0'))!=[9,10,11,12]:
        raise ValueError('raw large strategy machine set mismatch')
    det={}
    for pattern in ('all','parity'):
        det[pattern]={'base':deterministic_strategy_study(raw,pattern,'base_index',3),
                      'variant':deterministic_strategy_study(raw,pattern,'variant',3)}
    noisy={}
    for pattern in ('all','parity'):
        noisy[pattern]=noisy_pair_study(raw,pattern,2)
    # explicit witnesses/lower bounds
    allv=det['all']['variant']; parv=det['parity']['variant']
    allb=det['all']['base']; parb=det['parity']['base']
    facts={
      'all_base_minimax_depth':allb['minimax']['minimax_depth'],
      'parity_base_minimax_depth':parb['minimax']['minimax_depth'],
      'all_variant_minimax_depth':allv['minimax']['minimax_depth'],
      'parity_variant_minimax_depth':parv['minimax']['minimax_depth'],
      'parity_variant_indistinguishable_pairs':parv['minimax']['indistinguishable_pairs'],
      'parity_variant_unidentifiable':parv['minimax']['minimax_depth'] is None,
      'all_variant_budget2_min_abstention':allv['budgets']['2']['min_abstention_at_zero_error'],
      'parity_variant_budget2_min_abstention':parv['budgets']['2']['min_abstention_at_zero_error'],
      'noisy_all_budget2_frontier_size':noisy['all']['budgets']['2']['frontier_size'],
      'noisy_parity_budget2_frontier_size':noisy['parity']['budgets']['2']['frontier_size'],
      'noisy_parity_zero_distance':noisy['parity']['zero_distance_pair_unresolvable_by_any_finite_budget'],
      'noisy_all_final_output_distinguishable_queries':noisy['all']['final_output_distinguishable_queries'],
      'noisy_parity_final_output_distinguishable_queries':noisy['parity']['final_output_distinguishable_queries']}
    raw_hash=hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    det_certs=[det[p][t]['optimality_certificate'] for p in ('all','parity') for t in ('base','variant')]
    noisy_certs=[noisy[p]['optimality_certificate'] for p in ('all','parity')]
    overall_ok=all(c['exhaustive_frontier_gap']==0 and c['frontier_undominated'] for c in det_certs+noisy_certs)
    return {'raw_sha256':raw_hash,'machine_ids':ids,'n_states':[9,10,11,12],
      'deterministic':det,'noisy_pair':noisy,'facts':facts,
      'overall_optimality_certificate':{'all_subcertificates_ok':overall_ok,
        'deterministic_gaps':[c['exhaustive_frontier_gap'] for c in det_certs],
        'minimax_gaps':[c['minimax_gap'] for c in det_certs],
        'noisy_gaps':[c['exhaustive_frontier_gap'] for c in noisy_certs],
        'overall_gap':0 if overall_ok else None},
      'scope':'finite candidate set of 8 explicit machines n=9..12 (two variants each); 56 length-3/4/5 words; blocked-aware state-dependent partial control all/parity; deterministic blocked-trace exact DP and noisy final-output BSC pair exact Pareto DP; bounded finite-problem optimality gap 0'}
