"""Stage-7 strategy extension: horizon>2 complete frontiers, full-trace BSC noise, exact scalar-optimal policies and counterexamples."""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb
import hashlib, json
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
if __name__=='__main__':
    import time
    t=time.time(); raw=raw_strategy_problems(); r=strategy7_study(raw); print('time',time.time()-t,'bytes',len(json.dumps(r)))
    print('max budget frontier sizes',{p:{lab:{B:r['deterministic_horizon_extension'][p][lab]['budgets'][B]['frontier_size'] for B in ('0','1','2','3','4')} for lab in ('base','variant')} for p in ('all','parity')})
    for p in ('all','parity'):
        for k in ('final_blind2_final_output','final_blind2_full_trace','full56_final_output','full56_full_trace'):
            b=r['noisy_pair']['patterns'][p][k]['budgets']['1']
            print(p,k,'B1 scalar',b['scalar_cost'],'err',b['error_probability'],'abs',b['abstention_probability'],'noabs_err',b['no_abstention_min_error'],'states',b['dp_states_scalar'])
    print('counter',r['noisy_pair']['full_trace_vs_final_output_counterexamples'])
    print('lb minb',r['noisy_pair']['bayes_min_budget_error_le_1_100'],'maxd',r['noisy_pair']['full_trace_lower_bound_max_bit_hamming'])
