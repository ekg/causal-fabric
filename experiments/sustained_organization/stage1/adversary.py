"""Adversary/evaluator team: unseen worlds, exact indistinguishable pair, passive/active gap."""
from __future__ import annotations
import json,random,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[2]))
from experiments.sustained_organization.stage1 import world_models,evaluator

def run_observer(script,public):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'public_corpus.json'; p.write_text(json.dumps(public)); out=Path(td)/'pred.json'
        subprocess.check_call([sys.executable,str(HERE/script),str(p),str(out)],cwd=td)
        return json.loads(out.read_text())

def build_adversarial():
    rng=random.Random(9090); cases=[]; hidden={}
    for i in range(8):
        n=rng.choice([3,4,5]); delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]; out=[rng.randrange(2) for _ in range(n)]
        D=5; traces=world_models.moore_trace_table(delta,out,0,D); cid=f'unseen_{i:02d}'
        cases.append({'case_id':cid,'max_depth':D,'traces':traces})
        hidden[cid]={'n_states':n,'delta':delta,'output':out,'hidden_repair_class':('self-maintaining' if world_models.self_maintaining_structural(delta) else 'not-self-maintaining')}
    # exact pair: same reachable 2-state behavior; W2 adds unreachable absorbing state 2 -> two terminal SCCs
    deltaA=[[1,1],[0,0]]; outA=[0,1]
    deltaB=[[1,1],[0,0],[2,2]]; outB=[0,1,0]
    trA=world_models.moore_trace_table(deltaA,outA,0,4); trB=world_models.moore_trace_table(deltaB,outB,0,4)
    cases += [{'case_id':'pair_0','max_depth':4,'traces':trA},{'case_id':'pair_1','max_depth':4,'traces':trB}]
    hidden['pair_0']={'n_states':2,'delta':deltaA,'output':outA,'hidden_repair_class':('self-maintaining' if world_models.self_maintaining_structural(deltaA) else 'not-self-maintaining')}
    hidden['pair_1']={'n_states':3,'delta':deltaB,'output':outB,'hidden_repair_class':('self-maintaining' if world_models.self_maintaining_structural(deltaB) else 'not-self-maintaining')}
    return {'corpus_version':'sustained-org-adversarial-v1','cases':cases},{'corpus_version':'sustained-org-adversarial-v1','cases':hidden}

def main():
    pub,hid=build_adversarial(); base=HERE/'data'
    (base/'adversarial_public_corpus.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (base/'adversarial_truth.json').write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    res={}
    for key,script in (('observer_a','observer_a.py'),('observer_b','observer_b.py')):
        pred=run_observer(script,pub); ev=evaluator.evaluate(pub,hid,pred); res[key]={'predictions':pred,'evaluation':ev}
    r0=next(c for c in pub['cases'] if c['case_id']=='pair_0'); r1=next(c for c in pub['cases'] if c['case_id']=='pair_1')
    same_public=(r0['traces']==r1['traces'])
    c0=hid['cases']['pair_0']['hidden_repair_class']; c1=hid['cases']['pair_1']['hidden_repair_class']
    pair_cert={'same_public_traces':same_public,'hidden_classes':[c0,c1],'different_hidden_classes':c0!=c1,
               'pair0_n_states':2,'pair1_n_states':3,'structural_predicate':'unique terminal SCC incl unreachable states'}
    pair_certified=bool(same_public and c0!=c1)
    mainpub=json.loads((base/'public_corpus.json').read_text())
    active=len({json.dumps(c['traces'],sort_keys=True) for c in mainpub['cases']})
    gaps=[{'word':w,'passive_classes':len({c['traces'][w] for c in mainpub['cases']}),'active_classes':active} for w in ('0000','1111')]
    out={'adversarial_cases':len(pub['cases']),'indistinguishable_pair_certified':pair_certified,
         'pair_certificate':pair_cert,'observers':res,'passive_active_gap':gaps}
    (base/'adversarial_evaluation.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('ADV',len(pub['cases']),pair_certified,pair_cert,gaps,{k:v['evaluation']['summary'] for k,v in res.items()})
if __name__=='__main__': main()
