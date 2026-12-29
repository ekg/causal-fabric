"""Stage-3 adaptive lab corpus/generation/evaluation utilities (disjoint variable-depth queries, n<=6)."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import json, random

TARGET_WORDS=['00'+''.join(map(str,w)) for w in product((0,1),repeat=4)]  # 16 length-6 words
POLICIES={
 'passive': {'depths':(), 'budget':0},
 'stage2_len3_budget3': {'depths':(3,), 'budget':3},
 'variable_depth_budget4': {'depths':(3,4,5), 'budget':4},
 'multistep_budget5': {'depths':(3,4,5), 'budget':5},
}
def trace_table(delta,out,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for w in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in w: s=delta[s][int(a)]; seq.append(str(out[s]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr
def terminal_scc_count(delta):
    n=len(delta); adj=[set() for _ in range(n)]
    for u in range(n):
        for a in range(2): adj[u].add(delta[u][a])
    reach=[]
    for s0 in range(n):
        seen={s0}; st=[s0]
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        reach.append(seen)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if v in reach[u] and u in reach[v]}; used|=C; comps.append(C)
    term=[C for C in comps if set().union(*(adj[u] for u in C)) <= C]
    return len(term)
def make_case(cid,delta,out):
    full=trace_table(delta,out,6)
    initial={w:s for w,s in full.items() if len(w)<=2}
    public={'case_id':cid,'max_initial_depth':2,'queries':TARGET_WORDS,'initial_traces':initial}
    hidden={'n_states':len(delta),'delta':delta,'output':out,
            'query_outputs':{q:full[q][-1] for q in TARGET_WORDS},
            'full_traces_up_to_6':full,
            'terminal_scc_count':terminal_scc_count(delta),
            'hidden_class':('unique-terminal-scc' if terminal_scc_count(delta)==1 else 'multiple-terminal-scc')}
    return public,hidden
def generate_main(seed=202703):
    rng=random.Random(seed); pub=[]; hid={}
    for i in range(18):
        n=rng.choice([2,3,3]); delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]
        out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f's3main_{i:02d}',delta,out); pub.append(p); hid[p['case_id']]=h
    return {'corpus_version':'sustained-org-adaptive-s3-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-s3-v1','cases':hid}
def generate_adversarial(seed=202704):
    rng=random.Random(seed); pub=[]; hid={}
    # out-of-class n=4,5,6 (two n=6 cases chosen to have no n<=3 realization on length-5 probes)
    for i,n in enumerate([4,4,5,5]):
        delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]; out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f's3out_{i:02d}_n{n}',delta,out); pub.append(p); hid[p['case_id']]=h
    n6_cases=[([[4,0],[3,2],[0,0],[1,5],[4,3],[5,2]],[1,0,1,1,0,1]),
              ([[2,1],[3,5],[0,0],[4,0],[2,4],[0,4]],[0,0,0,1,1,0])]
    for j,(delta,out) in enumerate(n6_cases):
        p,h=make_case(f's3out_{4+j:02d}_n6',delta,out); pub.append(p); hid[p['case_id']]=h
    # generalized unreachable-state pairs n-cycle vs n+1 with extra absorbing state, n=2..5
    for n in (2,3,4,5):
        deltaA=[[(s+1)%n]*2 for s in range(n)]; outA=[s%2 for s in range(n)]
        deltaB=deltaA+[[n,n]]; outB=outA+[0]
        p0,h0=make_case(f's3pair_{n}_{n+1}_a',deltaA,outA); p1,h1=make_case(f's3pair_{n}_{n+1}_b',deltaB,outB)
        pub += [p0,p1]; hid[p0['case_id']]=h0; hid[p1['case_id']]=h1
    return {'corpus_version':'sustained-org-adaptive-s3-adv-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-s3-adv-v1','cases':hid}

# Independent-ish observer model enumeration used by observer script and evaluator verification
def all_models(traces):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]
                ok=True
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
def evaluate(public,hidden,preds,transcript,policy):
    by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t['word'])
    spec=POLICIES[policy]; pool={''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)}
    cases={}; cu=cc=ca=wrong_cells=ucases=acases=abst=wcases=in_wrong=out_wrong=0
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{})
        used=by_case.get(cid,[])
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or len(used)!=len(pr.get('queries_used',[])):
            raise ValueError('query_policy_violation')
        qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False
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
            else:
                ca+=1; a+=1
        wrong_cells+=w
        in_class=truth['n_states']<=3
        if failed:
            wcases+=1; status='wrong'
            if in_class: in_wrong+=w
            else: out_wrong+=w
        elif a>0: abst+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
                    'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst,'wrong_cases':wcases,'in_class_wrong_cells':in_wrong,'out_of_class_wrong_cells':out_wrong,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wrong_cells,
      'total_queries_used':len(transcript),'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}
