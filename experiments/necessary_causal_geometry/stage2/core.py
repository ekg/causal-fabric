"""Stage-2 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import families,lab
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='771167a4'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(R):
    labres=R['open_frontiers']; wa=labres['world_analysis']; stoch=labres['stochastic_repair']; bl=labres['blinded_lab']; ev=bl['evaluation']; metrics=ev['metrics']; certs=bl['nonidentifiability_certificates']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'parametric_copy_distance_coincidence','category':'parametric_deviation','status':'theorem',
      'scope':'copy chain and directed copy cycle full-access families n=3,4,5; all sites interventions/readable, no slice, noiseless',
      'statement':'For copy chain/cycle full-access family n=3..5, operational distance equals essential dependency distance equals supplied graph distance for every ordered pair; chain distance v-u for u<=v, cycle distance (v-u mod n), matching supplied/dep/op exactly.',
      'coincidence_worlds':labres['coincidence_worlds'],'parametric_rows':{wid:{'n':wa[wid]['n'],'all_equal':wa[wid]['all_equal'],'op_dist':wa[wid]['operational_dist']} for wid in labres['coincidence_worlds'] if wid.endswith('_n3') or wid.endswith('_n4') or wid.endswith('_n5')},
      'lean_theorems':['op_distance_lower_bound'],
      'minimal_satisfying_witness':{'world':'chain_full_n3','all_equal':True,'pair':[0,2],'distance':2},
      'minimal_failing_witness':{'world':'dead_shortcut_n3','pair':[0,2],'supplied':1,'operational':2,'witness':['1','2']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'hidden_dependency_supplied_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with one supplied edge omitted while rule still reads predecessor',
      'statement':'Omitting a supplied edge while retaining actual local rule dependence yields supplied distance None while dependency=operational finite for the omitted pair; no equality of supplied and operational/dependency.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('hidden_edge')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','pair':[1,2],'distances':[1,1,1]},
      'minimal_failing_witness':{'world':'hidden_edge_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'dead_shortcut_parametric_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with declared supplied shortcut 0->n-1 ignored by rules',
      'statement':'Declared supplied shortcut gives d_supplied(0,n-1)=1 while dependency and operational distances equal n-1 with exact propagation word [1,2,...,n-1]; mismatch grows with n.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('dead_shortcut')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','pair':[0,2],'distances':[2,2,2]},
      'minimal_failing_witness':{'world':'dead_shortcut_n3','pair':[0,2],'supplied':1,'dependency':2,'operational':2,'witness':['1','2']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'restricted_access_observer_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'copy chain n=3..5 with intervention_sites=[0], read_sites=[0,n-1]',
      'statement':'Restricted observer access makes operational distance None for pairs with inaccessible intervention/read endpoints although dependency and supplied distances are finite; observer access is part of operational geometry, not an afterthought.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('restricted_access')],
      'minimal_satisfying_witness':{'world':'chain_full_n3','access':'all sites'},
      'minimal_failing_witness':{'world':'restricted_access_n3','pair':[1,2],'supplied':1,'dependency':1,'operational':None},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'guarded_state_dependence_obstruction','category':'parametric_deviation','status':'counterexample',
      'scope':'guarded chain n=4,5 with gate site const0, truth-table essential predecessor dependency, base-state slice gate=0 vs unrestricted n4',
      'statement':'Under declared state slice gate=0, guarded local rules retain essential dependency edges and finite dependency/supplied distances but operational propagation is blocked (None), refuting distance coincidence under state-dependent activation; unrestricted n4 is also recorded in counterexamples.',
      'witnesses':[x for x in labres['counterexample_worlds'] if x['world'].startswith('guarded')],
      'minimal_satisfying_witness':{'world':'chain_full_n4','all_equal':True},
      'minimal_failing_witness':{'world':'guarded_slice_n4','pair':[0,1],'supplied':1,'dependency':1,'operational':None,'slice':'gate=0'},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'stochastic_repair_exact_rational','category':'stochastic_repair','status':'theorem',
      'scope':'three exact Fraction damage/noise/repair Markov models (states 0 healthy,1 damaged,2 severe,3 dead trap); exact restricted backward-reachable linear solve and bottom-SCC trap analysis',
      'statement':'Exact rational hitting probabilities: p_repair=1/2 -> h1=6/7,h2=4/7 with trap {3}; p_repair=2/3 -> h1=12/13,h2=8/13 with trap {3}; p_repair=1 -> h1=h2=1 no trap; all rows sum 1 and harmonic equations exact.',
      'models':stoch,
      'minimal_satisfying_witness':{'model':'sto_repair_p1','h1':'1','traps':[]},
      'minimal_failing_witness':{'model':'sto_repair_p1_2','h1':'6/7','trap':[3]},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'blinded_commitment_and_out_of_class_calibration','category':'blinded_lab','status':'theorem',
      'scope':'9 committed n=4 in-class H worlds +2 held-out parametric families generated after commitment; 64 allowed/768 held-out queries; isolated public-only observer',
      'statement':f"Observer class committed before held-out families generated (hash chain log); in-class metrics {metrics['in_class']}; held-out metrics {metrics['heldout_family']}; calibration {metrics['calibration_table']}; zero_confident_wrong_heldout={metrics['zero_confident_wrong_heldout_predictions']}; out_of_class_detection_rate={metrics['out_of_class_detection_rate']}; explicit non-identifiability pair certificates.",
      'evaluation':ev,'nonidentifiability_certificates':certs,'commitment':bl['commitment'],'generation_log':bl['generation_log'],
      'minimal_satisfying_witness':{'case':'case_0','version_space':ev['cases']['case_0']['version_space'],'correct_cells':ev['cases']['case_0']['correct_cells']},
      'minimal_failing_witness':{'pair':certs[0]['pair'],'all_query_behavior_equal':certs[0]['all_query_behavior_equal'],'supplied_edges_equal':certs[0]['supplied_edges_equal']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'centralized_broadcast_parametric_controls','category':'controls','status':'theorem',
      'scope':'star centralized n=4,5; explicit broadcast event control n=4; static/noisy controls n=3',
      'statement':'Centralized star n=4,5 and full copy chain/cycle coincide across distances; broadcast event control and guarded/restricted controls show declared centralization/broadcast and accessibility effects; static/noisy controls separate persistence/generativity/repair.',
      'controls':{k:{'n':wa[k]['n'],'all_equal':wa[k]['all_equal'],'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'mismatch_count':wa[k]['mismatch_count']} for k in ['star_full_n4','star_full_n5','broadcast_star_n4','static_identity_n3','noisy_flip_n3']},
      'minimal_satisfying_witness':{'world':'star_full_n4','all_equal':True},
      'minimal_failing_witness':{'world':'broadcast_star_n4','mismatch_count':wa['broadcast_star_n4']['mismatch_count']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_general_min_distance_and_role_equivariance','category':'lean','status':'theorem',
      'scope':'Lean Stage-2: minimal-length operational distance via Nat.find, general arbitrary observer equivalence, arbitrary Equiv.Perm role automorphisms preserving rules, dependency lower bound, role invariance of operational distance, non-recoverability separation',
      'statement':'Lean file compiles rc0 standard axioms only and proves general minimal operational distance lower bound, role-automorphism invariance of operational distance, no-dependency-path impossibility, and supplied non-recoverability, with no sorry/admit/native_decide/unsafe/custom axioms.',
      'lean_theorems':['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable'],
      'minimal_satisfying_witness':{'theorem':'op_distance_lower_bound'},
      'minimal_failing_witness':{'theorem':'no_dep_path_no_operational_access'},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'stage1_documentation_errata','category':'errata','status':'theorem',
      'scope':'documentation-only repair of audit-identified Stage-1 wording defects; Stage-1 frozen artifact bytes unchanged and errata recorded in Stage-2 docs/living synthesis',
      'statement':'Errata correct: (a) 12-world/12-world-catalog statements -> actual 15-world account (9 hypothesis+3 controls+3 unseen); (b) 140 tamper-probe count -> 150; (c) unseen case u02 was a confident wrong prediction from a singleton version space (matched star_full), not an in-class compatible-set ambiguity.',
      'minimal_satisfying_witness':{'erratum':'notes/necessary_causal_geometry/stage2/stage1_errata.md'},
      'minimal_failing_witness':{'frozen_stage1_bytes_preserved':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general all-parameter necessary causal geometry beyond parametric distance families, stochastic repair models and blended finite lab',
      'statement':'OPEN: characterize general necessary causal-geometry constraints across all finite sustained-generative worlds beyond the parametric families and exact finite witnesses delivered here; no physical curvature/quantum-gravity/agency claim.',
      'bounded_formulation':'Parametric distance coincidence/obstruction taxonomy + exact rational repair + commitment lab; general necessity remains open.',
      'minimal_satisfying_witness':{'world':'chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'dead_shortcut_n5','pair':[0,4],'witness':['1','2','3','4']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds
def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage2/visualizations'; out={}; files={}
    for name in ['parametric_distance_families.svg','stochastic_controls.svg','blinded_commitment_calibration.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage2_svgs']=files; out['stage2_svg_count']=len(files); return out
def build_results():
    raw=families.raw_stage2(); lane=HERE; labres=lab.build_stage2_lab(raw,lane)
    (lane/'data'/'raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    R={'open_frontiers':labres}; conds=build_conditions(R); R['conditions']=conds
    wa=labres['world_analysis']; bl=labres['blinded_lab']; ev=bl['evaluation']; stoch=labres['stochastic_repair']
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(wa),'parameter_instance_count':len(raw['params']),'world_sizes':labres['parameter_summary']['world_sizes'],
      'families':labres['parameter_summary']['families'],'coincidence_count':labres['distance_summary']['coincidence_count'],'counterexample_count':labres['distance_summary']['counterexample_count'],
      'coincidence_worlds':labres['coincidence_worlds'],'counterexample_worlds':[x['world'] for x in labres['counterexample_worlds']],
      'stochastic_summary':{s['model_id']:{'start_probability':s['start_probability'],'h':s['h'],'traps':s.get('bottom_traps_avoiding_target',[])} for s in stoch},
      'blinded_in_class':ev['metrics']['in_class'],'blinded_heldout_family':ev['metrics']['heldout_family'],'calibration_table':ev['metrics']['calibration_table'],
      'zero_confident_wrong_heldout':ev['metrics']['zero_confident_wrong_heldout_predictions'],'out_of_class_detection_rate':ev['metrics']['out_of_class_detection_rate'],
      'nonidentifiability_certificates':bl['nonidentifiability_certificates'],'commitment':bl['commitment'],
      'generation_log_steps':[s['action'] for s in bl['generation_log']['steps']],'leakage_all_pass':ev['leakage']['all_leakage_checks_pass'],
      'lean_theorem_checks':['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable','observer_equiv_refl'],
      'stage1_errata':{'12_world_defect':'corrected in Stage-2 docs/living synthesis to actual 15-world account','140_vs_150':'corrected to 150 tamper probes','u02_label':'corrected to confident wrong prediction from singleton version space (matched star_full), not in-class compatible ambiguity'},
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-2 Necessary Causal Geometry: parametric families n=3..5 across copy chain/cycle, hidden edges, dead supplied shortcuts, restricted observer access, guarded state-dependent slice, centralized/broadcast and noise/damage/repair controls; exact distance coincidence/refutation witnesses; exact rational stochastic repair; committed-class blinded lab with held-out parametric families, calibration, out-of-class detection and non-identifiability certificates; general Lean minimal-distance/observer/role theorems; Stage-1 doc errata; no physical curvature/quantum-gravity/agency claims'
    return {'baseline':BASELINE,'stage':2,'ok':True,'lab':'necessary_causal_geometry_stage2','scope':scope,'open_frontiers':labres,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
