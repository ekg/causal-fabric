"""Observer team A: exact version-space held-out query predictor (reads only public corpus)."""
from __future__ import annotations
import json,sys
from itertools import product

def _consistent(n,delta,out,traces):
    # simulate every observed word
    for word,seq in traces.items():
        s=0
        if str(out[s])!=seq[0]: return False
        for k,ch in enumerate(word):
            s=delta[s][int(ch)]
            if str(out[s])!=seq[k+1]: return False
    return True

def version_models(traces):
    models=[]
    for n in (1,2,3):
        for out in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]
                if _consistent(n,delta,out,traces): models.append((n,delta,out))
        if models: return models  # minimal consistent state count sufficient for predictions
    return models

def predict(public):
    cases={}
    for case in public['cases']:
        models=version_models(case['traces']); preds={}
        for q in case['queries']:
            vals=set()
            for n,delta,out in models:
                s=0
                for ch in q: s=delta[s][int(ch)]
                vals.add(str(out[s]))
            preds[q]=next(iter(vals)) if len(vals)==1 else 'abstain'
        cases[case['case_id']]={'query_predictions':preds,
                                'consistent_minimal_models':len(models)}
    return {'observer_id':'org_observer_a_version_space_v1','protocol':{'inputs':'public_corpus.json only','model_bounds':'smallest consistent n in {1,2,3}'},'cases':cases}
if __name__=='__main__':
    pub=json.loads(open(sys.argv[1]).read()); json.dump(predict(pub),open(sys.argv[2],'w'),indent=2,sort_keys=True)
