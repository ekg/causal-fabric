"""Observer team A: residual-response signature observer; reads only public traces."""
from __future__ import annotations
import json, sys

def profile(case):
    traces=case['traces']; D=case['max_depth']; words=[w for w in traces if len(w)==D]
    out={}
    for d in range(D+1):
        prefixes=sorted({w[:d] for w in words}); classes={}
        for p in prefixes:
            key=tuple((w[d:], traces[w][-1]) for w in words if w.startswith(p))
            classes[p]=key
        out[str(d)]=len(set(classes.values()))
    return out

def predict(public):
    cases={}
    for case in public['cases']:
        prof=profile(case)
        cases[case['case_id']]={'residual_profile':prof,'residual_lower_bound':max(prof.values()),
                                'note':'only behavioral trace predictions; hidden structural terminal-SCC class is intentionally not predicted'}
    return {'observer_id':'org_observer_a_residual_signature_v1','protocol':{'inputs':'public_corpus.json only','hidden_input_used':False},'cases':cases}
if __name__=='__main__':
    pub=json.loads(open(sys.argv[1]).read()); json.dump(predict(pub),open(sys.argv[2],'w'),indent=2,sort_keys=True)
