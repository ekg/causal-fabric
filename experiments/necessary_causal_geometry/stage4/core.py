"""Stage-4 results assembly: general arbitrary-network boundary, generic calibration, physical-lift scope."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import general_networks,calibration,physical_lift
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='ca2aa467'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    g=R['general']; c=R['calibration']; p=R['physical']; gm=c['metrics']
    conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    conf0=g['conflict_refutations'][0]; pos=[x for x in g['positive_controls'] if x['all_equal']][0]
    ic=gm['in_class']; hf=gm['heldout']; cert=gm['nonidentifiability_certificate']; memc=gm['heldout_membership_certificates']
    okc=[x for x in c['cases'].values() if (not x['heldout']) and x.get('version_space',{}).get('compatible')]
    badh=[x for x in memc if x['out_of_class_detected']]
    add({'id':'general_arbitrary_rule_cone_bound','category':'general_network','status':'theorem',
      'scope':'arbitrary finite local deterministic Boolean networks (arbitrary truth tables), local events and coordinatewise masks; all-n',
      'statement':'For every finite site set, Boolean local rules with essential dependency relation, and event words built from local rule events and coordinatewise masks, if a word distinguishes read v from intervention u then there is a dependency path u->v of length <= word length; hence d_dep<=d_op when finite and no dep path implies no operational access. Verified on all Stage-4 general networks and formalized Lean Stage4 general_cone_bound.',
      'checked_worlds':len(g['analysis']),'general_cone_all_hold':g['general_cone_all_hold'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'minimal n=3 positive chain and n=4 conflict witness; theorem arbitrary finite n/rules'})
    add({'id':'general_structural_ns_refuted','category':'general_network','status':'counterexample',
      'scope':'arbitrary Boolean network family n>=4: sites 0..3 rules const0, copy0, x1 AND x3, x2 AND NOT x3; sites >=4 copy predecessor; supplied=essential-dep edges; all sites intervention/read; no filter/masks/broadcast',
      'statement':'For every n>=4 the conflict family has d_dep(0,3)=d_sup(0,3)=3, all sites accessible, supplied=dep matrix exactly, no filter/activation mask, yet d_op(0,3)=4 with witness [1,2,3,3]; graph-only structural N&S conditions (supplied=dep, full access, no filter/mask/broadcast) are insufficient for arbitrary finite Boolean rules. Exact checks n=4..6; sites >=4 inert for pair (0,3).',
      'conflict_refutations':g['conflict_refutations'],'general_structural_ns_refuted':g['general_structural_ns_refuted'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'minimal n=4 gate-conflict witness (n>=4 family; pair [0,3] gap 1)'})
    add({'id':'abstract_unbounded_calibration_theorem','category':'calibration','status':'theorem',
      'scope':'arbitrary (possibly infinite/continuous) ambient model set M, class C subset M, observation map obs, query map q',
      'statement':'If obs is class-sound (obs(x)=obs(c) and c in C => x in C), then the observer that detects observations outside obs(C), certifies class membership for observations in obs(C), predicts a query only when all version-space class members agree, and abstains otherwise yields zero confident wrong predictions for any ambient model and zero undetected out-of-class confident predictions; all out-of-class predictions are absent. Formalized Lean Stage4 calibration_soundness; instantiated and checked on generic homogeneous template class below.',
      'abstract_statement':gm['abstract_calibration_theorem'],'verified':gm['abstract_calibration_theorem']['verified'],
      'minimal_satisfying_witness':{'observation_sound_class':'homogeneous template C_T','compatible_cases':ic['behavioral_membership_certified_cases']},
      'minimal_failing_witness':badh[0] if badh else None,'witness_minimality':'general theorem arbitrary M/C; concrete instantiation on two templates and four heldout ambient models'})
    add({'id':'generic_template_calibration_lab','category':'calibration','status':'theorem',
      'scope':'generic homogeneous finite-template continuous Markov chain class C_T (templates bd2 and reset_advance3), ambient nonhomogeneous stochastic row matrices; public support_edges, conditional_profile_constant, leave_rate_uniform, conditional_action_weights; queries full_hitting_vector/leave/self/hit_within_2',
      'statement':f"Generic template membership certificate: support exact + uniform conditional action weights + uniform leave rate implies every compatible ambient row matrix has identical rows lambda*theta and self 1-lambda, hence lies in C_T; version space continuum lambda in (0,1) if self loops present or singleton lambda=1. Lab: {ic['cases']} in-class cases/{ic['total_cells']} cells, {ic['predicted_cells']} correct predictions, {ic['abstained_cells']} scale abstentions, 0 wrong, {ic['continuum_version_spaces']} continuum + {ic['singleton_version_spaces']} singleton version spaces, {ic['behavioral_membership_certified_cases']} certificates; {hf['cases']} heldout/16 cells all detected 4/4 incl 2 valid-support nonhomogeneous ambient models (profile/rate failures), 16/16 abstain, 0 confident wrong; 3 valid membership probes certified; nonidentifiability cert cal_bd2_cont_a/b same public observation+hitting law different leave scale; heldout behaviorally distinct={gm['heldout_behaviorally_distinct_families']}.",
      'evaluation':c,'metrics':gm,'minimal_satisfying_witness':{'case':sorted(c['cases'])[0],'version_space':c['cases'][sorted(c['cases'])[0]]['version_space']},
      'minimal_failing_witness':badh[0],'witness_minimality':'smallest template m=2 cases; 6 in-class including m=2/m=3 templates; 4 heldout m=2/m=3 distinct'})
    add({'id':'physical_lift_nonidentifiability_scope','category':'physical_scope','status':'theorem',
      'scope':'conditional physical/quantum/gravity lifts from operational causal geometry; explicit non-identifiability witnesses and required extra axioms; no physical claim',
      'statement':'Two non-identifiability results: (a) operational causal order/geometry is identical for embeddings at metric scale 1 vs 2 (same causal comparability, proper-time interval 0-3 differs 3 vs 6); (b) clean chain and dead-shortcut worlds have identical operational distance matrices and all query outputs but supplied metrics differ (d(0,3)=3 vs1), so a physical lift based on supplied adjacency is not operationally identifiable. Hence no function of operational geometry can determine physical metric/scale; explicit extra axioms are required (metric scale/units, substrate identification, Lorentzian/embedding, locality, quantum algebra, gravity dynamics, observer scale). Physical/quantum/gravity lifts remain explicitly out of scope and unclaimed.',
      'physical':p,'minimal_satisfying_witness':{'observational_pair':p['observational_equivalence_pair']['worlds'],'operational_dist_equal':True},
      'minimal_failing_witness':{'metric_interval_pair':[p['metric_scale_pair']['lift_a']['interval_0_3'],p['metric_scale_pair']['lift_b']['interval_0_3']],'supplied_d_0_3':[p['observational_equivalence_pair']['supplied_dist_clean_0_3'],p['observational_equivalence_pair']['supplied_dist_dead_0_3']]},
      'witness_minimality':'minimal 4-site chain observational-equivalence pair and two scale embeddings; conditional no-go not physical theory'})
    add({'id':'open_general_all_parameter_necessity_and_physical_lifts','category':'open','status':'open',
      'scope':'general all-parameter N&S beyond cone lower bound and template classes; full physical/quantum/gravity lift requires extra axioms',
      'statement':'OPEN/SCOPED: exact general structural characterization of operational=dependency distance for arbitrary Boolean networks beyond the cone lower bound and the conflict refutation is open; physical/quantum/gravity lifts remain unresolved and unclaimed without explicit extra axioms. No spacetime curvature, quantum-gravity or agency claim.',
      'tensions':R['dispositions'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'bounded conflict n=4 and cone checks; general characterization open'})
    minmap={
      'general_arbitrary_rule_cone_bound':'arbitrary finite n/rules theorem; checked 24-stage4 worlds incl n=3 positive and n=4 conflict',
      'general_structural_ns_refuted':'minimal n=4 conflict pair [0,3] dep/sup3 op4 witness [1,2,3,3]; all n>=4',
      'abstract_unbounded_calibration_theorem':'arbitrary unbounded M/C; concrete two-template instantiation',
      'generic_template_calibration_lab':'smallest m=2 bd2 and m=3 reset templates; 6 in-class/4 heldout; 3 probes; exact certs',
      'physical_lift_nonidentifiability_scope':'minimal 4-site chain equivalence pair and two scale embeddings; conditional extra axioms',
      'open_general_all_parameter_necessity_and_physical_lifts':'bounded witnesses; general open'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],d.get('witness_minimality','explicit witness'))
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage4/visualizations'; files={}
    for name in ['general_network_boundary.svg','generic_template_calibration.svg','physical_lift_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage4_svgs':files,'stage4_svg_count':len(files)}

def build_results():
    gw=general_networks.build_general_study()
    cal_raw=calibration.build_raw_calibration()
    cal=calibration.build_calibration_study(cal_raw)
    phys=physical_lift.build_physical_study()
    dispositions={
      'general_all_parameter_geometry_beyond_templates':{'status':'partially_resolved_and_scoped','resolution':'General cone lower bound proved for arbitrary finite local Boolean rules+masks (Lean Stage4 + exact checks). Exact all-n conflict network refutes graph-only structural N&S for arbitrary Boolean rules (supplied=dep, full access, no filter/mask/broadcast yet d_dep=d_sup=3 < d_op=4). Exact general structural N&S beyond cone/refutation remains open; Stage3 N&S theorem stays scoped to declared templates.','evidence':['experiments/necessary_causal_geometry/stage4/general_networks.py','notes/necessary_causal_geometry/stage4/report.md#general-network-boundary','NecessaryCausalGeometryStage4.lean']},
      'general_unbounded_hypothesis_class_calibration':{'status':'resolved_with_general_theorem_and_instantiation','resolution':'Abstract observation-soundness/unanimous-version-space calibration theorem proved (Lean calibration_soundness) and instantiated on a generic homogeneous finite-template continuous class with two distinct templates (bd2 and reset_advance3), exact behavioral membership certificates, continuum/singleton version spaces, 4/4 heldout detection incl 2 valid-support behavioral non-BD, 0 confident wrong/undetected. Beyond observation-sound classes general calibration remains open.','evidence':['experiments/necessary_causal_geometry/stage4/calibration.py','notes/necessary_causal_geometry/stage4/report.md#general-calibration-theorem','NecessaryCausalGeometryStage4.lean']},
      'physical_quantum_gravity_lifts':{'status':'explicitly_scoped_unresolved','resolution':'No physical/quantum/gravity or agency claim. Exact non-identifiability witnesses: same operational geometry with different metric scales (proper time 3 vs6); operationally identical clean/dead-shortcut worlds yield different supplied-based physical distances (3 vs1). Any future physical lift requires explicit extra axioms (metric scale/units, substrate identification, Lorentzian embedding, locality/composition, quantum amplitude/operator algebra, gravity dynamics/background independence, observer scale/gauge); list stored in physical_lift.required_extra_axioms.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage4/dispositions.md','notes/necessary_causal_geometry/stage4/report.md#physical-lift-boundary']},
      'carried_stage3_findings_and_errata':{'status':'preserved_verified','resolution':'Stage1-3 artifacts and prior manifests/root claims byte-identical; Stage3 approved at ca2aa467; Stage4 builds additively and records all new scopes/errata; no Stage3 claim modified.'}}
    summary={
      'general_world_count':len(gw['analysis']),'positive_control_count':len(gw['positive_controls']),
      'conflict_world_count':len(gw['conflict_refutations']),'general_cone_all_hold':gw['general_cone_all_hold'],
      'general_structural_ns_refuted':gw['general_structural_ns_refuted'],
      'conflict_refutations':gw['conflict_refutations'],
      'calibration_in_class':cal['metrics']['in_class'],'calibration_heldout':cal['metrics']['heldout'],
      'calibration_table':cal['metrics']['calibration_table'],
      'out_of_class_detection_rate':cal['metrics']['out_of_class_detection_rate'],
      'zero_confident_wrong_heldout_predictions':cal['metrics']['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':cal['metrics']['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':cal['metrics']['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'all_membership_probes_certified':cal['metrics']['all_membership_probes_certified'],
      'heldout_behaviorally_distinct_families':cal['metrics']['heldout_behaviorally_distinct_families'],
      'nonidentifiability_certificate':cal['metrics']['nonidentifiability_certificate'],
      'heldout_membership_certificates':cal['metrics']['heldout_membership_certificates'],
      'physical_operational_pair_equal':phys['observational_equivalence_pair']['operational_dist_equal'],
      'physical_supplied_diff_pair':phys['observational_equivalence_pair']['supplied_diff_pair'],
      'physical_scale_same_causal_order':phys['metric_scale_pair']['same_causal_comparability'],
      'physical_scale_diff_interval':phys['metric_scale_pair']['different_proper_time_0_3'],
      'physical_no_operational_function':phys['no_operational_function_can_separate_physical_invariants'],
      'physical_required_axioms_count':len(phys['required_extra_axioms']),
      'physical_disposition':phys['disposition'],
      'dispositions':dispositions,
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['general_cone_bound','calibration_soundness','physical_lift_no_operational_identifiability'],
      'raw_sha256':hashlib.sha256(json.dumps({'general_worlds':gw['worlds'],'calibration_raw':cal_raw},sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'general':gw,'calibration':cal,'physical':phys,'dispositions':dispositions},'conditions':build_conditions({'general':gw,'calibration':cal,'physical':phys,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-4 Necessary Causal Geometry: general arbitrary finite Boolean network cone lower bound and all-n gate-conflict refutation of graph-only structural N&S beyond templates; abstract observation-soundness calibration theorem and generic homogeneous-template continuous lab instantiated on bd2/reset_advance3 with exact membership certificates and valid-support behavioral detection; physical/quantum/gravity lifts explicitly scoped with conditional non-identifiability witnesses and extra-axiom list; Stage1-3 preserved; no physical/quantum-gravity/agency claim'
    return {'baseline':BASELINE,'stage':4,'ok':True,'lab':'necessary_causal_geometry_stage4','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}
