"""Stage-4 adaptive lab core: n=7/8, structural classes, randomized strategies, intervention probe."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import hashlib, json, random

TARGET_WORDS=['00'+''.join(map(str,w)) for w in product((0,1),repeat=4)]
POLICIES={
 'passive':{'depths':(),'budget':0,'randomized':False,'interventional':False},
 'deterministic_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'interventional':False,'early_stop':True},
 'randomized_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202731,'early_stop':False,'interventional':False},
 'randomized_top2_budget5':{'depths':(3,4,5),'budget':5,'randomized':True,'top_k':2,'seed':202732,'early_stop':False,'interventional':False},
 'interventional_budget1':{'depths':(),'budget':0,'randomized':False,'interventional':True,'intervention_budget':1,'early_stop':False},
}
INTERVENTION_QUERY='edge_redirect_unreachable_probe'
STRUCTURAL_CLASSES=['unique-terminal-scc','unique-terminal-scc-unreachable-states','multiple-terminal-scc-reachable','multiple-terminal-scc-unreachable']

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
    reach=reachable_states(delta); n=len(delta); ts=terminal_scc_count(delta); full=(len(reach)==n)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'

def has_unreachable_state(delta):
    return len(reachable_states(delta))<len(delta)

def intervention_probe(delta):
    reach=set(reachable_states(delta)); unr=sorted(set(range(len(delta)))-reach)
    return {'query_type':INTERVENTION_QUERY,'response':bool(unr),'unreachable_states':unr}

def trace_table(delta,out,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for w in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in w: s=delta[s][int(a)]; seq.append(str(out[s]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr

def make_case(cid,delta,out):
    full=trace_table(delta,out,6)
    initial={w:s for w,s in full.items() if len(w)<=2}
    public={'case_id':cid,'max_initial_depth':2,'queries':TARGET_WORDS,'initial_traces':initial}
    sc=structural_class(delta)
    hidden={'n_states':len(delta),'delta':delta,'output':out,'query_outputs':{q:full[q][-1] for q in TARGET_WORDS},
            'full_traces_up_to_6':full,'terminal_scc_count':terminal_scc_count(delta),'reachable_states':reachable_states(delta),
            'unreachable_states':sorted(set(range(len(delta)))-set(reachable_states(delta))),
            'structural_class':sc,'has_unreachable_state':bool(len(reachable_states(delta))<len(delta))}
    return public,hidden

def generate_main(seed=202741):
    rng=random.Random(seed); pub=[]; hid={}
    for i in range(18):
        n=rng.choice([2,3,3]); delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]; out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f's4main_{i:02d}',delta,out); pub.append(p); hid[p['case_id']]=h
    return {'corpus_version':'sustained-org-adaptive-s4-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-s4-v1','cases':hid}

def generate_adversarial(seed=202742):
    rng=random.Random(seed); pub=[]; hid={}
    # out-of-class n=4,4,5,5 plus two n=6 selected like Stage 3
    for i,n in enumerate([4,4,5,5]):
        delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]; out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f's4out_{i:02d}_n{n}',delta,out); pub.append(p); hid[p['case_id']]=h
    n6_cases=[[[4,0],[3,2],[0,0],[1,5],[4,3],[5,2]],[1,0,1,1,0,1],[[2,1],[3,5],[0,0],[4,0],[2,4],[0,4]],[0,0,0,1,1,0]] if False else None
    for j,(delta,out) in enumerate([
        ([[4,0],[3,2],[0,0],[1,5],[4,3],[5,2]],[1,0,1,1,0,1]),
        ([[2,1],[3,5],[0,0],[4,0],[2,4],[0,4]],[0,0,0,1,1,0])]):
        p,h=make_case(f's4out_{4+j:02d}_n6',delta,out); pub.append(p); hid[p['case_id']]=h
    # certified unreachable pairs n=2..5
    for n in (2,3,4,5):
        deltaA=[[(s+1)%n]*2 for s in range(n)]; outA=[s%2 for s in range(n)]
        deltaB=deltaA+[[n,n]]; outB=outA+[0]
        p0,h0=make_case(f's4pair_{n}_{n+1}_a',deltaA,outA); p1,h1=make_case(f's4pair_{n}_{n+1}_b',deltaB,outB)
        pub += [p0,p1]; hid[p0['case_id']]=h0; hid[p1['case_id']]=h1
    # structural class witnesses n=7 and n=8 (four classes covered)
    explicit=[]
    # n=7 unique terminal SCC, all states reachable (7-cycle, inputs ignored)
    explicit.append(('s4_n7_unique_cycle',[[(s+1)%7]*2 for s in range(7)],[s%2 for s in range(7)]))
    # n=7 multiple terminal SCCs all reachable (0 branches to 3-cycle 1-2-3 or 3-cycle 4-5-6)
    d7=[[1,4],[2,2],[3,3],[1,1],[5,5],[6,6],[4,4]]; explicit.append(('s4_n7_multiple_reachable',d7,[0,1,0,1,0,1,0]))
    # n=8 unique terminal SCC with unreachable states (cycle 0-1-2-3 + unreachable chain 4->5->6->7->0)
    d8=[[1,1],[2,2],[3,3],[0,0],[5,5],[6,6],[7,7],[0,0]]; explicit.append(('s4_n8_unique_unreachable',d8,[0,1,0,1,0,1,0,1]))
    # n=8 multiple terminal SCCs with unreachable states (cycle 0-1, unreachable cycle 2-3, unreachable chain 4->5->6->7->0)
    d8b=[[1,1],[0,0],[3,3],[2,2],[0,0],[4,4],[5,5],[6,6]]; explicit.append(('s4_n8_multiple_unreachable',d8b,[0,1,0,1,0,1,0,1]))
    for cid,delta,out in explicit:
        p,h=make_case(cid,delta,out); pub.append(p); hid[p['case_id']]=h
    return {'corpus_version':'sustained-org-adaptive-s4-adv-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-s4-adv-v1','cases':hid}

def all_models(traces):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]; ok=True
                for w,seq in traces.items():
                    s=0
                    if str(outs[s])!=seq[0]: ok=False; break
                    for k,ch in enumerate(w):
                        s=delta[s][int(ch)]
                        if str(outs[s])!=seq[k+1]: ok=False; break
                    if not ok: break
                if ok: out.append((n,delta,outs))
    return out

def sim_full(model,w):
    n,delta,out=model; s=0; vals=[str(out[s])]
    for ch in w: s=delta[s][int(ch)]; vals.append(str(out[s]))
    return ''.join(vals)

def sim_final(model,w):
    n,delta,out=model; s=0
    for ch in w: s=delta[s][int(ch)]
    return str(out[s])

def model_has_unreachable(model):
    n,delta,out=model; return has_unreachable_state(delta)

def query_selection(models,queries,pool,spec,cid,step):
    tvecs=[tuple(sim_final(m,q) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[sim_full(m,w) for m in models]; groups={}
        for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
        if len(groups)<=1: continue
        score=sum(len(idxs)**2-len({tvecs[i] for i in idxs}) for idxs in groups.values())
        metric=(score,len(groups),-len(w),w); scored.append((metric,w))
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
    by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t['word'])
    by_int={}
    for t in intervention_transcript: by_int.setdefault(t['case_id'],[]).append(t)
    spec=POLICIES[policy]; pool={''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)}
    cases={}; cu=cc=ca=wc=ucases=acases=abst=wcases=in_wrong=out_wrong=0
    class_counts={}
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{})
        used=by_case.get(cid,[]); ints=by_int.get(cid,[])
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or len(used)!=len(pr.get('queries_used',[])):
            raise ValueError('query_policy_violation')
        if spec.get('interventional'):
            if len(ints)!=spec.get('intervention_budget',0) or any(x.get('query_type')!=INTERVENTION_QUERY for x in ints): raise ValueError('intervention_policy_violation')
        elif ints: raise ValueError('unexpected_intervention')
        qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False; abst_cells=[]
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
            else: ca+=1; a+=1; abst_cells.append(q)
        wc+=w; in_class=truth['n_states']<=3
        if failed:
            wcases+=1; status='wrong'
            if in_class: in_wrong+=w
            else: out_wrong+=w
        elif a>0: abst+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        sc=truth['structural_class']; class_counts.setdefault(sc,0); class_counts[sc]+=1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
                    'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class,'structural_class':sc,
                    'intervention_queries_used':len(ints),'abstention_cells':abst_cells}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst,'wrong_cases':wcases,'in_class_wrong_cells':in_wrong,'out_of_class_wrong_cells':out_wrong,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,
      'total_queries_used':len(transcript),'total_intervention_queries_used':len(intervention_transcript),
      'structural_class_case_counts':class_counts,
      'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}

def nonidentifiability_certificates(hidden):
    certs=[]
    for n in (2,3,4,5):
        a=hidden['cases'][f's4pair_{n}_{n+1}_a']; b=hidden['cases'][f's4pair_{n}_{n+1}_b']
        same_traces=a['full_traces_up_to_6']==b['full_traces_up_to_6']
        same_reach=all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n))
        unr=sorted(set(range(len(b['delta'])))-set(reachable_states(b['delta'])))
        certs.append({'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':bool(same_reach),'same_full_traces_up_to_6':bool(same_traces),
          'unreachable_states_b':unr,'terminal_scc_counts':[a['terminal_scc_count'],b['terminal_scc_count']],
          'structural_classes':[a['structural_class'],b['structural_class']],
          'no_bounded_query_resolves_class':bool(same_reach and same_traces and unr==[n] and a['terminal_scc_count']!=b['terminal_scc_count'])})
    return certs

def intervention_certificates(hidden):
    certs=[]
    for n in (2,3,4,5):
        a=hidden['cases'][f's4pair_{n}_{n+1}_a']; b=hidden['cases'][f's4pair_{n}_{n+1}_b']
        ta=len(a['delta']); tb=len(b['delta'])
        base_a_reach=reachable_states(a['delta']); base_b_reach=reachable_states(b['delta'])
        # reset-start intervention
        def reset_reaches(m,state):
            return state < len(m['delta'])
        def redirect_reaches(m,from_s,action,to_state):
            if to_state >= len(m['delta']): return False
            d=[list(row) for row in m['delta']]; d[from_s][action]=to_state
            seen={0}; st=[0]
            while st:
                u=st.pop()
                for act in range(2):
                    v=d[u][act]
                    if v==to_state: return True
                    if v not in seen: seen.add(v); st.append(v)
            return False
        reset_a=reset_reaches(a,n); reset_b=reset_reaches(b,n)
        redir_a=redirect_reaches(a,0,0,n); redir_b=redirect_reaches(b,0,0,n)
        certs.append({'pair':f'n{n}_vs_n{n+1}','is_2_vs_3_witness':bool(n==2),'target_state_index':n,
          'machine_a_n_states':ta,'machine_b_n_states':tb,
          'baseline_a_reachable':base_a_reach,'baseline_b_reachable':base_b_reach,
          'baseline_a_target_exists':bool(n<ta),'baseline_b_target_exists':bool(n<tb),
          'baseline_a_target_reached':bool(n in base_a_reach),'baseline_b_target_reached':bool(n in base_b_reach),
          'baseline_full_traces_equal_up_to_6':bool(a['full_traces_up_to_6']==b['full_traces_up_to_6']),
          'reset_intervention':{'a_reaches_target':bool(reset_a),'b_reaches_target':bool(reset_b),
            'witness':{'machine':'b','operation':'reset_start','start_state':n} if reset_b else None},
          'redirect_edge_intervention':{'a_reaches_target':bool(redir_a),'b_reaches_target':bool(redir_b),
            'witness':{'machine':'b','operation':'redirect_edge','from_state':0,'action':0,'to_state':n,'word':'0','end_state':n} if redir_b else None},
          'intervention_separates_machines':bool((not reset_a and reset_b) and (not redir_a and redir_b)),
          'baseline_does_not_separate':bool(a['full_traces_up_to_6']==b['full_traces_up_to_6'] and not (n in base_b_reach))})
    return certs
