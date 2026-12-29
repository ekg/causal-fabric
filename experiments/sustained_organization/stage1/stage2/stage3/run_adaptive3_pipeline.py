#!/usr/bin/env python3
"""Stage-3 adaptive pipeline: isolated observer subprocesses with evaluator-held oracle, 4 policies, up to n=6."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[4]))
from experiments.sustained_organization.stage1.stage2.stage3 import adaptive3_core as ac
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','adaptive_generator','generator','private'))
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,
            'no_local_imports':all(not (i.startswith('experiments') or i in ('generator','evaluator')) for i in imports),
            'no_secret_access':not bad}
def run_policy(pubpath,pub,hid,policy):
    spec=ac.POLICIES[policy]
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); p=sb/'public.json'; p.write_bytes(Path(pubpath).read_bytes())
        # copy core helper for observer sandbox so observer has no repo import
        (sb/'adaptive3_core.py').write_bytes((HERE/'adaptive3_core.py').read_bytes())
        pr=subprocess.Popen([sys.executable,str(HERE/'adaptive3_observer.py'),'--public',str(p),'--policy',policy],cwd=str(sb),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        used={}; trans=[]; preds=None
        while True:
            line=pr.stdout.readline()
            if not line: break
            msg=json.loads(line)
            if msg.get('type')=='query':
                cid=msg['case_id']; w=msg['word']; used[cid]=used.get(cid,0)+1
                if used[cid]>spec['budget'] or cid not in hid['cases']: raise RuntimeError('budget')
                tr=hid['cases'][cid]['full_traces_up_to_6'][w]; trans.append({'case_id':cid,'word':w})
                pr.stdin.write(json.dumps({'trace':tr})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='predictions': preds=msg['predictions']; break
        pr.stdin.close(); rc=pr.wait(timeout=180)
        if rc!=0 or preds is None: raise RuntimeError('observer failed')
        return preds,trans

def main():
    DATA.mkdir(exist_ok=True)
    mpub,mhid=ac.generate_main(); apub,ahid=ac.generate_adversarial()
    all_pub={'corpus_version':'sustained-org-adaptive-s3-combined-v1','cases':mpub['cases']+apub['cases']}
    all_hid={'corpus_version':'sustained-org-adaptive-s3-combined-v1','cases':{**mhid['cases'],**ahid['cases']}}
    (DATA/'adaptive3_main_public.json').write_text(json.dumps(mpub,indent=2,sort_keys=True)+'\n')
    (DATA/'adaptive3_main_hidden.json').write_text(json.dumps(mhid,indent=2,sort_keys=True)+'\n')
    (DATA/'adaptive3_adv_public.json').write_text(json.dumps(apub,indent=2,sort_keys=True)+'\n')
    (DATA/'adaptive3_adv_hidden.json').write_text(json.dumps(ahid,indent=2,sort_keys=True)+'\n')
    (DATA/'adaptive3_combined_public.json').write_text(json.dumps(all_pub,indent=2,sort_keys=True)+'\n')
    (DATA/'adaptive3_combined_hidden.json').write_text(json.dumps(all_hid,indent=2,sort_keys=True)+'\n')
    audits={'adaptive3_observer.py':audit_observer(HERE/'adaptive3_observer.py')}
    evals={}; files={}
    for policy in ac.POLICIES:
        preds,trans=run_policy(DATA/'adaptive3_combined_public.json',all_pub,all_hid,policy)
        ev=ac.evaluate(all_pub,all_hid,preds,trans,policy)
        pp=DATA/f'adaptive3_{policy}_predictions.json'; tp=DATA/f'adaptive3_{policy}_transcript.json'; ep=DATA/f'adaptive3_{policy}_eval.json'
        tt=DATA/f'adaptive3_{policy}_budgets.json'
        budgets={cid:len([t for t in trans if t['case_id']==cid]) for cid in all_hid['cases']}
        pp.write_text(json.dumps({'predictions':preds},indent=2,sort_keys=True)+'\n')
        tp.write_text(json.dumps({'transcript':trans},indent=2,sort_keys=True)+'\n')
        ep.write_text(json.dumps(ev,indent=2,sort_keys=True)+'\n')
        tt.write_text(json.dumps({'budgets':budgets,'config':ac.POLICIES[policy]},indent=2,sort_keys=True)+'\n')
        evals[policy]={'evaluation':ev,'predictions_sha256':sha(pp),'transcript_sha256':sha(tp),'eval_sha256':sha(ep),'budgets_sha256':sha(tt)}
        files[policy]={'predictions':pp.name,'transcript':tp.name,'eval':ep.name,'budgets':tt.name}
    # unreachable pair certificates n=2..5 vs n+1
    certs=[]
    for n in (2,3,4,5):
        a=all_hid['cases'][f's3pair_{n}_{n+1}_a']; b=all_hid['cases'][f's3pair_{n}_{n+1}_b']
        same=all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n))
        reached={0}; st=[0]
        while st:
            u=st.pop()
            for act in range(2):
                v=b['delta'][u][act]
                if v not in reached: reached.add(v); st.append(v)
        unreach=sorted(set(range(n+1))-reached)
        certs.append({'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':same,'same_full_traces_up_to_6':a['full_traces_up_to_6']==b['full_traces_up_to_6'],
                      'unreachable_states_b':unreach,'terminal_scc_counts':[a['terminal_scc_count'],b['terminal_scc_count']],
                      'hidden_classes':[a['hidden_class'],b['hidden_class']],
                      'no_bounded_query_resolves_class':bool(same and unreach==[n] and a['terminal_scc_count']!=b['terminal_scc_count'] and a['full_traces_up_to_6']==b['full_traces_up_to_6'])})
    # requirement: some policy reduces compatible cells AND out-of-class wrong cells vs stage2_len3_budget3
    base=evals['stage2_len3_budget3']['evaluation']['summary']; improved=[]
    for pol in ('variable_depth_budget4','multistep_budget5'):
        sm=evals[pol]['evaluation']['summary']
        if sm['cell_compatible_set']<base['cell_compatible_set'] and sm['out_of_class_wrong_cells']<base['out_of_class_wrong_cells']:
            improved.append(pol)
    summary={'policies':{p:evals[p]['evaluation']['summary'] for p in evals},'unreachable_pairs':certs,
             'stage2_baseline_published':{'compatible_cells':17,'out_of_class_wrong_cells':1,'in_class_wrong_cells':0},
             'policies_improving_both_vs_stage2_policy':improved,'zero_in_class_wrong_all':all(evals[p]['evaluation']['summary']['in_class_wrong_cells']==0 for p in evals)}
    man={'protocol':'observer subprocess in temp sandbox with public initial traces only; evaluator holds hidden and mediates policy-bounded queries (length3/4/5) disjoint from target length6 cells; raw predictions/transcripts/budgets stored',
         'observer_static_audits':audits,'files':files,'evaluations_sha256':{p:evals[p]['eval_sha256'] for p in evals},
         'main_cases':len(mpub['cases']),'adversarial_cases':len(apub['cases']),'combined_cases':len(all_pub['cases']),
         'raw_file_sha256':{f:sha(DATA/f) for f in ['adaptive3_main_public.json','adaptive3_main_hidden.json','adaptive3_adv_public.json','adaptive3_adv_hidden.json','adaptive3_combined_public.json','adaptive3_combined_hidden.json']+[name for pol in files for name in files[pol].values()]}}
    (DATA/'adaptive3_summary.json').write_text(json.dumps({'summary':summary,'manifest':man,'unreachable_pairs':certs},indent=2,sort_keys=True)+'\n')
    print(json.dumps({'policies':{p:evals[p]['evaluation']['summary'] for p in evals},'improved':improved,'pairs':[c['no_bounded_query_resolves_class'] for c in certs]},indent=2))
if __name__=='__main__': main()
