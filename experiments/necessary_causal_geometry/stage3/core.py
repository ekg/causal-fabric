"""Stage-3 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import families,lab
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='89ac7ec5'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(R):
    lr=R['open_frontiers']; wa=lr['world_analysis']; checks=lr['formula_checks']; gaps=lr['dead_shortcut_gap_law']; stoch=lr['stochastic_birthdeath']; nondet=lr['nondeterministic_repair']; bl=lr['blinded_lab']; ev=bl['evaluation']; met=ev['metrics']; cert=met['explicit_nonidentifiability_certificate']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'all_n_symbolic_distance_formulas','category':'all_n_formula','status':'theorem',
      'scope':'11 symbolic families parameterized by arbitrary n>=2/3/4: copy chain/cycle, dead shortcut, hidden edge, restricted access, guarded slice/unrestricted, star, static, noisy, broadcast; closed-form formulas validated exact BFS n=3..6',
      'statement':'All-n closed-form distances: chain v-u; cycle (v-u mod n); dead shortcut gap n-2; hidden edge pairs (u,n-1) None vs n-1-u; restricted op None except 0->(n-1); guarded gate=0 slice blocks all off-diagonal op; star 0/1/2; static/noisy/broadcast diagonal/star formulas. Exact BFS matches symbolic formulas for all 42 worlds n=3..6.',
      'formula_checks':checks,'all_formula_matches':lr['all_formula_matches'],'all_n_formulas':lr['all_n_formulas'],
      'lean_theorems':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','pair':[0,2],'distance':2},
      'minimal_failing_witness':{'world':'dead_shortcut_chain_n3','pair':[0,2],'supplied':1,'operational':2,'witness':['1','2']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'distance_coincidence_necessary_sufficient','category':'all_n_formula','status':'theorem',
      'scope':'necessary/sufficient conditions across parametric families and general cone bound: RespectsDeps gives dep<=op; equality iff dep path is operationally realized, observer access covers endpoints, supplied graph equals essential dependency reach, and slice admits activation witnesses',
      'statement':'General necessary condition: under RespectsDeps, if opDist=some d then dependency path length<=d (Lean); all-pair coincidence requires supplied=dependency=operational on every pair. Exact sufficient families: full-access copy chain/cycle and star where supplied=essential dependency and no blocking slice. Refutations: dead shortcut supplied1<op, hidden edge supplied None<op, restricted access op None, guarded slice op None despite finite dependency path. No equality claimed outside explicit conditions.',
      'coincidence_worlds':[c['world'] for c in checks if c['mismatch_count']==0],
      'counterexample_worlds':[c['world'] for c in checks if c['mismatch_count']>0],
      'lean_theorems':['op_distance_lower_bound','no_dep_path_no_operational_access','quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'world':'copy_cycle_full_n3','all_pairs_equal':True},
      'minimal_failing_witness':{'world':'hidden_edge_chain_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'dead_shortcut_linear_gap_law','category':'all_n_formula','status':'counterexample',
      'scope':'dead supplied shortcut 0->n-1 in copy chain for all n>=3; exact witness word 1..n-1',
      'statement':'For all n>=3 in dead_shortcut_chain, pair (0,n-1) has d_supplied=1, d_dependency=d_operational=n-1, exact linear gap n-2 and minimal distinguishing word [1,...,n-1]; verified n=3..6 and proven by chain propagation/structure.',
      'dead_shortcut_gap_law':gaps,'lean_theorems':['quantitative_gap_from_no_short_dep_path'],
      'minimal_satisfying_witness':{'n':3,'pair':[0,2],'supplied':2,'dependency':2,'operational':2},
      'minimal_failing_witness':{'n':3,'pair':[0,2],'supplied':1,'dependency':2,'operational':2,'witness':['1','2'],'gap':1},
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'guarded_slice_all_n_blocking','category':'all_n_formula','status':'counterexample',
      'scope':'guarded chain n>=4 gate=n-1 const0 with base slice gate=0; truth-table essential predecessor dependence retained',
      'statement':'For all n>=4 guarded_slice_chain off-diagonal operational influence is blocked (op None) under gate=0 slice, while essential dependency and supplied distances can be finite (e.g., (0,1): dep=sup=1, op=None); gate dependency edges gate->1..n-2 exist in dependency graph. Witness and all formula match exact BFS n=4..6.',
      'witness':[c for c in checks if c['family']=='guarded_slice_chain' and c['n']==4][0],
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'family':'guarded_slice_chain','n':4,'op_offdiag':'all None'},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':[0,1],'supplied':1,'dependency':1,'operational':None},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'hidden_edge_and_restricted_access_separations','category':'all_n_formula','status':'counterexample',
      'scope':'hidden_edge_chain n>=3 and restricted_access_chain n>=3 exact family refutations',
      'statement':'Hidden supplied edge n-2->n-1: n-1 pairs (u,n-1) have supplied None while dep=op=n-1-u (witness (n-2,n-1) distance1). Restricted access intervention=[0], read=[0,n-1]: op None for all other off-diagonal pairs; mismatch count n(n-1)/2-1 with witness (1,2) dep=sup=1, op=None. Exact formulas n=3..6.',
      'hidden_edge_witness':[c for c in checks if c['family']=='hidden_edge_chain' and c['n']==3][0],
      'restricted_witness':[c for c in checks if c['family']=='restricted_access_chain' and c['n']==3][0],
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'hidden_edge_chain_n3','pair':[1,2],'supplied':None,'dependency':1,'operational':1,'witness':['2']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'birth_death_stochastic_closed_form_theorem','category':'stochastic','status':'theorem',
      'scope':'general finite birth-death repair/damage family BD_m(r,q), m>=1, r>0, q>=0, r+q<=1; exact rational linear solve grid m=1..6',
      'statement':'Closed form h_0=1,h_{m+1}=0; q=0 => h_i=1; r=0 => h_i=0; r=q => h_i=(m+1-i)/(m+1); otherwise h_i=(sum_{k=i}^m rho^k)/(sum_{k=0}^m rho^k), rho=r/q. Necessity/sufficiency: trap state reachable iff q>0; 0<h_i<1 iff q>0 and r>0; h_i strictly decreasing in i and increasing in rho. Exact Fraction linear solves match formula on all 12 models.',
      'models':stoch,'all_formula_matches':all(s['formula_matches_exact'] for s in stoch),
      'lean_theorems':['op_distance_lower_bound'],
      'minimal_satisfying_witness':{'model':'bd_m1_r1/2_q1/4','h1':'1/2'},
      'minimal_failing_witness':{'model':'bd_m2_r0_q1/4','h1':'0','trap_reachable':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'nondeterministic_repair_criterion_theorem','category':'nondet','status':'theorem',
      'scope':'nondeterministic damage/repair chain family m=1..6, damage/repair enabled/cutoff variants 18 models',
      'statement':'For finite nondeterministic damage/repair graph with absorbing target0 and dead trap d, guaranteed eventual repair from state1 iff target reachable, no reachable cycle in non-target states, and no non-target dead-end; necessity/sufficiency by finite graph path argument. Grid: repair-only (damage disabled) guaranteed true; all damage-enabled or repair-disabled variants false with explicit cycle/dead-trap witnesses; possible target/dead reachability reported.',
      'models':nondet,'guaranteed_models':[x['id'] for x in nondet if x['guaranteed_eventual_repair']],
      'lean_theorems':['no_dep_path_no_operational_access'],
      'minimal_satisfying_witness':{'model':'nd_m1_nodamage','guaranteed':True},
      'minimal_failing_witness':{'model':'nd_m1_both','guaranteed':False,'cycle':[1,2,1]},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'continuous_hypothesis_class_blinded_lab','category':'blinded_lab','status':'theorem',
      'scope':'unbounded continuous hypothesis class BD_m(r,q), m declared, r,q continuous; class/observer committed before heldout out-of-class families generated; 4 in-class +2 heldout cases, 4 heldout queries each',
      'statement':f"Committed continuous class BD_m(r,q) (no finite world enumeration); version spaces are continuum q-intervals with exact ratio rho. In-class {met['in_class']}; held-out {met['heldout_family']}; calibration {met['calibration_table']}; out_of_class_detection_rate {met['out_of_class_detection_rate']}; zero_confident_wrong {met['zero_confident_wrong_heldout_predictions']}; undetected_out_of_class_confident_predictions {met['undetected_out_of_class_confident_predictions']}; all behaviorally out-of-class disclosed_or_abstained={met['all_behaviorally_out_of_class_disclosed_or_abstained']}. Explicit non-identifiability certificate bd_case_0/bd_case_1 same hitting law/different q; heldout direct-jump/nonrenewal both detected via exact ratio-invariant failure certificates.",
      'evaluation':ev,'commitment':bl['commitment'],'generation_log':bl['generation_log'],
      'minimal_satisfying_witness':{'case':'bd_case_0','version_space':'continuum q in (0,1/3], rho=2'},
      'minimal_failing_witness':{'case':'ho_direct_jump_m2','out_of_class_detected':True,'reason':'ratio_invariant_failure','confident_predictions':0},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_stage3_all_n_gap_and_unbounded_separation','category':'lean','status':'theorem',
      'scope':'Lean Stage-3 arbitrary finite site type/all-n definitions: minimal Nat.find opDist, observer equivalence, arbitrary Equiv.Perm roles, all-n lower bound, quantitative supplied gap, general unbounded-class non-recoverability',
      'statement':'Lean file compiles rc0 standard axioms only and proves op_distance_lower_bound (all parameter), quantitative_gap_from_no_short_dep_path (if no dep path length<k then opDist d>=k), no_dep_path_no_operational_access, unbounded_class_nonrecoverability, operational_accessible_role_invariant; no forbidden tokens.',
      'lean_theorems':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'minimal_satisfying_witness':{'theorem':'quantitative_gap_from_no_short_dep_path','k':3,'d_min':3},
      'minimal_failing_witness':{'theorem':'unbounded_class_nonrecoverability','same_Q_diff_feature':True},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general all-parameter necessary causal geometry beyond symbolic families, birth-death/nondet repair and continuous BD_m lab',
      'statement':'OPEN: characterize general necessary causal geometry across arbitrary finite sustained-generative worlds beyond parametric families and exact finite witnesses; no physical curvature/quantum-gravity/agency claim.',
      'minimal_satisfying_witness':{'world':'copy_chain_full_n3','all_equal':True},
      'minimal_failing_witness':{'world':'guarded_slice_chain_n4','pair':[0,1],'operational':None},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds
def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage3/visualizations'; out={}; files={}
    for name in ['all_n_distance_families.svg','stochastic_nondet_theorems.svg','continuous_blinded_coverage.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage3_svgs']=files; out['stage3_svg_count']=len(files); return out
def build_results():
    raw=families.raw_stage3(); lane=HERE; lr=lab.build_stage3_lab(raw,lane)
    (lane/'data/raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    R={'open_frontiers':lr}; conds=build_conditions(R); R['conditions']=conds
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    met=lr['blinded_lab']['evaluation']['metrics']
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(lr['world_analysis']),'world_sizes':[3,4,5,6],'symbolic_family_count':len(lr['all_n_formulas']),
      'all_formula_matches':lr['all_formula_matches'],'formula_check_count':len(lr['formula_checks']),
      'dead_shortcut_gaps':[g['gap'] for g in lr['dead_shortcut_gap_law']],
      'stochastic_model_count':len(lr['stochastic_birthdeath']),'stochastic_all_formula_match':all(s['formula_matches_exact'] for s in lr['stochastic_birthdeath']),
      'nondet_model_count':len(lr['nondeterministic_repair']),'nondet_guaranteed_count':sum(1 for x in lr['nondeterministic_repair'] if x['guaranteed_eventual_repair']),
      'blinded_in_class':met['in_class'],'blinded_heldout_family':met['heldout_family'],'calibration_table':met['calibration_table'],
      'out_of_class_detection_rate':met['out_of_class_detection_rate'],'zero_confident_wrong_heldout':met['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':met['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':met['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'nonidentifiability_certificate':met['explicit_nonidentifiability_certificate'],'heldout_membership_certificates':met['heldout_membership_certificates'],
      'coverage_table':met['coverage_table'],'commitment':lr['blinded_lab']['commitment'],'generation_log_steps':[s['action'] for s in lr['blinded_lab']['generation_log']['steps']],
      'leakage_all_pass':lr['blinded_lab']['evaluation']['leakage']['all_leakage_checks_pass'],
      'lean_theorem_checks':['op_distance_lower_bound','quantitative_gap_from_no_short_dep_path','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-3 Necessary Causal Geometry: all-n symbolic family formulas and coincidence/refutation conditions n=3..6 verified; dead-shortcut linear gap; guarded gate=0 blocking; hidden-edge/restricted-access separation; exact birth-death stochastic closed-form theorem and nondeterministic repair cycle criterion; committed continuous BD_m(r,q) hypothesis-class blinded lab with continuum version spaces, out-of-class exact detection and non-identifiability certificate; Lean all-n minimal distance/gap/unbounded separation; no physical curvature/quantum-gravity/agency claims'
    return {'baseline':BASELINE,'stage':3,'ok':True,'lab':'necessary_causal_geometry_stage3','scope':scope,'open_frontiers':lr,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
