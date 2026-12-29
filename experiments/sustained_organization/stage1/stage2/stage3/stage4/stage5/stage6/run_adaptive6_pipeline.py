#!/usr/bin/env python3
"""Stage-6 adaptive pipeline: Stage-4 machines + state-dependent partial control + n=9..12 hidden classes."""
from __future__ import annotations
import ast,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'
sys.path.insert(0,str(HERE.parents[7]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import adaptive6_core as ac
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_observer(path):
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','private'))
    local_allowed={'adaptive6_core','adaptive6_observer'}
    no_local=all((not (i.startswith('experiments') or i in ('generator','evaluator','algebraic_general','run_adaptive6_pipeline')))
                 for i in imports)
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,'no_local_imports':no_local,
            'no_secret_access':not bad,'allowed_sandbox_imports':sorted(local_allowed)}
def build_new_machines():
    n9={'delta':[[ (i+1)%9, i] for i in range(9)],'output':[i%2 for i in range(9)]}
    n10={'delta':[[1,5]]+[[1+((i-1+1)%4), i] for i in range(1,5)]+[[5+((i-5+1)%5), i] for i in range(5,10)],
         'output':[i%2 for i in range(10)]}
    n11={'delta':[[ (i+1)%10, i] for i in range(10)]+[[0,0]],'output':[i%2 for i in range(11)]}
    n12={'delta':[[1,6]]+[[1+((i-1+1)%5), i] for i in range(1,6)]+[[6+((i-6+1)%5), i] for i in range(6,11)]+[[0,0]],
         'output':[i%2 for i in range(12)]}
    return [
      ('s6_n9_unique_cycle',9,n9,None,'all'),
      ('s6_n10_multiple_reachable',10,n10,None,'all'),
      ('s6_n11_unique_unreachable',11,n11,None,'parity'),
      ('s6_n12_multiple_unreachable',12,n12,None,'parity'),
    ]
def build_cases():
    s4data=HERE.parent.parent/'data'
    pub4=json.loads((s4data/'adaptive4_combined_public.json').read_text())
    hid4=json.loads((s4data/'adaptive4_combined_hidden.json').read_text())
    main_pub=json.loads((s4data/'adaptive4_main_public.json').read_text())
    main_ids={c['case_id'] for c in main_pub['cases']}
    pub=[]; hid={}
    for idx,rec in enumerate(pub4['cases']):
        cid=rec['case_id']; c=hid4['cases'][cid]; delta=c['delta']; out=c['output']
        pattern='parity' if idx%2==1 else 'all'
        full=ac.full_trace_table(delta,out,pattern,6)
        qs=list(ac.TARGET_WORDS)
        init={w:full[w] for w in ac.all_words([0,1,2])}
        pub.append({'case_id':cid,'max_initial_depth':2,'control_pattern':pattern,'queries':qs,'initial_traces':init})
        reach=ac.reachable_states_blocked(delta,pattern)
        hid[cid]={'n_states':len(delta),'delta':delta,'output':out,'control_pattern':pattern,
          'query_outputs':{q:full[q] for q in qs},'full_traces_up_to_6':full,
          'terminal_scc_count':ac.terminal_scc_count(delta),'reachable_states':reach,
          'unreachable_states':sorted(set(range(len(delta)))-set(reach)),
          'structural_class':ac.structural_class(delta,pattern),
          'has_unreachable_state':len(reach)<len(delta),
          'blocked_action_state_count':sum(1 for s in range(len(delta)) if len(ac.allowed_actions(pattern,s))<2)}
    for cid,n,mach,_,pattern in build_new_machines():
        delta=mach['delta']; out=mach['output']
        full=ac.full_trace_table(delta,out,pattern,6); qs=list(ac.TARGET_WORDS)
        init={w:full[w] for w in ac.all_words([0,1,2])}
        pub.append({'case_id':cid,'max_initial_depth':2,'control_pattern':pattern,'queries':qs,'initial_traces':init})
        reach=ac.reachable_states_blocked(delta,pattern)
        hid[cid]={'n_states':len(delta),'delta':delta,'output':out,'control_pattern':pattern,
          'query_outputs':{q:full[q] for q in qs},'full_traces_up_to_6':full,
          'terminal_scc_count':ac.terminal_scc_count(delta),'reachable_states':reach,
          'unreachable_states':sorted(set(range(len(delta)))-set(reach)),
          'structural_class':ac.structural_class(delta,pattern),
          'has_unreachable_state':len(reach)<len(delta),
          'blocked_action_state_count':sum(1 for s in range(len(delta)) if len(ac.allowed_actions(pattern,s))<2)}
    adv_ids=[c['case_id'] for c in pub if c['case_id'] not in main_ids]
    return {'main_public':{'corpus_version':'sustained-org-adaptive-s6-main','cases':[c for c in pub if c['case_id'] in main_ids]},
            'main_hidden':{'corpus_version':'sustained-org-adaptive-s6-main','cases':{k:hid[k] for k in hid if k in main_ids}},
            'adv_public':{'corpus_version':'sustained-org-adaptive-s6-adv','cases':[c for c in pub if c['case_id'] in set(adv_ids)]},
            'adv_hidden':{'corpus_version':'sustained-org-adaptive-s6-adv','cases':{k:hid[k] for k in adv_ids}},
            'combined_public':{'corpus_version':'sustained-org-adaptive-s6-v1','cases':pub},
            'combined_hidden':{'corpus_version':'sustained-org-adaptive-s6-v1','cases':hid}}
def run_policy(pubpath,hid,policy):
    spec=ac.POLICIES[policy]
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); p=sb/'public.json'; p.write_bytes(Path(pubpath).read_bytes())
        (sb/'adaptive6_core.py').write_bytes((HERE/'adaptive6_core.py').read_bytes())
        pr=subprocess.Popen([sys.executable,str(HERE/'adaptive6_observer.py'),'--public',str(p),'--policy',policy],cwd=str(sb),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        trans=[]; intrans=[]; preds=None
        while True:
            line=pr.stdout.readline()
            if not line: break
            msg=json.loads(line)
            if msg.get('type')=='query':
                cid=msg['case_id']; w=msg['word']; c=hid['cases'][cid]; pattern=c['control_pattern']
                tr=ac.trace_blocked(c['delta'],c['output'],pattern,w)
                if spec.get('noisy'): tr=ac.noise_trace(spec['noise_seed'],cid,w,tr)
                trans.append({'case_id':cid,'word':w,'observed_trace':tr})
                pr.stdin.write(json.dumps({'trace':tr})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='intervention':
                cid=msg['case_id']; c=hid['cases'][cid]
                resp=ac.generalized_probe6(c['delta'],c['output'],c['control_pattern'])
                intrans.append({'case_id':cid,'query_type':msg['query_type'],'response':resp})
                pr.stdin.write(json.dumps({'response':resp})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='predictions': preds=msg['predictions']; break
        pr.stdin.close(); rc=pr.wait(timeout=300)
        if rc!=0 or preds is None: raise RuntimeError('observer failed')
        return preds,trans,intrans
def main():
    DATA.mkdir(parents=True,exist_ok=True)
    cases=build_cases()
    for name in ['main_public','main_hidden','adv_public','adv_hidden','combined_public','combined_hidden']:
        (DATA/f'adaptive6_{name}.json').write_text(json.dumps(cases[name],indent=2,sort_keys=True)+'\n')
    pub=cases['combined_public']; hid=cases['combined_hidden']
    extra={'description':'state-dependent partial-control pair n=3 vs n=4; parity pattern blocks action1 at even states and hides distinction, all-actions reveals word 1',
           'partial_pair_a':{'delta':[[1,0],[2,1],[0,2]],'output':[0,1,0]},
           'partial_pair_b':{'delta':[[1,3],[2,1],[0,2],[3,3]],'output':[0,1,0,1]},
           'multi_gate':{'description':'two unavailable edges in series prevent target4; one repair insufficient; two repairs reach via word 10',
             'delta':[[1,3],[2,1],[0,2],[4,3],[4,4]],'output':[0,1,0,1,1],'unavailable_edges':[[0,1],[3,0]],
             'target_state':4,'control_pattern':'all'}}
    (DATA/'adaptive6_extra_machines.json').write_text(json.dumps(extra,indent=2,sort_keys=True)+'\n')
    audits={'adaptive6_observer.py':audit_observer(HERE/'adaptive6_observer.py')}
    evals={}; files={}; raw_names=[]
    for policy in ac.POLICIES:
        preds,trans,intrans=run_policy(DATA/'adaptive6_combined_public.json',hid,policy)
        ev=ac.evaluate(pub,hid,preds,trans,intrans,policy)
        paths={}
        objs={'predictions':{'predictions':preds},'transcript':{'transcript':trans},'intervention_transcript':{'transcript':intrans},
              'eval':ev,'budgets':{'budgets':{cid:sum(1 for t in trans if t['case_id']==cid) for cid in hid['cases']},
                'intervention_budgets':{cid:sum(1 for t in intrans if t['case_id']==cid) for cid in hid['cases']},
                'config':ac.POLICIES[policy]},
              'abstention_sets':{'abstention_cases':[rec['case_id'] for rec in pub['cases'] if ev['cases'][rec['case_id']]['status']=='abstention'],
                'abstention_cells':[{'case_id':rec['case_id'],'query':q} for rec in pub['cases'] for q in ev['cases'][rec['case_id']]['abstention_cells']]}}
        for kind,obj in objs.items():
            fn=f'adaptive6_{policy}_{kind}.json'; (DATA/fn).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
            paths[kind]=fn; raw_names.append(fn)
        files[policy]=paths; evals[policy]=ev
    certs=ac.general_certificates6(extra)
    class_counts={}
    for cid,c in hid['cases'].items(): class_counts[c['structural_class']]=class_counts.get(c['structural_class'],0)+1
    pat_counts={}
    for rec in pub['cases']: pat_counts[rec['control_pattern']]=pat_counts.get(rec['control_pattern'],0)+1
    new_ids=[cid for cid,c in hid['cases'].items() if c['n_states'] in (9,10,11,12)]
    summary={'policies':{p:evals[p]['summary'] for p in evals},'case_count':len(pub['cases']),
      'main_cases':len(cases['main_public']['cases']),'adversarial_cases':len(cases['adv_public']['cases']),
      'case_structural_class_counts':class_counts,'control_pattern_counts':pat_counts,
      'n9_n12_case_ids':sorted(new_ids),'max_n_states':max(c['n_states'] for c in hid['cases'].values()),
      'randomized_policies':[p for p,s in ac.POLICIES.items() if s.get('randomized')],
      'interventional_policies':[p for p,s in ac.POLICIES.items() if s.get('interventional')],
      'noisy_policies':[p for p,s in ac.POLICIES.items() if s.get('noisy')],
      'zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in evals),
      'partial_control_certificate':certs['partial_control_hides_reveals'],
      'multi_edge_certificate':certs['multi_edge_certificate']}
    raw_corpus=['adaptive6_main_public.json','adaptive6_main_hidden.json','adaptive6_adv_public.json','adaptive6_adv_hidden.json','adaptive6_combined_public.json','adaptive6_combined_hidden.json','adaptive6_extra_machines.json']
    rawhashes={f:sha(DATA/f) for f in raw_corpus+raw_names}
    man={'protocol':'observer subprocess in isolated temp sandbox with public blocked-aware initial traces and control_pattern only; evaluator holds raw hidden delta/output; queries lengths 3/4/5 budgeted over all words; blocked action response is trace ending B; deterministic BSC output-bit noise eps=1/4 error_tolerance 3 for noisy policy; generalized interventional probe fields blocked reachability/unreachable/observation perturbation; n=9..12 new hidden machines',
         'observer_static_audits':audits,'files':files,'evaluations_sha256':{p:sha(DATA/files[p]['eval']) for p in files},
         'raw_file_sha256':rawhashes,'main_cases':18,'adversarial_cases':22,'combined_cases':40}
    (DATA/'adaptive6_summary.json').write_text(json.dumps({'summary':summary,'manifest':man,
      'partial_control_certificate':certs['partial_control_hides_reveals'],
      'multi_edge_certificate':certs['multi_edge_certificate']},indent=2,sort_keys=True)+'\n')
    print(json.dumps({'policy_summaries':{p:evals[p]['summary'] for p in evals},'classes':class_counts,
      'patterns':pat_counts,'certs':certs},indent=2))
if __name__=='__main__': main()
