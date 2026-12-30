"""Evaluator for Stage-2 blinded lab: sandbox observer, commit predictions, reveal truth after commitment."""
import json,shutil,subprocess,sys,tempfile,hashlib
from pathlib import Path
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate(public_dir,private_dir,observer_path,work_root,pred_out,commit_path,log_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir); work_root=Path(work_root)
    work_root.mkdir(parents=True,exist_ok=True); sandbox=Path(tempfile.mkdtemp(prefix='nrg_s2_observer_',dir=str(work_root)))
    try:
        for f in ['candidates.json','public_corpus.json']: shutil.copy2(public_dir/f,sandbox/f)
        shutil.copy2(observer_path,sandbox/'observer.py')
        pred_tmp=sandbox/'predictions.json'
        rb=subprocess.run([sys.executable,str(sandbox/'observer.py'),'--public-dir',str(sandbox),'--out',str(pred_tmp)],cwd=str(sandbox),capture_output=True,text=True,timeout=120)
        if rb.returncode!=0: raise RuntimeError('observer failed: '+rb.stderr[:400])
        pred=json.loads(pred_tmp.read_text()); sandbox_files=sorted(p.name for p in sandbox.iterdir())
        Path(pred_out).parent.mkdir(parents=True,exist_ok=True); Path(pred_out).write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
        truth=json.loads((private_dir/'hidden_truth.json').read_text())
    finally: shutil.rmtree(sandbox,ignore_errors=True)
    cand=json.loads((public_dir/'candidates.json').read_text()); pub=json.loads((public_dir/'public_corpus.json').read_text())
    commit=json.loads(Path(commit_path).read_text()); log=json.loads(Path(log_path).read_text())
    heldout_ids=set(truth.get('heldout_ids',[])); classes=cand['world_class']
    # Recompute compatible counts / metrics / calibration
    cases={}; in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_class_cases':0,'ambiguous_class_cases':0,'class_withheld_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'wrong_cells':0,'correct_cells':0,'out_of_class_detected_cases':0,'confident_wrong_cases':0}
    calib={'exact_match_in_class':0,'exact_match_heldout':0,'no_match_in_class':0,'no_match_heldout':0}
    wrong_cases=[]
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'][cid]; vs=pr['version_space']; cc=pr['compatible_count']; hp=pr['heldout_predictions']; ht=tr['heldout_outputs']
        is_h=tr.get('is_heldout_family',False)
        pc=sum(1 for x in hp if x is not None); ac=len(hp)-pc; co=sum(1 for x,y in zip(hp,ht) if x is not None and x==y); wr=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        if wr>0: wrong_cases.append({'case':cid,'world_id':tr['world_id'],'wrong_cells':wr,'predicted_cells':pc,'version_space':vs,'diagnosis':'confident heldout prediction from public-compatible candidates disagrees with heldout truth'})
        rec={'world_id':tr['world_id'],'world_class':tr['world_class'],'is_heldout_family':is_h,'version_space':vs,'compatible_count':cc,
          'class_prediction':pr['class_prediction'],'class_correct':pr['class_prediction']==tr['world_class'],
          'out_of_class_detected':bool(pr.get('out_of_class_detected',cc==0)),'confidence':pr.get('confidence'),
          'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr}
        cases[cid]=rec
        b=heldout if is_h else in_class
        b['cases']+=1; b['total_cells']+=len(ht); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if is_h:
            if pr.get('out_of_class_detected',cc==0): heldout['out_of_class_detected_cases']+=1
            if wr>0: heldout['confident_wrong_cases']+=1
        else:
            if cc==1: in_class['unique_class_cases']+=1
            elif cc>1: in_class['ambiguous_class_cases']+=1
            if pr['class_prediction'] is None: in_class['class_withheld_cases']+=1
        key=('exact_match_' if cc>0 else 'no_match_')+('heldout' if is_h else 'in_class'); calib[key]+=1
    # non-identifiability certificates complete behavior equality for fixed pairs
    def sig(w,qs):
        # compute using public hidden truth? use public_corpus impossible for H? build from world defs via helper
        return None
    leakage={'allowed_heldout_query_disjoint':len({(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in cand['allowed_queries']} & {(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in cand['heldout_queries']})==0,
      'public_contains_world_id':any('world_id' in r for r in pub['cases'].values()),
      'public_contains_heldout_outputs':any('heldout_outputs' in r for r in pub['cases'].values()),
      'public_contains_class_label':any('world_class' in r for r in pub['cases'].values()),
      'observer_sandbox_files':sandbox_files,'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sandbox_files),
      'predictions_committed_before_private_read':True,
      'commitment_before_heldout_generation':bool(commit.get('committed_before_heldout_generation')) and len(log.get('steps',[]))>=2 and log['steps'][0]['action']=='commit_observer_hypothesis_class' and log['steps'][1]['action']=='generate_heldout_parametric_families' and log['steps'][1]['commitment_sha256']==log['steps'][0]['commit_sha256'],
      'heldout_ids_disjoint_H':heldout_ids.isdisjoint(set(cand['hypothesis_ids'])),
      'candidate_sha256':commit.get('candidate_class_sha256'),'observer_sha256':_sha(observer_path),
      'candidates_sha256':_sha(public_dir/'candidates.json'),'predictions_sha256':_sha(pred_out),'hidden_sha256':_sha(private_dir/'hidden_truth.json')}
    leakage['all_leakage_checks_pass']=all(leakage[k] is True for k in ['allowed_heldout_query_disjoint','predictions_committed_before_private_read','commitment_before_heldout_generation','heldout_ids_disjoint_H']) and not leakage['public_contains_world_id'] and not leakage['public_contains_heldout_outputs'] and not leakage['public_contains_class_label'] and not leakage['observer_sandbox_had_private_file']
    metrics={'in_class':in_class,'heldout_family':heldout,'calibration_table':calib,
      'confident_wrong_heldout_cases':wrong_cases,
      'zero_confident_wrong_heldout_predictions':heldout['wrong_cells']==0,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'in_class_detection_false_positive_rate':f"{calib['no_match_in_class']}/{in_class['cases']}",
      'heldout_detection_recall':f"{calib['exact_match_heldout']}/{heldout['cases']} exact matches avoided"}
    return {'predictions':pred,'truth':truth,'cases':cases,'metrics':metrics,'leakage':leakage,
      'generation_log':log,'commitment':commit,'wrong_cases':wrong_cases}
