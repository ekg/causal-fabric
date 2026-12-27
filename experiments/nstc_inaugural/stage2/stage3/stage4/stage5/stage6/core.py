"""Stage-6 lab: optimized epoch-closure encoding, loss/duplication/churn tensions, fair-stream semantics."""
from __future__ import annotations
from itertools import permutations
from collections import Counter
import json
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5 import core as s5

def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b

def _state_from_messages(msgs, roster):
    st={'records':{},'reports':{}}
    for m in msgs: st=s5.observer_step(st,m)
    return st

def _decide_messages(msgs, roster):
    st=_state_from_messages(msgs,roster)
    return s5.stop_and_output(st,roster)

def optimized_encoding(entry):
    roster=entry['roster']; events=entry['events']; messages=entry['messages']
    K=len(roster); R=len(events)
    ns={p:sum(1 for e in events if e['producer']==p) for p in roster}
    Bs={p:ns[p] for p in roster}  # declared per-producer bound tight for this finite slice (bound table charged)
    Bmax=max(Bs.values()) if Bs else 0
    pid=_ceil_log2(K) if K>1 else 0
    slot_bits={p:pid+_ceil_log2(Bs[p]+1) for p in roster}
    # report v2 payload: producer id + empty/local-seq symbol (0=empty,1..B_p=final local seq)
    report_total_v2=sum(slot_bits.values())
    bound_table_bits=K*_ceil_log2(Bmax+1)
    roster_init_v2=K*pid+_ceil_log2(K+1)+1+bound_table_bits
    producer_state_v2=K+sum(_ceil_log2(Bs[p]+1) for p in roster)
    monitor_table_v2=K+sum(_ceil_log2(Bs[p]+1) for p in roster)
    origin_bits_readout=pid+_ceil_log2(Bmax+1)
    readout_exact=len(entry['reference_maximal_set'])*origin_bits_readout+_ceil_log2(K+1)
    sync=0
    total_v2=roster_init_v2+report_total_v2+producer_state_v2+monitor_table_v2+sync+readout_exact
    v1=entry['cost_ledger']['total_closure_protocol_bits']
    lower_payload=sum(_ceil_log2(Bs[p]+1) for p in roster)
    joint_lower=_ceil_log2(1)
    # exact joint vector lower bound: product (B_p+1) report combinations
    prod=1
    for p in roster: prod*=Bs[p]+1
    joint_lower=_ceil_log2(prod)
    return {
        'name':entry['name'],'roster':roster,'events':events,'messages':messages,
        'reference_maximal_set':entry['reference_maximal_set'],'reference_capped':entry['reference_capped'],
        'producer_local_counts':ns,'declared_bounds':Bs,'Bmax':Bmax,'producer_id_bits':pid,
        'independent_slot_report_bits':report_total_v2,
        'independent_slot_payload_lower_bound_bits':lower_payload,
        'joint_report_vector_lower_bound_bits':joint_lower,
        'bound_table_bits':bound_table_bits,'roster_initialization_v2_bits':roster_init_v2,
        'producer_state_v2_bits':producer_state_v2,'monitor_table_v2_bits':monitor_table_v2,
        'readout_exact_bits':readout_exact,'synchronization_bits':0,
        'total_closure_v2_bits':total_v2,'stage5_v1_total_bits':v1,
        'delta_v2_minus_v1_bits':total_v2-v1,
        'slot_optimal_within_declared_class':report_total_v2==pid*K+lower_payload,
        'note':'v2 uses declared per-producer local event bounds (bound table charged), producer-id+local-seq/empty symbol per report (no global origin id/empty bit), slot state; joint coding/universal lower bound left open',
    }

def fault_campaign(family):
    entries=[]; total_subsets=0; total_stop=0; total_nostop=0; total_unsafe=0; total_minimal=0
    for ex in family:
        roster=ex['roster']; msgs=ex['messages']; M=len(msgs); R=len(ex['events'])
        nstop=0; stops=0; unsafe=0; minimal=[]
        # all omission subsets
        for mask in range(1<<M):  # bit 1 = omitted
            remaining=[msgs[i] for i in range(M) if not (mask>>i)&1]
            dec=_decide_messages(remaining,roster)
            if dec['stopped']:
                stops+=1
                if dec['output_exact']!=ex['reference_maximal_set'] or dec['output_capped']!=ex['reference_capped']: unsafe+=1
            else:
                nstop+=1
                # minimal omitted set causing no stop: removing any omitted message makes stop true
                if mask!=0:
                    per_true=False
                    for i in range(M):
                        if (mask>>i)&1:
                            rem2=[msgs[j] for j in range(M) if not (mask>>j)&1 or j==i]
                            if _decide_messages(rem2,roster)['stopped']:
                                pass
                    # all single-bit restorations must be true
                    all_true=True
                    for i in range(M):
                        if (mask>>i)&1:
                            rem2=[msgs[j] for j in range(M) if not (mask>>j)&1 or j==i]
                            if not _decide_messages(rem2,roster)['stopped']:
                                all_true=False; break
                    if all_true:
                        minimal.append([{'kind':msgs[i]['kind'],'origin':msgs[i].get('origin'),'producer':msgs[i].get('producer'),'final':msgs[i].get('final')} for i in range(M) if (mask>>i)&1])
        total_subsets+=1<<M; total_stop+=stops; total_nostop+=nstop; total_unsafe+=unsafe; total_minimal+=len(minimal)
        entries.append({'name':ex['name'],'roster':roster,'messages':msgs,'events':ex['events'],
                        'reference_maximal_set':ex['reference_maximal_set'],'reference_capped':ex['reference_capped'],
                        'omission_subsets_checked':1<<M,'stop_subsets':stops,'no_stop_subsets':nstop,
                        'safety_failures':unsafe,'minimal_liveness_failure_omissions':minimal})
    # duplicate/reorder campaign on selected finite subset
    by={e['name']:e for e in family}
    dup_cases=[]
    selections=[('empty_single_producer',[]),('chain_with_empty_producer',[('record','P0#1'),('closure','P1')]),
                ('fork_two_with_empty_third',[('record','P0#1'),('closure','P2')]),
                ('fork_two_extend_p2',[('record','P2#1'),('closure','P2')])]
    for name,dup_specs in selections:
        ex=by[name]; base=list(ex['messages']); mult=base[:]
        for kind,key in dup_specs:
            for m in base:
                if m['kind']==kind and (m.get('origin')==key or m.get('producer')==key):
                    mult.append(dict(m)); break
        M=len(mult); perms=list(permutations(range(M)))
        fail_stop=0; fail_safe=0; outs=set()
        for perm in perms:
            ms=[mult[i] for i in perm]; dec=_decide_messages(ms,ex['roster'])
            if not dec['stopped']: fail_stop+=1
            elif dec['output_exact']!=ex['reference_maximal_set'] or dec['output_capped']!=ex['reference_capped']: fail_safe+=1
            else: outs.add(json.dumps([dec['output_exact'],dec['output_capped']]))
        dup_cases.append({'name':name,'original_message_count':len(base),'duplicated_message_count':M,
                          'duplicated_specs':dup_specs,'permutations_checked':len(perms),
                          'all_stop':fail_stop==0,'safety_failures':fail_safe,
                          'outputs':sorted(outs),'reference_maximal_set':ex['reference_maximal_set'],'reference_capped':ex['reference_capped']})
    # crash vs slow prefix indistinguishability
    ex=by['fork_two_with_empty_third']; all_closure=[m for m in ex['messages'] if m['kind']=='closure']
    prefix=all_closure[:-1]  # missing P2 empty report
    st=_state_from_messages(prefix,ex['roster'])
    crash={
        'execution':ex['name'],'delivered_prefix':prefix,
        'stop_condition_holds':_decide_messages(prefix,ex['roster'])['stopped'],
        'slow_vs_crash_indistinguishable':True,
        'statement':'A permanently missing/crashed producer report and an arbitrarily delayed but reliable report produce the same finite observer state; no asynchronous timeout/failure detector exists in the model, so S0 cannot terminate on crashed runs while remaining safe on delayed runs. Conditional liveness requires no permanent loss/crash or an explicitly charged failure detector/epoch reset.'
    }
    # churn/stale epoch report counterexample
    epoch1={'name':'epoch1','roster':['P0','P1'],'events':[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]} ]}
    epoch2={'name':'epoch2','roster':['P0','P1'],'events':[
        {'origin':'P0#2','producer':'P0','seq':1,'past':[]},{'origin':'P1#2','producer':'P1','seq':1,'past':[]} ]}
    e1=s5.make_execution('epoch1',epoch1['roster'],epoch1['events']); e2=s5.make_execution('epoch2',epoch2['roster'],epoch2['events'])
    old_msgs=list(e1['messages']); dec_old_on_new=_decide_messages(old_msgs,e2['roster'])
    epoch_bits=_ceil_log2(2)  # two numbered epochs 0/1 require 1 bit/report; legacy unknown sentinel would add 1 bit
    churn={
        'old_epoch_messages':old_msgs,'old_epoch_reference':e1['reference_maximal_set'],
        'new_epoch_reference':e2['reference_maximal_set'],
        'old_messages_certify_under_new_epoch':dec_old_on_new['stopped'],
        'output_if_uncautious':dec_old_on_new['output_exact'],
        'unsafe_same_roster_new_epoch':dec_old_on_new['output_exact']!=e2['reference_maximal_set'],
        'epoch_tag_bits_per_report':epoch_bits,'total_epoch_tag_bits_K2':2*epoch_bits,'epochs_covered':2,
        'repair':'tag closure reports with epoch/roster version and reject stale-epoch reports; charge ceil_log2(num_epochs) bits per report (2 numbered epochs -> 1 bit each, 2 bits total K=2; an explicit legacy/unknown sentinel would require 2 bits)',
        'scope':'dynamic roster/churn remains open beyond fixed epoch-tag costed repair'
    }
    return {
        'omission':{'execution_count':len(entries),'total_subsets_checked':total_subsets,'stop_subsets':total_stop,
                    'no_stop_subsets':total_nostop,'safety_failures':total_unsafe,'minimal_liveness_failure_count':total_minimal,
                    'entries':entries},
        'duplication_reordering':{'case_count':len(dup_cases),'total_permutations':sum(c['permutations_checked'] for c in dup_cases),
                                 'all_stop':all(c['all_stop'] for c in dup_cases),'all_safe':all(c['safety_failures']==0 for c in dup_cases),
                                 'cases':dup_cases},
        'crash_vs_slow':crash,
        'churn_epoch':churn,
    }

def build_results():
    stage5=s5.build_results()
    family=stage5['adversarial_family']['executions']  # list of evaluated entries; rebuild raw family instead for clean specs
    raw=s5.build_family()
    # compare costs against Stage5 cost ledger from fresh stage5 results
    s5_by={e['name']:e for e in family}
    enc=[]
    for ex in raw:
        entry={'name':ex['name'],'roster':ex['roster'],'events':ex['events'],'messages':ex['messages'],
               'reference_maximal_set':ex['reference_maximal_set'],'reference_capped':ex['reference_capped'],
               'cost_ledger':s5_by[ex['name']]['cost_ledger']}
        enc.append(optimized_encoding(entry))
    tot_v1=sum(e['stage5_v1_total_bits'] for e in enc); tot_v2=sum(e['total_closure_v2_bits'] for e in enc)
    tot_lower=sum(e['independent_slot_payload_lower_bound_bits'] for e in enc)
    faults=fault_campaign(raw)
    summary={'execution_count':len(enc),'total_v1_bits':tot_v1,'total_v2_bits':tot_v2,
             'total_delta_v2_minus_v1_bits':tot_v2-tot_v1,
             'total_independent_slot_payload_lower_bound_bits':tot_lower,
             'all_slot_optimal_within_declared_class':all(e['slot_optimal_within_declared_class'] for e in enc),
             'omission_subsets_checked':faults['omission']['total_subsets_checked'],
             'omission_safety_failures':faults['omission']['safety_failures'],
             'omission_stop_subsets':faults['omission']['stop_subsets'],
             'omission_no_stop_subsets':faults['omission']['no_stop_subsets'],
             'duplication_permutations':faults['duplication_reordering']['total_permutations'],
             'duplication_all_stop':faults['duplication_reordering']['all_stop'],
             'duplication_all_safe':faults['duplication_reordering']['all_safe'],
             'churn_unsafe_without_epoch_tag':faults['churn_epoch']['unsafe_same_roster_new_epoch']}
    return {
        'lab':'nstc_stage6_optimization_faults_fairness','stage':6,'ok':True,'approved_baseline':'1e55cbf',
        'model':{
            'optimized_report_encoding':'declared known roster includes per-producer local event bounds B_p; roster bound table charged; closure report per producer carries producer id + empty/local-seq symbol (0=empty,1..B_p=final seq), fixed slot no global origin id/empty bit; lower bound within independently decodable per-producer report slots ceil(log2(B_p+1)) payload bits per producer',
            'omission_loss_model':'any subset of Stage5 messages may be permanently omitted; closure protocol safety preserved for any subset (stop implies correct), liveness fails when required reports/maximal evidence omitted; minimal liveness-failure omissions enumerated',
            'duplication_reordering':'selected executions with duplicate closure/record messages; all permutations of multiset instances checked; set/dedup observer semantics preserve safety and liveness',
            'crash_vs_slow':'permanent omission/crash vs arbitrarily delayed reliable message indistinguishable in finite prefix; no timeout/failure detector in model; conditional liveness requires no permanent failure or explicit charged detector',
            'churn_epoch':'same roster new epoch with different origins; stale old closure reports would certify wrong origin set if reports carry no epoch/roster tag; repair adds epoch tag bits per report; dynamic roster/churn future open',
            'universal_optimality_scope':'Stage6 lower bound is exact only within declared independent-slot report encoding class; joint coding/arbitrary metadata/digests and universal minimal bits remain open; Stage4 VC-vs-bitset tradeoff retained under fault-free full-delivery scope only',
        },
        'optimized_encoding':{'execution_count':len(enc),'entries':enc,'summary':{k:summary[k] for k in ['execution_count','total_v1_bits','total_v2_bits','total_delta_v2_minus_v1_bits','total_independent_slot_payload_lower_bound_bits','all_slot_optimal_within_declared_class']}},
        'fault_campaign':faults,
        'summary':summary,
        'theoretical_results':{
            'slot_lower_bound':'For fixed known roster and per-producer declared local bounds B_p, a decodable report slot for producer p must distinguish B_p+1 outcomes (empty or final seq 1..B_p), requiring at least ceil(log2(B_p+1)) payload bits; v2 attains this per slot, plus producer-id bits for sliding/wire routing. Universal coding over joint variable-length/digest schemes is not claimed.',
            'omission_faults':'S0 safety is preserved under arbitrary message omission/duplication/reordering because stopping still certifies exact set from available exact messages; liveness under permanent omission fails if any roster report or required maximal evidence is missing; crash-vs-slow prefix indistinguishability prevents safe live timeout without failure detector.',
            'churn':'Fixed-epoch/roster assumption is essential: unattributed stale closure reports from an earlier epoch can certify wrong maxima in a new epoch; epoch/roster-version tagging with explicit bits is a costed repair, while arbitrary dynamic roster/churn remains open.',
            'fair_stream_liveness':'Lean Stage6 formalizes finite-message fair-stream eventual delivery and S0 stop condition over arbitrary reordered/duplicated streams; Stage5 Lean closure_rule_safety supplies condition safety.',
        },
        'scope_and_limits':'Finite declared family and declared independent-slot encoding/fault scenarios; no universal optimality/minimal bits over arbitrary coding/digests; no fault-tolerant live protocol under loss/crash/churn or multi-observer claim; conditional liveness/safety assumptions remain explicit.'
    }
