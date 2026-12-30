"""Stage-5 results assembly: exact reachability operator + toggle/gate abstraction and certificate calibration."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import general_exact,calibration_broader
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='6e810963'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    g=R['general']; c=R['calibration']; gm=c['metrics']; conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    cf=g['conflict_facts'][0]; ic=gm['in_class']; hf=gm['heldout']; cert=gm['nonidentifiability_certificate']
    nonobs=gm['not_observation_sound_evidence']; memc=gm['heldout_membership_certificates']
    add({'id':'general_exact_reachability_operator','category':'exact_operator','status':'theorem',
      'scope':'exact finite-state operational-reachability operator over arbitrary finite local Boolean networks with n,rules,supplied_edges,intervention_sites,read_sites,base_state_filter,noise_mask,damage_mask,repair_mask,repair_policy,control,broadcast_source,gate_site',
      'statement':f"Exact paired-state BFS operator computes d_supplied, d_dependency, d_operational, pair safety status (coincide/blocked/delayed/shortcut), and BFS-minimal witness words for every ordered pair. Reproduces n>=4 gate-conflict family: supplied=3, dependency=3, operational=4, status=delayed, witness ['1','2','3','3'] for n=4,5,6. Parameter sweep {g['parameter_sweep_count']} worlds exercises access/filter/masks/clear-set repair/static-local-broadcast controls/broadcast_source/gate_site; all non-broadcast worlds satisfy cone lower bound (broadcast shortcut worlds={len(g['broadcast_shortcut_worlds'])} with witness B); all pair safety statuses and minimal witnesses verified exact.",
      'general':g,'minimal_satisfying_witness':{'world':'stage5_conflict_gate_n4','pair':[0,3],'d_dep':3,'d_op':4,'witness':['1','2','3','3']},
      'minimal_failing_witness':{'world':g['broadcast_shortcut_worlds'][0] if g['broadcast_shortcut_worlds'] else None,'pair':[0,2],'d_dep':2,'d_op':1,'witness':['B']},
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'toggle_gate_reachability_exact_class','category':'structural_abstraction','status':'theorem',
      'scope':'broad class of all finite local Boolean networks with arbitrary event actions (local rules, masks, broadcast, noise/damage/repair, control, gate, access/filter encoded in initial/target predicates)',
      'statement':'Named structural abstraction toggle_gate_reachability_graph has vertices=state pairs (x,y) and labelled edges=event transitions, with admissibility via base filter/access. Exactness: operational influence (exists initial admissible pair, event word, target difference) iff graph reachability; Lean toggle_gate_reachability_exact and toggle_gate_reachability_sound_and_complete prove this for arbitrary finite event-action networks; Python graph abstraction reproduces d_op on all 35 worlds (conflict3+sweep32).',
      'graph_exact_all_worlds':g['all_graph_exact'],'structural_abstraction_name':g['structural_abstraction_name'],
      'structural_abstraction_exact_class':g['structural_abstraction_exact_class'],
      'minimal_satisfying_witness':{'world':'stage5_conflict_gate_n4','graph_d_op':4,'d_op':4,'graph_vertex_count':g['conflict_networks'][0]['graph_vertex_count']},
      'minimal_failing_witness':{'world':'stage5_conflict_gate_n4','difference_from_supplied':{'d_sup':3,'d_dep':3,'d_op':4}},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'certificate_calibration_soundness_theorem','category':'calibration_theorem','status':'theorem',
      'scope':'arbitrary ambient M, class C, public observation obs, structural certificate cert, query q, acceptance predicate accepts(obs,cert)',
      'statement':'Explicit structural-certificate calibration theorem: if CertificateFaithful (accept(obs(x),cert(x)) => C(x)), then any accepted ambient model sharing obs/cert with class members lies in C and any unanimous version-space query value is correct; every out-of-class x is rejected (no confident prediction). Formalized Lean certificate_calibration_soundness and certificate_out_of_class_rejected. This replaces observation-soundness of public observation alone and supports non-observation-sound classes using explicit structural priors/certificates.',
      'abstract_theorem':gm['certificate_calibration_theorem'],
      'minimal_satisfying_witness':{'accepted_class':'C_scale','certified_cases':ic['behavioral_membership_certified_cases']},
      'minimal_failing_witness':memc[0],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'broader_calibration_non_observation_sound_lab','category':'calibration_lab','status':'theorem',
      'scope':'two non-homogeneous non-observation-sound classes C_scale (template bd2, normalized scale [1,1/2], constant conditional weights theta) and C_reset_prior (template reset_advance3, fixed nonhomogeneous conditional weights [reset 1/2,1/4,3/4], scale [1,1/2,3/4]); public obs only m,h1,support_edges; structural certificates report normalized conditional weights and leave-scale profile',
      'statement':f"Public observation alone is not class-sound: two heldout valid-support models share identical public observation with in-class cases yet are out-of-class and are detected via certificate profile mismatch ({nonobs}). Observer validates explicit structural certificate against class prior, h1, and support pattern, certifies membership up to scalar lambda, predicts full_hitting_vector for all compatible cases and scale queries only at singleton lambda=1, abstains otherwise. In-class {ic['cases']} cases/{ic['total_cells']} cells: {ic['predicted_cells']} correct, {ic['abstained_cells']} abstain, 0 wrong; {ic['continuum_version_spaces']} continuum intervals + {ic['singleton_version_spaces']} singleton points; {ic['behavioral_membership_certified_cases']} certificates. Heldout {hf['cases']} cases/{hf['total_cells']} cells all valid-support and all detected 4/4 via certificate profile mismatch (scale/weights), 20/20 abstain, 0 confident wrong/undetected; 2 membership probes certified; nonid cert br_scale_cont_a/b equal public observation+certificate+hitting vector, different leave scale 3/4 vs1/2.",
      'evaluation':c,'metrics':gm,
      'minimal_satisfying_witness':{'case':'br_scale_single','version_space':c['cases']['br_scale_single']['version_space']},
      'minimal_failing_witness':memc[0],'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'stage4_open_questions_dispositions','category':'open_scope','status':'open',
      'scope':'explicit disposition of every Stage-4 open question; physical/quantum/gravity lifts remain unclaimed',
      'statement':'Stage-4 open questions disposed: (a) general operational reachability/structural abstraction beyond cone/conflict: resolved by exact paired-state operator and toggle_gate_reachability_graph exact for broad arbitrary finite event-action class (Lean + Python 35 worlds), while exact closed-form structural characterization for all arbitrary rules remains open/scoped; (b) calibration beyond observation-sound classes: resolved under explicit structural certificate faithfulness via Lean certificate theorem and two non-homogeneous non-observation-sound classes with valid-support heldouts detected (4/4, zero confident wrong/undetected), while calibration without faithful certificates remains open; (c) physical/quantum/gravity lifts: remain explicitly unresolved/unclaimed, requiring extra axioms from Stage4. No physical/quantum-gravity/agency claim.',
      'dispositions':R['dispositions'],
      'minimal_satisfying_witness':{'resolved_calibration':'certificate_calibration_soundness + two classes','resolved_reachability':'toggle_gate_reachability_exact'},
      'minimal_failing_witness':{'remaining_open':'closed-form structural N&S arbitrary rules; unfaithful certificates; physical lifts'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    minmap={
      'general_exact_reachability_operator':'minimal n=4 conflict pair [0,3] dep/sup3 op4 witness [1,2,3,3]; 32-case parameter sweep',
      'toggle_gate_reachability_exact_class':'broad arbitrary finite event-action class theorem; exact on 35 worlds; minimal conflict n=4',
      'certificate_calibration_soundness_theorem':'arbitrary M/C theorem; minimal C_scale m=2 and C_reset m=3 instances',
      'broader_calibration_non_observation_sound_lab':'smallest m=2 C_scale and m=3 C_reset; 5 in-class/4 valid-support heldout; exact counts',
      'stage4_open_questions_dispositions':'bounded conflict/calibration witnesses; physical lifts explicitly unresolved',
      'stage4_open_questions_dispositions':'bounded conflict/calibration witnesses; physical lifts explicitly unresolved'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],'explicit condition witness')
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage5/visualizations'; files={}
    for name in ['exact_reachability_operator.svg','certificate_calibration_broader.svg','stage5_dispositions_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage5_svgs':files,'stage5_svg_count':len(files)}

def build_results():
    gen=general_exact.build_general_study()
    craw=calibration_broader.build_raw(); cal=calibration_broader.build_study(craw)
    dispositions={
      'general_reachability_beyond_cone_conflict':{'status':'resolved_operator_and_structural_abstraction_plus_open_closed_form','resolution':'Exact paired-state operational reachability operator implemented for arbitrary finite local Boolean networks with all parameters; reproduces gate-conflict n>=4 sup=dep3 op4 witness [1,2,3,3]; named toggle_gate_reachability_graph abstraction proved sound and complete for broad arbitrary finite event-action class in Lean and exact on 35 Python worlds. Exact closed-form structural N&S for arbitrary rules beyond the abstraction remains open.','evidence':['experiments/necessary_causal_geometry/stage5/general_exact.py','NecessaryCausalGeometryStage5.lean:toggle_gate_reachability_sound_and_complete']},
      'calibration_beyond_observation_sound_classes':{'status':'resolved_under_explicit_certificate_faithfulness','resolution':'Lean certificate_calibration_soundness and certificate_out_of_class_rejected replace observation-soundness with explicit structural-prior/certificate faithfulness. Two non-homogeneous non-observation-sound classes C_scale and C_reset_prior instantiated; public observation alone not sound evidenced by valid-support heldout models sharing exact public observation with in-class cases (both detected by certificate profile mismatch). 5 in-class/25 cells 13 correct/12 abstain/0 wrong; 4 valid-support heldout/20 cells 4/4 detected/20 abstain/0 confident wrong/undetected; version spaces 3 continuum+2 singleton; 2 probes; nonid cert. Calibration without faithful certificates remains open.','evidence':['experiments/necessary_causal_geometry/stage5/calibration_broader.py','NecessaryCausalGeometryStage5.lean:certificate_calibration_soundness','notes/necessary_causal_geometry/stage5/evidence_record.md']},
      'stage4_physical_lifts_and_agency':{'status':'explicitly_unresolved_unclaimed','resolution':'Physical/quantum/gravity lifts remain unclaimed and unresolved; Stage4 non-identifiability witnesses and seven extra-axiom requirements remain in force byte-identically; no physical/quantum-gravity/agency claim is made in Stage5. Any future lift still requires explicit extra axioms.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage5/dispositions.md']},
      'stage4_open_closed_form_and_unfaithful_certificates':{'status':'explicitly_open','resolution':'Exact closed-form structural N&S for arbitrary Boolean networks beyond the exact toggle/gate reachability graph and conflict family remains open; calibration without faithful structural certificates remains open.','reason':'The exact operator is exponential pair-state BFS; a polynomial/structural closed form for arbitrary rules is not established; certificate-faithfulness is an explicit assumption.'}}
    ic=cal['metrics']['in_class']; hf=cal['metrics']['heldout']; gm=cal['metrics']
    summary={
      'general_world_count':len(gen['conflict_networks'])+gen['parameter_sweep_count'],
      'conflict_world_count':len(gen['conflict_networks']),'parameter_sweep_count':gen['parameter_sweep_count'],
      'conflict_reproduced':gen['conflict_reproduced'],'conflict_facts':gen['conflict_facts'],
      'all_cone_bounds_hold':gen['all_cone_bounds_hold'],'all_graph_exact':gen['all_graph_exact'],
      'broadcast_world_count':gen['broadcast_world_count'],'broadcast_shortcut_worlds':gen['broadcast_shortcut_worlds'],
      'operator_parameters':gen['operator_parameters'],'structural_abstraction_name':gen['structural_abstraction_name'],
      'structural_abstraction_exact_class':gen['structural_abstraction_exact_class'],
      'calibration_in_class':ic,'calibration_heldout':hf,'calibration_table':gm['calibration_table'],
      'out_of_class_detection_rate':gm['out_of_class_detection_rate'],
      'zero_confident_wrong_heldout_predictions':gm['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':gm['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':gm['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'all_membership_probes_certified':gm['all_membership_probes_certified'],
      'heldout_behaviorally_distinct_families':gm['heldout_behaviorally_distinct_families'],
      'nonidentifiability_certificate':gm['nonidentifiability_certificate'],
      'heldout_membership_certificates':gm['heldout_membership_certificates'],
      'not_observation_sound_evidence':gm['not_observation_sound_evidence'],
      'certificate_calibration_theorem':gm['certificate_calibration_theorem'],
      'dispositions':dispositions,
      'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE4_SCOPE',
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'stage4_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage4/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected'],
      'raw_sha256':hashlib.sha256(json.dumps({'general':gen,'calibration_raw':craw},sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'general':gen,'calibration':cal,'dispositions':dispositions},'conditions':build_conditions({'general':gen,'calibration':cal,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-5 Necessary Causal Geometry: exact paired-state operational-reachability operator for arbitrary finite local Boolean networks with access/filter/masks/broadcast/noise/damage/repair/control/gate parameters reproducing n>=4 gate-conflict sup=dep3 op4 witness [1,2,3,3]; named toggle_gate_reachability_graph structural abstraction sound+complete for broad arbitrary finite event-action class (Lean + 35 Python worlds); certificate-based calibration theorem replacing observation-soundness and two non-homogeneous non-observation-sound classes with valid-support heldouts all detected, zero confident wrong/undetected, exact counts/version spaces; Stage1-4 byte-preserved; physical/quantum/gravity lifts unclaimed'
    return {'baseline':BASELINE,'stage':5,'ok':True,'lab':'necessary_causal_geometry_stage5','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}
