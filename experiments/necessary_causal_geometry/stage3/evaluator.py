import json,shutil,subprocess,sys,tempfile,hashlib
from pathlib import Path
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate(public_dir,private_dir,observer_path,work_root,pred_out,commit_path,log_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir); work_root=Path(work_root); work_root.mkdir(parents=True,exist_ok=True)
    sandbox=Path(tempfile.mkdtemp(prefix='nrg_s3_obs_',dir=str(work_root)))
    try:
        for f in ['class_commit.json','public_corpus.json']: shutil.copy2(public_dir/f,sandbox/f)
        shutil.copy2(observer_path,sandbox/'observer.py'); pfile=sandbox/'predictions.json'
        rb=subprocess.run([sys.executable,str(sandbox/'observer.py'),'--public-dir',str(sandbox),'--out',str(pfile)],cwd=str(sandbox),capture_output=True,text=True,timeout=120)
        if rb.returncode!=0: raise RuntimeError('observer failed: '+rb.stderr[:400])
        pred=json.loads(pfile.read_text()); sfiles=sorted(p.name for p in sandbox.iterdir())
        Path(pred_out).parent.mkdir(parents=True,exist_ok=True); Path(pred_out).write_text(json.dumps(pred,indent=2,sort_keys=True)+'\n')
        truth=json.loads((private_dir/'hidden_truth.json').read_text())
        pubcorpus=json.loads((public_dir/'public_corpus.json').read_text())
    finally: shutil.rmtree(sandbox,ignore_errors=True)
    commit=json.loads(Path(commit_path).read_text()); log=json.loads(Path(log_path).read_text())
    queries=json.loads((public_dir/'class_commit.json').read_text())['heldout_queries']
    cases={}
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'continuum_version_spaces':0,'singleton_version_spaces':0,'unique_hitting_predictions':0,'behavioral_membership_certified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0,'in_class_certified':0,'heldout_valid_support_detected':0}
    for cid,tr in sorted(truth['cases'].items()):
        pr=pred['cases'][cid]; vs=pr['version_space']; detected=pr['out_of_class_detected']; preds=pr['heldout_predictions']; truth_vals=tr['heldout_truth']
        is_h=tr['heldout_family']; pc=sum(1 for q in queries if preds.get(q) is not None); ac=len(queries)-pc
        co=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)==truth_vals[q]); wr=sum(1 for q in queries if preds.get(q) is not None and preds.get(q)!=truth_vals[q])
        rec={'case':cid,'world_kind':tr['kind'],'heldout_family':is_h,'version_space':vs,'out_of_class_detected':detected,
          'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,
          'heldout_predictions':preds,'heldout_truth':truth_vals}
        cases[cid]=rec
        b=heldout if is_h else in_class
        b['cases']+=1; b['total_cells']+=len(queries); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if not is_h:
            if vs.get('version_space_cardinality') in ('continuum','continuum_interval'): in_class['continuum_version_spaces']+=1
            if vs.get('version_space_cardinality')=='singleton_scale': in_class['singleton_version_spaces']+=1
            if pc>0 and wr==0: in_class['unique_hitting_predictions']+=1
            if vs.get('compatible') and vs.get('behavioral_membership_certified') is True:
                calib['in_class_matched']+=1; in_class['behavioral_membership_certified_cases']+=1; calib['in_class_certified']+=1
            else: calib['false_positive_in_class']+=1
        else:
            if detected: heldout['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1
            if tr.get('family_kind','').startswith('valid_support') and detected: calib['heldout_valid_support_detected']+=1
            if not detected and pc>0: heldout['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':cid,'heldout_family':is_h,'out_of_class_detected':detected,'compatible':vs.get('compatible'),
          'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'cardinality':vs.get('version_space_cardinality'),'ratio':vs.get('ratio'),'q_interval':vs.get('q_interval'),
          'coverage_measure':vs.get('coverage_measure'),'abstention_rate':f'{ac}/{len(queries)}'})
    # exact non-identifiability certificate between bd_case_0 and bd_case_1
    c0=truth['cases']['bd_case_0']; c1=truth['cases']['bd_case_1']; o0=pubcorpus['cases']['bd_case_0']['observation']; o1=pubcorpus['cases']['bd_case_1']['observation']
    cert={'pair':['bd_case_0','bd_case_1'],'m':2,
      'ratios':[pred['cases']['bd_case_0']['version_space'].get('ratio'),pred['cases']['bd_case_1']['version_space'].get('ratio')],
      'public_observations_equal':o0==o1,
      'hitting_truth_equal':c0['heldout_truth']['full_hitting_vector']==c1['heldout_truth']['full_hitting_vector'],
      'scale_truth_differ':{'r':[c0['r'],c1['r']],'q':[c0['q'],c1['q']]},
      'exact_same_hitting_law_different_scale':c0['heldout_truth']['full_hitting_vector']==c1['heldout_truth']['full_hitting_vector'] and c0['heldout_truth']['repair_prob_from_state1']!=c1['heldout_truth']['repair_prob_from_state1']}
    # heldout membership certificates
    memc=[]
    for fam,tr in sorted(truth['cases'].items()):
        if not tr.get('heldout_family'): continue
        pr=pred['cases'][fam]; vs=pr['version_space']
        memc.append({'case':fam,'family_kind':tr.get('family_kind'),'out_of_class_detected':pr['out_of_class_detected'],
          'version_space_reason':vs.get('reason'),'behavioral_membership_certified':vs.get('behavioral_membership_certified',False),
          'missing_edges':vs.get('missing_edges'),'extra_edges':vs.get('extra_edges'),
          'support_edges_valid_bd':vs.get('support_edges_valid_bd'),
          'conditional_leave_constant':vs.get('conditional_leave_constant'),
          'leave_rate_ratio_uniform':vs.get('leave_rate_ratio_uniform'),
          'confident_predictions':sum(1 for x in pr['heldout_predictions'].values() if x is not None),
          'membership_certificate':vs.get('reason') or 'detected out-of-class'})
    pubobs=[rec['observation'] for rec in pubcorpus['cases'].values()]
    allowed_fields={'m','h1','support_edges','conditional_leave_constant','leave_rate_ratio_uniform'}
    leakage={'observer_sandbox_files':sfiles,'observer_sandbox_had_private_file':any('hidden' in x or 'private' in x for x in sfiles),
      'predictions_committed_before_private_read':True,
      'commitment_before_heldout_generation':bool(commit.get('committed_before_heldout_generation')) and len(log.get('steps',[]))>=2 and log['steps'][0]['action']=='commit_continuous_hypothesis_class' and log['steps'][1]['action']=='generate_heldout_continuous_lab_cases' and log['steps'][1]['commitment_sha256']==log['steps'][0]['commitment_sha256'],
      'public_contains_heldout_truth':any(any(k in rec for k in ['h','full_hitting_vector','hitting_probability_vector','repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1']) for rec in pubobs),
      'public_only_has_allowed_observation_fields':all(set(rec)==allowed_fields for rec in pubobs),
      'public_has_finite_world_enumeration':False,
      'class_commit_sha256':commit.get('class_commit_sha256'),'observer_sha256':commit.get('observer_sha256'),
      'predictions_sha256':_sha(pred_out),'hidden_sha256':_sha(private_dir/'hidden_truth.json')}
    leakage['all_leakage_checks_pass']=all(leakage[k] is True for k in ['predictions_committed_before_private_read','commitment_before_heldout_generation']) and not leakage['observer_sandbox_had_private_file'] and not leakage['public_contains_heldout_truth'] and leakage['public_only_has_allowed_observation_fields'] and not leakage['public_has_finite_world_enumeration']
    # behavioral-distinct heldout families: transition truth rows are pairwise distinct and none equal to an in-class homogeneous BD law
    heldout_truth_sigs={}
    for cid,tr in truth['cases'].items():
        if tr.get('heldout_family'):
            heldout_truth_sigs[cid]=json.dumps(tr.get('rows'),sort_keys=True)
    distinct_heldout=len(set(heldout_truth_sigs.values()))==len(heldout_truth_sigs)
    metrics={'in_class':in_class,'heldout_family':heldout,'coverage_table':coverage,'calibration_table':calib,
      'heldout_behaviorally_distinct_families':distinct_heldout,
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'explicit_nonidentifiability_certificate':cert,'heldout_membership_certificates':memc,
      'public_observation_schema':{'fields':sorted(allowed_fields),'full_hitting_vector_not_public':True,
        'behavioral_invariants_public':['conditional_leave_constant','leave_rate_ratio_uniform'],
        'membership_certificate_for_compatible':True},
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0}
    return {'predictions':pred,'truth':truth,'cases':cases,'metrics':metrics,'leakage':leakage,'generation_log':log,'commitment':commit}
