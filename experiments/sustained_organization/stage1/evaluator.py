"""Evaluator team: scores predictions after hidden reveal."""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from experiments.sustained_organization.stage1 import world_models

def evaluate(public,hidden,pred):
    cases={}; ok_lb=0; ok_profile=0; compatible=0; unique_hidden=0; total=0
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=pred['cases'][cid]
        expected_profile=world_models.residual_profile_from_traces(rec)
        lb=pr['residual_lower_bound']; prof_ok=(pr['residual_profile']==expected_profile)
        lb_valid=(lb<=truth['n_states'])
        candidates=pr.get('hidden_repair_class_candidates')
        abstain=(candidates is None or candidates==[])
        compat=False; uniq=False
        total+=1; ok_lb+=int(lb_valid); ok_profile+=int(prof_ok); compatible+=int(abstain); unique_hidden+=int(uniq)
        cases[cid]={'hidden_n_states':truth['n_states'],'hidden_repair_class':truth['hidden_repair_class'],
                    'predicted_lower_bound':lb,'lower_bound_valid':lb_valid,'profile_matches_public_truth':prof_ok,
                    'hidden_repair_prediction_absent':abstain}
    return {'observer_id':pred.get('observer_id'),'cases':cases,
            'summary':{'total':total,'lower_bound_valid':ok_lb,'profile_exact':ok_profile,
                       'hidden_repair_prediction_absent':compatible,'hidden_repair_unique':unique_hidden}}
if __name__=='__main__':
    pub=json.loads(Path(sys.argv[1]).read_text()); hid=json.loads(Path(sys.argv[2]).read_text())
    pred=json.loads(Path(sys.argv[3]).read_text()); out=evaluate(pub,hid,pred)
    Path(sys.argv[4]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
