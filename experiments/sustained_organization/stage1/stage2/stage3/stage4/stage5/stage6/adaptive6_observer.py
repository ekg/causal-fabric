"""Stage-6 isolated observer: blocked-aware state-dependent partial control, randomized/noisy/interventional policies."""
from __future__ import annotations
import argparse,json,sys
from adaptive6_core import (POLICIES,INTERVENTION_QUERY,all_query_pool,all_models,sim_blocked,
  query_selection,predict_from_models,generalized_probe6,hamming)
def run(public,policy):
    spec=POLICIES[policy]; preds={}
    for case in public['cases']:
        cid=case['case_id']; pattern=case['control_pattern']; traces=case['initial_traces']; queries=case['queries']
        pool=all_query_pool(); models=all_models(traces,pattern); used=[]
        if spec.get('interventional'):
            print(json.dumps({'type':'intervention','case_id':cid,'query_type':INTERVENTION_QUERY}),flush=True)
            resp=json.loads(sys.stdin.readline())['response']
            models=[m for m in models if generalized_probe6(m[1],m[2],pattern)==resp]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=query_selection(models,queries,pool,spec,cid,step,pattern)
                if w is None: break
                print(json.dumps({'type':'query','case_id':cid,'word':w}),flush=True)
                resp=json.loads(sys.stdin.readline()); tr=resp['trace']; used.append(w)
                if spec.get('noisy'):
                    tol=spec['error_tolerance']; models=[m for m in models if hamming(sim_blocked(m,w,pattern),tr)<=tol]
                else:
                    models=[m for m in models if sim_blocked(m,w,pattern)==tr]
                if not models: break
        preds[cid]={'query_predictions':predict_from_models(models,queries,pattern),
          'compatible_models':len(models),'queries_used':used}
    print(json.dumps({'type':'predictions','predictions':preds}),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--public',required=True); ap.add_argument('--policy',required=True)
    a=ap.parse_args(); run(json.loads(open(a.public).read()),a.policy)
