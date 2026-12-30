"""Stage-10 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re,sys
ROOT=Path(__file__).resolve().parents[12]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import closure as cl
BASELINE='83bc395e'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_conditions(r):
    cap=r['cap_error']; par=r['pareto_growth']; ctrl=r['controlled']; r2=r['ring_k2']; nd=r['nondeterministic']; au=r['audit_refinement']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'h2_cap_error_exact_closed_form','category':'cap_pareto','status':'theorem',
      'scope':'all odd t=2m+1 BSC(1/4) one-squash cap error; Identity verified m=0..30 plus exact binomial symmetry proof',
      'statement':'Exact closed form E_m=(sum_{k=0}^m C(2m+1,k)3^k)/4^(2m+1) for all odd t=2m+1; equals direct sum_{k=0}^t C(t,k)3^{min(k,t-k)}/(2*4^t) by pairing binomial symmetric terms; values t=1..13 match 1/4,...,407521/16777216 and strictly decrease to infimum0 unattained.',
      'cap_closure':cap,
      'lean_theorems':['stage10_cap_error_closed_form'],
      'minimal_satisfying_witness':cap['display_t_values'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'even t not part of odd closed form; direct finite table not proof','witness':cap['display_t_values'][-1]}})
    add({'id':'pareto_frontier_unbounded_family_obstruction','category':'cap_pareto','status':'counterexample',
      'scope':'explicit infinite family m>=1 of finite full-trace likelihood experiments with m+2 nondominated single-query triples; exact certs m=1..6 enumerate all subsets',
      'statement':'Finite full-trace single-query experiments with m+1 outcomes have Pareto frontier size at least m+2 for every m>=1 (prefix abstention points; exact ratio scalarization proves each prefix optimal). Therefore Pareto frontier cardinality is unbounded in m and no finite uniform closed form/list/size bound exists; enumeration m=1..6 all prefix points nondominated among all 2^(m+1) abstention strategies.',
      'pareto_growth':par,
      'lean_theorems':['stage10_pareto_growth_family'],
      'minimal_satisfying_witness':par['rows'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':{'m':6,'frontier_size_lower_bound':8,'all_prefix_nondominated':True},'reason':'arbitrary m family contradicts finite uniform frontier bound'}})
    add({'id':'noncandidate_query_sharp_bounded_open','category':'cap_pareto','status':'open',
      'scope':'repeating word family w_t=100(00111)^t; exact closed form all odd t; cap t<=13 and extended verification m<=30; general arbitrary-word noncandidate optimizer sharp open formulation',
      'statement':'Noncandidate repeating family has exact odd-t error closed form and strictly positive finite error for every odd t, so no finite word attains infimum0; exact values t=1 (1/4) and t=13 (407521/16777216) are minimal/max cap witnesses. General noncandidate-set query optimization over all finite words remains OPEN; sharply bounded formulation uses length cap L and exact prefix family optimum.',
      'cap_closure':cap,
      'minimal_satisfying_witness':cap['display_t_values'][0],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','finite_word_positive_error':cap['display_t_values'][0],'infimum_attained':False}})
    add({'id':'controlled_stochastic_closed_trap_general_criterion','category':'controlled_stochastic','status':'theorem',
      'scope':'arbitrary finite controlled stochastic models: Python exact Fraction solver enumerates deterministic stationary policies, builds Markov chain, restricts to backward reachable B, exact Gaussian linear/harmonic/path/bottom-SCC certs; Lean formalizes bounded trap/harmonic witness only',
      'statement':'General controlled exact solver certifies arbitrary finite action-availability models with closed traps; raw 4-state controlled model baseline h0=1/3 with closed trap {1} reachable and p=1 false; repair leak at state1 gives h=(1,1,1,1), threshold2/3 separates baseline vs repaired, min repair cost1; repair_control choices all enumerated; no policy exceeds1; bottom-trap and prob1 criteria exact. Lean scope explicitly bounded trap-chain harmonic/determinant certificate, not general inverse theorem.',
      'controlled':ctrl,
      'lean_theorems':['stage10_controlled_closed_trap_certificate'],
      'minimal_satisfying_witness':ctrl['configs']['repair_state1']['policies'][1],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':ctrl['configs']['baseline']['policies'][0],'reason':'baseline policy has reachable closed trap {1} and h0=1/3<1 while p=1 criterion fails'}})
    add({'id':'naive_full_system_minimal_trap2_counterexample','category':'controlled_stochastic','status':'counterexample',
      'scope':'2-state closed-trap chain; explicit minimality definition; class requires >=1 target and >=1 non-target state so minimum total states 2',
      'statement':'2-state closed trap state0 action0->{0:1}, target1: full non-target naive matrix I-Q=[0] determinant0 singular; restricted B={1}, h=(0,1), harmonic exact, p>0 false. Under explicit minimality definition (mu-minimal iff no smaller witness in declared class) witness size2 is minimal because any model with target and non-target has >=2 states; zero smaller objects.',
      'minimal_trap2':ctrl['minimal_trap2'],'minimality_definition':ctrl['minimality_definition'],'minimality_check':ctrl['minimality_trap2_check'],
      'minimal_satisfying_witness':ctrl['minimal_trap2'],
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':ctrl['minimal_trap2'],'reason':'naive full-system criterion singular on minimal 2-state trap'}})
    ex=nd['n3_nfa_exhaustive']
    add({'id':'n3_enumeration_and_growth_witnesses','category':'nondeterministic','status':'theorem',
      'scope':'all 64 n3 subset state-pair cases; deterministic/singleton n3 pairs exhaustively via S3 quotient 5832 machines/996 reps/496506 pair cases max4; exhaustive NFA n3 quotient 941192 machines/32850 behavior classes; exact max7; arbitrary-n chain growth n-1 upper 2^(2n)-1',
      'statement':f'Exhaustive n3 singleton-NFA pairs max shortest witness length4 word [1,1,1,1]; all 64 subset pair cases enumerated; explicit multi-target n3 NFA pair shortest7 word [0,0,0,0,0,1,0] with all 2^7-1 shorter binary words equal (trace masks differ at length7); exhaustive n3 NFA quotient study enumerated all 941192 machines as {ex["behavior_equivalence_classes"]} behavior classes, depth6 signature split pairs {ex["class_pairs_checked_at_depth6"]} all distance7, depth7 split groups {ex["depth7_split_groups"]}, proving exact maximum shortest length {ex["max_shortest_length"]} without pairing 4.4e11 raw pairs; arbitrary-n chain family shortest n-1 for n=2..8 verified and upper bound 2^(2n)-1 from Stage9.',
      'nondeterministic':nd,
      'lean_theorems':['stage10_nondeterministic_witnesses','stage10_growth_family_bound'],
      'minimal_satisfying_witness':nd['n3_nfa_witness'],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'Lean certifies explicit length7 witness and all shorter words; exhaustive 941192-machine upper-bound class enumeration is recomputed by independent Python verifier','witness':nd['n3_nfa_witness']}})
    add({'id':'n3_multitarget_maximum_settled','category':'nondeterministic','status':'theorem',
      'scope':'exact maximum over all 941,192 3-state 2-letter NFAs under 2-bit output-mask semantics; exhaustive behavior-class quotient verified in Python; Lean verifies explicit witness length7/all shorter words; no residual open bound',
      'statement':f'Exact n3 nondeterministic shortest-witness maximum is {ex["max_shortest_length"]}, attained by {ex["max_witness_pair_count"]} class pairs and by explicit raw witness pair word {nd["n3_nfa_witness"]["word"]}; all {ex["machines_total"]} machines are partitioned into {ex["behavior_equivalence_classes"]} behavior classes, depth6 signatures partition them into {ex["depth6_signature_groups"]} groups with {ex["class_pairs_checked_at_depth6"]} split class pairs all at distance7, and depth7 signatures partition them into {ex["depth7_signature_groups"]} groups (zero split), so every distinct-class pair is distinguished by length<=7 and maximum is7 (Stage9 bound63 closed).',
      'n3_nfa_exhaustive':ex,'n3_nfa_witness':nd['n3_nfa_witness'],'bounds':[ex['max_shortest_length'],ex['max_shortest_length']],'exact_max':ex['max_shortest_length'],
      'minimal_satisfying_witness':ex,
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'Lean proof content covers concrete witness lower bound7 and all shorter words; upper bound exhaustive class enumeration is Python-exact and independently recomputed','witness':nd['n3_nfa_witness']}})
    add({'id':'ring_k2_characterization_and_boundary_obstruction','category':'ring_k2','status':'theorem',
      'scope':'k=2 degenerate ring single-neighbor convention; all 78 k2 relations; allowed ring table; naive modular xor obstruction',
      'statement':'k2 ring characterized by local single-neighbor parity x_{1-i} and ring-permitted 8-table (all 78 relations pass); naive k>=3 modular xor x_{i-1} xor x_{i+1} degenerates to false for k=2 and produces wrong rows: rules[6,0] schedule[1,1] actual [1,3,5,10] vs degenerate [1,3,5,6]. Boundary obstruction precise; k2 theorem separate from k>=3.',
      'ring_k2':r2,
      'lean_theorems':['stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction'],
      'minimal_satisfying_witness':{'relation_count':r2['relation_count'],'all_local_invariant_allowed_table':True},
      'minimal_failing_witness_type':'true_counterexample','minimal_failing_witness':{'kind':'true_counterexample','witness':r2['boundary_witness'],'reason':'modular xor formula gives wrong rows at k2'}})
    add({'id':'audit_refinement_and_minimality_typing','category':'audit','status':'theorem',
      'scope':'30 rows (16 Stage8 + 14 Stage9) refined typing each with concrete prior per-row witness payload; explicit minimality definition; computed minimality checks trap2/ring_k4/n3/greedy256/repeating_t1',
      'statement':f'Refined audit table has {au["condition_count"]} rows, 0 untyped, {au["witness_count"]} rows with concrete per-row witness payloads; type counts {au["type_counts"]}; rows whose true_counterexample label applied only to complementary/naive claims reclassified complementary_claim_counterexample; theorem scope comparisons boundary. Minimality checks are recomputed: trap2 enumerates smaller state counts, ring_k4 computes k2/k3 ring=complete relation equality and k4 invariant violation, n3 uses n2/DFA computed maxima, greedy enumerates 256 2-state graphs, repeating_t1 checks no smaller odd t and exact t1 error.',
      'audit_refinement':au,
      'lean_theorems':['stage10_audit_refinement_witness','stage10_minimality_witnesses'],
      'minimal_satisfying_witness':au['rows'][0],
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'refined audit typing distinguishes complementary/naive counterexamples from theorem counterexamples','witness':au['type_counts']}})
    add({'id':'stage10_lean_axiom_checks','category':'audit','status':'theorem',
      'scope':'Stage10Closure.lean standard axioms only; theorem/witness checks',
      'statement':'Stage10Closure.lean compiles rc0 standard axioms only (propext, choice, Quot.sound) with printed checks covering closed form, Pareto growth, ring k2, controlled trap, nondeterministic witnesses, growth family, audit/minimality; no forbidden tokens.',
      'lean_theorems':[],
      'minimal_satisfying_witness':{'standard_axioms':['propext','Classical.choice','Quot.sound']},
      'minimal_failing_witness_type':'scope_demarcation_boundary','minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'no forbidden axiom; scoped to listed Lean theorem checks','witness':{'forbidden':[]}}})
    return conds

def visual_metadata():
    base=Path(__file__).resolve().parents[12]/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/visualizations'
    out={}; files={}
    for name in ['cap_error_pareto_growth.svg','controlled_closed_traps.svg','ring_k2_nondeterministic.svg','audit_refinement_minimality.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage10_svgs']=files; out['stage10_svg_count']=len(files); return out

def build_results():
    raw=cl.raw_stage10()
    R={'cap_error':cl.cap_closure(raw),'pareto_growth':cl.pareto_growth_closure(raw),
       'controlled':cl.controlled_closure(raw),'ring_k2':cl.ring_k2_closure(raw),
       'nondeterministic':cl.nondet10_closure(raw)}
    R['audit_refinement']=cl.audit_refinement_closure(raw,R)
    data=Path(__file__).resolve().parent/'data'; (data/'stage10_raw.json').write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    conds=build_conditions(R); cstat={}; ccat={}
    for c in conds:
        cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    cap=R['cap_error']; par=R['pareto_growth']; ctrl=R['controlled']; r2=R['ring_k2']; nd=R['nondeterministic']; au=R['audit_refinement']
    summary={
      'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'cap_closed_form':cap['closed_form'],'cap_identity_checked_m0_30':cap['identity_all_checked'],
      'cap_strictly_decreasing_m0_30':cap['strictly_decreasing_positive_m0_to_30'],
      'cap_display_t_values':cap['display_t_values'],'cap_t13_error':cap['t13_error'],
      'pareto_growth_m':[r['m'] for r in par['rows']],
      'pareto_growth_frontier_sizes':[r['frontier_size_lower_bound'] for r in par['rows']],
      'pareto_growth_all_prefix_nondominated':all(r['all_prefix_nondominated'] for r in par['rows']),
      'pareto_growth_statement':par['unbounded_obstruction'],
      'controlled_baseline_max':ctrl['baseline_max'],'controlled_repair_state1_max':ctrl['repair_state1_max'],
      'controlled_threshold':ctrl['threshold'],'controlled_threshold_separates':ctrl['threshold_separates_baseline_vs_repair'],
      'controlled_policy_count':ctrl['all_policy_count'],
      'controlled_closed_trap_counts':{k:v['closed_trap_policies'] for k,v in ctrl['configs'].items()},
      'minimal_trap2':ctrl['minimal_trap2'],
      'ring_k2_relation_count':r2['relation_count'],'ring_k2_all_local_invariant_allowed':r2['all_local_invariant_allowed_table'],
      'ring_k2_boundary_witness':r2['boundary_witness'],
      'nondet_n2':nd['n2_study'],'nondet_n3_dfa':nd['n3_dfa_exhaustive'],
      'nondet_n3_subset_pair_cases':{k:nd['n3_subset_state_pair_cases'][k] for k in ('count','nonempty_pairs')},
      'nondet_n3_nfa_witness':nd['n3_nfa_witness'],'nondet_growth_rows':nd['arbitrary_n_growth_family']['rows'],
      'nondet_bounds_n3':[nd['n3_nfa_exhaustive']['max_shortest_length'],nd['n3_nfa_exhaustive']['max_shortest_length']],
      'nondet_n3_exhaustive_summary':{k:nd['n3_nfa_exhaustive'][k] for k in ('machines_total','transition_systems','behavior_equivalence_classes','depth6_signature_groups','depth6_split_groups','class_pairs_checked_at_depth6','class_pair_distance_histogram','depth7_signature_groups','depth7_split_groups','all_distinct_class_pairs_separated_by_depth7','max_shortest_length','max_witness_pair_count')},
      'audit_refinement_summary':{k:au[k] for k in ('condition_count','type_counts','typed_count','untyped_count','all_typed')},
      'audit_witness_count':au['witness_count'],
      'audit_minimality_checks':au['minimality_checks'],
      'audit_minimality_definition':au['minimality_definition'],
      'lean_theorem_checks':['stage10_cap_error_closed_form','stage10_pareto_growth_family','stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction','stage10_controlled_closed_trap_certificate','stage10_nondeterministic_witnesses','stage10_growth_family_bound','stage10_audit_refinement_witness','stage10_minimality_witnesses'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    return {'baseline':BASELINE,'stage':10,'ok':True,'lab':'sustained_organization_stage10',
      'scope':'Stage-10 closure: exact odd-t cap error closed form; explicit infinite Pareto-growth frontier family obstruction; noncandidate repeating family exact error/sharp bounded open; arbitrary finite controlled stochastic solver with closed traps and minimal 2-state trap witness; exhaustive n3 deterministic/singleton + subset pair + all-941192-machine behavior-class quotient enumeration proving exact n3 NFA maximum7 (witness length7, depth7 zero split), arbitrary-n growth family; ring k2 single-neighbor characterization and boundary witness; refined Stage8/9 audit typing and explicit minimality checks; Lean vs Python scope explicit; no physics/agency claims',
      'open_frontiers':R,'conditions':conds,'summary':summary,'visual_metadata':visual_metadata()}
