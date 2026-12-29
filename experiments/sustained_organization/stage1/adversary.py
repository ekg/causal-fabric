"""Adversary/evaluator team: unseen models, indistinguishable pair, passive/active gap."""
from __future__ import annotations
import json,random,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[2]))
from experiments.sustained_organization.stage1 import world_models,evaluator
def run_obs(script,public):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'public_corpus.json'; p.write_text(json.dumps(public)); out=Path(td)/'pred.json'
        subprocess.check_call([sys.executable,str(HERE/script),str(p),str(out)],cwd=td)
        return json.loads(out.read_text())
def make_case(cid,delta,out,D=3):
    full=world_models.moore_trace_table(delta,out,0,4)
    qs=[''.join(map(str,w)) for w in __import__('itertools').product((0,1),repeat=4)]
    pub={'case_id':cid,'max_depth':D,'queries':qs,'traces':{w:s for w,s in full.items() if len(w)<=D}}
    hid={'n_states':len(delta),'delta':delta,'output':out,'query_outputs':{w:full[w][-1] for w in qs},
         'hidden_repair_class':('self-maintaining' if world_models.self_maintaining_structural(delta) else 'not-self-maintaining')}
    return pub,hid
def build_adversarial():
    rng=random.Random(9090); cases=[]; hidden={}
    for i in range(8):
        n=rng.choice([2,3,3,4]); delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]; out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f'unseen_{i:02d}',delta,out); cases.append(p); hidden[p['case_id']]=h
    # exact pair: same reachable behavior, n3 has unreachable absorbing state 2 => different terminal SCC class
    p0,h0=make_case('pair_0',[[1,1],[0,0]],[0,1]); p1,h1=make_case('pair_1',[[1,1],[0,0],[2,2]],[0,1,0])
    cases += [p0,p1]; hidden['pair_0']=h0; hidden['pair_1']=h1
    return {'corpus_version':'sustained-org-adversarial-v2','cases':cases},{'corpus_version':'sustained-org-adversarial-v2','cases':hidden}
def main():
    pub,hid=build_adversarial(); base=HERE/'data'
    (base/'adversarial_public_corpus.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (base/'adversarial_truth.json').write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    res={}
    for key,script in (('observer_a','observer_a.py'),('observer_b','observer_b.py')):
        pred=run_obs(script,pub); ev=evaluator.evaluate(pub,hid,pred); res[key]={'predictions':pred,'evaluation':ev}
    r0=pub['cases'][-2]; r1=pub['cases'][-1]; same=(r0['traces']==r1['traces'] and r0['queries']==r1['queries'])
    c0=hid['cases']['pair_0']['hidden_repair_class']; c1=hid['cases']['pair_1']['hidden_repair_class']
    diff=(c0!=c1); pair={'same_public_traces':same,'different_hidden_classes':diff,'hidden_classes':[c0,c1],
                         'n_states':[len(hid['cases']['pair_0']['delta']),len(hid['cases']['pair_1']['delta'])],'structural_predicate':'unique terminal SCC including unreachable states'}
    mainpub=json.loads((base/'public_corpus.json').read_text())
    full=json.loads((base/'private/hidden_truth.json').read_text())
    active=len({json.dumps(c['traces'],sort_keys=True)+json.dumps(c['queries']) for c in mainpub['cases']})
    gaps=[]
    for w in ('000','111'):
        gaps.append({'word':w,'passive_classes':len({c['traces'][w] for c in mainpub['cases']}),'active_classes':active})
    out={'adversarial_cases':len(pub['cases']),'indistinguishable_pair_certified':bool(same and diff),
         'pair_certificate':pair,'observers':res,'passive_active_gap':gaps}
    (base/'adversarial_evaluation.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('ADV',len(pub['cases']),out['indistinguishable_pair_certified'],gaps,{k:v['evaluation']['summary'] for k,v in res.items()})
if __name__=='__main__': main()
