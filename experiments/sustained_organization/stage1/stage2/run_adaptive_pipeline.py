#!/usr/bin/env python3
"""Stage-2 three-team adaptive intervention pipeline."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[3]))
from experiments.sustained_organization.stage1.stage2 import adaptive_generator, adaptive_evaluator
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','world_models','generator','private'))
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,
            'no_local_imports':all(not (i.startswith('experiments') or i in ('world_models','generator','evaluator')) for i in imports),
            'no_secret_access':not bad}
def main():
    DATA.mkdir(exist_ok=True); (DATA/'private').mkdir(exist_ok=True)
    pub,hid=adaptive_generator.generate_corpus()
    pp=DATA/'adaptive_public.json'; hp=DATA/'private/adaptive_hidden.json'
    pp.write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n'); hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    audits={s:audit_observer(HERE/s) for s in ('adaptive_observer.py',)}
    evals={}
    for mode,budget in (('passive',0),('active',3)):
        preds,trans=adaptive_evaluator.run_observer(pp,hid,mode,budget)
        predp=DATA/f'adaptive_{mode}_predictions.json'; predp.write_text(json.dumps({'predictions':preds},indent=2,sort_keys=True)+'\n')
        trp=DATA/f'adaptive_{mode}_transcript.json'; trp.write_text(json.dumps({'transcript':trans},indent=2,sort_keys=True)+'\n')
        ep=DATA/f'adaptive_{mode}_eval.json'; ev=adaptive_evaluator.evaluate(pub,hid,preds,trans,mode,budget)
        ep.write_text(json.dumps(ev,indent=2,sort_keys=True)+'\n')
        evals[mode]={'path':str(ep.relative_to(HERE)),'sha256':sha(ep),'summary':ev['summary'],'predictions_path':str(predp.relative_to(HERE)),'predictions_sha256':sha(predp),'transcript_path':str(trp.relative_to(HERE)),'transcript_sha256':sha(trp)}
    subprocess.check_call([sys.executable,str(HERE/'adaptive_adversary.py')])
    adv=json.loads((DATA/'adaptive_adv_eval.json').read_text())
    man={'protocol':'adaptive oracle: observer subprocess in temp dir with only initial public depth-2 traces; evaluator holds hidden truth and mediates queries via JSON pipes',
         'public_sha256':sha(pp),'hidden_sha256':sha(hp),'observer_static_audits':audits,'evaluations':evals,'adversarial_cases':adv['cases'],'adversarial_pair_certificates':adv['pair_certificates'],'adversarial_evaluation_sha256':sha(DATA/'adaptive_adv_eval.json'),
         'adaptive_files':{f.name:sha(f) for f in sorted(DATA.glob('adaptive_*.json')) if f.name not in ('adaptive_manifest.json',)}}
    (DATA/'adaptive_manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'passive':evals['passive']['summary'],'active':evals['active']['summary'],'audits':audits},indent=2))
if __name__=='__main__': main()
