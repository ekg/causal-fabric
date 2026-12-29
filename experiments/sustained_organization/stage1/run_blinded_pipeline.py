#!/usr/bin/env python3
"""Three-team blinded pipeline: generator -> isolated observers -> evaluator -> adversary."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[2]))
from experiments.sustained_organization.stage1 import world_models, evaluator

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden_truth','hidden','world_models','generator','private'))
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,
            'no_local_imports':all(not (i.startswith('experiments') or i in ('world_models','generator','evaluator')) for i in imports),
            'no_secret_access':not bad}
def sandbox_run(script,pubpath):
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); p=sb/'public_corpus.json'; p.write_bytes(Path(pubpath).read_bytes()); out=sb/'pred.json'
        subprocess.check_call([sys.executable,str(HERE/script),str(p),str(out)],cwd=str(sb))
        return json.loads(out.read_text())
def main():
    DATA.mkdir(exist_ok=True); (DATA/'private').mkdir(exist_ok=True)
    pub,hid=world_models.generate_moore_corpus()
    pp=DATA/'public_corpus.json'; hp=DATA/'private/hidden_truth.json'
    pp.write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n'); hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    audits={s:audit_observer(HERE/s) for s in ('observer_a.py','observer_b.py')}
    preds={}; evals={}
    for key,script in (('observer_a','observer_a.py'),('observer_b','observer_b.py')):
        pred=sandbox_run(script,pp); outp=DATA/f'observations_{key}.json'; outp.write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
        preds[key]={'path':str(outp.relative_to(HERE)),'sha256':sha(outp)}
        ev=evaluator.evaluate(pub,hid,pred); ep=DATA/f'evaluation_{key}.json'; ep.write_text(json.dumps(ev,indent=2,sort_keys=True)+'\n')
        evals[key]={'path':str(ep.relative_to(HERE)),'sha256':sha(ep),'summary':ev['summary']}
    subprocess.check_call([sys.executable,str(HERE/'adversary.py')])
    adv=json.loads((DATA/'adversarial_evaluation.json').read_text())
    manifest={'protocol':'generator -> isolated observer sandboxes containing only public_corpus -> evaluator hidden reveal -> adversary',
              'public_corpus_sha256':sha(pp),'hidden_truth_sha256':sha(hp),
              'observer_static_audits':audits,'predictions':preds,'evaluations':evals,
              'adversarial_evaluation_sha256':sha(DATA/'adversarial_evaluation.json'),
              'adversarial_indistinguishable_pair_certified':adv['indistinguishable_pair_certified'],
              'passive_active_gap':adv['passive_active_gap'],
              'ordering_evidence':'observers ran in temp dirs with only public corpus before hidden_truth was loaded by evaluator'}
    (DATA/'blinded_pipeline_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'audits':audits,'evals':{k:v['summary'] for k,v in evals.items()},'adv_pair':adv['indistinguishable_pair_certified'],'gaps':adv['passive_active_gap']},indent=2))
if __name__=='__main__': main()
