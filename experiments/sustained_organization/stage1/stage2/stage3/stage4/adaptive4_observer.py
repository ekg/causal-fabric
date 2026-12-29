"""Stage-4 isolated observer: deterministic/randomized budgeted and intervention policies."""
from __future__ import annotations
from itertools import product
import argparse,json,sys
from adaptive4_core import POLICIES,INTERVENTION_QUERY,all_models,sim_full,sim_final,query_selection,predict_from_models,model_has_unreachable

def run(public,policy):
    spec=POLICIES[policy]; pool=[''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)]
    preds={}
    for case in public['cases']:
        cid=case['case_id']; traces=case['initial_traces']; queries=case['queries']
        models=all_models(traces); used=[]
        if spec.get('interventional'):
            print(json.dumps({'type':'intervention','case_id':cid,'query_type':INTERVENTION_QUERY}),flush=True)
            resp=json.loads(sys.stdin.readline()); models=[m for m in models if model_has_unreachable(m)==bool(resp.get('response'))]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=query_selection(models,queries,pool,spec,cid,step)
                if w is None: break
                print(json.dumps({'type':'query','case_id':cid,'word':w}),flush=True)
                resp=json.loads(sys.stdin.readline()); used.append(w)
                tr=resp['trace']; models=[m for m in models if sim_full(m,w)==tr]
                if not models: break
        preds[cid]={'query_predictions':predict_from_models(models,queries),'compatible_models':len(models),'queries_used':used}
    print(json.dumps({'type':'predictions','predictions':preds}),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--public',required=True); ap.add_argument('--policy',required=True)
    a=ap.parse_args(); run(json.loads(open(a.public).read()),a.policy)
