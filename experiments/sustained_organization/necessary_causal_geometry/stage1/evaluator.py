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
    cases={}
    total_cells=0; pred_cells=0; abstain_cells=0; correct_cells=0; wrong_cells=0; ambiguous_cells=0
    unique_class=0; class_ambiguous=0; class_abstain=0; compatible_counts={}
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'].get(cid)
        if pr is None: raise RuntimeError('missing case prediction '+cid)
        vs=pr['version_space']; cc=pr['compatible_count']; compatible_counts[cid]=cc
        if tr['world_id'] not in vs: raise RuntimeError('hidden truth outside version space')
        hp=pr['heldout_predictions']; ht=tr['heldout_outputs']
        if len(hp)!=len(ht): raise RuntimeError('heldout length mismatch')
        pred_cells_case=sum(1 for x in hp if x is not None)
        abst_case=len(hp)-pred_cells_case
        corr_case=sum(1 for x,y in zip(hp,ht) if x is not None and x==y)
        wrong_case=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        total_cells+=len(ht); pred_cells+=pred_cells_case; abstain_cells+=abst_case; correct_cells+=corr_case; wrong_cells+=wrong_case
        # classify reconstruction outcome
        if cc==1: outcome='unique_recovery'; unique_class+=1
        elif cc>1: outcome='compatible_set_ambiguity'; class_ambiguous+=1
        else: outcome='observer_abstention'; class_abstain+=1
        cases[cid]={'world_id':tr['world_id'],'world_class':tr['world_class'],
          'version_space':vs,'compatible_count':cc,'class_prediction':pr['class_prediction'],
          'class_correct':pr['class_prediction']==tr['world_class'],
          'class_withheld':pr['class_prediction'] is None,
          'outcome':outcome,
          'heldout_cells':len(ht),'predicted_cells':pred_cells_case,'abstained_cells':abst_case,
          'correct_cells':corr_case,'wrong_cells':wrong_case,
          'examples_abstained_queries':[]}
        cases[cid]['heldout_truth_sha256']=hashlib.sha256(json.dumps(ht,separators=(',',':')).encode()).hexdigest()
    # leakage checks on public artifacts
    cand=json.loads((public_dir/'candidates.json').read_text())
    pub=json.loads((public_dir/'public_corpus.json').read_text())
    allowed_q=[tuple([q[0],q[1],q[2],tuple(q[3]),q[4]]) for q in cand['allowed_queries']]
    held_q=[tuple([q[0],q[1],q[2],tuple(q[3]),q[4]]) for q in cand['heldout_queries']]
    leakage={'allowed_heldout_query_disjoint':len(set(allowed_q)&set(held_q))==0,
      'public_case_count':len(pub['cases']),'private_case_count':len(truth['cases']),
      'public_contains_world_id':any('world_id' in rec for rec in pub['cases'].values()),
      'public_contains_heldout_outputs':any('heldout_outputs' in rec for rec in pub['cases'].values()),
      'public_contains_class_label':any('world_class' in rec for rec in pub['cases'].values()),
      'observer_sandbox_files':sandbox_files,
      'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sandbox_files),
      'predictions_committed_before_private_read':True,
      'public_file_sha256':{f:_sha(public_dir/f) for f in ['candidates.json','public_corpus.json']},
      'private_file_sha256':_sha(private_dir/'hidden_truth.json'),
      'predictions_sha256':_sha(predictions_committed_path)}
    leakage['all_leakage_checks_pass']=(leakage['allowed_heldout_query_disjoint'] is True and leakage['public_contains_world_id'] is False and leakage['public_contains_heldout_outputs'] is False and leakage['public_contains_class_label'] is False and leakage['observer_sandbox_had_private_file'] is False and leakage['predictions_committed_before_private_read'] is True)
    return {'predictions':pred,'truth':truth,'cases':cases,'compatible_counts':compatible_counts,
      'metrics':{'cases':len(cases),'total_cells':total_cells,'predicted_cells':pred_cells,'abstained_cells':abstain_cells,
        'correct_cells':correct_cells,'wrong_cells':wrong_cells,
        'cell_abstention_rate':f'{abstain_cells}/{total_cells}',
        'unique_recovery_cases':unique_class,'compatible_set_ambiguity_cases':class_ambiguous,'observer_abstention_cases':class_abstain,
        'class_prediction_withheld_cases':sum(1 for c in cases.values() if c['class_withheld'])},
      'leakage':leakage}
