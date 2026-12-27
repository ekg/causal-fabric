"""Stage-5 online completeness certification lab: closure reports, online impossibility, costs."""
from __future__ import annotations
from itertools import permutations
from collections import Counter
import json

MAX_CAP=2
def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b

def make_execution(name, roster, events, note=''):
    """events: list of {origin, producer, seq, past:[origins]} exact transitive pasts; all events eligible epoch."""
    events=[{'origin':e['origin'],'producer':e['producer'],'seq':int(e['seq']),'past':list(e['past'])} for e in events]
    # validate roster/producers/sequences/uniqueness/exact ancestry
    if len(set(roster))!=len(roster): raise ValueError('duplicate roster: '+name)
    origins=[e['origin'] for e in events]
    if len(set(origins))!=len(origins): raise ValueError('duplicate origin: '+name)
    by_p={p:[] for p in roster}
    for e in events:
        if e['producer'] not in by_p: raise ValueError('unknown producer: '+name)
        if e['origin'] in e['past']: raise ValueError('self past: '+name)
        if any(x not in origins for x in e['past']): raise ValueError('unknown past origin: '+name)
        by_p[e['producer']].append(e)
    for p, es in by_p.items():
        es.sort(key=lambda x:x['seq'])
        if [e['seq'] for e in es] != list(range(1,len(es)+1)): raise ValueError('sequence gap: '+name+':'+p)
        for i,a in enumerate(es):
            for b in es[i+1:]:
                if a['origin'] not in b['past']: raise ValueError('sequential producer order missing from past: '+name)
    past_map={e['origin']:set(e['past']) for e in events}
    # transitivity + acyclicity
    for y,ps in past_map.items():
        for x in ps:
            if y in past_map[x]: raise ValueError('cycle: '+name)
            if not past_map[x].issubset(ps): raise ValueError('non-transitive past: '+name)
    # reference maximal set and capped value
    allpast=set().union(*past_map.values()) if past_map else set()
    maximal=sorted(o for o in origins if o not in allpast)
    reports={p:(by_p[p][-1]['origin'] if by_p[p] else None) for p in roster}
    messages=[]
    for e in events:
        messages.append({'kind':'record','origin':e['origin'],'past':sorted(e['past'])})
    for p in roster:
        messages.append({'kind':'closure','producer':p,'final':reports[p]})
    return {
        'name':name,'note':note,'roster':list(roster),'events':events,
        'reference_maximal_set':maximal,'reference_capped':min(MAX_CAP,len(maximal)),
        'closure_reports':reports,'messages':messages,
        'record_count':len(events),'closure_count':len(roster),'message_count':len(messages),
    }

def build_family():
    exs=[]
    exs.append(make_execution('empty_single_producer',['P0'],[], 'K=1 no eligible events; empty closure report only'))
    exs.append(make_execution('empty_all_two_producers',['P0','P1'],[], 'K=2 all producers empty; reports both explicit empty'))
    exs.append(make_execution('chain_with_empty_producer',['P0','P1'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}],
        'P0 chain two eligible events, P1 empty; dominated P0#1 past-only in P0#2 record'))
    exs.append(make_execution('cross_chain_two_producers',['P0','P1'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':['P0#1']},
        {'origin':'P1#2','producer':'P1','seq':2,'past':['P0#1','P1#1']}],
        'cross-producer chain; P1#2 record past contains P0#1,P1#1; dominated records can be missing at stop'))
    exs.append(make_execution('fork_two_with_empty_third',['P0','P1','P2'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
        'two concurrent maxima and one empty producer'))
    exs.append(make_execution('fork_two_complete',['P0','P1'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
        'record-only impossibility complete execution A; no delayed records exist'))
    exs.append(make_execution('fork_two_extend_p2',['P0','P1','P2'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
        {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1','P1#1']}],
        'record-only impossibility extension B; same initial record prefix as A, delayed P2#1 dominates both'))
    exs.append(make_execution('fork_three_capmask',['P0','P1','P2'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
        {'origin':'P2#1','producer':'P2','seq':1,'past':[]}],
        'three concurrent maxima; capped answer 2 masks missing third identity'))
    exs.append(make_execution('single_chain_four',['P0'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']},
        {'origin':'P0#3','producer':'P0','seq':3,'past':['P0#1','P0#2']},
        {'origin':'P0#4','producer':'P0','seq':4,'past':['P0#1','P0#2','P0#3']}],
        'single producer four sequential eligible events; maxima P0#4'))
    exs.append(make_execution('diamond_four_producers',['P0','P1','P2','P3'],[
        {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
        {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
        {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1']},
        {'origin':'P3#1','producer':'P3','seq':1,'past':['P0#1','P1#1']}],
        'four-producer diamond-like order; maxima P2#1,P3#1'))
    return exs

def observer_step(state, msg):
    recs=dict(state['records']); reps=dict(state['reports'])
    if msg['kind']=='record':
        recs[msg['origin']]=tuple(msg['past'])
    else:
        reps[msg['producer']]=msg['final']
    return {'records':recs,'reports':reps}

def stop_and_output(state, roster):
    """Proposed S0 stopping rule and recovered set F ∩ delivered_origins \ union_delivered_pasts."""
    reps=state['reports']
    all_reports=all(p in reps for p in roster)
    D=set(state['records'].keys())
    P=set()
    for ps in state['records'].values(): P.update(ps)
    finals=[f for p in roster for f in [reps.get(p)] if p in reps and f is not None]
    cond=all_reports and all((f in D or f in P) for f in finals)
    if not cond: return {'stopped':False,'condition':False,'output_exact':None,'output_capped':None}
    recovered=sorted(f for f in finals if f in D and f not in P)
    return {'stopped':True,'condition':True,'output_exact':recovered,'output_capped':min(MAX_CAP,len(recovered)),
            'finals':sorted(finals),'delivered_origins':sorted(D),'union_pasts':sorted(P)}

def evaluate_execution(ex):
    msgs=ex['messages']; M=len(msgs); roster=ex['roster']; R=ex['record_count']; K=ex['closure_count']
    perms=list(permutations(range(M)))
    stop_lengths=[]; delays=[]; closures_first=0; safety_fail=0; stop_fail=0; outputs=set(); max_prefixes=0
    example_closure_first=None; stop_records_counts=Counter(); closure_counts=set()
    for perm in perms:
        state={'records':{},'reports':{}}
        stopped=False; stop_len=None; first_out=None
        closure_positions=[i+1 for i,mi in enumerate(perm) if msgs[mi]['kind']=='closure']
        record_positions=[i+1 for i,mi in enumerate(perm) if msgs[mi]['kind']=='record']
        is_cfirst=bool(closure_positions and record_positions and max(closure_positions)<min(record_positions))
        if is_cfirst:
            closures_first+=1
            if example_closure_first is None: example_closure_first=[msgs[i] for i in perm]
        for idx,mi in enumerate(perm,1):
            state=observer_step(state,msgs[mi])
            dec=stop_and_output(state,roster)
            if dec['stopped']:
                if first_out is None:
                    stop_len=idx; first_out=(dec['output_exact'],dec['output_capped'])
                if dec['output_exact']!=ex['reference_maximal_set'] or dec['output_capped']!=ex['reference_capped']:
                    safety_fail+=1
        if first_out is None:
            stop_fail+=1
        else:
            stop_lengths.append(stop_len); outputs.add(json.dumps(first_out))
            ar=record_positions[-1] if record_positions else 0
            delays.append(ar-stop_len)
            stop_records_counts[sum(1 for mi in perm[:stop_len] if msgs[mi]['kind']=='record')]+=1
            closure_counts.add(sum(1 for mi in perm[:stop_len] if msgs[mi]['kind']=='closure'))
    # capped masking prefix witness on fork_three_capmask: all closures + first two records
    masking=None
    if ex['name']=='fork_three_capmask':
        prefix=[{'kind':'closure','producer':p,'final':ex['closure_reports'][p]} for p in roster]
        prefix += [{'kind':'record','origin':o,'past':past} for o,past in [('P0#1',[]),('P1#1',[])]]
        st={'records':{},'reports':{}}
        for m in prefix: st=observer_step(st,m)
        dec=stop_and_output(st,roster)
        D=set(st['records']); P=set().union(*[set(v) for v in st['records'].values()]) if st['records'] else set()
        rec={f for f in [x for x in ex['closure_reports'].values() if x is not None] if f in D and f not in P}
        masking={'prefix_messages':prefix,'stop_condition_holds':dec['condition'],
                 'exact_recovered':sorted(rec),'exact_capped':min(MAX_CAP,len(rec)),
                 'reference_exact':ex['reference_maximal_set'],'reference_capped':ex['reference_capped'],
                 'capped_equality_holds':min(MAX_CAP,len(rec))==ex['reference_capped'],
                 'exact_equality_holds':sorted(rec)==ex['reference_maximal_set'],
                 'why':'capped count equals reference 2 after 2 of 3 concurrent maxima delivered, but identity P2#1 is missing and S0 not satisfied'}
    # cost accounting
    events=ex['events']; K=len(roster); R=len(events)
    max_ep=max([max([e['seq'] for e in events if e['producer']==p],default=0) for p in roster] or [0])
    pid_bits=_ceil_log2(K) if K>1 else 0
    origin_bits=pid_bits+_ceil_log2(max_ep+1)
    roster_init=K*pid_bits + _ceil_log2(K+1) + 1
    report_bits=pid_bits+1+origin_bits  # producer id + explicit empty bit + origin id
    closure_comm=K*report_bits
    producer_state=K*(1+origin_bits)
    monitor_table=K*(1+origin_bits)
    readout_exact=len(ex['reference_maximal_set'])*origin_bits + _ceil_log2(K+1)
    readout_capped=2
    total_closure=roster_init+closure_comm+producer_state+monitor_table+0+readout_exact
    # baseline wait for all record messages (no closure reports): each record one message (origin,past), memory/store, init
    past_bits=R
    rec_bits=origin_bits+past_bits
    len_prefix=_ceil_log2(R+1)
    comm_records=R*len_prefix + R*rec_bits
    monitor_mem=R*rec_bits + R
    init_records=K*_ceil_log2(K+1)+R+1
    total_wait_all=init_records+comm_records+monitor_mem+0+readout_exact
    hist={str(k):v for k,v in sorted(Counter(delays).items())}
    costs={'K':K,'R':R,'max_events_per_producer':max_ep,'producer_id_bits':pid_bits,'origin_id_bits':origin_bits,
           'roster_initialization_bits':roster_init,'closure_report_bits_each':report_bits,
           'closure_communication_messages':K,'closure_communication_bits':closure_comm,
           'producer_closure_state_bits':producer_state,'monitor_closure_table_bits':monitor_table,
           'synchronization_bits':0,'readout_exact_bits':readout_exact,'readout_capped_bits':readout_capped,
           'total_closure_protocol_bits':total_closure,
           'baseline_wait_all_records_bits':total_wait_all,
           'delta_closure_minus_wait_all_bits':total_closure-total_wait_all,
           'note':'baseline charges waiting for all R records (one record message each) with no closure reports; closure protocol charges roster/init, K closure reports, producer/monitor closure state, exact-set readout; no free clock/synchronization'}
    return {
        'name':ex['name'],'note':ex['note'],'roster':roster,'events':events,
        'messages':msgs,'reference_maximal_set':ex['reference_maximal_set'],'reference_capped':ex['reference_capped'],
        'closure_reports':ex['closure_reports'],'record_count':R,'closure_count':K,'message_count':M,
        'permutation_count':len(perms),'all_fair_schedules_stop':stop_fail==0,
        'safety_failures':safety_fail,'all_stop_outputs':sorted(outputs),
        'all_stop_outputs_correct':safety_fail==0 and stop_fail==0,
        'closure_before_data_schedule_count':closures_first,
        'closure_before_data_example':example_closure_first,
        'stop_records_delivered_histogram':{str(k):v for k,v in sorted(stop_records_counts.items())},
        'stop_closure_reports_at_stop':sorted(closure_counts),
        'delay_vs_wait_all_records':{'min':min(delays) if delays else None,'max':max(delays) if delays else None,
            'sum':sum(delays),'histogram':hist,
            'positive_early_stop_schedules':sum(1 for d in delays if d>0),
            'zero_schedules':sum(1 for d in delays if d==0),
            'negative_late_stop_schedules':sum(1 for d in delays if d<0),
            'definition':'all_records_prefix_position - first_stop_prefix_position (positive means closure protocol stops earlier than waiting for all records)'},
        'capped_masking_prefix':masking,
        'cost_ledger':costs,
    }

def build_results():
    exs=build_family(); entries=[evaluate_execution(ex) for ex in exs]
    by={e['name']:e for e in entries}
    # record-only impossibility prefix pair
    A=by['fork_two_with_empty_third']; B=by['fork_two_extend_p2']
    prefix_recs=[m for m in A['messages'] if m['kind']=='record']
    stA={'records':{},'reports':{}}; stB={'records':{},'reports':{}}
    for m in prefix_recs:
        stA=observer_step(stA,m); stB=observer_step(stB,m)
    pending=[m for m in B['messages'] if m['kind']=='record' and m not in prefix_recs]
    imp={
        'execution_A':A['name'],'execution_B':B['name'],
        'A_roster':A['roster'],'B_roster':B['roster'],'same_known_roster':A['roster']==B['roster'],
        'common_record_only_prefix':prefix_recs,
        'record_only_state_equal':(A['roster']==B['roster'] and stA['records']==stB['records']),
        'A_reference_maximal_set':A['reference_maximal_set'],'A_delivered_capped':A['reference_capped'],
        'B_reference_maximal_set':B['reference_maximal_set'],'B_delivered_capped':B['reference_capped'],
        'B_delayed_records':pending,
        'fair_extension_exists':len(pending)>0,
        'theorem':'No deterministic record-only online observer satisfies safety (certified exact reference maximal set equal) and liveness (eventual certification on every fair delivery) without supplied totals/wait frontier/global graph: if it certifies at a finite record prefix of A (required eventually since no more records), same prefix state occurs in fair B before delayed P2#1, causing same output on different reference sets/capped answers; if it never certifies in A liveness fails. Full causal replay or supplied totals/frontier changes local information and breaks prefix indistinguishability.',
        'full_causal_replay':'Under full causal replay the observer sees all events/causal order/record totals and can know the complete frontier directly; the prefix argument relies specifically on online arbitrary-delay record-only observation with no record totals/wait frontier/global graph.'
    }
    costs_summary={
        'execution_count':len(entries),'permutations_checked':sum(e['permutation_count'] for e in entries),
        'all_fair_schedules_stop':all(e['all_fair_schedules_stop'] for e in entries),
        'all_safety_clear':all(e['safety_failures']==0 for e in entries),
        'all_stop_outputs_correct':all(e['all_stop_outputs_correct'] for e in entries),
        'closure_before_data_total_schedules':sum(e['closure_before_data_schedule_count'] for e in entries),
        'total_delay_sum':sum(e['delay_vs_wait_all_records']['sum'] for e in entries),
        'total_closure_bits':sum(e['cost_ledger']['total_closure_protocol_bits'] for e in entries),
        'total_wait_all_bits':sum(e['cost_ledger']['baseline_wait_all_records_bits'] for e in entries),
        'total_delta_bits':sum(e['cost_ledger']['delta_closure_minus_wait_all_bits'] for e in entries),
    }
    return {
        'lab':'nstc_stage5_online_closure','stage':5,'ok':True,'approved_baseline':'d6134de',
        'model':{
            'rosters':'known finite producer roster of K producer ids; sequential visible events per producer with seq 1..n (empty allowed); all listed events belong to fixed eligible epoch below unique b; exact transitive causal past sets on each event',
            'delivery':'records and closure messages form finite reliable message set; online schedule is any permutation of all messages; fair execution eventually delivers every message; prefixes may delay arbitrary subsets (including closure-before-data); no supplied record totals, wait frontier, or global graph to observer; roster only is known/charged',
            'closure_generation':'each producer locally emits exactly one closure report at its own epoch-close event: its final eligible origin or explicit empty marker; never inferred by monitor silence or timeout; reports reliable and arbitrarily delayed',
            'record_only_impossibility':'deterministic observer sees only sequence of delivered record messages (no closure reports, totals, frontier, global graph); no such observer satisfies safety+liveness',
            'proposed_stopping_rule':'S0: all K closure reports arrived and every non-empty reported final origin occurs among delivered record origins or their exact causal pasts; output recovered exact set = reported finals that are delivered origins and not in any delivered past (F∩D\\P), capped min(2,|.|)',
            'capped_insufficiency':'capped equality alone is insufficient: after 2 of 3 fork maxima delivered capped output=2 equals reference capped2 while exact maximal identity misses third origin and S0 is not satisfied',
        },
        'adversarial_family':{'execution_count':len(entries),'executions':entries},
        'record_only_impossibility':imp,
        'capped_insufficiency':by['fork_three_capmask']['capped_masking_prefix'],
        'summary':costs_summary,
        'theoretical_results':{
            'closure_safety':'Under sequential visible events per producer, exact transitive ancestry records, delivered records restricted to fixed eligible epoch, faithful locally generated closure reports (final or explicit empty per known roster producer), and S0 stopping condition: recovered set F∩D\\P equals reference maximal-origin set. Proof: any final f in delivered pasts P is dominated by a producer final above that delivered record; any non-maximal final has a maximal final above it whose delivered record exact past forces it into P; any maximal final cannot be in P and S0 forces its own record into D.',
            'closure_liveness':'Under conditional liveness assumptions (all K closure reports locally generated faithfully once, reliable fair delivery of all reports and all eligible records, no churn or post-epoch new eligible events), every fair execution eventually delivers all reports and needed final records/pasts, so S0 triggers and certifies; empty producers terminate on their explicit empty reports; closure-before-data schedules simply wait for required data.',
            'record_only_no_go':'No deterministic record-only observer without supplied totals/frontier/global graph can satisfy both safety and liveness (indistinguishable prefix extension witness); full causal replay defeats the prefix argument by supplying complete frontier.',
            'cost_and_delay':'Closure protocol adds roster/init, K closure reports, producer/monitor closure state, exact-set readout; baseline waits for all R records. Exhaustive permutations report exact stopping-prefix delay vs waiting all records (positive = earlier); costs and delays reproducible in per-execution ledgers.',
        },
        'scope_and_limits':'Declared finite producer-chain/eligible-epoch family and exact schedule/prefix permutations; no universal optimality/encoding lower bound, no faults/loss/churn/multi-observer claims; closure report generation assumes faithful local epoch boundary; general termination under all fault models scoped open.',
    }
