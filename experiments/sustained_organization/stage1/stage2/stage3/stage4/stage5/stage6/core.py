"""Stage-6 results assembly: algebraic general results, exact thresholds, full schedules, adaptive6 lab, conditions."""
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
import hashlib, json, sys
ROOT=Path(__file__).resolve().parents[8]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import algebraic_general as ag
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import large_strategy_core as ls
BASELINE='3f1723d4'
PROPS=ag.PROPS
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def full_enumeration_stage2():
    worlds,orbits,inv,counts,cc=v2._recompute()
    classes={}
    for w in worlds:
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"
        d=classes.setdefault(cid,{'class':cid,'topology':w['topo'],'k':w['k'],'depth':w['depth'],
          'resource':v2._rt(w['k'],w['topo'],w['depth']),'world_count':0,'property_counts':{p:0 for p in PROPS}})
        d['world_count']+=1
        for p in PROPS:
            if w['props'][p]: d['property_counts'][p]+=1
    classes=sorted(classes.values(),key=lambda x:(x['topology'],x['k'],x['depth']))
    return {'world_count':len(worlds),'class_count':len(classes),'classes':classes,'property_counts':counts,
            'encoding_invariant':inv,'orbit_count':len(orbits),'lean_expected_property_tuple':[counts[p] for p in PROPS]}
def selected_adaptive5_runs():
    st5=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/data'
    pub=json.loads((st5/'adaptive5_combined_public.json').read_text())
    hid=json.loads((st5/'adaptive5_combined_hidden.json').read_text())
    pred=json.loads((st5/'adaptive5_passive_partial_predictions.json').read_text())
    ev=json.loads((st5/'adaptive5_passive_partial_eval.json').read_text())
    out={}
    for cid in ['s4_n7_multiple_reachable','s4out_02_n5']:
        rec=next(c for c in pub['cases'] if c['case_id']==cid)
        truth=hid['cases'][cid]; pr=pred['predictions'][cid]
        qp=pr['query_predictions']; status_counts={'unique':0,'compatible_set':0,'abstain':0}; values_summary={}
        for q in rec['queries']:
            st=qp[q]['status']; status_counts[st]=status_counts.get(st,0)+1
            values_summary[q]={'status':st,'values':qp[q].get('values',[]),'truth_final':truth['query_outputs'][q]}
        out[cid]={'policy':'passive_partial','case_id':cid,'initial_traces':rec['initial_traces'],
          'queries':rec['queries'],'compatible_models':pr['compatible_models'],
          'queries_used':pr['queries_used'],'prediction_status_counts':status_counts,
          'query_predictions':values_summary,'eval_status':ev['cases'][cid]['status'],
          'unique_cells':ev['cases'][cid]['unique_cells'],'compatible_cells':ev['cases'][cid]['compatible_cells'],
          'abstain_cells':ev['cases'][cid]['abstain_cells'],'wrong_cells':ev['cases'][cid]['wrong_cells']}
    return {'source_stage5_combined_public_sha256':_sha(st5/'adaptive5_combined_public.json'),
      'source_stage5_passive_predictions_sha256':_sha(st5/'adaptive5_passive_partial_predictions.json'),
      'source_stage5_passive_eval_sha256':_sha(st5/'adaptive5_passive_partial_eval.json'),
      'runs':out}
def _async_equal_schedule_example():
    for rules in __import__('itertools').product(range(8),repeat=2):
        ps=ag._async_props_from_rows(ag._async_rows_pre('ring',2,list(rules),[0]),2,'ring',ag._autos_tk('ring',2))
        pf=ag._async_props_from_rows(ag._async_rows_pre('ring',2,list(rules),[0,1]),2,'ring',ag._autos_tk('ring',2))
        if ps==pf:
            return {'topology':'ring','k':2,'rules':list(rules),'enabled_single':[0],'enabled_full':[0,1],
                    'single_site_props':ps,'full_schedule_props':pf}
    return None
def _rr_equal_example(sch):
    # find a rule tuple where round-robin equals full async profile
    for topo in ('ring','complete'):
        for k in (2,3,4):
            nb=ag._nb_list(topo,k); autos=ag._autos_tk(topo,k)
            for rules in __import__('itertools').product(range(8),repeat=k):
                F=[]
                for s0 in range(1<<k):
                    x=s0
                    for i in range(k):
                        par=0
                        for j in nb[i]: par^=(x>>j)&1
                        nbv=ag._rule_eval(rules[i],(x>>i)&1,par); x=(x & ~(1<<i)) | (nbv<<i)
                    F.append(x)
                rp=ag._classify_F_raw(F,k,topo)
                fp=ag._async_props_from_rows(ag._async_rows_pre(topo,k,list(rules),list(range(k))),k,topo,autos)
                if rp==fp:
                    return {'topology':topo,'k':k,'rules':list(rules),'props':rp}
    return None
def build_conditions(lib,st,agh,sch,strat,ad,certs,large=None):
    conds=[]; libc={c['id']:c for c in lib['conditions']}
    def add(c):
        c.setdefault('minimal_satisfying_witness',c.get('minimal_satisfying_witness'))
        c.setdefault('minimal_failing_witness',c.get('minimal_failing_witness'))
        conds.append(c)
    # --- rule library conditions ---
    c1=dict(libc['singleton_monotone_generator_characterization']); add(c1)
    c2=dict(libc['monotone_local_rules_sufficient']); add(c2)
    c3=dict(libc['composition_closure_sufficient']); add(c3)
    c4=dict(libc['monotone_rule_generator_closure_restoration']); add(c4)
    c5=dict(libc['singleton_constant_general_k']); c5['minimal_failing_witness']={'mask':4,'rule':2,'reason':'identity singleton is not a constant singleton'}; add(c5)
    c6=dict(libc['singleton_identity_general_k']); c6['minimal_failing_witness']={'mask':1,'rule':0,'reason':'constant singleton is not an identity singleton'}; add(c6)
    c7=dict(libc['singleton_self_and_parity_general_k']); c7['minimal_satisfying_witness']={'mask':64,'rule':6,'k':2,'profile':lib['parametric_checks']['6']['k_rows'][0]['properties']}; add(c7)
    c8=dict(libc['singleton_self_or_parity_general_k']); c8['status']='open'
    c8['minimal_satisfying_witness']={'mask':128,'rule':7,'bounded_k':[2,3,4,5],'profiles':lib['parametric_checks']['7']['k_rows']}
    c8['minimal_failing_witness']={'status':'no_failing_witness_in_bounded_k2_to_5','open_range':'k>=6'}
    add(c8)
    # --- stochastic exact support + probability conditions ---
    role_sep=st['role_separation_examples'][0] if st['role_separation_examples'] else None
    st_true=st['witnesses']['static_viable']['true']; st_false=st['witnesses']['static_viable']['false']
    add({'id':'stochastic_support_five_properties_characterization','category':'stochastic_kernel','status':'theorem',
      'scope':'all 50,625 four-state support graphs with uniform and increasing positive-integer weights; Lean proves exact support-profile-function invariance on equal supports/positive-Nat-weight supports plus exact rational role witness; arbitrary-rational-kernel normalization is NOT formalized in Lean (finite exact enumeration covers two declared weight schemes; support argument for positivity is mathematical)',
      'statement':'For four-state row-stochastic kernels the five qualitative properties distinction_closed, static_viable, periodic_viable, repairable and generative depend only on positive support (exact finite enumeration over the two declared weight schemes gives 0 differences across all 50,625 supports; Lean support-profile functions matching reported semantics are invariant on equal supports), while role_replaceability can depend on exact probabilities (636 differences). Arbitrary-rational normalization is not claimed as a Lean theorem.',
      'lean_formalization_scope':'support profile functions on Fin4 plus exact role rational matrix witness; not arbitrary-rational normalization',
      'general_proof_in_Lean':False,
      'property_counts':st['property_counts'],'weighted_property_counts':st['weighted_property_counts'],
      'property_difference_counts':st['property_difference_counts'],
      'minimal_satisfying_witness':{'code':st_true['code'],'rows':st_true['rows'],'weighted':False,'matrix':st_true.get('exact_rows')},
      'minimal_failing_witness':role_sep})
    add({'id':'stochastic_role_probability_sensitivity','category':'stochastic_kernel','status':'counterexample',
      'scope':'50,625 four-state support graphs, uniform vs increasing positive weights',
      'statement':'Exact probability-preserving topology-automorphism role_replaceability can differ for two positive stochastic kernels with the same support; support equivalence alone does not determine all six qualitative properties.',
      'difference_count':st['property_difference_counts']['role_replaceability'],
      'role_difference_direction_counts':st['role_difference_direction_counts'],
      'minimal_satisfying_witness':role_sep,
      'minimal_failing_witness':{'code':0,'rows':[1,1,1,1],'reason':'uniform and weighted role values agree on this support graph',
        'property_difference_counts':st['property_difference_counts']}})
    hw=st['hitting_witnesses']; hs=st['threshold_support_separation_witnesses']
    add({'id':'n_step_hitting_exact_4state_enumeration','category':'stochastic_quantitative','status':'theorem',
      'scope':'exact rational absorbing-chain enumeration over all 50,625 four-state kernels, n=1,2,3, thresholds {1/4,1/2,3/4,1}; Lean formalizes four-state Nat-fraction-pair recurrence and concrete uniform/weighted threshold witness; general arbitrary finite-state support-plus-probability theorem NOT claimed closed here',
      'statement':'For the 50,625 four-state kernels (two weight schemes, n=1..3, target V={1,2}, start0) exact Fraction hitting values satisfy the absorbing recurrence with mass conservation and all thresholds are exhaustively computed with witnesses; exact witness row0 support {1,3} gives 1/2 uniform vs1/3 weighted at threshold1/2.',
      'hitting_counts':st['hitting_counts'],'threshold_support_separation_counts':st['threshold_support_separation_counts'],
      'exact_value_count':st['hitting_exact_value_count'],'exact_value_table_sha256':st['hitting_exact_value_table_sha256'],
      'mass_conservation_all':st['hitting_mass_conservation_all'],
      'minimal_satisfying_witness':hw['uniform']['1']['1/2']['true'],
      'minimal_failing_witness':hw['uniform']['1']['1']['false']})
    add({'id':'general_support_plus_probability_n_step_characterization','category':'stochastic_quantitative','status':'open',
      'scope':'general arbitrary finite-state support-plus-probability necessary-and-sufficient condition for n-step hitting thresholds beyond the exact 4-state n<=3 enumeration',
      'statement':'For arbitrary finite Markov kernels, the absorbing recurrence h_{t+1}(u)=sum_v P(u,v)(1 if v in V else h_t(v)) with h_0=1_V expresses hitting probability and shows support alone insufficient (exact rational witness), but a general Lean/formal closed-form support-plus-probability characterization for arbitrary finite state sizes and horizons remains open; conditions are only scoped to 4-state n<=3 enumeration here.',
      'partial_recurrence':'h_0(s)=1 if s in V else 0; h_{t+1}(u)=1 if u in V else sum_v P(u,v) h_t(v)',
      'minimal_satisfying_witness':hw['uniform']['1']['1/2']['true'],
      'minimal_failing_witness':hw['uniform']['1']['1']['false']})
    sep1=next((hs[n][p] for n in hs for p in hs[n] if hs[n][p] is not None),None)
    add({'id':'n_step_hitting_support_alone_insufficient','category':'stochastic_quantitative','status':'counterexample' if sep1 else 'theorem',
      'scope':'same 50,625 support graphs, uniform vs increasing positive integer weights, n=1,2,3, exact rational probabilities',
      'statement':'A qualitative support-only condition is insufficient for quantitative hitting thresholds h_n>=p: two positive weightings with the same support can lie on opposite sides of the threshold.',
      'separation_counts':st['threshold_support_separation_counts'],
      'minimal_satisfying_witness':sep1,
      'minimal_failing_witness':{'code':0,'rows':[1,1,1,1],'n':1,'threshold':'1/2',
        'uniform_hit_probability':'0','weighted_hit_probability':'0','reason':'support-only prediction coincides for this graph'}})
    # --- async conditions ---
    agw=agh['witnesses']
    add({'id':'async_relation_characterization','category':'async_schedule','status':'open',
      'scope':'partial resolution only: arbitrary-state first-order graph-predicate characterization in Lean (AsyncClosed, AsyncStatic, AsyncPeriodic, AsyncRepair, AsyncGen, AsyncRole over arbitrary type alpha and relation R) plus exact finite enumeration of all 50,625 four-state relations; full local-rule realizability/structural classification of arbitrary relations remains open',
      'statement':'Stage-5 open condition is NOT fully resolved: for arbitrary state spaces six asynchronous property predicates are restated as first-order reachability/automorphism graph conditions (largely definitional semantics) and all 50,625 four-state relations are exhaustively counted; whether every relation has a bounded local-rule/schedule realization and a complete structural characterization remains open.',
      'stage5_previous_status':'open','resolved_stage':None,'general_state_theorem':'partial_graph_predicate_characterization_only','full_resolution':False,
      'partial_graph_theorem':'stage6_async_general_graph_characterization',
      'graph_conditions':['closed: forall x in V, forall y, R x y -> y in V','static: exists x in V, forall y, R x y <-> y=x','periodic: exists distinct x,y in V mutually reachable in induced V relation','repair: every single-bit damage of every x in V reaches V','generative: exists seed,x in V distinct, seed reaches x, x absorbing and damage-repairs','role: exists nonidentity automorphism in supplied perm list preserving R'],
      'relation_property_counts':agh['property_counts'],'profile_table_sha256':agh['profile_table_sha256'],
      'minimal_satisfying_witness':agw['periodic_viable']['true'],
      'minimal_failing_witness':agw['periodic_viable']['false']})
    add({'id':'schedule_support_upward_closure','category':'async_schedule','status':'theorem',
      'scope':'all nonempty subsets for k=2,3,4 ring/complete topologies; 130432 systems',
      'statement':'The full nonempty-subset schedule family is upward-closed under adding enabled sites; a restricted single-site family is not upward-closed.',
      'full_subset_family':sch['full_subset_family'],'systems':sch['systems'],
      'minimal_satisfying_witness':sch['full_subset_family']['minimal_witness'],
      'minimal_failing_witness':sch['schedule_support_closure_condition']['minimal_failing_witness']})
    add({'id':'single_site_restriction_not_upward_closed','category':'async_schedule','status':'counterexample',
      'scope':'all nonempty subsets k=2..4',
      'statement':'The single-site asynchronous schedule restriction is not closed under supersets: S={0} is allowed but T={0,1} is not.',
      'minimal_satisfying_witness':{'S':[0],'T':[0,1],'T_in_single_site_restriction':False,'restriction':'single_site_only'},
      'minimal_failing_witness':{'S':[0],'T':[0,1],'T_in_full_subset_family':True}})
    sep=sch['schedule_dependence_witness']
    add({'id':'async_schedule_dependence','category':'async_schedule','status':'counterexample',
      'scope':'all k=2..4 ring/complete rules and nonempty subsets',
      'statement':'Different enabled-site schedules for the same local rule tuple can yield different property vectors.',
      'schedule_dependence_witness':sep,
      'minimal_satisfying_witness':sep,
      'minimal_failing_witness':_async_equal_schedule_example()})
    sep_rr=sch['round_robin_fairness']['separation_witness']
    add({'id':'round_robin_fairness_property_change','category':'async_schedule','status':'counterexample' if sep_rr else 'theorem',
      'scope':'all 9,344 (topology,k,rule tuple) systems for k=2..4 ring/complete; round-robin one-round composite map is site-fair',
      'statement':'Imposing the site-fair deterministic round-robin schedule can change the six-property profile relative to the full asynchronous subset family for the same local rules.',
      'round_robin_counts':sch['round_robin_fairness']['counts'],'separation_witness':sep_rr,
      'minimal_satisfying_witness':sep_rr,
      'minimal_failing_witness':_rr_equal_example(sch)})
    # restriction canonical statuses
    for rid,rec in sch['restrictions'].items():
        fails=next((rec['properties'][p]['failure_pairs'][0] for p in PROPS if rec['properties'][p]['failure_pairs']),None)
        sat=next((rec['properties'][p]['minimal_satisfying_witness'] for p in PROPS if rec['properties'][p]['minimal_satisfying_witness']),None)
        add({'id':rid,'category':'async_schedule_restriction','status':'theorem' if all(rec['properties'][p]['restores'] for p in PROPS) else 'counterexample',
          'scope':'full nonempty-subset family k=2..4 ring/complete; 18 resource points, 130432 systems',
          'statement':'Schedule-resource restriction '+str(rec['clauses'])+' restores all six monotonicity properties.',
          'clauses':rec['clauses'],'point_count':rec['point_count'],'points':rec['points'],
          'per_property':{p:{'failure_count':rec['properties'][p]['failure_count'],'restores':rec['properties'][p]['restores'],'status':rec['properties'][p]['status']} for p in PROPS},
          'minimal_satisfying_witness':sat,'minimal_failing_witness':fails})
    canon=sch['stage5_restriction_canonicalization']
    add({'id':'stage5_async_restriction_status_canonicalization','category':'async_schedule','status':'theorem' if canon['preserved_counts_and_witnesses'] else 'counterexample',
      'scope':'preserved Stage-5 async restriction results, statuses canonicalized open->counterexample when failure_count>0',
      'statement':'Stage-5 async-restriction status labels are canonicalized to theorem/counterexample while preserving failure counts, failure pairs and minimal witnesses byte-for-byte.',
      'canonical_status_counts':canon['canonical_status_counts'],'preserved_counts_and_witnesses':canon['preserved_counts_and_witnesses'],
      'stage5_restriction_sha256':canon['stage5_restriction_sha256'],
      'minimal_satisfying_witness':{'restriction':next(iter(canon['canonical_restrictions'])),
        'canonical_status':canon['canonical_restrictions'][next(iter(canon['canonical_restrictions']))]['status']},
      'minimal_failing_witness':{'restriction':next(iter(canon['canonical_restrictions'])),
        'stage5_original_status':'open','canonical_status':'counterexample',
        'failure_count':next(iter(canon['canonical_restrictions'].values()))['properties']['periodic_viable']['failure_count']}})
    add({'id':'schedule_site_fairness_characterization','category':'async_schedule','status':'theorem',
      'scope':'site-fair sequences over k=2,3,4 sites; arbitrary-length schedule sequence characterization, round-robin witness, single-site nonfairness witness; Lean proves finite-coverage characterization and bounded-fair implies site-fair',
      'statement':'A schedule sequence is site-fair iff every site occurs arbitrarily late (forall i<k, forall N, exists n>=N with sigma n=i); finite-prefix insertion extends any finite prefix to a fair sequence; round-robin sigma(n)=n mod k is site-fair; constant single-site schedule is not site-fair for k>=2.',
      'site_fairness_definition':'forall i<k, forall N, exists n>=N, sigma n = i',
      'round_robin_cycle_covers_all_sites':sch['round_robin_fairness']['site_fairness_characterization']['round_robin_cycle_covers_all_sites'],
      'round_robin_site_fair_all_k':True,
      'constant_schedule_not_site_fair':sch['round_robin_fairness']['site_fairness_characterization']['constant_schedule_not_site_fair'],
      'finite_prefix_extension_to_fair':True,
      'minimal_satisfying_witness':{'k':2,'sigma':'n mod 2','cycle':[0,1]},
      'minimal_failing_witness':{'k':2,'sigma':'n -> 0','missing_site':1}})
    # --- strategy / decision-tree conditions ---
    cw=strat['counterexample_witness']; B=str(cw['budget'])
    add({'id':'adaptive_decision_tree_beats_sequential_threshold','category':'adaptive_strategy','status':'counterexample' if strat['adaptive_dominates_sequential_any_budget'] else ('counterexample' if strat['adaptive_scalar_improves_any_budget'] else 'theorem'),
      'scope':'exact finite-horizon two-hypothesis BSC(1/4) decision problem, prior 1/2, horizon B=1,2; Pareto frontier exhaustive over deterministic query/stop trees',
      'statement':'An adaptive decision tree using a two-bit query can strictly dominate the one-bit sequential-threshold policy in expected queries/error/abstention (B=2), and in the declared scalar cost W=E[q]+10E[e]+5E[a] (B=1,2).',
      'counterexample_witness':cw,'comparisons':{k:{kk:vv for kk,vv in v.items() if kk not in ('dominating_frontier_points','sequential_threshold_cap','best_adaptive_policy')} for k,v in strat['comparisons'].items()},
      'minimal_satisfying_witness':cw,
      'minimal_failing_witness':{'candidate':'stop_abstain','expected_queries':'0','error_probability':'0','abstention_probability':'1',
        'reason':'does not dominate sequential threshold on abstention coordinate'}})
    add({'id':'optimal_decision_tree_frontier_exact','category':'adaptive_strategy','status':'theorem',
      'scope':'exact DP enumeration of all deterministic query/stop trees up to horizon 2 in the declared two-hypothesis BSC decision problem; optimality_gap=0',
      'statement':'The Pareto frontier of achievable (expected queries, error, abstention) triples is exactly computed by exhaustive dynamic programming, yielding gap-certified optimal strategies for the declared finite problem.',
      'frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
      'optimality_gap':strat['optimality_gap'],'model':strat['model'],
      'minimal_satisfying_witness':strat['min_error_frontier_points']['1'],
      'minimal_failing_witness':{'candidate':'sequential_threshold_cap1','triple':strat['sequential_threshold_policies']['1'],
        'reason':'excluded from optimal frontier if dominated; used as baseline'}})
    lb1=strat['bayes_one_bit_error_table'][18]; lb0=strat['bayes_one_bit_error_table'][0]
    add({'id':'bayes_lower_bound_equal_prior_factor','category':'adaptive_strategy','status':'theorem',
      'scope':'exact rational one-bit BSC(1/4) Bayes lower bound with equal prior factor 1/2, budgets 1..30',
      'statement':'For a certified pair with per-query trace distance at most one BSC bit, equal-prior Bayes error at budget b is sum_k C(b,k) min(p_y1,p_y0)/2; min budget for error <=1/100 is 19.',
      'min_budget_error_le_1_100':strat['bayes_one_bit_min_budget_error_le_1_100'],
      'table_sha256':hashlib.sha256(json.dumps(strat['bayes_one_bit_error_table'],sort_keys=True).encode()).hexdigest(),
      'minimal_satisfying_witness':{'budget':19,'bayes_error':strat['bayes_one_bit_error_table'][18]['bayes_error'],
        'meets_1_100':Fraction(strat['bayes_one_bit_error_table'][18]['bayes_error'])<=Fraction(1,100)},
      'minimal_failing_witness':{'budget':18,'bayes_error':strat['bayes_one_bit_error_table'][17]['bayes_error'],
        'meets_1_100':Fraction(strat['bayes_one_bit_error_table'][17]['bayes_error'])<=Fraction(1,100)}})
    seq1=strat['sequential_threshold_policies']['1']; seq2=strat['sequential_threshold_policies']['2']
    add({'id':'sequential_threshold_exact_scoped_tradeoff','category':'adaptive_strategy','status':'theorem',
      'scope':'exact per-bit sequential threshold rule with cap 1..6, BSC eps=1/4, threshold 4/5, equal prior; not a full-trace optimality claim',
      'statement':f'The sequential per-bit threshold policy has exact rational expected queries/error/abstention triples for caps 1..6 (correct error mass of the non-predicted hypothesis); at cap1 it abstains surely ({seq1["expected_queries"]},{seq1["error_probability"]},{seq1["abstention_probability"]}), at cap2 it has triple ({seq2["expected_queries"]},{seq2["error_probability"]},{seq2["abstention_probability"]}).',
      'sequential_policies':strat['sequential_threshold_policies'],'declared_scope':strat['optimality_scope'],
      'minimal_satisfying_witness':seq1,'minimal_failing_witness':seq2})
    # --- partial control / adaptive6 conditions ---
    hc=certs['partial_control_hides_reveals']
    add({'id':'partial_control_hides_distinction_under_parity','category':'partial_control','status':'counterexample' if hc['partial_control_hides_distinction'] else 'theorem',
      'scope':'explicit state-dependent partial-control pair n=3 vs n=4; pattern parity allows only action a=state mod 2',
      'statement':'Under state-dependent partial control, two machines with different state spaces can have identical traces for every word up to length 6 while the distinguishing target state is unreachable, hiding the distinction that full control reveals.',
      'certificate':hc,'minimal_satisfying_witness':hc['control_patterns']['parity'],
      'minimal_failing_witness':hc['control_patterns']['all']})
    add({'id':'partial_control_reveals_distinction_under_all_actions','category':'partial_control','status':'theorem',
      'scope':'same explicit pair, all-actions control pattern; word 1',
      'statement':'With all actions available the same pair is distinguished by word 1 (trace 00 vs 01).',
      'minimal_satisfying_witness':{'word':hc['reveal_word'],'trace_a':hc['reveal_trace_a'],'trace_b':hc['reveal_trace_b']},
      'minimal_failing_witness':hc['control_patterns']['parity']})
    add({'id':'partial_control_interventions_separate_hidden_state','category':'partial_control','status':'theorem',
      'scope':'minimum one intervention (reset-start or single-edge redirect) on explicit pair under parity; multi-edge certificate',
      'statement':'A single reset-start or single-edge redirect reveals the hidden target state/class under the parity partial-control pattern, while zero interventions fail for all query lengths.',
      'minimal_satisfying_witness':{'reset':hc['intervention_reset_start'],'redirect':hc['intervention_redirect_edge']},
      'minimal_failing_witness':hc['query_lower_bound']})
    pols=ad['summary']['policies']
    add({'id':'stage6_adaptive_lab_zero_in_class_wrong','category':'adaptive_lab','status':'theorem' if ad['summary']['zero_in_class_wrong_all'] else 'counterexample',
      'scope':'40 cases (36 preserved Stage-4 + 4 n=9..12), 5 policies: passive, deterministic, randomized, noisy BSC eps=1/4, generalized intervention; n<=3 in-class',
      'statement':'All five Stage-6 policies make zero in-class (n<=3) wrong target-cell predictions over the 40-case state-dependent partial-control lab; out-of-class wrong cells are recorded separately.',
      'policy_metrics':{p:{k:pols[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pols},
      'minimal_satisfying_witness':{'policy':'deterministic_partial6_budget4','case_id':'s4main_00','in_class':True,'status':'zero_in_class_wrong'},
      'minimal_failing_witness':{'policy':'passive_partial6','out_of_class_wrong_cells':pols['passive_partial6']['out_of_class_wrong_cells'],'n_states_gt_3':True}})
    if large is not None:
        det=large['deterministic']; noisy=large['noisy_pair']; facts=large['facts']
        add({'id':'large_class_deterministic_optimal_strategies','category':'adaptive_strategy','status':'theorem',
          'scope':'8 explicit hidden machines n=9..12 (2 variants each), 56 query words lengths 3/4/5, blocked-aware observations, patterns all/parity, target base n (4-way) and variant bit (2-way), budgets 0..3; exhaustive subset DP with all terminal actions and computed minimax/dominance optimality certificates',
          'statement':'Exact subset dynamic programming gives minimax query depths and complete Pareto frontiers over (expected queries, error, abstention) for the declared finite large-class deterministic decision problems; terminal actions include abstention and prediction of every target label (including errorful predictions on non-homogeneous subsets); computed minimax lower-bound/upper-bound recursion and frontier dominance checks certify gap0 for all 4 task/pattern combinations.',
          'facts':facts,'deterministic_budgets':{pat:{lab:{B:det[pat][lab]['budgets'][B]['frontier_size'] for B in ('0','1','2','3')} for lab in ('base','variant')} for pat in ('all','parity')},
          'minimax_query_depths':{pat:{lab:det[pat][lab]['minimax']['minimax_depth'] for lab in ('base','variant')} for pat in ('all','parity')},
          'optimality_certificates':{pat:{lab:det[pat][lab]['optimality_certificate'] for lab in ('base','variant')} for pat in ('all','parity')},
          'minimal_satisfying_witness':{'pattern':'all','target':'variant','budget':2,'optimal_frontier':det['all']['variant']['budgets']['2']['frontier'][-1] if det['all']['variant']['budgets']['2']['frontier'] else None},
          'minimal_failing_witness':{'pattern':'parity','target':'variant','budget':0,'frontier':det['parity']['variant']['budgets']['0']['frontier'],'indistinguishable_pairs':facts['parity_variant_indistinguishable_pairs']}})
        add({'id':'large_class_partial_control_hides_variant','category':'partial_control','status':'counterexample',
          'scope':'same 8 n=9..12 machines under parity vs all-actions state-dependent partial control',
          'statement':'Under parity partial control, variant pairs (n9..n12 v0/v1) are observationally identical for every query word and variant minimax identification is impossible (no query resolves; complete frontier includes errorful no-abstention point (0,1/2,0) and abstention tradeoff), while all-actions control identifies variant with minimax depth 2; exact state-dependent partial-control hiding counterexample for hidden classes up to n=12.',
          'indistinguishable_pairs':facts['parity_variant_indistinguishable_pairs'],
          'all_variant_minimax_depth':facts['all_variant_minimax_depth'],'parity_variant_minimax_depth':facts['parity_variant_minimax_depth'],
          'minimal_satisfying_witness':{'pattern':'parity','pair':facts['parity_variant_indistinguishable_pairs'][0],'all_queries_equal':True},
          'minimal_failing_witness':{'pattern':'all','optimal_first_query':det['all']['variant']['minimax']['optimal_first_query'],'minimax_depth':det['all']['variant']['minimax']['minimax_depth']}})
        add({'id':'large_class_noisy_pair_tradeoff','category':'adaptive_strategy','status':'theorem',
          'scope':'explicit n=12 v0/v1 pair, final-output-symbol BSC(1/4) channel (blocked B deterministic), all 56 length-3/4/5 words, budgets 1,2; exhaustive Pareto DP with all terminal actions and computed dominance/lower-bound certificates; full-trace not claimed',
          'statement':'Exact rational complete Pareto frontiers for noisy observation budgets 1 and 2 on the n=12 pair certify error/abstention/query tradeoffs with all terminal actions enumerated and computed dominance/lower-bound checks; all-actions has 2 final-output-distinguishing queries and budget-2 frontier size 12; parity has zero distinguishing queries, identical noisy distributions for every word, zero-distance lower bound checked, pair unresolvable by any finite budget, frontier sizes 4/12.',
          'facts':facts,'noisy_all_budget2_frontier_size':facts['noisy_all_budget2_frontier_size'],
          'noisy_parity_budget2_frontier_size':facts['noisy_parity_budget2_frontier_size'],
          'optimality_certificates':{pat:noisy[pat]['optimality_certificate'] for pat in ('all','parity')},
          'overall_optimality_certificate':large['overall_optimality_certificate'],
          'minimal_satisfying_witness':{'pattern':'all','budget':2,'first_frontier':noisy['all']['budgets']['2']['frontier'][0]},
          'minimal_failing_witness':{'pattern':'parity','zero_distance_pair':True,'first_frontier':noisy['parity']['budgets']['2']['frontier'][0]}})
    return conds
def visual_metadata():
    base=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/visualizations'
    out={}
    import re
    files={}
    for name in ['algebraic_masks_support.svg','async_full_schedules_fairness.svg','adaptive6_decision_tradeoffs.svg','large_class_strategy_frontiers.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),
          'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage6_svgs']=files; out['stage6_svg_count']=len(files); return out
def build_results(m=None,ad=None):
    if m is None:
        lib=ag.library_study6(); st=ag.stochastic_study6(); agh=ag.async_relation_study(); sch=ag.async_full_schedule_study(); strat=ag.strategy_study()
        # fix computed systems bound for full subset total before conditions
        sch['full_subset_family']['all_subsets_total']=sch['systems']
        fe=full_enumeration_stage2()
        sel=selected_adaptive5_runs()
        base=Path(__file__).resolve().parent/'data'
        raw=ls.raw_problems()
        (base/'large_strategy_raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
        large=ls.solve_large_strategy(raw)
        if ad is None: ad=json.loads((base/'adaptive6_summary.json').read_text())
        certs={'partial_control_hides_reveals':ad['partial_control_certificate'],'multi_edge_certificate':ad['multi_edge_certificate']}
        conds=build_conditions(lib,st,agh,sch,strat,ad,certs,large=large)
        m={'library':lib,'stochastic':st,'async_general':agh,'async_schedule':sch,'strategy':strat,
           'large_strategy':large,'full_enumeration':fe,'selected_adaptive5_runs':sel,'conditions':conds}
    else:
        ad=json.loads((Path(__file__).resolve().parent/'data/adaptive6_summary.json').read_text())
    conds=m['conditions']; cstatus={}; ccat={}
    for c in conds:
        cstatus[c['status']]=cstatus.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    pol=ad['summary']['policies']; st=m['stochastic']; sch=m['async_schedule']; strat=m['strategy']; hc=ad['summary']['partial_control_certificate']
    summary={
      'library_count':m['library']['library_count'],'restoring_all_masks':m['library']['restoring_all_masks'],
      'nonempty_restoring_masks':m['library']['nonempty_restoring_masks'],
      'library_failure_certificates':len(m['library']['failure_certificates']),
      'library_failure_certificates_sha256':m['library']['conditions'][0]['failure_certificates_sha256'],
      'condition_count':len(conds),'condition_status_counts':cstatus,'condition_category_counts':ccat,
      'condition_ids':[c['id'] for c in conds],
      'stochastic_total_kernels':st['total_kernels'],'stochastic_property_counts':st['property_counts'],
      'stochastic_weighted_property_counts':st['weighted_property_counts'],
      'stochastic_property_difference_counts':st['property_difference_counts'],
      'stochastic_support_invariant_properties':st['support_invariant_properties'],
      'stochastic_probability_sensitive_properties':st['probability_sensitive_properties'],
      'stochastic_role_sensitivity_count':st['property_difference_counts']['role_replaceability'],
      'stochastic_support_invariance_failures':st['support_invariance_failures'],
      'hitting_n_values':st['hitting_n_values'],'hitting_thresholds':st['hitting_thresholds'],
      'hitting_threshold_counts_sha256':hashlib.sha256(json.dumps(st['hitting_counts'],sort_keys=True).encode()).hexdigest(),
      'hitting_threshold_support_separation_counts':st['threshold_support_separation_counts'],
      'hitting_exact_value_count':st['hitting_exact_value_count'],
      'hitting_exact_value_table_sha256':st['hitting_exact_value_table_sha256'],
      'hitting_mass_conservation_all':st['hitting_mass_conservation_all'],
      'async_relation_total':m['async_general']['total_relations'],'async_relation_property_counts':m['async_general']['property_counts'],
      'async_relation_profile_table_sha256':m['async_general']['profile_table_sha256'],
      'async_schedule_systems':sch['systems'],'async_schedule_point_count':len(sch['point_tables']),
      'async_schedule_full_subset_count':sch['full_subset_family']['all_subsets_total'],
      'async_schedule_failure_counts':{p:len(sch['base_failure_sets'][p]) for p in PROPS},
      'async_schedule_restriction_count':len(sch['restrictions']),
      'async_schedule_canonical_status_counts':sch['stage5_restriction_canonicalization']['canonical_status_counts'],
      'async_schedule_canonical_preserved':sch['stage5_restriction_canonicalization']['preserved_counts_and_witnesses'],
      'round_robin_fairness_separation_present':bool(sch['round_robin_fairness']['separation_witness']),
      'full_enumeration_world_count':m['full_enumeration']['world_count'],
      'full_enumeration_class_count':m['full_enumeration']['class_count'],
      'full_enumeration_property_counts':m['full_enumeration']['property_counts'],
      'full_enumeration_encoding_invariant':m['full_enumeration']['encoding_invariant'],
      'full_enumeration_orbit_count':m['full_enumeration']['orbit_count'],
      'strategy_frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
      'strategy_adaptive_dominates_sequential':strat['adaptive_dominates_sequential_any_budget'],
      'strategy_adaptive_scalar_improves':strat['adaptive_scalar_improves_any_budget'],
      'strategy_bayes_min_budget_error_le_1_100':strat['bayes_one_bit_min_budget_error_le_1_100'],
      'strategy_optimality_gap':strat['optimality_gap'],
      'adaptive_case_count':ad['summary']['case_count'],'adaptive_main_cases':ad['summary']['main_cases'],
      'adaptive_adversarial_cases':ad['summary']['adversarial_cases'],
      'adaptive_structural_class_counts':ad['summary']['case_structural_class_counts'],
      'adaptive_structural_class_count':len(ad['summary']['case_structural_class_counts']),
      'adaptive_control_pattern_counts':ad['summary']['control_pattern_counts'],
      'adaptive_n9_n12_case_ids':ad['summary']['n9_n12_case_ids'],
      'adaptive_max_n_states':ad['summary']['max_n_states'],
      'randomized_policy_count':len(ad['summary']['randomized_policies']),
      'interventional_policy_count':len(ad['summary']['interventional_policies']),
      'noisy_policy_count':len(ad['summary']['noisy_policies']),
      'adaptive_zero_in_class_wrong_all':ad['summary']['zero_in_class_wrong_all'],
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pol},
      'partial_control_hides_distinction':hc['partial_control_hides_distinction'],
      'partial_control_full_control_reveals':hc['full_control_reveals_distinction'],
      'partial_control_intervention_reset_reaches':hc['intervention_reset_start']['reset_reaches_target'],
      'partial_control_intervention_redirect_reaches':hc['intervention_redirect_edge']['reaches_target'],
      'multi_edge_certificate_exercises_two':bool(ad['multi_edge_certificate']['exercises_multi_edge']),
      'multi_edge_baseline_reachable_states':ad['multi_edge_certificate']['baseline_reachable_states'],
      'selected_adaptive5_run_count':len(m['selected_adaptive5_runs']['runs']),
      'selected_adaptive5_compatible_counts':{cid:m['selected_adaptive5_runs']['runs'][cid]['compatible_models'] for cid in m['selected_adaptive5_runs']['runs']},
      'large_strategy_machine_count':len(m['large_strategy']['machine_ids']),
      'large_strategy_n_states':m['large_strategy']['n_states'],
      'large_strategy_overall_optimality_gap':m['large_strategy']['overall_optimality_certificate']['overall_gap'],
      'large_strategy_optimality_certificate':m['large_strategy']['overall_optimality_certificate'],
      'large_strategy_facts':m['large_strategy']['facts'],
      'schedule_site_fairness_round_robin_all_k':sch['round_robin_fairness']['site_fairness_characterization']['round_robin_site_fair_all_k']
    }
    return {'baseline':BASELINE,'stage':6,'ok':True,'lab':'sustained_organization_stage6',
      'scope':'Stage-6 algebraic characterizations: exact 256-mask restoration classification, bounded general-k singleton checks (self_and_parity k=5 counterexample; self_or_parity/constant/identity k>=6 open); exact support vs probability for 50,625 four-state kernels and exact rational n-step hitting thresholds; full nonempty-subset async schedules (k=2..4 ring/complete), fairness and schedule closure; adaptive6 state-dependent partial-control lab with n=9..12 hidden classes, exact decision-tree frontiers vs sequential threshold, large-class n=9..12 deterministic/noisy strategy optimization under state-dependent partial control, partial-control hide/reveal certificates; canonicalized Stage-5 async restriction labels; no physics/agency claims',
      'general':m,'adaptive_lab':ad,'full_enumeration':m['full_enumeration'],'summary':summary,'visual_metadata':visual_metadata()}
