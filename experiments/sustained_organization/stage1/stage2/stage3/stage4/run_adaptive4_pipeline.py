#!/usr/bin/env python3
"""Stage-4 adaptive pipeline: isolated subprocess observers, randomized policies, intervention probes, raw manifests."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[5]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4 import adaptive4_core as ac
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','adaptive4_core_hidden','private'))
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,
            'no_local_imports':all(not (i.startswith('experiments') or i in ('generator','evaluator','monotonicity')) for i in imports),
            'no_secret_access':not bad}
def run_policy(pubpath,pub,hid,policy):
    spec=ac.POLICIES[policy]
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); p=sb/'public.json'; p.write_bytes(Path(pubpath).read_bytes())
        (sb/'adaptive4_core.py').write_bytes((HERE/'adaptive4_core.py').read_bytes())
        pr=subprocess.Popen([sys.executable,str(HERE/'adaptive4_observer.py'),'--public',str(p),'--policy',policy],cwd=str(sb),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        trans=[]; int_trans=[]; preds=None
        while True:
            line=pr.stdout.readline()
            if not line: break
            msg=json.loads(line)
            if msg.get('type')=='query':
                cid=msg['case_id']; w=msg['word']
                if len([x for x in trans if x['case_id']==cid])>=spec['budget']: raise RuntimeError('budget')
                tr=hid['cases'][cid]['full_traces_up_to_6'][w]; trans.append({'case_id':cid,'word':w})
                pr.stdin.write(json.dumps({'trace':tr})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='intervention':
                cid=msg['case_id']; res=ac.intervention_probe(hid['cases'][cid]['delta'])
                int_trans.append({'case_id':cid,'query_type':msg['query_type'],'response':res['response'],'unreachable_states':res['unreachable_states']})
                pr.stdin.write(json.dumps({'response':res['response']})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='predictions': preds=msg['predictions']; break
        pr.stdin.close(); rc=pr.wait(timeout=180)
        if rc!=0 or preds is None: raise RuntimeError('observer failed')
        return preds,trans,int_trans
def main():
    DATA.mkdir(parents=True,exist_ok=True)
    mpub,mhid=ac.generate_main(); apub,ahid=ac.generate_adversarial()
    all_pub={'corpus_version':'sustained-org-adaptive-s4-combined-v1','cases':mpub['cases']+apub['cases']}
    all_hid={'corpus_version':'sustained-org-adaptive-s4-combined-v1','cases':{**mhid['cases'],**ahid['cases']}}
    for fn,obj in [('adaptive4_main_public.json',mpub),('adaptive4_main_hidden.json',mhid),('adaptive4_adv_public.json',apub),('adaptive4_adv_hidden.json',ahid),('adaptive4_combined_public.json',all_pub),('adaptive4_combined_hidden.json',all_hid)]:
        (DATA/fn).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
    audits={'adaptive4_observer.py':audit_observer(HERE/'adaptive4_observer.py')}
    evals={}; files={}; raw_names=[]
    for policy in ac.POLICIES:
        preds,trans,int_trans=run_policy(DATA/'adaptive4_combined_public.json',all_pub,all_hid,policy)
        ev=ac.evaluate(all_pub,all_hid,preds,trans,int_trans,policy)
        paths={}
        for kind,obj in [('predictions',{'predictions':preds}),('transcript',{'transcript':trans}),('intervention_transcript',{'transcript':int_trans}),
                         ('eval',ev),('budgets',{'budgets':{cid:len([t for t in trans if t['case_id']==cid]) for cid in all_hid['cases']},
                           'intervention_budgets':{cid:len([t for t in int_trans if t['case_id']==cid]) for cid in all_hid['cases']},
                           'config':ac.POLICIES[policy]}),
                         ('abstention_sets',{'abstention_cases':[cid for cid,c in ev['cases'].items() if c['status']=='abstention'],
                           'abstention_cells':[{'case_id':cid,'query':q} for cid,c in ev['cases'].items() for q in c['abstention_cells']]})]:
            fn=f'adaptive4_{policy}_{kind}.json'; (DATA/fn).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
            paths[kind]=fn; raw_names.append(fn)
        files[policy]=paths; evals[policy]=ev
    certs=ac.nonidentifiability_certificates(all_hid)
    int_certs=ac.intervention_certificates(all_hid)
    class_counts={}
    for cid,c in all_hid['cases'].items(): class_counts[c['structural_class']]=class_counts.get(c['structural_class'],0)+1
    summary={'policies':{p:evals[p]['summary'] for p in evals},'nonidentifiability_pairs':certs,'intervention_certificates':int_certs,
             'case_structural_class_counts':class_counts,'randomized_policies':[p for p,s in ac.POLICIES.items() if s.get('randomized')],
             'interventional_policies':[p for p,s in ac.POLICIES.items() if s.get('interventional')],
             'zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in evals),
             'n7_n8_case_ids':sorted([cid for cid,c in all_hid['cases'].items() if c['n_states'] in (7,8)])}
    raw_corpus=['adaptive4_main_public.json','adaptive4_main_hidden.json','adaptive4_adv_public.json','adaptive4_adv_hidden.json','adaptive4_combined_public.json','adaptive4_combined_hidden.json']
    rawhashes={f:sha(DATA/f) for f in raw_corpus+raw_names}
    man={'protocol':'observer subprocess in temp sandbox with public initial traces only; evaluator holds hidden raw delta/output and mediates budgeted input queries (length3/4/5) disjoint from length6 targets plus optional edge-redirect-unreachable intervention probe; raw traces, budgets, predictions, abstention sets stored',
         'observer_static_audits':audits,'files':files,'evaluations_sha256':{p:sha(DATA/files[p]['eval']) for p in files},
         'raw_file_sha256':rawhashes,'main_cases':len(mpub['cases']),'adversarial_cases':len(apub['cases']),'combined_cases':len(all_pub['cases'])}
    (DATA/'adaptive4_summary.json').write_text(json.dumps({'summary':summary,'manifest':man,'nonidentifiability_pairs':certs,'intervention_certificates':int_certs},indent=2,sort_keys=True)+'\n')
    print(json.dumps({'policies':{p:evals[p]['summary'] for p in evals},'classes':class_counts,'n7n8':summary['n7_n8_case_ids'],'cert':[c['no_bounded_query_resolves_class'] for c in certs],'int':[c['intervention_separates_machines'] for c in int_certs]},indent=2))
if __name__=='__main__': main()
