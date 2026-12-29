"""Stage-5 isolated observer: partial controllability, seeded randomized, error-tolerant noisy and generalized intervention policies."""
from __future__ import annotations
from itertools import product
import argparse,json,sys
from adaptive5_core import (POLICIES,INTERVENTION_QUERY,allowed_words,all_models,sim_full,sim_final,
  query_selection,predict_from_models,model_has_unreachable,hamming,generalized_probe)

def run(public,policy):
    spec=POLICIES[policy]; preds={}
    for case in public['cases']:
        cid=case['case_id']; traces=case['initial_traces']; queries=case['queries']
        constraint=case['control_constraint']; pool=allowed_words(constraint,spec['depths'])
        models=all_models(traces); used=[]
        if spec.get('interventional'):
            print(json.dumps({'type':'intervention','case_id':cid,'query_type':INTERVENTION_QUERY}),flush=True)
            resp=json.loads(sys.stdin.readline())['response']
            models=[m for m in models if generalized_probe(m[1],m[2])==resp]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=query_selection(models,queries,pool,spec,cid,step)
                if w is None: break
                print(json.dumps({'type':'query','case_id':cid,'word':w}),flush=True)
                resp=json.loads(sys.stdin.readline()); tr=resp['trace']; used.append(w)
                if spec.get('noisy'):
                    tol=spec['error_tolerance']; models=[m for m in models if hamming(sim_full(m,w),tr)<=tol]
                else:
                    models=[m for m in models if sim_full(m,w)==tr]
                if not models: break
        preds[cid]={'query_predictions':predict_from_models(models,queries),'compatible_models':len(models),'queries_used':used}
    print(json.dumps({'type':'predictions','predictions':preds}),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--public',required=True); ap.add_argument('--policy',required=True)
    a=ap.parse_args(); run(json.loads(open(a.public).read()),a.policy)
