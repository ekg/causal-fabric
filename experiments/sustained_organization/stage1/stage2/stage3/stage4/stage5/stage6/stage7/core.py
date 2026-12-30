"""Stage-7 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[9]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7 import general_resolution as gr, strategy_resolution as sr
BASELINE='e1be7f7d'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(g,s):
    rk=g['rule_general_k']; ar=g['async_realizability']; ft=g['finite_threshold']; pc=g['partial_control']
    np=s['noisy_pair']; det=s['deterministic_horizon_extension']
    bad=rk['bad_rule_minimal_failures']; multi=rk['multi_monotone_k2_failures']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); conds.append(c)
    add({'id':'const_singleton_general_k_restoration','category':'rule_general_k','status':'theorem',
      'scope':'all finite k>=2, ring/complete topologies, depth1,2; parametric Lean proof of uniform property profile',
      'statement':'Singleton const0 and const1 local-rule libraries have k-,topology-,depth-independent profile [false,false,false,false,false,true] and restore all six monotonicity properties for every finite k>=2.',
      'profile':rk['singleton_profiles']['k6_ring_d1_r0'],
      'minimal_satisfying_witness':{'mask':1,'rule':0,'profile':rk['singleton_profiles']['k6_ring_d1_r0']},
      'minimal_failing_witness':{'rule':3,'counterexample':bad['3']}})
    add({'id':'identity_singleton_general_k_restoration','category':'rule_general_k','status':'theorem',
      'scope':'all finite k>=2, ring/complete topologies, depth1,2; parametric Lean proof',
      'statement':'Singleton self rule has uniform profile [true,true,false,false,false,true] and restores all six properties for every finite k>=2.',
      'profile':rk['singleton_profiles']['k6_ring_d1_r2'],
      'minimal_satisfying_witness':{'mask':4,'rule':2,'profile':rk['singleton_profiles']['k6_ring_d1_r2']},
      'minimal_failing_witness':{'rule':3,'counterexample':bad['3']}})
    add({'id':'self_and_parity_k5_counterexample','category':'rule_general_k','status':'counterexample',
      'scope':'minimal k=5 ring_k5_d1 vs complete_k5_d1; restores k=2..4 but fails k=5',
      'statement':'Singleton self_and_parity fails general-k restoration minimally at k=5: lower ring_k5_d1 has generative true while upper complete_k5_d1 has generative false under resource order.',
      'counterexample':bad['6'],'minimal_satisfying_witness':bad['6']['lower'],'minimal_failing_witness':bad['6']['upper']})
    add({'id':'self_or_parity_k6_counterexample','category':'rule_general_k','status':'counterexample',
      'scope':'minimal k=6 ring_k6_d1 vs complete_k6_d1; restores k=2..5 but fails k=6',
      'statement':'Singleton self_or_parity fails general-k restoration minimally at k=6: lower ring_k6_d1 generative true vs upper complete_k6_d1 generative false.',
      'counterexample':bad['7'],'minimal_satisfying_witness':bad['7']['lower'],'minimal_failing_witness':bad['7']['upper']})
    add({'id':'other_rules_minimal_failures','category':'rule_general_k','status':'counterexample',
      'scope':'not_self k2, parity k2, self_xor_parity k4; minimal failure pairs in resource order',
      'statement':'The remaining singleton rules fail finite-k restoration at minimal k: not_self k=2, parity k=2, self_xor_parity k=4.',
      'failures':{r:bad[r] for r in ('3','4','5')},
      'minimal_satisfying_witness':bad['3']['lower'],'minimal_failing_witness':bad['3']['upper']})
    mask3=rk['mask_general_k_table']['3']
    add({'id':'general_k_rule_library_characterization','category':'rule_general_k','status':'theorem',
      'scope':'all 256 rule-library masks over the 8-rule library; all finite k>=2 ring/complete depth1,2',
      'statement':'A rule library restores all six monotonicity properties for every finite k>=2 iff its mask is in [0,1,2,4] (empty vacuous, or singleton const0/const1/self). Every other mask fails at a finite minimal k<=6 via an inherited bad-rule witness or k=2 multi-rule witness.',
      'restoring_all_finite_k_masks':rk['restoring_all_finite_k_masks'],
      'nonempty_restoring_masks':rk['nonempty_restoring_all_finite_k_masks'],
      'mask_count':256,'failure_witness_count':len([1 for L in range(256) if L not in (0,1,2,4)]),
      'minimal_satisfying_witness':{'mask':1,'rule':0},'minimal_failing_witness':mask3})
    add({'id':'composition_closure_general_k_insufficient','category':'rule_general_k','status':'counterexample',
      'scope':'composition-closed masks containing at least two of const0/const1/self; minimal k2 failures',
      'statement':'Closure under diagonal rule composition does not suffice for general-k restoration: masks 3,5,6,7 are composition-closed yet fail at k=2; only singleton closures in [1,2,4] restore all finite k.',
      'composition_closed_masks':rk['composition_closed_masks'],
      'composition_closed_general_restore_masks':rk['composition_closed_general_restore_masks'],
      'k2_failures':multi,
      'minimal_satisfying_witness':{'mask':3,'failure':multi['3']},'minimal_failing_witness':{'mask':1,'rule':0}})
    add({'id':'monotone_generator_closure_characterization','category':'rule_general_k','status':'theorem',
      'scope':'diagonal composition closures of the five monotone library rules over all Boolean truth tables',
      'statement':'Every monotone rule closure is a singleton; closures for const0,const1,self restore all finite k, while self_and_parity closure fails at k=5 and self_or_parity closure fails at k=6.',
      'closures':rk['monotone_generator_closure_classification'],
      'minimal_satisfying_witness':rk['monotone_generator_closure_classification']['0'],
      'minimal_failing_witness':rk['monotone_generator_closure_classification']['6']})
    add({'id':'async_local_realizability_hypercube_characterization','category':'async_realizability','status':'theorem',
      'scope':'state-dependent enabled site-local deterministic updates on finite bit states with arbitrary local functions preserving all other bits',
      'statement':'A finite relation is realizable by such an asynchronous local-update system iff it has an injective hypercube embedding with every distinct-endpoint edge at Hamming distance 1; self-loops impose no constraint.',
      'general_theorem':ar['general_theorem'],
      'minimal_satisfying_witness':ar['explicit_embeddings']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    add({'id':'async_odd_cycle_realizability_obstruction','category':'async_realizability','status':'counterexample',
      'scope':'explicit directed C3 relation rows [2,4,1] on 3 states',
      'statement':'The odd cycle C3 is not hypercube-embeddable (hypercube parity is bipartite), hence not realizable by single-site local updates.',
      'certificate':ar['c3_nonrealizable_certificate'],
      'minimal_satisfying_witness':ar['c3_nonrealizable_certificate'],
      'minimal_failing_witness':ar['n3_exhaustive']})
    add({'id':'async_common_neighbor_realizability_obstruction','category':'async_realizability','status':'counterexample',
      'scope':'explicit K2,3 relation on 5 states with two left vertices having three common neighbors',
      'statement':'K2,3 is not hypercube-embeddable because two distinct hypercube vertices have at most two common neighbors, hence not realizable by single-site local updates.',
      'certificate':ar['k23_nonrealizable_certificate'],
      'minimal_satisfying_witness':ar['k23_nonrealizable_certificate'],
      'minimal_failing_witness':ar['explicit_embeddings']['C4']})
    add({'id':'async_realizability_bounded_witness','category':'async_realizability','status':'theorem',
      'scope':'finite relations; bounded dimension witness k<=2^n via distinct coordinate cuts; n=3 exhaustive 343 relations',
      'statement':'A realizable finite relation admits an embedding bounded by k<=2^n (number of distinct cuts), and on n=3 states exact enumeration gives 163 hypercube-realizable relations and 180 triangle-containing nonrealizable relations.',
      'n3_exhaustive':ar['n3_exhaustive'],
      'minimal_satisfying_witness':ar['explicit_embeddings']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    add({'id':'fixed_8rule_local_realizability_general_k','category':'async_realizability','status':'open',
      'scope':'full arbitrary-k classification of relations realizable by the fixed Stage-2 8-rule ring/complete local-rule library',
      'statement':'For the fixed 8-rule local-rule library at k=2 all generated relations are hypercube-embeddable in the standard bit encoding, but a complete arbitrary-k structural classification remains open.',
      'stage2_k2_rule_schedule_relations':ar['stage2_k2_rule_schedule_relations'],
      'minimal_satisfying_witness':ar['embedding_checks']['C4'],
      'minimal_failing_witness':ar['c3_nonrealizable_certificate']})
    sep=ft['support_separation_witness']
    add({'id':'finite_state_hitting_formula_theorem','category':'finite_threshold','status':'theorem',
      'scope':'arbitrary finite row-stochastic kernel; Lean formalizes positive Nat equal-row-sum integer-weight complement identity h_n+miss_n=L^n for arbitrary N and n; rational normalization scope explicit',
      'statement':'For finite states S, target V, start s notin V, h_n(s)=1-sum_{t notin V}(Q^n)_{s,t} with Q the sub-stochastic restriction to S\\V; equivalently the absorbing recurrence. Positive rational weights normalize row-wise to integer weights preserving support and probabilities; Lean formalization is scoped to equal-row-sum Nat weights (honestly scoped, not arbitrary-rational normalized in Lean).',
      'formula':ft['formula'],'normalization_scope':ft['normalization_scope'],
      'minimal_satisfying_witness':ft['support_separation_witness'],
      'minimal_failing_witness':{'same_support_rows_a':sep['rows_a'],'same_support_rows_b':sep['rows_b'],'shows_support_alone_insufficient':True}})
    add({'id':'finite_state_hitting_exact_rational_enumeration','category':'finite_threshold','status':'theorem',
      'scope':'all 2-state kernels weights1..3 x n1..4 (324 values) and all 3-state uniform-support kernels x n1..3 (1029 values); exact Fraction recurrence=formula check; thresholds 1/4,1/2,3/4,1',
      'statement':'Exact rational hitting values satisfy the absorbing formula on all 1353 bounded kernel/horizon checks with exact counts by threshold; same-support weights (1,2) vs (2,1) give n=1 hit 2/3 vs1/3 at threshold1/2.',
      'two_state':ft['two_state'],'three_state_uniform':ft['three_state_uniform'],
      'support_separation_witness':sep,'rational_normalization_example':ft['rational_normalization_example'],
      'minimal_satisfying_witness':sep,'minimal_failing_witness':{'kernel':[[1,2],[1,1]],'n':1,'threshold':'1/2','hit':'2/3'}})
    add({'id':'rational_normalization_scope','category':'finite_threshold','status':'theorem',
      'scope':'Lean integer-weight equal-row-sum theorem; mathematical rational row-scaling outside Lean; explicit normalization example',
      'statement':'The Lean finite-state theorem requires equal integer row sum L; rational kernels are mathematically scaled row-wise to such integer weights preserving support and probabilities, and the scope is explicitly documented (not formalized in Lean as arbitrary rational matrix normalization).',
      'normalization_example':ft['rational_normalization_example'],
      'minimal_satisfying_witness':ft['rational_normalization_example'],
      'minimal_failing_witness':{'rows':[[1,2],[1,1]],'reason':'unequal row sums do not satisfy equal-row-sum L hypotheses'}})
    add({'id':'large_class_horizon4_complete_frontiers','category':'strategy','status':'theorem',
      'scope':'8 explicit n=9..12 machines, 56 blocked queries, all/parity control, base/variant targets, budgets0..4; all terminal actions enumerated with computed certificates',
      'statement':'Extending the deterministic DP to horizon 4 yields complete Pareto frontiers with computed minimax lower/upper and dominance certificates gap0; frontiers stabilize by budget2 (all variant size8, parity variant size5, base size3); parity variant remains unidentifiable.',
      'frontier_sizes':{p:{lab:{B:det[p][lab]['budgets'][B]['frontier_size'] for B in det[p][lab]['budgets']} for lab in ('base','variant')} for p in ('all','parity')},
      'minimax_depths':{p:{lab:det[p][lab]['minimax']['depth'] for lab in ('base','variant')} for p in ('all','parity')},
      'certificates':{p:{lab:det[p][lab]['optimality_certificate'] for lab in ('base','variant')} for p in ('all','parity')},
      'minimal_satisfying_witness':det['all']['variant']['budgets']['4']['frontier'][-1],
      'minimal_failing_witness':det['parity']['variant']['budgets']['4']['frontier'][0]})
    fb=np['patterns']['all']['final_blind2_full_trace']['budgets']['1']
    fo=np['patterns']['all']['final_blind2_final_output']['budgets']['1']
    add({'id':'full_trace_bsc_exact_scalar_optimal_dp','category':'strategy','status':'theorem',
      'scope':'explicit n=12 v0/v1 pair, full-trace BSC(1/4) on all non-B output symbols, query families full56 and final-blind2, budgets0..3, scalar loss W=q+10e+5a; exact Bellman DP with certificates',
      'statement':'Exact scalar-optimal noisy DP over full-trace BSC observations is computed for all patterns/pools/budgets; on the final-blind query family {10000,10001} under all-actions, final-output channel has no information (optimum abstain scalar5) while full-trace channel obtains exact triple (1,1/4,0) scalar7/2, strictly improving error/abstention tradeoff.',
      'final_blind_all_b1_full_trace':fb,'final_blind_all_b1_final_output':fo,
      'budget_summary':{p:{k:{B:{kk:np['patterns'][p][k]['budgets'][B][kk] for kk in ('scalar_cost','error_probability','abstention_probability','no_abstention_min_error','dp_states_scalar')} for B in ('0','1','2','3')} for k in np['patterns'][p]} for p in ('all','parity')},
      'minimal_satisfying_witness':fb,'minimal_failing_witness':fo})
    add({'id':'full_trace_noise_reveals_final_hidden','category':'strategy','status':'counterexample',
      'scope':'all-actions n=12 v0/v1 pair restricted query 10000; parity control contrast; exact BSC distributions',
      'statement':'Full-trace BSC noise reveals a distinction hidden by final-output-only BSC: traces 010110 vs010100 have equal final symbol but differ at an intermediate bit and yield distinct noisy distributions, while parity partial control makes full traces identical (zero-distance unresolvable by any finite budget).',
      'certificate':np['restricted_final_blind_distribution_example'],
      'counterexamples':np['full_trace_vs_final_output_counterexamples'],
      'minimal_satisfying_witness':np['restricted_final_blind_distribution_example'],
      'minimal_failing_witness':np['zero_distance_parity_pair']})
    lb=np['bayes_lower_bound_table']
    add({'id':'full_trace_bayes_lower_bound','category':'strategy','status':'theorem',
      'scope':'max per-query informative bit Hamming distance dmax=1 for full-trace pair; exact binomial BSC(1/4) equal-prior Bayes error table budgets1..30',
      'statement':'For the full-trace n=12 pair with max informative bit Hamming 1, equal-prior BSC Bayes lower bound W_{b*dmax}/(2*4^{b*dmax}) is >1/100 at budget18 and <=1/100 at budget19 (min budget19); parity zero-distance pair has no finite informative budget.',
      'max_bit_hamming':np['full_trace_lower_bound_max_bit_hamming'],
      'budget_table':lb,'min_budget_error_le_1_100':np['bayes_min_budget_error_le_1_100'],
      'minimal_satisfying_witness':lb[18],'minimal_failing_witness':lb[17]})
    add({'id':'full_trace_general_pareto_open','category':'strategy','status':'open',
      'scope':'general arbitrary-loss/arbitrary-horizon full-trace Pareto frontier and general lower bounds beyond scalar DP budgets<=3 on declared pair/pools',
      'statement':'Exact scalar-optimal DP and no-abstention error DP are computed for the declared finite full-trace model, but a complete arbitrary-horizon full-trace Pareto frontier and general non-candidate-set query optimization remain open.',
      'minimal_satisfying_witness':fb,'minimal_failing_witness':np['zero_distance_parity_pair']})
    pb=pc['product_bound_exhaustive']; mr=pc['min_repair_criterion']; ag=pc['asymmetric_gadget']
    add({'id':'state_dependent_trace_product_bound','category':'partial_control','status':'theorem',
      'scope':'deterministic finite machines with state-dependent availability and blocked-sink semantics; product automaton state pairs; exhaustive 2-state full-availability 4096 pairs',
      'statement':'For finite state-dependent partial-control machines with blocked sink, if two machines have equal traces up to depth (n1+1)(n2+1)-1 then they are trace-equivalent forever; any shortest distinguishing word has length at most (n1+1)(n2+1)-1; exhaustive 4096 two-state pairs show max observed length2<=3 with 0 bound violations.',
      'product_bound_exhaustive':pb,
      'minimal_satisfying_witness':pb['max_observed_witness'],
      'minimal_failing_witness':{'naive_bound1_witness':pb['max_observed_witness'],'reason':'max observed distinguishing word length2 exceeds naive bound1'}})
    sample=next(c for c in mr['sample_cases'] if c['min_cost'] and c['min_cost']>=1)
    add({'id':'state_dependent_min_repair_shortest_path','category':'partial_control','status':'theorem',
      'scope':'finite deterministic directed graphs with available/unavailable action edges; 768 exhaustive 2-state delta/availability/target cases; 0-1 BFS potential certificate',
      'statement':'Minimum unavailable-edge repairs to reach a target equal shortest-path cost with available edges cost0 and unavailable edges cost1; 0-1 BFS distance labels provide a dual potential lower bound; exhaustive 768 2-state cases give 0 mismatches.',
      'cases_checked':mr['cases_checked'],'mismatches':mr['mismatches'],'criterion':mr['criterion'],
      'sample_certificates':mr['sample_cases'],
      'minimal_satisfying_witness':sample,
      'minimal_failing_witness':{'case':mr['sample_cases'][0],'reason':'baseline unavailable-edge case demonstrates nonzero repair requirement'}})
    add({'id':'state_dependent_asymmetric_gate_counterexample','category':'partial_control','status':'counterexample',
      'scope':'explicit asymmetric state-dependent availability gadget (state1 allows both actions; not parity) A/B with difference only on unavailable edge (2,1)',
      'statement':'A new asymmetric state-dependent availability gadget (not pure parity) hides an A/B distinction forever under the fixed policy (identical traces), while all-actions shortest distinguishing word 11 reveals and enabling unavailable edge (2,1) reveals with word 011; minimum repair cost1.',
      'gadget':ag,
      'minimal_satisfying_witness':{'availability_bits':ag['availability_bits'],'identical_forever':ag['asym_identical_forever'],'product_max_depth':ag['product_max_depth_asym']},
      'minimal_failing_witness':{'full_control_distinguishing':ag['full_distinguishing'],'enabled_edge_distinguishing':ag['enabled_edge_shortest']}})
    return conds

def visual_metadata():
    base=Path(__file__).resolve().parents[9]/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'
    out={}
    import re
    files={}
    for name in ['rule_general_k.svg','async_realizability.svg','threshold_partial_control.svg','full_trace_strategy_frontiers.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(mm.group(1)) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage7_svgs']=files; out['stage7_svg_count']=len(files); return out

def build_results():
    raw_g=gr.raw_general_resolution(); GR=gr.build_general_resolution(raw_g)
    raw_s=sr.raw_strategy_problems(); ST=sr.strategy7_study(raw_s)
    data=Path(__file__).resolve().parent/'data'
    (data/'stage7_general_raw.json').write_text(json.dumps(raw_g,indent=2,sort_keys=True)+'\n')
    (data/'stage7_strategy_raw.json').write_text(json.dumps(raw_s,indent=2,sort_keys=True)+'\n')
    conds=build_conditions(GR,ST)
    cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    rk=GR['rule_general_k']; ar=GR['async_realizability']; ft=GR['finite_threshold']; pc=GR['partial_control']
    np=ST['noisy_pair']; det=ST['deterministic_horizon_extension']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'rule_k_values':rk['k_values'],'restoring_all_finite_k_masks':rk['restoring_all_finite_k_masks'],
      'nonempty_restoring_finite_k_masks':rk['nonempty_restoring_all_finite_k_masks'],'rule_mask_count':len(rk['mask_general_k_table']),
      'bad_rule_minimal_k':{r:v['minimal_k'] for r,v in rk['bad_rule_minimal_failures'].items()},
      'bad_rule_properties':{r:v['property'] for r,v in rk['bad_rule_minimal_failures'].items()},
      'composition_closed_mask_count':len(rk['composition_closed_masks']),'composition_closed_general_restore_masks':rk['composition_closed_general_restore_masks'],
      'monotone_closures':{r:v['closure_rule_indices'] for r,v in rk['monotone_generator_closure_classification'].items()},
      'async_n3_total':ar['n3_exhaustive']['total_relations'],'async_n3_realizable':ar['n3_exhaustive']['bipartite_loopless_realizable'],
      'async_n3_nonrealizable':ar['n3_exhaustive']['nonrealizable_triangle_containing'],
      'async_c3_bipartite':ar['c3_nonrealizable_certificate']['bipartite_loopless'],
      'async_k23_common_neighbors':ar['k23_nonrealizable_certificate']['common_neighbor_count'],
      'async_embeddings_ok':all(v['all_nonloop_edges_hamming1'] and v['injective'] for v in ar['embedding_checks'].values()),
      'stage2_k2_unique_relations':ar['stage2_k2_rule_schedule_relations']['unique_relation_count'],
      'stage2_k2_all_single_bit':ar['stage2_k2_rule_schedule_relations']['all_edges_single_bit_standard_encoding'],
      'threshold_two_state_checked':ft['two_state']['checked_values'],'threshold_three_state_checked':ft['three_state_uniform']['checked_values'],
      'threshold_total_checked':ft['two_state']['checked_values']+ft['three_state_uniform']['checked_values'],
      'threshold_formula_all_ok':ft['two_state']['recurrence_equals_absorbing_formula'],
      'threshold_two_state_hash':ft['two_state']['value_table_sha256'],
      'threshold_separation_hits':[ft['support_separation_witness']['hit_a'],ft['support_separation_witness']['hit_b']],
      'threshold_separation_threshold':ft['support_separation_witness']['threshold'],
      'rational_normalization_ok':ft['rational_normalization_example']['same_probabilities'] and ft['rational_normalization_example']['same_hit_n1'],
      'large_horizon_frontier_sizes':{p:{lab:{B:det[p][lab]['budgets'][B]['frontier_size'] for B in det[p][lab]['budgets']} for lab in ('base','variant')} for p in ('all','parity')},
      'large_horizon_minimax':{p:{lab:det[p][lab]['minimax']['depth'] for lab in ('base','variant')} for p in ('all','parity')},
      'large_horizon_cert_gaps':{p:{lab:det[p][lab]['optimality_certificate']['exhaustive_frontier_gap'] for lab in ('base','variant')} for p in ('all','parity')},
      'full_trace_final_blind_all_final_output_scalar':np['patterns']['all']['final_blind2_final_output']['budgets']['1']['scalar_cost'],
      'full_trace_final_blind_all_full_trace_scalar':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_final_blind_all_full_trace_error':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['error_probability'],
      'full_trace_final_blind_all_full_trace_noabs_err':np['patterns']['all']['final_blind2_full_trace']['budgets']['1']['no_abstention_min_error'],
      'full_trace_full56_all_final_scalar':np['patterns']['all']['full56_final_output']['budgets']['1']['scalar_cost'],
      'full_trace_full56_all_full_scalar':np['patterns']['all']['full56_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_parity_scalar':np['patterns']['parity']['full56_full_trace']['budgets']['1']['scalar_cost'],
      'full_trace_distinguishing_counts':{p:np['full_trace_vs_final_output_counterexamples'][p]['full_trace_distinguishing_query_count'] for p in ('all','parity')},
      'final_output_distinguishing_counts':{p:np['full_trace_vs_final_output_counterexamples'][p]['final_output_distinguishing_query_count'] for p in ('all','parity')},
      'full_trace_max_bit_hamming':np['full_trace_lower_bound_max_bit_hamming'],
      'full_trace_bayes_min_budget':np['bayes_min_budget_error_le_1_100'],
      'full_trace_restricted_full_trace_diff':np['full_trace_vs_final_output_counterexamples']['all']['restricted_final_blind_full_trace_differing_words'],
      'full_trace_restricted_final_equal':np['full_trace_vs_final_output_counterexamples']['all']['restricted_final_blind_final_outputs_equal'],
      'product_bound_pairs':pc['product_bound_exhaustive']['pairs'],
      'product_bound_max_observed_len':pc['product_bound_exhaustive']['max_observed_distinguishing_word_length'],
      'product_bound_violations':pc['product_bound_exhaustive']['bound_violations'],
      'repair_cases_checked':pc['min_repair_criterion']['cases_checked'],'repair_mismatches':pc['min_repair_criterion']['mismatches'],
      'asym_gadget_identical_forever':pc['asymmetric_gadget']['asym_identical_forever'],
      'asym_gadget_full_dist_word':pc['asymmetric_gadget']['full_distinguishing']['word'],
      'asym_gadget_enabled_dist_word':pc['asymmetric_gadget']['enabled_edge_shortest']['word'],
      'asym_gadget_min_repairs':pc['asymmetric_gadget']['min_repairs_reveal_certificate']['cost'],
      'raw_general_sha256':GR['raw_sha256'],'raw_strategy_sha256':ST['raw_sha256']}
    return {'baseline':BASELINE,'stage':7,'ok':True,'lab':'sustained_organization_stage7',
      'scope':'Stage-7 general resolution: general-k rule-library classification [0,1,2,4] with k5/k6 counterexamples and parametric const/identity Lean proofs; asynchronous local-rule realizability hypercube-embedding characterization, C3/K2,3 obstructions and n=3 enumeration; general finite-state hitting threshold formula with 1353 exact rational checks and honest Lean integer-weight scope; horizon4 complete deterministic frontiers, full-trace BSC scalar-optimal noisy DP and final-hidden counterexample; product-automaton trace bound, shortest-path repair criterion and asymmetric partial-control gadget; no physics/agency claims',
      'general_resolution':GR,'strategy_resolution':ST,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
