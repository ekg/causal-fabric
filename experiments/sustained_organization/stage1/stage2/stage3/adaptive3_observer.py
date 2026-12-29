"""Stage-3 observer: passive / disjoint len3 / variable-depth / multi-step budgeted policies."""
from __future__ import annotations
from itertools import product
import argparse,json,sys
from adaptive3_core import POLICIES, all_models, sim_full, sim_final

def run(public,policy):
    spec=POLICIES[policy]; pool=[''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)]
    preds={}
    for case in public['cases']:
        cid=case['case_id']; traces=case['initial_traces']; queries=case['queries']
        models=all_models(traces); used=[]
        if spec['budget']>0 and models:
            for _ in range(spec['budget']):
                tvecs=[tuple(sim_final(m,q) for q in queries) for m in models]
                if policy!='multistep_budget5' and len(set(tvecs))<=1: break
                best=None
                for w in pool:
                    qt=[sim_full(m,w) for m in models]; groups={}
                    for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
                    if len(groups)<=1: continue
                    score=0
                    for idxs in groups.values(): score += len(idxs)**2 - len({tvecs[i] for i in idxs})
                    metric=(score,len(groups),-len(w),w)
                    if best is None or metric<best[0]: best=(metric,w)
                if best is None: break
                w=best[1]
                print(json.dumps({'type':'query','case_id':cid,'word':w}),flush=True)
                resp=json.loads(sys.stdin.readline()); used.append(w); tr=resp['trace']
                models=[m for m in models if sim_full(m,w)==tr]
                if not models: break
        qpreds={}
        for q in queries:
            vals=sorted({sim_final(m,q) for m in models})
            if not models: qpreds[q]={'status':'abstain','values':[]}
            elif len(vals)==1: qpreds[q]={'status':'unique','values':vals}
            else: qpreds[q]={'status':'compatible_set','values':vals}
        preds[cid]={'query_predictions':qpreds,'compatible_models':len(models),'queries_used':used}
    print(json.dumps({'type':'predictions','predictions':preds}),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--public',required=True); ap.add_argument('--policy',required=True)
    a=ap.parse_args(); run(json.loads(open(a.public).read()),a.policy)
