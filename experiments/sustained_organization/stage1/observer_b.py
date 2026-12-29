"""Observer team B: independent recursive transition-tree version-space predictor."""
from __future__ import annotations
import json,sys
from itertools import product

def gen_machines(n):
    # generate transition tables by nested recursion (independent implementation)
    ranges=[list(product(range(n),repeat=2)) for _ in range(n)]
    for delta in product(*ranges):
        for out in product((0,1),repeat=n):
            yield list(delta),list(out)

def fits(delta,out,traces):
    for w,seq in traces.items():
        st=0
        if str(out[st]) != seq[0]: return False
        for i,a in enumerate(w):
            st=delta[st][int(a)]
            if str(out[st]) != seq[i+1]: return False
    return True

def predict(public):
    cases={}
    for case in public['cases']:
        models=[]; chosen=None
        for n in (1,2,3):
            cur=[(d,o) for d,o in gen_machines(n) if fits(d,o,case['traces'])]
            if cur: models=cur; chosen=n; break
        qpreds={}
        for q in case['queries']:
            vals=set()
            for d,o in models:
                st=0
                for ch in q: st=d[st][int(ch)]
                vals.add(str(o[st]))
            qpreds[q]=next(iter(vals)) if len(vals)==1 else 'abstain'
        cases[case['case_id']]={'query_predictions':qpreds,'consistent_minimal_states':chosen,'consistent_models':len(models)}
    return {'observer_id':'org_observer_b_tree_version_v1','protocol':{'inputs':'public_corpus.json only','model_bounds':'smallest consistent n in {1,2,3}'},'cases':cases}
if __name__=='__main__':
    pub=json.loads(open(sys.argv[1]).read()); json.dump(predict(pub),open(sys.argv[2],'w'),indent=2,sort_keys=True)
