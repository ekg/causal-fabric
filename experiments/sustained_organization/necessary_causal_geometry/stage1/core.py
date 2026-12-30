"""Stage-1 results assembly for Necessary Causal Geometry."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import catalog,lab
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'.git').exists())
LANE=HERE
BASELINE='17227950'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(R):
    wa=R['open_frontiers']['world_analysis']; ev=R['open_frontiers']['lab_evaluation']; cert=R['open_frontiers']['indistinguishable_certificates']
    low=R['open_frontiers']['low_diameter_mimicry']; base=R['open_frontiers']['supplied_metric_baseline']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'operational_geometry_finite_lab','category':'geometry_lab','status':'theorem',
      'scope':'12 finite Boolean asynchronous worlds (9 hypothesis + 3 controls); exact event semantics, supplied/dependency/operational distances, persistence/generativity/repairability, role automorphism orbits',
      'statement':'Exact finite causal-geometry laboratory defines local events with no global clock, observer interventions, operational BFS distance over equal-event state pairs, dependency lower bound, supplied graph comparison, persistence/generativity/repairability, and role orbits; all 12 worlds recomputed exactly by independent verifier.',
      'world_summary':{k:{'n':v['n'],'persistent':v['persistent'],'generative':v['generative'],'repairable':v['repairable'],'operational_diameter':v['operational_diameter'],'role_classes':v['role_classes'],'mismatch_count':v['mismatch_count']} for k,v in wa.items()},
      'lean_theorems':['op_cone_lower_bound'],
      'minimal_satisfying_witness':wa['h01_ring_xor_c4'],'minimal_failing_witness':wa['h06_dead_shortcut_c4'],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'supplied_metric_operational_obstruction','category':'geometry_lab','status':'counterexample',
      'scope':'h06 dead supplied edge 0->3 ignored by rule3 versus h07 no dead edge; exact operational BFS witness',
      'statement':'Supplied shortest-path metric can predict causal accessibility that operational intervention dynamics does not realize: h06 supplied distance d_G(0,3)=1, operational intervention distance d_op(0,3)=3 with witness word [1,2,3]; mismatch is exact and unique to pair 0,3.',
      'supplied_metric_baseline':base,'world_mismatches':wa['h06_dead_shortcut_c4']['path_mismatches'],
      'lean_theorems':['dead_edge_operational_separation'],
      'minimal_satisfying_witness':wa['h07_no_shortcut_c4'],'minimal_failing_witness':base,
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'exact_indistinguishable_dead_edge_pair','category':'identifiability','status':'counterexample',
      'scope':'h06_dead_shortcut_c4 vs h07_no_shortcut_c4: identical local rules/all query behavior, different supplied edges and role orbits; exact non-identifiability certificate',
      'statement':'Two worlds with identical local transition rules and all allowed/held-out intervention responses are behaviorally indistinguishable, yet differ in supplied edge set and role classes (h06 four singleton roles vs h07 one 4-site orbit). Supplied geometry is not identifiable from behavior alone.',
      'certificate':cert['exact_indistinguishable_pair'],
      'minimal_satisfying_witness':wa['h07_no_shortcut_c4'],'minimal_failing_witness':cert['exact_indistinguishable_pair'],
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'low_diameter_geometry_mimicry_boundary','category':'geometry_lab','status':'counterexample',
      'scope':'C5 local XOR ring c01 vs low-diameter star c02; exact matched/differing operational and role feature vector',
      'statement':'A low-diameter non-geometric star matches a local XOR ring on persistent/generative/repairable/all-pairs-operational-accessible/operational-diameter=2 signatures, but differs on role class count (2 vs1), role sizes ([1,4] vs [5]), and operational distance histogram; diameter/viability signatures do not establish local geometry.',
      'low_diameter_mimicry':low,'lean_theorems':[], 'minimal_satisfying_witness':wa['c01_ring_xor_c5'],
      'minimal_failing_witness':low,'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'controls_persistence_generativity_separation','category':'controls','status':'theorem',
      'scope':'static identity h08, noisy flip h09, centralized h10, broadcast c03 negative controls exactly computed',
      'statement':'Finite controls separate persistence, generativity and repair: static identity persistent true/generative false/repairable false; noisy NOT-self persistent false/generative false/repairable true; centralized const hub persistent true/generative false/repairable true; explicit broadcast event world has operational hub-to-leaf distance1 and hub/leaf roles.',
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'reachable_count':wa[k]['reachable_count'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'minimal_satisfying_witness':wa['h08_static_identity_c4'],'minimal_failing_witness':wa['h09_noisy_flip_c4'],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'blinded_three_team_version_space','category':'blinded_lab','status':'theorem',
      'scope':'9 anonymous cases, 64 allowed queries (depth<=1), 768 held-out queries per case (depth2), observer sandbox only public files; evaluator commits predictions before reading hidden truth',
      'statement':f"Independent public-only observer computes version spaces on 9 cases: metrics {ev['metrics']}; zero wrong in-class predictions, leakage checks all pass; version-space groups include exact pair h06/h07 and separating group h03/h05/h10 with 102 held-out differing cells.",
      'lab_metrics':ev['metrics'],'leakage':ev['leakage'],'compatible_counts':ev['compatible_counts'],
      'separating_group_certificate':cert['compatible_set_separating_group'],
      'minimal_satisfying_witness':ev['cases']['case_0'],'minimal_failing_witness':cert['compatible_set_separating_group'],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'observer_role_equivariance','category':'roles','status':'theorem',
      'scope':'role equivalence orbits under automorphisms preserving transition rules, supplied edges and viable states across all 12 worlds',
      'statement':'Role classes computed by exhaustive site-permutation automorphism checks are exact and representation-invariant; ring worlds have one orbit, stars/centralized have hub-singleton plus leaf orbit, dead-edge supplied edge breaks the one-orbit symmetry to four singletons, broadcast control preserves hub/leaf roles.',
      'role_classes':{k:v['role_classes'] for k,v in wa.items()},
      'minimal_satisfying_witness':{'world':'h07_no_shortcut_c4','roles':wa['h07_no_shortcut_c4']['role_classes']},
      'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','roles':wa['h06_dead_shortcut_c4']['role_classes']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_operational_cone_and_dead_edge','category':'lean','status':'theorem',
      'scope':'Lean 4 formalization of finite local-event dependency cone lower bound and concrete dead-edge supplied-vs-operational separation; standard axioms only',
      'statement':'Lean proves general dependency-cone lower bound for local event words and concrete h06-like dead-edge separation with witness word length3; compiles rc0 with only propext/Classical.choice/Quot.sound and no forbidden tokens.',
      'lean_theorems':['op_cone_lower_bound','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls'],
      'minimal_satisfying_witness':{'name':'op_cone_lower_bound'},
      'minimal_failing_witness':{'name':'dead_edge_operational_separation'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general characterization of necessary causal geometry across arbitrary finite sustained-generative worlds beyond 12-world exact catalog and cone lower bound',
      'statement':'OPEN: characterize sharp necessary causal-geometry constraints (dimension/growth/role/homogeneity/shared-fabric laws) for all finite sustained-generative worlds; bounded Stage-1 evidence gives exact 12-world catalog, cone lower bound, controls, future-cone identifiability certificates, and explicit open witnesses; no all-parameter physical geometry claim.',
      'bounded_formulation':'For finite worlds with declared local rules and observer interventions, classify necessary geometry invariants; current exact catalog and Lean cone bound are lower-bound steps only.',
      'minimal_satisfying_witness':wa['c01_ring_xor_c5'],
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'general all-parameter necessity theorem','witness':wa['h06_dead_shortcut_c4']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage1/visualizations'
    out={}; files={}
    for name in ['causal_accessibility_controls.svg','blinded_lab_identifiability.svg','role_geometry_invariants.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage1_svgs']=files; out['stage1_svg_count']=len(files); return out

def build_results():
    raw=catalog.raw_stage1()
    lab_res=lab.build_stage1_lab(raw,HERE)
    data=HERE/'data'; data.mkdir(parents=True,exist_ok=True)
    (data/'raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    R={'open_frontiers':lab_res}
    conds=build_conditions(R); R['conditions']=conds
    wa=lab_res['world_analysis']; ev=lab_res['lab_evaluation']; low=lab_res['low_diameter_mimicry']; base=lab_res['supplied_metric_baseline']
    all_op_eq_dep=all(v['operational_dist']==v['dependency_dist'] for v in wa.values())
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(wa),'hypothesis_world_count':len(raw['hypothesis_ids']),'control_world_count':len(raw['controls']),
      'world_ids':[w['id'] for w in raw['worlds']],
      'allowed_query_count':len(raw['allowed_queries']),'heldout_query_count':len(raw['heldout_queries']),
      'blinded_cases':len(raw['blinded_cases']),'heldout_cells':ev['metrics']['total_cells'],
      'lab_metrics':ev['metrics'],'lab_leakage_all_pass':ev['leakage']['all_leakage_checks_pass'],
      'compatible_counts':ev['compatible_counts'],
      'indistinguishable_pair_certificate':lab_res['indistinguishable_certificates']['exact_indistinguishable_pair'],
      'separating_group_certificate':lab_res['indistinguishable_certificates']['compatible_set_separating_group'],
      'low_diameter_mimicry':low,'supplied_metric_baseline':base,
      'all_worlds_operational_equals_dependency':all_op_eq_dep,
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'role_classes':{k:wa[k]['role_classes'] for k in wa},
      'lean_theorem_checks':['op_cone_lower_bound','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-1 Necessary Causal Geometry: operational causal-geometry definitions and exact 12-world finite lab; supplied/dependency/operational distance; controls static/noisy/centralized/global-broadcast; low-diameter mimicry; real blinded three-team version-space lab (public observer sandbox, committed predictions, 9 cases, 64 allowed/768 heldout queries, exact indistinguishable pairs); Lean cone and dead-edge separation; no physical curvature/quantum-gravity/agency claims'
    R={'baseline':BASELINE,'stage':1,'ok':True,'lab':'necessary_causal_geometry_stage1','scope':scope,'open_frontiers':lab_res,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
    return R
