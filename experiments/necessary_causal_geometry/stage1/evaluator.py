"""Evaluator team: runs isolated observer on public files, commits predictions, then reveals private truth."""
import json,shutil,subprocess,sys,tempfile,hashlib
from pathlib import Path

def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run_blinded(public_dir,private_dir,observer_path,work_root,predictions_committed_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir); work_root=Path(work_root)
    work_root.mkdir(parents=True,exist_ok=True)
    sandbox=Path(tempfile.mkdtemp(prefix='nrg_observer_sandbox_',dir=str(work_root)))
    try:
        for f in ['candidates.json','public_corpus.json']:
            shutil.copy2(public_dir/f,sandbox/f)
        shutil.copy2(observer_path,sandbox/'observer.py')
        pred_path=sandbox/'predictions.json'
        r=subprocess.run([sys.executable,str(sandbox/'observer.py'),'--public-dir',str(sandbox),'--out',str(pred_path)],
                         cwd=str(sandbox),capture_output=True,text=True,timeout=120)
        if r.returncode!=0: raise RuntimeError('observer failed: '+r.stderr[:500])
        pred=json.loads(pred_path.read_text())
        sandbox_files=sorted(p.name for p in sandbox.iterdir())
        Path(predictions_committed_path).parent.mkdir(parents=True,exist_ok=True)
        Path(predictions_committed_path).write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
        # Only after predictions are committed do we read private truth.
        truth=json.loads((private_dir/'hidden_truth.json').read_text())
    finally:
        shutil.rmtree(sandbox,ignore_errors=True)
    in_class_ids=set(truth['cases'].keys())-set([cid for cid,tr in truth['cases'].items() if tr['world_id'] in truth.get('unseen_ids',[])])
    # determine unseen from hidden truth world_id prefixes or a field passed by caller; use geometry families? generator sets hidden truth unseen via field
    cases={}
    overall={'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_recovery_cases':0,'compatible_set_ambiguity_cases':0,'observer_abstention_cases':0,'class_prediction_withheld_cases':0}
    inclass={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_recovery_cases':0,'compatible_set_ambiguity_cases':0,'observer_abstention_cases':0,'class_prediction_withheld_cases':0}
    unseen={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'wrong_predictions_cases':0,'all_abstained_cases':0}
    geom={'unique_geometry_recovery_cases':0,'geometry_compatible_ambiguity_cases':0,'geometry_abstention_cases':0}
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'].get(cid)
        if pr is None: raise RuntimeError('missing case prediction '+cid)
        vs=pr['version_space']; cc=pr['compatible_count']; hp=pr['heldout_predictions']; ht=tr['heldout_outputs']
        is_unseen=bool(tr.get('is_unseen', tr['world_id'].startswith('u')))
        if not is_unseen and tr['world_id'] not in vs: raise RuntimeError('in-class truth outside version space')
        pc=sum(1 for x in hp if x is not None); ac=len(hp)-pc
        co=sum(1 for x,y in zip(hp,ht) if x is not None and x==y); wr=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        geom_pred=pr.get('geometry_prediction'); geom_truth=tr.get('geometry_signature')
        geom_rec=geom_pred is not None and geom_pred==geom_truth
        if is_unseen: outcome='unseen_family_abstention' if cc==0 else 'unseen_family_matched_candidate'
        elif cc==1: outcome='unique_recovery'
        elif cc>1: outcome='compatible_set_ambiguity'
        else: outcome='observer_abstention'
        if geom_pred is None: geom_outcome='geometry_abstention'
        elif geom_rec: geom_outcome='unique_geometry_recovery'
        else: geom_outcome='geometry_compatible_ambiguity'
        if geom_outcome=='unique_geometry_recovery': geom['unique_geometry_recovery_cases']+=1
        elif geom_outcome=='geometry_compatible_ambiguity': geom['geometry_compatible_ambiguity_cases']+=1
        else: geom['geometry_abstention_cases']+=1
        rec={'world_id':tr['world_id'],'world_class':tr['world_class'],'is_unseen':is_unseen,
          'version_space':vs,'compatible_count':cc,'class_prediction':pr['class_prediction'],
          'class_correct':pr['class_prediction']==tr['world_class'],'class_withheld':pr['class_prediction'] is None,
          'geometry_prediction':geom_pred,'geometry_recovered':geom_rec,'geometry_outcome':geom_outcome,
          'outcome':outcome,'heldout_cells':len(ht),'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,
          'examples_abstained_queries':[],
          'heldout_truth_sha256':hashlib.sha256(json.dumps(ht,separators=(',',':')).encode()).hexdigest()}
        cases[cid]=rec
        for bucket in [overall,inclass if not is_unseen else unseen]:
            if 'cases' in bucket: bucket['cases']+=1
            bucket['total_cells']+=len(ht); bucket['predicted_cells']+=pc; bucket['abstained_cells']+=ac; bucket['correct_cells']+=co; bucket['wrong_cells']+=wr
            if not is_unseen:
                if cc==1: bucket['unique_recovery_cases']+=1
                elif cc>1: bucket['compatible_set_ambiguity_cases']+=1
                else: bucket['observer_abstention_cases']+=1
                if pr['class_prediction'] is None: bucket['class_prediction_withheld_cases']+=1
        if is_unseen:
            if wr>0: unseen['wrong_predictions_cases']+=1
            if pc==0: unseen['all_abstained_cases']+=1
            unseen['predicted_outside_candidate_cells']=unseen.get('predicted_outside_candidate_cells',0)+pc
            unseen['wrong_outside_candidate_cells']=unseen.get('wrong_outside_candidate_cells',0)+wr
            unseen['correct_outside_candidate_cells']=unseen.get('correct_outside_candidate_cells',0)+co
    if 'unseen_ids' not in truth:
        # derive unseen ids from cases
        truth['unseen_ids']=sorted({c['world_id'] for c in cases.values() if c['is_unseen']})
    # leakage checks
    cand=json.loads((public_dir/'candidates.json').read_text()); pub=json.loads((public_dir/'public_corpus.json').read_text())
    allowed_q=[tuple([q[0],q[1],q[2],tuple(q[3]),q[4]]) for q in cand['allowed_queries']]
    held_q=[tuple([q[0],q[1],q[2],tuple(q[3]),q[4]]) for q in cand['heldout_queries']]
    leakage={'allowed_heldout_query_disjoint':len(set(allowed_q)&set(held_q))==0,
      'public_case_count':len(pub['cases']),'private_case_count':len(truth['cases']),
      'public_contains_world_id':any('world_id' in rec for rec in pub['cases'].values()),
      'public_contains_heldout_outputs':any('heldout_outputs' in rec for rec in pub['cases'].values()),
      'public_contains_class_label':any('world_class' in rec for rec in pub['cases'].values()),
      'public_contains_geometry_signature':any('geometry_signature' in rec for rec in pub['cases'].values()),
      'observer_sandbox_files':sandbox_files,'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sandbox_files),
      'predictions_committed_before_private_read':True,
      'public_file_sha256':{f:_sha(public_dir/f) for f in ['candidates.json','public_corpus.json']},
      'private_file_sha256':_sha(private_dir/'hidden_truth.json'),'predictions_sha256':_sha(predictions_committed_path)}
    leakage['all_leakage_checks_pass']=(leakage['allowed_heldout_query_disjoint'] is True and not leakage['public_contains_world_id'] and not leakage['public_contains_heldout_outputs'] and not leakage['public_contains_class_label'] and not leakage['public_contains_geometry_signature'] and not leakage['observer_sandbox_had_private_file'] and leakage['predictions_committed_before_private_read'] is True)
    metrics={**overall,'cell_abstention_rate':f"{overall['abstained_cells']}/{overall['total_cells']}", 'in_class':inclass,'unseen_family_test':unseen}
    metrics.update(geom)
    return {'predictions':pred,'truth':truth,'cases':cases,'compatible_counts':{cid:cases[cid]['compatible_count'] for cid in cases},
      'metrics':metrics,'leakage':leakage}
