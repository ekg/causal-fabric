#!/usr/bin/env python3
"""Stage-5 adaptive pipeline: Stage-4 cases + partial-control languages + noisy channel + generalized interventions."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[6]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5 import adaptive5_core as ac
STAGE4=HERE.parents[1] if False else HERE.parent/'data'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','private'))
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,
            'no_local_imports':all(not (i.startswith('experiments') or i in ('generator','evaluator')) for i in imports),
            'no_secret_access':not bad}
def build_cases():
    s4=HERE.parents[0].parent if False else HERE.parent.parent/'data'
    # HERE = .../stage5; sibling stage4 data is HERE.parent/'data'
    s4data=HERE.parent/'data'
    pub4=json.loads((s4data/'adaptive4_combined_public.json').read_text())
    hid4=json.loads((s4data/'adaptive4_combined_hidden.json').read_text())
    main_pub=json.loads((s4data/'adaptive4_main_public.json').read_text())
    adv_pub=json.loads((s4data/'adaptive4_adv_public.json').read_text())
    pub=[]; hid={}
    for idx,rec in enumerate(pub4['cases']):
        cid=rec['case_id']; c=hid4['cases'][cid]; constraint=ac.CONTROL_CONSTRAINTS[idx%3]
        delta=c['delta']; out=c['output']; full=ac.trace_table(delta,out,6)
        qs=ac.target_queries(constraint)
        init={w:full[w] for w in ac.allowed_words(constraint,[0,1,2])}
        pub.append({'case_id':cid,'max_initial_depth':2,'control_constraint':constraint,'queries':qs,'initial_traces':init})
        reach=ac.reachable_states(delta)
        hid[cid]={'n_states':len(delta),'delta':delta,'output':out,'control_constraint':constraint,
          'query_outputs':{q:full[q][-1] for q in qs},'full_traces_up_to_6':full,
          'terminal_scc_count':ac.terminal_scc_count(delta),'reachable_states':reach,
          'unreachable_states':sorted(set(range(len(delta)))-set(reach)),
          'structural_class':ac.structural_class(delta),'has_unreachable_state':len(reach)<len(delta)}
    all_pub={'corpus_version':'sustained-org-adaptive-s5-v1','cases':pub}
    all_hid={'corpus_version':'sustained-org-adaptive-s5-v1','cases':hid}
    main_ids=[c['case_id'] for c in main_pub['cases']]
    mp=[c for c in pub if c['case_id'] in set(main_ids)]; ap=[c for c in pub if c['case_id'] not in set(main_ids)]
    return {'main_public':{'corpus_version':'sustained-org-adaptive-s5-main','cases':mp},
            'main_hidden':{'corpus_version':'sustained-org-adaptive-s5-main','cases':{k:hid[k] for k in main_ids}},
            'adv_public':{'corpus_version':'sustained-org-adaptive-s5-adv','cases':ap},
            'adv_hidden':{'corpus_version':'sustained-org-adaptive-s5-adv','cases':{k:hid[k] for k in hid if k not in set(main_ids)}},
            'combined_public':all_pub,'combined_hidden':all_hid}
def run_policy(pubpath,pub,hid,policy):
    spec=ac.POLICIES[policy]
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); p=sb/'public.json'; p.write_bytes(Path(pubpath).read_bytes())
        (sb/'adaptive5_core.py').write_bytes((HERE/'adaptive5_core.py').read_bytes())
        pr=subprocess.Popen([sys.executable,str(HERE/'adaptive5_observer.py'),'--public',str(p),'--policy',policy],cwd=str(sb),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        trans=[]; intrans=[]; preds=None
        while True:
            line=pr.stdout.readline()
            if not line: break
            msg=json.loads(line)
            if msg.get('type')=='query':
                cid=msg['case_id']; w=msg['word']; tr=hid['cases'][cid]['full_traces_up_to_6'][w]
                if spec.get('noisy'): tr=ac.noise_trace(spec['noise_seed'],cid,w,tr)
                trans.append({'case_id':cid,'word':w,'observed_trace':tr})
                pr.stdin.write(json.dumps({'trace':tr})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='intervention':
                cid=msg['case_id']; resp=ac.generalized_probe(hid['cases'][cid]['delta'],hid['cases'][cid]['output'])
                intrans.append({'case_id':cid,'query_type':msg['query_type'],'response':resp})
                pr.stdin.write(json.dumps({'response':resp})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='predictions': preds=msg['predictions']; break
        pr.stdin.close(); rc=pr.wait(timeout=180)
        if rc!=0 or preds is None: raise RuntimeError('observer failed')
        return preds,trans,intrans
def main():
    DATA.mkdir(parents=True,exist_ok=True)
    cases=build_cases()
    for name in ['main_public','main_hidden','adv_public','adv_hidden','combined_public','combined_hidden']:
        (DATA/f'adaptive5_{name}.json').write_text(json.dumps(cases[name],indent=2,sort_keys=True)+'\n')
    pub=cases['combined_public']; hid=cases['combined_hidden']
    extra={'description':'explicit partial-control action-gated pair (n=3 vs n=4); action 0 cycle identical, action 1 reaches state 3 only in b',
           'partial_pair_a':{'delta':[[1,0],[2,1],[0,2]],'output':[0,1,0]},
           'partial_pair_b':{'delta':[[1,3],[2,1],[0,2],[3,3]],'output':[0,1,0,1]},
           'multi_gate':{'description':'two unavailable edges in series prevent target4; one repair insufficient; two repairs reach via word 10',
             'delta':[[1,3],[2,1],[0,2],[4,3],[4,4]],'output':[0,1,0,1,1],'unavailable_edges':[[0,1],[3,0]],'target_state':4}}
    (DATA/'adaptive5_extra_machines.json').write_text(json.dumps(extra,indent=2,sort_keys=True)+'\n')
    audits={'adaptive5_observer.py':audit_observer(HERE/'adaptive5_observer.py')}
    evals={}; files={}; raw_names=[]
    for policy in ac.POLICIES:
        preds,trans,intrans=run_policy(DATA/'adaptive5_combined_public.json',pub,hid,policy)
        ev=ac.evaluate(pub,hid,preds,trans,intrans,policy)
        paths={}
        objs={'predictions':{'predictions':preds},'transcript':{'transcript':trans},'intervention_transcript':{'transcript':intrans},
              'eval':ev,'budgets':{'budgets':{cid:sum(1 for t in trans if t['case_id']==cid) for cid in hid['cases']},
                'intervention_budgets':{cid:sum(1 for t in intrans if t['case_id']==cid) for cid in hid['cases']},
                'config':ac.POLICIES[policy]},
              'abstention_sets':{'abstention_cases':[cid for rec in pub['cases'] for cid in [rec['case_id']] if ev['cases'][cid]['status']=='abstention'],
                'abstention_cells':[{'case_id':rec['case_id'],'query':q} for rec in pub['cases'] for q in ev['cases'][rec['case_id']]['abstention_cells']]}}
        for kind,obj in objs.items():
            fn=f'adaptive5_{policy}_{kind}.json'; (DATA/fn).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
            paths[kind]=fn; raw_names.append(fn)
        files[policy]=paths; evals[policy]=ev
    certs=ac.general_certificates(hid,extra)
    trade=ac.noise_tradeoff(pub,hid)
    class_counts={}
    for cid,c in hid['cases'].items(): class_counts[c['structural_class']]=class_counts.get(c['structural_class'],0)+1
    ctrl_counts={}
    for rec in pub['cases']: ctrl_counts[rec['control_constraint']]=ctrl_counts.get(rec['control_constraint'],0)+1
    summary={'policies':{p:evals[p]['summary'] for p in evals},'case_count':len(pub['cases']),'main_cases':len(cases['main_public']['cases']),
      'adversarial_cases':len(cases['adv_public']['cases']),'case_structural_class_counts':class_counts,
      'control_constraint_counts':ctrl_counts,'n7_n8_case_ids':sorted([cid for cid,c in hid['cases'].items() if c['n_states'] in (7,8)]),
      'randomized_policies':[p for p,s in ac.POLICIES.items() if s.get('randomized')],
      'interventional_policies':[p for p,s in ac.POLICIES.items() if s.get('interventional')],
      'noisy_policies':[p for p,s in ac.POLICIES.items() if s.get('noisy')],
      'zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in evals),
      'clean_policies_zero_in_class_wrong':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in evals if not ac.POLICIES[p].get('noisy')),
      'nonidentifiability_pairs':certs['nonidentifiability_pairs'],'intervention_certificates':certs['intervention_certificates'],
      'partial_control_certificate':certs['partial_control_certificate'],
      'multi_edge_certificate':certs['multi_edge_certificate'],
      'noise_tradeoff':trade}
    raw_corpus=['adaptive5_main_public.json','adaptive5_main_hidden.json','adaptive5_adv_public.json','adaptive5_adv_hidden.json','adaptive5_combined_public.json','adaptive5_combined_hidden.json','adaptive5_extra_machines.json']
    rawhashes={f:sha(DATA/f) for f in raw_corpus+raw_names}
    man={'protocol':'observer subprocess in temp sandbox with public allowed traces only; evaluator holds raw hidden delta/output and mediates allowed-language budgeted queries (length 3/4/5), deterministic binary-symmetric observation noise (eps=1/4, error tolerance 1) for noisy policy, and generalized interventional probe (unreachable/reset/multi-edge-redirect/observation-perturbation fields); raw traces, budgets, predictions, abstention sets stored',
         'observer_static_audits':audits,'files':files,'evaluations_sha256':{p:sha(DATA/files[p]['eval']) for p in files},
         'raw_file_sha256':rawhashes,'main_cases':18,'adversarial_cases':18,'combined_cases':36}
    (DATA/'adaptive5_summary.json').write_text(json.dumps({'summary':summary,'manifest':man,'nonidentifiability_pairs':certs['nonidentifiability_pairs'],
      'intervention_certificates':certs['intervention_certificates'],'partial_control_certificate':certs['partial_control_certificate'],
      'multi_edge_certificate':certs['multi_edge_certificate'],'noise_tradeoff':trade},indent=2,sort_keys=True)+'\n')
    print(json.dumps({'policy_summaries':{p:evals[p]['summary'] for p in evals},'classes':class_counts,'ctrl':ctrl_counts,'tradeoff':trade,'pairs':certs},indent=2))
if __name__=='__main__': main()
