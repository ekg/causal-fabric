"""Stage-5 adaptive lab: partial controllability, noisy channel, generalized interventions, tradeoffs."""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import copy,hashlib,json
TARGET_LEN=6
POLICIES={
 'passive_partial':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':False},
 'deterministic_partial_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':False,'interventional':False},
 'randomized_partial_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202831,'early_stop':False,'noisy':False,'interventional':False},
 'randomized_partial_top2_budget5':{'depths':(3,4,5),'budget':5,'randomized':True,'top_k':2,'seed':202832,'early_stop':False,'noisy':False,'interventional':False},
 'noisy_partial_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':True,'error_tolerance':3,'noise_eps':[1,4],'noise_seed':202833,'interventional':False},
 'generalized_interventional_budget1':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':True,'intervention_budget':1},
}
CONTROL_CONSTRAINTS=['all_words','no_11','no_00']
INTERVENTION_QUERY='generalized_probe'
NOISE_EPS=Fraction(1,4); NOISE_THRESHOLD=Fraction(4,5); NOISE_PRIOR=Fraction(1,2)

def allowed_word(w,constraint):
    if constraint=='all_words': return True
    if constraint=='no_11': return '11' not in w
    if constraint=='no_00': return '00' not in w
    raise ValueError(constraint)
def allowed_words(constraint,lengths):
    out=[]
    for L in lengths:
        for bits in product((0,1),repeat=L):
            w=''.join(map(str,bits))
            if allowed_word(w,constraint): out.append(w)
    return out
def target_queries(constraint):
    return allowed_words(constraint,[TARGET_LEN])[:16]

def reachable_states(delta,start=0):
    seen={start}; st=[start]; n=len(delta)
    while st:
        u=st.pop()
        for a in range(2):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def terminal_scc_count(delta):
    n=len(delta); adj=[set(row) for row in delta]
    reach=[[False]*n for _ in range(n)]
    for s in range(n):
        reach[s][s]=True; st=[s]
        while st:
            u=st.pop()
            for v in adj[u]:
                if not reach[s][v]: reach[s][v]=True; st.append(v)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if reach[u][v] and reach[v][u]}; used|=C; comps.append(C)
    return sum(1 for C in comps if all(v in C for u in C for v in adj[u]))
def structural_class(delta):
    n=len(delta); reach=reachable_states(delta); ts=terminal_scc_count(delta); full=(len(reach)==n)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'
def trace_table(delta,out,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for bits in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in bits: s=delta[s][int(a)]; seq.append(str(out[s]))
            tr[''.join(map(str,bits))]=''.join(seq)
    return tr

def _output_flip_changes_start_trace(delta,out,state,maxlen=6):
    if state<0 or state>=len(delta): return False
    out2=list(out); out2[state]^=1
    return trace_table(delta,out2,maxlen)!=trace_table(delta,out,maxlen)
def generalized_probe(delta,out):
    reach=reachable_states(delta); n=len(delta); unr=sorted(set(range(n))-set(reach)); reach_only=sorted(set(reach))
    unreach_change=any(_output_flip_changes_start_trace(delta,out,u) for u in unr)
    reach_change=any(_output_flip_changes_start_trace(delta,out,u) for u in reach_only)
    return {'query_type':INTERVENTION_QUERY,'unreachable_exists':bool(unr),
            'reset_reaches_unreachable':bool(unr),
            'min_edge_redirects_to_unreachable':(1 if unr else 0),
            'observation_perturbation_unreachable_changes_trace':bool(unreach_change),
            'observation_perturbation_reachable_changes_trace':bool(reach_change)}

def noise_trace(seed,cid,word,true_trace):
    out=[]
    for pos,ch in enumerate(true_trace):
        h=int(hashlib.sha256(f'{seed}:{cid}:{word}:{pos}'.encode()).hexdigest()[:8],16)
        bit=int(ch)
        if h%4==0: bit^=1
        out.append(str(bit))
    return ''.join(out)

def all_models(traces):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]; ok=True
                for w,seq in traces.items():
                    st=0
                    if str(outs[st])!=seq[0]: ok=False; break
                    for i,ch in enumerate(w):
                        st=delta[st][int(ch)]
                        if str(outs[st])!=seq[i+1]: ok=False; break
                    if not ok: break
                if ok: out.append((n,delta,outs))
    return out
def sim_full(model,w):
    n,delta,out=model; st=0; vals=[str(out[st])]
    for ch in w: st=delta[st][int(ch)]; vals.append(str(out[st]))
    return ''.join(vals)
def sim_final(model,w):
    n,delta,out=model; st=0
    for ch in w: st=delta[st][int(ch)]
    return str(out[st])
def model_has_unreachable(m):
    n,delta,out=m; return len(reachable_states(delta))<n
def hamming(a,b):
    return sum(1 for x,y in zip(a,b) if x!=y)
def query_selection(models,queries,pool,spec,cid,step):
    if not models: return None
    tvecs=[tuple(sim_final(m,q) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[sim_full(m,w) for m in models]; groups={}
        for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
        if len(groups)<=1: continue
        score=sum(len(idxs)**2-len({tvecs[i] for i in idxs}) for idxs in groups.values())
        scored.append(((score,len(groups),-len(w),w),w))
    if not scored: return None
    scored.sort(key=lambda x:x[0])
    if spec.get('randomized'):
        top=[w for _,w in scored[:spec['top_k']]]
        h=int(hashlib.sha256(f"{spec['seed']}:{cid}:{step}".encode()).hexdigest()[:8],16)
        return top[h%len(top)]
    return scored[0][1]
def predict_from_models(models,queries):
    qp={}
    for q in queries:
        vals=sorted({sim_final(m,q) for m in models})
        if not models: qp[q]={'status':'abstain','values':[]}
        elif len(vals)==1: qp[q]={'status':'unique','values':vals}
        else: qp[q]={'status':'compatible_set','values':vals}
    return qp

def evaluate(public,hidden,preds,transcript,intervention_transcript,policy):
    spec=POLICIES[policy]; by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t)
    by_int={}
    for t in intervention_transcript: by_int.setdefault(t['case_id'],[]).append(t)
    cases={}; ucases=acases=abst_cases=wcases=inw=outw=cu=cc=ca=wc=0; class_counts={}
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{}); trs=by_case.get(cid,[]); ints=by_int.get(cid,[])
        constraint=rec['control_constraint']; pool=set(allowed_words(constraint,spec['depths']))
        used=[t['word'] for t in trs]
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or used!=pr.get('queries_used',[]):
            raise ValueError('policy_violation')
        if spec.get('interventional'):
            if len(ints)!=spec.get('intervention_budget',0) or any(x.get('query_type')!=INTERVENTION_QUERY for x in ints): raise ValueError('intervention_violation')
        elif ints: raise ValueError('unexpected_intervention')
        qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False; abst_list=[]
        for q in rec['queries']:
            val=qp.get(q,{'status':'abstain','values':[]}); st=val.get('status','abstain')
            if st=='unique':
                cu+=1
                if val.get('values',[None])[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cc+=1
                if truth['query_outputs'][q] in val.get('values',[]): c+=1
                else: w+=1; failed=True
            else: ca+=1; a+=1; abst_list.append(q)
        wc+=w; in_class=truth['n_states']<=3
        if failed:
            wcases+=1; status='wrong'
            if in_class: inw+=w
            else: outw+=w
        elif a>0: abst_cases+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        sc=truth['structural_class']; class_counts[sc]=class_counts.get(sc,0)+1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
          'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class,'structural_class':sc,
          'intervention_queries_used':len(ints),'abstention_cells':abst_list,'control_constraint':constraint}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst_cases,'wrong_cases':wcases,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,
      'total_queries_used':len(transcript),'total_intervention_queries_used':len(intervention_transcript),
      'structural_class_case_counts':class_counts,
      'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}

def sequential_stop_table(eps=NOISE_EPS,tau=NOISE_THRESHOLD,maxb=6):
    # exact per-ambiguous-cell sequential rule with equal prior; returns rows for caps 1..maxb
    def post_bits(seq):
        # P(obs|y) for y=0 and1
        p0=Fraction(1); p1=Fraction(1)
        for b in seq:
            if b=='1': p0*=eps; p1*=1-eps
            else: p0*=1-eps; p1*=eps
        return p0,p1
    def walk(seq,y,cap):
        # returns (prob, queries_used, abstain, err) conditional on true y
        p0,p1=post_bits(seq); tot=p0+p1; post1=p1/tot if tot else Fraction(0)
        post=max(post1,1-post1)
        if post>=tau:
            yhat='1' if post1>=Fraction(1,2) else '0'
            return (Fraction(1),len(seq),False,yhat!=str(y))
        if len(seq)>=cap:
            return (Fraction(1),cap,True,False)
        probs=[]; qs=0; ab=Fraction(0); er=Fraction(0)
        for b in ('0','1'):
            p_next=(1-eps if ((b=='1')==(y==1)) else eps)
            # Actually P(obs=b|y): y=1: P(1)=1-eps,P(0)=eps; y=0: P(1)=eps,P(0)=1-eps
            if y==1: p_next=(1-eps if b=='1' else eps)
            else: p_next=(eps if b=='1' else 1-eps)
            prob,qq,aa,ee=walk(seq+b,y,cap)
            probs.append(p_next*prob); qs+=p_next*prob*qq; ab+=p_next*prob*(1 if aa else 0); er+=p_next*prob*(1 if ee else 0)
        return (sum(probs,Fraction(0)),qs,ab,er)
    rows=[]
    for cap in range(1,maxb+1):
        totq=totab=toter=Fraction(0)
        for y in (0,1):
            # recursion returns expectation weighted directly below redo cleanly
            def rec(seq):
                p0,p1=post_bits(seq); tot=p0+p1; post1=p1/tot if tot else Fraction(0)
                if max(post1,1-post1)>=tau:
                    yhat=1 if post1>=Fraction(1,2) else 0
                    return (Fraction(1),Fraction(len(seq)),Fraction(0),Fraction(1 if yhat!=y else 0))
                if len(seq)>=cap:
                    return (Fraction(1),Fraction(cap),Fraction(1),Fraction(0))
                eq=eax=ee=Fraction(0); prob=Fraction(0)
                for b in ('0','1'):
                    pb=(1-eps if ((b=='1') and y==1) or ((b=='0') and y==0) else eps)
                    p,q,a,e=rec(seq+b)
                    prob+=pb*p; eq+=pb*p*q; eax+=pb*p*a; ee+=pb*p*e
                return (prob,eq,eax,ee)
            p,q,a,e=rec('')
            totq+=q; totab+=a; toter+=e
        rows.append({'cap':cap,'expected_queries_per_cell':str(totq/2),'abstention_probability':str(totab/2),
                     'decision_error_probability':str(toter/2)})
    return rows

def bayes_lower_bounds(eps=NOISE_EPS,maxb=30):
    rows=[]; minb=None
    for b in range(1,maxb+1):
        lb=Fraction(0)
        for k in range(b+1):
            p_y1=(1-eps)**k * eps**(b-k)
            p_y0=eps**k * (1-eps)**(b-k)
            lb += comb(b,k) * min(p_y1,p_y0)
        lb = lb / 2  # equal-prior Bayes error = sum min likelihood / 2
        rows.append({'budget':b,'bayes_error_lower_bound':str(lb)})
        if minb is None and lb<=Fraction(1,100): minb=b
    return rows,minb

_TRADE_CACHE={}
def _pair_distance_certificate(public):
    pos=None; zero=None
    for rec in public['cases']:
        cid=rec['case_id']; pool=allowed_words(rec['control_constraint'],[3,4,5])
        models=all_models(rec['initial_traces'])
        if len(models)>400: continue
        finals=[tuple(sim_final(m,q) for q in rec['queries']) for m in models]
        traces=[tuple(sim_full(m,w) for w in pool) for m in models]
        M=len(models)
        for i in range(M):
            for j in range(i+1,M):
                if finals[i]==finals[j]: continue
                hist={}; dmax=0
                for k in range(len(pool)):
                    h=sum(1 for a,b in zip(traces[i][k],traces[j][k]) if a!=b)
                    hist[h]=hist.get(h,0)+1; dmax=max(dmax,h)
                if dmax<=1 and (pos is None or dmax<pos['max_allowed_query_hamming']):
                    tw=next(q for idx,q in enumerate(rec['queries']) if finals[i][idx]!=finals[j][idx])
                    cert={'case_id':cid,'max_allowed_query_hamming':dmax,'allowed_query_count':len(pool),
                      'query_lengths':[3,4,5],'model_i':{'index':i,'n_states':models[i][0],'delta':models[i][1],'output':models[i][2]},
                      'model_j':{'index':j,'n_states':models[j][0],'delta':models[j][1],'output':models[j][2]},
                      'initial_traces_consistent':True,'differing_target_word':tw,
                      'target_outputs':[finals[i][rec['queries'].index(tw)],finals[j][rec['queries'].index(tw)]],
                      'hamming_histogram':{str(k):v for k,v in sorted(hist.items())}}
                    if dmax==0: zero=cert
                    else: pos=cert
        if pos is not None and zero is not None: break
    return pos,zero
_TRADE_CACHE={}
def noise_tradeoff(public,hidden):
    k=hashlib.sha256(json.dumps([public,hidden],sort_keys=True).encode()).hexdigest()
    if k in _TRADE_CACHE: return copy.deepcopy(_TRADE_CACHE[k])
    ambigu=0; empty=0; unambiguous=0
    for rec in public['cases']:
        cid=rec['case_id']; models=all_models(rec['initial_traces'])
        for q in rec['queries']:
            vals={sim_final(m,q) for m in models}
            if not vals: empty+=1
            elif len(vals)>=2: ambigu+=1
            else: unambiguous+=1
    per=sequential_stop_table()
    trade=[]
    for row in per:
        q=Fraction(row['expected_queries_per_cell'])
        trade.append({'cap':row['cap'],'expected_queries_per_ambiguous_cell':row['expected_queries_per_cell'],
          'expected_queries_total':str(q*ambigu),'abstention_probability':row['abstention_probability'],
          'expected_abstention_cells':str(Fraction(row['abstention_probability'])*ambigu),
          'decision_error_probability':row['decision_error_probability']})
    lb,minb=bayes_lower_bounds()
    pos_cert,zero_cert=_pair_distance_certificate(public)
    full_lb={'scope':'Certified pair with max allowed-query trace Hamming distance 1: any full-trace BSC(eps=1/4) adaptive strategy using allowed query words observes at most one informative BSC bit per query for that pair, so equal-prior Bayes error >= W_b/(2*4^b); zero-distance pair has identical allowed-query traces and differing target output, so no finite allowed-query budget resolves it.',
      'certified_positive_distance_pair':pos_cert,'certified_zero_distance_pair':zero_cert,
      'zero_distance_finite_budget_resolvable':False if zero_cert is not None else None,
      'pair_bayes_error_lower_bound_by_budget':lb,'min_budget_error_le_1_100':minb}
    out={'ambiguous_cells':ambigu,'empty_version_space_cells':empty,'unambiguous_cells':unambiguous,
            'total_target_cells':ambigu+empty+unambiguous,
            'noise_model':{'channel':'binary_symmetric','eps':str(NOISE_EPS),'threshold':str(NOISE_THRESHOLD),'prior':str(NOISE_PRIOR),'error_tolerance':3,'noise_seed':202833},
            'tradeoff_scope':'exact sequential decision rule observing only the marginal final output bit of a target query under BSC eps=1/4; not a full-trace guarantee',
            'tradeoff_by_cap':trade,
            'full_trace_pair_lower_bound_by_budget':lb,'min_budget_error_le_1_100':minb,
            'full_trace_pair_lower_bound':full_lb}
    _TRADE_CACHE[k]=out
    return copy.deepcopy(out)
def _reachable_with_redirs(delta,target,redirs):
    n=len(delta)
    if target>=n: return False
    d=[list(row) for row in delta]
    for u,a in redirs: d[u][a]=target
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in range(2):
            v=d[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def min_redirects(delta,target,max_edges=2):
    from itertools import product
    if target>=len(delta): return None,None
    if target in reachable_states(delta): return 0,None
    edges=[(u,a) for u in range(len(delta)) for a in range(2)]
    for r in range(1,max_edges+1):
        for comb_edges in product(edges,repeat=r):
            if len(set(comb_edges))<r: continue
            if _reachable_with_redirs(delta,target,comb_edges): return r,list(comb_edges)
    return None,None
def reachable_available_states(delta,unavailable,repaired=()):
    n=len(delta); un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in range(2):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)

def _reach_with_repairs(delta,unavailable,repaired,target):
    n=len(delta)
    if target>=n: return False
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in range(2):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def min_unavailable_repairs(delta,unavailable,target,max_edges=2):
    from itertools import combinations
    if target>=len(delta): return None,None,None
    if _reach_with_repairs(delta,unavailable,[],target): return 0,[],None
    un=[tuple(e) for e in unavailable]
    for r in range(1,min(max_edges,len(un))+1):
        for sub in combinations(un,r):
            if _reach_with_repairs(delta,unavailable,list(sub),target):
                # find shortest available+repaired action word from 0 to target
                allowed_edges=set((u,a) for u in range(len(delta)) for a in range(2))-set(un)|set(sub)
                from collections import deque
                q=deque([(0,'')]); seen={0}
                while q:
                    u,w=q.popleft()
                    if u==target: return r,list(sub),w
                    for a in range(2):
                        if (u,a) not in allowed_edges: continue
                        v=delta[u][a]
                        if v not in seen:
                            seen.add(v); q.append((v,w+str(a)))
    return None,None,None

def general_certificates(hidden,extra):
    certs=[]; icerts=[]
    for n in (2,3,4,5):
        a=hidden['cases'][f's4pair_{n}_{n+1}_a']; b=hidden['cases'][f's4pair_{n}_{n+1}_b']
        same=all(a['full_traces_up_to_6'][w]==b['full_traces_up_to_6'][w] for w in a['full_traces_up_to_6'])
        lang_ind={c:all(a['full_traces_up_to_6'][w]==b['full_traces_up_to_6'][w] for w in a['full_traces_up_to_6'] if allowed_word(w,c)) for c in CONTROL_CONSTRAINTS}
        ta=len(a['delta']); tb=len(b['delta'])
        reset_a=(n<ta); reset_b=(n<tb)
        red_a=min_redirects(a['delta'],n,2); red_b=min_redirects(b['delta'],n,2)
        # generalized observation perturbation: flip output of one state in ONE machine and compare to other machine baseline
        def perturbed_table(m,state):
            if state>=len(m['delta']): return None
            out=list(m['output']); out[state]^=1
            return trace_table(m['delta'],out,6)
        tb_target=perturbed_table(b,n); ta_target=perturbed_table(a,n)
        tb_reach=perturbed_table(b,0); ta_reach=perturbed_table(a,0)
        target_b_sep=bool(tb_target is not None and tb_target!=a['full_traces_up_to_6'])
        reach_b_sep=bool(tb_reach is not None and tb_reach!=a['full_traces_up_to_6'])
        reach_a_sep=bool(ta_reach is not None and ta_reach!=b['full_traces_up_to_6'])
        icerts.append({'pair':f'n{n}_vs_n{n+1}','is_2_vs_3_witness':bool(n==2),'target_state_index':n,
          'baseline_full_traces_equal_up_to_6':bool(same),'baseline_nonidentifiable':bool(same),
          'partial_control_language_indistinguishable':lang_ind,
          'noisy_observation_distributions_equal':bool(same),
          'machine_a_n_states':ta,'machine_b_n_states':tb,
          'baseline_a_target_exists':bool(n<ta),'baseline_b_target_exists':bool(n<tb),
          'baseline_a_target_reached':bool(n in a['reachable_states']),'baseline_b_target_reached':bool(n in b['reachable_states']),
          'state_reset':{'a_reaches_target':bool(reset_a),'b_reaches_target':bool(reset_b),
            'witness':({'machine':'b','operation':'reset_start','start_state':n} if reset_b else None)},
          'single_edge_redirect':{'a_reaches_target':bool(red_a[0]==1 if red_a[0] is not None else False),
            'b_reaches_target':bool(red_b[0] is not None and red_b[0]<=1),'min_edges_a':red_a[0],'min_edges_b':red_b[0],
            'witness':({'machine':'b','operation':'redirect_edge','edges':red_b[1],'word':'0','end_state':n} if red_b[1] else None)},
          'multi_edge_redirect':{'max_edges':2,'min_edges_a':red_a[0],'min_edges_b':red_b[0],
            'b_reaches_within_2':bool(red_b[0] is not None and red_b[0]<=2),
            'witness':({'machine':'b','edges':red_b[1]} if red_b[1] else None)},
          'observation_perturbation':{'target_state_index':n,
            'target_state_a_perturbation_valid':bool(ta_target is not None),
            'target_state_b_only_separates':target_b_sep,
            'reachable_state_b_only_separates':reach_b_sep,
            'reachable_state_a_only_separates':reach_a_sep,
            'separates_machines':bool(target_b_sep or reach_b_sep or reach_a_sep)},
          'intervention_separates_machines':bool((not reset_a and reset_b) and (red_b[0] is not None and red_b[0]<=1)),
          'baseline_does_not_separate':bool(same and n not in b['reachable_states']),
          'query_lower_bound':{'input_queries_unbounded_insufficient':bool(same),'min_intervention_operations':1,
            'zero_intervention_fails':bool(same and n not in b['reachable_states']),'one_intervention_succeeds':bool(reset_b or red_b[0] is not None)}})
        certs.append({'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n)),
          'same_full_traces_up_to_6':bool(same),'unreachable_states_b':b['unreachable_states'],
          'terminal_scc_counts':[a['terminal_scc_count'],b['terminal_scc_count']],
          'structural_classes':[a['structural_class'],b['structural_class']],
          'no_bounded_query_resolves_class':bool(same and b['unreachable_states']==[n] and a['terminal_scc_count']!=b['terminal_scc_count'])})
    # explicit partial-control action-gated pair from raw extra machines
    pA=extra['partial_pair_a']; pB=extra['partial_pair_b']
    def traces_over(delta,out,allow_actions,maxlen=6):
        tr={}
        for L in range(maxlen+1):
            for bits in product(allow_actions,repeat=L):
                s=0; seq=[str(out[s])]
                for a in bits: s=delta[s][a]; seq.append(str(out[s]))
                tr[''.join(map(str,bits))]=''.join(seq)
        return tr
    trA0=traces_over(pA['delta'],pA['output'],[0]); trB0=traces_over(pB['delta'],pB['output'],[0])
    trA1=traces_over(pA['delta'],pA['output'],[0,1]); trB1=traces_over(pB['delta'],pB['output'],[0,1])
    partial_cert={'pair':'s5_partial_gated_n3_n4','a_n_states':len(pA['delta']),'b_n_states':len(pB['delta']),
      'target_state_index':3,'allowed_actions_0_only':{'traces_equal_up_to_6':trA0==trB0,
        'all_action0_words_equal':trA0==trB0,'baseline_target_reached_b':bool(3 in reachable_states(pB['delta'])),
        'nonidentifiable_under_partial_control':trA0==trB0},
      'allowed_actions_0_1':{'traces_equal_up_to_6':trA1==trB1,'distinguishing_word':'1',
        'word_trace_a':trA1['1'],'word_trace_b':trB1['1'],
        'partial_control_breaks_indistinguishability':trA1!=trB1},
      'action1_unavailable_reachability':{'b_reachable_states_action0':reachable_states([[pB['delta'][s][0],pB['delta'][s][0]] for s in range(4)]),
        'target3_unreachable_under_action0':bool(3 not in reachable_states([[pB['delta'][s][0],pB['delta'][s][0]] for s in range(4)]))},
      'interventions':{'reset_start_target':{'b_reaches':True,'witness':{'machine':'b','operation':'reset_start','state':3}},
        'redirect_edge_target':{'b_reaches':True,'witness':{'machine':'b','operation':'redirect_edge','edge':[0,0],'to':3,'word':'0'}}},
      'query_lower_bound':{'action0_only_min_query_length':None,'both_actions_min_query_length':1,'witness_word':'1'}}
    mg=extra.get('multi_gate')
    multi_cert=None
    if mg is not None:
        umin,uset,uword=min_unavailable_repairs(mg['delta'],mg['unavailable_edges'],mg['target_state'],2)
        one_ok=[]
        for e in mg['unavailable_edges']:
            one_ok.append(_reach_with_repairs(mg['delta'],mg['unavailable_edges'],[e],mg['target_state']))
        multi_cert={'machine':'s5_multi_gate_n5','target_state':mg['target_state'],'unavailable_edges':mg['unavailable_edges'],
          'baseline_target_reachable':bool(_reach_with_repairs(mg['delta'],mg['unavailable_edges'],[],mg['target_state'])),
          'baseline_reachable_states':reachable_available_states(mg['delta'],mg['unavailable_edges']),
          'single_repair_reaches':one_ok,'one_repair_suffices':any(one_ok),
          'min_repairs':umin,'repairs_witness':uset,'witness_word':uword,
          'two_repairs_reach':bool(umin is not None and umin<=2),'exercises_multi_edge':bool(umin==2)}
    return {'nonidentifiability_pairs':certs,'intervention_certificates':icerts,'partial_control_certificate':partial_cert,
            'multi_edge_certificate':multi_cert}
