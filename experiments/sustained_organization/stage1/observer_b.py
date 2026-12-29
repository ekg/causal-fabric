"""Observer team B: independent depth-residual partition refinement; reads only public traces."""
from __future__ import annotations
import json, sys

def predict(public):
    cases={}
    for case in public['cases']:
        D=case['max_depth']; traces=case['traces']; by_len={d:{} for d in range(D+1)}
        # compute continuation value function for each prefix at each depth using suffix final outputs
        for w,seq in traces.items():
            if len(w)==D:
                for d in range(D+1):
                    p=w[:d]
                    by_len[d].setdefault(p,{})[w[d:]]=seq[-1]
        prof={}
        for d in range(D+1):
            sigs={p:json.dumps(resp,sort_keys=True) for p,resp in by_len[d].items()}
            prof[str(d)]=len(set(sigs.values()))
        cases[case['case_id']]={'residual_profile':prof,'residual_lower_bound':max(prof.values())}
    return {'observer_id':'org_observer_b_partition_refinement_v1','protocol':{'inputs':'public_corpus.json only','hidden_input_used':False},'cases':cases}
if __name__=='__main__':
    pub=json.loads(open(sys.argv[1]).read()); json.dump(predict(pub),open(sys.argv[2],'w'),indent=2,sort_keys=True)
