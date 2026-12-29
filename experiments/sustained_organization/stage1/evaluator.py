"""Evaluator team: scores held-out query predictions after hidden truth reveal."""
from __future__ import annotations
import json,sys
def evaluate(public,hidden,pred):
    cases={}; total=correct=wrong=abstain=0; totalq=0
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=pred['cases'][cid]
        qpreds=pr.get('query_predictions',{}); qtruth=truth['query_outputs']
        cp=cw=ca=0
        for q in rec['queries']:
            totalq+=1; val=qpreds.get(q,'abstain')
            if val=='abstain': ca+=1; abstain+=1
            elif val==qtruth[q]: cp+=1; correct+=1
            else: cw+=1; wrong+=1
        total+=1
        cases[cid]={'hidden_repair_class':truth['hidden_repair_class'],'hidden_n_states':truth['n_states'],
                    'predicted':cp+cw,'correct':cp,'wrong':cw,'abstain':ca,
                    'in_class':truth['n_states']<=3}
    return {'observer_id':pred.get('observer_id'),'cases':cases,
            'summary':{'total_cases':total,'total_queries':totalq,'predicted':correct+wrong,
                       'correct_predicted':correct,'wrong_predicted':wrong,'abstain':abstain,
                       'wrong_on_in_class':sum(c['wrong'] for c in cases.values() if c['in_class'])}}
if __name__=='__main__':
    from pathlib import Path
    pub=json.loads(Path(sys.argv[1]).read_text()); hid=json.loads(Path(sys.argv[2]).read_text()); pred=json.loads(Path(sys.argv[3]).read_text())
    out=evaluate(pub,hid,pred); Path(sys.argv[4]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
