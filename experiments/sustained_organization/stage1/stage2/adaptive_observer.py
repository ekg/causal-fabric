"""Observer team for Stage-2 adaptive query protocol. Receives ONLY initial public observations."""
from __future__ import annotations
from itertools import product
import json,sys

def all_models(traces):
    models=[]
    # all consistent Moore machines with 1..3 states (true hidden model is in class n<=3)
    for n in (1,2,3):
        for out in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]
                ok=True
                for w,seq in traces.items():
                    st=0
                    if str(out[st]) != seq[0]: ok=False; break
                    for i,ch in enumerate(w):
                        st=delta[st][int(ch)]
                        if str(out[st]) != seq[i+1]: ok=False; break
                    if not ok: break
                if ok: models.append((n,delta,out))
    return models

def sim_word(model,w,full=False):
    n,delta,out=model; st=0; vals=[str(out[st])]
    for ch in w:
        st=delta[st][int(ch)]; vals.append(str(out[st]))
    return ''.join(vals) if full else str(out[st])

def split_models(models,word):
    groups={}
    for m in models:
        key=sim_word(m,word,full=True)
        groups.setdefault(key,[]).append(m)
    return groups

def ambiguity_score(models,queries):
    # number of pairs of models disagreeing on at least one target query -> lower is better after filter
    sigs={}
    for m in models:
        sig=tuple(sim_word(m,q) for q in queries)
        sigs.setdefault(sig,0); sigs[sig]+=1
    # expected unresolved pairs within same prediction signature? We want separate conflicting outputs; choose query split balancing
    total=len(models); groups=0
    # score = sum over target cells of count pairs with differing values still in same group = proxy: negative distinct count
    vecs=set(sigs)
    return len(vecs),total

def run(public,budget,mode):
    queries_pool=[''.join(map(str,w)) for L in (3,4) for w in product((0,1),repeat=L)]
    preds={}
    for case in public['cases']:
        cid=case['case_id']; traces=case['initial_traces']; queries=case['queries']
        models=all_models(traces); used=[]
        if mode=='active' and models:
            for _ in range(budget):
                tvecs=[tuple(sim_word(m,q) for q in queries) for m in models]
                if len(set(tvecs))<=1: break
                best=None
                for w in queries_pool:
                    # precompute query trace per model once
                    qt=[sim_word(m,w,full=True) for m in models]
                    groups={}
                    for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
                    if len(groups)<=1: continue
                    score=0
                    for idxs in groups.values():
                        score += len(idxs)**2 - len({tvecs[i] for i in idxs})
                    metric=(score,len(groups),-len(w),w)
                    if best is None or metric<best[0]: best=(metric,w)
                if best is None: break
                w=best[1]
                print(json.dumps({'type':'query','case_id':cid,'word':w}),flush=True)
                resp=json.loads(sys.stdin.readline())
                used.append(w); tr=resp['trace']
                models=[m for m,old in zip(models,[sim_word(m,w,full=True) for m in models]) if old==tr]
                if not models: break
        qpreds={}
        for q in queries:
            vals=sorted({sim_word(m,q) for m in models})
            if not models: qpreds[q]={'status':'abstain','values':[]}
            elif len(vals)==1: qpreds[q]={'status':'unique','values':vals}
            else: qpreds[q]={'status':'compatible_set','values':vals}
        preds[cid]={'query_predictions':qpreds,'compatible_models':len(models),'queries_used':used}
    print(json.dumps({'type':'predictions','predictions':preds}),flush=True)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('--public',required=True); ap.add_argument('--mode',choices=['passive','active'],required=True); ap.add_argument('--budget',type=int,default=0)
    a=ap.parse_args(); pub=json.loads(open(a.public).read()); run(pub,a.budget,a.mode)
