"""Stage-9 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[11]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import closure as cl
BASELINE='51d35a5f'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(r):
    fl=r['fixed_library']; rn=r['rational']; st=r['stochastic']; nd=r['nondeterministic']; rp=r['repair_paths']; sg=r['strategy']; au=r['conditions_audit']
    sep=fl['separator']; fam=fl['infinite_family']; trap=rn['trap_chain']; corr=st['corrected_vs_absorbing']; thr=st['threshold_certificate']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'complete_topology_invariant_characterization','category':'fixed_library_async','status':'theorem',
      'scope':'arbitrary finite k, complete topology fixed 8-rule library; relation-level parity/local-table invariant independent of raw flip definitions',
      'statement':'Complete-topology generated relations are exactly relations admitting a nonempty schedule and permitted local flip functions F_i(s_i,totalParity) from the 8-function table with all edges self/single-bit and self-loop iff an enabled site holds; Lean proves iff for arbitrary k (stage9_complete_topology_invariant_characterization).',
      'lean_theorems':['stage9_complete_topology_invariant_characterization'],
      'minimal_satisfying_witness':{'k':2,'rules':[0,0],'schedule':[1,0],'relation':list(cl.async_rows('complete',2,[0,0],[1,0]))},
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'ring topology','witness':sep['ring_rows'],'reason':'k4 ring separator violates complete parity invariant'}})
    add({'id':'ring_topology_local_characterization','category':'fixed_library_async','status':'theorem',
      'scope':'arbitrary finite k>=3 in Lean; k2 checked by exhaustive finite list; fixed 8-rule ring library all nonempty schedules',
      'statement':'Ring-topology generated relations are characterized for arbitrary k>=3 by local 3-cell neighborhood invariance: Stage-2 ring semantics applies ruleEval(r_i,x_i,neighborParity) directly (neighborParity=x_{i-1} xor x_{i+1}); flip edge at site i depends only on (x_i,neighborParity) and its truth table belongs to the ring-permitted 8-function table (including r6=s&&!p truth table [0,0,1,0], not the complete-topology self&&p table), with self-loop/schedule consistency; equivalently local parity-class constancy plus ring allowed table (Lean stage9_ring_topology_local_characterization and stage9_ring_local_parity_invariance). Witness k3 rules[6,0,0] schedule[1,0,0] rows [1,1,4,8,16,32,64,64] has flip table [0,0,1,0], allowed_ring=true, allowed_complete=false.',
      'lean_theorems':['stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance'],
      'counts':fl['relation_counts'],'all_ring_local_parity_invariant':fl['all_ring_local_parity_invariant'],
      'ring_allowed_tables':fl['ring_allowed_tables'],'complete_allowed_tables':fl['complete_allowed_tables'],
      'ring_rule6_k3_rows':fl['ring_rule6_k3_rows'],'ring_rule6_flip_table':fl['ring_rule6_flip_table'],
      'ring_rule6_allowed_ring':fl['ring_rule6_allowed_ring'],'ring_rule6_allowed_complete':fl['ring_rule6_allowed_complete'],
      'k5_sample_checked':fl['k5_sample_checked'],'k5_sample_parity_invariant':fl['k5_sample_parity_invariant'],
      'minimal_satisfying_witness':{'k':3,'rules':[2,2,2],'schedule':[1,1,1],'rows':list(cl.async_rows('ring',3,[2,2,2],[1,1,1]))},
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'k=2 special-neighbor convention outside k>=3 local xor theorem','witness':list(cl.async_rows('ring',2,[2,2],[1,1]))}})
    add({'id':'fixed_library_minimal_separator_and_infinite_witnesses','category':'fixed_library_async','status':'counterexample',
      'scope':'k4 ring-only separator; all-self/const0 family k2..5',
      'statement':'Minimal ring/complete separation is k=4 (k2/k3 equal), separator rules[7,6,0,0] schedule[1,1,0,0] rows derived; complete parity invariant false, ring local invariant true; infinite self/const0 families have actual rows k2..5 with nonloop const0 edges 4/12/32/80.',
      'separator':sep,'infinite_family':fam,
      'minimal_satisfying_witness':{'separator':sep['ring_rows'],'k2_self':fam[0]['self_rows']},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','separator_rows':sep['ring_rows'],'reason':'ring-only relation is not complete-generated'}})
    add({'id':'absorbing_simulator_refutation_word10','category':'corrected_stochastic','status':'counterexample',
      'scope':'corrected raw multi-symbol A/B stochastic gadget; word 10 under enabled_edge_repair; old Stage8 absorbing simulator comparison',
      'statement':'Old absorbing simulator entered stage9 auditor scope limitation; corrected simulator reproduces raw delta for state2 B action0->1. Word10 repair distributions: A {000:1/2,011:1/2}, corrected B {000:3/4,010:1/4} TV1/2; old B {000:3/4,011:1/4} TV1/4.',
      'corrected_vs_absorbing':corr,'lean_theorems':['stage9_corrected_multisymbol_word10_distribution'],
      'minimal_satisfying_witness':{'word':'10','corrected':corr},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','old_B':corr['B_old_absorbing'],'corrected_B':corr['B_corrected'],'reason':'old absorbing model misses raw transition B state2 action0->1'}})
    add({'id':'corrected_multisymbol_stochastic_certificates','category':'corrected_stochastic','status':'theorem',
      'scope':'all words length1..2 over actions {0,1,2} (12 words), three availability policies, A/B; exact Fraction distributions, TV, hitting threshold, support words, repair costs',
      'statement':'Corrected multi-symbol simulator derives all 36 policy/word exact rational trace distributions, TV values, target hitting probabilities, support trace sets and repair costs; word1 repair support same {00,01} hits1/2 vs1/4 support-only fails threshold1/3; words10/20/21/22 corrected B dynamics generate TV1/2/1 etc from raw transitions.',
      'corrected_summary':{'word1_tv':st['certificates']['enabled_edge_repair|1']['tv'],'word1_supports_equal':st['certificates']['enabled_edge_repair|1']['supports_equal'],
        'word1_hitting':{'A':st['certificates']['enabled_edge_repair|1']['hitting_A'],'B':st['certificates']['enabled_edge_repair|1']['hitting_B']},
        'word10':corr,'threshold_certificate':thr,'repair_costs_by_policy_machine':st['repair_costs_by_policy_machine'],
        'policy_missing_action_costs':st['policy_missing_action_costs'],'word_count':len(st['words'])},
      'lean_theorems':['stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs'],
      'minimal_satisfying_witness':st['certificates']['enabled_edge_repair|1'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'partial policy blocked trace cannot reach threshold target in word1/word2','witness':st['certificates']['partial|1']}})
    add({'id':'generalized_stochastic_repair_linear_criterion','category':'generalized_criteria','status':'theorem',
      'scope':'finite rational kernels with target reachability; restricted backward-reachable B linear system; exact harmonic + path certificates',
      'statement':'For finite rational P, let B be states with positive-probability support path to target T; hitting probability is 0 outside B and unique solution of (I-Q_BB)h=b on B\\T with h=1 on T. Trap chain base h0=1/3, h1=0,h2=2/3,h3=1; repaired edge1->3 gives h0=1; threshold2/3 separates; support-only p=1 fails despite support reach.',
      'rational_certificate':trap,'repair_clearing':rn['rational_clearing'],
      'lean_theorems':['stage9_trap_chain_harmonic_certificate'],
      'minimal_satisfying_witness':trap['repaired'],'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','support_only_p1_failure':trap['support_only_threshold_refutation']}})
    add({'id':'naive_full_linear_system_counterexample','category':'generalized_criteria','status':'counterexample',
      'scope':'trap chain 4-state rational kernel; naive solve on all non-target states ignoring support B',
      'statement':'Naive full non-target matrix I-Q is singular with exact determinant 0 (state1 closed trap row zero), so unrestricted linear solve fails despite unique hitting probabilities on reachable-to-target component B={0,2,3}.',
      'naive_full_matrix':trap['naive_full_matrix'],'naive_full_determinant':trap['naive_full_determinant'],'naive_singular':trap['naive_full_singular'],
      'minimal_satisfying_witness':trap['base'],'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','matrix':trap['naive_full_matrix'],'determinant':trap['naive_full_determinant'],'reason':'singular when closed trap state included'}})
    add({'id':'general_nondeterministic_product_bound','category':'generalized_criteria','status':'theorem',
      'scope':'arbitrary n1,n2 finite nondeterministic output machines and arbitrary output type γ (including 2-bit masks/Nat); subset product states <=2^(n1+n2); shortest witness <=2^(n1+n2)-1',
      'statement':'For two n1,n2-state NFAs under union subset transitions and arbitrary decidable-equality-free output type γ (covers 2-bit masks/Nat), trace-inequivalent pairs admit a distinguishing word of length at most 2^(n1+n2)-1; Lean proves finite-type prefix pigeonhole theorem and subset corollary; n=2 exhaustive 324 machines/52,326 pairs max2<15; n=3 pair length4<63.',
      'lean_theorems':['stage9_nondeterministic_product_bound'],
      'n2_study':nd['n2_study'],'n3_first_separating':nd['n3_first_separating'],'formula':nd['general_bound_formula'],
      'minimal_satisfying_witness':nd['n2_study']['max_witness'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'n=1 pairs covered by theorem bound; not enumerated here','witness':{'word':[0,1,0,1],'traces':nd['n3_first_separating']['witness_traces']}}})
    add({'id':'nondeterministic_first_separating_instance_n3','category':'generalized_criteria','status':'counterexample',
      'scope':'explicit n=3 DFA-encoded-as-NFA pair; all shorter words checked',
      'statement':'First state-count separating instance: n=3 pair shortest distinguishing word length4, whereas exhaustive n=2 max is2; witness word [0,1,0,1] traces 00100 vs00101; bound 2^6-1=63.',
      'instance':nd['n3_first_separating'],
      'minimal_satisfying_witness':nd['n3_first_separating']['witness_traces'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':nd['n3_first_separating']['witness_traces'],'reason':'distinguishes at length4>n2 max2'}})
    add({'id':'general_zero_one_repair_path_criterion','category':'generalized_criteria','status':'theorem',
      'scope':'finite directed availability graphs with 0/1 unavailable-edge costs; Dijkstra/dual potential certificate; corrected gadget and greedy counterexample',
      'statement':'Minimum unavailable-edge repair cost equals shortest 0/1 path cost. Lean proves potential lower bound (pot(u)<=c+pot(v), pot(target)=0 => any valid path cost>=pot(start)) and exact optimum theorem stage9_potential_path_exact_optimum: any valid path attaining pot(start) is optimal. Greedy edge-count counterexample minimal3 states direct unavailable cost1 vs length2 cost0; corrected gadget A/B partial min repairs1; pair missing-action costs 1/2/1.',
      'repair_graphs':rp,'lean_theorems':['stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness'],
      'minimal_satisfying_witness':rp['greedy_counterexample'],
      'minimal_failing_witness_type':'true_counterexample',
      'minimal_failing_witness':{'kind':'true_counterexample','greedy_shortest_edge_path':'direct action0 cost1 vs path [1,0] cost0','witness':rp['greedy_counterexample']}})
    add({'id':'policy_attainment_arbitrary_loss','category':'strategy_policy','status':'theorem',
      'scope':'arbitrary finite horizon H, Nat state actions list, terminal stopCost, branch-weight denominator D; labeled DAG policy tree evaluator',
      'statement':'Lean defines finite policy tree evaluator and proves every Bellman optimum is attained by a valid policy tree (stage9_policy_tree_attained) and every valid tree cost >= BellmanV8; thus arbitrary finite-horizon scalar loss weights have an exact optimal policy object. Python full-trace H1 loss(10,5) policy tree value 7/2 with q1,e1/4,a0 verified equal DP.',
      'policy_attainment_object':sg['policy_attainment_object'],'scalar_dp':sg['scalar_dp'],'loss_sweep':sg['loss_sweep'],
      'lean_theorems':['stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal'],
      'minimal_satisfying_witness':sg['policy_attainment_object'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','suboptimal_policy':'abstain H1 scalar5 > optimal7/2','witness':{'scalar_cost':'5','optimal':'7/2'}}})
    add({'id':'full_trace_pareto_bounded_open','category':'strategy_policy','status':'open',
      'scope':'exact finite two-outcome BSC H2 Pareto frontier and final-output final-blind H2 frontier; arbitrary horizon/policy full-trace Pareto open',
      'statement':'Exact two-outcome full-trace BSC H2 Pareto frontier has 7 unique points and final-output final-blind H2 frontier 23 points; arbitrary-horizon arbitrary-loss full-trace Pareto characterization remains open (policy-attainment theorem gives scalarized existence but not all Pareto extreme points).',
      'pareto_frontier_full_trace_two_outcome_H2':sg['pareto_frontier_full_trace_two_outcome_H2'],
      'pareto_frontier_final_output_final_blind_H2':sg['pareto_frontier_final_output_final_blind_H2'],
      'open_formulation':sg['pareto_open_formulation'],
      'minimal_satisfying_witness':sg['pareto_frontier_full_trace_two_outcome_H2'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'infinite-horizon arbitrary-loss frontier beyond finite H2 instances','witness':sg['pareto_frontier_full_trace_two_outcome_H2'][-1]}})
    add({'id':'noncandidate_query_bounded_open','category':'strategy_policy','status':'open',
      'scope':'repeating word family w_t=100(00111)^t; caps odd t=1..13 exact Bayes errors; no finite minimizer at infimum0',
      'statement':'Bound cap formulation: for cap odd t in 1..13, exact Bayes error decreases strictly to 407521/16777216 at t=13; no finite word attains infimum0 (Stage8 family) and general non-candidate optimizer remains open. Minimal witnesses t=1 error1/4 and t=13 error407521/16777216.',
      'caps':sg['noncandidate_caps'],'open_formulation':sg['noncandidate_open_formulation'],
      'minimal_satisfying_witness':sg['noncandidate_caps'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','t1':sg['noncandidate_caps'][0],'t13':sg['noncandidate_caps'][-1]}})
    add({'id':'conditions_table_scope_audit','category':'audit','status':'theorem',
      'scope':'all 16 Stage8 conditions audited; every minimal_failing_witness typed true_counterexample or scope_demarcation_boundary',
      'statement':f'All 16 Stage8 conditions have an audited minimal_failing_witness type and witness: {au["true_counterexample_count"]} true_counterexample and {au["scope_demarcation_boundary_count"]} scope_demarcation_boundary, {au["untyped_count"]} untyped; theorem-scope boundary comparisons (e.g. suboptimal abstention scalar) are typed boundary, not counterexample; typings and witnesses recomputed/verified and covered by tamper probes.',
      'audit':au,
      'lean_theorems':['stage9_conditions_audit_witness'],
      'minimal_satisfying_witness':au['audit_rows'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':[r for r in au['audit_rows'] if r['minimal_failing_witness_type']=='true_counterexample'][0]}})
    return conds

def visual_metadata():
    base=Path(__file__).resolve().parents[11]/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/visualizations'
    out={}; files={}
    for name in ['fixed_ring_invariants.svg','corrected_simulator_multisymbol.svg','generalized_criteria_certificates.svg','policy_attainment_pareto_caps.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(mm.group(1)) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage9_svgs']=files; out['stage9_svg_count']=len(files); return out

def build_results():
    raw=cl.raw_stage9(); R={'fixed_library':cl.fixed_library_closure(raw),'rational':cl.rational_closure(raw),
      'stochastic':cl.stochastic_closure(raw),'nondeterministic':cl.nondet_closure(raw),
      'repair_paths':cl.repair_graph_closure(raw),'strategy':cl.strategy_closure(raw)}
    R['conditions_audit']=cl.conditions_audit_closure(raw,R)
    data=Path(__file__).resolve().parent/'data'; (data/'stage9_raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    conds=build_conditions(R); cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    fl=R['fixed_library']; rn=R['rational']; st=R['stochastic']; nd=R['nondeterministic']; rp=R['repair_paths']; sg=R['strategy']; au=R['conditions_audit']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'fixed_library_relation_counts':fl['relation_counts'],'fixed_library_ring_only_k4':fl['ring_only_k4'],
      'fixed_library_k4_intersection':fl['k4_intersection'],'fixed_library_separator_rows':fl['separator']['ring_rows'],
      'fixed_library_separator_complete_invariant_holds':fl['separator']['complete_parity_invariant_holds'],
      'fixed_library_separator_ring_invariant_holds':fl['separator']['ring_local_invariant_holds'],
      'fixed_library_all_ring_invariant':fl['all_ring_local_parity_invariant'],'fixed_library_all_complete_invariant':fl['all_complete_parity_invariant'],
      'fixed_library_infinite_family_edges':{str(x['k']):x['const0_nonloop_edges'] for x in fl['infinite_family']},
      'fixed_library_k5_sample_checked':fl['k5_sample_checked'],'fixed_library_k5_parity_ok':fl['k5_sample_parity_invariant'],
      'fixed_library_ring_allowed_tables':fl['ring_allowed_tables'],'fixed_library_complete_allowed_tables':fl['complete_allowed_tables'],
      'fixed_library_ring_rule6_k3_rows':fl['ring_rule6_k3_rows'],'fixed_library_ring_rule6_flip_table':fl['ring_rule6_flip_table'],
      'fixed_library_ring_rule6_allowed_ring':fl['ring_rule6_allowed_ring'],'fixed_library_ring_rule6_allowed_complete':fl['ring_rule6_allowed_complete'],
      'rational_clearing_D':rn['rational_clearing']['D'],'rational_clearing_L':rn['rational_clearing']['L'],
      'rational_clearing_cleared':rn['rational_clearing']['cleared'],'rational_clearing_normalized':rn['rational_clearing']['normalized'],
      'rational_trap_h':rn['trap_chain']['base']['h'],'rational_trap_repaired_h':rn['trap_chain']['repaired']['h'],
      'rational_naive_det':rn['trap_chain']['naive_full_determinant'],'rational_naive_singular':rn['trap_chain']['naive_full_singular'],
      'rational_repair_threshold_certificate':rn['trap_chain']['repair_threshold_certificate'],
      'rational_support_only_p1_failure':rn['trap_chain']['support_only_threshold_refutation'],
      'corrected_word10':st['corrected_vs_absorbing'],
      'corrected_threshold_certificate':st['threshold_certificate'],
      'corrected_policy_missing_action_costs':st['policy_missing_action_costs'],
      'corrected_repair_cost_summary':{pol:{m:st['repair_costs_by_policy_machine'][pol][m]['min_repairs'] for m in ('A','B')} for pol in st['repair_costs_by_policy_machine']},
      'corrected_trace_certificate_count':len(st['certificates']),
      'nd_n2':nd['n2_study'],'nd_n3_shortest_length':nd['n3_first_separating']['shortest_length'],
      'nd_n3_witness_word':nd['n3_first_separating']['witness_word'],'nd_n3_witness_traces':nd['n3_first_separating']['witness_traces'],
      'nd_n3_bound':nd['n3_first_separating']['subset_product_bound'],'nd_n3_partition_bound':nd['n3_first_separating']['witness_length_bound'],
      'repair_greedy':rp['greedy_counterexample'],'repair_gadget_A_partial':rp['gadget_A_partial'],'repair_gadget_B_partial':rp['gadget_B_partial'],
      'policy_attainment':sg['policy_attainment_object'],'strategy_scalar_dp_count':len(sg['scalar_dp']),
      'strategy_scalar_dp_all_verified':all(x['policy_verified_equal_dp'] for x in sg['scalar_dp']),
      'strategy_loss_sweep_all_verified':all(x['policy_verified_equal_dp'] for x in sg['loss_sweep']),
      'pareto_full_trace_two_outcome_H2':sg['pareto_frontier_full_trace_two_outcome_H2'],
      'pareto_final_output_H2_count':len(sg['pareto_frontier_final_output_final_blind_H2']),
      'noncandidate_caps':sg['noncandidate_caps'],
      'conditions_audit_summary':{k:au[k] for k in ('condition_count','true_counterexample_count','scope_demarcation_boundary_count','untyped_count','all_typed')},
      'conditions_audit_types':{row['stage8_id']:row['minimal_failing_witness_type'] for row in au['audit_rows']},
      'lean_theorem_checks':['stage9_complete_topology_invariant_characterization','stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance','stage9_separator_invariant_witness','stage9_infinite_family_witness','stage9_ring_rule6_semantics_witness','stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs','stage9_trap_chain_harmonic_certificate','stage9_nondeterministic_product_bound','stage9_nondeterministic_n3_separating_witness','stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness','stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal','stage9_conditions_audit_witness'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    return {'baseline':BASELINE,'stage':9,'ok':True,'lab':'sustained_organization_stage9',
      'scope':'Stage-9 closure: ring-topology arbitrary-k local characterization and complete-topology relation invariant independent of flip definitions; corrected multi-symbol stochastic simulator and derived traces/TV/threshold/repair costs; generalized rational restricted-reachability linear criterion with singular naive counterexample; arbitrary-n nondeterministic subset-product bound with n3 first separating instance; general 0/1 repair path potential criterion; policy-tree attainment for arbitrary finite-horizon scalar loss; bounded full-trace Pareto and non-candidate query formulations; Stage8 conditions scope-typing audit; no physics/agency claims',
      'open_frontiers':R,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
