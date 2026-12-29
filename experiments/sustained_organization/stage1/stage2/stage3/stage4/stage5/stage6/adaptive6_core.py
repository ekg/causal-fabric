"""Stage-6 adaptive/interventional lab: state-dependent partial control, blocked-aware traces, n up to 12."""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib, json

TARGET_LEN=6
TARGET_WORDS=['00'+format(i,'04b') for i in range(16)]
QUERY_LENGTHS=(3,4,5)
CONTROL_PATTERNS=['all','parity']
POLICIES={
 'passive_partial6':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':False},
 'deterministic_partial6_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':False,'interventional':False},
 'randomized_partial6_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202931,'early_stop':False,'noisy':False,'interventional':False},
 'noisy_partial6_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':True,'error_tolerance':3,'noise_eps':[1,4],'noise_seed':202933,'interventional':False},
 'interventional6_budget1':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':True,'intervention_budget':1},
}
INTERVENTION_QUERY='generalized_probe6'
NOISE_EPS=Fraction(1,4)

def action_available(pattern,state,a):
    if pattern=='all': return True
    if pattern=='parity': return (state%2)==a
    raise ValueError(pattern)
def allowed_actions(pattern,state):
    return tuple(a for a in (0,1) if action_available(pattern,state,a))
def all_words(lengths):
    out=[]
    for L in lengths:
        for bits in product((0,1),repeat=L): out.append(''.join(map(str,bits)))
    return out
def all_query_pool():
    return all_words(QUERY_LENGTHS)

def reachable_states_blocked(delta,pattern,start=0):
    n=len(delta); seen={start}; st=[start]
    while st:
        u=st.pop()
        for a in allowed_actions(pattern,u):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def reachable_states_full(delta,start=0):
    seen={start}; st=[start]; n=len(delta)
    while st:
        u=st.pop()
        for a in (0,1):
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
def structural_class(delta,pattern):
    n=len(delta); reach=reachable_states_blocked(delta,pattern); ts=terminal_scc_count(delta); full=(len(reach)==n)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'
def trace_blocked(delta,out,pattern,word):
    s=0; seq=[str(out[s])]
    for ch in word:
        a=int(ch)
        if not action_available(pattern,s,a):
            seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def full_trace_table(delta,out,pattern,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for bits in product((0,1),repeat=L):
            w=''.join(map(str,bits)); tr[w]=trace_blocked(delta,out,pattern,w)
    return tr
def all_models(traces,pattern):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]
                ok=True
                for w,seq in traces.items():
                    if trace_blocked(delta,outs,pattern,w)!=seq: ok=False; break
                if ok: out.append((n,delta,list(outs)))
    return out
def sim_blocked(model,word,pattern):
    n,delta,out=model; return trace_blocked(delta,out,pattern,word)
def model_blocked_unreachable(model,pattern):
    n,delta,out=model; return len(reachable_states_blocked(delta,pattern))<n
def hamming(a,b):
    return sum(1 for x,y in zip(a,b) if x!=y)
def _trace_flip_changes(delta,out,pattern,state,maxlen=6):
    if state<0 or state>=len(delta): return False
    out2=list(out); out2[state]^=1
    return full_trace_table(delta,out2,pattern,maxlen)!=full_trace_table(delta,out,pattern,maxlen)
def generalized_probe6(delta,out,pattern):
    n=len(delta); reach=reachable_states_blocked(delta,pattern); reachset=set(reach)
    unr=[u for u in range(n) if u not in reachset]
    unreach_change=any(_trace_flip_changes(delta,out,pattern,u) for u in unr)
    reach_change=any(_trace_flip_changes(delta,out,pattern,u) for u in reach)
    return {'query_type':INTERVENTION_QUERY,'control_pattern':pattern,
      'n_states':n,
      'blocked_state_count':sum(1 for s in range(n) if len(allowed_actions(pattern,s))<2),
      'reachable_blocked_count':len(reach),
      'unreachable_blocked_count':len(unr),
      'unreachable_exists':bool(unr),
      'reset_reaches_unreachable':bool(unr),
      'min_edge_redirects_to_unreachable':(1 if unr else 0),
      'observation_perturbation_unreachable_changes_trace':bool(unreach_change),
      'observation_perturbation_reachable_changes_trace':bool(reach_change)}
def power_set_queries_for_budget():
    return all_query_pool()
def noise_trace(seed,cid,word,true_trace):
    out=[]
    for pos,ch in enumerate(true_trace):
        if ch=='B': out.append(ch); continue
        h=int(hashlib.sha256(f'{seed}:{cid}:{word}:{pos}'.encode()).hexdigest()[:8],16)
        b=int(ch)
        if h%4==0: b^=1
        out.append(str(b))
    return ''.join(out)
def query_selection(models,queries,pool,spec,cid,step,pattern):
    if not models: return None
    tvecs=[tuple(sim_blocked(m,q,pattern) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[sim_blocked(m,w,pattern) for m in models]
        groups={}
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
def predict_from_models(models,queries,pattern):
    qp={}
    for q in queries:
        vals=sorted({sim_blocked(m,q,pattern) for m in models})
        if not models: qp[q]={'status':'abstain','values':[]}
        elif len(vals)==1: qp[q]={'status':'unique','values':vals}
        else: qp[q]={'status':'compatible_set','values':vals}
    return qp
def evaluate(public,hidden,preds,transcript,intervention_transcript,policy):
    spec=POLICIES[policy]; by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t)
    by_int={}
    for t in intervention_transcript: by_int.setdefault(t['case_id'],[]).append(t)
    cases={}; ucases=acases=abst_cases=wcases=inw=outw=cu=cc=ca=wc=0; class_counts={}; pattern_counts={}
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{}); trs=by_case.get(cid,[]); ints=by_int.get(cid,[])
        pattern=rec['control_pattern']; pool=set(all_query_pool())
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
        pattern_counts[pattern]=pattern_counts.get(pattern,0)+1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
          'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class,'structural_class':sc,
          'intervention_queries_used':len(ints),'abstention_cells':abst_list,'control_pattern':pattern}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst_cases,'wrong_cases':wcases,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,
      'total_queries_used':len(transcript),'total_intervention_queries_used':len(intervention_transcript),
      'structural_class_case_counts':class_counts,'control_pattern_case_counts':pattern_counts,
      'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}

# ---------- partial-control hide/reveal and intervention certificates ----------
def _traces_for_words(delta,out,pattern,words):
    return {w:trace_blocked(delta,out,pattern,w) for w in words}
def _min_redirects_blocked(delta,pattern,target,max_edges=2):
    from itertools import product
    if target>=len(delta): return None,None
    if target in reachable_states_blocked(delta,pattern): return 0,None
    edges=[(u,a) for u in range(len(delta)) for a in range(2) if action_available(pattern,u,a)]
    def reaches(redirs):
        d=[list(row) for row in delta]
        for u,a in redirs: d[u][a]=target
        return target in reachable_states_blocked(d,pattern)
    for r in range(1,max_edges+1):
        for comb in product(edges,repeat=r):
            if len(set(comb))<r: continue
            if reaches(comb): return r,list(comb)
    return None,None
def _reach_with_repairs_blocked(delta,pattern,unavailable,repaired,target):
    if target>=len(delta): return False
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in allowed_actions(pattern,u):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def _reachable_with_unavailable(delta,pattern,unavailable=(),repaired=()):
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in allowed_actions(pattern,u):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def _words_trace_tables(delta,out,pattern,maxlen=6):
    return full_trace_table(delta,out,pattern,maxlen)
def general_certificates6(extra):
    pA=extra['partial_pair_a']; pB=extra['partial_pair_b']; words=all_words(range(0,7))
    tabs={}
    for pat in CONTROL_PATTERNS:
        ta=_traces_for_words(pA['delta'],pA['output'],pat,words)
        tb=_traces_for_words(pB['delta'],pB['output'],pat,words)
        tabs[pat]={'traces_equal_up_to_6':ta==tb,'distinguishing_words':[w for w in words if ta[w]!=tb[w]],
          'target_state_reached_b_blocked':bool(3 in reachable_states_blocked(pB['delta'],pat)),
          'target_state_reached_b_full':bool(3 in reachable_states_full(pB['delta']))}
    # under all actions the pair is distinguishable by word '1'; under parity it is blocked-identical and target unreachable
    hide_reveal={
      'pair':'s6_partial_state_dependent_n3_vs_n4',
      'a_n_states':len(pA['delta']),'b_n_states':len(pB['delta']),'target_state_index':3,
      'control_patterns':tabs,
      'partial_control_hides_distinction':bool(tabs['parity']['traces_equal_up_to_6'] and not tabs['parity']['target_state_reached_b_blocked']),
      'full_control_reveals_distinction':bool(not tabs['all']['traces_equal_up_to_6'] and tabs['all']['target_state_reached_b_full']),
      'reveal_word':'1','reveal_trace_a':trace_blocked(pA['delta'],pA['output'],'all','1'),
      'reveal_trace_b':trace_blocked(pB['delta'],pB['output'],'all','1'),
      'parity_blocked_word1_trace_a':trace_blocked(pA['delta'],pA['output'],'parity','1'),
      'parity_blocked_word1_trace_b':trace_blocked(pB['delta'],pB['output'],'parity','1'),
      'intervention_reset_start':{'machine':'b','pattern':'parity','operation':'reset_start','target_state':3,
        'reset_reaches_target':True,'observation_output':str(pB['output'][3]),
        'witness':{'start_state':3,'output':str(pB['output'][3])}},
      'intervention_redirect_edge':{'machine':'b','pattern':'parity','operation':'redirect_edge','edges':[[0,0]],'to':3,
        'reaches_target':bool(3 in reachable_states_blocked(
          [[3 if (u==0 and a==0) else pB['delta'][u][a] for a in (0,1)] for u in range(len(pB['delta']))],'parity')),
        'word':'0','trace':trace_blocked(
          [[3 if (u==0 and a==0) else pB['delta'][u][a] for a in (0,1)] for u in range(len(pB['delta']))],
          pB['output'],'parity','0')},
      'query_lower_bound':{'no_intervention_unbounded_queries_insufficient_under_parity':bool(tabs['parity']['traces_equal_up_to_6']),
        'min_intervention_operations':1,'zero_intervention_fails_under_parity':not tabs['parity']['target_state_reached_b_blocked']}}
    mg=extra.get('multi_gate')
    multi=None
    if mg is not None:
        pat=mg.get('control_pattern','all')
        un=mg['unavailable_edges']; target=mg['target_state']
        base_reach=_reachable_with_unavailable(mg['delta'],pat,un,[])
        one_ok=[_reach_with_repairs_blocked(mg['delta'],pat,un,[e],target) for e in un]
        # find min repairs and witness word
        from itertools import combinations
        from collections import deque
        minr=None; rw=None; rword=None
        for r in range(0,len(un)+1):
            for sub in combinations(un,r):
                if _reach_with_repairs_blocked(mg['delta'],pat,un,list(sub),target):
                    allowed=set((u,a) for u in range(len(mg['delta'])) for a in range(2) if action_available(pat,u,a))-set(tuple(e) for e in un)|set(tuple(e) for e in sub)
                    q=deque([(0,'')]); seen={0}
                    while q:
                        u,w=q.popleft()
                        if u==target: minr=r; rw=[list(e) for e in sub]; rword=w; break
                        for a in (0,1):
                            if (u,a) not in allowed: continue
                            v=mg['delta'][u][a]
                            if v not in seen: seen.add(v); q.append((v,w+str(a)))
                    break
            if minr is not None: break
        multi={'machine':'s6_multi_gate_n5','control_pattern':pat,'target_state':target,'unavailable_edges':un,
          'baseline_target_reachable':bool(_reach_with_repairs_blocked(mg['delta'],pat,un,[],target)),
          'baseline_reachable_states':base_reach,'single_repair_reaches':one_ok,'one_repair_suffices':any(one_ok),
          'min_repairs':minr,'repairs_witness':rw,'witness_word':rword,'two_repairs_reach':bool(minr is not None and minr<=2),
          'exercises_multi_edge':bool(minr==2)}
    return {'partial_control_hides_reveals':hide_reveal,'multi_edge_certificate':multi}
